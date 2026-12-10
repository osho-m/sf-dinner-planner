# Gate log (deterministic tiers, web replay)

| Run | Change | Pass | Gate vs baseline |
|---|---|---|---|
| baseline-v0-nollm | first run | 25/28 | (baseline) |
| v1-nollm | fixed my wrong expectation in happy-gf-soma; research budget goes to stale-listed places first | 26/28 | pass |
| v2-nollm | retriever: a listed diet outweighs distance | 27/28 | **FAIL**: reg-cuisine-respected regressed (diet-listed Indian places crowded out every Mexican place) |
| v3-nollm | selector keeps one pick in the requested cuisine | 28/28 | pass |
| v4-nollm | from reading v3 traces: late-night filter + honest decline at 4am; confirmed-diet place leads; caveats grouped. 3 cases tightened into regression tests | 28/28 | pass, promoted to baseline |
| v5-nollm | hours parser follows OSM spec (an uncovered day is closed), unit test caught my wrong assumption | 28/28 | pass |
| v6-nollm | Gemini free-tier fallback added to every route; deterministic results unchanged | 28/28 | pass |
| v7-nollm | from the first live run on Render (trace b671a1e1e27c, Bayview brief case): DuckDuckGo timed out 5 times at 10s each, three picks had zero diets confirmed although SoMa/Haight have KB-confirmed halal, and skipped tiers showed up as "fallbacks". Fix: search breaker (fail fast after the first error, 6s timeout), look-further goes city-wide for the place confirmed for the most diets, "further out (N km)" wording, skipped tiers no longer counted. fail-web-down expectation corrected (see grader_fix) | 28/28 | pass |
| v8-nollm | production pass: research runs in parallel (4 workers), shared 6h web cache, per-IP rate limit, model-call budget per plan, metrics endpoint, private-URL guard on fetches. Same 28 cases, run 4 times to check the parallel version is stable | 28/28 | pass |
| v9-nollm | KB snapshot date now comes from the ingest metadata; weekly refresh workflow and diff report added. No pipeline change, run to confirm | 28/28 | pass |
| v10-nollm | first weekly KB refresh: 175 to 700 restaurants. The refresh branch failed the gate on 3 cases, which is what the gate is for: (1) a real crash, when only one place needed web research the trace stack on the main thread was wiped (IndexError); (2) the voice grader and the writer check counted the "!" in the name "Chapeau!" as hype; (3) thin-excelsior stopped being thin (Excelsior went from 0 to 7 places). Fixes: adopt() restores the caller's stack, names are removed before the voice check, and a missing cuisine now widens the area (then city-wide) and says why. thin-excelsior now asks for French there (grader_fix). New baseline | 28/28 | pass |

Note: a 28/28 offline run shows that the code paths do what the cases say, which is narrower than
the product being right. The LLM tiers (writer, extractor, notes reader, judge) haven't been scored
yet because I had no API key while building; see NOTES.md, "What these evals cannot see".
