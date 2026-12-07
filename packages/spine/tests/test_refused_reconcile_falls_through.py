"""#891 · A RECONCILE THE SCHEMA REFUSES NEVER STRANDS A TEXT.

Her text's transport died after the bytes left, and the record says its
outcome is unknown. Each beat asks the provider's message list, which says it
holds the send, and the reconcile asks the schema to move her row onto its
channel's accept rung (`send._ACCEPT_STATE`). When code and schema were
deployed out of step (new code on 0130's guard, or the code from before #512
on 0144's), the schema refuses that move. Until #891 the refusal was counted
and the row was selected again on the next beat, for ever: never resent, and,
because an ambiguous row not yet resent is live, nobody was asked to reach
her. The cure: a refused accept goes on, in the same pass, down the window's
own road (wait inside the reconciliation window, one resend through the
drive past it, then `outcome_unknown` for a named human; ruling 131).

THE ORACLE. Every witness here drives two people who are alike in everything
but one thing: the provider's list answers for HER send, and never for her
TWIN's. The twin walks main's road unchanged (a list that never answers), on
the same beats, the same clocks, the same notice. Where the schema refuses
her accept, she must end exactly as he does (the same texts, row, tasks and
pages); only her resend's sentence differs, and it says why.

Failure modes, named before the code:
  F1  the refused accept loops: ambiguous, never resent, nobody tasked (the
      three marks of #891);
  F2  a concurrent win (`EpochStale`, counted `raced`) taken for a refusal;
  F3  only one of the two refusal classes falls through (a plain RAISE is
      `RaiseException`; ERRCODE 23514 is `CheckViolation`);
  F4  the fall-through decides from a fresh read, not the loop's own (a
      second resend, or a wrong count, under two reconcilers);
  F5  a typed window or bound in the fall-through;
  F6  the fall-through's resend writes today's sentence, a false one, or a
      fragment the last-inch sweep reads as an ending;
  F7  a refused move writes a receipt, an accept moment or a clock;
  F8  a refused resend inside the fall-through stops the loop for the rows
      after it;
  F9  one row's refusal carried to the next row of the same pass;
  F10 a second rung tried (`gateway_accepted` written from a list: ruling
      161);
  F11 she ends otherwise than her twin (texts, rows, tasks, pages), on any
      channel, guard, writer, fate or shape, or for a high-need person, a
      confession, a person whose email is still live;
  F12 a frozen campus sends; an ended notice resends; another campus's row
      is touched; a lookup that raises leaves the window's road.

Every act is a public entry where one exists: a signed seat approves,
resolves and freezes through the console's routes, `worker.beat` sends,
sweeps, reconciles and pages, the signed escalations list is what a stranger
reads. The two-reconciler witnesses call `send.reconcile_ambiguous` (the
beat's own organ) on two connections, as AC-10's do. Shapes no door makes are
seated and say so. The guard each row meets is ASKED, never retyped: one
UPDATE in a transaction rolled back. The campus and its helpers are
`test_withdrawn_fallback`'s and `test_sms_accept_is_dispatched`'s, borrowed
whole (never inherited, so their tests do not run here).

Fixtures are fictional: example.edu mail, dialable 201-555-01xx numbers.
"""
import pathlib
import sys
import threading
import unittest
import uuid
from datetime import timedelta
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.errors import CheckViolation, RaiseException  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import restore_reach  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.sms import SendAmbiguous  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# Modules, not their classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_sms_accept_is_dispatched as sa  # noqa: E402
from packages.spine.tests import test_withdrawn_fallback as wf  # noqa: E402

T1 = wf.T1
#: Another campus, seated (no door makes a second tenant here).
T2 = "00000000-0000-4000-8000-0000000000c9"
#: The writer from before #512, patched in exactly as the marks and W13 do.
OLD_WRITER = {"sms": "gateway_accepted"}
LOGGER = "packages.spine.notify.send"
#: The shapes a channel's person may take in the table. A channel added to
#: `send._ACCEPT_STATE` with no row here fails the table until its row is
#: decided.
SHAPES = {"sms": ("sms_only", "no_email"), "email": ("both",)}


