"""THE CAMPUS IdP — the identity half of the T1 crossing, and ONLY that half.

**THE AUTHORITY IS THE FOUNDER'S RULING C3-1c (THE THIRD COUNCIL,
2026-08-13):** *"T1 CROSSING GO — REAL IdP … OIDC authorization-code, the IdP
replaces only the password check — the operator DIRECTORY stays the authority
and the witnessed-seat architecture stands unchanged."*

This module knows how to ask an identity provider *who is this person* and how
to refuse every answer that is not provably the provider's. It knows nothing
about seats, sessions, tenants or the database — `api/session.py` owns all of
that, unchanged. The split is the `understand/client.py` precedent: the layer
that holds the socket is not the layer that decides what an answer MEANS.

**ONE RETURN VALUE, AND IT IS A SUBJECT.** `validate_id_token` returns the
`sub` claim of a token that passed every check, or `None`. `None` is the ONLY
failure signal — a bad signature, a wrong audience, an expired token and a
replayed nonce are indistinguishable to the caller, which is what lets the
route turn all of them into one flat refusal (the `_verify_token` contract in
`session.py`, kept deliberately identical).

── THE DEPENDENCY TRUTH, MEASURED BEFORE A LINE WAS WRITTEN ────────────────
This repo declares four runtime dependencies (`packages/spine/pyproject.toml`:
psycopg, fastapi, uvicorn, procrastinate) and one test dependency (httpx).
**There is no JOSE library, no PyJWT and no `cryptography` in the tree**, and
D-081.4 makes adding one a declared, pinned act rather than an import. So the
RS256 verification below is stdlib arithmetic: `pow()` is modular
exponentiation, `hashlib` is the digest, and RSASSA-PKCS1-v1_5 verification is
"raise the signature to the public exponent, then check the result equals the
padded digest".

**IT IS WRITTEN THE ONE WAY THAT IS SAFE TO WRITE BY HAND.** The classic
forgeries against hand-rolled RSA verification (Bleichenbacher's e=3 attack
and the BERserk family) all defeat verifiers that PARSE the recovered block —
scan for `00`, skip padding, then read a digest from wherever it lands. This
one never parses: it CONSTRUCTS the block a correct signature must produce and
compares the whole thing, byte for byte, in constant time. There is no
position for an attacker to slide anything into. The public key is public
data, so nothing secret rides this path at all.

**WHETHER THIS SHOULD BE A DEPENDENCY INSTEAD IS THE FOUNDER'S CALL — §11-A41
carries it.** If he wants `pyjwt[crypto]` in the declared set, everything
below `_rs256_ok` is deleted and the call becomes `jwt.decode(...)`; nothing
above it moves.

── WHAT IS NOT HERE, AND WHY ───────────────────────────────────────────────
* **No discovery cache.** Two extra GETs per sign-in against an endpoint
  designed to be polled. A cache is a staleness bug waiting for a key
  rotation; add one when a measurement asks for it, not before.
* **No refresh tokens, no userinfo, no logout at the IdP.** The session this
  produces is the one `session.py` already mints and already expires (12h),
  and a back-channel logout has nowhere to land while sessions are stateless
  (that residue is named in `session.py::logout` and is unchanged by this
  arc).
* **No `at_hash`/`auth_time`/`acr`.** The code flow hands the ID token
  straight back over TLS from the token endpoint, which is what makes
  `at_hash` optional; the rest are policy claims nobody here has ruled on.
* **No PKCE (RFC 7636).** This is a CONFIDENTIAL client — it authenticates the
  code exchange with a secret the browser never holds, which is the protection
  PKCE was designed to add for PUBLIC clients that have no secret. S256 PKCE is
  a cheap extra binding some providers now require and a founder may want
  regardless; it is `code_challenge` on the redirect + `code_verifier` on the
  exchange, no new dependency — disclosed here (§11-A41) rather than built.
"""
from __future__ import annotations

import base64
import errno
import hashlib
import hmac
import http.client
import ipaddress
import json
import math
import os
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from packages.spine.reasons import is_visible_single_line

#: Every network leg of the crossing gets the same ceiling. An identity
#: provider that cannot answer in this long has failed the sign-in, and an
#: operator waiting on a hung socket learns nothing from waiting longer.
HTTP_TIMEOUT_SECONDS = 5.0

#: Maximum number of distinct validated IP endpoints attempted during one
#: connection setup (bounds multi-IP DNS fan-out alongside the shared deadline).
MAX_PINNED_ENDPOINTS = 8

#: What one document from the provider may weigh. Discovery documents and JWKS
#: are small; the bound exists so a hostile or broken endpoint cannot stream a
#: worker to death (the `MAX_STREAM_BYTES` reasoning in `understand/client.py`,
#: at this module's much smaller scale).
MAX_DOCUMENT_BYTES = 256 * 1024

#: Clocks drift. Sixty seconds is the usual allowance, applied to `exp`
#: (a token that expired within the last minute is honoured) and `iat`
#: (a token issued up to one minute ahead of our clock is honoured; anything
#: further in the future or negative is refused).
CLOCK_SKEW_SECONDS = 60

#: An issuer signing with less than this is a broken issuer, whatever its
#: arithmetic says. Every real provider is 2048 or above.
MIN_MODULUS_BITS = 2048

#: The DER of `DigestInfo(SHA-256, NULL)` — the 19 bytes RSASSA-PKCS1-v1_5
#: puts in front of the digest (RFC 8017 §9.2, notes 1).
_SHA256_DIGEST_INFO = bytes.fromhex("3031300d060960864801650304020105000420")

#: Redirects are not followed. A discovery or JWKS URL that answers with a 302
#: is either misconfigured or pointing us somewhere we did not agree to go, and
#: silently following it is how a trusted fetch becomes an untrusted one.
#:
#: The handler answers every redirect status ITSELF, and its answer is "not
#: mine": the opener then raises `HTTPError` carrying the provider's answer,
#: which `_fetch` closes. It never reads `Location`. The standard library's
#: own handler parses `Location` before deciding anything, and one it cannot
#: parse raises `ValueError` there with the answer still open.
#: (`redirect_request` stays refused too, in case a status ever reaches it.)
_REDIRECT_STATUSES = (301, 302, 303, 307, 308)


class IssuerMismatch(ValueError):
    """The provider was REACHED but names itself differently than configured.

    Distinct from an unreachable provider on purpose: this is a
    MISCONFIGURATION (a stale or wrong `SPINE_OIDC_ISSUER`, or a substituted
    document), the far side answered, and that is the likeliest landing-day
    fault — worth telling apart from an outage so the operator is not told the
    provider is down when the deployment's own setting is wrong."""


