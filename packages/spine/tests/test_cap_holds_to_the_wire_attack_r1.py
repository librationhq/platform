"""Issue 1100, part A (DD-023): the attacker's round one on "an approval's cap
holds to the wire" (pull request 1140).

Two findings, each driven through `worker.beat` as the runtime role
`spine_app`, with a wire that opens before it writes (`open_send` on its
class, as the product's own provider `twilio_shape.TwilioShapedSms` declares
it), and read where the human who must act reads it: the chain's sealed
record, the rows, the last-inch tasks.

F1 (BLOCKING) THE HAND-OVER'S REFUSAL NAMES A CAUSE THAT DID NOT HAPPEN.
`send._move` refuses a row's `queued -> sending` move in one statement and
asks the cap rule (`dispatch.CAP_ADMITS`) again in a second; at READ
COMMITTED each statement reads its own snapshot. A cap that refused the move
and was put back before the second statement reads as admitting there, so the
refusal falls through to the freeze's mid-loop sentence ("the send FREEZE
engaged mid-loop ... or the notice ended or reached its own expiry"): neither
happened. The release writes that sentence on the rows and seals it on the
chain (`delivery.release_refused`, Q-34: "an operator asking why didn't the
morning batch go gets a chain fact"). The change says of this refusal: "its
refusal names the cap (CAP_STOPPED), never the freeze" (`send._move`), and the
charge's decision 5: "A refusal names its cause".

F2 (OPEN) A CAP-STOPPED SEND WHOSE WIRE COULD NOT BE REACHED IS ACTIVATED, AND
ITS CLOCK THEN ENDS IT OWING NOBODY. The cap lowered while the first of five
is texted; the wire unreachable for the rest (`SendNotAttempted` at the
opening). The not-attempted branch never reaches `_move`, so the cap is never
asked, the pass returns, and `run_send` activates the notice. Every later
release is refused by the cap, the clock passes, the sweeper ends the notice
`expired`, its four queued rows are withdrawn "never sent", and nobody is
asked to reach the four. The same send with the wire reachable (the change's
own behaviour) stays `dispatching`, ends `dispatch_expired`, and owes each of
them a human's last inch. On the base's bytes the unreachable send ends the
same way (the not-attempted branch and the activation are older than this
change): OPEN, it waits for the decision `test_dispatch_expiry_handoff.py`
names as its H13.

Every window is held by construction: an act inside the wire's own call, or a
wrapped real call (the cursor's `execute`) that acts from a second connection
before the statement it precedes; never a sleep. The send clock is the
database's own instant, read and passed in; the approver's clock is moved by
setting the notice's expiry behind the database's clock, never waited for.
Fixtures are fictional: the dialable 555 0100 to 0199 register.
"""
import contextlib
import json
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import dispatch  # noqa: E402
from packages.spine.notify.provider import SendNotAttempted  # noqa: E402
from packages.spine.tests import test_cap_holds_to_the_wire as cap  # noqa: E402

T = cap.T
UNREACHABLE = "not attempted: the provider could not be reached"


class Wire:
    """A seam that opens before it writes (`open_send` on the class, as
    `twilio_shape.TwilioShapedSms` declares it). `modes` maps an endpoint to
    `open` (default) or `unreachable`; `on_send` maps an endpoint to a callable
    run inside its send (the bytes handed over, the answer not back). It
    records each contact, each send with its body, and each opening closed
    unwritten."""

    wire = "fake"

    def __init__(self, modes=None, on_send=None):
        self.modes = dict(modes or {})
        self.on_send = dict(on_send or {})
        self.contacted, self.sent, self.closed_unwritten = [], [], []

    def open_send(self, **kw):
        self.contacted.append(kw["endpoint"])
        if self.modes.get(kw["endpoint"], "open") == "unreachable":
            raise SendNotAttempted(UNREACHABLE)
        return _Open(self, kw)

    def send(self, **kw):
        return self.open_send(**kw).send()

    def lookup(self, *, client_ref):
        return None


class _Open:
    def __init__(self, wire, kw):
        self.wire, self.kw, self.written = wire, kw, False

    def send(self):
        self.written = True
        self.wire.sent.append((self.kw["endpoint"], self.kw["body"]))
        if self.kw["endpoint"] in self.wire.on_send:
            self.wire.on_send[self.kw["endpoint"]]()
        return f"WR-{self.kw['client_ref'][:12]}"

    def close(self):
        if not self.written:
            self.wire.closed_unwritten.append(self.kw["endpoint"])


_C = cap.CapHoldsToTheWire.__dict__


