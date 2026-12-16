"""THE TWILIO-SHAPED SMS ADAPTER (#502 slice 1): `notify/sms.py`'s seam, spoken in the shape of a Twilio-compatible
provider, over the loopback transport (`wire_transport.py`), to a provider fake in its own process.

**WIRED BY A PORT (#502 slice 2).** `notify/wires.py` constructs it when the worker is started with the provider
fake's port, and nothing else (no port, no adapter: `wires unconfigured`, as before). Page delivery, the notice drive
and the ride-back ask send through it, each opening the wire before its record moves (`open_send`, below;
`provider.opened`), so a provider that cannot be reached leaves the row owed. It is wired after #512's SMS-1 made an
SMS accept `dispatched` rather than reached (ruling 161). Its witnesses are `tests/test_sms_adapter.py` (the adapter
alone), `tests/test_wired_worker.py` (the beat) and `tests/test_started_worker_sends.py` (the started product), each
against `tests/sms_provider_fake.py`.

**THE SHAPE** (general knowledge of the provider's public API, not verified today; #550 owns that): `POST
/2010-04-01/Accounts/{account}/Messages.json`, form-encoded `To`, `From`, `Body`, HTTP Basic credentials; a 2xx
answer carries the message's `sid` (`SM` and 32 hex digits); an error carries a numeric `code`. The caller's
`client_ref` is NOT sent: the provider is not known to take one, and a fake that honoured one would be more
obliging than the provider. There is no `lookup` (slice 4 adds one that matches the body's own token).

**EVERY OUTCOME, ONE RULE** (the attacker's refinement, adopted by the orchestrator on #502):

| What happened | Raised | Why |
|---|---|---|
| the endpoint is outside the fictional register, or not a dialable `+1` number whose area code is on `GEOGRAPHIC_AREA_CODES` (an allow-list: general knowledge, not verified against the numbering authority; #550 and #855 own establishing it) | `SendRefused`, before any byte is built, declared for one recipient | the product's own wall; a provider would refuse the second too |
| the request could not be built; the provider could not be reached (nothing written) | `SendNotAttempted` | provably never left: safe to try again |
| a complete 2xx carrying a well-formed `sid` | returns the `sid` | the provider said yes |
| a complete 2xx without one | `SendAmbiguous` | an accept-shaped answer with nothing to hold it to |
| 307 or 308 | `SendRefused` | they promise the request was not processed; no redirect is followed |
| any other 3xx | `SendAmbiguous` | 302 and 303 after a POST can follow processing |
| 429 | `SendAmbiguous` | see below |
| any other complete 4xx | `SendRefused` (status and a bounded numeric code only), declared for one recipient only on HTTP 400 when its code is on `ONE_RECIPIENT_CODES` | the provider said no |
| 5xx, or any other status | `SendAmbiguous` | the provider may have accepted first |
| anything else after the first byte was written | `SendAmbiguous` | nobody knows |

**A DEFINITE REFUSAL FOR ONE RECIPIENT IS DECLARED (#946).** The wall's two refusals, and a complete 400 whose
provider code is on `ONE_RECIPIENT_CODES`, are raised as the same `SendRefused` with the same text and nothing
chained, with `for_one_recipient` set on the instance (`provider.SendRefused`). Every other refusal keeps the
class's default, False. Page delivery reads it: such a "no" is about one number and stops none of the round's
other pages, however long it took (the founder's answer R4 A of 2 December 2026, with its addition).

**429 IS AMBIGUOUS, BY REASONED CHOICE.** The provider documents a throttle as "not processed" (general knowledge,
not verified). If that held, "not attempted" would be the truer word, but bytes DID leave, so this module cannot
prove it; and a refusal is final in two of the three callers (page delivery never re-sends one: the attacker's
P-BLIP left the on-call unpaged for three healthy beats after a single refused page). Ambiguous earns a bounded
second try in every caller (the page's try 2, the notice's resend after its window) and claims nothing false. If
the provider's throttle semantics are proved at #550, this row may move to "not attempted" by a reviewed change.

**THE DEADLINES ARE HELD TO A CLOSED RANGE AT CONSTRUCTION**: each from `DEADLINE_FLOOR` (0.25 s) to
`DEADLINE_CEILING` (30 s), connect within total. Round one's reviewer found a total of 1e9 s never ends, 1e10
overflows the socket call and 1e-9 is refused by it.

**NOTHING IT RAISES CARRIES A VALUE.** Exception texts are fixed words, an HTTP status and a numeric code in a
bounded range; never the provider's message (which can name the number), the body, a header, the account or the
credential. Every outcome is decided first and raised afterwards, outside any `except` block, so no library
exception travels on as a chained context. The credential is checked at construction (visible ASCII, no space or
control character), because a bad header value is the one place the standard library prints what it was given (the
attacker's P8a); the body is encoded explicitly, so an unencodable body is "not attempted", never an exception that
holds the body (P8b). `repr` shows the port and the wire, nothing else.

**`wire` IS "fake".** The only destination this adapter can reach is `LOOPBACK`, a provider fake (ruling 71: a
fake's states are disclosed as a fake's). The provider's own name belongs to a real destination, which only a
reviewed act of activation can add.

Fictional data only. The credential is a constructor argument: the tests fill it with a plainly fictional
placeholder, and no key exists anywhere in this repository.
"""
from __future__ import annotations

