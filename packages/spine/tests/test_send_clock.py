"""ONE SEND CLOCK PER BEAT: the five send paths (`run_send`, the resume,
the release, the sweep and the reconcile) compare and stamp with the one
instant the beat read for its dispatch organ, never with a clock of their
own, and never with the beat's domain `now`.

Failure modes, enumerated before the code:
  (1) a send path reads a clock of its own (`datetime.now`, `time.time`,
      SQL `now()` or `current_timestamp`), so a test cannot walk time
      through it and a restart keyed on that clock passes every witness
      (the reconcile's window restarted on the row's creation age);
  (2) a walked call drops the send clock, so the callee's entry default
      reads the real clock in the middle of a beat;
  (3) the beat derives the send clock from its domain `now`, so a
      fixture date decides a real person's quiet hours and expiry;
  (4) the beat reads the wall clock more than once, or reads it when a
      clock was injected, or when its dispatch organ does not run;
  (5) a stamp on the path (the plan, the expiry, the minted rows, the
      accept, the sweep, the resume, the resend) lands on another clock;
  (6) a naive injected clock is read as this host's local time.

What stays off the send clock, by design, and why:
  (a) the fence (`notify/dispatch.py`'s lease and expiry legs) reads the
      database's clock by its own documented rule; a skew between the two
      wall clocks only decides which one refuses first. Since EX1 (#483)
      the walked paths' own expiry legs (the handoff, the activation, the
      resend) are spelled there too, `dispatch.NOTICE_IN_FORCE` and
      `NOTICE_UNEXPIRED`, and imported, for the same reason;
  (b) the chain's record clock (`spine.event_staging.created_at`, a
      column default under `_seal`): the fold orders transactions by it,
      so a per-beat instant there could place a later move before an act
      a concurrent writer recorded. A delivery row's `updated_at` (send
      clock) and its seal's `created_at` (chain clock) may now differ;
  (c) writers off the walked paths: `record_dlr`, the endpoint
      suppression record, `notify/lifecycle.py`, `ride_back.send_due`;
  (d) the lifecycle sweeper (the process clock for an active notice, and
      since EX1, #483, the database's clock for a dispatching one, as
      `worker._expire` documents) and `_mark_beat` (the database's clock).

The invariant parses `send.py` and `worker.py` with `ast` and never
imports them for it. Fixtures are fictional (555-01xx, example.edu).
"""
import ast
import json
import pathlib
import re
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.lifecycle import expire_due_notices  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_ac10_crash_replay as ac10  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
SEND = REPO / "packages" / "spine" / "notify" / "send.py"
WORKER = REPO / "packages" / "spine" / "worker.py"
T1 = db_util.TENANT

ENTRIES = ("run_send", "resume_send", "release_deferred", "mark_ambiguous",
           "reconcile_ambiguous")
HELPER = "wall_clock"
#: every clock-taking function and the keyword its send clock rides
TAKERS = {"_move": "send_clock", "_drive_queued": "send_clock",
          "_resend_on_ambiguity": "send_clock", "run_send": "send_clock",
          "resume_send": "send_clock", "release_deferred": "send_clock",
          "mark_ambiguous": "send_clock", "reconcile_ambiguous": "now",
          "_resume_stranded": "send_clock", "_dispatch": "send_clock",
          "plan_channels": "now"}
#: the entries whose first statement may read the helper, for direct callers
DEFAULTED = ("run_send", "resume_send", "release_deferred", "mark_ambiguous",
             "reconcile_ambiguous", "_drive_queued", "_dispatch")
SQL_CLOCKS = re.compile("|".join(re.escape(t) for t in sorted((
    "now(", "current_timestamp", "current_date", "current_time",
    "localtimestamp", "localtime", "clock_timestamp", "statement_timestamp",
    "transaction_timestamp", "timeofday"), key=len, reverse=True)), re.I)


def _funcs(tree):
    return {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}


