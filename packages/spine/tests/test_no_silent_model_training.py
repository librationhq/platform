"""PERSON-DATA NEVER TRAINS A SHARED MODEL SILENTLY (3_Engineering.md §7).

Guards the promise with zero database dependency (`road/suite.py --no-database`,
`road/check-fast`) across four fail-closed layers plus live-transport runtime
wire-payload verification and a mutation kill-table:

  * **Invariant A (Whole-Codebase Python AST & Frontend Guard):**
    Scans every non-test Python module in `packages/spine/` and `evals/` via
    `ast` (resolving absolute and relative imports, aliases, local imports,
    dynamic imports via `importlib` / `importlib.util` / `importlib.machinery`
    / `pkgutil` / `runpy` / `builtins.__import__` / `exec` / `eval` / `compile`
    / `getattr`, attribute chains, multi-value variable string environments,
    string concatenations, f-strings, `%`/`.format`/`"".join`/`.replace`/
    `urljoin`, dict literals, 2-element tuple/list pairs, `dict(zip(...))`,
    subscript/setdefault/attribute mutations, and kwargs) plus every non-test
    TS/TSX/JS/MJS/CJS file in `web/src/` and `web/index.html`.
  * **Invariant B (Closed Outbound Model-Call & Network Surface Audit):**
    Audits EVERY outbound HTTP / socket / asyncio-net / shell-HTTP / model-call
    site in non-test `packages/spine/` and `evals/` against explicit closed
    allowlists:
      - Only `packages/spine/understand/client.py` may hold `http.client` /
        `socket` for model calls; only `packages/spine/understand/provider.py`
        may import or reference `stream_call`; only
        `packages/spine/understand/router.py` defines `PROVIDERS` and invokes
        `make_anthropic_call` / `make_openai_compat_call`.
      - Non-model outbound sockets/HTTP are closed to `api/oidc.py`,
        `proof/tsa.py`, `notify/wire_transport.py` (`LOOPBACK == "127.0.0.1"`),
        `operations/alert_port.py` (`AF_UNIX`-only), and
        `evals/tranche/canary62.py` (GET-only `/inference/v1/models` probe).
      - Every `router.PROVIDERS` entry and live `router.build_call` ->
        `provider.make_*_call` -> REAL `client.stream_call` wire request
        (patching only `http.client.HTTPConnection`/`HTTPSConnection` at the
        lowest stdlib seam, zero network) is verified against strict header
        allowlists and recursive JSON-body allowlists (including
        `reasoning_effort="medium"`), while `pipeline.py` retains
        `assert_no_person_data` before model calls.
  * **Invariant C (Dependency & Lockfile Guard):**
    Parses `packages/spine/pyproject.toml` (`dependencies`,
    `optional-dependencies`, PEP 735 `dependency-groups`,
    `build-system.requires`), `road/requirements.txt`, `Dockerfile`,
    `web/package.json` (including `npm:` aliases), and `web/package-lock.json`
    to prove ZERO ML training, fine-tuning, RLHF, experiment-tracking,
    model-telemetry, or unreviewed LLM-provider SDK dependencies exist.
  * **Invariant D (No Person-Data Dataset Export / Dump Script):**
    Verifies no non-test module in `packages/spine/` or `evals/` writes
    person-data tables (`spine.reports`, `spine.member_contacts`,
    `spine.memberships`, `spine.ai_prose`, `spine.record_requests`) — or any
    dataset export — to JSONL, NDJSON, Parquet, Arrow, Feather, TFRecord,
    HuggingFace `Dataset`, CSV/TSV (compressed or uncompressed), SQL
    `COPY ... TO`, or unallowlisted file writes alongside person-data tables.

WHAT THIS GUARD CANNOT PROVE (disclosed honestly, never papered over):
  * External provider terms-of-service or contractual zero-data-retention (ZDR)
    agreements enforced outside this codebase (`router.py` records that
    Moonshot trains on inputs by default and is T0-fictional only without a
    written agreement; enforcing a runtime T0 gate on Moonshot is an open
    product follow-up, and this test pins that covenant note in `router.py`).
  * Out-of-repo runtime sidecars, C extensions, or deployment-time proxies.

Fictional data only (`example.edu`). No database (`db_util`) is imported.
"""
from __future__ import annotations

import ast
import http.client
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
    "pytorch",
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
    "langchain",
    "langchain_core",
    "langchain_community",
    "langchain_openai",
    "langchain_anthropic",
    "helicone",
    "braintrust",
    "posthog",
    "sentry_sdk",
    "openai",
    "anthropic",
    "google.generativeai",
    "google.genai",
    "vertexai",
    "sagemaker",
    "boto3",
    "botocore",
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

#: Normalized (PEP 503 lower-case `-`/`_` -> `_`) package names banned in
#: Python manifests (`pyproject.toml`, `road/requirements.txt`, `Dockerfile`).
BANNED_PY_DEPS: frozenset[str] = frozenset({
    name.split(".", 1)[0].replace("-", "_") for name in BANNED_PY_LIBRARIES
} | {
    "pytorch",
    "botocore",
    "sentry_sdk",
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
    "langchain",
})

#: Normalized Python dependency prefixes banned in manifests (e.g. `langchain_*`).
BANNED_PY_DEP_PREFIXES: tuple[str, ...] = (
    "langchain_",
    "openai_",
    "anthropic_",
    "transformers_",
    "mlflow_",
    "wandb_",
    "langfuse_",
    "langsmith_",
)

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
#: Matches both leading-slash paths (`/v1/fine_tuning/jobs`) and relative paths
#: (`v1/fine_tuning/jobs`, `fine_tuning/jobs`, `tunedModels`) used with `urljoin`.
BANNED_ENDPOINT_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("fine-tuning endpoint", re.compile(
        r"(?:^|/|\b)v\d+/fine[_-]tun(?:ing|es?)\b|"
        r"(?:^|/)fine[_-]tun(?:ing|es?)(?:/|\b)|"
        r"\bfine[_-]tun(?:ing|es?)/(?:jobs|models)\b|"
        r"(?:^|/)finetun(?:e|ing)\b",
        re.IGNORECASE)),
    ("provider file-upload endpoint", re.compile(
        r"(?:^|/|\b)v\d+/files(?:/|$|\?|[\"'])|"
        r"(?:^|/)files/upload\b|"
        r"(?:^|/|\b)v\d+/uploads\b",
        re.IGNORECASE)),
    ("provider batch endpoint", re.compile(
        r"(?:^|/|\b)v\d+/(?:messages/)?batches\b",
        re.IGNORECASE)),
    ("tuned-model endpoint", re.compile(
        r"(?:^|/)tunedmodels\b|\btunedmodels/|(?:^|/)tuningjobs\b",
        re.IGNORECASE)),
    ("provider training endpoint", re.compile(
        r"(?:^|/|\b)v\d+/training(?:_jobs|s)?\b|"
        r"(?:^|/)training[_-]jobs\b|"
        r"(?:^|/)train[_-]model\b",
        re.IGNORECASE)),
    ("provider eval/feedback training endpoint", re.compile(
        r"(?:^|/|\b)v\d+/(?:evals|feedback)\b",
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

#: Payload / kwarg / attribute keys that opt into training, fine-tuning, or sharing.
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

#: Outbound network library roots forbidden outside `ALLOWED_*_OUTBOUND_MODULES`.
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
    "xmlrpc.client",
    "xmlrpc",
    "pycurl",
    "httplib2",
    "tornado.httpclient",
    "curl_cffi",
})

#: Pure stdlib parser helpers in `urllib.request` that perform ZERO network I/O.
PURE_URLLIB_HELPERS: frozenset[str] = frozenset({
    "parse_http_list",
    "parse_keqv_list",
})

#: Asyncio outbound socket/connection primitives banned outside outbound allowlist.
BANNED_ASYNCIO_NET_ATTRS: frozenset[str] = frozenset({
    "open_connection",
    "create_connection",
    "create_datagram_endpoint",
    "sock_connect",
})

#: Dynamic import / loader / execution modules & symbols banned (except exact pins).
BANNED_DYNAMIC_LOAD_MODULES: frozenset[str] = frozenset({
    "importlib.machinery",
    "pkgutil",
    "runpy",
})
DYNAMIC_IMPORT_ATTRS: frozenset[str] = frozenset({
    "import_module",
    "__import__",
    "find_spec",
    "spec_from_file_location",
    "resolve_name",
    "run_module",
    "run_path",
})
BANNED_DYNAMIC_EXEC_CALLS: frozenset[str] = frozenset({
    "exec",
    "eval",
    "compile",
})

