"""Fictional completion regressions against the selected whole pipeline.

No database, provider, subprocess or production clock/configuration is changed.
Past timestamps model an already expired sibling; barriers control late return.
These tests are source preparation until the finite launcher is reviewed.
"""
import threading
import time
import unittest

from packages.spine.understand import pipeline as P
from packages.spine.understand.client import (
    CallAborted, CallResult, ObservationFacts, ProviderStreamError, WireObservation)
from packages.spine.understand.runs import Prompt
from packages.spine.understand.contracts import U1Relevance


def claim():
    return {"rationale": "A fictional obstruction.", "confidence": .9,
            "campus_relevant": True, "emergency_like": False,
            "person_implicating": False}


def refusal_observation(*, failed=False):
    return WireObservation(ObservationFacts(
        protocol="openai_compat", frame_count=3, stream_bytes=140,
        terminal_seen=not failed, http_status=200,
        exit_code="provider_error" if failed else "complete",
        error_code="api_error" if failed else None,
        identity_count=0, empty_identity_count=0, invalid_identity_count=0,
        identity_overflow=False, conflicting_identity_kinds=(),
        refusal_signals=("openai_delta_refusal",), tokens_in=17, tokens_out=4,
        invalid_usage_fields=(), overflow_usage_fields=(), answer_chars=0), ())


