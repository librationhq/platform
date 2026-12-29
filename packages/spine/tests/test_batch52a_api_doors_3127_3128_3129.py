"""Red-first regression witnesses for Batch 52A (#3127, #3128, #3129).

Zero-DB tests driving the real FastAPI/ASGI public entry points
(`packages.spine.api.app.app`) and internal transaction helpers with fictional
data only (`example.edu`, `+12015550140`).

Covered issues:
  * #3128 (`packages/spine/api/app.py`): `_seal_deflection` and `_record_fetch`
    must not rely on frozen pre-lock `now()` / omitted `created_at` default
    under row-lock contention. Both staging inserts in `_seal_deflection` and
    the staging insert in `_record_fetch` must stamp `created_at` with
    post-lock `clock_timestamp()`, and `_record_fetch` must acquire the row
    lock BEFORE evaluating Q-28 prefetch suppression and `first_fetched_at`
    against post-lock `clock_timestamp()`.
  * #3129 (`packages/spine/api/ask_door.py`): `_file` and `_report` must never
    hold a DB connection open while running `tripwire_hit()`, must bound
    oversized NFKD scanning so 255 KiB of U+FDFA cannot stall the worker thread
    (while preserving §5.8 deflection guidance on normal and over-limit
    emergency submissions), and `_keepable` on `POST /ask` HTTP 422 must cap
    HTML-entity reflection so 260 KiB of `"` cannot amplify 6x into 1.56 MiB
    (while preserving normal over-limit edits up to 20,001 ASCII chars).
  * #3127 (`packages/spine/api/webhook_auth.py`): `verify_sms_webhook` must
    validate `SPINE_SMS_WEBHOOK_URL` config syntax (preserving fail-closed HTTP
    503) without touching `request.url`, and only read `request.url` inside the
    `X-Twilio-Signature` branch while catching `UnicodeDecodeError` -> HTTP 403
    so non-UTF-8 ASGI `query_string` bytes never crash with HTTP 500.
"""
from __future__ import annotations

import asyncio
import contextlib
import hashlib
import hmac
import html
import json
import os
import pathlib
import re
import sys
import time
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi.testclient import TestClient  # noqa: E402

from packages.spine import record_requests  # noqa: E402
from packages.spine.api import app as api  # noqa: E402
from packages.spine.api import ask_door, receipt_door  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402

TENANT_ID = "00000000-0000-4000-8000-0000000052a1"
FICTIONAL_PHONE = "+12015550140"
SMS_SECRET = "fictional-sms-webhook-secret-batch52a"
DANGER = "Why was I not told about the gas leak in Hall C last week?"

_WEBHOOK_ENV_KEYS = (
    "SPINE_WEBHOOK_REQUIRE_SIGNATURE",
    "SPINE_SMS_WEBHOOK_SECRET",
    "SPINE_SMS_WEBHOOK_URL",
    "SPINE_EMAIL_WEBHOOK_SECRET",
)


def _hmac_sha256_header(secret: str, raw_body: bytes) -> str:
    digest = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


@contextlib.contextmanager
def _clean_env(**overrides: str):
    keys = (*_WEBHOOK_ENV_KEYS, "SPINE_TENANT_ID", "SPINE_RECEIPT_KEY")
    saved = {k: os.environ.get(k) for k in keys}
    try:
        for k in keys:
            os.environ.pop(k, None)
        os.environ["SPINE_TENANT_ID"] = TENANT_ID
        os.environ["SPINE_RECEIPT_KEY"] = "fictional-receipt-key-batch52a"
        for k, v in overrides.items():
            os.environ[k] = v
        yield
    finally:
        for k, prev in saved.items():
            if prev is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = prev


