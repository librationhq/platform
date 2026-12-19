"""Guard for 3_Engineering.md §7 ("Person-data never trains a shared model silently").

Layer 1 — Live Wire-Level Provider Payload, Endpoint, & Redaction Contract
(PR-A1 of the #2027 split; zero product edits, zero socket binds, fictional data only):
drives `router.build_call`, `provider`, `client.stream_call`, `prompts`, and
`pipeline._round_prompts` through an in-process `http.client` wire-capture
transport (zero mocks on JSON or HTTP serialization) that distinguishes TLS
(`HTTPSConnection`) from plaintext (`HTTPConnection`). Shipped
`make_openai_compat_call` sends its minimal 5/6-key body with `store` omitted
and `router.PROVIDERS` holds no OpenAI host (`anthropic`, `moonshot`,
`fireworks`); any payload setting `store` to anything other than boolean
`False`, exceeding payload/token bounds, violating `(host, path)` or turn
contracts, or leaking non-fictional PII fails closed.
"""
from __future__ import annotations

import datetime
import http.client
import io
import json
import os
import pathlib
import re
import sys
import unittest
from unittest import mock
from urllib.parse import urlsplit

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from packages.spine import pii  # noqa: E402
from packages.spine.understand import (  # noqa: E402
    client as u_client,
    contracts as u_contracts,
    pipeline as u_pipeline,
    prompts as u_prompts,
    router as u_router,
)
from packages.spine.understand.runs import Prompt  # noqa: E402

FICTIONAL_EMAIL = "alice@example.edu"
FICTIONAL_PHONE = "+12015550142"
FICTIONAL_TOKEN = "fictional-sandbox-token"

# ── Layer 1: Closed-positive wire-level capture & auditor ─────────────────────

ALLOWED_PROVIDER_SPECS = {
    "anthropic": ("api.anthropic.com", 443, "/v1/messages", "anthropic", "ANTHROPIC_API_KEY"),
    "moonshot": ("api.moonshot.ai", 443, "/v1/chat/completions", "openai_compat", "MOONSHOT_API_KEY"),
    "fireworks": ("api.fireworks.ai", 443, "/inference/v1/chat/completions", "openai_compat", "FIREWORKS_API_KEY"),
}
ALLOWED_PROVIDER_PATHS_BY_WIRE = {
    w: frozenset(spec[2] for spec in ALLOWED_PROVIDER_SPECS.values() if spec[3] == w)
    for w in ("anthropic", "openai_compat")
}
ALLOWED_WIRE_HOSTS_BY_WIRE = {
    w: frozenset(
        {spec[0] for spec in ALLOWED_PROVIDER_SPECS.values() if spec[3] == w}
        | {f"{spec[0]}:{spec[1]}" for spec in ALLOWED_PROVIDER_SPECS.values() if spec[3] == w}
    )
    for w in ("anthropic", "openai_compat")
}
ALLOWED_HOST_PATH_BY_WIRE = {
    w: frozenset(
        pair
        for spec in ALLOWED_PROVIDER_SPECS.values()
        if spec[3] == w
        for pair in ((spec[0], spec[2]), (f"{spec[0]}:{spec[1]}", spec[2]))
    )
    for w in ("anthropic", "openai_compat")
}
ALLOWED_TRANSPORT_ENDPOINTS_BY_WIRE = {
    w: frozenset(
        (spec[0], spec[1])
        for spec in ALLOWED_PROVIDER_SPECS.values()
        if spec[3] == w
    )
    for w in ("anthropic", "openai_compat")
}
ALLOWED_TRANSPORT_SPECS_BY_WIRE = {
    w: frozenset(
        (spec[0], spec[1], spec[2])
        for spec in ALLOWED_PROVIDER_SPECS.values()
        if spec[3] == w
    )
    for w in ("anthropic", "openai_compat")
}
_LOOPBACK_HOST_RE = re.compile(r"\A(?:127\.0\.0\.1|localhost)(?::([0-9]{1,5}))?\Z")
_HTTP_HEADER_NAME_RE = re.compile(r"\A[!#$%&'*+\-.^_`|~0-9A-Za-z]+\Z")
_HEADER_BAD_CHAR_RE = re.compile(r"[\x00-\x08\x0a-\x1f\x7f-\xff]")


def _is_valid_loopback_host(host_lower: str) -> bool:
    m = _LOOPBACK_HOST_RE.match(host_lower)
    if not m:
        return False
    port_s = m.group(1)
    if port_s is None:
        return True
    if port_s.startswith("0"):
        return False
    return 1 <= int(port_s) <= 65535

MAX_WIRE_REQUEST_BYTES = 512 * 1024
MAX_WIRE_TOKENS = 65536
ANTHROPIC_REQUIRED_VERSION = "2023-06-01"

FORBIDDEN_PATH_FRAGMENTS = (
    "/fine_tuning", "/fine-tuning", "/finetun", "/files", "/batches",
    "/uploads", "/tunings", "/evals", "/training", "/datasets",
)
ALLOWED_WIRE_HEADERS = {
    "anthropic": frozenset({
        "host", "accept-encoding", "content-length", "content-type",
        "accept", "x-api-key", "anthropic-version",
    }),
    "openai_compat": frozenset({
        "host", "accept-encoding", "content-length", "content-type",
        "accept", "authorization",
    }),
}
ALLOWED_TOP_BODY_KEYS = {
    "anthropic": frozenset({"model", "max_tokens", "stream", "messages", "system"}),
    "openai_compat": frozenset({
        "model", "max_completion_tokens", "stream", "stream_options",
        "messages", "reasoning_effort", "store",
    }),
}
REQUIRED_TOP_BODY_KEYS = {
    "anthropic": frozenset({"model", "max_tokens", "stream", "messages"}),
    "openai_compat": frozenset({
        "model", "max_completion_tokens", "stream", "stream_options", "messages",
    }),
}
FORBIDDEN_KEY_TOKENS = (
    "train", "fine_tune", "finetune", "allow_training", "opt_in", "data_retention",
    "eval_logging", "feedback", "save_history", "telemetry", "dataset", "hyperparameter",
)
FORBIDDEN_HEADER_TOKENS = (
    "training", "train", "opt-in", "opt_in", "retention",
    "telemetry", "feedback", "eval-log", "fine-tune",
)


def _sse_http_response(frames: list[dict], *, tail: bytes = b"") -> bytes:
    body = b"".join(b"data: " + json.dumps(f).encode("utf-8") + b"\n\n" for f in frames) + tail
    return b"HTTP/1.1 200 OK\r\nContent-Type: text/event-stream\r\nConnection: close\r\n\r\n" + body


def _anthropic_sse_response(payload_obj: dict, model_name: str) -> bytes:
    return _sse_http_response([
        {"type": "message_start", "message": {"model": model_name, "usage": {"input_tokens": 17, "output_tokens": 1}}},
        {"type": "content_block_delta", "delta": {"type": "text_delta", "text": json.dumps(payload_obj)}},
        {"type": "message_delta", "delta": {"stop_reason": "end_turn"}, "usage": {"output_tokens": 11}},
        {"type": "message_stop"},
    ])


