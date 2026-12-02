"""Issue 690, the cure of mark 39: her identical repeat on a held card is
answered without waiting on the card's row lock.

A member whose report is already held as an emergency sends the same alarm
again. Before this change her repeat first asked for her card's row lock
(`appeal.py`, `open_appeal`'s locked read), so whoever held that row (the
handoff sweep, across its call to the provider) decided when she read her
911 line, and every member at her campus's web door waited behind her. On a
live hold the lock decides nothing for her identical repeat: it folds into
her first alarm either way.

What these tests hold (`open_appeal`, `_fold_on_a_live_hold`):

  * on a card whose overlay is a live hold (the statespec admits no act
    that engages a card from it, on any base: today `engaged` and
    `contact_attempted`), her identical repeat through the web door folds
    with no lock on the card; every other overlay (`none`,
    `handoff_confirmed`) keeps main's locked read: one table over the
    statespec's own `Overlay`, and one over every (overlay, base) for the
    set's computation;
  * an alarm the drain opens takes main's locked read, as on main: the
    drain opens several rows in one transaction, and a fold there without
    the card's lock deadlocked a seat's answer (the attack on this cure,
    round one); every ordered pair of its rows in one pass, against a
    seat's answer and a take-over;
  * where no fold is found, the attempt is rolled back whole (its share
    locks on her appeals and its count of the content key) and main's path
    runs in main's order: no deadlock with a seat's answer or take-over,
    the content key counted once, a new-words alarm on a card a release is
    moving still waited for and her emergency born;
  * an error inside the attempt is raised, as on main;
  * the fold without the card's lock is given only where her appeal ends
    its transaction (`submit_appeal`: an autocommit connection, no
    transaction open): a table over a caller's connection (autocommit or
    not, inside a transaction of its own or not) against a seat's answer
    held between its two locks; and the form on her receipt page folds as
    the JSON door does (round three, the Side-Kick's audit, finding 1);
  * a seat's answer or take-over behind her fold, held past
    `SETTLE_SECONDS`, is refused within the bound as main refuses it,
    nothing written, through both of her web doors; and the bound never
    ends her own alarm (round four, the marks probe's run 4). These hold
    real database locks for real seconds, the bound being PostgreSQL's
    `lock_timeout`;
  * the receiving side: as the application's own role, with the product's
    own beat paused inside the handoff fake's `accept` for her card's
    episode, her repeat and another member's report are both answered while
    the call is in flight; then one episode, one sealed act and one page at
    the fictional pager.

Entries are public: `POST /api/reports` with her receipt and without one,
the console's answer, take-over and release routes as the signed-in
fictional seats, the drain, and the product's own worker beat. A race is
held open by a lock seen waiting or by an injected wait inside the
transaction, never by a sleep. Where no route reaches a state (resolved,
closed unverified, merged, a reopened card's return to its terminal), a
row write builds it and says FIXTURE. Fictional campus and identities only.
"""
import contextlib
import json
import os
import pathlib
import subprocess
import sys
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
from packages.spine.statespec.model import Overlay  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_repeat_alarm_holds as made  # noqa: E402

BOUND = made.BOUND
SEAT, ONCALL = made.SEAT, made.ONCALL
#: the on-call's fictional pager (555-01xx)
EP_PAGER = "+12015550169"
REASON = "The fictional notice was reviewed."


def _waiting(conn):
    """The sessions of this database waiting on a lock, other than `conn`."""
    return conn.execute(
        "SELECT count(*) FROM pg_stat_activity WHERE wait_event_type = "
        "'Lock' AND pid <> pg_backend_pid() AND datname = "
        "current_database()").fetchone()[0]


def _wait_or_done(conn, n, thread):
    """Until `n` sessions wait on a lock, or `thread` has finished. True when
    the waits were observed. Bounded: a failure, never a sleep that passes."""
    deadline = time.monotonic() + BOUND
    while time.monotonic() < deadline:
        if _waiting(conn) >= n:
            return True
        if not thread.is_alive():
            return False
        time.sleep(0.05)
    raise AssertionError("fixture: neither the lock waits nor the end came")


def _deadlocks(conn):
    return conn.execute("SELECT deadlocks FROM pg_stat_database WHERE "
                        "datname = current_database()").fetchone()[0]


def _new_words(tag):
    words = f"There is a fire in the fictional {tag} east annex."
    if not tripwire_hit(words):
        raise AssertionError("fixture: the new words missed the wire")
    return words


class _PauseAfter:
    """An injected wait inside the door's own transaction, AFTER the wrapped
    function's first call returned: `entered` is set and the call waits for
    `go`, still holding whatever that call took. Later calls run straight
    through."""

    def __init__(self, real):
        self.real = real
        self.entered = threading.Event()
        self.go = threading.Event()
        self.calls = 0

    def __call__(self, *args, **kwargs):
        self.calls += 1
        out = self.real(*args, **kwargs)
        if self.calls == 1:
            self.entered.set()
            if not self.go.wait(BOUND):
                raise AssertionError("fixture: the pause was never released")
        return out


class _Raises:
    """The wrapped function's first call raises; later calls run."""

    def __init__(self, real):
        self.real = real
        self.calls = 0

    def __call__(self, *args, **kwargs):
        self.calls += 1
        if self.calls == 1:
            raise RuntimeError("fictional fault inside the fold")
        return self.real(*args, **kwargs)


