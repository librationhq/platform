"""The completion walk's case, its stand-ins and its report (#640).

Not a test module: `test_completion_walk.py` holds the steps. This file holds
what the steps share and what no step decides: the fictional case (every
name, number and address is fictional: `example.edu`, `555-01xx`, the seeded
synthetic campus of 0032), the stand-in carrier that is every phone and the
pager, the stand-in mail wire, the observer that asks the database who each
new connection is, the database's own count of every login, the restart of
the walk's own database container, and the tables the module prints. The test results are
the source of truth for the tables; this file only renders them.
"""
import json
import os
import pathlib
import re
import signal
import subprocess
import sys
import threading
import time

from packages.spine.notify.sms import SendRefused

REPO = pathlib.Path(__file__).resolve().parents[3]

#: The case's one campus is the seeded fictional campus (0001, 0032); the
#: seat of another campus is a second fictional campus the fixture adds.
OTHER_TENANT = "00000000-0000-4000-8000-0000000000b2"

#: The access problem: the seeded opener and the desk it routes to (0032).
OPENER = "asset-opener-aspen-w"
DOORS = "seat-doors-access"
PLACE = "Aspen west door opener"
DESK = "Doors and access duty desk"
#: Who her page says has it when routing runs after hours (0032's
#: `backup_to` edge from the doors desk). The walk's beats run on a fixed
#: clock (`test_living_loop.NOW`, 07:00 on the campus), which is after hours:
#: that clock, a stand-in, is why her page names this role and not the desk.
AFTER_HOURS_ROLE = "Campus access coordinator"

#: The people. The member reports by web and holds only her receipt; the
#: person in harm's way uses the entrance and holds only her phone.
MEMBER = "walk-member@example.edu"
WITNESS = "walk-witness@example.edu"          # danger words, by web
HARMED = "walk-harmed"                          # in harm's way: reached
REFUSED = "walk-refused"                        # the carrier refuses
STOPPED = "walk-stopped"                        # texted STOP beforehand
PHONE = {HARMED: "+15550171", REFUSED: "+15550172", STOPPED: "+15550173"}
MAIL = {ref: f"{ref}@example.edu" for ref in PHONE}
TEXTER = "+15550174"                            # danger words, by text
PAGER = "+15550175"                             # the on-call's phone

#: The seats, each signing in with her own seat on her own campus (0092 seeds
#: the first three with this password; the fixture seats the fourth and the
#: other campus's one the same way).
PASSWORD = "meridian-sandbox"
APPROVER = "dean-rivera"
DISPATCHER = "ops-lead"
ASSIGNEE = "r-okafor"
ONCALL = "walk-oncall"
ELSEWHERE = "walk-elsewhere"                    # a seat of another campus

#: The logins. Test-only passwords for test-only logins in the class's own
#: database, as `db/apply_harness.py:972` makes them.
APP_ROLE, APP_PASSWORD = "spine_app", "walk-app-login"
READ_ROLE, READ_PASSWORD = "spine_walk_reader", "walk-read-login"

