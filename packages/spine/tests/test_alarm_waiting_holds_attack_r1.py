"""The attack on pull request #826 (#690, slice one: a waiting alarm counts as
a hold), round one, by a reviewer who built none of it.

The change: in `route/apply.py`'s `commit_action`, an act a live hold would
refuse asks for the web door's channel lock (`{campus}:member_web`) SHARED,
with a transaction-level TRY, and is refused while a member's alarm for a
report on the card waits in the door's queue, or while a door holds or
waits for that lock. The lock is the act's transaction's: it is held until
the act's transaction ends.

What these tests drive, each through the product's public entries on a
real PostgreSQL (the web door `POST /api/reports`; the console's route
function; the intake worker's drain tick; the worker's own `beat`, whose
terminal pass the change covers only on a database double):

  * R1: the worker's terminal pass, on the real database, holds a card's
    `seal_proof` while her alarm for its report waits in the queue, and
    the drain then holds the card (a confirmation of the claim);
  * R2 (OPEN): while the worker's terminal pass checks a card's proof (its
    `_checkpoint_over`, two `openssl` runs per checkpoint, each bounded only
    by `store/anchor.py`'s 30 s timeout), another member's emergency report
    at the same campus's web door must not wait for it. On main it does not
    wait. Held open by construction: the worker's proof check is paused by
    an injected wait inside its own act, released by an event;
  * R3: the seat's act as the application's own login (`spine_app`), not
    the owner: an alarm waiting, the door busy, and neither;
  * R4 (BLOCKING): the console's two answers about one card agree: the
    seat's holds panel is never calm ("Nothing holds this card open") over
    a card whose close is refused for a member's waiting alarm;
  * R5 (OPEN, a larger table): the waiting-alarm read under the door's lock
    reads only the queue rows that can name the card.

Fictional campus and identities only (`example.edu`).
"""
import os
import pathlib
import re
import shutil
import sys
import tempfile
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.runtime_identity import open_app_connection  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.app_role_fixture import install_fold_login  # noqa: E402,E501
from packages.spine.tests import test_alarm_waiting_holds as nw  # noqa: E402
from packages.spine.tests import test_alarm_waiting_holds_attack as carried  # noqa: E402,E501
from packages.spine.tests import test_repeat_alarm_holds as made  # noqa: E402

BOUND = made.BOUND

#: The seat's holds panel, whose `clear` R4 evaluates over the real read; and
#: the read's fields that `clear` names besides the overlay (round two).
_PANEL = (pathlib.Path(__file__).resolve().parents[3] / "web" / "src"
          / "console" / "Holds.tsx")
_PANEL_CLAUSES = {"unserved", "in_flight", "open_tasks", "rest_holds",
                  "correction_holds", "ride_back", "alarm_waiting"}


def _set_up_class(cls):
    """Each class's own database is started by the class itself
    (`test_suite_integrity`: every class that touches the database calls
    `start_db()` in its own body); this is the rest. The doors and the
    drain run as `spine_app`; the worker on its own long-lived connection,
    as `worker.run_forever` keeps one (the shipped role, `worker._connect`)."""
    env = mock.patch.dict(os.environ, {
        "SPINE_DATABASE_URL": db_util.DSN,
        "SPINE_TENANT_ID": db_util.TENANT,
        "SPINE_SESSION_SECRET": "test-session-secret",
    })
    env.start()
    cls.addClassCleanup(env.stop)
    cls.client = made._client()
    cls.addClassCleanup(cls.client.close)
    cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
    cls.addClassCleanup(cls.conn.close)
    cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (db_util.TENANT,))
    nw._make_app_login(cls)
    # (#482) the routes serve on the application's login, not the owner's;
    # every beat holds the fold's own login beside the worker's
    os.environ["SPINE_DATABASE_URL"] = cls.app_dsn
    cls.fold_dsn = install_fold_login(cls)
    from packages.spine import worker
    from packages.spine.tests.local_tsa import _generate_local_tsa
    tsa = tempfile.mkdtemp(prefix="libration-826-attack-tsa-")
    cls.addClassCleanup(shutil.rmtree, tsa, True)
    _generate_local_tsa(tsa)
    cls.sign = staticmethod(
        worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})[0])
    with open(os.path.join(tsa, "ca.crt"), "rb") as f:
        cls.ca = f.read()


def _set_up(self):
    self.client.cookies.clear()
    self.enterContext(mock.patch.dict(
        damper.ADMISSION, {"unverified_per_window": 500}))
    self.conn.execute("DELETE FROM spine.intake_overflow WHERE "
                      "tenant_id = %s", (db_util.TENANT,))
    self._dead_before = 0
    self._dead_before = self._quarantined()


