"""PERSON-DATA NEVER TRAINS A SHARED MODEL SILENTLY (3_Engineering.md §7).

Guards the promise with zero database dependency (`road/suite.py --no-database`,
`road/check-fast`) across four fail-closed layers plus runtime wire-payload
verification and a mutation kill-table:

  * **Invariant A (Whole-Codebase Python AST & Frontend Guard):**
    Scans every non-test Python module in `packages/spine/` and `evals/` via
    `ast` (resolving imports, aliases, local imports, `importlib.import_module`
    / `__import__`, attribute chains, `getattr`, string concatenations,
    f-strings, `%`/`.format`/`"".join`, local string bindings, dict literals,
    subscript mutations, and call kwargs) and every non-test TS/TSX/JS/MJS file
    in `web/src/` to prove ZERO references to ML training/fine-tuning/RLHF/
    telemetry libraries, provider fine-tuning/file-upload/batch-training/eval
    endpoints or SDK calls, or opt-in training/data-retention payload flags and
    headers.
  * **Invariant B (Closed Outbound Model-Call & Network Surface Audit):**
    Audits EVERY outbound HTTP / socket / model-call site in non-test
    `packages/spine/` and `evals/` against an explicit closed allowlist:
      - Only `packages/spine/understand/client.py` may hold `http.client` /
        `socket` for model calls; only `packages/spine/understand/provider.py`
        may invoke `stream_call`; only `packages/spine/understand/router.py`
        defines `PROVIDERS` and builds live provider calls.
      - Non-model outbound sockets/HTTP are closed to the audited four modules
        (`api/oidc.py`, `proof/tsa.py`, `notify/wire_transport.py` loopback,
        `operations/alert_port.py` `AF_UNIX`) and `evals/tranche/canary62.py`
        (models-list GET probe). Any unallowlisted outbound HTTP/socket client
        or shell HTTP invocation (`curl`/`wget`) fails closed.
      - Every `router.PROVIDERS` entry and live `make_anthropic_call` /
        `make_openai_compat_call` / `build_call` wire payload is verified both
        statically and at runtime (with mocked transport, no network) to target
        ONLY the closed inference endpoint allowlist (`/v1/messages`,
        `/v1/chat/completions`, `/inference/v1/chat/completions`) with ZERO
        `store=True`, training, or retention flags/headers, while `pipeline.py`
        continues to gate outbound prompts through `assert_no_person_data`.
  * **Invariant C (Dependency & Lockfile Guard):**
    Parses `packages/spine/pyproject.toml`, `road/requirements.txt`,
    `Dockerfile`, `web/package.json`, and `web/package-lock.json` to prove ZERO
    ML training, fine-tuning, RLHF, experiment-tracking, model-telemetry, or
    unreviewed LLM-provider SDK dependencies are declared or locked.
  * **Invariant D (No Person-Data Dataset Export / Dump Script):**
    Verifies no non-test module in `packages/spine/` writes person-data tables
    (`spine.reports`, `spine.member_contacts`, `spine.memberships`,
    `spine.ai_prose`, `spine.record_requests`) — or any dataset export — to
    JSONL, NDJSON, Parquet, Arrow, Feather, TFRecord, HuggingFace `Dataset`, or
    CSV training dump formats.

WHAT THIS GUARD CANNOT PROVE (disclosed honestly, never papered over):
  * External provider terms-of-service or contractual zero-data-retention (ZDR)
    agreements enforced outside this codebase (e.g. `router.py` notes Moonshot
    is T0-fictional only because it trains on inputs by default without a
    written agreement; live vendor covenants remain an operational/legal gate).
  * Arbitrary runtime code execution (`exec`/`eval` on external input, C
    extensions, or deployment-time sidecars outside this repository).

Fictional data only (`example.edu`). No database (`db_util`) is imported.
"""
from __future__ import annotations

import ast
import json
import os
import pathlib
import re
import sys
import tempfile
import tomllib
import unittest
from unittest import mock

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from packages.spine.understand import client as understand_client  # noqa: E402
from packages.spine.understand import provider as understand_provider  # noqa: E402
from packages.spine.understand import router as understand_router  # noqa: E402
from packages.spine.understand.runs import Prompt  # noqa: E402


# ── Invariant A vocabularies ──────────────────────────────────────────────────

#: Python ML / training / fine-tuning / RLHF / dataset / telemetry / SDK roots.
BANNED_PY_LIBRARIES: frozenset[str] = frozenset({
    "torch",
    "torchvision",
    "torchaudio",
    "tensorflow",
    "tf",
    "keras",
    "jax",
    "flax",
    "optax",
    "transformers",
    "peft",
    "trl",
    "accelerate",
    "datasets",
    "deepspeed",
    "lightning",
    "pytorch_lightning",
    "sklearn",
    "scikit_learn",
    "xgboost",
    "lightgbm",
    "catboost",
    "wandb",
    "mlflow",
    "neptune",
    "comet_ml",
    "tensorboard",
    "langsmith",
    "langfuse",
    "helicone",
    "braintrust",
    "posthog",
    "openai",
    "anthropic",
    "google.generativeai",
    "google.genai",
    "vertexai",
    "sagemaker",
    "boto3",
    "ray",
    "vllm",
    "bitsandbytes",
    "unsloth",
    "axolotl",
    "litellm",
    "dspy",
    "huggingface_hub",
    "onnxruntime",
    "pyarrow",
    "fastparquet",
    "feather",
    "polars",
    "pandas",
    "jsonlines",
})

#: Normalized (PEP 503 lower-case `-` -> `_`) package names banned in Python
#: manifests (`pyproject.toml`, `road/requirements.txt`, `Dockerfile`).
BANNED_PY_DEPS: frozenset[str] = frozenset({
    name.split(".", 1)[0].replace("-", "_") for name in BANNED_PY_LIBRARIES
} | {
    "scikit_learn",
    "pytorch_lightning",
    "google_generativeai",
    "google_genai",
    "google_cloud_aiplatform",
    "comet_ml",
    "huggingface_hub",
    "tensorboardx",
    "keras_core",
    "tf_keras",
    "evaluate",
    "openrlhf",
    "trlx",
})

#: Banned JS/TS ML / training / telemetry / LLM SDK packages (`web/`).
BANNED_JS_PACKAGES: frozenset[str] = frozenset({
    "posthog-js",
    "posthog-node",
    "posthog",
    "langfuse",
    "langfuse-web",
    "langfuse-core",
    "langsmith",
    "helicone",
    "@helicone/helicone",
    "braintrust",
    "wandb",
    "mlflow",
    "@tensorflow/tfjs",
    "@tensorflow/tfjs-node",
    "onnxruntime-web",
    "onnxruntime-node",
    "@xenova/transformers",
    "@huggingface/transformers",
    "@huggingface/inference",
    "openai",
    "@anthropic-ai/sdk",
    "@google/generative-ai",
    "@google/genai",
    "mixpanel-browser",
    "@amplitude/analytics-browser",
    "@segment/analytics-next",
    "@sentry/browser",
    "@sentry/react",
})

#: Fine-tuning / training / file-upload / batch / eval / feedback URL fragments.
BANNED_ENDPOINT_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("fine-tuning endpoint", re.compile(
        r"/v\d+/fine[_-]tun(?:ing|es?)\b|/fine[_-]tun(?:ing|es?)\b|/finetun(?:e|ing)\b",
        re.IGNORECASE)),
    ("provider file-upload endpoint", re.compile(
        r"/v\d+/files(?:/|$|\?|[\"'])|/files/upload\b|/v\d+/uploads\b",
        re.IGNORECASE)),
    ("provider batch endpoint", re.compile(
        r"/v\d+/(?:messages/)?batches\b",
        re.IGNORECASE)),
    ("tuned-model endpoint", re.compile(
        r"/tunedmodels\b|/tuningjobs\b",
        re.IGNORECASE)),
    ("provider training endpoint", re.compile(
        r"/v\d+/training(?:_jobs|s)?\b|/training[_-]jobs\b|/train[_-]model\b",
        re.IGNORECASE)),
    ("provider eval/feedback training endpoint", re.compile(
        r"/v\d+/(?:evals|feedback)\b",
        re.IGNORECASE)),
)

#: Banned JS/TS outbound telemetry/provider hosts (browser code must talk only
#: to our own `/api/*` backend, never directly to LLM or telemetry hosts).
BANNED_JS_HOSTS: tuple[str, ...] = (
    "api.openai.com",
    "api.anthropic.com",
    "api.fireworks.ai",
    "api.moonshot.ai",
    "generativelanguage.googleapis.com",
    "us.i.posthog.com",
    "eu.i.posthog.com",
    "app.posthog.com",
    "cloud.langfuse.com",
    "api.smith.langchain.com",
    "oai.helicone.ai",
    "api.wandb.ai",
    "api.braintrust.dev",
)

#: SDK dotted attribute suffixes that invoke fine-tuning / file-upload / batch
#: training / RLHF / dataset upload operations.
BANNED_ATTR_CHAINS: tuple[str, ...] = (
    "fine_tuning.jobs",
    "fine_tuning.create",
    "fine_tunes.create",
    "files.create",
    "files.upload",
    "batches.create",
    "tuning_jobs.create",
    "create_tuned_model",
    "createtunedmodel",
    "dataset.from_dict",
    "dataset.from_list",
    "dataset.from_pandas",
    "dataset.from_generator",
    "dataset.from_sql",
    "dataset.from_json",
    "write_parquet",
    "to_parquet",
    "write_feather",
    "to_feather",
    "write_ipc",
    "save_to_disk",
    "push_to_hub",
    "tfrecordwriter",
)

