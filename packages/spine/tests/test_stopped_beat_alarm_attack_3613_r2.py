"""Adversarial attack witness for PR #3613 Round 2 (head 2e5164a6).

Four blocking defects in the recovered stopped-beat alarm change, each held
open by construction with fictional data only:

  B1. `packages/spine/console/posture.py::read_beat_alarm` skips
      `conn.transaction()` and `SET TRANSACTION ISOLATION LEVEL REPEATABLE
      READ, READ ONLY` whenever `conn.autocommit is True` (the exact mode of
      `console_api._conn()` serving `GET /api/console/beat-alarm`, and of
      `stopped_beat_alarm_fixture.session()`), and runs 6 separate statements
      without an atomic CTE on `INTRANS` (`READ COMMITTED`) callers.
      Concurrent delivery + send-freeze flips tear `BeatAlarm` (reporting
      `held_by_send_freeze` for an already-delivered page or
      `not_yet_delivered` for a frozen-then-delivered page), breaking the
      PR's own snapshot-cure test and reaching standing mark #1188 by a new
      door.

  B2. `packages/spine/console/posture.py::read_beat_alarm` queries only
      `SELECT 1 FROM spine.oncall_roster WHERE tenant_id = %(t)s AND slot =
      'primary' LIMIT 1` when an unacknowledged `stopped_beat` page has zero
      delivery attempts, ignoring `spine.page_deliveries` (`phase =
      'manual_required'`) and latest-revision operational seat eligibility
      (`#3159`). When `page_delivery.beat()` suppresses SMS delivery for an
      inactive/shield/missing roster seat and moves the page permanently to
      `manual_required`, `read_beat_alarm` reports `not_yet_delivered`
      ("not sent yet: no delivery pass has reached it, or no seam is set") —
      an untruth on the operator console.

  B3. `packages/spine/tests/stopped_beat_alarm_fixture.py::AlarmFixture.campus`
      and `test_stopped_beat_alarm_change_control.py` insert roster seats
      (`r-okafor`, `alarm-backup`) into `spine.oncall_roster` on newly
      created synthetic campuses without inserting active rows into
      `spine.operators`, breaking PR #3613's own PostgreSQL alarm tests when
      merged with live `main` (`#3159` `_operational_seat_eligible_sql`).

  B4. `web/src/console/ConsoleShell.tsx::BeatAlarmRows` (i) never subscribes
      to `useActed('dispatch')`, so acknowledging a `stopped_beat` page in
      `<Dispatch />` on `/console` clears the page from Dispatch while the
      adjacent `Beat alarm` rail remains stale on `not yet acknowledged.`;
      and (ii) checks only `if (a)` on a 200 response, silently swallowing
      malformed truthy JSON (`[]`, `{}`, `"ok"`, `42`) as calm empty state
      instead of admitting `Beat alarm: could not read`.
"""
from __future__ import annotations

from datetime import datetime, timezone
import enum
import importlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import types
import unittest

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

TENANT = "00000000-0000-4000-8000-0000a1a03613"
PAGE_ID = "cccccccc-0000-4000-8000-000000003613"
T0 = datetime(2026, 11, 4, 0, 0, tzinfo=timezone.utc)
T1 = datetime(2026, 11, 4, 0, 1, tzinfo=timezone.utc)


class _AtomicSingleStatementObserved(Exception):
    """Sentinel raised by the MVCC simulator when an INTRANS caller folds
    the entire read_beat_alarm snapshot into one atomic CTE SQL statement."""