def ct_eq(a: str, b: str) -> bool:
    """Constant-time string equality that CANNOT RAISE on non-ASCII input.

    `hmac.compare_digest` on two `str` raises `TypeError` the instant either
    holds a non-ASCII code point — and a client controls the `state` query
    param, the session/flow cookie's signature bytes, and the token `nonce`.
    A raise there is a 500 where every docstring promises one flat refusal (the
    F1 the auth panel named at three sites). Comparing BYTES never raises on
    content. One helper, every caller (point-at-one = mean-the-class).

    **`surrogatepass`, NOT `surrogateescape`, AND THE REASON IS THE VERIFY
    DOOR'S F-1.** `surrogateescape` round-trips only U+DC80-U+DCFF, so it
    still RAISES `UnicodeEncodeError` on every other surrogate — this helper
    was non-TOTAL, and its first draft justified itself with the wrong reason
    ("nothing a client can send reaches compare_digest as a str"). What
    actually keeps a client from reaching it is the TRANSPORT: Starlette
    decodes cookies and query params as latin-1 (max U+00FF) or with
    `errors="replace"` (U+FFFD), and neither can emit a surrogate. That is a
    property of a decoder this module does not own, so resting the promise on
    it would put a 500 one codec change away. `surrogatepass` encodes EVERY
    str there is, so the promise is this function's own and holds whatever the
    transport ever decides to hand it."""
    if type(a) is not str or type(b) is not str:
        return False
    return hmac.compare_digest(a.encode("utf-8", "surrogatepass"),
                               b.encode("utf-8", "surrogatepass"))


@dataclass(frozen=True)
class Provider:
    """The campus's registered client. Every field is the founder's and lives
    only in the environment — never in a committed file (the
    `SPINE_SESSION_SECRET` law, applied identically to the client secret)."""
    issuer: str
    client_id: str
    client_secret: str


def provider() -> Provider | None:
    """The configured IdP, or None when this deployment has none.

    **THIS PREDICATE IS THE WHOLE POSTURE SWITCH.** None ⇒ the T0 sandbox
    password stands and the crossing's routes say plainly that they are not
    wired. Not-None ⇒ the crossing is live and the password path is retired.
    Read from the environment EVERY call (the `_secret()` precedent), so a
    deployment can rotate and a witness can drive both postures in one process.

    ALL THREE or nothing: a half-configured deployment is not a crossing, and
    it must never retire the only sign-in it actually has.
    """
    issuer = os.environ.get("SPINE_OIDC_ISSUER", "").strip()
    client_id = os.environ.get("SPINE_OIDC_CLIENT_ID", "").strip()
    secret = os.environ.get("SPINE_OIDC_CLIENT_SECRET", "").strip()
    if not (issuer and client_id and secret):
        return None
    # **THE ISSUER IS KEPT EXACTLY AS CONFIGURED — no trailing slash is
    # trimmed.** OIDC makes the issuer identifier an EXACT string: the `iss`
    # claim must equal it byte for byte, and so must the discovery document's
    # own `issuer`. A normalisation here would quietly disagree with a provider
    # whose identifier really does end in `/` and refuse a correct deployment;
    # the slash is only ever dropped when the well-known PATH is built.
    return Provider(issuer=issuer, client_id=client_id, client_secret=secret)


_FALSY_LATCH = frozenset({"0", "false", "no", "off"})


def required() -> bool:
    """Has the founder DECLARED this deployment SSO-only? `SPINE_OIDC_REQUIRED`,
    default off — so the T0 sandbox is untouched.

    **THIS IS THE LATCH THE AUTH PANEL ORDERED (B2).** `provider()` alone
    fails OPEN: a campus that crossed to its IdP and later LOSES ONE secret
    would silently un-retire the password path and let 0092's PUBLISHED
    `meridian-sandbox` seats sign back in — the most dangerous state (config
    lost) made the most permissive, decided by no human. When the founder SETS
    this flag — his act declaring the crossing binding — a missing or partial
    OIDC config FAILS CLOSED (nobody signs in; the sandbox password does NOT
    return) instead of falling back.

    Fail-closed parsing (#2689, mirroring `webhook_auth.signatures_required`):
    ONLY unset (`None`), exact empty `""`, or an explicit canonical ASCII falsy
    literal (`"0"`, `"false"`, `"no"`, `"off"`, case-insensitive, optional ASCII
    space padding, no control/invisible characters) returns `False`. Any other
    present value — including truthy values, typos (`"enabled"`, `"required"`,
    `"truee"`), whitespace-only (`"   "`), control characters (`"false\\r\\n"`),
    or invisible characters (`"true\\u200b"`, `"0\\u200b"`) — returns `True` so
    a misconfigured latch never silently falls back to sandbox passwords."""
    raw = os.environ.get("SPINE_OIDC_REQUIRED")
    if raw is None or raw == "":
        return False
    if not (raw.isascii() and is_visible_single_line(raw)):
        return True
    lo, hi = 0, len(raw)
    while lo < hi and raw[lo] == " ":
        lo += 1
    while hi > lo and raw[hi - 1] == " ":
        hi -= 1
    return raw[lo:hi].lower() not in _FALSY_LATCH


# ── the transport (stdlib; no new dependency) ───────────────────────────────
def _assert_utf8_scalar_str(value: object, *, label: str = "value") -> str:
    """Refuse non-strings and lone UTF-16 surrogates (U+D800..U+DFFF).

    Python `str` can hold unpaired UTF-16 surrogate code points (for example
    from JSON `\\uD800`..`\\uDFFF` escapes) that cannot be encoded as UTF-8 by
    Starlette `RedirectResponse` or psycopg. Never echoes `value` in errors.
    """
    if type(value) is not str:
        raise ValueError(f"{label} must be a string")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError(f"{label} contains an unpaired UTF-16 surrogate") from None
    return value


def _assert_no_url_controls(value: object, *, label: str = "URL") -> str:
    """Refuse non-strings, lone UTF-16 surrogates, and control/separator chars in URLs."""
    text = _assert_utf8_scalar_str(value, label=label)
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F or ch in ("\u2028", "\u2029")
           for ch in text):
        raise ValueError(f"{label} contains control characters")
    return text


def _reject_surrogates(value: object) -> None:
    """Iteratively refuse lone UTF-16 surrogates across all keys and strings in parsed JSON."""
    stack: list[object] = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, str):
            _assert_utf8_scalar_str(item, label="JSON string")
        elif isinstance(item, dict):
            for key, val in item.items():
                if isinstance(key, str):
                    _assert_utf8_scalar_str(key, label="JSON key")
                stack.append(val)
        elif isinstance(item, list):
            stack.extend(item)