class CompletionContracts(unittest.TestCase):
    def setUp(self):
        self.threads = []
        self.releases = []
        self.budgets = dict(P.BUDGETS)
        self.breaker = dict(P.BREAKER)

    def tearDown(self):
        for event in self.releases:
            event.set()
        for thread in self.threads:
            thread.join(2)
            self.assertFalse(thread.is_alive(), "Owned fictional call survived cleanup.")
        self.assertEqual(P.BUDGETS, self.budgets)
        self.assertEqual(P.BREAKER, self.breaker)

    def start(self, call, *, step="u1", prompt="fictional input", started=None):
        slot = P._Slot(started=time.monotonic() if started is None else started)
        thread = threading.Thread(target=P._run_step, args=(call, step, prompt, slot))
        self.threads.append(thread)
        thread.start()
        return slot

    def await_one(self, slot, *, step="u1", round_started=None):
        health = P.ProviderHealth()
        result, pending = P._await_round({step: slot}, health,
            slot.started if round_started is None else round_started, {})
        self.assertEqual(pending, {})
        return result[step], health

    def test_nested_return_is_owned_before_other_code_can_change_it(self):
        answer = {"rationale": "Fictional location evidence.", "confidence": .9,
            "graph_release_ref": "fictional-graph/v1", "no_match": False,
            "candidates": [{"entity_ref": "fictional-entrance", "rank": 1, "score": .9}]}
        slot = self.start(lambda *args: CallResult(answer, 11, 7, "fictional-model"), step="u3")
        self.assertTrue(slot.done.wait(2))
        answer["candidates"][0]["entity_ref"] = "changed-after-return"
        answer["candidates"].append({"entity_ref": "extra-after-return", "rank": 2, "score": .8})
        (parsed, _), health = self.await_one(slot, step="u3")
        self.assertEqual([row.entity_ref for row in parsed.candidates], ["fictional-entrance"])
        self.assertEqual(len(health.outcomes), 1)

    def test_already_completed_sibling_after_hard_deadline_is_not_accepted(self):
        started = time.monotonic() - P.BUDGETS["hard_timeout_seconds"] - 1
        slot = self.start(lambda *args: CallResult(claim(), 11, 7), started=started)
        self.assertTrue(slot.done.wait(2))
        (parsed, _), health = self.await_one(slot)
        self.assertEqual(parsed.cause, "hard_timeout")
        self.assertEqual(len(health.outcomes), 1)
        self.assertFalse(health.outcomes[0][0])

    def test_timeout_snapshot_cannot_acquire_late_identity_or_usage(self):
        entered, release = threading.Event(), threading.Event()
        self.releases.append(release)
        def call(*args):
            entered.set()
            if not release.wait(2):
                raise AssertionError("Fictional late-call barrier expired.")
            return CallResult(claim(), 19, 23, "fictional-late-model")
        started = time.monotonic() - P.BUDGETS["hard_timeout_seconds"] - 1
        slot = self.start(call, started=started)
        self.assertTrue(entered.wait(1))
        (parsed, _), health = self.await_one(slot)
        # No progress was ever observed, so the earlier liveness deadline owns the timeout.
        self.assertEqual(parsed.cause, "first_progress")
        before = P._settled_metering(slot)
        release.set()
        self.assertTrue(slot.done.wait(2))
        self.assertEqual(P._settled_metering(slot), before)
        self.assertIsNone(before[0])
        self.assertEqual(len(health.outcomes), 1)

    def test_actual_output_usage_survives_missing_input_usage(self):
        slot = self.start(lambda *args: CallResult(claim(), None, 73))
        self.assertTrue(slot.done.wait(2))
        (parsed, _), _ = self.await_one(slot)
        self.assertTrue(parsed.campus_relevant)
        served, tin, tout, estimated = P._settled_metering(slot)
        self.assertEqual(tout, 73)
        self.assertGreater(tin, 0)
        self.assertTrue(estimated)

    def test_actual_input_usage_survives_missing_output_usage(self):
        slot = self.start(lambda *args: CallResult(claim(), 41, None))
        self.assertTrue(slot.done.wait(2))
        self.await_one(slot)
        _, tin, tout, estimated = P._settled_metering(slot)
        self.assertEqual(tin, 41)
        self.assertEqual(tout, 0)  # Explicit legacy estimate, never an actual zero.
        self.assertTrue(estimated)

    def test_card_visibility_deadline_does_not_settle_the_call(self):
        entered, release = threading.Event(), threading.Event()
        self.releases.append(release)
        def call(*args):
            entered.set()
            if not release.wait(2):
                raise AssertionError("Fictional visibility barrier expired.")
            return CallResult(claim(), 31, 7)
        slot = self.start(call)
        self.assertTrue(entered.wait(1))
        health = P.ProviderHealth()
        first, pending = P._await_round({"u1": slot}, health, slot.started, {},
                                       wait_until=time.monotonic())
        self.assertEqual(first, {})
        self.assertIs(pending["u1"], slot)
        self.assertEqual(health.outcomes, [])
        release.set()
        final, pending = P._await_round(pending, health, slot.started, {})
        self.assertEqual(pending, {})
        self.assertTrue(final["u1"][0].campus_relevant)
        self.assertEqual(P._settled_metering(slot), (None, 31, 7, False))
        self.assertEqual(len(health.outcomes), 1)

    def test_refusal_facts_prevent_a_completed_positive_claim(self):
        observation = refusal_observation()
        slot = self.start(lambda *args: CallResult(claim(), 17, 4, None, observation))
        self.assertTrue(slot.done.wait(2))
        (parsed, _), health = self.await_one(slot)
        self.assertEqual(parsed.cause, "refusal")
        self.assertEqual(P._settled_metering(slot), (None, 17, 4, False))
        self.assertFalse(health.outcomes[0][0])
        self.assertFalse(hasattr(observation, "__dict__"))
        self.assertFalse(hasattr(observation.facts, "__dict__"))
        with self.assertRaises(AttributeError):
            observation.facts.refusal_signals = ()

    def test_transport_failure_preserves_coexisting_refusal_and_usage(self):
        observation = refusal_observation(failed=True)
        error = ProviderStreamError("api_error", observation=observation)
        def call(*args):
            raise error
        slot = self.start(call)
        self.assertTrue(slot.done.wait(2))
        error.observation = None
        (parsed, _), health = self.await_one(slot)
        self.assertEqual(parsed.cause, "transport_error")
        self.assertEqual(parsed.failure_kind, "api_error")
        self.assertEqual(P._settled_metering(slot), (None, 17, 4, False))
        self.assertEqual(slot.settled.completion.observation.facts.refusal_signals,
                         ("openai_delta_refusal",))
        self.assertEqual(len(health.outcomes), 1)
        self.assertFalse(health.outcomes[0][0])

    def test_split_prompt_estimate_counts_both_turns_not_tuple_length(self):
        prompt = Prompt("S" * 80, "U" * 120)
        slot = self.start(lambda *args: CallResult(claim(), None, None), prompt=prompt)
        self.assertTrue(slot.done.wait(2))
        self.await_one(slot)
        _, tin, _, estimated = P._settled_metering(slot)
        self.assertEqual(tin, 50)
        self.assertTrue(estimated)

    def test_exception_mutation_after_return_cannot_change_settled_cause(self):
        error = CallAborted("refusal")
        def call(*args):
            raise error
        slot = self.start(call)
        self.assertTrue(slot.done.wait(2))
        error.cause = "hard_timeout"
        (parsed, _), health = self.await_one(slot)
        self.assertEqual(parsed.cause, "refusal")
        self.assertEqual(len(health.outcomes), 1)
        self.assertFalse(health.outcomes[0][0])

    def test_provider_error_prose_is_not_copied_into_failure_kind(self):
        error = ProviderStreamError("fictional_private_marker", "fictional private body")
        error.kind = "fictional_private_marker"  # Bypass the constructor's clamp, not the consumer's.
        def call(*args):
            raise error
        slot = self.start(call)
        self.assertTrue(slot.done.wait(2))
        (parsed, _), _ = self.await_one(slot)
        self.assertEqual(parsed.cause, "transport_error")
        self.assertNotIn("fictional_private_marker", parsed.model_dump_json())
        self.assertNotIn("fictional private body", parsed.model_dump_json())

    def test_prevalidated_positive_contract_remains_compatible(self):
        result = U1Relevance.model_validate(claim())
        slot = self.start(lambda *args: CallResult(result, 13, 5))
        self.assertTrue(slot.done.wait(2))
        (parsed, _), health = self.await_one(slot)
        self.assertEqual(parsed, result)
        self.assertIsNot(parsed, result)
        self.assertTrue(health.outcomes[0][0])

    def test_non_json_output_fails_as_output_without_retaining_its_object(self):
        value = object()
        slot = self.start(lambda *args: value)
        self.assertTrue(slot.done.wait(2))
        (parsed, _), health = self.await_one(slot)
        self.assertEqual(parsed.cause, "invalid_output")
        self.assertFalse(health.outcomes[0][0])
        self.assertEqual(len(health.outcomes), 1)
