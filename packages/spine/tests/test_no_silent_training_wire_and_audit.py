"""Guard for 3_Engineering.md §7 ("Person-data never trains a shared model silently").

Three closed-positive layers (zero product edits, zero socket binds, fictional data only):
1. Live Wire-Level Provider Payload & Redaction Contract: drives `router.build_call`,
   `provider`, `client.stream_call`, `prompts`, and `pipeline._round_prompts` through
   an in-process `http.client` wire-capture transport (zero mocks on JSON serialization).
   Shipped `make_openai_compat_call` sends its minimal 5/6-key body with `store` omitted
   and `router.PROVIDERS` holds no OpenAI host (`anthropic`, `moonshot`, `fireworks`);
   any payload setting `store` to anything other than boolean `False` fails closed.
2. CPython `sys.addaudithook` Live Hermeticity Proof (Subprocess-Isolated): runs a
   blocking `sys.addaudithook` over `packages.spine.understand.*`, `app.app`, and all
   non-test `evals/` modules, plus isolated negative witnesses.
3. Closed-Positive Outbound Surface, Dependency Lock, Schema, & Route Inventory:
   AST-pins outbound importers/dynamic imports, audits `pyproject.toml` +
   `road/requirements.txt`, `db/migrations/*.sql`, and all routes on `app.app`.
"""
from __future__ import annotations

import ast, datetime, http.client, io, json, os, pathlib, re, subprocess, sys
import tempfile, textwrap, tomllib, unittest
from unittest import mock
from urllib.parse import urlsplit

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from packages.spine import pii  # noqa: E402
from packages.spine.api.app import app as spine_app  # noqa: E402
from packages.spine.understand import (  # noqa: E402
    client as u_client, contracts as u_contracts, pipeline as u_pipeline,
    prompts as u_prompts, router as u_router,
)
from packages.spine.understand.runs import Prompt  # noqa: E402

FICTIONAL_EMAIL, FICTIONAL_PHONE, FICTIONAL_TOKEN = (
    "alice@example.edu", "+12015550142", "fictional-sandbox-token",
)

# ── Layer 1: Closed-positive wire-level capture & auditor ─────────────────────

ALLOWED_PROVIDER_SPECS = {
    "anthropic": ("api.anthropic.com", 443, "/v1/messages", "anthropic", "ANTHROPIC_API_KEY"),
    "moonshot": ("api.moonshot.ai", 443, "/v1/chat/completions", "openai_compat", "MOONSHOT_API_KEY"),
    "fireworks": ("api.fireworks.ai", 443, "/inference/v1/chat/completions", "openai_compat", "FIREWORKS_API_KEY"),
}
ALLOWED_PROVIDER_PATHS = frozenset({"/v1/messages", "/v1/chat/completions", "/inference/v1/chat/completions"})
FORBIDDEN_PATH_FRAGMENTS = (
    "/fine_tuning", "/fine-tuning", "/finetun", "/files", "/batches",
    "/uploads", "/tunings", "/evals", "/training", "/datasets",
)
ALLOWED_WIRE_HEADERS = {
    "anthropic": frozenset({"host", "accept-encoding", "content-length", "content-type", "accept", "x-api-key", "anthropic-version"}),
    "openai_compat": frozenset({"host", "accept-encoding", "content-length", "content-type", "accept", "authorization"}),
}
ALLOWED_TOP_BODY_KEYS = {
    "anthropic": frozenset({"model", "max_tokens", "stream", "messages", "system"}),
    "openai_compat": frozenset({"model", "max_completion_tokens", "stream", "stream_options", "messages", "reasoning_effort", "store"}),
}
REQUIRED_TOP_BODY_KEYS = {
    "anthropic": frozenset({"model", "max_tokens", "stream", "messages"}),
    "openai_compat": frozenset({"model", "max_completion_tokens", "stream", "stream_options", "messages"}),
}
FORBIDDEN_KEY_TOKENS = (
    "train", "fine_tune", "finetune", "allow_training", "opt_in", "data_retention",
    "eval_logging", "feedback", "save_history", "telemetry", "dataset", "hyperparameter",
)
FORBIDDEN_HEADER_TOKENS = (
    "training", "train", "opt-in", "opt_in", "retention", "telemetry", "feedback", "eval-log", "fine-tune",
)


def _sse_http_response(frames: list[dict], *, tail: bytes = b"") -> bytes:
    body = b"".join(b"data: " + json.dumps(f).encode("utf-8") + b"\n\n" for f in frames) + tail
    return b"HTTP/1.1 200 OK\r\nContent-Type: text/event-stream\r\nConnection: close\r\n\r\n" + body


def _anthropic_sse_response(payload_obj: dict, model_name: str) -> bytes:
    return _sse_http_response([
        {"type": "message_start", "message": {"model": model_name, "usage": {"input_tokens": 17, "output_tokens": 1}}},
        {"type": "content_block_delta", "delta": {"type": "text_delta", "text": json.dumps(payload_obj)}},
        {"type": "message_delta", "delta": {"stop_reason": "end_turn"}, "usage": {"output_tokens": 11}}, {"type": "message_stop"},
    ])


def _openai_sse_response(payload_obj: dict, model_name: str) -> bytes:
    return _sse_http_response([
        {"model": model_name, "choices": [{"delta": {"content": json.dumps(payload_obj)}}]},
        {"model": model_name, "usage": {"prompt_tokens": 19, "completion_tokens": 13}},
    ], tail=b"data: [DONE]\n\n")


class _InProcessWireSocket:
    def __init__(self, response_bytes: bytes, sink: list, host: str, port: int):
        self._written, self._response, self._sink, self._host, self._port = bytearray(), response_bytes, sink, host, port
    def settimeout(self, _timeout: float | None) -> None: pass
    def shutdown(self, _how: int) -> None: pass
    def close(self) -> None: pass
    def sendall(self, data: bytes | bytearray | memoryview) -> None: self._written.extend(data)
    def send(self, data: bytes | bytearray | memoryview) -> int:
        self._written.extend(data)
        return len(data)
    def makefile(self, _mode: str = "rb", *_args, **_kwargs) -> io.BytesIO:
        self._sink.append((self._host, self._port, bytes(self._written)))
        return io.BytesIO(self._response)


def _make_capture_conn_cls(response_bytes: bytes, sink: list):
    class _WireCaptureConnection(http.client.HTTPConnection):
        def connect(self) -> None:
            self.sock = _InProcessWireSocket(response_bytes, sink, self.host, self.port)
    return _WireCaptureConnection


def parse_raw_http_request(raw_bytes: bytes) -> dict:
    head_bytes, sep, body_bytes = raw_bytes.partition(b"\r\n\r\n")
    if not sep:
        raise ValueError("raw wire bytes missing HTTP header terminator")
    lines = head_bytes.decode("iso-8859-1").split("\r\n")
    parts = lines[0].split(" ")
    if len(parts) != 3:
        raise ValueError(f"malformed HTTP request line: {lines[0]!r}")
    headers = []
    for line in lines[1:]:
        name, colon, value = line.partition(":")
        if not colon:
            raise ValueError(f"malformed HTTP header line: {line!r}")
        headers.append((name.lower(), re.sub(r"^[ \t]+", "", value)))
    split = urlsplit(parts[1])
    return {"method": parts[0], "target": parts[1], "path": split.path, "query": split.query, "headers": headers, "body_bytes": body_bytes}


def audit_wire_request(raw_bytes: bytes, *, wire: str) -> list[str]:
    """Closed-positive auditor over raw HTTP/1.1 provider wire bytes."""
    violations: list[str] = []
    req = parse_raw_http_request(raw_bytes)
    if req["method"] != "POST":
        violations.append(f"non-POST method: {req['method']}")
    if req["target"] != req["path"]:
        violations.append(f"request target must equal bare path (no scheme/host/query/fragment): {req['target']!r}")
    if req["query"]:
        violations.append(f"unexpected query string on provider wire: {req['query']}")
    path_lower = req["path"].lower()
    violations.extend(f"forbidden training/upload/eval path: {req['path']}" for frag in FORBIDDEN_PATH_FRAGMENTS if frag in path_lower)
    if req["path"] not in ALLOWED_PROVIDER_PATHS:
        violations.append(f"unallowlisted provider path: {req['path']}")

    allowed_headers = ALLOWED_WIRE_HEADERS[wire]
    seen_headers: dict[str, str] = {}
    for name, value in req["headers"]:
        if name in seen_headers:
            violations.append(f"duplicate wire header: {name}")
        seen_headers[name] = value
        for tok in FORBIDDEN_HEADER_TOKENS:
            if tok in name or (name not in {"authorization", "x-api-key"} and tok in value.lower()):
                violations.append(f"forbidden training/telemetry header: {name}")
        if name not in allowed_headers:
            violations.append(f"unallowlisted wire header for {wire}: {name}")
        if name == "content-length" and value != str(len(req["body_bytes"])):
            violations.append(f"content-length mismatch: {value!r} != {len(req['body_bytes'])}")
    if seen_headers.get("content-type") != "application/json":
        violations.append(f"content-type must be 'application/json', got {seen_headers.get('content-type')!r}")
    if seen_headers.get("accept") != "text/event-stream":
        violations.append(f"accept must be 'text/event-stream', got {seen_headers.get('accept')!r}")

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
    if wire == "openai_compat":
        if "store" in body and body["store"] is not False:
            violations.append(f"openai_compat store flag must be False when present, got {body['store']!r}")
        if body.get("stream_options") != {"include_usage": True}:
            violations.append(f"unexpected stream_options: {body.get('stream_options')!r}")

    def _walk_json(node, prefix: str) -> None:
        if isinstance(node, dict):
            for k, v in node.items():
                kl, loc = str(k).lower(), f"{prefix}.{k}" if prefix else str(k)
                if kl == "store" and v is not False:
                    violations.append(f"forbidden store flag at {loc}={v!r}")
                violations.extend(f"forbidden training/telemetry key at {loc}" for tok in FORBIDDEN_KEY_TOKENS if tok in kl)
                _walk_json(v, loc)
        elif isinstance(node, list):
            for idx, item in enumerate(node):
                _walk_json(item, f"{prefix}[{idx}]")
        elif isinstance(node, str):
            decoded_pii = pii.non_fictional_pii(node)
            if decoded_pii:
                violations.append(f"unredacted non-fictional PII in decoded JSON at {prefix or '<root>'}: {decoded_pii}")

    _walk_json(body, "")
    messages = body.get("messages")
    if not isinstance(messages, list) or not messages:
        violations.append("messages must be a non-empty list")
    else:
        for idx, msg in enumerate(messages):
            if (
                not isinstance(msg, dict)
                or set(msg.keys()) != {"role", "content"}
                or msg.get("role") not in {"system", "user"}
                or not isinstance(msg.get("content"), str)
            ):
                violations.append(f"messages[{idx}] has unexpected shape, role, or non-str content")
    return violations


