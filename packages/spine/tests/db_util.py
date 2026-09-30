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

# Everything above is the pre-template fixture byte for byte (the identities
# `test_gate_shards` and `test_stranger` pin); so these imports sit here.
import atexit
import hashlib
import sys

#: **ONE MIGRATED TEMPLATE PER WORKER, ONE CLONE PER CLASS** (investigator
#: 4735's plan, design B, as plan door 4750 amended it; the witnesses are
#: `test_zero_leak_template.py`). A process's first `start_db()` builds the
#: container as before but migrates into `spine_template`, seals it
#: (`IS_TEMPLATE`, `ALLOW_CONNECTIONS false`), and gives the class `postgres`
#: as `CREATE DATABASE … TEMPLATE`; every later class gets a fresh clone in
#: under a second instead of a 15-25 s build. A clone equals a fresh
#: migration but for the values a migration mints (the seed operators' ids and
#: salted hashes, the stamps), which every class of one process now SHARES:
#: process-held state keyed on them — a session token signed under
#: `api/session.py`'s per-process secret — stays valid from one class to the
#: next, where a rebuild used to void it (no test carries one across). A
#: clone also lacks initdb's `COMMENT ON DATABASE postgres` and starts its
#: `pg_stat` counters at zero; nothing reads either.
#:
#: **A clone is taken only from the template THIS process built and sealed,
#: in this container, from this migration list, with the cluster as it was
#: at the seal.** Anything else is rebuilt, and every rebuild after the
#: process's first says why on stderr: the container replaced or stopped,
#: the migration list changed (`test_store_hold_upgrade` patches it), or
#: `_FINGERPRINT` moved — role oids and attributes, memberships, role
#: settings, parameter privileges, databases (a template re-opened),
#: tablespaces, prepared transactions, replication slots, server settings,
#: the settings FILE (`ALTER SYSTEM` before any reload), and the template's
#: own session count (re-opened, written, re-sealed).
#:
#: **What it does not see** (door 4750's A1; each a hazard of the old fixture
#: too, with a 15-25 s gap in place of a fraction of a second).
#: ponytail: the container's filesystem beyond the settings file (a
#: superuser's `COPY … TO PROGRAM`); an advisory lock a leaked backend holds
#: on ANOTHER database, which a cluster-wide `pg_locks` count in the next
#: class still sees; a leaked child that reconnects into the next class's
#: clone; comments on shared objects (`pg_shdescription`) and replication
#: origins. No test or migration writes the filesystem or those catalogs
#: (grepped at this change). Upgrade path, when one does: a term in
#: `_FINGERPRINT` for a catalog; terminating every other client backend of
#: the cluster before the clone for a leaked session; `fresh_cluster=True`
#: for a class that writes the filesystem; a leaked child is reaped by the
#: class that spawned it, as `test_worker_seams` reaps its worker.
#:
#: **At exit a process removes the worker's container if and only if it
#: built that container**, so a hand-run, a door or the named replay leaves
#: none behind — before, a process whose last class skipped `stop_db()` left
#: its container. A container another path put under the name
#: (`test_migration_release` runs its own) is not this process's and is left
#: alone. ponytail: SIGKILL skips the hook; the shard runner's sweep and the
#: next build reclaim the name, as before (upgrade path: `run_evals` sends
#: TERM before KILL — a canon-embedded block, his to change).
TEMPLATE = "spine_template"

#: One digest of the cluster state a clone cannot carry, read on
#: `template1`. It prints the aggregate md5 only, never a value, and is
#: compared only within one container (initdb salts the superuser's hash).
_FINGERPRINT = r"""SELECT md5(string_agg(x, E'\n' ORDER BY x)) FROM (
 SELECT 'r|'||oid||'|'||rolname||'|'||rolsuper||rolinherit||rolcreaterole||rolcreatedb||rolcanlogin||rolreplication||rolbypassrls||'|'||rolconnlimit||'|'||coalesce(md5(rolpassword),'-')||'|'||coalesce(rolvaliduntil::text,'-') AS x FROM pg_authid
 UNION ALL SELECT 'm|'||r.rolname||'|'||m.rolname||'|'||a.admin_option||a.inherit_option||a.set_option FROM pg_auth_members a JOIN pg_authid r ON r.oid=a.roleid JOIN pg_authid m ON m.oid=a.member
 UNION ALL SELECT 's|'||setdatabase||'|'||coalesce((SELECT rolname FROM pg_authid WHERE oid=setrole),'-')||'|'||array_to_string(setconfig,',') FROM pg_db_role_setting
 UNION ALL SELECT 'a|'||parname||'|'||coalesce(paracl::text,'-') FROM pg_parameter_acl
 UNION ALL SELECT 'd|'||datname||'|'||datistemplate||datallowconn||'|'||datconnlimit||'|'||coalesce(datacl::text,'-') FROM pg_database WHERE datname<>'postgres'
 UNION ALL SELECT 't|'||spcname||'|'||coalesce(spcacl::text,'-')||'|'||coalesce(array_to_string(spcoptions,','),'-')||'|'||pg_tablespace_location(oid) FROM pg_tablespace
 UNION ALL SELECT 'p|'||gid FROM pg_prepared_xacts UNION ALL SELECT 'l|'||slot_name FROM pg_replication_slots
 UNION ALL SELECT 'g|'||name||'='||setting FROM pg_settings WHERE source NOT IN ('default','override','client','session')
 UNION ALL SELECT 'f|'||coalesce(sourcefile,'-')||'|'||coalesce(name,'-')||'='||coalesce(setting,'-')||'|'||coalesce(error,'-') FROM pg_file_settings
 UNION ALL SELECT 'z|'||sessions FROM pg_stat_database WHERE datname='spine_template') f"""