import base64
import json
import math
import re
from urllib.parse import urlencode

from packages.spine import pii
from packages.spine.notify import wire_transport as transport
from packages.spine.notify.provider import SendAmbiguous, SendNotAttempted, SendRefused

#: PROVISIONAL (ruling 72): the connect deadline, in seconds. One of PS-9's planned adapter numbers; not ratified;
#: wired by slice 2 and not yet registered (the register of provisional settings is the founder's).
SMS_CONNECT_SECONDS = 5.0
#: PROVISIONAL (ruling 72): the whole call's deadline, in seconds; every blocking call the transport makes is
#: given the time left of it. Wired by slice 2 and not yet registered. A different quantity must stay under
#: `send.SEND_UNKNOWN_SECONDS` (60 s): the dispatch organ's time elapsed before a row's `queued -> sending` move
#: PLUS this call. The move is stamped with the send clock read when the organ began, so a long fan-out ages every
#: later row before its call starts (the attacker's P-STEAL: a second worker's sweep stole a live call with
#: `2 x total <= sweep` holding). The per-beat send budget keeps it: `budget.SEND_BUDGET_SECONDS` plus this number
#: is under the sweep, and `wires.assemble_wires` refuses the boot otherwise.
SMS_TOTAL_SECONDS = 20.0

#: THE DEADLINES' CLOSED RANGE, in seconds, checked at construction. The floor is far above scheduler noise (a
#: deadline of microseconds would be a send that can never succeed, or a socket call that refuses the value); the
#: ceiling is half of `send.SEND_UNKNOWN_SECONDS` (60 s), which the wiring slice must keep the organ's time plus
#: this call under. `connect_seconds` may not exceed `total_seconds`.
DEADLINE_FLOOR = 0.25
DEADLINE_CEILING = 30.0

#: The shape of a dialable North American number: `+1`, a three-digit area code, a seven-digit number whose
#: exchange starts 2-9. The area code is then checked against `GEOGRAPHIC_AREA_CODES` below.
_E164_NANP = re.compile(r"\A\+1(\d{3})[2-9]\d{6}\Z")
_ACCOUNT = re.compile(r"\A[A-Za-z0-9_-]{1,64}\Z")
_CREDENTIAL = re.compile(r"\A[\x21-\x7e]{1,256}\Z")
_SID = re.compile(r"\ASM[0-9a-f]{32}\Z")
_CODE_LIMIT = 99999

OUTSIDE_REGISTER = "not sent: the endpoint is outside the fictional register"
NOT_DIALABLE = "not sent: the endpoint is not a dialable number with an area code"
NO_ID = "an accepting answer without a message id"

#: THE PROVIDER'S ERROR CODES THAT REFUSE ONE RECIPIENT (#946): a complete 400 carrying one of these is a definite
#: refusal for that one number, not of the account, the sender, the body or the request. GENERAL KNOWLEDGE OF THE
#: PROVIDER'S PUBLIC API, NOT VERIFIED TODAY (#550 owns that): 21211, the 'To' number is not a valid phone number.
ONE_RECIPIENT_CODES = frozenset({21211})


def _for_one_recipient(text: str) -> SendRefused:
    """The same `SendRefused`, same text, declared a definite refusal for one recipient (#946)."""
    exc = SendRefused(text)
    exc.for_one_recipient = True
    return exc


def _fictional(endpoint) -> bool:
    """In the product's own fictional register (`pii.ALLOWED_PHONE`): `555 01xx`, any spelling."""
    if type(endpoint) is not str or not endpoint.isascii():
        return False
    return pii.ALLOWED_PHONE.match(endpoint.encode("ascii")) is not None


