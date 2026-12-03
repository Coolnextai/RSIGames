"""Derive a MiniGrid experience from native receipts and audit it on disjoint seeds."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys

import gymnasium as gym
from minigrid.wrappers import FullyObsWrapper

PROJECT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(PROJECT), str(PROJECT / "runtime")]
from environment import adapter_for
from learning.extraction import derive_rules
from learning.evaluation import evaluate_layouts

DATA = PROJECT / "benchmarks" / "data"
GAME = "MiniGrid-LavaGapS7-v0"
VERSION = "lavagap-v1"
TRAIN_SEED = 24
TRAIN_IDS = ("holdout/lava24", "effects/lava24") + tuple(
    f"repeat/base-{i:02}" for i in range(1, 11)
)
EVAL_SEEDS = range(1000, 1064)
PROBE_ACTIONS = ("left", "right", "forward")


def training_steps(adapter):
    """Yield pre-action context and verified outcomes for the fixed training split."""
    episodes = {e["id"]: e for e in json.loads((DATA / "episodes.json").read_text())}
    records = defaultdict(list)
    with (DATA / "native-steps.jsonl").open() as source:
        for line in source:
            record = json.loads(line)
            if record["episode"] in TRAIN_IDS:
                records[record["episode"]].append(record)

    for name in TRAIN_IDS:
        episode = episodes[name]
        if episode["game"] != GAME or episode["seed"] != TRAIN_SEED or len(records[name]) != episode["native_steps"]:
            raise ValueError(f"Unexpected training episode: {name}")
        env = FullyObsWrapper(gym.make(GAME))
        try:
            obs, _ = env.reset(seed=episode["seed"])
            for step, record in enumerate(records[name], 1):
                before = adapter.view(obs, env)
                action = record["action"]
                obs, reward, end, timeout, _ = env.step(env.unwrapped.actions[action])
                receipt = dict(step=step, reward=reward, terminated=end, truncated=timeout,
                               **adapter.view(obs, env))
                fields = ("step", "reward", "terminated", "truncated", "map_rows", "xy", "facing", "inventory")
                if any(record[field] != receipt[field] for field in fields):
                    raise ValueError(f"Native receipt mismatch: {name} step {step}")
                yield (before["front_tile"], action, bool(end and reward == 0),
                       {"episode": name, "step": step})
        finally:
            env.close()


def derive_experience(steps):
    return derive_rules(steps, game=GAME, version=VERSION, training_ids=TRAIN_IDS, feature="front_tile")


def evaluate(adapter, knowledge, *, coarse_actions=None):
    return evaluate_layouts(adapter, knowledge, game=GAME, train_seed=TRAIN_SEED,
                           eval_seeds=EVAL_SEEDS, actions=PROBE_ACTIONS, coarse_actions=coarse_actions)


def collect_experience(adapter):
    knowledge, _ = derive_experience(training_steps(adapter))
    return knowledge


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--show-knowledge", action="store_true",
                        help="Print the derived candidate and its evidence as JSON")
    modes.add_argument("--show-revision", action="store_true",
                       help="Inspect a coarse hypothesis, its counterexample and held-out errors")
    args = parser.parse_args()
    adapter = adapter_for("doorworld")
    candidate, revisions = derive_experience(training_steps(adapter))
    if args.show_knowledge:
        print(json.dumps(candidate, indent=2))
        return
    frozen = adapter.load_lavagap_experience()
    if candidate != frozen:
        raise SystemExit("Recomputed candidate differs from the frozen version; review its evidence.")
    print(f"{VERSION}: {len(TRAIN_IDS)} training episodes (seed 24); 64 held-out seeds 1000..1063")
    coarse_actions = None
    if args.show_revision:
        print("Action-only hypotheses and counterexamples from training:")
        print(json.dumps(revisions, indent=2))
        print("Frozen rules after conditioning on the front tile:")
        print(json.dumps(frozen["rules"], indent=2))
        coarse_actions = {entry["action"] for entry in revisions}
    scores, tested, distinct = evaluate(adapter, frozen, coarse_actions=coarse_actions)
    print(f"Excluded {len(EVAL_SEEDS) - tested} seeds matching the training layout; "
          f"scored {tested} seeds across {distinct} distinct unseen layouts.")
    print("predictor                 TP    FP    TN    FN")
    for name, counts in scores.items():
        print(f"{name:<22}" + "".join(f"{counts[k]:6}" for k in ("tp", "fp", "tn", "fn")))


if __name__ == "__main__":
    main()
