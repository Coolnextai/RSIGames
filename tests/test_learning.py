"""The frozen experience is reproducible and advisory at the normal game boundary."""
from importlib.util import find_spec
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import time
import unittest

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "runtime"))
from environment import adapter_for, exchange, write_json


class ExperienceProtocolTest(unittest.TestCase):
    def test_multi_feature_match_is_scoped_to_selected_game_and_version(self):
        from experience import with_experience

        with TemporaryDirectory() as temp:
            path = Path(temp) / "rules.json"
            rule = {"when": {"zone": "ice", "sliding": True}, "action": "brake"}
            path.write_text(json.dumps({"game": "race", "version": "v1", "rules": [rule]}))
            view = {"ready": True, "_experience": ("race", "v1"),
                    "facts": {"zone": "ice"}, "actions": [{"id": "brake"}]}
            observe = with_experience(lambda root: view, {("race", "v1"): path},
                                      lambda state: state["facts"])
            self.assertNotIn("prior_experience", observe(None)["facts"])
            view["facts"]["sliding"] = True
            matched = observe(None)
            self.assertEqual(matched["facts"]["prior_experience"]["matches"], [rule])
            self.assertNotIn("_experience", matched)
            self.assertEqual(matched["actions"], view["actions"])
            view["_experience"] = ("other-game", "v1")
            self.assertNotIn("prior_experience", observe(None)["facts"])


@unittest.skipUnless(find_spec("minigrid"), "MiniGrid example dependencies are optional")
class LearningTest(unittest.TestCase):
    def test_frozen_knowledge_matches_native_training_receipts(self):
        from benchmarks.learning import collect_experience, EVAL_SEEDS, TRAIN_IDS
        adapter = adapter_for("doorworld")
        knowledge = adapter.load_lavagap_experience()
        self.assertEqual(collect_experience(adapter), knowledge)
        index = json.loads((PROJECT / "benchmarks/data/episodes.json").read_text())
        train_seeds = {e["seed"] for e in index if e["id"] in TRAIN_IDS}
        self.assertTrue(train_seeds.isdisjoint(EVAL_SEEDS))
        self.assertFalse(adapter.match_experience(knowledge, "other-game", "~"))

    def test_layout_holdout_and_prediction_controls(self):
        from benchmarks.learning import evaluate
        adapter = adapter_for("doorworld")
        scores, seeds, layouts = evaluate(adapter, adapter.load_lavagap_experience())
        self.assertEqual((seeds, layouts), (53, 14))
        self.assertEqual(scores["frozen_experience"], dict(tp=47, fp=0, tn=1759, fn=0))
        self.assertEqual(scores["adapter_effect"], scores["frozen_experience"])
        self.assertEqual(scores["no_warning"]["fn"], 47)

    def test_revision_scores_the_old_and_new_rules_on_the_same_actions(self):
        from benchmarks.learning import derive_experience, training_steps, evaluate
        adapter = adapter_for("doorworld")
        knowledge, revisions = derive_experience(training_steps(adapter))
        self.assertEqual(revisions, [dict(action="forward", counterexamples=154,
                         first_counterexample=dict(episode="holdout/lava24", step=1, front_tile="."))])
        scores, _, _ = evaluate(adapter, knowledge, coarse_actions={r["action"] for r in revisions})
        self.assertEqual(scores["action_only"], dict(tp=47, fp=546, tn=1213, fn=0))
        self.assertEqual(sum(scores["action_only"].values()), sum(scores["frozen_experience"].values()))

    def test_hint_appears_only_when_enabled_and_does_not_block_an_action(self):
        adapter = adapter_for("doorworld")
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            episode = root / "episode.json"
            config = json.loads((PROJECT / "examples/minigrid/worlds/lava-gap-24.json").read_text())
            write_json(episode, config)
            def forward(state, action_id):
                return exchange(adapter, root, dict(action="forward", id=action_id,
                                session=state["session"], revision=state["revision"],
                                expires_at=time.time() + 30))
            first = exchange(adapter, root)
            forward(first, "approach")
            state = exchange(adapter, root)
            self.assertEqual(state["facts"]["front_tile"], "~")
            self.assertNotIn("prior_experience", state["facts"])
            config = json.loads(episode.read_text())
            config["experience"] = "lavagap-v1"
            write_json(episode, config)
            enabled = exchange(adapter, root)
            note = enabled["facts"]["prior_experience"]
            self.assertEqual(note["version"], "lavagap-v1")
            self.assertEqual(note["matches"][0]["action"], "forward")
            self.assertEqual(state["actions"], enabled["actions"])
            forward(enabled, "test-advisory")
            self.assertEqual(exchange(adapter, root)["reason"], "native_end")
