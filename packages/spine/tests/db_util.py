# Test-side Docker protocol (the db-apply harness's Live-rule pattern,
# duplicated minimally on purpose — the harness stays the gate, tests stay
# tests).
# Deps (psycopg) are REQUIRED: absence FAILS the suite, never skips (D-081.4).
#
# **ONE CONTAINER PER PROCESS, ONE TEMPLATE PER MIGRATION SET, ONE CLONE PER
# CLASS.** Part of what lives outside a database is fingerprinted, by the terms
# `_CLUSTER` lists, when the template is built.
# Witnesses: `test_db_template.py`.
import atexit
import fcntl
import hashlib
import os
import re
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import TextIO

IMAGE = "pgvector/pgvector:pg18@sha256:38681dc6eaf55308e2a4c6de392d131652dcfac70e1263e35cd9b5ea3fe39782"

#: **THE ONE-TEST-PROCESS LAW, KEPT BY GIVING EACH PROCESS ITS OWN DATABASE.**
#: A worker index names a container and a port, so each worker has its own
#: database. `evals/statespec_shards.py` sets the index per worker (the
#: founder's ruled lever 2, 2026-08-11).
#:
#: Worker 0 is the default and retains the legacy name and port 5501 for
#: hand runs. Shard runners number their workers from 1. Invocations that
#: choose an occupied worker identity fail to acquire it.
WORKER = int(os.environ.get("SPINE_TEST_WORKER", "0"))
CONTAINER = "spine-intake-test-pg" + (f"-{WORKER}" if WORKER else "")
PORT = 5501 + WORKER
DSN = f"postgresql://postgres:test@127.0.0.1:{PORT}/postgres"
REPO = Path(__file__).resolve().parents[3]
MIGRATIONS = sorted((REPO / "db" / "migrations").glob("[0-9]*.sql"))

from db import bootstrap  # shared stdlib capture; repository package is already importable


TENANT = "00000000-0000-4000-8000-000000000001"  # Meridian Ridge (0001 seed)

# `-c max_connections=150`: AC-10's founder leg runs 100 CONCURRENT
# create races on one correlation key.
SERVER_ARGS = ("-c", "max_connections=150")

_ADMIN_DSN = DSN.rsplit("/", 1)[0] + "/template1"


def _run(*args: str, stdin: bytes | None = None, timeout: int = 120):
    return subprocess.run(args, input=stdin, capture_output=True,
                          timeout=timeout)


_RM = ("docker", "rm", "-f", "-v")
_CID = re.compile(r"[0-9a-f]{64}")


def _capture():
    return bootstrap.capture(MIGRATIONS, ledger_mode="placeholder")


def _digest() -> str:
    """Call-time captured migration AND bootstrap identity, never a warm proof."""
    return _capture().digest


def _template(digest: str) -> str:
    return "spine_tmpl_" + digest[:40]


