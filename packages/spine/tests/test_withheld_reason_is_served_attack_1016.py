"""Issue 515, slice 1 (pull request 1016): THE ATTACK, by a reviewer who
built none of it (round one, amended at round two).

The change serves, on the signed-in notice read, the recorded reason each
message was withheld, and its description proposes to the founder one DRAFT
sentence per reason.

  W0  Round one's F1, cured in the description: its DRAFTs for
      `notice_resolved` and `notice_expired` said a person nothing else
      reached is on the follow-up list. The list holds no person whose every
      message her notice's end withdrew before any was attempted
      (`restore_reach.py`, #868's `_WITHDRAWN_BY_ITS_END`; `test_withdrawn_
      fallback`'s test_c), high-need or not, whether a seat resolved the
      notice or its own clock ended it. The corrected DRAFTs say nothing
      about a follow-up; this passing witness pins what the list does, so a
      sentence seated later can be held against it.
  W1  Passing witness of a property the change claims and leaves
      unwitnessed: a seat's typed reason that spells ANOTHER act's end mark
      ("notice expired: never sent ...") reads `notice_resolved`, as its seal
      does. Breaking `withheld.py` so that the last end mark wins leaves every
      test of `test_withheld_reason_is_served` green.
  W2  Passing witness: `declaration_revoked`, written by the mint and by the
      drive (no test of the change drives that writer), is served as the
      seal says.

Every act is a public entry: the signed-in approve and resolve routes,
`worker.beat` with a passed-in send clock, the signed-in notice read and the
signed-in follow-up list (`GET /api/console/escalations`). Two states are
SEATED and said so: a revoked declaration (no production writer of
`revoked_at` exists, as `test_revoked_during_hold` records) and a past
expiry (the worker's expiry sweep reads the wall clock, not the beat's
`now`, as `test_withheld_reason_is_served`'s T4 records). The campus and its
helpers are `test_withdrawn_fallback`'s, borrowed whole. Fictional data
only: example.edu mail, dialable 201-555-01xx numbers.
"""
import pathlib
import sys
import unittest
from datetime import timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

# A module, not its class: a TestCase imported here would be run here too.
from packages.spine.tests import test_withdrawn_fallback as wf  # noqa: E402

T1 = wf.T1

#: W0: what the follow-up list does for a person whose notice ended (by a
#: seat's resolve or by its own clock) before any message of hers was
#: attempted. Round one's F1 held the description's claim here (True); the
#: description was corrected to this.
FOLLOW_UP_LIST_HOLDS_HER = False


