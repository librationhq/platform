"""#1182. When the worker names a backup, what time does each person see?

An observable wait separates a transaction's start from the change of holder.
An ordinary transfer must record one instant. The two clock-correction cases
distinguish superseded history from the task's own opening. Each concrete
class has its own fictional campus, policy, directory and database.
"""

import json
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from time import monotonic
from unittest.mock import patch

from psycopg.conninfo import make_conninfo
from psycopg.rows import dict_row

from packages.spine import worker
from packages.spine.tests import test_follow_up_names_a_human as campus


T, PRIMARY, BACKUP = campus.T, campus.ONCALL, campus.BACKUP
READER = campus.APPROVER
TASKS = "/api/console/escalations"
OWNER = "rung-owner"
DESK, POLICY = "seat-zz-own1041-clock", "policy-zz-own1041-clock"


class _AssignmentCampus(campus._Campus):
    def setUp(self):
        super().setUp()
        url = make_conninfo(self._app_dsn(), options=self.console_options)
        self.enterContext(patch.dict(os.environ, {"SPINE_DATABASE_URL": url}))

    console_options = "-c role=spine_app"

    def _roster(self):
        self._seat(PRIMARY, "Own On-Call")
        self._seat(BACKUP, "Own Backup")
        self.roster(READER, PRIMARY, BACKUP)


class FollowUpAssignmentTime(_AssignmentCampus):
    console_options = "-c role=spine_app -c statement_timeout=15s"

    def _read(self, seat):
        [item] = self.get(TASKS, seat)["escalations"]
        fields = ("task_id", "notice_id", "holding_id", "held_by", "held_since", "ack_due")
        # The dispatch lane carries the same assignment without member details.
        lane = {k: item[k] for k in fields}
        self.assertTrue(item["notice_id"] == self.notice_id
                        and self.lane(seat) == {item["task_id"]: dict(lane, card_id=self.card_id)})
        return item

    def _waiting(self, pid, blocker, job):
        deadline = monotonic() + 5
        while monotonic() < deadline:
            if job.done():
                job.result()
                self.fail("sweep ended before the notice wait was observed")
            rows = self._q("""
                SELECT xact_start, query_start FROM pg_stat_activity
                WHERE datname = current_database() AND usename = %s AND pid = %s
                  AND state = 'active' AND wait_event_type = 'Lock'
                  AND %s = ANY(pg_blocking_pids(pid))
                  AND strpos(query, 'spine.notices') > 0
                  AND strpos(query, 'FOR NO KEY UPDATE') > 0
            """, (self.login, pid, blocker))
            if rows:
                return rows[0]
        self.fail("sweep was not observed waiting on the locked notice")

    def test_backup_assignment_follows_the_unheld_read(self):
        gate, sweep = self._app("assignment-gate"), self._app("assignment-sweep")
        sweep.execute("SET lock_timeout = '15s'")
        self._roster()
        # One task makes the blocked naming unambiguous.
        self.card_id, self.notice_id, _ = self.two_people(("x",))
        self.end_and_sweep(sweep)
        first = self._read(READER)
        task = first["task_id"]
        [prior] = self.holdings(task)
        due = campus._at(first["opened_at"]) + timedelta(minutes=prior["ack_window_minutes"])
        self.assertTrue(first["held_by"] == prior["holder_ref"] == PRIMARY
                        and first["holding_id"] == prior["holding_id"]
                        and campus._at(first["ack_due"]) == prior["ack_deadline"] == due)
        self.leave(PRIMARY)

        # Release the notice before joining the sweep, including on failure.
        pid, blocker = sweep.info.backend_pid, gate.info.backend_pid
        with ThreadPoolExecutor(max_workers=1) as pool:
            with gate.transaction():
                row = gate.execute("""
                    SELECT 1 FROM spine.notices WHERE tenant_id = %s AND notice_id = %s
                    FOR NO KEY UPDATE
                """, (T, self.notice_id)).fetchone()
                self.assertTrue(row == (1,))
                job = pool.submit(worker._sweep, sweep, tenant_id=T, now=campus.NOW)
                wait = self._waiting(pid, blocker, job)
                start = gate.execute("SELECT clock_timestamp()").fetchone()[0]
                waiting = self._read(READER)
                self.assertTrue(waiting["task_id"] == task and waiting["held_by"] is None
                                and waiting["holder_basis"] is None)
                sample = gate.execute("SELECT clock_timestamp()").fetchone()[0]
                self.assertTrue(wait[0] <= wait[1] < start <= sample)
                self.assertTrue(self._waiting(pid, blocker, job) == wait)
            job.result(timeout=20)

        upper = gate.execute("SELECT clock_timestamp()").fetchone()[0]
        named = self._read(BACKUP)
        old, new = self.holdings(task)
        self.assertTrue(old == dict(prior, ended_at=old["ended_at"], ended_reason="holder_left")
                        and old["assigned_at"] <= old["ended_at"] <= new["assigned_at"] <= upper)
        self.assertTrue(named["task_id"] == task and named["holding_id"] == new["holding_id"]
                        and new["from_holding"] == prior["holding_id"]
                        and named["held_by"] == new["holder_ref"] == BACKUP
                        and named["holder_basis"] == new["basis"] == "on_call_backup"
                        and campus._at(named["ack_due"]) == new["ack_deadline"] == due
                        and campus._at(named["held_since"]) == new["assigned_at"])
        closed = self.client(BACKUP).post(
            f"{TASKS}/{task}/resolve", json={"reason": "Met in the hall"}, follow_redirects=False)
        self.assertTrue(closed.status_code == 200 and closed.json()["task_id"] == task
                        and closed.json()["resolved_by"] == BACKUP)
        self.assertTrue(task not in self.lane(BACKUP) and self.holdings(task) == [old, new])
        self.assertTrue(campus._at(named["held_since"]) >= sample,
                        "BACKUP_ASSIGNMENT_PREDATES_UNHELD_READ")


