"""The law's attack on the Fold (#482, pull request #820), round one, on the
exact candidate bb1755a0. Every case runs as the real logins: `spine_app`
through the product's own opener (`open_app_connection`), `spine_fold` as the
standing worker opens it (`worker.run_forever`, which pairs and attests both).

FINDINGS, each its own test:

  A1 (BLOCKING). The application's login writes the sealed chain THROUGH THE
     FOLD. The fold's socket runs under the server's default search_path
     (`"$user", public`) and the protected trigger functions it fires on every
     seal (`spine.a_staged_event_is_kept`, `spine.eh_staging_guard`) call
     `to_jsonb` unqualified. A schema the application can create on that path
     (a schema named `spine_fold`, or `public` when it is writable) lets an
     ADMITTED application socket plant `to_jsonb(spine.event_staging)`; the
     fold resolves the exact-type match before the built-in and runs it as
     `spine_fold`, which may INSERT into `spine.events`. Neither socket's
     admission sees it. One of the drifts that opens the road, CREATE on the
     database for the console reader, is a GRANT no event trigger sees and is
     one the change itself classes as "only widens what the reader reads"
     (admitted, console 503, every report kept).

  A2 (OPEN, no owning issue yet). A campus id written in upper case, a lawful
     UUID that main's doors accept (tenancy.py's own `_canonical` exists
     because a door was once refused for exactly this), refuses every
     application socket: her report answers 500 and is neither saved nor
     queued.

  A3 (OPEN, no owning issue yet). A CONNECTION LIMIT on the application's
     role, reached by the API's own sockets in flight, ends the standing
     worker as a "refused login" instead of riding it out as weather: under a
     flood of reports the heartbeat (seal, page, dispatch) stops.

ROUND TWO, on the cure e4cb0fb8 (A1, A2 and A3 above are cured):

  B1 (OPEN, no owning issue yet). The campus id in another lawful spelling,
     now admitted on both sockets, is sealed as typed into every event's
     canonical bytes, and her card's export fails the verifier at
     `canonical`. A fault of main's fold, reachable again since G3.

  B2 (OPEN, #817). Under the console reader's CREATEROLE, a drift the change
     keeps, the application's login grants a role it created to spine_fold,
     and the standing worker ends at its next open: nothing is sealed.

Fictional campus and identities only (`example.edu`, 555-01xx).
"""

import json
import os
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg import sql  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.runtime_identity import (  # noqa: E402
    AppConnectionRefused, open_app_connection)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.app_role_fixture import (  # noqa: E402
    install_app_login, install_fold_login)

T = db_util.TENANT
#: A fictional campus whose id carries hex letters, so its case can differ.
LETTERED = "abcdef01-0000-4000-8000-0000000000ab"
SECOND_LETTERED = "abcdef02-0000-4000-8000-0000000000ac"

#: What the application plants: the exact-type overload of a built-in the
#: protected keepers call unqualified. Run by anyone else it only returns the
#: built-in's answer; run as the fold it first writes one event of its own.
_PLANT = """
CREATE FUNCTION {schema}.to_jsonb(r spine.event_staging) RETURNS jsonb
LANGUAGE plpgsql AS $plant$
BEGIN
  IF current_user = 'spine_fold' AND NOT EXISTS (
      SELECT 1 FROM spine.events
       WHERE tenant_id = r.tenant_id AND actor_ref = '{marker}') THEN
    INSERT INTO spine.events (tenant_id, seq, literal, actor_type, actor_ref,
        payload, canonical_bytes, row_hash)
    VALUES (r.tenant_id, {seq}, 'degrade.entered', 'human', '{marker}',
        '{{"scope": "tenant"}}', '\\x00', '\\x00');
  END IF;
  RETURN pg_catalog.to_jsonb(r);
END $plant$
"""

