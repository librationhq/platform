"""The reviewer's further cases: a lost claim, and what a later notice, a withdrawal or a day's delay make of it.

The rule they are written for: a lost notice stays behind if a later-approved notice of the campus has a text that went out or is
due; two notices that simply WAIT go in main's order. (The day's cap while a claim rests is a named limit and no test here; the
script `cases.py cap` compares it with main.) Fictional data only."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.notify import lifecycle  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.tests import test_attack_lost_claims_r1 as r1  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402

T1 = wc.T1


class _Hall(r1._Base):
    def second(self, first, *, urgency, arm=True):
        """One more card and notice for the hall of the first one: the same people, the same records."""
        # The sealed traces carry no person, only the membership rows that were the reason for each one.
        halls = self.conn.execute(
            "SELECT DISTINCT m.entity_ref FROM spine.impact_snapshots s "
            "CROSS JOIN LATERAL jsonb_array_elements(s.inclusion_traces) t "
            "CROSS JOIN LATERAL jsonb_array_elements_text(t->'reason_refs') r(ref) "
            "JOIN spine.memberships m ON m.tenant_id = s.tenant_id AND m.membership_id = r.ref::uuid "
            "WHERE s.card_id = %s", (wc._notice_cards[first],)).fetchall()
        self.assertEqual(len(halls), 1, halls)
        card = str(self.conn.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s,'triaged') RETURNING card_id", (T1,)).fetchone()[0])
        notice = assess_and_draft(self.conn, tenant_id=T1, card_id=card, entities=[halls[0][0]], owner_ref=wc.OWNER, now=wc.NOW,
                                  urgency=urgency)["notice_id"]
        wc._notice_cards[notice] = card
        wc.approve(self.client, notice)
        if arm:
            worker._arm_approved(self.conn, tenant_id=T1)
        return notice

    def words(self, warning, over):
        name = {warning: "shelter now", over: "it is over"}
        phones = {}
        for endpoint, notice in self.wire.got:
            phones.setdefault(endpoint, []).append(name.get(notice, "?"))
        return phones


class TheAllClearIsTheLastWord(_Hall):
    def ends_with_the_all_clear(self, warning, over, phones):
        words = self.words(warning, over)
        self.assertEqual({p: words.get(p, [])[-1:] for p in phones}, {p: ["it is over"] for p in phones}, words)

    def test_the_all_clear_goes_out_WHILE_the_lost_claim_rests(self):
        warning, phones = self.notice("ada", "bea", urgency="critical")
        self.the_worker_dies_after_its_claim()
        over = self.second(warning, urgency="critical", arm=False)
        for _ in range(16):
            self.one_pass()
        self.ends_with_the_all_clear(warning, over, phones)

    def test_of_two_that_simply_WAIT_the_higher_rank_goes_first_and_of_one_rank_the_older(self):
        """What the two comparisons below lean on: main's own order, with nothing lost. Green on main."""
        for later, order in (("critical", ("it is over", "shelter now")), ("urgent", ("shelter now", "it is over"))):
            with self.subTest(the_later_one=later):
                self.setUp()
                warning, phones = self.notice("ada", "bea", urgency="urgent")
                self.wait(600)
                over = self.second(warning, urgency=later, arm=False)
                for _ in range(4):
                    self.one_pass()
                self.assertEqual(self.words(warning, over), {p: list(order) for p in phones})

    def the_order_is_that_of_two_that_simply_waited(self, play):
        """`play(lost)` runs the same two notices twice: the first one's claim lost, and nothing lost. Main's order for two that wait
        is right by definition; the lost one may also be left behind."""
        orders = {}
        for lost in (False, True):
            self.setUp()
            warning, over, phones = play(lost)
            for _ in range(16):
                self.one_pass()
            orders[lost] = {tuple(self.words(warning, over).get(p, [])) for p in phones}
        waited, = orders[False]
        self.assertIn(orders[True], ({waited}, {("it is over",)}), f"two that simply waited: {waited}")

    def test_the_all_clear_has_the_HIGHER_rank_and_both_wait_when_a_worker_runs_again(self):
        """The first pass after ten minutes without a worker finds both."""
        def play(lost):
            warning, phones = self.notice("ada", "bea", urgency="urgent")
            if lost:
                self.the_worker_dies_after_its_claim()
            self.wait(600)
            return warning, self.second(warning, urgency="critical", arm=False), phones
        self.the_order_is_that_of_two_that_simply_waited(play)

    def test_the_lost_one_comes_back_into_a_FREEZE_and_the_all_clear_of_a_HIGHER_rank_waits_beside_it(self):
        def play(lost):
            warning, phones = self.notice("ada", "bea", urgency="urgent")
            if lost:
                self.the_worker_dies_after_its_claim()
            self.freeze()
            for _ in range(6):
                self.one_pass()
            if not lost:
                self.assertEqual(self.item(warning)[0], "pending")
            over = self.second(warning, urgency="critical", arm=False)
            self.lift()
            return warning, over, phones
        self.the_order_is_that_of_two_that_simply_waited(play)


class WhatAPersonCanStillDo(_Hall):
    def test_a_WITHDRAWAL_ends_a_claim_that_was_lost_more_than_a_day_ago(self):
        """The log counts it "for a person". The person withdraws it: the count must end, and the recall with it."""
        notice, _ = self.notice("ada", urgency="critical")
        self.the_worker_dies_after_its_claim()
        self.wait(86400 + 300)
        self.one_pass()
        self.assertEqual(self.out["dispatch"].get("lost_claims_left"), 1)
        self.console(f"/notices/{notice}/withdraw", reason="too old")
        self.one_pass()
        # The recall is ended by the `terminal` organ, which runs only with a signer; so its act is called here.
        lifecycle.complete_recalls(self.conn, tenant_id=T1)
        self.one_pass()
        self.assertEqual((self.item(notice)[0], self.out["dispatch"].get("lost_claims_left"), self.wire.got),
                         ("dead_letter", None, []))


if __name__ == "__main__":
    unittest.main()
