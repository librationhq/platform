"""ARC-δ — THE LIVING LOOP: the same story, and NOTHING drives the organs.

**THE FOUNDER'S C2-1, THE SECOND COUNCIL 2026-08-13:** *"the dispatch
worker on its own clock (autocommit per P2-1's law) + the missing organ
routes; the rehearsal extends to witness the loop driving ITSELF."* The
measured fact that ruled it: `run_send` and `fold_staging` had ZERO
production callers.

**HOW THIS DIFFERS FROM `test_full_loop_rehearsal.py`, WHICH IS THE WHOLE
POINT.** That witness proves the ORGANS and the joints between them, and it
drives four of them as library calls because nothing in a running process
ever did. This one proves there is a HEARTBEAT: after the member's report
lands on the intake route, **this file never calls an organ again**. Every
machine act happens inside `packages.spine.worker.beat`, and every human act
happens through an HTTP route with a session cookie behind it. What is
asserted is that the loop MOVED ITSELF — a report became an understanding,
an understanding became a draft, a signed draft became bytes on a wire, a
refused send became a named human's task, and all of it became a folded
chain, because a clock ticked four times.

**THE TWO THINGS THIS FILE IS ALLOWED TO TOUCH, AND WHY.**

  * the FIXTURE (the campus, its graph, its residents) — the mirror of an
    institution's own systems, which no organ in this repo writes; and
  * the SEAMS the worker takes as arguments and may never invent — the
    stubbed model, the two fake wires, a fake TSA signer. Every one is a
    seam `packages/` already declares (`run_pipeline`'s `call`, `sms.py`'s
    and `email.py`'s adapter Protocols, `anchor.py`'s injected `sign`), and
    each is passed to the worker exactly as production would pass a real one.

Anything else — a `run_send`, an `assess_and_draft`, a `fold_staging` — is a
test driving the machine, and the presence of one in this file would make
every green line below a claim about a witness rather than about a system.

**THE STORY, AND WHICH SIDE OF THE LINE EACH STEP IS ON:**

| step | act | who does it |
|---|---|---|
| ⓪ a member's STOP | `POST /webhooks/sms/inbound` | the MEMBER (route) |
| ① a report | `POST /api/reports` | the MEMBER (route) |
| ② understand · route · draft | **BEAT 1** | the WORKER |
| ③ sign | `POST /api/console/notices/{id}/approve` | a NAMED HUMAN (route) |
| ④ arm · dispatch · sweep · fold | **BEAT 2** | the WORKER |
| ⑤ the freeze | `POST /api/console/send-posture/freeze` | a NAMED HUMAN |
| ⑥ the refused beat | **BEAT 3** | the WORKER |
| ⑦ the lift, then the send | route, then **BEAT 4** | HUMAN, then WORKER |
| ⑧ the correction | `POST /api/console/cards/{id}/corrections` | a NAMED HUMAN |
| ⑨ the fold that seals it | **BEAT 5** | the WORKER |
| ⑩ the confession | `POST /api/console/cards/{id}/confessions` | a NAMED HUMAN |
| ⑪ the apology on the wire | **BEAT 6** | the WORKER |

**AND THE FAILURE LEGS, because a heartbeat that only works is not
witnessed:** an organ killed inside the worker (the beat survives, reports
honestly, and the chain still folds); a stop signal between organs; and the
production entry point run with NOTHING configured, which must say so
rather than report a quiet campus.

**WHAT THIS CANNOT DO.** ② rides a STUBBED model — the eight `ai_run` rows
this story seals are honest seals OF A STUB (`test_full_loop_rehearsal.py`
says the same of its own hop, and the disclosure belongs in both files
rather than in the one a reader happens to open). The anchor's TSA is a
fake signer: what is witnessed here is the worker's CADENCE (anchor what is
not yet anchored, and nothing on the next beat), never the token — a REAL
RFC-3161 token is `test_proof_verify.py`'s subject and the rehearsal's ⑩.
And BOTH WIRES ARE FAKES (founder ruling 71 of 2026-09-24): every
`dispatched` below is a fake's accept (#512, ruling 161), disclosed here
as one — nothing left this machine, and real reach waits on his Twilio
account and SES domain (ruling 85).
"""
import contextlib
import io
import json
import os
import pathlib
import socket
import sys
import threading
import time
import unittest

from packages.spine.tests import stranger_capture as capture
from unittest import mock
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.console.posture import read_send_posture  # noqa: E402
from packages.spine.notify.cascade import plan_channels  # noqa: E402
from packages.spine.notify.sms import SendRefused  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand.contracts import STEPS  # noqa: E402
from packages.spine.understand.pipeline import BUDGETS  # noqa: E402
from packages.spine.understand.prompts import (  # noqa: E402
    prompts_for as ratified_prompts)
from packages.spine.understand.health_store import (  # noqa: E402
    HEALTH_PROVIDER, DbProviderHealth, health_provider)
from packages.spine.understand.router import PROVIDERS  # noqa: E402

T1 = db_util.TENANT
RELEASE = "living-loop/v1"
#: In the real past — `spine.memberships`' freshness trigger (0051) refuses
#: an `as_of` later than the database's own wall clock, and it refuses it
#: LOUDLY (measured while writing this file: a `NOW` on today's date put
#: `as_of` an hour into the future and the fixture would not build). The
#: rehearsal's own date, for the same reason it chose one.
NOW = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
#: The seat the founder signs in as (0092 seeds it, in the open).
SEAT = "dean-rivera"
#: A SECOND seeded seat (0092), and it is load-bearing rather than colour:
#: the confession is AUTHORIZED from this one while the correction was
#: NAMED by the first, so "the approver is the correction's human" is a
#: claim two different strings can tell apart. With one seat playing both
#: roles, a route that echoed its own session would look identical to one
#: that read the sealed chain.
OTHER_SEAT = "ops-lead"
PW = "meridian-sandbox"

HALL = "space-loop-hall"
ANNEX = "space-loop-annex"
DESK = "seat-loop-desk"

WREN = "loop-wren"          # high-need; the carrier REFUSES the number
OKAFOR = "loop-okafor"      # reached
NADIA = "loop-nadia"        # said STOP, opted out of email; suppressed
TAM = "loop-tam"            # reached
EP = {WREN: "+12015550151", OKAFOR: "+12015550152", NADIA: "+12015550153",
      TAM: "+12015550154"}
#: The second wire's addresses (ruling 71).
MAIL = {ref: f"{ref}@example.edu" for ref in EP}
#: The campus's own clock (Q-31). One name for both readers: the fixture
#: writes it to `spine.tenants`, which is the zone `run_send` plans in, and
#: the quiet-hours leg computes its window in it.
CAMPUS_TZ = "America/Los_Angeles"


def _quiet_window_covering(instant, tz=CAMPUS_TZ):
    """The quiet-hours window moved to cover `instant` on the campus clock:
    one hour before it to two hours after it, as whole `HH:MM` (the only
    shape the schema admits) — `test_cascade_wire.py`'s covers-now idiom."""
    local = instant.astimezone(ZoneInfo(tz))
    # ponytail: covers a read up to about two hours after `instant`, ample
    # for one beat; widen `end` if a caller ever waits longer.
    return {"start": (local - timedelta(hours=1)).strftime("%H:%M"),
            "end": (local + timedelta(hours=2)).strftime("%H:%M")}


def past_the_sealed_ack_deadline(conn, card_id, tenant_id=T1):
    """One microsecond past the acknowledgement deadline routing SEALED for
    `card_id`: the newest staged `route.resolved` payload's `ack_deadline`,
    the row the stale organ's routed arm reads (`escalation.sweep_stale`).
    Read from the product, never retyped as a number of minutes, so a window
    the policy changes later moves this clock with it.

    A story that routes a card nobody assigns, on its own passed clock, and
    then expects the routed clock's task, its page or the seals that task
    brings, runs its next beat on this clock first (issue 1055): routing
    seals the deadline on the beat's clock, so a story must let ITS clock
    pass the deadline before it expects the breach."""
    with conn.cursor() as cur:
        cur.execute("SELECT payload->>'ack_deadline' FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s AND literal = "
                    "'route.resolved' ORDER BY created_at DESC, "
                    "staging_seq DESC LIMIT 1", (tenant_id, card_id))
        row = cur.fetchone()
    if row is None or row[0] is None:
        raise AssertionError(f"no sealed ack_deadline for the card: {row}")
    return datetime.fromisoformat(row[0]) + timedelta(microseconds=1)


class _Rolled(Exception):
    """The sentinel that ABANDONS a positive-control transaction. A schema
    sabotage is only lawful in a witness if the schema comes back byte for
    byte, and a rollback is the only undo that cannot be forgotten."""


class FakeWire:
    """The SMS seam's fake — `sms.py`'s Protocol, nothing more. There is no
    provider, no credential and no network anywhere behind it."""

    wire = "fake"

    def __init__(self, refuse=()):
        self.refuse = set(refuse)
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        if endpoint in self.refuse:
            raise SendRefused("the carrier refused this number")
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class FakeMail:
    """The EMAIL seam's fake — `email.py`'s Protocol, nothing more: no
    provider, no credential and no network behind it (ruling 71)."""

    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, subject, body, client_ref):
        self.sent.append(endpoint)
        return f"EM-{client_ref[:8]}"


def _confident(step):
    """A confident U1-U8 answer for the stubbed model call — the
    rehearsal's own fixture, and `urgency` is `elevated` for the reason it
    states there: Q-38's ratified band has `routine`/`elevated` HONOR a
    member's opt-out, so an elevated notice is the class where a STOP
    really stops."""
    base = {"rationale": "because", "confidence": 0.9}
    return {
        "u1": {**base, "campus_relevant": True, "emergency_like": False,
               "person_implicating": False},
        "u2": {**base, "leaf": "utility.electric_power"},
        "u3": {**base, "graph_release_ref": RELEASE,
               "candidates": [{"entity_ref": HALL, "rank": 1, "score": 0.95},
                              {"entity_ref": ANNEX, "rank": 2,
                               "score": 0.20}]},
        "u4": {**base, "urgency": "elevated", "safety_adjacent": False,
               "person_implicating": False},
        "u5": {**base},
        "u6": {**base},
        "u7": {**base, "issue_description": "the hall lost power"},
        "u8": {**base},
    }[step]


#: The env var the funded key lives in — asserted against `worker`'s own gap
#: name, so the two can never drift into naming different variables.
KEY_ENV = "ANTHROPIC_API_KEY"
#: Obviously not a credential. `make_anthropic_call` only checks that the key
#: is non-empty, and every witness below points at a LOCAL fake — the registry
#: host is never reached, and `build_call` refuses a non-loopback override.
FICTIONAL_KEY = "fictional-key-not-funded"


def _scripted_prompt(conn, card_id, step, card_so_far, *,
                     taxonomy_release=None, graph_release=None):
    """P-1's ruled seam — `prompts_for(card_id, step, card_so_far)`, with the
    connection bound first — answering with a SCRIPTED string.

    **DELIBERATELY NOT THE FOUNDER'S TEXT, and the reason is what these
    witnesses are for.** Everything in this module drives a FAKE provider
    that keys its answers to the step; a prompt is an input here, not the
    subject. His nine ratified texts are driven against the real builder in
    `test_prompts.py`, and the assembler's DEFAULT is that builder — which
    is exactly why this override exists: it proves a caller may still supply
    its own, so wiring the default broke no existing caller.

    `graph_release` joined `taxonomy_release` in the seam at the re-door's
    WAVE-3 f89d4c7 F-1 — one release per pass, read by the CALLER and
    handed to the builder rather than re-read inside it. A scripted
    builder ignores both; it accepts them because `worker.main` binds them
    and a stub that refused the seam would be testing a seam nobody has.
    """
    return f"prompt for {step}"


@contextlib.contextmanager
def _key(value):
    """`ANTHROPIC_API_KEY` present (a fictional string) or absent, for the
    length of a block, restored either way. The key is an ENVIRONMENT fact —
    `SPINE_SESSION_SECRET`'s law applies to it identically — so a witness
    that wants one sets the environment, exactly as a deploy does."""
    old = os.environ.get(KEY_ENV)
    if value is None:
        os.environ.pop(KEY_ENV, None)
    else:
        os.environ[KEY_ENV] = value
    try:
        yield
    finally:
        if old is None:
            os.environ.pop(KEY_ENV, None)
        else:
            os.environ[KEY_ENV] = old


def _chunk(payload: bytes) -> bytes:
    return b"%x\r\n%s\r\n" % (len(payload), payload)


def _frame(obj: dict) -> bytes:
    return _chunk(b"data: " + json.dumps(obj).encode() + b"\n\n")


#: `FakeProvider(served_model=…)`'s default: echo the requested model back,
#: which is what `message_start` carries on a healthy Anthropic wire.
#: A sentinel rather than a magic string, so that `None` can mean the OTHER
#: thing Q-40 has to distinguish — a provider that echoed NOTHING.
_ECHO = object()


class FakeProvider:
    """A LOCAL server speaking Anthropic's documented streaming frames.

    **THE TRANSPORT IS REAL; ONLY THE PROVIDER IS FAKE.** Everything between
    this socket and the claim — `client.stream_call`'s watchdog, the
    `ANTHROPIC` adapter's terminal/progress/error predicates,
    `provider._assemble`'s text-and-usage read, `CallResult`, the tokens that
    reach `ai_runs` — is the production code, on a real wire. NO TEST IN THIS
    REPO EVER CALLS THE LIVE PROVIDER (billing + determinism): the founder's
    funded key exists only in a deployed environment, and `build_call`'s host
    override is loopback-only by construction.

    `test_provider.py::_FakeAnthropic` serves ONE connection; a whole
    understanding pass is EIGHT (three rounds, four concurrent at the peak),
    so this one accepts in a loop and answers each on its own thread. It
    reads the step out of the prompt it was sent and answers with the
    rehearsal's own confident claim for that step.
    """

    def __init__(self, *, input_tokens=11, output_tokens=7,
                 served_model=_ECHO):
        self._in, self._out = input_tokens, output_tokens
        #: Q-40's knob. `_ECHO` (the default) answers like a healthy
        #: provider — the model the request asked for. A STRING is served
        #: verbatim and is how the mismatch leg is driven. `None` OMITS
        #: `message.model` entirely, which is the provider that says
        #: nothing and must seal NULL rather than a copied request.
        self._served = served_model
        self.connections = 0
        self.sock = socket.socket()
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(8)
        self.port = self.sock.getsockname()[1]
        self._stop = False
        threading.Thread(target=self._accept, daemon=True).start()

    def close(self):
        """Kill the wire. A later connect is REFUSED, which is what makes the
        breaker leg a real transport failure rather than a stubbed one.

        **SHUT DOWN FIRST, OR LINUX KEEPS LISTENING.** `_accept`'s thread is
        already blocked in `accept()`. On Linux a bare `close()` does not
        wake it: the socket stays in LISTEN, the next connect is ANSWERED —
        a confident U1 from a provider called dead — and only then does the
        port go quiet. macOS wakes the accept on close, so it was refused
        here either way. Measured by worker 4561 on this class lifted
        verbatim, python:3.12 on Linux: without the shutdown 200 of 200
        first connects answered (and, in a second run, 99 of 100 answered
        with the next one refused); with it 200 of 200 refused. macOS: 200
        of 200 refused both ways. It is what reddened journey 4's outage
        leg on CI (`breaker_open` beside `transport_error` on its first
        card) and never on a Mac."""
        self._stop = True
        # ponytail: measured on Linux and macOS only; a port that never
        # listened (bound, read, closed, no accept thread) is the upgrade if
        # another platform keeps a shut listener answering.
        try:
            self.sock.shutdown(socket.SHUT_RDWR)   # wakes the blocked accept
        except OSError:
            pass    # macOS: a listener has no peer to shut down (ENOTCONN)
        try:
            self.sock.close()
        except OSError:
            pass

    def _accept(self):
        while not self._stop:
            try:
                conn, _ = self.sock.accept()
            except OSError:
                return
            self.connections += 1
            threading.Thread(target=self._answer, args=(conn,),
                             daemon=True).start()

    @staticmethod
    def _request(c) -> dict:
        """The POSTed body, read to its declared LENGTH.

        **ONE `recv` IS NOT A REQUEST, and this fake learned it the way
        everything here gets learned — measured.** A single read returned a
        split request often enough that round 3's steps came back
        token-less: the fake failed to parse, hung up, and the production
        client honestly reported a truncated stream. A fake that is flaky is
        a witness that lies in both directions.
        """
        raw = b""
        while b"\r\n\r\n" not in raw:
            chunk = c.recv(65536)
            if not chunk:
                raise ConnectionError("no request")
            raw += chunk
        head, _, body = raw.partition(b"\r\n\r\n")
        headers = dict(line.split(b":", 1)
                       for line in head.split(b"\r\n")[1:] if b":" in line)
        length = int(headers.get(b"Content-Length",
                                 headers.get(b"content-length", b"0")))
        while len(body) < length:
            chunk = c.recv(65536)
            if not chunk:
                break
            body += chunk
        return json.loads(body)

    def _answer(self, c):
        try:
            body = self._request(c)
            prompt = body["messages"][0]["content"]
            step = next(s for s in STEPS if prompt.endswith(s))
            text = json.dumps(_confident(step))
            c.sendall(b"HTTP/1.1 200 OK\r\nContent-Type: text/event-stream\r\n"
                      b"Transfer-Encoding: chunked\r\n\r\n")
            message = {"id": "msg_1",
                       "usage": {"input_tokens": self._in,
                                 "output_tokens": 1}}
            served = (body["model"] if self._served is _ECHO
                      else self._served)
            if served is not None:
                message["model"] = served
            c.sendall(_frame({"type": "message_start",
                              "message": message}))
            c.sendall(_frame({"type": "content_block_start", "index": 0,
                              "content_block": {"type": "text", "text": ""}}))
            c.sendall(_frame({"type": "content_block_delta", "index": 0,
                              "delta": {"type": "text_delta", "text": text}}))
            c.sendall(_frame({"type": "content_block_stop", "index": 0}))
            c.sendall(_frame({"type": "message_delta",
                              "delta": {"stop_reason": "end_turn"},
                              "usage": {"output_tokens": self._out}}))
            c.sendall(_frame({"type": "message_stop"}))
            c.sendall(b"0\r\n\r\n")
        except Exception:      # noqa: BLE001 — a fake, never the subject
            pass
        finally:
            # The request was fully drained before the first byte of the
            # answer, so this is a FIN and not the RST `test_provider.py`
            # warns about — a fake that hangs up on the client it answers.
            try:
                c.close()
            except OSError:
                pass