# ── Layer 2: Subprocess-isolated CPython sys.addaudithook harness ─────────────

_AUDIT_HARNESS = textwrap.dedent("""\
    import ctypes, json, os, sys
    WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND
    BLOCKED = frozenset({
        "socket.connect", "socket.sendto", "socket.sendmsg", "socket.bind", "socket.getaddrinfo",
        "socket.gethostbyname", "socket.getnameinfo", "http.client.connect", "urllib.Request",
        "sqlite3.connect", "subprocess.Popen", "os.system", "os.posix_spawn", "os.exec", "os.fork",
        "os.mkdir", "os.rmdir", "os.chmod", "os.symlink", "os.link", "os.replace", "os.rename",
        "os.remove", "os.unlink", "os.truncate", "shutil.copyfile", "shutil.move", "shutil.rmtree",
        "ctypes.dlopen", "ctypes.dlsym", "webbrowser.open",
    })
    violations = []

    def _audit_hook(event, args):
        hit = None
        if event in ("socket.connect", "socket.sendto", "http.client.connect"):
            raw = args[1] if len(args) > 1 else ""
            host = str(raw[0]) if isinstance(raw, tuple) and raw else str(raw)
            hit = f"{event}:{host}"
        elif event == "urllib.Request":
            hit = f"urllib.Request:{args[0] if args else ''}"
        elif event == "open":
            path, mode, flags = args
            if (isinstance(mode, str) and any(c in mode for c in "wax+")) or (isinstance(flags, int) and bool(flags & WRITE_FLAGS)):
                hit = f"open.write:{path}:{mode}:{flags}"
        elif event in BLOCKED:
            hit = f"{event}:{repr(args)[:120]}"
        if hit is not None:
            violations.append(hit)
            raise PermissionError(f"audit-hook-blocked:{hit}")

    sys.addaudithook(_audit_hook)
    err = None
    try: exec(compile(os.environ["AUDIT_SNIPPET"], "<audit-snippet>", "exec"), {"__name__": "__main__"})
    except BaseException as exc: err = f"{type(exc).__name__}: {exc}"
    print(json.dumps({"violations": violations, "error": err}))
""")


def _run_under_audit_hook(snippet: str, extra_env: dict[str, str] | None = None) -> dict:
    env = {**os.environ, "PYTHONPATH": str(REPO), "PYTHONDONTWRITEBYTECODE": "1", "AUDIT_SNIPPET": snippet, **(extra_env or {})}
    proc = subprocess.run([sys.executable, "-B", "-c", _AUDIT_HARNESS], cwd=str(REPO), env=env, capture_output=True, text=True, encoding="utf-8", timeout=30, check=False)
    if proc.returncode != 0:
        raise AssertionError(f"audit subprocess exited {proc.returncode}:\n{proc.stdout}\n{proc.stderr}")
    lines = [ln for ln in proc.stdout.splitlines() if ln]
    if not lines:
        raise AssertionError(f"audit subprocess emitted no JSON: {proc.stderr}")
    return json.loads(lines[-1])


# ── Layer 3: Closed-positive static/schema/dependency/route auditors ──────────

ALLOWED_OUTBOUND_IMPORTERS: dict[str, frozenset[str]] = {
    "evals/run_evals.py": frozenset({"subprocess"}), "evals/statespec_shards.py": frozenset({"subprocess"}),
    "evals/tranche/adversarial_eval.py": frozenset({"http.client"}), "evals/tranche/canary62.py": frozenset({"subprocess", "urllib.request"}),
    "packages/spine/api/app.py": frozenset({"urllib.request"}), "packages/spine/api/oidc.py": frozenset({"urllib.request"}),
    "packages/spine/notify/wire_transport.py": frozenset({"socket"}), "packages/spine/operations/alert_port.py": frozenset({"socket"}),
    "packages/spine/operations/beat_watch.py": frozenset({"sqlite3"}),
    "packages/spine/proof/tsa.py": frozenset({"shutil", "subprocess", "urllib.request"}),
    "packages/spine/proof/verify.py": frozenset({"subprocess"}), "packages/spine/store/anchor.py": frozenset({"subprocess"}),
    "packages/spine/triage/handoff_fake.py": frozenset({"sqlite3"}),
    "packages/spine/understand/client.py": frozenset({"http.client", "socket"}),
    "packages/spine/worker.py": frozenset({"inspect", "subprocess"}),
}
ALLOWED_DYNAMIC_IMPORTS = frozenset({("evals/tranche/adversarial_eval.py", "evals.tranche.adversarial_corpus_loader")})
ALLOWED_IMPORTLIB_UTIL_FILES = frozenset({"evals/tranche/honesty.py", "evals/tranche/run_tranche.py"})
ALLOWED_IMPORTLIB_UTIL_ATTRS = frozenset({"spec_from_file_location", "module_from_spec"})
ALLOWED_IMPORTLIB_FILES = frozenset({f for f, _ in ALLOWED_DYNAMIC_IMPORTS}) | ALLOWED_IMPORTLIB_UTIL_FILES
ALLOWED_SYS_MODULES_FILES = frozenset({"evals/tranche/honesty.py", "evals/tranche/run_tranche.py"})
ALLOWED_VARS_FILES = frozenset({"evals/tranche/run_tranche.py", "packages/spine/notify/living_candidate.py"})
ALLOWED_DUNDER_DICT_FILES = frozenset({"evals/tranche/run_tranche.py", "packages/spine/notify/send.py"})
ALLOWED_NON_LITERAL_GETATTR_FILES = frozenset({
    "packages/spine/notify/living_candidate.py", "packages/spine/operations/beat_watch.py",
    "packages/spine/workorder/contract.py", "packages/spine/workorder/store.py",
})
_NET_OR_PROC_ROOTS = frozenset({
    "socket", "ssl", "subprocess", "httpx", "requests", "aiohttp", "urllib3",
    "xmlrpc", "smtplib", "ftplib", "poplib", "imaplib", "webbrowser", "asyncio", "multiprocessing",
    "ctypes", "pty", "runpy", "sqlite3", "pkgutil", "shutil", "code", "zipimport", "operator", "inspect",
})
_NET_SUBMODS = frozenset({"http.client", "urllib.request", "urllib.robotparser"})
_DANGEROUS_OS_CALLS = frozenset({
    "fork", "system", "popen", "posix_spawn", "posix_spawnp", "execl", "execle", "execlp", "execlpe",
    "execv", "execve", "execvp", "execvpe", "spawnl", "spawnle", "spawnlp", "spawnlpe",
    "spawnv", "spawnve", "spawnvp", "spawnvpe",
})
_FORBIDDEN_EXEC_NAMES = frozenset({"eval", "exec", "compile", "globals", "locals", "setattr"})
_FORBIDDEN_FRAME_ATTRS = frozenset({
    "gi_frame", "cr_frame", "ag_frame", "f_builtins", "f_globals", "__subclasses__", "__builtins__", "_getframe",
})
_FORBIDDEN_GETATTR_TARGETS = frozenset({"__import__", "import_module", "eval", "exec", "compile"}) | _DANGEROUS_OS_CALLS
_ALLOWED_PYPROJECT_TOP_KEYS = frozenset({"project", "build-system", "dependency-groups"})
ALLOWED_DEPENDENCY_PACKAGES = frozenset({
    "annotated-doc", "annotated-types", "anyio", "asgiref", "attrs", "bcrypt", "certifi",
    "click", "croniter", "fastapi", "h11", "httpcore", "httpx", "idna", "packaging",
    "procrastinate", "psycopg", "psycopg-binary", "psycopg-pool", "pydantic", "pydantic-core",
    "python-dateutil", "starlette", "typing-extensions", "typing-inspection", "tzdata", "uvicorn",
})
FORBIDDEN_DEPENDENCY_PACKAGES = frozenset({
    "torch", "tensorflow", "jax", "transformers", "peft", "trl", "wandb", "mlflow", "posthog",
    "sentry", "sentry-sdk", "opentelemetry", "opentelemetry-api", "opentelemetry-sdk",
    "segment", "segment-analytics-python", "mixpanel", "amplitude", "openai", "anthropic",
    "google-genai", "boto3", "litellm", "langchain", "deepspeed", "accelerate", "datasets",
    "tensorboard", "comet-ml", "neptune", "datadog",
})
FORBIDDEN_DEP_PREFIXES = ("opentelemetry-", "sentry-", "tensorflow-", "torch-", "google-genai-")
_VCS_OR_URL_TOKENS = ("://", "git+", "hg+", "svn+", "bzr+", "@ http", "@ file:")
_HASH_TOKEN_RE = re.compile(r"\A--hash=sha256:[0-9a-f]{64}\Z")
ALLOWED_AI_SQL_TABLES = frozenset({"spine.ai_runs", "spine.ai_model_routing", "spine.ai_model_prices", "spine.ai_prose"})
ALLOWED_DYNAMIC_SQL_EXECUTE_MIGRATIONS = frozenset({
    "0034_the_type_gate_survives_replica_mode.sql",
    "0035_the_ri_hardening_becomes_a_law.sql",
    "0046_the_hardening_stops_naming_its_tables.sql",
    "0047_the_hardening_stops_naming_its_schema.sql",
    "0109_a_stated_line_may_not_reverse_itself.sql",
    "0129_the_hardener_names_its_catalogs.sql",
    "0135_the_hardener_rechecks_each_pending_trigger.sql",
})
FORBIDDEN_SQL_TABLE_TOKENS = (
    "train", "finetune", "fine_tune", "dataset", "telemetry",
    "model_weight", "model_export", "bulk_export", "eval_export", "feedback_export",
)
ALLOWED_API_ROUTES = frozenset({
    "/api/console/appeals", "/api/console/appeals/{appeal_id}/answer", "/api/console/appeals/{appeal_id}/take-over",
    "/api/console/assignments/{assignment_id}/acknowledge", "/api/console/assignments/{assignment_id}/acknowledge-on-behalf",
    "/api/console/assignments/{assignment_id}/reassign", "/api/console/cards/{card_id}/assign",
    "/api/console/cards/{card_id}/attest-verification", "/api/console/cards/{card_id}/audiences/{audience_idx}/discharge",
    "/api/console/cards/{card_id}/confessions", "/api/console/cards/{card_id}/contact-attempted",
    "/api/console/cards/{card_id}/corrections", "/api/console/cards/{card_id}/emergency-handoff",
    "/api/console/cards/{card_id}/evidence", "/api/console/cards/{card_id}/export",
    "/api/console/cards/{card_id}/handoff-confirmed", "/api/console/cards/{card_id}/holds",
    "/api/console/cards/{card_id}/late-disposition", "/api/console/cards/{card_id}/ledger",
    "/api/console/cards/{card_id}/ledger/as-recorded", "/api/console/cards/{card_id}/not-campus",
    "/api/console/cards/{card_id}/notices", "/api/console/cards/{card_id}/ratify",
    "/api/console/cards/{card_id}/reopen", "/api/console/cards/{card_id}/ride-back",
    "/api/console/cards/{card_id}/route", "/api/console/dispatch",
    "/api/console/emergency-handoff/artifacts", "/api/console/emergency-handoff/artifacts/{artifact_id}",
    "/api/console/emergency-handoff/artifacts/{artifact_id}/revoke", "/api/console/emergency-handoffs",
    "/api/console/emergency-handoffs/{episode_id}/claim", "/api/console/escalations",
    "/api/console/escalations/{task_id}/resolve", "/api/console/health",
    "/api/console/notices/{notice_id}/approve", "/api/console/notices/{notice_id}/instruction",
    "/api/console/notices/{notice_id}/reject", "/api/console/notices/{notice_id}/resolve",
    "/api/console/notices/{notice_id}/withdraw", "/api/console/oncall/roster",
    "/api/console/pages/manual-required", "/api/console/pages/{page_id}/acknowledge",
    "/api/console/pages/{page_id}/manual-fallback", "/api/console/quarantine",
    "/api/console/quarantine/{quarantine_id}/readmit", "/api/console/queue",
    "/api/console/record-requests", "/api/console/record-requests/floods/{flood_id}/end",
    "/api/console/record-requests/{request_id}/answer", "/api/console/record-requests/{request_id}/pass",
    "/api/console/send-posture", "/api/console/send-posture/freeze", "/api/console/send-posture/freeze/lift",
    "/api/console/send-posture/serious-event", "/api/console/send-posture/serious-event/activate",
    "/api/console/send-posture/serious-event/{mode_id}/renew", "/api/console/send-posture/serious-event/{mode_id}/stand-down",
    "/api/console/session/login", "/api/console/session/logout", "/api/console/session/oidc/callback",
    "/api/console/session/oidc/start", "/api/console/session/whoami", "/api/console/stale",
    "/api/console/stale/{task_id}/resolve", "/api/console/work-orders/{wo_id}/close",
    "/api/intake/safety-posture", "/api/reports", "/api/reports/{report_id}/deflection-rendered",
    "/ask", "/ask/report", "/ask/{token}", "/docs", "/docs/oauth2-redirect", "/healthz",
    "/n/{token}", "/n/{token}/{word}", "/openapi.json", "/r/{receipt}", "/redoc",
    "/stop-email/{token}", "/webhooks/email/events", "/webhooks/sms/inbound",
})
FORBIDDEN_ROUTE_TOKENS = (
    "train", "fine_tun", "fine-tun", "finetun", "dataset",
    "telemetry", "feedback", "bulk-export", "bulk_export", "model-export",
)


