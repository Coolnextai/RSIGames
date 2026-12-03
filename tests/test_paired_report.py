import unittest

from benchmarks.paired_report import summarize_pairs


def run(seed, arm, outcome, repeat=1):
    return dict(seed=seed, repeat=repeat, arm=arm, outcome=outcome)


class PairedReportTest(unittest.TestCase):
    def test_uses_only_complete_verified_pairs(self):
        rows = [
            run(1, "with_hint", "win"), run(1, "baseline", "death"),
            run(2, "baseline", "win"), run(2, "with_hint", "step_cap"),
            run(3, "with_hint", "win"), run(3, "baseline", "timeout"),
            run(4, "with_hint", "win"), run(4, "baseline", "truncated"),
            run(1, "with_hint", "win", 2), run(1, "baseline", "win", 2),
            run(2, "baseline", "truncated", 2), run(2, "with_hint", "death", 2),
            run(3, "baseline", "worker_exit", 2),
        ]
        result = summarize_pairs(dict(seeds=[1, 2, 3, 4], repeats=2, episodes=rows))
        self.assertEqual(result["planned_pairs"], 8)
        self.assertEqual(result["complete_pairs"], 5)
        self.assertEqual(result["gained_wins"], 2)
        self.assertEqual(result["lost_wins"], 1)
        self.assertEqual(result["both_win"], 1)
        self.assertEqual(result["neither_win"], 1)
        self.assertEqual(result["win_rate_delta_pp"], 20)
        self.assertEqual(result["incomplete_pairs"], [
            dict(seed=3, repeat=1, baseline="timeout", with_hint="win"),
            dict(seed=3, repeat=2, baseline="worker_exit", with_hint=None),
            dict(seed=4, repeat=2, baseline=None, with_hint=None),
        ])

    def test_partial_legacy_report_does_not_infer_a_loss(self):
        report = dict(seeds=[1], repeats=1, episodes=[run(1, "baseline", "win")],
                      incomplete=dict(seed=1, repeat=1, arm="with_hint", reason="timed out"))
        result = summarize_pairs(report)
        self.assertIsNone(result["win_rate_delta_pp"])
        self.assertEqual(result["lost_wins"], 0)
        self.assertIsNone(result["incomplete_pairs"][0]["with_hint"])

    def test_rejects_duplicate_and_out_of_plan_records(self):
        first = run(1, "baseline", "win")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            summarize_pairs(dict(seeds=[1], repeats=1, episodes=[first, first]))
        with self.assertRaisesRegex(ValueError, "outside"):
            summarize_pairs(dict(seeds=[1], repeats=1, episodes=[dict(first, repeat=2)]))
        with self.assertRaisesRegex(ValueError, "Unknown"):
            summarize_pairs(dict(seeds=[1], repeats=1, episodes=[dict(first, outcome="unknown")]))
