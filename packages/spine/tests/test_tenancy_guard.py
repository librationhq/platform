# THE SILENT ZERO A FORGOTTEN TENANT CONTEXT PRODUCES.
#
# Every tenant-scoped table is FORCE-RLS'd on `tenant_id =
# spine.current_tenant()`, which is NULL when `app.tenant_id` is unset —
# so a real app role's query returns EMPTY. **A superuser bypasses RLS
# entirely, so this whole suite is blind to it**, which is how the hole
# reached three modules unnoticed. Measured live below as a genuine
# NOSUPERUSER role, because that is the only honest witness.
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tenancy import assert_session_tenant  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000002"
NOW = datetime(2026, 8, 4, 12, 0, tzinfo=timezone.utc)

#: The READ paths that compute a SET from a tenant-scoped table — the
#: shape where zero rows is mistaken for "nothing to do" instead of
#: becoming a typed refusal. A single-row lookup is NOT in this class:
#: it raises and the caller is told.
GUARDED = ("packages/spine/criteria/expand.py",
           "packages/spine/criteria/people.py",
           "packages/spine/assign/store.py")


class TenancyGuard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def test_AN_UNSET_CONTEXT_REFUSES_AND_A_MATCHING_ONE_PASSES(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            assert_session_tenant(cur, T1)          # the lawful side
            with self.assertRaises(ValueError):     # a DIFFERENT campus
                assert_session_tenant(cur, T2)
            # **NO CONTEXT AT ALL — AND THE MESSAGE IS THE POINT.**
            # Sabotaging the unset-branch away left this green, because
            # the mismatch check subsumes it (`str(None) != tenant_id`).
            # An unwitnessed branch is decoration a later hand deletes,
            # so what is asserted is the thing the branch actually
            # provides: a refusal that names the GUC an operator has to
            # set, instead of one that says the session's tenant is
            # "None".
            cur.execute("SELECT set_config('app.tenant_id', '', false)")
            with self.assertRaises(ValueError) as caught:
                assert_session_tenant(cur, T1)
            self.assertIn("app.tenant_id", str(caught.exception),
                          "the no-context refusal does not name the "
                          "setting that is missing, so an operator reads "
                          "a message about a tenant called None")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_THE_HOLE_IS_REAL_FOR_A_ROLE_THAT_IS_NOT_A_SUPERUSER(self):
        """**The measurement this suite structurally cannot make from
        its own connection.** Without it, "RLS returns nothing when the
        GUC is unset" is a claim I reasoned about and did not run."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,'member-guard-1','space-guard',"
                "'residence',%s,'sis.housing',%s,%s) ON CONFLICT DO NOTHING",
                (T1, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW))
            cur.execute("DROP ROLE IF EXISTS probe_engine_role")
            cur.execute("CREATE ROLE probe_engine_role LOGIN PASSWORD 'p' "
                        "NOSUPERUSER NOBYPASSRLS")
            cur.execute("GRANT USAGE ON SCHEMA spine TO probe_engine_role")
            cur.execute("GRANT SELECT ON spine.memberships TO probe_engine_role")
        q = ("SELECT count(*) FROM spine.memberships WHERE tenant_id = %s "
             "AND entity_ref = 'space-guard' AND superseded_at IS NULL")
        dsn = db_util.DSN.replace("postgres:test@", "probe_engine_role:p@")
        try:
            with psycopg.connect(dsn, autocommit=True) as probe:
                with probe.cursor() as cur:
                    cur.execute("SELECT rolsuper FROM pg_roles WHERE "
                                "rolname = current_user")
                    self.assertFalse(cur.fetchone()[0],
                                     "the probe is privileged, so it "
                                     "cannot see what RLS does")
                    cur.execute(q, (T1,))
                    self.assertEqual(
                        cur.fetchone()[0], 0,
                        "RLS did not empty the read — this witness is "
                        "not measuring the hole it claims to")
                with probe.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, "
                                "false)", (T1,))
                    cur.execute(q, (T1,))
                    self.assertEqual(cur.fetchone()[0], 1,
                                     "the row is not readable even WITH a "
                                     "context, so the zero above proves "
                                     "nothing about the GUC")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("REVOKE ALL ON spine.memberships FROM "
                            "probe_engine_role")
                cur.execute("REVOKE USAGE ON SCHEMA spine FROM "
                            "probe_engine_role")
                cur.execute("DROP ROLE IF EXISTS probe_engine_role")

    def test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD(self):
        """**ONE REFEREE FOR ALL COPIES OF A LAW.** `expand.py` carried
        this check inline; the sibling in `people.py` was never swept
        and `assign/store.py` had the same hole a third time. Asserted
        against each module's SOURCE so a fourth copy — or a deletion —
        is visible."""
        repo = pathlib.Path(__file__).resolve().parents[3]
        for rel in GUARDED:
            src = (repo / rel).read_text()
            with self.subTest(module=rel):
                self.assertIn("assert_session_tenant(cur, tenant_id)", src,
                              f"{rel} computes a set from a tenant-scoped "
                              "table without asserting the session can see "
                              "that tenant — zero rows would read as "
                              "'nothing to do'")
                self.assertNotIn(
                    'cur.execute("SELECT spine.current_tenant()")', src,
                    f"{rel} carries its OWN copy of the check instead of "
                    "calling the one guard")


if __name__ == "__main__":
    unittest.main()
