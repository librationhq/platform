#!/usr/bin/env python3
"""The LIVE apply harness — migration zero verified on real PostgreSQL (G-5).

The catalog-level check here (pg_class.relrowsecurity/relforcerowsecurity +
pg_policies) is the REAL RLS enforcement proof; the stdlib lint is the floor
(slice-1 door F-2/F-3, banked in fix_plan). Runs the recorded Docker protocol
(Live rule 2026-07-18): a daemon-down machine gets the protocol printed and a
RED exit — an unverified migration set is not green anywhere.

What one run proves, in order:
  1. every migration applies cleanly, in order, ON_ERROR_STOP, to a scratch
     postgres:18-alpine;
  2. file_sha256 reconciled into spine.schema_migrations (0001's in-file
     placeholder law, slice-1 F-5);
  3. CATALOG: every spine.* table outside the GLOBAL allowlist has
     relrowsecurity AND relforcerowsecurity AND ≥1 policy;
  4. BEHAVIOR: tenant context sees its row; no context sees ZERO rows
     (fail-closed); a context-free INSERT is refused;
  5. the sealed store's teeth: UPDATE and DELETE on spine.events raise —
     including under session_replication_role=replica (ENABLE ALWAYS, door
     F-2); an unknown literal WITH a card is refused by the FK alone (door
     F-1: the witness isolates the constraint it names); a card-scoped
     literal without a card is refused by the card_scope CHECK.
Zero dependencies; docker + the container's own psql do the SQL work.
"""
from __future__ import annotations

import hashlib
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent
MIGRATIONS = sorted((ROOT / "migrations").glob("*.sql"))
GLOBALS = {"schema_migrations", "event_literals"}
CONTAINER = "spine-scratch-pg"
TENANT = "00000000-0000-4000-8000-000000000001"
#: stack-true image (D-002: pgvector rides the spine); already local from the
#: RESEARCH §S11 PG18 spike, so no network pull on the build machine.
IMAGE = "pgvector/pgvector:pg18"


