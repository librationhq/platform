"""Independent Round-2 adversarial live PG18 verification for Draft PR #4024
at exact head e8c9ee58c68e505bf598c792816a4a03154b09e1.

All fixtures are strictly isolated fictional campus data (@example.edu,
+12015550171..+12015550179, 555-017x) running against real PostgreSQL 18
under unprivileged `spine_app` with FORCE ROW LEVEL SECURITY enabled.
"""

from __future__ import annotations

import json
import os
import tempfile
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from time import monotonic
from types import SimpleNamespace
from unittest import mock

import psycopg
from psycopg.conninfo import make_conninfo

from packages.spine import access, appeal, worker
from packages.spine.api.session import WitnessedOperator
from packages.spine.notify import owed, restore_reach
from packages.spine.proof.export import export_card, read_export, write_export
from packages.spine.proof.verify import verify_export
from packages.spine.store.anchor import (
    checkpoint_card,
    checkpoint_tenant,
    local_tsa_signer,
)
from packages.spine.store.fold import fold_staging
from packages.spine.tests import local_tsa
from packages.spine.tests import test_follow_up_names_a_human as campus
from packages.spine.triage import handoff

T = campus.T
OTHER = campus.OTHER
DESK = campus.DISPATCHER
READER = campus.APPROVER
COLLEAGUE = campus.COLLEAGUE
PRIMARY = campus.ONCALL
BACKUP = campus.BACKUP
SHIELD_SEAT = "r2-shield-seat"
RESOLVE_ROUTE = "POST /api/console/escalations/{task_id}/resolve"
TIME_DETAIL = (
    "This attempt didn\u2019t close the follow-up. "
    "The closing time would be earlier than activity already recorded."
)


def _post_resolve(client, task_id: str, reason: str):
    return client.post(
        f"/api/console/escalations/{task_id}/resolve",
        json={"reason": reason},
        follow_redirects=False,
    )


class _R2Base(campus._Campus):
    """Fresh disposable PG18 campus per concrete attack class."""

    def setUp(self):
        super().setUp()
        os.environ["SPINE_DATABASE_URL"] = make_conninfo(
            self._app_dsn(),
            application_name="r2-close-atk",
            connect_timeout=4,
            options="-c role=spine_app -c lock_timeout=15s -c statement_timeout=20s",
        )
        self.conn.execute("SET statement_timeout = '20s'")
        self.gate = self._app("r2-gate")
        self.gate.execute("SET lock_timeout = '15s'")
        self.gate.execute("SET statement_timeout = '20s'")
        self.gate.execute("SET idle_in_transaction_session_timeout = '30s'")

    def _db_now(self) -> datetime:
        return self.gate.execute("SELECT clock_timestamp()").fetchone()[0]

    def _mark(self) -> int:
        [(mark,)] = self._q(
            "SELECT max(staging_seq) FROM spine.event_staging WHERE tenant_id = %s",
            (T,),
        )
        self.assertIsNotNone(mark)
        return mark

    def _staged_since(self, mark: int):
        return self._q(
            "SELECT staging_seq, literal, card_id::text, created_at, payload, "
            "public_door_seal_key, xmin::text "
            "FROM spine.event_staging "
            "WHERE tenant_id = %s AND staging_seq > %s "
            "ORDER BY staging_seq",
            (T, mark),
        )

    def _wait_blocked(self, job, blocker_pid: int, sql_needle: str, *, app_name: str = "r2-close-atk"):
        deadline = monotonic() + 6.0
        while monotonic() < deadline:
            if job.done():
                res = job.result()
                self.fail(
                    f"operation completed before expected lock wait on {sql_needle!r}: {res!r}"
                )
            rows = self._q(
                """
                SELECT pid, xact_start, query_start, wait_event, query
                FROM pg_stat_activity
                WHERE datname = current_database()
                  AND usename = %s
                  AND application_name = %s
                  AND state = 'active'
                  AND wait_event_type = 'Lock'
                  AND pg_blocking_pids(pid) = ARRAY[%s]::integer[]
                  AND strpos(query, %s) > 0
                """,
                (self.login, app_name, blocker_pid, sql_needle),
            )
            if len(rows) == 1:
                return rows[0]
        self.fail(f"never observed direct Lock wait on {sql_needle!r} blocked by {blocker_pid}")

    def _open_one_task(self, *, owner: str = DESK, member_tag: str = "m1"):
        self.roster(DESK, DESK)
        card, notice, (member,) = self.two_people((member_tag,), owner=owner)
        self.end_and_sweep(self.gate)
        item = self.owed(notice, DESK)[member]
        return card, notice, member, item

    def _seed_report(self, card_id: str) -> str:
        [(report_id,)] = self._q(
            """
            INSERT INTO spine.reports
                (tenant_id, card_id, source_channel, reporter_ref,
                 verification_tier, content_text, provenance, intake_priority)
            VALUES
                (%s, %s, 'member_web', 'reporter@example.edu',
                 'authenticated_member',
                 'Fictional corridor light outage report for R2 exercise.',
                 '{"fixture": "r2"}'::jsonb, 'normal')
            RETURNING report_id::text
            """,
            (T, card_id),
        )
        return report_id

    def _assert_founder_time_conflict(self, response):
        self.assertEqual(response.status_code, 409, response.text)
        self.assertEqual(
            response.headers["content-type"].split(";")[0], "application/json"
        )
        pairs = json.loads(response.content, object_pairs_hook=list)
        self.assertEqual(pairs, [("detail", TIME_DETAIL)])
        self.assertIn("\u2019", response.json()["detail"])
        self.assertNotIn("'", response.json()["detail"])