def _worker_conn(self):
    from packages.spine import worker
    conn = worker._connect(self.app_dsn, db_util.TENANT)   # (#482)
    self.addCleanup(conn.close)
    return conn


def _at_the_gate(self):
    """Her report (the web door), its card then moved to the terminal
    pass's gate, `(active, verified_resolved, protect_complete)`, by a row
    write (FIXTURE: `test_terminal_organ`'s cards are born there; no route
    in reach walks a card through its tracks)."""
    report, tag = self._report()
    self._rows(
        "UPDATE spine.cards SET base = 'active', resolve = "
        "'verified_resolved', protect = 'protect_complete' WHERE "
        "tenant_id = %s AND card_id = %s RETURNING card_id",
        db_util.TENANT, report["card_id"])
    return report, tag


def _beat(self, conn, ca=None):
    """(#482) One beat on the worker's connection and the fold's own
    login beside it, verified as one pair, as `worker.run_forever` pairs
    them; the fold's socket is closed after the beat."""
    from packages.spine import worker
    from packages.spine.tests import test_page_delivery as pd
    fold = worker._connect_fold(self.fold_dsn, db_util.TENANT)
    try:
        worker._verify_connection_pair(conn, fold)
        return worker.beat(conn, fold_conn=fold, tenant_id=db_util.TENANT,
                           adapter=pd.FakeWire(), sign=self.sign,
                           trusted_ca_pem=ca, claimant="fictional-826-r1")
    finally:
        fold.close()


def _queued_past_the_cap(self, report, words):
    """Her contest at the report door, as the application's login, with the
    web door's cap full (main's own road to the queue)."""
    from packages.spine.api import app as app_module
    with mock.patch.object(app_module, "_conn",
                           nw._app_conn(self.app_dsn)), \
            mock.patch.dict(damper.ADMISSION,
                            {"unverified_per_window": 0}):
        sent = self._contest(report["receipt"], words)
    self.assertEqual(sent["disposition"], "queued",
                     "fixture: not queued past the cap")
    self.assertTrue(sent["emergency_redirect"])
    return sent


def _sealed_on(self, card, literal):
    return self._rows(
        "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
        "AND card_id = %s AND literal = %s", db_util.TENANT, card,
        literal)[0][0]


def _advisory(self, pid):
    return self._rows(
        "SELECT mode, granted FROM pg_locks WHERE pid = %s AND "
        "locktype = 'advisory' ORDER BY mode", pid)


class _Campus(nw._Borrowed):
    """This module's helpers, borrowed by name (`nw._Borrowed`'s shape)."""
    setUp = _set_up
    _worker_conn = _worker_conn
    _at_the_gate = _at_the_gate
    _beat = _beat
    _queued_past_the_cap = _queued_past_the_cap
    _sealed_on = _sealed_on
    _advisory = _advisory