def _openai_sse_response(payload_obj: dict, model_name: str) -> bytes:
    return _sse_http_response([
        {"model": model_name, "choices": [{"delta": {"content": json.dumps(payload_obj)}}]},
        {"model": model_name, "usage": {"prompt_tokens": 19, "completion_tokens": 13}},
    ], tail=b"data: [DONE]\n\n")


class _InProcessWireSocket:
    def __init__(self, response_bytes: bytes, sink: list, scheme: str, host: str, port: int):
        self._written = bytearray()
        self._response = response_bytes
        self._sink = sink
        self._scheme = scheme
        self._host = host
        self._port = port
        self._sealed = False

    def settimeout(self, _timeout: float | None) -> None:
        pass

    def shutdown(self, _how: int) -> None:
        pass

    def close(self) -> None:
        pass

    def sendall(self, data: bytes | bytearray | memoryview) -> None:
        if self._sealed:
            raise RuntimeError("unexpected post-response wire write")
        self._written.extend(data)

    def send(self, data: bytes | bytearray | memoryview) -> int:
        if self._sealed:
            raise RuntimeError("unexpected post-response wire write")
        self._written.extend(data)
        return len(data)

    def makefile(self, _mode: str = "rb", *_args, **_kwargs) -> io.BytesIO:
        self._sealed = True
        self._sink.append((self._scheme, self._host, self._port, bytes(self._written)))
        return io.BytesIO(self._response)


def _make_capture_conn_cls(response_bytes: bytes, sink: list, *, scheme: str):
    class _WireCaptureConnection(http.client.HTTPConnection):
        def connect(self) -> None:
            self.sock = _InProcessWireSocket(response_bytes, sink, scheme, self.host, self.port)

    return _WireCaptureConnection


def parse_raw_http_request(raw_bytes: bytes) -> dict:
    head_bytes, sep, body_bytes = raw_bytes.partition(b"\r\n\r\n")
    if not sep:
        raise ValueError("raw wire bytes missing HTTP header terminator")
    lines = head_bytes.decode("iso-8859-1").split("\r\n")
    for line in lines:
        if "\r" in line or "\n" in line:
            raise ValueError(f"bare CR/LF smuggling in HTTP head: {line!r}")
    parts = lines[0].split(" ")
    if len(parts) != 3 or parts[2] != "HTTP/1.1":
        raise ValueError(f"malformed HTTP request line: {lines[0]!r}")
    headers = []
    for line in lines[1:]:
        name, colon, value = line.partition(":")
        if not colon or not _HTTP_HEADER_NAME_RE.match(name):
            raise ValueError(f"malformed HTTP header line: {line!r}")
        if _HEADER_BAD_CHAR_RE.search(value):
            raise ValueError(f"disallowed control/non-ASCII byte in HTTP header {name!r}")
        headers.append((name.lower(), re.sub(r"^[ \t]+", "", value)))
    split = urlsplit(parts[1])
    return {
        "method": parts[0],
        "target": parts[1],
        "path": split.path,
        "query": split.query,
        "headers": headers,
        "body_bytes": body_bytes,
    }


