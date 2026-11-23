"""A drift in the console reader's catalog stops the console's reads, never
a member's report (#482, decision D4, 2026-11-22).

As first composed, the Fold checked the reduced console reader's exact
catalog inside every application socket's admission. Stage two measured the
cost of that: one harmless extra view granted to the reader, and every new
application socket refused, so a member's report (a gas-worded one
included) answered 500 and was neither saved nor queued. The reader's
catalog is the console's concern. The socket keeps identity, campus and the
narrowed writes; the reader's catalog is checked where the reader is used,
inside both console reads before `SET LOCAL ROLE`, and once at apply (0143).

The failure modes named before this was written:
  F1. a reader drift refuses the report door (the composed behaviour): the
      first witness requires the report to be stored and answered;
  F2. a widened reader is entered anyway once admission stops checking it:
      the second witness requires both console reads to refuse, with the
      cause named, while the drift stands;
  F3. the refusal is an unreadable 500: the second witness requires a 503
      whose body names the reader and the drift;
  F4. the refusal outlives the drift: both reads answer again once the
      extra grant is gone.

Fictional campus and identities only (`example.edu`).
"""

import os
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
import psycopg.sql  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.app_role_fixture import install_app_login  # noqa: E402

T = db_util.TENANT
DRIFT = "console.reader_drift_probe"


class ReaderDriftKeepsIntake(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": install_app_login(cls),
            "SPINE_TENANT_ID": T,
            "SPINE_SESSION_SECRET": "test-session-secret"})
        env.start()
        cls.addClassCleanup(env.stop)
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app, raise_server_exceptions=False)
        cls.addClassCleanup(cls.client.close)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        cls.owner.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (T,))

    def _drift(self):
        """One harmless, additive grant to the reader: a view of a constant.
        Undone at cleanup, so each witness starts from the applied catalog."""
        self.addCleanup(self.owner.execute, f"DROP VIEW IF EXISTS {DRIFT}")
        self.owner.execute(f"CREATE VIEW {DRIFT} AS SELECT 1 AS one")
        self.owner.execute(f"GRANT SELECT ON {DRIFT} TO spine_console_reader")

    def _reports(self, words):
        return self.owner.execute(
            "SELECT count(*) FROM spine.reports WHERE tenant_id = %s "
            "AND content_text = %s", (T, words)).fetchone()[0]

    def _queued(self, words):
        return self.owner.execute(
            "SELECT count(*) FROM spine.intake_overflow WHERE tenant_id = %s "
            "AND payload->>'content_text' = %s", (T, words)).fetchone()[0]

    def test_a_report_is_taken_while_the_reader_has_drifted(self):
        self._drift()
        for words, redirect in (
                ("The fictional Birch Hall east stair light is out.", False),
                ("I smell gas in the fictional Birch Hall basement.", True)):
            with self.subTest(words=words):
                r = self.client.post("/api/reports", json={
                    "reporter_ref": "member-ines@example.edu",
                    "content_text": words})
                self.assertEqual(r.status_code, 200, r.text)
                body = r.json()
                self.assertIn(body["disposition"], ("admitted", "queued"))
                self.assertIs(body["emergency_redirect"], redirect)
                self.assertEqual(
                    self._reports(words) + self._queued(words), 1,
                    "the report was neither saved nor queued")
        posture = self.client.get("/api/intake/safety-posture")
        self.assertEqual(posture.status_code, 200, posture.text)

    def test_both_console_reads_refuse_with_the_cause_named(self):
        card = self.owner.execute(
            "INSERT INTO spine.cards (tenant_id) VALUES (%s) "
            "RETURNING card_id::text", (T,)).fetchone()[0]
        self.assertEqual(self.client.get("/api/console/queue").status_code,
                         200)
        self._drift()
        for path in ("/api/console/queue",
                     f"/api/console/cards/{card}/evidence"):
            with self.subTest(path=path):
                r = self.client.get(path)
                self.assertEqual(r.status_code, 503, r.text)
                detail = r.json()["detail"]
                self.assertEqual(detail["refused"], "console_reader")
                self.assertIn("console reader relation rights drift",
                              detail["cause"])
        self.owner.execute(f"DROP VIEW {DRIFT}")
        for path in ("/api/console/queue",
                     f"/api/console/cards/{card}/evidence"):
            with self.subTest(path=path, drift="undone"):
                self.assertEqual(self.client.get(path).status_code, 200)



