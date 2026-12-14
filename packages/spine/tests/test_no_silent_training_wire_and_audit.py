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
        headers.append((name.lower(), value.lstrip(" \t")))
    split = urlsplit(parts[1])
    return {"method": parts[0], "target": parts[1], "path": split.path, "query": split.query, "headers": headers, "body_bytes": body_bytes}


def audit_wire_request(raw_bytes: bytes, *, wire: str) -> list[str]:
    """Closed-positive auditor over raw HTTP/1.1 provider wire bytes."""
    violations: list[str] = []
    req = parse_raw_http_request(raw_bytes)
    if req["method"] != "POST":
        violations.append(f"non-POST method: {req['method']}")
    if req["query"]:
        violations.append(f"unexpected query string on provider wire: {req['query']}")
    path_lower = req["path"].lower()
    violations.extend(f"forbidden training/upload/eval path: {req['path']}" for frag in FORBIDDEN_PATH_FRAGMENTS if frag in path_lower)
    if req["path"] not in ALLOWED_PROVIDER_PATHS:
        violations.append(f"unallowlisted provider path: {req['path']}")

    allowed_headers = ALLOWED_WIRE_HEADERS[wire]
    for name, value in req["headers"]:
        violations.extend(
            f"forbidden training/telemetry header: {name}"
            for tok in FORBIDDEN_HEADER_TOKENS if tok in name or (name.startswith("x-") and tok in value.lower())
        )
        if name not in allowed_headers:
            violations.append(f"unallowlisted wire header for {wire}: {name}")
        if name == "content-length" and value != str(len(req["body_bytes"])):
            violations.append(f"content-length mismatch: {value!r} != {len(req['body_bytes'])}")

    try:
        body = json.loads(req["body_bytes"].decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        return violations + [f"wire body is not valid UTF-8 JSON: {type(exc).__name__}"]
    if not isinstance(body, dict):
        return violations + ["wire JSON body must be an object"]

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

    _walk_json(body, "")
    messages = body.get("messages")
    if not isinstance(messages, list) or not messages:
        violations.append("messages must be a non-empty list")
    else:
        for idx, msg in enumerate(messages):
            if not isinstance(msg, dict) or set(msg.keys()) != {"role", "content"} or msg.get("role") not in {"system", "user"}:
                violations.append(f"messages[{idx}] has unexpected shape or role")
    return violations


# ── Layer 2: Subprocess-isolated CPython sys.addaudithook harness ─────────────

_AUDIT_HARNESS = textwrap.dedent("""\
    import json, os, sys
    from urllib.parse import urlsplit
    WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND
    LOOPBACK = frozenset({"127.0.0.1", "::1", "localhost"})
    BLOCKED = frozenset({
        "subprocess.Popen", "os.system", "os.posix_spawn", "os.exec", "os.fork",
        "os.replace", "os.rename", "os.remove", "os.unlink", "os.truncate",
        "shutil.copyfile", "shutil.move", "shutil.rmtree",
    })
    violations = []

    def _audit_hook(event, args):
        hit = None
        if event in ("socket.connect", "socket.sendto", "http.client.connect"):
            raw = args[1] if len(args) > 1 else ""
            host = str(raw[0]) if isinstance(raw, tuple) and raw else str(raw)
            if host not in LOOPBACK: hit = f"{event}:{host}"
        elif event == "socket.getaddrinfo":
            host = str(args[0]) if args else ""
            if host and host not in LOOPBACK: hit = f"socket.getaddrinfo:{host}"
        elif event == "urllib.Request":
            url = str(args[0]) if args else ""
            if (urlsplit(url).hostname or "").lower() not in LOOPBACK: hit = f"urllib.Request:{url}"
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
    "packages/spine/proof/tsa.py": frozenset({"subprocess", "urllib.request"}), "packages/spine/proof/verify.py": frozenset({"subprocess"}),
    "packages/spine/store/anchor.py": frozenset({"subprocess"}), "packages/spine/understand/client.py": frozenset({"http.client", "socket"}),
    "packages/spine/worker.py": frozenset({"subprocess"}),
}
ALLOWED_DYNAMIC_IMPORTS = frozenset({("evals/tranche/adversarial_eval.py", "evals.tranche.adversarial_corpus_loader")})
_NET_OR_PROC_ROOTS = frozenset({"socket", "ssl", "subprocess", "httpx", "requests", "aiohttp", "urllib3"})
_NET_SUBMODS = frozenset({"http.client", "urllib.request", "urllib.robotparser"})
_DANGEROUS_OS_CALLS = frozenset({
    "system", "popen", "posix_spawn", "posix_spawnp", "execl", "execle", "execlp", "execlpe",
    "execv", "execve", "execvp", "execvpe", "spawnl", "spawnle", "spawnlp", "spawnlpe",
    "spawnv", "spawnve", "spawnvp", "spawnvpe",
})
FORBIDDEN_DEPENDENCY_PACKAGES = frozenset({
    "torch", "tensorflow", "jax", "transformers", "peft", "trl", "wandb", "mlflow", "posthog",
    "sentry", "sentry-sdk", "opentelemetry", "opentelemetry-api", "opentelemetry-sdk",
    "segment", "segment-analytics-python", "mixpanel", "amplitude", "openai", "anthropic",
    "google-genai", "boto3", "litellm", "langchain", "deepspeed", "accelerate", "datasets",
    "tensorboard", "comet-ml", "neptune", "datadog",
})
FORBIDDEN_DEP_PREFIXES = ("opentelemetry-", "sentry-", "tensorflow-", "torch-", "google-genai-")
ALLOWED_AI_SQL_TABLES = frozenset({"spine.ai_runs", "spine.ai_model_routing", "spine.ai_model_prices", "spine.ai_prose"})
FORBIDDEN_SQL_TABLE_TOKENS = (
    "train", "finetune", "fine_tune", "dataset", "telemetry",
    "model_weight", "model_export", "bulk_export", "eval_export", "feedback_export",
)
ALLOWED_EXPORT_ROUTES = frozenset({"/api/console/cards/{card_id}/export"})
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
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(h for a in node.names if (h := _classify_imported_module(a.name)))
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            hit = _classify_imported_module(mod) if mod not in {"http", "urllib"} else None
            if hit:
                imports.add(hit)
            elif mod == "http":
                imports.update("http.client" for a in node.names if a.name == "client")
            elif mod == "urllib":
                imports.update(f"urllib.{a.name}" for a in node.names if a.name in {"request", "robotparser"})
            elif mod == "os":
                dynamic_findings.extend(f"{rel_path}:{node.lineno}:from os import {a.name}" for a in node.names if a.name in _DANGEROUS_OS_CALLS)
        elif isinstance(node, ast.Call):
            fn = node.func
            if isinstance(fn, ast.Name) and fn.id == "__import__":
                dynamic_findings.append(f"{rel_path}:{node.lineno}:__import__")
            elif isinstance(fn, ast.Attribute) and fn.attr in ({"__import__"} | _DANGEROUS_OS_CALLS):
                dynamic_findings.append(f"{rel_path}:{node.lineno}:{fn.attr}")
            elif (isinstance(fn, ast.Name) and fn.id == "import_module") or (isinstance(fn, ast.Attribute) and fn.attr == "import_module"):
                arg0 = node.args[0] if node.args else None
                target = arg0.value if isinstance(arg0, ast.Constant) and isinstance(arg0.value, str) else None
                if target is None or (rel_path, target) not in ALLOWED_DYNAMIC_IMPORTS:
                    dynamic_findings.append(f"{rel_path}:{node.lineno}:import_module({target!r})")
            elif isinstance(fn, ast.Name) and fn.id == "getattr" and len(node.args) >= 2 and isinstance(node.args[1], ast.Constant) and node.args[1].value == "__import__":
                dynamic_findings.append(f"{rel_path}:{node.lineno}:getattr(__import__)")
        elif isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant) and node.slice.value == "__import__":
            dynamic_findings.append(f"{rel_path}:{node.lineno}:subscript[__import__]")
    return imports, dynamic_findings


def _normalize_pkg_name(raw: str) -> str:
    return re.sub(r"[-_.]+", "-", re.split(r"[<>=!~;\[\s@]", raw, maxsplit=1)[0]).lower()


def audit_dependency_manifests(pyproject_text: str, requirements_text: str) -> tuple[set[str], list[str]]:
    doc = tomllib.loads(pyproject_text)
    project = doc.get("project") or {}
    raw_deps = list(project.get("dependencies") or []) + list((doc.get("build-system") or {}).get("requires") or [])
    for group_deps in (project.get("optional-dependencies") or {}).values():
        raw_deps.extend(group_deps)
    pkgs = {_normalize_pkg_name(d) for d in raw_deps}
    for raw_line in requirements_text.splitlines():
        line = raw_line.split("#", 1)[0].lstrip(" \t")
        if line and not line.startswith("-"):
            pkgs.add(_normalize_pkg_name(line))
    pkgs.discard("")
    return pkgs, sorted(p for p in pkgs if p in FORBIDDEN_DEPENDENCY_PACKAGES or p.startswith(FORBIDDEN_DEP_PREFIXES))


def audit_sql_table_names(sql_sources: list[tuple[str, str]]) -> tuple[list[str], list[str]]:
    tables, findings = [], []
    pattern = re.compile(r"\bCREATE\s+(?:(?:UNLOGGED|TEMP|TEMPORARY)\s+)?TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?([A-Za-z0-9_.\"]+)", re.IGNORECASE)
    for filename, text in sql_sources:
        cleaned = re.sub(r"--[^\n]*", " ", re.sub(r"/\*.*?\*/", " ", text, flags=re.DOTALL))
        for match in pattern.finditer(cleaned):
            tname = match.group(1).replace('"', "").lower()
            tables.append(tname)
            findings.extend(f"{filename}:{tname} matches {tok!r}" for tok in FORBIDDEN_SQL_TABLE_TOKENS if tok in tname)
            if (".ai_" in tname or tname.startswith("ai_")) and tname not in ALLOWED_AI_SQL_TABLES:
                findings.append(f"{filename}:{tname} is an unallowlisted ai_* table")
    return tables, findings


def collect_app_route_paths(routes, prefix: str = "") -> list[str]:
    paths: list[str] = []
    for route in routes:
        if hasattr(route, "original_router"):
            sub_prefix = getattr(getattr(route, "include_context", None), "prefix", "") or ""
            paths.extend(collect_app_route_paths(route.original_router.routes, prefix + sub_prefix))
        elif hasattr(route, "routes") and hasattr(route, "path"):
            paths.extend(collect_app_route_paths(route.routes, prefix + route.path))
        elif hasattr(route, "path"):
            paths.append(prefix + route.path)
    return sorted(set(paths))


def audit_api_route_paths(paths: list[str]) -> list[str]:
    findings: list[str] = []
    for path in paths:
        lower = path.lower()
        findings.extend(f"forbidden training/telemetry route: {path}" for tok in FORBIDDEN_ROUTE_TOKENS if tok in lower)
        if "export" in lower and path not in ALLOWED_EXPORT_ROUTES:
            findings.append(f"unallowlisted export route: {path}")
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
            ("nested_metadata_train", "/v1/chat/completions", base_headers, {**base_body, "metadata": {"train": True}}, "forbidden training/telemetry key"),
            ("query_smuggling", "/v1/chat/completions?store=true", base_headers, base_body, "unexpected query string"),
            ("unallowlisted_key", "/v1/chat/completions", base_headers, {**base_body, "extra_channel": "shadow"}, "unallowlisted top-level"),
        ]:
            with self.subTest(case=name):
                captured: list[tuple[str, int, bytes]] = []
                capture_cls = _make_capture_conn_cls(_openai_sse_response({"ok": True}, "kimi-k2"), captured)
                with mock.patch.object(http.client, "HTTPConnection", capture_cls):
                    u_client.stream_call(host="127.0.0.1", port=443, path=path, headers=headers, body=body, on_progress=lambda: None, first_progress_seconds=2.0, hard_timeout_seconds=5.0, adapter=u_client.OPENAI_COMPAT, tls=False)
                findings = audit_wire_request(captured[0][2], wire="openai_compat")
                self.assertTrue(any(expected_needle in item for item in findings), f"{name}: {findings!r}")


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
            ("dunder_import", "s = __import__('socket')\n"), ("from_importlib", "from importlib import import_module\nimport_module('httpx')\n"),
            ("var_import_module", "import importlib\ndef f(m): return importlib.import_module(m)\n"),
            ("from_os_system", "from os import system\nsystem('true')\n"), ("getattr_import", "getattr(__builtins__, '__import__')('socket')\n"),
        ):
            with self.subTest(case=name):
                imports, dyn = scan_python_outbound_surface(src, "packages/spine/planted_module.py")
                self.assertTrue(bool(imports or dyn), f"{name} escaped outbound scanner")

    def test_dependency_manifests_and_negative_self_tests(self):
        pkgs, forbidden = audit_dependency_manifests(
            (REPO / "packages/spine/pyproject.toml").read_text(encoding="utf-8"),
            (REPO / "road/requirements.txt").read_text(encoding="utf-8"),
        )
        self.assertGreaterEqual(len(pkgs), 20)
        self.assertTrue({"fastapi", "psycopg"} <= pkgs)
        self.assertEqual(forbidden, [])
        base_toml = '[project]\nname = "x"\ndependencies = ["fastapi==0.141.1"]\n'
        for pkg_line in ("openai==1.0.0", "wandb==0.18.0", "torch==2.5.0", "opentelemetry-sdk==1.28.0"):
            with self.subTest(pkg=pkg_line):
                self.assertEqual(len(audit_dependency_manifests(base_toml, f"{pkg_line}\n")[1]), 1)

    def test_sql_migrations_and_negative_self_tests(self):
        sql_files = [(p.name, p.read_text(encoding="utf-8")) for p in sorted((REPO / "db/migrations").glob("*.sql"))]
        tables, findings = audit_sql_table_names(sql_files)
        self.assertGreaterEqual(len(tables), 80)
        self.assertEqual(findings, [])
        for sql in ("CREATE TABLE spine.training_dataset (id uuid);", "CREATE UNLOGGED TABLE IF NOT EXISTS spine.ai_fine_tune_jobs (id uuid);", "CREATE TABLE spine.ai_shadow_feedback (id uuid);"):
            with self.subTest(sql=sql):
                self.assertTrue(audit_sql_table_names([("9999_planted.sql", sql)])[1])

    def test_fastapi_routes_and_negative_self_tests(self):
        paths = collect_app_route_paths(spine_app.routes)
        self.assertGreaterEqual(len(paths), 70)
        self.assertTrue({"/api/console/cards/{card_id}/export", "/ask"} <= set(paths))
        self.assertEqual(audit_api_route_paths(paths), [])
        for bad_path in ("/api/v1/fine-tune", "/api/admin/training-export", "/api/datasets/export"):
            with self.subTest(path=bad_path):
                self.assertTrue(audit_api_route_paths([bad_path]))


if __name__ == "__main__":
    unittest.main()
