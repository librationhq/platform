"""JOURNEY 3 · FAILURE — A FORGED APPROVAL IS REFUSED: two seats, the
unguarded confession route, the stranger's chain.

**THE WITNESS OWED.** The capability ledger's G-J3-f
(`exchange/CAPABILITY_LEDGER.md:337`, on J-3.stale-approval, `:233`) owes
"a witness that refuses both" of door 4551's sabotages
(`evidence/doors/m4-j3-2026-09-25/DOOR-4551.md:137-138`): D1, the approve
route sealing a constant approver; D2, the confession route without its
session guard. This module is that witness. It moves no ledger row: a state
changes only by a landing whose door cites the witness.

**WHY JOURNEY 3 MISSED D1.** The living loop signs in as `SEAT`
(`test_living_loop.py:109`), and D1's constant was that same string, so a
chain that counts `("notice.approved", SEAT)` cannot tell a forged constant
from the session's own handle. Here TWO seeded seats approve
(`OTHER_SEAT`, `test_living_loop.py:116`), so no single constant can seal
both.

| leg | property | refusal |
|---|---|---|
| A two seats (D1) | `SEAT` approves card A's draft, `OTHER_SEAT` card B's; each 200 | the SEALED approver is read in C, never the response's `approved_by` (`console_api.py:1855-1856` echoes the session whatever was sealed) |
| B the guard (D2) | a cookieless confession, with a body the route accepts, is 401 and writes nothing (notices, approvals, events, event_staging counted before and after); the SAME body from `OTHER_SEAT` is 200, `approved_by` the correction's human, `authorized_by` the posting seat | an unguarded route answers 200 |
| C the stranger | one beat folds and anchors; a cookieless export is 401; cards A and B are verified by the published CLI in its own process, CA and head pinned; from the verified events: A's `notice.approved` is `human` `SEAT`, B's is `human` `OTHER_SEAT`, A's apology's is `human` `SEAT` | a forged constant fails one card or the other |

Neighbours not repeated here: journey 3's ① (cookieless approve 401, a
body-named approver 422) and ⑨; the living loop's ⑩ (the confession's
approver is the correction's human; the smuggle 422s);
`test_console_route_guard.py`'s census over the route table. Seams are the
living loop's (stubbed model, local test-TSA); after the campus fixture this
file calls no organ: every human act is a route, every machine act a beat.
Out of scope: G-1 (approval bound to an authenticated reviewed artifact),
AC-2's revocation matrix, the expiry fence (journey 3's ⑦), the ride-back
approval route.

**RED FIRST, MEASURED** (each hunk applied to `console_api.py` alone, the
module run, the file restored):

| id | hunk | refused in | failing line |
|---|---|---|---|
| D1a (door 4551's D1) | `console_approve_notice` seals `approver_ref="dean-rivera"` (`console_api.py:1850`) | C, card B | `C: card B's sealed approver is not the seat that approved it` |
| D1b | the same, `approver_ref="ops-lead"` | C, card A | `C: card A's sealed approver is not the seat that approved it, or its apology's is not the correction's human` |
| D2 (door 4551's D2) | `console_authorize_confession` without `operator: WitnessedOperator = Depends(require_operator)` (`:2674`), returning `"authorized_by": "dean-rivera"` | B | `200 != 401 : B: the confession route answered a cookieless caller` |

At main's bytes the module is GREEN.
"""
import unittest
from datetime import datetime, timedelta, timezone

# Modules, not classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_living_loop as loop

T1, SEAT, OTHER_SEAT = loop.T1, loop.SEAT, loop.OTHER_SEAT
OKAFOR, NADIA = loop.OKAFOR, loop.NADIA