#: Exact identifier tokens (after splitting snake_case and CamelCase) that name
#: training / fine-tuning / RLHF / LoRA / SFT / DPO operations. Segment matching
#: ensures words like `explorable` never false-positive on `lora`.
BANNED_IDENTIFIER_TOKENS: frozenset[str] = frozenset({
    "rlhf",
    "sft",
    "dpo",
    "lora",
    "qlora",
    "peft",
    "finetune",
    "finetuning",
    "sfttrainer",
    "dpotrainer",
    "ppotrainer",
    "rlhftrainer",
    "loraconfig",
    "createtunedmodel",
})

#: Whole snake/lower identifier names banned in definitions, calls, or attrs.
BANNED_FULL_IDENTIFIERS: frozenset[str] = frozenset({
    "fine_tune",
    "fine_tuning",
    "fine_tunes",
    "train_model",
    "fit_model",
    "finetune_model",
    "start_training",
    "submit_training_job",
    "upload_training_data",
    "export_training_data",
    "create_tuned_model",
    "createtunedmodel",
    "write_parquet",
    "to_parquet",
    "write_feather",
    "to_feather",
    "write_ipc",
    "save_to_disk",
    "push_to_hub",
    "tfrecordwriter",
})

#: Payload / kwarg keys that opt into training, fine-tuning, or data sharing.
BANNED_TRAINING_KEYS: frozenset[str] = frozenset({
    "training_file",
    "validation_file",
    "allow_training",
    "train_on_data",
    "opt_in_training",
    "telemetry_opt_in",
    "share_data_for_training",
    "enable_training",
    "data_sharing_opt_in",
    "log_prompts",
    "retain_data_for_training",
})

#: Headers (lowercased) that opt into provider storage, sharing, or telemetry.
BANNED_TRAINING_HEADERS: frozenset[str] = frozenset({
    "x-stainless-store",
    "x-openai-data-sharing",
    "x-anthropic-allow-training",
    "x-allow-training",
    "x-train-on-data",
    "x-opt-in-training",
    "x-telemetry-opt-in",
    "x-data-sharing",
    "x-data-retention",
    "helicone-auth",
    "langfuse-public-key",
    "langsmith-api-key",
})

#: `purpose` values that upload data for fine-tuning / batch training / evals.
BANNED_PURPOSE_VALUES: frozenset[str] = frozenset({
    "fine-tune",
    "fine_tune",
    "fine-tune-results",
    "batch",
    "evals",
    "assistants",
    "user_data",
})

# ── Invariant B: Closed outbound network & model-call allowlists ──────────────

#: Outbound network library roots forbidden outside `ALLOWED_OUTBOUND_MODULES`.
OUTBOUND_NETWORK_MODULES: frozenset[str] = frozenset({
    "http.client",
    "urllib.request",
    "socket",
    "httpx",
    "requests",
    "aiohttp",
    "urllib3",
    "grpc",
    "websockets",
    "websocket",
    "smtplib",
    "ftplib",
})

#: Pure stdlib parser helpers in `urllib.request` that perform ZERO network I/O.
PURE_URLLIB_HELPERS: frozenset[str] = frozenset({
    "parse_http_list",
    "parse_keqv_list",
})

#: Exact closed map of non-test `packages/spine/` modules permitted to import
#: outbound network primitives, mapped to the ONLY network module(s) allowed.
ALLOWED_SPINE_OUTBOUND_MODULES: dict[str, frozenset[str]] = {
    "packages/spine/understand/client.py": frozenset({"http.client", "socket"}),
    "packages/spine/api/oidc.py": frozenset({"urllib.request"}),
    "packages/spine/proof/tsa.py": frozenset({"urllib.request"}),
    "packages/spine/notify/wire_transport.py": frozenset({"socket"}),
    "packages/spine/operations/alert_port.py": frozenset({"socket"}),
}

#: Exact closed map of non-test `evals/` modules permitted to import outbound
#: network primitives (`canary62.py` does a GET `/inference/v1/models` check).
ALLOWED_EVALS_OUTBOUND_MODULES: dict[str, frozenset[str]] = {
    "evals/tranche/canary62.py": frozenset({"urllib.request"}),
}

#: Only `packages/spine/understand/provider.py` may invoke `stream_call`.
ALLOWED_STREAM_CALL_CALLERS: frozenset[str] = frozenset({
    "packages/spine/understand/provider.py",
})

#: Only `packages/spine/understand/router.py` may build provider callables from
#: `make_anthropic_call` / `make_openai_compat_call`.
ALLOWED_PROVIDER_FACTORY_CALLERS: frozenset[str] = frozenset({
    "packages/spine/understand/router.py",
})

#: Closed inference endpoint paths permitted for model calls.
ALLOWED_MODEL_INFERENCE_PATHS: frozenset[str] = frozenset({
    "/v1/messages",
    "/v1/chat/completions",
    "/inference/v1/chat/completions",
})

#: Exact audited `router.PROVIDERS` registry specs (host, port, path, wire).
ALLOWED_PROVIDER_SPECS: dict[str, tuple[str, int, str, str]] = {
    "anthropic": ("api.anthropic.com", 443, "/v1/messages", "anthropic"),
    "moonshot": ("api.moonshot.ai", 443, "/v1/chat/completions", "openai_compat"),
    "fireworks": ("api.fireworks.ai", 443, "/inference/v1/chat/completions", "openai_compat"),
}

#: Minimal allowed JSON body keys for Anthropic & OpenAI-compat inference calls.
ALLOWED_ANTHROPIC_BODY_KEYS: frozenset[str] = frozenset({
    "model", "max_tokens", "stream", "messages", "system",
})
ALLOWED_OPENAI_COMPAT_BODY_KEYS: frozenset[str] = frozenset({
    "model", "max_completion_tokens", "stream", "stream_options",
    "messages", "reasoning_effort",
})

#: Shell HTTP clients forbidden inside `subprocess` calls in `packages/spine/`.
SHELL_HTTP_BINARIES: frozenset[str] = frozenset({
    "curl", "wget", "http", "httpie", "xh", "nc", "ncat",
})

# ── Invariant D: Person-data tables & dataset export primitives ───────────────

PERSON_DATA_TABLES: tuple[str, ...] = (
    "spine.reports",
    "spine.member_contacts",
    "spine.memberships",
    "spine.ai_prose",
    "spine.record_requests",
)

DATASET_EXTENSIONS: tuple[str, ...] = (
    ".jsonl",
    ".ndjson",
    ".parquet",
    ".arrow",
    ".feather",
    ".tfrecord",
    ".csv",
    ".tsv",
)

DATASET_EXPORT_CALLS: frozenset[str] = frozenset({
    "write_parquet",
    "to_parquet",
    "write_table",
    "write_feather",
    "to_feather",
    "write_ipc",
    "save_to_disk",
    "push_to_hub",
    "to_csv",
    "writer",        # checked specifically as csv.writer
    "dictwriter",    # checked specifically as csv.DictWriter
    "tfrecordwriter",
})


# ── Helpers: AST analysis & string/alias resolution ───────────────────────────

def _split_identifier_tokens(ident: str) -> list[str]:
    """Split `snake_case` and `CamelCase` into lowercase semantic tokens."""
    parts: list[str] = []
    for chunk in ident.split("_"):
        if not chunk:
            continue
        for piece in re.findall(r"[A-Z]+(?=[A-Z][a-z]|\d|$)|[A-Z]?[a-z]+|\d+", chunk):
            parts.append(piece.lower())
    return parts


def _docstring_nodes(tree: ast.AST) -> set[int]:
    """Node ids of bare module/class/function docstrings (prose, not code)."""
    ids: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if (node.body
                    and isinstance(node.body[0], ast.Expr)
                    and isinstance(node.body[0].value, ast.Constant)
                    and isinstance(node.body[0].value.value, str)):
                ids.add(id(node.body[0].value))
    return ids


def _collect_string_env(tree: ast.AST) -> dict[str, str]:
    """Collect simple constant string assignments (`NAME = '...'` or concat)."""
    env: dict[str, str] = {}
    for _ in range(3):
        changed = False
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and len(node.targets) == 1:
                tgt = node.targets[0]
                if isinstance(tgt, ast.Name):
                    val = _resolve_string(node.value, env)
                    if val is not None and env.get(tgt.id) != val:
                        env[tgt.id] = val
                        changed = True
            elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.value is not None:
                val = _resolve_string(node.value, env)
                if val is not None and env.get(node.target.id) != val:
                    env[node.target.id] = val
                    changed = True
        if not changed:
            break
    return env


