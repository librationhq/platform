"""A drift in the handoff's table-lock helper stops the governed handoff,
never a member's report (#482, decision C2, 2026-11-23).

Stage three checked the helper's and its owner's posture
(`spine_guard.lock_handoff_tenants`, owned by `spine_handoff_lock`) inside
every application socket's admission. The independent check measured what
that cost (its F2, case B): `ALTER ROLE spine_handoff_lock INHERIT`, a drift
that grants nothing (the role is a member of no role) and fires no event
trigger, refused every application socket. A web report with gas words
answered 500 and was neither saved nor queued; the SMS reporter got no
reply; the safety posture and the console answered 500; the worker exited.

The helper is the governed handoff's component. Its posture is checked
where the helper is used (before each handoff transaction takes the lock,
and at the handoff organ's entry on every beat) and at apply (0143 runs
`spine_guard.assert_protected_catalog`, which the DDL guard repeats).

The failure modes named before this was written:
  H1. a helper drift refuses the report door, the SMS door, the posture and
      the console (the measured behaviour): the first witness requires each
      to answer;
  H2. once admission stops checking it, a drifted helper is used anyway:
      the beat's handoff organ must refuse, by name, on every beat, and the
      console's handoff act must refuse with its cause named;
  H3. the refusal is quiet: the beat's own log line must name it;
  H4. one organ's refusal stops the beat: the chain must still seal and the
      beat's mark must still move;
  H5. the refusal outlives the drift: the organ runs again once undone;
  H6. (#482 E4 ii) a pin of the helper ITSELF has no witness: its body
      replaced, its owner changed and its search_path changed are drifts
      here too, so each pin at the use site can fail a test.

Every beat here runs on an admitted application socket and the fold's own
login, as the standing worker does. Fictional campus and identities only.
"""

import os
import pathlib
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.app_role_fixture import (  # noqa: E402
    install_app_login, install_fold_login)

T = db_util.TENANT
SEAT, PW = "dean-rivera", "meridian-sandbox"   # 0092's fictional seat

#: Drifts of the helper's owner or of the helper's own ACL, each with its
#: undo. None grants the application anything. The last needs the DDL guard
#: suspended (a bad restore, administrator-only), as the guard refuses it.
DRIFTS = (
    ("owner INHERIT", ("ALTER ROLE spine_handoff_lock INHERIT",),
     ("ALTER ROLE spine_handoff_lock NOINHERIT",)),
    ("owner LOGIN", ("ALTER ROLE spine_handoff_lock LOGIN",),
     ("ALTER ROLE spine_handoff_lock NOLOGIN",)),
    ("owner CREATEDB", ("ALTER ROLE spine_handoff_lock CREATEDB",),
     ("ALTER ROLE spine_handoff_lock NOCREATEDB",)),
    ("helper EXECUTE to PUBLIC",
     ("SET LOCAL event_triggers = off",
      "GRANT EXECUTE ON FUNCTION spine_guard.lock_handoff_tenants(uuid) "
      "TO PUBLIC"),
     ("SET LOCAL event_triggers = off",
      "REVOKE EXECUTE ON FUNCTION spine_guard.lock_handoff_tenants(uuid) "
      "FROM PUBLIC")),
    # #482 E4 (ii), 2026-11-24: the helper ITSELF changed, with the guard
    # off. The independent check of stage four made the use site's pins of
    # these always true (its mutant M16 for the body) and no test went red.
    # The body's drift is built from the live definition in setUpClass.
    ("helper owner changed",
     ("SET LOCAL event_triggers = off",
      "ALTER FUNCTION spine_guard.lock_handoff_tenants(uuid) "
      "OWNER TO CURRENT_USER"),
     ("SET LOCAL event_triggers = off",
      "ALTER FUNCTION spine_guard.lock_handoff_tenants(uuid) "
      "OWNER TO spine_handoff_lock")),
    ("helper search_path changed",
     ("SET LOCAL event_triggers = off",
      "ALTER FUNCTION spine_guard.lock_handoff_tenants(uuid) "
      "SET search_path = public, pg_temp"),
     ("SET LOCAL event_triggers = off",
      "ALTER FUNCTION spine_guard.lock_handoff_tenants(uuid) "
      "SET search_path = pg_catalog, pg_temp")),
)


def _body_drift(owner):
    """The helper's body replaced, with the guard off: its audited source
    with one added comment line, so it still behaves and only its source
    differs from the pin. The undo restores the live definition read here."""
    source = owner.execute(
        "SELECT pg_catalog.pg_get_functiondef("
        "'spine_guard.lock_handoff_tenants(uuid)'::regprocedure)"
    ).fetchone()[0]
    marker = "BEGIN\n"
    if source.count(marker) < 1:
        raise AssertionError("fixture: the helper's body has no BEGIN line")
    drifted = source.replace(
        marker, marker + "    -- fictional drift: not the audited source\n", 1)
    return ("helper body replaced",
            ("SET LOCAL event_triggers = off", drifted),
            ("SET LOCAL event_triggers = off", source))


