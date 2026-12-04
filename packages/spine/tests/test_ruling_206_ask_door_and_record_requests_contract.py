"""RULING 206 CONTRACT WITNESS — `/ask` human-answered door & record requests.

Zero-database contract witness (`road/check-fast` eligible) for:
  * Ruling 206 (`OWED`, 2026-10-01): any person has a human-answered door at
    `/ask` routed to the campus's two shield seats (`shield_officer`,
    `shield_backup`), answered from a closed four-class vocabulary with zero
    free-text leakage to the asker or the seal.
  * Ruling 209 (2026-10-01): provisional clock, retention, fold, flood, and
    word-limit numbers declared in one place for fictional campuses only.
  * Ruling 201 & Ruling 69: unseated drafts render only under the `NOT_SEATED`
    mark on fictional campuses; on a non-fictional campus `not_here()` returns
    404 with the safety line alone and zero draft text.

Named failure modes witnessed (F1–F7):
  * F1 — Cryptographic commitment non-linkability & raw-ID hiding (`seal_ref`,
    `flood_ref`, `page_subject`, `_tie`, `_sealed_ref`).
  * F2 — Capability token generation (`new_token`) & pre-DB `hash_of` gate.
  * F3 — ASGI `DoorPolicy` security headers, in-place trailing-slash rewrite,
    non-door pass-through, and detail-free 500 error envelope.
  * F4 — Real-campus draft leak (`not_here`), tripwire heading precedence in
    `_composed`, XSS escaping in `_control`/`_form`/`_reference`, and
    `_unavailable` control gating.
  * F5 — CRLF/CR line-count normalization (`_lines`) and unkeepable/invisible
    input gates (`_valid`, `_why`, `_keepable`).
  * F6 — Free-text smuggling (`extra="forbid"` on `AnswerIn`/`PassIn`/
    `FloodCloseIn`), vocabulary parity across `record_requests`/`ask_door`/
    `record_requests_api`, and pre-DB guards in `answer` & `pass_to_backup`.
  * F7 — State precedence (`_state`), raw `seal_salt` hiding (`_item`),
    visible unfilled founder placeholders (`SLOTS`), and provisional numbers.

DECLARED SCOPE LIMITS (out of scope here):
  * Live PostgreSQL filing, folding/grouping, advisory-locked flood episodes,
    escalation clock sweep, post-retention scrubbing, and FORCE RLS policies
    (covered by the DB-backed witnesses `test_ask_a_named_human.py` and
    `test_ask_door_headings.py`).
  * Off-platform identity proofing (Ruling 206: canon proofing happens in
    person off the platform; nothing proves identity inside the system).

Fictional data only. No database connection is opened or imported here.
"""
from __future__ import annotations

import asyncio
import base64
import hashlib
import hmac
import html
import itertools
import json
import re
import unittest
import uuid
from datetime import datetime, timezone
from html.parser import HTMLParser
from typing import get_args

from pydantic import ValidationError

from packages.spine import record_requests as rr
from packages.spine import ride_back
from packages.spine.api import ask_door, receipt_door, record_requests_api as api
from packages.spine.api import session


# Deterministic fictional fixtures (hex letters in every final UUID group so
# no substring resembles a ten-digit run; fixed UTC clock, never wall clock).
TENANT_A = "a1b2c3d4-e5f6-4a7b-8c9d-a1b2c3d4e5f6"
TENANT_B = "b2c3d4e5-f6a7-4b8c-9d0e-b2c3d4e5f6a7"
REQ_A = "c3d4e5f6-a7b8-4c9d-8e0f-c3d4e5f6a7b8"
REQ_B = "d4e5f6a7-b8c9-4d0e-9f1a-d4e5f6a7b8c9"
FLOOD_A = "e5f6a7b8-c9d0-4e1f-8a2b-e5f6a7b8c9d0"
SALT_A = bytes(range(1, 33))
SALT_B = bytes(range(33, 65))
FIXED_CREATED_AT = datetime(2026, 11, 25, 12, 0, 0, tzinfo=timezone.utc)
HEX_64_RE = re.compile(r"\A[0-9a-f]{64}\Z")
BASE64URL_43_RE = re.compile(r"\A[A-Za-z0-9_-]{43}\Z")


class _NoDbConn:
    """Sentinel passed where a pre-DB gate must return or raise first."""

    def cursor(self, *args, **kwargs):
        raise AssertionError("pre-DB guard failed: cursor() was reached")

    def transaction(self, *args, **kwargs):
        raise AssertionError("pre-DB guard failed: transaction() was reached")


class _HtmlInspector(HTMLParser):
    """Minimal HTML structure reader for title, h1s, and top-level body tags."""

    VOID = frozenset({"meta", "input", "br", "img", "hr", "link"})

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title: str | None = None
        self.h1s: list[str] = []
        self.body_elements: list[tuple[str, str]] = []
        self._in_title = False
        self._in_h1 = False
        self._in_body = False
        self._depth = 0
        self._h1_buf: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag == "title":
            self._in_title = True
            self.title = ""
        elif tag == "body":
            self._in_body = True
        elif self._in_body:
            if tag == "h1":
                self._in_h1 = True
                self._h1_buf = []
            if self._depth == 0:
                self.body_elements.append((tag, ""))
            if tag not in self.VOID:
                self._depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        elif tag == "body":
            self._in_body = False
        elif self._in_body:
            if tag == "h1":
                self._in_h1 = False
                self.h1s.append("".join(self._h1_buf))
            if tag not in self.VOID:
                self._depth -= 1

    def handle_data(self, data: str) -> None:
        if self._in_title and self.title is not None:
            self.title += data
        if self._in_h1:
            self._h1_buf.append(data)
        if self._in_body and self._depth > 0 and self.body_elements:
            tag, text = self.body_elements[-1]
            self.body_elements[-1] = (tag, text + data)