def _resolve_string(node: ast.AST | None, env: dict[str, str]) -> str | None:
    """Resolve a static/semi-static Python string or bytes AST expression."""
    if node is None:
        return None
    if isinstance(node, ast.Constant):
        if isinstance(node.value, str):
            return node.value
        if isinstance(node.value, bytes):
            return node.value.decode("utf-8", "replace")
        return None
    if isinstance(node, ast.Name):
        return env.get(node.id)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left = _resolve_string(node.left, env)
        right = _resolve_string(node.right, env)
        if left is not None and right is not None:
            return left + right
        if left is not None:
            return left + "{}"
        if right is not None:
            return "{}" + right
        return None
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod):
        tmpl = _resolve_string(node.left, env)
        if tmpl is None:
            return None
        rhs = _resolve_string(node.right, env)
        if rhs is not None:
            try:
                return tmpl % rhs
            except (TypeError, ValueError):
                return tmpl + rhs
        if isinstance(node.right, ast.Tuple):
            vals = [_resolve_string(e, env) or "{}" for e in node.right.elts]
            try:
                return tmpl % tuple(vals)
            except (TypeError, ValueError):
                return tmpl + "".join(vals)
        return tmpl
    if isinstance(node, ast.JoinedStr):
        parts: list[str] = []
        for val in node.values:
            if isinstance(val, ast.Constant) and isinstance(val.value, str):
                parts.append(val.value)
            elif isinstance(val, ast.FormattedValue):
                resolved = _resolve_string(val.value, env)
                parts.append(resolved if resolved is not None else "{}")
        return "".join(parts)
    if isinstance(node, ast.Call):
        # Handle sep.join([...])
        if (isinstance(node.func, ast.Attribute)
                and node.func.attr == "join"
                and len(node.args) == 1):
            sep = _resolve_string(node.func.value, env)
            arg = node.args[0]
            if sep is not None and isinstance(arg, (ast.List, ast.Tuple)):
                items = [_resolve_string(e, env) for e in arg.elts]
                if all(i is not None for i in items):
                    return sep.join(i for i in items if i is not None)
        # Handle "...".format(...)
        if isinstance(node.func, ast.Attribute) and node.func.attr == "format":
            tmpl = _resolve_string(node.func.value, env)
            if tmpl is not None:
                args = [_resolve_string(a, env) or "{}" for a in node.args]
                kwargs = {kw.arg: (_resolve_string(kw.value, env) or "{}")
                          for kw in node.keywords if kw.arg}
                try:
                    return tmpl.format(*args, **kwargs)
                except (IndexError, KeyError, ValueError):
                    return tmpl + "".join(args) + "".join(kwargs.values())
        # Handle chr(N)
        if (isinstance(node.func, ast.Name)
                and node.func.id == "chr"
                and len(node.args) == 1
                and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[0].value, int)):
            try:
                return chr(node.args[0].value)
            except ValueError:
                return None
    return None


