#!/usr/bin/env python3
"""Build questions.js (and parsed JSON) from the FCC Element 1 and Element 3 question pool texts.

Sources (kept in questions_src/, not deployed):
- FCC Element 1 pool: https://www.fcc.gov/file/11789/download (approved 25 June 2009)
- FCC Element 3 pool: https://www.fcc.gov/file/11790/download (approved 25 June 2009)
The pool text files element1.txt and element3.txt are the FCC pool documents converted to plain text
(as distributed in the Debian fccexam 1.0.7 source package). They are checked against text extracted
directly from the FCC files by tools/verify_sources.py.
"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "questions_src"))
sys.path.insert(0, str(ROOT / "tools"))
from compare_sources import parse_txt
import explanations as ex

FIGURES = {
 "3-10B4": "fig-3B1.png", "3-10B5": "fig-3B2.png", "3-12B6": "fig-3B3.png",
 "3-20C2": "fig-3C4.png", "3-20C3": "fig-3C4.png", "3-20C4": "fig-3C5.png", "3-20C5": "fig-3C5.png",
 "3-30D6": "fig-3D6.png", "3-32D1": "fig-3D7.png", "3-32D2": "fig-3D8.png", "3-32D4": "fig-3D9.png",
 "3-32D5": "fig-3D10.png", "3-32D6": "fig-3D11.png", "3-35E2": "fig-3E12.png", "3-35E3": "fig-3E13.png",
 "3-35E5": "fig-3E14.png", "3-43F6": "fig-3F15.jpg", "3-50F5": "fig-3F15.jpg", "3-47F2": "fig-3F16.png",
 "3-58H1": "fig-3H17.png", "3-58H2": "fig-3H17.png",
}

def clean(s):
    s = re.sub(r"\s+", " ", s).strip()
    return s

def fix_symbols(qid, s):
    # The plain-text conversion spelled out symbols that the FCC PDF prints as symbols.
    if qid in ("3-1A5", "3-12B1"):
        s = re.sub(r"\bpi\b", "π", s)
    s = re.sub(r"\b(\d+(?:\.\d+)?) uF\b", r"\1 μF", s)
    s = re.sub(r"(\d) us\b", r"\1 μs", s)
    s = s.replace("+/- ", "± ")
    if qid == "3-96P2":
        # The plain-text conversion dropped a digit: the FCC PDF (page 100) prints choice B as "AOR-W at 85 deg W".
        s = s.replace("AOR-W at 8 deg W", "AOR-W at 85 deg W")
    if qid == "1-23D6":
        s = s.replace("1/4 watt", "¼ watt")
    return s

def sub_key(el, sub):
    s = sub.replace("3-", "").replace("3", "") if el == "3" else sub
    return f"e{el}-{s}"

out = []
subs = {}
for el in ("1", "3"):
    qs, keys, sublist = parse_txt(str(ROOT / "questions_src" / f"element{el}.txt"))
    order = {s["id"]: n for n, s in enumerate(sublist)}
    for s in sublist:
        m = re.search(r"(\d+) Exam Questions", s["info"])
        subs[sub_key(el, s["id"])] = {"element": int(el), "name": s["name"].strip(), "examQuestions": int(m.group(1))}
    def sort_id(k):
        m = re.match(r"\d-(\d+)([A-Z])(\d+)", k)
        return (int(m.group(1)), int(m.group(3)))
    for qid in sorted(qs, key=sort_id):
        v = qs[qid]
        item = {
            "id": qid,
            "element": int(el),
            "section": sub_key(el, v["sub"]),
            "topic": f"{v['topic'][0]}. {v['topic'][1].strip()}",
            "topicNum": v["topic"][0],
            "question": fix_symbols(qid, clean(v["q"])),
            "choices": [fix_symbols(qid, clean(v["choices"][c])) for c in "ABCD"],
            "answerIndex": "ABCD".index(keys[qid]),
            "official": True,
        }
        if qid in FIGURES:
            item["figure"] = "figures/" + FIGURES[qid]
        if qid in ex.MATH:
            item["explanation"] = ex.MATH[qid][1]
            item["explanationKind"] = "calculation"
        elif qid in ex.RULES:
            item["explanation"] = ex.RULES[qid]
            item["explanationKind"] = "rule"
        if qid in ex.NOTES:
            item["ruleNote"] = ex.NOTES[qid]
        out.append(item)

# Free set: 2 questions from each key topic, spread through the topic (the 2nd and 5th of 6).
from collections import defaultdict
by_topic = defaultdict(list)
for q in out:
    by_topic[(q["element"], q["topicNum"])].append(q)
for lst in by_topic.values():
    lst[1]["free"] = True
    lst[4]["free"] = True
for q in out:
    q.setdefault("free", False)

body = json.dumps(out, indent=1, ensure_ascii=False)
js = ("// FCC commercial radio operator question pools, Element 1 and Element 3 (approved 25 June 2009).\n"
      "// Official questions, answer choices and answer keys published by the FCC. U.S. government work, public domain.\n"
      "// Explanations and rule notes were written for this site; see sources.html.\n"
      '(function (root) {\n  "use strict";\n  const questions = ' + body + ";\n"
      "  if (typeof module !== \"undefined\" && module.exports) module.exports = questions;\n"
      "  else root.GROL_QUESTIONS = questions;\n"
      "})(typeof window !== \"undefined\" ? window : globalThis);\n")
(ROOT / "questions.js").write_text(js)
(ROOT / "questions_src" / "parsed_questions.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
(ROOT / "subelements.json").write_text(json.dumps(subs, indent=1, ensure_ascii=False))
from collections import Counter
print(len(out), Counter(q["element"] for q in out), "free", Counter((q["element"], q["free"]) for q in out))
print("explained", Counter(q.get("explanationKind") for q in out), "figures", sum("figure" in q for q in out))
print({k: v["examQuestions"] for k, v in subs.items()}, sum(v["examQuestions"] for v in subs.values()))