#: **WHAT THE FINGERPRINT COMPARES.** A database copy carries its own schema,
#: data, sequences and the grants made inside it; it cannot carry or reset what
#: PostgreSQL keeps cluster-wide. A database's own ACL, role settings,
#: connection limit, owner and comment do not come with a clone (`_clone`
#: carries the comment back); no migration sets any of them, by a grep over
#: `db/migrations`. These
#: terms are rendered to one digest: roles and their attributes and passwords,
#: memberships, role and global settings, tablespaces, every database but the
#: class's own `postgres`, replication slots and origins (a subscription shows
#: as its origin, measured), prepared transactions, shared comments and
#: security labels, seven counts of `template1`'s user objects (relations,
#: functions, schemas and extensions by OID, large objects, default ACLs and
#: event triggers; `template1` is the admin session's own database), and the
#: file names at the top of the data directory and in /tmp. The `template1`
#: term counts objects and compares none.
#:
#: **WHAT IT DOES NOT SEE** (a clone keeps it): the container's
#: filesystem beyond those two listings; the built-in objects of `template1`
#: and anything in `template0`; a change inside a count (one user table
#: replaced by another); `pg_parameter_acl`, which no term reads (a
#: `GRANT SET ON PARAMETER`); the template's own contents when it is opened,
#: written and closed again; the cluster's statistics counters, and its
#: transaction-id and OID counters. The next class's `postgres` is cloned from
#: the template and not from `template1`.
#: Measured on 2026-11-03 at fe53f429b: no test module writes or reads the
#: server's filesystem (`pg_read_file`, `pg_ls_dir`, `lo_import`/`lo_export`,
#: `COPY` to or from a server path or program, psql's `\!`) except
#: `test_migration_release`, which runs on a container of its own.
#: ponytail: those listings stand in for the whole filesystem; a `docker diff`
#: baseline in the fingerprint is the upgrade, the day a test writes files.
#:
#: **A TEMPLATE AGES, FOR ONE PROCESS AT MOST.** A clone's seeded rows carry the
#: time the template was built, not the class's start, and the seeded
#: `spine.operators` rows carry that build's random ids, where the old fixture
#: minted both per class. Measured at fe53f429b, two builds 30 s apart: the data
#: dumps differ only in `spine.schema_migrations`, `spine.send_policy`,
#: `spine.tenants` and `spine.operators`. No `created_at`/`updated_at`/
#: `applied_at` read of those tables' seeded rows was found in `packages/` (a
#: grep, not a proof).
#: ponytail: no cap on a template's age inside a process; a shard's length is
#: the bound. Rebuild past N minutes if such a read ever appears.
_CLUSTER = """
SELECT md5(coalesce(string_agg(x, E'\\n' ORDER BY x), '')) FROM (
 SELECT 'role ' || row(rolname, rolsuper, rolinherit, rolcreaterole,
        rolcreatedb, rolcanlogin, rolreplication, rolbypassrls,
        rolconnlimit, rolpassword, rolvaliduntil)::text FROM pg_authid
 UNION ALL SELECT 'member ' || row(r.rolname, m.rolname, a.admin_option,
        a.inherit_option, a.set_option, g.rolname)::text
   FROM pg_auth_members a JOIN pg_authid r ON r.oid = a.roleid
   JOIN pg_authid m ON m.oid = a.member JOIN pg_authid g ON g.oid = a.grantor
 UNION ALL SELECT 'rolesetting ' || row(d.datname, r.rolname, s.setconfig)::text
   FROM pg_db_role_setting s LEFT JOIN pg_database d ON d.oid = s.setdatabase
   LEFT JOIN pg_authid r ON r.oid = s.setrole
  WHERE d.datname IS DISTINCT FROM 'postgres'
 UNION ALL SELECT 'setting ' || row(name, setting, source, pending_restart)::text
   FROM pg_settings WHERE source NOT IN ('default', 'client', 'session')
 UNION ALL SELECT 'file ' || row(name, setting, applied, error)::text
   FROM pg_file_settings
 UNION ALL SELECT 'tablespace ' || row(spcname, pg_get_userbyid(spcowner),
        spcacl, spcoptions)::text FROM pg_tablespace
 UNION ALL SELECT 'database ' || row(datname, pg_get_userbyid(datdba),
        encoding, datcollate, datctype, datistemplate, datallowconn,
        datconnlimit, datacl)::text FROM pg_database
  WHERE datname <> 'postgres'
 UNION ALL SELECT 'slot ' || slot_name FROM pg_replication_slots
 UNION ALL SELECT 'origin ' || roname FROM pg_replication_origin
 UNION ALL SELECT 'prepared ' || gid FROM pg_prepared_xacts
 UNION ALL SELECT 'comment ' || row(c.classoid::regclass, r.rolname, d.datname,
        t.spcname, c.description)::text FROM pg_shdescription c
   LEFT JOIN pg_authid r ON c.classoid = 'pg_authid'::regclass AND r.oid = c.objoid
   LEFT JOIN pg_database d ON c.classoid = 'pg_database'::regclass
        AND d.oid = c.objoid
   LEFT JOIN pg_tablespace t ON c.classoid = 'pg_tablespace'::regclass
        AND t.oid = c.objoid
  WHERE d.datname IS DISTINCT FROM 'postgres'
 UNION ALL SELECT 'seclabel ' || row(classoid::regclass, objoid, provider,
        label)::text FROM pg_shseclabel
 UNION ALL SELECT 'template1 ' || row(
        (SELECT count(*) FROM pg_class WHERE oid >= 16384),
        (SELECT count(*) FROM pg_proc WHERE oid >= 16384),
        (SELECT count(*) FROM pg_namespace WHERE oid >= 16384),
        (SELECT count(*) FROM pg_extension WHERE oid >= 16384),
        (SELECT count(*) FROM pg_largeobject_metadata),
        (SELECT count(*) FROM pg_default_acl),
        (SELECT count(*) FROM pg_event_trigger))::text
  WHERE current_database() = 'template1'
 UNION ALL SELECT 'file-in-pgdata ' || f FROM pg_ls_dir('.') f
 UNION ALL SELECT 'file-in-tmp ' || f FROM pg_ls_dir('/tmp') f
) cluster(x)
"""

