"""#946 (life safety): when the texting provider is down, ONE FINDING PER ROUND bounds the on-call's page tries.

The founder's answer R4 A of 2 December 2026, "A: Bound per round", with the addition he kept: "a definite refusal
for one recipient is a 'no' and does not stop the round's other pages". A page try that spends at least a quarter
second inside the provider and gets neither a yes nor a no stops further page tries until the next beat, and a stop
is heard before each page.

Failure modes named before the code (each has its witness below):
  F1  an instant failure trips, or a slow yes trips;
  F2  a slow definite refusal for one recipient trips; or a slow timeout, throttle, server error, unclear answer or
      undeclared refusal does not;
  F3  the bound is off on either side (just under a quarter second trips, or a quarter second does not);
  F4  database time counts: a page row another session holds is waited on, and that wait is taken for the wire's;
  F5  a refusal at the open loses its declaration through page delivery's `_Refused` stand-in;
  F6  a loop, or the beat's second call of page delivery, ignores the judgment;
  F7  the judgment outlives the beat, or crosses to another campus beaten by the same process;
  F8  a judgment per pass is built (his rejected C);
  F9  the started worker, which hands in no budget, is unbounded;
  F10 a fault in making the judgment ends the beat;
  F11 a stop set inside a wire call opens another page, or half-writes an intent;
  F12 an untried page gets a row;
  F13 two workers send one try twice;
  F14 (the declaration's own module, `test_sms_refusal_for_one_recipient`) an adapter exception changes class,
      text or chain;
  F15 a try's open and send are not added together, so a slow try split across them never trips.

Every act is a public entry: `worker.beat`, on the application's runtime role (`spine_app`, through a login that
is a member of it), with the send budget's VIRTUAL clock handed in (`send_budget`, the one seam that carries a clock
into the beat). Each wire seam moves that clock only by the time it states, so what a witness measures is the
product's rule, never this machine's speed. The fixtures (pages from the product's own sweeps, an earlier delivery
pass, a backup's deadline moved as the owner) are written as the database owner. Expected columns are written by
hand, never computed by the product's own predicate.

Fictional data only: on-call numbers under area code 617 and `555 01xx`, residents under 415.
"""
import functools
import os
import pathlib
import sys
import threading
import time
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import page_delivery, worker  # noqa: E402
from packages.spine.notify import provider, twilio_shape  # noqa: E402
from packages.spine.notify.budget import SEND_BUDGET_SECONDS, SendBudget  # noqa: E402
from packages.spine.notify.freeze import send_frozen, set_freeze  # noqa: E402
from packages.spine.notify.provider import (  # noqa: E402
    SendAmbiguous, SendNotAttempted, SendRefused)
from packages.spine.notify import wire_transport as transport  # noqa: E402
from packages.spine.notify.twilio_shape import TwilioShapedSms  # noqa: E402
from packages.spine.paging import acknowledge_page, sweep_pages  # noqa: E402
from packages.spine.escalation import sweep_stale  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402
from packages.spine.tests import sms_provider_fake as fake_module  # noqa: E402
from packages.spine.tests.sms_provider_fake import FakeProvider  # noqa: E402
from packages.spine.tests.test_sms_refusal_for_one_recipient import (  # noqa: E402
    FAKE_CODES, _StubbedSms)

T1 = wc.T1
T2 = "00000000-0000-4000-8000-000000000946"          # synthetic, minted here
EP_ONCALL, EP_BACKUP, EP_T2 = wc.EP_ONCALL, "+16175550143", "+16175550144"
BACKUP_SEAT, T2_SEAT = "round-backup", "round-elsewhere-oncall"
ONCALL_ENDPOINTS = (EP_ONCALL, EP_BACKUP, EP_T2)
#: A quarter second, by hand (his words), and just under it.
QUARTER, UNDER = 0.25, 0.249
APP_LOGIN, APP_PASSWORD = "page_round_946_login", "page-round-946-fictional"
#: THE REAL ADAPTER'S OWN DEADLINES, by what each test needs from the wire (issue 1563). The judgment is timed on
#: the virtual clock, never on these: they only decide whether the provider's answer is read before the adapter
#: gives up, so none of them may be one a loaded runner can reach.
#: FLOOR: both at the adapter's floor, the round's bound. Built only where no socket is opened (the stubbed
#: connection; the adapter's own wall), so the runner's speed never reaches it.
FLOOR = {"connect_seconds": QUARTER, "total_seconds": QUARTER}
#: ANSWERED: a try that must read the provider's answer (a loopback answer takes milliseconds): ten seconds.
ANSWERED = {"connect_seconds": 5.0, "total_seconds": 10.0}
NOT_REACHED = "not attempted: the provider could not be reached"
EMPTY = {"sent": 0, "accepted": 0, "refused": 0, "unknown": 0, "escalated": 0, "manual": 0, "failed": {}}


class VirtualClock:
    """The send budget's clock: it moves only when a wire says a call took time."""

    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def _page_of(body):
    """The page's id, from the page's own text: "... (ref <page id>) ..."."""
    return body.rsplit("(ref ", 1)[1].split(")", 1)[0] if "(ref " in body else None


def _declared(text):
    exc = SendRefused(text)
    exc.for_one_recipient = True   # as an adapter that classifies the answer declares it
    return exc


#: What the SCRIPTED first page try of a beat does: label -> (where its time is spent, what it does). The time is
#: spent at the open ("open"), or half at the open and half at the send ("send").
OUTCOMES = {
    "SendNotAttempted at the open": ("open", lambda: SendNotAttempted(NOT_REACHED)),
    "SendRefused at the open": ("open", lambda: SendRefused("refused at the open")),
    "SendRefused for one recipient at the open": ("open", lambda: _declared("refused at the open")),
    "SendAmbiguous at the open": ("open", lambda: SendAmbiguous("ambiguous at the open")),
    "another exception at the open": ("open", lambda: ValueError("a fault of the seam")),
    "SendNotAttempted at the send": ("send", lambda: SendNotAttempted(NOT_REACHED)),
    "SendRefused at the send": ("send", lambda: SendRefused("refused at the send")),
    "SendRefused for one recipient at the send": ("send", lambda: _declared("refused at the send")),
    "SendAmbiguous at the send": ("send", lambda: SendAmbiguous("ambiguous at the send")),
    "another exception at the send": ("send", lambda: ValueError("a fault of the seam")),
    "a ref": ("send", None),
    "closed unwritten: answered": ("closed", "answered"),
    "closed unwritten: frozen": ("closed", "frozen"),
    "closed unwritten: another worker's try": ("closed", "other"),
}