#: What stood in for the real thing, each said where it changes what a row
#: may claim.
STAND_INS = (
    "the scripted model (worker.Understanding with a fixed answer per step; "
    "no provider)",
    "the stand-in SMS wire (walk_case.Carrier: every phone of the case and "
    "the pager; its message list is a file every process of the walk "
    "shares)",
    "the stand-in carrier's message list, asked by `lookup(client_ref)`: "
    "the product's reconcile reads it (notify/send.py reconcile_ambiguous); "
    "no product adapter has a lookup today, so step 8b's 'nothing sent "
    "twice' holds for a carrier that keeps one",
    "the stand-in carrier's inbound leg: the walk posts the texter's words "
    "as JSON to the unauthenticated fake-Twilio webhook "
    "(/webhooks/sms/inbound) and hands the reply in the response to her "
    "phone",
    "the stand-in email wire (walk_case.Mail): step 1.5 reads that nothing "
    "reached any address (the email leg waits queued behind SMS for the "
    "campus's cascade window, and the notice ends first); step 5.3 reads "
    "the apology at the harmed person's address",
    "the stand-in pager (the on-call roster's phone at the stand-in carrier; "
    "page_delivery over the SMS seam); every page body is the same "
    "sentence, so a page's kind is read in the on-call's own session",
    "the local timestamp authority (openssl, test_proof_export's local TSA)",
    "the producer's head the stranger checks against (head_seq, head_hash), "
    "read by the walk from spine.chain_state on its reader login: no "
    "public route publishes it",
    "the stand-in work-order system (the product's own store; closed by the "
    "console route; no CMMS)",
    "an in-process transport (fastapi TestClient over the app object, also "
    "in the second API process)",
    "a fixed clock for the worker's beats (test_living_loop.NOW: 07:00 on "
    "the campus, after hours, so routing hands the doors desk's work to its "
    "backup and the page lane pages); the routes, the send clock and the "
    "database run on the real clock",
    "no browser: no screen is driven; served pages are read as bytes, and "
    "every screen a step names is listed as keyboard reach NOT PROVED",
    "a restart, stood in by a second API process: a new interpreter started "
    "while the first still serves",
    "who connects as what is asked at connect through psycopg's "
    "Connection.connect (psycopg.connect, and every subclass that does not "
    "define its own connect) and AsyncConnection.connect, and counted from "
    "the database's side by a login trigger in the class's own database "
    "(walk_audit.logins); no pool is used in the tree. Unseen by both: a "
    "connection to another database of the cluster, and a superuser's "
    "connection that turns event triggers off at its own start; unseen at "
    "connect but counted by the database: a connection opened below "
    "psycopg's Connection (libpq directly), listed under 'the database saw'",
)