#: THE AREA CODES THE DIALABLE FICTIONAL FORM MAY USE: an ALLOW-LIST, and every other code is refused before any
#: byte. Each is a plainly geographic code of the North American plan, where `555 0100` to `0199` is reserved for
#: fiction. The repository's fixtures already use 201, 415, 617, 818 and 909 in the dialable form; the rest are
#: room for the fixtures slice. GENERAL KNOWLEDGE, NOT VERIFIED AGAINST THE NUMBERING AUTHORITY: #550 (the
#: provider's real semantics) and #855 (which codes are safe for fiction) own establishing it. The list is
#: turned around from round two's (refuse a few classes, admit the rest) because a refused class can be
#: forgotten (toll-free was listed; premium-rate 900, government 710 and the personal-communications 5XX codes
#: were not, #855) and an allow-list cannot forget anything: a code nobody chose is not dialable.
GEOGRAPHIC_AREA_CODES = frozenset({
    "201", "202", "206", "212", "213", "303", "312", "415", "512", "617", "818", "909"})


def _dialable_area(npa: str) -> bool:
    return npa in GEOGRAPHIC_AREA_CODES


def _dialable(endpoint: str) -> bool:
    shape = _E164_NANP.match(endpoint)
    return shape is not None and _dialable_area(shape.group(1))


def is_dialable_fictional_number(endpoint) -> bool:
    """THE RULE, BY ITS PUBLIC NAME: is `endpoint` a number this adapter will text? It must be in the product's
    fictional register (`pii.ALLOWED_PHONE`), written `+1` then ten digits, under an area code on
    `GEOGRAPHIC_AREA_CODES`. For the on-call roster's door (the fixtures slice), so that the door admits exactly
    the numbers the adapter sends to, and a number it admits can never page as a final refusal."""
    return _fictional(endpoint) and _dialable(endpoint)


def _seconds(value) -> bool:
    return ((type(value) is int or type(value) is float)
            and math.isfinite(value)
            and DEADLINE_FLOOR <= value <= DEADLINE_CEILING)