_BLOCKED_HOSTNAMES = frozenset({
    "localhost",
    "localhost.localdomain",
    "ip6-localhost",
    "ip6-loopback",
    "metadata.goog",
})
_BLOCKED_HOST_SUFFIXES = (
    ".localhost",
    ".localhost.localdomain",
    ".metadata.goog",
    ".internal",
    ".local",
    ".home.arpa",
)
_MAX_UNQUOTE_ROUNDS = 8
_BLOCKED_IPV4_NETS = (
    ipaddress.IPv4Network("100.64.0.0/10"),   # RFC 6598 Shared Address Space (CGNAT)
    ipaddress.IPv4Network("192.0.0.0/24"),    # RFC 6890 IETF Protocol Assignments (incl. 192.0.0.9 PCP & 192.0.0.10 TURN anycast)
    ipaddress.IPv4Network("192.31.196.0/24"), # RFC 7535 AS112-v4 Anycast
    ipaddress.IPv4Network("192.52.193.0/24"), # RFC 7450 AMT Anycast
    ipaddress.IPv4Network("192.88.99.0/24"),  # RFC 7526 Deprecated 6to4 Relay Anycast
    ipaddress.IPv4Network("192.175.48.0/24"), # RFC 7534 Direct Delegation AS112 Service
)
_BLOCKED_IPV6_NETS = (
    ipaddress.IPv6Network("::ffff:0:0/96"),    # RFC 4291 IPv4-mapped IPv6 (non-globally-routable)
    ipaddress.IPv6Network("::ffff:0:0:0/96"),  # RFC 2765 IPv4-translated IPv6
    ipaddress.IPv6Network("64:ff9b::/96"),     # RFC 6052 NAT64 Well-Known Prefix
    ipaddress.IPv6Network("64:ff9b:1::/48"),   # RFC 8215 NAT64 Local-Use
    ipaddress.IPv6Network("100::/64"),         # RFC 6666 Discard-Only
    ipaddress.IPv6Network("2001::/23"),        # RFC 6890 IETF Protocol Assignments (Teredo 2001::/32, anycast, ORCHIDv2 2001:20::/28, DRIP 2001:30::/28)
    ipaddress.IPv6Network("2002::/16"),        # RFC 3056 6to4
    ipaddress.IPv6Network("2620:4f:8000::/48"), # RFC 7534 Direct Delegation AS112 Service
)


def _is_public_unicast_ip(
    addr: ipaddress.IPv4Address | ipaddress.IPv6Address,
) -> bool:
    """True only for globally routable public unicast IP addresses (no SSRF/anycast/special-purpose targets)."""
    if (
        not addr.is_global
        or addr.is_loopback
        or addr.is_private
        or addr.is_link_local
        or getattr(addr, "is_site_local", False)
        or addr.is_multicast
        or addr.is_reserved
        or addr.is_unspecified
    ):
        return False
    if isinstance(addr, ipaddress.IPv4Address):
        return not any(addr in net for net in _BLOCKED_IPV4_NETS)
    if any(addr in net for net in _BLOCKED_IPV6_NETS):
        return False
    if addr.ipv4_mapped is not None and not _is_public_unicast_ip(addr.ipv4_mapped):
        return False
    if addr.sixtofour is not None and not _is_public_unicast_ip(addr.sixtofour):
        return False
    if addr.teredo is not None:
        server, client = addr.teredo
        if not (_is_public_unicast_ip(server) and _is_public_unicast_ip(client)):
            return False
    return True


def _is_loopback_ip(
    addr: ipaddress.IPv4Address | ipaddress.IPv6Address,
) -> bool:
    """True only for native IPv4/IPv6 loopback addresses (`127.0.0.0/8`, `::1`)."""
    if isinstance(addr, ipaddress.IPv6Address) and addr.ipv4_mapped is not None:
        return False
    return addr.is_loopback


def _is_numeric_label(label: str) -> bool:
    """True when a DNS label is purely decimal, hexadecimal (`0x...`), or octal (`0o...`)."""
    if not label:
        return False
    if label.isdigit():
        return True
    if label.startswith(("0x", "0X")) and len(label) > 2:
        return all(ch in "0123456789abcdefABCDEF" for ch in label[2:])
    if label.startswith(("0o", "0O")) and len(label) > 2:
        return all(ch in "01234567" for ch in label[2:])
    return False


def _assert_public_host(host: str) -> str:
    """Refuse non-ASCII, non-canonical, loopback, private, link-local, metadata,
    non-canonical numeric, and local hosts; return the canonical lowercase ASCII host."""
    if (
        type(host) is not str
        or not host
        or not host.isascii()
        or "%" in host
        or any(ord(ch) < 0x20 or ord(ch) == 0x7F or ch.isspace() for ch in host)
    ):
        raise ValueError("identity provider host is invalid")
    raw_lower = host.lower()

    try:
        addr = ipaddress.ip_address(raw_lower)
    except ValueError:
        addr = None
    if addr is not None:
        if not _is_public_unicast_ip(addr):
            raise ValueError("identity provider host must be a public address")
        return str(addr)

    if ":" in raw_lower:
        raise ValueError("identity provider host is invalid")

    if (
        raw_lower.startswith(".")
        or raw_lower.endswith(".")
        or ".." in raw_lower
        or len(raw_lower) > 253
    ):
        raise ValueError(
            "identity provider host must not contain empty labels, a trailing dot, or excessive length"
        )

    try:
        ascii_host = raw_lower.encode("idna").decode("ascii").lower()
    except UnicodeError:
        raise ValueError("identity provider host is invalid") from None
    if ascii_host != raw_lower:
        raise ValueError("identity provider host must be canonical ASCII")

    if (
        ascii_host in _BLOCKED_HOSTNAMES
        or any(ascii_host.endswith(suffix) for suffix in _BLOCKED_HOST_SUFFIXES)
    ):
        raise ValueError("identity provider host must be a public host")

    try:
        socket.inet_aton(ascii_host)
    except OSError:
        pass
    else:
        raise ValueError(
            "identity provider host must not be a non-canonical IP address"
        )

    labels = ascii_host.split(".")
    if len(labels) < 2:
        raise ValueError("identity provider host must be a fully qualified public hostname")
    if all(_is_numeric_label(label) for label in labels):
        raise ValueError(
            "identity provider host must not be a non-canonical numeric address"
        )
    for label in labels:
        if (
            not label
            or len(label) > 63
            or label.startswith("-")
            or label.endswith("-")
            or not all("a" <= ch <= "z" or "0" <= ch <= "9" or ch == "-" for ch in label)
        ):
            raise ValueError("identity provider host is invalid")
    return ascii_host


