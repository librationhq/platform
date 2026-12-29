"""PG18 #1182 closure-ordering, signer-authority & concurrency sweep on main 2a0a808f.

Independently exercises `POST /api/console/escalations/{task_id}/resolve`,
`packages/spine/notify/restore_reach.py::resolve_restore_reach_task`,
`packages/spine/notify/owed.py::hold_unheld`, and `GET /api/console/escalations`
against live PostgreSQL 18 running under the non-superuser `spine_app` runtime
role with `FORCE ROW LEVEL SECURITY` active on every HTTP and worker connection.

All concurrency races are held open deterministically by construction
(PostgreSQL `FOR UPDATE` row locks observed in `pg_stat_activity` +
`pg_blocking_pids`, two runtime connections, transaction boundaries, and
explicit `threading.Event` pre-lock barriers) — zero sleeps.

Fictional data only (`example.edu`, dialable `201-555-01xx` numbers, fictional
handles and synthetic UUIDs).

Failing witnesses on `2a0a808f`:
  * F1  Ordering race: backup operator's `POST /resolve` transaction starts
        before the notice lock; second runtime connection commits worker
        reassignment (`owed.hold_unheld`) to that backup; lock releases ->
        HTTP 200 succeeds with `resolved_at` and staged `restore_reach.resolved`
        `created_at` preceding the backup holding's `assigned_at` (`now()` vs
        post-lock `clock_timestamp()`).
  * F2  Different signer closes another holder's follow-up without first
        recording a take-over (founder ruling 2026-12-01, #1182).
  * F3  Even on a rightful holder's close, HTTP 200 JSON and sealed
        `restore_reach.resolved` omit `holder` and `holding_id`.
  * F4  Unheld closure without take-over succeeds across all three no-holder
        shapes: unassigned (`basis = 'none'`), revoked/departed/shield holder
        (`SEAT_HOLDS = false`), and ended/expired holding (no live row).
  * F5  Mid-flight reassignment AWAY from requester (Seat A -> Seat B before
        notice lock): Seat A still returns HTTP 200 and closes Seat B's task.
  * F6  Mid-flight shield-role grant (Ruling 140) before notice lock (pure PG
        `FOR UPDATE` lock, zero mocks): newly-shield seat still closes the task
        with HTTP 200; direct store call by `shield-officer` also succeeds.
  * F7  Mid-flight operator deactivation (`active = false`) before notice lock
        (pure PG `FOR UPDATE` lock, zero mocks): deactivated seat still closes
        the task with HTTP 200.
  * F8  `owed.hold_unheld` pre-lock `now()` inversion: a second worker beat
        commits holding H2 while beat 1's transaction is open before the notice
        lock; beat 1 then ends H2 and inserts H3 with `H2.ended_at < H2.assigned_at`
        and `H3.assigned_at < H2.assigned_at`.

Passing controls on `2a0a808f`:
  * C1  Concurrent double-close on two `spine_app` connections behind a pure PG
        `FOR UPDATE` notice lock serializes cleanly: 1x HTTP 200, 1x HTTP 409
        (naming operator, never member), 1 staged & folded `restore_reach.resolved`,
        1 `access.member_view`, 0 quarantine rows.
  * C2  `spine_app` (`NOSUPERUSER NOBYPASSRLS`) + `FORCE RLS` verified active on
        the HTTP/runtime path: cross-tenant close returns flat 404 leaving the
        rival task open, unset GUC refuses loudly and reads 0 rows under RLS,
        DELETE on `spine.last_inch_holders`/`spine.event_staging` is refused,
        and static shield seat is refused HTTP 403 before lock acquisition.
"""
from __future__ import annotations

import contextlib
import os
import pathlib
import sys
import threading
import time
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api import console_api  # noqa: E402
from packages.spine.console.escalation_read import read_escalations  # noqa: E402
from packages.spine.notify import owed  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.restore_reach import (  # noqa: E402
    open_restore_reach_tasks,
    resolve_restore_reach_task,
)
from packages.spine.roles import ShieldSeatRefused  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402

T1 = db_util.TENANT
NOW = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
APPROVER = "dean-rivera"
DISPATCHER = "ops-lead"
PASSWORD = "meridian-sandbox"
DUTY_OWNER = "seat-access-coordinator"
PAGER_PRIMARY = "+12015550191"
PAGER_BACKUP = "+12015550192"
BOUND = 30.0


def _at(value: str | datetime) -> datetime:
    return datetime.fromisoformat(value) if isinstance(value, str) else value


def _make_pre_lock_cursor_class(gate: dict):
    """Cursor subclass that pauses ONCE immediately before `FOR NO KEY UPDATE`
    (after `BEGIN`, `SET TRANSACTION ISOLATION LEVEL READ COMMITTED`, and
    `assert_session_tenant` have already run on PostgreSQL 18)."""

    class _PreLockGateCursor(psycopg.Cursor):
        def execute(self, query, params=None, **kwargs):
            if (
                isinstance(query, str)
                and "FOR NO KEY UPDATE" in query
                and "spine.notices" in query
                and not gate["fired"]
            ):
                gate["fired"] = True
                gate["pid"] = self.connection.info.backend_pid
                gate["entered"].set()
                if not gate["release"].wait(timeout=BOUND):
                    raise TimeoutError("deterministic pre-lock gate timed out")
            return super().execute(query, params, **kwargs)

    return _PreLockGateCursor


