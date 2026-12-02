"""EX1 (#483) composed with #502 slice 2 (#939) and #905 (#936): THE ROW'S
TURN AT THE WIRE IS ONE TRANSITION THAT KEEPS BOTH OBLIGATIONS.

#939 asks the wire first and moves the row second: `opened` connects and
writes nothing, so a send that provably never left is known before the row
leaves `queued` (the schema has no way back out of `sending`). A wire that
cannot be reached leaves the row `queued` and owed, retried by the next pass,
and failed once it has waited past `NOT_ATTEMPTED_BOUND`, so that her human is
asked. #483 asks the notice: a row moves to `sending` only while its notice
has not ended and its expiry has not reached the database's clock, under the
notice's parent lock, and a dispatch the clock overtook ends `dispatch_expired`
with every signed person it did not reach owed a human's last inch.

Failure modes, named before the code (each witness names the ones it holds):
  H1  the wire is contacted for a row whose notice has already expired: the
      operator cannot tell an attempted send from one that never left;
  H2  such a row is moved (`sending`, `failed`) or sealed as handed over:
      the record shows an attempt that was not made;
  H3  the notice expires between the wire's opening and the row's move, and
      the row moves anyway (the fence is missed), or the opened wire is not
      closed unwritten;
  H4  unreachable, then expired: #939's bound fails the row although the
      expiry came first; the person must be owed by #483's rule;
  H5  the bound first, then the expiry: the failed row is re-decided, or the
      person is tasked twice;
  H6  the expiry is asked on one path only (`run_send`), and `resume_send`,
      `release_deferred` or the beat hand an expired notice's row over;
  H7  a live notice's row is no longer sent as #939 sends it (one opening,
      one move, one send);
  H8  a row is moved twice (two transitions);
  H9  #905's first-position row (her only channel, at the send) or a row the
      stagger deferred takes another road;
  H10 the beat's budget is not asked before a row is handed over;
  H11 a refusal at the opening is recorded as a failure although the notice
      expired before the row moved;
  H12 the expiry is read on the worker's send clock instead of the
      database's, so the drive and the end disagree about one instant.

Found while composing, and NOT this transition's to decide (H13): a pass on
which the wire could not be reached for any due row still activates the
notice (`run_send` activates after its drive, as before #939). If its clock
then passes before #939's bound fails the row, the end is `expired`, which
serves the audience, and a person nothing was ever attempted for is owed by
nobody (#871's rule for a served end). The transition here is right in that
case (test_e: no wire, no failure, the row withdrawn as never sent); who is
owed afterwards waits for the orchestrator's decision.

Every act is a public entry: the console's approve route, `run_send`,
`resume_send`, `release_deferred`, `worker.beat`, each with the send clock
passed in (`send_clock`, never the wall clock). The notice's expiry is moved
to the DATABASE's clock by construction, inside a wire call (the injected
clock), never by waiting. The wire is an in-process fake that declares
`open_send` on its class, as the real transport does, so `opened` asks it
first; it records each contact, each send and each opening closed unwritten.

Fixtures are fictional: example.edu mail, dialable 201-555-01xx numbers.
"""
import os
import pathlib
import sys
import unittest
from datetime import timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify.dispatch import EpochStale  # noqa: E402
from packages.spine.notify.provider import (  # noqa: E402
    SendNotAttempted, SendRefused)
from packages.spine.notify.send import (  # noqa: E402
    NOT_ATTEMPTED_BOUND, NOT_ATTEMPTED_PAST_BOUND, release_deferred,
    resume_send, run_send)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_withdrawn_fallback as wf  # noqa: E402

T1 = wf.T1
UNREACHABLE = "not attempted: the provider could not be reached"
PAST_BOUND = NOT_ATTEMPTED_BOUND + timedelta(minutes=1)


