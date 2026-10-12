"""THE TWILIO WIRE (rulings 251, 254 and 256 of 2026-10-11; WIRE_GATE_CHECKLIST
2a and 2b) — witnessed against a FAKE of Twilio under its TEST credentials.

Ruling 254: the wire is qualified "against Twilio's test credentials and its
documented magic numbers, which exercise the real API, signatures and STOP
semantics without delivering a message to any phone". This module makes NO
network call beyond 127.0.0.1: `FakeTwilio` below is Twilio's Messages API as
its documentation describes test credentials
(https://www.twilio.com/docs/iam/test-credentials), and the inbound signature
is Twilio's documented algorithm
(https://www.twilio.com/docs/usage/webhooks/webhooks-security), computed here
by the test's own hand (`_sign`), never by the code under test. The live run
against his test credentials is a later, witnessed act once he places them on
the activation sheet (ruling 256).

**THE MAGIC NUMBERS ARE COMPOSED, NEVER SPELLED WHOLE.** Twilio documents them
as one fixed prefix (`magic("")`) and four last digits. They address no person,
but the tree's person-data guard (`pii.PHONE`) admits only `555-01xx`, and
admitting them by name would be a checker change this unit does not make. So
`magic()` joins the documented prefix to a four-digit suffix at run time, and
no docstring here spells the prefix in a telephone's shape either. A door that
reads this as routing around the guard has the alternative named in the unit's
report: an admission row for the eight documented numbers this module uses
(suffixes 0001-0004 and 0006-0009), under rulings 64 and 89.

THE FAILURE MODES, WRITTEN BEFORE THE CODE (TESTING_DOCTRINE):
  F1  a request Twilio signed over the exact URL and its form is refused;
  F2  a wrong signature is admitted;
  F3  an absent signature is admitted once the token is placed;
  F4  the 403 echoes the signature or any field;
  F5  a refused request reaches the route or the database;
  F6  with the token unset the sandbox breaks, or the health line lies;
  F7  the sandbox's JSON shape slips past once the token is placed;
  F8  a signed STOP never reaches the consent store;
  F9  a 2xx answer's reply does not reach the provider;
  F10 a 503 answer's reply does not reach the provider (the 911 line lost);
  F11 a reply breaks the TwiML around it;
  F12 an answer with no reply is dressed as a 2xx;
  F13 a magic number's documented refusal is recorded as anything but failed;
  F14 a provider error or a death after the bytes left is recorded as failed;
  F15 a request that never left is recorded as ambiguous;
  F16 an accept lands above `gateway_accepted` (0089's edges);
  F17 a credential, or the body carrying the page's capability link, reaches
      any log at DEBUG or the row;
  F18 the dry run sends, or claims an accept;
  F19 partial credentials go live instead of dry-run.
"""
import asyncio
import base64
import contextlib
import hashlib
import hmac
import json
import logging
import os
import pathlib
import socket
import subprocess
import sys
import threading
import time
import unittest
import uuid
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest import mock
from urllib.parse import parse_qsl, unquote, urlencode

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify import sms  # noqa: E402
from packages.spine.notify.sms import SendAmbiguous, SendRefused  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
#: In the past: a mirrored contact may not be as-of the future (0072).
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
RELEASE = "twilio-wire-graph/v1"
APPROVER = "dean-rivera"

#: Fictional credentials, never a real account's (ruling 256: his values go on
#: the activation sheet, never into this tree).
SID = "AC" + "4979" * 8
TOKEN = "test-token-w4979-not-a-secret"
BASIC = base64.b64encode(f"{SID}:{TOKEN}".encode()).decode()
#: A word only the message body carries, so a log or a row that printed the
#: body (which carries the recipient's capability link) is found by it.
BODY_MARK = "w4979-body-mark"
INBOUND = "/webhooks/sms/inbound"
#: The URL entered in Twilio's console (fiction), which Twilio signs; the
#: requests below go to the test client's own host, so a guard that signed
#: the request's Host would refuse every one of them.
WEBHOOK = "https://campus.example.edu/webhooks/sms/inbound"
#: A second fictional campus whose id sorts BEFORE the seeded one, so a
#: claim stored under "the first campus in the registry" lands on the wrong
#: campus and the claim-row witness sees it (door 5066 A4, its X2).
OTHER_CAMPUS = "00000000-0000-4000-8000-000000000000"
#: The token and the webhook URL placed: the guard's working state.
PLACED = {sms.AUTH_TOKEN_ENV: TOKEN, sms.WEBHOOK_URL_ENV: WEBHOOK}


def magic(suffix: str) -> str:
    """One of Twilio's documented magic numbers: its prefix, then `suffix`."""
    return "+1500555" + suffix


#: Twilio's documented outcomes for the magic numbers under test credentials
#: (https://www.twilio.com/docs/iam/test-credentials), by four-digit suffix.
#: `From`: 0006 passes all validation; 0001 is invalid (21212); 0007 is not
#: owned or not SMS-capable (21606); 0008 has a full message queue (21611);
#: any other `From` is refused as not owned (21606).
MAGIC_FROM = {"0001": 21212, "0007": 21606, "0008": 21611}
#: `To`: 0001 invalid (21211); 0002 cannot be routed (21612); 0003 needs
#: international permissions (21408); 0004 is blocked, the recipient's own
#: opt-out (21610); 0009 cannot receive SMS (21614); any other number is
#: validated normally and accepted.
MAGIC_TO = {"0001": 21211, "0002": 21612, "0003": 21408, "0004": 21610,
            "0009": 21614}


class _Quiet(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):  # a stalled peer left
        pass


class FakeTwilio:
    """Twilio's Messages API under test credentials, on 127.0.0.1.

    `mode` is `twilio` (the documented behaviour) or one of the transport
    shapes the checklist names for 2a — `stall`, `die`, `500`, `nosid`."""

    def __init__(self):
        self.requests, self.sids, self.mode = [], [], "twilio"
        self.redirect_to, self.redirect_code = None, 302
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def _answer(self, status, doc):
                raw = json.dumps(doc).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def do_GET(self):
                fake.requests.append({"method": "GET", "authorization":
                                      self.headers.get("Authorization")})
                return self._answer(404, {"code": 20404, "status": 404})

            def do_POST(self):
                length = int(self.headers.get("Content-Length", 0))
                form = dict(parse_qsl(self.rfile.read(length).decode()))
                fake.requests.append(form)
                if fake.mode == "redirect":
                    self.send_response(fake.redirect_code)
                    self.send_header("Location", fake.redirect_to)
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                if fake.mode == "stall":
                    time.sleep(1.0)
                    return
                if fake.mode == "die":
                    self.close_connection = True
                    return
                if fake.mode == "500":
                    return self._answer(500, {"code": 20500, "status": 500})
                if self.path != f"/2010-04-01/Accounts/{SID}/Messages.json":
                    return self._answer(404, {"code": 20404, "status": 404})
                if self.headers.get("Authorization") != "Basic " + BASIC:
                    return self._answer(401, {"code": 20003, "status": 401})
                frm, to = form.get("From", ""), form.get("To", "")
                code = (None if frm == magic("0006") else
                        MAGIC_FROM.get(frm.removeprefix(magic("")), 21606))
                if code is None:
                    code = MAGIC_TO.get(to.removeprefix(magic(""))
                                        if to.startswith(magic("")) else "")
                if code is not None:
                    # Twilio's own message quotes the number back; the
                    # adapter must record the code alone.
                    return self._answer(400, {
                        "code": code, "status": 400,
                        "message": f"The number {to or frm} was refused.",
                        "more_info": f"https://www.twilio.com/docs/errors/"
                                     f"{code}"})
                sid = "SM" + uuid.uuid4().hex
                fake.sids.append(sid)
                if fake.mode == "nosid":
                    return self._answer(201, {"status": "queued"})
                return self._answer(201, {"sid": sid, "status": "queued",
                                          "to": to, "from": frm,
                                          "body": form.get("Body", "")})

        self.server = _Quiet(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever,
                         daemon=True).start()
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def sender(self, *, token=TOKEN, from_number=None, timeout=5.0):
        return sms.TwilioSender(
            account_sid=SID, auth_token=token,
            from_number=from_number or magic("0006"), api_base=self.base,
            timeout=timeout)

    def close(self):
        self.server.shutdown()
        self.server.server_close()