class AlarmNeverWaitsOnACardLock(unittest.TestCase):
    """The rule, its table, and the races. One class database
    (`start_db`); #669's helpers, borrowed by name so none of its tests
    runs twice."""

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
        cls.client = made._client()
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
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    _rows = made.RepeatAlarmHolds._rows
    _card = made.RepeatAlarmHolds._card
    _appeals = made.RepeatAlarmHolds._appeals
    _state = made.RepeatAlarmHolds._state
    _opened = made.RepeatAlarmHolds._opened
    _opened_on = made.RepeatAlarmHolds._opened_on
    _hit = made.RepeatAlarmHolds._hit
    _report = made.RepeatAlarmHolds._report
    _contest = made.RepeatAlarmHolds._contest
    _burst_live = made.RepeatAlarmHolds._burst_live
    _sign_in = made.RepeatAlarmHolds._sign_in
    _seat = made.RepeatAlarmHolds._seat
    _close = made.RepeatAlarmHolds._close
    _reopen = made.RepeatAlarmHolds._reopen
    _age = made.RepeatAlarmHolds._age
    _release = made.RepeatAlarmHolds._release
    _first_alarm_on_a_closed_card = (
        made.RepeatAlarmHolds._first_alarm_on_a_closed_card)

    # ── helpers ──────────────────────────────────────────────────────────
    def _session(self):
        """Another session of the campus, autocommit, its tenant set."""
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (db_util.TENANT,))
        return conn

    def _client(self):
        client = made._client()
        self.addCleanup(client.close)
        return client

    def _send(self, receipt, words, client):
        """Her contest at the report door; the raw reply."""
        return client.post("/api/reports", json={
            "content_text": words, "appeal": {"receipt": receipt}})

    def _held(self):
        """Her report, and her first alarm, which holds her card."""
        report, tag = self._report()
        alarm = made._alarm(tag)
        first = self._contest(report["receipt"], alarm)
        self.assertEqual(self._card(report["card_id"]), ("engaged",
                                                         "received"),
                         "fixture: her first alarm did not hold her card")
        return report, alarm, first["appeal_id"], tag

    def _attempted(self, card):
        """A named human's own attempt: `engaged` to `contact_attempted`."""
        self._age(card)
        attempted = self._seat(
            f"/api/console/cards/{card}/contact-attempted",
            {"reason": "Fictional: the seat called the fictional member."})
        self.assertEqual(attempted.status_code, 200, attempted.text)
        self.assertEqual(self._card(card)[0], "contact_attempted")

    def _whole(self, report, appeal_id, words):
        """Her reply to a contest of her report, every field: with the
        emergency her contest was born on, or folded into, where there is
        one (issue 1063), and its render capability as the door mints it."""
        from packages.spine import ride_back
        from packages.spine.api import app as app_module
        from packages.spine.api import receipt_door
        whole = {"disposition": "appealed", "card_id": report["card_id"],
                 "report_id": report["report_id"], "appeal_id": appeal_id,
                 "words": words, "mark": ride_back.DRAFT_MARK,
                 "emergency_redirect": True, "safety_line_elevated": False,
                 "receipt": None, "render_token": None}
        born = self._born(appeal_id)
        if born is not None:
            whole["emergency_report"] = {
                "report_id": born["report_id"],
                "render_token": receipt_door.token(
                    db_util.TENANT, born["report_id"],
                    domain=app_module._RENDER_DOMAIN)}
        return whole

    def _born(self, appeal_id):
        """The emergency card her contest was born on, or None."""
        [(born,)] = self._rows("SELECT concerns->'emergency' FROM "
                               "spine.appeals WHERE tenant_id = %s AND "
                               "appeal_id = %s", db_util.TENANT, appeal_id)
        return born

    def _seen(self, report, words):
        """Her content key's count for these words on her receipt."""
        [(seen,)] = self._rows(
            "SELECT seen_count FROM intake_meta.content_keys WHERE "
            "tenant_id = %s AND source_channel = %s AND content_key = %s",
            db_util.TENANT, f"appeal:{report['report_id']}",
            content_key(words))
        return seen

    # ── decision 5: one table over the statespec's `Overlay` ─────────────
    def _engaged_received(self):
        report, alarm, first, _ = self._held()
        return report, alarm, first

    def _engaged_reopened(self):
        report, alarm, first = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        self.assertEqual(self._reopen(report["card_id"]).status_code, 200)
        self._burst_live(report["report_id"], alarm)
        own = self._contest(report["receipt"], alarm)["appeal_id"]
        self.assertNotEqual(own, first, "fixture: the reopened card was "
                            "not held by her repeat")
        return report, alarm, own

    def _attempted_received(self):
        report, alarm, first = self._engaged_received()
        self._attempted(report["card_id"])
        return report, alarm, first

    def _attempted_reopened(self):
        report, alarm, own = self._engaged_reopened()
        self._attempted(report["card_id"])
        return report, alarm, own

    def _confirmed_received(self):
        report, alarm, first = self._engaged_received()
        self._release(report["card_id"])
        return report, alarm, first

    def _confirmed_reopened(self):
        report, alarm, own = self._engaged_reopened()
        self._release(report["card_id"])
        return report, alarm, own

    def _confirmed_closed(self):
        report, alarm, own = self._confirmed_reopened()
        # FIXTURE: a reopened card returns to its terminal by `reterminalize`
        # (`test_repeat_alarm_holds` D4's own row write)
        self._rows("UPDATE spine.cards SET base = prior_terminal, "
                   "prior_terminal = NULL WHERE tenant_id = %s AND "
                   "card_id = %s RETURNING card_id", db_util.TENANT,
                   report["card_id"])
        return report, alarm, own

    def _closed(self, how):
        def build():
            return self._first_alarm_on_a_closed_card(how)
        return build

    def _none_reopened(self):
        report, alarm, first = self._first_alarm_on_a_closed_card(
            "closed_not_campus")
        self.assertEqual(self._reopen(report["card_id"]).status_code, 200)
        return report, alarm, first

    def _table(self):
        """{overlay: (her identical repeat waits for the card's lock,
        {base: (fixture, folds)})}. `folds`: her repeat folds into the
        contest the fixture names; otherwise it opens its own and holds the
        card. Each base is every one this module's fixtures reach for that
        overlay with an earlier true alarm of hers on the card. Not reached:
        a fresh card (`received`) with overlay `none` (her first alarm on
        it holds it) and a terminal base under a live hold (a live hold
        blocks every terminal)."""
        return {
            Overlay.NONE: (True, {
                "closed_not_campus": (self._closed("closed_not_campus"), True),
                "closed_unverified": (self._closed("closed_unverified"), True),
                "resolved": (self._closed("resolved"), True),
                "merged": (self._closed("merged"), True),
                "reopened_for_correction": (self._none_reopened, False)}),
            Overlay.ENGAGED: (False, {
                "received": (self._engaged_received, True),
                "reopened_for_correction": (self._engaged_reopened, True)}),
            Overlay.CONTACT_ATTEMPTED: (False, {
                "received": (self._attempted_received, True),
                "reopened_for_correction": (self._attempted_reopened, True)}),
            Overlay.HANDOFF_CONFIRMED: (True, {
                "received": (self._confirmed_received, True),
                "reopened_for_correction": (self._confirmed_reopened, True),
                "closed_not_campus": (self._confirmed_closed, True)}),
        }

    def test_T1_one_table_over_every_overlay_lock_and_reply(self):
        """Decision 5. For each value of the statespec's `Overlay` (imported,
        never retyped; a value added later fails here until its row is
        decided) and each base the fixtures reach for it: a second session
        holds her card's row FOR UPDATE (the handoff sweep's own lock,
        `handoff._rows`); her identical repeat (the burst live) comes
        through `POST /api/reports`. The row says whether she waited for
        that lock, and what she is told, her reply asserted whole; and what
        her card and her appeals are after.

        Red on the base (`78fac82c`) at the `engaged` and
        `contact_attempted` rows: her repeat waits for the holder."""
        from packages.spine import appeal
        table = self._table()
        self.assertEqual(set(table), set(Overlay),
                         "a value of the overlay has no decided row")
        for overlay, (waits, bases) in table.items():
            for base, (build, folds) in bases.items():
                with self.subTest(overlay=overlay.value, base=base):
                    report, alarm, into = build()
                    card = report["card_id"]
                    self.assertEqual(self._card(card), (overlay.value, base),
                                     "fixture: the card is not this row's")
                    before = self._appeals(report["report_id"])
                    self._burst_live(report["report_id"], alarm)
                    holder, hers = self._session(), self._client()
                    with holder.transaction():
                        holder.execute(
                            "SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                            "AND card_id = %s FOR UPDATE",
                            (db_util.TENANT, card))
                        th, bh = made._run(lambda: self._send(
                            report["receipt"], alarm, hers))
                        waited = _wait_or_done(self.conn, 1, th)
                        stuck = th.is_alive()
                    reply = made._result(self, th, bh)
                    self.assertEqual(reply.status_code, 200, reply.text)
                    self.assertEqual((waited, stuck), (waits, waits),
                                     "her identical repeat's wait behind "
                                     "the holder of her card's row")
                    after = self._appeals(report["report_id"])
                    if folds:
                        self.assertEqual(after, before)
                        self.assertEqual(reply.json(), self._whole(
                            report, into, appeal.HELD))
                        self.assertEqual(self._card(card),
                                         (overlay.value, base))
                    else:
                        self.assertEqual(after[:-1], before)
                        self.assertEqual(reply.json(), self._whole(
                            report, after[-1], appeal.HELD))
                        self.assertEqual(self._card(card), ("engaged", base))

    # ── decision 3: one judgment, computed from the statespec ────────────
    def test_T2_the_set_is_computed_from_the_statespec_actions(self):
        """Decision 3. The overlays that skip the lock are computed from
        `statespec/model.py`'s actions, never typed: in a fresh process
        whose statespec has no `overlay_reengage` (so nothing engages a
        released card), `handoff_confirmed` joins the set; and with an
        action that engages a card from `contact_attempted`, that value
        leaves it. The production statespec gives the live pair. (No route
        can show this: today's statespec is the only one the product runs.)"""
        probe = (
            "import json, sys\n"
            "from packages.spine.statespec import model\n"
            "real = model.actions\n"
            "mode = sys.argv[1]\n"
            "def actions(*a, **k):\n"
            "    acts = real(*a, **k)\n"
            "    if mode == 'no_reengage':\n"
            "        return [x for x in acts if x.name != 'overlay_reengage']\n"
            "    if mode == 'engage_from_attempted':\n"
            "        return acts + [model.Action(\n"
            "            'fictional_probe', 'probe',\n"
            "            lambda s: s.overlay is model.Overlay.CONTACT_ATTEMPTED,\n"
            "            lambda s: model._set(s, overlay=model.Overlay.ENGAGED),\n"
            "            overlay_axis=True)]\n"
            "    return acts\n"
            "model.actions = actions\n"
            "from packages.spine import appeal\n"
            "print(json.dumps(sorted(appeal._FOLDS_WITHOUT_THE_CARD_LOCK)))\n")
        root = pathlib.Path(__file__).resolve().parents[3]
        seen = {}
        for mode in ("as_is", "no_reengage", "engage_from_attempted"):
            ran = subprocess.run([sys.executable, "-c", probe, mode],
                                 cwd=root, capture_output=True, text=True,
                                 timeout=120)
            self.assertEqual(ran.returncode, 0, ran.stderr)
            seen[mode] = json.loads(ran.stdout.strip().splitlines()[-1])
        self.assertEqual(seen, {
            "as_is": ["contact_attempted", "engaged"],
            "no_reengage": ["contact_attempted", "engaged",
                            "handoff_confirmed"],
            "engage_from_attempted": ["engaged"]})

    def test_T3_an_engaging_act_on_any_one_state_takes_its_overlay_out(self):
        """Decision 1's "for any base", as a table over every value of the
        statespec's `Overlay` and every value of its `Base` (both imported,
        never retyped). For each (overlay, base), a fictional act admitted
        on that one state alone and moving the card to `engaged` is added to
        the statespec's actions: the computed set loses that overlay and
        nothing else; an act that keeps `engaged` engaged changes nothing
        (a fold on a live hold is not a move to it). Read through
        `_overlays_no_act_engages`, the function the set is computed by.
        (The attack on this cure, round one, gap G1: a computation that
        looked at one base passed T2.)"""
        from packages.spine import appeal
        from packages.spine.statespec import model
        real = model.actions()
        as_is = appeal._overlays_no_act_engages()
        self.assertEqual(as_is, appeal._FOLDS_WITHOUT_THE_CARD_LOCK)
        for overlay in model.Overlay:
            for base in model.Base:
                with self.subTest(overlay=overlay.value, base=base.value):
                    probe = model.Action(
                        "fictional_probe", "probe",
                        lambda s, o=overlay, b=base: (s.overlay is o
                                                      and s.base is b),
                        lambda s: model._set(s, overlay=model.Overlay.ENGAGED),
                        overlay_axis=True)
                    with mock.patch.object(appeal, "actions",
                                           lambda: real + [probe]):
                        seen = appeal._overlays_no_act_engages()
                    self.assertEqual(
                        seen, as_is if overlay is model.Overlay.ENGAGED
                        else as_is - {overlay.value})

    # ── her identical repeat racing a seat's answer, both orders ─────────
    def test_R1_her_repeat_racing_the_answer_to_her_first_alarm_answer_first(self):
        """The seat's answer to her first alarm holds that appeal's row,
        uncommitted (`answer_appeal` inside an open transaction), on her
        held card. Her identical repeat is seen waiting (on that appeal's
        row, never on her card's); the answer commits. Her repeat rides no
        closed contest: it opens its own, routed to a named human, its hit
        sealed true; her card stays held; no deadlock. Green on the base."""
        from packages.spine import appeal
        report, alarm, first, _ = self._held()
        self._burst_live(report["report_id"], alarm)
        deadlocks = _deadlocks(self.conn)
        seat, hers = self._session(), self._client()
        with seat.transaction():
            appeal.answer_appeal(seat, tenant_id=db_util.TENANT,
                                 appeal_id=first, by=ONCALL,
                                 outcome="covered", reason=REASON)
            th, bh = made._run(lambda: self._send(report["receipt"], alarm,
                                                  hers))
            waited = _wait_or_done(self.conn, 1, th)
        reply = made._result(self, th, bh)
        self.assertTrue(waited, "fixture: the repeat did not wait")
        self.assertEqual(reply.status_code, 200, reply.text)
        [_, own] = self._appeals(report["report_id"])
        self.assertEqual(reply.json(), self._whole(report, own, appeal.HELD))
        self.assertEqual((self._state(first), self._state(own)),
                         ("answered", "routed"))
        self.assertEqual(self._hit(own),
                         {"version": TRIPWIRE_VERSION, "hit": True})
        self.assertEqual(self._card(report["card_id"]),
                         ("engaged", "received"))
        self.assertEqual(_deadlocks(self.conn), deadlocks)

    def test_R2_her_repeat_racing_the_answer_to_her_first_alarm_repeat_first(self):
        """Her identical repeat is paused inside its fold, having read her
        open appeals under the share lock (an injected wait in
        `_recorded_appeal_hit`); the seat's answer route to her first alarm
        is started and seen waiting, her first alarm still open; she is
        released. She folds into her first alarm (open when decided), the
        answer then closes it; no deadlock. Green on the base."""
        from packages.spine import appeal
        report, alarm, first, _ = self._held()
        self._burst_live(report["report_id"], alarm)
        deadlocks = _deadlocks(self.conn)
        pause = made._Pause(appeal._recorded_appeal_hit)
        hers, seat = self._client(), self._client()
        with mock.patch.object(appeal, "_recorded_appeal_hit", pause):
            th, bh = made._run(lambda: self._send(report["receipt"], alarm,
                                                  hers))
            self.assertTrue(pause.entered.wait(BOUND),
                            "fixture: the repeat never reached its fold")
            ts, bs = made._run(lambda: self._seat(
                f"/api/console/appeals/{first}/answer",
                {"outcome": "covered", "reason": REASON}, seat, ONCALL))
            waited = _wait_or_done(self.conn, 1, ts)
            held_back = (ts.is_alive(), self._state(first))
            pause.go.set()
            reply, answered = (made._result(self, th, bh),
                               made._result(self, ts, bs))
        self.assertEqual((waited, held_back), (True, (True, "routed")),
                         "the answer did not wait behind her deciding fold")
        self.assertEqual((reply.status_code, answered.status_code),
                         (200, 200), (reply.text, answered.text))
        self.assertEqual(reply.json(), self._whole(report, first,
                                                   appeal.HELD))
        self.assertEqual(self._appeals(report["report_id"]), [first])
        self.assertEqual(self._state(first), "answered")
        self.assertEqual(_deadlocks(self.conn), deadlocks)

    # ── the rolled-back attempt: no deadlock, the key counted once ───────
    def _open_calm_and_answered_alarm(self):
        """Her held card; her first alarm answered (committed); then a calm
        contest of hers, open and routed. Her identical repeat finds no
        fold: the attempt locks her calm contest's row (her open appeals)
        and folds nothing."""
        report, alarm, first, tag = self._held()
        answered = self._seat(f"/api/console/appeals/{first}/answer",
                              {"outcome": "covered", "reason": REASON},
                              handle=ONCALL)
        self.assertEqual(answered.status_code, 200, answered.text)
        calm = self._contest(report["receipt"], made._calm(tag))["appeal_id"]
        self.assertEqual(self._state(calm), "routed")
        self._burst_live(report["report_id"], alarm)
        return report, alarm, first, calm

    def _holder_of(self, appeal_id):
        """The seat her contest is routed to (the on-call answered her first
        alarm, so she contests the on-call: `_route` skips it)."""
        [(seat,)] = self._rows("SELECT routed_to FROM spine.appeals WHERE "
                               "tenant_id = %s AND appeal_id = %s",
                               db_util.TENANT, appeal_id)
        self.assertNotIn(seat, (None, ONCALL))
        return seat

    def test_R3_a_repeat_that_finds_no_fold_never_deadlocks_with_an_answer(self):
        """Her repeat finds no fold on her held card and is paused right
        after the attempt (an injected wait after `_same_words`' first call,
        inside the attempt's savepoint). The seat's answer to her open calm
        contest is started: it holds her card FOR SHARE and asks for that
        contest's row. She is released: the attempt is rolled back whole, so
        the answer has the contest, commits, and her locked read then has
        her card. Both answered, the database's deadlock count unchanged;
        her repeat opens its own contest, routed, her card still held.
        Green on the base (there the locked read comes first); red when the
        attempt keeps its share locks."""
        from packages.spine import appeal
        report, alarm, first, calm = self._open_calm_and_answered_alarm()
        holder = self._holder_of(calm)
        deadlocks = _deadlocks(self.conn)
        pause = _PauseAfter(appeal._same_words)
        hers, seat = self._client(), self._client()
        with mock.patch.object(appeal, "_same_words", pause):
            th, bh = made._run(lambda: self._send(report["receipt"], alarm,
                                                  hers))
            self.assertTrue(pause.entered.wait(BOUND),
                            "fixture: the repeat never reached its attempt")
            ts, bs = made._run(lambda: self._seat(
                f"/api/console/appeals/{calm}/answer",
                {"outcome": "covered", "reason": REASON}, seat, holder))
            waited = _wait_or_done(self.conn, 1, ts)
            pause.go.set()
            reply, answered = (made._result(self, th, bh),
                               made._result(self, ts, bs))
        self.assertTrue(waited, "fixture: the answer did not meet her lock")
        self.assertEqual((reply.status_code, answered.status_code),
                         (200, 200), (reply.text, answered.text))
        self.assertEqual(_deadlocks(self.conn), deadlocks,
                         "her repeat and the seat's answer deadlocked")
        [_, _, own] = self._appeals(report["report_id"])
        self.assertEqual(reply.json(), self._whole(report, own, appeal.HELD))
        self.assertEqual((self._state(first), self._state(calm),
                          self._state(own)),
                         ("answered", "answered", "routed"))
        self.assertEqual(self._card(report["card_id"]),
                         ("engaged", "received"))

    def test_R4_a_repeat_that_finds_no_fold_never_deadlocks_with_a_take_over(self):
        """R3 with another seat's take-over of her open calm contest (it
        holds her card FOR SHARE, then asks for the contest's row)."""
        from packages.spine import appeal
        report, alarm, first, calm = self._open_calm_and_answered_alarm()
        self.assertNotEqual(self._holder_of(calm), SEAT)
        deadlocks = _deadlocks(self.conn)
        pause = _PauseAfter(appeal._same_words)
        hers, seat = self._client(), self._client()
        with mock.patch.object(appeal, "_same_words", pause):
            th, bh = made._run(lambda: self._send(report["receipt"], alarm,
                                                  hers))
            self.assertTrue(pause.entered.wait(BOUND),
                            "fixture: the repeat never reached its attempt")
            ts, bs = made._run(lambda: self._seat(
                f"/api/console/appeals/{calm}/take-over",
                {"reason": "Fictional: the on-call is away."}, seat))
            waited = _wait_or_done(self.conn, 1, ts)
            pause.go.set()
            reply, taken = (made._result(self, th, bh),
                            made._result(self, ts, bs))
        self.assertTrue(waited, "fixture: the take-over did not meet her "
                        "lock")
        self.assertEqual((reply.status_code, taken.status_code),
                         (200, 200), (reply.text, taken.text))
        self.assertEqual(_deadlocks(self.conn), deadlocks,
                         "her repeat and the take-over deadlocked")
        [_, _, own] = self._appeals(report["report_id"])
        self.assertEqual(reply.json(), self._whole(report, own, appeal.HELD))
        self.assertEqual(self._card(report["card_id"]),
                         ("engaged", "received"))

    def test_R5_the_content_key_counts_her_repeat_once(self):
        """Her repeat finds no fold on her held card (R3's state): the
        attempt's count of her content key is rolled back with it, so the
        key counts this alarm once. Red when the attempt is not rolled
        back."""
        from packages.spine import appeal
        report, alarm, first, calm = self._open_calm_and_answered_alarm()
        seen = self._seen(report, alarm)
        reply = self._send(report["receipt"], alarm, self.client)
        self.assertEqual(reply.status_code, 200, reply.text)
        [_, _, own] = self._appeals(report["report_id"])
        self.assertEqual(reply.json(), self._whole(report, own, appeal.HELD))
        self.assertEqual(self._seen(report, alarm), seen + 1,
                         "her one repeat was counted other than once")
        # and a fold counts once too
        again = self._send(report["receipt"], alarm, self.client)
        self.assertEqual(again.json(), self._whole(report, own, appeal.HELD))
        self.assertEqual(self._seen(report, alarm), seen + 2)

    def test_R6_an_error_inside_the_attempt_is_raised(self):
        """A fault inside her repeat's fold on a held card (the first call
        of `_recorded_appeal_hit` raises) is raised at the door, as on
        main, never turned into main's path: nothing is written, her key's
        count unchanged. Her next repeat folds."""
        from packages.spine import appeal
        report, alarm, first, _ = self._held()
        self._burst_live(report["report_id"], alarm)
        seen, opened = self._seen(report, alarm), self._opened_on(
            report["card_id"])
        with mock.patch.object(appeal, "_recorded_appeal_hit",
                               _Raises(appeal._recorded_appeal_hit)):
            with self.assertRaisesRegex(RuntimeError, "fictional fault"):
                self._send(report["receipt"], alarm, self.client)
        self.assertEqual((self._appeals(report["report_id"]),
                          self._seen(report, alarm),
                          self._opened_on(report["card_id"]),
                          self._card(report["card_id"])),
                         ([first], seen, opened, ("engaged", "received")))
        again = self._send(report["receipt"], alarm, self.client)
        self.assertEqual(again.json(), self._whole(report, first,
                                                   appeal.HELD))

    # ── a NEW-words alarm on a held card racing an answer, a take-over ───
    def _new_alarm_races(self, act, first_in):
        """Her held card; a NEW-words alarm of hers races `act` (an answer
        or a take-over of her first alarm). `first_in`: 'act' holds its
        locks uncommitted first (the function inside an open transaction);
        'alarm' pauses her after her locked read (an injected wait in
        `_route`) and starts the act's route. Returns the replies."""
        from packages.spine import appeal
        report, alarm, first, tag = self._held()
        words = _new_words(tag)
        deadlocks = _deadlocks(self.conn)
        hers = self._client()
        if first_in == "act":
            seat = self._session()
            with seat.transaction():
                if act == "answer":
                    appeal.answer_appeal(seat, tenant_id=db_util.TENANT,
                                         appeal_id=first, by=ONCALL,
                                         outcome="covered", reason=REASON)
                else:
                    appeal.take_over_appeal(
                        seat, tenant_id=db_util.TENANT, appeal_id=first,
                        by=SEAT, reason="Fictional: the on-call is away.")
                th, bh = made._run(lambda: self._send(report["receipt"],
                                                      words, hers))
                waited = _wait_or_done(self.conn, 1, th)
            reply, seat_reply = made._result(self, th, bh), None
        else:
            pause = made._Pause(appeal._route)
            other = self._client()
            with mock.patch.object(appeal, "_route", pause):
                th, bh = made._run(lambda: self._send(report["receipt"],
                                                      words, hers))
                self.assertTrue(pause.entered.wait(BOUND),
                                "fixture: her alarm never reached `_route`")
                if act == "answer":
                    ts, bs = made._run(lambda: self._seat(
                        f"/api/console/appeals/{first}/answer",
                        {"outcome": "covered", "reason": REASON}, other,
                        ONCALL))
                else:
                    ts, bs = made._run(lambda: self._seat(
                        f"/api/console/appeals/{first}/take-over",
                        {"reason": "Fictional: the on-call is away."},
                        other))
                waited = _wait_or_done(self.conn, 1, ts)
                pause.go.set()
                reply, seat_reply = (made._result(self, th, bh),
                                     made._result(self, ts, bs))
            self.assertEqual(seat_reply.status_code, 200, seat_reply.text)
        self.assertTrue(waited, "fixture: the race was not held open")
        self.assertEqual(reply.status_code, 200, reply.text)
        self.assertEqual(_deadlocks(self.conn), deadlocks,
                         "her new alarm and the seat's act deadlocked")
        [_, own] = self._appeals(report["report_id"])
        self.assertEqual(reply.json(), self._whole(report, own, appeal.HELD))
        self.assertEqual(self._hit(own),
                         {"version": TRIPWIRE_VERSION, "hit": True})
        self.assertEqual(self._card(report["card_id"]),
                         ("engaged", "received"))

    def test_R7_a_new_alarm_racing_an_answer_answer_first(self):
        """Green on the base: what stays."""
        self._new_alarm_races("answer", "act")

    def test_R8_a_new_alarm_racing_an_answer_alarm_first(self):
        """Green on the base: what stays."""
        self._new_alarm_races("answer", "alarm")

    def test_R9_a_new_alarm_racing_a_take_over_take_over_first(self):
        """Green on the base: what stays."""
        self._new_alarm_races("take_over", "act")

    def test_R10_a_new_alarm_racing_a_take_over_alarm_first(self):
        """Green on the base: what stays."""
        self._new_alarm_races("take_over", "alarm")

    # ── the release in flight: `contact_attempted` to `handoff_confirmed` ─
    def _release_in_flight(self, seat, card):
        from packages.spine.triage.release import confirm_handoff
        confirm_handoff(seat, tenant_id=db_util.TENANT, card_id=card,
                        actor_ref=SEAT,
                        reason="Fictional: the member reached the line.")

    def test_R11_a_new_alarm_racing_a_release_in_flight_is_born(self):
        """Her card's hold is being released (the confirmation holds her
        card's row, uncommitted). Her NEW-words alarm is seen waiting for it
        (main's locked read), and once it commits her card cannot be held
        and no hold is live, so her emergency is born as its own emergency
        card (issue 1063), her reply naming it. Green on the base; red when
        the unlocked read of a live hold decides her path."""
        from packages.spine import appeal
        report, alarm, first, tag = self._held()
        self._attempted(report["card_id"])
        words = _new_words(tag)
        seat, hers = self._session(), self._client()
        with seat.transaction():
            self._release_in_flight(seat, report["card_id"])
            th, bh = made._run(lambda: self._send(report["receipt"], words,
                                                  hers))
            waited = _wait_or_done(self.conn, 1, th)
        reply = made._result(self, th, bh)
        self.assertTrue(waited, "her new alarm did not wait for the release")
        self.assertEqual(reply.status_code, 200, reply.text)
        [_, own] = self._appeals(report["report_id"])
        born = self._born(own)
        self.assertIsNotNone(born, "her emergency was not born")
        whole = self._whole(report, own, appeal.HELD)
        self.assertTrue(whole["emergency_report"]["render_token"])
        self.assertEqual(reply.json(), whole)
        self.assertEqual(self._card(born["card_id"]), ("engaged",
                                                       "received"))
        self.assertEqual(self._card(report["card_id"]),
                         ("handoff_confirmed", "received"))

    def test_R12_her_repeat_racing_the_release_release_first(self):
        """The confirmation holds her card's row, uncommitted. Her identical
        repeat is answered without waiting for it, folded into her first
        alarm; then the release commits. One outcome, told truly: on the
        base she waits for the release and then folds the same way.
        Red on the base at the wait."""
        from packages.spine import appeal
        report, alarm, first, _ = self._held()
        self._attempted(report["card_id"])
        self._burst_live(report["report_id"], alarm)
        seat, hers = self._session(), self._client()
        with seat.transaction():
            self._release_in_flight(seat, report["card_id"])
            th, bh = made._run(lambda: self._send(report["receipt"], alarm,
                                                  hers))
            waited = _wait_or_done(self.conn, 1, th)
            stuck = th.is_alive()
        reply = made._result(self, th, bh)
        self.assertEqual((waited, stuck), (False, False),
                         "her repeat waited for the release's row lock")
        self.assertEqual(reply.json(), self._whole(report, first,
                                                   appeal.HELD))
        self.assertEqual(self._appeals(report["report_id"]), [first])
        self.assertEqual(self._card(report["card_id"]),
                         ("handoff_confirmed", "received"))

    def test_R13_her_repeat_racing_the_release_repeat_first(self):
        """Her identical repeat is paused inside its fold (an injected wait
        in `_recorded_appeal_hit`); the seat's confirmation route runs and
        commits without waiting on her; she is released and folds into her
        first alarm. One outcome, the same as R12. Red on the base, where
        her repeat holds the card's row and the release waits on her."""
        from packages.spine import appeal
        report, alarm, first, _ = self._held()
        self._attempted(report["card_id"])
        self._burst_live(report["report_id"], alarm)
        pause = made._Pause(appeal._recorded_appeal_hit)
        hers, seat = self._client(), self._client()
        with mock.patch.object(appeal, "_recorded_appeal_hit", pause):
            th, bh = made._run(lambda: self._send(report["receipt"], alarm,
                                                  hers))
            self.assertTrue(pause.entered.wait(BOUND),
                            "fixture: the repeat never reached its fold")
            ts, bs = made._run(lambda: self._seat(
                f"/api/console/cards/{report['card_id']}/handoff-confirmed",
                {"reason": "Fictional: the member reached the line."}, seat))
            waited = _wait_or_done(self.conn, 1, ts)
            pause.go.set()
            reply, confirmed = (made._result(self, th, bh),
                                made._result(self, ts, bs))
        self.assertFalse(waited, "the release waited on her repeat")
        self.assertEqual(confirmed.status_code, 200, confirmed.text)
        self.assertEqual(reply.json(), self._whole(report, first,
                                                   appeal.HELD))
        self.assertEqual(self._appeals(report["report_id"]), [first])
        self.assertEqual(self._card(report["card_id"]),
                         ("handoff_confirmed", "received"))

    def test_R14_her_repeat_while_the_seal_is_in_flight(self):
        """A named human's attempt (`engaged` to `contact_attempted`) holds
        her card's row, uncommitted. Her identical repeat is answered
        without waiting, folded; the attempt then commits. Red on the base
        at the wait."""
        from packages.spine import appeal
        from packages.spine.triage.release import record_contact_attempt
        report, alarm, first, _ = self._held()
        self._age(report["card_id"])
        self._burst_live(report["report_id"], alarm)
        seat, hers = self._session(), self._client()
        with seat.transaction():
            record_contact_attempt(
                seat, tenant_id=db_util.TENANT, card_id=report["card_id"],
                actor_ref=SEAT,
                reason="Fictional: the seat called the fictional member.")
            th, bh = made._run(lambda: self._send(report["receipt"], alarm,
                                                  hers))
            waited = _wait_or_done(self.conn, 1, th)
            stuck = th.is_alive()
        reply = made._result(self, th, bh)
        self.assertEqual((waited, stuck), (False, False),
                         "her repeat waited for the seal's row lock")
        self.assertEqual(reply.json(), self._whole(report, first,
                                                   appeal.HELD))
        self.assertEqual(self._card(report["card_id"]),
                         ("contact_attempted", "received"))

    def test_R15_two_identical_repeats_at_once_on_a_held_card(self):
        """The first repeat is paused inside its fold; the second is seen
        waiting on the campus's appeal lock; the first is released. Both
        fold into her first alarm: one contest, one act, her card held
        once."""
        from packages.spine import appeal
        report, alarm, first, _ = self._held()
        self._burst_live(report["report_id"], alarm)
        opened = self._opened_on(report["card_id"])
        pause = made._Pause(appeal._recorded_appeal_hit)
        one, two = self._client(), self._client()
        with mock.patch.object(appeal, "_recorded_appeal_hit", pause):
            t1, b1 = made._run(lambda: self._send(report["receipt"], alarm,
                                                  one))
            self.assertTrue(pause.entered.wait(BOUND),
                            "fixture: the repeat never reached its fold")
            t2, b2 = made._run(lambda: self._send(report["receipt"], alarm,
                                                  two))
            waited = _wait_or_done(self.conn, 1, t2)
            pause.go.set()
            r1, r2 = made._result(self, t1, b1), made._result(self, t2, b2)
        self.assertTrue(waited, "fixture: the two were not held at once")
        whole = self._whole(report, first, appeal.HELD)
        self.assertEqual((r1.json(), r2.json()), (whole, whole))
        self.assertEqual(self._appeals(report["report_id"]), [first])
        self.assertEqual(self._opened_on(report["card_id"]), opened)
        self.assertEqual(self._card(report["card_id"]),
                         ("engaged", "received"))

    def test_R16_a_queued_repeat_is_opened_by_the_drain_under_main_s_locked_read(self):
        """Past the web door's cap her identical repeat on her held card is
        queued (911, no appeal). A second session holds her card's row FOR
        UPDATE; the drain opens her queued repeat inside its own
        transaction and waits for that holder, as on main (a drain may open
        several rows in one transaction, so its fold takes her card's lock
        first: `_fold_on_a_live_hold`'s lock order; the attack on this
        cure, round one). Once the holder lets go: folded into her first
        alarm, one emergency, no new act. Green on the base; red when the
        drain folds without her card's lock.
        (Round one claimed the drain folded without waiting; the attack
        showed that fold deadlocks a seat's answer in the arriving member's
        own drain, so the claim is withdrawn.)"""
        report, alarm, first, _ = self._held()
        self._burst_live(report["report_id"], alarm)
        opened = self._opened_on(report["card_id"])
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 1}):
            queued = self._contest(report["receipt"], alarm)
        self.assertEqual(queued, {"disposition": "queued",
                                  "emergency_redirect": True,
                                  "safety_line_elevated": False,
                                  "card_id": None, "report_id": None,
                                  "appeal_id": None, "words": None,
                                  "mark": None, "receipt": None,
                                  "render_token": None})
        drainer, holder = self._session(), self._session()
        with holder.transaction():
            holder.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                           "AND card_id = %s FOR UPDATE",
                           (db_util.TENANT, report["card_id"]))
            td, bd = made._run(lambda: damper.drain_overflow(
                drainer, tenant_id=db_util.TENANT,
                source_channel="member_web", limit=1))
            waited = _wait_or_done(self.conn, 1, td)
            stuck = td.is_alive()
        [drained] = made._result(self, td, bd)
        self.assertEqual((waited, stuck), (True, True),
                         "the drain folded her repeat without her card's "
                         "row lock")
        self.assertEqual((drained.get("appeal_id"), drained.get("collapsed")),
                         (first, True), drained)
        self.assertEqual(self._appeals(report["report_id"]), [first])
        self.assertEqual(self._opened_on(report["card_id"]), opened)
        self.assertEqual(self._card(report["card_id"]),
                         ("engaged", "received"))

    def test_R18_her_own_card_alone_decides_whether_she_waits(self):
        """On a campus of its own whose only cards are a held card (her
        first report's), a closed card that cannot hold (her second
        report's) and the emergency card her alarm on the closed one was
        born on: a second session holds the card her repeat names. Her
        repeat on the held card is answered without waiting; her repeat on
        the closed card waits, as on main. Whichever card another campus or
        another card would lend its overlay, one of the two is wrong."""
        tenant = str(uuid.uuid4())
        self._rows("INSERT INTO spine.tenants (tenant_id, slug, "
                   "display_name, synthetic) VALUES (%s, %s, 'Fictional "
                   "Two Card Campus', true) RETURNING tenant_id", tenant,
                   "two-cards-" + tenant[:8])
        home = db_util.TENANT
        self.addCleanup(self.conn.execute,
                        "SELECT set_config('app.tenant_id', %s, false)",
                        (home,))
        with mock.patch.object(db_util, "TENANT", tenant), \
                mock.patch.dict(os.environ, {"SPINE_TENANT_ID": tenant}):
            self.conn.execute("SELECT set_config('app.tenant_id', %s, "
                              "false)", (tenant,))
            live, tag = self._report()
            live_alarm = made._alarm(tag)
            self._contest(live["receipt"], live_alarm)
            closed, other = self._report()
            closed_alarm = made._alarm(other)
            self._close(closed["card_id"], "closed_unverified")
            self._contest(closed["receipt"], closed_alarm)
            cards = self._rows("SELECT overlay, base FROM spine.cards WHERE "
                               "tenant_id = %s ORDER BY overlay, base",
                               tenant)
            self.assertEqual(cards, [("engaged", "received"),
                                     ("engaged", "received"),
                                     ("none", "closed_unverified")],
                             "fixture: the campus's cards")
            seen = {}
            for name, report, alarm in (("held", live, live_alarm),
                                        ("closed", closed, closed_alarm)):
                self._burst_live(report["report_id"], alarm)
                holder, hers = self._session(), self._client()
                holder.execute("SELECT set_config('app.tenant_id', %s, "
                               "false)", (tenant,))
                with holder.transaction():
                    holder.execute(
                        "SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s FOR UPDATE",
                        (tenant, report["card_id"]))
                    th, bh = made._run(lambda: self._send(
                        report["receipt"], alarm, hers))
                    seen[name] = _wait_or_done(self.conn, 1, th)
                self.assertEqual(made._result(self, th, bh).status_code, 200)
        self.assertEqual(seen, {"held": False, "closed": True},
                         "her repeat's wait was decided by a card that is "
                         "not hers")

    def test_R19_her_fold_is_decided_under_the_campus_lock(self):
        """Her identical repeat on her held card comes through `POST
        /api/reports` while another member's contest is deciding at the
        campus (a calm contest of that member's own report, paused inside
        its transaction, in `_route`, holding the campus's appeal lock and
        not the web door's). Her fold waits for that lock (one decision at a
        time, as on main) and then folds into her first alarm, her reply
        whole: the attempt runs after the campus's lock, never before it.
        Green on the base. (Round one drove this through the drain; the
        drain now takes main's locked read, so the door drives it.)"""
        from packages.spine import appeal
        report, alarm, first, _ = self._held()
        theirs, tag = self._report()
        self._burst_live(report["report_id"], alarm)
        pause = made._Pause(appeal._route)
        hers, other = self._client(), self._client()
        with mock.patch.object(appeal, "_route", pause):
            to, bo = made._run(lambda: self._send(theirs["receipt"],
                                                  made._calm(tag), other))
            self.assertTrue(pause.entered.wait(BOUND),
                            "fixture: the other contest never reached "
                            "`_route`")
            th, bh = made._run(lambda: self._send(report["receipt"], alarm,
                                                  hers))
            waited = _wait_or_done(self.conn, 1, th)
            pause.go.set()
            reply = made._result(self, th, bh)
            filed = made._result(self, to, bo)
        self.assertTrue(waited, "her fold was decided without the campus's "
                        "lock, beside another member's decision")
        self.assertEqual(filed.status_code, 200, filed.text)
        self.assertEqual(reply.status_code, 200, reply.text)
        self.assertEqual(reply.json(), self._whole(report, first,
                                                   appeal.HELD))
        self.assertEqual(self._appeals(report["report_id"]), [first])

    # ── the drain's one transaction: every ordered pair of its rows ──────
    def test_R20_the_drain_s_one_pass_never_deadlocks_with_a_seat_on_her_card(self):
        """The attack on this cure, round one, as a family. The web door's
        drain opens up to three queued rows in the arriving member's ONE
        transaction (`damper._drain_locked`), so what one row locks is held
        while the next runs. For each act of a seat that holds her card and
        then asks for her contest's row (`answer_appeal`, `take_over_appeal`:
        `_hold_cards`, then `_locked`) and each of two orders of three
        queued rows (her identical repeat F, her new-words alarm N, a third
        member's emergency report R: F-N-R and R-N-F, together every
        ordered pair of two different rows in one pass), the seat's act on
        her first alarm is held by an injected wait between its two locks;
        another member's emergency report at the web door then drains the
        three rows and is seen waiting; the act is let go. Each pass: the
        other member admitted with 911, the seat's act answered, the
        database's deadlock count unchanged, the three rows landed, and her
        contests as main makes them (after an answer her repeat opens its
        own; after a take-over it folds into her first alarm). Green on the
        base; red when the drain folds her repeat without her card's
        lock."""
        from packages.spine import appeal
        acts = {
            "answer": (lambda first, seat: self._seat(
                f"/api/console/appeals/{first}/answer",
                {"outcome": "covered", "reason": REASON}, seat, ONCALL),
                "answered", 3),
            "take_over": (lambda first, seat: self._seat(
                f"/api/console/appeals/{first}/take-over",
                {"reason": "Fictional: the on-call is away."}, seat),
                "routed", 2)}
        for act, (run, state, contests) in acts.items():
            for order in ("FNR", "RNF"):
                with self.subTest(act=act, order=order):
                    report, alarm, first, tag = self._held()
                    self._burst_live(report["report_id"], alarm)
                    words = {"F": alarm, "N": _new_words(tag),
                             "R": f"There is a fire in the fictional {tag} "
                                  "north stair."}
                    self.assertTrue(tripwire_hit(words["R"]))
                    with mock.patch.dict(damper.ADMISSION,
                                         {"unverified_per_window": 1}):
                        for row in order:
                            queued = (self._contest(report["receipt"],
                                                    words[row])
                                      if row != "R" else self.client.post(
                                          "/api/reports", json={
                                              "reporter_ref":
                                                  f"third-{tag}@example.edu",
                                              "content_text": words["R"]}
                                      ).json())
                            self.assertEqual(queued["disposition"], "queued",
                                             f"fixture: row {row} was not "
                                             "queued")
                    rows = self._rows(
                        "SELECT overflow_id, payload->>'content_text' FROM "
                        "spine.intake_overflow WHERE tenant_id = %s AND "
                        "source_channel = 'member_web' AND "
                        "drained_at IS NULL ORDER BY enqueued_at",
                        db_util.TENANT)
                    self.assertEqual([w for _, w in rows],
                                     [words[row] for row in order],
                                     "fixture: the queue holds other rows")
                    deadlocks = _deadlocks(self.conn)
                    pause = made._Pause(appeal._locked)
                    seat, other = self._client(), self._client()
                    with mock.patch.object(appeal, "_locked", pause):
                        ts, bs = made._run(lambda: run(first, seat))
                        self.assertTrue(pause.entered.wait(BOUND),
                                        "fixture: the act never reached "
                                        "its appeal lock")
                        to, bo = made._run(lambda: other.post(
                            "/api/reports", json={
                                "reporter_ref":
                                    f"other-{tag}@example.edu",
                                "content_text": f"There is smoke in the "
                                                f"fictional {tag} lab."}))
                        waited = _wait_or_done(self.conn, 1, to)
                        pause.go.set()
                        filed, acted = (made._result(self, to, bo),
                                        made._result(self, ts, bs))
                    self.assertTrue(waited, "fixture: the drain did not meet "
                                    "the seat's act")
                    self.assertEqual(
                        (filed.status_code, acted.status_code,
                         _deadlocks(self.conn) - deadlocks),
                        (200, 200, 0),
                        f"{filed.text[:120]!r} {acted.text[:120]!r}")
                    self.assertEqual((filed.json()["disposition"],
                                      filed.json()["emergency_redirect"]),
                                     ("admitted", True), filed.text)
                    self.assertEqual(self._rows(
                        "SELECT count(*) FROM spine.intake_overflow WHERE "
                        "tenant_id = %s AND overflow_id = ANY(%s) AND "
                        "drained_at IS NOT NULL", db_util.TENANT,
                        [i for i, _ in rows]), [(3,)],
                        "the drain did not land its three rows")
                    self.assertEqual(self._state(first), state)
                    self.assertEqual(len(self._appeals(report["report_id"])),
                                     contests)
                    self.assertEqual(self._card(report["card_id"]),
                                     ("engaged", "received"))

    def test_R17_a_bad_or_foreign_receipt_is_refused_before_any_lock(self):
        """A second session holds her card's row and both campus locks (the
        appeal lock and the web door's). A receipt this campus's key did not
        sign, and another fictional campus's receipt, are each refused at
        once with the receipt door's own page, nothing written. Green on
        the base."""
        from packages.spine.api import receipt_door
        report, alarm, first, _ = self._held()
        self._rows("INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                   "synthetic) VALUES (%s, 'never-waits-other', "
                   "'Fictional Other Campus', true) ON CONFLICT DO NOTHING "
                   "RETURNING tenant_id", made.OTHER)
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": made.OTHER}):
            theirs, _ = self._report()
        before = self._rows(
            "SELECT (SELECT count(*) FROM spine.appeals), (SELECT count(*) "
            "FROM spine.event_staging), (SELECT count(*) FROM "
            "intake_meta.content_keys)")
        holder = self._session()
        for receipt in ("A" * 43, theirs["receipt"]):
            with self.subTest(receipt=receipt[:4]):
                hers = self._client()
                with holder.transaction():
                    for lock in ("appeal", "member_web"):
                        holder.execute(
                            "SELECT pg_advisory_xact_lock(hashtext(%s))",
                            (f"{db_util.TENANT}:{lock}",))
                    holder.execute(
                        "SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s FOR UPDATE",
                        (db_util.TENANT, report["card_id"]))
                    th, bh = made._run(lambda: self._send(receipt, alarm,
                                                          hers))
                    waited = _wait_or_done(self.conn, 1, th)
                refused = made._result(self, th, bh)
                self.assertFalse(waited, "a refusal waited on a lock")
                self.assertEqual(
                    (refused.status_code, refused.text),
                    (404, receipt_door.refused_page()))
        self.assertEqual(self._rows(
            "SELECT (SELECT count(*) FROM spine.appeals), (SELECT count(*) "
            "FROM spine.event_staging), (SELECT count(*) FROM "
            "intake_meta.content_keys)"), before)

    def test_R21_the_door_s_fold_on_a_live_hold_returns_what_main_s_fold_returns(self):
        """Decision 1: "if it folds, return exactly as today". The web
        door's own function (`submit_appeal`, as `POST /api/reports` calls
        it) folds her identical repeat on her held card while a second
        session holds the card's row FOR UPDATE; what it returns is main's
        fold, every field: her first contest's ids, the seat that holds it,
        `collapsed` true, and the emergency it was born on (none here). The
        JSON reply does not carry `collapsed` for an anchored contest, so
        this witness reads the function. (The attack on this cure, round
        one, break A05: a fold returned with `collapsed` false survived the
        module once the drain took main's path.) Red on the base at the
        wait."""
        from packages.spine import appeal
        from packages.spine.api import app as app_module
        report, alarm, first, _ = self._held()
        self._burst_live(report["report_id"], alarm)
        [(routed_to,)] = self._rows(
            "SELECT routed_to FROM spine.appeals WHERE tenant_id = %s AND "
            "appeal_id = %s", db_util.TENANT, first)
        door, holder = self._session(), self._session()
        with holder.transaction():
            holder.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                           "AND card_id = %s FOR UPDATE",
                           (db_util.TENANT, report["card_id"]))
            td, bd = made._run(lambda: appeal.submit_appeal(
                door, tenant_id=db_util.TENANT, by=None, words=alarm,
                provenance=app_module._server_provenance(),
                receipt=report["receipt"]))
            waited = _wait_or_done(self.conn, 1, td)
        out = made._result(self, td, bd)
        self.assertFalse(waited, "her repeat waited for the holder of her "
                         "card's row")
        self.assertEqual(out, {
            "disposition": "appealed", "appeal_id": first,
            "card_id": report["card_id"], "report_id": report["report_id"],
            "held_by": routed_to, "collapsed": True, "emergency": None})
        self.assertIsNotNone(routed_to, "fixture: nobody holds her contest")

    # ── round three: the fold without the lock only where it ends its
    #    caller's transaction (the Side-Kick's audit, finding 1) ──────────
    def _caller(self, autocommit):
        """A caller's own connection to the campus, idle: a default one
        (`autocommit` false) has committed the statement that set its
        campus, as a caller does between its transactions."""
        conn = psycopg.connect(db_util.DSN, autocommit=autocommit)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (db_util.TENANT,))
        if not autocommit:
            conn.commit()
        self.assertEqual(conn.info.transaction_status,
                         psycopg.pq.TransactionStatus.IDLE,
                         "fixture: the caller's connection is not idle")
        return conn

    def _own_contest(self, report, out):
        """`submit_appeal`'s return for a contest that opened its own
        appeal, every field, read back from the appeal it names."""
        [(routed_to, card)] = self._rows(
            "SELECT routed_to, card_id::text FROM spine.appeals WHERE "
            "tenant_id = %s AND appeal_id = %s", db_util.TENANT,
            out["appeal_id"])
        self.assertIsNotNone(routed_to, "her contest is held by nobody")
        self.assertEqual(card, report["card_id"])
        return {"disposition": "appealed", "appeal_id": out["appeal_id"],
                "card_id": report["card_id"],
                "report_id": report["report_id"], "held_by": routed_to,
                "collapsed": False, "emergency": None}

    def test_R22_her_fold_skips_the_card_lock_only_where_her_appeal_ends_the_transaction(self):
        """The Side-Kick's audit of round two, finding 1, as a table over
        the two things a caller of the web door's function (`submit_appeal`)
        decides: whether its connection is in autocommit mode, and whether
        it calls inside a transaction of its own (`with conn.transaction()`).
        Only where both leave her appeal's block the outermost transaction
        (autocommit, no transaction of the caller's: what both web doors do,
        `api/app.py`'s `_conn`) does her transaction end with her appeal.

        Each row: her held card, her first alarm routed to the on-call. The
        on-call's answer to it (the console route) is held by an injected
        wait between its two locks: her card FOR SHARE taken, her first
        contest's row (`_locked`) not yet asked for. On the caller's
        connection, her identical repeat and then a new-words alarm of hers
        go through `submit_appeal`, as a caller calls it, one after the
        other; she is seen waiting on a lock; the answer is let go.

        Where her transaction ends with her appeal, her repeat folds into
        her first alarm without waiting (it is back before any wait), and
        her new-words alarm waits for the answer at main's locked read, then
        opens its own contest. Everywhere else, her repeat takes main's
        locked read first (it waits for the answer and is not back before
        the wait), and then opens its own contest, as on main: her first is
        answered. In every row the answer is 200, both her alarms are
        answered, each return whole, and the database's deadlock count
        does not change.

        Red on round two's head (`c36bb86e`) in the three rows that do not
        own their transaction: her lock-free fold keeps her first contest's
        row FOR SHARE in the caller's still-open transaction, her new-words
        alarm then waits for her card behind the answer while the answer
        waits for her contest behind her: a deadlock, round one's by another
        road."""
        from packages.spine import appeal
        from packages.spine.api import app as app_module
        rows = {
            # (autocommit, the caller's own transaction): her repeat folds
            # without the card's lock
            (True, False): True,
            (False, False): False,
            (False, True): False,
            (True, True): False}
        for (autocommit, own), folds in rows.items():
            with self.subTest(autocommit=autocommit, own_transaction=own):
                report, alarm, first, tag = self._held()
                self._burst_live(report["report_id"], alarm)
                [(on_call,)] = self._rows(
                    "SELECT routed_to FROM spine.appeals WHERE tenant_id = %s "
                    "AND appeal_id = %s", db_util.TENANT, first)
                self.assertEqual(on_call, ONCALL, "fixture: her first alarm "
                                 "is not the on-call's")
                words = _new_words(tag)
                conn = self._caller(autocommit)
                repeat_back = threading.Event()

                def hers(conn=conn, own=own, report=report, alarm=alarm,
                         words=words, repeat_back=repeat_back):
                    out = []
                    try:
                        with (conn.transaction() if own
                              else contextlib.nullcontext()):
                            for said in (alarm, words):
                                out.append(appeal.submit_appeal(
                                    conn, tenant_id=db_util.TENANT, by=None,
                                    words=said,
                                    provenance=(
                                        app_module._server_provenance()),
                                    receipt=report["receipt"]))
                                repeat_back.set()
                        if not conn.autocommit:
                            conn.commit()
                    except BaseException:
                        # a caller ends its failed transaction, so a red
                        # row never holds the campus's locks into the next
                        if not conn.autocommit:
                            conn.rollback()
                        raise
                    return out
                deadlocks = _deadlocks(self.conn)
                pause = made._Pause(appeal._locked)
                seat = self._client()
                with mock.patch.object(appeal, "_locked", pause):
                    ts, bs = made._run(lambda: self._seat(
                        f"/api/console/appeals/{first}/answer",
                        {"outcome": "covered", "reason": REASON}, seat,
                        ONCALL))
                    self.assertTrue(pause.entered.wait(BOUND),
                                    "fixture: the answer never reached its "
                                    "appeal lock")
                    th, bh = made._run(hers)
                    waited = _wait_or_done(self.conn, 1, th)
                    back_before_the_wait = repeat_back.is_set()
                    pause.go.set()
                    th.join(BOUND)
                    answered = made._result(self, ts, bs)
                self.assertFalse(th.is_alive(), "fixture: her calls never "
                                 "finished")
                self.assertTrue(waited, "fixture: nothing met the answer")
                self.assertEqual(
                    (answered.status_code,
                     "answered" if "result" in bh
                     else type(bh["error"]).__name__,
                     _deadlocks(self.conn) - deadlocks,
                     back_before_the_wait),
                    (200, "answered", 0, folds),
                    "her repeat and the seat's answer, on a caller's "
                    f"connection: {answered.text[:120]!r} {bh.get('error')!r}")
                repeat, new = bh["result"]
                self.assertEqual(self._state(first), "answered")
                self.assertEqual(new, self._own_contest(report, new))
                if folds:
                    self.assertEqual(repeat, {
                        "disposition": "appealed", "appeal_id": first,
                        "card_id": report["card_id"],
                        "report_id": report["report_id"], "held_by": ONCALL,
                        "collapsed": True, "emergency": None})
                    contests = {first, new["appeal_id"]}
                else:
                    self.assertEqual(repeat, self._own_contest(report,
                                                               repeat))
                    contests = {first, repeat["appeal_id"],
                                new["appeal_id"]}
                after = self._appeals(report["report_id"])
                self.assertEqual((len(after), set(after)),
                                 (len(contests), contests))
                self.assertEqual(self._card(report["card_id"]),
                                 ("engaged", "received"))

    def test_R23_her_repeat_through_her_receipt_page_folds_without_the_card_lock(self):
        """The second web door: the form on her receipt page (`POST
        /r/{receipt}`) opens its own autocommit connection, as the JSON door
        does, so her identical repeat on her held card folds there without
        her card's row lock. A second session holds that row FOR UPDATE
        (the handoff sweep's own lock). While it is held: her fold has
        committed (her key counted once more, no new contest), and another
        member's emergency report at the web door is answered, not held
        behind her campus's locks. Her page then is the deflection, whole.
        (Her page itself still waits for the holder at the seal after her
        contest committed: the description's stated limit; this test does
        not depend on it.) Green on round two's head; red when the web
        door's own connection is not given the fold."""
        from packages.spine.api import receipt_door
        report, alarm, first, tag = self._held()
        self._burst_live(report["report_id"], alarm)
        seen = self._seen(report, alarm)
        holder, hers, theirs = (self._session(), self._client(),
                                self._client())
        with holder.transaction():
            holder.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                           "AND card_id = %s FOR UPDATE",
                           (db_util.TENANT, report["card_id"]))
            th, bh = made._run(lambda: hers.post(
                f"/r/{report['receipt']}", data={"why": alarm}))
            _wait_or_done(self.conn, 1, th)
            folded = (self._seen(report, alarm),
                      self._appeals(report["report_id"]))
            to, bo = made._run(lambda: theirs.post("/api/reports", json={
                "reporter_ref": f"other-{tag}@example.edu",
                "content_text": f"There is smoke in the fictional {tag} "
                                "lab."}))
            their_waited = _wait_or_done(self.conn, 2, to)
        page, filed = made._result(self, th, bh), made._result(self, to, bo)
        self.assertEqual((folded, their_waited),
                         ((seen + 1, [first]), False),
                         "her repeat through her receipt page did not fold "
                         "while her card's row was held, or another member "
                         "waited behind her")
        self.assertEqual((page.status_code, page.text),
                         (200, receipt_door.deflection_page(queued=False)))
        self.assertEqual((filed.status_code, filed.json()["disposition"],
                          filed.json()["emergency_redirect"]),
                         (200, "admitted", True), filed.text)
        self.assertEqual(self._appeals(report["report_id"]), [first])

    # ── round four: a seat behind her fold gets main's bound ─────────────
    def _written(self, report):
        """Every row a seat's act on her contest would write: her contests
        as they stand, and the acts staged on her card."""
        return (self._rows(
            "SELECT appeal_id::text, state, routed_to, answered_by, "
            "answer_class FROM spine.appeals WHERE tenant_id = %s AND "
            "concerns->>'report_id' = %s ORDER BY created_at, appeal_id",
            db_util.TENANT, report["report_id"]),
            self._rows(
            "SELECT staging_id::text, literal FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s ORDER BY staging_id",
            db_util.TENANT, report["card_id"]))

    def _seat_behind_her_fold(self, door, act):
        """Her identical repeat through `door` is paused inside its fold,
        holding her first contest's row FOR SHARE and nothing on her card
        (an injected wait in `_recorded_appeal_hit`, as R2 holds it). A
        seat then acts on that contest through the console's route: `answer`
        by the on-call who holds it, `take_over` by another seat. Her pause
        is held until the seat's request has returned, or for twice
        `SETTLE_SECONDS` (REAL seconds, on purpose: the bound under test is
        PostgreSQL's `lock_timeout`, which only a real wait reaches). Then
        she is released, and the seat tries once more."""
        from packages.spine import appeal
        from packages.spine.api import receipt_door
        report, alarm, first, _ = self._held()
        self._burst_live(report["report_id"], alarm)
        deadlocks = _deadlocks(self.conn)
        if act == "answer":
            handle, path = ONCALL, f"/api/console/appeals/{first}/answer"
            body = {"outcome": "covered", "reason": REASON}
        else:
            handle, path = SEAT, f"/api/console/appeals/{first}/take-over"
            body = {"reason": "Fictional: the on-call is away this week."}
        before = self._written(report)
        pause = made._Pause(appeal._recorded_appeal_hit)
        hers, seat = self._client(), self._client()
        if door == "json":
            def send():
                return self._send(report["receipt"], alarm, hers)
        else:
            def send():
                return hers.post(f"/r/{report['receipt']}",
                                 data={"why": alarm})
        with mock.patch.object(appeal, "_recorded_appeal_hit", pause):
            th, bh = made._run(send)
            self.assertTrue(pause.entered.wait(BOUND),
                            "fixture: her repeat never reached its fold")
            ts, bs = made._run(lambda: self._seat(path, body, seat, handle))
            seen = _wait_or_done(self.conn, 1, ts)
            ts.join(2 * appeal.SETTLE_SECONDS)
            told_while_held = not ts.is_alive()
            written = self._written(report)
            pause.go.set()
            mine, told = made._result(self, th, bh), made._result(self, ts,
                                                                  bs)
        out = {
            "seat seen waiting": seen,
            "the seat told while her fold still held": told_while_held,
            "status": told.status_code,
            "detail": told.json().get("detail"),
            "retry-after": told.headers.get("retry-after"),
            "nothing written": written == before}
        self.assertEqual(out, {
            "seat seen waiting": True,
            "the seat told while her fold still held": True,
            "status": 503,
            "detail": {"code": "card_busy", "message": appeal.CARD_HELD},
            "retry-after": str(appeal.SETTLE_SECONDS),
            "nothing written": True},
            f"the {act} behind her fold through the {door} door was not "
            "refused within the bound as main refuses it")
        if door == "json":
            self.assertEqual((mine.status_code, mine.json()),
                             (200, self._whole(report, first, appeal.HELD)))
        else:
            self.assertEqual((mine.status_code, mine.text),
                             (200, receipt_door.deflection_page(
                                 queued=False)))
        self.assertEqual(self._appeals(report["report_id"]), [first],
                         "her repeat did not fold into her first alarm")
        again = self._seat(path, body, seat, handle)
        self.assertEqual(again.status_code, 200, again.text)
        [(state, routed_to, answered_by)] = self._rows(
            "SELECT state, routed_to, answered_by FROM spine.appeals WHERE "
            "tenant_id = %s AND appeal_id = %s", db_util.TENANT, first)
        self.assertEqual(
            (state, routed_to, answered_by),
            ("answered", ONCALL, ONCALL) if act == "answer"
            else ("routed", SEAT, None))
        # her card stays held; her receipt page seals the 911 render it
        # showed her (`api/app.py`, `_seal_deflection`), as on main
        self.assertEqual(self._card(report["card_id"]),
                         ("engaged" if door == "json" else
                          "contact_attempted", "received"))
        self.assertEqual(_deadlocks(self.conn), deadlocks)

    def test_R24_a_seat_behind_her_fold_is_refused_within_the_bound_as_on_main(self):  # noqa: E501
        """Round four (the marks probe's run 4; the change's own OPEN
        finding of that probe). On main a seat's answer or take-over of her
        contest, racing her identical repeat, waits at her card's row
        (`_hold_cards`, FOR SHARE, behind her locked read) for at most
        `SETTLE_SECONDS`, then is refused 503 `card_busy` with
        `Retry-After`, nothing written. Her fold now takes no lock on her
        card, so the seat passes her card and asks for her contest's row
        (`_locked`, FOR UPDATE), which her fold holds FOR SHARE. Through
        both of her web doors, the answer and the take-over: with her fold
        held past the bound, the seat is refused within it, told as main
        tells it, nothing written; she is then answered, folded into her
        first alarm; the seat's next try lands. Red on round three's head:
        the seat waits for as long as her transaction lasts, told nothing,
        then acts (200)."""
        for door in ("json", "form"):
            for act in ("answer", "take_over"):
                with self.subTest(door=door, act=act):
                    self._seat_behind_her_fold(door, act)

    def _her_alarm_behind_a_seat(self, path):
        """The on-call's answer to her first alarm is held inside its
        transaction for longer than `SETTLE_SECONDS` (REAL seconds: only a
        real wait reaches `lock_timeout`), by an injected wait: `fold`, at
        `_shield` (the call right after `_locked`: her card FOR SHARE and
        her contest FOR UPDATE held), and her identical repeat, whose fold
        reads her open contests FOR SHARE, waits for it (#669: her alarm
        never rides a closed contest); `locked read`, at `_locked` itself
        (her card FOR SHARE held), and a new-words alarm of hers, which
        finds no fold and takes main's locked read of her card, waits for
        it. She is still waiting past the bound, not ended by it; the answer
        is let go and commits; she is answered 200, her own contest opened,
        her card held."""
        from packages.spine import appeal
        report, alarm, first, tag = self._held()
        if path == "fold":
            words, where = alarm, "_shield"
            self._burst_live(report["report_id"], alarm)
        else:
            words, where = _new_words(tag), "_locked"
        deadlocks = _deadlocks(self.conn)
        pause = made._Pause(getattr(appeal, where))
        hers, seat = self._client(), self._client()
        with mock.patch.object(appeal, where, pause):
            ts, bs = made._run(lambda: self._seat(
                f"/api/console/appeals/{first}/answer",
                {"outcome": "covered", "reason": REASON}, seat, ONCALL))
            self.assertTrue(pause.entered.wait(BOUND),
                            "fixture: the answer never took its locks")
            th, bh = made._run(lambda: self._send(report["receipt"], words,
                                                  hers))
            waited = _wait_or_done(self.conn, 1, th)
            th.join(appeal.SETTLE_SECONDS + 2)
            still_waiting = th.is_alive()
            pause.go.set()
            reply, answered = (made._result(self, th, bh),
                               made._result(self, ts, bs))
        self.assertEqual((waited, still_waiting), (True, True),
                         "her alarm did not wait for the answer in flight "
                         "past the bound, or was ended by a bound")
        self.assertEqual((reply.status_code, answered.status_code),
                         (200, 200), (reply.text, answered.text))
        [_, own] = self._appeals(report["report_id"])
        self.assertEqual(reply.json(), self._whole(report, own, appeal.HELD))
        self.assertEqual((self._state(first), self._state(own)),
                         ("answered", "routed"))
        self.assertEqual(self._card(report["card_id"]),
                         ("engaged", "received"))
        self.assertEqual(_deadlocks(self.conn), deadlocks)

    def test_R25_the_seat_s_bound_never_refuses_her_alarm(self):
        """The bound is the seat's, never hers (`SETTLE_SECONDS`' own
        rule): on both of her paths behind a seat's answer held past the
        bound (her fold; main's locked read), she waits and is answered,
        never refused. Green on round three's head; the witness that a
        bound placed on her own path is seen."""
        for path in ("fold", "locked read"):
            with self.subTest(path=path):
                self._her_alarm_behind_a_seat(path)