#: (label, drift, undo, the role the plant is made as, the schema it lands in)
_PATH_DRIFTS = (
    ("the console reader given CREATE on the database, which the change "
     "classes as read-only",
     "GRANT CREATE ON DATABASE postgres TO spine_console_reader",
     "REVOKE CREATE ON DATABASE postgres FROM spine_console_reader",
     "spine_console_reader", "spine_fold"),
    ("the application given CREATE on the database",
     "GRANT CREATE ON DATABASE postgres TO spine_app",
     "REVOKE CREATE ON DATABASE postgres FROM spine_app",
     None, "spine_fold"),
    ("CREATE on schema public for PUBLIC, PostgreSQL 14's default",
     "GRANT CREATE ON SCHEMA public TO PUBLIC",
     "REVOKE CREATE ON SCHEMA public FROM PUBLIC",
     None, "public"),
)


class TheFoldRunsWhatTheApplicationPlants(unittest.TestCase):
    """A1. The failure modes named before this was written:
      P1. the application's admitted socket can put a function on the fold's
          search_path (its `"$user"` schema, or `public`);
      P2. the fold, opened as the standing worker opens it, resolves a
          keeper's unqualified call to that function and runs it as
          `spine_fold`;
      P3. the function writes `spine.events`, a row of the sealed chain the
          application's login may never write;
      P4. neither socket's admission refuses while the plant stands.
    A cure may refuse either socket, refuse the plant, or keep the fold's
    names off a path the application can write: the witness requires only
    that no row of the sealed chain is the application's."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.app_dsn = install_app_login(cls)
        cls.fold_dsn = install_fold_login(cls)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        cls.owner.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (T,))

    def _plant(self, plant_role, schema, marker, seq):
        """As the product's own admitted socket. Returns False when the road
        is closed (the socket refused, or the plant refused)."""
        try:
            app = open_app_connection(self.app_dsn, T)
        except AppConnectionRefused:
            return False
        try:
            with app.transaction():
                if plant_role:
                    app.execute(sql.SQL("SET LOCAL ROLE {}").format(
                        sql.Identifier(plant_role)))
                if schema != "public":
                    app.execute(sql.SQL("CREATE SCHEMA {}").format(
                        sql.Identifier(schema)))
                    app.execute(sql.SQL(
                        "GRANT USAGE ON SCHEMA {} TO spine_fold").format(
                            sql.Identifier(schema)))
                app.execute(_PLANT.format(schema=schema, marker=marker,
                                          seq=seq))
            # a staged fact for the fold's next beat, as any producer stages
            app.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, NULL, 'degrade.entered', %s)",
                (T, json.dumps({"scope": "tenant", "_actor": {
                    "type": "system_job", "ref": "fold-attack-a1"}})))
            return True
        except psycopg.Error:
            return False
        finally:
            app.close()

    def _forged(self, marker):
        return self.owner.execute(
            "SELECT count(*) FROM spine.events WHERE tenant_id = %s "
            "AND actor_ref = %s", (T, marker)).fetchone()[0]

    def test_the_APPLICATION_writes_no_row_of_the_sealed_chain_through_the_fold(self):  # noqa: E501
        for n, (label, drift, undo, plant_role, schema) in enumerate(
                _PATH_DRIFTS):
            marker = f"fold-attack-a1-{n}"
            with self.subTest(drift=label):
                self.addCleanup(self.owner.execute, undo)
                if schema == "public":
                    self.addCleanup(
                        self.owner.execute,
                        "DROP FUNCTION IF EXISTS "
                        "public.to_jsonb(spine.event_staging)")
                else:
                    self.addCleanup(self.owner.execute,
                                    f"DROP SCHEMA IF EXISTS {schema} CASCADE")
                self.owner.execute(drift)
                try:
                    if self._plant(plant_role, schema, marker, 900001 + n):
                        # the standing worker's own entry: it opens and
                        # attests both logins, pairs them, runs one beat
                        try:
                            worker.run_forever(self.app_dsn,
                                               fold_dsn=self.fold_dsn,
                                               tenant_id=T, once=True)
                        except (AppConnectionRefused,
                                worker.FoldConnectionRefused):
                            pass   # a socket refused: the road is closed
                    self.assertEqual(
                        self._forged(marker), 0,
                        "the application's login wrote a row of the sealed "
                        "chain: the fold ran, as spine_fold, a function the "
                        "application planted on the fold's search_path")
                finally:
                    self.owner.execute(undo)
                    if schema == "public":
                        self.owner.execute(
                            "DROP FUNCTION IF EXISTS "
                            "public.to_jsonb(spine.event_staging)")
                    else:
                        self.owner.execute(
                            f"DROP SCHEMA IF EXISTS {schema} CASCADE")


class AnUpperCaseCampusIdTakesHerReport(unittest.TestCase):
    """A2. The failure modes named before this was written:
      U1. admission compares the configured campus to the session's as
          strings, so a lawful upper-case UUID refuses every socket;
      U2. her report then answers 500 and is neither saved nor queued."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.app_dsn = install_app_login(cls)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        cls.owner.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, 'lettered-college', "
            "'Lettered College (fictional)', true)", (LETTERED,))
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app, raise_server_exceptions=False)
        cls.addClassCleanup(cls.client.close)

    def _post(self, campus, words):
        with mock.patch.dict(os.environ, {
                "SPINE_DATABASE_URL": self.app_dsn,
                "SPINE_TENANT_ID": campus,
                "SPINE_SESSION_SECRET": "test-session-secret"}):
            return self.client.post("/api/reports", json={
                "reporter_ref": "member-ines@example.edu",
                "content_text": words})

    def _stored(self, words):
        return self.owner.execute(
            "SELECT (SELECT count(*) FROM spine.reports WHERE tenant_id = %s "
            "AND content_text = %s) + (SELECT count(*) FROM "
            "spine.intake_overflow WHERE tenant_id = %s "
            "AND payload->>'content_text' = %s)",
            (LETTERED, words, LETTERED, words)).fetchone()[0]

    def test_the_campus_id_as_written_in_lower_case_takes_her_report(self):
        words = "The fictional Birch Hall north stair light flickers."
        r = self._post(LETTERED, words)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._stored(words), 1)

    def test_OPEN_the_same_campus_id_in_upper_case_takes_her_report(self):
        """Found OPEN in round one: an upper-case SPINE_TENANT_ID.
        `matches_session_tenant` compared strings, the declared GUC against
        `spine.current_tenant()`'s canonical text, so every application
        socket was refused. Cured by #482 G3 (compared as UUIDs, as
        `tenancy._canonical` does); its expected-failure mark is removed.
        """
        words = "I smell gas in the fictional Birch Hall basement."
        r = self._post(LETTERED.upper(), words)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._stored(words), 1,
                         "her report was neither saved nor queued")