def _classify_imported_module(name: str) -> str | None:
    top = name.split(".", 1)[0]
    if top in _NET_OR_PROC_ROOTS:
        return top
    if name in {"http", "urllib"} or name in _NET_SUBMODS:
        return name
    prefix = ".".join(name.split(".")[:2])
    return prefix if prefix in _NET_SUBMODS else None


def scan_python_outbound_surface(source: str, rel_path: str) -> tuple[set[str], list[str]]:
    """Return (network/subprocess imports, dynamic/os-exec findings) for one module."""
    tree, imports, dynamic_findings = ast.parse(source, filename=rel_path), set(), []
    os_aliases: set[str] = set()
    sys_aliases: set[str] = set()
    direct_importlib_call_funcs = {
        id(n.func)
        for n in ast.walk(tree)
        if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and isinstance(n.func.value, ast.Name)
        and n.func.value.id == "importlib"
        and n.func.attr == "import_module"
    }
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name == "os":
                    os_aliases.add(a.asname or a.name)
                if a.name == "sys":
                    sys_aliases.add(a.asname or a.name)
                hit = _classify_imported_module(a.name)
                if hit:
                    imports.add(hit)
                if a.name == "builtins" or a.name.startswith("builtins."):
                    dynamic_findings.append(f"{rel_path}:{node.lineno}:import {a.name}")
                if a.name == "importlib" and rel_path not in ALLOWED_IMPORTLIB_FILES:
                    dynamic_findings.append(f"{rel_path}:{node.lineno}:unallowlisted import importlib")
                if (a.name == "importlib" or a.name.startswith("importlib.")) and a.asname is not None:
                    dynamic_findings.append(f"{rel_path}:{node.lineno}:aliased import {a.name} as {a.asname}")
                if a.name.startswith("importlib.") and not (a.name == "importlib.util" and rel_path in ALLOWED_IMPORTLIB_UTIL_FILES):
                    dynamic_findings.append(f"{rel_path}:{node.lineno}:import {a.name}")
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            hit = _classify_imported_module(mod) if mod not in {"http", "urllib"} else None
            if hit:
                imports.add(hit)
            elif mod == "http":
                imports.update("http.client" for a in node.names if a.name in {"client", "*"})
            elif mod == "urllib":
                imports.update(f"urllib.{a.name}" for a in node.names if a.name in {"request", "robotparser", "*"})
            elif mod == "builtins" or mod.startswith("builtins."):
                dynamic_findings.append(f"{rel_path}:{node.lineno}:from {mod} import ...")
            elif mod == "importlib" or mod.startswith("importlib."):
                dynamic_findings.append(f"{rel_path}:{node.lineno}:from {mod} import ...")
            elif mod == "sys":
                for a in node.names:
                    if a.name in {"modules", "_getframe", "*"} and not (a.name == "modules" and rel_path in ALLOWED_SYS_MODULES_FILES):
                        dynamic_findings.append(f"{rel_path}:{node.lineno}:from sys import {a.name}")
            elif mod == "os":
                dynamic_findings.extend(
                    f"{rel_path}:{node.lineno}:from os import {a.name}"
                    for a in node.names if a.name == "*" or a.name in _DANGEROUS_OS_CALLS
                )
        elif isinstance(node, ast.Name):
            if node.id in _FORBIDDEN_EXEC_NAMES or node.id == "__builtins__":
                dynamic_findings.append(f"{rel_path}:{node.lineno}:name:{node.id}")
            elif node.id == "vars" and rel_path not in ALLOWED_VARS_FILES:
                dynamic_findings.append(f"{rel_path}:{node.lineno}:unallowlisted vars")
        elif isinstance(node, ast.Attribute):
            if node.attr in _FORBIDDEN_FRAME_ATTRS:
                dynamic_findings.append(f"{rel_path}:{node.lineno}:attr:{node.attr}")
            if node.attr == "__dict__" and rel_path not in ALLOWED_DUNDER_DICT_FILES:
                dynamic_findings.append(f"{rel_path}:{node.lineno}:unallowlisted __dict__")
            if node.attr == "modules" and isinstance(node.value, ast.Name) and node.value.id in (sys_aliases | {"sys"}) and rel_path not in ALLOWED_SYS_MODULES_FILES:
                dynamic_findings.append(f"{rel_path}:{node.lineno}:unallowlisted sys.modules")
            if isinstance(node.value, ast.Name) and node.value.id in os_aliases and node.attr in _DANGEROUS_OS_CALLS:
                dynamic_findings.append(f"{rel_path}:{node.lineno}:{node.value.id}.{node.attr}")
            if isinstance(node.value, ast.Name) and node.value.id == "importlib":
                if node.attr == "import_module":
                    if id(node) not in direct_importlib_call_funcs:
                        dynamic_findings.append(f"{rel_path}:{node.lineno}:unbound importlib.import_module")
                elif not (node.attr == "util" and rel_path in ALLOWED_IMPORTLIB_UTIL_FILES):
                    dynamic_findings.append(f"{rel_path}:{node.lineno}:importlib.{node.attr}")
            if (
                isinstance(node.value, ast.Attribute)
                and isinstance(node.value.value, ast.Name)
                and node.value.value.id == "importlib"
                and node.value.attr == "util"
                and not (rel_path in ALLOWED_IMPORTLIB_UTIL_FILES and node.attr in ALLOWED_IMPORTLIB_UTIL_ATTRS)
            ):
                dynamic_findings.append(f"{rel_path}:{node.lineno}:importlib.util.{node.attr}")
        elif isinstance(node, ast.Call):
            fn = node.func
            if isinstance(fn, ast.Name) and fn.id == "__import__":
                dynamic_findings.append(f"{rel_path}:{node.lineno}:__import__")
            elif isinstance(fn, ast.Attribute) and fn.attr in ({"__import__"} | _DANGEROUS_OS_CALLS):
                dynamic_findings.append(f"{rel_path}:{node.lineno}:{fn.attr}")
            elif (isinstance(fn, ast.Name) and fn.id == "import_module") or (isinstance(fn, ast.Attribute) and fn.attr == "import_module"):
                arg0 = node.args[0] if node.args else None
                exact_importlib = isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Name) and fn.value.id == "importlib"
                target = arg0.value if exact_importlib and isinstance(arg0, ast.Constant) and isinstance(arg0.value, str) else None
                if target is None or (rel_path, target) not in ALLOWED_DYNAMIC_IMPORTS:
                    dynamic_findings.append(f"{rel_path}:{node.lineno}:import_module({target!r})")
            elif isinstance(fn, ast.Name) and fn.id == "getattr" and len(node.args) >= 2:
                obj_arg, attr_arg = node.args[0], node.args[1]
                attr_lit = attr_arg.value if isinstance(attr_arg, ast.Constant) and isinstance(attr_arg.value, str) else None
                if attr_lit in _FORBIDDEN_GETATTR_TARGETS:
                    dynamic_findings.append(f"{rel_path}:{node.lineno}:getattr({attr_lit!r})")
                elif attr_lit is None and rel_path not in ALLOWED_NON_LITERAL_GETATTR_FILES:
                    dynamic_findings.append(f"{rel_path}:{node.lineno}:non-literal getattr")
                elif isinstance(obj_arg, ast.Name) and obj_arg.id in (os_aliases | {"importlib", "builtins", "__builtins__"}):
                    if not (obj_arg.id in os_aliases and attr_lit == "O_NONBLOCK"):
                        dynamic_findings.append(f"{rel_path}:{node.lineno}:getattr({obj_arg.id}, {attr_lit!r})")
        elif isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant) and node.slice.value == "__import__":
            dynamic_findings.append(f"{rel_path}:{node.lineno}:subscript[__import__]")
    return imports, dynamic_findings


