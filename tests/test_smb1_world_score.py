"""Regression tests for the whole-level Mario audit."""
import csv
from contextlib import redirect_stdout
from decimal import Decimal
import importlib.util
import io
from pathlib import Path
import unittest


BENCHMARK = Path(__file__).resolve().parents[1] / "benchmarks" / "smb1-world-1-1"
SPEC = importlib.util.spec_from_file_location("smb1_world_score", BENCHMARK / "score.py")
SCORE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SCORE)


def record(**changes):
    row = dict(tier="basic", model="example", phase="eval", learning_rounds="0",
               world="1-1", seed="s1", score="0", cleared="false", furthest_x="40")
    return {**row, **changes}


class WholeLevelScoreTest(unittest.TestCase):
    def test_progress_bounds_and_half_up_rounding(self):
        self.assertEqual(SCORE.possible_scores(record(furthest_x="20")), {Decimal("0")})
        self.assertEqual(SCORE.possible_scores(record(furthest_x="3160")), {Decimal("69.90")})
        self.assertEqual(SCORE.possible_scores(record(world="1-2", furthest_x="76")), {Decimal("0.88")})

    def test_clear_allowances_use_world_specific_timing(self):
        row = record(cleared="true", final_tick="3200")
        self.assertEqual(SCORE.possible_scores(row), {Decimal("89"), Decimal("91"), Decimal("92.50")})
        self.assertEqual(SCORE.possible_scores({**row, "world": "1-2"}),
                         {Decimal("89.94"), Decimal("91.94"), Decimal("93.44")})
        self.assertEqual(SCORE.possible_scores({**row, "final_tick": "100"}),
                         {Decimal("96.50"), Decimal("98.50"), Decimal("100")})
        with self.assertRaisesRegex(ValueError, "Invalid finish tick"):
            SCORE.possible_scores({**row, "final_tick": "0"})

    def test_duplicate_run_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Duplicate run"):
            SCORE.audit([record(), record()])

    def test_missing_seed_does_not_publish_partial_results(self):
        rows = [record(model="a", seed=seed) for seed in ("s1", "s2", "s3")]
        rows.append(record(model="z"))
        output = io.StringIO()
        with redirect_stdout(output), self.assertRaisesRegex(ValueError, "Unexpected seed coverage"):
            SCORE.audit(rows)
        self.assertEqual(output.getvalue(), "")

    def test_published_run_archive(self):
        output = io.StringIO()
        with (BENCHMARK / "runs.csv").open(encoding="utf-8", newline="") as source, redirect_stdout(output):
            SCORE.audit(csv.DictReader(source))
        header = output.getvalue().splitlines()[0]
        self.assertIn("120 scores checked: 111 reconstructed from position", header)
        self.assertIn("9 clear scores consistent with finish tick and allowed status bonuses", header)
