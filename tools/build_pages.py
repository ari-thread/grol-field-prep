#!/usr/bin/env python3
"""Generate the static study pages."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from pages_common import page, esc, FCC_EXAMS

ROOT = Path(__file__).resolve().parent.parent
Q = json.loads((ROOT / "questions_src" / "parsed_questions.json").read_text())
SUBS = json.loads((ROOT / "subelements.json").read_text())
LETTERS = "ABCD"

def outline_table(el):
    rows = []
    for k, v in SUBS.items():
        if v["element"] != el:
            continue
        topics = []
        for q in Q:
            if q["section"] == k and q["topic"] not in topics:
                topics.append(q["topic"])
        n = sum(1 for q in Q if q["section"] == k)
        rows.append(f"<tr><td>{esc(k.split('-')[1])}</td><td>{esc(v['name'])}</td><td>{v['examQuestions']}</td><td>{n}</td><td>{esc('; '.join(topics))}</td></tr>")
    return ('<div class="table-wrap"><table><thead><tr><th>Subelement</th><th>Title</th><th>Exam questions</th><th>Pool questions</th><th>Key topics</th></tr></thead><tbody>'
            + "".join(rows) + "</tbody></table></div>")

def q_block(q, n):
    fig = f'<div class="figure"><img src="./{esc(q["figure"])}" alt="FCC figure referred to in question {esc(q["id"])}" loading="lazy"></div>' if q.get("figure") else ""
    ch = "".join(f'<li>{esc(c)}</li>' for c in q["choices"])
    ex = f'<p class="explain">{esc(q["explanation"])}</p>' if q.get("explanation") else ""
    note = f'<p class="note-rule"><strong>Current rule note:</strong> {esc(q["ruleNote"])}</p>' if q.get("ruleNote") else ""
    return (f'<div class="card" style="margin:10px 0"><p class="q-meta"><span>{n}.</span><span>{esc(q["id"])}</span><span>Element {q["element"]} {esc(q["section"].split("-")[1])}</span><span>{esc(q["topic"])}</span></p>'
            f'<p><strong>{esc(q["question"])}</strong></p>{fig}<ol type="A">{ch}</ol>'
            f'<details><summary>Show official answer</summary><p>Official answer: <strong>{LETTERS[q["answerIndex"]]}. {esc(q["choices"][q["answerIndex"]])}</strong></p>{ex}{note}</details></div>')

OFFICIAL = f'Questions, choices and answers are the official FCC pool text. The FCC publishes both pools free on its <a href="{FCC_EXAMS}" rel="noopener" target="_blank">commercial operator examinations page</a>.'

# ---------- practice test page ----------
free1 = [q for q in Q if q["element"] == 1 and q["free"]]
free3 = [q for q in Q if q["element"] == 3 and q["free"]]
sample = []
for sec in [k for k in SUBS]:
    lst = [q for q in Q if q["section"] == sec and q["free"] and not q.get("figure")]
    if lst:
        sample.append(lst[0])
sample1 = [q for q in sample if q["element"] == 1]
sample3 = [q for q in sample if q["element"] == 3]
# add two figure questions to show figures
figs = [q for q in Q if q.get("figure") and q["free"]][:2]
sample3 += figs

practice_body = f"""
<div class="table-wrap"><table><thead><tr><th>License</th><th>Written elements</th><th>Questions</th><th>To pass</th></tr></thead><tbody>
<tr><td>Marine Radio Operator Permit (MROP)</td><td>Element 1</td><td>24</td><td>18 (75%)</td></tr>
<tr><td>General Radiotelephone Operator License (GROL)</td><td>Elements 1 and 3</td><td>24 and 100</td><td>18 of 24, and 75 of 100</td></tr>
</tbody></table></div>
<p>Source: <a href="{FCC_EXAMS}" rel="noopener" target="_blank">FCC, Examinations</a>. The FCC notes that it may change the number of questions or the number needed to pass by public notice.</p>
<p><a class="btn primary" href="./index.html">Open the practice app</a> <a class="btn" href="./index.html?practice=e1#practice">Practice Element 1</a> <a class="btn" href="./index.html?practice=e3#practice">Practice Element 3</a></p>

