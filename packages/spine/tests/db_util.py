# Test-side Docker protocol (the db-apply harness's Live-rule pattern,
# duplicated minimally on purpose — the harness stays the gate, tests stay
# tests).
# Deps (psycopg) are REQUIRED: absence FAILS the suite, never skips (D-081.4).
#
# **ONE CONTAINER PER PROCESS, ONE TEMPLATE PER MIGRATION SET, ONE CLONE PER
# CLASS (suite-speed, makers 7108 and 7140, 2026-11-03).** `start_db()` used to
# remove and re-create the container and apply every migration, one `docker
# exec` at a time, for every class. It now builds that exact database once per
# process unless a rebuild fires (the old protocol: `_fresh_container()`),
# freezes it as a template named by a digest of the migration files' bytes,
# and gives every later class of that process `postgres` re-created FROM that
# template after every client backend is told to terminate. What the class
# sees is what the old protocol left, within the limits named in the block
# above `_CLUSTER`. Part of what lives outside a database is fingerprinted, by
# the terms `_CLUSTER` lists, when the template is built, and compared before
# every clone. A difference among those terms rebuilds the container from
# nothing, exactly as before; a change those terms do not read does not.
# Witnesses: `test_db_template.py`.
#
# A process's first `start_db()` removes whatever stands under the name and
# builds.
import atexit
import hashlib
import os
import subprocess
import sys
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

# `-c max_connections=150`: AC-10's founder leg runs 100 CONCURRENT
# create races on one correlation key, each on its own connection.
SERVER_ARGS = ("-c", "max_connections=150")

_ADMIN_DSN = DSN.rsplit("/", 1)[0] + "/template1"


def _run(*args: str, stdin: bytes | None = None, timeout: int = 120):
    return subprocess.run(args, input=stdin, capture_output=True,
                          timeout=timeout)


_RM = ("docker", "rm", "-f", "-v")


def _digest() -> str:
    """The migration set's identity: every file's name and bytes, in apply
    order. Read at CALL time, so a test that patches `MIGRATIONS` (a
    historical subset, an appended plant) gets its own template."""
    h = hashlib.sha256()
    for mig in MIGRATIONS:
        data = Path(mig).read_bytes()
        h.update(b"\0" + Path(mig).name.encode() + b"\0")
        h.update(len(data).to_bytes(8, "big") + data)
    return h.hexdigest()


def _template(digest: str) -> str:
    return "spine_tmpl_" + digest[:40]


#: **WHAT THE FINGERPRINT COMPARES.** A database copy carries its own schema,
#: data, sequences and the grants made inside it; it cannot carry or reset what
#: PostgreSQL keeps cluster-wide. A database's own ACL, role settings,
#: connection limit, owner and comment do not come with a clone (`_clone`
#: carries the comment back); no migration sets any of them, by a grep over
#: `db/migrations`, and door 7227 drove the first four through `_clone`. These
#: terms are rendered to one digest: roles and their attributes and passwords,
#: memberships, role and global settings, every setting not from a client or
#: session (ALTER SYSTEM shows in `pg_file_settings` before a reload and in
#: `pg_settings` after), tablespaces, every database but the class's own
#: `postgres`, replication slots and
#: origins (a subscription shows as its origin, measured), prepared
#: transactions, shared comments and security labels, seven counts of
#: `template1`'s user objects
#: (relations, functions, schemas and extensions by OID, large objects, default
#: ACLs and event triggers; `template1` is the admin session's own database,
#: and the default template of any CREATE DATABASE a test runs), and the file
#: names at the top of the data directory and in /tmp. The `template1` term
#: counts objects and compares none.
#:
#: **WHAT IT DOES NOT SEE** (a clone keeps it): the container's
#: filesystem beyond those two listings; the built-in objects of `template1`
#: and anything in `template0`; any other kind of object in `template1` (forced
#: by door 7227: a domain, an enum, a collation, a text-search configuration, a
#: cast, an operator; by door 7228: a type); a change inside a count (one user
#: table replaced by another); `pg_parameter_acl`, which no term reads (a
#: `GRANT SET ON PARAMETER`); the template's own contents when it is opened,
#: written and closed again; the cluster's statistics counters, and its
#: transaction-id and OID counters, which only advance; anything a class's own
#: leaked thread or child process does after the clone (the old fixture shared
#: that one: a leaked client reconnected to the next container too). Forced,
#: the changes just named in `template1` and in `pg_parameter_acl` moved no
#: fingerprint and rebuilt nothing. The next class's `postgres` is cloned from
#: the template and not from `template1`, so of those `template1` objects only
#: a default `CREATE DATABASE` inherits one, while `pg_parameter_acl` reaches
#: the next class's cluster directly.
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
#: What this process started: the id `docker run` printed, and the pid that ran
#: it.
_started_id: str | None = None
_started_pid: int | None = None
#: The template: (digest, the cluster's fingerprint when it was frozen,
#: `postgres`'s own description). None until this container's `_freeze` ends.
_frozen: tuple[str, str, str | None] | None = None


