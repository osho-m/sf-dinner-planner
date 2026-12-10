# Choices note

Notes on what I built for the SF dinner planner, the calls I made along the way, how I tested it, and what I'd do with more time.

## 1. Shape of the system

I went with a fixed workflow that has one bounded loop in it, the web researcher. Most of what the planner has to decide is a question about a field (which neighborhood, which diet tag, what hours), and plain code gets those right every time. I only used a model where the problem is language: reading free-text notes, pulling a quote out of a web page, and writing the final message.

| Agent | Kind | Job | If it fails |
|---|---|---|---|
| Planner | code + small model | Splits the form into hard constraints and preferences. The model only reads the notes field ("my sister is celiac") | Falls back to a keyword reader. The model can add a constraint, but it can't remove one the keywords found |
| Retriever | code | Filters by area, drops anything contradicted, then scores on diet tags, hours, cuisine and style | n/a |
| Checker | code | Gives every hard constraint on every candidate a status (`confirmed_kb`, `confirmed_web`, `stale_kb`, `unknown`, `contradicted`) and decides whether the web is needed | n/a |
| Web researcher | search, fetch, extract (bounded) | Tries to settle unknown or stale fields from the restaurant's own site, then from search results. Max 4 places per request, 3 fetches per place | The field stays `unknown`. Nothing gets guessed |
| Discovery | search, fetch, extract | Looks for places the KB doesn't have, when fewer than 2 usable places are left or none fits every diet. A web place only counts if its own page lists a phone number | Dropped |
| Caller | code | Writes a call script for anything nobody could confirm. It doesn't dial; that would need consent and a voice stack, which felt out of scope | n/a |
| Writer | model | Writes the message from the structured picks. It never sees raw web text | Next model, then a template with the same voice rules |

Agents pass typed Pydantic objects to each other (`app/contracts.py`), never free text.

The rule I held everything to: a step is allowed to degrade, but it's never allowed to make something up. If a tool or model fails, the field stays `unknown`, and the user sees "I couldn't confirm X, call Y".

## 2. Knowledge base

The data comes from OpenStreetMap via the Overpass API: every `amenity=restaurant` in San Francisco that has both a `website` and a `phone`, which is 700 places. I picked OSM because the ODbL licence allows bulk use, and because it has structured diet tags (`diet:halal=yes/no`), machine-readable opening hours and a `check_date`. Yelp and Google both forbid bulk collection in their terms, so I didn't scrape them.

All 700 are in the repo. My build environment couldn't reach Overpass, so the first version shipped with 175 rows pulled through a data provider. The weekly refresh workflow (`.github/workflows/kb-refresh.yml`) runs on GitHub's network instead: it pulls from Overpass (with two mirrors as backup), rebuilds the KB, writes a diff report of added, removed and changed places, runs the evals against the new data and pushes the result to a `kb-refresh/<date>` branch. A person merges it. It refuses to overwrite the KB if Overpass returns fewer than 100 rows, which happens when the server is overloaded.

Coverage is uneven: the Mission has 70 places, Union Square 55, Bayview 3. Only 140 of the 700 have any diet tag (7 halal, 7 gluten-free), and 371 have a `check_date`. The UI shows the count for whichever neighborhood you pick, and a thin area makes the planner widen the search and go to the web.

Neighborhoods are assigned by the nearest of 40 centroids I entered by hand. DataSF polygons would be more accurate, but that host was blocked from where I was building.

Retrieval is filters plus a score, with no embeddings. With 700 rows and questions that are all about fields, a vector index would add cost without finding anything the filters miss.

### Fields: why each is kept and what it costs

| Field | Why | Cost to keep accurate | Freshness rule |
|---|---|---|---|
| name, website, phone, address | Identity, required by the brief, and lets a person check | Low, rarely changes. Nightly OSM refresh | Refreshed with the snapshot |
| lat/lon → neighborhood | Area filter | Low | Same |
| cuisine | Main preference | Low | Same |
| opening_hours (raw + parsed) | "Open at that time" is a hard constraint | High: hours change, and holidays differ | Trusted for 180 days after `check_date`. Undated rows count as stale. Holidays always need a holiday (PH) rule or a web check |
| diet:* tags | Hard constraints (halal, vegan, gluten-free...) | Medium. Few places are tagged | Trusted for 365 days. `no` excludes the place; a missing tag means unknown |
| reservation, outdoor_seating, wheelchair | Style and group fit | Low | Same as snapshot |
| menu_url | Where the web researcher looks first | Low | Same |
| provenance + check_date per field | So every claim can say where it came from and how old it is | None | n/a |