<h2>How the practice exams are built</h2>
<p>Each pool is divided into subelements, and each subelement lists how many key topics it has and how many exam questions it contributes. In both pools those two numbers are equal, so a practice exam here takes one question from each key topic: 24 key topics for Element 1 and 100 for Element 3. Choices stay in the official A to D order.</p>

<h2>Free sample questions with official answers</h2>
<p>{OFFICIAL} Open “Show official answer” under each question. Explanations appear only where the result can be checked by calculation or by citing the current rule.</p>
<h3>Element 1 sample</h3>
{"".join(q_block(q, i + 1) for i, q in enumerate(sample1))}
<h3>Element 3 sample</h3>
{"".join(q_block(q, i + 1) for i, q in enumerate(sample3))}

<h2>Free and Pro</h2>
<p>The free app includes {len(free1)} Element 1 questions and {len(free3)} Element 3 questions, two from each key topic, plus a 12-question diagnostic. GROL Field Prep Pro ($15, paid once) adds the full bank of {sum(1 for q in Q if q['element']==1)} Element 1 and {sum(1 for q in Q if q['element']==3)} Element 3 questions, full-length practice exams, missed-question review with spaced repetition, weak-area review, progress history, and a printable sheet of missed questions.</p>
"""
practice_faqs = [
 ("How many questions are on the FCC Element 1 and Element 3 exams?", "Element 1 has 24 questions and you need at least 18 correct. Element 3 has 100 questions and you need at least 75 correct, according to the FCC examinations page."),
 ("Are these the official FCC questions?", f'Yes. The questions, choices and answers come from the FCC Element 1 and Element 3 question pools approved June 25, 2009. The FCC publishes them free on its examinations page.'),
 ("Where do I take the real exam?", "The FCC does not administer these exams. You take them through a Commercial Operator License Examination Manager (COLEM) approved by the FCC."),
]
(ROOT / "fcc-grol-practice-test.html").write_text(page(
 "fcc-grol-practice-test", "FCC GROL Practice Test: Element 1 &amp; Element 3 Questions".replace("&amp;", "&"),
 "Free FCC GROL practice test with official Element 1 and Element 3 questions and answers. Element 1 has 24 questions (18 to pass); Element 3 has 100 (75 to pass).",
 "FCC GROL PRACTICE TEST", "FCC GROL practice test: Element 1 and Element 3",
 "The General Radiotelephone Operator License (GROL) requires written Element 1 and Element 3. Element 1 has 24 questions, with 18 correct to pass. Element 3 has 100 questions, with 75 correct to pass. Below are official sample questions with the FCC answer key.",
 practice_body, practice_faqs))

# ---------- Element 1 ----------
notes = [q for q in Q if q.get("ruleNote")]
notes_html = "".join(f'<h3>{esc(q["id"])}: {esc(q["question"])}</h3><p>Official answer: <strong>{LETTERS[q["answerIndex"]]}. {esc(q["choices"][q["answerIndex"]])}</strong></p><p class="note-rule">{esc(q["ruleNote"])}</p>' for q in notes)
e1_body = f"""
<h2>What Element 1 covers</h2>
<p>The FCC describes Element 1 as basic radio law and operating practice with which every maritime radio operator should be familiar. It is the only written element needed for the Marine Radio Operator Permit, and it is also required for the GROL.</p>
{outline_table(1)}
<p>Each key topic has 6 questions in the pool, 144 in all. A practice exam here takes one question from each of the 24 key topics.</p>
<p><a class="btn primary" href="./index.html?practice=e1#practice">Practice Element 1 questions</a></p>

<h2>Pool questions from 2009 compared with current rules</h2>
<p>The Element 1 pool was approved on June 25, 2009. We compared its Rules &amp; Regulations questions with the current 47 CFR Part 13 and Part 80 (eCFR, up to date as of December 28, 2026). The exam marks the official keyed answer, so the official answer stays as published. Where the present rule reads differently, the question shows this note:</p>
{notes_html}
<p>For the other Rules &amp; Regulations questions, the current rule we checked supports the official answer. Explanations that cite a rule appear with the answer in the practice app.</p>

