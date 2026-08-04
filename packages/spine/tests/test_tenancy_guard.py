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

from packages.spine.tenancy import (  # noqa: E402
    _canonical, assert_session_tenant)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000002"
NOW = datetime(2026, 8, 4, 12, 0, tzinfo=timezone.utc)

#: **EXEMPT, EACH WITH ITS REASON.** Everything else in the package that
#: computes a SET from a tenant-scoped table must call the one guard.
#: The previous version of this witness was a THREE-ELEMENT LITERAL LIST
#: of the modules I had already fixed — so a fourth reader was invisible
#: by construction, and a door found one: `triage/order.py` carried its
#: own private copy of the law and emitted the exact message
#: (`the session context is None`) this guard exists to replace.
#: **DERIVE, NEVER ENUMERATE** — the list below is the exemptions, not
#: the subjects.
EXEMPT = {
    # MEASURED, not guessed: these are the modules the sweep below
    # actually finds and that do NOT call the guard. Each needs a
    # reason, and the reason has to be true.
    #
    # `_connect` sets the GUC and says why — but `drain_tick(conn, …)`
    # is public and takes any connection. A REAL residual, docketed in
    # fix_plan.md rather than waved through here.
    "packages/spine/intake/worker.py":
        "connect-time context; the public drain_tick(conn) residual is docketed",
    # Reads `graph.*` DEFINER views, not `spine` base tables, and
    # refuses when no release is in force.
    "packages/spine/route/resolve.py":
        "reads graph.* views and raises when no release is in force",
    # `head_seq, head_hash = cur.fetchone()` raises TypeError on None —
    # loud BY ACCIDENT, not by design. Docketed.
    "packages/spine/store/fold.py":
        "loud by accident (unpacking None), not by design; docketed",
}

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

    def test_A_NON_CANONICAL_UUID_IS_THE_SAME_TENANT(self):
        """A door passed an UPPER-CASE uuid and got a SPURIOUS refusal
        while PostgreSQL matched the row fine. **A guard that indicts a
        lawful call is a guard that gets loosened.**

        Two of my fixtures for this failed to reach the condition: the
        first because nothing ever passed a non-canonical id, and the
        second because **`T1.upper()` is a NO-OP — that uuid has no hex
        letters.** So the property is witnessed where it lives, on a
        value that actually differs by case."""
        upper = "0000ABCD-0000-4000-8000-00000000000F"
        self.assertNotEqual(upper, upper.lower(),
                            "the probe value does not differ by case, so "
                            "this witness cannot reach its condition")
        self.assertEqual(_canonical(upper), _canonical(upper.lower()))
        # …and a genuinely different tenant is still different, or
        # "everything is equal" would pass this.
        self.assertNotEqual(_canonical(T1), _canonical(T2))
        # …and a value that is not a uuid at all still compares, rather
        # than raising inside the guard.
        self.assertEqual(_canonical("not-a-uuid"), "not-a-uuid")
        # **AND THE GUARD ITSELF, NOT JUST THE HELPER.** Sabotaging the
        # caller back to a string compare survived a witness that only
        # exercised `_canonical` — **a witness of a helper is not a
        # witness of its use.** `spine.current_tenant()` only CASTS the
        # setting, so no tenant row is needed to reach the condition:
        # the session claims the lower-case form, the caller passes the
        # upper-case one, and they are the same tenant.
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (upper.lower(),))
            try:
                assert_session_tenant(cur, upper)
            finally:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))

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
        """**DERIVED OVER THE PACKAGE, NOT OVER A LIST I MAINTAIN.**

        The first version of this witness looped over three module paths
        — the three I had already fixed — so a fourth reader was
        invisible by construction. A door found `triage/order.py`
        carrying its own copy of the law, emitting the exact message
        this guard replaced. **The ledger recorded "exactly three such
        readers exist" and that was false.**

        The subjects are found now: any module that both computes a SET
        (`fetchall`) and filters on `tenant_id` must call the guard, or
        be EXEMPT with a written reason. A new one is caught the day it
        lands."""
        repo = pathlib.Path(__file__).resolve().parents[3]
        pkg = repo / "packages" / "spine"
        offenders = []
        subjects = 0
        for f in sorted(pkg.rglob("*.py")):
            rel = str(f.relative_to(repo))
            if "/tests/" in rel or rel.endswith("tenancy.py"):
                continue
            src = f.read_text()
            if "fetchall()" not in src or "tenant_id = %s" not in src:
                continue
            subjects += 1
            if rel in EXEMPT:
                continue
            if "assert_session_tenant(cur, tenant_id)" not in src:
                offenders.append(rel)
        # ANCHORS: the sweep must find subjects, and must find some it
        # does NOT exempt — otherwise "no offenders" is equally true of
        # a sweep that matches nothing or exempts everything.
        self.assertGreater(subjects, 0, "the sweep found no subject at "
                                        "all, so it is measuring nothing")
        self.assertGreater(subjects - len(EXEMPT), 0,
                           "every subject is exempt, so this witness "
                           "cannot fail")
        self.assertEqual(
            [], offenders,
            f"{offenders} compute a set from a tenant-scoped table "
            "without asserting the session can see that tenant — with "
            "the GUC unset RLS returns EMPTY and the caller reads it as "
            "'nothing to do'. Call the guard, or add an EXEMPT entry "
            "with the reason it is safe")

    def test_NO_MODULE_KEEPS_A_PRIVATE_COPY_OF_THE_LAW(self):
        """`triage/order.py` read the GUC itself and compared it by hand.
        One referee for all copies of a law.

        **ASKED OF THE CODE, NOT THE PROSE** — the first version scanned
        raw text and indicted two modules for EXPLAINING the guard in
        their comments. That is the third time this exact false positive
        has appeared (L6's `GRANT`, expand.py's `spine.*`), so it is
        written down here as a shape: a law about what code DOES must be
        asked of the AST, with docstrings subtracted and comments never
        entering it at all."""
        import ast as _ast
        repo = pathlib.Path(__file__).resolve().parents[3]
        private = []
        for f in sorted((repo / "packages" / "spine").rglob("*.py")):
            rel = str(f.relative_to(repo))
            if "/tests/" in rel or rel.endswith("tenancy.py"):
                continue
            tree = _ast.parse(f.read_text())
            docs = {_ast.get_docstring(n, clean=False) for n in _ast.walk(tree)
                    if isinstance(n, (_ast.Module, _ast.ClassDef,
                                      _ast.FunctionDef, _ast.AsyncFunctionDef))}
            sql = [n.value for n in _ast.walk(tree)
                   if isinstance(n, _ast.Constant)
                   and isinstance(n.value, str) and n.value not in docs]
            if any("current_setting('app.tenant_id'" in q
                   or "spine.current_tenant()" in q for q in sql):
                private.append(rel)
        self.assertEqual([], private,
                         f"{private} read the tenant context directly "
                         "instead of calling the one guard")


if __name__ == "__main__":
    unittest.main()