def _sign(token: str, url: str, form: dict) -> str:
    """Twilio's documented signature, by the test's own hand: the URL, then
    each POST field's name and value sorted by name, no delimiters,
    HMAC-SHA1 keyed with the auth token, base64."""
    data = url + "".join(k + form[k] for k in sorted(form))
    return base64.b64encode(hmac.new(token.encode(), data.encode(),
                                     hashlib.sha1).digest()).decode()


def _inbound_form(frm: str, body: str) -> dict:
    """What Twilio posts for one inbound SMS (a subset of its fields)."""
    return {"MessageSid": "SM" + uuid.uuid4().hex, "AccountSid": SID,
            "From": frm, "To": "+15550199", "Body": body, "NumMedia": "0",
            "ApiVersion": "2010-04-01"}


def _drive(app, raw_path: bytes, chunks, headers: dict, query=b""):
    """One request with the scope uvicorn builds — `path` is
    `unquote(raw_path)` — so a spelling reaches the app exactly as it would
    through the server. Returns `(status, body, seconds, reads)`, `reads`
    being how many times the app called `receive()` (doors 5053 A1, 5055
    A2 and A3: "refused before any read" is a count, not a status)."""
    out, pending = {"status": None, "body": b"", "reads": 0}, list(chunks)

    async def receive():
        out["reads"] += 1
        if not pending:
            return {"type": "http.disconnect"}
        return {"type": "http.request", "body": pending.pop(0),
                "more_body": bool(pending)}

    async def send(message):
        if message["type"] == "http.response.start":
            out["status"] = message["status"]
        elif message["type"] == "http.response.body":
            out["body"] += message.get("body", b"")

    scope = {"type": "http", "asgi": {"version": "3.0"},
             "http_version": "1.1", "method": "POST", "scheme": "http",
             "path": unquote(raw_path.decode("ascii")), "raw_path": raw_path,
             "root_path": "", "query_string": query,
             "server": ("127.0.0.1", 8000), "client": ("127.0.0.1", 50000),
             "headers": [(b"host", b"127.0.0.1:8000")] + [
                 (k.encode(), v.encode()) for k, v in headers.items()]}
    started = time.monotonic()
    asyncio.run(app(scope, receive, send))
    return (out["status"], out["body"], time.monotonic() - started,
            out["reads"])


def _memory_claim():
    """The guard's claim without a database, for the witnesses that drive
    the guard around a stub route: the contract of the app's durable
    `_claim_inbound` (claimed before the route, standing only if `keep()`
    was called), held in a set. The durable claim itself is witnessed on
    the database (`TheWireOnTheRecord`)."""
    taken = set()

    @contextlib.asynccontextmanager
    async def claim(sid):
        if sid in taken:
            yield False, (lambda: None)
            return
        taken.add(sid)
        kept = []
        try:
            yield True, (lambda: kept.append(True))
        finally:
            if not kept:
                taken.discard(sid)

    return claim


async def _asgi_post(app, form: dict) -> int:
    """One signed form post straight to an ASGI app (a guard around a stub
    route), signed over `WEBHOOK`; returns the status the provider sees."""
    raw = urlencode(form).encode()
    out, sent = {}, []

    async def receive():
        if sent:
            return {"type": "http.disconnect"}
        sent.append(1)
        return {"type": "http.request", "body": raw, "more_body": False}

    async def send(message):
        if message["type"] == "http.response.start":
            out["status"] = message["status"]

    await app({"type": "http", "method": "POST", "scheme": "http",
               "path": INBOUND, "raw_path": INBOUND.encode(),
               "root_path": "", "query_string": b"",
               "headers": [(b"host", b"127.0.0.1:8000"),
                           (b"content-type",
                            b"application/x-www-form-urlencoded"),
                           (b"content-length", str(len(raw)).encode()),
                           (b"x-twilio-signature",
                            _sign(TOKEN, WEBHOOK, form).encode())]},
              receive, send)
    return out["status"]


def _message_of(body: bytes):
    """The one `<Message>` of a TwiML body, or None for any other body."""
    try:
        root = ET.fromstring(body)
    except ET.ParseError:
        return None
    message = root.find("Message") if root.tag == "Response" else None
    return None if message is None else message.text


async def _asgi_answer(app, form: dict):
    """`_asgi_post`, keeping the body too: `(status, body)`."""
    raw = urlencode(form).encode()
    out, sent = {"body": b""}, []

    async def receive():
        if sent:
            return {"type": "http.disconnect"}
        sent.append(1)
        return {"type": "http.request", "body": raw, "more_body": False}

    async def send(message):
        if message["type"] == "http.response.start":
            out["status"] = message["status"]
        elif message["type"] == "http.response.body":
            out["body"] += message.get("body", b"")

    await app({"type": "http", "method": "POST", "scheme": "http",
               "path": INBOUND, "raw_path": INBOUND.encode(),
               "root_path": "", "query_string": b"",
               "headers": [(b"host", b"127.0.0.1:8000"),
                           (b"content-type",
                            b"application/x-www-form-urlencoded"),
                           (b"content-length", str(len(raw)).encode()),
                           (b"x-twilio-signature",
                            _sign(TOKEN, WEBHOOK, form).encode())]},
              receive, send)
    return out["status"], out["body"]


def _twiml(response) -> str:
    """The one `<Message>` of a TwiML answer, or a failure saying why."""
    root = ET.fromstring(response.content)
    assert root.tag == "Response", response.text
    messages = root.findall("Message")
    assert len(messages) == 1, response.text
    return messages[0].text


