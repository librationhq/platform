"""#504 slice 1.1: the member's code door, witnessed through its public entries.

A member who has lost her receipt asks for a code at `/m/code`; the worker's beat texts it to her number after every
notice and page it owes; typed in the same browser within its ten minutes, the code opens a stored session only when
exactly one current member holds that number, the campus's own records last gave it to her, and her membership is
live (the founder's decision of 26 November 2026 on #504). Anyone else is sent to a named person at `/ask`.

Each witness names a failure of the brief's table (F1 to F22) and was red before the code that greens it. This
first part holds the record and the lane: a request is queued through the lane's one entry for it
(`member_sign_in.request`, which the `/m/code` route calls in the second part), and the acts are `worker.beat` with
the product's `TwilioShapedSms` against the provider fake in its own process, the fake's ledger read afterwards, and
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
    """The wired campus (the fake provider in its own process, the on-call roster, a graph release) and fixture
    members built per test. No tests of its own."""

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


if __name__ == "__main__":
    unittest.main()