#: (`docker inspect` id and running flag, migration-list digest, fingerprint)
#: of the template this process sealed; None when there is none.
_SEALED = None
#: The id of the container this process last built; None if it built none.
_OWNED = None


def _new_container() -> str:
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
    return r.stdout.decode().strip()  # `docker run -d` prints the full id


def _migrate(target=()) -> None:
    for mig in MIGRATIONS:
        r = _run("docker", "exec", "-i", CONTAINER, "psql", "-U", "postgres",
                 *target, "-v", "ON_ERROR_STOP=1", "-q", stdin=mig.read_bytes())
        if r.returncode != 0:
            raise RuntimeError(f"{mig.name} failed: {r.stderr.decode()}")


def _psql(db, *sql) -> str:
    """Each statement as its own `-c`, so each commits alone (a DROP or
    CREATE DATABASE cannot run inside a transaction block)."""
    args = ["docker", "exec", CONTAINER, "psql", "-U", "postgres", "-d", db,
            "-v", "ON_ERROR_STOP=1", "-qAt"]
    for statement in sql:
        args += ["-c", statement]
    r = _run(*args)
    if r.returncode != 0:
        raise RuntimeError(f"psql on {db} failed: {r.stderr.decode()}")
    return r.stdout.decode().strip()


def _live():
    r = _run("docker", "inspect", "--format", "{{.Id}} {{.State.Running}}",
             CONTAINER)
    return r.stdout.decode().strip() if r.returncode == 0 else None


def _corpus() -> str:
    digest = hashlib.sha256()
    for mig in MIGRATIONS:  # read at call time: a patched list is a new corpus
        digest.update(mig.name.encode() + b"\0" + mig.read_bytes() + b"\0")
    return digest.hexdigest()


def _why_rebuild():
    if _SEALED is None:
        return "no template sealed by this process"
    live, corpus, fingerprint = _SEALED
    if _live() != live:
        return "the container is not the one this process sealed"
    if _corpus() != corpus:
        return "the migration corpus differs from the sealed one"
    if _psql("template1", _FINGERPRINT) != fingerprint:
        return ("roles, privileges, databases, settings or the template's "
                "sessions moved since the seal")
    return None


def start_db(*, fresh_cluster: bool = False) -> None:
    """Give the calling class a pristine, fully migrated `postgres`: a clone
    of this process's sealed template, rebuilt first if anything moved.
    `fresh_cluster=True` is the old path — a new container migrated into
    `postgres` — for `test_process_export`, which witnesses the container."""
    global _SEALED, _OWNED
    if fresh_cluster:
        _SEALED = None
        _OWNED = _new_container()
        _migrate()
        return
    reason = _why_rebuild()
    if reason:
        if _OWNED:  # a process's first build is expected; any later one is news
            print(f"db_util: building the template in {CONTAINER}: {reason}",
                  file=sys.stderr, flush=True)
        _SEALED = None
        _OWNED = _new_container()
        _psql("postgres", f"CREATE DATABASE {TEMPLATE}")
        _migrate(("-d", TEMPLATE))
        _psql("template1", f"ALTER DATABASE {TEMPLATE} "
              "WITH IS_TEMPLATE true ALLOW_CONNECTIONS false")
    _psql("template1", "DROP DATABASE IF EXISTS postgres WITH (FORCE)",
          f"CREATE DATABASE postgres TEMPLATE {TEMPLATE}")
    if reason:
        # Read after the clone: CREATE … TEMPLATE has waited out every
        # migration session, so the template's session count is final.
        _SEALED = (_live(), _corpus(), _psql("template1", _FINGERPRINT))


def stop_db(*, cluster: bool = False) -> None:
    """Drop the class's clone and keep the sealed template for the next
    class; with `cluster=True`, or no template of this process's live, remove
    the container as before (`test_migration_release` frees the name)."""
    global _SEALED
    if not cluster and _SEALED and _live() == _SEALED[0]:
        _psql("template1", "DROP DATABASE IF EXISTS postgres WITH (FORCE)")
        return
    _SEALED = None
    _run(*_RM, CONTAINER)


def _remove_what_this_process_built() -> None:
    if _OWNED and (_live() or "").startswith(_OWNED):
        _run(*_RM, CONTAINER)


atexit.register(_remove_what_this_process_built)