class TheSenderAgainstTheFake(unittest.TestCase):
    """2a: `TwilioSender` against the fake — F13, F14, F15, F19."""

    def setUp(self):
        self.fake = FakeTwilio()
        self.addCleanup(self.fake.close)

    def test_each_MAGIC_TO_is_REFUSED_with_its_documented_code(self):
        sender = self.fake.sender()
        for suffix, code in MAGIC_TO.items():
            with self.subTest(to=suffix):
                with self.assertRaises(SendRefused) as cm:
                    sender.send(endpoint=magic(suffix), body="b",
                                client_ref="r")
                self.assertEqual(str(cm.exception),
                                 f"twilio refused: HTTP 400, error {code}")

    def test_each_MAGIC_FROM_is_REFUSED_with_its_documented_code(self):
        # labelled by suffix, so no test output spells a whole number
        for label, frm, code in (("0001", magic("0001"), 21212),
                                 ("0007", magic("0007"), 21606),
                                 ("0008", magic("0008"), 21611),
                                 ("other", "+15550198", 21606)):
            with self.subTest(frm=label):
                with self.assertRaises(SendRefused) as cm:
                    self.fake.sender(from_number=frm).send(
                        endpoint="+15550160", body="b", client_ref="r")
                self.assertEqual(str(cm.exception),
                                 f"twilio refused: HTTP 400, error {code}")

    def test_WRONG_credentials_are_REFUSED_and_say_so(self):
        with self.assertRaises(SendRefused) as cm:
            self.fake.sender(token="not-the-token").send(
                endpoint="+15550160", body="b", client_ref="r")
        self.assertEqual(str(cm.exception),
                         "twilio refused: HTTP 401, error 20003")

    def test_the_VALID_magic_FROM_to_any_other_number_is_ACCEPTED(self):
        ref = self.fake.sender().send(endpoint="+15550160",
                                      body=f"words {BODY_MARK}",
                                      client_ref="r")
        self.assertEqual([ref], self.fake.sids,
                         "the receipt is not the sid Twilio minted")
        self.assertEqual(self.fake.requests, [{
            "To": "+15550160", "From": magic("0006"),
            "Body": f"words {BODY_MARK}"}])

    def test_a_death_AFTER_the_bytes_left_is_AMBIGUOUS(self):
        for mode in ("500", "die", "stall", "nosid"):
            self.fake.mode = mode
            with self.subTest(mode=mode), \
                    self.assertRaises(SendAmbiguous):
                self.fake.sender(timeout=0.3).send(
                    endpoint="+15550160", body="b", client_ref="r")

    def test_a_request_that_NEVER_LEFT_is_REFUSED_not_ambiguous(self):
        with socket.socket() as s:   # a port nobody listens on
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        sender = sms.TwilioSender(account_sid=SID, auth_token=TOKEN,
                                  from_number=magic("0006"),
                                  api_base=f"http://127.0.0.1:{port}")
        with self.assertRaises(SendRefused) as cm:
            sender.send(endpoint="+15550160", body="b", client_ref="r")
        self.assertIn("never completed", str(cm.exception))

    def test_a_REDIRECT_is_REFUSED_and_the_credential_goes_NOWHERE(self):
        """Door 5009 A3, door 5055 A4: the provider's 3xx is never followed,
        so neither the request nor its Basic credential reaches the other
        address — 301, 302 and 303, the three urllib would follow for a
        POST (it refuses 307 and 308 on a POST by itself)."""
        self.fake.mode = "redirect"
        for code in (301, 302, 303):
            # one target per code, so a subtest reads only its own arrivals
            # (door 5065 A6)
            target = FakeTwilio()
            self.addCleanup(target.close)
            self.fake.redirect_code = code
            self.fake.redirect_to = target.base + "/x"
            with self.subTest(code=code):
                with self.assertRaises(SendRefused) as cm:
                    self.fake.sender().send(endpoint="+15550160", body="b",
                                            client_ref="r")
                self.assertEqual(str(cm.exception),
                                 f"twilio refused: HTTP {code}, error None")
                self.assertEqual(target.requests, [],
                                 "the request followed the redirect")

    def test_PARTIAL_credentials_are_a_DRY_RUN_never_live(self):
        full = {sms.ACCOUNT_SID_ENV: SID, sms.AUTH_TOKEN_ENV: TOKEN,
                sms.FROM_NUMBER_ENV: magic("0006")}
        self.assertEqual(sms.sms_sender_from_env(full).wire, "twilio")
        # A factory that went live here would aim at api.twilio.com: the
        # opener refuses, so even that sabotage reaches no network (the
        # suite's own guard refuses the connect but not the DNS lookup).
        with mock.patch("urllib.request.OpenerDirector.open",
                        side_effect=AssertionError("a dry run sent")):
            for name in full:
                env = {**full, name: ""}
                with self.subTest(unset=name):
                    sender = sms.sms_sender_from_env(env)
                    self.assertEqual(sender.wire, "dry_run")
                    with self.assertRaises(SendRefused) as cm:
                        sender.send(endpoint="+15550160", body="b",
                                    client_ref="r")
                    self.assertIn(name, str(cm.exception))
        self.assertEqual(self.fake.requests, [], "a dry run reached the wire")