def _assert_clean_issuer_path(path: str) -> None:
    """Refuse `//`, `.`, `..`, and single/multi-encoded path traversal in OIDC issuer paths."""
    if type(path) is not str:
        raise ValueError("the identity provider issuer path must be a string")
    def _check_layer(candidate: str, *, allow_slash: bool) -> None:
        if "\\" in candidate:
            raise ValueError(
                "the identity provider issuer path contains forbidden path traversal"
            )
        if allow_slash:
            if "//" in candidate:
                raise ValueError(
                    "the identity provider issuer path must not contain '//'"
                )
            for segment in candidate.split("/"):
                if segment in (".", ".."):
                    raise ValueError(
                        "the identity provider issuer path must not contain dot segments"
                    )
        elif "/" in candidate or candidate in (".", ".."):
            raise ValueError(
                "the identity provider issuer path contains forbidden path traversal"
            )

    def _check_all_unquote_layers(value: str, *, allow_slash: bool) -> None:
        current = value
        _check_layer(current, allow_slash=allow_slash)
        for _ in range(_MAX_UNQUOTE_ROUNDS):
            decoded = urllib.parse.unquote(current)
            if decoded == current:
                return
            current = decoded
            _check_layer(current, allow_slash=allow_slash)
        if urllib.parse.unquote(current) != current:
            raise ValueError(
                "the identity provider issuer path has excessive percent-encoding"
            )

    for seg in path.split("/"):
        _check_all_unquote_layers(seg, allow_slash=False)
    _check_all_unquote_layers(path, allow_slash=True)


def _extract_canonical_port(netloc: str, parsed_port: int | None) -> int | None:
    """Validate canonical decimal port spelling on `netloc` (no empty `:` or leading zeros)."""
    if netloc.startswith("["):
        close = netloc.find("]")
        if close == -1:
            raise ValueError("identity provider URL is malformed")
        rest = netloc[close + 1:]
        if not rest:
            if parsed_port is not None:
                raise ValueError("identity provider URL has an invalid port")
            return None
        if not rest.startswith(":"):
            raise ValueError("identity provider URL is malformed")
        raw_port = rest[1:]
    elif ":" in netloc:
        _, _, raw_port = netloc.partition(":")
    else:
        if parsed_port is not None:
            raise ValueError("identity provider URL has an invalid port")
        return None
    if (
        not raw_port
        or not (raw_port.isascii() and raw_port.isdigit())
        or raw_port.startswith("0")
        or parsed_port is None
        or parsed_port < 1
        or raw_port != str(parsed_port)
    ):
        raise ValueError("identity provider URL has an invalid port")
    return parsed_port


def _assert_reachable(url: str) -> None:
    """HTTPS to a public host, always — in production, nothing else.

    A campus IdP reached over plain HTTP hands the ID token — and the code
    exchange's client secret — to whoever is on the wire. **The plain-http
    exception exists ONLY for the witness** (a local fake issuer on an
    ephemeral loopback port), and it is GATED to `SPINE_OIDC_ALLOW_HTTP_LOOPBACK`
    — a flag the tests set and a production process does not. So prod refuses
    http even to loopback, closing the SSRF-shaped "http to anywhere" the
    unconditional exception left open; and the flag only ever widens to
    LOOPBACK, which cannot be reached off-host, so even set in error its blast
    radius is one machine.

    Backslashes, userinfo (`user:pass@`), non-public/SSRF targets (cloud
    metadata, loopback over HTTPS, RFC 1918, CGNAT, link-local, multicast,
    IPv4-mapped/6to4/Teredo/NAT64 IPv6, non-canonical octal/hex/integer IPv4,
    local/trailing-dot/empty-label hostnames), and invalid ports are refused
    unconditionally without echoing raw URLs or credentials.
    """
    _assert_no_url_controls(url, label="identity provider URL")
    if "\\" in url:
        raise ValueError("identity provider URL must not contain backslashes")
    if not url or url[0].isspace() or url[-1].isspace():
        raise ValueError(
            "identity provider URL must not have leading or trailing whitespace"
        )
    try:
        parts = urllib.parse.urlsplit(url)
    except ValueError:
        raise ValueError("identity provider URL is malformed") from None
    if "@" in parts.netloc or parts.username is not None or parts.password is not None:
        raise ValueError("identity provider URL must not contain userinfo")
    if any(ch.isspace() for ch in parts.netloc):
        raise ValueError("identity provider URL host contains whitespace")
    if not parts.netloc.isascii():
        raise ValueError("identity provider URL host must be canonical ASCII")
    try:
        parsed_port = parts.port
    except ValueError:
        raise ValueError("identity provider URL has an invalid port") from None
    port = _extract_canonical_port(parts.netloc, parsed_port)
    host = parts.hostname
    if parts.scheme == "http":
        if (
            host in ("127.0.0.1", "::1", "localhost")
            and os.environ.get("SPINE_OIDC_ALLOW_HTTP_LOOPBACK")
        ):
            expected_host = "[::1]" if host == "::1" else host
            netloc_lower = parts.netloc.lower()
            if netloc_lower == expected_host or (
                port is not None and netloc_lower == f"{expected_host}:{port}"
            ):
                return
        raise ValueError(
            "an identity provider must be reached over https: "
            f"{parts.scheme}://{host}"
        )
    if parts.scheme != "https" or not host:
        raise ValueError(
            "an identity provider must be reached over https: "
            f"{parts.scheme}://{host}"
        )
    _assert_public_host(host)


def _format_host_header(
    ascii_host: str,
    port: int | None,
    *,
    default_port: int,
) -> str:
    """Format canonical HTTP `Host` header value without leaking raw pinned IPs."""
    host_part = f"[{ascii_host}]" if ":" in ascii_host else ascii_host
    if port is None or port == default_port:
        return host_part
    return f"{host_part}:{port}"


