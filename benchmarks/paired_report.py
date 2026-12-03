"""Compare outcomes within matching seed/repeat pairs in a paired-play report."""
import argparse
from collections import Counter
import json
from pathlib import Path


ARMS = ("baseline", "with_hint")
VERIFIED = {"win", "death", "truncated", "step_cap"}
INTERRUPTED = {"timeout", "worker_exit"}


def summarize_pairs(report):
    """Count outcome changes only where both game results were verified."""
    if not isinstance(report, dict):
        raise ValueError("Expected a paired-play report object")
    seeds, repeats, episodes = (report.get(k) for k in ("seeds", "repeats", "episodes"))
    if (not isinstance(seeds, list) or not seeds
            or any(type(seed) is not int or seed < 0 for seed in seeds)
            or len(set(seeds)) != len(seeds)
            or type(repeats) is not int or repeats < 1 or not isinstance(episodes, list)):
        raise ValueError("Expected distinct nonnegative seeds, a positive repeat count, and episodes")
    rows = {}
    for run in episodes:
        if not isinstance(run, dict):
            raise ValueError("Expected an episode object")
        seed, repeat, arm, outcome = (run.get(k) for k in ("seed", "repeat", "arm", "outcome"))
        if (type(seed) is not int or seed not in seeds
                or type(repeat) is not int or not 1 <= repeat <= repeats or arm not in ARMS):
            raise ValueError(f"Episode outside the planned pairs: {(seed, repeat, arm)}")
        if not isinstance(outcome, str) or outcome not in VERIFIED | INTERRUPTED:
            raise ValueError(f"Unknown paired-play outcome: {outcome!r}")
        key = (seed, repeat, arm)
        if key in rows:
            raise ValueError(f"Duplicate paired-play episode: {key}")
        rows[key] = outcome

    counts = Counter()
    incomplete = []
    for repeat in range(1, repeats + 1):
        for seed in seeds:
            baseline, hint = (rows.get((seed, repeat, arm)) for arm in ARMS)
            if baseline not in VERIFIED or hint not in VERIFIED:
                incomplete.append(dict(seed=seed, repeat=repeat, baseline=baseline, with_hint=hint))
                continue
            counts["complete_pairs"] += 1
            if baseline == "win":
                counts["both_win" if hint == "win" else "lost_wins"] += 1
            else:
                counts["gained_wins" if hint == "win" else "neither_win"] += 1
    complete = counts["complete_pairs"]
    net = counts["gained_wins"] - counts["lost_wins"]
    return {
        "planned_pairs": len(seeds) * repeats,
        "complete_pairs": complete,
        **{label: counts[label] for label in ("gained_wins", "lost_wins", "both_win", "neither_win")},
        "win_rate_delta_pp": round(100 * net / complete, 4) if complete else None,
        "incomplete_pairs": incomplete,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        result = summarize_pairs(json.loads(args.report.read_text(encoding="utf-8")))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