class CapHoldsToTheWireAttackR1(unittest.TestCase):
    # The change's own campus, roles and helpers, reused rather than copied
    # (its module is imported, never its class, so its tests do not run here).
    setUpClass = _C["setUpClass"]
    _drop_login, _connect = _C["_drop_login"], _C["_connect"]
    _app, setUp, _clock = _C["_app"], _C["setUp"], _C["_clock"]
    _notice, _set_cap, _cap = _C["_notice"], _C["_set_cap"], _C["_cap"]
    _restore_cap, _outbox_of = _C["_restore_cap"], _C["_outbox_of"]
    _rows, _notice_state = _C["_rows"], _C["_notice_state"]
    _n = 0

    def _beat(self, app, wire, send_clock):
        return worker.beat(app, tenant_id=T, adapter=wire, now=cap.NOW,
                           send_clock=send_clock)

    @staticmethod
    def _mine(sent, phones):
        return [e for e, _ in sent if e in set(phones)]

    def _sealed_refusals(self, notice):
        """The reasons the chain was given for this notice's refused
        releases (`delivery.release_refused`, staged by the release)."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload->>'reason' FROM spine.event_staging "
                        "WHERE tenant_id = %s AND literal = "
                        "'delivery.release_refused' AND payload->>'notice_id'"
                        " = %s ORDER BY staging_seq", (T, notice))
            return [r for (r,) in cur.fetchall()]

    def _details(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT endpoint, coalesce(detail, '') FROM "
                        "spine.delivery_projections WHERE tenant_id = %s AND "
                        "notice_id = %s", (T, notice))
            return dict(cur.fetchall())

    def _nothing_frozen_and_in_force(self, notice):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT (SELECT (value->>'frozen')::boolean FROM "
                "spine.send_policy WHERE policy_key = 'global_send_freeze'), "
                "COALESCE((SELECT frozen FROM spine.tenant_send_freeze WHERE "
                "tenant_id = %s), false), n.state, n.expiry > clock_timestamp()"
                " FROM spine.notices n WHERE n.tenant_id = %s "
                "AND n.notice_id = %s", (T, T, notice))
            return cur.fetchone()

    @contextlib.contextmanager
    def _cap_put_back_before_the_cause_is_asked(self, app):
        """THE WINDOW: after the hand-over's move has refused under the
        lowered cap and before `_move` asks the cap rule for the cause, the
        operator puts the cap back. Held by wrapping the cursor's real
        `execute`: the statement that begins with the rule
        (`"SELECT " + dispatch.CAP_ADMITS`) on the runtime connection is
        preceded, once, by the restore on the second connection."""
        real = psycopg.Cursor.execute
        rule = getattr(dispatch, "CAP_ADMITS", None)
        seen = {"acted": 0}

        def wrapped(cur, query, *args, **kw):
            if (rule is not None and cur.connection is app
                    and seen["acted"] == 0 and isinstance(query, str)
                    and query.startswith("SELECT " + rule)):
                seen["acted"] += 1
                self._restore_cap()
            return real(cur, query, *args, **kw)

        with mock.patch.object(psycopg.Cursor, "execute", wrapped):
            yield seen

    def test_f1_a_cap_put_back_after_it_refused_a_row_is_recorded_as_a_freeze(
            self):
        """F1. A three-person notice through the beat: the cap lowered while
        the first phone is texted stops the second (CAP_STOPPED, the change's
        own r2). The cap is put back. The next beat's release texts the
        second phone, the operator lowers the cap again while it is texted,
        so the third row's move refuses, and puts it back before the move
        asks why. Nothing was ever frozen and the notice never ended, yet the
        row and the chain's sealed refusal say "the send FREEZE engaged
        mid-loop ... or the notice ended or reached its own expiry"."""
        app = self._app("c1100-attack-f1")
        notice, _, phones, _ = self._notice(3)
        s1 = self._clock()
        first = Wire(on_send={phones[0]: lambda: self._cap(1)})
        out = self._beat(app, first, s1)
        refused = {r["outbox_id"]: r.get("refused")
                   for r in out["dispatch"]["refused"]}
        self.assertEqual(refused.get(self._outbox_of(notice)),
                         cap.CAP_MID_LOOP, out["dispatch"])
        self.assertEqual(self._rows(notice),
                         {phones[0]: "dispatched", phones[1]: "queued",
                          phones[2]: "queued"})
        self._restore_cap()

        # The same send clock: the rows moved at it, so the stranded-notice
        # sweep (60 s) leaves them to the release by construction.
        second = Wire(on_send={phones[1]: lambda: self._cap(1)})
        with self._cap_put_back_before_the_cause_is_asked(app) as seen:
            out = self._beat(app, second, s1)
        self.assertEqual(seen["acted"], 1, "the window was never held")
        self.assertEqual(self._mine(second.sent, phones), [phones[1]])
        self.assertEqual(self._nothing_frozen_and_in_force(notice),
                         (False, False, "dispatching", True),
                         "a freeze was thrown or the notice ended: the "
                         "premise of this witness does not hold")
        mine = [r for r in out["dispatch"]["released"]
                if r["notice_id"] == notice]
        sealed = self._sealed_refusals(notice)
        detail = self._details(notice)[phones[2]]
        said = [cap.FREEZE_MID_LOOP in s for s in sealed]
        self.assertEqual(
            said, [False] * len(sealed),
            "the chain's sealed refusal names a freeze (or the notice's end) "
            "that never happened; the cap refused this row: "
            f"{sealed!r}")
        self.assertNotIn(cap.FREEZE_MID_LOOP, detail,
                         "the row says a freeze engaged")
        for entry in mine:
            self.assertNotIn(cap.FREEZE_MID_LOOP,
                             entry.get("epoch_refused", ""),
                             "the beat says a freeze engaged")

    def _clock_passes(self, notice):
        """The approver's clock passes: the notice's expiry is put a minute
        behind the database's clock, so the sweeper's end (the worker's own
        clock for an active notice, the database's for a dispatching one)
        meets it on the next beat."""
        with self.other.cursor() as cur:
            cur.execute("UPDATE spine.notices SET expiry = clock_timestamp() "
                        "- interval '1 minute' WHERE tenant_id = %s AND "
                        "notice_id = %s", (T, notice))
            self.assertEqual(cur.rowcount, 1)

    def _open_tasks(self, app, notice):
        """`{member_ref: [reason]}` of the open last-inch tasks, read as the
        runtime role."""
        with app.cursor() as cur:
            cur.execute("SELECT member_ref, reason FROM "
                        "spine.restore_reach_tasks WHERE tenant_id = %s AND "
                        "notice_id = %s AND resolved_at IS NULL", (T, notice))
            out = {}
            for member, reason in cur.fetchall():
                out.setdefault(member, []).append(reason)
            return out

    @unittest.expectedFailure
    def test_f2_a_cap_stop_the_wire_could_not_reach_ends_owing_nobody(self):
        """EXPECTED_FAILURE: the orchestrator's decision on the H13 that `test_dispatch_expiry_handoff.py` names (who is owed after a clock ends `expired` a notice whose pass handed nothing over), here under a stop that stands: a cap lowered while the first of five is texted, the wire unreachable for the rest, the notice activated by the pass, and its clock ending it `expired` with four people never sent and nobody asked to reach them, where the same send with the wire reachable ends `dispatch_expired` and owes each of them a last inch (DD-023: a waiting row and a row being sent now must not get different answers to the same order); older than this change, which neither touches the not-attempted branch nor the activation
        EXPECTED_FAILURE_PATH: packages/spine/notify/send.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/restore_reach.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/lifecycle.py
        """
        app = self._app("c1100-attack-f2")
        notice, _, phones, refs = self._notice(5)
        s1 = self._clock()
        wire = Wire(modes=dict.fromkeys(phones[1:], "unreachable"),
                    on_send={phones[0]: lambda: self._cap(1)})
        self._beat(app, wire, s1)
        self.assertEqual(self._mine(wire.sent, phones), [phones[0]])
        self.assertEqual(self._rows(notice),
                         {phones[0]: "dispatched",
                          **{p: "queued" for p in phones[1:]}})
        # The stop stands. The next beat (the wire reachable again) sends
        # nothing to the four; then the approver's clock passes, and the beat
        # after it ends the notice and opens the last-inch tasks.
        still = Wire()
        self._beat(app, still, self._clock())
        self.assertEqual(self._mine(still.sent, phones), [],
                         "a send flew under the lowered cap")
        self._clock_passes(notice)
        last = Wire()
        self._beat(app, last, self._clock())
        self.assertEqual(self._mine(last.sent, phones), [])
        self.assertIn(self._notice_state(notice),
                      ("expired", "dispatch_expired"))
        owed = self._open_tasks(app, notice)
        self.assertEqual(
            [r for r in refs[1:] if not owed.get(r)], [],
            f"signed people never sent, whom nobody is asked to reach "
            f"(the notice ended {self._notice_state(notice)!r})")


if __name__ == "__main__":
    unittest.main()
