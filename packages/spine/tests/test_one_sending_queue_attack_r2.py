"""#945, the reviewer's round two: three witnesses of rules the one sending queue keeps that no other test holds.

Round two's confirming reviewer (PASS, no finding) applied three breaks of what the worker does after the one order
to a notice the beat minted, and no committed test caught them (its witness gaps, not findings): R05/R06, an
activation the notice's state refuses after the order raised out of the organ, or swallowed and the notice reported
dispatched; R04, a minted notice whose need cannot be read left `dispatching`; R11, a minted notice the order never
met (every row held) left `dispatching`. It wrote w1, w2 and w3 against them; they are brought into the tree here
unchanged in what they assert, each green on the head and red under its break.

Built on `test_one_sending_queue`'s campus, borrowed whole (never inherited, so its tests do not run here), as
`test_dispatch_expiry_attack_r6` borrows its own. Every act is that module's public entry: `worker.beat` as the
application's role (`spine_app`), the console's approve route through the in-process `TestClient`, and rows, states
and the organ's report read after the fact. The clocks are the product's seams (`send_clock`, the send budget's
clock); the expiry is moved on the database's own clock, inside a provider call that has not returned.

Fictional data only: that module's numbers (the dialable `+1 NPA 555 01xx` form) and `example.edu` addresses.
"""
import pathlib
import sys
import unittest
from datetime import timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.notify.budget import SEND_BUDGET_SECONDS, SendBudget  # noqa: E402
from packages.spine.notify.cascade import plan_channels  # noqa: E402
# The module, not its class: a TestCase imported here would be run here too.
from packages.spine.tests import test_one_sending_queue as q  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402

T1 = wc.T1


class OneSendingQueueAttackR2(unittest.TestCase):
    _q_ = q.OneSendingQueue.__dict__
    setUpClass = _q_["setUpClass"]
    _app, _q = _q_["_app"], _q_["_q"]
    window, draft, one, unreadable_flag = (_q_["window"], _q_["draft"], _q_["one"],
                                           _q_["unreadable_flag"])
    wires, free, beat, drain, retire = (_q_["wires"], _q_["free"], _q_["beat"], _q_["drain"],
                                        _q_["retire"])
    texted, state, entry = _q_["texted"], _q_["state"], _q_["entry"]

    def test_w1_an_activation_refused_after_the_order_is_reported_as_main_reports_it(self):
        """W1 (the rule claimed: "An activation the notice's state refuses after the order is reported as the mint or
        the resume reported it"). An urgent notice of one resident is approved; on the beat that mints it, its own
        expiry reaches the database's clock while her text is in the wire (after her row moved), so the order finishes
        it with no refusal and the activation after the order refuses. Property, as main's `run_send` reports the same
        moment: no `dispatched` entry; one `refused` entry for its item with the activation's own error; the notice
        stays `dispatching`, and the next beat's clock ends it `dispatch_expired`."""
        t = self.window()
        n, r = self.one()
        q.approve(self.client, n)
        self.addCleanup(self.retire, n)

        def expire(_):
            self._q("UPDATE spine.notices SET expiry = %s WHERE tenant_id = %s AND notice_id = %s",
                    (wc.NOW - timedelta(days=1), T1, n))
        clock, ledger = q.Clock(), []
        out = self.beat(t, q.Wire(clock, ledger, "sms", 1.0, before=expire))
        [(item,)] = self._q("SELECT outbox_id::text FROM spine.outbox WHERE tenant_id = %s "
                            "AND payload_ref->>'notice_id' = %s", (T1, n))
        self.assertEqual(self.texted(ledger), [(n, r, "sms")], "precondition: her text was handed over")
        self.assertEqual(self.state(n), "dispatching")
        self.assertEqual([d for d in out["dispatched"] if d.get("notice_id") == n], [], out)
        self.assertEqual([e for e in out["refused"] if e.get("outbox_id") == item],
                         [{"outbox_id": item, "error": "ValueError: activation expected unexpired 'dispatching' "
                                                       "and found 'dispatching'"}], out)
        free, _ = self.free()
        worker.beat(self.app, tenant_id=T1, adapter=free, now=wc.NOW, send_clock=t + timedelta(minutes=2),
                    send_budget=SendBudget(SEND_BUDGET_SECONDS, clock=free.clock))
        self.assertEqual(self.state(n), "dispatch_expired")

    def test_w2_an_unclassifiable_notice_minted_and_finished_on_the_beat_is_activated(self):
        """W2 (claim 9 with claim 10: a notice whose need cannot be read is not refused, so the beat that finishes it
        activates it). An urgent notice of one resident, its sealed need flag not a boolean, approved and minted on a
        beat with budget to spare. Property: she is texted; its `dispatched` entry names it unclassifiable; the notice
        is `notice_active`, as after main's drive."""
        t = self.window()
        n, r = self.one()
        self.unreadable_flag(n)
        q.approve(self.client, n)
        self.addCleanup(self.retire, n)
        sms, _, _, ledger = self.wires()
        whole = worker.beat(self.app, tenant_id=T1, adapter=sms, now=wc.NOW, send_clock=t,
                            send_budget=SendBudget(SEND_BUDGET_SECONDS, clock=sms.clock))
        self.assertNotIn("dispatch", whole["errors"], whole["errors"])
        self.assertEqual(self.texted(ledger), [(n, r, "sms")])
        self.assertIs(self.entry(whole["dispatch"], n, "dispatched").get("need_unclassifiable"), True)
        self.assertEqual(self.state(n), "notice_active")

    def test_w3_a_minted_notice_whose_rows_are_all_held_is_activated_on_its_mint_beat(self):
        """W3 (claim 9: a notice the beat finishes is activated, as main's `run_send` activates it after its drive). A
        routine notice approved and minted in the campus's quiet hours: every row is held, so the order meets none of
        them. Property: nothing is texted, and the notice is `notice_active` on that beat."""
        night = (self.day + timedelta(days=5, hours=14, minutes=30)).astimezone(timezone.utc)
        [plan] = plan_channels(urgency="routine", safety_adjacent=False, channels=["sms"], now=night, **self.planning)
        self.assertIsNotNone(plan.deferred_until, "precondition: the night is in the campus's quiet hours")
        held, _ = self.one("routine")
        q.approve(self.client, held)
        sms, _, _, ledger = self.wires()
        self.beat(night, sms)
        self.addCleanup(self.drain, plan.deferred_until + timedelta(minutes=1))
        self.assertEqual(self.texted(ledger), [])
        self.assertEqual(self.state(held), "notice_active")


if __name__ == "__main__":
    unittest.main()
