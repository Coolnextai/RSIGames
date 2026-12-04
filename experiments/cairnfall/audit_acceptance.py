"""Verify the published parity-v2 acceptance results against the extracted Release records."""

import argparse
from collections import Counter
import json
from pathlib import Path

from run import read, verify_terminal
from prepare import digest


RECORDS = Path(__file__).resolve().parent / "results" / "parity-v2"


def audit(raw, records=RECORDS):
    seeds = read(records / "acceptance" / "round1-seeds.revealed.json")["seeds"]
    freeze_bytes = (records / "freeze" / "freeze.json").read_bytes()
    freeze_sha = digest(freeze_bytes)
    freeze = json.loads(freeze_bytes)
    controller = freeze["controller"]
    frozen_config = {key: freeze[key] for key in ("controller_version", "build_version", "tick_limit")}
    frozen_config.update(
        controller={key: controller[key] for key in ("rules", "hints")},
        policy=controller["telemetry"], advice=controller["guidance"],
    )
    published = {}
    for line in (records / "acceptance" / "round1-games.jsonl").read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        seed = row["seed"]
        if seed in published:
            raise ValueError(f"Duplicate published seed: {seed}")
        if row.pop("freeze_sha256", None) != freeze_sha:
            raise ValueError(f"Seed {seed}: published result references a different freeze")
        published[seed] = row
    if len(seeds) != len(set(seeds)) or set(published) != set(seeds):
        raise ValueError("Published results must cover the revealed seeds exactly once")
    evaluation = raw / "evaluation"
    if {path.name for path in evaluation.iterdir() if path.is_dir()} != {f"zheryx-s{seed}" for seed in seeds}:
        raise ValueError("Release evaluation directories do not match the revealed seeds")

    outcomes = Counter()
    for seed in seeds:
        directory = evaluation / f"zheryx-s{seed}"
        try:
            episode = read(directory / "episode.json")
            if any(episode.get(key) != value for key, value in frozen_config.items()):
                raise ValueError("episode configuration does not match the frozen controller")
            if digest((directory / "build.json").read_bytes()) != freeze["build_sha256"]:
                raise ValueError("episode build manifest does not match the freeze")
            result = verify_terminal(directory, read(directory / "view.json"))
            if (result["seed"], result["boss"]) != (seed, "zheryx"):
                raise ValueError("terminal receipt identifies a different encounter")
            for label, expected in (("Release summary", read(directory / "result.json")),
                                    ("published result", published[seed])):
                fields = sorted(key for key in result.keys() | expected.keys()
                                if key not in result or key not in expected or result[key] != expected[key])
                if fields:
                    raise ValueError(f"{label} disagrees with terminal evidence: {', '.join(fields)}")
        except (OSError, KeyError, TypeError, ValueError, RuntimeError) as error:
            raise ValueError(f"Seed {seed}: {error}") from error
        outcomes[result["result"]] += 1
    return {"verified_games": len(seeds), "outcomes": dict(outcomes)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw_directory", type=Path, help="extracted cairnfall-parity-v2-raw directory")
    args = parser.parse_args()
    try:
        result = audit(args.raw_directory)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