class WithheldReasonAttack1016(unittest.TestCase):
    # BORROWED WHOLE from `test_withdrawn_fallback`, never inherited.
    _wf = wf.WithdrawnFallback.__dict__
    setUpClass = _wf["setUpClass"]
    _person, _number, _drafted = _wf["_person"], _wf["_number"], _wf["_drafted"]
    _sign_in, _approve, _beat = _wf["_sign_in"], _wf["_approve"], _wf["_beat"]
    _db_now, _rows, _quiet_over = _wf["_db_now"], _wf["_rows"], _wf["_quiet_over"]
    _notice_state, _escalations = _wf["_notice_state"], _wf["_escalations"]

    def _ref(self, who):
        return f"wx-{who}-{wf._letters()}"

    def _withheld(self, notice):
        """`{(channel, why): count}` on the signed-in notice read."""
        self._sign_in()
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s", (T1, notice))
            card = cur.fetchone()[0]
        r = self.client.get(f"/api/console/cards/{card}/notices")
        self.assertEqual(r.status_code, 200, r.text)
        [n] = [n for n in r.json()["notices"] if n["notice_id"] == notice]
        out = {}
        for d in n["deliveries"]:
            if d["state"] == "endpoint_suppressed":
                key = (d["channel"], d.get("why"))
                out[key] = out.get(key, 0) + d["count"]
        return out

    def _seals(self, notice):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT payload->>'channel', payload->>'why', count(*) "
                "FROM spine.event_staging WHERE tenant_id = %s AND literal "
                "= 'delivery.endpoint_suppressed' AND payload->>'notice_id'"
                " = %s GROUP BY 1, 2", (T1, notice))
            return {(c, w): n for c, w, n in cur.fetchall()}

    def _held(self, people, s0):
        """A routine notice the quiet window holds whole: minted at `s0`,
        nothing attempted."""
        notice, _ = self._drafted("routine", people)
        self._approve(notice)
        wire = wf.Phones()
        self._beat(wire, send_clock=s0)
        self.assertEqual(wire.sent, [], "the quiet window did not hold")
        self.assertEqual({s for s, _ in self._rows(notice).values()},
                         {"queued"})
        return notice

    # ── W0 · a notice's end, against the follow-up list ───────────────────
    def test_w0_a_notice_ENDED_before_anything_was_attempted_lists_NOBODY(
            self):
        """Two notices the quiet window holds whole, each with an ordinary
        resident and a high-need one: a seat resolves the first; the second's
        own clock ends it. Every message of all four is withdrawn, never
        attempted, and nothing else reached any of them. The read serves
        their rows `notice_resolved` and `notice_expired`; the follow-up list
        holds none of them, and a second sweep changes nothing."""
        s0 = self._db_now()
        self._quiet_over(s0)
        ann, hap = self._ref("ann"), self._ref("hap")
        resolved = self._held({ann: {}, hap: {"high_need": True}}, s0)
        self._sign_in()
        r = self.client.post(f"/api/console/notices/{resolved}/resolve",
                             json={"reason": "the power is back on"})
        self.assertEqual(r.status_code, 200, r.text)

        bo, hob = self._ref("bo"), self._ref("hob")
        expired = self._held({bo: {}, hob: {"high_need": True}}, s0)
        with self.conn.cursor() as cur:
            # SEATED: a past expiry on the database's clock (and so on the
            # host's): the worker's sweep reads the wall clock, never a beat's.
            cur.execute("UPDATE spine.notices SET expiry = now() - interval "
                        "'1 day' WHERE tenant_id = %s AND notice_id = %s",
                        (T1, expired))
        for minutes in (1, 2):
            self._beat(send_clock=s0 + timedelta(minutes=minutes))
        self.assertEqual((self._notice_state(resolved),
                          self._notice_state(expired)),
                         ("notice_resolved", "expired"))
        self.assertEqual(self._withheld(resolved),
                         {("sms", "notice_resolved"): 2,
                          ("email", "notice_resolved"): 2})
        self.assertEqual(self._withheld(expired),
                         {("sms", "notice_expired"): 2,
                          ("email", "notice_expired"): 2})

        listed = {}
        for notice in (resolved, expired):
            unsigned, mine = self._escalations(notice)
            self.assertEqual(unsigned, 401)
            listed.update(mine)
        on_the_list = {who: who in listed for who in (ann, hap, bo, hob)}
        self.assertEqual(
            on_the_list, dict.fromkeys(on_the_list, FOLLOW_UP_LIST_HOLDS_HER),
            "a notice that ended before anything was attempted for these four "
            "people changed whether they are on the follow-up list")

    # ── W1 · a typed reason that spells another act's end mark ─────────────
    def test_w1_a_TYPED_REASON_naming_ANOTHER_END_reads_RESOLVED(self):
        """A seat resolves a held notice with a reason that spells the clock's
        end mark, and one that spells pull request 909's. Every withdrawn row
        reads `notice_resolved`, as its seal does; none reads as an expiry."""
        s0 = self._db_now()
        self._quiet_over(s0)
        for reason in ("notice expired: never sent — the clock ran out",
                       "x — notice dispatch_expired: never sent"):
            notice = self._held({self._ref("cy"): {}}, s0)
            self._sign_in()
            r = self.client.post(f"/api/console/notices/{notice}/resolve",
                                 json={"reason": reason})
            self.assertEqual(r.status_code, 200, r.text)
            got = self._withheld(notice)
            self.assertEqual(got, {("sms", "notice_resolved"): 1,
                                   ("email", "notice_resolved"): 1}, reason)
            self.assertEqual(got, self._seals(notice), reason)

    # ── W2 · the declaration a person withdrew, at the mint and the drive ──
    def test_w2_DECLARATION_REVOKED_at_the_MINT_and_at_the_DRIVE(self):
        """A high-need resident revokes her declaration (SEATED: no production
        writer of `revoked_at`) after the approve and before the mint on one
        notice, and while the quiet window holds her rows on another. Both
        writers withhold every channel `declaration_revoked`; the read says
        so, as the seals do."""
        def revoke(ref):
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.declared_dependencies SET "
                            "revoked_at = now() WHERE tenant_id = %s AND "
                            "member_ref = %s AND revoked_at IS NULL",
                            (T1, ref))
                self.assertEqual(cur.rowcount, 1)

        dee, ed = self._ref("dee"), self._ref("ed")
        at_mint, _ = self._drafted("elevated", {dee: {"high_need": True},
                                                ed: {}})
        self._approve(at_mint)
        revoke(dee)
        self._beat(wf.Phones(), send_clock=self._db_now())

        s0 = self._db_now()
        self._quiet_over(s0)
        fe, gil = self._ref("fe"), self._ref("gil")
        at_drive = self._held({fe: {"high_need": True}, gil: {}}, s0)
        revoke(fe)
        self._beat(wf.Phones(), send_clock=s0 + timedelta(minutes=90))

        for notice in (at_mint, at_drive):
            got = self._withheld(notice)
            self.assertEqual(got, {("sms", "declaration_revoked"): 1,
                                   ("email", "declaration_revoked"): 1})
            self.assertEqual(got, self._seals(notice))


if __name__ == "__main__":
    unittest.main()
