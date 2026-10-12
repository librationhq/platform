"""The SMS adapter SEAM (G-23 D1) — the boundary where bytes leave.

The worker (`send.py`) takes any object with this `send` shape. Since the
wire unit (founder rulings 251, 254 and 256 of 2026-10-11) the Twilio wire
sits on both sides of it, and **in Phase 1 none of it delivers a message to
any phone**:

  * `TwilioSender` — Twilio's Messages API (`POST /2010-04-01/Accounts/
    {sid}/Messages.json`, Basic auth, form `To`/`From`/`Body`), standard
    library only. Ruling 254 qualifies it against Twilio's TEST credentials
    and documented magic numbers
    (https://www.twilio.com/docs/iam/test-credentials): test credentials
    exercise the real API and never deliver, and the magic numbers make
    each outcome documented. The qualification here runs against a local
    fake of that behaviour (`tests/test_twilio_wire.py`); the live run
    against his test credentials is a later, witnessed act. **Nothing in the
    running system constructs it** — the worker's `main` passes no SMS seam
    — so placing credentials sends nothing by itself: real delivery is a
    Phase 2 activation act.
  * `DryRunSender` — what `sms_sender_from_env` returns while any of the
    three names is unset: it sends nothing, and raises `SendRefused` so the
    row lands `failed` with the reason, never at an accept.
  * `TwilioInbound` — the inbound half (WIRE_GATE_CHECKLIST 2b), in front
    of `POST /webhooks/sms/inbound`: once `TWILIO_AUTH_TOKEN` is placed,
    a request Twilio did not sign is refused 403; the route's reply reaches
    Twilio as TwiML.

The credentials are read from the three env names below, which the founder
places on the activation sheet (ruling 256). No line here logs them, the
request URL that carries the account sid, or a message body — the body
carries the recipient's capability link.

The two exception types are the seam's honest vocabulary, and the split is
load-bearing (§5.7's provider boundary):

  * `SendRefused` — the provider SAID NO, cleanly, before accepting. The
    delivery is `failed`; nothing may dress it as delivered.
  * `SendAmbiguous` — the transport DIED after the bytes left and before
    an answer. Accept-vs-never-arrived cannot be known, so the delivery is
    `outcome_ambiguous` — the only honest state; a reconcile pass
    (`delivery.resent_on_ambiguity` is its ratified literal) decides
    later, never the worker in the moment.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import http.client
import json
import logging
import os
import posixpath
import re
import urllib.error
import urllib.parse
import urllib.request
from typing import Protocol
from xml.sax.saxutils import escape

# **THESE MOVED, AND THE RE-EXPORT IS THE POINT.** D1 defined both here
# when SMS was the only seam. D3 added email, and `send.py` catches by
# TYPE — so a second `SendRefused` defined in another module would be an
# `except` clause that silently fails to match, leaving a provider death
# handled for one channel and unhandled for the next. One definition, in
# `provider.py`; re-exported here so every existing import keeps working
# and nothing had to be edited to prove it.
from packages.spine.notify.provider import (  # noqa: F401
    SendAmbiguous, SendRefused)

_log = logging.getLogger(__name__)

#: THE FOUR NAMES ON THE ACTIVATION SHEET (ruling 256). He places the
#: values; this tree holds none and never reads one back into a record.
#: While `TWILIO_AUTH_TOKEN` is unset the inbound webhook is OPEN — the
#: sandbox's unsigned path — and the console reads `sms_wire:
#: unconfigured`. From the moment it is placed the webhook refuses every
#: request not signed over `TWILIO_WEBHOOK_URL`, and every request while
#: that is unset: the console reads `refusing` until the URL is placed,
#: then `guarded`, and `twilio` only once all four are (`wire_state`).
ACCOUNT_SID_ENV = "TWILIO_ACCOUNT_SID"
AUTH_TOKEN_ENV = "TWILIO_AUTH_TOKEN"
FROM_NUMBER_ENV = "TWILIO_FROM_NUMBER"
#: The fourth name (door 5009 A2): the public URL entered in Twilio's console
#: for this webhook, exactly as Twilio signs it. The guard verifies against
#: it and never against the request's own Host or scheme.
WEBHOOK_URL_ENV = "TWILIO_WEBHOOK_URL"
TWILIO_API = "https://api.twilio.com"

#: The route `TwilioInbound` guards. `test_twilio_wire` holds it equal to
#: `sms_inbound`'s own path: a drift would leave that route unsigned.
INBOUND_PATH = "/webhooks/sms/inbound"
#: The whole 403 body: one fixed sentence, nothing of the request.
REFUSED_UNSIGNED = "This request does not carry the provider's signature."
#: The scope key the guard writes only after a signature matched. The
#: route's own dependency (`app._twilio_signed`) refuses any request whose
#: scope lacks it, so whatever path the router hands to `sms_inbound` is
#: checked; a client cannot write the ASGI scope.
SIGNED_MARK = "libration.twilio_signed"
#: The most the guard reads before it checks a signature (door 5008, B2).
#: Twilio's inbound SMS post is a few dozen form fields and a body of at
#: most 1,600 characters — under 20 KB percent-encoded even at 12 bytes a
#: character — so 64 KiB is three times anything it sends.
INBOUND_MAX_BYTES = 64 * 1024
#: The whole 413 body, for a request above that cap.
REFUSED_TOO_LARGE = "This request is larger than the provider sends."
#: The whole 409 body, for a signed message the campus already took
#: (doors 5009 A1, 5010 A6, 5053 A3: Twilio's signature has no timestamp).
REFUSED_REPLAY = "This message was already processed."
#: The whole 400 body, for a signed request with no `MessageSid` to key on.
REFUSED_NO_SID = "This request carries no message id."


class SmsAdapter(Protocol):
    #: WHICH WIRE THIS IS, sealed on every answer out of `sending` so the
    #: export says who answered (ruling 71; N2b): `"fake"` on a fake,
    #: `"twilio"` on `TwilioSender` and `"dry_run"` on `DryRunSender`.
    #: Declared, never defaulted — a seam without it is refused
    #: before any row moves (`send._drive_queued`), and a default HERE
    #: would be inherited by any fake that subclassed this Protocol,
    #: sealing "twilio" over a fake's accept.
    wire: str

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        """Deliver `body` to `endpoint`; return the provider's message ref.
        Raise `SendRefused` on a clean refusal, `SendAmbiguous` on a
        transport death after dispatch."""
        ...


def _unset(env) -> list[str]:
    return [name for name in (ACCOUNT_SID_ENV, AUTH_TOKEN_ENV,
                              FROM_NUMBER_ENV)
            if not env.get(name, "").strip()]


def wire_state() -> str:
    """The console's health line (doors 5010 A5, 5053 A4, 5054 A1, 5055
    A5, 5065 A8, 5066 A6), four states an operator must tell apart:
    `unconfigured` — the token unset or blank: the webhook is OPEN, the
    sandbox's unsigned path; `refusing` — the token placed and
    `TWILIO_WEBHOOK_URL` unset or blank: the webhook refuses EVERY inbound
    request, signed or not, so members' texts and STOPs are not taken;
    `guarded` — the token and the URL placed, the sid or the from-number
    unset or blank: inbound is verified and works, and no live sender could
    be built; `twilio` — all four placed."""
    if not inbound_guarded():
        return "unconfigured"
    if not os.environ.get(WEBHOOK_URL_ENV, "").strip():
        return "refusing"
    if _unset(os.environ):
        return "guarded"
    return "twilio"


def inbound_guarded() -> bool:
    """Whether the inbound webhook demands Twilio's signature: from the
    moment the token is placed, whatever else is unset (fail closed)."""
    return bool(os.environ.get(AUTH_TOKEN_ENV, "").strip())


def twilio_signature(auth_token: str, url: str, params) -> str:
    """Twilio's request signature
    (https://www.twilio.com/docs/usage/webhooks/webhooks-security): the
    full URL, then each POST parameter's name and value, sorted by name,
    appended with no delimiters; HMAC-SHA1 keyed with the auth token;
    base64."""
    # The guard refuses a repeated name before this runs and passes the
    # configured `TWILIO_WEBHOOK_URL`, so no proxy header (uvicorn trusts
    # those only from `FORWARDED_ALLOW_IPS`) can change what is verified.
    # ponytail: Twilio's own library also retries the URL with the default
    # port added or removed; here a mismatch refuses 403, fail closed.
    data = url + "".join(name + value for name, value in sorted(params))
    digest = hmac.new(auth_token.encode(), data.encode(), hashlib.sha1)
    return base64.b64encode(digest.digest()).decode()


class _RefuseRedirect(urllib.request.HTTPRedirectHandler):
    """A 3xx from the provider is answered, never followed, so the Basic
    credential cannot travel to another address (door 5009 A3)."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(req.full_url, code, msg, headers, fp)


class TwilioSender:
    """The real Twilio adapter. No phone is reached by it in Phase 1: it is
    qualified against test credentials, which never deliver, and nothing in
    the running system constructs it (this module's docstring).

    Twilio's answers, mapped to the seam (and so to 0089's edges out of
    `sending`):
      * 2xx with a message sid → the sid: `gateway_accepted`. Twilio's
        `status` word is never read; the rung is `send.py`'s to decide.
      * 4xx — the magic numbers' documented errors (21211, 21612, 21408,
        21610, 21614, 21212, 21606, 21611), a bad credential (20003) —
        → `SendRefused` naming the status and Twilio's numeric code only:
        `failed`. A 21610 (the recipient's opt-out at Twilio) suppresses
        nothing here: consent is the route's to record, never the adapter's.
      * 5xx, a 2xx without a sid, or a connection that died after the
        request left → `SendAmbiguous`: `outcome_ambiguous`.
      * a request that never completed (refused connection, DNS, connect
        timeout) → `SendRefused`: nothing left, so `failed`.
    """

    wire = "twilio"

    def __init__(self, *, account_sid: str, auth_token: str,
                 from_number: str, api_base: str = TWILIO_API,
                 timeout: float = 10.0):
        self._url = (f"{api_base}/2010-04-01/Accounts/{account_sid}"
                     "/Messages.json")
        self._auth = "Basic " + base64.b64encode(
            f"{account_sid}:{auth_token}".encode()).decode()
        self._from = from_number
        self._timeout = timeout
        self._opener = urllib.request.build_opener(_RefuseRedirect)

    def __repr__(self) -> str:
        return "TwilioSender()"  # the credentials never print

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        # ponytail: `client_ref` is unused — the Messages API takes no
        # client reference or idempotency key; a StatusCallback carrying it
        # lands with the SMS DLR route, which does not exist yet.
        request = urllib.request.Request(
            self._url, method="POST",
            data=urllib.parse.urlencode(
                {"To": endpoint, "From": self._from, "Body": body}).encode(),
            headers={"Authorization": self._auth,
                     "Content-Type": "application/x-www-form-urlencoded"})
        try:
            try:
                response = self._opener.open(request, timeout=self._timeout)
            except urllib.error.HTTPError as answered:
                response = answered  # a status Twilio sent, read below
            with response:
                status, raw = response.status, response.read()
        except urllib.error.URLError as exc:
            # urllib raises URLError only while SENDING the request
            # (`do_open` wraps `h.request`); a death while waiting for the
            # answer arrives unwrapped, below.
            raise SendRefused(
                f"twilio: the request never completed "
                f"({type(exc.reason).__name__}) — nothing was accepted"
            ) from None
        except (OSError, http.client.HTTPException) as exc:
            raise SendAmbiguous(
                f"twilio: the connection died after the request left "
                f"({type(exc).__name__}) — accepted or not is unknown"
            ) from None
        _log.debug("twilio send: HTTP %d", status)
        try:
            doc = json.loads(raw)
        except ValueError:
            doc = None
        doc = doc if isinstance(doc, dict) else {}
        if 200 <= status < 300:
            sid = doc.get("sid")
            if isinstance(sid, str) and sid:
                return sid
            raise SendAmbiguous(
                f"twilio answered HTTP {status} with no message sid — it may "
                "have accepted, and no receipt could match it")
        if status >= 500:
            raise SendAmbiguous(f"twilio answered HTTP {status} — whether it "
                                "accepted the message is unknown")
        code = doc.get("code") if isinstance(doc.get("code"), int) else None
        _log.warning("twilio send refused: HTTP %d, error %s", status, code)
        raise SendRefused(f"twilio refused: HTTP {status}, error {code}")


class DryRunSender:
    """The seam while the wire is unconfigured: it records and never sends.
    The row lands `failed` with what was held — the character count, never
    the body, which carries the recipient's capability link — and which
    names are unset."""

    wire = "dry_run"

    def __init__(self, missing: list[str]):
        self._missing = ", ".join(missing)

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        _log.info("sms dry-run: delivery %s not sent, %d characters held",
                  client_ref, len(body))
        raise SendRefused(
            f"dry-run: not sent — {len(body)} characters held because the "
            f"twilio wire is unconfigured ({self._missing} unset)")


def sms_sender_from_env(env=os.environ):
    """`TwilioSender` when all three names are placed, else `DryRunSender`
    naming the unset ones: partial credentials never go live."""
    missing = _unset(env)
    if missing:
        return DryRunSender(missing)
    return TwilioSender(account_sid=env[ACCOUNT_SID_ENV].strip(),
                        auth_token=env[AUTH_TOKEN_ENV].strip(),
                        from_number=env[FROM_NUMBER_ENV].strip())


async def _answer(send, status: int, content_type: bytes, body: bytes):
    await send({"type": "http.response.start", "status": status,
                "headers": [(b"content-type", content_type),
                            (b"content-length", str(len(body)).encode())]})
    await send({"type": "http.response.body", "body": body})


def _names_inbound(scope) -> bool:
    """Whether the path, under any spelling, names the inbound route:
    percent-decoded or not, case-folded, whitespace dropped, slashes
    collapsed, dot segments resolved. Over-matching only refuses (403 where
    the router would have said 404 or 307); the route's own dependency is
    the guarantee for anything this misses."""
    raw = scope.get("raw_path") or scope["path"].encode("utf-8", "replace")
    for text in (scope["path"], urllib.parse.unquote(raw.decode("latin-1"))):
        tidy = posixpath.normpath(
            re.sub(r"/+", "/", "/" + "".join(text.split()).lower()))
        if tidy.endswith(INBOUND_PATH):
            return True
    return False


def _twiml(reply: str) -> bytes:
    """The TwiML answer that has Twilio send `reply` to the texter."""
    return ('<?xml version="1.0" encoding="UTF-8"?><Response><Message>'
            + escape(reply) + "</Message></Response>").encode()


def _reply_of(raw: bytes) -> str | None:
    try:
        doc = json.loads(raw)
    except ValueError:
        return None
    reply = doc.get("reply") if isinstance(doc, dict) else None
    return reply if isinstance(reply, str) else None


class TwilioInbound:
    """WIRE_GATE_CHECKLIST 2b — the ASGI wrapper in front of the inbound
    webhook. With `TWILIO_AUTH_TOKEN` unset it is a pass-through: the
    sandbox's unsigned JSON path stands, and the console's health line says
    `sms_wire: unconfigured`. With it placed, on `INBOUND_PATH`:

      * **THE SIGNATURE.** Only a form post whose `X-Twilio-Signature`
        equals `twilio_signature` over the configured `TWILIO_WEBHOOK_URL`
        — never the request's own Host or scheme — and every form field is
        admitted. Absent, wrong, a repeated field name, the URL unset, or
        any other shape (the sandbox's JSON included) → 403 with
        `REFUSED_UNSIGNED`, before the route runs: nothing echoed, no
        connection, no row.
      * **ONCE (doors 5009 A1, 5010 A6, 5053 A3).** A signed request with
        no `MessageSid` → 400 `REFUSED_NO_SID`; a sid the campus already
        took → 409 `REFUSED_REPLAY`, through the injected `claim` (the
        app's is durable: 0129's `spine.sms_inbound_seen`, shared by every
        process). The sid is claimed before the route runs and stands only
        if the route answered 2xx. When no claim can be taken, nothing is
        processed and the texter gets the app's unrecorded reply as 200
        TwiML. *Added 2026-10-12, round 6 (door 5065 A3, door 5066 A2):*
        that reply's "nothing was saved" is untrue in one case — under a
        lock or statement timeout, the second of two simultaneous copies of
        one `MessageSid` gets it while the first copy's report is saved;
        nothing in the tree sets such a timeout, and only the provider's
        own double delivery reaches it.
      * **THE SHAPE.** Twilio's `From` and `Body` become the route's
        `{from_number, body}`; every other field is dropped. STOP, START
        and HELP are decided by the route exactly as on the sandbox path —
        this wrapper never decides consent.
      * **THE REPLY (J1's contract: "the provider must receive a 2xx that
        carries the reply").** Any answer whose JSON carries a `reply` —
        200, or J1's 503 that carries the 911 line while nothing was saved
        — reaches Twilio as `200` TwiML, `<Response><Message>reply
        </Message></Response>`, which Twilio sends to the texter: the
        route's status is for this seam, never the provider. An answer
        with no reply (the fixed 400) passes through unchanged, so the
        failure shows in Twilio's own console. TwiML on the webhook's own
        answer, not a second call to the send API: no outbound request
        inside an inbound one, no second credential use, and the reply can
        only go to the sender Twilio just vouched for.

    **THE PATH, BYTE FOR BYTE (doors 5008 and 5009, B1).** A spelling the
    router still hands to `sms_inbound` — `%0A` decodes to a trailing
    newline and a route regex's `$` matches before it — once passed an
    end-of-path test unsigned. Now any spelling that names the route
    (`_names_inbound`) is refused 403 before the body is read unless its
    `raw_path` is exactly `INBOUND_PATH`; and the route itself refuses
    any request this guard did not mark signed (`SIGNED_MARK`), so the
    guarantee sits on the handler, not on a path test. A `root_path`
    deployment is refused whole, fail closed.
    """

    def __init__(self, app, *, claim, unclaimed_reply):
        self.app = app
        #: `unclaimed_reply()` — the words the texter gets when no claim
        #: could be taken and nothing was processed: the app's own ruled
        #: reply (`api/app.py`'s `SMS_UNRECORDED_REPLY`), never this
        #: module's, because the guard authors no member-facing sentence.
        self._unclaimed_reply = unclaimed_reply
        #: `claim(sid)` — an async context manager yielding `(taken,
        #: keep)`: `taken` is False for a sid the campus already took, and
        #: None when no claim could be taken (the guard then answers with
        #: `unclaimed_reply` and runs nothing); calling `keep()` makes the
        #: claim stand once the block ends, and any other ending releases
        #: it. The app's is durable
        #: (`api/app.py`'s `_claim_inbound`, 0129's table), so a restart, a
        #: second worker or a second process remembers it too.
        self._claim = claim

    async def __call__(self, scope, receive, send):
        if (scope["type"] != "http" or not inbound_guarded()
                or not _names_inbound(scope)):
            await self.app(scope, receive, send)
            return
        if scope.get("raw_path") != INBOUND_PATH.encode():
            _log.warning("sms webhook: refused 403 — another spelling of "
                         "the inbound path")
            await _answer(send, 403, b"application/json",
                          json.dumps({"detail": REFUSED_UNSIGNED}).encode())
            return
        headers = dict(scope["headers"])
        declared = headers.get(b"content-length")
        too_large = declared is not None and not (
            declared.isdigit() and int(declared) <= INBOUND_MAX_BYTES)
        body, more = bytearray(), not too_large
        while more and len(body) <= INBOUND_MAX_BYTES:
            message = await receive()
            body += message.get("body", b"")  # amortised, never quadratic
            more = message.get("more_body", False)
        if too_large or len(body) > INBOUND_MAX_BYTES:
            _log.warning("sms webhook: refused 413 — larger than %d bytes",
                         INBOUND_MAX_BYTES)
            await _answer(send, 413, b"application/json",
                          json.dumps({"detail": REFUSED_TOO_LARGE}).encode())
            return
        raw = bytes(body)
        form = (headers.get(b"content-type", b"").split(b";")[0].strip()
                .lower() == b"application/x-www-form-urlencoded")
        params = (urllib.parse.parse_qsl(raw.decode("latin-1"),
                                         keep_blank_values=True)
                  if form else None)
        # THE QUERY STRING IS NOT SIGNED (doors 5054 A5, 5055 A7): the
        # signature covers the configured URL and the form fields, never
        # the query this request arrived with, and `sms_inbound` reads no
        # query parameter. A later handler that reads one reads an unsigned
        # input, and must sign it or refuse it first.
        url = os.environ.get(WEBHOOK_URL_ENV, "").strip()
        given = headers.get(b"x-twilio-signature", b"")
        repeated = params is not None and len(
            {name for name, _ in params}) != len(params)
        if (params is None or repeated or not url or not given
                or not hmac.compare_digest(given, twilio_signature(
                    os.environ[AUTH_TOKEN_ENV].strip(), url,
                    params).encode())):
            _log.warning("sms webhook: refused 403 — %s", (
                "not a form post" if params is None else
                "a repeated parameter name" if repeated else
                f"{WEBHOOK_URL_ENV} unset" if not url else
                "no provider signature" if not given else
                "the provider signature does not match"))
            await _answer(send, 403, b"application/json",
                          json.dumps({"detail": REFUSED_UNSIGNED}).encode())
            return
        fields = dict(params)
        sid = fields.get("MessageSid", "")
        if not sid:
            _log.warning("sms webhook: refused 400 — no MessageSid")
            await _answer(send, 400, b"application/json",
                          json.dumps({"detail": REFUSED_NO_SID}).encode())
            return
        inner = json.dumps({key: fields[name] for key, name in
                            (("from_number", "From"), ("body", "Body"))
                            if name in fields}).encode()
        inner_scope = dict(scope, **{SIGNED_MARK: True}, headers=[
            (k, v) for k, v in scope["headers"]
            if k not in (b"content-type", b"content-length")] + [
            (b"content-type", b"application/json"),
            (b"content-length", str(len(inner)).encode())])
        handed = False

        async def inner_receive():
            nonlocal handed
            if handed:
                return await receive()
            handed = True
            return {"type": "http.request", "body": inner,
                    "more_body": False}

        answer = {"status": 500, "headers": [], "body": b""}

        async def inner_send(message):
            if message["type"] == "http.response.start":
                answer["status"] = message["status"]
                answer["headers"] = message.get("headers", [])
            elif message["type"] == "http.response.body":
                answer["body"] += message.get("body", b"")

        # Claimed BEFORE the route runs and kept only if the route took the
        # message, so two copies in flight cannot both pass and a message
        # the route did not take (J1's 503: nothing saved) may come again.
        async with self._claim(sid) as (taken, keep):
            if taken is None:
                # §5.1a: guidance never waits. Nothing is processed, and the
                # texter still gets the standing emergency line in the
                # app's unrecorded reply — as 2xx TwiML, the only answer
                # Twilio delivers (J1's reply contract: "the provider must
                # receive a 2xx that carries the reply").
                _log.warning("sms webhook: no claim could be taken; nothing "
                             "processed, the unrecorded reply sent")
                await _answer(send, 200, b"application/xml",
                              _twiml(self._unclaimed_reply()))
                return
            if not taken:
                _log.warning("sms webhook: refused 409 — a MessageSid "
                             "already taken")
                await _answer(send, 409, b"application/json",
                              json.dumps({"detail": REFUSED_REPLAY}).encode())
                return
            await self.app(inner_scope, inner_receive, inner_send)
            if 200 <= answer["status"] < 300:
                keep()
        reply = _reply_of(answer["body"])
        if reply is None:
            await send({"type": "http.response.start",
                        "status": answer["status"],
                        "headers": answer["headers"]})
            await send({"type": "http.response.body", "body": answer["body"]})
            return
        await _answer(send, 200, b"application/xml", _twiml(reply))