def _minutes():
    return int(send_mod.RECONCILIATION_WINDOW.total_seconds() // 60)


def _todays_detail():
    return ("resent on ambiguity: no provider evidence within the "
            f"{_minutes()}-minute reconciliation window")


def _fallen_detail():
    return ("resent on ambiguity: the provider's message list holds this "
            "send but the schema refused to record it, so it was resent "
            f"after the {_minutes()}-minute reconciliation window")


def _refused_line(delivery_id, said):
    return (f"ERROR:{LOGGER}:reconcile: the schema refused the reconcile's "
            f"accept move of delivery {delivery_id}, and the row went down "
            f"the window's road: {said}")


def _unknown():
    return timedelta(seconds=send_mod.SEND_UNKNOWN_SECONDS + 1)


def _steps():
    """The send, a beat inside the window, the resend's beat, and two
    after it (the second is where a stuck `sending` is swept, W13)."""
    u, w = _unknown(), send_mod.RECONCILIATION_WINDOW
    return (timedelta(0), u, w + u, w + 2 * u, w + 3 * u)


def _connect():
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
    return conn


def _reinstall_0130(conn):
    """0130's guard function, read from its own file, as the marks do: the
    schema new code meets when it is deployed before 0144."""
    law = (db_util.REPO / "db" / "migrations"
           / "0130_an_ambiguous_send_reconciles_or_resends.sql").read_text()
    start = law.index(
        "CREATE OR REPLACE FUNCTION spine.delivery_moves_are_lawful()")
    with conn.cursor() as cur:
        cur.execute(law[start:law.index("END $$;", start) + len("END $$;")])


class Wire:
    """One seam, SMS or email, whose transport dies after the bytes left on
    the first send to each endpoint (unless it is in `took`, whose sends
    are all taken). The second send to an endpoint is lost again (`fate`
    "lost") or taken ("taken"). Its message list answers only
    for sends to the endpoints in `answers` (hers), and only while
    `listing`; with `raises`, asking about hers raises instead. `on_ask`,
    when set, runs once, at the first question of a beat."""

    wire = "fake"

    def __init__(self, fate, answers=(), *, raises=False, listing=True,
                 took=()):
        self.fate, self.answers, self.took = fate, set(answers), set(took)
        self.raises, self.listing, self.on_ask = raises, listing, None
        self.sent, self.to, self.asked = [], {}, []

    def send(self, *, endpoint, body, client_ref, subject=None):
        self.sent.append(endpoint)
        self.to[client_ref] = endpoint
        if endpoint in self.took or (self.fate == "taken"
                                     and self.sent.count(endpoint) > 1):
            return f"SENT-{uuid.uuid4().hex}"
        raise SendAmbiguous("the transport died after the bytes left")

    def lookup(self, *, client_ref):
        self.asked.append(client_ref)
        if self.on_ask is not None:
            ask, self.on_ask = self.on_ask, None
            ask()
        if self.listing and self.to.get(client_ref) in self.answers:
            if self.raises:
                raise RuntimeError("the provider's message list is down")
            return f"LIST-{client_ref}"
        return None


class Walk:
    """What one walk of her and her twin left: the notice, its card, the
    two people, their endpoints, the wire, the first send clock, and each
    beat's reading of both."""

    def __init__(self, **kw):
        self.__dict__.update(kw)


class _Campus:
    """Helpers only (no tests): the campus, the walk, the readings."""

    _wf = wf.WithdrawnFallback.__dict__
    _sa = sa.SmsAcceptIsDispatched.__dict__
    _number, _person, _drafted = _wf["_number"], _wf["_person"], _wf["_drafted"]
    _sign_in, _approve, _resolve = (_wf["_sign_in"], _wf["_approve"],
                                    _wf["_resolve"])
    _db_now, _tasks, _escalations = (_wf["_db_now"], _wf["_tasks"],
                                     _wf["_escalations"])
    _card, _seals = _sa["_card"], _sa["_seals"]
    _pages_for, _oncall = _sa["_pages_for"], _sa["_oncall"]

    # ── the guard, asked ─────────────────────────────────────────────────
    def _guard_says(self, *, notice=None, channel=None, delivery=None,
                    rung, receipt=None):
        """Ask the guard installed in THIS database whether the reconcile's
        accept move is admitted, moving a row exactly as `_move` writes it
        (the rung, the list's receipt, the accept moment), in a transaction
        rolled back. The row is `delivery` itself, or a probe row of
        `notice` and `channel` seated ambiguous (with `receipt` already on
        it when given). Returns None when admitted, else the refusal's own
        sentence."""
        endpoint = "+12015550142" if channel == "sms" else "probe@example.edu"
        try:
            with self.conn.transaction(force_rollback=True), \
                    self.conn.cursor() as cur:
                if delivery is None:
                    cur.execute(
                        "INSERT INTO spine.delivery_projections (tenant_id, "
                        "notice_id, recipient_ref, channel, endpoint, state, "
                        "receipt_ref) VALUES (%s,%s,%s,%s,%s,"
                        "'outcome_ambiguous',%s) RETURNING delivery_id::text",
                        (T1, notice, f"rf-probe-{wf._letters()}", channel,
                         endpoint, receipt))
                    delivery = cur.fetchone()[0]
                cur.execute(
                    "UPDATE spine.delivery_projections SET state = %s, "
                    "receipt_ref = COALESCE(%s, receipt_ref), "
                    "accepted_at = COALESCE(accepted_at, now()), "
                    "updated_at = now() WHERE tenant_id = %s "
                    "AND delivery_id = %s",
                    (rung, f"LIST-{delivery}", T1, delivery))
        except (CheckViolation, RaiseException) as exc:
            return exc.diag.message_primary
        return None

    # ── the readings ─────────────────────────────────────────────────────
    def _reading(self, notice, who, channel, wire, endpoint, s0):
        """One person's row and follow-up, as clock offsets from the first
        send, so two people sent at one clock compare equal."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT delivery_id::text, state, attempt_count, receipt_ref, "
                "accepted_at, updated_at FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s AND "
                "recipient_ref = %s AND channel = %s",
                (T1, notice, who, channel))
            row = cur.fetchone()
        if row is None:
            return None, None
        delivery, state, attempts, receipt, accepted, updated = row
        return delivery, {
            "sent": wire.sent.count(endpoint), "state": state,
            "attempts": attempts,
            "receipt": None if receipt is None else receipt.split("-", 1)[0],
            "accepted": None if accepted is None else accepted - s0,
            "updated": updated - s0,
            "tasks": self._tasks(notice).get(who, []),
            "paged": self._pages_for(notice).count(who)}

    def _moves(self, card, delivery):
        """Her row's sealed moves: (from, to, detail)."""
        return [(p["from"], p["to"], p.get("detail"))
                for p in self._seals(card, "delivery.state_changed")
                if p["delivery_id"] == delivery]

    def _resends(self, card, delivery):
        return [m[2] for m in self._moves(card, delivery)
                if m[:2] == ("outcome_ambiguous", "queued")]

    # ── the walk ─────────────────────────────────────────────────────────
    def _walk(self, *, answers, channel="sms", shape="sms_only",
              fate="lost", urgency="urgent", high_need=False, ago=45,
              steps=None, listing_from=0, before=None, window_at=None):
        """One person, alone on her own notice and her own wire, drafted,
        approved at the console, and walked through `worker.beat` at the
        send clocks `steps` after a first send `ago` minutes back. With
        `answers`, the provider's list answers for her send (from beat
        `listing_from` on); without, it never does (main's road).
        `before(i, walk)` runs before beat i. Each person walks alone
        because a refused accept in the drive stops the rest of that beat's
        release (`_drive_queued`, W13's shape; not this change's), so two
        people on one beat could part for a reason that is not theirs."""
        who = f"rf-{'her' if answers else 'twin'}-{wf._letters()}"
        notice, phones = self._drafted(urgency, {who: {
            "email": shape == "both", "high_need": high_need}})
        self._approve(notice)
        end = phones[who] if channel == "sms" else f"{who}@example.edu"
        wire = Wire(fate, answers={end} if answers else (),
                    listing=listing_from == 0)
        sms = wire if channel == "sms" else wf.Phones()
        mail = (wire if channel == "email"
                else None if shape == "sms_only" else wf.Mail())
        s0 = self._db_now() - timedelta(minutes=ago)
        walk = Walk(notice=notice, card=self._card(notice), who=who, end=end,
                    wire=wire, sms=sms, mail=mail, s0=s0, channel=channel,
                    beats=[], id=None, outs=[])
        for i, step in enumerate(steps or _steps()):
            if i == listing_from:
                wire.listing = True
            if before is not None:
                before(i, walk)
            walk.outs.append(self._beat_at(walk, s0 + step,
                                           window_at=window_at))
            walk.id, reading = self._reading(notice, who, channel, wire, end,
                                             s0)
            walk.beats.append(reading)
        return walk

    def _pair(self, **kw):
        """Her walk, then her twin's: the same shape, the same steps, the
        same seating; only the list's answer differs."""
        return self._walk(answers=True, **kw), self._walk(answers=False, **kw)

    def _beat_at(self, walk, clock, **kw):
        out = worker.beat(self.conn, tenant_id=T1, adapter=walk.sms,
                          email_adapter=walk.mail, now=wf.NOW,
                          send_clock=clock, **kw)
        self.assertNotIn("last_inch", out["errors"], out["errors"])
        return out

    def _as_her_twin(self, her, twin, *, detail=None):
        """THE ORACLE: at every beat she reads exactly as her twin, whose
        list never answers (main's road); each resend of hers says
        `detail` (the fall-through's sentence by default) and each of his
        says today's; no move of hers leaves ambiguity for an accept rung
        (the refused rung, or any second one)."""
        self.assertEqual(len(her.beats), len(twin.beats))
        for i, (mine, his) in enumerate(zip(her.beats, twin.beats)):
            self.assertEqual(mine, his, f"beat {i}: she and her twin parted")
        self.assertEqual(
            [m for m in self._moves(her.card, her.id)
             if m[0] == "outcome_ambiguous" and m[1] != "queued"], [],
            "an accept rung was written from the provider's list")
        resent = self._resends(her.card, her.id)
        self.assertEqual(resent, [detail or _fallen_detail()]
                         * len(self._resends(twin.card, twin.id)))
        self.assertEqual(self._resends(twin.card, twin.id),
                         [_todays_detail()] * len(resent))
        return her.beats[-1]

    def _ends_reached_or_followed_up(self, her, twin, *, high_need=False):
        """Where the edge is refused: at most two texts; then her resend
        was taken (`dispatched`), or she is on the signed list under
        `outcome_unknown`, exactly as her twin is."""
        last = her.beats[-1]
        self.assertLessEqual(last["sent"], 2)
        mine = self._escalations(her.notice)[1].get(her.who)
        his = self._escalations(twin.notice)[1].get(twin.who)
        self.assertEqual(mine, his)
        if last["state"] != "dispatched":
            self.assertEqual(
                (last["state"], mine),
                ("outcome_ambiguous", ("outcome_unknown", high_need,
                                       wf.OWNER, "notice_active")))
        return last

    # ── the table ────────────────────────────────────────────────────────
    def _table(self):
        """Every channel of `send._ACCEPT_STATE` (imported) × the writer
        (today's; the old SMS rung patched in) × the resend's fate × the
        person's shape, on this class's guard. Each row asks the guard
        whether the reconcile's accept is admitted, then walks her (and,
        where refused, her twin) through the beat."""
        self.assertEqual(set(send_mod._ACCEPT_STATE) - set(SHAPES), set(),
                         "a channel this table has no row for: decide it")
        walked = {"admitted": [], "refused": []}
        for channel in sorted(send_mod._ACCEPT_STATE):
            for writer in ("today", "old"):
                for fate in ("lost", "taken"):
                    for shape in SHAPES[channel]:
                        key = (channel, writer, fate, shape)
                        with self.subTest(row=key):
                            road = self._row_of_table(channel, writer, fate,
                                                      shape)
                            walked[road].append(key)
        self.assertTrue(walked["admitted"] and walked["refused"], walked)
        return walked

    def _row_of_table(self, channel, writer, fate, shape):
        patch = OLD_WRITER if writer == "old" else {}
        kw = {"channel": channel, "shape": shape, "fate": fate}
        with mock.patch.dict(send_mod._ACCEPT_STATE, patch):
            rung = send_mod._ACCEPT_STATE[channel]
            admitted = []

            def ask(i, walk):
                if i == 0:
                    admitted.append(self._guard_says(
                        notice=walk.notice, channel=channel, rung=rung)
                        is None)
            her = self._walk(answers=True, before=ask, **kw)
            if admitted[0]:
                # RECONCILED, ONE TEXT, AS ON MAIN.
                last = her.beats[-1]
                self.assertEqual((last["state"], last["sent"],
                                  last["receipt"], last["attempts"]),
                                 (rung, 1, "LIST", 1))
                self.assertEqual(
                    [m[:2] for m in self._moves(her.card, her.id)
                     if m[0] == "outcome_ambiguous"],
                    [("outcome_ambiguous", rung)])
                return "admitted"
            twin = self._walk(answers=False, **kw)
        self._as_her_twin(her, twin)
        last = self._ends_reached_or_followed_up(her, twin)
        self.assertEqual(last["sent"], 2, "she was never resent")
        return "refused"


class OldGuard(_Campus, unittest.TestCase):
    """New code before its migration: 0130's guard reinstalled in this
    class's own database (`outcome_ambiguous → dispatched` on SMS is
    refused there)."""

    @classmethod
    def setUpClass(cls):
        cls._wf["setUpClass"].__func__(cls)
        _reinstall_0130(cls.conn)

    def test_T1_every_row_of_the_table_on_0130(self):
        """The receiving side's table on 0130: where the guard admits the
        accept (email; the old writer's `gateway_accepted`, the world before
        ruling 161, the control) she is reconciled with one text; where it
        refuses (SMS under today's writer) she ends as her twin."""
        walked = self._table()
        self.assertIn(("sms", "today", "lost", "sms_only"), walked["refused"])

    def test_R3_the_same_beat_replayed_at_the_same_clock(self):
        """The resend's beat run twice more at its own clock: no third text
        and no second resend, for her or her twin."""
        u, w = _unknown(), send_mod.RECONCILIATION_WINDOW
        her, twin = self._pair(steps=(timedelta(0), u, w + u, w + u, w + u))
        last = self._as_her_twin(her, twin)
        self.assertEqual(last["sent"], 2)
        self.assertEqual(self._resends(her.card, her.id), [_fallen_detail()])

    def test_R4_a_RESET_count_is_refused_BY_NAME_and_the_loop_goes_on(self):
        """`attempt_count` is a named ceiling a writer may reset (seated
        here, and said). Her exhausted row, reset to 0: her accept is
        refused, the fall-through's resend is refused by 0130's once-bound
        and counted `refused` (a WARNING with her delivery id), the person
        after her in the same pass is still resent, and she keeps her
        follow-up."""
        her = self._walk(answers=True)
        self.assertEqual(her.beats[-1]["tasks"],
                         [("outcome_unknown", False, True)])
        # the person after her: a later notice, sent later, so the pass
        # reaches her row first (ORDER BY updated_at)
        later = f"rf-later-{wf._letters()}"
        notice2, phones2 = self._drafted("urgent", {later: {"email": False}})
        self._approve(notice2)
        s1 = her.s0 + send_mod.RECONCILIATION_WINDOW + 4 * _unknown()
        self._beat_at(her, s1)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET "
                        "attempt_count = 0 WHERE tenant_id = %s AND "
                        "delivery_id = %s", (T1, her.id))
        clock = s1 + send_mod.RECONCILIATION_WINDOW + _unknown()
        with self.assertLogs(LOGGER, level="WARNING") as logged:
            out = self._beat_at(her, clock)
        counts = out["dispatch"]["reconcile"]
        self.assertNotIn("error", counts, counts)
        self.assertGreaterEqual(counts["refused"], 1, counts)
        self.assertTrue([m for m in logged.output if m.startswith(
            f"WARNING:{LOGGER}:reconcile: the schema refused the resend of "
            f"delivery {her.id}: ")], logged.output)
        self.assertEqual(her.wire.sent.count(phones2[later]), 2,
                         "the person after the refused resend was never "
                         "reached")
        self._beat_at(her, clock + _unknown())
        self.assertEqual(self._tasks(her.notice)[her.who],
                         [("outcome_unknown", False, True)])
        self.assertEqual(self._resends(her.card, her.id), [_fallen_detail()])

    def test_R5_a_FROZEN_campus_sends_nothing_and_the_thaw_resends(self):
        """A seat throws the campus freeze before the resend's beat and
        lifts it after: nothing is sent while frozen; the resend leaves at
        the thaw; she and her twin walk alike."""
        u, w = _unknown(), send_mod.RECONCILIATION_WINDOW

        def freeze(i, walk):
            if i in (2, 3):
                self._sign_in()
                r = self.client.post(
                    "/api/console/send-posture/freeze" if i == 2 else
                    "/api/console/send-posture/freeze/lift",
                    json={"reason": "a burst main" if i == 2
                          else "the main is capped"})
                self.assertEqual(r.status_code, 200, r.text)
        her, twin = self._pair(steps=(timedelta(0), u, w + u, w + 2 * u,
                                      w + 3 * u, w + 4 * u), before=freeze)
        self._as_her_twin(her, twin)
        self.assertEqual(her.beats[2]["sent"], 1,
                         "a text left while the campus was frozen")
        self.assertEqual(her.beats[-1]["sent"], 2)

    def _ended_between(self, end):
        """The notice ends at the first question the resend's beat asks
        the provider's list: after her refusal is decided, before her
        resend. Nothing is resent, nothing sealed, nothing sent."""
        def arm(i, walk):
            if i == 2:
                walk.wire.on_ask = lambda: end(walk.notice)
        her, twin = self._pair(before=arm)
        last = self._as_her_twin(her, twin)
        self.assertEqual((last["sent"], last["state"], last["attempts"]),
                         (1, "outcome_ambiguous", 1))
        self.assertEqual(self._resends(her.card, her.id), [])

    def test_R6a_a_notice_RESOLVED_between_the_refusal_and_the_resend(self):
        self._ended_between(self._resolve)

    def test_R6b_a_notice_EXPIRED_between_the_refusal_and_the_resend(self):
        def expire(notice):
            # Seated, and said: its own clock reaching the database's.
            with _connect() as other:
                other.execute("UPDATE spine.notices SET expiry = now() - "
                              "interval '1 second' WHERE tenant_id = %s "
                              "AND notice_id = %s", (T1, notice))
        self._ended_between(expire)

    def test_R7_her_LIVE_EMAIL_tasks_her_exactly_when_main_does(self):
        """Her email was taken; her text is ambiguous and the list holds
        it. Her follow-up opens on the same beat as her twin's, and not
        before her last channel closes."""
        u, w = _unknown(), send_mod.RECONCILIATION_WINDOW
        her, twin = self._pair(shape="both", ago=75, steps=(
            timedelta(0), u, w + u, w + 2 * u, w + 3 * u,
            timedelta(minutes=61), timedelta(minutes=75)))
        last = self._as_her_twin(her, twin)
        self.assertNotEqual(last["tasks"], [], "nobody ever reached for her")

    def test_R8_a_HIGH_NEED_person_is_PAGED_ONCE(self):
        self._oncall()
        u, w = _unknown(), send_mod.RECONCILIATION_WINDOW
        her, twin = self._pair(high_need=True, window_at=sa._DAYTIME, steps=(
            timedelta(0), u, w + u, w + 2 * u, w + 3 * u, w + 4 * u))
        last = self._as_her_twin(her, twin)
        self._ends_reached_or_followed_up(her, twin, high_need=True)
        self.assertEqual((last["paged"], last["tasks"]),
                         (1, [("outcome_unknown", True, True)]))

    def test_R9_a_CONFESSION_keeps_its_immediate_task(self):
        """O4's shape (no email on file) on a confession: R1 tasks her at
        once through her surviving suppression, while her text is still
        ambiguous, exactly as her twin; the fall-through moves neither."""
        def confess(i, walk):
            if i == 1:
                # Seated, and said: a confession is drafted and approved by
                # its own door; the last inch reads only this flag (`_LIVE`,
                # R1). Her row is already ambiguous here.
                with self.conn.cursor() as cur:
                    cur.execute("UPDATE spine.notices SET harm_correction = "
                                "true WHERE tenant_id = %s AND "
                                "notice_id = %s", (T1, walk.notice))
        her, twin = self._pair(shape="no_email", before=confess)
        self._as_her_twin(her, twin)
        self.assertNotEqual(her.beats[1]["tasks"], [],
                            "a confession's person waited on her text")

    def test_R10_ANOTHER_CAMPUS_s_ambiguous_row_is_untouched(self):
        """Seated (no door makes a second campus here): another campus's
        ambiguous row, long past the window. Her walk never asks about it
        and never moves it."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'reconcile-probe', 'Reconcile "
                "probe', true) ON CONFLICT DO NOTHING", (T2,))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T2,))
            try:
                cur.execute("INSERT INTO spine.cards (tenant_id, base) "
                            "VALUES (%s,'triaged') RETURNING card_id", (T2,))
                card = cur.fetchone()[0]
                cur.execute("INSERT INTO spine.audiences (tenant_id, "
                            "card_id, audience_idx) VALUES (%s,%s,0)",
                            (T2, card))
                cur.execute("INSERT INTO spine.notices (tenant_id, card_id, "
                            "audience_idx, owner_ref) VALUES "
                            "(%s,%s,0,'ops-lead') RETURNING notice_id",
                            (T2, card))
                notice = cur.fetchone()[0]
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, state, endpoint, "
                    "updated_at) VALUES (%s,%s,'rf-elsewhere','sms',"
                    "'outcome_ambiguous','+12015550143', now() - "
                    "interval '3 hours') RETURNING delivery_id::text",
                    (T2, notice))
                theirs = cur.fetchone()[0]
            finally:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))

        def row():
            with _connect() as other:
                other.execute("SELECT set_config('app.tenant_id', %s, "
                              "false)", (T2,))
                return other.execute(
                    "SELECT state, attempt_count, detail, updated_at, "
                    "receipt_ref FROM spine.delivery_projections WHERE "
                    "tenant_id = %s AND delivery_id = %s",
                    (T2, theirs)).fetchone()
        before = row()
        her, twin = self._pair()
        self._as_her_twin(her, twin)
        self.assertEqual(row(), before)
        self.assertNotIn(theirs, her.wire.asked + twin.wire.asked)

    def test_R11_a_LOOKUP_that_RAISES_walks_the_window_s_road_as_on_main(
            self):
        """Her list raises (X-13's degraded source): she walks the window's
        road exactly as her twin, and her resend says today's sentence: the
        schema refused nothing."""
        def down(i, walk):
            walk.wire.raises = True
        her, twin = self._pair(before=down)
        last = self._as_her_twin(her, twin, detail=_todays_detail())
        self.assertEqual(last["sent"], 2)

    def test_R12a_the_WINDOW_is_read_never_typed(self):
        """A window of 5 minutes, patched: her refused row is resent at its
        sixth minute, and her resend's sentence says 5."""
        five = timedelta(minutes=5)
        with mock.patch.object(send_mod, "RECONCILIATION_WINDOW", five):
            u = _unknown()
            her, twin = self._pair(steps=(timedelta(0), u, five + u,
                                          five + 2 * u))
            self.assertIn("5-minute", _fallen_detail())
            self._as_her_twin(her, twin)
        self.assertEqual(her.beats[2]["sent"], 2,
                         "the fall-through did not read the window")

    def test_R12b_the_BOUND_is_read_never_typed(self):
        """A bound of no resend, patched: past the window her refused row
        is counted exhausted and never resent."""
        with mock.patch.object(send_mod, "RESENDS_ON_AMBIGUITY", 0):
            u, w = _unknown(), send_mod.RECONCILIATION_WINDOW
            her, twin = self._pair(steps=(timedelta(0), w + u))
        last = self._as_her_twin(her, twin)
        self.assertEqual((last["sent"], last["state"], last["attempts"]),
                         (1, "outcome_ambiguous", 1))
        self.assertEqual(her.outs[-1]["dispatch"]["reconcile"]["resent"], 0)

    def test_R13_LIMIT_a_trigger_that_also_refuses_the_resend(self):
        """Decision 7's limit, as on main: a foreign trigger that refuses
        every move out of ambiguity. Her accept and her resend are both
        refused, each said at ERROR; she stays ambiguous at attempt 1 and
        untasked, exactly as her twin (the closed-channel upgrade is not
        built)."""
        with self.conn.cursor() as cur:
            cur.execute(
                "CREATE FUNCTION spine.rf_refuses_all() RETURNS trigger "
                "LANGUAGE plpgsql AS $f$ BEGIN RAISE EXCEPTION "
                "'a foreign guard refuses every move out of ambiguity'; "
                "END $f$")
            cur.execute(
                "CREATE TRIGGER rf_refuses_all BEFORE UPDATE ON "
                "spine.delivery_projections FOR EACH ROW WHEN "
                "(OLD.state = 'outcome_ambiguous') EXECUTE FUNCTION "
                "spine.rf_refuses_all()")

        def drop():
            with self.conn.cursor() as cur:
                cur.execute("DROP TRIGGER rf_refuses_all ON "
                            "spine.delivery_projections")
                cur.execute("DROP FUNCTION spine.rf_refuses_all()")
        self.addCleanup(drop)
        her, twin = self._pair()
        last = self._as_her_twin(her, twin)
        self.assertEqual((last["sent"], last["state"], last["attempts"],
                          last["tasks"]), (1, "outcome_ambiguous", 1, []))


class LiveGuard(_Campus, unittest.TestCase):
    """The migrated schema, 0144's guard (`outcome_ambiguous →
    gateway_accepted` is refused there): the old writer after its
    migration, and every other kind of refusal of the accept."""

    setUpClass = _Campus._wf["setUpClass"]

    def test_T1_every_row_of_the_table_on_0144(self):
        """The receiving side's table on 0144: today's writer is admitted
        on both channels; the old writer's SMS rung is refused, and she
        ends as her twin (the taken resend's own accept is refused too,
        W13's shape inside this one, and she is followed up)."""
        walked = self._table()
        self.assertIn(("sms", "old", "taken", "sms_only"), walked["refused"])

    def test_T2_every_KIND_of_refusal_of_the_accept_ends_the_same_way(self):
        """The edge list's (the old writer), 0089's receipt guard (a forged
        receipt, seated on both people's rows), and a foreign trigger that
        refuses only the accept, raised plainly (`RaiseException`) and with
        23514 and a name of its own (`CheckViolation`). Each, for each
        fate, ends as her twin; the list answers from the second beat."""
        kinds = ("edge_list", "receipt_guard", "foreign_plain",
                 "foreign_named")
        for kind in kinds:
            for fate in ("lost", "taken"):
                with self.subTest(kind=kind, fate=fate):
                    self._one_kind(kind, fate)

    def _one_kind(self, kind, fate):
        patch = OLD_WRITER if kind == "edge_list" else {}
        if kind.startswith("foreign"):
            using = (" USING ERRCODE = '23514', CONSTRAINT = 'rf_foreign'"
                     if kind == "foreign_named" else "")
            with self.conn.cursor() as cur:
                cur.execute(
                    "CREATE FUNCTION spine.rf_refuses_accept() RETURNS "
                    "trigger LANGUAGE plpgsql AS $f$ BEGIN RAISE EXCEPTION "
                    f"'a foreign guard refuses this accept'{using}; "
                    "END $f$")
                cur.execute(
                    "CREATE TRIGGER rf_refuses_accept BEFORE UPDATE ON "
                    "spine.delivery_projections FOR EACH ROW WHEN "
                    "(OLD.state = 'outcome_ambiguous' AND "
                    "NEW.state <> 'queued') EXECUTE FUNCTION "
                    "spine.rf_refuses_accept()")

        def drop():
            with self.conn.cursor() as cur:
                cur.execute("DROP TRIGGER IF EXISTS rf_refuses_accept ON "
                            "spine.delivery_projections")
                cur.execute("DROP FUNCTION IF EXISTS "
                            "spine.rf_refuses_accept()")
        try:
            with mock.patch.dict(send_mod._ACCEPT_STATE, patch):
                rung = send_mod._ACCEPT_STATE["sms"]
                said = []

                def seat(i, walk):
                    if i != 1:
                        return
                    if kind == "receipt_guard":
                        # Seated, and said: the tamper class (no product
                        # path writes a receipt onto an ambiguous row).
                        with self.conn.cursor() as cur:
                            cur.execute(
                                "UPDATE spine.delivery_projections SET "
                                "receipt_ref = 'FORGED-' || "
                                "delivery_id::text WHERE tenant_id = %s "
                                "AND notice_id = %s AND channel = 'sms'",
                                (T1, walk.notice))
                    said.append(self._guard_says(delivery=walk.id,
                                                 rung=rung))
                her, twin = self._pair(fate=fate, listing_from=1,
                                       before=seat)
            self.assertIsNotNone(said[0], "this kind refused nothing")
            self._as_her_twin(her, twin)
            last = self._ends_reached_or_followed_up(her, twin)
            self.assertEqual(last["sent"], 2, "she was never resent")
        finally:
            drop()


class TheCountAndTheLine(_Campus, unittest.TestCase):
    """What the record and the operator read, on 0130 (one witness, so the
    campus holds no rows but its own and every count is exact)."""

    @classmethod
    def setUpClass(cls):
        cls._wf["setUpClass"].__func__(cls)
        _reinstall_0130(cls.conn)

    def test_C1_counts_per_outcome_whole_lines_and_whole_sentences(self):
        """Four SMS-only people on one notice. Three are ambiguous: Ann's
        list answers and she is past the window; Bea's answers and she is
        inside it; Cy's never answers and he is past it (both ages seated,
        as AC-10's `_age` seats them; Ann is first in the pass). Dee's text
        was taken (`dispatched`) and her list answers too: she is in another
        state and must be neither asked about nor moved. Counted per
        outcome: two refusals AND their roads, and Cy's resend. Each refusal
        is one whole ERROR line naming its delivery and the guard's own
        sentence; Ann's resend says the fall-through's sentence, Cy's says
        today's, and Ann's carries no fragment the last inch reads."""
        ann, bea, cy, dee = (f"rf-{n}-{wf._letters()}"
                             for n in ("ann", "bea", "cy", "dee"))
        notice, phones = self._drafted("urgent", {
            ann: {"email": False}, bea: {"email": False},
            cy: {"email": False}, dee: {"email": False}})
        self._approve(notice)
        wire = Wire("lost", answers={phones[ann], phones[bea], phones[dee]},
                    took={phones[dee]})
        walk = Walk(sms=wire, mail=None)
        s0 = self._db_now() - timedelta(minutes=45)
        first = self._beat_at(walk, s0)["dispatch"]["reconcile"]
        ids = {}
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, delivery_id::text FROM "
                        "spine.delivery_projections WHERE tenant_id = %s "
                        "AND notice_id = %s", (T1, notice))
            ids = dict(cur.fetchall())
        zero = dict.fromkeys(first, 0)
        self.assertEqual(first, {**zero, "refused_other": 2, "waiting": 3})
        dee_was = self._reading(notice, dee, "sms", wire, phones[dee], s0)
        w = send_mod.RECONCILIATION_WINDOW
        with self.conn.cursor() as cur:
            for who, by in ((ann, w + timedelta(minutes=2)),
                            (cy, w + timedelta(minutes=1))):
                cur.execute("UPDATE spine.delivery_projections SET "
                            "updated_at = updated_at - %s WHERE "
                            "tenant_id = %s AND delivery_id = %s",
                            (by, T1, ids[who]))
        said = {who: self._guard_says(delivery=ids[who],
                                      rung=send_mod._ACCEPT_STATE["sms"])
                for who in (ann, bea)}
        self.assertTrue(all(said.values()), said)
        with self.assertLogs(LOGGER, level="ERROR") as logged:
            counts = self._beat_at(walk, s0 + timedelta(minutes=1))[
                "dispatch"]["reconcile"]
        self.assertEqual(counts, {**zero, "refused_other": 2, "resent": 2,
                                  "waiting": 1})
        self.assertEqual(sorted(logged.output),
                         sorted(_refused_line(ids[who], said[who])
                                for who in (ann, bea)))
        card = self._card(notice)
        resends = {who: self._resends(card, ids[who])
                   for who in (ann, bea, cy, dee)}
        self.assertEqual(resends, {ann: [_fallen_detail()], bea: [],
                                   cy: [_todays_detail()], dee: []})
        for mark in (*restore_reach._ENDING_MARKS,
                     restore_reach._SIBLING_CANCEL_MARK):
            self.assertNotIn(mark, resends[ann][0])
        row = ("state", "attempts", "receipt", "accepted", "updated", "sent")
        dee_is = self._reading(notice, dee, "sms", wire, phones[dee], s0)[1]
        self.assertEqual({k: dee_is[k] for k in row},
                         {k: dee_was[1][k] for k in row})
        self.assertEqual((dee_is["state"], dee_is["receipt"]),
                         ("dispatched", "SENT"))
        self.assertNotIn(ids[dee], wire.asked,
                         "the list was asked about a row not ambiguous")
        for who in (ann, bea, cy, dee):
            digits = phones[who][-10:]
            self.assertFalse([m for m in logged.output if digits in m],
                             "a person's number reached the log")