_last_caller: str | None = None
_started_id: str | None = None
_started_pid: int | None = None
_lease: tuple[int, TextIO] | None = None
#: The template: (digest, the cluster's fingerprint when it was frozen,
#: `postgres`'s own description). None until this container's `_freeze` ends.
_frozen: tuple[str, str, str | None] | None = None


def _admin():
    import psycopg
    return psycopg.connect(_ADMIN_DSN, autocommit=True, connect_timeout=10)


def _end_connections(conn) -> None:
    conn.execute(
        "SELECT pg_terminate_backend(pid, 5000) FROM pg_stat_activity "
        "WHERE pid <> pg_backend_pid() AND backend_type = 'client backend'")
    conn.execute("DROP DATABASE IF EXISTS postgres WITH (FORCE)")


def _clone(conn, template: str, comment: str | None) -> None:
    _end_connections(conn)
    conn.execute(f'CREATE DATABASE postgres TEMPLATE "{template}"')
    if comment is not None:  # initdb's own words on `postgres`, carried over
        from psycopg import sql
        conn.execute(sql.SQL("COMMENT ON DATABASE postgres IS {}").format(
            sql.Literal(comment)))


def _state_dir() -> Path:
    checkout = REPO.stat()
    scope = hashlib.sha256(f"{REPO}\0{checkout.st_dev}\0{checkout.st_ino}".encode()).hexdigest()
    return Path(tempfile.gettempdir()) / f"libration-spine-db-{os.getuid()}-{scope}"


def _acquire_lease() -> Path:
    """Keep a Docker CID receipt per checkout and worker, across SIGKILL."""
    global _lease
    pid = os.getpid()
    if _lease is not None and _lease[0] == pid:
        return Path(_lease[1].name).with_suffix(".cid")
    if _lease is not None:  # Inherited from a fork, with ownership still in the parent.
        _lease[1].close()
        _lease = None
    directory = _state_dir()
    directory.mkdir(mode=0o700, exist_ok=True)
    info = directory.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise RuntimeError("test database receipt directory is not private")
    lock = directory / f"worker-{WORKER}.lock"
    handle = lock.open("a")
    try:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError as error:
        handle.close()
        raise RuntimeError(f"another process in this checkout owns test worker {WORKER}") from error
    except BaseException:
        handle.close()
        raise
    _lease = pid, handle
    return lock.with_suffix(".cid")


def _recorded_id(receipt: Path) -> str | None:
    try:
        value = receipt.read_text(encoding="ascii").strip()
    except FileNotFoundError:
        return None
    if not value:  # A create can fail before Docker writes its ID.
        return None
    if not _CID.fullmatch(value):
        raise RuntimeError("test database receipt does not contain a complete Docker ID")
    return value


def _checkout_label(receipt: Path) -> str:
    scope = hashlib.sha256(os.fsencode(receipt.parent.resolve() / receipt.name)).hexdigest()
    return f"libration.spine-test-owner={scope}"


def _recover_owned_id(receipt: Path) -> str | None:
    container_id = _recorded_id(receipt)
    if container_id is None:
        return None
    listed = _run("docker", "ps", "-a", "-q", "--no-trunc", "--filter", f"id={container_id}",
                  "--filter", f"label={_checkout_label(receipt)}")
    found = listed.stdout.decode().split()
    if listed.returncode or found not in ([], [container_id]):
        raise RuntimeError("Docker did not verify the test database receipt")
    return container_id if found else None


