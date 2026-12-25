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
import math
import os
import re
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import NamedTuple
from unittest import mock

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
_lease: tuple[int, int, Path] | None = None
_atexit_registered: bool = False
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


def _release_lease() -> None:
    global _started_id, _started_pid, _frozen, _lease
    lease = _lease
    _lease = None
    _started_id = _started_pid = _frozen = None
    if lease is not None:
        os.close(lease[1])


def _acquire_lease() -> Path:
    """Keep a Docker CID receipt per checkout and worker, across SIGKILL."""
    global _lease, _atexit_registered
    pid = os.getpid()
    if _lease is not None and _lease[0] == pid:
        return _lease[2]
    if _lease is not None:  # Inherited from a fork, with ownership still in the parent.
        _release_lease()
    directory = _state_dir()
    directory.mkdir(mode=0o700, exist_ok=True)
    info = directory.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) % 0o100:
        raise RuntimeError("test database receipt directory is not private")
    lock = directory / f"worker-{WORKER}.lock"
    fd = os.open(lock, os.O_CREAT | os.O_RDONLY | os.O_NOFOLLOW, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError as error:
        os.close(fd)
        raise RuntimeError(f"another process in this checkout owns test worker {WORKER}") from error
    except BaseException:
        os.close(fd)
        raise
    receipt = lock.with_suffix(".cid")
    _lease = (pid, fd, receipt)
    if not _atexit_registered:
        atexit.register(_remove_started)
        _atexit_registered = True
    return receipt


def _recorded_id(receipt: Path) -> str | None:
    """Return the recorded 64-hex container ID, or None if missing/empty; raise RuntimeError if corrupt."""
    try:
        value = receipt.read_text(encoding="ascii").strip()
    except FileNotFoundError:
        return None
    except UnicodeDecodeError as error:
        raise RuntimeError("test database receipt does not contain a complete Docker ID") from error
    if not value:  # A create can fail or be interrupted before Docker writes its ID.
        return None
    if len(value) != 64 or not all(ch in "0123456789abcdef" for ch in value):
        raise RuntimeError("test database receipt does not contain a complete Docker ID")
    return value


def _checkout_label(receipt: Path) -> str:
    scope = hashlib.sha256(os.fsencode(receipt.parent.resolve() / receipt.name)).hexdigest()
    return f"libration.spine-test-owner={scope}"


def _recover_owned_id(receipt: Path) -> str | None:
    container_id = _recorded_id(receipt)
    owner_label = _checkout_label(receipt)
    if container_id is not None:
        listed = _run("docker", "ps", "-a", "-q", "--no-trunc", "--filter", f"id={container_id}",
                      "--filter", f"label={owner_label}")
        found = listed.stdout.decode().split()
        if listed.returncode or found not in ([], [container_id]):
            raise RuntimeError("Docker did not verify the test database receipt")
        if found:
            return container_id
    # Under the exclusive per-checkout-worker flock, reclaim ONLY a container carrying
    # this exact lease's owner label and worker name (covers SIGKILL, killed `docker create`
    # CLI, or empty/absent receipt without ever touching foreign containers).
    listed = _run("docker", "ps", "-a", "-q", "--no-trunc",
                  "--filter", f"label={owner_label}",
                  "--filter", f"name=^/{CONTAINER}$")
    found = listed.stdout.decode().split()
    if listed.returncode or len(found) > 1:
        raise RuntimeError("Docker did not verify the test database owner label")
    if not found:
        return None
    recovered = found[0]
    if len(recovered) != 64 or not all(ch in "0123456789abcdef" for ch in recovered):
        raise RuntimeError("Docker returned an invalid container ID for the test database owner label")
    return recovered


def _remove_owned(receipt: Path) -> None:
    global _started_id, _started_pid, _frozen
    container_id = (
        _started_id
        if _started_pid == os.getpid()
        else _recover_owned_id(receipt)
    )
    if container_id is not None:
        result = _run(*_RM, container_id)
        error = result.stderr.decode(errors="replace").strip()
        if result.returncode and f"No such container: {container_id}" not in error:
            raise RuntimeError(error or f"Docker removal failed with exit {result.returncode}")
    try:
        os.unlink(receipt)
    except FileNotFoundError:
        pass
    _started_id = _started_pid = _frozen = None


def _remove_started() -> None:
    cid = _started_id if _started_pid == os.getpid() else None
    try:
        remove_container()
    except Exception as error:
        who = f"db_util: worker {WORKER}: container {cid or CONTAINER}"
        print(f"{who} not removed: {error}", file=sys.stderr, flush=True)


def _shard_labels() -> tuple[str, ...]:
    run = os.environ.get("SPINE_TEST_RUN_ID")
    return ("--label", f"libration.spine-test-run={run}") if run else ()


def _create_container(*args: str) -> str:
    global _started_id, _started_pid
    receipt = _acquire_lease()
    try:
        # If this checkout's previous process died, reclaim its exact recorded or
        # owner-labeled container. Docker arbitrates the worker name; a conflicting
        # name without our owner label conveys no ownership.
        _remove_owned(receipt)
    except BaseException:
        if _lease is not None and _lease[0] == os.getpid():
            _release_lease()
        raise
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
    pid = os.getpid()
    if _started_id is None or _started_pid != pid or _lease is None or _lease[0] != pid:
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
    if _started_pid != os.getpid() or _lease is None or _lease[0] != os.getpid():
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
    if _lease is None or _lease[0] != os.getpid():
        return
    receipt = _lease[2]
    try:
        _remove_owned(receipt)
    finally:
        _release_lease()


_CLOCK_SCHEMA = "test_clock"
_CLOCK_FUNCTIONS = (
    ("clock_timestamp", "VOLATILE"),
    ("now", "STABLE"),
    ("transaction_timestamp", "STABLE"),
    ("statement_timestamp", "STABLE"),
)


def step_clock(seconds: float, *conns) -> float:
    """Move the running test `postgres` database's clock by `seconds`
    (negative: back) for every session, function, and table default in it (#877).

    Installed lazily in `postgres` (never in the template, so template dumps
    and cluster fingerprints are untouched): a `test_clock` schema holding an
    offset row, four wrapper functions (`clock_timestamp`, `now`,
    `transaction_timestamp`, `statement_timestamp`) placed ahead of `pg_catalog`
    via `ALTER DATABASE postgres SET search_path`, and rebound column defaults
    on user tables so `DEFAULT now()` / `DEFAULT clock_timestamp()` read the
    same stepped clock. Already-open connections passed in `*conns` have their
    `search_path` updated immediately; new connections inherit the database
    setting automatically. Call `reset_clock(*conns)` on cleanup to restore the
    real clock for sibling tests in the same class.
    """
    delta = float(seconds)
    if not math.isfinite(delta):
        raise ValueError(f"step_clock requires a finite number of seconds, got {seconds!r}")
    import psycopg
    from psycopg import sql

    with psycopg.connect(DSN, autocommit=True, connect_timeout=10) as conn:
        installed = conn.execute(
            "SELECT 1 FROM pg_catalog.pg_namespace WHERE nspname = %s",
            (_CLOCK_SCHEMA,),
        ).fetchone() is not None
        if not installed:
            base_path = conn.execute("SHOW search_path").fetchone()[0]
            conn.execute(f"CREATE SCHEMA {_CLOCK_SCHEMA}")
            conn.execute(
                f"CREATE TABLE {_CLOCK_SCHEMA}.state ("
                "singleton boolean PRIMARY KEY DEFAULT true CHECK (singleton), "
                "offset_seconds double precision NOT NULL DEFAULT 0, "
                "base_search_path text NOT NULL)"
            )
            conn.execute(
                f"INSERT INTO {_CLOCK_SCHEMA}.state "
                "(singleton, offset_seconds, base_search_path) "
                "VALUES (true, 0, %s)",
                (base_path,),
            )
            conn.execute(
                f"CREATE TABLE {_CLOCK_SCHEMA}.defaults ("
                "schema_name text NOT NULL, "
                "table_name text NOT NULL, "
                "column_name text NOT NULL, "
                "original_fn text NOT NULL, "
                "PRIMARY KEY (schema_name, table_name, column_name))"
            )
            for fn, volatility in _CLOCK_FUNCTIONS:
                conn.execute(
                    f"CREATE FUNCTION {_CLOCK_SCHEMA}.{fn}() RETURNS timestamptz "
                    f"LANGUAGE sql {volatility} AS $$ "
                    f"SELECT pg_catalog.{fn}() OPERATOR(pg_catalog.+) "
                    "pg_catalog.make_interval(secs => "
                    f"(SELECT offset_seconds FROM {_CLOCK_SCHEMA}.state WHERE singleton)) "
                    "$$"
                )
            conn.execute(f"GRANT USAGE ON SCHEMA {_CLOCK_SCHEMA} TO PUBLIC")
            conn.execute(f"GRANT SELECT ON {_CLOCK_SCHEMA}.state TO PUBLIC")
            conn.execute(
                f"GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA {_CLOCK_SCHEMA} TO PUBLIC"
            )
            fn_exprs = [f"{fn}()" for fn, _ in _CLOCK_FUNCTIONS] + [
                f"pg_catalog.{fn}()" for fn, _ in _CLOCK_FUNCTIONS
            ]
            cols = conn.execute(
                "SELECT n.nspname, c.relname, a.attname, "
                "pg_catalog.pg_get_expr(d.adbin, d.adrelid) "
                "FROM pg_catalog.pg_attrdef d "
                "JOIN pg_catalog.pg_class c ON c.oid = d.adrelid "
                "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
                "JOIN pg_catalog.pg_attribute a "
                "ON a.attrelid = d.adrelid AND a.attnum = d.adnum "
                "WHERE c.relkind IN ('r', 'p') "
                "AND n.nspname NOT IN ('pg_catalog', 'information_schema', %s) "
                "AND pg_catalog.left(n.nspname, 8) <> 'pg_toast' "
                "AND pg_catalog.left(n.nspname, 7) <> 'pg_temp' "
                "AND NOT a.attisdropped "
                "AND pg_catalog.pg_get_expr(d.adbin, d.adrelid) = ANY(%s) "
                "ORDER BY n.nspname, c.relname, a.attnum",
                (_CLOCK_SCHEMA, fn_exprs),
            ).fetchall()
            for schema_name, table_name, column_name, expr in cols:
                fn = expr.removeprefix("pg_catalog.").removesuffix("()")
                conn.execute(
                    f"INSERT INTO {_CLOCK_SCHEMA}.defaults "
                    "(schema_name, table_name, column_name, original_fn) "
                    "VALUES (%s, %s, %s, %s)",
                    (schema_name, table_name, column_name, fn),
                )
                conn.execute(
                    sql.SQL(
                        "ALTER TABLE {}.{} ALTER COLUMN {} SET DEFAULT {}.{}()"
                    ).format(
                        sql.Identifier(schema_name),
                        sql.Identifier(table_name),
                        sql.Identifier(column_name),
                        sql.Identifier(_CLOCK_SCHEMA),
                        sql.Identifier(fn),
                    )
                )
            conn.execute(
                f"ALTER DATABASE postgres SET search_path = "
                f"{_CLOCK_SCHEMA}, pg_catalog, {base_path}"
            )
        else:
            base_path = conn.execute(
                f"SELECT base_search_path FROM {_CLOCK_SCHEMA}.state WHERE singleton"
            ).fetchone()[0]
        offset = conn.execute(
            f"UPDATE {_CLOCK_SCHEMA}.state "
            "SET offset_seconds = offset_seconds + %s "
            "WHERE singleton RETURNING offset_seconds",
            (delta,),
        ).fetchone()[0]

    desired = f"{_CLOCK_SCHEMA}, pg_catalog, {base_path}"
    for existing in conns:
        if existing is None or existing.closed:
            continue
        current = existing.execute("SHOW search_path").fetchone()[0]
        if not current.startswith(f"{_CLOCK_SCHEMA},"):
            existing.execute(f"SET search_path TO {desired}")
    return float(offset)


def reset_clock(*conns) -> None:
    """Undo `step_clock` on the running `postgres` database and any open
    connections passed in. Idempotent: a no-op if `step_clock` was never called
    or the database is already stopped."""
    import psycopg
    from psycopg import sql

    try:
        conn = psycopg.connect(DSN, autocommit=True, connect_timeout=10)
    except psycopg.OperationalError:
        conn = None
    if conn is not None:
        with conn:
            installed = conn.execute(
                "SELECT 1 FROM pg_catalog.pg_namespace WHERE nspname = %s",
                (_CLOCK_SCHEMA,),
            ).fetchone() is not None
            if installed:
                conn.execute("ALTER DATABASE postgres RESET search_path")
                rows = conn.execute(
                    f"SELECT schema_name, table_name, column_name, original_fn "
                    f"FROM {_CLOCK_SCHEMA}.defaults "
                    "ORDER BY schema_name, table_name, column_name"
                ).fetchall()
                for schema_name, table_name, column_name, fn in rows:
                    conn.execute(
                        sql.SQL(
                            "ALTER TABLE {}.{} ALTER COLUMN {} "
                            "SET DEFAULT pg_catalog.{}()"
                        ).format(
                            sql.Identifier(schema_name),
                            sql.Identifier(table_name),
                            sql.Identifier(column_name),
                            sql.Identifier(fn),
                        )
                    )
                for fn, _ in _CLOCK_FUNCTIONS:
                    conn.execute(f"DROP FUNCTION {_CLOCK_SCHEMA}.{fn}()")
                conn.execute(f"DROP TABLE {_CLOCK_SCHEMA}.defaults")
                conn.execute(f"DROP TABLE {_CLOCK_SCHEMA}.state")
                conn.execute(f"DROP SCHEMA {_CLOCK_SCHEMA}")
    for existing in conns:
        if existing is None or existing.closed:
            continue
        if existing.info.transaction_status == psycopg.pq.TransactionStatus.IDLE:
            try:
                existing.execute("RESET search_path")
            except psycopg.Error:
                pass


class Read(NamedTuple):
    """One statement as the server ran it, seen from one table (`planned`)."""
    role: str       # the role it ran as
    scans: list     # how it scanned the table
    visited: float  # rows of the table it looked at, kept or thrown away
    pages: int      # pages it touched in all, those of its functions included
    indexes: set    # every index in its plan


def _nodes(plan: dict):
    yield plan
    for child in plan.get("Plans", ()):
        yield from _nodes(child)


def planned(read, relation: str, table: str | None = None):
    """Run `read`; return its answer and one `Read` of `table` for each
    statement it sent with `relation` after a FROM or a JOIN. Name `table`
    (without its schema) when `relation` is a view over it.

    Each statement is explained on its own connection, in its own role and with
    its own parameters, just before it runs, and what the explaining did is
    rolled back.

    **THE GROWTH TEST:** the same act on a history and on four times that
    history; `visited` and `pages` may each differ by 10 at most. Compare both:
    `visited` cannot see an index walked from end to end for one row. Run the
    act once before, because a connection's first statements also read the
    catalogue. The plan is the one made for these parameters; the one plan that
    a long-lived connection keeps for all of them is not seen."""
    import psycopg
    table = table or relation.rpartition(".")[2]
    names = re.compile(rf"\b(?:FROM|JOIN)\s+{re.escape(relation)}\b", re.I)
    seen = []
    real = psycopg.Cursor.execute

    def execute(cur, query, params=None, **kw):
        if isinstance(query, str) and names.search(query):
            with cur.connection.transaction(force_rollback=True):
                probe = cur.connection.cursor()
                real(probe, "SELECT current_user::text")
                role = probe.fetchone()[0]
                real(probe, "EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) "
                     + query, params)
                plan = probe.fetchone()[0][0]["Plan"]
            nodes = list(_nodes(plan))
            over = [n for n in nodes if n.get("Relation Name") == table]
            assert over, f"the plan never reaches {table}: {query}"
            seen.append(Read(
                role, [n["Node Type"] for n in over],
                sum((n["Actual Rows"] + n.get("Rows Removed by Filter", 0)
                     + n.get("Rows Removed by Index Recheck", 0))
                    * n["Actual Loops"] for n in over),
                plan["Shared Hit Blocks"] + plan["Shared Read Blocks"],
                {n["Index Name"] for n in nodes if "Index Name" in n}))
        return real(cur, query, params, **kw)

    with mock.patch.object(psycopg.Cursor, "execute", execute):
        answer = read()
    return answer, seen
