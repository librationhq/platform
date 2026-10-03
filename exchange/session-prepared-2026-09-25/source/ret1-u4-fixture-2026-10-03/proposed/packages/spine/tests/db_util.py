# Test-side Docker protocol (the db-apply harness's Live-rule pattern,
# duplicated minimally on purpose — the harness stays the gate, tests stay
# tests; drift between them is caught by both running migration zero).
# Deps (psycopg) are REQUIRED: absence FAILS the suite, never skips (D-081.4).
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
    global _RET1_OWNER
    if _ret1_mode()=="owned":
        if _RET1_OWNER is not None:raise RuntimeError("RET1_BACKEND_ALREADY_OWNED")
        module=_owned_backend()
        _RET1_OWNER=module.OwnedBackend(config_path=_RET1_SETTINGS[0],
                                      config_sha256=_RET1_SETTINGS[1],worker=WORKER,
                                      source_sha256=_RET1_SETTINGS[3])
        return _RET1_OWNER.start()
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
        r = _run("docker", "exec", "-i", CONTAINER, "psql", "-U", "postgres",
                 "-v", "ON_ERROR_STOP=1", "-q", stdin=mig.read_bytes())
        if r.returncode != 0:
            raise RuntimeError(f"{mig.name} failed: {r.stderr.decode()}")


def stop_db() -> None:
    global _RET1_OWNER
    if _ret1_mode()=="owned":
        if _RET1_OWNER is None:raise RuntimeError("RET1_BACKEND_NOT_CREATED")
        _RET1_OWNER.stop()
        _RET1_OWNER=None
        return None
    _run(*_RM, CONTAINER)


# Once selected, teardown cannot consult a changed environment or switch owner.
_RET1_MODE=None
_RET1_SETTINGS=None
_RET1_MODULE=None
_RET1_OWNER=None
_RET1_KEYS=("RET1_OWNED_BACKEND_BINDING","RET1_OWNED_BACKEND_SHA256",
            "RET1_OWNED_BACKEND_SOURCE","RET1_OWNED_BACKEND_SOURCE_SHA256")


def _ret1_mode():
    global _RET1_MODE,_RET1_SETTINGS
    if _RET1_MODE=="refused":raise RuntimeError("RET1_BACKEND_SETTINGS_REFUSED")
    if _RET1_MODE is not None:return _RET1_MODE
    present=[key in os.environ for key in _RET1_KEYS]
    if not any(present):
        _RET1_MODE="legacy"
        return _RET1_MODE
    _RET1_MODE="refused"
    import re
    if not all(present):raise RuntimeError("RET1_BACKEND_SETTINGS_INCOMPLETE")
    values=tuple(os.environ[key] for key in _RET1_KEYS)
    if any(not value for value in values):raise RuntimeError("RET1_BACKEND_SETTINGS_EMPTY")
    if any(re.fullmatch("[0-9a-f]{64}",values[index]) is None for index in (1,3)):
        raise RuntimeError("RET1_BACKEND_SETTINGS_INVALID")
    for index in (0,2):
        path=Path(values[index])
        if not path.is_absolute() or path.is_symlink() or not path.is_file() or str(path.resolve(strict=True))!=values[index]:
            raise RuntimeError("RET1_BACKEND_SOURCE_TYPE")
    if WORKER<1 or PORT>65535:raise RuntimeError("RET1_BACKEND_WORKER")
    _RET1_SETTINGS=values
    _RET1_MODE="owned"
    return _RET1_MODE


def _owned_backend():
    global _RET1_MODULE
    if _ret1_mode()!="owned":raise RuntimeError("RET1_BACKEND_NOT_SELECTED")
    if _RET1_MODULE is not None:return _RET1_MODULE
    import hashlib
    import types
    path=Path(_RET1_SETTINGS[2])
    # Read once, compile this same retained buffer. No path loader/pycache,
    # sys.path mutation, sys.modules borrowing, or mutable digest stamp.
    failed=False
    try:
        if path.is_symlink() or not path.is_file() or str(path.resolve(strict=True))!=str(path):
            raise ValueError("source type")
        data=path.read_bytes()
        if hashlib.sha256(data).hexdigest()!=_RET1_SETTINGS[3]:raise ValueError("source pin")
        module=types.ModuleType("_ret1_owned_backend_private")
        module.__file__=str(path)
        module.__package__=""
        code=compile(data,str(path),"exec",dont_inherit=True)
        exec(code,module.__dict__)
    except BaseException:
        failed=True
    if failed:raise RuntimeError("RET1_BACKEND_SOURCE_UNBOUND")
    _RET1_MODULE=module
    return module


def owned_case_allocation():
    """Return the actual preinstalled map pin; no legacy/default tenant fallback.

    A separately reviewed setup supplier adopts this map. Hashes prove custody,
    not authority. No map is handed out before successful R2 installation.
    """
    if _ret1_mode()!="owned" or _RET1_OWNER is None or not _RET1_OWNER.started or _RET1_OWNER.case_allocation_ref is None:
        raise RuntimeError("RET1_BACKEND_CASE_ALLOCATION_UNAVAILABLE")
    return dict(_RET1_OWNER.case_allocation_ref)
