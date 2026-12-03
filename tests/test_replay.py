from importlib.util import find_spec
import json
import unittest


@unittest.skipUnless(find_spec("minigrid"), "MiniGrid example dependencies are optional")
class ReplayArchiveTest(unittest.TestCase):
    def test_checks_cumulative_reward_instead_of_last_step_reward(self):
        from benchmarks.replay import DATA, check_episode

        name = "live-20261126/taxi-dry-11"
        index = json.loads((DATA / "episodes.json").read_text(encoding="utf-8"))
        episode = next(row for row in index if row["id"] == name)
        with (DATA / "native-steps.jsonl").open(encoding="utf-8") as source:
            steps = [row for row in map(json.loads, source) if row["episode"] == name]

        self.assertEqual(episode["reward"], 5)
        self.assertEqual(steps[-1]["reward"], 20)
        check_episode(episode, steps, None)  # The Taxi case does not use a grid adapter.
        with self.assertRaisesRegex(ValueError, r"total reward 5\.0 != 20"):
            check_episode(dict(episode, reward=20), steps, None)
