# Sources

Retrieved and checked December 30, 2026. Raw downloads are kept locally in `questions_src/` and are not committed.

## Question pools

- FCC Commercial Element 1 Question Pool (approved 25 June 2009): https://www.fcc.gov/file/11789/download
- FCC Commercial Element 3 Question Pool (approved 25 June 2009), including figures: https://www.fcc.gov/file/11790/download
- FCC, Examinations (elements, counts, pass marks, pool links): https://www.fcc.gov/wireless/bureau-divisions/mobility-division/commercial-radio-operator-license-program/examinations
- FCC, Commercial Radio Operator License Program Releases (DA 09-1417, 25 June 2009): https://www.fcc.gov/wireless/bureau-divisions/mobility-division/commercial-radio-operator-license-program/releases

fcc.gov refused direct downloads from the build machine. The text of both FCC pool files was read on 2026-12-30; the Element 3 extraction stopped partway through key topic 68. The complete pool text came from the Debian package `fccexam` 1.0.7-1 (https://launchpad.net/ubuntu/+source/fccexam), whose README says the pools were downloaded from the FCC and converted to text. `tools/verify_sources.py` compares the site data with that text, compares that text with the FCC extraction where it exists, and compares answer keys with the Anki decks at https://github.com/mschon/anki-decks-fcc-commercial-radio-operator-exams. Figures come from the same package's Element 3 HTML and are mapped by the figure number printed in each question.

The pools, answer keys and figures are works of the U.S. federal government and are not subject to copyright in the United States (17 U.S.C. 105).

## Licenses and rules

- FCC, Commercial Radio Operator Types of Licenses: https://www.fcc.gov/wireless/bureau-divisions/mobility-division/commercial-radio-operator-license-program/commercial-0
- FCC, Commercial Operator License Examination Managers: https://www.fcc.gov/wireless/bureau-divisions/mobility-division/commercial-radio-operator-license-program/commercial-radio-operator-license-examination-managers
- eCFR, 47 CFR Part 13 (as of 2026-12-28): https://www.ecfr.gov/current/title-47/chapter-I/subchapter-A/part-13
- eCFR, 47 CFR Part 80 (as of 2026-12-28): https://www.ecfr.gov/current/title-47/chapter-I/subchapter-D/part-80

## Answer-key check (December 30, 2026)

The Anki cross-check matched 598 of 600 Element 3 answers. The other two, 3-1A5 and 3-96P2, were not mismatches: the Anki answer text is the same as the keyed choice, but written with symbol characters (a doubled pi sign in 3-1A5, degree signs in 3-96P2) that the comparison did not normalize. The FCC Element 3 pool PDF (https://www.fcc.gov/file/11790/download, downloaded again on December 30, 2026) gives 3-1A5: B (XL = 2 pi f L, the standard formula for inductive reactance) and 3-96P2: C. All 600 Element 3 keys on this site match that PDF.

The same PDF check found one wrong answer choice in the plain-text conversion: 3-96P2 choice B reads "AOR-W at 85 deg W" in the FCC PDF (page 100), not "8 deg W". `build_questions.py` now corrects it. The key (C) was not affected.