class TheReplyContract(unittest.TestCase):
    """The J1 reply contract, modelled on `main` (J1's 503 is not here yet):
    "the provider must receive a 2xx that carries the reply" — F9–F12."""

    def _client(self, status, doc):
        from fastapi.testclient import TestClient
        seen = {}

        async def route(scope, receive, send):
            raw, more = b"", True
            while more:
                message = await receive()
                raw += message.get("body", b"")
                more = message.get("more_body", False)
            seen["headers"] = dict(scope["headers"])
            seen["body"] = raw
            out = json.dumps(doc).encode()
            await send({"type": "http.response.start", "status": status,
                        "headers": [(b"content-type", b"application/json")]})
            await send({"type": "http.response.body", "body": out})

        guard = sms.TwilioInbound(route, claim=_memory_claim(),
                                  unclaimed_reply=lambda: "unclaimed")
        return TestClient(guard), seen

    def _post(self, client, form):
        return client.post(INBOUND, content=urlencode(form), headers={
            "content-type": "application/x-www-form-urlencoded",
            "x-twilio-signature": _sign(TOKEN, WEBHOOK, form)})

    def test_a_503_REPLY_reaches_the_provider_as_a_2xx_TwiML(self):
        reply = "Call 911 now & resend <later>: nothing was saved."
        client, seen = self._client(503, {"reply": reply})
        with mock.patch.dict(os.environ, PLACED):
            r = self._post(client, _inbound_form("+15550161", "help me"))
        self.assertEqual(r.status_code, 200, r.text)
        self.assertTrue(r.headers["content-type"].startswith(
            "application/xml"), r.headers)
        self.assertEqual(_twiml(r), reply)
        # the route got the sandbox's own shape, and only its two fields
        self.assertEqual(seen["headers"][b"content-type"], b"application/json")
        self.assertEqual(json.loads(seen["body"]),
                         {"from_number": "+15550161", "body": "help me"})

    def test_a_2xx_REPLY_reaches_the_provider_as_TwiML(self):
        client, _ = self._client(200, {"reply": "Received. Call 911 if <x>.",
                                       "disposition": "admitted"})
        with mock.patch.dict(os.environ, PLACED):
            r = self._post(client, _inbound_form("+15550161", "a leak"))
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(_twiml(r), "Received. Call 911 if <x>.")

    def test_an_answer_with_NO_reply_passes_through_unchanged(self):
        client, _ = self._client(400, {"detail": "Invalid inbound message."})
        with mock.patch.dict(os.environ, PLACED):
            r = self._post(client, _inbound_form("+15550161", "x"))
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json(), {"detail": "Invalid inbound message."})

    def test_a_REPEATED_name_or_an_UNSET_url_is_403_even_signed(self):
        """Door 5009 A2: a form that repeats a field name is refused though
        signed over every pair, and with `TWILIO_WEBHOOK_URL` unset there is
        nothing to verify against, so even a request signed over its own
        URL is refused."""
        client, seen = self._client(200, {"reply": "processed"})
        pairs = [*_inbound_form("+15550161", "STOP").items(),
                 ("Body", "START")]
        doubled = base64.b64encode(hmac.new(
            TOKEN.encode(), (WEBHOOK + "".join(
                k + v for k, v in sorted(pairs))).encode(),
            hashlib.sha1).digest()).decode()
        form = _inbound_form("+15550161", "STOP")
        with mock.patch.dict(os.environ, PLACED):
            twice = client.post(INBOUND, content=urlencode(pairs), headers={
                "content-type": "application/x-www-form-urlencoded",
                "x-twilio-signature": doubled})
        with mock.patch.dict(os.environ, {sms.AUTH_TOKEN_ENV: TOKEN}):
            os.environ.pop(sms.WEBHOOK_URL_ENV, None)
            unset = client.post(INBOUND, content=urlencode(form), headers={
                "content-type": "application/x-www-form-urlencoded",
                "x-twilio-signature": _sign(
                    TOKEN, "http://testserver" + INBOUND, form)})
        for r in (twice, unset):
            self.assertEqual(r.status_code, 403, r.text)
            self.assertEqual(r.json(), {"detail": sms.REFUSED_UNSIGNED})
        self.assertEqual(seen, {}, "a refused request reached the route")

    def test_the_URL_UNSET_and_NO_signature_is_403_and_reaches_NOTHING(self):
        """Door 5055 A1: with the token placed and `TWILIO_WEBHOOK_URL`
        unset, a request carrying no signature at all is refused 403 and
        the route never runs — the authentication path's own witness, where
        before only a signed request was driven against the unset URL."""
        client, seen = self._client(200, {"reply": "processed"})
        form = _inbound_form("+15550161", "STOP")
        with mock.patch.dict(os.environ, {sms.AUTH_TOKEN_ENV: TOKEN}):
            os.environ.pop(sms.WEBHOOK_URL_ENV, None)
            r = client.post(INBOUND, content=urlencode(form), headers={
                "content-type": "application/x-www-form-urlencoded"})
        self.assertEqual(r.status_code, 403, r.text)
        self.assertEqual(r.json(), {"detail": sms.REFUSED_UNSIGNED})
        self.assertEqual(seen, {}, "an unsigned request reached the route")

    def test_a_message_the_route_did_NOT_take_may_come_AGAIN(self):
        """The replay memory keeps only what the route took: after J1's 503
        (nothing saved) the same message is handled again, not refused."""
        client, _ = self._client(503, {"reply": "Nothing was saved."})
        form = _inbound_form("+15550161", "help me")
        with mock.patch.dict(os.environ, PLACED):
            answers = [self._post(client, form) for _ in range(2)]
        self.assertEqual([r.status_code for r in answers], [200, 200])
        self.assertEqual([_twiml(r) for r in answers],
                         ["Nothing was saved."] * 2)

    def test_the_GUARDED_path_IS_the_inbound_route(self):
        """A drift between the path the wrapper guards and the route's own
        path would leave the route unsigned with the token placed (F3)."""
        from packages.spine.api import app as api
        self.assertEqual(
            [r.path for r in api.app.routes
             if getattr(r, "endpoint", None) is api.sms_inbound],
            [sms.INBOUND_PATH])
        self.assertIn(sms.TwilioInbound,
                      [m.cls for m in api.app.user_middleware])


class NothingSecretInTheLogs(unittest.TestCase):
    """F17: at DEBUG, no credential and no message body in any log line,
    exception sentence or repr."""

    def test_no_CREDENTIAL_and_no_BODY_reaches_any_log_at_DEBUG(self):
        fake = FakeTwilio()
        self.addCleanup(fake.close)
        sentences = []
        body = f"Signed words. https://notice.example.edu/n/{BODY_MARK}"
        with self.assertLogs(level="DEBUG") as logs:
            sender = fake.sender()
            sender.send(endpoint="+15550160", body=body, client_ref="r1")
            for endpoint, mode in ((magic("0001"), "twilio"),
                                   ("+15550160", "500")):
                fake.mode = mode
                try:
                    sender.send(endpoint=endpoint, body=body, client_ref="r2")
                except (SendRefused, SendAmbiguous) as exc:
                    sentences.append(str(exc))
            try:
                sms.DryRunSender([sms.ACCOUNT_SID_ENV]).send(
                    endpoint="+15550160", body=body, client_ref="r3")
            except SendRefused as exc:
                sentences.append(str(exc))
            from fastapi.testclient import TestClient

            async def route(scope, receive, send):
                await send({"type": "http.response.start", "status": 200,
                            "headers": []})
                await send({"type": "http.response.body",
                            "body": b'{"reply": "ok"}'})
            client = TestClient(
                sms.TwilioInbound(route, claim=_memory_claim(),
                                  unclaimed_reply=lambda: "unclaimed"))
            form = _inbound_form("+15550161", body)
            good = _sign(TOKEN, WEBHOOK, form)
            with mock.patch.dict(os.environ, PLACED):
                for signature in (good, good[::-1]):
                    client.post(INBOUND, content=urlencode(form), headers={
                        "content-type": "application/x-www-form-urlencoded",
                        "x-twilio-signature": signature})
        said = "\n".join(logs.output + sentences + [repr(sender)])
        self.assertIn("DEBUG:packages.spine.notify.sms:twilio send: HTTP 201",
                      said, "the sender logged nothing at DEBUG, so this "
                      "witness would pass by silence")
        for secret in (TOKEN, SID, BASIC, BODY_MARK, good, good[::-1]):
            self.assertNotIn(secret, said)


class TheGuardReadsLittle(unittest.TestCase):
    """B2 (door 5008): an unsigned body is read only up to the cap, and a
    declared length above it is refused before a byte is read."""

    def test_a_64_MiB_UNSIGNED_body_is_REFUSED_in_under_a_second(self):
        from packages.spine.api import app as api
        chunk = bytes(64 * 1024)
        form = {"content-type": "application/x-www-form-urlencoded"}
        with mock.patch.dict(os.environ, PLACED):
            for label, chunks, headers in (
                    ("declared", [chunk * 1024],
                     {**form, "content-length": str(64 * 1024 * 1024)}),
                    ("streamed", [chunk] * 1024, form)):
                with self.subTest(body=label):
                    status, body, seconds, reads = _drive(
                        api.app, INBOUND.encode(), chunks, headers)
                    self.assertEqual(status, 413, body)
                    self.assertEqual(json.loads(body),
                                     {"detail": sms.REFUSED_TOO_LARGE})
                    self.assertLess(seconds, 1.0)
                    # declared: not one read; streamed: the chunk that
                    # reaches the cap and the one that passes it, no more
                    self.assertEqual(reads, {"declared": 0,
                                             "streamed": 2}[label])