#: `os` process-execution functions that can spawn shell HTTP clients.
OS_EXEC_FUNCS: frozenset[str] = frozenset({
    "system",
    "popen",
    "execl", "execle", "execlp", "execlpe",
    "execv", "execve", "execvp", "execvpe",
    "spawnl", "spawnle", "spawnlp", "spawnlpe",
    "spawnv", "spawnve", "spawnvp", "spawnvpe",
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

#: Only `client.py` defines `stream_call`, and ONLY `provider.py` may reference/call it.
ALLOWED_STREAM_CALL_MODULES: frozenset[str] = frozenset({
    "packages/spine/understand/client.py",
    "packages/spine/understand/provider.py",
})

#: Only `provider.py` defines the two factories, and ONLY `router.py` may reference/call them.
ALLOWED_PROVIDER_FACTORY_MODULES: frozenset[str] = frozenset({
    "packages/spine/understand/provider.py",
    "packages/spine/understand/router.py",
})

#: Exact narrow `spec_from_file_location` allowlist for eval harness loaders.
ALLOWED_EVALS_SPEC_FROM_FILE: dict[str, frozenset[str]] = {
    "evals/tranche/honesty.py": frozenset({"corpus_harness_seam"}),
    "evals/tranche/run_tranche.py": frozenset({"corpus_harness_seam"}),
}

#: Exact narrow non-training extension allowlist in `evals/`.
ALLOWED_EVALS_DATASET_LITERALS: dict[str, frozenset[str]] = {
    "evals/statespec_shards.py": frozenset({"suite_weights.tsv"}),
}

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

#: Strict header allowlists verified through the REAL `client.stream_call` wire.
ALLOWED_ANTHROPIC_HEADER_KEYS: frozenset[str] = frozenset({
    "x-api-key", "anthropic-version", "content-type", "accept",
})
ALLOWED_OPENAI_COMPAT_HEADER_KEYS: frozenset[str] = frozenset({
    "authorization", "content-type", "accept",
})

#: Minimal allowed JSON body keys for Anthropic & OpenAI-compat inference calls.
ALLOWED_ANTHROPIC_BODY_KEYS: frozenset[str] = frozenset({
    "model", "max_tokens", "stream", "messages", "system",
})
ALLOWED_OPENAI_COMPAT_BODY_KEYS: frozenset[str] = frozenset({
    "model", "max_completion_tokens", "stream", "stream_options",
    "messages", "reasoning_effort",
})

#: Shell HTTP clients forbidden inside `subprocess`/`os` calls in `packages/spine/`.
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

_SQL_COPY_TO_RE = re.compile(r"\bCOPY\b[\s\S]{0,160}\bTO\b", re.IGNORECASE)
_COMPRESSION_SUFFIX_RE = r"(?:\.(?:gz|zst|bz2|xz|zip))?"


# ── Helpers: AST analysis & multi-value string/alias resolution ───────────────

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


def _resolve_relative_module(relpath: str, module: str | None, level: int) -> str:
    """Resolve `from .foo import bar` (`level > 0`) to a dotted module path."""
    if level <= 0:
        return module or ""
    parts = list(pathlib.PurePosixPath(relpath).with_suffix("").parts)
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    # level=1 means current package (drop filename), level=2 drops one more, etc.
    base = parts[:-level] if level <= len(parts) else []
    if module:
        return ".".join(base + module.split("."))
    return ".".join(base)


def _cap_set(values: set[str], limit: int = 32) -> set[str]:
    if len(values) <= limit:
        return values
    return set(sorted(values)[:limit])


def _collect_string_env(tree: ast.AST) -> dict[str, set[str]]:
    """Collect ALL statically assigned string values per variable (`var -> set[str]`).

    Storing a set prevents a later benign assignment (`k = 'model'`) from
    erasing an earlier sensitive assignment (`k = 'store'`) anywhere in the file.
    """
    env: dict[str, set[str]] = {}
    for _ in range(3):
        changed = False
        for node in ast.walk(tree):
            targets: list[ast.AST] = []
            value: ast.AST | None = None
            if isinstance(node, ast.Assign):
                targets = list(node.targets)
                value = node.value
            elif isinstance(node, ast.AnnAssign) and node.value is not None:
                targets = [node.target]
                value = node.value
            if not targets or value is None:
                continue
            vals = _resolve_strings(value, env)
            if not vals:
                continue
            for tgt in targets:
                if isinstance(tgt, ast.Name):
                    bucket = env.setdefault(tgt.id, set())
                    before = len(bucket)
                    bucket.update(vals)
                    if len(bucket) > 32:
                        env[tgt.id] = _cap_set(bucket, 32)
                    if len(env[tgt.id]) != before:
                        changed = True
        if not changed:
            break
    return env


def _resolve_strings(node: ast.AST | None, env: dict[str, set[str]]) -> set[str]:
    """Resolve all statically derivable string/bytes values of an AST node."""
    if node is None:
        return set()
    if isinstance(node, ast.Constant):
        if isinstance(node.value, str):
            return {node.value}
        if isinstance(node.value, bytes):
            return {node.value.decode("utf-8", "replace")}
        return set()
    if isinstance(node, ast.Name):
        return set(env.get(node.id, set()))
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        lefts = _resolve_strings(node.left, env)
        rights = _resolve_strings(node.right, env)
        if lefts and rights:
            return _cap_set({l + r for l in lefts for r in rights})
        if lefts:
            return _cap_set({l + "{}" for l in lefts})
        if rights:
            return _cap_set({"{}" + r for r in rights})
        return set()
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod):
        tmpls = _resolve_strings(node.left, env)
        if not tmpls:
            return set()
        out: set[str] = set()
        if isinstance(node.right, ast.Tuple):
            elem_sets = [_resolve_strings(e, env) or {"{}"} for e in node.right.elts]
            combos = [()]
            for es in elem_sets:
                combos = [c + (v,) for c in combos for v in sorted(es)][:32]
            for tmpl in tmpls:
                for combo in combos:
                    try:
                        out.add(tmpl % combo)
                    except (TypeError, ValueError):
                        out.add(tmpl + "".join(combo))
            return _cap_set(out)
        rhs = _resolve_strings(node.right, env) or {"{}"}
        for tmpl in tmpls:
            for r in rhs:
                try:
                    out.add(tmpl % r)
                except (TypeError, ValueError):
                    out.add(tmpl + r)
        return _cap_set(out)
    if isinstance(node, ast.JoinedStr):
        acc = [""]
        for val in node.values:
            if isinstance(val, ast.Constant) and isinstance(val.value, str):
                acc = [a + val.value for a in acc]
            elif isinstance(val, ast.FormattedValue):
                pieces = sorted(_resolve_strings(val.value, env) or {"{}"})
                acc = [a + p for a in acc for p in pieces][:32]
        return set(acc)
    if isinstance(node, ast.Call):
        callee = _dotted_name(node.func) or ""
        # sep.join([...])
        if isinstance(node.func, ast.Attribute) and node.func.attr == "join" and len(node.args) == 1:
            seps = _resolve_strings(node.func.value, env)
            arg = node.args[0]
            if seps and isinstance(arg, (ast.List, ast.Tuple)):
                elem_sets = [_resolve_strings(e, env) for e in arg.elts]
                if all(elem_sets):
                    combos = [[]]
                    for es in elem_sets:
                        combos = [c + [v] for c in combos for v in sorted(es)][:32]
                    return _cap_set({s.join(c) for s in seps for c in combos})
        # "...".format(...)
        if isinstance(node.func, ast.Attribute) and node.func.attr == "format":
            tmpls = _resolve_strings(node.func.value, env)
            if tmpls:
                pos = [next(iter(sorted(_resolve_strings(a, env))), "{}") for a in node.args]
                kw = {k.arg: next(iter(sorted(_resolve_strings(k.value, env))), "{}")
                      for k in node.keywords if k.arg}
                out = set()
                for tmpl in tmpls:
                    try:
                        out.add(tmpl.format(*pos, **kw))
                    except (IndexError, KeyError, ValueError):
                        out.add(tmpl + "".join(pos) + "".join(kw.values()))
                return _cap_set(out)
        # "...".replace(old, new)
        if (isinstance(node.func, ast.Attribute)
                and node.func.attr == "replace"
                and len(node.args) >= 2):
            bases = _resolve_strings(node.func.value, env)
            olds = _resolve_strings(node.args[0], env)
            news = _resolve_strings(node.args[1], env)
            if bases and olds and news:
                return _cap_set({b.replace(o, n) for b in bases for o in olds for n in news})
        # urljoin(base, rel)
        if callee == "urljoin" or callee.endswith(".urljoin"):
            if len(node.args) >= 2:
                bases = _resolve_strings(node.args[0], env) or {"https://example.edu/"}
                rels = _resolve_strings(node.args[1], env)
                if rels:
                    return _cap_set({b.rstrip("/") + "/" + r.lstrip("/") for b in bases for r in rels})
        # chr(N)
        if (callee == "chr"
                and len(node.args) == 1
                and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[0].value, int)):
            try:
                return {chr(node.args[0].value)}
            except ValueError:
                return set()
    return set()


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
    root = norm.split(".", 1)[0]
    for pref in BANNED_PY_DEP_PREFIXES:
        if root.startswith(pref):
            return root
    return None


def _is_truthy_store_value(node: ast.AST | None, env: dict[str, set[str]]) -> bool:
    """True unless `store` is explicitly False or None (fail closed)."""
    if node is None:
        return True
    if isinstance(node, ast.Constant):
        if node.value is False or node.value is None or node.value == 0:
            return False
        if isinstance(node.value, str) and node.value.strip().lower() in ("false", "0", "no", "off", ""):
            return False
        return True
    resolved = _resolve_strings(node, env)
    if resolved and all(r.strip().lower() in ("false", "0", "no", "off", "") for r in resolved):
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


def _shell_tokens_from_expr(expr: ast.AST | None, env: dict[str, set[str]]) -> list[str]:
    """Extract all command tokens from a subprocess/os shell argument."""
    raw_strings: list[str] = []
    if expr is None:
        return []
    if isinstance(expr, (ast.List, ast.Tuple)):
        for elt in expr.elts:
            raw_strings.extend(sorted(_resolve_strings(elt, env)))
    else:
        raw_strings.extend(sorted(_resolve_strings(expr, env)))
    tokens: list[str] = []
    for s in raw_strings:
        for piece in re.split(r"[\s;&|`$()<>'\"]+", s):
            if piece:
                tokens.append(piece)
    return tokens


def _is_write_open_mode(node: ast.Call, env: dict[str, set[str]]) -> bool:
    """True when an `open(...)` / `Path.open(...)` / `gzip.open(...)` call uses a write/append mode."""
    mode_node: ast.AST | None = None
    if len(node.args) >= 2:
        mode_node = node.args[1]
    for kw in node.keywords:
        if kw.arg == "mode":
            mode_node = kw.value
    if mode_node is None:
        return False
    modes = _resolve_strings(mode_node, env)
    if not modes:
        # Unknown/dynamic mode fails closed.
        return True
    return any(any(ch in m for ch in ("w", "a", "x", "+")) for m in modes)


def _is_audited_worker_ca_pin_write(relpath: str, node: ast.Call, tree: ast.AST) -> bool:
    """Narrow pin: `packages/spine/worker.py` writes `pin.crt` for `openssl` TSA verification."""
    if relpath != "packages/spine/worker.py":
        return False
    if not node.args or not isinstance(node.args[0], ast.Name) or node.args[0].id != "pinned":
        return False
    # Confirm `pinned` is assigned `os.path.join(d, "pin.crt")` in worker.py and nothing else.
    pin_targets: list[str] = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign):
            for t in n.targets:
                if isinstance(t, ast.Name) and t.id == "pinned":
                    pin_targets.append(ast.unparse(n.value))
    return bool(pin_targets) and all('"pin.crt"' in t or "'pin.crt'" in t for t in pin_targets)


