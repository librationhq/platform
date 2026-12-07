"""Attack on #1285, round 2: a database closed to connections at the run stays within the login's reach.

Round 2 confines `spine_app` by refusing while it holds CONNECT on any other
database with `datallowconn`. A database closed to connections at the moment the
tool runs is skipped by that check and by the dedicated-cluster check before it,
although `spine_app` holds CONNECT on it through PostgreSQL's default grant to
PUBLIC. Once its owner reopens it, the login reads what it holds.

The test follows the activation sheet (PUBLIC's CONNECT revoked on `postgres`
and `template1` first) on the disposable test container: a fictional database
cloned from the migrated template, and a second database, holding a campus
marked not synthetic (fictional values), closed to connections before the run
and reopened after it.

OPEN, not blocking: the reach needs a database that is not fictional on the
cluster the founder runs the tool against, closed to connections at that
moment, and an act by its owner afterwards; nobody has said such a cluster is
supported. It passes under either cure: the tool refuses that cluster and names
the database, or the login cannot read the campus once it is reopened.
"""
import pathlib
import secrets
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg import sql  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from infra.fictional_role import Refused, enable_fictional_role  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

FICTIONAL_DB = "fictional_campus_attack_1285_r2"
CLOSED_DB = "closed_campus_attack_1285_r2"
OTHER_TENANT = db_util.TENANT[:-1] + "3"  # a campus beside the seeded synthetic one
assert OTHER_TENANT != db_util.TENANT


class AClosedDatabaseIsNotLeftWithinTheLoginsReach(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)

    @classmethod
    def tearDownClass(cls):
        cls.admin.close()

    def _restore(self):
        admin = self.admin
        admin.execute("GRANT CONNECT ON DATABASE postgres, template1 TO PUBLIC")
        admin.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        admin.execute("REVOKE spine_console_reader FROM spine_app")
        admin.execute("GRANT spine_console_reader TO spine_app WITH ADMIN FALSE, INHERIT FALSE, SET TRUE")
        admin.execute("GRANT spine_console_reader TO CURRENT_USER")
        for name in (FICTIONAL_DB, CLOSED_DB):
            admin.execute(sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(sql.Identifier(name)))

    @unittest.expectedFailure
    def test_a_campus_in_a_database_closed_at_the_run_is_not_reached_once_it_reopens(self):
        """The login reaches no campus that is not synthetic, in a database closed at the run either.

        EXPECTED_FAILURE: #1452, the fictional login is refused, or holds no CONNECT, on every other database, closed to connections or not, so a campus that is not synthetic in a database closed when the tool runs is not reached once that database reopens
        EXPECTED_FAILURE_PATH: infra/fictional_role.py
        """
        admin = self.admin
        templates = admin.execute(
            "SELECT datname FROM pg_database "
            "WHERE datistemplate AND NOT datallowconn AND starts_with(datname, 'spine_tmpl_')"
        ).fetchall()
        self.assertEqual(len(templates), 1, "the migrated template is both databases' source")
        self.addCleanup(self._restore)
        for name in (FICTIONAL_DB, CLOSED_DB):
            admin.execute(sql.SQL("CREATE DATABASE {} TEMPLATE {}").format(
                sql.Identifier(name), sql.Identifier(templates[0][0])))
        with psycopg.connect(make_conninfo(db_util.DSN, dbname=CLOSED_DB), autocommit=True) as other:
            with other.transaction():
                other.execute("SELECT set_config('app.tenant_id', %s, true)", (OTHER_TENANT,))
                other.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                    "VALUES (%s, 'closed-campus', 'Closed Campus', false)", (OTHER_TENANT,))
        admin.execute(sql.SQL("ALTER DATABASE {} ALLOW_CONNECTIONS false").format(sql.Identifier(CLOSED_DB)))
        # The sheet's first step.
        admin.execute("REVOKE CONNECT ON DATABASE postgres, template1 FROM PUBLIC")
        # Of the databases that are not templates, the closed one is the only other the login could connect to.
        self.assertEqual(admin.execute(
            "SELECT array_agg(datname::text ORDER BY datname) FROM pg_database "
            "WHERE NOT datistemplate AND datname <> %s AND has_database_privilege('spine_app', oid, 'CONNECT')",
            (FICTIONAL_DB,)).fetchone()[0], [CLOSED_DB])

        owner = psycopg.connect(make_conninfo(db_util.DSN, dbname=FICTIONAL_DB), autocommit=True)
        self.addCleanup(owner.close)
        self.assertEqual(owner.execute(
            "SELECT count(*), bool_and(synthetic) FROM spine.tenants").fetchone(), (1, True))
        try:
            enable_fictional_role(owner, database=FICTIONAL_DB)
        except Refused as exc:
            self.assertIn(CLOSED_DB, str(exc))
            self.assertFalse(admin.execute(
                "SELECT rolcanlogin FROM pg_roles WHERE rolname = 'spine_app'").fetchone()[0])
            return

        admin.execute(sql.SQL("ALTER DATABASE {} ALLOW_CONNECTIONS true").format(sql.Identifier(CLOSED_DB)))
        if not admin.execute("SELECT has_database_privilege('spine_app', %s, 'CONNECT')",
                             (CLOSED_DB,)).fetchone()[0]:
            return
        password = secrets.token_urlsafe(32)
        verifier = admin.pgconn.encrypt_password(password.encode(), b"spine_app", b"scram-sha-256")
        admin.execute(sql.SQL("ALTER ROLE spine_app PASSWORD {}").format(sql.Literal(verifier.decode())))
        with psycopg.connect(make_conninfo(db_util.DSN, dbname=CLOSED_DB, user="spine_app", password=password),
                             autocommit=True) as reopened:
            reopened.execute("SELECT set_config('app.tenant_id', %s, false)", (OTHER_TENANT,))
            reached = reopened.execute("SELECT count(*) FROM spine.tenants WHERE NOT synthetic").fetchone()[0]
        self.assertEqual(
            reached, 0,
            "the tool enabled the spine_app login while a database closed to connections held a campus "
            "that is not synthetic, and once that database reopened the login read the campus")


if __name__ == "__main__":
    unittest.main()
