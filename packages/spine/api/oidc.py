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
import hashlib
import hmac
import json
import math
import os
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
_OPENER = urllib.request.build_opener(type(
    "_NoRedirect", (urllib.request.HTTPRedirectHandler,),
    {"redirect_request": lambda *_a, **_kw: None,
     **{f"http_error_{status}": lambda *_a, **_kw: None
        for status in _REDIRECT_STATUSES}})())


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
    if not isinstance(value, str):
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


def _assert_reachable(url: str) -> None:
    """HTTPS, always — in production, nothing else.

    A campus IdP reached over plain HTTP hands the ID token — and the code
    exchange's client secret — to whoever is on the wire. **The plain-http
    exception exists ONLY for the witness** (a local fake issuer on an
    ephemeral loopback port), and it is GATED to `SPINE_OIDC_ALLOW_HTTP_LOOPBACK`
    — a flag the tests set and a production process does not. So prod refuses
    http even to loopback, closing the SSRF-shaped "http to anywhere" the
    unconditional exception left open; and the flag only ever widens to
    LOOPBACK, which cannot be reached off-host, so even set in error its blast
    radius is one machine.
    """
    _assert_no_url_controls(url, label="identity provider URL")
    parts = urllib.parse.urlsplit(url)
    _ = parts.port
    if parts.scheme == "https" and parts.hostname:
        return
    if (parts.scheme == "http"
            and parts.hostname in ("127.0.0.1", "::1", "localhost")
            and os.environ.get("SPINE_OIDC_ALLOW_HTTP_LOOPBACK")):
        return
    raise ValueError(
        "an identity provider must be reached over https: "
        f"{parts.scheme}://{parts.hostname}")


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


def _loads_strict_json(raw: bytes | str) -> object:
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
    if isinstance(raw, (bytes, bytearray)):
        raw = raw.decode("utf-8")
    else:
        _assert_utf8_scalar_str(raw, label="JSON input")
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
    if not isinstance(doc, dict):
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
    _assert_no_url_controls(issuer, label="issuer")
    parts = urllib.parse.urlsplit(issuer)
    if parts.query or parts.fragment or "?" in issuer or "#" in issuer:
        raise ValueError(
            "the identity provider issuer must not contain a query or fragment")
    doc = _fetch(issuer.rstrip("/") + "/.well-known/openid-configuration")
    if doc.get("issuer") != issuer:
        raise IssuerMismatch(
            "the discovery document identifies a different issuer than the one "
            "this deployment is configured for")
    for required in ("authorization_endpoint", "token_endpoint", "jwks_uri"):
        endpoint = doc.get(required)
        if not isinstance(endpoint, str):
            raise ValueError(f"the discovery document has no {required}")
        _assert_reachable(endpoint)
    return doc


def authorization_url(doc: dict, prov: Provider, *, redirect_uri: str,
                      state: str, nonce: str) -> str:
    """Where the operator's browser goes to prove who they are."""
    endpoint = doc.get("authorization_endpoint")
    _assert_reachable(endpoint)
    _assert_no_url_controls(redirect_uri, label="redirect_uri")
    _assert_utf8_scalar_str(prov.client_id, label="client_id")
    _assert_utf8_scalar_str(state, label="state")
    _assert_utf8_scalar_str(nonce, label="nonce")
    query = urllib.parse.urlencode({
        "response_type": "code", "client_id": prov.client_id,
        "redirect_uri": redirect_uri, "scope": "openid",
        "state": state, "nonce": nonce})
    return f"{endpoint}{'&' if '?' in endpoint else '?'}{query}"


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
    endpoint = doc.get("token_endpoint")
    _assert_reachable(endpoint)
    _assert_utf8_scalar_str(prov.client_id, label="client_id")
    _assert_utf8_scalar_str(prov.client_secret, label="client_secret")
    _assert_utf8_scalar_str(code, label="code")
    _assert_no_url_controls(redirect_uri, label="redirect_uri")
    form = {"grant_type": "authorization_code", "code": code,
            "redirect_uri": redirect_uri}
    headers = {"Content-Type": "application/x-www-form-urlencoded",
               "Accept": "application/json"}
    methods = doc.get("token_endpoint_auth_methods_supported")
    if not isinstance(methods, list) or "client_secret_basic" in methods:
        blob = (f"{urllib.parse.quote(prov.client_id, safe='')}:"
                f"{urllib.parse.quote(prov.client_secret, safe='')}")
        headers["Authorization"] = "Basic " + base64.b64encode(
            blob.encode()).decode("ascii")
    else:
        form["client_id"] = prov.client_id
        form["client_secret"] = prov.client_secret
    answer = _fetch(endpoint,
                    data=urllib.parse.urlencode(form).encode(),
                    headers=headers)
    token = answer.get("id_token")
    if not isinstance(token, str) or not token:
        raise ValueError("the token endpoint returned no id_token")
    return token


