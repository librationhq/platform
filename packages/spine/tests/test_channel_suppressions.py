"""Q-37 — AN ENDPOINT'S OPT-OUT IS HONORED EVEN BEFORE WE KNOW WHOSE IT IS.

The one TCPA promise the system must not break: an unmatched STOP (a number
the SIS mirror does not yet know) had nowhere to record its opt-out, so a
later roster sync could text a number that already said STOP. The fix is
`channel_suppressions` — endpoint-keyed, mirroring member_contacts' five
immutability laws — written on every STOP and consulted at the send mint.

The load-bearing witness (SuppressionMint) is the D4 carve-out fixture with
ONE change: the member's belief says opted_out=FALSE (a sync that never saw
the STOP), and the suppression rides ONLY the endpoint row — so a routine
notice is still suppressed, and an urgent one still overrides, on the
endpoint suppression alone.
"""
import json
import os
import pathlib
import secrets
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg import sql  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from infra.fictional_role import Refused, enable_fictional_role  # noqa: E402
from packages.spine import worker  # noqa: E402,F401  (its wall_clock binding)
from packages.spine.api import app  # noqa: E402
from packages.spine.console.queue import read_queue  # noqa: E402
from packages.spine.notify.cascade import plan_channels  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.send import run_send  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "q37-suppression-graph/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
#: #884: every send in this module rides THIS clock, never the process wall
#: clock. It is the moment the notices are drafted at: 07:00 in Los Angeles
#: (PDT), four hours clear of the fixture's quiet window, which the fixture
#: checks against the product's own planner before any test runs.
SEND_CLOCK = NOW
CAMPUS_TZ = "America/Los_Angeles"
QUIET = {"start": "03:00", "end": "03:01"}
SUPPRESSED_EP = "+12015550188"     # 555-01xx fictional; opted out via endpoint
URGENT_EP = "+12015550199"         # a DISTINCT endpoint — channel_suppressions
                                # is immutable + one-live, so each test that
                                # inserts a live row needs its own endpoint
CLEAN_EP = "+12015550177"          # never suppressed — the control


class ProcessClockRead(AssertionError):
    """A test in this module reached the product's process clock."""


#: #884, round two: THE GUARD OF RECORD. While this module runs, every name
#: the product binds to its one process-clock helper (`notify.send.
#: wall_clock`; `worker` imports the same function) answers with a refusal,
#: so a send that falls back to the wall clock — however it is spelled: an
#: alias, a partial, a shadowed SEND_CLOCK, `worker.beat` — raises
#: ProcessClockRead instead of reading the time of day. The reads are also
#: counted, and every test's tearDown asserts none happened, so a refusal
#: an organ swallows still fails the test that caused it.
_CLOCK_READS = []
_CLOCK_PATCHES = []
_REAL_WALL_CLOCK = send_mod.wall_clock


def _refuse_the_process_clock():
    _CLOCK_READS.append(1)
    raise ProcessClockRead(
        "a test in test_channel_suppressions fell back to the process clock "
        "(wall_clock): its verdict would depend on the time of day it runs; "
        "pass send_clock=SEND_CLOCK")


def _clock_bindings(fn):
    return sorted(name for name, mod in list(sys.modules.items())
                  if name.startswith("packages.") and mod is not None
                  and getattr(mod, "wall_clock", None) is fn)


def setUpModule():
    names = _clock_bindings(_REAL_WALL_CLOCK)
    missing = {"packages.spine.notify.send",
               "packages.spine.worker"} - set(names)
    if missing:
        raise AssertionError(f"the process-clock seam moved: {missing} no "
                             "longer binds notify.send.wall_clock")
    for name in names:
        patch = mock.patch.object(sys.modules[name], "wall_clock",
                                  _refuse_the_process_clock)
        patch.start()
        _CLOCK_PATCHES.append(patch)


def tearDownModule():
    while _CLOCK_PATCHES:
        _CLOCK_PATCHES.pop().stop()
    # a module first imported while the refusal stood would keep it: give
    # it back the real clock, so no later module in this process inherits it
    for name in _clock_bindings(_refuse_the_process_clock):
        setattr(sys.modules[name], "wall_clock", _REAL_WALL_CLOCK)


class _ClockHeld:
    """Every test of a class that touches the product: no process-clock
    read, even one an organ caught and kept quiet."""

    def setUp(self):
        del _CLOCK_READS[:]

    def tearDown(self):
        reads, _CLOCK_READS[:] = len(_CLOCK_READS), []
        self.assertEqual(reads, 0, "this test read the process clock "
                         f"{reads} time(s): a send fell back to wall_clock")


