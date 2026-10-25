"""JOURNEY 3 · FAILURE PATH, UNAVAILABLE STAFF — the unreached high-need
resident pages the on-call once, after hours, and a last inch a named human
walked stays walked.

**THE UNIT.** A witness for the capability ledger's rows G-J3-e and
J-2.unavailable (`exchange/CAPABILITY_LEDGER.md`). It advances them and moves
neither: a row's state changes only by a landing whose door cites a witness.
Journey 3's evening on the living loop's campus (Loop Hall; Wren high-need,
whose carrier refuses her number; Nadia, whose STOP suppresses her phone),
walked AFTER HOURS by the campus's own window: a named seat authorizes the
notice; the dispatching beat's fake wire refuses Wren; the last-inch organ
opens her task; the page lane's any-hour arm pages the on-call contact
(`paging.py:165-199`); the seat reads who is owed and the on-call's lane;
the seat walks her last inch; later after-hours beats open no task and send
no page; and the route's export is verified by the published CLI in its own
process. One method, for journey 3's reason: every beat is campus-wide.

| leg | property | refusal |
|---|---|---|
| ① the clock | `assemble_window` is configured and reads the story's 14:00 UTC (07:00 in America/Los_Angeles) as `after_hours`; the campus has exactly one on-call contact | — |
| ② authorized | the seat approves the beat's draft through the approve route (200) | — (journey 3's ① walks the approve refusals) |
| ③ the dispatching beat | two last inches open (Wren `channel_failed`, high-need, first; Nadia `endpoint_suppressed`); one high-need page; the on-call's lane holds exactly one `restore_reach_high_need` page, whose subject is Wren's task, to `loop-oncall` on the seam; no page of any kind names Nadia's task | a cookieless `/escalations` and a cookieless `/dispatch` are 401; the lane's response and the `page.sent` seal carry no resident's ref, number or address |
| ④ once | the next beat sends no page and opens no task; both last inches stand; still one task and one page for Wren | — |
| ⑤ the walk | the resolve route answers 200 with `resolved_by` the seat; Wren's events are `restore_reach.opened` then `restore_reach.resolved` | the same resolve again is 409 |
| ⑥ walked stays walked | on each of three after-hours beats: no task opens, Nadia alone stands, no page; the queue lists Nadia only; Wren's tasks, page and events are unchanged; the lane still lists the one page; Wren's SMS row is still `failed` | — |
| ⑦ the stranger | GREEN in its own process with the CA and the head pinned; from the bundle alone, one `restore_reach.opened` under `system_job`/`notify.restore_reach` and one `restore_reach.resolved` under `human`/the seat carry Wren's task; one `page.sent` names her task, the on-call contact and the seam, and no resident | — |

**WHICH SIDE OF THE LINE.** Every human act is an HTTP route under a session
cookie (approve, `/escalations`, resolve, `/dispatch`, the export); every
machine act is `worker.beat` with the campus's real `window_at`. SQL here is
read-only, with one campus-configuration write in `setUpClass`: the on-call
contact (`spine.oncall_contacts`, 0120), the same fixture fact journeys 1
and 2 and `test_walked_reach` write. No task, page or seal is written by
hand.

**THE DISCLOSURE PIN.** After the walk, Wren's page stays on `/dispatch`,
unacknowledged, beat after beat (⑥): the dispatch read serves every page
whose `acked_at IS NULL` (`console/dispatch_read.py`), and resolving the
last inch does not acknowledge the page (`console_api.py:2935`,
`console_acknowledge_page`, is a separate act). This file pins what the
product does; the day that changes, ⑥ must move with it.

**THE SIBLING, NAMED.** `test_walked_reach.py`'s
`test_a_PUBLIC_resolve_survives_beats_without_a_new_task_or_page`
(`:118-157`) is the focused witness of the walked property: report, approve,
a refused wire, one high-need page, resolve, three beats with no new task or
page, and the verifier, with `window_at` fixed to `business_hours`
(`:60-65`) and pages read by SQL. Journey 3 lists the high-need page under
"Walkable and not walked here" (`test_journey_3_recipient_guided.py:108-110`).
What this file adds: (1) journey 3's evening after hours by the campus's
real window, where the after-hours arm 1 (`paging.py:208-225`) and the
any-hour arm 3 both run, so every page assertion filters by subject kind
and subject id; (2) the page read through the on-call's lane route, with
its content-minimal shape; (3) the ordinary (not high-need) last inch never
paged; (4) the verified bundle carrying the page and the walk.

**LEGS NOT WALKED.**
  * The page's delivery: the channel is the seam (0120's CHECK); a page row
    and its seal claim the law ran, and nothing reaches a person.
  * Answering the page, and which seat may answer a page addressed to the
    on-call contact; journey 2 (`test_journey_2_operator_accepts.py`)
    walks acknowledging a page.
  * The page's own 30-minute ack clock (0120's seed,
    `db/migrations/0120_the_page_lane.sql:223`): read from
    `paging.py:109-151`, not driven. Its stale arm selects unacknowledged
    pages without regard to whether the subject was walked, and it runs on
    the database's `now()`, so it cannot fire inside this file.
  * The named-human leg of the 2026-08-11 sentence, which is staged
    (`paging.py:30-32`).
  * The backup seat.
  * The reconcile of an ambiguous send.
  * The email wire.

**WHAT THIS CANNOT DO.** The model is a stub and the SMS wire is a fake:
every accept here is a fake's accept. The anchoring authority is the local
test-TSA; doors 4506 and 4510 could not verify the verifier's OpenSSL path
on CI's OpenSSL 3.0.x, and this file drives that same path (journey 3's own
sentence). THE MIXED CLOCK, said once: the beats run at the story's `NOW`
for the window, while the page's clock runs on the database's `now()`.

**RED-FIRST — MEASURED on this module's first commit, on base `7d9185ac`:
four sabotages, each one hunk of product bytes applied, the module run, the
file restored with `git checkout` and the status checked empty; four red,
each at the assertion it targets.**
  * the sweep blind to a walk (`notify/restore_reach.py:828`, the walked
    check's `resolved_at IS NOT NULL` gaining `AND false`) → ⑥'s first
    beat opens a task for Wren again (`1 != 0` on `opened`), and that beat
    pages her anew;
  * the page lane's arm 3 selecting nothing (`paging.py:187`, `AND false`)
    → ③'s `high_need_pages` (`0 != 1`);
  * the page's `notice_id` key carrying the member's ref (`paging.py:180`,
    `r.notice_id` → `r.member_ref`) → ③'s `page.sent` seal names a
    resident;
  * the resolve's compare-and-swap without `AND resolved_at IS NULL`
    (`notify/restore_reach.py:971`) → ⑤'s second resolve answers 200, not
    409.

Not sabotaged, so not measured here: 0120's one-page-per-subject constraint,
0091's partial unique index, and the 401s.

No E* admission claim is made by this file; formal witness admission is a
separate record.
"""
import json
import os
import unittest
from unittest import mock