def walked(send_tree):
    """The walked set of `send.py`, computed: the five entries, then every
    module-level function a walked one calls by name, to closure (never the
    helper, which IS the clock, and never another module)."""
    funcs = _funcs(send_tree)
    missing = [e for e in ENTRIES if e not in funcs]
    if missing:
        raise AssertionError(f"an entry was renamed or removed: {missing}")
    seen, todo = set(), list(ENTRIES)
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen.add(name)
        for node in ast.walk(funcs[name]):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id in funcs and node.func.id != HELPER):
                todo.append(node.func.id)
    return sorted(seen)


def _callee(call):
    f = call.func
    return f.id if isinstance(f, ast.Name) else (
        f.attr if isinstance(f, ast.Attribute) else None)


def _process_clock(call):
    f = call.func
    if not isinstance(f, ast.Attribute):
        return None
    base = f.value
    name = base.id if isinstance(base, ast.Name) else (
        base.attr if isinstance(base, ast.Attribute) else None)
    if f.attr in ("now", "utcnow", "today") and name in ("datetime", "date"):
        return f"{name}.{f.attr}"
    if f.attr in ("time", "time_ns") and name == "time":
        return f"time.{f.attr}"
    return None


def _docstrings(root):
    out = set()
    for n in ast.walk(root):
        if (isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                and n.body and isinstance(n.body[0], ast.Expr)
                and isinstance(n.body[0].value, ast.Constant)
                and isinstance(n.body[0].value.value, str)):
            out.add(id(n.body[0].value))
    return out


def _is_helper_call(node):
    return isinstance(node, ast.Call) and _callee(node) == HELPER


def _admitted_default(fn, stmt):
    """Entry clock default in a `DEFAULTED` function's top-level prelude:
    either `P = P or wall_clock()` (first statement after docstring) or
    strict-identity `P = wall_clock() if P is None else _validate_exact_clock(P, ...)`
    after tenant/UUID prelude checks (#3250/#3253)."""
    if fn.name not in DEFAULTED:
        return None
    body = fn.body[1:] if (isinstance(fn.body[0], ast.Expr) and isinstance(
        fn.body[0].value, ast.Constant)) else fn.body
    p = TAKERS[fn.name]
    if not (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1
            and isinstance(stmt.targets[0], ast.Name)
            and stmt.targets[0].id == p):
        return None
    # Legacy form: `P = P or wall_clock()` as the very first statement
    if (bool(body) and body[0] is stmt
            and isinstance(stmt.value, ast.BoolOp)
            and isinstance(stmt.value.op, ast.Or)
            and len(stmt.value.values) == 2
            and isinstance(stmt.value.values[0], ast.Name)
            and stmt.value.values[0].id == p
            and _is_helper_call(stmt.value.values[1])
            and not stmt.value.values[1].args
            and not stmt.value.values[1].keywords):
        return stmt.value.values[1]
    # Strict-identity form: `P = wall_clock() if P is None else _validate_exact_clock(P, ...)`
    # inside the entry's top-level prelude (first 5 statements after docstring).
    if (stmt in body[:5]
            and isinstance(stmt.value, ast.IfExp)
            and isinstance(stmt.value.test, ast.Compare)
            and isinstance(stmt.value.test.left, ast.Name)
            and stmt.value.test.left.id == p
            and len(stmt.value.test.ops) == 1
            and isinstance(stmt.value.test.ops[0], ast.Is)
            and len(stmt.value.test.comparators) == 1
            and isinstance(stmt.value.test.comparators[0], ast.Constant)
            and stmt.value.test.comparators[0].value is None
            and _is_helper_call(stmt.value.body)
            and not stmt.value.body.args
            and not stmt.value.body.keywords):
        return stmt.value.body
    return None


