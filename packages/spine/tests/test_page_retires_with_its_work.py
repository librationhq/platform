"""A RESOLVED HIGH-NEED FOLLOW-UP RETIRES ITS ON-CALL PAGE (issue #1066, first
slice; DD-011, DD-020).

The failures named before the code, each with its witness below:
  F1  a follow-up a named human resolved still wakes the backup, seals the page
      stale and lists it as waiting;
  F2  the item closes after the backup was told, and the campus is still sent
      to its manual runbook;
  F3  a retirement races the delivery's intent (before it, and after it);
  F4  a retirement races the stale arm (queued before it, and after it);
  F5  a page is born for a follow-up closed under it (both orders);
  F6  a retry or a double press of the resolve stamps twice;
  F7  the wrong actor: an unwitnessed caller retires a page; an addressed seat
      acknowledges a retired page; a seat never sent it is told otherwise;
  F8  a campus with no backup still goes manual for finished work; a task with
      no page answers otherwise than on main;
  F9  the worker dies between intent and send, and a try 2 follows retirement;
  F10 the closer is the primary the page would escalate past;
  F11 a retirement undone, forged or wrongly grounded at rest;
  F12 acknowledging a page closes the follow-up beneath it;
  F13 a manual path already owed is lost, or one never owed is admitted;
  F14 the retired row vanishes before the woken human looks, or never leaves;
  F15 one read of the lane lists a page both waiting and retired;
  G1  the role the product runs as re-points an open page of any kind at a
      follow-up already closed, and so retires it;
  G2  a page retires on a closed follow-up that was not a high-need one;
  G3  a retired page's subject, card, seat, channel or send time moves;
  G4  a session's search path changes what the guard and the belt read;
plus tables over the product's own declarations (the subject kinds, the
delivery phases, the attempt states, the slots and tries, the three ways a seat
is addressed, every refusal a retired page gives).

Everything runs on a fictional campus (`test_living_loop`'s), through the
report, approve, resolve, acknowledge, dispatch, manual-required and export
routes and the worker's own beats. Race tests call the page lane's own beat
functions on their own sessions and hold one order each: the first party is
held ON THE ROW, after its own write and before its commit, by a test trigger
waiting on a lock the test holds; the second is seen waiting on that row, by
the statement it waits in. Nothing depends on which waiter is woken first. Deadlines are aged earlier
only, as the database owner, on the database clock; nothing sleeps.
"""
import pathlib
import shutil
import sys
import tempfile
import threading
import time
import unittest
from datetime import datetime

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import page_delivery, page_retirement, paging, worker  # noqa: E402,E501
from packages.spine.api.console_api import (  # noqa: E402
    PAGE_NOT_ADDRESSED_TO_THIS_SEAT)
from packages.spine.api.oncall_roster import (  # noqa: E402
    MANUAL_FALLBACK_NOT_WAITING)
from packages.spine.console import dispatch_read  # noqa: E402
from packages.spine.notify import restore_reach  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# Modules, not classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_living_loop as loop  # noqa: E402
from packages.spine.tests import test_page_delivery as pd  # noqa: E402
from packages.spine.tests import test_page_delivery_journeys as journeys  # noqa: E402,E501
from packages.spine.tests import test_projection_honesty_catalog as catalog  # noqa: E402,E501
from packages.spine.tests import test_restore_reach as reach_fixture  # noqa: E402,E501

T1, WREN = loop.T1, loop.WREN
ONCALL, EP_ONCALL = journeys.ONCALL, journeys.EP_ONCALL
BACKUP, EP_BACKUP = journeys.BACKUP, journeys.EP_BACKUP
THIRD, EP_THIRD = "pg-1066-third", "+12015550166"
RESOLVER = loop.OTHER_SEAT
KIND = "restore_reach_high_need"
ACT = "restore_reach.resolved"
WITH_BACKUP = {"primary_ref": ONCALL, "primary_endpoint": EP_ONCALL,
               "backup_ref": BACKUP, "backup_endpoint": EP_BACKUP}
NO_BACKUP = {"primary_ref": ONCALL, "primary_endpoint": EP_ONCALL}
REASON = {"reason": "walked to the resident and explained the outage"}
BUSINESS = lambda now: "business_hours"  # noqa: E731
GUARD = "a_page_retires_only_on_closed_work"
#: The two refusals a retired page gives a seat, whole (DRAFT (A6) words).
RETIRED_SENTENCE = ("This page was retired because a named human closed the "
                    "item beneath it. Nothing was written.")
MANUAL_RETIRED_SENTENCE = ("This page was retired because a named human "
                           "closed the item beneath it before a manual path "
                           "was owed. Nothing was written.")
#: The guard's and the belt's refusals, whole (the migration's own words).
BORN_OPEN = "a page is born open: it carries no retirement (issue #1066)"
STAYS = ("a retired page stays as it was retired: its retirement, "
         "acknowledgement and stale stamp do not change (issue #1066)")
ACKED = "an acknowledged page is not retired (issue #1066)"
NAMED = "a page is retired in a named human's name (issue #1066)"
GROUNDS = ("a high-need page is retired only once its follow-up is closed, in "
           "the name of the human who closed it (issue #1066)")
UNWIRED = "no closing act is wired for this kind yet (issue #1066)"
BORN_WITH = ("a page keeps the subject, card, seat, channel and send time it "
             "was born with (issue #1066)")
AS_IT_STANDS = ("a page retires as it stands: its deadline, acknowledgement "
                "and stale stamp do not move in the retiring update "
                "(issue #1066)")
BELT = ("a retired page is not delivered, escalated or moved: a named human "
        "closed its work (issue #1066)")


class Wire(pd.FakeWire):
    """`test_page_delivery.FakeWire`, refusing WREN's number (the notice's
    failed send that opens her follow-up)."""

    def __init__(self, **kw):
        super().__init__(refuse={loop.EP[WREN]}, **kw)


class Opens(Wire):
    """A wire that opens first (`provider.opened` asks the class), recording
    each open: a page no read admits is never even opened."""

    def __init__(self):
        super().__init__()
        self.opened = []

    def open_send(self, *, endpoint, body, client_ref):
        self.opened.append(body)
        wire = self

        class _Open:
            def send(self):
                return pd.FakeWire.send(wire, endpoint=endpoint, body=body,
                                        client_ref=client_ref)

            def close(self):
                pass
        return _Open()


def _opened(wire, page):
    return [b for b in wire.opened if page in b]


def _texts(wire, endpoint, page):
    """The sends to `endpoint` whose body names `page` (never a beat total)."""
    return [s for s in wire.sent if s[0] == endpoint and page in s[1]]


