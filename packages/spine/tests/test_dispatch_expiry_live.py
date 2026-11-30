"""EX1 (#483) composed on SMS-1's round-one cure (#512, F1): THE LIVE-CHANNEL
RULE HOLDS WHILE A NOTICE IS STILL BEING SENT, AND YIELDS TO THE CLOCK THAT
ENDS IT.

Two rules read one person in `restore_reach.derive_unreached`:
  * SMS-1: on a notice that is not a confession, a person is never tasked
    while any channel of hers is live, and a surviving suppression
    (`no_endpoint`, `opted_out`) tasks her at once only when nothing of hers
    is live (`_LIVE`, `_NEVER_SENDS`);
  * EX1 (design A, the founder's answer A on #717): when the notice's own
    clock ends its dispatch, every signed person the end did not prove
    reached is owed ONE follow-up, now, under `dispatch_expired`, whatever
    her rows are still doing; a late answer proves nothing.

The failure modes this witness decides are named in `ex1/r6/FAILURE-MODES.md`
(the session's scratch), T1 to T9: the merge crashing the sweep; a person
tasked or paged at the provider's accept while the notice is still being
sent; a person held by `live` after the clock ended it (too late, or never
for a row still `sending`); the high-need person paged never or twice; a
person tasked twice; a reached person on the list; a suppression beside a
row still queued at the end; the follow-up's owner and her page; a late
carrier report releasing her.

Every act is a public entry: a signed seat approves through the console's
route; `worker.beat` sends through the fake wires, ends the dispatch, sweeps
and pages; the signed escalations list and the case room's notices read are
what an operator reads; her page is `GET /n/{token}`. A carrier's report
enters at the store (`send.record_dlr(channel="sms")`): SMS-1 has no carrier
door. The clock is the DATABASE's, moved by the notice's own expiry, inside
the provider call of the person whose text is in flight: state held by
construction, never by speed. The campus and its helpers are
`test_withdrawn_fallback`'s and `test_sms_accept_is_dispatched`'s, borrowed
whole (never inherited, so their tests do not run here). Fictional data:
example.edu mail, dialable 201-555-01xx numbers.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# Modules, not their classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_sms_accept_is_dispatched as sa  # noqa: E402
from packages.spine.tests import test_withdrawn_fallback as wf  # noqa: E402

T1 = wf.T1
REASON = "dispatch_expired"


class HeldAt(wf.Phones):
    """The SMS fake, with a hook run INSIDE the provider call for one number
    (the bytes handed over, the answer not yet back)."""

    def __init__(self, refuse=(), during=None):
        super().__init__(refuse)
        self.during = during or {}

    def send(self, *, endpoint, body, client_ref):
        hook = self.during.pop(endpoint, None)
        if hook is not None:
            hook()
        return super().send(endpoint=endpoint, body=body,
                            client_ref=client_ref)


def _second_worker():
    """A second worker's connection (the product's shape: autocommit, the
    tenant set at connect), on the database the class's borrowed
    `setUpClass` built: `test_withdrawn_fallback`'s, which calls
    `db_util.start_db()` (`test_suite_integrity`'s own-database property
    holds; its structural reader cannot see a borrowed method, so the
    connection is opened here, outside the class, as SMS-1's attack module
    borrows the same campus)."""
    conn = psycopg.connect(db_util.DSN, autocommit=True,
                           application_name="ex1-live-side")
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
    return conn


class DispatchExpiryLive(unittest.TestCase):
    _wf = wf.WithdrawnFallback.__dict__
    _sa = sa.SmsAcceptIsDispatched.__dict__
    setUpClass = _wf["setUpClass"]
    _number, _person, _drafted = _wf["_number"], _wf["_person"], _wf["_drafted"]
    _sign_in, _approve = _wf["_sign_in"], _wf["_approve"]
    _db_now, _rows = _wf["_db_now"], _wf["_rows"]
    _tasks, _escalations = _wf["_tasks"], _wf["_escalations"]
    _notice_state = _wf["_notice_state"]
    _card, _row, _carrier = _sa["_card"], _sa["_row"], _sa["_carrier"]
    _pages_for, _oncall, _rungs = (_sa["_pages_for"], _sa["_oncall"],
                                   _sa["_rungs"])

    def _side(self):
        conn = _second_worker()
        self.addCleanup(conn.close)
        return conn

    def _whole_beat(self, conn, **seams):
        out = worker.beat(conn, tenant_id=T1, now=wf.NOW,
                          window_at=sa._DAYTIME, **seams)
        for organ in ("lifecycle", "last_inch"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        return out

    def test_the_live_rule_holds_before_the_clocks_end_and_yields_to_it_after(
            self):
        """An elevated notice cascades: texts now, emails held behind them.
        Ann and Hal (high-need) have no email (`no_endpoint`); Bea's carrier
        reports her text delivered; Cy's email is held; Dee's text is
        refused and she has no email; Zed's text is in the provider's hands
        when the notice's own clock reaches the database's clock and a
        second worker ends the dispatch.

        BEFORE THE END (a whole beat on the second worker, the clock not yet
        reached): Dee alone is tasked (`channel_failed`: her text is dead and
        her other leg never sends); Ann and Hal, texts live inside their
        window, are neither tasked nor paged (SMS-1's F1, T2).

        AT THE END (the same beat that sent the texts): Ann, Hal, Cy and
        Zed are each tasked once under `dispatch_expired`, live rows or
        not (T3, T7); Hal is paged, once (T4); Dee keeps her one task (T5);
        Bea, whom the end proved reached, is not on the list (T6); the
        signed list names the notice's owner on every row and her page says
        the notice expired (T8). A second beat changes nothing, and a
        carrier's "delivered" for Ann after the end releases nobody (T9)."""
        l = wf._letters()
        ann, bea, cy, dee, hal, zed = (
            f"wf-a-ann-{l}", f"wf-b-bea-{l}", f"wf-c-cy-{l}",
            f"wf-d-dee-{l}", f"wf-h-hal-{l}", f"wf-z-zed-{l}")
        self._oncall()
        notice, phone = self._drafted("elevated", {
            ann: {"email": False}, bea: {}, cy: {}, dee: {"email": False},
            hal: {"email": False, "high_need": True}, zed: {}})
        self._approve(notice)
        side = self._side()
        before = {}

        def in_flight():
            # Zed's text is with the provider. Every earlier text is
            # recorded: the provider's accept is `dispatched` (ruling 161).
            rows = self._rows(notice)
            self.assertEqual({who: rows[(who, "sms")][0]
                              for who in (ann, bea, cy, dee, hal)},
                             {ann: "dispatched", bea: "dispatched",
                              cy: "dispatched", dee: "failed",
                              hal: "dispatched"},
                             "the texts did not leave in recipient order")
            # the carrier reports Bea's text delivered (at the store)
            self._carrier(notice, bea, "delivered")
            # BEFORE THE END: the second worker's whole beat, no seams
            self._whole_beat(side)
            before["tasks"] = self._tasks(notice)
            before["pages"] = self._pages_for(notice)
            self.assertEqual(self._notice_state(notice), "dispatching")
            # THE END: the notice's own clock reaches the database's clock
            with side.cursor() as cur:
                cur.execute("UPDATE spine.notices SET expiry = "
                            "clock_timestamp() WHERE tenant_id = %s AND "
                            "notice_id = %s", (T1, notice))
            ended = worker._expire(side, tenant_id=T1)
            self.assertEqual(ended.get("dispatch_expired"), 1, ended)

        wire = HeldAt(refuse={phone[dee]}, during={phone[zed]: in_flight})
        self._whole_beat(self.conn, adapter=wire, email_adapter=wf.Mail())
        self.assertEqual(wire.during, {}, "Zed's text was never sent")

        # T2: before the end, the live rule held
        self.assertEqual(before["tasks"],
                         {dee: [("channel_failed", False, True)]},
                         "before the clock ended the dispatch, a person whose "
                         "text was live was tasked at the provider's accept "
                         "(T2)")
        self.assertEqual(before["pages"], [],
                         "the on-call was paged before the end about a "
                         "high-need person whose text was live (T2)")

        # T3–T7: at the end, the clock's rule
        self.assertEqual(self._notice_state(notice), "dispatch_expired")
        owed = {ann: [(REASON, False, True)], cy: [(REASON, False, True)],
                hal: [(REASON, True, True)], zed: [(REASON, False, True)],
                dee: [("channel_failed", False, True)]}
        self.assertEqual(self._tasks(notice), owed,
                         "at the clock's end a person was held by a live "
                         "row (T3/T7), tasked twice (T5), or the reached "
                         "person was tasked (T6)")
        self.assertEqual(self._pages_for(notice), [hal],
                         "the high-need person was not paged at the end, "
                         "or paged twice (T4)")
        rows = self._rows(notice)
        self.assertEqual(rows[(cy, "email")][0], "endpoint_suppressed")
        self.assertIn(": never sent", rows[(cy, "email")][1])

        # T8: the operator's list and her page
        unsigned, listed = self._escalations(notice)
        self.assertEqual(unsigned, 401)
        self.assertEqual(listed, {
            ann: (REASON, False, wf.OWNER, "dispatch_expired"),
            cy: (REASON, False, wf.OWNER, "dispatch_expired"),
            hal: (REASON, True, wf.OWNER, "dispatch_expired"),
            zed: (REASON, False, wf.OWNER, "dispatch_expired"),
            dee: ("channel_failed", False, wf.OWNER, "dispatch_expired")})
        rungs = self._rungs(self._card(notice))
        self.assertEqual(rungs[("sms", "gateway_accepted")][0], 1,
                         "the carrier's confirmation is not told apart")
        self.assertEqual(rungs[("sms", "dispatched")][0], 4,
                         "the attempted sends are not told apart")
        with self.conn.cursor() as cur:
            cur.execute("SELECT page_token FROM spine.delivery_projections "
                        "WHERE tenant_id = %s AND notice_id = %s AND "
                        "recipient_ref = %s AND channel = 'sms'",
                        (T1, notice, ann))
            token = cur.fetchone()[0]
        page = self.client.get(f"/n/{token}")
        self.assertEqual(page.status_code, 200, page.text)
        self.assertIn("This notice has expired.", page.text)

        # a second beat, then a late carrier report for Ann (T5, T9)
        self._whole_beat(side)
        self._carrier(notice, ann, "delivered")
        self.assertEqual(self._row(notice, ann, "sms")[0], "gateway_accepted")
        self._whole_beat(side)
        self.assertEqual(self._tasks(notice), owed,
                         "a later beat or a late report moved a follow-up")
        self.assertEqual(self._pages_for(notice), [hal])
        self.assertIn(ann, self._escalations(notice)[1],
                      "a carrier report after the end released her (T9)")


if __name__ == "__main__":
    unittest.main()
