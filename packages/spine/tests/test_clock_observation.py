"""Fictional handover and close schedules. Each class gets a fresh campus."""
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from time import monotonic
from unittest.mock import patch

from psycopg.conninfo import make_conninfo

from packages.spine import worker
from packages.spine.tests import test_follow_up_names_a_human as campus


T = campus.T
OLD, CANDIDATE, RELIEF = campus.ONCALL, campus.BACKUP, "clock-relief"
ADMIN = campus.APPROVER
DESK, POLICY = "seat-zz-own1041-clock", "policy-zz-own1041-clock"


class _ClockCampus(campus._Campus):
    def setUp(self):
        super().setUp()
        url = make_conninfo(
            self._app_dsn(), application_name="clock-console", connect_timeout=4,
            options="-c role=spine_app -c statement_timeout=20s -c lock_timeout=15s")
        self.enterContext(patch.dict(os.environ, {"SPINE_DATABASE_URL": url}))
        self.gate = self._app("clock-gate")
        self.sweep = self._app("clock-sweep")
        for conn in (self.gate, self.sweep):
            conn.execute("SET lock_timeout = '15s'")
            conn.execute("SET statement_timeout = '20s'")
            conn.execute("SET idle_in_transaction_session_timeout = '30s'")

    def _now(self):
        return self.gate.execute("SELECT clock_timestamp()").fetchone()[0]

    def _blocked(self, job, blocker, name, relation):
        deadline = monotonic() + 5
        while monotonic() < deadline:
            if job.done():
                job.result()
                self.fail("operation finished before the intended wait")
            rows = self._q("""
                SELECT pid, xact_start, query_start FROM pg_stat_activity
                WHERE datname = current_database() AND usename = %s
                    AND application_name = %s AND state = 'active'
                    AND wait_event_type = 'Lock'
                    AND pg_blocking_pids(pid) = ARRAY[%s]::integer[]
                    AND strpos(query, %s) > 0
            """, (self.login, name, blocker, relation))
            if len(rows) == 1:
                return rows[0]
        self.fail("did not observe the required wait for " + relation)