def _resolve_pinned_endpoints(
    host: str,
    port: int,
    *,
    allow_ip,
) -> list[tuple[int, int, int, tuple]]:
    """Resolve `(host, port)` ONCE and verify `allow_ip` on EVERY returned address."""
    if type(host) is not str or not host:
        raise ValueError("identity provider host is invalid")
    if type(port) is not int or port < 1 or port > 65535:
        raise ValueError("identity provider port is invalid")
    infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    if not infos:
        raise ValueError("identity provider host did not resolve to any address")
    endpoints: list[tuple[int, int, int, tuple]] = []
    seen: set[tuple[int, tuple]] = set()
    for family, socktype, proto, _canonname, sockaddr in infos:
        if family not in (socket.AF_INET, socket.AF_INET6):
            raise ValueError(
                "identity provider host resolved to an unsupported address family"
            )
        if type(sockaddr) is not tuple or len(sockaddr) < 2:
            raise ValueError("identity provider host resolved to an invalid address")
        raw_ip = sockaddr[0]
        resolved_port = sockaddr[1]
        if (
            type(raw_ip) is not str
            or not raw_ip
            or not raw_ip.isascii()
            or "%" in raw_ip
            or type(resolved_port) is not int
            or resolved_port != port
        ):
            raise ValueError("identity provider host resolved to an invalid address")
        if family == socket.AF_INET6 and len(sockaddr) >= 4:
            if type(sockaddr[3]) is not int or sockaddr[3] != 0:
                raise ValueError("identity provider host resolved to a scoped IPv6 address")
        try:
            addr = ipaddress.ip_address(raw_ip)
        except ValueError:
            raise ValueError(
                "identity provider host resolved to an invalid address"
            ) from None
        if not allow_ip(addr):
            raise ValueError("identity provider host resolves to a non-public address")
        key = (family, sockaddr)
        if key not in seen:
            seen.add(key)
            if len(endpoints) < MAX_PINNED_ENDPOINTS:
                endpoints.append((family, socktype, proto, sockaddr))
    if not endpoints:
        raise ValueError("identity provider host did not resolve to any valid address")
    return endpoints


def _connect_pinned_endpoints(
    endpoints: list[tuple[int, int, int, tuple]],
    *,
    timeout,
    source_address,
) -> socket.socket:
    """Connect directly to validated pinned IP endpoints without re-resolving DNS."""
    last_err: OSError | None = None
    has_deadline = (
        timeout is not socket._GLOBAL_DEFAULT_TIMEOUT
        and timeout is not None
    )
    start: float | None = None
    total_timeout: float | None = None
    if has_deadline:
        if not _is_finite_number(timeout) or timeout < 0:
            raise ValueError("identity provider connect timeout is invalid")
        try:
            total_timeout = float(timeout)
        except OverflowError:
            raise ValueError("identity provider connect timeout is invalid") from None
        if not math.isfinite(total_timeout):
            raise ValueError("identity provider connect timeout is invalid")
        start = time.monotonic()

    for idx, (family, socktype, proto, sockaddr) in enumerate(
        endpoints[:MAX_PINNED_ENDPOINTS]
    ):
        sock: socket.socket | None = None
        if start is not None and total_timeout is not None:
            if idx == 0:
                remaining = total_timeout
            else:
                remaining = (start + total_timeout) - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("timed out connecting to identity provider")
        else:
            remaining = None
        try:
            sock = socket.socket(family, socktype, proto)
            if remaining is not None:
                sock.settimeout(remaining)
            elif timeout is None:
                sock.settimeout(None)
            if source_address:
                sock.bind(source_address)
            sock.connect(sockaddr)
            return sock
        except OSError as exc:
            last_err = exc
            if sock is not None:
                sock.close()
        except BaseException:
            if sock is not None:
                sock.close()
            raise
    if last_err is not None:
        raise last_err
    raise OSError("no validated identity provider endpoints available")


def _set_tcp_nodelay(sock: socket.socket) -> None:
    try:
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    except OSError as exc:
        if exc.errno != errno.ENOPROTOOPT:
            raise


class _PinnedHTTPSConnection(http.client.HTTPSConnection):
    """HTTPSConnection that resolves DNS once, checks every IP, and pins the socket."""

    def connect(self) -> None:
        if self._tunnel_host:
            raise ValueError(
                "HTTP proxy tunneling is not supported for identity provider connections"
            )
        ascii_host = _assert_public_host(self.host)
        sys.audit("http.client.connect", self, ascii_host, self.port)
        endpoints = _resolve_pinned_endpoints(
            ascii_host, self.port, allow_ip=_is_public_unicast_ip
        )
        sock = _connect_pinned_endpoints(
            endpoints,
            timeout=self.timeout,
            source_address=self.source_address,
        )
        try:
            _set_tcp_nodelay(sock)
            self.sock = sock
            self.sock = self._context.wrap_socket(
                sock, server_hostname=ascii_host
            )
        except BaseException:
            if self.sock is not None:
                self.close()
            else:
                sock.close()
            raise


def _pin_host_header(req: urllib.request.Request, host_value: str) -> None:
    """Refuse non-exact-str header names and clear any caller-supplied `Host`
    headers (any casing) before pinning."""
    for k in [name for name, _ in req.header_items()]:
        if type(k) is not str:
            raise ValueError("identity provider request header name must be str")
        if k.lower() == "host":
            req.remove_header(k)
    req.add_unredirected_header("Host", host_value)


class _PinnedHTTPSHandler(urllib.request.HTTPSHandler):
    """HTTPSHandler enforcing single-shot DNS validation and IP-pinned sockets."""

    def __init__(
        self,
        debuglevel=None,
        context=None,
        check_hostname=None,
        source_address=None,
    ):
        super().__init__(
            debuglevel=debuglevel,
            context=context,
            check_hostname=check_hostname,
        )
        self._source_address = source_address

    def https_request(self, req):
        _assert_reachable(req.full_url)
        parts = urllib.parse.urlsplit(req.full_url)
        ascii_host = _assert_public_host(parts.hostname or "")
        port = _extract_canonical_port(parts.netloc, parts.port)
        req = super().https_request(req)
        _pin_host_header(req, _format_host_header(ascii_host, port, default_port=443))
        return req

    def https_open(self, req):
        _assert_reachable(req.full_url)
        parts = urllib.parse.urlsplit(req.full_url)
        ascii_host = _assert_public_host(parts.hostname or "")
        port = _extract_canonical_port(parts.netloc, parts.port)
        _pin_host_header(req, _format_host_header(ascii_host, port, default_port=443))
        conn_kwargs = {"context": self._context}
        if self._source_address is not None:
            conn_kwargs["source_address"] = self._source_address
        return self.do_open(_PinnedHTTPSConnection, req, **conn_kwargs)


class _LoopbackHTTPConnection(http.client.HTTPConnection):
    """HTTPConnection restricted to gated loopback (`SPINE_OIDC_ALLOW_HTTP_LOOPBACK`)."""

    def connect(self) -> None:
        if self._tunnel_host:
            raise ValueError(
                "HTTP proxy tunneling is not supported for identity provider connections"
            )
        if (
            not os.environ.get("SPINE_OIDC_ALLOW_HTTP_LOOPBACK")
            or type(self.host) is not str
            or self.host.lower() not in ("127.0.0.1", "::1", "localhost")
        ):
            raise ValueError("an identity provider must be reached over https")
        host_lower = self.host.lower()
        sys.audit("http.client.connect", self, host_lower, self.port)
        endpoints = _resolve_pinned_endpoints(
            host_lower, self.port, allow_ip=_is_loopback_ip
        )
        sock = _connect_pinned_endpoints(
            endpoints,
            timeout=self.timeout,
            source_address=self.source_address,
        )
        try:
            _set_tcp_nodelay(sock)
            self.sock = sock
        except BaseException:
            sock.close()
            raise