#: BY HAND: does the scripted try trip the judgment when it takes a quarter second? (Just under, none does.)
TRIPS_AT_A_QUARTER = {
    "SendNotAttempted at the open": True,
    "SendRefused at the open": True,
    "SendRefused for one recipient at the open": False,
    "SendAmbiguous at the open": False,
    "another exception at the open": False,
    "SendNotAttempted at the send": True,
    "SendRefused at the send": True,
    "SendRefused for one recipient at the send": False,
    "SendAmbiguous at the send": True,
    "another exception at the send": False,
    "a ref": False,
    "closed unwritten: answered": True,
    "closed unwritten: frozen": True,
    "closed unwritten: another worker's try": True,
}

#: BY HAND: the beat's story, pass by pass ("|" between the two calls of page delivery). S is the page whose try is
#: scripted, N the page owed a primary first try after it. Each word is one page's turn: `acc`, `refused`,
#: `unknown` (a try written and settled so); `na` (opened, not attempted: no row); `err` (the wire raised another
#: exception at the open: no row, the pass ends); `crash` (raised at the send: the intent stays `submitting`, the
#: pass ends); `closed` (opened, closed unwritten: no row of its own); `held` (opened, a freeze read: no row);
#: `skip` (the judgment closed: NOT opened, no row, counted `not_attempted`). Every turn after S is answered at
#: once with an id. A kind named in a dict differs; "*" is every other kind.
STORY_UNTRIPPED = {
    "SendNotAttempted at the open": "S:na N:acc | S:acc",
    "SendRefused at the open": "S:refused N:acc |",
    "SendRefused for one recipient at the open": "S:refused N:acc |",
    "SendAmbiguous at the open": "S:err | S:acc N:acc",
    "another exception at the open": "S:err | S:acc N:acc",
    "SendNotAttempted at the send": {"try2": "S:unknown N:acc |", "*": "S:unknown N:acc | S:acc"},
    "SendRefused at the send": "S:refused N:acc |",
    "SendRefused for one recipient at the send": "S:refused N:acc |",
    "SendAmbiguous at the send": {"try2": "S:unknown N:acc |", "*": "S:unknown N:acc | S:acc"},
    "another exception at the send": "S:crash | N:acc",
    "a ref": "S:acc N:acc |",
    "closed unwritten: answered": "S:closed N:acc |",
    "closed unwritten: frozen": "S:held N:held | S:held N:held",
    "closed unwritten: another worker's try": "S:closed N:acc |",
}
STORY_TRIPPED = {
    "SendNotAttempted at the open": "S:na N:skip | S:skip N:skip",
    "SendRefused at the open": "S:refused N:skip | N:skip",
    "SendNotAttempted at the send": {"try2": "S:unknown N:skip | N:skip", "*": "S:unknown N:skip | S:skip N:skip"},
    "SendRefused at the send": "S:refused N:skip | N:skip",
    "SendAmbiguous at the send": {"try2": "S:unknown N:skip | N:skip", "*": "S:unknown N:skip | S:skip N:skip"},
    "closed unwritten: answered": "S:closed N:skip | N:skip",
    "closed unwritten: frozen": "S:held N:skip | S:skip N:skip",
    "closed unwritten: another worker's try": "S:closed N:skip | N:skip",
}
#: BY HAND: the organ's error when a turn raises (`page_delivery._attempt` and `_attempt_open`'s one sentence).
ERRORS = {
    "SendAmbiguous at the open": "RuntimeError: the wire raised SendAmbiguous",
    "another exception at the open": "RuntimeError: the wire raised ValueError",
    "another exception at the send": "RuntimeError: the wire raised ValueError",
}
#: The kinds of page try: (slot, try number) of S's scripted try.
KINDS = {"try2": ("primary", 2), "backup": ("backup", 1), "primary": ("primary", 1)}


class _Open:
    def __init__(self, wire, page, seconds, raises):
        self.wire, self.page, self.seconds, self.raises = wire, page, seconds, raises

    def send(self):
        self.wire.clock.t += self.seconds
        self.wire.sends.append(self.page)
        if self.raises is not None:
            raise self.raises()
        return "SM" + uuid.uuid4().hex

    def close(self):
        pass


class Scripted:
    """A two-phase SMS seam (`provider.opened`'s shape). The beat's first on-call page tries do what their scripts
    say, in order, on the virtual clock (one script, or a list); every other try is answered at once with an id.
    Records every open."""

    wire = "fake"

    def __init__(self, clock, script=None, act=None):
        self.clock, self.act = clock, act
        self.scripts = list(script) if isinstance(script, list) else ([] if script is None else [script])
        self.opens, self.sends = [], []

    def open_send(self, *, endpoint, body, client_ref):
        page = _page_of(body)
        self.opens.append((page, endpoint, self.clock.t))
        script = None
        if endpoint in ONCALL_ENDPOINTS and self.scripts:
            script = self.scripts.pop(0)
        if script is None:
            return _Open(self, page, 0.0, None)
        label, seconds = script
        where, what = OUTCOMES[label]
        if where == "open":
            self.clock.t += seconds
            raise what()
        if where == "closed":
            self.clock.t += seconds
            self.act(what, page, client_ref, endpoint)
            return _Open(self, page, 0.0, None)
        self.clock.t += seconds / 2
        return _Open(self, page, seconds / 2, what)


class Slowed:
    """The real adapter, its first on-call page try stated to take `seconds` on the virtual clock (at the open);
    every call as the adapter makes it. Records every open and every outcome."""

    wire = "fake"

    def __init__(self, adapter, clock, seconds, endpoints=ONCALL_ENDPOINTS):
        self.adapter, self.clock, self.seconds, self.endpoints = adapter, clock, seconds, endpoints
        self.opens = []

    def open_send(self, *, endpoint, body, client_ref):
        page = _page_of(body)
        self.opens.append((page, endpoint, self.clock.t))
        if endpoint in self.endpoints and self.seconds is not None:
            self.clock.t += self.seconds
            self.seconds = None
        return self.adapter.open_send(endpoint=endpoint, body=body, client_ref=client_ref)


