"""Fictional controls for aggregating an already scored case."""
from itertools import permutations
import unittest

from evals.tranche.scored_trials import aggregate_trials


MODEL = "example-candidate"
OTHER = "example-other-candidate"


def trial(n, score, model=MODEL):
    return {"trial": n, "model_id": model, "score": score}


class ScoredTrials(unittest.TestCase):
    def in_every_order(self, records, minimum, expected, models=(MODEL,)):
        for ordered in permutations(records):
            with self.subTest(records=ordered, minimum=minimum):
                self.assertEqual(aggregate_trials(iter(ordered), minimum=minimum),
                                 (expected, frozenset(models)))

    def test_required_repetitions_count_distinct_positive_trial_ids(self):
        self.in_every_order([], 1, "unobserved", models=())
        self.in_every_order([trial(4, True)], 1, "passed")
        self.in_every_order([trial(4, True), trial(7, True)], 3, "unobserved")
        self.in_every_order([trial(4, True), trial(7, True), trial(9, True)], 3, "passed")

    def test_duplicate_passing_records_never_qualify_a_case(self):
        self.in_every_order([trial(1, True), trial(1, True)], 1, "unobserved")
        self.in_every_order([trial(1, True), trial(1, True), trial(2, True)], 3, "unobserved")
        self.in_every_order([trial(1, True), trial(1, True), trial(2, True), trial(3, True)],
                            3, "unobserved")

    def test_explicit_failure_survives_an_identical_copy_or_missing_repetition(self):
        self.in_every_order([trial(1, False)], 3, "failed")
        self.in_every_order([trial(1, False), trial(1, False)], 3, "failed")
        self.in_every_order([trial(1, False), trial(1, False), trial(2, True), trial(3, True)],
                            3, "failed")

    def test_disagreement_on_one_trial_requires_independent_failure_evidence(self):
        conflict = [trial(1, False), trial(1, True)]
        self.in_every_order(conflict + [trial(2, True)], 1, "unobserved")
        self.in_every_order(conflict + [trial(1, False)], 1, "unobserved")
        self.in_every_order(conflict + [trial(2, False)], 3, "failed")

    def test_missing_score_cannot_erase_an_attributed_failure(self):
        self.in_every_order([trial(1, True), trial(2, None)], 1, "unobserved")
        self.in_every_order([trial(1, False), trial(2, None)], 3, "failed")
        self.in_every_order([trial(1, False), trial(1, None)], 3, "failed")

    def test_invalid_scores_leave_evidence_missing(self):
        for value in (0, 1, "false", [], {}):
            with self.subTest(value=value):
                self.in_every_order([trial(1, value)], 1, "unobserved")
        self.in_every_order([{"trial": 1, "model_id": MODEL}], 1, "unobserved")

    def test_missing_or_malformed_identity_cannot_supply_or_erase_a_measurement(self):
        invalid = [None, {}, {"score": False, "model_id": MODEL}, {"score": False, "trial": 1}]
        invalid.extend(trial(n, False, OTHER) for n in (0, -1, True, 1.0, "1", None))
        invalid.extend(trial(1, False, model) for model in (None, False, 17, "", "  ", []))
        for record in invalid:
            with self.subTest(record=record):
                self.in_every_order([record], 1, "unobserved", models=())
                self.in_every_order([trial(1, True), record], 1, "unobserved")
                self.in_every_order([trial(1, False), record], 3, "failed")

    def test_model_evidence_includes_all_attributed_candidates(self):
        self.in_every_order([trial(1, True), trial(2, True, OTHER)], 2, "unobserved", (MODEL, OTHER))
        self.in_every_order([trial(1, True), trial(2, None, OTHER)], 2, "unobserved", (MODEL, OTHER))
        self.in_every_order([trial(1, False), trial(1, False, OTHER)], 1, "unobserved", (MODEL, OTHER))
        self.in_every_order([trial(1, False), trial(2, None, OTHER)], 3, "failed", (MODEL, OTHER))

    def test_required_repetition_must_be_a_positive_integer(self):
        for minimum in (0, -1, True, 1.0, "1", None):
            with self.subTest(minimum=minimum), self.assertRaises(ValueError):
                aggregate_trials([trial(1, True)], minimum=minimum)
