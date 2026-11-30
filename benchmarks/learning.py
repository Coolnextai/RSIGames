"""Derive a MiniGrid experience from native receipts and audit it on disjoint seeds."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import random
import sys

import gymnasium as gym
from minigrid.wrappers import FullyObsWrapper

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "runtime"))
from environment import adapter_for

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
    """Compare an action-only explanation with a rule conditioned on the visible tile."""
    evidence = defaultdict(list)
    safe_counts = defaultdict(int)
    first_counterexample = {}
    for tile, action, loss, receipt in steps:
        if loss:
            evidence[tile, action].append(receipt)
        else:
            safe_counts[tile, action] += 1
            first_counterexample.setdefault(action, {**receipt, "front_tile": tile})

    action_losses = defaultdict(set)
    for (_, action), receipts in evidence.items():
        action_losses[action].update(item["episode"] for item in receipts)
    coarse = sorted(action for action, episodes in action_losses.items() if len(episodes) >= 2)
    revisions = []
    for action in coarse:
        counterexamples = sum(n for (_, candidate_action), n in safe_counts.items()
                              if candidate_action == action)
        revisions.append(dict(action=action, counterexamples=counterexamples,
                              first_counterexample=first_counterexample.get(action)))

    rules = []
    for (tile, action), observations in sorted(evidence.items()):
        counterexamples = safe_counts[tile, action]
        if len({item["episode"] for item in observations}) >= 2 and counterexamples == 0:
            rules.append(dict(front_tile=tile, action=action, observed_outcome="immediate_loss",
                              evidence=observations, counterexamples=counterexamples))
    knowledge = dict(version=VERSION, game=GAME, training_episodes=list(TRAIN_IDS), rules=rules)
    return knowledge, revisions


def collect_experience(adapter):
    knowledge, _ = derive_experience(training_steps(adapter))
    return knowledge


def evaluate(adapter, knowledge, *, coarse_actions=None):
    """Score predictors on identical transitions. The probing policy never sees their predictions."""
    names = ("no_warning", "frozen_experience", "adapter_effect")
    if coarse_actions is not None:
        names += ("action_only",)
    counts = {name: dict(tp=0, fp=0, tn=0, fn=0) for name in names}
    reference_env = FullyObsWrapper(gym.make(GAME))
    try:
        obs, _ = reference_env.reset(seed=TRAIN_SEED)
        training_layout = adapter.view(obs, reference_env)["map_rows"]
    finally:
        reference_env.close()
    layouts = set()
    tested = 0
    for seed in EVAL_SEEDS:
        rng = random.Random(seed)
        env = FullyObsWrapper(gym.make(GAME))
        try:
            obs, _ = env.reset(seed=seed)
            rows = adapter.view(obs, env)["map_rows"]
            if rows == training_layout:
                continue
            layouts.add(tuple(rows))
            tested += 1
            for _ in range(100):
                before = adapter.view(obs, env, include_objects=True)
                action = rng.choice(PROBE_ACTIONS)
                choices = adapter.choices(env, before, obs["image"], obs["mission"])
                chosen = next(item for item in choices if item["id"] == action)
                notes = adapter.match_experience(knowledge, GAME, before["front_tile"])
                predicted = (False, any(item["action"] == action for item in notes),
                             chosen.get("immediate_effect", {}).get("outcome") == "episode ends in failure")
                if coarse_actions is not None:
                    predicted += (action in coarse_actions,)
                obs, reward, end, timeout, _ = env.step(env.unwrapped.actions[action])
                loss = end and reward == 0
                for name, warning in zip(names, predicted):
                    outcome = ("tp" if loss else "fp") if warning else ("fn" if loss else "tn")
                    counts[name][outcome] += 1
                if end or timeout:
                    break
        finally:
            env.close()
    return counts, tested, len(layouts)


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
