"""Probe a frozen MiniGrid policy on new layouts."""
import random

import gymnasium as gym
from minigrid.wrappers import FullyObsWrapper


def evaluate_layouts(adapter, knowledge, *, game, train_seed, eval_seeds, actions, coarse_actions=None):
    """Score predictors on identical transitions. The probing policy never sees their predictions."""
    names = ("no_warning", "frozen_experience", "adapter_effect")
    if coarse_actions is not None:
        names += ("action_only",)
    counts = {name: dict(tp=0, fp=0, tn=0, fn=0) for name in names}
    reference_env = FullyObsWrapper(gym.make(game))
    try:
        obs, _ = reference_env.reset(seed=train_seed)
        training_layout = adapter.view(obs, reference_env)["map_rows"]
    finally:
        reference_env.close()
    layouts = set()
    tested = 0
    for seed in eval_seeds:
        rng = random.Random(seed)
        env = FullyObsWrapper(gym.make(game))
        try:
            obs, _ = env.reset(seed=seed)
            rows = adapter.view(obs, env)["map_rows"]
            if rows == training_layout:
                continue
            layouts.add(tuple(rows))
            tested += 1
            for _ in range(100):
                before = adapter.view(obs, env, include_objects=True)
                action = rng.choice(actions)
                choices = adapter.choices(env, before, obs["image"], obs["mission"])
                chosen = next(item for item in choices if item["id"] == action)
                notes = adapter.match_experience(knowledge, game, before["front_tile"])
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