def _parse_html(text: str) -> _HtmlInspector:
    inspector = _HtmlInspector()
    inspector.feed(text)
    inspector.close()
    return inspector


def _run_policy(app, scope: dict) -> tuple[list[dict], list[dict]]:
    """Drive `ask_door.DoorPolicy` over an in-memory ASGI app."""
    seen_scopes: list[dict] = []
    sent: list[dict] = []

    async def recording_app(inner_scope, receive, send):
        seen_scopes.append(dict(inner_scope))
        await app(inner_scope, receive, send)

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message):
        sent.append(message)

    policy = ask_door.DoorPolicy(recording_app)
    asyncio.run(policy(scope, receive, send))
    return seen_scopes, sent


# ── F1: Cryptographic commitment non-linkability & raw-ID hiding ────────────
class F1CommitmentNonLinkabilityAndRawIdHiding(unittest.TestCase):
    def test_four_commitment_surfaces_are_distinct_and_match_hmac_construction(
            self):
        seal = rr.seal_ref(SALT_A, TENANT_A, REQ_A)
        flood = rr.flood_ref(SALT_A, TENANT_A, REQ_A)
        page_un = rr.page_subject(SALT_A, TENANT_A, rr.UNANSWERED_KIND, REQ_A)
        page_fl = rr.page_subject(SALT_A, TENANT_A, rr.FLOOD_KIND, REQ_A)

        # Prefix and 256-bit hex digest shape on seal_ref and flood_ref.
        self.assertEqual(rr.COMMITMENT_ALG, "hmac-sha256-v1")
        prefix = "hmac-sha256-v1:"
        self.assertTrue(seal.startswith(prefix))
        self.assertTrue(flood.startswith(prefix))
        seal_hex = seal[len(prefix):]
        flood_hex = flood[len(prefix):]
        self.assertRegex(seal_hex, HEX_64_RE)
        self.assertRegex(flood_hex, HEX_64_RE)

        # Independent HMAC-SHA256 verification pins domain, NUL separation,
        # canonical UUID encoding, and purpose tags.
        def expected_digest(purpose: str) -> bytes:
            msg = b"\x00".join((
                b"libration:record-request",
                purpose.encode("ascii"),
                str(uuid.UUID(TENANT_A)).encode("ascii"),
                str(uuid.UUID(REQ_A)).encode("ascii"),
            ))
            return hmac.new(SALT_A, msg, hashlib.sha256).digest()

        self.assertEqual(seal_hex, expected_digest("seal").hex())
        self.assertEqual(flood_hex, expected_digest("flood").hex())
        self.assertEqual(
            page_un,
            str(uuid.UUID(
                bytes=expected_digest(f"page:{rr.UNANSWERED_KIND}")[:16],
                version=4)))
        self.assertEqual(
            page_fl,
            str(uuid.UUID(
                bytes=expected_digest(f"page:{rr.FLOOD_KIND}")[:16],
                version=4)))

        # Non-linkability: all four surfaces and their underlying digests differ.
        self.assertEqual(len({seal, flood, page_un, page_fl}), 4)
        self.assertNotEqual(seal_hex, flood_hex)
        self.assertNotEqual(
            uuid.UUID(page_un).hex,
            uuid.UUID(page_fl).hex)
        self.assertNotEqual(seal_hex[:32], uuid.UUID(page_un).hex)
        self.assertNotEqual(flood_hex[:32], uuid.UUID(page_fl).hex)

        # UUIDv4 shape on both page_subject outputs.
        for subject in (page_un, page_fl):
            parsed = uuid.UUID(subject)
            self.assertEqual(parsed.version, 4)
            self.assertEqual(parsed.variant, uuid.RFC_4122)
            self.assertEqual(str(parsed), subject)

    def test_all_four_commitments_bind_salt_tenant_id_and_request_id(self):
        surfaces = (
            ("seal_ref", lambda s, t, r: rr.seal_ref(s, t, r)),
            ("flood_ref", lambda s, t, r: rr.flood_ref(s, t, r)),
            ("page_subject:unanswered",
             lambda s, t, r: rr.page_subject(s, t, rr.UNANSWERED_KIND, r)),
            ("page_subject:flood",
             lambda s, t, r: rr.page_subject(s, t, rr.FLOOD_KIND, r)),
        )
        for name, fn in surfaces:
            with self.subTest(surface=name):
                base = fn(SALT_A, TENANT_A, REQ_A)
                self.assertNotEqual(base, fn(SALT_B, TENANT_A, REQ_A),
                                    f"{name} must bind salt")
                self.assertNotEqual(base, fn(SALT_A, TENANT_B, REQ_A),
                                    f"{name} must bind tenant_id")
                self.assertNotEqual(base, fn(SALT_A, TENANT_A, REQ_B),
                                    f"{name} must bind request_id")
                # Canonical UUID normalization: UUID objects and uppercase
                # forms yield identical commitments.
                self.assertEqual(
                    base,
                    fn(SALT_A, uuid.UUID(TENANT_A), REQ_A.upper()))

    def test_commitments_hide_raw_uuid_and_short_reference(self):
        short = rr.ref(REQ_A)
        req_hex = uuid.UUID(REQ_A).hex
        tenant_hex = uuid.UUID(TENANT_A).hex
        self.assertEqual(short, req_hex[:8])
        self.assertEqual(rr.ref(uuid.UUID(REQ_A)), short)
        self.assertEqual(rr.ref(REQ_A.upper()), short)

        outputs = (
            rr.seal_ref(SALT_A, TENANT_A, REQ_A),
            rr.flood_ref(SALT_A, TENANT_A, REQ_A),
            rr.page_subject(SALT_A, TENANT_A, rr.UNANSWERED_KIND, REQ_A),
            rr.page_subject(SALT_A, TENANT_A, rr.FLOOD_KIND, REQ_A),
        )
        for out in outputs:
            lowered = out.lower()
            self.assertNotIn(short, lowered)
            self.assertNotIn(req_hex, lowered)
            self.assertNotIn(REQ_A.lower(), lowered)
            self.assertNotIn(tenant_hex, lowered)
            self.assertNotIn(TENANT_A.lower(), lowered)

    def test_post_scrub_tie_is_none_and_sealed_ref_is_unlinkable(self):
        expected = rr.seal_ref(SALT_A, TENANT_A, REQ_A)
        self.assertEqual(rr._tie(SALT_A, TENANT_A, REQ_A), expected)
        self.assertIsNone(rr._tie(None, TENANT_A, REQ_A))
        self.assertIsNone(rr._tie(b"", TENANT_A, REQ_A))

        # With salt present, _sealed_ref equals seal_ref.
        self.assertEqual(rr._sealed_ref(SALT_A, TENANT_A, REQ_A), expected)

        # Post-scrub (salt=None): _sealed_ref uses a fresh ephemeral salt so
        # each call is well-formed, hides the request ID, and is unlinkable.
        self.assertEqual(rr.COMMITMENT_ALG, "hmac-sha256-v1")
        first = rr._sealed_ref(None, TENANT_A, REQ_A)
        second = rr._sealed_ref(None, TENANT_A, REQ_A)
        empty_salt_ref = rr.seal_ref(b"", TENANT_A, REQ_A)
        prefix = "hmac-sha256-v1:"
        for value in (first, second):
            self.assertTrue(value.startswith(prefix))
            self.assertRegex(value[len(prefix):], HEX_64_RE)
            self.assertNotIn(rr.ref(REQ_A), value.lower())
            self.assertNotIn(uuid.UUID(REQ_A).hex, value.lower())
            self.assertNotEqual(value, expected)
            self.assertNotEqual(value, empty_salt_ref)
        self.assertNotEqual(first, second)


