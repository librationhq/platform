"""#907 round one, the attacker's: the shape #902 cured, one module over.

#902: a session is closed, and at once something counts the sessions still
connected; a closed session's backend leaves `pg_stat_activity` only when it
has read the end and exited, so the count is decided by the runner's speed.
`test_db_template`'s class-boundary test has that shape. `db_util.start_db()`
returns as soon as its own admin session (on `template1`) is CLOSED, and the
test then counts every client backend in the cluster, on any database, and
blames "a connection of class A" for whatever it finds. On a loaded runner the
admin session db_util has just closed can still be there.

This witness holds that state open by construction, not by load: every admin
session db_util opens is held by the server for a few seconds after it
closes (a `SELECT pg_sleep` is on its wire ahead of the close, so the server
reads the end only after the statement). Class A leaves nothing behind, and
the class-boundary test still fails, naming class A.

OPEN, not blocking: `test_db_template.py` is not touched by #907, which
neither makes this reachable nor hides it.
"""
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402

#: how long the server keeps each closed admin session (seconds): far longer
#: than the boundary test takes to connect and count.
HELD_S = 5


class ClassBoundaryCount(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()

    @unittest.expectedFailure
    def test_the_boundary_does_not_blame_class_A_for_db_utils_own_closed_session(self):
        """`test_b_NOTHING_of_class_A_SURVIVES_into_class_B` must pass when
        class A left nothing, however long db_util's own closed admin session
        takes to leave. It fails: `1 != 0 : a connection of class A is still
        open`, and the one connection is db_util's.
        EXPECTED_FAILURE: #TBD-db-template-boundary-count, the class-boundary count waits for db_util's own closed sessions to leave (or counts only the class's database) before it blames class A
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_db_template.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/db_util.py
        """
        from packages.spine.tests import test_db_template
        admins, held = set(), []
        real_admin, real_close = db_util._admin, psycopg.Connection.close

        def admin():
            conn = real_admin()
            admins.add(id(conn))
            return conn

        def close(conn):
            if id(conn) in admins and not conn.closed:
                admins.discard(id(conn))
                held.append(conn.info.backend_pid)
                conn.pgconn.send_query(
                    f"SELECT pg_catalog.pg_sleep({HELD_S})".encode())
            return real_close(conn)

        boundary = test_db_template.TemplateDatabase(
            "test_b_NOTHING_of_class_A_SURVIVES_into_class_B")
        result = unittest.TestResult()
        with mock.patch.object(db_util, "_admin", admin), \
                mock.patch.object(psycopg.Connection, "close", close):
            unittest.TestSuite([boundary]).run(result)
        self.assertTrue(held, "the witness held no admin session: it "
                              "proves nothing")
        self.assertEqual(result.testsRun, 1)
        bad = [tb.strip().splitlines()[-1]
               for _, tb in result.failures + result.errors]
        self.assertEqual(
            bad, [],
            f"class A left nothing, yet the boundary test failed with db_util's "
            f"own closed admin session(s) {held} still leaving: {bad}")


if __name__ == "__main__":
    unittest.main()