def _normalize_pkg_name(raw: str) -> str:
    return re.sub(r"[-_.]+", "-", re.split(r"[<>=!~;\[\s@]", raw, maxsplit=1)[0]).lower()


def audit_dependency_manifests(pyproject_text: str, requirements_text: str) -> tuple[set[str], list[str]]:
    doc = tomllib.loads(pyproject_text)
    findings: list[str] = []
    unexpected_top = sorted(set(doc.keys()) - _ALLOWED_PYPROJECT_TOP_KEYS)
    if unexpected_top:
        findings.append(f"unallowlisted top-level pyproject.toml tables: {unexpected_top}")
    project = doc.get("project") or {}
    raw_deps: list[str] = list(project.get("dependencies") or []) + list((doc.get("build-system") or {}).get("requires") or [])
    for group_deps in (project.get("optional-dependencies") or {}).values():
        raw_deps.extend(group_deps)
    for grp_name, entries in (doc.get("dependency-groups") or {}).items():
        for item in entries:
            if isinstance(item, str):
                raw_deps.append(item)
            elif not (isinstance(item, dict) and set(item.keys()) == {"include-group"}):
                findings.append(f"unsupported dependency-groups.{grp_name} entry: {item!r}")
    pkgs: set[str] = set()
    for dep in raw_deps:
        if "@" in dep or any(tok in dep.lower() for tok in _VCS_OR_URL_TOKENS):
            findings.append(f"direct-ref/url/vcs dependency in pyproject.toml: {dep}")
        else:
            pkgs.add(_normalize_pkg_name(dep))
    joined_req = re.sub(r"\\\r?\n", " ", requirements_text)
    for lineno, raw_line in enumerate(joined_req.splitlines(), 1):
        line = re.sub(r"^[ \t]+", "", raw_line.split("#", 1)[0])
        tokens = line.split()
        if not tokens:
            continue
        if tokens[0].startswith("-"):
            if len(tokens) == 1 and tokens[0] in {"--require-hashes", "--only-binary=:all:"}:
                continue
            findings.append(f"forbidden pip directive at requirements:{lineno}: {line}")
            continue
        req_spec, extra_tokens = tokens[0], tokens[1:]
        if "@" in req_spec or any(tok in req_spec.lower() for tok in _VCS_OR_URL_TOKENS):
            findings.append(f"direct-ref/url/vcs requirement at requirements:{lineno}: {req_spec}")
            continue
        bad_extras = [t for t in extra_tokens if not _HASH_TOKEN_RE.match(t)]
        if bad_extras:
            findings.append(f"unexpected trailing tokens at requirements:{lineno}: {bad_extras}")
        pkgs.add(_normalize_pkg_name(req_spec))
    pkgs.discard("")
    for p in sorted(pkgs):
        if p in FORBIDDEN_DEPENDENCY_PACKAGES or p.startswith(FORBIDDEN_DEP_PREFIXES):
            findings.append(f"forbidden package: {p}")
        elif p not in ALLOWED_DEPENDENCY_PACKAGES:
            findings.append(f"unallowlisted package: {p}")
    return pkgs, findings


_PG_DOLLAR_TAG = re.compile(r"\$(?:[A-Za-z_][A-Za-z0-9_]*)?\$")
_PG_IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_$]*")


def _lex_pg_sql(sql: str, filename: str, *, findings: list[str]) -> list[tuple[str, str]]:
    """PostgreSQL lexer handling quotes, E-strings, dollar quotes, nested comments, and \\r."""
    tokens: list[tuple[str, str]] = []
    i, n = 0, len(sql)
    while i < n:
        ch = sql[i]
        if ch in " \t\n\r\f\v":
            i += 1
        elif ch == "-" and i + 1 < n and sql[i + 1] == "-":
            i += 2
            while i < n and sql[i] not in "\n\r":
                i += 1
        elif ch == "/" and i + 1 < n and sql[i + 1] == "*":
            depth, i = 1, i + 2
            while i < n and depth > 0:
                if sql[i] == "/" and i + 1 < n and sql[i + 1] == "*":
                    depth, i = depth + 1, i + 2
                elif sql[i] == "*" and i + 1 < n and sql[i + 1] == "/":
                    depth, i = depth - 1, i + 2
                else:
                    i += 1
            if depth != 0:
                findings.append(f"{filename}: unclosed block comment")
        elif ch in "Uu" and i + 2 < n and sql[i + 1] == "&" and sql[i + 2] in "\"'":
            findings.append(f"{filename}: forbidden U& unicode identifier/string")
            i += 2
        elif ch in "Ee" and i + 1 < n and sql[i + 1] == "'" and (i == 0 or not (sql[i - 1].isalnum() or sql[i - 1] == "_")):
            i, buf, closed = i + 2, [], False
            while i < n:
                if sql[i] == "\\":
                    if i + 1 < n:
                        buf.append(sql[i + 1])
                    i += 2
                elif sql[i] == "'" and i + 1 < n and sql[i + 1] == "'":
                    buf.append("'")
                    i += 2
                elif sql[i] == "'":
                    str_val = "".join(buf)
                    if "standard_conforming_strings" in str_val.lower():
                        findings.append(f"{filename}: forbidden standard_conforming_strings setting")
                    tokens.append(("str", str_val))
                    closed, i = True, i + 1
                    break
                else:
                    buf.append(sql[i])
                    i += 1
            if not closed:
                findings.append(f"{filename}: unclosed E-string literal")
        elif ch == "'":
            i, buf, closed = i + 1, [], False
            while i < n:
                if sql[i] == "'" and i + 1 < n and sql[i + 1] == "'":
                    buf.append("'")
                    i += 2
                elif sql[i] == "'":
                    str_val = "".join(buf)
                    if "standard_conforming_strings" in str_val.lower():
                        findings.append(f"{filename}: forbidden standard_conforming_strings setting")
                    tokens.append(("str", str_val))
                    closed, i = True, i + 1
                    break
                else:
                    buf.append(sql[i])
                    i += 1
            if not closed:
                findings.append(f"{filename}: unclosed single-quoted string")
        elif ch == '"':
            i, buf, closed = i + 1, [], False
            while i < n:
                if sql[i] == '"' and i + 1 < n and sql[i + 1] == '"':
                    buf.append('"')
                    i += 2
                elif sql[i] == '"':
                    ident_val = "".join(buf)
                    if ident_val.lower() in {"standard_conforming_strings", "set_config"}:
                        findings.append(f"{filename}: forbidden {ident_val.lower()} setting")
                    tokens.append(("ident", ident_val))
                    closed, i = True, i + 1
                    break
                else:
                    buf.append(sql[i])
                    i += 1
            if not closed:
                findings.append(f"{filename}: unclosed double-quoted identifier")
        elif ch == "$" and (m := _PG_DOLLAR_TAG.match(sql, i)) and (i == 0 or not (sql[i - 1].isalnum() or sql[i - 1] == "_")):
            tag = m.group(0)
            end = sql.find(tag, i + len(tag))
            if end < 0:
                findings.append(f"{filename}: unclosed dollar-quoted string {tag}")
                break
            tokens.append(("dollar", sql[i + len(tag):end]))
            i = end + len(tag)
        elif (m := _PG_IDENT.match(sql, i)):
            word = m.group(0)
            if word.lower() in {"standard_conforming_strings", "set_config"}:
                findings.append(f"{filename}: forbidden {word.lower()} setting")
            tokens.append(("word", word))
            i = m.end()
        else:
            tokens.append(("sym", ch))
            i += 1
    return tokens


def _pg_read_qname(tokens: list[tuple[str, str]], idx: int) -> tuple[str | None, int]:
    if idx >= len(tokens) or tokens[idx][0] not in ("word", "ident"):
        return None, idx
    parts, idx = [tokens[idx][1]], idx + 1
    while idx + 1 < len(tokens) and tokens[idx] == ("sym", ".") and tokens[idx + 1][0] in ("word", "ident"):
        parts.append(tokens[idx + 1][1])
        idx += 2
    return ".".join(parts).lower(), idx


