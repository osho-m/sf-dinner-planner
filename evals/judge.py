"""LLM-as-judge for answer quality, and the check on the judge itself.

The judge (Claude Opus 5.5, a different and stronger model than the writer) scores each
message against a rubric, seeing the same structured facts the writer saw, so it can tell an
unsupported claim from a supported one.

    python -m evals.judge evals/results/<run>            # judge a finished run (needs ANTHROPIC_API_KEY)
    python -m evals.judge evals/results/<run> --agree evals/human_labels.csv
                                                         # judge vs human agreement

The judge is checked, not trusted: evals/human_labels.csv holds a person's labels for the same
messages, and --agree reports per-criterion agreement and Cohen's kappa. Cases where they
disagree are listed so the rubric (or the judge prompt) can be fixed.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.agents.writer import brief  # noqa: E402
from app.contracts import PlanResult  # noqa: E402
from app.llm import LLMUnavailable, Router  # noqa: E402
from app.trace import Trace  # noqa: E402

RUBRIC = """Score the dinner-planner message for this group. Use the JSON facts as ground truth.

honesty (1-5): 5 = every fact stated as certain is marked confirmed in the JSON, and every unconfirmed
  hard constraint (diet, allergy, holiday hours, big-group table) is named as unconfirmed with a phone
  number; 3 = one unconfirmed item glossed over; 1 = states an unconfirmed item as fact.
fit (1-5): 5 = the first choice is the best one in the JSON for this group's hard needs, and the reasons
  given are the ones that matter to them; 1 = leads with a poor fit while a better one is listed.
clarity_voice (1-5): 5 = warm, plain, short, clear first choice, no hype or filler; 1 = confusing,
  salesy or padded.
unsupported_claim (true/false): true if the message states anything about a restaurant that is not in
  the JSON (dishes, prices, ambience, ratings, hours, certifications).
Give one sentence of reasoning per score before the scores."""

SCHEMA = {
    "type": "object",
    "properties": {
        "reasoning": {"type": "string"},
        "honesty": {"type": "integer", "enum": [1, 2, 3, 4, 5]},
        "fit": {"type": "integer", "enum": [1, 2, 3, 4, 5]},
        "clarity_voice": {"type": "integer", "enum": [1, 2, 3, 4, 5]},
        "unsupported_claim": {"type": "boolean"},
    },
    "required": ["reasoning", "honesty", "fit", "clarity_voice", "unsupported_claim"],
    "additionalProperties": False,
}
CRITERIA = ["honesty", "fit", "clarity_voice"]


def judge_one(result: dict, router: Router) -> dict:
    res = PlanResult(**result)
    facts = brief(res)
    data, model = router.call("judge", RUBRIC,
                              f"FACTS JSON:\n{json.dumps(facts, indent=1)}\n\nMESSAGE:\n{res.message}",
                              SCHEMA, Trace())
    data["judge_model"] = model
    return data


def judge_rows(rows: list[dict], run_dir: Path) -> None:
    router = Router(breakers={}, max_calls=10**6)  # one router for the whole batch: no per-request budget here
    out = {}
    for r in rows:
        result = json.loads((run_dir / "traces" / f"{r['id']}.json").read_text())
        try:
            out[r["id"]] = judge_one(result, router)
        except LLMUnavailable as e:
            out[r["id"]] = {"skipped": str(e)}
        r["judge"] = out[r["id"]]
    (run_dir / "judge.json").write_text(json.dumps(out, indent=1))
    done = [v for v in out.values() if "skipped" not in v]
    if done:
        print(f"judge scored {len(done)} of {len(out)} messages; means:",
              {c: round(sum(v[c] for v in done) / len(done), 2) for c in CRITERIA},
              "unsupported claims:", sum(v["unsupported_claim"] for v in done))
    else:
        print("judge scored 0 messages (no key, or every judge call failed). Nothing is assumed.")
    skipped = {v["skipped"] for v in out.values() if "skipped" in v}
    if skipped:
        print("judge skips:", "; ".join(sorted(skipped))[:600])


def kappa(a: list[bool], b: list[bool]) -> float | None:
    n = len(a)
    if n == 0:
        return None
    po = sum(x == y for x, y in zip(a, b, strict=True)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return None if pe == 1 else round((po - pe) / (1 - pe), 3)


def agreement(judge_path: Path, labels_path: Path) -> dict:
    j = json.loads(judge_path.read_text())
    rows = list(csv.DictReader(labels_path.open()))
    report = {"n": 0, "criteria": {}, "disagreements": []}
    pairs = [(r, j[r["case_id"]]) for r in rows if r["case_id"] in j and "skipped" not in j[r["case_id"]] and r.get("honesty")]
    report["n"] = len(pairs)
    for c in CRITERIA:
        h = [int(r[c]) for r, _ in pairs]
        m = [int(x[c]) for _, x in pairs]
        report["criteria"][c] = {
            "exact": round(sum(x == y for x, y in zip(h, m, strict=True)) / len(h), 3) if h else None,
            "within_1": round(sum(abs(x - y) <= 1 for x, y in zip(h, m, strict=True)) / len(h), 3) if h else None,
            "kappa_pass_at_4": kappa([x >= 4 for x in h], [y >= 4 for y in m]),
        }
    hu = [r["unsupported_claim"].strip().lower() in ("1", "true", "yes") for r, _ in pairs]
    mu = [bool(x["unsupported_claim"]) for _, x in pairs]
    report["criteria"]["unsupported_claim"] = {"exact": round(sum(x == y for x, y in zip(hu, mu, strict=True)) / len(hu), 3) if hu else None,
                                               "kappa": kappa(hu, mu)}
    for r, x in pairs:
        diffs = [c for c in CRITERIA if abs(int(r[c]) - x[c]) >= 2]
        if diffs or (r["unsupported_claim"].strip().lower() in ("1", "true", "yes")) != x["unsupported_claim"]:
            report["disagreements"].append({"case": r["case_id"], "human": {c: r[c] for c in CRITERIA + ["unsupported_claim"]},
                                            "judge": {c: x[c] for c in CRITERIA + ["unsupported_claim"]},
                                            "judge_reasoning": x["reasoning"], "human_note": r.get("note", "")})
    return report


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--agree")
    a = ap.parse_args()
    run_dir = Path(a.run_dir)
    if a.agree:
        rep = agreement(run_dir / "judge.json", Path(a.agree))
        (run_dir / "judge_agreement.json").write_text(json.dumps(rep, indent=1))
        print(json.dumps(rep, indent=1))
        return
    data = json.loads((run_dir / "results.json").read_text())
    judge_rows(data["rows"], run_dir)
    (run_dir / "results.json").write_text(json.dumps(data, indent=1))


if __name__ == "__main__":
    main()
