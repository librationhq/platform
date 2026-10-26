"""JOURNEY 3 · FAILURE PATH, UNAVAILABLE STAFF — the unreached high-need
resident pages the on-call once, after hours, and a last inch a named human
walked stays walked through every later beat this file takes, within
minutes of the walk by the database's `now()`.

**THE UNIT.** A witness for the capability ledger's rows G-J3-e and
J-2.unavailable (`exchange/CAPABILITY_LEDGER.md`). It advances them and moves
neither: a row's state changes only by a landing whose door cites a witness.
Journey 3's evening on the living loop's campus (Loop Hall; Wren high-need,
whose carrier refuses her number; Nadia, whose STOP suppresses her phone),
walked AFTER HOURS by the campus's own window: a named seat authorizes the
notice; the dispatching beat's fake wire refuses Wren; the last-inch organ
opens her task; the page lane's any-hour arm pages the on-call contact
(`paging.py:165-199`); the seat reads who is owed and the on-call's lane;
the seat walks her last inch; a second seat, in its own session, later
walks Nadia's ordinary last inch; every after-hours beat after the walk,
the one after the second walk included, opens no task and sends no page;
and the route's export is verified by the published CLI in its own
process and tells the two walkers apart. One method, for journey 3's
reason: every beat is campus-wide.

| leg | property | refusal |
|---|---|---|
| ① the clock | `assemble_window` is configured and reads the story's 14:00 UTC (07:00 in America/Los_Angeles) as `after_hours`; the campus has exactly one on-call contact | — |
| ② authorized | the seat approves the beat's draft through the approve route (200) | — (journey 3's ① walks the approve refusals) |
| ③ the dispatching beat | two last inches open (Wren `channel_failed`, high-need, first; Nadia `endpoint_suppressed`); one high-need page; the on-call's lane holds exactly one `restore_reach_high_need` page, whose subject is Wren's task, to `loop-oncall` on the seam; no page of any kind names Nadia's task; Wren's task holds exactly one page of any kind; every lane page goes to the one on-call contact on the seam, its id a random version-4 uuid and its deadline its sending plus the ack policy's minutes (`spine.send_policy`, read here) | a cookieless `/escalations` and a cookieless `/dispatch` are 401; the lane's response and the staged `page.sent` seal name no identifier the campus holds (every contact's `member_ref` and `endpoint`, every membership's `member_ref`, every report's `reporter_ref`), matched case-insensitively and each phone also by its digits alone; the seal equals, whole, the content-minimal shape built from Wren's page row (`class`, `notice_id`, `page_id`, `subject_kind`, `subject_id`, `contact`, `channel`, `ack_deadline`, and `_actor` `system_job`/`paging.sweep`; no `scope`); the lane's response equals, whole, every unacknowledged page row of the tenant in the read's order, with no assignment |
| ④ once | the next beat sends no page (the tenant's page set is the one read at the end of ③) and opens no task; both last inches stand; still one task and one page for Wren | — |
| ⑤ the walk | the resolve route answers 200 with `resolved_by` the seat; Wren's events are one `restore_reach.opened` and one `restore_reach.resolved` (their order is ⑦'s, by `seq`) | the same resolve again is 409 |
| ⑥ walked stays walked | on each of three after-hours beats, within minutes of the walk by the database's `now()`: no task opens, Nadia alone stands, no page; the queue lists Nadia only; Wren's tasks, page and events are unchanged; Wren's task has exactly its one high-need page under any kind, and the tenant's page set is the one read right after the walk; the lane, equal to the page rows, still lists her page unacknowledged with `stale_sealed_at` null; Wren's SMS row is still `failed` | — |
| ⑥b who walked | a second seat signs in and walks Nadia's ordinary last inch through the resolve route: 200 with `resolved_by` that seat; one more after-hours beat opens nothing, leaves nothing standing and sends no page: as on ⑥'s beats, Wren's task has exactly its one high-need page under any kind, the tenant's page set is the one read right after the walk, and Wren's SMS row is still `failed`; the queue is empty; Nadia's one task is resolved by the second seat and never paged; Wren's history and her lane entry are unchanged | the same resolve again is 409 |
| ⑦ the stranger | GREEN in its own process with the CA and the head pinned; from the bundle alone, for Wren and for Nadia, one `restore_reach.opened` under `system_job`/`notify.restore_reach` and, at a later `seq`, one `restore_reach.resolved` under `human`/the seat that walked her (Wren: the seat; Nadia: the second seat); one `page.sent` carries Wren's task under `system_job`/`paging.sweep`, its payload equal to ③'s pinned shape less `_actor` (the fold moves it into the actor columns), and names no identifier the campus holds; every `page.sent` in the bundle, whatever its subject or arm, names no resident identifier | — |

**WHICH SIDE OF THE LINE.** Every human act is an HTTP route under a session
cookie (approve, `/escalations`, resolve by the seat and, in a second
session, by the second seat, `/dispatch`, the export); every machine act is
`worker.beat` with the campus's real `window_at`. SQL here is read-only,
with one campus-configuration write in `setUpClass`: the on-call contact
(`spine.oncall_contacts`, 0120), the same fixture fact journeys 1 and 2 and
`test_walked_reach` write. No task, page or seal is written by hand. Three
things are not a seat's act, all in or after the lender fixture
(`test_living_loop.py:404-498`): the campus is its SQL-seeded campus
(roster, contacts, graph, and the tenant timezone the window reads);
Nadia's STOP is her own act, posted through the inbound SMS route
(`/webhooks/sms/inbound`); and the report is filed through the public
intake route (`POST /api/reports`, `api/app.py:769-771`), which takes no
session: neither its handler nor the app declares a dependency, and the
app adds no middleware.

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
any-hour arm 3 both run, so the one-page lane assertion filters by subject
kind and then subject id, while the re-page assertions of ③, ⑥ and ⑥b
read every kind: Wren's pages by subject id alone, and (④, ⑥, ⑥b) the
tenant's whole page set; (2) the page read through the on-call's lane
route, equal to the page rows, each lane page's own fields pinned by
structure, and its seal pinned whole to the content-minimal shape; (3) the
ordinary (not
high-need) last inch never paged, and walked by a second seat; (4) the
verified bundle carrying the page and both walks, each under its walker.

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
    the database's `now()`, so it cannot fire within a run shorter than
    the page's 30-minute ack clock.
  * The named-human leg of the 2026-08-11 sentence, which is staged
    (`paging.py:30-32`).
  * The backup seat.
  * The reconcile of an ambiguous send.
  * The email wire.

**WHAT THIS CANNOT DO.** The model is a stub and the SMS wire is a fake:
every accept here is a fake's accept. The anchoring authority is the local
test-TSA; doors 4506 and 4510 could not verify the verifier's OpenSSL path
on CI's OpenSSL 3.0.x, and this file drives that same path (journey 3's own
sentence, `test_journey_3_recipient_guided.py:115-117`). THE MIXED CLOCK,
said once: the beats run at the story's `NOW` for the window, while the
page's clock runs on the database's `now()`.
THE RESIDUAL: ⑥ drives later beats within minutes of the walk by the
database's `now()`. An expiry of the walk timed by the database's `now()`
and longer than the run (the walked check reading
`resolved_at > now() - interval '1 hour'` in place of
`resolved_at IS NOT NULL`) passes this file, as it passes
`test_walked_reach` and `test_restore_reach`: the sweep takes no `now`,
so the story's clock cannot age a resolution, and an aged `resolved_at`
would be a hand write that no route produces. Measured at this head:
that hunk leaves this file GREEN.
THE CEILING: `_lane` pins each page's id and deadline by structure, not
against a record the product cannot write. A page id that keeps the
version-4 and variant bits while its random bits carry a resident's ref,
and one offset written into both `sent_at` and `ack_deadline` of a page
row, each pass the lane, the staged seal and the export. Measured at this
head: each of those two hunks leaves this file GREEN. The upgrade path is
the `ponytail:` comment's.

**RED-FIRST — MEASURED at this file's head, on product bytes equal to base
`7d9185ac`: each sabotage one change to one product file (one entry, to
two) applied, the module run, the files restored with `git checkout` and
their diff checked empty; every one red as one failure at the assertion
it targets, except the three marked GREEN.**
  * arm 3's `extra` gaining the member's ref upper-cased → ③'s seal screen
    (the ref, matched case-insensitively);
  * arm 3's `extra` gaining her SMS endpoint without its `+` → ③'s seal
    screen (the phone, by its digits alone);
  * arm 3's `extra` gaining a key that names no member → ③'s seal
    equality;
  * the page's `notice_id` key carrying the member's ref (arm 3's SELECT,
    `r.notice_id` → `r.member_ref`) → ③'s seal screen;
  * a second chain organ after the page organ, so the beat folds the seal
    it pages → ③'s `store == "staging"` (`'events' != 'staging'`);
  * arm 1 re-paging a walked task as `escalation_task`, on her card or
    card-free → ⑥'s kind-blind read of her pages;
  * arm 1 paging, once a last inch on the notice is walked, its open
    ordinary last inch as `escalation_task` → ⑥'s tenant page set ("a page
    was sent after the walk");
  * the resolve route passing a constant resolver: the seat's handle →
    ⑥b's `resolved_by`; the second seat's → ⑤'s `resolved_by`;
  * the walked check honouring only a high-need walk (`AND high_need`) →
    ⑥b's beat (`opened`, `standing`, `high_need_pages` not all 0);
  * the dispatch read joining the task and serving its `member_ref` → ③'s
    lane screen;
  * the dispatch read serving every `page_id` upper-cased → ③'s lane
    equality;
  * the sweep blind to a walk (the walked check's
    `resolved_at IS NOT NULL` gaining `AND false`) → ⑥'s `opened`
    (`1 != 0`);
  * the page lane's arm 3 selecting nothing (`AND false`) → ③'s
    `high_need_pages` (`0 != 1`);
  * the resolve's compare-and-swap without `AND resolved_at IS NULL` → ⑤'s
    second resolve answers 200, not 409;
  * the walked check without its `member_ref` predicate → ⑥'s `standing`
    (`0 != 1`);
  * the walked branch re-inserting an open task for the same person → ⑥'s
    `high_need_pages` (`1 != 0`);
  * arm 3 without its `high_need` predicate → ③'s `high_need_pages`
    (`2 != 1`);
  * arm 1 re-paging a walked high-need task as `escalation_task` once no
    task on its notice is open (on her card; card-free; or only once the
    resolve act's seal for it exists), or once two last inches on its
    notice are walked → ⑥b's kind-blind read of her pages ("the walked
    person was paged again");
  * arm 1 paging the notice itself as `escalation_task` once every task
    on it is resolved → ⑥b's tenant page set ("a page was sent after the
    walk");
  * `_page` writing a high-need page's id from the member's ref bytes
    (zero-padded, or with a random tail) or as a name-based uuid of the
    ref → ③'s version-4 pin in `_lane`;
  * `_page` adding the member's SMS number's last four digits, as
    microseconds, to a high-need page's deadline → ③'s deadline pin in
    `_lane`;
  * arm 1's page rows carrying the on-call ref plus a resident's number,
    a hyphen inside its digits → ③'s contact pin in `_lane`;
  * arm 1 also paging her open high-need task as `escalation_task` → ③'s
    kind-blind read of her pages;
  * arm 1 paging an open ordinary last inch once its notice's high-need
    seal is folded → ④'s page set ("the beat before the walk sent a
    page");
  * arm 1's seal carrying one resident's ref → ⑦'s screen of every
    bundled page seal;
  * the second walk moving the notice's other members' failed SMS rows
    to `carrier_delivered`, with that move added to 0130's lawful edges
    (two files) → ⑥b's SMS row ("a human claim invented a transport
    receipt");
  * the walked check honouring a walk for an hour only, timed by the
    database's `now()` → GREEN: THE RESIDUAL above;
  * a high-need page's id keeping the version-4 and variant bits while
    its random bits carry the member's ref → GREEN: THE CEILING above;
  * the member's last four digits, as microseconds, added to both
    `sent_at` and `ack_deadline` of a high-need page → GREEN: THE CEILING
    above.

Not sabotaged, so not measured here: 0120's one-page-per-subject constraint,
0091's partial unique index, the 401s, the session guard's 401 bodies, and
the order of the exported events' `seq` (the fold assigns it; no product
hunk short of a fold change reorders it), and the `channel` half of the
lane's contact pin on its own (every arm copies the on-call contact's
channel, which 0120's CHECK holds to the seam).

No E* admission claim is made by this file; formal witness admission is a
separate record.
"""
import json
import os
import re
import unittest
import uuid
from datetime import datetime, timedelta
from unittest import mock

