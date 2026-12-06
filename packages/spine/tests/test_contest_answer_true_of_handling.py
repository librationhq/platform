"""A CONTEST OF HER REPORT IS ANSWERED IN WORDS TRUE OF ITS HANDLING (issue
#635, first slice; the answer codes are those recommended to the founder on
#627, and the four sentences she reads are the hand's DRAFTS under the mark).

A member who says, through her receipt, that the way her report was handled
was wrong is answered by the seat that holds her contest. Until this change
the seat could answer only in the four words of another question ("should I
have been told?"), and her page then told her something about a notice she
never asked about. Every witness here drives the public entries: her report
and her contest (`POST /api/reports`, the contest with her receipt alone),
the console's routes in a signed-in fictional seat's session, and her page
(`GET /r/{receipt}`, holding only her receipt), read byte for byte.

THE WAYS IT CAN FAIL, each named with the test that fails first:
1. the seat has no answer about her report's handling, and the one that
   closes her contest makes her page speak of a notice (test_a_contest…);
2. a handling answer is sealed on a question with no object, which has no
   handling to answer (test_a_handling_answer…);
3. "was right" is sealed beside a verdict a seat has found wrong (her card
   reopened for correction, or returned to triage as a verdict error), and
   "was wrong" while her report still stands closed, nobody tasked
   (test_was_right…, and test_a_contest…'s first refusal);
4. two contests of one report show each other's answers (test_two…);
5. a seat that may not answer learns something from the new words, or a
   word check runs before the seat checks (test_a_seat…);
6. a second answer replaces the first on her page (test_a_second…);
7. the three homes of the answer list (the CHECK, the organ, the route)
   disagree, or the widening loses an answer already sealed (test_one…).

COVERED ALREADY, CITED RATHER THAN RE-WITNESSED (none depends on the answer
word, and the seat checks run before any word check): a retry after a lost
reply (`test_appeal_holder_answers` G1); two answers at once (G3); a write cut
off mid-answer (G4); nobody holding the contest (E4); a restart or a new
client (`test_receipt_every_contest`, the restart test); another report's
receipt (the same module); a campus that is not fictional
(`test_member_door`); an answered appeal never escalating (`test_appeal_clock`).

NAMED, NOT CURED HERE: #809 and #813 (a seat that acted on her report, or
answered her first contest, can answer her second), the answer-then-reopen
order (test_two… drives it, and it is not refused), and `record_expired` on
a live report.

Every identity, campus, seat and endpoint here is fictional (the fictional
campus registry's seats; `example.edu`). State is held by rows; no wall clock
and no sleep.
"""
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import shutil
import typing
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.api import receipt_door  # noqa: E402
import packages.spine.tests.test_appeal_holder_answers as holder  # noqa: E402
from packages.spine.tests import walk_case  # noqa: E402
from packages.spine.tests.test_journey_1_member_reports import (  # noqa: E402
    _page_html, _page_texts)

T1 = holder.T1
DEAN, OPS, OKAFOR = holder.DEAN, holder.OPS, holder.OKAFOR
REPO = pathlib.Path(__file__).resolve().parents[3]

# ── her page, written out (never read from the organ or the renderer, but
# for the hand's not-campus DRAFT below) ───────────────────────────────────
SAFETY = "If this is an emergency, call 911 or campus safety now."
TITLE = "Report status"
MARK = "DRAFT — not seated"
SHELL = "DRAFT, not locked"
HELD = "You said this was wrong. A named human holds that."
#: the two DRAFT pairs this change adds (the hand's, under the mark)
RIGHT = ("Answered: the way your report was handled was right. The person "
         "who checked what you said found that your report had been handled "
         "correctly.")
WRONG = ("Answered: the way your report was handled was wrong. The person "
         "who checked what you said found that your report had been handled "
         "wrongly.")
#: main's should-have-been pair, unchanged
SHOULD_HAVE_BEEN = ("Answered: you should have been covered, and a "
                    "correction follows. The person who checked found that "
                    "you should have been told, and that we did not tell "
                    "you.")
NOT_CAMPUS = "Your report is not something the campus can act on."
#: the hand's DRAFT after it, read from the product so that this module does
#: not break when that DRAFT changes (issue 1048 changed it); its own words are
#: witnessed byte for byte by `test_not_campus_page_points_to_the_appeal`
NOT_CAMPUS_DRAFT = receipt_door.DRAFTS["not_campus"]
REOPENED = "Your report was opened again. We do not know yet what happens next."
NO_NEED = "You do not need to report it again."
D12 = ("Anyone with this link can see this page and contest in your name, so "
       "keep it to yourself.")