def prepare_living_campus(cls):
    """Seed clients and fictional campus after the owning class starts its DB.

    Database lifetime belongs to each TestCase, so its real start_db call
    stays explicit to the suite integrity check. This helper starts no DB.
    """
    # The TestClient's process IS this process, so the routes read the
    # same database the worker beats against. A FIXED signing secret
    # makes sign-in deterministic (`test_console_approve.py`'s protocol).
    os.environ["SPINE_DATABASE_URL"] = db_util.DSN
    os.environ["SPINE_TENANT_ID"] = T1
    os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
    from fastapi.testclient import TestClient

    from packages.spine.api.app import app
    cls.client = TestClient(app)
    cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
    with cls.conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        cur.execute("SELECT release_id FROM spine.ontology_types "
                    "WHERE kind='edge' LIMIT 1")
        cls.ontology = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO spine.releases (release_id, kind, ratified_by, "
            "ratified_at, note) VALUES (%s,'graph','founder (C2-1)',"
            "'2026-08-13','the living-loop campus')", (RELEASE,))
        cur.execute(
            "INSERT INTO spine.graph_releases (tenant_id, release_id, "
            "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
            (T1, RELEASE, cls.ontology,
             '{"source":"synthetic fixture","ingestion_run":"arc-delta"}'))
        for node, kind, label in ((HALL, "space", "Loop Hall"),
                                  (ANNEX, "space", "Loop Annex"),
                                  (DESK, "duty_seat", "Loop Facilities")):
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES "
                "(%s,%s,%s,%s,%s,%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}')",
                (T1, RELEASE, cls.ontology, node, kind, label))
        cur.execute(
            "INSERT INTO spine.graph_edges (tenant_id, release_id, "
            "ontology_release, edge_type, src_node, dst_node, "
            "epistemic_class, provenance, attrs) VALUES "
            "(%s,%s,%s,'route_to',%s,%s,'asserted_fact',"
            "'{\"source_document\":\"plan.pdf\"}',"
            "'{\"issue_class\":\"utility.electric_power\"}')",
            (T1, RELEASE, cls.ontology, HALL, DESK))
        for ref in (WREN, OKAFOR, NADIA, TAM):
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                "'sis.housing',%s,%s)",
                (T1, ref, HALL, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, "
                "member_ref, channel, endpoint, source, as_of, "
                "mirrored_at) VALUES (%s,%s,'sms',%s,'sis.contacts',"
                "%s,%s)",
                (T1, ref, EP[ref], NOW - timedelta(hours=1), NOW))
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, "
                "member_ref, channel, endpoint, source, as_of, "
                "mirrored_at, opted_out) VALUES (%s,%s,'email',%s,"
                "'sis.contacts',%s,%s,%s)",
                (T1, ref, MAIL[ref], NOW - timedelta(hours=1), NOW,
                 ref == NADIA))
        # **THE CAMPUS'S OWN CLOCK (Q-31), and it is a FIXTURE fact
        # like the roster.** `run_send` REFUSES to evaluate the
        # ratified quiet-hours window without it — *"refusing to send
        # a holdable notice on a guessed clock"* — which is the
        # system being right: activation configures this, not a
        # default. Measured live while writing the held leg below,
        # which could not hold a row until the campus had a clock.
        cur.execute("UPDATE spine.tenants SET timezone = %s "
                    "WHERE tenant_id = %s",
                    (CAMPUS_TZ, T1))
        # §5.5 step 4 — the resident who DECLARED that this building
        # blocks them. The most-at-risk mark is the person's own
        # statement about their own life, never our assignment.
        cur.execute(
            "INSERT INTO spine.declared_dependencies (tenant_id, "
            "member_ref, target_ref, target_kind, relation, placed_at) "
            "VALUES (%s,%s,%s,'space','depends on it',%s)",
            (T1, WREN, HALL, NOW - timedelta(days=5)))
    # ⓪ …and the resident who texted STOP, long before any of this —
    # HER OWN ACT, through the route she would really use.
    stopped = cls.client.post("/webhooks/sms/inbound",
                              json={"from_number": EP[NADIA],
                                    "body": "STOP"})
    assert stopped.status_code == 200, stopped.text
    assert stopped.json()["disposition"] == "consent", stopped.text


def patient_mind(cls):
    """No story here is about how long a mind may take, and its model answers at
    once: the three budgets that would cut a slow machine off are set out of
    reach for the class. The client reads its two from the same dict. The
    budgets themselves are `test_pipeline`'s, on a clock the test moves."""
    budgets = mock.patch.dict(BUDGETS, {
        "card_landing_seconds": 3600.0, "first_progress_seconds": 3600.0,
        "hard_timeout_seconds": 3600.0})
    budgets.start()
    cls.addClassCleanup(budgets.stop)


