"""Which prior packet errors can the surviving evidence distinguish?"""
import hashlib
import json
from contextlib import redirect_stdout
from datetime import datetime
from io import StringIO
from unittest import TestCase

from packages.spine.tests import test_tranche_u7_source as fixture


class PriorPacket(TestCase):
    def setUp(self):
        self.runner = fixture.OrdinaryU7Source()
        self.runner.setUp()
        self.cases = fixture.tranche.load_cases(["packet_blanks.json"])[:2]
        self.enterContext(redirect_stdout(StringIO()))

    def test_legacy_fields_require_field_specific_evidence(self):
        for case in self.cases:
            full = fixture.tranche._HARNESS.response_for(case, "u7")
            full.pop("source_and_timestamp")
            legacy_case = {"expect_model": case["expect_model"]}
            for field, expected_value in full.items():
                if field not in case["expect_model"]["u7"]:
                    continue
                wrong_value = ["a different fictional value"] if isinstance(expected_value, list) else "a different fictional value"
                for state, value in (("missing", None), ("explicit null", None), ("valid", expected_value), ("mismatch", wrong_value)):
                    fields = dict(full)
                    if state == "missing":
                        del fields[field]
                    else:
                        fields[field] = value
                    notes, carried = fixture.tranche.grade_case_model(legacy_case, {"u7": fields})
                    # These are exactly the old null-default notes, whether the
                    # value was missing or explicitly supplied. Other notes can prove a mismatch.
                    prior = {"id": case["id"], "classes": case["classes"], "route": "continue",
                             "passed": not notes, "disagreements": notes, "carried": carried,
                             "u7_source_observation": {"status": "unavailable", "reason": "missing source"},
                             "spend_total_usd": 0}
                    with self.subTest(case=case["id"], field=field, state=state):
                        for presence in (None, sorted(fields)):
                            row = dict(prior)
                            if presence is not None:
                                row["u7_observed_fields"] = presence
                            out, _, walk = self.runner.cli(case=case, headers=[], seals=[], prior=row)
                            walk.assert_not_called()
                            bad = bool(notes) and (state == "mismatch" or (presence is not None and state == "explicit null"))
                            self.assertIs(out["results"][0]["passed"], False if bad else None)
                            self.assertEqual(out["strata"][case["classes"][0]]["n"], int(bad))
                            self.assertEqual(out["u7_source"]["n"], 0)

    def test_byte_identical_original_is_kept_and_reconciliation_is_idempotent(self):
        case = self.cases[0]
        prior = {"id": case["id"], "classes": case["classes"], "route": "triage_review",
                 "passed": False, "disagreements": [], "carried": [], "spend_total_usd": 0}
        original = (json.dumps({"results": [prior]}, indent=3) + "\r\n").encode()
        snapshots = {}
        out, _, walk = self.runner.cli(case=case, headers=[], seals=[], checkpoint=original, snapshots=snapshots)
        walk.assert_not_called()
        [row] = out["results"]
        digest = hashlib.sha256(original).hexdigest()
        self.assertEqual(snapshots, {f"fictional.json.legacy-{digest}": original})
        self.assertEqual(row["u7_legacy_checkpoint_sha256"], digest)
        self.assertIs(row["passed"], False)
        self.assertEqual(len(row["disagreements"]), 1)
        again = {}
        replay, _, walk = self.runner.cli(case=case, headers=[], seals=[], prior=row, snapshots=again)
        walk.assert_not_called()
        self.assertEqual(again, {})
        self.assertEqual(replay["results"], out["results"])
        self.assertEqual(replay["strata"], out["strata"])

    def test_checkpoint_without_a_result_list_never_restarts_the_walk(self):
        snapshots = {}
        out, _, walk = self.runner.cli(case=self.cases[0], headers=[], seals=[],
                                       checkpoint=b'{"interrupted":true}', snapshots=snapshots, expected_code=2)
        walk.assert_not_called()
        self.assertEqual(out, {"interrupted": True})
        self.assertEqual(snapshots, {})

    def test_prior_utc_ambiguity_is_archived_at_each_previous_measurement_stage(self):
        case = self.cases[0]
        stamp = datetime.fromisoformat(case["tranche_u7_received_at"])
        valid = case["channel"] + " " + stamp.isoformat()
        for spelling, expected in ((valid, "unavailable"), ("member_sms " + stamp.isoformat(), "wrong"),
                                   (case["channel"] + " 2026-08-14T03:14:00Z", "wrong")):
            source = fixture.tranche.u7_source.compare(case["channel"], stamp, spelling, fixture.tranche._HARNESS.CHANNELS)
            source.update(timestamp_version=3, unresolved_timestamp=True, status="wrong")
            for stage in ({}, {"u7_evidence": {"version": 1}}, {"u7_legacy_checkpoint_sha256": "previous-archive"}):
                row = {"id": case["id"], "classes": case["classes"], "route": "continue", "passed": False,
                       "disagreements": ["u7.source_and_timestamp: earlier grammar could not resolve a clock"],
                       "spend_total_usd": 0, "u7_source_observation": source, **stage}
                with self.subTest(spelling=spelling, stage=stage):
                    original = (json.dumps({"results": [row]}, indent=2) + "\r\n").encode()
                    archives = {}
                    out, _, walk = self.runner.cli(case=case, headers=[], seals=[], checkpoint=original, snapshots=archives)
                    walk.assert_not_called()
                    [derived] = out["results"]
                    self.assertEqual(derived["u7_source_observation"]["status"], expected)
                    self.assertIs(derived["passed"], None if expected == "unavailable" else False)
                    if expected == "unavailable":
                        self.assertEqual(list(archives.values()), [original])
                    again = {}
                    repeated, _, walk = self.runner.cli(case=case, headers=[], seals=[], prior=derived, snapshots=again)
                    walk.assert_not_called()
                    self.assertEqual(repeated["results"], out["results"])
                    self.assertEqual(again, {})

    def test_prior_source_versions_separate_proven_contradiction_from_ambiguity(self):
        for case in self.cases:
            instant = datetime.fromisoformat(case["tranche_u7_received_at"])
            valid = case["channel"] + " " + instant.isoformat()
            different = "member_sms" if case["channel"] == "member_web" else "member_web"
            for text, version, ambiguous, want in (
                (valid, None, False, "unavailable"), (valid, 2, False, "correct"),
                (valid, 3, False, "correct"), (valid, 2, True, "unavailable"),
                (different + " " + instant.isoformat(), None, False, "wrong"),
                (different + " " + instant.isoformat(), 2, True, "wrong"),
                (valid, 3, True, "unavailable"), (valid, 4, True, "unavailable"), (valid, 5, True, "wrong"),
                (valid, 4, False, "unavailable"), (different + " " + instant.isoformat(), 4, False, "wrong"),
            ):
                with self.subTest(case=case["id"], text=text, version=version, ambiguous=ambiguous):
                    source = fixture.tranche.u7_source.compare(case["channel"], instant, text, fixture.tranche._HARNESS.CHANNELS)
                    source.pop("timestamp_version")
                    if version:
                        source["timestamp_version"] = version
                    if ambiguous:
                        source.update(status="wrong", unresolved_timestamp=True)
                    row = {"id": case["id"], "classes": case["classes"], "route": "continue", "passed": True,
                           "disagreements": [], "carried": [], "spend_total_usd": 0, "u7_source_observation": source}
                    out, _, walk = self.runner.cli(case=case, headers=[], seals=[], prior=row)
                    walk.assert_not_called()
                    self.assertEqual(out["results"][0]["u7_source_observation"]["status"], want)
                    # The older source record cannot establish the presence of all the other fields.
                    self.assertIs(out["results"][0]["passed"], False if want == "wrong" else None)