def _admin():
    import psycopg
    return psycopg.connect(_ADMIN_DSN, autocommit=True, connect_timeout=10)


def _end_connections(conn) -> None:
    """Every other client backend in the cluster is told to terminate and
    waited for (5 s each), then the class database is dropped by force, so the
    connections, locks, listeners and sessions of backends that exit do not
    reach the next class."""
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


def _remove_started() -> None:
    if _started_pid != os.getpid():
        return
    try:
        r = _run(*_RM, _started_id)
        failed = r.stderr.decode(errors="replace") if r.returncode else None
    except Exception as e:
        failed = repr(e)
    if failed is not None:
        who = f"db_util: worker {WORKER}: container {_started_id}"
        print(f"{who} not removed at exit: {failed}", file=sys.stderr, flush=True)


def _fresh_container() -> None:
    """The pre-template protocol: a new container, readiness, and every
    migration applied to `postgres` one `docker exec psql` at a time."""
    global _started_id, _started_pid, _frozen
    _frozen = None
    _run(*_RM, CONTAINER)
    # timeout 600: a cold CI runner's first image pull rides this call
    # (the pass-1 door's F6).
    r = _run("docker", "run", "-d", "--name", CONTAINER,
             "-e", "POSTGRES_PASSWORD=test", "-p", f"{PORT}:5432", IMAGE,
             *SERVER_ARGS,
             timeout=600)
    if r.returncode != 0:
        raise RuntimeError(f"container start failed: {r.stderr.decode()}")
    if _started_pid is None:
        atexit.register(_remove_started)
    _started_id, _started_pid = r.stdout.decode().strip(), os.getpid()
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
                 "-v", "ON_ERROR_STOP=1", "-q", stdin=Path(mig).read_bytes())
        if r.returncode != 0:
            raise RuntimeError(f"{Path(mig).name} failed: {r.stderr.decode()}")


def _build(digest: str) -> None:
    _fresh_container()
    _freeze(digest)


def _freeze(digest: str) -> None:
    """Freeze the freshly migrated `postgres` as the template: renamed (so
    the one built by the old protocol is never itself handed out) and closed
    to connections. `_frozen` keeps the digest, the cluster's fingerprint
    taken now, and `postgres`'s own description (initdb writes one, and a
    database made by CREATE DATABASE has none)."""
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


def _reuse(digest: str) -> str | None:
    """Clone if the name's running container is the one this process started,
    its template is for these migrations, and the cluster is unchanged (the
    fingerprint's `database` term sees the template dropped or its attributes
    altered, and not its contents). Returns None on success, else the reason
    the container must be rebuilt."""
    import psycopg
    if _started_pid != os.getpid():
        return "this process has started no container"
    seen = _run("docker", "inspect", "--format", "{{.Id}} {{.State.Running}}",
                CONTAINER)
    if seen.stdout.decode().split() != [_started_id, "true"]:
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
    return None


def start_db() -> None:
    """Give the calling class a fresh `postgres`, as the full migration run
    leaves it within the limits named above `_CLUSTER`, on the container this
    process started."""
    global _last_caller
    caller = sys._getframe(1)
    module = caller.f_globals.get("__name__")
    name = f"{module}:{caller.f_code.co_qualname}"
    digest = _digest()
    why = _reuse(digest)
    if why is not None:
        if _last_caller is not None:
            why = f"db_util: worker {WORKER}: {why}, after {_last_caller}"
            print(f"{why}; rebuilding {CONTAINER} for {name}",
                  file=sys.stderr, flush=True)
        _build(digest)
    _last_caller = name


def stop_db() -> None:
    """End the class's database: every client backend told to terminate and
    `postgres` dropped. The container and its template stay for this process's
    next `start_db()`."""
    import psycopg
    try:
        with _admin() as conn:
            _end_connections(conn)
    except psycopg.Error:
        pass


def remove_container() -> None:
    _run(*_RM, CONTAINER)
