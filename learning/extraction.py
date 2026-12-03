"""Refine an action-only hypothesis against observed counterexamples."""
from collections import defaultdict


def derive_rules(steps, *, game, version, training_ids, feature):
    """Compare an action-only explanation with a rule conditioned on the visible tile."""
    training_ids = tuple(training_ids)
    allowed_episodes = set(training_ids)
    if len(allowed_episodes) != len(training_ids):
        raise ValueError("Duplicate training episode IDs")
    seen_receipts = set()
    evidence = defaultdict(list)
    safe_counts = defaultdict(int)
    first_counterexample = {}
    for tile, action, loss, receipt in steps:
        episode, step = receipt["episode"], receipt["step"]
        if episode not in allowed_episodes:
            raise ValueError(f"Receipt from non-training episode: {episode}")
        key = (episode, step)
        if key in seen_receipts:
            raise ValueError(f"Duplicate training receipt: {key}")
        seen_receipts.add(key)
        if loss:
            evidence[tile, action].append(receipt)
        else:
            safe_counts[tile, action] += 1
            first_counterexample.setdefault(action, {**receipt, feature: tile})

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
            condition = {feature: tile} if feature == "front_tile" else {"when": {feature: tile}}
            rules.append({**condition, "action": action, "observed_outcome": "immediate_loss",
                          "evidence": observations, "counterexamples": counterexamples})
    knowledge = dict(version=version, game=game, training_episodes=list(training_ids), rules=rules)
    return knowledge, revisions