async def _raw_asgi_post(
    path: str,
    *,
    query_string: bytes,
    body: bytes,
    headers: list[tuple[bytes, bytes]] | None = None,
) -> tuple[int, dict[str, str], bytes]:
    """Send a raw ASGI HTTP POST so non-UTF-8 `query_string` bytes reach the
    app unmodified (HTTP clients like httpx percent-encode URLs)."""
    wire_headers = [
        (b"host", b"testserver"),
        (b"content-type", b"application/json"),
        (b"content-length", str(len(body)).encode("ascii")),
    ]
    if headers:
        wire_headers.extend(headers)

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "POST",
        "scheme": "http",
        "path": path,
        "raw_path": path.encode("ascii"),
        "query_string": query_string,
        "root_path": "",
        "headers": wire_headers,
        "client": ("127.0.0.1", 55000),
        "server": ("testserver", 80),
    }

    body_sent = False

    async def receive():
        nonlocal body_sent
        if not body_sent:
            body_sent = True
            return {"type": "http.request", "body": body, "more_body": False}
        return {"type": "http.disconnect"}

    status_code = 0
    resp_headers: dict[str, str] = {}
    chunks: list[bytes] = []

    async def send(message):
        nonlocal status_code
        if message["type"] == "http.response.start":
            status_code = message["status"]
            resp_headers.update(
                {
                    k.decode("latin-1").lower(): v.decode("latin-1")
                    for k, v in message.get("headers", [])
                }
            )
        elif message["type"] == "http.response.body":
            chunks.append(message.get("body", b""))

    await api.app(scope, receive, send)
    return status_code, resp_headers, b"".join(chunks)


# ── #3128: in-memory PostgreSQL transaction & lock-contention model ──────────


class _ContendedPgCursor:
    def __init__(self, conn: "_ContendedPgConn") -> None:
        self._conn = conn
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self) -> "_ContendedPgCursor":
        return self

    def __exit__(self, *_exc) -> bool:
        return False

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)

    def _stage_timestamp(self, sql: str) -> datetime:
        """Model PostgreSQL `INSERT INTO spine.event_staging`:
        - explicit `created_at` with `clock_timestamp()` stamps live `wall_clock`
        - omitted `created_at` (DEFAULT `now()`) or explicit `now()` stamps
          frozen transaction start `tx_now` (`t0`).
        """
        lower = sql.lower()
        assert "insert into spine.event_staging" in lower
        # Extract column list before VALUES.
        cols_match = re.search(
            r"insert\s+into\s+spine\.event_staging\s*\(([^)]+)\)\s*values\s*\((.+)\)",
            lower,
        )
        assert cols_match is not None, f"unrecognized staging INSERT: {sql}"
        cols = [c.strip() for c in cols_match.group(1).split(",")]
        vals = cols_match.group(2)
        if "created_at" in cols and "clock_timestamp()" in vals:
            self._conn.wall_clock += timedelta(microseconds=100)
            return self._conn.wall_clock
        return self._conn.tx_now

    def execute(self, query, params=None) -> None:
        sql = " ".join(str(query).split())
        lower = sql.lower()
        self._conn.executed.append((sql, params))
        self._rows = []
        self.rowcount = 0

        if lower.startswith("select set_config('app.tenant_id'"):
            self._rows = [(TENANT_ID,)]
            self.rowcount = 1
            return

        if lower == "select spine.current_tenant()":
            self._rows = [(TENANT_ID,)]
            self.rowcount = 1
            return

        if lower == "select clock_timestamp()":
            self._conn.wall_clock += timedelta(microseconds=100)
            self._rows = [(self._conn.wall_clock,)]
            self.rowcount = 1
            return

        # ── _seal_deflection queries ────────────────────────────────────────
        if "from spine.reports r" in lower and "for update of c" in lower:
            # Simulate blocking on row lock while a concurrent tx stages an
            # event at t1 > t0 and releases the lock at t2 > t1.
            self._conn.acquire_row_lock()
            self._rows = [(self._conn.card_id, self._conn.overlay, api.MEMBER_WEB_CHANNEL)]
            self.rowcount = 1
            return

        if "select count(*) from spine.event_staging" in lower:
            cnt = sum(
                1
                for row in self._conn.staged
                if row["literal"] == "redirect.deflection_sealed"
            )
            self._rows = [(cnt,)]
            self.rowcount = 1
            return

        if "update spine.cards set overlay = 'contact_attempted'" in lower:
            if self._conn.overlay == "engaged":
                self._conn.overlay = "contact_attempted"
                self.rowcount = 1
            else:
                self.rowcount = 0
            return

        # ── _record_fetch queries ───────────────────────────────────────────
        if "from spine.delivery_projections d" in lower and "for update" in lower:
            self._conn.acquire_row_lock()
            self._rows = [(1,)]
            self.rowcount = 1
            return

        if "update spine.delivery_projections d set" in lower:
            # PostgreSQL evaluates WHERE and SET targetlist BEFORE heap_update
            # blocks on a FOR UPDATE-only lock holder unless the row was
            # locked first in this transaction!
            has_now = "now()" in lower
            has_clock_ts = "clock_timestamp()" in lower
            if has_now:
                eval_ts = self._conn.tx_now
            elif self._conn.row_locked:
                if has_clock_ts:
                    self._conn.wall_clock += timedelta(microseconds=100)
                    eval_ts = self._conn.wall_clock
                else:
                    # Explicit post-lock timestamp bound as parameter
                    ts_params = [p for p in (params or ()) if isinstance(p, datetime)]
                    eval_ts = ts_params[0] if ts_params else self._conn.wall_clock
            else:
                # Without a prior FOR UPDATE, PostgreSQL evaluates WHERE + SET
                # targetlist at pre-lock time (t0) before waiting on a
                # FOR UPDATE locker.
                eval_ts = self._conn.tx_now

            suppression = timedelta(seconds=self._conn.suppression_seconds)
            accepted_at = self._conn.accepted_at
            eligible = accepted_at is None or accepted_at <= (eval_ts - suppression)
            if not eligible:
                self._rows = []
                self.rowcount = 0
                return

            if not self._conn.row_locked:
                self._conn.acquire_row_lock()

            if self._conn.first_fetched_at is None:
                self._conn.first_fetched_at = eval_ts
            self._conn.fetch_count += 1
            self._rows = [(self._conn.fetch_count, self._conn.first_fetched_at)]
            self.rowcount = 1
            return

        # ── event_staging INSERT ────────────────────────────────────────────
        if "insert into spine.event_staging" in lower:
            created_at = self._stage_timestamp(sql)
            lit_match = re.search(r"'([a-z0-9_.]+)'", sql)
            assert lit_match is not None, f"missing literal in {sql}"
            literal = lit_match.group(1)
            payload = json.loads(params[2]) if params and len(params) >= 3 else {}
            self._conn.staging_seq += 1
            self._conn.staged.append(
                {
                    "staging_seq": self._conn.staging_seq,
                    "literal": literal,
                    "payload": payload,
                    "created_at": created_at,
                }
            )
            self.rowcount = 1
            return

        raise AssertionError(f"Unexpected SQL in contended PG model: {sql}")