class Wire:
    """A seam that opens before it writes (`open_send` on the class, as
    `twilio_shape.TwilioShapedSms` declares it). `modes` maps an endpoint to
    `open` (default), `refused`, `unreachable` or `crash`; `on_open` and
    `on_send` map an endpoint to a callable run inside that call."""

    wire = "fake"

    def __init__(self, modes=None, on_open=None, on_send=None):
        self.modes = dict(modes or {})
        self.on_open, self.on_send = dict(on_open or {}), dict(on_send or {})
        self.contacted, self.sent, self.closed_unwritten = [], [], []

    def open_send(self, **kw):
        endpoint = kw["endpoint"]
        self.contacted.append(endpoint)
        if endpoint in self.on_open:
            self.on_open[endpoint]()
        mode = self.modes.get(endpoint, "open")
        if mode == "refused":
            raise SendRefused("the wire refused this endpoint")
        if mode == "unreachable":
            raise SendNotAttempted(UNREACHABLE)
        if mode == "crash":
            raise RuntimeError("the worker died at the wire")
        return _Open(self, kw)

    def send(self, **kw):
        return self.open_send(**kw).send()


class _Open:
    def __init__(self, wire, kw):
        self.wire, self.kw, self.written = wire, kw, False

    def send(self):
        endpoint = self.kw["endpoint"]
        self.written = True
        self.wire.sent.append(endpoint)
        if endpoint in self.wire.on_send:
            self.wire.on_send[endpoint]()
        return f"WR-{self.kw['client_ref'][:8]}"

    def close(self):
        if not self.written:
            self.wire.closed_unwritten.append(self.kw["endpoint"])


class Spent:
    """A beat budget already spent (`budget.SendBudget`'s one question)."""

    def spent(self):
        return True