def _dotted_name(node: ast.AST) -> str | None:
    """Return `a.b.c` for nested `ast.Attribute` / `ast.Name` expressions."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        prefix = _dotted_name(node.value)
        return f"{prefix}.{node.attr}" if prefix else node.attr
    return None


def _is_banned_library(module_name: str) -> str | None:
    """Return matching banned library name if `module_name` belongs to one."""
    norm = module_name.strip().lower().replace("-", "_")
    if not norm:
        return None
    for banned in BANNED_PY_LIBRARIES:
        b_norm = banned.lower().replace("-", "_")
        if norm == b_norm or norm.startswith(b_norm + "."):
            return banned
    return None


def _is_truthy_store_value(node: ast.AST | None, env: dict[str, str]) -> bool:
    """True unless `store` is explicitly False or None (fail closed)."""
    if node is None:
        return True
    if isinstance(node, ast.Constant):
        if node.value is False or node.value is None or node.value == 0:
            return False
        if isinstance(node.value, str) and node.value.strip().lower() in ("false", "0", "no", "off", ""):
            return False
        return True
    # Any non-literal / variable passed as `store=flag` fails closed.
    resolved = _resolve_string(node, env)
    if resolved is not None and resolved.strip().lower() in ("false", "0", "no", "off", ""):
        return False
    return True


def _network_module_of(module_name: str, imported_names: list[str] | None = None) -> str | None:
    """Return canonical outbound network module name if imported, else None."""
    mod = module_name.strip()
    if mod == "urllib.request":
        if imported_names is not None and all(n in PURE_URLLIB_HELPERS for n in imported_names):
            return None
        return "urllib.request"
    if mod == "urllib" and imported_names is not None:
        if "request" in imported_names:
            return "urllib.request"
        return None
    if mod == "http" and imported_names is not None:
        if "client" in imported_names:
            return "http.client"
        return None
    for net in OUTBOUND_NETWORK_MODULES:
        if mod == net or mod.startswith(net + "."):
            return net
    return None


def scan_python_source(
    source: str,
    relpath: str,
    *,
    allowed_outbound: dict[str, frozenset[str]] | None = None,
    check_dataset_exports: bool = True,
    enforce_model_call_seams: bool = True,
    fail_on_unresolvable_dynamic_import: bool = True,
) -> list[str]:
    """Scan one Python module via AST for Invariants A, B, and D.

    Returns a sorted list of violation strings (`[]` when clean).
    """
    findings: list[str] = []
    try:
        tree = ast.parse(source, filename=relpath)
    except SyntaxError as exc:
        return [f"{relpath}:{exc.lineno}: syntax error prevents audit ({exc.msg})"]

    doc_ids = _docstring_nodes(tree)
    env = _collect_string_env(tree)

    # Track aliases for dynamic-import and csv/network detection.
    importlib_aliases: set[str] = {"importlib"}
    import_module_aliases: set[str] = set()
    builtins_aliases: set[str] = {"builtins", "__builtins__"}
    csv_aliases: set[str] = set()
    subprocess_aliases: set[str] = set()
    os_aliases: set[str] = set()
    urllib_aliases: set[str] = {"urllib"}
    http_aliases: set[str] = {"http"}
    banned_local_aliases: dict[str, str] = {}
    stream_call_imported = False
    factory_imported: set[str] = set()
    network_imports_found: set[str] = set()
    person_tables_referenced: set[str] = set()

    # Pass 1: imports + person-data table references across code strings.
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                mod = alias.name
                asname = alias.asname or mod.split(".")[0]
                if mod == "importlib" or mod.startswith("importlib."):
                    importlib_aliases.add(asname)
                if mod == "builtins":
                    builtins_aliases.add(asname)
                if mod == "csv":
                    csv_aliases.add(asname)
                if mod == "subprocess":
                    subprocess_aliases.add(asname)
                if mod == "os":
                    os_aliases.add(asname)
                if mod == "urllib":
                    urllib_aliases.add(asname)
                if mod == "http":
                    http_aliases.add(asname)
                banned = _is_banned_library(mod)
                if banned is not None:
                    banned_local_aliases[asname] = banned
                    findings.append(
                        f"{relpath}:{node.lineno}: banned ML/training/telemetry import `{mod}` ({banned})")
                net = _network_module_of(mod)
                if net is not None:
                    network_imports_found.add(net)

        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            names = [a.name for a in node.names]
            if mod == "importlib":
                for a in node.names:
                    if a.name in ("import_module", "reload"):
                        import_module_aliases.add(a.asname or a.name)
            if mod == "importlib.util":
                for a in node.names:
                    if a.name == "find_spec":
                        import_module_aliases.add(a.asname or a.name)
            if mod == "csv":
                for a in node.names:
                    if a.name.lower() in ("writer", "dictwriter"):
                        findings.append(
                            f"{relpath}:{node.lineno}: dataset CSV writer import `from csv import {a.name}`")
            if mod == "subprocess":
                for a in node.names:
                    subprocess_aliases.add(a.asname or a.name)
            if mod == "packages.spine.understand.client" and "stream_call" in names:
                stream_call_imported = True
            if mod == "packages.spine.understand.provider":
                for fn in ("make_anthropic_call", "make_openai_compat_call"):
                    if fn in names:
                        factory_imported.add(fn)
            banned = _is_banned_library(mod)
            if banned is not None:
                for a in node.names:
                    banned_local_aliases[a.asname or a.name] = banned
                findings.append(
                    f"{relpath}:{node.lineno}: banned ML/training/telemetry import `from {mod} import ...` ({banned})")
            else:
                for a in node.names:
                    sub = f"{mod}.{a.name}" if mod else a.name
                    sub_banned = _is_banned_library(sub)
                    if sub_banned is not None:
                        banned_local_aliases[a.asname or a.name] = sub_banned
                        findings.append(
                            f"{relpath}:{node.lineno}: banned ML/training/telemetry import `{sub}` ({sub_banned})")
            net = _network_module_of(mod, names)
            if net is not None:
                network_imports_found.add(net)

        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in doc_ids:
            low = node.value.lower()
            for tbl in PERSON_DATA_TABLES:
                if tbl in low:
                    person_tables_referenced.add(tbl)

    # Check Invariant B outbound network allowlist.
    if allowed_outbound is not None:
        permitted = allowed_outbound.get(relpath, frozenset())
        for net in sorted(network_imports_found - permitted):
            findings.append(
                f"{relpath}: unallowlisted outbound network import `{net}` "
                f"(allowed here: {sorted(permitted) if permitted else 'NONE'})")

    if enforce_model_call_seams:
        if stream_call_imported and relpath not in ALLOWED_STREAM_CALL_CALLERS:
            findings.append(
                f"{relpath}: unallowlisted import of `understand.client.stream_call` "
                f"(only {sorted(ALLOWED_STREAM_CALL_CALLERS)} may invoke model transport)")
        if factory_imported and relpath not in ALLOWED_PROVIDER_FACTORY_CALLERS:
            findings.append(
                f"{relpath}: unallowlisted import of provider factory {sorted(factory_imported)} "
                f"(only {sorted(ALLOWED_PROVIDER_FACTORY_CALLERS)} may construct provider calls)")

    # Pass 2: walk every executable node for endpoints, SDK calls, flags, headers,
    # dynamic imports, shell HTTP commands, and dataset exports.
    for node in ast.walk(tree):
        # 2a. Function / class definitions naming training / RLHF / LoRA / SFT / DPO.
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            low_name = node.name.lower()
            tokens = set(_split_identifier_tokens(node.name))
            if low_name in BANNED_FULL_IDENTIFIERS or (tokens & BANNED_IDENTIFIER_TOKENS):
                findings.append(
                    f"{relpath}:{node.lineno}: training/fine-tuning symbol definition `{node.name}`")

        # 2b. Attribute chains (`client.fine_tuning.jobs.create`, `Dataset.from_dict`, etc.)
        if isinstance(node, ast.Attribute):
            chain = _dotted_name(node)
            if chain:
                low_chain = chain.lower()
                for banned_chain in BANNED_ATTR_CHAINS:
                    if low_chain == banned_chain or low_chain.endswith("." + banned_chain):
                        findings.append(
                            f"{relpath}:{node.lineno}: banned training/dataset attribute chain `{chain}`")
                attr_low = node.attr.lower()
                attr_tokens = set(_split_identifier_tokens(node.attr))
                if attr_low in BANNED_FULL_IDENTIFIERS or (attr_tokens & BANNED_IDENTIFIER_TOKENS):
                    findings.append(
                        f"{relpath}:{node.lineno}: banned training/fine-tuning attribute `{chain}`")
                # Check `csv.writer` / `csv.DictWriter` in packages/spine/
                if check_dataset_exports:
                    parts = chain.split(".")
                    if len(parts) == 2 and parts[0] in csv_aliases and parts[1].lower() in ("writer", "dictwriter"):
                        tbl_note = (f" alongside person-data tables {sorted(person_tables_referenced)}"
                                    if person_tables_referenced else "")
                        findings.append(
                            f"{relpath}:{node.lineno}: dataset CSV writer `{chain}`{tbl_note}")
                # Check `urllib.request.urlopen` / `u.request.urlopen` etc. even if aliased
                if allowed_outbound is not None:
                    permitted = allowed_outbound.get(relpath, frozenset())
                    parts_c = chain.split(".")
                    if (len(parts_c) >= 3 and parts_c[0] in urllib_aliases
                            and parts_c[1] == "request"
                            and "urllib.request" not in permitted):
                        if parts_c[-1] not in PURE_URLLIB_HELPERS:
                            findings.append(
                                f"{relpath}:{node.lineno}: unallowlisted outbound HTTP attribute `{chain}`")
                    if (len(parts_c) >= 3 and parts_c[0] in http_aliases
                            and parts_c[1] == "client"
                            and "http.client" not in permitted):
                        findings.append(
                            f"{relpath}:{node.lineno}: unallowlisted outbound HTTP attribute `{chain}`")

        # 2c. Calls: dynamic imports, getattr, kwargs (`store=True`, `purpose="fine-tune"`),
        #     shell HTTP commands, dataset export calls.
        if isinstance(node, ast.Call):
            callee = _dotted_name(node.func) or ""
            callee_low = callee.lower()

            # Dynamic imports: `__import__(...)`, `builtins.__import__(...)`,
            # `importlib.import_module(...)`, aliased `im(...)`.
            is_dyn_import = (
                callee == "__import__"
                or callee in import_module_aliases
                or any(callee == f"{a}.import_module" or callee == f"{a}.util.find_spec"
                       for a in importlib_aliases)
                or any(callee == f"{a}.__import__" for a in builtins_aliases)
            )
            if is_dyn_import and node.args:
                mod_arg = _resolve_string(node.args[0], env)
                if mod_arg is None:
                    if fail_on_unresolvable_dynamic_import:
                        findings.append(
                            f"{relpath}:{node.lineno}: unresolvable dynamic import `{callee}(...)` fails closed")
                else:
                    banned = _is_banned_library(mod_arg)
                    if banned is not None:
                        findings.append(
                            f"{relpath}:{node.lineno}: dynamic import of banned library `{mod_arg}` via `{callee}`")
                    net = _network_module_of(mod_arg)
                    if net is not None and allowed_outbound is not None:
                        permitted = allowed_outbound.get(relpath, frozenset())
                        if net not in permitted:
                            findings.append(
                                f"{relpath}:{node.lineno}: dynamic import of unallowlisted network module `{mod_arg}`")

            # Dynamic `getattr(obj, "fine_tuning")` / `getattr(obj, "createTunedModel")`
            if callee == "getattr" and len(node.args) >= 2:
                attr_val = _resolve_string(node.args[1], env)
                if attr_val is not None:
                    a_low = attr_val.lower()
                    a_tokens = set(_split_identifier_tokens(attr_val))
                    if a_low in BANNED_FULL_IDENTIFIERS or (a_tokens & BANNED_IDENTIFIER_TOKENS):
                        findings.append(
                            f"{relpath}:{node.lineno}: dynamic getattr for banned training symbol `{attr_val}`")

            # Direct call to banned function name or dataset writer method
            if callee:
                leaf = callee.split(".")[-1]
                leaf_low = leaf.lower()
                leaf_tokens = set(_split_identifier_tokens(leaf))
                if leaf_low in BANNED_FULL_IDENTIFIERS or (leaf_tokens & BANNED_IDENTIFIER_TOKENS):
                    findings.append(
                        f"{relpath}:{node.lineno}: call to banned training/dataset function `{callee}`")
                if check_dataset_exports and leaf_low in ("write_parquet", "to_parquet", "write_table",
                                                          "write_feather", "to_feather", "write_ipc",
                                                          "save_to_disk", "push_to_hub", "to_csv",
                                                          "tfrecordwriter"):
                    tbl_note = (f" alongside person-data tables {sorted(person_tables_referenced)}"
                                if person_tables_referenced else "")
                    findings.append(
                        f"{relpath}:{node.lineno}: dataset export call `{callee}`{tbl_note}")
                if check_dataset_exports and leaf_low == "to_json":
                    for kw in node.keywords:
                        if kw.arg == "lines" and _is_truthy_store_value(kw.value, env):
                            findings.append(
                                f"{relpath}:{node.lineno}: JSONL export call `{callee}(..., lines=True)`")

            # Keyword arguments (`store=True`, `purpose="fine-tune"`, `allow_training=True`, etc.)
            for kw in node.keywords:
                if not kw.arg:
                    continue
                k_low = kw.arg.lower()
                if k_low == "store" and _is_truthy_store_value(kw.value, env):
                    findings.append(
                        f"{relpath}:{node.lineno}: opt-in provider storage kwarg `store={ast.unparse(kw.value)}`")
                elif k_low in BANNED_TRAINING_KEYS:
                    findings.append(
                        f"{relpath}:{node.lineno}: banned training/retention kwarg `{kw.arg}`")
                elif k_low == "purpose":
                    p_val = _resolve_string(kw.value, env)
                    if p_val is not None and p_val.strip().lower() in BANNED_PURPOSE_VALUES:
                        findings.append(
                            f"{relpath}:{node.lineno}: training upload kwarg `purpose={p_val!r}`")

            # Shell HTTP invocations (`subprocess.run(["curl", ...])`, `os.system("curl ...")`)
            is_subproc = (
                callee in subprocess_aliases
                or any(callee.startswith(f"{a}.") for a in subprocess_aliases)
                or any(callee == f"{a}.system" or callee == f"{a}.popen" for a in os_aliases)
            )
            if is_subproc and allowed_outbound is not None and node.args:
                cmd_arg = node.args[0]
                first_tok: str | None = None
                if isinstance(cmd_arg, (ast.List, ast.Tuple)) and cmd_arg.elts:
                    first_tok = _resolve_string(cmd_arg.elts[0], env)
                else:
                    s_cmd = _resolve_string(cmd_arg, env)
                    if s_cmd:
                        first_tok = s_cmd.strip().split()[0] if s_cmd.strip() else None
                if first_tok:
                    base_bin = pathlib.PurePosixPath(first_tok).name.lower()
                    if base_bin in SHELL_HTTP_BINARIES:
                        findings.append(
                            f"{relpath}:{node.lineno}: shell outbound HTTP invocation `{first_tok}` via `{callee}`")

            # Check `dict.setdefault("store", True)` / `dict.setdefault("X-OpenAI-Data-Sharing", ...)`
            if isinstance(node.func, ast.Attribute) and node.func.attr == "setdefault" and len(node.args) >= 1:
                k_str = _resolve_string(node.args[0], env)
                v_node = node.args[1] if len(node.args) >= 2 else None
                if k_str is not None:
                    _check_kv_pair(k_str, v_node, env, relpath, node.lineno, findings)

        # 2d. Dict literals (`{"store": True}`, `{"purpose": "fine-tune"}`,
        #     `{"X-OpenAI-Data-Sharing": "true"}`, `{"allow_training": True}`).
        if isinstance(node, ast.Dict):
            for k_node, v_node in zip(node.keys, node.values):
                k_str = _resolve_string(k_node, env)
                if k_str is not None:
                    _check_kv_pair(k_str, v_node, env, relpath, node.lineno, findings)

        # 2e. Subscript assignment (`body["store"] = True`, `headers["X-OpenAI-Data-Sharing"] = "true"`).
        if isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Subscript):
                    k_str = _resolve_string(tgt.slice, env)
                    if k_str is not None:
                        _check_kv_pair(k_str, node.value, env, relpath, node.lineno, findings)

        # 2f. Key-value tuples `[("X-OpenAI-Data-Sharing", "true")]`, `dict([("store", True)])`.
        if isinstance(node, ast.Tuple) and len(node.elts) == 2:
            k_str = _resolve_string(node.elts[0], env)
            if k_str is not None:
                _check_kv_pair(k_str, node.elts[1], env, relpath, node.lineno, findings)

        # 2g. String / concat / f-string / format expressions: banned endpoints,
        #     banned headers, and dataset file extensions (Invariant D).
        if isinstance(node, (ast.Constant, ast.BinOp, ast.JoinedStr, ast.Call)):
            if isinstance(node, ast.Constant) and id(node) in doc_ids:
                continue
            # Only inspect Call nodes that resolve strings (`join`/`format`/`chr`).
            if isinstance(node, ast.Call):
                if not (isinstance(node.func, ast.Attribute) and node.func.attr in ("join", "format")):
                    continue
            if isinstance(node, ast.BinOp) and not isinstance(node.op, (ast.Add, ast.Mod)):
                continue
            resolved = _resolve_string(node, env)
            if not resolved:
                continue
            for label, pat in BANNED_ENDPOINT_PATTERNS:
                if pat.search(resolved):
                    findings.append(
                        f"{relpath}:{node.lineno}: {label} literal `{resolved[:120]}`")
            low_res = resolved.strip().lower()
            if low_res in BANNED_TRAINING_HEADERS:
                findings.append(
                    f"{relpath}:{node.lineno}: banned training/retention header literal `{resolved}`")
            if check_dataset_exports:
                for ext in DATASET_EXTENSIONS:
                    if re.search(rf"{re.escape(ext)}(?:$|[\"'?\s/,;)])", low_res):
                        tbl_note = (f" alongside person-data tables {sorted(person_tables_referenced)}"
                                    if person_tables_referenced else "")
                        findings.append(
                            f"{relpath}:{node.lineno}: dataset export file extension `{ext}` "
                            f"in `{resolved[:120]}`{tbl_note}")

    return sorted(set(findings))


def _check_kv_pair(
    key: str,
    val_node: ast.AST | None,
    env: dict[str, str],
    relpath: str,
    lineno: int,
    findings: list[str],
) -> None:
    k_low = key.strip().lower()
    if k_low == "store" and _is_truthy_store_value(val_node, env):
        val_txt = ast.unparse(val_node) if val_node is not None else "True"
        findings.append(
            f"{relpath}:{lineno}: opt-in provider storage key `\"store\": {val_txt}`")
    elif k_low in BANNED_TRAINING_KEYS:
        findings.append(
            f"{relpath}:{lineno}: banned training/retention payload key `{key}`")
    elif k_low in BANNED_TRAINING_HEADERS:
        findings.append(
            f"{relpath}:{lineno}: banned training/retention header `{key}`")
    elif k_low == "purpose":
        p_val = _resolve_string(val_node, env)
        if p_val is not None and p_val.strip().lower() in BANNED_PURPOSE_VALUES:
            findings.append(
                f"{relpath}:{lineno}: training upload payload `\"purpose\": {p_val!r}`")


# ── Frontend JS/TS scanner (`web/src/` non-test) ──────────────────────────────

def _strip_js_comments(source: str) -> str:
    """Strip `//` and `/* ... */` comments while preserving string/template literals."""
    out: list[str] = []
    i = 0
    n = len(source)
    while i < n:
        ch = source[i]
        # String or template literal
        if ch in ("'", '"', "`"):
            quote = ch
            out.append(ch)
            i += 1
            while i < n:
                c = source[i]
                out.append(c)
                if c == "\\" and i + 1 < n:
                    out.append(source[i + 1])
                    i += 2
                    continue
                i += 1
                if c == quote:
                    break
            continue
        # Line comment
        if ch == "/" and i + 1 < n and source[i + 1] == "/":
            i += 2
            while i < n and source[i] != "\n":
                i += 1
            continue
        # Block comment
        if ch == "/" and i + 1 < n and source[i + 1] == "*":
            i += 2
            while i + 1 < n and not (source[i] == "*" and source[i + 1] == "/"):
                if source[i] == "\n":
                    out.append("\n")
                i += 1
            i += 2
            continue
        out.append(ch)
        i += 1
    return "".join(out)


_JS_IMPORT_RE = re.compile(
    r"""(?:import\s+(?:[^'"]*?\s+from\s+)?|import\s*\(\s*|require\s*\(\s*)['"]([^'"]+)['"]""",
    re.MULTILINE,
)
_JS_CONCAT_RE = re.compile(r"""(['"`])\s*\+\s*\1""")


def scan_js_source(source: str, relpath: str) -> list[str]:
    """Scan one non-test TS/TSX/JS/MJS file for banned SDKs, endpoints, or flags."""
    findings: list[str] = []
    code = _strip_js_comments(source)
    # Collapse trivial adjacent string concatenations like `'/v1/' + 'fine_tuning'`
    collapsed = _JS_CONCAT_RE.sub("", code)

    for m in _JS_IMPORT_RE.finditer(code):
        spec = m.group(1).strip()
        spec_low = spec.lower()
        for banned in BANNED_JS_PACKAGES:
            if spec_low == banned or spec_low.startswith(banned + "/"):
                line = code.count("\n", 0, m.start()) + 1
                findings.append(
                    f"{relpath}:{line}: banned ML/telemetry/LLM frontend import `{spec}`")

    for lineno, line in enumerate(collapsed.splitlines(), 1):
        low = line.lower()
        for label, pat in BANNED_ENDPOINT_PATTERNS:
            if pat.search(line):
                findings.append(f"{relpath}:{lineno}: {label} in frontend code")
        for host in BANNED_JS_HOSTS:
            if host in low:
                findings.append(f"{relpath}:{lineno}: direct provider/telemetry host `{host}` in frontend code")
        for hdr in BANNED_TRAINING_HEADERS:
            if hdr in low:
                findings.append(f"{relpath}:{lineno}: banned training/retention header `{hdr}` in frontend code")
        for key in BANNED_TRAINING_KEYS:
            if re.search(rf"\b{re.escape(key)}\b", low):
                findings.append(f"{relpath}:{lineno}: banned training/retention key `{key}` in frontend code")
        if re.search(r"""['"]?store['"]?\s*:\s*true\b""", low):
            findings.append(f"{relpath}:{lineno}: opt-in provider storage flag `store: true` in frontend code")
        if re.search(r"""['"]?purpose['"]?\s*:\s*['"](?:fine[-_]tune|batch|evals)['"]""", low):
            findings.append(f"{relpath}:{lineno}: fine-tuning/batch upload `purpose` in frontend code")

    return sorted(set(findings))


# ── Invariant C: Dependency & lockfile scanners ──────────────────────────────

def _norm_py_dep(spec: str) -> str:
    m = re.match(r"^\s*([A-Za-z0-9_.\-]+)", spec)
    if not m:
        return ""
    return re.sub(r"[-_.]+", "_", m.group(1)).lower()


def scan_pyproject_toml(text: str, label: str = "packages/spine/pyproject.toml") -> list[str]:
    findings: list[str] = []
    data = tomllib.loads(text)
    project = data.get("project", {})
    all_specs: list[tuple[str, str]] = []
    for dep in project.get("dependencies", []):
        all_specs.append(("dependencies", dep))
    for group, deps in (project.get("optional-dependencies") or {}).items():
        for dep in deps:
            all_specs.append((f"optional-dependencies.{group}", dep))
    for section, spec in all_specs:
        norm = _norm_py_dep(spec)
        if norm in BANNED_PY_DEPS:
            findings.append(f"{label} [{section}]: banned ML/training/telemetry dependency `{spec}`")
    return sorted(set(findings))


def scan_requirements_txt(text: str, label: str = "road/requirements.txt") -> list[str]:
    findings: list[str] = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("-"):
            continue
        norm = _norm_py_dep(line)
        if norm in BANNED_PY_DEPS:
            findings.append(f"{label}:{lineno}: banned ML/training/telemetry locked dependency `{norm}`")
    return sorted(set(findings))


def scan_dockerfile_pip(text: str, label: str = "Dockerfile") -> list[str]:
    findings: list[str] = []
    joined = re.sub(r"\\\n", " ", text)
    for m in re.finditer(r"pip\s+install\b([^\n&;|]+)", joined):
        tokens = re.findall(r"""['"]?([A-Za-z0-9_.\-\[\]]+(?:==[^\s'"]+)?)['"]?""", m.group(1))
        for tok in tokens:
            if tok.startswith("-"):
                continue
            norm = _norm_py_dep(tok)
            if norm in BANNED_PY_DEPS:
                findings.append(f"{label}: banned ML/training/telemetry pip install `{tok}`")
    return sorted(set(findings))


def scan_package_json(text: str, label: str = "web/package.json") -> list[str]:
    findings: list[str] = []
    data = json.loads(text)
    for section in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
        deps = data.get(section) or {}
        for pkg in deps:
            if pkg.lower() in BANNED_JS_PACKAGES:
                findings.append(f"{label} [{section}]: banned ML/telemetry/LLM dependency `{pkg}`")
    return sorted(set(findings))


def scan_package_lock_json(text: str, label: str = "web/package-lock.json") -> list[str]:
    findings: list[str] = []
    data = json.loads(text)
    for key in (data.get("packages") or {}):
        if not key:
            continue
        pkg = key.split("node_modules/")[-1].lower()
        if pkg in BANNED_JS_PACKAGES:
            findings.append(f"{label}: banned ML/telemetry/LLM locked package `{pkg}`")
    return sorted(set(findings))


# ── Tree walkers (always scoped to named folders) ────────────────────────────

def iter_non_test_python(base: pathlib.Path, repo_root: pathlib.Path = REPO) -> list[tuple[pathlib.Path, str]]:
    out: list[tuple[pathlib.Path, str]] = []
    for path in sorted(base.rglob("*.py")):
        rel_parts = path.relative_to(repo_root).parts
        if "tests" in rel_parts or "__pycache__" in rel_parts:
            continue
        out.append((path, "/".join(rel_parts)))
    return out


def iter_non_test_web(base: pathlib.Path, repo_root: pathlib.Path = REPO) -> list[tuple[pathlib.Path, str]]:
    out: list[tuple[pathlib.Path, str]] = []
    exts = {".ts", ".tsx", ".js", ".jsx", ".mjs"}
    for path in sorted(base.rglob("*")):
        if not path.is_file() or path.suffix not in exts:
            continue
        name = path.name
        if ".test." in name or ".spec." in name or ".fixture." in name:
            continue
        rel = "/".join(path.relative_to(repo_root).parts)
        out.append((path, rel))
    return out


def scan_spine_tree(repo_root: pathlib.Path = REPO) -> list[str]:
    findings: list[str] = []
    spine_dir = repo_root / "packages" / "spine"
    files = iter_non_test_python(spine_dir, repo_root)
    if not files:
        return [f"{spine_dir}: no non-test Python files found (refusing vacuous pass)"]
    for path, rel in files:
        findings.extend(
            scan_python_source(
                path.read_text(encoding="utf-8"),
                rel,
                allowed_outbound=ALLOWED_SPINE_OUTBOUND_MODULES,
                check_dataset_exports=True,
                enforce_model_call_seams=True,
                fail_on_unresolvable_dynamic_import=True,
            )
        )
    return sorted(set(findings))


def scan_evals_tree(repo_root: pathlib.Path = REPO) -> list[str]:
    findings: list[str] = []
    evals_dir = repo_root / "evals"
    files = iter_non_test_python(evals_dir, repo_root)
    if not files:
        return [f"{evals_dir}: no Python files found (refusing vacuous pass)"]
    for path, rel in files:
        findings.extend(
            scan_python_source(
                path.read_text(encoding="utf-8"),
                rel,
                allowed_outbound=ALLOWED_EVALS_OUTBOUND_MODULES,
                check_dataset_exports=False,
                enforce_model_call_seams=True,
                fail_on_unresolvable_dynamic_import=False,
            )
        )
    return sorted(set(findings))


def scan_web_tree(repo_root: pathlib.Path = REPO) -> list[str]:
    findings: list[str] = []
    web_src = repo_root / "web" / "src"
    files = iter_non_test_web(web_src, repo_root)
    if not files:
        return [f"{web_src}: no non-test web source files found (refusing vacuous pass)"]
    for path, rel in files:
        findings.extend(scan_js_source(path.read_text(encoding="utf-8"), rel))
    return sorted(set(findings))


# ── Live Repo Guard Tests (Invariants A, B, C, D + Runtime Wire Proof) ───────

class NoSilentModelTrainingRepoTest(unittest.TestCase):
    """Whole-repository guards proving 3_Engineering.md §7 holds on this tree."""

    def test_invariant_a_and_d_spine_has_zero_training_telemetry_or_dataset_exports(self):
        findings = scan_spine_tree(REPO)
        self.assertEqual(
            findings, [],
            "packages/spine/ must contain zero ML training/fine-tuning/RLHF/"
            "telemetry code, unallowlisted outbound HTTP calls, or person-data "
            "dataset exports:\n" + "\n".join(findings),
        )

    def test_invariant_a_evals_has_zero_training_fine_tuning_or_telemetry(self):
        findings = scan_evals_tree(REPO)
        self.assertEqual(
            findings, [],
            "evals/ must contain zero ML training/fine-tuning/RLHF/telemetry "
            "code or unallowlisted outbound HTTP calls:\n" + "\n".join(findings),
        )

    def test_invariant_a_web_src_has_zero_training_or_telemetry_sdks(self):
        findings = scan_web_tree(REPO)
        self.assertEqual(
            findings, [],
            "web/src/ non-test modules must contain zero ML/telemetry/LLM SDK "
            "imports, training endpoints, or data-sharing flags:\n" + "\n".join(findings),
        )

    def test_invariant_b_router_providers_match_closed_inference_allowlist(self):
        actual = {
            name: (spec.host, spec.port, spec.path, spec.wire)
            for name, spec in understand_router.PROVIDERS.items()
        }
        self.assertEqual(
            actual, ALLOWED_PROVIDER_SPECS,
            "understand.router.PROVIDERS widened or altered without updating "
            "the audited inference-only egress allowlist",
        )
        for name, spec in understand_router.PROVIDERS.items():
            self.assertIn(
                spec.path, ALLOWED_MODEL_INFERENCE_PATHS,
                f"provider {name!r} targets unallowlisted path {spec.path!r}",
            )
            self.assertEqual(spec.port, 443, f"provider {name!r} must use HTTPS port 443")
        self.assertEqual(understand_provider._PATH, "/v1/messages")

    def test_invariant_b_live_provider_factories_emit_minimal_inference_payloads_only(self):
        """Drive the public provider factories & router.build_call through a
        captured transport (zero network) and verify exact endpoints, headers,
        and JSON bodies carry ZERO store=True or training/retention flags."""
        captured: list[dict] = []

        def fake_stream_call(*, host, port, path, headers, body, on_progress,
                             first_progress_seconds, hard_timeout_seconds,
                             adapter, tls=False):
            captured.append({
                "host": host, "port": port, "path": path,
                "headers": dict(headers), "body": dict(body),
                "adapter": adapter, "tls": tls,
            })
            on_progress()
            if adapter is understand_client.ANTHROPIC:
                return {"events": [
                    json.dumps({"type": "message_start", "message": {
                        "model": body["model"],
                        "usage": {"input_tokens": 10, "output_tokens": 2},
                    }}),
                    json.dumps({"type": "content_block_delta",
                                "delta": {"type": "text_delta", "text": '{"ok": true}'}}),
                    json.dumps({"type": "message_delta",
                                "delta": {"stop_reason": "end_turn"},
                                "usage": {"output_tokens": 5}}),
                    json.dumps({"type": "message_stop"}),
                ]}
            return {"events": [
                json.dumps({
                    "model": body["model"],
                    "choices": [{"delta": {"content": '{"ok": true}'}}],
                    "usage": {"prompt_tokens": 10, "completion_tokens": 5},
                }),
                "[DONE]",
            ]}

        sample_prompt = Prompt(
            system="Standing instruction for fictional campus check.",
            user="The east elevator in Aspen Hall is stopped on floor 3.",
        )

        with mock.patch.object(understand_provider, "stream_call", side_effect=fake_stream_call):
            for prov_name, spec in understand_router.PROVIDERS.items():
                with mock.patch.dict(os.environ, {spec.key_env: "fictional-test-token-for-audit"}):
                    call_fn = understand_router.build_call(
                        provider=prov_name,
                        model="fictional-model-v0",
                        first_progress_seconds=4.0,
                        hard_timeout_seconds=30.0,
                        max_tokens=256,
                        host="127.0.0.1",
                        port=18080,
                        tls=False,
                    )
                res = call_fn("u1", sample_prompt, lambda: None)
                self.assertEqual(res.output, {"ok": True})

        self.assertEqual(len(captured), len(understand_router.PROVIDERS))
        for item in captured:
            self.assertIn(item["path"], ALLOWED_MODEL_INFERENCE_PATHS)
            hdr_keys = {k.lower() for k in item["headers"]}
            self.assertTrue(
                hdr_keys.isdisjoint(BANNED_TRAINING_HEADERS),
                f"provider call emitted banned header(s): {hdr_keys & BANNED_TRAINING_HEADERS}",
            )
            body_keys = set(item["body"].keys())
            self.assertNotIn("store", body_keys)
            self.assertTrue(
                body_keys.isdisjoint(BANNED_TRAINING_KEYS),
                f"provider call emitted banned body key(s): {body_keys & BANNED_TRAINING_KEYS}",
            )
            if item["adapter"] is understand_client.ANTHROPIC:
                self.assertTrue(
                    body_keys <= ALLOWED_ANTHROPIC_BODY_KEYS,
                    f"unexpected Anthropic payload keys: {body_keys - ALLOWED_ANTHROPIC_BODY_KEYS}",
                )
            else:
                self.assertTrue(
                    body_keys <= ALLOWED_OPENAI_COMPAT_BODY_KEYS,
                    f"unexpected OpenAI-compat payload keys: {body_keys - ALLOWED_OPENAI_COMPAT_BODY_KEYS}",
                )

    def test_invariant_b_pipeline_retains_outbound_pii_guard_before_model_calls(self):
        pipeline_path = REPO / "packages" / "spine" / "understand" / "pipeline.py"
        tree = ast.parse(pipeline_path.read_text(encoding="utf-8"), filename=str(pipeline_path))
        calls = [
            node.lineno
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and _dotted_name(node.func) == "assert_no_person_data"
        ]
        self.assertGreaterEqual(
            len(calls), 2,
            "understand/pipeline.py must continue calling assert_no_person_data "
            "before prompts reach any model provider",
        )

    def test_invariant_b_canary62_probe_targets_models_get_only(self):
        canary_path = REPO / "evals" / "tranche" / "canary62.py"
        tree = ast.parse(canary_path.read_text(encoding="utf-8"), filename=str(canary_path))
        urls: list[str] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and _dotted_name(node.func) == "urllib.request.Request":
                url = _resolve_string(node.args[0], _collect_string_env(tree)) if node.args else None
                urls.append(url or "<unresolved>")
                # Must be GET-only (no `data=` payload carrying reports/person data).
                data_kw = [kw for kw in node.keywords if kw.arg == "data"]
                self.assertEqual(data_kw, [], "canary62 reachability probe must not POST data")
                self.assertLessEqual(len(node.args), 1, "canary62 probe must not pass positional data")
        self.assertEqual(
            urls, ["https://api.fireworks.ai/inference/v1/models"],
            f"unexpected outbound URL(s) in evals/tranche/canary62.py: {urls}",
        )

    def test_invariant_b_non_model_outbound_seams_stay_pinned_to_narrow_destinations(self):
        """Audit the remaining non-model outbound seams in `packages/spine/`:
        loopback-only notify transport, AF_UNIX-only alert port, and the two
        chartered RFC-3161 TSA authorities."""
        from packages.spine.notify import wire_transport
        from packages.spine.proof import tsa

        self.assertEqual(wire_transport.LOOPBACK, "127.0.0.1")
        self.assertEqual(
            tsa.AUTHORITIES,
            (
                ("digicert", "http://timestamp.digicert.com"),
                ("sectigo", "https://timestamp.sectigo.com"),
            ),
        )
        alert_port_path = REPO / "packages" / "spine" / "operations" / "alert_port.py"
        alert_tree = ast.parse(alert_port_path.read_text(encoding="utf-8"), filename=str(alert_port_path))
        inet_refs = [
            node.lineno
            for node in ast.walk(alert_tree)
            if isinstance(node, ast.Attribute) and node.attr in ("AF_INET", "AF_INET6")
        ]
        self.assertEqual(inet_refs, [], "operations/alert_port.py must stay AF_UNIX-only")

    def test_invariant_c_declared_and_locked_dependencies_contain_zero_ml_or_telemetry(self):
        pyproject = REPO / "packages" / "spine" / "pyproject.toml"
        reqs = REPO / "road" / "requirements.txt"
        dockerfile = REPO / "Dockerfile"
        pkg_json = REPO / "web" / "package.json"
        pkg_lock = REPO / "web" / "package-lock.json"

        for required in (pyproject, reqs, dockerfile, pkg_json, pkg_lock):
            self.assertTrue(required.is_file(), f"missing required manifest {required}")

        findings = (
            scan_pyproject_toml(pyproject.read_text(encoding="utf-8"))
            + scan_requirements_txt(reqs.read_text(encoding="utf-8"))
            + scan_dockerfile_pip(dockerfile.read_text(encoding="utf-8"))
            + scan_package_json(pkg_json.read_text(encoding="utf-8"))
            + scan_package_lock_json(pkg_lock.read_text(encoding="utf-8"))
        )
        self.assertEqual(
            findings, [],
            "declared or locked dependencies must contain zero ML training, "
            "fine-tuning, experiment-tracking, or model-telemetry packages:\n"
            + "\n".join(findings),
        )


# ── Kill-Table / Mutation Self-Tests ─────────────────────────────────────────

class NoSilentModelTrainingSelfTest(unittest.TestCase):
    """Proves every single guard fails CLOSED on planted violations and stays
    quiet on lawful inference controls (zero vacuous assertions)."""

    def _scan_py(self, code: str, relpath: str = "packages/spine/understand/synthetic.py") -> list[str]:
        return scan_python_source(
            code,
            relpath,
            allowed_outbound=ALLOWED_SPINE_OUTBOUND_MODULES,
            check_dataset_exports=True,
            enforce_model_call_seams=True,
            fail_on_unresolvable_dynamic_import=True,
        )

    def test_kill_banned_ml_and_telemetry_imports_all_forms(self):
        cases = {
            "direct torch": "import torch\n",
            "aliased torch": "import torch as t\n",
            "from peft import LoraConfig": "from peft import LoraConfig\n",
            "from transformers": "from transformers import AutoModelForCausalLM\n",
            "local import wandb": "def f():\n    import wandb\n    return wandb\n",
            "local import mlflow": "def f():\n    import mlflow as m\n",
            "from langsmith": "from langsmith import traceable\n",
            "importlib.import_module torch": "import importlib\nm = importlib.import_module('torch')\n",
            "aliased importlib": "import importlib as il\nm = il.import_module('transformers')\n",
            "from importlib import_module": "from importlib import import_module as im\nim('peft')\n",
            "builtin __import__ concat": "m = __import__('wan' + 'db')\n",
            "unresolvable dynamic import": "import importlib\ndef f(name):\n    return importlib.import_module(name)\n",
        }
        for label, src in cases.items():
            with self.subTest(case=label):
                hits = self._scan_py(src)
                self.assertTrue(hits, f"guard FAILED TO CATCH planted violation: {label}")

    def test_kill_provider_fine_tuning_endpoints_and_sdk_calls(self):
        cases = {
            "openai fine_tuning literal": "PATH = '/v1/fine_tuning/jobs'\n",
            "openai files literal": "PATH = '/v1/files'\n",
            "openai batches literal": "PATH = '/v1/batches'\n",
            "anthropic messages batches": "PATH = '/v1/messages/batches'\n",
            "gemini tunedModels literal": "URL = 'https://example.edu/v1beta/tunedModels'\n",
            "sdk fine_tuning.jobs.create": "def f(client):\n    return client.fine_tuning.jobs.create(model='m')\n",
            "sdk files.create purpose fine-tune": "def f(client, fh):\n    return client.files.create(file=fh, purpose='fine-tune')\n",
            "dict purpose fine-tune": "BODY = {'purpose': 'fine-tune', 'file': 'x'}\n",
            "string concat endpoint": "PATH = '/v1/' + 'fine_tuning/jobs'\n",
            "f-string endpoint": "def f(base):\n    return f'{base}/v1/fine_tuning/jobs'\n",
            "var-indirected concat": "P = '/v1/'\nQ = P + 'files'\n",
            "getattr fine_tuning": "def f(c):\n    return getattr(c, 'fine_tuning')\n",
            "createTunedModel call": "def f(svc):\n    return svc.createTunedModel(base='m')\n",
            "def train_model": "def train_model(rows):\n    return rows\n",
            "def run_rlhf": "def run_rlhf(rows):\n    return rows\n",
            "def apply_lora": "def apply_lora(weights):\n    return weights\n",
        }
        for label, src in cases.items():
            with self.subTest(case=label):
                hits = self._scan_py(src)
                self.assertTrue(hits, f"guard FAILED TO CATCH planted violation: {label}")

    def test_kill_opt_in_storage_training_flags_and_headers(self):
        cases = {
            "dict store True": "BODY = {'model': 'm', 'store': True}\n",
            "dict store string true": "BODY = {'model': 'm', 'store': 'true'}\n",
            "dict store dynamic var": "def f(flag):\n    return {'model': 'm', 'store': flag}\n",
            "kwarg store True": "def f(send):\n    return send(model='m', store=True)\n",
            "subscript store True": "def f(body):\n    body['store'] = True\n",
            "setdefault store True": "def f(body):\n    body.setdefault('store', True)\n",
            "dict allow_training True": "BODY = {'allow_training': True}\n",
            "kwarg train_on_data True": "def f(send):\n    return send(train_on_data=True)\n",
            "dict training_file": "BODY = {'training_file': 'file-123'}\n",
            "dict validation_file": "BODY = {'validation_file': 'file-456'}\n",
            "header X-OpenAI-Data-Sharing": "HEADERS = {'X-OpenAI-Data-Sharing': 'true'}\n",
            "header x-stainless-store": "HEADERS = {'x-stainless-store': 'true'}\n",
            "header subscript assignment": "def f(h):\n    h['X-Allow-Training'] = '1'\n",
            "header tuple": "HDRS = [('X-OpenAI-Data-Sharing', 'true')]\n",
            "dict tuple store True": "BODY = dict([('store', True)])\n",
        }
        for label, src in cases.items():
            with self.subTest(case=label):
                hits = self._scan_py(src)
                self.assertTrue(hits, f"guard FAILED TO CATCH planted violation: {label}")

    def test_kill_unallowlisted_outbound_http_and_shell_calls(self):
        cases = {
            "httpx in understand": (
                "packages/spine/understand/pipeline.py",
                "import httpx\ndef f():\n    return httpx.post('https://example.edu/x')\n",
            ),
            "urllib.request.urlopen in understand": (
                "packages/spine/understand/prompts.py",
                "import urllib.request\ndef f():\n    return urllib.request.urlopen('https://example.edu/x')\n",
            ),
            "aliased urllib.request in understand": (
                "packages/spine/understand/runs.py",
                "import urllib as u\ndef f():\n    return u.request.urlopen('https://example.edu/x')\n",
            ),
            "requests.post in worker": (
                "packages/spine/worker.py",
                "import requests\ndef f():\n    return requests.post('https://example.edu/x')\n",
            ),
            "http.client in worker": (
                "packages/spine/worker.py",
                "import http.client\ndef f():\n    return http.client.HTTPSConnection('example.edu')\n",
            ),
            "urllib urlopen in api/app.py": (
                "packages/spine/api/app.py",
                "from urllib.request import urlopen\ndef f():\n    return urlopen('https://example.edu')\n",
            ),
            "stream_call outside provider.py": (
                "packages/spine/worker.py",
                "from packages.spine.understand.client import stream_call\n",
            ),
            "shell curl via subprocess": (
                "packages/spine/worker.py",
                "import subprocess\ndef f():\n    subprocess.run(['curl', 'https://example.edu'])\n",
            ),
        }
        for label, (relpath, src) in cases.items():
            with self.subTest(case=label):
                hits = self._scan_py(src, relpath=relpath)
                self.assertTrue(hits, f"guard FAILED TO CATCH planted outbound call: {label}")

    def test_kill_person_data_dataset_exports(self):
        cases = {
            "reports to jsonl": (
                "def dump(cur, tid):\n"
                "    cur.execute('SELECT content_text FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    with open('train_reports.jsonl', 'w') as fh:\n"
                "        fh.write(str(cur.fetchall()))\n"
            ),
            "ai_prose to parquet": (
                "def dump(cur, tid, table):\n"
                "    cur.execute('SELECT prose FROM spine.ai_prose WHERE tenant_id = %s', (tid,))\n"
                "    table.to_parquet('prose_dataset.parquet')\n"
            ),
            "member_contacts write_parquet": (
                "def dump(cur, tid, pq, tbl):\n"
                "    cur.execute('SELECT * FROM spine.member_contacts WHERE tenant_id = %s', (tid,))\n"
                "    pq.write_parquet(tbl, 'contacts.parquet')\n"
            ),
            "Dataset.from_dict on memberships": (
                "def dump(cur, tid, Dataset):\n"
                "    cur.execute('SELECT * FROM spine.memberships WHERE tenant_id = %s', (tid,))\n"
                "    return Dataset.from_dict({'rows': cur.fetchall()})\n"
            ),
            "csv.DictWriter on record_requests": (
                "import csv\n"
                "def dump(cur, tid, fh):\n"
                "    cur.execute('SELECT * FROM spine.record_requests WHERE tenant_id = %s', (tid,))\n"
                "    w = csv.DictWriter(fh, fieldnames=['id'])\n"
                "    w.writeheader()\n"
            ),
        }
        for label, src in cases.items():
            with self.subTest(case=label):
                hits = self._scan_py(src, relpath="packages/spine/export_train.py")
                self.assertTrue(hits, f"guard FAILED TO CATCH planted dataset export: {label}")

    def test_kill_banned_dependencies_in_synthetic_manifests(self):
        bad_pyproject = (
            '[project]\nname = "libration-spine"\nversion = "0.1.0"\n'
            'dependencies = ["fastapi==0.141.1", "transformers==4.50.0"]\n'
        )
        self.assertTrue(scan_pyproject_toml(bad_pyproject))

        bad_opt_pyproject = (
            '[project]\nname = "libration-spine"\nversion = "0.1.0"\n'
            'dependencies = ["fastapi==0.141.1"]\n'
            '[project.optional-dependencies]\ntrain = ["wandb==0.19.0"]\n'
        )
        self.assertTrue(scan_pyproject_toml(bad_opt_pyproject))

        bad_reqs = "fastapi==0.141.1\nwandb==0.19.0 \\\n    --hash=sha256:0000\n"
        self.assertTrue(scan_requirements_txt(bad_reqs))

        bad_docker = 'RUN pip install --no-cache-dir "fastapi==0.141.1" "peft==0.14.0"\n'
        self.assertTrue(scan_dockerfile_pip(bad_docker))

        bad_pkg_json = json.dumps({
            "name": "libration-member-web",
            "dependencies": {"react": "^19.2.0", "posthog-js": "^1.0.0"},
        })
        self.assertTrue(scan_package_json(bad_pkg_json))

        bad_pkg_lock = json.dumps({
            "packages": {"node_modules/langfuse": {"version": "3.0.0"}},
        })
        self.assertTrue(scan_package_lock_json(bad_pkg_lock))

    def test_kill_frontend_training_urls_and_telemetry_sdks(self):
        cases = {
            "import posthog-js": "import posthog from 'posthog-js'\nposthog.init('k')\n",
            "import langfuse": "import { Langfuse } from 'langfuse'\n",
            "dynamic import openai": "const mod = await import('openai')\n",
            "fine_tuning fetch": "fetch('/v1/fine_tuning/jobs', { method: 'POST' })\n",
            "concat fine_tuning fetch": "fetch('/v1/' + 'fine_tuning/jobs')\n",
            "direct api.openai.com": "fetch('https://api.openai.com/v1/chat/completions')\n",
            "store true body": "fetch('/api/x', { body: JSON.stringify({ store: true }) })\n",
            "allow_training key": "const cfg = { allow_training: true }\n",
            "x-openai-data-sharing header": "const h = { 'X-OpenAI-Data-Sharing': 'true' }\n",
        }
        for label, src in cases.items():
            with self.subTest(case=label):
                hits = scan_js_source(src, "web/src/Synthetic.tsx")
                self.assertTrue(hits, f"frontend guard FAILED TO CATCH: {label}")

    def test_positive_controls_lawful_inference_and_manifests_stay_clean(self):
        lawful_py = (
            '"""Explorable docstring mentioning no real endpoints."""\n'
            "import json\n"
            "PATH = '/v1/messages'\n"
            "def build_payload(model: str, user_text: str) -> dict:\n"
            "    return {\n"
            "        'model': model,\n"
            "        'max_tokens': 256,\n"
            "        'stream': True,\n"
            "        'store': False,\n"
            "        'messages': [{'role': 'user', 'content': user_text}],\n"
            "    }\n"
        )
        self.assertEqual(self._scan_py(lawful_py), [])

        lawful_app_parse = (
            "from urllib.request import parse_http_list\n"
            "def headers(h: str) -> list[str]:\n"
            "    return parse_http_list(h)\n"
        )
        self.assertEqual(self._scan_py(lawful_app_parse, relpath="packages/spine/api/app.py"), [])

        lawful_ts = (
            "// Comments mentioning /v1/fine_tuning or posthog-js do not execute\n"
            "import { useState } from 'react'\n"
            "export async function submit(body: unknown) {\n"
            "  return fetch('/api/reports', { method: 'POST', body: JSON.stringify(body) })\n"
            "}\n"
        )
        self.assertEqual(scan_js_source(lawful_ts, "web/src/Lawful.tsx"), [])

        lawful_pyproject = (
            '[project]\nname = "libration-spine"\nversion = "0.1.0"\n'
            'dependencies = ["psycopg[binary]==3.3.4", "fastapi==0.141.1"]\n'
        )
        self.assertEqual(scan_pyproject_toml(lawful_pyproject), [])

        lawful_pkg_json = json.dumps({
            "name": "libration-member-web",
            "dependencies": {"react": "^19.2.0"},
        })
        self.assertEqual(scan_package_json(lawful_pkg_json), [])

    def test_end_to_end_synthetic_tree_walker_catches_planted_file(self):
        """Drive the same `scan_spine_tree` / `scan_web_tree` tree walkers
        against a temporary synthetic repo with a planted training module."""
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            planted_py = root / "packages" / "spine" / "understand" / "sneaky_train.py"
            planted_py.parent.mkdir(parents=True, exist_ok=True)
            planted_py.write_text(
                "import torch as t\n"
                "ENDPOINT = '/v1/' + 'fine_tuning/jobs'\n",
                encoding="utf-8",
            )
            hits = scan_spine_tree(root)
            self.assertTrue(
                any("sneaky_train.py" in h and "torch" in h for h in hits),
                f"expected torch finding in {hits}",
            )
            self.assertTrue(
                any("sneaky_train.py" in h and "fine-tuning endpoint" in h for h in hits),
                f"expected endpoint finding in {hits}",
            )

            planted_ts = root / "web" / "src" / "Sneaky.tsx"
            planted_ts.parent.mkdir(parents=True, exist_ok=True)
            planted_ts.write_text(
                "import posthog from 'posthog-js'\nexport const x = posthog\n",
                encoding="utf-8",
            )
            js_hits = scan_web_tree(root)
            self.assertTrue(
                any("Sneaky.tsx" in h and "posthog-js" in h for h in js_hits),
                f"expected frontend finding in {js_hits}",
            )


if __name__ == "__main__":
    unittest.main()