#: #482 C1 (stage four, 2026-11-23). Privilege drifts of the READER, each
#: with its undo. Measured by the independent check of stage three (F1):
#: under each, every application socket was refused, because the socket's
#: privileged-membership closure followed the app's SET-only edge to the
#: reader. A web or SMS report then answered 500 and was neither saved nor
#: queued. The reader's posture is the console's concern: refused where the
#: reader is entered and at apply, never at a socket.
PRIVILEGED_READER_DRIFTS = (
    ("CREATEDB", "ALTER ROLE spine_console_reader CREATEDB",
     "ALTER ROLE spine_console_reader NOCREATEDB", "createdb"),
    ("CREATEROLE", "ALTER ROLE spine_console_reader CREATEROLE",
     "ALTER ROLE spine_console_reader NOCREATEROLE", "createrole"),
    ("BYPASSRLS", "ALTER ROLE spine_console_reader BYPASSRLS",
     "ALTER ROLE spine_console_reader NOBYPASSRLS", "bypassrls"),
    ("member of pg_read_all_data",
     "GRANT pg_read_all_data TO spine_console_reader",
     "REVOKE pg_read_all_data FROM spine_console_reader", "membership"),
    ("member of pg_monitor", "GRANT pg_monitor TO spine_console_reader",
     "REVOKE pg_monitor FROM spine_console_reader", "membership"),
)


def _apply_time_reader_check():
    """0143's own apply-time check of the reader, its DO block as written
    in the migration, so the witness runs the bytes that apply runs."""
    source = (pathlib.Path(__file__).resolve().parents[3] / "db"
              / "migrations" / "0143_the_fold_holds_its_own_key.sql"
              ).read_text()
    start = source.index("DO $$", source.index("#482 D4: the console reader"))
    return source[start:source.index("END $$;", start) + len("END $$;")]


