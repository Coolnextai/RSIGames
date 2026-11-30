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
from unittest.mock import patch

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