class _ContendedPgConn:
    """Models a PostgreSQL connection with frozen `now()` (`tx_now`) vs live
    `clock_timestamp()` (`wall_clock`) across a simulated row-lock wait."""

    def __init__(
        self,
        *,
        t0: datetime,
        concurrent_event_at: datetime | None = None,
        lock_acquired_at: datetime,
        card_id: str | None = None,
        overlay: str = "engaged",
        accepted_at: datetime | None = None,
        suppression_seconds: int = 10,
        first_fetched_at: datetime | None = None,
        fetch_count: int = 0,
    ) -> None:
        self.t0 = t0
        self.tx_now = t0
        self.wall_clock = t0
        self.concurrent_event_at = concurrent_event_at
        self.lock_acquired_at = lock_acquired_at
        self.card_id = card_id or str(uuid.uuid4())
        self.overlay = overlay
        self.accepted_at = accepted_at
        self.suppression_seconds = suppression_seconds
        self.first_fetched_at = first_fetched_at
        self.fetch_count = fetch_count
        self.row_locked = False
        self.staging_seq = 0
        self.staged: list[dict] = []
        self.executed: list[tuple[str, object]] = []

    def acquire_row_lock(self) -> None:
        if self.row_locked:
            return
        if self.concurrent_event_at is not None:
            self.staging_seq += 1
            self.staged.append(
                {
                    "staging_seq": self.staging_seq,
                    "literal": "report.triaged",
                    "payload": {"_actor": {"type": "system_job", "ref": "concurrent_tx"}},
                    "created_at": self.concurrent_event_at,
                }
            )
        if self.wall_clock < self.lock_acquired_at:
            self.wall_clock = self.lock_acquired_at
        self.row_locked = True

    def __enter__(self) -> "_ContendedPgConn":
        return self

    def __exit__(self, *_exc) -> bool:
        return False

    def cursor(self) -> _ContendedPgCursor:
        return _ContendedPgCursor(self)

    @contextlib.contextmanager
    def transaction(self):
        self.tx_now = self.wall_clock
        yield


