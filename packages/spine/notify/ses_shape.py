"""THE SES-SHAPED EMAIL ADAPTER (#502, the email slice): `notify/email.py`'s seam, spoken in the shape of an
SES-v2-compatible provider, over the loopback transport (`wire_transport.py`), to a provider fake in its own process.

**WIRED BY A PORT.** `notify/wires.py` constructs it when the worker is started with the email fake's port beside
the SMS fake's, and nothing else. The notice drive sends a resident's email row through it, opening the wire before
the row moves (`open_send`, below; `provider.opened`), so a provider that cannot be reached leaves the row owed. Its
witness is `tests/test_started_worker_emails.py`, against `tests/email_provider_fake.py`.

**NO REQUEST SIGNING: A PLACEHOLDER CREDENTIAL.** A real SES request is signed (SigV4). This adapter presents one
fixed placeholder header instead (`PLACEHOLDER_SCHEME` and the base64 of `account:secret`), which the fake checks
and refuses when wrong. Real signing, and the provider's qualification, are owed before any real provider is used;
the only destination this adapter can reach is `LOOPBACK`.

**THE SHAPE** (general knowledge of the provider's public API, not verified today): `POST /v2/email/outbound-emails`
with a JSON body of `FromEmailAddress`, `Destination.ToAddresses` (one address) and `Content.Simple` (a `Subject`
and a text `Body`, UTF-8); a 2xx answer carries a `MessageId`. The caller's `client_ref` is not sent.

**EVERY OUTCOME, ONE RULE** (the SMS adapter's table, `twilio_shape.py`, for this provider):

| What happened | Raised |
|---|---|
| the address is not one address in the fictional domains (`pii.EMAIL`, `pii.registered_email`) | `SendRefused`, before any byte is built |
| the request could not be built; the provider could not be reached (nothing written) | `SendNotAttempted` |
| a complete 2xx carrying a well-formed `MessageId` | returns it |
| a complete 2xx without one; any 3xx but 307 and 308; 429; 5xx; any other status | `SendAmbiguous` |
| 307, 308, or any other complete 4xx | `SendRefused` (the status only) |
| anything else after the first byte was written | `SendAmbiguous` |

An accepted email is `dispatched` (`send._ACCEPT_STATE`): the provider's yes is an acceptance, never a delivery.

**NOTHING IT RAISES CARRIES A VALUE.** Fixed words and an HTTP status; never the provider's message (which can name
the address), the subject, the body, a header, the account or the credential. Every outcome is decided first and
raised afterwards, outside any `except` block, so no library exception travels on as a chained context.

**`wire` IS "fake" AND THE CLASS IS `fictional_only`** (ruling 71: a fake's states are disclosed as a fake's): the
notice drive refuses to drive it on a campus that is not synthetic (`send._enclosure`).
"""
from __future__ import annotations

import base64
import json
import re

from packages.spine import pii
from packages.spine.notify import wire_transport as transport
from packages.spine.notify.provider import SendAmbiguous, SendNotAttempted, SendRefused
from packages.spine.notify.twilio_shape import DEADLINE_CEILING, DEADLINE_FLOOR

#: PROVISIONAL (ruling 72; not yet registered: the register of provisional settings is the founder's): the email
#: wire's connect deadline and whole-call deadline, in seconds; the SMS wire's numbers. `wires.assemble` refuses
#: the boot unless `budget.SEND_BUDGET_SECONDS` plus the total is under `send.SEND_UNKNOWN_SECONDS`.
EMAIL_CONNECT_SECONDS = 5.0
EMAIL_TOTAL_SECONDS = 20.0

PATH = b"/v2/email/outbound-emails"
#: The placeholder credential's scheme: a name that says what it is, so it is never taken for a signature.
PLACEHOLDER_SCHEME = b"LIBRATION-LOOPBACK-PLACEHOLDER"
_ACCOUNT = re.compile(r"\A[A-Za-z0-9_-]{1,64}\Z")
_CREDENTIAL = re.compile(r"\A[\x21-\x7e]{1,256}\Z")
#: A message id this adapter records: bounded, and with nothing an address could be spelled in.
_MESSAGE_ID = re.compile(r"\A[0-9A-Za-z][0-9A-Za-z-]{0,99}\Z")

OUTSIDE_DOMAINS = "not sent: the address is outside the fictional domains"
NO_ID = "an accepting answer without a message id"


def is_fictional_address(endpoint) -> bool:
    """Is `endpoint` exactly one address whose domain is in the product's fictional register?"""
    if type(endpoint) is not str or not endpoint.isascii():
        return False
    raw = endpoint.encode("ascii")
    return pii.EMAIL.fullmatch(raw) is not None and pii.registered_email(raw)


def _seconds(value) -> bool:
    return type(value) in (int, float) and DEADLINE_FLOOR <= value <= DEADLINE_CEILING