def _admitted_fallback(fn_name, const, parents):
    """`_move`'s database fallback, in exactly its written form:
    `"%(clock)s" if send_clock is not None else "now()"`."""
    p = parents.get(id(const))
    return (fn_name == "_move" and const.value == "now()"
            and isinstance(p, ast.IfExp) and p.orelse is const
            and isinstance(p.body, ast.Constant)
            and p.body.value == "%(clock)s"
            and isinstance(p.test, ast.Compare)
            and isinstance(p.test.left, ast.Name)
            and p.test.left.id == "send_clock"
            and len(p.test.ops) == 1 and isinstance(p.test.ops[0], ast.IsNot)
            and isinstance(p.test.comparators[0], ast.Constant)
            and p.test.comparators[0].value is None)


def _scan(src, fn_name, region, own_clock, fn=None):
    """Rules (a) process clock, (b) database clock in a literal, (c) a
    clock-taker called without the send clock, and the helper read outside
    its admitted places. Returns (rule, function, line, token) tuples."""
    out, docs = [], _docstrings(region)
    parents = {id(c): p for p in ast.walk(region)
               for c in ast.iter_child_nodes(p)}
    admitted = set()
    if fn is not None:
        for stmt in fn.body[:6]:
            call = _admitted_default(fn, stmt)
            if call is not None:
                admitted.add(id(call))
                break
    for node in ast.walk(region):
        if isinstance(node, ast.Call):
            tok = _process_clock(node)
            if tok:
                out.append(("a-process-clock", fn_name, node.lineno, tok))
            if _is_helper_call(node) and id(node) not in admitted \
                    and fn is not None:
                out.append(("helper-outside-entry-default", fn_name,
                            node.lineno, HELPER))
            callee = _callee(node)
            if callee in TAKERS and fn is not None:
                kw = {k.arg: k.value for k in node.keywords if k.arg}
                want = TAKERS[callee]
                if want not in kw:
                    out.append(("c-thread", fn_name, node.lineno,
                                f"{callee} without {want}="))
                elif not (isinstance(kw[want], ast.Name)
                          and kw[want].id == own_clock):
                    out.append(("c-thread", fn_name, node.lineno,
                                f"{callee} {want}= is not the send clock"))
        if (isinstance(node, ast.Constant) and isinstance(node.value, str)
                and id(node) not in docs):
            hits = list(SQL_CLOCKS.finditer(node.value))
            if not hits or _admitted_fallback(fn_name, node, parents):
                continue
            seg = ast.get_source_segment(src, node) or ""
            raw = list(SQL_CLOCKS.finditer(seg))
            for i, m in enumerate(hits):
                line = node.lineno + (seg[:raw[i].start()].count("\n")
                                      if len(raw) == len(hits) else 0)
                out.append(("b-database-clock", fn_name, line,
                            m.group(0).lower()))
    return out


def invariant(send_src=None, worker_src=None):
    """Every failure of the no-own-clock rule over the walked paths, and
    the walked set it covered."""
    send_src = SEND.read_text() if send_src is None else send_src
    worker_src = WORKER.read_text() if worker_src is None else worker_src
    stree, wtree = ast.parse(send_src), ast.parse(worker_src)
    sfuncs, wfuncs = _funcs(stree), _funcs(wtree)
    names = walked(stree)
    failures = []
    for name in names:
        fn = sfuncs[name]
        failures += _scan(send_src, name, fn, TAKERS.get(name), fn)
    for name in ("_dispatch", "_resume_stranded"):
        if name not in wfuncs:
            raise AssertionError(f"worker.{name} was renamed or removed")
        failures += _scan(worker_src, name, wfuncs[name], TAKERS[name],
                          wfuncs[name])
    beat = wfuncs.get("beat")
    if beat is None:
        raise AssertionError("worker.beat was renamed or removed")
    organ = [n for n in ast.walk(beat) if isinstance(n, ast.Call)
             and _callee(n) == "_dispatch"]
    if len(organ) != 1:
        raise AssertionError(f"beat calls _dispatch {len(organ)} times")
    call = organ[0]
    failures += _scan(worker_src, "beat", call, None)
    kw = {k.arg: k.value for k in call.keywords if k.arg}
    reads = [n for n in ast.walk(call) if _is_helper_call(n)]
    all_reads = [n for n in ast.walk(beat) if _is_helper_call(n)]
    if "send_clock" not in kw:
        failures.append(("c-thread", "beat", call.lineno,
                         "_dispatch without send_clock="))
    else:
        value = kw["send_clock"]
        if any(isinstance(n, ast.Name) and n.id == "now"
               for n in ast.walk(value)):
            failures.append(("domain-now", "beat", value.lineno,
                             "the send clock mentions `now`"))
        if not any(isinstance(n, ast.Name) and n.id == "send_clock"
                   for n in ast.walk(value)):
            failures.append(("injection", "beat", value.lineno,
                             "the injected send clock is not passed"))
    if len(reads) != 1:
        failures.append(("beat-read", "beat", call.lineno,
                         f"{len(reads)} wall_clock reads in the organ's call"))
    if len(all_reads) != len(reads):
        failures.append(("beat-read", "beat", beat.lineno,
                         "a wall_clock read outside the dispatch organ"))
    return names, failures


