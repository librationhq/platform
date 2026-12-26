"""The last-inch list in pages on real PostgreSQL: `GET /api/console/escalations?after=`.

Until now one look read every open task. Its access record holds 4,096 values at most, so
from 2,044 tasks on (a notice each) the list of the people nobody reached answered 500:
it was gone exactly when it was longest.

As `spine_app` with row security. Fictional data only (`example.edu`, `555-01xx`).
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import unittest
import uuid
from unittest import mock
from urllib.parse import quote

from fastapi.testclient import TestClient
import psycopg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api import session as session_mod  # noqa: E402
from packages.spine.console.escalation_read import Escalation  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

URL = "/api/console/escalations"
SEATS = {"dean-pages": "approver", "desk-pages": "approver", "gone-pages": "approver",
         "shield-pages": "shield_officer"}


def _tasks_read(plan: dict):
    """Tasks that each scan of a plan looked at."""
    if plan.get("Relation Name") == "restore_reach_tasks":
        yield (plan["Actual Rows"] + plan.get("Rows Removed by Filter", 0)
               + plan.get("Rows Removed by Index Recheck", 0)) * plan["Actual Loops"]
    for child in plan.get("Plans", ()):
        yield from _tasks_read(child)


class LastInchPagesPg(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        cls.admin.execute("ALTER ROLE spine_app LOGIN PASSWORD 'last-inch-pages'")
        cls.addClassCleanup(cls.admin.execute, "ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        cls.seat_ids = {}

    def setUp(self):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL":
                f"postgresql://spine_app:last-inch-pages@127.0.0.1:{db_util.PORT}/postgres",
            "SPINE_TENANT_ID": db_util.TENANT,
            "SPINE_SESSION_SECRET": "fictional-session-secret-pages"})
        env.start()
        self.addCleanup(env.stop)
        self.addCleanup(app_mod.app.dependency_overrides.clear)
        self.client = TestClient(app_mod.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)

    # ── a campus and its seats ───────────────────────────────────────────
    def _q(self, sql, params=()):
        cur = self.admin.execute(sql, params)
        return cur.fetchall() if cur.description else []

    def _campus(self, open_tasks: int, *, resolved: int = 0) -> str:
        """A new campus; `open_tasks` open and `resolved` closed tasks, a notice to each
        open one, some at one moment, every third in high need."""
        tenant = str(uuid.uuid4())
        self._q("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
        self._q("INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, 'Pages College (synthetic)', true)", (tenant, f"pages-{tenant[:8]}"))
        for handle, role in SEATS.items():
            [[seat]] = self._q(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash, active) "
                "VALUES (%s, %s, %s, crypt('fictional', gen_salt('bf', 4)), %s) RETURNING operator_id",
                (tenant, handle, f"{handle} (fictional)", handle != "gone-pages"))
            self.seat_ids[tenant, handle] = str(seat)
            self._q("INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                    "VALUES (%s, %s, %s, NULL, 'test:last-inch-pages')", (tenant, handle, role))
        [[card]] = self._q("INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id", (tenant,))
        self._q("INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
                "SELECT %s, %s, n FROM generate_series(0, %s) n", (tenant, card, open_tasks))
        self._q("INSERT INTO spine.notices (tenant_id, card_id, audience_idx, owner_ref, urgency) "
                "SELECT %s, %s, n, 'ops-lead', 'urgent' FROM generate_series(0, %s) n",
                (tenant, card, open_tasks))
        # History first, as it was written: notice 0 belongs to it.
        self._q("INSERT INTO spine.restore_reach_tasks (tenant_id, member_ref, notice_id, reason, "
                "high_need, opened_at, resolved_at, resolved_by, resolved_reason) "
                "SELECT %s, 'closed-' || i, notice_id, 'unreached_timeout', i %% 3 = 0, "
                "now() - interval '9 days', now() - interval '8 days', 'dean-pages', 'Reached by phone' "
                "FROM spine.notices, generate_series(1, %s) i WHERE tenant_id = %s AND audience_idx = 0",
                (tenant, resolved, tenant))
        self._q("INSERT INTO spine.restore_reach_tasks (tenant_id, member_ref, notice_id, reason, "
                "high_need, opened_at) SELECT %s, 'person-' || audience_idx, notice_id, "
                "'unreached_timeout', audience_idx %% 3 = 0, timestamptz '2026-12-01 08:00+00' "
                "+ (audience_idx %% 293) * interval '1 microsecond' "
                "FROM spine.notices WHERE tenant_id = %s AND audience_idx > 0", (tenant, tenant))
        # Held by a seat, by one that has left, by a shield seat, by nobody; the first has no holding.
        self._q("INSERT INTO spine.last_inch_holders (tenant_id, task_id, holder_ref, basis, "
                "ack_window_minutes, window_source, ack_deadline) "
                "SELECT %s, task_id, holder, CASE WHEN holder IS NULL THEN 'none' ELSE 'notice_owner' END, "
                "30, 'ungoverned', now() FROM (SELECT t.task_id, (ARRAY['dean-pages', 'desk-pages', "
                "'gone-pages', 'shield-pages', NULL])[n.audience_idx %% 5 + 1] AS holder "
                "FROM spine.restore_reach_tasks t JOIN spine.notices n USING (tenant_id, notice_id) "
                "WHERE tenant_id = %s AND n.audience_idx > 1) held", (tenant, tenant))
        self._q("ANALYZE spine.restore_reach_tasks, spine.notices, spine.last_inch_holders, "
                "spine.operators, spine.operator_roles")
        self._sit(tenant)
        return tenant

    def _sit(self, tenant: str, handle: str = "dean-pages"):
        app_mod.app.dependency_overrides[session_mod.require_operator] = (
            lambda: session_mod.WitnessedOperator(
                operator_id=self.seat_ids[tenant, handle], handle=handle,
                display_name=f"{handle} (fictional)", tenant_id=tenant, campus="Pages College"))

    # ── looks ────────────────────────────────────────────────────────────
    def _page(self, after: str = "") -> dict:
        r = self.client.get(f"{URL}?after={quote(after, safe='')}")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _walk(self, between=lambda n, page: None) -> list[dict]:
        pages, after = [], ""
        while after is not None:
            pages.append(self._page(after))
            after = pages[-1]["page"]["next_after"]
            self.assertLess(len(pages), 100, "the walk does not end")
            between(len(pages), pages[-1])
        return pages

    def _open(self, tenant: str) -> list[str]:
        return [str(i) for [i] in self._q(
            "SELECT task_id FROM spine.restore_reach_tasks WHERE tenant_id = %s "
            "AND resolved_at IS NULL ORDER BY high_need DESC, opened_at, task_id", (tenant,))]

    def _records(self, tenant: str) -> list[dict]:
        return [p for [p] in self._q(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'access.member_view' ORDER BY created_at, staging_seq", (tenant,))]

    # ── the witnesses ────────────────────────────────────────────────────
    def test_more_open_tasks_than_one_access_record_holds_are_read_page_by_page(self):
        tenant = self._campus(2_044)
        self.assertEqual(self.client.get(URL).status_code, 500, "one look at all of them still does not fit")
        self.assertEqual(self._records(tenant), [])
        first = self._page()
        self.assertEqual((len(first["escalations"]), first["page"]["total"], first["page"]["before"]),
                         (100, 2_044, 0))

        pages = self._walk()
        self.assertEqual([e["task_id"] for p in pages for e in p["escalations"]], self._open(tenant))
        self.assertEqual([p["page"]["before"] for p in pages], [100 * n for n in range(21)])
        self.assertEqual({p["page"]["total"] for p in pages}, {2_044})
        self.assertEqual([r["subjects"] for r in self._records(tenant)[1:]], [
            {"notice": sorted(e["notice_id"] for e in p["escalations"]),
             "task": sorted(e["task_id"] for e in p["escalations"])} for p in pages],
            "each look is recorded once, with exactly what it showed")

    def test_a_page_shows_each_task_as_the_whole_list_does_and_the_whole_list_is_unchanged(self):
        tenant = self._campus(200)
        whole = self.client.get(URL)
        self.assertEqual(whole.status_code, 200, whole.text)
        body = whole.json()
        self.assertEqual(list(body), ["escalations"], "a client that names no page is not told of one")
        self.assertEqual({tuple(e) for e in body["escalations"]}, {tuple(Escalation.model_fields)})
        self.assertEqual({e["held_by"] for e in body["escalations"]}, {"dean-pages", "desk-pages", None})
        pages = self._walk()
        self.assertEqual([len(p["escalations"]) for p in pages], [100, 100], "no empty page at the end")
        by_id = {e["task_id"]: e for e in body["escalations"]}
        self.assertEqual({e["task_id"]: e for p in pages for e in p["escalations"]}, by_id)
        self.assertEqual(set(by_id), set(self._open(tenant)))

    def test_tasks_closed_and_opened_between_two_pages_skip_and_repeat_nobody(self):
        tenant = self._campus(250)
        order, late = self._open(tenant), {}

        def between(n, page):
            if n != 1:
                return
            # The last row shown, whose place the next page starts after, and one not shown yet.
            for task in (order[99], order[150]):
                r = self.client.post(f"{URL}/{task}/resolve", json={"reason": "Reached by phone"})
                self.assertEqual(r.status_code, 200, r.text)
            for name, high_need in (("urgent", True), ("ordinary", False)):
                [[late[name]]] = self._q(
                    "INSERT INTO spine.restore_reach_tasks (tenant_id, member_ref, notice_id, reason, "
                    "high_need) SELECT tenant_id, %s, notice_id, 'unreached_timeout', %s FROM spine.notices "
                    "WHERE tenant_id = %s AND audience_idx = 0 RETURNING task_id::text",
                    (f"late-{name}", high_need, tenant))

        pages = self._walk(between)
        seen = [e["task_id"] for p in pages for e in p["escalations"]]
        self.assertEqual(len(seen), len(set(seen)), "somebody was met twice")
        self.assertEqual(set(order) - set(seen), {order[150]}, "only the task closed before its page is gone")
        self.assertIn(late["ordinary"], seen, "it stands at the end of the list")
        # The high-need group ended on page 1: a new one is behind the reader, and the count says so.
        self.assertNotIn(late["urgent"], seen)
        self.assertEqual((pages[1]["page"]["total"], pages[1]["page"]["before"]), (250, 100))
        self.assertIn(late["urgent"], [e["task_id"] for e in self._page()["escalations"]])

    def test_the_end_an_empty_list_and_a_place_of_another_campus(self):
        other = self._campus(3)
        theirs = self._page()["escalations"][0]
        quiet = self._campus(0)
        self.assertEqual(self._page(), {
            "escalations": [], "page": {"total": 0, "before": 0, "next_after": None}})
        tenant = self._campus(3)
        mine = self._open(tenant)
        end = self._page(f"99_0_{mine[0]}")
        self.assertEqual(end, {"escalations": [], "page": {"total": 3, "before": 3, "next_after": None}})
        # A place is a point in this seat's own order: it reaches no row of the campus it came from.
        shown = self._page(f"0_0_{theirs['task_id']}")
        self.assertEqual([e["task_id"] for e in shown["escalations"]], mine)
        self.assertEqual(shown["page"]["total"], 3)
        self.assertEqual([len(self._records(t)) for t in (other, quiet, tenant)], [1, 1, 2])
        # Row security does not bind a superuser: there the statement's own predicate is the whole belt.
        with mock.patch.dict(os.environ, {"SPINE_DATABASE_URL": db_util.DSN}):
            self.assertEqual(self._page(f"0_0_{theirs['task_id']}"), shown)

    def test_who_may_not_read_the_list_is_refused_before_the_place_is_looked_at(self):
        tenant = self._campus(1)
        self._sit(tenant, "shield-pages")
        self.assertEqual(self.client.get(f"{URL}?after=x").status_code, 403)
        self.assertEqual(self.client.get(f"{URL}?after=").status_code, 403)
        app_mod.app.dependency_overrides.clear()
        self.assertEqual(self.client.get(f"{URL}?after=").status_code, 401)
        self.assertEqual(self._records(tenant), [])

    # ── the guard ────────────────────────────────────────────────────────
    def _cost(self, tenant: str) -> dict:
        """What one look at the first page costs."""
        self._sit(tenant)
        sent, plans, real = [], [], psycopg.Cursor.execute

        def execute(cur, query, params=None, **kw):
            if "open_rows" in str(query):
                probe = cur.connection.cursor()
                real(probe, "EXPLAIN (ANALYZE, TIMING OFF, FORMAT JSON) " + query, params)
                plans.append(probe.fetchone()[0][0]["Plan"])
            out = real(cur, query, params, **kw)
            sent.append(cur.rowcount if cur.description else 0)
            return out

        with mock.patch.object(psycopg.Cursor, "execute", execute):
            page = self._page()
        [plan] = plans
        [record] = self._records(tenant)
        return {"shown": len(page["escalations"]), "statements": len(sent), "rows": sum(sent),
                "record": (record["count"], len(json.dumps(record["subjects"]))),
                "tasks read": sum(_tasks_read(plan))}

    def test_a_page_costs_the_same_however_many_tasks_are_open_and_however_many_were_closed(self):
        # A history large enough that reading it whole is not the cheapest plan.
        sizes = ((150, 20_000), (450, 20_000), (150, 60_000))
        looks = [self._cost(self._campus(n, resolved=closed)) for n, closed in sizes]
        for (open_tasks, closed), look in zip(sizes, looks):
            with self.subTest(open=open_tasks, closed=closed):
                # The true total looks at every open task once; the page's own 100 are read again.
                self.assertLessEqual(look.pop("tasks read"), open_tasks + 100 + 10)
                self.assertEqual(look, looks[0])
        self.assertEqual((looks[0]["shown"], looks[0]["record"][0]), (100, 200))


if __name__ == "__main__":
    unittest.main()
