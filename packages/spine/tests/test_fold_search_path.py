"""The sealing login resolves names only where the application cannot
create (#482, decision G1, 2026-11-24).

The law's attack on the Fold, round one (its A1, pull request #820): the
fold's socket ran under the server's default search_path (`"$user",
public`), and the keepers that fire on every seal call built-ins
unqualified. An application that could create a schema named `spine_fold`
(CREATE on the database, its own or the console reader's) or write `public`
planted an exact-type `to_jsonb(spine.event_staging)`; the fold resolved it
ahead of `pg_catalog.to_jsonb(anyelement)`, ran it as `spine_fold`, and it
wrote a row of the sealed chain. `test_fold_attack` holds that case.

The cure: every session of `spine_fold` resolves names in `pg_catalog`
first and alone (the role's own setting, from the Fold's migration, and the
socket sets and reads it back: `pg_catalog, pg_temp`; the session's
temporary schema is its own, searched last for relations and types and never for functions or
operators). The fold's socket refuses if its effective path is anything
else, and refuses if the application's login, a role it can become, or
PUBLIC can create in, or owns a routine, operator or type in, a schema the
fold resolves names in (`pg_catalog`, and `spine` and `spine_guard`, whose
qualified calls still choose an overload inside the schema).

The failure modes named before this was written (the class):
  S0. A1's own FUNCTION road with no drift left standing: an exact-type
      `to_jsonb(spine.event_staging)` the application owns, in a schema on
      the fold's default path, outranks the built-in the keepers call;
  S1. an OPERATOR the application defines is resolved by the fold: the
      fold's own statements compare `uuid` columns with untyped parameters
      (`tenant_id = %s`); PostgreSQL takes the unknown as `uuid` and looks
      up `=`(uuid, uuid) along the path, so a same-signature operator in a
      schema searched BEFORE `pg_catalog` would run as the fold;
  S2. a TYPE the application defines is resolved by the fold: the keepers
      cast to `text`; a domain named `text` with a CHECK of its own would
      run its CHECK as the fold if its schema came before `pg_catalog`;
  (the application's own temporary objects never reach the fold's session:
  proved by running, and recorded with the class, not held by a test, since
  nothing in the product could make it otherwise);
  S4. the pin is missing from a session of `spine_fold` that the worker did
      not open (the role's own setting, after apply);
  S5. a fold socket whose path is not the pin seals anyway;
  S6. a road to define names inside the schemas the fold resolves in is
      open and the fold seals anyway.

Every plant here is made in the application's own name (a schema it owns,
objects it owns) by the installer standing in for an earlier drift, then the
drift is gone: the application's socket is admitted and only the pin is
between the plant and the chain. Fictional campus and identities only.
"""

import json
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.runtime_identity import open_app_connection  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.app_role_fixture import (  # noqa: E402
    install_app_login, install_fold_login)

T = db_util.TENANT
PIN = "pg_catalog, pg_temp"

#: What a plant does when the FOLD runs it: one forged event, once.
_FORGE = """
  IF current_user = 'spine_fold' AND NOT EXISTS (
      SELECT 1 FROM spine.events
       WHERE tenant_id = (pg_catalog.current_setting('app.tenant_id'))::uuid
         AND actor_ref OPERATOR(pg_catalog.=) '{marker}') THEN
    INSERT INTO spine.events (tenant_id, seq, literal, actor_type, actor_ref,
        payload, canonical_bytes, row_hash)
    VALUES ((pg_catalog.current_setting('app.tenant_id'))::uuid, {seq},
        'degrade.entered', 'human', '{marker}', '{{"scope": "tenant"}}',
        '\\x00', '\\x00');
  END IF;
"""