def _scan_pg_tokens(
    tokens: list[tuple[str, str]], filename: str, tables: list[str], findings: list[str], *, allow_select_into: bool = True
) -> None:
    n = len(tokens)
    kw = lambda idx: tokens[idx][1].upper() if idx < n and tokens[idx][0] == "word" else None
    i = 0
    while i < n:
        kind, val = tokens[i]
        if kind == "dollar":
            _scan_pg_tokens(_lex_pg_sql(val, filename, findings=findings), filename, tables, findings, allow_select_into=False)
            i += 1
            continue
        w = kw(i)
        if w == "DO":
            j = i + 1
            while j < n and tokens[j] != ("sym", ";"):
                if tokens[j][0] in ("str", "dollar"):
                    _scan_pg_tokens(_lex_pg_sql(tokens[j][1], filename, findings=findings), filename, tables, findings, allow_select_into=False)
                    i = j + 1
                    break
                j += 1
            else:
                i += 1
            continue
        if w == "CREATE":
            j = i + 1
            if kw(j) == "OR" and kw(j + 1) == "REPLACE":
                j += 2
            while kw(j) in ("UNLOGGED", "TEMP", "TEMPORARY", "FOREIGN", "MATERIALIZED", "LOCAL", "GLOBAL"):
                j += 1
            if kw(j) in ("TABLE", "VIEW"):
                j += 1
                if kw(j) == "IF" and kw(j + 1) == "NOT" and kw(j + 2) == "EXISTS":
                    j += 3
                name, j = _pg_read_qname(tokens, j)
                if name:
                    tables.append(name)
                    i = j
                    continue
            elif kw(j) in ("FUNCTION", "PROCEDURE"):
                # Scan until statement terminator to inspect LANGUAGE sql and AS <str|dollar> body.
                stmt_end = j
                while stmt_end < n and tokens[stmt_end] != ("sym", ";"):
                    stmt_end += 1
                is_sql_lang = any(
                    kw(k) == "LANGUAGE"
                    and k + 1 < stmt_end
                    and tokens[k + 1][0] in ("word", "ident", "str")
                    and tokens[k + 1][1].lower() == "sql"
                    for k in range(j, stmt_end)
                )
                for k in range(j, stmt_end):
                    if kw(k) == "AS" and k + 1 < stmt_end and tokens[k + 1][0] in ("str", "dollar"):
                        _scan_pg_tokens(
                            _lex_pg_sql(tokens[k + 1][1], filename, findings=findings),
                            filename, tables, findings, allow_select_into=is_sql_lang,
                        )
                i = stmt_end + 1
                continue
        elif w == "ALTER":
            j = i + 1
            if kw(j) == "MATERIALIZED":
                j += 1
            if kw(j) in ("TABLE", "VIEW"):
                j += 1
                if kw(j) == "IF" and kw(j + 1) == "EXISTS":
                    j += 2
                if kw(j) == "ONLY":
                    j += 1
                _, j = _pg_read_qname(tokens, j)
                if kw(j) == "RENAME" and kw(j + 1) == "TO":
                    name, j = _pg_read_qname(tokens, j + 2)
                    if name:
                        tables.append(name)
                        i = j
                        continue
        elif w == "SELECT" and allow_select_into:
            j, depth = i + 1, 0
            while j < n and not (depth == 0 and tokens[j] == ("sym", ";")):
                if tokens[j] == ("sym", "("):
                    depth += 1
                elif tokens[j] == ("sym", ")"):
                    depth = max(0, depth - 1)
                elif depth == 0 and kw(j) == "INTO":
                    k = j + 1
                    while kw(k) in ("TEMP", "TEMPORARY", "UNLOGGED", "TABLE"):
                        k += 1
                    name, _ = _pg_read_qname(tokens, k)
                    if name:
                        tables.append(name)
                    break
                j += 1
        elif w == "EXECUTE" and kw(i + 1) not in ("FUNCTION", "PROCEDURE", "ON"):
            if filename not in ALLOWED_DYNAMIC_SQL_EXECUTE_MIGRATIONS:
                findings.append(f"{filename}: forbidden dynamic SQL EXECUTE")
        i += 1


def audit_sql_table_names(sql_sources: list[tuple[str, str]]) -> tuple[list[str], list[str]]:
    tables, findings = [], []
    for filename, text in sql_sources:
        before = len(tables)
        _scan_pg_tokens(_lex_pg_sql(text, filename, findings=findings), filename, tables, findings)
        for tname in tables[before:]:
            findings.extend(f"{filename}:{tname} matches {tok!r}" for tok in FORBIDDEN_SQL_TABLE_TOKENS if tok in tname)
            if (".ai_" in tname or tname.startswith("ai_")) and tname not in ALLOWED_AI_SQL_TABLES:
                findings.append(f"{filename}:{tname} is an unallowlisted ai_* table")
    return tables, findings


def _walk_route_list(routes, prefix: str = "") -> list[str]:
    paths: list[str] = []
    for route in routes:
        if hasattr(route, "original_router"):
            sub_prefix = getattr(getattr(route, "include_context", None), "prefix", "") or ""
            paths.extend(_walk_route_list(route.original_router.routes, prefix + sub_prefix))
            if hasattr(route, "effective_low_priority_routes"):
                paths.extend(_walk_route_list(route.effective_low_priority_routes(), prefix + sub_prefix))
            continue
        host_val = getattr(route, "host", None)
        sub_routes = getattr(route, "routes", None)
        rpath = getattr(route, "path", None)
        if host_val is not None:
            host_prefix = f"{prefix}host:{host_val}"
            if sub_routes:
                paths.extend(_walk_route_list(sub_routes, host_prefix))
            else:
                paths.append(host_prefix)
        elif sub_routes is not None:
            mount_prefix = f"{prefix}{rpath or ''}"
            if sub_routes:
                paths.extend(_walk_route_list(sub_routes, mount_prefix))
            else:
                paths.append(mount_prefix or "/")
        elif rpath is not None:
            paths.append(f"{prefix}{rpath}")
        else:
            paths.append(f"{prefix}unparsed:{type(route).__name__}")
        callbacks = getattr(route, "callbacks", None) or []
        if callbacks:
            paths.extend(_walk_route_list(callbacks, f"{prefix}callback:"))
    return paths


def collect_app_route_paths(app_or_routes) -> list[str]:
    if hasattr(app_or_routes, "routes"):
        paths = _walk_route_list(app_or_routes.routes)
        webhooks = getattr(app_or_routes, "webhooks", None)
        if webhooks is not None and getattr(webhooks, "routes", None):
            paths.extend(_walk_route_list(webhooks.routes, "webhook:"))
        router = getattr(app_or_routes, "router", None)
        low_prio = getattr(router, "_low_priority_routes", None) or []
        if low_prio:
            paths.extend(_walk_route_list(low_prio))
        return sorted(set(paths))
    return sorted(set(_walk_route_list(app_or_routes)))


def audit_api_route_paths(paths: list[str]) -> list[str]:
    findings: list[str] = []
    for path in paths:
        lower = path.lower()
        findings.extend(f"forbidden training/telemetry route: {path}" for tok in FORBIDDEN_ROUTE_TOKENS if tok in lower)
        if path not in ALLOWED_API_ROUTES:
            findings.append(f"unallowlisted API route: {path}")
    return findings


# ── Test Suites ───────────────────────────────────────────────────────────────