def _remove_owned(receipt: Path) -> None:
    global _started_id, _started_pid, _frozen
    container_id = _started_id if _started_pid == os.getpid() else _recover_owned_id(receipt)
    if container_id is not None:
        result = _run(*_RM, container_id)
        error = result.stderr.decode(errors="replace").strip()
        if result.returncode and not error.endswith(f"No such container: {container_id}"):
            raise RuntimeError(error or f"Docker removal failed with exit {result.returncode}")
    receipt.unlink(missing_ok=True)
    _started_id = _started_pid = _frozen = None


def _remove_started() -> None:
    try:
        remove_container()
    except Exception as error:
        who = f"db_util: worker {WORKER}: container {_started_id}"
        print(f"{who} not removed: {error}", file=sys.stderr, flush=True)


atexit.register(_remove_started)


def _shard_labels() -> tuple[str, ...]:
    run = os.environ.get("SPINE_TEST_RUN_ID")
    return ("--label", f"libration.spine-test-run={run}") if run else ()


def _create_container(*args: str) -> str:
    global _started_id, _started_pid
    receipt = _acquire_lease()
    # If this checkout's previous process died, reclaim its exact recorded ID.
    # Docker arbitrates the worker name. A conflicting name conveys no ownership.
    _remove_owned(receipt)
    try:
        # A cold test run can pull the image during create.
        result = _run("docker", "create", "--cidfile", str(receipt), "--name", CONTAINER,
                      "--label", _checkout_label(receipt), *_shard_labels(), *args, timeout=600)
        if result.returncode:
            raise RuntimeError("container create failed: " + result.stderr.decode(errors="replace"))
        _started_id = _recorded_id(receipt)
        if _started_id is None:
            raise RuntimeError("Docker create returned without a test database receipt")
        _started_pid = os.getpid()
        return _started_id
    except BaseException:
        _remove_started()
        raise


def _wait_for_postgres(container: str = CONTAINER) -> None:
    # The image's temporary initialization server accepts Unix sockets only.
    # The final server's TCP listener is ready for the first migration.
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        if _run("docker", "exec", container, "pg_isready", "-h", "127.0.0.1",
                "-U", "postgres").returncode == 0:
            return
        time.sleep(0.25)
    raise RuntimeError("postgres never became ready")


def _fresh_container(captured=None) -> None:
    """The pre-template protocol: a new container, readiness."""
    captured = captured if captured is not None else _capture()
    container_id = _create_container(
        "-e", "POSTGRES_PASSWORD=test", "-p", f"127.0.0.1:{PORT}:5432", IMAGE, *SERVER_ARGS)
    try:
        r = _run("docker", "start", container_id)
        if r.returncode:
            raise RuntimeError("container start failed: " + r.stderr.decode(errors="replace"))
        _initialize_container(container_id, captured)
    except BaseException:
        _remove_started()
        raise


def _initialize_container(container_id: str, captured) -> None:
    _wait_for_postgres(container_id)
    prior45 = None
    for mig in captured.migrations:
        if mig.version == '0046' and captured.bridge is not None:
            bridge = captured.bridge
            print(f'db_util: bootstrap captured {bridge.identity} sql_sha={bridge.sha}', flush=True)
            r = _run("docker", "exec", "-i", container_id, "psql", "-U", "postgres",
                     "-v", "ON_ERROR_STOP=1", "-qtA", stdin=bridge.source)
            if r.returncode != 0:
                raise RuntimeError('bootstrap failed or commit unknown: ' + r.stderr.decode())
            receipt = bridge.committed_receipt(r.stdout)
            prior45 = receipt['prior45_sha']
            print(bridge.checked_notice(r.stderr), flush=True)
            print(r.stdout.decode().strip(), flush=True)
        if mig.version == '0047':
            r = _run("docker", "exec", "-i", container_id, "psql", "-U", "postgres",
                     "-v", "ON_ERROR_STOP=1", "-q", stdin=bootstrap.PRE47)
            if r.returncode != 0:
                raise RuntimeError('pre0047 pending scope unproved: ' + r.stderr.decode())
        r = _run("docker", "exec", "-i", container_id, "psql", "-U", "postgres",
                 "-v", "ON_ERROR_STOP=1", "-q", stdin=mig.source)
        if r.returncode != 0:
            raise RuntimeError(f"{mig.name} failed: {r.stderr.decode()}")
        if mig.version == '0046' and prior45 is not None:
            r = _run("docker", "exec", "-i", container_id, "psql", "-U", "postgres",
                     "-v", "ON_ERROR_STOP=1", "-q", stdin=bootstrap.ledger_guard(prior45))
            if r.returncode != 0:
                raise RuntimeError('original45 changed across0046: ' + r.stderr.decode())