def run(*args: str, stdin: bytes | None = None, check: bool = True,
        timeout: int = 60) -> subprocess.CompletedProcess:
    # EVERY step is time-bounded (the first live run hung >25 min on a docker
    # CLI call against a starting daemon — the Live rule's half-dead class;
    # a hung step must become a NAMED red, never silence).
    try:
        return subprocess.run(list(args), input=stdin, capture_output=True,
                              check=check, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise SystemExit(f"✗ step timed out after {timeout}s: {' '.join(args[:4])}…")


def psql(sql: str, *, expect_fail: bool = False, tenant: str | None = None,
         user: str = "postgres") -> str:
    if tenant:
        sql = f"SET app.tenant_id = '{tenant}';\n" + sql
    p = run("docker", "exec", "-i", CONTAINER, "psql", "-U", user,
            "-d", "spine", "-v", "ON_ERROR_STOP=1", "-qtA", "-f", "-",
            stdin=sql.encode(), check=False)
    ok = p.returncode == 0
    if expect_fail and ok:
        raise SystemExit(f"✗ expected refusal but succeeded (as {user}):\n{sql[:200]}")
    if not expect_fail and not ok:
        raise SystemExit(f"✗ psql failed (as {user}):\n{sql[:200]}\n{p.stderr.decode()[:500]}")
    return p.stdout.decode().strip()


def main() -> int:
    # ── the Docker protocol (Live rule 2026-07-18), every step bounded ──────
    if run("docker", "info", check=False, timeout=30).returncode != 0:
        print("db-apply: ✗ docker daemon unavailable — the LIVE apply did not run.")
        print("  Protocol: pgrep -x 'Docker Desktop' (must be empty) → open -a 'Docker Desktop'")
        print("  → re-run this harness once the daemon answers `docker info`.")
        return 1
    # egress probe only when the image isn't already local (the stack-true
    # spike image usually is; a needless pull is the slow path we just lived).
    have = run("docker", "image", "inspect", IMAGE, check=False, timeout=30)
    if have.returncode != 0:
        if run("docker", "pull", "alpine", check=False, timeout=120).returncode != 0:
            print("db-apply: ✗ egress probe failed (daemon up, pulls dead — the half-dead state the Live rule names)")
            return 1
        if run("docker", "pull", IMAGE, check=False, timeout=600).returncode != 0:
            print(f"db-apply: ✗ could not pull {IMAGE}")
            return 1

    run("docker", "rm", "-f", CONTAINER, check=False, timeout=30)
    run("docker", "run", "-d", "--rm", "--name", CONTAINER,
        "-e", "POSTGRES_PASSWORD=scratch", "-e", "POSTGRES_DB=spine",
        IMAGE, timeout=60)
    try:
        for _ in range(60):
            if run("docker", "exec", CONTAINER, "pg_isready", "-U", "postgres",
                   check=False).returncode == 0:
                break
            time.sleep(1)
        else:
            print("db-apply: ✗ scratch postgres never became ready")
            return 1

        # 1 · apply in order + 2 · reconcile shas
        for m in MIGRATIONS:
            psql(m.read_text())
            sha = hashlib.sha256(m.read_bytes()).hexdigest()
            version = m.name.split("_")[0]
            psql("SET app.tenant_id = '';"  # globals need no tenant; explicit
                 f"UPDATE spine.schema_migrations SET file_sha256='{sha}' "
                 f"WHERE version='{version}';")
            print(f"• applied {m.name} · sha reconciled {sha[:12]}…")

        # 3 · catalog-level RLS law
        rows = psql(
            "SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity,"
            " (SELECT count(*) FROM pg_policies p"
            "   WHERE p.schemaname='spine' AND p.tablename=c.relname)"
            " FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace"
            " WHERE n.nspname='spine' AND c.relkind='r';")
        bad = []
        for line in rows.splitlines():
            name, rls, force, npol = line.split("|")
            if name in GLOBALS:
                continue
            if rls != "t" or force != "t" or int(npol) < 1:
                bad.append(line)
        if bad:
            print("db-apply: ✗ RLS law violated at catalog level:", bad)
            return 1
        print(f"• catalog: every non-global spine table FORCE-RLS'd with a policy "
              f"({len(rows.splitlines())} tables, {len(GLOBALS)} enumerated globals)")

        # 4 · behavioral probes — AS A NON-SUPERUSER APP ROLE (a superuser
        # bypasses RLS entirely, so superuser RLS probes prove nothing; the
        # app role is the only honest witness — the first live run taught it).
        psql("CREATE ROLE spine_app LOGIN PASSWORD 'app' NOSUPERUSER;"
             "GRANT USAGE ON SCHEMA spine TO spine_app;"
             "GRANT SELECT, INSERT ON ALL TABLES IN SCHEMA spine TO spine_app;")
        assert psql("SELECT count(*) FROM spine.tenants;", tenant=TENANT,
                    user="spine_app") == "1", "app role with context must see its row"
        assert psql("SELECT count(*) FROM spine.tenants;",
                    user="spine_app") == "0", "fail-closed broken for the app role"
        psql("INSERT INTO spine.tenants (tenant_id, slug, display_name) "
             "VALUES (gen_random_uuid(), 'evil', 'Evil U');",
             user="spine_app", expect_fail=True)
        print("• behavior (spine_app, NOSUPERUSER): context sees 1 · no-context "
              "sees 0 · context-free INSERT refused")

        # 5 · the sealed store's teeth — INSERT as the app role (RLS-real);
        # UPDATE/DELETE as postgres (superuser bypasses RLS and privilege but
        # NOT the trigger — which is exactly the belt the trigger is).
        psql("INSERT INTO spine.events (tenant_id, seq, card_id, literal, actor_type,"
             " actor_ref, payload, canonical_bytes, row_hash) VALUES"
             f" ('{TENANT}', 1, gen_random_uuid(), 'report.received', 'system_job',"
             " 'harness', '{}', '\\x00', '\\x00');", tenant=TENANT, user="spine_app")
        psql("UPDATE spine.events SET actor_ref='tamper';", expect_fail=True)
        psql("DELETE FROM spine.events;", expect_fail=True)
        # F-2's replica-mode bypass, probed shut (trigger is ENABLE ALWAYS):
        psql("SET session_replication_role=replica;"
             "UPDATE spine.events SET actor_ref='tamper';", expect_fail=True)
        # F-1's honest FK witness: the unknown literal carries a card_id, so
        # card_scope passes and the FK is the ONLY refusal path (the first
        # probe design let the CHECK answer for the FK — an empty witness).
        psql("INSERT INTO spine.events (tenant_id, seq, card_id, literal, actor_type,"
             " actor_ref, payload, canonical_bytes, row_hash) VALUES"
             f" ('{TENANT}', 2, gen_random_uuid(), 'made.up_literal', 'system_job',"
             " 'harness', '{}', '\\x00', '\\x00');", tenant=TENANT,
             user="spine_app", expect_fail=True)
        psql("INSERT INTO spine.events (tenant_id, seq, literal, actor_type,"
             " actor_ref, payload, canonical_bytes, row_hash) VALUES"
             f" ('{TENANT}', 3, 'report.received', 'system_job',"
             " 'harness', '{}', '\\x00', '\\x00');", tenant=TENANT,
             user="spine_app", expect_fail=True)
        print("• sealed store: app-role INSERT lands · UPDATE raised · DELETE "
              "raised · replica-mode UPDATE still raised (ENABLE ALWAYS) · "
              "unknown literal (with card) FK-refused · card-scoped literal "
              "without card CHECK-refused")

        print("db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL")
        return 0
    finally:
        run("docker", "rm", "-f", CONTAINER, check=False, timeout=30)


if __name__ == "__main__":
    raise SystemExit(main())