def _load_posture_and_tx_status():
    """Import the real `packages.spine.console.posture` and
    `psycopg.pq.TransactionStatus`. When running in a stdlib-only local
    environment without `psycopg`/`pydantic` wheels, install minimal
    in-memory compatibility shims solely for missing third-party packages
    so the exact unmodified product module runs identically."""
    installed: dict[str, types.ModuleType | None] = {}
    try:
        from psycopg.pq import TransactionStatus as tx_status
    except ImportError:
        class _FallbackTxStatus(enum.IntEnum):
            IDLE = 0
            ACTIVE = 1
            INTRANS = 2
            INERROR = 3
            UNKNOWN = 4

        psycopg_mod = types.ModuleType("psycopg")
        pq_mod = types.ModuleType("psycopg.pq")
        pq_mod.TransactionStatus = _FallbackTxStatus
        psycopg_mod.pq = pq_mod
        for name, mod in (("psycopg", psycopg_mod), ("psycopg.pq", pq_mod)):
            installed[name] = sys.modules.get(name)
            sys.modules[name] = mod
        tx_status = _FallbackTxStatus

    try:
        import pydantic  # noqa: F401
    except ImportError:
        pydantic_mod = types.ModuleType("pydantic")

        class _ConfigDict(dict):
            pass

        class _BaseModel:
            def __init__(self, **kwargs):
                for cls in reversed(type(self).__mro__):
                    for key in getattr(cls, "__annotations__", {}):
                        if hasattr(cls, key):
                            setattr(self, key, getattr(cls, key))
                for key, val in kwargs.items():
                    setattr(self, key, val)

            def model_copy(self, *, update=None):
                data = dict(self.__dict__)
                if update:
                    data.update(update)
                return type(self)(**data)

            def model_dump(self):
                return dict(self.__dict__)

        def _model_validator(**_kw):
            return lambda fn: fn

        pydantic_mod.BaseModel = _BaseModel
        pydantic_mod.ConfigDict = _ConfigDict
        pydantic_mod.model_validator = _model_validator
        installed["pydantic"] = sys.modules.get("pydantic")
        sys.modules["pydantic"] = pydantic_mod

    mod_name = "packages.spine.console.posture"
    prior_posture = sys.modules.get(mod_name)
    if installed and prior_posture is not None:
        sys.modules.pop(mod_name, None)
    posture = importlib.import_module(mod_name)
    if getattr(posture, "_PgTransactionStatus", None) is None:
        posture._PgTransactionStatus = tx_status
        posture._TX_IDLE = tx_status.IDLE
        posture._TX_INTRANS = tx_status.INTRANS

    def cleanup():
        if installed:
            sys.modules.pop(mod_name, None)
            if prior_posture is not None:
                sys.modules[mod_name] = prior_posture
            for name, prev in installed.items():
                if prev is None:
                    sys.modules.pop(name, None)
                else:
                    sys.modules[name] = prev

    return posture, tx_status, cleanup


class _MVCCWorld:
    """Deterministic MVCC model: REPEATABLE READ freezes a snapshot copy for
    the transaction; autocommit=True or READ COMMITTED INTRANS observes
    concurrent committed writes between statements."""

    def __init__(
        self,
        *,
        attempt=None,
        frozen_campus=False,
        roster_has_primary=True,
        manual_required=False,
        primary_operator_active=True,
    ):
        self.state = dict(
            looked_at=T1,
            page=(PAGE_ID, T0, None, None),
            attempt=attempt,
            roster_has_primary=roster_has_primary,
            frozen_globally=False,
            frozen_campus=frozen_campus,
            manual_required=manual_required,
            primary_operator_active=primary_operator_active,
        )

    def snapshot(self):
        return dict(self.state)


class _SimCursor:
    def __init__(self, conn):
        self._conn = conn
        self._row = None

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql, params=None):
        s = " ".join(str(sql).split())
        self._conn.executed.append(s)
        if "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ" in s:
            if not self._conn._in_tx:
                raise RuntimeError("SET TRANSACTION requires an active transaction")
            self._conn._rr_snapshot = self._conn.world.snapshot()
            self._row = None
            return
        if (
            self._conn.signal_atomic_cte
            and "spine.page_delivery_attempts" in s
            and "global_send_freeze" in s
        ):
            raise _AtomicSingleStatementObserved(s)
        view = (
            self._conn._rr_snapshot
            if self._conn._rr_snapshot is not None
            else self._conn.world.state
        )
        if "current_tenant" in s:
            self._row = (TENANT,)
        elif "spine.tenants" in s and "observer_looked_at" in s:
            self._row = (view["looked_at"],)
        elif "spine.pages" in s and "stopped_beat" in s:
            self._row = view["page"]
        elif "spine.page_delivery_attempts" in s:
            self._row = view["attempt"]
        elif "spine.page_deliveries" in s:
            if not view["manual_required"]:
                self._row = None
            elif "SELECT 1" in s.upper():
                self._row = (1,)
            else:
                self._row = ("manual_required",)
        elif "spine.oncall_roster" in s:
            if "spine.operators" in s:
                self._row = (
                    (1,)
                    if (view["roster_has_primary"] and view["primary_operator_active"])
                    else None
                )
            else:
                self._row = (1,) if view["roster_has_primary"] else None
        elif "global_send_freeze" in s:
            self._row = (view["frozen_globally"], view["frozen_campus"])
        else:
            self._row = None
        if self._conn.on_after_execute is not None:
            self._conn.on_after_execute(s)

    def fetchone(self):
        return self._row