class ClosureRacesSweep1182Test(unittest.TestCase):
    """Deterministic PG18 sweep of #1182 closure-ordering, signer-authority,
    revocation TOCTOU, and `spine_app` FORCE RLS enforcement."""

    _seq = 0

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ)
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

        cls.conn = psycopg.connect(
            db_util.DSN, autocommit=True, application_name="sweep1182-owner"
        )
        cls.addClassCleanup(cls.conn.close)

        cls.login = "sweep1182_app_login"
        cls.login_password = "sweep1182-fictional-pw"
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT release_id, ontology_release FROM graph.releases "
                "WHERE tenant_id = %s "
                "ORDER BY ratified_at DESC, release_id DESC LIMIT 1",
                (T1,),
            )
            cls.release, cls.ontology = cur.fetchone()
            cur.execute(f"DROP ROLE IF EXISTS {cls.login}")
            cur.execute(
                f"CREATE ROLE {cls.login} LOGIN PASSWORD '{cls.login_password}' "
                "NOSUPERUSER NOBYPASSRLS"
            )
            cur.execute(f"GRANT spine_app TO {cls.login}")
        cls.addClassCleanup(cls._drop_login)

        raw_app_dsn = db_util.DSN.replace(
            "postgres:test@", f"{cls.login}:{cls.login_password}@"
        )
        cls.app_dsn = make_conninfo(raw_app_dsn, options="-c role=spine_app")

        # Point the entire HTTP console & session plane at non-superuser `spine_app`.
        os.environ["SPINE_DATABASE_URL"] = cls.app_dsn
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "sweep-1182-fictional-secret"

    @classmethod
    def _drop_login(cls):
        with psycopg.connect(db_util.DSN, autocommit=True) as admin:
            admin.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                "WHERE usename = %s",
                (cls.login,),
            )
            admin.execute(f"DROP ROLE IF EXISTS {cls.login}")

    # ── low-level helpers ──────────────────────────────────────────────

    def _q(self, sql: str, args=()):
        with self.conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall() if cur.description else None

    def _app_conn(self, name: str, *, tenant_id: str | None = T1,
                  cursor_factory=None):
        """Open a runtime connection as unprivileged `spine_app` (`FORCE RLS` active)."""
        dsn = make_conninfo(self.app_dsn, application_name=name)
        kwargs = {"autocommit": True}
        if cursor_factory is not None:
            kwargs["cursor_factory"] = cursor_factory
        conn = psycopg.connect(dsn, **kwargs)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            if tenant_id is not None:
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
                )
            cur.execute(
                "SELECT current_user, "
                "(SELECT rolsuper OR rolbypassrls FROM pg_roles "
                " WHERE rolname = current_user)"
            )
            who, privileged = cur.fetchone()
        self.assertEqual((who, privileged), ("spine_app", False))
        return conn

    def _owner_lock_conn(self, name: str):
        """Open a non-autocommit owner connection used solely to hold a
        deterministic PostgreSQL `FOR UPDATE` row lock."""
        dsn = make_conninfo(db_util.DSN, application_name=name)
        conn = psycopg.connect(dsn, autocommit=False)
        self.addCleanup(conn.close)
        self.addCleanup(conn.rollback)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return conn

    def _seat(self, handle: str, display_name: str) -> None:
        self._q(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, "
            "password_hash) VALUES (%s, %s, %s, crypt(%s, gen_salt('bf'))) "
            "ON CONFLICT (tenant_id, handle) DO UPDATE SET active = true",
            (T1, handle, display_name, PASSWORD),
        )

    def _set_active(self, handle: str, active: bool) -> None:
        self._q(
            "UPDATE spine.operators SET active = %s "
            "WHERE tenant_id = %s AND handle = %s",
            (active, T1, handle),
        )

    def _client(self, handle: str) -> TestClient:
        client = TestClient(app_mod.app)
        self.addCleanup(client.close)
        r = client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": PASSWORD},
        )
        self.assertEqual(r.status_code, 200, f"login failed for {handle}: {r.text}")
        return client

    def _set_roster(self, by: str, primary: str, backup: str | None = None) -> None:
        body = {"primary_ref": primary, "primary_endpoint": PAGER_PRIMARY}
        if backup is not None:
            body.update(backup_ref=backup, backup_endpoint=PAGER_BACKUP)
        client = self._client(by)
        r = client.put("/api/console/oncall/roster", json=body)
        self.assertEqual(r.status_code, 200, r.text)

    def _seed_held_task(
        self,
        tag: str,
        *,
        owner: str = DUTY_OWNER,
        high_need: bool = True,
        member_ref: str | None = None,
    ) -> dict:
        """Create a fresh fictional hall, approved notice, timed-out delivery,
        and open restore-reach task via `open_restore_reach_tasks` on `spine_app`."""
        type(self)._seq += 1
        n = type(self)._seq
        node = f"space-s1182-{tag}-{n:03d}"
        ref = member_ref or f"m-s1182-{tag}-{n:03d}"
        self._q(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, epistemic_class, "
            "provenance) VALUES (%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
            "'{\"source_document\":\"sweep1182.pdf\"}')",
            (T1, self.release, self.ontology, node, f"Sweep Hall {n}"),
        )
        card_id = str(
            self._q(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
                "VALUES (%s, 'triaged', 'none', 'none') RETURNING card_id",
                (T1,),
            )[0][0]
        )
        if high_need:
            self._q(
                "INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s, %s, %s, 'space', 'depends on it', %s)",
                (T1, ref, node, NOW - timedelta(days=5)),
            )
        else:
            self._q(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                (T1, ref, node, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
            )
        with self.conn.cursor() as cur:
            seed_approver_cur(cur, T1, APPROVER)
        drafted = assess_and_draft(
            self.conn,
            tenant_id=T1,
            card_id=card_id,
            entities=[node],
            owner_ref=owner,
            now=NOW,
        )
        notice_id = str(drafted["notice_id"])
        record_approval(
            self.conn,
            tenant_id=T1,
            notice_id=notice_id,
            approver_ref=APPROVER,
            reason="fictional outage affects sweep hall",
        )
        self._q(
            "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
            "recipient_ref, channel, endpoint, state, accepted_at) "
            "VALUES (%s, %s, %s, 'email', %s, 'dispatched', "
            "now() - interval '65 minutes')",
            (T1, notice_id, ref, f"{ref}@example.edu"),
        )
        opener = self._app_conn(f"s1182-open-{tag}-{n}")
        opened = open_restore_reach_tasks(opener, tenant_id=T1, notice_id=notice_id)
        matching = [row for row in opened if row["member_ref"] == ref]
        self.assertEqual(len(matching), 1, opened)
        self.assertTrue(matching[0]["opened"], matching[0])
        task_id = matching[0]["task_id"]
        return {
            "card_id": card_id,
            "notice_id": notice_id,
            "task_id": task_id,
            "member_ref": ref,
        }

    def _holdings(self, task_id: str) -> list[dict]:
        cols = (
            "holding_id",
            "holder_ref",
            "basis",
            "assigned_at",
            "ended_at",
            "ended_reason",
            "from_holding",
            "ack_deadline",
        )
        rows = self._q(
            "SELECT holding_id::text, holder_ref, basis, assigned_at, "
            "ended_at, ended_reason, from_holding::text, ack_deadline "
            "FROM spine.last_inch_holders "
            "WHERE tenant_id = %s AND task_id = %s "
            "ORDER BY assigned_at, ended_at NULLS LAST, holding_id",
            (T1, task_id),
        )
        return [dict(zip(cols, r)) for r in rows]

    def _task_state(self, task_id: str) -> tuple:
        rows = self._q(
            "SELECT opened_at, resolved_at, resolved_by, resolved_reason "
            "FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            (T1, task_id),
        )
        self.assertEqual(len(rows), 1)
        return rows[0]

    def _staged_resolved(self, task_id: str) -> list[tuple]:
        return self._q(
            "SELECT created_at, payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'restore_reach.resolved' "
            "AND payload->>'task_id' = %s ORDER BY created_at",
            (T1, task_id),
        )

    def _staged_access_for_resolve(self, task_id: str) -> list[tuple]:
        return self._q(
            "SELECT created_at, payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'access.member_view' "
            "AND payload->>'route' = 'POST /api/console/escalations/{task_id}/resolve' "
            "AND payload->'subjects'->'task' @> jsonb_build_array(%s::text) "
            "ORDER BY created_at",
            (T1, task_id),
        )

    def _wait_db_clock_past(self, ts: datetime) -> datetime:
        """Observe PG18 `clock_timestamp() > ts` without sleeping."""
        deadline = time.monotonic() + BOUND
        while time.monotonic() < deadline:
            (cur_ts,) = self._q("SELECT clock_timestamp()")[0]
            if cur_ts > ts:
                return cur_ts
        self.fail(f"PG18 clock_timestamp() never advanced past {ts.isoformat()}")

    def _wait_for_notice_lock_waiters(
        self, locker_pid: int, expected_count: int
    ) -> list[tuple]:
        """Observe `expected_count` backends parked in PG18's lock queue behind
        `locker_pid` (including transitive tuple-lock waiters when two backends
        contend on the same locked row) on `spine.notices` `FOR NO KEY UPDATE`
        (zero sleeps)."""
        deadline = time.monotonic() + BOUND
        while time.monotonic() < deadline:
            rows = self._q(
                "WITH RECURSIVE chain(pid) AS ("
                "  VALUES (%s::int) "
                "  UNION "
                "  SELECT a.pid FROM pg_stat_activity a "
                "  JOIN chain c ON c.pid = ANY(pg_blocking_pids(a.pid)) "
                "  WHERE a.wait_event_type = 'Lock'"
                ") "
                "SELECT a.pid, a.query, a.xact_start "
                "FROM pg_stat_activity a "
                "JOIN chain c ON c.pid = a.pid "
                "WHERE a.pid <> %s "
                "AND a.wait_event_type = 'Lock' "
                "AND a.query LIKE '%%spine.notices%%' "
                "AND a.query LIKE '%%FOR NO KEY UPDATE%%'",
                (locker_pid, locker_pid),
            )
            if len(rows) >= expected_count:
                return rows
        self.fail(
            f"timed out waiting for {expected_count} backend(s) to block on "
            f"spine.notices behind locker pid {locker_pid}"
        )

    def _escalations_by_task(self, handle: str) -> dict[str, dict]:
        client = self._client(handle)
        r = client.get("/api/console/escalations")
        self.assertEqual(r.status_code, 200, r.text)
        return {e["task_id"]: e for e in r.json()["escalations"]}

    # ── F1 · Ordering race (now() vs post-lock clock_timestamp()) ──────

    def test_F1_ordering_race_resolve_tx_before_lock_vs_worker_reassignment_to_backup(
        self,
    ):
        """BLOCKING. `resolve_restore_reach_task` (`restore_reach.py:1959,2010`)
        stamps `resolved_at = now()` and `event_staging.created_at = DEFAULT now()`
        (the transaction's start timestamp BEFORE `FOR NO KEY UPDATE OF n`).

        When the backup operator's `POST /resolve` transaction opens before the
        notice lock and a second runtime `spine_app` connection commits worker
        reassignment (`owed.hold_unheld`) to that backup before the lock is
        acquired, HTTP 200 succeeds with `resolved_at` and the staged
        `restore_reach.resolved` `created_at` STRICTLY PRECEDING the backup
        holding's `assigned_at` and the departed holder's `ended_at`."""
        oncall = "sw-oncall-a"
        backup = "sw-backup-a"
        self._seat(oncall, "Sweep F1 OnCall")
        self._seat(backup, "Sweep F1 Backup")
        self._set_roster(APPROVER, oncall, backup)

        task = self._seed_held_task("f1")
        task_id, notice_id = task["task_id"], task["notice_id"]
        [h1] = self._holdings(task_id)
        self.assertEqual((h1["holder_ref"], h1["basis"]), (oncall, "on_call_contact"))

        # Primary departs so `owed.hold_unheld` will reassign to `backup`.
        self._set_active(oncall, False)
        self.addCleanup(self._set_active, oncall, True)

        gate = {
            "fired": False,
            "pid": None,
            "entered": threading.Event(),
            "release": threading.Event(),
        }
        gate_cursor_cls = _make_pre_lock_cursor_class(gate)
        app_dsn = self.app_dsn

        @contextlib.contextmanager
        def _gated_open_raw_conn(effective_tenant: str):
            conn = psycopg.connect(
                app_dsn, autocommit=True, cursor_factory=gate_cursor_cls
            )
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT set_config('app.tenant_id', %s, false)",
                        (effective_tenant,),
                    )
                yield conn
            finally:
                conn.close()

        backup_client = self._client(backup)
        response_box: dict = {}
        errors: list[BaseException] = []

        def run_resolve():
            try:
                response_box["resp"] = backup_client.post(
                    f"/api/console/escalations/{task_id}/resolve",
                    json={"reason": "reached the resident by phone on backup shift"},
                )
            except BaseException as exc:  # noqa: BLE001
                errors.append(exc)

        with mock.patch.object(console_api, "_open_raw_conn", _gated_open_raw_conn):
            t = threading.Thread(target=run_resolve)
            t.start()
            self.assertTrue(
                gate["entered"].wait(timeout=BOUND),
                "fixture: resolve transaction never reached pre-lock gate",
            )
            # Confirm on PG18 that the resolve backend already holds an open tx
            # (`xact_start` pinned) BEFORE acquiring `FOR NO KEY UPDATE OF n`.
            act = self._q(
                "SELECT state, xact_start FROM pg_stat_activity WHERE pid = %s",
                (gate["pid"],),
            )
            self.assertEqual(len(act), 1)
            self.assertEqual(act[0][0], "idle in transaction")
            resolve_xact_start = act[0][1]
            self.assertIsNotNone(resolve_xact_start)

            # Advance past `xact_start` deterministically (zero sleep) and commit
            # worker reassignment to `backup` on a second `spine_app` connection.
            self._wait_db_clock_past(resolve_xact_start)
            worker_conn = self._app_conn("s1182-f1-worker")
            owed.hold_unheld(worker_conn, tenant_id=T1, notice_id=notice_id)

            h1_after, h2_backup = self._holdings(task_id)
            self.assertEqual(
                (h1_after["holder_ref"], h1_after["ended_reason"]),
                (oncall, "holder_left"),
            )
            self.assertEqual(
                (h2_backup["holder_ref"], h2_backup["basis"], h2_backup["from_holding"]),
                (backup, "on_call_backup", h1["holding_id"]),
            )
            self.assertGreater(
                h2_backup["assigned_at"],
                resolve_xact_start,
                "fixture: backup assignment did not commit after resolve tx start",
            )

            gate["release"].set()
            t.join(timeout=BOUND)

        self.assertEqual(errors, [])
        resp = response_box["resp"]
        self.assertEqual(resp.status_code, 200, resp.text)

        returned_resolved_at = _at(resp.json()["resolved_at"])
        _, stored_resolved_at, stored_by, _ = self._task_state(task_id)
        [(staged_created_at, _payload)] = self._staged_resolved(task_id)
        [(access_created_at, _access_payload)] = self._staged_access_for_resolve(task_id)

        self.assertEqual(stored_by, backup)
        inversions = []
        for label, ts in (
            ("HTTP resolved_at", returned_resolved_at),
            ("DB restore_reach_tasks.resolved_at", stored_resolved_at),
            ("staged restore_reach.resolved created_at", staged_created_at),
            ("staged access.member_view created_at", access_created_at),
        ):
            if ts < h2_backup["assigned_at"]:
                inversions.append(
                    f"{label}={ts.isoformat()} < h2.assigned_at={h2_backup['assigned_at'].isoformat()}"
                )
        self.assertEqual(
            inversions,
            [],
            "closure timestamps preceded backup holding's assigned_at due to "
            "pre-lock now() instead of post-lock clock_timestamp(): "
            + "; ".join(inversions),
        )

    # ── F2 · Different signer closes another holder's task without take-over ─

    def test_F2_different_signer_closes_another_holders_task_without_takeover(self):
        """BLOCKING. Founder ruling of 2026-12-01 (`PRODUCT_RULINGS.md`, #1182):
        only the seat that holds a follow-up may close it; any other seat must
        first record taking it over with a reason, or be refused with nothing
        written. On `2a0a808f`, an eligible dispatcher who does not hold the
        follow-up closes the backup's task with HTTP 200 and no take-over."""
        backup = "sw-backup-b"
        self._seat(backup, "Sweep F2 Backup")
        self._set_roster(APPROVER, backup)

        task = self._seed_held_task("f2")
        task_id = task["task_id"]
        [holding] = self._holdings(task_id)
        self.assertEqual(holding["holder_ref"], backup)
        self.assertNotEqual(DISPATCHER, backup)

        dispatcher_client = self._client(DISPATCHER)
        r = dispatcher_client.post(
            f"/api/console/escalations/{task_id}/resolve",
            json={"reason": "closed by dispatcher without taking over"},
        )
        self.assertIn(
            r.status_code,
            (403, 409),
            f"non-holder {DISPATCHER!r} closed {backup!r}'s held follow-up "
            f"without taking over (HTTP {r.status_code}: {r.text}); response "
            f"keys={sorted(r.json().keys()) if r.status_code == 200 else []}",
        )
        _, resolved_at, _, _ = self._task_state(task_id)
        self.assertIsNone(
            resolved_at,
            "non-holder closed another seat's follow-up in the database",
        )
        self.assertEqual(self._staged_resolved(task_id), [])

    # ── F3 · Close response & seal omit holder and holding_id ──────────

    def test_F3_holder_close_omits_holder_and_holding_id_from_response_and_seal(self):
        """BLOCKING. Even when the rightful holder closes their own follow-up,
        neither the HTTP 200 response nor the sealed `restore_reach.resolved`
        event records `holder` or `holding_id`, severing the closure record from
        `spine.last_inch_holders` (`restore_reach.py:2009-2029`)."""
        holder = "sw-holder-c"
        self._seat(holder, "Sweep F3 Holder")
        self._set_roster(APPROVER, holder)

        task = self._seed_held_task("f3")
        task_id = task["task_id"]
        [holding] = self._holdings(task_id)
        self.assertEqual(holding["holder_ref"], holder)

        r = self._client(holder).post(
            f"/api/console/escalations/{task_id}/resolve",
            json={"reason": "holder knocked on the resident's door"},
        )
        self.assertEqual(r.status_code, 200, r.text)
        body = r.json()
        [(_created_at, seal_payload)] = self._staged_resolved(task_id)

        missing = []
        if body.get("holder") != holder:
            missing.append(f"HTTP response holder={body.get('holder')!r} (expected {holder!r})")
        if body.get("holding_id") != holding["holding_id"]:
            missing.append(
                f"HTTP response holding_id={body.get('holding_id')!r} "
                f"(expected {holding['holding_id']!r})"
            )
        if seal_payload.get("holder") != holder:
            missing.append(
                f"restore_reach.resolved holder={seal_payload.get('holder')!r} "
                f"(expected {holder!r})"
            )
        if seal_payload.get("holding_id") != holding["holding_id"]:
            missing.append(
                f"restore_reach.resolved holding_id={seal_payload.get('holding_id')!r} "
                f"(expected {holding['holding_id']!r})"
            )
        self.assertEqual(
            missing,
            [],
            "holder close omitted holder/holding_id from response and/or seal: "
            + "; ".join(missing),
        )

    # ── F4 · Unheld closure (unassigned, revoked/shield, ended/expired) ─

    def test_F4_unheld_task_closed_without_takeover_unassigned_revoked_and_ended(
        self,
    ):
        """BLOCKING. Founder ruling of 2026-12-01 (`PRODUCT_RULINGS.md`, #1182):
        'a follow-up nobody holds needs a take-over before it can be closed.'
        Witnesses all three unheld states on live PG18 (`spine_app`):
          (a) unassigned (`basis = 'none'`, `holder_ref IS NULL`),
          (b) revoked/departed or turned-shield holder (`SEAT_HOLDS = false`),
          (c) ended/expired holding (no live `ended_at IS NULL` row; deadline elapsed)."""
        # Seat with no campus-wide/on-call role so it is active & non-shield
        # while never resolving as a fallback holder in (a).
        unroled_closer = "sw-closer-d"
        self._seat(unroled_closer, "Sweep F4 Unroled Closer")
        closer_client = self._client(unroled_closer)

        # (a) Unassigned (`basis = 'none'`, `holder_ref IS NULL`).
        # Temporarily deactivate all seats that could resolve as fallback holders.
        candidates = [
            h
            for (h,) in self._q(
                "SELECT DISTINCT handle FROM spine.operators "
                "WHERE tenant_id = %s AND active AND handle <> %s",
                (T1, unroled_closer),
            )
        ]
        # Keep APPROVER active just long enough to approve the notice, then deactivate.
        others = [h for h in candidates if h != APPROVER]
        for h in others:
            self._set_active(h, False)
            self.addCleanup(self._set_active, h, True)
        self.addCleanup(self._set_active, APPROVER, True)

        # Draft & approve notice first while APPROVER is active, then deactivate APPROVER
        # before opening the task so `owed.hold` writes `basis = 'none', holder_ref = NULL`.
        type(self)._seq += 1
        n = type(self)._seq
        node_a = f"space-s1182-f4a-{n:03d}"
        ref_a = f"m-s1182-f4a-{n:03d}"
        self._q(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, epistemic_class, "
            "provenance) VALUES (%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
            "'{\"source_document\":\"sweep1182.pdf\"}')",
            (T1, self.release, self.ontology, node_a, f"Sweep Unheld {n}"),
        )
        card_a = str(
            self._q(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
                "VALUES (%s, 'triaged', 'none', 'none') RETURNING card_id",
                (T1,),
            )[0][0]
        )
        self._q(
            "INSERT INTO spine.declared_dependencies (tenant_id, member_ref, "
            "target_ref, target_kind, relation, placed_at) "
            "VALUES (%s, %s, %s, 'space', 'depends on it', %s)",
            (T1, ref_a, node_a, NOW - timedelta(days=5)),
        )
        with self.conn.cursor() as cur:
            seed_approver_cur(cur, T1, APPROVER)
        drafted_a = assess_and_draft(
            self.conn,
            tenant_id=T1,
            card_id=card_a,
            entities=[node_a],
            owner_ref=DUTY_OWNER,
            now=NOW,
        )
        notice_a = str(drafted_a["notice_id"])
        record_approval(
            self.conn,
            tenant_id=T1,
            notice_id=notice_a,
            approver_ref=APPROVER,
            reason="fictional outage on unheld hall",
        )
        self._q(
            "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
            "recipient_ref, channel, endpoint, state, accepted_at) "
            "VALUES (%s, %s, %s, 'email', %s, 'dispatched', "
            "now() - interval '65 minutes')",
            (T1, notice_a, ref_a, f"{ref_a}@example.edu"),
        )
        self._set_active(APPROVER, False)
        opener_a = self._app_conn("s1182-f4a-open")
        [opened_a] = open_restore_reach_tasks(opener_a, tenant_id=T1, notice_id=notice_a)
        task_a = opened_a["task_id"]
        [h_none] = self._holdings(task_a)
        self.assertEqual((h_none["holder_ref"], h_none["basis"]), (None, "none"))
        self.assertIsNone(self._escalations_by_task(unroled_closer)[task_a]["held_by"])

        r_a = closer_client.post(
            f"/api/console/escalations/{task_a}/resolve",
            json={"reason": "closing unassigned follow-up with no take-over"},
        )

        # Restore campus operators before sub-cases (b) and (c).
        for h in candidates:
            self._set_active(h, True)

        # (b) Revoked / departed holder (`SEAT_HOLDS = false`) before `hold_unheld` runs.
        revoked_holder = "sw-revoked-d"
        self._seat(revoked_holder, "Sweep F4b Revoked Holder")
        self._set_roster(APPROVER, revoked_holder)
        task_b = self._seed_held_task("f4b")["task_id"]
        [h_b] = self._holdings(task_b)
        self.assertEqual(h_b["holder_ref"], revoked_holder)
        self._set_active(revoked_holder, False)
        self.addCleanup(self._set_active, revoked_holder, True)
        self.assertIsNone(self._escalations_by_task(unroled_closer)[task_b]["held_by"])
        r_b = closer_client.post(
            f"/api/console/escalations/{task_b}/resolve",
            json={"reason": "closing task whose holder left, no take-over"},
        )

        # (b2) Holder turned shield (`SEAT_HOLDS = false`) before `hold_unheld` runs.
        [(orig_shield_backup,)] = self._q(
            "SELECT handle FROM spine.operator_roles "
            "WHERE tenant_id = %s AND role = 'shield_backup'",
            (T1,),
        )
        self.addCleanup(
            self._q,
            "UPDATE spine.operator_roles SET handle = %s "
            "WHERE tenant_id = %s AND role = 'shield_backup'",
            (orig_shield_backup, T1),
        )
        shielded_holder = "sw-shield-d"
        self._seat(shielded_holder, "Sweep F4b2 Shielded Holder")
        self._set_roster(APPROVER, shielded_holder)
        task_b2 = self._seed_held_task("f4b2")["task_id"]
        self._q(
            "UPDATE spine.operator_roles SET handle = %s "
            "WHERE tenant_id = %s AND role = 'shield_backup'",
            (shielded_holder, T1),
        )
        self.assertIsNone(self._escalations_by_task(unroled_closer)[task_b2]["held_by"])
        r_b2 = closer_client.post(
            f"/api/console/escalations/{task_b2}/resolve",
            json={"reason": "closing task whose holder became shield, no take-over"},
        )
        self._q(
            "UPDATE spine.operator_roles SET handle = %s "
            "WHERE tenant_id = %s AND role = 'shield_backup'",
            (orig_shield_backup, T1),
        )

        # (c) Ended & expired holding (no live `ended_at IS NULL` row; ack_deadline elapsed).
        ended_holder = "sw-ended-d"
        self._seat(ended_holder, "Sweep F4c Ended Holder")
        self._set_roster(APPROVER, ended_holder)
        task_c_meta = self._seed_held_task("f4c")
        task_c = task_c_meta["task_id"]
        [h_c] = self._holdings(task_c)
        self.assertEqual(h_c["holder_ref"], ended_holder)
        # End the live holding cleanly under 0152's guard so zero live holding exists.
        app_end = self._app_conn("s1182-f4c-end")
        app_end.execute(
            "UPDATE spine.last_inch_holders SET ended_at = now(), "
            "ended_reason = 'holder_left' "
            "WHERE tenant_id = %s AND holding_id = %s AND ended_at IS NULL",
            (T1, h_c["holding_id"]),
        )
        esc_c = self._escalations_by_task(unroled_closer)[task_c]
        self.assertEqual((esc_c["holding_id"], esc_c["held_by"]), (None, None))
        r_c = closer_client.post(
            f"/api/console/escalations/{task_c}/resolve",
            json={"reason": "closing task with ended holding and no live holder"},
        )

        failures = []
        for label, resp, tid in (
            ("unassigned (basis=none)", r_a, task_a),
            ("revoked/departed holder (active=false)", r_b, task_b),
            ("revoked/shield holder (SEAT_HOLDS=false)", r_b2, task_b2),
            ("ended holding (no live holding row)", r_c, task_c),
        ):
            if resp.status_code not in (403, 409):
                failures.append(f"{label}: got HTTP {resp.status_code}")
            elif self._task_state(tid)[1] is not None:
                failures.append(f"{label}: task closed in DB despite HTTP {resp.status_code}")
        self.assertEqual(
            failures,
            [],
            f"unheld follow-up(s) closed without take-over: {failures}",
        )

    # ── F5 · Independent Attack (a): mid-flight reassignment AWAY ──────

    def test_F5_midflight_reassignment_away_from_requester_still_closes_new_holders_task(
        self,
    ):
        """BLOCKING. Seat A holds the follow-up and starts `POST /resolve`;
        before Seat A acquires the notice lock, a second runtime `spine_app`
        connection commits reassignment of the holding from Seat A to Seat B
        (`ended_reason = 'taken_over'`, new live holding for Seat B); lock
        releases -> Seat A still closes Seat B's task with HTTP 200 (and with
        `resolved_at < H2.assigned_at`)."""
        seat_a = "sw-seat-a-e"
        seat_b = "sw-seat-b-e"
        self._seat(seat_a, "Sweep F5 Seat A")
        self._seat(seat_b, "Sweep F5 Seat B")
        self._set_roster(APPROVER, seat_a, seat_b)

        task = self._seed_held_task("f5")
        task_id, notice_id = task["task_id"], task["notice_id"]
        [h1] = self._holdings(task_id)
        self.assertEqual(h1["holder_ref"], seat_a)

        gate = {
            "fired": False,
            "pid": None,
            "entered": threading.Event(),
            "release": threading.Event(),
        }
        gate_cursor_cls = _make_pre_lock_cursor_class(gate)
        app_dsn = self.app_dsn

        @contextlib.contextmanager
        def _gated_open_raw_conn(effective_tenant: str):
            conn = psycopg.connect(
                app_dsn, autocommit=True, cursor_factory=gate_cursor_cls
            )
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT set_config('app.tenant_id', %s, false)",
                        (effective_tenant,),
                    )
                yield conn
            finally:
                conn.close()

        seat_a_client = self._client(seat_a)
        response_box: dict = {}
        errors: list[BaseException] = []

        def run_seat_a_resolve():
            try:
                response_box["resp"] = seat_a_client.post(
                    f"/api/console/escalations/{task_id}/resolve",
                    json={"reason": "seat A closing after task was taken over by seat B"},
                )
            except BaseException as exc:  # noqa: BLE001
                errors.append(exc)

        with mock.patch.object(console_api, "_open_raw_conn", _gated_open_raw_conn):
            t = threading.Thread(target=run_seat_a_resolve)
            t.start()
            self.assertTrue(
                gate["entered"].wait(timeout=BOUND),
                "fixture: seat A resolve never reached pre-lock gate",
            )
            [(state_a, xact_start_a)] = self._q(
                "SELECT state, xact_start FROM pg_stat_activity WHERE pid = %s",
                (gate["pid"],),
            )
            self.assertEqual(state_a, "idle in transaction")
            self._wait_db_clock_past(xact_start_a)

            # Second runtime `spine_app` connection reassigns the task AWAY from
            # Seat A to Seat B under the notice lock and commits.
            reassign_conn = self._app_conn("s1182-f5-reassign")
            with reassign_conn.transaction():
                with reassign_conn.cursor() as cur:
                    cur.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
                    cur.execute(
                        "SELECT notice_id FROM spine.notices "
                        "WHERE tenant_id = %s AND notice_id = %s "
                        "FOR NO KEY UPDATE",
                        (T1, notice_id),
                    )
                    cur.fetchone()
                    cur.execute(
                        "UPDATE spine.last_inch_holders "
                        "SET ended_at = now(), ended_reason = 'taken_over' "
                        "WHERE tenant_id = %s AND holding_id = %s "
                        "AND ended_at IS NULL",
                        (T1, h1["holding_id"]),
                    )
                    cur.execute(
                        "INSERT INTO spine.last_inch_holders "
                        "(tenant_id, task_id, holder_ref, basis, "
                        "ack_window_minutes, window_source, window_policy, "
                        "ack_deadline, from_holding) "
                        "SELECT tenant_id, task_id, %s, 'on_call_backup', "
                        "ack_window_minutes, window_source, window_policy, "
                        "ack_deadline, holding_id "
                        "FROM spine.last_inch_holders "
                        "WHERE tenant_id = %s AND holding_id = %s",
                        (seat_b, T1, h1["holding_id"]),
                    )

            h1_after, h2_seat_b = self._holdings(task_id)
            self.assertEqual(h1_after["ended_reason"], "taken_over")
            self.assertEqual(h2_seat_b["holder_ref"], seat_b)
            self.assertIsNone(h2_seat_b["ended_at"])

            gate["release"].set()
            t.join(timeout=BOUND)

        self.assertEqual(errors, [])
        resp = response_box["resp"]
        self.assertIn(
            resp.status_code,
            (403, 409),
            f"Seat A ({seat_a}) closed Seat B ({seat_b})'s reassigned task "
            f"mid-flight (HTTP {resp.status_code}: {resp.text}); "
            f"h2.assigned_at={h2_seat_b['assigned_at'].isoformat()}",
        )
        self.assertIsNone(
            self._task_state(task_id)[1],
            "Seat B's follow-up was closed by Seat A after reassignment",
        )
        self.assertEqual(self._staged_resolved(task_id), [])

    # ── F6 · Independent Attack (c1): mid-flight shield grant (pure PG lock) ─

    def test_F6_midflight_shield_role_grant_before_notice_lock_bypasses_ruling_140(
        self,
    ):
        """BLOCKING. Pure PostgreSQL `FOR UPDATE` row lock (zero mocks):
        Seat X holds the follow-up and starts `POST /resolve`, passing all
        pre-transaction shield checks (`_require_non_shield_operator`,
        `_forbid_shield_seat`), then blocks in PG18 on `FOR NO KEY UPDATE OF n`.
        While Seat X is observably parked in `pg_stat_activity`, Connection 2
        grants Seat X `shield_backup` (Ruling 140) and commits; the notice lock
        releases -> Seat X closes the operational follow-up with HTTP 200
        because `resolve_restore_reach_task` never calls
        `roles.require_active_non_shield_operator` inside its locked tx."""
        seat_x = "sw-shield-f"
        self._seat(seat_x, "Sweep F6 Shield Race")
        self._set_roster(APPROVER, seat_x)

        [(orig_shield_backup,)] = self._q(
            "SELECT handle FROM spine.operator_roles "
            "WHERE tenant_id = %s AND role = 'shield_backup'",
            (T1,),
        )
        self.addCleanup(
            self._q,
            "UPDATE spine.operator_roles SET handle = %s "
            "WHERE tenant_id = %s AND role = 'shield_backup'",
            (orig_shield_backup, T1),
        )

        task = self._seed_held_task("f6")
        task_id, notice_id = task["task_id"], task["notice_id"]

        # Hold the notice lock deterministically on a separate connection.
        lock_conn = self._owner_lock_conn("s1182-f6-locker")
        locker_pid = lock_conn.info.backend_pid
        with lock_conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s FOR UPDATE",
                (T1, notice_id),
            )
            self.assertIsNotNone(cur.fetchone())

        client_x = self._client(seat_x)
        response_box: dict = {}
        errors: list[BaseException] = []

        def run_resolve():
            try:
                response_box["resp"] = client_x.post(
                    f"/api/console/escalations/{task_id}/resolve",
                    json={"reason": "closing after mid-flight shield_backup grant"},
                )
            except BaseException as exc:  # noqa: BLE001
                errors.append(exc)

        t = threading.Thread(target=run_resolve)
        t.start()
        waiters = self._wait_for_notice_lock_waiters(locker_pid, 1)
        self.assertEqual(len(waiters), 1)

        # Grant `shield_backup` to `seat_x` on an independent committed tx.
        self._q(
            "UPDATE spine.operator_roles SET handle = %s "
            "WHERE tenant_id = %s AND role = 'shield_backup'",
            (seat_x, T1),
        )

        # Release the notice lock so the blocked HTTP request resumes.
        lock_conn.rollback()
        t.join(timeout=BOUND)

        self.assertEqual(errors, [])
        resp = response_box["resp"]

        # Also verify direct store defense-in-depth on a fresh task.
        direct_task = self._seed_held_task("f6-direct")["task_id"]
        direct_conn = self._app_conn("s1182-f6-direct")
        direct_refused = False
        try:
            resolve_restore_reach_task(
                direct_conn,
                tenant_id=T1,
                task_id=direct_task,
                resolver_ref="shield-officer",
                reason="direct store call as shield officer",
            )
        except ShieldSeatRefused:
            direct_refused = True

        self.assertEqual(
            resp.status_code,
            403,
            f"Ruling 140 TOCTOU bypass: seat granted `shield_backup` before "
            f"notice lock closed operational follow-up with HTTP {resp.status_code}: "
            f"{resp.text} (direct store refused shield-officer={direct_refused})",
        )
        self.assertEqual(resp.json().get("detail", {}).get("code"), "shield_seat")
        self.assertIsNone(self._task_state(task_id)[1])
        self.assertEqual(self._staged_resolved(task_id), [])
        self.assertTrue(
            direct_refused,
            "resolve_restore_reach_task accepted shield-officer directly without "
            "raising ShieldSeatRefused",
        )

    # ── F7 · Independent Attack (c2): mid-flight deactivation (pure PG lock) ─

    def test_F7_midflight_operator_deactivation_before_notice_lock_still_closes_task(
        self,
    ):
        """BLOCKING. Pure PostgreSQL `FOR UPDATE` row lock (zero mocks):
        Seat X holds the follow-up and starts `POST /resolve`, passing
        `require_operator`, then blocks in PG18 on `FOR NO KEY UPDATE OF n`.
        While Seat X is parked on the lock, Connection 2 deactivates Seat X
        (`spine.operators.active = false`) and commits; lock releases ->
        deactivated Seat X still returns HTTP 200 and closes the task."""
        seat_x = "sw-deact-g"
        self._seat(seat_x, "Sweep F7 Deactivated")
        self._set_roster(APPROVER, seat_x)
        self.addCleanup(self._set_active, seat_x, True)

        task = self._seed_held_task("f7")
        task_id, notice_id = task["task_id"], task["notice_id"]

        lock_conn = self._owner_lock_conn("s1182-f7-locker")
        locker_pid = lock_conn.info.backend_pid
        with lock_conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s FOR UPDATE",
                (T1, notice_id),
            )
            self.assertIsNotNone(cur.fetchone())

        client_x = self._client(seat_x)
        response_box: dict = {}
        errors: list[BaseException] = []

        def run_resolve():
            try:
                response_box["resp"] = client_x.post(
                    f"/api/console/escalations/{task_id}/resolve",
                    json={"reason": "closing after mid-flight operator deactivation"},
                )
            except BaseException as exc:  # noqa: BLE001
                errors.append(exc)

        t = threading.Thread(target=run_resolve)
        t.start()
        waiters = self._wait_for_notice_lock_waiters(locker_pid, 1)
        self.assertEqual(len(waiters), 1)

        # Deactivate `seat_x` on an independent committed transaction.
        self._set_active(seat_x, False)

        lock_conn.rollback()
        t.join(timeout=BOUND)

        self.assertEqual(errors, [])
        resp = response_box["resp"]
        self.assertIn(
            resp.status_code,
            (401, 403, 409),
            f"deactivated operator {seat_x!r} bypassed session revocation after "
            f"blocking on notice lock and closed follow-up with HTTP "
            f"{resp.status_code}: {resp.text}",
        )
        self.assertIsNone(self._task_state(task_id)[1])
        self.assertEqual(self._staged_resolved(task_id), [])

    # ── F8 · Independent bonus: owed.hold_unheld now() history inversion ─

    def test_F8_owed_hold_unheld_now_vs_clock_timestamp_inverts_holding_history(
        self,
    ):
        """BLOCKING. `owed.hold_unheld` (`owed.py:579`, `0152:46`) also stamps
        `ended_at = now()` and `assigned_at = DEFAULT now()` (transaction start
        time BEFORE `FOR NO KEY UPDATE` on `spine.notices`).

        When worker beat 1 starts its transaction before the notice lock, beat 2
        commits holding H2 (`assigned_at = T2 > T1`) and H2's holder then leaves,
        beat 1 acquires the lock and writes `H2.ended_at = T1 < H2.assigned_at`
        and `H3.assigned_at = T1 < H2.assigned_at` — inverting the append-only
        holding chain."""
        first = "sw-first-h"
        second = "sw-second-h"
        self._seat(first, "Sweep F8 First")
        self._seat(second, "Sweep F8 Second")
        self._set_roster(APPROVER, first, second)
        self.addCleanup(self._set_active, first, True)
        self.addCleanup(self._set_active, second, True)

        task = self._seed_held_task("f8")
        task_id, notice_id = task["task_id"], task["notice_id"]
        [h1] = self._holdings(task_id)
        self.assertEqual(h1["holder_ref"], first)

        # First holder leaves so beat 1 enters `hold_unheld`'s per-task tx.
        self._set_active(first, False)

        gate = {
            "fired": False,
            "pid": None,
            "entered": threading.Event(),
            "release": threading.Event(),
        }
        beat1_conn = self._app_conn(
            "s1182-f8-beat1", cursor_factory=_make_pre_lock_cursor_class(gate)
        )
        errors: list[BaseException] = []

        def run_beat1():
            try:
                owed.hold_unheld(beat1_conn, tenant_id=T1, notice_id=notice_id)
            except BaseException as exc:  # noqa: BLE001
                errors.append(exc)

        t = threading.Thread(target=run_beat1)
        t.start()
        self.assertTrue(
            gate["entered"].wait(timeout=BOUND),
            "fixture: beat 1 never reached pre-lock gate",
        )
        [(state_1, xact_start_1)] = self._q(
            "SELECT state, xact_start FROM pg_stat_activity WHERE pid = %s",
            (gate["pid"],),
        )
        self.assertEqual(state_1, "idle in transaction")
        self._wait_db_clock_past(xact_start_1)

        # Beat 2 runs completely on a second `spine_app` connection: H1 -> H2 (`second`).
        beat2_conn = self._app_conn("s1182-f8-beat2")
        owed.hold_unheld(beat2_conn, tenant_id=T1, notice_id=notice_id)
        # Now `second` leaves too so beat 1 replaces H2 with H3 (campus fallback).
        self._set_active(second, False)

        gate["release"].set()
        t.join(timeout=BOUND)
        self.assertEqual(errors, [])

        # Fetch by lineage (`from_holding` chain) rather than `assigned_at` order.
        rows = self._q(
            "SELECT holding_id::text, holder_ref, assigned_at, ended_at, "
            "ended_reason, from_holding::text FROM spine.last_inch_holders "
            "WHERE tenant_id = %s AND task_id = %s",
            (T1, task_id),
        )
        by_id = {
            r[0]: {
                "holding_id": r[0],
                "holder_ref": r[1],
                "assigned_at": r[2],
                "ended_at": r[3],
                "ended_reason": r[4],
                "from_holding": r[5],
            }
            for r in rows
        }
        self.assertEqual(len(by_id), 3, by_id)
        h1_row = by_id[h1["holding_id"]]
        [h2_row] = [r for r in by_id.values() if r["from_holding"] == h1_row["holding_id"]]
        [h3_row] = [r for r in by_id.values() if r["from_holding"] == h2_row["holding_id"]]

        self.assertEqual(h2_row["holder_ref"], second)
        self.assertIsNotNone(h2_row["ended_at"])
        inversions = []
        if h2_row["ended_at"] < h2_row["assigned_at"]:
            inversions.append(
                f"H2.ended_at ({h2_row['ended_at'].isoformat()}) < "
                f"H2.assigned_at ({h2_row['assigned_at'].isoformat()})"
            )
        if h3_row["assigned_at"] < h2_row["assigned_at"]:
            inversions.append(
                f"H3.assigned_at ({h3_row['assigned_at'].isoformat()}) < "
                f"H2.assigned_at ({h2_row['assigned_at'].isoformat()})"
            )
        self.assertEqual(
            inversions,
            [],
            "owed.hold_unheld inverted holding lineage timestamps via pre-lock "
            "now(): " + "; ".join(inversions),
        )

    # ── C1 · Passing control: concurrent double-close serialization ────

    def test_C1_concurrent_double_close_serializes_cleanly_with_single_sealed_event(
        self,
    ):
        """PASSING CONTROL (Attack b). Pure PostgreSQL `FOR UPDATE` notice lock:
        two concurrent `POST /resolve` requests by the holder on two `spine_app`
        connections both park on `FOR NO KEY UPDATE OF n` in `pg_stat_activity`.
        On release, exactly one wins (HTTP 200), one loses (HTTP 409 naming the
        operator and never the member), and the ledger/event state holds one
        `restore_reach.resolved`, one `access.member_view`, and zero quarantine rows."""
        holder = "sw-holder-ca"
        self._seat(holder, "Sweep C1 Holder")
        self._set_roster(APPROVER, holder)

        task = self._seed_held_task("c1")
        task_id, notice_id, member_ref = (
            task["task_id"],
            task["notice_id"],
            task["member_ref"],
        )

        lock_conn = self._owner_lock_conn("s1182-c1-locker")
        locker_pid = lock_conn.info.backend_pid
        with lock_conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s FOR UPDATE",
                (T1, notice_id),
            )
            self.assertIsNotNone(cur.fetchone())

        client_1 = self._client(holder)
        client_2 = self._client(holder)
        results: dict[str, object] = {}
        errors: list[BaseException] = []

        def worker_call(slot: str, client: TestClient):
            try:
                results[slot] = client.post(
                    f"/api/console/escalations/{task_id}/resolve",
                    json={"reason": f"concurrent close attempt {slot}"},
                )
            except BaseException as exc:  # noqa: BLE001
                errors.append(exc)

        t1 = threading.Thread(target=worker_call, args=("a", client_1))
        t2 = threading.Thread(target=worker_call, args=("b", client_2))
        t1.start()
        t2.start()

        waiters = self._wait_for_notice_lock_waiters(locker_pid, 2)
        self.assertEqual(len(waiters), 2)

        lock_conn.rollback()
        t1.join(timeout=BOUND)
        t2.join(timeout=BOUND)

        self.assertEqual(errors, [])
        resps = [results["a"], results["b"]]
        statuses = sorted(r.status_code for r in resps)
        self.assertEqual(statuses, [200, 409], [(r.status_code, r.text) for r in resps])

        loser = next(r for r in resps if r.status_code == 409)
        self.assertIn(holder, loser.json()["detail"])
        self.assertNotIn(member_ref, loser.text)

        self.assertEqual(len(self._staged_resolved(task_id)), 1)
        self.assertEqual(len(self._staged_access_for_resolve(task_id)), 1)

        fold_staging(self.conn, tenant_id=T1)
        folded = self._q(
            "SELECT actor_type, actor_ref, payload->>'resolved_reason' "
            "FROM spine.events "
            "WHERE tenant_id = %s AND literal = 'restore_reach.resolved' "
            "AND payload->>'task_id' = %s",
            (T1, task_id),
        )
        self.assertEqual(len(folded), 1)
        _, resolved_at, resolved_by, resolved_reason = self._task_state(task_id)
        self.assertIsNotNone(resolved_at)
        self.assertEqual(folded[0], ("human", resolved_by, resolved_reason))
        quarantined = self._q(
            "SELECT count(*) FROM spine.staging_quarantine "
            "WHERE tenant_id = %s AND staging_row::text LIKE %s",
            (T1, f"%{task_id}%"),
        )[0][0]
        self.assertEqual(quarantined, 0)

    # ── C2 · Passing control: spine_app FORCE RLS on HTTP/runtime path ─

    def test_C2_spine_app_force_rls_enforced_on_http_runtime_and_cross_tenant_resolve_refused(
        self,
    ):
        """PASSING CONTROL (Attack d). Proves `spine_app` (`NOSUPERUSER
        NOBYPASSRLS`) with `FORCE ROW LEVEL SECURITY` binds across the HTTP and
        runtime DB path:
          1. Runtime connections run as `spine_app` with `row_security_active = true`
             on `restore_reach_tasks`, `last_inch_holders`, and `event_staging`.
          2. Unset `app.tenant_id` reads 0 rows under FORCE RLS and fails closed
             loudly in `read_escalations` and `resolve_restore_reach_task`.
          3. `spine_app` is refused `DELETE` on `spine.last_inch_holders` and
             `spine.event_staging`.
          4. Cross-tenant `POST /resolve` answers flat HTTP 404 leaving the rival
             campus's task open and staging zero events.
          5. Static `shield-officer` seat is refused HTTP 403 `shield_seat`
             before lock acquisition."""
        # 1. Verify runtime role and FORCE RLS active on the exact HTTP DSN.
        probe = self._app_conn("s1182-c2-rls")
        with probe.cursor() as cur:
            cur.execute(
                "SELECT current_user, session_user, "
                "pg_catalog.row_security_active('spine.restore_reach_tasks'::regclass), "
                "pg_catalog.row_security_active('spine.last_inch_holders'::regclass), "
                "pg_catalog.row_security_active('spine.event_staging'::regclass)"
            )
            cuser, suser, rls_tasks, rls_holders, rls_staging = cur.fetchone()
        self.assertEqual(cuser, "spine_app")
        self.assertEqual(suser, self.login)
        self.assertTrue(rls_tasks)
        self.assertTrue(rls_holders)
        self.assertTrue(rls_staging)

        # Seed a live T1 task held by `c2_holder`.
        c2_holder = "sw-holder-cb"
        self._seat(c2_holder, "Sweep C2 Holder")
        self._set_roster(APPROVER, c2_holder)
        t1_task = self._seed_held_task("c2-t1")

        # 2. Unset GUC on `spine_app`: raw SELECT returns 0 rows under FORCE RLS,
        # and product APIs raise `ValueError` naming `app.tenant_id`.
        bare = self._app_conn("s1182-c2-bare", tenant_id=None)
        with bare.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.restore_reach_tasks")
            self.assertEqual(cur.fetchone()[0], 0)
            cur.execute("SELECT count(*) FROM spine.last_inch_holders")
            self.assertEqual(cur.fetchone()[0], 0)
        with self.assertRaises(ValueError) as err_read:
            read_escalations(bare, tenant_id=T1)
        self.assertIn("app.tenant_id", str(err_read.exception))
        with self.assertRaises(ValueError) as err_res:
            resolve_restore_reach_task(
                bare,
                tenant_id=T1,
                task_id=t1_task["task_id"],
                resolver_ref=c2_holder,
                reason="unset guc probe",
            )
        self.assertIn("app.tenant_id", str(err_res.exception))

        # 3. `spine_app` cannot DELETE from `last_inch_holders` or `event_staging`.
        with self.assertRaises(
            (psycopg.errors.InsufficientPrivilege, psycopg.errors.CheckViolation)
        ):
            probe.execute(
                "DELETE FROM spine.last_inch_holders WHERE task_id = %s",
                (t1_task["task_id"],),
            )
        with self.assertRaises(
            (psycopg.errors.InsufficientPrivilege, psycopg.errors.CheckViolation)
        ):
            probe.execute(
                "DELETE FROM spine.event_staging WHERE tenant_id = %s", (T1,)
            )

        # 4. Cross-tenant isolation under `spine_app` + FORCE RLS via HTTP POST /resolve.
        t2_id = str(uuid.uuid4())
        t2_owner = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(t2_owner.close)
        with t2_owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true)",
                (t2_id, f"rival-s1182-{t2_id[:8]}", "Rival Sweep College"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t2_id,))
            seed_approver_cur(cur, t2_id, APPROVER)
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s, %s, %s, "
                "'{\"source\":\"sweep1182 rival\"}')",
                (t2_id, self.release, self.ontology),
            )
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s, %s, %s, 'space-s1182-rival', 'space', "
                "'Rival Hall', 'asserted_fact', '{\"source_document\":\"r.pdf\"}')",
                (t2_id, self.release, self.ontology),
            )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
                "VALUES (%s, 'triaged', 'none', 'none') RETURNING card_id",
                (t2_id,),
            )
            t2_card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.declared_dependencies (tenant_id, member_ref, "
                "target_ref, target_kind, relation, placed_at) "
                "VALUES (%s, 'rival-person-c2', 'space-s1182-rival', 'space', "
                "'depends on it', %s)",
                (t2_id, NOW - timedelta(days=5)),
            )
        t2_draft = assess_and_draft(
            t2_owner,
            tenant_id=t2_id,
            card_id=t2_card,
            entities=["space-s1182-rival"],
            owner_ref=DUTY_OWNER,
            now=NOW,
        )
        t2_notice = str(t2_draft["notice_id"])
        record_approval(
            t2_owner,
            tenant_id=t2_id,
            notice_id=t2_notice,
            approver_ref=APPROVER,
            reason="fictional rival outage",
        )
        with t2_owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
                "recipient_ref, channel, endpoint, state, accepted_at) "
                "VALUES (%s, %s, 'rival-person-c2', 'email', "
                "'rival-c2@example.edu', 'dispatched', "
                "now() - interval '65 minutes')",
                (t2_id, t2_notice),
            )
        t2_app = self._app_conn("s1182-c2-t2-open", tenant_id=t2_id)
        [t2_opened] = open_restore_reach_tasks(
            t2_app, tenant_id=t2_id, notice_id=t2_notice
        )
        rival_task_id = t2_opened["task_id"]

        r_cross = self._client(c2_holder).post(
            f"/api/console/escalations/{rival_task_id}/resolve",
            json={"reason": "cross-campus attempt"},
        )
        self.assertEqual(r_cross.status_code, 404, r_cross.text)
        self.assertIn("does not say which", r_cross.json()["detail"])
        self.assertNotIn("rival-person-c2", r_cross.text)
        with t2_owner.cursor() as cur:
            cur.execute(
                "SELECT resolved_at FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND task_id = %s",
                (t2_id, rival_task_id),
            )
            self.assertIsNone(cur.fetchone()[0])

        # 5. Static shield seat is refused HTTP 403 `shield_seat` on HTTP route.
        r_shield = self._client("shield-officer").post(
            f"/api/console/escalations/{t1_task['task_id']}/resolve",
            json={"reason": "static shield refusal control"},
        )
        self.assertEqual(r_shield.status_code, 403, r_shield.text)
        self.assertEqual(r_shield.json()["detail"]["code"], "shield_seat")
        self.assertIsNone(self._task_state(t1_task["task_id"])[1])


if __name__ == "__main__":
    unittest.main()