class StaleApprovals(unittest.TestCase):
    # BORROWED WHOLE, never re-typed and never inherited — journey 3's
    # pattern: the living loop's campus (its own database), its reads, its
    # sign-in, its local authority and its skeptic.
    setUpClass = loop.LivingLoop.__dict__["setUpClass"]
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]
    _understanding = loop.LivingLoop._understanding
    _beat = loop.LivingLoop._beat
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _rows = loop.LivingLoop._rows
    _sign_in = loop.LivingLoop._sign_in
    _authority = loop.LivingLoop._authority
    _skeptic = loop.LivingLoop._skeptic

    # ponytail: one method, so a red leg hides the legs after it; split per
    # leg on its own tenant if a red ever needs the later legs measured.
    def test_a_FORGED_APPROVER_and_an_UNGUARDED_CONFESSION_are_REFUSED(self):
        sign, _, ca_path = self._authority()

        def beat():
            out = self._beat(sign=sign)
            self.assertEqual(out["errors"], {}, out)

        def post(path, body):
            return self.client.post(path, json=body)

        def sealed(card, literal):
            return [e["event_id"] for e in self.client.get(
                f"/api/console/cards/{card}/ledger").json()["entries"]
                if e["literal"] == literal]

        def counts():
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT (SELECT count(*) FROM spine.notices "
                    "WHERE tenant_id = %s), "
                    "(SELECT count(*) FROM spine.approvals "
                    "WHERE tenant_id = %s), "
                    "(SELECT count(*) FROM spine.events "
                    "WHERE tenant_id = %s), "
                    "(SELECT count(*) FROM spine.event_staging "
                    "WHERE tenant_id = %s)", (T1,) * 4)
                return cur.fetchone()

        # ── A · TWO APPROVALS, TWO SEATS (refuses D1).
        card_a = self._report("The north stair of Loop Hall is dark.")
        card_b = self._report("The Loop Hall laundry room is flooding.")
        beat()
        (notice_a, state_a), (notice_b, state_b) = (
            self._notice_of(card_a), self._notice_of(card_b))
        self.assertEqual((state_a, state_b), ("draft", "draft"))
        why = {"reason": "the residents must be told"}
        self._sign_in(SEAT)
        r = post(f"/api/console/notices/{notice_a}/approve", why)
        self.assertEqual(r.status_code, 200, r.text)
        self._sign_in(OTHER_SEAT)
        r = post(f"/api/console/notices/{notice_b}/approve", why)
        self.assertEqual(r.status_code, 200, r.text)
        beat()                                  # the fold seals both

        # ── B · THE CONFESSION ROUTE WITHOUT A SESSION (refuses D2).
        self._sign_in(SEAT)
        r = post(f"/api/console/cards/{card_a}/corrections", {
            "reason": "the notice sent residents down the dark stair",
            "corrects_event_id": sealed(card_a, "notice.approved")[0],
            "corrects_notice_id": notice_a,
            "harmed_recipients": [OKAFOR, NADIA]})
        self.assertEqual(r.status_code, 200, r.text)
        beat()                                  # the fold seals the naming
        [named] = sealed(card_a, "correction.issued")
        confess = f"/api/console/cards/{card_a}/confessions"
        body = {"correction_event_id": named,
                "expiry": (datetime.now(timezone.utc)
                           + timedelta(days=2)).isoformat()}
        self.client.cookies.clear()
        before = counts()
        r = post(confess, body)
        self.assertEqual(r.status_code, 401,
                         "B: the confession route answered a cookieless "
                         f"caller: {r.status_code} {r.text}")
        self.assertEqual(counts(), before,
                         "B: a refused confession wrote a row")
        # The refusal is the guard's, not the body's: the SAME body, signed.
        self._sign_in(OTHER_SEAT)
        r = post(confess, body)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(
            (r.json()["approved_by"], r.json()["authorized_by"]),
            (SEAT, OTHER_SEAT),
            "B: the apology's signer is not the correction's human, or the "
            "authorizing seat is not the one that posted")
        apology_a, _ = self._notice_of(card_a, harm=True)

        # ── C · THE STRANGER. One beat folds and anchors; the export is
        # verified in its own process; the approvers are read from it.
        beat()
        self.client.cookies.clear()
        self.assertEqual(self.client.get(
            f"/api/console/cards/{card_a}/export").status_code, 401,
            "C: the export answered a cookieless caller")

        def approvers(card):
            return {(e["payload"]["notice_id"], e["actor_type"],
                     e["actor_ref"])
                    for e in self._skeptic(card, ca_path)
                    if e["card_id"] == card
                    and e["literal"] == "notice.approved"}

        self.assertEqual(
            approvers(card_a),
            {(notice_a, "human", SEAT), (apology_a, "human", SEAT)},
            "C: card A's sealed approver is not the seat that approved it, "
            "or its apology's is not the correction's human")
        self.assertEqual(
            approvers(card_b), {(notice_b, "human", OTHER_SEAT)},
            "C: card B's sealed approver is not the seat that approved it")


if __name__ == "__main__":
    unittest.main()