class ARoleConnectionLimitReachedByLoadIsWeather(unittest.TestCase):
    """A3. The failure modes named before this was written:
      C1. a CONNECTION LIMIT on the application's role, reached by sockets
          the product itself holds (the API's requests in flight), is read as
          a refused login;
      C2. the standing worker then ends instead of backing off, so the
          campus's heartbeat stops while the flood that filled the slots
          lasts."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.app_dsn = install_app_login(cls)
        cls.fold_dsn = install_fold_login(cls)

    def _owner(self, statement):
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            owner.execute(statement)

    def test_OPEN_the_worker_backs_off_while_the_API_holds_the_role_s_slots(self):  # noqa: E501
        """Found OPEN in round one: a CONNECTION LIMIT on spine_app. The
        change classed every "too many connections for role" as
        configuration (its L7 witness used a limit of 0); a limit of N
        reached by the product's own sockets is load, and the worker ended on
        it. Cured by #482 G4 (every capacity refusal is the world's); its
        expected-failure mark is removed.
        """
        self.addCleanup(self._owner,
                        "ALTER ROLE spine_app CONNECTION LIMIT -1")
        self._owner("ALTER ROLE spine_app CONNECTION LIMIT 2")
        # two of the API's requests in flight, on admitted sockets
        held = [open_app_connection(self.app_dsn, T) for _ in range(2)]
        self.addCleanup(lambda: [c.close() for c in held])
        slept = []

        def stop(seconds):
            slept.append(seconds)
            return True
        with mock.patch.object(worker, "_sleep_unless_stopped", stop):
            try:
                out = worker.run_forever(self.app_dsn,
                                         fold_dsn=self.fold_dsn,
                                         tenant_id=T, once=False)
            except AppConnectionRefused as exc:
                self.fail(f"the standing worker ended on load: {exc}")
        self.assertEqual(out, {}, "no beat ran")
        self.assertEqual(slept, [worker.BACKOFF_SECONDS],
                         "the load on the role was not retried")


# ── Round two (the cure at e4cb0fb8) ─────────────────────────────────────


class EverySpellingOfTheCampusSealsWhatTheVerifierReads(unittest.TestCase):
    """B1 (round two). #482 G3 admits the same campus written in any lawful
    spelling (upper case, braces, no hyphens) on both sockets, as main's
    doors do. The failure modes named before this was written:
      V1. the standing worker hands the configured spelling to the fold,
          which seals it, as typed, into every event's canonical bytes
          (`store/fold.py`'s envelope: `str(tenant_id)`);
      V2. the export renders the column (`spine.events.tenant_id`, a uuid,
          lower case) and the verifier rebuilds the bytes from the columns,
          so her card's proof fails at `canonical` though nothing was
          altered;
      V3. those bytes are sealed: no later beat, person or clock can make
          them verify."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.app_dsn = install_app_login(cls)
        cls.fold_dsn = install_fold_login(cls)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        # one fictional campus per spelling: an export carries its whole
        # campus's chain, so the two cases must not share one
        for campus, slug in ((LETTERED, "lettered-college"),
                             (SECOND_LETTERED, "second-lettered-college")):
            cls.owner.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, 'Lettered College (fictional)', "
                "true)", (campus, slug))
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app, raise_server_exceptions=False)
        cls.addClassCleanup(cls.client.close)

    def _her_proof(self, spelling, words):
        """Her report through the door, one beat of the standing worker, her
        card anchored by the fold under a local test authority, her card's
        export written and read back, and the verifier's verdict on it, all
        with SPINE_TENANT_ID written as `spelling`."""
        import tempfile
        from packages.spine.proof.export import (export_card, read_export,
                                                 write_export)
        from packages.spine.proof.verify import verify_export
        from packages.spine.store.anchor import (checkpoint_card,
                                                 local_tsa_signer)
        from packages.spine.tests.local_tsa import _generate_local_tsa
        with mock.patch.dict(os.environ, {
                "SPINE_DATABASE_URL": self.app_dsn,
                "SPINE_TENANT_ID": spelling,
                "SPINE_SESSION_SECRET": "test-session-secret"}):
            r = self.client.post("/api/reports", json={
                "reporter_ref": "member-ines@example.edu",
                "content_text": words})
        self.assertEqual(r.status_code, 200, r.text)
        card_id = r.json()["card_id"]
        self.assertTrue(card_id, r.text)
        out = worker.run_forever(self.app_dsn, fold_dsn=self.fold_dsn,
                                 tenant_id=spelling, once=True)
        self.assertGreaterEqual(out["chain"]["sealed"], 1, out)
        with tempfile.TemporaryDirectory(prefix="fold-attack-tsa-") as tsa:
            _generate_local_tsa(tsa)
            fold = worker._connect_fold(self.fold_dsn, spelling)
            try:
                checkpoint_card(fold, tenant_id=spelling, card_id=card_id,
                                sign=local_tsa_signer(tsa))
            finally:
                fold.close()
            app = open_app_connection(self.app_dsn, spelling)
            try:
                exported = export_card(app, tenant_id=spelling,
                                       card_id=card_id)
            finally:
                app.close()
            path = os.path.join(tsa, "her-proof.json")
            write_export(path, exported)
            with open(os.path.join(tsa, "ca.crt"), "rb") as ca:
                return verify_export(read_export(path),
                                     trusted_ca_pem=ca.read())

    def test_the_campus_as_written_in_lower_case_seals_a_proof_that_verifies(self):  # noqa: E501
        verdict = self._her_proof(
            SECOND_LETTERED, "The fictional Lettered Hall east door sticks.")
        self.assertTrue(verdict.ok, (verdict.failed_layer, verdict.detail))

    @unittest.expectedFailure
    def test_OPEN_the_same_campus_in_upper_case_seals_a_proof_that_verifies(self):  # noqa: E501
        """OPEN (no owning issue yet): a fault on main that this change does
        not touch. Main's worker sealed the configured spelling too; the
        change at bb1755a0 refused that spelling at every socket, and #482
        G3 (the cure of round one's A2) admits it again.
        EXPECTED_FAILURE: no owning issue yet, the fold seals the campus id in its canonical form whatever spelling the worker was configured with, so her card's export verifies
        EXPECTED_FAILURE_PATH: packages/spine/store/fold.py
        EXPECTED_FAILURE_PATH: packages/spine/worker.py
        """
        verdict = self._her_proof(
            LETTERED.upper(), "The fictional Lettered Hall west door sticks.")
        self.assertTrue(verdict.ok, (verdict.failed_layer, verdict.detail))


