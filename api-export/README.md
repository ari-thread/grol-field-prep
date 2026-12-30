# GROL Field Prep: API export

Not deployed.

- `grol-questions.json`: 744 official FCC questions in the PracticeQuestion schema (`id`, `section`, `topic`, `question`, `choices`, `answerIndex`, `explanation`, `citation`) plus `element`, `topicNum`, `official`, `free`, and optional `figure`, `ruleNote`, `explanationKind`. `explanation` is filled only where checked by calculation or by a cited rule. `ruleNote` marks Element 1 questions where the current rule differs from the 2009 pool; `answerIndex` stays the official key.
- `grol-reference.json`: exam structure and pass marks, pool sizes, subelements with exam question counts, formula list, source URLs and retrieval date.

## Proposed endpoints

1. `GET /v1/grol/questions?element=1|3&section=&topic=&n=1..20&seed=` : official questions with choices and the official answer. Free sample at `/v1/grol/sample`.
2. `GET /v1/grol/question?id=3-10B4` : one official question.
3. `GET /v1/grol/exam?element=1|3&seed=` : a practice exam drawn one question per key topic (24 or 100), with the pass mark.
4. `GET /v1/grol/structure` : elements, subelements, counts and pass marks.
5. `GET /v1/grol/formula?id=xl|xc|resonance|db-power|db-voltage|swr|ohm&...` : formula calculation.