class OneHandoverInstant(_AssignmentCampus):
    def _records(self, task):
        with self.conn.cursor(row_factory=dict_row) as cur:
            cur.execute("SELECT * FROM spine.last_inch_holders "
                        "WHERE tenant_id = %s AND task_id = %s", (T, task))
            return {str(row["holding_id"]): row for row in cur.fetchall()}

    def test_transfer_records_one_instant(self):
        app = self._app("one-handover")
        self._roster()
        _, notice, (member,) = self.two_people(("x",), owner=DESK, urgency="routine")
        self.plant(DESK, POLICY, {"routine": 10})
        self.end_and_sweep(app)

        first = self.owed(notice, BACKUP)[member]
        task, original = first["task_id"], first["holding_id"]
        [prior] = self._records(task).values()
        opened = campus._at(first["opened_at"])
        due = opened + timedelta(minutes=10)
        self.assertTrue(str(prior["holding_id"]) == original
                        and prior["holder_ref"] == first["held_by"] == PRIMARY
                        and prior["basis"] == first["holder_basis"] == "on_call_contact"
                        and prior["assigned_at"] == campus._at(first["held_since"])
                        and prior["ack_deadline"] == campus._at(first["ack_due"]) == due)
        self.assertTrue((prior["ack_window_minutes"], prior["window_source"],
                         prior["window_policy"]) == (10, "policy", POLICY))
        self.assertTrue(all(prior[k] is None for k in
                            ("ended_at", "ended_reason", "from_holding", "acked_at", "acked_by")))

        self.leave(PRIMARY)
        waiting = self.owed(notice, BACKUP)[member]
        self.assertTrue(waiting["task_id"] == task and waiting["held_by"] is None)
        lower = self._q("SELECT clock_timestamp()")[0][0]
        self.beat(app)
        upper = self._q("SELECT clock_timestamp()")[0][0]

        current = self.owed(notice, BACKUP)[member]
        lane = self.lane(BACKUP)[task]
        records = self._records(task)
        old = records.pop(original)
        [(successor, new)] = records.items()
        self.assertTrue(old["ended_at"] is not None and
                        old == dict(prior, ended_at=old["ended_at"], ended_reason="holder_left"))
        self.assertTrue(new == dict(prior, holding_id=new["holding_id"],
                                    from_holding=prior["holding_id"], holder_ref=BACKUP,
                                    basis="on_call_backup", assigned_at=new["assigned_at"]))
        self.assertTrue(current["holder_basis"] == "on_call_backup"
                        and campus._at(current["opened_at"]) == opened)
        for view in (current, lane):
            self.assertTrue((view["notice_id"], view["task_id"], view["holding_id"],
                             view["held_by"]) == (notice, task, successor, BACKUP))
            self.assertTrue(campus._at(view["ack_due"]) == new["ack_deadline"] == due)
            self.assertTrue(campus._at(view["held_since"]) == new["assigned_at"],
                            "PUBLIC_HELD_SINCE_DIFFERS_FROM_ASSIGNMENT")

        # The two adjoining records must meet exactly, even within one millisecond.
        self.assertTrue(old["ended_at"] == new["assigned_at"],
                        "HANDOVER_RECORDED_TWO_INSTANTS")
        self.assertTrue(prior["assigned_at"] <= lower <= new["assigned_at"] <= upper,
                        "HANDOVER_OUTSIDE_WORKER_INTERVAL")