class AttackR2_1a_WaitOnLiveHoldingLockDuringFutureAck(_R2Base):
    """Close acquires FOR SHARE on live spine.last_inch_holders and sees a
    future ack committed by the holding lock holder before sampling Close."""

    def test_close_waits_on_live_holding_and_refuses_future_ack(self):
        _, notice, _, item = self._open_one_task(member_tag="ack-fut")
        task_id = item["task_id"]
        [holding] = self.holdings(task_id)
        holder_client = self.client(DESK)
        [(task_xmin_before,)] = self._q(
            "SELECT xmin::text FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            (T, task_id),
        )
        mark = self._mark()
        blocker = self.gate.info.backend_pid

        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.gate.transaction():
                # Lock ONLY the live holding row (no notice or task lock).
                [(ahead,)] = self.gate.execute(
                    """
                    UPDATE spine.last_inch_holders
                    SET acked_by = holder_ref,
                        acked_at = clock_timestamp() + interval '1 hour'
                    WHERE tenant_id = %s AND task_id = %s AND holding_id = %s
                      AND ended_at IS NULL AND acked_at IS NULL
                    RETURNING acked_at
                    """,
                    (T, task_id, holding["holding_id"]),
                ).fetchall()
                job = pool.submit(_post_resolve, holder_client, task_id, "Reached by desk call")
                waited = self._wait_blocked(job, blocker, "spine.last_inch_holders")
                self.assertIn(waited[3], ("transactionid", "tuple"))
            reply = job.result(timeout=25)

        self._assert_founder_time_conflict(reply)
        self.assertEqual(self._staged_since(mark), [])
        [(resolved_at, task_xmin_after)] = self._q(
            "SELECT resolved_at, xmin::text FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            (T, task_id),
        )
        self.assertIsNone(resolved_at)
        self.assertEqual(task_xmin_after, task_xmin_before)
        [(stored_ack,)] = self._q(
            "SELECT acked_at FROM spine.last_inch_holders "
            "WHERE tenant_id = %s AND holding_id = %s",
            (T, holding["holding_id"]),
        )
        self.assertEqual(stored_ack, ahead)


class AttackR2_1b_WaitOnLiveHoldingLockDuringNormalAck(_R2Base):
    """Close waits on live holding lock while holder commits a current-time ack,
    then succeeds with acked_at <= resolved_at <= claim_at <= access_at."""

    def test_close_waits_on_live_holding_then_orders_after_normal_ack(self):
        _, _, _, item = self._open_one_task(member_tag="ack-ok")
        task_id = item["task_id"]
        [holding] = self.holdings(task_id)
        holder_client = self.client(DESK)
        mark = self._mark()
        blocker = self.gate.info.backend_pid

        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.gate.transaction():
                locked = self.gate.execute(
                    """
                    SELECT holding_id FROM spine.last_inch_holders
                    WHERE tenant_id = %s AND task_id = %s AND holding_id = %s
                      AND ended_at IS NULL FOR NO KEY UPDATE
                    """,
                    (T, task_id, holding["holding_id"]),
                ).fetchone()
                self.assertIsNotNone(locked)
                job = pool.submit(_post_resolve, holder_client, task_id, "Reached in office")
                waited = self._wait_blocked(job, blocker, "spine.last_inch_holders")
                # Commit a real current-time ack strictly AFTER Close began waiting.
                [(acked_at,)] = self.gate.execute(
                    """
                    UPDATE spine.last_inch_holders
                    SET acked_by = holder_ref, acked_at = clock_timestamp()
                    WHERE tenant_id = %s AND task_id = %s AND holding_id = %s
                      AND ended_at IS NULL AND acked_at IS NULL
                    RETURNING acked_at
                    """,
                    (T, task_id, holding["holding_id"]),
                ).fetchall()
                self.assertGreater(acked_at, waited[2])
            reply = job.result(timeout=25)

        self.assertEqual(reply.status_code, 200, reply.text)
        [(resolved_at,)] = self._q(
            "SELECT resolved_at FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            (T, task_id),
        )
        self.assertEqual(campus._at(reply.json()["resolved_at"]), resolved_at)
        staged = self._staged_since(mark)
        self.assertEqual(
            [(r[1], r[4].get("scope")) for r in staged],
            [("restore_reach.resolved", None), ("access.member_view", "console.resolve_escalation")],
        )
        claim_at, access_at = staged[0][3], staged[1][3]
        self.assertLessEqual(acked_at, resolved_at)
        self.assertLessEqual(resolved_at, claim_at)
        self.assertLessEqual(claim_at, access_at)
        self.assertEqual(fold_staging(self.gate, tenant_id=T)["quarantined"], 0)
        seqs = self._q(
            "SELECT literal, seq FROM spine.events "
            "WHERE tenant_id = %s AND literal IN ('restore_reach.resolved', 'access.member_view') "
            "ORDER BY seq DESC LIMIT 2",
            (T,),
        )
        self.assertEqual([s[0] for s in reversed(seqs)], ["restore_reach.resolved", "access.member_view"])


class AttackR2_2a_WaitOnCardFenceWithAppealsRowPresent(_R2Base):
    """When spine.appeals actually contains a row for the tenant (enabling 0169's
    READ COMMITTED clock rewrite path), Close waits on appeal.card_fence before
    measuring resolved_at and orders cleanly in the folded chain."""

    def test_close_waits_on_card_fence_with_real_appeal_row_present(self):
        card, notice, _, item = self._open_one_task(member_tag="fence-ap")
        task_id = item["task_id"]
        # Create a real appeal on the card so spine.appeals is non-empty for T.
        report_id = self._seed_report(card)
        opened_ap = appeal.open_appeal(
            self.gate,
            tenant_id=T,
            by=None,
            report_id=report_id,
            words="Fictional appeal to exercise 0169 on this card.",
        )
        self.assertEqual(opened_ap["card_id"], card)

        holder_client = self.client(DESK)
        reader_client = self.client(READER)
        mark = self._mark()
        blocker = self.gate.info.backend_pid

        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.gate.transaction():
                self.gate.execute(
                    "SELECT pg_advisory_xact_lock(hashtextextended("
                    "'appeal.card_fence:' || (%s::uuid)::text || ':' || (%s::uuid)::text, 0))",
                    (T, card),
                )
                job = pool.submit(_post_resolve, holder_client, task_id, "Reached after appeal check")
                waited = self._wait_blocked(job, blocker, "appeal.card_fence:")
                open_resp = reader_client.get(
                    f"/api/console/cards/{card}/late-disposition",
                    follow_redirects=False,
                )
                self.assertEqual(open_resp.status_code, 200)
                [fact] = [r for r in open_resp.json()["last_inch"] if r["task_id"] == task_id]
                self.assertEqual(fact["evidence"], "open")
                self.assertIsNone(fact["resolved_at"])
                sample = self._db_now()
                self.assertLess(waited[2], sample)
            reply = job.result(timeout=25)

        self.assertEqual(reply.status_code, 200, reply.text)
        after_resp = reader_client.get(
            f"/api/console/cards/{card}/late-disposition", follow_redirects=False
        )
        self.assertEqual(after_resp.status_code, 200)
        [(resolved_at,)] = self._q(
            "SELECT resolved_at FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            (T, task_id),
        )
        self.assertGreaterEqual(resolved_at, sample)
        self.assertEqual(fold_staging(self.gate, tenant_id=T)["quarantined"], 0)
        rows = self._q(
            """
            SELECT COALESCE(s.payload->>'scope', s.literal), s.created_at, e.seq
            FROM spine.event_staging s
            JOIN spine.events e
              ON e.tenant_id = s.tenant_id
             AND e.literal = s.literal
             AND e.card_id IS NOT DISTINCT FROM s.card_id
             AND e.actor_type = s.payload->'_actor'->>'type'
             AND e.actor_ref = s.payload->'_actor'->>'ref'
             AND e.payload = s.payload - '_actor'
            WHERE s.tenant_id = %s AND s.staging_seq > %s AND s.folded
            ORDER BY e.seq
            """,
            (T, mark),
        )
        self.assertEqual(
            [r[0] for r in rows],
            [
                "console.late_disposition",
                "restore_reach.resolved",
                "console.resolve_escalation",
                "console.late_disposition",
            ],
        )
        self.assertGreaterEqual(rows[1][1], resolved_at)
        self.assertGreaterEqual(rows[2][1], rows[1][1])


