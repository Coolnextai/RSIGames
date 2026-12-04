import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from learning.evidence import check_comparison, read_trace, validated_proposal
from learning.review import measured_experience, review_episode


class LearningTraceTest(unittest.TestCase):
    def read_action(self, status, later, *, earlier=None):
        session = "city"
        receipt = {"id": "native-1", "session": session, "action": "cruise", "status": status}
        observation = {"session": session, "actions": [{"id": "cruise"}], "last_result": earlier}
        tool = {"tool": "game_schedule", "call_id": "model-call"}
        events = [("first", "prefetch_end", {}, {"observation": observation}),
                  ("first", "tool_start", tool, {"arguments": {"action": "cruise"}}),
                  ("first", "tool_end", tool, receipt),
                  ("first", "round_end", {}, {})]
        for view in later:
            events.append((f"later-{len(events)}", "prefetch_end", {}, {"observation": view}))
        with TemporaryDirectory() as temp:
            path = Path(temp) / "events.sqlite3"
            db = sqlite3.connect(path)
            try:
                db.execute("CREATE TABLE events (seq INTEGER PRIMARY KEY, run_id TEXT, phase TEXT, summary TEXT, detail TEXT)")
                db.executemany("INSERT INTO events (run_id, phase, summary, detail) VALUES (?, ?, ?, ?)",
                               [(run, phase, json.dumps(summary), json.dumps(detail))
                                for run, phase, summary, detail in events])
                db.commit()
            finally:
                db.close()
            return read_trace(path)

    def test_terminal_receipt_retains_the_original_observation(self):
        for previous, terminal in (("accepted", "completed"), ("running", "failed"), ("running", "cancelled")):
            with self.subTest(previous=previous, terminal=terminal):
                receipt = {"id": "native-1", "session": "city", "status": terminal}
                final = {"session": "city", "last_result": receipt}
                evidence = self.read_action(previous, [final, final])
                command, = evidence["commands"]
                self.assertEqual(command["submission_event"], 2)
                self.assertEqual(command["observation_event"], 1)
                self.assertEqual(command["receipt_event"], 5)  # The first observation of settlement.
                self.assertEqual(command["submission_receipt_event"], 3)
                self.assertEqual(command["submission_receipt"]["status"], previous)
                self.assertEqual(command["receipt"], {**receipt, "action": "cruise"})
                proposal = {"finding": {"action": "cruise", "completed_receipts": ["native-1"]},
                            "decision": "keep", "reason": "Keep the current action."}
                if terminal == "completed":
                    self.assertEqual(validated_proposal(evidence, proposal, []), proposal)
                else:
                    with self.assertRaisesRegex(ValueError, "does not confirm completion"):
                        validated_proposal(evidence, proposal, [])

    def test_unrelated_or_unsettled_receipts_cannot_confirm_a_submission(self):
        receipt = {"id": "native-1", "session": "city", "action": "cruise", "status": "completed"}
        observations = [{"session": "city", "last_result": {**receipt, **changes}} for changes in (
            {"id": "different-id"}, {"session": "different-world"}, {"action": "flee"}, {"status": "running"},
            {"awaiting_effect": True}, {"effect_outcome": {"state": "partial"}})]
        observations.append({"session": "different-world", "last_result": receipt})
        command, = self.read_action("accepted", observations, earlier=receipt)["commands"]
        self.assertEqual(command["receipt"]["status"], "accepted")
        self.assertEqual(command["receipt_event"], 3)

    def test_immediate_receipt_is_unchanged_by_later_observations(self):
        receipt = {"id": "native-1", "session": "city", "action": "cruise", "status": "completed"}
        observation = {"session": "city", "last_result": receipt}
        command, = self.read_action("completed", [observation])["commands"]
        self.assertEqual(command["receipt_event"], 3)
        self.assertEqual(command["receipt"], receipt)
        self.assertNotIn("submission_receipt", command)


class LearningEvidenceTest(unittest.TestCase):
    def setUp(self):
        self.view = {"session": "baseline", "revision": "1", "goal": "Open the hatch",
                     "facts": {"open": False}, "actions": [{"id": "lever"}, {"id": "bell"}]}
        self.test = {"question": "Does the lever affect the hatch?", "observation_event": 1,
                     "fact": "open", "control_action": None, "candidate_action": "lever",
                     "prediction": {"control": False, "candidate": True}}
        self.control = {"initial_state_sha256": "start", "command": None, "receipt": None,
                        "before": self.view, "after": self.view}
        self.receipt = {"id": "intent-1", "session": "candidate", "status": "completed"}
        self.candidate = {"initial_state_sha256": "start", "before": {**self.view, "session": "candidate"},
                          "command": {"id": "intent-1", "action": "lever", "session": "candidate",
                                      "revision": "1"}, "receipt": self.receipt,
                          "after": {**self.view, "session": "candidate", "facts": {"open": True},
                                    "last_result": self.receipt}}

    def test_different_action_cannot_claim_a_real_receipt(self):
        evidence = {"observations": [{"event": 1, "view": self.view}],
                    "commands": [{"observation_event": 1, "receipt": {**self.receipt, "action": "bell"}}]}
        proposal = {"finding": {"action": "lever", "completed_receipts": ["intent-1"]},
                    "decision": "compare", "experiment": self.test}
        with self.assertRaisesRegex(ValueError, "does not confirm completion"):
            validated_proposal(evidence, proposal, [1])

    def test_submitted_or_unmatched_actions_do_not_verify_effect(self):
        for transport_receipt in ({**self.receipt, "status": "accepted"},
                                  {**self.receipt, "id": "different-intent"}):
            with self.subTest(receipt=transport_receipt):
                result = check_comparison(self.test, self.view, self.control,
                                          {**self.candidate, "receipt": transport_receipt})
                self.assertEqual((result["status"], result["reason"]), ("unknown", "candidate_action_unconfirmed"))

    def test_completed_action_is_measured_at_the_same_start(self):
        result = check_comparison(self.test, self.view, self.control, self.candidate)
        self.assertEqual((result["status"], result["measured"]), ("supported", {"control": False, "candidate": True}))
        mismatch = check_comparison(self.test, self.view, self.control, {**self.candidate, "initial_state_sha256": "other"})
        self.assertEqual((mismatch["status"], mismatch["reason"]), ("unknown", "initial_state_mismatch"))

    def test_measured_case_is_only_served_after_the_learner_requests_it(self):
        evidence = {"observations": [{"event": 1, "view": self.view}], "commands": []}
        prior = measured_experience({"experiment": self.test, "status": "refuted",
                                     "measured": {"control": True, "candidate": False}})
        proposal = {"finding": {"action": "lever", "completed_receipts": []},
                    "decision": "compare", "experiment": self.test}
        artifacts = {}

        def propose(_, packet, messages):
            self.assertNotIn("measured", json.dumps(packet))
            if not messages:
                return json.dumps({"lookup": "prior"})
            self.assertEqual(artifacts["lookup.json"], {"id": "prior", "case": prior})
            return json.dumps(proposal)

        arms = {"control": self.control, "candidate": self.candidate}
        result = review_episode(evidence, [1], propose, lambda _, label, action: arms[label],
                                artifacts.__setitem__, {"prior": prior})
        self.assertEqual(result["recalled_experience"], "prior")
        self.assertEqual(result["measured"], {"control": False, "candidate": True})