class Adapter:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class SuppressionMint(_ClockHeld, unittest.TestCase):
    """The Q-37 fix at the mint: a live endpoint suppression stops a send
    even when member_contacts.opted_out is FALSE."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("UPDATE spine.tenants SET timezone = %s "
                        "WHERE tenant_id = %s", (CAMPUS_TZ, T1))
            # a quiet window that does NOT cover SEND_CLOCK, so a routine
            # notice SUPPRESSES on the opt-out rather than deferring on
            # quiet hours (else sent==[] would pass for the wrong reason).
            cur.execute("UPDATE spine.send_policy SET value = %s "
                        "WHERE policy_key = 'quiet_hours'",
                        (json.dumps(QUIET),))
        # #884: that sentence is a CHECK, not a comment. The window and the
        # campus clock are read back as `run_send` reads them, and the
        # product's own planner must plan a routine SMS to fire at
        # SEND_CLOCK. If it would hold it, nothing here may run.
        held = cls._routine_plan_at(SEND_CLOCK)
        if held is not None:
            cls.tearDownClass()
            raise AssertionError(
                f"the fixture's quiet window covers SEND_CLOCK "
                f"({SEND_CLOCK.isoformat()}): a routine notice is held "
                f"({held}), so the control would fail and sent == [] would "
                "pass on the hold, not the opt-out; refusing to run")
        with cls.conn.cursor() as cur:
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (Q-37)',"
                "'2026-08-08','the suppression campus') ON CONFLICT DO NOTHING",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"q37"}'))
            for sfx in ("urgent", "routine", "control", "login-clean", "login-stopped"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',%s) "
                    "ON CONFLICT DO NOTHING",
                    (T1, RELEASE, cls.ontology, f"space-q37-{sfx}",
                     f"Q37 Hall {sfx}", '{"source_document": "plan.pdf"}'))

    @classmethod
    def _routine_plan_at(cls, clock):
        """None when the product plans a routine SMS to fire at `clock`
        under the campus clock and window the database now holds; else the
        plan's reason (a hold, or a refusal for a missing clock)."""
        with cls.conn.cursor() as cur:
            cur.execute("SELECT policy_key, value FROM spine.send_policy "
                        "WHERE policy_key IN ('fallback_cascade_window',"
                        "'quiet_hours')")
            policy = dict(cur.fetchall())
            cur.execute("SELECT timezone FROM spine.tenants WHERE "
                        "tenant_id = %s", (T1,))
            tz = cur.fetchone()[0]
        [plan] = plan_channels(
            urgency="routine", safety_adjacent=False, channels=["sms"],
            tenant_timezone=tz, quiet_hours=policy["quiet_hours"],
            cascade_window_minutes=int(
                policy["fallback_cascade_window"]["minutes"]),
            now=clock)
        if plan.refused or plan.deferred_until is not None:
            return plan.reason
        return None

    @classmethod
    def tearDownClass(cls):
        with cls.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET timezone = NULL "
                        "WHERE tenant_id = %s", (T1,))
            cur.execute("UPDATE spine.send_policy SET value = "
                        "'{\"start\": \"22:00\", \"end\": \"07:00\"}' "
                        "WHERE policy_key = 'quiet_hours'")
        cls.conn.close()

    def _notice(self, sfx, urgency, *, endpoint, suppressed):
        space = f"space-q37-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            ref = f"q37-{sfx}-00"
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,'sis.housing',"
                "%s,%s)", (T1, ref, space, NOW - timedelta(days=30),
                           NOW - timedelta(hours=1), NOW))
            # THE MEMBER BELIEF SAYS OPTED-OUT=FALSE — a roster sync that
            # never saw the STOP. The opt-out, if any, is ONLY on the
            # endpoint row below.
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s,%s,'sms',%s,'sis.contacts',%s,%s,false)",
                (T1, ref, endpoint, NOW - timedelta(hours=1), NOW))
            if suppressed:
                cur.execute(
                    "INSERT INTO spine.channel_suppressions (tenant_id, "
                    "channel, endpoint, suppressed, source, as_of) VALUES "
                    "(%s,'sms',%s,true,'sms_stop',%s)",
                    (T1, endpoint, NOW - timedelta(hours=2)))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref="ops-lead",
                                   now=NOW, urgency=urgency)
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"],
                        approver_ref="dean-rivera",
                        reason="the outage affects Q37 Hall")
        with self.conn.cursor() as cur:
            # #483 (EX1): the send paths' expiry legs read the DATABASE's
            # clock (`dispatch.NOTICE_UNEXPIRED`, the fence's own rule),
            # while `run_send` stamps a missing expiry from the send clock,
            # held here at NOW. That stamp is long past on the database's
            # clock, so the notice carries its expiry BY CONSTRUCTION: one
            # day ahead of the database's own clock, read in SQL (no read of
            # the process clock), which `run_send`'s COALESCE keeps.
            cur.execute("UPDATE spine.notices SET expiry = clock_timestamp() "
                        "+ interval '1 day' WHERE tenant_id = %s AND "
                        "notice_id = %s", (T1, drafted["notice_id"]))
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]})))
            outbox = str(cur.fetchone()[0])
        return drafted["notice_id"], outbox

    def _sealed_plan(self, notice):
        """The SMS leg of the plan `run_send` sealed for `notice`
        (`notice.dispatched`): its `deferred_until` is None only when the
        notice was not held."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id = %s AND literal = 'notice.dispatched' "
                        "AND payload->>'notice_id' = %s", (T1, notice))
            rows = cur.fetchall()
        self.assertEqual(len(rows), 1, rows)
        return rows[0][0]["channels"]["sms"]

    def _state(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, detail FROM "
                        "spine.delivery_projections WHERE notice_id = %s",
                        (notice,))
            return cur.fetchone()

    def test_the_fixture_check_sees_a_hold_inside_its_window(self):
        """#884: the check `setUpClass` makes is not vacuous. The same
        planner, on the same rows, holds a routine notice at 03:00:30 Los
        Angeles on the fixture's day, the minute the wall clock used to
        fail the control in, and plans it to fire at SEND_CLOCK."""
        inside = datetime(2026, 8, 6, 10, 0, 30, tzinfo=timezone.utc)
        self.assertIn("held for quiet hours", self._routine_plan_at(inside)
                      or "", "the fixture's check cannot see a hold")
        self.assertIsNone(self._routine_plan_at(SEND_CLOCK))

    def test_the_process_clock_is_refused_while_this_module_runs(self):
        """#884: the guard of record is in place. Each binding of the
        product's process clock refuses by name, and only these do."""
        names = _clock_bindings(_refuse_the_process_clock)
        self.assertTrue({"packages.spine.notify.send",
                         "packages.spine.worker"} <= set(names), names)
        self.assertEqual(_clock_bindings(_REAL_WALL_CLOCK), [],
                         "a binding of the real process clock is unpatched")
        for name in names:
            with self.assertRaises(ProcessClockRead):
                sys.modules[name].wall_clock()
        del _CLOCK_READS[:]

    def test_a_ROUTINE_notice_is_stopped_by_the_endpoint_suppression(self):
        """THE LOAD-BEARING LAW: member_contacts says opted_out=false, but
        the endpoint said STOP — the routine notice must NOT go."""
        notice, outbox = self._notice("routine", "routine",
                                      endpoint=SUPPRESSED_EP, suppressed=True)
        adapter = Adapter()
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-q37-r", adapter=adapter,
                       send_clock=SEND_CLOCK)
        # #884: the notice was NOT held, so nothing but the opt-out stood
        # between it and the wire; `sent == []` cannot pass on a hold.
        self.assertIsNone(self._sealed_plan(notice)["deferred_until"],
                          "the routine notice was held for quiet hours: "
                          "sent == [] would witness the hold, not the STOP")
        self.assertEqual(adapter.sent, [],
                         "a routine notice reached an endpoint that said "
                         "STOP — the unmatched opt-out was dropped")
        self.assertEqual(self._state(notice), ("endpoint_suppressed",
                                               "opted_out"))
        self.assertEqual((out["deferred"], out["suppressed"]), (0, 1), out)

    def test_an_URGENT_notice_OVERRIDES_the_endpoint_suppression(self):
        notice, outbox = self._notice("urgent", "urgent",
                                      endpoint=URGENT_EP, suppressed=True)
        adapter = Adapter()
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant="w-q37-u", adapter=adapter, send_clock=SEND_CLOCK)
        self.assertEqual(adapter.sent, [URGENT_EP],
                         "an urgent notice was suppressed by an endpoint "
                         "opt-out — the emergency carve-out must override it")
        self.assertEqual(self._state(notice)[0], "dispatched")

    def test_the_CONTROL_with_no_suppression_SENDS(self):
        """Proof the suppression is what stopped the routine notice: same
        path, no endpoint suppression, opted_out=false → it sends."""
        notice, outbox = self._notice("control", "routine",
                                      endpoint=CLEAN_EP, suppressed=False)
        adapter = Adapter()
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant="w-q37-c", adapter=adapter, send_clock=SEND_CLOCK)
        # #884: a hold is not an over-refusal, and says so by name.
        self.assertIsNone(self._sealed_plan(notice)["deferred_until"],
                          "the control was held for quiet hours: the "
                          "fixture's window covers the send clock")
        self.assertEqual(adapter.sent, [CLEAN_EP],
                         "a routine notice to a clean endpoint was wrongly "
                         "suppressed — the guard is over-refusing")
        self.assertEqual(self._state(notice)[0], "dispatched")

    def test_fictional_login_can_record_stop_and_send_with_the_reduced_reader_grant(self):
        clean_endpoint, stopped_endpoint = "+12015550118", "+12015550119"
        sent_notice, send = self._notice("login-clean", "routine", endpoint=clean_endpoint, suppressed=False)
        held_notice, hold = self._notice("login-stopped", "routine", endpoint=stopped_endpoint, suppressed=False)

        def restore_role():
            with self.conn.transaction():
                self.conn.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
                self.conn.execute("REVOKE spine_console_reader FROM spine_app")
                self.conn.execute(
                    "GRANT spine_console_reader TO spine_app "
                    "WITH ADMIN FALSE, INHERIT FALSE, SET TRUE"
                )
                self.conn.execute("GRANT spine_console_reader TO CURRENT_USER")
                self.conn.execute("GRANT CONNECT ON DATABASE template1 TO PUBLIC")

        self.addCleanup(restore_role)
        self.conn.execute("REVOKE CONNECT ON DATABASE template1 FROM PUBLIC")
        database = self.conn.execute("SELECT current_database()").fetchone()[0]
        enable_fictional_role(self.conn, database=database)
        enable_fictional_role(self.conn, database=database)
        password = secrets.token_urlsafe(32)
        try:
            verifier = self.conn.pgconn.encrypt_password(password.encode(), b"spine_app", b"scram-sha-256")
            self.conn.execute(sql.SQL("ALTER ROLE spine_app PASSWORD {}").format(sql.Literal(verifier.decode())))
        except psycopg.Error:
            raise AssertionError("could not seat the ephemeral fictional login") from None
        dsn = make_conninfo(db_util.DSN, user="spine_app", password=password)
        try:
            runtime = psycopg.connect(dsn, autocommit=True)
        except psycopg.Error:
            raise AssertionError("the fictional connection could not authenticate as spine_app") from None
        with runtime, mock.patch.dict(os.environ, {"SPINE_DATABASE_URL": dsn}):
            self.assertEqual(runtime.execute("SELECT session_user, current_user").fetchone(), ("spine_app", "spine_app"))
            self.assertEqual(runtime.execute("""
                SELECT rolsuper, rolbypassrls, rolcreaterole FROM pg_roles WHERE rolname = session_user
            """).fetchone(), (False, False, False))
            self.assertEqual(runtime.execute("""
                SELECT member::regrole::text, set_option, inherit_option, admin_option
                FROM pg_auth_members WHERE roleid = 'spine_console_reader'::regrole
            """).fetchall(), [("spine_app", True, False, False)])
            read_queue(runtime, tenant_id=T1)
            self.assertEqual(runtime.execute("SELECT current_user").fetchone()[0], "spine_app")

            try:
                app._sms_consent(T1, stopped_endpoint, opted_out=True)
            except psycopg.OperationalError:
                raise AssertionError("the STOP handler could not use the fictional login") from None
            runtime.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            adapter = Adapter()
            run_send(runtime, tenant_id=T1, outbox_id=send, claimant="w-fictional-send", adapter=adapter,
                     send_clock=SEND_CLOCK)
            run_send(runtime, tenant_id=T1, outbox_id=hold, claimant="w-fictional-hold", adapter=adapter,
                     send_clock=SEND_CLOCK)
            self.assertEqual(adapter.sent, [clean_endpoint])
            self.assertEqual(self._state(sent_notice)[0], "dispatched")
            self.assertEqual(self._state(held_notice), ("endpoint_suppressed", "opted_out"))
            with self.assertRaisesRegex(psycopg.errors.RaiseException, "changes by SUPERSESSION"):
                runtime.execute("UPDATE spine.channel_suppressions SET suppressed = false "
                                "WHERE tenant_id = %s AND endpoint = %s AND superseded_at IS NULL",
                                (T1, stopped_endpoint))
            self.assertTrue(runtime.execute("SELECT suppressed FROM spine.channel_suppressions "
                                            "WHERE tenant_id = %s AND endpoint = %s AND superseded_at IS NULL",
                                            (T1, stopped_endpoint)).fetchone()[0])