class ClockTimestampPostLock3128Tests(unittest.TestCase):
    """[P1] #3128: `_seal_deflection` and `_record_fetch` must use post-lock
    `clock_timestamp()`, never frozen pre-lock `now()` or omitted `created_at`."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(api.app, raise_server_exceptions=False)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.close()

    def test_seal_deflection_stages_both_events_with_post_lock_clock_timestamp(self):
        t0 = datetime(2026, 12, 15, 12, 0, 0, tzinfo=timezone.utc)
        t1 = t0 + timedelta(seconds=4)
        t2 = t0 + timedelta(seconds=7)
        report_id = uuid.uuid4()
        card_id = str(uuid.uuid4())

        conn = _ContendedPgConn(
            t0=t0,
            concurrent_event_at=t1,
            lock_acquired_at=t2,
            card_id=card_id,
            overlay="engaged",
        )

        @contextlib.contextmanager
        def _fake_conn():
            yield conn

        with _clean_env():
            render_tok = receipt_door.token(
                TENANT_ID, str(report_id), domain=api._RENDER_DOMAIN
            )
            with mock.patch.object(api, "_conn", _fake_conn):
                resp = self.client.post(
                    f"/api/reports/{report_id}/deflection-rendered",
                    json={"render_token": render_tok},
                )

        self.assertEqual(resp.status_code, 200, resp.text)
        self.assertEqual(resp.json(), {"sealed": True, "already_sealed": False})

        by_literal = {row["literal"]: row for row in conn.staged}
        self.assertIn("redirect.deflection_sealed", by_literal)
        self.assertIn("redirect.contact_attempted", by_literal)
        self.assertGreater(
            by_literal["redirect.deflection_sealed"]["created_at"],
            t1,
            "redirect.deflection_sealed was back-dated to pre-lock now() <= t1",
        )
        self.assertGreater(
            by_literal["redirect.contact_attempted"]["created_at"],
            t1,
            "redirect.contact_attempted was back-dated to pre-lock now() <= t1",
        )
        # Fold order (`ORDER BY created_at, staging_seq`) must keep concurrent
        # t1 event BEFORE both post-lock redirect events.
        fold_order = [
            row["literal"]
            for row in sorted(conn.staged, key=lambda r: (r["created_at"], r["staging_seq"]))
        ]
        self.assertEqual(
            fold_order,
            [
                "report.triaged",
                "redirect.deflection_sealed",
                "redirect.contact_attempted",
            ],
        )

    def test_record_fetch_uses_post_lock_clock_timestamp_under_lock_contention(self):
        t0 = datetime(2026, 12, 15, 12, 0, 0, tzinfo=timezone.utc)
        # Accepted 5s before t0 with a 10s Q-28 suppression window: at t0 the
        # fetch is still inside the window (5s < 10s), but after waiting on a
        # row lock until t2 = t0 + 8s (13s >= 10s), it is genuinely post-window!
        accepted_at = t0 - timedelta(seconds=5)
        t1 = t0 + timedelta(seconds=4)
        t2 = t0 + timedelta(seconds=8)
        delivery_id = uuid.uuid4()
        card_id = uuid.uuid4()

        conn = _ContendedPgConn(
            t0=t0,
            concurrent_event_at=t1,
            lock_acquired_at=t2,
            card_id=str(card_id),
            accepted_at=accepted_at,
            suppression_seconds=10,
        )

        counted = api._record_fetch(conn, TENANT_ID, delivery_id, card_id)
        self.assertTrue(
            counted,
            "genuine post-window fetch was falsely suppressed using frozen pre-lock now()",
        )
        self.assertEqual(conn.fetch_count, 1)
        self.assertIsNotNone(conn.first_fetched_at)
        self.assertGreaterEqual(
            conn.first_fetched_at,
            t2,
            "first_fetched_at was stamped with pre-lock timestamp instead of post-lock clock_timestamp()",
        )
        self.assertGreaterEqual(
            conn.first_fetched_at - accepted_at,
            timedelta(seconds=10),
        )

        # No SQL statement inside _record_fetch may depend on frozen `now()`.
        for sql, _params in conn.executed:
            self.assertNotIn("now()", sql.lower(), f"frozen now() remains in _record_fetch SQL: {sql}")

        page_fetched = [r for r in conn.staged if r["literal"] == "delivery.page_fetched"]
        self.assertEqual(len(page_fetched), 1)
        self.assertGreater(
            page_fetched[0]["created_at"],
            t1,
            "delivery.page_fetched was back-dated before concurrent t1 event",
        )
        self.assertEqual(
            page_fetched[0]["payload"]["first_fetched_at"],
            conn.first_fetched_at.isoformat(),
        )

        fold_order = [
            row["literal"]
            for row in sorted(conn.staged, key=lambda r: (r["created_at"], r["staging_seq"]))
        ]
        self.assertEqual(fold_order, ["report.triaged", "delivery.page_fetched"])

    def test_record_fetch_preserves_suppression_null_anchor_and_second_fetch(self):
        t0 = datetime(2026, 12, 15, 12, 0, 0, tzinfo=timezone.utc)
        delivery_id = uuid.uuid4()
        card_id = uuid.uuid4()

        # 1. Still inside Q-28 suppression window even post-lock -> False, no staging.
        suppressed_conn = _ContendedPgConn(
            t0=t0,
            lock_acquired_at=t0 + timedelta(seconds=2),
            accepted_at=t0 - timedelta(seconds=1),
            suppression_seconds=10,
        )
        self.assertFalse(api._record_fetch(suppressed_conn, TENANT_ID, delivery_id, card_id))
        self.assertEqual(suppressed_conn.fetch_count, 0)
        self.assertEqual(suppressed_conn.staged, [])

        # 2. NULL accepted_at (pre-0089 row) -> counted, staged once.
        null_anchor_conn = _ContendedPgConn(
            t0=t0,
            lock_acquired_at=t0 + timedelta(seconds=1),
            accepted_at=None,
            suppression_seconds=10,
        )
        self.assertTrue(api._record_fetch(null_anchor_conn, TENANT_ID, delivery_id, card_id))
        self.assertEqual(null_anchor_conn.fetch_count, 1)
        first_at = null_anchor_conn.first_fetched_at
        self.assertIsNotNone(first_at)
        self.assertEqual(len(null_anchor_conn.staged), 1)

        # 3. Second fetch preserves first_fetched_at and does not re-stage.
        null_anchor_conn.row_locked = False
        null_anchor_conn.lock_acquired_at = t0 + timedelta(seconds=5)
        self.assertTrue(api._record_fetch(null_anchor_conn, TENANT_ID, delivery_id, card_id))
        self.assertEqual(null_anchor_conn.fetch_count, 2)
        self.assertEqual(null_anchor_conn.first_fetched_at, first_at)
        self.assertEqual(len(null_anchor_conn.staged), 1)


# ── #3129: ask_door tripwire DB hold, NFKD bound, and 422 amplification cap ──


class AskDoorResourceBound3129Tests(unittest.TestCase):
    """[P1] #3129: `/ask` and `/ask/report` must never hold DB connections open
    during `tripwire_hit()`, must bound oversized NFKD scans, and must cap
    `POST /ask` 422 HTML reflection amplification."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(api.app, raise_server_exceptions=False)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.close()

    def setUp(self) -> None:
        self.assertTrue(tripwire_hit(DANGER), "fixture: DANGER must trip wire")

    def _run_monitored_post(self, path: str, raw_body: bytes):
        """Send a raw form-encoded POST while recording whether `ask_door._conn`
        was held open during `tripwire_hit` and what input length was scanned."""
        conn_active = [0]
        seen_during_tripwire: list[tuple[int, int]] = []

        @contextlib.contextmanager
        def _tracked_conn(_tenant_id: str):
            conn_active[0] += 1
            try:
                yield mock.MagicMock(name="fictional_conn")
            finally:
                conn_active[0] -= 1

        real_tripwire = ask_door.tripwire_hit

        def _tracked_tripwire(text: str) -> bool:
            seen_during_tripwire.append((conn_active[0], len(text)))
            return real_tripwire(text)

        with (
            _clean_env(),
            mock.patch.object(ask_door, "_conn", _tracked_conn),
            mock.patch.object(ask_door, "tripwire_hit", _tracked_tripwire),
            mock.patch.object(record_requests, "fictional", return_value=True),
            mock.patch.object(
                record_requests,
                "file_request",
                return_value=("A" * record_requests.TOKEN_LENGTH, str(uuid.uuid4())),
            ),
            mock.patch.object(
                api,
                "submit_report",
                return_value={
                    "disposition": "overflowed",
                    "card_id": str(uuid.uuid4()),
                    "report_id": str(uuid.uuid4()),
                },
            ),
        ):
            t0 = time.perf_counter()
            resp = self.client.post(
                path,
                content=raw_body,
                headers={"content-type": "application/x-www-form-urlencoded"},
            )
            elapsed = time.perf_counter() - t0
        return resp, elapsed, seen_during_tripwire

    def test_post_ask_runs_tripwire_outside_db_conn_and_bounds_255kib_ufdfa(self):
        # 255 KiB of U+FDFA (85,000 chars -> 1.53M NFKD chars if unbounded).
        payload = b"words=" + ("\ufdfa" * 85_000).encode("utf-8")
        resp, elapsed, calls = self._run_monitored_post("/ask", payload)

        self.assertEqual(resp.status_code, 422)
        self.assertIn(ask_door.WHY_TOO_LONG, html.unescape(resp.text))
        for k, v in ask_door.HEADERS.items():
            self.assertEqual(resp.headers.get(k), v)
        self.assertTrue(calls, "tripwire_hit should still inspect bounded prefix on /ask")
        for active_conns, scanned_len in calls:
            self.assertEqual(
                active_conns,
                0,
                "POST /ask held a DB connection open while running tripwire_hit()",
            )
            if scanned_len == 85_000:
                continue    # the whole message
            self.assertLessEqual(
                scanned_len,
                record_requests.WORDS_MAX,
                f"POST /ask passed {scanned_len} chars (> WORDS_MAX) to tripwire_hit()",
            )
        self.assertLess(
            elapsed,
            1.5,
            f"POST /ask 255 KiB U+FDFA stalled for {elapsed:.2f}s",
        )
        # Valid submission also runs tripwire outside _conn.
        ok_resp, _ok_dt, ok_calls = self._run_monitored_post(
            "/ask", f"words={DANGER}".encode("utf-8")
        )
        self.assertEqual(ok_resp.status_code, 200)
        self.assertIn(receipt_door.DEFLECTION_HEADING, ok_resp.text)
        self.assertEqual([c[0] for c in ok_calls], [0])

    def test_post_ask_report_runs_tripwire_outside_db_conn_and_bounds_invalid_ufdfa(self):
        payload = b"words=" + ("\ufdfa" * 85_000).encode("utf-8")
        resp, elapsed, calls = self._run_monitored_post("/ask/report", payload)

        self.assertEqual(resp.status_code, 422)
        self.assertIn(ask_door.REPORT_REFUSED, html.unescape(resp.text))
        for active_conns, scanned_len in calls:
            self.assertEqual(
                active_conns,
                0,
                "POST /ask/report held a DB connection open while running tripwire_hit()",
            )
            if scanned_len == 85_000:
                continue    # the whole message
            self.assertLessEqual(
                scanned_len,
                ask_door._REPORT_MAX_CHARS,
                f"POST /ask/report passed {scanned_len} invalid chars (> _REPORT_MAX_CHARS) to tripwire_hit()",
            )
        self.assertLess(
            elapsed,
            1.5,
            f"POST /ask/report 255 KiB U+FDFA stalled for {elapsed:.2f}s",
        )

        # Oversized & NUL emergency submissions STILL receive §5.8 deflection.
        for label, bad_words in (
            ("oversized_emergency", f"{DANGER} " + "z" * 20_000),
            ("nul_emergency", f"{DANGER}\x00."),
        ):
            with self.subTest(case=label):
                r_em, _dt, em_calls = self._run_monitored_post(
                    "/ask/report", b"words=" + bad_words.encode("utf-8")
                )
                self.assertEqual(r_em.status_code, 422, label)
                self.assertIn(receipt_door.DEFLECTION_HEADING, r_em.text, label)
                self.assertTrue(all(c[0] == 0 for c in em_calls), label)

        # Valid report submission also runs tripwire outside _conn.
        r_ok, _dt_ok, ok_calls = self._run_monitored_post(
            "/ask/report", f"words={DANGER}".encode("utf-8")
        )
        self.assertEqual(r_ok.status_code, 200)
        self.assertIn(receipt_door.DEFLECTION_HEADING, r_ok.text)
        self.assertEqual([c[0] for c in ok_calls], [0])

    def test_soft_hyphens_are_given_to_the_scanner_in_short_texts_only(self):
        """Within the limit nothing is read beyond the words with a NUL as
        nothing and as a space."""
        full = "h\u00adi\u00adt m\u00ad ....\x00" * 15_000
        for path, cap in (("/ask", record_requests.WORDS_MAX),
                          ("/ask/report", ask_door._REPORT_MAX_CHARS)):
            for label, words, whole in (("over the limit", full, 2),
                                        ("at the limit", full[:cap], 0)):
                with self.subTest(path=path, words=label), mock.patch.object(
                        ask_door, "tripwire_hit", return_value=False) as scanner:
                    self._run_monitored_post(path, b"words=" + words.encode("utf-8"))
                    read = [call.args[0] for call in scanner.call_args_list]
                    long = [text for text in read if len(text) > cap]
                    self.assertEqual(len(long), whole)
                    self.assertFalse(any("\u00ad" in text for text in long))
                    self.assertLessEqual(len(read) - whole, 6 if whole else 2)

    def test_post_ask_422_caps_html_reflection_amplification(self):
        # 260,000 `"` chars (260,006 B <= 256 KiB cap) amplified 6x to 1.56 MiB!
        for label, raw_words in (
            ("260k_quotes", '"' * 260_000),
            ("260k_lt", "<" * 260_000),
            ("260k_apos", "'" * 260_000),
            ("85k_ufdfa", "\ufdfa" * 85_000),
        ):
            with self.subTest(case=label):
                payload = b"words=" + raw_words.encode("utf-8")
                resp, _dt, _calls = self._run_monitored_post("/ask", payload)
                self.assertEqual(resp.status_code, 422, label)
                self.assertLessEqual(
                    len(resp.content),
                    32_768,
                    f"{label}: HTTP 422 echoed {len(resp.content)} bytes (> 32 KiB cap)",
                )

        # Normal over-limit edits (2,001 chars, emergency+2,001, and 20,001 ASCII
        # chars pinned by test_ask_door_fictional_first) remain intact.
        for label, words, expect_hit in (
            ("2001_z", "z" * 2001, False),
            ("emergency_2001_z", f"{DANGER} " + "z" * 2001, True),
            ("20001_z", "z" * 20_001, False),
        ):
            with self.subTest(preserve=label):
                resp, _dt, _calls = self._run_monitored_post(
                    "/ask", b"words=" + words.encode("utf-8")
                )
                self.assertEqual(resp.status_code, 422, label)
                unescaped = html.unescape(resp.text)
                self.assertIn(f">{words}</textarea>", unescaped, label)
                if expect_hit:
                    self.assertIn(receipt_door.DEFLECTION_HEADING, resp.text, label)