class _GivesUp(TwilioShapedSms):
    """The adapter whose deadline passes the moment the provider has the request and has decided to stall it: the
    request is written on the real connection, the fake's ledger is read until it says so, and the transport's own
    "no answer" is raised. No real deadline is waited out here; that a stalled socket ends as this same
    `Unknown(DEADLINE)` is `test_sms_adapter.py`'s
    `test_a_STALL_before_any_byte_is_ambiguous_inside_the_total_deadline`."""

    def __init__(self, fake, **kw):
        super().__init__(**kw)
        self._fake = fake

    def _connect(self):
        real, fake = super()._connect(), self._fake

        class _Stalled:
            def exchange(self, request):
                before = stalled()
                real._sock.sendall(request)
                hang = time.monotonic() + 60
                while stalled() == before:
                    if time.monotonic() > hang:
                        raise AssertionError("fixture: the provider never stalled the request")
                    time.sleep(0.01)
                raise transport.Unknown(transport.DEADLINE)

            def close(self):
                real.close()

        def stalled():
            return sum(r["decision"] == "stalled" for r in fake.rows())
        return _Stalled()


class Silent:
    """The real adapter on a provider that accepts the connection and never answers: every send is stated to
    take the product's whole-call deadline (`twilio_shape.SMS_TOTAL_SECONDS`) on the virtual clock."""

    wire = "fake"

    def __init__(self, adapter, clock):
        self.adapter, self.clock, self.opens = adapter, clock, []

    def open_send(self, *, endpoint, body, client_ref):
        self.opens.append((endpoint, self.clock.t))
        inner = self.adapter.open_send(endpoint=endpoint, body=body, client_ref=client_ref)
        clock = self.clock

        class _SilentOpen:
            def send(self):
                try:
                    return inner.send()
                finally:
                    clock.t += twilio_shape.SMS_TOTAL_SECONDS

            def close(self):
                inner.close()
        return _SilentOpen()


class BlackHole:
    """A two-phase seam whose connect never completes: each open waits out the product's connect deadline on the
    virtual clock and writes nothing."""

    wire = "fake"

    def __init__(self, clock, endpoints=ONCALL_ENDPOINTS):
        self.clock, self.endpoints, self.opens = clock, endpoints, []

    def open_send(self, *, endpoint, body, client_ref):
        self.opens.append((endpoint, self.clock.t))
        if endpoint in self.endpoints:
            self.clock.t += twilio_shape.SMS_CONNECT_SECONDS
            raise SendNotAttempted(NOT_REACHED)
        return _Open(self, _page_of(body), 0.0, None)

    sends = []


class Instant:
    """A fixture wire with only `send` (the whole call at the send): an id, or an unknown outcome."""

    wire = "fake"

    def __init__(self, ambiguous=False):
        self.ambiguous = ambiguous

    def send(self, *, endpoint, body, client_ref):
        if self.ambiguous:
            raise SendAmbiguous("fixture: an unknown outcome")
        return "SM" + uuid.uuid4().hex


class Never:
    wire = "fake"

    def send(self, *, endpoint, body, client_ref):
        raise AssertionError("the drain pass sent a page")


def _breach_page(conn, tenant):
    """One page from the product's own sweeps on `tenant` (`wired_campus.breach_page`'s, for any campus)."""
    with conn.cursor() as cur:
        cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'received') RETURNING card_id", (tenant,))
        card = str(cur.fetchone()[0])
        cur.execute("UPDATE spine.cards SET created_at = now() - interval '300 minutes' "
                    "WHERE tenant_id = %s AND card_id = %s", (tenant, card))
    sweep_stale(conn, tenant_id=tenant)
    sweep_pages(conn, tenant_id=tenant, window_at=wc.AFTER_HOURS)
    with conn.cursor() as cur:
        cur.execute(
            "SELECT p.page_id::text FROM spine.pages p JOIN spine.escalation_tasks t "
            "ON t.tenant_id = p.tenant_id AND t.task_id = p.subject_id "
            "WHERE p.tenant_id = %s AND t.tenant_id = %s AND t.card_id = %s", (tenant, tenant, card))
        return cur.fetchone()[0]


#: The counts that add up over a beat's two passes; every other key is the later pass's (by hand: the beat's
#: report reads as one pass's shape).
_ADDED = ("sent", "accepted", "refused", "unknown", "escalated", "manual", "not_attempted")


def _added(first, second):
    out = dict(first)
    for key, value in second.items():
        out[key] = out.get(key, 0) + value if key in _ADDED else value
    return out


def _owner(tenant):
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
    return conn


