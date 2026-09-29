# Maker 4657 scratch: measure the two census anchors at 0126 and at 0127 in
# worker 4657's own container, using the test file's OWN SQL (extracted by
# ast, never retyped), and enumerate what 0127 added. Run with cwd = WT and
# SPINE_TEST_WORKER=4657. Removes its container with -v at the end.
import ast
import json
import os
import pathlib
import sys

WT = pathlib.Path.cwd()
assert os.environ.get("SPINE_TEST_WORKER") == "4657", "worker id must be 4657"
sys.path.insert(0, str(WT))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402

assert db_util.CONTAINER == "spine-intake-test-pg-4657", db_util.CONTAINER
assert db_util.PORT == 5501 + 4657, db_util.PORT  # 10158; the brief wrote 11158

src = (WT / "packages/spine/tests/test_tenant_coherence.py").read_text()
tree = ast.parse(src)
sql = {}
for node in ast.walk(tree):
    if isinstance(node, ast.FunctionDef) and node.name in (
            "test_the_TENANCY_LAW_is_NOT_VACUOUS",
            "test_EVERY_TENANT_SCOPED_TABLES_RI_SURVIVES_REPLICA_MODE"):
        calls = [c for c in ast.walk(node) if isinstance(c, ast.Call)
                 and getattr(c.func, "attr", None) == "execute"]
        sql[node.name] = ast.literal_eval(calls[0].args[0])
GOVERNED_SQL = sql["test_the_TENANCY_LAW_is_NOT_VACUOUS"]
TRIGGER_SQL = sql["test_EVERY_TENANT_SCOPED_TABLES_RI_SURVIVES_REPLICA_MODE"]

FK_SQL = """
SELECT c.oid::regclass::text AS tbl, con.conname,
       f.oid::regclass::text AS ref,
       (SELECT array_agg(a.attname ORDER BY k.ord)
          FROM unnest(con.conkey) WITH ORDINALITY k(att, ord)
          JOIN pg_attribute a ON a.attrelid = con.conrelid AND a.attnum = k.att) AS cols,
       (SELECT array_agg(a.attname ORDER BY k.ord)
          FROM unnest(con.confkey) WITH ORDINALITY k(att, ord)
          JOIN pg_attribute a ON a.attrelid = con.confrelid AND a.attnum = k.att) AS refcols,
       EXISTS (SELECT 1 FROM pg_attribute a WHERE a.attrelid = c.oid
               AND a.attname = 'tenant_id' AND NOT a.attisdropped) AS tbl_tenant,
       EXISTS (SELECT 1 FROM pg_attribute a WHERE a.attrelid = f.oid
               AND a.attname = 'tenant_id' AND NOT a.attisdropped) AS ref_tenant,
       (SELECT count(*) FROM pg_trigger tg WHERE tg.tgconstraint = con.oid
          AND tg.tgisinternal AND tg.tgrelid = con.conrelid) AS trig_on_tbl,
       (SELECT count(*) FROM pg_trigger tg WHERE tg.tgconstraint = con.oid
          AND tg.tgisinternal AND tg.tgrelid = con.confrelid) AS trig_on_ref
FROM pg_constraint con
JOIN pg_class c ON c.oid = con.conrelid
JOIN pg_namespace n ON n.oid = c.relnamespace
JOIN pg_class f ON f.oid = con.confrelid
WHERE con.contype = 'f' AND n.nspname NOT LIKE 'pg\\_%'
  AND n.nspname <> 'information_schema'
ORDER BY 1, 2
"""


def measure(conn):
    with conn.cursor() as cur:
        cur.execute(GOVERNED_SQL)
        governed = cur.fetchone()[0]
        cur.execute(TRIGGER_SQL)
        triggers = cur.fetchall()
        cur.execute(FK_SQL)
        fks = cur.fetchall()
    return governed, triggers, fks


def main():
    all_migs = db_util.MIGRATIONS
    m0127 = [m for m in all_migs if m.name.startswith("0127_")]
    assert len(m0127) == 1, m0127
    assert all_migs[-1] == m0127[0], "0127 is not the last migration"
    db_util.MIGRATIONS = all_migs[:-1]
    print("applied through:", db_util.MIGRATIONS[-1].name)
    db_util.start_db()
    try:
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        g0, t0, f0 = measure(conn)
        print("AT 0126: governed =", g0, "; internal RI triggers =", len(t0))
        r = db_util._run("docker", "exec", "-i", db_util.CONTAINER, "psql",
                         "-U", "postgres", "-v", "ON_ERROR_STOP=1", "-q",
                         stdin=m0127[0].read_bytes())
        assert r.returncode == 0, r.stderr.decode()
        print("applied:", m0127[0].name)
        g1, t1, f1 = measure(conn)
        print("AT 0127: governed =", g1, "; internal RI triggers =", len(t1))
        conn.close()
    finally:
        db_util.stop_db()

    k0 = {(r[0], r[1]) for r in f0}
    removed = [r for r in f0 if (r[0], r[1]) not in {(x[0], x[1]) for x in f1}]
    added = [r for r in f1 if (r[0], r[1]) not in k0]
    print("FKs removed by 0127:", len(removed), removed)
    print("FKs added by 0127:", len(added))
    census_trig = 0
    governed_new = 0
    for (tbl, con, ref, cols, refcols, tt, rt, on_tbl, on_ref) in added:
        if tbl == ref:  # self-reference: both counts see the same 4
            contrib = on_tbl if tt else 0
        else:
            contrib = (on_tbl if tt else 0) + (on_ref if rt else 0)
        census_trig += contrib
        gov = rt and ref != "spine.tenants"
        governed_new += gov
        print(f"  {tbl} ({','.join(cols)}) -> {ref} ({','.join(refcols)}) "
              f"| {con} | ref tenant-scoped={rt} | triggers on tbl={on_tbl} "
              f"on ref={on_ref} | census +{contrib} | governed={gov}")
    print("sum census contribution of added FKs:", census_trig)
    print("sum governed of added FKs:", governed_new)
    trig_names0 = {(a, b) for a, b, _ in t0}
    trig_names1 = {(a, b) for a, b, _ in t1}
    print("census triggers gone:", len(trig_names0 - trig_names1))
    print("census triggers new:", len(trig_names1 - trig_names0))
    print("non-'A' in 0127 census:", [x for x in t1 if x[2] != "A"])
    print(json.dumps({"governed": [g0, g1], "triggers": [len(t0), len(t1)]}))


main()