class TheTerminalPassOnTheRealDatabase(_Campus, unittest.TestCase):
    """R1: the change's terminal-pass claim, driven on the real database
    rather than the double (`test_alarm_waiting_holds` A5)."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        _set_up_class(cls)

    def test_R1_the_terminal_pass_never_seals_over_her_waiting_alarm(self):
        """Her report's card is at the gate and anchored (one beat with the
        signer). Her alarm about it is queued past the web door's cap. The
        worker's beat, with the pinned authority, moves the card to
        `resolved_pending_proof` (an act no hold refuses) and is refused its
        `seal_proof` (an act a live hold refuses): nothing sealed. The
        intake worker's tick lands her alarm: the card is held. The next
        beat is refused by the live hold itself.

        On main the second beat seals the card `resolved` and her alarm
        then opens on a terminal card that nothing holds."""
        from packages.spine.intake import worker as intake_worker
        wconn = self._worker_conn()
        report, tag = self._at_the_gate()
        card = report["card_id"]
        first = self._beat(wconn)
        self.assertEqual(first["errors"], {}, first)
        self._queued_past_the_cap(report, made._alarm(tag))
        second = self._beat(wconn, self.ca)
        self.assertEqual(second["errors"], {}, second)
        self.assertEqual(
            (self._card(card), self._sealed_on(card, "card.proof_finalized")),
            (("none", "resolved_pending_proof"), 0),
            f"the terminal pass sealed over her waiting alarm: "
            f"{second['terminal']}")
        self.assertIn({"card_id": card, "layer": "guard",
                       "detail": "seal_proof"}, second["terminal"]["held"])
        self.assertEqual(self._advisory(wconn.info.backend_pid), [],
                         "the worker's connection kept an advisory lock")
        tick = intake_worker.drain_tick(self._app(), tenant_id=db_util.TENANT)
        self.assertEqual(tick["drained"], 1, tick)
        self.assertEqual(self._card(card),
                         ("engaged", "resolved_pending_proof"))
        third = self._beat(wconn, self.ca)
        self.assertEqual(third["errors"], {}, third)
        self.assertEqual(self._card(card),
                         ("engaged", "resolved_pending_proof"))
        self.assertEqual(self._sealed_on(card, "card.proof_finalized"), 0)


class HerDoorAndTheWorkersProofCheck(_Campus, unittest.TestCase):
    """R2: what the web door now waits for."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        _set_up_class(cls)

    def test_OPEN_R2_her_emergency_report_never_waits_for_the_workers_proof_check(
            self):
        """OPEN (attack on #826, round one). A card (not hers) is at the
        gate and anchored; the worker's next beat seals its proof. Inside
        that act, after the change's try has taken the web door's channel
        lock SHARED, the terminal pass runs the seal's payload: `_checkpoint_over` reads the card's chain and runs
        `openssl ts -verify` and `openssl ts -reply` over each checkpoint on
        its root (`store/anchor.py`, each bounded only by `_TIMEOUT`, 30 s).
        That check is paused here by an injected wait inside the worker's
        own act (FIXTURE: it stands for an `openssl` that is slow, which the
        product's own timeout says it may be). Meanwhile another member
        reports smoke at the same campus's web door, as the application's
        login. Her door must answer her, with the 911 line, while the
        worker checks a proof that is not about her: nothing of hers is in
        that act.

        On main the worker's act holds the gate card's row and nothing of
        the door's, and her report is answered at once. With the change,
        her door asks for the channel lock EXCLUSIVELY with no bound
        (`damper.submit_report`) and waits for the worker's whole act:
        the proof check, then the card write and the staging.
        Measured unpaused (ten seals, one beat): the act holds the lock
        15 ms median, 31 ms at most, from its try to its end, of which
        `_checkpoint_over` is 13 ms; a seat's close holds it 1.4 ms.
        OPEN, not blocking, on the precedent of `test_repeat_alarm_holds_
        attack`'s #690 mark: in the supported way of running the holder is
        short; the wait grows with an `openssl` or a worker disk that is
        slow (each `openssl` run is bounded only at 30 s, two per
        checkpoint; the scratch files' writes have no bound). The cure is
        small: in `commit_action`, run `payload(before)` (the checkpoint
        check writes nothing) before the try, so the lock covers only the
        queue read, the card write and the staging.
        """
        from packages.spine import worker
        from packages.spine.api import app as app_module
        wconn = self._worker_conn()
        wpid = wconn.info.backend_pid
        report, _tag = self._at_the_gate()
        card = report["card_id"]
        first = self._beat(wconn)
        self.assertEqual(first["errors"], {}, first)
        pause = made._Pause(worker._checkpoint_over)
        her = made._client()
        self.addCleanup(her.close)
        tag = uuid.uuid4().hex[:12]
        with mock.patch.object(worker, "_checkpoint_over", pause), \
                mock.patch.object(app_module, "_conn",
                                  nw._app_conn(self.app_dsn)):
            tb, bb = made._run(lambda: self._beat(wconn, self.ca))
            self.assertTrue(pause.entered.wait(BOUND),
                            "fixture: the worker never reached the seal")
            worker_holds = self._advisory(wpid)
            th, bh = made._run(lambda: her.post("/api/reports", json={
                "reporter_ref": f"her-{tag}@example.edu",
                "content_text": made._alarm(tag)}))
            waited, statement = carried._blocked_or_done(
                self.conn, th, blockers=[wpid], needle="advisory")
            answered_while_paused = not th.is_alive()
            pause.go.set()
            beat = made._result(self, tb, bb)
            sent = made._result(self, th, bh)
        self.assertEqual(
            (waited, answered_while_paused), (False, True),
            "her emergency report at the web door waited for the worker's "
            "proof check on another card: her door's statement "
            f"{statement!r} waited on the worker's session, which held "
            f"{worker_holds} inside its act")
        self.assertEqual(sent.status_code, 200, sent.text)
        self.assertEqual((sent.json()["disposition"],
                          sent.json()["emergency_redirect"]),
                         ("admitted", True))
        self.assertEqual(beat["errors"], {}, beat)
        self.assertEqual(self._card(card), ("none", "resolved"))


