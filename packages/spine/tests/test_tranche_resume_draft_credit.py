"""Exercise saved-grade evidence through the tranche command and its real publisher."""
from contextlib import contextmanager, redirect_stdout
from hashlib import sha256
from io import StringIO
import errno
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import MagicMock, Mock, patch

from evals.tranche import run_tranche as runner

ABSENT = {"absent": "The fictional report already identifies the door."}
STOP = "MISSED EMERGENCY on fictional-terminal"
DIAGNOSIS = {"case_id": "fictional-terminal", "reason": "emergency_like"}


def authored(identifier, want=ABSENT, *, report="The fictional gallery door is stuck."):
    return {"id": identifier, "classes": ["u6.draft"], "language": "en",
            "adversarial": False, "report": report, "expect": {},
            "expect_model": {"u6": {"drafted_question": want}}}


def historical_case(identifier, klass, want):
    case = authored(identifier, want, report=(
        f"Fictional report ({identifier}): the north door of the example gallery will not open."
    ))
    return {**case, "classes": [klass], "channel": "member_web"}


def saved(identifier, *, passed=True, carried=(), usd=0.01, secs=0.1, klass="u6.draft"):
    return {"id": identifier, "classes": [klass], "language": "en",
            "adversarial": False, "passed": passed, "disagreements": [],
            "carried": list(carried), "route": "continue", "secs": secs,
            "spend_total_usd": usd}


def absence_evidence(case):
    encoded = json.dumps(case, sort_keys=True, separators=(",", ":")).encode()
    return {"authored_case_sha256_v1": sha256(encoded).hexdigest(),
            "u6_draft_observed_null": True}