class AttackR2_2b_ThreeWayConcurrencyCloseAppealHandoffNoDeadlock(_R2Base):
    """Real 3-way lock chain (Close -> appeal.answer_appeal -> spine.tenants)
    plus live concurrent ratify_artifact / hold_unheld / fold_staging must
    complete with zero PostgreSQL deadlocks (40P01) and strict causal order."""

    def test_three_way_close_appeal_and_ratify_chain_no_deadlock_and_ordered(self):
        self._seat("r2-appeal-holder", "R2 Appeal Holder")
        card, notice, _, item = self._open_one_task(member_tag="tri-chain")
        task_id = item["task_id"]
        report_id = self._seed_report(card)
        ap = appeal.open_appeal(
            self.gate,
            tenant_id=T,
            by=None,
            report_id=report_id,
            words="Fictional appeal for three-way concurrency test.",
        )
        appeal_id = ap["appeal_id"]
        # Ensure appeal is held by a fresh seat that has no act on this card.
        answerer = ap["held_by"]
        self.assertIsNotNone(answerer)

        ap_conn = self._app("r2-appeal-ans")
        ap_conn.execute("SET lock_timeout = '15s'")
        ap_conn.execute("SET statement_timeout = '20s'")
        holder_client = self.client(DESK)
        mark = self._mark()
        gate_pid = self.gate.info.backend_pid
        ap_pid = ap_conn.info.backend_pid

        with ThreadPoolExecutor(max_workers=2) as pool:
            with self.gate.transaction():
                # Step 1: Gate holds spine.tenants FOR UPDATE (exact lock of handoff.ratify_artifact).
                self.gate.execute(
                    "SELECT tenant_id FROM spine.tenants WHERE tenant_id = %s FOR UPDATE",
                    (T,),
                )
                # Step 2: Real appeal.answer_appeal acquires appeal.card_fence EXCL,
                # then blocks on spine.tenants FOR KEY SHARE inside its staging INSERT.
                ap_job = pool.submit(
                    appeal.answer_appeal,
                    ap_conn,
                    tenant_id=T,
                    appeal_id=appeal_id,
                    by=answerer,
                    outcome="covered",
                    reason="Fictional answer blocked on tenant lock.",
                )
                self._wait_blocked(ap_job, gate_pid, "spine.event_staging", app_name="r2-appeal-ans")
                # Step 3: Real HTTP Close acquires notices -> tasks -> holders, then blocks
                # on appeal.card_fence SHARED held by appeal.answer_appeal!
                close_job = pool.submit(
                    _post_resolve, holder_client, task_id, "Reached after 3-way wait"
                )
                self._wait_blocked(close_job, ap_pid, "appeal.card_fence:")
            ap_res = ap_job.result(timeout=25)
            close_res = close_job.result(timeout=25)

        self.assertEqual(ap_res["appeal_id"], appeal_id)
        self.assertEqual(close_res.status_code, 200, close_res.text)
        [(resolved_at,)] = self._q(
            "SELECT resolved_at FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            (T, task_id),
        )
        self.assertEqual(fold_staging(self.gate, tenant_id=T)["quarantined"], 0)
        staged = self._q(
            "SELECT COALESCE(payload->>'scope', literal), created_at "
            "FROM spine.event_staging WHERE tenant_id = %s AND staging_seq > %s "
            "ORDER BY created_at, staging_seq",
            (T, mark),
        )
        names = [n for n, _ in staged]
        self.assertEqual(
            names,
            ["appeal.answered", "restore_reach.resolved", "console.resolve_escalation"],
        )
        self.assertLessEqual(staged[0][1], resolved_at)
        self.assertLessEqual(resolved_at, staged[1][1])
        self.assertLessEqual(staged[1][1], staged[2][1])

        # Also run real handoff.ratify_artifact + hold_unheld + Close concurrently
        # on a fresh notice/task with zero deadlock.
        _, notice2, (member2,) = self.two_people(("tri-live",), owner=DESK)
        self.end_and_sweep(self.gate)
        task2 = self.owed(notice2, DESK)[member2]["task_id"]
        [(op_id,)] = self._q(
            "SELECT operator_id::text FROM spine.operators "
            "WHERE tenant_id = %s AND handle = %s",
            (T, READER),
        )
        op_obj = WitnessedOperator(
            operator_id=op_id,
            handle=READER,
            tenant_id=T,
            display_name="Dean Rivera",
            campus="meridian",
        )
        handoff_conn = self._app("r2-ratify")
        handoff_conn.execute("SET lock_timeout = '15s'")
        sweep_conn = self._app("r2-sweep")
        sweep_conn.execute("SET lock_timeout = '15s'")
        body = {
            "request_id": str(uuid.uuid4()),
            "replaces_artifact_id": None,
            "reason": "Fictional R2 concurrency artifact ratification.",
            "owner_handle": READER,
            "contacts": [{"contact_ref": "r2-desk", "endpoint": "555-0174"}],
            "template_id": "fictional_referral_v1",
            "mode": "fake_auto",
        }
        with ThreadPoolExecutor(max_workers=3) as pool:
            f_rat = pool.submit(
                handoff.ratify_artifact, handoff_conn, tenant_id=T, operator=op_obj, body=body
            )
            f_hold = pool.submit(owed.hold_unheld, sweep_conn, tenant_id=T, notice_id=notice2)
            f_cls = pool.submit(_post_resolve, holder_client, task2, "Reached concurrently")
            rat_status, _ = f_rat.result(timeout=25)
            f_hold.result(timeout=25)
            cls_resp = f_cls.result(timeout=25)
        self.assertEqual(rat_status, 201)
        self.assertEqual(cls_resp.status_code, 200, cls_resp.text)
        self.assertEqual(fold_staging(self.gate, tenant_id=T)["quarantined"], 0)