<h2>Who needs the Marine Radio Operator Permit</h2>
<p>See <a href="./mrop-vs-grol.html">MROP vs GROL</a> for the FCC's description of each license.</p>
"""
(ROOT / "fcc-element-1-mrop-study-guide.html").write_text(page(
 "fcc-element-1-mrop-study-guide", "FCC Element 1 Study Guide for the Marine Radio Operator Permit (MROP)",
 "Study guide for FCC Element 1, the written exam for the Marine Radio Operator Permit: 24 questions, 18 to pass, the pool outline, and notes where 2009 rules questions differ from current rules.",
 "ELEMENT 1 · MROP", "FCC Element 1 study guide (Marine Radio Operator Permit)",
 "Element 1 is a 24-question exam on basic radio law and operating practice, and you need 18 correct to pass. It is the written exam for the Marine Radio Operator Permit and part of the GROL.",
 e1_body, [
  ("How many questions are on FCC Element 1?", "24 questions, and at least 18 must be correct to pass, according to the FCC."),
  ("Is Element 1 only for the MROP?", "No. The GROL requires Element 1 and Element 3, and several GMDSS licenses also require Element 1."),
 ]))

# ---------- Element 3 ----------
e3_body = f"""
<h2>What Element 3 covers</h2>
<p>The FCC describes Element 3 as electronic fundamentals and techniques required to adjust, repair, and maintain radio transmitters and receivers. The exam draws questions from operating procedures, radio wave propagation, radio practice, electrical principles, circuit components, practical circuits, signals and emissions, and antennas and feed lines.</p>
{outline_table(3)}
<p>Each key topic has 6 questions in the pool, 600 in all. A practice exam here takes one question from each of the 100 key topics. Questions that refer to a figure show the figure from the FCC pool.</p>
<p><a class="btn primary" href="./index.html?practice=e3#practice">Practice Element 3 questions</a> <a class="btn" href="./grol-electronics-formulas.html">Formula calculator</a></p>

<h2>Formulas worth knowing</h2>
<ul>
<li>Ohm's law: <span class="formula">E = I × R</span>, <span class="formula">I = E / R</span>, <span class="formula">R = E / I</span></li>
<li>Power: <span class="formula">P = E × I</span>, <span class="formula">P = I² × R</span>, <span class="formula">P = E² / R</span></li>
<li>Inductive reactance: <span class="formula">XL = 2πfL</span></li>
<li>Capacitive reactance: <span class="formula">XC = 1 / (2πfC)</span></li>
<li>Resonance: <span class="formula">f = 1 / (2π√(LC))</span></li>
<li>Series impedance: <span class="formula">Z = √(R² + (XL − XC)²)</span></li>
</ul>
<p>The <a href="./grol-electronics-formulas.html">formula calculator</a> works these out and also covers decibels and SWR.</p>
"""
(ROOT / "fcc-element-3-study-guide.html").write_text(page(
 "fcc-element-3-study-guide", "FCC Element 3 Study Guide: General Radiotelephone Operator License",
 "Study guide for FCC Element 3, the General Radiotelephone exam: 100 questions, 75 to pass, the subelement outline with key topics, and the main electronics formulas.",
 "ELEMENT 3 · GROL", "FCC Element 3 study guide (General Radiotelephone)",
 "Element 3 is a 100-question exam on electronic fundamentals and techniques for adjusting, repairing, and maintaining radio transmitters and receivers. You need 75 correct to pass.",
 e3_body, [
  ("How many questions are on FCC Element 3?", "100 questions, and at least 75 must be correct to pass, according to the FCC."),
  ("How many questions are in the Element 3 pool?", "The pool approved June 25, 2009 has 600 questions in 100 key topics."),
 ]))

# ---------- MROP vs GROL ----------
TYPES = "https://www.fcc.gov/wireless/bureau-divisions/mobility-division/commercial-radio-operator-license-program/commercial-0"
PROG = "https://www.fcc.gov/wireless/bureau-divisions/mobility-division/commercial-radio-operator-license-program"
vs_body = f"""
<div class="table-wrap"><table><thead><tr><th></th><th>Marine Radio Operator Permit (MROP)</th><th>General Radiotelephone Operator License (GROL)</th></tr></thead><tbody>
<tr><td>Written exams</td><td>Element 1</td><td>Element 1 and Element 3</td></tr>
<tr><td>Pass marks</td><td>18 of 24</td><td>18 of 24, and 75 of 100</td></tr>
<tr><td>Main use, per the FCC</td><td>Operating radiotelephone stations aboard certain vessels, and certain aviation and coast radiotelephone stations</td><td>Adjusting, maintaining, or internally repairing FCC licensed radiotelephone transmitters in the aviation, maritime, and international fixed public radio services; also all MROP operating authority</td></tr>
<tr><td>Term</td><td>Lifetime of the holder</td><td>Lifetime of the holder</td></tr>
</tbody></table></div>

