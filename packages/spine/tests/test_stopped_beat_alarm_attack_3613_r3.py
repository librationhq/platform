"""Independent adversarial attack witnesses for PR #3613 Round 3 (7c526e6d).

Covers four reproducible blocking defects on unmodified head 7c526e6d:
  - B1: `web/src/console/ConsoleShell.tsx` (`ALARM_DELIVERY` / `alarmSentence`)
    lacks an own-property guard (`Object.hasOwn`) so a 200 `/api/console/beat-alarm`
    payload carrying prototype-chain keys (`valueOf`, `toString`, `hasOwnProperty`,
    `__proto__`, `constructor`) crashes and blanks `<ConsoleShell />` or renders
    `[object Object]` / raw `seat_ref`.
  - B2: `web/src/console/ConsoleShell.tsx` (`ThisSeat` / `BeatAlarmRows`) does
    not wire `useActed('send-posture')` into `BeatAlarmRows`, so when an in-flight
    `FreezeSwitch` thaw/freeze settles after unmount, remounted `ThisSeat` flips
    `Sends` to `open` while `Beat alarm` stays stale on `held by the send freeze`.
  - B3: `packages/spine/paging.py::page_stopped_beat` validates `episode_id`
    before checking connection status (`_read_snapshot`) and session tenancy
    (`assert_session_tenant`), violating `#3292`/`#3293`, and leaves `reason` and
    `opened_at` completely unvalidated before inserting into `spine.pages` and
    staging corrupt `page.sent` events.
  - B4: `packages/spine/console/posture.py::read_beat_alarm` validates `tenant_id`
    before checking `conn.closed` and `conn.info.transaction_status` (violating
    `#3441` across sibling posture readers), and ignores bound
    `spine.page_deliveries` rows (`phase = 'backup'`, `roster_revision`) on both
    IDLE and INTRANS paths, disagreeing with `page_delivery._deliver_due` in both
    directions (false `no_seat_set` and false `not_yet_delivered`/`held_by_send_freeze`).
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
import uuid

from psycopg.pq import TransactionStatus

from packages.spine import paging
from packages.spine.console import posture

REPO = Path(__file__).resolve().parents[3]

TENANT_1 = "00000000-0000-4000-8000-000000003613"
TENANT_2 = "00000000-0000-4000-8000-000000009999"
EPISODE_1 = "11111111-1111-4111-8111-111111113613"
PAGE_1 = "22222222-2222-4222-8222-222222223613"
NOW = datetime(2026, 12, 19, 5, 0, tzinfo=timezone.utc)
NOW_ISO = "2026-12-19T05:00:00+00:00"
ISO_TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}")


class _StrSubclass(str):
    pass


class _NoTouchBadConn:
    def __init__(self, *, closed: bool = False, tx_status: object = TransactionStatus.INERROR):
        self.closed = closed
        self.autocommit = False
        self.info = SimpleNamespace(transaction_status=tx_status)

    def cursor(self):
        raise AssertionError("cursor must not be touched on refused connection")

    def transaction(self):
        raise AssertionError("transaction must not be touched on refused connection")


class _PagingSpyConn:
    def __init__(self, session_tenant: str | None):
        self.closed = False
        self.autocommit = True
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
        self.session_tenant = session_tenant
        self.sqls: list[tuple[str, object]] = []

    def transaction(self):
        class _Tx:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        return _Tx()

    def cursor(self):
        conn = self

        class _Cur:
            def __init__(self):
                self._row = None

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def execute(self, sql, params=None):
                norm = " ".join(str(sql).split())
                conn.sqls.append((norm, params))
                if norm == "SELECT spine.current_tenant()":
                    self._row = (conn.session_tenant,)
                elif "SELECT synthetic FROM spine.tenants" in norm:
                    self._row = (True,)
                elif "FROM spine.send_policy" in norm:
                    self._row = ({"minutes": 15},)
                elif "FROM spine.oncall_contacts" in norm:
                    self._row = ("oncall-fictional", "seam")
                elif "INSERT INTO spine.pages" in norm:
                    self._row = (PAGE_1, NOW)
                else:
                    self._row = None

            def fetchone(self):
                return self._row

        return _Cur()


def _translate_pg_to_sqlite(sql: str, params):
    """Translate standard PostgreSQL syntax used by `posture.read_beat_alarm` to SQLite."""
    out = re.sub(
        r"\(([a-zA-Z_][a-zA-Z0-9_]*)\.value->>'([^']+)'\)::boolean",
        r"json_extract(\1.value, '$.\2')",
        sql,
    )
    out = re.sub(r"::(?:boolean|text|uuid|integer|int)\b", "", out)
    if isinstance(params, dict):
        out = re.sub(r"%\(([a-zA-Z0-9_]+)\)s", r":\1", out)
        bound = {
            k: (
                str(v)
                if isinstance(v, uuid.UUID)
                else v.isoformat()
                if isinstance(v, datetime)
                else v
            )
            for k, v in params.items()
        }
        return out, bound
    if isinstance(params, (tuple, list)):
        out = out.replace("%s", "?")
        bound = tuple(
            str(v)
            if isinstance(v, uuid.UUID)
            else v.isoformat()
            if isinstance(v, datetime)
            else v
            for v in params
        )
        return out, bound
    return out, params


class _SqliteSpineConn:
    """In-memory relational SQLite double hosting `spine.*` tables for `read_beat_alarm`."""

    def __init__(self, *, session_tenant: str, tx_status: TransactionStatus):
        self.closed = False
        self.autocommit = False
        self.info = SimpleNamespace(transaction_status=tx_status)
        self.session_tenant = session_tenant
        self._db = sqlite3.connect(":memory:")
        self._db.create_function(
            "btrim", 1, lambda s: s.strip(" ") if isinstance(s, str) else s
        )
        self._db.execute("ATTACH DATABASE ':memory:' AS spine")
        self._db.executescript(
            """
            CREATE TABLE spine.tenants (
                tenant_id TEXT PRIMARY KEY,
                observer_looked_at TEXT
            );
            CREATE TABLE spine.pages (
                tenant_id TEXT NOT NULL,
                page_id TEXT NOT NULL,
                subject_kind TEXT NOT NULL,
                sent_at TEXT NOT NULL,
                acked_by TEXT,
                acked_at TEXT
            );
            CREATE TABLE spine.page_deliveries (
                tenant_id TEXT NOT NULL,
                page_id TEXT NOT NULL,
                phase TEXT NOT NULL,
                roster_revision INTEGER NOT NULL
            );
            CREATE TABLE spine.page_delivery_attempts (
                tenant_id TEXT NOT NULL,
                attempt_id TEXT NOT NULL,
                page_id TEXT NOT NULL,
                roster_revision INTEGER NOT NULL,
                slot TEXT NOT NULL,
                try_no INTEGER NOT NULL,
                state TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE spine.oncall_roster (
                tenant_id TEXT NOT NULL,
                revision INTEGER NOT NULL,
                slot TEXT NOT NULL,
                seat_ref TEXT NOT NULL,
                endpoint TEXT NOT NULL
            );
            CREATE TABLE spine.operators (
                tenant_id TEXT NOT NULL,
                handle TEXT NOT NULL,
                active INTEGER NOT NULL
            );
            CREATE TABLE spine.operator_roles (
                tenant_id TEXT NOT NULL,
                handle TEXT NOT NULL,
                role TEXT NOT NULL,
                zone TEXT
            );
            CREATE TABLE spine.send_policy (
                policy_key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            CREATE TABLE spine.tenant_send_freeze (
                tenant_id TEXT PRIMARY KEY,
                frozen INTEGER NOT NULL
            );
            """
        )

    def close(self):
        self._db.close()

    def seed(self, sql: str, params=()):
        self._db.execute(sql, params)
        self._db.commit()

    def transaction(self):
        class _Tx:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        return _Tx()

    def cursor(self):
        conn = self

        class _Cur:
            def __init__(self):
                self._row = None

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def execute(self, sql, params=None):
                norm = " ".join(str(sql).split())
                if norm.startswith("SET TRANSACTION "):
                    self._row = None
                    return
                if norm == "SELECT spine.current_tenant()":
                    self._row = (conn.session_tenant,)
                    return
                q, bound = _translate_pg_to_sqlite(str(sql), params)
                cur = conn._db.execute(q, bound if bound is not None else ())
                raw = cur.fetchone()
                if raw is None:
                    self._row = None
                else:
                    self._row = tuple(
                        datetime.fromisoformat(v)
                        if isinstance(v, str) and ISO_TS_RE.match(v)
                        else v
                        for v in raw
                    )

            def fetchone(self):
                return self._row

        return _Cur()


def _run_vitest_probe(test_tsx_source: str) -> subprocess.CompletedProcess[str]:
    web_dir = REPO / "web"
    node_modules = Path(
        os.environ.get("LIBRATION_WEB_NODE_MODULES") or (web_dir / "node_modules")
    ).resolve()
    node_modules_web = node_modules.parent
    vitest_bin = node_modules / ".bin" / "vitest"
    if not vitest_bin.is_file():
        raise AssertionError(
            f"vitest binary not found at {vitest_bin}; install web/node_modules "
            "or set LIBRATION_WEB_NODE_MODULES"
        )
    with tempfile.TemporaryDirectory(prefix="attack-3613-r3-") as td:
        tmp = Path(td)
        test_file = tmp / "probe.test.tsx"
        test_file.write_text(test_tsx_source, encoding="utf-8")
        cfg_file = tmp / "vitest.config.mjs"
        aliases = {
            "@testing-library/react": str(node_modules / "@testing-library" / "react"),
            "vitest": str(node_modules / "vitest"),
            "react": str(node_modules / "react"),
            "react-dom": str(node_modules / "react-dom"),
        }
        cfg_src = (
            f"import base from {json.dumps(str(node_modules_web / 'vitest.config.ts'))}\n"
            "export default {\n"
            "  ...base,\n"
            f"  cacheDir: {json.dumps(str(tmp / '.cache'))},\n"
            f"  resolve: {{ alias: {json.dumps(aliases)} }},\n"
            "  test: {\n"
            "    ...base.test,\n"
            f"    dir: {json.dumps(str(tmp))},\n"
            "    include: ['probe.test.tsx'],\n"
            "  },\n"
            "}\n"
        )
        cfg_file.write_text(cfg_src, encoding="utf-8")
        return subprocess.run(
            [str(vitest_bin), "run", "--config", str(cfg_file)],
            cwd=str(node_modules_web),
            capture_output=True,
            text=True,
            timeout=90,
            check=False,
        )


def _web_probe_preamble() -> str:
    shell_path = json.dumps(str(REPO / "web" / "src" / "console" / "ConsoleShell"))
    session_path = json.dumps(str(REPO / "web" / "src" / "console" / "session"))
    return f"""
import {{ describe, it, expect, vi, afterEach }} from 'vitest'
import {{ act, cleanup, fireEvent, render, screen, waitFor }} from '@testing-library/react'
import {{ ConsoleShell, FREEZE_HOLD_MS }} from {shell_path}
import {{ SeatMemoryScope }} from {session_path}

function jsonResponse(body: unknown, status = 200) {{
  return new Response(JSON.stringify(body), {{
    status,
    headers: {{ 'Content-Type': 'application/json' }},
  }})
}}

const SEAT = {{
  operator_id: 'op-3613',
  handle: 'dean-rivera',
  display_name: 'Dean Rivera',
  tenant_id: '{TENANT_1}',
  seat: 'dean',
}}

function calmReads(overrides: Record<string, () => Promise<Response>> = {{}}) {{
  return vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {{
    const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url
    for (const [key, fn] of Object.entries(overrides)) {{
      if (url.includes(key)) return fn()
    }}
    if (url.includes('/session/whoami')) return Promise.resolve(jsonResponse(SEAT))
    if (url.includes('/send-posture/serious-event')) {{
      return Promise.resolve(jsonResponse({{
        active: false, campus_wide_active: false, automation_suspended: false, episodes: [],
        this_seat: {{ posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] }},
      }}))
    }}
    if (url.includes('/send-posture')) {{
      return Promise.resolve(jsonResponse({{
        sends_open: true, frozen_for_campus: false, thrown_by: null, reason: null, at: null,
        last_beat_at: '2026-12-19T00:00:00.000Z', campus_episode: null,
      }}))
    }}
    if (url.includes('/beat-alarm')) {{
      return Promise.resolve(jsonResponse({{
        page_id: null, raised_at: null, delivery: null, seat_ref: null, hold_scope: null,
        acknowledged_by: null, acknowledged_at: null, observer_looked_at: null,
      }}))
    }}
    if (url.includes('/queue')) {{
      return Promise.resolve(jsonResponse({{
        rows: [], total: 0, assist_banner: null,
        backlog: {{ waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 }},
      }}))
    }}
    if (url.includes('/escalations')) return Promise.resolve(jsonResponse({{ escalations: [] }}))
    if (url.includes('/quarantine')) return Promise.resolve(jsonResponse({{ quarantined: [] }}))
    if (url.includes('/dispatch')) return Promise.resolve(jsonResponse({{ pages: [], assignments: [], follow_ups: [] }}))
    if (url.includes('/record-requests')) {{
      return Promise.resolve(jsonResponse({{
        requests: [], floods: [], second_seat: true, reference_is: 'fictional',
      }}))
    }}
    if (url.includes('/appeals')) return Promise.resolve(jsonResponse({{ appeals: [] }}))
    return Promise.resolve(jsonResponse({{}}))
  }})
}}