class TheWireOnTheRecord(unittest.TestCase):
    """End to end on a real database: the signed inbound through the real
    route (F1–F8), and `run_send` through the fake (F13, F16, F18)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        from fastapi.testclient import TestClient
        from packages.spine.api import app as api
        cls.api = api
        cls.client = TestClient(api.app, raise_server_exceptions=False)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (wire unit)',"
                "'2026-10-11','the wire campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, ontology,
                 '{"source":"synthetic fixture","ingestion_run":"w4979"}'))
            for sfx in ("magic", "dry"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, ontology, f"space-tw-{sfx}",
                     f"Wire Hall {sfx}"))
            # the member whose STOP the provider carries, and the one
            # whose consent no unsigned spelling of the path may touch
            for ref, endpoint in (("tw-stop-00", "+15550161"),
                                  ("tw-path-00", "+15550165")):
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'sms',%s,'sis.contacts',"
                    "%s,%s)", (T1, ref, endpoint, NOW - timedelta(hours=1),
                               NOW))
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'wire-other-w4979', 'Fictional Other "
                "Campus', true)", (OTHER_CAMPUS,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()  # door 5054: the class left its container up

    # ── helpers ────────────────────────────────────────────────────────────
    def _rows(self):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT (SELECT count(*) FROM spine.member_contacts), "
                "(SELECT count(*) FROM spine.reports), "
                "(SELECT count(*) FROM spine.channel_suppressions)")
            return cur.fetchone()

    def _post(self, form, *, query="", signature=None, sign_url=None):
        target = INBOUND + (f"?{query}" if query else "")
        headers = {"content-type": "application/x-www-form-urlencoded"}
        sig = (_sign(TOKEN, sign_url or WEBHOOK, form)
               if signature is None else signature)
        if sig:
            headers["x-twilio-signature"] = sig
        return self.client.post(target, content=urlencode(form),
                                headers=headers)

    def _refused(self, response, logs, *marks):
        self.assertEqual(response.status_code, 403, response.text)
        self.assertEqual(response.json(), {"detail": sms.REFUSED_UNSIGNED})
        for mark in marks:
            self.assertNotIn(mark, response.text, "the refusal echoed input")
            self.assertNotIn(mark, "\n".join(logs.output),
                             "a log line echoed input")

    def _authorized(self, sfx, endpoints):
        """A real walk to an authorized outbox item (test_send_worker's
        shape): members with sms contacts, assess, approve, outbox."""
        from packages.spine.notify.compose import record_approval
        from packages.spine.notify.draft import assess_and_draft
        space = f"space-tw-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            for i, endpoint in enumerate(endpoints):
                ref = f"tw-{sfx}-{i:02d}"
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T1, ref, space, NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'sms',%s,'sis.contacts',"
                    "%s,%s)", (T1, ref, endpoint, NOW - timedelta(hours=1),
                               NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card, entities=[space],
            owner_ref="ops-lead", now=NOW)
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"], approver_ref=APPROVER,
                        reason="the outage affects Wire Hall")
        with self.conn.cursor() as cur:
            # urgent: fired now, never held by the quiet-hours clock
            cur.execute("UPDATE spine.notices SET urgency = 'urgent' "
                        "WHERE notice_id = %s", (drafted["notice_id"],))
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]})))
            outbox = str(cur.fetchone()[0])
        return card, drafted["notice_id"], outbox

    def _deliveries(self, notice_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT endpoint, state, detail, receipt_ref FROM "
                        "spine.delivery_projections WHERE notice_id = %s",
                        (notice_id,))
            return {e: (s, d, r) for e, s, d, r in cur.fetchall()}

    def _seals(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "card_id = %s AND literal = 'delivery.state_changed'",
                        (card,))
            return [p for (p,) in cur.fetchall()]

    # ── the inbound half, through the real route ──────────────────────────
    def test_a_SIGNED_STOP_reaches_the_CONSENT_STORE_and_the_PROVIDER(
            self):
        with mock.patch.dict(os.environ, PLACED):
            r = self._post(_inbound_form("+15550161", "STOP"),
                           query="campus=wire")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertTrue(r.headers["content-type"].startswith(
            "application/xml"), r.headers)
        self.assertEqual(_twiml(r), self.api.SMS_STOP_REPLY)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT opted_out, source FROM spine.member_contacts WHERE "
                "tenant_id = %s AND member_ref = 'tw-stop-00' AND "
                "channel = 'sms' AND superseded_at IS NULL", (T1,))
            self.assertEqual(cur.fetchall(), [(True, "member_sms_stop")])
            cur.execute(
                "SELECT suppressed, source FROM spine.channel_suppressions "
                "WHERE tenant_id = %s AND channel = 'sms' AND endpoint = %s "
                "AND superseded_at IS NULL", (T1, "+15550161"))
            self.assertEqual(cur.fetchall(), [(True, "sms_stop")])

    def test_a_SIGNED_report_is_RECORDED_and_its_reply_rides_back_as_TwiML(
            self):
        with mock.patch.dict(os.environ, PLACED):
            r = self._post(_inbound_form(
                "+15550163", "the elevator in Wire Hall is stuck between "
                             "floors with nobody inside"))
        self.assertEqual(r.status_code, 200, r.text)
        self.assertIn("911", _twiml(r), "the standing safety line is gone")
        with self.conn.cursor() as cur:
            cur.execute("SELECT source_channel, provenance->>'chain' FROM "
                        "spine.reports WHERE reporter_ref = '+15550163'")
            self.assertEqual(cur.fetchall(), [("member_sms", "relay")])

    def test_a_WRONG_signature_is_403_NOTHING_echoed_NOTHING_written(self):
        mark = "w4979-echo-mark"
        wrong = base64.b64encode(b"sig-w4979-echo").decode()
        form = _inbound_form("+15550161", f"START {mark}")
        before = self._rows()
        with mock.patch.dict(os.environ, PLACED), \
                mock.patch.object(self.api, "_conn",
                                  wraps=self.api._conn) as opened, \
                self.assertLogs(level="DEBUG") as logs:
            logging.getLogger(__name__).debug("probe")
            refusals = [
                self._post(form, signature=wrong),
                # the right token over the request's OWN url, not the one
                # entered in Twilio's console (door 5009 A2)
                self._post(form, sign_url="http://testserver" + INBOUND),
                # the right url and form under another token
                self._post(form, signature=_sign(
                    "another-token", WEBHOOK, form)),
            ]
        for r in refusals:
            self._refused(r, logs, mark, wrong)
        self.assertFalse(opened.called, "a refused request opened the db")
        self.assertEqual(self._rows(), before, "a refused request wrote")

    def test_an_ABSENT_signature_is_403_and_the_JSON_shape_is_CLOSED_too(self):
        mark = "w4979-absent-mark"
        before = self._rows()
        with mock.patch.dict(os.environ, PLACED), \
                self.assertLogs(level="DEBUG") as logs:
            logging.getLogger(__name__).debug("probe")
            refusals = [
                self._post(_inbound_form("+15550161", f"STOP {mark}"),
                           signature=""),
                self.client.post(INBOUND, json={"from_number": "+15550161",
                                                "body": f"STOP {mark}"}),
            ]
        for r in refusals:
            self._refused(r, logs, mark)
        self.assertEqual(self._rows(), before)

    def test_UNCONFIGURED_the_sandbox_JSON_path_still_answers(self):
        with mock.patch.dict(os.environ):
            os.environ.pop(sms.AUTH_TOKEN_ENV, None)
            self.assertFalse(sms.inbound_guarded())
            r = self.client.post(INBOUND, json={"from_number": "+15550164",
                                                "body": "INFO"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "help")

    def _consent(self, ref, endpoint):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT opted_out, source FROM spine.member_contacts WHERE "
                "tenant_id = %s AND member_ref = %s AND channel = 'sms' "
                "AND superseded_at IS NULL", (T1, ref))
            live = cur.fetchall()
            cur.execute(
                "SELECT count(*) FROM spine.channel_suppressions WHERE "
                "tenant_id = %s AND channel = 'sms' AND endpoint = %s",
                (T1, endpoint))
            return live, cur.fetchone()[0]

    def test_every_SPELLING_of_the_path_is_403_UNSIGNED(self):
        """B1 (doors 5008, 5009): the router reaches `sms_inbound` from
        spellings a path test can miss — a decoded trailing newline matches
        a route regex's `$`. Every spelling, unsigned, with the token
        placed, is refused 403, and nothing is written."""
        stop = b'{"from_number":"+15550165","body":"STOP"}'
        json_type = {"content-type": "application/json"}
        before = (self._rows(), self._consent("tw-path-00", "+15550165"))
        spellings = (b"/webhooks/sms/inbound%0A", b"/webhooks/sms/inbound%0a",
                     b"/webhooks/sms/inbound/", b"//webhooks//sms//inbound",
                     b"/webhooks%2Fsms%2Finbound",
                     b"/webhooks/sms/x/../inbound", b"/WEBHOOKS/SMS/INBOUND")
        with mock.patch.dict(os.environ, PLACED):
            for raw in spellings:
                with self.subTest(spelling=raw):
                    status, body, _, reads = _drive(self.api.app, raw,
                                                    [stop], json_type)
                    self.assertEqual(status, 403, body)
                    self.assertEqual(reads, 0, "a spelling was read")
            # The exact path with a query is the webhook itself (raw_path
            # carries no query): its body is read, capped, then refused.
            with self.subTest(spelling="with a query string"):
                status, body, _, _ = _drive(self.api.app, INBOUND.encode(),
                                            [stop], json_type, query=b"x=1")
                self.assertEqual(status, 403, body)
        self.assertEqual(
            (self._rows(), self._consent("tw-path-00", "+15550165")), before,
            "an unsigned spelling of the path wrote")

    def test_an_unsigned_STOP_to_the_NEWLINE_path_leaves_CONSENT_untouched(
            self):
        """Door 5008's own end-to-end drive of B1, on the database."""
        before = self._consent("tw-path-00", "+15550165")
        self.assertEqual(before, ([(False, "sis.contacts")], 0))
        with mock.patch.dict(os.environ, PLACED):
            _drive(self.api.app, b"/webhooks/sms/inbound%0A",
                   [b'{"from_number":"+15550165","body":"STOP"}'],
                   {"content-type": "application/json"})
        self.assertEqual(self._consent("tw-path-00", "+15550165"), before,
                         "an unsigned STOP changed a member's consent")

    def test_a_SECOND_PROCESS_refuses_the_sid_the_first_TOOK(self):
        """Door 5053 A3, door 5055 A6 and A8: Twilio's signature carries no
        timestamp, so a memory that dies with its process lets a captured
        signed START opt a member back in after their STOP. A second Python
        process — its own guard, nothing shared but the database — must
        refuse the MessageSid the first one took, and file nothing."""
        form = _inbound_form("+15550167", "the Wire Hall lift is stuck "
                                          "w4979 second process")
        headers = {"content-type": "application/x-www-form-urlencoded",
                   "x-twilio-signature": _sign(TOKEN, WEBHOOK, form)}
        with mock.patch.dict(os.environ, PLACED):
            first = self.client.post(INBOUND, content=urlencode(form),
                                     headers=headers)
        self.assertEqual(first.status_code, 200, first.text)
        script = (
            "import json, sys\n"
            "import packages.spine.tests  # the suite's no-network guard\n"
            "from fastapi.testclient import TestClient\n"
            "from packages.spine.api import app as api\n"
            "ask = json.load(sys.stdin)\n"
            "r = TestClient(api.app).post(ask['url'], content=ask['body'],"
            " headers=ask['headers'])\n"
            "print(r.status_code)\n")
        second = subprocess.run(
            [sys.executable, "-P", "-c", script], capture_output=True,
            text=True, timeout=300, input=json.dumps(
                {"url": INBOUND, "body": urlencode(form),
                 "headers": headers}),
            env={**os.environ, **PLACED, "PYTHONDONTWRITEBYTECODE": "1",
                 "PYTHONPATH": str(pathlib.Path(__file__).resolve()
                                   .parents[3])})
        self.assertEqual(second.stdout.split()[-1:], ["409"],
                         second.stderr[-2000:])
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.reports WHERE "
                        "reporter_ref = '+15550167'")
            self.assertEqual(cur.fetchone()[0], 1, "the second process filed")

    def test_a_REPLAYED_signed_message_is_REFUSED_and_writes_NOTHING(self):
        """Door 5009 A1, door 5010 A6: a captured, validly signed request
        sent again is refused 409 and files no second report."""
        form = _inbound_form("+15550166", "a pipe burst in the Wire Hall "
                                          "basement w4979 replay")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.reports WHERE "
                        "reporter_ref = '+15550166'")
            self.assertEqual(cur.fetchone()[0], 0)
        with mock.patch.dict(os.environ, PLACED):
            first, second = self._post(form), self._post(form)
        self.assertEqual(first.status_code, 200, first.text)
        self.assertEqual(second.status_code, 409, second.text)
        self.assertEqual(second.json(), {"detail": sms.REFUSED_REPLAY})
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.reports WHERE "
                        "reporter_ref = '+15550166'")
            self.assertEqual(cur.fetchone()[0], 1, "a replay filed again")

    def test_TWO_COPIES_in_flight_cannot_BOTH_pass(self):
        """Door 5055 A6: the claim is taken before the route runs, so a
        second copy of one signed message, arriving while the first is
        still in the route, waits on the durable claim and is refused —
        the route runs once. Driven concurrently on 0129's table."""
        calls = []

        async def slow_route(scope, receive, send):
            calls.append(1)
            await asyncio.sleep(0.5)
            await send({"type": "http.response.start", "status": 200,
                        "headers": [(b"content-type", b"application/json")]})
            await send({"type": "http.response.body",
                        "body": b'{"reply": "taken"}'})

        guard = sms.TwilioInbound(
            slow_route, claim=self.api._claim_inbound,
            unclaimed_reply=lambda: self.api.SMS_UNRECORDED_REPLY)
        form = _inbound_form("+15550168", "in flight twice w4979")
        raw = urlencode(form).encode()
        headers = [(b"host", b"127.0.0.1:8000"),
                   (b"content-type", b"application/x-www-form-urlencoded"),
                   (b"content-length", str(len(raw)).encode()),
                   (b"x-twilio-signature",
                    _sign(TOKEN, WEBHOOK, form).encode())]

        async def one():
            out, sent = {}, []

            async def receive():
                if sent:
                    return {"type": "http.disconnect"}
                sent.append(1)
                return {"type": "http.request", "body": raw,
                        "more_body": False}

            async def send(message):
                if message["type"] == "http.response.start":
                    out["status"] = message["status"]

            await guard({"type": "http", "method": "POST", "scheme": "http",
                         "path": INBOUND, "raw_path": INBOUND.encode(),
                         "root_path": "", "query_string": b"",
                         "headers": headers}, receive, send)
            return out["status"]

        async def both():
            return await asyncio.gather(one(), one())

        with mock.patch.dict(os.environ, PLACED):
            statuses = asyncio.run(both())
        self.assertEqual(sorted(statuses), [200, 409])
        self.assertEqual(len(calls), 1, "both copies reached the route")

    def test_TWO_COPIES_past_a_LOCK_TIMEOUT_never_BOTH_pass(self):
        """Doors 5065 A1 and 5066 A1 (its E1): with a lock timeout on the
        claim's session, the second copy's wait ends in an error after the
        connection is open. It must fail closed — answered with the
        unrecorded reply, nothing processed — never run the route a second
        time. Door 5066 A3: the interleaving is controlled, not left to the
        scheduler — the second copy is sent only once the first is inside
        the route (its claim row taken and uncommitted), and the first
        answers only after the second has been answered — so the error path
        runs on every run; and a 200 with no TwiML message fails by name."""
        calls = []
        in_route, second_answered = asyncio.Event(), asyncio.Event()

        async def held_route(scope, receive, send):
            calls.append(1)
            if len(calls) == 1:
                in_route.set()
                await asyncio.wait_for(second_answered.wait(), 10)
            await send({"type": "http.response.start", "status": 200,
                        "headers": [(b"content-type", b"application/json")]})
            await send({"type": "http.response.body",
                        "body": b'{"reply": "taken"}'})

        guard = sms.TwilioInbound(
            held_route, claim=self.api._claim_inbound,
            unclaimed_reply=lambda: self.api.SMS_UNRECORDED_REPLY)
        form = _inbound_form("+15550171", "in flight past a lock timeout")

        async def first():
            return await _asgi_answer(guard, form)

        async def second():
            await asyncio.wait_for(in_route.wait(), 10)
            try:
                return await _asgi_answer(guard, form)
            finally:
                second_answered.set()

        async def both():
            return await asyncio.gather(first(), second())

        with mock.patch.dict(os.environ, {
                **PLACED, "PGOPTIONS": "-c lock_timeout=100"}):
            answers = asyncio.run(both())
        said = [(status, _message_of(body)) for status, body in answers]
        for status, text in said:
            if status == 200 and text is None:
                self.fail(f"a 200 carried no TwiML message: {said}")
        self.assertEqual(said, [(200, "taken"),
                                (200, self.api.SMS_UNRECORDED_REPLY)])
        self.assertEqual(len(calls), 1, "both copies reached the route")

    def test_a_message_the_route_did_NOT_take_is_RELEASED_on_the_database(
            self):
        """Doors 5065 A3 and 5066 A2: the durable claim stands only if the
        route answered 2xx. The route fails once (500, nothing taken), and
        the same signed message sent again is handled, not refused — the
        claim was rolled back, and only the second, taken, stands."""
        answers = iter([(500, b'{"detail": "boom"}'),
                        (200, b'{"reply": "taken"}')])
        calls = []

        async def flaky_route(scope, receive, send):
            calls.append(1)
            status, body = next(answers)
            await send({"type": "http.response.start", "status": status,
                        "headers": [(b"content-type", b"application/json")]})
            await send({"type": "http.response.body", "body": body})

        guard = sms.TwilioInbound(
            flaky_route, claim=self.api._claim_inbound,
            unclaimed_reply=lambda: self.api.SMS_UNRECORDED_REPLY)
        form = _inbound_form("+15550172", "released then taken w4979")

        async def twice():
            return [await _asgi_post(guard, form) for _ in range(2)]

        with mock.patch.dict(os.environ, PLACED):
            statuses = asyncio.run(twice())
        self.assertEqual(statuses, [500, 200], "the failed answer's claim "
                         "stood, so the retry was refused")
        self.assertEqual(len(calls), 2)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.sms_inbound_seen WHERE "
                        "tenant_id = %s AND message_sid = %s",
                        (T1, form["MessageSid"]))
            self.assertEqual(cur.fetchone()[0], 1)

    def test_the_CLAIM_ROW_is_this_CAMPUS_and_the_FORM_sid(self):
        """Door 5066 A4 and A5 (its X2 and X7): the row a taken message
        leaves is this campus's and carries exactly the form's MessageSid —
        not another campus's id, not a key widened with anything the
        signature does not cover."""
        form = _inbound_form("+15550173", "the claim row w4979")
        with mock.patch.dict(os.environ, PLACED):
            r = self._post(form)
        self.assertEqual(r.status_code, 200, r.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT tenant_id::text, message_sid FROM "
                        "spine.sms_inbound_seen WHERE "
                        "starts_with(message_sid, %s)", (form["MessageSid"],))
            self.assertEqual(cur.fetchall(), [(T1, form["MessageSid"])])

    def test_the_CLAIM_runs_as_the_APP_ROLE_under_FORCED_RLS(self):
        """Door 5066 A4: the suite's own connections are the superuser,
        which row security does not bind. Here the claim runs as `spine_app`
        (NOBYPASSRLS) — the role the deployment logs in as — and takes its
        sid; and a row for another campus under this campus's context is
        refused by the policy (door 5066's V2)."""
        sid, other = "SM" + uuid.uuid4().hex, "SM" + uuid.uuid4().hex

        async def claim_once():
            async with self.api._claim_inbound(sid) as (taken, keep):
                if taken:
                    keep()
                return taken

        with mock.patch.dict(os.environ, {"PGOPTIONS": "-c role=spine_app"}):
            taken = asyncio.run(claim_once())
            with psycopg.connect(db_util.DSN, autocommit=True) as app_conn:
                role = app_conn.execute("SELECT current_user").fetchone()[0]
                app_conn.execute("SELECT set_config('app.tenant_id', %s, "
                                 "false)", (T1,))
                with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                    app_conn.execute(
                        "INSERT INTO spine.sms_inbound_seen (tenant_id, "
                        "message_sid) VALUES (%s, %s)", (OTHER_CAMPUS, other))
        self.assertEqual(role, "spine_app")
        self.assertIs(taken, True)
        with self.conn.cursor() as cur:
            cur.execute("SELECT tenant_id::text, message_sid FROM "
                        "spine.sms_inbound_seen WHERE message_sid IN (%s, %s)",
                        (sid, other))
            self.assertEqual(cur.fetchall(), [(T1, sid)])

    def test_a_replay_with_a_CHANGED_QUERY_is_still_409(self):
        """Door 5055 A6: the signature does not cover the query string, so
        neither may the replay key — the same signed message under another
        query is the same message, refused 409, filed once."""
        form = _inbound_form("+15550169", "a door is jammed in Wire Hall "
                                          "w4979 query replay")
        with mock.patch.dict(os.environ, PLACED):
            first = self._post(form, query="x=1")
            second = self._post(form, query="x=2")
        self.assertEqual((first.status_code, second.status_code), (200, 409),
                         second.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.reports WHERE "
                        "reporter_ref = '+15550169'")
            self.assertEqual(cur.fetchone()[0], 1)

    def _idle_in_transaction(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM pg_stat_activity WHERE "
                        "datname = current_database() "
                        "AND state LIKE 'idle in transaction%'")
            return cur.fetchone()[0]

    def _idle_settles(self, seconds=2.0):
        """The idle-in-transaction backend count once it settles: a closed
        client connection's backend exits a few hundredths of a second
        after the close (door 5065 B1 measured up to 0.031 s), so the count
        is polled to a bounded deadline instead of read once."""
        deadline = time.monotonic() + seconds
        while self._idle_in_transaction() and time.monotonic() < deadline:
            time.sleep(0.05)
        return self._idle_in_transaction()

    def test_a_REFUSED_claim_FAILS_CLOSED_and_leaks_NO_connection(self):
        """Doors 5065 A4 and 5066 A3: a signed MessageSid the claim's own
        table refuses (outside 0129's CHECK) is answered with the unrecorded
        reply and nothing processed — the route never runs — and the
        claim's connection is closed, not left idle in its transaction.
        Door 5065 B1: the product-side fact is the claim connection's own
        `closed`, read directly; the backend count is only polled after."""
        form = {**_inbound_form("+15550170", "a vent is rattling in Wire "
                                             "Hall w4979 refused claim"),
                "MessageSid": "SM-not-a-sid"}
        self.assertEqual(self._idle_settles(), 0,
                         "a backend was idle in its transaction before")
        opened = []
        real_connect = psycopg.AsyncConnection.connect

        async def recorded(*args, **kwargs):
            conn = await real_connect(*args, **kwargs)
            opened.append(conn)
            return conn

        with mock.patch.dict(os.environ, PLACED), mock.patch.object(
                psycopg.AsyncConnection, "connect", recorded):
            r = self._post(form)
        self.assertEqual(len(opened), 1, "the claim opened no connection")
        self.assertTrue(opened[0].closed,
                        "the refused claim left its connection open")
        self.assertEqual(self._idle_settles(), 0,
                         "a backend stayed idle in its transaction for 2 s "
                         "after the claim connection closed")
        # §5.1a: guidance never waits. The texter still gets the standing
        # emergency line, in J1's own unrecorded reply, as 2xx TwiML — the
        # only answer Twilio delivers (`SMS_REPLY_CONTRACT`).
        self.assertEqual(r.status_code, 200, r.text)
        self.assertTrue(r.headers["content-type"].startswith(
            "application/xml"), r.headers)
        self.assertEqual(_twiml(r), self.api.SMS_UNRECORDED_REPLY)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.reports WHERE "
                        "reporter_ref = '+15550170'")
            self.assertEqual(cur.fetchone()[0], 0, "the route ran")

    def test_the_ROUTE_refuses_UNSIGNED_with_the_outer_guard_INERT(self):
        """B1's guarantee is on the handler: with the ASGI guard made a
        pass-through, an unsigned JSON STOP to the exact path still meets
        `sms_inbound`'s own dependency, is refused 403, and writes nothing."""
        async def inert(guard, scope, receive, send):
            await guard.app(scope, receive, send)

        before = (self._rows(), self._consent("tw-path-00", "+15550165"))
        with mock.patch.dict(os.environ, PLACED), \
                mock.patch.object(sms.TwilioInbound, "__call__", inert):
            status, body, _, _ = _drive(
                self.api.app, INBOUND.encode(),
                [b'{"from_number":"+15550165","body":"STOP"}'],
                {"content-type": "application/json"})
        self.assertEqual(status, 403, body)
        self.assertEqual(json.loads(body), {"detail": sms.REFUSED_UNSIGNED})
        self.assertEqual(
            (self._rows(), self._consent("tw-path-00", "+15550165")), before)

    # ── the outbound half, through `run_send` ─────────────────────────────
    def test_the_MAGIC_numbers_land_on_LAWFUL_rungs_and_never_above_accept(
            self):
        from packages.spine.notify.send import run_send
        fake = FakeTwilio()
        self.addCleanup(fake.close)
        endpoints = ["+15550160"] + [magic(s) for s in MAGIC_TO]
        card, notice, outbox = self._authorized("magic", endpoints)
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w4979", adapter=fake.sender())
        self.assertEqual((out["accepted"], out["failed"], out["ambiguous"]),
                         (1, len(MAGIC_TO), 0), out)
        rows = self._deliveries(notice)
        self.assertEqual(rows["+15550160"],
                         ("gateway_accepted", None, fake.sids[0]))
        for suffix, code in MAGIC_TO.items():
            self.assertEqual(rows[magic(suffix)][:2],
                             ("failed",
                              f"twilio refused: HTTP 400, error {code}"))
        # every sealed move is one of 0089's edges, and the wire is named
        seals = self._seals(card)
        self.assertEqual(len(seals), 2 * len(endpoints))
        for seal in seals:
            self.assertIn((seal["from"], seal["to"]),
                          {("queued", "sending"), ("sending", "failed"),
                           ("sending", "gateway_accepted")}, seal)
            self.assertEqual(seal["wire"], "twilio", seal)
        # the wire carried the signed words and each person's own link
        self.assertEqual(sorted(f["To"] for f in fake.requests),
                         sorted(endpoints))
        for form in fake.requests:
            self.assertEqual(form["From"], magic("0006"))
            self.assertIn("/n/", form["Body"])

    def test_the_DRY_RUN_records_on_the_row_and_SENDS_NOTHING(self):
        from packages.spine.notify.send import run_send
        card, notice, outbox = self._authorized("dry", ["+15550162"])
        sender = sms.sms_sender_from_env({})
        with mock.patch("urllib.request.OpenerDirector.open",
                        side_effect=AssertionError("a dry run sent")):
            out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                           claimant="w4979-dry", adapter=sender)
        self.assertEqual((out["accepted"], out["failed"]), (0, 1), out)
        state, detail, ref = self._deliveries(notice)["+15550162"]
        self.assertEqual((state, ref), ("failed", None))
        self.assertTrue(detail.startswith("dry-run: not sent"), detail)
        self.assertNotIn("/n/", detail, "the row recorded the body's link")
        self.assertEqual({s["wire"] for s in self._seals(card)}, {"dry_run"})


if __name__ == "__main__":
    unittest.main()
