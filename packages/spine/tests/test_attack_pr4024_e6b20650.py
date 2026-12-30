"""Independent adversarial PG18 attack suite for Draft PR #4024 (e6b20650).

Isolated fictional fixtures only (@example.edu, +12015550171..+12015550179),
real PG18 under spine_app + FORCE RLS, and deterministic multi-connection lock
waits verified via pg_stat_activity (never wall-clock sleeps). Each concrete
TestCase subclass gets a fresh database clone from db_util.
"""
from __future__ import annotations

import json
import os
import tempfile
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from time import monotonic
from unittest.mock import patch

from psycopg.conninfo import make_conninfo
from psycopg.pq import TransactionStatus

from packages.spine import paging, worker
from packages.spine.notify import owed, restore_reach
from packages.spine.proof.export import export_card, read_export, write_export
from packages.spine.proof.verify import verify_export
from packages.spine.roles import SHIELD_SEAT_MESSAGE
from packages.spine.store.anchor import (
    checkpoint_card,
    checkpoint_tenant,
    local_tsa_signer,
)
from packages.spine.store.fold import fold_staging
from packages.spine.tests import local_tsa
from packages.spine.tests import test_follow_up_names_a_human as campus


T = campus.T
OTHER_T = campus.OTHER
ADMIN = campus.APPROVER
DESK = campus.DISPATCHER
PRIMARY = "atk4024-primary"
BACKUP = "atk4024-backup"
RELIEF = "atk4024-relief"
ASSIGNEE = "atk4024-assignee"
SHIELD = "atk4024-shield"
DESK_NODE = "seat-zz-atk4024-clock"
POLICY_NODE = "policy-zz-atk4024-clock"

# Strictly isolated fictional phone register (+12015550171..+12015550179).
PAGER_PRIMARY = "+12015550171"
PAGER_BACKUP = "+12015550172"
PAGER_RELIEF = "+12015550173"
MEMBER_PHONES = (
    "+12015550174",
    "+12015550175",
    "+12015550176",
    "+12015550177",
    "+12015550178",
    "+12015550179",
)

# Founder direction on #3671 verbatim, U+2019 apostrophe.
FOUNDER_REFUSAL = (
    "This attempt didn\u2019t close the follow-up. "
    "The closing time would be earlier than activity already recorded."
)


class _AttackCampus(campus._Campus):
    LOGIN = "atk4024_login"

    def setUp(self):
        super().setUp()
        url = make_conninfo(
            self._app_dsn(),
            application_name="atk4024-console",
            connect_timeout=4,
            options="-c role=spine_app -c statement_timeout=20s -c lock_timeout=15s",
        )
        self.enterContext(patch.dict(os.environ, {"SPINE_DATABASE_URL": url}))
        self.gate = self._app("atk4024-gate")
        self.sweep = self._app("atk4024-sweep")
        for conn in (self.conn, self.gate, self.sweep):
            conn.execute("SET lock_timeout = '15s'")
            conn.execute("SET statement_timeout = '20s'")
        self.gate.execute("SET idle_in_transaction_session_timeout = '30s'")

    def roster(self, by, primary, backup=None, *, primary_phone=PAGER_PRIMARY,
               backup_phone=PAGER_BACKUP):
        body = {"primary_ref": primary, "primary_endpoint": primary_phone}
        if backup is not None:
            body.update(backup_ref=backup, backup_endpoint=backup_phone)
        reply = self.client(by).put("/api/console/oncall/roster", json=body)
        self.assertEqual(reply.status_code, 200, reply.text)

    def atk_people(self, tags=("a",), *, owner=campus.DUTY, urgency="urgent"):
        node, tag = self.hall()
        rows = []
        for i, label in enumerate(tags):
            ref = f"atk4024-{tag}-{label}@example.edu"
            phone = MEMBER_PHONES[i % len(MEMBER_PHONES)]
            self.member(node, ref, sms=phone)
            rows.append((ref, "sms", phone, "queued"))
        card = self.card()
        notice = self.dispatching(node, card, rows, owner=owner, urgency=urgency)
        return card, notice, [r[0] for r in rows]

    def _now(self):
        return self.gate.execute("SELECT clock_timestamp()").fetchone()[0]

    def _grant_shield(self, handle, role="shield_officer"):
        self._q(
            "DELETE FROM spine.operator_roles "
            "WHERE tenant_id = %s AND role = %s",
            (T, role),
        )
        self._q(
            "INSERT INTO spine.operator_roles "
            "  (tenant_id, handle, role, zone, granted_by) "
            "VALUES (%s, %s, %s, NULL, %s)",
            (T, handle, role, ADMIN),
        )

    def _revoke_shield(self, handle, role="shield_officer"):
        self._q(
            "DELETE FROM spine.operator_roles "
            "WHERE tenant_id = %s AND handle = %s AND role = %s AND zone IS NULL",
            (T, handle, role),
        )

    def _set_active(self, handle, active):
        self._q(
            "UPDATE spine.operators SET active = %s "
            "WHERE tenant_id = %s AND handle = %s",
            (active, T, handle),
        )

    def _wait_blocked(self, job, blocker_pid, app_name, query_fragment):
        deadline = monotonic() + 8
        while monotonic() < deadline:
            if job.done():
                job.result()
                self.fail(
                    f"operation finished before observing lock wait on {query_fragment}"
                )
            rows = self._q(
                """
                SELECT pid, backend_xid::text, xact_start, query_start
                FROM pg_stat_activity
                WHERE datname = current_database()
                  AND usename = %s
                  AND application_name = %s
                  AND state = 'active'
                  AND wait_event_type = 'Lock'
                  AND pg_blocking_pids(pid) = ARRAY[%s]::integer[]
                  AND strpos(query, %s) > 0
                """,
                (self.login, app_name, blocker_pid, query_fragment),
            )
            if len(rows) == 1:
                return rows[0]
        self.fail(f"did not observe {app_name} waiting on {query_fragment}")

    def _staging_mark(self):
        [(mark,)] = self._q(
            "SELECT COALESCE(max(staging_seq), 0) FROM spine.event_staging "
            "WHERE tenant_id = %s",
            (T,),
        )
        return mark

    def _staged_after(self, mark):
        return self._q(
            "SELECT staging_seq, literal, card_id::text, created_at, payload "
            "FROM spine.event_staging "
            "WHERE tenant_id = %s AND staging_seq > %s "
            "ORDER BY staging_seq",
            (T, mark),
        )

    def _full_task_snapshot(self, task_id):
        return self._q(
            """
            SELECT t.xmin::text, t.opened_at, t.resolved_at, t.resolved_by,
                   t.resolved_reason, h.holding_id::text, h.xmin::text,
                   h.holder_ref, h.basis, h.assigned_at, h.ack_deadline,
                   h.acked_at, h.acked_by, h.ended_at, h.ended_reason,
                   h.from_holding::text
            FROM spine.restore_reach_tasks t
            LEFT JOIN spine.last_inch_holders h
              ON h.tenant_id = t.tenant_id AND h.task_id = t.task_id
            WHERE t.tenant_id = %s AND t.task_id = %s
            ORDER BY h.holding_id
            """,
            (T, task_id),
        )


# ── (1) Returning owner during a blocked handover ────────────────────────────