class TwoReconcilers(_Campus, unittest.TestCase):
    """Two reconcilers on one refused row, on 0130. B reads the row, then
    its lookup (which answers) is held by an event, never a sleep; A acts;
    B is released. Each witness resolves its notice at the end, so the next
    one's campus holds no ambiguous row but its own."""

    @classmethod
    def setUpClass(cls):
        cls._wf["setUpClass"].__func__(cls)
        _reinstall_0130(cls.conn)

    def _one_row(self):
        her = f"rf-her-{wf._letters()}"
        notice, phones = self._drafted("urgent", {her: {"email": False}})
        self._approve(notice)
        wire = Wire("lost", answers={phones[her]})
        s0 = self._db_now() - timedelta(minutes=45)
        self._beat_at(Walk(sms=wire, mail=None), s0)
        with self.conn.cursor() as cur:
            cur.execute("SELECT delivery_id::text FROM "
                        "spine.delivery_projections WHERE tenant_id = %s "
                        "AND notice_id = %s", (T1, notice))
            [(delivery,)] = cur.fetchall()
        self.addCleanup(self._resolve, notice)
        return notice, phones[her], delivery, wire, s0

    def _held_b(self, delivery, clock):
        entered, go, out = threading.Event(), threading.Event(), {}

        class Held:
            wire = "fake"

            def lookup(self, *, client_ref):
                if client_ref == delivery:
                    entered.set()
                    go.wait(60)
                    return f"LIST-{client_ref}"
                return None
        conn = _connect()
        self.addCleanup(conn.close)

        def run():
            try:
                out["b"] = send_mod.reconcile_ambiguous(
                    conn, tenant_id=T1, adapter=Held(), now=clock)
            except BaseException as exc:  # carried to the witness
                out["b"] = exc
        thread = threading.Thread(target=run)
        thread.start()
        self.assertTrue(entered.wait(30), "reconciler B never asked")
        return thread, go, out

    def _finish(self, thread, go, out):
        go.set()
        thread.join(60)
        self.assertFalse(thread.is_alive(), "reconciler B did not finish")
        self.assertNotIsInstance(out["b"], BaseException, out["b"])
        return out["b"]

    def test_R1_both_read_it_one_resends_the_other_is_RACED(self):
        notice, phone, delivery, wire, s0 = self._one_row()
        clock = s0 + send_mod.RECONCILIATION_WINDOW + _unknown()
        said = self._guard_says(delivery=delivery, rung=send_mod._ACCEPT_STATE["sms"])
        with self.assertLogs(LOGGER, level="ERROR") as logged:
            thread, go, out = self._held_b(delivery, clock)
            a = send_mod.reconcile_ambiguous(self.conn, tenant_id=T1,
                                             adapter=wire, now=clock)
            b = self._finish(thread, go, out)
        zero = dict.fromkeys(a, 0)
        self.assertEqual(a, {**zero, "refused_other": 1, "resent": 1})
        self.assertEqual(b, {**zero, "raced": 1})
        self.assertEqual(logged.output, [_refused_line(delivery, said)])
        card = self._card(notice)
        self.assertEqual(self._resends(card, delivery), [_fallen_detail()])

    def test_R2_resent_and_AMBIGUOUS_AGAIN_while_B_waits_B_is_RACED(self):
        """A resends; the release drives it and it is lost again (attempt
        2); B's list then answers, B's accept is refused, and B goes down
        the road with what IT read (attempt 1, the old clock): `raced`,
        never a second resend."""
        notice, phone, delivery, wire, s0 = self._one_row()
        clock = s0 + send_mod.RECONCILIATION_WINDOW + _unknown()
        said = self._guard_says(delivery=delivery, rung=send_mod._ACCEPT_STATE["sms"])
        with self.assertLogs(LOGGER, level="ERROR") as logged:
            thread, go, out = self._held_b(delivery, clock)
            a = send_mod.reconcile_ambiguous(self.conn, tenant_id=T1,
                                             adapter=wire, now=clock)
            send_mod.release_deferred(self.conn, tenant_id=T1, adapter=wire,
                                      send_clock=clock)
            with self.conn.cursor() as cur:
                cur.execute("SELECT state, attempt_count FROM "
                            "spine.delivery_projections WHERE tenant_id = %s "
                            "AND delivery_id = %s", (T1, delivery))
                self.assertEqual(cur.fetchone(), ("outcome_ambiguous", 2))
            b = self._finish(thread, go, out)
        zero = dict.fromkeys(a, 0)
        self.assertEqual(a, {**zero, "refused_other": 1, "resent": 1})
        self.assertEqual(b, {**zero, "refused_other": 1, "raced": 1})
        self.assertEqual(logged.output, [_refused_line(delivery, said)] * 2)
        self.assertEqual(wire.sent.count(phone), 2, "a third text left")
        card = self._card(notice)
        self.assertEqual(self._resends(card, delivery), [_fallen_detail()])


if __name__ == "__main__":
    unittest.main()
