"""#504 slice 1.1: the member's code door, witnessed through its public entries.

A member who has lost her receipt asks for a code at `/m/code`; the worker's beat texts it to her number after every
notice and page it owes; typed in the same browser within its ten minutes, the code opens a stored session only when
exactly one current member holds that number, the campus's own records last gave it to her, and her membership is
live (the founder's decision of 26 November 2026 on #504). Anyone else is sent to a named person at `/ask`.

Each witness names a failure of the brief's table (F1 to F22) and was red before the code that greens it. The acts
are public entries only: the `/m` routes on an in-process `TestClient` (http and https), `worker.beat` with the
product's `TwilioShapedSms` against the provider fake in its own process, the fake's ledger read afterwards, and
`POST /webhooks/sms/inbound` for STOP and START. The record itself is reached as `spine_app` and as the owner.

**CLOCKS ARE THE DATABASE'S, AND NONE IS WAITED FOR.** Expiry, staleness and the cap's windows are reached by moving
`requested_at`, `sent_at` and `expires_at` EARLIER through the owner connection (the guard admits only that
direction). The lane's budget runs on a virtual clock. A race is held by a row lock the test holds; the one poll
below waits on a named database condition, bounded, never on time passing.

Fictional data only: `555 01xx` numbers under area codes the fictional register admits, built at run time.
"""
import hashlib
import itertools
import json
import os
import pathlib
import re
import secrets
import sys
import unittest
from datetime import timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify.budget import SendBudget  # noqa: E402
from packages.spine.notify.twilio_shape import TwilioShapedSms  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402
from packages.spine.tests.sms_provider_fake import FakeProvider  # noqa: E402

T1 = db_util.TENANT
SECRET = "test-session-secret-member-door"
#: Ruling 325 row 10 as he seated it, and the order he chose on 26 November 2026 ("Warning first, code last ...
#: Same words, reordered"): sentences 3, 4, 1, 2.
SEATED_ROW_10 = ("Your sign-in code is {code}. It expires in {minutes} minutes. Do not share it with anyone. If you "
                 "did not ask for it, ignore this message.")
_ROW_10 = re.split(r"(?<=\.) ", SEATED_ROW_10)
ROW_10_REORDERED = " ".join(_ROW_10[i] for i in (2, 3, 0, 1))
#: Short deadlines for the product's adapter: a stall costs a second, not twenty.
FAST = {"connect_seconds": 0.5, "total_seconds": 1.5}
GUARD = "a_member_sign_in_is_kept"
#: Area codes the register admits and the wired campus does not use, so a number here is never a resident's there.
_AREAS = ("212", "213", "303", "312", "512")
_numbers = itertools.count(0)


def number() -> str:
    """The next door number: an admitted area code, `555`, a line `01xx`."""
    n = next(_numbers)
    if n >= 100 * len(_AREAS):
        raise AssertionError("the door ran out of fictional numbers")
    return f"+1{_AREAS[n // 100]}55501{n % 100:02d}"


def _sha(seed: str) -> bytes:
    return hashlib.sha256(seed.encode()).digest()


# ── F22 · the record keeps itself (part a) ────────────────────────────────────────────────────────────────────────
class TheRecordKeepsItself(unittest.TestCase):
    """The guard, reached as the application's role and as the owner. A refusal is told by the guard's own name in
    the error's context, never by a message's words."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _q(self, sql, *params, conn=None):
        cur = (conn or self.conn).execute(sql, params)
        return cur.fetchall() if cur.description else []

    def _code(self, seed):
        return self._q("INSERT INTO spine.member_sign_ins (tenant_id, kind, channel, challenge_hash, handle_mac, "
                       "contact_ids, requested_at, state, tries) VALUES (%s, 'code', 'sms', %s, %s, '{}', now(), "
                       "'queued', 0) RETURNING sign_in_id::text", T1, _sha(f"c{seed}"), _sha(f"h{seed}"))[0][0]

    def _sent(self, seed):
        sid = self._code(seed)
        self._q("UPDATE spine.member_sign_ins SET state = 'sending', code_mac = %s, sent_at = now(), "
                "expires_at = now() + interval '10 minutes' WHERE tenant_id = %s AND sign_in_id = %s",
                _sha(f"m{seed}"), T1, sid)
        return sid

    def _session(self, seed):
        return self._q("INSERT INTO spine.member_sign_ins (tenant_id, kind, channel, token_hash, member_ref, "
                       "contact_id, proof, started_at, ends_at) VALUES (%s, 'session', 'sms', %s, %s, "
                       "gen_random_uuid(), 'code_sms', now(), now() + interval '24 hours') "
                       "RETURNING sign_in_id::text", T1, _sha(f"t{seed}"), f"guard-member-{seed}")[0][0]

    def _app(self):
        app = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(app.close)
        app.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        app.execute("SET ROLE spine_app")
        return app

    def _refused_by_the_guard(self, conn, sql, *params):
        with self.assertRaises(psycopg.Error) as caught:
            conn.execute(sql, params)
        self.assertIn(GUARD, caught.exception.diag.context or "", caught.exception)
        return caught.exception

    def test_F22_each_rewrite_is_refused_by_the_guards_name_as_spine_app(self):
        """F22. As `spine_app`: an UPDATE of `member_ref`, `challenge_hash`, `handle_mac`, `token_hash` or `kind`;
        `state` moved backwards; `tries` lowered; `consumed_at` set twice; `expires_at` moved later. Each is refused
        by the guard, by name."""
        app = self._app()
        code, sent, session = self._code("a1"), self._sent("a2"), self._session("a3")
        done = self._code("a4")
        self._q("UPDATE spine.member_sign_ins SET state = 'done', outcome = 'stale', contact_ids = NULL "
                "WHERE tenant_id = %s AND sign_in_id = %s", T1, done)
        self._q("UPDATE spine.member_sign_ins SET tries = 3 WHERE tenant_id = %s AND sign_in_id = %s", T1, sent)
        self._q("UPDATE spine.member_sign_ins SET consumed_at = now(), consumed_as = 'fresh' "
                "WHERE tenant_id = %s AND sign_in_id = %s", T1, sent)
        where = "WHERE tenant_id = %s AND sign_in_id = %s"
        for name, sql, row in (
                ("member_ref", f"UPDATE spine.member_sign_ins SET member_ref = 'someone-else' {where}", session),
                ("challenge_hash", f"UPDATE spine.member_sign_ins SET challenge_hash = sha256('x') {where}", code),
                ("handle_mac", f"UPDATE spine.member_sign_ins SET handle_mac = sha256('y') {where}", code),
                ("token_hash", f"UPDATE spine.member_sign_ins SET token_hash = sha256('z') {where}", session),
                ("kind", f"UPDATE spine.member_sign_ins SET kind = 'session' {where}", code),
                ("state backwards", f"UPDATE spine.member_sign_ins SET state = 'queued', outcome = NULL {where}",
                 done),
                ("tries lowered", f"UPDATE spine.member_sign_ins SET tries = 1 {where}", sent),
                ("consumed twice", f"UPDATE spine.member_sign_ins SET consumed_at = now() + interval '1 second' "
                                   f"{where}", sent),
                ("expiry later", f"UPDATE spine.member_sign_ins SET expires_at = expires_at + interval '1 minute' "
                                 f"{where}", sent)):
            with self.subTest(name=name):
                self._refused_by_the_guard(app, sql, T1, row)

    def test_F22_DELETE_and_TRUNCATE_are_refused_by_the_guards_name(self):
        """F22. Even the owner, whose role may delete: the row guard refuses a DELETE and the statement guard a
        TRUNCATE, and the row is still there."""
        row = self._code("b1")
        self._refused_by_the_guard(self.conn, "DELETE FROM spine.member_sign_ins WHERE tenant_id = %s "
                                   "AND sign_in_id = %s", T1, row)
        self._refused_by_the_guard(self.conn, "TRUNCATE spine.member_sign_ins")
        self.assertEqual(self._q("SELECT count(*) FROM spine.member_sign_ins WHERE tenant_id = %s "
                                 "AND sign_in_id = %s", T1, row), [(1,)])

    def test_F22_the_owner_moves_each_clock_EARLIER_and_is_admitted(self):
        """The four instants that set a clock move earlier through the owner connection: this is how every
        witness below reaches expiry, staleness and the cap's windows."""
        sent, session = self._sent("c1"), self._session("c2")
        where = "WHERE tenant_id = %s AND sign_in_id = %s"
        self._q("UPDATE spine.member_sign_ins SET requested_at = requested_at - interval '1 hour', "
                f"sent_at = sent_at - interval '1 hour', expires_at = expires_at - interval '1 hour' {where}",
                T1, sent)
        self._q(f"UPDATE spine.member_sign_ins SET ends_at = ends_at - interval '1 hour' {where}", T1, session)
        [(late,)] = self._q(f"SELECT expires_at < now() FROM spine.member_sign_ins {where}", T1, sent)
        self.assertTrue(late)

    def test_the_table_is_forced_RLS_its_guards_ALWAYS_and_no_column_holds_a_secret(self):
        """F21's structural half: no column is named for a code, a handle or a token in clear; the one foreign key
        is the campus's; the policy is forced and both guards fire in replica mode too."""
        cols = [c for (c,) in self._q("SELECT attname FROM pg_attribute WHERE attrelid = "
                                      "'spine.member_sign_ins'::regclass AND attnum > 0 AND NOT attisdropped")]
        for word in ("code", "handle", "token", "endpoint", "phone"):
            self.assertNotIn(word, cols)
        self.assertEqual(self._q("SELECT confrelid::regclass::text FROM pg_constraint WHERE contype = 'f' "
                                 "AND conrelid = 'spine.member_sign_ins'::regclass"), [("spine.tenants",)])
        self.assertEqual(self._q("SELECT relrowsecurity, relforcerowsecurity FROM pg_class WHERE "
                                 "oid = 'spine.member_sign_ins'::regclass"), [(True, True)])
        self.assertEqual(self._q("SELECT tgname, tgenabled FROM pg_trigger WHERE tgrelid = "
                                 "'spine.member_sign_ins'::regclass AND NOT tgisinternal ORDER BY tgname"),
                         [(GUARD, "A"), (f"{GUARD}_by_truncate", "A")])