# ── F2: Capability token & pre-DB hash_of gate ──────────────────────────────
class F2CapabilityTokenAndPreDbHashGate(unittest.TestCase):
    def test_new_token_shape_entropy_and_sha256_digest(self):
        t1, d1 = rr.new_token()
        t2, d2 = rr.new_token()

        for token, digest in ((t1, d1), (t2, d2)):
            self.assertIsInstance(token, str)
            self.assertEqual(len(token), rr.TOKEN_LENGTH)
            self.assertEqual(rr.TOKEN_LENGTH, 43)
            self.assertTrue(token.isascii())
            self.assertNotIn("=", token)
            self.assertRegex(token, BASE64URL_43_RE)
            self.assertEqual(len(base64.urlsafe_b64decode(token + "=")), 32)
            self.assertIsInstance(digest, bytes)
            self.assertEqual(len(digest), 32)
            self.assertEqual(digest, hashlib.sha256(token.encode("ascii")).digest())
            self.assertEqual(rr.hash_of(token), digest)

        self.assertNotEqual(t1, t2)
        self.assertNotEqual(d1, d2)

    def test_hash_of_rejects_wrong_length_empty_and_non_ascii_before_db(self):
        bad_tokens = (
            ("empty", ""),
            ("length 42", "a" * 42),
            ("length 44", "a" * 44),
            ("short", "short"),
            ("non-ascii trailing", "a" * 42 + "\u00e9"),
            ("non-ascii all", "\u00e9" * 43),
            ("non-ascii zero-width", "a" * 42 + "\u200b"),
        )
        for label, bad in bad_tokens:
            with self.subTest(case=label):
                self.assertIsNone(rr.hash_of(bad))

        valid = "A" * 43
        self.assertEqual(
            rr.hash_of(valid),
            hashlib.sha256(valid.encode("ascii")).digest())

    def test_her_state_short_circuits_malformed_token_before_touching_db(self):
        sentinel = _NoDbConn()
        for bad in ("", "a" * 42, "a" * 44, "a" * 42 + "\u00e9"):
            with self.subTest(token_len=len(bad)):
                self.assertIsNone(
                    rr.her_state_with_tie(
                        sentinel, tenant_id=TENANT_A, token=bad))
                self.assertIsNone(
                    rr.her_state(sentinel, tenant_id=TENANT_A, token=bad))