class _Campus(unittest.TestCase):
    """The living campus, its roster and its seats; helpers only."""

    _sign_in = loop.LivingLoop._sign_in
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _understanding = loop.LivingLoop._understanding
    _row = reach_fixture.RestoreReach._row

    @classmethod
    def _campus(cls):
        """After the class's own `db_util.start_db()`."""
        journeys._Journey._open.__func__(cls)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash) VALUES (%s, %s, 'Seat three', "
                "crypt(%s, gen_salt('bf')))", (T1, THIRD, loop.PW))
        from packages.spine.tests.test_proof_export import _generate_local_tsa
        tsa = tempfile.mkdtemp(prefix="libration-1066-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        cls.signer = (sign,)
        cls.texts = 0

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    # ── acts through the public entries ───────────────────────────────
    def _roster(self, body):
        self._sign_in()
        r = self.client.put("/api/console/oncall/roster", json=body)
        self.assertEqual(r.status_code, 200, r.text)

    def _beat(self, wire=None):
        out = worker.beat(self.conn, tenant_id=T1, adapter=wire,
                          understanding=self._understanding(), sign=self.signer[0],
                          window_at=BUSINESS, now=loop.NOW)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(out["page_delivery"].get("failed", {}), {}, out)
        return out

    def _deliver(self, wire):
        """One pass of the page lane's delivery organ, refusing nothing."""
        out = page_delivery.beat(self.conn, tenant_id=T1, wire=wire)
        self.assertEqual(out.get("failed", {}), {}, out)
        return out

    def _high_need(self, wire):
        """A report, a beat, an approval through the route, then a beat with
        `wire`: WREN's send is refused, her follow-up opens and its page goes
        to the primary. Returns (card, task, page)."""
        type(self).texts += 1
        card = self._report(f"Loop Hall stair {self.texts} has no power and "
                            "its lights are out.")
        self._beat()
        notice, state = self._notice_of(card)
        self.assertEqual(state, "draft")
        self._sign_in()
        r = self.client.post(f"/api/console/notices/{notice}/approve",
                             json={"reason": "residents need the guidance"})
        self.assertEqual(r.status_code, 200, r.text)
        self._beat(wire)
        task, page = self._task_and_page(notice)
        self.assertIsNotNone(page, "no page was written for her follow-up")
        return card, task, page

    def _quiet_page(self):
        """A high-need follow-up and its page, written by the lane and never
        delivered (the race tests' fresh page). Returns (card, task, page)."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        notice = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card, entities=[loop.HALL],
            owner_ref=loop.DESK, now=loop.NOW)["notice_id"]
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref=loop.SEAT, reason="fixture outage")
        self._row(notice, WREN, "sms", "failed")
        restore_reach.open_restore_reach_tasks(self.conn, tenant_id=T1,
                                               notice_id=notice)
        task, page = self._task_and_page(notice)
        if page is None:
            paging.sweep_pages(self.conn, tenant_id=T1, window_at=BUSINESS)
            task, page = self._task_and_page(notice)
        return card, task, page

    def _quiet_task(self):
        """A high-need follow-up with no page yet."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        notice = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card, entities=[loop.HALL],
            owner_ref=loop.DESK, now=loop.NOW)["notice_id"]
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref=loop.SEAT, reason="fixture outage")
        self._row(notice, WREN, "sms", "failed")
        restore_reach.open_restore_reach_tasks(self.conn, tenant_id=T1,
                                               notice_id=notice)
        task, page = self._task_and_page(notice)
        self.assertIsNone(page)
        return notice, task

    def _task_and_page(self, notice):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT r.task_id::text, p.page_id::text "
                "FROM spine.restore_reach_tasks r LEFT JOIN spine.pages p "
                "ON p.tenant_id = r.tenant_id AND p.subject_kind = %s "
                "AND p.subject_id = r.task_id WHERE r.tenant_id = %s "
                "AND r.notice_id = %s AND r.member_ref = %s AND r.high_need",
                (KIND, T1, notice, WREN))
            [(task, page)] = cur.fetchall()
        return task, page

    def _resolve(self, task, seat=RESOLVER, status=200):
        self._sign_in(seat)
        r = self.client.post(f"/api/console/escalations/{task}/resolve",
                             json=REASON)
        self.assertEqual(r.status_code, status, r.text)
        self._sign_in()
        return r

    def _ack(self, page, seat):
        self._sign_in(seat)
        r = self.client.post(f"/api/console/pages/{page}/acknowledge",
                             json={})
        self._sign_in()
        return r

    def _lane(self):
        self._sign_in()
        r = self.client.get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _manual_listed(self):
        self._sign_in()
        r = self.client.get("/api/console/pages/manual-required")
        self.assertEqual(r.status_code, 200, r.text)
        return [p["page_id"] for p in r.json()["pages"]]

    def _export(self, card):
        """The card's sealed export, after a beat folds what was staged."""
        self._beat()
        self._sign_in()
        r = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()["events"]

    # ── the record, read as the owner ────────────────────────────────
    def _one(self, sql, args):
        with self.conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchone()

    def _page_row(self, page):
        return self._one(
            "SELECT acked_at, acked_by, retired_at, retired_by, retired_act, "
            "stale_sealed_at FROM spine.pages WHERE tenant_id = %s "
            "AND page_id = %s", (T1, page))

    def _staged(self, page, literal):
        return self._one(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = %s AND payload->>'page_id' = %s",
            (T1, literal, page))[0]

    def _attempts(self, page):
        with self.conn.cursor() as cur:
            cur.execute("SELECT slot, try_no, state, created_at FROM "
                        "spine.page_delivery_attempts WHERE tenant_id = %s "
                        "AND page_id = %s ORDER BY created_at", (T1, page))
            return cur.fetchall()

    def _delivery(self, page):
        return self._one("SELECT phase FROM spine.page_deliveries WHERE "
                         "tenant_id = %s AND page_id = %s", (T1, page))

    def _age(self, page):
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.pages SET ack_deadline = now() - "
                        "interval '1 minute' WHERE tenant_id = %s "
                        "AND page_id = %s", (T1, page))

    def _age_backup(self, page, by="1 minute"):
        with self.conn.cursor() as cur:
            # both stamps together, so the row's deadline CHECK holds
            cur.execute("UPDATE spine.page_deliveries SET backup_deadline = "
                        "now() - %s::interval, escalated_at = now() - "
                        "%s::interval - ack_minutes * interval '1 minute' "
                        "WHERE tenant_id = %s AND page_id = %s",
                        (by, by, T1, page))

    def _retired_entry(self, page, task, card, by):
        """The whole `retired` entry the lane must carry for `page`."""
        at = self._page_row(page)[2]
        return {"page_id": page, "subject_kind": KIND, "subject_id": task,
                "card_id": card, "retired_act": ACT, "retired_by": by,
                "retired_at": at}

    def _assert_retired_on_lane(self, page, task, card, by):
        lane = self._lane()
        self.assertNotIn(page, [p["page_id"] for p in lane["pages"]])
        [entry] = [r for r in lane["retired"] if r["page_id"] == page]
        entry["retired_at"] = datetime.fromisoformat(entry["retired_at"])
        self.assertEqual(entry, self._retired_entry(page, task, card, by))