# ── the door's shared campus (parts b and c) ──────────────────────────────────────────────────────────────────────
class VirtualClock:
    """The lane budget's clock: it moves only when a witness moves it."""

    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def _open(cls):
    """The wired campus on the class's own database (each class builds its own with `start_db()` in its own
    `setUpClass`, which `test_suite_integrity` reads class by class)."""
    os.environ["SPINE_DATABASE_URL"] = db_util.DSN
    os.environ["SPINE_TENANT_ID"] = T1
    os.environ["SPINE_SESSION_SECRET"] = SECRET
    from fastapi.testclient import TestClient
    from packages.spine.api.app import app
    cls.app, cls.TestClient = app, TestClient
    cls.client = TestClient(app)
    cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
    cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
    cls.ontology = wc.open_release(cls.conn)
    wc.set_roster(cls.client)
    cls.client.cookies.clear()


class _Door(unittest.TestCase):
    """The wired campus (the fake provider in its own process, the on-call roster, a graph release), the `/m`
    routes on an http and an https client, and fixture members built per test. No tests of its own."""

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        os.environ["SPINE_SESSION_SECRET"] = SECRET
        os.environ["SPINE_TENANT_ID"] = T1
        # an earlier witness's queued rows are stale before this one begins, so its ledger is its own
        self._q("UPDATE spine.member_sign_ins SET requested_at = requested_at - interval '1 day' "
                "WHERE tenant_id = %s AND state = 'queued'", T1)

    def _q(self, sql, *params, conn=None):
        cur = (conn or self.conn).execute(sql, params)
        return cur.fetchall() if cur.description else []

    def member(self, endpoint, *, membership="current", relation="residence", source="sis.contacts",
               mirrored="0 days", opted_out=False):
        """A fixture member on `endpoint`: a current, lapsed or absent membership, and one live contact."""
        ref = f"door-{wc.letters()}"
        if membership == "current":
            self._q("INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, valid_from, source, "
                    "as_of) VALUES (%s, %s, 'space-door', %s, now() - interval '30 days', 'sis.housing', "
                    "now() - interval '1 hour')", T1, ref, relation)
        elif membership == "lapsed":
            self._q("INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, valid_from, "
                    "valid_to, source, as_of) VALUES (%s, %s, 'space-door', %s, now() - interval '60 days', "
                    "now() - interval '1 day', 'sis.housing', now() - interval '1 hour')", T1, ref, relation)
        self._q("INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, source, as_of, "
                "mirrored_at, opted_out) VALUES (%s, %s, 'sms', %s, %s, now() - %s::interval, now() - %s::interval, "
                "%s)", T1, ref, endpoint, source, mirrored, mirrored, opted_out)
        return ref

    def fake(self, fates=None):
        fake = FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER, fates=fates)
        self.addCleanup(fake.stop)
        return fake

    def adapter(self, port):
        return TwilioShapedSms(port=port, account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER, **FAST)

    def held_port(self):
        """A port bound and never listening: nothing answers on it, and no byte is written."""
        import socket
        probe = socket.socket()
        probe.bind(("127.0.0.1", 0))
        self.addCleanup(probe.close)
        return probe.getsockname()[1]

    def beat(self, adapter, **kw):
        out = worker.beat(self.conn, tenant_id=T1, adapter=adapter, now=wc.NOW, **kw)
        self.assertNotIn("member_code", out["errors"], out["errors"])
        return out

    @staticmethod
    def texts(fake, endpoint):
        """The bodies the fake took for `endpoint`, in its order."""
        return [r["body"].decode() if isinstance(r["body"], bytes) else r["body"]
                for r in fake.rows() if r["to_number"] == endpoint]

    @staticmethod
    def code_in(body):
        return re.search(r"code is ([0-9]{8})\.", body).group(1)

    def ask(self, endpoint):
        """Her request from a fresh browser, through the lane's one entry for it. Returns the challenge."""
        from packages.spine import member_sign_in as ms
        challenge = secrets.token_bytes(32)
        ms.request(self.conn, tenant_id=T1, challenge_hash=hashlib.sha256(challenge).digest(), endpoint=endpoint)
        return challenge

    def rows(self, endpoint):
        """`[(state, outcome, contact ids gone, code drawn)]` for the number, oldest first."""
        from packages.spine import member_sign_in as ms
        return self._q("SELECT state, outcome, contact_ids IS NULL, code_mac IS NOT NULL FROM spine.member_sign_ins "
                       "WHERE tenant_id = %s AND kind = 'code' AND handle_mac = %s ORDER BY requested_at, "
                       "sign_in_id", T1, ms.handle_mac(SECRET.encode(), T1, endpoint))

    def earlier(self, endpoint, minutes, *columns):
        from packages.spine import member_sign_in as ms
        sets = ", ".join(f"{c} = {c} - make_interval(mins => %s)" for c in columns)
        self._q(f"UPDATE spine.member_sign_ins SET {sets} WHERE tenant_id = %s AND handle_mac = %s",
                *([minutes] * len(columns)), T1, ms.handle_mac(SECRET.encode(), T1, endpoint))

    def text_in(self, endpoint, body):
        r = self.client.post("/webhooks/sms/inbound", json={"from_number": endpoint, "body": body})
        self.assertEqual(r.status_code, 200)


