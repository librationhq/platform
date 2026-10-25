"""ESSENTIAL JOURNEY 2, FAILURE PATH — UNAVAILABLE STAFF: the assignment's
own ack clock, walked for real.

**THE UNIT (the capability ledger's J-2.unavailable, the arm journey 2
leaves out).** `test_journey_2_operator_accepts.py` hands a card to a seat
that never answers and redirects it, but it does not sleep, so the
assignment's own ack clock (`escalation.py`'s ack arm, `assign.
stale_escalated`) never runs out there. Here it does. A report is routed
to Loop Hall's desk; a named dispatcher hands it to a seat on the smallest
clock the assign route takes (`ack_minutes: 1`); nobody acknowledges; a
REAL minute passes on the database's own clock; the worker's beat opens
the `assignment_ack` task and the page lane records a page to the on-call
contact; the dispatcher redirects the hand-off with a reason; the named
human who takes it acknowledges it, and a named human answers the clock.
Journey 2's campus (its `setUpClass`, borrowed whole), ONE class, ONE
method: every beat is campus-wide, so a leg split into its own test would
be walked by another test's beat.

**WHICH SIDE OF THE LINE EACH ACT IS ON** (journey 2's rule, kept): every
seat's act is an HTTP route under a session cookie (the member's report
goes through the intake route, which takes no session); every machine act
is `worker.beat` with the campus's REAL window. SQL here only READS. No
assignment, task, page or seal is written by hand, no deadline is moved,
and no clock is mocked.

**THE CLOCK IS MIXED, ON PURPOSE (said once):** the beats run at journey
2's story time `NOW` (after hours by the real window, so the page lane's
window gate is open), while the assignment's clock is real wall time: the
assign route sets `ack_deadline` from its own wall clock plus the minute,
and the ack sweep compares it with the database's `now()`.

**THE LEGS — each asserts the property and the refusal that proves it:**

| leg | property | refusal |
|---|---|---|
| ① the routed card | one beat routes the report to the desk, `(active, owner_assigned)`; that beat opens the routed clock's task (`card_waiting_owner_assigned`) and pages it | every later task and page assertion is filtered by kind or subject, so this task satisfies none of them |
| ② the one-minute hand-off | the dispatcher assigns to the seat that never answers with `ack_minutes: 1` (200, `assigned_by` the dispatcher); the database's `now()` is before the row's `ack_deadline` | CONTROL: a beat at once opens no ack task (`ack_tasks == 0`) and the open clocks list none for the card: the clock is not early |
| ③ the real minute | polled on the database's clock until `now() > ack_deadline` (bounded at 90 s from the assign); then ONE beat opens ONE `assignment_ack` task (`ack_tasks == 1`) and records ONE page (`pages_sent == 1`); `stale_pending` is set; `assign.stale_escalated` is staged once, naming the first assignment and the absent seat under `escalation.sweep`, and the next beat folds it, once; ONE page row for the task, `escalation_task`, `seam`, the on-call contact, its seal naming no member | ONCE: the next beat opens no second task and sends no second page, and exactly one `assignment_ack` task stays open |
| ④ the redirect and the answer | the dispatcher redirects with a typed reason (`reassigned_by` the dispatcher; rows `[(absent, reassigned), (assignee, assigned)]`); the redirect leaves the clock open, as built; the assignee acknowledges (200); a named human answers the clock (200, `resolved_by` the session's handle) | a second answer is 409; one more beat opens no ack task on the redirected-away row, whose deadline has passed |

**LEGS NOT WALKED — left out, each with its reason; none is stubbed:**
  * **The page's own 30-minute ack clock** (`page.stale_escalated`, on the
    database's clock): it needs half an hour of real time, and this module
    is held under three minutes.
  * **Page delivery:** the page is recorded on `channel = 'seam'` (0120's
    CHECK admits nothing else), never delivered; there is no pager wire.
    This module answers no page; journey 2 walks the answer.
  * **Seat binding:** any witnessed seat may answer a page addressed to the
    on-call contact; nothing here binds a seat to the page.
  * **The backup seat:** nothing assigns or pages a backup, and the shield
    officer's backup seat does not exist (G-A16-b).
  * **The export and the verifier:** this module runs no export, so it is
    off the verifier's OpenSSL path. Its beats sign anchors with the local
    test authority (`_authority`, `openssl`), and nothing verifies them.

**WHAT THIS CANNOT DO.** The model is a stub (the living loop's
`_confident`); the SMS wire is the living loop's fake. The minute is real
and costs about a minute of this module's wall. The breach is timed on the
database's clock against a deadline the route computed on the host's
clock: if the database's clock runs ahead of the host's by the minute or
more, ② fails at its first clock reading, and if it runs behind by more
than about 30 s, ③'s 90 s bound fails; either is an environment fault, not
a product verdict.
Privacy is claimed only as far as it is asserted: the page row's columns
and its seal's keys, and no resident or reporter named in that seal.

**RED-FIRST — MEASURED on this module at `7d9185ac`: four one-hunk
sabotages, each applied to the tree for one run, the module run, and the
file restored; all four RED, each at the assertion it targets:**
  * S1, the ack arm never selects (`escalation.py`, the ack query's WHERE
    gains `AND false`): RED at ③'s `ack_tasks == 1`;
  * S2, the deadline dropped (`AND a.ack_deadline < now()` removed): RED at
    ②'s control;
  * S3, the state filter widened to `a.state IN ('assigned','reassigned')`:
    RED at ④'s last beat, a second task on the redirected-away row;
  * S4, the ack breach never paged (`paging.py` arm 1 gains
    `AND t.kind <> 'assignment_ack'`): RED at ③'s page assertion.

**Not sabotaged, so not measured here:** the one page per subject (0120's
unique constraint), the one open task per kind (0115's partial unique
index), and the resolve route's 409.
"""
import json
import pathlib
import sys
import time
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.api.session import SESSION_COOKIE  # noqa: E402
# Modules, not classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_journey_2_operator_accepts as j2  # noqa: E402,E501
from packages.spine.tests import test_living_loop as loop  # noqa: E402
from packages.spine.window import assemble_window  # noqa: E402