class TheGap(_Campus):
    """Gap tests: the worker's own beats, the routes, the export."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._campus()

    def test_F1_a_follow_up_a_named_human_resolved_does_not_wake_the_backup(
            self):
        self._roster(WITH_BACKUP)
        wire = Wire()
        card_a, task_a, a = self._high_need(wire)
        card_b, task_b, b = self._high_need(wire)
        for page in (a, b):
            self.assertEqual(len(_texts(wire, EP_ONCALL, page)), 1)
        self._resolve(task_a)
        self._age(a)
        self._age(b)
        self._beat(wire)
        self._beat(wire)
        # A: retired, in the resolver's name, and nothing more moved.
        self.assertEqual(_texts(wire, EP_BACKUP, a), [])
        self.assertEqual(len(_texts(wire, EP_ONCALL, a)), 1)
        self.assertIsNone(self._delivery(a))
        self.assertEqual([r[:3] for r in self._attempts(a)],
                         [("primary", 1, "accepted")])
        acked_at, acked_by, retired_at, retired_by, act, stale = \
            self._page_row(a)
        self.assertEqual((acked_at, acked_by, retired_by, act, stale),
                         (None, None, RESOLVER, ACT, None))
        resolved_at = self._one(
            "SELECT resolved_at FROM spine.restore_reach_tasks WHERE "
            "tenant_id = %s AND task_id = %s", (T1, task_a))[0]
        self.assertGreaterEqual(retired_at, resolved_at)
        self._assert_retired_on_lane(a, task_a, card_a, RESOLVER)
        self.assertNotIn(a, self._manual_listed())
        events = self._export(card_a)
        self.assertEqual([e["literal"] for e in events
                          if e["payload"].get("page_id") == a],
                         ["page.sent", "page.delivery_attempted"])
        # B, the control: not resolved, so its backup is woken once.
        self.assertEqual(len(_texts(wire, EP_BACKUP, b)), 1)
        self.assertIn(b, [p["page_id"] for p in self._lane()["pages"]])
        self.assertNotIn(b, [r["page_id"] for r in self._lane()["retired"]])
        self.assertIn("page.stale_escalated",
                      [e["literal"] for e in self._export(card_b)
                       if e["payload"].get("page_id") == b])
        self.assertIsNone(self._page_row(b)[2])

    def test_F2_the_item_closes_after_the_backup_was_told(self):
        self._roster(WITH_BACKUP)
        wire = Wire()
        card, task, page = self._high_need(wire)
        self._age(page)
        self._beat(wire)
        self.assertEqual(len(_texts(wire, EP_BACKUP, page)), 1)
        self.assertEqual(self._delivery(page), ("backup",))
        self._resolve(task, seat=BACKUP)
        self._age_backup(page)
        self._beat(wire)
        self._beat(wire)
        self.assertNotIn(page, self._manual_listed())
        self.assertEqual(self._delivery(page), ("backup",))
        self.assertEqual(len(_texts(wire, EP_BACKUP, page)), 1)
        self._assert_retired_on_lane(page, task, card, BACKUP)
        chain = [(e["literal"], e["payload"].get("slot"))
                 for e in self._export(card)
                 if e["payload"].get("page_id") == page]
        self.assertEqual(chain, [("page.sent", None),
                                 ("page.delivery_attempted", "primary"),
                                 ("page.stale_escalated", None),
                                 ("page.delivery_attempted", "backup")])
        self.assertLessEqual(self._page_row(page)[5], self._page_row(page)[2])

    def test_F6_a_retry_or_double_press_retires_once(self):
        self._roster(WITH_BACKUP)
        card, task, page = self._high_need(Wire())
        first = self._resolve(task)
        before = self._page_row(page)
        second = self._resolve(task, status=409)
        self.assertIn(repr(RESOLVER), second.json()["detail"])
        self.assertEqual(self._page_row(page), before)
        self.assertEqual(first.json()["resolved_by"], RESOLVER)
        resolved = [e for e in self._export(card)
                    if e["literal"] == "restore_reach.resolved"
                    and e["payload"]["task_id"] == task]
        self.assertEqual(len(resolved), 1)

    def test_F7_only_a_lawful_closer_retires_and_a_retired_page_answers_nobody(  # noqa: E501
            self):
        self._roster(WITH_BACKUP)
        wire = Wire()
        _, task, page = self._high_need(wire)
        # (a) the route's existing refusals retire nothing.
        self.client.cookies.clear()
        r = self.client.post(f"/api/console/escalations/{task}/resolve",
                             json=REASON)
        self.assertEqual(r.status_code, 401, r.text)
        self._sign_in(RESOLVER)
        for body in ({**REASON, "resolver_ref": ONCALL}, {"reason": "   "}):
            r = self.client.post(f"/api/console/escalations/{task}/resolve",
                                 json=body)
            self.assertEqual(r.status_code, 422, r.text)
        self.assertEqual(self._page_row(page)[2:5], (None, None, None))
        self._age(page)
        self._beat(wire)
        self.assertEqual(len(_texts(wire, EP_BACKUP, page)), 1)
        # (b) after a lawful resolve, the seats it was sent to are refused.
        self._resolve(task)
        for seat in (ONCALL, BACKUP):
            r = self._ack(page, seat)
            self.assertEqual((r.status_code, r.json()["detail"]),
                             (409, RETIRED_SENTENCE), seat)
        # (c) a seat it was never sent to is told so, first.
        r = self._ack(page, loop.SEAT)
        self.assertEqual((r.status_code, r.json()["detail"]),
                         (403, PAGE_NOT_ADDRESSED_TO_THIS_SEAT))
        self.assertEqual(self._staged(page, "page.acknowledged"), 0)
        self.assertEqual(self._page_row(page)[:2], (None, None))

    def test_F8_a_campus_with_no_backup_goes_nowhere_for_closed_work(self):
        self._roster(NO_BACKUP)
        wire = Wire()
        _, task, page = self._high_need(wire)
        self._resolve(task)
        self._age(page)
        self._beat(wire)
        self._beat(wire)
        self.assertIsNone(self._delivery(page))
        self.assertNotIn(page, self._manual_listed())
        self.assertEqual(self._staged(page, "page.stale_escalated"), 0)

    def test_F8b_a_task_with_no_page_retires_nothing_and_answers_as_on_main(
            self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        notice = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card, entities=[loop.HALL],
            owner_ref=loop.DESK, now=loop.NOW)["notice_id"]
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref=loop.SEAT, reason="fixture outage")
        self._row(notice, WREN, "sms", "failed")
        restore_reach.open_restore_reach_tasks(self.conn, tenant_id=T1,
                                               notice_id=notice)
        task, page = self._task_and_page(notice)
        self.assertIsNone(page)
        retired = self._one("SELECT count(*) FROM spine.pages WHERE "
                            "tenant_id = %s AND retired_at IS NOT NULL",
                            (T1,))[0]
        r = self._resolve(task)
        got = r.json()
        stamp = self._one("SELECT resolved_at FROM spine.restore_reach_tasks "
                          "WHERE tenant_id = %s AND task_id = %s",
                          (T1, task))[0]
        self.assertEqual(
            {k: got[k] for k in ("task_id", "notice_id", "member_ref",
                                 "high_need", "resolved_by", "resolved_at")},
            {"task_id": task, "notice_id": notice, "member_ref": WREN,
             "high_need": True, "resolved_by": RESOLVER,
             "resolved_at": stamp.isoformat()})
        self.assertEqual(self._one("SELECT count(*) FROM spine.pages WHERE "
                                   "tenant_id = %s AND retired_at IS NOT "
                                   "NULL", (T1,))[0], retired)

    def test_F10_the_primary_closes_the_item_without_acknowledging(self):
        self._roster(WITH_BACKUP)
        wire = Wire()
        card, task, page = self._high_need(wire)
        card2, task2, page2 = self._high_need(wire)
        self._resolve(task, seat=ONCALL)
        self._resolve(task2, seat=BACKUP)
        self._age(page)
        self._age(page2)
        self._beat(wire)
        for p in (page, page2):
            self.assertEqual(_texts(wire, EP_BACKUP, p), [])
            self.assertEqual(self._page_row(p)[:2], (None, None))
        # two retired rows, two different closers, in one read
        self._assert_retired_on_lane(page, task, card, ONCALL)
        self._assert_retired_on_lane(page2, task2, card2, BACKUP)

    def test_F12_acknowledging_a_page_closes_nothing_beneath_it(self):
        self._roster(WITH_BACKUP)
        _, task, page = self._high_need(Wire())
        r = self._ack(page, ONCALL)
        self.assertEqual(r.status_code, 200, r.text)
        self._sign_in()
        queue = self.client.get("/api/console/escalations")
        self.assertIn(task, [e["task_id"] for e in
                             queue.json()["escalations"]])
        self.assertEqual(self._page_row(page)[2:5], (None, None, None))
        self.assertNotIn(page, [r["page_id"] for r in self._lane()["retired"]])

    def test_F13_a_manual_path_already_owed_is_kept_and_one_never_owed_is_refused(  # noqa: E501
            self):
        # (a) no backup: the page goes manual, then another seat closes it.
        self._roster(NO_BACKUP)
        wire = Wire()
        card, task, page = self._high_need(wire)
        self._age(page)
        self._beat(wire)
        self.assertEqual(self._delivery(page), ("manual_required",))
        self.assertIn(page, self._manual_listed())
        self._resolve(task)
        self.assertNotIn(page, self._manual_listed())
        r = self.client.post(f"/api/console/pages/{page}/manual-fallback",
                             json={"outcome": "reached",
                                   "reached_ref": "desk-2026"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._delivery(page), ("manual_required",))
        recorded = [e for e in self._export(card)
                    if e["literal"] == "page.manual_fallback_recorded"
                    and e["payload"]["page_id"] == page]
        self.assertEqual([(e["actor_ref"], e["payload"]) for e in recorded],
                         [(loop.SEAT, {"page_id": page, "outcome": "reached",
                                       "reached_ref": "desk-2026"})])
        # ...and a second record is the existing refusal, whole.
        r = self.client.post(f"/api/console/pages/{page}/manual-fallback",
                             json={"outcome": "attempted"})
        self.assertEqual((r.status_code, r.json()["detail"]),
                         (409, MANUAL_FALLBACK_NOT_WAITING))
        # (a2) a backup past its deadline at retirement owed the manual path
        # already: the record is admitted and the phase does not move.
        self._roster(WITH_BACKUP)
        card, task, page = self._high_need(wire)
        self._age(page)
        self._beat(wire)
        self.assertEqual(self._delivery(page), ("backup",))
        self._age_backup(page)
        self._resolve(task)
        r = self.client.post(f"/api/console/pages/{page}/manual-fallback",
                             json={"outcome": "attempted"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._delivery(page), ("backup",))
        self.assertEqual(self._staged(page, "page.manual_fallback_recorded"),
                         1)

    def test_F13b_a_retired_page_never_owed_the_manual_path_is_refused(self):
        self._roster(WITH_BACKUP)
        wire = Wire()
        # (b1) no escalation row at retirement.
        _, task, page = self._high_need(wire)
        self._resolve(task)
        # (b2) a backup whose deadline had not passed at retirement, passed
        # since.
        _, task2, page2 = self._high_need(wire)
        self._age(page2)
        self._beat(wire)
        self.assertEqual(self._delivery(page2), ("backup",))
        self._resolve(task2)
        # its deadline passes after the retirement, and before the record
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.page_deliveries d SET backup_deadline = "
                "p.retired_at + interval '1 millisecond', escalated_at = "
                "p.retired_at + interval '1 millisecond' - d.ack_minutes * "
                "interval '1 minute' FROM spine.pages p WHERE p.tenant_id = "
                "d.tenant_id AND p.page_id = d.page_id AND d.tenant_id = %s "
                "AND d.page_id = %s RETURNING d.backup_deadline <= now()",
                (T1, page2))
            self.assertEqual(cur.fetchone(), (True,))
        for p in (page, page2):
            self._sign_in()
            r = self.client.post(f"/api/console/pages/{p}/manual-fallback",
                                 json={"outcome": "attempted"})
            self.assertEqual((r.status_code, r.json()["detail"]),
                             (409, MANUAL_RETIRED_SENTENCE), p)
            self.assertEqual(
                self._staged(p, "page.manual_fallback_recorded"), 0)

    def test_F14_the_retired_row_stays_while_a_woken_human_may_look(self):
        self._roster(WITH_BACKUP)
        wire = Wire()
        card, task, page = self._high_need(wire)
        self._age(page)
        self._beat(wire)
        self._resolve(task)
        # (a) every deadline far in the past: still listed.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.pages SET ack_deadline = now() - "
                        "interval '30 days' WHERE tenant_id = %s "
                        "AND page_id = %s", (T1, page))
        self._age_backup(page, "30 days")
        self._assert_retired_on_lane(page, task, card, RESOLVER)
        # (b) a retired page nothing reached for is not listed.
        _, quiet_task, quiet = self._quiet_page()
        self._resolve(quiet_task)
        opens = Opens()
        self._deliver(opens)
        self.assertEqual(_opened(opens, quiet), [], "a first try was opened")
        self.assertIsNotNone(self._page_row(quiet)[2])
        lane = self._lane()
        self.assertNotIn(quiet, [r["page_id"] for r in lane["retired"]])
        self.assertNotIn(quiet, [p["page_id"] for p in lane["pages"]])
        # (c) one part alone: past the window it leaves; with a clock row
        # missing it has no end. Owner statements, rolled back.
        minutes = sum(self._one(
            "SELECT (value->>'minutes')::numeric FROM spine.send_policy "
            "WHERE policy_key = %s ORDER BY version DESC LIMIT 1", (k,))[0]
            for k in ("oncall_page_ack", page_delivery.BACKUP_ACK))
        conn = psycopg.connect(db_util.DSN)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        back = f"{int(minutes) + 1} minutes"
        conn.execute(f"ALTER TABLE spine.pages DISABLE TRIGGER {GUARD}")
        conn.execute("ALTER TABLE spine.page_delivery_attempts "
                     "DISABLE TRIGGER USER")
        conn.execute("UPDATE spine.pages SET retired_at = now() - "
                     "%s::interval WHERE page_id = %s", (back, page))
        conn.execute("UPDATE spine.page_delivery_attempts SET created_at = "
                     "now() - %s::interval WHERE page_id = %s", (back, page))
        gone = dispatch_read.open_dispatch(conn, tenant_id=T1)
        conn.execute("ALTER TABLE spine.send_policy DISABLE TRIGGER USER")
        conn.execute("DELETE FROM spine.send_policy WHERE policy_key = %s",
                     (page_delivery.BACKUP_ACK,))
        endless = dispatch_read.open_dispatch(conn, tenant_id=T1)
        conn.rollback()
        self.assertNotIn(page, [r.page_id for r in gone.retired])
        self.assertIn(page, [r.page_id for r in endless.retired])
        self._assert_retired_on_lane(page, task, card, RESOLVER)


class _Held:
    """A party run in a thread, and the statement it is seen waiting in."""

    def __init__(self, fn):
        self.error = None
        self.result = None

        def run():
            try:
                self.result = fn()
            except BaseException as exc:  # noqa: BLE001 — re-raised below
                self.error = exc
        self.thread = threading.Thread(target=run, daemon=True)
        self.thread.start()

    def join(self):
        self.thread.join(30)
        if self.thread.is_alive():
            raise AssertionError("a race party never finished")
        if self.error is not None:
            raise self.error
        return self.result


class TheRaces(_Campus):
    """Each race in one fixed order, held by a lock or an Event the test holds;
    the step after the release is the test's own."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._campus()

    def setUp(self):
        self._roster(WITH_BACKUP)

    def _session(self, autocommit=True):
        conn = psycopg.connect(db_util.DSN, autocommit=autocommit)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        conn.execute("SET lock_timeout = '20s'")
        if not autocommit:
            conn.commit()
        return conn

    def _seen(self, pattern, party):
        """Wait (never sleeping) until a backend waits on a lock in a
        statement LIKE `pattern`, or until `party` finished without waiting.
        Returns the statement seen, or None (asserted last, after the
        behaviour)."""
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            row = self._one(
                "SELECT query FROM pg_stat_activity WHERE wait_event_type = "
                "'Lock' AND query LIKE %s", (pattern,))
            if row is not None:
                return row[0]
            if not party.thread.is_alive():
                return None
        raise AssertionError(f"nobody was seen waiting in {pattern!r}")

    def _sweep(self, conn):
        return paging.sweep_pages(conn, tenant_id=T1, window_at=BUSINESS)

    def test_F3a_a_retirement_before_the_delivery_intent_sends_nothing(self):
        card, task, page = self._quiet_page()
        held = HeldOpen(page)
        party = _Held(lambda: page_delivery.beat(self._session(),
                                                 tenant_id=T1, wire=held))
        self.assertTrue(held.entered.wait(15), "the wire was never opened")
        self._resolve(task)
        held.release.set()
        party.join()
        self.assertEqual(self._attempts(page), [])
        self.assertEqual(_texts(held, EP_ONCALL, page), [])
        self.assertEqual(held.opened, [page])

    def test_F3b_an_intent_before_the_retirement_goes_out_once_and_no_more(
            self):
        card, task, page = self._quiet_page()
        held = HeldSend(page)
        party = _Held(lambda: page_delivery.beat(self._session(),
                                                 tenant_id=T1, wire=held))
        self.assertTrue(held.entered.wait(15), "the send was never reached")
        self._resolve(task)
        held.release.set()
        party.join()
        self.assertEqual(len(_texts(held, EP_ONCALL, page)), 1)
        [(slot, try_no, state, created)] = self._attempts(page)
        self.assertEqual((slot, try_no, state), ("primary", 1, "accepted"))
        self._age(page)
        later = Wire()
        for _ in range(2):
            self._sweep(self.conn)
            self._deliver(later)
        self.assertEqual([s for s in later.sent if page in s[1]], [])
        self.assertEqual(self._staged(page, "page.stale_escalated"), 0)
        self.assertIsNone(self._delivery(page))
        self.assertLessEqual(created, self._page_row(page)[2])

    def _held_on_the_row(self, table, timing, when):
        """Hold the FIRST party on the row it wrote: a test trigger, after
        its own write to `table` (`timing`, filtered by `when`), waits on an
        advisory lock the test holds, so that party's row lock stands until
        the test lets it go. The product takes one-key advisory locks only;
        this two-key one is the test's. Returns the release; the trigger is
        dropped at cleanup (each class has its own database)."""
        gate = self._session()
        gate.execute("SELECT pg_advisory_lock(1066, 7)")
        with self.conn.cursor() as cur:
            cur.execute(
                "CREATE OR REPLACE FUNCTION public.t1066_hold() RETURNS "
                "trigger LANGUAGE plpgsql AS $$ BEGIN "
                "PERFORM pg_advisory_xact_lock(1066, 7); RETURN NULL; END $$")
            cur.execute(f"CREATE TRIGGER t1066_hold {timing} ON {table} "
                        f"FOR EACH ROW WHEN ({when}) "
                        "EXECUTE FUNCTION public.t1066_hold()")
        self.addCleanup(self.conn.execute,
                        f"DROP TRIGGER IF EXISTS t1066_hold ON {table}")
        released = []

        def release():
            if not released:
                released.append(True)
                gate.execute("SELECT pg_advisory_unlock(1066, 7)")
        self.addCleanup(release)
        return release

    def test_F4a_a_retirement_queued_before_the_stale_arm_seals_nothing(self):
        card, task, page = self._quiet_page()
        self._age(page)
        release = self._held_on_the_row(
            "spine.pages", "AFTER UPDATE",
            "OLD.retired_by IS DISTINCT FROM NEW.retired_by")
        resolve = _Held(lambda: self._resolve(task))
        first = self._seen("%SET retired_by%", resolve)
        sweep = _Held(lambda: self._sweep(self._session()))
        second = self._seen("%SET stale_sealed_at%", sweep)
        release()
        resolve.join()
        sweep.join()
        wire = Wire()
        self._deliver(wire)
        self.assertEqual(self._staged(page, "page.stale_escalated"), 0)
        self.assertEqual([s for s in wire.sent if page in s[1]], [])
        self.assertIsNone(self._delivery(page))
        self.assertEqual(self._page_row(page)[3], RESOLVER)
        self.assertIsNone(self._page_row(page)[5])
        self.assertIn("SET retired_by", first or "", "the resolve was not held")
        self.assertIn("SET stale_sealed_at", second or "",
                      "the stale arm never waited on the held row")

    def test_F4b_a_stale_arm_queued_before_the_retirement_wakes_no_backup(
            self):
        card, task, page = self._quiet_page()
        self._age(page)
        release = self._held_on_the_row(
            "spine.pages", "AFTER UPDATE",
            "OLD.stale_sealed_at IS DISTINCT FROM NEW.stale_sealed_at")
        sweep = _Held(lambda: self._sweep(self._session()))
        first = self._seen("%SET stale_sealed_at%", sweep)
        resolve = _Held(lambda: self._resolve(task))
        second = self._seen("%SET retired_by%", resolve)
        release()
        sweep.join()
        resolve.join()
        self.assertEqual(self._staged(page, "page.stale_escalated"), 1)
        wire = Wire()
        self._deliver(wire)
        self.assertIsNone(self._delivery(page))
        self.assertEqual([s for s in wire.sent if page in s[1]], [])
        row = self._page_row(page)
        self.assertEqual(row[3], RESOLVER)
        self.assertLessEqual(row[5], row[2])
        self.assertIn("SET stale_sealed_at", first or "",
                      "the stale arm was not held")
        self.assertIn("SET retired_by", second or "",
                      "the resolve never waited on the held row")

    def test_F5a_no_page_is_born_for_a_follow_up_closed_under_it(self):
        notice, task = self._quiet_task()
        release = self._held_on_the_row(
            "spine.restore_reach_tasks", "AFTER UPDATE",
            "OLD.resolved_at IS DISTINCT FROM NEW.resolved_at")
        resolve = _Held(lambda: self._resolve(task))
        first = self._seen("UPDATE spine.restore_reach_tasks SET resolved_at%", resolve)
        sweep = _Held(lambda: self._sweep(self._session()))
        second = self._seen("%FROM spine.restore_reach_tasks%FOR SHARE", sweep)
        release()
        resolve.join()
        sweep.join()
        self.assertEqual(self._task_and_page(notice), (task, None))
        wire = Wire()
        self._deliver(wire)
        self.assertEqual(wire.sent, [])
        self.assertIn("SET resolved_at", first or "", "the resolve was not held")
        self.assertIn("FOR SHARE", second or "",
                      "the high-need arm never waited on the held row")

    def test_F5b_a_page_born_first_is_retired_by_the_resolve_behind_it(self):
        notice, task = self._quiet_task()
        release = self._held_on_the_row(
            "spine.pages", "AFTER INSERT", f"NEW.subject_kind = '{KIND}'")
        sweep = _Held(lambda: self._sweep(self._session()))
        first = self._seen("%INSERT INTO spine.pages%", sweep)
        resolve = _Held(lambda: self._resolve(task))
        second = self._seen("UPDATE spine.restore_reach_tasks SET resolved_at%", resolve)
        release()
        sweep.join()
        resolve.join()
        _, page = self._task_and_page(notice)
        self.assertIsNotNone(page)
        self.assertNotIn(page, [p["page_id"] for p in self._lane()["pages"]])
        self.assertEqual(self._page_row(page)[3:5], (RESOLVER, ACT))
        wire = Wire()
        self._deliver(wire)
        self.assertEqual([s for s in wire.sent if page in s[1]], [])
        self.assertIn("INSERT INTO spine.pages", first or "",
                      "the high-need arm was not held")
        self.assertIn("SET resolved_at", second or "",
                      "the resolve never waited on the held row")

    def test_F15_one_read_lists_a_page_waiting_or_retired_never_both(self):
        """One read of the lane lists a page once: a page retired while the
        read is between its waiting list and its retired list is listed as
        waiting, as the read's first list saw it, and the next read lists it
        as retired. Beside it in the same read: an older page still waiting
        (listed first) and a page retired before the read began (listed
        retired). The read is held between its lists by a lock the test
        takes on the delivery attempts table (which the resolve does not
        touch); the resolve commits in between."""
        from fastapi.testclient import TestClient
        _, _, older = self._quiet_page()
        _, before_task, before = self._quiet_page()
        _, task, page = self._quiet_page()
        self._deliver(Wire())       # an attempt each: retired, each is listed
        self._resolve(before_task)
        reader = TestClient(self.client.app)
        r = reader.post("/api/console/session/login",
                        json={"handle": loop.SEAT, "password": loop.PW})
        self.assertEqual(r.status_code, 200, r.text)
        locker = self._session(autocommit=False)
        locker.execute("LOCK TABLE spine.page_delivery_attempts IN ACCESS "
                       "EXCLUSIVE MODE")
        try:
            read = _Held(lambda: reader.get("/api/console/dispatch"))
            seen = self._seen("%FROM spine.page_delivery_attempts%", read)
            resolve = _Held(lambda: self._resolve(task))
            resolve.join()
        finally:
            locker.rollback()
        body = read.join().json()

        def listed(lane, p):
            return ([w["page_id"] for w in lane["pages"]].count(p),
                    [x["page_id"] for x in lane["retired"]].count(p))
        self.assertEqual(
            {p: listed(body, p) for p in (older, before, page)},
            {older: (1, 0), before: (0, 1), page: (1, 0)},
            "one read listed a page as of two moments, or lost one")
        waiting = [w["page_id"] for w in body["pages"]]
        self.assertLess(waiting.index(older), waiting.index(page))
        self.assertIn("page_delivery_attempts", seen or "",
                      "the read was never held between its lists")
        after = self._lane()
        self.assertEqual(
            {p: listed(after, p) for p in (older, before, page)},
            {older: (1, 0), before: (0, 1), page: (0, 1)})

    def test_F9_the_worker_dies_between_intent_and_send(self):
        card, task, page = self._quiet_page()
        crash = CrashOn(page)
        with self.assertRaises(pd.Crash):
            page_delivery.beat(self._session(), tenant_id=T1, wire=crash)
        self.assertEqual([r[:3] for r in self._attempts(page)],
                         [("primary", 1, "submitting")])
        self._resolve(task)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.page_delivery_attempts SET lease_until "
                        "= now() - interval '1 minute' WHERE tenant_id = %s "
                        "AND page_id = %s", (T1, page))
        wire = Opens()
        self._deliver(wire)
        self._deliver(wire)
        self.assertEqual(_opened(wire, page), [], "a try 2 was opened")
        self.assertEqual([r[:3] for r in self._attempts(page)],
                         [("primary", 1, "unknown")])
        self.assertEqual(self._staged(page, "page.delivery_attempted"), 1)
        self.assertEqual([s for s in wire.sent if page in s[1]], [])
        self.assertEqual(len([s for s in crash.sent if page in s[1]]), 1)