class AttackR2_3a_TenantLockModesAndNonBlockingSiblings(_R2Base):
    """Non-key tenant updates (last_beat_at) and SHARE table locks (claim_handoff)
    do NOT block Close's FOR KEY SHARE, while FOR UPDATE (ratify_artifact) blocks
    before resolved_at is sampled."""

    def test_non_key_tenant_update_and_share_table_lock_do_not_block_close(self):
        _, _, _, item1 = self._open_one_task(member_tag="t-nonkey")
        task1 = item1["task_id"]
        _, notice2, (m2,) = self.two_people(("t-share",), owner=DESK)
        self.end_and_sweep(self.gate)
        task2 = self.owed(notice2, DESK)[m2]["task_id"]
        holder_client = self.client(DESK)

        # (1) Hold FOR NO KEY UPDATE on spine.tenants (exact mode of worker beat_at update).
        with self.gate.transaction():
            self.gate.execute(
                "UPDATE spine.tenants SET last_beat_at = now() WHERE tenant_id = %s",
                (T,),
            )
            r1 = _post_resolve(holder_client, task1, "Reached during beat update")
        self.assertEqual(r1.status_code, 200, r1.text)

        # (2) Hold LOCK TABLE spine.tenants IN SHARE MODE (exact mode of handoff.claim_handoff).
        with self.gate.transaction():
            self.gate.execute("LOCK TABLE spine.tenants IN SHARE MODE")
            r2 = _post_resolve(holder_client, task2, "Reached during SHARE table lock")
        self.assertEqual(r2.status_code, 200, r2.text)

    def test_tenant_for_update_blocks_before_resolved_at_and_access_order_holds(self):
        _, _, _, item = self._open_one_task(member_tag="t-forupd")
        task_id = item["task_id"]
        holder_client = self.client(DESK)
        blocker = self.gate.info.backend_pid
        mark = self._mark()

        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.gate.transaction():
                self.gate.execute(
                    "SELECT tenant_id FROM spine.tenants WHERE tenant_id = %s FOR UPDATE",
                    (T,),
                )
                job = pool.submit(_post_resolve, holder_client, task_id, "Reached after tenant wait")
                waited = self._wait_blocked(job, blocker, "spine.tenants")
                sample = self._db_now()
                self.assertLess(waited[2], sample)
            reply = job.result(timeout=25)

        self.assertEqual(reply.status_code, 200, reply.text)
        [(done,)] = self._q(
            "SELECT resolved_at FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            (T, task_id),
        )
        self.assertGreaterEqual(done, sample)
        staged = self._staged_since(mark)
        self.assertEqual(len(staged), 2)
        self.assertLessEqual(done, staged[0][3])
        self.assertLessEqual(staged[0][3], staged[1][3])


class AttackR2_3b_TaskWithZeroHoldingsAndNoneBasisHolding(_R2Base):
    """Tasks with zero last_inch_holders rows and tasks with a live `none`
    holding obey the exact Founder clock rule without crashing on Step 3."""

    def test_zero_holdings_and_none_basis_holding_respect_clock_order(self):
        card, notice, members = self.two_people(("zero-a", "zero-b"), owner=DESK)
        # Insert two tasks directly with ZERO rows in spine.last_inch_holders:
        # one normal opening, one future opening.
        [(t_ok,)] = self._q(
            """
            INSERT INTO spine.restore_reach_tasks
                (tenant_id, notice_id, member_ref, reason, high_need, opened_at)
            VALUES (%s, %s, %s, 'unreached_timeout', false, clock_timestamp() - interval '1 minute')
            RETURNING task_id::text
            """,
            (T, notice, members[0]),
        )
        [(t_fut,)] = self._q(
            """
            INSERT INTO spine.restore_reach_tasks
                (tenant_id, notice_id, member_ref, reason, high_need, opened_at)
            VALUES (%s, %s, %s, 'unreached_timeout', false, clock_timestamp() + interval '1 hour')
            RETURNING task_id::text
            """,
            (T, notice, members[1]),
        )
        self.assertEqual(self.holdings(t_ok), [])
        self.assertEqual(self.holdings(t_fut), [])
        client = self.client(DESK)
        mark = self._mark()

        refused = _post_resolve(client, t_fut, "Cannot predate opening")
        self._assert_founder_time_conflict(refused)
        self.assertEqual(self._staged_since(mark), [])

        ok = _post_resolve(client, t_ok, "Reached with zero holdings")
        self.assertEqual(ok.status_code, 200, ok.text)

        # Now test a live basis='none' (holder_ref IS NULL) holding ahead of clock,
        # and a live basis='none' holding at current time.
        _, notice2, members2 = self.two_people(("none-a", "none-b"), owner=DESK)
        [(t_none_fut,)] = self._q(
            """
            INSERT INTO spine.restore_reach_tasks
                (tenant_id, notice_id, member_ref, reason, high_need, opened_at)
            VALUES (%s, %s, %s, 'unreached_timeout', false, clock_timestamp() - interval '5 minutes')
            RETURNING task_id::text
            """,
            (T, notice2, members2[0]),
        )
        [(t_none_ok,)] = self._q(
            """
            INSERT INTO spine.restore_reach_tasks
                (tenant_id, notice_id, member_ref, reason, high_need, opened_at)
            VALUES (%s, %s, %s, 'unreached_timeout', false, clock_timestamp() - interval '5 minutes')
            RETURNING task_id::text
            """,
            (T, notice2, members2[1]),
        )
        self._q(
            """
            INSERT INTO spine.last_inch_holders
                (tenant_id, task_id, holder_ref, basis, assigned_at,
                 ack_window_minutes, window_source, window_policy, ack_deadline)
            VALUES (%s, %s, NULL, 'none', now() + interval '1 hour',
                    60, 'ungoverned', NULL, now() + interval '1 hour')
            """,
            (T, t_none_fut),
        )
        self._q(
            """
            INSERT INTO spine.last_inch_holders
                (tenant_id, task_id, holder_ref, basis, assigned_at,
                 ack_window_minutes, window_source, window_policy, ack_deadline)
            VALUES (%s, %s, NULL, 'none', now() - interval '1 minute',
                    60, 'ungoverned', NULL, now() + interval '50 minutes')
            """,
            (T, t_none_ok),
        )
        mark2 = self._mark()
        refused_none = _post_resolve(client, t_none_fut, "Cannot predate none-holding")
        self._assert_founder_time_conflict(refused_none)
        self.assertEqual(self._staged_since(mark2), [])

        ok_none = _post_resolve(client, t_none_ok, "Reached with none-holding")
        self.assertEqual(ok_none.status_code, 200, ok_none.text)