class SuppressionClockHeld(unittest.TestCase):
    """#884: no verdict in this module may depend on the time of day it
    runs. A `run_send` with no `send_clock` reads the process wall clock,
    and the routine plan compares THAT instant with the fixture's quiet
    window in the campus's timezone, so the fixture's "does NOT cover NOW"
    is false one minute a day (03:00 Los Angeles: the control is held and
    fails, and the routine test's `sent == []` can pass on the hold).

    THE EARLY WARNING, NOT THE GUARD: it reads this file's source with
    `ast`, needs no database, so it runs in the fast checks and names the
    line of a direct call that drops the clock. It sees only that spelling
    (an alias, a partial or `worker.beat` passes it); the guard of record
    is the module's refusal of the process clock (`setUpModule`)."""

    def test_every_send_in_this_module_holds_the_fixture_clock(self):
        import ast
        tree = ast.parse(pathlib.Path(__file__).read_text(encoding="utf-8"))
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and (
            getattr(n.func, "id", None) == "run_send"
            or getattr(n.func, "attr", None) == "run_send")]
        self.assertTrue(calls, "no run_send call found: the witness reads "
                               "nothing and would pass on any module")
        unheld = [n.lineno for n in calls
                  if not any(k.arg == "send_clock"
                             and isinstance(k.value, ast.Name)
                             and k.value.id == "SEND_CLOCK"
                             for k in n.keywords)]
        self.assertEqual(unheld, [],
                         "run_send called without send_clock=SEND_CLOCK at "
                         f"lines {unheld}: the plan then reads the process "
                         "wall clock, and the fixture's quiet window covers "
                         "it one minute a day, so the verdict depends on "
                         "the time of day the test runs")


