import unittest

from loop_guard import Action, Decision, LoopGuard, Outcome, NoProgressTracker, ProgressObservation


class LoopGuardTests(unittest.TestCase):
    def setUp(self):
        self.action = Action("shell", "run", {"cmd": "cargo test"}, "workspace", "state-A")
        self.failure = Outcome(101, "TEST_FAILURE", "test failed: expected 2, got 1")

    def test_first_failure_is_allowed_for_diagnosis(self):
        self.assertEqual(LoopGuard().evaluate(self.action, self.failure), Decision.ALLOW)

    def test_same_failure_on_same_state_requires_strategy_change(self):
        guard = LoopGuard()
        self.assertEqual(guard.evaluate(self.action, self.failure), Decision.ALLOW)
        self.assertEqual(guard.evaluate(self.action, self.failure), Decision.REQUIRE_STRATEGY_CHANGE)

    def test_changed_diagnostic_does_not_evade_same_action_guard(self):
        guard = LoopGuard()
        self.assertEqual(guard.evaluate(self.action, self.failure), Decision.ALLOW)
        changed_diagnostic = Outcome(101, "TEST_FAILURE", "test failed: expected 3, got 1")
        self.assertEqual(guard.evaluate(self.action, changed_diagnostic), Decision.REQUIRE_STRATEGY_CHANGE)

    def test_same_command_after_relevant_state_change_is_a_new_attempt(self):
        guard = LoopGuard()
        self.assertEqual(guard.evaluate(self.action, self.failure), Decision.ALLOW)
        changed = Action("shell", "run", {"cmd": "cargo test"}, "workspace", "state-B")
        self.assertEqual(guard.evaluate(changed, self.failure), Decision.ALLOW)

    def test_transient_failure_allows_only_one_retry(self):
        guard = LoopGuard(transient_retry_limit=1)
        transient = Outcome(124, "NETWORK_TIMEOUT", "request timed out")
        self.assertEqual(guard.evaluate(self.action, transient), Decision.ALLOW)
        self.assertEqual(guard.evaluate(self.action, transient), Decision.ALLOW_TRANSIENT_RETRY)
        self.assertEqual(guard.evaluate(self.action, transient), Decision.REQUIRE_STRATEGY_CHANGE)

    def test_success_does_not_trigger_failure_loop(self):
        guard = LoopGuard()
        success = Outcome(0)
        self.assertEqual(guard.evaluate(self.action, success), Decision.ALLOW)
        self.assertEqual(guard.evaluate(self.action, success), Decision.ALLOW)

    def test_argument_order_does_not_change_signature(self):
        a = Action("tool", "op", {"a": 1, "b": 2}, "target", "state")
        b = Action("tool", "op", {"b": 2, "a": 1}, "target", "state")
        self.assertEqual(a.signature, b.signature)

    def test_ansi_and_whitespace_are_normalized(self):
        a = Outcome(1, "BUILD_ERROR", "\x1b[31merror\x1b[0m: missing file")
        b = Outcome(1, "BUILD_ERROR", " error:   missing   file ")
        self.assertEqual(a.failure_signature, b.failure_signature)

    def test_state_round_trip_preserves_guard_behavior(self):
        guard = LoopGuard()
        guard.evaluate(self.action, self.failure)
        restored = LoopGuard.from_state(guard.export_state())
        self.assertEqual(restored.evaluate(self.action, self.failure), Decision.REQUIRE_STRATEGY_CHANGE)

    def test_different_target_is_not_same_action(self):
        guard = LoopGuard()
        guard.evaluate(self.action, self.failure)
        other = Action("shell", "run", {"cmd": "cargo test"}, "other-workspace", "state-A")
        self.assertEqual(guard.evaluate(other, self.failure), Decision.ALLOW)

    def test_success_resets_active_failure_streak(self):
        guard = LoopGuard()
        guard.evaluate(self.action, self.failure)
        guard.evaluate(self.action, Outcome(0))
        self.assertEqual(guard.evaluate(self.action, self.failure), Decision.ALLOW)

    def test_no_progress_requires_consecutive_empty_observations(self):
        tracker = NoProgressTracker(replan_threshold=3)
        empty = ProgressObservation()
        self.assertFalse(tracker.observe(empty))
        self.assertFalse(tracker.should_replan)
        tracker.observe(empty)
        self.assertFalse(tracker.should_replan)
        tracker.observe(empty)
        self.assertTrue(tracker.should_replan)

    def test_new_evidence_resets_no_progress_streak(self):
        tracker = NoProgressTracker(replan_threshold=2)
        tracker.observe(ProgressObservation())
        self.assertTrue(tracker.observe(ProgressObservation(new_evidence_ids=("EV-1",))))
        self.assertEqual(tracker.no_progress_streak, 0)
        self.assertFalse(tracker.should_replan)

    def test_duplicate_evidence_is_not_new_progress(self):
        tracker = NoProgressTracker(replan_threshold=2)
        item = ProgressObservation(new_evidence_ids=("EV-1",))
        self.assertTrue(tracker.observe(item))
        self.assertFalse(tracker.observe(item))

    def test_progress_tracker_state_round_trip(self):
        tracker = NoProgressTracker(replan_threshold=2)
        tracker.observe(ProgressObservation(newly_satisfied_requirement_ids=("REQ-1@transition-1",)))
        restored = NoProgressTracker.from_state(tracker.export_state())
        self.assertFalse(restored.observe(ProgressObservation(newly_satisfied_requirement_ids=("REQ-1@transition-1",))))

    def test_action_rejects_non_json_arguments(self):
        with self.assertRaises(TypeError):
            Action("tool", "op", {"bad": object()}, "target", "state")

    def test_action_rejects_non_finite_json_number(self):
        with self.assertRaises(ValueError):
            Action("tool", "op", {"bad": float("nan")}, "target", "state")


if __name__ == "__main__":
    unittest.main()
