#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from pages_common import page
ROOT = Path(__file__).resolve().parent.parent
body = """
<p>Last checked December 30, 2026.</p>
<h2>Question pools</h2>
<ul>
<li><a href="https://www.fcc.gov/wireless/bureau-divisions/mobility-division/commercial-radio-operator-license-program/examinations" rel="noopener" target="_blank">FCC, Examinations</a>: exam elements, question counts and pass marks, and links to the question pools. The page says Element 1 needs at least 18 of 24 correct and Element 3 needs 75 of 100.</li>
<li><a href="https://www.fcc.gov/file/11789/download" rel="noopener" target="_blank">FCC Commercial Element 1 Question Pool (approved 25 June 2009)</a></li>
<li><a href="https://www.fcc.gov/file/11790/download" rel="noopener" target="_blank">FCC Commercial Element 3 Question Pool (approved 25 June 2009)</a>, including its figures.</li>
<li><a href="https://www.fcc.gov/wireless/bureau-divisions/mobility-division/commercial-radio-operator-license-program/commercial-1" rel="noopener" target="_blank">FCC, Commercial Radio Operator License Program Releases</a>: lists the June 25, 2009 public notice approving new question pools for Elements 1, 3 and 8. Later pool notices listed there cover Elements 7, 7R and 9.</li>
</ul>
<p>The questions, answer choices, answer keys and figures on this site are official FCC material. Works of the U.S. federal government are not subject to copyright protection in the United States (17 U.S.C. § 105). Explanations and rule notes were written for this site. An explanation is shown only where it could be checked by calculation or by citing the current rule; otherwise only the official answer is shown.</p>

<h2>Licenses and rules</h2>
<ul>
<li><a href="https://www.fcc.gov/wireless/bureau-divisions/mobility-division/commercial-radio-operator-license-program/commercial-0" rel="noopener" target="_blank">FCC, Commercial Radio Operator Types of Licenses</a></li>
<li><a href="https://www.fcc.gov/wireless/bureau-divisions/mobility-division/commercial-radio-operator-license-program" rel="noopener" target="_blank">FCC, Commercial Radio Operator License Program</a></li>
<li><a href="https://www.fcc.gov/wireless/bureau-divisions/mobility-division/commercial-radio-operator-license-program/commercial" rel="noopener" target="_blank">FCC, Commercial Operator License Examination Managers (COLEMs) and Fees</a></li>
<li><a href="https://www.ecfr.gov/current/title-47/chapter-I/subchapter-A/part-13" rel="noopener" target="_blank">eCFR, 47 CFR Part 13, Commercial Radio Operators</a></li>
<li><a href="https://www.ecfr.gov/current/title-47/chapter-I/subchapter-D/part-80" rel="noopener" target="_blank">eCFR, 47 CFR Part 80, Stations in the Maritime Services</a></li>
</ul>

<h2>Disclaimer</h2>
<p>GROL Field Prep is an independent study aid. It is not affiliated with or endorsed by the Federal Communications Commission or any COLEM. It does not issue licenses. To obtain a license you must pass the official examination through an FCC-approved COLEM. The FCC does not certify schools or review study materials.</p>
<p>Contact: <a href="mailto:ari.thread1&#64;gmail.com">ari.thread1&#64;gmail.com</a></p>
"""
(ROOT / "sources.html").write_text(page("sources", "Sources | GROL Field Prep",
 "Official FCC and eCFR sources used by GROL Field Prep for the Element 1 and Element 3 question pools, license descriptions and rules, with the date last checked.",
 "SOURCES", "Sources", "The official sources behind the questions, exam facts and license descriptions on this site.", body, more=True))

(ROOT / "404.html").write_text("""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found | GROL Field Prep</title>
<meta name="robots" content="noindex">
<meta name="theme-color" content="#0f2a3d">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/styles.css">
</head>
<body>
<header class="topbar"><div class="top-inner"><a class="brand" href="/"><span class="brand-mark">GROL</span><span>FIELD PREP</span></a></div></header>
<main class="guide">
<h1>Page not found</h1>
<p>That page does not exist. Try one of these:</p>
<ul>
<li><a href="/">GROL Field Prep practice app</a></li>
<li><a href="/fcc-grol-practice-test">FCC GROL practice test</a></li>
<li><a href="/fcc-element-1-mrop-study-guide">Element 1 study guide</a></li>
<li><a href="/fcc-element-3-study-guide">Element 3 study guide</a></li>
<li><a href="/grol-electronics-formulas">Formula calculator</a></li>
</ul>
</main>
<footer class="footer"><p>Independent study aid. Not affiliated with or endorsed by the FCC or any COLEM.</p></footer>
</body>
</html>
""")
print("ok")