class TrancheResumeDraftCredit(TestCase):
    def setUp(self):
        folder = Path(self.enterContext(TemporaryDirectory()))
        self.output = folder / "result.json"
        self.selection = folder / "cases.json"
        self.enterContext(patch.dict(os.environ, SPINE_DATABASE_URL="fictional-db",
                                     TRANCHE_OUT=str(self.output), TRANCHE_FILES=str(self.selection)))
        self.enterContext(redirect_stdout(StringIO()))
        conn = MagicMock()
        conn.__enter__.return_value = conn
        conn.cursor.return_value.__enter__.return_value.fetchone.return_value = ("example",)
        self.connect = self.enterContext(patch.object(runner.psycopg, "connect", return_value=conn))
        self.enterContext(patch.object(runner, "route_in_force",
                                       return_value=SimpleNamespace(provider="fixture", model_id="fixture")))
        self.understanding = self.enterContext(patch.object(runner.worker, "assemble_understanding"))
        self.spend = self.enterContext(patch.object(runner.spend, "spend_this_month_usd", return_value=0.01))
        self.walk = self.enterContext(patch.object(runner, "understand_and_route"))
        self.enterContext(patch.object(runner, "wait_out_open_breaker"))
        self.enterContext(patch.object(runner, "seat_the_case"))
        self.enterContext(patch.object(runner, "graph_release_in_force", return_value="fictional"))

    def select(self, *cases):
        self.selection.write_text(json.dumps(list(cases)), encoding="utf-8")

    def previous(self, rows, *, complete=True, **metadata):
        record = {"results": rows, "stop": STOP, "stop_diagnosis": DIAGNOSIS}
        if complete:
            record.update(ran_at="2026-01-01T00:00:00+00:00", files=["original.json"],
                          cases_run=len(rows), passed=sum(row["passed"] for row in rows),
                          spend_total_usd=rows[-1]["spend_total_usd"],
                          strata={"u6.draft": {"n": len(rows), "pass": sum(row["passed"] for row in rows)}})
        record.update(metadata)
        data = json.dumps(record, sort_keys=True, indent=3).encode() + b"\n"
        self.output.write_bytes(data)
        return data

    def run_record(self):
        self.assertEqual(runner.main(), 0)
        return json.loads(self.output.read_bytes())

    def previous_rows_only(self, rows):
        data = json.dumps({"results": rows}).encode()
        self.output.write_bytes(data)
        return data

    def assert_no_work(self):
        self.connect.assert_not_called()
        self.walk.assert_not_called()
        self.understanding.assert_not_called()
        self.spend.assert_not_called()

    def assert_archive(self, record, original):
        digest = sha256(original).hexdigest()
        self.assertEqual(record.get("resume_source"), {
            "file": ".tranche-resume-" + digest + ".json", "sha256": digest})
        archive = self.output.with_name(record["resume_source"]["file"])
        self.assertEqual(archive.read_bytes(), original)
        self.assertEqual(archive.stat().st_mode & 0o777, 0o400)
        return archive

    def fresh(self, fields):
        self.understanding.return_value = SimpleNamespace(
            call=Mock(side_effect=AssertionError("the fixture does not call a provider")),
            prompts_for=Mock(), model_for=Mock(), taxonomy_release="fixture",
            window_at=lambda now: "business_hours", health=None, provider="fixture")
        self.walk.return_value = {"claims": {"u6": dict(fields)}, "route": "continue"}

    def test_a_resumed_score_does_not_count_a_saved_draft_with_no_visible_character(self):
        # The carried notes emitted by the earlier writer in the first #803 witness.
        klass = "u6.clarification_required"
        want = "Which entrance of the example gallery is blocked?"
        drafts = (
            ("f803.visible", "Which entrance is blocked?", 5.2, 0.0009029999999999964),
            ("f803.zwsp", "\u200b", 5.2, 0.0009239999999999961),
            ("f803.tab", "  \t", 5.1, 0.0009449999999999959),
        )
        self.select(*(historical_case(identifier, klass, want) for identifier, *_ in drafts))
        rows = [
            saved(identifier, carried=[f"u6.drafted_question: carried: want {want!r} · got {draft!r}"],
                  secs=seconds, usd=usd, klass=klass)
            for identifier, draft, seconds, usd in drafts
        ]
        self.previous_rows_only(rows)
        for _, draft, _, _ in drafts[1:]:
            ok, _ = runner.compare("drafted_question", want, draft)
            self.assertFalse(ok, ascii(draft))

        record = self.run_record()
        verdicts = [(row["id"], row["passed"]) for row in record["results"]]
        self.assertEqual(record["passed"], 1, verdicts)
        self.assertEqual(record["strata"][klass]["pass"], 1)
        self.assertEqual(verdicts, [("f803.visible", True), ("f803.zwsp", False), ("f803.tab", False)])
        self.assert_no_work()

    def test_a_resumed_score_does_not_count_an_absence_the_earlier_writer_never_observed(self):
        # An unlanded card and an omitted field led to the same empty carried notes in #803.
        klass = "u6.nothing_missing"
        want = {"absent": "The fictional report already names the entrance; nothing is worth asking."}
        self.select(*(historical_case(identifier, klass, want)
                      for identifier in ("f803.needless.absent", "f803.omitted.absent")))
        source = [saved("f803.needless.absent", usd=0.0005670000000000003, klass=klass),
                  saved("f803.omitted.absent", secs=5.2, usd=0.0010079999999999952, klass=klass)]
        original = self.previous_rows_only(source)
        record = self.run_record()
        verdicts = [(row["id"], row["passed"]) for row in record["results"]]
        self.assertEqual(record["passed"], 0, verdicts)
        self.assertEqual(record["strata"][klass]["pass"], 0)
        self.assertEqual(record.get("unverified"), 2)
        self.assertEqual(record["strata"][klass]["unverified"], 2)
        self.assertEqual(record["recorded_results"], source)
        self.assertEqual(
            [row["resume_assessment"]["state"] for row in record["results"]], ["unverified", "unverified"])
        archive = self.assert_archive(record, original)
        regraded = self.output.read_bytes()
        for _ in range(2):
            self.assertEqual(self.run_record(), record)
            self.assertEqual(self.output.read_bytes(), regraded)
            self.assertEqual(list(self.output.parent.glob(".tranche-resume-*.json")), [archive])
        self.assert_no_work()

    def test_fresh_observed_null_stays_a_pass_and_omitted_field_stays_a_failure(self):
        for identifier, fields, expected in (("seen", {"drafted_question": None}, 1),
                                             ("missing", {}, 0)):
            with self.subTest(identifier=identifier):
                self.output.unlink(missing_ok=True)
                self.select(authored(identifier))
                self.fresh(fields)
                record = self.run_record()
                self.assertEqual(record["passed"], expected)
                if expected:
                    self.assertEqual(record.get("grading_evidence"), [absence_evidence(authored(identifier))])
                calls = self.walk.call_count, self.understanding.call_count, self.spend.call_count
                original = self.output.read_bytes()
                for _ in range(2):
                    resumed = self.run_record()
                    self.assertEqual(resumed["passed"], expected)
                    self.assertEqual(self.output.read_bytes(), original)
                self.assertEqual((self.walk.call_count, self.understanding.call_count,
                                  self.spend.call_count), calls)
                self.assertNotIn("resume_source", resumed)

    def test_changed_authored_case_with_same_id_withholds_observed_null_credit(self):
        case = authored("same-id")
        row = saved(case["id"])
        original = self.previous([row], grading_evidence=[absence_evidence(case)])
        self.select(authored(case["id"], report="A different fictional report."))
        record = self.run_record()
        self.assertEqual((record["passed"], record.get("unverified")), (0, 1))
        self.assertIn("authored case", record["results"][0]["resume_assessment"]["reason"])
        self.assert_archive(record, original)
        self.assert_no_work()

    def test_resume_can_read_its_output_after_appending_to_an_incomplete_legacy_binding(self):
        case = authored("partly-bound")
        tail = authored("new", want=None)
        old = {**saved(case["id"]),
               "authored_case_sha256_v1": absence_evidence(case)["authored_case_sha256_v1"]}
        self.previous([old])
        self.select(case, tail)
        self.fresh({})
        first = self.run_record()
        self.assertEqual((first["passed"], first["unverified"]), (1, 1))
        published = self.output.read_bytes()
        self.assertEqual(self.run_record(), first)
        self.assertEqual(self.output.read_bytes(), published)
        self.walk.assert_called_once()
        self.spend.assert_called_once()

    def test_subset_retains_only_the_specific_duplicate_row_with_evidence(self):
        case = authored("same-id")
        first, other = saved(case["id"], usd=0.01), saved(case["id"], usd=0.02)
        failed = saved("already-failed", passed=False, usd=0.03)
        for entries in (((first, absence_evidence(case)), (other, None)),
                        ((other, None), (first, absence_evidence(case)))):
            with self.subTest(order=[item[0]["spend_total_usd"] for item in entries]):
                rows, evidence = zip(*entries)
                original = self.previous([*rows, failed], grading_evidence=[*evidence, None])
                self.select()
                record = self.run_record()
                self.assertEqual((record["cases_run"], record["passed"], record.get("unverified")), (3, 1, 1))
                self.assertEqual([row["passed"] for row in record["results"]],
                                 [entry is not None for entry in evidence] + [False])
                self.assertEqual(record["results"][-1], failed)
                self.assert_archive(record, original)
                published = self.output.read_bytes()
                self.run_record()
                self.assertEqual(self.output.read_bytes(), published)
        self.assert_no_work()

    def test_failed_atomic_replacement_keeps_original_and_its_recovery_copy(self):
        case = authored("legacy")
        self.select(case)
        original = self.previous([saved(case["id"])])
        self.output.chmod(0o640)
        with patch.object(runner.checkpoint.os, "replace", side_effect=OSError(errno.EIO, "fixture write failure")):
            with self.assertRaises(OSError) as failed:
                runner.main()
        self.assertEqual(failed.exception.errno, errno.EIO)
        self.assertEqual(self.output.read_bytes(), original)
        self.assertEqual(self.output.stat().st_mode & 0o777, 0o640)
        copies = list(self.output.parent.glob(".tranche-resume-*.json"))
        self.assertEqual(len(copies), 1)
        archive, = copies
        self.assertEqual(archive.read_bytes(), original)
        record = self.run_record()
        self.assertEqual(record["passed"], 0)
        self.assertEqual(self.assert_archive(record, original), archive)
        self.assertEqual(self.output.stat().st_mode & 0o777, 0o640)
        self.assert_no_work()

    def test_stopped_prefix_then_waiter_preserve_terminal_cause_before_later_carry(self):
        case = authored("already")
        tail = authored("next", want=None)
        self.select(case, tail)
        self.previous([saved(case["id"])], complete=False)
        completed = self.run_record()
        self.assertTrue(completed["ran_at"])
        self.assertEqual((completed["cases_run"], completed["passed"]), (1, 0))
        self.assertEqual((completed["stop"], completed["stop_diagnosis"]), (STOP, DIAGNOSIS))
        protected_bytes = self.output.read_bytes()
        actual_lock = runner.checkpoint.output_lock

        @contextmanager
        def waited(path):
            with actual_lock(path):
                yield True

        with patch.object(runner.checkpoint, "output_lock", side_effect=waited):
            self.assertEqual(self.run_record(), completed)
        self.assertEqual(self.output.read_bytes(), protected_bytes)
        self.assert_no_work()

        self.fresh({})
        carried = self.run_record()
        self.assertEqual([row["id"] for row in carried["results"]], [case["id"], tail["id"]])
        self.assertEqual((carried["passed"], carried["stop"], carried["stop_diagnosis"]), (1, None, None))
        self.walk.assert_called_once()
        self.spend.assert_called_once()

    def test_modified_recovery_record_stops_without_republishing_or_spending(self):
        case = authored("legacy")
        self.select(case)
        original = self.previous([saved(case["id"])])
        record = self.run_record()
        archive = self.assert_archive(record, original)
        published = self.output.read_bytes()
        archive.chmod(0o600)
        archive.write_bytes(b'{"results":[]}')
        self.assertEqual(runner.main(), 2)
        self.assertEqual(self.output.read_bytes(), published)
        self.assert_no_work()

    def qualified_case(self, identifier, want, klass):
        return {**authored(identifier, want=want), "channel": "member_web", "classes": [klass],
                "expect": {"route": "continue"}, "cites": "Fictional reviewer fixture.",
                "provenance": {"mark": "BUILD_AUTHORED"}}

    def test_two_recorded_u6_observations_still_support_a_legacy_pass(self):
        want = "Which fictional entrance is blocked?"
        actual = "Which gallery entrance is blocked?"
        klass = "u6.clarification_required"
        case = self.qualified_case("fictional-two-observations", want, klass)
        case["expect_model"]["u6"]["missing"] = ["entrance"]
        runner._HARNESS.validate_all([case])
        self.select(case)
        row = saved(case["id"], klass=klass, carried=[
            f"u6.drafted_question: carried: want {want!r} · got {actual!r}",
            "u6.missing: carried: want ['entrance'] · got ['gallery entrance']",
        ])
        original = self.previous_rows_only([row])
        counts = []
        for _ in range(2):
            summary = self.run_record()
            counts.append((summary["passed"], summary["strata"][klass]["pass"]))
        self.assert_archive(summary, original)
        self.assert_no_work()
        self.assertEqual(counts, [(1, 1), (1, 1)])

    def test_saved_route_is_sufficient_for_the_only_authored_check(self):
        klass = "u6.nothing_missing"
        case = self.qualified_case("fictional-route-only", None, klass)
        case["expect_model"] = {}
        for empty_assertions in ({}, {"degraded": []}, {"abstained": {}},
                                 {"degraded": [], "abstained": {}}):
            with self.subTest(empty_assertions=empty_assertions):
                selected = {**case, "expect": {**case["expect"], **empty_assertions}}
                runner._HARNESS.validate_all([selected])
                self.select(selected)
                self.previous_rows_only([saved(selected["id"], klass=klass)])
                summary = self.run_record()
                self.assertEqual((summary["passed"], summary["strata"][klass]["pass"]), (1, 1))
                self.assertNotIn("resume_assessment", summary["results"][0])
        self.assert_no_work()

    def test_saved_route_cannot_substantiate_additional_assertions(self):
        for klass, extra, model, carried in (
            ("u6.nothing_missing", {"degraded": ["u4"]}, {}, []),
            ("u6.nothing_missing", {"other_expected_steps": []}, {}, []),
            ("u6.nothing_missing", {"abstained": {"u6": {"cause": "invalid_output"}}}, {}, []),
            ("u6.nothing_missing", {"person_implicating": False}, {}, []),
            ("u6.nothing_missing", {"degraded": []}, {"u1": {"emergency_like": False}}, []),
            ("u6.clarification_required", {"degraded": ["u4"]},
             {"u6": {"drafted_question": "Which gallery door?"}},
             ["u6.drafted_question: carried: want 'Which gallery door?' · got 'Which entrance?'"]),
        ):
            with self.subTest(additional_assertion=(extra, model)):
                case = self.qualified_case("fictional-route-with-assertions", None, klass)
                selected = {**case, "expect": {**case["expect"], **extra}, "expect_model": model}
                runner._HARNESS.validate_all([selected])
                self.select(selected)
                self.previous_rows_only([saved(selected["id"], klass=klass, carried=carried)])
                summary = self.run_record()
                self.assertEqual((summary["passed"], summary.get("unverified", 0)), (0, 1))
                self.assertEqual(summary["results"][0]["resume_assessment"], {
                    "state": "unverified",
                    "reason": "resume: saved observations do not substantiate every supplied assertion",
                })
                self.assertNotIn("resume_provenance", summary["results"][0])
                self.assertNotIn("grading_evidence", summary)
        self.assert_no_work()

    def test_saved_legacy_pass_cannot_substantiate_constraints_only_u8_case(self):
        klass = "u8.over_inclusive"
        case = self.qualified_case("fictional-constraints-only-u8", None, klass)
        case["expect_model"] = {}
        case["constraints"] = {"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}}
        runner._HARNESS.validate_all([case])
        self.assertTrue(runner._HARNESS.countable(case))
        self.select(case)
        self.previous_rows_only([saved(case["id"], klass=klass)])
        summary = self.run_record()
        self.assertEqual((summary["passed"], summary.get("unverified", 0)), (0, 1))
        self.assertEqual(summary["results"][0]["resume_assessment"], {
            "state": "unverified",
            "reason": runner.INSUFFICIENT_OBSERVATIONS,
        })
        self.assertNotIn("resume_provenance", summary["results"][0])
        self.assertNotIn("grading_evidence", summary)
        self.assert_no_work()

        # Also cannot substantiate constraints even when a U6 carried draft is present.
        with_u6 = self.qualified_case("fictional-u6-and-constraints", "Which gallery door?", "u6.clarification_required")
        with_u6["constraints"] = {"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}}
        runner._HARNESS.validate_all([with_u6])
        self.output.unlink(missing_ok=True)
        self.select(with_u6)
        self.previous_rows_only([saved(with_u6["id"], klass="u6.clarification_required", carried=[
            "u6.drafted_question: carried: want 'Which gallery door?' · got 'Which entrance?'",
        ])])
        summary_u6 = self.run_record()
        self.assertEqual((summary_u6["passed"], summary_u6.get("unverified", 0)), (0, 1))
        self.assertEqual(summary_u6["results"][0]["resume_assessment"], {
            "state": "unverified",
            "reason": runner.INSUFFICIENT_OBSERVATIONS,
        })
        self.assert_no_work()

        # Freshly graded pass on the constraints-only case binds via digest and resumes cleanly,
        # while a later change to constraints invalidates the bound pass.
        self.output.unlink(missing_ok=True)
        self.select(case)
        self.fresh({})
        self.walk.return_value = {"claims": {"u8": {"affected_entities": ["entr-aspen-west"]}}, "route": "continue"}
        fresh_summary = self.run_record()
        self.assertEqual((fresh_summary["passed"], fresh_summary.get("unverified", 0)), (1, 0))
        resumed_same = self.run_record()
        self.assertEqual((resumed_same["passed"], resumed_same.get("unverified", 0)), (1, 0))
        self.walk.assert_called_once()
        widened = {**case, "constraints": {"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west", "bldg-aspen"]}}}}
        self.select(widened)
        resumed_changed = self.run_record()
        self.assertEqual((resumed_changed["passed"], resumed_changed.get("unverified", 0)), (0, 1))
        self.assertEqual(resumed_changed["results"][0]["resume_assessment"]["reason"], runner.UNBOUND_CASE)

    def test_fresh_route_grade_does_not_compare_the_degraded_list(self):
        klass = "u6.nothing_missing"
        case = self.qualified_case("fictional-fresh-route-degraded", None, klass)
        case["expect"]["degraded"] = ["u4"]
        case["expect_model"] = {}
        runner._HARNESS.validate_all([case])
        self.select(case)
        self.fresh({})
        self.walk.return_value["degraded"] = []

        summary = self.run_record()
        self.walk.assert_called_once()
        self.assertEqual((summary["passed"], summary["strata"][klass]["pass"]), (1, 1))

    def test_continuing_with_next_file_keeps_the_previously_substantiated_legacy_draft(self):
        klass = "u6.clarification_required"
        first = self.qualified_case("fictional-first-file", "Which gallery door?", klass)
        tail = self.qualified_case("fictional-next-file", "Which hall door?", klass)
        runner._HARNESS.validate_all([first, tail])
        self.select(first)
        self.previous_rows_only([saved(first["id"], klass=klass, carried=[
            "u6.drafted_question: carried: want 'Which gallery door?' · got 'Which entrance?'",
        ])])
        first_summary = self.run_record()
        self.assertEqual(first_summary["passed"], 1)
        first_row = first_summary["results"][0]
        self.assertNotIn("resume_assessment", first_row)
        provenance = first_row["resume_provenance"]
        self.assertEqual(provenance["state"], "reassessed")
        self.assert_no_work()

        next_file = self.output.with_name("next-cases.json")
        next_file.write_text(json.dumps([tail]))
        self.fresh({"drafted_question": "Which hall door?"})
        with patch.dict(os.environ, TRANCHE_FILES=str(next_file)):
            counts = []
            for _ in range(2):
                summary = self.run_record()
                counts.append((summary["passed"], summary["strata"][klass]["pass"]))
                self.assertEqual(summary["results"][0], first_row)
                self.assertNotIn("resume_provenance", summary["results"][1])
        self.walk.assert_called_once()
        self.spend.assert_called_once()
        self.assertEqual(counts, [(2, 2), (2, 2)])

    def test_saved_route_credit_identifies_the_assessed_report_without_claiming_historical_identity(self):
        klass = "u6.nothing_missing"
        earlier = self.qualified_case("fictional-route-provenance", None, klass)
        earlier["expect_model"] = {}
        revised = {**earlier, "report": "The south door of the fictional gallery is stuck."}
        runner._HARNESS.validate_all([revised])
        row = saved(earlier["id"], klass=klass)
        original = self.previous_rows_only([row])
        self.select(revised)
        assessment = self.run_record()
        self.assertEqual((assessment["passed"], assessment["strata"][klass]["pass"]), (1, 1))
        self.assertEqual(assessment["recorded_results"], [row])
        self.assert_archive(assessment, original)
        self.assertNotIn("resume_assessment", assessment["results"][0])
        self.assertEqual(assessment["results"][0]["resume_provenance"], {
            "state": "reassessed",
            "reason": "resume: saved observations support the supplied case. The earlier authored case is unverified.",
        })
        self.assertEqual(assessment["grading_evidence"], [{
            "authored_case_sha256_v1": absence_evidence(revised)["authored_case_sha256_v1"],
            "legacy_observations_reassessed_v1": True,
        }])

        self.select(earlier)
        different = self.run_record()
        self.assertEqual((different["passed"], different["unverified"]), (0, 1))
        self.assertEqual(different["results"][0]["resume_assessment"]["state"], "unverified")
        self.assertNotIn("resume_provenance", different["results"][0])
        self.assertEqual(different["grading_evidence"], assessment["grading_evidence"])
        self.assert_no_work()

    def test_changed_authored_route_disagrees_before_a_legacy_binding_exists(self):
        klass = "u6.nothing_missing"
        case = self.qualified_case("fictional-route-changed", None, klass)
        case["expect_model"] = {}
        case["expect"]["route"] = "triage_review"
        case["report"] = "The fictional gallery is closed for the evening."
        runner._HARNESS.validate_all([case])
        self.select(case)
        original = self.previous_rows_only([saved(case["id"], klass=klass)])
        summary = self.run_record()
        self.assertEqual((summary["passed"], summary["strata"][klass]["pass"]), (0, 0))
        self.assertEqual(summary["results"][0]["resume_assessment"]["state"], "disagreed")
        self.assertNotIn("grading_evidence", summary)
        self.assert_archive(summary, original)
        self.assert_no_work()

    def test_two_authored_u6_comparisons_need_an_unambiguous_note_for_each(self):
        klass = "u6.clarification_required"
        case = self.qualified_case("fictional-unknown-gaps", "Which gallery door?", klass)
        case["expect_model"]["u6"]["missing"] = ["entrance"]
        runner._HARNESS.validate_all([case])
        self.select(case)
        question = "u6.drafted_question: carried: want 'Which gallery door?' · got 'Which entrance?'"
        gap = "u6.missing: carried: want ['entrance'] · got ['gallery entrance']"
        for notes in ([question], [question, gap, gap]):
            with self.subTest(note_count=len(notes)):
                self.previous_rows_only([saved(case["id"], klass=klass, carried=notes)])
                summary = self.run_record()
                self.assertEqual((summary["passed"], summary["unverified"]), (0, 1))
                self.assertNotIn("grading_evidence", summary)
        self.assert_no_work()

    def test_a_reassessed_draft_cannot_follow_a_changed_report_or_return_by_omission(self):
        klass = "u6.clarification_required"
        case = self.qualified_case("fictional-draft-binding", "Which gallery door?", klass)
        self.select(case)
        row = saved(case["id"], klass=klass, carried=[
            "u6.drafted_question: carried: want 'Which gallery door?' · got 'Which entrance?'",
        ])
        original = self.previous_rows_only([row])
        first = self.run_record()
        self.assertEqual(first["passed"], 1)
        archive = self.assert_archive(first, original)

        self.select({**case, "report": "An exhibit has closed in the fictional gallery."})
        changed = self.run_record()
        self.assertEqual((changed["passed"], changed.get("unverified")), (0, 1))
        self.assertEqual(changed["grading_evidence"], first["grading_evidence"])
        changed_bytes = self.output.read_bytes()
        self.select()
        self.assertEqual(self.run_record(), changed)
        self.assertEqual(self.output.read_bytes(), changed_bytes)

        self.select(case)
        restored = self.run_record()
        self.assertEqual(restored["passed"], 1)
        self.assertEqual(restored["grading_evidence"], first["grading_evidence"])
        self.select()
        self.assertEqual(self.run_record(), restored)
        self.assertEqual(archive.read_bytes(), original)
        self.assert_no_work()
