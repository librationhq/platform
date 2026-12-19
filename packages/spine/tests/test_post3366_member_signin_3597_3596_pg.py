"""Post-#3366 live PG18 + `spine_app` (FORCE RLS) regression witnesses for
`packages/spine/member_sign_in.py` (`#3597` [P0] and `#3596` [P1]).

Runs against real PostgreSQL 18 as non-superuser `spine_app` (`NOSUPERUSER`,
`NOBYPASSRLS`) with `FORCE ROW LEVEL SECURITY` active on `spine.member_sign_ins`
and `spine.member_contacts`. Zero `time.sleep()`, zero wall-clock waiting;
synthetic UUIDs and concrete dialable fictional numbers (`+12015550175`..`+12015550179`).

Covers:
  1. #3597 [P0] Secret rotation (`K1 -> K2`): 3 requests queued under `K1` plus
     4 queued under `K2` for the same phone -> `lane()` under `K2` settles all
     3 `K1` rows `done/not_on_file` (`contact_ids IS NULL`, `code_mac IS NULL`),
     sends strictly `CAP_SHORT=3` under `K2`, throttles the 4th, and mints ZERO
     split-key `code_mac` rows.
  2. #3597 [P0] `SplitEndpointStr` rejected in `request()` with zero SQL writes;
     `_check()` enforces `AND c.channel = 'sms'` so an `'email'` contact row
     cannot authorize an SMS send and mixed `[sms, email]` contact_ids resolve
     cleanly to the SMS endpoint.
  3. #3596 [P1] Blocking `pg_advisory_xact_lock` wait under frozen pre-lock
     `now()` (`BEGIN`):
     - `sent_at` and `expires_at` stamp at post-lock `clock_timestamp()`
       (`sent_at >= lock_release_ts > tx_start`, `expires_at - sent_at = 10m`).
     - A request at exact `tx_start - 10m` (NOT stale at pre-lock `now()`)
       settles `done/stale` with ZERO SMS after waking from the advisory lock.
     - A member whose `valid_to` lies strictly between `tx_start` (LIVE at
       pre-lock `now()`) and post-lock `clock_timestamp()` settles
       `done/not_sent_departed` with ZERO SMS.
"""
from __future__ import annotations

from datetime import timedelta
import hashlib
import os
import pathlib
import sys
import threading
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import member_sign_in as ms  # noqa: E402
from packages.spine.notify.budget import SendBudget  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = "00000000-0000-4000-8000-000000003597"
SECRET_K1 = "fictional-pg-post3366-session-secret-k1"
SECRET_K2 = "fictional-pg-post3366-session-secret-k2"
PHONE_ROT = "+12015550175"
PHONE_CH = "+12015550176"
PHONE_MIX = "+12015550177"
PHONE_CLK_SEND = "+12015550178"
PHONE_CLK_STALE = "+12015550179"
PHONE_CLK_DEP = "+12015550174"


class _SplitEndpointStr(str):
    def __new__(cls, victim_endpoint: str, salt: bytes):
        obj = super().__new__(cls, victim_endpoint)
        obj._salt = salt
        return obj

    def encode(self, encoding: str = "utf-8", errors: str = "strict") -> bytes:
        return super().encode(encoding, errors) + self._salt


class _VirtualClock:
    def __init__(self) -> None:
        self.t = 1000.0

    def __call__(self) -> float:
        return self.t


class _RecordingAdapter:
    wire = "fake"

    def __init__(self) -> None:
        self.sent: list[tuple[str, str, str]] = []

    def open_send(self, *, endpoint: str, body: str, client_ref: str):
        outer = self

        class _Open:
            def send(self) -> str:
                outer.sent.append((endpoint, body, client_ref))
                return "SM" + "0" * 32

            def close(self) -> None:
                pass

        return _Open()


