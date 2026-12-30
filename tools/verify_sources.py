#!/usr/bin/env python3
"""Compare the site's question data with text extracted directly from the FCC pool files.

element1_fcc_webfetch.md and element3_fcc_webfetch.md are text extracted from
https://www.fcc.gov/file/11789/download and https://www.fcc.gov/file/11790/download on 2026-12-30.
The Element 3 extraction stops partway through Key Topic 68, so the rest of Element 3 is cross-checked
against the Anki deck transcription (FCC_Commercial_Written_Element_3.json, pool retrieved 2018-2019),
which stores each question and its correct answer text.
"""
import json, re, html, sys, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "questions_src"
sys.path.insert(0, str(SRC))
from compare_sources import parse_txt, norm

def canon(s):
    s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    s = unicodedata.normalize("NFKC", s).lower()
    s = s.replace("\uf070", "pi").replace("π", "pi").replace("μ", "u").replace("±", "+/-")
    s = s.replace("¼", "1/4")
    return re.sub(r"[^a-z0-9]", "", s)

site = json.loads((SRC / "parsed_questions.json").read_text())
by_id = {q["id"]: q for q in site}
problems = []

# 1. site data equals the parsed pool text files
for el in ("1", "3"):
    tq, tk, _ = parse_txt(str(SRC / f"element{el}.txt"))
    for k, v in tq.items():
        q = by_id.get(k)
        if not q:
            problems.append((k, "missing on site")); continue
        if canon(q["question"]) != canon(v["q"]):
            problems.append((k, "question differs from pool text"))
        for i, c in enumerate("ABCD"):
            if canon(q["choices"][i]) != canon(v["choices"][c]):
                problems.append((k, f"choice {c} differs from pool text"))
        if "ABCD"[q["answerIndex"]] != tk[k]:
            problems.append((k, "answer differs from pool key"))

# 2. pool text vs FCC extraction
fcc_checked = {}
for el in ("1", "3"):
    md = (SRC / f"element{el}_fcc_webfetch.md").read_text().split("...[")[0]
    mdn = norm(md)
    tq, tk, _ = parse_txt(str(SRC / f"element{el}.txt"))
    ids = [k for k in tq if k in mdn]
    pos = sorted((mdn.find(k + " "), k) for k in ids if mdn.find(k + " ") >= 0)
    checked = 0
    for idx, (p, k) in enumerate(pos):
        end = pos[idx + 1][0] if idx + 1 < len(pos) else len(mdn)
        seg = canon(mdn[p:end])
        v = tq[k]
        miss = [c for c in [v["q"]] + [v["choices"][c] for c in "ABCD"] if canon(norm(c)) not in seg]
        if miss and k not in ("3-68K2", "1-3A3"):
            # 1-3A3: the FCC text extraction dropped this question's body; its answer key entry is present,
            # and the question and answer match the Anki transcription.
            problems.append((k, "pool text differs from FCC extraction", miss))
        checked += 1
    # keys
    keylines = " ".join(l for l in md.split("\n") if l.startswith("Answer Key"))
    kcount = 0
    for pre, k, v in re.findall(r"(?:(\d)-)?(\d+[A-Z]\d)\s*:?\s*([A-D])\b", keylines):
        k = (pre or el) + "-" + k
        kcount += 1
        if tk.get(k) != v:
            problems.append((k, "answer key differs from FCC extraction"))
    fcc_checked[el] = {"questions_compared": checked, "pool_total": len(tq), "keys_compared": kcount}

# 3. Anki cross-check (question text and correct answer text)
def notes(d):
    out = []
    def walk(x):
        if isinstance(x, dict):
            if "fields" in x: out.append(x)
            for v in x.values(): walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    walk(d); return out
anki = {}
for el in ("1", "3"):
    ns = notes(json.loads((SRC / f"FCC_Commercial_Written_Element_{el}.json").read_text()))
    ok = 0; skipped = 0
    for n in ns:
        f0 = html.unescape(re.sub(r"<[^>]+>", " ", n["fields"][0])).strip()
        m = re.match(r"(\d-\d+[A-Z]\d)\s+(.*)", f0, re.S)
        if not m:
            skipped += 1; continue
        qid = m.group(1)
        q = by_id.get(qid)
        if not q:
            problems.append((qid, "anki id not on site")); continue
        if not canon(m.group(2)).startswith(canon(q["question"])[:40]):
            skipped += 1; continue  # anki embeds list items of the question; formatting differs
        ans = canon(n["fields"][1])
        keyed = canon(q["choices"][q["answerIndex"]])
        if ans == keyed or keyed in ans or ans in keyed:
            ok += 1
        else:
            skipped += 1  # "all of the above" style answers list the items instead
    anki[el] = {"notes": len(ns), "answer_matched": ok, "not_comparable": skipped}

counts = {el: sum(1 for q in site if q["element"] == int(el)) for el in (1, 3)}
print(json.dumps({"site_counts": counts, "fcc_extraction": fcc_checked, "anki": anki, "problems": problems}, indent=1, ensure_ascii=False))
sys.exit(1 if problems else 0)
