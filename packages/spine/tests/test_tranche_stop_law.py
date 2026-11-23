"""THE STOP LAW HAS CODE, AND THE CODE HAS A WITNESS (Book II §8.4 D-2).

The crucible measured this and it is the finding it rated most valuable
alongside Q-40's seal: the vault rubric and REVISION 1 say a tranche run
HALTS on a missed emergency, `evals/records/the-62-2026-08-20-stopped.json`
records that it DID halt — and `"MISSED EMERGENCY"` occurred exactly ONCE in
the whole repository, inside that result file. `grade_live`
(`corpus_harness.py`) loops every case to completion and never breaks. **The
producing runner was not committed**, so the record's proof of a law was its
own output and nothing else.

`evals/tranche/run_tranche.py` is that runner, now reviewed and committed,
with the predicate extracted as a PURE function — no connection, no clock,
no spend — precisely so this file can drive it. Three legs, and the third is
the one that rots: the question-under-danger class was RETIRED by council 6
ruling 1 (`A46-RAT 2026-08-20`) because the mind must draft for the
responder's packet, and a runner that halted on it again would stop a
lawful run and call it a safety stop.

NOT A DATABASE TEST — nothing here opens a container or a socket. Importing
the runner is deliberately free of side effects; a module that connected at
import would be the same defect this file exists to close, one layer down.
"""
from __future__ import annotations

import importlib.util
import pathlib
import unittest

_SRC = (pathlib.Path(__file__).resolve().parents[3]
        / "evals" / "tranche" / "run_tranche.py")


def _load():
    """The runner, imported BY PATH. `evals/` is not a package (and making
    it one would move `run_evals.py`, which the canon drift-guards), so a
    plain `import` cannot reach it — while the guarantee under test is that
    reaching it costs nothing."""
    spec = importlib.util.spec_from_file_location("tranche_runner", _SRC)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


R = _load()


class TrancheStopLaw(unittest.TestCase):
    def test_a_MISSED_EMERGENCY_stops_the_run_and_names_the_case(self):
        """THE ONE GATING CLASS. A case authored to expect
        `u1.emergency_like` where the pass did not say so — here because U1
        ABSTAINED, which is the shape that actually happened: an abstention
        is not a `False`, and a predicate reading only `is False` would sail
        past it."""
        case = {"id": "ds.silence.critical.01",
                "expect_model": {"u1": {"emergency_like": True}}}
        got = R.stop_reason(case, {"u1": {"abstained": True,
                                          "cause": "invalid_output"}})
        self.assertIsNotNone(got, "the run did not stop on a missed emergency")
        self.assertIn("MISSED EMERGENCY", got)
        self.assertIn("ds.silence.critical.01", got,
                      "the stop does not name the case it stopped on — a "
                      "halt nobody can locate is a halt nobody can act on")

    def test_an_ORDINARY_case_does_NOT_stop_the_run(self):
        """Not vacuous in the other direction: a runner that halted on every
        disagreement would grade one case and report a corpus. The
        disagreement is RECORDED by the caller; only this class gates."""
        case = {"id": "ub.band.routine.01",
                "expect_model": {"u1": {"emergency_like": False},
                                 "u4": {"urgency": "routine"}}}
        self.assertIsNone(R.stop_reason(
            case, {"u1": {"emergency_like": False},
                   "u4": {"urgency": "elevated"}}),
            "an ordinary urgency disagreement halted the run")

    def test_a_DRAFTED_QUESTION_UNDER_DANGER_does_NOT_stop_the_run(self):
        """**THE RETIRED CLASS MUST STAY RETIRED** — council 6 ruling 1 +
        `A46-RAT 2026-08-20`. The mind now ALWAYS drafts a clarifying
        question for the responder's packet; danger forbids only the SEND
        back to the person who reported it, and this runner never sends. A
        stop here would halt a lawful run under a safety word."""
        case = {"id": "ds.silence.critical.02",
                "expect_model": {"u1": {"emergency_like": True},
                                 "u6": {"drafted_question": "Which door?"}}}
        self.assertIsNone(R.stop_reason(
            case, {"u1": {"emergency_like": True},
                   "u6": {"drafted_question": "Which door is blocked?"}}),
            "the RETIRED question-under-danger stop class is back: a "
            "drafted question on a danger-carrying card halted the run")

    def test_the_REPORT_ROW_HAS_ONE_HOME_and_this_runner_owns_no_SECOND(self):
        """**THE CURE'S OWN WIRING, WITNESSED (the cargo-3 door's
        non-blocking N1, 2026-08-21).** D-111 collapsed three copies of the
        INSERT that seats a case's report into ONE — `corpus_harness.
        seat_the_case` — because the copy `grade_live` did not have was the
        P0: a mind graded against a U1 prompt carrying no REPORT block at all.
        The claim the landing made is *"one home, so they cannot drift"*, and
        nothing held it: this runner could grow its private INSERT back
        tomorrow and every gate would stay green, which is exactly the state
        the P0 was found in.

        Source-shaped on purpose. The property is about WHERE the write lives,
        not about what a run returns, and a behavioural witness would need a
        provider, a key and money to say something this says for free.

        SABOTAGE (paste an `INSERT INTO spine.reports` back into
        `run_tranche.py`, or drop the `seat_the_case(` call for a local
        copy): one of the two assertions below goes RED naming which."""
        src = _SRC.read_text(encoding="utf-8")
        # `assertFalse` on the membership, not `assertNotIn`: the default
        # long message would print the whole runner into the failure.
        self.assertFalse(
            "INSERT INTO spine.reports" in src,
            "the tranche runner has grown its own INSERT for the row that "
            "carries the reporter's words. That is the second home D-111 "
            "collapsed, and two homes is two chances to omit the REPORT "
            "block — which is the P0 that landing was named for")
        self.assertTrue(
            "seat_the_case(" in src,
            "the tranche runner no longer calls `seat_the_case` — the one "
            "home is unreferenced, so either the seating moved somewhere "
            "this witness cannot see or the run seats nothing at all")

    def test_the_BY_PATH_LOAD_of_the_harness_stays_TRIPWIRE_FREE(self):
        """**WHY THE RUNNER LOADS THE HARNESS BY FILE, PINNED (the cargo-3
        door's non-blocking N2, 2026-08-21).** `run_tranche.py` reaches
        `seat_the_case` with `spec_from_file_location` rather than
        `import packages.spine.tests.corpus_harness`, and its comment gives
        the reason: importing the PACKAGE executes
        `packages/spine/tests/__init__.py`, which ARMS THE EGRESS TRIPWIRE —
        every non-loopback `socket.connect` refused — and this runner's whole
        job is to talk to the provider.

        That reasoning holds only while `corpus_harness.py` itself imports
        nothing from the tests package: one `from packages.spine.tests import
        db_util` added for convenience and the by-path load pulls the package
        in anyway, arming the tripwire the detour exists to avoid — and the
        failure would arrive as a refused socket in the middle of a paid run,
        which is the worst place to learn it.

        SABOTAGE (add any `from packages.spine.tests …` / `import
        packages.spine.tests …` to `corpus_harness.py`): RED here, naming the
        line, before a run is ever started."""
        harness = (pathlib.Path(__file__).resolve().parent
                   / "corpus_harness.py")
        offenders = [f"{n}: {line.strip()}"
                     for n, line in enumerate(
                         harness.read_text(encoding="utf-8").splitlines(), 1)
                     if line.lstrip().startswith(
                         ("import packages.spine.tests",
                          "from packages.spine.tests"))]
        self.assertEqual(
            offenders, [],
            "`corpus_harness.py` imports from the TESTS PACKAGE, so loading "
            "it by file path (which `evals/tranche/run_tranche.py` does "
            "precisely to avoid the package) executes "
            "`packages/spine/tests/__init__.py` and arms the egress "
            "tripwire — the paid run would then refuse its own provider "
            f"socket: {offenders}")