class HandoverKeepsCover(_AssignmentCampus):
    def test_next_beat_names_backup_before_fast_clock_catches_up(self):
        app = self._app("handover-cover")
        self._seat(OWNER, "Rung Owner")
        self._roster()
        card, notice, (member,) = self.two_people(("x",), owner=OWNER, urgency="routine")
        self.plant(OWNER, POLICY, {"routine": 10})
        self.end_and_sweep(app)
        opening = self.owed(notice, BACKUP)[member]
        task = opening["task_id"]
        due = campus._at(opening["opened_at"]) + timedelta(minutes=10)
        self.assertEqual((opening["held_by"], opening["holder_basis"],
                          campus._at(opening["ack_due"])), (OWNER, "notice_owner", due))
        [seal] = self.opened_seals(notice)[task]
        self.assertEqual((seal["holder"], campus._at(seal["ack_deadline"])), (OWNER, due))

        # Model the first handover on a fast clock using 0152's ordinary
        # end and successor writes. Neither a clock nor a deadline is reset.
        self.leave(OWNER)
        fast = due + timedelta(minutes=10)
        with app.transaction():
            app.execute("""
                UPDATE spine.last_inch_holders
                SET ended_at = %s, ended_reason = 'holder_left'
                WHERE tenant_id = %s AND task_id = %s AND holding_id = %s
                  AND ended_at IS NULL
            """, (fast, T, task, opening["holding_id"]))
            app.execute("""
                INSERT INTO spine.last_inch_holders
                    (tenant_id, task_id, holder_ref, basis, assigned_at,
                     ack_window_minutes, window_source, window_policy,
                     ack_deadline, from_holding)
                SELECT tenant_id, task_id, %s, 'on_call_contact', ended_at,
                       ack_window_minutes, window_source, window_policy,
                       ack_deadline, holding_id
                FROM spine.last_inch_holders
                WHERE tenant_id = %s AND task_id = %s AND holding_id = %s
            """, (PRIMARY, T, task, opening["holding_id"]))
        first, prior = self.holdings(task)
        held = self.owed(notice, BACKUP)[member]
        self.assertEqual((held["held_by"], campus._at(held["held_since"]),
                          campus._at(held["ack_due"])), (PRIMARY, fast, due))
        self.assertEqual(prior["from_holding"], first["holding_id"])
        self.leave(PRIMARY)
        self.assertEqual(self.eligible() & {OWNER, PRIMARY, BACKUP}, {BACKUP})
        self.assertIsNone(self.owed(notice, BACKUP)[member]["held_by"])

        start = self._q("SELECT clock_timestamp()")[0][0]
        self.beat(app)
        finish = self._q("SELECT clock_timestamp()")[0][0]
        self.assertTrue(campus._at(opening["opened_at"]) <= start <= finish < due < fast)
        current = self.owed(notice, BACKUP)[member]
        lane = self.lane(BACKUP)[task]
        self.assertTrue(current["held_by"] == lane["held_by"] == BACKUP,
                        "CLOCK_CORRECTION_LEFT_ELIGIBLE_BACKUP_UNNAMED")
        self.assertEqual(current["holder_basis"], "on_call_backup")
        self.assertEqual(lane["card_id"], card)

        # Follow the links, since the old clock makes assigned_at order unreliable.
        history = {h["holding_id"]: h for h in self.holdings(task)}
        self.assertEqual(len(history), 3)
        self.assertEqual(history[first["holding_id"]], first)
        ended = history[prior["holding_id"]]
        self.assertIsNotNone(ended["ended_at"])
        self.assertEqual(ended, dict(prior, ended_at=ended["ended_at"],
                                     ended_reason="holder_left"))
        live = history[current["holding_id"]]
        self.assertTrue(live["from_holding"] == prior["holding_id"]
                        and live["holder_ref"] == BACKUP and live["ended_at"] is None
                        and live["ack_deadline"] == due)
        self.assertLessEqual(start, live["assigned_at"])
        self.assertLessEqual(live["assigned_at"], finish)
        for row in (current, lane):
            self.assertEqual((row["task_id"], row["notice_id"], row["holding_id"],
                              campus._at(row["held_since"]), campus._at(row["ack_due"])),
                             (task, notice, live["holding_id"], live["assigned_at"], due))
        self.assertEqual(current["opened_at"], opening["opened_at"])
        self.assertEqual(self.opened_seals(notice), {task: [seal]})
        self.assertEqual(self._q("""
            SELECT acked_at, acked_by FROM spine.last_inch_holders
            WHERE tenant_id = %s AND task_id = %s
        """, (T, task)), [(None, None)] * 3)

        # The same signed-in backup has now made contact. Only superseded
        # records lie ahead of the database clock.
        self.assertEqual(first["ended_at"], fast)
        self.assertEqual(ended["assigned_at"], fast)
        self.assertIn(BACKUP, self.eligible())
        [(mark, reader)] = self._q("""
            SELECT staging_seq, payload->>'seat' FROM spine.event_staging
            WHERE tenant_id = %s AND literal = 'access.member_view'
              AND payload->>'scope' = 'console.escalations'
            ORDER BY staging_seq DESC LIMIT 1
        """, (T,))
        self.assertEqual(reader, BACKUP)
        reason = "Reached by phone"
        before = self._q("SELECT clock_timestamp()")[0][0]
        response = self.client(BACKUP).post(
            f"/api/console/escalations/{task}/resolve", json={"reason": reason},
            follow_redirects=False)
        after = self._q("SELECT clock_timestamp()")[0][0]
        self.assertTrue(live["assigned_at"] <= before <= after < fast)
        self.assertNotEqual(response.status_code, 409,
                            "SUPERSEDED_CLOCK_CONFLICT_BLOCKED_CURRENT_HOLDER")
        self.assertEqual(response.status_code, 200)
        [(opened, why, done, who, account, xid)] = self._q("""
            SELECT opened_at, reason, resolved_at, resolved_by, resolved_reason, xmin::text
            FROM spine.restore_reach_tasks
            WHERE tenant_id = %s AND task_id = %s AND notice_id = %s AND member_ref = %s
        """, (T, task, notice, member))
        self.assertEqual((opened, why, who, account),
                         (campus._at(opening["opened_at"]), opening["reason"], BACKUP, reason))
        self.assertTrue(before <= done <= after)
        fields = dict(task_id=task, notice_id=notice, member_ref=member,
                      high_need=opening["high_need"], resolved_by=BACKUP)
        self.assertEqual(response.json(), dict(fields, reason=why, resolved_at=done.isoformat()))
        closed, viewed = self._q("""
            SELECT literal, card_id::text, payload, xmin::text FROM spine.event_staging
            WHERE tenant_id = %s AND staging_seq > %s ORDER BY staging_seq
        """, (T, mark))
        actor = {"type": "human", "ref": BACKUP}
        self.assertEqual(closed, ("restore_reach.resolved", card, dict(
            fields, opened_reason=why, resolved_reason=reason, _actor=actor), xid))
        self.assertIsNotNone(campus._at(viewed[2].pop("at")).utcoffset())
        self.assertEqual(viewed, ("access.member_view", None, dict(
            scope="console.resolve_escalation", seat=BACKUP, _actor=actor,
            route="POST /api/console/escalations/{task_id}/resolve",
            purpose="resolve a restore-reach task", count=2,
            subjects={"task": [task], "notice": [notice]}), xid))
        self.assertNotIn(task, self.lane(BACKUP))
        self.assertEqual(self.owed(notice, BACKUP), {})
        self.assertEqual(self.opened_seals(notice), {task: [seal]})
        self.assertEqual({h["holding_id"]: h for h in self.holdings(task)}, history)
        self.assertEqual(self._q("""
            SELECT acked_at, acked_by FROM spine.last_inch_holders
            WHERE tenant_id = %s AND task_id = %s
        """, (T, task)), [(None, None)] * 3)