Some things I left out on purpose. Ratings come from closed sources, go stale fast, and don't help much with "can all of us eat here". Full menus and prices are expensive to keep current and often aren't public, so I store the menu URL and let the researcher read it when needed. Allergen handling can't be confirmed from any listing, so it always goes into a call script. Since I don't store prices, budget doesn't affect ranking, and the answer says so.

### When it goes to the web (`app/agents/checker.py`)

The KB alone is enough only when every hard constraint is `confirmed_kb`. Otherwise the planner goes to the web if a required diet is unknown or stale, if the date is a holiday and the KB has no holiday rule, or if hours are missing or stale. It also searches for new places when fewer than 2 usable places are left or none fits every diet. Allergies and tables for 7 or more are never marked confirmed, because a menu page that says "nut-free" isn't the kitchen telling you so. Whatever is still unknown at the end goes into the message as "I couldn't confirm X", with the number to call.

## 3. Models and routing

| Step | Models in order | Why |
|---|---|---|
| Notes reader | Haiku 5.5, then keywords | Small structured job, so cheap and fast |
| Evidence extraction | Haiku 5.5, then Sonnet 5.5, then regex | Has to quote the page word for word. If the quote isn't on the page, validation fails and the next tier runs |
| Writer | Sonnet 5.5, then Haiku 5.5, then template | This is what people actually read, so voice matters most here |
| Judge (evals) | Opus 5.5 | A different, stronger model than the writer, so it isn't grading its own work |

Every route also has a Gemini model (`GEMINI_MODEL`, default `gemini-3.6-flash`) just before the deterministic tier. Models without a key are skipped, so the same routes work with an Anthropic key, with only a free Gemini key, or with no key at all. Gemini's schema support is a subset, so I validate its output against the JSON schema locally.

