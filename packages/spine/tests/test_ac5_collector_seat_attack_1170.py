"""Attack on #1170 at 66fa87bd: the seat the AC-5 collector gives itself, on real PostgreSQL.

`tools/ac5_collector.py::collect_database_run` signs its own console session, because ruling 213 puts every
console read behind a witnessed seat. Before it writes anything it reads the campus's `synthetic` flag and refuses
a campus that is not fictional, or that has no row at all. The first two tests witness that restraint and pass.

When the fictional campus has no active seat, the collector inserts one, "ac5-fictional-observer", hashing a
password that is written in the tool's own source, and nothing removes or disables that seat after the run. The
directory then holds a seat no person or institution created, which signs in through the sandbox password door
and can act, not only read: for example it can throw the campus's send freeze. That is the third test, an OPEN
finding: it is marked as an expected failure.

The fourth test is a second OPEN finding. The flag is read on one autocommit statement and the seat is written on
a later one, so a campus turned from fictional to real between the two receives the seat anyway. The test turns
the campus real just before the seat insert runs; a cure that holds the campus row, writes the seat only where the
flag still reads true, or never writes a seat, passes it.

Fictional data only: the campus is the 0001 seed or a fresh fictional one; the password is the tool's own value.
"""
import os
import unittest
import uuid
from contextlib import contextmanager
from importlib import import_module
from unittest.mock import patch

import psycopg
from fastapi.testclient import TestClient

from packages.spine.tests import db_util
from tools import ac5_collector as collector, ac5_qualification as grader

api = import_module("packages.spine.api.app")
ROSTER = tuple(f for f in grader.fixtures() if f.key == "breaker_blocked-001")
SEAT_HANDLE = "ac5-fictional-observer"
SEAT_PASSWORD = "fictional-ac5-seat"  # the value tools/ac5_collector.py hashes into the seat it inserts
SANDBOX_ONLY = {"SPINE_OIDC_ISSUER": None, "SPINE_OIDC_CLIENT_ID": None, "SPINE_OIDC_CLIENT_SECRET": None,
                "SPINE_OIDC_REQUIRED": None}


@contextmanager
def _campus_env(tenant):
    with patch.dict(os.environ, {"SPINE_DATABASE_URL": db_util.DSN, "SPINE_TENANT_ID": tenant}):
        for key in SANDBOX_ONLY:
            os.environ.pop(key, None)
        yield


