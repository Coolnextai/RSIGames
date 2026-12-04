"""Check parity-v2's tracked records; no game, raw journals, or model required."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import unittest


ROOT = (Path(__file__).resolve().parents[1]
        / "experiments/cairnfall/results/parity-v2")


def read_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def read_jsonl(path):
    return [json.loads(line) for line in
            (ROOT / path).read_text(encoding="utf-8").splitlines()]


def digest(path):
    return sha256((ROOT / path).read_bytes()).hexdigest()


class CairnfallAcceptanceArchiveTests(unittest.TestCase):
    def test_committed_bytes_match_published_digests(self):
        lock = read_json("acceptance/protocol-lock.json")
        self.assertEqual(digest("acceptance/protocol.md"), lock["protocol_sha256"])
        self.assertEqual(digest("acceptance/round1-seeds.revealed.json"),
                         lock["round1_commitment"])
        self.assertEqual(digest("freeze/freeze.json"),
                         (ROOT / "freeze/freeze.sha256").read_text().strip())

    def test_round_one_agrees_with_reveal_training_and_recount(self):
        seeds = read_json("acceptance/round1-seeds.revealed.json")["seeds"]
        ledger = read_jsonl("acceptance/round1-acceptance.jsonl")
        games = read_jsonl("acceptance/round1-games.jsonl")
        recount = read_json("acceptance/round1-recount.json")
        freeze = read_json("freeze/freeze.json")
        frozen_hash = digest("freeze/freeze.json")

        self.assertEqual(len(seeds), 30)
        self.assertEqual(len(set(seeds)), len(seeds))
        training = set(read_json("training/zheryx-training-seeds.json")["seeds"])
        training.update(row["seed"] for row in read_json("training/v2-state.json")["episodes"])
        self.assertFalse(training.intersection(seeds), "acceptance reuses a training seed")

        self.assertEqual([row["seed"] for row in ledger], seeds)
        by_seed = {row["seed"]: row for row in games}
        self.assertEqual(len(by_seed), len(games), "duplicate detailed result")
        self.assertEqual(set(by_seed), set(seeds))

        commands = Counter()
        losses = []
        for index, row in enumerate(ledger, start=1):
            game = by_seed[row["seed"]]
            with self.subTest(seed=row["seed"]):
                self.assertEqual((row["round"], row["index"]), (1, index))
                self.assertEqual((row["exit_code"], row["attempts"]), (0, 1))
                self.assertEqual(game["boss"], "zheryx")
                self.assertEqual(game["freeze_sha256"], frozen_hash)
                for key in ("controller_version", "build_version"):
                    self.assertEqual(game[key], freeze[key], key)
                for key in ("tick", "hits", "player_hp", "boss_hp", "boss_hp_fraction", "commands"):
                    self.assertEqual(game[key], row[key], key)
                self.assertIn(row["outcome"], {"victory", "wipe"})
                self.assertEqual(game["result"], row["outcome"])
                markers = [ev for ev in game["closing_evidence"]
                           if ev["event"] == "encounter_ended"]
                self.assertEqual([(ev["detail"]["result"], ev["tick"]) for ev in markers],
                                 [(row["outcome"], row["tick"])])

            commands.update(row["commands"])
            if row["outcome"] == "wipe":
                losses.append({key: row[key] for key in
                               ("seed", "outcome", "tick", "hits")})

        self.assertEqual(recount["games"], len(seeds))
        self.assertEqual(recount["wins_C"], len(seeds) - len(losses))
        # Recount preserves native HP precision; both tracked ledgers round it.
        self.assertEqual(len(recount["losses"]), len(losses))
        for published, derived in zip(recount["losses"], losses):
            self.assertEqual({key: published[key] for key in derived}, derived)
            self.assertEqual(round(published["boss_hp_fraction"], 4),
                             by_seed[derived["seed"]]["boss_hp_fraction"])
        side_effects = recount["side_effects_candidate_only"]
        self.assertEqual(side_effects["command_kinds_total"], dict(commands))
        self.assertEqual(side_effects["hits_per_game_mean"],
                         round(sum(row["hits"] for row in ledger) / len(seeds), 1))
        self.assertEqual(side_effects["model_commands_per_game_mean"],
                         round(sum(commands.values()) / len(seeds), 1))


if __name__ == "__main__":
    unittest.main()
