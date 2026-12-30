#!/usr/bin/env python3
"""Checks for GROL Field Prep: question data, pages, links, SEO tags, and free/Pro setup."""
import json, re, subprocess, sys, html
from pathlib import Path
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parent
ORIGIN = json.loads((ROOT / "site.config.json").read_text())["siteOrigin"].rstrip("/")
PAGES = ["", "fcc-grol-practice-test", "fcc-element-1-mrop-study-guide", "fcc-element-3-study-guide", "mrop-vs-grol", "grol-electronics-formulas", "sources"]
errors = []
def check(cond, msg):
    if not cond:
        errors.append(msg)

# questions
js = (ROOT / "questions.js").read_text()
Q = json.loads(subprocess.check_output(["node", "-e", "console.log(JSON.stringify(require('./questions.js')))"], cwd=ROOT))
SUBS = json.loads((ROOT / "subelements.json").read_text())
check(sum(q["element"] == 1 for q in Q) == 144, "Element 1 count")
check(sum(q["element"] == 3 for q in Q) == 600, "Element 3 count")
check(len({q["id"] for q in Q}) == len(Q), "duplicate ids")
for q in Q:
    check(len(q["choices"]) == 4 and len(set(q["choices"])) == 4, f"{q['id']} choices")
    check(0 <= q["answerIndex"] <= 3, f"{q['id']} answer index")
    check(q["section"] in SUBS, f"{q['id']} section")
    check(q.get("official") is True, f"{q['id']} official flag")
    if q.get("figure"):
        check((ROOT / q["figure"]).is_file(), f"{q['id']} figure missing")
    if q.get("explanation"):
        check(q.get("explanationKind") in ("calculation", "rule"), f"{q['id']} explanation kind")
fig_qs = [q for q in Q if re.search(r"\bFigure 3", q["question"])]
check(len(fig_qs) == 21 and all(q.get("figure") for q in fig_qs), f"figure questions {len(fig_qs)}")
for el in (1, 3):
    topics = {}
    for q in Q:
        if q["element"] == el:
            topics.setdefault(q["topicNum"], []).append(q)
    check(len(topics) == (24 if el == 1 else 100), f"element {el} topic count")
    for t, lst in topics.items():
        check(len(lst) == 6, f"topic {t} has {len(lst)}")
        check(sum(q["free"] for q in lst) == 2, f"topic {t} free count")
check(sum(v["examQuestions"] for v in SUBS.values() if v["element"] == 1) == 24, "e1 exam distribution")
check(sum(v["examQuestions"] for v in SUBS.values() if v["element"] == 3) == 100, "e3 exam distribution")

r = subprocess.run([sys.executable, "tools/verify_sources.py"], cwd=ROOT, capture_output=True, text=True)
check(r.returncode == 0, "source verification failed: " + r.stdout[-500:])

# explanations: recomputed values must appear in the keyed choice
sys.path.insert(0, str(ROOT / "tools"))
import explanations as ex
BY = {q["id"]: q for q in Q}
for qid, (val, text) in ex.MATH.items():
    q = BY[qid]
    ch = q["choices"][q["answerIndex"]]
    nums = [float(x.replace(",", "")) for x in re.findall(r"-?\d[\d,]*\.?\d*", ch)]
    check(any(abs(abs(n) - abs(val)) <= 0.06 * max(abs(val), 1e-9) for n in nums), f"{qid} explanation value {val} not in {ch}")
    check(q.get("explanation") == text, f"{qid} explanation not built")
for qid in list(ex.RULES) + list(ex.NOTES):
    check(qid in BY, f"{qid} missing")

# pages
class P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids, self.h1, self.title = [], set(), 0, ""
        self.intitle = False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a: self.ids.add(a["id"])
        if tag == "a" and "href" in a: self.links.append(a["href"])
        if tag in ("img", "script", "link") and (a.get("src") or a.get("href")):
            self.links.append(a.get("src") or a.get("href"))
        if tag == "h1": self.h1 += 1
        if tag == "title": self.intitle = True
    def handle_endtag(self, tag):
        if tag == "title": self.intitle = False
    def handle_data(self, d):
        if self.intitle: self.title += d

titles, descs = set(), set()
all_files = [p.name for p in ROOT.glob("*.html")]
for slug in PAGES + ["unlock", "404"]:
    f = ROOT / ((slug or "index") + ".html")
    check(f.is_file(), f"missing {f.name}")
    s = f.read_text()
    p = P(); p.feed(s)
    s = re.sub(r"<!-- Cloudflare Web Analytics -->.*?<!-- End Cloudflare Web Analytics -->", "", s, flags=re.S)  # the analytics snippet posts to 608fieldprep.com
    s = s.replace("license.608fieldprep.com", "");  # license service host
    check(p.h1 == 1, f"{f.name} has {p.h1} h1")
    check("{{ORIGIN}}" not in s, f"{f.name} placeholder")
    for bad in ["Part 107", "608", "609", "drone", "civics", "stripe.com/fZu", "core.js"]:
        check(bad not in s, f"{f.name} leftover {bad}")
    if slug in PAGES:
        m = re.search(r'<link rel="canonical" href="([^"]+)"', s)
        check(m and m.group(1) == f"{ORIGIN}/{slug}", f"{f.name} canonical {m and m.group(1)}")
        d = re.search(r'<meta name="description" content="([^"]+)"', s)
        check(d is not None, f"{f.name} description")
        check(p.title not in titles, f"{f.name} duplicate title")
        titles.add(p.title)
        if d:
            check(d.group(1) not in descs, f"{f.name} duplicate description")
            descs.add(d.group(1))
        check('property="og:image"' in s, f"{f.name} og image")
        for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
            try: json.loads(m)
            except Exception as e: errors.append(f"{f.name} bad JSON-LD {e}")
    if slug in ("unlock", "404"):
        check('content="noindex"' in s, f"{f.name} should be noindex")
    for link in p.links:
        if link.startswith(("http", "mailto:", "#", "data:")):
            continue
        path = link.split("#")[0].split("?")[0]
        if not path or path.startswith("./") or not path.startswith("/"):
            path = path[2:] if path.startswith("./") else path
            target = ROOT / path if path else ROOT / "index.html"
        else:
            target = ROOT / path.lstrip("/")
        cands = [target, Path(str(target) + ".html"), target / "index.html"]
        check(any(c.is_file() for c in cands), f"{f.name} broken link {link}")

sm = (ROOT / "sitemap.xml").read_text()
locs = re.findall(r"<loc>([^<]+)</loc>", sm)
check(sorted(locs) == sorted(f"{ORIGIN}/{s}" for s in PAGES), f"sitemap {locs}")
check(ORIGIN in (ROOT / "robots.txt").read_text(), "robots sitemap")

cfg = (ROOT / "config.js").read_text()
check("price: 15" in cfg, "price")
m = re.search(r'checkoutUrl: "([^"]*)"', cfg)
check(m is not None, "checkout url missing")

for f in ["app.js", "questions.js", "config.js", "license.js", "unlock.js", "formulas.js", "sw.js", "subelements.js"]:
    r = subprocess.run(["node", "--check", str(ROOT / f)], capture_output=True, text=True)
    check(r.returncode == 0, f"{f} syntax: {r.stderr[:200]}")

print("errors:", len(errors))
for e in errors:
    print(" -", e)
sys.exit(1 if errors else 0)