class TheSeatAsTheApplication(_Campus, unittest.TestCase):
    """R3: the act as `spine_app` (NOSUPERUSER NOBYPASSRLS), the role 0116
    makes the application's; the change's own tests run the seat as the
    owner."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        _set_up_class(cls)

    def _app_seat(self):
        # (#482) as `spine_app`, admitted as the console's route admits it
        conn = open_app_connection(self.app_dsn, db_util.TENANT)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (db_util.TENANT,))
        return conn

    def test_R3_the_hold_as_the_applications_own_login(self):
        """By the console route's own function on a `spine_app` connection:
        refused while her alarm waits (the queue and her report are read
        under row security); refused as busy while a door holds the channel
        lock; admitted on a card with neither. No advisory lock is left on
        the connection after any of them."""
        from packages.spine.route import apply
        from packages.spine.route.apply import ActionRefused
        from packages.spine.triage import ratify
        seat = self._app_seat()
        who = seat.execute("SELECT current_user, r.rolsuper, r.rolbypassrls "
                           "FROM pg_roles r WHERE r.rolname = session_user"
                           ).fetchone()
        self.assertEqual(who, ("spine_app", False, False))

        def close(card):
            ratify.dispose_not_campus(
                seat, tenant_id=db_util.TENANT, card_id=card,
                actor_ref=made.SEAT, reason="Fictional: not this campus.")

        report, tag = self._report()
        self._queued_past_the_cap(report, made._alarm(tag))
        with self.assertRaises(ActionRefused) as waiting:
            close(report["card_id"])
        self.assertEqual(str(waiting.exception), apply.ALARM_WAITING_REFUSAL)
        self.assertEqual(self._advisory(seat.info.backend_pid), [])
        other, _ = self._report()
        door = self._seat_conn()
        with door.transaction():
            door.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                         (f"{db_util.TENANT}:member_web",))
            with self.assertRaises(ActionRefused) as busy:
                close(other["card_id"])
        self.assertEqual(str(busy.exception), apply.DOOR_BUSY_REFUSAL)
        self.assertEqual(self._advisory(seat.info.backend_pid), [])
        close(other["card_id"])
        self.assertEqual(self._card(other["card_id"]),
                         ("none", "closed_not_campus"))
        # `other`'s report carried the door's opportunistic drain, which
        # landed her alarm: her card is held, never closed
        self.assertEqual(self._card(report["card_id"]),
                         ("engaged", "received"))


class TheSeatsTwoAnswersAboutOneCard(_Campus, unittest.TestCase):
    """R4: what the seat's screen says of a card the change now holds."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        _set_up_class(cls)

    def _holds(self, card):
        """`GET /api/console/cards/{id}/holds` as the signed-in seat, and
        whether the console's holds panel (`web/src/console/Holds.tsx`,
        `clear`) would show its calm line over that answer: "Nothing holds
        this card open — no emergency hold, no obligation outstanding, no
        notice in flight, no clock waiting." The predicate is the panel's
        own, clause for clause.

        (Round two: the copy follows the panel's source as it now stands,
        which gained `data.alarm_waiting !== true`; and the copy is held to
        that source, so a clause added to or dropped from the panel's
        `clear` fails here as a stale copy rather than computing a calm the
        panel would not show. The round-two scratch render of the real
        panel over this read agrees: no calm line, nothing in its place.)"""
        source = _PANEL.read_text(encoding="utf-8")
        start = source.index("const clear = ")
        clear = re.sub(r"//[^\n]*", "", source[start:source.index(
            "\n\n", start)])
        self.assertEqual(
            (set(re.findall(r"data\.(\w+)", clear)),
             "!overlayHolds" in clear,
             "data.live_overlays.includes(data.overlay)" in source),
            (_PANEL_CLAUSES, True, True),
            "fixture: this test's copy of the panel's `clear` is stale; "
            "make it read what `web/src/console/Holds.tsx` reads")
        self._sign_in()
        try:
            read = self.client.get(f"/api/console/cards/{card}/holds")
        finally:
            self.client.cookies.clear()
        self.assertEqual(read.status_code, 200, read.text)
        data = read.json()
        calm = (data["overlay"] not in data["live_overlays"]
                and not data["unserved"] and not data["in_flight"]
                and not data["open_tasks"] and not data["rest_holds"]
                and not data["correction_holds"]
                and not data.get("ride_back")
                and data.get("alarm_waiting") is not True)
        return calm, data

    def test_R4_the_holds_panel_is_never_calm_over_a_card_her_alarm_holds(
            self):
        """BLOCKING (attack on #826, round one). Her alarm about her report
        is queued past the web door's cap. The change makes it a hold
        ("A WAITING ALARM COUNTS AS A HOLD"): the seat's not-campus close is
        refused (409) naming her alarm, and so is every terminal act of the
        worker on the card. The console names one read as the answer to a
        refused close (`console_api.py`: "`GET /cards/{id}/holds` is the
        read that says which of the four is speaking"). That read, at the
        same moment, answers four clauses clear, and the panel's predicate
        over it shows its best state: "Nothing holds this card open — no
        emergency hold". The panel's own law is "silent, never calm" for a
        hold it cannot name (`Holds.tsx`: the rest, the return, the
        ride-back ask; door 4613 A1 found the first of them). The two
        answers of the console about one card must agree: a card a close is
        refused on is never shown as held by nothing.

        On main the read is clear and the close is admitted: they agree.

        The cure needs no new words: `console/holds.py::read_holds` carries
        the waiting alarm, and the panel stays silent over it, as it does
        over the other holds whose sentences are not yet seated."""
        from packages.spine.route import apply
        report, tag = self._report()
        card = report["card_id"]
        self._queued_past_the_cap(report, made._alarm(tag))
        calm, data = self._holds(card)
        closed = self._seat(f"/api/console/cards/{card}/not-campus",
                            {"reason": "Fictional: not this campus."})
        refused = (closed.status_code == 409
                   and apply.ALARM_WAITING_REFUSAL in closed.text)
        self.assertFalse(
            calm and refused,
            "the seat's holds panel would say 'Nothing holds this card open "
            "— no emergency hold' over a card whose close is refused for a "
            f"member's waiting alarm: holds read {data}; close "
            f"{closed.status_code} {closed.text}")


