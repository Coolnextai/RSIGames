"""Recompute format and choice metrics for a saved screenshot-choice probe."""

import argparse
from collections import defaultdict
import json
from math import ceil, isfinite
from pathlib import Path
import re
from statistics import median


PILOT = Path(__file__).resolve().parent / "data" / "screenshot-choice-pilot.json"
LABELS = frozenset("ABCD")
LEADING_LABEL = re.compile(r"^([A-D])(?:$|\.[ \t]+\S)")


def score_reply(reply, gold):
    """Keep single-letter scoring and the leading-label diagnostic separate."""
    reply = reply.strip()
    prefix = LEADING_LABEL.match(reply)
    return {
        "format_valid": reply in LABELS,
        "strict_correct": reply == gold,
        "leading_label_correct": prefix is not None and prefix[1] == gold,
    }


def summarize(rows):
    latencies = sorted(row["latency_s"] for row in rows)
    return {
        "cases": len(rows),
        **{field: sum(row[field] for row in rows) for field in (
            "format_valid", "strict_correct", "leading_label_correct"
        )},
        "median_ms": 1000 * median(latencies),
        "p95_ms": 1000 * latencies[ceil(0.95 * len(latencies)) - 1],
    }


def score_records(data):
    models, cases = data["models"], data["cases"]
    if not models or not cases:
        raise ValueError("Expected at least one model and one case")

    seen = set()
    groups = defaultdict(list)
    for case in cases:
        game, frame, order = case["game"], case["frame"], case["order"]
        key = (game, frame, order)
        if key in seen:
            raise ValueError(f"Duplicate case {key}")
        seen.add(key)
        gold = case["gold"]
        if gold not in LABELS:
            raise ValueError(f"{key}: expected a gold label from A through D")
        if case["answers"].keys() != models.keys():
            raise ValueError(f"{key}: expected one answer from each model")
        for model, answer in case["answers"].items():
            reply, latency = answer["reply"], answer["latency_s"]
            if not isinstance(reply, str):
                raise ValueError(f"{key} / {model}: expected a reply string")
            if type(latency) not in (int, float) or not isfinite(latency) or latency <= 0:
                raise ValueError(f"{key} / {model}: expected positive finite latency")
            groups[model, game, order].append({**score_reply(reply, gold), "latency_s": latency})

    results = {}
    for model, metadata in models.items():
        per_group = [(game, order, rows) for (name, game, order), rows in sorted(groups.items())
                     if name == model]
        results[model] = {
            **summarize([row for _, _, rows in per_group for row in rows]),
            "peak_mib": metadata["peak_mib"],
            "by_game_order": [
                {"game": game, "order": order, **summarize(rows)} for game, order, rows in per_group
            ],
        }
    return {"suite_id": data["suite_id"], "models": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("records", type=Path, nargs="?", default=PILOT)
    args = parser.parse_args()
    try:
        data = json.loads(args.records.read_text(encoding="utf-8"))
        report = score_records(data)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.error(f"{args.records}: {exc}")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