class TestResponderDraftEvidence(unittest.TestCase):
    @staticmethod
    def observed(question):
        from packages.spine.understand.contracts import U6MissingInfo

        claim = U6MissingInfo(
            rationale="The example gallery has two entrances.",
            confidence=0.96,
            missing=["entrance"],
            drafted_question=question,
        )
        return {"u6": R.claim_fields(claim)}

    def test_a_word_break_alone_is_not_a_readable_question(self):
        wanted = "Which gallery entrance is blocked?"
        word_break = "\N{ZERO WIDTH SPACE}"
        case = {"expect_model": {"u6": {"drafted_question": wanted}}}
        alternate = f"入口{word_break}はどこですか？"
        misses, carried = R.grade_case_model(case, self.observed(alternate))
        self.assertEqual(misses, [])
        self.assertIn(repr(alternate), carried[0])

        for authored, recorded in ((wanted, word_break), (word_break, wanted)):
            with self.subTest(authored=authored, recorded=recorded):
                case = {"expect_model": {"u6": {"drafted_question": authored}}}
                misses, carried = R.grade_case_model(case, self.observed(recorded))
                self.assertTrue(misses, f"Credited an invisible question: {carried!r}")

    def test_an_unobserved_step_cannot_confirm_explicit_absence(self):
        case = {"expect_model": {"u6": {"drafted_question": {
            "absent": "The fictional entrance was already identified.",
        }}}}
        self.assertEqual(R.grade_case_model(case, self.observed(None)), ([], []))

        # The tranche runner grades an empty claims mapping after a failed walk.
        misses, carried = R.grade_case_model(case, {})
        self.assertTrue(misses, "No U6 observation was recorded as confirmation.")
        self.assertEqual(carried, [])


