"""Audit the archived score inputs and print the basic and frozen-rule results."""
import argparse
import csv
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from statistics import mean

WORLD = {"1-1": (40, 3161, 1600), "1-2": (40, 2920, 1800)}
CENT = Decimal("0.01")


def rounded(value):
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def possible_scores(row):
    start, flag, reference_ticks = WORLD[row["world"]]
    if row["cleared"] == "false":
        progress = Decimal(int(row["furthest_x"]) - start) / (flag - start)
        return {min(Decimal("69.90"), max(Decimal(0), rounded(70 * progress)))}
    if row["cleared"] != "true":
        raise ValueError("Missing clear status")
    ticks = int(row["final_tick"])
    if ticks <= 0:
        raise ValueError("Invalid finish tick")
    speed = rounded(15 * min(Decimal(1), Decimal(reference_ticks) / ticks))
    # Damage and final power were not separately archived for the clears.
    return {80 + speed + bonus for bonus in map(Decimal, ("1.5", "3.5", "5"))}


def audit(rows):
    groups = defaultdict(list)
    exact = 0
    seen = set()
    for row in rows:
        key = tuple(row[k] for k in ("tier", "model", "phase", "learning_rounds", "world", "seed"))
        if key in seen:
            raise ValueError(f"Duplicate run: {key}")
        seen.add(key)
        score = Decimal(row["score"])
        possible = possible_scores(row)
        if score not in possible:
            raise ValueError(f"{key}: recorded {score}, expected one of {sorted(possible)}")
        exact += len(possible) == 1
        if row["phase"] != "training":
            groups[key[:-1]].append((row["seed"], score, row["cleared"] == "true"))
    if not seen:
        raise ValueError("Empty run index")
    for group, runs in groups.items():
        seeds = ["s1", "s2", "s3"] if group[4] == "1-1" else ["s1", "s2"]
        if sorted(r[0] for r in runs) != seeds:
            raise ValueError(f"Unexpected seed coverage: {group}")
    print(f"{len(seen)} scores checked: {exact} reconstructed from position, "
          f"{len(seen) - exact} clear scores consistent with finish tick and allowed status bonuses.")
    for group, runs in sorted(groups.items(), key=lambda item: (
            item[0][0], item[0][4], -mean(r[1] for r in item[1]), item[0][1])):
        print(*group, rounded(mean(r[1] for r in runs)), f"{sum(r[2] for r in runs)}/{len(runs)}",
              sep="\t")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", type=Path, default=Path(__file__).with_name("runs.csv"))
    with parser.parse_args().csv.open(encoding="utf-8", newline="") as source:
        audit(csv.DictReader(source))