afterEach(() => {{
  cleanup()
  vi.restoreAllMocks()
  vi.useRealTimers()
}})
"""


class StoppedBeatAlarmAttack3613R3Test(unittest.TestCase):
    def test_B1_beat_alarm_prototype_key_delivery_does_not_crash_console_shell(self):
        probe = _web_probe_preamble() + """
describe('B1: prototype-key delivery must not crash ConsoleShell', () => {
  for (const badDelivery of ['valueOf', 'toString', 'hasOwnProperty', '__proto__', 'constructor']) {
    it(`handles delivery=${badDelivery} without crashing or rendering prototype output`, async () => {
      const onError = vi.fn()
      const errSpy = vi.spyOn(console, 'error').mockImplementation(() => {})
      calmReads({
        '/beat-alarm': () => Promise.resolve(jsonResponse({
          page_id: 'cccccccc-0000-4000-8000-000000003613',
          raised_at: '2026-12-19T04:55:00.000Z',
          delivery: badDelivery,
          seat_ref: 'alarm-oncall',
          hold_scope: null,
          acknowledged_by: null,
          acknowledged_at: null,
          observer_looked_at: '2026-12-19T04:58:00.000Z',
        })),
      })
      const listener = (ev: ErrorEvent) => { onError(ev.error); ev.preventDefault() }
      window.addEventListener('error', listener)
      try {
        render(<SeatMemoryScope><ConsoleShell /></SeatMemoryScope>)
        await waitFor(() => {
          const kv = screen.getByText('Beat alarm').closest('.kv')
          expect(kv).toBeTruthy()
          const text = kv!.querySelector('.v')!.textContent || ''
          expect(text).not.toContain('[object Object]')
          expect(text).not.toContain('alarm-oncall')
          expect(text === 'could not read' || text.includes('delivery not read')).toBe(true)
        })
        expect(onError).not.toHaveBeenCalled()
      } finally {
        window.removeEventListener('error', listener)
        errSpy.mockRestore()
      }
    })
  }
})
"""
        proc = _run_vitest_probe(probe)
        self.assertEqual(
            proc.returncode,
            0,
            f"B1 failed (prototype-key delivery crashed or misrendered ConsoleShell):\n"
            f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
        )

    def test_B2_beat_alarm_rereads_when_unmounted_freeze_switch_settles(self):
        probe = _web_probe_preamble() + """
