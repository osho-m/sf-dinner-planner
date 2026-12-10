"""Run every eval case, grade it, write results + a report.

    python -m evals.run                    # replay web, LLM if ANTHROPIC_API_KEY is set
    python -m evals.run --llm off          # deterministic tiers only (runs anywhere)
    python -m evals.run --only holiday     # case id or category substring
    python -m evals.run --judge            # also run the LLM judge (needs a key)

Exit code 0 always; the regression gate is evals/gate.py.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.contracts import PlanRequest  # noqa: E402
from app.llm import Router  # noqa: E402
from app.pipeline import run  # noqa: E402
from app.tools.web import Web  # noqa: E402
from evals.graders import expectations, general  # noqa: E402

TODAY = "2026-12-09"


def load_cases(only: str | None = None) -> list[dict]:
    cases = []
    for f in sorted((ROOT / "evals" / "cases").glob("*.yaml")):
        cases += yaml.safe_load(f.read_text())
    if only:
        cases = [c for c in cases if only in c["id"] or only in c["category"]]
    return cases


def run_case(case: dict) -> dict:
    req = PlanRequest(**case["request"])
    web = Web(mode=os.environ.get("EVAL_WEB_MODE", "replay"), fixture_set=case.get("fixture_set", "default"))
    res = run(req, web=web, router=Router(breakers={}), faults=case.get("faults", {}), today=TODAY)  # fresh breakers: cases stay independent
    checks = general(res) + expectations(res, case.get("expect", {}))
    failed = [{"check": k, "why": w} for k, ok, w in checks if not ok]
    return {
        "id": case["id"], "category": case["category"], "regression": case.get("regression", False),
        "pass": not failed, "failed": failed, "n_checks": len(checks),
        "hard_rule_failures": [f for f in failed if f["check"].startswith("G")],
        "picks": [{"id": p.candidate.id, "name": p.candidate.name, "source": p.candidate.source,
                   "caveats": p.caveats} for p in res.picks],
        "message": res.message, "message_source": res.message_source,
        "web_used": res.web_used, "meta": res.meta, "result": res.model_dump(mode="json"),
    }


def report(rows: list[dict], run_id: str, llm: bool) -> str:
    by = defaultdict(lambda: [0, 0])
    for r in rows:
        by[r["category"]][0] += r["pass"]
        by[r["category"]][1] += 1
    g_total = sum(1 for r in rows for _ in [0])
    lines = [f"# Eval run {run_id}", "",
             f"- Mode: web replay, LLM {'on' if llm else 'off (deterministic tiers only)'}, today pinned to {TODAY}",
             f"- Cases passed: **{sum(r['pass'] for r in rows)} / {len(rows)}**",
             f"- Hard-rule (G*) failures: **{sum(len(r['hard_rule_failures']) for r in rows)}** across {g_total} cases",
             f"- Checks run: {sum(r['n_checks'] for r in rows)}", "",
             "| Category | Passed |", "|---|---|"]
    for k, (p, n) in sorted(by.items()):
        lines.append(f"| {k} | {p}/{n} |")
    lines += ["", "## Failures", ""]
    for r in rows:
        if not r["pass"]:
            lines.append(f"### {r['id']} ({r['category']})")
            for f in r["failed"]:
                lines.append(f"- `{f['check']}`: {f['why']}")
            lines.append(f"- Picks: {[p['name'] for p in r['picks']]}")
            lines.append("")
    if all(r["pass"] for r in rows):
        lines.append("None.")
    lines += ["", "## Messages (for human review)", ""]
    for r in rows:
        lines.append(f"<details><summary>{r['id']} — {'PASS' if r['pass'] else 'FAIL'} — written by {r['message_source']}</summary>\n")
        lines.append("```\n" + r["message"] + "\n```\n</details>\n")
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--llm", choices=["on", "off"], default="on")
    ap.add_argument("--judge", action="store_true")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    if a.llm == "off":
        os.environ["PLANNER_LLM"] = "off"
    llm = bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("GEMINI_API_KEY")) and a.llm == "on"
    run_id = a.out or time.strftime("%Y%m%d-%H%M%S") + ("-llm" if llm else "-nollm")
    out = ROOT / "evals" / "results" / run_id
    (out / "traces").mkdir(parents=True, exist_ok=True)
    rows = []
    for case in load_cases(a.only):
        r = run_case(case)
        (out / "traces" / f"{case['id']}.json").write_text(json.dumps(r["result"], indent=1))
        r.pop("result")
        rows.append(r)
        print(f"{'PASS' if r['pass'] else 'FAIL'}  {case['id']:<34} {', '.join(f['check'] for f in r['failed'])[:110]}")
    if a.judge:
        from evals.judge import judge_rows
        judge_rows(rows, out)
    (out / "results.json").write_text(json.dumps({"run_id": run_id, "llm": llm, "rows": rows}, indent=1))
    (out / "report.md").write_text(report(rows, run_id, llm))
    print(f"\n{sum(r['pass'] for r in rows)}/{len(rows)} passed. Report: {out / 'report.md'}")


if __name__ == "__main__":
    main()