def _build(digest: str, captured) -> None:
    _fresh_container(captured)
    try:
        _freeze(digest)
    except BaseException:
        _remove_started()
        raise


def _freeze(digest: str) -> None:
    """Freeze the freshly migrated `postgres` as the template: renamed and
    closed to connections. `_frozen` keeps the digest, the cluster's
    fingerprint taken now, and `postgres`'s own description."""
    global _frozen
    import psycopg
    template = _template(digest)
    with _admin() as conn:
        comment = conn.execute(
            "SELECT shobj_description(oid, 'pg_database') FROM pg_database "
            "WHERE datname = 'postgres'").fetchone()[0]
        for attempt in range(5):
            try:
                _end_connections_on_postgres(conn)
                conn.execute(f'ALTER DATABASE postgres RENAME TO "{template}"')
                break
            except psycopg.errors.ObjectInUse:
                if attempt == 4:
                    raise
                time.sleep(1)
        conn.execute(f'ALTER DATABASE "{template}" '
                     "WITH IS_TEMPLATE true ALLOW_CONNECTIONS false")
        fingerprint = conn.execute(_CLUSTER).fetchone()[0]
        _clone(conn, template, comment)
    _frozen = (digest, fingerprint, comment)


def _end_connections_on_postgres(conn) -> None:
    conn.execute(
        "SELECT pg_terminate_backend(pid, 5000) FROM pg_stat_activity "
        "WHERE pid <> pg_backend_pid() AND datname = 'postgres'")


def _running_owned() -> bool:
    if _started_id is None or _started_pid != os.getpid():
        return False
    seen = _run("docker", "inspect", "--format", "{{.Name}} {{.State.Running}}", _started_id)
    return seen.returncode == 0 and seen.stdout.decode().split() == [f"/{CONTAINER}", "true"]


def _reuse(digest: str) -> str | None:
    """Clone if the name's running container is the one this process started,
    its template is for these migrations, and the cluster is unchanged (the
    fingerprint's `database` term sees the template dropped or its attributes
    altered, and not its contents). Returns None on success, else the reason
    the container must be rebuilt."""
    import psycopg
    if _started_pid != os.getpid():
        return "this process has started no container"
    if not _running_owned():
        return "the name's container is not the running one this process started"
    if _frozen is None or _frozen[0] != digest:
        return "no template for these migration files"
    try:
        conn = _admin()
    except psycopg.OperationalError:
        return "the server does not answer"
    with conn:
        if _frozen[1] != conn.execute(_CLUSTER).fetchone()[0]:
            return "cluster-level state changed"
        _clone(conn, _template(digest), _frozen[2])
    print(f'db_util: warm template reuse {digest}; no new cold bridge execution', flush=True)
    return None


def start_db() -> None:
    """Give the calling class a fresh `postgres`, as the full migration run
    leaves it within the limits named above `_CLUSTER`, on the container this
    process started."""
    global _last_caller
    caller = sys._getframe(1)
    module = caller.f_globals.get("__name__")
    name = f"{module}:{caller.f_code.co_qualname}"
    captured = _capture()
    digest = captured.digest
    why = _reuse(digest)
    if why is not None:
        if _last_caller is not None:
            why = f"db_util: worker {WORKER}: {why}, after {_last_caller}"
            print(f"{why}; rebuilding {CONTAINER} for {name}",
                  file=sys.stderr, flush=True)
        _build(digest, captured)
    _last_caller = name


def stop_db() -> None:
    """The container and its template stay for this process's next
    `start_db()`."""
    if not _running_owned():
        return
    import psycopg
    try:
        with _admin() as conn:
            _end_connections(conn)
    except psycopg.Error:
        pass


def remove_container() -> None:
    global _lease
    if _lease is None or _lease[0] != os.getpid():
        return
    handle = _lease[1]
    _remove_owned(Path(handle.name).with_suffix(".cid"))
    handle.close()
    _lease = None