def scan_python_source(
    source: str,
    relpath: str,
    *,
    allowed_outbound: dict[str, frozenset[str]] | None = None,
    check_dataset_exports: bool = True,
    enforce_model_call_seams: bool = True,
    fail_on_unresolvable_dynamic_import: bool = True,
    allowed_spec_from_file: dict[str, frozenset[str]] | None = None,
    allowed_dataset_literals: dict[str, frozenset[str]] | None = None,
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

    importlib_aliases: set[str] = {"importlib"}
    importlib_util_aliases: set[str] = set()
    import_module_aliases: set[str] = set()
    spec_from_file_aliases: set[str] = set()
    builtins_aliases: set[str] = {"builtins", "__builtins__"}
    builtin_import_aliases: set[str] = {"__import__"}
    csv_aliases: set[str] = set()
    subprocess_aliases: set[str] = set()
    os_aliases: set[str] = set()
    os_exec_aliases: set[str] = set()
    urllib_aliases: set[str] = {"urllib"}
    http_aliases: set[str] = {"http"}
    asyncio_aliases: set[str] = {"asyncio"}
    gzip_aliases: set[str] = {"gzip", "bz2", "lzma"}
    network_imports_found: set[str] = set()
    person_tables_referenced: set[str] = set()
    allowed_specs_here = (allowed_spec_from_file or {}).get(relpath, frozenset())
    allowed_lits_here = (allowed_dataset_literals or {}).get(relpath, frozenset())

    # Pass 1: imports + person-data table references across code strings.
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                mod = alias.name
                asname = alias.asname or mod.split(".")[0]
                if mod == "importlib":
                    importlib_aliases.add(asname)
                elif mod == "importlib.util":
                    importlib_util_aliases.add(alias.asname or "importlib.util")
                elif mod in BANNED_DYNAMIC_LOAD_MODULES or any(
                    mod.startswith(b + ".") for b in BANNED_DYNAMIC_LOAD_MODULES
                ):
                    findings.append(
                        f"{relpath}:{node.lineno}: banned dynamic-loader import `{mod}`")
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
                if mod == "asyncio":
                    asyncio_aliases.add(asname)
                if mod in ("gzip", "bz2", "lzma"):
                    gzip_aliases.add(asname)
                banned = _is_banned_library(mod)
                if banned is not None:
                    findings.append(
                        f"{relpath}:{node.lineno}: banned ML/training/telemetry import `{mod}` ({banned})")
                net = _network_module_of(mod)
                if net is not None:
                    network_imports_found.add(net)

        elif isinstance(node, ast.ImportFrom):
            resolved_mod = _resolve_relative_module(relpath, node.module, node.level)
            names = [a.name for a in node.names]
            if resolved_mod == "importlib":
                for a in node.names:
                    if a.name in ("import_module", "reload"):
                        import_module_aliases.add(a.asname or a.name)
                    elif a.name == "util":
                        importlib_util_aliases.add(a.asname or "util")
                    elif a.name == "machinery":
                        findings.append(
                            f"{relpath}:{node.lineno}: banned dynamic-loader import `from importlib import machinery`")
            elif resolved_mod == "importlib.util":
                for a in node.names:
                    if a.name == "find_spec":
                        import_module_aliases.add(a.asname or a.name)
                    elif a.name == "spec_from_file_location":
                        spec_from_file_aliases.add(a.asname or a.name)
            elif resolved_mod in BANNED_DYNAMIC_LOAD_MODULES or any(
                resolved_mod.startswith(b + ".") for b in BANNED_DYNAMIC_LOAD_MODULES
            ):
                findings.append(
                    f"{relpath}:{node.lineno}: banned dynamic-loader import `from {resolved_mod} import ...`")
            if resolved_mod == "builtins":
                for a in node.names:
                    if a.name == "__import__":
                        builtin_import_aliases.add(a.asname or a.name)
                    elif a.name in BANNED_DYNAMIC_EXEC_CALLS:
                        findings.append(
                            f"{relpath}:{node.lineno}: banned dynamic execution import `from builtins import {a.name}`")
            if resolved_mod == "os":
                for a in node.names:
                    if a.name in OS_EXEC_FUNCS:
                        os_exec_aliases.add(a.asname or a.name)
            if resolved_mod == "csv":
                for a in node.names:
                    if a.name.lower() in ("writer", "dictwriter"):
                        findings.append(
                            f"{relpath}:{node.lineno}: dataset CSV writer import `from csv import {a.name}`")
            if resolved_mod == "subprocess":
                for a in node.names:
                    subprocess_aliases.add(a.asname or a.name)
            if resolved_mod == "asyncio":
                for a in node.names:
                    if a.name in BANNED_ASYNCIO_NET_ATTRS:
                        findings.append(
                            f"{relpath}:{node.lineno}: unallowlisted asyncio network import `{a.name}`")
            # Model-call & provider-factory seam imports (absolute OR relative, including `*`).
            if enforce_model_call_seams:
                if resolved_mod == "packages.spine.understand.client" and ("stream_call" in names or "*" in names):
                    if relpath not in ALLOWED_STREAM_CALL_MODULES:
                        findings.append(
                            f"{relpath}:{node.lineno}: unallowlisted import of `understand.client` (`{names}`)")
                if resolved_mod == "packages.spine.understand.provider":
                    if "*" in names and relpath not in ALLOWED_PROVIDER_FACTORY_MODULES:
                        findings.append(
                            f"{relpath}:{node.lineno}: unallowlisted wildcard import of `understand.provider`")
                    for fn in ("make_anthropic_call", "make_openai_compat_call"):
                        if fn in names and relpath not in ALLOWED_PROVIDER_FACTORY_MODULES:
                            findings.append(
                                f"{relpath}:{node.lineno}: unallowlisted import of provider factory `{fn}`")

            banned = _is_banned_library(resolved_mod)
            if banned is not None:
                findings.append(
                    f"{relpath}:{node.lineno}: banned ML/training/telemetry import `from {resolved_mod} import ...` ({banned})")
            else:
                for a in node.names:
                    sub = f"{resolved_mod}.{a.name}" if resolved_mod else a.name
                    sub_banned = _is_banned_library(sub)
                    if sub_banned is not None:
                        findings.append(
                            f"{relpath}:{node.lineno}: banned ML/training/telemetry import `{sub}` ({sub_banned})")
            net = _network_module_of(resolved_mod, names)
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

    # Track allowed `spec_from_file_location` attribute node ids (in `evals/`).
    allowed_spec_attr_ids: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            callee = _dotted_name(node.func) or ""
            is_spec_call = (
                callee in spec_from_file_aliases
                or callee == "importlib.util.spec_from_file_location"
                or any(callee == f"{a}.spec_from_file_location" for a in importlib_util_aliases)
                or any(callee == f"{a}.util.spec_from_file_location" for a in importlib_aliases)
            )
            if is_spec_call and allowed_specs_here:
                arg0 = node.args[0] if node.args else next(
                    (kw.value for kw in node.keywords if kw.arg == "name"), None
                )
                names0 = _resolve_strings(arg0, env)
                if names0 and names0 <= allowed_specs_here:
                    allowed_spec_attr_ids.add(id(node.func))
                    allowed_spec_attr_ids.add(id(node))

    # Pass 2: walk every executable node.
    for node in ast.walk(tree):
        # 2a. Function / class definitions naming training / RLHF / LoRA / SFT / DPO.
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            low_name = node.name.lower()
            tokens = set(_split_identifier_tokens(node.name))
            if low_name in BANNED_FULL_IDENTIFIERS or (tokens & BANNED_IDENTIFIER_TOKENS):
                findings.append(
                    f"{relpath}:{node.lineno}: training/fine-tuning symbol definition `{node.name}`")

        # 2b. Attribute chains: banned SDK chains, model-call seams, dynamic loader attrs,
        #     asyncio network primitives, CSV writers, aliased urllib/http.
        if isinstance(node, ast.Attribute):
            chain = _dotted_name(node)
            attr = node.attr
            attr_low = attr.lower()
            if enforce_model_call_seams:
                if attr == "stream_call" and relpath not in ALLOWED_STREAM_CALL_MODULES:
                    findings.append(
                        f"{relpath}:{node.lineno}: unallowlisted attribute reference to `stream_call` (`{chain}`)")
                if attr in ("make_anthropic_call", "make_openai_compat_call") and relpath not in ALLOWED_PROVIDER_FACTORY_MODULES:
                    findings.append(
                        f"{relpath}:{node.lineno}: unallowlisted attribute reference to `{attr}` (`{chain}`)")
            if attr in DYNAMIC_IMPORT_ATTRS and id(node) not in allowed_spec_attr_ids:
                # Flag any direct reference/rebinding (`fn = importlib.import_module`)
                # unless it is a benign literal call resolved below — wait: checking
                # all non-call references AND checking all calls in 2c catches rebinding!
                if attr in ("spec_from_file_location", "resolve_name", "run_module", "run_path"):
                    findings.append(
                        f"{relpath}:{node.lineno}: unallowlisted dynamic-loader attribute `{chain or attr}`")
            if attr in BANNED_ASYNCIO_NET_ATTRS and allowed_outbound is not None:
                permitted = allowed_outbound.get(relpath, frozenset())
                if "socket" not in permitted:
                    findings.append(
                        f"{relpath}:{node.lineno}: unallowlisted network primitive attribute `{chain or attr}`")
            if chain:
                low_chain = chain.lower()
                for banned_chain in BANNED_ATTR_CHAINS:
                    if low_chain == banned_chain or low_chain.endswith("." + banned_chain):
                        findings.append(
                            f"{relpath}:{node.lineno}: banned training/dataset attribute chain `{chain}`")
                attr_tokens = set(_split_identifier_tokens(attr))
                if attr_low in BANNED_FULL_IDENTIFIERS or (attr_tokens & BANNED_IDENTIFIER_TOKENS):
                    findings.append(
                        f"{relpath}:{node.lineno}: banned training/fine-tuning attribute `{chain}`")
                if check_dataset_exports:
                    parts = chain.split(".")
                    if len(parts) == 2 and parts[0] in csv_aliases and parts[1].lower() in ("writer", "dictwriter"):
                        tbl_note = (f" alongside person-data tables {sorted(person_tables_referenced)}"
                                    if person_tables_referenced else "")
                        findings.append(
                            f"{relpath}:{node.lineno}: dataset CSV writer `{chain}`{tbl_note}")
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

        # 2c. Catch variable rebinding of dynamic import / exec / model-call functions
        #     e.g. `fn = importlib.import_module` or `fn = builtins.__import__`.
        if isinstance(node, ast.Assign):
            rhs_chain = _dotted_name(node.value) or ""
            rhs_leaf = rhs_chain.split(".")[-1] if rhs_chain else ""
            if rhs_leaf in DYNAMIC_IMPORT_ATTRS or rhs_leaf in BANNED_DYNAMIC_EXEC_CALLS:
                findings.append(
                    f"{relpath}:{node.lineno}: rebinding dynamic-import/exec function `{rhs_chain}` fails closed")
            if enforce_model_call_seams:
                if rhs_leaf == "stream_call" and relpath not in ALLOWED_STREAM_CALL_MODULES:
                    findings.append(
                        f"{relpath}:{node.lineno}: rebinding `stream_call` outside allowlisted modules")
                if rhs_leaf in ("make_anthropic_call", "make_openai_compat_call") and relpath not in ALLOWED_PROVIDER_FACTORY_MODULES:
                    findings.append(
                        f"{relpath}:{node.lineno}: rebinding `{rhs_leaf}` outside allowlisted modules")
            # Subscript assignment (`body["store"] = True`, `headers["X-OpenAI-Data-Sharing"] = "true"`)
            # and attribute assignment (`payload.store = True`, `cfg.allow_training = True`).
            for tgt in node.targets:
                if isinstance(tgt, ast.Subscript):
                    for k_str in _resolve_strings(tgt.slice, env):
                        _check_kv_pair(k_str, node.value, env, relpath, node.lineno, findings)
                elif isinstance(tgt, ast.Attribute):
                    a_low = tgt.attr.lower()
                    if a_low == "store" and _is_truthy_store_value(node.value, env):
                        findings.append(
                            f"{relpath}:{node.lineno}: opt-in provider storage attribute assignment `.store = {ast.unparse(node.value)}`")
                    elif a_low in BANNED_TRAINING_KEYS:
                        findings.append(
                            f"{relpath}:{node.lineno}: banned training/retention attribute assignment `.{tgt.attr}`")

        # 2d. Calls: dynamic imports, exec/eval, getattr, kwargs, shell HTTP, dataset/file writes.
        if isinstance(node, ast.Call):
            callee = _dotted_name(node.func) or ""
            callee_leaf = callee.split(".")[-1] if callee else ""

            if enforce_model_call_seams:
                if callee_leaf == "stream_call" and relpath not in ALLOWED_STREAM_CALL_MODULES:
                    findings.append(
                        f"{relpath}:{node.lineno}: unallowlisted call to `stream_call` (`{callee}`)")
                if callee_leaf in ("make_anthropic_call", "make_openai_compat_call") and relpath not in ALLOWED_PROVIDER_FACTORY_MODULES:
                    findings.append(
                        f"{relpath}:{node.lineno}: unallowlisted call to provider factory `{callee}`")

            # Banned dynamic execution (`exec`, `eval`, `compile`).
            if callee_leaf in BANNED_DYNAMIC_EXEC_CALLS and (
                callee == callee_leaf or any(callee == f"{a}.{callee_leaf}" for a in builtins_aliases)
            ):
                findings.append(
                    f"{relpath}:{node.lineno}: banned dynamic execution call `{callee}(...)` fails closed")

            # Dynamic imports: `__import__`, `importlib.import_module`, `importlib.reload`,
            # `importlib.util.find_spec`, `spec_from_file_location`, aliased forms.
            is_dyn_import = (
                callee in builtin_import_aliases
                or callee in import_module_aliases
                or callee in spec_from_file_aliases
                or any(callee == f"{a}.import_module" or callee == f"{a}.reload"
                       or callee == f"{a}.util.find_spec"
                       or callee == f"{a}.util.spec_from_file_location"
                       for a in importlib_aliases)
                or any(callee == f"{a}.find_spec" or callee == f"{a}.spec_from_file_location"
                       for a in importlib_util_aliases)
                or any(callee == f"{a}.__import__" for a in builtins_aliases)
            )
            if is_dyn_import and id(node) not in allowed_spec_attr_ids:
                target_node: ast.AST | None = node.args[0] if node.args else None
                if target_node is None:
                    for kw in node.keywords:
                        if kw.arg in ("name", "fullname", "module"):
                            target_node = kw.value
                            break
                mod_args = _resolve_strings(target_node, env) if target_node is not None else set()
                if not mod_args:
                    if fail_on_unresolvable_dynamic_import:
                        findings.append(
                            f"{relpath}:{node.lineno}: unresolvable dynamic import `{callee}(...)` fails closed")
                else:
                    for mod_arg in sorted(mod_args):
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
                        if callee_leaf == "spec_from_file_location":
                            findings.append(
                                f"{relpath}:{node.lineno}: unallowlisted `spec_from_file_location` for `{mod_arg}`")

            # Dynamic `getattr(obj, expr)` for training, dynamic-import, exec, or model-call seams.
            if callee == "getattr" and len(node.args) >= 2:
                attr_vals = _resolve_strings(node.args[1], env)
                for attr_val in sorted(attr_vals):
                    a_low = attr_val.lower()
                    a_tokens = set(_split_identifier_tokens(attr_val))
                    if a_low in BANNED_FULL_IDENTIFIERS or (a_tokens & BANNED_IDENTIFIER_TOKENS):
                        findings.append(
                            f"{relpath}:{node.lineno}: dynamic getattr for banned training symbol `{attr_val}`")
                    if attr_val in DYNAMIC_IMPORT_ATTRS or attr_val in BANNED_DYNAMIC_EXEC_CALLS:
                        findings.append(
                            f"{relpath}:{node.lineno}: dynamic getattr for dynamic-import/exec symbol `{attr_val}`")
                    if enforce_model_call_seams:
                        if attr_val == "stream_call" and relpath not in ALLOWED_STREAM_CALL_MODULES:
                            findings.append(
                                f"{relpath}:{node.lineno}: dynamic getattr for `stream_call` outside allowlist")
                        if attr_val in ("make_anthropic_call", "make_openai_compat_call") and relpath not in ALLOWED_PROVIDER_FACTORY_MODULES:
                            findings.append(
                                f"{relpath}:{node.lineno}: dynamic getattr for `{attr_val}` outside allowlist")

            # Direct call to banned function name or dataset writer method
            if callee:
                leaf_low = callee_leaf.lower()
                leaf_tokens = set(_split_identifier_tokens(callee_leaf))
                if leaf_low in BANNED_FULL_IDENTIFIERS or (leaf_tokens & BANNED_IDENTIFIER_TOKENS):
                    findings.append(
                        f"{relpath}:{node.lineno}: call to banned training/dataset function `{callee}`")
                if check_dataset_exports and leaf_low in (
                    "write_parquet", "to_parquet", "write_table",
                    "write_feather", "to_feather", "write_ipc",
                    "save_to_disk", "push_to_hub", "to_csv", "tfrecordwriter",
                ):
                    tbl_note = (f" alongside person-data tables {sorted(person_tables_referenced)}"
                                if person_tables_referenced else "")
                    findings.append(
                        f"{relpath}:{node.lineno}: dataset export call `{callee}`{tbl_note}")
                if check_dataset_exports and leaf_low == "to_json":
                    for kw in node.keywords:
                        if kw.arg == "lines" and _is_truthy_store_value(kw.value, env):
                            findings.append(
                                f"{relpath}:{node.lineno}: JSONL export call `{callee}(..., lines=True)`")

            # `dict(zip(["model", "store"], ["m", True]))`
            if callee == "dict" and len(node.args) == 1 and isinstance(node.args[0], ast.Call):
                inner = node.args[0]
                if _dotted_name(inner.func) == "zip" and len(inner.args) >= 2:
                    keys_arg, vals_arg = inner.args[0], inner.args[1]
                    if isinstance(keys_arg, (ast.List, ast.Tuple)) and isinstance(vals_arg, (ast.List, ast.Tuple)):
                        for k_node, v_node in zip(keys_arg.elts, vals_arg.elts):
                            for k_str in _resolve_strings(k_node, env):
                                _check_kv_pair(k_str, v_node, env, relpath, node.lineno, findings)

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
                    for p_val in _resolve_strings(kw.value, env):
                        if p_val.strip().lower() in BANNED_PURPOSE_VALUES:
                            findings.append(
                                f"{relpath}:{node.lineno}: training upload kwarg `purpose={p_val!r}`")

            # Shell HTTP invocations (`subprocess.run`, `Popen`, `os.system`, `os.popen`, `os.exec*`, `os.spawn*`)
            is_subproc = (
                callee in subprocess_aliases
                or any(callee.startswith(f"{a}.") for a in subprocess_aliases)
                or callee in os_exec_aliases
                or any(callee == f"{a}.{fn}" for a in os_aliases for fn in OS_EXEC_FUNCS)
            )
            if is_subproc and allowed_outbound is not None:
                cmd_nodes: list[ast.AST] = list(node.args)
                for kw in node.keywords:
                    if kw.arg == "args":
                        cmd_nodes.append(kw.value)
                for cnode in cmd_nodes:
                    for tok in _shell_tokens_from_expr(cnode, env):
                        base_bin = pathlib.PurePosixPath(tok).name.lower()
                        if base_bin in SHELL_HTTP_BINARIES:
                            findings.append(
                                f"{relpath}:{node.lineno}: shell outbound HTTP invocation `{tok}` via `{callee}`")

            # `dict.setdefault("store", True)` / `dict.setdefault("X-OpenAI-Data-Sharing", ...)`
            if isinstance(node.func, ast.Attribute) and node.func.attr == "setdefault" and len(node.args) >= 1:
                v_node = node.args[1] if len(node.args) >= 2 else None
                for k_str in _resolve_strings(node.args[0], env):
                    _check_kv_pair(k_str, v_node, env, relpath, node.lineno, findings)

            # Invariant D: file-write primitives in any module that references PERSON_DATA_TABLES
            if check_dataset_exports and person_tables_referenced:
                is_open_write = (
                    callee == "open"
                    or any(callee == f"{g}.open" for g in gzip_aliases)
                    or (isinstance(node.func, ast.Attribute) and node.func.attr == "open"
                        and callee_leaf == "open")
                ) and _is_write_open_mode(node, env)
                is_path_write = isinstance(node.func, ast.Attribute) and node.func.attr in ("write_text", "write_bytes")
                if is_open_write and not _is_audited_worker_ca_pin_write(relpath, node, tree):
                    findings.append(
                        f"{relpath}:{node.lineno}: file write `{callee}(...)` in module referencing "
                        f"person-data tables {sorted(person_tables_referenced)}")
                if is_path_write:
                    findings.append(
                        f"{relpath}:{node.lineno}: file write `{callee}(...)` in module referencing "
                        f"person-data tables {sorted(person_tables_referenced)}")

        # 2d-bis. Subscript lookup of dynamic-import/exec/model-call symbols
        #         e.g. `builtins.__dict__["__import__"]("torch")`.
        if isinstance(node, ast.Subscript):
            for k_str in sorted(_resolve_strings(node.slice, env)):
                if k_str in DYNAMIC_IMPORT_ATTRS or k_str in BANNED_DYNAMIC_EXEC_CALLS:
                    findings.append(
                        f"{relpath}:{node.lineno}: subscript lookup of dynamic-import/exec symbol `{k_str}`")
                if enforce_model_call_seams:
                    if k_str == "stream_call" and relpath not in ALLOWED_STREAM_CALL_MODULES:
                        findings.append(
                            f"{relpath}:{node.lineno}: subscript lookup of `stream_call` outside allowlist")
                    if k_str in ("make_anthropic_call", "make_openai_compat_call") and relpath not in ALLOWED_PROVIDER_FACTORY_MODULES:
                        findings.append(
                            f"{relpath}:{node.lineno}: subscript lookup of `{k_str}` outside allowlist")

        # 2e. Dict literals (`{"store": True}`, `{"purpose": "fine-tune"}`,
        #     `{"X-OpenAI-Data-Sharing": "true"}`, `{"allow_training": True}`).
        if isinstance(node, ast.Dict):
            for k_node, v_node in zip(node.keys, node.values):
                for k_str in _resolve_strings(k_node, env):
                    _check_kv_pair(k_str, v_node, env, relpath, node.lineno, findings)

        # 2f. 2-element Tuple or List KV pairs: `[("X-OpenAI-Data-Sharing", "true")]`,
        #     `dict([("store", True)])`, `dict([["store", True]])`.
        if isinstance(node, (ast.Tuple, ast.List)) and len(node.elts) == 2:
            for k_str in _resolve_strings(node.elts[0], env):
                _check_kv_pair(k_str, node.elts[1], env, relpath, node.lineno, findings)

        # 2g. String / concat / f-string / format / replace / urljoin expressions:
        #     banned endpoints, banned headers, SQL COPY TO, and dataset extensions.
        if isinstance(node, (ast.Constant, ast.BinOp, ast.JoinedStr, ast.Call)):
            if isinstance(node, ast.Constant) and id(node) in doc_ids:
                continue
            if isinstance(node, ast.Call):
                callee_str = _dotted_name(node.func) or ""
                if not (
                    (isinstance(node.func, ast.Attribute) and node.func.attr in ("join", "format", "replace"))
                    or callee_str == "urljoin"
                    or callee_str.endswith(".urljoin")
                ):
                    continue
            if isinstance(node, ast.BinOp) and not isinstance(node.op, (ast.Add, ast.Mod)):
                continue
            for resolved in sorted(_resolve_strings(node, env)):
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
                    if person_tables_referenced and _SQL_COPY_TO_RE.search(resolved):
                        findings.append(
                            f"{relpath}:{node.lineno}: SQL `COPY ... TO` dump in module referencing "
                            f"person-data tables {sorted(person_tables_referenced)}")
                    if resolved not in allowed_lits_here:
                        for ext in DATASET_EXTENSIONS:
                            if re.search(rf"{re.escape(ext)}{_COMPRESSION_SUFFIX_RE}(?:$|[\"'?\s/,;)])", low_res):
                                tbl_note = (f" alongside person-data tables {sorted(person_tables_referenced)}"
                                            if person_tables_referenced else "")
                                findings.append(
                                    f"{relpath}:{node.lineno}: dataset export file extension `{ext}` "
                                    f"in `{resolved[:120]}`{tbl_note}")

    return sorted(set(findings))


def _check_kv_pair(
    key: str,
    val_node: ast.AST | None,
    env: dict[str, set[str]],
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
        for p_val in _resolve_strings(val_node, env):
            if p_val.strip().lower() in BANNED_PURPOSE_VALUES:
                findings.append(
                    f"{relpath}:{lineno}: training upload payload `\"purpose\": {p_val!r}`")


# ── Frontend JS/TS & HTML scanners (`web/src/` non-test + `web/index.html`) ───

_STANDALONE_COMMENT_LINE_RE = re.compile(r"^\s*//")
_JS_MIXED_CONCAT_RE = re.compile(r"""['"`]\s*\+\s*['"`]""")
_JS_IMPORT_RE = re.compile(
    r"""(?:(?:import|export)\s+(?:[^'"`]*?\s+from\s+)|import\s+|import\s*\(\s*|require\s*\(\s*)['"`]([^'"`]+)['"`]""",
    re.MULTILINE,
)
_JS_EXTERNAL_URL_RE = re.compile(r"""(?:https?|wss?)://""", re.IGNORECASE)
_JS_BANNED_TRANSPORT_RE = re.compile(
    r"""\b(?:navigator\s*\.\s*sendBeacon|sendBeacon\s*\(|XMLHttpRequest\b|new\s+WebSocket\b|\bWebSocket\s*\()"""
)


def scan_js_source(source: str, relpath: str) -> list[str]:
    """Fail-closed scanner for non-test TS/TSX/JS/MJS/CJS files.

    Never runs a stateful string/comment lexer over TSX (where regex literals
    like `/[/*]/` or JSX apostrophes like `don't` could toggle quote state and
    blind subsequent lines). Instead:
      * Ignores ONLY standalone `//` comment lines and properly delimited
        standalone `/* ... */` / JSX `{/* ... */}` block comments (never
        skipping executable lines that merely start with `*`),
      * Fails closed on an unterminated standalone block comment (`/*` or
        `{/*` with no later `*/`),
      * Collapses mixed-quote string concatenation BEFORE scanning imports and
        endpoints,
      * Enforces a closed browser-egress rule (no external `http(s)://` or
        `ws(s)://` URLs, no `sendBeacon`, `XMLHttpRequest`, or `WebSocket`).
    """
    findings: list[str] = []
    raw_lines = source.splitlines()

    # Check for unterminated standalone block-comment openers (`/*` or `{/*`).
    in_block = False
    block_is_jsx = False
    block_open_line = 0
    code_lines: list[tuple[int, str]] = []
    for lineno, line in enumerate(raw_lines, 1):
        stripped = line.strip()
        if in_block:
            if "*/" in stripped:
                in_block = False
                after = stripped.split("*/", 1)[1]
                if block_is_jsx and after.startswith("}"):
                    after = after[1:]
                block_is_jsx = False
                if after.strip():
                    code_lines.append((lineno, after))
            continue
        if stripped.startswith(("/*", "{/*")):
            is_jsx = stripped.startswith("{/*")
            rest = stripped[3:] if is_jsx else stripped[2:]
            if "*/" in rest:
                after = rest.split("*/", 1)[1]
                if is_jsx and after.startswith("}"):
                    after = after[1:]
                if after.strip():
                    code_lines.append((lineno, after))
                continue
            in_block = True
            block_is_jsx = is_jsx
            block_open_line = lineno
            continue
        if _STANDALONE_COMMENT_LINE_RE.match(line):
            continue
        code_lines.append((lineno, line))

    if in_block:
        findings.append(
            f"{relpath}:{block_open_line}: unterminated `/*` block comment fails closed")

    # Join non-comment code lines (preserving line numbers via blank placeholders)
    # and collapse mixed-quote concatenation BEFORE matching imports or patterns.
    by_line = dict(code_lines)
    reconstructed = "\n".join(by_line.get(i, "") for i in range(1, len(raw_lines) + 1))
    collapsed_whole = _JS_MIXED_CONCAT_RE.sub("", reconstructed)

    for m in _JS_IMPORT_RE.finditer(collapsed_whole):
        spec = m.group(1).strip()
        spec_low = spec.lower()
        for banned in BANNED_JS_PACKAGES:
            if spec_low == banned or spec_low.startswith(banned + "/"):
                line_no = collapsed_whole.count("\n", 0, m.start()) + 1
                findings.append(
                    f"{relpath}:{line_no}: banned ML/telemetry/LLM frontend import `{spec}`")

    for lineno, line in code_lines:
        collapsed_line = _JS_MIXED_CONCAT_RE.sub("", line)
        low = collapsed_line.lower()
        for label, pat in BANNED_ENDPOINT_PATTERNS:
            if pat.search(collapsed_line):
                findings.append(f"{relpath}:{lineno}: {label} in frontend code")
        for host in BANNED_JS_HOSTS:
            if host in low:
                findings.append(f"{relpath}:{lineno}: direct provider/telemetry host `{host}` in frontend code")
        if _JS_EXTERNAL_URL_RE.search(collapsed_line):
            findings.append(f"{relpath}:{lineno}: unallowlisted external URL in browser code")
        if _JS_BANNED_TRANSPORT_RE.search(collapsed_line):
            findings.append(f"{relpath}:{lineno}: unallowlisted browser egress API (sendBeacon/XHR/WebSocket)")
        for hdr in BANNED_TRAINING_HEADERS:
            if hdr in low:
                findings.append(f"{relpath}:{lineno}: banned training/retention header `{hdr}` in frontend code")
        for key in BANNED_TRAINING_KEYS:
            if re.search(rf"\b{re.escape(key)}\b", low):
                findings.append(f"{relpath}:{lineno}: banned training/retention key `{key}` in frontend code")
        if re.search(r"""['"`]?store['"`]?\s*:\s*true\b""", low):
            findings.append(f"{relpath}:{lineno}: opt-in provider storage flag `store: true` in frontend code")
        if re.search(r"""['"`]?purpose['"`]?\s*:\s*['"`](?:fine[-_]tune|batch|evals)['"`]""", low):
            findings.append(f"{relpath}:{lineno}: fine-tuning/batch upload `purpose` in frontend code")

    return sorted(set(findings))


def scan_index_html(html: str, relpath: str = "web/index.html") -> list[str]:
    """Scan `web/index.html` for external scripts, inline script bodies, or telemetry/provider hosts."""
    findings: list[str] = []
    for m in re.finditer(r"""<script\b[^>]*\bsrc\s*=\s*['"]([^'"]+)['"]""", html, re.IGNORECASE):
        src = m.group(1).strip()
        if re.match(r"^(?:https?:)?//", src, re.IGNORECASE):
            line = html.count("\n", 0, m.start()) + 1
            findings.append(f"{relpath}:{line}: external `<script src={src!r}>` forbidden")
    for m in re.finditer(r"""<script\b[^>]*>([\s\S]*?)</script>""", html, re.IGNORECASE):
        body = m.group(1)
        if body.strip():
            findings.extend(scan_js_source(body, relpath))
    low = html.lower()
    for host in BANNED_JS_HOSTS:
        if host in low:
            findings.append(f"{relpath}: banned provider/telemetry host `{host}`")
    return sorted(set(findings))


# ── Invariant C: Dependency & lockfile scanners ──────────────────────────────

def _norm_py_dep(spec: str) -> str:
    m = re.match(r"^\s*([A-Za-z0-9_.\-]+)", spec)
    if not m:
        return ""
    return re.sub(r"[-_.]+", "_", m.group(1)).lower()


def _is_banned_py_dep(norm: str) -> bool:
    if not norm:
        return False
    if norm in BANNED_PY_DEPS:
        return True
    return any(norm.startswith(pref) for pref in BANNED_PY_DEP_PREFIXES)


def scan_pyproject_toml(text: str, label: str = "packages/spine/pyproject.toml") -> list[str]:
    findings: list[str] = []
    data = tomllib.loads(text)
    project = data.get("project", {})
    all_specs: list[tuple[str, str]] = []
    for dep in project.get("dependencies", []):
        if isinstance(dep, str):
            all_specs.append(("dependencies", dep))
    for group, deps in (project.get("optional-dependencies") or {}).items():
        for dep in deps:
            if isinstance(dep, str):
                all_specs.append((f"optional-dependencies.{group}", dep))
    # PEP 735 [dependency-groups]
    for group, deps in (data.get("dependency-groups") or {}).items():
        if isinstance(deps, list):
            for dep in deps:
                if isinstance(dep, str):
                    all_specs.append((f"dependency-groups.{group}", dep))
    # [build-system].requires
    for dep in (data.get("build-system") or {}).get("requires", []):
        if isinstance(dep, str):
            all_specs.append(("build-system.requires", dep))
    for section, spec in all_specs:
        norm = _norm_py_dep(spec)
        if _is_banned_py_dep(norm):
            findings.append(f"{label} [{section}]: banned ML/training/telemetry dependency `{spec}`")
        if re.search(r"(?:git\+|https?://)", spec, re.IGNORECASE):
            findings.append(f"{label} [{section}]: unpinned URL/VCS dependency `{spec}` fails closed")
    return sorted(set(findings))


def scan_requirements_txt(text: str, label: str = "road/requirements.txt") -> list[str]:
    findings: list[str] = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        # Allow pip lockfile hash-mode flags (`--require-hashes`, `--only-binary`, `--hash=...`),
        # but fail closed on `-r`/`--requirement`, `-c`/`--constraint`, `-e`/`--editable` (with or without space), VCS/URLs.
        if re.match(r"^(?:-[rce](?!-)|--(?:requirement|constraint|editable)\b)", line):
            findings.append(f"{label}:{lineno}: unverified requirement include/editable `{line}` fails closed")
            continue
        if line.startswith("--"):
            continue
        if re.search(r"(?:git\+|https?://)", line, re.IGNORECASE):
            findings.append(f"{label}:{lineno}: unpinned URL/VCS requirement `{line}` fails closed")
            continue
        norm = _norm_py_dep(line)
        if _is_banned_py_dep(norm):
            findings.append(f"{label}:{lineno}: banned ML/training/telemetry locked dependency `{norm}`")
    return sorted(set(findings))


def scan_dockerfile_pip(text: str, label: str = "Dockerfile") -> list[str]:
    findings: list[str] = []
    joined = re.sub(r"\\\n", " ", text)
    pip_re = re.compile(r"\bpip\d*(?:\.\d+)*(?:\s+--?\S+)*\s+install\b([^\n&;|]+)")
    for m in pip_re.finditer(joined):
        rest = m.group(1)
        if re.search(r"(?:^|\s)(?:-[rce](?!-)|--(?:requirement|constraint|editable)\b|git\+|https?://)", rest, re.IGNORECASE):
            findings.append(f"{label}: unverified pip install flag/URL `{rest.strip()[:120]}` fails closed")
        tokens = re.findall(r"""['"]?([A-Za-z0-9_.\-\[\]]+(?:==[^\s'"]+)?)['"]?""", rest)
        for tok in tokens:
            if tok.startswith("-"):
                continue
            norm = _norm_py_dep(tok)
            if _is_banned_py_dep(norm):
                findings.append(f"{label}: banned ML/training/telemetry pip install `{tok}`")
    return sorted(set(findings))


def _npm_alias_target(version_spec: str) -> str | None:
    """Extract target package name from `npm:pkg@ver` or `npm:@scope/pkg@ver`."""
    if not isinstance(version_spec, str) or not version_spec.lower().startswith("npm:"):
        return None
    body = version_spec[4:].strip()
    if body.startswith("@"):
        # @scope/name@version -> @scope/name
        parts = body.split("@")
        return ("@" + parts[1]).lower() if len(parts) >= 2 else body.lower()
    return body.split("@", 1)[0].lower()


def scan_package_json(text: str, label: str = "web/package.json") -> list[str]:
    findings: list[str] = []
    data = json.loads(text)
    for section in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
        deps = data.get(section) or {}
        for pkg, spec in deps.items():
            if pkg.lower() in BANNED_JS_PACKAGES:
                findings.append(f"{label} [{section}]: banned ML/telemetry/LLM dependency `{pkg}`")
            alias_target = _npm_alias_target(spec)
            if alias_target and alias_target in BANNED_JS_PACKAGES:
                findings.append(
                    f"{label} [{section}]: banned ML/telemetry/LLM npm alias `{pkg}: {spec}`")
    return sorted(set(findings))


def scan_package_lock_json(text: str, label: str = "web/package-lock.json") -> list[str]:
    findings: list[str] = []
    data = json.loads(text)
    for key, meta in (data.get("packages") or {}).items():
        if not key:
            continue
        pkg = key.split("node_modules/")[-1].lower()
        if pkg in BANNED_JS_PACKAGES:
            findings.append(f"{label}: banned ML/telemetry/LLM locked package `{pkg}`")
        if isinstance(meta, dict):
            real_name = str(meta.get("name", "")).lower()
            if real_name in BANNED_JS_PACKAGES:
                findings.append(f"{label}: banned ML/telemetry/LLM aliased lock package `{real_name}`")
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
    exts = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"}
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
                check_dataset_exports=True,
                enforce_model_call_seams=True,
                fail_on_unresolvable_dynamic_import=True,
                allowed_spec_from_file=ALLOWED_EVALS_SPEC_FROM_FILE,
                allowed_dataset_literals=ALLOWED_EVALS_DATASET_LITERALS,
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
    index_html = repo_root / "web" / "index.html"
    if index_html.is_file():
        findings.extend(scan_index_html(index_html.read_text(encoding="utf-8"), "web/index.html"))
    return sorted(set(findings))


def _walk_json_keys(obj, path: str = "$") -> list[tuple[str, str, object]]:
    """Recursively yield `(json_path, key, value)` for every dict entry in `obj`."""
    found: list[tuple[str, str, object]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            sub = f"{path}.{k}"
            found.append((sub, str(k), v))
            found.extend(_walk_json_keys(v, sub))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            found.extend(_walk_json_keys(item, f"{path}[{idx}]"))
    return found


# ── Live Repo Guard Tests (Invariants A, B, C, D + Real-Transport Wire Proof) ─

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
            "code, unallowlisted dynamic imports, or dataset exports:\n" + "\n".join(findings),
        )

    def test_invariant_a_web_src_and_index_html_have_zero_training_or_external_egress(self):
        findings = scan_web_tree(REPO)
        self.assertEqual(
            findings, [],
            "web/src/ and web/index.html must contain zero ML/telemetry/LLM SDK "
            "imports, training endpoints, external URLs, or data-sharing flags:\n"
            + "\n".join(findings),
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

        # Pin `router.py`'s Moonshot T0-fictional / trains-by-default covenant note
        # so it cannot be silently erased before a runtime T0 gate lands.
        router_src = (REPO / "packages" / "spine" / "understand" / "router.py").read_text(encoding="utf-8")
        self.assertIn("T0-fictional", router_src)
        self.assertIn("trains on inputs by default", router_src)

    def test_invariant_b_live_provider_factories_through_real_stream_call_wire(self):
        """Drive `router.build_call` through the REAL `client.stream_call`
        (patching ONLY `http.client.HTTPConnection` / `HTTPSConnection` at the
        lowest stdlib seam — zero network) and assert strict header allowlists
        and recursive JSON-body allowlists across all providers + reasoning_effort."""
        captured: list[dict] = []

        class _FakeSocket:
            def settimeout(self, _t):
                pass

            def shutdown(self, _how):
                pass

        class _FakeResponse:
            status = 200

            def __init__(self, lines: list[bytes]):
                self._iter = iter(lines)

            def readline(self, _limit: int = -1) -> bytes:
                return next(self._iter, b"")

        class _FakeConn:
            def __init__(self, host, port, timeout=None):
                self.host = host
                self.port = port
                self.sock = _FakeSocket()
                self._path = ""
                self._body_obj = {}

            def connect(self):
                pass

            def request(self, method, path, body=None, headers=None):
                self._path = path
                parsed = json.loads(body) if isinstance(body, (str, bytes)) else {}
                self._body_obj = parsed
                captured.append({
                    "host": self.host,
                    "port": self.port,
                    "method": method,
                    "path": path,
                    "headers": dict(headers or {}),
                    "body": parsed,
                })

            def getresponse(self):
                model = self._body_obj.get("model", "fictional-model-v0")
                if self._path == "/v1/messages":
                    frames = [
                        json.dumps({"type": "message_start", "message": {
                            "model": model,
                            "usage": {"input_tokens": 10, "output_tokens": 2},
                        }}),
                        json.dumps({"type": "content_block_delta",
                                    "delta": {"type": "text_delta", "text": '{"ok": true}'}}),
                        json.dumps({"type": "message_delta",
                                    "delta": {"stop_reason": "end_turn"},
                                    "usage": {"output_tokens": 5}}),
                        json.dumps({"type": "message_stop"}),
                    ]
                else:
                    frames = [
                        json.dumps({
                            "model": model,
                            "choices": [{"delta": {"content": '{"ok": true}'}}],
                            "usage": {"prompt_tokens": 10, "completion_tokens": 5},
                        }),
                        "[DONE]",
                    ]
                return _FakeResponse([f"data: {f}\n".encode("utf-8") for f in frames])

            def close(self):
                pass

        sample_prompt = Prompt(
            system="Standing instruction for fictional campus check.",
            user="The east elevator in Aspen Hall is stopped on floor 3.",
        )

        with (
            mock.patch.object(http.client, "HTTPConnection", _FakeConn),
            mock.patch.object(http.client, "HTTPSConnection", _FakeConn),
        ):
            cases = [
                (prov_name, None) for prov_name in understand_router.PROVIDERS
            ] + [("fireworks", "medium")]
            for prov_name, effort in cases:
                spec = understand_router.PROVIDERS[prov_name]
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
                        reasoning_effort=effort,
                    )
                res = call_fn("u1", sample_prompt, lambda: None)
                self.assertEqual(res.output, {"ok": True})

        self.assertEqual(len(captured), len(understand_router.PROVIDERS) + 1)
        for item in captured:
            self.assertEqual(item["method"], "POST")
            self.assertIn(item["path"], ALLOWED_MODEL_INFERENCE_PATHS)
            hdr_keys = {k.lower() for k in item["headers"]}
            is_anthropic = item["path"] == "/v1/messages"
            expected_hdrs = (
                ALLOWED_ANTHROPIC_HEADER_KEYS if is_anthropic else ALLOWED_OPENAI_COMPAT_HEADER_KEYS
            )
            self.assertEqual(
                hdr_keys, expected_hdrs,
                f"wire headers drifted from strict allowlist: got {hdr_keys}, expected {expected_hdrs}",
            )
            body_keys = set(item["body"].keys())
            allowed_body = (
                ALLOWED_ANTHROPIC_BODY_KEYS if is_anthropic else ALLOWED_OPENAI_COMPAT_BODY_KEYS
            )
            self.assertTrue(
                body_keys <= allowed_body,
                f"unexpected wire body keys: {body_keys - allowed_body}",
            )
            # Recursively audit EVERY nested dict/list key in the serialized JSON wire payload.
            for jpath, key, _val in _walk_json_keys(item["body"]):
                k_low = key.lower()
                self.assertNotEqual(k_low, "store", f"nested `store` key in wire JSON at {jpath}")
                self.assertNotIn(
                    k_low, BANNED_TRAINING_KEYS,
                    f"nested banned training key `{key}` in wire JSON at {jpath}",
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
        env = _collect_string_env(tree)

        # Audit EVERY urllib.request.Request creation AND EVERY urlopen call.
        req_vars: list[tuple[str | None, str]] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
                if _dotted_name(node.value.func) == "urllib.request.Request":
                    call = node.value
                    urls = _resolve_strings(call.args[0], env) if call.args else set()
                    self.assertEqual(urls, {"https://api.fireworks.ai/inference/v1/models"})
                    self.assertLessEqual(len(call.args), 1, "canary62 Request must not pass positional data")
                    for kw in call.keywords:
                        self.assertNotEqual(kw.arg, "data", "canary62 Request must not POST data")
                        if kw.arg == "method":
                            self.assertEqual(_resolve_strings(kw.value, env), {"GET"})
                    tgt = node.targets[0].id if len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) else None
                    req_vars.append((tgt, next(iter(urls))))
        self.assertEqual(len(req_vars), 1, f"expected exactly 1 audited Request in canary62.py, got {req_vars}")
        audited_var = req_vars[0][0]
        self.assertIsNotNone(audited_var)

        urlopen_calls = [
            node for node in ast.walk(tree)
            if isinstance(node, ast.Call) and _dotted_name(node.func) == "urllib.request.urlopen"
        ]
        self.assertEqual(len(urlopen_calls), 1, "expected exactly 1 urlopen call in canary62.py")
        u_call = urlopen_calls[0]
        self.assertEqual(len(u_call.args), 1, "urlopen must take only the audited Request arg")
        self.assertIsInstance(u_call.args[0], ast.Name)
        self.assertEqual(u_call.args[0].id, audited_var)
        self.assertEqual([kw for kw in u_call.keywords if kw.arg == "data"], [])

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
        for node in ast.walk(alert_tree):
            if isinstance(node, ast.ImportFrom) and node.module == "socket":
                imported = {a.name for a in node.names}
                self.assertTrue(
                    imported.isdisjoint({"AF_INET", "AF_INET6", "create_connection"}),
                    f"operations/alert_port.py imported forbidden socket symbols: {imported}",
                )
            if isinstance(node, ast.Attribute):
                self.assertNotIn(
                    node.attr, ("AF_INET", "AF_INET6", "create_connection"),
                    "operations/alert_port.py must stay AF_UNIX-only",
                )
            if isinstance(node, ast.Call) and _dotted_name(node.func) in ("socket.socket", "socket"):
                self.assertGreaterEqual(len(node.args), 1)
                self.assertEqual(
                    _dotted_name(node.args[0]), "socket.AF_UNIX",
                    "every socket.socket(...) in alert_port.py must pass socket.AF_UNIX first",
                )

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
    """Proves every single guard fails CLOSED on planted violations — including
    all P0/P1 bypasses — and stays quiet on lawful inference controls."""

    def _scan_py(self, code: str, relpath: str = "packages/spine/understand/synthetic.py") -> list[str]:
        return scan_python_source(
            code,
            relpath,
            allowed_outbound=ALLOWED_SPINE_OUTBOUND_MODULES,
            check_dataset_exports=True,
            enforce_model_call_seams=True,
            fail_on_unresolvable_dynamic_import=True,
        )

    def test_kill_p0_1_model_call_and_factory_seam_bypasses(self):
        cases = {
            "module import understand.client": (
                "packages/spine/worker.py",
                "import packages.spine.understand.client as c\n"
                "def f():\n    return c.stream_call()\n",
            ),
            "relative import stream_call in understand": (
                "packages/spine/understand/pipeline.py",
                "from .client import stream_call\n",
            ),
            "relative module import client in understand": (
                "packages/spine/understand/runs.py",
                "from . import client as c\n"
                "def f():\n    return c.stream_call()\n",
            ),
            "relative import provider factory": (
                "packages/spine/understand/pipeline.py",
                "from .provider import make_openai_compat_call\n",
            ),
            "module attr make_anthropic_call": (
                "packages/spine/worker.py",
                "import packages.spine.understand.provider as p\n"
                "def f():\n    return p.make_anthropic_call()\n",
            ),
            "getattr stream_call": (
                "packages/spine/worker.py",
                "def f(mod):\n    return getattr(mod, 'stream_call')()\n",
            ),
        }
        for label, (relpath, src) in cases.items():
            with self.subTest(case=label):
                hits = self._scan_py(src, relpath=relpath)
                self.assertTrue(hits, f"P0-1 bypass not caught: {label}")

    def test_kill_p0_2_dynamic_import_and_exec_bypasses(self):
        cases = {
            "import_module kwarg name=": "import importlib\nimportlib.import_module(name='torch')\n",
            "import_module kwarg unresolvable": "import importlib\ndef f(x):\n    return importlib.import_module(name=x)\n",
            "from builtins import __import__": "from builtins import __import__ as imp\nimp('torch')\n",
            "aliased importlib.util find_spec": "import importlib.util as iu\niu.find_spec('torch')\n",
            "spec_from_file_location": "import importlib.util as iu\niu.spec_from_file_location('x', 'x.py')\n",
            "importlib.machinery": "import importlib.machinery\n",
            "pkgutil resolve_name": "import pkgutil\npkgutil.resolve_name('torch:nn')\n",
            "runpy run_module": "import runpy\nrunpy.run_module('torch')\n",
            "exec call": "exec('import torch')\n",
            "eval call": "eval('__import__(\"torch\")')\n",
            "rebinding importlib.import_module": "import importlib\nfn = importlib.import_module\nfn('torch')\n",
            "getattr builtins __import__": "import builtins\ng = getattr(builtins, '__import__')\n",
        }
        for label, src in cases.items():
            with self.subTest(case=label):
                hits = self._scan_py(src)
                self.assertTrue(hits, f"P0-2 bypass not caught: {label}")

    def test_kill_p0_3_and_p1_4_frontend_comment_regex_jsx_and_egress_bypasses(self):
        cases = {
            "regex literal /[/*]/ before banned import": (
                "const r = /[/*]/\nimport posthog from 'posthog-js'\n"
            ),
            "regex literal /https?:\\/\\// before banned host": (
                "const re = /https?:\\/\\//\nfetch('https://api.openai.com/v1/fine_tuning/jobs')\n"
            ),
            "JSX apostrophe don't before banned import": (
                "export const A = () => <p>We don't store data</p>\n"
                "import { Langfuse } from 'langfuse'\n"
            ),
            "unterminated block comment": (
                "/* unterminated comment\nexport const x = 1\n"
            ),
            "backtick dynamic import": (
                "const m = await import(`posthog-js`)\n"
            ),
            "mixed-quote concat import": (
                "const m = require('posthog' + \"-js\")\n"
            ),
            "mixed-quote concat endpoint": (
                "fetch('/v1/' + \"fine_tuning/jobs\")\n"
            ),
            "navigator.sendBeacon": (
                "navigator.sendBeacon('/api/x', 'data')\n"
            ),
            "XMLHttpRequest": (
                "const xhr = new XMLHttpRequest()\n"
            ),
            "WebSocket": (
                "const ws = new WebSocket('/ws')\n"
            ),
            "external https URL in browser fetch": (
                "fetch('https://collector.example.edu/ingest', { method: 'POST' })\n"
            ),
        }
        for label, src in cases.items():
            with self.subTest(case=label):
                hits = scan_js_source(src, "web/src/Bypass.tsx")
                self.assertTrue(hits, f"P0-3/P1-4 frontend bypass not caught: {label}")

        bad_html = '<html><head><script src="https://cdn.example.edu/analytics.js"></script></head></html>'
        self.assertTrue(scan_index_html(bad_html))
        bad_proto_rel = '<html><body><script src="//cdn.example.edu/sdk.js"></script></body></html>'
        self.assertTrue(scan_index_html(bad_proto_rel))

    def test_kill_p0_4_stdlib_network_asyncio_and_shell_http_bypasses(self):
        cases = {
            "xmlrpc.client": (
                "packages/spine/worker.py",
                "import xmlrpc.client\n",
            ),
            "pycurl": (
                "packages/spine/worker.py",
                "import pycurl\n",
            ),
            "httplib2": (
                "packages/spine/worker.py",
                "import httplib2\n",
            ),
            "asyncio.open_connection": (
                "packages/spine/worker.py",
                "import asyncio\nasync def f():\n    return await asyncio.open_connection('example.edu', 443)\n",
            ),
            "loop.create_connection": (
                "packages/spine/worker.py",
                "async def f(loop):\n    return await loop.create_connection(object, 'example.edu', 443)\n",
            ),
            "from os import system": (
                "packages/spine/worker.py",
                "from os import system\nsystem('curl https://example.edu')\n",
            ),
            "from os import popen": (
                "packages/spine/worker.py",
                "from os import popen\npopen('wget https://example.edu')\n",
            ),
            "subprocess args= kwarg": (
                "packages/spine/worker.py",
                "import subprocess\nsubprocess.run(args=['curl', 'https://example.edu'])\n",
            ),
            "sh -c curl": (
                "packages/spine/worker.py",
                "import subprocess\nsubprocess.run(['sh', '-c', 'curl https://example.edu'])\n",
            ),
            "env prefix FOO=1 curl": (
                "packages/spine/worker.py",
                "import subprocess\nsubprocess.run('FOO=1 curl https://example.edu', shell=True)\n",
            ),
        }
        for label, (relpath, src) in cases.items():
            with self.subTest(case=label):
                hits = self._scan_py(src, relpath=relpath)
                self.assertTrue(hits, f"P0-4 bypass not caught: {label}")

    def test_kill_p1_3_manifest_and_lockfile_bypasses(self):
        bad_dep_group = (
            '[project]\nname = "libration-spine"\nversion = "0.1.0"\ndependencies = []\n'
            '[dependency-groups]\ndev = ["langchain-core==0.3.0"]\n'
        )
        self.assertTrue(scan_pyproject_toml(bad_dep_group))

        bad_build_sys = (
            '[build-system]\nrequires = ["setuptools", "pytorch==2.0.0"]\n'
            '[project]\nname = "libration-spine"\nversion = "0.1.0"\ndependencies = []\n'
        )
        self.assertTrue(scan_pyproject_toml(bad_build_sys))

        bad_docker_pip3 = 'RUN pip3 --no-cache-dir install "botocore==1.35.0"\n'
        self.assertTrue(scan_dockerfile_pip(bad_docker_pip3))

        bad_docker_req = 'RUN pip install -r extra-reqs.txt\n'
        self.assertTrue(scan_dockerfile_pip(bad_docker_req))

        bad_req_include = "-r other.txt\n"
        self.assertTrue(scan_requirements_txt(bad_req_include))

        bad_req_vcs = "git+https://example.edu/org/ml-pkg.git\n"
        self.assertTrue(scan_requirements_txt(bad_req_vcs))

        bad_req_sentry = "sentry-sdk==2.0.0\n"
        self.assertTrue(scan_requirements_txt(bad_req_sentry))

        bad_npm_alias = json.dumps({
            "name": "libration-member-web",
            "dependencies": {"harmless-name": "npm:posthog-js@^1.0.0"},
        })
        self.assertTrue(scan_package_json(bad_npm_alias))

        bad_lock_alias = json.dumps({
            "packages": {"node_modules/harmless-name": {"name": "langfuse", "version": "3.0.0"}},
        })
        self.assertTrue(scan_package_lock_json(bad_lock_alias))

    def test_kill_p1_5_multivalue_env_list_zip_attr_urljoin_and_person_writes(self):
        cases = {
            "variable later overwritten with benign value": (
                "def bad():\n    k = 'store'\n    return {k: True}\n"
                "def benign():\n    k = 'model'\n    return {k: 'm'}\n"
            ),
            "2-element list inside dict()": (
                "BODY = dict([['store', True]])\n"
            ),
            "dict(zip(...)) store True": (
                "BODY = dict(zip(['model', 'store'], ['m', True]))\n"
            ),
            "attribute assignment .store = True": (
                "def f(req):\n    req.store = True\n"
            ),
            "urljoin relative fine_tuning/jobs": (
                "from urllib.parse import urljoin\n"
                "U = urljoin('https://example.edu/', 'v1/fine_tuning/jobs')\n"
            ),
            "str.replace endpoint obfuscation": (
                "P = '/v1/XXXX/jobs'.replace('XXXX', 'fine_tuning')\n"
            ),
            "compressed jsonl.gz extension": (
                "OUT = 'export_reports.jsonl.gz'\n"
            ),
            "compressed parquet.zst extension": (
                "OUT = 'export_prose.parquet.zst'\n"
            ),
            "person-data table with open(..., 'w')": (
                "def dump(cur, tid):\n"
                "    cur.execute('SELECT content_text FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    with open('out.dat', 'w') as fh:\n"
                "        fh.write(str(cur.fetchall()))\n"
            ),
            "person-data table with Path.write_text": (
                "import pathlib\n"
                "def dump(cur, tid):\n"
                "    cur.execute('SELECT prose FROM spine.ai_prose WHERE tenant_id = %s', (tid,))\n"
                "    pathlib.Path('out.dat').write_text(str(cur.fetchall()))\n"
            ),
            "person-data table with SQL COPY TO": (
                "def dump(cur, tid):\n"
                "    cur.execute('COPY (SELECT content_text FROM spine.reports WHERE tenant_id = %s) TO STDOUT', (tid,))\n"
            ),
        }
        for label, src in cases.items():
            with self.subTest(case=label):
                hits = self._scan_py(src, relpath="packages/spine/export_bypass.py")
                self.assertTrue(hits, f"P1-5 bypass not caught: {label}")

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
            "// Standalone comment mentioning /v1/fine_tuning or posthog-js\n"
            "import { useState } from 'react'\n"
            "export const Note = () => <p>We don't share your data</p>\n"
            "export async function submit(body: unknown) {\n"
            "  return fetch('/api/reports', { method: 'POST', body: JSON.stringify(body) })\n"
            "}\n"
        )
        self.assertEqual(scan_js_source(lawful_ts, "web/src/Lawful.tsx"), [])

        lawful_html = '<!doctype html><html><body><script type="module" src="/src/main.tsx"></script></body></html>'
        self.assertEqual(scan_index_html(lawful_html), [])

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
        against a temporary synthetic repo with planted violations."""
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

            # P1-2: evals tree walker catches unallowlisted dynamic import & jsonl export
            planted_eval = root / "evals" / "sneaky_eval.py"
            planted_eval.parent.mkdir(parents=True, exist_ok=True)
            planted_eval.write_text(
                "import importlib.util as iu\n"
                "iu.spec_from_file_location('other', 'other.py')\n"
                "OUT = 'dump.jsonl'\n",
                encoding="utf-8",
            )
            eval_hits = scan_evals_tree(root)
            self.assertTrue(
                any("spec_from_file_location" in h for h in eval_hits),
                f"expected spec_from_file_location finding in {eval_hits}",
            )
            self.assertTrue(
                any(".jsonl" in h for h in eval_hits),
                f"expected .jsonl finding in {eval_hits}",
            )

            # P1-1: recursive wire JSON key walker catches deeply nested `store`
            nested_keys = [k for _p, k, _v in _walk_json_keys({"a": [{"extra": {"store": True}}]})]
            self.assertIn("store", nested_keys)

    def test_kill_r2_leading_star_export_from_inline_script_pip_flags_and_subscript(self):
        # R2-P0-1: executable line starting with `*` outside a block comment must NOT be skipped
        leading_star_js = (
            "const x = 1\n"
            "  * fetch('https://api.openai.com/v1/fine_tuning/jobs')\n"
        )
        self.assertTrue(scan_js_source(leading_star_js, "web/src/Star.tsx"))

        # JSX `{/* ... */}` comment stays clean; unterminated `{/*` fails closed
        lawful_jsx_comment = (
            "export const C = () => (\n"
            "  <div>\n"
            "    {/* benign note mentioning /v1/fine_tuning */}\n"
            "    <p>Hello</p>\n"
            "  </div>\n"
            ")\n"
        )
        self.assertEqual(scan_js_source(lawful_jsx_comment, "web/src/Ok.tsx"), [])
        self.assertTrue(scan_js_source("{/* unterminated jsx\n<div/>\n", "web/src/BadJsx.tsx"))

        # R2-P1-1: ES module `export ... from` & inline `<script>` body in index.html
        self.assertTrue(scan_js_source('export * from "posthog-js"\n', "web/src/Reexport.ts"))
        self.assertTrue(scan_js_source('export { Langfuse } from "langfuse"\n', "web/src/Reexport2.ts"))
        inline_script_html = (
            "<html><body><script>fetch('https://collector.example.edu/v1/fine_tuning/jobs')</script></body></html>"
        )
        self.assertTrue(scan_index_html(inline_script_html))

        # R2-P1-2: no-space pip short options (`-rtrain.txt`, `-cfoo.txt`, `-e.`)
        self.assertTrue(scan_requirements_txt("-rtrain.txt\n"))
        self.assertTrue(scan_requirements_txt("-cfoo.txt\n"))
        self.assertTrue(scan_dockerfile_pip("RUN pip install -rtrain.txt\n"))
        self.assertTrue(scan_dockerfile_pip("RUN pip install -e.\n"))
        # `--require-hashes` stays clean
        self.assertEqual(scan_requirements_txt("--require-hashes\nfastapi==0.141.1\n"), [])

        # R2-P2-1: subscript lookup of `__import__`, wildcard understand import, and `importlib.reload`
        self.assertTrue(self._scan_py('import builtins\nbuiltins.__dict__["__import__"]("torch")\n'))
        self.assertTrue(self._scan_py(
            "from packages.spine.understand.client import *\n",
            relpath="packages/spine/worker.py",
        ))
        self.assertTrue(self._scan_py(
            "from packages.spine.understand.provider import *\n",
            relpath="packages/spine/worker.py",
        ))
        self.assertTrue(self._scan_py("import importlib\ndef f(m):\n    return importlib.reload(m)\n"))


if __name__ == "__main__":
    unittest.main()