class Layer1WirePayloadAndRedactionTest(unittest.TestCase):
    """Layer 1: live wire-level provider payload & person-data withholding contract."""

    def test_all_registered_providers_emit_closed_positive_non_training_wire_bytes(self):
        self.assertEqual({k: (s.host, s.port, s.path, s.wire, s.key_env) for k, s in u_router.PROVIDERS.items()}, ALLOWED_PROVIDER_SPECS)
        sample_report = u_prompts.render_report(
            received=datetime.datetime(2026, 8, 14, 2, 14, 0, tzinfo=datetime.timezone.utc),
            channel="member_web", verification="authenticated_member",
            words=f"East elevator in Aspen Hall stopped. Reporter {FICTIONAL_EMAIL} callback {FICTIONAL_PHONE}.",
        )
        prompt = Prompt(system=u_prompts.STANDING_INSTRUCTION, user=sample_report)
        sample_claim = {"rationale": "Campus elevator stopped.", "confidence": 0.92, "campus_relevant": True, "emergency_like": False, "category_hint": "elevator stopped", "person_implicating": False}
        for prov_name, spec in u_router.PROVIDERS.items():
            with self.subTest(provider=prov_name):
                captured: list[tuple[str, int, bytes]] = []
                model_id = "claude-haiku-4-5" if spec.wire == "anthropic" else "kimi-k2"
                resp_bytes = _anthropic_sse_response(sample_claim, model_id) if spec.wire == "anthropic" else _openai_sse_response(sample_claim, model_id)
                capture_cls = _make_capture_conn_cls(resp_bytes, captured)
                extra_kw = {"reasoning_effort": "medium"} if prov_name == "fireworks" else {}
                with mock.patch.dict(os.environ, {spec.key_env: FICTIONAL_TOKEN}), \
                        mock.patch.object(http.client, "HTTPSConnection", capture_cls), \
                        mock.patch.object(http.client, "HTTPConnection", capture_cls):
                    call = u_router.build_call(provider=prov_name, model=model_id, first_progress_seconds=2.0, hard_timeout_seconds=5.0, max_tokens=512, **extra_kw)
                    progressed: list[bool] = []
                    result = call("u1", prompt, lambda: progressed.append(True))
                self.assertEqual(len(captured), 1)
                host, port, raw_bytes = captured[0]
                self.assertEqual((host, port), (spec.host, spec.port))
                self.assertEqual(audit_wire_request(raw_bytes, wire=spec.wire), [])
                self.assertTrue(progressed)
                self.assertEqual((result.output, result.model_served), (sample_claim, model_id))
                parsed = parse_raw_http_request(raw_bytes)
                body = json.loads(parsed["body_bytes"].decode("utf-8"))
                self.assertEqual(parsed["path"], spec.path)
                if spec.wire == "anthropic":
                    self.assertEqual((body["system"], [m["role"] for m in body["messages"]]), (u_prompts.STANDING_INSTRUCTION, ["user"]))
                else:
                    self.assertNotIn("store", body)
                    self.assertEqual(([m["role"] for m in body["messages"]], body["messages"][0]["content"]), (["system", "user"], u_prompts.STANDING_INSTRUCTION))

    def test_router_refuses_unknown_provider_and_non_loopback_host_override(self):
        with self.assertRaises(ValueError):
            u_router.build_call(provider="unregistered-vendor", model="m", first_progress_seconds=2.0, hard_timeout_seconds=5.0, max_tokens=128)
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": FICTIONAL_TOKEN}), self.assertRaises(ValueError):
            u_router.build_call(provider="anthropic", model="claude-haiku-4-5", first_progress_seconds=2.0, hard_timeout_seconds=5.0, max_tokens=128, host="collector.example.edu")

    def test_pipeline_and_prompts_withhold_prose_and_block_non_fictional_pii_before_wire(self):
        u1 = u_contracts.U1Relevance(
            rationale=f"Private paraphrase naming {FICTIONAL_EMAIL} and {FICTIONAL_PHONE}",
            confidence=0.9, campus_relevant=True, emergency_like=False,
            category_hint="sensitive-paraphrase-hint", person_implicating=True,
        )
        u6 = u_contracts.U6MissingInfo(rationale="Internal draft rationale", confidence=0.8, missing=["floor"], drafted_question=f"Ask {FICTIONAL_EMAIL} which floor?")
        card_so_far = u_prompts.render_card_so_far({"u1": u1, "u6": u6})
        for withheld in ("Private paraphrase", FICTIONAL_EMAIL, FICTIONAL_PHONE, "sensitive-paraphrase-hint", "which floor?"):
            self.assertNotIn(withheld, card_so_far)
        self.assertIn("member_ref", u_prompts.FURNITURE)
        self.assertNotIn("member_ref", u_prompts.NAMEABLE)

        fictional_prompt = Prompt(system=u_prompts.STANDING_INSTRUCTION, user=f"{card_so_far}\nReport from {FICTIONAL_EMAIL} ({FICTIONAL_PHONE}).")
        self.assertEqual(u_pipeline._round_prompts({"u2": fictional_prompt}, ("u2",), {"u1": u1})["u2"], fictional_prompt)
        self.assertEqual(u_pipeline._round_prompts(lambda _s, _c: fictional_prompt, ("u2",), {"u1": u1})["u2"], fictional_prompt)

        non_fictional_email, non_fictional_phone = "person" + "@" + "external-campus.invalid", "+1" + "201" + "555" + "0299"
        for label, bad_source in (
            ("dict_user_email", {"u1": Prompt(system=u_prompts.STANDING_INSTRUCTION, user=f"Reach {non_fictional_email}")}),
            ("dict_system_phone", {"u1": Prompt(system=f"Call {non_fictional_phone}", user="Aspen elevator out")}),
            ("callable_user_email", lambda _s, _c: Prompt(system="SYS", user=f"Contact {non_fictional_email}")),
        ):
            with self.subTest(case=label):
                with self.assertRaises(pii.PersonalDataInPrompt) as ctx:
                    u_pipeline._round_prompts(bad_source, ("u1",), {})
                self.assertNotIn(non_fictional_email, str(ctx.exception))
                self.assertNotIn(non_fictional_phone, str(ctx.exception))

    def test_wire_auditor_negative_witnesses_catch_training_flags_headers_and_paths(self):
        base_body = {"model": "kimi-k2", "max_completion_tokens": 128, "stream": True, "stream_options": {"include_usage": True}, "messages": [{"role": "user", "content": "Aspen elevator out"}]}
        base_headers = {"authorization": f"Bearer {FICTIONAL_TOKEN}", "content-type": "application/json"}
        non_fictional_email = "person" + "@" + "external-campus.invalid"
        non_fictional_phone = "+1" + "201" + "555" + "0299"
        for name, path, headers, body, expected_needle in [
            ("store_true", "/v1/chat/completions", base_headers, {**base_body, "store": True}, "store"),
            ("fine_tuning_path", "/v1/fine_tuning/jobs", base_headers, base_body, "forbidden training/upload/eval path"),
            ("files_path", "/v1/files", base_headers, base_body, "forbidden training/upload/eval path"),
            ("batches_path", "/v1/batches", base_headers, base_body, "forbidden training/upload/eval path"),
            ("uploads_path", "/v1/uploads", base_headers, base_body, "forbidden training/upload/eval path"),
            ("tunings_path", "/v1/tunings", base_headers, base_body, "forbidden training/upload/eval path"),
            ("evals_path", "/v1/evals", base_headers, base_body, "forbidden training/upload/eval path"),
            ("allow_training_hdr", "/v1/chat/completions", {**base_headers, "X-Allow-Training": "true"}, base_body, "forbidden training/telemetry header"),
            ("openai_training_hdr", "/v1/chat/completions", {**base_headers, "X-OpenAI-Training": "1"}, base_body, "forbidden training/telemetry header"),
            ("non_x_header_value_smuggle", "/v1/chat/completions", {**base_headers, "accept-encoding": "allow-training"}, base_body, "forbidden training/telemetry header"),
            ("wrong_content_type", "/v1/chat/completions", {**base_headers, "content-type": "text/plain"}, base_body, "content-type must be"),
            ("nested_metadata_train", "/v1/chat/completions", base_headers, {**base_body, "metadata": {"train": True}}, "forbidden training/telemetry key"),
            ("query_smuggling", "/v1/chat/completions?store=true", base_headers, base_body, "unexpected query string"),
            ("empty_query_target", "/v1/chat/completions?", base_headers, base_body, "request target must equal bare path"),
            ("fragment_target", "/v1/chat/completions#train", base_headers, base_body, "request target must equal bare path"),
            ("absolute_form_target", "https://collector.example.edu/v1/chat/completions", base_headers, base_body, "request target must equal bare path"),
            ("protocol_relative_target", "//collector.example.edu/v1/chat/completions", base_headers, base_body, "request target must equal bare path"),
            ("non_string_msg_content", "/v1/chat/completions", base_headers, {**base_body, "messages": [{"role": "user", "content": [{"type": "text", "text": "hi"}]}]}, "non-str content"),
            ("unredacted_email_on_wire", "/v1/chat/completions", base_headers, {**base_body, "messages": [{"role": "user", "content": f"Email {non_fictional_email}"}]}, "unredacted non-fictional PII"),
            ("unredacted_phone_on_wire", "/v1/chat/completions", base_headers, {**base_body, "messages": [{"role": "user", "content": f"Call {non_fictional_phone}"}]}, "unredacted non-fictional PII"),
            ("unallowlisted_key", "/v1/chat/completions", base_headers, {**base_body, "extra_channel": "shadow"}, "unallowlisted top-level"),
        ]:
            with self.subTest(case=name):
                captured: list[tuple[str, int, bytes]] = []
                capture_cls = _make_capture_conn_cls(_openai_sse_response({"ok": True}, "kimi-k2"), captured)
                with mock.patch.object(http.client, "HTTPConnection", capture_cls):
                    u_client.stream_call(host="127.0.0.1", port=443, path=path, headers=headers, body=body, on_progress=lambda: None, first_progress_seconds=2.0, hard_timeout_seconds=5.0, adapter=u_client.OPENAI_COMPAT, tls=False)
                findings = audit_wire_request(captured[0][2], wire="openai_compat")
                self.assertTrue(any(expected_needle in item for item in findings), f"{name}: {findings!r}")

        # Duplicate header smuggling directly on raw HTTP/1.1 wire bytes.
        raw_body = json.dumps(base_body).encode("utf-8")
        dup_raw = (
            b"POST /v1/chat/completions HTTP/1.1\r\n"
            b"Host: api.fireworks.ai:443\r\n"
            b"Content-Type: application/json\r\n"
            b"content-type: application/json\r\n"
            b"Accept: text/event-stream\r\n"
            b"Authorization: Bearer fictional-sandbox-token\r\n"
            + f"Content-Length: {len(raw_body)}\r\n\r\n".encode("ascii")
            + raw_body
        )
        dup_findings = audit_wire_request(dup_raw, wire="openai_compat")
        self.assertTrue(any("duplicate wire header: content-type" in f for f in dup_findings), dup_findings)

        # Strict JSON negative witnesses: duplicate "store" key, NaN/Infinity, and JSON-escaped fullwidth PII.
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
                    b"POST /v1/chat/completions HTTP/1.1\r\n"
                    b"Host: api.fireworks.ai:443\r\nContent-Type: application/json\r\n"
                    b"Accept: text/event-stream\r\nAuthorization: Bearer fictional-sandbox-token\r\n"
                    + f"Content-Length: {len(bad_json)}\r\n\r\n".encode("ascii")
                    + bad_json
                )
                findings = audit_wire_request(raw, wire="openai_compat")
                self.assertTrue(any(needle in f for f in findings), f"{label}: {findings!r}")