class _Transfer(_ClockCampus):
    def _handover(self, change):
        self._seat(OLD, "Clock On-Call")
        self._seat(CANDIDATE, "Clock Backup")
        self._seat(RELIEF, "Clock Relief")
        self.roster(ADMIN, OLD, CANDIDATE)
        card, notice, (member,) = self.two_people(("a",), owner=DESK, urgency="routine")
        self.plant(DESK, POLICY, {"routine": 240}, n=1)
        self.end_and_sweep(self.sweep)
        first = self.owed(notice, ADMIN)[member]
        task = first["task_id"]
        [original] = self.holdings(task)
        seals = self.opened_seals(notice)
        opened = campus._at(first["opened_at"])
        self.assertEqual((first["held_by"], first["holder_basis"],
                          first["holding_id"], campus._at(first["ack_due"])),
                         (OLD, "on_call_contact", original["holding_id"],
                          opened + timedelta(minutes=240)))
        self.assertEqual(seals[task][0]["holder"], OLD)
        self.leave(OLD)
        self.assertIn(CANDIDATE, self.eligible())
        self.assertIsNone(self.owed(notice, ADMIN)[member]["held_by"])
        blocker, target = self.gate.info.backend_pid, self.sweep.info.backend_pid
        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.gate.transaction():
                [locked] = self.gate.execute("""
                    SELECT holding_id::text FROM spine.last_inch_holders
                    WHERE tenant_id = %s AND task_id = %s AND ended_at IS NULL
                    FOR NO KEY UPDATE
                """, (T, task)).fetchall()
                self.assertEqual(locked, (original["holding_id"],))
                job = pool.submit(worker._sweep, self.sweep, tenant_id=T, now=campus.NOW)
                args = (job, blocker, "clock-sweep", "spine.last_inch_holders")
                wait = self._blocked(*args)
                self.assertEqual(wait[0], target)
                change()
                self.assertIsNone(self.owed(notice, ADMIN)[member]["held_by"])
                self.assertEqual(self.holdings(task), [original])
                sample = self._now()
                self.assertTrue(wait[1] <= wait[2] < sample)
                self.assertEqual(self._blocked(*args), wait)
            job.result(timeout=25)
        upper = self._now()
        shown = self.owed(notice, ADMIN)[member]
        lane = self.lane(ADMIN)[task]
        old, live = self.holdings(task)
        self.assertEqual(old, dict(original, ended_at=old["ended_at"], ended_reason="holder_left"))
        self.assertEqual((live["from_holding"], live["ended_at"]), (old["holding_id"], None))
        self.assertEqual((shown["task_id"], campus._at(shown["opened_at"]), lane["card_id"]),
                         (task, opened, card))
        self.assertEqual(self.opened_seals(notice), seals)
        self.assertEqual(self._q("""
            SELECT acked_at, acked_by FROM spine.last_inch_holders
            WHERE tenant_id = %s AND task_id = %s
        """, (T, task)), [(None, None), (None, None)])
        return notice, member, shown, lane, old, live, opened, sample, upper

    def _check(self, result, seat, basis, minutes):
        _, _, shown, lane, old, live, opened, sample, upper = result
        due = opened + timedelta(minutes=minutes)
        self.assertEqual((shown["held_by"], lane["held_by"], live["holder_ref"],
                          shown["holder_basis"], live["basis"]),
                         (seat, seat, seat, basis, basis),
                         "HANDOVER_USED_SEAT_FROM_BEFORE_HOLDING_WAIT")
        self.assertEqual((live["ack_window_minutes"], live["window_source"],
                          live["window_policy"], live["ack_deadline"],
                          campus._at(shown["ack_due"]), campus._at(lane["ack_due"])),
                         (minutes, "policy", POLICY, due, due, due),
                         "HANDOVER_USED_WINDOW_FROM_BEFORE_HOLDING_WAIT")
        self.assertLessEqual(due, old["ack_deadline"])
        self.assertTrue(sample <= old["ended_at"] == live["assigned_at"] <= upper,
                        "HANDOVER_TIME_OUTSIDE_LOCKED_CHANGE")
        for view in (shown, lane):
            self.assertEqual((view["holding_id"], campus._at(view["held_since"])),
                             (live["holding_id"], live["assigned_at"]))

    def _switch_roster(self):
        self.roster(ADMIN, RELIEF)
        self.assertIn(RELIEF, self.eligible())
        self.assertEqual(self._q("""
            SELECT contact_ref FROM spine.oncall_contacts WHERE tenant_id = %s
        """, (T,)), [(RELIEF,)])
        self.assertEqual(self._q("""
            SELECT count(*) FROM spine.oncall_roster WHERE tenant_id = %s
              AND slot = 'backup' AND seat_ref = %s AND revision = (
                  SELECT max(revision) FROM spine.oncall_roster WHERE tenant_id = %s)
        """, (T, CANDIDATE, T)), [(0,)])


class NewRosterBeforeTransfer(_Transfer):
    def test_superseded_backup_is_not_named(self):
        result = self._handover(self._switch_roster)
        notice, member, shown = result[:3]
        self.assertIn(CANDIDATE, self.eligible())
        # A second beat must keep a correct assignment. A stale but active
        # seat remains eligible and so the old choice can persist indefinitely.
        worker._sweep(self.sweep, tenant_id=T, now=campus.NOW)
        again = self.owed(notice, ADMIN)[member]
        self.assertEqual((again["holding_id"], again["held_by"]),
                         (shown["holding_id"], shown["held_by"]))
        self._check(result, RELIEF, "on_call_contact", 240)


class DepartureBeforeTransfer(_Transfer):
    def test_the_new_on_call_gets_cover_on_this_beat(self):
        def change():
            self._switch_roster()
            self.leave(CANDIDATE)
            self.assertNotIn(CANDIDATE, self.eligible())

        self._check(self._handover(change), RELIEF, "on_call_contact", 240)


