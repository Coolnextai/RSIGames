import csv
from collections import Counter
import json
import unittest

from score import CASES, RESULTS, judge, load_attempts, summarize


def trace(*events):
    return [{"frame": i, "flags": flags.split()} for i, flags in enumerate(events, 1)]


class PublicV2(unittest.TestCase):
    def test_archived_attempts_and_recording_index(self):
        records = list(load_attempts(RESULTS / "attempts.jsonl.gz"))
        self.assertEqual(Counter(r["arm"] for r in records), dict(bare1=300, bare_bo3=65, harness=166))
        expected = json.loads((RESULTS / "summary.json").read_text(encoding="utf-8"))
        self.assertTrue(all("recorded" in row for row in records))
        self.assertEqual(summarize(records), expected)
        self.assertEqual(len(expected), 25)
        with (RESULTS / "recordings.csv").open(encoding="utf-8", newline="") as f:
            clips = list(csv.DictReader(f))
        indexed = Counter(
            (r["model"], r["arm"], r["case"], int(r["attempt"]),
             r["outcome"], float(r["progress"]), r["video"])
            for r in clips
        )
        verified = Counter(
            (r["model"], r["arm"], r["case"], r["attempt"],
             r["recorded"]["outcome"], r["recorded"]["progress"], r["video"])
            for r in records
        )
        self.assertEqual(indexed, verified, "recording index differs from verified attempts")

    def test_case_manifest(self):
        expected = {f"{group}{n:02d}" for group in "JHGPR" for n in range(1, 5)}
        self.assertEqual(set(CASES), expected)
        self.assertTrue(all(c["split"] == "public" and c["frame_budget"] > 0 for c in CASES.values()))

    def test_landing_requires_four_consecutive_frames(self):
        g = "grounded_in_target"
        self.assertEqual(judge(CASES["J01"], trace(g, "", g, g, g)), ("incomplete", 5, 0.5))
        self.assertEqual(judge(CASES["J01"], trace(g, "", g, g, g, g)), ("success", 3, 1))

    def test_ordered_progress(self):
        self.assertEqual(judge(CASES["P01"], trace("mushroom_target", "block_target", "cross_target powered")),
                         ("failure", 3, 0.3333))
        self.assertEqual(judge(CASES["P01"], trace("block_target", "mushroom_target", "cross_target")),
                         ("failure", 3, 0.6667))
        self.assertEqual(judge(CASES["G02"], trace("coin_target cross_target")), ("failure", 1, 0))
        self.assertEqual(judge(CASES["G02"], trace("coin_target", "cross_target")), ("success", 2, 1))
        self.assertEqual(judge(CASES["G01"], trace("coin_target", "cross_target")), ("failure", 1, 0))

    def test_terminal_priority_and_invalid_evidence(self):
        self.assertEqual(judge(CASES["H01"], trace("cross_target hurt")), ("failure", 1, 0))
        self.assertEqual(judge(CASES["R02"], trace("cross_target dead")), ("failure", 1, 0))
        with self.assertRaises(ValueError):
            judge(CASES["H01"], [{"frame": 2, "flags": []}])
        with self.assertRaises(ValueError):
            judge(CASES["H01"], trace("unexpected"))

    def test_missing_duplicate_or_changed_attempt(self):
        records = list(load_attempts(RESULTS / "attempts.jsonl.gz"))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            summarize(records + [records[0]])
        with self.assertRaisesRegex(ValueError, "incomplete"):
            summarize(records[1:])
        with self.assertRaisesRegex(ValueError, "recorded result differs"):
            summarize([{**records[0], "recorded": {}}] + records[1:])


if __name__ == "__main__":
    unittest.main()
