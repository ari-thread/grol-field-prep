import html, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "GROL Field Prep"
FCC_EXAMS = "https://www.fcc.gov/wireless/bureau-divisions/mobility-division/commercial-radio-operator-license-program/examinations"

NAV = [("./fcc-grol-practice-test.html", "Practice test"), ("./fcc-element-1-mrop-study-guide.html", "Element 1"),
       ("./fcc-element-3-study-guide.html", "Element 3"), ("./grol-electronics-formulas.html", "Formulas"), ("./index.html", "Study app")]

MORE = """<section><h2>More GROL and MROP study pages</h2><ul>
<li><a href="./index.html">GROL Field Prep practice app</a></li>
<li><a href="./fcc-grol-practice-test.html">FCC GROL practice test: Elements 1 and 3</a></li>
<li><a href="./fcc-element-1-mrop-study-guide.html">Element 1 study guide (Marine Radio Operator Permit)</a></li>
<li><a href="./fcc-element-3-study-guide.html">Element 3 study guide (General Radiotelephone)</a></li>
<li><a href="./mrop-vs-grol.html">MROP vs GROL: which license do you need?</a></li>
<li><a href="./grol-electronics-formulas.html">Electronics formula calculator</a></li>
<li><a href="./sources.html">Sources</a></li>
</ul></section>"""

FOOTER = """<footer class="footer"><div><strong>GROL FIELD PREP</strong>
<p>Independent study aid. Not affiliated with or endorsed by the Federal Communications Commission or any Commercial Operator License Examination Manager (COLEM). The official exams are taken through an FCC-approved COLEM.</p></div>
<nav aria-label="Study pages"><a href="./index.html">Study app</a><a href="./fcc-grol-practice-test.html">FCC GROL practice test</a><a href="./fcc-element-1-mrop-study-guide.html">Element 1 study guide</a><a href="./fcc-element-3-study-guide.html">Element 3 study guide</a><a href="./mrop-vs-grol.html">MROP vs GROL</a><a href="./grol-electronics-formulas.html">Formula calculator</a><a href="./sources.html">Sources (last checked December 30, 2026)</a><a href="./unlock.html">Restore a Pro purchase</a></nav></footer>"""

def esc(s):
    return html.escape(s, quote=True)

def strip_tags(s):
    import re
    return html.unescape(re.sub("<[^>]+>", "", s))

def faq_html(faqs):
    if not faqs:
        return ""
    return '<section class="faq"><h2>Frequently asked questions</h2>' + "".join(
        f"<details open><summary>{esc(q)}</summary><p>{a}</p></details>" for q, a in faqs) + "</section>"

def page(slug, title, desc, kicker, h1, lede, body, faqs=(), extra_head="", more=True):
    url = "{{ORIGIN}}/" + slug
    graph = [{
        "@type": "Article", "headline": h1, "description": desc, "mainEntityOfPage": url, "url": url,
        "datePublished": "2026-12-30", "dateModified": "2026-12-30", "inLanguage": "en",
        "author": {"@type": "Organization", "name": SITE, "url": "{{ORIGIN}}/"},
        "publisher": {"@type": "Organization", "name": SITE, "url": "{{ORIGIN}}/"}}]
    if faqs:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}} for q, a in faqs]})
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=1, ensure_ascii=False).replace("</", "<\\/")
    nav = "".join(f'<a href="{h}">{t}</a>' for h, t in NAV)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="index, follow">
<meta name="theme-color" content="#0f2a3d">
<meta property="og:type" content="article">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:site_name" content="{SITE}">
<meta property="og:image" content="{{{{ORIGIN}}}}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="./favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="./styles.css">
{extra_head}
<script type="application/ld+json">
{ld}
</script>
<link rel="canonical" href="{url}"><meta property="og:url" content="{url}">
</head>
<body>
<a class="skip" href="#content">Skip to content</a>
<header class="topbar"><div class="top-inner"><a class="brand" href="./index.html"><span class="brand-mark">GROL</span><span>FIELD PREP</span></a><nav class="main-nav" aria-label="GROL pages">{nav}</nav></div></header>
<main class="guide" id="content">
<p class="kicker">{esc(kicker)}</p>
<h1>{esc(h1)}</h1>
<p class="lede">{lede}</p>
{body}
{faq_html(faqs)}
{MORE if more else ""}
</main>
{FOOTER}
  <!-- Cloudflare Web Analytics -->
  <script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "f214527b45974b1ab347b07a97c5fcac", "send": {{"to": "https://608fieldprep.com/cdn-cgi/rum?"}}}}' crossorigin="anonymous"></script>
  <!-- End Cloudflare Web Analytics -->
</body>
</html>
"""
