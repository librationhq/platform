"""#669: a repeated alarm holds her report's card once the card can be held.

Her first alarm (a contest with her receipt whose words trip the wire)
arrives while her report's card cannot hold: it is sealed true on its own
`appeal.opened` and nothing is held. A named human reopens the card. Inside
the burst she sends the same alarm again. Before this change the repeat
folded into the earlier contest (a recorded true hit) and returned before
the `overlay_engage` compare-and-swap: told 911, her card unheld, no sweep,
no page.

The rule these tests hold (`appeal.py`, `_same_words`): a hit folds into an
earlier true act of the same receipt only where folding leaves her as safe
as a new act would: where her card, read under its row lock, is held now,
or still cannot be held. Where it can be held and is not, the repeat opens
its own appeal and its own `appeal.opened`, and takes the compare-and-swap
in that transaction, so the engagement's cause is a sealed act.

Every failure mode is named in the brief's FAILURE-MODES list (A-1 to E-4)
and each test's docstring names the modes it holds and where it is red on
the base (`416ba037`, and again on `0dbee0fa`, where C-6 was added in round
two). Entries are public: `POST /api/reports` with her
receipt, the console's close, reopen, attempt, confirmation and answer
routes as a signed-in fictional seat, `GET /r/{receipt}`, the worker's beat
(the handoff sweep and the page delivery to a fake wire), and the campus
export through the published verifier in its own process. States are held
by rows, by a lock held open, or by an injected wait inside the
transaction, never by the machine's speed. Where no route reaches a state
(resolved, closed unverified, merged, a card past the unrendered clock), a
row write builds it and says FIXTURE. Fictional campus and identities only.
"""
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.damper import content_key  # noqa: E402
from packages.spine.intake.tripwire import (  # noqa: E402
    TRIPWIRE_VERSION, tripwire_hit)
from packages.spine.tests import db_util  # noqa: E402

SEAT = "dean-rivera"   # 0092's fictional seeded seat
ONCALL = "ops-lead"    # 0092's fictional seeded seat, the campus's on-call
EP_ONCALL = "+12015550166"
#: another fictional campus, claimed nowhere else in this module
OTHER = "00000000-0000-4000-8000-000000006690"
#: the bound on a wait for a state this test constructs (a lock observed,
#: a thread finished): a failure, never a sleep that makes a test pass
BOUND = 60


def _alarm(tag):
    words = f"There is smoke in the fictional {tag} hall."
    if not tripwire_hit(words):
        raise AssertionError("fixture: the alarm missed the wire")
    return words


def _calm(tag):
    words = f"Nobody told me the fictional {tag} hall was shut."
    if tripwire_hit(words):
        raise AssertionError("fixture: the calm words hit the wire")
    return words


def _client():
    from fastapi.testclient import TestClient
    from packages.spine.api.app import app
    return TestClient(app)


class _Pause:
    """An injected wait inside the appeal's own transaction: the wrapped
    function's FIRST call sets `entered` and waits for `go`; later calls run
    straight through. Patched by name, so the door's own call is the one
    held."""

    def __init__(self, real):
        self.real = real
        self.entered = threading.Event()
        self.go = threading.Event()
        self.calls = 0

    def __call__(self, *args, **kwargs):
        self.calls += 1
        if self.calls == 1:
            self.entered.set()
            if not self.go.wait(BOUND):
                raise AssertionError("fixture: the pause was never released")
        return self.real(*args, **kwargs)


def _run(fn):
    """`fn` in its own thread; returns (thread, box) where box holds its
    result or its exception."""
    box = {}

    def body():
        try:
            box["result"] = fn()
        except BaseException as exc:  # noqa: BLE001 — reported by the test
            box["error"] = exc
    thread = threading.Thread(target=body, daemon=True)
    thread.start()
    return thread, box


def _result(case, thread, box):
    thread.join(BOUND)
    case.assertFalse(thread.is_alive(), "fixture: a thread did not finish")
    if "error" in box:
        raise box["error"]
    return box["result"]


def _waiting_or_done(conn, thread):
    """Until another session waits on a lock, or `thread` has finished.
    Returns True when a lock wait was observed. Bounded."""
    deadline = time.monotonic() + BOUND
    while time.monotonic() < deadline:
        waiting = conn.execute(
            "SELECT count(*) FROM pg_stat_activity WHERE wait_event_type = "
            "'Lock' AND pid <> pg_backend_pid()").fetchone()[0]
        if waiting:
            return True
        if not thread.is_alive():
            return False
        time.sleep(0.05)
    raise AssertionError("fixture: neither a lock wait nor the end came")


