"""Repeated-trial evidence through the ordinary offline grader command."""
from copy import deepcopy
import unittest

from packages.spine.tests.fictional_pipeline import pipeline_packet
from packages.spine.tests.test_offline_recorded_judgments import case, run_grade
from packages.spine.tests.test_pipeline_observation import serialized


LABEL = "u1.not_campus"


class ReplayedTrials(unittest.TestCase):
    def test_a_replay_cannot_erase_a_measured_failure(self):
        passed = serialized(pipeline_packet()[0])
        failed = serialized(pipeline_packet("noncampus")[0])
        another_failure = deepcopy(failed)
        another_failure["claims"]["u1"]["rationale"] = "The example gallery is off campus."

        for name, replay, mark in (
            ("different failure", another_failure, "failed"),
            ("missing evidence", {}, "failed"),
            ("identical failure", failed, "failed"),
            ("conflicting grade", passed, "unobserved"),
        ):
            with self.subTest(replay=name):
                sample = case("example-gallery", LABEL)
                sample["observations"] = [
                    dict(packet, model_id="fixture", trial=trial)
                    for trial, packet in ((1, failed), (1, replay), (2, passed), (3, passed), (4, passed))
                ]

                status, rows = run_grade([sample])

                self.assertEqual(status, 1)
                self.assertEqual(rows[LABEL][mark], 1, rows[LABEL])
