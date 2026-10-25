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
contact; the dispatcher redirects the hand-off with a reason and answers
the routed clock the first beat opened; the named human who takes the
hand-off acknowledges it and answers the ack clock; each answer's record
names the session that gave it.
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
| ① the routed card | one beat routes the report to the desk, `(active, owner_assigned)`; that beat opens the routed clock's task (`card_waiting_owner_assigned`) and pages it | the ack legs read tasks by kind (`assignment_ack`) and the breach's page row and seal by subject (the ack task), and arm 1 never pages a task twice, so this task satisfies none of them; ④ answers it by its own id |
| ② the one-minute hand-off | the dispatcher assigns to the seat that never answers with `ack_minutes: 1` (200, `assigned_by` the dispatcher); the database's `now()` is before the row's `ack_deadline` | CONTROLS: a beat at once opens no ack task (`ack_tasks == 0`) and the open clocks list none for the card; one more beat, at the first poll reading within `MARGIN` (10 s) before the deadline, opens no ack task and sends no page, and the open clocks list none: the ack clock does not fire more than 10 s before its deadline |
| ③ the real minute | polled on the database's clock until `now() > ack_deadline` (bounded at 90 s from the assign); then ONE beat opens ONE `assignment_ack` task (`ack_tasks == 1`) and records ONE page (`pages_sent == 1`); `stale_pending` is set; `assign.stale_escalated` is staged once, its payload exactly the first assignment, the absent seat, the kind, the task, the row's `ack_deadline` and `escalation.sweep`, and after the next beat it is folded, exactly once, its payload the staged one less `_actor`, which the fold moves to the actor columns; ONE page row for the task, `escalation_task`, `seam`, the on-call contact; the page's seal exactly the kind, the row's `page_id` and `ack_deadline`, `escalation_task`, the task, the on-call contact, `seam` and `paging.sweep`; none of those three payloads carries a member identifier | ONCE: the next beat opens no second task and sends no second page, and exactly one `assignment_ack` task stays open |
| ④ the redirect and the answers | the dispatcher redirects with a typed reason (`reassigned_by` the dispatcher; rows `[(absent, reassigned), (assignee, assigned)]`); the redirect leaves the ack clock open, as built; the routed clock is still open, and the dispatcher answers it under the desk's session (200); the assignee acknowledges (200) and answers the ack clock under her own (200); each task's `resolved_by` is the handle of the session that answered it, the dispatcher's and the assignee's | a second answer is 409 and leaves `resolved_by` as it was; one more beat opens no ack task on the redirected-away row, whose deadline has passed, and no routed task on the card the assignee acknowledged |

**LEGS NOT WALKED — left out, each with its reason; none is stubbed:**
  * **The page's own 30-minute ack clock** (`page.stale_escalated`, on the
    database's clock): it needs half an hour of real time, and this module
    is held under three minutes.
  * **Page delivery:** the page is recorded on `channel = 'seam'` (the
    on-call contact's channel, which 0120's CHECK on
    `spine.oncall_contacts.channel` holds to `seam`; the page copies it),
    never delivered; there is no pager wire.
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
more, ② fails at its first clock reading (as it does if the route sealed a
deadline already past, a product fault), and if it runs behind by more
than about 30 s, ③'s 90 s bound fails; either clock case is an
environment fault, not a product verdict.
The late control refuses only an ack arm early by more than `MARGIN`
(10 s); an arm early by less passes. If the late beat and its clock read
end past the deadline, or no poll reading falls within the margin, the
module fails with a TIMING FAULT, never a product verdict and never a pass.
Privacy is claimed only as far as it is asserted: the page row's columns;
every value of the page's seal and of the staged and folded ack seals; and
none of those three payloads carrying a member identifier, meaning each
resident's ref, SMS number and address, the reporter's address, and every
ref and endpoint `spine.member_contacts` holds.

**RED-FIRST — MEASURED on this module at this branch's head, over main
`7d9185ac`'s product bytes: eleven one-hunk sabotages, each applied to the
tree for one run, the module run, and the file restored; all eleven RED,
each at the assertion it targets:**
  * S1, the ack arm never selects (`escalation.py`, the ack query's WHERE
    gains `AND false`): RED at ③'s `ack_tasks == 1`;
  * S2, the deadline dropped (`AND a.ack_deadline < now()` removed): RED at
    ②'s control at once;
  * S3, the state filter widened to `a.state IN ('assigned','reassigned')`:
    RED at ④'s last beat, a second task on the redirected-away row;
  * S4, the ack breach never paged (`paging.py` arm 1 gains
    `AND t.kind <> 'assignment_ack'`): RED at ③'s page assertion;
  * P1, the ack arm 30 s early (`a.ack_deadline < now() + interval '30
    seconds'`): RED at the late control;
  * P1g, the ack arm `MARGIN` + 5 s early (`+ interval '15 seconds'`): RED
    at the late control;
  * P2, the ack arm 20 s late (`- interval '20 seconds'`): RED at ③'s
    `ack_tasks == 1`;
  * P5B, the page's seal carries a resident's SMS number (`paging.py`
    `_page` sets an `escalation_task` seal's `contact` from
    `spine.member_contacts`): RED at ③'s page-seal equality;
  * P6 and P6b, the resolve route records a fixed handle (`actor_ref=
    "r-okafor"`, then `"dean-rivera"`) instead of the session's: each RED
    at ④'s `resolved_by` per task;
  * P7, the redirect closes the open ack task (`assign/store.py`
    `reassign`): RED at ④'s "the redirect changed the open ack clock".
