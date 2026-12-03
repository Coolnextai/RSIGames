"""Exercise both benchmark arms through the same API and normal gameplay worker."""
from importlib.util import find_spec
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from unittest.mock import Mock, patch

from test_smoke import Model

PROJECT = Path(__file__).resolve().parents[1]
if find_spec("minigrid"):
    from benchmarks import paired_play


@unittest.skipUnless(find_spec("minigrid"), "MiniGrid example dependencies are optional")
class PairedPlay(unittest.TestCase):
    def test_seed_split_and_outcomes(self):
        adapter = paired_play.adapter_for("doorworld")
        with self.assertRaisesRegex(ValueError, "duplicates"):
            paired_play.check_maps(adapter, [1002])  # Recreates the training layout.
        for reward, expected in [(0, "death"), (1, "win")]:
            step = dict(terminated=True, truncated=False, reward=reward)
            self.assertEqual(paired_play.outcome(dict(steps=[step], limit=1)), expected)

    def test_interrupted_arms_are_recorded_and_later_pairs_run(self):
        real_play = paired_play.play
        processes = [Mock(pid=101), Mock(pid=102)]
        processes[0].poll.return_value = None
        processes[1].poll.return_value = 7

        def play(adapter, directory, seed, arm, args):
            if seed == 1000:
                return real_play(adapter, directory, seed, arm, args)
            return dict(seed=seed, arm=arm, outcome="win" if arm == "with_hint" else "death", steps=3)

        with tempfile.TemporaryDirectory(dir=PROJECT) as temp:
            argv = ["paired_play.py", "--seeds", "1000", "1001", "--seconds", "1"]
            with (patch.dict(os.environ, {"GAMEAGENT_API_KEY": "local-test-token"}),
                  patch.object(sys, "argv", argv),
                  patch.object(paired_play.tempfile, "mkdtemp", return_value=temp),
                  patch.object(paired_play, "play", side_effect=play),
                  patch.object(paired_play.subprocess, "Popen", side_effect=processes),
                  patch.object(paired_play.time, "monotonic", side_effect=[10, 11, 12]),
                  patch.object(paired_play.os, "killpg") as killpg):
                paired_play.main()
            report = json.loads((Path(temp) / "report.json").read_text())
            timeout, exited, *_ = report["episodes"]
            self.assertEqual([r["outcome"] for r in report["episodes"]],
                             ["timeout", "worker_exit", "win", "death"])
            self.assertEqual(exited["returncode"], 7)
            for run in [timeout, exited]:
                self.assertTrue((Path(temp) / run["directory"] / run["log"]).is_file())
            self.assertEqual(killpg.call_count, 2)
            for process in processes:
                process.wait.assert_called_once_with(timeout=5)
            baseline, hint = report["summary"]["baseline"], report["summary"]["with_hint"]
            self.assertEqual((baseline["episodes"], baseline["completed"], baseline["timeouts"]), (2, 1, 1))
            self.assertEqual((baseline["deaths"], baseline["win_rate"]), (1, 0))
            self.assertEqual((hint["worker_exits"], hint["win_rate"], hint["mean_native_steps"]), (1, 1, 3))
            no_completed = paired_play.summarize([timeout, exited])
            self.assertIsNone(no_completed["baseline"]["win_rate"])
            self.assertIsNone(no_completed["with_hint"]["mean_native_steps"])

    def test_persisted_terminal_receipt_wins_over_worker_exit(self):
        adapter = paired_play.adapter_for("doorworld")
        process, game = Mock(pid=103), Mock()
        process.poll.return_value = 0
        step = dict(terminated=True, truncated=False, reward=1)
        final_episode = dict(steps=[step], limit=35)
        with tempfile.TemporaryDirectory(dir=PROJECT) as temp:
            with (patch.object(paired_play.subprocess, "Popen", return_value=process),
                  patch.object(paired_play.os, "killpg"),
                  patch.object(adapter, "restore", return_value=(final_episode, game, None))):
                result = paired_play.play(adapter, Path(temp) / "run", 1000, "baseline",
                                          Mock(steps=35, seconds=1))
        self.assertEqual(result, dict(seed=1000, arm="baseline", outcome="win", steps=1))
        game.close.assert_called_once_with()

    def test_live_pair_with_local_model(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Model)
        server.tool, server.action, server.payloads = "game_schedule", "forward", []
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        env = dict(GAMEAGENT_API_KEY="local-test-token", GAMEAGENT_MODEL="test-model",
                   GAMEAGENT_MODEL_URL=f"http://127.0.0.1:{server.server_port}/v1")
        try:
            with tempfile.TemporaryDirectory(dir=PROJECT) as temp:
                with patch.dict(os.environ, env), patch.object(paired_play.tempfile, "mkdtemp", return_value=temp):
                    argv = ["paired_play.py", "--seeds", "1000", "--steps", "1", "--seconds", "45"]
                    with patch.object(sys, "argv", argv):
                        paired_play.main()
                report = json.loads((Path(temp) / "report.json").read_text())
                self.assertEqual(len(report["episodes"]), 2)
                # This seed spawns facing lava. Inspect each fresh session's first request.
                first_turns = [p for p in server.payloads
                               if not any(m["role"] == "tool" for m in p["messages"])]
                self.assertEqual(len(first_turns), 2)
                self.assertNotIn("prior_experience", json.dumps(first_turns[0]["messages"]))
                self.assertIn("prior_experience", json.dumps(first_turns[1]["messages"]))
                for run in report["episodes"]:
                    journal = Path(temp) / run["directory"] / "state" / "episode.json"
                    episode = json.loads(journal.read_text())
                    self.assertEqual(episode.get("experience") == "lavagap-v1", run["arm"] == "with_hint")
                    self.assertEqual(episode["steps"][0]["action"], "forward")
                    self.assertEqual(report["summary"][run["arm"]]["mean_native_steps"], 1)
        finally:
            server.shutdown()
            thread.join()
            server.server_close()