from packages.spine import worker
from packages.spine.tests import db_util
# Modules, not classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_journey_2_operator_accepts as j2
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests import test_walked_reach as walked
from packages.spine.window import assemble_window

T1, SEAT, WREN, NADIA = loop.T1, loop.SEAT, loop.WREN, loop.NADIA
#: ponytail: the fixture's residents only; read member_contacts to widen.
RESIDENTS = (*loop.EP, *loop.EP.values(), *loop.MAIL.values())
HIGH_NEED = "restore_reach_high_need"


class UnavailableStaff(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Register before acquisition, including a partly failed shared setup.
        env = mock.patch.dict(os.environ)
        cls.addClassCleanup(env.stop)
        env.start()
        cls.addClassCleanup(db_util.stop_db)
        cls.addClassCleanup(lambda: getattr(cls, "conn", None)
                            and cls.conn.close())
        cls.addClassCleanup(lambda: getattr(cls, "client", None)
                            and cls.client.close())
        db_util.start_db()
        loop.prepare_living_campus(cls)
        # The one campus-configuration fact: who the on-call is (0120).
        with cls.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s,%s)", (T1, j2.ONCALL))

    _understanding = loop.LivingLoop._understanding
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _rows = loop.LivingLoop._rows
    _sign_in = loop.LivingLoop._sign_in
    _authority = loop.LivingLoop._authority
    _skeptic = loop.LivingLoop._skeptic
    _queue = walked.WalkedReach._queue
    _history = walked.WalkedReach._history
    _approved = walked.WalkedReach._approved

    def _beat(self, *, wire=None, sign=None):
        out = worker.beat(self.conn, tenant_id=T1,
                          adapter=wire or loop.FakeWire(),
                          understanding=self._understanding(), sign=sign,
                          window_at=self.window, now=loop.NOW)
        self.assertEqual(out["errors"], {}, out)
        return out

    def _lane(self):
        """The on-call's lane: the response text and its open pages."""
        result = self.client.get("/api/console/dispatch")
        self.assertEqual(result.status_code, 200, result.text)
        return result.text, result.json()["pages"]

    def _high_need_on_lane(self):
        return [(p["page_id"], p["subject_id"], p["contact_ref"],
                 p["channel"]) for p in self._lane()[1]
                if p["subject_kind"] == HIGH_NEED]

    def _pages_of(self, subject_id, kind=None):
        with self.conn.cursor() as cur:
            cur.execute("SELECT subject_kind FROM spine.pages WHERE "
                        "tenant_id=%s AND subject_id=%s::uuid",
                        (T1, subject_id))
            return [k for (k,) in cur.fetchall() if kind in (None, k)]

    def _page_seals(self, subject_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.events WHERE tenant_id=%s "
                        "AND literal='page.sent' UNION ALL SELECT payload "
                        "FROM spine.event_staging WHERE tenant_id=%s AND NOT "
                        "folded AND literal='page.sent'", (T1, T1))
            return [p for (p,) in cur.fetchall()
                    if p["subject_id"] == subject_id]

    def _names_no_resident(self, text, where):
        for resident in RESIDENTS:
            self.assertNotIn(resident, text, f"{where} names a resident")

    def test_an_UNREACHED_HIGH_NEED_RESIDENT_PAGES_THE_ON_CALL_ONCE_and_a_WALKED_LAST_INCH_STAYS_WALKED(  # noqa: E501
            self):
        # ── ① THE CAMPUS AND ITS CLOCK: the real window, after hours.
        self.window, unconfigured = assemble_window(self.conn, tenant_id=T1)
        self.assertIsNone(unconfigured)
        self.assertEqual(self.window(loop.NOW), "after_hours",
                         "the story's 07:00 is not before the desk opens")
        with self.conn.cursor() as cur:
            cur.execute("SELECT contact_ref FROM spine.oncall_contacts "
                        "WHERE tenant_id=%s", (T1,))
            self.assertEqual(cur.fetchall(), [(j2.ONCALL,)])

        # ── ② THE AUTHORIZED NOTICE: the seat approves the draft (200).
        sign, _, ca_path = self._authority()
        card, notice = self._approved(
            "Loop Hall south stair has no power and the landing is dark.",
            sign)

        # ── ③ THE DISPATCHING BEAT: the carrier refuses Wren's number.
        sent = self._beat(wire=loop.FakeWire(refuse={loop.EP[WREN]}),
                          sign=sign)
        self.assertEqual(sent["last_inch"]["opened"], 2, sent)
        self.assertEqual(sent["page"]["high_need_pages"], 1, sent)
        self.client.cookies.clear()
        self.assertEqual(self.client.get("/api/console/escalations"
                                         ).status_code, 401)
        self._sign_in()
        owed = self._queue(notice)
        self.assertEqual([(e["member_ref"], e["reason"], e["high_need"])
                          for e in owed],
                         [(WREN, "channel_failed", True),
                          (NADIA, "endpoint_suppressed", False)])
        wren_task, nadia_task = owed[0]["task_id"], owed[1]["task_id"]
        self.client.cookies.clear()
        self.assertEqual(self.client.get("/api/console/dispatch"
                                         ).status_code, 401)
        self._sign_in()
        text, pages = self._lane()
        [page] = self._high_need_on_lane()
        self.assertEqual(page[1:], (wren_task, j2.ONCALL, "seam"))
        self.assertNotIn(nadia_task, {p["subject_id"] for p in pages})
        self.assertEqual(self._pages_of(nadia_task), [],
                         "the ordinary last inch was paged")
        self._names_no_resident(text, "the on-call's lane")
        [seal] = self._page_seals(wren_task)
        self._names_no_resident(json.dumps(seal), "the page.sent seal")

        # ── ④ ONCE, BEFORE THE WALK: no second page, no second task.
        once = self._beat(sign=sign)
        self.assertEqual(once["page"]["high_need_pages"], 0, once)
        self.assertEqual(once["last_inch"]["opened"], 0, once)
        self.assertEqual(once["last_inch"]["standing"], 2, once)
        tasks, wren_pages, _ = self._history(notice)
        self.assertEqual((len(tasks), len(wren_pages)), (1, 1))
        self.assertEqual(self._high_need_on_lane(), [page])

        # ── ⑤ THE WALK: a named human closes Wren's last inch, once.
        walk = f"/api/console/escalations/{wren_task}/resolve"
        reason = {"reason": "knocked at her door and told her the stair "
                            "is dark"}
        first = self.client.post(walk, json=reason)
        self.assertEqual(first.status_code, 200, first.text)
        self.assertEqual(first.json()["resolved_by"], SEAT)
        self.assertEqual(self.client.post(walk, json=reason).status_code,
                         409, "the walk was recorded twice")
        after_walk = self._history(notice)
        self.assertEqual(after_walk[2], [("restore_reach.opened", wren_task),
                                         ("restore_reach.resolved",
                                          wren_task)])
        self.assertEqual(len(after_walk[0]), 1)
        self.assertEqual(after_walk[0][0][2:4], (True, SEAT))
        self.assertEqual(len(after_walk[1]), 1)

        # ── ⑥ WALKED STAYS WALKED, AFTER HOURS.
        for _ in range(3):
            later = self._beat(sign=sign)
            self.assertEqual(later["last_inch"]["opened"], 0, later)
            self.assertEqual(later["last_inch"]["standing"], 1, later)
            self.assertEqual(later["page"]["high_need_pages"], 0, later)
            self.assertEqual([r["member_ref"] for r in self._queue(notice)],
                             [NADIA], "a walked person reappeared")
            self.assertEqual(self._history(notice), after_walk,
                             "the task, its events or its page changed")
            # THE DISCLOSURE PIN: a walk is not the page's answer.
            self.assertEqual(self._high_need_on_lane(), [page])
            self.assertEqual(self._rows(notice)[WREN][0], "failed",
                             "a human claim invented a transport receipt")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.pages WHERE tenant_id=%s "
                        "AND subject_kind=%s", (T1, HIGH_NEED))
            self.assertEqual(cur.fetchone()[0], 1)
        self.assertEqual(self._pages_of(nadia_task), [])

        # ── ⑦ THE STRANGER: the route's export, verified in its own
        # process; then the page and the walk read from the bundle alone.
        events = self._skeptic(card, ca_path)

        def of(literal, key):
            return [e for e in events if e["literal"] == literal
                    and e["payload"].get(key) == wren_task]

        self.assertEqual([(e["actor_type"], e["actor_ref"])
                          for e in of("restore_reach.opened", "task_id")],
                         [("system_job", "notify.restore_reach")])
        self.assertEqual([(e["actor_type"], e["actor_ref"])
                          for e in of("restore_reach.resolved", "task_id")],
                         [("human", SEAT)])
        [sealed] = of("page.sent", "subject_id")
        self.assertEqual((sealed["payload"]["contact"],
                          sealed["payload"]["channel"]), (j2.ONCALL, "seam"))
        self._names_no_resident(json.dumps(sealed["payload"]),
                                "the exported page")


if __name__ == "__main__":
    unittest.main()