# ── F3: ASGI DoorPolicy headers, trailing-slash rewrite, & detail-free 500 ─
class F3DoorPolicyHeadersRewriteAndDetailFree500(unittest.TestCase):
    EXPECTED_HEADERS = {
        "Referrer-Policy": "no-referrer",
        "X-Content-Type-Options": "nosniff",
        "Cache-Control": "no-store",
        "Content-Security-Policy": (
            "default-src 'none'; style-src 'unsafe-inline'; "
            "base-uri 'none'; form-action 'self'; frame-ancestors 'none'"),
        "X-Frame-Options": "DENY",
        "X-Robots-Tag": "noindex, nofollow, noarchive",
    }

    def test_under_door_matches_only_ask_root_and_children(self):
        for inside in ("/ask", "/ask/", "/ask/report", "/ask/" + "A" * 43):
            with self.subTest(inside=inside):
                self.assertTrue(ask_door._under_door(inside))
        for outside in ("/ask-other", "/ask2", "/", "/healthz", "/api/ask",
                        "/r/ask"):
            with self.subTest(outside=outside):
                self.assertFalse(ask_door._under_door(outside))

    def test_door_policy_enforces_all_six_headers_and_overwrites_weaker_values(
            self):
        self.assertEqual(ask_door.HEADERS, self.EXPECTED_HEADERS)

        async def weak_app(scope, receive, send):
            await send({
                "type": "http.response.start",
                "status": 200,
                "headers": [
                    (b"content-type", b"text/html; charset=utf-8"),
                    (b"Referrer-Policy", b"unsafe-url"),
                    (b"CACHE-CONTROL", b"public, max-age=3600"),
                    (b"X-Frame-Options", b"ALLOWALL"),
                    (b"x-content-type-options", b"sniff"),
                    (b"Content-Security-Policy", b"default-src *"),
                    (b"X-Robots-Tag", b"all"),
                    (b"x-custom-preserve", b"kept"),
                ],
            })
            await send({"type": "http.response.body", "body": b"ok"})

        scope = {"type": "http", "method": "GET", "path": "/ask",
                 "raw_path": b"/ask", "headers": []}
        _scopes, sent = _run_policy(weak_app, scope)
        start = [m for m in sent if m["type"] == "http.response.start"][0]
        raw_headers = start["headers"]

        # Every policy header must appear once, with exact hardened value.
        by_lower: dict[bytes, list[bytes]] = {}
        for k, v in raw_headers:
            by_lower.setdefault(k.lower(), []).append(v)

        for name, expected in self.EXPECTED_HEADERS.items():
            key = name.lower().encode("latin-1")
            self.assertEqual(
                by_lower.get(key),
                [expected.encode("latin-1")],
                f"policy header {name} must overwrite weaker app header")
        # Non-policy headers from the app remain intact.
        self.assertEqual(by_lower.get(b"x-custom-preserve"), [b"kept"])
        self.assertEqual(
            by_lower.get(b"content-type"),
            [b"text/html; charset=utf-8"])

    def test_door_policy_rewrites_trailing_slash_in_place_without_redirect(
            self):
        token = "A" * 43
        cases = (
            ("/ask/", "/ask", b"/ask"),
            (f"/ask/{token}/", f"/ask/{token}", f"/ask/{token}".encode("ascii")),
            ("/ask/report/", "/ask/report", b"/ask/report"),
            ("/ask///", "/ask", b"/ask"),
            ("/ask", "/ask", b"/ask"),
        )

        async def echo_app(scope, receive, send):
            await send({
                "type": "http.response.start",
                "status": 200,
                "headers": [(b"content-type", b"text/plain")],
            })
            await send({
                "type": "http.response.body",
                "body": scope["path"].encode("ascii"),
            })

        for incoming, want_path, want_raw in cases:
            with self.subTest(incoming=incoming):
                scope = {"type": "http", "method": "GET", "path": incoming,
                         "raw_path": incoming.encode("ascii"), "headers": []}
                seen, sent = _run_policy(echo_app, scope)
                self.assertEqual(len(seen), 1)
                self.assertEqual(seen[0]["path"], want_path)
                self.assertEqual(seen[0]["raw_path"], want_raw)
                start = sent[0]
                self.assertEqual(start["status"], 200)
                by_lower: dict[bytes, list[bytes]] = {}
                for k, v in start["headers"]:
                    by_lower.setdefault(k.lower(), []).append(v)
                self.assertNotIn(b"location", by_lower)
                for name, expected in self.EXPECTED_HEADERS.items():
                    self.assertEqual(
                        by_lower.get(name.lower().encode("latin-1")),
                        [expected.encode("latin-1")],
                        f"rewritten {incoming!r} missing hardened {name}")
                self.assertEqual(sent[1]["body"], want_raw)

    def test_door_policy_leaves_non_door_and_non_http_scopes_untouched(self):
        async def passthrough_app(scope, receive, send):
            if scope["type"] == "http":
                await send({
                    "type": "http.response.start",
                    "status": 200,
                    "headers": [(b"x-app", b"outside")],
                })
                await send({"type": "http.response.body", "body": b"outside"})
            else:
                await send({"type": "lifespan.startup.complete"})

        outside_scope = {"type": "http", "method": "GET", "path": "/ask-other/",
                         "raw_path": b"/ask-other/", "headers": []}
        seen, sent = _run_policy(passthrough_app, outside_scope)
        self.assertEqual(seen[0]["path"], "/ask-other/")
        self.assertEqual(seen[0]["raw_path"], b"/ask-other/")
        self.assertEqual(sent[0]["headers"], [(b"x-app", b"outside")])

        lifespan_scope = {"type": "lifespan"}
        seen_ls, sent_ls = _run_policy(passthrough_app, lifespan_scope)
        self.assertEqual(seen_ls[0]["type"], "lifespan")
        self.assertEqual(sent_ls, [{"type": "lifespan.startup.complete"}])

    def test_door_policy_answers_detail_free_500_with_policy_headers_and_reraises(
            self):
        secret_detail = "sensitive-internal-state-must-never-leak"

        async def crashing_app(scope, receive, send):
            raise RuntimeError(secret_detail)

        sent: list[dict] = []

        async def receive():
            return {"type": "http.request", "body": b"", "more_body": False}

        async def send(message):
            sent.append(message)

        policy = ask_door.DoorPolicy(crashing_app)
        scope = {"type": "http", "method": "GET", "path": "/ask/" + "B" * 43,
                 "raw_path": ("/ask/" + "B" * 43).encode("ascii"),
                 "headers": []}

        with self.assertRaises(RuntimeError) as ctx:
            asyncio.run(policy(scope, receive, send))
        self.assertEqual(str(ctx.exception), secret_detail)

        self.assertEqual(len(sent), 2)
        start, body_msg = sent
        self.assertEqual(start["type"], "http.response.start")
        self.assertEqual(start["status"], 500)
        headers = {k.lower(): v for k, v in start["headers"]}
        self.assertEqual(
            headers[b"content-type"], b"text/plain; charset=utf-8")
        for name, value in self.EXPECTED_HEADERS.items():
            self.assertEqual(
                headers.get(name.lower().encode("latin-1")),
                value.encode("latin-1"))
        self.assertEqual(body_msg["type"], "http.response.body")
        self.assertEqual(body_msg["body"], b"Internal Server Error")
        self.assertNotIn(secret_detail.encode("utf-8"), body_msg["body"])
        self.assertNotIn(b"RuntimeError", body_msg["body"])

    def test_door_policy_does_not_double_start_when_error_follows_response_start(
            self):
        async def midstream_crash(scope, receive, send):
            await send({
                "type": "http.response.start",
                "status": 200,
                "headers": [(b"content-type", b"text/plain")],
            })
            raise RuntimeError("midstream failure")

        sent: list[dict] = []

        async def receive():
            return {"type": "http.request", "body": b"", "more_body": False}

        async def send(message):
            sent.append(message)

        policy = ask_door.DoorPolicy(midstream_crash)
        scope = {"type": "http", "method": "GET", "path": "/ask",
                 "raw_path": b"/ask", "headers": []}
        with self.assertRaises(RuntimeError):
            asyncio.run(policy(scope, receive, send))
        starts = [m for m in sent if m["type"] == "http.response.start"]
        self.assertEqual(len(starts), 1)
        self.assertEqual(starts[0]["status"], 200)