class SesShapedEmail:
    """An `EmailAdapter` (`notify/email.py`) over an SES-compatible provider on loopback. See the module's
    docstring."""

    wire = "fake"
    #: THIS WIRE MAY CARRY ONLY FICTIONAL DATA, declared on the class (`send._enclosure`).
    fictional_only = True

    def __init__(self, *, port: int, account: str, secret: str, sender: str,
                 connect_seconds: float = EMAIL_CONNECT_SECONDS, total_seconds: float = EMAIL_TOTAL_SECONDS):
        # Every refusal is fixed words: the value is never repeated back.
        if type(port) is not int or not 1 <= port <= 65535:
            raise ValueError("SesShapedEmail: the port must be an integer from 1 to 65535")
        if type(account) is not str or _ACCOUNT.match(account) is None:
            raise ValueError("SesShapedEmail: the account must be 1 to 64 letters, digits, '-' or '_'")
        if type(secret) is not str or _CREDENTIAL.match(secret) is None:
            raise ValueError("SesShapedEmail: the credential must be visible ASCII, with no space or control "
                             "character")
        if not is_fictional_address(sender):
            raise ValueError("SesShapedEmail: the sender is outside the fictional domains")
        if not (_seconds(connect_seconds) and _seconds(total_seconds) and connect_seconds <= total_seconds):
            raise ValueError("SesShapedEmail: the deadlines must be seconds from 0.25 to 30, connect within total")
        self._port = port
        self._authorization = PLACEHOLDER_SCHEME + b" " + base64.b64encode(f"{account}:{secret}".encode("ascii"))
        self._sender = sender
        self._connect_seconds = float(connect_seconds)
        self._total_seconds = float(total_seconds)

    def __repr__(self) -> str:
        return f"SesShapedEmail(wire={self.wire!r}, port={self._port})"

    def send(self, *, endpoint: str, subject: str, body: str, client_ref: str) -> str:
        """Deliver; return the provider's message id. Raise by the module's table. `client_ref` is not sent."""
        opened = self.open_send(endpoint=endpoint, subject=subject, body=body, client_ref=client_ref)
        return opened.send()

    def open_send(self, *, endpoint: str, subject: str, body: str, client_ref: str) -> "OpenSend":
        """THE SAME SEND IN TWO STEPS (`provider.opened`): the wall, the request built, and the connection made,
        writing nothing; then `OpenSend.send()` writes the request and reads the answer. Raises `SendRefused` (the
        wall) or `SendNotAttempted` (not built; not reached) before the caller moves its record."""
        kind, value = self._prepare(endpoint, subject, body)
        if kind is None:
            request = value
            kind, value = _outcome(lambda: transport.connect(self._port, connect_seconds=self._connect_seconds,
                                                             total_seconds=self._total_seconds))
            if kind is None:
                return OpenSend(value, request)
        raise kind(value)  # outside any `except`: nothing is chained to it

    def _prepare(self, endpoint, subject, body):
        """`(None, request bytes)` or `(exception class, fixed text)`, before any socket exists. Never raises."""
        if not is_fictional_address(endpoint):
            return SendRefused, OUTSIDE_DOMAINS
        try:
            return None, self._request(endpoint, subject, body)
        except Exception:  # noqa: BLE001 — whatever it was, nothing was written
            return SendNotAttempted, transport.NOT_BUILT

    def _request(self, endpoint: str, subject: str, body: str) -> bytes:
        """The whole request, as bytes, before any socket exists."""
        if type(subject) is not str or type(body) is not str:
            raise TypeError("subject or body")
        document = json.dumps(
            {"FromEmailAddress": self._sender, "Destination": {"ToAddresses": [endpoint]},
             "Content": {"Simple": {"Subject": {"Data": subject, "Charset": "UTF-8"},
                                    "Body": {"Text": {"Data": body, "Charset": "UTF-8"}}}}},
            ensure_ascii=True, separators=(",", ":")).encode("ascii")
        port = str(self._port).encode("ascii")
        return (b"POST " + PATH + b" HTTP/1.1\r\n"
                b"Host: " + transport.LOOPBACK.encode("ascii") + b":" + port + b"\r\n"
                b"Authorization: " + self._authorization + b"\r\n"
                b"Content-Type: application/json\r\n"
                b"Content-Length: " + str(len(document)).encode("ascii") + b"\r\n"
                b"Accept: application/json\r\n"
                b"Connection: close\r\n"
                b"User-Agent: libration-spine-email\r\n"
                b"\r\n" + document)


class OpenSend:
    """One send with its connection open and nothing written (`SesShapedEmail.open_send`)."""

    def __init__(self, connection: transport.Connection, request: bytes):
        self._connection, self._request = connection, request

    def send(self) -> str:
        """Write the request and read the answer: the message id, or raise by the module's table. Closes the
        connection."""
        try:
            kind, value = _outcome(lambda: self._connection.exchange(self._request))
            if kind is None:
                kind, value = _classify(value)
        finally:
            self._connection.close()
        if kind is None:
            return value
        raise kind(value)  # outside any `except`: nothing is chained to it

    def close(self) -> None:
        """End it unwritten (the record could not move: a freeze, another worker, an ended notice)."""
        self._connection.close()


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


def _message_id(body: bytes) -> str | None:
    try:
        value = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, ValueError, RecursionError):
        return None
    found = value.get("MessageId") if type(value) is dict else None
    return found if type(found) is str and _MESSAGE_ID.match(found) else None


def _classify(reply: transport.Reply):
    status = reply.status
    if 200 <= status < 300:
        found = _message_id(reply.body)
        return (None, found) if found is not None else (SendAmbiguous, NO_ID)
    if status in (307, 308) or (400 <= status < 500 and status != 429):
        return SendRefused, f"refused by the provider: HTTP {status}"
    if 300 <= status < 400:
        return SendAmbiguous, f"a redirect that may follow processing: HTTP {status}"
    if status == 429:
        return SendAmbiguous, "throttled by the provider, outcome not certain: HTTP 429"
    if 500 <= status < 600:
        return SendAmbiguous, f"provider error after the request: HTTP {status}"
    return SendAmbiguous, f"an unexpected answer: HTTP {status}"