describe('B2: BeatAlarmRows re-reads after unmounted FreezeSwitch settles', () => {
  it('updates Beat alarm beside Sends when in-flight lift settles after remount', async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true })
    let frozen = true
    let resolveLift!: (r: Response) => void
    const liftPending = new Promise<Response>((res) => { resolveLift = res })
    const FROZEN_POSTURE = {
      sends_open: false, frozen_for_campus: true, thrown_by: 'dean-rivera',
      reason: 'fictional campus pause', at: '2026-12-19T04:50:00.000Z',
      last_beat_at: '2026-12-19T04:40:00.000Z', campus_episode: 'ep-freeze-1',
    }
    const OPEN_POSTURE = {
      sends_open: true, frozen_for_campus: false, thrown_by: null,
      reason: null, at: null, last_beat_at: '2026-12-19T04:40:00.000Z',
      campus_episode: 'ep-open-2',
    }
    calmReads({
      '/send-posture/freeze/lift': () => liftPending,
      '/send-posture': () => Promise.resolve(jsonResponse(frozen ? FROZEN_POSTURE : OPEN_POSTURE)),
      '/beat-alarm': () => Promise.resolve(jsonResponse({
        page_id: 'cccccccc-0000-4000-8000-000000003613',
        raised_at: '2026-12-19T04:55:00.000Z',
        delivery: frozen ? 'held_by_send_freeze' : 'not_yet_delivered',
        seat_ref: null,
        hold_scope: frozen ? 'campus' : null,
        acknowledged_by: null,
        acknowledged_at: null,
        observer_looked_at: '2026-12-19T04:58:00.000Z',
      })),
    })

    const { rerender } = render(
      <SeatMemoryScope>
        <ConsoleShell key="m1" />
      </SeatMemoryScope>,
    )
    await waitFor(() => {
      expect(screen.getByText('Beat alarm').closest('.kv')!.textContent).toContain('held by the send freeze')
    })

    fireEvent.click(screen.getByRole('button', { name: 'Lift the cover to thaw' }))
    fireEvent.change(screen.getByLabelText('Why it is safe to send again, in your words'), {
      target: { value: 'fictional repair complete' },
    })
    const holdBtn = screen.getByRole('button', { name: /Hold to let sends resume/i })
    fireEvent.pointerDown(holdBtn)
    await act(async () => { vi.advanceTimersByTime(FREEZE_HOLD_MS + 50) })

    rerender(<SeatMemoryScope><div /></SeatMemoryScope>)
    rerender(<SeatMemoryScope><ConsoleShell key="m2" /></SeatMemoryScope>)
    await waitFor(() => {
      expect(screen.getByText('Sends').closest('.kv')!.textContent).toContain('frozen')
      expect(screen.getByText('Beat alarm').closest('.kv')!.textContent).toContain('held by the send freeze')
    })

    frozen = false
    await act(async () => { resolveLift(jsonResponse(OPEN_POSTURE)) })

    await waitFor(() => {
      expect(screen.getByText('Sends').closest('.kv')!.textContent).toContain('open')
    })
    await waitFor(() => {
      expect(screen.getByText('Beat alarm').closest('.kv')!.textContent).not.toContain('held by the send freeze')
    }, { timeout: 1000 })
  })
})
"""
        proc = _run_vitest_probe(probe)
        self.assertEqual(
            proc.returncode,
            0,
            f"B2 failed (BeatAlarmRows remained stale on held_by_send_freeze beside Sends: open):\n"
            f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
        )

    def test_B3a_page_stopped_beat_checks_connection_and_tenancy_before_episode_id(self):
        bad_conns = (
            ("closed", _NoTouchBadConn(closed=True, tx_status=TransactionStatus.IDLE)),
            ("inerror", _NoTouchBadConn(closed=False, tx_status=TransactionStatus.INERROR)),
            ("active", _NoTouchBadConn(closed=False, tx_status=TransactionStatus.ACTIVE)),
            ("unknown", _NoTouchBadConn(closed=False, tx_status=TransactionStatus.UNKNOWN)),
        )
        for label, conn in bad_conns:
            with self.subTest(conn=label):
                with self.assertRaises(RuntimeError):
                    paging.page_stopped_beat(
                        conn,
                        tenant_id=TENANT_1,
                        episode_id="not-a-uuid",
                        reason="no_completed_beat_recorded",
                        opened_at=NOW_ISO,
                    )

        for sess in (None, TENANT_2):
            with self.subTest(session_tenant=sess):
                conn = _PagingSpyConn(sess)
                with self.assertRaisesRegex(ValueError, "app.tenant_id|session's tenant"):
                    paging.page_stopped_beat(
                        conn,
                        tenant_id=TENANT_1,
                        episode_id="not-a-uuid",
                        reason="no_completed_beat_recorded",
                        opened_at=NOW_ISO,
                    )
                self.assertTrue(
                    any(sql == "SELECT spine.current_tenant()" for sql, _ in conn.sqls),
                    "must verify spine.current_tenant() before validating secondary episode_id",
                )

    def test_B3b_page_stopped_beat_validates_reason_and_opened_at_before_writes(self):
        bad_cases = (
            ("none_reason", None, NOW_ISO),
            ("empty_reason", "", NOW_ISO),
            ("whitespace_reason", "   \t\n ", NOW_ISO),
            ("invisible_reason", "\u200b", NOW_ISO),
            ("nul_reason", "bad\x00nul", NOW_ISO),
            ("surrogate_reason", "bad\ud800sur", NOW_ISO),
            ("subclass_reason", _StrSubclass("no_completed_beat_recorded"), NOW_ISO),
            ("none_opened_at", "no_completed_beat_recorded", None),
            ("empty_opened_at", "no_completed_beat_recorded", ""),
            ("whitespace_opened_at", "no_completed_beat_recorded", "   "),
            ("nul_opened_at", "no_completed_beat_recorded", "2026-12-19T05:00:00\x00Z"),
            ("surrogate_opened_at", "no_completed_beat_recorded", "2026-12-19\ud800Z"),
            ("subclass_opened_at", "no_completed_beat_recorded", _StrSubclass(NOW_ISO)),
            ("unserializable_opened_at", "no_completed_beat_recorded", object()),
        )
        for label, bad_reason, bad_opened_at in bad_cases:
            with self.subTest(case=label):
                conn = _PagingSpyConn(TENANT_1)
                with self.assertRaises((ValueError, TypeError)):
                    paging.page_stopped_beat(
                        conn,
                        tenant_id=TENANT_1,
                        episode_id=EPISODE_1,
                        reason=bad_reason,
                        opened_at=bad_opened_at,
                    )
                writes = [
                    sql
                    for sql, _ in conn.sqls
                    if "INSERT INTO spine.pages" in sql
                    or "INSERT INTO spine.event_staging" in sql
                ]
                self.assertEqual(
                    writes,
                    [],
                    f"case={label} must fail before inserting into spine.pages or event_staging",
                )

    def test_B4a_read_beat_alarm_checks_connection_status_before_tenant_id(self):
        secret_probe = "secret-bad-tenant-3613"
        bad_conns = (
            ("closed", _NoTouchBadConn(closed=True, tx_status=TransactionStatus.IDLE)),
            ("inerror", _NoTouchBadConn(closed=False, tx_status=TransactionStatus.INERROR)),
            ("active", _NoTouchBadConn(closed=False, tx_status=TransactionStatus.ACTIVE)),
            ("unknown", _NoTouchBadConn(closed=False, tx_status=TransactionStatus.UNKNOWN)),
            ("spoof_false", _NoTouchBadConn(closed=False, tx_status=False)),
            ("spoof_none", _NoTouchBadConn(closed=False, tx_status=None)),
            ("spoof_obj", _NoTouchBadConn(closed=False, tx_status=object())),
        )
        for label, conn in bad_conns:
            with self.subTest(conn=label):
                with self.assertRaises(RuntimeError) as ctx:
                    posture.read_beat_alarm(conn, tenant_id=secret_probe)
                self.assertNotIn(secret_probe, str(ctx.exception))

    def test_B4b_read_beat_alarm_honors_bound_backup_delivery_phase_eligibility(self):
        def _build_db(
            *,
            tx_status: TransactionStatus,
            campus_frozen: bool,
            with_delivery_phase: tuple[str, int] | None,
            roster_rows: list[tuple[int, str, str, str]],
            operators: list[tuple[str, int]],
            roles_rows: list[tuple[str, str]],
        ) -> _SqliteSpineConn:
            conn = _SqliteSpineConn(session_tenant=TENANT_1, tx_status=tx_status)
            conn.seed(
                "INSERT INTO spine.tenants (tenant_id, observer_looked_at) VALUES (?, ?)",
                (TENANT_1, NOW_ISO),
            )
            conn.seed(
                "INSERT INTO spine.send_policy (policy_key, value) VALUES (?, ?)",
                ("global_send_freeze", json.dumps({"frozen": False})),
            )
            conn.seed(
                "INSERT INTO spine.tenant_send_freeze (tenant_id, frozen) VALUES (?, ?)",
                (TENANT_1, 1 if campus_frozen else 0),
            )
            conn.seed(
                "INSERT INTO spine.pages "
                "(tenant_id, page_id, subject_kind, sent_at, acked_by, acked_at) "
                "VALUES (?, ?, 'stopped_beat', ?, NULL, NULL)",
                (TENANT_1, PAGE_1, NOW_ISO),
            )
            if with_delivery_phase is not None:
                phase, bound_rev = with_delivery_phase
                conn.seed(
                    "INSERT INTO spine.page_deliveries "
                    "(tenant_id, page_id, phase, roster_revision) VALUES (?, ?, ?, ?)",
                    (TENANT_1, PAGE_1, phase, bound_rev),
                )
            for rev, slot, seat_ref, endpoint in roster_rows:
                conn.seed(
                    "INSERT INTO spine.oncall_roster "
                    "(tenant_id, revision, slot, seat_ref, endpoint) VALUES (?, ?, ?, ?, ?)",
                    (TENANT_1, rev, slot, seat_ref, endpoint),
                )
            for handle, active in operators:
                conn.seed(
                    "INSERT INTO spine.operators (tenant_id, handle, active) VALUES (?, ?, ?)",
                    (TENANT_1, handle, active),
                )
            for handle, role in roles_rows:
                conn.seed(
                    "INSERT INTO spine.operator_roles "
                    "(tenant_id, handle, role, zone) VALUES (?, ?, ?, NULL)",
                    (TENANT_1, handle, role),
                )
            return conn

        for tx_status in (TransactionStatus.IDLE, TransactionStatus.INTRANS):
            # Positive baseline control: no page_deliveries row, rev 1 eligible primary.
            for frozen, expected in ((False, "not_yet_delivered"), (True, "held_by_send_freeze")):
                conn = _build_db(
                    tx_status=tx_status,
                    campus_frozen=frozen,
                    with_delivery_phase=None,
                    roster_rows=[(1, "primary", "ops-primary-1", "seam-primary-1")],
                    operators=[("ops-primary-1", 1)],
                    roles_rows=[],
                )
                try:
                    alarm = posture.read_beat_alarm(conn, tenant_id=TENANT_1)
                    self.assertEqual(alarm.delivery, expected)
                finally:
                    conn.close()

            # Case 1: bound phase='backup' on rev 1 has an ELIGIBLE backup seat, while
            # rev 2 has NO eligible seat. `page_delivery._deliver_due` delivers to rev 1
            # backup, so `read_beat_alarm` must NOT falsely report `no_seat_set`.
            for frozen, expected in ((False, "not_yet_delivered"), (True, "held_by_send_freeze")):
                with self.subTest(case="bound_backup_eligible_rev2_ineligible", tx=tx_status.name, frozen=frozen):
                    conn = _build_db(
                        tx_status=tx_status,
                        campus_frozen=frozen,
                        with_delivery_phase=("backup", 1),
                        roster_rows=[
                            (1, "primary", "ops-primary-1", "seam-primary-1"),
                            (1, "backup", "ops-backup-1", "seam-backup-1"),
                            (2, "primary", "ops-primary-2", "seam-primary-2"),
                        ],
                        operators=[
                            ("ops-primary-1", 0),
                            ("ops-backup-1", 1),
                            ("ops-primary-2", 0),
                        ],
                        roles_rows=[],
                    )
                    try:
                        alarm = posture.read_beat_alarm(conn, tenant_id=TENANT_1)
                        self.assertEqual(
                            alarm.delivery,
                            expected,
                            "bound rev-1 eligible backup must not report no_seat_set",
                        )
                    finally:
                        conn.close()

            # Case 2: bound phase='backup' on rev 1 has an INELIGIBLE backup seat
            # (inactive or shield), while rev 2 has an eligible primary. Because
            # `page_delivery._deliver_due` skips rows already in `spine.page_deliveries`
            # for latest-revision delivery, no eligible seat can receive this page;
            # `read_beat_alarm` MUST report `no_seat_set`, not `not_yet_delivered`/`held_by_send_freeze`.
            for ineligible_kind, op_active, roles_rows in (
                ("inactive_backup", 0, []),
                ("shield_backup", 1, [("ops-backup-1", "shield_officer")]),
            ):
                for frozen in (False, True):
                    with self.subTest(
                        case=f"bound_backup_{ineligible_kind}_rev2_eligible",
                        tx=tx_status.name,
                        frozen=frozen,
                    ):
                        conn = _build_db(
                            tx_status=tx_status,
                            campus_frozen=frozen,
                            with_delivery_phase=("backup", 1),
                            roster_rows=[
                                (1, "primary", "ops-primary-1", "seam-primary-1"),
                                (1, "backup", "ops-backup-1", "seam-backup-1"),
                                (2, "primary", "ops-primary-2", "seam-primary-2"),
                            ],
                            operators=[
                                ("ops-primary-1", 1),
                                ("ops-backup-1", op_active),
                                ("ops-primary-2", 1),
                            ],
                            roles_rows=roles_rows,
                        )
                        try:
                            alarm = posture.read_beat_alarm(conn, tenant_id=TENANT_1)
                            self.assertEqual(
                                alarm.delivery,
                                "no_seat_set",
                                f"bound rev-1 {ineligible_kind} must report no_seat_set",
                            )
                        finally:
                            conn.close()


if __name__ == "__main__":
    unittest.main()