class TwilioShapedSms:
    """An `SmsAdapter` (`notify/sms.py`) over a Twilio-compatible provider on loopback. See the module's
    docstring; nothing constructs it in the product yet."""

    wire = "fake"
    #: THIS WIRE MAY CARRY ONLY FICTIONAL DATA (#502 slice 2), declared on the class: the notice drive refuses to
    #: drive it on a campus that is not synthetic (`send._enclosure`), as page delivery and the ride-back refuse
    #: any such campus. A real provider's adapter, added by the reviewed act of activation, declares no such thing.
    fictional_only = True

    def __init__(self, *, port: int, account: str, secret: str, sender: str,
                 connect_seconds: float = SMS_CONNECT_SECONDS,
                 total_seconds: float = SMS_TOTAL_SECONDS):
        # Every refusal is fixed words: the value is never repeated back.
        if type(port) is not int or not 1 <= port <= 65535:
            raise ValueError("TwilioShapedSms: the port must be an integer from 1 to 65535")
        if type(account) is not str or _ACCOUNT.match(account) is None:
            raise ValueError("TwilioShapedSms: the account must be 1 to 64 letters, digits, '-' or '_'")
        if type(secret) is not str or _CREDENTIAL.match(secret) is None:
            raise ValueError("TwilioShapedSms: the credential must be visible ASCII, with no space or "
                             "control character")
        if not _fictional(sender):
            raise ValueError("TwilioShapedSms: the sender is outside the fictional register")
        if not _dialable(sender):
            raise ValueError("TwilioShapedSms: the sender is not a dialable number with an area code")
        if not (_seconds(connect_seconds) and _seconds(total_seconds)
                and connect_seconds <= total_seconds):
            raise ValueError("TwilioShapedSms: the deadlines must be seconds from 0.25 to 30, connect within "
                             "total")
        self._port = port
        self._path = f"/2010-04-01/Accounts/{account}/Messages.json".encode("ascii")
        self._authorization = b"Basic " + base64.b64encode(f"{account}:{secret}".encode("ascii"))
        self._sender = sender
        self._connect_seconds = float(connect_seconds)
        self._total_seconds = float(total_seconds)

    def __repr__(self) -> str:
        return f"TwilioShapedSms(wire={self.wire!r}, port={self._port})"

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        """Deliver `body` to `endpoint`; return the provider's message id. Raise `SendRefused`,
        `SendAmbiguous` or `SendNotAttempted` by the module's table. `client_ref` is not sent."""
        kind, value = self._decide(endpoint, body)
        if kind is None:
            return value
        raise kind(value)  # outside any `except`: nothing is chained to it

    def open_send(self, *, endpoint: str, body: str, client_ref: str) -> "OpenSend":
        """THE SAME SEND IN TWO STEPS (#502 slice 2; `provider.opened`): the wall, the request built, and the
        connection made, writing nothing; then `OpenSend.send()` writes the request and reads the answer. Raises
        `SendRefused` (the wall) or `SendNotAttempted` (not built; not reached) before the caller moves its record,
        so a provider that cannot be reached leaves the row owed. The table is the module's, unchanged."""
        kind, value = self._prepare(endpoint, body)
        if kind is None:
            request = value
            kind, value = self._outcome(self._connect)
            if kind is None:
                return OpenSend(self, value, request)
        raise kind(value)  # outside any `except`: nothing is chained to it

    def _prepare(self, endpoint, body):
        """`(None, request bytes)` or `(exception class or maker, fixed text)`, before any socket exists. Never
        raises. The wall's two refusals are declared for one recipient (#946)."""
        if not _fictional(endpoint):
            return _for_one_recipient, OUTSIDE_REGISTER
        if not _dialable(endpoint):
            return _for_one_recipient, NOT_DIALABLE
        try:
            return None, self._request(endpoint, body)
        except Exception:  # noqa: BLE001 — whatever it was, nothing was written
            return SendNotAttempted, transport.NOT_BUILT

    def _decide(self, endpoint, body):
        """`(None, id)` or `(exception class, fixed text)`. Never raises."""
        kind, value = self._prepare(endpoint, body)
        if kind is not None:
            return kind, value
        return self._answer(lambda: self._exchange(value))

    @staticmethod
    def _outcome(call):
        """`call()`'s value as `(None, value)`, or the transport's failure as `(exception class, fixed text)`."""
        try:
            return None, call()
        except transport.NotSent as exc:
            return SendNotAttempted, exc.reason
        except transport.Unknown as exc:
            return SendAmbiguous, exc.reason
        except Exception as exc:  # noqa: BLE001 — a fault of ours; bytes may have left
            return SendAmbiguous, f"adapter fault: {type(exc).__name__}"

    def _answer(self, call):
        """The exchange `call()` classified by the module's table."""
        kind, value = self._outcome(call)
        return (kind, value) if kind is not None else _classify(value)

    def _connect(self) -> transport.Connection:
        """The connection, writing nothing: the deadline of the whole call starts here."""
        return transport.connect(self._port, connect_seconds=self._connect_seconds,
                                 total_seconds=self._total_seconds)

    def _exchange(self, request: bytes) -> transport.Reply:
        """The transport, as a method: the one seam through which a test drives a fault of the adapter's own."""
        return transport.exchange(self._port, request, connect_seconds=self._connect_seconds,
                                  total_seconds=self._total_seconds)

    def _request(self, endpoint: str, body: str) -> bytes:
        """The whole request, as bytes, before any socket exists."""
        if type(body) is not str:
            raise TypeError("body")
        form = urlencode((("To", endpoint), ("From", self._sender), ("Body", body)),
                         encoding="utf-8", errors="strict").encode("ascii")
        port = str(self._port).encode("ascii")
        return (b"POST " + self._path + b" HTTP/1.1\r\n"
                b"Host: " + transport.LOOPBACK.encode("ascii") + b":" + port + b"\r\n"
                b"Authorization: " + self._authorization + b"\r\n"
                b"Content-Type: application/x-www-form-urlencoded\r\n"
                b"Content-Length: " + str(len(form)).encode("ascii") + b"\r\n"
                b"Accept: application/json\r\n"
                b"Connection: close\r\n"
                b"User-Agent: libration-spine-sms\r\n"
                b"\r\n" + form)


class OpenSend:
    """One send with its connection open and nothing written (`TwilioShapedSms.open_send`)."""

    def __init__(self, adapter: TwilioShapedSms, connection: transport.Connection, request: bytes):
        self._adapter, self._connection, self._request = adapter, connection, request

    def send(self) -> str:
        """Write the request and read the answer: the message id, or `SendRefused`, `SendAmbiguous` or (only if
        the time ran out before the first byte) `SendNotAttempted`, by the module's table. Closes the connection."""
        try:
            kind, value = self._adapter._answer(lambda: self._connection.exchange(self._request))
        finally:
            self._connection.close()
        if kind is None:
            return value
        raise kind(value)  # outside any `except`: nothing is chained to it

    def close(self) -> None:
        """End it unwritten (the record could not move: a freeze, another worker, an answered page)."""
        self._connection.close()


