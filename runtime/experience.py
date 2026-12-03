"""Attach matching rules from an adapter's explicitly registered, frozen snapshots."""
from copy import deepcopy
from functools import lru_cache, wraps
import json


@lru_cache(maxsize=64)
def load_snapshot(path):
    return json.loads(path.read_text(encoding="utf-8"))


def matching_rules(snapshot, game, features):
    if snapshot["game"] != game:
        return []
    matches = []
    for rule in snapshot["rules"]:
        condition = rule.get("when")
        if condition is None and "front_tile" in rule:
            condition = {"front_tile": rule["front_tile"]}  # Original LavaGap snapshot
        if not isinstance(condition, dict) or not condition:
            raise ValueError("A frozen rule needs a non-empty feature condition")
        if all(key in features and features[key] == value for key, value in condition.items()):
            matches.append(rule)
    return matches


def with_experience(observe, registry, features):
    @wraps(observe)
    def read(root):
        view = dict(observe(root))
        selection = view.pop("_experience", None)
        if not selection or not view.get("ready"):
            return view
        game, version = selection
        path = registry.get((game, version))
        if path is None:
            return view
        snapshot = load_snapshot(path)
        if (snapshot["game"], snapshot["version"]) != (game, version):
            raise ValueError("Frozen experience does not match its registered game and version")
        matches = matching_rules(snapshot, game, features(view))
        if matches:
            view["facts"] = {**view.get("facts", {}),
                             "prior_experience": {"version": version, "matches": deepcopy(matches)}}
        return view
    return read
