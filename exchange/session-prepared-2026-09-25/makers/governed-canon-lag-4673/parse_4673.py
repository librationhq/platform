"""Maker 4673's parse of canon's authoritative table.

Slices the test's own parsing body (test_assignment_words.py lines 98-111,
after `text = arch.read_text()`) verbatim at run time, runs it over the
given ARCHITECTURE.md text, and set-compares against the store's literals.
Usage: python3 parse_4673.py <WT> <label> <path-to-ARCHITECTURE.md-bytes>
"""
import re as _re, sys, textwrap
import psycopg

wt, label, arch_path = sys.argv[1], sys.argv[2], sys.argv[3]
src = open(f"{wt}/packages/spine/tests/test_assignment_words.py").read().splitlines()
body = textwrap.dedent("\n".join(src[97:111]))  # lines 98..111, 1-based
print("--- executed body (test_assignment_words.py:98-111) ---")
print(body)
ns = {"_re": _re, "text": open(arch_path, encoding="utf-8").read()}
exec(body, ns)
canon = ns["canon"]
with psycopg.connect("postgresql://postgres:test@127.0.0.1:10174/postgres") as c:
    db = {r[0] for r in c.execute("SELECT literal FROM spine.event_literals")}
    mig = c.execute("SELECT max(version) FROM spine.schema_migrations").fetchone()[0] \
        if c.execute("SELECT to_regclass('spine.schema_migrations')").fetchone()[0] else None
namespaces = {x.split(".")[0] for x in canon}
print(f"[{label}] namespaces: {len(namespaces)} canon: {len(canon)} db: {len(db)} latest_migration: {mig}")
print(f"[{label}] only in DB: {sorted(db - canon)}")
print(f"[{label}] only in canon: {sorted(canon - db)}")
print(f"[{label}] handoff cells: {sorted(x for x in canon if x.startswith(('redirect.', 'emergency_handoff.')))}")
