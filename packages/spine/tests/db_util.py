# Test-side Docker protocol (the db-apply harness's Live-rule pattern,
# duplicated minimally on purpose — the harness stays the gate, tests stay
# tests; drift between them is caught by both running migration zero).
# Deps (psycopg) are REQUIRED: absence FAILS the suite, never skips (D-081.4).
import subprocess
import time
from pathlib import Path

IMAGE = "pgvector/pgvector:pg18"
CONTAINER = "spine-intake-test-pg"
PORT = 5501
DSN = f"postgresql://postgres:test@127.0.0.1:{PORT}/postgres"
REPO = Path(__file__).resolve().parents[3]
MIGRATIONS = sorted((REPO / "db" / "migrations").glob("[0-9]*.sql"))

TENANT = "00000000-0000-4000-8000-000000000001"  # Meridian Ridge (0001 seed)


def _run(*args: str, stdin: bytes | None = None, timeout: int = 120):
    return subprocess.run(args, input=stdin, capture_output=True,
                          timeout=timeout)


def start_db() -> None:
    _run("docker", "rm", "-f", CONTAINER)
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
        r = _run("docker", "exec", "-i", CONTAINER, "psql", "-U", "postgres",
                 "-v", "ON_ERROR_STOP=1", "-q", stdin=mig.read_bytes())
        if r.returncode != 0:
            raise RuntimeError(f"{mig.name} failed: {r.stderr.decode()}")


def stop_db() -> None:
    _run("docker", "rm", "-f", CONTAINER)