class OpenThen:
    """A two-phase SMS seam: `during()` runs while the wire is opened (before the record moves), and the send is
    recorded only when it is written."""

    wire = "fake"

    def __init__(self, during):
        self.during, self.written = during, []

    def open_send(self, *, endpoint, body, client_ref):
        self.during()
        outer = self

        class _Open:
            def send(self):
                outer.written.append(body)
                return "SM" + "0" * 32

            def close(self):
                pass
        return _Open()

    def send(self, **kw):
        raise AssertionError("the one-phase send was used on a two-phase seam")


class Crashes:
    """A seam that takes the body and then raises an error outside the seam's vocabulary: a crash after the
    record moved to `sending`."""

    wire = "fake"

    def __init__(self):
        self.bodies = []

    def send(self, *, endpoint, body, client_ref):
        self.bodies.append(body)
        raise RuntimeError("the worker died mid-call")


# ── the lane, through the beat and the fake's ledger (part b) ────────────────────────────────────────────────────
class TheLane(_Door):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        _open(cls)

    def test_F1_a_queued_code_is_texted_ONCE_in_row_10s_new_order_and_its_row_is_done(self):
        """F1 (the lane's half), F21. One request, one beat: the fake took exactly one text for her number, whose
        body is row 10's four sentences in the order he chose, with eight digits and ten minutes. Her row is done
        as `sent`, holds a code MAC and no longer its contact ids. A second beat sends nothing."""
        ep = number()
        self.member(ep)
        self.ask(ep)
        fake = self.fake()
        out = self.beat(self.adapter(fake.port))
        [body] = self.texts(fake, ep)
        self.assertEqual(body, ROW_10_REORDERED.replace("{code}", self.code_in(body)).replace("{minutes}", "10"))
        self.assertEqual(self.rows(ep), [("done", "sent", True, True)])
        self.assertEqual(out["member_code"].get("sent"), 1, out["member_code"])
        self.beat(self.adapter(fake.port))
        self.assertEqual(len(self.texts(fake, ep)), 1)

    def test_F6_the_beats_NOTICE_goes_out_before_the_CODE(self):
        """F6 (T-order). A resident's notice owed and a code queued, one beat: the ledger holds the notice first."""
        notice, phones = wc.drafted(self.conn, self.ontology, {f"res-{wc.letters()}": {}})
        wc.approve(self.client, notice)
        self.client.cookies.clear()
        ep = number()
        self.member(ep)
        self.ask(ep)
        fake = self.fake()
        self.beat(self.adapter(fake.port))
        ledger = [r["to_number"] for r in fake.rows()]
        [resident] = phones.values()
        self.assertIn(ep, ledger)
        self.assertLess(ledger.index(resident), ledger.index(ep), ledger)

    def test_F6_a_SPENT_budget_makes_no_wire_call_and_the_next_beat_sends_ONCE(self):
        """F6 (T-budget). The lane's own budget, spent before it begins: no wire call, her row still `queued`. The
        dispatch organ's budget is not the lane's: spent, it does not stop the next beat's code."""
        from packages.spine import member_sign_in as ms
        ep = number()
        self.member(ep)
        self.ask(ep)
        fake = self.fake()
        clock = VirtualClock()
        spent = SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=clock)
        clock.t += ms.MEMBER_CODE_BUDGET_SECONDS
        self.beat(self.adapter(fake.port), member_code_budget=spent)
        self.assertEqual((self.texts(fake, ep), self.rows(ep)), ([], [("queued", None, False, False)]))
        dispatch_spent = SendBudget(1.0, clock=clock)
        clock.t += 1.0
        self.beat(self.adapter(fake.port), send_budget=dispatch_spent)
        self.assertEqual(len(self.texts(fake, ep)), 1)
        self.assertEqual(ms.MEMBER_CODE_BUDGET_SECONDS, 5.0)

    def test_F7_thirty_JUNK_requests_ahead_do_not_hold_hers_back(self):
        """F7 (T-junk). Thirty requests for numbers nobody holds, queued before hers: hers is texted on the same
        beat, and every junk row is done `not_on_file`."""
        junk = [number() for _ in range(30)]
        for ep in junk:
            self.ask(ep)
        ep = number()
        self.member(ep)
        self.ask(ep)
        fake = self.fake()
        self.beat(self.adapter(fake.port))
        self.assertEqual(len(self.texts(fake, ep)), 1)
        self.assertEqual({r for j in junk for r in self.rows(j)}, {("done", "not_on_file", True, False)})

    def test_F5_the_cap_is_PER_NUMBER_and_STOP_then_START_does_not_reset_it(self):
        """F5 (T6). Twenty requests from fresh browsers: three texts, the rest `throttled`. Twenty more twenty
        minutes later: five in all. STOP and START for her number, five more twenty minutes after that: still five.
        A number two members share has one cap, not one per holder."""
        ep = number()
        self.member(ep)
        fake = self.fake()
        for _ in range(20):
            self.ask(ep)
        self.beat(self.adapter(fake.port))
        self.assertEqual(len(self.texts(fake, ep)), 3)
        self.assertEqual(sorted(r[1] for r in self.rows(ep)), ["sent"] * 3 + ["throttled"] * 17)
        self.earlier(ep, 20, "requested_at", "sent_at", "expires_at")
        for _ in range(20):
            self.ask(ep)
        self.beat(self.adapter(fake.port))
        self.assertEqual(len(self.texts(fake, ep)), 5)
        self.earlier(ep, 20, "requested_at", "sent_at", "expires_at")
        self.text_in(ep, "STOP")
        self.text_in(ep, "START")
        for _ in range(5):
            self.ask(ep)
        self.beat(self.adapter(fake.port))
        self.assertEqual(len(self.texts(fake, ep)), 5, "STOP then START reset her number's cap")
        shared = number()
        self.member(shared)
        self.member(shared)
        for _ in range(8):
            self.ask(shared)
        self.beat(self.adapter(fake.port))
        self.assertEqual(len(self.texts(fake, shared)), 3)

    def test_F13_the_wires_three_fates(self):
        """F13 (T12). A 5xx after the bytes left is `ambiguous` and never re-sent; a 4xx is `refused`; a provider
        that cannot be reached leaves the row `queued`, and the next beat sends it once."""
        amb, ref, blip = number(), number(), number()
        for ep in (amb, ref, blip):
            self.member(ep)
        self.ask(amb)
        self.ask(ref)
        fake = self.fake({amb: {"fate": "server_error"}, ref: {"fate": "refuse"}})
        self.beat(self.adapter(fake.port))
        self.assertEqual(self.rows(amb), [("done", "ambiguous", True, True)])
        self.assertEqual(self.rows(ref)[0][:3], ("done", "refused", True))
        self.beat(self.adapter(fake.port))
        self.assertEqual((len(self.texts(fake, amb)), len(self.texts(fake, ref))), (1, 1))
        self.ask(blip)
        self.beat(self.adapter(self.held_port()))
        self.assertEqual(self.rows(blip), [("queued", None, False, False)])
        self.beat(self.adapter(fake.port))
        self.beat(self.adapter(fake.port))
        self.assertEqual(len(self.texts(fake, blip)), 1)
        self.assertEqual(self.rows(blip), [("done", "sent", True, True)])

    def test_F14_a_CRASH_after_the_commit_is_never_sent_again(self):
        """F14 (T16a). The wire takes the body and the call dies outside the seam's vocabulary: the row stays
        `sending`, and later beats on a working wire send nothing for it."""
        ep = number()
        self.member(ep)
        self.ask(ep)
        crash = Crashes()
        worker.beat(self.conn, tenant_id=T1, adapter=crash, now=wc.NOW)
        self.assertEqual(len(crash.bodies), 1)
        self.assertEqual(self.rows(ep), [("sending", None, False, True)])
        fake = self.fake()
        self.beat(self.adapter(fake.port))
        self.beat(self.adapter(fake.port))
        self.assertEqual(self.texts(fake, ep), [])

    def test_F15_a_row_ANOTHER_LANE_holds_is_skipped_and_sent_once_in_all(self):
        """F15 (T16b). A second connection holds her row's lock: the beat skips it and sends nothing; released,
        the next beat sends it once."""
        ep = number()
        self.member(ep)
        challenge = self.ask(ep)
        holder = psycopg.connect(db_util.DSN)
        self.addCleanup(holder.close)
        holder.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        holder.execute("SELECT 1 FROM spine.member_sign_ins WHERE tenant_id = %s AND challenge_hash = %s "
                       "FOR UPDATE", (T1, hashlib.sha256(challenge).digest()))
        fake = self.fake()
        self.beat(self.adapter(fake.port))
        self.assertEqual(self.texts(fake, ep), [])
        holder.commit()
        self.beat(self.adapter(fake.port))
        self.beat(self.adapter(fake.port))
        self.assertEqual(len(self.texts(fake, ep)), 1)

    def test_F16_STALE_FROZEN_and_STOPPED_requests_are_never_texted(self):
        """F16 (T16c, T16d, T11). A request older than ten minutes is `stale`; under a campus send freeze every
        queued row is `frozen`; a number with a live STOP is `suppressed`. Nothing reaches the wire."""
        stale, frozen, stopped = number(), number(), number()
        for ep in (stale, frozen, stopped):
            self.member(ep)
        self.ask(stale)
        self.earlier(stale, 11, "requested_at")
        self.text_in(stopped, "STOP")
        self.ask(stopped)
        fake = self.fake()
        self.beat(self.adapter(fake.port))
        self.assertEqual(self.rows(stale), [("done", "stale", True, False)])
        self.assertEqual(self.rows(stopped), [("done", "suppressed", True, False)])
        self.ask(frozen)
        from packages.spine.notify.freeze import set_freeze
        set_freeze(self.conn, actor_ref="door-witness", reason="the code lane under a freeze", frozen=True,
                   tenant_id=T1)
        try:
            self.beat(self.adapter(fake.port))
        finally:
            set_freeze(self.conn, actor_ref="door-witness", reason="the witness ends", frozen=False, tenant_id=T1)
        self.assertEqual(self.rows(frozen), [("done", "frozen", True, False)])
        self.assertEqual(fake.rows(), [])

    def test_F16_a_STOP_that_arrives_while_the_wire_OPENS_is_honoured(self):
        """F16. Her STOP lands between the first checks and the record's move: the checks run again, the open wire
        is closed unwritten, and the row is `suppressed`."""
        ep = number()
        self.member(ep)
        self.ask(ep)
        seam = OpenThen(lambda: self.text_in(ep, "STOP"))
        worker.beat(self.conn, tenant_id=T1, adapter=seam, now=wc.NOW)
        self.assertEqual(seam.written, [])
        self.assertEqual(self.rows(ep), [("done", "suppressed", True, False)])

    def test_F12_only_a_CURRENT_holder_is_texted(self):
        """F12 (T9 b, c, h). A number held only by a departed member, or by a member with no membership row, is
        `not_sent_departed`; one departed and one current holder: the current member is texted."""
        departed, none, both = number(), number(), number()
        self.member(departed, membership="lapsed")
        self.member(none, membership=None)
        self.member(both, membership="lapsed")
        self.member(both)
        for ep in (departed, none, both):
            self.ask(ep)
        fake = self.fake()
        self.beat(self.adapter(fake.port))
        self.assertEqual(self.rows(departed), [("done", "not_sent_departed", True, False)])
        self.assertEqual(self.rows(none), [("done", "not_sent_departed", True, False)])
        self.assertEqual((len(self.texts(fake, departed)), len(self.texts(fake, none))), (0, 0))
        self.assertEqual(len(self.texts(fake, both)), 1)

    def test_F18_UNCONFIGURED_or_NOT_FICTIONAL_the_lane_touches_nothing(self):
        """F18 (the lane's half). With no session secret the lane says so and moves nothing; on a campus that is
        not fictional it says so and moves nothing; with no SMS seam the organ says so."""
        ep = number()
        self.member(ep)
        self.ask(ep)
        fake = self.fake()
        os.environ.pop("SPINE_SESSION_SECRET")
        try:
            out = self.beat(self.adapter(fake.port))
        finally:
            os.environ["SPINE_SESSION_SECRET"] = SECRET
        self.assertEqual(out["member_code"], {"unconfigured": "SPINE_SESSION_SECRET"})
        self._q("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", T1)
        try:
            out = self.beat(self.adapter(fake.port))
        finally:
            self._q("UPDATE spine.tenants SET synthetic = true WHERE tenant_id = %s", T1)
        self.assertEqual(out["member_code"], {"enclosure": "not_fictional"})
        self.assertEqual(worker.beat(self.conn, tenant_id=T1, adapter=None, now=wc.NOW)["member_code"],
                         {"unconfigured": "adapter (the SMS seam — no provider exists at T0)"})
        self.assertEqual((self.rows(ep), fake.rows()), ([("queued", None, False, False)], []))

    def test_F21_the_code_is_never_written_in_clear_by_the_lane(self):
        """F21 (the lane's half). The code the fake took is in no log line, no beat report, no column of any
        sign-in row and no staged event; neither is her number."""
        import logging
        ep = number()
        self.member(ep)
        self.ask(ep)
        fake = self.fake()
        [(since,)] = self._q("SELECT now()")
        with self.assertLogs(level=logging.DEBUG) as logs:
            logging.getLogger("packages.spine").debug("the scan reads this logger")
            out = self.beat(self.adapter(fake.port))
            worker._log_beat(out)
        code = self.code_in(self.texts(fake, ep)[0])
        rows = " ".join(str(r) for r in self._q("SELECT s::text FROM spine.member_sign_ins s WHERE tenant_id = %s",
                                                T1))
        events = " ".join(p for (p,) in self._q("SELECT payload::text FROM spine.event_staging WHERE tenant_id = %s "
                                                "AND created_at >= %s", T1, since))
        for name, text in (("log", "\n".join(logs.output)), ("report", json.dumps(out, default=str)),
                           ("rows", rows), ("events", events)):
            self.assertNotIn(code, text, f"the {name} carries the code")
            self.assertNotIn(ep.lstrip("+"), text, f"the {name} carries her number")