class NoOwnClock(unittest.TestCase):
    """The tree-walking invariant (no database)."""

    def test_the_send_paths_read_no_clock_of_their_own(self):
        names, failures = invariant()
        for entry in ENTRIES:
            self.assertIn(entry, names)
        self.assertEqual(failures, [], "\n" + "\n".join(
            f"{rule} | {fn} | line {line} | {tok}"
            for rule, fn, line, tok in failures))


# ── the database legs ─────────────────────────────────────────────────
DETAIL = "the transport died after the bytes left"
FIXTURE_NOW = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
US = timedelta(microseconds=1)


class Wire:
    """An SMS seam with no `lookup`: each send answers from its script
    (`ambiguous`, `killed`, else accepts), so only the window can move an
    ambiguous row."""
    wire = "fake"

    def __init__(self, *script):
        self.script, self.calls = list(script), []

    def send(self, *, endpoint, body, client_ref, subject=None):
        self.calls.append(client_ref)
        answer = self.script.pop(0) if self.script else "accept"
        if answer == "ambiguous":
            raise send_mod.SendAmbiguous(DETAIL)
        if answer == "killed":
            raise ac10.Killed("after the sending move")
        return f"SM-fake-{len(self.calls)}"


def _minute_at_or_after(t):
    whole = t.replace(second=0, microsecond=0)
    return whole if whole == t else whole + timedelta(minutes=1)