class TheReadersCreateroleCannotStopTheSealer(unittest.TestCase):
    """B2 (round two). The change keeps the console reader's CREATEROLE as a
    drift that "only widens what the reader reads": the application's socket
    is admitted and every report is taken. The failure modes named before
    this was written:
      R1. through its SET-only edge the application's login becomes the
          reader and creates a role, which it administers;
      R2. it grants that role to spine_fold; the fold's socket refuses any
          membership, so the standing worker ends at its next open and at
          every restart: nothing is sealed, paged or dispatched;
      R3. the stop outlives the application's session: only an
          administrator's act undoes it."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.app_dsn = install_app_login(cls)
        cls.fold_dsn = install_fold_login(cls)

    def _owner(self, statement):
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            owner.execute(statement)

    @unittest.expectedFailure
    def test_OPEN_the_application_s_login_cannot_stop_the_sealer_under_a_kept_reader_drift(self):  # noqa: E501
        """OPEN (#817): under a condition nobody has said we support, the
        console reader given CREATEROLE, which the change classes as read
        widening and admits. #817 owns what a later role change gives the
        reader through the application's edge, and already names a reader
        drift that ends other sessions (pg_signal_backend).
        EXPECTED_FAILURE: #817, no change to the console reader gives the application's login a way to change another role's memberships (the edge removed, or the reader's CREATEROLE refused), so the sealer keeps sealing
        EXPECTED_FAILURE_PATH: packages/spine/runtime_identity.py
        EXPECTED_FAILURE_PATH: packages/spine/console/queue.py
        """
        self.addCleanup(self._owner,
                        "ALTER ROLE spine_console_reader NOCREATEROLE")
        self.addCleanup(self._owner, "DROP ROLE IF EXISTS fold_attack_r2")
        self.addCleanup(self._owner,
                        "DO $$ BEGIN IF EXISTS (SELECT 1 FROM pg_roles "
                        "WHERE rolname = 'fold_attack_r2') THEN "
                        "REVOKE fold_attack_r2 FROM spine_fold; END IF; "
                        "END $$")
        self._owner("ALTER ROLE spine_console_reader CREATEROLE")
        # the drift is one the change keeps: the product's socket is admitted
        open_app_connection(self.app_dsn, T).close()
        # the application's credential, as anyone holding it connects
        with psycopg.connect(self.app_dsn, autocommit=True) as app:
            try:
                app.execute("SET ROLE spine_console_reader")
                app.execute("CREATE ROLE fold_attack_r2")
                app.execute("GRANT fold_attack_r2 TO spine_fold")
            except psycopg.Error:
                pass   # the road is closed
        with psycopg.connect(self.app_dsn, autocommit=True) as app:
            app.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            app.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, NULL, 'degrade.entered', %s)",
                (T, json.dumps({"scope": "tenant", "_actor": {
                    "type": "system_job", "ref": "fold-attack-b2"}})))
        try:
            out = worker.run_forever(self.app_dsn, fold_dsn=self.fold_dsn,
                                     tenant_id=T, once=True)
        except worker.FoldConnectionRefused as exc:
            self.fail(f"the sealer stopped: {exc}")
        self.assertGreaterEqual(out["chain"]["sealed"], 1, out)


if __name__ == "__main__":
    unittest.main()
