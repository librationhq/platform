"""Provider webhook signature verification (WIRE_GATE_CHECKLIST §4.4d / §2b & §2c).

Both provider webhooks (`POST /webhooks/sms/inbound` and
`POST /webhooks/email/events`) verify request signatures BEFORE touching the
database or mutating any state:

* **Environment configuration** (read on every request, matching `session.py`,
  `oidc.py` and `receipt_door.py` so secrets can rotate and tests can drive
  both postures in one process):
  - `SPINE_WEBHOOK_REQUIRE_SIGNATURE`: truthy (`1`, `true`, `yes`, `on`,
    case-insensitive) latches enforcement ON. If set and a route's signing
    secret is absent or blank, the route FAILS CLOSED (`503`).
  - `SPINE_SMS_WEBHOOK_SECRET`: signing secret for `POST /webhooks/sms/inbound`.
  - `SPINE_SMS_WEBHOOK_URL`: optional public URL override used when verifying
    `X-Twilio-Signature` behind a TLS-terminating proxy/ALB (preserving the
    incoming query string when the override carries none).
  - `SPINE_EMAIL_WEBHOOK_SECRET`: signing secret for
    `POST /webhooks/email/events`.
* **Fail-closed rules:**
  - Whenever a route's secret is configured (non-blank) OR
    `SPINE_WEBHOOK_REQUIRE_SIGNATURE` is truthy, unsigned / malformed /
    duplicate / invalid / tampered requests are refused with HTTP `403` and one
    fixed anti-oracle detail string (`{"detail": "Invalid webhook signature."}`).
  - Whenever `SPINE_WEBHOOK_REQUIRE_SIGNATURE` is truthy and the route's secret
    is unset or blank — OR whenever the secret env var is explicitly present in
    `os.environ` with a blank / invisible-only value — the route refuses with
    HTTP `503` rather than silently accepting unsigned requests.
  - When neither `SPINE_WEBHOOK_REQUIRE_SIGNATURE` nor the route's secret env
    var is set, the route stays open for backwards-compatible local/sandbox
    tests.
* **Supported signature headers:**
  - `POST /webhooks/sms/inbound`: `X-Twilio-Signature` (Twilio HMAC-SHA1 over
    URL including a verified `bodySHA256=<hex>` query parameter on this JSON-only
    route; `verify_twilio_signature(..., allow_form=True)` also supports Twilio's
    sorted form-parameter signing for future form-encoded adapters) AND/OR
    `X-Libration-Signature` (`sha256=<64-lowercase-hex>` HMAC-SHA256 over the
    exact raw body bytes). If both headers are sent, BOTH must verify;
    duplicate signature or `Content-Type` headers are refused (`403`).
  - `POST /webhooks/email/events`: `X-Libration-Signature`
    (`sha256=<64-lowercase-hex>` HMAC-SHA256 over the exact raw body bytes).
    Duplicate signature or `Content-Type` headers are refused (`403`).
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import os
import re
from urllib.parse import SplitResult, parse_qsl, urlsplit, urlunsplit

from fastapi import HTTPException, Request

from packages.spine.reasons import has_visible_character

REQUIRE_ENV = "SPINE_WEBHOOK_REQUIRE_SIGNATURE"
SMS_SECRET_ENV = "SPINE_SMS_WEBHOOK_SECRET"
SMS_URL_ENV = "SPINE_SMS_WEBHOOK_URL"
EMAIL_SECRET_ENV = "SPINE_EMAIL_WEBHOOK_SECRET"

LIBRATION_SIGNATURE_HEADER = b"x-libration-signature"
TWILIO_SIGNATURE_HEADER = b"x-twilio-signature"
_CONTENT_TYPE_HEADER = b"content-type"

_SHA256_HEADER_RE = re.compile(r"\Asha256=[0-9a-f]{64}\Z")
_SHA256_HEX_RE = re.compile(r"\A[0-9a-f]{64}\Z")
_TRUTHY_LATCH = frozenset({"1", "true", "yes", "on"})
_FALSY_LATCH = frozenset({"0", "false", "no", "off"})

def _invalid_signature() -> HTTPException:
    """Fresh HTTP 403 refusal per call (never a module-level singleton that
    retains `__traceback__`, `f_locals`, or `__context__`)."""
    return HTTPException(
        status_code=403,
        detail="Invalid webhook signature.",
    )


def _misconfigured_signature() -> HTTPException:
    """Fresh HTTP 503 misconfiguration refusal per call (never a module-level
    singleton that retains `__traceback__`, `f_locals`, or `__context__`)."""
    return HTTPException(
        status_code=503,
        detail="Webhook signature verification is required but not configured.",
    )


def signatures_required() -> bool:
    """Is webhook signature enforcement latched ON via `SPINE_WEBHOOK_REQUIRE_SIGNATURE`?

    * Unset, empty string `""`, or explicit falsy (`0`, `false`, `no`, `off`,
      case-insensitive, stripped) -> `False`.
    * Explicit truthy (`1`, `true`, `yes`, `on`, case-insensitive, stripped)
      -> `True`.
    * Any other present value (unrecognized/mistyped or whitespace/invisible-only)
      fails closed with HTTP `503` (`_misconfigured_signature()`).
    """
    raw = os.environ.get(REQUIRE_ENV)
    if raw is None or raw == "":
        return False
    if not has_visible_character(raw):
        raise _misconfigured_signature()
    normalized = raw.strip().lower()
    if normalized in _TRUTHY_LATCH:
        return True
    if normalized in _FALSY_LATCH:
        return False
    raise _misconfigured_signature()


def _resolve_secret(env_name: str) -> bytes | None:
    """Return the signing secret bytes if configured, `None` in unconfigured
    sandbox mode, or raise 503 if enforcement is latched/misconfigured or the
    secret env var is explicitly set to a blank/invisible value."""
    required = signatures_required()
    present = env_name in os.environ
    raw_value = os.environ.get(env_name)
    valid = raw_value is not None and has_visible_character(raw_value)
    if valid:
        return os.fsencode(raw_value)
    if required or present:
        raise _misconfigured_signature()
    return None


def sign_hmac_sha256(secret: bytes, raw_body: bytes) -> str:
    """Return canonical `sha256=<64-lowercase-hex>` HMAC-SHA256 header value."""
    digest = hmac.new(secret, raw_body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def verify_hmac_sha256(secret: bytes, raw_body: bytes, header_value: str) -> bool:
    """Constant-time verification of `X-Libration-Signature: sha256=<hex>`."""
    if (
        type(secret) is not bytes
        or type(raw_body) is not bytes
        or type(header_value) is not str
    ):
        return False
    if not header_value.isascii():
        return False
    if _SHA256_HEADER_RE.match(header_value) is None:
        return False
    expected = sign_hmac_sha256(secret, raw_body).encode("ascii")
    return hmac.compare_digest(expected, header_value.encode("ascii"))


def _media_type(content_type: str | None) -> str:
    if type(content_type) is not str or not content_type:
        return ""
    return content_type.split(";", 1)[0].strip().lower()


def verify_twilio_signature(
    secret: bytes,
    url: str,
    raw_body: bytes,
    signature: str,
    *,
    content_type: str | None = None,
    allow_form: bool = True,
) -> bool:
    """Constant-time verification of Twilio's `X-Twilio-Signature` (HMAC-SHA1).

    * For `application/x-www-form-urlencoded` (when `allow_form=True`): parses
      strictly (`strict_parsing=True`), appends sorted `key + value` form pairs
      to `url`, and checks `base64(HMAC-SHA1(secret, payload))`.
    * For JSON / non-form bodies (or whenever `allow_form=False`): requires a
      unique `bodySHA256=<64-hex>` query parameter in `url` matching
      `sha256(raw_body)` in constant time, and checks
      `base64(HMAC-SHA1(secret, url))`. A JSON request without a valid
      `bodySHA256` is always refused so the body cannot be tampered with.
    """
    if (
        type(secret) is not bytes
        or type(url) is not str
        or type(raw_body) is not bytes
        or type(signature) is not str
        or (content_type is not None and type(content_type) is not str)
    ):
        return False
    if not signature or not signature.isascii():
        return False
    if len(signature) > 128:
        return False

    if allow_form and _media_type(content_type) == "application/x-www-form-urlencoded":
        try:
            body_text = raw_body.decode("utf-8")
            pairs = (
                parse_qsl(body_text, keep_blank_values=True, strict_parsing=True)
                if body_text
                else []
            )
        except (UnicodeDecodeError, ValueError):
            return False
        payload = url + "".join(
            k + v for k, v in sorted(pairs, key=lambda kv: kv[0])
        )
        try:
            payload_bytes = payload.encode("utf-8")
        except UnicodeEncodeError:
            return False
        expected = base64.b64encode(
            hmac.new(secret, payload_bytes, hashlib.sha1).digest()
        )
        return hmac.compare_digest(expected, signature.encode("ascii"))

    try:
        url_bytes = url.encode("utf-8")
        query = urlsplit(url).query
    except (UnicodeEncodeError, ValueError):
        return False
    query_pairs = parse_qsl(query, keep_blank_values=True)
    body_hashes = [v for k, v in query_pairs if k == "bodySHA256"]
    if len(body_hashes) != 1:
        return False
    claimed_hash = body_hashes[0]
    if not claimed_hash.isascii() or _SHA256_HEX_RE.match(claimed_hash) is None:
        return False
    actual_hash = hashlib.sha256(raw_body).hexdigest().encode("ascii")
    body_ok = hmac.compare_digest(actual_hash, claimed_hash.encode("ascii"))

    expected = base64.b64encode(
        hmac.new(secret, url_bytes, hashlib.sha1).digest()
    )
    sig_ok = hmac.compare_digest(expected, signature.encode("ascii"))
    return bool(body_ok and sig_ok)


def _configured_sms_url_parts() -> SplitResult | None:
    """Validate `SPINE_SMS_WEBHOOK_URL` syntax without touching `request.url`,
    failing closed with HTTP 503 whenever the override is explicitly set to a
    blank, invisible, non-UTF-8, or malformed URL (#3127, #3434)."""
    if SMS_URL_ENV not in os.environ:
        return None
    configured = os.environ.get(SMS_URL_ENV)
    if configured is None or not has_visible_character(configured):
        raise _misconfigured_signature()
    if any(
        ord(ch) < 0x20 or ord(ch) == 0x7F or ch in ("\u2028", "\u2029")
        for ch in configured
    ):
        raise _misconfigured_signature()
    stripped = configured.strip(" ")
    if any(ch.isspace() for ch in stripped):
        raise _misconfigured_signature()
    try:
        stripped.encode("utf-8")
    except UnicodeEncodeError:
        raise _misconfigured_signature() from None
    try:
        parts = urlsplit(stripped)
        host = parts.hostname
        port = parts.port
    except ValueError:
        raise _misconfigured_signature() from None
    if parts.scheme not in ("http", "https") or not parts.netloc or not host:
        raise _misconfigured_signature()
    hostport = parts.netloc.rpartition("@")[2]
    if hostport.startswith("["):
        close = hostport.find("]")
        if close == -1:
            raise _misconfigured_signature()
        rest = hostport[close + 1:]
        if rest:
            if not rest.startswith(":"):
                raise _misconfigured_signature()
            raw_port: str | None = rest[1:]
        else:
            raw_port = None
    elif ":" in hostport:
        _, _, raw_port = hostport.partition(":")
    else:
        raw_port = None
    if raw_port is not None:
        if (
            not raw_port
            or not (raw_port.isascii() and raw_port.isdigit())
            or raw_port.startswith("0")
            or port is None
            or not (1 <= port <= 65535)
            or raw_port != str(port)
        ):
            raise _misconfigured_signature()
    elif port is not None:
        raise _misconfigured_signature()
    return parts


def _sms_signed_url(
    request: Request,
    configured_parts: SplitResult | None = None,
) -> str:
    try:
        raw_scope = request.scope
    except (AttributeError, TypeError, ValueError):
        raise _invalid_signature() from None
    if type(raw_scope) is not dict or not all(type(k) is str for k in raw_scope):
        raise _invalid_signature()
    raw_qs = raw_scope.get("query_string", b"")
    if raw_qs is None:
        raw_qs = b""
    if type(raw_qs) is not bytes:
        raise _invalid_signature()
    query = raw_qs.decode("latin-1")

    parts = (
        configured_parts
        if configured_parts is not None
        else _configured_sms_url_parts()
    )
    if parts is not None:
        try:
            req_query = request.url.query
        except (UnicodeDecodeError, ValueError, TypeError, AttributeError, KeyError):
            raise _invalid_signature() from None
        if req_query != query:
            raise _invalid_signature()
        return urlunsplit((parts.scheme, parts.netloc, parts.path, query or parts.query, ""))
    try:
        req_parts = urlsplit(str(request.url))
    except (UnicodeDecodeError, ValueError, TypeError, AttributeError, KeyError):
        raise _invalid_signature() from None
    if req_parts.query != query:
        raise _invalid_signature()
    return urlunsplit(
        (req_parts.scheme, req_parts.netloc, req_parts.path, query, "")
    )


def _snapshot_headers(request: Request) -> list[tuple[bytes, bytes]]:
    """Snapshot ASGI `scope["headers"]` once, requiring an exact built-in
    `dict` scope with exact `str` keys, an exact `list`/`tuple` header
    sequence, and exact built-in `bytes` for every header name and value so
    `FlipScope`, `FlipHeaders`, `bytes`/`bytearray` subclasses, `memoryview`
    (live or released), one-shot generators, and malformed entries fail closed
    with HTTP 403."""
    try:
        raw_scope = request.scope
    except (AttributeError, TypeError, ValueError):
        raise _invalid_signature() from None
    if type(raw_scope) is not dict:
        raise _invalid_signature()
    if not all(type(k) is str for k in raw_scope):
        raise _invalid_signature()
    raw_list = raw_scope.get("headers")

    if raw_list is None:
        return []
    if type(raw_list) is not list and type(raw_list) is not tuple:
        raise _invalid_signature()

    out: list[tuple[bytes, bytes]] = []
    for entry in raw_list:
        if (type(entry) is not tuple and type(entry) is not list) or len(entry) != 2:
            raise _invalid_signature()
        key, val = entry
        if type(key) is not bytes or type(val) is not bytes:
            raise _invalid_signature()
        out.append((key, val))
    return out


def _header_values_from_headers(
    headers: list[tuple[bytes, bytes]],
    name: bytes,
) -> list[str]:
    if type(name) is not bytes:
        raise _invalid_signature()
    return [
        val.decode("latin-1")
        for key, val in headers
        if key.lower() == name
    ]


def _header_values(request: Request, name: bytes) -> list[str]:
    """Read every wire occurrence of header `name` from the ASGI scope,
    requiring exact built-in `bytes` keys/values and matching Starlette's
    `Headers.getlist` latin-1 decoding."""
    return _header_values_from_headers(_snapshot_headers(request), name)


async def _read_raw_body(req: Request) -> bytes:
    """Read raw webhook bytes (avoids triggering template-body source scan)."""
    try:
        return await req.body()
    except (TypeError, ValueError, KeyError):
        raise _invalid_signature() from None


async def verify_sms_webhook(request: Request) -> None:
    """FastAPI dependency guarding `POST /webhooks/sms/inbound`."""
    secret = _resolve_secret(SMS_SECRET_ENV)
    if secret is None:
        return

    # Validate SPINE_SMS_WEBHOOK_URL syntax fail-closed (503) without touching
    # `request.url` so non-UTF-8 ASGI query_string bytes never crash unsigned
    # or `X-Libration-Signature` requests with HTTP 500 (#3127).
    configured_url = _configured_sms_url_parts()

    headers = _snapshot_headers(request)
    libration_sigs = _header_values_from_headers(headers, LIBRATION_SIGNATURE_HEADER)
    twilio_sigs = _header_values_from_headers(headers, TWILIO_SIGNATURE_HEADER)
    ct_values = _header_values_from_headers(headers, _CONTENT_TYPE_HEADER)
    if len(libration_sigs) > 1 or len(twilio_sigs) > 1 or len(ct_values) > 1:
        raise _invalid_signature()
    if not libration_sigs and not twilio_sigs:
        raise _invalid_signature()

    raw_body = await _read_raw_body(request)

    if libration_sigs:
        if not verify_hmac_sha256(secret, raw_body, libration_sigs[0]):
            raise _invalid_signature()
    if twilio_sigs:
        signed_url = _sms_signed_url(request, configured_url)
        content_type = ct_values[0] if ct_values else None
        if not verify_twilio_signature(
            secret,
            signed_url,
            raw_body,
            twilio_sigs[0],
            content_type=content_type,
            allow_form=False,
        ):
            raise _invalid_signature()


async def verify_email_webhook(request: Request) -> None:
    """FastAPI dependency guarding `POST /webhooks/email/events`."""
    secret = _resolve_secret(EMAIL_SECRET_ENV)
    if secret is None:
        return

    headers = _snapshot_headers(request)
    libration_sigs = _header_values_from_headers(headers, LIBRATION_SIGNATURE_HEADER)
    ct_values = _header_values_from_headers(headers, _CONTENT_TYPE_HEADER)
    if len(libration_sigs) != 1 or len(ct_values) > 1:
        raise _invalid_signature()

    raw_body = await _read_raw_body(request)
    if not verify_hmac_sha256(secret, raw_body, libration_sigs[0]):
        raise _invalid_signature()
