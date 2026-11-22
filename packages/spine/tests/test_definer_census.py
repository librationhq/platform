"""No SECURITY DEFINER function of the product is executable by PUBLIC.

#482, decision D2 (2026-11-22, the founder's standing delegation): the Fold's
migration (0142) no longer runs `ALTER DEFAULT PRIVILEGES REVOKE EXECUTE ON
FUNCTIONS FROM PUBLIC` with no schema. That one line took PostgreSQL's
built-in PUBLIC EXECUTE away from every function the applying role would
ever create, in every schema, its temporary schema and the extensions it
installs (measured in stage two; it broke test_console's BELT witness before
that test could reach what it checks). What the line was for is narrower:
a definer function runs with its owner's rights, so one left executable by
PUBLIC lends those rights to every role, the reduced console reader included.
The migration that creates a definer revokes PUBLIC on it by name
(0142 does so for `spine_guard.lock_handoff_tenants`), and this census holds
the rule over the whole applied catalog, so a later migration that forgets
turns CI red instead of widening a role.

The failure modes named before this was written:
  F1. a definer created by any migration keeps PUBLIC EXECUTE (forgotten
      per-function revoke): the census names it;
  F2. the census reads nothing and passes vacuously (a wrong ACL reading, a
      NULL `proacl` taken as "no grants" when it means the built-in
      default): the third test creates a definer in a rolled-back
      transaction and requires the census to name it;
  F3. a global default revoke returns and hides F1 from the census's own
      witness: the second test requires no schema-less function default.
"""

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402


#: Every non-system SECURITY DEFINER function whose effective ACL (the stored
#: one, or the built-in default when `proacl` is NULL) lets PUBLIC execute it.
CENSUS = """
    SELECT p.oid::regprocedure::text
      FROM pg_catalog.pg_proc p
      JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace
     WHERE p.prosecdef
       AND n.nspname NOT IN ('pg_catalog', 'information_schema')
       AND n.nspname NOT LIKE 'pg\\_toast%%'
       AND EXISTS (
           SELECT 1 FROM pg_catalog.aclexplode(coalesce(
               p.proacl, pg_catalog.acldefault('f', p.proowner))) a
            WHERE a.grantee = 0 AND a.privilege_type = 'EXECUTE')
     ORDER BY 1
"""


class DefinerCensus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)

    def test_no_product_definer_is_executable_by_PUBLIC(self):
        self.assertEqual(
            [r[0] for r in self.conn.execute(CENSUS).fetchall()], [],
            "a SECURITY DEFINER function is executable by PUBLIC: the "
            "migration that created it must REVOKE EXECUTE ... FROM PUBLIC "
            "on it by name and grant only the role that needs it")
        # The census is not vacuous on this catalog: the product has a
        # definer, and the census read it and found it closed.
        self.assertIn(
            "spine_guard.lock_handoff_tenants(uuid)",
            [r[0] for r in self.conn.execute(
                "SELECT p.oid::regprocedure::text FROM pg_catalog.pg_proc p "
                "WHERE p.prosecdef").fetchall()])

    def test_no_schema_less_function_default_is_left_by_the_installer(self):
        rows = self.conn.execute(
            "SELECT pg_catalog.pg_get_userbyid(d.defaclrole), "
            "d.defaclacl::text FROM pg_catalog.pg_default_acl d "
            "WHERE d.defaclnamespace = 0 AND d.defaclobjtype = 'f'"
        ).fetchall()
        self.assertEqual(
            rows, [],
            "a global default-privilege entry for functions exists: it "
            "changes PUBLIC EXECUTE on every function the installer will "
            "ever create, in every schema (#482 D2 replaced it with a "
            "revoke on each definer and this census)")

    def test_the_census_names_a_definer_a_migration_left_open(self):
        with self.assertRaises(_RolledBack):
            with self.conn.transaction():
                self.conn.execute(
                    "CREATE FUNCTION spine.census_probe_definer() "
                    "RETURNS integer LANGUAGE sql SECURITY DEFINER "
                    "SET search_path = pg_catalog AS 'SELECT 1'")
                found = [r[0] for r in self.conn.execute(CENSUS).fetchall()]
                self.assertEqual(
                    found, ["spine.census_probe_definer()"],
                    "the census did not see a definer created without a "
                    "PUBLIC revoke: it would pass a forgotten revoke")
                raise _RolledBack
        self.assertIsNone(self.conn.execute(
            "SELECT pg_catalog.to_regprocedure("
            "'spine.census_probe_definer()')").fetchone()[0])


class _RolledBack(Exception):
    """Leaves the probe's transaction so nothing it created survives."""


if __name__ == "__main__":
    unittest.main()
