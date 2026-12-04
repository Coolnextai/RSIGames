"""The training manifest bounds every receipt that can affect a snapshot."""
import unittest

from learning.extraction import derive_rules


class TrainingManifestTest(unittest.TestCase):
    def derive(self, rows):
        return derive_rules(rows, game="example", version="v1",
                            training_ids=iter(("train-a", "train-b")), feature="terrain")

    def test_declared_receipts_support_a_rule(self):
        rows = [("ice", "brake", True, {"episode": name}) for name in ("train-a", "train-b")]
        snapshot, _ = self.derive(iter(rows))
        self.assertEqual(snapshot["training_episodes"], ["train-a", "train-b"])
        self.assertEqual(snapshot["rules"][0]["evidence"], [row[3] for row in rows])

    def test_foreign_receipt_cannot_create_or_suppress_a_rule(self):
        rows = [("ice", "brake", True, {"episode": "train-a"}),
                ("ice", "brake", True, {"episode": "train-b"})]
        for training, loss in ((rows[:1], True), (rows, False)):
            with self.subTest(loss=loss), self.assertRaisesRegex(ValueError, "eval-c"):
                self.derive([*training, ("ice", "brake", loss, {"episode": "eval-c"})])