class HeldOpen(pd.FakeWire):
    """A wire that can open first (`provider.opened` asks the class): opening a
    send for `page` waits for the test's release."""

    def __init__(self, page):
        super().__init__(refuse={loop.EP[WREN]})
        self.page, self.opened = page, []
        self.entered, self.release = threading.Event(), threading.Event()

    def open_send(self, *, endpoint, body, client_ref):
        if self.page in body:
            self.opened.append(self.page)
            self.entered.set()
            if not self.release.wait(20):
                raise AssertionError("the open send was never released")
        wire = self

        class _Open:
            def send(self):
                return pd.FakeWire.send(wire, endpoint=endpoint, body=body,
                                        client_ref=client_ref)

            def close(self):
                pass
        return _Open()


class HeldSend(pd.FakeWire):
    """A wire whose send for `page` (its intent committed) waits for the
    test's release."""

    def __init__(self, page):
        super().__init__(refuse={loop.EP[WREN]})
        self.page = page
        self.entered, self.release = threading.Event(), threading.Event()

    def send(self, *, endpoint, body, client_ref):
        if self.page in body:
            self.entered.set()
            if not self.release.wait(20):
                raise AssertionError("the send was never released")
        return super().send(endpoint=endpoint, body=body,
                            client_ref=client_ref)