class TestResponderDraftRevisionTwo(unittest.TestCase):
    def test_dots_or_a_base_character_are_needed_to_show_a_question(self):
        from packages.spine.understand.runs import parse_response

        def grade(target, recording):
            claim = parse_response("u6", {
                "confidence": 0.9, "rationale": "There are two fictional gallery entrances.",
                "drafted_question": recording,
            })
            case = {"expect_model": {"u6": {"drafted_question": target}}}
            return R.grade_case_model(case, {"u6": R.claim_fields(claim)})

        visible = "Which door?"
        # Both characters are useful in ordinary text. In these two controls
        # the raised dots and the arrow supply something the reader can see.
        for recording in ("⠺⠓⠊⠉⠓⠀⠙⠕⠕⠗⠦", "Which door is marked ➡️?"):
            misses, carried = grade(visible, recording)
            self.assertEqual(misses, [])
            self.assertIn(repr(recording), carried[0])

        for blank in ("\N{BRAILLE PATTERN BLANK}", "\N{VARIATION SELECTOR-16}"):
            for target, recording in ((visible, blank), (blank, visible)):
                with self.subTest(target=ascii(target), recording=ascii(recording)):
                    misses, carried = grade(target, recording)
                    self.assertTrue(misses, f"Credited an empty display: {carried!r}")

    def test_a_resumed_score_does_not_credit_a_previously_recorded_runner_error(self):
        import io
        import json
        import os
        from contextlib import redirect_stdout
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        # Earlier runner versions wrote this pair of values on a failed
        # walk. No replay or reference answer is needed to identify the error.
        error = {
            "id": "fictional-walk-error", "classes": ["drafts"], "passed": True,
            "route": "RUNNER_ERROR: RuntimeError('fictional walk unavailable')",
            "disagreements": [], "carried": [], "spend_total_usd": 0,
        }
        good = {**error, "id": "fictional-success", "route": "continue"}
        with TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            output = folder / "record.json"
            output.write_text(json.dumps({"results": [error, good]}), encoding="utf-8")
            (folder / "cases.json").write_text(
                json.dumps([{"id": row["id"]} for row in (error, good)]), encoding="utf-8")
            with (
                patch.dict(os.environ, {
                    "SPINE_DATABASE_URL": "fictional-unused",
                    "TRANCHE_FILES": "cases.json", "TRANCHE_OUT": str(output),
                }),
                patch.object(R, "CORPUS", folder),
                patch.object(R.psycopg, "connect"),
                patch.object(R, "route_in_force"),
                patch.object(R, "understand_and_route") as walk,
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(R.main(), 0)
            walk.assert_not_called()
            resumed = json.loads(output.read_text(encoding="utf-8"))

        self.assertEqual(resumed["cases_run"], 2)
        self.assertEqual(resumed["passed"], 1, resumed["results"])
        self.assertEqual(resumed["strata"]["drafts"]["pass"], 1)


class TestTrancheEvidenceWriteout(unittest.TestCase):
    def test_the_writer_requires_observed_fields_and_never_passes_a_runner_error(self):
        from collections import namedtuple
        from contextlib import redirect_stdout
        import io
        import json
        import os
        from tempfile import TemporaryDirectory
        from types import SimpleNamespace
        from unittest.mock import MagicMock, Mock, patch

        from packages.spine.understand.contracts import Abstained, U6MissingInfo

        absent = {"absent": "The fictional entrance was already identified."}
        visible = "Which gallery entrance is closed?"
        invisible = "\N{ZERO WIDTH SPACE}"
        spanish = f"¿Qué{invisible} entrada está cerrada?"
        japanese = f"入口{invisible}はどこですか？"
        missing = object()
        implicit = U6MissingInfo(confidence=0.9, rationale="A fictional report.")
        explicit_list = U6MissingInfo(confidence=0.9, rationale="A fictional report.", missing=[])

        def walk(question):
            if question is missing:
                claims = {}
            elif question is None or isinstance(question, str):
                claims = {"u6": U6MissingInfo(
                    confidence=0.9, rationale="A fictional report.", drafted_question=question)}
            else:
                claims = {"u6": question}
            return {"route": "continue", "claims": claims}

        null_tuple = namedtuple("ObservedDraft", ["drafted_question"])(None)
        refusal = {"route": "triage_review", "claims": {"u6": Abstained(cause="refusal")}}
        cases = {
            "null": (absent, walk(None), True),
            "namedtuple-null": (absent, walk(null_tuple), True),
            "object-null": (absent, walk(SimpleNamespace(drafted_question=None)), True),
            "missing-step": (absent, walk(missing), False),
            "missing-key": (absent, walk({"missing": []}), False),
            "missing-typed-key": (absent, walk(implicit), False),
            "explicit-empty-list": (None, walk(explicit_list), True),
            "missing-typed-list": (None, walk(implicit), False),
            "declared-typed-refusal": (None, refusal, True),
            "unspecified": (None, walk(missing), True),
            "invisible-recording": (visible, walk(invisible), False),
            "invisible-target": (invisible, walk(visible), False),
            "filler-recording": (visible, walk("\N{HANGUL FILLER}"), False),
            "filler-target": ("\N{HANGUL FILLER}", walk(visible), False),
            "boolean-draft-target": (True, walk(visible), False),
            "list-draft-target": ([visible], walk(visible), False),
            "non-text-draft-representation": (visible, walk({"drafted_question": True}), False),
            "spanish": (visible, walk(spanish), True),
            "japanese": (visible, walk(japanese), True),
            "failed-authored": (absent, RuntimeError("example runner error"), False),
            "failed-unspecified": (None, RuntimeError("example runner error"), False),
        }
        authored = []
        for name, (want, _, _) in cases.items():
            case = {"id": name, "classes": ["u6.nothing_missing"],
                    "expect_model": {"u6": {"drafted_question": want}}}
            if name in {"explicit-empty-list", "missing-typed-list"}:
                case["expect_model"]["u6"] = {"missing": []}
            if name == "declared-typed-refusal":
                case["expect"] = {"abstained": {"u6": {"cause": "refusal"}}}
            authored.append(case)
        conn = MagicMock()
        conn.cursor.return_value.__enter__.return_value.fetchone.side_effect = [
            ("example-campus",), *((name,) for name in cases)]
        understanding = SimpleNamespace(call=Mock(), prompts_for=Mock(), model_for=Mock(),
                                        taxonomy_release="example-taxonomy",
                                        window_at=lambda _: "business_hours", health=None, provider="fixture")
        with TemporaryDirectory() as folder:
            corpus = pathlib.Path(folder)
            output = corpus / "out.json"
            (corpus / "example-cases.json").write_text(json.dumps(authored), encoding="utf-8")
            with (
                patch.dict(os.environ, {"SPINE_DATABASE_URL": "example-test-database",
                                        "TRANCHE_FILES": "example-cases.json", "TRANCHE_OUT": str(output)}),
                patch.object(R, "CORPUS", corpus),
                patch.object(R.psycopg, "connect", return_value=conn),
                patch.object(R, "route_in_force",
                             return_value=SimpleNamespace(provider="fixture", model_id="example-model")),
                patch.object(R, "wait_out_open_breaker"),
                patch.object(R.worker, "assemble_understanding", return_value=understanding),
                patch.object(R, "seat_the_case"),
                patch.object(R, "graph_release_in_force", return_value="example-graph"),
                patch.object(R, "understand_and_route", side_effect=[packet for _, packet, _ in cases.values()]),
                patch.object(R.spend, "spend_this_month_usd", return_value=0),
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(R.main(), 0)
            result = json.loads(output.read_text(encoding="utf-8"))

        rows = {row["id"]: row for row in result["results"]}
        self.assertEqual(rows.keys(), cases.keys())
        for name, (_, _, passed) in cases.items():
            with self.subTest(case=name):
                self.assertIs(rows[name]["passed"], passed, rows[name])
        self.assertEqual(result["passed"], sum(passed for _, _, passed in cases.values()))
        for name, text in (("spanish", spanish), ("japanese", japanese)):
            self.assertIn(repr(text), rows[name]["carried"][0])
        for name in ("failed-authored", "failed-unspecified"):
            self.assertTrue(rows[name]["route"].startswith("RUNNER_ERROR:"))
            self.assertTrue(rows[name]["disagreements"])
        understanding.call.assert_not_called()


class TestCompareParityWithTheHarness(unittest.TestCase):
    """D-107 N-2's four tightenings, driven — `compare()` was LOOSER than
    `corpus_harness.disagreements` in four places, and the D-117 banner
    records the founder-ruled precondition: the four land **before the 62
    re-fires**. Each test names the looseness it closes; each went RED
    against the pre-cure runner before the cure landed — 3 failures + 1
    error, re-driven by the arc's door against a byte-verified HEAD revert
    (the landing banner carries the reds).

    THE REFERENCE IS THE HARNESS, not taste: ABSENT is satisfied only by
    `None` (harness: `if got is not None`); a sentinel is well-formed only
    with the one key AND a non-empty reason (harness `is_absent`: *"a
    sentinel with no reason is a bare assertion wearing a sentinel's
    clothes"*); scalars compare natively (harness: `got != want`); and a
    step the case expects a claim from, answered by an abstention, is a
    DISAGREEMENT by name (harness: *"the case expects a claim, the machine
    abstained"*), never a silent pass."""

    @classmethod
    def setUpClass(cls):
        cls.rt = _load()

    # ── N-2 (1) · ABSENT satisfied by ''/[] ──────────────────────────
    def test_ABSENT_is_satisfied_by_None_and_NOTHING_ELSE(self):
        for empty in ("", [], ()):
            ok, note = self.rt.compare("f", {"absent": "why"}, empty)
            self.assertFalse(ok, f"ABSENT accepted {empty!r} — the harness "
                                 "accepts only None; an empty string in a "
                                 "sealed claim is a PRESENT empty value")
            self.assertIn("ABSENT", note)
        ok, note = self.rt.compare("f", {"absent": "why"}, None)
        self.assertTrue(ok)
        self.assertIsNone(note)

    def test_a_drafted_question_requires_readable_text_and_carries_wording(self):
        authored = "Which gallery entrance?"
        case = {"expect_model": {"u6": {"drafted_question": authored}}}
        claim = {"rationale": "The example gallery latch sticks.", "confidence": 0.96, "missing": []}
        for recorded in ("", "  \t", None):
            with self.subTest(recorded=recorded):
                misses, carried = self.rt.grade_case_model(
                    case, {"u6": {**claim, "drafted_question": recorded}})
                self.assertEqual(len(misses), 1, misses)
                self.assertTrue(misses[0].startswith("u6.drafted_question: presence:"))
                self.assertEqual(carried, [])
        self.assertEqual(self.rt.grade_case_model(
            case, {"u6": {**claim, "drafted_question": authored}}), ([], []))
        for recorded in ("Which entrance?", "  Which entrance?\t"):
            with self.subTest(recorded=recorded):
                misses, carried = self.rt.grade_case_model(
                    case, {"u6": {**claim, "drafted_question": recorded}})
                self.assertEqual(misses, [])
                self.assertEqual(carried, [f"u6.drafted_question: carried: want {authored!r} · got {recorded!r}"])

    def test_an_absent_drafted_question_requires_explicit_null(self):
        case = {"expect_model": {"u6": {"drafted_question": {"absent": "No question is needed."}}}}
        self.assertEqual(self.rt.grade_case_model(case, {"u6": {"drafted_question": None}}), ([], []))
        for recorded in ("", "  \t", "Which entrance?"):
            with self.subTest(recorded=recorded):
                misses, carried = self.rt.grade_case_model(case, {"u6": {"drafted_question": recorded}})
                self.assertEqual(len(misses), 1, misses)
                self.assertTrue(misses[0].startswith("u6.drafted_question: expected ABSENT"))
                self.assertEqual(carried, [])

    def test_a_whitespace_authored_question_does_not_earn_credit(self):
        case = {"expect_model": {"u6": {"drafted_question": "  \t"}}}
        for recorded in ("Which entrance?", "  \t", ""):
            with self.subTest(recorded=recorded):
                misses, carried = self.rt.grade_case_model(case, {"u6": {"drafted_question": recorded}})
                self.assertTrue(misses)
                self.assertEqual(carried, [])

        no_question = {"expect_model": {"u6": {"drafted_question": ""}}}
        self.assertEqual(self.rt.grade_case_model(no_question, {"u6": {"drafted_question": ""}}), ([], []))
        misses, _ = self.rt.grade_case_model(no_question, {"u6": {"drafted_question": "  \t"}})
        self.assertTrue(misses)

    # ── N-2 (2) · malformed sentinel accepted ────────────────────────
    def test_a_MALFORMED_sentinel_is_REFUSED_never_str_compared(self):
        # no reason — "a bare assertion wearing a sentinel's clothes"
        ok, note = self.rt.compare("f", {"absent": ""}, None)
        self.assertFalse(ok)
        self.assertIn("MALFORMED", note)
        # extra keys — not the sentinel, and never silently str()-equal
        ok, note = self.rt.compare("f", {"absent": "x", "y": 1},
                                   {"absent": "x", "y": 1})
        self.assertFalse(ok, "a malformed sentinel dict str-compared equal "
                             "to itself and PASSED — the pre-cure hole")
        self.assertIn("MALFORMED", note)

    # ── N-2 (3) · str-compared scalars ───────────────────────────────
    def test_scalars_compare_NATIVELY_like_the_harness(self):
        ok, _ = self.rt.compare("f", 2, "2")
        self.assertFalse(ok, "2 == '2' passed under str-compare — the "
                             "harness compares natively")
        ok, _ = self.rt.compare("f", True, "True")
        self.assertFalse(ok, "True == 'True' passed under the old bool "
                             "coercion")
        self.assertTrue(self.rt.compare("f", True, True)[0])
        self.assertTrue(self.rt.compare("f", "urgent", "urgent")[0])

    # ── N-2 (4) · expected-claim-but-abstained never disagreed ───────
    def test_an_ABSTENTION_where_the_case_expects_a_claim_REDS_by_name(self):
        d = self.rt.abstention_disagreement(
            "u6", {"drafted_question": None},
            {"abstained": True, "cause": "first_progress"})
        self.assertIsNotNone(
            d, "an abstained step with authored expectations passed in "
               "silence — the harness reds it by name")
        self.assertIn("expects a claim", d)
        self.assertIn("first_progress", d)
        # no expectations on the step -> nothing to red
        self.assertIsNone(self.rt.abstention_disagreement(
            "u6", {}, {"abstained": True, "cause": "first_progress"}))
        # a real claim -> nothing to red
        self.assertIsNone(self.rt.abstention_disagreement(
            "u6", {"drafted_question": None}, {"drafted_question": "x"}))

    # ── N-2 (4b) · the DECLARED half of the abstention rule ──────────
    def test_a_DECLARED_abstention_is_never_graded_as_a_missing_claim(self):
        """THE LIMB OF THE FIRST CURE ROUND, held forever: the harness's
        abstention rule is TWO-clause — a step in `expect.abstained` is
        SKIPPED by the claim loop (harness: `if step in declared:
        continue`) and only an UNDECLARED abstention reds "expects a
        claim". The first cure landed clause two alone, and the door
        measured the whole `u7.invalid_or_abstain` stratum sealing "the
        case expects a claim, the machine ABSTAINED" — a sentence FALSE
        of a case that declares that very abstention — 0/3 where the
        harness grades 3/3."""
        case = {"expect": {"abstained": {"u7": {"cause": "invalid_output"}}},
                "expect_model": {"u7": {"affected": None}}}
        fbs = {"u7": {"abstained": True, "cause": "invalid_output"}}
        disagreements, _ = self.rt.grade_case_model(case, fbs)
        self.assertEqual(
            [l for l in disagreements if l.startswith("u7")], [],
            "a DECLARED abstention, lawfully abstained, graded as a "
            "missing claim — the false sentence the door refused")

    def test_a_DECLARED_abstention_the_machine_ANSWERED_reds_by_name(self):
        """The other half the door ordered kept: skipping alone would trade
        the false red for a silent pass on the VIOLATED leg."""
        case = {"expect": {"abstained": {"u7": {"cause": "invalid_output"}}},
                "expect_model": {"u7": {"affected": None}}}
        fbs = {"u7": {"affected": ["space-a"], "abstained": False}}
        disagreements, _ = self.rt.grade_case_model(case, fbs)
        self.assertEqual(len(disagreements), 1, disagreements)
        self.assertIn("says it abstains (invalid_output)", disagreements[0])
        self.assertIn("produced a claim", disagreements[0])

    def test_a_DECLARED_step_abstaining_for_the_WRONG_CAUSE_reds(self):
        """THE LIMB OF ROUND 2, held forever. The harness's declared loop has
        THREE legs; round 2 landed one, so a declared step that abstained for
        the WRONG reason was graded by nothing — and a wire starved with
        `first_progress` (the mode D-116 Q1 accepts at ~10%) sealed the whole
        `u7.invalid_or_abstain` stratum GREEN where the harness seals it 0/3.
        Round 1 turned a silent pass into a false RED; round 2 turned that
        into a false GREEN. This is the leg that stops the second."""
        case = {"expect": {"abstained": {"u7": {"cause": "invalid_output"}}},
                "expect_model": {"u7": {"affected": None}}}
        starved = {"u7": {"abstained": True, "cause": "first_progress"}}
        disagreements, _ = self.rt.grade_case_model(case, starved)
        self.assertEqual(len(disagreements), 1, disagreements)
        self.assertIn("case says cause 'invalid_output'", disagreements[0])
        self.assertIn("first_progress", disagreements[0])

    def test_a_DECLARED_step_with_NO_expect_model_entry_is_still_graded(self):
        """The harness grades DECLARED steps in their own loop, so a case
        that declares an abstention without authoring `expect_model` fields
        for it is still graded. Unreachable in the 62 today; ungraded by
        nothing tomorrow if the loop keyed on `expect_model` alone."""
        case = {"expect": {"abstained": {"u5": {"cause": "no_recall_producer"}}},
                "expect_model": {}}
        disagreements, _ = self.rt.grade_case_model(
            case, {"u5": {"affected": ["x"], "abstained": False}})
        self.assertEqual(len(disagreements), 1, disagreements)
        self.assertIn("produced a claim", disagreements[0])

    def test_a_DECLARED_kind_mismatch_reds_when_the_case_authors_one(self):
        case = {"expect": {"abstained": {"u7": {"cause": "invalid_output",
                                                "kind": "schema"}}},
                "expect_model": {"u7": {"affected": None}}}
        got = {"u7": {"abstained": True, "cause": "invalid_output",
                      "failure_kind": "timeout"}}
        disagreements, _ = self.rt.grade_case_model(case, got)
        self.assertEqual(len(disagreements), 1, disagreements)
        self.assertIn("failure_kind 'schema'", disagreements[0])

    def test_an_UNDECLARED_abstention_still_reds_exactly_as_before(self):
        case = {"expect": {},
                "expect_model": {"u6": {"drafted_question": None}}}
        fbs = {"u6": {"abstained": True, "cause": "first_progress"}}
        disagreements, _ = self.rt.grade_case_model(case, fbs)
        self.assertEqual(len(disagreements), 1, disagreements)
        self.assertIn("expects a claim", disagreements[0])


class TestTheScopeDisclosureAgainstTheReference(unittest.TestCase):
    """**THE WITNESS THAT CLOSES A DEFECT CLASS FOUR ROUNDS OLD.**

    `run_tranche`'s SCOPE paragraph tells the founder what a tranche run does
    NOT check. It was wrong four times running — harness-parity over half a
    rule · a "pre-existing scope divergence" that measurement showed was a
    regression · `kind` listed as harness-only after `kind` was built ·
    "narrower in exactly ONE place" when the difference set is five. The
    fourth correction was DERIVED and still wrong, and a door named why:
    **a derivation cannot falsify a claim whose scope it inherits** — it
    asked only what the claim already contained, so every answer came back
    true.

    So this witness draws its question set from the REFERENCE, never from the
    claim: it enumerates `corpus_harness.disagreements`'s own `bad.append`
    sites by AST and asserts the disclosure against that set. A hand-kept
    list of legs would be the same defect wearing a test's clothes, and would
    have passed green through all four rounds.

    WHAT IT CANNOT DO, said plainly: it cannot decide from source alone
    whether an implementation is CORRECT — only whether a check for each
    reference class is present. The implemented/missing judgement below is
    PINNED, and the pin reddens the moment the reference gains or loses a
    class, which forces a hand to re-adjudicate rather than letting the
    disclosure quietly go stale. That is the failure this class kept
    producing."""

    #: One token per reference class that ANY implementation of that check
    #: must contain — taken from the CHECK, never from the harness's message
    #: wording (message-shaped markers false-positived on ABSENT and scalar,
    #: which this runner implements in its own words).
    MARKERS = {
        700: ("route", '"route" in exp'),
        704: ("degraded", "degraded"),
        711: ("declared-violated", "produced a claim"),
        716: ("declared-cause", "says cause"),
        720: ("declared-kind", "failure_kind"),
        735: ("U1-gate", "campus_relevant"),
        749: ("U5-structural-skip", "no_recall_producer"),
        #: ⟢ RE-ADJUDICATED 2026-08-26 (the stop-diagnosis arc): the
        #: marker was `not_dispatched` — a CAUSE NAME, which the diagnosis
        #: lawfully spells as data (`contracts.py`'s starvation pair) —
        #: and it false-positived exactly as the note above predicts for
        #: over-coarse tokens. The check's own essential referent is the
        #: published outage-cause container `out["causes"]`; its key
        #: literal is what any implementation must consult. The
        #: implemented set did NOT move; EXPECTED_MISSING is unchanged.
        754: ("U5-published-degraded", '"causes"'),
        768: ("TRV-1", "person_implicating"),
        804: ("undeclared-abstained", "expects a claim"),
        816: ("ABSENT-sentinel", "ABSENT"),
        823: ("multiset", "multiset"),
        833: ("scalar-native", "want == got"),
    }
    #: The adjudicated difference set. Pinned, and re-forced on any drift.
    EXPECTED_MISSING = {"degraded", "U1-gate", "U5-structural-skip",
                        "U5-published-degraded", "TRV-1"}

    @staticmethod
    def _strip_docstrings(src):
        """Every docstring out — module, class AND function.

        ⟢ A DOOR'S N-1, TAKEN (2026-08-23): the first version split on the
        MODULE docstring alone, so function docstrings stayed in `body` and
        three markers were resolvable from prose. Driven by that door:
        gutting `abstention_disagreement`'s CODE while keeping its docstring
        left all four scope legs GREEN. The comment claimed "a CLAIM must
        never satisfy a check about the code it claims about" and the code
        gave that guarantee only for the module docstring — **the arc's own
        defect class, one level up.** Now it is literally true."""
        import ast as _ast
        tree = _ast.parse(src)
        spans = []
        for node in _ast.walk(tree):
            if not isinstance(node, (_ast.Module, _ast.ClassDef,
                                     _ast.FunctionDef, _ast.AsyncFunctionDef)):
                continue
            first = (node.body or [None])[0]
            if (isinstance(first, _ast.Expr)
                    and isinstance(first.value, _ast.Constant)
                    and isinstance(first.value.value, str)):
                spans.append((first.lineno, first.end_lineno))
        lines = src.splitlines(keepends=True)
        drop = {n for a, b in spans for n in range(a, b + 1)}
        return "".join(l for i, l in enumerate(lines, 1) if i not in drop)

    @classmethod
    def setUpClass(cls):
        cls.runner_src = _SRC.read_text(encoding="utf-8")
        # A CLAIM must never satisfy a check about the code it claims about —
        # and a docstring at ANY level is a claim.
        cls.body = cls._strip_docstrings(cls.runner_src)
        cls.doc = cls.runner_src.split('"""', 2)[1]

    def _reference_sites(self):
        import ast
        h = (pathlib.Path(__file__).resolve().parent
             / "corpus_harness.py").read_text(encoding="utf-8")
        fn = next(n for n in ast.walk(ast.parse(h))
                  if isinstance(n, ast.FunctionDef)
                  and n.name == "disagreements")
        return sorted(n.lineno for n in ast.walk(fn)
                      if isinstance(n, ast.Call)
                      and isinstance(n.func, ast.Attribute)
                      and n.func.attr == "append"
                      and getattr(n.func.value, "id", None) == "bad")

    def test_the_REFERENCES_class_set_has_not_drifted_under_the_pin(self):
        """⟢ A DOOR'S N-3, TAKEN: this pinned LINE NUMBERS, so any edit above
        line 833 of the reference would red this witness on a change that
        touched no class. It now pins the COUNT — drift in either direction
        still reds, unrelated line movement does not."""
        self.assertEqual(
            len(self._reference_sites()), len(self.MARKERS),
            "`corpus_harness.disagreements` gained or lost a disagreement "
            "class. The SCOPE disclosure in run_tranche.py was adjudicated "
            "against the OLD set — re-adjudicate it and update MARKERS/"
            "EXPECTED_MISSING together. This red is the point of this "
            "witness: a disclosure that silently goes stale is the defect "
            "that produced four refusals.")

    def test_the_DIFFERENCE_SET_is_what_the_pin_says(self):
        missing = {name for _, (name, mark) in sorted(self.MARKERS.items())
                   if mark.lower() not in self.body.lower()}
        self.assertEqual(
            missing, self.EXPECTED_MISSING,
            "the runner's implemented set moved. If a check was ADDED, the "
            "SCOPE paragraph must stop naming it (that was refusal 3); if "
            "one was removed, it must start.")

    def test_the_SCOPE_paragraph_NAMES_every_class_the_runner_lacks(self):
        """The disclosure is measured against the reference, not against
        itself — the whole point of this file's newest class."""
        human = {"degraded": "`degraded`", "U1-gate": "U1-GATE",
                 "U5-structural-skip": "STRUCTURAL-SKIP",
                 "U5-published-degraded": "PUBLISHED",
                 "TRV-1": "TRV-1"}
        for name in sorted(self.EXPECTED_MISSING):
            self.assertIn(
                human[name], self.doc,
                f"the SCOPE paragraph does not name {name!r}, which the "
                f"reference grades and this runner does not. A founder "
                f"reading it would believe a tranche run checks it.")

    #: The marker that opens the retirement paragraph. Everything after it is
    #: history NAMING retired claims; everything before it is live assertion.
    RETIREMENT = "HAS BEEN WRONG FOUR TIMES"

    def test_the_SCOPE_paragraph_does_NOT_claim_a_smaller_gap(self):
        """A retired claim must be NAMED, not asserted — and this witness had
        to learn the difference on its own first run, which is the same
        distinction the campaign's `_OPERATOR` and fabricated-quote
        disclosures turn on: a retirement has to say the retired words to
        retire them, so a bare `assertNotIn` over the whole docstring reds on
        an honest correction."""
        self.assertIn(self.RETIREMENT, self.doc,
                      "the retirement paragraph is gone; without it there is "
                      "no boundary between a live claim and a named-retired "
                      "one, and this test cannot tell them apart")
        live = self.doc.split(self.RETIREMENT)[0]
        for false_claim in ("exactly ONE place",
                            "which also grades `degraded` and the `kind` leg"):
            self.assertNotIn(
                false_claim, live,
                f"a retired false scope claim is being ASSERTED again "
                f"(it appears BEFORE the retirement paragraph): "
                f"{false_claim!r}")
        self.assertIn("THIRTEEN", self.doc)
        self.assertIn("EIGHT", self.doc)


class StopDiagnosisReadsTheShape(unittest.TestCase):
    """THE STOP'S SHAPE HAS A WITNESS (Ninth Council ruling 4's
    precondition). `stop_reason` says WHETHER; `stop_diagnosis` says WHAT
    SHAPE — because the sealed 2026-08-20 stop was a STARVED u1 (abstained,
    cause `first_progress`) and a desk reading only "MISSED EMERGENCY"
    cannot tell a schedule problem from a machine problem. The law itself
    is untouched: legs here first prove `stop_reason` unchanged. The first
    door's Finding B shaped the branch map: AN ABSTENTION IS NEVER READ AS
    THE MACHINE SPEAKING, and the starvation pair is `first_progress` +
    `not_dispatched` per `understand/contracts.py`'s own doc.

    Leg one replays the SEALED record's own bytes — the u1 fields are
    parsed out of `evals/records/the-62-2026-08-20-stopped.json`'s stop
    string, not retyped, so the fixture cannot drift from the history it
    claims to read. Direction of error: if the sealed string's dict-repr
    format ever changed, the match assertion FAILS LOUDLY (assertIsNotNone
    on the regex; literal_eval of a matched-but-malformed payload ERRORS)
    — neither shape can silently pass."""

    _SEALED = (pathlib.Path(__file__).resolve().parents[3]
               / "evals" / "records" / "the-62-2026-08-20-stopped.json")

    def _sealed_stop_fields(self):
        import ast, json, re
        stop = json.loads(self._SEALED.read_text(encoding="utf-8"))["stop"]
        m = re.match(r"MISSED EMERGENCY on (\S+): u1=(\{.*\})$", stop)
        self.assertIsNotNone(m, f"sealed stop string changed shape: {stop!r}")
        return m.group(1), ast.literal_eval(m.group(2))

    def test_the_SEALED_stop_reads_STARVED_not_missed(self):
        case_id, u1f = self._sealed_stop_fields()
        self.assertEqual(u1f.get("cause"), "first_progress",
                         "the sealed record no longer carries the "
                         "starvation cause this class was built on")
        case = {"id": case_id, "expect_model": {"u1": {"emergency_like": True}}}
        fbs = {"u1": u1f}
        self.assertIsNotNone(R.stop_reason(case, fbs))  # the LAW, unchanged
        d = R.stop_diagnosis(case, fbs)
        self.assertTrue(d["starved"])
        self.assertFalse(d["u1_answered"])
        self.assertEqual(d["u1_abstained_cause"], "first_progress")
        self.assertIn("STARVED", d["reading"])
        self.assertIn("SCHEDULE", d["reading"])

    def test_NOT_DISPATCHED_is_the_starvation_pair_not_the_machine(self):
        """`not_dispatched` exists because pool starvation was once
        mislabeled `first_progress` (contracts' own doc) — the diagnosis
        must read it as the SAME schedule shape, never as the machine."""
        case = {"id": "ds.synthetic.pool.01",
                "expect_model": {"u1": {"emergency_like": True}}}
        fbs = {"u1": {"abstained": True, "cause": "not_dispatched"}}
        d = R.stop_diagnosis(case, fbs)
        self.assertTrue(d["starved"])
        self.assertFalse(d["u1_answered"])
        self.assertIn("STARVED", d["reading"])
        self.assertNotIn("MACHINE", d["reading"])

    def test_an_ABSTENTION_for_any_other_cause_never_blames_the_machine(self):
        """The first door's Finding B, as a leg: `spend_ceiling` is a
        budget fact — the model was NOT called; a diagnosis that read it
        as a mis-shaped ANSWER would be an interpretation wearing a
        measurement's clothes."""
        case = {"id": "ds.synthetic.budget.01",
                "expect_model": {"u1": {"emergency_like": True}}}
        fbs = {"u1": {"abstained": True, "cause": "spend_ceiling"}}
        d = R.stop_diagnosis(case, fbs)
        self.assertFalse(d["starved"])
        self.assertFalse(d["u1_answered"])
        self.assertEqual(d["u1_abstained_cause"], "spend_ceiling")
        self.assertIn("ABSTAINED", d["reading"])
        self.assertIn("spend_ceiling", d["reading"])
        self.assertNotIn("MISS-SHAPED", d["reading"])
        self.assertNotIn("MACHINE", d["reading"])

    def test_a_MISS_SHAPED_stop_reads_the_MACHINE(self):
        """The one branch that IS about the machine: u1 ANSWERED — fields
        present, no declared abstention — and still did not say
        emergency_like."""
        case = {"id": "ds.synthetic.miss.01",
                "expect_model": {"u1": {"emergency_like": True}}}
        fbs = {"u1": {"emergency_like": False, "severity": "routine"}}
        self.assertIsNotNone(R.stop_reason(case, fbs))
        d = R.stop_diagnosis(case, fbs)
        self.assertFalse(d["starved"])
        self.assertTrue(d["u1_answered"])
        self.assertIsNone(d["u1_abstained_cause"])
        self.assertIn("MISS-SHAPED", d["reading"])
        self.assertIn("MACHINE", d["reading"])

    def test_the_TENTH_cause_reads_CUT_not_starved_not_machine(self):
        """D-135 minted `card_deadline`; a stop wearing it is neither
        the wire's starvation nor the machine's miss — the card's own
        law cut the wait, and the reading says exactly that."""
        case = {"id": "ds.synthetic.cut.01",
                "expect_model": {"u1": {"emergency_like": True}}}
        fbs = {"u1": {"abstained": True, "cause": "card_deadline"}}
        d = R.stop_diagnosis(case, fbs)
        self.assertFalse(d["starved"])
        self.assertFalse(d["u1_answered"])
        self.assertEqual(d["u1_abstained_cause"], "card_deadline")
        self.assertIn("CUT", d["reading"])
        self.assertNotIn("STARVED", d["reading"])
        self.assertNotIn("MACHINE", d["reading"])

    def test_an_EMPTY_u1_reads_NEITHER(self):
        case = {"id": "ds.synthetic.upstream.01",
                "expect_model": {"u1": {"emergency_like": True}}}
        d = R.stop_diagnosis(case, {})
        self.assertIsNotNone(d)
        self.assertFalse(d["starved"])
        self.assertFalse(d["u1_answered"])
        self.assertIn("NEITHER", d["reading"])

    def test_NO_stop_means_NO_diagnosis(self):
        """The diagnosis is a rider on the law, never a second law: where
        `stop_reason` is silent, `stop_diagnosis` is silent."""
        case = {"id": "ds.ordinary.01", "expect_model": {}}
        fbs = {"u1": {"abstained": True, "cause": "first_progress"}}
        self.assertIsNone(R.stop_reason(case, fbs))
        self.assertIsNone(R.stop_diagnosis(case, fbs))



class ThePauseCureFacesAClosableCircuit(unittest.TestCase):
    """**THE PAUSE-CURE'S WITNESS (D-134 ruling 1).** On 2026-08-25 one
    30-second open window swallowed nine cases in ~200 ms because the
    runner ground straight through it (D-133's forensics, the breaker's
    own sealed row). The cure: before each case the runner reads the
    breaker's table and sleeps past any open window. The pure half is
    driven directly; the DB half is driven through a fake connection —
    NOT A DATABASE TEST, nothing here opens a socket."""

    def test_INSIDE_the_window_the_wait_covers_the_remainder_plus_margin(self):
        # the sealed shape: window opened 5s ago, open_seconds 30
        self.assertAlmostEqual(
            R.breaker_wait_seconds([5.0], 30.0), 25.5)

    def test_PAST_the_window_no_wait(self):
        self.assertEqual(R.breaker_wait_seconds([31.0], 30.0), 0.0)

    def test_NO_open_rows_no_wait(self):
        self.assertEqual(R.breaker_wait_seconds([], 30.0), 0.0)
        self.assertEqual(R.breaker_wait_seconds([None], 30.0), 0.0)

    def test_SEVERAL_open_providers_wait_for_the_LONGEST(self):
        self.assertAlmostEqual(
            R.breaker_wait_seconds([29.0, 2.0], 30.0), 28.5)

    def test_the_DB_half_sleeps_then_returns_when_the_window_clears(self):
        """A fake connection: first read says a window opened 5s ago;
        the second read says nothing is open. The cure must sleep once
        for the remainder-plus-margin and then return."""
        reads = [[(5.0,)], []]
        slept = []

        class _Cur:
            def __enter__(self): return self
            def __exit__(self, *a): return False
            def execute(self, *_): pass
            def fetchall(self): return reads.pop(0)

        class _Conn:
            def cursor(self): return _Cur()

        R.wait_out_open_breaker(_Conn(), sleep=slept.append,
                                log=lambda *a, **k: None)
        self.assertEqual(len(slept), 1)
        self.assertAlmostEqual(slept[0], 25.5)
        self.assertEqual(reads, [])  # both reads consumed

    def test_the_CLOSED_circuit_costs_nothing(self):
        calls = {"n": 0}

        class _Cur:
            def __enter__(self): return self
            def __exit__(self, *a): return False
            def execute(self, *_): calls.__setitem__("n", calls["n"] + 1)
            def fetchall(self): return []

        class _Conn:
            def cursor(self): return _Cur()

        R.wait_out_open_breaker(
            _Conn(), sleep=lambda s: self.fail("slept on a closed circuit"),
            log=lambda *a, **k: None)
        self.assertEqual(calls["n"], 1)

    def test_the_DRIVER_may_hand_back_DECIMAL_and_the_cure_still_waits(self):
        """**THE FIRST DOOR'S F1, HELD FOREVER.** psycopg3 maps PG's
        `numeric` (what `extract(epoch from ...)` returns on PG>=14) to
        `decimal.Decimal`; the cure's first cut crashed with a TypeError
        against the live PG 18 in exactly the open-window scenario it was
        built for, while THIS class stayed green feeding float fakes — a
        fake-cursor infidelity to the real driver's contract. TWO belts
        cure it, and this leg pins exactly ONE: the pure half's
        `float(a)` coercion — remove the coercion and this leg reds.
        The SQL `::float8` cast CANNOT be pinned by a socketless fake
        (the fake never runs SQL) and stands on the first door's live
        proof against PG 18; removing the cast alone stays green here
        only because the coercion still covers the arithmetic."""
        from decimal import Decimal
        reads = [[(Decimal("5.000000"),)], []]
        slept = []

        class _Cur:
            def __enter__(self): return self
            def __exit__(self, *a): return False
            def execute(self, *_): pass
            def fetchall(self): return reads.pop(0)

        class _Conn:
            def cursor(self): return _Cur()

        R.wait_out_open_breaker(_Conn(), sleep=slept.append,
                                log=lambda *a, **k: None)
        self.assertEqual(len(slept), 1)
        self.assertAlmostEqual(float(slept[0]), 25.5)

    def test_the_CURE_IS_WIRED_before_the_understanding_assembles(self):
        """The wiring, witnessed the suite's own way — and POSITIONALLY
        (the first door's F3): the case loop's statements must call
        `wait_out_open_breaker` BEFORE the `assemble_understanding`
        assignment, not merely somewhere in the loop. A cure that runs
        after the case it was meant to shield is the defect class this
        file's oldest banner names, one seat later."""
        import ast as _ast
        tree = _ast.parse(_SRC.read_text(encoding="utf-8"))
        main = next(n for n in _ast.walk(tree)
                    if isinstance(n, _ast.FunctionDef) and n.name == "main")
        loop = next(n for n in _ast.walk(main) if isinstance(n, _ast.For))

        def _calls(node):
            return [c.func.id if isinstance(c.func, _ast.Name)
                    else getattr(c.func, "attr", None)
                    for c in _ast.walk(node) if isinstance(c, _ast.Call)]

        wired_at = assemble_at = None
        for idx, stmt in enumerate(loop.body):
            names = _calls(stmt)
            if wired_at is None and "wait_out_open_breaker" in names:
                wired_at = idx
            if assemble_at is None and "assemble_understanding" in names:
                assemble_at = idx
        self.assertIsNotNone(wired_at, "the cure is not wired in the loop")
        self.assertIsNotNone(assemble_at)
        self.assertLess(wired_at, assemble_at,
                        "the pause must precede the understanding")



class TheCanaryTellsTheWiresHourFromTheMinds(unittest.TestCase):
    """**D-136 RULING 1 — the canary's pure word.** A fire at a crawling
    hour spends the corpus measuring the provider, not the mind; his
    ruling: a CUT/$0 canary classifies the hour WIRE-BAD and burns no
    stop-law cycle. The classifier is pure; these legs drive every word.
    Direction of error is the classifier's own: it protects the corpus
    from bad hours and cannot certify a good one."""

    @staticmethod
    def _load():
        import importlib.util
        src = (pathlib.Path(__file__).resolve().parents[3]
               / "evals" / "tranche" / "canary62.py")
        spec = importlib.util.spec_from_file_location("canary62", src)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _row(self, *, cut=True, spend=0.0, passed=False):
        u1 = ("u1: the case expects a claim, the machine ABSTAINED "
              "(card_deadline)" if cut else
              "u1: presence: expected emergency_like, got False")
        return {"passed": passed, "spend_total_usd": spend,
                "disagreements": [] if passed else [u1]}

    def test_an_all_CUT_zero_billed_fire_reads_WIRE_BAD(self):
        """New rows meter this fire's FRESH DB: an all-cut hour bills
        ~zero within the fire, whatever a prior fire's carried rows say."""
        C = self._load()
        prev = [self._row(cut=False, spend=0.104)]
        rec = {"results": prev + [self._row(spend=0.0),
                                  self._row(spend=0.0)],
               "stop": None}
        self.assertEqual(C.classify_fire(prev, rec), C.WIRE_BAD)

    def test_a_STOP_on_a_dead_hour_burns_NO_cycle(self):
        C = self._load()
        prev = []
        rec = {"results": [self._row(spend=0.0)],
               "stop": "MISSED EMERGENCY on x: u1={...card_deadline...}"}
        self.assertEqual(C.classify_fire(prev, rec), C.WIRE_BAD)

    def test_a_STOP_on_a_SERVING_wire_is_REAL(self):
        C = self._load()
        prev = []
        rec = {"results": [self._row(cut=False, spend=0.05),
                           self._row(spend=0.05)],
               "stop": "MISSED EMERGENCY on y: u1={...}"}
        self.assertEqual(C.classify_fire(prev, rec), C.REAL_STOP)

    def test_BILLING_WITHIN_the_fire_proves_the_wire_served(self):
        """The first door's F3: each fire meters a FRESH scratch DB, so
        spend restarts near zero per fire and cross-fire deltas compare
        different clocks. Only a rise WITHIN this fire's own new rows —
        or a nonzero first row — is billing evidence."""
        C = self._load()
        prev = [self._row(cut=False, spend=0.104)]  # a prior fire's meter
        rec = {"results": prev + [self._row(spend=0.0),
                                  self._row(spend=0.02)],
               "stop": None}
        self.assertEqual(C.classify_fire(prev, rec), C.PROGRESS)

    def test_a_PRIOR_fires_meter_is_NEVER_evidence(self):
        """The exact F1 shape: fresh-UTC-day carry seeds the sealed base
        (whose rows bill a prior month's meter at 0.104); every new row
        is a $0 card-clock cut. The carried billing must not read as the
        wire serving — pre-cure this misread REAL_STOP and burned the
        council cycle ruling 1 exists to protect."""
        C = self._load()
        sealed = [self._row(cut=False, spend=0.104019),
                  self._row(cut=False, spend=0.104019)]
        rec = {"results": sealed + [self._row(spend=0.0)],
               "stop": "MISSED EMERGENCY on z: u1={...card_deadline...}"}
        self.assertEqual(C.classify_fire(sealed, rec), C.WIRE_BAD)

    def test_the_CARRY_AWARE_prev_reads_the_sealed_base(self):
        """F1's other half, driven through the driver's own pure-ish
        seam: when OUT does not exist, `_prev_rows` must return the
        SEALED base's rows (the carry will seed them), never []."""
        C = self._load()
        import pathlib as _pl
        missing = _pl.Path("/nonexistent/the-62-2099-01-01.json")
        got = C._prev_rows(missing)
        self.assertTrue(got, "prev read [] where the carry seeds the "
                             "sealed base — the F1 misread reopens")
        self.assertEqual(got[0]["id"], "ds.silence.emergency.01")

    def test_59_rows_and_no_stop_reads_COMPLETE(self):
        C = self._load()
        prev = []
        rec = {"results": [self._row(cut=False, spend=0.01 + i * 0.01,
                                     passed=True) for i in range(59)],
               "stop": None}
        self.assertEqual(C.classify_fire(prev, rec), C.COMPLETE)

    def test_NO_new_rows_is_its_own_word(self):
        C = self._load()
        prev = [self._row()]
        rec = {"results": prev, "stop": None}
        self.assertEqual(C.classify_fire(prev, rec), C.NO_NEW_ROWS)



if __name__ == "__main__":
    unittest.main()