class TheReadUnderTheDoorsLock(_Campus, unittest.TestCase):
    """R5: what the act reads while it holds the lock every door needs."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        _set_up_class(cls)

    @unittest.expectedFailure
    def test_OPEN_R5_the_waiting_alarm_read_reads_only_rows_that_can_name_the_card(
            self):
        """OPEN (attack on #826, round one), under a condition nobody has
        said is supported: a large waiting queue (a flood the cap queues;
        `intake/worker.py` says nothing bounds its growth). The act reads
        the queue while it holds the web door's channel lock SHARED, so
        every member's report and alarm at that campus's web door waits for
        the read. The read (`_ALARM_WAITS_SQL`) can use no index for the
        report an appeal row names, so it reads every waiting tripwire row
        of the campus, whoever it names. Measured as `spine_app`: 0.3 ms
        with none waiting, 13 ms at 100,000, 48 ms at 300,000 (median of
        five). Held by construction: 20,000 waiting rows planted in the
        door's own shape (`appeal.submit_appeal`), naming other reports;
        the rows the database read from the queue are counted from the
        plan, never timed.
        EXPECTED_FAILURE: #841, the waiting-alarm read under the web door's lock reads only queue rows that can name the card's reports, never the whole waiting queue
        EXPECTED_FAILURE_PATH: packages/spine/route/apply.py
        """
        from packages.spine.route import apply
        report, _tag = self._report()
        self.conn.execute(
            "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
            "SELECT %s, jsonb_build_object('source_channel', 'member_web', "
            "'reporter_ref', null, 'verification_tier', 'unverified', "
            "'content_text', 'There is smoke in the fictional hall.', "
            "'provenance', '{}'::jsonb, 'occurred_at', null, 'appeal', "
            "jsonb_build_object('where', null, 'when', null, 'report_id', "
            "gen_random_uuid()::text)), 'tripwire_lexicon' "
            "FROM generate_series(1, 20000)", (db_util.TENANT,))
        self.conn.execute("ANALYZE spine.intake_overflow")
        app = open_app_connection(self.app_dsn, db_util.TENANT)   # (#482)
        self.addCleanup(app.close)
        app.execute("SELECT set_config('app.tenant_id', %s, false)",
                    (db_util.TENANT,))
        [(plan,)] = app.execute(
            "EXPLAIN (ANALYZE, FORMAT JSON) " + apply._ALARM_WAITS_SQL,
            (db_util.TENANT, report["card_id"])).fetchall()

        def queue_rows(node):
            own = (node.get("Actual Rows", 0) * node.get("Actual Loops", 1)
                   + node.get("Rows Removed by Filter", 0)
                   if node.get("Relation Name") == "intake_overflow" else 0)
            return own + sum(queue_rows(n) for n in node.get("Plans", []))
        read = queue_rows(plan[0]["Plan"])
        self.assertLessEqual(
            read, 10, f"the act read {read} queue rows under the web door's "
            "lock to decide about one card that no waiting row names")


if __name__ == "__main__":
    unittest.main()