class Attack1a_ShieldRevokedDuringHandoverWait(_AttackCampus):
    def test_shield_role_revoked_during_wait_keeps_original_holding(self):
        self._seat(PRIMARY, "Attack Primary")
        self._seat(BACKUP, "Attack Backup")
        self.roster(ADMIN, PRIMARY, BACKUP)
        _, notice, (member,) = self.atk_people(("a",), owner=DESK_NODE, urgency="routine")
        self.end_and_sweep(self.sweep)
        first = self.owed(notice, ADMIN)[member]
        task = first["task_id"]
        [original] = self.holdings(task)
        self.assertEqual(original["holder_ref"], PRIMARY)

        self._grant_shield(PRIMARY, "shield_officer")
        self.assertIsNone(self.owed(notice, ADMIN)[member]["held_by"])
        before = self._full_task_snapshot(task)
        blocker = self.gate.info.backend_pid
        with (
            self.assertNoLogs("packages.spine.notify.owed", "WARNING"),
            ThreadPoolExecutor(max_workers=1) as pool,
        ):
            with self.gate.transaction():
                locked = self.gate.execute(
                    "SELECT holding_id::text FROM spine.last_inch_holders "
                    "WHERE tenant_id = %s AND task_id = %s AND ended_at IS NULL "
                    "FOR NO KEY UPDATE",
                    (T, task),
                ).fetchall()
                self.assertEqual(locked, [(original["holding_id"],)])
                job = pool.submit(worker._sweep, self.sweep, tenant_id=T, now=campus.NOW)
                wait = self._wait_blocked(
                    job, blocker, "atk4024-sweep", "spine.last_inch_holders"
                )
                self._revoke_shield(PRIMARY, "shield_officer")
                self.assertEqual(self.owed(notice, ADMIN)[member]["held_by"], PRIMARY)
            job.result(timeout=25)

        self.assertIs(self.sweep.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(self._full_task_snapshot(task), before)
        self.assertEqual(
            self._q("SELECT pg_xact_status(%s::xid8)", (wait[1],)),
            [("aborted",)],
        )
        self.assertEqual(self.owed(notice, ADMIN)[member]["held_by"], PRIMARY)


class Attack1b_DeactivatedAndShieldedSeatReactivated(_AttackCampus):
    def test_deactivated_and_shielded_seat_reactivated_still_hands_over(self):
        self._seat(PRIMARY, "Attack Primary Two")
        self._seat(BACKUP, "Attack Backup Two")
        self.roster(ADMIN, PRIMARY, BACKUP)
        _, notice, (member,) = self.atk_people(("b",), owner=DESK_NODE, urgency="routine")
        self.end_and_sweep(self.sweep)
        first = self.owed(notice, ADMIN)[member]
        task = first["task_id"]
        [original] = self.holdings(task)
        self.assertEqual(original["holder_ref"], PRIMARY)

        self._set_active(PRIMARY, False)
        self._grant_shield(PRIMARY, "shield_backup")
        blocker = self.gate.info.backend_pid
        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.gate.transaction():
                self.gate.execute(
                    "SELECT 1 FROM spine.last_inch_holders "
                    "WHERE tenant_id = %s AND task_id = %s AND ended_at IS NULL "
                    "FOR NO KEY UPDATE",
                    (T, task),
                ).fetchall()
                job = pool.submit(worker._sweep, self.sweep, tenant_id=T, now=campus.NOW)
                self._wait_blocked(
                    job, blocker, "atk4024-sweep", "spine.last_inch_holders"
                )
                self._set_active(PRIMARY, True)
                sample = self._now()
            job.result(timeout=25)
        upper = self._now()
        old, live = self.holdings(task)
        self.assertEqual(old["ended_reason"], "holder_left")
        self.assertEqual(live["holder_ref"], BACKUP)
        self.assertEqual(live["basis"], "on_call_backup")
        self.assertTrue(sample <= old["ended_at"] == live["assigned_at"] <= upper)


class Attack1c_TwoTasksSameNoticeReturningOwner(_AttackCampus):
    def test_two_tasks_on_same_notice_returning_owner_keeps_both(self):
        self._seat(PRIMARY, "Attack Primary Three")
        self._seat(BACKUP, "Attack Backup Three")
        self.roster(ADMIN, PRIMARY, BACKUP)
        _, notice, (m1, m2) = self.atk_people(("c", "d"), owner=DESK_NODE, urgency="routine")
        self.end_and_sweep(self.sweep)
        owed_map = self.owed(notice, ADMIN)
        tasks = sorted(
            [owed_map[m1]["task_id"], owed_map[m2]["task_id"]],
            key=lambda tid: (
                self._q(
                    "SELECT opened_at FROM spine.restore_reach_tasks "
                    "WHERE tenant_id = %s AND task_id = %s",
                    (T, tid),
                )[0][0],
                tid,
            ),
        )
        t1, t2 = tasks
        before1 = self._full_task_snapshot(t1)
        before2 = self._full_task_snapshot(t2)
        self._set_active(PRIMARY, False)
        blocker = self.gate.info.backend_pid
        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.gate.transaction():
                self.gate.execute(
                    "SELECT 1 FROM spine.last_inch_holders "
                    "WHERE tenant_id = %s AND task_id = %s AND ended_at IS NULL "
                    "FOR NO KEY UPDATE",
                    (T, t1),
                ).fetchall()
                job = pool.submit(worker._sweep, self.sweep, tenant_id=T, now=campus.NOW)
                self._wait_blocked(
                    job, blocker, "atk4024-sweep", "spine.last_inch_holders"
                )
                self._set_active(PRIMARY, True)
            job.result(timeout=25)
        self.assertEqual(self._full_task_snapshot(t1), before1)
        self.assertEqual(self._full_task_snapshot(t2), before2)


# ── (2) Replacement disappearing or superseded during wait ───────────────────

class Attack2a_NoneSeatCandidateBecomesShield(_AttackCampus):
    def test_none_seat_candidate_becomes_shield_during_wait_stays_vacant(self):
        # Approve and stage the dispatching notice BEFORE disabling approvers.
        card, notice, (member,) = self.atk_people(("a",), owner=DESK_NODE, urgency="routine")
        for (seat,) in self._q(
            "SELECT handle FROM spine.operator_roles WHERE tenant_id = %s "
            "AND zone IS NULL AND role IN ('on_call', 'approver')",
            (T,),
        ):
            self.leave(seat)
        self.end_and_sweep(self.sweep)
        first = self.owed(notice, DESK)[member]
        task = first["task_id"]
        [original] = self.holdings(task)
        self.assertEqual((original["holder_ref"], original["basis"]), (None, "none"))

        self._seat(ASSIGNEE, "Attack Assignee")
        r = self.client(DESK).post(
            f"/api/console/cards/{card}/assign",
            json={"assignee_ref": ASSIGNEE, "ack_minutes": 30},
        )
        self.assertEqual(r.status_code, 200, r.text)
        before = self._full_task_snapshot(task)
        blocker = self.gate.info.backend_pid
        with (
            self.assertNoLogs("packages.spine.notify.owed", "WARNING"),
            ThreadPoolExecutor(max_workers=1) as pool,
        ):
            with self.gate.transaction():
                self.gate.execute(
                    "SELECT 1 FROM spine.last_inch_holders "
                    "WHERE tenant_id = %s AND task_id = %s AND ended_at IS NULL "
                    "FOR NO KEY UPDATE",
                    (T, task),
                ).fetchall()
                job = pool.submit(worker._sweep, self.sweep, tenant_id=T, now=campus.NOW)
                wait = self._wait_blocked(
                    job, blocker, "atk4024-sweep", "spine.last_inch_holders"
                )
                self._grant_shield(ASSIGNEE, "shield_officer")
            job.result(timeout=25)
        self.assertEqual(self._full_task_snapshot(task), before)
        self.assertEqual(
            self._q("SELECT pg_xact_status(%s::xid8)", (wait[1],)),
            [("aborted",)],
        )


class Attack2b_DepartedHolderAndBackupBothGone(_AttackCampus):
    def test_departed_holder_and_candidate_both_gone_transitions_to_none(self):
        self._seat(PRIMARY, "Attack Primary Gone")
        self._seat(BACKUP, "Attack Backup Gone")
        self.roster(ADMIN, PRIMARY, BACKUP)
        _, notice, (member,) = self.atk_people(("b",), owner=DESK_NODE, urgency="routine")
        self.end_and_sweep(self.sweep)
        task = self.owed(notice, DESK)[member]["task_id"]
        [original] = self.holdings(task)
        self.assertEqual(original["holder_ref"], PRIMARY)

        self.leave(PRIMARY)
        for (seat,) in self._q(
            "SELECT handle FROM spine.operator_roles WHERE tenant_id = %s "
            "AND zone IS NULL AND role IN ('on_call', 'approver')",
            (T,),
        ):
            self.leave(seat)

        blocker = self.gate.info.backend_pid
        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.gate.transaction():
                self.gate.execute(
                    "SELECT 1 FROM spine.last_inch_holders "
                    "WHERE tenant_id = %s AND task_id = %s AND ended_at IS NULL "
                    "FOR NO KEY UPDATE",
                    (T, task),
                ).fetchall()
                job = pool.submit(worker._sweep, self.sweep, tenant_id=T, now=campus.NOW)
                self._wait_blocked(
                    job, blocker, "atk4024-sweep", "spine.last_inch_holders"
                )
                self.leave(BACKUP)
                sample = self._now()
            job.result(timeout=25)
        upper = self._now()
        old, live = self.holdings(task)
        self.assertEqual(old["ended_reason"], "holder_left")
        self.assertEqual((live["holder_ref"], live["basis"]), (None, "none"))
        self.assertEqual(live["from_holding"], old["holding_id"])
        self.assertTrue(sample <= old["ended_at"] == live["assigned_at"] <= upper)


class Attack2c_HigherPriorityAssigneeDuringWait(_AttackCampus):
    def test_higher_priority_card_assignee_replaces_backup_during_wait(self):
        self._seat(PRIMARY, "Attack Primary Three")
        self._seat(BACKUP, "Attack Backup Three")
        self._seat(ASSIGNEE, "Attack Assignee Three")
        self.roster(ADMIN, PRIMARY, BACKUP)
        card, notice, (member,) = self.atk_people(("c",), owner=DESK_NODE, urgency="routine")
        self.end_and_sweep(self.sweep)
        task = self.owed(notice, DESK)[member]["task_id"]
        self.leave(PRIMARY)
        blocker = self.gate.info.backend_pid
        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.gate.transaction():
                self.gate.execute(
                    "SELECT 1 FROM spine.last_inch_holders "
                    "WHERE tenant_id = %s AND task_id = %s AND ended_at IS NULL "
                    "FOR NO KEY UPDATE",
                    (T, task),
                ).fetchall()
                job = pool.submit(worker._sweep, self.sweep, tenant_id=T, now=campus.NOW)
                self._wait_blocked(
                    job, blocker, "atk4024-sweep", "spine.last_inch_holders"
                )
                r = self.client(DESK).post(
                    f"/api/console/cards/{card}/assign",
                    json={"assignee_ref": ASSIGNEE, "ack_minutes": 30},
                )
                self.assertEqual(r.status_code, 200, r.text)
                sample = self._now()
            job.result(timeout=25)
        upper = self._now()
        old, live = self.holdings(task)
        self.assertEqual(live["holder_ref"], ASSIGNEE)
        self.assertEqual(live["basis"], "card_assignee")
        self.assertTrue(sample <= old["ended_at"] == live["assigned_at"] <= upper)


# ── (3) Deadline ceilings, future opening, and no unauthorized page ──────────

class Attack3a_FutureOpeningMultipleTransfersCeilingAndNoPage(_AttackCampus):
    def test_earlier_inherited_deadline_preserved_across_future_opening_transfers_without_new_page(self):
        self._seat(PRIMARY, "Attack Deadline Primary")
        self._seat(BACKUP, "Attack Deadline Backup")
        self._seat(RELIEF, "Attack Deadline Relief")
        self.roster(ADMIN, PRIMARY, BACKUP)
        card, notice, (member,) = self.atk_people(("a",), owner=DESK_NODE, urgency="routine")
        self.plant(DESK_NODE, POLICY_NODE, {"routine": 10}, n=1)
        self.assertEqual(worker._expire(self.sweep, tenant_id=T).get("dispatch_expired"), 1)

        with self.sweep.transaction():
            task, opened = self.sweep.execute(
                "INSERT INTO spine.restore_reach_tasks "
                "  (tenant_id, notice_id, member_ref, reason, high_need, opened_at) "
                "VALUES (%s, %s, %s, 'dispatch_expired', false, "
                "        clock_timestamp() + interval '2 days') "
                "RETURNING task_id::text, opened_at",
                (T, notice, member),
            ).fetchone()
            due1 = opened + timedelta(minutes=10)
            self.sweep.execute(
                "INSERT INTO spine.last_inch_holders "
                "  (tenant_id, task_id, holder_ref, basis, assigned_at, "
                "   ack_window_minutes, window_source, window_policy, ack_deadline) "
                "VALUES (%s, %s, %s, 'on_call_contact', %s, 10, 'policy', %s, %s)",
                (T, task, PRIMARY, opened, POLICY_NODE, due1),
            )
            seal = {
                "task_id": task,
                "notice_id": notice,
                "member_ref": member,
                "reason": "dispatch_expired",
                "high_need": False,
                "holder": PRIMARY,
                "basis": "on_call_contact",
                "ack_window_minutes": 10,
                "ack_deadline": due1.isoformat(),
                "_actor": {"type": "system_job", "ref": "notify.restore_reach"},
            }
            self.sweep.execute(
                "INSERT INTO spine.event_staging "
                "  (tenant_id, card_id, literal, payload, created_at) "
                "VALUES (%s, %s, 'restore_reach.opened', %s, %s)",
                (T, card, json.dumps(seal), opened),
            )

        self.leave(PRIMARY)
        pages_before = self._q(
            "SELECT count(*) FROM spine.pages WHERE tenant_id = %s", (T,)
        )[0][0]
        self.beat(self.sweep)
        h_by_id = {h["holding_id"]: h for h in self.holdings(task)}
        self.assertEqual(len(h_by_id), 2)
        live1 = [h for h in h_by_id.values() if h["ended_at"] is None][0]
        self.assertEqual(live1["holder_ref"], BACKUP)
        self.assertEqual(live1["ack_deadline"], live1["assigned_at"])
        self.assertLess(live1["ack_deadline"], opened)

        self.plant(DESK_NODE, POLICY_NODE, {"routine": 240}, ratified="2026-08-06", n=2)
        self.roster(ADMIN, RELIEF, primary_phone=PAGER_RELIEF)
        self.leave(BACKUP)
        self.beat(self.sweep)
        paging.sweep_pages(
            self.sweep, tenant_id=T, now=campus.NOW, window_at=campus._daytime
        )

        h_by_id = {h["holding_id"]: h for h in self.holdings(task)}
        self.assertEqual(len(h_by_id), 3)
        h2 = h_by_id[live1["holding_id"]]
        live2 = [h for h in h_by_id.values() if h["ended_at"] is None][0]
        self.assertEqual(live2["holder_ref"], RELIEF)
        self.assertEqual(live2["from_holding"], h2["holding_id"])
        self.assertEqual(h2["ended_at"], live2["assigned_at"])
        self.assertEqual(live2["ack_deadline"], live1["ack_deadline"])
        self.assertLessEqual(live2["ack_deadline"], live2["assigned_at"])
        self.assertLessEqual(
            live2["ack_deadline"],
            live2["assigned_at"] + timedelta(minutes=live2["ack_window_minutes"]),
        )
        pages_after = self._q(
            "SELECT p.subject_kind, p.subject_id::text, e.dedup_key "
            "FROM spine.pages p "
            "LEFT JOIN spine.harm_risk_episodes e "
            "  ON e.tenant_id = p.tenant_id AND e.episode_id = p.subject_id "
            "WHERE p.tenant_id = %s "
            "  AND NOT (p.subject_kind = 'harm_risk_notify' "
            "           AND e.dedup_key = 'waiting:ahead')",
            (T,),
        )
        self.assertEqual(len(pages_after), pages_before, pages_after)


class Attack3b_FirstHoldingFutureOpeningImmediate(_AttackCampus):
    def test_first_holding_written_by_hold_unheld_when_opening_in_future_is_immediate(self):
        self._seat(PRIMARY, "Attack First Hold Primary")
        self.roster(ADMIN, PRIMARY)
        _, notice, (member,) = self.atk_people(("b",), owner=DESK_NODE, urgency="routine")
        self.plant(DESK_NODE, POLICY_NODE, {"routine": 30}, ratified="2026-08-07", n=3)
        self.assertEqual(worker._expire(self.sweep, tenant_id=T).get("dispatch_expired"), 1)
        with self.sweep.transaction():
            task, opened = self.sweep.execute(
                "INSERT INTO spine.restore_reach_tasks "
                "  (tenant_id, notice_id, member_ref, reason, high_need, opened_at) "
                "VALUES (%s, %s, %s, 'dispatch_expired', false, "
                "        clock_timestamp() + interval '1 day') "
                "RETURNING task_id::text, opened_at",
                (T, notice, member),
            ).fetchone()
        self.assertEqual(self.holdings(task), [])
        owed.hold_unheld(self.sweep, tenant_id=T, notice_id=notice)
        [live] = self.holdings(task)
        self.assertEqual(live["holder_ref"], PRIMARY)
        self.assertEqual(live["ack_deadline"], live["assigned_at"])
        self.assertLess(live["ack_deadline"], opened)


class Attack3c_NormalDeadlinesPreservedAndTightened(_AttackCampus):
    def test_normal_deadlines_preserved_and_tightened_when_clock_at_or_after_opening(self):
        self._seat(PRIMARY, "Attack Normal Primary")
        self._seat(BACKUP, "Attack Normal Backup")
        self._seat(RELIEF, "Attack Normal Relief")
        self.roster(ADMIN, PRIMARY, BACKUP)
        _, notice, (member,) = self.atk_people(("c",), owner=DESK_NODE, urgency="routine")
        self.plant(DESK_NODE, POLICY_NODE, {"routine": 60}, ratified="2026-08-08", n=4)
        self.end_and_sweep(self.sweep)
        first = self.owed(notice, ADMIN)[member]
        opened = campus._at(first["opened_at"])
        due_60 = opened + timedelta(minutes=60)
        self.assertEqual(campus._at(first["ack_due"]), due_60)

        self.plant(DESK_NODE, POLICY_NODE, {"routine": 240}, ratified="2026-08-09", n=5)
        self.leave(PRIMARY)
        self.beat(self.sweep)
        second = self.owed(notice, ADMIN)[member]
        self.assertEqual(second["held_by"], BACKUP)
        self.assertEqual(campus._at(second["ack_due"]), due_60)
        self.assertGreater(campus._at(second["ack_due"]), campus._at(second["held_since"]))

        self.plant(DESK_NODE, POLICY_NODE, {"routine": 15}, ratified="2026-08-10", n=6)
        self.roster(ADMIN, RELIEF, primary_phone=PAGER_RELIEF)
        self.leave(BACKUP)
        self.beat(self.sweep)
        third = self.owed(notice, ADMIN)[member]
        self.assertEqual(third["held_by"], RELIEF)
        self.assertEqual(campus._at(third["ack_due"]), opened + timedelta(minutes=15))


# ── (4) Real signed-in HTTP & service close refusal verbatim & isolation ─────

class Attack4a_FounderRefusalVerbatimAllThreeClocks(_AttackCampus):
    def test_exact_founder_refusal_unicode_via_http_and_service_for_all_three_clocks(self):
        self.assertIn("\u2019", FOUNDER_REFUSAL)
        self.assertNotIn("'", FOUNDER_REFUSAL)

        self._seat(PRIMARY, "Attack Refusal Primary")
        self._seat(BACKUP, "Attack Refusal Backup")
        self.roster(ADMIN, PRIMARY, BACKUP)
        _, notice, (m_open, m_assign, m_ack) = self.atk_people(
            ("open", "assign", "ack"), owner=DESK_NODE, urgency="routine"
        )
        self.assertEqual(worker._expire(self.sweep, tenant_id=T).get("dispatch_expired"), 1)

        with self.sweep.transaction():
            t_open, _ = self.sweep.execute(
                "INSERT INTO spine.restore_reach_tasks "
                "  (tenant_id, notice_id, member_ref, reason, high_need, opened_at) "
                "VALUES (%s, %s, %s, 'dispatch_expired', false, "
                "        clock_timestamp() + interval '1 day') "
                "RETURNING task_id::text, opened_at",
                (T, notice, m_open),
            ).fetchone()
            t_assign, opened_a = self.sweep.execute(
                "INSERT INTO spine.restore_reach_tasks "
                "  (tenant_id, notice_id, member_ref, reason, high_need) "
                "VALUES (%s, %s, %s, 'dispatch_expired', false) "
                "RETURNING task_id::text, opened_at",
                (T, notice, m_assign),
            ).fetchone()
            self.sweep.execute(
                "INSERT INTO spine.last_inch_holders "
                "  (tenant_id, task_id, holder_ref, basis, assigned_at, "
                "   ack_window_minutes, window_source, ack_deadline) "
                "VALUES (%s, %s, %s, 'on_call_contact', "
                "        clock_timestamp() + interval '1 day', "
                "        60, 'ungoverned', %s + interval '60 minutes')",
                (T, t_assign, PRIMARY, opened_a),
            )
            t_ack, opened_k = self.sweep.execute(
                "INSERT INTO spine.restore_reach_tasks "
                "  (tenant_id, notice_id, member_ref, reason, high_need) "
                "VALUES (%s, %s, %s, 'dispatch_expired', false) "
                "RETURNING task_id::text, opened_at",
                (T, notice, m_ack),
            ).fetchone()
            self.sweep.execute(
                "INSERT INTO spine.last_inch_holders "
                "  (tenant_id, task_id, holder_ref, basis, assigned_at, "
                "   ack_window_minutes, window_source, ack_deadline, "
                "   acked_at, acked_by) "
                "VALUES (%s, %s, %s, 'on_call_contact', %s, 60, 'ungoverned', "
                "        %s + interval '60 minutes', "
                "        clock_timestamp() + interval '1 day', %s)",
                (T, t_ack, PRIMARY, opened_k, opened_k, PRIMARY),
            )

        client = self.client(PRIMARY)
        for label, tid in (("opened_at", t_open), ("assigned_at", t_assign), ("acked_at", t_ack)):
            before = self._full_task_snapshot(tid)
            mark = self._staging_mark()
            resp = client.post(
                f"/api/console/escalations/{tid}/resolve",
                json={"reason": f"Attempted walk for {label}"},
                follow_redirects=False,
            )
            self.assertEqual(resp.status_code, 409, (label, resp.text))
            pairs = json.loads(resp.content, object_pairs_hook=list)
            self.assertEqual(pairs, [("detail", FOUNDER_REFUSAL)], label)
            self.assertEqual(self._full_task_snapshot(tid), before, label)
            self.assertEqual(self._staged_after(mark), [], label)

            with self.assertRaises(ValueError) as ctx:
                restore_reach.resolve_restore_reach_task(
                    self.sweep,
                    tenant_id=T,
                    task_id=tid,
                    resolver_ref=PRIMARY,
                    reason=f"Direct service attempt for {label}",
                )
            self.assertEqual(str(ctx.exception), FOUNDER_REFUSAL, label)
            self.assertEqual(self._full_task_snapshot(tid), before, label)
            self.assertEqual(self._staged_after(mark), [], label)


class Attack4b_NonConflictRefusalsUnaffected(_AttackCampus):
    def test_non_conflict_refusals_unaffected_including_shield_and_already_closed(self):
        self._seat(PRIMARY, "Attack NonConflict Primary")
        self._seat(SHIELD, "Attack NonConflict Shield")
        self._grant_shield(SHIELD, "shield_officer")
        self.roster(ADMIN, PRIMARY)
        _, notice, (m_ok, m_future) = self.atk_people(
            ("ok", "future"), owner=DESK_NODE, urgency="routine"
        )
        self.end_and_sweep(self.sweep)
        owed_map = self.owed(notice, PRIMARY)
        t_ok = owed_map[m_ok]["task_id"]
        t_future = owed_map[m_future]["task_id"]

        self._q(
            "UPDATE spine.last_inch_holders "
            "SET acked_by = holder_ref, acked_at = clock_timestamp() + interval '1 day' "
            "WHERE tenant_id = %s AND task_id = %s AND ended_at IS NULL",
            (T, t_future),
        )

        anon = self.TestClient(self.app)
        self.addCleanup(anon.close)
        r401 = anon.post(
            f"/api/console/escalations/{t_ok}/resolve",
            json={"reason": "Reached"},
            follow_redirects=False,
        )
        self.assertEqual(r401.status_code, 401)

        r403 = self.client(SHIELD).post(
            f"/api/console/escalations/{t_future}/resolve",
            json={"reason": "Reached"},
            follow_redirects=False,
        )
        self.assertEqual(r403.status_code, 403)
        self.assertNotIn(FOUNDER_REFUSAL, r403.text)
        self.assertIn(SHIELD_SEAT_MESSAGE, r403.text)

        r422_blank = self.client(PRIMARY).post(
            f"/api/console/escalations/{t_ok}/resolve",
            json={"reason": "   "},
            follow_redirects=False,
        )
        self.assertEqual(r422_blank.status_code, 422)

        r422_extra = self.client(PRIMARY).post(
            f"/api/console/escalations/{t_ok}/resolve",
            json={"reason": "Reached", "resolver_ref": PRIMARY},
            follow_redirects=False,
        )
        self.assertEqual(r422_extra.status_code, 422)

        r404 = self.client(PRIMARY).post(
            f"/api/console/escalations/{uuid.uuid4()}/resolve",
            json={"reason": "Reached"},
            follow_redirects=False,
        )
        self.assertEqual(r404.status_code, 404)
        self.assertNotEqual(r404.json()["detail"], FOUNDER_REFUSAL)

        r200 = self.client(PRIMARY).post(
            f"/api/console/escalations/{t_ok}/resolve",
            json={"reason": "Reached by phone"},
            follow_redirects=False,
        )
        self.assertEqual(r200.status_code, 200, r200.text)
        r409_dup = self.client(PRIMARY).post(
            f"/api/console/escalations/{t_ok}/resolve",
            json={"reason": "Second attempt"},
            follow_redirects=False,
        )
        self.assertEqual(r409_dup.status_code, 409)
        self.assertNotEqual(r409_dup.json()["detail"], FOUNDER_REFUSAL)
        self.assertIn("was already closed at", r409_dup.json()["detail"])

        # Already-closed task whose resolved_at lies in the future must still
        # return the already-closed 409, NOT the Founder time-conflict string.
        with self.sweep.transaction():
            t_closed_future, = self.sweep.execute(
                "INSERT INTO spine.restore_reach_tasks "
                "  (tenant_id, notice_id, member_ref, reason, high_need, "
                "   opened_at, resolved_at, resolved_by, resolved_reason) "
                "VALUES (%s, %s, %s, 'dispatch_expired', false, "
                "        clock_timestamp() + interval '1 day', "
                "        clock_timestamp() + interval '2 days', %s, 'Earlier walk') "
                "RETURNING task_id::text",
                (T, notice, "atk4024-closed-future@example.edu", PRIMARY),
            ).fetchone()
        r409_closed_future = self.client(PRIMARY).post(
            f"/api/console/escalations/{t_closed_future}/resolve",
            json={"reason": "Duplicate on future-closed task"},
            follow_redirects=False,
        )
        self.assertEqual(r409_closed_future.status_code, 409)
        self.assertNotEqual(r409_closed_future.json()["detail"], FOUNDER_REFUSAL)
        self.assertIn("was already closed at", r409_closed_future.json()["detail"])


# ── (5) Concurrent close vs personal ack committed before lock release ───────

class Attack5a_CloseWaitsOnTaskWhileHolderCommitsAck(_AttackCampus):
    def test_close_waiting_on_task_lock_refuses_live_ack_committed_before_lock_release(self):
        self._seat(PRIMARY, "Attack Race Primary")
        self.roster(ADMIN, PRIMARY)
        _, notice, (member,) = self.atk_people(("a",), owner=DESK_NODE, urgency="routine")
        self.end_and_sweep(self.sweep)
        first = self.owed(notice, PRIMARY)[member]
        task = first["task_id"]
        holding_id = first["holding_id"]
        client = self.client(PRIMARY)
        mark = self._staging_mark()
        blocker = self.gate.info.backend_pid

        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.gate.transaction():
                locked = self.gate.execute(
                    "SELECT 1 FROM spine.restore_reach_tasks "
                    "WHERE tenant_id = %s AND task_id = %s AND resolved_at IS NULL "
                    "FOR SHARE",
                    (T, task),
                ).fetchone()
                self.assertEqual(locked, (1,))
                close_job = pool.submit(
                    client.post,
                    f"/api/console/escalations/{task}/resolve",
                    json={"reason": "Closed during concurrent ack"},
                    follow_redirects=False,
                )
                self._wait_blocked(
                    close_job, blocker, "atk4024-console", "spine.restore_reach_tasks"
                )
                [(acked_at,)] = self.gate.execute(
                    "UPDATE spine.last_inch_holders "
                    "SET acked_by = holder_ref, "
                    "    acked_at = clock_timestamp() + interval '1 day' "
                    "WHERE tenant_id = %s AND task_id = %s AND holding_id = %s "
                    "  AND ended_at IS NULL AND acked_at IS NULL "
                    "RETURNING acked_at",
                    (T, task, holding_id),
                ).fetchall()
            reply = close_job.result(timeout=25)

        [(resolved_at, resolved_by)] = self._q(
            "SELECT resolved_at, resolved_by FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            (T, task),
        )
        self.assertEqual(
            reply.status_code,
            409,
            f"Close committed resolved_at={resolved_at} earlier than already-"
            f"committed live acked_at={acked_at}: body={reply.text}",
        )
        self.assertEqual(reply.json(), {"detail": FOUNDER_REFUSAL})
        self.assertIsNone(resolved_at)
        self.assertIsNone(resolved_by)
        self.assertEqual(self._staged_after(mark), [])


class Attack5b_CloseWaitsOnTaskWhileThirdConnCommitsAck(_AttackCampus):
    def test_close_waiting_on_task_lock_refuses_third_conn_ack_committed_before_release(self):
        self._seat(PRIMARY, "Attack Race Third")
        self.roster(ADMIN, PRIMARY)
        _, notice, (member,) = self.atk_people(("b",), owner=DESK_NODE, urgency="routine")
        self.end_and_sweep(self.sweep)
        first = self.owed(notice, PRIMARY)[member]
        task = first["task_id"]
        holding_id = first["holding_id"]
        ack_conn = self._app("atk4024-ack")
        ack_conn.execute("SET lock_timeout = '15s'")
        client = self.client(PRIMARY)
        mark = self._staging_mark()
        blocker = self.gate.info.backend_pid

        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.gate.transaction():
                self.gate.execute(
                    "SELECT 1 FROM spine.restore_reach_tasks "
                    "WHERE tenant_id = %s AND task_id = %s AND resolved_at IS NULL "
                    "FOR NO KEY UPDATE",
                    (T, task),
                ).fetchone()
                close_job = pool.submit(
                    client.post,
                    f"/api/console/escalations/{task}/resolve",
                    json={"reason": "Closed while third conn acked"},
                    follow_redirects=False,
                )
                self._wait_blocked(
                    close_job, blocker, "atk4024-console", "spine.restore_reach_tasks"
                )
                [(acked_at,)] = ack_conn.execute(
                    "UPDATE spine.last_inch_holders "
                    "SET acked_by = holder_ref, "
                    "    acked_at = clock_timestamp() + interval '1 day' "
                    "WHERE tenant_id = %s AND task_id = %s AND holding_id = %s "
                    "  AND ended_at IS NULL AND acked_at IS NULL "
                    "RETURNING acked_at",
                    (T, task, holding_id),
                ).fetchall()
            reply = close_job.result(timeout=25)

        [(resolved_at,)] = self._q(
            "SELECT resolved_at FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            (T, task),
        )
        self.assertEqual(
            reply.status_code,
            409,
            f"Close committed resolved_at={resolved_at} earlier than committed "
            f"live acked_at={acked_at}: body={reply.text}",
        )
        self.assertEqual(reply.json(), {"detail": FOUNDER_REFUSAL})
        self.assertIsNone(resolved_at)
        self.assertEqual(self._staged_after(mark), [])


class Attack5c_CompetingCloseDifferentSeats(_AttackCampus):
    def test_concurrent_close_by_two_different_seats_yields_one_200_and_one_409(self):
        self._seat(PRIMARY, "Attack Compete Seat One")
        self._seat(BACKUP, "Attack Compete Seat Two")
        self.roster(ADMIN, PRIMARY, BACKUP)
        _, notice, (member,) = self.atk_people(("c",), owner=DESK_NODE, urgency="routine")
        self.end_and_sweep(self.sweep)
        task = self.owed(notice, PRIMARY)[member]["task_id"]
        c1 = self.client(PRIMARY)
        c2 = self.client(BACKUP)
        blocker = self.gate.info.backend_pid
        with ThreadPoolExecutor(max_workers=2) as pool:
            with self.gate.transaction():
                self.gate.execute(
                    "SELECT 1 FROM spine.restore_reach_tasks "
                    "WHERE tenant_id = %s AND task_id = %s AND resolved_at IS NULL "
                    "FOR NO KEY UPDATE",
                    (T, task),
                ).fetchone()
                j1 = pool.submit(
                    c1.post,
                    f"/api/console/escalations/{task}/resolve",
                    json={"reason": "Reached by primary"},
                    follow_redirects=False,
                )
                w1 = self._wait_blocked(
                    j1, blocker, "atk4024-console", "spine.restore_reach_tasks"
                )
                j2 = pool.submit(
                    c2.post,
                    f"/api/console/escalations/{task}/resolve",
                    json={"reason": "Reached by backup"},
                    follow_redirects=False,
                )
                self._wait_blocked(j2, w1[0], "atk4024-console", "spine.notices")
            r1 = j1.result(timeout=25)
            r2 = j2.result(timeout=25)
        self.assertEqual((r1.status_code, r2.status_code), (200, 409))
        self.assertEqual(r1.json()["resolved_by"], PRIMARY)
        self.assertNotEqual(r2.json()["detail"], FOUNDER_REFUSAL)
        self.assertIn("was already closed at", r2.json()["detail"])
        self.assertIn(PRIMARY, r2.json()["detail"])


# ── (6) Personal ack vs handover & prior holders' historical clocks ──────────

class Attack6a_PersonalAckDuringHandoverWait(_AttackCampus):
    def test_concurrent_personal_ack_committed_during_handover_holding_wait(self):
        self._seat(PRIMARY, "Attack AckHandover Primary")
        self._seat(BACKUP, "Attack AckHandover Backup")
        self.roster(ADMIN, PRIMARY, BACKUP)
        _, notice, (member,) = self.atk_people(("a",), owner=DESK_NODE, urgency="routine")
        self.end_and_sweep(self.sweep)
        first = self.owed(notice, ADMIN)[member]
        task = first["task_id"]
        [original] = self.holdings(task)
        self.assertEqual(original["holder_ref"], PRIMARY)

        self.leave(PRIMARY)
        blocker = self.gate.info.backend_pid
        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.gate.transaction():
                [(acked_at,)] = self.gate.execute(
                    "UPDATE spine.last_inch_holders "
                    "SET acked_by = holder_ref, acked_at = clock_timestamp() "
                    "WHERE tenant_id = %s AND task_id = %s AND holding_id = %s "
                    "  AND ended_at IS NULL AND acked_at IS NULL "
                    "RETURNING acked_at",
                    (T, task, original["holding_id"]),
                ).fetchall()
                job = pool.submit(worker._sweep, self.sweep, tenant_id=T, now=campus.NOW)
                self._wait_blocked(
                    job, blocker, "atk4024-sweep", "spine.last_inch_holders"
                )
                sample = self._now()
            job.result(timeout=25)
        upper = self._now()
        old, live = self.holdings(task)
        self.assertEqual(old["ended_reason"], "holder_left")
        self.assertEqual(live["holder_ref"], BACKUP)
        self.assertEqual(live["from_holding"], old["holding_id"])
        self.assertTrue(
            acked_at <= sample <= old["ended_at"] == live["assigned_at"] <= upper
        )
        ack_rows = self._q(
            "SELECT holding_id::text, acked_at, acked_by FROM spine.last_inch_holders "
            "WHERE tenant_id = %s AND task_id = %s ORDER BY assigned_at, holding_id",
            (T, task),
        )
        by_id = {hid: (at, by) for hid, at, by in ack_rows}
        self.assertEqual(by_id[old["holding_id"]], (acked_at, PRIMARY))
        self.assertEqual(by_id[live["holding_id"]], (None, None))


class Attack6b_PriorHolderFutureAckAndAssignDoNotBlockClose(_AttackCampus):
    def test_prior_holder_future_acked_at_and_assigned_at_do_not_block_live_close(self):
        self._seat(PRIMARY, "Attack Prior Primary")
        self._seat(BACKUP, "Attack Prior Backup")
        self.roster(ADMIN, PRIMARY, BACKUP)
        _, notice, (m_unacked, m_acked) = self.atk_people(
            ("unacked", "acked"), owner=DESK_NODE, urgency="routine"
        )
        self.end_and_sweep(self.sweep)
        owed_map = self.owed(notice, BACKUP)
        for member, ack_live in ((m_unacked, False), (m_acked, True)):
            task = owed_map[member]["task_id"]
            [h1] = self.holdings(task)
            self._q(
                "UPDATE spine.last_inch_holders "
                "SET acked_by = holder_ref, "
                "    acked_at = clock_timestamp() + interval '2 days' "
                "WHERE tenant_id = %s AND task_id = %s AND holding_id = %s",
                (T, task, h1["holding_id"]),
            )
            self._q(
                "UPDATE spine.last_inch_holders "
                "SET ended_at = clock_timestamp() + interval '1 day', "
                "    ended_reason = 'holder_left' "
                "WHERE tenant_id = %s AND task_id = %s AND holding_id = %s",
                (T, task, h1["holding_id"]),
            )
            with self.sweep.transaction():
                [(h2_id,)] = self.sweep.execute(
                    "INSERT INTO spine.last_inch_holders "
                    "  (tenant_id, task_id, holder_ref, basis, assigned_at, "
                    "   ack_window_minutes, window_source, ack_deadline, from_holding) "
                    "SELECT tenant_id, task_id, %s, 'on_call_backup', clock_timestamp(), "
                    "       ack_window_minutes, window_source, ack_deadline, holding_id "
                    "FROM spine.last_inch_holders "
                    "WHERE tenant_id = %s AND task_id = %s AND holding_id = %s "
                    "RETURNING holding_id::text",
                    (BACKUP, T, task, h1["holding_id"]),
                ).fetchall()
                if ack_live:
                    self.sweep.execute(
                        "UPDATE spine.last_inch_holders "
                        "SET acked_by = holder_ref, acked_at = clock_timestamp() "
                        "WHERE tenant_id = %s AND task_id = %s AND holding_id = %s",
                        (T, task, h2_id),
                    )
            resp = self.client(BACKUP).post(
                f"/api/console/escalations/{task}/resolve",
                json={"reason": "Reached by phone after prior clock skew"},
                follow_redirects=False,
            )
            self.assertEqual(resp.status_code, 200, resp.text)
            self.assertEqual(resp.json()["resolved_by"], BACKUP)


# ── (7) Competing resolutions, staging/fold chronology, RLS & proof export ───

class Attack7a_CloseBeforeHandoverNoticeLock(_AttackCampus):
    def test_concurrent_close_holding_notice_first_causes_handover_to_skip_closed_task(self):
        self._seat(PRIMARY, "Attack Compete Primary")
        self._seat(BACKUP, "Attack Compete Backup")
        self.roster(ADMIN, PRIMARY, BACKUP)
        _, notice, (member,) = self.atk_people(("a",), owner=DESK_NODE, urgency="routine")
        self.end_and_sweep(self.sweep)
        first = self.owed(notice, BACKUP)[member]
        task = first["task_id"]
        [original] = self.holdings(task)
        self.leave(PRIMARY)

        blocker = self.gate.info.backend_pid
        client = self.client(BACKUP)
        with ThreadPoolExecutor(max_workers=2) as pool:
            with self.gate.transaction():
                self.gate.execute(
                    "SELECT 1 FROM spine.restore_reach_tasks "
                    "WHERE tenant_id = %s AND task_id = %s AND resolved_at IS NULL "
                    "FOR NO KEY UPDATE",
                    (T, task),
                ).fetchone()
                close_job = pool.submit(
                    client.post,
                    f"/api/console/escalations/{task}/resolve",
                    json={"reason": "Closed before handover"},
                    follow_redirects=False,
                )
                close_wait = self._wait_blocked(
                    close_job, blocker, "atk4024-console", "spine.restore_reach_tasks"
                )
                sweep_job = pool.submit(
                    worker._sweep, self.sweep, tenant_id=T, now=campus.NOW
                )
                self._wait_blocked(
                    sweep_job, close_wait[0], "atk4024-sweep", "spine.notices"
                )
            close_resp = close_job.result(timeout=25)
            sweep_job.result(timeout=25)

        self.assertEqual(close_resp.status_code, 200, close_resp.text)
        self.assertEqual(self.holdings(task), [original])


class Attack7b_BlockedCloseStagingAndFoldChronology(_AttackCampus):
    def test_blocked_close_staging_and_folded_chain_chronology_against_open_read(self):
        self._seat(PRIMARY, "Attack Chrono Primary")
        self.roster(ADMIN, PRIMARY)
        card, notice, (member,) = self.atk_people(("b",), owner=DESK_NODE, urgency="routine")
        self.end_and_sweep(self.sweep)
        task = self.owed(notice, PRIMARY)[member]["task_id"]
        fold_staging(self.sweep, tenant_id=T)
        mark = self._staging_mark()

        blocker = self.gate.info.backend_pid
        closer = self.client(PRIMARY)
        reader = self.client(ADMIN)
        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.gate.transaction():
                self.gate.execute(
                    "SELECT 1 FROM spine.restore_reach_tasks "
                    "WHERE tenant_id = %s AND task_id = %s AND resolved_at IS NULL "
                    "FOR NO KEY UPDATE",
                    (T, task),
                ).fetchone()
                close_job = pool.submit(
                    closer.post,
                    f"/api/console/escalations/{task}/resolve",
                    json={"reason": "Reached after wait"},
                    follow_redirects=False,
                )
                self._wait_blocked(
                    close_job, blocker, "atk4024-console", "spine.restore_reach_tasks"
                )
                disp = reader.get(
                    f"/api/console/cards/{card}/late-disposition",
                    follow_redirects=False,
                )
                self.assertEqual(disp.status_code, 200)
                [fact] = disp.json()["last_inch"]
                self.assertEqual(fact["evidence"], "open")
                open_read_done = self._now()
            close_resp = close_job.result(timeout=25)

        self.assertEqual(close_resp.status_code, 200, close_resp.text)
        resolved_at = campus._at(close_resp.json()["resolved_at"])
        self.assertGreaterEqual(resolved_at, open_read_done)

        staged = self._staged_after(mark)
        by_key = {}
        for sseq, lit, _cid, cat, payload in staged:
            if lit == "restore_reach.resolved":
                by_key["resolved"] = (sseq, cat)
            elif lit == "access.member_view" and payload.get("scope") == "console.late_disposition":
                by_key["open_read"] = (sseq, cat)
        self.assertIn("resolved", by_key)
        self.assertIn("open_read", by_key)

        fold_staging(self.sweep, tenant_id=T)
        folded = self._q(
            "SELECT seq, literal, payload->>'scope' FROM spine.events "
            "WHERE tenant_id = %s AND literal IN ('restore_reach.resolved', 'access.member_view') "
            "ORDER BY seq",
            (T,),
        )
        open_seq = [
            seq for seq, lit, scope in folded
            if lit == "access.member_view" and scope == "console.late_disposition"
        ][-1]
        resolved_seq = [
            seq for seq, lit, _ in folded if lit == "restore_reach.resolved"
        ][-1]
        self.assertGreater(
            resolved_seq,
            open_seq,
            f"Folded chain inverted open read (seq={open_seq}, staged_at={by_key['open_read'][1]}) "
            f"after restore_reach.resolved (seq={resolved_seq}, staged_at={by_key['resolved'][1]}, "
            f"resolved_at={resolved_at})",
        )


class Attack7c_CrossTenantRlsAndProofExportGreen(_AttackCampus):
    def test_cross_tenant_rls_isolation_and_proof_export_green_after_handover_and_close(self):
        self._seat(PRIMARY, "Attack Export Primary")
        self._seat(BACKUP, "Attack Export Backup")
        self.roster(ADMIN, PRIMARY, BACKUP)
        card, notice, (member,) = self.atk_people(("c",), owner=DESK_NODE, urgency="routine")
        self.end_and_sweep(self.sweep)
        task = self.owed(notice, BACKUP)[member]["task_id"]

        self._q(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
            "VALUES (%s, 'other-fictional-atk4024', 'Other Fictional Campus', true) "
            "ON CONFLICT DO NOTHING",
            (OTHER_T,),
        )
        other_app = self._login(self._app_dsn(), autocommit=True)
        self.addCleanup(other_app.close)
        with other_app.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (OTHER_T,))
        with self.assertRaises(LookupError):
            restore_reach.resolve_restore_reach_task(
                other_app,
                tenant_id=OTHER_T,
                task_id=task,
                resolver_ref=BACKUP,
                reason="Cross tenant attempt",
            )
        owed.hold_unheld(other_app, tenant_id=OTHER_T)

        self.leave(PRIMARY)
        self.beat(self.sweep)
        resp = self.client(BACKUP).post(
            f"/api/console/escalations/{task}/resolve",
            json={"reason": "Reached by phone"},
            follow_redirects=False,
        )
        self.assertEqual(resp.status_code, 200, resp.text)

        fold_staging(self.sweep, tenant_id=T)
        with tempfile.TemporaryDirectory() as tsa_dir:
            local_tsa._generate_local_tsa(tsa_dir, name="Attack4024 TSA")
            sign = local_tsa_signer(tsa_dir)
            ca_pem = sign.pin
            checkpoint_card(self.sweep, tenant_id=T, card_id=card, sign=sign,
                            trusted_ca_pem=ca_pem)
            checkpoint_tenant(self.sweep, tenant_id=T, sign=sign,
                              trusted_ca_pem=ca_pem)
            bundle = export_card(self.sweep, tenant_id=T, card_id=card)
            export_path = os.path.join(tsa_dir, "export.json")
            write_export(export_path, bundle)
            verdict = verify_export(read_export(export_path), trusted_ca_pem=ca_pem)
            self.assertTrue(verdict.ok, verdict)