class CrashOn(pd.FakeWire):
    """The worker dies (`test_page_delivery.Crash`, a BaseException) inside
    the send for `page` only."""

    def __init__(self, page):
        super().__init__(refuse={loop.EP[WREN]})
        self.page = page

    def send(self, *, endpoint, body, client_ref):
        self.crash = self.page in body
        return super().send(endpoint=endpoint, body=body,
                            client_ref=client_ref)


class TheTables(_Campus):
    """Witness tables over the product's own declarations, and the schema at
    rest (owner statements, each rolled back)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._campus()

    def _owner(self):
        conn = psycopg.connect(db_util.DSN)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return conn

    def _refused(self, conn, sql, args=()):
        """The statement's refusal text, in a savepoint always rolled back;
        None if admitted."""
        try:
            with conn.transaction(force_rollback=True):
                conn.execute(sql, args)
        except psycopg.Error as exc:
            return exc.diag.message_primary
        return None

    def _retired_page(self):
        """A delivered, escalated and then retired high-need page."""
        self._roster(WITH_BACKUP)
        card, task, page = self._quiet_page()
        wire = Wire()
        self._deliver(wire)
        self._age(page)
        paging.sweep_pages(self.conn, tenant_id=T1, window_at=BUSINESS)
        self._deliver(None)
        self.assertEqual(self._delivery(page), ("backup",))
        self._resolve(task)
        return card, task, page

    def test_the_KIND_TO_ACT_map_is_keyed_over_exactly_the_live_kinds(self):
        _, kinds = catalog.closed_vocabulary(self.conn, "spine.pages",
                                             "subject_kind")
        self.assertEqual(set(page_retirement.ACTS), set(kinds))

    def test_every_KIND_has_one_act_and_only_its_own_grounds_retire_it(self):
        _, kinds = catalog.closed_vocabulary(self.conn, "spine.pages",
                                             "subject_kind")
        conn = self._owner()
        conn.execute("ALTER TABLE spine.pages DISABLE TRIGGER USER")
        pages = {}
        for kind in sorted(kinds):
            pages[kind] = conn.execute(
                "INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, "
                "contact_ref, channel, ack_deadline) VALUES (%s, %s, "
                "gen_random_uuid(), %s, 'seam', now()) RETURNING page_id",
                (T1, kind, ONCALL)).fetchone()[0]
        # The pairing CHECK: each kind admits its own act and no other.
        for kind in sorted(kinds):
            for act in sorted(set(page_retirement.ACTS.values())):
                said = self._refused(
                    conn, "UPDATE spine.pages SET retired_at = now(), "
                    "retired_by = %s, retired_act = %s WHERE page_id = %s",
                    (RESOLVER, act, pages[kind]))
                with self.subTest(kind=kind, act=act):
                    if act == page_retirement.ACTS[kind]:
                        self.assertIsNone(said)
                    else:
                        self.assertIn("pages_retired_act_is_its_kinds",
                                      said or "")
        # The guard's grounds, every kind: only the high-need kind is wired,
        # and its open follow-up grounds nothing.
        conn.execute(f"ALTER TABLE spine.pages ENABLE ALWAYS TRIGGER {GUARD}")
        for kind in sorted(kinds):
            said = self._refused(
                conn, "UPDATE spine.pages SET retired_by = %s, "
                "retired_act = %s WHERE page_id = %s",
                (RESOLVER, page_retirement.ACTS[kind], pages[kind]))
            with self.subTest(kind=kind):
                self.assertEqual(said, GROUNDS if kind == KIND else UNWIRED)
        conn.rollback()

    def test_F11_a_retirement_undone_forged_or_wrongly_grounded_is_refused(
            self):
        _, task, page = self._retired_page()
        _, open_task, open_page = self._quiet_page()
        _, other_task, other = self._quiet_page()
        self._resolve(other_task, seat=ONCALL)   # its own page is retired
        _, acked_task, acked = self._quiet_page()
        self.assertEqual(self._ack(acked, ONCALL).status_code, 200)
        self._resolve(acked_task)
        self.assertEqual(self._page_row(acked)[2:5], (None, None, None))
        conn = self._owner()
        attempt = ("INSERT INTO spine.page_delivery_attempts (tenant_id, "
                   "attempt_id, page_id, slot, try_no, roster_revision, "
                   "client_ref, wire, state, lease_token, lease_until) "
                   "SELECT %s, a, %s, %s, %s, 1, a, 'fake', %s, NULL, NULL "
                   "FROM gen_random_uuid() a")
        cases = [
            (STAYS, "UPDATE spine.pages SET retired_at = NULL, retired_by = "
             "NULL, retired_act = NULL WHERE page_id = %s", (page,)),
            (STAYS, "UPDATE spine.pages SET retired_by = %s WHERE "
             "page_id = %s", (ONCALL, page)),
            (STAYS, "UPDATE spine.pages SET acked_at = now(), acked_by = %s "
             "WHERE page_id = %s", (ONCALL, page)),
            (STAYS, "UPDATE spine.pages SET stale_sealed_at = now() WHERE "
             "page_id = %s", (page,)),
            (BORN_OPEN, "INSERT INTO spine.pages (tenant_id, subject_kind, "
             "subject_id, contact_ref, channel, ack_deadline, retired_by, "
             "retired_act) VALUES (%s, %s, gen_random_uuid(), %s, 'seam', "
             "now(), %s, %s)", (T1, KIND, ONCALL, RESOLVER, ACT)),
            (GROUNDS, "UPDATE spine.pages SET retired_by = %s, retired_act "
             "= %s WHERE page_id = %s", (RESOLVER, ACT, open_page)),
            (STAYS, "UPDATE spine.pages SET retired_by = %s WHERE "
             "page_id = %s", (RESOLVER, other)),
            (ACKED, "UPDATE spine.pages SET retired_by = %s, retired_act "
             "= %s WHERE page_id = %s", (RESOLVER, ACT, acked)),
            (NAMED, "UPDATE spine.pages SET retired_by = ' ', retired_act "
             "= %s WHERE page_id = %s", (ACT, open_page)),
            # another kind's retirement by changing the page's kind: its
            # identity is refused first (the kinds' own grounds are the
            # table above)
            (BORN_WITH, "UPDATE spine.pages SET retired_by = %s, retired_act "
             "= 'escalation.stale_resolved', subject_kind = "
             "'escalation_task' WHERE page_id = %s", (RESOLVER, open_page)),
        ]
        for said, sql, args in cases:
            with self.subTest(sql=sql):
                self.assertEqual(self._refused(conn, sql, args), said)
        # A follow-up closed by ONCALL grounds ONCALL's retirement of its page
        # and nobody else's.
        _, t4, p4 = self._quiet_page()
        conn.execute("UPDATE spine.restore_reach_tasks SET resolved_at = "
                     "now(), resolved_by = %s, resolved_reason = 'r' WHERE "
                     "task_id = %s", (ONCALL, t4))
        self.assertEqual(self._refused(
            conn, "UPDATE spine.pages SET retired_by = %s, retired_act = %s "
            "WHERE page_id = %s", (RESOLVER, ACT, p4)), GROUNDS)
        self.assertIsNone(self._refused(
            conn, "UPDATE spine.pages SET retired_by = %s, retired_act = %s "
            "WHERE page_id = %s", (ONCALL, ACT, p4)))
        # The belt, over every slot, try, state and phase the schema declares.
        _, slots = catalog.closed_vocabulary(
            self.conn, "spine.page_delivery_attempts", "slot")
        _, states = catalog.closed_vocabulary(
            self.conn, "spine.page_delivery_attempts", "state")
        _, phases = catalog.closed_vocabulary(
            self.conn, "spine.page_deliveries", "phase")
        for slot in sorted(slots):
            for try_no in range(1, page_delivery.TRIES + 1):
                for state in sorted(states):
                    with self.subTest(slot=slot, try_no=try_no, state=state):
                        self.assertEqual(self._refused(
                            conn, attempt, (T1, page, slot, try_no, state)),
                            BELT)
        # `page` was escalated to `backup` before it was retired; `other` was
        # never escalated. No phase is written for either, in any phase.
        [current] = self._delivery(page)
        for phase in sorted(phases):
            with self.subTest(phase=phase):
                self.assertEqual(self._refused(
                    conn, "INSERT INTO spine.page_deliveries (tenant_id, "
                    "page_id, sealed_cascade, phase, escalated_at) VALUES "
                    "(%s, %s, 'backup', %s, now())", (T1, other, phase)),
                    BELT)
                moved = self._refused(
                    conn, "UPDATE spine.page_deliveries SET phase = %s "
                    "WHERE page_id = %s", (phase, page))
                self.assertEqual(moved, None if phase == current else BELT)
        # ...and what stays movable: a deadline, and a settled attempt.
        self.assertIsNone(self._refused(
            conn, "UPDATE spine.page_deliveries SET backup_deadline = "
            "backup_deadline - interval '1 minute', escalated_at = "
            "escalated_at - interval '1 minute' WHERE page_id = %s",
            (page,)))
        self.assertIsNone(self._refused(
            conn, "UPDATE spine.pages SET ack_deadline = now() WHERE "
            "page_id = %s", (page,)))
        conn.rollback()

    def test_every_ADDRESSED_seat_is_refused_with_the_retired_sentence(self):
        """The three ways a seat is addressed (`paging.page_addressed_to`):
        the page's row, an attempt's seat, the escalation's bound backup.
        Each addressed seat gets the retired 409; any other seat 547's 403;
        no session 401. Nothing is sealed."""
        self._roster(NO_BACKUP)
        _, task, page = self._quiet_page()           # contact_ref: ONCALL
        self._roster({"primary_ref": THIRD, "primary_endpoint": EP_THIRD,
                      "backup_ref": BACKUP, "backup_endpoint": EP_BACKUP})
        self._deliver(Wire())  # THIRD
        self._age(page)
        paging.sweep_pages(self.conn, tenant_id=T1, window_at=BUSINESS)
        self._deliver(None)    # BACKUP
        self.assertEqual(self._delivery(page), ("backup",))
        self.assertEqual([r[:2] for r in self._attempts(page)],
                         [("primary", 1)])
        self._resolve(task)
        opens = Opens()
        self._deliver(opens)
        self.assertEqual(_opened(opens, page), [], "a backup try was opened")
        table = {ONCALL: "the page's row", THIRD: "an attempt's seat",
                 BACKUP: "the escalation's bound backup"}
        for seat, arm in table.items():
            with self.subTest(arm=arm):
                self.assertTrue(paging.page_addressed_to(
                    self.conn, tenant_id=T1, page_id=page, seat=seat))
                r = self._ack(page, seat)
                self.assertEqual((r.status_code, r.json()["detail"]),
                                 (409, RETIRED_SENTENCE))
        r = self._ack(page, loop.SEAT)
        self.assertEqual((r.status_code, r.json()["detail"]),
                         (403, PAGE_NOT_ADDRESSED_TO_THIS_SEAT))
        self.client.cookies.clear()
        r = self.client.post(f"/api/console/pages/{page}/acknowledge",
                             json={})
        self.assertEqual(r.status_code, 401, r.text)
        self.assertEqual(self._staged(page, "page.acknowledged"), 0)
        self.assertEqual(self._page_row(page)[:2], (None, None))

    def test_the_resolve_retires_only_its_own_campus_kind_and_subject(self):
        """Each filter of the retirement, with a page it must leave alone: a
        second open high-need page on this campus; a page of another kind on
        the same subject id; a page of another campus on the same subject id.
        And the lane lists no other campus's retired page."""
        self._roster(WITH_BACKUP)
        _, task, page = self._quiet_page()
        _, _, sibling = self._quiet_page()
        other = pd.B
        with self.conn.cursor() as cur:
            pd._tenant(cur, other, "pg-1066-b", True)
            twins = []
            for tenant, kind in ((T1, "escalation_task"), (other, KIND)):
                cur.execute(
                    "INSERT INTO spine.pages (tenant_id, subject_kind, "
                    "subject_id, contact_ref, channel, ack_deadline) VALUES "
                    "(%s, %s, %s, %s, 'seam', now() + interval '1 hour') "
                    "RETURNING page_id::text", (tenant, kind, task, ONCALL))
                twins.append(cur.fetchone()[0])
        self._resolve(task)
        self.assertEqual(self._page_row(page)[3:5], (RESOLVER, ACT))
        for untouched in [sibling] + twins:
            self.assertEqual(self._one(
                "SELECT retired_at, retired_by, retired_act FROM spine.pages "
                "WHERE page_id = %s", (untouched,)), (None, None, None))
        conn = self._owner()
        conn.execute("ALTER TABLE spine.pages DISABLE TRIGGER USER")
        conn.execute("ALTER TABLE spine.page_deliveries DISABLE TRIGGER USER")
        conn.execute("UPDATE spine.pages SET retired_at = now(), retired_by = "
                     "%s, retired_act = %s WHERE page_id = %s",
                     (RESOLVER, ACT, twins[1]))
        conn.execute("INSERT INTO spine.page_deliveries (tenant_id, page_id, "
                     "sealed_cascade, phase, escalated_at, manual_required_at) "
                     "VALUES (%s, %s, 'none_configured', 'manual_required', "
                     "now(), now())", (other, twins[1]))
        lane = dispatch_read.open_dispatch(conn, tenant_id=T1)
        conn.rollback()
        self.assertNotIn(twins[1], [r.page_id for r in lane.retired])

    def test_the_STORE_refuses_a_retired_page_whatever_seat_asks(self):
        _, task, page = self._retired_page()
        for seat in (ONCALL, BACKUP, RESOLVER):
            with self.subTest(seat=seat):
                with self.assertRaises(paging.PageRetired) as said:
                    paging.acknowledge_page(self.conn, tenant_id=T1,
                                            page_id=page, actor_ref=seat)
                self.assertEqual(str(said.exception), RETIRED_SENTENCE)
        self.assertEqual(self._staged(page, "page.acknowledged"), 0)


