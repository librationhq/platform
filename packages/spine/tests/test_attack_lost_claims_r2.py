"""The reviewer's cases of round 2: a lost APOLOGY (`harm_correction`) and a newer instruction to the same phones.

Its words name neither the notice it corrects nor the time: "We told you something wrong, and this corrects it. Read this now."
Everything goes through the console's own routes and `worker.beat`; see test_attack_lost_claims_r1. Fictional data only."""
import pathlib
import sys
import unittest
from datetime import timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import test_attack_lost_claims_r1 as r1  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402

T1 = wc.T1


class AnApologyAndANewerInstruction(r1._Base):
    def typed(self, line, endpoints=None):
        people = {self.letters(n): ({"endpoint": endpoints[i]} if endpoints else {}) for i, n in enumerate(("ada", "bea"))}
        notice, phones = wc.drafted(self.conn, self.ontology, people, urgency="critical")
        self.console(f"/notices/{notice}/instruction", line=line)
        wc.approve(self.client, notice)
        return notice, phones

    def event(self, literal):
        wc.sign_in(self.client)
        ledger = self.client.get(f"/api/console/cards/{self.card}/ledger").json()["entries"]
        return next(e["event_id"] for e in ledger if e["literal"] == literal)

    def a_notice_that_misled_two_people(self):
        self.misled, self.phones = self.typed("The water is safe to drink.")
        self.card = wc._notice_cards[self.misled]
        for _ in range(3):
            self.one_pass()
        self.console(f"/cards/{self.card}/corrections", reason="the water was not safe",
                     corrects_event_id=self.event("notice.approved"), corrects_notice_id=self.misled,
                     harmed_recipients=list(self.phones))
        self.one_pass()
        self.one_pass()
        self.wire.got.clear()

    def authorize_the_apology(self):
        expiry = self.conn.execute("SELECT now()").fetchone()[0] + timedelta(days=7)
        wc.sign_in(self.client)
        r = self.client.post(f"/api/console/cards/{self.card}/confessions",
                             json={"correction_event_id": self.event("correction.issued"), "expiry": expiry.isoformat()})
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()["notice_id"]

    def on_each_phone(self, **names):
        called = {notice: name for name, notice in names.items()}
        return {p: [called.get(n, "?") for e, n in self.wire.got if e == p] for p in self.phones.values()}

    def test_a_lost_APOLOGY_does_not_arrive_AFTER_a_newer_instruction(self):
        """BLOCKING. The worker dies with the apology claimed. While the claim rests "Leave the building now" is approved and goes
        out. The apology comes back whatever was said since, and the last word on the phone is "We told you something wrong".

        Of two that simply wait the apology goes first. On main the lost one is never sent."""
        self.a_notice_that_misled_two_people()
        apology = self.authorize_the_apology()
        self.the_worker_dies_after_its_claim()
        newer, _ = self.typed("Leave the building now and go to the gym.", list(self.phones.values()))
        for _ in range(16):
            self.one_pass()
        words = self.on_each_phone(apology=apology, newer=newer)
        self.assertEqual({p: w[-1:] for p, w in words.items()}, {p: ["newer"] for p in words}, words)

    def test_of_two_that_simply_WAIT_the_apology_goes_first(self):
        self.a_notice_that_misled_two_people()
        apology = self.authorize_the_apology()
        newer, _ = self.typed("Leave the building now and go to the gym.", list(self.phones.values()))
        self.one_pass()
        self.assertEqual(set(map(tuple, self.on_each_phone(apology=apology, newer=newer).values())), {("apology", "newer")})

    def test_a_person_can_WITHDRAW_a_lost_apology_and_authorize_it_AGAIN(self):
        """So one that is left behind like any other notice is not beyond help: the console refuses a second apology only while the
        first one stands. The people get it once."""
        self.a_notice_that_misled_two_people()
        first = self.authorize_the_apology()
        self.the_worker_dies_after_its_claim()
        self.console(f"/notices/{first}/withdraw", reason="it never went out")
        second = self.authorize_the_apology()
        for _ in range(16):
            self.one_pass()
        self.assertNotEqual(first, second)
        self.assertEqual(set(map(tuple, self.on_each_phone(first=first, second=second).values())), {("second",)})


if __name__ == "__main__":
    unittest.main()
