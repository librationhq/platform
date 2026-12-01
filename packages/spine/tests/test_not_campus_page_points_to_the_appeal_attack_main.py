"""ATTACK, ISSUE 1048 ON TODAY'S MAIN: HER NOT-CAMPUS PAGE WHERE THREE
CHANGES MEET.

Pull request 1097 hides the sentence that points her to the contest form
("If you think that is wrong, say why in the form below.") while a calm
contest she filed there now would fold into an open one of hers and keep
none of her words (`appeal.folds_her_next_contest`). Main has since gained
issue 635's first slice (a named human answers her contest in words of its
handling, told on her page) and issue 1063 (an emergency typed into the form
of a closed case is born as an emergency report's card). This module walks
her not-campus page through the states those three changes build together,
from the public doors only, and holds ONE PROPERTY in each: the page points
her to the form exactly when what she then says there reaches the named
humans' read of the appeals (`GET /api/console/appeals`), and every other
sentence on it is true of the state. An emergency typed into the form starts
the emergency pipeline whether or not the page points to the form.

THE ACTORS, each using only what that actor holds: she reports through
`POST /api/reports` and speaks only through her receipt page (`GET` and the
form's `POST /r/{receipt}`), holding nothing but her receipt; fictional
seats sign in and act through the console's routes. The 24-hour fold window
passing is built on the database's own clock, the clock the fold and the
page both read: the window is narrowed to one second (`appeal.APPEAL_BURST`,
read at each call, as `test_appeals` narrows it) and the test waits, bounded,
until the database's clock says each of her open contests is older than it.

Fictional data only (the fictional campus registry's seats; `example.edu`).
"""
import pathlib
import sys
import time
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
import packages.spine.tests.test_appeal_holder_answers as holder  # noqa: E402
from packages.spine.tests.test_journey_1_member_reports import (  # noqa: E402
    _page_html, _page_texts)

T1 = holder.T1
DEAN, OPS = holder.DEAN, holder.OPS

# ── her page, written out (never read from the organ or the renderer) ──────
SAFETY = "If this is an emergency, call 911 or campus safety now."
TITLE = "Report status"
MARK = "DRAFT — not seated"
SHELL = "DRAFT, not locked"
HELD = "You said this was wrong. A named human holds that."
UNHELD = "You said this was wrong."
RIGHT = ("Answered: the way your report was handled was right. The person "
         "who checked what you said found that your report had been handled "
         "correctly.")
NOT_CAMPUS = "Your report is not something the campus can act on."
POINTER = "If you think that is wrong, say why in the form below."
D12 = ("Anyone with this link can see this page and contest in your name, so "
       "keep it to yourself.")
LIST = "Your contests"
HANDLING_REASON = "Fictional: the desk's record of her report was read."
#: the 911 direction her receipt page answers an emergency contest with
DEFLECTION_HEAD = "If someone may be in danger, call 911 now"
BOUND = 60


def _m(text):
    return f"{text} {MARK}"


def _alarm(tag):
    words = (f"The wall in the fictional {tag} hall just collapsed and "
             "someone is trapped and bleeding, call 911.")
    if not tripwire_hit(words):
        raise AssertionError("fixture: the alarm missed the wire")
    return words