class CollectorSeat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def setUp(self):
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)

    def _as(self, tenant):
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))

    def new_campus(self, *, synthetic):
        tenant = str(uuid.uuid4())
        self._as(tenant)
        self.conn.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) VALUES (%s, %s, %s, %s)",
            (tenant, "fictional-" + uuid.uuid4().hex[:12], "Fictional Attack Campus", synthetic))
        return tenant

    def count(self, sql, tenant):
        self._as(tenant)
        return self.conn.execute(sql, (tenant,)).fetchone()[0]

    def seats(self, tenant, *, active_only):
        return self.count("SELECT count(*) FROM spine.operators WHERE tenant_id = %s"
                          + (" AND active" if active_only else ""), tenant)

    def collect(self, tenant):
        with _campus_env(tenant):
            return collector.collect_database_run("fictional-attack-1170", taxonomy_release="issue-taxonomy/v0",
                                                  pace_seconds=0.0, roster=ROSTER)

    def test_a_campus_that_is_not_fictional_is_refused_before_any_seat_or_report(self):
        tenant = self.new_campus(synthetic=False)
        with self.assertRaisesRegex(ValueError, "fictional test tenant"):
            self.collect(tenant)
        self.assertEqual(self.seats(tenant, active_only=False), 0)
        self.assertEqual(self.count("SELECT count(*) FROM spine.reports WHERE tenant_id = %s", tenant), 0)

    def test_a_campus_with_no_row_is_refused_before_any_seat(self):
        tenant = str(uuid.uuid4())
        with self.assertRaisesRegex(ValueError, "fictional test tenant"):
            self.collect(tenant)
        self.assertEqual(self.seats(tenant, active_only=False), 0)

    @unittest.expectedFailure
    def test_a_run_leaves_no_active_seat_the_campus_did_not_have(self):
        """OPEN (judge-1170-66fa87b): the seat the collector inserts stays active, with a password in the source.
        EXPECTED_FAILURE: A collector run on a campus that outlives it (approved-host qualification, #577); today's supported run is a disposable fictional database.
        EXPECTED_FAILURE_PATH: tools/ac5_collector.py
        """
        tenant = db_util.TENANT  # the 0001 fictional campus; every seeded seat disabled, as a seat that left is
        self._as(tenant)
        self.conn.execute("UPDATE spine.operators SET active = false WHERE tenant_id = %s", (tenant,))
        self.assertEqual(self.seats(tenant, active_only=True), 0)
        try:
            self.collect(tenant)
        except ValueError:
            pass  # a cure may refuse a campus with no seat
        with _campus_env(tenant), TestClient(api.app, raise_server_exceptions=False) as client:
            login = client.post("/api/console/session/login",
                                json={"handle": SEAT_HANDLE, "password": SEAT_PASSWORD})
            freeze = (client.post("/api/console/send-posture/freeze", json={"reason": "fictional attack 1170"})
                      if login.status_code == 200 else None)
        acted = None if freeze is None else freeze.status_code
        self.assertEqual(self.seats(tenant, active_only=True), 0,
                         f"the run left an active seat; its published password signs in "
                         f"({login.status_code}) and it threw the freeze ({acted})")
        self.assertEqual(login.status_code, 401)

    @unittest.expectedFailure
    def test_a_campus_made_real_between_the_check_and_the_seat_gets_no_seat(self):
        """OPEN (judge-1170-66fa87b): the flag is read on one autocommit statement and the seat written on a later one.
        EXPECTED_FAILURE: A campus whose synthetic flag can change while a collector run is open (the flip 0137 discloses, FOLD-ROLE-1; ruling 209's activation unit, ACT-1).
        EXPECTED_FAILURE_PATH: tools/ac5_collector.py
        """
        tenant = self.new_campus(synthetic=True)
        real_conn = api._conn
        opened, flipped = [], []

        @contextmanager
        def activation_lands_after_the_check():
            # The injected concurrent act: after the collector's flag read, just before its seat insert runs,
            # another session turns this campus real. Only the collector's first connection is wrapped;
            # every later one is the product's own.
            opened.append(1)
            if len(opened) > 1:
                with real_conn() as conn:
                    yield conn
                return
            with real_conn() as conn:
                execute = conn.cursor

                class Cursor:
                    def __init__(self, inner):
                        self.inner = inner

                    def __enter__(self):
                        self.inner.__enter__()
                        return self

                    def __exit__(self, *exc):
                        return self.inner.__exit__(*exc)

                    def execute(self, sql, params=None):
                        if isinstance(sql, str) and "insert into spine.operators" in " ".join(sql.lower().split()):
                            with psycopg.connect(db_util.DSN, autocommit=True) as other:
                                # A cure that holds the campus row until its seat is written makes this wait
                                # out: then the campus could not turn real in between, which is the cure.
                                other.execute("SET lock_timeout = '2s'")
                                other.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
                                try:
                                    other.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s",
                                                  (tenant,))
                                    flipped.append(True)
                                except psycopg.errors.LockNotAvailable:
                                    pass
                        return self.inner.execute(sql, params)

                    def __getattr__(self, name):
                        return getattr(self.inner, name)

                class Conn:
                    def cursor(self, *args, **kwargs):
                        return Cursor(execute(*args, **kwargs))

                    def __getattr__(self, name):
                        return getattr(conn, name)

                yield Conn()

        with patch.object(api, "_conn", activation_lands_after_the_check):
            try:
                self.collect(tenant)
            except ValueError:
                pass  # a cure may refuse here
        if flipped:
            self.assertEqual(self.seats(tenant, active_only=False), 0,
                             "the collector seated an operator on a campus that was real when the seat was written")


if __name__ == "__main__":
    unittest.main()
