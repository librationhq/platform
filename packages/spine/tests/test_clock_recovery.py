"""A handover becomes unnecessary while the worker waits on its holding."""

import os
from concurrent.futures import ThreadPoolExecutor
from time import monotonic

from psycopg.conninfo import make_conninfo
from psycopg.pq import TransactionStatus

from packages.spine import worker
from packages.spine.tests import test_follow_up_names_a_human as campus


T, DESK = campus.T, campus.DISPATCHER
FIRST, SECOND = "recovery-first", "recovery-second"


class _Recovery(campus._Campus):
    def setUp(self):
        super().setUp()
        os.environ["SPINE_DATABASE_URL"] = make_conninfo(
            self._app_dsn(), connect_timeout=4,
            options="-c role=spine_app -c lock_timeout=15s -c statement_timeout=20s")
        self.gate = self._app("recovery-gate")
        self.sweep = self._app("recovery-sweep")
        for conn in (self.conn, self.gate, self.sweep):
            conn.execute("SET lock_timeout = '15s'")
            conn.execute("SET statement_timeout = '20s'")
        self.gate.execute("SET idle_in_transaction_session_timeout = '30s'")

    def _waiting(self, job, pid):
        until = monotonic() + 5
        while monotonic() < until:
            if job.done():
                job.result()
                self.fail("sweep completed before the holding wait")
            rows = self._q("""
                SELECT backend_xid::text, query_start FROM pg_stat_activity
                WHERE datname = current_database() AND usename = %s AND pid = %s
                  AND application_name = 'recovery-sweep' AND state = 'active'
                  AND wait_event_type = 'Lock' AND backend_xid IS NOT NULL
                  AND pg_blocking_pids(pid) = ARRAY[%s]::integer[]
                  AND strpos(query, 'spine.last_inch_holders') > 0
            """, (self.login, pid, self.gate.info.backend_pid))
            if rows:
                return rows[0]
        self.fail("worker did not wait on the selected holding")

    def _views(self):
        items = self.get("/api/console/escalations", DESK)["escalations"]
        lane = self.lane(DESK)
        self.assertEqual(len(items), 2)
        self.assertEqual(set(lane), {item["task_id"] for item in items})
        fields = ("task_id", "notice_id", "holding_id", "held_by", "held_since", "ack_due")
        for item in items:
            entry = lane[item["task_id"]]
            expected = {key: item[key] for key in fields}
            self.assertEqual(entry, dict(expected, card_id=self.cards[item["notice_id"]]))
        return sorted(items, key=lambda e: (campus._at(e["opened_at"]), e["task_id"])), lane

    def _tasks_and_seals(self):
        return (self._q("SELECT xmin::text, * FROM spine.restore_reach_tasks "
                        "WHERE tenant_id = %s ORDER BY task_id", (T,)),
                self._q("SELECT xmin::text, * FROM spine.event_staging "
                        "WHERE tenant_id = %s AND literal IN "
                        "('restore_reach.opened','restore_reach.resolved') "
                        "ORDER BY staging_seq", (T,)))

    def _history(self, task):
        return self._q("SELECT xmin::text, * FROM spine.last_inch_holders "
                       "WHERE tenant_id = %s AND task_id = %s ORDER BY holding_id", (T, task))

    def _active(self, seat, active):
        self.assertEqual(self._q("UPDATE spine.operators SET active = %s "
                                 "WHERE tenant_id = %s AND handle = %s AND active <> %s "
                                 "RETURNING handle", (active, T, seat, active)), [(seat,)])
        self.assertEqual(seat in self.eligible(), active)

    def _transferred(self, item, prior, seat):
        old, live = self.holdings(item["task_id"])
        reason = "named" if prior["basis"] == "none" else "holder_left"
        self.assertIsNotNone(old["ended_at"])
        self.assertEqual(old, dict(prior, ended_at=old["ended_at"], ended_reason=reason))
        self.assertEqual(live, dict(prior, from_holding=old["holding_id"],
                                    holding_id=item["holding_id"], assigned_at=old["ended_at"],
                                    holder_ref=seat, basis="card_assignee"))
        self.assertEqual((item["held_by"], item["holder_basis"], campus._at(item["held_since"]),
                          campus._at(item["ack_due"])),
                         (seat, "card_assignee", old["ended_at"], prior["ack_deadline"]))
        self.assertEqual(self._q("""
            SELECT count(DISTINCT xmin::text), count(acked_at), count(acked_by)
            FROM spine.last_inch_holders WHERE tenant_id = %s AND task_id = %s
        """, (T, item["task_id"])), [(1, 0, 0)])

    def _exercise(self, *, vacant):
        # Both approvals precede any departure. Each notice has its own card.
        self.cards = {}
        owners = (campus.ONCALL, campus.BACKUP)
        for owner in owners:
            self._seat(owner, "Recovery Owner " + owner)
            card, notice, _ = self.two_people(("a",), owner=owner)
            self.cards[notice] = card
        if vacant:
            for owner in owners:
                self.leave(owner)
            for (seat,) in self._q("SELECT handle FROM spine.operator_roles WHERE tenant_id = %s "
                                   "AND zone IS NULL AND role IN ('on_call','approver')", (T,)):
                self.leave(seat)
        self.end_and_sweep(self.sweep)
        (first, second), lane = self._views()
        self.assertNotEqual(first["notice_id"], second["notice_id"])
        self.assertEqual(len({entry["card_id"] for entry in lane.values()}), 2)
        records = self._tasks_and_seals()
        for item, candidate in ((first, FIRST), (second, SECOND)):
            task, owner = item["task_id"], item["notice_owner_ref"]
            [prior] = self.holdings(task)
            [seal] = self.opened_seals(item["notice_id"])[task]
            want = (None, "none") if vacant else (owner, "notice_owner")
            self.assertEqual((prior["holder_ref"], prior["basis"]), want)
            self.assertEqual((seal["holder"], seal["basis"]), want)
            self.assertEqual((item["held_by"], item["holder_basis"]),
                             (None, None) if vacant else want)
            self.assertEqual((item["holding_id"], campus._at(item["held_since"]),
                              campus._at(item["ack_due"])),
                             (prior["holding_id"], prior["assigned_at"], prior["ack_deadline"]))
            self._seat(candidate, "Recovery Assignee " + candidate)
            reply = self.client(DESK).post(f"/api/console/cards/{lane[task]['card_id']}/assign",
                                           json={"assignee_ref": candidate, "ack_minutes": 30})
            self.assertEqual(reply.status_code, 200)
            if not vacant:
                self.leave(owner)
        task, other = first["task_id"], second["task_id"]
        [original], [later] = self.holdings(task), self.holdings(other)
        before, untouched = self._history(task), self._history(other)
        self.assertEqual([e["held_by"] for e in self._views()[0]], [None, None])
        self.assertTrue({FIRST, SECOND} <= self.eligible())
        # A returning owner still holds the first task even though the card's
        # newly assigned seat would outrank that owner in a fresh selection.
        seat = FIRST if vacant else first["notice_owner_ref"]
        pid = self.sweep.info.backend_pid
        with (self.assertNoLogs("packages.spine.notify.owed", "WARNING"),
              ThreadPoolExecutor(max_workers=1) as pool):
            with self.gate.transaction():
                locked = self.gate.execute("""
                    SELECT holding_id::text FROM spine.last_inch_holders
                    WHERE tenant_id = %s AND task_id = %s AND ended_at IS NULL
                    FOR NO KEY UPDATE
                """, (T, task)).fetchall()
                self.assertEqual(locked, [(original["holding_id"],)])
                job = pool.submit(worker._sweep, self.sweep, tenant_id=T, now=campus.NOW)
                wait = self._waiting(job, pid)
                self._active(seat, not vacant)
                (visible, pending), during = self._views()
                self.assertEqual((visible, during[task]), (first, lane[task]))
                self.assertIsNone(pending["held_by"])
                self.assertEqual(self._history(other), untouched)
                self.assertEqual(self._waiting(job, pid), wait)
            self.assertEqual(job.result(timeout=25)["opened"], 0)
        self.assertIs(self.sweep.info.transaction_status, TransactionStatus.IDLE)
        (kept, moved), after = self._views()
        self.assertEqual((kept, after[task]), (first, lane[task]), "UNNECESSARY_HANDOVER")
        self.assertEqual(self._history(task), before, "ORIGINAL_HOLDING_CHANGED")
        self.assertEqual(self._q("SELECT pg_xact_status(%s::xid8)", (wait[0],)), [("aborted",)])
        self._transferred(moved, later, SECOND)
        self.assertEqual(self._tasks_and_seals(), records)

        # A genuine handover on the very same connection must still succeed.
        committed = self._history(other)
        self._active(seat, vacant)
        self.assertEqual(worker._sweep(self.sweep, tenant_id=T, now=campus.NOW)["opened"], 0)
        (named, stable), final = self._views()
        self._transferred(named, original, FIRST)
        self.assertEqual((stable, final[other], self._history(other)),
                         (moved, after[other], committed))
        self.assertEqual(self._tasks_and_seals(), records)


class CandidateLeavesDuringWait(_Recovery):
    def test_no_false_naming_then_the_assignee_returns(self):
        self._exercise(vacant=True)


class OwnerReturnsDuringWait(_Recovery):
    def test_keep_the_owner_until_a_real_departure(self):
        self._exercise(vacant=False)