Each step has a timeout of 8 to 25 seconds, and when it passes, the next tier runs. If a model fails 3 times, a circuit breaker skips it for 60 seconds. Every answer has to match a JSON schema and pass code checks: the writer can't name a restaurant that isn't a pick, has to name every pick, has to give phone numbers for unconfirmed items, and has to follow the voice rules. An answer that breaks any of these counts as a failure. This is a smaller version of my [self-healing-llm-gateway](https://github.com/osho-m/self-healing-llm-gateway).

The voice stays the same across models because it's defined once in `app/voice.py`, checked in code on every message, and copied by the template. A draft that breaks it gets thrown away.

## 4. Traces

Every agent step, tool call and model call is a span with its input, output, model, tier, latency, cost and fallback reason. The UI shows a timing chart and the full tree next to the picks, and each live request's trace is saved to `runs/` so I can go back through them.

### Running it on a real server

- Speed: the web checks for different candidates run side by side (4 at a time), and search results and fetched pages are cached for 6 hours across requests. The first live run took 107 seconds, mostly spent waiting on searches one after another.
- Cost: each plan can make at most 12 model calls (`MAX_LLM_CALLS`). Past that, the remaining steps use the code tier, and the trace says why. Each client IP gets 6 plans a minute (`RATE_LIMIT_PER_MIN`), then a 429.
- Safety: the fetch tool only opens public http(s) addresses. It resolves the host first and refuses private, loopback and link-local IPs, so a page or a note can't point it at the server's own network. The fault switches in the UI only work when `ALLOW_FAULTS=1`.
- Watching it: `/api/metrics` reports request and error counts, p50 and p95 latency, how often each writer tier was used, fallbacks and cache hit rate. Each plan also writes one JSON log line with its trace id.
- Breakers are shared across requests on the server, so one slow model gets skipped for everyone, while eval cases each get fresh ones so they stay independent.

## 5. Evals

Everything lives in `evals/`, and `evals/PASS.md` says what counts as a pass. I wrote it before the first run. There are 28 cases covering the happy path, diet conflicts, holidays, hours, thin coverage, declines, adversarial notes and injected failures. The example from the brief (8 people, halal and gluten-free, Bayview, Christmas) is `holiday-brief-bayview`.

Grading has three layers. 11 general code rules run on every case: nothing contradicted, every unconfirmed item named with a phone number, no stray restaurant names, the voice rules, and a few more. Each case adds its own expectations on top. Then an Opus judge scores honesty, fit and clarity against a rubric, and I measure the judge against human labels in `human_labels.csv` (agreement and Cohen's kappa, via `judge.py --agree`).

The web is replayed from recordings so runs are repeatable. The recordings are synthetic pages I wrote and labeled as such; they aren't real claims about the real restaurants.

`evals/results/gate-log.md` has the full history. Briefly:

- v0 passed 25 of 28. One failure was my own mistake: I'd misread a check date when writing the expectation, so I fixed the test, not the agent.
- Another was a real bug. The web budget went to places with no halal info and never reached the one whose halal tag was just stale.
- Fixing that caused a regression: diet-tagged Indian places pushed every Mexican place out of a Mexican request. The gate failed the build, and I fixed it with a cuisine slot instead of undoing the diet fix.
- Reading the v3 traces by hand turned up three problems no grader caught. At 4am it offered a place with unknown hours as the first choice. At 1am it mixed unknown-hours places in with a 24-hour diner. And for a halal diner it led with Hard Rock Cafe while a halal-listed place sat third. All three are regression cases now.
- A unit test then showed I'd misread the OSM hours spec.
- The first run on the deployed app (the Bayview case, with Gemini writing) found three things replay couldn't. DuckDuckGo blocks the host, so every search waited out a 10-second timeout (107 seconds total). All three picks had no diet confirmed, even though the KB has confirmed halal places 5 to 7 km away. And skipped model tiers were showing up as fallbacks. v7 fixes all three: a search breaker, a city-wide look for the place confirmed for the most diets, and "further out (N km)" wording so the distance is clear.

Right now the deterministic tiers pass 28/28, and all 30 unit tests pass. Some of those tests feed in bad model output on purpose (an invented restaurant, a quote that isn't on the page, a model that drops a celiac constraint) and check that each one gets rejected.

### What these evals cannot see

1. The LLM tiers don't have scores yet. I had no Anthropic key, so the numbers above are from the deterministic tiers. On December 10 I ran the `eval-llm` GitHub workflow four times with a free Gemini key. All 28 cases passed the code graders each time, and in the best run Gemini wrote 6 of the 28 messages, all of which passed. The rest of the calls hit the free tier's limits (HTTP 429, then the daily quota), so they fell back to the template and the judge scored nothing. The workflow now spaces Gemini calls out and waits out a 429, and it logs how many messages each model wrote and why each call failed, so a run can't look better than it was. A paid key, or a fresh day's quota, is all it needs. The judge-vs-human check also needs someone to fill in `human_labels.csv`.
2. Real web pages. The recordings are synthetic, so I haven't measured extraction on messy real restaurant sites. The next step is a small live suite recorded with `WEB_RECORD=1`.
3. Whether the facts are true today. The evals check that the planner is honest about what its sources say. They can't check that OSM is right.
4. Taste. Whether it's a good dinner for these 8 people is a human call, and the judge's fit score only approximates it.
5. The rest of the request space. I picked the 28 cases myself, and they'll miss things. In production I'd turn failing traces from `runs/` into new cases, which is the loop from my [eval-miner](https://github.com/osho-m/eval-miner) repo.

## 6. What I would do next

- Run the full eval with keys, fill in the human labels, and fix whatever the judge-vs-human disagreements turn up.
- Map places to DataSF neighborhood polygons instead of the hand-entered centroids.
- Record a live web suite, and grow the regression set from production traces.
- Switch to a proper search API. Brave is already supported behind `BRAVE_API_KEY`; DuckDuckGo's HTML page blocks servers.
- If I had to cut something, it would be web discovery of new places. It's the least reliable part, and with the full KB loaded it would rarely be needed.

## 7. Background resources

<!-- FILL IN BEFORE SENDING: tick only what you actually read or watched, and delete the rest. -->
Which of the optional resources I used, and what each one changed in the build:

- [ ] *Your AI Product Needs Evals* (Hamel Husain): error analysis from traces. This is where the trace-reading step in section 5 comes from, and it produced three regression cases.
- [ ] Hamel Husain on Lenny's Podcast: write the pass criteria before the first run (`evals/PASS.md`).
- [ ] *Evals Explained* (video)
- [ ] *LLM-as-a-Judge 101* (Arize): the judge is a different and stronger model than the writer, and it is checked against human labels before its scores count.
- [ ] *Building effective agents* (Anthropic): a fixed workflow with one bounded loop instead of an open agent loop.
- [ ] *A practical guide to building agents* (OpenAI)
- [ ] *Tips for building AI agents* (Anthropic, video)
- [ ] *How we built our multi-agent research system* (Anthropic): typed hand-offs between agents and a bounded research budget.

Most helpful: (fill in)

I also reused ideas from two of my own projects: [self-healing-llm-gateway](https://github.com/osho-m/self-healing-llm-gateway) for routing and circuit breaking, and [eval-miner](https://github.com/osho-m/eval-miner) for turning traces into cases.