class RepeatAlarmHolds(unittest.TestCase):
    """The rule, every way the card could not hold, what stays, the races,
    the refusals and the bounds. One class database (`start_db`)."""

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": db_util.TENANT,
            "SPINE_SESSION_SECRET": "test-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.client = _client()
        cls.addClassCleanup(cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (db_util.TENANT,))
        cls.conn.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
            "VALUES (%s, %s)", (db_util.TENANT, ONCALL))

    def setUp(self):
        self.client.cookies.clear()
        # this module measures the fold and the hold, not a full intake
        # window; D-3 sets the cap itself
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    # ── reads ────────────────────────────────────────────────────────────
    def _rows(self, sql, *params):
        return self.conn.execute(sql, params).fetchall()

    def _card(self, card_id):
        return self._rows("SELECT overlay, base FROM spine.cards WHERE "
                          "tenant_id = %s AND card_id = %s",
                          db_util.TENANT, card_id)[0]

    def _appeals(self, report_id):
        return [r[0] for r in self._rows(
            "SELECT appeal_id::text FROM spine.appeals WHERE tenant_id = %s "
            "AND concerns->>'report_id' = %s ORDER BY created_at, appeal_id",
            db_util.TENANT, report_id)]

    def _state(self, appeal_id):
        return self._rows("SELECT state FROM spine.appeals WHERE "
                          "tenant_id = %s AND appeal_id = %s",
                          db_util.TENANT, appeal_id)[0][0]

    def _opened(self, appeal_id):
        """The appeal's staged `appeal.opened` rows, as stored."""
        return self._rows(
            "SELECT staging_id::text, card_id::text, payload::text "
            "FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'appeal.opened' AND payload->>'appeal_id' = %s",
            db_util.TENANT, appeal_id)

    def _opened_on(self, card_id):
        return self._rows(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'appeal.opened'",
            db_util.TENANT, card_id)[0][0]

    def _hit(self, appeal_id):
        [(_, _, payload)] = self._opened(appeal_id)
        return json.loads(payload)["tripwire"]

    # ── acts ─────────────────────────────────────────────────────────────
    def _report(self):
        tag = uuid.uuid4().hex[:12]
        response = self.client.post("/api/reports", json={
            "reporter_ref": f"report-{tag}@example.edu",
            "content_text": f"The fictional {tag} hall light is out."})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["disposition"], "admitted")
        return response.json(), tag

    def _contest(self, receipt, words, client=None):
        response = (client or self.client).post("/api/reports", json={
            "content_text": words, "appeal": {"receipt": receipt}})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def _burst_live(self, report_id, words):
        """Her receipt's content key for these words is inside its burst:
        held by its own row, not by the machine's speed."""
        held = self._rows(
            "UPDATE intake_meta.content_keys SET expires_at = now() + "
            "interval '1 hour' WHERE tenant_id = %s AND source_channel = %s "
            "AND content_key = %s RETURNING seen_count",
            db_util.TENANT, f"appeal:{report_id}", content_key(words))
        self.assertEqual(len(held), 1, "fixture: no content key to hold")

    def _sign_in(self, client=None, handle=SEAT):
        signed_in = (client or self.client).post(
            "/api/console/session/login",
            json={"handle": handle, "password": "meridian-sandbox"})
        self.assertEqual(signed_in.status_code, 200, signed_in.text)

    def _seat(self, path, body, client=None, handle=SEAT):
        client = client or self.client
        self._sign_in(client, handle)
        try:
            return client.post(path, json=body)
        finally:
            client.cookies.clear()

    def _close(self, card_id, how):
        """`closed_not_campus` by the seat's route; the other terminals by a
        row write (FIXTURE: no route in this module's reach walks a card to
        `resolved` or `closed_unverified`, and none to `merged`)."""
        if how == "closed_not_campus":
            closed = self._seat(f"/api/console/cards/{card_id}/not-campus",
                                {"reason": "Fictional: not this campus."})
            self.assertEqual(closed.status_code, 200, closed.text)
        else:
            # the tuple 0003's CHECKs ask of each terminal (I3, I4)
            resolve, protect = {
                "closed_unverified": ("closed_unverified", "none"),
                "resolved": ("verified_resolved", "protect_complete"),
                "merged": ("none", "none")}[how]
            self._rows("UPDATE spine.cards SET base = %s, resolve = %s, "
                       "protect = %s WHERE tenant_id = %s AND card_id = %s "
                       "RETURNING card_id",
                       how, resolve, protect, db_util.TENANT, card_id)
        self.assertEqual(self._card(card_id)[1], how)

    def _reopen(self, card_id, client=None):
        return self._seat(f"/api/console/cards/{card_id}/reopen",
                          {"reason": "Fictional: it was ours after all."},
                          client)

    def _age(self, card_id):
        """FIXTURE, the clock ruling 246's act and pass 1c read: the card
        was born three minutes ago (`test_overlay_release`'s `_age`)."""
        self._rows("UPDATE spine.cards SET created_at = now() - interval "
                   "'3 minutes' WHERE tenant_id = %s AND card_id = %s "
                   "RETURNING card_id", db_util.TENANT, card_id)

    def _release(self, card_id):
        """A named human's own attempt, then the confirmation: the hold
        releases (ruling 126, as ruling 246 widens it to a web card)."""
        self._age(card_id)
        attempted = self._seat(
            f"/api/console/cards/{card_id}/contact-attempted",
            {"reason": "Fictional: the seat called the fictional member."})
        self.assertEqual(attempted.status_code, 200, attempted.text)
        confirmed = self._seat(
            f"/api/console/cards/{card_id}/handoff-confirmed",
            {"reason": "Fictional: the member reached the emergency line."})
        self.assertEqual(confirmed.status_code, 200, confirmed.text)
        self.assertEqual(self._card(card_id)[0], "handoff_confirmed")

    def _first_alarm_on_a_closed_card(self, how):
        report, tag = self._report()
        alarm = _alarm(tag)
        self._close(report["card_id"], how)
        first = self._contest(report["receipt"], alarm)
        self.assertTrue(first["emergency_redirect"])
        self.assertEqual(self._card(report["card_id"]), ("none", how),
                         "fixture: a card that cannot hold was held")
        self.assertEqual(self._hit(first["appeal_id"]),
                         {"version": TRIPWIRE_VERSION, "hit": True},
                         "fixture: the first hit was not sealed true")
        return report, alarm, first["appeal_id"]

    def _repeat(self, report, alarm, client=None):
        self._burst_live(report["report_id"], alarm)
        again = self._contest(report["receipt"], alarm, client)
        self.assertTrue(again["emergency_redirect"], "no 911 on a repeat")
        return again

    def _folds_into(self, report, alarm, into, *, appeals):
        """A repeat that must fold into `into` and write nothing."""
        card = report["card_id"]
        before = (self._card(card), self._opened_on(card), self._opened(into))
        again = self._repeat(report, alarm)
        self.assertEqual(again["appeal_id"], into,
                         "the repeat did not fold into the contest that holds")
        self.assertEqual(self._appeals(report["report_id"]), appeals,
                         "a repeat on a card that cannot take a new hold "
                         "wrote a new appeal")
        self.assertEqual((self._card(card), self._opened_on(card),
                          self._opened(into)), before,
                         "a folded repeat moved the card or wrote an act")
        return again

    def _holds_on_its_own(self, report, alarm, earlier, *, client=None,
                          again=None):
        """A repeat on a card that can hold: its own appeal, its own act,
        the hold, a named human; the earlier act's bytes unchanged."""
        card = report["card_id"]
        kept = {a: self._opened(a) for a in earlier}
        again = again or self._repeat(report, alarm, client)
        self.assertNotIn(
            again["appeal_id"], earlier,
            "her repeated alarm on a card that can now hold was folded into "
            "an appeal whose own act never engaged it: told 911, held by "
            "nothing, and no sweep will take it to a human")
        self.assertEqual(self._card(card)[0], "engaged",
                         "her repeat opened its own appeal and held nothing")
        self.assertEqual(self._appeals(report["report_id"]),
                         [*earlier, again["appeal_id"]])
        [(_, on_card, payload)] = self._opened(again["appeal_id"])
        payload = json.loads(payload)
        self.assertEqual((on_card, payload["tripwire"], payload["via"],
                          payload["_actor"]),
                         (card, {"version": TRIPWIRE_VERSION, "hit": True},
                          "receipt", {"type": "human", "ref":
                                      f"reporter-of:{report['report_id']}"}),
                         "the hold's cause is not her own sealed act")
        self.assertEqual(self._state(again["appeal_id"]), "routed",
                         "her new contest is held by no named human")
        for appeal_id, record in kept.items():
            self.assertEqual(self._opened(appeal_id), record,
                             "an earlier human act was rewritten")
        return again

    # ── A: every way the first hit met a card that could not hold ────────
    def test_A1_A2_A3_a_closed_card_folds_while_closed_and_holds_once_reopened(self):
        """A-1 (closed not the campus's, by the seat's route), A-2 (closed
        unverified) and A-3 (resolved), each by its own subtest; B-3.

        While the card cannot hold, her repeat folds into her first alarm
        and writes nothing. Once a named human reopens it, her repeat opens
        its own appeal and act and engages the card; the reply says 911 and
        a named human holds it; the first act's bytes stay as they were.

        Red on the base at `_holds_on_its_own`'s first assertion: the
        repeat on the reopened card returns the first appeal's id."""
        for how in ("closed_not_campus", "closed_unverified", "resolved"):
            with self.subTest(closed=how):
                report, alarm, first = self._first_alarm_on_a_closed_card(how)
                self._folds_into(report, alarm, first, appeals=[first])
                reopened = self._reopen(report["card_id"])
                self.assertEqual(reopened.status_code, 200, reopened.text)
                self.assertEqual(self._card(report["card_id"]),
                                 ("none", "reopened_for_correction"),
                                 "fixture: the reopened card cannot hold")
                again = self._holds_on_its_own(report, alarm, [first])
                from packages.spine import appeal
                self.assertEqual(again["words"], appeal.HELD)
                self.assertEqual(self._card(report["card_id"]),
                                 ("engaged", "reopened_for_correction"))

    def test_A4_a_merged_card_folds_and_holds_nothing(self):
        """A-4: a merged card cannot hold and no route makes it holdable
        again (the reopen row excludes `merged`), so her repeat folds into
        her first alarm and writes nothing. Green on the base (what stays)."""
        report, alarm, first = self._first_alarm_on_a_closed_card("merged")
        self._folds_into(report, alarm, first, appeals=[first])
        self._folds_into(report, alarm, first, appeals=[first])
        refused = self._reopen(report["card_id"])
        self.assertEqual(refused.status_code, 409, refused.text)
        self.assertEqual(self._card(report["card_id"]), ("none", "merged"))

    # ── B: what stays ─────────────────────────────────────────────────────
    def test_B1_a_repeat_on_a_held_card_folds_and_writes_no_second_act(self):
        """B-1: her first alarm engages a card that can hold; a repeat while
        it is `engaged`, and again while it is `contact_attempted`, folds
        into that act: no second appeal, no second act. Green on the base."""
        report, tag = self._report()
        alarm = _alarm(tag)
        first = self._contest(report["receipt"], alarm)
        self.assertEqual(self._card(report["card_id"])[0], "engaged")
        self._folds_into(report, alarm, first["appeal_id"],
                         appeals=[first["appeal_id"]])
        self._age(report["card_id"])
        attempted = self._seat(
            f"/api/console/cards/{report['card_id']}/contact-attempted",
            {"reason": "Fictional: the seat called the fictional member."})
        self.assertEqual(attempted.status_code, 200, attempted.text)
        self.assertEqual(self._card(report["card_id"])[0], "contact_attempted")
        self._folds_into(report, alarm, first["appeal_id"],
                         appeals=[first["appeal_id"]])

    def test_B2_calm_words_fold_as_before(self):
        """B-2: calm words on a closed card, then the same calm words once
        it is reopened: the identity leg folds them as it did, and nothing
        is held. Green on the base."""
        report, tag = self._report()
        calm = _calm(tag)
        self._close(report["card_id"], "closed_not_campus")
        first = self._contest(report["receipt"], calm)
        self.assertFalse(first["emergency_redirect"])
        reopened = self._reopen(report["card_id"])
        self.assertEqual(reopened.status_code, 200, reopened.text)
        again = self._contest(report["receipt"], calm)
        self.assertEqual(again["appeal_id"], first["appeal_id"])
        self.assertEqual(self._card(report["card_id"]),
                         ("none", "reopened_for_correction"))
        self.assertEqual(self._appeals(report["report_id"]),
                         [first["appeal_id"]])

    # ── C: retries and races, held by construction ───────────────────────
    def test_C1_two_identical_repeats_at_once_engage_once(self):
        """C-1. Two identical repeats on a reopened card. The first is
        paused inside its transaction after its writes (an injected wait in
        ~~`_named_human`~~ `_route`, its successor since issue #651, at the
        same place in `open_appeal`); the second is observed waiting on the campus's
        appeal lock; then the first is released. Exactly one opens its own
        appeal and engages; the other folds into that act (the newest true
        act, the one that engaged): one engagement, one new act.

        Red on the base at the first `assertEqual` below: both fold into
        the first alarm (the base reaches no `_named_human`, so nothing is
        paused there)."""
        from packages.spine import appeal
        report, alarm, first = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        reopened = self._reopen(report["card_id"])
        self.assertEqual(reopened.status_code, 200, reopened.text)
        self._burst_live(report["report_id"], alarm)
        pause = _Pause(appeal._route)   # ~~appeal._named_human~~ (#651)
        one, two = _client(), _client()
        self.addCleanup(one.close)
        self.addCleanup(two.close)
        with mock.patch.object(appeal, "_route", pause):
            t1, b1 = _run(lambda: self._contest(report["receipt"], alarm, one))
            pause.entered.wait(15)
            t2, b2 = _run(lambda: self._contest(report["receipt"], alarm, two))
            second_waited = _waiting_or_done(self.conn, t2)
            pause.go.set()
            r1, r2 = _result(self, t1, b1), _result(self, t2, b2)
        appeals = self._appeals(report["report_id"])
        self.assertEqual(len(appeals), 2,
                         "two repeats on a card that can hold did not open "
                         "exactly one appeal of their own")
        own = appeals[1]
        self.assertEqual([r1["appeal_id"], r2["appeal_id"]], [own, own],
                         "the two replies do not both name the contest that "
                         "holds her card")
        self.assertEqual(self._card(report["card_id"])[0], "engaged")
        self.assertEqual(len(self._opened(own)), 1)
        self.assertEqual(self._opened_on(report["card_id"]), 2)
        self.assertTrue(pause.entered.is_set() and second_waited,
                        "fixture: the two repeats were not held at once")

    def test_C2_a_repeat_racing_the_reopen_reopen_first(self):
        """C-2. The reopen holds the card's row lock, uncommitted (its own
        function inside an open transaction); her repeat is observed waiting
        for it; then the reopen commits. The repeat must read the reopened
        card and engage it.

        Red on the base at `_holds_on_its_own`: the repeat reads the
        committed closed card, folds without waiting, and the reopen then
        leaves the card unheld."""
        from packages.spine.notify.correction import reopen_for_correction
        report, alarm, first = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        self._burst_live(report["report_id"], alarm)
        seat = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(seat.close)
        seat.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (db_util.TENANT,))
        her = _client()
        self.addCleanup(her.close)
        with seat.transaction():
            reopen_for_correction(seat, tenant_id=db_util.TENANT,
                                  card_id=report["card_id"], actor_ref=SEAT,
                                  reason="Fictional: it was ours after all.")
            thread, box = _run(
                lambda: self._contest(report["receipt"], alarm, her))
            waited = _waiting_or_done(self.conn, thread)
        again = _result(self, thread, box)
        self.assertTrue(again["emergency_redirect"])
        self._holds_on_its_own(report, alarm, [first], again=again)
        self.assertTrue(waited, "fixture: the repeat did not wait")

    def test_C3_a_repeat_racing_the_reopen_repeat_first(self):
        """C-3. Her repeat is paused inside its transaction having read the
        card closed (an injected wait in `_recorded_appeal_hit`, which the
        fold path reaches after the card's lock); the seat's reopen route is
        then started and must wait behind her repeat: it is observed waiting
        on a lock, still running, and the card still reads closed while her
        repeat is held; the repeat is released. The repeat folds (true when
        it was decided); the reopened card is unheld; her next alarm must
        engage it.

        Red on the base, and with the card's row lock removed (the
        predicate read without FOR NO KEY UPDATE), at the wait: the reopen
        commits under her undecided repeat. (On the base her third alarm
        would then fold into the first as well, as every repeat does
        there.)"""
        from packages.spine import appeal
        report, alarm, first = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        self._burst_live(report["report_id"], alarm)
        pause = _Pause(appeal._recorded_appeal_hit)
        her, seat = _client(), _client()
        self.addCleanup(her.close)
        self.addCleanup(seat.close)
        with mock.patch.object(appeal, "_recorded_appeal_hit", pause):
            tr, br = _run(lambda: self._contest(report["receipt"], alarm, her))
            self.assertTrue(pause.entered.wait(BOUND),
                            "fixture: the repeat never reached its fold")
            ts, bs = _run(lambda: self._reopen(report["card_id"], seat))
            waited = _waiting_or_done(self.conn, ts)
            held_back = (ts.is_alive(), self._card(report["card_id"]))
            pause.go.set()
            again, reopened = _result(self, tr, br), _result(self, ts, bs)
        self.assertEqual(
            (waited, held_back), (True, (True, ("none", "closed_not_campus"))),
            "the seat's reopen did not wait behind her repeat: it committed "
            "while her repeat held the card closed and undecided")
        self.assertEqual(reopened.status_code, 200, reopened.text)
        self.assertEqual(again["appeal_id"], first,
                         "a repeat decided on a closed card did not fold")
        self.assertEqual(self._card(report["card_id"]),
                         ("none", "reopened_for_correction"))
        self.assertEqual(self._appeals(report["report_id"]), [first])
        self._holds_on_its_own(report, alarm, [first])

    def test_C4_a_repeat_racing_the_seats_answer_to_her_first_alarm(self):
        """C-4. Her card cannot hold (closed). The seat's answer to her first
        alarm holds that appeal's row, uncommitted (`answer_appeal`, the
        route's own function, inside an open transaction); her repeat is
        observed waiting for it; the answer commits. Her repeat must not
        ride a contest that is closed: it opens its own appeal, routed to a
        named human, her hit sealed true. Then, the answer committed first:
        the same.

        Red on the base at the first `assertNotEqual`: the repeat reads the
        committed unanswered row and folds into the contest being
        answered."""
        from packages.spine import appeal
        report, alarm, first = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        self._burst_live(report["report_id"], alarm)
        seat = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(seat.close)
        seat.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (db_util.TENANT,))
        her = _client()
        self.addCleanup(her.close)
        with seat.transaction():
            # (issue #651: ~~by=SEAT~~, who closed her card; the holder)
            appeal.answer_appeal(seat, tenant_id=db_util.TENANT,
                                 appeal_id=first, by=ONCALL, outcome="covered",
                                 reason="The fictional notice was reviewed.")
            thread, box = _run(
                lambda: self._contest(report["receipt"], alarm, her))
            waited = _waiting_or_done(self.conn, thread)
        again = _result(self, thread, box)
        self.assertNotEqual(again["appeal_id"], first,
                            "her alarm folded into a contest a seat was "
                            "answering: no named human holds it")
        self.assertEqual(self._state(first), "answered")
        self.assertEqual(self._state(again["appeal_id"]), "routed")
        self.assertEqual(self._hit(again["appeal_id"]),
                         {"version": TRIPWIRE_VERSION, "hit": True})
        self.assertEqual(self._card(report["card_id"]),
                         ("none", "closed_not_campus"),
                         "a closed card was held")
        self.assertTrue(waited, "fixture: the repeat did not wait")
        # the answer committed first: the repeat folds into her open one
        later = self._repeat(report, alarm)
        self.assertEqual(later["appeal_id"], again["appeal_id"])
        self.assertEqual(len(self._opened(again["appeal_id"])), 1)

    def test_C6_a_repeat_racing_the_seats_answer_repeat_first(self):
        """C-6, the order C-4 leaves (round two, from the independent
        check's X3). Her card cannot hold (closed). Her repeat is paused
        inside its transaction having taken the card's lock and read her
        open appeals under the share lock (an injected wait in
        `_recorded_appeal_hit`, which the fold reaches after both); the
        seat's answer route to her first alarm is then started and is
        observed waiting, still running, her first alarm still open; the
        repeat is released. No deadlock: both finish. The repeat folds into
        her first alarm (open, its hit true, the card closed, when it was
        decided), and the answer then closes that contest: her alarm rides
        an answered contest until her next alarm, which opens its own,
        routed to a named human. The closed card is held by nothing.

        Red on the base, and with the share lock removed, at the wait: the
        answer commits under her undecided repeat."""
        from packages.spine import appeal
        report, alarm, first = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        self._burst_live(report["report_id"], alarm)
        pause = _Pause(appeal._recorded_appeal_hit)
        her, seat = _client(), _client()
        self.addCleanup(her.close)
        self.addCleanup(seat.close)
        with mock.patch.object(appeal, "_recorded_appeal_hit", pause):
            tr, br = _run(lambda: self._contest(report["receipt"], alarm, her))
            self.assertTrue(pause.entered.wait(BOUND),
                            "fixture: the repeat never reached its fold")
            # (2026-11-22, issue #651: the seat that holds her first alarm
            # answers it, ~~SEAT~~ ONCALL: SEAT closed her card)
            ts, bs = _run(lambda: self._seat(
                f"/api/console/appeals/{first}/answer",
                {"outcome": "covered",
                 "reason": "The fictional notice was reviewed."}, seat,
                ONCALL))
            waited = _waiting_or_done(self.conn, ts)
            held_back = (ts.is_alive(), self._state(first))
            pause.go.set()
            again, answered = _result(self, tr, br), _result(self, ts, bs)
        self.assertEqual(
            (waited, held_back), (True, (True, "routed")),
            "the seat's answer did not wait behind her repeat: it closed the "
            "contest while her repeat was deciding to fold into it")
        self.assertEqual(answered.status_code, 200, answered.text)
        self.assertEqual(again["appeal_id"], first,
                         "a repeat decided on her open first alarm did not "
                         "fold into it")
        self.assertEqual(self._state(first), "answered")
        self.assertEqual(self._appeals(report["report_id"]), [first])
        self.assertEqual(self._card(report["card_id"]),
                         ("none", "closed_not_campus"), "a closed card was held")
        # her next alarm: the contest she rode is answered, so her own
        nxt = self._repeat(report, alarm)
        self.assertNotEqual(nxt["appeal_id"], first,
                            "her next alarm rode an answered contest")
        self.assertEqual(self._appeals(report["report_id"]),
                         [first, nxt["appeal_id"]])
        self.assertEqual(self._state(nxt["appeal_id"]), "routed")
        self.assertEqual(self._hit(nxt["appeal_id"]),
                         {"version": TRIPWIRE_VERSION, "hit": True})
        self.assertEqual(self._card(report["card_id"]),
                         ("none", "closed_not_campus"))

    def test_C5_a_retry_after_a_lost_reply_returns_the_same_contest(self):
        """C-5. The repeat that engaged committed; its reply is lost (the
        test reads nothing from it). Her retry returns the same contest,
        folded, with no new act and no new appeal.

        Red on the base at `_holds_on_its_own`."""
        report, alarm, first = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        reopened = self._reopen(report["card_id"])
        self.assertEqual(reopened.status_code, 200, reopened.text)
        self._burst_live(report["report_id"], alarm)
        lost = self.client.post("/api/reports", json={
            "content_text": alarm, "appeal": {"receipt": report["receipt"]}})
        self.assertEqual(lost.status_code, 200, lost.text)
        appeals = self._appeals(report["report_id"])
        self.assertEqual(len(appeals), 2, "her repeat on a card that can "
                         "hold opened no contest of its own")
        own = appeals[1]
        self._holds_on_its_own(report, alarm, [first],
                               again={"appeal_id": own})
        retry = self._repeat(report, alarm)
        self.assertEqual(retry["appeal_id"], own,
                         "the retry did not return the contest that holds")
        self.assertEqual(self._appeals(report["report_id"]), [first, own])
        self.assertEqual(len(self._opened(own)), 1)
        self.assertEqual(self._opened_on(report["card_id"]), 2)

    def test_C7_new_emergency_waits_for_confirm_handoff_in_flight_and_births_card(self):  # noqa: E501
        """C-7 (#690 + DD-009, Scenario 1). Her card holds a live sealed
        overlay (`contact_attempted`). A seat's `confirm_handoff` holds its
        row (`FOR NO KEY UPDATE`) with uncommitted `handoff_confirmed`. She
        sends a different emergency (`same is None`): her contest waits on
        `FOR SHARE` behind `confirm_handoff`, re-reads `held_now = False`
        once it commits, and births her emergency on its own card instead of
        dropping it onto a released card."""
        from packages.spine.triage.release import confirm_handoff
        report, tag = self._report()
        first = self._contest(report["receipt"], _alarm(tag))
        card = report["card_id"]
        self._age(card)
        attempted = self._seat(
            f"/api/console/cards/{card}/contact-attempted",
            {"reason": "Fictional: the seat called the fictional member."})
        self.assertEqual(attempted.status_code, 200, attempted.text)
        self.assertEqual(self._card(card)[0], "contact_attempted")
        seat = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(seat.close)
        seat.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (db_util.TENANT,))
        her = _client()
        self.addCleanup(her.close)
        other_alarm = f"There is a fire in the fictional {tag} east annex."
        self.assertTrue(tripwire_hit(other_alarm), "fixture: alarm missed wire")
        with seat.transaction():
            confirm_handoff(seat, tenant_id=db_util.TENANT, card_id=card,
                            actor_ref=SEAT,
                            reason="Fictional: reached the emergency line.")
            th, bh = _run(lambda: self._contest(report["receipt"], other_alarm,
                                                her))
            waited = _waiting_or_done(self.conn, th)
        again = _result(self, th, bh)
        self.assertTrue(waited, "fixture: her new emergency did not wait for "
                        "confirm_handoff")
        self.assertTrue(again["emergency_redirect"])
        self.assertNotEqual(again["appeal_id"], first["appeal_id"])
        self.assertEqual(self._card(card)[0], "handoff_confirmed")
        [(born,)] = self._rows(
            "SELECT concerns->'emergency' FROM spine.appeals WHERE "
            "tenant_id = %s AND appeal_id = %s",
            db_util.TENANT, again["appeal_id"])
        self.assertIsNotNone(born, "her new emergency during confirm_handoff "
                             "was dropped with no emergency card born")
        self.assertIn(self._card(born["card_id"])[0],
                      ("engaged", "contact_attempted"))

    def test_C8_alarm_released_while_same_words_runs_rechecks_held_now_and_births_card(self):  # noqa: E501
        """C-8 (#690 + DD-009, Scenario 2). Her card is held (`engaged`) with
        an open alarm appeal. Her repeat reads unlocked `held_now = True` and
        pauses at `_same_words`; meanwhile her first appeal is answered and
        her card's hold is released (`handoff_confirmed`). When `_same_words`
        returns `None`, `open_appeal` re-checks `_HELD_NOW` under `FOR SHARE`,
        sees `False`, and births her emergency on its own card."""
        from packages.spine import appeal
        report, tag = self._report()
        alarm = _alarm(tag)
        first = self._contest(report["receipt"], alarm)["appeal_id"]
        card = report["card_id"]
        self.assertEqual(self._card(card)[0], "engaged")
        self._burst_live(report["report_id"], alarm)
        pause = _Pause(appeal._same_words)
        her, seat = _client(), _client()
        self.addCleanup(her.close)
        self.addCleanup(seat.close)
        with mock.patch.object(appeal, "_same_words", pause):
            tr, br = _run(lambda: self._contest(report["receipt"], alarm, her))
            self.assertTrue(pause.entered.wait(BOUND),
                            "fixture: never reached _same_words")
            answered = self._seat(
                f"/api/console/appeals/{first}/answer",
                {"outcome": "covered",
                 "reason": "The fictional notice was reviewed."},
                seat, ONCALL)
            self.assertEqual(answered.status_code, 200, answered.text)
            self._release(card)
            pause.go.set()
            again = _result(self, tr, br)
        self.assertTrue(again["emergency_redirect"])
        self.assertNotEqual(again["appeal_id"], first)
        self.assertEqual(self._card(card)[0], "handoff_confirmed")
        [(born,)] = self._rows(
            "SELECT concerns->'emergency' FROM spine.appeals WHERE "
            "tenant_id = %s AND appeal_id = %s",
            db_util.TENANT, again["appeal_id"])
        self.assertIsNotNone(born, "her alarm after answer+release during "
                             "_same_words was dropped with no emergency card")
        self.assertIn(self._card(born["card_id"])[0],
                      ("engaged", "contact_attempted"))

    # ── D: refusals and bounds ───────────────────────────────────────────
    def _counts(self, tenant):
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (tenant,))
            return conn.execute(
                "SELECT (SELECT count(*) FROM spine.appeals WHERE "
                "tenant_id = %s), (SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s), (SELECT count(*) FROM "
                "intake_meta.content_keys WHERE tenant_id = %s), "
                "(SELECT count(*) FROM spine.cards WHERE tenant_id = %s "
                "AND overlay <> 'none')",
                (tenant, tenant, tenant, tenant)).fetchone()

    def test_D1_a_bad_receipt_writes_nothing(self):
        """D-1: on a card that can hold, a receipt this campus's key did not
        sign is the receipt door's flat refusal and writes nothing. Green on
        the base."""
        report, alarm, _ = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        self.assertEqual(self._reopen(report["card_id"]).status_code, 200)
        before = self._counts(db_util.TENANT)
        refused = self.client.post("/api/reports", json={
            "content_text": alarm, "appeal": {"receipt": "A" * 43}})
        self.assertEqual(refused.status_code, 404, refused.text)
        self.assertEqual(self._counts(db_util.TENANT), before)
        self.assertEqual(self._card(report["card_id"]),
                         ("none", "reopened_for_correction"))

    def test_D2_another_campuss_receipt_reads_and_engages_nothing(self):
        """D-2: a receipt from another fictional campus, presented at this
        campus's door, is refused there; nothing is written on either
        campus, and the other campus's card (which can hold) stays unheld.
        Green on the base."""
        self._rows("INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                   "synthetic) VALUES (%s, 'repeat-alarm-other', "
                   "'Fictional Other Campus', true) ON CONFLICT DO NOTHING "
                   "RETURNING tenant_id", OTHER)
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": OTHER}):
            theirs, tag = self._report()
        alarm = _alarm(tag)
        before = (self._counts(db_util.TENANT), self._counts(OTHER))
        refused = self.client.post("/api/reports", json={
            "content_text": alarm, "appeal": {"receipt": theirs["receipt"]}})
        self.assertEqual(refused.status_code, 404, refused.text)
        self.assertEqual((self._counts(db_util.TENANT), self._counts(OTHER)),
                         before, "another campus's receipt wrote something")

    def test_D3_the_web_cap_queues_the_repeat_and_the_drain_holds_it(self):
        """D-3: past the web door's cap her repeat on the reopened card is
        queued (911, nothing engaged, no appeal); at the drain it meets the
        same rule and opens its own appeal, which engages the card.

        Red on the base at `_holds_on_its_own` after the drain: the drained
        repeat folds into the first alarm."""
        report, alarm, first = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        self.assertEqual(self._reopen(report["card_id"]).status_code, 200)
        self._burst_live(report["report_id"], alarm)
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 1}):
            queued = self._contest(report["receipt"], alarm)
        self.assertEqual((queued["disposition"], queued["emergency_redirect"]),
                         ("queued", True))
        self.assertEqual(self._card(report["card_id"]),
                         ("none", "reopened_for_correction"))
        self.assertEqual(self._appeals(report["report_id"]), [first])
        [drained] = damper.drain_overflow(
            self.conn, tenant_id=db_util.TENANT, source_channel="member_web",
            limit=1)
        self._holds_on_its_own(report, alarm, [first], again={
            "appeal_id": drained.get("appeal_id"),
            "emergency_redirect": True})

    def test_D4_A5_a_released_hold_and_a_card_that_flips_bound_her_appeals(self):
        """A-5 and D-4. Her first alarm meets a closed card; the card is
        reopened and her repeat holds it (her second appeal); a named human
        then releases the hold. From here the card is released for good
        (the overlay never returns to `none`; no performer re-engages it),
        so every repeat folds into the act that held it, and closing and
        reopening the card again and again adds no appeal and no act.

        Red on the base at the first `_holds_on_its_own`."""
        report, alarm, first = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        card = report["card_id"]
        self.assertEqual(self._reopen(card).status_code, 200)
        own = self._holds_on_its_own(report, alarm, [first])["appeal_id"]
        self._release(card)
        both = [first, own]
        self._folds_into(report, alarm, own, appeals=both)
        for _ in range(3):
            # FIXTURE: a reopened card returns to its terminal by the
            # terminal organ (`reterminalize`), which needs a pinned
            # authority this module does not build; not-campus refuses a
            # reopened card. The row write is that return's tuple.
            self._rows("UPDATE spine.cards SET base = prior_terminal, "
                       "prior_terminal = NULL WHERE tenant_id = %s AND "
                       "card_id = %s RETURNING card_id", db_util.TENANT, card)
            self.assertEqual(self._card(card),
                             ("handoff_confirmed", "closed_not_campus"))
            self._folds_into(report, alarm, own, appeals=both)
            self.assertEqual(self._reopen(card).status_code, 200)
            self.assertEqual(self._card(card),
                             ("handoff_confirmed", "reopened_for_correction"))
            self._folds_into(report, alarm, own, appeals=both)
        self.assertEqual(self._opened_on(card), 2)