T1, NOW, DISPATCHER, ABSENT, ASSIGNEE, ONCALL = (
    j2.T1, j2.NOW, j2.DISPATCHER, j2.ABSENT, j2.ASSIGNEE, j2.ONCALL)
ACK = "assignment_ack"
#: The bound on the real minute, in seconds from the assign.
BOUND = 90
#: Every member this campus knows: the residents and the reporter.
MEMBERS = (*loop.EP, j2.REPORTER)


class UnavailableStaff(unittest.TestCase):
    # Journey 2's campus and reads, and the living loop's sign-in, report,
    # authority and teardown, reused whole.
    setUpClass = j2.OperatorAccepts.__dict__["setUpClass"]
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]
    _beat = j2.OperatorAccepts._beat
    _card = j2.OperatorAccepts._card
    _assignments = j2.OperatorAccepts._assignments
    _sealed = j2.OperatorAccepts._sealed
    _post_as = j2.OperatorAccepts._post_as
    _sign_in = loop.LivingLoop._sign_in
    _report = loop.LivingLoop._report
    _authority = loop.LivingLoop._authority

    # ── the reads a witness is allowed ──────────────────────────────────
    def _read(self, sql, *args):
        with self.conn.cursor() as cur:
            cur.execute(sql, (T1, *args))
            return cur.fetchall()

    def _open(self, card_id, kind):
        """The card's open clocks of one kind, by the console's own (gated)
        read, under whatever cookie the client holds."""
        r = self.client.get("/api/console/stale")
        self.assertEqual(r.status_code, 200, r.text)
        return [t["task_id"] for t in r.json()["tasks"]
                if t["card_id"] == card_id and t["kind"] == kind]

    def _clock(self, assignment_id):
        """The database's `now()`, the row's `ack_deadline`, and whether the
        first is past the second, in one statement."""
        [row] = self._read(
            "SELECT now(), ack_deadline, now() > ack_deadline FROM "
            "spine.assignment_states WHERE tenant_id = %s AND "
            "assignment_id = %s", assignment_id)
        return row

    def _staged(self, card_id, literal):
        return [p for (p,) in self._read(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = %s ORDER BY staging_seq",
            card_id, literal)]

    # ── THE MORNING NOBODY ANSWERS ──────────────────────────────────────
    def test_an_UNANSWERED_HAND_OFF_BREACHES_ITS_OWN_ACK_CLOCK_and_a_NAMED_DISPATCHER_REDIRECTS_IT(  # noqa: E501
            self):
        self.sign, _, _ = self._authority()
        self.window, unconfigured = assemble_window(self.conn, tenant_id=T1)
        self.assertIsNone(unconfigured)
        self.assertEqual(self.window(NOW), "after_hours",
                         "the story's 07:00 is not before the desk opens")

        # ── ① THE ROUTED CARD. One beat routes it to the desk; the same
        # beat opens the routed clock's task and pages it (journey 2's ②).
        card = self._report("The east corridor of Loop Hall lost power and "
                            "the exit signs are dark.")
        b1 = self._beat(loop._confident)
        self.assertEqual(self._card(card), ("active", "owner_assigned"))
        self.assertEqual((b1["stale"]["routed_tasks"],
                          b1["page"]["pages_sent"]), (1, 1), b1)
        self._sign_in(DISPATCHER)
        desk = self.client.cookies.get(SESSION_COOKIE)
        self.assertEqual(len(self._open(card, "card_waiting_owner_assigned")),
                         1)
        self.assertEqual(self._open(card, ACK), [])

        # ── ② THE HAND-OFF, ON THE SMALLEST CLOCK THE ROUTE TAKES.
        handed = self._post_as(desk, f"/api/console/cards/{card}/assign",
                               {"assignee_ref": ABSENT, "ack_minutes": 1})
        assigned_at = time.monotonic()
        self.assertEqual(handed.status_code, 200, handed.text)
        self.assertEqual(handed.json()["assigned_by"], DISPATCHER)
        first = handed.json()["assignment_id"]
        db_now, deadline, past = self._clock(first)
        self.assertFalse(past, f"ENVIRONMENT FAULT, not a verdict: the "
                               f"database's now() {db_now} is already past "
                               f"the route's ack_deadline {deadline}; the "
                               f"host and database clocks disagree by more "
                               f"than the minute")
        control = self._beat()
        self.assertEqual(control["stale"]["ack_tasks"], 0,
                         f"the ack clock fired before its minute: "
                         f"{control['stale']}")
        self.assertEqual(self._open(card, ACK), [],
                         "an assignment_ack task is open before the minute")

        # ── ③ THE REAL MINUTE, on the database's own clock.
        # ponytail: a real wait, about 60 s of this module's wall; the
        # upgrade is a database-clock seam in the assign route (a product
        # change, not this module's), after which no test need sleep.
        while not past:
            if time.monotonic() - assigned_at > BOUND:
                self.fail(f"the database's now() {db_now} did not pass the "
                          f"ack_deadline {deadline} within {BOUND} s of the "
                          f"assign")
            time.sleep(1)
            db_now, deadline, past = self._clock(first)
        breach = self._beat()
        self.assertEqual(breach["stale"]["ack_tasks"], 1,
                         f"the minute passed and the ack arm opened no task: "
                         f"{breach['stale']}")
        self.assertEqual(breach["page"]["pages_sent"], 1,
                         f"the ack breach was not paged: {breach['page']}")
        [task] = self._open(card, ACK)
        [[pending]] = self._read("SELECT stale_pending FROM spine.cards "
                                 "WHERE tenant_id = %s AND card_id = %s",
                                 card)
        self.assertTrue(pending)
        [seal] = self._staged(card, "assign.stale_escalated")
        self.assertEqual(
            (seal["assignment_id"], seal["assignee"], seal["kind"],
             seal["task_id"], seal["_actor"]),
            (first, ABSENT, ACK, task,
             {"type": "system_job", "ref": "escalation.sweep"}), seal)
        [(subject_kind, channel, contact, paged_card)] = self._read(
            "SELECT subject_kind, channel, contact_ref, card_id::text FROM "
            "spine.pages WHERE tenant_id = %s AND subject_id = %s", task)
        self.assertEqual((subject_kind, channel, contact, paged_card),
                         ("escalation_task", "seam", ONCALL, card))
        [paged] = [p for p in self._staged(card, "page.sent")
                   if p["subject_id"] == task]
        self.assertEqual(sorted(paged), ["_actor", "ack_deadline", "channel",
                                         "contact", "kind", "page_id",
                                         "subject_id", "subject_kind"],
                         "the page's seal carries more than the breach")
        self.assertEqual(paged["kind"], ACK)
        self.assertEqual([m for m in MEMBERS if m in json.dumps(paged)], [],
                         "the page's seal names a member")

        # ONCE: the next beat neither re-opens nor re-pages; it folds the
        # staged word (the chain organ runs before the stale organ).
        again = self._beat()
        self.assertEqual((again["stale"]["ack_tasks"],
                          again["page"]["pages_sent"]), (0, 0),
                         f"a second beat re-clocked or re-paged: {again}")
        self.assertEqual(self._open(card, ACK), [task])
        self.assertEqual(len(self._sealed(card, "assign.stale_escalated")), 1)
        [folded] = self._read(
            "SELECT actor_type, actor_ref, payload->>'assignment_id', "
            "payload->>'assignee' FROM spine.events WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'assign.stale_escalated'", card)
        self.assertEqual(folded,
                         ("system_job", "escalation.sweep", first, ABSENT))

        # ── ④ THE REDIRECT, THE ACCEPTANCE AND THE ANSWER.
        moved = self._post_as(
            desk, f"/api/console/assignments/{first}/reassign",
            {"assignee_ref": ASSIGNEE, "ack_minutes": 30,
             "reason": "ops-lead never answered the one-minute hand-off; "
                       "the night desk hands the corridor on"})
        self.assertEqual(moved.status_code, 200, moved.text)
        self.assertEqual(moved.json()["reassigned_by"], DISPATCHER)
        self.assertEqual(self._assignments(card),
                         [(ABSENT, "reassigned"), (ASSIGNEE, "assigned")])
        self.assertEqual(self._open(card, ACK), [task],
                         "the redirect changed the open ack clock")
        self._sign_in(ASSIGNEE)
        accepted = self.client.post(
            f"/api/console/assignments/{moved.json()['assignment_id']}"
            f"/acknowledge", json={})
        self.assertEqual(accepted.status_code, 200, accepted.text)
        clock = f"/api/console/stale/{task}/resolve"
        why = {"reason": "the corridor is mine; I am walking to the panel"}
        self.assertEqual(self.client.post(clock, json=why).status_code, 200)
        self.assertEqual(self.client.post(clock, json=why).status_code, 409)
        self.assertEqual(self._read(
            "SELECT resolved_by FROM spine.escalation_tasks WHERE "
            "tenant_id = %s AND task_id = %s", task), [(ASSIGNEE,)])
        last = self._beat()
        self.assertEqual(last["stale"]["ack_tasks"], 0,
                         f"the redirected-away row breached again: "
                         f"{last['stale']}")
        self.assertEqual(self._open(card, ACK), [])


if __name__ == "__main__":
    unittest.main()
