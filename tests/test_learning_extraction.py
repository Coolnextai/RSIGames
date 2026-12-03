import unittest

from learning.extraction import derive_rules


class ExtractionProvenanceTest(unittest.TestCase):
    def derive(self, steps, training_ids=("train-a", "train-b")):
        return derive_rules(steps, game="demo", version="v1", training_ids=iter(training_ids),
                            feature="front_tile")

    def test_rejects_receipts_outside_training_split(self):
        a = ("~", "forward", True, {"episode": "train-a", "step": 1})
        holdout = ("~", "forward", True, {"episode": "holdout", "step": 1})
        with self.assertRaisesRegex(ValueError, "non-training episode: holdout"):
            self.derive([a, holdout])

    def test_training_receipts_are_unique_per_episode_and_step(self):
        a = ("~", "forward", True, {"episode": "train-a", "step": 1})
        b = ("~", "forward", True, {"episode": "train-b", "step": 1})
        knowledge, _ = self.derive([a, b])
        self.assertEqual(knowledge["training_episodes"], ["train-a", "train-b"])
        self.assertEqual(knowledge["rules"][0]["evidence"], [a[3], b[3]])
        with self.assertRaisesRegex(ValueError, "Duplicate training receipt"):
            self.derive([a, b, a])
        with self.assertRaisesRegex(ValueError, "Duplicate training episode IDs"):
            self.derive([a], training_ids=("train-a", "train-a"))
