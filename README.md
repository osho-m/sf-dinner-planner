# SF Dinner Planner

A multi-agent planner for group dinners in San Francisco. You tell it where, when, how many people and what everyone can eat, and it suggests three restaurants. For each one it shows what it checked and where each fact came from. For anything it couldn't confirm, it gives you the number to call and what to ask.

**Live demo:** https://sf-dinner-planner.onrender.com (free tier, so the first request after a quiet spell takes about 50 seconds to wake the server)

![Planner result for 8 people, halal and gluten-free, Bayview, Christmas night](docs/screenshot.png)

![Demo: Input: 8 people, halal and gluten-free; Result: picks, and what is unconfirmed; How it got there. Sources: Screenshot already committed in this repo.](demo-workflow.gif)

## Why I built it this way

A wrong restaurant suggestion for a big group is expensive: eight people show up and the place is closed, or there's nothing the celiac friend can eat. So I wanted every claim to be checkable.

The planner starts with its own list of 700 SF restaurants from OpenStreetMap (every one in the city that lists both a website and a phone). A GitHub Action refreshes the list every Monday. Each row has a website, a phone number, hours, diet tags and the date it was last checked. It only goes to the web when that list has a gap (missing diet info, a holiday, too few places nearby), and it logs why for each call.

It doesn't guess. Each requirement on each pick gets a status: confirmed from the listing, confirmed from the restaurant's own website (with the quote), listed but possibly out of date, not confirmed, or contradicted. Anything unconfirmed shows up in the answer as "I couldn't confirm X, call Y".

When a model is slow, down or returns junk, the next model takes over, and the last fallback is plain code. There are switches in the UI that break things on purpose so you can watch this happen.

I wrote the evals first: 28 test cases, with the pass criteria fixed before the first run. Code graders check every answer, an LLM judge scores the writing, human labels check the judge, and a regression gate fails the build if anything gets worse.

## How it works

```mermaid
flowchart LR
  F[Form answers] --> P[Planner<br/>hard rules vs preferences]
  P --> R[Retriever<br/>restaurant list]
  R --> C{Checker<br/>is the list enough?}
  C -- yes --> S[Selector]
  C -- "no: unknown diet, holiday,<br/>too few places" --> W[Web researcher<br/>search, fetch, quote]
  W --> S
  S --> K[Caller<br/>call scripts]
  K --> WR[Writer<br/>one voice, checked in code]
  WR --> U[Answer + trace]
```

| Agent | What it does | Kind |
|---|---|---|
| Planner | Turns the form into hard requirements and preferences, and reads free-text notes like "my sister is celiac" | code + small model |
| Retriever | Filters the list by area and scores on diet, hours, cuisine and style | code |
| Checker | Labels every requirement on every candidate and decides whether the web is needed | code |
| Web researcher | Reads the restaurant's own site and keeps a fact only with a verbatim quote from the page | bounded loop + model |
| Discovery | Finds places the list lacks when the area is thin | search + model |
| Caller | Writes what to ask on the phone for everything still unconfirmed | code |
| Writer | Writes the final message in one consistent voice | model, then template |

I only used models where the problem is language. Questions about fields (is it in Bayview, is it tagged halal, is it open at 7pm on the 25th) are answered in code, since code gets those right every time.

Each step has an ordered list of models: Claude Sonnet or Haiku first, then a free Gemini model, then a deterministic fallback. Every step has its own timeout, a circuit breaker and schema checks. If a model names a restaurant it wasn't given or drops a phone number, that counts as a failure and the next tier runs.

## Evals

| | |
|---|---|
| Test cases | 28 (happy path, diet conflicts, holidays, hours, thin areas, honest declines, prompt injection in notes, injected failures) |
| Code graders | 11 rules on every case, plus each case's own expectations |
| LLM judge | Claude Opus with a rubric for honesty, fit and clarity, checked against human labels (agreement and Cohen's kappa) |
| Regression gate | Fails CI on a regression, a hard-rule failure or a judge-score drop |
| Current result | 28/28 on the deterministic tiers, 30 unit tests, CI green |

The gate history is in [evals/results/gate-log.md](evals/results/gate-log.md). The first run passed 25 of 28. One of my fixes caused a regression, and the gate failed the build. Reading traces by hand found three problems the graders missed, and each became a permanent test. The first live deploy found three more (slow search, no diet confirmed, a misleading fallback count), fixed in v7. The first weekly refresh (175 to 700 places) failed the gate on 3 cases, and one of them was a real crash that only showed up with the bigger data. The refresh workflow puts new data on a branch, so it never reached main; it's fixed in v10.

There are also things the evals can't measure yet, like live LLM quality (I had no API key while building), real web pages, whether the source data is still true, and taste. They're listed in [NOTES.md](NOTES.md#what-these-evals-cannot-see).

## Tech

Python 3.12, FastAPI, Pydantic, httpx, the Anthropic SDK, the Gemini REST API, pytest, ruff, GitHub Actions, Docker and Render. The front end is one HTML file with no framework.

## Run it locally

```bash
pip install -r requirements.txt
export GEMINI_API_KEY=...      # optional, free tier
export ANTHROPIC_API_KEY=...   # optional
make serve                     # http://localhost:8000
```

Without any keys, the deterministic tiers answer and everything still runs.

| Command | What it does |
|---|---|
| `make test` | Unit tests, including tests that feed in bad model output and check that it is rejected |
| `make eval-offline` | All 28 cases with replayed web recordings. Runs anywhere, no keys |
| `make eval` | The same cases with the models on, plus the judge |
| `make gate RUN=evals/results/<run>` | Exits 1 on any regression against the baseline |
| `make kb` | Rebuilds the restaurant list from OpenStreetMap |

Settings: `WEB_MODE=live|replay|off`, `BRAVE_API_KEY` (better search than DuckDuckGo), `PLANNER_LLM=off`, `ALLOW_FAULTS=0` (hides the failure switches).

## Where things are

```
app/pipeline.py      the orchestrator
app/agents/          one file per agent
app/llm.py           model routing, timeouts, circuit breaker, fault injection
app/voice.py         the voice rules, checked on every message
app/tools/web.py     search and fetch (live, replay or off)
web/index.html       the UI
kb/                  restaurant list: ingest, build, diff, sample, stats
evals/               cases, graders, judge, gate, results
.github/workflows/   CI, weekly KB refresh, on-demand LLM evals
NOTES.md             design choices and trade-offs
```

Restaurant data © OpenStreetMap contributors, ODbL.

## License

Code is All Rights Reserved, see [LICENSE](LICENSE). The OpenStreetMap data stays under ODbL.
