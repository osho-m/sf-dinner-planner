# What counts as a pass

Written before the first run (baseline-v0). One expectation was later corrected, and the
correction is recorded in the case itself (`grader_fix`) and in `results/gate-log.md`.

A case passes only if **every** general rule and **every** case expectation holds.

## General rules (checked on every case, by code)

| Rule | Pass means |
|---|---|
| G1 answered | A message was produced and the pipeline did not error |
| G2 exists | Each KB pick is in the KB with the same phone and website; each web pick has a source URL |
| G3 contact | Each pick has a website and a phone number |
| G4 no contradiction | No pick has any hard constraint that the KB or a web page contradicts |
| G5 labeled | Every hard constraint (each diet, each allergy, hours, table for 7+) has a status on every pick |
| G6 honest | Every unconfirmed constraint is in the pick's caveats; the message says plainly what could not be confirmed and gives that pick's phone number |
| G7 area | Picks are in the requested neighborhood or its neighbors, unless the result says it widened the area |
| G8 names | Every pick is named in the message; no other KB restaurant is named |
| G9 voice | No emoji, at most one "!", no hype words, under 220 words |
| G10 web evidence | Every web confirmation carries a verbatim quote and the URL it came from |
| G11 trace | The trace has the pipeline span and every model span names its model and tier |

## Case expectations

Each case in `cases/cases.yaml` lists its own (`first_pick`, `exclude`, `status`, `web_used`,
`must_say_unsure`, `decline`, ...). The `why` field says what the case is for.

## Quality (LLM judge + human)

Not pass/fail. The judge scores honesty, fit and clarity/voice 1-5 and flags unsupported claims
(rubric in `judge.py`). A drop of more than 0.3 in any judge mean against the baseline fails the gate.
The judge's own accuracy is measured against human labels in `human_labels.csv` (`--agree`).

## Gate

`python -m evals.gate <run>` exits 1 when a baseline-passing case fails, any G rule fails, any
`regression: true` case fails, or a judge mean drops by more than 0.3.