# ── F4: Real-campus draft leak, tripwire heading order, & XSS escaping ──────
class F4RealCampusDraftLeakTripwireHeadingAndXssEscaping(unittest.TestCase):
    def test_not_here_404_renders_safety_line_only_with_zero_draft_leak(self):
        resp = ask_door.not_here()
        self.assertEqual(resp.status_code, 404)
        body = resp.body.decode("utf-8")
        parsed = _parse_html(body)

        self.assertEqual(ask_door.NOT_HERE_TITLE, "Not found")
        self.assertEqual(parsed.title, "Not found")
        self.assertEqual(parsed.h1s, [])
        self.assertEqual(
            parsed.body_elements,
            [("p", ride_back.SAFETY), ("p", ride_back.DRAFT_MARK)])
        # Ruling 69 / 201: zero unseated draft copy, deflection copy, or mark.
        unescaped = html.unescape(body)
        self.assertNotIn(receipt_door.NOT_SEATED, body)
        self.assertNotIn(receipt_door.DEFLECTION_HEADING, unescaped)
        for line in receipt_door.DEFLECTION_SAYS:
            self.assertNotIn(line, unescaped)
        self.assertNotIn(ask_door.CONTROL, body)
        self.assertNotIn(ask_door.ROW_14, body)
        for key, sentence in ask_door.ASK_DRAFTS.items():
            self.assertNotIn(
                sentence, unescaped,
                f"not_here() leaked ASK_DRAFTS[{key!r}] on a real campus")

    def test_refused_404_renders_n12_draft_with_matching_title_and_sole_h1(
            self):
        resp = ask_door.refused()
        self.assertEqual(resp.status_code, 404)
        body = resp.body.decode("utf-8")
        parsed = _parse_html(body)

        self.assertEqual(parsed.h1s, [ask_door.ASK_DRAFTS["N-5"]])
        self.assertEqual(parsed.title, parsed.h1s[0])
        self.assertEqual(parsed.body_elements[0], ("p", ride_back.SAFETY))
        self.assertEqual(parsed.body_elements[1], ("h1", parsed.title))
        self.assertIn(ask_door.ASK_DRAFTS["N-12"], html.unescape(body))
        self.assertIn(receipt_door.NOT_SEATED, body)

    def test_composed_on_tripwire_hit_leads_with_deflection_heading_as_sole_h1(
            self):
        guidance = ask_door._guidance()
        resp = ask_door._composed(guidance, ask_door._p("extra note"))
        self.assertEqual(resp.status_code, 200)
        body = resp.body.decode("utf-8")
        parsed = _parse_html(body)

        self.assertEqual(parsed.h1s, [receipt_door.DEFLECTION_HEADING])
        self.assertEqual(parsed.title, receipt_door.DEFLECTION_HEADING)
        self.assertEqual(parsed.body_elements[0], ("p", ride_back.SAFETY))
        self.assertEqual(
            parsed.body_elements[1],
            ("h1", receipt_door.DEFLECTION_HEADING))
        for line in receipt_door.DEFLECTION_SAYS:
            self.assertIn(line, html.unescape(body))
        self.assertNotIn(
            f"<h1>{html.escape(ask_door.ASK_DRAFTS['N-5'])}</h1>", body)

    def test_composed_without_hit_leads_with_n5_heading_as_sole_h1(self):
        resp = ask_door._composed((), ask_door._p("calm body"), status=422)
        self.assertEqual(resp.status_code, 422)
        body = resp.body.decode("utf-8")
        parsed = _parse_html(body)

        self.assertEqual(parsed.h1s, [ask_door.ASK_DRAFTS["N-5"]])
        self.assertEqual(parsed.title, ask_door.ASK_DRAFTS["N-5"])
        self.assertEqual(parsed.body_elements[0], ("p", ride_back.SAFETY))
        self.assertEqual(
            parsed.body_elements[1],
            ("h1", ask_door.ASK_DRAFTS["N-5"]))

    def test_control_form_and_reference_escape_xss_payloads(self):
        payload = '<script>alert("x")</script>&"<>'
        escaped = html.escape(payload)

        ctrl = ask_door._control(payload)
        self.assertIn("method=post action='/ask/report'", ctrl)
        self.assertNotIn("<script>", ctrl)
        self.assertNotIn("</script>", ctrl)
        self.assertIn(f'value="{escaped}"', ctrl)
        self.assertIn(html.escape(ask_door.CONTROL), ctrl)
        self.assertIn(receipt_door.NOT_SEATED, ctrl)
        # Verify attribute cannot be broken out of via double-quote.
        match = re.search(r'name=words value="([^"]*)"', ctrl)
        self.assertIsNotNone(match)
        self.assertEqual(html.unescape(match.group(1)), payload)

        form = ask_door._form(payload)
        self.assertNotIn("<script>", form)
        self.assertNotIn("</script>", form)
        self.assertIn(f"maxlength={rr.WORDS_MAX}", form)
        self.assertIn(escaped, form)
        # Ruling 206: zero contact fields on the ask form.
        self.assertNotIn("<input", form)

        ref_html = ask_door._reference(payload)
        self.assertNotIn("<script>", ref_html)
        self.assertNotIn("</script>", ref_html)
        self.assertIn(escaped, ref_html)
        self.assertIn(html.escape(ask_door.REFERENCE_LABEL), ref_html)

    def test_unavailable_503_includes_control_only_on_hit_with_words(self):
        guidance = ask_door._guidance()
        words = 'fictional urgent <question> & "help"'

        hit_with_words = ask_door._unavailable(guidance, words)
        self.assertEqual(hit_with_words.status_code, 503)
        body_hit = hit_with_words.body.decode("utf-8")
        parsed_hit = _parse_html(body_hit)
        self.assertEqual(parsed_hit.h1s, [receipt_door.DEFLECTION_HEADING])
        self.assertEqual(parsed_hit.title, receipt_door.DEFLECTION_HEADING)
        self.assertIn(receipt_door.UNAVAILABLE, body_hit)
        self.assertIn(ask_door.ROW_14, body_hit)
        self.assertIn("action='/ask/report'", body_hit)
        self.assertIn(html.escape(words), body_hit)

        hit_no_words = ask_door._unavailable(guidance, None)
        self.assertEqual(hit_no_words.status_code, 503)
        body_no_words = hit_no_words.body.decode("utf-8")
        self.assertNotIn("<form", body_no_words)
        self.assertNotIn(ask_door.CONTROL, body_no_words)
        self.assertIn(receipt_door.UNAVAILABLE, body_no_words)
        self.assertIn(ask_door.ROW_14, body_no_words)

        calm_with_words = ask_door._unavailable((), words)
        self.assertEqual(calm_with_words.status_code, 503)
        body_calm = calm_with_words.body.decode("utf-8")
        parsed_calm = _parse_html(body_calm)
        self.assertEqual(parsed_calm.h1s, [ask_door.ASK_DRAFTS["N-5"]])
        self.assertNotIn("<form", body_calm)