class RoundBound(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)
        cls.owner = _owner(T1)
        cls.addClassCleanup(cls.owner.close)
        cls.owner2 = _owner(T2)
        cls.addClassCleanup(cls.owner2.close)
        cls.ontology = wc.open_release(cls.owner)
        with cls.owner.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                        "VALUES (%s, 'round-946', 'round-946 campus', true)", (T2,))
            cur.execute("INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                        "VALUES (%s, %s, 'Round Backup', crypt(%s, gen_salt('bf'))) ON CONFLICT DO NOTHING",
                        (T1, BACKUP_SEAT, wc.PW))
            cur.execute("INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                        "VALUES (%s, %s, 'Round T2 On-Call', crypt(%s, gen_salt('bf'))) ON CONFLICT DO NOTHING",
                        (T2, T2_SEAT, wc.PW))
            cur.execute("INSERT INTO spine.oncall_roster (tenant_id, revision, slot, seat_ref, endpoint, set_by) "
                        "VALUES (%s, 1, 'primary', %s, %s, 'fixture')", (T2, T2_SEAT, EP_T2))
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) VALUES (%s, %s)",
                        (T2, T2_SEAT))
            # THE APPLICATION'S RUNTIME ROLE (0116), through a login that is a member of it and SETs it.
            cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")
            cur.execute(f"CREATE ROLE {APP_LOGIN} LOGIN PASSWORD '{APP_PASSWORD}' NOSUPERUSER NOBYPASSRLS")
            cur.execute(f"GRANT spine_app TO {APP_LOGIN}")
        cls.addClassCleanup(cls._drop_login)
        cls._standard_roster()

    @classmethod
    def _drop_login(cls):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute("SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE usename = %s", (APP_LOGIN,))
            c.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")

    @classmethod
    def _standard_roster(cls):
        wc.sign_in(cls.client)
        r = cls.client.put("/api/console/oncall/roster", json={
            "primary_ref": wc.ONCALL, "primary_endpoint": EP_ONCALL,
            "backup_ref": BACKUP_SEAT, "backup_endpoint": EP_BACKUP})
        assert r.status_code == 200, r.text

    def app(self, tenant=T1, name="page-round-beat"):
        """A connection as the product's runtime role (the worker's `_connect` shape)."""
        dsn = db_util.DSN.replace("postgres:test@", f"{APP_LOGIN}:{APP_PASSWORD}@")
        conn = psycopg.connect(dsn, autocommit=True, application_name=name)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
            cur.execute("SELECT current_user, (SELECT rolsuper OR rolbypassrls FROM pg_roles "
                        "WHERE rolname = current_user)")
            self.assertEqual(cur.fetchone(), ("spine_app", False))
        return conn

    def shared(self):
        """One runtime-role connection for a test method's many cases."""
        if getattr(self, "_shared", None) is None:
            self._shared = self.app()
        return self._shared

    def setUp(self):
        worker._STOPPING = False
        self.addCleanup(setattr, worker, "_STOPPING", False)
        for owner, tenant in ((self.owner, T1), (self.owner2, T2)):
            with owner.cursor() as cur:
                if send_frozen(cur, tenant)[1]:
                    set_freeze(owner, actor_ref="round-desk", reason="fixture: lift the test's freeze",
                               frozen=False, tenant_id=tenant)
                cur.execute("SELECT page_id::text FROM spine.pages WHERE tenant_id = %s AND acked_at IS NULL",
                            (tenant,))
                for (page,) in cur.fetchall():
                    acknowledge_page(owner, tenant_id=tenant, page_id=page, actor_ref="round-desk")
                cur.execute("UPDATE spine.page_delivery_attempts SET lease_until = now() - interval '1 second' "
                            "WHERE tenant_id = %s AND state = 'submitting'", (tenant,))
            page_delivery.beat(owner, tenant_id=tenant, wire=Never())

    # ── fixtures and reads ──────────────────────────────────────────────
    def _approve(self, notice):
        """The ONE approval act of this module (pull request 1117): the console's route, signed in."""
        wc.approve(self.client, notice)

    def _owed(self, kind):
        """S, owed the kind's try, then N, owed a primary first try."""
        s = wc.breach_page(self.owner)
        if kind == "try2":
            page_delivery.beat(self.owner, tenant_id=T1, wire=Instant(ambiguous=True))
        elif kind == "backup":
            page_delivery.beat(self.owner, tenant_id=T1, wire=Instant())
            with self.owner.cursor() as cur:
                cur.execute("UPDATE spine.pages SET ack_deadline = now() - interval '1 minute' "
                            "WHERE tenant_id = %s AND page_id = %s", (T1, s))
            sweep_pages(self.owner, tenant_id=T1, window_at=wc.AFTER_HOURS)
        n = wc.breach_page(self.owner)
        self.assertEqual(sorted(self._unanswered()), sorted([s, n]))
        return s, n

    def _unanswered(self, tenant=T1):
        with self.owner.cursor() as cur:
            cur.execute("SELECT page_id::text FROM spine.pages WHERE tenant_id = %s AND acked_at IS NULL",
                        (tenant,))
            return [p for (p,) in cur.fetchall()]

    def _tries(self, page, tenant=T1):
        """`[(slot, try_no, state)]`, by slot and try."""
        with self.owner.cursor() as cur:
            cur.execute("SELECT slot, try_no, state FROM spine.page_delivery_attempts "
                        "WHERE tenant_id = %s AND page_id = %s ORDER BY slot, try_no", (tenant, page))
            return cur.fetchall()

    def _seals(self, page, tenant=T1):
        """`{attempt_id: (state, seals staged for it)}`."""
        with self.owner.cursor() as cur:
            cur.execute(
                "SELECT a.attempt_id::text, a.state, (SELECT count(*) FROM spine.event_staging s "
                "  WHERE s.tenant_id = a.tenant_id AND s.literal = 'page.delivery_attempted' "
                "    AND s.payload->>'attempt_id' = a.attempt_id::text) "
                "FROM spine.page_delivery_attempts a WHERE a.tenant_id = %s AND a.page_id = %s",
                (tenant, page))
            return {a: (state, n) for a, state, n in cur.fetchall()}

    def _accepted_at_the_fake(self, fake, endpoint):
        return sorted(r["sid"] for r in fake.rows() if r["to_number"] == endpoint and r["decision"] == "accepted")

    def beat(self, conn, wire, clock, tenant=T1, **kw):
        kw.setdefault("send_budget", SendBudget(SEND_BUDGET_SECONDS, clock=clock))
        kw.setdefault("send_clock", wc.db_now(self.owner))
        return worker.beat(conn, tenant_id=tenant, adapter=wire, now=wc.NOW, **kw)

    def _act(self, kind):
        """What a scripted try closed unwritten does DURING its open, as another session would."""
        slot, try_no = KINDS[kind]

        def act(what, page, client_ref, endpoint):
            if what == "answered":
                acknowledge_page(self.owner, tenant_id=T1, page_id=page, actor_ref="round-desk")
            elif what == "frozen":
                set_freeze(self.owner, actor_ref="round-desk", reason="fixture: a freeze thrown during a page's open",
                           frozen=True, tenant_id=T1)
            else:  # another worker's intent for this very try, written first
                with self.owner.cursor() as cur:
                    cur.execute(
                        "SELECT CASE WHEN %s = 'backup' THEN (SELECT roster_revision FROM spine.page_deliveries "
                        "  WHERE tenant_id = %s AND page_id = %s) ELSE (SELECT max(revision) FROM "
                        "  spine.oncall_roster WHERE tenant_id = %s) END", (slot, T1, page, T1))
                    revision = cur.fetchone()[0]
                    other = uuid.uuid4()
                    cur.execute(
                        "INSERT INTO spine.page_delivery_attempts (tenant_id, attempt_id, page_id, slot, try_no, "
                        "roster_revision, client_ref, wire, state, lease_token, lease_until) VALUES "
                        "(%s, %s, %s, %s, %s, %s, %s, 'fake', 'submitting', %s, now() + interval '60 seconds')",
                        (T1, other, page, slot, try_no, revision, other if try_no == 1 else client_ref,
                         uuid.uuid4()))
        return act

    # ── THE ONE TABLE ──────────────────────────────────────────────────
    def test_the_table_names_every_class_the_provider_boundary_declares(self):
        """A class added to `provider.py` later fails here until its rows (at the open and at the send) are
        decided."""
        declared = sorted(name for name, value in vars(provider).items()
                          if isinstance(value, type) and issubclass(value, BaseException)
                          and value.__module__ == provider.__name__)
        self.assertEqual(declared, ["SendAmbiguous", "SendNotAttempted", "SendRefused"])
        for name in declared:
            for where in ("open", "send"):
                self.assertIn(f"{name} at the {where}", OUTCOMES)
        self.assertEqual(set(TRIPS_AT_A_QUARTER), set(OUTCOMES))
        self.assertEqual(set(STORY_UNTRIPPED), set(OUTCOMES))
        self.assertEqual({k for k, v in TRIPS_AT_A_QUARTER.items() if v}, set(STORY_TRIPPED))
        # The quarter second is his, and it is the adapter's deadline floor: no legal deadline ends a try below it.
        self.assertEqual(page_delivery.WIRE_BOUND, QUARTER)
        self.assertEqual(twilio_shape.DEADLINE_FLOOR, QUARTER)
        # An adapter can be built with its deadlines at the floor, and with none under it (nothing is sent).
        TwilioShapedSms(port=9, account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER, **FLOOR)
        with self.assertRaises(ValueError):
            TwilioShapedSms(port=9, account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER,
                            connect_seconds=UNDER, total_seconds=QUARTER)
        with self.assertRaises(ValueError):
            TwilioShapedSms(port=9, account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER,
                            connect_seconds=UNDER, total_seconds=UNDER)

    def _story(self, label, kind, tripped):
        story = (STORY_TRIPPED if tripped else STORY_UNTRIPPED)[label]
        if isinstance(story, dict):
            story = story.get(kind, story["*"])
        return [[turn.split(":") for turn in part.split()] for part in story.split("|")]

    def _expect(self, label, kind, passes, s, n, before_s):
        """The rows, opens, counts and error the hand-written story says."""
        slot, try_no = KINDS[kind]
        rows = {s: list(before_s), n: []}
        if label == "closed unwritten: another worker's try":
            rows[s].append((slot, try_no, "submitting"))
        opens, reports, error = [], [], None
        frozen = False
        for p, turns in enumerate(passes):
            report = dict(EMPTY, failed={})
            if kind == "backup" and p == 0:
                report["escalated"] = 1
            ended = False
            held = 0
            for who, what in turns:
                page = s if who == "S" else n
                if what != "skip":
                    opens.append((who, EP_BACKUP if (who == "S" and kind == "backup") else EP_ONCALL))
                if what in ("acc", "refused", "unknown"):
                    state = {"acc": "accepted"}.get(what, what)
                    if who == "S":
                        rows[s].append((slot, try_no, state))
                        try_no += 1
                    else:
                        rows[n].append(("primary", 1, state))
                    report["sent"] += 1
                    report[state] += 1
                elif what in ("na", "skip"):
                    report["not_attempted"] = report.get("not_attempted", 0) + 1
                elif what == "held":
                    frozen, held = True, held + 1
                elif what in ("err", "crash"):
                    error = ERRORS[label]
                    if what == "crash":
                        rows[s].append((slot, try_no, "submitting"))
                    ended = True
            if frozen:
                report["frozen"], report["held"] = "campus", held
            if not ended:
                reports.append(report)
        merged = reports[0] if reports else None
        for later in reports[1:]:
            merged = _added(merged, later)
        return {k: sorted(v) for k, v in rows.items()}, opens, merged, error

    def _one_case(self, kind, label, seconds):
        tripped = seconds >= QUARTER and TRIPS_AT_A_QUARTER[label]
        self.setUp()
        s, n = self._owed(kind)
        before_s = self._tries(s)
        clock = VirtualClock()
        wire = Scripted(clock, (label, seconds), act=self._act(kind))
        out = self.beat(self.shared(), wire, clock)
        rows, opens, report, error = self._expect(label, kind, self._story(label, kind, tripped), s, n, before_s)
        names = {s: "S", n: "N"}
        got_opens = [(names.get(p, p), e) for p, e, _t in wire.opens if e in ONCALL_ENDPOINTS]
        self.assertEqual(got_opens, opens, "opens")
        self.assertEqual({p: sorted(self._tries(p)) for p in (s, n)}, rows, "rows")
        for page in (s, n):
            for attempt, (state, sealed) in self._seals(page).items():
                self.assertEqual(sealed, 0 if state == "submitting" else 1, f"seals of {names[page]}")
        self.assertEqual(out.get("page_delivery"), report, "counts")
        self.assertEqual(out["errors"].get("page_delivery"), error, "error")

    def _table(self, kind):
        for label in OUTCOMES:
            for seconds in (UNDER, QUARTER):
                with self.subTest(kind=kind, outcome=label, seconds=seconds):
                    self._one_case(kind, label, seconds)

    def test_table_a_try_2(self):
        self._table("try2")

    def test_table_a_backup_first_try(self):
        self._table("backup")

    def test_table_a_primary_first_try(self):
        self._table("primary")

    def test_each_try_is_judged_on_its_own_answer(self):
        """Three pages, two scripted tries with different answers in one pass: the judgment never reuses one try's
        answer (a yes, or a "no" for one recipient) for the next."""
        cases = {
            "a yes, then a slow not attempted": [("a ref", 0.0), ("SendNotAttempted at the open", QUARTER)],
            "a slow no for one recipient, then a slow undeclared refusal": [
                ("SendRefused for one recipient at the open", QUARTER), ("SendRefused at the open", QUARTER)],
            "a slow no for one recipient at the send, then a slow unknown": [
                ("SendRefused for one recipient at the send", QUARTER), ("SendAmbiguous at the send", QUARTER)],
        }
        for label, scripts in cases.items():
            with self.subTest(case=label):
                self.setUp()
                pages = [wc.breach_page(self.owner) for _ in range(3)]
                clock = VirtualClock()
                wire = Scripted(clock, scripts)
                out = self.beat(self.shared(), wire, clock)
                self.assertNotIn("page_delivery", out["errors"])
                self.assertEqual([p for p, e, _t in wire.opens if e == EP_ONCALL], pages[:2], "the third is skipped")
                self.assertEqual(self._tries(pages[2]), [], "an untried page has no row")

    # ── the adapter's table, through page delivery ─────────────────────
    def _adapter_case(self, adapter, seconds, tripped, first_state):
        s, n = self._owed("primary")
        clock = VirtualClock()
        wire = Slowed(adapter, clock, seconds)
        out = self.beat(self.shared(), wire, clock)
        self.assertNotIn("page_delivery", out["errors"])
        opened = [p for p, e, _t in wire.opens if e in ONCALL_ENDPOINTS]
        self.assertEqual(opened[0], s)
        self.assertEqual(n in opened, not tripped, "trips")
        self.assertEqual([t for t in self._tries(s) if t[1] == 1], [("primary", 1, first_state)]
                         if first_state else [], "rows")
        if tripped:
            self.assertEqual(self._tries(n), [], "an untried page has no row")

    #: BY HAND: label -> (fake's default fate, adapter keyword changes, trips at a quarter second, S's try 1 state).
    #: Every row's adapter is built with `ANSWERED` deadlines; the stall's gives up as `_GivesUp` says (issue 1563).
    ADAPTER_ROWS = {
        "2xx with its id": ({"fate": "accept"}, {}, False, "accepted"),
        "2xx without an id": ({"fate": "wrong_shape"}, {}, True, "unknown"),
        "302": ({"fate": "redirect", "status": 302}, {}, True, "unknown"),
        "303": ({"fate": "redirect", "status": 303}, {}, True, "unknown"),
        "307": ({"fate": "redirect", "status": 307}, {}, True, "refused"),
        "308": ({"fate": "redirect", "status": 308}, {}, True, "refused"),
        "429": ({"fate": "throttle"}, {}, True, "unknown"),
        "400, the invalid number (21211)": ({"fate": "refuse"}, {}, False, "refused"),
        "400 with a code that is not a number": ({"fate": "refuse_string_code"}, {}, True, "refused"),
        "401, the account (20003)": ({"fate": "accept"}, {"secret": "fictional-wrong-placeholder"}, True, "refused"),
        "400, the sender (21606)": ({"fate": "accept"}, {"sender": "+12025550101"}, True, "refused"),
        "5xx": ({"fate": "server_error"}, {}, True, "unknown"),
        "no answer within the deadline": ({"fate": "stall", "seconds": 600}, {}, True, "unknown"),
        "a malformed answer": ({"fate": "garbage"}, {}, True, "unknown"),
    }

    def test_the_adapters_table_from_the_fake(self):
        for label, (fate, kw, trips, state) in self.ADAPTER_ROWS.items():
            for seconds in (UNDER, QUARTER):
                with self.subTest(row=label, seconds=seconds):
                    self.setUp()
                    with FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER,
                                      default=fate) as fake:
                        build = functools.partial(_GivesUp, fake) if fate["fate"] == "stall" else TwilioShapedSms
                        adapter = build(port=fake.port, **{
                            "account": wc.ACCOUNT, "secret": wc.SECRET, "sender": wc.SENDER, **ANSWERED, **kw})
                        self._adapter_case(adapter, seconds, trips and seconds >= QUARTER, state)

    def test_every_code_the_fake_declares_through_page_delivery(self):
        """Each code the fake declares (imported), and so the declared list, answered with the status the fake
        answers it with: only the invalid number is a "no"."""
        for name, (status, cls, _text, declared) in sorted(FAKE_CODES.items()):
            for seconds in (UNDER, QUARTER):
                with self.subTest(code=name, seconds=seconds):
                    self.setUp()
                    adapter = _StubbedSms(port=9, account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER, **FLOOR)
                    adapter.answer = (status, b'{"code": %d}' % getattr(fake_module, name))
                    state = "refused" if cls is SendRefused else "unknown"
                    self._adapter_case(adapter, seconds, seconds >= QUARTER and not declared, state)

    def test_a_slow_wall_refusal_at_the_open_is_a_no(self):
        """F5: the adapter's own wall refuses the number at the open, declared for one recipient, after a quarter
        second; page delivery's `_Refused` stand-in keeps only the text, so the declaration must be read from what
        the open raised. The round's other pages still go."""
        not_dialable = "".join(("+1", "999", "555", "0142"))
        with self.owner.cursor() as cur:
            cur.execute("INSERT INTO spine.oncall_roster (tenant_id, revision, slot, seat_ref, endpoint, set_by) "
                        "SELECT %s, max(revision) + 1, 'primary', %s, %s, 'fixture' FROM spine.oncall_roster "
                        "WHERE tenant_id = %s", (T1, wc.ONCALL, not_dialable, T1))
        self.addCleanup(self._standard_roster)
        s, n = self._owed("primary")
        clock = VirtualClock()
        with FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER) as fake:
            adapter = TwilioShapedSms(port=fake.port, account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER,
                                      **FLOOR)
            wire = Slowed(adapter, clock, QUARTER, endpoints=(not_dialable,))
            out = self.beat(self.app(), wire, clock)
            self.assertEqual(fake.rows(), [])
        self.assertNotIn("page_delivery", out["errors"])
        self.assertEqual([p for p, e, _t in wire.opens if e == not_dialable], [s, n])
        self.assertEqual(self._tries(s), [("primary", 1, "refused")])
        self.assertEqual(self._tries(n), [("primary", 1, "refused")])

    # ── the receiving side ─────────────────────────────────────────────
    def test_receiving_1_a_silent_provider_costs_ONE_page_try_a_beat_and_every_page_reaches_the_on_call_after(self):
        """Fails on main. A wire that accepts and never answers, four pages owed and one resident: her first try
        starts at most 20 s after the beat began (80 s on main), and exactly one page try reaches the wire in the
        beat, across both passes. On the next beat, on a healthy wire, each page's newest try is accepted at the
        on-call's endpoint: the probe page by its try 2 (its try 1 stays unknown, sealed once), the other three by
        their try 1, one seal each. On main, no page is accepted on beat two: each spent both tries on beat one."""
        pages = [wc.breach_page(self.owner) for _ in range(4)]
        notice, phones = wc.drafted(self.owner, self.ontology, {f"ora-{wc.letters()}": {}})
        self._approve(notice)
        [her] = phones.values()
        conn = self.app()
        clock = VirtualClock()
        with FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER,
                          default={"fate": "stall", "seconds": 600}) as silent:
            wire = Silent(_GivesUp(silent, port=silent.port, account=wc.ACCOUNT, secret=wc.SECRET,
                                   sender=wc.SENDER, **ANSWERED), clock)
            began = clock.t
            out = self.beat(conn, wire, clock)
            page_rows = [r for r in silent.rows() if r["to_number"] == EP_ONCALL]
        self.assertNotIn("page_delivery", out["errors"])
        self.assertEqual(len(page_rows), 1, "page tries that reached the wire in one beat")
        hers = [t - began for e, t in wire.opens if e == her]
        self.assertTrue(hers, "the resident was never tried")
        self.assertLessEqual(hers[0], twilio_shape.SMS_TOTAL_SECONDS)
        probe = pages[0]
        self.assertEqual(self._tries(probe), [("primary", 1, "unknown")])
        for page in pages[1:]:
            self.assertEqual(self._tries(page), [], "an untried page has no row")
        clock2 = VirtualClock()
        with FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER) as healthy:
            out2 = self.beat(conn, TwilioShapedSms(port=healthy.port, account=wc.ACCOUNT, secret=wc.SECRET,
                                                   sender=wc.SENDER, **ANSWERED), clock2)
            sids = self._accepted_at_the_fake(healthy, EP_ONCALL)
        self.assertNotIn("page_delivery", out2["errors"])
        self.assertEqual(self._tries(probe), [("primary", 1, "unknown"), ("primary", 2, "accepted")])
        for page in pages[1:]:
            self.assertEqual(self._tries(page), [("primary", 1, "accepted")])
        for page in pages:
            seals = self._seals(page)
            self.assertEqual(sorted(n for _s, n in seals.values()), [1] * len(seals))
        with self.owner.cursor() as cur:
            cur.execute("SELECT provider_ref FROM spine.page_delivery_attempts WHERE tenant_id = %s "
                        "AND page_id = ANY(%s::uuid[]) AND state = 'accepted' ORDER BY provider_ref", (T1, pages))
            self.assertEqual([r for (r,) in cur.fetchall()], sids, "accepted at the on-call's endpoint")

    def test_receiving_2_a_black_hole_then_a_healthy_wire_each_page_reaches_the_on_call_ONCE(self):
        pages = [wc.breach_page(self.owner) for _ in range(3)]
        conn = self.app()
        clock = VirtualClock()
        hole = BlackHole(clock)
        out = self.beat(conn, hole, clock)
        self.assertNotIn("page_delivery", out["errors"])
        self.assertEqual(len([e for e, _t in hole.opens if e == EP_ONCALL]), 1)
        for page in pages:
            self.assertEqual(self._tries(page), [])
        with FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER) as healthy:
            self.beat(conn, TwilioShapedSms(port=healthy.port, account=wc.ACCOUNT, secret=wc.SECRET,
                                            sender=wc.SENDER, **ANSWERED), VirtualClock())
            sids = self._accepted_at_the_fake(healthy, EP_ONCALL)
            self.assertEqual(len([r for r in healthy.rows() if r["to_number"] == EP_ONCALL]), 3)
        self.assertEqual(len(sids), 3)
        for page in pages:
            self.assertEqual(self._tries(page), [("primary", 1, "accepted")])
            self.assertEqual([n for _s, n in self._seals(page).values()], [1])

    def _backup_first(self):
        """A backup page placed first (the backup loop runs before the primary's), then two primary pages."""
        b, n1 = self._owed("backup")
        n2 = wc.breach_page(self.owner)
        return b, n1, n2

    def test_receiving_3_a_slow_refusal_of_the_BACKUPS_number_stops_none_of_the_primarys_pages(self):
        b, n1, n2 = self._backup_first()
        clock = VirtualClock()
        with FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER,
                          fates={EP_BACKUP: {"fate": "refuse"}}) as fake:
            wire = Slowed(TwilioShapedSms(port=fake.port, account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER,
                                          **ANSWERED), clock, 2.0)
            out = self.beat(self.app(), wire, clock)
            rows = [(r["to_number"], r["decision"]) for r in fake.rows()]
            sids = self._accepted_at_the_fake(fake, EP_ONCALL)
        self.assertNotIn("page_delivery", out["errors"])
        self.assertEqual(rows, [(EP_BACKUP, "refused"), (EP_ONCALL, "accepted"), (EP_ONCALL, "accepted")])
        self.assertEqual(self._tries(b), [("backup", 1, "refused"), ("primary", 1, "accepted")])
        for page in (n1, n2):
            self.assertEqual(self._tries(page), [("primary", 1, "accepted")])
        self.assertEqual(len(sids), 2)

    def test_receiving_3_a_slow_refusal_of_the_ACCOUNT_stops_them(self):
        b, n1, n2 = self._backup_first()
        clock = VirtualClock()
        with FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER) as fake:
            wire = Slowed(TwilioShapedSms(port=fake.port, account=wc.ACCOUNT, secret="fictional-wrong-placeholder",
                                          sender=wc.SENDER, **ANSWERED), clock, 2.0)
            out = self.beat(self.app(), wire, clock)
            rows = [(r["to_number"], r["status"]) for r in fake.rows()]
        self.assertNotIn("page_delivery", out["errors"])
        self.assertEqual(rows, [(EP_BACKUP, 401)])
        self.assertEqual(self._tries(b), [("backup", 1, "refused"), ("primary", 1, "accepted")])
        for page in (n1, n2):
            self.assertEqual(self._tries(page), [], "an untried page has no row")
        self.assertEqual(out["page_delivery"]["not_attempted"], 4)

    # ── its life: database time, the stop, the started worker, campuses, faults, two workers ──
    def test_database_time_is_never_wire_time(self):
        """F4. Another session holds S's page row. Once the beat is seen waiting on it, the handed clock is moved
        past the bound, then the row is released; the wire answers at once, unknown. It must not trip: N is tried
        in the same pass."""
        s, n = self._owed("primary")
        clock = VirtualClock()
        wire = Scripted(clock, ("SendAmbiguous at the send", 0.0))
        conn = self.app(name="page-round-946-waiter")
        holder = _owner(T1)
        self.addCleanup(holder.close)
        holder.execute("BEGIN")
        holder.execute("SELECT 1 FROM spine.pages WHERE tenant_id = %s AND page_id = %s FOR UPDATE", (T1, s))
        result = {}
        send_clock = wc.db_now(self.owner)
        beat = threading.Thread(target=lambda: result.update(
            out=self.beat(conn, wire, clock, send_clock=send_clock)))
        beat.start()
        try:
            for _ in range(600):
                with self.owner.cursor() as cur:
                    cur.execute("SELECT count(*) FROM pg_stat_activity WHERE application_name = %s "
                                "AND wait_event_type = 'Lock'", ("page-round-946-waiter",))
                    if cur.fetchone()[0]:
                        break
                time.sleep(0.05)
            else:
                self.fail("the beat was never seen waiting on the held page row")
            clock.t += 10.0
        finally:
            holder.execute("COMMIT")
            beat.join(120)
        self.assertFalse(beat.is_alive())
        self.assertEqual(self._tries(s), [("primary", 1, "unknown"), ("primary", 2, "accepted")])
        self.assertEqual(self._tries(n), [("primary", 1, "accepted")])
        self.assertEqual([p for p, e, _t in wire.opens if e == EP_ONCALL], [s, n, s])
        self.assertNotIn("page_delivery", result["out"]["errors"])

    def test_a_stop_asked_inside_a_wire_call_opens_no_other_page_and_finishes_the_open_try(self):
        """F11. The worker's own stop flag, set from inside the wire call (cleared in cleanup)."""
        for where in ("open", "send"):
            with self.subTest(stop_set_at=where):
                self.setUp()
                s, n = self._owed("primary")
                clock = VirtualClock()

                class Stopping(Scripted):
                    def open_send(self, *, endpoint, body, client_ref):
                        if where == "open":
                            worker._STOPPING = True
                        opened = super().open_send(endpoint=endpoint, body=body, client_ref=client_ref)
                        if where == "send":
                            real = opened.send

                            def send():
                                worker._STOPPING = True
                                return real()
                            opened.send = send
                        return opened
                wire = Stopping(clock)
                out = self.beat(self.app(), wire, clock)
                worker._STOPPING = False
                self.assertEqual([p for p, e, _t in wire.opens], [s])
                self.assertEqual(self._tries(s), [("primary", 1, "accepted")], "the open try went out once")
                self.assertEqual([n for _s, n in self._seals(s).values()], [1])
                self.assertEqual(self._tries(n), [], "an untried page has no row")
                self.assertEqual(out["page_delivery"], {**EMPTY, "sent": 1, "accepted": 1, "not_attempted": 1})
                self.assertIn("page_delivery", out["stopped_before"])

    def test_the_started_worker_is_bounded_on_its_own_clock(self):
        """F9. `run_forever` hands the beat no budget: the judgment then times the wire on the process's monotonic
        clock. A connect that really takes 0.3 s and reaches nobody stops the beat's other page tries."""
        s, n = self._owed("primary")

        class Slow:
            wire = "fake"
            opens = []

            def open_send(self, *, endpoint, body, client_ref):
                self.opens.append(_page_of(body))
                time.sleep(0.3)
                raise SendNotAttempted(NOT_REACHED)
        wire = Slow()
        out = worker.beat(self.app(), tenant_id=T1, adapter=wire, now=wc.NOW, send_clock=wc.db_now(self.owner))
        self.assertEqual(wire.opens, [s])
        self.assertEqual(out["page_delivery"], {**EMPTY, "not_attempted": 4})

    def test_the_judgment_is_the_beats_never_another_campuses(self):
        """F7. One process beats two campuses in turn with one wire: down for the first campus's on-call, up for
        the second's. The first trips; the second's page still goes."""
        a1, a2 = wc.breach_page(self.owner), wc.breach_page(self.owner)
        b = _breach_page(self.owner2, T2)
        clock = VirtualClock()
        wire = BlackHole(clock, endpoints=(EP_ONCALL,))
        out1 = self.beat(self.app(), wire, clock)
        out2 = self.beat(self.app(T2), wire, clock, tenant=T2)
        self.assertEqual([e for e, _t in wire.opens if e in ONCALL_ENDPOINTS], [EP_ONCALL, EP_T2])
        self.assertEqual((self._tries(a1), self._tries(a2)), ([], []))
        self.assertEqual(self._tries(b, T2), [("primary", 1, "accepted")])
        self.assertEqual(out1["page_delivery"]["not_attempted"], 4)
        self.assertEqual(out2["page_delivery"]["accepted"], 1)

    def test_a_fault_in_making_the_judgment_is_the_page_organs_error_never_the_beats(self):
        """F10. A handed budget whose clock cannot be read."""
        s, n = self._owed("primary")

        class Clockless:
            def spent(self):
                return False

            @property
            def clock(self):
                raise RuntimeError("no clock for the page judgment")
        clock = VirtualClock()
        wire = Scripted(clock)
        out = self.beat(self.app(), wire, clock, send_budget=Clockless())
        self.assertEqual(out["errors"].get("page_delivery"),
                         "RuntimeError: no clock for the page judgment; RuntimeError: no clock for the page judgment")
        self.assertEqual(wire.opens, [])
        for organ in ("dispatch", "chain", "stale", "member_code"):
            self.assertIn(organ, out, f"the beat went on past the page organ: {organ}")

    def test_two_workers_send_each_try_once(self):
        """F13. Two workers beat the campus at once, each on its own clock; both open the first page together and
        the open is slow. One writes the intent and sends; the other closes unwritten (another worker's try) and,
        after a quarter second, stops its own tries. Each page reaches the on-call exactly once."""
        pages = [wc.breach_page(self.owner) for _ in range(3)]
        gate = threading.Barrier(2, timeout=30)
        sent = []

        class Together:
            wire = "fake"

            def __init__(self, clock):
                self.clock, self.first = clock, True

            def open_send(self, *, endpoint, body, client_ref):
                page = _page_of(body)
                if self.first and endpoint == EP_ONCALL:
                    self.first = False
                    try:
                        gate.wait()
                    except threading.BrokenBarrierError:
                        pass
                    self.clock.t += 1.0

                class _O:
                    def send(self):
                        sent.append(page)
                        return "SM" + uuid.uuid4().hex

                    def close(self):
                        pass
                return _O()
        results = []
        send_clock = wc.db_now(self.owner)
        conns = [self.app(name=f"page-round-946-w{i}") for i in (1, 2)]

        def run(conn):
            clock = VirtualClock()
            results.append(self.beat(conn, Together(clock), clock, send_clock=send_clock))
        threads = [threading.Thread(target=run, args=(conn,)) for conn in conns]
        for t in threads:
            t.start()
        for t in threads:
            t.join(180)
        self.assertEqual(len(results), 2)
        self.assertEqual(sorted(sent), sorted(pages))
        for page in pages:
            self.assertEqual(self._tries(page), [("primary", 1, "accepted")])
            self.assertEqual([n for _s, n in self._seals(page).values()], [1])


if __name__ == "__main__":
    unittest.main()