#: Deterministic ceiling on JSON container nesting depth (`{`/`[`) enforced
#: before `json.loads` allocates any objects (#3120, matching `api/oidc.py`).
_MAX_JSON_DEPTH = 64


def _no_duplicate_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Reject duplicate JSON object keys (fail closed so later keys cannot silently shadow earlier ones)."""
    out: dict[str, object] = {}
    for key, val in pairs:
        if key in out:
            raise ValueError("duplicate JSON key")
        out[key] = val
    return out


def _reject_constant(_constant: str) -> None:
    """Reject non-standard JSON constants (`NaN`, `Infinity`, `-Infinity`)."""
    raise ValueError("non-standard JSON constant")


def _parse_finite_float(token: str) -> float:
    """Reject floating-point overflow to non-finite values (`1e309`, `-1e309`)."""
    value = float(token)
    if not math.isfinite(value):
        raise ValueError("non-finite JSON number")
    return value


def _check_json_depth(text: str, max_depth: int = _MAX_JSON_DEPTH) -> None:
    """Reject JSON nested deeper than `max_depth` in one string-aware O(N) pass."""
    depth = 0
    in_string = False
    escaped = False
    for ch in text:
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
        elif ch == '"':
            in_string = True
        elif ch == "{" or ch == "[":
            depth += 1
            if depth > max_depth:
                raise ValueError("JSON nesting depth exceeded")
        elif ch == "}" or ch == "]":
            if depth > 0:
                depth -= 1


def _reject_surrogates(value: object) -> None:
    """Iteratively refuse lone UTF-16 surrogates across all keys and strings in parsed JSON."""
    stack: list[object] = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, str):
            try:
                item.encode("utf-8")
            except UnicodeEncodeError:
                raise ValueError("unpaired UTF-16 surrogate") from None
        elif isinstance(item, dict):
            for key, val in item.items():
                if isinstance(key, str):
                    try:
                        key.encode("utf-8")
                    except UnicodeEncodeError:
                        raise ValueError("unpaired UTF-16 surrogate") from None
                stack.append(val)
        elif isinstance(item, list):
            stack.extend(item)


def _json(body: bytes):
    try:
        text = body.decode("utf-8")
        _check_json_depth(text)
        value = json.loads(
            text,
            object_pairs_hook=_no_duplicate_keys,
            parse_constant=_reject_constant,
            parse_float=_parse_finite_float,
        )
        if type(value) is not dict:
            return None
        _reject_surrogates(value)
    except (UnicodeDecodeError, ValueError, RecursionError):
        return None
    return value


def _message_id(body: bytes) -> str | None:
    value = _json(body)
    sid = value.get("sid") if value is not None else None
    return sid if type(sid) is str and _SID.match(sid) else None


def _code(body: bytes) -> int | None:
    """The answer's numeric `code`, when it is an integer in the bounded range; else None."""
    value = _json(body)
    code = value.get("code") if value is not None else None
    return code if type(code) is int and 0 < code <= _CODE_LIMIT else None


def _refused(status: int, body: bytes) -> str:
    code = _code(body)
    if code is not None:
        return f"refused by the provider: HTTP {status}, code {code}"
    return f"refused by the provider: HTTP {status}"


def _classify(reply: transport.Reply):
    status = reply.status
    if 200 <= status < 300:
        sid = _message_id(reply.body)
        return (None, sid) if sid is not None else (SendAmbiguous, NO_ID)
    if status in (307, 308):
        return SendRefused, _refused(status, reply.body)
    if 300 <= status < 400:
        return SendAmbiguous, f"a redirect that may follow processing: HTTP {status}"
    if status == 429:
        return SendAmbiguous, "throttled by the provider, outcome not certain: HTTP 429"
    if 400 <= status < 500:
        if status == 400 and _code(reply.body) in ONE_RECIPIENT_CODES:
            return _for_one_recipient, _refused(status, reply.body)
        return SendRefused, _refused(status, reply.body)
    if 500 <= status < 600:
        return SendAmbiguous, f"provider error after the request: HTTP {status}"
    return SendAmbiguous, f"an unexpected answer: HTTP {status}"