<h2>Marine Radio Operator Permit</h2>
<p>The FCC says MROPs are required to operate radiotelephone stations aboard certain vessels that sail the Great Lakes; aboard vessels of more than 300 gross tons and vessels which carry more than six passengers for hire in the open sea or any tidewater area of the United States; and to operate certain aviation radiotelephone stations and certain coast radiotelephone stations. (<a href="{TYPES}" rel="noopener" target="_blank">FCC, Types of Licenses</a>)</p>

<h2>General Radiotelephone Operator License</h2>
<p>The FCC says a GROL is required to adjust, maintain, or internally repair FCC licensed radiotelephone transmitters in the aviation, maritime, and international fixed public radio services. It conveys all of the operating authority of the MROP. It is also required to operate any compulsorily equipped ship radiotelephone station operating with more than 1500 watts of peak envelope power, and voluntarily equipped ship and aeronautical (including aircraft) stations with more than 1000 watts of peak envelope power. (<a href="{TYPES}" rel="noopener" target="_blank">FCC, Types of Licenses</a>)</p>
<p>In short: if your work is operating a marine radio that requires a permit, the MROP may be the license involved. If your work is adjusting, maintaining, or internally repairing the transmitters listed above, the FCC points to the GROL. Check the FCC pages for your own situation, because the rules depend on the station and vessel.</p>

<h2>When a commercial operator license is not needed</h2>
<p>The FCC lists cases where no commercial operator license is needed to operate, including ship stations operating only on VHF that do not travel to foreign ports or make international communications, unless the vessel carries more than six passengers for hire or is larger than 300 gross tons and required by law to carry a radio station for safety purposes. It also says no commercial operator license is needed to operate, repair, or maintain two-way land mobile radio equipment. (<a href="{PROG}" rel="noopener" target="_blank">FCC, Commercial Radio Operator License Program</a>)</p>

<h2>How to get licensed</h2>
<p>The FCC does not administer commercial operator license examinations. You pass the exam through an FCC-approved Commercial Operator License Examination Manager (COLEM), which issues a Proof of Passing Certificate. You then apply with FCC Form 605 through the Universal Licensing System, unless the COLEM files for you. (<a href="https://www.fcc.gov/wireless/bureau-divisions/mobility-division/commercial-radio-operator-license-program/commercial" rel="noopener" target="_blank">FCC, COLEMs and Fees</a>)</p>
"""
(ROOT / "mrop-vs-grol.html").write_text(page(
 "mrop-vs-grol", "MROP vs GROL: Which FCC Commercial Radio License Do You Need?",
 "Plain comparison of the FCC Marine Radio Operator Permit (Element 1) and General Radiotelephone Operator License (Elements 1 and 3), based on the FCC's license descriptions.",
 "LICENSE GUIDE", "MROP vs GROL: which FCC license do you need?",
 "The Marine Radio Operator Permit (MROP) needs Element 1. The General Radiotelephone Operator License (GROL) needs Element 1 and Element 3. The GROL adds authority to adjust, maintain, or internally repair certain FCC licensed transmitters, and includes the MROP's operating authority.",
 vs_body, [
  ("Does the GROL include the MROP?", "Yes. The FCC says the GROL conveys all of the operating authority of the Marine Radio Operator Permit."),
  ("Do these licenses expire?", "The FCC says both the MROP and the GROL are issued for the holder's lifetime."),
 ]))
print("pages written")
