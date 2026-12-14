"""Issue #2513 · Live PG18 (`spine_app` + `FORCE RLS`) witnesses for the rolling
flood-open window in `packages/spine/record_requests.py`.

Runs the product against real PostgreSQL 18 with all migrations applied:
1. Under non-superuser `spine_app` (`rolsuper=false`, `rolbypassrls=false`,
   `FORCE ROW LEVEL SECURITY` on `spine.record_requests`):
   - After 21 spam filings open Flood #1 and `close_flood(answer_all=True)`
     closes it, the 1st through 20th post-close genuine requests do NOT open
     Flood #2 (`flood_opens=False`, `flood_of=None`), and `list_requests()`
     shows zero open floods.
   - After `close_flood(answer_all=False)`, 20 post-close requests stay
     un-flooded, the 21st post-close request opens Flood #2 cleanly
     (`flood_opens=True`, `flood_of=opener2`), and the 22nd joins Flood #2;
     closing Flood #2 (`answer_all=True`) protects the next genuine ask from
     re-opening Flood #3 or suffering bulk denial.
   - Multi-tenant `FORCE RLS` isolation: Tenant A's closed flood never shifts
     Tenant B's rolling flood window, and Tenant B's 21st request opens Tenant
     B's Flood #1 normally while Tenant A's post-close genuine ask stays calm.
   - Fail-closed `assert_session_tenant`: unset or mismatched `app.tenant_id`
     raises `ValueError` on `file_request` and `close_flood`.
   - Real PG18 concurrency (D2 rule): a `file_request()` transaction that
     begins BEFORE `flood_closed_at` and waits on `_LOCK` until `close_flood`
     commits stamps `created_at` via post-lock `clock_timestamp() >
     flood_closed_at`, stays un-flooded, and counts toward a subsequent 21-ask
     surge.
2. End-to-end through the public `/ask` door, console flood-close endpoint, and
   `worker.beat()` on Meridian Ridge (`T1`):
   - After 21 spam `/ask` submissions open Flood #1 and the shield officer
     closes Flood #1 with bulk denial, a genuine member `/ask` is NOT captured
     into a phantom Flood #2, its individual `record_request_unanswered` clock
     escalates and pages on-call after hours, and no second flood page fires.

Fictional campus identities and dialable fictional numbers only (`example.edu`,
`+12015550162`).
"""
from __future__ import annotations

import os
import pathlib
import re
import sys
import threading
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import record_requests, worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T_CLOSE_BULK = "00000000-0000-4000-8000-000000002514"
T_SECOND_FLOOD = "00000000-0000-4000-8000-000000002515"
T_ISO_A = "00000000-0000-4000-8000-000000002516"
T_ISO_B = "00000000-0000-4000-8000-000000002517"
T_LOCK_WAIT = "00000000-0000-4000-8000-000000002518"

OFFICER = "shield-officer"
BACKUP = "shield-backup"
APPROVER = "dean-rivera"
ONCALL_SEAT = "ops-lead"
PW = "meridian-sandbox"
EP_ONCALL = "+12015550162"
AFTER_HOURS = lambda now: "after_hours"  # noqa: E731
LINK = re.compile(r'href="/ask/([A-Za-z0-9_-]{43})"')


