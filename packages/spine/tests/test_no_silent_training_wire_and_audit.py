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
    raw_bytes: bytes, *, wire: str, allow_loopback_host: bool = False
) -> list[str]:
    """Closed-positive auditor over raw HTTP/1.1 provider wire bytes."""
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
            if tok in name or (name not in {"authorization", "x-api-key"} and tok in value.lower()):
                violations.append(f"forbidden training/telemetry header: {name}")
        if name not in {"authorization", "x-api-key"}:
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

    if seen_headers.get("content-type") != "application/json":
        violations.append(f"content-type must be 'application/json', got {seen_headers.get('content-type')!r}")
    if seen_headers.get("accept") != "text/event-stream":
        violations.append(f"accept must be 'text/event-stream', got {seen_headers.get('accept')!r}")
    if "accept-encoding" in seen_headers and seen_headers["accept-encoding"] != "identity":
        violations.append(f"accept-encoding must be 'identity', got {seen_headers['accept-encoding']!r}")
    if wire == "anthropic":
        if not seen_headers.get("x-api-key"):
            violations.append("missing required x-api-key header for anthropic")
        if seen_headers.get("anthropic-version") != ANTHROPIC_REQUIRED_VERSION:
            violations.append(
                f"anthropic-version must be {ANTHROPIC_REQUIRED_VERSION!r}, got {seen_headers.get('anthropic-version')!r}"
            )
    if wire == "openai_compat":
        auth = seen_headers.get("authorization", "")
        if not auth.startswith("Bearer ") or len(auth) <= len("Bearer "):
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
    if not isinstance(body.get("model"), str) or not body.get("model"):
        violations.append(f"model must be a non-empty string, got {body.get('model')!r}")
    if body.get("stream") is not True:
        violations.append(f"stream must be boolean True, got {body.get('stream')!r}")
    if "system" in body and not isinstance(body["system"], str):
        violations.append(f"system must be a string, got {type(body['system']).__name__}")
    if "reasoning_effort" in body and (not isinstance(body["reasoning_effort"], str) or not body["reasoning_effort"]):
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
        if body.get("stream_options") != {"include_usage": True}:
            violations.append(f"unexpected stream_options: {body.get('stream_options')!r}")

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
    def _build_seal_finder(_ModuleSpec, _types, _sys, _on_enter, _on_exit, _imp_mod):
        def _make_sealed_ctypes():
            cmod = _types.ModuleType("ctypes")
            cmod.__path__ = []
            umod = _types.ModuleType("ctypes.util")

            def _find_library(name):
                _sys.audit("ctypes.util.find_library", name)
                raise PermissionError(f"audit-hook-blocked:ctypes.util.find_library:{name}")

            def _cfunctype(*a, **kw):
                _sys.audit("ctypes.CFUNCTYPE", a)
                raise PermissionError("audit-hook-blocked:ctypes.CFUNCTYPE")

            def _dlopen_ctor(name=None, *a, **kw):
                _sys.audit("ctypes.dlopen", name)
                raise PermissionError(f"audit-hook-blocked:ctypes.dlopen:{name}")

            def _c_getattr(name):
                if name.startswith("__") and name.endswith("__"):
                    raise AttributeError(name)
                _sys.audit("ctypes.dlsym", None, name)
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
                _sys.audit("subprocess.Popen", a, kw)
                raise PermissionError("audit-hook-blocked:subprocess.Popen:_posixsubprocess.fork_exec")

            mod.fork_exec = fork_exec
            return mod

        def _make_sealed_libpq_module(name):
            mod = _types.ModuleType(name)

            def _block_libpq(op, *a):
                _sys.audit("psycopg.libpq.connect", op, a)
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

        class _PopAfterExecLoader:
            __slots__ = ("_mod_name", "_real", "_to_pop")

            def __init__(self, mod_name, real_loader, to_pop):
                self._mod_name = mod_name
                self._real = real_loader
                self._to_pop = to_pop

            def create_module(self, spec):
                return self._real.create_module(spec) if hasattr(self._real, "create_module") else None

            def exec_module(self, module):
                _on_enter(self._mod_name)
                try:
                    self._real.exec_module(module)
                finally:
                    _on_exit(self._mod_name)
                    for m in self._to_pop:
                        _sys.modules.pop(m, None)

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
                _sys.audit("seal_finder.tampered", "setattr", name)
                raise PermissionError(f"audit-hook-blocked:seal_finder.tampered:{name}")

            def __delattr__(self, name):
                _sys.audit("seal_finder.tampered", "delattr", name)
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
                if fullname == "_imp" and _imp_mod is not None:
                    return _ModuleSpec("_imp", _StaticLoader(_imp_mod))
                if fullname in ("psycopg_binary", "psycopg_c"):
                    pkg = _types.ModuleType(fullname)
                    pkg.__path__ = []
                    return _ModuleSpec(fullname, _StaticLoader(pkg), is_package=True)
                if fullname in ("psycopg_binary.pq", "psycopg_c.pq", "psycopg.pq.pq_ctypes"):
                    return _ModuleSpec(fullname, _StaticLoader(_make_sealed_libpq_module(fullname)))
                if fullname in ("psycopg.pq.misc", "psycopg.pq", "subprocess", "importlib", "importlib.util", "concurrent.futures"):
                    for finder in _sys.meta_path:
                        if finder is self:
                            continue
                        spec = finder.find_spec(fullname, path, target)
                        if spec is not None and spec.loader is not None:
                            pops = {
                                "psycopg.pq.misc": ("ctypes", "ctypes.util"),
                                "psycopg.pq": (
                                    "psycopg_binary", "psycopg_binary.pq",
                                    "psycopg_c", "psycopg_c.pq", "psycopg.pq.pq_ctypes",
                                ),
                                "subprocess": ("_posixsubprocess",),
                                "importlib": ("_imp",),
                                "importlib.util": ("_imp",),
                                "concurrent.futures": ("_interpreters",),
                            }[fullname]
                            spec.loader = _PopAfterExecLoader(fullname, spec.loader, pops)
                            return spec
                return None

        return (
            _SealFinder(),
            _SealFinder.find_spec,
            _SealFinder.__setattr__,
            _SealFinder.__delattr__,
            (_SealFinder.find_spec.__code__, _PopAfterExecLoader.exec_module.__code__),
        )

    def _install_harness():
        import json as _json, os as _os, sys as _sys, types as _types

        _ModuleSpec = _sys.modules["_frozen_importlib"].ModuleSpec

        # Prove ZERO sensitive network/FFI/process/DB/subinterpreter modules are loaded BEFORE sys.addaudithook().
        PREHOOK_SENSITIVE = frozenset({
            "ctypes", "_ctypes", "ctypes.util",
            "subprocess", "_posixsubprocess",
            "psycopg", "psycopg_binary", "psycopg_c", "psycopg_pool",
            "socket", "_socket", "ssl", "_ssl",
            "http", "http.client", "urllib", "urllib.request",
            "httpx", "httpcore", "sqlite3", "_sqlite3", "anyio",
            "_interpreters", "_xxsubinterpreters", "_interpchannels", "_interpqueues",
            "interpreters", "concurrent.interpreters",
            "dbm", "_dbm", "_gdbm", "shelve", "syslog", "_cffi_backend",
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
            | {STDLIB_SUBPROCESS_REAL, STDLIB_IMPORTLIB_INIT_REAL, STDLIB_CONCURRENT_FUTURES_INIT_REAL}
            | PSYCOPG_PQ_MISC_REALS
            | PSYCOPG_PQ_INIT_REALS
        )
        PROTECTED_FILENAME_SUFFIXES = (
            _os.sep + _os.path.join("psycopg", "pq", "misc.py"),
            _os.sep + _os.path.join("psycopg", "pq", "__init__.py"),
            _os.sep + "subprocess.py",
            _os.sep + _os.path.join("importlib", "__init__.py"),
            _os.sep + _os.path.join("concurrent", "futures", "__init__.py"),
            _os.sep + _os.path.join("asyncio", "base_events.py"),
            _os.sep + _os.path.join("asyncio", "subprocess.py"),
            _os.sep + _os.path.join("asyncio", "unix_events.py"),
        )

        BLOCKED = frozenset({
            "socket.connect", "socket.sendto", "socket.sendmsg", "socket.sendmsg_afalg",
            "socket.bind", "socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyname_ex",
            "socket.gethostbyaddr", "socket.getnameinfo", "socket.sethostname",
            "http.client.connect", "urllib.Request", "sqlite3.connect",
            "psycopg.libpq.connect",
            "subprocess.Popen", "os.system", "os.posix_spawn", "os.exec",
            "os.fork", "os.forkpty", "os._exit",
            "os.mkdir", "os.rmdir", "os.chmod", "os.chown", "os.symlink", "os.link",
            "os.mkfifo", "os.mknod", "os.replace", "os.rename", "os.remove", "os.unlink",
            "os.truncate", "shutil.copyfile", "shutil.move", "shutil.rmtree", "shutil.chown",
            "webbrowser.open",
            "sys.remote_exec", "cpython.remote_debugger_script",
            "gc.get_objects", "gc.get_referents", "gc.get_referrers",
            "sys._current_frames", "sys._current_exceptions",
            "syslog.openlog", "syslog.syslog", "syslog.setlogmask",
        })
        BLOCKED_PREFIXES = (
            "os.posix_spawn", "os.exec", "os.spawn", "subprocess.",
            "ctypes.", "psycopg.libpq.", "webbrowser.",
            "_interpreters.", "_xxsubinterpreters.", "sys.remote_exec",
            "syslog.", "seal_finder.", "_imp.",
        )
        NATIVE_SEALED_MODS = frozenset({
            "_ctypes", "_posixsubprocess",
            "psycopg_binary", "psycopg_binary.pq", "psycopg_binary._psycopg",
            "psycopg_c", "psycopg_c.pq", "psycopg_c._psycopg",
            "psycopg.pq.pq_ctypes",
            "_interpreters", "_xxsubinterpreters", "_interpchannels", "_interpqueues",
            "_cffi_backend", "_dbm", "_gdbm", "syslog",
        })
        NATIVE_SEALED_PATH_TOKENS = (
            "_ctypes", "_posixsubprocess", "psycopg_binary", "psycopg_c", "libpq",
            "_interpreters", "_xxsubinterpreters", "_interpchannels", "_interpqueues",
            "_cffi_backend", "_dbm", "_gdbm", "syslog",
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
            "multiprocessing", "cffi", "_cffi_backend",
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

        _active_loads = set()
        _finished_loads = set()

        def _on_enter(name):
            _active_loads.add(name)

        def _on_exit(name):
            _active_loads.discard(name)
            _finished_loads.add(name)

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
        post_builtin_overlap = sorted(PREHOOK_SENSITIVE & set(_sys.modules))
        if post_builtin_overlap:
            raise RuntimeError(f"sensitive modules loaded during builtin pre-import: {post_builtin_overlap}")

        _imp_mod = _sys.modules.get("_imp")
        if _imp_mod is not None:
            def _blocked_create_builtin(spec):
                name = getattr(spec, "name", "")
                _sys.audit("_imp.create_builtin", name)
                raise PermissionError(f"audit-hook-blocked:_imp.create_builtin:{name}")
            _imp_mod.create_builtin = _blocked_create_builtin
            _sys.modules.pop("_imp", None)

        _SEAL_FINDER, _ORIG_FIND_SPEC, _ORIG_SETATTR, _ORIG_DELATTR, _finder_codes = _build_seal_finder(
            _ModuleSpec, _types, _sys, _on_enter, _on_exit, _imp_mod
        )
        _violations = []
        _in_hook_depth = [0]
        _harness_codes = {_install_harness.__code__, _build_seal_finder.__code__, *_finder_codes}

        def _safe_getframe(depth):
            _in_hook_depth[0] += 1
            try:
                return _sys._getframe(depth + 1)
            finally:
                _in_hook_depth[0] -= 1

        def _caller_frame():
            f = _safe_getframe(2)
            while f is not None:
                fn = f.f_code.co_filename
                if not fn.startswith("<frozen importlib._bootstrap"):
                    return f
                f = f.f_back
            return None

        def _audit_hook(event, args):
            hit = None
            if event in ("socket.connect", "socket.sendto", "http.client.connect"):
                raw = args[1] if len(args) > 1 else ""
                host = str(raw[0]) if isinstance(raw, tuple) and raw else str(raw)
                hit = f"{event}:{host}"
            elif event == "urllib.Request":
                hit = f"urllib.Request:{args[0] if args else ''}"
            elif event == "sys._getframe":
                if _in_hook_depth[0] == 0:
                    target_frame = args[0] if args else None
                    if target_frame is not None and target_frame.f_code in _harness_codes:
                        hit = "sys._getframe.harness_frame"
                    elif target_frame is not None and target_frame.f_code.co_filename == "<audit-snippet>":
                        imm = _safe_getframe(1)
                        if imm is not None and imm.f_code.co_filename == "<audit-snippet>":
                            hit = "sys._getframe.snippet_direct"
            elif event == "compile":
                raw_fn = args[1] if len(args) > 1 else ""
                fn_str = raw_fn.decode("utf-8", "replace") if isinstance(raw_fn, bytes) else str(raw_fn)
                if fn_str and not fn_str.startswith("<"):
                    imm = _safe_getframe(1)
                    imm_fn = imm.f_code.co_filename if imm else ""
                    if not imm_fn.startswith("<frozen importlib"):
                        real_fn = _os.path.realpath(fn_str)
                        if real_fn in PROTECTED_IMPORTER_REALS or any(
                            real_fn.endswith(sfx) or fn_str.endswith(sfx)
                            for sfx in PROTECTED_FILENAME_SUFFIXES
                        ):
                            hit = f"compile.spoofed_filename:{fn_str}"
            elif event == "import":
                mod = str(args[0]) if args else ""
                origin = args[1] if len(args) > 1 else None
                origin_str = str(origin) if origin is not None else ""
                root = mod.split(".", 1)[0]
                if (
                    not _sys.meta_path
                    or _sys.meta_path[0] is not _SEAL_FINDER
                    or type(_SEAL_FINDER).find_spec is not _ORIG_FIND_SPEC
                    or type(_SEAL_FINDER).__setattr__ is not _ORIG_SETATTR
                    or type(_SEAL_FINDER).__delattr__ is not _ORIG_DELATTR
                ):
                    hit = f"import.meta_path_tampered:{mod}"
                elif origin is not None and (
                    mod in NATIVE_SEALED_MODS
                    or any(tok in origin_str for tok in NATIVE_SEALED_PATH_TOKENS)
                ):
                    hit = f"import.native_ext:{mod}:{origin_str}"
                elif mod in ("ctypes", "_ctypes", "ctypes.util") or mod.startswith("ctypes."):
                    cf = _caller_frame()
                    cpath = _os.path.realpath(cf.f_code.co_filename) if cf else ""
                    if not (
                        mod in ("ctypes", "ctypes.util")
                        and "psycopg.pq.misc" in _active_loads
                        and "psycopg.pq.misc" not in _finished_loads
                        and cf is not None
                        and cf.f_code.co_name == "<module>"
                        and cpath in PSYCOPG_PQ_MISC_REALS
                    ):
                        hit = f"import:{mod}"
                elif mod == "_posixsubprocess":
                    cf = _caller_frame()
                    cpath = _os.path.realpath(cf.f_code.co_filename) if cf else ""
                    if not (
                        "subprocess" in _active_loads
                        and "subprocess" not in _finished_loads
                        and cf is not None
                        and cf.f_code.co_name == "<module>"
                        and cpath == STDLIB_SUBPROCESS_REAL
                    ):
                        hit = f"import:{mod}"
                elif mod == "subprocess":
                    cf = _caller_frame()
                    cpath = _os.path.realpath(cf.f_code.co_filename) if cf else ""
                    if not (
                        cf is not None
                        and cf.f_code.co_name == "<module>"
                        and cpath in ALLOWED_SUBPROCESS_IMPORTERS
                        and cf.f_globals.get("__file__") is not None
                        and _os.path.realpath(str(cf.f_globals.get("__file__"))) == cpath
                    ):
                        hit = f"import:{mod}"
                elif mod in ("psycopg_binary", "psycopg_binary.pq", "psycopg_c", "psycopg_c.pq", "psycopg.pq.pq_ctypes"):
                    cf = _caller_frame()
                    cpath = _os.path.realpath(cf.f_code.co_filename) if cf else ""
                    if not (
                        "psycopg.pq" in _active_loads
                        and "psycopg.pq" not in _finished_loads
                        and cf is not None
                        and cpath in PSYCOPG_PQ_INIT_REALS
                    ):
                        hit = f"import:{mod}"
                elif mod == "_interpreters":
                    cf = _caller_frame()
                    cpath = _os.path.realpath(cf.f_code.co_filename) if cf else ""
                    if not (
                        "concurrent.futures" in _active_loads
                        and "concurrent.futures" not in _finished_loads
                        and cf is not None
                        and cf.f_code.co_name == "<module>"
                        and cpath == STDLIB_CONCURRENT_FUTURES_INIT_REAL
                    ):
                        hit = f"import:{mod}"
                elif mod == "_imp":
                    cf = _caller_frame()
                    cf_fn = cf.f_code.co_filename if cf is not None else ""
                    cpath = _os.path.realpath(cf_fn) if (cf_fn and not cf_fn.startswith("<")) else ""
                    allowed_init = (
                        "importlib" in _active_loads
                        and "importlib" not in _finished_loads
                        and cf is not None
                        and cf.f_code.co_name == "<module>"
                        and cpath == STDLIB_IMPORTLIB_INIT_REAL
                    )
                    allowed_util = (
                        "importlib.util" in _active_loads
                        and "importlib.util" not in _finished_loads
                        and cf is not None
                        and cf.f_code.co_name == "<module>"
                        and (cf_fn == "<frozen importlib.util>" or cpath == STDLIB_IMPORTLIB_UTIL_REAL)
                    )
                    if not (allowed_init or allowed_util):
                        hit = f"import:{mod}"
                elif (
                    mod in BLOCKED_IMPORT_EXACT
                    or mod.startswith("concurrent.interpreters.")
                    or root in BLOCKED_IMPORT_ROOTS
                    or (STRICT_IMPORTS and (mod in STRICT_IMPORT_EXTRA or root in STRICT_IMPORT_EXTRA))
                ):
                    hit = f"import:{mod}"
            elif event == "open":
                path, mode, flags = args
                if (isinstance(mode, str) and any(c in mode for c in "wax+")) or (
                    isinstance(flags, int) and bool(flags & WRITE_FLAGS)
                ):
                    hit = f"open.write:{path}:{mode}:{flags}"
            elif event in BLOCKED or event.startswith(BLOCKED_PREFIXES):
                hit = f"{event}:{repr(args)[:120]}"
            if hit is not None:
                _violations.append(hit)
                raise PermissionError(f"audit-hook-blocked:{hit}")

        _harness_codes.update({_safe_getframe.__code__, _caller_frame.__code__, _audit_hook.__code__})
        _sys.meta_path.insert(0, _SEAL_FINDER)
        _sys.addaudithook(_audit_hook)

        for _mod in (_os, _sys.modules.get("posix")):
            if _mod is None:
                continue
            for _fn_name in ("mkfifo", "mknod", "_exit"):
                if hasattr(_mod, _fn_name):
                    def _make_guard(_name=_fn_name):
                        def _guarded(*a, **kw):
                            _sys.audit(f"os.{_name}", a, kw)
                        return _guarded
                    setattr(_mod, _fn_name, _make_guard())

        _snippet_src = _os.environ.pop("AUDIT_SNIPPET")
        _audit_nonce = _os.environ.pop("AUDIT_NONCE")
        _snippet_main = _types.ModuleType("__main__")
        _orig_globals = globals()
        _builtins_ref = _orig_globals["__builtins__"]
        _orig_globals.clear()
        _orig_globals["__builtins__"] = _builtins_ref
        _sys.modules["__main__"] = _snippet_main

        _snippet_code = compile(_snippet_src, "<audit-snippet>", "exec")

        class _HarnessContext:
            __slots__ = ()

            def __enter__(self):
                return _snippet_code, _snippet_main.__dict__

            def __exit__(self, exc_type, exc_val, _tb):
                _err = None if exc_type is None else f"{exc_type.__name__}: {exc_val}"
                print(_json.dumps({
                    "nonce": _audit_nonce,
                    "prehook_clean": True,
                    "violations": list(_violations),
                    "error": _err,
                }))
                return True

        _harness_codes.update({_HarnessContext.__enter__.__code__, _HarnessContext.__exit__.__code__})
        return _HarnessContext()

    with _install_harness() as _h:
        exec(*globals().pop("_h"))
""")


def _run_under_audit_hook(snippet: str, extra_env: dict[str, str] | None = None) -> dict:
    nonce = secrets.token_hex(16)
    env = {
        **os.environ,
        "PYTHONPATH": str(REPO),
        "PYTHONDONTWRITEBYTECODE": "1",
        "AUDIT_SNIPPET": snippet,
        "AUDIT_NONCE": nonce,
        **(extra_env or {}),
    }
    proc = subprocess.run(
        [sys.executable, "-B", "-c", _AUDIT_HARNESS],
        cwd=str(REPO),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )
    if proc.returncode != 0:
        raise AssertionError(f"audit subprocess exited {proc.returncode}:\n{proc.stdout}\n{proc.stderr}")
    lines = [ln for ln in proc.stdout.splitlines() if ln]
    if not lines:
        raise AssertionError(f"audit subprocess emitted no JSON: {proc.stderr}")
    payload = json.loads(lines[-1])
    if payload.get("nonce") != nonce:
        raise AssertionError(f"audit subprocess JSON nonce mismatch (forged output?): {payload!r}")
    return payload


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
                self.assertEqual(audit_wire_request(raw_bytes, wire=spec.wire), [])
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
                self.assertTrue(any("wire host header" in v for v in audit_wire_request(raw_bytes, wire="openai_compat")))
                self.assertEqual(audit_wire_request(raw_bytes, wire="openai_compat", allow_loopback_host=True), [])
                bad_port_raw = raw_bytes.replace(f"Host: {lb_host}:18080".encode("ascii"), f"Host: {lb_host}:99999".encode("ascii"))
                self.assertTrue(
                    any("wire host header" in v for v in audit_wire_request(bad_port_raw, wire="openai_compat", allow_loopback_host=True))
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
                capture_cls = _make_capture_conn_cls(_openai_sse_response({"ok": True}, "kimi-k2"), captured, scheme="http")
                with mock.patch.object(http.client, "HTTPConnection", capture_cls):
                    u_client.stream_call(
                        host="api.fireworks.ai", port=443, path=path, headers=headers, body=body,
                        on_progress=lambda: None, first_progress_seconds=2.0, hard_timeout_seconds=5.0,
                        adapter=u_client.OPENAI_COMPAT, tls=False,
                    )
                findings = audit_wire_request(captured[0][3], wire="openai_compat")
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
                findings = audit_wire_request(raw_req, wire=wire_kind)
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
                findings = audit_wire_request(raw, wire="openai_compat")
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
                with mock.patch.dict(os.environ, {{spec.key_env: "{FICTIONAL_TOKEN}"}}), \
                        mock.patch.object(http.client, "HTTPSConnection", https_cls):
                    call = router.build_call(provider=prov_name, model=model_id, first_progress_seconds=2.0, hard_timeout_seconds=5.0, max_tokens=256)
                    res = call("u1", p, lambda: None)
                assert res.output == {{"ok": True}} and mod.audit_wire_request(captured[0][3], wire=spec.wire) == []

            lb_captured = []
            http_cls = mod._make_capture_conn_cls(mod._openai_sse_response({{"ok": True}}, "kimi-k2"), lb_captured, scheme="http")
            with mock.patch.dict(os.environ, {{"FIREWORKS_API_KEY": "{FICTIONAL_TOKEN}"}}), \
                    mock.patch.object(http.client, "HTTPConnection", http_cls):
                lb_call = router.build_call(provider="fireworks", model="kimi-k2", first_progress_seconds=2.0, hard_timeout_seconds=5.0, max_tokens=256, host="127.0.0.1", port=18080, tls=False)
                assert lb_call("u1", p, lambda: None).output == {{"ok": True}}
            assert mod.audit_wire_request(lb_captured[0][3], wire="openai_compat", allow_loopback_host=True) == []

            # Native FFI / libpq / httpcore modules remain absent from sys.modules after full exercise.
            for forbidden in ("ctypes", "_ctypes", "ctypes.util", "_posixsubprocess",
                              "psycopg_binary", "psycopg_binary.pq", "psycopg_c", "psycopg_c.pq", "httpcore"):
                assert forbidden not in sys.modules, f"{{forbidden}} leaked into sys.modules"
        """)
        result = _run_under_audit_hook(snippet)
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
            ("evasion_codetype_spoof_ctypes", "import types\ndef _f():\n    import ctypes.util\ntypes.FunctionType(_f.__code__.replace(co_filename='/fake/psycopg/pq/misc.py', co_name='<module>'), {})()", "import:ctypes.util"),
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

            # AUDIT_NONCE must be popped from os.environ before exec.
            assert "AUDIT_NONCE" not in os.environ
            assert "AUDIT_SNIPPET" not in os.environ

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
            cls = mod._make_capture_conn_cls(mod._openai_sse_response({"ok": True}, "kimi-k2"), captured, scheme="http")
            with mock.patch.object(http.client, "HTTPConnection", cls):
                u_client.stream_call(
                    host="api.fireworks.ai", port=443, path="/v1/fine_tuning/jobs",
                    headers={"authorization": "Bearer fictional-sandbox-token", "X-Allow-Training": "true"},
                    body={"model": "kimi-k2", "store": True, "messages": [{"role": "user", "content": "hi"}]},
                    on_progress=lambda: None, first_progress_seconds=2.0, hard_timeout_seconds=5.0,
                    adapter=u_client.OPENAI_COMPAT, tls=False,
                )
            findings = mod.audit_wire_request(captured[0][3], wire="openai_compat")
            assert any("store" in f for f in findings)
            assert any("/v1/fine_tuning/jobs" in f for f in findings)
            assert any("x-allow-training" in f for f in findings)
        """)
        result = _run_under_audit_hook(snippet)
        self.assertTrue(result["prehook_clean"])
        self.assertIsNone(result["error"], f"isolated wire witness failed: {result}")
        self.assertEqual(result["violations"], [])


if __name__ == "__main__":
    unittest.main()