class AttackR2_4a_BackwardsClockStepBetweenResolveAndClaimStaging(_R2Base):
    """If claim staging (e.g., 0169 / trigger) yields created_at < resolved_at,
    Close returns HTTP 409 with exact Founder wording and rolls back completely."""

    def test_backwards_step_on_claim_staging_rolls_back_with_exact_founder_refusal(self):
        _, _, _, item = self._open_one_task(member_tag="step-claim")
        task_id = item["task_id"]
        client = self.client(DESK)
        [(xmin_before,)] = self._q(
            "SELECT xmin::text FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            (T, task_id),
        )
        # Install a disposable test-only trigger in this class's isolated DB.
        self._q(
            """
            CREATE FUNCTION spine.zzz_r2_step_claim_back()
            RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                IF NEW.literal = 'restore_reach.resolved' THEN
                    NEW.created_at := NEW.created_at - interval '1 second';
                END IF;
                RETURN NEW;
            END $$;
            CREATE TRIGGER zzz_r2_step_claim_back
                BEFORE INSERT ON spine.event_staging
                FOR EACH ROW EXECUTE FUNCTION spine.zzz_r2_step_claim_back();
            """
        )
        self.addCleanup(
            self._q,
            "DROP TRIGGER IF EXISTS zzz_r2_step_claim_back ON spine.event_staging; "
            "DROP FUNCTION IF EXISTS spine.zzz_r2_step_claim_back();",
        )
        mark = self._mark()
        refused = _post_resolve(client, task_id, "Reached during clock step back")
        self._assert_founder_time_conflict(refused)
        self.assertEqual(self._staged_since(mark), [])
        [(resolved_at, xmin_after)] = self._q(
            "SELECT resolved_at, xmin::text FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            (T, task_id),
        )
        self.assertIsNone(resolved_at)
        self.assertEqual(xmin_after, xmin_before)

        # Drop trigger and confirm the uncorrupted task closes cleanly.
        self._q(
            "DROP TRIGGER zzz_r2_step_claim_back ON spine.event_staging; "
            "DROP FUNCTION spine.zzz_r2_step_claim_back();"
        )
        ok = _post_resolve(client, task_id, "Reached after clock settled")
        self.assertEqual(ok.status_code, 200, ok.text)


class AttackR2_4b_BackwardsClockStepBetweenClaimAndAccessSeal(_R2Base):
    """If the access seal's database created_at < claim_at (backward clock step
    between the two INSERTs), Close refuses HTTP 409 verbatim and atomically
    rolls back restore_reach_tasks, restore_reach.resolved, AND access.member_view."""

    def test_backwards_step_on_access_staging_trigger_rolls_back_all_three_writes(self):
        _, _, _, item = self._open_one_task(member_tag="step-acc")
        task_id = item["task_id"]
        client = self.client(DESK)
        [(xmin_before,)] = self._q(
            "SELECT xmin::text FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            (T, task_id),
        )
        self._q(
            """
            CREATE FUNCTION spine.zzz_r2_step_access_back()
            RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                IF NEW.literal = 'access.member_view'
                   AND NEW.payload->>'route' = 'POST /api/console/escalations/{task_id}/resolve' THEN
                    NEW.created_at := NEW.created_at - interval '1 second';
                END IF;
                RETURN NEW;
            END $$;
            CREATE TRIGGER zzz_r2_step_access_back
                BEFORE INSERT ON spine.event_staging
                FOR EACH ROW EXECUTE FUNCTION spine.zzz_r2_step_access_back();
            """
        )
        self.addCleanup(
            self._q,
            "DROP TRIGGER IF EXISTS zzz_r2_step_access_back ON spine.event_staging; "
            "DROP FUNCTION IF EXISTS spine.zzz_r2_step_access_back();",
        )
        mark = self._mark()
        # Zero Python mocks: real FastAPI -> real resolve_restore_reach_task -> real access.seal!
        refused = _post_resolve(client, task_id, "Reached during access step back")
        self._assert_founder_time_conflict(refused)
        self.assertEqual(self._staged_since(mark), [])
        [(resolved_at, xmin_after)] = self._q(
            "SELECT resolved_at, xmin::text FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            (T, task_id),
        )
        self.assertIsNone(resolved_at)
        self.assertEqual(xmin_after, xmin_before)

        # Also verify via wrapper returning 1 microsecond earlier than real claim_at.
        self._q(
            "DROP TRIGGER zzz_r2_step_access_back ON spine.event_staging; "
            "DROP FUNCTION spine.zzz_r2_step_access_back();"
        )
        real_seal = access.seal

        def step_back_seal(*args, **kwargs):
            ts = real_seal(*args, **kwargs)
            return ts - timedelta(seconds=1)

        with mock.patch.object(access, "seal", side_effect=step_back_seal):
            refused2 = _post_resolve(client, task_id, "Reached during wrapped step back")
        self._assert_founder_time_conflict(refused2)
        self.assertEqual(self._staged_since(mark), [])
        [(resolved_at2, xmin_after2)] = self._q(
            "SELECT resolved_at, xmin::text FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            (T, task_id),
        )
        self.assertIsNone(resolved_at2)
        self.assertEqual(xmin_after2, xmin_before)