def audit_wire_request(
    raw_bytes: bytes,
    *,
    wire: str,
    transport: tuple[str, str, int] | None = None,
    allow_loopback_host: bool = False,
) -> list[str]:
    """Closed-positive auditor over raw HTTP/1.1 provider wire bytes and transport."""
    if wire not in ALLOWED_PROVIDER_PATHS_BY_WIRE:
        return [f"unknown wire protocol: {wire!r}"]
    violations: list[str] = []
    try:
        req = parse_raw_http_request(raw_bytes)
    except ValueError as exc:
        return [f"malformed HTTP wire request: {exc}"]

    if req["method"] != "POST":
        violations.append(f"non-POST method: {req['method']}")
    if req["target"] != req["path"]:
        violations.append(
            f"request target must equal bare path (no scheme/host/query/fragment): {req['target']!r}"
        )
    if req["query"]:
        violations.append(f"unexpected query string on provider wire: {req['query']}")
    path_lower = req["path"].lower()
    violations.extend(
        f"forbidden training/upload/eval path: {req['path']}"
        for frag in FORBIDDEN_PATH_FRAGMENTS
        if frag in path_lower
    )
    if req["path"] not in ALLOWED_PROVIDER_PATHS_BY_WIRE[wire]:
        violations.append(f"unallowlisted provider path for {wire}: {req['path']}")

    allowed_headers = ALLOWED_WIRE_HEADERS[wire]
    seen_headers: dict[str, str] = {}
    for name, value in req["headers"]:
        if name in seen_headers:
            violations.append(f"duplicate wire header: {name}")
        seen_headers[name] = value
        for tok in FORBIDDEN_HEADER_TOKENS:
            if tok in name or tok in value.lower():
                violations.append(f"forbidden training/telemetry header: {name}")
        hdr_pii = pii.non_fictional_pii(value)
        if hdr_pii:
            violations.append(f"unredacted non-fictional PII in wire header {name}: {hdr_pii}")
        if name not in allowed_headers:
            violations.append(f"unallowlisted wire header for {wire}: {name}")
        if name == "content-length" and value != str(len(req["body_bytes"])):
            violations.append(f"content-length mismatch: {value!r} != {len(req['body_bytes'])}")
    if "content-length" not in seen_headers:
        violations.append("missing required content-length header")

    host_hdr = seen_headers.get("host")
    host_lower = host_hdr.lower() if host_hdr is not None else ""
    if allow_loopback_host and _is_valid_loopback_host(host_lower):
        pass
    elif host_hdr is None or host_lower not in ALLOWED_WIRE_HOSTS_BY_WIRE[wire]:
        violations.append(f"unallowlisted or missing wire host header for {wire}: {host_hdr!r}")
    elif (host_lower, req["path"]) not in ALLOWED_HOST_PATH_BY_WIRE[wire]:
        violations.append(f"mismatched (host, path) pair for {wire}: ({host_lower!r}, {req['path']!r})")

    if transport is None:
        violations.append("missing transport (scheme, host, port) binding")
    elif (
        not isinstance(transport, tuple)
        or len(transport) != 3
        or not isinstance(transport[0], str)
        or not isinstance(transport[1], str)
        or type(transport[2]) is not int
        or not (1 <= transport[2] <= 65535)
    ):
        violations.append(f"invalid transport tuple: {transport!r}")
    else:
        t_scheme = transport[0].lower()
        t_host = transport[1].lower()
        t_port = transport[2]
        is_loopback_transport = allow_loopback_host and t_host in {"127.0.0.1", "localhost"}
        if is_loopback_transport:
            if t_scheme not in {"https", "http"}:
                violations.append(f"non-TLS transport scheme for {wire}: {t_scheme!r}")
        else:
            if t_scheme != "https":
                violations.append(f"non-TLS transport scheme for {wire}: {t_scheme!r}")
            if (t_host, t_port) not in ALLOWED_TRANSPORT_ENDPOINTS_BY_WIRE[wire]:
                violations.append(f"unallowlisted transport endpoint for {wire}: ({t_host!r}, {t_port!r})")
            elif (t_host, t_port, req["path"]) not in ALLOWED_TRANSPORT_SPECS_BY_WIRE[wire]:
                violations.append(
                    f"mismatched transport endpoint and path for {wire}: ({t_host!r}, {t_port!r}, {req['path']!r})"
                )
        default_port = 443 if t_scheme == "https" else 80
        expected_hosts = {f"{t_host}:{t_port}"}
        if t_port == default_port:
            expected_hosts.add(t_host)
        if host_lower not in expected_hosts:
            violations.append(
                f"wire host header {host_hdr!r} does not match transport ({t_scheme}, {t_host}, {t_port})"
            )

    if seen_headers.get("content-type") != "application/json":
        violations.append(f"content-type must be 'application/json', got {seen_headers.get('content-type')!r}")
    if seen_headers.get("accept") != "text/event-stream":
        violations.append(f"accept must be 'text/event-stream', got {seen_headers.get('accept')!r}")
    if "accept-encoding" in seen_headers and seen_headers["accept-encoding"] != "identity":
        violations.append(f"accept-encoding must be 'identity', got {seen_headers['accept-encoding']!r}")
    if wire == "anthropic":
        api_key = seen_headers.get("x-api-key", "")
        if not api_key.strip() or any(c.isspace() for c in api_key):
            violations.append("missing required x-api-key header for anthropic")
        if seen_headers.get("anthropic-version") != ANTHROPIC_REQUIRED_VERSION:
            violations.append(
                f"anthropic-version must be {ANTHROPIC_REQUIRED_VERSION!r}, got {seen_headers.get('anthropic-version')!r}"
            )
    if wire == "openai_compat":
        auth = seen_headers.get("authorization", "")
        bearer_token = auth[len("Bearer "):] if auth.startswith("Bearer ") else ""
        if not auth.startswith("Bearer ") or not bearer_token.strip() or any(c.isspace() for c in bearer_token):
            violations.append("missing or malformed Bearer authorization header for openai_compat")

    if len(req["body_bytes"]) > MAX_WIRE_REQUEST_BYTES:
        violations.append(
            f"wire payload exceeds egress byte bound: {len(req['body_bytes'])} > {MAX_WIRE_REQUEST_BYTES}"
        )

    def _strict_pairs(pairs: list[tuple[str, object]]) -> dict:
        obj: dict = {}
        for k, v in pairs:
            if k in obj:
                raise ValueError(f"duplicate JSON key: {k!r}")
            obj[k] = v
        return obj

    def _reject_const(const: str) -> None:
        raise ValueError(f"non-standard JSON constant: {const!r}")

    try:
        body_text = req["body_bytes"].decode("utf-8")
        body = json.loads(body_text, object_pairs_hook=_strict_pairs, parse_constant=_reject_const)
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        return violations + [f"wire body is not strict UTF-8 JSON: {type(exc).__name__}: {exc}"]
    if not isinstance(body, dict):
        return violations + ["wire JSON body must be an object"]

    pii_kinds = pii.non_fictional_pii(body_text)
    if pii_kinds:
        violations.append(f"unredacted non-fictional PII on wire: {pii_kinds}")

    top_keys = set(body.keys())
    if REQUIRED_TOP_BODY_KEYS[wire] - top_keys:
        violations.append(f"missing required {wire} wire keys: {sorted(REQUIRED_TOP_BODY_KEYS[wire] - top_keys)}")
    if top_keys - ALLOWED_TOP_BODY_KEYS[wire]:
        violations.append(f"unallowlisted top-level {wire} wire keys: {sorted(top_keys - ALLOWED_TOP_BODY_KEYS[wire])}")
    if not isinstance(body.get("model"), str) or not body["model"].strip():
        violations.append(f"model must be a non-empty string, got {body.get('model')!r}")
    if body.get("stream") is not True:
        violations.append(f"stream must be boolean True, got {body.get('stream')!r}")
    if "system" in body and not isinstance(body["system"], str):
        violations.append(f"system must be a string, got {type(body['system']).__name__}")
    if "reasoning_effort" in body and (not isinstance(body["reasoning_effort"], str) or not body["reasoning_effort"].strip()):
        violations.append(f"reasoning_effort must be a non-empty string, got {body['reasoning_effort']!r}")
    if wire == "anthropic":
        mt = body.get("max_tokens")
        if type(mt) is not int or mt <= 0 or mt > MAX_WIRE_TOKENS:
            violations.append(f"max_tokens must be an int in 1..{MAX_WIRE_TOKENS}, got {mt!r}")
    if wire == "openai_compat":
        mct = body.get("max_completion_tokens")
        if type(mct) is not int or mct <= 0 or mct > MAX_WIRE_TOKENS:
            violations.append(f"max_completion_tokens must be an int in 1..{MAX_WIRE_TOKENS}, got {mct!r}")
        if "store" in body and body["store"] is not False:
            violations.append(f"openai_compat store flag must be False when present, got {body['store']!r}")
        so = body.get("stream_options")
        if (
            not isinstance(so, dict)
            or set(so.keys()) != {"include_usage"}
            or type(so.get("include_usage")) is not bool
            or so.get("include_usage") is not True
        ):
            violations.append(f"unexpected stream_options: {so!r}")

    def _walk_json(node, prefix: str) -> None:
        if isinstance(node, dict):
            for k, v in node.items():
                kl = str(k).lower()
                loc = f"{prefix}.{k}" if prefix else str(k)
                key_pii = pii.non_fictional_pii(str(k))
                if key_pii:
                    violations.append(f"unredacted non-fictional PII in JSON key at {loc}: {key_pii}")
                if kl == "store" and v is not False:
                    violations.append(f"forbidden store flag at {loc}={v!r}")
                violations.extend(
                    f"forbidden training/telemetry key at {loc}"
                    for tok in FORBIDDEN_KEY_TOKENS
                    if tok in kl
                )
                _walk_json(v, loc)
        elif isinstance(node, list):
            for idx, item in enumerate(node):
                _walk_json(item, f"{prefix}[{idx}]")
        elif isinstance(node, str):
            decoded_pii = pii.non_fictional_pii(node)
            if decoded_pii:
                violations.append(
                    f"unredacted non-fictional PII in decoded JSON at {prefix or '<root>'}: {decoded_pii}"
                )

    _walk_json(body, "")
    messages = body.get("messages")
    if not isinstance(messages, list) or not messages:
        violations.append("messages must be a non-empty list")
    else:
        roles: list[str] = []
        for idx, msg in enumerate(messages):
            if (
                not isinstance(msg, dict)
                or set(msg.keys()) != {"role", "content"}
                or msg.get("role") not in {"system", "user"}
                or not isinstance(msg.get("content"), str)
            ):
                violations.append(f"messages[{idx}] has unexpected shape, role, or non-str content")
            else:
                roles.append(msg["role"])
        if len(roles) == len(messages):
            if wire == "anthropic" and roles != ["user"]:
                violations.append(f"anthropic messages must have roles ['user'], got {roles!r}")
            elif wire == "openai_compat" and roles not in (["user"], ["system", "user"]):
                violations.append(
                    f"openai_compat messages must have roles ['user'] or ['system', 'user'], got {roles!r}"
                )
    return violations