class SendClock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.conn = ac10._connect()
        cls.addClassCleanup(cls.conn.close)
        ac10.CrashReplay._graph(cls.conn, cls)

    def setUp(self):
        # A reconcile and a release read the whole campus: earlier notices
        # are ended on their own clocks first, so every count is this leg's.
        expire_due_notices(self.conn, tenant_id=T1,
                           now=datetime.now(timezone.utc) + timedelta(days=8))

    def _notice(self, urgency):
        """`test_ac10_crash_replay`'s one-person notice, approved and armed,
        with the urgency a leg needs."""
        uid = ac10._uid()
        space = f"space-clock-{uid}"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,%s,'space',"
                "%s,'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (T1, ac10.RELEASE, self.ontology, space, f"Clock Hall {uid}"))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            ref = f"clock-{uid}-00"
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                "'sis.housing',%s,%s)",
                (T1, ref, space, ac10.NOW - timedelta(days=30),
                 ac10.NOW - timedelta(hours=1), ac10.NOW))
            for channel, endpoint in (("sms", "+12015550100"),
                                      ("email", f"clock-{uid}@example.edu")):
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,%s,'sis.contacts',%s,%s)",
                    (T1, ref, channel, endpoint,
                     ac10.NOW - timedelta(hours=1), ac10.NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card, entities=[space],
            owner_ref="ops-lead", now=ac10.NOW, urgency=urgency)
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"],
                        approver_ref="dean-rivera",
                        reason="the outage affects Clock Hall")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s)",
                (T1, json.dumps({"notice_id": drafted["notice_id"]})))
        return card, drafted["notice_id"]

    def _db_now(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT now()")
            return cur.fetchone()[0]

    def _row(self, notice):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state, attempt_count, detail, updated_at, created_at, "
                "accepted_at, deferred_until, delivery_id "
                "FROM spine.delivery_projections WHERE tenant_id = %s "
                "AND notice_id = %s", (T1, notice))
            rows = cur.fetchall()
        self.assertEqual(len(rows), 1, rows)
        return dict(zip(("state", "attempts", "detail", "updated_at",
                         "created_at", "accepted_at", "deferred_until",
                         "delivery_id"), rows[0]))

    def _notice_row(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, expiry FROM spine.notices "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T1, notice))
            return cur.fetchone()

    def _staged(self, card, literal):
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "AND literal = %s", (T1, card, literal))
            return cur.fetchone()[0]

    def _beat(self, wire, **kw):
        out = worker.beat(self.conn, tenant_id=T1, adapter=wire, **kw)
        self.assertNotIn("dispatch", out["errors"], out["errors"])
        return out["dispatch"]

    def _quiet_over(self, instant):
        """A quiet window covering `instant` and not the real time; the old
        policy row and the campus clock are restored afterwards (the
        window is global)."""
        # A zone without daylight saving: the window is written and read as
        # wall-clock time, and on two days of the year Los Angeles skips or
        # repeats an hour of it, so the same arithmetic named another moment.
        tz = "America/Phoenix"
        with self.conn.cursor() as cur:
            cur.execute("SELECT timezone FROM spine.tenants "
                        "WHERE tenant_id = %s", (T1,))
            old_tz = cur.fetchone()[0]
            cur.execute("SELECT value FROM spine.send_policy "
                        "WHERE policy_key = 'quiet_hours'")
            old = cur.fetchone()[0]
            cur.execute("UPDATE spine.tenants SET timezone = %s "
                        "WHERE tenant_id = %s", (tz, T1))

        def restore_tz():
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.tenants SET timezone = %s "
                            "WHERE tenant_id = %s", (old_tz, T1))
        self.addCleanup(restore_tz)
        local = instant.astimezone(ZoneInfo(tz))
        window = {"start": (local - timedelta(minutes=30)).strftime("%H:%M"),
                  "end": (local + timedelta(minutes=60)).strftime("%H:%M")}

        def restore():
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.send_policy SET value = %s "
                            "WHERE policy_key = 'quiet_hours'",
                            (json.dumps(old),))
        self.addCleanup(restore)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.send_policy SET value = %s "
                        "WHERE policy_key = 'quiet_hours'",
                        (json.dumps(window),))
        # the window's end as the campus clock reads it (a whole minute)
        return (local + timedelta(minutes=60)).astimezone(timezone.utc)

    def test_h_the_window_end_is_the_campus_clocks_on_a_fall_back_day(self):
        """#884: `_quiet_over`'s end is what tests b and c expect the
        product to release at, so it must be the window's end as the
        campus clock reads it, on every day. Q = 01:30 PDT on 1 Nov 2026
        (the first pass through the repeated hour): the window ends at
        02:30 local, which is PST, two UTC hours after Q, not one. Tests b
        and c draw Q from the real time, so a wrong end fails them on the
        fall-back Sunday's hour; this fixes Q so the claim is checked on
        every run."""
        from packages.spine.notify.cascade import plan_channels
        q = datetime(2026, 11, 1, 8, 30, tzinfo=timezone.utc)
        end = self._quiet_over(q)
        with self.conn.cursor() as cur:
            cur.execute("SELECT policy_key, value FROM spine.send_policy "
                        "WHERE policy_key IN ('fallback_cascade_window',"
                        "'quiet_hours')")
            policy = dict(cur.fetchall())
            cur.execute("SELECT timezone FROM spine.tenants "
                        "WHERE tenant_id = %s", (T1,))
            tz = cur.fetchone()[0]
        [plan] = plan_channels(
            urgency="routine", safety_adjacent=False, channels=["sms"],
            tenant_timezone=tz, quiet_hours=policy["quiet_hours"],
            cascade_window_minutes=int(
                policy["fallback_cascade_window"]["minutes"]),
            now=q)
        self.assertEqual(plan.deferred_until, end,
                         "the helper's window end is not the campus "
                         "clock's: tests b and c fail on the fall-back hour")

    # ── the window walk ────────────────────────────────────────────────
    def test_a_window_walks_on_the_send_clock(self):
        card, notice = self._notice("urgent")
        wire = Wire("ambiguous")
        s0 = _minute_at_or_after(self._db_now())
        steps = [timedelta(seconds=30 * i) for i in range(30)]
        steps += [timedelta(minutes=15) - US, timedelta(minutes=15)]
        seen, expected = [], []
        for step in steps:
            out = self._beat(wire, send_clock=s0 + step)
            row = self._row(notice)
            released = sum(r.get("accepted", 0) for r in out["released"])
            seen.append((step, {k: v for k, v in
                                out.get("reconcile", {}).items() if v},
                         row["state"], row["attempts"], row["detail"],
                         row["updated_at"] - s0, len(wire.calls), released))
            if step < timedelta(minutes=15):
                expected.append((step, {"waiting": 1}, "outcome_ambiguous", 1,
                                 DETAIL, timedelta(0), 1, 0))
            else:
                expected.append((step, {"resent": 1}, "dispatched", 2,
                                 "resent on ambiguity: no provider evidence "
                                 "within the 15-minute reconciliation window",
                                 timedelta(minutes=15), 2, 1))
        self.assertEqual(seen, expected)
        row = self._row(notice)
        self.assertEqual(row["accepted_at"], s0 + timedelta(minutes=15))
        self.assertEqual(wire.calls, [str(row["delivery_id"])] * 2)
        self.assertEqual(
            self._staged(card, "delivery.resent_on_ambiguity"), 1)

    # ── the per-path legs ──────────────────────────────────────────────
    def test_b_plan_expiry_mint_and_deferred_count(self):
        """The plan, the expiry, the mint and the count: a routine notice
        under a quiet window covering the send clock Q (six hours before
        the real time) is held to the window's end from Q; its expiry is
        Q + 7 days; its row is stamped Q; and it is counted `deferred`
        against Q."""
        card, notice = self._notice("routine")
        q = _minute_at_or_after(self._db_now()) - timedelta(hours=6)
        end = self._quiet_over(q)
        wire = Wire()
        out = self._beat(wire, send_clock=q)
        row = self._row(notice)
        self.assertEqual((row["state"], row["deferred_until"]),
                         ("queued", end), "the plan did not run on Q")
        self.assertEqual(self._notice_row(notice)[1], q + timedelta(days=7),
                         "the expiry default is not Q + 7 days")
        self.assertEqual((row["created_at"], row["updated_at"]), (q, q),
                         "the minted row is not stamped Q")
        self.assertEqual([d["deferred"] for d in out["dispatched"]], [1],
                         "the deferred count is not measured on Q")
        self.assertEqual(wire.calls, [])

    def test_c_release_and_drive_on_the_send_clock(self):
        """The release, the drive and the accept: the held row (deferred
        to D, hours after the real time) is not driven at D - 1 us and is
        driven at D, its accept stamped D."""
        card, notice = self._notice("routine")
        q = _minute_at_or_after(self._db_now()) + timedelta(hours=6)
        d = self._quiet_over(q)
        wire = Wire()
        self._beat(wire, send_clock=q)
        self._beat(wire, send_clock=d - US)
        self.assertEqual((self._row(notice)["state"], wire.calls),
                         ("queued", []), "released before its clock")
        self._beat(wire, send_clock=d)
        row = self._row(notice)
        self.assertEqual((row["state"], len(wire.calls)),
                         ("dispatched", 1), "not released at D")
        self.assertEqual((row["accepted_at"], row["updated_at"]), (d, d),
                         "the accept is not stamped D")

    def test_d_sweep_and_resume_on_the_send_clock(self):
        """The sweep and the resume: a worker dead after the `sending`
        move leaves the row `sending` and the notice `dispatching` at S0.
        At S0 + 60 s neither is touched; 1 us later the notice is resumed
        and the row swept."""
        card, notice = self._notice("urgent")
        wire = Wire("killed")
        s0 = _minute_at_or_after(self._db_now())
        with self.assertRaises(ac10.Killed):
            worker.beat(self.conn, tenant_id=T1, adapter=wire, send_clock=s0)
        unknown = timedelta(seconds=send_mod.SEND_UNKNOWN_SECONDS)
        self.assertEqual((self._row(notice)["state"],
                          self._notice_row(notice)[0]),
                         ("sending", "dispatching"))
        out = self._beat(wire, send_clock=s0 + unknown)
        row = self._row(notice)
        self.assertEqual((row["state"], row["updated_at"],
                          self._notice_row(notice)[0], out.get("resumed"),
                          out.get("swept")),
                         ("sending", s0, "dispatching", None, None),
                         "touched at the threshold itself")
        out = self._beat(wire, send_clock=s0 + unknown + US)
        row = self._row(notice)
        self.assertEqual((out.get("resumed"), self._notice_row(notice)[0]),
                         ({"resumed": 1, "refused": 0}, "notice_active"),
                         "the stranded notice was not resumed")
        self.assertEqual((out.get("swept"), row["state"], row["updated_at"]),
                         (1, "outcome_ambiguous", s0 + unknown + US),
                         "the stranded row was not swept on the send clock")

    # ── one read per beat ─────────────────────────────────────────────
    def test_e_the_beat_reads_the_wall_clock_at_most_once(self):
        reads = []
        real = send_mod.wall_clock

        def counted():
            reads.append(1)
            return real()
        counts = {}
        with mock.patch.object(send_mod, "wall_clock", counted), \
                mock.patch.object(worker, "wall_clock", counted):
            for label, wire, kw in (
                    ("uninjected", Wire(), {}),
                    ("injected", Wire(),
                     {"send_clock": _minute_at_or_after(self._db_now())}),
                    ("no seam", None, {})):
                if wire is not None:  # nothing left armed for a later leg
                    self._notice("urgent")
                del reads[:]
                out = worker.beat(self.conn, tenant_id=T1, adapter=wire, **kw)
                self.assertNotIn("dispatch", out["errors"], out["errors"])
                counts[label] = (len(reads), len(wire.calls) if wire else None)
        self.assertEqual(counts, {"uninjected": (1, 1), "injected": (0, 1),
                                  "no seam": (0, None)})

    # ── the domain `now` never reaches the send paths ──────────────────
    def test_f_a_fixture_now_never_dates_a_send(self):
        card, notice = self._notice("urgent")
        wire = Wire()
        self._beat(wire, now=FIXTURE_NOW)
        after = self._db_now()
        row, expiry = self._row(notice), self._notice_row(notice)[1]
        tol = timedelta(seconds=10)
        self.assertEqual(len(wire.calls), 1)
        self.assertLess(abs(row["created_at"] - after), tol, row)
        self.assertLess(abs(expiry - (after + timedelta(days=7))), tol, expiry)
        self.assertNotEqual((expiry.year, expiry.month), (2026, 8))

    def test_g_a_naive_send_clock_is_refused_before_any_organ(self):
        card, notice = self._notice("urgent")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging "
                        "WHERE tenant_id = %s", (T1,))
            before = cur.fetchone()[0]
        with self.assertRaises(ValueError):
            worker.beat(self.conn, tenant_id=T1, adapter=Wire(),
                        send_clock=datetime(2026, 10, 27, 12, 0))
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging "
                        "WHERE tenant_id = %s", (T1,))
            self.assertEqual(cur.fetchone()[0], before)
        self.assertEqual(self._notice_row(notice)[0], "approved")


if __name__ == "__main__":
    unittest.main()