class Post3366MemberSignIn35973596PgTest(unittest.TestCase):
    """Live PG18 + `spine_app` + FORCE RLS tests for `#3597` and `#3596`."""

    @classmethod
    def setUpClass(cls) -> None:
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)
        with cls.su_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'post3366-signin', 'Post3366 Fictional Campus', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T1,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def setUp(self) -> None:
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.member_sign_ins SET state = 'done', outcome = 'stale', contact_ids = NULL "
                "WHERE tenant_id = %s AND state = 'queued'",
                (T1,),
            )

    def _app_conn(self, *, autocommit: bool = False):
        dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
        conn = psycopg.connect(dsn, autocommit=autocommit)
        self.addCleanup(conn.close)
        if autocommit:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        else:
            with conn.transaction(), conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return conn

    def _seed_member(
        self,
        member_ref: str,
        endpoint: str,
        *,
        channel: str = "sms",
        valid_to=None,
    ) -> str:
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
                "relation, valid_from, valid_to, source, as_of) "
                "VALUES (%s, %s, 'space-3597', 'residence', "
                "clock_timestamp() - interval '30 days', %s, 'sis.housing', "
                "clock_timestamp() - interval '1 hour')",
                (T1, member_ref, valid_to),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                "endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, %s, 'sis.contacts', "
                "clock_timestamp() - interval '30 minutes', clock_timestamp()) "
                "RETURNING contact_id::text",
                (T1, member_ref, channel, endpoint),
            )
            return cur.fetchone()[0]

    def _wait_for_blocked_pid(self, pid: int) -> None:
        with self.su_conn.cursor() as cur:
            for _ in range(50000):
                cur.execute(
                    "SELECT count(*) FROM pg_locks WHERE NOT granted AND pid = %s",
                    (pid,),
                )
                if cur.fetchone()[0] >= 1:
                    return
        self.fail(f"backend pid {pid} never waited on advisory lock in pg_locks")

    def test_pg_3597_secret_rotation_k1_to_k2_enforces_caps_and_zero_split_key_code_mac(self):
        self._seed_member("m3597-rot-1", PHONE_ROT)
        app = self._app_conn(autocommit=False)
        k1_bytes = SECRET_K1.encode("utf-8")
        k2_bytes = SECRET_K2.encode("utf-8")
        k1_mac = ms.handle_mac(k1_bytes, T1, PHONE_ROT)
        k2_mac = ms.handle_mac(k2_bytes, T1, PHONE_ROT)

        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET_K1}):
            for i in range(3):
                ms.request(
                    app,
                    tenant_id=T1,
                    challenge_hash=hashlib.sha256(f"pg-k1-{i}".encode()).digest(),
                    endpoint=PHONE_ROT,
                )

        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET_K2}):
            for i in range(4):
                ms.request(
                    app,
                    tenant_id=T1,
                    challenge_hash=hashlib.sha256(f"pg-k2-{i}".encode()).digest(),
                    endpoint=PHONE_ROT,
                )
            adapter = _RecordingAdapter()
            report = ms.lane(
                app,
                tenant_id=T1,
                adapter=adapter,
                budget=SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
            )

        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(len(adapter.sent), 3)
        self.assertEqual(report.get("sent"), 3)
        self.assertEqual(report.get("throttled"), 1)
        self.assertEqual(report.get("not_on_file"), 3)

        with app.transaction(), app.cursor() as cur:
            cur.execute(
                "SELECT state, outcome, contact_ids IS NULL, code_mac IS NOT NULL "
                "FROM spine.member_sign_ins WHERE tenant_id = %s AND handle_mac = %s",
                (T1, k1_mac),
            )
            k1_rows = cur.fetchall()
            cur.execute(
                "SELECT state, outcome, contact_ids IS NULL, code_mac IS NOT NULL "
                "FROM spine.member_sign_ins WHERE tenant_id = %s AND handle_mac = %s "
                "ORDER BY requested_at, sign_in_id",
                (T1, k2_mac),
            )
            k2_rows = cur.fetchall()

        self.assertEqual(k1_rows, [("done", "not_on_file", True, False)] * 3)
        self.assertEqual(
            k2_rows,
            [("done", "sent", True, True)] * 3 + [("done", "throttled", True, False)],
        )

    def test_pg_3597_split_endpoint_str_and_channel_sms_filter_under_spine_app(self):
        app = self._app_conn(autocommit=False)
        k2_bytes = SECRET_K2.encode("utf-8")

        # 1) SplitEndpointStr refused by request() before any SQL write
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET_K2}):
            with self.assertRaises(ValueError):
                ms.request(
                    app,
                    tenant_id=T1,
                    challenge_hash=hashlib.sha256(b"pg-split-1").digest(),
                    endpoint=_SplitEndpointStr(PHONE_CH, b"-salt"),
                )
        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)

        # 2) Email-only contact_id in member_sign_ins must be filtered out by `c.channel = 'sms'`
        email_cid = self._seed_member("m3597-ch-1", PHONE_CH, channel="email")
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                "endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, 'm3597-ch-1', 'sms', %s, 'sis.contacts', "
                "clock_timestamp() - interval '20 minutes', clock_timestamp())",
                (T1, PHONE_CH),
            )
            mac_ch = ms.handle_mac(k2_bytes, T1, PHONE_CH)
            cur.execute(
                "INSERT INTO spine.member_sign_ins (tenant_id, kind, channel, challenge_hash, "
                "handle_mac, contact_ids, requested_at, state, tries) "
                "VALUES (%s, 'code', 'sms', %s, %s, ARRAY[%s::uuid], clock_timestamp(), 'queued', 0)",
                (T1, hashlib.sha256(b"pg-email-cid").digest(), mac_ch, email_cid),
            )

        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET_K2}):
            adapter_ch = _RecordingAdapter()
            report_ch = ms.lane(
                app,
                tenant_id=T1,
                adapter=adapter_ch,
                budget=SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
            )
        self.assertEqual(adapter_ch.sent, [])
        self.assertEqual(report_ch.get("not_on_file"), 1)

        # 3) Mixed [sms_cid, email_cid] resolves strictly to the SMS endpoint
        sms_cid = self._seed_member("m3597-mix-1", PHONE_MIX, channel="sms")
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                "endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, 'm3597-mix-1', 'email', 'mix3597@example.edu', 'sis.contacts', "
                "clock_timestamp() - interval '20 minutes', clock_timestamp()) "
                "RETURNING contact_id::text",
                (T1,),
            )
            mix_email_cid = cur.fetchone()[0]
            mac_mix = ms.handle_mac(k2_bytes, T1, PHONE_MIX)
            cur.execute(
                "INSERT INTO spine.member_sign_ins (tenant_id, kind, channel, challenge_hash, "
                "handle_mac, contact_ids, requested_at, state, tries) "
                "VALUES (%s, 'code', 'sms', %s, %s, ARRAY[%s::uuid, %s::uuid], "
                "clock_timestamp(), 'queued', 0)",
                (T1, hashlib.sha256(b"pg-mix-cid").digest(), mac_mix, sms_cid, mix_email_cid),
            )

        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET_K2}):
            adapter_mix = _RecordingAdapter()
            report_mix = ms.lane(
                app,
                tenant_id=T1,
                adapter=adapter_mix,
                budget=SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
            )
        self.assertEqual(report_mix.get("sent"), 1)
        self.assertEqual(len(adapter_mix.sent), 1)
        self.assertEqual(adapter_mix.sent[0][0], PHONE_MIX)

    def test_pg_3596_post_lock_clock_timestamp_for_sent_at_stale_and_membership_expiry(self):
        k2_bytes = SECRET_K2.encode("utf-8")

        # Subtest A: sent_at / expires_at stamped strictly at post-lock clock_timestamp() > tx_start
        self._seed_member("m3596-send", PHONE_CLK_SEND)
        setup_app = self._app_conn(autocommit=False)
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET_K2}):
            ms.request(
                setup_app,
                tenant_id=T1,
                challenge_hash=hashlib.sha256(b"pg-3596-send").digest(),
                endpoint=PHONE_CLK_SEND,
            )
        mac_send = ms.handle_mac(k2_bytes, T1, PHONE_CLK_SEND)

        locker = self._app_conn(autocommit=False)
        worker_conn = self._app_conn(autocommit=False)
        adapter_a = _RecordingAdapter()
        out_a: list[object] = []

        # Freeze worker_conn's transaction-start `now()` BEFORE lock wait
        with worker_conn.cursor() as cur:
            cur.execute("SELECT now()")
            (tx_start_a,) = cur.fetchone()
        self.assertEqual(worker_conn.info.transaction_status, TransactionStatus.INTRANS)

        # Acquire per-number advisory lock in locker so worker_conn blocks
        with locker.cursor() as cur:
            cur.execute(
                "SELECT pg_advisory_xact_lock(hashtextextended('member_code:' || %s || ':sms:' || %s, 0))",
                (T1, mac_send.hex()),
            )

        def _run_a():
            try:
                out_a.append(ms._one(worker_conn, T1, k2_bytes, adapter_a, [], []))
            except BaseException as exc:  # noqa: BLE001
                out_a.append(exc)

        th_a = threading.Thread(target=_run_a, daemon=True)
        th_a.start()
        try:
            self._wait_for_blocked_pid(worker_conn.info.backend_pid)
            with locker.cursor() as cur:
                cur.execute("SELECT clock_timestamp()")
                (release_ts_a,) = cur.fetchone()
            locker.commit()
        finally:
            if locker.info.transaction_status != TransactionStatus.IDLE:
                locker.rollback()
            th_a.join(30)
        worker_conn.commit()

        self.assertEqual(out_a, ["sent"], out_a)
        self.assertEqual(len(adapter_a.sent), 1)
        with setup_app.transaction(), setup_app.cursor() as cur:
            cur.execute(
                "SELECT sent_at, expires_at FROM spine.member_sign_ins "
                "WHERE tenant_id = %s AND handle_mac = %s",
                (T1, mac_send),
            )
            sent_at, expires_at = cur.fetchone()
        self.assertGreater(release_ts_a, tx_start_a)
        self.assertGreaterEqual(sent_at, release_ts_a)
        self.assertGreater(sent_at, tx_start_a)
        self.assertEqual(expires_at - sent_at, timedelta(minutes=ms.CODE_MINUTES))

        # Subtest B: request at exact `tx_start - 10m` (NOT stale at pre-lock `now()`)
        # MUST settle `done/stale` with ZERO SMS after waking from advisory lock.
        self._seed_member("m3596-stale", PHONE_CLK_STALE)
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET_K2}):
            ms.request(
                setup_app,
                tenant_id=T1,
                challenge_hash=hashlib.sha256(b"pg-3596-stale").digest(),
                endpoint=PHONE_CLK_STALE,
            )
        mac_stale = ms.handle_mac(k2_bytes, T1, PHONE_CLK_STALE)
        worker_b = self._app_conn(autocommit=False)
        with worker_b.cursor() as cur:
            cur.execute("SELECT now()")
            (tx_start_b,) = cur.fetchone()
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.member_sign_ins SET requested_at = %s::timestamptz - make_interval(mins => %s) "
                "WHERE tenant_id = %s AND handle_mac = %s",
                (tx_start_b, ms.STALE_MINUTES, T1, mac_stale),
            )
            # Confirm mathematically that pre-lock `now()` evaluates NOT stale!
            cur.execute(
                "SELECT requested_at < %s::timestamptz - make_interval(mins => %s) "
                "FROM spine.member_sign_ins WHERE tenant_id = %s AND handle_mac = %s",
                (tx_start_b, ms.STALE_MINUTES, T1, mac_stale),
            )
            self.assertEqual(cur.fetchone(), (False,))
            # Advance DB clock past tx_start_b with zero sleep
            for _ in range(10000):
                cur.execute("SELECT clock_timestamp()")
                if cur.fetchone()[0] > tx_start_b:
                    break

        with locker.cursor() as cur:
            cur.execute(
                "SELECT pg_advisory_xact_lock(hashtextextended('member_code:' || %s || ':sms:' || %s, 0))",
                (T1, mac_stale.hex()),
            )
        adapter_b = _RecordingAdapter()
        out_b: list[object] = []

        def _run_b():
            try:
                out_b.append(ms._one(worker_b, T1, k2_bytes, adapter_b, [], []))
            except BaseException as exc:  # noqa: BLE001
                out_b.append(exc)

        th_b = threading.Thread(target=_run_b, daemon=True)
        th_b.start()
        try:
            self._wait_for_blocked_pid(worker_b.info.backend_pid)
            locker.commit()
        finally:
            if locker.info.transaction_status != TransactionStatus.IDLE:
                locker.rollback()
            th_b.join(30)
        worker_b.commit()

        self.assertEqual(out_b, ["stale"], out_b)
        self.assertEqual(adapter_b.sent, [])

        # Subtest C: membership `valid_to` strictly between `tx_start` (LIVE at pre-lock
        # `now()`) and post-lock `clock_timestamp()` MUST settle `not_sent_departed`!
        worker_c = self._app_conn(autocommit=False)
        with worker_c.cursor() as cur:
            cur.execute("SELECT now()")
            (tx_start_c,) = cur.fetchone()
        with self.su_conn.cursor() as cur:
            for _ in range(10000):
                cur.execute("SELECT clock_timestamp()")
                if cur.fetchone()[0] > tx_start_c + timedelta(microseconds=2):
                    break
        valid_to_c = tx_start_c + timedelta(microseconds=1)
        self._seed_member("m3596-dep", PHONE_CLK_DEP, valid_to=valid_to_c)
        with mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET_K2}):
            ms.request(
                setup_app,
                tenant_id=T1,
                challenge_hash=hashlib.sha256(b"pg-3596-dep").digest(),
                endpoint=PHONE_CLK_DEP,
            )
        mac_dep = ms.handle_mac(k2_bytes, T1, PHONE_CLK_DEP)
        with locker.cursor() as cur:
            cur.execute(
                "SELECT pg_advisory_xact_lock(hashtextextended('member_code:' || %s || ':sms:' || %s, 0))",
                (T1, mac_dep.hex()),
            )
        adapter_c = _RecordingAdapter()
        out_c: list[object] = []

        def _run_c():
            try:
                out_c.append(ms._one(worker_c, T1, k2_bytes, adapter_c, [], []))
            except BaseException as exc:  # noqa: BLE001
                out_c.append(exc)

        th_c = threading.Thread(target=_run_c, daemon=True)
        th_c.start()
        try:
            self._wait_for_blocked_pid(worker_c.info.backend_pid)
            locker.commit()
        finally:
            if locker.info.transaction_status != TransactionStatus.IDLE:
                locker.rollback()
            th_c.join(30)
        worker_c.commit()

        self.assertEqual(out_c, ["not_sent_departed"], out_c)
        self.assertEqual(adapter_c.sent, [])


if __name__ == "__main__":
    unittest.main()