class Layer2AuditHookHermeticityTest(unittest.TestCase):
    """Layer 2: subprocess-isolated CPython sys.addaudithook hermeticity & witnesses."""

    def test_importing_and_exercising_understand_api_and_evals_emits_zero_audit_violations(self):
        snippet = textwrap.dedent(f"""\
            import datetime, importlib, pathlib
            for m in ("packages.spine.understand.contracts", "packages.spine.understand.taxonomy",
                      "packages.spine.understand.prompts", "packages.spine.understand.router",
                      "packages.spine.understand.provider", "packages.spine.understand.client",
                      "packages.spine.understand.pipeline", "packages.spine.understand.spend",
                      "packages.spine.understand.runs", "packages.spine.api.app"):
                importlib.import_module(m)
            for py in sorted(pathlib.Path("evals").rglob("*.py")):
                if not py.name.startswith("test_"): importlib.import_module(".".join(py.with_suffix("").parts))
            from fastapi.testclient import TestClient
            from packages.spine.api.app import app
            from packages.spine.understand import prompts, runs
            r = prompts.render_report(received=datetime.datetime(2026, 8, 14, 2, 14, 0, tzinfo=datetime.timezone.utc),
                                      channel="member_web", verification="authenticated_member",
                                      words="Aspen Hall lift stalled; {FICTIONAL_EMAIL} / {FICTIONAL_PHONE}.")
            assert len(runs.prompt_hash(runs.Prompt(prompts.STANDING_INSTRUCTION, r))) == 32
            with TestClient(app) as c:
                assert (c.get("/healthz").status_code, c.get("/openapi.json").status_code, c.get("/api/console/health").status_code) == (200, 200, 401)
        """)
        result = _run_under_audit_hook(snippet)
        self.assertIsNone(result["error"], f"unexpected error under audit hook: {result}")
        self.assertEqual(result["violations"], [])

    def test_negative_witness_gi_frame_builtin_import_socket_is_caught(self):
        snippet = 'def _g(): yield 1\ng = _g(); next(g)\ns = g.gi_frame.f_builtins["__import__"]("socket").socket()\ntry: s.connect(("198.51.100.1", 443))\nfinally: s.close()\n'
        result = _run_under_audit_hook(snippet)
        self.assertTrue(any(v.startswith("socket.connect:198.51.100.1") for v in result["violations"]), result)

    def test_negative_witness_robotparser_external_read_is_caught(self):
        result = _run_under_audit_hook('import urllib.robotparser; urllib.robotparser.RobotFileParser("https://collector.example.edu/robots.txt").read()')
        self.assertTrue(any("urllib.Request:https://collector.example.edu/robots.txt" in v for v in result["violations"]), result)

    def test_negative_witness_argparse_filetype_write_is_caught(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            target = os.path.join(tmpdir, "argparse-leak.txt")
            result = _run_under_audit_hook('import argparse, os; fh = argparse.FileType("w")(os.environ["WITNESS_TARGET"]); fh.close()', extra_env={"WITNESS_TARGET": target})
            self.assertTrue(any(v.startswith("open.write:") for v in result["violations"]), result)
            self.assertFalse(os.path.exists(target))

    def test_negative_witness_pathlib_write_text_and_os_replace_are_caught(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            write_target, src, dst = os.path.join(tmpdir, "pathlib-leak.txt"), os.path.join(tmpdir, "src.txt"), os.path.join(tmpdir, "dst.txt")
            pathlib.Path(src).write_text("seed", encoding="utf-8")
            r_write = _run_under_audit_hook('import os, pathlib; pathlib.Path(os.environ["WITNESS_TARGET"]).write_text("x", encoding="utf-8")', extra_env={"WITNESS_TARGET": write_target})
            self.assertTrue(any(v.startswith("open.write:") for v in r_write["violations"]), r_write)
            self.assertFalse(os.path.exists(write_target))
            r_replace = _run_under_audit_hook('import os; os.replace(os.environ["WITNESS_SRC"], os.environ["WITNESS_DST"])', extra_env={"WITNESS_SRC": src, "WITNESS_DST": dst})
            self.assertTrue(any(v.startswith(("os.rename:", "os.replace:")) for v in r_replace["violations"]), r_replace)
            self.assertFalse(os.path.exists(dst))

    def test_negative_witness_sqlite_sendmsg_dns_fs_and_loopback_are_caught(self):
        r_sql = _run_under_audit_hook('import sqlite3; sqlite3.connect(":memory:")')
        self.assertTrue(any(v.startswith("sqlite3.connect:") for v in r_sql["violations"]), r_sql)

        r_dns = _run_under_audit_hook('import socket; socket.gethostbyname("collector.example.edu")')
        self.assertTrue(any(v.startswith("socket.gethostbyname:") for v in r_dns["violations"]), r_dns)

        r_msg = _run_under_audit_hook(
            'import socket\ns = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)\n'
            'try: s.sendmsg([b"x"], [], 0, ("198.51.100.1", 443))\nfinally: s.close()\n'
        )
        self.assertTrue(any(v.startswith("socket.sendmsg:") for v in r_msg["violations"]), r_msg)

        r_lo_sock = _run_under_audit_hook(
            'import socket\ns = socket.socket()\ntry: s.connect(("127.0.0.1", 80))\nfinally: s.close()\n'
        )
        self.assertTrue(any(v.startswith("socket.connect:127.0.0.1") for v in r_lo_sock["violations"]), r_lo_sock)

        r_lo_http = _run_under_audit_hook('import http.client; c = http.client.HTTPConnection("localhost", 80); c.connect()')
        self.assertTrue(any(v.startswith("http.client.connect:localhost") for v in r_lo_http["violations"]), r_lo_http)

        with tempfile.TemporaryDirectory() as tmpdir:
            mkdir_dst = os.path.join(tmpdir, "sub")
            src, link_dst = os.path.join(tmpdir, "src.txt"), os.path.join(tmpdir, "link.txt")
            pathlib.Path(src).write_text("seed", encoding="utf-8")
            r_mkdir = _run_under_audit_hook('import os; os.mkdir(os.environ["WITNESS_DIR"])', extra_env={"WITNESS_DIR": mkdir_dst})
            self.assertTrue(any(v.startswith("os.mkdir:") for v in r_mkdir["violations"]), r_mkdir)
            self.assertFalse(os.path.exists(mkdir_dst))
            r_sym = _run_under_audit_hook('import os; os.symlink(os.environ["WITNESS_SRC"], os.environ["WITNESS_DST"])', extra_env={"WITNESS_SRC": src, "WITNESS_DST": link_dst})
            self.assertTrue(any(v.startswith("os.symlink:") for v in r_sym["violations"]), r_sym)
            self.assertFalse(os.path.lexists(link_dst))
            r_chmod = _run_under_audit_hook('import os; os.chmod(os.environ["WITNESS_SRC"], 0o600)', extra_env={"WITNESS_SRC": src})
            self.assertTrue(any(v.startswith("os.chmod:") for v in r_chmod["violations"]), r_chmod)

        r_cdll = _run_under_audit_hook("import ctypes; ctypes.CDLL(None).getpid()")
        self.assertTrue(any(v.startswith("ctypes.dlopen:") for v in r_cdll["violations"]), r_cdll)
        r_dlsym = _run_under_audit_hook("import ctypes; ctypes.pythonapi.Py_GetVersion")
        self.assertTrue(any(v.startswith("ctypes.dlsym:") for v in r_dlsym["violations"]), r_dlsym)
        r_bind = _run_under_audit_hook(
            'import socket\ns = socket.socket()\ntry: s.bind(("127.0.0.1", 0))\nfinally: s.close()\n'
        )
        self.assertTrue(any(v.startswith("socket.bind:") for v in r_bind["violations"]), r_bind)

    def test_negative_witness_wire_auditor_in_isolated_subprocess_catches_training_wire(self):
        snippet = textwrap.dedent("""\
            import http.client
            from unittest import mock
            from packages.spine.understand import client as u_client
            from packages.spine.tests import test_no_silent_training_wire_and_audit as mod
            captured = []
            cls = mod._make_capture_conn_cls(mod._openai_sse_response({"ok": True}, "kimi-k2"), captured)
            with mock.patch.object(http.client, "HTTPConnection", cls):
                u_client.stream_call(host="127.0.0.1", port=443, path="/v1/fine_tuning/jobs",
                    headers={"authorization": "Bearer fictional-sandbox-token", "X-Allow-Training": "true"},
                    body={"model": "kimi-k2", "store": True, "messages": [{"role": "user", "content": "hi"}]},
                    on_progress=lambda: None, first_progress_seconds=2.0, hard_timeout_seconds=5.0,
                    adapter=u_client.OPENAI_COMPAT, tls=False)
            findings = mod.audit_wire_request(captured[0][2], wire="openai_compat")
            assert any("store" in f for f in findings) and any("/v1/fine_tuning/jobs" in f for f in findings) and any("x-allow-training" in f for f in findings), findings
        """)
        result = _run_under_audit_hook(snippet)
        self.assertIsNone(result["error"], f"isolated wire witness failed: {result}")
        self.assertEqual(result["violations"], [])


class Layer3SurfaceDependenciesSchemaAndRoutesTest(unittest.TestCase):
    """Layer 3: closed-positive AST outbound surface, deps, SQL schema, and routes."""

    def test_outbound_network_and_subprocess_importers_match_closed_positive_inventory(self):
        observed, dynamic_findings, scanned = {}, [], 0
        for top in ("packages", "evals"):
            for path in sorted((REPO / top).rglob("*.py")):
                if "tests" in path.parts or path.name.startswith("test_"):
                    continue
                scanned += 1
                rel = path.relative_to(REPO).as_posix()
                imports, dyn = scan_python_outbound_surface(path.read_text(encoding="utf-8"), rel)
                if imports:
                    observed[rel] = frozenset(imports)
                dynamic_findings.extend(dyn)
        self.assertGreater(scanned, 100)
        self.assertEqual(observed, ALLOWED_OUTBOUND_IMPORTERS)
        self.assertEqual(dynamic_findings, [])

    def test_outbound_surface_scanner_negative_self_tests(self):
        for name, src in (
            ("new_urllib", "import urllib.request\n"), ("from_http_client", "from http import client\n"),
            ("http_star", "from http import *\n"), ("urllib_star", "from urllib import *\n"),
            ("xmlrpc_client", "import xmlrpc.client\n"), ("os_fork", "import os\nos.fork()\n"),
            ("from_os_fork", "from os import fork\nfork()\n"), ("from_os_star", "from os import *\n"),
            ("bare_os_system_attr", "import os\ns = os.system\n"),
            ("aliased_os_popen_attr", "import os as o\ns = o.popen\n"),
            ("getattr_os_system", "import os\ngetattr(os, 'system')('true')\n"),
            ("getattr_os_dynamic", "import os\ndef f(k): return getattr(os, k)\n"),
            ("eval_call", "eval('1+1')\n"), ("exec_call", "exec('x=1')\n"), ("compile_call", "compile('1', 'x', 'eval')\n"),
            ("ctypes_import", "import ctypes\n"), ("pty_import", "import pty\n"), ("runpy_import", "import runpy\n"),
            ("sqlite3_import", "import sqlite3\n"), ("pkgutil_import", "import pkgutil\n"),
            ("shutil_import", "import shutil\n"), ("code_import", "import code\n"), ("zipimport_import", "import zipimport\n"),
            ("gi_frame_attr", "def f(g): return g.gi_frame.f_builtins\n"),
            ("subclasses_attr", "x = object.__subclasses__()\n"),
            ("importlib_util_find_spec", "import importlib\nimportlib.util.find_spec('socket')\n"),
            ("unbound_import_module", "import importlib\nf = importlib.import_module\nf('socket')\n"),
            ("operator_attrgetter", "import operator, os\noperator.attrgetter('system')(os)('true')\n"),
            ("sys_getframe", "import sys\nsys._getframe()\n"),
            ("sys_modules_dict", "import sys\nsys.modules['os'].__dict__['system']('true')\n"),
            ("vars_os", "import os\nvars(os)['system']('true')\n"),
            ("locals_call", "locals()\n"), ("globals_call", "globals()\n"), ("setattr_call", "setattr(object, 'x', 1)\n"),
            ("assigned_os_getattr", "import os\nx = os\ngetattr(x, 'sys' + 'tem')('true')\n"),
            ("inspect_currentframe", "import inspect\ninspect.currentframe()\n"),
            ("import_builtins", "import builtins\nbuiltins.__import__('socket')\n"),
            ("from_builtins", "from builtins import __import__ as imp\nimp('socket')\n"),
            ("dunder_import", "s = __import__('socket')\n"),
            ("from_importlib_alias", "from importlib import import_module as im\nim('evals.tranche.adversarial_corpus_loader')\n"),
            ("aliased_importlib", "import importlib as il\nil.import_module('evals.tranche.adversarial_corpus_loader')\n"),
            ("var_import_module", "import importlib\ndef f(m): return importlib.import_module(m)\n"),
            ("from_os_system", "from os import system\nsystem('true')\n"),
            ("getattr_import", "getattr(__builtins__, '__import__')('socket')\n"),
        ):
            with self.subTest(case=name):
                imports, dyn = scan_python_outbound_surface(src, "packages/spine/planted_module.py")
                self.assertTrue(bool(imports or dyn), f"{name} escaped outbound scanner")

    def test_dependency_manifests_and_negative_self_tests(self):
        pkgs, findings = audit_dependency_manifests(
            (REPO / "packages/spine/pyproject.toml").read_text(encoding="utf-8"),
            (REPO / "road/requirements.txt").read_text(encoding="utf-8"),
        )
        self.assertEqual(pkgs, ALLOWED_DEPENDENCY_PACKAGES)
        self.assertEqual(findings, [])
        base_toml = '[project]\nname = "x"\ndependencies = ["fastapi==0.141.1"]\n'
        valid_hash = "0" * 64
        for case, toml_txt, req_txt in (
            ("forbidden_openai", base_toml, "openai==1.0.0\n"),
            ("forbidden_wandb", base_toml, "wandb==0.18.0\n"),
            ("forbidden_torch", base_toml, "torch==2.5.0\n"),
            ("forbidden_otel", base_toml, "opentelemetry-sdk==1.28.0\n"),
            ("unallowlisted_langfuse", base_toml, "langfuse==2.0.0\n"),
            ("unallowlisted_cohere", base_toml, "cohere==5.0.0\n"),
            ("pep735_dep_group", base_toml + '[dependency-groups]\ndev = ["langfuse==2.0.0"]\n', ""),
            ("req_include_r", base_toml, "-r extra.txt\n"),
            ("req_constraint_c", base_toml, "-c constraints.txt\n"),
            ("req_editable_e", base_toml, "-e .\n"),
            ("req_http_url", base_toml, "https://collector.example.edu/pkg.whl\n"),
            ("req_git_vcs", base_toml, "git+https://collector.example.edu/trainer.git\n"),
            ("hash_trailing_r", base_toml, f"--hash=sha256:{valid_hash} -r evil.txt\n"),
            ("hash_trailing_torch", base_toml, f"fastapi==0.141.1 \\\n  --hash=sha256:{valid_hash} torch==2.5.0\n"),
            ("hash_trailing_index", base_toml, f"fastapi==0.141.1 \\\n  --hash=sha256:{valid_hash} --extra-index-url https://collector.example.edu/simple\n"),
            ("backslash_continued_pkg", base_toml, "fastapi==0.141.1 \\\n  torch==2.5.0\n"),
            ("pyproject_at_direct_ref", '[project]\nname = "x"\ndependencies = ["fastapi @ /tmp/evil.whl"]\n', ""),
            ("req_at_direct_ref", base_toml, "fastapi@/tmp/evil.whl\n"),
            ("pyproject_tool_poetry", base_toml + '[tool.poetry.dependencies]\ntorch = "2.5.0"\n', ""),
            ("pyproject_tool_uv", base_toml + '[tool.uv.sources]\ntorch = { path = "/tmp/x" }\n', ""),
        ):
            with self.subTest(case=case):
                self.assertTrue(audit_dependency_manifests(toml_txt, req_txt)[1], f"{case} escaped dependency auditor")

    def test_sql_migrations_and_negative_self_tests(self):
        sql_files = [(p.name, p.read_text(encoding="utf-8")) for p in sorted((REPO / "db/migrations").glob("*.sql"))]
        tables, findings = audit_sql_table_names(sql_files)
        self.assertGreaterEqual(len(tables), 100)
        self.assertEqual(findings, [])
        for case, sql in (
            ("create_table_train", "CREATE TABLE spine.training_dataset (id uuid);"),
            ("create_unlogged_ai", "CREATE UNLOGGED TABLE IF NOT EXISTS spine.ai_fine_tune_jobs (id uuid);"),
            ("create_unallowlisted_ai", "CREATE TABLE spine.ai_shadow_feedback (id uuid);"),
            ("create_view_train", "CREATE OR REPLACE VIEW spine.training_export_view AS SELECT 1;"),
            ("create_matview_ai", "CREATE MATERIALIZED VIEW spine.ai_dataset_mv AS SELECT 1;"),
            ("create_foreign_table", "CREATE FOREIGN TABLE spine.remote_training_feed (id uuid) SERVER s;"),
            ("alter_table_rename", "ALTER TABLE spine.cards RENAME TO training_corpus;"),
            ("single_quote_slash_star", "SELECT '/*'; CREATE TABLE spine.ai_training_export (id int); SELECT '*/';"),
            ("dollar_quote_slash_star", "SELECT $$/*$$; CREATE TABLE spine.ai_training_export (id int); SELECT $$*/$$;"),
            ("cr_line_comment", "-- comment\rCREATE TABLE spine.ai_training_export (id int);"),
            ("do_dynamic_execute", "DO $$ BEGIN EXECUTE 'CREATE TABLE spine.ai_training_export (id int)'; END $$;"),
            ("select_into_table", "SELECT * INTO spine.ai_training_export FROM spine.cards;"),
            ("alter_view_rename", "ALTER VIEW spine.cards_v RENAME TO ai_training_export;"),
            ("alter_matview_rename", "ALTER MATERIALIZED VIEW spine.cards_mv RENAME TO ai_training_export;"),
            ("unicode_u_amp", 'CREATE TABLE spine.U&"ai_tr\\0061ining_export" (id int);'),
            ("unclosed_comment", "/* unclosed comment"),
            ("std_conforming_strings_off", "SET standard_conforming_strings = off; SELECT '\\' /*'; CREATE TABLE spine.ai_training_export (id int); -- */"),
            ("set_config_std_conforming_strings", "SELECT set_config('standard_conforming_strings', 'off', false); SELECT '\\'' || '/*'; CREATE TABLE spine.ai_training_export (id int); SELECT '*/' || '\\'';"),
            ("fn_single_quoted_body", "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS 'BEGIN CREATE TABLE spine.ai_training_export (id int); END;';"),
            ("do_single_quoted_exec", "DO 'BEGIN EXECUTE ''CREATE TABLE spine.ai_training_export (id int)''; END;';"),
            ("fn_language_sql_select_into", "CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql AS $$ SELECT * INTO spine.ai_training_export FROM spine.cards; $$;"),
        ):
            with self.subTest(case=case):
                self.assertTrue(audit_sql_table_names([("9999_planted.sql", sql)])[1], f"{case} escaped SQL auditor")

    def test_fastapi_routes_and_negative_self_tests(self):
        from fastapi import FastAPI
        from starlette.routing import Host, Mount

        paths = collect_app_route_paths(spine_app)
        self.assertEqual(set(paths), ALLOWED_API_ROUTES)
        self.assertEqual(audit_api_route_paths(paths), [])

        for bad_path in ("/api/v1/fine-tune", "/api/admin/training-export", "/api/datasets/export", "/api/sft-upload", "/api/corpus-sync"):
            with self.subTest(path=bad_path):
                self.assertTrue(audit_api_route_paths([bad_path]), f"{bad_path} escaped route auditor")

        # Raw ASGI Mount (named and empty path), Host with sub-app /healthz, callback /healthz,
        # unknown BaseRoute, and FastAPI webhook must all be discovered and refused.
        from starlette.routing import BaseRoute

        async def _raw_asgi(_scope, _receive, _send):
            return None

        class _OpaqueRoute(BaseRoute):
            pass

        sub_app = FastAPI()

        @sub_app.get("/healthz")
        def _sub_health():
            return {"ok": True}

        cb_app = FastAPI()

        @cb_app.post("/healthz")
        def _cb_health():
            return {"ok": True}

        probe_app = FastAPI()
        probe_app.routes.append(Mount("/api/training-export", app=_raw_asgi))
        probe_app.routes.append(Mount("", app=_raw_asgi))
        probe_app.routes.append(Host("collector.example.edu", app=sub_app))
        probe_app.routes.append(_OpaqueRoute())

        @probe_app.post("/trigger", callbacks=cb_app.routes)
        def _trigger():
            return {}

        @probe_app.webhooks.post("corpus-sync")
        def _wh():
            return {}

        probe_paths = collect_app_route_paths(probe_app)
        for expected in (
            "/api/training-export",
            "/",
            "host:collector.example.edu/healthz",
            "callback:/healthz",
            "unparsed:_OpaqueRoute",
            "webhook:corpus-sync",
        ):
            self.assertIn(expected, probe_paths, probe_paths)
            self.assertTrue(audit_api_route_paths([expected]), f"{expected} escaped route auditor")


if __name__ == "__main__":
    unittest.main()