class SuppressionConsent(_ClockHeld, unittest.TestCase):
    """`_sms_consent` records the endpoint's opt-out even with NO member."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _live(self, endpoint):
        with self.conn.cursor() as cur:
            cur.execute("SELECT suppressed FROM spine.channel_suppressions "
                        "WHERE tenant_id=%s AND channel='sms' AND endpoint=%s "
                        "AND superseded_at IS NULL", (T1, endpoint))
            rows = cur.fetchall()
            return rows

    def test_an_UNMATCHED_stop_is_recorded(self):
        ep = "+12015550101"
        app._sms_consent(T1, ep, opted_out=True)     # no member owns this
        self.assertEqual(self._live(ep), [(True,)],
                         "an unmatched STOP recorded no endpoint suppression "
                         "— the Q-37 hole is still open")

    def test_start_supersedes_and_stop_is_idempotent(self):
        ep = "+12015550102"
        app._sms_consent(T1, ep, opted_out=True)
        app._sms_consent(T1, ep, opted_out=True)     # repeat — idempotent
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.channel_suppressions "
                        "WHERE tenant_id=%s AND endpoint=%s", (T1, ep))
            self.assertEqual(cur.fetchone()[0], 1,
                             "a repeated STOP grew unbounded churn")
        app._sms_consent(T1, ep, opted_out=False)    # START supersedes
        self.assertEqual(self._live(ep), [(False,)])
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.channel_suppressions "
                        "WHERE tenant_id=%s AND endpoint=%s AND "
                        "superseded_at IS NULL", (T1, ep))
            self.assertEqual(cur.fetchone()[0], 1, "more than one live row")


class SuppressionLaws(_ClockHeld, unittest.TestCase):
    """The five immutability laws mirror member_contacts, and they FIRE."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _insert(self, ep, *, suppressed=True, as_of=None, superseded_at=None):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.channel_suppressions (tenant_id, channel, "
                "endpoint, suppressed, source, as_of, superseded_at) VALUES "
                "(%s,'sms',%s,%s,'sms_stop',%s,%s) RETURNING suppression_id",
                (T1, ep, suppressed, as_of or "2026-08-06T00:00:00Z",
                 superseded_at))
            return cur.fetchone()[0]

    def test_a_suppression_is_not_deletable(self):
        sid = self._insert("+12015550110")
        with self.conn.cursor() as cur, self.assertRaises(Exception):
            cur.execute("DELETE FROM spine.channel_suppressions WHERE "
                        "suppression_id=%s", (sid,))

    def test_it_changes_by_supersession_only(self):
        sid = self._insert("+12015550111")
        with self.conn.cursor() as cur, self.assertRaises(Exception):
            cur.execute("UPDATE spine.channel_suppressions SET suppressed=false "
                        "WHERE suppression_id=%s", (sid,))
        # but setting superseded_at is allowed.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.channel_suppressions SET "
                        "superseded_at=now() WHERE suppression_id=%s", (sid,))

    def test_it_cannot_be_born_as_of_the_future(self):
        with self.conn.cursor() as cur, self.assertRaises(Exception):
            cur.execute(
                "INSERT INTO spine.channel_suppressions (tenant_id, channel, "
                "endpoint, suppressed, source, as_of) VALUES "
                "(%s,'sms','+12015550112',true,'sms_stop','2999-01-01')", (T1,))

    def test_only_one_live_row_per_endpoint(self):
        self._insert("+12015550113")
        with self.conn.cursor() as cur, self.assertRaises(Exception):
            self._insert("+12015550113")     # second LIVE row for same endpoint

    def test_a_supersession_cannot_be_POST_DATED(self):
        """THE TEETH (a door's P2): a future superseded_at reads as
        not-live to the mint NOW and claims the STOP lifted later — a
        schema-level un-say of a live STOP. 0071's guard, ported."""
        sid = self._insert("+12015550114")
        with self.conn.cursor() as cur, self.assertRaises(Exception):
            cur.execute("UPDATE spine.channel_suppressions SET superseded_at "
                        "= now() + interval '1 hour' WHERE suppression_id=%s",
                        (sid,))

    def test_a_superseded_suppression_cannot_be_resurrected(self):
        sid = self._insert("+12015550115")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.channel_suppressions SET "
                        "superseded_at=now() WHERE suppression_id=%s", (sid,))
        with self.conn.cursor() as cur, self.assertRaises(Exception):
            cur.execute("UPDATE spine.channel_suppressions SET "
                        "superseded_at=NULL WHERE suppression_id=%s", (sid,))

    def test_it_cannot_be_truncated(self):
        self._insert("+12015550116")
        with self.conn.cursor() as cur, self.assertRaises(Exception):
            cur.execute("TRUNCATE spine.channel_suppressions")

    def test_the_PK_cannot_be_rewritten_in_place(self):
        # a re-door's P3: the PK guard is present but member_contacts never
        # witnessed its own; on the table whose job is holding a STOP, the
        # self-defense clause earns a witness of its own.
        sid = self._insert("+12015550117")
        with self.conn.cursor() as cur, self.assertRaises(Exception):
            cur.execute("UPDATE spine.channel_suppressions SET "
                        "suppression_id = gen_random_uuid() WHERE "
                        "suppression_id = %s", (sid,))