class HerNotCampusPageOnTodaysMain(holder._Campus):
    """`_Campus`'s fictional campus, as issue 635's module uses it."""

    def setUp(self):
        super().setUp()
        self._on_call(DEAN)
        self.tag = uuid.uuid4().hex[:10]
        self.probes = 0

    # ── her side, through her receipt alone ─────────────────────────────
    def _page(self, receipt):
        page = self._her_page(receipt)
        return _page_texts(page), page

    def _probe_words(self):
        self.probes += 1
        words = (f"Probe {self.probes}: the fictional {self.tag} hall is the "
                 "campus's own building, so this decision is wrong.")
        self.assertFalse(tripwire_hit(words), "fixture: the probe alarms")
        return words

    def _form(self, receipt, words):
        self.client.cookies.clear()
        r = self.client.post(f"/r/{receipt}", data={"why": words})
        self.assertEqual(r.status_code, 200, r.text)
        return r

    # ── the named humans' side ───────────────────────────────────────────
    def _hers(self, report_id):
        """Her open contests on the console's appeals read, in its order:
        (appeal id, holder, her words, emergency flag)."""
        r = self._as(OPS, "GET", "/api/console/appeals")
        self.assertEqual(r.status_code, 200, r.text)
        return [(a["appeal_id"], a["held_by"],
                 a["concerns"].get("description"), a.get("emergency"))
                for a in r.json()["appeals"]
                if a["concerns"].get("report_id") == report_id]

    def _queue(self, words):
        r = self._as(DEAN, "GET", "/api/console/queue")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertFalse(r.json().get("truncated"), "fixture: queue cut")
        return [row for row in r.json()["rows"]
                if row.get("content_text") == words]

    # ── the property ─────────────────────────────────────────────────────
    def _pointer_is_true(self, mine, when):
        """Read her page; then say why in the form. The page pointed her
        there exactly when her words now reach the named humans' read.
        Returns (whether it pointed, the texts it showed)."""
        texts, page = self._page(mine["receipt"])
        pointed = _m(POINTER) in texts
        words = self._probe_words()
        before = [w for _, _, w, _ in self._hers(mine["report_id"])]
        self._form(mine["receipt"], words)
        after = [w for _, _, w, _ in self._hers(mine["report_id"])]
        kept = words in after
        self.assertEqual(
            pointed, kept,
            f"{when}: her page {'pointed' if pointed else 'did not point'} "
            f"her to the form, and what she said there was "
            f"{'kept' if kept else 'kept nowhere'} (open contests before "
            f"{before}, after {after}); page {texts}")
        if not kept:
            self.assertEqual(after, before, f"{when}: a fold moved a row")
        return pointed, texts

    def _wait_past(self, report_id, seconds):
        """Bounded: until the database's own clock says every open contest
        of hers is older than `seconds` (never the machine's speed)."""
        deadline = time.monotonic() + BOUND
        while time.monotonic() < deadline:
            [(young,)] = self._q(
                "SELECT count(*) FROM spine.appeals WHERE tenant_id = %s "
                "AND state <> 'answered' AND concerns->>'report_id' = %s "
                "AND created_at > clock_timestamp() - make_interval(secs => "
                "%s)", T1, report_id, seconds)
            if young == 0:
                return
            time.sleep(0.1)
        raise AssertionError("fixture: the database clock never passed")

    # ── W1: every state, in the order she meets them ─────────────────────
    def test_W1_every_state_of_her_not_campus_page_points_exactly_where_the_form_keeps_her_words(self):  # noqa: E501
        from packages.spine import appeal
        mine = self._report(f"w1-{self.tag}")
        self._not_campus(DEAN, mine["card_id"])

        # 1. decided, no contest: the pointer, and the form keeps her why
        texts, page = self._page(mine["receipt"])
        self.assertEqual(texts, [SAFETY, TITLE, NOT_CAMPUS, _m(POINTER),
                                 _m(D12), SHELL], "decided")
        self.assertEqual(page, _page_html(texts))
        pointed, _ = self._pointer_is_true(mine, "decided, no contest")
        self.assertTrue(pointed)
        [(first, first_by, _, _)] = self._hers(mine["report_id"])
        self.assertNotIn(first_by, (None, DEAN), "fixture: the holder")

        # 2. her contest open and held: no pointer, and the form folds
        texts, page = self._page(mine["receipt"])
        self.assertEqual(texts, [SAFETY, TITLE, _m(HELD), NOT_CAMPUS,
                                 _m(D12), SHELL], "her contest open")
        self.assertEqual(page, _page_html(texts))
        pointed, _ = self._pointer_is_true(mine, "her contest open")
        self.assertFalse(pointed)

        # 3. issue 635: its holder answers "was right"; the pointer is back
        r = self._answer(first_by, first, "handling_stands",
                         reason=HANDLING_REASON)
        self.assertEqual(r.status_code, 200, r.text)
        texts, page = self._page(mine["receipt"])
        self.assertEqual(texts, [SAFETY, TITLE, _m(f"{HELD} {RIGHT}"),
                                 NOT_CAMPUS, _m(POINTER), _m(D12), SHELL],
                         "answered was right")
        self.assertEqual(page, _page_html(texts))
        self.assertNotIn(HANDLING_REASON, page)
        pointed, _ = self._pointer_is_true(mine, "answered was right")
        self.assertTrue(pointed)

        # 4. a second contest open (whoever holds it): no pointer, folds
        [(second, second_by, _, _)] = self._hers(mine["report_id"])
        entry2 = HELD if second_by else UNHELD
        texts, _ = self._page(mine["receipt"])
        self.assertEqual(texts, [SAFETY, TITLE, _m(LIST),
                                 _m(f"Contest 1: {HELD} {RIGHT}"),
                                 _m(f"Contest 2: {entry2}"), NOT_CAMPUS,
                                 _m(D12), SHELL], "a second contest open")
        pointed, _ = self._pointer_is_true(mine, "a second contest open")
        self.assertFalse(pointed)

        # 5. issue 1063: an emergency typed into the form while the page
        # does not point there still starts the emergency pipeline
        alarm = _alarm(self.tag)
        self.client.cookies.clear()
        r = self.client.post(f"/r/{mine['receipt']}", data={"why": alarm})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(_page_texts(r.text)[1], DEFLECTION_HEAD,
                         "she was not told 911")
        [born] = self._queue(alarm)
        self.assertEqual(born["intake_priority"], "tripwire_lexicon")
        self.assertNotEqual(born["card_id"], mine["card_id"])
        [(overlay,)] = self._q("SELECT overlay FROM spine.cards WHERE "
                               "tenant_id = %s AND card_id = %s", T1,
                               born["card_id"])
        self.assertEqual(overlay, "contact_attempted",
                         "the deflection she was shown was not sealed")
        hers = self._hers(mine["report_id"])
        flagged = [h for h in hers if h[2] == alarm]
        self.assertEqual(len(flagged), 1, hers)
        self.assertIs(flagged[0][3], True, "her emergency is not flagged")
        texts, _ = self._page(mine["receipt"])
        self.assertEqual(len([t for t in texts if t.startswith("Contest ")]),
                         3, texts)
        pointed, _ = self._pointer_is_true(mine, "an emergency contest open")
        self.assertFalse(pointed)

        # 6. the fold window passes on the database's clock: the pointer
        # comes back exactly as the form keeps her words again
        with mock.patch.dict(appeal.APPEAL_BURST, {"window_seconds": 1}):
            self._wait_past(mine["report_id"], 1)
            pointed, _ = self._pointer_is_true(mine, "the window passed")
            self.assertTrue(pointed, "the window passed and her page did "
                            "not point her to the form that keeps her words")

        # 7. the window back to its 24 hours: every contest of hers is open
        # inside it, so the page stops pointing and the form folds
        pointed, _ = self._pointer_is_true(mine, "back inside the window")
        self.assertFalse(pointed)

    # ── W2: an emergency typed where the page DOES point to the form ─────
    def test_W2_an_emergency_typed_after_her_contest_is_answered_reaches_the_pipeline(self):  # noqa: E501
        mine = self._report(f"w2-{self.tag}")
        self._not_campus(DEAN, mine["card_id"])
        self._form(mine["receipt"], self._probe_words())
        [(first, first_by, _, _)] = self._hers(mine["report_id"])
        r = self._answer(first_by, first, "handling_stands",
                         reason=HANDLING_REASON)
        self.assertEqual(r.status_code, 200, r.text)
        texts, _ = self._page(mine["receipt"])
        self.assertIn(_m(POINTER), texts, "fixture: the pointer is back")
        alarm = _alarm(self.tag)
        self.client.cookies.clear()
        r = self.client.post(f"/r/{mine['receipt']}", data={"why": alarm})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(_page_texts(r.text)[1], DEFLECTION_HEAD)
        [born] = self._queue(alarm)
        [(overlay,)] = self._q("SELECT overlay FROM spine.cards WHERE "
                               "tenant_id = %s AND card_id = %s", T1,
                               born["card_id"])
        self.assertEqual(overlay, "contact_attempted")
        # her emergency contest is open, so a calm why folds into it: the
        # page stops pointing
        texts, _ = self._page(mine["receipt"])
        self.assertNotIn(_m(POINTER), texts, texts)
        pointed, _ = self._pointer_is_true(mine, "her emergency open")
        self.assertFalse(pointed)


if __name__ == "__main__":
    unittest.main()