class DispatchExpiryHandoff(unittest.TestCase):
    _wf = wf.WithdrawnFallback.__dict__
    _number, _drafted = _wf["_number"], _wf["_drafted"]
    _sign_in, _approve = _wf["_sign_in"], _wf["_approve"]
    _db_now, _notice_state = _wf["_db_now"], _wf["_notice_state"]
    _tasks = _wf["_tasks"]

    @classmethod
    def setUpClass(cls):
        # `test_withdrawn_fallback`'s campus, built here in sight of the
        # suite's own-database guard (`test_suite_integrity`)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        # the injected clock writes on a connection of its own, so it never
        # rides a transaction the drive holds
        cls.side = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.side.close)
        for conn in (cls.conn, cls.side):
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))
        with cls.conn.cursor() as cur:
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (#483)',"
                "'2026-11-26','the hand-over campus')", (wf.RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, wf.RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"h4"}'))
        cls._phone = iter(range(100, 200))

    # ── fixture ──────────────────────────────────────────────────────
    def _person(self, cur, ref, space, *, phone=True, email=True):
        """A resident of `space` with a phone (or none) and an email (or
        none) on the roster (`test_first_channel_she_has`'s own)."""
        cur.execute(
            "INSERT INTO spine.memberships (tenant_id, member_ref, "
            "entity_ref, relation, valid_from, source, as_of, "
            "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
            "'sis.housing',%s,%s)",
            (T1, ref, space, wf.NOW - timedelta(days=30),
             wf.NOW - timedelta(hours=1), wf.NOW))
        number = self._number() if phone else None
        contacts = ([("sms", number)] if phone else []) + (
            [("email", f"{ref}@example.edu")] if email else [])
        for channel, endpoint in contacts:
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s,%s,%s,%s,'sis.contacts',%s,%s)",
                (T1, ref, channel, endpoint, wf.NOW - timedelta(hours=1),
                 wf.NOW))
        return number

    def _people(self, urgency, people):
        """`people`: `{key: how}`, `how` as `wf._person` takes it. Refs sort
        in the keys' order, so the drive meets them in that order."""
        tag = wf._letters()
        refs = {k: f"{k}-{tag}" for k in people}
        notice, phone = self._drafted(urgency, {refs[k]: how
                                                for k, how in people.items()})
        return notice, refs, {k: phone[refs[k]] for k in people}

    def _armed(self, notice):
        self._approve(notice)
        worker._arm_approved(self.conn, tenant_id=T1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT outbox_id::text FROM spine.outbox WHERE "
                        "tenant_id = %s AND payload_ref->>'notice_id' = %s",
                        (T1, notice))
            return cur.fetchone()[0]

    def _send(self, notice, sms, mail=None, **kw):
        return run_send(self.conn, tenant_id=T1,
                        outbox_id=self._armed(notice), claimant="h4-wire",
                        adapter=sms, email_adapter=mail, **kw)

    def _clock_reaches(self, notice):
        """THE INJECTED CLOCK: the database's clock passes the notice's own
        expiry, from inside a wire call (the expiry is put a minute behind
        that clock, so an active notice's end, which reads the worker's own
        clock, meets it too)."""
        def reach():
            with self.side.cursor() as cur:
                cur.execute("UPDATE spine.notices SET expiry = "
                            "clock_timestamp() - interval '1 minute' "
                            "WHERE tenant_id = %s AND notice_id = %s",
                            (T1, notice))
        return reach

    @staticmethod
    def _mine(seen, endpoints):
        """What a wire saw of THIS test's endpoints: the class shares one
        database, and a release drives every due notice on the campus."""
        return [e for e in seen if e in set(endpoints)]

    def _rows(self, notice):
        """`{(ref, channel): (state, detail, delivery_id)}`."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT recipient_ref, channel, state, coalesce(detail,''), "
                "delivery_id::text FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s", (T1, notice))
            return {(m, c): (s, d, i) for m, c, s, d, i in cur.fetchall()}

    def _moves(self, delivery_id):
        """`[(from, to)]` sealed for one row, in record order."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT payload->>'from', payload->>'to' FROM "
                "spine.event_staging WHERE tenant_id = %s AND literal = "
                "'delivery.state_changed' AND payload->>'delivery_id' = %s "
                "ORDER BY staging_seq", (T1, delivery_id))
            return cur.fetchall()

    def _end(self):
        """The beat's expiry organ, as the next beat runs it."""
        return worker._expire(self.conn, tenant_id=T1)

    def _owed(self, notice):
        """`{ref: [reason]}` of the open tasks after the beat's last-inch
        organ."""
        worker._sweep(self.conn, tenant_id=T1, now=wf.NOW)
        return {m: [r for r, _, open_ in v if open_]
                for m, v in self._tasks(notice).items()}

    def _assert_never_handed_over(self, notice, ref, channel="sms"):
        state, detail, delivery = self._rows(notice)[(ref, channel)]
        self.assertNotIn(("queued", "sending"), self._moves(delivery),
                         "the record shows a hand-over that was not made "
                         "(H2)")
        return state, detail

    # ── H7, H8: a live notice is sent as #939 sends it ──────────────
    def test_a_a_LIVE_notice_one_opening_one_move_one_send_per_row(self):
        """H7, H8. Two residents, a live urgent notice, `run_send`: each
        phone is contacted once and sent once, nothing is closed unwritten,
        and each row is moved `queued → sending` exactly once."""
        s0 = self._db_now()
        notice, ref, phone = self._people("urgent", {
            "a": {"email": False}, "b": {"email": False}})
        sms = Wire()
        self._send(notice, sms, send_clock=s0)
        self.assertEqual(sorted(sms.contacted), sorted(phone.values()))
        self.assertEqual(sorted(sms.sent), sorted(phone.values()))
        self.assertEqual(sms.closed_unwritten, [])
        for k in "ab":
            state, _, delivery = self._rows(notice)[(ref[k], "sms")]
            self.assertEqual(state, "dispatched")
            self.assertEqual(self._moves(delivery),
                             [("queued", "sending"),
                              ("sending", "dispatched")], "H8")

    # ── H1, H2: expired at the row's turn ───────────────────────────
    def test_b_EXPIRED_at_her_turn_RUN_SEND_opens_no_wire_for_her(self):
        """H1, H2. The clock reaches the notice's expiry inside Ann's send;
        at Bo's turn the notice has expired. Bo's phone is never contacted,
        his row is never moved or sealed as handed over, and the drive
        refuses. The next beat's expiry organ ends the dispatch
        `dispatch_expired`, withdraws his row as never sent, and he is owed
        under `dispatch_expired`."""
        s0 = self._db_now()
        notice, ref, phone = self._people("urgent", {
            "a": {"email": False}, "b": {"email": False}})
        sms = Wire(on_send={phone["a"]: self._clock_reaches(notice)})
        with self.assertRaises(EpochStale):
            self._send(notice, sms, send_clock=s0)
        self.assertEqual(sms.contacted, [phone["a"]],
                         "the wire was contacted for a notice that had "
                         "expired at the row's turn (H1)")
        self.assertEqual(self._assert_never_handed_over(
            notice, ref["b"])[0], "queued")
        self.assertEqual(self._notice_state(notice), "dispatching")
        self._end()
        self.assertEqual(self._notice_state(notice), "dispatch_expired")
        state, detail = self._assert_never_handed_over(notice, ref["b"])
        self.assertEqual(state, "endpoint_suppressed")
        self.assertIn("never sent", detail)
        self.assertEqual(self._owed(notice)[ref["b"]], ["dispatch_expired"])

    # ── H3: expiring between the opening and the move ───────────────
    def test_c_EXPIRING_between_the_OPENING_and_the_MOVE(self):
        """H3. The clock reaches the expiry while Bo's wire is being opened.
        The move refuses under the parent lock; the opened wire is closed
        unwritten; nothing is sent to him and his row stays `queued`, never
        handed over; after the end he is owed under `dispatch_expired`."""
        s0 = self._db_now()
        notice, ref, phone = self._people("urgent", {
            "a": {"email": False}, "b": {"email": False}})
        sms = Wire(on_open={phone["b"]: self._clock_reaches(notice)})
        with self.assertRaises(EpochStale):
            self._send(notice, sms, send_clock=s0)
        self.assertEqual(sms.sent, [phone["a"]])
        self.assertEqual(sms.closed_unwritten, [phone["b"]],
                         "the opened wire was not closed unwritten (H3)")
        self.assertEqual(self._assert_never_handed_over(
            notice, ref["b"])[0], "queued")
        self._end()
        self.assertEqual(self._owed(notice)[ref["b"]], ["dispatch_expired"])

    # ── H11: refused at the opening, expired before the move ─────────
    def test_d_REFUSED_at_the_opening_and_EXPIRED_before_the_move(self):
        """H11. Ann's wire refuses at its opening, and the clock reaches the
        expiry in the same call. Her row is not failed: it was never handed
        over, and after the end she is owed under `dispatch_expired`."""
        s0 = self._db_now()
        notice, ref, phone = self._people("urgent", {"a": {"email": False}})
        sms = Wire(modes={phone["a"]: "refused"},
                   on_open={phone["a"]: self._clock_reaches(notice)})
        with self.assertRaises(EpochStale):
            self._send(notice, sms, send_clock=s0)
        self.assertEqual(self._assert_never_handed_over(
            notice, ref["a"])[0], "queued")
        self._end()
        self.assertEqual(self._owed(notice)[ref["a"]], ["dispatch_expired"])

    # ── H4, H5: unreachable, the bound, and the expiry ──────────────
    def _unreachable_first_pass(self, people):
        """A routine-free urgent notice whose wire could not be reached on
        its first pass: every row `queued`, the first one tried and the rest
        not, the notice active. Returns (notice, ref, phone, s0)."""
        s0 = self._db_now()
        notice, ref, phone = self._people("urgent", people)
        first = Wire(modes=dict.fromkeys(phone.values(), "unreachable"))
        out = self._send(notice, first, send_clock=s0)
        self.assertEqual(out["accepted"], 0)
        self.assertEqual(first.contacted, [phone[sorted(phone)[0]]])
        for k in phone:
            state, detail, _ = self._rows(notice)[(ref[k], "sms")]
            self.assertEqual((state, detail), ("queued", UNREACHABLE))
        self.assertEqual(self._notice_state(notice), "notice_active")
        return notice, ref, phone, s0

    def test_e_UNREACHABLE_then_EXPIRED_the_bound_does_not_fail_his_row(self):
        """H4, H6. Ann's and Zed's wire could not be reached on the first
        pass. Past the bound, the release reaches Ann's wire again, and the
        clock passes the expiry inside her send; at Zed's turn (his wire
        still unreachable) the notice has expired. His wire is not
        contacted, his row is not failed by the bound and never handed over;
        the end withdraws it as never sent. (Who is owed after this end is
        not the transition's question: the notice activated after the first
        pass, so its clock ends it `expired`; the module's note H13.)"""
        notice, ref, phone, s0 = self._unreachable_first_pass(
            {"a": {"email": False}, "z": {"email": False}})
        # the drive meets rows in recipient order: Ann, then Zed
        later = Wire(modes={phone["a"]: "open", phone["z"]: "unreachable"},
                     on_send={phone["a"]: self._clock_reaches(notice)})
        released = release_deferred(self.conn, tenant_id=T1, adapter=later,
                                    send_clock=s0 + PAST_BOUND)
        mine = [r for r in released if r["notice_id"] == notice]
        self.assertEqual(len(mine), 1)
        self.assertIn("epoch_refused", mine[0])
        self.assertEqual(self._mine(later.contacted, phone.values()),
                         [phone["a"]],
                         "the wire was contacted for an expired notice (H1)")
        state, detail = self._assert_never_handed_over(notice, ref["z"])
        self.assertEqual(state, "queued", "the bound failed a row whose "
                         "notice had expired first (H4)")
        self.assertNotIn(NOT_ATTEMPTED_PAST_BOUND, detail)
        self._end()
        state, detail = self._assert_never_handed_over(notice, ref["z"])
        self.assertEqual(state, "endpoint_suppressed")
        self.assertIn("never sent", detail)

    def test_e2_UNREACHABLE_then_EXPIRED_in_ONE_pass_both_are_owed(self):
        """H4. In one pass: Ann's wire cannot be reached, and the clock
        passes the expiry while it is being tried; at Zed's turn the notice
        has expired. Neither row is failed or handed over, the activation
        never comes, and the end ends the dispatch `dispatch_expired`: both
        are owed, once each, under `dispatch_expired`."""
        s0 = self._db_now()
        notice, ref, phone = self._people("urgent", {
            "a": {"email": False}, "z": {"email": False}})
        sms = Wire(modes=dict.fromkeys(phone.values(), "unreachable"),
                   on_open={phone["a"]: self._clock_reaches(notice)})
        with self.assertRaises(EpochStale):
            self._send(notice, sms, send_clock=s0)
        self.assertEqual(sms.contacted, [phone["a"]], "H1")
        for k in "az":
            self.assertEqual(self._assert_never_handed_over(
                notice, ref[k])[0], "queued", "H4")
        self._end()
        self.assertEqual(self._notice_state(notice), "dispatch_expired")
        owed = self._owed(notice)
        self.assertEqual({k: owed.get(ref[k]) for k in "az"},
                         {"a": ["dispatch_expired"],
                          "z": ["dispatch_expired"]})

    def test_f_UNREACHABLE_past_the_bound_EXPIRING_before_the_bound_moves(
            self):
        """H4. Past the bound, the clock reaches the expiry while Ann's wire
        is being tried (it stays unreachable). The bound's move refuses
        under the parent lock: her row is not failed and never handed over."""
        notice, ref, phone, s0 = self._unreachable_first_pass(
            {"a": {"email": False}})
        later = Wire(modes={phone["a"]: "unreachable"},
                     on_open={phone["a"]: self._clock_reaches(notice)})
        released = release_deferred(self.conn, tenant_id=T1, adapter=later,
                                    send_clock=s0 + PAST_BOUND)
        self.assertIn("epoch_refused",
                      [r for r in released if r["notice_id"] == notice][0])
        state, _ = self._assert_never_handed_over(notice, ref["a"])
        self.assertEqual(state, "queued", "the bound failed a row whose "
                         "notice expired before the bound's move (H4)")

    def test_g_the_BOUND_FIRST_then_the_EXPIRY_one_outcome_once(self):
        """H5, H8. Past the bound on a live notice, Ann's and Bo's
        unreachable rows are each failed once (#939: each human is asked at
        once), and the release reports no refusal: a failed row is never
        moved again and does not stop the next one. The clock then passes
        the expiry and the end comes: each row stays failed with the
        bound's words, and each person holds one open task, not two."""
        notice, ref, phone, s0 = self._unreachable_first_pass(
            {"a": {"email": False}, "b": {"email": False}})
        later = Wire(modes=dict.fromkeys(phone.values(), "unreachable"))
        released = release_deferred(self.conn, tenant_id=T1, adapter=later,
                                    send_clock=s0 + PAST_BOUND)
        self.assertEqual([r for r in released if r["notice_id"] == notice],
                         [{"notice_id": notice, "accepted": 0, "failed": 2,
                           "ambiguous": 0, "unroutable": 0, "withheld": 0}],
                         "H8: a failed row was moved again")
        moves = {}
        for k in "ab":
            state, detail, moves[k] = self._rows(notice)[(ref[k], "sms")]
            self.assertEqual((state, detail),
                             ("failed", NOT_ATTEMPTED_PAST_BOUND))
            self.assertEqual(len(self._owed(notice)[ref[k]]), 1)
        self._clock_reaches(notice)()
        self._end()
        for k in "ab":
            self.assertEqual(self._rows(notice)[(ref[k], "sms")][:2],
                             ("failed", NOT_ATTEMPTED_PAST_BOUND))
            self.assertEqual(self._moves(moves[k]),
                             [("queued", "sending"), ("sending", "failed")],
                             "H8")
            self.assertEqual(len(self._owed(notice)[ref[k]]), 1,
                             "the person was tasked twice (H5)")

    # ── H6: the resume and the beat ask the same question ───────────
    def test_h_RESUME_SEND_opens_no_wire_for_an_expired_notice(self):
        """H6. A worker died at Ann's wire before any row moved: the notice
        is stranded `dispatching`. The resume sends Ann; the clock reaches
        the expiry inside her send; Bo's phone is never contacted."""
        s0 = self._db_now()
        notice, ref, phone = self._people("urgent", {
            "a": {"email": False}, "b": {"email": False}})
        with self.assertRaises(RuntimeError):
            self._send(notice, Wire(modes={phone["a"]: "crash"}),
                       send_clock=s0)
        self.assertEqual(self._notice_state(notice), "dispatching")
        sms = Wire(on_send={phone["a"]: self._clock_reaches(notice)})
        with self.assertRaises(EpochStale):
            resume_send(self.conn, tenant_id=T1, notice_id=notice,
                        adapter=sms, send_clock=s0)
        self.assertEqual(sms.contacted, [phone["a"]],
                         "the resume contacted the wire for an expired "
                         "notice (H6)")
        self.assertEqual(self._assert_never_handed_over(
            notice, ref["b"])[0], "queued")

    def test_i_the_BEAT_mid_beat_expiry_opens_no_wire_and_the_next_ends_it(
            self):
        """H6. The beat itself: the clock reaches the expiry inside Ann's
        send, so the dispatch organ refuses the notice at Bo's turn (no
        contact), and the next beat ends it `dispatch_expired` with Bo
        owed."""
        s0 = self._db_now()
        notice, ref, phone = self._people("urgent", {
            "a": {"email": False}, "b": {"email": False}})
        self._approve(notice)
        sms = Wire(on_send={phone["a"]: self._clock_reaches(notice)})
        out = worker.beat(self.conn, tenant_id=T1, adapter=sms,
                          email_adapter=Wire(), now=wf.NOW, send_clock=s0)
        self.assertNotIn("dispatch", out["errors"], out["errors"])
        self.assertEqual([e for e in sms.contacted if e in phone.values()],
                         [phone["a"]], "H6")
        # #945 (the founder's R2 A, "Queue now", and R1 A's one order): the
        # beat mints the approval and drives its rows in the one order, so
        # the refusal at Bo's turn is the order's, told once on the notice's
        # one `dispatched` entry; the mint itself was not refused.
        entries = [d for d in out["dispatch"]["dispatched"]
                   if d.get("notice_id") == notice]
        self.assertEqual(len(entries), 1, out["dispatch"])
        self.assertIn("epoch_refused", entries[0], out["dispatch"])
        self.assertEqual(out["dispatch"]["refused"], [], out["dispatch"])
        out = worker.beat(self.conn, tenant_id=T1, adapter=Wire(),
                          email_adapter=Wire(), now=wf.NOW,
                          send_clock=s0 + timedelta(minutes=1))
        self.assertEqual(self._notice_state(notice), "dispatch_expired")
        self.assertEqual(self._owed(notice)[ref["b"]], ["dispatch_expired"])

    # ── H9: the stagger's row and #905's first-position row ─────────
    def test_j_a_STAGGERED_email_released_after_the_expiry_opens_no_wire(
            self):
        """H6, H9. An elevated notice: each text at the send, each email 15
        minutes behind it. At the release the clock reaches the expiry
        inside Ann's email; Bo's email is never contacted, never handed
        over, and carries the release's refusal."""
        s0 = self._db_now()
        notice, ref, phone = self._people("elevated", {"a": {}, "b": {}})
        self._send(notice, Wire(), Wire(), send_clock=s0)
        mail_a, mail_b = (f"{ref[k]}@example.edu" for k in "ab")
        mail = Wire(on_send={mail_a: self._clock_reaches(notice)})
        released = release_deferred(self.conn, tenant_id=T1, adapter=Wire(),
                                    email_adapter=mail,
                                    send_clock=s0 + timedelta(minutes=15))
        self.assertIn("epoch_refused",
                      [r for r in released if r["notice_id"] == notice][0])
        self.assertEqual(self._mine(mail.contacted, [mail_a, mail_b]),
                         [mail_a], "H9")
        state, detail = self._assert_never_handed_over(notice, ref["b"],
                                                       "email")
        self.assertEqual(state, "queued")
        self.assertIn("release refused", detail)

    def test_k_FIRST_CHANNEL_SHE_HAS_live_goes_at_the_send(self):
        """H9 (control). An elevated notice; Cy has no phone. Her email is
        her first channel and goes at the send (#905), through the same
        opening and move."""
        s0 = self._db_now()
        notice, ref, phone = self._people("elevated", {
            "a": {}, "c": {"phone": False}})
        sms, mail = Wire(), Wire()
        self._send(notice, sms, mail, send_clock=s0)
        mail_c = f"{ref['c']}@example.edu"
        self.assertEqual(mail.sent, [mail_c])
        self.assertEqual(self._rows(notice)[(ref["c"], "email")][0],
                         "dispatched")

    def test_l_FIRST_CHANNEL_SHE_HAS_after_the_expiry_opens_no_wire(self):
        """H9. The same notice, and the clock reaches the expiry inside
        Ann's text: Cy's email, due at the send, is never contacted and
        never handed over."""
        s0 = self._db_now()
        notice, ref, phone = self._people("elevated", {
            "a": {}, "c": {"phone": False}})
        sms = Wire(on_send={phone["a"]: self._clock_reaches(notice)})
        mail = Wire()
        with self.assertRaises(EpochStale):
            self._send(notice, sms, mail, send_clock=s0)
        self.assertEqual(mail.contacted, [], "H9")
        self.assertEqual(self._assert_never_handed_over(
            notice, ref["c"], "email")[0], "queued")

    # ── H10: the budget ─────────────────────────────────────────────
    def test_m_a_SPENT_budget_hands_nothing_over(self):
        """H10. `run_send` with the beat's budget already spent: no wire is
        contacted, every row stays `queued` and is counted `over_budget`."""
        s0 = self._db_now()
        notice, ref, phone = self._people("urgent", {
            "a": {"email": False}, "b": {"email": False}})
        sms = Wire()
        out = self._send(notice, sms, send_clock=s0, budget=Spent())
        self.assertEqual(sms.contacted, [])
        self.assertEqual(out.get("over_budget"), 2, out)
        for k in "ab":
            self.assertEqual(self._rows(notice)[(ref[k], "sms")][0], "queued")

    # ── H12: one clock for the drive and the end ────────────────────
    def test_n_the_TURN_reads_the_DATABASE_clock_not_the_send_clock(self):
        """H12. The send clock is an hour BEHIND the database's (a beat that
        read its clock long ago); the clock reaches the expiry inside Ann's
        send. Bo's turn reads the database's clock, the one the end reads,
        so his wire is not contacted although the send clock is still before
        the expiry."""
        s0 = self._db_now() - timedelta(hours=1)
        notice, ref, phone = self._people("urgent", {
            "a": {"email": False}, "b": {"email": False}})
        sms = Wire(on_send={phone["a"]: self._clock_reaches(notice)})
        with self.assertRaises(EpochStale):
            self._send(notice, sms, send_clock=s0)
        self.assertEqual(sms.contacted, [phone["a"]], "H12")


if __name__ == "__main__":
    unittest.main()