class LivingLoop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        prepare_living_campus(cls)
        patient_mind(cls)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    # ── the seams the worker takes, and NOTHING else ────────────────────
    def _understanding(self, urgency="elevated"):
        """The bundle `run_pipeline` demands and the worker may not invent.

        The breaker is the DURABLE one, built from the DSN exactly as
        `api/app.py` builds it (Q-14) — a fresh in-memory breaker per call
        is structurally always-closed, which is the hole the interstitial
        debt tripwire named.
        """
        def call(step, prompt, on_progress):
            # No `on_progress()`: it would buy one more first-progress
            # window from spawn+ε, which is nothing. A host that deschedules
            # this stub is `patient_mind`'s business.
            # `urgency` is a KNOB because Q-32's quiet-hours band and
            # Q-38's opt-out band are different widths: `elevated`
            # OVERRIDES quiet hours (measured — the held leg below went RED
            # on exactly this), and `routine` is the class a campus's night
            # actually holds. The stub answers the same way for everything
            # else.
            answer = _confident(step)
            return {**answer, "urgency": urgency} if step == "u4" else answer

        return worker.Understanding(
            call=call,
            # P-1's seam shape (`A40-PROMPT-RAT 2026-08-15`), with the
            # connection bound first: a SCRIPTED prompt, because this
            # witness keys a fake provider's answers to the step and not to
            # the founder's text. `test_prompts` drives his real builder.
            prompts_for=_scripted_prompt,
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            window_at=lambda now: "business_hours",
            health=DbProviderHealth(
                lambda: psycopg.connect(db_util.DSN, autocommit=True)))

    def _beat(self, *, wire=None, mail=None, understanding=True, sign=None,
              urgency="elevated", now=NOW):
        """ONE beat of the real worker, on a real autocommit connection —
        the same shape `run_forever` gives it. `now` is the story's clock:
        `NOW` until a story moves it past a deadline it sealed."""
        return worker.beat(
            self.conn, tenant_id=T1, adapter=wire, email_adapter=mail,
            understanding=(self._understanding(urgency) if understanding
                           else None),
            sign=sign, now=now)

    # ── reads a witness is allowed (no organ is driven by any of these) ──
    def _card_state(self, card_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, resolve FROM spine.cards "
                        "WHERE card_id = %s", (card_id,))
            return cur.fetchone()

    def _work_orders_of(self, card_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT wo_id, state, their_ref FROM "
                        "spine.work_orders WHERE tenant_id = %s AND "
                        "card_id = %s ORDER BY created_at", (T1, card_id))
            return [(str(w), s, t) for w, s, t in cur.fetchall()]

    def _staged(self, card_id, prefix):
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s AND literal "
                        "LIKE %s ORDER BY created_at, staging_seq",
                        (T1, card_id, prefix + "%"))
            return [lit for (lit,) in cur.fetchall()]

    def _routed_tasks(self, card_id):
        """Organ 7's FOURTH arm on one card: each task's open flag."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT resolved_at IS NULL FROM "
                        "spine.escalation_tasks WHERE tenant_id = %s AND "
                        "card_id = %s AND kind = "
                        "'card_waiting_owner_assigned'", (T1, card_id))
            return [o for (o,) in cur.fetchall()]

    def setUp(self):
        """**EVERY TEST STARTS FROM A STATED BREAKER, NOT AN INHERITED ONE.**

        `spine.provider_health` is ONE ROW keyed by provider — not by
        tenant, not by card, not by test — and the durable breaker this
        witness builds reads it. Two tests here deliberately drive the
        provider into failure (`test_a_DEAD_WIRE…`, `test_a_MALFORMED…`),
        and `_close_the_circuit` already existed for exactly that reason:
        its docstring says *"the dead-wire witness's failures land in this
        same row — across two tests, two bundles and two connections"*.

        **BUT ONLY TWO OF THE FOURTEEN TESTS CALLED IT, EACH DEFENDING
        ITSELF, AND `test_an_EXPIRED_APOLOGY…` SITS IN THE GAP** — position
        5, immediately after both dirtying tests, defending nothing. On a
        fast machine that gap is invisible: the window holds one bad
        outcome against `min_samples: 4`, so the circuit never opens and
        the test passes. MEASURED HERE 2026-08-19: `outcomes=1 bad=1`,
        breaker closed, 0 admit refusals, green every time.

        **CI FOUND IT ON FOREIGN HARDWARE THE SAME DAY.** On a slower
        runner more failures land inside the rolling window of 10, the
        circuit OPENS, and `open_seconds: 30` outlives the test that
        opened it — so the next pass abstained `breaker_open`, drafted
        nothing, and `_notice_of` returned None into an unpack:
        `TypeError: cannot unpack non-iterable NoneType object`. A green
        that depended on the machine being fast is a green about the
        machine.

        Closing it HERE rather than adding a third call site is the whole
        point: a shared global that each test must remember to defend
        against will be forgotten again by the next test somebody adds.
        The two existing explicit calls stay — they are load-bearing
        WITHIN their tests, after work that dirties the row again.

        This weakens nothing. No test here asserts anything about
        inheriting another test's circuit; the two that care about the
        breaker state set it themselves, in the open.
        """
        self._close_the_circuit()

    def _notice_of(self, card_id, harm=False):
        with self.conn.cursor() as cur:
            cur.execute("SELECT notice_id, state FROM spine.notices WHERE "
                        "tenant_id=%s AND card_id=%s AND harm_correction=%s "
                        "ORDER BY created_at DESC LIMIT 1",
                        (T1, card_id, harm))
            row = cur.fetchone()
            # **A DEGRADED PASS MUST NOT ARRIVE AS `TypeError`.** Eight of
            # this file's ten call sites UNPACK this pair, so a missing
            # notice reached CI as `cannot unpack non-iterable NoneType
            # object` — a sentence that names the witness's syntax and not
            # one word of the cause. `None` is legitimate exactly once here
            # (a card the beat has not drafted for YET — the `assertIsNone`
            # in `test_ONE_INCIDENT…`, while the card is still `received`;
            # a line NUMBER here would rot the first time anyone edits
            # above it, as this comment's own first draft did), and it is
            # never legitimate once the card is in `triage_review`: that
            # is §5.9's `pipeline_abstain`, the machine saying it could not
            # understand and handing the card to a person. So say THAT,
            # with the sealed causes that explain it, and leave the
            # `assertIsNone` leg untouched.
            if row is None:
                cur.execute("SELECT base FROM spine.cards WHERE "
                            "tenant_id=%s AND card_id=%s", (T1, card_id))
                base = (cur.fetchone() or [None])[0]
                if base == "triage_review":
                    cur.execute(
                        "SELECT literal, payload->'cause' FROM spine.events "
                        "WHERE tenant_id=%s AND card_id=%s AND literal LIKE "
                        "'understand.%%' ORDER BY seq", (T1, card_id))
                    raise AssertionError(
                        f"NO NOTICE WAS DRAFTED because the understanding "
                        f"pass ABSTAINED and the card went to "
                        f"`triage_review` (§5.9 pipeline_abstain) — this is "
                        f"the machine handing a card to a human, not a "
                        f"missing row. Sealed: {cur.fetchall()!r}")
            # str, because every id this witness hands back goes into a
            # JSON body or is compared against one the routes returned.
            return (str(row[0]), row[1]) if row else None

    def _rows(self, notice_id, channel="sms"):
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, state, detail FROM "
                        "spine.delivery_projections WHERE tenant_id=%s AND "
                        "notice_id=%s AND channel=%s ORDER BY recipient_ref",
                        (T1, notice_id, channel))
            return {m: (s, d) for m, s, d in cur.fetchall()}

    def _chain(self, card_id=None):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT literal FROM spine.events WHERE tenant_id=%s "
                + ("AND card_id=%s " if card_id else "")
                + "ORDER BY seq",
                (T1, card_id) if card_id else (T1,))
            return [lit for (lit,) in cur.fetchall()]

    def _sign_in(self, handle=SEAT):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _report(self, text):
        r = self.client.post("/api/reports",
                             json={"reporter_ref": "wren@example.edu",
                                   "content_text": text})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        return r.json()["card_id"]

    # ── THE STORY ───────────────────────────────────────────────────────
    def test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS(self):
        # ── ① A MEMBER REPORTS. The last organ call this file makes is the
        # member's own POST; everything after it is a beat or a ceremony.
        card = self._report("The whole hall lost power tonight and the "
                            "outlets in every room are dead.")
        self.assertEqual(self._card_state(card), ("received", "none"))
        self.assertIsNone(self._notice_of(card),
                          "a notice existed before any beat ran")

        # ── ② BEAT 1 — the worker understands, routes and drafts. NOTHING
        # in this file called the pipeline: the trigger is the card's own
        # state, which is why neither organ has an HTTP route.
        b1 = self._beat(wire=FakeWire())
        self.assertEqual(b1["errors"], {}, f"beat 1 reported errors: {b1}")
        self.assertEqual(b1["understanding"]["understood"], 1)
        self.assertEqual(b1["understanding"]["drafted"], 1,
                         "the beat understood a card and drafted nothing — "
                         "the loop stops one organ short of the human")
        # THE WHOLE §5.9 WALK, UNDER ONE BEAT: `received` →
        # `understanding` (the pipeline's CAS) → `triaged`
        # (`pipeline_complete`) → `active` with the resolve track OPEN
        # (`routing_success`: *"triaged → active, tracks open at
        # owner_assigned"*). Four state moves, no hand on any of them.
        self.assertEqual(self._card_state(card), ("active", "owner_assigned"),
                         "the card did not walk §5.9 under its own beat — "
                         "these moves are nobody's to make by hand")
        # ORGAN 9 (2026-09-24): the SAME beat drafted §5.3's work order for
        # the card it just routed — through the store, under the lease,
        # no hand on it — and the projection stands `linked` in our own
        # store with its three seals staged in order.
        self.assertEqual(b1["workorder"]["drafted"], 1,
                         f"the beat routed a card and drafted no work "
                         f"order — Journey 2's first hop is still a "
                         f"test's: {b1['workorder']}")
        self.assertEqual(b1["workorder"]["elevated_withheld"], 0)
        [(wo_id, wo_state, their_ref)] = self._work_orders_of(card)
        self.assertEqual(wo_state, "linked")
        self.assertEqual(their_ref, wo_id,
                         "for the own store, our row's id IS their "
                         "record of record")
        self.assertEqual(self._staged(card, "workorder."),
                         ["workorder.drafted", "workorder.pushed",
                          "workorder.linked"])
        # ORGAN 7's FOURTH ARM, WITNESSED ON PURPOSE (door 4426's A1): a
        # beat tells a named human that nobody has assigned the card beat 1
        # routed. `route_card` seals `ack_deadline` from the BEAT's `now` —
        # `NOW`, fixed in the real past for 0051 (its comment above) — so
        # the story lets ITS OWN clock pass that sealed deadline (read from
        # the seal, never retyped) and runs the next beat there, and every
        # beat after it stays on that later clock (issue 1055). Which of the
        # two beats opens the task depends on the clock the sweep compares
        # the deadline with: on the database's `now()`, weeks past the
        # story's, routing's own beat already does; on the beat's clock, the
        # beat past the deadline does. Either way the task is opened ONCE,
        # by a beat, and by no hand. (In production the beat's `now` is the
        # wall clock — `run_forever` passes none — not a fixed past.)
        later = past_the_sealed_ack_deadline(self.conn, card)
        past = self._beat(wire=FakeWire(), now=later)
        self.assertEqual(past["errors"], {}, f"the beat past the deadline "
                                             f"reported errors: {past}")
        self.assertEqual(
            sorted(b["stale"]["routed_tasks"] for b in (b1, past)), [0, 1],
            f"the routed clock was not opened ONCE, by routing's beat or by "
            f"the beat past the sealed deadline: {b1['stale']} "
            f"{past['stale']}")
        self.assertEqual(self._routed_tasks(card), [True])
        # FOLDED (ruling 99's deletion batch) from
        # `test_stale_clock.StaleClock.test_the_beat_carries_the_clock`: the
        # beat's clock report carries `notice_tasks` beside `routed_tasks`
        # (`errors` is empty above, so neither it nor organ 9 raised).
        self.assertIn("notice_tasks", b1["stale"], b1["stale"])
        notice, state = self._notice_of(card)
        self.assertEqual(state, "draft",
                         "THE MACHINE APPROVED ITS OWN DRAFT — the one "
                         "invariant the whole product turns on")
        again = self._beat(wire=FakeWire(), now=later)
        self.assertEqual(
            again["understanding"]["understood"], 0,
            "the second beat re-understood a card that had already moved — "
            "a beat that re-walks its own work would seal a second "
            "assessment and draft a second notice to the same people")
        self.assertEqual(
            (again["workorder"]["drafted"], again["workorder"]["in_flight"]),
            (0, 0),
            f"the second beat re-entered a drafted card — the pre-filter, "
            f"not the lease, keeps a healthy beat off it: {again['workorder']}")
        self.assertEqual(again["stale"]["routed_tasks"], 0,
                         "the second beat re-opened the routed clock")
        # FOLDED (ruling 99's deletion batch) from
        # `test_stale_clock.StaleClock.test_the_routed_clock_is_IDEMPOTENT_across_beats`:
        # after the second sweep the card still has ONE routed task (here),
        # and ONE `report.stale_escalated` is sealed (the unpacking below).
        self.assertEqual(self._routed_tasks(card), [True],
                         "a second sweep duplicated the routed task")
        # The beat that opened the task staged the arm's seal AFTER its own
        # fold (organ 7 runs after the chain organ); a later beat folded it
        # (at the latest the one just above), so it is read from the sealed
        # chain, like every payload this file reads.
        [routed] = self._payloads(card, "route.resolved")
        [escalated] = self._payloads(card, "report.stale_escalated")
        self.assertEqual(
            (escalated["kind"], escalated["clock"]),
            ("card_waiting_owner_assigned", "ack_deadline"), escalated)
        deadline = datetime.fromisoformat(escalated["deadline"])
        self.assertEqual(deadline,
                         datetime.fromisoformat(routed["ack_deadline"]),
                         "the arm clocked the card by something other than "
                         "the deadline its routing sealed")
        self.assertTrue(NOW < deadline < datetime.now(timezone.utc),
                        f"the sealed deadline is not after the story's "
                        f"routing clock and before the wall clock: story "
                        f"{NOW}, sealed {deadline}")

        # ── ③ SIGN — the witnessed human, through hold-to-sign's own route.
        self.client.cookies.clear()
        blind = self.client.post(f"/api/console/notices/{notice}/approve",
                                 json={"reason": "no session"})
        self.assertEqual(blind.status_code, 401,
                         "an UNWITNESSED caller approved a notice")
        self._sign_in()
        digest = next(
            n["rendering_hash"]
            for n in self.client.get(
                f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == notice
        )
        signed = self.client.post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "the outage affects every Loop Hall resident",
                  "rendering_hash": digest})
        self.assertEqual(signed.status_code, 200, signed.text)
        self.assertEqual(signed.json()["approved_by"], SEAT)

        # ── ④ BEAT 2 — the worker ARMS what a human approved, drains §5.7's
        # rail, sweeps the last inch and folds the chain. Four people, three
        # outcomes, and NOBODY IS SILENTLY DROPPED.
        wire = FakeWire(refuse={EP[WREN]})
        b2 = self._beat(wire=wire, now=later)
        self.assertEqual(b2["errors"], {}, f"beat 2 reported errors: {b2}")
        self.assertEqual(b2["dispatch"]["armed"], 1,
                         "the beat armed nothing for an APPROVED notice — "
                         "nothing in `packages/` arms an ordinary notice, so "
                         "a worker that does not arm has nothing to drain "
                         "and the loop stops dead at the signature")
        self.assertEqual(b2["dispatch"]["refused"], [])
        self.assertEqual(
            [(d["accepted"], d["failed"], d["suppressed"])
             for d in b2["dispatch"]["dispatched"]], [(2, 1, 1)],
            f"the beat's own tally is not two accepted by the provider, one "
            f"failed, one "
            f"withheld: {b2['dispatch']}")
        self.assertEqual(sorted(wire.sent), sorted([EP[OKAFOR], EP[TAM]]),
                         "the bytes went somewhere the tally does not admit")
        rows = self._rows(notice)
        self.assertEqual(rows[OKAFOR][0], "dispatched")
        self.assertEqual(rows[WREN][0], "failed",
                         "a carrier refusal must land as failed, never "
                         "dressed as delivered")
        self.assertEqual(
            rows[NADIA], ("endpoint_suppressed", "opted_out"),
            "the member who said STOP has no honest row")
        # THE LAST INCH OPENED ON THE SAME BEAT, and the seat can read it.
        self.assertEqual(b2["last_inch"]["opened"], 2,
                         f"the sweep did not open the two owed tasks: "
                         f"{b2['last_inch']}")
        self._sign_in()
        queue = self.client.get("/api/console/escalations")
        self.assertEqual(queue.status_code, 200, queue.text)
        listed = queue.json()["escalations"]
        self.assertTrue(listed[0]["high_need"],
                        "the most-at-risk person is not what the seat meets "
                        "first")
        self.assertEqual(listed[0]["member_ref"], WREN)
        self.assertEqual(listed[0]["reason"], "channel_failed",
                         "a dead channel is not a clock that ran out (R6)")
        # FOLDED (ruling 99's deletion batch) from
        # `test_console_escalations.Escalations.test_a_SUPPRESSED_obligation_APPEARS_with_its_REASON`:
        # the member who said STOP is still OWED, and the seat reads why — a
        # dead endpoint, not a dead clock (DON'T 5: the reason is never bare).
        self.assertEqual(
            {e["member_ref"]: e["reason"] for e in listed}.get(NADIA),
            "endpoint_suppressed",
            "the obligation to the member who said STOP did not reach the "
            "seat with its reason")
        # AND THE BEAT FOLDED ITS OWN WORK INTO THE CHAIN.
        self.assertGreater(b2["chain"]["sealed"], 0)
        self.assertEqual(b2["chain"]["quarantined"], 0)
        self.assertEqual(b2["chain"]["anchoring"], "unconfigured",
                         "the beat claimed to anchor with no TSA configured")
        chain = self._chain(card)
        for literal in ("report.received", "understand.pipeline_completed",
                        "route.resolved", "workorder.linked",
                        "notice.approved",
                        "notice.dispatched", "restore_reach.opened"):
            self.assertIn(literal, chain,
                          f"the folded chain does not carry {literal!r} — "
                          f"the beats moved the story and the record does "
                          f"not show it ({chain})")

        # ── ⑤⑥ THE FREEZE — thrown mid-story, through the route, and the
        # NEXT BEAT's sends stop at the fence. A second report gives the
        # worker something to carry into the frozen campus.
        second = self._report("The hall is dark again and the lifts are "
                              "out on the east side.")
        b3 = self._beat(wire=FakeWire(), now=later)
        self.assertEqual(b3["understanding"]["drafted"], 1)
        followup, _ = self._notice_of(second)
        self._sign_in()
        followup_digest = next(
            n["rendering_hash"]
            for n in self.client.get(
                f"/api/console/cards/{second}/notices").json()["notices"]
            if n["notice_id"] == followup
        )
        self.assertEqual(
            self.client.post(f"/api/console/notices/{followup}/approve",
                             json={"reason": "the repair window is set and "
                                             "the hall must be told",
                                   "rendering_hash": followup_digest}
                             ).status_code, 200)
        thrown = self.client.post(
            "/api/console/send-posture/freeze",
            json={"reason": "a burst main in the west quad — stop every "
                            "send until the crews report"})
        self.assertEqual(thrown.status_code, 200, thrown.text)
        self.assertFalse(thrown.json()["sends_open"])
        frozen_wire = FakeWire()
        b4 = self._beat(wire=frozen_wire, now=later)
        self.assertEqual(b4["errors"], {},
                         "a FROZEN campus killed the beat — a refusal is not "
                         "an error, and the chain must keep folding while "
                         "the sends are stopped")
        self.assertEqual(frozen_wire.sent, [],
                         "bytes left a FROZEN campus — the switch the "
                         "console throws is not the one that governs the "
                         "worker's sends")
        self.assertEqual(len(b4["dispatch"]["refused"]), 1,
                         f"the frozen beat did not report its refusal: "
                         f"{b4['dispatch']}")
        self.assertIn("FREEZE", b4["dispatch"]["refused"][0]["refused"],
                      "the refusal does not name the FREEZE, so the operator "
                      "who threw the switch would be told only that "
                      "something went stale")
        self.assertEqual(b4["dispatch"]["dispatched"], [])

        # ── ⑦ THE LIFT, and the very next beat carries what the freeze held.
        lifted = self.client.post(
            "/api/console/send-posture/freeze/lift",
            json={"reason": "the main is capped and the crews are clear",
                  "freeze_episode": thrown.json()["campus_episode"]})
        self.assertEqual(lifted.status_code, 200, lifted.text)
        thawed, mail = FakeWire(), FakeMail()
        b5 = self._beat(wire=thawed, mail=mail, now=later)
        self.assertEqual(b5["dispatch"]["armed"], 0,
                         "the beat armed a SECOND item for a notice already "
                         "on the rail — the refused item must survive the "
                         "freeze, not be duplicated by it")
        # FOLDED HERE (the deletion batch after ruling 99's fan-out, G3b's
        # dispositions §5): the SMS leg is the PRIMARY and goes on this very
        # beat — the ruled channel order. σ G3b-009 (`CASCADE_ORDER`
        # reversed) reddens this line, as it reddened the tests it replaces:
        #   test_cascade.Cascade.test_ROUTINE_by_day_sends_now_and_CASCADES_the_fallback
        #   test_cascade.Cascade.test_UNCLASSIFIED_resolves_to_SEND_and_is_RECORDED
        #   test_cascade.Cascade.test_a_notice_OUTSIDE_the_window_by_MINUTES_is_not_held
        #   test_cascade_wire.CascadeWire.test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end
        # ponytail: the order only. Every test listed above is restored
        # beside this line, not replaced by it, and carries what the order
        # does not. Door 4565's A5 restored
        #   test_cascade_wire.CascadeWire.test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end
        # RESTORED (door 4571 B1): the UNCLASSIFIED test (its recorded
        # reason, σ O1) and the OUTSIDE_the_window_by_MINUTES test (the
        # minute arithmetic and the 08:01 boundary, σ O2), each reddening
        # only its own test and nothing in E* in door 4571's runs. RESTORED
        # (door 4571 A5, maker 4622): the ROUTINE_by_day test (the stagger
        # leg's "staggered" reason, σ A5-N1b: red alone, its 48-module
        # reach set green).
        self.assertEqual(
            sorted(thawed.sent),
            sorted([EP[OKAFOR], EP[WREN], EP[TAM]]),
            "the lift did not re-open the fence — or the member who said "
            "STOP was reached by the follow-up")
        # ── N2 · THE SECOND WIRE (ruling 71). `elevated` STAGGERS the
        # fallback behind the primary by the ratified cascade window (slate
        # G), so that beat minted the emails HELD. The window elapses
        # (pulling a clock earlier is lawful; 0075 refuses only a push-back)
        # and the next beat's release drives them over the email seam.
        # FOLDED HERE (the same batch): a held leg is never driven before
        # its clock, and the fallback trails the primary. σ G3b-003 (no
        # stagger) and σ G3b-050 (the drive loop ignores `deferred_until`)
        # redden this line, as they reddened the tests it replaces:
        #   test_cascade.Cascade.test_ROUTINE_by_day_sends_now_and_CASCADES_the_fallback (σ 003)
        #   test_cascade_wire.CascadeWire.test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end (σ 003, 050)
        #   test_send_deferral.Deferral.test_the_WIRE_REFUSES_a_row_whose_clock_has_NOT_PASSED (σ 050)
        # ponytail: the held rows' `queued` state and the `deferred` count on
        # run_send's path are carried by the restored (door 4565's A5)
        #   test_cascade_wire.CascadeWire.test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end
        # — listed above, restored, not replaced. A held row's `queued`
        # state after `resume_send` is not re-asserted here; a σ that breaks
        # it alone, E* green, brings its witness back.
        # (Door 4571's A5, probed by maker 4622: σ A5-N29, the drive picking
        # a row held a day early, reddens the line below. By reading, the
        # drive's own SELECT is the only code that can move a held row on a
        # resume, so no one-hunk σ reaches its `queued` state without the
        # send this line refuses.)
        # RESTORED (door 4571 A5, maker 4622): the ROUTINE_by_day test listed
        # above is restored too, not replaced — for its stagger reason, as
        # the fold block before N2 says.
        self.assertEqual(mail.sent, [], "the fallback fired with the primary")
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.delivery_projections SET deferred_until = "
                "now() - interval '1 minute' WHERE tenant_id=%s AND "
                "notice_id=%s AND channel='email' AND state='queued'",
                (T1, followup))
            self.assertEqual(cur.rowcount, 3, "no held email leg per person")
        self.assertEqual(self._beat(wire=FakeWire(), mail=mail,
                                    now=later)["errors"], {})
        self.assertEqual(sorted(mail.sent),
                         sorted(MAIL[m] for m in (OKAFOR, WREN, TAM)))
        for channel, rung in (("sms", "dispatched"),
                              ("email", "dispatched")):
            rows = self._rows(followup, channel)
            # each fake's accept earns its OWN channel's rung and never a
            # higher one: an ESP's "yes" is `dispatched` (`email.py`).
            # FOLDED HERE (the same batch): σ G3b-025 (`_ACCEPT_STATE` lets
            # an ESP accept claim `gateway_accepted`) reddens the email rung
            # below, as it reddened the test it replaces on that σ:
            #   test_cascade_wire.CascadeWire.test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED
            # ponytail: its `accepted_at` stamped once and never re-dated by
            # the MX answer is carried by that test itself, restored (door
            # 4565's B3, σ D4565-F), not replaced:
            #   test_cascade_wire.CascadeWire.test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED
            self.assertEqual({m: s for m, (s, _) in rows.items()},
                             {OKAFOR: rung, WREN: rung, TAM: rung,
                              NADIA: "endpoint_suppressed"}, channel)
            self.assertEqual(rows[NADIA], ("endpoint_suppressed",
                                           "opted_out"), channel)

        # ── ⑧ THE CORRECTION — a named human says our guidance harmed
        # people, through the route that had never existed. It STAGES; only
        # a beat can seal it.
        ledger = self.client.get(f"/api/console/cards/{card}/ledger")
        self.assertEqual(ledger.status_code, 200, ledger.text)
        approved_event = [e["event_id"] for e in ledger.json()["entries"]
                          if e["literal"] == "notice.approved"][0]
        self.client.cookies.clear()
        self.assertEqual(
            self.client.post(f"/api/console/cards/{card}/corrections",
                             json={"reason": "x",
                                   "corrects_event_id": approved_event,
                                   "harmed_recipients": [NADIA]}
                             ).status_code, 401,
            "an UNWITNESSED caller corrected the institution's own record — "
            "and the name it seals becomes a confession's APPROVER")
        self._sign_in()
        named = self.client.post(
            f"/api/console/cards/{card}/corrections",
            json={"reason": "the notice named the wrong wing; residents were "
                            "sent toward the closed stair",
                  "corrects_event_id": approved_event,
                  "corrects_notice_id": notice,
                  "harmed_recipients": [NADIA, OKAFOR],
                  "actor_ref": "somebody-else"})
        self.assertEqual(named.status_code, 422,
                         "a body NAMED the human answering for the harm and "
                         "was not refused — that name becomes the approver "
                         "of a send to the people it names")
        corrected = self.client.post(
            f"/api/console/cards/{card}/corrections",
            json={"reason": "the notice named the wrong wing; residents were "
                            "sent toward the closed stair",
                  "corrects_event_id": approved_event,
                  "corrects_notice_id": notice,
                  "harmed_recipients": [NADIA, OKAFOR]})
        self.assertEqual(corrected.status_code, 200, corrected.text)
        self.assertTrue(corrected.json()["harm_correction"],
                        "a correction NAMING harmed people was recorded as "
                        "an ordinary one")
        self.assertEqual(corrected.json()["issued_by"], SEAT)

        # ── ⑨ BEAT 6 SEALS THE NAMING. Until it does the correction is
        # STAGED, and `authorize_confession_send` refuses a naming nobody
        # can verify — so the confession door cannot even be shown the id.
        # This is the loop working: the human names, the machine seals, the
        # human then chooses how long the apology stands.
        self.assertEqual(
            [e for e in self.client.get(
                f"/api/console/cards/{card}/ledger").json()["entries"]
             if e["literal"] == "correction.issued"], [],
            "a STAGED correction is already readable as a sealed event — "
            "the confession could then be authorized against a naming the "
            "chain does not carry")
        premature = self.client.post(
            f"/api/console/cards/{card}/confessions",
            # **THE EXPIRY IS WALL-CLOCK RELATIVE, and it MUST be.** `NOW` is
            # the rehearsal's own date IN THE PAST (0051's freshness trigger
            # refuses a future `as_of`, which is why it is), and a confession
            # expiry is the one value on this route that is a promise about
            # the FUTURE: `console_confess`'s first guard is
            # `body.expiry <= now()` → 422. `NOW + 2 days` was in the future
            # when this was written and stopped being so at 2026-08-14T14:00Z,
            # from which moment this witness measured the EXPIRY guard instead
            # of the flat 404 it exists for. It did not go quiet: it went
            # RED, which is how it was found — the fuse was silent, the
            # detonation was not. Every other confession in
            # this file already computes its expiry from `datetime.now`; this
            # one did not, and the assertion below is what noticed.
            json={"correction_event_id": approved_event,
                  "expiry": (datetime.now(timezone.utc)
                             + timedelta(days=2)).isoformat()})
        self.assertEqual(premature.status_code, 404,
                         "the console confessed against a notice.approved "
                         "event as though it were a correction")
        b6 = self._beat(wire=FakeWire(), now=later)
        self.assertGreater(b6["chain"]["sealed"], 0)
        correction_event = [
            e["event_id"] for e in
            self.client.get(f"/api/console/cards/{card}/ledger").json()[
                "entries"] if e["literal"] == "correction.issued"][0]

        # ── ⑩ THE CONFESSION — authorized by a named human, at the seat,
        # with the expiry §5.6 requires and nothing may default. **A
        # DIFFERENT SEAT SIGNS IN HERE**, which is what makes the approver
        # assertion below a real one: `ops-lead` seats the clock, and the
        # apology still flies under the name of the human who NAMED the
        # harm. (Whether one operator may seat the clock on a colleague's
        # confession is canon's question, flagged §11 on the route; what
        # this witness holds is that nobody can move the NAME.)
        self._sign_in(OTHER_SEAT)
        # **THE SMUGGLE LOOP — `extra="forbid"` is the guard that keeps a
        # caller from naming the human an apology flies under, and a guard
        # without a witness is a claim.** Five fields, each the name a
        # different layer of this system uses for "who did it", plus
        # `reason` (which C1b takes from the SEALED correction and must
        # never be re-supplied here). Every one must be REFUSED — never
        # silently dropped, which is the re-attribution the covenant
        # distrusts.
        for smuggled in ("approver_ref", "actor_ref", "approved_by",
                         "operator", "reason"):
            probe = self.client.post(
                f"/api/console/cards/{card}/confessions",
                json={"correction_event_id": correction_event,
                      "expiry": (datetime.now(timezone.utc)
                                 + timedelta(days=2)).isoformat(),
                      smuggled: "somebody-else"})
            self.assertEqual(
                probe.status_code, 422,
                f"the confession door accepted a body carrying "
                f"{smuggled!r} — a caller can name the human an apology to "
                f"harmed people is sent under, or replace the words the "
                f"correction sealed")
        self.assertEqual(
            self.client.post(
                f"/api/console/cards/{card}/confessions",
                json={"correction_event_id": correction_event,
                      "expiry": (NOW - timedelta(days=1)).isoformat()}
            ).status_code, 422,
            "an apology was authorized with an expiry already in the past")
        confessed = self.client.post(
            f"/api/console/cards/{card}/confessions",
            json={"correction_event_id": correction_event,
                  "expiry": (datetime.now(timezone.utc)
                             + timedelta(days=2)).isoformat()})
        self.assertEqual(confessed.status_code, 200, confessed.text)
        self.assertEqual(
            confessed.json()["approved_by"], SEAT,
            "the confession's approver is not the human who NAMED the harm "
            "— C1b binds the correction's own actor, read back out of the "
            "sealed chain, and no session may supply it")
        self.assertEqual(
            confessed.json()["authorized_by"], OTHER_SEAT,
            "the route did not report the seat that actually authorized "
            "this, so a reader could not tell the two humans apart")
        again = self.client.post(
            f"/api/console/cards/{card}/confessions",
            json={"correction_event_id": correction_event,
                  "expiry": (datetime.now(timezone.utc)
                             + timedelta(days=2)).isoformat()})
        self.assertEqual(again.status_code, 409,
                         "one sealed correction was confessed TWICE — the "
                         "harmed person gets the same apology twice, past "
                         "their live STOP twice (0087)")

        # ── ⑪ BEAT 7 drives the apology to the wire, and R1 BITES THERE:
        # a harm_correction NEVER transmits through a live STOP. The machine
        # binds its own power where it feels most righteous.
        confession, _ = self._notice_of(card, harm=True)
        c_wire = FakeWire()
        b7 = self._beat(wire=c_wire, now=later)
        self.assertEqual(b7["errors"], {}, f"beat 7 reported errors: {b7}")
        self.assertEqual(b7["dispatch"]["armed"], 0,
                         "the beat armed a SECOND rail item for a confession "
                         "that armed its own — the harmed person would be "
                         "apologized to twice")
        self.assertEqual(
            c_wire.sent, [EP[OKAFOR]],
            "R1 VIOLATED: the harm_correction transmitted through a live "
            "STOP. A person who revoked consent was messaged anyway by the "
            "one class that feels most righteous about doing it")
        self.assertEqual(self._rows(confession)[NADIA],
                         ("endpoint_suppressed", "opted_out"),
                         "the refused confession left no honest row")
        # …and the obligation to her did not vanish with the refusal: the
        # SAME beat opened the task a named human must carry by hand.
        self._sign_in()
        owed = {(e["notice_id"], e["member_ref"])
                for e in self.client.get(
                    "/api/console/escalations").json()["escalations"]}
        self.assertIn(
            (confession, NADIA), owed,
            "the suppressed CONFESSION opened no task — the apology stops at "
            "the STOP and no human is told it is owed, which is the silent "
            "drop R1 exists to prevent")

        # ── THE ANCHOR'S CADENCE — anchor what is not yet anchored, and
        # nothing on the beat after. Uses the local test authority so
        # `checkpoint_card`'s post-sign verification (#2595) commits real
        # RFC-3161 tokens; what is witnessed here is the worker's cadence.
        cadence_tsa, _cadence_ca, _cadence_ca_path = self._authority()
        signed_cards = []

        def cadence_sign(query_der):
            signed_cards.append(query_der)
            return cadence_tsa(query_der)

        cadence_sign.pin = cadence_tsa.pin
        b8 = self._beat(wire=FakeWire(), sign=cadence_sign, now=later)
        self.assertEqual(b8["chain"]["anchoring"], "on")
        self.assertEqual(b8["chain"]["anchored"], 2,
                         "the beat did not anchor exactly the two cards "
                         "carrying unanchored folded events")
        b9 = self._beat(wire=FakeWire(), sign=cadence_tsa, now=later)
        self.assertEqual(b9["chain"]["anchored"], 0,
                         "the beat re-anchored a card with nothing new — a "
                         "cadence that re-signs an unchanged card burns a "
                         "TSA request per beat, forever")

        # ── N2 · BOTH WIRES IN THE EXPORT (ruling 71): each channel's
        # sealed moves, and the member withheld on both, in the bundle a
        # skeptic verifies — served by the route, never assembled here.
        # N2b (door 4448 A1): READ FROM THE EXPORT ALONE, no database join.
        # N2c (door 4457 A1): every move INTO and OUT OF `sending` in the
        # bundle — the drive's hand-off `queued → sending`, and the wire's
        # own answer, accept or refusal, on every card — names its channel
        # and says the wire was a FAKE, so a row later stranded or swept
        # out of `sending` already carries its disclosure.
        self._sign_in()
        exported = self.client.get(f"/api/console/cards/{second}/export")
        self.assertEqual(exported.status_code, 200, exported.text)
        events = exported.json()["events"]
        wired = [e["payload"] for e in events
                 if e["literal"] == "delivery.state_changed"
                 and "sending" in (e["payload"]["from"], e["payload"]["to"])]
        self.assertEqual(
            {(p.get("channel"), p["from"], p["to"], p.get("wire"))
             for p in wired},
            {("sms", "queued", "sending", "fake"),
             ("email", "queued", "sending", "fake"),
             ("sms", "sending", "dispatched", "fake"),
             ("sms", "sending", "failed", "fake"),
             ("email", "sending", "dispatched", "fake")},
            "a move into or out of `sending` in the export does not say "
            "which wire moved it — a reader of the bundle alone would take "
            "a fake's accept for a provider's")
        channel_of = {p["delivery_id"]: p["channel"] for p in wired}
        moved, withheld = {}, set()
        for e in events:
            p = e["payload"]
            if (e["literal"] == "delivery.state_changed"
                    and e["card_id"] == second):
                moved.setdefault(channel_of[p["delivery_id"]],
                                 set()).add(p["to"])
            elif (e["literal"] == "delivery.endpoint_suppressed"
                    and p["notice_id"] == followup):
                withheld.add((p["member_ref"], p["channel"]))
        self.assertEqual(moved, {"sms": {"sending", "dispatched"},
                                 "email": {"sending", "dispatched"}})
        self.assertEqual(withheld, {(NADIA, "sms"), (NADIA, "email")})

        # ── THE FAILURE LEGS ───────────────────────────────────────────
        # AN ORGAN DIES INSIDE THE WORKER. The beat must SURVIVE, report it
        # honestly, and keep folding: a campus whose chain stopped because
        # one sweep raised would be a worse machine than one that says so.
        real_sweep = worker.open_restore_reach_tasks
        try:
            worker.open_restore_reach_tasks = _boom
            self._report("A third report, so the beat has work to fold.")
            hurt = self._beat(wire=FakeWire(), now=later)
        finally:
            worker.open_restore_reach_tasks = real_sweep
        self.assertIn("last_inch", hurt["errors"],
                      "an organ raised inside the beat and the beat did not "
                      "say so")
        self.assertIn("RuntimeError", hurt["errors"]["last_inch"])
        self.assertNotIn("chain", hurt["errors"])
        self.assertGreater(
            hurt["chain"]["sealed"], 0,
            "one organ's failure stopped the chain from folding — the beat "
            "is not isolated, it is a chain of single points of failure")
        self.assertEqual(hurt["understanding"]["understood"], 1,
                         "the organs BEFORE the failure did not run")

        # A STOP ASKED FOR BETWEEN ORGANS is honored between organs, and
        # nothing new is started.
        worker._STOPPING = True
        try:
            stopped = self._beat(wire=FakeWire(), now=later)
        finally:
            worker._STOPPING = False
        self.assertEqual(
            stopped["stopped_before"],
            ["emergency_handoff",
             # organ 11's FIRST pass (#502 slice 2, pages first): page
             # delivery runs before every slow organ and before the
             # dispatch organ's fan-out, so a page owed never waits behind
             # the residents' sends; it runs again after the page lane
             # (below its old place, now named once: an organ that runs
             # twice is listed at its first pass).
             "page_delivery",
             "understanding", "lifecycle", "dispatch", "last_inch",
             # issue #854: institutional retention clock & shredder — right
             # before `chain`, and it honours a stop like every sibling.
             "retention", "chain",
             # organ 10 (2026-09-24, D-7): the terminal — right after the
             # chain, and it honours a stop like every sibling.
             "terminal",
             # The sixth organ (2026-08-27): it carries a human's
             # ratification onward, and it honours a stop like every
             # sibling. Its place in this list is the whole assertion —
             # an organ added without landing here would be an organ a
             # stopping worker could still start.
             "ratified",
             # organ 9 (2026-09-24): the work order — after `ratified`,
             # before `stale`, because it drafts for what this beat
             # routed and moves no card.
             "workorder",
             # organ 7 (2026-08-27): floor 4's clock over waiting — last
             # of the card-moving organs, because it measures what the
             # beat's own organs left waiting.
             "stale",
             # the appeal's own clock (2026-11-22, issue #634): after the
             # stale organ, before the page lane that pages what it
             # escalates; it honours a stop like every sibling.
             "appeal_clock",
             # a record request's own clock and scrub (2026-11-25, issue
             # #528): after the appeal's, before the page lane that pages
             # what it escalates; it honours a stop like every sibling.
             "record_request_clock",
             # organ 8 (2026-08-28): the page lane — it only READS what
             # organ 7 left, and it honours a stop like every sibling.
             "page",
             # the member's code lane (2026-11-26, issue #504 slice 1.1):
             # last, after every notice and both page passes; it honours a
             # stop like every sibling.
             "member_code"],
             # organ 11 (2026-10-25): page delivery also runs after the page
             # lane, because it delivers what organ 8 wrote; it honours a
             # stop like every sibling, and is named above, at its first
             # pass (#502 slice 2).
            "a stopping worker started organs anyway")
        self.assertEqual(stopped["errors"], {})
        # …and no beat since the one that opened it told it twice: ONE task
        # of the kind was ever opened, and it is still open (0115's
        # one-open-per-kind index,
        # through `_open`, which seals only when it opens a task), and the
        # chain carries ONE seal of it.
        self.assertEqual(self._routed_tasks(card), [True])
        self.assertEqual(self._payloads(card, "report.stale_escalated"),
                         [escalated])

    def test_an_EXPIRED_APOLOGY_NEVER_FLIES_and_the_sweeper_ENDS_it(self):
        """**THE ARC-δ DOOR'S P1, REPRODUCED — a defect the heartbeat made
        reachable and the heartbeat therefore owes a fence for.**

        Driven live by the door: a confession authorized with a THREE-SECOND
        expiry, held by a campus freeze, lifted after the clock passed —
        and the next beat SENT it (`sent=['+1555…']`), then parked the
        notice `notice_active` carrying a past expiry forever. Neither
        `current_epoch` nor `verify_hold_epoch` had an expiry leg (§5.7
        enumerates revocation · freeze · cap · release, and §5.6's triad
        expiry is not on that list), and `expire_due_notices` had zero
        production callers.

        Two shapes, because the cure is two disjoint halves:

          * **the FENCE** — an `approved` notice past its clock is refused
            at the claim, naming the expiry. This is the sharper of the two
            at T0: with no adapter configured the beat drives nothing, so
            authorized sends ACCUMULATE on the rail and are claimed the day
            a wire is wired — hours or days after their clocks ran out.
          * **the SWEEPER** — a `notice_active` notice past its clock is
            ENDED, so the refusal is a brief window and not a permanent
            strand. The fence cannot do this half (it refuses, it does not
            end) and the sweeper cannot do the other (it only sweeps
            `notice_active`, and an accumulated notice is still `approved`).
        """
        card = self._report("The annex lost power and the lifts are out.")
        self._beat(wire=FakeWire())                       # understand+draft
        notice, _ = self._notice_of(card)
        self._sign_in()
        digest = next(
            n["rendering_hash"]
            for n in self.client.get(
                f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == notice
        )
        self.assertEqual(
            self.client.post(f"/api/console/notices/{notice}/approve",
                             json={"reason": "the annex must be told",
                                   "rendering_hash": digest}
                             ).status_code, 200)
        # A beat to ARM · DISPATCH · FOLD: the correction below can only
        # point at a SEALED event, and the sweeper's half needs this notice
        # to actually reach `notice_active` the way a real one does.
        self._beat(wire=FakeWire())
        ledger = self.client.get(f"/api/console/cards/{card}/ledger")
        approved_event = [e["event_id"] for e in ledger.json()["entries"]
                          if e["literal"] == "notice.approved"][0]
        self.client.post(
            f"/api/console/cards/{card}/corrections",
            json={"reason": "the annex notice sent people to a locked bay",
                  "corrects_event_id": approved_event,
                  "corrects_notice_id": notice,
                  "harmed_recipients": [OKAFOR]})
        self._beat(wire=FakeWire())                       # fold the naming
        correction_event = [
            e["event_id"] for e in
            self.client.get(f"/api/console/cards/{card}/ledger").json()[
                "entries"] if e["literal"] == "correction.issued"][-1]

        # ── THE DOOR'S OWN SHAPE. An apology with an expiry a human chose,
        # authorized honestly, with NO adapter configured — so the beat cannot send it
        # and it waits on §5.7's rail exactly as a T0 campus's would.
        chosen = datetime.now(timezone.utc) + timedelta(days=2)
        confessed = self.client.post(
            f"/api/console/cards/{card}/confessions",
            json={"correction_event_id": correction_event,
                  "expiry": chosen.isoformat()})
        self.assertEqual(confessed.status_code, 200, confessed.text)
        confession, _ = self._notice_of(card, harm=True)
        held = self._beat(wire=None)                      # T0: no wire
        self.assertIn("unconfigured", held["dispatch"])
        with self.conn.cursor() as cur:
            cur.execute("SELECT expiry FROM spine.notices WHERE notice_id=%s",
                        (confession,))
            self.assertEqual(cur.fetchone()[0], chosen,
                             "the notice does not carry the expiry the human "
                             "chose")
            cur.execute(                                  # the clock passes
                "UPDATE spine.notices SET expiry = now() - interval '1 hour' "
                "WHERE tenant_id=%s AND notice_id=%s AND state='approved'",
                (T1, confession))
            self.assertEqual(cur.rowcount, 1)

        # THE FENCE REFUSES, AND NAMES THE CLOCK. Before the cure this beat
        # put an expired apology on the wire.
        late = FakeWire()
        after = self._beat(wire=late)
        self.assertEqual(
            late.sent, [],
            "AN EXPIRED APOLOGY FLEW: bytes left for a notice whose own "
            "printed expiry had already passed, so a person was reached "
            "with guidance the institution had said was over")
        self.assertEqual(len(after["dispatch"]["refused"]), 1,
                         f"the beat did not report the refusal: "
                         f"{after['dispatch']}")
        self.assertIn("EXPIRED", after["dispatch"]["refused"][0]["refused"],
                      "the refusal does not name the EXPIRY — the operator "
                      "would be told only that something went stale, on the "
                      "one fact a named human set with their own hand")
        self.assertEqual(after["errors"], {},
                         "an expired notice killed the beat; a refusal is "
                         "not an error")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE notice_id=%s",
                        (confession,))
            self.assertEqual(cur.fetchone()[0], "approved",
                             "the refused apology moved state — a refusal "
                             "is recoverable, never an ending")

        # ── THE SWEEPER'S HALF. An ACTIVE notice past its clock is ENDED by
        # the beat, on the human's own clock, with that clock as the reason.
        # (The ordinary notice above is `notice_active` — it dispatched on
        # the first beat of this method — so a past expiry on it is exactly
        # what the sweeper is for.)
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET expiry = now() - interval '1 hour' "
                "WHERE tenant_id=%s AND notice_id=%s AND state='notice_active'",
                (T1, notice))
            self.assertEqual(cur.rowcount, 1,
                             "the fixture's own premise is gone: the notice "
                             "is not active, so this proves nothing about "
                             "the sweeper")
        swept = self._beat(wire=FakeWire())
        self.assertEqual(swept["lifecycle"]["expired"], 1,
                         f"the beat left a notice ACTIVE past its own "
                         f"printed expiry: {swept['lifecycle']}")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE notice_id=%s",
                        (notice,))
            self.assertEqual(cur.fetchone()[0], "expired")
        self.assertIn(
            "notice.expired", self._chain(card),
            "the ending was not sealed — a notice that ends outside the "
            "chain is a state change the record cannot explain")

        # ── THE THIRD LEG: `verify_hold_epoch`, WITH THE SWEEPER DOWN.
        # The D3 door's own scenario is 400 rows held 21:30→08:00 — and if
        # the notice's clock passes under that hold, every one of them
        # would drive at 08:00. In a healthy beat the sweeper ENDS the
        # notice first and this leg never fires, which is exactly why it
        # must be witnessed with the sweeper KILLED: organ isolation means
        # a broken lifecycle organ does NOT stop dispatch, and then this
        # leg is the only thing between a passed clock and a person's
        # phone. Defense in depth, proven at the depth.
        held_card = self._report("The quad lamps are out along the path.")
        self._beat(wire=FakeWire(), urgency="routine")
        held_notice, _ = self._notice_of(held_card)
        self._sign_in()
        held_digest = next(
            n["rendering_hash"]
            for n in self.client.get(
                f"/api/console/cards/{held_card}/notices").json()["notices"]
            if n["notice_id"] == held_notice
        )
        self.assertEqual(
            self.client.post(f"/api/console/notices/{held_notice}/approve",
                             json={"reason": "the path is dark tonight",
                                   "rendering_hash": held_digest}
                             ).status_code, 200)
        with self.conn.cursor() as cur:
            # The ratified quiet-hours window, moved to cover the present
            # moment — `test_cascade_wire.py`'s own fixture idiom. Rows
            # minted under it are HELD (`queued`, with a future clock).
            # Never a fixed window: the end is exclusive, so a fixed
            # `00:00`-`23:59` leaves campus 23:59 unheld.
            cur.execute("UPDATE spine.send_policy SET value = %s "
                        "WHERE policy_key = 'quiet_hours'",
                        (json.dumps(_quiet_window_covering(
                            datetime.now(timezone.utc))),))
        quiet = FakeWire()
        self._beat(wire=quiet)
        self.assertEqual(quiet.sent, [],
                         "the quiet hours did not hold the rows, so there "
                         "is no HOLD for this leg to be about")
        with self.conn.cursor() as cur:
            # The hold ELAPSES (pulling a clock earlier is lawful; 0075
            # refuses only a push-back) and the notice's own expiry passes
            # under it — the door's scenario, compressed.
            cur.execute(
                "UPDATE spine.delivery_projections SET deferred_until = "
                "now() - interval '1 minute' WHERE tenant_id=%s AND "
                "notice_id=%s AND state='queued'", (T1, held_notice))
            self.assertGreater(cur.rowcount, 0, "no held row to release")
            cur.execute(
                "UPDATE spine.notices SET expiry = now() - interval '1 hour' "
                "WHERE tenant_id=%s AND notice_id=%s", (T1, held_notice))
        real_sweeper = worker.expire_due_notices
        try:
            worker.expire_due_notices = _boom          # the sweeper is DOWN
            morning = FakeWire()
            out = self._beat(wire=morning)
        finally:
            worker.expire_due_notices = real_sweeper
        self.assertIn("lifecycle", out["errors"])
        self.assertEqual(
            morning.sent, [],
            "THE MORNING BATCH FLEW FOR AN EXPIRED NOTICE: rows held "
            "overnight drove after the notice's own clock had passed, with "
            "the sweeper that would have ended it broken")
        refused = [r for r in out["dispatch"]["released"]
                   if "epoch_refused" in r]
        self.assertEqual(len(refused), 1,
                         f"the release did not refuse: {out['dispatch']}")
        self.assertIn("expiry", refused[0]["epoch_refused"],
                      "the release's refusal does not name the notice's own "
                      "clock as the reason it stopped")

    def test_the_RAIL_REFUSES_A_SECOND_ARM_AT_THE_SCHEMA(self):
        """**§11-A37's second half, ruled C3-2 (THE THIRD COUNCIL
        2026-08-13): *"the rail's double-arm refusal becomes SCHEMA law"*.**

        Both arming writers were check-then-act with nothing underneath —
        `_arm_approved`'s `NOT EXISTS` and `authorize_confession_send`'s
        `EXISTS` each read the rail and then wrote to it in two statements.
        Migration 0097 puts the fence under both.

        **THE INSERT IS DRIVEN DIRECTLY, BYPASSING BOTH GUARDS, WHICH IS THE
        ONLY WAY TO WITNESS A SCHEMA.** Calling `_arm_approved` twice proves
        the python predicate and nothing else — it would stay green with the
        index dropped, which is exactly the state this migration ends. So
        this drives the statement a racing second writer would win, and the
        database is what refuses.

        **AND THE POSITIVE CONTROL IS IN THE SAME TEST, ROLLED BACK.** With
        the index dropped inside a transaction that is then abandoned, the
        identical INSERT SUCCEEDS. Without that leg, a `UniqueViolation`
        raised by some other constraint would read as a pass.
        """
        card = self._report("A transformer blew behind the annex loading "
                            "bay and the corridor lights are out.")
        self._beat(wire=FakeWire())                       # understand+draft
        notice, _ = self._notice_of(card)
        self._sign_in()
        digest = next(
            n["rendering_hash"]
            for n in self.client.get(
                f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == notice
        )
        self.assertEqual(
            self.client.post(f"/api/console/notices/{notice}/approve",
                             json={"reason": "the annex must be told",
                                   "rendering_hash": digest}
                             ).status_code, 200)

        # ① THE WORKER'S OWN ARM STILL WORKS — the fence must not have made
        # the ordinary path refuse.
        armed = worker._arm_approved(self.conn, tenant_id=T1)
        self.assertEqual(armed, 1, "the worker armed no approved notice — "
                                   "the index refused the lawful writer")
        self.assertEqual(self._rail_items(notice), 1)

        # ② A SECOND BEAT'S ARM IS STILL A NO-OP (the guard, doing its job:
        # the ordinary path never has to meet an exception).
        self.assertEqual(worker._arm_approved(self.conn, tenant_id=T1), 0)
        self.assertEqual(self._rail_items(notice), 1)

        # ③ THE RACING WRITER, DRIVEN PAST THE GUARD — SEQUENTIAL.
        with self.assertRaises(psycopg.errors.UniqueViolation):
            self._arm_directly(notice)
        self.assertEqual(self._rail_items(notice), 1,
                         "a second rail item survived the refusal")

        # ④ THE RACING WRITER, GENUINELY CONCURRENT — two dispatch workers on
        # one campus, which is the shape "ONE process per campus" was the
        # only defence against. A sequential refusal alone would not prove
        # it: the interesting instant is while the first INSERT is STILL IN
        # FLIGHT, and what must be true then is that the second writer
        # cannot proceed either.
        #
        # **THE KEY IS A BARE UUID AND NOT A NOTICE, deliberately.**
        # `payload_ref` is jsonb with no foreign key, so the subject here is
        # the INDEX and nothing else — inventing a whole second card to
        # measure a unique constraint would put a fixture between the
        # witness and the thing it witnesses.
        racing = "00000000-0000-4000-8000-0000000009e7"
        other = psycopg.connect(db_util.DSN)
        self.addCleanup(other.close)
        with other.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            # Bounded, so a witness that would otherwise hang forever fails
            # in a quarter second with a sentence instead.
            cur.execute("SET lock_timeout = '250ms'")
        with self.conn.transaction():            # worker A, mid-INSERT
            self._arm_directly(racing)
            with self.assertRaises(psycopg.errors.Error) as blocked:
                self._arm_directly(racing, conn=other)   # worker B
            self.assertEqual(
                blocked.exception.sqlstate, "55P03",
                "worker B was not made to WAIT on worker A's uncommitted "
                f"row — it got {blocked.exception.sqlstate!r} instead, so "
                "the two writers are not being serialized at all")
        other.rollback()
        # A committed, B retries: now it is a duplicate rather than a wait.
        with self.assertRaises(psycopg.errors.UniqueViolation):
            self._arm_directly(racing, conn=other)
        other.rollback()
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.outbox WHERE "
                        "tenant_id=%s AND payload_ref->>'notice_id'=%s",
                        (T1, racing))
            self.assertEqual(cur.fetchone()[0], 1,
                             "the racing pair left two rail items")
        self.assertEqual(self._rail_items(notice), 1)

        # ⑤ THE POSITIVE CONTROL — the index is what refuses, and nothing
        # else. Dropped inside a transaction this block then ABANDONS, so
        # the schema is byte-identical afterwards and ⑥ re-proves it.
        try:
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute("DROP INDEX spine."
                                "outbox_one_dispatch_per_notice")
                self._arm_directly(notice)
                self.assertEqual(
                    self._rail_items(notice), 2,
                    "the bypass INSERT did not land even with the index "
                    "dropped — this witness is measuring something else")
                raise _Rolled
        except _Rolled:
            pass

        # ⑥ THE INDEX IS BACK AND STILL BITES — the rollback restored it,
        # and the campus is where ③ left it.
        self.assertEqual(self._rail_items(notice), 1)
        with self.assertRaises(psycopg.errors.UniqueViolation):
            self._arm_directly(notice)

        # ⑦ AND THE OTHER WRITER — the confession's arming, which is the one
        # whose failure TEXTED A HARMED PERSON TWICE — still lands. It is a
        # different notice id, so the index is silent about it, which is the
        # law being narrow rather than absent: 0087's "one sealed correction
        # is confessed once" is confession.py's own and NOT this index's.
        #
        # A BEAT FIRST, because a correction may only point at a SEALED
        # event and the approval above is still staged: the ledger read
        # below came back empty of `notice.approved` until the chain organ
        # folded it (measured — the first run of this witness went RED on
        # exactly that IndexError).
        self._beat(wire=FakeWire())
        ledger = self.client.get(f"/api/console/cards/{card}/ledger")
        approved_event = [e["event_id"] for e in ledger.json()["entries"]
                          if e["literal"] == "notice.approved"][0]
        self.assertEqual(self.client.post(
            f"/api/console/cards/{card}/corrections",
            json={"reason": "the annex notice named a bay that was locked",
                  "corrects_event_id": approved_event,
                  "corrects_notice_id": notice,
                  "harmed_recipients": [OKAFOR]}).status_code, 200)
        self._beat(wire=FakeWire())                       # fold the naming
        correction_event = [
            e["event_id"] for e in
            self.client.get(f"/api/console/cards/{card}/ledger").json()[
                "entries"] if e["literal"] == "correction.issued"][-1]
        r = self.client.post(
            f"/api/console/cards/{card}/confessions",
            # the same class of defect one instance over, cured in the same
            # act: a LITERAL future date is a fuse, not a fixture. This one
            # was still six days out; it would have failed exactly the way
            # its sibling above did, on 2026-08-20.
            json={"correction_event_id": correction_event,
                  "expiry": (datetime.now(timezone.utc)
                             + timedelta(days=6)).isoformat()})
        self.assertEqual(r.status_code, 200, r.text)
        confession, _ = self._notice_of(card, harm=True)
        self.assertEqual(
            self._rail_items(confession), 1,
            "the confession's own arming was refused by the rail's new "
            "teeth — the index is wider than the law it was ruled for")

    def _rail_items(self, notice_id):
        """How many `notice.dispatch` items name this notice. Tenant-wide
        and type-filtered, exactly as 0097's index is keyed."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.outbox WHERE tenant_id=%s AND "
                "side_effect_type='notice.dispatch' AND "
                "payload_ref->>'notice_id' = %s", (T1, str(notice_id)))
            return cur.fetchone()[0]

    def _arm_directly(self, notice_id, *, conn=None):
        """THE RACING WRITER'S OWN STATEMENT — the arming INSERT with no
        `NOT EXISTS` and no `EXISTS` in front of it. This is what both
        production writers do AFTER their guard has answered, and it is the
        statement a second worker wins the race with."""
        with (conn or self.conn).cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s)",
                (T1, json.dumps({"notice_id": str(notice_id)})))

    def test_the_BEAT_RECORDS_ITS_OWN_LAST_BEAT(self):
        """**§11-A38's honest middle, ruled C3-4 (THE THIRD COUNCIL
        2026-08-13): *"last-beat timestamp on the posture read — a fact,
        never a pretended NOC"*.**

        Before this, a campus whose worker had died looked EXACTLY like a
        campus with nothing to do. The cure is one column (0098), stamped by
        the beat's last act, and it must be true in all four directions:
        absent before any beat, present after one, MOVING between beats, and
        never a verdict.
        """
        with self.conn.cursor() as cur:
            # The fixture's own campus has been beaten by every test above,
            # so the "never beaten" leg is measured on a campus of its own —
            # a tenant row is the whole fixture this needs.
            fresh = "00000000-0000-4000-8000-0000000009e5"
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'unbeaten-college',"
                "'Unbeaten College (synthetic)', true) "
                "ON CONFLICT DO NOTHING", (fresh,))
            cur.execute("SELECT last_beat_at FROM spine.tenants "
                        "WHERE tenant_id=%s", (fresh,))
            self.assertIsNone(
                cur.fetchone()[0],
                "a campus that has never been beaten claims a heartbeat — "
                "0098 seeded a DEFAULT, which is the one lie this column "
                "exists to stop anybody telling")

        self._beat(wire=FakeWire())
        first = self._last_beat()
        self.assertIsNotNone(
            first, "a completed beat left no mark — the console cannot tell "
                   "this campus's worker from a dead one")

        # IT MOVES. A stamp written once and never again is worse than none:
        # it would read as a live worker forever.
        time.sleep(0.01)
        self._beat(wire=FakeWire())
        self.assertGreater(
            self._last_beat(), first,
            "the second beat did not move the mark — the age an operator "
            "reads would freeze at the first beat this process ever ran")

        # AND A BROKEN ORGAN DOES NOT COST THE MARK. Liveness is a readout;
        # losing the readout must not be a consequence of the thing it
        # describes going wrong — that is precisely when it is read.
        broken = worker._sweep
        worker._sweep = _boom
        try:
            out = self._beat(wire=FakeWire())
        finally:
            worker._sweep = broken
        self.assertIn("last_inch", out["errors"], "the organ did not fail — "
                                                  "this leg proves nothing")
        self.assertNotIn("last_beat", out["errors"])
        self.assertGreater(self._last_beat(), first)

        # THE READ SERVES IT, AND THE FENCE'S OWN ANSWER IS UNMOVED. The
        # console's `Sends` row and this heartbeat ride one model; a
        # heartbeat that changed what the fence reported would be the
        # "two readings of one switch" `posture.py` refuses.
        posture = read_send_posture(self.conn, tenant_id=T1)
        self.assertEqual(posture.last_beat_at, self._last_beat())
        self.assertTrue(posture.sends_open)

    def _last_beat(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT last_beat_at FROM spine.tenants "
                        "WHERE tenant_id=%s", (T1,))
            return cur.fetchone()[0]

    def test_the_PROCESS_ENTRY_runs_a_beat_and_says_what_is_UNCONFIGURED(self):
        """`python3 -m packages.spine.worker --once` — the real entry point,
        with nothing wired.

        **THIS IS WHAT AN HONEST FIRST RUN LOOKS LIKE (§8.4).** `main()` now
        assembles the mind for real (ARC-ζ) and it still comes back `None`
        here, because the four things it may not invent are the four this
        campus does not carry: **`ANTHROPIC_API_KEY`, `prompts`, `model` and
        `calendar_window`** — the exact list `understanding_gaps` prints. (The
        taxonomy release is NOT among them any more: `issue-taxonomy/v0` is
        ratified, and the assembler reads it.) There is no SMS provider
        either, so the two organs that need seams report `unconfigured` and
        drive nothing, while the record organs (the sweep and the chain) run
        for real. A worker that reported `understood: 0` and `dispatched: []`
        here would be telling an operator that a quiet campus had nothing to
        do.
        """
        import signal as _signal
        old = {s: _signal.getsignal(s)
               for s in (_signal.SIGTERM, _signal.SIGINT)}
        self.addCleanup(lambda: [_signal.signal(s, h)
                                 for s, h in old.items()])
        with contextlib.redirect_stdout(io.StringIO()) as boot, \
                mock.patch.dict(os.environ, {}):
            # NOTHING configured means no developer shell's local TSA either.
            os.environ.pop("SPINE_LOCAL_TSA_DIR", None)
            os.environ.pop("SPINE_TSA_CA", None)  # nor its pin (door 4470 A8)
            self.assertEqual(worker.main(["--once"]), 0)
        self.assertIn("wires unconfigured — sms (no provider), "
                      "email (no provider)", boot.getvalue())
        out = worker.run_forever(db_util.DSN, tenant_id=T1, once=True)
        self.assertIn("unconfigured", out["understanding"])
        self.assertIn("unconfigured", out["dispatch"])
        self.assertEqual(out["errors"], {})
        # The record organs are not seams and always run.
        self.assertIn("sealed", out["chain"])
        self.assertIn("opened", out["last_inch"])

    def test_the_workers_BREAKER_is_the_DURABLE_one_and_has_no_fallback(self):
        """The obligation `test_pipeline.py::walk_known` puts on every
        production caller of `understand_and_route` (its own honest limit:
        the enumeration *"cannot TYPE-check that an enumerated caller's
        breaker is durable — that is what each caller's own witness must
        prove"*).

        Two halves, because either alone is passable by a module that
        quietly falls back: the ONE constructor this module offers builds
        `DbProviderHealth` under the SHARED key — `health_provider(conn)`,
        the ROUTED provider, which on every post-0105 campus is `fireworks`
        (THE HANDOFF's ratified wildcard; D-094, 2026-08-20) — and the
        module names no in-memory `ProviderHealth` anywhere — so there is
        nothing for a `health=None` to fall back TO, which is the exact
        hole the interstitial-debt tripwire existed to catch.
        """
        import inspect
        health = worker.durable_health(db_util.DSN, self.conn)
        self.assertIsInstance(health, DbProviderHealth)
        self.assertEqual(health.provider, health_provider(self.conn))
        self.assertEqual(health.provider, "fireworks",
                         "the ratified route names fireworks, so the key "
                         "must follow it — a writer keyed elsewhere is the "
                         "outage-under-the-wrong-key finding, back")
        # It reconnects with a DSN that CARRIES ITS CREDENTIALS — a breaker
        # built from `conn.info.dsn` would drop the password and fail
        # authentication on every read, which is a durable breaker that
        # accumulates nothing.
        self.assertFalse(health.is_open)
        src = inspect.getsource(worker)
        self.assertNotIn(
            "ProviderHealth()", src,
            "the worker can construct an IN-MEMORY breaker — outages would "
            "stop accumulating where §5.1a(iii)'s intake surface reads them "
            "and the 911 interstitial would never fire")

    # ── ARC-ζ · THE REAL MIND — the assembler, at its seams ──────────────
    def _health_outcomes(self) -> list:
        """The DURABLE breaker's rolling window, newest last. The one read
        that can tell `durable_health` from an in-memory breaker: an
        in-memory one leaves this table untouched forever.

        **COUNTING IT WOULD NOT DO, and that is `ProviderHealth`'s own
        semantics rather than a quirk of this fixture:** the window is capped
        at `BREAKER["window"]` (10), so on a campus that has already been
        busy the count stops growing while the CONTENT keeps changing. What
        this witness reads is therefore the newest OUTCOME.
        """
        # UNDER THE ROUTED KEY (D-094): the assembler's breaker is keyed by
        # `health_provider(conn)` — `fireworks` on every post-0105 campus —
        # and this read follows the same symbol, so the two agree at every
        # boot (same-symbol, not same-instant — the 0105 door's note; a
        # mid-boot ratification could split one boot and the next heals it).
        with self.conn.cursor() as cur:
            cur.execute("SELECT outcomes FROM spine.provider_health "
                        "WHERE provider = %s",
                        (health_provider(self.conn),))
            row = cur.fetchone()
        return list(row[0]) if row else []

    def _close_the_circuit(self):
        """Start from a KNOWN-CLOSED breaker.

        **THE INTERFERENCE THIS AVOIDS IS ITSELF THE PROOF.** The dead-wire
        witness's failures land in this same `spine.provider_health` row —
        across two tests, two bundles and two connections — because the
        breaker the assembler builds is the DURABLE one. An in-memory breaker
        could not reach from one test into the next, and this method would
        never have been needed. So the state is stated rather than inherited.
        """
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM spine.provider_health WHERE provider = %s",
                        (health_provider(self.conn),))

    def _runs(self, card_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT step, model_id, model_version, tokens_in, "
                        "tokens_out, output FROM spine.ai_runs "
                        "WHERE tenant_id = %s AND card_id = %s ORDER BY step",
                        (T1, card_id))
            return cur.fetchall()

    def _run_providers(self, card_id) -> list:
        """`ai_runs.provider` per sealed step (0105), in step order."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT provider FROM spine.ai_runs "
                        "WHERE tenant_id = %s AND card_id = %s ORDER BY step",
                        (T1, card_id))
            return [p for (p,) in cur.fetchall()]

    def test_ai_runs_PROVIDER_is_SEALED_by_the_assembled_mind_and_NULL_on_a_legacy_bundle(self):
        """D-094 (migration 0105): `ai_runs.provider` is the allowlist name
        of the vendor the pass's call was BUILT for, written beside
        `model_id`/`model_version` into the row that cannot be repaired. A
        bundle that predates the router — the stubbed `Understanding` this
        file drives its story with, `provider` left to its `None` default
        — seals NULL: history stays NULL by law.

        This file assembles on the EXPLICIT-model path (a witness override,
        which reads no route), so the provider the call is built for is the
        fallback constant's — `anthropic`, the very name `build_call` was
        handed, whose wire the loopback fake speaks — and that is what every
        one of the eight rows records. `test_model_routing` drives the
        ROUTED (ratified-fireworks) shape of the same seam."""
        self._close_the_circuit()
        legacy = self._report("The annex door is jammed shut again tonight.")
        self._beat()                                   # the stub bundle
        self.assertEqual(len(self._run_providers(legacy)), len(STEPS))
        self.assertEqual(set(self._run_providers(legacy)), {None},
                         "a bundle carrying no provider must seal NULL — "
                         "history is never back-filled with a guess")

        fake = FakeProvider()
        self.addCleanup(fake.close)
        routed = self._report("The hallway lights in Loop Hall are out.")
        mind = self._assemble(fake)
        self.assertEqual(mind.provider, "anthropic")
        out = worker.beat(self.conn, tenant_id=T1, understanding=mind, now=NOW)
        self.assertEqual(out["errors"], {})
        providers = self._run_providers(routed)
        self.assertEqual(len(providers), len(STEPS))
        self.assertEqual(set(providers), {"anthropic"},
                         "the assembled mind's runs must carry the provider "
                         "the call was built for, on every sealed step")

    def _run_served(self, card_id) -> list:
        """`(step, model_id, model_served)` per sealed run (0108), in step
        order. `model_id` rides along because the whole of Q-40 is the
        DIFFERENCE between the two: reading the served column alone could
        not tell an echo from a copy of the request."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT step, model_id, model_served FROM "
                        "spine.ai_runs WHERE tenant_id = %s AND card_id = %s "
                        "ORDER BY step", (T1, card_id))
            return cur.fetchall()

    def _payloads(self, card_id, literal) -> list:
        """The FOLDED payloads for one literal on one card, in seal order.
        `spine.events`, not `event_staging` — a beat folds, and the sealed
        chain is the record Q-40's claim is about."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.events WHERE "
                        "tenant_id = %s AND card_id = %s AND literal = %s "
                        "ORDER BY seq", (T1, card_id, literal))
            return [p for (p,) in cur.fetchall()]

    def test_ai_runs_MODEL_SERVED_carries_the_PROVIDERS_OWN_ECHO_VERBATIM(self):
        """**Q-40's SERVED-MODEL SEAL — the founder's D-094 order that the
        SERVED model id is sealed into the record from the WIRE ITSELF,
        never assumed from config.**

        `provider._assemble` has read `message_start`'s `model` into
        `CallResult.model_served` since the card-6 lock-in, and until
        migration 0108 it had ZERO CONSUMERS: `pipeline.py` unpacked only
        output and tokens, and `runs.py` sealed the CALLER'S ROUTE beside
        it. So the record said the wire truth was guarded while the tree
        carried the request back to itself — Book II §8.4 D-1.

        Driven with a provider that answers under a DIFFERENT name than the
        one it was asked for. The sealed row must carry that name verbatim,
        beside the id we asked for, and the mismatch must appear in the
        pass's own seal as a FACT.

        **NO REFUSAL IS INVENTED HERE.** Whether a mismatch must degrade the
        card is the founder's; the router already refuses an unrouted pair.
        This witness pins that the run still completes and that the record
        can no longer be silent about which model answered.
        """
        self._close_the_circuit()
        served = "kimi-k3-us-0731"          # not the id this pass asks for
        fake = FakeProvider(served_model=served)
        self.addCleanup(fake.close)
        card = self._report("The Loop Annex stairwell light is flickering "
                            "and the handrail is loose.")
        mind = self._assemble(fake)
        out = worker.beat(self.conn, tenant_id=T1, understanding=mind, now=NOW)
        self.assertEqual(out["errors"], {})

        rows = self._run_served(card)
        self.assertEqual([r[0] for r in rows], list(STEPS),
                         "the eight U-steps did not all seal")
        dispatched = []
        for step, model_id, model_served in rows:
            self.assertEqual(model_id, "fictional-sonnet", step)
            if step == "u5":
                # C5-5: U5 never reaches the wire, so no provider ever
                # spoke for it and NULL is the only honest seal.
                self.assertIsNone(model_served, step)
                continue
            dispatched.append(step)
            self.assertEqual(
                model_served, served,
                f"{step}: the seal did not carry the provider's own echo. "
                "A row that repeats the id we ASKED for is the exact claim "
                "D-094 forbids — the served model assumed from config")
        self.assertEqual(dispatched, [s for s in STEPS if s != "u5"])

        # THE SEALED RUN EVENT SAYS BOTH, so the mismatch is readable in the
        # chain without a join onto a table the console cannot reach.
        steps_said = {}
        for payload in self._payloads(card, "understand.step_completed"):
            steps_said[payload["step"]] = (payload.get("model_requested"),
                                           payload.get("model_served"))
        for step in dispatched:
            self.assertEqual(steps_said.get(step), ("fictional-sonnet", served),
                             f"{step}: the run event does not carry BOTH the "
                             "model requested and the model served")

        # AND THE PASS'S OWN SEAL NAMES IT — written only when TRUE, on the
        # precedent of `clarify_responder_only`: a key present on every pass
        # would say nothing, and a `false` on the ordinary majority would
        # read as a determination nobody made.
        pipeline = self._payloads(card, "understand.pipeline_completed")
        self.assertEqual(len(pipeline), 1, "the pass did not seal once")
        self.assertEqual(pipeline[0].get("model_served_mismatch"), dispatched,
                         "the pass completed under a model nobody asked for "
                         "and its own seal did not say so")
        # NOT a refusal and NOT a degradation: that fork is the founder's.
        self.assertEqual(pipeline[0]["steps_degraded"], [])

    def test_ai_runs_MODEL_SERVED_is_NULL_when_the_provider_ECHOES_NOTHING(self):
        """The other half, and the one a copied request would pass: a wire
        whose `message_start` carries NO `model` field at all seals NULL —
        never the requested id back-filled in as agreement.

        NULL here means exactly what NULL means in `provider` (0105): the
        provider did not say. `spine.ai_runs` forbids repair, so a guess
        written once is a guess forever.
        """
        self._close_the_circuit()
        fake = FakeProvider(served_model=None)
        self.addCleanup(fake.close)
        card = self._report("The annex bike room door is propped open again.")
        mind = self._assemble(fake)
        out = worker.beat(self.conn, tenant_id=T1, understanding=mind, now=NOW)
        self.assertEqual(out["errors"], {})

        rows = self._run_served(card)
        self.assertEqual([r[0] for r in rows], list(STEPS))
        for step, model_id, model_served in rows:
            self.assertEqual(model_id, "fictional-sonnet", step)
            self.assertIsNone(
                model_served,
                f"{step}: a silent provider was sealed as agreement. NULL is "
                "'the provider did not say'; the requested id copied into "
                "this column is a false record of who answered")
        # No echo is no mismatch — the fact key stays absent rather than
        # asserting an agreement nobody witnessed.
        pipeline = self._payloads(card, "understand.pipeline_completed")
        self.assertEqual(len(pipeline), 1)
        self.assertNotIn("model_served_mismatch", pipeline[0])

    def _assemble(self, fake, **kw):
        """The production assembler, on the witnesses' EXPLICIT-model path:
        a fictional model name (which keeps the call on the fallback
        provider's anthropic wire — the wire this file's fake speaks — and
        reads NO route), the rehearsal's stub prompts, and a window.
        Everything else it derives itself: the key from the environment, the
        release from `spine.releases`, the call from `router.build_call`,
        the breaker from `worker.durable_health` (keyed to the ROUTED
        provider — `test_model_routing` drives the routed path itself)."""
        with _key(FICTIONAL_KEY):
            return worker.assemble_understanding(
                self.conn,
                model=("fictional-sonnet", "alias"),
                prompts_for=_scripted_prompt,
                window_at=lambda now: "business_hours",
                host="127.0.0.1", port=fake.port, **kw)

    def test_the_MIND_REFUSES_ITSELF_without_the_founders_funded_key(self):
        """**UNCONFIGURED HONESTY, PRESERVED — the founder's own condition
        on C3-1a** (*"unconfigured honesty preserved until his funded key
        lands in the environment"*).

        With no key the assembler builds NOTHING and says which ingredients
        are missing, by name. It never reads the key's VALUE — only whether
        the environment carries one — and `build_call` reads it straight from
        the environment at build time, so no committed file anywhere can hold
        it (`SPINE_SESSION_SECRET`'s law, applied identically).

        **WHICH key is the ROUTE's since D-094:** with `model=None` the
        wildcard route is in force (fireworks, THE HANDOFF), so the variable
        the mind asks for is the ROUTED provider's — asserted through the
        same symbols production reads, never a string spelled here.
        """
        routed_key = PROVIDERS[health_provider(self.conn)].key_env
        with _key(None), mock.patch.dict(os.environ, {}):
            os.environ.pop(routed_key, None)
            gaps = worker.understanding_gaps(self.conn)
            self.assertEqual(gaps[0], routed_key, gaps)
            self.assertIsNone(
                worker.assemble_understanding(self.conn),
                "the assembler built a mind with no funded key")
        # AND THE BEAT IS EXACTLY THE SHAPE IT IS TODAY: the organ says
        # `unconfigured` and drives nothing — never a zero that reads like a
        # quiet campus.
        out = worker.beat(self.conn, tenant_id=T1, understanding=None, now=NOW)
        self.assertIn("unconfigured", out["understanding"])
        self.assertEqual(out["errors"], {})

    def test_the_MIND_NAMES_the_ingredients_no_ratified_ROW_carries_yet(self):
        """The measured truth this arc found, KEPT CURRENT as the rows
        landed: the mind refuses to assemble while any lawful ingredient is
        missing, and it names each one.

        **THE MODEL IS A RATIFIED ROW NOW (D-094 + THE HANDOFF,
        2026-08-20).** `router.py` said *"per-step model choice … are
        founder-RATIFIED ROWS (`ai_model_routing`)"* and the table did not
        exist; migration 0105 seats it WITH the founder's ratified wildcard
        (fireworks) and his three-rate price. So `model` left this list the
        way `prompts` did — closed by his act — and what remains on a fresh
        campus is exactly: the ROUTED provider's funded key
        (`FIREWORKS_API_KEY`; the fictional anthropic key this file sets is
        no longer the one the routed mind asks for), and the calendar
        window (the vocabulary is seeded; the CLOCK that decides which
        window it is now exists only as English in a node label). The
        awaiting-ratification and awaiting-price gap NAMES are driven in
        `test_model_routing` on a staged-bare campus.

        The taxonomy release is NOT in that list, and that is the point of
        the distinction: `issue-taxonomy/v0` IS ratified (0005, D-058), so
        the assembler reads it rather than asking for it.
        """
        routed_key = PROVIDERS[health_provider(self.conn)].key_env
        with _key(FICTIONAL_KEY), mock.patch.dict(os.environ, {}):
            os.environ.pop(routed_key, None)
            gaps = worker.understanding_gaps(self.conn)
            # **`prompts` LEFT THIS LIST WHEN HIS TEXTS LANDED; `model` LEFT
            # IT WHEN HIS ROUTE DID.** Naming either a gap now would report
            # an ingredient that IS configured as missing.
            self.assertEqual(gaps, [routed_key, "calendar_window"], gaps)
            self.assertNotIn("taxonomy_release", gaps)
            self.assertNotIn("model", gaps)
            # and with the routed key present (a fake), ONE gap remains: the
            # campus's clock.
            with mock.patch.dict(os.environ,
                                 {routed_key: "fw-test-fake-key-000000"}):
                self.assertEqual(worker.understanding_gaps(self.conn),
                                 ["calendar_window"])

    def test_NO_WITNESS_CAN_EVER_REACH_THE_REAL_PROVIDER(self):
        """**THE PRECONDITION ARC-ζ LEFT STANDING, CLOSED.** Omit
        `build_call`'s loopback `host=` with a key in the environment and the
        call is built against `api.anthropic.com` — a real, BILLED call on the
        founder's key, with every gate still green. `packages/spine/tests/
        __init__.py` arms a process-wide tripwire on `socket.socket.connect`
        before any test module is imported; this is the drive that proves it
        catches the exact mistake, through the production assembler, not
        through a scan of the source that could be worded around.
        """
        # (a) DETERMINISTIC, DNS-FREE AND EGRESS-FREE EVEN WHEN IT FAILS:
        # 192.0.2.1 is RFC 5737 TEST-NET-1, which is never routed to a real
        # host — so a DISARMED tripwire (the sabotage that proves this guard
        # is load-bearing) reaches nobody, and the short timeout makes it fail
        # in a fifth of a second instead of hanging.
        sock = socket.socket()
        sock.settimeout(0.2)
        self.addCleanup(sock.close)
        with self.assertRaises(RuntimeError) as literal:
            sock.connect(("192.0.2.1", 443))
        self.assertIn("MAY NOT LEAVE THIS MACHINE", str(literal.exception))
        # (b) THE REAL MISTAKE: a witness that forgets `host=`. The bundle
        # assembles happily — the registry endpoint is the LAWFUL production
        # target — and the wire is what refuses.
        with _key(FICTIONAL_KEY):
            astray = worker.assemble_understanding(
                self.conn, model=("fictional-sonnet", "alias"),
                prompts_for=_scripted_prompt,
                window_at=lambda now: "business_hours")
        self.assertIsNotNone(astray)
        with self.assertRaises(RuntimeError) as caught:
            astray.call("u1", "prompt for u1", lambda: None)
        self.assertIn("MAY NOT LEAVE THIS MACHINE", str(caught.exception))

    def test_a_MALFORMED_MODEL_SHAPE_is_REFUSED_not_unpacked(self):
        """`_seal` does `model_id, model_version = model_for(step)`, so a bare
        two-character string unpacks into two ONE-CHARACTER columns of a row
        that cannot be repaired. The guard is the loud refusal that stops it,
        and an unwitnessed guard is one a later hand deletes."""
        fake = FakeProvider()
        self.addCleanup(fake.close)
        for bad in ("ab", ("only-one",), ("model", ""), ["model", "v1"]):
            with self.subTest(model=bad), _key(FICTIONAL_KEY):
                with self.assertRaises(ValueError) as caught:
                    worker.assemble_understanding(
                        self.conn, model=bad,
                        prompts_for=_scripted_prompt,
                        window_at=lambda now: "business_hours",
                        host="127.0.0.1", port=fake.port)
                self.assertIn("(model_id, model_version)",
                              str(caught.exception))

    def test_the_ASSEMBLED_MIND_drives_a_BEAT_over_a_REAL_WIRE(self):
        """**THE ARC ITSELF: the worker's understanding seam, wired to the
        REAL call factory, driving a real beat end to end.**

        Nothing here is stubbed above the socket. `assemble_understanding`
        builds the call through `router.build_call` → `make_anthropic_call` →
        `client.stream_call`; the answer comes back over a real TCP
        connection as documented SSE frames; the usage the provider reported
        is read out by `provider._assemble` and sealed into `spine.ai_runs`.
        That last fact is what makes D5 piece 1's ceiling see real money —
        left unthreaded, the breaker sums zeros forever.
        """
        self._close_the_circuit()
        fake = FakeProvider()
        self.addCleanup(fake.close)
        card = self._report("Loop Hall lost power again tonight and the "
                            "outlets on the second floor are dead.")
        mind = self._assemble(fake)
        self.assertIsNotNone(mind, "the assembler refused a complete bundle")

        out = worker.beat(self.conn, tenant_id=T1, understanding=mind, now=NOW)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["understanding"]["failures"], [])
        self.assertGreaterEqual(out["understanding"]["understood"], 1)

        runs = self._runs(card)
        self.assertEqual([r[0] for r in runs], list(STEPS),
                         "the eight U-steps did not all seal")
        for step, model_id, model_version, t_in, t_out, output in runs:
            self.assertEqual(model_id, "fictional-sonnet")
            self.assertEqual(model_version, "alias")
            # **U5 NEVER REACHES THE WIRE** — founder ruling C5-5
            # (`A40-PROMPT-RAT 2026-08-14`): there is no pgvector recall,
            # no episodic store and no rule keys, so the step abstains
            # structurally and costs NOTHING rather than paying for a
            # question the system cannot ask. It still SEALS — the row
            # count asserted above is unchanged — and it is pinned here
            # BY NAME AND BY CAUSE, so a second step going quiet on the
            # wire cannot hide behind this branch.
            if step == "u5":
                self.assertEqual(output.get("cause"), "not_dispatched", step)
                self.assertEqual(output.get("failure_kind"),
                                 "no_recall_producer", step)
                self.assertEqual((t_in, t_out), (None, None), step)
                continue
            # THE PROVIDER'S OWN NUMBERS, off the wire — not a fabricated
            # zero and not a NULL. A bare-dict fake seals NULLs here; only a
            # real `CallResult` from a real stream carries these.
            self.assertEqual((t_in, t_out), (11, 7), step)
            self.assertNotIn("cause", output, f"{step} abstained: {output}")
        self.assertGreaterEqual(fake.connections, len(STEPS) - 1)
        # AND THE CARD MOVED THE WHOLE WAY on what a real model said: off
        # `received`, understood, routed, and OWNED by a named desk — the
        # same end state the stubbed story reaches, reached here over a
        # socket.
        self.assertEqual(self._card_state(card), ("active", "owner_assigned"))

    def test_a_DEAD_WIRE_is_recorded_by_the_DURABLE_breaker(self):
        """**P5 DISCHARGED, AND THIS IS THE READ THAT PROVES IT.**
        `durable_health` said in its own docstring that its obligation was
        *"discharged by a witness's constructor, not by a production
        assembler — said plainly because there is no assembler yet"*. There
        is one now, and it calls THIS function: the outcomes of a dead
        provider land in `spine.provider_health`, the shared table
        `api/app.py::_safety_line_elevated` reads to decide whether §5.1a(iii)
        elevates the 911 line. A fresh in-memory breaker would leave the
        table exactly as it found it — which is the whole hole Q-14 exists
        to abolish, and it is what this assertion catches.
        """
        self._close_the_circuit()
        fake = FakeProvider()
        fake.close()                      # the wire is dead before we call it
        mind = self._assemble(fake)
        self.assertIsNotNone(mind)
        self._report("The annex lights are out and the door will not open.")

        out = worker.beat(self.conn, tenant_id=T1, understanding=mind, now=NOW)
        self.assertEqual(out["errors"], {})
        outcomes = self._health_outcomes()
        self.assertTrue(
            outcomes,
            "a refused provider recorded NOTHING in spine.provider_health — "
            "the assembler is not handing the pipeline the DURABLE breaker")
        self.assertIs(
            outcomes[-1][0], False,
            f"the refusal was recorded as a SUCCESS: {outcomes[-1]!r}")

    def test_the_SPEND_CEILING_refuses_BEFORE_anything_reaches_the_wire(self):
        """**D5 piece 1, consulted by the assembled mind** — the $200/mo
        ceiling ratified in 0080 (slate I). `_run_pass` asks
        `spend_ceiling_reached` BEFORE any model call, so an over-budget
        campus abstains WHOLE in front of a named human and spends nothing.

        **THE DRIVE IS THE CEILING SIDE OF `spend >= ceiling`, DELIBERATELY.**
        `spine.ai_runs` is immutable at rest (0007 R4), so a witness that
        seeded spend to cross a $200 wall could never un-seed it — every
        later pass on this campus would abstain forever. Lowering the
        ratified row and restoring it exercises the same predicate and leaves
        the record as it found it.
        """
        with self.conn.cursor() as cur:
            cur.execute("SELECT value FROM spine.send_policy "
                        "WHERE policy_key = 'ai_spend_ceiling'")
            ratified = cur.fetchone()[0]

        def restore():
            with self.conn.cursor() as cur2:
                cur2.execute("UPDATE spine.send_policy SET value = %s "
                             "WHERE policy_key = 'ai_spend_ceiling'",
                             (json.dumps(ratified),))
        self.addCleanup(restore)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.send_policy SET value = %s "
                        "WHERE policy_key = 'ai_spend_ceiling'",
                        (json.dumps({**ratified, "usd_month": 0}),))

        fake = FakeProvider()
        self.addCleanup(fake.close)
        card = self._report("The east stair light is flickering badly.")
        mind = self._assemble(fake)
        out = worker.beat(self.conn, tenant_id=T1, understanding=mind, now=NOW)

        self.assertEqual(out["errors"], {})
        self.assertGreaterEqual(out["understanding"]["to_a_human"], 1)
        self.assertEqual(
            fake.connections, 0,
            "a card over the ratified ceiling still reached the provider")
        runs = self._runs(card)
        self.assertEqual([r[0] for r in runs], list(STEPS))
        for step, _m, _v, t_in, t_out, output in runs:
            self.assertEqual(output.get("cause"), "spend_ceiling", step)
            # An abstained run records NO tokens — it must add nothing to the
            # sum that gates the next pass.
            self.assertEqual((t_in, t_out), (None, None), step)


    def test_the_SPEND_CEILING_path_SURVIVES_HIS_OWN_PROMPT_BUILDER(self):
        """**THE RE-DOOR'S c9f0232 F5 — the branch that asks the builder for
        EIGHT PROMPTS AGAINST AN EMPTY CARD, driven through the production
        builder for the first time.**

        The ceiling refuses before any model call, and `ai_runs.prompt_hash`
        is NOT NULL, so `_run_pass` still asks the builder for all eight
        steps with `card_so_far = {}` — which is the truth (no step ran, so
        no step had a card so far). At `c9f0232` that raised `KeyError: 'u2'`
        inside the card-so-far renderer: the whole degraded path died on a
        campus that was over budget, and the witness above never saw it
        because it drives a SCRIPTED prompt source.

        On main `render_card_so_far` tolerates `{}` (it returns `""` on a
        falsy map) and NOTHING GUARDED THAT TOLERANCE. This is the guard:
        the ceiling path, `worker.assemble_understanding` with no
        `prompts_for` override — so the mind carries HIS builder — and the
        two things the branch promises, eight sealed `spend_ceiling`
        abstentions and a route to a named human.

        RED-first (2026-08-21, measured): with `render_card_so_far` given
        the sha's own shape — a direct `card_so_far['u2']` — the whole
        degraded pass dies before it seals anything and this fails on
        `[] != ['u1' … 'u8']`. (Merely deleting the `if not card_so_far:
        return ""` early exit does NOT redden it: the loop below is empty
        anyway. Named because a probe that proves nothing is worse than
        none, and the tolerance under witness here is the RENDERER'S as a
        whole, not that one line.)
        """
        with self.conn.cursor() as cur:
            cur.execute("SELECT value FROM spine.send_policy "
                        "WHERE policy_key = 'ai_spend_ceiling'")
            ratified = cur.fetchone()[0]

        def restore():
            with self.conn.cursor() as cur2:
                cur2.execute("UPDATE spine.send_policy SET value = %s "
                             "WHERE policy_key = 'ai_spend_ceiling'",
                             (json.dumps(ratified),))
        self.addCleanup(restore)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.send_policy SET value = %s "
                        "WHERE policy_key = 'ai_spend_ceiling'",
                        (json.dumps({**ratified, "usd_month": 0}),))

        fake = FakeProvider()
        self.addCleanup(fake.close)
        card = self._report("The annex door will not latch at all tonight.")
        with _key(FICTIONAL_KEY):
            mind = worker.assemble_understanding(
                self.conn, model=("fictional-sonnet", "alias"),
                window_at=lambda now: "business_hours",
                host="127.0.0.1", port=fake.port)
        # THE WHOLE POINT OF THE WITNESS, ASSERTED RATHER THAN ASSUMED: a
        # scripted stub here would make everything below true of a fixture.
        self.assertIs(
            mind.prompts_for, ratified_prompts,
            "the mind is not carrying HIS builder, so this witness measures "
            "a stub's tolerance of an empty card and not the product's")

        out = worker.beat(self.conn, tenant_id=T1, understanding=mind,
                          now=NOW)
        self.assertEqual(out["errors"], {})
        self.assertEqual(
            fake.connections, 0,
            "a card over the ratified ceiling still reached the provider")
        runs = self._runs(card)
        self.assertEqual(
            [r[0] for r in runs], list(STEPS),
            "the degraded path did not seal all eight steps through his "
            "builder — the empty card-so-far is not being tolerated")
        for step, _m, _v, t_in, t_out, output in runs:
            self.assertEqual(output.get("cause"), "spend_ceiling", step)
            self.assertEqual((t_in, t_out), (None, None), step)
        # …AND IT REACHES A HUMAN. The machine binding its own power is only
        # honest if it then tells a person (§5.1a).
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.events WHERE tenant_id=%s "
                        "AND card_id=%s AND literal='understand.pipeline_"
                        "degraded'", (T1, card))
            sealed = cur.fetchone()
        self.assertIsNotNone(sealed, "no degraded seal for the ceiling pass")
        self.assertTrue(
            sealed[0]["needs_operator"],
            "the over-budget card was not routed to a named human — the "
            "machine bound its own power and told nobody")
        self.assertEqual(sorted(sealed[0]["cause"]), ["spend_ceiling"])

    # ── THE WIRE · the end state, and it is the arc's whole claim ────────
    def test_the_machine_is_ONE_ENV_VAR_from_THINKING_and_is_NOT_thinking(self):
        """**THE CROWN. Both halves, and neither is worth anything alone.**

        For the whole life of this repo the mind has been honest-idle for
        FOUR reasons, and `understanding_gaps` named them: the funded key,
        the prompts, the per-step model, the campus's window clock. Three
        of those were rows and knobs. **One was his hand** — *"the prompt
        is what the model is TOLD about a real person's report"*, and
        `worker.py` said in so many words that writing eight *"is not a gap
        a machine may fill"*.

        He wrote nine (`A40-PROMPT-RAT 2026-08-15`, all ratified as
        drafted). So this witness asserts the state that ruling produced:

          **(a) THE GAP LIST NO LONGER NAMES `prompts`.** With a model and
          a window supplied and no key in the environment, the ONE thing
          missing is the funded key. Not "among the things missing" —
          `assertEqual` on the whole list, because the claim is that the
          machine is ONE environment variable from thinking, and a list
          with a second item would make that sentence false.

          **(b) AND IT IS PROVABLY NOT THINKING.** The assembler still
          returns `None`, the organ still reports `unconfigured`, the beat
          still drives nothing, and the card the reporter filed is STILL
          SITTING ON `received` — untouched, not half-understood. C3-1a's
          condition, kept: *"unconfigured honesty preserved until his
          funded key lands in the environment."*

          **(c) THE MIND IT WOULD ASSEMBLE CARRIES HIS TEXTS**, with no
          override anywhere — `prompts_for` IS `understand/prompts.py`'s
          builder, so the thing one variable away is the machine reading
          the words he ratified and not a stub that happens to be wired.

          **(d) AND IT STILL CANNOT REACH A MODEL FROM A TEST.** The
          process-wide socket tripwire (`tests/__init__.py`) refuses any
          connect that leaves this machine, so (c)'s bundle is inert here
          by construction — asserted through the REAL assembled call, not
          by reading the source.
        """
        model, window = ("fictional-sonnet", "alias"), (lambda now: "business_hours")
        card = self._report("The Loop Hall door will not open.")

        with _key(None):
            self.assertEqual(
                worker.understanding_gaps(self.conn, model=model,
                                          window_at=window),
                [KEY_ENV],
                "THE MACHINE IS NOT ONE ENV VAR FROM THINKING. Every "
                "ingredient but the founder's funded key is now lawful — "
                "his nine texts closed the last one a machine could not")
            self.assertIsNone(
                worker.assemble_understanding(self.conn, model=model,
                                              window_at=window),
                "the assembler built a mind with no funded key")
            out = worker.beat(self.conn, tenant_id=T1, understanding=None,
                              now=NOW)

        self.assertEqual(out["understanding"], {"unconfigured": (
            "understanding (call · prompts · model · release · breaker)")})
        self.assertEqual(out["errors"], {})
        self.assertEqual(
            self._card_state(card)[0], "received",
            "the card must be UNTOUCHED: an idle mind that had moved a "
            "card would be a machine claiming work it did not do")

        fake = FakeProvider()
        self.addCleanup(fake.close)
        with _key(FICTIONAL_KEY):
            mind = worker.assemble_understanding(
                self.conn, model=model, window_at=window,
                host="127.0.0.1", port=fake.port)
        self.assertIsNotNone(mind)
        self.assertIs(
            mind.prompts_for, ratified_prompts,
            "the assembled mind must carry HIS builder — a default that "
            "quietly resolved to a stub would make (a) a lie")

        with _key(FICTIONAL_KEY):
            astray = worker.assemble_understanding(
                self.conn, model=model, window_at=window)
        with self.assertRaises(RuntimeError) as caught:
            astray.call("u1", "prompt for u1", lambda: None)
        self.assertIn("MAY NOT LEAVE THIS MACHINE", str(caught.exception))

    # ── D-7's walk, in helpers — MOVED WHOLE from the ending below so U11i's
    # return (the test after it) walks the same card the same way; every
    # assertion rides along unchanged.
    def _authority(self):
        """The local test authority (`openssl`): its signer, and its pinned
        CA as bytes and as the path the standalone verifier is handed."""
        import shutil
        import tempfile

        from packages.spine.tests.test_proof_export import _generate_local_tsa

        tsa = tempfile.mkdtemp(prefix="libration-terminal-tsa-")
        self.addCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        ca_path = os.path.join(tsa, "ca.crt")
        with open(ca_path, "rb") as f:
            ca = f.read()
        return sign, ca, ca_path

    def _tuple_of(self, card_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, resolve, protect FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (T1, card_id))
            return cur.fetchone()

    def _to_the_gate(self, text):
        """One card from a member's report to `(active, verified_resolved,
        protect_complete)` — every human act a route — and its notice."""
        from packages.spine.workorder.contract import PollResult
        from packages.spine.workorder.store import record_poll

        # ── TO THE GATE: report, beat, sign, beat, resolve, assign, ack,
        # the work closed, the clock answered, the work attested.
        card = self._report(text)
        self.assertEqual(self._beat(wire=FakeWire())["errors"], {})
        notice, _ = self._notice_of(card)
        self._sign_in()
        digest = next(
            n["rendering_hash"]
            for n in self.client.get(
                f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == notice
        )
        self.assertEqual(self.client.post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "the east corridor must be told",
                  "rendering_hash": digest}).status_code,
            200)
        self.assertEqual(self._beat(wire=FakeWire())["errors"], {})
        ended = self.client.post(
            f"/api/console/notices/{notice}/resolve",
            json={"reason": "power is back and the exit signs are lit"})
        self.assertEqual(ended.status_code, 200, ended.text)
        assigned = self.client.post(f"/api/console/cards/{card}/assign",
                                    json={"assignee_ref": SEAT,
                                          "ack_minutes": 30})
        self.assertEqual(assigned.status_code, 200, assigned.text)
        acked = self.client.post(
            f"/api/console/assignments/"
            f"{assigned.json()['assignment_id']}/acknowledge", json={})
        self.assertEqual(acked.status_code, 200, acked.text)
        [(wo_id, _, _)] = self._work_orders_of(card)
        record_poll(self.conn, tenant_id=T1, wo_id=wo_id,
                    result=PollResult(their_ref=wo_id, status="closed"))
        for task in self.client.get("/api/console/stale").json()["tasks"]:
            if task["card_id"] == card:
                answered = self.client.post(
                    f"/api/console/stale/{task['task_id']}/resolve",
                    json={"reason": "assigned and acknowledged at the seat"})
                self.assertEqual(answered.status_code, 200, answered.text)
        attested = self.client.post(
            f"/api/console/cards/{card}/attest-verification",
            json={"reason_code":
                  "effect_requires_instrumented_or_regulated_test",
                  "evidence": "the corridor panel was load-tested; every "
                              "exit sign reads lit on battery and mains",
                  "override_reason": "no sample send exists yet; the fix "
                                     "is proven on the panel, not by asking"})
        self.assertEqual(attested.status_code, 200, attested.text)
        with self.conn.cursor() as cur:
            # D-6's law, read off the rows BEFORE the stand-in writes it.
            cur.execute("SELECT status FROM spine.audiences WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            self.assertEqual({s for (s,) in cur.fetchall()}, {"served"})
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            self.assertEqual({s for (s,) in cur.fetchall()},
                             {"notice_resolved"})
            cur.execute("UPDATE spine.cards SET protect = 'protect_complete' "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "AND protect <> 'protect_complete'", (T1, card))
        self.assertEqual(self._tuple_of(card),
                         ("active", "verified_resolved", "protect_complete"))
        return card, notice

    def _one_authority(self, sign):
        from packages.spine.store.anchor import checkpoint_card

        # ── ONE AUTHORITY OVER THE CAMPUS. The export carries the WHOLE
        # tenant (`proof/export.py`), and this class's cadence leg anchored
        # cards with a FAKE signer (`b"fake-token"`) that no pinned
        # authority verifies — measured, the ending then HOLDS at
        # `timestamp` naming one of them, which is the organ refusing
        # correctly. So every card is re-anchored under the local authority
        # first: `checkpoint_card` is additive (a new proof, never an edit),
        # and a verifier judges the last checkpoint the export lists for a
        # root.
        with self.conn.cursor() as cur:
            cur.execute("SELECT DISTINCT card_id::text FROM spine.events "
                        "WHERE tenant_id = %s AND card_id IS NOT NULL", (T1,))
            campus = [c for (c,) in cur.fetchall()]
        for other in campus:
            checkpoint_card(self.conn, tenant_id=T1, card_id=other, sign=sign)

    def _skeptic(self, card, ca_path):
        """The route's export of `card`, verified by the standalone verifier
        in its own process with the CA and the head pinned. Returns the
        verified events in seal order."""
        import shutil
        import subprocess
        import tempfile

        from packages.spine.tests.test_third_party_verifier import VERIFIER

        with self.conn.cursor() as cur:
            cur.execute("SELECT head_seq, head_hash FROM spine.chain_state "
                        "WHERE tenant_id = %s", (T1,))
            head_seq, head_hash = cur.fetchone()

        # ── THE SKEPTIC: the route's bytes, a file, another process.
        self._sign_in()
        capture_before = capture.before_response(self, T1)
        served = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(served.status_code, 200, served.text)
        capture.response(self, "primary", served, ca_path, capture_before)
        d = tempfile.mkdtemp(prefix="libration-terminal-proof-")
        self.addCleanup(shutil.rmtree, d, True)
        path = os.path.join(d, "proof.json")
        with open(path, "wb") as f:
            f.write(served.content)
        capture.before_invocation(self, "primary", [sys.executable, VERIFIER, path, '--ca', ca_path, '--head', f'{head_seq}:{bytes(head_hash).hex()}'])
        skeptic = subprocess.run(
            [sys.executable, VERIFIER, path, "--ca", ca_path,
             "--head", f"{head_seq}:{bytes(head_hash).hex()}"],
            capture_output=True, text=True, timeout=600)
        capture.invocation(self, "primary", skeptic)
        self.assertEqual(skeptic.returncode, 0,
                         skeptic.stdout + skeptic.stderr)
        self.assertTrue(skeptic.stdout.startswith("GREEN:"), skeptic.stdout)
        self.assertIn("head pinned and reached", skeptic.stdout)
        with open(path, encoding="utf-8") as f:
            return sorted(json.load(f)["events"], key=lambda e: e["seq"])

    # ── D-7 · THE ENDING ─────────────────────────────────────────────────
    def test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT(
            self):
        """**D-7 (`evidence/maps/skeleton-critical-path-2026-09-24.md`): a
        card reaches `resolved` through the terminal organ alone, and only
        over an export a skeptic verifies.** One card walks from a member's
        report to `(active, verified_resolved, protect_complete)`; a beat
        with no pinned authority moves nothing; the next beat, with the local
        test authority and its CA, ends it at `resolved`; the ROUTE's export,
        written to a file, is verified by the standalone verifier in its own
        process with the CA and the head pinned; and this card's story is in
        that verified chain, in order.

        **WHICH SIDE OF THE LINE.** Every human act is a route (approve,
        resolve, assign, acknowledge, answer the clock, attest) and every
        machine act is a beat — except three, named: the CMMS's `closed`
        arrives through `record_poll` (the seam a Phase-2 tracker calls; no
        production caller yet); the protect axis is WRITTEN once, after
        D-6's law is read true off the rows — where D-6's movers are absent
        (U11d's `complete_protect`) nothing moves protect off
        `impact_assessing`, and where they are present the notice's resolve
        already wrote the same value and the write changes nothing; and the
        campus is re-anchored under the one pinned authority (its comment
        says why).
        """
        sign, ca, ca_path = self._authority()
        tuple_of = self._tuple_of

        card, _ = self._to_the_gate(
            "The east corridor of Loop Hall lost power and the exit signs are "
            "dark.")

        # ── NO PINNED AUTHORITY: the organ is `unconfigured`, nothing moves.
        blind = worker.beat(self.conn, tenant_id=T1, adapter=FakeWire(),
                            sign=sign, now=NOW)
        self.assertEqual(blind["errors"], {})
        self.assertEqual(set(blind["terminal"]), {"unconfigured"})
        self.assertEqual(tuple_of(card),
                         ("active", "verified_resolved", "protect_complete"),
                         "the terminal moved a card with no authority to "
                         "verify its export against")

        self._one_authority(sign)

        # ── THE ENDING: one beat, the signer and its pinned CA.
        out = worker.beat(self.conn, tenant_id=T1, adapter=FakeWire(),
                          sign=sign, trusted_ca_pem=ca, now=NOW)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["terminal"], {"resolved": 1, "returned": 0, "held": []})
        self.assertEqual(tuple_of(card),
                         ("resolved", "verified_resolved", "protect_complete"))
        [final] = self._payloads(card, "card.proof_finalized")
        self.assertRegex(final["export_sha256"], "^[0-9a-f]{64}$")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.checkpoints WHERE "
                        "tenant_id = %s AND checkpoint_id = %s",
                        (T1, final["checkpoint_id"]))
            self.assertEqual(cur.fetchone()[0], 1)
            # folded AND under a leaf: the ending is itself anchored.
            cur.execute(
                "SELECT count(*) FROM spine.events e JOIN spine.card_merkle "
                "m ON m.tenant_id = e.tenant_id AND m.event_id = e.event_id "
                "WHERE e.tenant_id = %s AND e.card_id = %s "
                "AND e.literal = 'card.proof_finalized'", (T1, card))
            self.assertEqual(cur.fetchone()[0], 1)

        events = self._skeptic(card, ca_path)

        # ── THE STORY, IN ORDER, ON THIS CARD, IN THE VERIFIED CHAIN.
        this_card = [e["literal"] for e in events if e["card_id"] == card]
        rest = list(this_card)
        for literal in ("report.received", "understand.pipeline_completed",
                        "route.resolved", "workorder.linked",
                        "notice.approved", "notice.dispatched",
                        "notice.resolved", "assign.assigned",
                        "assign.acknowledged", "workorder.closed",
                        "verification.class_selected",
                        "verification.confirmed", "card.proof_finalized"):
            self.assertIn(literal, rest,
                          f"the verified chain does not carry {literal!r} "
                          f"AFTER the acts before it, ON THIS CARD "
                          f"({this_card})")
            rest = rest[rest.index(literal) + 1:]
        self.assertIn(("card.proof_finalized", "system_job",
                       "worker.terminal"),
                      {(e["literal"], e["actor_type"], e["actor_ref"])
                       for e in events if e["card_id"] == card})

    # ── U11i · THE RETURN ────────────────────────────────────────────────
    # NAMED to sort AFTER D-7 (door 4525 A2): this class shares one tenant,
    # and the organ's export and output are the tenant's, so a card this
    # journey left mid-story when a sabotage reddened it used to hold D-7's
    # exact output behind it. Running last, it can pollute nothing.
    def test_the_REOPENED_card_RETURNS_only_once_EVERY_CORRECTION_is_SERVED_and_its_HARMED_REACHED(  # noqa: E501
            self):
        """**U11i (door 4471 A4; cured under door 4525 B1/B2): a reopened
        card has an exit, the terminal organ's, and it waits for canon's
        whole condition.** §5.9's row (ARCHITECTURE.md:1443): *"every
        correction-notice terminal + confession-ordering guard satisfied →
        the card re-terminalizes … sealed `card.reterminalized
        {from_correction}`"*; the guard's terminal (ARCHITECTURE.md:1125-
        1130): *"each harmed recipient's correction reaches gateway-
        accepted-or-better, OR … a named human who accepts the last-inch
        task"*; X-11 makes the word a proof-gated commit.

        D-7's walk takes a card to `resolved`. Harm is found after it
        closed: a named human names one harmed resident on the resolved card
        and then reopens it — canon's own order (door 4525 B3). The
        beat WITH its pinned authority does not return it (nothing
        confessed). The confession is authorized and flies — and the
        resident's carrier REFUSES the number, so the last inch opens. A
        named human ends the confession: the card still HOLDS (B1), and the
        card's own read says why. A second harm correction is sealed while
        it is reopened, and a named human walks the first resident's last
        inch: the card HOLDS again, on the second correction (B2). That one
        is confessed, flies, reaches, and ends; the next beat returns the
        card to the base it left, naming BOTH corrections, over a
        checkpoint that verifies. The standalone verifier reads the route's
        export GREEN, in order.
        """
        sign, ca, ca_path = self._authority()
        card, notice = self._to_the_gate(
            "The west stair of Loop Hall is dark and its exit sign is out.")
        self._one_authority(sign)
        waiting = {"resolved": 0, "returned": 0, "held": []}

        def beat(wire=None, send_clock=None):
            out = worker.beat(self.conn, tenant_id=T1,
                              adapter=wire or FakeWire(), sign=sign,
                              trusted_ca_pem=ca, now=NOW,
                              send_clock=send_clock)
            self.assertEqual(out["errors"], {})
            return out["terminal"]

        def ledger(literal):
            return [e["event_id"] for e in self.client.get(
                f"/api/console/cards/{card}/ledger").json()["entries"]
                if e["literal"] == literal]

        def holds():
            """THE CARD'S OWN READ — `GET /cards/{id}/holds`, the read
            the console's Holds panel fetches — its `correction_holds`."""
            r = self.client.get(f"/api/console/cards/{card}/holds")
            self.assertEqual(r.status_code, 200, r.text)
            return [(h["correction_event_id"], h["notice_id"], h["reason"],
                     h["people"]) for h in r.json()["correction_holds"]]

        def confess(correction):
            confessed = self.client.post(
                f"/api/console/cards/{card}/confessions",
                json={"correction_event_id": correction,
                      "expiry": (datetime.now(timezone.utc)
                                 + timedelta(days=2)).isoformat()})
            self.assertEqual(confessed.status_code, 200, confessed.text)
            return self._notice_of(card, harm=True)[0]

        def end(confession, reason):
            ended = self.client.post(
                f"/api/console/notices/{confession}/resolve",
                json={"reason": reason})
            self.assertEqual(ended.status_code, 200, ended.text)

        def base():
            return self._tuple_of(card)[0]

        self.assertEqual(beat(), {"resolved": 1, "returned": 0, "held": []})
        self.assertEqual(self._tuple_of(card),
                         ("resolved", "verified_resolved", "protect_complete"))

        # ── HARM FOUND AFTER THE CARD CLOSED — canon's own order (ARCHITECTURE
        # .md:1442, door 4525 B3): a named human seals the correction on the
        # RESOLVED card, naming the resident our guidance harmed, and THEN
        # reopens it. The correction that caused the reopen must hold it.
        self._sign_in()
        first = self.client.post(
            f"/api/console/cards/{card}/corrections",
            json={"reason": "the notice named the west stair, which was "
                            "dark; a resident was sent down it",
                  "corrects_event_id": ledger("notice.approved")[0],
                  "corrects_notice_id": notice,
                  "harmed_recipients": [OKAFOR]})
        self.assertEqual(first.status_code, 200, first.text)
        reopened = self.client.post(
            f"/api/console/cards/{card}/reopen",
            json={"reason": "the notice sent residents to the dark stair"})
        self.assertEqual(reopened.status_code, 200, reopened.text)
        self.assertEqual(reopened.json()["prior_terminal"], "resolved")

        # ── F1a · UNSENT. Every slot ended at the terminal and nothing is
        # in flight, so the statespec's own guard already holds — and the
        # card must still wait: nothing has been confessed yet.
        self.assertEqual(beat(), waiting)
        self.assertEqual(base(), "reopened_for_correction",
                         "the beat returned a reopened card before its "
                         "correction was ever confessed")
        [c1] = ledger("correction.issued")
        self.assertEqual(holds(), [(c1, None, "awaiting_confession", 1)])

        # ── THE CONFESSION, and the harmed resident's carrier REFUSES it.
        # R6: a dead channel opens its last-inch task at once.
        one = confess(c1)
        refusing = FakeWire(refuse={EP[OKAFOR]})
        self.assertEqual(beat(refusing), waiting)  # F1c · in flight
        self.assertEqual(refusing.sent, [])
        self.assertEqual(self._notice_of(card, harm=True),
                         (one, "notice_active"))
        self.assertEqual(holds(), [(c1, one, "awaiting_confession", 1)])
        [task] = [e for e in self.client.get(
            "/api/console/escalations").json()["escalations"]
            if e["notice_id"] == one]
        self.assertEqual((task["member_ref"], task["notice_harm_correction"]),
                         (OKAFOR, True))

        # ── B1 · A NAMED HUMAN ENDS THE CONFESSION, and the harmed
        # resident is still unreached with the last inch open: the
        # correction has not completed, whatever the notice's state says.
        end(one, "the incident is over; the apology stands")
        self.assertEqual(beat(), waiting)
        self.assertEqual(base(), "reopened_for_correction",
                         "the card returned over a harmed resident nobody "
                         "reached and nobody has walked to")
        self.assertEqual(holds(), [(c1, one, "last_inch_open", 1)])

        # ── B2 · A SECOND HARM CORRECTION while reopened, and a named
        # human walks the first resident's last inch.
        second = self.client.post(
            f"/api/console/cards/{card}/corrections",
            json={"reason": "a second resident took the same stair",
                  "corrects_event_id": ledger("notice.approved")[0],
                  "corrects_notice_id": notice,
                  "harmed_recipients": [TAM]})
        self.assertEqual(second.status_code, 200, second.text)
        walked = self.client.post(
            f"/api/console/escalations/{task['task_id']}/resolve",
            json={"reason": "reached the resident by phone at the desk"})
        self.assertEqual(walked.status_code, 200, walked.text)
        self.assertEqual(beat(), waiting)
        self.assertEqual(base(), "reopened_for_correction",
                         "the card returned over a sealed harm correction "
                         "that was never confessed")
        c1_again, c2 = ledger("correction.issued")
        self.assertEqual(c1_again, c1)
        self.assertEqual(holds(), [(c2, None, "awaiting_confession", 1)])

        # ── THE SECOND CONFESSION flies and ends; a named human walks the
        # resident: the return. Since #512 (founder ruling 161) the
        # provider's accept is `dispatched`, not reach, and no carrier
        # report arrives on the fake wire: the confession flies with the
        # beat's send clock 31 minutes back, so the same beat's sweep opens
        # her follow-up, and a named human walks her (ruling 123 re-binding;
        # never a store-level carrier call).
        two = confess(c2)
        reaching = FakeWire()
        self.assertEqual(beat(reaching, send_clock=datetime.now(timezone.utc)
                              - timedelta(minutes=31)), waiting)
        self.assertEqual(reaching.sent, [EP[TAM]])
        [tam] = [e for e in self.client.get(
            "/api/console/escalations").json()["escalations"]
            if e["notice_id"] == two]
        self.assertEqual((tam["member_ref"], tam["reason"]),
                         (TAM, "unreached_timeout"))
        walked = self.client.post(
            f"/api/console/escalations/{tam['task_id']}/resolve",
            json={"reason": "told the second resident at the hall desk"})
        self.assertEqual(walked.status_code, 200, walked.text)
        end(two, "the second resident was told")
        self.assertEqual(beat(), {"resolved": 0, "returned": 1, "held": []})
        with self.conn.cursor() as cur:
            # the base it left, every track as the reopen kept it, and no
            # origin left behind (0003's I7)
            cur.execute("SELECT base, resolve, protect, overlay, "
                        "prior_terminal FROM spine.cards WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            self.assertEqual(cur.fetchone(),
                             ("resolved", "verified_resolved",
                              "protect_complete", "none", None))
            [back] = self._payloads(card, "card.reterminalized")
            self.assertEqual(back["from_correction"], [c1, c2])
            self.assertEqual(back["prior_terminal"], "resolved")
            self.assertRegex(back["export_sha256"], "^[0-9a-f]{64}$")
            # A4: the checkpoint the return names exists, over this card
            cur.execute(
                "SELECT count(*) FROM spine.checkpoints c JOIN spine.events "
                "e ON e.tenant_id = c.tenant_id AND e.seq = c.seq_from "
                "WHERE c.tenant_id = %s AND c.checkpoint_id = %s "
                "AND e.card_id = %s", (T1, back["checkpoint_id"], card))
            self.assertEqual(cur.fetchone()[0], 1,
                             "the return names no checkpoint over this card")
        self.assertEqual(holds(), [])
        self.assertEqual(beat(), waiting,
                         "a returned card is still read as returning")

        # ── THE SKEPTIC, and the story in order on this card.
        events = self._skeptic(card, ca_path)
        this_card = [e for e in events if e["card_id"] == card]
        rest = [e["literal"] for e in this_card]
        for literal in ("card.proof_finalized", "correction.issued",
                        "card.reopened", "notice.approved",
                        "notice.dispatched", "restore_reach.opened",
                        "notice.resolved", "correction.issued",
                        "restore_reach.resolved", "notice.approved",
                        "notice.dispatched", "notice.resolved",
                        "card.reterminalized"):
            self.assertIn(literal, rest,
                          f"the verified chain does not carry {literal!r} "
                          f"AFTER the acts before it, ON THIS CARD")
            rest = rest[rest.index(literal) + 1:]
        # the humans' own record stands under their names, and the return
        # is the machine's, pointing back at both corrections
        acts = {(e["literal"], e["actor_type"], e["actor_ref"])
                for e in this_card}
        for act in (("card.reopened", "human", SEAT),
                    ("correction.issued", "human", SEAT),
                    ("restore_reach.resolved", "human", SEAT),
                    ("card.reterminalized", "system_job", "worker.terminal")):
            self.assertIn(act, acts)
        [verified] = [e["payload"] for e in this_card
                      if e["literal"] == "card.reterminalized"]
        self.assertEqual(verified["from_correction"], [c1, c2])


def _boom(*_args, **_kwargs):
    raise RuntimeError("the sweep died")


class QuietWindowHoldsAtEveryCampusMinute(unittest.TestCase):
    """No database: the window the quiet-hours leg writes holds a routine
    notice, asked of the product's own planner.

    The leg writes `_quiet_window_covering(now)`. On the next beat, dispatch
    passes the send clock to `run_send`. `MARGIN` stands for that gap, and it
    stays under 30 seconds: from 30 on, 23:59:30 plus it falls on the next
    day, which a fixed window holds, and this test could no longer tell the
    two windows apart. The instants are the ones a fixed window gets wrong
    or a calendar makes odd: campus 23:59:30 on a daylight-time night and
    on a standard-time night, the minute an exclusive end leaves outside
    `00:00`-`23:59`; and 01:30 on 2026-11-01 before and after the clocks go
    back, the hour the campus clock shows twice."""

    MARGIN = timedelta(seconds=5)
    INSTANTS = ("2026-10-27T06:59:30+00:00", "2026-11-03T07:59:30+00:00",
                "2026-11-01T08:30:00+00:00", "2026-11-01T09:30:00+00:00")

    def test_the_window_holds_a_routine_notice_at_each_instant(self):
        for iso in self.INSTANTS:
            instant = datetime.fromisoformat(iso)
            window = _quiet_window_covering(instant)
            with self.subTest(instant=iso, window=window):
                [plan] = plan_channels(
                    urgency="routine", safety_adjacent=False,
                    channels=("sms",), tenant_timezone=CAMPUS_TZ,
                    quiet_hours=window, cascade_window_minutes=15,
                    now=instant + self.MARGIN)
                self.assertFalse(plan.refused, plan.reason)
                self.assertIsNotNone(
                    plan.deferred_until,
                    "the window does not hold a routine notice at this "
                    "instant, so the leg's quiet beat would send")


if __name__ == "__main__":
    unittest.main()