class FictionalRoleNonSuperuserOwner(_ClockHeld, unittest.TestCase):
    """Live PostgreSQL 18 proof under a non-superuser CREATEROLE NOBYPASSRLS
    schema owner matching Gate A AWS RDS (`spine_master`)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)

    @classmethod
    def tearDownClass(cls):
        cls.admin.close()

    def _rls_flags(self):
        return self.admin.execute(
            "SELECT relrowsecurity, relforcerowsecurity "
            "FROM pg_class WHERE oid = 'spine.tenants'::regclass"
        ).fetchone()

    def _app_can_login(self):
        return self.admin.execute(
            "SELECT rolcanlogin FROM pg_roles WHERE rolname = 'spine_app'"
        ).fetchone()[0]

    def _reader_members(self):
        return self.admin.execute("""
            SELECT member::regrole::text, set_option, inherit_option, admin_option
              FROM pg_auth_members
             WHERE roleid = 'spine_console_reader'::regrole
             ORDER BY member::regrole::text, admin_option, set_option, inherit_option
        """).fetchall()

    def _non_superuser_owner(self, *, revoke_template1=True):
        owner_role = "spine_master_sim"
        password = secrets.token_urlsafe(32)
        owner_conn = None

        def cleanup():
            if owner_conn is not None and not owner_conn.closed:
                owner_conn.close()
            if revoke_template1:
                self.admin.execute("GRANT CONNECT ON DATABASE template1 TO PUBLIC")
            self.admin.execute("ALTER TABLE spine.tenants OWNER TO postgres")
            self.admin.execute("ALTER TABLE spine.tenants ENABLE ROW LEVEL SECURITY")
            self.admin.execute("ALTER TABLE spine.tenants FORCE ROW LEVEL SECURITY")
            self.admin.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
            self.admin.execute("REVOKE spine_console_reader FROM spine_app CASCADE")
            self.admin.execute(f"REVOKE spine_console_reader FROM {owner_role} CASCADE")
            self.admin.execute(f"REVOKE spine_app FROM {owner_role} CASCADE")
            self.admin.execute(f"REVOKE USAGE ON SCHEMA spine FROM {owner_role}")
            self.admin.execute("GRANT spine_console_reader TO postgres")
            self.admin.execute(
                "GRANT spine_console_reader TO spine_app "
                "WITH ADMIN FALSE, INHERIT FALSE, SET TRUE"
            )
            self.admin.execute("GRANT spine_app TO postgres")
            self.admin.execute(f"DROP ROLE IF EXISTS {owner_role}")

        self.addCleanup(cleanup)
        if revoke_template1:
            self.admin.execute("REVOKE CONNECT ON DATABASE template1 FROM PUBLIC")
        self.admin.execute(
            sql.SQL(
                "CREATE ROLE {} LOGIN NOSUPERUSER NOBYPASSRLS CREATEROLE "
                "NOCREATEDB NOREPLICATION PASSWORD {}"
            ).format(sql.Identifier(owner_role), sql.Literal(password))
        )
        self.admin.execute(f"GRANT USAGE ON SCHEMA spine TO {owner_role}")
        self.admin.execute(f"ALTER TABLE spine.tenants OWNER TO {owner_role}")
        # Mirror PG 16-18 CREATEROLE bootstrap ADMIN-only ownership of roles
        # created by spine_master in 0015, 0116 and 0158.
        self.admin.execute("REVOKE spine_console_reader FROM postgres")
        self.admin.execute("REVOKE spine_console_reader FROM spine_app")
        self.admin.execute("REVOKE spine_app FROM postgres")
        self.admin.execute(
            f"GRANT spine_console_reader TO {owner_role} "
            "WITH ADMIN TRUE, INHERIT FALSE, SET FALSE"
        )
        self.admin.execute(
            f"GRANT spine_app TO {owner_role} "
            "WITH ADMIN TRUE, INHERIT FALSE, SET FALSE"
        )
        dsn = make_conninfo(db_util.DSN, user=owner_role, password=password)
        owner_conn = psycopg.connect(dsn, autocommit=True)
        # Mirror 0015_console_read_path.sql:83 and 0158 run as the non-superuser owner.
        owner_conn.execute("GRANT spine_console_reader TO CURRENT_USER")
        owner_conn.execute(
            "GRANT spine_console_reader TO spine_app "
            "WITH ADMIN FALSE, INHERIT FALSE, SET TRUE"
        )
        database = owner_conn.execute("SELECT current_database()").fetchone()[0]
        return owner_conn, dsn, database

    def test_nonsuperuser_createrole_owner_enables_and_repeats_idempotently(self):
        mconn, _dsn, database = self._non_superuser_owner()
        self.assertEqual(
            mconn.execute(
                "SELECT rolsuper, rolbypassrls, rolcreaterole "
                "FROM pg_roles WHERE rolname = current_user"
            ).fetchone(),
            (False, False, True),
        )
        enable_fictional_role(mconn, database=database)
        self.assertTrue(self._app_can_login())
        self.assertEqual(
            self._reader_members(),
            [
                ("spine_app", True, False, False),
                ("spine_master_sim", False, False, True),
            ],
        )
        self.assertEqual(self._rls_flags(), (True, True))
        # FORCE RLS still binds the non-superuser table owner after commit.
        self.assertEqual(
            mconn.execute("SELECT count(*) FROM spine.tenants").fetchone()[0],
            0,
        )
        # Second call must be idempotent.
        enable_fictional_role(mconn, database=database)
        self.assertTrue(self._app_can_login())
        self.assertEqual(
            self._reader_members(),
            [
                ("spine_app", True, False, False),
                ("spine_master_sim", False, False, True),
            ],
        )
        self.assertEqual(self._rls_flags(), (True, True))

    def test_extra_nonsynthetic_tenant_refuses_rolls_back_and_keeps_force_rls(self):
        mconn, _dsn, database = self._non_superuser_owner()
        extra_tid = "00000000-0000-4000-8000-000000000002"

        def remove_extra():
            self.admin.execute("SELECT set_config('app.tenant_id', %s, false)", (extra_tid,))
            self.admin.execute("DELETE FROM spine.tenants WHERE tenant_id = %s", (extra_tid,))

        self.addCleanup(remove_extra)
        self.admin.execute("SELECT set_config('app.tenant_id', %s, false)", (extra_tid,))
        self.admin.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
            "VALUES (%s, 'real-campus', 'Real Campus', false)",
            (extra_tid,),
        )
        before_members = self._reader_members()
        with self.assertRaisesRegex(Refused, "seeded synthetic campus"):
            enable_fictional_role(mconn, database=database)
        self.assertFalse(self._app_can_login())
        self.assertEqual(self._rls_flags(), (True, True))
        self.assertEqual(self._reader_members(), before_members)
        self.assertEqual(
            [row for row in before_members if row[0] == "spine_app"],
            [("spine_app", True, False, False)],
        )

    def test_extra_spine_app_membership_refuses_before_enabling_login(self):
        mconn, _dsn, database = self._non_superuser_owner()
        extra_role = "fictional_extra_priv"

        def drop_extra():
            self.admin.execute(f"REVOKE {extra_role} FROM spine_app")
            self.admin.execute(f"DROP ROLE IF EXISTS {extra_role}")

        self.addCleanup(drop_extra)
        self.admin.execute(f"CREATE ROLE {extra_role} NOLOGIN")
        self.admin.execute(f"GRANT {extra_role} TO spine_app")
        with self.assertRaisesRegex(Refused, "RLS-bound role attributes"):
            enable_fictional_role(mconn, database=database)
        self.assertFalse(self._app_can_login())
        self.assertEqual(self._rls_flags(), (True, True))

    def test_extra_console_reader_membership_refuses_and_rolls_back_login(self):
        mconn, _dsn, database = self._non_superuser_owner()
        extra_role = "fictional_extra_reader"

        def drop_extra():
            self.admin.execute(f"REVOKE spine_console_reader FROM {extra_role}")
            self.admin.execute(f"DROP ROLE IF EXISTS {extra_role}")

        self.addCleanup(drop_extra)
        self.admin.execute(f"CREATE ROLE {extra_role} NOLOGIN")
        self.admin.execute(f"GRANT spine_console_reader TO {extra_role}")
        with self.assertRaisesRegex(Refused, "SET-only grant"):
            enable_fictional_role(mconn, database=database)
        self.assertFalse(self._app_can_login())
        self.assertEqual(self._rls_flags(), (True, True))

    def test_open_transaction_refuses_before_touching_database(self):
        mconn, dsn, database = self._non_superuser_owner()
        with mconn.transaction():
            with self.assertRaisesRegex(Refused, "idle connection"):
                enable_fictional_role(mconn, database=database)
        with psycopg.connect(dsn, autocommit=False) as intrans:
            intrans.execute("SELECT 1")
            with self.assertRaisesRegex(Refused, "idle connection"):
                enable_fictional_role(intrans, database=database)
            intrans.rollback()
        self.assertFalse(self._app_can_login())
        self.assertEqual(self._rls_flags(), (True, True))

    def test_custom_connectable_template_database_refuses(self):
        mconn, _dsn, database = self._non_superuser_owner()
        extra_db = "fictional_custom_tmpl"

        def drop_extra_db():
            self.admin.execute(f"ALTER DATABASE {extra_db} WITH IS_TEMPLATE false")
            self.admin.execute(f"DROP DATABASE IF EXISTS {extra_db} WITH (FORCE)")

        self.addCleanup(drop_extra_db)
        self.admin.execute(
            f"CREATE DATABASE {extra_db} WITH IS_TEMPLATE true ALLOW_CONNECTIONS true"
        )
        with self.assertRaisesRegex(Refused, "dedicated fictional cluster"):
            enable_fictional_role(mconn, database=database)
        self.assertFalse(self._app_can_login())
        self.assertEqual(self._rls_flags(), (True, True))

    def test_public_connect_on_template1_refuses_before_enabling_login(self):
        mconn, _dsn, database = self._non_superuser_owner(revoke_template1=False)
        with self.assertRaisesRegex(Refused, "template1"):
            enable_fictional_role(mconn, database=database)
        self.assertFalse(self._app_can_login())
        self.assertEqual(self._rls_flags(), (True, True))

    def test_public_connect_on_postgres_refuses_and_revoking_postgres_and_template1_succeeds(self):
        fictional_db = "fictional_confined_1285"
        templates = self.admin.execute(
            "SELECT datname FROM pg_database "
            "WHERE datistemplate AND NOT datallowconn AND starts_with(datname, 'spine_tmpl_')"
        ).fetchall()
        self.assertEqual(len(templates), 1, templates)
        fconn = None

        def cleanup():
            if fconn is not None and not fconn.closed:
                fconn.close()
            self.admin.execute("GRANT CONNECT ON DATABASE postgres, template1 TO PUBLIC")
            self.admin.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
            self.admin.execute("REVOKE spine_console_reader FROM spine_app")
            self.admin.execute(
                "GRANT spine_console_reader TO spine_app "
                "WITH ADMIN FALSE, INHERIT FALSE, SET TRUE"
            )
            self.admin.execute("GRANT spine_console_reader TO CURRENT_USER")
            self.admin.execute(
                sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(sql.Identifier(fictional_db))
            )

        self.addCleanup(cleanup)
        self.admin.execute(
            sql.SQL("CREATE DATABASE {} TEMPLATE {}").format(
                sql.Identifier(fictional_db), sql.Identifier(templates[0][0])
            )
        )
        fconn = psycopg.connect(make_conninfo(db_util.DSN, dbname=fictional_db), autocommit=True)
        with self.assertRaisesRegex(Refused, r"postgres.*template1"):
            enable_fictional_role(fconn, database=fictional_db)
        self.assertFalse(self._app_can_login())

        self.admin.execute("REVOKE CONNECT ON DATABASE postgres, template1 FROM PUBLIC")
        enable_fictional_role(fconn, database=fictional_db)
        self.assertTrue(self._app_can_login())
        self.assertFalse(
            self.admin.execute("SELECT has_database_privilege('spine_app', 'postgres', 'CONNECT')").fetchone()[0]
        )
        self.assertFalse(
            self.admin.execute("SELECT has_database_privilege('spine_app', 'template1', 'CONNECT')").fetchone()[0]
        )
        self.assertTrue(
            self.admin.execute(
                "SELECT has_database_privilege('spine_app', %s, 'CONNECT')", (fictional_db,)
            ).fetchone()[0]
        )


if __name__ == "__main__":
    unittest.main()