class _SimTx:
    def __init__(self, conn):
        self._conn = conn

    def __enter__(self):
        self._conn.tx_entries += 1
        self._conn._in_tx = True
        self._conn._prev_status = self._conn.info.transaction_status
        self._conn.info.transaction_status = self._conn.tx_enum.INTRANS
        return self

    def __exit__(self, *_exc):
        self._conn._in_tx = False
        self._conn._rr_snapshot = None
        self._conn.info.transaction_status = self._conn._prev_status
        return False


class _SimConn:
    def __init__(
        self,
        world,
        tx_enum,
        *,
        autocommit,
        tx_status,
        on_after_execute=None,
        signal_atomic_cte=False,
    ):
        self.world = world
        self.tx_enum = tx_enum
        self.closed = False
        self.autocommit = autocommit
        self.info = types.SimpleNamespace(transaction_status=tx_status)
        self.executed: list[str] = []
        self.tx_entries = 0
        self._in_tx = tx_status is tx_enum.INTRANS
        self._rr_snapshot = None
        self.on_after_execute = on_after_execute
        self.signal_atomic_cte = signal_atomic_cte

    def transaction(self):
        return _SimTx(self)

    def cursor(self):
        return _SimCursor(self)


class StoppedBeatAlarmAttack3613R2(unittest.TestCase):
    def test_B1_read_beat_alarm_uses_repeatable_read_snapshot_on_autocommit_and_single_cte_on_intrans(self):
        """B1: GET /api/console/beat-alarm uses console_api._conn()
        (autocommit=True, IDLE). read_beat_alarm MUST enter a REPEATABLE READ,
        READ ONLY transaction on autocommit=True IDLE connections (never skip
        transaction()), and MUST fold INTRANS callers into one atomic CTE so
        concurrent delivery + freeze flips cannot tear BeatAlarm."""
        console_api_src = (REPO / "packages/spine/api/console_api.py").read_text(encoding="utf-8")
        self.assertIn(
            "psycopg.connect(_dsn(), autocommit=True)",
            console_api_src,
            "precondition: console_api._conn() opens autocommit=True connections",
        )
        posture, tx_status, cleanup = _load_posture_and_tx_status()
        self.addCleanup(cleanup)

        # Case A: autocommit=True IDLE (open -> concurrent delivery + freeze after attempts read)
        world_a = _MVCCWorld(attempt=None, frozen_campus=False)
        raced_a = []

        def race_a(sql: str):
            if "spine.page_delivery_attempts" in sql and not raced_a:
                raced_a.append(True)
                world_a.state["attempt"] = ("accepted", "r-okafor")
                world_a.state["frozen_campus"] = True

        conn_a = _SimConn(
            world_a, tx_status, autocommit=True, tx_status=tx_status.IDLE,
            on_after_execute=race_a,
        )
        alarm_a = posture.read_beat_alarm(conn_a, tenant_id=TENANT)
        self.assertEqual(
            conn_a.tx_entries, 1,
            "read_beat_alarm skipped conn.transaction() on autocommit=True IDLE "
            f"(console_api._conn() shape); executed={conn_a.executed}",
        )
        self.assertIn("REPEATABLE READ", conn_a.executed[0])
        self.assertEqual(
            alarm_a.delivery, "not_yet_delivered",
            f"torn read on autocommit=True: reported {alarm_a.delivery!r} (hold_scope={alarm_a.hold_scope!r})",
        )
        self.assertIsNone(alarm_a.hold_scope)

        # Case B: autocommit=True IDLE (frozen -> concurrent lift + delivery after attempts read)
        world_b = _MVCCWorld(attempt=None, frozen_campus=True)
        raced_b = []

        def race_b(sql: str):
            if "spine.page_delivery_attempts" in sql and not raced_b:
                raced_b.append(True)
                world_b.state["frozen_campus"] = False
                world_b.state["attempt"] = ("accepted", "r-okafor")

        conn_b = _SimConn(
            world_b, tx_status, autocommit=True, tx_status=tx_status.IDLE,
            on_after_execute=race_b,
        )
        alarm_b = posture.read_beat_alarm(conn_b, tenant_id=TENANT)
        self.assertEqual(
            alarm_b.delivery, "held_by_send_freeze",
            f"torn read on autocommit=True frozen->lift: reported {alarm_b.delivery!r}",
        )

        # Case C: INTRANS (READ COMMITTED caller) must not tear across multiple statements
        world_c = _MVCCWorld(attempt=None, frozen_campus=False)
        raced_c = []

        def race_c(sql: str):
            if "spine.page_delivery_attempts" in sql and not raced_c:
                raced_c.append(True)
                world_c.state["attempt"] = ("accepted", "r-okafor")
                world_c.state["frozen_campus"] = True

        conn_c = _SimConn(
            world_c, tx_status, autocommit=False, tx_status=tx_status.INTRANS,
            on_after_execute=race_c, signal_atomic_cte=True,
        )
        try:
            alarm_c = posture.read_beat_alarm(conn_c, tenant_id=TENANT)
        except _AtomicSingleStatementObserved:
            pass
        else:
            self.assertEqual(
                alarm_c.delivery, "not_yet_delivered",
                "torn read on INTRANS (READ COMMITTED) connection: read_beat_alarm "
                f"ran {len(conn_c.executed)} separate queries and reported {alarm_c.delivery!r}",
            )

    def test_B2_read_beat_alarm_does_not_report_not_yet_delivered_for_manual_required_or_ineligible_seat(self):
        """B2: Under #3159 (`page_delivery.py`), when the roster primary (and
        any backup) is inactive, shield, or missing from `spine.operators`,
        `page_delivery.beat()` suppresses SMS (zero attempt rows) and writes
        `spine.page_deliveries(phase='manual_required')`. `read_beat_alarm`
        must not lie that delivery is `not_yet_delivered` ("no delivery pass
        has reached it, or no seam is set")."""
        posture, tx_status, cleanup = _load_posture_and_tx_status()
        self.addCleanup(cleanup)

        world = _MVCCWorld(
            attempt=None,
            frozen_campus=False,
            roster_has_primary=True,
            manual_required=True,
            primary_operator_active=False,
        )
        conn = _SimConn(world, tx_status, autocommit=False, tx_status=tx_status.IDLE)
        alarm = posture.read_beat_alarm(conn, tenant_id=TENANT)
        self.assertNotEqual(
            alarm.delivery, "not_yet_delivered",
            "read_beat_alarm ignored spine.page_deliveries (manual_required) "
            "and spine.operators eligibility (#3159), reporting 'not_yet_delivered' "
            f"even though automated SMS delivery was suppressed; SQL={conn.executed}",
        )

    def test_B3_stopped_beat_alarm_fixture_seeds_active_operators_for_every_roster_seat(self):
        """B3: Live main (#3159) requires every operational roster seat in
        `spine.oncall_roster` to satisfy `_operational_seat_eligible_sql`
        (active, non-shield row in `spine.operators`). Both
        `stopped_beat_alarm_fixture.py` (new synthetic campuses) and
        `test_stopped_beat_alarm_change_control.py` (`alarm-backup`) insert
        seats into `spine.oncall_roster` without seeding `spine.operators`,
        breaking PR #3613's own PostgreSQL suite when merged with main."""
        pd_src = (REPO / "packages/spine/page_delivery.py").read_text(encoding="utf-8")
        self.assertIn(
            "_operational_seat_eligible_sql", pd_src,
            "precondition: page_delivery enforces #3159 active non-shield operator eligibility",
        )
        fixture_src = (REPO / "packages/spine/tests/stopped_beat_alarm_fixture.py").read_text(encoding="utf-8")
        self.assertTrue("spine.oncall_roster" in fixture_src)
        self.assertTrue(
            "spine.operators" in fixture_src,
            "stopped_beat_alarm_fixture.py inserts ONCALL into spine.oncall_roster on "
            "newly created synthetic tenants without inserting an active row into "
            "spine.operators (fails #3159 operational-seat eligibility on live main)",
        )
        cc_src = (REPO / "packages/spine/tests/test_stopped_beat_alarm_change_control.py").read_text(encoding="utf-8")
        self.assertTrue("alarm-backup" in cc_src)
        self.assertTrue(
            "spine.operators" in cc_src or "operator(" in cc_src or "seed_operator" in cc_src,
            "test_stopped_beat_alarm_change_control.py inserts 'alarm-backup' into "
            "spine.oncall_roster without inserting an active row into spine.operators",
        )

    def test_B4_console_beat_alarm_rail_refreshes_on_dispatch_ack_and_rejects_malformed_200(self):
        """B4: (1) Acknowledging a stopped_beat page in <Dispatch /> on
        /console must refresh the adjacent Beat alarm rail so it no longer
        claims 'not yet acknowledged.'; (2) BeatAlarmRows must admit a
        malformed truthy 200 payload ([], {}, 'ok', 42) as 'could not read'
        rather than rendering silent calm."""
        web_dir = REPO / "web"
        vitest_bin = web_dir / "node_modules/vitest/vitest.mjs"
        node_bin = shutil.which("node")
        if vitest_bin.is_file() and node_bin:
            self._run_live_vitest_b4(web_dir, vitest_bin, node_bin)
            return

        shell_src = (REPO / "web/src/console/ConsoleShell.tsx").read_text(encoding="utf-8")
        start = shell_src.index("function BeatAlarmRows(")
        end = shell_src.index("function FreezeSwitch(", start)
        beat_rows_src = shell_src[start:end]
        self.assertIn(
            "useActed('dispatch')",
            beat_rows_src,
            "BeatAlarmRows never subscribes to useActed('dispatch'), leaving the "
            "rail stale on 'not yet acknowledged.' after Dispatch acknowledges the page",
        )
        self.assertNotIn(
            "if (a) {",
            beat_rows_src,
            "BeatAlarmRows accepts any truthy 200 JSON body via `if (a)` instead "
            "of validating a plain BeatAlarm object shape",
        )

    def _run_live_vitest_b4(
        self, web_dir: pathlib.Path, vitest_bin: pathlib.Path, node_bin: str
    ) -> None:
        nm_dir = web_dir / "node_modules"
        router_path = (web_dir / "src/router").resolve().as_posix()
        react_plugin = (nm_dir / "@vitejs/plugin-react/dist/index.js").resolve().as_posix()
        nm_posix = nm_dir.resolve().as_posix()

        test_tsx = f"""
import {{ cleanup, fireEvent, render, screen, waitFor }} from '@testing-library/react'
import {{ createMemoryHistory, RouterProvider }} from '@tanstack/react-router'
import {{ afterEach, describe, expect, it, vi }} from 'vitest'
import {{ router }} from {json.dumps(router_path)}

const PAGE_ID = 'cccccccc-0000-4000-8000-000000003613'
const RAISED_AT = new Date(Date.now() - 4 * 60000).toISOString()
const LOOKED_AT = new Date(Date.now() - 60000).toISOString()
const ACK_DEADLINE = new Date(Date.now() + 26 * 60000).toISOString()

function json(body: unknown, status = 200) {{
  return new Response(JSON.stringify(body), {{
    status,
    headers: {{ 'Content-Type': 'application/json' }},
  }})
}}

async function openConsole() {{
  const history = createMemoryHistory({{ initialEntries: ['/console'] }})
  router.update({{ history }})
  await router.load()
  return render(<RouterProvider router={{router}} />)
}}

afterEach(() => {{
  cleanup()
  vi.restoreAllMocks()
}})

describe('B4 BeatAlarmRows live UI witness', () => {{
  it('refreshes Beat alarm rail after acknowledging stopped_beat page in Dispatch', async () => {{
    let acked = false
    let alarmReads = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {{
      const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url
      const method = (init?.method || 'GET').toUpperCase()
      if (url.includes('/api/console/session/whoami')) {{
        return json({{ signed_in: true, operator_id: 'op-1', handle: 'r-okafor', display_name: 'R. Okafor', campus: 'Meridian Ridge' }})
      }}
      if (url.includes('/api/console/send-posture/serious-event')) {{
        return json({{ active: false, campus_wide_active: false, automation_suspended: false, episodes: [], this_seat: {{ posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] }} }})
      }}
      if (url.includes('/api/console/send-posture')) {{
        return json({{ sends_open: true, frozen_globally: false, frozen_for_campus: false, thrown_by: null, reason: null, at: null, last_beat_at: LOOKED_AT, campus_episode: null }})
      }}
      if (url.includes('/api/console/beat-alarm')) {{
        alarmReads += 1
        return json({{
          page_id: PAGE_ID, raised_at: RAISED_AT, delivery: 'handed_to_wire',
          seat_ref: 'r-okafor', hold_scope: null,
          acknowledged_by: acked ? 'r-okafor' : null,
          acknowledged_at: acked ? new Date().toISOString() : null,
          observer_looked_at: LOOKED_AT,
        }})
      }}
      if (url.includes(`/api/console/pages/${{PAGE_ID}}/acknowledge`) && method === 'POST') {{
        acked = true
        return json({{ page_id: PAGE_ID, acknowledged_by: 'r-okafor', acknowledged_at: new Date().toISOString() }})
      }}
      if (url.includes('/api/console/dispatch')) {{
        return json({{
          pages: acked ? [] : [{{
            page_id: PAGE_ID, subject_kind: 'stopped_beat',
            subject_id: 'eeeeeeee-0000-4000-8000-000000003613', card_id: null,
            contact_ref: 'r-okafor', channel: 'seam', sent_at: RAISED_AT,
            ack_deadline: ACK_DEADLINE, stale_sealed_at: null, phase: null,
            escalated_at: null, backup_deadline: null, manual_required_at: null,
            manual_recorded: false, addressed_to_me: true,
          }}],
          assignments: [], follow_ups: [],
        }})
      }}
      if (url.includes('/api/console/escalations')) return json({{ escalations: [] }})
      if (url.includes('/api/console/quarantine')) return json({{ quarantined: [] }})
      if (url.includes('/api/console/queue')) return json({{ rows: [], total: 0, assist_banner: null, backlog: {{ waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 }} }})
      if (url.includes('/api/console/record-requests')) return json({{ requests: [], floods: [], reference_is: 'ref' }})
      if (url.includes('/api/console/appeals')) return json({{ appeals: [] }})
      return json({{}})
    }})
    await openConsole()
    await waitFor(() => {{
      expect(screen.getByText('stopped_beat')).toBeTruthy()
      expect(screen.getByText('Beat alarm').closest('.kv')!.querySelector('.v')!.textContent)
        .toContain('not yet acknowledged.')
    }})
    fireEvent.pointerDown(screen.getByRole('button', {{ name: /acknowledge/i }}))
    await waitFor(() => {{
      expect(acked).toBe(true)
      expect(screen.queryByText('stopped_beat')).toBeNull()
    }}, {{ timeout: 5000 }})
    const railText = screen.getByText('Beat alarm').closest('.kv')!.querySelector('.v')!.textContent
    expect(alarmReads).toBeGreaterThanOrEqual(2)
    expect(railText).toContain('acknowledged by r-okafor.')
  }}, 15000)

  it('admits malformed truthy 200 JSON as could not read', async () => {{
    for (const badBody of [[], 'ok', 42, {{}}]) {{
      cleanup()
      vi.restoreAllMocks()
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {{
        const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url
        if (url.includes('/api/console/session/whoami')) {{
          return json({{ signed_in: true, operator_id: 'op-1', handle: 'r-okafor', display_name: 'R. Okafor', campus: 'Meridian Ridge' }})
        }}
        if (url.includes('/api/console/send-posture/serious-event')) {{
          return json({{ active: false, campus_wide_active: false, automation_suspended: false, episodes: [], this_seat: {{ posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] }} }})
        }}
        if (url.includes('/api/console/send-posture')) {{
          return json({{ sends_open: true, frozen_globally: false, frozen_for_campus: false, thrown_by: null, reason: null, at: null, last_beat_at: LOOKED_AT, campus_episode: null }})
        }}
        if (url.includes('/api/console/beat-alarm')) return json(badBody)
        if (url.includes('/api/console/dispatch')) return json({{ pages: [], assignments: [], follow_ups: [] }})
        if (url.includes('/api/console/escalations')) return json({{ escalations: [] }})
        if (url.includes('/api/console/quarantine')) return json({{ quarantined: [] }})
        if (url.includes('/api/console/queue')) return json({{ rows: [], total: 0, assist_banner: null, backlog: {{ waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 }} }})
        if (url.includes('/api/console/record-requests')) return json({{ requests: [], floods: [], reference_is: 'ref' }})
        if (url.includes('/api/console/appeals')) return json({{ appeals: [] }})
        return json({{}})
      }})
      await openConsole()
      await waitFor(() => expect(screen.getByText('Last beat')).toBeTruthy())
      const key = screen.queryByText('Beat alarm')
      expect(key, `malformed 200 body ${{JSON.stringify(badBody)}} silently rendered empty`).toBeTruthy()
      expect(key!.closest('.kv')!.querySelector('.v')!.textContent).toBe('could not read')
    }}
  }}, 15000)
}})
"""

        with tempfile.TemporaryDirectory(prefix="attack-3613-r2-web-") as td:
            td_path = pathlib.Path(td)
            (td_path / "b4.test.tsx").write_text(test_tsx, encoding="utf-8")
            cfg_mjs = f"""
import path from 'node:path'
import react from {json.dumps(react_plugin)}
const nm = {json.dumps(nm_posix)}
export default {{
  plugins: [react()],
  envDir: false,
  css: {{ postcss: {{ plugins: [] }} }},
  resolve: {{
    alias: [
      {{ find: '@testing-library/react', replacement: path.join(nm, '@testing-library/react') }},
      {{ find: '@tanstack/react-router', replacement: path.join(nm, '@tanstack/react-router') }},
      {{ find: /^react$/, replacement: path.join(nm, 'react') }},
      {{ find: /^react\\/jsx-runtime$/, replacement: path.join(nm, 'react/jsx-runtime.js') }},
      {{ find: /^react\\/jsx-dev-runtime$/, replacement: path.join(nm, 'react/jsx-dev-runtime.js') }},
      {{ find: /^react-dom$/, replacement: path.join(nm, 'react-dom') }},
      {{ find: /^react-dom\\/client$/, replacement: path.join(nm, 'react-dom/client.js') }},
      {{ find: /^vitest$/, replacement: path.join(nm, 'vitest') }},
    ],
  }},
  test: {{
    environment: 'jsdom',
    globals: true,
    root: {json.dumps(td_path.resolve().as_posix())},
    include: ['b4.test.tsx'],
  }},
}}
"""
            cfg_path = td_path / "vitest.config.mjs"
            cfg_path.write_text(cfg_mjs, encoding="utf-8")
            proc = subprocess.run(
                [node_bin, str(vitest_bin), "run", "--config", str(cfg_path)],
                cwd=str(web_dir),
                env={**os.environ, "NO_COLOR": "1"},
                capture_output=True,
                text=True,
                timeout=60,
            )
            if proc.returncode != 0:
                tail = (proc.stdout + "\n" + proc.stderr).strip().splitlines()[-30:]
                self.fail("live Vitest B4 witness failed:\n" + "\n".join(tail))


if __name__ == "__main__":
    unittest.main()
