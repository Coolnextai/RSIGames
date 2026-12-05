import json
import unittest

from benchmarks.screenshot_choices import PILOT, score_records, score_reply


class ScreenshotChoicesTest(unittest.TestCase):
    def test_format_and_choice_are_measured_independently(self):
        for reply, expected in (
            (" C\n", (True, True, True)),
            ("D", (True, False, False)),
            ("C. Press Space", (False, False, True)),
            ("D. Press Space", (False, False, False)),
            ("Choice C", (False, False, False)),
            ("C or D", (False, False, False)),
            ("C.5", (False, False, False)),
            ("", (False, False, False)),
        ):
            with self.subTest(reply=reply):
                counts = score_reply(reply, "C")
                self.assertEqual(tuple(counts[key] for key in (
                    "format_valid", "strict_correct", "leading_label_correct"
                )), expected)

    def test_archived_pair_recomputes_and_preserves_denominators(self):
        report = score_records(json.loads(PILOT.read_text(encoding="utf-8")))
        for model, expected in (("qwen3-vl-4b", (16, 7, 6, 14, 94.8, 199.6, 9160)),
                                ("qwen4-35b-a3b", (16, 14, 12, 14, 365.5, 3650.2, 22450))):
            stats = report["models"][model]
            actual = (stats["cases"], stats["format_valid"], stats["strict_correct"],
                      stats["leading_label_correct"], round(stats["median_ms"], 1),
                      round(stats["p95_ms"], 1), stats["peak_mib"])
            with self.subTest(model=model):
                self.assertEqual(actual, expected)
                self.assertEqual(len(stats["by_game_order"]), 8)
                self.assertEqual(sum(group["cases"] for group in stats["by_game_order"]), 16)

    def test_rejects_missing_model_answer_and_duplicate_case(self):
        data = json.loads(PILOT.read_text(encoding="utf-8"))
        data["cases"].append(data["cases"][0])
        with self.assertRaisesRegex(ValueError, "Duplicate case"):
            score_records(data)
        data["cases"].pop()
        del data["cases"][0]["answers"]["qwen3-vl-4b"]
        with self.assertRaisesRegex(ValueError, "one answer from each model"):
            score_records(data)
