# Door 4658 scratch: my own catalogue queries at 0126 and at 0127, in worker
# 4658's own container; cross-checked against the test file's own two census
# queries. Run with cwd = WT and SPINE_TEST_WORKER=4658. Removes its container
# with -v at the end (db_util.stop_db).
import ast
import os
import pathlib
import sys

WT = pathlib.Path.cwd()
assert os.environ.get("SPINE_TEST_WORKER") == "4658"
sys.path.insert(0, str(WT))
import psycopg  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

assert db_util.CONTAINER == "spine-intake-test-pg-4658", db_util.CONTAINER
assert db_util.PORT == 5501 + 4658, db_util.PORT

NONSYS = ("n.nspname NOT LIKE 'pg\\_%' AND n.nspname <> 'information_schema'")
HAS_TENANT = ("EXISTS (SELECT 1 FROM pg_attribute a WHERE a.attrelid = {r} "
              "AND a.attname = 'tenant_id' AND NOT a.attisdropped)")

# every internal trigger on a table (non-system schema) that has tenant_id
CENSUS = (
    "SELECT c.oid::regclass::text, tg.tgname, tg.tgenabled, "
    "       coalesce(con.conrelid::regclass::text, '-'), "
    "       coalesce(con.conname, '-'), coalesce(con.contype::text, '-') "
    "FROM pg_trigger tg JOIN pg_class c ON c.oid = tg.tgrelid "
    "JOIN pg_namespace n ON n.oid = c.relnamespace "
    "LEFT JOIN pg_constraint con ON con.oid = tg.tgconstraint "
    f"WHERE tg.tgisinternal AND {NONSYS} AND " + HAS_TENANT.format(r="c.oid"))

# every FK whose referencing table is in a non-system schema
FKS = (
    "SELECT con.conrelid::regclass::text, con.conname, "
    "       con.confrelid::regclass::text, "
    "       (SELECT string_agg(a.attname, ',' ORDER BY k.ord) FROM "
    "        unnest(con.conkey) WITH ORDINALITY k(att, ord) JOIN pg_attribute a "
    "        ON a.attrelid = con.conrelid AND a.attnum = k.att), "
    "       (SELECT string_agg(a.attname, ',' ORDER BY k.ord) FROM "
    "        unnest(con.confkey) WITH ORDINALITY k(att, ord) JOIN pg_attribute a "
    "        ON a.attrelid = con.confrelid AND a.attnum = k.att), "
    "       " + HAS_TENANT.format(r="con.conrelid") + ", "
    "       " + HAS_TENANT.format(r="con.confrelid") + ", "
    "       (SELECT count(*) FROM pg_trigger t WHERE t.tgconstraint = con.oid "
    "          AND t.tgisinternal) "
    "FROM pg_constraint con JOIN pg_class c ON c.oid = con.conrelid "
    "JOIN pg_namespace n ON n.oid = c.relnamespace "
    f"WHERE con.contype = 'f' AND {NONSYS} ORDER BY 1, 2")

src = (WT / "packages/spine/tests/test_tenant_coherence.py").read_text()
test_sql = {}
for node in ast.walk(ast.parse(src)):
    if isinstance(node, ast.FunctionDef) and node.name in (
            "test_the_TENANCY_LAW_is_NOT_VACUOUS",
            "test_EVERY_TENANT_SCOPED_TABLES_RI_SURVIVES_REPLICA_MODE"):
        call = next(c for c in ast.walk(node) if isinstance(c, ast.Call)
                    and getattr(c.func, "attr", None) == "execute")
        test_sql[node.name] = ast.literal_eval(call.args[0])


def measure(conn):
    with conn.cursor() as cur:
        cur.execute(CENSUS)
        census = cur.fetchall()
        cur.execute(FKS)
        fks = cur.fetchall()
        cur.execute(test_sql["test_the_TENANCY_LAW_is_NOT_VACUOUS"])
        t_gov = cur.fetchone()[0]
        cur.execute(test_sql[
            "test_EVERY_TENANT_SCOPED_TABLES_RI_SURVIVES_REPLICA_MODE"])
        t_trig = len(cur.fetchall())
    return census, fks, t_gov, t_trig


def gov(fk):
    return fk[6] and fk[2] != "spine.tenants"


def main():
    migs = db_util.MIGRATIONS
    assert len(migs) == 127 and migs[-1].name.startswith("0127_"), migs[-1]
    db_util.MIGRATIONS = migs[:-1]
    db_util.start_db()
    try:
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        c0, f0, g0, t0 = measure(conn)
        r = db_util._run("docker", "exec", "-i", db_util.CONTAINER, "psql",
                         "-U", "postgres", "-v", "ON_ERROR_STOP=1", "-q",
                         stdin=migs[-1].read_bytes())
        assert r.returncode == 0, r.stderr.decode()
        c1, f1, g1, t1 = measure(conn)
        with conn.cursor() as cur:
            cur.execute("SELECT attname FROM pg_attribute WHERE attrelid = "
                        "'spine.emergency_handoff_settings'::regclass "
                        "AND attnum > 0 AND NOT attisdropped ORDER BY attnum")
            settings_cols = [x[0] for x in cur.fetchall()]
        conn.close()
    finally:
        db_util.stop_db()
    mine_gov0 = sum(1 for f in f0 if gov(f))
    mine_gov1 = sum(1 for f in f1 if gov(f))
    print(f"through 0126: test-query governed={g0} mine={mine_gov0}; "
          f"test-query census={t0} mine={len(c0)}")
    print(f"through 0127: test-query governed={g1} mine={mine_gov1}; "
          f"test-query census={t1} mine={len(c1)}")
    print("settings table columns:", settings_cols)
    k0 = {(f[0], f[1]) for f in f0}
    k1 = {(f[0], f[1]) for f in f1}
    print("FKs removed by 0127:", sorted(k0 - k1))
    added = [f for f in f1 if (f[0], f[1]) not in k0]
    print("FKs added by 0127:", len(added))
    tk0 = {(x[0], x[1]) for x in c0}
    tk1 = {(x[0], x[1]) for x in c1}
    print("census triggers removed:", sorted(tk0 - tk1))
    new_trig = [x for x in c1 if (x[0], x[1]) not in tk0]
    print("census triggers new:", len(new_trig))
    print("new census triggers not ENABLE ALWAYS:",
          [x for x in new_trig if x[2] != "A"])
    print("all census triggers not ENABLE ALWAYS at 0127:",
          [x for x in c1 if x[2] != "A"])
    print("new census triggers whose constraint is not an added FK:",
          [x for x in new_trig if x[5] != "f"
           or (x[3], x[4]) not in {(f[0], f[1]) for f in added}])
    per = {}
    for x in new_trig:
        per[(x[3], x[4])] = per.get((x[3], x[4]), 0) + 1
    tot = 0
    ngov = 0
    for i, f in enumerate(added, 1):
        n = per.get((f[0], f[1]), 0)
        tot += n
        ngov += gov(f)
        print(f"{i:2d} {f[0]}({f[3]}) -> {f[2]}({f[4]}) [{f[1]}] "
              f"ref_has_tenant={f[6]} internal_trigs={f[7]} "
              f"census+{n} governed={gov(f)}")
    print(f"sum census over added FKs = {tot}; governed added = {ngov}")


main()
