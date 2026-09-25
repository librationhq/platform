import sys, psycopg
sys.path.insert(0, "/Users/deepankerseth/Work/.libration-platform-worktrees/jp-7")
from packages.spine.tests import db_util
from packages.spine.tests.test_migrations import GLOBAL_TABLES
print("container", db_util.CONTAINER, "port", db_util.PORT, "migrations", len(db_util.MIGRATIONS))
db_util.start_db()
try:
    with psycopg.connect(db_util.DSN, autocommit=True) as c, c.cursor() as cur:
        cur.execute("SELECT format('%I.%I', n.nspname, c.relname), c.relrowsecurity, c.relforcerowsecurity FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','p') AND n.nspname NOT IN ('pg_catalog','information_schema') AND n.nspname NOT LIKE 'pg\\_%'")
        rows = cur.fetchall()
        rls = {t for t, r, f in rows if r}
        force = {t for t, r, f in rows if f}
        norls = {t for t, r, f in rows if not r}
        print("tables", len(rows), "rls_enabled", len(rls), "force_rls", len(force), "no_rls", len(norls))
        print("no_rls == GLOBAL_TABLES:", norls == GLOBAL_TABLES, "| no_rls - GLOBAL:", sorted(norls - GLOBAL_TABLES), "| GLOBAL - no_rls:", sorted(GLOBAL_TABLES - norls))
        print("rls_enabled but not FORCE:", sorted(rls - force))
        cur.execute("SELECT count(*), count(DISTINCT schemaname||'.'||tablename) FROM pg_policies")
        print("policies, tables_with_policy", cur.fetchone())
        cur.execute("SELECT format('%I.%I', schemaname, tablename) FROM pg_policies")
        pol_tables = {r[0] for r in cur.fetchall()}
        print("rls tables with no policy:", sorted(rls - pol_tables))
        cur.execute("SELECT rolname, rolsuper, rolbypassrls, rolcanlogin FROM pg_roles WHERE rolname IN ('spine_app','postgres','spine_console_reader','spine_console_owner') ORDER BY 1")
        for r in cur.fetchall(): print("role", r)
        cur.execute("SELECT current_user, (SELECT rolsuper FROM pg_roles WHERE rolname=current_user), (SELECT rolbypassrls FROM pg_roles WHERE rolname=current_user)")
        print("test DSN connects as", cur.fetchone())
finally:
    db_util.stop_db()
    print("stopped")