class FutureOpeningCover(_AssignmentCampus):
    def test_backup_gets_cover_even_when_the_opening_clock_was_fast(self):
        app = self._app("future-opening")
        self._roster()
        card, notice, (member,) = self.two_people(("x",), owner=DESK, urgency="routine")
        self.plant(DESK, POLICY, {"routine": 10})
        self.assertEqual(worker._expire(app, tenant_id=T).get("dispatch_expired"), 1)
        self.assertEqual(self.window_of(DESK, "routine"), 10)
        window = timedelta(minutes=10)

        # One fictional opening on the fast clock. All three records use
        # that instant from birth. The worker later sees the real DB clock.
        with app.transaction():
            task, opened = app.execute("""
                INSERT INTO spine.restore_reach_tasks
                    (tenant_id, notice_id, member_ref, reason, high_need, opened_at)
                VALUES (%s, %s, %s, 'dispatch_expired', false,
                        clock_timestamp() + interval '1 day')
                RETURNING task_id::text, opened_at
            """, (T, notice, member)).fetchone()
            due = opened + window
            app.execute("""
                INSERT INTO spine.last_inch_holders
                    (tenant_id, task_id, holder_ref, basis, assigned_at,
                     ack_window_minutes, window_source, window_policy, ack_deadline)
                VALUES (%s, %s, %s, 'on_call_contact', %s, 10, 'policy', %s, %s)
            """, (T, task, PRIMARY, opened, POLICY, due))
            seal = dict(task_id=task, notice_id=notice, member_ref=member,
                        reason="dispatch_expired", high_need=False, holder=PRIMARY,
                        basis="on_call_contact", ack_window_minutes=10,
                        ack_deadline=due.isoformat(),
                        _actor={"type": "system_job", "ref": "notify.restore_reach"})
            app.execute("""
                INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload, created_at)
                VALUES (%s, %s, 'restore_reach.opened', %s, %s)
            """, (T, card, json.dumps(seal), opened))

        [first] = self.holdings(task)
        initial = self.owed(notice, BACKUP)[member]
        self.assertEqual((initial["held_by"], campus._at(initial["held_since"]),
                          campus._at(initial["ack_due"])), (PRIMARY, opened, due))
        self.leave(PRIMARY)
        self.assertIn(BACKUP, self.eligible())
        self.assertIsNone(self.owed(notice, BACKUP)[member]["held_by"])

        start = self._q("SELECT clock_timestamp()")[0][0]
        self.beat(app)
        finish = self._q("SELECT clock_timestamp()")[0][0]
        self.assertTrue(start <= finish < opened)
        current = self.owed(notice, BACKUP)[member]
        lane = self.lane(BACKUP)[task]
        self.assertTrue(current["held_by"] == lane["held_by"] == BACKUP,
                        "FUTURE_OPENING_LEFT_ELIGIBLE_BACKUP_UNNAMED")
        self.assertEqual(campus._at(current["opened_at"]), opened)
        self.assertEqual(self.opened_seals(notice), {task: [seal]})

        records = {h["holding_id"]: h for h in self.holdings(task)}
        self.assertEqual(len(records), 2)
        old, new = records[first["holding_id"]], records[current["holding_id"]]
        self.assertEqual(old, dict(first, ended_at=old["ended_at"], ended_reason="holder_left"))
        self.assertTrue(start <= old["ended_at"] <= new["assigned_at"] <= finish)
        self.assertEqual((new["from_holding"], new["holder_ref"], new["basis"], new["ended_at"]),
                         (first["holding_id"], BACKUP, "on_call_backup", None))
        self.assertEqual((new["ack_window_minutes"], new["window_source"], new["window_policy"]),
                         (10, "policy", POLICY))
        self.assertLessEqual(new["ack_deadline"], due)
        self.assertLessEqual(new["ack_deadline"], new["assigned_at"] + window)
        self.assertEqual(new["ack_deadline"], new["assigned_at"], "DUE_AT_ASSIGNMENT")
        for row in (current, lane):
            self.assertEqual((row["task_id"], row["notice_id"], row["holding_id"],
                              campus._at(row["held_since"]), campus._at(row["ack_due"])),
                             (task, notice, new["holding_id"], new["assigned_at"],
                              new["ack_deadline"]))

        # The primary's recorded assignment coincides with the opening.
        # The backup is current, but the opening still lies in the future.
        self.assertEqual((old["assigned_at"], old["ack_deadline"]), (opened, due))

        def snapshot():
            return self._q("""
                SELECT t.resolved_at, t.resolved_by, t.resolved_reason,
                       t.xmin::text, h.xmin::text, h.*
                FROM spine.restore_reach_tasks t
                JOIN spine.last_inch_holders h USING (tenant_id, task_id)
                WHERE t.tenant_id = %s AND t.task_id = %s ORDER BY h.holding_id
            """, (T, task))

        prior = snapshot()
        self.assertEqual(prior[0][:3], (None, None, None))
        mark = self._q("SELECT max(staging_seq) FROM spine.event_staging "
                       "WHERE tenant_id = %s", (T,))[0][0]
        self.assertIsNotNone(mark)
        reason = "Reached by phone"
        before = self._q("SELECT clock_timestamp()")[0][0]
        response = self.client(BACKUP).post(
            f"/api/console/escalations/{task}/resolve", json={"reason": reason},
            follow_redirects=False)
        after = self._q("SELECT clock_timestamp()")[0][0]
        self.assertTrue(new["assigned_at"] <= before <= after < opened)
        self.assertEqual(snapshot(), prior, "CLOSE_CHANGED_RECORD_BEFORE_OPENING")
        self.assertEqual(self._q("""
            SELECT literal FROM spine.event_staging WHERE tenant_id = %s AND staging_seq > %s
        """, (T, mark)), [])
        self.assertEqual(response.status_code, 409)
        self.assertEqual(set(response.json()), {"detail"})
        detail = response.json()["detail"]
        self.assertIsInstance(detail, str)
        self.assertTrue(detail.strip())
        for value in (member, reason, PRIMARY, BACKUP):
            self.assertNotIn(value, detail)
        self.assertEqual(self.owed(notice, BACKUP), {member: current})
        self.assertEqual(self.lane(BACKUP)[task], lane)
        self.assertEqual(self.opened_seals(notice), {task: [seal]})
        [fact] = self.get(f"/api/console/cards/{card}/late-disposition", BACKUP)["last_inch"]
        self.assertEqual((fact["task_id"], fact["notice_id"], campus._at(fact["opened_at"]),
                          fact["evidence"], fact["resolved_at"], fact["resolved_by"]),
                         (task, notice, opened, "open", None, None))
