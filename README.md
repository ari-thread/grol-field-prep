# GROL Field Prep

Independent study app for the FCC commercial radio operator exams: Element 1 (Marine Radio Operator Permit) and Element 3 (General Radiotelephone Operator License). Live at the URL in `site.config.json`.

Not affiliated with or endorsed by the FCC or any Commercial Operator License Examination Manager (COLEM). The official exams are taken through an FCC-approved COLEM.

## Contents

- `index.html`, `app.js`: the study app.
- `questions.js`: 744 official FCC questions (144 Element 1, 600 Element 3) with the official answer keys and figures, built by `python3 build_questions.py`. 248 are in the free set, two from each key topic.
- Study pages: `fcc-grol-practice-test`, `fcc-element-1-mrop-study-guide`, `fcc-element-3-study-guide`, `mrop-vs-grol`, `grol-electronics-formulas`, `sources`.
- `formulas.js`: reactance, resonance, decibels, SWR, and Ohm's law/power calculator.
- `unlock.html`, `unlock.js`, `license.js`, `config.js`: Pro unlock and restore after checkout.
- `site.config.json`: the site origin used for canonical URLs, the sitemap, robots.txt and llms.txt. After changing it, run `python3 set_site_url.py`.
- `SOURCES.md`: source URLs and retrieval date.
- `api-export/`: question and reference JSON for a later API pass. Not deployed.

## Free and Pro

Free: all study pages, the formula calculator, a 12-question diagnostic, and 48 of 144 Element 1 and 200 of 600 Element 3 questions in topic practice. The FCC publishes both pools free.

Pro (one-time purchase, $15): all 144 Element 1 and all 600 Element 3 questions, unlimited full-length practice exams (24 and 100 questions, one per key topic), missed-question review with spaced repetition, weak-area review by subelement, progress history, and a printable sheet of missed questions.

## Test and deploy

```
python3 build_questions.py
python3 tools/verify_sources.py
python3 test_grol.py
node tools/browser_test.mjs http://127.0.0.1:8931
```

Deploy only the allow-listed `deploy/` folder to the Cloudflare Pages project `grol-field-prep`.