class AttackR2_4c_ClaimAdvancedAheadOfAccessRollsBackAtomically(_R2Base):
    """If claim_at is advanced past access_at (claim_at > resolved_at passes
    check 2, then access_at < claim_at trips check 3), all three writes roll back."""

    def test_claim_advanced_ahead_of_access_rolls_back_all_three_writes(self):
        _, _, _, item = self._open_one_task(member_tag="step-fwd")
        task_id = item["task_id"]
        client = self.client(DESK)
        [(xmin_before,)] = self._q(
            "SELECT xmin::text FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            (T, task_id),
        )
        self._q(
            """
            CREATE FUNCTION spine.zzz_r2_step_claim_forward()
            RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                IF NEW.literal = 'restore_reach.resolved' THEN
                    NEW.created_at := NEW.created_at + interval '10 seconds';
                END IF;
                RETURN NEW;
            END $$;
            CREATE TRIGGER zzz_r2_step_claim_forward
                BEFORE INSERT ON spine.event_staging
                FOR EACH ROW EXECUTE FUNCTION spine.zzz_r2_step_claim_forward();
            """
        )
        self.addCleanup(
            self._q,
            "DROP TRIGGER IF EXISTS zzz_r2_step_claim_forward ON spine.event_staging; "
            "DROP FUNCTION IF EXISTS spine.zzz_r2_step_claim_forward();",
        )
        mark = self._mark()
        refused = _post_resolve(client, task_id, "Reached while claim stepped forward")
        self._assert_founder_time_conflict(refused)
        self.assertEqual(self._staged_since(mark), [])
        [(resolved_at, xmin_after)] = self._q(
            "SELECT resolved_at, xmin::text FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            (T, task_id),
        )
        self.assertIsNone(resolved_at)
        self.assertEqual(xmin_after, xmin_before)


class AttackR2_5a_RecordReadContractAndFailClosedRollback(_R2Base):
    """Verify resolve_restore_reach_task record_read contracts: None callback
    succeeds; missing/naive return or exception rolls back all writes closed."""

    def test_record_read_none_invalid_return_and_exception_behavior(self):
        _, _, _, item = self._open_one_task(member_tag="rr-cb")
        task_id = item["task_id"]
        mark = self._mark()

        # (1) Legacy callback returning None fails closed and rolls back.
        with self.assertRaisesRegex(RuntimeError, "missing database time"):
            restore_reach.resolve_restore_reach_task(
                self.gate,
                tenant_id=T,
                task_id=task_id,
                resolver_ref=DESK,
                reason="Callback returned None",
                record_read=lambda cur, served: None,
            )
        self.assertEqual(self._staged_since(mark), [])
        self.assertEqual(
            self._q(
                "SELECT resolved_at FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND task_id = %s",
                (T, task_id),
            ),
            [(None,)],
        )

        # (2) Callback returning naive datetime fails closed and rolls back.
        with self.assertRaisesRegex(RuntimeError, "missing database time"):
            restore_reach.resolve_restore_reach_task(
                self.gate,
                tenant_id=T,
                task_id=task_id,
                resolver_ref=DESK,
                reason="Callback returned naive datetime",
                record_read=lambda cur, served: datetime(2030, 1, 1, 0, 0, 0),
            )
        self.assertEqual(self._staged_since(mark), [])

        # (3) HTTP route when access.seal returns None -> 500, full rollback.
        client = self.client(DESK)
        lenient = self.TestClient(self.app, raise_server_exceptions=False)
        lenient.cookies.update(client.cookies)
        with mock.patch.object(access, "seal", return_value=None):
            resp = _post_resolve(lenient, task_id, "HTTP seal returned None")
        self.assertEqual(resp.status_code, 500)
        self.assertEqual(self._staged_since(mark), [])
        self.assertEqual(
            self._q(
                "SELECT resolved_at FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND task_id = %s",
                (T, task_id),
            ),
            [(None,)],
        )

        # (4) Direct caller with record_read=None succeeds cleanly (1 staging row, 0 access rows).
        closed = restore_reach.resolve_restore_reach_task(
            self.gate,
            tenant_id=T,
            task_id=task_id,
            resolver_ref=DESK,
            reason="Direct caller without record_read",
            record_read=None,
        )
        self.assertEqual(closed["task_id"], task_id)
        staged = self._staged_since(mark)
        self.assertEqual([r[1] for r in staged], ["restore_reach.resolved"])
        self.assertGreaterEqual(staged[0][3], campus._at(closed["resolved_at"]))