from packages.spine import worker
from packages.spine.tests import db_util
# Modules, not classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_journey_2_operator_accepts as j2
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests import test_walked_reach as walked
from packages.spine.window import assemble_window

T1, SEAT, WREN, NADIA = loop.T1, loop.SEAT, loop.WREN, loop.NADIA
HIGH_NEED = "restore_reach_high_need"
#: The `DispatchPage` fields (`console/dispatch_read.py`), in the read's
#: column order; the three datetimes are compared parsed.
LANE = ("page_id", "subject_kind", "subject_id", "card_id", "contact_ref",
        "channel", "sent_at", "ack_deadline", "stale_sealed_at")
WHEN = ("sent_at", "ack_deadline", "stale_sealed_at")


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
        """The on-call's lane: screened for every resident identifier, then
        equal, whole, to what the database holds — every unacknowledged
        page of the tenant (all kinds) in the read's order, each field its
        row's, and no assignment (none is `assigned` on this campus); then
        each served page pinned by structure: addressed to the one on-call
        contact on the seam, its id a random version-4 uuid, and its
        deadline its sending plus the ack policy's minutes."""
        result = self.client.get("/api/console/dispatch")
        self.assertEqual(result.status_code, 200, result.text)
        self._names_no_resident(result.text, "the on-call's lane")
        body = result.json()
        with self.conn.cursor() as cur:
            cur.execute("SELECT page_id, subject_kind, subject_id, card_id, "
                        "contact_ref, channel, sent_at, ack_deadline, "
                        "stale_sealed_at FROM spine.pages WHERE tenant_id=%s "
                        "AND acked_at IS NULL ORDER BY stale_sealed_at IS "
                        "NULL, sent_at, page_id", (T1,))
            rows = cur.fetchall()
            cur.execute("SELECT count(*) FROM spine.assignment_states WHERE "
                        "tenant_id=%s AND state='assigned'", (T1,))
            self.assertEqual(cur.fetchone()[0], 0)
        held = [{k: v if v is None or k in WHEN else str(v)
                 for k, v in zip(LANE, row)} for row in rows]
        served = [{k: datetime.fromisoformat(v) if v and k in WHEN else v
                   for k, v in p.items()} for p in body["pages"]]
        self.assertEqual(served, held, "the lane is not the page rows")
        self.assertEqual(body, {"pages": body["pages"], "assignments": []})
        # Each page's own fields, by structure: a row cannot vouch for
        # the fields it holds. The ack policy is read here by its own
        # SELECT, never through the product's reader.
        with self.conn.cursor() as cur:
            cur.execute("SELECT value FROM spine.send_policy WHERE "
                        "policy_key = 'oncall_page_ack' ORDER BY version "
                        "DESC LIMIT 1")
            ack = timedelta(minutes=cur.fetchone()[0]["minutes"])
        for p in served:
            self.assertEqual((p["contact_ref"], p["channel"]),
                             (j2.ONCALL, "seam"),
                             "a page is addressed past the on-call's seam")
            self.assertEqual(uuid.UUID(p["page_id"]).version, 4,
                             "a page id is not a random version-4 uuid")
            self.assertEqual(p["ack_deadline"] - p["sent_at"], ack,
                             "a page deadline is not its sending plus the "
                             "policy's minutes")
        return result.text, body["pages"]

    def _page_set(self):
        """The tenant's every page, any kind: (page_id, kind, subject, card)."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT page_id::text, subject_kind, subject_id::text,"
                        " card_id::text FROM spine.pages WHERE tenant_id=%s "
                        "ORDER BY page_id", (T1,))
            return cur.fetchall()

    def _identifiers(self):
        """Every resident identifier the campus holds, read now: each
        contact's `member_ref` and `endpoint`, each membership's
        `member_ref`, each report's non-null `reporter_ref`. Returns
        (identifier, is_phone) pairs; an sms endpoint is a phone."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT member_ref, endpoint, channel FROM "
                        "spine.member_contacts WHERE tenant_id=%s", (T1,))
            held = set()
            for ref, endpoint, channel in cur.fetchall():
                held |= {(ref, False), (endpoint, channel == "sms")}
            cur.execute("SELECT member_ref FROM spine.memberships WHERE "
                        "tenant_id=%s", (T1,))
            held |= {(ref, False) for (ref,) in cur.fetchall()}
            cur.execute("SELECT reporter_ref FROM spine.reports WHERE "
                        "tenant_id=%s AND reporter_ref IS NOT NULL", (T1,))
            held |= {(ref, False) for (ref,) in cur.fetchall()}
        return held

    def _high_need_on_lane(self):
        return [(p["page_id"], p["subject_id"], p["contact_ref"],
                 p["channel"], p["stale_sealed_at"]) for p in self._lane()[1]
                if p["subject_kind"] == HIGH_NEED]

    def _pages_of(self, subject_id, kind=None):
        with self.conn.cursor() as cur:
            cur.execute("SELECT subject_kind FROM spine.pages WHERE "
                        "tenant_id=%s AND subject_id=%s::uuid",
                        (T1, subject_id))
            return [k for (k,) in cur.fetchall() if kind in (None, k)]

    def _page_seals(self, subject_id):
        """(store, payload, actor_type, actor_ref) of each `page.sent` seal
        of the subject, folded or still staged."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT 'events', payload, actor_type, actor_ref "
                        "FROM spine.events WHERE tenant_id=%s AND "
                        "literal='page.sent' UNION ALL SELECT 'staging', "
                        "payload, NULL, NULL FROM spine.event_staging WHERE "
                        "tenant_id=%s AND NOT folded AND literal='page.sent'",
                        (T1, T1))
            return [r for r in cur.fetchall()
                    if r[1]["subject_id"] == subject_id]

    def _names_no_resident(self, text, where):
        """The screen: each identifier the campus holds, matched
        case-insensitively; each phone endpoint also by its digits alone
        (every non-digit stripped)."""
        # ponytail: two forms only. Past them, the staged seal and the
        # exported page are equal, whole, to the content-minimal shape,
        # whose row-sourced `page_id` and `ack_deadline` `_lane` pins by
        # structure, and every lane page is pinned to the on-call contact
        # on the seam; a page other than Wren's has its `subject_id` and
        # `card_id` held by the lane's row equality and this screen alone.
        # THE CEILING, measured green at this head: an id keeping the
        # version-4 and variant bits while its random bits carry a
        # resident, and one offset written into both clocks of a page row.
        # Upgrade path: a schema guard refusing an explicit `page_id` or
        # `sent_at` on insert, so both stay the database's.
        low = text.lower()
        for ident, is_phone in self._identifiers():
            self.assertNotIn(ident.lower(), low,
                             f"{where} names a resident (as written)")
            if is_phone:
                self.assertNotIn(re.sub(r"\D", "", ident), text,
                                 f"{where} names a resident (digits alone)")

    def test_an_UNREACHED_HIGH_NEED_RESIDENT_PAGES_THE_ON_CALL_ONCE_and_a_WALKED_LAST_INCH_STAYS_WALKED_THROUGH_THE_RUNS_LATER_BEATS(  # noqa: E501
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
        # The screen's read cannot drift to empty or partial.
        self.assertLessEqual({*loop.EP, *loop.EP.values(), *loop.MAIL.values(),
                              j2.REPORTER},
                             {ident for ident, _ in self._identifiers()})
        text, pages = self._lane()
        [page] = self._high_need_on_lane()
        self.assertEqual(page[1:], (wren_task, j2.ONCALL, "seam", None))
        self.assertNotIn(nadia_task, {p["subject_id"] for p in pages})
        self.assertEqual(self._pages_of(nadia_task), [],
                         "the ordinary last inch was paged")
        # Kind-blind, by subject id: her task holds exactly one page.
        self.assertEqual(self._pages_of(wren_task), [HIGH_NEED],
                         "her task holds a page beside the high-need one")
        with self.conn.cursor() as cur:
            cur.execute("SELECT page_id::text, card_id::text, contact_ref, "
                        "channel, ack_deadline, sent_at, acked_at, "
                        "stale_sealed_at FROM spine.pages WHERE tenant_id=%s "
                        "AND subject_id=%s::uuid", (T1, wren_task))
            [row] = cur.fetchall()
        self.assertEqual(row[1], str(card))
        # The page is sealed after this beat's fold (`worker.py`'s chain
        # organ runs before its page organ), so ③ reads it still staged.
        [(store, seal, _, _)] = self._page_seals(wren_task)
        self.assertEqual(store, "staging")
        self._names_no_resident(json.dumps(seal), "the page.sent seal")
        # The content-minimal shape (`paging.py`'s law and `_page`'s
        # payload), whole: any added or altered field refuses. No `scope`:
        # the page rides Wren's card. Its `page_id` and `ack_deadline` come
        # from her one page row; the lane read above serves that row and
        # its equality binds it, so `_lane`'s structural pins hold both.
        sealed_shape = {
            "class": "high_need_unreached", "notice_id": notice,
            "page_id": row[0], "subject_kind": HIGH_NEED,
            "subject_id": wren_task, "contact": j2.ONCALL, "channel": "seam",
            "ack_deadline": row[4],
            "_actor": {"type": "system_job", "ref": "paging.sweep"}}
        self.assertEqual(
            {**seal,
             "ack_deadline": datetime.fromisoformat(seal["ack_deadline"])},
            sealed_shape, "the page.sent seal is not the content-minimal "
            "shape")
        dispatched_pages = self._page_set()

        # ── ④ ONCE, BEFORE THE WALK: no second page, no second task.
        once = self._beat(sign=sign)
        self.assertEqual(once["page"]["high_need_pages"], 0, once)
        self.assertEqual(once["last_inch"]["opened"], 0, once)
        self.assertEqual(once["last_inch"]["standing"], 2, once)
        tasks, wren_pages, _ = self._history(notice)
        self.assertEqual((len(tasks), len(wren_pages)), (1, 1))
        self.assertEqual(self._high_need_on_lane(), [page])
        self.assertEqual(self._page_set(), dispatched_pages,
                         "the beat before the walk sent a page")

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
        walked_pages = self._page_set()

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
            # Kind-blind, by subject id: no page of any kind re-pages her.
            self.assertEqual(self._pages_of(wren_task), [HIGH_NEED],
                             "the walked person was paged again")
            self.assertEqual(self._page_set(), walked_pages,
                             "a page was sent after the walk")
            # THE DISCLOSURE PIN: a walk is not the page's answer. The
            # lane's whole equality holds the page unacknowledged and its
            # `stale_sealed_at` null.
            self.assertEqual(self._high_need_on_lane(), [page])
            self.assertEqual(self._rows(notice)[WREN][0], "failed",
                             "a human claim invented a transport receipt")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.pages WHERE tenant_id=%s "
                        "AND subject_kind=%s", (T1, HIGH_NEED))
            self.assertEqual(cur.fetchone()[0], 1)
        self.assertEqual(self._pages_of(nadia_task), [])

        # ── ⑥b WHO WALKED: a second seat walks Nadia's ordinary last inch.
        self._sign_in(loop.OTHER_SEAT)
        told = f"/api/console/escalations/{nadia_task}/resolve"
        met = {"reason": "met her in the lobby and told her the stair is "
                         "dark"}
        second = self.client.post(told, json=met)
        self.assertEqual(second.status_code, 200, second.text)
        self.assertEqual(second.json()["resolved_by"], loop.OTHER_SEAT)
        self.assertEqual(self.client.post(told, json=met).status_code, 409,
                         "the second walk was recorded twice")
        last = self._beat(sign=sign)
        self.assertEqual((last["last_inch"]["opened"],
                          last["last_inch"]["standing"],
                          last["page"]["high_need_pages"]), (0, 0, 0), last)
        # ⑥'s checks of her, on this beat too: walked stays walked.
        self.assertEqual(self._pages_of(wren_task), [HIGH_NEED],
                         "the walked person was paged again")
        self.assertEqual(self._page_set(), walked_pages,
                         "a page was sent after the walk")
        self.assertEqual(self._rows(notice)[WREN][0], "failed",
                         "a human claim invented a transport receipt")
        self.assertEqual(self._queue(notice), [])
        nadia = self._history(notice, NADIA)
        self.assertEqual([t[2:4] for t in nadia[0]],
                         [(False, loop.OTHER_SEAT)])
        self.assertEqual(self._pages_of(nadia_task), [],
                         "the ordinary last inch was paged")
        self.assertEqual(self._history(notice), after_walk)
        self.assertEqual(self._high_need_on_lane(), [page])
        self._sign_in()

        # ── ⑦ THE STRANGER: the route's export, verified in its own
        # process; then the page and the walks read from the bundle alone.
        events = self._skeptic(card, ca_path)

        def of(literal, key, subject=wren_task):
            return [e for e in events if e["literal"] == literal
                    and e["payload"].get(key) == subject]

        for task, opened_by, walked_by in (
                (wren_task, "notify.restore_reach", SEAT),
                (nadia_task, "notify.restore_reach", loop.OTHER_SEAT)):
            [opened] = of("restore_reach.opened", "task_id", task)
            [resolved] = of("restore_reach.resolved", "task_id", task)
            self.assertEqual((opened["actor_type"], opened["actor_ref"]),
                             ("system_job", opened_by))
            self.assertEqual((resolved["actor_type"], resolved["actor_ref"]),
                             ("human", walked_by))
            self.assertLess(opened["seq"], resolved["seq"])
        [sealed] = of("page.sent", "subject_id")
        self._names_no_resident(json.dumps(sealed["payload"]),
                                "the exported page")
        # Every page seal in the bundle, whatever its subject or arm.
        for e in events:
            if e["literal"] == "page.sent":
                self._names_no_resident(json.dumps(e["payload"]),
                                        "a bundled page seal")
        # The fold moves `_actor` into the actor columns; the rest is the
        # seal ③ pinned.
        self.assertEqual(
            {**sealed["payload"], "ack_deadline": datetime.fromisoformat(
                sealed["payload"]["ack_deadline"])},
            {k: v for k, v in sealed_shape.items() if k != "_actor"},
            "the exported page is not the content-minimal shape")
        self.assertEqual((sealed["actor_type"], sealed["actor_ref"]),
                         ("system_job", "paging.sweep"))


if __name__ == "__main__":
    unittest.main()