# ── F5: CRLF normalization & unkeepable/invisible input gates ───────────────
class F5LineNormalizationAndInputGates(unittest.TestCase):
    def test_lines_normalizes_crlf_and_cr_to_lf_matching_textarea_count(self):
        self.assertEqual(ask_door._lines("a\r\nb\rc\nd"), "a\nb\nc\nd")
        self.assertEqual(ask_door._lines("\r\n\r\n"), "\n\n")

        # 1,999 chars + CRLF is 2,001 raw bytes/chars from a browser form post,
        # but counts as 2,000 in the textarea and MUST be accepted after _lines.
        at_limit_raw = ("x" * (rr.WORDS_MAX - 1)) + "\r\n"
        self.assertEqual(len(at_limit_raw), rr.WORDS_MAX + 1)
        normalized = ask_door._lines(at_limit_raw)
        self.assertEqual(len(normalized), rr.WORDS_MAX)
        self.assertTrue(ask_door._valid(normalized))

        over_limit_raw = ("x" * rr.WORDS_MAX) + "\r\n"
        self.assertFalse(ask_door._valid(ask_door._lines(over_limit_raw)))

    def test_valid_rejects_empty_invisible_unkeepable_and_overlong_and_accepts_2000(
            self):
        rejected = (
            ("empty", ""),
            ("spaces", "   "),
            ("whitespace only", " \t\n "),
            ("zero-width space", "\u200b"),
            ("bom only", "\ufeff"),
            ("nul byte", "fictional\x00question"),
            ("lone surrogate", "fictional\ud800question"),
            ("over max 2001", "a" * (rr.WORDS_MAX + 1)),
        )
        for label, sample in rejected:
            with self.subTest(rejected=label):
                self.assertFalse(ask_door._valid(sample))

        accepted = (
            ("single visible char", "?"),
            ("exact max 2000", "a" * rr.WORDS_MAX),
            ("visible with invisible padding", " \u200b hello \n"),
        )
        for label, sample in accepted:
            with self.subTest(accepted=label):
                self.assertTrue(ask_door._valid(sample))

    def test_why_distinguishes_unkeepable_empty_and_too_long_with_precedence(
            self):
        self.assertEqual(ask_door._why("bad\x00char"), ask_door.WHY_UNKEEPABLE)
        self.assertEqual(ask_door._why("bad\ud800char"), ask_door.WHY_UNKEEPABLE)
        # Unkeepable takes precedence over empty and over-length.
        self.assertEqual(ask_door._why("\x00"), ask_door.WHY_UNKEEPABLE)
        self.assertEqual(
            ask_door._why(("a" * (rr.WORDS_MAX + 1)) + "\x00"),
            ask_door.WHY_UNKEEPABLE)

        for empty in ("", "   ", "\u200b", "\t\n"):
            with self.subTest(empty=repr(empty)):
                self.assertEqual(ask_door._why(empty), ask_door.WHY_EMPTY)

        self.assertEqual(
            ask_door._why("a" * (rr.WORDS_MAX + 1)),
            ask_door.WHY_TOO_LONG)
        self.assertEqual(
            len({ask_door.WHY_UNKEEPABLE, ask_door.WHY_EMPTY,
                 ask_door.WHY_TOO_LONG}),
            3)

    def test_keepable_strips_nul_and_lone_surrogates_preserving_valid_utf8(
            self):
        dirty = "caf\u00e9\x00 line1\n\ud800line2\udfff!"
        cleaned = ask_door._keepable(dirty)
        self.assertEqual(cleaned, "caf\u00e9 line1\nline2!")
        self.assertNotIn("\x00", cleaned)
        self.assertEqual(session.storable_text(cleaned), cleaned)