class Attack7d_CloseWaitingOnHandoverStagingChronology(_AttackCampus):
    def test_close_waiting_for_handover_stages_resolved_at_or_after_handover_instant(self):
        """When POST /resolve waits on spine.notices for an in-flight handover,
        restore_reach.resolved's event_staging.created_at must not predate the
        handover's assigned_at or the task's own resolved_at."""
        self._seat(PRIMARY, "Attack HandoverChrono Primary")
        self._seat(BACKUP, "Attack HandoverChrono Backup")
        self.roster(ADMIN, PRIMARY, BACKUP)
        _, notice, (member,) = self.atk_people(("d",), owner=DESK_NODE, urgency="routine")
        self.end_and_sweep(self.sweep)
        first = self.owed(notice, BACKUP)[member]
        task = first["task_id"]
        [original] = self.holdings(task)
        self.leave(PRIMARY)

        mark = self._staging_mark()
        blocker = self.gate.info.backend_pid
        client = self.client(BACKUP)
        with ThreadPoolExecutor(max_workers=2) as pool:
            with self.gate.transaction():
                self.gate.execute(
                    "SELECT 1 FROM spine.last_inch_holders "
                    "WHERE tenant_id = %s AND task_id = %s AND holding_id = %s "
                    "  AND ended_at IS NULL FOR NO KEY UPDATE",
                    (T, task, original["holding_id"]),
                ).fetchone()
                handover_job = pool.submit(
                    worker._sweep, self.sweep, tenant_id=T, now=campus.NOW
                )
                hw = self._wait_blocked(
                    handover_job, blocker, "atk4024-sweep", "spine.last_inch_holders"
                )
                close_job = pool.submit(
                    client.post,
                    f"/api/console/escalations/{task}/resolve",
                    json={"reason": "Closed after handover"},
                    follow_redirects=False,
                )
                self._wait_blocked(
                    close_job, hw[0], "atk4024-console", "spine.notices"
                )
            handover_job.result(timeout=25)
            close_resp = close_job.result(timeout=25)

        self.assertEqual(close_resp.status_code, 200, close_resp.text)
        old, live = self.holdings(task)
        resolved_at = campus._at(close_resp.json()["resolved_at"])
        self.assertEqual(old["ended_at"], live["assigned_at"])
        self.assertGreaterEqual(resolved_at, live["assigned_at"])
        staged_resolved = [
            cat for _sseq, lit, _cid, cat, _p in self._staged_after(mark)
            if lit == "restore_reach.resolved"
        ]
        self.assertEqual(len(staged_resolved), 1)
        self.assertGreaterEqual(
            staged_resolved[0],
            live["assigned_at"],
            f"restore_reach.resolved staged created_at={staged_resolved[0]} predates "
            f"handover assigned_at={live['assigned_at']} and resolved_at={resolved_at}",
        )