def fetch_jwks(doc: dict) -> list[dict]:
    """The provider's public signing keys."""
    keys = _fetch(doc.get("jwks_uri")).get("keys")
    if not isinstance(keys, list):
        raise ValueError("the provider's JWKS has no key list")
    return [k for k in keys if isinstance(k, dict)]


# ── the verification (stdlib arithmetic; see the module docstring) ──────────
def _b64d(txt: str) -> bytes:
    return base64.urlsafe_b64decode(txt + "=" * (-len(txt) % 4))


def _rs256_ok(signing_input: bytes, signature: bytes, jwk: dict) -> bool:
    """RSASSA-PKCS1-v1_5 with SHA-256, verified against a JWK's `n` and `e`.

    CONSTRUCTS the expected encoded message and compares the whole block. It
    never scans the recovered bytes for structure, which is the property that
    makes a hand-written verifier safe (module docstring).
    """
    if jwk.get("kty") != "RSA":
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
    if isinstance(kid, str):
        for key in keys:
            if key.get("kid") == kid:
                return key
        return None
    rsa = [k for k in keys if k.get("kty") == "RSA"]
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
    if not isinstance(raw, str):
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
    if not isinstance(header, dict) or not isinstance(claims, dict):
        return None
    if header.get("alg") != "RS256":
        return None
    key = _select_key(keys, header.get("kid"))
    if key is None:
        return None
    if not _rs256_ok(f"{parts[0]}.{parts[1]}".encode("ascii"), signature, key):
        return None
    if claims.get("iss") != prov.issuer:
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
    if prov.client_id not in audience:
        return None
    # OIDC Core §3.1.3.7: `azp` MUST be verified WHENEVER it is present (cl.5),
    # not only when the audience is plural — a single-aud token that names a
    # FOREIGN `azp` is addressed to another client and is refused. And a
    # multi-audience token MUST carry an `azp` that names us (cl.4).
    azp = claims.get("azp")
    if azp is not None and (type(azp) is not str or azp != prov.client_id):
        return None
    if len(audience) > 1 and (type(azp) is not str or azp != prov.client_id):
        return None
    expiry = claims.get("exp")
    if not _is_finite_number(expiry):
        return None
    if expiry + CLOCK_SKEW_SECONDS < now:
        return None
    # OIDC Core §2 / §3.1.3.7 cl. 10: `iat` is REQUIRED, must be a finite
    # non-bool NumericDate, non-negative, and within `now + CLOCK_SKEW_SECONDS`.
    issued_at = claims.get("iat")
    if not _is_finite_number(issued_at):
        return None
    if issued_at < 0 or issued_at > now + CLOCK_SKEW_SECONDS:
        return None
    for opt_time_claim in ("nbf", "auth_time"):
        if opt_time_claim in claims and not _is_finite_number(claims[opt_time_claim]):
            return None
    got_nonce = claims.get("nonce")
    if not isinstance(got_nonce, str) or not ct_eq(got_nonce, nonce):
        return None
    subject = claims.get("sub")
    if not isinstance(subject, str) or not is_visible_single_line(subject):
        return None
    try:
        _assert_utf8_scalar_str(subject, label="subject")
    except ValueError:
        return None
    return subject