class TighterPolicyBeforeTransfer(_Transfer):
    def test_the_new_window_is_used_at_naming(self):
        def change():
            self.plant(DESK, POLICY, {"routine": 10}, ratified="2026-08-06", n=2)
            self.assertEqual(self.window_of(DESK, "routine"), 10)

        self._check(self._handover(change), CANDIDATE, "on_call_backup", 10)


class SameSeatSameTask(_ClockCampus):
    def test_one_close_and_one_conflict_after_the_same_open_read(self):
        seat = campus.DISPATCHER
        self.roster(seat, seat)
        card, notice, (member,) = self.two_people(("a",))
        self.end_and_sweep(self.sweep)
        first = self.owed(notice, seat)[member]
        task = first["task_id"]
        history = self.holdings(task)
        self.assertEqual(first["held_by"], seat)
        one = self.clients.pop(seat)
        two = self.client(seat)
        self.assertIsNot(one, two)
        reader = self.client(ADMIN)
        url = f"/api/console/escalations/{task}/resolve"
        reason = "Reached by phone"
        blocker = self.gate.info.backend_pid
        with ThreadPoolExecutor(max_workers=2) as pool:
            with self.gate.transaction():
                [row] = self.gate.execute("""
                    SELECT task_id::text FROM spine.restore_reach_tasks
                    WHERE tenant_id = %s AND task_id = %s AND resolved_at IS NULL
                    FOR NO KEY UPDATE
                """, (T, task)).fetchall()
                self.assertEqual(row, (task,))
                win = pool.submit(one.post, url, json={"reason": reason}, follow_redirects=False)
                a = (win, blocker, "clock-console", "spine.restore_reach_tasks")
                wait1 = self._blocked(*a)
                lose = pool.submit(two.post, url, json={"reason": "Met in the hall"},
                                   follow_redirects=False)
                b = (lose, wait1[0], "clock-console", "spine.notices")
                wait2 = self._blocked(*b)
                self.assertNotEqual(wait1[0], wait2[0])
                reply = reader.get(f"/api/console/cards/{card}/late-disposition",
                                   follow_redirects=False)
                self.assertEqual(reply.status_code, 200)
                [fact] = reply.json()["last_inch"]
                self.assertEqual((fact["task_id"], fact["evidence"], fact["resolved_at"]),
                                 (task, "open", None))
                [(mark,)] = self._q("""
                    SELECT max(staging_seq) FROM spine.event_staging WHERE tenant_id = %s
                """, (T,))
                sample = self._now()
                self.assertTrue(wait1[2] <= wait2[2] < sample)
                self.assertEqual(self._blocked(*a), wait1)
                self.assertEqual(self._blocked(*b), wait2)
            success = win.result(timeout=25)
            conflict = lose.result(timeout=25)
        upper = self._now()
        self.assertEqual((success.status_code, conflict.status_code), (200, 409))
        [(when, who, why, tx)] = self._q("""
            SELECT resolved_at, resolved_by, resolved_reason, xmin::text
            FROM spine.restore_reach_tasks WHERE tenant_id = %s AND task_id = %s
        """, (T, task))
        self.assertEqual((who, why), (seat, reason))
        self.assertEqual((success.json()["task_id"], campus._at(success.json()["resolved_at"])),
                         (task, when))
        self.assertIn(when.isoformat(), conflict.json()["detail"])
        self.assertNotIn(member, conflict.text)
        self.assertEqual(self._q("""
            SELECT literal, xmin::text FROM spine.event_staging
            WHERE tenant_id = %s AND staging_seq > %s ORDER BY staging_seq
        """, (T, mark)), [("restore_reach.resolved", tx), ("access.member_view", tx)])
        self.assertEqual(self.holdings(task), history)
        self.assertNotIn(task, self.lane(seat))
        self.assertTrue(sample <= when <= upper, "SAME_SEAT_CLOSE_PREDATES_OPEN_READ")
