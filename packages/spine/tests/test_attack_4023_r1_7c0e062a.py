"""Adversarial live PG18 attack suite for draft PR #4023 (head 7c0e062a).

Exercises every added/altered query, update, scrub, metadata lookup, race,
retention shield, real worker beat, console read, and member receipt return
directly under unprivileged `spine_app` (`NOSUPERUSER NOBYPASSRLS`,
`FORCE ROW LEVEL SECURITY`) with strictly fictional campus/people (`example.edu`)
and in-process fake wires (`LocalFakeReceiver`, `LocalFakeMail`, `wire="fake"`).
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import threading
import time
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

# Isolate PG18 worker before importing any `packages.spine` module.
os.environ.setdefault("SPINE_TEST_WORKER", "5845")

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import psycopg  # noqa: E402
from psycopg import sql  # noqa: E402

from packages.spine import appeal, retention, worker  # noqa: E402
from packages.spine.intake import damper, worker as intake_worker  # noqa: E402
from packages.spine.store import envelope  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000004023"
PW = "meridian-sandbox"
APP_PW = "attack-4023-r1-app-pw"
DEAN, OPS, OKAFOR = "dean-rivera", "ops-lead", "r-okafor"
SHIELD_SEAT = "shield-officer"
EP_PRIMARY = "+12015550171"
EP_BACKUP = "+12015550172"
ALARM = "There is smoke in the east stairwell."
ALARM_ALT = "There is a gas leak in the west stairwell."
FULL = {"unverified_per_window": 1, "window_seconds": 3600}
BOUND = 30


class LocalFakeReceiver:
    """In-process SMS receiver double (`wire='fake'`, zero external contact)."""

    wire = "fake"

    def __init__(self) -> None:
        self.sent: list[dict[str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append({
            "endpoint": endpoint,
            "body": body,
            "client_ref": client_ref,
        })
        return f"SM-{client_ref[:8]}"


class LocalFakeMail:
    """In-process mail receiver double (`wire='fake'`, zero external contact)."""

    wire = "fake"

    def __init__(self) -> None:
        self.sent: list[dict[str, str]] = []

    def send(self, *, endpoint: str, subject: str, body: str, client_ref: str) -> str:
        self.sent.append({
            "endpoint": endpoint,
            "subject": subject,
            "body": body,
            "client_ref": client_ref,
        })
        return f"EM-{client_ref[:8]}"


def _after_hours(_at=None) -> str:
    return "after_hours"


def _run_thread(fn):
    box: dict[str, object] = {}

    def target() -> None:
        try:
            box["result"] = fn()
        except BaseException as exc:  # noqa: BLE001
            box["error"] = exc

    t = threading.Thread(target=target, daemon=True)
    t.start()
    return t, box


def _join_thread(case: unittest.TestCase, t: threading.Thread, box: dict):
    t.join(BOUND)
    case.assertFalse(t.is_alive(), "concurrent worker thread timed out")
    if "error" in box:
        raise box["error"]  # type: ignore[misc]
    return box.get("result")


def _wait_for_lock_waiters(admin_conn, expected_count: int) -> None:
    deadline = time.monotonic() + BOUND
    while time.monotonic() < deadline:
        row = admin_conn.execute(
            "SELECT count(*) FROM pg_stat_activity "
            "WHERE wait_event_type = 'Lock' AND pid <> pg_backend_pid()"
        ).fetchone()
        if row is not None and row[0] >= expected_count:
            return
        time.sleep(0.03)
    raise AssertionError(
        f"expected at least {expected_count} lock-waiting backend(s) within {BOUND}s"
    )


class PR4023AdversarialAttack(unittest.TestCase):
    """Live PG18 attack suite running product doors and workers as `spine_app`."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        cls.admin.execute(
            sql.SQL("ALTER ROLE spine_app LOGIN PASSWORD {}").format(
                sql.Literal(APP_PW)
            )
        )
        cls.addClassCleanup(
            cls.admin.execute, "ALTER ROLE spine_app NOLOGIN PASSWORD NULL"
        )

        # Seed second fictional campus for cross-tenant RLS probes.
        cls.admin.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
            "VALUES (%s, 'attack-4023-b', 'Attack 4023 Campus B', true) "
            "ON CONFLICT (tenant_id) DO NOTHING",
            (T2,),
        )
        cls.admin.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
        cls.admin.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
            "VALUES (%s, 'b-desk', 'Campus B Desk', crypt(%s, gen_salt('bf'))) "
            "ON CONFLICT DO NOTHING",
            (T2, PW),
        )
        cls.admin.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        cls.app_dsn = (
            f"postgresql://spine_app:{APP_PW}@127.0.0.1:{db_util.PORT}/postgres"
        )
        env = mock.patch.dict(
            os.environ,
            {
                "SPINE_DATABASE_URL": cls.app_dsn,
                "SPINE_TENANT_ID": T1,
                "SPINE_SESSION_SECRET": "attack-4023-r1-session-secret",
                "SPINE_RECEIPT_KEY": "attack-4023-r1-receipt-key",
            },
        )
        env.start()
        cls.addClassCleanup(env.stop)

        cls.app = cls._new_app_conn(T1)
        cls.addClassCleanup(cls.app.close)

        from fastapi.testclient import TestClient
        from packages.spine.api.app import app

        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)

    @classmethod
    def _new_app_conn(cls, tenant_id: str = T1):
        conn = psycopg.connect(cls.app_dsn, autocommit=True)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        return conn

    def setUp(self) -> None:
        os.environ["SPINE_TENANT_ID"] = T1
        self.client.cookies.clear()
        self.enterContext(
            mock.patch.dict(
                damper.ADMISSION, {"unverified_per_window": 500, "window_seconds": 60}
            )
        )
        self._reset_tenant_rows(T1)
        self._reset_tenant_rows(T2)
        damper._reset_claim_turns()

    def _reset_tenant_rows(self, tenant_id: str) -> None:
        """Reset mutable operational rows for clean per-test state."""
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "UPDATE spine.tenants SET synthetic = true WHERE tenant_id = %s",
                (tenant_id,),
            )
            cur.execute(
                "DELETE FROM intake_meta.content_keys WHERE tenant_id = %s",
                (tenant_id,),
            )
            cur.execute(
                "DELETE FROM spine.intake_overflow WHERE tenant_id = %s",
                (tenant_id,),
            )
            cur.execute(
                "DELETE FROM spine.staging_quarantine WHERE tenant_id = %s",
                (tenant_id,),
            )

    def _q_admin(self, query: str, *params, tenant: str = T1):
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
            cur.execute(query, params)
            return cur.fetchall() if cur.description else []

    def _q_app(self, query: str, *params, tenant: str = T1):
        with self.app.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
            cur.execute(query, params)
            return cur.fetchall() if cur.description else []

    def _sign_in(self, handle: str, client=None) -> None:
        c = client or self.client
        c.cookies.clear()
        r = c.post(
            "/api/console/session/login",
            json={"handle": handle, "password": PW},
        )
        self.assertEqual(r.status_code, 200, r.text)

    def _as(self, handle: str, method: str, path: str, body=None, client=None):
        c = client or self.client
        self._sign_in(handle, client=c)
        r = c.request(method, path, json=body)
        c.cookies.clear()
        return r

    def _report(self, tag: str, words: str | None = None) -> dict:
        self.client.cookies.clear()
        r = self.client.post(
            "/api/reports",
            json={
                "reporter_ref": f"{tag}@example.edu",
                "content_text": words or f"Fictional stairwell latch broken at {tag}.",
            },
        )
        self.assertEqual(r.status_code, 200, r.text)
        out = r.json()
        self.assertEqual(out["disposition"], "admitted", out)
        return out

    def _not_campus(self, seat: str, card_id: str) -> None:
        r = self._as(
            seat,
            "POST",
            f"/api/console/cards/{card_id}/not-campus",
            {"reason": "Fictional: outside campus property."},
        )
        self.assertEqual(r.status_code, 200, r.text)

    def _reopen(self, seat: str, card_id: str) -> None:
        r = self._as(
            seat,
            "POST",
            f"/api/console/cards/{card_id}/reopen",
            {"reason": "Fictional: supervisor found this is campus property."},
        )
        self.assertEqual(r.status_code, 200, r.text)

    def _queue_urgent_challenge(
        self, receipt: str, words: str = ALARM, *, via_receipt_form: bool = False
    ) -> tuple[str, datetime, datetime]:
        self.client.cookies.clear()
        with mock.patch.dict(damper.ADMISSION, FULL):
            if via_receipt_form:
                r = self.client.post(
                    f"/r/{receipt}",
                    data={"why": words},
                    headers={"Content-Type": "application/x-www-form-urlencoded"},
                )
                self.assertEqual(r.status_code, 200, r.text)
                self.assertIn("waiting in line", r.text)
            else:
                r = self.client.post(
                    "/api/reports",
                    json={"content_text": words, "appeal": {"receipt": receipt}},
                )
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(r.json()["disposition"], "queued", r.text)
        [(oid, queued_at, sent)] = self._q_app(
            "SELECT overflow_id::text, enqueued_at, "
            "(payload->'provenance'->>'time')::timestamptz "
            "FROM spine.intake_overflow WHERE tenant_id = %s AND drained_at IS NULL "
            "ORDER BY enqueued_at DESC LIMIT 1",
            T1,
        )
        return oid, queued_at, sent

    def _quarantine_via_real_drain(self, *, fail_via_synthetic: bool = False) -> str:
        if fail_via_synthetic:
            self._q_admin(
                "UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", T1
            )
            try:
                res = intake_worker.drain_tick(self.app, tenant_id=T1)
                self.assertEqual(res["drained"], 0)
            finally:
                self._q_admin(
                    "UPDATE spine.tenants SET synthetic = true WHERE tenant_id = %s", T1
                )
        else:
            with mock.patch.object(appeal, "open_appeal", side_effect=appeal.NotYours):
                res = intake_worker.drain_tick(self.app, tenant_id=T1)
                self.assertEqual(res["drained"], 0)
        listed = self._as(OKAFOR, "GET", "/api/console/quarantine")
        self.assertEqual(listed.status_code, 200, listed.text)
        items = listed.json()["quarantined"]
        self.assertGreaterEqual(len(items), 1)
        return items[0]["quarantine_id"]

    def _quarantine_has_words(self, qid: str, needle: str = ALARM) -> bool:
        [(has_words,)] = self._q_app(
            "SELECT position(%s in staging_row::text) > 0 "
            "FROM spine.staging_quarantine WHERE tenant_id = %s AND quarantine_id = %s",
            needle,
            T1,
            qid,
        )
        return bool(has_words)

    def _set_oncall(self, primary: str = OKAFOR, backup: str = DEAN) -> None:
        r = self._as(
            DEAN,
            "PUT",
            "/api/console/oncall/roster",
            {
                "primary_ref": primary,
                "primary_endpoint": EP_PRIMARY,
                "backup_ref": backup,
                "backup_endpoint": EP_BACKUP,
            },
        )
        self.assertEqual(r.status_code, 200, r.text)

    def _setup_retention_due(self, tag: str, card_id: str) -> datetime:
        t0 = datetime.now(timezone.utc) - timedelta(days=2)
        existing = self._q_app(
            "SELECT policy_id FROM spine.retention_policies "
            "WHERE tenant_id = %s AND superseded_at IS NULL LIMIT 1",
            T1,
        )
        if not existing:
            retention.establish_retention_policy(
                self.app,
                tenant_id=T1,
                policy_ref="fictional-60s",
                retention_seconds=60,
                established_by=SHIELD_SEAT,
                now=t0,
            )
        envelope.ensure_envelope(
            self.app,
            tenant_id=T1,
            person_ref=f"{tag}@example.edu",
            data_class="report_content",
            card_id=card_id,
        )
        return datetime.now(timezone.utc) + timedelta(days=1)

    # ── 1. Direct `spine_app` RLS & permission enforcement ───────────────
    def test_01_spine_app_role_and_rls_enforced_across_recovery_lifecycle(self) -> None:
        [(cu, su, is_super, bypass)] = self._q_app(
            "SELECT current_user, session_user, r.rolsuper, r.rolbypassrls "
            "FROM pg_roles r WHERE r.rolname = current_user"
        )
        self.assertEqual(cu, "spine_app")
        self.assertEqual(su, "spine_app")
        self.assertFalse(is_super)
        self.assertFalse(bypass)

        for tbl in (
            "staging_quarantine",
            "intake_overflow",
            "appeals",
            "appeal_clocks",
            "event_staging",
            "events",
            "reports",
            "cards",
        ):
            [(rls, force_rls)] = self._q_app(
                "SELECT c.relrowsecurity, c.relforcerowsecurity "
                "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'spine' AND c.relname = %s",
                tbl,
            )
            self.assertTrue(rls, f"RLS disabled on spine.{tbl}")
            self.assertTrue(force_rls, f"FORCE RLS disabled on spine.{tbl}")

        # Full recovery lifecycle (overflowed -> purged -> re-queued -> drained) as spine_app.
        mine = self._report("atk01-rls")
        self._not_campus(DEAN, mine["card_id"])
        oid0, queued_at, sent = self._queue_urgent_challenge(mine["receipt"])
        q1 = self._quarantine_via_real_drain(fail_via_synthetic=True)

        with mock.patch.dict(damper.ADMISSION, FULL):
            r1 = self._as(
                OKAFOR,
                "POST",
                f"/api/console/quarantine/{q1}/readmit",
                {"reason": "Fictional: synthetic flag restored."},
            )
        self.assertEqual(r1.status_code, 200, r1.text)
        self.assertEqual(r1.json()["disposition"], "overflowed")
        oid1 = r1.json()["overflow_id"]

        # Cross-tenant isolation: Campus B cannot read or readmit Campus A's row.
        b_conn = self._new_app_conn(T2)
        self.addCleanup(b_conn.close)
        with self.assertRaises(LookupError):
            damper.readmit_quarantined(
                b_conn,
                tenant_id=T2,
                quarantine_id=q1,
                operator_ref="b-desk",
                reason="Fictional cross-tenant probe.",
            )

        # Drain oid1 into quarantine q2, purge oid0 & oid1 (maintenance), then recover as spine_app.
        q2 = self._quarantine_via_real_drain(fail_via_synthetic=True)
        fold_staging(self.app, tenant_id=T1)
        self._q_admin(
            "DELETE FROM spine.intake_overflow WHERE tenant_id = %s "
            "AND overflow_id IN (%s, %s)",
            T1,
            oid0,
            oid1,
        )

        # Cross-tenant tampered recovery link pointing from Campus B to Campus A's q1 must fail closed.
        [(q2_row,)] = self._q_app(
            "SELECT staging_row FROM spine.staging_quarantine "
            "WHERE tenant_id = %s AND quarantine_id = %s",
            T1,
            q2,
        )
        [(b_qid,)] = self._q_admin(
            "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) "
            "VALUES (%s, %s, 'cross-tenant probe') RETURNING quarantine_id::text",
            T2,
            json.dumps(q2_row),
            tenant=T2,
        )
        with self.assertRaises(ValueError):
            damper.readmit_quarantined(
                b_conn,
                tenant_id=T2,
                quarantine_id=b_qid,
                operator_ref="b-desk",
                reason="Fictional cross-tenant link probe.",
            )
        # Campus A's q1 words are untouched by Campus B's failed probe.
        self.assertTrue(self._quarantine_has_words(q1))

        # Now legitimately restore q2 in Campus A via spine_app -> admitted + both copies scrubbed.
        r2 = self._as(
            DEAN,
            "POST",
            f"/api/console/quarantine/{q2}/readmit",
            {"reason": "Fictional: final restore under spine_app."},
        )
        self.assertEqual(r2.status_code, 200, r2.text)
        self.assertEqual(r2.json()["disposition"], "admitted")
        self.assertFalse(self._quarantine_has_words(q1))
        self.assertFalse(self._quarantine_has_words(q2))
        [(started_at,)] = self._q_app(
            "SELECT ac.started_at FROM spine.appeal_clocks ac "
            "JOIN spine.appeals a USING (tenant_id, appeal_id) "
            "WHERE ac.tenant_id = %s AND a.concerns->>'report_id' = %s",
            T1,
            mine["report_id"],
        )
        self.assertEqual(started_at, sent)
        self.assertEqual(fold_staging(self.app, tenant_id=T1)["quarantined"], 0)

    # ── 2. First wait preservation, partial/3-hop purge, ambiguous refusals ─
    def test_02_original_wait_partial_purge_and_ambiguous_history_refusals(self) -> None:
        # (a) Partial chronological purge: oldest row O0 purged, retry O1 retained.
        mine = self._report("atk02-partial")
        self._not_campus(DEAN, mine["card_id"])
        oid0, queued_at, sent = self._queue_urgent_challenge(mine["receipt"])
        q1 = self._quarantine_via_real_drain(fail_via_synthetic=True)
        with mock.patch.dict(damper.ADMISSION, FULL):
            r1 = self._as(
                OKAFOR,
                "POST",
                f"/api/console/quarantine/{q1}/readmit",
                {"reason": "Fictional: first retry."},
            )
        self.assertEqual(r1.status_code, 200, r1.text)
        oid1 = r1.json()["overflow_id"]
        q2 = self._quarantine_via_real_drain(fail_via_synthetic=True)

        # Fold O0's throttle, purge ONLY O0 (chronological maintenance).
        fold_staging(self.app, tenant_id=T1)
        self._q_admin(
            "DELETE FROM spine.intake_overflow WHERE tenant_id = %s AND overflow_id = %s",
            T1,
            oid0,
        )
        with mock.patch.dict(damper.ADMISSION, FULL):
            r2 = self._as(
                DEAN,
                "POST",
                f"/api/console/quarantine/{q2}/readmit",
                {"reason": "Fictional: second retry after O0 purged."},
            )
        self.assertEqual(r2.status_code, 200, r2.text)
        self.assertEqual(r2.json()["disposition"], "overflowed")
        oid2 = r2.json()["overflow_id"]
        [(kept_enq,)] = self._q_app(
            "SELECT enqueued_at FROM spine.intake_overflow "
            "WHERE tenant_id = %s AND overflow_id = %s",
            T1,
            oid2,
        )
        self.assertEqual(kept_enq, queued_at)

        # Three-hop chain (q1 -> q2 -> q3), purge ALL THREE finished rows, then admit.
        q3 = self._quarantine_via_real_drain(fail_via_synthetic=True)
        self._q_admin(
            "DELETE FROM spine.intake_overflow WHERE tenant_id = %s AND overflow_id IN (%s, %s)",
            T1,
            oid1,
            oid2,
        )
        r3 = self._as(
            OKAFOR,
            "POST",
            f"/api/console/quarantine/{q3}/readmit",
            {"reason": "Fictional: third-hop direct admission."},
        )
        self.assertEqual(r3.status_code, 200, r3.text)
        self.assertEqual(r3.json()["disposition"], "admitted")
        for qid in (q1, q2, q3):
            self.assertFalse(self._quarantine_has_words(qid))
        [(started_at,)] = self._q_app(
            "SELECT ac.started_at FROM spine.appeal_clocks ac "
            "JOIN spine.appeals a USING (tenant_id, appeal_id) "
            "WHERE ac.tenant_id = %s AND a.concerns->>'report_id' = %s",
            T1,
            mine["report_id"],
        )
        self.assertEqual(started_at, sent)

        # (b) Ambiguous history: duplicate throttle event in event_staging after purge -> 409.
        mine2 = self._report("atk02-ambig")
        self._not_campus(DEAN, mine2["card_id"])
        dup_oid, _, _ = self._queue_urgent_challenge(mine2["receipt"], words=ALARM_ALT)
        dup_q = self._quarantine_via_real_drain(fail_via_synthetic=True)
        [(orig_payload, orig_created)] = self._q_app(
            "SELECT payload, created_at FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'degrade.entered' "
            "AND payload->>'overflow_id' = %s",
            T1,
            dup_oid,
        )
        self._q_admin(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload, created_at) "
            "VALUES (%s, NULL, 'degrade.entered', %s, %s)",
            T1,
            json.dumps(orig_payload),
            orig_created,
        )
        self._q_admin(
            "DELETE FROM spine.intake_overflow WHERE tenant_id = %s AND overflow_id = %s",
            T1,
            dup_oid,
        )
        r_dup = self._as(
            OKAFOR,
            "POST",
            f"/api/console/quarantine/{dup_q}/readmit",
            {"reason": "Fictional: ambiguous duplicate throttle probe."},
        )
        self.assertEqual(r_dup.status_code, 409, r_dup.text)
        # Quarantine row stayed open after rollback.
        [(rec_at,)] = self._q_app(
            "SELECT reconciled_at FROM spine.staging_quarantine "
            "WHERE tenant_id = %s AND quarantine_id = %s",
            T1,
            dup_q,
        )
        self.assertIsNone(rec_at)

        # (c) Tampered metadata (self-cycle in _appeal_recovery) -> 409 and rollback.
        mine3 = self._report("atk02-cycle")
        self._not_campus(DEAN, mine3["card_id"])
        cyc_oid, _, _ = self._queue_urgent_challenge(mine3["receipt"])
        cyc_q = self._quarantine_via_real_drain(fail_via_synthetic=True)
        self._q_admin(
            "UPDATE spine.staging_quarantine SET staging_row = jsonb_set("
            "staging_row, '{payload,_appeal_recovery}', %s::jsonb) "
            "WHERE tenant_id = %s AND quarantine_id = %s",
            json.dumps({"quarantine_id": cyc_q, "overflow_id": cyc_oid}),
            T1,
            cyc_q,
        )
        r_cyc = self._as(
            OKAFOR,
            "POST",
            f"/api/console/quarantine/{cyc_q}/readmit",
            {"reason": "Fictional: self-cycle probe."},
        )
        self.assertEqual(r_cyc.status_code, 409, r_cyc.text)
        [(cyc_rec,)] = self._q_app(
            "SELECT reconciled_at FROM spine.staging_quarantine "
            "WHERE tenant_id = %s AND quarantine_id = %s",
            T1,
            cyc_q,
        )
        self.assertIsNone(cyc_rec)

    # ── 3. Saturated overflow recovery -> due retention sweep -> drain ───
    def test_03_saturated_overflow_recovery_holds_due_retention_before_and_after_drain(
        self,
    ) -> None:
        mine = self._report("atk03-ret")
        self._not_campus(DEAN, mine["card_id"])
        due = self._setup_retention_due("atk03-ret", mine["card_id"])
        _, queued_at, sent = self._queue_urgent_challenge(mine["receipt"])
        q1 = self._quarantine_via_real_drain(fail_via_synthetic=True)

        # Sweep while quarantined: held by set-aside appeal (report unshredded).
        s1 = retention.sweep_retention(self.app, tenant_id=T1, now=due)
        self.assertIn(
            (mine["report_id"], ["active_appeal"]),
            [(d["report_id"], d["reasons"]) for d in s1["held_details"]],
            s1,
        )
        [(dek_shredded_1,)] = self._q_app(
            "SELECT shredded_at FROM spine.dek_registry "
            "WHERE tenant_id = %s AND card_id = %s AND data_class = 'report_content'",
            T1,
            mine["card_id"],
        )
        self.assertIsNone(dek_shredded_1)

        # Restore under saturated cap -> overflowed (q1 reconciled, O2 waiting).
        with mock.patch.dict(damper.ADMISSION, FULL):
            restored = self._as(
                OKAFOR,
                "POST",
                f"/api/console/quarantine/{q1}/readmit",
                {"reason": "Fictional: restore while window saturated."},
            )
        self.assertEqual(restored.status_code, 200, restored.text)
        self.assertEqual(restored.json()["disposition"], "overflowed")

        # Sweep AFTER overflowed readmit and BEFORE drain: MUST STILL HOLD via O2!
        s2 = retention.sweep_retention(self.app, tenant_id=T1, now=due)
        self.assertIn(
            (mine["report_id"], ["waiting_alarm"]),
            [(d["report_id"], d["reasons"]) for d in s2["held_details"]],
            s2,
        )
        # Original report words and DEK still intact.
        [(orig_words,)] = self._q_app(
            "SELECT content_text FROM spine.reports WHERE tenant_id = %s AND report_id = %s",
            T1,
            mine["report_id"],
        )
        self.assertIn("atk03-ret", orig_words)
        [(dek_shredded_2,)] = self._q_app(
            "SELECT shredded_at FROM spine.dek_registry "
            "WHERE tenant_id = %s AND card_id = %s AND data_class = 'report_content'",
            T1,
            mine["card_id"],
        )
        self.assertIsNone(dek_shredded_2)

        # Now drain O2 -> attaches appeal + emergency, keeps clock, scrubs q1.
        self.assertEqual(intake_worker.drain_tick(self.app, tenant_id=T1)["drained"], 1)
        self.assertFalse(self._quarantine_has_words(q1))
        [(aid, started_at)] = self._q_app(
            "SELECT a.appeal_id::text, ac.started_at "
            "FROM spine.appeals a JOIN spine.appeal_clocks ac USING (tenant_id, appeal_id) "
            "WHERE a.tenant_id = %s AND a.concerns->>'report_id' = %s",
            T1,
            mine["report_id"],
        )
        self.assertEqual(started_at, sent)

        # Sweep AFTER drain: MUST STILL HOLD via active_appeal and remain unshredded.
        s3 = retention.sweep_retention(self.app, tenant_id=T1, now=due)
        self.assertTrue(
            any(
                d["report_id"] == mine["report_id"] and "active_appeal" in d["reasons"]
                for d in s3["held_details"]
            ),
            s3,
        )
        [(dek_shredded_3,)] = self._q_app(
            "SELECT shredded_at FROM spine.dek_registry "
            "WHERE tenant_id = %s AND card_id = %s AND data_class = 'report_content'",
            T1,
            mine["card_id"],
        )
        self.assertIsNone(dek_shredded_3)

    # ── 4. Unfixed set-aside cause (tenants.synthetic = false) ───────────
    def test_04_unfixed_cause_rolls_back_keeps_quarantine_open_and_preserves_shield(
        self,
    ) -> None:
        mine = self._report("atk04-unfixed")
        self._not_campus(DEAN, mine["card_id"])
        due = self._setup_retention_due("atk04-unfixed", mine["card_id"])
        self._queue_urgent_challenge(mine["receipt"])

        # Keep tenants.synthetic = false across drain AND readmit attempts.
        self._q_admin(
            "UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", T1
        )
        try:
            self.assertEqual(
                intake_worker.drain_tick(self.app, tenant_id=T1)["drained"], 0
            )
            listed = self._as(OKAFOR, "GET", "/api/console/quarantine")
            self.assertEqual(listed.status_code, 200, listed.text)
            [entry] = listed.json()["quarantined"]
            q1 = entry["quarantine_id"]

            before_counts = self._q_app(
                "SELECT "
                "(SELECT count(*) FROM spine.appeals WHERE tenant_id = %s), "
                "(SELECT count(*) FROM spine.intake_overflow WHERE tenant_id = %s AND drained_at IS NULL), "
                "(SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s)",
                T1,
                T1,
                T1,
            )

            # Both headroom and saturated readmit must refuse 409 and roll back cleanly.
            r_room = self._as(
                OKAFOR,
                "POST",
                f"/api/console/quarantine/{q1}/readmit",
                {"reason": "Fictional: premature readmit with headroom."},
            )
            self.assertEqual(r_room.status_code, 409, r_room.text)
            with mock.patch.dict(damper.ADMISSION, FULL):
                r_full = self._as(
                    OKAFOR,
                    "POST",
                    f"/api/console/quarantine/{q1}/readmit",
                    {"reason": "Fictional: premature readmit while full."},
                )
            self.assertEqual(r_full.status_code, 409, r_full.text)

            after_counts = self._q_app(
                "SELECT "
                "(SELECT count(*) FROM spine.appeals WHERE tenant_id = %s), "
                "(SELECT count(*) FROM spine.intake_overflow WHERE tenant_id = %s AND drained_at IS NULL), "
                "(SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s)",
                T1,
                T1,
                T1,
            )
            self.assertEqual(after_counts, before_counts)
            [(rec_at, rec_by, rec_why)] = self._q_app(
                "SELECT reconciled_at, reconciled_by, reconciled_reason "
                "FROM spine.staging_quarantine WHERE tenant_id = %s AND quarantine_id = %s",
                T1,
                q1,
            )
            self.assertEqual((rec_at, rec_by, rec_why), (None, None, None))
            self.assertTrue(self._quarantine_has_words(q1))

            # Retention shield MUST stay intact while cause is unfixed.
            s = retention.sweep_retention(self.app, tenant_id=T1, now=due)
            self.assertIn(
                (mine["report_id"], ["active_appeal"]),
                [(d["report_id"], d["reasons"]) for d in s["held_details"]],
                s,
            )
            [(dek_shredded,)] = self._q_app(
                "SELECT shredded_at FROM spine.dek_registry "
                "WHERE tenant_id = %s AND card_id = %s AND data_class = 'report_content'",
                T1,
                mine["card_id"],
            )
            self.assertIsNone(dek_shredded)
        finally:
            self._q_admin(
                "UPDATE spine.tenants SET synthetic = true WHERE tenant_id = %s", T1
            )

        # Once fixed, readmit succeeds cleanly.
        r_ok = self._as(
            OKAFOR,
            "POST",
            f"/api/console/quarantine/{q1}/readmit",
            {"reason": "Fictional: cause fixed."},
        )
        self.assertEqual(r_ok.status_code, 200, r_ok.text)
        self.assertEqual(r_ok.json()["disposition"], "admitted")

    # ── 5. Concurrent races held open by construction (lock holds) ───────
    def test_05a_concurrent_double_readmit_one_wins_one_409_zero_double_duty(
        self,
    ) -> None:
        mine = self._report("atk05a-race")
        self._not_campus(DEAN, mine["card_id"])
        self._queue_urgent_challenge(mine["receipt"])
        q1 = self._quarantine_via_real_drain(fail_via_synthetic=True)

        # Hold `member_web` advisory lock so thread 1 blocks deterministically after taking Q1 CAS lock.
        blocker = self._new_app_conn(T1)
        self.addCleanup(blocker.close)
        c1_conn = self._new_app_conn(T1)
        c2_conn = self._new_app_conn(T1)
        self.addCleanup(c1_conn.close)
        self.addCleanup(c2_conn.close)

        with blocker.transaction():
            blocker.execute(
                "SELECT pg_advisory_xact_lock(hashtext(%s))",
                (f"{T1}:member_web",),
            )
            t1, b1 = _run_thread(
                lambda: damper.readmit_quarantined(
                    c1_conn,
                    tenant_id=T1,
                    quarantine_id=q1,
                    operator_ref=OKAFOR,
                    reason="Fictional: seat 1 click.",
                )
            )
            _wait_for_lock_waiters(self.admin, 1)
            t2, b2 = _run_thread(
                lambda: damper.readmit_quarantined(
                    c2_conn,
                    tenant_id=T1,
                    quarantine_id=q1,
                    operator_ref=DEAN,
                    reason="Fictional: seat 2 click.",
                )
            )
            _wait_for_lock_waiters(self.admin, 2)

        # Blocker committed -> released lock; exactly one succeeds, one fails ValueError.
        outcomes = []
        errors = []
        for t, b in ((t1, b1), (t2, b2)):
            try:
                outcomes.append(_join_thread(self, t, b))
            except ValueError as exc:
                errors.append(str(exc))
        self.assertEqual(len(outcomes), 1, (outcomes, errors))
        self.assertEqual(len(errors), 1, (outcomes, errors))
        self.assertEqual(outcomes[0]["disposition"], "admitted")
        self.assertIn("already re-admitted", errors[0])
        self.assertIn(OKAFOR, errors[0])

        # Exactly one appeal and one emergency report born.
        appeals = self._q_app(
            "SELECT appeal_id::text FROM spine.appeals "
            "WHERE tenant_id = %s AND concerns->>'report_id' = %s",
            T1,
            mine["report_id"],
        )
        self.assertEqual(len(appeals), 1)
        emergencies = self._q_app(
            "SELECT report_id::text FROM spine.reports "
            "WHERE tenant_id = %s AND provenance->'contest'->>'report_id' = %s",
            T1,
            mine["report_id"],
        )
        self.assertEqual(len(emergencies), 1)
        self.assertFalse(self._quarantine_has_words(q1))

    def test_05b_concurrent_readmit_vs_retention_sweep_and_drain_tick(self) -> None:
        mine = self._report("atk05b-race")
        self._not_campus(DEAN, mine["card_id"])
        due = self._setup_retention_due("atk05b-race", mine["card_id"])
        self._queue_urgent_challenge(mine["receipt"])
        q1 = self._quarantine_via_real_drain(fail_via_synthetic=True)

        blocker = self._new_app_conn(T1)
        self.addCleanup(blocker.close)
        r_conn = self._new_app_conn(T1)
        self.addCleanup(r_conn.close)

        # Hold member_web SHARED (as sweep_retention does) while readmit waits to commit overflowed.
        with mock.patch.dict(damper.ADMISSION, FULL):
            with blocker.transaction():
                blocker.execute(
                    "SELECT pg_advisory_xact_lock_shared(hashtext(%s))",
                    (f"{T1}:member_web",),
                )
                t_readmit, b_readmit = _run_thread(
                    lambda: damper.readmit_quarantined(
                        r_conn,
                        tenant_id=T1,
                        quarantine_id=q1,
                        operator_ref=OKAFOR,
                        reason="Fictional: racing retention sweep.",
                    )
                )
                _wait_for_lock_waiters(self.admin, 1)
                # While readmit is blocked on member_web EXCL, a concurrent drain_tick skips cleanly
                # and retention sweep still sees Q1 unreconciled (this report stays unshredded!).
                retention.sweep_retention(self.app, tenant_id=T1, now=due)
                [(dek_mid,)] = self._q_app(
                    "SELECT shredded_at FROM spine.dek_registry "
                    "WHERE tenant_id = %s AND card_id = %s AND data_class = 'report_content'",
                    T1,
                    mine["card_id"],
                )
                self.assertIsNone(dek_mid)
                drain_mid = intake_worker.drain_tick(self.app, tenant_id=T1)
                self.assertEqual(drain_mid["drained"], 0)
            res = _join_thread(self, t_readmit, b_readmit)
        self.assertEqual(res["disposition"], "overflowed")

        # Immediately after readmit commits, retention sweep STILL holds via waiting_alarm.
        sweep_after = retention.sweep_retention(self.app, tenant_id=T1, now=due)
        self.assertIn(
            (mine["report_id"], ["waiting_alarm"]),
            [(d["report_id"], d["reasons"]) for d in sweep_after["held_details"]],
            sweep_after,
        )
        [(dek_after,)] = self._q_app(
            "SELECT shredded_at FROM spine.dek_registry "
            "WHERE tenant_id = %s AND card_id = %s AND data_class = 'report_content'",
            T1,
            mine["card_id"],
        )
        self.assertIsNone(dek_after)
        # Drain tick now drains cleanly once and scrubs Q1.
        self.assertEqual(intake_worker.drain_tick(self.app, tenant_id=T1)["drained"], 1)
        self.assertFalse(self._quarantine_has_words(q1))

    # ── 6A. BLOCKING (LIFE-SAFETY): direct readmit refused on open/reopened/held cards ─
    def test_06a_BLOCKING_direct_readmit_on_open_reopened_or_held_card_refuses_and_leaves_emergency_unengaged(
        self,
    ) -> None:
        # Subcase 1: original report's card is STILL OPEN (`base='received', overlay='none'`).
        with self.subTest(case="open_received_card"):
            mine = self._report("atk06a-open")
            self._queue_urgent_challenge(mine["receipt"], via_receipt_form=True)
            q1 = self._quarantine_via_real_drain(fail_via_synthetic=True)

            # Console advertises the row as readmittable in the emergency lane.
            listed = self._as(OKAFOR, "GET", "/api/console/quarantine").json()["quarantined"]
            row = next(x for x in listed if x["quarantine_id"] == q1)
            self.assertTrue(row["readmittable"])
            self.assertEqual(row["claimed_lane"], "tripwire_lexicon")

            # Normal campus headroom: staff clicks restore!
            reply = self._as(
                OKAFOR,
                "POST",
                f"/api/console/quarantine/{q1}/readmit",
                {"reason": "Fictional: restore urgent challenge on open card."},
            )
            self.assertEqual(
                reply.status_code,
                200,
                f"Direct readmit of urgent challenge on open card failed ({reply.status_code}: {reply.text}); "
                "card remains unengaged and emergency trapped in quarantine",
            )
            [(overlay,)] = self._q_app(
                "SELECT overlay FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                T1,
                mine["card_id"],
            )
            self.assertEqual(overlay, "engaged")
            self.assertFalse(self._quarantine_has_words(q1))

        # Subcase 2: card was closed `not_campus`, urgent challenge quarantined, then staff reopened card.
        with self.subTest(case="reopened_for_correction_card"):
            self._reset_tenant_rows(T1)
            mine2 = self._report("atk06a-reopen")
            self._not_campus(DEAN, mine2["card_id"])
            self._queue_urgent_challenge(mine2["receipt"])
            q2 = self._quarantine_via_real_drain(fail_via_synthetic=True)
            self._reopen(OKAFOR, mine2["card_id"])

            reply2 = self._as(
                OKAFOR,
                "POST",
                f"/api/console/quarantine/{q2}/readmit",
                {"reason": "Fictional: restore urgent challenge after reopen."},
            )
            self.assertEqual(
                reply2.status_code,
                200,
                f"Direct readmit after reopen failed ({reply2.status_code}: {reply2.text}); "
                "reopened card remains unengaged and emergency trapped in quarantine",
            )
            [(overlay2,)] = self._q_app(
                "SELECT overlay FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                T1,
                mine2["card_id"],
            )
            self.assertEqual(overlay2, "engaged")
            self.assertFalse(self._quarantine_has_words(q2))

        # Subcase 3: original report's card ALREADY has a live hold (`overlay='engaged'`).
        with self.subTest(case="already_held_card"):
            self._reset_tenant_rows(T1)
            mine3 = self._report(
                "atk06a-held",
                words="There is smoke near the east stairwell entrance.",
            )
            [(overlay3,)] = self._q_app(
                "SELECT overlay FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                T1,
                mine3["card_id"],
            )
            self.assertEqual(overlay3, "engaged")
            self._queue_urgent_challenge(mine3["receipt"], words=ALARM_ALT)
            q3 = self._quarantine_via_real_drain(fail_via_synthetic=True)

            reply3 = self._as(
                OKAFOR,
                "POST",
                f"/api/console/quarantine/{q3}/readmit",
                {"reason": "Fictional: restore urgent challenge on already-held card."},
            )
            self.assertEqual(
                reply3.status_code,
                200,
                f"Direct readmit on already-held card failed ({reply3.status_code}: {reply3.text}); "
                "member's challenge remains stuck in quarantine",
            )
            self.assertFalse(self._quarantine_has_words(q3, needle=ALARM_ALT))

    # ── 6B. BLOCKING (RULING 174): overflowed drain without new DD-009 leaks raw words ─
    def test_06b_BLOCKING_overflowed_drain_without_new_dd009_leaves_raw_words_permanently_in_quarantine(
        self,
    ) -> None:
        # Subcase 1: open card (`can_engage=True` -> engages original card, `emergency=None`).
        with self.subTest(case="engage_original_open_card_at_drain"):
            mine = self._report("atk06b-open")
            self._queue_urgent_challenge(mine["receipt"])
            q1 = self._quarantine_via_real_drain(fail_via_synthetic=True)
            with mock.patch.dict(damper.ADMISSION, FULL):
                r = self._as(
                    OKAFOR,
                    "POST",
                    f"/api/console/quarantine/{q1}/readmit",
                    {"reason": "Fictional: overflowed restore on open card."},
                )
            self.assertEqual(r.status_code, 200, r.text)
            self.assertEqual(r.json()["disposition"], "overflowed")
            self.assertEqual(intake_worker.drain_tick(self.app, tenant_id=T1)["drained"], 1)
            # Appeal opened and card engaged, yet Q1 is reconciled AND still holds raw words!
            [(overlay,)] = self._q_app(
                "SELECT overlay FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                T1,
                mine["card_id"],
            )
            self.assertEqual(overlay, "engaged")
            self.assertFalse(
                self._quarantine_has_words(q1),
                "Ruling 174 breach: drain engaged the original card and finished the queue row, "
                "leaving the member's raw words permanently unscrubbed in reconciled staging_quarantine",
            )

        # Subcase 2: already-held card (`held_now=True`, `emergency=None`).
        with self.subTest(case="already_held_card_at_drain"):
            self._reset_tenant_rows(T1)
            mine2 = self._report(
                "atk06b-held", words="There is smoke near the south loading dock."
            )
            self._queue_urgent_challenge(mine2["receipt"], words=ALARM_ALT)
            q2 = self._quarantine_via_real_drain(fail_via_synthetic=True)
            with mock.patch.dict(damper.ADMISSION, FULL):
                r2 = self._as(
                    OKAFOR,
                    "POST",
                    f"/api/console/quarantine/{q2}/readmit",
                    {"reason": "Fictional: overflowed restore on held card."},
                )
            self.assertEqual(r2.status_code, 200, r2.text)
            self.assertEqual(r2.json()["disposition"], "overflowed")
            self.assertEqual(intake_worker.drain_tick(self.app, tenant_id=T1)["drained"], 1)
            self.assertFalse(
                self._quarantine_has_words(q2, needle=ALARM_ALT),
                "Ruling 174 breach: drain opened the appeal on an already-held card, "
                "leaving the member's raw words permanently unscrubbed in reconciled staging_quarantine",
            )

        # Subcase 3: burst collapse at drain (`collapsed=True`, member retried before drain).
        with self.subTest(case="burst_collapse_at_drain"):
            self._reset_tenant_rows(T1)
            mine3 = self._report("atk06b-collapse")
            self._not_campus(DEAN, mine3["card_id"])
            self._queue_urgent_challenge(mine3["receipt"])
            q3 = self._quarantine_via_real_drain(fail_via_synthetic=True)
            with mock.patch.dict(damper.ADMISSION, FULL):
                r3 = self._as(
                    OKAFOR,
                    "POST",
                    f"/api/console/quarantine/{q3}/readmit",
                    {"reason": "Fictional: overflowed restore before member retry."},
                )
            self.assertEqual(r3.status_code, 200, r3.text)
            self.assertEqual(r3.json()["disposition"], "overflowed")

            # Member repeats the identical urgent challenge while headroom is open -> opens A_live + E_live.
            self.client.cookies.clear()
            repeat = self.client.post(
                "/api/reports",
                json={"content_text": ALARM, "appeal": {"receipt": mine3["receipt"]}},
            )
            self.assertEqual(repeat.status_code, 200, repeat.text)
            self.assertEqual(repeat.json()["disposition"], "appealed")

            # Now drain runs -> collapses into A_live and finishes O2 without scrubbing q3!
            self.assertEqual(intake_worker.drain_tick(self.app, tenant_id=T1)["drained"], 1)
            self.assertFalse(
                self._quarantine_has_words(q3),
                "Ruling 174 breach: drain collapsed the recovered challenge into the member's live "
                "appeal and finished the queue row, leaving raw words permanently unscrubbed in staging_quarantine",
            )

    # ── 6C. BLOCKING: direct readmit after member repeat sticks open & pins retention ─
    def test_06c_BLOCKING_direct_readmit_after_member_repeat_refuses_and_pins_retention_hold(
        self,
    ) -> None:
        mine = self._report("atk06c-repeat")
        self._not_campus(DEAN, mine["card_id"])
        due = self._setup_retention_due("atk06c-repeat", mine["card_id"])
        self._queue_urgent_challenge(mine["receipt"])
        q1 = self._quarantine_via_real_drain(fail_via_synthetic=True)

        # Member repeats the identical urgent challenge while Q1 sits in quarantine.
        self.client.cookies.clear()
        repeat = self.client.post(
            "/api/reports",
            json={"content_text": ALARM, "appeal": {"receipt": mine["receipt"]}},
        )
        self.assertEqual(repeat.status_code, 200, repeat.text)
        self.assertEqual(repeat.json()["disposition"], "appealed")

        # Staff tries to reconcile Q1 inside the burst window.
        reply = self._as(
            OKAFOR,
            "POST",
            f"/api/console/quarantine/{q1}/readmit",
            {"reason": "Fictional: reconcile quarantined copy after repeat."},
        )
        # Prove concrete human/operational consequence before failing assertion:
        # even after OKAFOR answers the member's live appeal, the refused Q1 stays open
        # and continues holding the report under retention sweep as `active_appeal`.
        live_aid = repeat.json()["appeal_id"]
        ans = self._as(
            OKAFOR,
            "POST",
            f"/api/console/appeals/{live_aid}/answer",
            {
                "outcome": appeal.HANDLING_STANDS,
                "reason": "Fictional: answered the live repeat challenge.",
            },
        )
        self.assertEqual(ans.status_code, 200, ans.text)
        sweep_stuck = retention.sweep_retention(self.app, tenant_id=T1, now=due)
        held_reasons = [
            d["reasons"]
            for d in sweep_stuck.get("held_details", [])
            if d["report_id"] == mine["report_id"]
        ]
        self.assertEqual(
            reply.status_code,
            200,
            f"Direct readmit refused ({reply.status_code}: {reply.text}) on burst collapse, "
            f"leaving Q1 permanently stuck open in quarantine with no other console exit "
            f"and pinning retention hold {held_reasons} even after live appeal was answered",
        )
        self.assertFalse(self._quarantine_has_words(q1))

    # ── 6D. OPEN: asymmetric `_w6_3_shield` handling (`damper.py:2672,2809`) ─
    def test_06d_OPEN_w6_3_shield_on_overflow_row_breaks_alarm_recovery(self) -> None:
        mine = self._report("atk06d-shield")
        self._not_campus(DEAN, mine["card_id"])
        oid, _, _ = self._queue_urgent_challenge(mine["receipt"])

        # Attach `_w6_3_shield` under `spine_app` (explicitly allowed by migration 0162
        # `guard_intake_overflow` and partially handled in `damper.py:2650`).
        self._q_app(
            "UPDATE spine.intake_overflow "
            "SET payload = payload || jsonb_build_object('_w6_3_shield', '{\"elevated\": true}'::jsonb) "
            "WHERE tenant_id = %s AND overflow_id = %s",
            T1,
            oid,
        )
        q1 = self._quarantine_via_real_drain(fail_via_synthetic=True)

        reply = self._as(
            OKAFOR,
            "POST",
            f"/api/console/quarantine/{q1}/readmit",
            {"reason": "Fictional: restore shielded urgent challenge."},
        )
        self.assertEqual(
            reply.status_code,
            200,
            f"Readmit rejected a migration-0162-lawful _w6_3_shield overflow row "
            f"({reply.status_code}: {reply.text}) because damper.py:2809 does not pop _w6_3_shield",
        )

    # ── 7. Real `worker.beat` E2E: handoff, primary/backup paging, console, receipt ─
    def test_07_real_worker_beat_handoff_paging_console_and_member_receipt_e2e(
        self,
    ) -> None:
        self._set_oncall(primary=OKAFOR, backup=OPS)
        mine = self._report("atk07-e2e")
        self._not_campus(DEAN, mine["card_id"])
        _, _, sent = self._queue_urgent_challenge(mine["receipt"], via_receipt_form=True)
        q1 = self._quarantine_via_real_drain(fail_via_synthetic=True)

        # Holder (`OKAFOR`) directly restores `q1` (also verifies staging `quarantine.readmitted`
        # on the new emergency card does NOT poison `OKAFOR` as contested on the original card).
        restored = self._as(
            OKAFOR,
            "POST",
            f"/api/console/quarantine/{q1}/readmit",
            {"reason": "Fictional: intake fault cleared."},
        )
        self.assertEqual(restored.status_code, 200, restored.text)
        body = restored.json()
        self.assertEqual(body["disposition"], "admitted")
        em_card_id = body["card_id"]
        em_report_id = body["report_id"]
        self.assertFalse(self._quarantine_has_words(q1))

        # Verify member return via original GET /r/{receipt} BEFORE answer.
        self.client.cookies.clear()
        page_before = self.client.get(f"/r/{mine['receipt']}")
        self.assertEqual(page_before.status_code, 200, page_before.text)
        self.assertIn(appeal.HELD, page_before.text)
        self.assertNotIn(mine["receipt"], page_before.text)

        # Age emergency card past UNRENDERED_MINUTES (2 min) deterministically so pass 1c discovers it.
        self._q_admin(
            "UPDATE spine.cards SET created_at = clock_timestamp() - interval '5 minutes' "
            "WHERE tenant_id = %s AND card_id = %s",
            T1,
            em_card_id,
        )
        fake_sms = LocalFakeReceiver()
        fake_mail = LocalFakeMail()
        beat1 = worker.beat(
            self.app,
            tenant_id=T1,
            adapter=fake_sms,
            email_adapter=fake_mail,
            window_at=_after_hours,
        )
        self.assertEqual(beat1["errors"], {}, beat1)
        self.assertEqual(len(fake_sms.sent), 1, fake_sms.sent)
        self.assertEqual(fake_sms.sent[0]["endpoint"], EP_PRIMARY)
        self.assertNotIn(mine["receipt"], fake_sms.sent[0]["body"])
        self.assertEqual(len(fake_mail.sent), 0)

        # Verify all signed-in holder console endpoints as OKAFOR.
        appeals_resp = self._as(OKAFOR, "GET", "/api/console/appeals")
        self.assertEqual(appeals_resp.status_code, 200, appeals_resp.text)
        [item] = [
            a
            for a in appeals_resp.json()["appeals"]
            if a["concerns"].get("report_id") == mine["report_id"]
        ]
        aid = item["appeal_id"]
        self.assertEqual(item["held_by"], OKAFOR)
        self.assertEqual(item["concerns"]["report_id"], mine["report_id"])
        self.assertEqual(item["concerns"]["description"], ALARM)
        self.assertEqual(item["concerns"]["emergency"]["report_id"], em_report_id)
        self.assertEqual(item["concerns"]["emergency"]["card_id"], em_card_id)

        queue_resp = self._as(OKAFOR, "GET", "/api/console/queue")
        self.assertEqual(queue_resp.status_code, 200, queue_resp.text)
        self.assertIn(em_card_id, [r["card_id"] for r in queue_resp.json()["rows"]])

        eh_resp = self._as(OKAFOR, "GET", "/api/console/emergency-handoffs")
        self.assertEqual(eh_resp.status_code, 200, eh_resp.text)
        self.assertIn(
            em_card_id,
            [e["card_id"] for e in eh_resp.json()["items"]],
        )

        dispatch_resp = self._as(OKAFOR, "GET", "/api/console/dispatch")
        self.assertEqual(dispatch_resp.status_code, 200, dispatch_resp.text)
        self.assertGreaterEqual(len(dispatch_resp.json()["pages"]), 1)

        # Age the recovered appeal's clock so worker.beat also exercises appeal escalation + primary/backup paging!
        self._q_admin(
            "UPDATE spine.appeal_clocks SET started_at = now() - interval '3 days' "
            "WHERE tenant_id = %s AND appeal_id = %s",
            T1,
            aid,
        )
        beat2 = worker.beat(
            self.app,
            tenant_id=T1,
            adapter=fake_sms,
            email_adapter=fake_mail,
            window_at=_after_hours,
        )
        self.assertEqual(beat2["errors"], {}, beat2)
        self.assertGreaterEqual(len(fake_sms.sent), 2, fake_sms.sent)
        self.assertEqual(fake_sms.sent[-1]["endpoint"], EP_PRIMARY)

        # Expire the appeal_unanswered page ack_deadline -> beat3 seals stale & folds -> beat4 pages backup!
        self._q_admin(
            "UPDATE spine.pages SET ack_deadline = now() - interval '1 minute' "
            "WHERE tenant_id = %s AND subject_kind = 'appeal_unanswered' AND subject_id = %s",
            T1,
            aid,
        )
        beat3 = worker.beat(
            self.app,
            tenant_id=T1,
            adapter=fake_sms,
            email_adapter=fake_mail,
            window_at=_after_hours,
        )
        self.assertEqual(beat3["errors"], {}, beat3)
        beat4 = worker.beat(
            self.app,
            tenant_id=T1,
            adapter=fake_sms,
            email_adapter=fake_mail,
            window_at=_after_hours,
        )
        self.assertEqual(beat4["errors"], {}, beat4)
        self.assertIn(EP_BACKUP, [m["endpoint"] for m in fake_sms.sent], fake_sms.sent)
        for msg in fake_sms.sent:
            self.assertNotIn(mine["receipt"], msg["body"])

        # OKAFOR (who also readmitted q1!) answers the appeal cleanly.
        ans = self._as(
            OKAFOR,
            "POST",
            f"/api/console/appeals/{aid}/answer",
            {
                "outcome": appeal.HANDLING_STANDS,
                "reason": "Fictional: reviewed after emergency handoff.",
            },
        )
        self.assertEqual(ans.status_code, 200, ans.text)

        # Member return via GET /r/{receipt} AFTER answer shows outcome, zero raw token leak.
        self.client.cookies.clear()
        page_after = self.client.get(f"/r/{mine['receipt']}")
        self.assertEqual(page_after.status_code, 200, page_after.text)
        self.assertIn(appeal.OUTCOME_WORDS[appeal.HANDLING_STANDS], page_after.text)
        self.assertIn(appeal.WHY_NOT[appeal.HANDLING_STANDS], page_after.text)
        self.assertNotIn(mine["receipt"], page_after.text)

        # Fold seals cleanly with zero fold quarantines.
        self.assertEqual(fold_staging(self.app, tenant_id=T1)["quarantined"], 0)

    # ── 8. Ordinary report regression, C5-7 format, un-anchored refusal ──
    def test_08_ordinary_report_readmit_c5_7_format_and_unanchored_appeal_refusal(
        self,
    ) -> None:
        # (a) Ordinary non-appeal quarantined report still readmits, scrubs, and seals exact C5-7 shape.
        self.client.cookies.clear()
        self._report("atk08-filler")
        with mock.patch.dict(damper.ADMISSION, FULL):
            r_ov = self.client.post(
                "/api/reports",
                json={
                    "reporter_ref": "atk08-ord@example.edu",
                    "content_text": "Fictional broken hallway handrail in east wing.",
                },
            )
            self.assertEqual(r_ov.status_code, 200, r_ov.text)
            self.assertEqual(r_ov.json()["disposition"], "queued")
        with mock.patch.object(damper, "intake_report", side_effect=ValueError("fictional fault")):
            self.assertEqual(
                intake_worker.drain_tick(self.app, tenant_id=T1)["drained"], 0
            )
        [ord_entry] = self._as(OKAFOR, "GET", "/api/console/quarantine").json()["quarantined"]
        ord_qid = ord_entry["quarantine_id"]

        r_ord = self._as(
            OKAFOR,
            "POST",
            f"/api/console/quarantine/{ord_qid}/readmit",
            {"reason": "Fictional: ordinary report recovery."},
        )
        self.assertEqual(r_ord.status_code, 200, r_ord.text)
        ord_out = r_ord.json()
        self.assertEqual(ord_out["disposition"], "admitted")
        self.assertFalse(self._quarantine_has_words(ord_qid, needle="handrail"))

        [(c57_payload,)] = self._q_app(
            "SELECT payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'quarantine.readmitted'",
            T1,
            ord_out["card_id"],
        )
        self.assertEqual(
            set(c57_payload.keys()),
            {
                "quarantine_id",
                "quarantined_at",
                "reason",
                "readmitted_by",
                "readmitted_reason",
                "report_id",
                "_actor",
            },
        )
        self.assertEqual(c57_payload["_actor"], {"type": "human", "ref": OKAFOR})
        self.assertNotIn("handrail", json.dumps(c57_payload))
        self.assertNotIn("atk08-ord@example.edu", json.dumps(c57_payload))

        # (b) Un-anchored appeal in quarantine is refused 409 rather than turned into an ordinary report.
        self._reset_tenant_rows(T1)
        with mock.patch.dict(damper.ADMISSION, FULL):
            r_unanch = self.client.post(
                "/api/reports",
                json={
                    "reporter_ref": "atk08-unanch@example.edu",
                    "content_text": "There is smoke in the annex hallway.",
                    "appeal": {"where": "Annex", "when": "Tuesday"},
                },
            )
            self.assertEqual(r_unanch.status_code, 200, r_unanch.text)
            self.assertEqual(r_unanch.json()["disposition"], "queued")
        unanch_q = self._quarantine_via_real_drain()
        r_ref = self._as(
            OKAFOR,
            "POST",
            f"/api/console/quarantine/{unanch_q}/readmit",
            {"reason": "Fictional: unanchored appeal refusal check."},
        )
        self.assertEqual(r_ref.status_code, 409, r_ref.text)
        # Verify zero ordinary report was fabricated.
        fabricated = self._q_app(
            "SELECT report_id FROM spine.reports "
            "WHERE tenant_id = %s AND content_text = 'There is smoke in the annex hallway.'",
            T1,
        )
        self.assertEqual(fabricated, [])

        # (c) Directly-admitted urgent challenge carries exact untouched C5-7 event format (zero PII).
        self._reset_tenant_rows(T1)
        mine = self._report("atk08-c57")
        self._not_campus(DEAN, mine["card_id"])
        self._queue_urgent_challenge(mine["receipt"])
        q_c57 = self._quarantine_via_real_drain(fail_via_synthetic=True)
        r_c57 = self._as(
            OKAFOR,
            "POST",
            f"/api/console/quarantine/{q_c57}/readmit",
            {"reason": "Fictional: C5-7 check on urgent challenge."},
        )
        self.assertEqual(r_c57.status_code, 200, r_c57.text)
        [(em_c57,)] = self._q_app(
            "SELECT payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'quarantine.readmitted'",
            T1,
            r_c57.json()["card_id"],
        )
        self.assertEqual(
            set(em_c57.keys()),
            {
                "quarantine_id",
                "quarantined_at",
                "reason",
                "readmitted_by",
                "readmitted_reason",
                "report_id",
                "_actor",
            },
        )
        self.assertEqual(em_c57["_actor"], {"type": "human", "ref": OKAFOR})
        self.assertNotIn(ALARM, json.dumps(em_c57))
        self.assertNotIn(mine["receipt"], json.dumps(em_c57))
        self.assertEqual(fold_staging(self.app, tenant_id=T1)["quarantined"], 0)

    # ── 9. W6-3 Floor-2 probe: elevated report urgent challenge readmit ──
    def test_09_BLOCKING_elevated_implicated_challenge_readmit_leaks_born_emergency_to_implicated_seat(
        self,
    ) -> None:
        mine = self._report("atk09-elev")
        self._not_campus(OPS, mine["card_id"])
        # Mark original report elevated with DEAN implicated (Floor 2 / W6-3).
        self._q_admin(
            "UPDATE spine.reports SET shield_level = 'elevated' "
            "WHERE tenant_id = %s AND report_id = %s",
            T1,
            mine["report_id"],
        )
        self._q_admin(
            "UPDATE spine.cards SET implicated_refs = ARRAY[%s]::text[] "
            "WHERE tenant_id = %s AND card_id = %s",
            DEAN,
            T1,
            mine["card_id"],
        )
        secret_alarm = "There is smoke in the east stairwell and dean-rivera locked the door."
        self._queue_urgent_challenge(mine["receipt"], words=secret_alarm)
        q1 = self._quarantine_via_real_drain(fail_via_synthetic=True)

        # Shield seats cannot even open quarantine (403); non-shield DEAN (implicated!) restores it.
        sh_resp = self._as(
            SHIELD_SEAT,
            "POST",
            f"/api/console/quarantine/{q1}/readmit",
            {"reason": "Fictional: shield seat attempt."},
        )
        self.assertEqual(sh_resp.status_code, 403, sh_resp.text)

        dean_resp = self._as(
            DEAN,
            "POST",
            f"/api/console/quarantine/{q1}/readmit",
            {"reason": "Fictional: implicated non-shield operator restores row."},
        )
        self.assertEqual(dean_resp.status_code, 200, dean_resp.text)
        em_card_id = dean_resp.json()["card_id"]

        # Verify: the appeal itself is hidden from implicated DEAN under W6-3...
        dean_appeals = self._as(DEAN, "GET", "/api/console/appeals").json()["appeals"]
        self.assertFalse(
            any(a["concerns"].get("report_id") == mine["report_id"] for a in dean_appeals),
            "appeal itself is hidden from implicated seat",
        )
        # Fold staged events so the card ledger is sealed, then inspect queue + ledger as implicated DEAN!
        self.assertEqual(fold_staging(self.app, tenant_id=T1)["quarantined"], 0)
        dean_queue = self._as(DEAN, "GET", "/api/console/queue").json()["rows"]
        seen_em = [c for c in dean_queue if c["card_id"] == em_card_id]
        dean_ledger = self._as(DEAN, "GET", f"/api/console/cards/{em_card_id}/ledger")
        self.assertEqual(
            (seen_em, dean_ledger.status_code),
            ([], 404),
            f"W6-3 Floor-2 breach: implicated operator {DEAN} received em_card_id from readmit, "
            f"saw born emergency card in queue (content_withheld="
            f"{seen_em[0]['content_withheld'] if seen_em else None}, "
            f"content_exposed={bool(seen_em and seen_em[0].get('content_text'))}), "
            f"and opened its ledger with HTTP {dean_ledger.status_code}",
        )


if __name__ == "__main__":
    unittest.main()