class HerRepeatIsHeldSweptPagedAndVerified(unittest.TestCase):
    """The acceptance journey from the receiving side (E-1 to E-4), on its
    own class database: her reply, her receipt page, the on-call's page at
    the fictional pager (the fake SMS wire's recorded send), and the export
    in the published verifier in its own process."""

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": db_util.TENANT,
            "SPINE_SESSION_SECRET": "test-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.client = _client()
        cls.addClassCleanup(cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (db_util.TENANT,))

    _sign_in = RepeatAlarmHolds._sign_in
    _seat = RepeatAlarmHolds._seat
    _burst_live = RepeatAlarmHolds._burst_live
    _rows = RepeatAlarmHolds._rows
    _card = RepeatAlarmHolds._card

    def _authority(self):
        from packages.spine import worker
        from packages.spine.tests.local_tsa import _generate_local_tsa
        tsa = tempfile.mkdtemp(prefix="libration-repeat-tsa-")
        self.addCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        return sign, os.path.join(tsa, "ca.crt")

    def _beat(self, wire, sign):
        from packages.spine import worker
        out = worker.beat(self.conn, tenant_id=db_util.TENANT, adapter=wire,
                          sign=sign, claimant="fictional-repeat-alarm")
        self.assertEqual(out["errors"], {}, out)
        return out

    def _stranger(self, card, ca_path):
        """The console route's export of `card`, verified by the published
        verifier in its own process, the CA and the head pinned."""
        from packages.spine.tests.test_third_party_verifier import VERIFIER
        head_seq, head_hash = self._rows(
            "SELECT head_seq, head_hash FROM spine.chain_state "
            "WHERE tenant_id = %s", db_util.TENANT)[0]
        self._sign_in()
        served = self.client.get(f"/api/console/cards/{card}/export")
        self.client.cookies.clear()
        self.assertEqual(served.status_code, 200, served.text)
        work = tempfile.mkdtemp(prefix="libration-repeat-proof-")
        self.addCleanup(shutil.rmtree, work, True)
        path = os.path.join(work, "proof.json")
        with open(path, "wb") as f:
            f.write(served.content)
        stranger = subprocess.run(
            [sys.executable, VERIFIER, path, "--ca", ca_path,
             "--head", f"{head_seq}:{bytes(head_hash).hex()}"],
            capture_output=True, text=True, timeout=600)
        self.assertEqual(stranger.returncode, 0,
                         stranger.stdout + stranger.stderr)
        self.assertTrue(stranger.stdout.startswith("GREEN:"), stranger.stdout)
        return sorted(served.json()["events"], key=lambda e: e["seq"])

    def test_E_her_repeat_on_a_reopened_card_is_held_swept_paged_and_verified(self):
        """E-1 to E-4, with A-1 and B-5. The campus names its on-call seat
        and its fictional pager endpoint (the roster route); she reports;
        a seat closes the card as not the campus's; her alarm is sealed true
        and holds nothing; a seat reopens the card; her repeat opens its
        own act and holds it; the card is past the unrendered clock (a row
        write, FIXTURE); one beat of the worker sweeps it to the on-call
        and delivers the page to the fake wire at the on-call's endpoint;
        her page says a named human holds her contest; the export verifies
        GREEN in the published verifier with her two acts and the reopen in
        order.

        Red on the base at the repeat's own appeal (it folds)."""
        from packages.spine import appeal, page_delivery
        from packages.spine.tests import test_page_delivery as pd
        sign, ca_path = self._authority()
        self._sign_in()
        roster = self.client.put("/api/console/oncall/roster", json={
            "primary_ref": ONCALL, "primary_endpoint": EP_ONCALL})
        self.client.cookies.clear()
        self.assertEqual(roster.status_code, 200, roster.text)

        tag = uuid.uuid4().hex[:12]
        filed = self.client.post("/api/reports", json={
            "reporter_ref": f"report-{tag}@example.edu",
            "content_text": f"The fictional {tag} hall light is out."})
        self.assertEqual(filed.status_code, 200, filed.text)
        report = filed.json()
        card, receipt, alarm = report["card_id"], report["receipt"], _alarm(tag)
        closed = self._seat(f"/api/console/cards/{card}/not-campus",
                            {"reason": "Fictional: not this campus."})
        self.assertEqual(closed.status_code, 200, closed.text)
        first = self.client.post("/api/reports", json={
            "content_text": alarm, "appeal": {"receipt": receipt}}).json()
        self.assertTrue(first["emergency_redirect"])
        self.assertEqual(self._card(card), ("none", "closed_not_campus"))
        reopened = self._seat(f"/api/console/cards/{card}/reopen",
                              {"reason": "Fictional: it was ours after all."})
        self.assertEqual(reopened.status_code, 200, reopened.text)
        self._burst_live(report["report_id"], alarm)
        again = self.client.post("/api/reports", json={
            "content_text": alarm, "appeal": {"receipt": receipt}})
        self.assertEqual(again.status_code, 200, again.text)
        again = again.json()
        # E-1: her reply
        self.assertNotEqual(again["appeal_id"], first["appeal_id"],
                            "her repeat folded into an act that held nothing")
        self.assertEqual((again["emergency_redirect"], again["words"]),
                         (True, appeal.HELD))
        self.assertEqual(self._card(card),
                         ("engaged", "reopened_for_correction"))

        # E-3: the sweep takes it to a human and the page reaches the pager
        self._rows("UPDATE spine.cards SET created_at = now() - interval "
                   "'3 minutes' WHERE tenant_id = %s AND card_id = %s "
                   "RETURNING card_id", db_util.TENANT, card)
        wire = pd.FakeWire()
        self._beat(wire, sign)
        [(page, kind)] = self._rows(
            "SELECT page_id::text, subject_kind FROM spine.pages WHERE "
            "tenant_id = %s AND card_id = %s", db_util.TENANT, card)
        self.assertEqual(kind, "emergency_handoff")
        reached = [(endpoint, body) for endpoint, body, _ in wire.sent
                   if endpoint == EP_ONCALL]
        self.assertEqual(reached, [(EP_ONCALL, page_delivery.PAGE_BODY
                                    .format(page_id=page))],
                         "the on-call's pager received no page for her card")
        [(owner_phase,)] = self._rows(
            "SELECT phase FROM spine.emergency_handoffs WHERE tenant_id = %s "
            "AND card_id = %s", db_util.TENANT, card)
        self.assertEqual(owner_phase, "manual_required")

        # E-2: her receipt page
        self.client.cookies.clear()
        page_text = self.client.get(f"/r/{receipt}")
        self.assertEqual(page_text.status_code, 200, page_text.text)
        self.assertIn(appeal.HELD, page_text.text)

        # E-4: the export, in the published verifier, in its own process
        quiet = pd.FakeWire()
        self._beat(quiet, sign)   # the chain organ seals the beat's facts
        self.assertEqual([s for s in quiet.sent if s[0] == EP_ONCALL], [],
                         "the on-call was paged twice")
        events = self._stranger(card, ca_path)
        mine = [e for e in events if e["card_id"] == card]
        order = [(e["literal"], e["payload"].get("appeal_id"))
                 for e in mine if e["literal"] in ("appeal.opened",
                                                   "card.reopened")]
        self.assertEqual(order, [("appeal.opened", first["appeal_id"]),
                                 ("card.reopened", None),
                                 ("appeal.opened", again["appeal_id"])])
        for event in mine:
            if event["literal"] == "appeal.opened":
                self.assertEqual(
                    (event["actor_type"], event["actor_ref"],
                     event["payload"]["tripwire"]),
                    ("human", f"reporter-of:{report['report_id']}",
                     {"version": TRIPWIRE_VERSION, "hit": True}))


if __name__ == "__main__":
    unittest.main()