D12_APPEAL = "Anyone with this link can see this page, so keep it to yourself."
REENTERED = (
    "Your report was looked at again. The campus had decided it was not "
    "something the campus can act on, and that decision was wrong. It is "
    "back with the campus, and a person will look at it next. We do not "
    "know yet who will handle it. You do not need to report it again.")

# ── the seat's refusals, written out ──────────────────────────────────────
KIND = ("a question with no object is answered in one of covered, "
        "should_have_been, correctly_not_covered or record_expired; "
        "handling_stands and handling_was_wrong answer a contest of a "
        "report")
STILL_CLOSED = ("her report is still closed; reopen it for correction (the "
                "card's …/reopen) before answering that its handling was "
                "wrong")
CORRECTED = ("her report was reopened for correction, or its verdict was "
             "found to be the error, so its handling is not answered as "
             "right")
ANSWERED_ALREADY = ("this appeal is answered already, and an answer is "
                    "sealed (0112)")
HANDLING_REASON = "Fictional: the desk's record of her report was read."
REOPEN_REASON = "Fictional: the lights were the hall's own after all."


def _contest_page(said, *rest):
    """Her report's page with one contest leading: the texts `_page_texts`
    reads, in order."""
    return [SAFETY, TITLE, f"{said} {MARK}", *rest, SHELL]


def _turned_away(said):
    """Her not-campus page, her one contest leading. Issue 1048: the DRAFT
    that points her to the form is left out while her contest is open and
    unanswered, since a contest filed then folds into it and keeps none of
    her words (`appeal.folds_her_next_contest`). Every page here is read
    inside the 24 hours that fold lasts, so her contest is open exactly while
    it carries no answer."""
    pointer = [] if said == HELD else [f"{NOT_CAMPUS_DRAFT} {MARK}"]
    return _contest_page(said, NOT_CAMPUS, *pointer, f"{D12} {MARK}")


def _reopened(said):
    return _contest_page(said, f"{REOPENED} {MARK}", f"{NO_NEED} {MARK}",
                         f"{D12} {MARK}")


def _returned(said):
    return _contest_page(said, REENTERED, f"{D12} {MARK}")