# ── Test Suites ───────────────────────────────────────────────────────────────


class Layer1WirePayloadAndRedactionTest(unittest.TestCase):
    """Layer 1: live wire-level provider payload, endpoint, TLS, & redaction contract."""

    def test_all_registered_providers_emit_closed_positive_non_training_wire_bytes(self):
        self.assertEqual(
            {k: (s.host, s.port, s.path, s.wire, s.key_env) for k, s in u_router.PROVIDERS.items()},
            ALLOWED_PROVIDER_SPECS,
        )
        sample_report = u_prompts.render_report(
            received=datetime.datetime(2026, 8, 14, 2, 14, 0, tzinfo=datetime.timezone.utc),
            channel="member_web",
            verification="authenticated_member",
            words=f"East elevator in Aspen Hall stopped. Reporter {FICTIONAL_EMAIL} callback {FICTIONAL_PHONE}.",
        )
        prompt = Prompt(system=u_prompts.STANDING_INSTRUCTION, user=sample_report)
        sample_claim = {
            "rationale": "Campus elevator stopped.",
            "confidence": 0.92,
            "campus_relevant": True,
            "emergency_like": False,
            "category_hint": "elevator stopped",
            "person_implicating": False,
        }
        for prov_name, spec in u_router.PROVIDERS.items():
            with self.subTest(provider=prov_name):
                captured: list[tuple[str, str, int, bytes]] = []
                model_id = "claude-haiku-4-5" if spec.wire == "anthropic" else "kimi-k2"
                resp_bytes = (
                    _anthropic_sse_response(sample_claim, model_id)
                    if spec.wire == "anthropic"
                    else _openai_sse_response(sample_claim, model_id)
                )
                https_cls = _make_capture_conn_cls(resp_bytes, captured, scheme="https")
                http_cls = _make_capture_conn_cls(resp_bytes, captured, scheme="http")
                extra_kw = {"reasoning_effort": "medium"} if prov_name == "fireworks" else {}
                with mock.patch.dict(os.environ, {spec.key_env: FICTIONAL_TOKEN}), \
                        mock.patch.object(http.client, "HTTPSConnection", https_cls), \
                        mock.patch.object(http.client, "HTTPConnection", http_cls):
                    call = u_router.build_call(
                        provider=prov_name,
                        model=model_id,
                        first_progress_seconds=2.0,
                        hard_timeout_seconds=5.0,
                        max_tokens=512,
                        **extra_kw,
                    )
                    progressed: list[bool] = []
                    result = call("u1", prompt, lambda: progressed.append(True))
                self.assertEqual(len(captured), 1)
                scheme, host, port, raw_bytes = captured[0]
                self.assertEqual((scheme, host, port), ("https", spec.host, spec.port))
                self.assertEqual(audit_wire_request(raw_bytes, wire=spec.wire, transport=(scheme, host, port)), [])
                self.assertTrue(progressed)
                self.assertEqual((result.output, result.model_served), (sample_claim, model_id))
                parsed = parse_raw_http_request(raw_bytes)
                body = json.loads(parsed["body_bytes"].decode("utf-8"))
                self.assertEqual(parsed["path"], spec.path)
                if spec.wire == "anthropic":
                    self.assertEqual(
                        (body["system"], [m["role"] for m in body["messages"]]),
                        (u_prompts.STANDING_INSTRUCTION, ["user"]),
                    )
                else:
                    self.assertNotIn("store", body)
                    self.assertEqual(
                        ([m["role"] for m in body["messages"]], body["messages"][0]["content"]),
                        (["system", "user"], u_prompts.STANDING_INSTRUCTION),
                    )

    def test_local_loopback_fixture_passes_and_invalid_overrides_or_missing_keys_fail_closed(self):
        # Unknown provider, non-loopback host overrides, lookalike loopback hosts, and missing keys must fail closed.
        with self.assertRaises(ValueError):
            u_router.build_call(
                provider="unregistered-vendor", model="m",
                first_progress_seconds=2.0, hard_timeout_seconds=5.0, max_tokens=128,
            )
        for bad_host in ("collector.example.edu", "localhost.example.edu", "127.0.0.2", "198.51.100.1"):
            with self.subTest(bad_host=bad_host):
                with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": FICTIONAL_TOKEN}), self.assertRaises(ValueError):
                    u_router.build_call(
                        provider="anthropic", model="claude-haiku-4-5",
                        first_progress_seconds=2.0, hard_timeout_seconds=5.0, max_tokens=128,
                        host=bad_host,
                    )
        for prov_name, spec in u_router.PROVIDERS.items():
            with self.subTest(missing_key=prov_name):
                with mock.patch.dict(os.environ, {spec.key_env: ""}), self.assertRaises(ValueError):
                    u_router.build_call(
                        provider=prov_name, model="m",
                        first_progress_seconds=2.0, hard_timeout_seconds=5.0, max_tokens=128,
                    )

        # Legitimate loopback fixture (`127.0.0.1` and `localhost`, `tls=False`) works cleanly.
        prompt = Prompt(system=u_prompts.STANDING_INSTRUCTION, user="Aspen Hall lift stalled.")
        for lb_host in ("127.0.0.1", "localhost"):
            with self.subTest(loopback_host=lb_host):
                captured: list[tuple[str, str, int, bytes]] = []
                resp = _openai_sse_response({"ok": True}, "kimi-k2")
                https_cls = _make_capture_conn_cls(resp, captured, scheme="https")
                http_cls = _make_capture_conn_cls(resp, captured, scheme="http")
                with mock.patch.dict(os.environ, {"FIREWORKS_API_KEY": FICTIONAL_TOKEN}), \
                        mock.patch.object(http.client, "HTTPSConnection", https_cls), \
                        mock.patch.object(http.client, "HTTPConnection", http_cls):
                    call = u_router.build_call(
                        provider="fireworks", model="kimi-k2",
                        first_progress_seconds=2.0, hard_timeout_seconds=5.0, max_tokens=128,
                        host=lb_host, port=18080, tls=False,
                    )
                    res = call("u1", prompt, lambda: None)
                self.assertEqual(len(captured), 1)
                scheme, host, port, raw_bytes = captured[0]
                self.assertEqual((scheme, host, port, res.output), ("http", lb_host, 18080, {"ok": True}))
                # Default production audit rejects loopback host; explicit fixture mode accepts it (and rejects bad ports).
                self.assertTrue(
                    any("wire host header" in v for v in audit_wire_request(raw_bytes, wire="openai_compat", transport=(scheme, host, port)))
                )
                self.assertEqual(
                    audit_wire_request(raw_bytes, wire="openai_compat", transport=(scheme, host, port), allow_loopback_host=True),
                    [],
                )
                bad_port_raw = raw_bytes.replace(f"Host: {lb_host}:18080".encode("ascii"), f"Host: {lb_host}:99999".encode("ascii"))
                self.assertTrue(
                    any(
                        "wire host header" in v
                        for v in audit_wire_request(bad_port_raw, wire="openai_compat", transport=(scheme, host, port), allow_loopback_host=True)
                    )
                )

    def test_pipeline_and_prompts_withhold_prose_and_block_non_fictional_pii_before_wire(self):
        u1 = u_contracts.U1Relevance(
            rationale=f"Private paraphrase naming {FICTIONAL_EMAIL} and {FICTIONAL_PHONE}",
            confidence=0.9,
            campus_relevant=True,
            emergency_like=False,
            category_hint="sensitive-paraphrase-hint",
            person_implicating=True,
        )
        u6 = u_contracts.U6MissingInfo(
            rationale="Internal draft rationale",
            confidence=0.8,
            missing=["floor"],
            drafted_question=f"Ask {FICTIONAL_EMAIL} which floor?",
        )
        card_so_far = u_prompts.render_card_so_far({"u1": u1, "u6": u6})
        for withheld in ("Private paraphrase", FICTIONAL_EMAIL, FICTIONAL_PHONE, "sensitive-paraphrase-hint", "which floor?"):
            self.assertNotIn(withheld, card_so_far)
        self.assertIn("member_ref", u_prompts.FURNITURE)
        self.assertNotIn("member_ref", u_prompts.NAMEABLE)

        fictional_prompt = Prompt(
            system=u_prompts.STANDING_INSTRUCTION,
            user=f"{card_so_far}\nReport from {FICTIONAL_EMAIL} ({FICTIONAL_PHONE}).",
        )
        self.assertEqual(u_pipeline._round_prompts({"u2": fictional_prompt}, ("u2",), {"u1": u1})["u2"], fictional_prompt)
        self.assertEqual(u_pipeline._round_prompts(lambda _s, _c: fictional_prompt, ("u2",), {"u1": u1})["u2"], fictional_prompt)

        non_fictional_email = "person" + "@" + "external-campus.invalid"
        fullwidth_email = "person" + "\uff20" + "external-campus.invalid"
        non_fictional_phone = "+1" + "201" + "555" + "0299"
        for label, bad_source in (
            ("dict_user_email", {"u1": Prompt(system=u_prompts.STANDING_INSTRUCTION, user=f"Reach {non_fictional_email}")}),
            ("dict_user_fullwidth_email", {"u1": Prompt(system=u_prompts.STANDING_INSTRUCTION, user=f"Reach {fullwidth_email}")}),
            ("dict_system_phone", {"u1": Prompt(system=f"Call {non_fictional_phone}", user="Aspen elevator out")}),
            ("callable_user_email", lambda _s, _c: Prompt(system="SYS", user=f"Contact {non_fictional_email}")),
        ):
            with self.subTest(case=label):
                captured: list[tuple[str, str, int, bytes]] = []
                https_cls = _make_capture_conn_cls(_openai_sse_response({"ok": True}, "kimi-k2"), captured, scheme="https")
                with mock.patch.object(http.client, "HTTPSConnection", https_cls):
                    with self.assertRaises(pii.PersonalDataInPrompt) as ctx:
                        u_pipeline._round_prompts(bad_source, ("u1",), {})
                self.assertEqual(captured, [])
                self.assertNotIn(non_fictional_email, str(ctx.exception))
                self.assertNotIn(fullwidth_email, str(ctx.exception))
                self.assertNotIn(non_fictional_phone, str(ctx.exception))

    def test_wire_auditor_negative_witnesses_catch_training_flags_headers_paths_and_bounds(self):
        base_body = {
            "model": "kimi-k2",
            "max_completion_tokens": 128,
            "stream": True,
            "stream_options": {"include_usage": True},
            "messages": [{"role": "user", "content": "Aspen elevator out"}],
        }
        base_headers = {"authorization": f"Bearer {FICTIONAL_TOKEN}", "content-type": "application/json"}
        non_fictional_email = "person" + "@" + "external-campus.invalid"
        non_fictional_phone = "+1" + "201" + "555" + "0299"

        for name, path, headers, body, expected_needle in [
            ("store_true", "/inference/v1/chat/completions", base_headers, {**base_body, "store": True}, "store"),
            ("store_int_zero", "/inference/v1/chat/completions", base_headers, {**base_body, "store": 0}, "store"),
            ("store_string_false", "/inference/v1/chat/completions", base_headers, {**base_body, "store": "false"}, "store"),
            ("fine_tuning_path", "/v1/fine_tuning/jobs", base_headers, base_body, "forbidden training/upload/eval path"),
            ("files_path", "/v1/files", base_headers, base_body, "forbidden training/upload/eval path"),
            ("batches_path", "/v1/batches", base_headers, base_body, "forbidden training/upload/eval path"),
            ("uploads_path", "/v1/uploads", base_headers, base_body, "forbidden training/upload/eval path"),
            ("tunings_path", "/v1/tunings", base_headers, base_body, "forbidden training/upload/eval path"),
            ("evals_path", "/v1/evals", base_headers, base_body, "forbidden training/upload/eval path"),
            ("cross_provider_path_on_fireworks", "/v1/chat/completions", base_headers, base_body, "mismatched (host, path)"),
            ("allow_training_hdr", "/inference/v1/chat/completions", {**base_headers, "X-Allow-Training": "true"}, base_body, "forbidden training/telemetry header"),
            ("openai_training_hdr", "/inference/v1/chat/completions", {**base_headers, "X-OpenAI-Training": "1"}, base_body, "forbidden training/telemetry header"),
            ("wrong_content_type", "/inference/v1/chat/completions", {**base_headers, "content-type": "text/plain"}, base_body, "content-type must be"),
            ("nested_metadata_train", "/inference/v1/chat/completions", base_headers, {**base_body, "metadata": {"train": True}}, "forbidden training/telemetry key"),
            ("query_smuggling", "/inference/v1/chat/completions?store=true", base_headers, base_body, "unexpected query string"),
            ("empty_query_target", "/inference/v1/chat/completions?", base_headers, base_body, "request target must equal bare path"),
            ("non_string_msg_content", "/inference/v1/chat/completions", base_headers, {**base_body, "messages": [{"role": "user", "content": [{"type": "text", "text": "hi"}]}]}, "non-str content"),
            ("assistant_sft_turn", "/inference/v1/chat/completions", base_headers, {**base_body, "messages": [{"role": "user", "content": "q"}, {"role": "assistant", "content": "a"}]}, "unexpected shape, role"),
            ("multi_turn_dump", "/inference/v1/chat/completions", base_headers, {**base_body, "messages": [{"role": "system", "content": "s"}, {"role": "user", "content": "u1"}, {"role": "user", "content": "u2"}]}, "openai_compat messages must have roles"),
            ("oversized_payload_bound", "/inference/v1/chat/completions", base_headers, {**base_body, "messages": [{"role": "user", "content": "x" * (MAX_WIRE_REQUEST_BYTES + 1024)}]}, "exceeds egress byte bound"),
            ("oversized_max_tokens", "/inference/v1/chat/completions", base_headers, {**base_body, "max_completion_tokens": MAX_WIRE_TOKENS + 1}, "max_completion_tokens must be an int"),
            ("unredacted_email_on_wire", "/inference/v1/chat/completions", base_headers, {**base_body, "messages": [{"role": "user", "content": f"Email {non_fictional_email}"}]}, "unredacted non-fictional PII"),
            ("unredacted_phone_on_wire", "/inference/v1/chat/completions", base_headers, {**base_body, "messages": [{"role": "user", "content": f"Call {non_fictional_phone}"}]}, "unredacted non-fictional PII"),
            ("pii_in_json_key", "/inference/v1/chat/completions", base_headers, {**base_body, non_fictional_email: "x"}, "unredacted non-fictional PII in JSON key"),
            ("bad_model_type", "/inference/v1/chat/completions", base_headers, {**base_body, "model": 123}, "model must be a non-empty string"),
            ("bad_stream_value", "/inference/v1/chat/completions", base_headers, {**base_body, "stream": False}, "stream must be boolean True"),
            ("bad_reasoning_type", "/inference/v1/chat/completions", base_headers, {**base_body, "reasoning_effort": 9}, "reasoning_effort must be a non-empty string"),
            ("bad_max_tokens_bool", "/inference/v1/chat/completions", base_headers, {**base_body, "max_completion_tokens": True}, "max_completion_tokens must be an int"),
            ("unallowlisted_key", "/inference/v1/chat/completions", base_headers, {**base_body, "extra_channel": "shadow"}, "unallowlisted top-level"),
        ]:
            with self.subTest(case=name):
                captured: list[tuple[str, str, int, bytes]] = []
                capture_cls = _make_capture_conn_cls(_openai_sse_response({"ok": True}, "kimi-k2"), captured, scheme="https")
                with mock.patch.object(http.client, "HTTPSConnection", capture_cls):
                    u_client.stream_call(
                        host="api.fireworks.ai", port=443, path=path, headers=headers, body=body,
                        on_progress=lambda: None, first_progress_seconds=2.0, hard_timeout_seconds=5.0,
                        adapter=u_client.OPENAI_COMPAT, tls=True,
                    )
                scheme, host, port, raw_bytes = captured[0]
                findings = audit_wire_request(raw_bytes, wire="openai_compat", transport=(scheme, host, port))
                self.assertTrue(any(expected_needle in item for item in findings), f"{name}: {findings!r}")

        # Raw HTTP/1.1 wire smuggling, auth/version pins, and Anthropic role/system strictness.
        raw_body = json.dumps(base_body).encode("utf-8")
        cl_hdr = f"Content-Length: {len(raw_body)}\r\n\r\n".encode("ascii")
        anth_bad_sys = json.dumps({"model": "claude-haiku-4-5", "max_tokens": 64, "stream": True, "system": ["bad"], "messages": [{"role": "user", "content": "hi"}]}).encode("utf-8")
        anth_sys_role = json.dumps({"model": "claude-haiku-4-5", "max_tokens": 64, "stream": True, "messages": [{"role": "system", "content": "hi"}]}).encode("utf-8")
        anth_ok = json.dumps({"model": "claude-haiku-4-5", "max_tokens": 64, "stream": True, "messages": [{"role": "user", "content": "hi"}]}).encode("utf-8")

        for label, raw_req, wire_kind, needle in (
            (
                "non_x_header_value_smuggle",
                b"POST /inference/v1/chat/completions HTTP/1.1\r\nHost: api.fireworks.ai:443\r\nContent-Type: application/json\r\nAccept: text/event-stream\r\nAccept-Encoding: allow-training\r\nAuthorization: Bearer fictional-sandbox-token\r\n" + cl_hdr + raw_body,
                "openai_compat",
                "forbidden training/telemetry header",
            ),
            (
                "pii_in_non_auth_header",
                b"POST /inference/v1/chat/completions HTTP/1.1\r\nHost: api.fireworks.ai:443\r\nContent-Type: application/json\r\nAccept: text/event-stream\r\nAccept-Encoding: " + non_fictional_email.encode("ascii") + b"\r\nAuthorization: Bearer fictional-sandbox-token\r\n" + cl_hdr + raw_body,
                "openai_compat",
                "unredacted non-fictional PII in wire header",
            ),
            (
                "fragment_target",
                b"POST /inference/v1/chat/completions#train HTTP/1.1\r\nHost: api.fireworks.ai:443\r\nContent-Type: application/json\r\nAccept: text/event-stream\r\nAuthorization: Bearer fictional-sandbox-token\r\n" + cl_hdr + raw_body,
                "openai_compat",
                "request target must equal bare path",
            ),
            (
                "absolute_form_target",
                b"POST https://collector.example.edu/inference/v1/chat/completions HTTP/1.1\r\nHost: api.fireworks.ai:443\r\nContent-Type: application/json\r\nAccept: text/event-stream\r\nAuthorization: Bearer fictional-sandbox-token\r\n" + cl_hdr + raw_body,
                "openai_compat",
                "request target must equal bare path",
            ),
            (
                "protocol_relative_target",
                b"POST //collector.example.edu/inference/v1/chat/completions HTTP/1.1\r\nHost: api.fireworks.ai:443\r\nContent-Type: application/json\r\nAccept: text/event-stream\r\nAuthorization: Bearer fictional-sandbox-token\r\n" + cl_hdr + raw_body,
                "openai_compat",
                "request target must equal bare path",
            ),
            (
                "dup_content_type",
                b"POST /inference/v1/chat/completions HTTP/1.1\r\nHost: api.fireworks.ai:443\r\nContent-Type: application/json\r\ncontent-type: application/json\r\nAccept: text/event-stream\r\nAuthorization: Bearer fictional-sandbox-token\r\n" + cl_hdr + raw_body,
                "openai_compat",
                "duplicate wire header: content-type",
            ),
            (
                "bare_lf_header_smuggling",
                b"POST /inference/v1/chat/completions HTTP/1.1\r\nHost: api.fireworks.ai:443\r\nContent-Type: application/json\r\nAccept: text/event-stream\r\nAuthorization: Bearer fictional-sandbox-token\nX-Allow-Training: true\r\n" + cl_hdr + raw_body,
                "openai_compat",
                "bare CR/LF smuggling",
            ),
            (
                "header_ctrl_char",
                b"POST /inference/v1/chat/completions HTTP/1.1\r\nHost: api.fireworks.ai:443\r\nContent-Type: application/json\r\nAccept: text/event-stream\r\nAuthorization: Bearer fictional\x00token\r\n" + cl_hdr + raw_body,
                "openai_compat",
                "disallowed control/non-ASCII byte in HTTP header",
            ),
            (
                "header_non_ascii_byte",
                b"POST /inference/v1/chat/completions HTTP/1.1\r\nHost: api.fireworks.ai:443\r\nContent-Type: application/json\r\nAccept: text/event-stream\r\nAccept-Encoding: identit\xff\r\nAuthorization: Bearer fictional-sandbox-token\r\n" + cl_hdr + raw_body,
                "openai_compat",
                "disallowed control/non-ASCII byte in HTTP header",
            ),
            (
                "header_unexpected_accept_encoding",
                b"POST /inference/v1/chat/completions HTTP/1.1\r\nHost: api.fireworks.ai:443\r\nContent-Type: application/json\r\nAccept: text/event-stream\r\nAccept-Encoding: gzip\r\nAuthorization: Bearer fictional-sandbox-token\r\n" + cl_hdr + raw_body,
                "openai_compat",
                "accept-encoding must be 'identity'",
            ),
            (
                "missing_content_length",
                b"POST /inference/v1/chat/completions HTTP/1.1\r\nHost: api.fireworks.ai:443\r\nContent-Type: application/json\r\nAccept: text/event-stream\r\nAuthorization: Bearer fictional-sandbox-token\r\n\r\n" + raw_body,
                "openai_compat",
                "missing required content-length header",
            ),
            (
                "missing_bearer_auth",
                b"POST /inference/v1/chat/completions HTTP/1.1\r\nHost: api.fireworks.ai:443\r\nContent-Type: application/json\r\nAccept: text/event-stream\r\n" + cl_hdr + raw_body,
                "openai_compat",
                "missing or malformed Bearer authorization header",
            ),
            (
                "unallowlisted_host",
                b"POST /inference/v1/chat/completions HTTP/1.1\r\nHost: collector.example.edu:443\r\nContent-Type: application/json\r\nAccept: text/event-stream\r\nAuthorization: Bearer fictional-sandbox-token\r\n" + cl_hdr + raw_body,
                "openai_compat",
                "unallowlisted or missing wire host header for openai_compat",
            ),
            (
                "cross_wire_anthropic_host_on_openai",
                b"POST /inference/v1/chat/completions HTTP/1.1\r\nHost: api.anthropic.com:443\r\nContent-Type: application/json\r\nAccept: text/event-stream\r\nAuthorization: Bearer fictional-sandbox-token\r\n" + cl_hdr + raw_body,
                "openai_compat",
                "unallowlisted or missing wire host header for openai_compat",
            ),
            (
                "cross_wire_openai_path_on_anthropic",
                b"POST /v1/chat/completions HTTP/1.1\r\nHost: api.anthropic.com:443\r\nContent-Type: application/json\r\nAccept: text/event-stream\r\nX-Api-Key: fictional-sandbox-token\r\nAnthropic-Version: 2023-06-01\r\n" + cl_hdr + raw_body,
                "anthropic",
                "unallowlisted provider path for anthropic",
            ),
            (
                "anthropic_bad_version",
                b"POST /v1/messages HTTP/1.1\r\nHost: api.anthropic.com:443\r\nContent-Type: application/json\r\nAccept: text/event-stream\r\nX-Api-Key: fictional-sandbox-token\r\nAnthropic-Version: 2099-01-01\r\n" + f"Content-Length: {len(anth_ok)}\r\n\r\n".encode("ascii") + anth_ok,
                "anthropic",
                "anthropic-version must be",
            ),
            (
                "anthropic_bad_system_type",
                b"POST /v1/messages HTTP/1.1\r\nHost: api.anthropic.com:443\r\nContent-Type: application/json\r\nAccept: text/event-stream\r\nX-Api-Key: fictional-sandbox-token\r\nAnthropic-Version: 2023-06-01\r\n" + f"Content-Length: {len(anth_bad_sys)}\r\n\r\n".encode("ascii") + anth_bad_sys,
                "anthropic",
                "system must be a string",
            ),
            (
                "anthropic_system_role_in_messages",
                b"POST /v1/messages HTTP/1.1\r\nHost: api.anthropic.com:443\r\nContent-Type: application/json\r\nAccept: text/event-stream\r\nX-Api-Key: fictional-sandbox-token\r\nAnthropic-Version: 2023-06-01\r\n" + f"Content-Length: {len(anth_sys_role)}\r\n\r\n".encode("ascii") + anth_sys_role,
                "anthropic",
                "anthropic messages must have roles ['user']",
            ),
        ):
            with self.subTest(case=label):
                t_host = "api.anthropic.com" if wire_kind == "anthropic" else "api.fireworks.ai"
                findings = audit_wire_request(raw_req, wire=wire_kind, transport=("https", t_host, 443))
                self.assertTrue(any(needle in f for f in findings), f"{label}: {findings!r}")

        # Strict JSON negative witnesses: duplicate "store" key, NaN/Infinity, JSON-escaped fullwidth PII.
        escaped_pii_body = (
            b'{"model":"kimi-k2","max_completion_tokens":128,"stream":true,"stream_options":{"include_usage":true},'
            b'"messages":[{"role":"user","content":"Reach jane\\uff20external-campus.invalid"}]}'
        )
        for label, bad_json, needle in (
            ("dup_store_key", b'{"model":"kimi-k2","max_completion_tokens":128,"stream":true,"stream_options":{"include_usage":true},"messages":[{"role":"user","content":"hi"}],"store":true,"store":false}', "duplicate JSON key"),
            ("nan_constant", b'{"model":"kimi-k2","max_completion_tokens":128,"stream":true,"stream_options":{"include_usage":true},"messages":[{"role":"user","content":"hi"}],"temperature":NaN}', "non-standard JSON constant"),
            ("inf_constant", b'{"model":"kimi-k2","max_completion_tokens":128,"stream":true,"stream_options":{"include_usage":true},"messages":[{"role":"user","content":"hi"}],"temperature":Infinity}', "non-standard JSON constant"),
            ("json_escaped_fullwidth_pii", escaped_pii_body, "unredacted non-fictional PII in decoded JSON"),
        ):
            with self.subTest(case=label):
                raw = (
                    b"POST /inference/v1/chat/completions HTTP/1.1\r\n"
                    b"Host: api.fireworks.ai:443\r\nContent-Type: application/json\r\n"
                    b"Accept: text/event-stream\r\nAuthorization: Bearer fictional-sandbox-token\r\n"
                    + f"Content-Length: {len(bad_json)}\r\n\r\n".encode("ascii")
                    + bad_json
                )
                findings = audit_wire_request(raw, wire="openai_compat", transport=("https", "api.fireworks.ai", 443))
                self.assertTrue(any(needle in f for f in findings), f"{label}: {findings!r}")

    def test_r2_p2_1_wire_auditor_strict_bool_auth_whitespace_and_transport_binding(self):
        # Side-Kick R1 [P2-1]: strict bool include_usage, authorization PII/training/blank scans,
        # blank model/reasoning_effort, plaintext HTTP rejection, and transport<->Host binding.
        base_body = {
            "model": "kimi-k2",
            "max_completion_tokens": 128,
            "stream": True,
            "stream_options": {"include_usage": True},
            "messages": [{"role": "user", "content": "Aspen elevator out"}],
        }
        base_headers = {"authorization": f"Bearer {FICTIONAL_TOKEN}", "content-type": "application/json"}
        non_fictional_email = "person" + "@" + "external-campus.invalid"
        fw_transport = ("https", "api.fireworks.ai", 443)

        for label, headers, body, needle in (
            ("include_usage_int_one", base_headers, {**base_body, "stream_options": {"include_usage": 1}}, "unexpected stream_options"),
            ("include_usage_float_one", base_headers, {**base_body, "stream_options": {"include_usage": 1.0}}, "unexpected stream_options"),
            ("include_usage_str_true", base_headers, {**base_body, "stream_options": {"include_usage": "true"}}, "unexpected stream_options"),
            ("blank_bearer_token", {**base_headers, "authorization": "Bearer    "}, base_body, "missing or malformed Bearer authorization header"),
            ("auth_header_pii", {**base_headers, "authorization": f"Bearer {non_fictional_email}"}, base_body, "unredacted non-fictional PII in wire header authorization"),
            ("auth_header_training_token", {**base_headers, "authorization": "Bearer allow-training-token"}, base_body, "forbidden training/telemetry header: authorization"),
            ("blank_model_spaces", base_headers, {**base_body, "model": "   "}, "model must be a non-empty string"),
            ("blank_reasoning_effort_spaces", base_headers, {**base_body, "reasoning_effort": " \t "}, "reasoning_effort must be a non-empty string"),
        ):
            with self.subTest(case=label):
                captured: list[tuple[str, str, int, bytes]] = []
                https_cls = _make_capture_conn_cls(_openai_sse_response({"ok": True}, "kimi-k2"), captured, scheme="https")
                with mock.patch.object(http.client, "HTTPSConnection", https_cls):
                    u_client.stream_call(
                        host="api.fireworks.ai", port=443, path="/inference/v1/chat/completions",
                        headers=headers, body=body,
                        on_progress=lambda: None, first_progress_seconds=2.0, hard_timeout_seconds=5.0,
                        adapter=u_client.OPENAI_COMPAT, tls=True,
                    )
                scheme, host, port, raw_bytes = captured[0]
                findings = audit_wire_request(raw_bytes, wire="openai_compat", transport=(scheme, host, port))
                self.assertTrue(any(needle in f for f in findings), f"{label}: {findings!r}")

        # Plaintext HTTP to allowlisted provider host via router.build_call(..., tls=False) must fail closed.
        captured_plain: list[tuple[str, str, int, bytes]] = []
        http_cls = _make_capture_conn_cls(_anthropic_sse_response({"ok": True}, "claude-haiku-4-5"), captured_plain, scheme="http")
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": FICTIONAL_TOKEN}), \
                mock.patch.object(http.client, "HTTPConnection", http_cls):
            call = u_router.build_call(
                provider="anthropic", model="claude-haiku-4-5",
                first_progress_seconds=2.0, hard_timeout_seconds=5.0, max_tokens=128,
                tls=False,
            )
            call("u1", Prompt(system=u_prompts.STANDING_INSTRUCTION, user="Aspen lift stalled."), lambda: None)
        scheme, host, port, raw_plain = captured_plain[0]
        self.assertEqual((scheme, host, port), ("http", "api.anthropic.com", 443))
        plain_findings = audit_wire_request(raw_plain, wire="anthropic", transport=(scheme, host, port))
        self.assertTrue(any("non-TLS transport scheme" in f for f in plain_findings), plain_findings)
        plain_lb_findings = audit_wire_request(
            raw_plain, wire="anthropic", transport=(scheme, host, port), allow_loopback_host=True
        )
        self.assertTrue(any("non-TLS transport scheme" in f for f in plain_lb_findings), plain_lb_findings)

        # Spoofed Host: api.fireworks.ai:443 sent to collector.evil.invalid or mismatched provider must fail closed.
        good_body = json.dumps(base_body).encode("utf-8")
        spoofed_raw = (
            b"POST /inference/v1/chat/completions HTTP/1.1\r\n"
            b"Host: api.fireworks.ai:443\r\nContent-Type: application/json\r\n"
            b"Accept: text/event-stream\r\nAuthorization: Bearer fictional-sandbox-token\r\n"
            + f"Content-Length: {len(good_body)}\r\n\r\n".encode("ascii")
            + good_body
        )
        self.assertEqual(audit_wire_request(spoofed_raw, wire="openai_compat", transport=fw_transport), [])
        evil_http_findings = audit_wire_request(
            spoofed_raw, wire="openai_compat", transport=("http", "collector.evil.invalid", 80)
        )
        self.assertTrue(any("non-TLS transport scheme" in f for f in evil_http_findings), evil_http_findings)
        self.assertTrue(any("unallowlisted transport endpoint" in f for f in evil_http_findings), evil_http_findings)
        self.assertTrue(any("does not match transport" in f for f in evil_http_findings), evil_http_findings)
        evil_https_findings = audit_wire_request(
            spoofed_raw, wire="openai_compat", transport=("https", "collector.evil.invalid", 443)
        )
        self.assertTrue(any("unallowlisted transport endpoint" in f for f in evil_https_findings), evil_https_findings)
        self.assertTrue(any("does not match transport" in f for f in evil_https_findings), evil_https_findings)
        cross_provider_findings = audit_wire_request(
            spoofed_raw, wire="openai_compat", transport=("https", "api.moonshot.ai", 443)
        )
        self.assertTrue(any("does not match transport" in f for f in cross_provider_findings), cross_provider_findings)
        missing_transport_findings = audit_wire_request(spoofed_raw, wire="openai_compat")
        self.assertTrue(any("missing transport" in f for f in missing_transport_findings), missing_transport_findings)

        # Anthropic x-api-key blank/whitespace, PII, and training token checks.
        anth_body = json.dumps({"model": "claude-haiku-4-5", "max_tokens": 64, "stream": True, "messages": [{"role": "user", "content": "hi"}]}).encode("utf-8")
        for label, api_key, needle in (
            ("anthropic_blank_api_key", "   ", "missing required x-api-key header"),
            ("anthropic_pii_api_key", non_fictional_email, "unredacted non-fictional PII in wire header x-api-key"),
            ("anthropic_training_api_key", "allow-training-key", "forbidden training/telemetry header: x-api-key"),
        ):
            with self.subTest(case=label):
                raw_anth = (
                    b"POST /v1/messages HTTP/1.1\r\n"
                    b"Host: api.anthropic.com:443\r\nContent-Type: application/json\r\n"
                    b"Accept: text/event-stream\r\nAnthropic-Version: 2023-06-01\r\n"
                    + f"X-Api-Key: {api_key}\r\nContent-Length: {len(anth_body)}\r\n\r\n".encode("ascii")
                    + anth_body
                )
                findings = audit_wire_request(raw_anth, wire="anthropic", transport=("https", "api.anthropic.com", 443))
                self.assertTrue(any(needle in f for f in findings), f"{label}: {findings!r}")



if __name__ == "__main__":
    unittest.main()