class PrivilegedReaderDriftKeepsIntake(unittest.TestCase):
    """C1. The failure modes named before this was written:
      P1. a privileged reader drift refuses every application socket: her
          web and SMS reports are lost (the measured behaviour);
      P2. once the socket stops following the reader edge, a privileged
          reader is entered anyway: both console reads must refuse, 503,
          naming the drifted attribute;
      P3. the apply-time check misses one of these kinds;
      P4. the APPLICATION'S OWN privileged drift stops being refused once
          the closure is narrowed: the socket must still refuse it."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.app_dsn = install_app_login(cls)
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": cls.app_dsn,
            "SPINE_TENANT_ID": T,
            "SPINE_SESSION_SECRET": "test-session-secret"})
        env.start()
        cls.addClassCleanup(env.stop)
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app, raise_server_exceptions=False)
        cls.addClassCleanup(cls.client.close)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        cls.owner.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (T,))
        cls.card = cls.owner.execute(
            "INSERT INTO spine.cards (tenant_id) VALUES (%s) "
            "RETURNING card_id::text", (T,)).fetchone()[0]

    def _stored(self, words):
        return self.owner.execute(
            "SELECT (SELECT count(*) FROM spine.reports WHERE tenant_id = %s "
            "AND content_text = %s) + (SELECT count(*) FROM "
            "spine.intake_overflow WHERE tenant_id = %s "
            "AND payload->>'content_text' = %s)", (T, words, T, words)
        ).fetchone()[0]

    def test_a_privileged_reader_drift_takes_her_reports_and_refuses_the_console(self):  # noqa: E501
        for n, (label, drift, undo, named) in enumerate(
                PRIVILEGED_READER_DRIFTS):
            with self.subTest(drift=label):
                self.addCleanup(self.owner.execute, undo)
                self.owner.execute(drift)
                try:
                    gas = (f"I smell gas in the fictional Birch Hall "
                           f"basement, room {n}.")
                    r = self.client.post("/api/reports", json={
                        "reporter_ref": "member-ines@example.edu",
                        "content_text": gas})
                    self.assertEqual(r.status_code, 200, r.text)
                    self.assertIs(r.json()["emergency_redirect"], True)
                    self.assertEqual(self._stored(gas), 1,
                                     "her report was neither saved nor "
                                     "queued")
                    sms = self.client.post("/webhooks/sms/inbound", json={
                        "from_number": f"+1555010{n}",
                        "body": f"Gas smell in fictional Birch Hall {n}"})
                    self.assertEqual(sms.status_code, 200, sms.text)
                    self.assertIs(sms.json().get("emergency_redirect"), True,
                                  sms.text)
                    posture = self.client.get("/api/intake/safety-posture")
                    self.assertEqual(posture.status_code, 200, posture.text)
                    for path in ("/api/console/queue",
                                 f"/api/console/cards/{self.card}/evidence"):
                        refused = self.client.get(path)
                        self.assertEqual(refused.status_code, 503,
                                         refused.text)
                        detail = refused.json()["detail"]
                        self.assertEqual(detail["refused"], "console_reader")
                        self.assertIn("console reader role posture drift",
                                      detail["cause"])
                        self.assertIn(named, detail["cause"])
                    with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                        with self.owner.transaction():
                            self.owner.execute(_apply_time_reader_check())
                finally:
                    self.owner.execute(undo)
                self.assertEqual(
                    self.client.get("/api/console/queue").status_code, 200)
        self.owner.execute(_apply_time_reader_check())   # clean: passes

    def test_the_application_s_OWN_privileged_drift_still_refuses_its_socket(self):  # noqa: E501
        from packages.spine.runtime_identity import (AppConnectionRefused,
                                                     open_app_connection)
        for label, drift, undo in (
                ("app CREATEDB", "ALTER ROLE spine_app CREATEDB",
                 "ALTER ROLE spine_app NOCREATEDB"),
                ("app BYPASSRLS", "ALTER ROLE spine_app BYPASSRLS",
                 "ALTER ROLE spine_app NOBYPASSRLS"),
                ("app member of pg_monitor", "GRANT pg_monitor TO spine_app",
                 "REVOKE pg_monitor FROM spine_app"),
                ("app member of pg_read_all_data",
                 "GRANT pg_read_all_data TO spine_app "
                 "WITH INHERIT FALSE, SET TRUE",
                 "REVOKE pg_read_all_data FROM spine_app")):
            with self.subTest(drift=label):
                self.addCleanup(self.owner.execute, undo)
                self.owner.execute(drift)
                try:
                    with self.assertRaises(AppConnectionRefused):
                        open_app_connection(self.app_dsn, T).close()
                    # #482 C4 (ii): the safety posture fails toward open
                    # when its socket is refused: elevated, never a 500
                    posture = self.client.get("/api/intake/safety-posture")
                    self.assertEqual(posture.status_code, 200, posture.text)
                    self.assertEqual(posture.json(),
                                     {"elevate_safety_line": True})
                finally:
                    self.owner.execute(undo)
                open_app_connection(self.app_dsn, T).close()


#: #482 E1 (stage five, 2026-11-24). Drifts of the READER that hand the
#: application's login a WRITE, or the means to one, through its SET-only
#: edge (`SET ROLE spine_console_reader`, then `SET ROLE` onward), each with
#: its undo and the role the login would become. Stage four left that edge
#: out of the socket's closure on the premise that the reader is entered only
#: where the product enters it. The independent check of stage four ran the
#: premise and it was false: under `GRANT spine_fold TO
#: spine_console_reader` an ADMITTED application socket ran `SET LOCAL ROLE
#: spine_fold` and marked staged rows folded; with the reader SUPERUSER it
#: read every report. A write the login can reach by SET ROLE is the login's
#: own, so each of these refuses the socket, as the application's own drift
#: does. `spine_console_owner` owns console.queue (a role that can redefine
#: what the seat's queue shows); `pg_maintain` holds MAINTAIN, and so the
#: tenants lock the governed helper exists to ration.
WRITE_REACH_DRIFTS = (
    ("member of spine_fold",
     "GRANT spine_fold TO spine_console_reader",
     "REVOKE spine_fold FROM spine_console_reader", "spine_fold"),
    ("SUPERUSER", "ALTER ROLE spine_console_reader SUPERUSER",
     "ALTER ROLE spine_console_reader NOSUPERUSER",
     "spine_console_reader"),
    ("member of spine_protected_owner",
     "GRANT spine_protected_owner TO spine_console_reader",
     "REVOKE spine_protected_owner FROM spine_console_reader",
     "spine_protected_owner"),
    ("member of spine_handoff_lock",
     "GRANT spine_handoff_lock TO spine_console_reader",
     "REVOKE spine_handoff_lock FROM spine_console_reader",
     "spine_handoff_lock"),
    ("member of pg_write_all_data",
     "GRANT pg_write_all_data TO spine_console_reader",
     "REVOKE pg_write_all_data FROM spine_console_reader",
     "pg_write_all_data"),
    ("member of pg_execute_server_program",
     "GRANT pg_execute_server_program TO spine_console_reader",
     "REVOKE pg_execute_server_program FROM spine_console_reader",
     "pg_execute_server_program"),
    ("member of pg_maintain",
     "GRANT pg_maintain TO spine_console_reader",
     "REVOKE pg_maintain FROM spine_console_reader", "pg_maintain"),
    ("member of spine_console_owner",
     "GRANT spine_console_owner TO spine_console_reader",
     "REVOKE spine_console_owner FROM spine_console_reader",
     "spine_console_owner"),
)


class WriteReachedThroughTheReaderRefusesTheSocket(unittest.TestCase):
    """E1. The failure modes named before this was written:
      W1. a write reached through the reader is admitted: the socket can
          SET ROLE to the fold and unseal what it staged (measured);
      W2. the cure refuses only the reader's own attributes and misses a
          role reached THROUGH it (spine_fold, the protected owner, the lock
          owner, a predefined role that writes or executes);
      W3. the refusal is not the application's own-drift path: the safety
          posture must answer 200 with the line elevated;
      W4. the refusal outlives the drift: the socket is admitted once it is
          undone.
    The read-only drifts stay where stage four put them
    (`PrivilegedReaderDriftKeepsIntake`: every report kept)."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.app_dsn = install_app_login(cls)
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": cls.app_dsn,
            "SPINE_TENANT_ID": T,
            "SPINE_SESSION_SECRET": "test-session-secret"})
        env.start()
        cls.addClassCleanup(env.stop)
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app, raise_server_exceptions=False)
        cls.addClassCleanup(cls.client.close)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        cls.owner.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (T,))

    def _unfolded(self):
        return self.owner.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND NOT folded", (T,)).fetchone()[0]

    def _unseal_through(self, via):
        """The check's attack, on the only socket the product opens (an
        admitted one), rolled back whatever happens."""
        from packages.spine.runtime_identity import open_app_connection
        conn = open_app_connection(self.app_dsn, T)
        try:
            with conn.transaction(force_rollback=True):
                conn.execute(psycopg.sql.SQL("SET LOCAL ROLE {}").format(
                    psycopg.sql.Identifier(via)))
                conn.execute("UPDATE spine.event_staging SET folded = true "
                             "WHERE tenant_id = %s AND NOT folded", (T,))
        finally:
            conn.close()

    def test_a_write_reached_through_the_reader_refuses_the_socket(self):
        from packages.spine.runtime_identity import (AppConnectionRefused,
                                                     open_app_connection)
        r = self.client.post("/api/reports", json={
            "reporter_ref": "member-ines@example.edu",
            "content_text": "The fictional Birch Hall west door sticks."})
        self.assertEqual(r.status_code, 200, r.text)
        unfolded = self._unfolded()
        self.assertGreater(unfolded, 0, "fixture: nothing is staged")
        for label, drift, undo, via in WRITE_REACH_DRIFTS:
            with self.subTest(drift=label):
                self.addCleanup(self.owner.execute, undo)
                self.owner.execute(drift)
                try:
                    # the drift is live: the login can now become `via`
                    self.assertIs(self.owner.execute(
                        "SELECT pg_catalog.pg_has_role('spine_app', %s, "
                        "'SET')", (via,)).fetchone()[0], True)
                    with self.assertRaises(AppConnectionRefused):
                        open_app_connection(self.app_dsn, T).close()
                    if via in ("spine_fold", "spine_console_reader"):
                        with self.assertRaises(AppConnectionRefused):
                            self._unseal_through(via)
                        self.assertEqual(self._unfolded(), unfolded,
                                         "a staged fact was marked folded")
                    posture = self.client.get("/api/intake/safety-posture")
                    self.assertEqual(posture.status_code, 200, posture.text)
                    self.assertEqual(posture.json(),
                                     {"elevate_safety_line": True})
                    # and the migration's apply refuses the same reader
                    with self.assertRaises(
                            psycopg.errors.InsufficientPrivilege):
                        with self.owner.transaction():
                            self.owner.execute(_apply_time_reader_check())
                finally:
                    self.owner.execute(undo)
                open_app_connection(self.app_dsn, T).close()

    def test_a_road_to_define_names_on_another_role_s_path_refuses_the_socket(self):  # noqa: E501
        """#482 G2 (stage six, 2026-11-24). ~~CREATE on the database only
        widens what the reader reads~~ (stage five's account): it is a WRITE
        road. With it the login can create a schema named after another
        login (`spine_fold`, or the installer's own) and put there a
        function or operator that the other role's session resolves ahead of
        the built-in, on a default `"$user", public` path; CREATE on
        `public` for PUBLIC opens the same road through `public`. Since G1
        the fold resolves names in `pg_catalog` alone, but the installer's
        and an administrator's sessions do not: each of these refuses the
        application's socket, as its own drift does."""
        from packages.spine.runtime_identity import (AppConnectionRefused,
                                                     open_app_connection)
        for label, drift, undo in (
                ("the console reader given CREATE on the database",
                 "GRANT CREATE ON DATABASE postgres TO spine_console_reader",
                 "REVOKE CREATE ON DATABASE postgres "
                 "FROM spine_console_reader"),
                ("the application given CREATE on the database",
                 "GRANT CREATE ON DATABASE postgres TO spine_app",
                 "REVOKE CREATE ON DATABASE postgres FROM spine_app"),
                ("CREATE on schema public for PUBLIC",
                 "GRANT CREATE ON SCHEMA public TO PUBLIC",
                 "REVOKE CREATE ON SCHEMA public FROM PUBLIC")):
            with self.subTest(drift=label):
                self.addCleanup(self.owner.execute, undo)
                self.owner.execute(drift)
                try:
                    with self.assertRaises(AppConnectionRefused):
                        open_app_connection(self.app_dsn, T).close()
                    posture = self.client.get("/api/intake/safety-posture")
                    self.assertEqual(posture.json(),
                                     {"elevate_safety_line": True})
                finally:
                    self.owner.execute(undo)
                open_app_connection(self.app_dsn, T).close()


if __name__ == "__main__":
    unittest.main()