class TheSweepsProviderCallStallsNobody(unittest.TestCase):
    """Decision 6, the receiving side, on its own class database: the doors
    and the beat run as the application's own login (`spine_app`), with the
    product's own beat paused inside the handoff fake's `accept` for her
    card's episode."""

    @classmethod
    def setUpClass(cls):
        import importlib
        from packages.spine.tests import test_alarm_waiting_holds as waiting
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")
        waiting._make_app_login(cls)

    def setUp(self):
        from packages.spine.tests import test_governed_handoff as gh
        gh.handoff_fixture(self)
        self.conn.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
            "VALUES (%s, %s) ON CONFLICT DO NOTHING", (db_util.TENANT, ONCALL))

    _rows = made.RepeatAlarmHolds._rows
    _card = made.RepeatAlarmHolds._card
    _appeals = made.RepeatAlarmHolds._appeals
    _opened_on = made.RepeatAlarmHolds._opened_on
    _burst_live = made.RepeatAlarmHolds._burst_live

    def test_S1_her_repeat_and_the_door_are_answered_while_the_call_is_in_flight(self):
        """Her emergency report, its deflection rendered and folded (a card
        the governed handoff dispatches); her first alarm contests it. One
        beat of the worker, as the application, is paused inside the fake's
        `accept` for her card's episode, holding her card's row FOR UPDATE
        (seen: a probe's NOWAIT is refused). Her identical repeat through
        `POST /api/reports`, and another member's emergency report at the
        same campus, both as the application, are both answered while the
        call is still in flight. Released: the call is accepted. Then one
        episode for her card, one sealed act of her alarm, and, once its
        first deadline has passed on the database's clock, one page for her
        card at the fictional pager.

        Red on the base: her repeat, and the other report behind her, wait
        for the beat."""
        from packages.spine import appeal, page_delivery, worker
        from packages.spine.api import app as app_module
        from packages.spine.tests import test_alarm_waiting_holds as waiting
        from packages.spine.tests import test_governed_handoff as gh
        from packages.spine.tests import test_page_delivery as pd
        gh.cutc_ratify(self)
        gh.handoff_login(self)
        roster = self.client.put("/api/console/oncall/roster", json={
            "primary_ref": ONCALL, "primary_endpoint": EP_PAGER})
        self.client.cookies.clear()
        self.assertEqual(roster.status_code, 200, roster.text)
        tag = uuid.uuid4().hex[:12]
        filed = self.client.post("/api/reports", json={
            "reporter_ref": f"report-{tag}@example.edu",
            "content_text": f"There is a fire in the fictional {tag} hall."})
        self.assertEqual(filed.status_code, 200, filed.text)
        report = filed.json()
        card = report["card_id"]
        rendered = self.client.post(
            f"/api/reports/{report['report_id']}/deflection-rendered",
            json={"render_token": report["render_token"]})
        self.assertEqual(rendered.status_code, 200, rendered.text)
        gh.handoff_fold(self)
        alarm = made._alarm(tag)
        first = self.client.post("/api/reports", json={
            "content_text": alarm, "appeal": {"receipt": report["receipt"]}})
        self.assertEqual(first.status_code, 200, first.text)
        first = first.json()["appeal_id"]
        self.assertEqual(self._card(card), ("contact_attempted", "received"),
                         "fixture: her card is not a live hold")
        self._burst_live(report["report_id"], alarm)

        path, fake = gh.cutc_fake(self)
        real, asked = fake.accept, []
        entered, go = threading.Event(), threading.Event()

        def accept(request, *, entry):
            asked.append(json.loads(request)["episode_id"])
            if not entered.is_set():
                entered.set()
                if not go.wait(BOUND):
                    raise AssertionError("fixture: the call was never "
                                         "released")
            return real(request, entry=entry)
        fake.accept = accept   # the instance's call; its type is unchanged
        own = worker._connect(self.app_dsn, db_util.TENANT)
        self.addCleanup(own.close)
        tb, bb = made._run(lambda: worker.beat(
            own, tenant_id=db_util.TENANT, adapter=fake,
            claimant="fictional-never-waits"))
        self.addCleanup(go.set)
        self.assertTrue(entered.wait(BOUND),
                        "fixture: the beat never called the provider")
        probe = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(probe.close)
        probe.execute("SELECT set_config('app.tenant_id', %s, false)",
                      (db_util.TENANT,))
        with self.assertRaises(psycopg.errors.LockNotAvailable,
                               msg="fixture: the beat does not hold her "
                                   "card's row"):
            probe.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                          "AND card_id = %s FOR UPDATE NOWAIT",
                          (db_util.TENANT, card))
        hers, theirs = made._client(), made._client()
        self.addCleanup(hers.close)
        self.addCleanup(theirs.close)
        with mock.patch.object(app_module, "_conn",
                               waiting._app_conn(self.app_dsn)):
            th, bh = made._run(lambda: hers.post("/api/reports", json={
                "content_text": alarm,
                "appeal": {"receipt": report["receipt"]}}))
            # hers first: seen waiting (on the base) or answered
            _wait_or_done(self.conn, 1, th)
            to, bo = made._run(lambda: theirs.post("/api/reports", json={
                "reporter_ref": f"other-{tag}@example.edu",
                "content_text": f"There is smoke in the fictional {tag} lab."}))
            done = waiting._answered([(th, bh), (to, bo)])
            in_flight = tb.is_alive() and not go.is_set()
            go.set()
            out = made._result(self, tb, bb)
            again, filed = made._result(self, th, bh), made._result(self, to,
                                                                    bo)
        self.assertEqual((done, in_flight), ([True, True], True),
                         "her repeat, or another member's report at the "
                         "door, was not answered while the provider call "
                         "held her card's row")
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual((again.status_code, again.json()["appeal_id"],
                          again.json()["words"],
                          again.json()["emergency_redirect"]),
                         (200, first, appeal.HELD, True), again.text)
        self.assertEqual((filed.status_code, filed.json()["disposition"],
                          filed.json()["emergency_redirect"]),
                         (200, "admitted", True), filed.text)
        episode = gh.cutc_episode(self, card)
        self.assertEqual(asked, [episode["episode_id"]],
                         "the paused call was not her card's episode")
        self.assertEqual(gh.cutc_store(path, db_util.TENANT)[1],
                         {"accepted": 1})
        # one episode for her card; one sealed act of her alarm
        self.assertEqual(self._rows(
            "SELECT count(*) FROM spine.emergency_handoffs WHERE "
            "tenant_id = %s AND card_id = %s", db_util.TENANT, card),
            [(1,)])
        self.assertEqual(self._appeals(report["report_id"]), [first])
        self.assertEqual(self._opened_on(card), 1)
        # one page for her card at the fictional pager, once its first
        # deadline has passed on the database's clock
        [attempt] = gh.cutc_attempts(self, card)
        gh.cutc_after_entry(self, attempt["attempt_id"])
        wire = pd.FakeWire()
        later = worker.beat(own, tenant_id=db_util.TENANT, adapter=wire,
                            claimant="fictional-never-waits")
        pages = self._rows("SELECT page_id::text, subject_kind FROM "
                           "spine.pages WHERE tenant_id = %s AND card_id = %s",
                           db_util.TENANT, card)
        self.assertEqual([kind for _, kind in pages], ["emergency_handoff"],
                         later)
        [(page, _)] = pages
        self.assertEqual([(e, b) for e, b, _ in wire.sent if e == EP_PAGER],
                         [(EP_PAGER, page_delivery.PAGE_BODY.format(
                             page_id=page))],
                         "the on-call's pager received no single page for "
                         "her card")


if __name__ == "__main__":
    unittest.main()