class ContestAnswerTrueOfHandling(holder._Campus):
    """Issue #635's first slice, on `_Campus`'s fictional campus."""

    def setUp(self):
        super().setUp()
        self._on_call(DEAN)

    # ── fixtures ─────────────────────────────────────────────────────────
    def _shows(self, receipt, texts, when):
        """Her page is exactly `texts`, word for word and byte for byte."""
        page = self._her_page(receipt)
        self.assertEqual(_page_texts(page), texts, f"her page {when}")
        self.assertEqual(page, _page_html(texts),
                         f"her page {when} carries bytes beyond its words")
        return page

    def _contested(self, tag, words="This was wrong; the lights are ours."):
        """Her report, turned away by DEAN, then her contest; returns
        (report, appeal id, the seat that holds it, read from the row)."""
        mine = self._report(tag)
        self._not_campus(DEAN, mine["card_id"])
        aid = self._contest(mine, words)["appeal_id"]
        held_by = self._row(aid)[1]
        self.assertIsNotNone(held_by, "fixture: nobody holds her contest")
        self.assertNotEqual(held_by, DEAN, "fixture: the seat she contests "
                            "holds her contest")
        return mine, aid, held_by

    def _handling(self, seat, aid, outcome, **extra):
        return self._answer(seat, aid, outcome, reason=HANDLING_REASON,
                            **extra)

    def _reopen(self, seat, card_id):
        r = self._as(seat, "POST", f"/api/console/cards/{card_id}/reopen",
                     {"reason": REOPEN_REASON})
        self.assertEqual(r.status_code, 200, r.text)

    def _refused_with(self, r, sentence):
        self.assertEqual((r.status_code, r.json().get("detail")),
                         (409, sentence), r.text)

    def _sealed(self, aid, seat, outcome, response):
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json(), {"appeal_id": aid,
                                           "outcome": outcome,
                                           "answered_by": seat})
        state, _, answer_class, answered_by = self._row(aid)
        self.assertEqual((state, answer_class, answered_by),
                         ("answered", outcome, seat))
        sealed = [p for (p,) in self._staged(aid, "appeal.answered")]
        self.assertEqual([(p["outcome"], p["reason"]) for p in sealed],
                         [(outcome, HANDLING_REASON)],
                         "not exactly one sealed answer, of this outcome")

    def _says_nothing_of_a_notice(self, page):
        about = [s for s in walk_case.DRAFT_ABOUT_A_NOTICE if s in page]
        self.assertEqual(about, [], "her page answers her about a notice")
        self.assertNotIn("notice", page.lower())
        self.assertNotIn(HANDLING_REASON, page,
                         "her page shows the reason a seat typed")

    def _beat(self):
        """One beat of the real worker, signed by the class's one local
        authority: every beat on this database is stamped by it, so the
        terminal organ verifies the whole chain against one pinned CA."""
        from packages.spine import worker
        from packages.spine.tests.local_tsa import _generate_local_tsa
        cls = type(self)
        if "_tsa" not in cls.__dict__:
            cls._tsa = tempfile.mkdtemp(prefix="libration-contest-handling-")
            cls.addClassCleanup(shutil.rmtree, cls._tsa, True)
            _generate_local_tsa(cls._tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": cls._tsa})
        ca_path = os.path.join(cls._tsa, "ca.crt")
        # the pinned authority the terminal organ verifies against, so the
        # beat returns a reopened not-campus card to triage (ruling 117)
        out = worker.beat(self.conn, tenant_id=T1, adapter=holder.FakeWire(),
                          window_at=lambda now: "after_hours", sign=sign,
                          trusted_ca_pem=pathlib.Path(ca_path).read_bytes())
        self.assertEqual(out["errors"], {}, out)
        return ca_path

    def _exported_answer(self, card_id, aid, ca_path):
        """The card's export, verified GREEN by the published verifier in
        its own process; returns its sealed `appeal.answered` for `aid`."""
        [(head_seq, head_hash)] = self._q(
            "SELECT head_seq, head_hash FROM spine.chain_state "
            "WHERE tenant_id = %s", T1)
        served = self._as(DEAN, "GET", f"/api/console/cards/{card_id}/export")
        self.assertEqual(served.status_code, 200, served.text)
        work = tempfile.mkdtemp(prefix="libration-contest-handling-")
        self.addCleanup(shutil.rmtree, work, True)
        path = os.path.join(work, "proof.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write(served.text)
        r = subprocess.run(
            [sys.executable, holder.VERIFIER, path, "--ca", ca_path,
             "--head", f"{head_seq}:{bytes(head_hash).hex()}"],
            capture_output=True, text=True, timeout=600)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("GREEN", r.stdout)
        return [(e["actor_ref"], e["payload"]["outcome"])
                for e in served.json()["events"]
                if e["literal"] == "appeal.answered"
                and e["payload"].get("appeal_id") == aid]

    # ── 1. the missing answer: the first red ─────────────────────────────
    def test_a_contest_of_her_report_is_answered_in_words_of_its_handling(
            self):
        """On main the route refuses both words (422): the seat has no
        answer about her report's handling, and the one that closes her
        contest (`covered`, and two more) tells her about a notice."""
        stands, stands_aid, stands_by = self._contested("h1-stands")
        wrong, wrong_aid, wrong_by = self._contested("h1-wrong")
        with self.subTest(outcome="handling_stands"):
            self._shows(stands["receipt"], _turned_away(HELD), "before")
            r = self._handling(stands_by, stands_aid, "handling_stands")
            self._sealed(stands_aid, stands_by, "handling_stands", r)
            page = self._shows(stands["receipt"],
                               _turned_away(f"{HELD} {RIGHT}"),
                               "once her contest is answered")
            self._says_nothing_of_a_notice(page)
        with self.subTest(outcome="handling_was_wrong"):
            page = self._shows(wrong["receipt"], _turned_away(HELD),
                               "before")
            before = self._written()
            r = self._handling(wrong_by, wrong_aid, "handling_was_wrong")
            self._refused_with(r, STILL_CLOSED)
            self.assertEqual(self._written(), before, "a refusal wrote")
            self.assertEqual(self._her_page(wrong["receipt"]), page,
                             "her page moved on a refusal")
            self._reopen(wrong_by, wrong["card_id"])
            r = self._handling(wrong_by, wrong_aid, "handling_was_wrong")
            self._sealed(wrong_aid, wrong_by, "handling_was_wrong", r)
            page = self._shows(wrong["receipt"], _reopened(f"{HELD} {WRONG}"),
                               "once her contest is answered")
            self._says_nothing_of_a_notice(page)
        with self.subTest(read="after a beat, by a stranger"):
            ca_path = self._beat()
            self.assertEqual(
                self._exported_answer(stands["card_id"], stands_aid, ca_path),
                [(stands_by, "handling_stands")])
            self.assertEqual(
                self._exported_answer(wrong["card_id"], wrong_aid, ca_path),
                [(wrong_by, "handling_was_wrong")])
            self._shows(stands["receipt"], _turned_away(f"{HELD} {RIGHT}"),
                        "after the beat")
            self._shows(wrong["receipt"], _returned(f"{HELD} {WRONG}"),
                        "once her report is back in triage")

    # ── 2. the wrong kind of question ────────────────────────────────────
    def test_a_handling_answer_to_a_question_with_no_object_is_refused(self):
        """A question with no object names nothing whose handling could be
        answered: each handling word, with or without `checked_cards`, is
        refused in its own sentence, writes nothing and leaves its page; the
        coverage answers still answer it, in main's words."""
        asked = self._ask("h2-question")
        aid = asked["appeal_id"]
        seat = self._row(aid)[1]
        self.assertIsNotNone(seat, "fixture: nobody holds the question")
        page = self._shows(asked["receipt"], [
            SAFETY, TITLE, f"{HELD} {MARK}", f"{D12_APPEAL} {MARK}", SHELL],
            "before")
        for outcome in ("handling_stands", "handling_was_wrong"):
            for extra in ({}, {"checked_cards": []}):
                with self.subTest(outcome=outcome, body=extra):
                    before = self._written()
                    self._refused_with(
                        self._handling(seat, aid, outcome, **extra), KIND)
                    self.assertEqual(self._written(), before,
                                     "a refusal wrote")
                    self.assertEqual(self._her_page(asked["receipt"]), page,
                                     "her page moved on a refusal")
        r = self._handling(seat, aid, "should_have_been", checked_cards=[])
        self.assertEqual(r.status_code, 200, r.text)
        self._shows(asked["receipt"], [
            SAFETY, TITLE, f"{HELD} {SHOULD_HAVE_BEEN} {MARK}",
            f"{D12_APPEAL} {MARK}", SHELL], "once answered")

    # ── 3. "right" told beside a verdict found wrong ─────────────────────
    def test_was_right_is_refused_once_her_report_is_reopened_or_its_verdict_found_wrong(self):  # noqa: E501
        """DEAN turns her report away and reopens it before she contests
        (journey 1's order). While it is reopened for correction, and after
        the beat returns it to triage as a verdict error, the holder's
        "was right" is refused; "was wrong" answers her."""
        mine = self._report("h3-corrected")
        self._not_campus(DEAN, mine["card_id"])
        self._reopen(DEAN, mine["card_id"])
        aid = self._contest(mine)["appeal_id"]
        seat = self._row(aid)[1]
        self.assertNotIn(seat, (None, DEAN), "fixture: the holder")
        for when, texts in (("while reopened", _reopened(HELD)),
                            ("back in triage", _returned(HELD))):
            with self.subTest(when=when):
                if when == "back in triage":
                    self._beat()
                self._shows(mine["receipt"], texts, when)
                before = self._written()
                self._refused_with(
                    self._handling(seat, aid, "handling_stands"), CORRECTED)
                self.assertEqual(self._written(), before, "a refusal wrote")
                self._shows(mine["receipt"], texts, f"{when}, refused")
        r = self._handling(seat, aid, "handling_was_wrong")
        self._sealed(aid, seat, "handling_was_wrong", r)
        self._shows(mine["receipt"], _returned(f"{HELD} {WRONG}"),
                    "once answered")

    # ── 4. two contests, two moments ─────────────────────────────────────
    def test_two_contests_each_show_their_own_answer(self):
        """Her first contest is answered "right"; a seat then reopens her
        report (this order is not refused: a declared limit); her second
        contest is answered "wrong". Each entry shows its own answer, in the
        order the door received them."""
        mine, first, first_by = self._contested("h4-two")
        self._sealed(first, first_by, "handling_stands",
                     self._handling(first_by, first, "handling_stands"))
        self._reopen(DEAN, mine["card_id"])
        second = self._contest(
            mine, "Still wrong; the hall's lights are ours.")["appeal_id"]
        second_by = self._row(second)[1]
        if second_by is None:   # every seat the order names acted on it
            r = self._take(OPS, second)
            self.assertEqual(r.status_code, 200, r.text)
            second_by = OPS
        self._sealed(second, second_by, "handling_was_wrong",
                     self._handling(second_by, second, "handling_was_wrong"))
        page = self._her_page(mine["receipt"])
        entries = [f"Contest 1: {HELD} {RIGHT}", f"Contest 2: {HELD} {WRONG}"]
        self.assertEqual(
            _page_texts(page)[2:5],
            [f"Your contests {MARK}"] + [f"{e} {MARK}" for e in entries],
            "her page does not show each contest with its own answer")
        listed = ("<p><span id=contests>Your contests</span> "
                  f"<small>{MARK}</small></p><ul aria-labelledby=contests>"
                  + "".join(f"<li><p>{e} <small>{MARK}</small></p></li>"
                            for e in entries) + "</ul>")
        rest = [SAFETY, TITLE, f"{REOPENED} {MARK}", f"{NO_NEED} {MARK}",
                f"{D12} {MARK}", SHELL]
        self.assertEqual(page, _page_html(rest).replace(
            "</h1>", "</h1>" + listed, 1), "her page carries bytes beyond "
            "its words")
        self._says_nothing_of_a_notice(page)

    # ── 5. a seat that may not answer learns nothing from the new words ──
    def test_a_seat_that_may_not_answer_gets_its_own_refusal_with_a_handling_word(self):  # noqa: E501
        mine, aid, seat = self._contested("h5-refused")
        asked = self._ask("h5-question")
        question_by = self._row(asked["appeal_id"])[1]
        os.environ["SPINE_TENANT_ID"] = holder.FAR
        try:
            theirs = self._contest(self._report("h5-far"))["appeal_id"]
        finally:
            os.environ["SPINE_TENANT_ID"] = T1
        page = self._shows(mine["receipt"], _turned_away(HELD), "before")
        question_page = self._her_page(asked["receipt"])
        before, far_before = self._written(), self._written(holder.FAR)

        def unchanged(when):
            nonlocal before, far_before
            self.assertEqual((self._written(), self._written(holder.FAR)),
                             (before, far_before), f"{when}: a refusal wrote")
            self.assertEqual(self._her_page(mine["receipt"]), page,
                             f"{when}: her page moved")
            self.assertEqual(self._her_page(asked["receipt"]), question_page,
                             f"{when}: the question's page moved")
            self.assertNotIn("Answered:", page + question_page)
            before, far_before = self._written(), self._written(holder.FAR)

        with self.subTest(who="no session"):
            self.client.cookies.clear()
            r = self.client.post(f"/api/console/appeals/{aid}/answer",
                                 json={"outcome": "handling_stands",
                                       "reason": HANDLING_REASON})
            self.assertEqual(r.status_code, 401, r.text)
            unchanged("no session")
        with self.subTest(who="another campus's appeal"):
            far = self._handling(seat, theirs, "handling_stands")
            nowhere = self._handling(seat, str(uuid.uuid4()),
                                     "handling_stands")
            self.assertEqual((far.status_code, nowhere.status_code),
                             (404, 404), far.text)
            self.assertEqual(far.json(), nowhere.json(),
                             "another campus's appeal is told apart")
            unchanged("another campus")
        with self.subTest(who="the seat she contests"):
            self._refused(
                self._handling(DEAN, aid, "handling_stands"), 403,
                "contested", seat, False)
            unchanged("the seat she contests")
        with self.subTest(who="a seat that does not hold it"):
            other = next(s for s in (OPS, OKAFOR) if s != seat)
            self._refused(
                self._handling(other, aid, "handling_stands"), 403,
                "not_yours", seat, True)
            unchanged("a seat that does not hold it")
        with self.subTest(who="not the holder of a question"):
            other = next(s for s in (OPS, OKAFOR, DEAN) if s != question_by)
            for extra in ({}, {"checked_cards": []}):
                self._refused(
                    self._handling(other, asked["appeal_id"],
                                         "handling_stands", **extra),
                    403, "not_yours", question_by, True)
            unchanged("not the question's holder")

    # ── 6. a second answer ───────────────────────────────────────────────
    def test_a_second_answer_is_refused_and_her_page_keeps_the_first(self):
        mine, aid, seat = self._contested("h6-second")
        self._sealed(aid, seat, "handling_stands",
                     self._handling(seat, aid, "handling_stands"))
        before = self._written()
        self._refused_with(self._handling(seat, aid, "handling_stands"),
                           ANSWERED_ALREADY)
        self.assertEqual(self._written(), before, "a second answer wrote")
        self._shows(mine["receipt"], _turned_away(f"{HELD} {RIGHT}"),
                    "after a second answer")
        self._reopen(DEAN, mine["card_id"])
        before = self._written()
        self._refused_with(self._handling(seat, aid, "handling_was_wrong"),
                           ANSWERED_ALREADY)
        self.assertEqual(self._written(), before, "a second answer wrote")
        self.assertEqual(
            [p["outcome"] for (p,) in self._staged(aid, "appeal.answered")],
            ["handling_stands"], "not exactly the first answer is sealed")
        self._shows(mine["receipt"], _reopened(f"{HELD} {RIGHT}"),
                    "after a second answer, once reopened")

    # ── 7. the schema ────────────────────────────────────────────────────
    def test_one_answer_list_in_three_homes_and_old_answers_survive_the_widening(self):  # noqa: E501
        """The answer list lives in three homes: the database's CHECK, the
        organ (`appeal.OUTCOMES`) and the route's body (`AppealAnswerIn`).
        They are one list, in one order. A word outside it is refused by the
        database by name. Answers already sealed survive the widening: the
        migration's own statement, run again over a stored `covered` and a
        stored handling answer, validates every row and changes none. That
        is also held by construction: its ADD is not `NOT VALID`, so the
        migration applies only where every stored class is admitted, and
        0112 forbids rewriting `answer_class`."""
        from packages.spine import appeal
        from packages.spine.api.console_api import AppealAnswerIn
        [(definition, validated)] = self._q(
            "SELECT pg_get_constraintdef(oid), convalidated FROM pg_constraint "
            "WHERE conname = 'appeals_answer_class_check' "
            "AND conrelid = 'spine.appeals'::regclass")
        self.assertTrue(validated, "the answer list's CHECK was added NOT "
                        "VALID: stored answers were never checked against it")
        live = tuple(re.findall(r"'([^']*)'", definition))
        route = typing.get_args(AppealAnswerIn.model_fields["outcome"]
                                .annotation)
        self.assertEqual((live, route), (appeal.OUTCOMES, appeal.OUTCOMES),
                         "the answer list's three homes disagree")
        # the owner connection, in a transaction rolled back (`_Campus`'s
        # own connection, on the class's own database)
        owner = self._connection(autocommit=False)
        with self.assertRaises(psycopg.errors.CheckViolation) as bogus:
            owner.execute(
                "INSERT INTO spine.appeals (tenant_id, opened_by, concerns, "
                "state, routed_to, answer_class, answered_by) VALUES (%s, "
                "'fictional-asker', '{\"uncovered_claim\": {}}', 'answered', "
                "%s, 'bogus', %s)", (T1, OKAFOR, OKAFOR))
        owner.rollback()
        self.assertIn("appeals_answer_class_check", str(bogus.exception))
        covered_mine, covered, covered_by = self._contested("h7-covered")
        r = self._answer(covered_by, covered, "covered")
        self.assertEqual(r.status_code, 200, r.text)
        _, stands, stands_by = self._contested("h7-stands")
        self._sealed(stands, stands_by, "handling_stands",
                     self._handling(stands_by, stands, "handling_stands"))
        rows = [self._row(covered), self._row(stands)]
        [path] = (REPO / "db" / "migrations").glob(
            "*_a_contested_handling_has_its_own_answers.sql")
        [statement] = re.findall(r"^ALTER TABLE spine\.appeals\b.*?;",
                                 path.read_text(encoding="utf-8"),
                                 re.MULTILINE | re.DOTALL)
        owner.execute(statement)
        again = owner.execute(
            "SELECT state, routed_to, answer_class, answered_by FROM "
            "spine.appeals WHERE tenant_id = %s "
            "AND appeal_id = ANY(%s::uuid[]) "
            "ORDER BY array_position(%s::uuid[], appeal_id)",
            (T1, [covered, stands], [covered, stands])).fetchall()
        owner.rollback()
        self.assertEqual(again, rows, "the widening changed a sealed answer")
        self.assertEqual([self._row(covered), self._row(stands)], rows)


if __name__ == "__main__":
    unittest.main()