class _LoopbackHTTPHandler(urllib.request.HTTPHandler):
    """HTTPHandler restricted strictly to loopback when `SPINE_OIDC_ALLOW_HTTP_LOOPBACK` is set."""

    def http_request(self, req):
        _assert_reachable(req.full_url)
        return super().http_request(req)

    def http_open(self, req):
        _assert_reachable(req.full_url)
        return self.do_open(_LoopbackHTTPConnection, req)


_NoRedirect = type(
    "_NoRedirect",
    (urllib.request.HTTPRedirectHandler,),
    {
        "redirect_request": lambda *_a, **_kw: None,
        **{
            f"http_error_{status}": lambda *_a, **_kw: None
            for status in _REDIRECT_STATUSES
        },
    },
)


def _build_opener() -> urllib.request.OpenerDirector:
    """Dedicated opener: DNS-pinned HTTPS, gated loopback HTTP, no proxies, no redirects."""
    opener = urllib.request.OpenerDirector()
    for handler in (
        urllib.request.UnknownHandler(),
        _LoopbackHTTPHandler(),
        _PinnedHTTPSHandler(),
        urllib.request.HTTPDefaultErrorHandler(),
        _NoRedirect(),
        urllib.request.HTTPErrorProcessor(),
    ):
        opener.add_handler(handler)
    return opener


_OPENER = _build_opener()


def _reject_duplicate_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Fail-closed `object_pairs_hook` refusing duplicate JSON object keys at any depth."""
    obj: dict[str, object] = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON object key")
        obj[key] = value
    return obj


def _reject_non_finite_constant(_constant: str) -> object:
    """Fail-closed `parse_constant` refusing `NaN`, `Infinity`, and `-Infinity`."""
    raise ValueError("non-RFC-8259 JSON constant")


def _parse_finite_float(token: str) -> float:
    """Fail-closed `parse_float` refusing floating-point overflow to non-finite values."""
    value = float(token)
    if not math.isfinite(value):
        raise ValueError("non-finite JSON number")
    return value


#: Deterministic ceiling on JSON container nesting depth (`{`/`[`) enforced
#: before `json.loads` allocates any objects. Real OIDC discovery documents,
#: JWKS responses, and ID tokens are shallow (<= 5 levels); enforcing a fixed
#: ceiling keeps behavior identical across Python versions (CPython 3.14 parses
#: much deeper nesting without raising `RecursionError`).
_MAX_JSON_DEPTH = 64


def _check_json_depth(text: str, max_depth: int = _MAX_JSON_DEPTH) -> None:
    """Reject JSON nested deeper than `max_depth` in one O(N) pass before decoding."""
    if type(text) is not str:
        raise ValueError("JSON input must be exact str")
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


def _loads_strict_json(raw: bytes | bytearray | str) -> object:
    """Decode one RFC 8259 JSON value, refusing duplicate keys, non-finite numbers,
    excessive nesting depth, and lone UTF-16 surrogates.

    RFC 7515 §4 and RFC 7519 §4 forbid duplicate member names in JOSE headers
    and JWT claim sets; RFC 8259 §4/§6/§8.2 forbids `NaN`, `Infinity`,
    `-Infinity`, and unpaired UTF-16 surrogates (`\\uD800`–`\\uDFFF`). Python's
    bare `json.loads` silently accepts duplicate keys (last-key-wins),
    non-RFC-8259 constants, and lone surrogate escapes, enabling parser
    split-brain, non-finite numeric claims, and downstream UTF-8 encoding
    crashes (`UnicodeEncodeError`) in redirects and database parameters; deeply
    nested JSON inside `MAX_DOCUMENT_BYTES` is refused deterministically before
    `json.loads` allocates, with `RecursionError` also caught as defense in depth.
    """
    raw_type = type(raw)
    if raw_type is bytes or raw_type is bytearray:
        raw = bytes(raw).decode("utf-8")
    elif raw_type is str:
        _assert_utf8_scalar_str(raw, label="JSON input")
    else:
        raise ValueError("JSON input must be exact bytes, bytearray, or str")
    _check_json_depth(raw)
    try:
        parsed = json.loads(
            raw,
            object_pairs_hook=_reject_duplicate_keys,
            parse_constant=_reject_non_finite_constant,
            parse_float=_parse_finite_float,
        )
    except RecursionError:
        raise ValueError("JSON nesting depth exceeded") from None
    _reject_surrogates(parsed)
    return parsed


def _fetch(url: str, *, data: bytes | None = None,
           headers: dict[str, str] | None = None) -> dict:
    """One request, one JSON document, bounded and un-redirected.

    **THE ANSWERS CLOSED HERE, BY THE CODE.** Left open, each was a
    connection per failed sign-in waiting on the garbage collector.

    - A 2xx: closed by the `with`, whatever its body turns out to be, one
      over the size bound included.
    - An error status, which includes every redirect status (301, 302, 303,
      307, 308) whatever its `Location` says (`_OPENER` above): the opener
      RAISES `HTTPError` carrying the provider's answer, still open. It is
      closed here and re-raised: the caller and its log see the same type,
      status and text as before.
    - A timeout: no answer object exists, so there is nothing to close.

    Not claimed: an exception raised inside the opener by a handler this
    module does not own, while an answer is open. Any error other than
    `HTTPError` passes through untouched.
    """
    _assert_reachable(url)
    req = urllib.request.Request(url, data=data, headers=headers or {},
                                 method="POST" if data else "GET")
    try:
        answer = _OPENER.open(req, timeout=HTTP_TIMEOUT_SECONDS)
    except urllib.error.HTTPError as refused:
        refused.close()
        raise
    with answer as resp:
        body = resp.read(MAX_DOCUMENT_BYTES + 1)
    if len(body) > MAX_DOCUMENT_BYTES:
        raise ValueError(f"the provider's document exceeds "
                         f"{MAX_DOCUMENT_BYTES} bytes")
    doc = _loads_strict_json(body)
    if type(doc) is not dict:
        raise ValueError("the provider answered with something that is not a "
                         "JSON object")
    return doc


def discover(issuer: str) -> dict:
    """The provider's own description of itself (OIDC Discovery §4).

    The document's `issuer` must equal the one we asked for (§4.3). **This is a
    CONSISTENCY check, not the security boundary** — an attacker who can
    substitute the discovery document can echo the expected `issuer` string
    just as easily, so the real defense is the TLS identity of the configured
    issuer host (a MITM cannot present a valid certificate for it). What the
    match genuinely catches is a MISCONFIGURATION — a wrong or stale
    `SPINE_OIDC_ISSUER` pointed at a provider that correctly names itself as
    someone else — and that case is worth telling apart from an outage, so it
    raises `IssuerMismatch` rather than the generic error.
    """
    _assert_reachable(issuer)
    parts = urllib.parse.urlsplit(issuer)
    if parts.query or parts.fragment or "?" in issuer or "#" in issuer:
        raise ValueError(
            "the identity provider issuer must not contain a query or fragment")
    _assert_clean_issuer_path(parts.path)
    base = issuer[:-1] if issuer.endswith("/") else issuer
    doc = _fetch(base + "/.well-known/openid-configuration")
    doc_issuer = doc.get("issuer")
    if type(doc_issuer) is not str or doc_issuer != issuer:
        raise IssuerMismatch(
            "the discovery document identifies a different issuer than the one "
            "this deployment is configured for")
    for required in ("authorization_endpoint", "token_endpoint", "jwks_uri"):
        endpoint = doc.get(required)
        if type(endpoint) is not str:
            raise ValueError(f"the discovery document has no {required}")
        _assert_reachable(endpoint)
    return doc


def authorization_url(doc: dict, prov: Provider, *, redirect_uri: str,
                      state: str, nonce: str) -> str:
    """Where the operator's browser goes to prove who they are."""
    if type(doc) is not dict:
        raise ValueError("discovery document must be a JSON object")
    if type(prov) is not Provider:
        raise ValueError("provider must be exact Provider")
    endpoint = doc.get("authorization_endpoint")
    if type(endpoint) is not str:
        raise ValueError("authorization_endpoint must be a string")
    _assert_reachable(endpoint)
    if "#" in endpoint:
        raise ValueError("authorization_endpoint must not contain a fragment")
    _assert_no_url_controls(redirect_uri, label="redirect_uri")
    try:
        raw_client_id = prov.client_id
    except AttributeError:
        raise ValueError("provider is missing client_id") from None
    prov_client_id = _assert_utf8_scalar_str(raw_client_id, label="client_id")
    _assert_utf8_scalar_str(state, label="state")
    _assert_utf8_scalar_str(nonce, label="nonce")
    query = urllib.parse.urlencode({
        "response_type": "code", "client_id": prov_client_id,
        "redirect_uri": redirect_uri, "scope": "openid",
        "state": state, "nonce": nonce})
    sep = "&" if "?" in endpoint else "?"
    return endpoint + sep + query