class AttackR2_5b_AccessStageAndSealContractsAcrossRoutes(_R2Base):
    """Verify access.stage and access.seal return contracts, clock_timestamp()
    scoping, NULL public_door_seal_key, non-resolve route preservation, and
    strict validation (zero KeyError/TypeError on malformed payloads)."""

    def test_resolve_vs_other_routes_and_malformed_payload_guards(self):
        card, notice, _, item = self._open_one_task(member_tag="acc-ctr")
        task_id = item["task_id"]
        seat = SimpleNamespace(handle=DESK)
        mark = self._mark()

        with self.gate.transaction(), self.gate.cursor() as cur:
            cur.execute("SELECT now()")
            tx_start = cur.fetchone()[0]
            # Wait briefly using PG pg_sleep so clock_timestamp() > now().
            cur.execute("SELECT pg_sleep(0.02)")

            # Non-resolve MEMBER_VIEW keeps DEFAULT now() and returns None.
            ret_get = access.seal(
                cur,
                "GET /api/console/escalations",
                tenant_id=T,
                seat=seat,
                subjects={"task": [task_id], "notice": [notice]},
            )
            self.assertIsNone(ret_get)

            # EXPORT keeps DEFAULT now() and returns None.
            ret_exp = access.seal(
                cur,
                "GET /api/console/cards/{card_id}/export",
                tenant_id=T,
                seat=seat,
                card_id=card,
                subjects={"card": [card]},
                extra={"tenant": T, "events": 1, "as_of": "cp-r2"},
            )
            self.assertIsNone(ret_exp)

            # Resolve POST uses clock_timestamp() > tx_start and returns that exact timestamp.
            ret_res = access.seal(
                cur,
                RESOLVE_ROUTE,
                tenant_id=T,
                seat=seat,
                served={
                    "task_id": task_id,
                    "notice_id": notice,
                    "member_ref": "+12015550177",
                },
            )
            self.assertIsInstance(ret_res, datetime)
            self.assertIsNotNone(ret_res.utcoffset())
            self.assertGreater(ret_res, tx_start)

            # Missing "route" key must raise access.Refused (never KeyError).
            with self.assertRaises(access.Refused):
                access.stage(
                    cur,
                    tenant_id=T,
                    literal=access.MEMBER_VIEW,
                    card_id=None,
                    actor={"type": "human", "ref": DESK},
                    payload={
                        "scope": "console.resolve_escalation",
                        "purpose": "test",
                        "seat": DESK,
                        "subjects": {},
                        "count": 0,
                        "at": datetime.now(timezone.utc).isoformat(),
                    },
                )

            # Non-string route value must NOT raise KeyError/TypeError and must return None.
            ret_non_str = access.stage(
                cur,
                tenant_id=T,
                literal=access.MEMBER_VIEW,
                card_id=None,
                actor={"type": "human", "ref": DESK},
                payload={
                    "scope": "console.other",
                    "route": None,
                    "purpose": "test",
                    "seat": DESK,
                    "subjects": {},
                    "count": 0,
                    "at": datetime.now(timezone.utc).isoformat(),
                },
            )
            self.assertIsNone(ret_non_str)

            # Resolve route with card_id != None still refused.
            with self.assertRaises(access.Refused):
                access.stage(
                    cur,
                    tenant_id=T,
                    literal=access.MEMBER_VIEW,
                    card_id=card,
                    actor={"type": "human", "ref": DESK},
                    payload={
                        "scope": "console.resolve_escalation",
                        "route": RESOLVE_ROUTE,
                        "purpose": "resolve a restore-reach task",
                        "seat": DESK,
                        "subjects": {"task": [task_id]},
                        "count": 1,
                        "at": datetime.now(timezone.utc).isoformat(),
                    },
                )

            # Resolve route with non-fictional PII still refused.
            with self.assertRaises(access.Refused):
                access.stage(
                    cur,
                    tenant_id=T,
                    literal=access.MEMBER_VIEW,
                    card_id=None,
                    actor={"type": "human", "ref": DESK},
                    payload={
                        "scope": "console.resolve_escalation",
                        "route": RESOLVE_ROUTE,
                        "purpose": "ops" + chr(64) + "realcampus.org",
                        "seat": DESK,
                        "subjects": {"task": [task_id]},
                        "count": 1,
                        "at": datetime.now(timezone.utc).isoformat(),
                    },
                )

        staged = self._staged_since(mark)
        self.assertEqual(len(staged), 4)
        # GET escalations & EXPORT stayed at tx_start, NULL public_door_seal_key.
        self.assertEqual(staged[0][3], tx_start)
        self.assertIsNone(staged[0][5])
        self.assertEqual(staged[1][3], tx_start)
        self.assertIsNone(staged[1][5])
        # Resolve POST got ret_res > tx_start, NULL public_door_seal_key, member_ref excluded.
        self.assertEqual(staged[2][3], ret_res)
        self.assertIsNone(staged[2][5])
        self.assertNotIn("5550177", json.dumps(staged[2][4]))
        self.assertEqual(staged[2][4]["subjects"], {"notice": [notice], "task": [task_id]})
        # Non-string route hit else branch at tx_start.
        self.assertEqual(staged[3][3], tx_start)


class AttackR2_6a_NonUtcTimezoneAndCrossOffsetComparisons(_R2Base):
    """_close_utc compares instants in UTC across non-UTC session time zones
    and differing fixed offsets (including DST-sensitive zone names)."""

    def test_non_utc_session_tz_and_cross_offset_boundary(self):
        _, _, _, item = self._open_one_task(member_tag="tz-chk")
        task_id = item["task_id"]
        tz_conn = self._app("r2-tz")
        tz_conn.execute("SET TIME ZONE 'America/New_York'")
        ist = timezone(timedelta(hours=5, minutes=30))
        mark = self._mark()

        # 1 microsecond earlier expressed in +05:30 must still be refused & rolled back.
        def one_us_earlier(cur, served):
            resolved = campus._at(served["resolved_at"])
            return (resolved - timedelta(microseconds=1)).astimezone(ist)

        with self.assertRaises(ValueError) as ctx:
            restore_reach.resolve_restore_reach_task(
                tz_conn,
                tenant_id=T,
                task_id=task_id,
                resolver_ref=DESK,
                reason="One microsecond earlier in another offset",
                record_read=one_us_earlier,
            )
        self.assertEqual(str(ctx.exception), TIME_DETAIL)
        self.assertEqual(self._staged_since(mark), [])

        # Exact same instant expressed in +05:30 must succeed.
        def exact_same_instant(cur, served):
            resolved = campus._at(served["resolved_at"])
            return resolved.astimezone(ist)

        closed = restore_reach.resolve_restore_reach_task(
            tz_conn,
            tenant_id=T,
            task_id=task_id,
            resolver_ref=DESK,
            reason="Exact instant in another offset",
            record_read=exact_same_instant,
        )
        self.assertEqual(closed["task_id"], task_id)
        self.assertEqual(len(self._staged_since(mark)), 1)


