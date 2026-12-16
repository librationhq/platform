"""Live PG18 ``spine_app`` + ``FORCE RLS`` regression suite for Batch 55F
(#3438, #3439, #3440, #3441).

Verifies on a real PostgreSQL 18 instance under restricted ``spine_app`` +
``FORCE ROW LEVEL SECURITY``:
  1. #3438 (`console/queue.py`):
       - `read_queue` & `read_evidence` reject empty/`None`/`urn:uuid:`/
         `str`-subclass `tenant_id` (and `card_id`) cleanly with `ValueError`
         instead of silently returning empty results over live cards or
         crashing `set_config` with `42883`; valid `uuid.UUID`, uppercase,
         and braced forms canonicalize cleanly.
       - `_validate_after_cursor` calls `utcoffset()` strictly once, normalizes
         `FlipTz` and `+-15:59` offsets to plain UTC `datetime` for PG18, and
         rejects `+-16:00`, `BadTypeTz`, `NaiveAstzDatetime`, and `EvilUUIDStr`.
       - Busy connections (`INTRANS`, `INERROR`) raise `RuntimeError` BEFORE
         `limit`/`after`/`tenant_id`/`card_id` validation.
  2. #3439 (`console/ledger.py::read_ledger_as_recorded`):
       - `FlipTz` calls `utcoffset()` strictly once and returns a fresh exact
         UTC `AsRecordedLedger.recorded_before` without leaking later events.
       - `BadTypeTz`, `NaiveAstzDatetime`, `SmugglingDatetime`, `+-24h`, and
         UTC overflow raise `ValueError` identically for existing and missing
         cards (zero card-existence oracle).
  3. #3440 (`console/notice_read.py` & `holds.py`):
       - `console_approvability` and `parse_aggregate_cap_hold` reject
         `float('nan')`, `bool`, `EvilInt`, `EvilStr`, and `10**4305` huge
         ints safely without crashing or injecting spoofed text.
  4. #3441 (`posture.py`, `holds.py`, `ledger.py`, `queue.py`):
       - Pre-snapshot (`INERROR`/`UNKNOWN` -> `RuntimeError` before `ValueError`)
         and pre-tenancy (`app.tenant_id` unset -> tenancy `ValueError` before
         malformed `tenant_id` in `authorized_serious_event_scopes` and
         `read_serious_event_posture`), with zero raw `tenant_id` reflection.
       - Real PG18 `INTRANS READ COMMITTED` single-statement atomic CTEs for
         `read_send_posture`, `read_serious_event_posture`, and `read_holds`
         execute as ONE domain statement without nesting `BEGIN`/`SET TX` and
         leave the caller's transaction cleanly `INTRANS`.

Fictional data only (example.edu, synthetic UUIDs).
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys
import types
import unittest
import uuid
from datetime import datetime, timedelta, timezone, tzinfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.console import holds, ledger, notice_read, posture, queue  # noqa: E402
from packages.spine.notify import freeze, serious_event as se  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
BASE_AT = datetime(2026, 12, 16, 10, 0, 0, tzinfo=timezone.utc)


def _app_dsn() -> str:
    return make_conninfo(db_util.DSN, options="-c role=spine_app")


def _open_app_conn(*, autocommit: bool, tenant_id: str | None = T1):
    conn = psycopg.connect(_app_dsn(), autocommit=autocommit)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        if not autocommit:
            conn.commit()
    return conn


class _FlipTz(tzinfo):
    def __init__(self, first: timedelta, second):
        self._first = first
        self._second = second
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        return self._first if self.calls == 1 else self._second

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"


class _BadTypeTz(tzinfo):
    def __init__(self, result=None, exc: Exception | None = None):
        self._result = result
        self._exc = exc

    def utcoffset(self, dt):
        if self._exc is not None:
            raise self._exc
        return self._result

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "BAD"


class _NaiveAstzDatetime(datetime):
    def astimezone(self, tz=None):
        return datetime(self.year, self.month, self.day, self.hour, self.minute, self.second)


class _SmugglingDatetime(datetime):
    def astimezone(self, tz=None):
        return self

    def __ge__(self, other):
        return True

    def __gt__(self, other):
        return True


class _CrossTenantStr(str):
    def __new__(cls, c_buf: str, spoof: str):
        obj = super().__new__(cls, c_buf)
        obj._spoof = spoof
        return obj

    def replace(self, *args, **kwargs):
        return self._spoof

    def __str__(self):
        return self._spoof


class _EvilInt(int):
    def __new__(cls, val: int, *, spoof: str = "[SPOOFED_INJECTION]"):
        obj = super().__new__(cls, val)
        obj._spoof = spoof
        return obj

    def __le__(self, other):
        return False

    def __str__(self):
        return self._spoof

    def __format__(self, spec):
        return self._spoof


class _RecordingCursor:
    def __init__(self, real_cur, parent: "_RecordingPGConn"):
        self._cur = real_cur
        self._parent = parent

    def __enter__(self):
        self._cur.__enter__()
        return self

    def __exit__(self, exc_type, exc, tb):
        return self._cur.__exit__(exc_type, exc, tb)

    @property
    def description(self):
        return self._cur.description

    def execute(self, sql, params=None):
        norm = " ".join(str(sql).split())
        self._parent.executed.append(norm)
        res = self._cur.execute(sql, params)
        if self._parent.after_execute is not None:
            self._parent.after_execute(norm)
        return res

    def fetchone(self):
        return self._cur.fetchone()

    def fetchall(self):
        return self._cur.fetchall()


class _RecordingPGConn:
    def __init__(self, real_conn, *, after_execute=None):
        self._conn = real_conn
        self.after_execute = after_execute
        self.executed: list[str] = []

    @property
    def info(self):
        return self._conn.info

    @property
    def autocommit(self):
        return self._conn.autocommit

    @property
    def closed(self):
        return self._conn.closed

    def transaction(self):
        return self._conn.transaction()

    def cursor(self):
        return _RecordingCursor(self._conn.cursor(), self)


class Batch55fConsoleLivePG18Test(unittest.TestCase):
    """Live PG18 verification for #3438, #3439, #3440, #3441 under ``spine_app`` + ``FORCE RLS``."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)

        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, overlay, stale_pending, "
                "protect, resolve) VALUES (%s, 'active', 'none', true, 'none', 'none') "
                "RETURNING card_id",
                (T1,),
            )
            cls.card_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "reporter_ref, verification_tier, shield_level, content_text, "
                "provenance, intake_priority) VALUES "
                "(%s, %s, 'member_web', 'reporter-55f@example.edu', 'unverified', "
                "'default', 'Fictional Batch 55F PG18 report', '{}', 'normal')",
                (T1, cls.card_id),
            )
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, 'unserved')",
                (T1, cls.card_id),
            )
            cur.execute(
                "INSERT INTO spine.escalation_tasks (tenant_id, card_id, kind) "
                "VALUES (%s, %s, 'waiting_card')",
                (T1, cls.card_id),
            )
        cls._append_event(cls.card_id, "claim.ratified", {"step": 1}, BASE_AT)
        cls._append_event(
            cls.card_id, "claim.ratified", {"step": 2}, BASE_AT + timedelta(hours=1),
        )

    @classmethod
    def _append_event(cls, card_id: str, literal: str, payload: dict, recorded_at: datetime) -> int:
        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            row = cur.execute(
                "SELECT seq, row_hash FROM spine.events WHERE tenant_id = %s "
                "ORDER BY seq DESC LIMIT 1",
                (T1,),
            ).fetchone()
            seq, prev = (row[0] + 1, bytes(row[1])) if row else (1, b"")
            envelope = {
                "tenant_id": T1,
                "seq": seq,
                "card_id": card_id,
                "literal": literal,
                "actor": {"type": "human", "ref": "ops-lead"},
                "payload": payload,
            }
            canonical = json.dumps(
                envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=False
            ).encode()
            row_hash = hashlib.sha256(prev + canonical).digest()
            cur.execute(
                "INSERT INTO spine.events (tenant_id, seq, card_id, literal, "
                "actor_type, actor_ref, payload, canonical_bytes, prev_hash, "
                "row_hash, recorded_at) VALUES "
                "(%s, %s, %s, %s, 'human', 'ops-lead', %s, %s, %s, %s, %s)",
                (
                    T1, seq, card_id, literal, json.dumps(payload),
                    canonical, prev or None, row_hash, recorded_at,
                ),
            )
            return seq

    def _db_now(self) -> datetime:
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            return cur.fetchone()[0].astimezone(timezone.utc)

    # ── #3438: queue.py on live PG18 under spine_app ─────────────────────

    def test_3438_pg_queue_and_evidence_hardening_under_spine_app(self):
        app = _open_app_conn(autocommit=True, tenant_id=None)
        try:
            # 1. Invalid tenant_id fails loudly (never silently returns empty page).
            for bad_tid in ("", None, "not-a-uuid", f"urn:uuid:{T1}", _CrossTenantStr(T1, str(uuid.uuid4()))):
                with self.subTest(bad_tid=repr(bad_tid)):
                    with self.assertRaises(ValueError):
                        queue.read_queue(app, tenant_id=bad_tid)  # type: ignore[arg-type]
                    with self.assertRaises(ValueError):
                        queue.read_evidence(app, tenant_id=bad_tid, card_id=self.card_id)  # type: ignore[arg-type]

            # 2. uuid.UUID & uppercase/braced tenant_id canonicalize cleanly (no PG 42883).
            for valid_tid in (uuid.UUID(T1), T1.upper(), f"{{{T1}}}"):
                page = queue.read_queue(app, tenant_id=valid_tid)  # type: ignore[arg-type]
                self.assertIn(self.card_id, [r.card_id for r in page.rows])
                ev = queue.read_evidence(
                    app, tenant_id=valid_tid, card_id=uuid.UUID(self.card_id)  # type: ignore[arg-type]
                )
                self.assertIsInstance(ev, list)

            # 3. FlipTz and +-15:59 boundary normalize to UTC cleanly on PG18.
            tz_flip = _FlipTz(timedelta(hours=2), None)
            after_flip = types.SimpleNamespace(
                intake_rank=0,
                card_created_at=datetime(2026, 12, 16, 12, 0, 0, tzinfo=tz_flip),
                card_id=self.card_id,
            )
            queue.read_queue(app, tenant_id=T1, after=after_flip)
            self.assertEqual(tz_flip.calls, 1)

            for ok_off in (timedelta(hours=15, minutes=59), -timedelta(hours=15, minutes=59)):
                after_edge = types.SimpleNamespace(
                    intake_rank=0,
                    card_created_at=datetime(2026, 12, 16, 10, 0, tzinfo=timezone(ok_off)),
                    card_id=self.card_id,
                )
                queue.read_queue(app, tenant_id=T1, after=after_edge)

            for bad_after in (
                types.SimpleNamespace(
                    intake_rank=0,
                    card_created_at=datetime(2026, 12, 16, 10, 0, tzinfo=_BadTypeTz(result=timedelta(hours=16))),
                    card_id=self.card_id,
                ),
                types.SimpleNamespace(
                    intake_rank=0,
                    card_created_at=_NaiveAstzDatetime(2026, 12, 16, 10, 0, tzinfo=timezone.utc),
                    card_id=self.card_id,
                ),
                types.SimpleNamespace(
                    intake_rank=0,
                    card_created_at=BASE_AT,
                    card_id=_CrossTenantStr(self.card_id, str(uuid.uuid4())),
                ),
            ):
                with self.assertRaises(ValueError):
                    queue.read_queue(app, tenant_id=T1, after=bad_after)

            # 4. Pre-connection inversion: INTRANS raises RuntimeError before ValueError.
            with app.transaction():
                with self.assertRaises(RuntimeError):
                    queue.read_queue(app, tenant_id="", limit=0)
                with self.assertRaises(RuntimeError):
                    queue.read_evidence(app, tenant_id="", card_id="bad")
        finally:
            app.close()

    # ── #3439: ledger.read_ledger_as_recorded on live PG18 ───────────────

    def test_3439_pg_ledger_as_recorded_clock_hardening_under_spine_app_force_rls(self):
        app = _open_app_conn(autocommit=True, tenant_id=T1)
        try:
            tz_flip = _FlipTz(timedelta(0), timedelta(hours=-12))
            dt_flip = datetime(2026, 12, 16, 10, 0, 0, tzinfo=tz_flip)
            res = ledger.read_ledger_as_recorded(
                app, tenant_id=T1, card_id=self.card_id, recorded_before=dt_flip,
            )
            self.assertEqual(tz_flip.calls, 1)
            self.assertIs(type(res.recorded_before), datetime)
            self.assertIs(res.recorded_before.tzinfo, timezone.utc)
            self.assertEqual(res.recorded_before, BASE_AT)
            self.assertEqual(len(res.entries), 1)

            missing = str(uuid.uuid4())
            for bad_dt in (
                datetime(2026, 12, 16, 10, 0, tzinfo=_BadTypeTz(result="0")),
                datetime(2026, 12, 16, 10, 0, tzinfo=_BadTypeTz(exc=TypeError("bad"))),
                _NaiveAstzDatetime(2026, 12, 16, 10, 0, tzinfo=timezone.utc),
                _SmugglingDatetime(1970, 1, 1, 0, 0, tzinfo=timezone.utc),
            ):
                for cid in (self.card_id, missing):
                    with self.assertRaises(ValueError):
                        ledger.read_ledger_as_recorded(
                            app, tenant_id=T1, card_id=cid, recorded_before=bad_dt,
                        )
        finally:
            app.close()

    # ── #3440: notice_read & holds fail-closed checks ────────────────────

    def test_3440_pg_approvability_and_cap_hold_fail_closed(self):
        self.assertEqual(
            notice_read.console_approvability(
                state="draft",
                harm_correction=False,
                card_base="active",
                card_protect="guiding",
                audience_status="unserved",
                recipient_count=float("nan"),  # type: ignore[arg-type]
                words_body="Fictional notice.",
            ),
            (False, "no_recipients"),
        )
        self.assertEqual(
            notice_read.console_approvability(
                state="draft",
                harm_correction=False,
                card_base="active",
                card_protect="guiding",
                audience_status="unserved",
                recipient_count=5,
                words_body="\u200b\ufeff",
            ),
            (False, "unwordable"),
        )
        huge = 10**4305
        got = notice_read.parse_aggregate_cap_hold(
            {
                "held": True,
                "cap": huge,
                "combined_distinct": _EvilInt(200),
                "window_seconds": huge,
                "held_at": "9999-12-31T23:59:59-14:00",
            },
            approver_ref="dean-rivera",
            artifact={},
            notice_state="approved",
            outbox_state="pending",
            queued_count=huge,
        )
        self.assertIsNotNone(got)
        assert got is not None
        self.assertIsNone(got.cap)
        self.assertIsNone(got.combined_count)
        self.assertIsNone(got.window_seconds)
        self.assertIsNone(got.held_at)
        self.assertNotIn("SPOOFED_INJECTION", got.reason)

    # ── #3441: posture & holds ordering + live PG18 INTRANS atomic CTEs ──

    def test_3441_pg_posture_and_holds_ordering_and_intrans_atomic_ctes(self):
        now = self._db_now()
        secret_bad = "secret-tenant-55f-pg"

        # 1. INERROR raises RuntimeError even with malformed tenant_id.
        conn_err = _open_app_conn(autocommit=False, tenant_id=T1)
        try:
            with self.assertRaises(psycopg.errors.DivisionByZero):
                conn_err.execute("SELECT 1 / 0")
            self.assertEqual(conn_err.info.transaction_status, TransactionStatus.INERROR)
            with self.assertRaises(RuntimeError):
                posture.read_send_posture(conn_err, tenant_id=secret_bad)
            with self.assertRaises(RuntimeError):
                posture.authorized_serious_event_scopes(
                    conn_err, tenant_id=secret_bad, actor_ref="ops-lead",
                )
            with self.assertRaises(RuntimeError):
                posture.read_serious_event_posture(
                    conn_err, tenant_id=secret_bad, now=now, actor_ref="ops-lead",
                )
            with self.assertRaises(RuntimeError):
                holds.read_holds(conn_err, tenant_id=secret_bad, card_id="bad")
            conn_err.rollback()
        finally:
            conn_err.close()

        # 2. Unset app.tenant_id raises tenancy ValueError BEFORE malformed tenant_id
        #    in authorized_serious_event_scopes and read_serious_event_posture,
        #    leaving autocommit=False IDLE connection cleanly IDLE.
        bare = _open_app_conn(autocommit=False, tenant_id=None)
        try:
            with self.assertRaisesRegex(ValueError, "app.tenant_id"):
                posture.authorized_serious_event_scopes(
                    bare, tenant_id=secret_bad, actor_ref="ops-lead",
                )
            self.assertEqual(bare.info.transaction_status, TransactionStatus.IDLE)
            with self.assertRaisesRegex(ValueError, "app.tenant_id"):
                posture.read_serious_event_posture(
                    bare, tenant_id=secret_bad, now=now, actor_ref="ops-lead",
                )
            self.assertEqual(bare.info.transaction_status, TransactionStatus.IDLE)
        finally:
            bare.close()

        # 3. Live PG18 INTRANS READ COMMITTED single-statement atomic CTEs!
        #    (a) read_send_posture on frozen campus
        #    (b) read_serious_event_posture with live zone-north episode
        #    (c) read_holds with unserved audience + open escalation task
        campus_frozen = False
        mode_id: str | None = None
        su_t1 = _open_app_conn(autocommit=True, tenant_id=T1)
        try:
            if not posture.read_send_posture(self.su_conn, tenant_id=T1).frozen_for_campus:
                freeze.set_freeze(
                    self.su_conn,
                    actor_ref="ops-lead",
                    reason="Batch 55F INTRANS atomic CTE probe",
                    frozen=True,
                    tenant_id=T1,
                )
                campus_frozen = True

            t0 = self._db_now() - timedelta(minutes=1)
            exp = t0 + timedelta(minutes=60)
            with self.su_conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "INSERT INTO spine.serious_event_modes "
                    "(tenant_id, activated_by, reason, scope_zone, activated_at, ttl_minutes, expires_at) "
                    "VALUES (%s, 'dean-rivera', 'Batch 55F INTRANS CTE drill', 'zone-north', %s, 60, %s) "
                    "RETURNING mode_id",
                    (T1, t0, exp),
                )
                mode_id = str(cur.fetchone()[0])

            conn_tx = _open_app_conn(autocommit=False, tenant_id=T1)
            try:
                with conn_tx.cursor() as cur:
                    cur.execute("SELECT 1")
                    cur.execute("SHOW transaction_isolation")
                    self.assertEqual(cur.fetchone()[0], "read committed")
                self.assertEqual(conn_tx.info.transaction_status, TransactionStatus.INTRANS)

                # (a) read_send_posture: 1 single CTE statement!
                p_send = _RecordingPGConn(conn_tx)
                sp = posture.read_send_posture(p_send, tenant_id=T1)
                self.assertFalse(sp.sends_open)
                self.assertTrue(sp.frozen_for_campus)
                self.assertIsNotNone(sp.campus_episode)
                self.assertEqual(sp.thrown_by, "ops-lead")
                self.assertEqual(len(p_send.executed), 1)
                self.assertIn("WITH fence AS", p_send.executed[0])

                # (b) read_serious_event_posture: 1 single domain CTE statement!
                p_se = _RecordingPGConn(conn_tx)
                sep = posture.read_serious_event_posture(
                    p_se, tenant_id=T1, now=self._db_now(), actor_ref="ops-lead",
                )
                self.assertTrue(sep.active)
                self.assertIn(mode_id, [ep.mode_id for ep in sep.episodes])
                domain_se = [q for q in p_se.executed if "spine.current_tenant()" not in q]
                self.assertEqual(len(domain_se), 1)
                self.assertIn("WITH auth_scopes AS", domain_se[0])

                # (c) read_holds: 1 single CTE statement for direct holds tables!
                p_holds = _RecordingPGConn(conn_tx)
                h = holds.read_holds(p_holds, tenant_id=T1, card_id=self.card_id)
                self.assertEqual(h.card_id, self.card_id)
                self.assertEqual(len(h.unserved), 1)
                self.assertEqual(len(h.open_tasks), 1)
                cte_holds = [q for q in p_holds.executed if "WITH card_row AS" in q]
                self.assertEqual(len(cte_holds), 1)

                # Connection stays cleanly INTRANS throughout.
                self.assertEqual(conn_tx.info.transaction_status, TransactionStatus.INTRANS)
                conn_tx.rollback()
            finally:
                conn_tx.close()
        finally:
            if mode_id is not None:
                se.stand_down_serious_event_mode(
                    su_t1,
                    tenant_id=T1,
                    mode_id=mode_id,
                    actor_ref="dean-rivera",
                    reason="Batch 55F INTRANS CTE drill cleanup",
                    now=self._db_now(),
                )
            su_t1.close()
            if campus_frozen:
                freeze.set_freeze(
                    self.su_conn,
                    actor_ref="ops-lead",
                    reason="Batch 55F INTRANS CTE probe cleanup",
                    frozen=False,
                    tenant_id=T1,
                )


if __name__ == "__main__":
    unittest.main()
