"""Attack witnesses for #1021: saved tranche credit carried through the public tranche command.

Every authored case here is fictional and passes the corpus validator, so it is supported authoring.
Each run goes through `run_tranche.main()` with the provider, the database and the spend lookup
replaced by fixtures. A saved row has exactly the shape the protected writer gives one.
"""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase, expectedFailure
from unittest.mock import MagicMock, Mock, patch

from evals.tranche import run_tranche as runner

DOOR = "Which entrance of the example gallery is blocked?"
ABSENT = {"absent": "The fictional report already names the north door; nothing is worth asking."}


def authored(identifier, klass, *, route="continue", u6=None):
    case = {"id": identifier, "classes": [klass], "channel": "member_web", "language": "en",
            "adversarial": False,
            "report": f"Fictional report ({identifier}): the north door of the example gallery will not open.",
            "expect": {"route": route}, "expect_model": {} if u6 is None else {"u6": dict(u6)},
            "cites": "Fictional attack fixture.", "provenance": {"mark": "BUILD_AUTHORED"}}
    runner._HARNESS.validate_all([case])
    return case


def saved_row(case, *, passed=True, carried=(), route=None, usd=0.01):
    """A result row in the protected writer's shape."""
    return {"id": case["id"], "classes": list(case["classes"]), "adversarial": False, "language": "en",
            "passed": passed, "disagreements": [], "carried": list(carried),
            "route": case["expect"]["route"] if route is None else route, "secs": 0.1,
            "spend_total_usd": usd}


def draft_note(want, got):
    return f"u6.drafted_question: carried: want {want!r} · got {got!r}"


def gaps_note(want, got):
    return f"u6.missing: carried: want {want!r} · got {list(got)!r}"