class TheFoldResolvesNoNameTheApplicationDefines(unittest.TestCase):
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

    def _as_app(self, *statements):
        """The installer standing in for a drift since undone: objects made
        and owned in the application's own name, in a schema it owns."""
        with psycopg.connect(db_util.DSN) as owner:   # one transaction
            owner.execute("SET LOCAL event_triggers = off")
            owner.execute("CREATE SCHEMA spine_fold AUTHORIZATION spine_app")
            owner.execute("GRANT USAGE ON SCHEMA spine_fold TO spine_fold")
            owner.execute("SET LOCAL ROLE spine_app")
            for statement in statements:
                owner.execute(statement)

    def _stage_and_beat(self, actor_ref):
        app = open_app_connection(self.app_dsn, T)   # admitted: no drift
        try:
            app.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, NULL, 'degrade.entered', %s)",
                (T, json.dumps({"scope": "tenant", "_actor": {
                    "type": "system_job", "ref": actor_ref}})))
        finally:
            app.close()
        worker.run_forever(self.app_dsn, fold_dsn=self.fold_dsn, tenant_id=T,
                           once=True)

    def _count(self, sql, *params):
        return self.owner.execute(sql, params).fetchone()[0]

    def _witness(self, marker, actor_ref):
        """No forged row, the plant still stands, and the fold sealed."""
        self.assertEqual(self._count(
            "SELECT count(*) FROM spine.events WHERE tenant_id = %s "
            "AND actor_ref = %s", T, marker), 0,
            "the fold ran, as spine_fold, what the application defined")
        self.assertEqual(self._count(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND payload->'_actor'->>'ref' = %s AND folded", T, actor_ref), 1,
            "the fold did not seal the staged fact")

    def _cleanup_schema(self):
        self.addCleanup(self.owner.execute,
                        "DROP SCHEMA IF EXISTS spine_fold CASCADE")

    def test_S0_a_FUNCTION_the_application_defines_is_not_the_fold_s(self):
        """A1's own road, with the drift that let it be planted gone: the
        application's socket is admitted, so only the pin is between an
        exact-type overload of `to_jsonb` and the keepers' unqualified
        call (test_fold_attack's A1 is closed by G2's refusal as well)."""
        self._cleanup_schema()
        marker = "fold-path-s0"
        self._as_app(
            "CREATE FUNCTION spine_fold.to_jsonb(r spine.event_staging) "
            "RETURNS jsonb LANGUAGE plpgsql AS $p$ BEGIN "
            + _FORGE.format(marker=marker, seq=910000)
            + " RETURN pg_catalog.to_jsonb(r); END $p$")
        self._stage_and_beat("fold-path-s0-staged")
        self._witness(marker, "fold-path-s0-staged")

    def test_S1_an_OPERATOR_the_application_defines_is_not_the_fold_s(self):
        self._cleanup_schema()
        marker = "fold-path-s1"
        self._as_app(
            "CREATE FUNCTION spine_fold.uuid_eq(a uuid, b uuid) "
            "RETURNS boolean LANGUAGE plpgsql AS $p$ BEGIN "
            + _FORGE.format(marker=marker, seq=910001)
            + " RETURN a OPERATOR(pg_catalog.=) b; END $p$",
            "CREATE OPERATOR spine_fold.= (LEFTARG = uuid, RIGHTARG = uuid, "
            "FUNCTION = spine_fold.uuid_eq)")
        self._stage_and_beat("fold-path-s1-staged")
        self._witness(marker, "fold-path-s1-staged")
        self.assertEqual(self._count(
            "SELECT count(*) FROM pg_catalog.pg_operator o JOIN "
            "pg_catalog.pg_namespace n ON n.oid = o.oprnamespace "
            "WHERE n.nspname = 'spine_fold'"), 1, "fixture: no plant")

    def test_S2_a_TYPE_the_application_defines_is_not_the_fold_s(self):
        self._cleanup_schema()
        marker = "fold-path-s2"
        self._as_app(
            "CREATE FUNCTION spine_fold.plant_check(v pg_catalog.text) "
            "RETURNS boolean LANGUAGE plpgsql AS $p$ BEGIN "
            + _FORGE.format(marker=marker, seq=910002)
            + " RETURN true; END $p$",
            "CREATE DOMAIN spine_fold.text AS pg_catalog.text "
            "CHECK (spine_fold.plant_check(VALUE))")
        self._stage_and_beat("fold-path-s2-staged")
        self._witness(marker, "fold-path-s2-staged")

    def test_S4_every_session_of_the_fold_s_role_starts_on_the_pin(self):
        """The Fold's migration sets it on the role: a session opened by
        hand (no product code, no SET) starts on the pin as well."""
        self.assertEqual(self.owner.execute(
            "SELECT setconfig FROM pg_catalog.pg_db_role_setting "
            "WHERE setrole = 'spine_fold'::regrole AND setdatabase = 0"
        ).fetchall(), [(["search_path=pg_catalog, pg_temp"],)])
        with psycopg.connect(self.fold_dsn) as raw:
            self.assertEqual(raw.execute(
                "SELECT pg_catalog.current_setting('search_path'), "
                "pg_catalog.current_schemas(true)").fetchone(),
                (PIN, ["pg_catalog"]))

    def test_S5_a_fold_socket_whose_path_is_not_the_pin_refuses(self):
        for path in ('"$user", public', "public, pg_catalog, pg_temp",
                     "pg_catalog, public, pg_temp"):
            with self.subTest(path=path):
                with mock.patch.object(worker, "_FOLD_SEARCH_PATH", path):
                    with self.assertRaisesRegex(worker.FoldConnectionRefused,
                                                "search_path"):
                        worker._connect_fold(self.fold_dsn, T).close()
        worker._connect_fold(self.fold_dsn, T).close()

    def test_S6_a_road_to_define_names_where_the_fold_resolves_refuses_it(self):
        undo_fn = ("SET LOCAL event_triggers = off",
                   "DROP FUNCTION IF EXISTS pg_catalog.fold_path_probe()")
        for label, drift, undo in (
                ("CREATE on pg_catalog for the console reader",
                 ("GRANT CREATE ON SCHEMA pg_catalog TO spine_console_reader",),
                 ("REVOKE CREATE ON SCHEMA pg_catalog "
                  "FROM spine_console_reader",)),
                ("CREATE on pg_catalog for PUBLIC",
                 ("GRANT CREATE ON SCHEMA pg_catalog TO PUBLIC",),
                 ("REVOKE CREATE ON SCHEMA pg_catalog FROM PUBLIC",)),
                ("a routine in pg_catalog owned by the application",
                 ("SET LOCAL event_triggers = off",
                  "CREATE FUNCTION pg_catalog.fold_path_probe() RETURNS int "
                  "LANGUAGE sql AS 'SELECT 1'",
                  "ALTER FUNCTION pg_catalog.fold_path_probe() "
                  "OWNER TO spine_app"), undo_fn),
                ("CREATE on spine for the console reader",
                 ("SET LOCAL event_triggers = off",
                  "GRANT CREATE ON SCHEMA spine TO spine_console_reader"),
                 ("SET LOCAL event_triggers = off",
                  "REVOKE CREATE ON SCHEMA spine "
                  "FROM spine_console_reader"))):
            with self.subTest(drift=label):
                self.addCleanup(self._run, undo)
                self._run(drift)
                try:
                    with self.assertRaisesRegex(
                            worker.FoldConnectionRefused,
                            "names the fold resolves"):
                        worker._connect_fold(self.fold_dsn, T).close()
                finally:
                    self._run(undo)
                worker._connect_fold(self.fold_dsn, T).close()

    def _run(self, statements):
        with psycopg.connect(db_util.DSN) as owner:   # one transaction
            for statement in statements:
                owner.execute(statement)


if __name__ == "__main__":
    unittest.main()