# ── the pages, verify and the session's opening (part c) ─────────────────────────────────────────────────────────
#: The brief's DRAFT lines (the founder's, proposed; ruling 69's mark) and the routine lines, as the brief words them.
DRAFTS = {
    "N-1": "If no code arrives within five minutes, you can ask a person instead.",
    "H-14": "That code did not work. Check it, or send a new code.",
    "H-15": "Too many codes were tried in this browser. Send a new code, or ask a person instead.",
    "D-NC": "This browser has no code waiting. Send a code from this browser, or ask a person instead.",
    "E-1": ("Codes can be sent only to a phone number for now. Enter your phone number, or ask a person "
            "instead."),
}
R_1 = "This is not a phone number this page can read. Enter all 10 digits, with the area code."
R_2 = "Enter the 8 digits of your code."
COOKIE = "libration_member_challenge"
SESSION = "libration_member_session"


def _e(text):
    import html
    return html.escape(text)


class Recording(psycopg.Cursor):
    """A cursor that keeps the text of every statement it runs (the module's connection seam, wrapped)."""

    log: list = []

    def execute(self, query, params=None, **kw):
        Recording.log.append(query if isinstance(query, str) else repr(query))
        return super().execute(query, params, **kw)


class TheDoor(_Door):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        _open(cls)

    # ── helpers: her browser ───────────────────────────────────────────────────────────────────────────────────
    def browser(self, https=False):
        return self.TestClient(self.app, base_url="https://testserver" if https else "http://testserver")

    def door(self, r, status=200):
        """Every `/m` page: its status, the page policy, the safety line first, the route to a named person
        (except the not-fictional 404), and every form posting to this origin's door."""
        from packages.spine import ride_back
        from packages.spine.api import ask_door
        self.assertEqual(r.status_code, status)
        self.assertIn("form-action 'self'", r.headers["content-security-policy"])
        self.assertEqual(r.headers["cache-control"], "no-store")
        first = re.search(r"<body[^>]*><p>(.*?)</p>", r.text).group(1)
        self.assertEqual(first, _e(ride_back.SAFETY))
        if status != 404:
            self.assertIn(f'<a href="/ask">{_e(ask_door.ASK_DRAFTS["N-5"])}</a>', r.text)
        for action in re.findall(r"<form[^>]*>", r.text):
            self.assertRegex(action, r"method=post action=\"/m/(code|verify)\"")
        return r.text

    def cookie(self, r, name=COOKIE):
        """The `Set-Cookie` header for `name` (either spelling), or None."""
        for value in r.headers.get_list("set-cookie"):
            if re.match(rf"(__Host-)?{name}=", value):
                return value
        return None

    def send(self, c, handle):
        return c.post("/m/code", data={"handle": handle})

    def verify(self, c, handle, code):
        return c.post("/m/verify", data={"handle": handle, "code": code})

    def coded(self, ep, c=None, fake=None, https=False):
        """Her browser asks for a code for `ep` and the beat texts it: `(browser, code, fake)`."""
        c = c or self.browser(https)
        self.door(c.get("/m/code"))
        self.door(self.send(c, ep))
        fake = fake or self.fake()
        before = len(self.texts(fake, ep))
        self.beat(self.adapter(fake.port))
        texts = self.texts(fake, ep)
        self.assertEqual(len(texts), before + 1, "the lane sent no new code")
        return c, self.code_in(texts[-1]), fake

    def sessions(self, ref=None):
        return self._q("SELECT member_ref, proof, ends_at - started_at, contact_id::text FROM spine.member_sign_ins "
                       "WHERE tenant_id = %s AND kind = 'session' AND (%s::text IS NULL OR member_ref = %s)",
                       T1, ref, ref)

    def count(self):
        return self._q("SELECT count(*) FROM spine.member_sign_ins WHERE tenant_id = %s", T1)[0][0]

    def tries(self, c, https=False):
        token = c.cookies.get(("__Host-" if https else "") + COOKIE)
        return self._q("SELECT sum(tries) FROM spine.member_sign_ins WHERE tenant_id = %s AND kind = 'code' "
                       "AND challenge_hash = sha256(%s::bytea)", T1, token.encode())[0][0]

    def recorded(self):
        """Patch the routes' connection seam so each statement's text is kept; returns the log."""
        from unittest import mock
        from packages.spine.api import member_code
        Recording.log = []
        self.enterContext(mock.patch.object(
            member_code, "_connect",
            lambda: psycopg.connect(os.environ["SPINE_DATABASE_URL"], autocommit=True, cursor_factory=Recording)))
        return Recording.log

    @staticmethod
    def wrong(code):
        return f"{(int(code) + 1) % 10 ** 8:08d}"

    # ── F1 · the road ──────────────────────────────────────────────────────────────────────────────────────────
    def test_his_seated_rows_are_HIS_byte_for_byte_and_row_10_is_only_reordered(self):
        """Rows 1-8 and 11-14 of ruling 325, read from `PRODUCT_RULINGS.md`'s table, are the module's constants;
        row 10's constant is his four sentences in the order 3, 4, 1, 2."""
        from packages.spine.api import member_code
        table = (pathlib.Path(__file__).resolve().parents[3] / "PRODUCT_RULINGS.md").read_text()
        rows = dict((n, (name, text)) for n, name, text in re.findall(
            r"^\| (\d+) \| packages/spine/api/member_code\.py (\w+) \| “(.*?)” \|", table, re.M))
        for n in ("1", "2", "3", "4", "5", "6", "7", "8", "11", "12", "13", "14"):
            name, text = rows[n]
            self.assertEqual(getattr(member_code, name), text, f"row {n}")
        self.assertEqual(rows["10"][1], SEATED_ROW_10)
        self.assertEqual(member_code.CODE_MESSAGE, ROW_10_REORDERED)
        self.assertEqual(member_code.DRAFTS, DRAFTS)
        self.assertEqual((member_code.R_1, member_code.R_2), (R_1, R_2))

    def test_F1_the_whole_road_from_her_form_to_a_stored_session(self):
        """F1 (T1). GET the form (rows 1-4) and a challenge cookie; POST her number (rows 5, 6 and N-1 under it,
        the verify form, row 14's last two sentences); the beat; the code from the fake's ledger; verify: rows 11
        and 12, a session cookie (HttpOnly, SameSite=Lax, Path=/, no Max-Age), the challenge cleared, and on the
        page no member ref, contact or number."""
        from packages.spine.api import ask_door, member_code as m
        ep = number()
        ref = self.member(ep)
        c = self.browser()
        page = self.door(c.get("/m/code"))
        for row in (m.FORM_TITLE, m.FORM_MESSAGE, m.HANDLE_LABEL, m.SEND_BUTTON):
            self.assertIn(_e(row), page)
        self.assertRegex(self.cookie(c.get("/m/code")) or "", r"^$")
        ack = self.door(self.send(c, ep))
        at = [ack.index(_e(s)) for s in (m.ACK_TITLE, m.ACK_MESSAGE, DRAFTS["N-1"], m.CODE_LABEL,
                                         m.VERIFY_BUTTON, ask_door.ROW_14)]
        self.assertEqual(at, sorted(at))
        self.assertIn('autocomplete="one-time-code" inputmode="numeric"', ack)
        fake = self.fake()
        self.beat(self.adapter(fake.port))
        code = self.code_in(self.texts(fake, ep)[0])
        r = self.verify(c, ep, code)
        page = self.door(r)
        self.assertIn(_e(m.FRESH_TITLE), page)
        self.assertIn(_e(m.FRESH_MESSAGE), page)
        for absent in (ref, ep, ep[2:], m.STALE_TITLE):
            self.assertNotIn(absent, page)
        session = self.cookie(r, SESSION)
        self.assertRegex(session, rf"^{SESSION}=[A-Za-z0-9_-]{{43}}; HttpOnly; Path=/; SameSite=lax$")
        self.assertRegex(self.cookie(r), rf"^{COOKIE}=\"?\"?; .*Max-Age=0")
        [(who, proof, span, contact)] = self.sessions(ref)
        self.assertEqual((who, proof, span), (ref, "code_sms", timedelta(hours=24)))
        self.assertEqual(self._q("SELECT contact_id::text FROM spine.member_contacts WHERE tenant_id = %s "
                                 "AND member_ref = %s AND superseded_at IS NULL", T1, ref), [(contact,)])

    def test_F20_the_cookies_under_HTTPS_are_Host_prefixed_and_Secure_and_under_HTTP_neither(self):
        """F20 (T-scheme)."""
        ep = number()
        self.member(ep)
        c = self.browser(https=True)
        minted = self.cookie(c.get("/m/code"))
        self.assertRegex(minted, rf"^__Host-{COOKIE}=[A-Za-z0-9_-]{{43}}; HttpOnly; Max-Age=1260; Path=/; "
                                 r"SameSite=strict; Secure$")
        c, code, _ = self.coded(ep, c=c)
        r = self.verify(c, ep, code)
        self.assertRegex(self.cookie(r, SESSION), rf"^__Host-{SESSION}=[A-Za-z0-9_-]{{43}}; HttpOnly; Path=/; "
                                                  r"SameSite=lax; Secure$")
        plain = self.cookie(self.browser().get("/m/code"))
        self.assertRegex(plain, rf"^{COOKIE}=[A-Za-z0-9_-]{{43}}; HttpOnly; Max-Age=1260; Path=/; SameSite=strict$")

    # ── F2, F3 · tries ─────────────────────────────────────────────────────────────────────────────────────────
    def test_F2_after_FIVE_wrong_tries_HER_browser_starts_over_and_its_new_code_works(self):
        """F2 (T5a). Five wrong codes: H-14 each. The sixth try, even her right code: H-15, the challenge cookie
        cleared, the send form. Her next "Send a code" in the same browser mints a fresh challenge; its code opens
        a session."""
        ep = number()
        ref = self.member(ep)
        c, code, fake = self.coded(ep)
        for _ in range(5):
            self.assertIn(_e(DRAFTS["H-14"]), self.door(self.verify(c, ep, self.wrong(code))))
        r = self.verify(c, ep, code)
        page = self.door(r)
        self.assertIn(_e(DRAFTS["H-15"]), page)
        self.assertIn('action="/m/code"', page)
        self.assertRegex(self.cookie(r), r"Max-Age=0")
        self.assertEqual(self.sessions(ref), [])
        c, code, _ = self.coded(ep, c=c, fake=fake)
        self.door(self.verify(c, ep, code))
        self.assertEqual(len(self.sessions(ref)), 1)

    def test_F3_a_STRANGER_burning_codes_on_her_number_never_locks_HER_out(self):
        """F3 (T5b). His browser asks for her number and tries fifty wrong codes: H-14 five times, H-15 once, then
        D-NC. Her browser then asks and signs in at once."""
        ep = number()
        ref = self.member(ep)
        his, code, fake = self.coded(ep)
        seen = [self.door(self.verify(his, ep, self.wrong(code))) for _ in range(50)]
        said = [next(k for k in ("H-14", "H-15", "D-NC") if _e(DRAFTS[k]) in p) for p in seen]
        self.assertEqual(said, ["H-14"] * 5 + ["H-15"] + ["D-NC"] * 44)
        hers, code, _ = self.coded(ep, fake=fake)
        self.door(self.verify(hers, ep, code))
        self.assertEqual(len(self.sessions(ref)), 1)

    # ── F4 · one answer ────────────────────────────────────────────────────────────────────────────────────────
    def test_F4_the_acknowledgement_is_ONE_answer_whatever_the_database_holds(self):
        """F4 (T3). On file, not on file, shared, held only by a departed member, STOPped, throttled: the same
        status, the same headers apart from the cookie's value, the same bytes apart from the echo, and the same
        statement texts in the same order. The door's module imports no wire adapter."""
        import ast
        cases = {"on file": number(), "not on file": number(), "shared": number(), "departed": number(),
                 "stopped": number(), "throttled": number()}
        self.member(cases["on file"])
        self.member(cases["shared"])
        self.member(cases["shared"])
        self.member(cases["departed"], membership="lapsed")
        self.member(cases["stopped"])
        self.text_in(cases["stopped"], "STOP")
        self.member(cases["throttled"])
        fake = self.fake()
        for _ in range(3):
            self.coded(cases["throttled"], fake=fake)
        log = self.recorded()
        seen = {}
        for name, ep in cases.items():
            c = self.browser()
            c.get("/m/code")
            del log[:]
            r = self.send(c, ep)
            self.door(r)
            headers = sorted((k, re.sub(rf"^{COOKIE}=[^;]*", "{C}", v)) for k, v in r.headers.multi_items())
            seen[name] = (r.status_code, headers, r.text.replace(_e(ep), "{H}"), list(log))
        first = seen["on file"]
        self.assertEqual(len(first[3]), 4, first[3])
        for name, got in seen.items():
            with self.subTest(case=name):
                self.assertEqual(got, first)
        tree = ast.parse((pathlib.Path(__file__).resolve().parents[1] / "api" / "member_code.py").read_text())
        imported = {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)} | {
            a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        self.assertEqual([m for m in imported if m and ".notify" in m], [])

    # ── F8 · a late send ───────────────────────────────────────────────────────────────────────────────────────
    def test_F8_a_LATE_send_still_has_its_ten_minutes_in_her_browser(self):
        """F8 (T17). A request sent eight minutes after it was made: the body says ten minutes, the challenge's
        Max-Age outlasts any expiry the lane can write, and the code verifies nine minutes after its send. Then a
        code, nine minutes, a second code: both verify, each within its own ten minutes."""
        from packages.spine import member_sign_in as ms
        ep = number()
        ref = self.member(ep)
        c = self.browser()
        c.get("/m/code")
        r = self.send(c, ep)
        self.assertIn(f"Max-Age={ms.CHALLENGE_SECONDS}", self.cookie(r))
        self.assertGreater(ms.CHALLENGE_SECONDS, (ms.STALE_MINUTES + ms.CODE_MINUTES) * 60)
        self.earlier(ep, 8, "requested_at")
        fake = self.fake()
        self.beat(self.adapter(fake.port))
        [body] = self.texts(fake, ep)
        self.assertIn("It expires in 10 minutes.", body)
        self.earlier(ep, 9, "requested_at", "sent_at", "expires_at")
        self.door(self.verify(c, ep, self.code_in(body)))
        self.assertEqual(len(self.sessions(ref)), 1)
        other = number()
        ref2 = self.member(other)
        c, first, _ = self.coded(other, fake=fake)
        token = c.cookies.get(COOKIE)
        self.earlier(other, 9, "requested_at", "sent_at", "expires_at")
        self.door(self.send(c, other))
        self.beat(self.adapter(fake.port))
        second = self.code_in(self.texts(fake, other)[-1])
        self.assertIn(_e("You are signed in"), self.door(self.verify(c, other, first)))
        c.cookies.set(COOKIE, token)
        self.assertIn(_e("You are signed in"), self.door(self.verify(c, other, second)))
        self.assertEqual(len(self.sessions(ref2)), 2)

    # ── F9 · a double tap, a double press, a return ────────────────────────────────────────────────────────────
    def test_F9_a_DOUBLE_TAP_queues_one_row_and_sends_one_text(self):
        """F9 (T-tap, T-return). GET once, POST twice: one queued row, one text, and that code opens a session.
        A GET with a live challenge cookie shows the code field and writes nothing."""
        ep = number()
        ref = self.member(ep)
        c = self.browser()
        c.get("/m/code")
        self.door(self.send(c, ep))
        self.door(self.send(c, ep))
        self.assertEqual(len(self.rows(ep)), 1)
        before = self.count()
        page = self.door(c.get("/m/code"))
        self.assertIn('name=code autocomplete="one-time-code"', page)
        self.assertEqual(self.count(), before)
        fake = self.fake()
        self.beat(self.adapter(fake.port))
        [body] = self.texts(fake, ep)
        self.door(self.verify(c, ep, self.code_in(body)))
        self.assertEqual(len(self.sessions(ref)), 1)

    def test_F9_two_VERIFIES_racing_open_ONE_session_and_both_pages_say_signed_in(self):
        """F9 (T4). The test holds her code row's lock; two verifies of her code start and wait on it; released,
        exactly one session row exists, one response carries the session cookie, and the other is the signed-in
        page with no session cookie."""
        import threading
        ep = number()
        ref = self.member(ep)
        c, code, _ = self.coded(ep)
        token = c.cookies.get(COOKIE)
        holder = psycopg.connect(db_util.DSN)
        self.addCleanup(holder.close)
        holder.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        holder.execute("SELECT 1 FROM spine.member_sign_ins WHERE tenant_id = %s AND challenge_hash = "
                       "sha256(%s::bytea) FOR UPDATE", (T1, token.encode()))
        answers = []

        def press():
            b = self.browser()
            b.cookies.set(COOKIE, token)
            answers.append(self.verify(b, ep, code))
        presses = [threading.Thread(target=press) for _ in range(2)]
        for p in presses:
            p.start()
        import time
        deadline = time.monotonic() + 30
        while self._q("SELECT count(*) FROM pg_stat_activity WHERE wait_event_type = 'Lock' "
                      "AND query ILIKE '%%member_sign_ins%%FOR UPDATE%%'")[0][0] < 2:
            self.assertLess(time.monotonic(), deadline, "the two verifies never waited on her code row")
            self.assertTrue(all(p.is_alive() for p in presses), "a verify finished without taking the row lock")
            time.sleep(0.02)
        holder.commit()
        for p in presses:
            p.join(60)
        self.assertEqual(len(self.sessions(ref)), 1)
        self.assertEqual(sorted(self.cookie(a, SESSION) is None for a in answers), [False, True])
        for a in answers:
            self.assertIn(_e("You are signed in"), self.door(a))

    # ── F10, F11 · what she types ──────────────────────────────────────────────────────────────────────────────
    def test_F10_a_PASTED_code_is_read_and_a_short_one_counts_no_try(self):
        """F10 (T-paste). Her code with its trailing period, with a space inside, and with a newline: each opens a
        session. "1234": R-2, and her challenge's tries are unchanged."""
        for shape in ("{}.", "{} ", "{}\n"):
            ep = number()
            ref = self.member(ep)
            c, code, _ = self.coded(ep)
            typed = shape.format(code[:4] + " " + code[4:]) if shape == "{} " else shape.format(code)
            self.door(self.verify(c, ep, typed))
            self.assertEqual(len(self.sessions(ref)), 1, repr(shape))
        ep = number()
        self.member(ep)
        c, code, _ = self.coded(ep)
        page = self.door(self.verify(c, ep, "1234"), status=422)
        self.assertIn(_e(R_2), page)
        self.assertEqual(self.tries(c), 0)

    def test_F11_an_EMAIL_or_an_UNREADABLE_entry_is_told_so_and_nothing_is_written(self):
        """F11 (T-email, T-unreadable, and F20's markup). An email address: E-1, her handle kept, never the
        acknowledgement. Too few digits, empty, too long, bytes that are not text, or markup: 422, R-1, her text
        kept and inert. No row is written."""
        from packages.spine.api import member_code as m
        before = self.count()
        c = self.browser()
        c.get("/m/code")
        page = self.door(self.send(c, " Member@Example.edu "))
        self.assertIn(_e(DRAFTS["E-1"]), page)
        self.assertIn('value=" Member@Example.edu "', page)
        self.assertNotIn(_e(m.ACK_MESSAGE), page)
        for typed in ("555", "", "9" * 255, "<b>bold</b>"):
            page = self.door(self.send(c, typed), status=422)
            self.assertIn(_e(R_1), page)
            self.assertIn(f'value="{_e(typed)}"', page)
            self.assertNotIn("<b>bold</b>", page)
        r = c.post("/m/code", content=b"handle=%FF%FE", headers={"Content-Type": "application/x-www-form-urlencoded"})
        self.assertIn(_e(R_1), self.door(r, status=422))
        self.assertEqual(self.count(), before)

    # ── F12 · the seat ─────────────────────────────────────────────────────────────────────────────────────────
    def test_F12_only_ONE_CURRENT_CAMPUS_GIVEN_holder_opens_a_session(self):
        """F12 (T9 a, c, d, e, f, g). Two current holders: rows 13-14, no session. One departed and one current:
        a session for the current one. Her newest `sis.` row names another number: rows 13-14. Her membership
        lapses between the send and her code (the mirror's correction): rows 13-14. STOP then START: opens. An
        unchanged `sis.` row mirrored 400 days ago: opens. Residence closed, registration live: opens."""
        from packages.spine.api import member_code as m
        stale = (_e(m.STALE_TITLE), _e(m.STALE_MESSAGE))

        def signed(ep):
            c, code, _ = self.coded(ep)
            r = self.verify(c, ep, code)
            self.assertRegex(self.cookie(r), r"Max-Age=0")
            return self.door(r), self.cookie(r, SESSION)
        two = number()
        a, b = self.member(two), self.member(two)
        page, cookie = signed(two)
        self.assertTrue(all(s in page for s in stale) and cookie is None)
        self.assertEqual(self.sessions(a) + self.sessions(b), [])
        mixed = number()
        self.member(mixed, membership="lapsed")
        current = self.member(mixed)
        signed(mixed)
        self.assertEqual([s[0] for s in self.sessions(current)], [current])
        moved = number()
        who = self.member(number(), mirrored="1 day")
        self._q("UPDATE spine.member_contacts SET superseded_at = now() WHERE tenant_id = %s AND member_ref = %s",
                T1, who)
        self._q("INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, source, as_of, "
                "mirrored_at) VALUES (%s, %s, 'sms', %s, 'console.manual', now(), now())", T1, who, moved)
        page, cookie = signed(moved)
        self.assertTrue(all(s in page for s in stale) and cookie is None)
        self.assertEqual(self.sessions(who), [])
        lapsing = number()
        gone = self.member(lapsing)
        c, code, _ = self.coded(lapsing)
        self._q("UPDATE spine.memberships SET superseded_at = now() WHERE tenant_id = %s AND member_ref = %s", T1,
                gone)
        self._q("INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, valid_from, valid_to, "
                "source, as_of) VALUES (%s, %s, 'space-door', 'residence', now() - interval '30 days', "
                "now() - interval '1 minute', 'sis.housing', now() - interval '1 minute')", T1, gone)
        r = self.verify(c, lapsing, code)
        self.assertTrue(all(s in self.door(r) for s in stale) and self.cookie(r, SESSION) is None)
        self.assertEqual(self.sessions(gone), [])
        for name, ep, ref in (("stop-start", None, None), ("400 days", None, None), ("registration", None, None)):
            ep = number()
            if name == "stop-start":
                ref = self.member(ep)
                self.text_in(ep, "STOP")
                self.text_in(ep, "START")
            elif name == "400 days":
                ref = self.member(ep, mirrored="400 days")
            else:
                ref = self.member(ep, membership="lapsed", relation="residence")
                self._q("INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, valid_from, "
                        "source, as_of) VALUES (%s, %s, 'course-door', 'registration', now() - interval '9 days', "
                        "'sis.registrar', now() - interval '1 hour')", T1, ref)
            with self.subTest(case=name):
                page, cookie = signed(ep)
                self.assertIsNotNone(cookie)
                self.assertEqual([s[0] for s in self.sessions(ref)], [ref])

    # ── F13, F14, F16 · the wire's fates and the clock ─────────────────────────────────────────────────────────
    def test_F13_F14_an_AMBIGUOUS_or_CRASHED_send_still_verifies_and_F16_an_EXPIRED_code_does_not(self):
        """F13: a 5xx after the bytes left is `ambiguous`, and the code verifies. F14: a crash after the commit
        leaves the row `sending`, and its code verifies before expiry. F16 (T2): an expired code is H-14."""
        amb = number()
        ref = self.member(amb)
        c = self.browser()
        c.get("/m/code")
        self.send(c, amb)
        fake = self.fake({amb: {"fate": "server_error"}})
        self.beat(self.adapter(fake.port))
        self.assertEqual(self.rows(amb)[0][:2], ("done", "ambiguous"))
        self.door(self.verify(c, amb, self.code_in(self.texts(fake, amb)[0])))
        self.assertEqual(len(self.sessions(ref)), 1)
        crashed = number()
        ref = self.member(crashed)
        c = self.browser()
        c.get("/m/code")
        self.send(c, crashed)
        crash = Crashes()
        worker.beat(self.conn, tenant_id=T1, adapter=crash, now=wc.NOW)
        self.door(self.verify(c, crashed, self.code_in(crash.bodies[0])))
        self.assertEqual(len(self.sessions(ref)), 1)
        late = number()
        ref = self.member(late)
        c, code, _ = self.coded(late)
        self.earlier(late, 11, "requested_at", "sent_at", "expires_at")
        self.assertIn(_e(DRAFTS["H-14"]), self.door(self.verify(c, late, code)))
        self.assertEqual(self.sessions(ref), [])

    # ── F17 · refusals ─────────────────────────────────────────────────────────────────────────────────────────
    def test_F17_every_REFUSAL_reads_alike_and_runs_alike_and_no_cookie_is_DNC(self):
        """F17 (T-refuse). A wrong code, an expired code, another browser's code for the same number, a stranger's
        handle, and another member's handle: identical H-14 bytes apart from the echo, and the same statement texts in the same order.
        With no challenge cookie: D-NC, never H-14."""
        eps = [number() for _ in range(6)]
        for ep in eps:
            self.member(ep)
        fake = self.fake()
        coded = [self.coded(ep, fake=fake)[:2] for ep in eps[:5]]
        _other, theirs = self.coded(eps[2], fake=fake)[:2]
        self.earlier(eps[1], 11, "requested_at", "sent_at", "expires_at")
        stranger = number()
        cases = {"wrong": (coded[0][0], eps[0], self.wrong(coded[0][1])),
                 "expired": (coded[1][0], eps[1], coded[1][1]),
                 "another browser's": (coded[2][0], eps[2], theirs),
                 "a stranger's handle": (coded[4][0], stranger, coded[4][1]),
                 "another member's handle": (coded[3][0], eps[5], coded[3][1])}
        log = self.recorded()
        seen = {}
        for name, (c, handle, code) in cases.items():
            del log[:]
            r = self.verify(c, handle, code)
            self.door(r)
            seen[name] = (r.status_code, sorted(r.headers.multi_items()), r.text.replace(_e(handle), "{H}"),
                          list(log))
        first = seen["wrong"]
        self.assertIn(_e(DRAFTS["H-14"]), first[2])
        for name, got in seen.items():
            with self.subTest(case=name):
                self.assertEqual(got, first)
        page = self.door(self.verify(self.browser(), eps[0], coded[0][1]))
        self.assertIn(_e(DRAFTS["D-NC"]), page)
        self.assertNotIn(_e(DRAFTS["H-14"]), page)

    # ── F18 · unconfigured, broken, not fictional ──────────────────────────────────────────────────────────────
    def test_F18_UNCONFIGURED_BROKEN_or_NOT_FICTIONAL_every_route_answers_and_writes_nothing(self):
        """F18 (T14). No session secret: 503 on every `/m` route, with the unavailable line and row 14's last two
        sentences. A database that fails at the request: the same 503. A campus that is not fictional: 404 with
        the safety line alone. No row is written."""
        from unittest import mock
        from packages.spine.api import ask_door, member_code, receipt_door
        ep = number()
        self.member(ep)
        before = self.count()

        def every(status):
            c = self.browser()
            c.cookies.set(COOKIE, "A" * 43)
            return [self.door(r, status=status) for r in (
                c.get("/m/code"), self.send(c, ep), self.verify(c, ep, "12345678"))]
        os.environ["SPINE_SESSION_SECRET"] = ""
        try:
            pages = every(503)
        finally:
            os.environ["SPINE_SESSION_SECRET"] = SECRET
        for page in pages:
            self.assertIn(_e(receipt_door.UNAVAILABLE), page)
            self.assertIn(_e(ask_door.ROW_14), page)

        def broken():
            raise psycopg.OperationalError("the database is down")
        with mock.patch.object(member_code, "_connect", broken):
            every(503)
        self._q("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", T1)
        try:
            pages = every(404)
        finally:
            self._q("UPDATE spine.tenants SET synthetic = true WHERE tenant_id = %s", T1)
        for page in pages:
            self.assertNotIn("/ask", page)
            self.assertNotIn("DRAFT — not seated", page)
        self.assertEqual(self.count(), before)

    # ── F19 · a named person from every page ───────────────────────────────────────────────────────────────────
    def test_F19_every_state_carries_the_link_to_a_named_person_and_it_opens_the_ask_form(self):
        """F19 (T-ask). The form, the acknowledgement, E-1, R-1, R-2, H-14, H-15, D-NC, FRESH, not FRESH and the
        503 each carry the `/ask` link (`door()` asserts it on every page here); the link opens `/ask`'s form."""
        from packages.spine.api import ask_door
        ep, shared = number(), number()
        self.member(ep)
        self.member(shared)
        self.member(shared)
        c, code, fake = self.coded(ep)
        states = [self.door(self.browser().get("/m/code")), self.door(self.send(self.browser(), "a@example.edu")),
                  self.door(self.send(self.browser(), "12"), status=422),
                  self.door(self.verify(c, ep, "12"), status=422)]
        states += [self.door(self.verify(c, ep, self.wrong(code))) for _ in range(5)]
        states += [self.door(self.verify(c, ep, code)), self.door(self.verify(c, ep, code))]
        c, code, _ = self.coded(ep, fake=fake)
        states.append(self.door(self.verify(c, ep, code)))
        c, code, _ = self.coded(shared, fake=fake)
        states.append(self.door(self.verify(c, shared, code)))
        os.environ["SPINE_SESSION_SECRET"] = ""
        try:
            states.append(self.door(self.browser().get("/m/code"), status=503))
        finally:
            os.environ["SPINE_SESSION_SECRET"] = SECRET
        self.assertEqual(len(states), 14)
        r = self.browser().get("/ask")
        self.assertEqual(r.status_code, 200)
        self.assertIn(_e(ask_door.ASK_DRAFTS["N-7"]), r.text)

    # ── F21 · no secret at rest ────────────────────────────────────────────────────────────────────────────────
    def test_F21_no_code_number_or_token_is_kept_in_clear(self):
        """F21 (T13). The whole road, logged at DEBUG: no log line and no column of any sign-in row carries the
        eight digits, her number, the challenge token or the session token."""
        import logging
        ep = number()
        self.member(ep)
        with self.assertLogs(level=logging.DEBUG) as logs:
            logging.getLogger("packages.spine").debug("the scan reads this logger")
            c, code, _ = self.coded(ep)
            challenge = c.cookies.get(COOKIE)
            r = self.verify(c, ep, code)
        session = re.match(rf"{SESSION}=([^;]+)", self.cookie(r, SESSION)).group(1)
        rows = " ".join(t for (t,) in self._q("SELECT s::text FROM spine.member_sign_ins s WHERE tenant_id = %s",
                                              T1))
        for name, text in (("log", "\n".join(logs.output)), ("rows", rows)):
            for needle in (code, ep.lstrip("+"), challenge, session):
                self.assertNotIn(needle, text, f"the {name} carries a secret")


if __name__ == "__main__":
    unittest.main()