def exchange_code(doc: dict, prov: Provider, *, code: str,
                  redirect_uri: str) -> str:
    """The authorization code → the ID token, over the back channel.

    **THE CLIENT AUTHENTICATION METHOD IS DISCOVERY'S CHOICE, NOT A GUESS.**
    `client_secret_basic` is the spec's default and most providers register it,
    but a client registered for `client_secret_post` fails every request made
    the other way — a landing-day break for a detail the provider already
    publishes. So we read `token_endpoint_auth_methods_supported` and use what
    it advertises, and never both at once (RFC 6749 §2.3.1).
    """
    if type(doc) is not dict:
        raise ValueError("discovery document must be a JSON object")
    if type(prov) is not Provider:
        raise ValueError("provider must be exact Provider")
    endpoint = doc.get("token_endpoint")
    _assert_reachable(endpoint)
    try:
        raw_client_id = prov.client_id
        raw_secret = prov.client_secret
    except AttributeError:
        raise ValueError("provider is missing client_id or client_secret") from None
    prov_client_id = _assert_utf8_scalar_str(raw_client_id, label="client_id")
    prov_secret = _assert_utf8_scalar_str(raw_secret, label="client_secret")
    _assert_utf8_scalar_str(code, label="code")
    _assert_no_url_controls(redirect_uri, label="redirect_uri")
    form = {"grant_type": "authorization_code", "code": code,
            "redirect_uri": redirect_uri}
    headers = {"Content-Type": "application/x-www-form-urlencoded",
               "Accept": "application/json"}
    methods = doc.get("token_endpoint_auth_methods_supported")
    if type(methods) is not list or any(
        type(m) is str and m == "client_secret_basic" for m in methods
    ):
        blob = (f"{urllib.parse.quote(prov_client_id, safe='')}:"
                f"{urllib.parse.quote(prov_secret, safe='')}")
        headers["Authorization"] = "Basic " + base64.b64encode(
            blob.encode()).decode("ascii")
    else:
        form["client_id"] = prov_client_id
        form["client_secret"] = prov_secret
    answer = _fetch(endpoint,
                    data=urllib.parse.urlencode(form).encode(),
                    headers=headers)
    token = answer.get("id_token")
    if type(token) is not str or not token:
        raise ValueError("the token endpoint returned no id_token")
    return token


def fetch_jwks(doc: dict) -> list[dict]:
    """The provider's public signing keys."""
    if type(doc) is not dict:
        raise ValueError("discovery document must be a JSON object")
    keys = _fetch(doc.get("jwks_uri")).get("keys")
    if type(keys) is not list:
        raise ValueError("the provider's JWKS has no key list")
    return [k for k in keys if type(k) is dict]


# ── the verification (stdlib arithmetic; see the module docstring) ──────────
def _b64d(txt: str) -> bytes:
    if type(txt) is not str:
        raise ValueError("base64url input must be exact str")
    return base64.urlsafe_b64decode(txt + "=" * (-len(txt) % 4))


def _rs256_ok(signing_input: bytes, signature: bytes, jwk: dict) -> bool:
    """RSASSA-PKCS1-v1_5 with SHA-256, verified against a JWK's `n` and `e`.

    CONSTRUCTS the expected encoded message and compares the whole block. It
    never scans the recovered bytes for structure, which is the property that
    makes a hand-written verifier safe (module docstring).
    """
    if (
        type(signing_input) is not bytes
        or type(signature) is not bytes
        or type(jwk) is not dict
    ):
        return False
    kty = jwk.get("kty")
    if type(kty) is not str or kty != "RSA":
        return False
    try:
        n = int.from_bytes(_b64d(jwk["n"]), "big")
        e = int.from_bytes(_b64d(jwk["e"]), "big")
    except (KeyError, TypeError, ValueError):
        return False
    if n.bit_length() < MIN_MODULUS_BITS or e < 3 or e % 2 == 0:
        return False
    k = (n.bit_length() + 7) // 8
    if len(signature) != k:
        return False
    s = int.from_bytes(signature, "big")
    if s >= n:
        # s and s+n recover identically; refusing the out-of-range spelling
        # keeps one signature per message.
        return False
    recovered = pow(s, e, n).to_bytes(k, "big")
    digest_info = _SHA256_DIGEST_INFO + hashlib.sha256(signing_input).digest()
    if k < len(digest_info) + 11:
        return False
    expected = (b"\x00\x01" + b"\xff" * (k - len(digest_info) - 3)
                + b"\x00" + digest_info)
    return hmac.compare_digest(recovered, expected)