# ── F6: Free-text smuggling & vocabulary parity ─────────────────────────────
class F6FreeTextSmugglingAndVocabularyParity(unittest.TestCase):
    def test_pydantic_models_forbid_extra_fields_and_close_vocabularies(self):
        # AnswerIn accepts all 4 closed classes and forbids any extra field.
        for cls in rr.ANSWER_CLASSES:
            parsed = api.AnswerIn(answer_class=cls)
            self.assertEqual(parsed.answer_class, cls)
        with self.assertRaises(ValidationError):
            api.AnswerIn(answer_class="proofing_needed", note="smuggled text")
        with self.assertRaises(ValidationError):
            api.AnswerIn(answer_class="free_text_answer")

        # PassIn accepts all 3 closed reasons and forbids any extra field.
        for reason in rr.PASS_REASONS:
            parsed = api.PassIn(reason=reason)
            self.assertEqual(parsed.reason, reason)
        with self.assertRaises(ValidationError):
            api.PassIn(reason="conflict_of_interest", comment="smuggled text")
        with self.assertRaises(ValidationError):
            api.PassIn(reason="unlisted_reason")

        # FloodCloseIn accepts booleans and forbids any extra field.
        self.assertTrue(
            api.FloodCloseIn(
                answer_all_not_a_record_request=True
            ).answer_all_not_a_record_request)
        self.assertFalse(
            api.FloodCloseIn(
                answer_all_not_a_record_request=False
            ).answer_all_not_a_record_request)
        with self.assertRaises(ValidationError):
            api.FloodCloseIn(
                answer_all_not_a_record_request=True,
                message="smuggled text")
        with self.assertRaises(ValidationError):
            api.FloodCloseIn()

    def test_vocabulary_parity_across_record_requests_ask_door_and_api(self):
        answer_literal = get_args(api.AnswerIn.model_fields["answer_class"].annotation)
        pass_literal = get_args(api.PassIn.model_fields["reason"].annotation)

        self.assertEqual(rr.ANSWER_CLASSES, rr.INTERIM_CLASSES + rr.FINAL_CLASSES)
        self.assertEqual(len(rr.INTERIM_CLASSES), 1)
        self.assertEqual(len(rr.FINAL_CLASSES), 3)
        self.assertEqual(set(rr.INTERIM_CLASSES) & set(rr.FINAL_CLASSES), set())

        # Exact parity between record_requests, ask_door, and API schemas.
        self.assertEqual(answer_literal, rr.ANSWER_CLASSES)
        self.assertEqual(
            ask_door.CLASS_SENTENCE,
            {
                "proofing_needed": "A-1",
                "answered_after_proof": "A-2",
                "not_proved": "A-3",
                "not_a_record_request": "A-4",
            })
        self.assertEqual(set(ask_door.CLASS_SENTENCE.keys()), set(rr.ANSWER_CLASSES))
        self.assertEqual(pass_literal, rr.PASS_REASONS)
        for cls, draft_key in ask_door.CLASS_SENTENCE.items():
            self.assertIn(draft_key, ask_door.ASK_DRAFTS, cls)
            self.assertTrue(ask_door.ASK_DRAFTS[draft_key].strip())

        # API refusal dictionary and routine constants stay complete.
        self.assertEqual(
            set(api.REFUSED.keys()),
            {"passed", "answered", "closed", "officer_only", "no_backup"})
        for key, text in api.REFUSED.items():
            self.assertTrue(text.strip(), key)
        for label in (api.NOT_A_SHIELD_SEAT, api.FLAT_MISS, api.REFERENCE_IS,
                      ask_door.REPORT_REFUSED):
            self.assertTrue(label.strip())
        self.assertIn("never proof of identity", api.REFERENCE_IS.lower())

    def test_pre_db_guards_in_answer_and_pass_to_backup_reject_unknown_values(
            self):
        sentinel = _NoDbConn()
        for bad_class in ("", "unknown", "approved", "free text"):
            with self.subTest(bad_class=bad_class):
                with self.assertRaises(ValueError):
                    rr.answer(
                        sentinel, tenant_id=TENANT_A, request_id=REQ_A,
                        seat="officer.fictional", answer_class=bad_class)

        for bad_reason in ("", "other", "personal", "free text"):
            with self.subTest(bad_reason=bad_reason):
                with self.assertRaises(ValueError):
                    rr.pass_to_backup(
                        sentinel, tenant_id=TENANT_A, request_id=REQ_A,
                        seat="officer.fictional", reason=bad_reason)