#: Each column of `spine.pages`, and what moving it ALONE tells the role the
#: product runs as on a RETIRED page (None: admitted). Read against the
#: catalog's own list of columns: a column added later fails the table until
#: someone decides its row.
ON_RETIRED = {
    "page_id": BORN_WITH, "tenant_id": BORN_WITH, "subject_kind": BORN_WITH,
    "subject_id": BORN_WITH, "card_id": BORN_WITH, "contact_ref": BORN_WITH,
    "channel": BORN_WITH, "sent_at": BORN_WITH,
    "ack_deadline": None,
    "acked_at": STAYS, "acked_by": STAYS, "stale_sealed_at": STAYS,
    "retired_at": STAYS, "retired_by": STAYS, "retired_act": STAYS,
}
#: A new value for a column, by its catalog type.
MOVED = {
    "uuid": "gen_random_uuid()",
    "text": "COALESCE({c}, '') || '-moved'",
    "timestamp with time zone": "COALESCE({c}, now()) - interval '1 minute'",
}


class TheAppsRole(_Campus):
    """The guard and the belt, as the role the product runs as (`spine_app`:
    no superuser, no RLS bypass, `spine.pages` under forced row security),
    through SQL: no product door writes a page's subject, its identity or
    its retirement other than the resolve, so only a direct statement can
    reach these. Each in one owner transaction, rolled back."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._campus()

    def setUp(self):
        self._roster(WITH_BACKUP)

    def _txn(self):
        conn = psycopg.connect(db_util.DSN)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return conn

    def _as_app(self, conn):
        conn.execute("SET LOCAL ROLE spine_app")
        self.assertEqual(conn.execute(
            "SELECT current_user::text, r.rolsuper, r.rolbypassrls, "
            "c.relrowsecurity, c.relforcerowsecurity FROM pg_roles r, "
            "pg_class c WHERE r.rolname = current_user "
            "AND c.oid = 'spine.pages'::regclass").fetchone(),
            ("spine_app", False, False, True, True))

    _refused = TheTables._refused

    def _closed_task(self):
        """A high-need follow-up closed by RESOLVER through the route, with
        no page (so nothing was retired)."""
        _, task = self._quiet_task()
        self._resolve(task)
        return task

    def test_G1_the_apps_role_re_points_no_page_at_closed_work(self):
        """Every page kind the schema declares: an open page re-pointed at
        a follow-up already closed (with its retirement in the same
        statement, or before it) is refused, and nothing retires."""
        closed = self._closed_task()
        _, kinds = catalog.closed_vocabulary(self.conn, "spine.pages",
                                             "subject_kind")
        conn = self._txn()
        conn.execute("ALTER TABLE spine.pages DISABLE TRIGGER USER")
        pages = {kind: conn.execute(
            "INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, "
            "contact_ref, channel, ack_deadline) VALUES (%s, %s, "
            "gen_random_uuid(), %s, 'seam', now() + interval '1 hour') "
            "RETURNING page_id", (T1, kind, ONCALL)).fetchone()[0]
            for kind in sorted(kinds)}
        conn.execute("ALTER TABLE spine.pages ENABLE TRIGGER USER")
        self._as_app(conn)
        for kind in sorted(kinds):
            with self.subTest(kind=kind, how="with its retirement"):
                self.assertEqual(self._refused(
                    conn, "UPDATE spine.pages SET subject_kind = %s, "
                    "subject_id = %s, retired_by = %s, retired_act = %s "
                    "WHERE page_id = %s",
                    (KIND, closed, RESOLVER, ACT, pages[kind])), BORN_WITH)
            with self.subTest(kind=kind, how="before its retirement"):
                self.assertEqual(self._refused(
                    conn, "UPDATE spine.pages SET subject_kind = %s, "
                    "subject_id = %s WHERE page_id = %s",
                    (KIND, closed, pages[kind])), BORN_WITH)
        self.assertEqual(conn.execute(
            "SELECT count(*) FROM spine.pages WHERE page_id = ANY(%s) "
            "AND retired_at IS NOT NULL", (list(pages.values()),)).fetchone(),
            (0,))
        conn.rollback()

    def test_G2_only_a_closed_HIGH_NEED_follow_up_grounds_its_page(self):
        """Two closed follow-ups, one high-need and one not, each with a
        page of the high-need kind written as the app's role: the first
        retires in its closer's name, the second is refused."""
        lawful = self._closed_task()
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        notice = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card, entities=[loop.HALL],
            owner_ref=loop.DESK, now=loop.NOW)["notice_id"]
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref=loop.SEAT, reason="fixture outage")
        self._row(notice, loop.OKAFOR, "sms", "failed")
        restore_reach.open_restore_reach_tasks(self.conn, tenant_id=T1,
                                               notice_id=notice)
        [(ordinary, high_need)] = self.conn.execute(
            "SELECT task_id, high_need FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND notice_id = %s AND member_ref = %s",
            (T1, notice, loop.OKAFOR)).fetchall()
        self.assertFalse(high_need)
        self._resolve(str(ordinary))
        conn = self._txn()
        self._as_app(conn)
        for task, said in ((lawful, None), (str(ordinary), GROUNDS)):
            with self.subTest(high_need=said is None):
                page = conn.execute(
                    "INSERT INTO spine.pages (tenant_id, subject_kind, "
                    "subject_id, contact_ref, channel, ack_deadline) VALUES "
                    "(%s, %s, %s, %s, 'seam', now() + interval '1 hour') "
                    "RETURNING page_id", (T1, KIND, task, ONCALL)).fetchone()[0]
                self.assertEqual(self._refused(
                    conn, "UPDATE spine.pages SET retired_by = %s, "
                    "retired_act = %s WHERE page_id = %s",
                    (RESOLVER, ACT, page)), said)
        conn.rollback()

    def test_G3_a_retired_page_keeps_what_it_was_born_with(self):
        """Every column of `spine.pages`, moved alone by the app's role: on
        a retired page only its deadline moves; on an open page its
        identity does not move, and the rest is not refused as identity."""
        _, _, retired = TheTables._retired_page(self)
        _, _, open_ = self._quiet_page()
        columns = dict(self.conn.execute(
            "SELECT column_name::text, data_type::text FROM "
            "information_schema.columns WHERE table_schema = 'spine' "
            "AND table_name = 'pages'").fetchall())
        self.assertEqual(set(columns), set(ON_RETIRED))
        conn = self._txn()
        self._as_app(conn)
        for column, kind in sorted(columns.items()):
            sql = (f"UPDATE spine.pages SET {column} = "
                   + MOVED[kind].format(c=column) + " WHERE page_id = %s")
            with self.subTest(column=column, page="retired"):
                self.assertEqual(self._refused(conn, sql, (retired,)),
                                 ON_RETIRED[column])
            with self.subTest(column=column, page="open"):
                said = self._refused(conn, sql, (open_,))
                if ON_RETIRED[column] == BORN_WITH:
                    self.assertEqual(said, BORN_WITH)
                else:
                    self.assertNotEqual(said, BORN_WITH)
        # the retiring statement moves the retirement and nothing else
        _, task = self._quiet_task()
        conn.rollback()
        conn = self._txn()
        page = conn.execute(
            "INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, "
            "contact_ref, channel, ack_deadline) VALUES (%s, %s, %s, %s, "
            "'seam', now() - interval '1 minute') RETURNING page_id",
            (T1, KIND, task, ONCALL)).fetchone()[0]
        conn.execute("UPDATE spine.restore_reach_tasks SET resolved_at = "
                     "now(), resolved_by = %s, resolved_reason = 'r' WHERE "
                     "task_id = %s", (RESOLVER, task))
        self._as_app(conn)
        retire = ("UPDATE spine.pages SET retired_by = %s, retired_act = %s"
                  "{also} WHERE page_id = %s")
        for also in (", stale_sealed_at = now()",
                     ", ack_deadline = now() + interval '1 hour'"):
            with self.subTest(also=also):
                self.assertEqual(self._refused(
                    conn, retire.format(also=also), (RESOLVER, ACT, page)),
                    AS_IT_STANDS)
        self.assertIsNone(self._refused(
            conn, retire.format(also=""), (RESOLVER, ACT, page)))
        conn.rollback()

    def test_G4_the_session_search_path_changes_nothing_the_guards_read(self):
        """Shadow `=` operators and a shadow clock, in schemas the test makes
        (the app's role holds no CREATE on any schema here; the pin keeps
        the guards from depending on that), first on the app's search path.
        The guard still asks its grounds and stamps the catalog's clock;
        the belt still finds the retired page."""
        _, _, retired = TheTables._retired_page(self)
        _, _, open_ = self._quiet_page()
        _, task = self._quiet_task()
        conn = self._txn()
        for schema, answer in (("t1066_yes", "true"), ("t1066_no", "false")):
            conn.execute(f"CREATE SCHEMA {schema}")
            for t in ("uuid", "text"):
                conn.execute(
                    f"CREATE FUNCTION {schema}.eq_{t}({t}, {t}) RETURNS "
                    f"boolean LANGUAGE sql IMMUTABLE AS 'SELECT {answer}'")
                conn.execute(
                    f"CREATE OPERATOR {schema}.= (LEFTARG = {t}, RIGHTARG = "
                    f"{t}, FUNCTION = {schema}.eq_{t})")
            conn.execute(
                f"CREATE FUNCTION {schema}.clock_timestamp() RETURNS "
                "timestamptz LANGUAGE sql AS "
                "$$ SELECT '2000-01-01 00:00:00+00'::timestamptz $$")
            conn.execute(f"GRANT USAGE ON SCHEMA {schema} TO spine_app")
        page = conn.execute(
            "INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, "
            "contact_ref, channel, ack_deadline) VALUES (%s, %s, %s, %s, "
            "'seam', now() + interval '1 hour') RETURNING page_id",
            (T1, KIND, task, ONCALL)).fetchone()[0]
        conn.execute("UPDATE spine.restore_reach_tasks SET resolved_at = "
                     "now(), resolved_by = %s, resolved_reason = 'r' WHERE "
                     "task_id = %s", (RESOLVER, task))
        self._as_app(conn)
        retire = ("UPDATE spine.pages SET retired_by = %s, retired_act = %s "
                  "WHERE page_id OPERATOR(pg_catalog.=) %s")
        conn.execute("SET LOCAL search_path = t1066_yes, pg_catalog")
        # (a) every `=` true: an open follow-up's page still has no grounds
        self.assertEqual(self._refused(conn, retire, (RESOLVER, ACT, open_)),
                         GROUNDS)
        # (b) a lawful retirement is stamped on the catalog's clock
        conn.execute(retire, (RESOLVER, ACT, page))
        stamped = conn.execute(
            "SELECT retired_at > pg_catalog.now() - interval '1 day' FROM "
            "spine.pages WHERE page_id OPERATOR(pg_catalog.=) %s",
            (page,)).fetchone()
        self.assertEqual(stamped, (True,), "the guard read a shadow clock")
        # (c) every `=` false: the belt still finds the retired page
        conn.execute("SET LOCAL search_path = t1066_no, pg_catalog")
        self.assertEqual(self._refused(
            conn, "INSERT INTO spine.page_delivery_attempts (tenant_id, "
            "attempt_id, page_id, slot, try_no, roster_revision, client_ref, "
            "wire, state, lease_token, lease_until) SELECT %s, a, %s, "
            "'backup', 2, 1, a, 'fake', 'submitting', NULL, NULL FROM "
            "gen_random_uuid() a", (T1, retired)), BELT)
        conn.rollback()


if __name__ == "__main__":
    unittest.main()