def _select_key(keys: list[dict], kid) -> dict | None:
    """The key the token says signed it. A token naming a `kid` the provider
    does not publish is refused rather than checked against everything —
    trying every key turns an unknown key into a guessing game."""
    if type(keys) is not list and type(keys) is not tuple:
        return None
    if type(kid) is str:
        for key in keys:
            if type(key) is not dict:
                continue
            key_kid = key.get("kid")
            if type(key_kid) is str and key_kid == kid:
                return key
        return None
    if kid is not None:
        return None
    rsa = []
    for key in keys:
        if type(key) is not dict:
            continue
        kty = key.get("kty")
        if type(kty) is str and kty == "RSA":
            rsa.append(key)
    return rsa[0] if len(rsa) == 1 else None


def _is_finite_number(value: object) -> bool:
    """True for exact finite JSON numbers (`int` or finite `float`), refusing `bool`."""
    return type(value) is int or (type(value) is float and math.isfinite(value))


def validate_id_token(raw: str, *, prov: Provider, keys: list[dict],
                      nonce: str, now: float | None = None) -> str | None:
    """The provider's claim → a subject we can look a seat up by, or None.

    Every leg below is a way a token could be a lie, and each one has its own
    witness in `test_session_oidc.py`:

      * **the algorithm** — pinned to RS256, which closes `alg: none` and the
        HMAC-confusion forge (signing with the public modulus as the key) in
        the same line, because a header is not evidence;
      * **the signature** — against the key the provider publishes;
      * **the issuer** — the exact string this deployment is configured for;
      * **the audience** — every element of `aud` must be a non-empty UTF-8
        string, this client must be in `aud`, `azp` when present must name this
        client (OIDC Core §3.1.3.7 cl.5, whether the audience is one or many),
        and a multi-audience token must carry such an `azp` (cl.4);
      * **the expiry** — with a minute of clock skew and no more;
      * **the issued-at time (`iat`)** — required finite NumericDate in
        `[0, now + CLOCK_SKEW_SECONDS]` (OIDC Core §2 / §3.1.3.7 cl.10);
      * **the nonce** — bound to THIS browser's sign-in attempt, which is what
        stops a token captured from another one being replayed here;
      * **the subject** — present and non-empty, because an empty subject
        would be looked up against a column that could hold one.
    """
    now = time.time() if now is None else now
    if not _is_finite_number(now):
        return None
    if (
        type(raw) is not str
        or type(prov) is not Provider
        or (type(keys) is not list and type(keys) is not tuple)
    ):
        return None
    try:
        prov_issuer = prov.issuer
        prov_client_id = prov.client_id
    except AttributeError:
        return None
    if type(prov_issuer) is not str or type(prov_client_id) is not str:
        return None
    parts = raw.split(".")
    if len(parts) != 3:
        return None
    try:
        header = _loads_strict_json(_b64d(parts[0]))
        claims = _loads_strict_json(_b64d(parts[1]))
        signature = _b64d(parts[2])
    except (ValueError, TypeError):
        return None
    if type(header) is not dict or type(claims) is not dict:
        return None
    alg = header.get("alg")
    if type(alg) is not str or alg != "RS256":
        return None
    key = _select_key(keys, header.get("kid"))
    if key is None:
        return None
    if not _rs256_ok(f"{parts[0]}.{parts[1]}".encode("ascii"), signature, key):
        return None
    iss = claims.get("iss")
    if type(iss) is not str or iss != prov_issuer:
        return None
    raw_aud = claims.get("aud")
    if type(raw_aud) is str:
        audience = [raw_aud]
    elif type(raw_aud) is list:
        audience = raw_aud
    else:
        return None
    if not audience:
        return None
    for member in audience:
        if type(member) is not str or not member:
            return None
        try:
            _assert_utf8_scalar_str(member, label="audience")
        except ValueError:
            return None
    if prov_client_id not in audience:
        return None
    # OIDC Core §3.1.3.7: `azp` MUST be verified WHENEVER it is present (cl.5),
    # including explicit `"azp": null`, not only when the audience is plural —
    # a single-aud token that names a FOREIGN or null `azp` is refused. And a
    # multi-audience token MUST carry an `azp` that names us (cl.4).
    if "azp" in claims:
        azp = claims["azp"]
        if type(azp) is not str or azp != prov_client_id:
            return None
    elif len(audience) > 1:
        return None
    expiry = claims.get("exp")
    if not _is_finite_number(expiry):
        return None
    if expiry + CLOCK_SKEW_SECONDS < now:
        return None
    # OIDC Core §2 / §3.1.3.7 cl. 10: `iat` is REQUIRED, must be a finite
    # non-bool NumericDate, non-negative, within `now + CLOCK_SKEW_SECONDS`,
    # and strictly earlier than `exp` (`exp > iat`).
    issued_at = claims.get("iat")
    if not _is_finite_number(issued_at):
        return None
    if issued_at < 0 or issued_at > now + CLOCK_SKEW_SECONDS:
        return None
    if expiry <= issued_at:
        return None
    if "nbf" in claims:
        not_before = claims["nbf"]
        if (
            not _is_finite_number(not_before)
            or not_before < 0
            or not_before > now + CLOCK_SKEW_SECONDS
            or not_before >= expiry
        ):
            return None
    if "auth_time" in claims:
        auth_time = claims["auth_time"]
        if (
            not _is_finite_number(auth_time)
            or auth_time < 0
            or auth_time > now + CLOCK_SKEW_SECONDS
        ):
            return None
    if type(nonce) is not str or not is_visible_single_line(nonce):
        return None
    got_nonce = claims.get("nonce")
    if (
        type(got_nonce) is not str
        or not is_visible_single_line(got_nonce)
        or not ct_eq(got_nonce, nonce)
    ):
        return None
    subject = claims.get("sub")
    if type(subject) is not str or not is_visible_single_line(subject):
        return None
    try:
        _assert_utf8_scalar_str(subject, label="subject")
    except ValueError:
        return None
    return subject
