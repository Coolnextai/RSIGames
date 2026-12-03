"""Rescore the public SMB1 v2 frame logs with the Python standard library."""
import argparse
from collections import defaultdict
import gzip
import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results" / "2026-12-02"
CASES = {c["id"]: c for c in json.loads((HERE / "cases.json").read_text(encoding="utf-8"))["cases"]}
EVENTS = {"dead", "warp", "hurt", "grounded_in_target", "coin_target",
          "cross_target", "block_target", "mushroom_target", "powered"}
BUTTONS = {"", "A", "L", "R", "RA", "RB", "RAB"}


def load_attempts(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            yield json.loads(line)


def judge(case, frames, status="ok"):
    rule = case["rule"]
    budget = case["frame_budget"]
    if not isinstance(frames, list) or len(frames) > budget:
        raise ValueError("invalid frame list or frame budget")
    if status not in {"ok", "model_invalid"}:
        raise ValueError(f"unknown status: {status}")
    grounded = 0
    progress = 0.0
    steps = 0
    for n, tick in enumerate(frames, 1):
        flags = tick["flags"]
        if (type(tick["frame"]) is not int or tick["frame"] != n or
                not isinstance(flags, list) or not EVENTS.issuperset(flags)):
            raise ValueError(f"invalid evidence at frame {n}")
        if "dead" in flags or "warp" in flags or (rule == "unhurt" and "hurt" in flags):
            return "failure", n, progress
        if rule == "land":
            grounded = grounded + 1 if "grounded_in_target" in flags else 0
            if grounded:
                progress = 0.5
            if grounded == 4:
                return "success", n - 3, 1.0
        if rule == "skip_cross" and "coin_target" in flags:
            return "failure", n, 0.0
        if rule != "land" and "cross_target" in flags:
            if rule == "coin_cross" and steps != 1:
                return "failure", n, progress
            if rule == "power_cross" and (steps != 2 or "powered" not in flags):
                return "failure", n, progress
            return "success", n, 1.0
        if rule == "coin_cross" and "coin_target" in flags:
            steps, progress = 1, 0.5
        if rule == "power_cross":
            if steps == 0 and "block_target" in flags:
                steps, progress = 1, 0.3333
            elif steps == 1 and "mushroom_target" in flags:
                steps, progress = 2, 0.6667
    if status == "model_invalid":
        return status, len(frames), 0.0
    return ("budget" if len(frames) == budget else "incomplete"), len(frames), progress


def summarize(records):
    groups = defaultdict(dict)
    for row in records:
        model, case, arm, attempt = (row[k] for k in ("model", "case", "arm", "attempt"))
        allowed = {"bare1": (1,), "bare_bo3": (2, 3), "harness": (1, 2, 3)}
        if arm not in allowed or type(attempt) is not int or attempt not in allowed[arm] or case not in CASES:
            raise ValueError(f"invalid attempt: {model}/{arm}/{case}/{attempt}")
        key = (model, arm)
        ident = (case, attempt)
        if ident in groups[key]:
            raise ValueError(f"duplicate attempt: {key}/{ident}")
        if len(row["inputs"]) != len(row["frames"]) or not BUTTONS.issuperset(row["inputs"]):
            raise ValueError(f"invalid controller input: {key}/{ident}")
        outcome, frames, progress = judge(CASES[case], row["frames"], row["status"])
        end = frames + 3 if CASES[case]["rule"] == "land" and outcome == "success" else frames
        if len(row["frames"]) != end:
            raise ValueError(f"frames after the terminal event: {key}/{ident}")
        if "recorded" in row and row["recorded"] != dict(outcome=outcome, frames=frames, progress=progress):
            raise ValueError(f"recorded result differs: {model}/{arm}/{case}/{attempt}: "
                             f"{row['recorded']} vs {(outcome, frames, progress)}")
        groups[key][ident] = (outcome, progress)

    report = []
    if not groups:
        raise ValueError("no attempts to score")
    for (model, arm), attempts in sorted(groups.items()):
        if arm == "bare_bo3":
            if (model, "bare1") not in groups:
                raise ValueError(f"missing first attempts for {model}/bare_bo3")
            attempts = {**groups[model, "bare1"], **attempts}
        best = []
        for case in CASES:
            indices = [i for i in range(1, 4) if (case, i) in attempts]
            trials = [attempts[case, i] for i in indices]
            last = len(trials)
            if (not trials or indices != list(range(1, last + 1)) or
                    any(outcome == "success" for outcome, _ in trials[:-1]) or
                    (arm != "bare1" and last < 3 and trials[-1][0] != "success")):
                raise ValueError(f"incomplete or unexpected retries: {model}/{arm}/{case}")
            best.append(max(trials, key=lambda trial: (trial[0] == "success", trial[1])))
        report.append(dict(model=model, arm=arm, passed=sum(o == "success" for o, _ in best),
                           total=len(CASES), progress_pct=round(100 * mean(p for _, p in best), 1)))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("attempts", nargs="?", type=Path, default=RESULTS / "attempts.jsonl.gz")
    args = parser.parse_args()
    print(json.dumps(summarize(load_attempts(args.attempts)), indent=2))