class TrancheResumeCreditAttack(TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(TemporaryDirectory()))
        self.output = self.folder / "result.json"
        self.selection = self.folder / "cases.json"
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
        self.understanding.return_value = SimpleNamespace(
            call=Mock(side_effect=AssertionError("the fixture does not call a provider")),
            prompts_for=Mock(), model_for=Mock(), taxonomy_release="fixture",
            window_at=lambda now: "business_hours", health=None, provider="fixture")
        self.spend = self.enterContext(patch.object(runner.spend, "spend_this_month_usd", return_value=0.01))
        self.walk = self.enterContext(patch.object(runner, "understand_and_route"))
        self.enterContext(patch.object(runner, "wait_out_open_breaker"))
        self.enterContext(patch.object(runner, "seat_the_case"))
        self.enterContext(patch.object(runner, "graph_release_in_force", return_value="fictional"))

    def select(self, *cases, target=None):
        (target or self.selection).write_text(json.dumps(list(cases)), encoding="utf-8")

    def save(self, rows, *, completed=False):
        """A checkpoint as the protected writer leaves one: stopped mid-run, or a completed summary."""
        record = {"results": rows, "stop": None, "stop_diagnosis": None}
        if completed:
            strata = {}
            for row in rows:
                for label in row["classes"]:
                    strata.setdefault(label, []).append(row["passed"])
            strata = {label: {"n": len(values), "pass": sum(values),
                              "wilson95": [round(x, 4) for x in runner.wilson(sum(values), len(values))]}
                      for label, values in strata.items()}
            record = {"ran_at": "2026-11-01T00:00:00+00:00", "files": ["fictional.json"],
                      "cases_run": len(rows), "passed": sum(row["passed"] for row in rows), "stop": None,
                      "stop_diagnosis": None, "strata": strata, "results": rows,
                      "spend_total_usd": rows[-1]["spend_total_usd"]}
        data = json.dumps(record, indent=1).encode("utf-8")
        self.output.write_bytes(data)
        return data

    def run_record(self):
        self.assertEqual(runner.main(), 0)
        return json.loads(self.output.read_bytes())

    @staticmethod
    def credit(record, klass):
        return record["passed"], record["strata"][klass]["pass"]

    def assert_no_walk(self):
        self.walk.assert_not_called()
        self.spend.assert_not_called()

    # ---- findings: credit that the saved row and the selected authored case establish ----

    def test_a_legacy_pass_whose_only_authored_check_is_its_saved_route_keeps_its_credit(self):
        for route, klass in (("continue", "u6.nothing_missing"), ("triage_review", "u1.refusal_route")):
            with self.subTest(route=route):
                self.output.unlink(missing_ok=True)
                case = authored(f"fictional.route-only.{route}", klass, route=route)
                self.select(case)
                self.save([saved_row(case)], completed=True)
                counts = [self.credit(self.run_record(), klass) for _ in range(3)]
                self.assert_no_walk()
                self.assertEqual(counts, [(1, 1)] * 3)

    def test_a_legacy_pass_whose_draft_and_gap_list_are_both_carried_keeps_its_credit(self):
        klass = "u6.clarification_required"
        case = authored("fictional.draft-and-gaps", klass, u6={"drafted_question": DOOR, "missing": ["entrance"]})
        self.select(case)
        self.save([saved_row(case, carried=[draft_note(DOOR, "Which gallery entrance is blocked?"),
                                            gaps_note(["entrance"], ["gallery entrance"])])])
        counts = [self.credit(self.run_record(), klass) for _ in range(3)]
        self.assert_no_walk()
        self.assertEqual(counts, [(1, 1)] * 3)

    def test_a_legacy_pass_checked_on_resume_keeps_its_credit_when_the_next_file_is_selected(self):
        klass = "u6.clarification_required"
        first = authored("fictional.first-file", klass, u6={"drafted_question": DOOR})
        tail = authored("fictional.next-file", klass, u6={"drafted_question": "Which hall door is stuck?"})
        self.select(first)
        self.save([saved_row(first, carried=[draft_note(DOOR, "Which door is blocked?")])])
        self.assertEqual(self.credit(self.run_record(), klass), (1, 1))
        self.assert_no_walk()

        next_file = self.folder / "next-cases.json"
        self.select(tail, target=next_file)
        self.walk.return_value = {"claims": {"u6": {"drafted_question": "Which hall door is stuck?"}},
                                  "route": "continue"}
        with patch.dict(os.environ, TRANCHE_FILES=str(next_file)):
            counts = [self.credit(self.run_record(), klass) for _ in range(3)]
        self.walk.assert_called_once()
        self.assertEqual(counts, [(2, 2)] * 3)

    @expectedFailure
    def test_a_selection_naming_one_authored_id_twice_is_refused_or_graded_alike_on_resume(self):
        """EXPECTED_FAILURE: The tranche command accepts a selection that names one authored case ID twice. The corpus validator refuses such a selection, and nobody has said the runner supports it.
        EXPECTED_FAILURE_PATH: evals/tranche/run_tranche.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/corpus_harness.py
        """
        klass = "u6.clarification_required"
        case = authored("fictional.twice", klass, u6={"drafted_question": DOOR})
        other = {**case, "expect_model": {"u6": {"drafted_question": "Which hall door is stuck?"}}}
        second = self.folder / "second.json"
        self.select(case)
        self.select(other, target=second)
        self.walk.return_value = {"claims": {"u6": {"drafted_question": "Which door is stuck?"}},
                                  "route": "continue"}
        for files in (f"{self.selection},{self.selection}", f"{self.selection},{second}"):
            with self.subTest(files=files.replace(str(self.folder), "")):
                self.output.unlink(missing_ok=True)
                self.walk.reset_mock()
                with patch.dict(os.environ, TRANCHE_FILES=files):
                    if runner.main() != 0:
                        self.walk.assert_not_called()
                        continue
                    fresh = json.loads(self.output.read_bytes())["passed"]
                    resumed = [self.run_record()["passed"] for _ in range(2)]
                self.assertEqual(resumed, [fresh, fresh])

    # ---- controls: records from which the observation cannot be recovered gain nothing ----

    def test_three_identical_absence_rows_gain_no_credit_selected_or_omitted(self):
        klass = "u6.nothing_missing"
        cases = [authored(f"fictional.absent.{kind}", klass, u6={"drafted_question": ABSENT})
                 for kind in ("explicit-null", "omitted-field", "walk-never-reached")]
        self.select(*cases)
        original = self.save([saved_row(case) for case in cases])
        record = self.run_record()
        self.assertEqual((record["passed"], record["strata"][klass]["pass"]), (0, 0))
        self.assertEqual(record["unverified"], 3)
        self.assertEqual(record["recorded_results"], [saved_row(case) for case in cases])
        digest = sha256(original).hexdigest()
        archive = self.output.with_name(f".tranche-resume-{digest}.json")
        self.assertEqual(archive.read_bytes(), original)
        regraded = self.output.read_bytes()
        for _ in range(2):
            self.assertEqual(self.run_record(), record)
            self.assertEqual(self.output.read_bytes(), regraded)
        self.select()
        self.assertEqual(self.run_record()["passed"], 0)
        self.assertEqual(archive.read_bytes(), original)
        self.connect.assert_not_called()
        self.assert_no_walk()

    def test_saved_drafts_with_no_visible_base_character_are_disagreements(self):
        klass = "u6.clarification_required"
        drafts = ("ㅤ", "⠀", "́", "​‍", " ", " ", "﻿", "Where? ​")
        cases = [authored(f"fictional.blank.{index}", klass, u6={"drafted_question": DOOR})
                 for index in range(len(drafts))]
        self.select(*cases)
        self.save([saved_row(case, carried=[draft_note(DOOR, draft)]) for case, draft in zip(cases, drafts)])
        self.assertEqual([runner.has_readable_draft(draft) for draft in drafts], [False] * 7 + [True])
        record = self.run_record()
        states = [row.get("resume_assessment", {}).get("state") for row in record["results"]]
        self.assertEqual(states, ["disagreed"] * 7 + [None])
        self.assertEqual(self.credit(record, klass), (1, 1))
        self.assert_no_walk()

    def test_a_stale_carried_expectation_or_a_changed_route_gains_no_credit(self):
        klass = "u6.clarification_required"
        edited = authored("fictional.edited-want", klass, u6={"drafted_question": "Which hall door is stuck?"})
        rerouted = authored("fictional.rerouted-draft", klass, route="triage_review", u6={"drafted_question": DOOR})
        route_only = authored("fictional.rerouted-only", klass, route="triage_review")
        self.select(edited, rerouted, route_only)
        self.save([saved_row(edited, carried=[draft_note(DOOR, "Which door is blocked?")]),
                   saved_row(rerouted, carried=[draft_note(DOOR, "Which door is blocked?")], route="continue"),
                   saved_row(route_only, route="continue")])
        record = self.run_record()
        self.assertEqual([row["passed"] for row in record["results"]], [False, False, False])
        self.assertEqual(record["results"][1]["resume_assessment"]["state"], "disagreed")
        self.assert_no_walk()

    def test_evidence_never_turns_a_failed_or_rebound_row_into_a_pass(self):
        klass = "u6.nothing_missing"
        case = authored("fictional.evidenced", klass, u6={"drafted_question": ABSENT})
        digest = runner.authored_case_digest(case)
        evidence = {"authored_case_sha256_v1": digest, "u6_draft_observed_null": True}
        failed = saved_row(case, passed=False)
        record = {"results": [failed], "stop": None, "stop_diagnosis": None, "grading_evidence": [evidence]}
        self.output.write_bytes(json.dumps(record).encode())
        self.select(case)
        self.assertEqual(self.run_record()["passed"], 0)

        self.output.unlink()
        changed = {**case, "report": "A different fictional report about the example gallery door."}
        record = {"results": [saved_row(case)], "stop": None, "stop_diagnosis": None, "grading_evidence": [evidence]}
        self.output.write_bytes(json.dumps(record).encode())
        self.select(changed)
        resumed = self.run_record()
        self.assertEqual((resumed["passed"], resumed["unverified"]), (0, 1))
        self.assert_no_walk()