class HandoffLockDriftKeepsIntake(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.app_dsn = install_app_login(cls)
        cls.fold_dsn = install_fold_login(cls)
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
        cls.drifts = DRIFTS + (_body_drift(cls.owner),)

    def _run(self, statements):
        with psycopg.connect(db_util.DSN) as owner:   # one transaction
            for statement in statements:
                owner.execute(statement)

    def _stored(self, words):
        return self.owner.execute(
            "SELECT (SELECT count(*) FROM spine.reports WHERE tenant_id = %s "
            "AND content_text = %s) + (SELECT count(*) FROM "
            "spine.intake_overflow WHERE tenant_id = %s "
            "AND payload->>'content_text' = %s)", (T, words, T, words)
        ).fetchone()[0]

    def _beat(self):
        """One beat on the worker's own pair: an admitted app socket and the
        fold's login, verified to share one database. Returns the beat's
        report and the worker's log lines."""
        from packages.spine import worker
        from packages.spine.runtime_identity import open_app_connection
        app = open_app_connection(self.app_dsn, T)
        fold = worker._connect_fold(self.fold_dsn, T)
        try:
            worker._verify_connection_pair(app, fold)
            with self.assertLogs(worker.log, "INFO") as logs:
                out = worker.beat(app, fold_conn=fold, tenant_id=T)
                worker._log_beat(out)
        finally:
            app.close()
            fold.close()
        return out, "\n".join(logs.output)

    def _last_beat(self):
        return self.owner.execute(
            "SELECT last_beat_at FROM spine.tenants WHERE tenant_id = %s",
            (T,)).fetchone()[0]

    def test_a_helper_drift_takes_her_reports_and_refuses_only_the_handoff(self):  # noqa: E501
        for n, (label, drift, undo) in enumerate(self.drifts):
            with self.subTest(drift=label):
                self.addCleanup(self._run, undo)
                self._run(drift)
                try:
                    gas = (f"I smell gas in the fictional Alder Hall "
                           f"stairwell, landing {n}.")
                    r = self.client.post("/api/reports", json={
                        "reporter_ref": "member-noor@example.edu",
                        "content_text": gas})
                    self.assertEqual(r.status_code, 200, r.text)
                    self.assertIs(r.json()["emergency_redirect"], True)
                    self.assertEqual(self._stored(gas), 1,
                                     "her report was neither saved nor "
                                     "queued")
                    sms = self.client.post("/webhooks/sms/inbound", json={
                        "from_number": f"+1555011{n}",
                        "body": f"Gas smell in fictional Alder Hall {n}"})
                    self.assertEqual(sms.status_code, 200, sms.text)
                    self.assertIs(sms.json().get("emergency_redirect"), True)
                    self.assertEqual(self.client.get(
                        "/api/intake/safety-posture").status_code, 200)
                    self.assertEqual(self.client.get(
                        "/api/console/queue").status_code, 200)

                    before = self._last_beat()
                    out, logged = self._beat()
                    refusal = out["errors"].get("emergency_handoff", "")
                    self.assertIn("handoff lock helper", refusal, out)
                    self.assertEqual(set(out["errors"]),
                                     {"emergency_handoff"}, out["errors"])
                    self.assertGreaterEqual(out["chain"]["sealed"], 1, out)
                    self.assertNotEqual(self._last_beat(), before,
                                        "the beat's mark did not move")
                    self.assertIn("emergency_handoff", logged)
                    self.assertIn("handoff lock helper", logged)

                    # the console's handoff act refuses at the use site,
                    # with its cause named (a claim, before any lookup)
                    self.client.cookies.clear()
                    login = self.client.post(
                        "/api/console/session/login",
                        json={"handle": SEAT, "password": PW})
                    self.assertEqual(login.status_code, 200, login.text)
                    claim = self.client.post(
                        f"/api/console/emergency-handoffs/{uuid.uuid4()}"
                        "/claim", json={"request_id": str(uuid.uuid4()),
                                        "reason": "Fictional: the desk."})
                    self.client.cookies.clear()
                    self.assertEqual(claim.status_code, 409, claim.text)
                    self.assertEqual(claim.json()["detail"]["code"],
                                     "store_refused")
                    self.assertIn("handoff lock helper",
                                  claim.json()["detail"]["message"])

                    # and at apply: the catalog guard 0143 runs refuses it
                    with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                        with self.owner.transaction():
                            self.owner.execute(
                                "SELECT spine_guard.assert_protected_catalog()")
                finally:
                    self._run(undo)
                out, _ = self._beat()
                self.assertNotIn("emergency_handoff", out["errors"], out)


if __name__ == "__main__":
    unittest.main()