The member screens follow whole-payload equalities whose expected values
name no member, so no hunk turns a screen red first.

**Not sabotaged, so not measured here:** the one page per subject (0120's
unique constraint), the one open task per kind (0115's partial unique
index), and the resolve route's 409; the ack seal's and the folded
event's equalities; the routed clock still open at ④ and its answer's
200; and the last beat's routed count (the routed arm's skip of a card
whose assignee acknowledged).
"""
import json
import pathlib
import sys
import time
import unittest
from datetime import datetime, timedelta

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
#: The late control's margin, in seconds of the database's clock: one more
#: beat is taken at the first poll reading that puts `now()` within MARGIN
#: of the deadline, so an ack arm early by more than MARGIN is refused.
#: The beat and the clock read after it must both land before the deadline.
#: On the macOS host this was written on, the six beats of one run took
#: 0.047-0.328 s each and the poll reads about once a second, so 10 s
#: leaves wide room for a loaded host or emulated Linux. ponytail: a fixed
#: margin; the residual (an arm early by less than MARGIN) closes only
#: with a database-clock seam in the assign route.
MARGIN = 10
#: Every member identifier this campus's fixtures name: each resident's
#: ref, SMS number and address, and the reporter's address. `_named` adds
#: every ref and endpoint `spine.member_contacts` holds, so a seed this
#: list misses is screened too.
MEMBERS = (*loop.EP, *loop.EP.values(), *loop.MAIL.values(), j2.REPORTER)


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

    def _named(self, payload):
        """Every member identifier the payload carries: `MEMBERS`, and
        every ref and endpoint in `spine.member_contacts`, read now."""
        members = {*MEMBERS, *(v for row in self._read(
            "SELECT member_ref, endpoint FROM spine.member_contacts "
            "WHERE tenant_id = %s") for v in row)}
        text = json.dumps(payload)
        return sorted(m for m in members if m in text)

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
        routes = self._open(card, "card_waiting_owner_assigned")
        self.assertEqual(len(routes), 1, routes)
        [routed] = routes
        self.assertEqual(self._open(card, ACK), [])

        # ── ② THE HAND-OFF, ON THE SMALLEST CLOCK THE ROUTE TAKES.
        handed = self._post_as(desk, f"/api/console/cards/{card}/assign",
                               {"assignee_ref": ABSENT, "ack_minutes": 1})
        assigned_at = time.monotonic()
        self.assertEqual(handed.status_code, 200, handed.text)
        self.assertEqual(handed.json()["assigned_by"], DISPATCHER)
        first = handed.json()["assignment_id"]
        db_now, deadline, past = self._clock(first)
        self.assertFalse(past, f"the database's now() {db_now} is already "
                               f"past the route's ack_deadline {deadline}: "
                               f"either the host and database clocks "
                               f"disagree by more than the minute (an "
                               f"environment fault) or the route sealed a "
                               f"deadline already past (a product fault)")
        control = self._beat()
        self.assertEqual(control["stale"]["ack_tasks"], 0,
                         f"the ack clock fired at once, more than {MARGIN} "
                         f"s before its deadline: {control['stale']}")
        self.assertEqual(self._open(card, ACK), [],
                         "an assignment_ack task is open before the minute")

        # ── ③ THE REAL MINUTE, on the database's own clock.
        # ponytail: a real wait, about 60 s of this module's wall; the
        # upgrade is a database-clock seam in the assign route (a product
        # change, not this module's), after which no test need sleep.
        late = None
        while not past:
            if time.monotonic() - assigned_at > BOUND:
                self.fail(f"the database's now() {db_now} did not pass the "
                          f"ack_deadline {deadline} within {BOUND} s of the "
                          f"assign")
            if late is None and deadline - db_now <= timedelta(
                    seconds=MARGIN):
                # THE LATE CONTROL: one beat inside the last MARGIN s. It
                # proves something only if it ended before the deadline.
                late = self._beat()
                db_now, deadline, past = self._clock(first)
                if past:
                    self.fail(f"TIMING FAULT, not a verdict: the late "
                              f"control beat ended at the database's now() "
                              f"{db_now}, past the ack_deadline {deadline}; "
                              f"a beat took longer than the {MARGIN} s "
                              f"margin, so the control proves nothing")
                self.assertEqual(
                    (late["stale"]["ack_tasks"], late["page"]["pages_sent"]),
                    (0, 0), f"the ack clock fired more than {MARGIN} s "
                            f"before its deadline: {late['stale']} "
                            f"{late['page']}")
                self.assertEqual(self._open(card, ACK), [],
                                 f"an assignment_ack task is open more than "
                                 f"{MARGIN} s before its deadline")
            time.sleep(1)
            db_now, deadline, past = self._clock(first)
        if late is None:
            self.fail(f"TIMING FAULT, not a verdict: no clock reading fell "
                      f"within {MARGIN} s before the ack_deadline "
                      f"{deadline}, so the late control never ran")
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
            {**seal, "ack_deadline": datetime.fromisoformat(
                seal["ack_deadline"])},
            {"assignment_id": first, "assignee": ABSENT, "kind": ACK,
             "task_id": task, "ack_deadline": deadline,
             "_actor": {"type": "system_job", "ref": "escalation.sweep"}},
            "the ack seal is not exactly the breach")
        self.assertEqual(self._named(seal), [], "the ack seal names a member")
        [(page_id, subject_kind, channel, contact, paged_card,
          page_due)] = self._read(
            "SELECT page_id::text, subject_kind, channel, contact_ref, "
            "card_id::text, ack_deadline FROM spine.pages WHERE "
            "tenant_id = %s AND subject_id = %s", task)
        self.assertEqual((subject_kind, channel, contact, paged_card),
                         ("escalation_task", "seam", ONCALL, card))
        [paged] = [p for p in self._staged(card, "page.sent")
                   if p["subject_id"] == task]
        self.assertEqual(
            {**paged, "ack_deadline": datetime.fromisoformat(
                paged["ack_deadline"])},
            {"kind": ACK, "page_id": page_id,
             "subject_kind": "escalation_task", "subject_id": task,
             "contact": ONCALL, "channel": "seam", "ack_deadline": page_due,
             "_actor": {"type": "system_job", "ref": "paging.sweep"}},
            "the page's seal is not exactly its page row and the breach")
        self.assertEqual(self._named(paged), [],
                         "the page's seal names a member")

        # ONCE: the next beat neither re-opens nor re-pages; after it, the
        # staged word is folded, exactly once.
        again = self._beat()
        self.assertEqual((again["stale"]["ack_tasks"],
                          again["page"]["pages_sent"]), (0, 0),
                         f"a second beat re-clocked or re-paged: {again}")
        self.assertEqual(self._open(card, ACK), [task])
        self.assertEqual(len(self._sealed(card, "assign.stale_escalated")), 1)
        [(actor_type, actor_ref, folded)] = self._read(
            "SELECT actor_type, actor_ref, payload FROM spine.events WHERE "
            "tenant_id = %s AND card_id = %s AND "
            "literal = 'assign.stale_escalated'", card)
        # The fold moves `_actor` to the two actor columns and seals the
        # rest of the staged payload as it was (store/fold.py:468-469, 485).
        self.assertEqual(
            (actor_type, actor_ref, folded),
            ("system_job", "escalation.sweep",
             {k: v for k, v in seal.items() if k != "_actor"}),
            "the folded event is not the staged seal less its actor")
        self.assertEqual(self._named(folded), [],
                         "the folded event names a member")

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
        # TWO ANSWERERS: the dispatcher answers ①'s routed clock (still
        # open: only `resolve_stale_task` closes a task) under the desk's
        # session, the assignee the ack clock under hers. A handle that is
        # not the session's can match at most one of the two records.
        self.assertEqual(self._open(card, "card_waiting_owner_assigned"),
                         [routed], "the routed clock is not open at ④")
        routing = self._post_as(
            desk, f"/api/console/stale/{routed}/resolve",
            {"reason": "the corridor is handed on by name; the routing "
                       "clock is answered"})
        self.assertEqual(routing.status_code, 200, routing.text)
        self._sign_in(ASSIGNEE)
        accepted = self.client.post(
            f"/api/console/assignments/{moved.json()['assignment_id']}"
            f"/acknowledge", json={})
        self.assertEqual(accepted.status_code, 200, accepted.text)
        clock = f"/api/console/stale/{task}/resolve"
        why = {"reason": "the corridor is mine; I am walking to the panel"}
        self.assertEqual(self.client.post(clock, json=why).status_code, 200)
        self.assertEqual(self.client.post(clock, json=why).status_code, 409)
        self.assertEqual(dict(self._read(
            "SELECT task_id::text, resolved_by FROM spine.escalation_tasks "
            "WHERE tenant_id = %s AND task_id IN (%s, %s)", routed, task)),
            {routed: DISPATCHER, task: ASSIGNEE},
            "an answer is not recorded under the session that gave it")
        last = self._beat()
        self.assertEqual(last["stale"]["ack_tasks"], 0,
                         f"the redirected-away row breached again: "
                         f"{last['stale']}")
        self.assertEqual(last["stale"]["routed_tasks"], 0,
                         f"the routed clock re-opened on a card whose "
                         f"assignee acknowledged: {last['stale']}")
        self.assertEqual(self._open(card, ACK), [])


if __name__ == "__main__":
    unittest.main()
