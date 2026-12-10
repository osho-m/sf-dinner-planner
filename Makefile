.PHONY: kb fixtures test eval eval-offline gate serve
kb:            ## refresh OSM rows (needs network) and rebuild the KB
	python -m kb.ingest_overpass && python -m kb.build_kb
fixtures:
	python -m evals.fixtures.make_fixtures
test:
	python -m pytest -q tests
eval:          ## full eval: LLM tiers on (needs ANTHROPIC_API_KEY) + judge
	python -m evals.run --judge
eval-offline:  ## deterministic tiers only, runs anywhere
	python -m evals.run --llm off
gate:          ## usage: make gate RUN=evals/results/<run>
	python -m evals.gate $(RUN)
serve:
	uvicorn app.main:app --reload --port 8000