# ── #3127: SMS webhook non-UTF-8 ASGI query_string ──────────────────────────


class SmsWebhookNonUtf8Query3127Tests(unittest.TestCase):
    """[P2] #3127: `POST /webhooks/sms/inbound` must never crash with HTTP 500
    `UnicodeDecodeError` when ASGI `scope['query_string']` contains non-UTF-8
    bytes."""

    def _raw_info(self) -> bytes:
        return json.dumps({"from_number": FICTIONAL_PHONE, "body": "INFO"}).encode("utf-8")

    def test_unsigned_request_with_non_utf8_query_string_returns_403_not_500(self):
        raw = self._raw_info()
        with _clean_env(SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET):
            with mock.patch.object(api, "_conn") as opened:
                status, _hdrs, body = asyncio.run(
                    _raw_asgi_post(
                        "/webhooks/sms/inbound",
                        query_string=b"bad=\xff",
                        body=raw,
                    )
                )
        self.assertEqual(status, 403, body)
        self.assertEqual(json.loads(body), {"detail": "Invalid webhook signature."})
        self.assertFalse(opened.called)

    def test_valid_libration_signature_with_non_utf8_query_string_succeeds_200(self):
        raw = self._raw_info()
        sig = _hmac_sha256_header(SMS_SECRET, raw)
        for label, extra_env in (
            ("no_url_override", {}),
            ("valid_url_override", {"SPINE_SMS_WEBHOOK_URL": "https://campus.example.edu/webhooks/sms/inbound"}),
        ):
            with self.subTest(case=label):
                with _clean_env(SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET, **extra_env):
                    with mock.patch.object(api, "_conn") as opened:
                        status, _hdrs, body = asyncio.run(
                            _raw_asgi_post(
                                "/webhooks/sms/inbound",
                                query_string=b"bad=\xff",
                                body=raw,
                                headers=[(b"x-libration-signature", sig.encode("ascii"))],
                            )
                        )
                self.assertEqual(status, 200, f"{label}: {body!r}")
                self.assertEqual(json.loads(body)["disposition"], "help")
                self.assertFalse(opened.called)

    def test_twilio_signature_with_non_utf8_query_string_returns_403_not_500(self):
        raw = self._raw_info()
        valid_libration = _hmac_sha256_header(SMS_SECRET, raw)
        cases = (
            ("twilio_only_no_override", {}, [(b"x-twilio-signature", b"AAAA")]),
            (
                "twilio_only_with_override",
                {"SPINE_SMS_WEBHOOK_URL": "https://campus.example.edu/webhooks/sms/inbound"},
                [(b"x-twilio-signature", b"AAAA")],
            ),
            (
                "dual_valid_libration_plus_twilio",
                {},
                [
                    (b"x-libration-signature", valid_libration.encode("ascii")),
                    (b"x-twilio-signature", b"AAAA"),
                ],
            ),
        )
        for label, extra_env, hdrs in cases:
            with self.subTest(case=label):
                with _clean_env(SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET, **extra_env):
                    with mock.patch.object(api, "_conn") as opened:
                        status, _hdrs, body = asyncio.run(
                            _raw_asgi_post(
                                "/webhooks/sms/inbound",
                                query_string=b"bodySHA256=\xff",
                                body=raw,
                                headers=hdrs,
                            )
                        )
                self.assertEqual(status, 403, f"{label}: {body!r}")
                self.assertEqual(json.loads(body), {"detail": "Invalid webhook signature."})
                self.assertFalse(opened.called)

    def test_misconfigured_sms_webhook_url_still_fails_closed_503_before_url_read(self):
        raw = self._raw_info()
        valid_libration = _hmac_sha256_header(SMS_SECRET, raw)
        for bad_url in ("", "   ", "ftp://campus.example.edu/webhooks/sms/inbound"):
            for label, hdrs in (
                ("unsigned", []),
                ("valid_libration", [(b"x-libration-signature", valid_libration.encode("ascii"))]),
                ("twilio", [(b"x-twilio-signature", b"AAAA")]),
            ):
                with self.subTest(bad_url=bad_url, case=label):
                    with _clean_env(
                        SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET,
                        SPINE_SMS_WEBHOOK_URL=bad_url,
                    ):
                        with mock.patch.object(api, "_conn") as opened:
                            status, _hdrs, body = asyncio.run(
                                _raw_asgi_post(
                                    "/webhooks/sms/inbound",
                                    query_string=b"bad=\xff",
                                    body=raw,
                                    headers=hdrs,
                                )
                            )
                    self.assertEqual(status, 503, f"{bad_url!r}/{label}: {body!r}")
                    self.assertFalse(opened.called)


if __name__ == "__main__":
    unittest.main()