class AttackR2_6b_NonConflictRefusalsAfterWaitsAndShieldIsolation(_R2Base):
    """Verify already-closed (409 naming colleague, NOT clock wording), 404 on
    missing/cross-tenant task, and 403 on shield seat even when task has future ack."""

    def test_double_close_after_tenant_wait_plus_404_and_shield_403(self):
        self._seat(SHIELD_SEAT, "R2 Shield Seat")
        self._q(
            "DELETE FROM spine.operator_roles "
            "WHERE tenant_id = %s AND role = 'shield_officer'",
            (T,),
        )
        self._q(
            "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
            "VALUES (%s, %s, 'shield_officer', NULL, 'hand:r2-test')",
            (T, SHIELD_SEAT),
        )
        _, notice, members = self.two_people(("nc-a", "nc-b"), owner=DESK)
        self.roster(DESK, DESK)
        self.end_and_sweep(self.gate)
        owed_map = self.owed(notice, DESK)
        task_race = owed_map[members[0]]["task_id"]
        task_shield = owed_map[members[1]]["task_id"]

        # Put a future ack on task_shield: shield seat must STILL get 403 (before Close tx).
        [sh_hold] = self.holdings(task_shield)
        self._q(
            "UPDATE spine.last_inch_holders "
            "SET acked_by = holder_ref, acked_at = clock_timestamp() + interval '1 hour' "
            "WHERE tenant_id = %s AND holding_id = %s",
            (T, sh_hold["holding_id"]),
        )
        shield_client = self.client(SHIELD_SEAT)
        mark = self._mark()
        r_sh = _post_resolve(shield_client, task_shield, "Shield seat should not close")
        self.assertEqual(r_sh.status_code, 403, r_sh.text)
        self.assertEqual(self._staged_since(mark), [])

        # Missing task -> 404, zero staged rows.
        desk_client = self.client(DESK)
        colleague_client = self.client(COLLEAGUE)
        r_404 = _post_resolve(desk_client, str(uuid.uuid4()), "Missing task")
        self.assertEqual(r_404.status_code, 404)
        self.assertEqual(self._staged_since(mark), [])

        # Concurrent double close while winner blocks on spine.tenants FOR UPDATE:
        # loser waits on spine.notices, then receives colleague-already-closed 409.
        blocker = self.gate.info.backend_pid
        with ThreadPoolExecutor(max_workers=2) as pool:
            with self.gate.transaction():
                self.gate.execute(
                    "SELECT tenant_id FROM spine.tenants WHERE tenant_id = %s FOR UPDATE",
                    (T,),
                )
                j1 = pool.submit(_post_resolve, desk_client, task_race, "Desk closed first")
                w1 = self._wait_blocked(j1, blocker, "spine.tenants")
                j2 = pool.submit(_post_resolve, colleague_client, task_race, "Colleague second")
                self._wait_blocked(j2, w1[0], "spine.notices")
            r1 = j1.result(timeout=25)
            r2 = j2.result(timeout=25)

        self.assertEqual(r1.status_code, 200, r1.text)
        self.assertEqual(r2.status_code, 409, r2.text)
        self.assertNotEqual(r2.json()["detail"], TIME_DETAIL)
        self.assertIn("was already closed at", r2.json()["detail"])
        self.assertIn(DESK, r2.json()["detail"])
        # Exactly 2 staged rows total (winner's claim + winner's access).
        staged = self._staged_since(mark)
        self.assertEqual(
            [(r[1], r[4].get("scope")) for r in staged],
            [("restore_reach.resolved", None), ("access.member_view", "console.resolve_escalation")],
        )


class AttackR2_7a_HandoverCloseAppealProofExportVerify(_R2Base):
    """Full end-to-end lifecycle with appeal row present, blocked handover,
    blocked Close, fold_staging, local TSA anchor, export_card, and offline
    verify_export."""

    def test_full_lifecycle_folds_anchors_and_verifies_offline(self):
        self._seat(PRIMARY, "R2 Own Primary")
        self._seat(BACKUP, "R2 Own Backup")
        self.roster(READER, PRIMARY, BACKUP)
        card, notice, (member,) = self.two_people(("e2e-x",), owner=campus.DUTY)
        self.end_and_sweep(self.gate)
        task_id = self.owed(notice, READER)[member]["task_id"]
        report_id = self._seed_report(card)
        appeal.open_appeal(
            self.gate,
            tenant_id=T,
            by=None,
            report_id=report_id,
            words="Fictional appeal active during export test.",
        )

        # Depart primary -> worker hands over to backup.
        self.leave(PRIMARY)
        worker._sweep(self.gate, tenant_id=T, now=campus.NOW)
        old_h, live_h = self.holdings(task_id)
        self.assertEqual(old_h["ended_at"], live_h["assigned_at"])
        self.assertEqual(live_h["holder_ref"], BACKUP)

        # Backup closes via real HTTP endpoint.
        backup_client = self.client(BACKUP)
        reply = _post_resolve(backup_client, task_id, "Reached by phone after handover")
        self.assertEqual(reply.status_code, 200, reply.text)
        resolved_at = campus._at(reply.json()["resolved_at"])
        self.assertGreaterEqual(resolved_at, live_h["assigned_at"])

        # Fold, anchor with local TSA, export, and verify offline.
        folded = fold_staging(self.gate, tenant_id=T)
        self.assertEqual(folded["quarantined"], 0)
        self.assertGreater(folded["sealed"], 0)
        with tempfile.TemporaryDirectory() as tmpdir:
            local_tsa._generate_local_tsa(tmpdir, name="AttackR2 TSA")
            sign = local_tsa_signer(tmpdir)
            ca_pem = sign.pin
            checkpoint_card(
                self.gate, tenant_id=T, card_id=card, sign=sign, trusted_ca_pem=ca_pem
            )
            checkpoint_tenant(self.gate, tenant_id=T, sign=sign, trusted_ca_pem=ca_pem)
            bundle = export_card(self.gate, tenant_id=T, card_id=card)
            out_path = os.path.join(tmpdir, "bundle.json")
            write_export(out_path, bundle)
            res = verify_export(read_export(out_path), trusted_ca_pem=ca_pem)
        self.assertTrue(res.ok, res)
        literals = [e["literal"] for e in bundle["events"]]
        self.assertIn("restore_reach.opened", literals)
        self.assertIn("restore_reach.resolved", literals)
        self.assertLess(
            literals.index("restore_reach.opened"),
            literals.index("restore_reach.resolved"),
        )


if __name__ == "__main__":
    unittest.main()