class Store:
    """A message list kept in one file, so a worker process the walk starts
    and the walk itself see the same carrier."""

    def __init__(self, path):
        self.path = str(path)
        self._lock = threading.Lock()

    def add(self, row):
        with self._lock, open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
            f.flush()
            os.fsync(f.fileno())

    def rows(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                return [json.loads(line) for line in f if line.strip()]
        except FileNotFoundError:
            return []


class Carrier:
    """The stand-in carrier: `notify/sms.py`'s protocol, the message list a
    reconcile may ask (`lookup`), and the inbound leg. It is every phone of
    the case and the on-call's pager, so a test reads a person's messages at
    her own number, the receiving side. No provider, no credential and no
    network behind it.

    `hold`: {endpoint: callable} called inside a send to that number before
    the carrier answers, once: a send kept in flight on purpose.
    `die_on`: a number whose send kills this process with SIGKILL after the
    carrier has taken the message and before it answers: a worker that dies
    with a send in flight."""

    wire = "fake"

    def __init__(self, store, refuse=(), hold=None, die_on=None):
        self.store = store if isinstance(store, Store) else Store(store)
        self.refuse = set(refuse)
        self.hold = dict(hold or {})
        self.die_on = die_on

    def send(self, *, endpoint, body, client_ref):
        if endpoint in self.refuse:
            raise SendRefused("the carrier refused this number")
        self.store.add({"wire": "sms", "endpoint": endpoint, "body": body,
                        "client_ref": client_ref})
        if endpoint == self.die_on:
            os.kill(os.getpid(), signal.SIGKILL)
        held = self.hold.pop(endpoint, None)
        if held is not None:
            held()
        return f"SM-{client_ref[:8]}"

    def lookup(self, *, client_ref):
        """The carrier's message list: the provider's ref for a send that
        carried this client ref, or None."""
        for row in self.store.rows():
            if row.get("wire") == "sms" and row["client_ref"] == client_ref:
                return f"SM-{client_ref[:8]}"
        return None

    @property
    def sent(self):
        return [(r["endpoint"], r["body"], r["client_ref"])
                for r in self.store.rows() if r.get("wire") in ("sms", "reply")]

    def phone(self, endpoint):
        """What one phone holds, in order: every message the carrier took
        for that number, the campus's replies to her texts included."""
        return [r["body"] for r in self.store.rows()
                if r.get("wire") in ("sms", "reply")
                and r["endpoint"] == endpoint]

    def text_in(self, client, *, from_number, body):
        """The inbound leg: her phone texts the campus; the carrier posts it
        to the product's webhook and hands the reply to her phone."""
        r = client.post("/webhooks/sms/inbound",
                        json={"from_number": from_number, "body": body})
        if r.status_code == 200 and r.json().get("reply"):
            self.store.add({"wire": "reply", "endpoint": from_number,
                            "body": r.json()["reply"], "client_ref": "reply"})
        return r


class Mail:
    """The stand-in email wire (`notify/email.py`'s protocol), on the same
    kind of shared list."""

    wire = "fake"

    def __init__(self, store):
        self.store = store if isinstance(store, Store) else Store(store)

    def send(self, *, endpoint, subject, body, client_ref):
        self.store.add({"wire": "email", "endpoint": endpoint,
                        "subject": subject, "body": body,
                        "client_ref": client_ref})
        return f"EM-{client_ref[:8]}"

    def inbox(self, address):
        return [r["body"] for r in self.store.rows()
                if r.get("wire") == "email" and r["endpoint"] == address]


# ── who each connection is, asked at connect ─────────────────────────────────
#: One read, on the new connection, before its opener uses it: the login, the
#: role it acts as, whether that role is a superuser or bypasses row
#: security, whether row security is on, and how many campuses it sees with
#: no campus set (row security binding sees none).
#: The last two columns are the connection's own key (its server process and
#: that process's start, in microseconds), the key the database's own count
#: of logins carries too.
WHO = ("SELECT session_user::text, current_user::text, r.rolsuper, "
       "r.rolbypassrls, current_setting('row_security'), "
       "(SELECT count(*) FROM spine.tenants)::int, pg_backend_pid(), "
       "(SELECT (extract(epoch FROM a.backend_start) * 1000000)::bigint "
       "FROM pg_stat_activity a WHERE a.pid = pg_backend_pid()) "
       "FROM pg_roles r WHERE r.rolname = current_user")

#: What every connection the product opens must answer.
APP_IDENTITY = [APP_ROLE, APP_ROLE, False, False, "on", 0]


def _opener():
    """The product module that opened the connection, innermost first, or
    the walk's own module when no product frame is on the stack."""
    frame, own = sys._getframe(2), None
    while frame is not None:
        name = frame.f_globals.get("__name__", "")
        if name.startswith("packages.spine.") and not name.startswith(
                "packages.spine.tests"):
            return name
        if own is None and not name.startswith(("psycopg", __name__)):
            own = name
        frame = frame.f_back
    return f"walk:{own}"


def kind_of(opener):
    """The report's word for who opened a connection."""
    if opener.startswith("walk:"):
        return "walk"
    if opener.startswith("packages.spine.api."):
        return "API"
    if opener == "packages.spine.intake.worker":
        return "intake worker"
    return "worker"


#: Every entry by which code in this process can open a psycopg connection,
#: as the tree stands (a search of packages/, db/, road/ and verifier/: every
#: product module dials `psycopg.connect`; operations/beat_watch.py dials a
#: subclass's `Connection.connect`; nothing uses AsyncConnection, and no
#: module imports psycopg_pool, which would dial `connection_class.connect`).
ENTRIES = ("psycopg.connect", "psycopg.Connection.connect and every subclass "
           "that does not define its own", "psycopg.AsyncConnection.connect "
           "and its subclasses")


class Logins:
    """Asks the database who each new connection is, at connect, and keeps
    the answer with the step it happened in. It wraps every entry `ENTRIES`
    names: `Connection.connect` and `AsyncConnection.connect` at the class
    (so a subclass, and a pool that dials its connection class, go through
    it) and `psycopg.connect`, which psycopg binds once at import. It runs
    `WHO` on the new connection and hands it back unchanged. What it cannot
    see (a connection opened below psycopg's Connection) the database's own
    count of logins (`AUDIT`) sees."""

    def __init__(self, echo=False):
        self.seen = []          # [step, opener, identity, key]
        self.step = "fixture"
        self.echo = echo
        self._lock = threading.Lock()
        self._undo = None

    def install(self):
        import psycopg
        from psycopg.rows import tuple_row
        sync_cls, async_cls = psycopg.Connection, psycopg.AsyncConnection
        sync_orig = sync_cls.__dict__["connect"]
        async_orig = async_cls.__dict__["connect"]
        plain = psycopg.connect
        walk = self

        def connect(cls, *args, **kwargs):
            conn = sync_orig.__func__(cls, *args, **kwargs)
            opener = _opener()
            try:
                with conn.cursor(row_factory=tuple_row) as cur:
                    cur.execute(WHO)
                    row = list(cur.fetchone())
                if not conn.autocommit:
                    conn.rollback()
            except Exception as exc:  # noqa: BLE001 — said in the report
                row = [f"unasked ({type(exc).__name__})"]
                if not conn.autocommit:
                    conn.rollback()
            walk.note(walk.step, opener, row[:6], row[6:8])
            return conn

        async def aconnect(cls, *args, **kwargs):
            conn = await async_orig.__func__(cls, *args, **kwargs)
            opener = _opener()
            try:
                async with conn.cursor(row_factory=tuple_row) as cur:
                    await cur.execute(WHO)
                    row = list(await cur.fetchone())
                if not conn.autocommit:
                    await conn.rollback()
            except Exception as exc:  # noqa: BLE001 — said in the report
                row = [f"unasked ({type(exc).__name__})"]
                if not conn.autocommit:
                    await conn.rollback()
            walk.note(walk.step, opener, row[:6], row[6:8])
            return conn

        sync_cls.connect = classmethod(connect)
        async_cls.connect = classmethod(aconnect)
        psycopg.connect = sync_cls.connect

        def undo():
            sync_cls.connect = sync_orig
            async_cls.connect = async_orig
            psycopg.connect = plain

        self._undo = undo
        return self

    def uninstall(self):
        if self._undo:
            self._undo()
            self._undo = None

    def note(self, step, opener, who, key=()):
        with self._lock:
            self.seen.append([step, opener, who, list(key)])
        if self.echo:
            print("WALK-LOGIN " + json.dumps({"opener": opener, "who": who,
                                              "key": list(key)}),
                  flush=True)

    def take(self, step, label, text):
        """The lines a process the walk started printed, kept for `step`."""
        for line in text.splitlines():
            if line.startswith("WALK-LOGIN "):
                got = json.loads(line[len("WALK-LOGIN "):])
                self.note(step, f"{label}:{got['opener']}", got["who"],
                          got.get("key", ()))

    def of(self, step):
        return [(o, w) for s, o, w, _k in self.seen if s == step]

    def unseen(self, logins):
        """The logins the database counted (`AUDIT`'s rows: pid, process
        start, login, superuser, bypasses row security, application name)
        that no observed entry opened."""
        keys = {tuple(k) for *_x, k in self.seen if len(k) == 2}
        pids = {k[0] for k in keys}
        return [row for row in logins
                if ((row[0], row[1]) not in keys if row[1] is not None
                    else row[0] not in pids)]

    @staticmethod
    def split(opener):
        """(the process the walk started, or None; the module) of an
        opener; a process's openers read `<process>:<module>`."""
        if ":" in opener and not opener.startswith("walk:"):
            process, module = opener.split(":", 1)
            return process, module
        return None, opener

    @classmethod
    def product(cls, opener):
        return not cls.split(opener)[1].startswith("walk:")

    def wrong(self):
        """Every connection the product opened that is not the application's
        own login, with its step."""
        return [(s, o, w) for s, o, w, _k in self.seen
                if self.product(o) and w != APP_IDENTITY]

    def column(self, step):
        """The login column of one step's row: who connected, as asked."""
        counts = {}
        for opener, who in self.of(step):
            process, module = self.split(opener)
            label = kind_of(module)
            if label == "walk":
                label = "the walk's own"
            if process:
                label = f"{process} ({label})"
            ok = "" if (not self.product(opener) or who == APP_IDENTITY) \
                else " NOT THE APPLICATION'S LOGIN"
            key = f"{label}: {who[0]}{ok}"
            counts[key] = counts.get(key, 0) + 1
        return "; ".join(f"{k} x{n}" for k, n in sorted(counts.items())) \
            or "no connection opened"


# ── who logged in, counted from the database's own side ─────────────────────
#: A login trigger in the class's own database (PostgreSQL 17 and later): every
#: connection that logs in to it, whoever opens it and through whatever entry,
#: writes one row before it is handed to its opener. The owner makes it while
#: it seeds; the walk's reader reads it. It lives in the class's `postgres`,
#: which the next class's clone replaces, so no cluster-wide state changes.
AUDIT = (
    "CREATE SCHEMA walk_audit",
    "CREATE TABLE walk_audit.logins (n bigserial PRIMARY KEY, pid int NOT "
    "NULL, backend_start bigint, login text NOT NULL, superuser boolean, "
    "bypassrls boolean, application_name text, at timestamptz NOT NULL "
    "DEFAULT clock_timestamp())",
    "CREATE FUNCTION walk_audit.note_login() RETURNS event_trigger "
    "LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, "
    "pg_temp AS $$ BEGIN INSERT INTO walk_audit.logins (pid, backend_start, "
    "login, superuser, bypassrls, application_name) SELECT pg_backend_pid(), "
    "(SELECT (extract(epoch FROM a.backend_start) * 1000000)::bigint FROM "
    "pg_stat_activity a WHERE a.pid = pg_backend_pid()), session_user, "
    "r.rolsuper, r.rolbypassrls, current_setting('application_name') FROM "
    "pg_roles r WHERE r.rolname = session_user; END $$",
    "CREATE EVENT TRIGGER walk_logins ON login EXECUTE FUNCTION "
    "walk_audit.note_login()",
)
LOGINS_READ = ("SELECT pid, backend_start, login, superuser, bypassrls, "
               "application_name FROM walk_audit.logins ORDER BY n")


def count_logins(owner, reader):
    """Make the login trigger on the owner's connection; let `reader` read
    what it counts."""
    for statement in AUDIT:
        owner.execute(statement)
    owner.execute(f"GRANT USAGE ON SCHEMA walk_audit TO {reader}")
    owner.execute(f"GRANT SELECT ON walk_audit.logins TO {reader}")


# ── a real restart of the walk's own database ────────────────────────────────
def restart_database(db_util, ready_dsn, wait=120):
    """Restart the one container the test helper started for this worker,
    and no other: by the name `db_util.CONTAINER` the helper computes,
    through the helper's own `docker` call (`db_util._run`), only when that
    name is the running container this process started (`db_util._reuse`'s
    own test). PostgreSQL stops (the image's stop signal is a fast
    shutdown: every connection is cut) and starts again on its data. Returns
    a new connection on `ready_dsn`, opened once the server accepts it, and
    what the container said of its start before and after."""
    import psycopg

    def state():
        seen = db_util._run("docker", "inspect", "--format",
                            "{{.Id}} {{.State.Running}} {{.State.StartedAt}}",
                            db_util.CONTAINER)
        return seen.stdout.decode().split()

    if db_util._started_pid != os.getpid() or not db_util._started_id:
        raise AssertionError("the test helper started no container in this "
                             "process: there is no database of the walk's "
                             "own to restart")
    before = state()
    if before[:2] != [db_util._started_id, "true"]:
        raise AssertionError(f"{db_util.CONTAINER} is not the running "
                             f"container this process started: {before}")
    done = db_util._run("docker", "restart", db_util.CONTAINER, timeout=wait)
    if done.returncode != 0:
        raise AssertionError("the restart failed: "
                             + done.stderr.decode(errors="replace"))
    after = state()
    if after[:2] != [db_util._started_id, "true"] or after[2] == before[2]:
        raise AssertionError(f"the container did not restart: {before} -> "
                             f"{after}")
    deadline = time.monotonic() + wait
    while True:
        try:
            return psycopg.connect(ready_dsn, autocommit=True,
                                   connect_timeout=3), before[2], after[2]
        except psycopg.OperationalError:
            if time.monotonic() > deadline:
                raise
            time.sleep(0.5)


def commit():
    """The commit the walk ran on, read from the repository itself."""
    try:
        r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                           capture_output=True, text=True, timeout=30)
        head = r.stdout.strip()
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=no"],
            cwd=REPO, capture_output=True, text=True, timeout=30).stdout
        return (head or "unknown (no git answer)") + (
            " (with uncommitted changes)" if dirty.strip() else "")
    except Exception as exc:  # noqa: BLE001 — the report says so
        return f"unknown ({type(exc).__name__})"


