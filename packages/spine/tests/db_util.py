# Test-side Docker protocol (the db-apply harness's Live-rule pattern,
# duplicated minimally on purpose — the harness stays the gate, tests stay
# tests; drift between them is caught by both running migration zero).
# Deps (psycopg) are REQUIRED: absence FAILS the suite, never skips (D-081.4).
import hashlib
import os
import subprocess
import time
from pathlib import Path

IMAGE = "pgvector/pgvector:pg18"

#: **THE ONE-TEST-PROCESS LAW, KEPT BY GIVING EACH PROCESS ITS OWN DATABASE.**
#: The law's intent is DB isolation per process — never a global lock on the
#: number of processes. A worker index names a container and a port, so N
#: worker processes are still exactly ONE process per database; nothing is
#: shared and nothing races. `evals/statespec_shards.py` sets this per worker
#: (the founder's ruled lever 2, 2026-08-11).
#:
#: **Worker 0 — the default, i.e. an UNSET env var — is the legacy identity
#: byte for byte**, so `python3 -m unittest discover -s packages/spine/tests`
#: run by hand is unchanged: same container name, same 5501. The shard runner
#: numbers its workers from 1 precisely so it can never collide with a
#: hand-run legacy suite on the same machine.
WORKER = int(os.environ.get("SPINE_TEST_WORKER", "0"))
CONTAINER = "spine-intake-test-pg" + (f"-{WORKER}" if WORKER else "")
PORT = 5501 + WORKER
DSN = f"postgresql://postgres:test@127.0.0.1:{PORT}/postgres"
REPO = Path(__file__).resolve().parents[3]
MIGRATIONS = sorted((REPO / "db" / "migrations").glob("[0-9]*.sql"))

TENANT = "00000000-0000-4000-8000-000000000001"  # Meridian Ridge (0001 seed)


def _run(*args: str, stdin: bytes | None = None, timeout: int = 120):
    return subprocess.run(args, input=stdin, capture_output=True,
                          timeout=timeout)


#: **`-v` — AND ITS ABSENCE WAS A REAL LEAK, MEASURED.** `docker rm -f`
#: without it removes the container and ORPHANS its anonymous volume, and
#: every one of these containers has one: the postgres image declares
#: `/var/lib/postgresql/data` as a VOLUME, so each `docker run` mints an
#: anonymous volume holding the whole PGDATA. Two call sites, ~64
#: `start_db()` sites across the suite, six shards, every gate run — on
#: 2026-08-15 this machine carried **3,649 orphaned volumes, 164.7 GB**,
#: none of them reachable by any container. `-v` removes the volume with
#: the container it belonged to, which is the whole fix: nothing else in
#: this file wanted that data to survive, and nothing anywhere reads it.
_RM = ("docker", "rm", "-f", "-v")


def start_db() -> None:
    _run(*_RM, CONTAINER)
    # timeout 600: a cold CI runner's first image pull rides this call
    # (the pass-1 door's F6).
    # `-c max_connections=150`: AC-10's founder leg runs 100 CONCURRENT
    # create races on one correlation key, each on its own connection —
    # the default 100 cap (minus reserved slots) would make the witness
    # flake on connect instead of measuring the lease.
    r = _run("docker", "run", "-d", "--name", CONTAINER,
             "-e", "POSTGRES_PASSWORD=test", "-p", f"{PORT}:5432", IMAGE,
             "-c", "max_connections=150",
             timeout=600)
    if r.returncode != 0:
        raise RuntimeError(f"container start failed: {r.stderr.decode()}")
    for _ in range(60):
        if _run("docker", "exec", CONTAINER, "pg_isready", "-U",
                "postgres").returncode == 0:
            break
        time.sleep(1)
    else:
        raise RuntimeError("postgres never became ready")
    time.sleep(2)
    for mig in MIGRATIONS:
        _apply_migration(mig)


def _apply_migration(mig: Path) -> None:
    # Hash the same immutable byte string sent to psql, never a second read.
    payload = mig.read_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    version = mig.name.split("_")[0]
    if not version or any(c < "0" or c > "9" for c in version):
        raise RuntimeError(f"{mig.name}: invalid migration version")
    r = _run("docker", "exec", "-i", CONTAINER, "psql", "-U", "postgres",
             "-v", "ON_ERROR_STOP=1", "-q", stdin=payload)
    if r.returncode != 0:
        raise RuntimeError(f"{mig.name} failed: {r.stderr.decode()}")
    # Same contract as apply_harness: SQL registers its own version row;
    # reconcile ONLY that existing row and require the exact single result.
    # The validated version and digest contain only ASCII digits/hex.
    sql = ("SET app.tenant_id = '';"
           f"UPDATE spine.schema_migrations SET file_sha256='{digest}' "
           f"WHERE version='{version}' "
           "RETURNING version || '|' || file_sha256;")
    r = _run("docker", "exec", "-i", CONTAINER, "psql", "-U", "postgres",
             "-v", "ON_ERROR_STOP=1", "-qtA", stdin=sql.encode("ascii"))
    if r.returncode != 0:
        raise RuntimeError(
            f"{mig.name} checksum reconciliation failed: {r.stderr.decode()}")
    recorded = r.stdout.decode().strip()
    if recorded != f"{version}|{digest}":
        raise RuntimeError(
            f"{mig.name}: checksum reconciliation did not return its exact record: {recorded!r}")


def stop_db() -> None:
    _run(*_RM, CONTAINER)
