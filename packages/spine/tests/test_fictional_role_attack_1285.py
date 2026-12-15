"""Attack on #1285: the fictional login reaches past the fictional campus's own database.

The ruling #464 carries asks for "a login role for spine_app on the fictional
campus's own database". `infra/fictional_role.py` reads the tenants of the one
database it is named, then turns on LOGIN for `spine_app`, a role of the whole
cluster. It lets the `postgres` database stand by its name alone ("the stock
empty `postgres` maintenance database") and never reads it, and every role may
connect to `postgres` by PostgreSQL's default grant to PUBLIC.

So a cluster whose `postgres` database holds a campus that is not synthetic,
beside a fictional database, passes the tool's "dedicated fictional cluster"
check, and the login it enables then reads that campus. The test builds that
cluster on the disposable test container: a fictional database cloned from the
migrated template (only the seeded synthetic campus), and a campus marked not
synthetic in `postgres` (fictional values only).

It passes under either cure: the tool refuses that cluster, or `spine_app` can
connect to no database but the one it was enabled for.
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

FICTIONAL_DB = "fictional_campus_attack_1285"
OTHER_TENANT = db_util.TENANT[:-1] + "2"  # a second campus beside the seeded synthetic one
assert OTHER_TENANT != db_util.TENANT


class TheLoginStaysOnTheFictionalCampusDatabase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)

    @classmethod
    def tearDownClass(cls):
        cls.admin.close()

    def _restore(self):
        admin = self.admin
        admin.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        admin.execute("REVOKE spine_console_reader FROM spine_app")
        admin.execute("GRANT spine_console_reader TO spine_app WITH ADMIN FALSE, INHERIT FALSE, SET TRUE")
        admin.execute("GRANT spine_console_reader TO CURRENT_USER")
        admin.execute(sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(
            sql.Identifier(FICTIONAL_DB)))
        with admin.transaction():
            admin.execute("SELECT set_config('app.tenant_id', %s, true)", (OTHER_TENANT,))
            admin.execute("DELETE FROM spine.tenants WHERE tenant_id = %s", (OTHER_TENANT,))

    def test_a_campus_that_is_not_synthetic_in_postgres_is_not_reached_by_the_login(self):
        admin = self.admin
        self.assertEqual(admin.execute("SELECT current_database()").fetchone()[0], "postgres")
        templates = admin.execute(
            "SELECT datname FROM pg_database "
            "WHERE datistemplate AND NOT datallowconn AND starts_with(datname, 'spine_tmpl_')"
        ).fetchall()
        self.assertEqual(len(templates), 1, "the migrated template is the fictional database's source")
        self.addCleanup(self._restore)
        admin.execute(sql.SQL("CREATE DATABASE {} TEMPLATE {}").format(
            sql.Identifier(FICTIONAL_DB), sql.Identifier(templates[0][0])))
        with admin.transaction():
            admin.execute("SELECT set_config('app.tenant_id', %s, true)", (OTHER_TENANT,))
            admin.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'other-campus', 'Other Campus', false)", (OTHER_TENANT,))

        owner = psycopg.connect(make_conninfo(db_util.DSN, dbname=FICTIONAL_DB), autocommit=True)
        self.addCleanup(owner.close)
        # The named database itself is fictional: one tenant, the seeded synthetic campus.
        self.assertEqual(owner.execute(
            "SELECT count(*), bool_and(synthetic) FROM spine.tenants").fetchone(), (1, True))
        try:
            enable_fictional_role(owner, database=FICTIONAL_DB)
        except Refused:
            self.assertFalse(admin.execute(
                "SELECT rolcanlogin FROM pg_roles WHERE rolname = 'spine_app'").fetchone()[0])
            return
        self.assertTrue(admin.execute(
            "SELECT rolcanlogin FROM pg_roles WHERE rolname = 'spine_app'").fetchone()[0])

        password = secrets.token_urlsafe(32)
        verifier = admin.pgconn.encrypt_password(password.encode(), b"spine_app", b"scram-sha-256")
        admin.execute(sql.SQL("ALTER ROLE spine_app PASSWORD {}").format(sql.Literal(verifier.decode())))
        # The login works where it was enabled for.
        with psycopg.connect(make_conninfo(db_util.DSN, dbname=FICTIONAL_DB, user="spine_app",
                                           password=password), autocommit=True) as on_fictional:
            self.assertEqual(on_fictional.execute("SELECT session_user").fetchone()[0], "spine_app")
        if not admin.execute(
                "SELECT has_database_privilege('spine_app', 'postgres', 'CONNECT')").fetchone()[0]:
            return
        with psycopg.connect(make_conninfo(db_util.DSN, user="spine_app", password=password),
                             autocommit=True) as elsewhere:
            self.assertEqual(elsewhere.execute("SELECT current_database()").fetchone()[0], "postgres")
            elsewhere.execute("SELECT set_config('app.tenant_id', %s, false)", (OTHER_TENANT,))
            reached = elsewhere.execute(
                "SELECT count(*) FROM spine.tenants WHERE NOT synthetic").fetchone()[0]
        self.assertEqual(
            reached, 0,
            "the tool enabled the spine_app login on a cluster whose postgres database holds a "
            "campus that is not synthetic, and that login read the campus")


if __name__ == "__main__":
    unittest.main()