class _FakeWire:
    wire = "fake"

    def __init__(self):
        self.sent: list[tuple[str, str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append((endpoint, body, client_ref))
        return f"SM-{client_ref[:8]}"


def _app_conn(tenant_id: str | None):
    """Open an autocommit connection running as non-superuser `spine_app`."""
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=True)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
    return conn


class RecordRequestFloodWindowPgTest(unittest.TestCase):
    """Live PG18 `spine_app` + `FORCE RLS` witnesses for issue #2513."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        with cls.owner.cursor() as cur:
            for tid, slug, name in (
                (T_CLOSE_BULK, "flood-2513-bulk", "Flood Bulk College (synthetic)"),
                (T_SECOND_FLOOD, "flood-2513-second", "Flood Second College (synthetic)"),
                (T_ISO_A, "flood-2513-iso-a", "Flood Iso A College (synthetic)"),
                (T_ISO_B, "flood-2513-iso-b", "Flood Iso B College (synthetic)"),
                (T_LOCK_WAIT, "flood-2513-lock", "Flood Lock College (synthetic)"),
            ):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                    "synthetic) VALUES (%s, %s, %s, true) "
                    "ON CONFLICT (tenant_id) DO NOTHING",
                    (tid, slug, name),
                )

    def _row(self, conn, tenant_id: str, request_id: str):
        with conn.cursor() as cur:
            cur.execute(
                "SELECT flood_opens, flood_of::text, flood_closed_at, "
                "final_class, created_at FROM spine.record_requests "
                "WHERE tenant_id = %s AND request_id = %s",
                (tenant_id, request_id),
            )
            return cur.fetchone()

    def _file_n(self, conn, tenant_id: str, n: int, tag: str) -> list[str]:
        ids = []
        for i in range(n):
            _tok, rid = record_requests.file_request(
                conn,
                tenant_id=tenant_id,
                words=f"Fictional pg ask {tag} number {i} for member@example.edu.",
                tripwire=False,
            )
            ids.append(rid)
        return ids

    def _wait_for_lock(self, pid: int, timeout_s: float = 5.0) -> bool:
        gate = threading.Event()
        elapsed = 0.0
        step = 0.02
        while elapsed < timeout_s:
            with self.owner.cursor() as cur:
                cur.execute(
                    "SELECT wait_event_type, state FROM pg_stat_activity "
                    "WHERE pid = %s",
                    (pid,),
                )
                row = cur.fetchone()
            if row and row[0] == "Lock" and row[1] == "active":
                return True
            gate.wait(step)
            elapsed += step
        return False

    def test_spine_app_close_flood_bounds_window_for_post_close_genuine_asks(self):
        conn = _app_conn(T_CLOSE_BULK)
        self.addCleanup(conn.close)

        who = conn.execute(
            "SELECT current_user, r.rolsuper, r.rolbypassrls "
            "FROM pg_roles r WHERE r.rolname = current_user"
        ).fetchone()
        self.assertEqual(who, ("spine_app", False, False))

        spam = self._file_n(
            conn, T_CLOSE_BULK, record_requests.FLOOD_PER_HOUR + 1, "spam1"
        )
        opener = spam[-1]
        self.assertEqual(self._row(conn, T_CLOSE_BULK, opener)[:2], (True, opener))

        answered = record_requests.close_flood(
            conn, tenant_id=T_CLOSE_BULK, flood_id=opener, seat=OFFICER,
            answer_all=True,
        )
        self.assertEqual(answered, 1)

        # 1st through 20th post-close genuine requests stay un-flooded.
        genuine = self._file_n(
            conn, T_CLOSE_BULK, record_requests.FLOOD_PER_HOUR, "genuine"
        )
        for rid in genuine:
            opens, flood_of, _closed, final_cls, _created = self._row(
                conn, T_CLOSE_BULK, rid
            )
            self.assertFalse(opens)
            self.assertIsNone(flood_of)
            self.assertIsNone(final_cls)

        listed = record_requests.list_requests(
            conn, tenant_id=T_CLOSE_BULK, seat=OFFICER
        )
        self.assertEqual(listed["floods"], [])

    def test_spine_app_genuine_second_flood_opens_and_closes_cleanly(self):
        conn = _app_conn(T_SECOND_FLOOD)
        self.addCleanup(conn.close)

        # Flood #1 closed without bulk answer.
        surge1 = self._file_n(
            conn, T_SECOND_FLOOD, record_requests.FLOOD_PER_HOUR + 2, "s1"
        )
        opener1 = surge1[record_requests.FLOOD_PER_HOUR]
        self.assertEqual(
            record_requests.close_flood(
                conn, tenant_id=T_SECOND_FLOOD, flood_id=opener1, seat=BACKUP,
                answer_all=False,
            ),
            0,
        )

        # Genuine Flood #2: 20 post-close requests calm, 21st opens Flood #2, 22nd joins.
        surge2 = self._file_n(
            conn, T_SECOND_FLOOD, record_requests.FLOOD_PER_HOUR + 2, "s2"
        )
        for rid in surge2[:record_requests.FLOOD_PER_HOUR]:
            self.assertEqual(self._row(conn, T_SECOND_FLOOD, rid)[:2], (False, None))
        opener2 = surge2[record_requests.FLOOD_PER_HOUR]
        follower2 = surge2[record_requests.FLOOD_PER_HOUR + 1]
        self.assertEqual(self._row(conn, T_SECOND_FLOOD, opener2)[:2], (True, opener2))
        self.assertEqual(self._row(conn, T_SECOND_FLOOD, follower2)[:2], (False, opener2))

        # Close Flood #2 with bulk answer -> answers opener2 + follower2 = 2,
        # and next genuine ask stays un-flooded and unanswered.
        self.assertEqual(
            record_requests.close_flood(
                conn, tenant_id=T_SECOND_FLOOD, flood_id=opener2, seat=OFFICER,
                answer_all=True,
            ),
            2,
        )
        calm = self._file_n(conn, T_SECOND_FLOOD, 1, "post-s2")[0]
        opens, flood_of, _closed, final_cls, _created = self._row(
            conn, T_SECOND_FLOOD, calm
        )
        self.assertEqual((opens, flood_of, final_cls), (False, None, None))

    def test_spine_app_multi_tenant_rls_isolation_and_fail_closed_guc(self):
        conn_a = _app_conn(T_ISO_A)
        conn_b = _app_conn(T_ISO_B)
        self.addCleanup(conn_a.close)
        self.addCleanup(conn_b.close)

        # Tenant B files 20 requests (one short of flood).
        self._file_n(conn_b, T_ISO_B, record_requests.FLOOD_PER_HOUR, "b-pre")

        # Tenant A opens and closes Flood #1 AFTER Tenant B's 20 requests.
        surge_a = self._file_n(
            conn_a, T_ISO_A, record_requests.FLOOD_PER_HOUR + 1, "a-flood"
        )
        record_requests.close_flood(
            conn_a, tenant_id=T_ISO_A, flood_id=surge_a[-1], seat=OFFICER,
            answer_all=True,
        )

        # Tenant B's 21st request MUST STILL open Flood #1 on Tenant B.
        b_21st = self._file_n(conn_b, T_ISO_B, 1, "b-21")[0]
        self.assertEqual(self._row(conn_b, T_ISO_B, b_21st)[:2], (True, b_21st))

        # Tenant A's 1st post-close genuine request stays un-flooded.
        a_calm = self._file_n(conn_a, T_ISO_A, 1, "a-calm")[0]
        self.assertEqual(self._row(conn_a, T_ISO_A, a_calm)[:2], (False, None))

        # Mismatched and unset app.tenant_id fail closed.
        with self.assertRaises(ValueError):
            record_requests.file_request(
                conn_b, tenant_id=T_ISO_A, words="Fictional wrong-tenant ask.",
                tripwire=False,
            )
        with self.assertRaises(ValueError):
            record_requests.close_flood(
                conn_b, tenant_id=T_ISO_A, flood_id=str(uuid.uuid4()),
                seat=OFFICER, answer_all=False,
            )
        conn_unset = _app_conn(None)
        self.addCleanup(conn_unset.close)
        with self.assertRaises(ValueError) as err:
            record_requests.file_request(
                conn_unset, tenant_id=T_ISO_A, words="Fictional unset-guc ask.",
                tripwire=False,
            )
        self.assertIn("app.tenant_id", str(err.exception))

    def test_spine_app_lock_wait_filing_stamps_post_lock_clock_timestamp(self):
        """Real PG18 concurrency proof: `filer` starts its transaction and
        blocks on `_LOCK` BEFORE `closer` reads `clock_timestamp()` and commits
        `flood_closed_at`. After `closer` commits, `filer` stamps `created_at`
        with post-lock `clock_timestamp() > flood_closed_at`, stays un-flooded,
        and counts toward a subsequent 21-request surge."""
        setup_conn = _app_conn(T_LOCK_WAIT)
        self.addCleanup(setup_conn.close)

        surge1 = self._file_n(
            setup_conn, T_LOCK_WAIT, record_requests.FLOOD_PER_HOUR + 1, "lock-s1"
        )
        opener1 = surge1[-1]

        closer = _app_conn(T_LOCK_WAIT)
        filer = _app_conn(T_LOCK_WAIT)
        self.addCleanup(closer.close)
        self.addCleanup(filer.close)

        filer_pid = int(filer.execute("SELECT pg_backend_pid()").fetchone()[0])
        closer_locked = threading.Event()
        filer_done = threading.Event()
        filed_id: list[str] = []
        filer_err: list[BaseException] = []

        def run_filer():
            try:
                closer_locked.wait(timeout=5.0)
                _tok, rid = record_requests.file_request(
                    filer,
                    tenant_id=T_LOCK_WAIT,
                    words="Fictional post-lock filing after close.",
                    tripwire=False,
                )
                filed_id.append(rid)
            except BaseException as exc:  # pragma: no cover
                filer_err.append(exc)
            finally:
                filer_done.set()

        t = threading.Thread(target=run_filer, daemon=True)
        t.start()

        # Hold _LOCK, wait until `filer` is genuinely blocked on _LOCK (fixing
        # filer's transaction start `now()`), THEN stamp flood_closed_at using
        # clock_timestamp() (> filer's now()) and commit.
        with closer.transaction(), closer.cursor() as cur:
            cur.execute(record_requests._LOCK, (T_LOCK_WAIT,))
            closer_locked.set()
            blocked = self._wait_for_lock(filer_pid)
            self.assertTrue(
                blocked,
                "filer did not block on campus advisory lock while closer held it",
            )
            cur.execute("SELECT clock_timestamp()")
            (closed_at,) = cur.fetchone()
            cur.execute(
                "UPDATE spine.record_requests SET flood_closed_at = %s, "
                "flood_closed_by = %s WHERE tenant_id = %s AND request_id = %s",
                (closed_at, OFFICER, T_LOCK_WAIT, opener1),
            )

        t.join(timeout=10.0)
        self.assertTrue(filer_done.is_set(), "filer thread did not finish")
        if filer_err:
            raise filer_err[0]
        self.assertEqual(len(filed_id), 1)

        opens, flood_of, _closed, _final, created_at = self._row(
            setup_conn, T_LOCK_WAIT, filed_id[0]
        )
        self.assertFalse(opens)
        self.assertIsNone(flood_of)
        self.assertGreater(
            created_at, closed_at,
            "post-lock filing stamped pre-wait now() <= flood_closed_at",
        )

        # 20 more requests (21 total post-close including `filed_id[0]`) MUST open Flood #2.
        rest = self._file_n(
            setup_conn, T_LOCK_WAIT, record_requests.FLOOD_PER_HOUR, "lock-s2"
        )
        self.assertEqual(self._row(setup_conn, T_LOCK_WAIT, rest[-2])[:2], (False, None))
        self.assertEqual(self._row(setup_conn, T_LOCK_WAIT, rest[-1])[:2], (True, rest[-1]))


class RecordRequestFloodDoorEndToEndPgTest(unittest.TestCase):
    """Public HTTP `/ask` + console flood-close + `worker.beat` witness on T1."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret-2513"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        r = cls.client.post("/api/console/session/login",
                            json={"handle": APPROVER, "password": PW})
        assert r.status_code == 200, r.text
        r = cls.client.put("/api/console/oncall/roster",
                           json={"primary_ref": ONCALL_SEAT,
                                 "primary_endpoint": EP_ONCALL})
        assert r.status_code == 200, r.text
        cls.client.cookies.clear()

    def _ask(self, words: str) -> str:
        self.client.cookies.clear()
        r = self.client.post("/ask", data={"words": words})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(LINK.findall(r.text)), 1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT request_id::text FROM spine.record_requests "
                "WHERE tenant_id = %s ORDER BY created_at DESC, request_id LIMIT 1",
                (T1,),
            )
            return cur.fetchone()[0]

    def test_post_flood_genuine_ask_keeps_individual_clock_and_pages_unanswered(self):
        """After Flood #1 is closed via `/api/console/record-requests/floods/{id}/end`
        with `answer_all_not_a_record_request=True`, a genuine `/ask` request:
        - does NOT open Flood #2 (`flood_opens=False, flood_of=None`);
        - is NOT exposed to a second flood page;
        - escalates and pages on-call via `record_request_unanswered` when its
          240-minute clock expires after hours."""
        spam = [
            self._ask(f"Fictional spam door ask {i}.")
            for i in range(record_requests.FLOOD_PER_HOUR + 1)
        ]
        opener = spam[-1]

        # Page Flood #1 once after hours, then close it with bulk denial.
        out1 = worker.beat(
            self.conn, tenant_id=T1, adapter=_FakeWire(), window_at=AFTER_HOURS
        )
        self.assertEqual(out1["errors"], {}, out1)

        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": OFFICER, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        r = self.client.post(
            f"/api/console/record-requests/floods/{opener}/end",
            json={"answer_all_not_a_record_request": True},
        )
        self.client.cookies.clear()
        self.assertEqual(r.status_code, 200, r.text)

        # Genuine member asks right after Flood #1 closes.
        genuine_id = self._ask(
            "What records does Meridian Ridge hold about my Loop Hall request?"
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT flood_opens, flood_of, seal_salt "
                "FROM spine.record_requests WHERE tenant_id = %s AND request_id = %s",
                (T1, genuine_id),
            )
            opens, flood_of, salt = cur.fetchone()
            self.assertEqual((opens, flood_of), (False, None))

            # Expire her 240-minute answer clock via owner connection (only
            # moving created_at earlier, which the guard admits).
            cur.execute(
                "UPDATE spine.record_requests SET created_at = created_at - "
                "interval '241 minutes' WHERE tenant_id = %s AND request_id = %s",
                (T1, genuine_id),
            )

        wire = _FakeWire()
        out2 = worker.beat(
            self.conn, tenant_id=T1, adapter=wire, window_at=AFTER_HOURS
        )
        self.assertEqual(out2["errors"], {}, out2)

        subject = record_requests.page_subject(
            bytes(salt), T1, record_requests.UNANSWERED_KIND, genuine_id
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT count(*) FROM spine.pages WHERE tenant_id = %s "
                "AND subject_kind = %s AND subject_id = %s",
                (T1, record_requests.UNANSWERED_KIND, subject),
            )
            unanswered_pages = cur.fetchone()[0]
            cur.execute(
                "SELECT count(*) FROM spine.pages WHERE tenant_id = %s "
                "AND subject_kind = %s",
                (T1, record_requests.FLOOD_KIND),
            )
            flood_pages = cur.fetchone()[0]

        self.assertEqual(
            unanswered_pages, 1,
            "genuine post-flood ask did not get its own record_request_unanswered page",
        )
        self.assertEqual(
            flood_pages, 1,
            "closing Flood #1 and receiving 1 genuine ask fired a second flood page",
        )


if __name__ == "__main__":
    unittest.main()
