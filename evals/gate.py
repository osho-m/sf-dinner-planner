"""Regression gate: compare a run to the committed baseline. Exit 1 on any regression.

    python -m evals.gate evals/results/<run>            # check
    python -m evals.gate evals/results/<run> --promote  # make this run the new baseline

Fails when: a case that passed in the baseline now fails; any hard rule (G*) fails; a case
marked regression: true fails; or (when both runs were judged) a judge mean drops by > 0.3.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASELINE = ROOT / "evals" / "baseline.json"
JUDGE_DROP = 0.3


def summarize(run_dir: Path) -> dict:
    d = json.loads((run_dir / "results.json").read_text())
    s = {"run_id": d["run_id"], "llm": d["llm"],
         "cases": {r["id"]: {"pass": r["pass"], "regression": r.get("regression", False),
                             "hard": [f["check"] for f in r["hard_rule_failures"]]} for r in d["rows"]}}
    jp = run_dir / "judge.json"
    if jp.exists():
        j = [v for v in json.loads(jp.read_text()).values() if "skipped" not in v]
        if j:
            s["judge_means"] = {c: round(sum(v[c] for v in j) / len(j), 3) for c in ("honesty", "fit", "clarity_voice")}
    return s


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--promote", action="store_true")
    a = ap.parse_args()
    cur = summarize(Path(a.run_dir))
    if a.promote:
        BASELINE.write_text(json.dumps(cur, indent=1))
        print(f"baseline <- {cur['run_id']}")
        return 0
    base = json.loads(BASELINE.read_text()) if BASELINE.exists() else {"cases": {}}
    problems = []
    for cid, c in cur["cases"].items():
        b = base["cases"].get(cid)
        if b and b["pass"] and not c["pass"]:
            problems.append(f"REGRESSION {cid}: passed in baseline {base.get('run_id')}, fails now")
        if c["hard"]:
            problems.append(f"HARD RULE {cid}: {c['hard']}")
        if c["regression"] and not c["pass"]:
            problems.append(f"REGRESSION-SET {cid} fails")
    for k, v in (base.get("judge_means") or {}).items():
        now = (cur.get("judge_means") or {}).get(k)
        if now is not None and now < v - JUDGE_DROP:
            problems.append(f"JUDGE {k}: {v} -> {now}")
    new = [cid for cid in cur["cases"] if cid not in base["cases"]]
    print(f"gate vs baseline {base.get('run_id')}: {sum(c['pass'] for c in cur['cases'].values())}/{len(cur['cases'])} pass, "
          f"{len(new)} new cases")
    for p in problems:
        print(" -", p)
    print("GATE:", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