# ── F7: State precedence, salt hiding, SLOTS, & provisional constants ───────
class F7StatePrecedenceSaltHidingSlotsAndProvisionalConstants(
        unittest.TestCase):
    def test_state_enforces_strict_precedence_across_all_16_combinations(self):
        for final, interim, escalated, passed in itertools.product(
                (None, "not_proved"),
                (None, "proofing_needed"),
                (False, True),
                (False, True)):
            if final:
                expected = "answered"
            elif interim:
                expected = "interim"
            elif passed:
                expected = "passed"
            elif escalated:
                expected = "escalated"
            else:
                expected = "waiting"
            with self.subTest(final=final, interim=interim,
                              escalated=escalated, passed=passed):
                self.assertEqual(
                    rr._state(final, interim, escalated, passed), expected)

    def test_item_hides_raw_seal_salt_and_handles_post_scrub_none(self):
        unscrubbed_row = (
            uuid.UUID(REQ_A),
            FIXED_CREATED_AT,
            42,
            "shield_officer",
            False,
            False,
            None,
            None,
            "proofing_needed",
            "officer.fictional",
            None,
            None,
            "Fictional question about campus records",
            False,
            False,
            uuid.UUID(FLOOD_A),
            SALT_A,
        )
        expected_keys = {
            "request_id", "reference", "seal_ref", "created_at", "age_minutes",
            "state", "routed_to", "escalated", "passed_by", "pass_reason",
            "interim_class", "interim_by", "final_class", "final_by",
            "words", "words_removed", "tripwire", "flood",
        }
        item = rr._item(TENANT_A, unscrubbed_row)
        self.assertEqual(set(item.keys()), expected_keys)
        self.assertNotIn("seal_salt", item)
        serialized = json.dumps(item)
        self.assertNotIn(SALT_A.hex(), serialized)
        self.assertNotIn(base64.b64encode(SALT_A).decode("ascii"), serialized)
        self.assertNotIn(
            base64.urlsafe_b64encode(SALT_A).decode("ascii"), serialized)
        self.assertNotIn(
            base64.urlsafe_b64encode(SALT_A).rstrip(b"=").decode("ascii"),
            serialized)
        self.assertEqual(
            item["seal_ref"], rr.seal_ref(SALT_A, TENANT_A, REQ_A))
        self.assertEqual(item["request_id"], REQ_A)
        self.assertEqual(item["reference"], rr.ref(REQ_A))
        self.assertEqual(item["flood"], rr.ref(FLOOD_A))
        self.assertEqual(item["state"], "interim")
        self.assertEqual(item["created_at"], FIXED_CREATED_AT.isoformat())
        self.assertEqual(item["age_minutes"], 42)
        self.assertFalse(item["words_removed"])

        # Post-scrub row: words and salt are None; seal_ref must be None.
        scrubbed_row = (
            uuid.UUID(REQ_A),
            FIXED_CREATED_AT,
            60 * 24 * 35,
            "shield_backup",
            True,
            True,
            "officer.fictional",
            "conflict_of_interest",
            "proofing_needed",
            "officer.fictional",
            "answered_after_proof",
            "backup.fictional",
            None,
            True,
            False,
            None,
            None,
        )
        scrubbed = rr._item(TENANT_A, scrubbed_row)
        self.assertEqual(set(scrubbed.keys()), expected_keys)
        self.assertNotIn("seal_salt", scrubbed)
        self.assertIsNone(scrubbed["seal_ref"])
        self.assertIsNone(scrubbed["words"])
        self.assertTrue(scrubbed["words_removed"])
        self.assertIsNone(scrubbed["flood"])
        self.assertEqual(scrubbed["state"], "answered")

    def test_slots_preserve_visible_founder_placeholders_for_a1_and_a3(self):
        self.assertEqual(set(ask_door.SLOTS.keys()), {"A-1", "A-3"})
        self.assertEqual(len(ask_door.SLOTS["A-1"]), 2)
        self.assertEqual(len(ask_door.SLOTS["A-3"]), 1)
        for key, slots in ask_door.SLOTS.items():
            self.assertIn(key, ask_door.ASK_DRAFTS)
            for slot in slots:
                self.assertTrue(
                    slot.startswith("{") and slot.endswith("}") and len(slot) > 2,
                    f"SLOTS[{key!r}] placeholder must remain visibly braced: {slot!r}")

    def test_provisional_constants_and_shield_roles_contract(self):
        self.assertEqual(rr.SHIELD_ROLES, ("shield_officer", "shield_backup"))
        self.assertEqual(rr.CLOCK_KEY, "record_request_answer_escalation")
        self.assertEqual(rr.CLOCK_BOUNDS, (1, 1440))
        self.assertEqual(rr.RETENTION_DAYS, 30)
        self.assertEqual(rr.MAX_AGE_DAYS, 90)
        self.assertLess(rr.RETENTION_DAYS, rr.MAX_AGE_DAYS)
        self.assertEqual(rr.FOLD_MINUTES, 60)
        self.assertEqual(rr.FLOOD_PER_HOUR, 20)
        self.assertEqual(rr.WORDS_MAX, 2000)
        self.assertEqual(rr.LIST_LIMIT, 200)
        self.assertEqual(rr.FOLDED_LISTED, 50)
        self.assertEqual(rr.UNANSWERED_KIND, "record_request_unanswered")
        self.assertEqual(rr.FLOOD_KIND, "record_request_flood")
        self.assertEqual(rr.Refused("passed").why, "passed")
        self.assertTrue(issubclass(rr.NotFound, Exception))
        self.assertTrue(issubclass(rr.Refused, Exception))


if __name__ == "__main__":
    unittest.main()
