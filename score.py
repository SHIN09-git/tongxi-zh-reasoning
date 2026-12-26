# SPDX-License-Identifier: LicenseRef-SHIN09-Research-1.0
"""Score Tongxi's public Chinese reasoning development set. No network or model required."""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _unique(pairs):
    out = {}
    for name, value in pairs:
        if name in out:
            raise ValueError(f"Duplicate JSON key: {name!r}")
        out[name] = value
    return out


def _bad_constant(name):
    raise ValueError(f"Unsupported JSON number: {name}")


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"),
                      object_pairs_hook=_unique, parse_constant=_bad_constant)


def check_submission(data, key):
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object keyed by question ID")
    unknown = set(data) - set(key)
    if unknown:
        raise ValueError(f"Unrecognized question IDs: {sorted(unknown)}")
    for qid, item in data.items():
        if not isinstance(item, dict):
            raise ValueError(f"{qid}: expected an object")
        extra = set(item) - FIELDS
        if extra:
            raise ValueError(f"{qid}: unknown fields {sorted(extra)}")


def well_formed_ids(ids, maximum):
    return (isinstance(ids, list) and bool(ids)
            and all(type(n) is int and 1 <= n <= maximum for n in ids)
            and len(set(ids)) == len(ids))


FIELDS = {"answer", "evidence"}


def evaluate(data):
    key = load(ROOT / "reference" / "key.json")
    cases = load(ROOT / "data" / "cases.json")
    limits = {case["id"]: len(case["records"]) for case in cases}
    check_submission(data, key)
    results = {}
    by_case = {case: Counter(total=0, correct=0, exact_evidence=0, joint=0)
               for case in limits}
    for qid, target in key.items():
        case = qid.split("-")[0]
        submitted = data.get(qid, {})
        answer = submitted.get("answer")
        choice = answer.strip().upper() if isinstance(answer, str) else ""
        valid_choice = choice in ("A", "B", "C", "D")
        correct = valid_choice and choice == target["answer"]
        evidence = submitted.get("evidence")
        valid_evidence = well_formed_ids(evidence, limits[case])
        exact = valid_evidence and set(evidence) == set(target["evidence"])
        joint = correct and exact
        by_case[case].update(total=1, correct=int(correct), exact_evidence=int(exact), joint=int(joint))
        results[qid] = dict(correct=correct, exact_evidence=exact, joint=joint,
                            valid_choice=valid_choice, valid_evidence=valid_evidence)
    totals = {k: sum(c[k] for c in by_case.values())
              for k in ("total", "correct", "exact_evidence", "joint")}
    for k in ("correct", "exact_evidence", "joint"):
        totals[k + "_rate"] = round(totals[k] / totals["total"], 6)
    totals["submitted"] = len(data)
    totals["valid_choices"] = sum(i["valid_choice"] for i in results.values())
    return dict(summary=totals, by_case=by_case, items=results)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("predictions", type=Path, help="UTF-8 JSON submission")
    cli.add_argument("--details", action="store_true", help="Include question-level diagnostics")
    args = cli.parse_args()
    try:
        result = evaluate(load(args.predictions))
    except (OSError, ValueError, RecursionError) as exc:
        cli.error(str(exc))
    if not args.details:
        del result["items"]
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