def issue_of(doc):
    """The owning issue an expected-failure mark names (`#NNN`), or None."""
    for line in (doc or "").splitlines():
        line = line.strip()
        if line.startswith("EXPECTED_FAILURE:"):
            for w in line.split():
                if w.startswith("#") and w[1:].rstrip(".,;:").isdigit():
                    return w.rstrip(".,;:")
    return None


#: The floors' own file, and the rows of its table (`| **AC-n** |`).
FLOORS = "exchange/MERGED_FLOORS_PROPOSAL.md"


def floors():
    """The acceptance floors, read from their own file: [(gate, line)]."""
    out = []
    try:
        with open(REPO / FLOORS, encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                m = re.match(r"\|\s*\*\*(AC-\d+)", line)
                if m:
                    out.append((m.group(1), n))
    except FileNotFoundError:
        pass
    return out


def render(rows, screens, drafts, arrangement, logins_wrong, stand_ins,
           floor_state, unseen=None):
    """The result: the commit, each step's row, each screen a person meets,
    the DRAFT sentences shown, the floors, the stand-ins, the counts, and
    one last line that says whether the walk is complete."""
    head = commit()
    out = ["# Completion walk (#640)", "", f"commit: {head}", "",
           f"arrangement: {arrangement}", "",
           "| step | what was driven, and where it was read | state | the "
           "new connections, asked at connect | the run's last word on it |",
           "|---|---|---|---|---|"]
    for step, what, state, logins, why in rows:
        out.append("| " + " | ".join(
            x.replace("|", "/").replace("\n", " ")
            for x in (step, what, state, logins, why)) + " |")
    out += ["", "## Where a person meets a screen (#640: 'reached by "
            "keyboard under the floor #454 sets, or listed as an act no "
            "screen offers')", "",
            "| step | screen or act | state |", "|---|---|---|"]
    out += [f"| {s} | {w} | {st} |" for s, w, st in screens]
    out += ["", "## Sentences shown to a person under the DRAFT mark "
            "(read off the served page)", ""]
    out += [f"- step {s}: {d}" for s, d in drafts] or ["- none"]
    flo = floors()
    out += ["", f"## The acceptance floors ({len(flo)} rows, read from "
            f"{FLOORS} at this commit)", "",
            "| floor | state |", "|---|---|"]
    out += [f"| {gate} ({FLOORS}:{line}) | {floor_state} |"
            for gate, line in flo]
    out += ["", "## Connections the product opened that were not the "
            "application's own login", ""]
    out += [f"- step {s}: {o} as {w}" for s, o, w in logins_wrong] or [
        "- none"]
    out += ["", "## Connections the database saw that no observed entry "
            "opened (its own count of logins, read at step 0 (end))", ""]
    if unseen is None:
        out += ["- not counted: step 0 (end) did not read the count"]
    else:
        out += [f"- server process {p} as {login} (superuser {sup}, "
                f"bypasses row security {byp}, application name {app!r})"
                for p, _start, login, sup, byp, app in unseen] or ["- none"]
    out += ["", "## Stand-ins in use", ""]
    out += [f"- {s}" for s in stand_ins]
    counts = {}
    for _s, _w, state, _l, _y in rows:
        key = ("NOT BUILT" if state.startswith("NOT BUILT") else
               "BUILT, BUT STILL MARKED" if state.startswith("BUILT") else
               "FAILED" if state.startswith("FAILED") else state)
        counts[key] = counts.get(key, 0) + 1
    unproved = sum(1 for *_x, st in screens if "NOT PROVED" in st)
    floors_open = len(flo)
    out += ["", "counts: " + ", ".join(
        f"{k} {v}" for k, v in sorted(counts.items()))
        + f"; screens NOT PROVED (keyboard reach) {unproved}; floor rows NOT "
        f"BUILT {floors_open}"]
    gaps = sum(v for k, v in counts.items()
               if k not in ("WALKED", "REFUSED AS EXPECTED"))
    unseen_n = "uncounted" if unseen is None else len(unseen)
    if (gaps or unproved or floors_open or logins_wrong or unseen is None
            or unseen):
        out.append(f"complete: NO ({gaps} steps not walked, {unproved} "
                   "screens whose keyboard reach is not proved (no step "
                   f"proves it yet: #590, floor #454), {floors_open} floor "
                   f"rows not printed by their program, {len(logins_wrong)} "
                   "connections not on the application's login, "
                   f"{unseen_n} connections no observed entry opened)")
    else:
        out.append("complete: yes")
    return "\n".join(out) + "\n", head


def write(text, head):
    """Print the result; also keep it as a file when `WALK_REPORT` names
    one (a path ending in .md) or a folder (the file is then
    `completion-walk-<commit>.md` in it)."""
    print("\n" + text, flush=True)
    where = os.environ.get("WALK_REPORT")
    if not where:
        return None
    if not where.endswith(".md"):
        os.makedirs(where, exist_ok=True)
        where = os.path.join(where, f"completion-walk-{head.split()[0]}.md")
    with open(where, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"completion walk: the result is kept at {where}", flush=True)
    return where
