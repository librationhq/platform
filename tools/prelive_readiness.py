#!/usr/bin/env python3
"""Pre-live readiness verification CLI (3_Engineering.md §8 & GOAL.md).

Strictly read-only, strictly offline, Python 3.14 standard-library CLI that
evaluates every code-verifiable pre-live readiness gate without network access,
database access, repository mutations, or executing code from the target tree.

Exit codes:
  0  Report generated cleanly (and all evaluated gates ready when --exit-code)
  1  One or more evaluated gates are not ready / blocked (only with --exit-code)
  2  Input validation, unsafe path/file, I/O, or usage refusal
"""
from __future__ import annotations

import argparse
import ast
import builtins
from collections import Counter
from dataclasses import dataclass
import errno
import hashlib
import json
import os
import pathlib
import re
import runpy
import stat
import sys
import tomllib
from typing import Any
import unicodedata

TOOL_REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(TOOL_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(TOOL_REPO_ROOT))

from packages.spine import pii  # noqa: E402
from road import codeowners, dependencies, expected_failures, scan, tier  # noqa: E402

SCHEMA_VERSION = 1
MAX_READ_BYTES = 16 * 1024 * 1024
WALL_1_STATUS_TEXT = "BLOCKED (requires explicit Founder authorization — Wall 1)"

LINE_CAPS: dict[str, int] = {
    "AGENTS.md": 80,
    "CLAUDE.md": 80,
    "3_Engineering.md": 300,
    "REVIEW.md": 120,
}

REQUIRED_WALL_CLASSES: tuple[str, ...] = (
    "WALL-FOUNDER",
    "WALL-LAW",
    "WALL-RULE",
    "WALL-CHECKS",
    "WALL-WORDS",
    "FLOOR-TEST",
    "FLOOR",
)

# Public critical paths that target road/path_map.toml MUST classify into their
# exact required wall/floor classes (never mentioning WALL-FOUNDER path names).
CRITICAL_PATH_CLASSES: tuple[tuple[str, str], ...] = (
    ("3_Engineering.md", "WALL-LAW"),
    ("AGENTS.md", "WALL-LAW"),
    ("CLAUDE.md", "WALL-LAW"),
    ("GOAL.md", "WALL-LAW"),
    ("OPERATIONS.md", "WALL-LAW"),
    ("REVIEW.md", "WALL-RULE"),
    ("road/path_map.toml", "WALL-RULE"),
    ("road/tier.py", "WALL-RULE"),
    (".github/CODEOWNERS", "WALL-RULE"),
    (".github/workflows/road.yml", "WALL-RULE"),
    ("evals/run_evals.py", "WALL-CHECKS"),
    ("PROMPTS_RATIFICATION.md", "WALL-WORDS"),
    ("PRODUCT_RULINGS.md", "WALL-WORDS"),
    ("db/apply_harness.py", "FLOOR-TEST"),
    ("packages/spine/tests/test_policy_floors.py", "FLOOR-TEST"),
    ("packages/spine/tests/test_fictional_register.py", "FLOOR-TEST"),
    ("packages/spine/tests/test_schema_immutability.py", "FLOOR-TEST"),
    ("packages/spine/tests/test_appeal_permanence.py", "FLOOR-TEST"),
    ("packages/spine/tests/test_appeals.py", "FLOOR"),
    ("packages/spine/tests/test_migrations.py", "FLOOR"),
)

FROZEN_THROUGH_VERSION = 147
MIGRATION_ZERO_VERSIONS = frozenset(range(1, 8))
_MIGRATION_ENTRY_RE = re.compile(r"([0-9]{4})_[a-z0-9_]+\.(?:sql|ledger\.toml)\Z")
_SQL_NAME_RE = re.compile(r"([0-9]{4})_[a-z0-9_]+\.sql\Z")
_LEDGER_NAME_RE = re.compile(r"([0-9]{4})_[a-z0-9_]+\.ledger\.toml\Z")
_LEDGER_KEYS = frozenset({"weakenings", "always_triggers", "enable_rls", "widening"})
_FOUR_DIGITS_RE = re.compile(r"[0-9]{4}\Z")
_DOLLAR_TAG_RE = re.compile(r"\$([A-Za-z_][A-Za-z0-9_]*)?\$")

_VENDOR_DIRS = frozenset({
    "node_modules", ".next", "dist", "build", ".venv", "__pycache__", ".git",
})
_CODE_SOURCE_PREFIXES = ("packages/", "road/", "evals/", "tools/")
_BUILD_ARTIFACT_DIRS = frozenset({"build", "dist"})
_KEY_SKIP_SUFFIXES = (".pyc",)
_PII_SKIP_SUFFIXES = (".pyc", ".sha256")
_PII_SELF_TEST_REL = "packages/spine/tests/test_fictional_register.py"

# Narrow founder-pinned historical record exemptions from test_fictional_register.py
# stored strictly by digest (zero non-fictional literals, zero WALL-FOUNDER paths).
_EXEMPT_COMMIT_TRAILER_SHA256: dict[str, frozenset[str]] = {
    "evidence/": frozenset({
        "cd29c5ac348a026a3ec5286890908fffb5bf6ab77f20672171be323a70c95026",
    }),
}
_EXEMPT_VERBATIM_PHONE_SHA256: frozenset[tuple[str, str]] = frozenset({
    ("research/FORK_SWEEP_RAW.md",
     "a28583fa6bb7d64371561ad4c4d8beef22b78b808ea89665d4cc01aee6a4105d"),
    ("research/FORK_SWEEP_RAW.md",
     "8a59780bb8cd2ba022bfa5ba2ea3b6e07af17a7d8b30c1f9b3390e36f69019e4"),
    ("exchange/blind-investigation-2026-09-01/FABLE-RECORD.md",
     "7a8e1bad42416f9a364e27b5494f2499090def39371344dfe39915f3c5dd1a75"),
    ("fix_plan.md",
     "905a43770135d0e3915dc6e53354c7f71b9619a37adef11e55e6876dd5f2501e"),
})

REQUIRED_SURFACES_BY_CATEGORY: dict[str, tuple[str, ...]] = {
    "floor_probes": (
        "db/apply_harness.py",
        "packages/spine/tests/test_appeal_permanence.py",
        "packages/spine/tests/test_fictional_register.py",
        "packages/spine/tests/test_policy_floors.py",
        "packages/spine/tests/test_schema_immutability.py",
    ),
    "security_promises": (
        "packages/spine/tests/test_access_matrix.py",
        "packages/spine/tests/test_appeals.py",
        "packages/spine/tests/test_confession.py",
        "packages/spine/tests/test_consent_carveout.py",
        "packages/spine/tests/test_delivery_receipt_matrix.py",
        "packages/spine/tests/test_member_surface_floor.py",
        "packages/spine/tests/test_pii.py",
        "packages/spine/tests/test_send_policy.py",
        "packages/spine/tests/test_stale_clock.py",
        "packages/spine/tests/test_tenancy_guard.py",
        "packages/spine/tests/test_understand.py",
    ),
    "proof_and_export": (
        "packages/spine/tests/test_proof_export.py",
        "packages/spine/tests/test_proof_verify.py",
        "packages/spine/tests/test_process_export.py",
        "packages/spine/tests/test_third_party_verifier.py",
        "verifier/verify_libration_export.py",
    ),
    "deletion_surge_and_harm_risk": (
        "packages/spine/tests/test_ac10_crash_replay.py",
        "packages/spine/tests/test_alarm_waiting_holds.py",
        "packages/spine/tests/test_console.py",
        "packages/spine/tests/test_damper.py",
        "packages/spine/tests/test_freeze.py",
        "packages/spine/tests/test_intake.py",
        "packages/spine/tests/test_page_delivery.py",
        "packages/spine/tests/test_restore_reach.py",
        "evals/run_evals.py",
    ),
}

_JS_REGEX_PRECEDING_WORDS = frozenset({
    "return", "case", "throw", "in", "of", "typeof", "void",
    "delete", "new", "yield", "await", "else", "do",
})
_JS_REGEX_PRECEDING_CHARS = frozenset("([{,;:=!?&|^~+*%<>-")
_VITEST_MODIFIERS = frozenset({
    "fails", "only", "skip", "todo", "concurrent", "sequential",
    "shuffle", "each", "for", "skipIf", "runIf", "extend",
})
_IDENT_RE = re.compile(r"[A-Za-z_$][A-Za-z0-9_$]*")
_HEX_40_PLUS_RE = re.compile(r"(?<![0-9A-Za-z])[0-9a-fA-F]{40,}(?![0-9A-Za-z])")
_DIGITS_10_PLUS_RE = re.compile(r"(?<![0-9A-Fa-f])\d{10,}(?![0-9A-Fa-f])")
_BACKTICK_RUN_RE = re.compile(r"`+")
_MD_PROSE_ESCAPE_RE = re.compile(r"([\\\[\]()!|<>`])")
_MACOS_OS_SYMLINKS = {
    "/tmp": "private/tmp",
    "/var": "private/var",
    "/etc": "private/etc",
}


class ReadinessError(Exception):
    """Base error that causes a clean CLI refusal with exit code 2."""


class UnsafePathError(ReadinessError):
    """Raised when --repo or a relative path violates path safety."""


class UnsafeFileError(ReadinessError):
    """Raised when a target file is a symlink, FIFO, or otherwise non-regular."""


@dataclass(frozen=True)
class GateResult:
    number: int
    id: str
    name: str
    status: str  # "pass" | "fail" | "blocked"
    ready: bool
    evaluated_in_overall: bool
    summary: str
    details: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {
            "number": self.number,
            "id": self.id,
            "name": self.name,
            "status": self.status,
            "ready": self.ready,
            "evaluated_in_overall": self.evaluated_in_overall,
            "summary": self.summary,
            "details": self.details,
        }


# ---------------------------------------------------------------------------
# Sanitization & Safe Markdown Formatting
# ---------------------------------------------------------------------------

def _redact_secrets_and_pii(text: str) -> str:
    """Redact key shapes, non-fictional emails, and non-fictional phones from output text."""
    text = scan.KEYS.sub("<redacted-secret>", text)
    raw = text.encode("utf-8", errors="replace")
    raw = pii.EMAIL.sub(
        lambda m: m.group(0) if pii.registered_email(m.group(0)) else b"<redacted-email>",
        raw,
    )
    raw = pii.PHONE.sub(
        lambda m: m.group(0) if pii.ALLOWED_PHONE.search(m.group(0)) else b"<redacted-phone>",
        raw,
    )
    return raw.decode("utf-8", errors="replace")


def sanitize_text(text: str) -> str:
    """Strip C0/C1/Cf/bidi/control chars and scrub secrets, PII, 40-hex SHAs & 10-digit runs."""
    chars: list[str] = []
    for ch in str(text):
        if ch in ("\n", "\r", "\t"):
            chars.append(" ")
            continue
        cat = unicodedata.category(ch)
        if cat in ("Cc", "Cf", "Cs", "Zl", "Zp"):
            continue
        chars.append(ch)
    cleaned = "".join(chars)
    cleaned = _redact_secrets_and_pii(cleaned)
    cleaned = _HEX_40_PLUS_RE.sub("<redacted-hex>", cleaned)
    cleaned = _DIGITS_10_PLUS_RE.sub("<redacted-digits>", cleaned)
    return cleaned


def _path_carries_secret_or_pii(rel: str) -> bool:
    if scan.KEYS.search(rel):
        return True
    raw = rel.encode("utf-8", errors="replace")
    if any(not pii.registered_email(hit) for hit in pii.EMAIL.findall(raw)):
        return True
    if any(not pii.ALLOWED_PHONE.search(hit) for hit in pii.PHONE.findall(raw)):
        return True
    return False


def safe_display_path(rel: str, guard: WallGuard) -> str:
    """Return a leak-free display label for a repo-relative path."""
    if guard.is_founder_path(rel):
        return "<protected:WALL-FOUNDER>"
    if _path_carries_secret_or_pii(rel):
        return "<redacted-filename>"
    return sanitize_text(rel)


def _sanitize_payload(obj: Any) -> Any:
    """Recursively sanitize every string in the final JSON/Markdown payload."""
    if isinstance(obj, str):
        return sanitize_text(obj)
    if isinstance(obj, list):
        return [_sanitize_payload(item) for item in obj]
    if isinstance(obj, dict):
        return {sanitize_text(str(k)): _sanitize_payload(v) for k, v in obj.items()}
    return obj


def md_escape_prose(text: str) -> str:
    """Escape prose/table cells against Markdown link, image, pipe, HTML, and fence injection."""
    cleaned = sanitize_text(text)
    return _MD_PROSE_ESCAPE_RE.sub(r"\\\1", cleaned)


def md_code_span(text: str) -> str:
    """CommonMark §6.1 dynamic backtick fencing for inline code spans."""
    cleaned = sanitize_text(text)
    max_run = max((len(m.group(0)) for m in _BACKTICK_RUN_RE.finditer(cleaned)), default=0)
    fence = "`" * (max_run + 1)
    needs_padding = bool(cleaned) and (
        cleaned.startswith("`")
        or cleaned.endswith("`")
        or (cleaned.startswith(" ") and cleaned.endswith(" ") and any(c != " " for c in cleaned))
    )
    if needs_padding:
        return f"{fence} {cleaned} {fence}"
    return f"{fence}{cleaned}{fence}"


# ---------------------------------------------------------------------------
# Hardened Read-Only I/O
# ---------------------------------------------------------------------------

def _has_control_chars(text: str) -> bool:
    return any(ord(ch) < 32 or ord(ch) == 127 for ch in text)


def _is_allowed_os_symlink(prefix: str) -> bool:
    if sys.platform != "darwin":
        return False
    expected = _MACOS_OS_SYMLINKS.get(prefix)
    if expected is None:
        return False
    try:
        return os.readlink(prefix) == expected
    except OSError:
        return False


def _validate_path_chain(abs_path: str) -> None:
    """Reject any non-OS symlink along every prefix of an absolute path."""
    parts = [seg for seg in abs_path.split("/") if seg]
    cur = ""
    for seg in parts:
        cur = f"{cur}/{seg}"
        try:
            st = os.lstat(cur)
        except OSError as exc:
            raise UnsafePathError(f"cannot access target path component ({type(exc).__name__})") from None
        if stat.S_ISLNK(st.st_mode):
            if _is_allowed_os_symlink(cur):
                continue
            raise UnsafePathError("refused non-OS symlink along --repo path")
        if not stat.S_ISDIR(st.st_mode):
            raise UnsafePathError("--repo path component is not a directory")


def validate_repo_root(raw_path: str) -> pathlib.Path:
    """Validate --repo strictly: reject '..' and non-OS symlinks; return real dir Path."""
    if not raw_path or _has_control_chars(raw_path):
        raise UnsafePathError("--repo must be a non-empty path without control characters")
    normalized_sep = raw_path.replace("\\", "/")
    raw_parts = normalized_sep.split("/")
    if any(part == ".." for part in raw_parts):
        raise UnsafePathError("refused '..' traversal segment in --repo")
    if os.path.isabs(raw_path):
        collapsed = "/" + "/".join(p for p in raw_parts if p not in ("", "."))
    else:
        cwd = os.getcwd()
        rel_clean = "/".join(p for p in raw_parts if p not in ("", "."))
        collapsed = f"{cwd}/{rel_clean}" if rel_clean else cwd
    _validate_path_chain(collapsed)
    try:
        st = os.lstat(collapsed)
    except OSError as exc:
        raise UnsafePathError(f"cannot stat --repo directory ({type(exc).__name__})") from None
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
        raise UnsafePathError("--repo must be a real directory, not a symlink or file")
    return pathlib.Path(os.path.realpath(collapsed))


def _check_rel_path(rel: str) -> list[str]:
    if not rel or rel.startswith("/") or "\\" in rel or _has_control_chars(rel):
        raise UnsafePathError("invalid repository-relative path")
    parts = rel.split("/")
    if any(seg in ("", ".", "..") for seg in parts):
        raise UnsafePathError("refused traversal or empty segment in relative path")
    tier.require_portable_name(rel)
    return parts


def _walk_dir_components_no_symlinks(repo_root: pathlib.Path, dir_parts: list[str]) -> pathlib.Path:
    cur = repo_root
    for seg in dir_parts:
        cur = cur / seg
        try:
            st = os.lstat(cur)
        except FileNotFoundError:
            raise
        except OSError as exc:
            raise UnsafeFileError(f"cannot stat directory ({type(exc).__name__})") from None
        if stat.S_ISLNK(st.st_mode):
            raise UnsafeFileError("refused symbolic link directory inside repository")
        if not stat.S_ISDIR(st.st_mode):
            raise UnsafeFileError("expected directory component inside repository")
    return cur


def safe_lstat_rel(repo_root: pathlib.Path, rel: str) -> os.stat_result | None:
    """Return lstat for a relative path if it exists, checking no parent is a symlink."""
    parts = _check_rel_path(rel)
    try:
        parent = _walk_dir_components_no_symlinks(repo_root, parts[:-1])
        return os.lstat(parent / parts[-1])
    except FileNotFoundError:
        return None
    except OSError as exc:
        raise UnsafeFileError(f"cannot stat path ({type(exc).__name__})") from None


def safe_read_bytes(repo_root: pathlib.Path, rel: str, max_bytes: int = MAX_READ_BYTES) -> bytes:
    """Open a regular file inside repo_root with O_RDONLY | O_NOFOLLOW | O_NONBLOCK + S_ISREG."""
    parts = _check_rel_path(rel)
    parent = _walk_dir_components_no_symlinks(repo_root, parts[:-1])
    target = parent / parts[-1]
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    try:
        fd = os.open(target, flags)
    except FileNotFoundError:
        raise
    except OSError as exc:
        if exc.errno in (errno.ELOOP, errno.ENXIO, errno.EISDIR):
            raise UnsafeFileError("refused symlink or non-regular file inside repository") from None
        raise UnsafeFileError(f"failed to open file safely ({type(exc).__name__})") from None
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise UnsafeFileError("refused non-regular file (FIFO/socket/device/directory)")
        if st.st_size > max_bytes:
            raise UnsafeFileError("file exceeds maximum safe read size")
        with os.fdopen(fd, "rb") as fh:
            fd = -1  # ownership transferred to file object
            data = fh.read(max_bytes + 1)
    finally:
        if fd >= 0:
            os.close(fd)
    if len(data) > max_bytes:
        raise UnsafeFileError("file exceeded maximum safe read size while reading")
    return data


def safe_read_text(repo_root: pathlib.Path, rel: str, max_bytes: int = MAX_READ_BYTES) -> str:
    data = safe_read_bytes(repo_root, rel, max_bytes=max_bytes)
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ReadinessError(f"file is not valid UTF-8 ({type(exc).__name__})") from None


def safe_listdir(repo_root: pathlib.Path, rel_dir: str) -> list[str]:
    """List immediate entry names of a real non-symlink directory, sorted deterministically."""
    if rel_dir:
        parts = _check_rel_path(rel_dir)
        target = _walk_dir_components_no_symlinks(repo_root, parts)
    else:
        target = repo_root
    try:
        names = sorted(os.listdir(target))
    except OSError as exc:
        raise UnsafeFileError(f"cannot list directory ({type(exc).__name__})") from None
    for name in names:
        tier.require_portable_name(f"{rel_dir}/{name}" if rel_dir else name)
    return names


# ---------------------------------------------------------------------------
# Path Map & Canonical WALL-FOUNDER Protection
# ---------------------------------------------------------------------------

def _parse_path_map_bytes(data: bytes) -> dict[str, Any]:
    """Parse and validate path_map.toml bytes safely (raising ValueError on bad schema)."""
    raw = tomllib.loads(data.decode("utf-8"))
    if not isinstance(raw, dict) or set(raw) != {"rules", "trust"}:
        raise ValueError("path_map.toml keys must be exactly 'rules' and 'trust'")
    raw_trust = raw["trust"]
    raw_rules = raw["rules"]
    if not isinstance(raw_trust, dict):
        raise ValueError("path_map.toml [trust] must be a table")
    if not isinstance(raw_rules, list):
        raise ValueError("path_map.toml rules must be a list")
    trust = dict(raw_trust)
    if (
        set(trust) - {"widening"} != {"widen_after", "narrow_for", "since"}
        or type(trust["since"]) is not str
        or not re.fullmatch(r"[0-9a-f]{40}", trust["since"])
        or not all(type(trust[k]) is int and trust[k] >= 1 for k in ("widen_after", "narrow_for"))
        or ("widening" in trust and type(trust["widening"]) is not bool)
    ):
        raise ValueError("path_map.toml [trust] schema is invalid")
    trust["widening"] = trust.get("widening") is True
    rules = []
    for entry in raw_rules:
        if (
            not isinstance(entry, dict)
            or not set(entry) <= {"glob", "class", "retired"}
            or entry.get("class") not in tier.NEEDS
            or entry["class"] == "UNKNOWN"
            or type(entry.get("glob")) is not str
            or ("retired" in entry and type(entry["retired"]) is not bool)
        ):
            raise ValueError("path_map.toml contains an invalid rule entry")
        rules.append({
            "glob": entry["glob"],
            "class": entry["class"],
            "retired": entry.get("retired", False) is True,
            "re": tier._glob_re(entry["glob"], tier._any_case(entry["class"])),
        })
    return {"rules": rules, "trust": trust}


def _load_canonical_map() -> dict[str, Any]:
    return tier.load_map(str(TOOL_REPO_ROOT / "road" / "path_map.toml"))


class WallGuard:
    """Classifies WALL-FOUNDER paths strictly from main's canonical path map.

    Never reads the target repo's road/path_map.toml so a target repo cannot
    poison WallGuard to hide secrets or expected failures from Gates 1 and 4.
    """

    def __init__(self, canonical_map: dict[str, Any]) -> None:
        self._map = canonical_map
        # `tier.classify` is a pure function of the path and the map, so each answer is kept for this guard. A refused
        # name raises before it is kept, and so raises again on every ask.
        self._founder: dict[str, bool] = {}

    def is_founder_path(self, rel: str) -> bool:
        if rel not in self._founder:
            tier.require_portable_name(rel)
            self._founder[rel] = tier.classify(rel, self._map)[0] == "WALL-FOUNDER"
        return self._founder[rel]

    def is_founder_subtree(self, rel_dir: str) -> bool:
        """True iff every ordinary child inside rel_dir is WALL-FOUNDER (not merely an ancestor)."""
        tier.require_portable_name(rel_dir)
        return self.is_founder_path(f"{rel_dir}/__probe_child__")

    def public_label(self, rel: str) -> str:
        if self.is_founder_path(rel):
            return "<protected:WALL-FOUNDER>"
        return rel


# ---------------------------------------------------------------------------
# Gate 1: Standing Expected-Failure Marks (Python & Web)
# ---------------------------------------------------------------------------

def _iter_scope_statements(stmts: list[ast.stmt]):
    """Yield statements at the current lexical scope (descending compounds, not defs/classes)."""
    for node in stmts:
        yield node
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        for attr in ("body", "orelse", "finalbody"):
            sub = getattr(node, attr, None)
            if isinstance(sub, list):
                yield from _iter_scope_statements(sub)
        for handler in getattr(node, "handlers", ()):
            yield from _iter_scope_statements(handler.body)
        for case in getattr(node, "cases", ()):
            yield from _iter_scope_statements(case.body)


def _is_xfail_expr(expr: ast.AST, aliases: set[str], mod_aliases: set[str]) -> bool:
    if isinstance(expr, ast.Name):
        return expr.id in aliases
    if isinstance(expr, ast.Attribute) and expr.attr == "expectedFailure":
        if isinstance(expr.value, ast.Name):
            return expr.value.id in mod_aliases or expr.value.id == "unittest"
        if isinstance(expr.value, ast.Attribute) and expr.value.attr == "case":
            return True
        return True
    return False


def _is_mod_alias_expr(expr: ast.AST, mod_aliases: set[str]) -> bool:
    if isinstance(expr, ast.Name):
        return expr.id in mod_aliases
    if isinstance(expr, ast.Attribute) and expr.attr == "case":
        return isinstance(expr.value, ast.Name) and expr.value.id in mod_aliases
    return False


def _collect_expected_failure_aliases(
    imports: list[ast.AST],
    bindings: list[ast.AST],
) -> tuple[set[str], set[str]]:
    """Collect direct/aliased expectedFailure names and unittest/unittest.case module aliases.

    `imports` and `bindings` are all the module's imports and all its (annotated) assignments, at any depth.
    """
    aliases: set[str] = {"expectedFailure"}
    mod_aliases: set[str] = {"unittest"}
    for node in imports:
        if isinstance(node, ast.Import):
            for al in node.names:
                if al.name in ("unittest", "unittest.case"):
                    mod_aliases.add(al.asname or al.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module in ("unittest", "unittest.case"):
                for al in node.names:
                    if al.name == "expectedFailure":
                        aliases.add(al.asname or al.name)
                    elif node.module == "unittest" and al.name == "case":
                        mod_aliases.add(al.asname or al.name)
    # Fixed-point propagation of local aliases like `ef = unittest.expectedFailure` or `c = unittest.case`.
    changed = True
    while changed:
        changed = False
        for node in bindings:
            if isinstance(node, ast.Assign):
                if _is_xfail_expr(node.value, aliases, mod_aliases):
                    for tgt in node.targets:
                        if isinstance(tgt, ast.Name) and tgt.id not in aliases:
                            aliases.add(tgt.id)
                            changed = True
                elif _is_mod_alias_expr(node.value, mod_aliases):
                    for tgt in node.targets:
                        if isinstance(tgt, ast.Name) and tgt.id not in mod_aliases:
                            mod_aliases.add(tgt.id)
                            changed = True
            elif isinstance(node, ast.AnnAssign) and node.value is not None and isinstance(node.target, ast.Name):
                if _is_xfail_expr(node.value, aliases, mod_aliases) and node.target.id not in aliases:
                    aliases.add(node.target.id)
                    changed = True
                elif _is_mod_alias_expr(node.value, mod_aliases) and node.target.id not in mod_aliases:
                    mod_aliases.add(node.target.id)
                    changed = True
    return aliases, mod_aliases


def _read_method_docstring_mark(
    method: ast.FunctionDef | ast.AsyncFunctionDef,
    test_id: str,
) -> tuple[expected_failures.Mark | None, str | None]:
    """Parse EXPECTED_FAILURE docstring lines for one method identically to road/expected_failures.py."""
    doc = ast.get_docstring(method) or ""
    if "EXPECTED_FAILURE" not in doc:
        return None, None
    lines = doc.splitlines()
    conditions = [
        line[len(expected_failures.CONDITION) :].strip()
        for line in lines
        if line.startswith(expected_failures.CONDITION)
    ]
    paths = tuple(
        line[len(expected_failures.PATH) :].strip()
        for line in lines
        if line.startswith(expected_failures.PATH)
    )
    if not conditions and not paths:
        return None, None
    if len(conditions) != 1 or not conditions[0]:
        return None, f"{test_id}: give the mark one nonempty {expected_failures.CONDITION} condition"
    if (
        not paths
        or len(set(paths)) != len(paths)
        or not all(expected_failures._valid_path(p) for p in paths)
    ):
        return (
            None,
            f"{test_id}: give the mark one or more distinct {expected_failures.PATH} paths relative to the repository",
        )
    return expected_failures.Mark(conditions[0], paths), None


_JSX_TAG_NAME_RE = re.compile(r"[A-Za-z_$][A-Za-z0-9_$:.-]*")
_JSX_ATTR_NAME_RE = re.compile(r"[A-Za-z_$][A-Za-z0-9_$:-]*")
_JSX_FORBIDDEN_TAG_NAMES = frozenset({
    "const", "let", "var", "function", "class", "return", "typeof", "void",
    "delete", "new", "in", "of", "extends", "export", "import", "default",
    "async", "await", "yield",
})
_VITEST_FUNC_METHODS = frozenset({"call", "apply", "bind"})
_WEB_TEST_EXTS = (".ts", ".tsx", ".js", ".jsx", ".mts", ".cts", ".mjs", ".cjs")


def _skip_jsx_ws_and_comments(source: str, pos: int) -> int:
    """Skip whitespace, `//...\\n` line comments, and `/*...*/` block comments."""
    n = len(source)
    j = pos
    while j < n:
        c = source[j]
        if c in " \t\r\n":
            j += 1
            continue
        if c == "/" and j + 1 < n and source[j + 1] == "/":
            j += 2
            while j < n and source[j] != "\n":
                j += 1
            continue
        if c == "/" and j + 1 < n and source[j + 1] == "*":
            j += 2
            while j < n:
                if source[j] == "*" and j + 1 < n and source[j + 1] == "/":
                    j += 2
                    break
                j += 1
            continue
        break
    return j


def _skip_js_brace_block(source: str, pos: int, *, is_jsx: bool = True) -> int | None:
    """Given `source[pos] == '{'`, scan to index right after matching `}`, handling JS/TS/JSX lexemes.

    Handles comments, strings, templates (with `${...}`), regex literals (`/.../flags` with
    character classes `[...]`), and nested JSX elements (`<Tag>...</Tag>`, `<>...</>`) inside `{...}`.
    """
    n = len(source)
    if pos >= n or source[pos] != "{":
        return None
    j = pos + 1
    # Unified nesting stack mirroring `_strip_js_comments_and_strings`:
    #   ["brace", depth]     outer `{ ... }` or nested `{ ... }` inside JSX expr
    #   ["tpl_expr", depth]  inside `${ ... }` of a template literal
    #   ["jsx_tag", tag]     inside nested `<Tag ...>` attributes
    #   ["jsx_text", tag]    inside nested JSX element children text
    nest_stack: list[list[Any]] = [["brace", 1]]
    expect_regex = True
    expect_regex_strict = True
    at_line_start = False
    prev_word = ""
    paren_is_ctrl: list[bool] = []

    def _consume_tpl(idx: int) -> int:
        nonlocal expect_regex, expect_regex_strict, at_line_start
        while idx < n:
            c = source[idx]
            if c == "\\" and idx + 1 < n:
                idx += 2
                continue
            if c == "$" and idx + 1 < n and source[idx + 1] == "{":
                nest_stack.append(["tpl_expr", 1])
                expect_regex = True
                expect_regex_strict = True
                at_line_start = False
                return idx + 2
            if c == "\n":
                at_line_start = True
            else:
                at_line_start = False
            idx += 1
            if c == "`":
                expect_regex = False
                expect_regex_strict = False
                return idx
        return idx

    while j < n and nest_stack:
        c = source[j]
        nxt = source[j + 1] if j + 1 < n else ""
        top_mode = nest_stack[-1][0]

        if top_mode == "jsx_text":
            if c == "<" and nxt == "/":
                k = j + 2
                while k < n and source[k] != ">":
                    k += 1
                if k < n and source[k] == ">":
                    k += 1
                nest_stack.pop()
                at_line_start = False
                expect_regex = False
                expect_regex_strict = False
                prev_word = ""
                j = k
                continue
            if c == "{":
                nest_stack.append(["brace", 1])
                at_line_start = False
                expect_regex = True
                expect_regex_strict = True
                prev_word = ""
                j += 1
                continue
            if c == "<":
                nested_tag = _is_jsx_open_tag(source, j)
                if nested_tag is not None:
                    if nested_tag == "":
                        nest_stack.append(["jsx_text", ""])
                        j += 2
                    else:
                        seg_end = j + 1 + len(nested_tag)
                        if seg_end < n and source[seg_end] == "<":
                            end_ta = _skip_jsx_type_args(source, seg_end)
                            if end_ta is not None:
                                seg_end = end_ta
                        nest_stack.append(["jsx_tag", nested_tag])
                        j = seg_end
                    at_line_start = False
                    prev_word = ""
                    continue
            if c == "\n":
                at_line_start = True
            else:
                at_line_start = False
            j += 1
            continue

        if top_mode == "jsx_tag":
            if c == "/" and nxt == "/":
                j += 2
                while j < n and source[j] != "\n":
                    j += 1
                continue
            if c == "/" and nxt == "*":
                j += 2
                while j < n:
                    if source[j] == "*" and j + 1 < n and source[j + 1] == "/":
                        j += 2
                        break
                    j += 1
                continue
            if c == "/" and nxt == ">":
                nest_stack.pop()
                at_line_start = False
                expect_regex = False
                expect_regex_strict = False
                prev_word = ""
                j += 2
                continue
            if c == ">":
                nest_stack[-1][0] = "jsx_text"
                at_line_start = False
                prev_word = ""
                j += 1
                continue
            if c == "{":
                nest_stack.append(["brace", 1])
                at_line_start = False
                expect_regex = True
                expect_regex_strict = True
                prev_word = ""
                j += 1
                continue
            if c in ("'", '"'):
                end_q = source.find(c, j + 1)
                j = (end_q + 1) if end_q >= 0 else n
                at_line_start = False
                continue
            if c == "\n":
                at_line_start = True
            else:
                at_line_start = False
            j += 1
            continue

        # Normal JS/TS mode inside `{...}` or `${...}`
        if c == "/" and nxt == "/":
            j += 2
            while j < n and source[j] != "\n":
                j += 1
            continue
        if c == "/" and nxt == "*":
            j += 2
            while j < n:
                if source[j] == "*" and j + 1 < n and source[j + 1] == "/":
                    j += 2
                    break
                j += 1
            continue
        if is_jsx and c == "<" and expect_regex:
            jsx_tag = _is_jsx_open_tag(source, j)
            if jsx_tag is not None:
                if jsx_tag == "":
                    nest_stack.append(["jsx_text", ""])
                    j += 2
                else:
                    seg_end = j + 1 + len(jsx_tag)
                    if seg_end < n and source[seg_end] == "<":
                        end_ta = _skip_jsx_type_args(source, seg_end)
                        if end_ta is not None:
                            seg_end = end_ta
                    nest_stack.append(["jsx_tag", jsx_tag])
                    j = seg_end
                at_line_start = False
                prev_word = ""
                continue
        if c == "/" and (expect_regex or at_line_start):
            k = j + 1
            in_class = False
            closed_rx = False
            while k < n:
                rc = source[k]
                if rc == "\n":
                    break
                if rc == "\\" and k + 1 < n and source[k + 1] != "\n":
                    k += 2
                    continue
                if rc == "[":
                    in_class = True
                    k += 1
                    continue
                if rc == "]" and in_class:
                    in_class = False
                    k += 1
                    continue
                if rc == "/" and not in_class:
                    k += 1
                    while k < n and source[k].isalpha():
                        k += 1
                    closed_rx = True
                    break
                k += 1
            if closed_rx:
                at_line_start = False
                expect_regex = False
                expect_regex_strict = False
                prev_word = ""
                j = k
                continue
        if c in ("'", '"'):
            q = c
            j += 1
            while j < n:
                if source[j] == "\\" and j + 1 < n:
                    j += 2
                    continue
                if source[j] == "\n":
                    break
                j += 1
                if source[j - 1] == q:
                    break
            at_line_start = False
            expect_regex = False
            expect_regex_strict = False
            prev_word = ""
            continue
        if c == "`":
            at_line_start = False
            prev_word = ""
            j = _consume_tpl(j + 1)
            continue
        if c == "{":
            nest_stack[-1][1] += 1
            at_line_start = False
            expect_regex = True
            expect_regex_strict = True
            prev_word = ""
            j += 1
            continue
        if c == "}":
            nest_stack[-1][1] -= 1
            if nest_stack[-1][1] == 0:
                finished = nest_stack.pop()[0]
                if finished == "tpl_expr":
                    prev_word = ""
                    j = _consume_tpl(j + 1)
                    continue
                at_line_start = False
                expect_regex = False
                expect_regex_strict = False
                prev_word = ""
                j += 1
                if not nest_stack:
                    return j
                continue
            at_line_start = False
            expect_regex = True
            expect_regex_strict = False
            prev_word = ""
            j += 1
            continue
        if c.isalpha() or c in ("_", "$"):
            m_id = _IDENT_RE.match(source, j)
            assert m_id is not None
            word = m_id.group(0)
            at_line_start = False
            expect_regex = word in _JS_REGEX_PRECEDING_WORDS
            expect_regex_strict = expect_regex
            prev_word = word
            j = m_id.end()
            continue
        if c == "=" and nxt == ">":
            at_line_start = False
            expect_regex = True
            expect_regex_strict = True
            prev_word = ""
            j += 2
            continue
        if c == "\n":
            at_line_start = True
        elif c not in (" ", "\t", "\r"):
            at_line_start = False
            if c == "(":
                paren_is_ctrl.append(prev_word in ("if", "while", "for", "with"))
                expect_regex = True
                expect_regex_strict = True
            elif c == ")":
                was_ctrl = paren_is_ctrl.pop() if paren_is_ctrl else False
                expect_regex = was_ctrl
                expect_regex_strict = was_ctrl
            elif c in _JS_REGEX_PRECEDING_CHARS:
                expect_regex = True
                expect_regex_strict = True
            elif c == "]" or c.isdigit():
                expect_regex = False
                expect_regex_strict = False
            prev_word = ""
        j += 1
    return None


def _skip_jsx_type_args(source: str, pos: int) -> int | None:
    """Given `source[pos] == '<'`, scan balanced TS type arguments `<...>` on a JSX component tag."""
    n = len(source)
    if pos >= n or source[pos] != "<":
        return None
    depth = 1
    j = pos + 1
    while j < n and depth > 0:
        c = source[j]
        nxt = source[j + 1] if j + 1 < n else ""
        if c == "/" and nxt == "/":
            j += 2
            while j < n and source[j] != "\n":
                j += 1
            continue
        if c == "/" and nxt == "*":
            j += 2
            while j < n:
                if source[j] == "*" and j + 1 < n and source[j + 1] == "/":
                    j += 2
                    break
                j += 1
            continue
        if c in ("'", '"'):
            q = c
            j += 1
            while j < n:
                if source[j] == "\\" and j + 1 < n:
                    j += 2
                    continue
                if source[j] == "\n":
                    break
                j += 1
                if source[j - 1] == q:
                    break
            continue
        if c == "`":
            # TS template-literal types like `` `a>b` `` or `` `a${Foo<Bar>}b` ``
            j += 1
            while j < n:
                tc = source[j]
                if tc == "\\" and j + 1 < n:
                    j += 2
                    continue
                if tc == "$" and j + 1 < n and source[j + 1] == "{":
                    end_b = _skip_js_brace_block(source, j + 1, is_jsx=False)
                    if end_b is None:
                        return None
                    j = end_b
                    continue
                j += 1
                if tc == "`":
                    break
            continue
        if c == "{":
            end_b = _skip_js_brace_block(source, j, is_jsx=False)
            if end_b is None:
                return None
            j = end_b
            continue
        if c == "=" and nxt == ">":
            j += 2
            continue
        if c == ";":
            return None
        if c == "<":
            depth += 1
        elif c == ">":
            depth -= 1
        j += 1
    return j if depth == 0 else None


def _is_jsx_open_tag(source: str, pos: int) -> str | None:
    """Look ahead from `<` at `pos` to decide if it begins a JSX opening tag or fragment.

    Validates strict JSX attribute grammar (rejecting TypeScript generic arrow functions
    like `<T extends unknown>(x: T) => x` and `<T = string>(x: T) => x`, while supporting
    comments `/* ... */` / `// ...`, multiline quoted JSX attributes, spread `{...}`, and
    TS JSX component type arguments `<Table<Row> ... />`).
    Returns the tag name (or `""` for `<>`) if it is a JSX opening tag, else None.
    """
    n = len(source)
    if pos >= n or source[pos] != "<":
        return None
    if pos + 1 < n and source[pos + 1] == ">":
        return ""
    m_tag = _JSX_TAG_NAME_RE.match(source, pos + 1)
    if not m_tag:
        return None
    tag_name = m_tag.group(0)
    if tag_name in _JSX_FORBIDDEN_TAG_NAMES:
        return None
    j = m_tag.end()
    if j >= n:
        return None
    # Optional TypeScript type arguments directly on a JSX component tag: `<Table<Row> ... />`.
    if source[j] == "<":
        end_ta = _skip_jsx_type_args(source, j)
        if end_ta is None:
            return None
        j = end_ta
        if j >= n:
            return None
    nxt = source[j]
    if nxt == ">":
        return tag_name
    if nxt == "/" and j + 1 < n and source[j + 1] == ">":
        return tag_name
    if nxt not in " \t\r\n" and source[j : j + 2] not in ("/*", "//"):
        return None
    # Parse strict JSX attributes up to closing `>` or `/>`.
    while j < n:
        j = _skip_jsx_ws_and_comments(source, j)
        if j >= n:
            return None
        if source[j : j + 2] == "/>":
            return tag_name
        if source[j] == ">":
            return tag_name
        if source[j] == "{":
            end_b = _skip_js_brace_block(source, j)
            if end_b is None:
                return None
            j = end_b
            continue
        m_attr = _JSX_ATTR_NAME_RE.match(source, j)
        if not m_attr:
            return None
        attr_name = m_attr.group(0)
        j = _skip_jsx_ws_and_comments(source, m_attr.end())
        if j < n and source[j] == "=":
            j = _skip_jsx_ws_and_comments(source, j + 1)
            if j >= n:
                return None
            val_ch = source[j]
            if val_ch in ("'", '"'):
                # JSX attribute strings permit raw newlines and have no backslash escapes.
                end_q = source.find(val_ch, j + 1)
                if end_q < 0:
                    return None
                j = end_q + 1
                continue
            if val_ch == "{":
                end_b = _skip_js_brace_block(source, j)
                if end_b is None:
                    return None
                j = end_b
                continue
            # Unquoted values after `=` (e.g., `<T = string>`) are invalid in JSX.
            return None
        # Bare `extends` without `=` is a TypeScript generic constraint `<T extends ...>`, never JSX.
        if attr_name == "extends":
            return None
    return None


def _strip_js_comments_and_strings(
    source: str,
    *,
    is_jsx: bool = True,
) -> tuple[str, str, list[int], dict[int, int]]:
    """Lex JS/TS/JSX source, preserving line numbers and indices.

    Returns:
      - stripped_code: comments, strings, templates (outside ${}), regex literals, and JSX text replaced with spaces
      - no_comments: ONLY JS comments replaced with spaces (strings preserved for options-key parsing)
      - comment_mark_lines: 1-based line numbers of solo-line `// EXPECTED_FAILURE:` comments
      - template_end_map: maps opening backtick index -> index right after matching closing backtick
    """
    stripped: list[str] = []
    no_comments: list[str] = []
    comment_mark_lines: list[int] = []
    template_end_map: dict[int, int] = {}
    template_start_stack: list[int] = []
    i = 0
    n = len(source)
    line_no = 1
    at_line_start = True
    # Unified nesting stack:
    #   ("tpl_expr", brace_depth)  inside `${ ... }` of a template literal
    #   ("jsx_tag", tag_name)      inside `<Tag ...>` attributes
    #   ("jsx_text", tag_name)     inside JSX element children text
    #   ("jsx_expr", brace_depth)  inside `{ ... }` interpolation in JSX tag or text
    nest_stack: list[list[Any]] = []
    expect_regex = True
    expect_regex_strict = True
    prev_word = ""
    paren_is_ctrl: list[bool] = []

    def _emit_both(s: str) -> None:
        stripped.append(s)
        no_comments.append(s)

    def _emit_blank(raw_seg: str, *, is_comment: bool) -> None:
        nonlocal line_no, at_line_start
        blanked_chars: list[str] = []
        for ch in raw_seg:
            if ch == "\n":
                blanked_chars.append("\n")
                line_no += 1
                at_line_start = True
            else:
                blanked_chars.append(" ")
        blanked = "".join(blanked_chars)
        stripped.append(blanked)
        no_comments.append(blanked if is_comment else raw_seg)

    def _consume_template_body(start_idx: int) -> int:
        nonlocal expect_regex, expect_regex_strict, at_line_start
        j = start_idx
        while j < n:
            c = source[j]
            if c == "\\" and j + 1 < n:
                _emit_blank(source[j : j + 2], is_comment=False)
                j += 2
                continue
            if c == "$" and j + 1 < n and source[j + 1] == "{":
                _emit_blank("${", is_comment=False)
                nest_stack.append(["tpl_expr", 1])
                expect_regex = True
                expect_regex_strict = True
                at_line_start = False
                return j + 2
            _emit_blank(c, is_comment=False)
            j += 1
            if c == "`":
                if template_start_stack:
                    template_end_map[template_start_stack.pop()] = j
                expect_regex = False
                expect_regex_strict = False
                return j
        if template_start_stack:
            template_end_map[template_start_stack.pop()] = j
        return j

    while i < n:
        ch = source[i]
        nxt = source[i + 1] if i + 1 < n else ""
        top_mode = nest_stack[-1][0] if nest_stack else None

        # --- JSX Element Text Mode: plain text (including `//`, `/*`, quotes) never enters JS comment/string mode ---
        if top_mode == "jsx_text":
            if ch == "<" and nxt == "/":
                j = i + 2
                while j < n and source[j] != ">":
                    j += 1
                if j < n and source[j] == ">":
                    j += 1
                _emit_blank(source[i:j], is_comment=False)
                nest_stack.pop()
                at_line_start = False
                expect_regex = False
                expect_regex_strict = False
                prev_word = ""
                i = j
                continue
            if ch == "{":
                _emit_both("{")
                nest_stack.append(["jsx_expr", 1])
                at_line_start = False
                expect_regex = True
                expect_regex_strict = True
                prev_word = ""
                i += 1
                continue
            if ch == "<":
                nested_tag = _is_jsx_open_tag(source, i)
                if nested_tag is not None:
                    if nested_tag == "":
                        _emit_blank("<>", is_comment=False)
                        nest_stack.append(["jsx_text", ""])
                        i += 2
                    else:
                        seg_end = i + 1 + len(nested_tag)
                        if seg_end < n and source[seg_end] == "<":
                            end_ta = _skip_jsx_type_args(source, seg_end)
                            if end_ta is not None:
                                seg_end = end_ta
                        _emit_blank(source[i:seg_end], is_comment=False)
                        nest_stack.append(["jsx_tag", nested_tag])
                        i = seg_end
                    at_line_start = False
                    prev_word = ""
                    continue
            _emit_blank(ch, is_comment=False)
            if ch != "\n":
                at_line_start = False
            i += 1
            continue

        # --- JSX Opening Tag Attributes Mode ---
        if top_mode == "jsx_tag":
            if ch == "/" and nxt == "/":
                j = i + 2
                while j < n and source[j] != "\n":
                    j += 1
                _emit_blank(source[i:j], is_comment=True)
                i = j
                continue
            if ch == "/" and nxt == "*":
                j = i + 2
                while j < n:
                    if source[j] == "*" and j + 1 < n and source[j + 1] == "/":
                        j += 2
                        break
                    j += 1
                _emit_blank(source[i:j], is_comment=True)
                i = j
                continue
            if ch == "/" and nxt == ">":
                _emit_blank("/>", is_comment=False)
                nest_stack.pop()
                at_line_start = False
                expect_regex = False
                expect_regex_strict = False
                prev_word = ""
                i += 2
                continue
            if ch == ">":
                _emit_blank(">", is_comment=False)
                nest_stack[-1][0] = "jsx_text"
                at_line_start = False
                prev_word = ""
                i += 1
                continue
            if ch == "{":
                _emit_both("{")
                nest_stack.append(["jsx_expr", 1])
                at_line_start = False
                expect_regex = True
                expect_regex_strict = True
                prev_word = ""
                i += 1
                continue
            if ch in ("'", '"'):
                # JSX attribute strings can span multiple lines and have no backslash escapes.
                end_q = source.find(ch, i + 1)
                j = (end_q + 1) if end_q >= 0 else n
                _emit_blank(source[i:j], is_comment=False)
                at_line_start = False
                i = j
                continue
            _emit_blank(ch, is_comment=False)
            if ch != "\n":
                at_line_start = False
            i += 1
            continue

        # --- Normal JS/TS Mode (top-level, tpl_expr, or jsx_expr) ---
        # Single-line comment
        if ch == "/" and nxt == "/":
            start_is_solo = at_line_start
            j = i + 2
            while j < n and source[j] != "\n":
                j += 1
            comment_body = source[i + 2 : j].lstrip(" \t")
            if start_is_solo and comment_body.startswith("EXPECTED_FAILURE:"):
                comment_mark_lines.append(line_no)
            _emit_blank(source[i:j], is_comment=True)
            i = j
            continue

        # Block comment
        if ch == "/" and nxt == "*":
            j = i + 2
            while j < n:
                if source[j] == "*" and j + 1 < n and source[j + 1] == "/":
                    j += 2
                    break
                j += 1
            _emit_blank(source[i:j], is_comment=True)
            i = j
            continue

        # JSX opening tag in expression position (`.tsx`/`.jsx` files)
        if is_jsx and ch == "<" and expect_regex:
            jsx_tag = _is_jsx_open_tag(source, i)
            if jsx_tag is not None:
                if jsx_tag == "":
                    _emit_blank("<>", is_comment=False)
                    nest_stack.append(["jsx_text", ""])
                    i += 2
                else:
                    seg_end = i + 1 + len(jsx_tag)
                    if seg_end < n and source[seg_end] == "<":
                        end_ta = _skip_jsx_type_args(source, seg_end)
                        if end_ta is not None:
                            seg_end = end_ta
                    _emit_blank(source[i:seg_end], is_comment=False)
                    nest_stack.append(["jsx_tag", jsx_tag])
                    i = seg_end
                at_line_start = False
                prev_word = ""
                continue

        # Standalone JSX closing tag `</` must NEVER enter JS regex literal mode
        if ch == "<" and nxt == "/":
            _emit_both("</")
            at_line_start = False
            expect_regex = False
            expect_regex_strict = False
            prev_word = ""
            i += 2
            continue

        # JSX self-closing tag `/>` (outside strict expression-start positions like `= />/`)
        if ch == "/" and nxt == ">" and not expect_regex_strict:
            _emit_both("/>")
            at_line_start = False
            expect_regex = False
            expect_regex_strict = False
            prev_word = ""
            i += 2
            continue

        # JS/TS Regex literal `/.../flags` (with [...] char classes and \ escapes)
        if ch == "/" and (expect_regex or at_line_start):
            j = i + 1
            in_class = False
            closed = False
            while j < n:
                c = source[j]
                if c == "\n":
                    break
                if c == "\\" and j + 1 < n and source[j + 1] != "\n":
                    j += 2
                    continue
                if c == "[":
                    in_class = True
                    j += 1
                    continue
                if c == "]" and in_class:
                    in_class = False
                    j += 1
                    continue
                if c == "/" and not in_class:
                    j += 1
                    while j < n and source[j].isalpha():
                        j += 1
                    closed = True
                    break
                j += 1
            if closed:
                _emit_blank(source[i:j], is_comment=False)
                at_line_start = False
                expect_regex = False
                expect_regex_strict = False
                prev_word = ""
                i = j
                continue

        # Single or double quoted string
        if ch in ("'", '"'):
            quote = ch
            j = i + 1
            while j < n:
                c = source[j]
                if c == "\\" and j + 1 < n:
                    j += 2
                    continue
                if c == "\n":
                    break
                j += 1
                if c == quote:
                    break
            _emit_blank(source[i:j], is_comment=False)
            at_line_start = False
            expect_regex = False
            expect_regex_strict = False
            prev_word = ""
            i = j
            continue

        # Template literal
        if ch == "`":
            template_start_stack.append(i)
            _emit_blank("`", is_comment=False)
            at_line_start = False
            prev_word = ""
            i = _consume_template_body(i + 1)
            continue

        # Closing/opening brace inside template `${...}` or JSX `{...}` expression
        if top_mode in ("tpl_expr", "jsx_expr"):
            if ch == "{":
                nest_stack[-1][1] += 1
            elif ch == "}":
                nest_stack[-1][1] -= 1
                if nest_stack[-1][1] == 0:
                    finished = nest_stack.pop()[0]
                    if finished == "tpl_expr":
                        _emit_blank("}", is_comment=False)
                        prev_word = ""
                        i = _consume_template_body(i + 1)
                        continue
                    _emit_both("}")
                    at_line_start = False
                    expect_regex = False
                    expect_regex_strict = False
                    prev_word = ""
                    i += 1
                    continue

        # Identifier or keyword (update expect_regex accurately)
        if ch.isalpha() or ch in ("_", "$"):
            m_id = _IDENT_RE.match(source, i)
            assert m_id is not None
            word = m_id.group(0)
            _emit_both(word)
            at_line_start = False
            expect_regex = word in _JS_REGEX_PRECEDING_WORDS
            expect_regex_strict = expect_regex
            prev_word = word
            i = m_id.end()
            continue

        # Arrow `=>` permits regex right after
        if ch == "=" and nxt == ">":
            _emit_both("=>")
            at_line_start = False
            expect_regex = True
            expect_regex_strict = True
            prev_word = ""
            i += 2
            continue

        _emit_both(ch)
        if ch == "\n":
            line_no += 1
            at_line_start = True
        elif ch in (" ", "\t", "\r"):
            pass
        else:
            at_line_start = False
            if ch == "(":
                paren_is_ctrl.append(prev_word in ("if", "while", "for", "with"))
                expect_regex = True
                expect_regex_strict = True
            elif ch == ")":
                was_ctrl = paren_is_ctrl.pop() if paren_is_ctrl else False
                expect_regex = was_ctrl
                expect_regex_strict = was_ctrl
            elif ch == "}":
                expect_regex = True
                expect_regex_strict = False
            elif ch in _JS_REGEX_PRECEDING_CHARS:
                expect_regex = True
                expect_regex_strict = True
            elif ch == "]" or ch.isdigit():
                expect_regex = False
                expect_regex_strict = False
            prev_word = ""
        i += 1

    return "".join(stripped), "".join(no_comments), comment_mark_lines, template_end_map


def _skip_ws(text: str, pos: int) -> int:
    n = len(text)
    while pos < n and text[pos] in " \t\r\n":
        pos += 1
    return pos


def _scan_balanced(text: str, pos: int, open_ch: str, close_ch: str) -> int | None:
    """Given text[pos] == open_ch, return index right after matching close_ch, or None.

    When scanning TypeScript generic `<...>`, skips arrow `=>` tokens so
    function-type parameters like `<(x: number) => void>` balance accurately.
    """
    if pos >= len(text) or text[pos] != open_ch:
        return None
    depth = 0
    i = pos
    n = len(text)
    skip_arrow = open_ch == "<" and close_ch == ">"
    while i < n:
        c = text[i]
        if skip_arrow and c == "=" and i + 1 < n and text[i + 1] == ">":
            i += 2
            continue
        if c == open_ch:
            depth += 1
        elif c == close_ch:
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return None


def _split_top_level_args(stripped_slice: str, start_offset: int) -> list[tuple[int, int]]:
    """Split a balanced argument list (excluding outer parens) into (start, end) spans."""
    spans: list[tuple[int, int]] = []
    p_depth = b_depth = c_depth = 0
    arg_start = 0
    for idx, ch in enumerate(stripped_slice):
        if ch == "(":
            p_depth += 1
        elif ch == ")":
            p_depth -= 1
        elif ch == "[":
            b_depth += 1
        elif ch == "]":
            b_depth -= 1
        elif ch == "{":
            c_depth += 1
        elif ch == "}":
            c_depth -= 1
        elif ch == "," and p_depth == 0 and b_depth == 0 and c_depth == 0:
            spans.append((start_offset + arg_start, start_offset + idx))
            arg_start = idx + 1
    spans.append((start_offset + arg_start, start_offset + len(stripped_slice)))
    return spans


_TS_ASSERT_KW_RE = re.compile(r"\s+(?:as|satisfies)\s+")


def _find_top_level_ts_assert_start(s: str) -> int | None:
    """Return start index of a top-level (depth-0) trailing `as ...` / `satisfies ...`, or None."""
    p_d = b_d = c_d = 0
    i = 0
    n = len(s)
    last_match: int | None = None
    while i < n:
        ch = s[i]
        if ch == "(":
            p_d += 1
        elif ch == ")":
            p_d = max(0, p_d - 1)
        elif ch == "[":
            b_d += 1
        elif ch == "]":
            b_d = max(0, b_d - 1)
        elif ch == "{":
            c_d += 1
        elif ch == "}":
            c_d = max(0, c_d - 1)
        elif p_d == 0 and b_d == 0 and c_d == 0 and ch in " \t\r\n":
            m_kw = _TS_ASSERT_KW_RE.match(s, i)
            if m_kw and m_kw.end() < n:
                last_match = i
                i = m_kw.end()
                continue
        i += 1
    return last_match


def _unwrap_js_expr(raw_expr: str, stripped_expr: str) -> tuple[str, str]:
    """Strip outer matching `(...)`, trailing `!`, and depth-0 trailing `as ...` / `satisfies ...` in lockstep."""
    r = raw_expr
    s = stripped_expr
    while True:
        prev_len = len(s)
        # Strip leading/trailing whitespace in lockstep
        lws = len(s) - len(s.lstrip())
        if lws:
            s = s[lws:]
            r = r[lws:]
        rws = len(s) - len(s.rstrip())
        if rws:
            s = s[:-rws]
            r = r[:-rws]
        if s.startswith("(") and s.endswith(")") and _scan_balanced(s, 0, "(", ")") == len(s):
            s = s[1:-1]
            r = r[1:-1]
            continue
        if s.endswith("!"):
            s = s[:-1]
            r = r[:-1]
            continue
        assert_start = _find_top_level_ts_assert_start(s)
        if assert_start is not None:
            cut = len(s) - assert_start
            s = s[:-cut]
            r = r[:-cut]
            continue
        if len(s) == prev_len:
            break
    return r, s


def _normalize_js_bool_true(expr: str, true_vars: frozenset[str] | set[str] = frozenset()) -> bool:
    """Return True if a JS/TS expression is `true`, `(true)`, `true as const`, or a known true var."""
    _r, cur = _unwrap_js_expr(expr, expr)
    return cur == "true" or (bool(true_vars) and cur in true_vars)


def _normalize_js_prop_key(key_raw: str) -> str | None:
    """Extract property name from unquoted, quoted, template, or computed `[...]` key."""
    cur = key_raw.strip()
    if cur.startswith("[") and cur.endswith("]") and _scan_balanced(cur, 0, "[", "]") == len(cur):
        cur = cur[1:-1].strip()
    if len(cur) >= 2 and cur[0] == cur[-1] and cur[0] in ("'", '"', "`"):
        inner = cur[1:-1]
        return inner if _IDENT_RE.fullmatch(inner) else None
    return cur if _IDENT_RE.fullmatch(cur) else None


def _options_object_has_fails_true(
    raw_obj: str,
    stripped_obj: str,
    true_vars: frozenset[str] | set[str] = frozenset(),
    fails_opts_vars: frozenset[str] | set[str] = frozenset(),
) -> bool:
    """Check if a JS/TS object literal `{ ... }` (even wrapped in parens/`as const`) sets `fails: true`."""
    raw_u, stripped_u = _unwrap_js_expr(raw_obj, stripped_obj)
    if not (stripped_u.startswith("{") and stripped_u.endswith("}")):
        return False
    if _scan_balanced(stripped_u, 0, "{", "}") != len(stripped_u):
        return False
    inner_stripped = stripped_u[1:-1]
    inner_raw = raw_u[1:-1]
    prop_spans = _split_top_level_args(inner_stripped, 0)
    for p_start, p_end in prop_spans:
        seg_stripped = inner_stripped[p_start:p_end]
        seg_raw = inner_raw[p_start:p_end]
        colon_idx = -1
        p_d = b_d = c_d = 0
        for idx, ch in enumerate(seg_stripped):
            if ch == "(":
                p_d += 1
            elif ch == ")":
                p_d -= 1
            elif ch == "[":
                b_d += 1
            elif ch == "]":
                b_d -= 1
            elif ch == "{":
                c_d += 1
            elif ch == "}":
                c_d -= 1
            elif ch == ":" and p_d == 0 and b_d == 0 and c_d == 0:
                colon_idx = idx
                break
        if colon_idx < 0:
            shorthand = seg_stripped.strip()
            if shorthand == "fails" and "fails" in true_vars:
                return True
            if shorthand.startswith("..."):
                _sr, spread_id = _unwrap_js_expr(shorthand[3:], shorthand[3:])
                if spread_id in fails_opts_vars:
                    return True
            continue
        if (
            _normalize_js_prop_key(seg_raw[:colon_idx]) == "fails"
            and _normalize_js_bool_true(seg_stripped[colon_idx + 1 :], true_vars)
        ):
            return True
    return False


_VITEST_IMPORT_RE = re.compile(
    r"\bimport\s*\{([^}]*)\}\s*from\s*['\"](?:vitest|@vitest/runner)['\"]",
    re.DOTALL,
)
_EXTEND_ALIAS_RE = re.compile(
    r"\b(?:const|let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)"
    r"(?:\s*:\s*(?:[^=;\n]|=>)+)?\s*=\s*"
    r"[A-Za-z_$][A-Za-z0-9_$.]*\s*\.\s*extend\s*(?:<[^;()]*>)?\s*\("
)
_VAR_ASSIGN_HEAD_RE = re.compile(
    r"\b(?:const|let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)(?:\s*:\s*(?:[^=;\n]|=>)+)?\s*=(?![=>])"
)
_BARE_ASSIGN_HEAD_RE = re.compile(
    r"(?<![=!<>A-Za-z0-9_$.])([A-Za-z_$][A-Za-z0-9_$]*)\s*=(?![=>])"
)
_DESTRUCT_KW_RE = re.compile(r"\b(?:const|let|var)\s*\{")
_PAREN_DESTRUCT_RE = re.compile(r"\(\s*\{")
_TS_TYPE_ASSERT_RE = re.compile(r"\s*(?:as|satisfies)\s+[A-Za-z0-9_$.<>|\[\] \t]+")


def _options_array_has_fails_true(
    raw_arr: str,
    stripped_arr: str,
    true_vars: frozenset[str] | set[str] = frozenset(),
    fails_opts_vars: frozenset[str] | set[str] = frozenset(),
) -> bool:
    """Check if an `.apply(thisArg, [...])` argument array contains an options object `{ fails: true }`."""
    raw_u, stripped_u = _unwrap_js_expr(raw_arr, stripped_arr)
    if not (stripped_u.startswith("[") and stripped_u.endswith("]")):
        return False
    inner_stripped = stripped_u[1:-1]
    inner_raw = raw_u[1:-1]
    for idx, (a_start, a_end) in enumerate(_split_top_level_args(inner_stripped, 0)):
        if idx == 0:
            continue
        el_r, el_s = _unwrap_js_expr(inner_raw[a_start:a_end], inner_stripped[a_start:a_end])
        if el_s.startswith("{") and _options_object_has_fails_true(el_r, el_s, true_vars, fails_opts_vars):
            return True
        if el_s in fails_opts_vars:
            return True
    return False


def _call_args_have_fails_true(
    stripped: str,
    no_comments: str,
    paren_pos: int,
    end_call: int,
    *,
    min_arg_idx: int = 1,
    true_vars: frozenset[str] | set[str] = frozenset(),
    fails_opts_vars: frozenset[str] | set[str] = frozenset(),
) -> bool:
    """Return True if any top-level arg at index >= min_arg_idx is `{ fails: true }` (or alias var)."""
    arg_spans = _split_top_level_args(stripped[paren_pos + 1 : end_call - 1], paren_pos + 1)
    for arg_idx, (a_start, a_end) in enumerate(arg_spans):
        if arg_idx < min_arg_idx:
            continue
        arg_r, arg_s = _unwrap_js_expr(no_comments[a_start:a_end], stripped[a_start:a_end])
        if arg_s.startswith("{") and _options_object_has_fails_true(arg_r, arg_s, true_vars, fails_opts_vars):
            return True
        if arg_s in fails_opts_vars:
            return True
    return False


def _parse_vitest_chain(
    stripped: str,
    no_comments: str,
    template_end_map: dict[int, int],
    start_pos: int,
    *,
    initial_has_fails: bool,
    true_vars: frozenset[str] | set[str] = frozenset(),
    fails_opts_vars: frozenset[str] | set[str] = frozenset(),
) -> tuple[int, bool, str, bool]:
    """Parse chained Vitest modifiers, optional calls `?.(` / `?.<...>`, and `.call`/`.apply`/`.bind`.

    Returns `(end_pos, has_fails, invoke_kind, valid_chain)` where `invoke_kind` is
    `"direct"`, `"call"`, or `"apply"`.
    """
    n = len(stripped)
    pos = _skip_ws(stripped, start_pos)
    has_fails = initial_has_fails
    invoke_kind = "direct"

    def _skip_opt_call_dot(p: int) -> int:
        if stripped[p : p + 2] == "?.":
            p2 = _skip_ws(stripped, p + 2)
            if p2 < n and stripped[p2] in ("(", "<"):
                return p2
        return p

    while pos < n:
        if stripped[pos : pos + 2] == "?.":
            p2 = _skip_ws(stripped, pos + 2)
            if p2 >= n:
                break
            if stripped[p2] in ("(", "<"):
                pos = p2
                break
            if stripped[p2] == "[":
                end_br = _scan_balanced(stripped, p2, "[", "]")
                if end_br is None:
                    return pos, False, "unknown", False
                inner_key = no_comments[p2 + 1 : end_br - 1].strip()
                if len(inner_key) >= 2 and inner_key[0] == inner_key[-1] and inner_key[0] in ("'", '"', "`"):
                    mod = inner_key[1:-1]
                else:
                    return pos, False, "unknown", False
                next_pos = end_br
            else:
                m_mod = _IDENT_RE.match(stripped, p2)
                if not m_mod:
                    return pos, False, "unknown", False
                mod = m_mod.group(0)
                next_pos = m_mod.end()
        elif stripped[pos] == ".":
            p2 = _skip_ws(stripped, pos + 1)
            m_mod = _IDENT_RE.match(stripped, p2)
            if not m_mod:
                return pos, False, "unknown", False
            mod = m_mod.group(0)
            next_pos = m_mod.end()
        elif stripped[pos] == "[":
            end_br = _scan_balanced(stripped, pos, "[", "]")
            if end_br is None:
                return pos, False, "unknown", False
            inner_key = no_comments[pos + 1 : end_br - 1].strip()
            if len(inner_key) >= 2 and inner_key[0] == inner_key[-1] and inner_key[0] in ("'", '"', "`"):
                mod = inner_key[1:-1]
            else:
                return pos, False, "unknown", False
            next_pos = end_br
        else:
            break

        if mod in _VITEST_MODIFIERS:
            if mod == "fails":
                has_fails = True
            raw_after = next_pos
            pos = _skip_opt_call_dot(_skip_ws(stripped, next_pos))
            if pos < n and stripped[pos] == "<":
                end_gen = _scan_balanced(stripped, pos, "<", ">")
                if end_gen is not None:
                    raw_after = end_gen
                    pos = _skip_opt_call_dot(_skip_ws(stripped, end_gen))
            if mod in ("each", "for", "skipIf", "runIf", "extend"):
                raw_pos = _skip_ws(no_comments, raw_after)
                if raw_pos < n and mod in ("each", "for") and raw_pos in template_end_map:
                    pos = _skip_ws(stripped, template_end_map[raw_pos])
                elif pos < n and stripped[pos] == "(":
                    end_arg = _scan_balanced(stripped, pos, "(", ")")
                    if end_arg is None:
                        return pos, False, "unknown", False
                    pos = _skip_ws(stripped, end_arg)
            continue

        if mod == "bind":
            pos = _skip_opt_call_dot(_skip_ws(stripped, next_pos))
            if pos < n and stripped[pos] == "<":
                end_gen = _scan_balanced(stripped, pos, "<", ">")
                if end_gen is not None:
                    pos = _skip_opt_call_dot(_skip_ws(stripped, end_gen))
            if pos < n and stripped[pos] == "(":
                end_bind = _scan_balanced(stripped, pos, "(", ")")
                if end_bind is None:
                    return pos, False, "unknown", False
                if not has_fails and _call_args_have_fails_true(
                    stripped,
                    no_comments,
                    pos,
                    end_bind,
                    min_arg_idx=1,
                    true_vars=true_vars,
                    fails_opts_vars=fails_opts_vars,
                ):
                    has_fails = True
                pos = _skip_ws(stripped, end_bind)
            continue

        if mod in ("call", "apply"):
            invoke_kind = mod
            pos = _skip_opt_call_dot(_skip_ws(stripped, next_pos))
            if pos < n and stripped[pos] == "<":
                end_gen = _scan_balanced(stripped, pos, "<", ">")
                if end_gen is not None:
                    pos = _skip_opt_call_dot(_skip_ws(stripped, end_gen))
            return pos, has_fails, invoke_kind, True

        return pos, False, "unknown", False

    # Optional `?.` + TS generic directly before final call (`it.fails?.<Ctx>(...)`, `it?.(...)`)
    pos = _skip_opt_call_dot(pos)
    if pos < n and stripped[pos] == "<":
        end_gen = _scan_balanced(stripped, pos, "<", ">")
        if end_gen is not None:
            pos = _skip_opt_call_dot(_skip_ws(stripped, end_gen))
    return pos, has_fails, invoke_kind, True


def _walk_left_member_chain(text: str, pos: int) -> int:
    """Walk left from an identifier start across chained `ident.` / `ident?.` prefixes."""
    cur = pos - 1
    while True:
        while cur >= 0 and text[cur] in " \t\r\n":
            cur -= 1
        if cur >= 0 and text[cur] == ".":
            cur -= 1
            if cur >= 0 and text[cur] == "?":
                cur -= 1
            while cur >= 0 and text[cur] in " \t\r\n":
                cur -= 1
            if cur >= 0 and (text[cur].isalnum() or text[cur] in ("_", "$")):
                while cur >= 0 and (text[cur].isalnum() or text[cur] in ("_", "$")):
                    cur -= 1
                continue
        break
    return cur


def _find_matching_enclosing_group_lparen(text: str, close_paren_pos: int) -> int | None:
    """Given `text[close_paren_pos] == ')'`, find matching `(` and verify it is a grouping paren (not a call)."""
    depth = 0
    k = close_paren_pos
    while k >= 0:
        ch = text[k]
        if ch == ")":
            depth += 1
        elif ch == "(":
            depth -= 1
            if depth == 0:
                # Reject function calls like `foo(it.fails)` — grouping parens are NOT preceded by an ident
                # (except expression-leading keywords like `return`/`throw`/`yield`/`await`/`typeof`/`void`).
                prev = k - 1
                while prev >= 0 and text[prev] in " \t\r\n":
                    prev -= 1
                if prev >= 0 and (text[prev].isalnum() or text[prev] in ("_", "$")):
                    end_w = prev + 1
                    while prev >= 0 and (text[prev].isalnum() or text[prev] in ("_", "$")):
                        prev -= 1
                    word = text[prev + 1 : end_w]
                    if word not in _JS_REGEX_PRECEDING_WORDS:
                        return None
                return k
        k -= 1
    return None


def _scan_js_expr_end(text: str, start: int) -> int:
    """Find the end of a top-level JS/TS assignment RHS expression (stopping at `;`, `\\n`, `,`, `)` at depth 0)."""
    n = len(text)
    i = _skip_ws(text, start)
    p_d = b_d = c_d = 0
    while i < n:
        ch = text[i]
        if ch == "(":
            p_d += 1
        elif ch == ")":
            if p_d == 0:
                break
            p_d -= 1
        elif ch == "[":
            b_d += 1
        elif ch == "]":
            if b_d == 0:
                break
            b_d -= 1
        elif ch == "{":
            c_d += 1
        elif ch == "}":
            if c_d == 0:
                break
            c_d -= 1
        elif p_d == 0 and b_d == 0 and c_d == 0 and ch in (";", "\n", ","):
            break
        i += 1
    return i


def _scan_web_expected_failures(source: str, *, is_jsx: bool = True) -> tuple[list[int], list[int]]:
    """Return (active_fails_lines, orphan_comment_mark_lines) for a JS/TS/JSX test file."""
    stripped, no_comments, comment_mark_lines, template_end_map = _strip_js_comments_and_strings(
        source, is_jsx=is_jsx
    )
    fails_lines: list[int] = []
    n = len(stripped)

    # 1. Collect Vitest roots (`it`, `test`, `describe`, `suite`), aliases (`const f = it.fails`,
    #    `const f = it.fails.bind(null)`, `const c = it.concurrent`), destructured bindings
    #    (`const { fails } = it.concurrent`, `const { ['fails']: mf } = it`, `({ fails: mf } = it)`),
    #    and boolean/options variable bindings (`const fails = true`, `const opts = { fails: true }`).
    namespaceable_roots: set[str] = {"it", "test", "describe", "suite"}
    unqualified_roots: set[str] = set()
    direct_fails_names: set[str] = set()
    true_vars: set[str] = set()
    fails_opts_vars: set[str] = set()

    for m_imp in _VITEST_IMPORT_RE.finditer(no_comments):
        for spec in m_imp.group(1).split(","):
            parts = spec.strip().split()
            if len(parts) == 3 and parts[0] in ("it", "test", "describe", "suite") and parts[1] == "as":
                namespaceable_roots.add(parts[2])
    for m_ext in _EXTEND_ALIAS_RE.finditer(stripped):
        namespaceable_roots.add(m_ext.group(1))

    def _eval_rhs_vitest_ref(rhs_start: int) -> tuple[bool, bool, int]:
        """Parse an assignment/destructuring RHS; return (is_vitest_ref, has_fails, end_pos)."""
        pos = _skip_ws(stripped, rhs_start)
        paren_depth = 0
        while pos < n and stripped[pos] == "(":
            paren_depth += 1
            pos = _skip_ws(stripped, pos + 1)
        m_id = _IDENT_RE.match(stripped, pos)
        if not m_id:
            return False, False, pos
        name = m_id.group(0)
        cur = m_id.end()
        # Allow namespace prefixes like `vitest.it`, `globalThis.test`, `ns?.describe`.
        if name not in namespaceable_roots and name not in unqualified_roots and name not in direct_fails_names:
            while True:
                p_ws = _skip_ws(stripped, cur)
                if stripped[p_ws : p_ws + 2] == "?.":
                    p_ws = _skip_ws(stripped, p_ws + 2)
                elif p_ws < n and stripped[p_ws] == ".":
                    p_ws = _skip_ws(stripped, p_ws + 1)
                else:
                    break
                m_next = _IDENT_RE.match(stripped, p_ws)
                if not m_next:
                    return False, False, pos
                name = m_next.group(0)
                cur = m_next.end()
                if name in namespaceable_roots:
                    break
            else:
                return False, False, pos
            if name not in namespaceable_roots:
                return False, False, pos
        # Step past closing `)` around parenthesized root like `(it).fails` or `(vitest.test).concurrent.fails`.
        while paren_depth > 0:
            p_close = _skip_ws(stripped, cur)
            if p_close < n and stripped[p_close] == ")":
                paren_depth -= 1
                cur = p_close + 1
                continue
            break
        end_pos, has_fails, invoke_kind, valid = _parse_vitest_chain(
            stripped,
            no_comments,
            template_end_map,
            cur,
            initial_has_fails=(name in direct_fails_names),
            true_vars=true_vars,
            fails_opts_vars=fails_opts_vars,
        )
        if not valid or invoke_kind != "direct":
            return False, False, end_pos
        while paren_depth > 0 and end_pos < n and stripped[end_pos] == ")":
            paren_depth -= 1
            end_pos = _skip_ws(stripped, end_pos + 1)
        if paren_depth != 0:
            return False, False, end_pos
        # Strip optional TS non-null `!` / `as Type` / `satisfies Type`
        while end_pos < n:
            if stripped[end_pos] == "!":
                end_pos = _skip_ws(stripped, end_pos + 1)
                continue
            m_as = _TS_TYPE_ASSERT_RE.match(stripped, end_pos)
            if m_as:
                end_pos = _skip_ws(stripped, m_as.end())
                continue
            break
        # Must NOT be an immediate test call like `const r = it.fails('x', ...)`
        if end_pos < n and (stripped[end_pos] == "(" or no_comments[end_pos] == "`"):
            return False, False, end_pos
        return True, has_fails, end_pos

    def _collect_destruct_pattern(inner_pattern: str, rhs_has_fails: bool) -> bool:
        """Recursively parse `{ fails, ['fails']: mf, concurrent: { fails: f } }` destructuring patterns."""
        added_any = False
        for e_start, e_end in _split_top_level_args(inner_pattern, 0):
            seg = inner_pattern[e_start:e_end].strip()
            if not seg or seg.startswith("..."):
                continue
            colon_idx = -1
            p_d = b_d = c_d = 0
            for idx, ch in enumerate(seg):
                if ch == "(":
                    p_d += 1
                elif ch == ")":
                    p_d -= 1
                elif ch == "[":
                    b_d += 1
                elif ch == "]":
                    b_d -= 1
                elif ch == "{":
                    c_d += 1
                elif ch == "}":
                    c_d -= 1
                elif ch == ":" and p_d == 0 and b_d == 0 and c_d == 0:
                    colon_idx = idx
                    break
            if colon_idx >= 0:
                prop = _normalize_js_prop_key(seg[:colon_idx])
                if prop is None:
                    continue
                rhs_pat = seg[colon_idx + 1 :].strip()
                if rhs_pat.startswith("{"):
                    end_sub = _scan_balanced(rhs_pat, 0, "{", "}")
                    if end_sub is not None and prop in _VITEST_MODIFIERS:
                        sub_has_fails = rhs_has_fails or (prop == "fails")
                        if _collect_destruct_pattern(rhs_pat[1 : end_sub - 1], sub_has_fails):
                            added_any = True
                    continue
                local_name = rhs_pat.split("=", 1)[0].strip()
            else:
                prop = seg.split("=", 1)[0].strip()
                local_name = prop
            if not _IDENT_RE.fullmatch(local_name):
                continue
            if prop == "fails" or (rhs_has_fails and prop in _VITEST_MODIFIERS):
                if local_name not in direct_fails_names:
                    direct_fails_names.add(local_name)
                    added_any = True
            elif prop in _VITEST_MODIFIERS:
                if local_name not in unqualified_roots and local_name not in namespaceable_roots:
                    unqualified_roots.add(local_name)
                    added_any = True
        return added_any

    destruct_spans: list[tuple[int, int]] = []
    changed = True
    while changed:
        changed = False
        for head_re in (_VAR_ASSIGN_HEAD_RE, _BARE_ASSIGN_HEAD_RE):
            for m_asg in head_re.finditer(stripped):
                lhs_name = m_asg.group(1)
                rhs_end = _scan_js_expr_end(stripped, m_asg.end())
                rhs_s = stripped[m_asg.end() : rhs_end]
                rhs_r = no_comments[m_asg.end() : rhs_end]
                # Track `const fails = true` / `const opts = { fails: true }` bindings
                if _normalize_js_bool_true(rhs_s, true_vars):
                    if lhs_name not in true_vars:
                        true_vars.add(lhs_name)
                        changed = True
                    continue
                u_r, u_s = _unwrap_js_expr(rhs_r, rhs_s)
                if (
                    (u_s.startswith("{") and _options_object_has_fails_true(u_r, u_s, true_vars, fails_opts_vars))
                    or u_s in fails_opts_vars
                ):
                    if lhs_name not in fails_opts_vars:
                        fails_opts_vars.add(lhs_name)
                        changed = True
                    continue
                is_ref, rhs_has_fails, _end_p = _eval_rhs_vitest_ref(m_asg.end())
                if not is_ref:
                    continue
                if rhs_has_fails:
                    if lhs_name not in direct_fails_names:
                        direct_fails_names.add(lhs_name)
                        changed = True
                else:
                    if lhs_name not in namespaceable_roots and lhs_name not in unqualified_roots:
                        unqualified_roots.add(lhs_name)
                        changed = True
        for m_des in _DESTRUCT_KW_RE.finditer(stripped):
            brace_open = m_des.end() - 1
            brace_end = _scan_balanced(stripped, brace_open, "{", "}")
            if brace_end is None:
                continue
            eq_pos = _skip_ws(stripped, brace_end)
            # Optional TS type annotation `: ...` (permitting `=>`) before `=`
            if eq_pos < n and stripped[eq_pos] == ":":
                eq_pos += 1
                while eq_pos < n and stripped[eq_pos] not in (";", "\n"):
                    if stripped[eq_pos : eq_pos + 2] == "=>":
                        eq_pos += 2
                        continue
                    if stripped[eq_pos] == "=":
                        break
                    eq_pos += 1
            if eq_pos >= n or stripped[eq_pos] != "=" or stripped[eq_pos : eq_pos + 2] in ("==", "=>"):
                continue
            is_ref, rhs_has_fails, end_p = _eval_rhs_vitest_ref(eq_pos + 1)
            if not is_ref:
                continue
            span = (m_des.start(), end_p)
            if span not in destruct_spans:
                destruct_spans.append(span)
            inner_pat = no_comments[brace_open + 1 : brace_end - 1]
            if _collect_destruct_pattern(inner_pat, rhs_has_fails):
                changed = True
        # Parenthesized bare destructuring: `({ fails: mf } = it)` / `({ ['fails']: mf } = it.concurrent)`
        for m_pdes in _PAREN_DESTRUCT_RE.finditer(stripped):
            brace_open = m_pdes.end() - 1
            brace_end = _scan_balanced(stripped, brace_open, "{", "}")
            if brace_end is None:
                continue
            eq_pos = _skip_ws(stripped, brace_end)
            if eq_pos >= n or stripped[eq_pos] != "=" or stripped[eq_pos : eq_pos + 2] in ("==", "=>"):
                continue
            is_ref, rhs_has_fails, end_p = _eval_rhs_vitest_ref(eq_pos + 1)
            if not is_ref:
                continue
            close_p = _skip_ws(stripped, end_p)
            if close_p >= n or stripped[close_p] != ")":
                continue
            span = (m_pdes.start(), close_p + 1)
            if span not in destruct_spans:
                destruct_spans.append(span)
            inner_pat = no_comments[brace_open + 1 : brace_end - 1]
            if _collect_destruct_pattern(inner_pat, rhs_has_fails):
                changed = True

    all_names = namespaceable_roots | unqualified_roots | direct_fails_names
    name_alt = "|".join(re.escape(r) for r in sorted(all_names, key=len, reverse=True))
    root_re = re.compile(rf"(?<![A-Za-z0-9_$])(?:{name_alt})\b")

    consumed_callee_end = -1
    for m in root_re.finditer(stripped):
        if m.start() < consumed_callee_end:
            continue
        if any(s <= m.start() < e for s, e in destruct_spans):
            continue
        matched_name = m.group(0)
        # Non-namespaceable aliases (`fails`, `concurrent`, `fAlias`) must NOT follow `.`
        if matched_name not in namespaceable_roots:
            prev_idx = m.start() - 1
            while prev_idx >= 0 and stripped[prev_idx] in " \t\r\n":
                prev_idx -= 1
            if prev_idx >= 0 and stripped[prev_idx] == ".":
                continue

        pos = _skip_ws(stripped, m.end())
        # Step past closing `)` when root or member chain is parenthesized like `(it).fails(...)` or `(vitest.test).fails(...)`.
        left_ws = _walk_left_member_chain(stripped, m.start())
        while True:
            while left_ws >= 0 and stripped[left_ws] in " \t\r\n":
                left_ws -= 1
            if left_ws >= 0 and stripped[left_ws] == "(" and pos < n and stripped[pos] == ")":
                left_ws -= 1
                pos = _skip_ws(stripped, pos + 1)
                continue
            break

        has_fails_mod = matched_name in direct_fails_names
        invoke_kind = "direct"
        valid_chain = True
        while True:
            pos, has_fails_mod, invoke_kind, valid_chain = _parse_vitest_chain(
                stripped,
                no_comments,
                template_end_map,
                pos,
                initial_has_fails=has_fails_mod,
                true_vars=true_vars,
                fails_opts_vars=fails_opts_vars,
            )
            if not valid_chain or pos >= n:
                break
            # Unwrap enclosing grouping/comma parens around full callee: `(it.fails)(...)`, `(0, it.fails)(...)`
            if invoke_kind == "direct" and stripped[pos] == ")":
                lp = _find_matching_enclosing_group_lparen(stripped, pos)
                if lp is not None and lp < m.start():
                    pos = _skip_ws(stripped, pos + 1)
                    continue
            break

        if not valid_chain or pos >= n:
            continue

        if invoke_kind == "direct":
            if has_fails_mod and (stripped[pos] == "(" or no_comments[pos] == "`"):
                fails_lines.append(stripped.count("\n", 0, m.start()) + 1)
                consumed_callee_end = pos
                continue
            if stripped[pos] == "(":
                end_call = _scan_balanced(stripped, pos, "(", ")")
                if end_call is None:
                    continue
                if _call_args_have_fails_true(
                    stripped,
                    no_comments,
                    pos,
                    end_call,
                    min_arg_idx=1,
                    true_vars=true_vars,
                    fails_opts_vars=fails_opts_vars,
                ):
                    fails_lines.append(stripped.count("\n", 0, m.start()) + 1)
                    consumed_callee_end = pos
        elif invoke_kind == "call" and stripped[pos] == "(":
            end_call = _scan_balanced(stripped, pos, "(", ")")
            if end_call is None:
                continue
            if has_fails_mod or _call_args_have_fails_true(
                stripped,
                no_comments,
                pos,
                end_call,
                min_arg_idx=1,
                true_vars=true_vars,
                fails_opts_vars=fails_opts_vars,
            ):
                fails_lines.append(stripped.count("\n", 0, m.start()) + 1)
                consumed_callee_end = pos
        elif invoke_kind == "apply" and stripped[pos] == "(":
            end_call = _scan_balanced(stripped, pos, "(", ")")
            if end_call is None:
                continue
            if has_fails_mod:
                fails_lines.append(stripped.count("\n", 0, m.start()) + 1)
                consumed_callee_end = pos
                continue
            arg_spans = _split_top_level_args(stripped[pos + 1 : end_call - 1], pos + 1)
            if len(arg_spans) >= 2:
                a_start, a_end = arg_spans[1]
                if _options_array_has_fails_true(
                    no_comments[a_start:a_end],
                    stripped[a_start:a_end],
                    true_vars=true_vars,
                    fails_opts_vars=fails_opts_vars,
                ):
                    fails_lines.append(stripped.count("\n", 0, m.start()) + 1)
                    consumed_callee_end = pos

    fails_lines.sort()
    orphan_lines = (
        comment_mark_lines[len(fails_lines) :]
        if len(comment_mark_lines) > len(fails_lines)
        else []
    )
    return fails_lines, orphan_lines


def _walk_safe_files(
    repo_root: pathlib.Path,
    rel_dir: str,
    guard: WallGuard,
    *,
    skip_dirs: frozenset[str] = _VENDOR_DIRS,
) -> tuple[list[str], int]:
    """Recursively collect regular files under rel_dir, never following symlinks or WALL-FOUNDER."""
    found: list[str] = []
    protected_skipped = 0

    def _visit(cur_rel: str) -> None:
        nonlocal protected_skipped
        for name in safe_listdir(repo_root, cur_rel):
            child_rel = f"{cur_rel}/{name}" if cur_rel else name
            st = safe_lstat_rel(repo_root, child_rel)
            if st is None:
                continue
            if stat.S_ISDIR(st.st_mode):
                if name in skip_dirs:
                    if not (
                        name in _BUILD_ARTIFACT_DIRS
                        and (
                            child_rel.startswith(_CODE_SOURCE_PREFIXES)
                            or any(cur_rel == p[:-1] for p in _CODE_SOURCE_PREFIXES)
                        )
                    ):
                        continue
                if guard.is_founder_subtree(child_rel):
                    protected_skipped += 1
                    continue
                _visit(child_rel)
                continue
            if guard.is_founder_path(child_rel):
                protected_skipped += 1
                continue
            if stat.S_ISLNK(st.st_mode):
                raise UnsafeFileError("refused symbolic link inside repository")
            if stat.S_ISREG(st.st_mode):
                found.append(child_rel)
            else:
                raise UnsafeFileError("refused non-regular file inside repository")

    if rel_dir:
        st_top = safe_lstat_rel(repo_root, rel_dir)
        if st_top is None:
            return [], 0
        if stat.S_ISLNK(st_top.st_mode) or not stat.S_ISDIR(st_top.st_mode):
            raise UnsafeFileError("expected real directory inside repository")
    _visit(rel_dir)
    return sorted(found), protected_skipped


def _is_truthy_ast_expr(node: ast.AST) -> bool:
    """Return False only for statically known falsy literals/empty containers; True otherwise (fail-closed)."""
    if isinstance(node, ast.Constant):
        return bool(node.value)
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        return bool(node.elts)
    if isinstance(node, ast.Dict):
        return bool(node.keys)
    return True


def _iter_assign_pairs(target: ast.AST, value: ast.AST):
    """Yield `(target_node, value_node)` pairs across single and nested tuple/list unpacking."""
    if isinstance(target, (ast.Tuple, ast.List)) and isinstance(value, (ast.Tuple, ast.List)):
        t_elts = target.elts
        v_elts = value.elts
        if not any(isinstance(el, ast.Starred) for el in t_elts) and len(t_elts) == len(v_elts):
            for t_el, v_el in zip(t_elts, v_elts):
                yield from _iter_assign_pairs(t_el, v_el)
            return
        for idx, t_el in enumerate(t_elts):
            if isinstance(t_el, ast.Starred):
                continue
            if idx < len(v_elts):
                yield from _iter_assign_pairs(t_el, v_elts[idx])
        return
    yield target, value


def _iter_stmt_assign_pairs(stmt: ast.stmt):
    """Yield all `(target, value)` pairs for `ast.Assign` and `ast.AnnAssign` statements."""
    if isinstance(stmt, ast.Assign):
        for tgt in stmt.targets:
            yield from _iter_assign_pairs(tgt, stmt.value)
    elif isinstance(stmt, ast.AnnAssign) and stmt.value is not None:
        yield from _iter_assign_pairs(stmt.target, stmt.value)


def _is_xfail_call(expr: ast.AST, aliases: set[str], mod_aliases: set[str]) -> bool:
    return isinstance(expr, ast.Call) and _is_xfail_expr(expr.func, aliases, mod_aliases)


def _setattr_expecting_failure_target(node: ast.AST) -> ast.AST | None:
    """Detect `setattr(obj, '__unittest_expecting_failure__', truthy)` or `obj.__setattr__('__unittest_expecting_failure__', truthy)`."""
    if not isinstance(node, ast.Call):
        return None
    # 3-arg form: `setattr(obj, '__unittest_expecting_failure__', val)` / `object.__setattr__(obj, ...)`
    is_three_arg = (
        (isinstance(node.func, ast.Name) and node.func.id == "setattr")
        or (isinstance(node.func, ast.Attribute) and node.func.attr in ("setattr", "__setattr__"))
    )
    if is_three_arg and len(node.args) == 3:
        if isinstance(node.args[1], ast.Constant) and node.args[1].value == "__unittest_expecting_failure__":
            if _is_truthy_ast_expr(node.args[2]):
                return node.args[0]
        return None
    # 2-arg bound-method form: `obj.__setattr__('__unittest_expecting_failure__', val)`
    if isinstance(node.func, ast.Attribute) and node.func.attr == "__setattr__" and len(node.args) == 2:
        if isinstance(node.args[0], ast.Constant) and node.args[0].value == "__unittest_expecting_failure__":
            if _is_truthy_ast_expr(node.args[1]):
                return node.func.value
    return None


def _setattr_bind_triple(node: ast.AST) -> tuple[ast.AST, str, ast.AST] | None:
    """If `node` is `setattr(obj, 'attr_name', val)`, return `(obj, 'attr_name', val)`."""
    if not isinstance(node, ast.Call):
        return None
    is_setattr = (
        (isinstance(node.func, ast.Name) and node.func.id == "setattr")
        or (isinstance(node.func, ast.Attribute) and node.func.attr == "setattr")
    )
    if not is_setattr or len(node.args) != 3:
        return None
    if isinstance(node.args[1], ast.Constant) and isinstance(node.args[1].value, str):
        return node.args[0], node.args[1].value, node.args[2]
    return None


_MAX_TEST_AST_DEPTH = 256
# The node kinds that can carry a mark, name an alias of one, or bind one (ast.parse makes no subclasses of them).
_MARK_NODE_KINDS: dict[type, str] = {
    ast.Constant: "constant",
    ast.Attribute: "attribute",
    ast.Subscript: "subscript",
    ast.Import: "import",
    ast.ImportFrom: "import",
    ast.Assign: "binding",
    ast.AnnAssign: "binding",
    ast.Call: "construct",
    ast.FunctionDef: "construct",
    ast.AsyncFunctionDef: "construct",
    ast.ClassDef: "construct",
}


def _nodes_within_depth(tree: ast.AST, max_depth: int) -> list[ast.AST] | None:
    """All nodes in the order of ast.walk, or None if one lies deeper than max_depth; no Python recursion."""
    nodes: list[ast.AST] = []
    level: list[ast.AST] = [tree]
    depth = 0
    while level:
        if depth > max_depth:
            return None
        nodes += level
        below: list[ast.AST] = []
        for node in level:
            for field in node._fields:
                value = getattr(node, field, None)
                if value.__class__ is list:
                    below.extend([item for item in value if isinstance(item, ast.AST)])
                elif isinstance(value, ast.AST):
                    below.append(value)
        level = below
        depth += 1
    return nodes


def _scan_python_test_source(
    source: str,
    rel: str,
    display_rel: str,
) -> tuple[dict[str, dict[str, Any]], list[str]]:
    """Scan one Python module for decorators, helper/unpack wraps, __unittest_expecting_failure__, and docstrings."""
    marks: dict[str, dict[str, Any]] = {}
    malformed: list[str] = []
    module_label = display_rel[:-3].replace("/", ".") if display_rel.endswith(".py") else display_rel
    try:
        tree = ast.parse(source, filename=display_rel)
    except SyntaxError as exc:
        malformed.append(sanitize_text(f"{display_rel}: syntax error ({exc.msg})"))
        return marks, malformed
    except (RecursionError, ValueError, MemoryError) as exc:
        malformed.append(sanitize_text(f"{display_rel}: parse error ({type(exc).__name__})"))
        return marks, malformed
    nodes = _nodes_within_depth(tree, _MAX_TEST_AST_DEPTH)
    if nodes is None:
        malformed.append(
            sanitize_text(f"{display_rel}: parse error (AST depth exceeds {_MAX_TEST_AST_DEPTH})")
        )
        return marks, malformed

    # One pass over the module's nodes sorts out the few kinds the phases below look at, in the order of ast.walk.
    imports: list[ast.AST] = []
    bindings: list[ast.AST] = []
    constructs: list[ast.AST] = []
    dunder_stores: list[ast.AST] = []
    names_dunder = False  # an attribute or a string of the module is `__unittest_expecting_failure__`
    for node in nodes:
        kind = _MARK_NODE_KINDS.get(node.__class__)
        if kind is None:
            continue
        if kind == "constant":
            if isinstance(node.value, str) and node.value == "__unittest_expecting_failure__":
                names_dunder = True
        elif kind == "attribute":
            if node.attr == "__unittest_expecting_failure__":
                names_dunder = True
                dunder_stores.append(node)
        elif kind == "subscript":
            dunder_stores.append(node)
        elif kind == "import":
            imports.append(node)
        else:
            constructs.append(node)
            if kind == "binding":
                bindings.append(node)

    aliases, mod_aliases = _collect_expected_failure_aliases(imports, bindings)
    mod_stmts = list(_iter_scope_statements(tree.body))
    covered_nodes: set[int] = set()
    mod_xfail_def_nodes: dict[str, list[ast.AST]] = {}
    cls_xfail_def_nodes: dict[tuple[str, str], list[ast.AST]] = {}

    def _record_mark(test_id: str, source_kind: str, condition: str = "") -> None:
        marks.setdefault(
            test_id,
            {
                "file": display_rel,
                "test_id": test_id,
                "source": source_kind,
                "condition": condition,
            },
        )

    def _mark_origin_covered(name: str, cls_name: str | None = None) -> None:
        if cls_name is not None:
            for orig in cls_xfail_def_nodes.get((cls_name, name), ()):
                covered_nodes.add(id(orig))
        for orig in mod_xfail_def_nodes.get(name, ()):
            covered_nodes.add(id(orig))

    # Phase 1: Collect module-scope xfail-marked functions, classes, and attribute mutations.
    mod_xfail_funcs: set[str] = set()
    mod_attr_xfails: set[tuple[str, str]] = set()
    mod_defined_classes: set[str] = {
        s.name for s in mod_stmts if isinstance(s, ast.ClassDef)
    }

    for stmt in mod_stmts:
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if any(_is_xfail_expr(d, aliases, mod_aliases) for d in stmt.decorator_list):
                mod_xfail_funcs.add(stmt.name)
                mod_xfail_def_nodes.setdefault(stmt.name, []).append(stmt)
        elif isinstance(stmt, ast.ClassDef):
            if any(_is_xfail_expr(d, aliases, mod_aliases) for d in stmt.decorator_list):
                mod_xfail_funcs.add(stmt.name)
                covered_nodes.add(id(stmt))
                _record_mark(f"{module_label}.{stmt.name}.<class>", "class_decorator")

    def _mark_dunder_target_module(target_obj: ast.AST, origin_node: ast.AST | None = None) -> bool:
        added = False
        if isinstance(target_obj, ast.Name):
            if target_obj.id not in mod_xfail_funcs:
                mod_xfail_funcs.add(target_obj.id)
                added = True
            if origin_node is not None:
                mod_xfail_def_nodes.setdefault(target_obj.id, []).append(origin_node)
            if target_obj.id in mod_defined_classes:
                if origin_node is not None:
                    covered_nodes.add(id(origin_node))
                _record_mark(
                    f"{module_label}.{target_obj.id}.__unittest_expecting_failure__",
                    "expecting_failure_attr",
                )
        elif isinstance(target_obj, ast.Attribute) and isinstance(target_obj.value, ast.Name):
            pair = (target_obj.value.id, target_obj.attr)
            if pair not in mod_attr_xfails:
                mod_attr_xfails.add(pair)
                added = True
            if origin_node is not None:
                cls_xfail_def_nodes.setdefault(pair, []).append(origin_node)
            if target_obj.attr.startswith(expected_failures.TEST_PREFIX):
                if origin_node is not None:
                    covered_nodes.add(id(origin_node))
                _record_mark(
                    f"{module_label}.{target_obj.value.id}.{target_obj.attr}",
                    "expecting_failure_attr",
                )
        return added

    changed = True
    while changed:
        changed = False
        for stmt in mod_stmts:
            for tgt, val in _iter_stmt_assign_pairs(stmt):
                if isinstance(tgt, ast.Attribute) and tgt.attr == "__unittest_expecting_failure__":
                    if _is_truthy_ast_expr(val):
                        if _mark_dunder_target_module(tgt.value, tgt):
                            changed = True
                    else:
                        covered_nodes.add(id(tgt))
                    continue
                val_is_xfail = (
                    _is_xfail_call(val, aliases, mod_aliases)
                    or (isinstance(val, ast.Name) and val.id in mod_xfail_funcs)
                    or (
                        isinstance(val, ast.Attribute)
                        and isinstance(val.value, ast.Name)
                        and (val.value.id, val.attr) in mod_attr_xfails
                    )
                )
                if _is_xfail_call(val, aliases, mod_aliases) and val.args:
                    if _mark_dunder_target_module(val.args[0], val):
                        changed = True
                if val_is_xfail:
                    if isinstance(tgt, ast.Name) and tgt.id not in mod_xfail_funcs:
                        mod_xfail_funcs.add(tgt.id)
                        if _is_xfail_call(val, aliases, mod_aliases):
                            mod_xfail_def_nodes.setdefault(tgt.id, []).append(val)
                        elif isinstance(val, ast.Name):
                            mod_xfail_def_nodes.setdefault(tgt.id, []).extend(mod_xfail_def_nodes.get(val.id, ()))
                        changed = True
                    elif isinstance(tgt, ast.Attribute) and isinstance(tgt.value, ast.Name):
                        pair = (tgt.value.id, tgt.attr)
                        if pair not in mod_attr_xfails:
                            mod_attr_xfails.add(pair)
                            changed = True
                        if tgt.attr.startswith(expected_failures.TEST_PREFIX):
                            if _is_xfail_call(val, aliases, mod_aliases):
                                covered_nodes.add(id(val))
                            elif isinstance(val, ast.Name):
                                _mark_origin_covered(val.id)
                            elif isinstance(val, ast.Attribute) and isinstance(val.value, ast.Name):
                                _mark_origin_covered(val.attr, val.value.id)
                            _record_mark(
                                f"{module_label}.{tgt.value.id}.{tgt.attr}",
                                "functional_wrap",
                            )
            if isinstance(stmt, ast.Expr):
                dunder_tgt = _setattr_expecting_failure_target(stmt.value)
                if dunder_tgt is not None:
                    if _mark_dunder_target_module(dunder_tgt, stmt.value):
                        changed = True
                elif _is_xfail_call(stmt.value, aliases, mod_aliases) and stmt.value.args:
                    if _mark_dunder_target_module(stmt.value.args[0], stmt.value):
                        changed = True
                else:
                    bind = _setattr_bind_triple(stmt.value)
                    if bind is not None:
                        b_obj, b_attr, b_val = bind
                        b_is_xfail = (
                            _is_xfail_call(b_val, aliases, mod_aliases)
                            or (isinstance(b_val, ast.Name) and b_val.id in mod_xfail_funcs)
                            or (
                                isinstance(b_val, ast.Attribute)
                                and isinstance(b_val.value, ast.Name)
                                and (b_val.value.id, b_val.attr) in mod_attr_xfails
                            )
                        )
                        if b_is_xfail and isinstance(b_obj, ast.Name):
                            pair = (b_obj.id, b_attr)
                            if pair not in mod_attr_xfails:
                                mod_attr_xfails.add(pair)
                                changed = True
                            if b_attr.startswith(expected_failures.TEST_PREFIX):
                                if _is_xfail_call(b_val, aliases, mod_aliases):
                                    covered_nodes.add(id(b_val))
                                elif isinstance(b_val, ast.Name):
                                    _mark_origin_covered(b_val.id)
                                _record_mark(f"{module_label}.{b_obj.id}.{b_attr}", "functional_wrap")

    # Phase 2: Walk each class (recursively for nested classes), propagating outer & class-local xfails.
    def _walk_class(cls: ast.ClassDef, prefix: str, outer_xfail_funcs: set[str]) -> None:
        qual_cls = f"{prefix}.{cls.name}" if prefix else cls.name
        class_aliases = set(aliases)
        cls_stmts = list(_iter_scope_statements(cls.body))

        if any(_is_xfail_expr(d, class_aliases, mod_aliases) for d in cls.decorator_list):
            covered_nodes.add(id(cls))
            _record_mark(f"{module_label}.{qual_cls}.<class>", "class_decorator")

        # Collect local expectedFailure aliases defined directly in this class scope.
        alias_changed = True
        while alias_changed:
            alias_changed = False
            for stmt in cls_stmts:
                for tgt, val in _iter_stmt_assign_pairs(stmt):
                    if isinstance(tgt, ast.Name) and _is_xfail_expr(val, class_aliases, mod_aliases):
                        if tgt.id not in class_aliases:
                            class_aliases.add(tgt.id)
                            alias_changed = True

        class_xfail_funcs: set[str] = set(outer_xfail_funcs)
        local_bound_names: set[str] = set()
        local_origin_nodes: dict[str, list[ast.AST]] = {}
        for cname, aname in mod_attr_xfails:
            if cname == cls.name:
                class_xfail_funcs.add(aname)
                local_bound_names.add(aname)

        # Pass 2a: Direct methods, nested classes, docstrings, and in-method `self.__unittest_expecting_failure__`.
        for stmt in cls_stmts:
            if isinstance(stmt, ast.ClassDef):
                _walk_class(stmt, qual_cls, class_xfail_funcs)
                continue
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                local_bound_names.add(stmt.name)
                has_dec = any(_is_xfail_expr(d, class_aliases, mod_aliases) for d in stmt.decorator_list)
                if has_dec:
                    class_xfail_funcs.add(stmt.name)
                    local_origin_nodes.setdefault(stmt.name, []).append(stmt)
                    cls_xfail_def_nodes.setdefault((cls.name, stmt.name), []).append(stmt)
                # Detect `self.__unittest_expecting_failure__ = True` or `setattr(self, ..., True)` inside method body.
                method_sets_dunder = False
                for sub in ast.walk(stmt) if names_dunder else ():
                    if isinstance(sub, (ast.Assign, ast.AnnAssign)):
                        for sub_tgt, sub_val in _iter_stmt_assign_pairs(sub):
                            if isinstance(sub_tgt, ast.Attribute) and sub_tgt.attr == "__unittest_expecting_failure__":
                                if _is_truthy_ast_expr(sub_val):
                                    method_sets_dunder = True
                                covered_nodes.add(id(sub_tgt))
                    elif isinstance(sub, ast.Expr):
                        if _setattr_expecting_failure_target(sub.value) is not None:
                            method_sets_dunder = True
                            covered_nodes.add(id(sub.value))
                if method_sets_dunder:
                    class_xfail_funcs.add(stmt.name)
                    if not stmt.name.startswith(expected_failures.TEST_PREFIX):
                        _record_mark(f"{module_label}.{qual_cls}.{stmt.name}", "expecting_failure_attr")

                if not stmt.name.startswith(expected_failures.TEST_PREFIX):
                    continue
                test_id = f"{module_label}.{qual_cls}.{stmt.name}"
                if has_dec:
                    covered_nodes.add(id(stmt))
                    marks[test_id] = {
                        "file": display_rel,
                        "test_id": test_id,
                        "source": "decorator",
                        "condition": "",
                    }
                elif method_sets_dunder:
                    _record_mark(test_id, "expecting_failure_attr")
                doc_mark, err = _read_method_docstring_mark(stmt, test_id)
                if err is not None:
                    malformed.append(sanitize_text(err))
                elif doc_mark is not None:
                    if test_id in marks:
                        marks[test_id]["source"] = "decorator+docstring"
                        marks[test_id]["condition"] = sanitize_text(doc_mark.condition)
                    else:
                        marks[test_id] = {
                            "file": display_rel,
                            "test_id": test_id,
                            "source": "docstring_only",
                            "condition": sanitize_text(doc_mark.condition),
                        }

        # Pass 2b: Fixed-point propagation for assignments, tuple/list unpacking, helper aliases,
        #          and `__unittest_expecting_failure__` / `setattr(...)` in class body.
        cls_changed = True
        while cls_changed:
            cls_changed = False
            for stmt in cls_stmts:
                for tgt, val in _iter_stmt_assign_pairs(stmt):
                    if isinstance(tgt, ast.Name) and tgt.id == "__unittest_expecting_failure__":
                        covered_nodes.add(id(tgt))
                        if _is_truthy_ast_expr(val):
                            _record_mark(
                                f"{module_label}.{qual_cls}.__unittest_expecting_failure__",
                                "expecting_failure_attr",
                            )
                        continue
                    if isinstance(tgt, ast.Attribute) and tgt.attr == "__unittest_expecting_failure__":
                        if not _is_truthy_ast_expr(val):
                            covered_nodes.add(id(tgt))
                            continue
                        if isinstance(tgt.value, ast.Name):
                            local_bound_names.add(tgt.value.id)
                            local_origin_nodes.setdefault(tgt.value.id, []).append(tgt)
                            if tgt.value.id not in class_xfail_funcs:
                                class_xfail_funcs.add(tgt.value.id)
                                cls_changed = True
                        continue
                    if isinstance(tgt, ast.Name):
                        local_bound_names.add(tgt.id)
                    if _is_xfail_call(val, class_aliases, mod_aliases):
                        if isinstance(tgt, ast.Name):
                            local_origin_nodes.setdefault(tgt.id, []).append(val)
                            if tgt.id not in class_xfail_funcs:
                                class_xfail_funcs.add(tgt.id)
                                cls_changed = True
                        if val.args and isinstance(val.args[0], ast.Name):
                            local_bound_names.add(val.args[0].id)
                            local_origin_nodes.setdefault(val.args[0].id, []).append(val)
                            if val.args[0].id not in class_xfail_funcs:
                                class_xfail_funcs.add(val.args[0].id)
                                cls_changed = True
                        continue
                    val_is_xfail = (
                        (isinstance(val, ast.Name) and val.id in class_xfail_funcs)
                        or (
                            isinstance(val, ast.Attribute)
                            and isinstance(val.value, ast.Name)
                            and (val.value.id, val.attr) in mod_attr_xfails
                        )
                    )
                    if val_is_xfail and isinstance(tgt, ast.Name):
                        if isinstance(val, ast.Name):
                            local_origin_nodes.setdefault(tgt.id, []).extend(local_origin_nodes.get(val.id, ()))
                            local_origin_nodes.setdefault(tgt.id, []).extend(mod_xfail_def_nodes.get(val.id, ()))
                        elif isinstance(val, ast.Attribute) and isinstance(val.value, ast.Name):
                            local_origin_nodes.setdefault(tgt.id, []).extend(
                                cls_xfail_def_nodes.get((val.value.id, val.attr), ())
                            )
                        if tgt.id not in class_xfail_funcs:
                            class_xfail_funcs.add(tgt.id)
                            cls_changed = True
                if isinstance(stmt, ast.Expr):
                    dunder_tgt = _setattr_expecting_failure_target(stmt.value)
                    if dunder_tgt is not None and isinstance(dunder_tgt, ast.Name):
                        local_bound_names.add(dunder_tgt.id)
                        local_origin_nodes.setdefault(dunder_tgt.id, []).append(stmt.value)
                        if dunder_tgt.id not in class_xfail_funcs:
                            class_xfail_funcs.add(dunder_tgt.id)
                            cls_changed = True
                    elif _is_xfail_call(stmt.value, class_aliases, mod_aliases) and stmt.value.args:
                        arg0 = stmt.value.args[0]
                        if isinstance(arg0, ast.Name):
                            local_bound_names.add(arg0.id)
                            local_origin_nodes.setdefault(arg0.id, []).append(stmt.value)
                            if arg0.id not in class_xfail_funcs:
                                class_xfail_funcs.add(arg0.id)
                                cls_changed = True

        for nm in sorted(class_xfail_funcs & local_bound_names):
            mod_attr_xfails.add((cls.name, nm))
            if nm.startswith(expected_failures.TEST_PREFIX):
                for orig in local_origin_nodes.get(nm, ()):
                    covered_nodes.add(id(orig))
                _mark_origin_covered(nm, cls.name)
                _record_mark(f"{module_label}.{qual_cls}.{nm}", "functional_wrap")

    for stmt in mod_stmts:
        if isinstance(stmt, ast.ClassDef):
            _walk_class(stmt, "", mod_xfail_funcs)

    # Phase 3: Re-propagate module-level bindings after class bodies (catches `C.test_x = C._h` / `Other.test_x = C._h`).
    post_changed = True
    while post_changed:
        post_changed = False
        for stmt in mod_stmts:
            for tgt, val in _iter_stmt_assign_pairs(stmt):
                val_is_xfail = (
                    (isinstance(val, ast.Name) and val.id in mod_xfail_funcs)
                    or (
                        isinstance(val, ast.Attribute)
                        and isinstance(val.value, ast.Name)
                        and (val.value.id, val.attr) in mod_attr_xfails
                    )
                )
                if not val_is_xfail:
                    continue
                if isinstance(tgt, ast.Name) and tgt.id not in mod_xfail_funcs:
                    mod_xfail_funcs.add(tgt.id)
                    post_changed = True
                elif isinstance(tgt, ast.Attribute) and isinstance(tgt.value, ast.Name):
                    pair = (tgt.value.id, tgt.attr)
                    if pair not in mod_attr_xfails:
                        mod_attr_xfails.add(pair)
                        post_changed = True
                    if tgt.attr.startswith(expected_failures.TEST_PREFIX):
                        if isinstance(val, ast.Name):
                            _mark_origin_covered(val.id)
                        elif isinstance(val, ast.Attribute) and isinstance(val.value, ast.Name):
                            _mark_origin_covered(val.attr, val.value.id)
                        _record_mark(f"{module_label}.{tgt.value.id}.{tgt.attr}", "functional_wrap")
            if isinstance(stmt, ast.Expr):
                bind = _setattr_bind_triple(stmt.value)
                if bind is not None:
                    b_obj, b_attr, b_val = bind
                    b_is_xfail = (
                        (isinstance(b_val, ast.Name) and b_val.id in mod_xfail_funcs)
                        or (
                            isinstance(b_val, ast.Attribute)
                            and isinstance(b_val.value, ast.Name)
                            and (b_val.value.id, b_val.attr) in mod_attr_xfails
                        )
                    )
                    if b_is_xfail and isinstance(b_obj, ast.Name):
                        pair = (b_obj.id, b_attr)
                        if pair not in mod_attr_xfails:
                            mod_attr_xfails.add(pair)
                            post_changed = True
                        if b_attr.startswith(expected_failures.TEST_PREFIX):
                            if isinstance(b_val, ast.Name):
                                _mark_origin_covered(b_val.id)
                            elif isinstance(b_val, ast.Attribute) and isinstance(b_val.value, ast.Name):
                                _mark_origin_covered(b_val.attr, b_val.value.id)
                            _record_mark(f"{module_label}.{b_obj.id}.{b_attr}", "functional_wrap")

    # Phase 4: Fail-closed pass over every node of the tree catching ANY remaining xfail construct anywhere
    #          in the AST (cross-file decorated helpers, nested-def factories, load_tests wraps,
    #          starred-unpack/expression calls, __dict__['__unittest_expecting_failure__'] writes,
    #          and expression-embedded setattr/__setattr__ calls).
    for node in constructs:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if id(node) not in covered_nodes and any(
                _is_xfail_expr(d, aliases, mod_aliases) for d in node.decorator_list
            ):
                covered_nodes.add(id(node))
                _record_mark(
                    f"{module_label}.<ast>:{getattr(node, 'lineno', 0)}:{node.name}",
                    "ast_decorator",
                )
        elif isinstance(node, ast.Call):
            if id(node) in covered_nodes:
                continue
            if _is_xfail_expr(node.func, aliases, mod_aliases):
                covered_nodes.add(id(node))
                _record_mark(
                    f"{module_label}.<ast>:{getattr(node, 'lineno', 0)}:xfail_call",
                    "ast_call",
                )
            elif _setattr_expecting_failure_target(node) is not None:
                covered_nodes.add(id(node))
                _record_mark(
                    f"{module_label}.<ast>:{getattr(node, 'lineno', 0)}:setattr_expecting_failure",
                    "expecting_failure_attr",
                )
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            for tgt, val in _iter_stmt_assign_pairs(node):
                if id(tgt) in covered_nodes:
                    continue
                is_dunder_store = (
                    (isinstance(tgt, ast.Attribute) and tgt.attr == "__unittest_expecting_failure__")
                    or (
                        isinstance(tgt, ast.Subscript)
                        and isinstance(tgt.slice, ast.Constant)
                        and tgt.slice.value == "__unittest_expecting_failure__"
                    )
                )
                if is_dunder_store:
                    covered_nodes.add(id(tgt))
                    if _is_truthy_ast_expr(val):
                        _record_mark(
                            f"{module_label}.<ast>:{getattr(tgt, 'lineno', 0)}:expecting_failure_write",
                            "expecting_failure_attr",
                        )

    # Catch any remaining Store to `__unittest_expecting_failure__` outside Assign/AnnAssign
    # (e.g., `for obj.__unittest_expecting_failure__ in ...`, AugAssign, starred target).
    for node in dunder_stores:
        if id(node) in covered_nodes:
            continue
        if (
            isinstance(node, ast.Attribute)
            and isinstance(node.ctx, ast.Store)
            and node.attr == "__unittest_expecting_failure__"
        ):
            covered_nodes.add(id(node))
            _record_mark(
                f"{module_label}.<ast>:{getattr(node, 'lineno', 0)}:expecting_failure_store",
                "expecting_failure_attr",
            )
        elif (
            isinstance(node, ast.Subscript)
            and isinstance(node.ctx, ast.Store)
            and isinstance(node.slice, ast.Constant)
            and node.slice.value == "__unittest_expecting_failure__"
        ):
            covered_nodes.add(id(node))
            _record_mark(
                f"{module_label}.<ast>:{getattr(node, 'lineno', 0)}:expecting_failure_subscript_store",
                "expecting_failure_attr",
            )

    return marks, malformed


def check_gate_1_expected_failures(repo_root: pathlib.Path, guard: WallGuard) -> GateResult:
    py_marks: dict[str, dict[str, Any]] = {}
    py_malformed: list[str] = []
    py_files_scanned = 0
    spine_py_files_scanned = 0
    protected_skipped = 0

    tests_dir = expected_failures.TESTS
    st_tests = safe_lstat_rel(repo_root, tests_dir)
    if st_tests is None:
        return GateResult(
            number=1,
            id="standing_expected_failures",
            name="Standing Expected-Failure Marks",
            status="fail",
            ready=False,
            evaluated_in_overall=True,
            summary="Python test directory packages/spine/tests is missing",
            details={
                "python_mark_count": 0,
                "web_mark_count": 0,
                "total_marks": 0,
                "malformed_count": 0,
                "files": [],
                "python_files_scanned": 0,
                "web_files_scanned": 0,
                "missing_python_tests_dir": True,
            },
        )
    if stat.S_ISLNK(st_tests.st_mode) or not stat.S_ISDIR(st_tests.st_mode):
        raise UnsafeFileError("packages/spine/tests is not a real directory")

    # Walk the entire repository (skipping vendor dirs and WALL-FOUNDER) so marks in
    # road/, tools/, packages/, evals/, and web/ are never missed.
    repo_files, repo_protected = _walk_safe_files(repo_root, "", guard)
    protected_skipped += repo_protected

    web_marks: list[dict[str, Any]] = []
    web_files_scanned = 0
    tests_prefix = f"{tests_dir}/"
    for rel in repo_files:
        if rel.endswith(".py"):
            source = safe_read_text(repo_root, rel)
            py_files_scanned += 1
            if rel.startswith(tests_prefix):
                spine_py_files_scanned += 1
            display_rel = safe_display_path(rel, guard)
            file_marks, file_malformed = _scan_python_test_source(source, rel, display_rel)
            py_marks.update(file_marks)
            py_malformed.extend(file_malformed)
            continue
        base = rel.rsplit("/", 1)[-1]
        if (".test." in base or ".spec." in base) and rel.endswith(_WEB_TEST_EXTS):
            source = safe_read_text(repo_root, rel)
            web_files_scanned += 1
            display_rel = safe_display_path(rel, guard)
            call_lines, orphan_lines = _scan_web_expected_failures(
                source, is_jsx=rel.endswith((".tsx", ".jsx"))
            )
            for ln in call_lines:
                web_marks.append({"file": display_rel, "line": ln, "kind": "vitest_fails"})
            for ln in orphan_lines:
                web_marks.append({"file": display_rel, "line": ln, "kind": "orphan_comment_mark"})

    py_count = len(py_marks)
    web_count = len(web_marks)
    total_marks = py_count + web_count
    malformed_count = len(py_malformed)
    affected_files = sorted(
        {item["file"] for item in py_marks.values()}
        | {item["file"] for item in web_marks}
    )

    ready = spine_py_files_scanned > 0 and total_marks == 0 and malformed_count == 0
    if spine_py_files_scanned == 0:
        summary = "No Python test modules found under packages/spine/tests"
    elif ready:
        summary = (
            f"0 standing expected-failure marks across {py_files_scanned} Python "
            f"and {web_files_scanned} Web test files"
        )
    else:
        summary = (
            f"{total_marks} standing expected-failure mark(s) "
            f"(Python: {py_count}, Web: {web_count}, malformed: {malformed_count}) "
            f"across {len(affected_files)} file(s)"
        )

    return GateResult(
        number=1,
        id="standing_expected_failures",
        name="Standing Expected-Failure Marks",
        status="pass" if ready else "fail",
        ready=ready,
        evaluated_in_overall=True,
        summary=summary,
        details={
            "python_mark_count": py_count,
            "web_mark_count": web_count,
            "total_marks": total_marks,
            "malformed_count": malformed_count,
            "files": affected_files,
            "python_marks": sorted(py_marks.keys()),
            "web_marks": web_marks,
            "malformed": py_malformed,
            "python_files_scanned": py_files_scanned,
            "web_files_scanned": web_files_scanned,
            "protected_skipped": protected_skipped,
        },
    )


# ---------------------------------------------------------------------------
# Gate 2: Migration Contiguity & Ledger Completeness (PostgreSQL Lexer)
# ---------------------------------------------------------------------------

def _pg_split_top_level_statements(sql: str) -> list[tuple[str, list[str]]]:
    """Lex PostgreSQL SQL into (code_with_str_placeholders, string_literal_values) statements.

    Handles `--` line comments, nested `/* /* */ */` block comments, standard `'...'`
    strings (`''` escapes), PostgreSQL `E'...'`/`e'...'` escape strings (`\'`, `\\`, `''`),
    `"..."` quoted identifiers, and `$tag$...$tag$` dollar-quoted strings.
    """
    stmts: list[tuple[str, list[str]]] = []
    cur: list[str] = []
    literals: list[str] = []
    i = 0
    n = len(sql)
    while i < n:
        ch = sql[i]
        nxt = sql[i + 1] if i + 1 < n else ""

        # Line comment `-- ... \n`
        if ch == "-" and nxt == "-":
            j = i + 2
            while j < n and sql[j] != "\n":
                j += 1
            cur.append(" ")
            i = j
            continue

        # Nested block comment `/* ... /* ... */ ... */`
        if ch == "/" and nxt == "*":
            depth = 1
            j = i + 2
            while j < n and depth > 0:
                if sql[j] == "/" and j + 1 < n and sql[j + 1] == "*":
                    depth += 1
                    j += 2
                elif sql[j] == "*" and j + 1 < n and sql[j + 1] == "/":
                    depth -= 1
                    j += 2
                else:
                    j += 1
            cur.append(" ")
            i = j
            continue

        # PostgreSQL escape string `E'...'` or `e'...'` (backslash escapes + `''`)
        if (
            ch in ("E", "e")
            and nxt == "'"
            and (i == 0 or not (sql[i - 1].isalnum() or sql[i - 1] in ("_", "$")))
        ):
            j = i + 2
            buf: list[str] = []
            while j < n:
                if sql[j] == "\\" and j + 1 < n:
                    buf.append(sql[j + 1])
                    j += 2
                    continue
                if sql[j] == "'":
                    if j + 1 < n and sql[j + 1] == "'":
                        buf.append("'")
                        j += 2
                        continue
                    j += 1
                    break
                buf.append(sql[j])
                j += 1
            idx = len(literals)
            literals.append("".join(buf))
            cur.append(f" __STR_{idx}__ ")
            i = j
            continue

        # Standard single-quoted string literal `'...'` (with `''` escape)
        if ch == "'":
            j = i + 1
            buf = []
            while j < n:
                if sql[j] == "'":
                    if j + 1 < n and sql[j + 1] == "'":
                        buf.append("'")
                        j += 2
                        continue
                    j += 1
                    break
                buf.append(sql[j])
                j += 1
            idx = len(literals)
            literals.append("".join(buf))
            cur.append(f" __STR_{idx}__ ")
            i = j
            continue

        # Double-quoted identifier `"..."` (with `""` escape)
        if ch == '"':
            j = i + 1
            while j < n:
                if sql[j] == '"':
                    if j + 1 < n and sql[j + 1] == '"':
                        j += 2
                        continue
                    j += 1
                    break
                j += 1
            cur.append(sql[i:j])
            i = j
            continue

        # Dollar-quoted string literal `$$...$$` or `$tag$...$tag$`
        if ch == "$":
            m_tag = _DOLLAR_TAG_RE.match(sql, i)
            if m_tag:
                delim = m_tag.group(0)
                end_idx = sql.find(delim, m_tag.end())
                cur.append(" __DOLLAR_STR__ ")
                i = (end_idx + len(delim)) if end_idx >= 0 else n
                continue

        if ch == ";":
            stmts.append(("".join(cur), literals))
            cur = []
            literals = []
            i += 1
            continue

        cur.append(ch)
        i += 1

    if cur:
        stmts.append(("".join(cur), literals))
    return stmts


_PG_IDENT_TOKEN = r'(?:"(?:""|[^"])*"|[A-Za-z_][A-Za-z0-9_$]*)'
_PG_ANCHORED_INSERT_MIG_RE = re.compile(
    rf"\A\s*INSERT\s+INTO\s+(?P<schema>{_PG_IDENT_TOKEN})\s*\.\s*(?P<table>{_PG_IDENT_TOKEN})\s*(?P<rest>.*)\Z",
    re.IGNORECASE | re.DOTALL,
)
_PG_VALUES_LEAD_RE = re.compile(
    r"\A\s*(?:OVERRIDING\s+(?:SYSTEM|USER)\s+VALUE\s+)?VALUES\s*",
    re.IGNORECASE,
)
_STR_EXACT_RE = re.compile(r"\A__STR_(\d+)__(?:\s*::\s*[A-Za-z_][A-Za-z0-9_ ()]*)?\Z")


def _pg_normalize_ident(raw_col: str) -> str:
    """Apply PostgreSQL identifier case rules: fold unquoted to lowercase, preserve quoted case."""
    c = raw_col.strip()
    if len(c) >= 2 and c[0] == '"' and c[-1] == '"':
        return c[1:-1].replace('""', '"')
    return c.lower()


def _pg_scan_balanced_parens(text: str, pos: int) -> int | None:
    """Scan balanced `(...)` in PostgreSQL SQL, ignoring parentheses inside double-quoted identifiers."""
    if pos >= len(text) or text[pos] != "(":
        return None
    depth = 0
    in_quote = False
    i = pos
    n = len(text)
    while i < n:
        ch = text[i]
        if in_quote:
            if ch == '"':
                if i + 1 < n and text[i + 1] == '"':
                    i += 2
                    continue
                in_quote = False
            i += 1
            continue
        if ch == '"':
            in_quote = True
            i += 1
            continue
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return None


def _pg_split_ident_list(raw_list: str) -> list[str]:
    """Split a PostgreSQL identifier list on commas outside double-quoted identifiers (`""` escapes)."""
    parts: list[str] = []
    cur: list[str] = []
    in_quote = False
    i = 0
    n = len(raw_list)
    while i < n:
        ch = raw_list[i]
        if in_quote:
            cur.append(ch)
            if ch == '"':
                if i + 1 < n and raw_list[i + 1] == '"':
                    cur.append('"')
                    i += 2
                    continue
                in_quote = False
            i += 1
            continue
        if ch == '"':
            in_quote = True
            cur.append(ch)
            i += 1
            continue
        if ch == ",":
            parts.append("".join(cur))
            cur = []
            i += 1
            continue
        cur.append(ch)
        i += 1
    parts.append("".join(cur))
    return parts


def _sql_has_migration_self_record(sql: str, version: str) -> bool:
    """Verify an actual top-level INSERT INTO spine.schema_migrations targeting the `version` column."""
    for code_only, literals in _pg_split_top_level_statements(sql):
        m_ins = _PG_ANCHORED_INSERT_MIG_RE.match(code_only)
        if not m_ins:
            continue
        if (
            _pg_normalize_ident(m_ins.group("schema")) != "spine"
            or _pg_normalize_ident(m_ins.group("table")) != "schema_migrations"
        ):
            continue
        rest = m_ins.group("rest")
        version_idx = 0
        if rest.startswith("("):
            col_end = _pg_scan_balanced_parens(rest, 0)
            if col_end is None:
                continue
            cols = [
                _pg_normalize_ident(c)
                for c in _pg_split_ident_list(rest[1 : col_end - 1])
            ]
            if "version" not in cols:
                continue
            version_idx = cols.index("version")
            rest = rest[col_end:]
        m_val = _PG_VALUES_LEAD_RE.match(rest)
        if not m_val:
            continue
        pos = _skip_ws(rest, m_val.end())
        while pos < len(rest) and rest[pos] == "(":
            tup_end = _scan_balanced(rest, pos, "(", ")")
            if tup_end is None:
                break
            tup_inner = rest[pos + 1 : tup_end - 1]
            elem_spans = _split_top_level_args(tup_inner, 0)
            if version_idx < len(elem_spans):
                e_start, e_end = elem_spans[version_idx]
                elem = tup_inner[e_start:e_end].strip()
                while (
                    elem.startswith("(")
                    and elem.endswith(")")
                    and _scan_balanced(elem, 0, "(", ")") == len(elem)
                ):
                    elem = elem[1:-1].strip()
                m_tok = _STR_EXACT_RE.fullmatch(elem)
                if m_tok:
                    lit_idx = int(m_tok.group(1))
                    if 0 <= lit_idx < len(literals) and literals[lit_idx] == version:
                        return True
            pos = _skip_ws(rest, tup_end)
            if pos < len(rest) and rest[pos] == ",":
                pos = _skip_ws(rest, pos + 1)
            else:
                break
    return False


def _validate_ledger_dict(display_rel: str, data: dict[str, Any], version_num: int) -> list[str]:
    errors: list[str] = []
    unknown = sorted(set(data) - _LEDGER_KEYS)
    if unknown:
        errors.append(f"{display_rel}: unknown ledger key(s): {', '.join(unknown)}")
    weakenings = data.get("weakenings", [])
    if type(weakenings) is not list or any(type(item) is not str for item in weakenings):
        errors.append(f"{display_rel}: weakenings must be a list of strings")
    for key in ("always_triggers", "enable_rls"):
        if key in data:
            if not (type(data[key]) is int and data[key] >= 0):
                errors.append(f"{display_rel}: {key} must be a non-negative integer")
            elif version_num <= FROZEN_THROUGH_VERSION:
                errors.append(
                    f"{display_rel}: {key} is forbidden on frozen versions <= {FROZEN_THROUGH_VERSION:04d}"
                )
    widenings = data.get("widening", [])
    if type(widenings) is not list:
        errors.append(f"{display_rel}: widening must be a list of tables")
    else:
        for idx, tbl in enumerate(widenings, 1):
            if type(tbl) is not dict or set(tbl) != {"vocabulary", "stated_at", "added"}:
                errors.append(f"{display_rel}: [[widening]] #{idx} must contain vocabulary, stated_at, added")
                continue
            if type(tbl["vocabulary"]) is not str or not tbl["vocabulary"]:
                errors.append(f"{display_rel}: [[widening]] #{idx} vocabulary must be a non-empty string")
            if type(tbl["stated_at"]) is not str or not _FOUR_DIGITS_RE.fullmatch(tbl["stated_at"]):
                errors.append(f"{display_rel}: [[widening]] #{idx} stated_at must be 4 digits")
            added = tbl["added"]
            if (
                type(added) is not list
                or not added
                or any(type(w) is not str for w in added)
                or len(set(added)) != len(added)
                or added != sorted(added)
            ):
                errors.append(
                    f"{display_rel}: [[widening]] #{idx} added must be a non-empty sorted list of unique strings"
                )
    return errors


def check_gate_2_migrations_and_ledgers(repo_root: pathlib.Path, guard: WallGuard) -> GateResult:
    mig_dir = "db/migrations"
    st_dir = safe_lstat_rel(repo_root, mig_dir)
    if st_dir is None:
        return GateResult(
            number=2,
            id="migrations_and_ledgers",
            name="Migration Contiguity & Ledger Completeness",
            status="fail",
            ready=False,
            evaluated_in_overall=True,
            summary="db/migrations directory is missing",
            details={
                "sql_count": 0,
                "ledger_count": 0,
                "contiguous": False,
                "frozen_baseline_intact": False,
                "duplicate_versions": [],
                "missing_versions": [],
                "missing_ledgers": [],
                "ledger_errors": ["db/migrations directory is missing"],
                "stray_entries": [],
                "self_record_errors": [],
            },
        )
    if stat.S_ISLNK(st_dir.st_mode) or not stat.S_ISDIR(st_dir.st_mode):
        raise UnsafeFileError("db/migrations is not a real directory")

    entries = safe_listdir(repo_root, mig_dir)
    stray_entries: list[str] = []
    sql_files: list[tuple[int, str, str]] = []  # (num, version_str, stem)
    ledger_files: list[tuple[int, str, str]] = []  # (num, version_str, stem)

    for name in entries:
        rel = f"{mig_dir}/{name}"
        if guard.is_founder_path(rel):
            raise UnsafeFileError("unexpected protected entry in db/migrations")
        st = safe_lstat_rel(repo_root, rel)
        if st is None:
            continue
        if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
            raise UnsafeFileError("non-regular entry in db/migrations")
        if not _MIGRATION_ENTRY_RE.fullmatch(name):
            stray_entries.append(safe_display_path(rel, guard))
            continue
        m_sql = _SQL_NAME_RE.fullmatch(name)
        if m_sql:
            ver = m_sql.group(1)
            sql_files.append((int(ver), ver, name[:-4]))
            continue
        m_led = _LEDGER_NAME_RE.fullmatch(name)
        if m_led:
            ver = m_led.group(1)
            ledger_files.append((int(ver), ver, name[: -len(".ledger.toml")]))

    version_counts = Counter(ver for _, ver, _ in sql_files)
    duplicate_versions = sorted(ver for ver, cnt in version_counts.items() if cnt > 1)
    numbers_present = sorted({num for num, _, _ in sql_files})
    max_num = max(numbers_present) if numbers_present else 0
    expected_seq = list(range(1, max_num + 1)) if max_num > 0 else []
    missing_versions = [f"{n:04d}" for n in sorted(set(expected_seq) - set(numbers_present))]
    contiguous = bool(sql_files) and not duplicate_versions and numbers_present == expected_seq

    self_record_errors: list[str] = []
    frozen_self_record_bad = False
    sql_stems: set[str] = set()
    for num, ver, stem in sql_files:
        sql_stems.add(stem)
        rel = f"{mig_dir}/{stem}.sql"
        display_rel = safe_display_path(rel, guard)
        text = safe_read_text(repo_root, rel)
        if not text:
            self_record_errors.append(f"{display_rel}: empty migration file")
            if num <= FROZEN_THROUGH_VERSION:
                frozen_self_record_bad = True
            continue
        if not _sql_has_migration_self_record(text, ver):
            self_record_errors.append(
                f"{display_rel}: missing active INSERT INTO spine.schema_migrations for '{ver}'"
            )
            if num <= FROZEN_THROUGH_VERSION:
                frozen_self_record_bad = True

    frozen_set = set(range(1, FROZEN_THROUGH_VERSION + 1))
    frozen_baseline_intact = frozen_set.issubset(set(numbers_present)) and not frozen_self_record_bad

    ledger_errors: list[str] = []
    ledger_by_stem: dict[str, str] = {}
    ledger_versions_seen: set[str] = set()
    for num, ver, stem in ledger_files:
        rel = f"{mig_dir}/{stem}.ledger.toml"
        display_rel = safe_display_path(rel, guard)
        if ver in ledger_versions_seen:
            ledger_errors.append(f"{display_rel}: duplicate ledger for version {ver}")
        ledger_versions_seen.add(ver)
        if stem not in sql_stems:
            ledger_errors.append(f"{display_rel}: orphan ledger with no matching .sql file")
        if num in MIGRATION_ZERO_VERSIONS:
            ledger_errors.append(f"{display_rel}: ledger forbidden for migration zero ({ver})")
        text = safe_read_text(repo_root, rel)
        if "'''" in text or '"""' in text:
            ledger_errors.append(f"{display_rel}: multi-line string delimiter forbidden in ledger")
        for line_no, line in enumerate(text.splitlines(), 1):
            stripped_left = line.lstrip()
            if stripped_left and not stripped_left.startswith("#") and "#" in line:
                ledger_errors.append(f"{display_rel}:{line_no}: inline '#' comment after value is forbidden")
        try:
            data = tomllib.loads(text)
        except (ValueError, RecursionError):
            ledger_errors.append(f"{display_rel}: invalid TOML syntax")
            continue
        ledger_errors.extend(_validate_ledger_dict(display_rel, data, num))
        ledger_by_stem[stem] = rel

    missing_ledgers: list[str] = []
    for num, ver, stem in sorted(sql_files):
        if num > FROZEN_THROUGH_VERSION and stem not in ledger_by_stem:
            missing_ledgers.append(ver)

    ready = (
        contiguous
        and frozen_baseline_intact
        and not duplicate_versions
        and not missing_versions
        and not missing_ledgers
        and not ledger_errors
        and not stray_entries
        and not self_record_errors
    )
    if ready:
        summary = (
            f"Contiguous 0001..{max_num:04d} ({len(sql_files)} SQL migrations, "
            f"0001..{FROZEN_THROUGH_VERSION:04d} intact, {len(ledger_files)} valid post-frozen ledger(s))"
        )
    else:
        reasons: list[str] = []
        if not contiguous:
            reasons.append("numbering not contiguous")
        if not frozen_baseline_intact:
            reasons.append(f"frozen baseline 0001..{FROZEN_THROUGH_VERSION:04d} incomplete")
        if duplicate_versions:
            reasons.append(f"duplicate versions: {', '.join(duplicate_versions)}")
        if missing_ledgers:
            reasons.append(f"missing post-frozen ledgers: {', '.join(missing_ledgers)}")
        if ledger_errors:
            reasons.append(f"{len(ledger_errors)} ledger error(s)")
        if stray_entries:
            reasons.append(f"{len(stray_entries)} stray entry/entries")
        if self_record_errors:
            reasons.append(f"{len(self_record_errors)} self-record error(s)")
        summary = "; ".join(reasons)

    return GateResult(
        number=2,
        id="migrations_and_ledgers",
        name="Migration Contiguity & Ledger Completeness",
        status="pass" if ready else "fail",
        ready=ready,
        evaluated_in_overall=True,
        summary=summary,
        details={
            "sql_count": len(sql_files),
            "max_version": f"{max_num:04d}" if max_num else None,
            "frozen_through": f"{FROZEN_THROUGH_VERSION:04d}",
            "ledger_count": len(ledger_files),
            "contiguous": contiguous,
            "frozen_baseline_intact": frozen_baseline_intact,
            "duplicate_versions": duplicate_versions,
            "missing_versions": missing_versions,
            "missing_ledgers": sorted(set(missing_ledgers)),
            "ledger_errors": ledger_errors,
            "stray_entries": stray_entries,
            "self_record_errors": self_record_errors,
        },
    )


# ---------------------------------------------------------------------------
# Gate 3: Wall & Entry-File Integrity
# ---------------------------------------------------------------------------

_CARD_SHA_HEX_RE = re.compile(r"[0-9a-f]{64}\Z")
_CARD_MAX_AST_DEPTH = 64

# Closed-positive AST node allowlist tailored to evals/run_evals.py.
_CARD_ALLOWED_AST_NODES = frozenset({
    ast.Module, ast.Import, ast.ImportFrom, ast.alias,
    ast.FunctionDef, ast.arguments, ast.arg,
    ast.Assign, ast.AnnAssign, ast.AugAssign,
    ast.Return, ast.Raise, ast.Pass, ast.Break, ast.Continue,
    ast.If, ast.For, ast.Try, ast.ExceptHandler, ast.Expr,
    ast.BoolOp, ast.And, ast.Or,
    ast.BinOp, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod, ast.BitOr,
    ast.UnaryOp, ast.Not, ast.UAdd, ast.USub,
    ast.IfExp, ast.Compare, ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE,
    ast.Is, ast.IsNot, ast.In, ast.NotIn,
    ast.Call, ast.keyword, ast.Attribute, ast.Subscript, ast.Slice,
    ast.Name, ast.Load, ast.Store, ast.Constant,
    ast.JoinedStr, ast.FormattedValue,
    ast.Tuple, ast.List, ast.Set, ast.Dict,
    ast.ListComp, ast.comprehension,
})

# Closed-positive import allowlists (exact modules imported by evals/run_evals.py).
_CARD_ALLOWED_IMPORTS = frozenset({
    "hashlib",
    "os",
    "re",
    "shlex",
    "subprocess",
    "sys",
})
_CARD_ALLOWED_FROM_IMPORTS = frozenset({
    ("__future__", "annotations"),
})

# Closed-positive module attribute allowlist (exact attributes used by evals/run_evals.py).
_CARD_ALLOWED_MODULE_ATTRS: dict[str, frozenset[str]] = {
    "hashlib": frozenset({"sha256"}),
    "os": frozenset(),
    "re": frozenset(),
    "shlex": frozenset({"split"}),
    "subprocess": frozenset({"run", "TimeoutExpired"}),
    "sys": frozenset({"exit"}),
}

# Closed-positive non-module value attribute allowlist (no dunders, no .format/.format_map).
_CARD_ALLOWED_VALUE_ATTRS = frozenset({
    "encode",
    "hexdigest",
    "join",
    "read",
    "returncode",
    "split",
    "splitlines",
    "stderr",
    "stdout",
    "strip",
})

# All Python builtins that may never be shadowed or bound in any scope.
_CARD_ALL_BUILTINS = frozenset(dir(builtins)) | frozenset({
    "help",
    "license",
    "credits",
    "copyright",
    "quit",
    "exit",
    "__import__",
    "__build_class__",
})

# Closed-positive builtin names allowed to be loaded by evals/run_evals.py.
_CARD_ALLOWED_BUILTINS = frozenset({
    "bool",
    "bytes",
    "dict",
    "float",
    "frozenset",
    "int",
    "len",
    "list",
    "open",
    "print",
    "set",
    "str",
    "tuple",
    "Exception",
    "FileNotFoundError",
    "IndexError",
    "SystemExit",
    "__name__",
})

# Closed-positive static typing annotation allowlists (no Attribute, no arbitrary names).
_CARD_ALLOWED_ANNOTATION_NAMES = frozenset({
    "Any",
    "None",
    "bool",
    "bytes",
    "dict",
    "float",
    "frozenset",
    "int",
    "list",
    "set",
    "str",
    "tuple",
})
_CARD_ALLOWED_ANNOTATION_CONTAINERS = frozenset({
    "dict",
    "frozenset",
    "list",
    "set",
    "tuple",
})
_CARD_ALLOWED_ANNOTATION_STRS = _CARD_ALLOWED_ANNOTATION_NAMES | frozenset({"callable"})


class _CardShaFormatError(ValueError):
    """Raised when CARD_SHA256 is a single static str literal that is not 64 lowercase hex chars."""


def _is_dunder_ident(ident: str) -> bool:
    return ident.startswith("__") and ident.endswith("__")


def _is_forbidden_card_binding(ident: str, imported_module_names: set[str]) -> bool:
    return (
        _is_dunder_ident(ident)
        or ident in _CARD_ALL_BUILTINS
        or ident in imported_module_names
    )


def _iter_ast_with_parent(tree: ast.AST) -> tuple[list[ast.AST], dict[ast.AST, ast.AST]]:
    """Iteratively walk an AST, building parent links and enforcing a max depth bound."""
    nodes: list[ast.AST] = []
    parent: dict[ast.AST, ast.AST] = {}
    stack: list[tuple[ast.AST, int]] = [(tree, 0)]
    while stack:
        node, depth = stack.pop()
        if depth > _CARD_MAX_AST_DEPTH:
            raise ValueError("AST nesting depth exceeds maximum allowed")
        nodes.append(node)
        for child in ast.iter_child_nodes(node):
            parent[child] = node
            stack.append((child, depth + 1))
    return nodes, parent


def _is_static_str_expr(expr: ast.AST) -> bool:
    stack: list[tuple[ast.AST, int]] = [(expr, 0)]
    while stack:
        cur, depth = stack.pop()
        if depth > _CARD_MAX_AST_DEPTH:
            return False
        if isinstance(cur, ast.Constant):
            if type(cur.value) is not str:
                return False
        elif isinstance(cur, ast.BinOp) and isinstance(cur.op, ast.Add):
            stack.append((cur.left, depth + 1))
            stack.append((cur.right, depth + 1))
        else:
            return False
    return True


def _is_static_card_module_expr(expr: ast.AST) -> bool:
    stack: list[tuple[ast.AST, int]] = [(expr, 0)]
    while stack:
        cur, depth = stack.pop()
        if depth > _CARD_MAX_AST_DEPTH:
            return False
        if isinstance(cur, ast.Constant):
            continue
        if isinstance(cur, (ast.List, ast.Tuple, ast.Set)):
            for elt in cur.elts:
                stack.append((elt, depth + 1))
            continue
        if isinstance(cur, ast.Dict):
            for key, val in zip(cur.keys, cur.values):
                if key is None:
                    return False
                stack.append((key, depth + 1))
                stack.append((val, depth + 1))
            continue
        if isinstance(cur, ast.BinOp):
            if not isinstance(cur.op, ast.Add) or not _is_static_str_expr(cur):
                return False
            continue
        if isinstance(cur, ast.UnaryOp):
            if not (
                isinstance(cur.op, (ast.UAdd, ast.USub))
                and isinstance(cur.operand, ast.Constant)
                and type(cur.operand.value) in (int, float)
            ):
                return False
            continue
        return False
    return True


def _is_static_type_annotation(expr: ast.AST) -> bool:
    stack: list[tuple[ast.AST, int]] = [(expr, 0)]
    while stack:
        cur, depth = stack.pop()
        if depth > _CARD_MAX_AST_DEPTH:
            return False
        if isinstance(cur, ast.Name):
            if not isinstance(cur.ctx, ast.Load) or cur.id not in _CARD_ALLOWED_ANNOTATION_NAMES:
                return False
            continue
        if isinstance(cur, ast.Constant):
            if not (
                cur.value is None
                or (type(cur.value) is str and cur.value in _CARD_ALLOWED_ANNOTATION_STRS)
            ):
                return False
            continue
        if isinstance(cur, ast.Subscript):
            if not (
                isinstance(cur.ctx, ast.Load)
                and isinstance(cur.value, ast.Name)
                and isinstance(cur.value.ctx, ast.Load)
                and cur.value.id in _CARD_ALLOWED_ANNOTATION_CONTAINERS
            ):
                return False
            stack.append((cur.slice, depth + 1))
            continue
        if isinstance(cur, ast.Tuple):
            if not isinstance(cur.ctx, ast.Load):
                return False
            for elt in cur.elts:
                stack.append((elt, depth + 1))
            continue
        if isinstance(cur, ast.BinOp):
            if not isinstance(cur.op, ast.BitOr):
                return False
            stack.append((cur.left, depth + 1))
            stack.append((cur.right, depth + 1))
            continue
        return False
    return True


def _is_main_call_expr(expr: ast.AST) -> bool:
    return (
        isinstance(expr, ast.Call)
        and isinstance(expr.func, ast.Name)
        and expr.func.id == "main"
        and not expr.args
        and not expr.keywords
    )


def _is_trailing_main_guard(stmt: ast.If) -> bool:
    if stmt.orelse or len(stmt.body) != 1:
        return False
    test = stmt.test
    if not (
        isinstance(test, ast.Compare)
        and isinstance(test.left, ast.Name)
        and test.left.id == "__name__"
        and len(test.ops) == 1
        and isinstance(test.ops[0], ast.Eq)
        and len(test.comparators) == 1
        and isinstance(test.comparators[0], ast.Constant)
        and type(test.comparators[0].value) is str
        and test.comparators[0].value == "__main__"
    ):
        return False
    body_stmt = stmt.body[0]
    if isinstance(body_stmt, ast.Expr):
        call = body_stmt.value
        return (
            isinstance(call, ast.Call)
            and isinstance(call.func, ast.Attribute)
            and isinstance(call.func.value, ast.Name)
            and call.func.value.id == "sys"
            and call.func.attr == "exit"
            and len(call.args) == 1
            and not call.keywords
            and _is_main_call_expr(call.args[0])
        )
    if isinstance(body_stmt, ast.Raise) and body_stmt.cause is None:
        exc = body_stmt.exc
        return (
            isinstance(exc, ast.Call)
            and isinstance(exc.func, ast.Name)
            and exc.func.id == "SystemExit"
            and len(exc.args) == 1
            and not exc.keywords
            and _is_main_call_expr(exc.args[0])
        )
    return False


def _collect_card_shallow_bindings(stmts: list[ast.stmt]) -> set[str]:
    """Iteratively collect names bound directly within a single lexical scope."""
    bound: set[str] = set()
    stack: list[ast.AST] = list(stmts)
    while stack:
        node = stack.pop()
        if isinstance(node, ast.FunctionDef):
            bound.add(node.name)
            continue
        if isinstance(node, ast.ListComp):
            continue
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                bound.add(alias.asname or alias.name.split(".", 1)[0])
            continue
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            bound.add(node.id)
        elif isinstance(node, ast.ExceptHandler) and node.name is not None:
            bound.add(node.name)
        for child in ast.iter_child_nodes(node):
            stack.append(child)
    return bound


def _collect_store_names_iter(target: ast.AST) -> set[str]:
    names: set[str] = set()
    stack: list[ast.AST] = [target]
    while stack:
        cur = stack.pop()
        if isinstance(cur, ast.Name) and isinstance(cur.ctx, ast.Store):
            names.add(cur.id)
        for child in ast.iter_child_nodes(cur):
            stack.append(child)
    return names


def _is_simple_card_target(target: ast.AST) -> bool:
    """Allow only Name or Tuple/List of Name store targets (no Subscript/Attribute mutation)."""
    stack: list[tuple[ast.AST, int]] = [(target, 0)]
    while stack:
        cur, depth = stack.pop()
        if depth > _CARD_MAX_AST_DEPTH:
            return False
        if isinstance(cur, ast.Name):
            if not isinstance(cur.ctx, ast.Store):
                return False
            continue
        if isinstance(cur, (ast.Tuple, ast.List)):
            if not isinstance(cur.ctx, ast.Store):
                return False
            for elt in cur.elts:
                stack.append((elt, depth + 1))
            continue
        return False
    return True


def _validate_card_scopes(tree: ast.Module) -> None:
    """Iteratively validate every loaded Name resolves locally or to an approved builtin."""
    module_bound = frozenset(_collect_card_shallow_bindings(tree.body))
    stack: list[tuple[ast.AST, frozenset[str]]] = [
        (stmt, module_bound) for stmt in tree.body
    ]
    while stack:
        node, env = stack.pop()
        if isinstance(node, ast.FunctionDef):
            for default in node.args.defaults:
                stack.append((default, env))
            for kw_default in node.args.kw_defaults:
                if kw_default is not None:
                    stack.append((kw_default, env))
            params = {
                arg.arg
                for arg in (
                    *node.args.posonlyargs,
                    *node.args.args,
                    *node.args.kwonlyargs,
                )
            }
            if node.args.vararg is not None:
                params.add(node.args.vararg.arg)
            if node.args.kwarg is not None:
                params.add(node.args.kwarg.arg)
            local_bound = _collect_card_shallow_bindings(node.body)
            inner_env = env | params | local_bound
            for stmt in node.body:
                stack.append((stmt, inner_env))
            continue
        if isinstance(node, ast.AnnAssign):
            stack.append((node.target, env))
            if node.value is not None:
                stack.append((node.value, env))
            continue
        if isinstance(node, ast.ListComp):
            cur = set(env)
            for idx, gen in enumerate(node.generators):
                if gen.is_async:
                    raise ValueError("async comprehension is disallowed")
                prev_env = env if idx == 0 else frozenset(cur)
                stack.append((gen.iter, prev_env))
                stack.append((gen.target, prev_env))
                cur.update(_collect_store_names_iter(gen.target))
                cur_snap = frozenset(cur)
                for cond in gen.ifs:
                    stack.append((cond, cur_snap))
            stack.append((node.elt, frozenset(cur)))
            continue
        if isinstance(node, ast.Name):
            if isinstance(node.ctx, ast.Load):
                if node.id not in env and node.id not in _CARD_ALLOWED_BUILTINS:
                    raise ValueError(f"disallowed or unbound name: {node.id}")
            continue
        for child in ast.iter_child_nodes(node):
            stack.append((child, env))


def _extract_card_sha_from_source(src_bytes: bytes) -> str:
    """Closed-positive static AST extractor for evals/run_evals.py CARD_SHA256."""
    tree = ast.parse(src_bytes)

    # 0. Closed-positive AST node allowlist + parent map + max depth enforcement.
    nodes, parent = _iter_ast_with_parent(tree)
    for node in nodes:
        if type(node) not in _CARD_ALLOWED_AST_NODES:
            raise ValueError(f"disallowed AST node: {type(node).__name__}")
        if isinstance(node, ast.keyword) and node.arg is None:
            raise ValueError("keyword unpacking is disallowed")
        if isinstance(node, ast.Dict) and any(k is None for k in node.keys):
            raise ValueError("dict unpacking is disallowed")
        if isinstance(node, ast.AnnAssign) and not _is_static_type_annotation(node.annotation):
            raise ValueError("disallowed type annotation")
        if isinstance(node, ast.Subscript) and not isinstance(node.ctx, ast.Load):
            raise ValueError("subscript mutation is disallowed")
        if isinstance(node, ast.Assign):
            if not node.targets or not all(_is_simple_card_target(t) for t in node.targets):
                raise ValueError("disallowed assignment target")
        elif isinstance(node, (ast.AnnAssign, ast.AugAssign, ast.For, ast.comprehension)):
            if not _is_simple_card_target(node.target):
                raise ValueError("disallowed binding target")

    # 1. Closed-positive full-file import allowlist (imports must be top-level and unaliased).
    imported_module_names: set[str] = set()
    for node in nodes:
        if isinstance(node, ast.Import):
            if parent.get(node) is not tree:
                raise ValueError("non-top-level import is disallowed")
            for alias in node.names:
                if alias.name not in _CARD_ALLOWED_IMPORTS or alias.asname is not None:
                    raise ValueError(f"disallowed import: {alias.name}")
                imported_module_names.add(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if parent.get(node) is not tree:
                raise ValueError("non-top-level from-import is disallowed")
            if node.level != 0 or not node.module:
                raise ValueError("relative import is disallowed")
            for alias in node.names:
                if (
                    (node.module, alias.name) not in _CARD_ALLOWED_FROM_IMPORTS
                    or alias.asname is not None
                ):
                    raise ValueError(f"disallowed from-import: {node.module}.{alias.name}")

    # 2. Closed-positive top-level statement allowlist.
    card_values: list[str] = []
    last_idx = len(tree.body) - 1
    for idx, stmt in enumerate(tree.body):
        if isinstance(stmt, ast.Expr):
            if (
                idx == 0
                and isinstance(stmt.value, ast.Constant)
                and type(stmt.value.value) is str
            ):
                continue
            raise ValueError("disallowed top-level expression statement")
        if isinstance(stmt, (ast.Import, ast.ImportFrom)):
            continue
        if isinstance(stmt, ast.Assign):
            if not stmt.targets or not all(isinstance(t, ast.Name) for t in stmt.targets):
                raise ValueError("top-level assignment must target simple names")
            if not _is_static_card_module_expr(stmt.value):
                raise ValueError("top-level assignment value must be static")
            target_names = [t.id for t in stmt.targets if isinstance(t, ast.Name)]
            if "CARD_SHA256" in target_names:
                if len(stmt.targets) != 1:
                    raise ValueError("chained assignment to CARD_SHA256 is disallowed")
                if not (isinstance(stmt.value, ast.Constant) and type(stmt.value.value) is str):
                    raise ValueError("CARD_SHA256 must be a string literal")
                card_values.append(stmt.value.value)
            continue
        if isinstance(stmt, ast.AnnAssign):
            if not isinstance(stmt.target, ast.Name):
                raise ValueError("top-level annotated assignment must target a simple name")
            if not _is_static_type_annotation(stmt.annotation):
                raise ValueError("top-level type annotation must be static")
            if stmt.value is not None and not _is_static_card_module_expr(stmt.value):
                raise ValueError("top-level annotated assignment value must be static")
            if stmt.target.id == "CARD_SHA256":
                if stmt.value is None:
                    raise ValueError("CARD_SHA256 annotation without value is disallowed")
                if not (isinstance(stmt.value, ast.Constant) and type(stmt.value.value) is str):
                    raise ValueError("CARD_SHA256 must be a string literal")
                card_values.append(stmt.value.value)
            continue
        if isinstance(stmt, ast.FunctionDef):
            if stmt.decorator_list:
                raise ValueError("decorated top-level function is disallowed")
            if getattr(stmt, "type_params", ()):
                raise ValueError("generic top-level function is disallowed")
            if stmt.name == "CARD_SHA256":
                raise ValueError("function named CARD_SHA256 is disallowed")
            for default in stmt.args.defaults:
                if not _is_static_card_module_expr(default):
                    raise ValueError("function default must be static")
            for kw_default in stmt.args.kw_defaults:
                if kw_default is not None and not _is_static_card_module_expr(kw_default):
                    raise ValueError("function keyword default must be static")
            all_args = [
                *stmt.args.posonlyargs,
                *stmt.args.args,
                *stmt.args.kwonlyargs,
            ]
            if stmt.args.vararg is not None:
                all_args.append(stmt.args.vararg)
            if stmt.args.kwarg is not None:
                all_args.append(stmt.args.kwarg)
            for arg in all_args:
                if arg.annotation is not None and not _is_static_type_annotation(arg.annotation):
                    raise ValueError("function parameter annotation must be static")
            if stmt.returns is not None and not _is_static_type_annotation(stmt.returns):
                raise ValueError("function return annotation must be static")
            continue
        if isinstance(stmt, ast.If) and idx == last_idx and _is_trailing_main_guard(stmt):
            continue
        raise ValueError("disallowed top-level statement in evals/run_evals.py")

    # 3. Full-file closed-positive binding, dunder, module-access, and attribute checks.
    for node in nodes:
        if isinstance(node, ast.FunctionDef):
            if parent.get(node) is not tree:
                raise ValueError("nested function definition is disallowed")
            if node.decorator_list or getattr(node, "type_params", ()):
                raise ValueError("decorated or generic function is disallowed")
            if _is_forbidden_card_binding(node.name, imported_module_names):
                raise ValueError(f"disallowed function name: {node.name}")
        elif isinstance(node, ast.arg):
            if _is_forbidden_card_binding(node.arg, imported_module_names):
                raise ValueError(f"disallowed parameter name: {node.arg}")
        elif isinstance(node, ast.ExceptHandler):
            if node.name is not None and _is_forbidden_card_binding(
                node.name, imported_module_names
            ):
                raise ValueError(f"disallowed exception binding name: {node.name}")
        elif isinstance(node, ast.Name):
            if not isinstance(node.ctx, ast.Load):
                if _is_forbidden_card_binding(node.id, imported_module_names):
                    raise ValueError(f"shadowing or binding {node.id} is disallowed")
            else:
                if _is_dunder_ident(node.id) and node.id != "__name__":
                    raise ValueError(f"disallowed dunder access: {node.id}")
                if node.id in imported_module_names:
                    par = parent.get(node)
                    if not (
                        isinstance(par, ast.Attribute)
                        and par.value is node
                        and isinstance(par.ctx, ast.Load)
                        and par.attr in _CARD_ALLOWED_MODULE_ATTRS[node.id]
                    ):
                        raise ValueError(f"disallowed access to imported module {node.id}")
        elif isinstance(node, ast.Attribute):
            if not isinstance(node.ctx, ast.Load):
                raise ValueError(f"attribute mutation is disallowed: .{node.attr}")
            if _is_dunder_ident(node.attr):
                raise ValueError(f"dunder attribute access is disallowed: .{node.attr}")
            if isinstance(node.value, ast.Name) and node.value.id in imported_module_names:
                if node.attr not in _CARD_ALLOWED_MODULE_ATTRS[node.value.id]:
                    raise ValueError(f"disallowed module attribute: {node.value.id}.{node.attr}")
            elif node.attr not in _CARD_ALLOWED_VALUE_ATTRS:
                raise ValueError(f"disallowed attribute access: .{node.attr}")

    # 4. Full-file lexical scope resolution against closed-positive builtins.
    _validate_card_scopes(tree)

    if len(card_values) != 1:
        raise ValueError("expected exactly one module-level CARD_SHA256 binding")
    val = card_values[0]
    if not _CARD_SHA_HEX_RE.fullmatch(val):
        raise _CardShaFormatError("CARD_SHA256 must be a static 64-hex string literal")
    return val


def _extract_card_sha_static(repo_root: pathlib.Path) -> tuple[str | None, str | None]:
    """Require a single unique static 64-hex CARD_SHA256 binding via closed-positive AST scan."""
    try:
        src_bytes = safe_read_bytes(repo_root, "evals/run_evals.py")
    except FileNotFoundError:
        return None, "evals/run_evals.py is missing (CARD_SHA256 pin unverifiable)"
    try:
        val = _extract_card_sha_from_source(src_bytes)
    except SyntaxError:
        return None, "evals/run_evals.py has invalid Python syntax"
    except _CardShaFormatError:
        return None, "evals/run_evals.py CARD_SHA256 must be a static 64-hex string literal"
    except (ValueError, RecursionError, MemoryError):
        return None, "evals/run_evals.py must carry one unique static CARD_SHA256 string literal"
    return val, None


def check_gate_3_wall_and_entry_integrity(
    repo_root: pathlib.Path,
    canonical_map: dict[str, Any],
) -> GateResult:
    file_bytes: dict[str, bytes | None] = {}
    line_counts: dict[str, int | None] = {}
    missing_files: list[str] = []
    cap_violations: dict[str, str] = {}

    for rel, cap in LINE_CAPS.items():
        try:
            data = safe_read_bytes(repo_root, rel)
        except FileNotFoundError:
            file_bytes[rel] = None
            line_counts[rel] = None
            missing_files.append(rel)
            continue
        file_bytes[rel] = data
        count = len(data.splitlines())
        line_counts[rel] = count
        if count == 0 or count > cap:
            cap_violations[rel] = f"{count}/{cap}"

    agents_bytes = file_bytes.get("AGENTS.md")
    claude_bytes = file_bytes.get("CLAUDE.md")
    entry_files_byte_equal = (
        agents_bytes is not None
        and claude_bytes is not None
        and agents_bytes == claude_bytes
    )

    eng_bytes = file_bytes.get("3_Engineering.md")
    card_markers_present = False
    card_hash_ok = False
    card_error: str | None = None
    if eng_bytes is not None:
        eng_text = eng_bytes.decode("utf-8", errors="replace")
        cb, ce = "<!-- CARD:BEGIN -->", "<!-- CARD:END -->"
        if cb in eng_text and ce in eng_text:
            after = eng_text.split(cb, 1)[1]
            if ce in after:
                card_block = after.split(ce, 1)[0]
                card_markers_present = any(not ch.isspace() for ch in card_block)
                pinned_sha, pin_err = _extract_card_sha_static(repo_root)
                if pin_err is not None:
                    card_error = pin_err
                    card_hash_ok = False
                else:
                    actual_sha = hashlib.sha256(card_block.encode("utf-8")).hexdigest()
                    card_hash_ok = actual_sha == pinned_sha
                    if not card_hash_ok:
                        card_error = "3_Engineering.md Card block hash does not match evals/run_evals.py pin"
            else:
                card_error = "3_Engineering.md CARD:END appears before CARD:BEGIN"
        else:
            card_error = "3_Engineering.md missing CARD markers"
    else:
        card_error = "3_Engineering.md is missing"

    # Parse target road/path_map.toml safely without ever emitting WALL-FOUNDER globs.
    target_map: dict[str, Any] | None = None
    path_map_valid = False
    path_map_error: str | None = None
    class_counts: dict[str, int] = {}
    missing_wall_classes: list[str] = list(REQUIRED_WALL_CLASSES)
    misclassified_critical_paths: list[str] = []
    retired_wall_rule_count = 0
    canonical_founder_rules_intact = False
    trust_widening: bool | None = None
    codeowners_matches: bool | None = None

    canonical_founder_globs = {
        r["glob"]
        for r in canonical_map["rules"]
        if r["class"] == "WALL-FOUNDER" and not r["retired"]
    }

    try:
        pm_bytes = safe_read_bytes(repo_root, "road/path_map.toml")
    except FileNotFoundError:
        path_map_error = "road/path_map.toml is missing"
    else:
        try:
            target_map = _parse_path_map_bytes(pm_bytes)
        except (ValueError, TypeError, UnicodeError, RecursionError):
            path_map_error = "road/path_map.toml failed schema or TOML validation"
        else:
            path_map_valid = True
            counts = Counter(r["class"] for r in target_map["rules"])
            class_counts = dict(sorted(counts.items()))
            missing_wall_classes = [c for c in REQUIRED_WALL_CLASSES if counts.get(c, 0) == 0]
            retired_wall_rule_count = sum(
                1 for r in target_map["rules"]
                if r["retired"] and r["class"] in REQUIRED_WALL_CLASSES
            )
            target_rules = target_map["rules"]
            # Structurally require ALL canonical non-retired WALL-FOUNDER rules to strictly
            # precede EVERY non-WALL-FOUNDER (or retired) rule so no narrow rule can ever shadow
            # a subset of any WALL-FOUNDER glob — and also keep concrete classification probes.
            first_non_founder_idx = next(
                (
                    idx
                    for idx, r in enumerate(target_rules)
                    if r["class"] != "WALL-FOUNDER" or r["retired"]
                ),
                len(target_rules),
            )
            leading_founder_globs = {
                r["glob"]
                for r in target_rules[:first_non_founder_idx]
                if r["class"] == "WALL-FOUNDER" and not r["retired"]
            }
            founder_samples_ok = bool(canonical_founder_globs) and canonical_founder_globs.issubset(
                leading_founder_globs
            )
            if founder_samples_ok:
                for glob_pat in canonical_founder_globs:
                    s1 = (
                        glob_pat.replace("**/", "a/")
                        .replace("**", "x")
                        .replace("*", "x")
                        .replace("?", "x")
                    )
                    probe_samples = [s1, s1.upper()]
                    if "**/" in glob_pat:
                        s0 = (
                            glob_pat.replace("**/", "")
                            .replace("**", "x")
                            .replace("*", "x")
                            .replace("?", "x")
                        )
                        probe_samples.extend([s0, s0.upper()])
                    if glob_pat.endswith("/**"):
                        probe_samples.extend([f"{s1}/y", f"{s1}/y".upper()])
                    for sample in probe_samples:
                        first_cls = next(
                            (r["class"] for r in target_map["rules"] if r["re"].fullmatch(sample)),
                            "UNKNOWN",
                        )
                        if (
                            first_cls != "WALL-FOUNDER"
                            or tier.classify(sample, target_map)[0] != "WALL-FOUNDER"
                        ):
                            founder_samples_ok = False
                            break
                    if not founder_samples_ok:
                        break
            canonical_founder_rules_intact = founder_samples_ok
            for crit_path, want_class in CRITICAL_PATH_CLASSES:
                got_class = tier.classify(crit_path, target_map)[0]
                if got_class != want_class:
                    misclassified_critical_paths.append(
                        f"{crit_path}: got {got_class}, expected {want_class}"
                    )
            trust_widening = bool(target_map["trust"]["widening"])
            try:
                co_bytes = safe_read_bytes(repo_root, ".github/CODEOWNERS")
            except FileNotFoundError:
                codeowners_matches = False
            else:
                try:
                    expected_co = codeowners.render(target_map).encode("utf-8")
                    codeowners_matches = co_bytes == expected_co
                except ValueError:
                    codeowners_matches = False

    ready = (
        not missing_files
        and entry_files_byte_equal
        and not cap_violations
        and card_markers_present
        and card_hash_ok is True
        and path_map_valid
        and not missing_wall_classes
        and canonical_founder_rules_intact is True
        and not misclassified_critical_paths
        and retired_wall_rule_count == 0
        and trust_widening is False
        and codeowners_matches is True
    )

    if ready:
        summary = (
            "AGENTS.md == CLAUDE.md byte-equal, all line caps respected, Card pin verified, "
            f"road/path_map.toml valid ({len(class_counts)} classes, all required wall/floor classes "
            "and critical paths enforced, trust widening off), .github/CODEOWNERS matches generator"
        )
    else:
        reasons: list[str] = []
        if missing_files:
            reasons.append(f"missing: {', '.join(missing_files)}")
        if not entry_files_byte_equal:
            reasons.append("AGENTS.md and CLAUDE.md are not byte-equal")
        if cap_violations:
            reasons.append(
                "line caps violated: "
                + ", ".join(f"{k} ({v})" for k, v in sorted(cap_violations.items()))
            )
        if not card_markers_present or not card_hash_ok:
            reasons.append(card_error or "Card verification failed")
        if not path_map_valid:
            reasons.append(path_map_error or "road/path_map.toml invalid")
        if missing_wall_classes:
            reasons.append(f"missing required wall classes: {', '.join(missing_wall_classes)}")
        if path_map_valid and not canonical_founder_rules_intact:
            reasons.append("road/path_map.toml is missing required WALL-FOUNDER protections")
        if misclassified_critical_paths:
            reasons.append(f"{len(misclassified_critical_paths)} critical path(s) misclassified")
        if retired_wall_rule_count > 0:
            reasons.append(f"{retired_wall_rule_count} required wall/floor rule(s) marked retired")
        if trust_widening is True:
            reasons.append("[trust] widening must remain false until sweeper/stop/re-judge exist")
        if codeowners_matches is False:
            reasons.append(".github/CODEOWNERS missing or out of sync with road/path_map.toml")
        summary = "; ".join(reasons)

    return GateResult(
        number=3,
        id="wall_and_entry_integrity",
        name="Wall & Entry-File Integrity",
        status="pass" if ready else "fail",
        ready=ready,
        evaluated_in_overall=True,
        summary=summary,
        details={
            "entry_files_byte_equal": entry_files_byte_equal,
            "line_counts": line_counts,
            "line_caps": LINE_CAPS,
            "missing_files": missing_files,
            "cap_violations": cap_violations,
            "card_markers_present": card_markers_present,
            "card_hash_ok": card_hash_ok,
            "card_error": card_error,
            "path_map_valid": path_map_valid,
            "path_map_error": path_map_error,
            "class_counts": class_counts,
            "missing_wall_classes": missing_wall_classes,
            "canonical_founder_rules_intact": canonical_founder_rules_intact,
            "misclassified_critical_paths": misclassified_critical_paths,
            "retired_wall_rule_count": retired_wall_rule_count,
            "trust_widening": trust_widening,
            "codeowners_matches": codeowners_matches,
        },
    )


# ---------------------------------------------------------------------------
# Gate 4: Fictional-Only Posture & Zero Live-Data Leaks
# ---------------------------------------------------------------------------

_HCL_HEREDOC_START_RE = re.compile(
    r"<<(-)?((?:[^\W\d]|_)(?:\w|-)*)[ \t]*(?:\r?\n|\Z)"
)


def _lex_hcl_strip_comments_strings_heredocs(
    text: str,
) -> tuple[str, dict[str, str], set[str], bool]:
    """Strip HCL2 comments (`#`, `//`, `/* */`), heredocs, and string literal interiors.

    Supports full HCL2 heredoc identifiers (including hyphens like `<<END-DOC` / `<<-END-DOC`)
    and mutually recursive `${...}` / `%{...}` template interpolations inside both double-quoted
    strings and heredocs (including nested heredocs, quoted strings, and comments inside
    interpolations). Returns `(stripped_hcl, string_map, interp_tokens, has_lex_error)`.
    """
    out: list[str] = []
    string_map: dict[str, str] = {}
    interp_tokens: set[str] = set()
    heredoc_count = 0
    has_lex_error = False
    i = 0
    n = len(text)

    def _consume_hcl_interpolation(start_after_brace: int) -> int:
        """Consume HCL2 `${ ... }` or `%{ ... }` expression body starting right after `{`."""
        nonlocal has_lex_error
        depth = 1
        j = start_after_brace
        while j < n and depth > 0:
            ic = text[j]
            inxt = text[j + 1] if j + 1 < n else ""
            if ic == '"':
                j, _inner_val, _inner_interp = _consume_hcl_string(j)
                continue
            if ic == "<" and inxt == "<":
                m_hd = _HCL_HEREDOC_START_RE.match(text, j)
                if m_hd:
                    j, _hd_interp = _consume_hcl_heredoc(m_hd)
                    continue
            if ic == "/" and inxt == "*":
                j += 2
                closed_c = False
                while j < n:
                    if text[j] == "*" and j + 1 < n and text[j + 1] == "/":
                        j += 2
                        closed_c = True
                        break
                    j += 1
                if not closed_c:
                    has_lex_error = True
                continue
            if ic == "#" or (ic == "/" and inxt == "/"):
                while j < n and text[j] != "\n":
                    j += 1
                continue
            if ic == "{":
                depth += 1
            elif ic == "}":
                depth -= 1
            j += 1
        if depth != 0:
            has_lex_error = True
        return j

    def _consume_hcl_heredoc(m_hd: re.Match[str]) -> tuple[int, bool]:
        """Consume HCL2 `<<MARKER` / `<<-MARKER` heredoc body with `${...}` / `%{...}` tracking."""
        nonlocal has_lex_error
        indented = m_hd.group(1) == "-"
        marker = m_hd.group(2)
        j = m_hd.end()
        has_interp = False
        closed = False
        at_line_start = True
        while j < n:
            if at_line_start:
                nl = text.find("\n", j)
                line_end = n if nl < 0 else nl
                line_txt = text[j:line_end].rstrip("\r")
                candidate = line_txt.lstrip(" \t") if indented else line_txt
                if candidate == marker:
                    j = n if nl < 0 else nl + 1
                    closed = True
                    break
                at_line_start = False
            c = text[j]
            nxt_c = text[j + 1] if j + 1 < n else ""
            if c == "\n":
                at_line_start = True
                j += 1
                continue
            if c in ("$", "%") and nxt_c == c and j + 2 < n and text[j + 2] == "{":
                j += 3
                continue
            if c in ("$", "%") and nxt_c == "{":
                has_interp = True
                j = _consume_hcl_interpolation(j + 2)
                continue
            j += 1
        if not closed:
            has_lex_error = True
        return j, has_interp

    def _consume_hcl_string(start: int) -> tuple[int, str, bool]:
        """Consume HCL2 double-quoted string starting at `start` (pointing at `"`)."""
        nonlocal has_lex_error
        j = start + 1
        buf: list[str] = []
        has_interp = False
        closed = False
        while j < n:
            c = text[j]
            nxt_c = text[j + 1] if j + 1 < n else ""
            if c == "\\" and j + 1 < n:
                esc = nxt_c
                if esc == "n":
                    buf.append("\n")
                    j += 2
                elif esc == "r":
                    buf.append("\r")
                    j += 2
                elif esc == "t":
                    buf.append("\t")
                    j += 2
                elif esc in ('"', "\\"):
                    buf.append(esc)
                    j += 2
                elif esc == "u":
                    hex_digits = text[j + 2 : j + 6]
                    if len(hex_digits) == 4 and all(h in "0123456789abcdefABCDEF" for h in hex_digits):
                        cp = int(hex_digits, 16)
                        if 0xD800 <= cp <= 0xDFFF:
                            has_lex_error = True
                        else:
                            buf.append(chr(cp))
                        j += 6
                    else:
                        has_lex_error = True
                        j += 2
                elif esc == "U":
                    hex_digits = text[j + 2 : j + 10]
                    if len(hex_digits) == 8 and all(h in "0123456789abcdefABCDEF" for h in hex_digits):
                        cp = int(hex_digits, 16)
                        if cp > 0x10FFFF or (0xD800 <= cp <= 0xDFFF):
                            has_lex_error = True
                        else:
                            buf.append(chr(cp))
                        j += 10
                    else:
                        has_lex_error = True
                        j += 2
                else:
                    has_lex_error = True
                    buf.append(esc)
                    j += 2
                continue
            if c == "\n":
                # Raw newline outside `${...}` / `%{...}` is invalid in HCL2 quoted strings.
                has_lex_error = True
                break
            # Escaped interpolation markers `$${` or `%%{`
            if (
                c in ("$", "%")
                and nxt_c == c
                and j + 2 < n
                and text[j + 2] == "{"
            ):
                buf.append(text[j : j + 3])
                j += 3
                continue
            # Active HCL2 template interpolation `${ ... }` or directive `%{ ... }`
            if c in ("$", "%") and nxt_c == "{":
                has_interp = True
                j = _consume_hcl_interpolation(j + 2)
                continue
            if c == '"':
                j += 1
                closed = True
                break
            buf.append(c)
            j += 1
        if not closed:
            has_lex_error = True
        return j, "".join(buf), has_interp

    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""

        # Heredoc `<<MARKER ... MARKER` or `<<-MARKER ... MARKER` (supports hyphens e.g. `<<END-DOC`)
        if ch == "<" and nxt == "<":
            m_hd = _HCL_HEREDOC_START_RE.match(text, i)
            if m_hd:
                j, hd_interp = _consume_hcl_heredoc(m_hd)
                tok = f"__HCL_HEREDOC_{heredoc_count}__"
                heredoc_count += 1
                if hd_interp:
                    interp_tokens.add(tok)
                out.append(f" {tok} \n")
                i = j
                continue

        # Double-quoted HCL string literal `"..."` (with `${...}` / `%{...}` support)
        if ch == '"':
            j, val, has_interp = _consume_hcl_string(i)
            tok = f"__HCL_STR_{len(string_map)}__"
            string_map[tok] = val
            if has_interp:
                interp_tokens.add(tok)
            out.append(f'"{tok}"')
            i = j
            continue

        # Line comments `#` or `//`
        if ch == "#" or (ch == "/" and nxt == "/"):
            j = i + (1 if ch == "#" else 2)
            while j < n and text[j] != "\n":
                j += 1
            out.append(" ")
            i = j
            continue

        # Block comment `/* ... */` -> collapse to a single space (never split an expression line!)
        if ch == "/" and nxt == "*":
            j = i + 2
            closed_c = False
            while j < n:
                if text[j] == "*" and j + 1 < n and text[j + 1] == "/":
                    j += 2
                    closed_c = True
                    break
                j += 1
            if not closed_c:
                has_lex_error = True
            out.append(" ")
            i = j
            continue

        out.append(ch)
        i += 1
    return "".join(out), string_map, interp_tokens, has_lex_error


_HCL_VAR_HEADER_RE = re.compile(
    r'\bvariable\s+(?:"(__HCL_STR_\d+__)"|([A-Za-z_][A-Za-z0-9_-]*))\s*\{'
)
_HCL_STR_OR_HEREDOC_TOK_RE = re.compile(r'(__HCL_(?:STR|HEREDOC)_\d+__)')
_HCL_VALIDATION_BODY_RE = re.compile(
    r"\A\s*(?:"
    r"condition\s*=\s*var\.gate_a_go\s*!=\s*var\.gate_a_go"
    r"\s+error_message\s*=\s*(?:\"__HCL_STR_\d+__\"|__HCL_HEREDOC_\d+__)"
    r"|"
    r"error_message\s*=\s*(?:\"__HCL_STR_\d+__\"|__HCL_HEREDOC_\d+__)"
    r"\s+condition\s*=\s*var\.gate_a_go\s*!=\s*var\.gate_a_go"
    r")\s*\Z",
    re.DOTALL,
)


def _hcl_declares_gate_a_go(hcl: str, string_map: dict[str, str]) -> list[str]:
    """Return bodies of every `variable "gate_a_go"` or unquoted `variable gate_a_go` block."""
    bodies: list[str] = []
    for m_var in _HCL_VAR_HEADER_RE.finditer(hcl):
        label = string_map.get(m_var.group(1)) if m_var.group(1) else m_var.group(2)
        if label != "gate_a_go":
            continue
        brace_start = m_var.end() - 1
        brace_end = _scan_balanced(hcl, brace_start, "{", "}")
        if brace_end is None:
            return ["<unbalanced>"]
        bodies.append(hcl[brace_start + 1 : brace_end - 1])
    return bodies


def _check_infra_gate_a_closed(repo_root: pathlib.Path) -> bool | None:
    """Verify infra/ Gate A structural guard across ALL infra/*.tf, *.tf.json, *.tofu, *.tofu.json files.

    Returns:
      None  if infra/ directory does not exist in target repo
      True  if infra/gate.tf defines the sole `variable "gate_a_go"` with NO `default`,
            NO template interpolation (`${`/`%{`) in its strings/heredocs, an intact
            `validation { condition = var.gate_a_go != var.gate_a_go; error_message = ... }`
            block, and NO Terraform/OpenTofu overrides or duplicate declarations
      False otherwise
    """
    st_infra = safe_lstat_rel(repo_root, "infra")
    if st_infra is None:
        return None
    if stat.S_ISLNK(st_infra.st_mode) or not stat.S_ISDIR(st_infra.st_mode):
        raise UnsafeFileError("infra is not a real directory")

    entries = safe_listdir(repo_root, "infra")
    has_gate_tf = False
    for name in entries:
        low = name.lower()
        rel = f"infra/{name}"
        if not low.endswith((".tf", ".tf.json", ".tofu", ".tofu.json")):
            continue
        st_ent = safe_lstat_rel(repo_root, rel)
        if st_ent is None:
            continue
        if stat.S_ISLNK(st_ent.st_mode) or not stat.S_ISREG(st_ent.st_mode):
            raise UnsafeFileError(f"infra/{name} is not a regular file")
        # Any Terraform/OpenTofu override file (including gate.tofu overriding gate.tf) fails closed.
        if (
            low in ("override.tf", "override.tf.json", "override.tofu", "override.tofu.json", "gate.tofu")
            or low.endswith(("_override.tf", "_override.tf.json", "_override.tofu", "_override.tofu.json"))
        ):
            return False
        if low.endswith((".tf.json", ".tofu.json")):
            try:
                parsed = json.loads(safe_read_text(repo_root, rel))
            except (ValueError, ReadinessError):
                return False
            if isinstance(parsed, dict):
                var_section = parsed.get("variable")
                if isinstance(var_section, dict) and "gate_a_go" in var_section:
                    return False
                if isinstance(var_section, list) and any(
                    isinstance(item, dict) and "gate_a_go" in item for item in var_section
                ):
                    return False
            continue
        if low == "gate.tf":
            has_gate_tf = True
            continue
        # Any other *.tf / *.tofu file declaring variable "gate_a_go" (quoted or unquoted) fails closed.
        other_hcl, other_strings, _other_interp, other_err = _lex_hcl_strip_comments_strings_heredocs(
            safe_read_text(repo_root, rel)
        )
        if other_err or _hcl_declares_gate_a_go(other_hcl, other_strings):
            return False

    if not has_gate_tf:
        return False

    raw_tf = safe_read_text(repo_root, "infra/gate.tf")
    hcl, string_map, interp_tokens, lex_err = _lex_hcl_strip_comments_strings_heredocs(raw_tf)
    if lex_err:
        return False
    gate_var_bodies = _hcl_declares_gate_a_go(hcl, string_map)
    if len(gate_var_bodies) != 1 or gate_var_bodies[0] == "<unbalanced>":
        return False
    var_body = gate_var_bodies[0]

    # Fail closed if any string or heredoc inside variable "gate_a_go" uses `${...}` or `%{...}` interpolation.
    if any(m_tok.group(1) in interp_tokens for m_tok in _HCL_STR_OR_HEREDOC_TOK_RE.finditer(var_body)):
        return False

    # Must NOT have an active `default = ...` attribute.
    if re.search(r"\bdefault\s*=", var_body):
        return False

    # Validate the ENTIRE `validation { ... }` body (immune to multiline `/*\n*/ || true`).
    for m_val in re.finditer(r"\bvalidation\s*\{", var_body):
        v_start = m_val.end() - 1
        v_end = _scan_balanced(var_body, v_start, "{", "}")
        if v_end is None:
            continue
        val_body = var_body[v_start + 1 : v_end - 1]
        if _HCL_VALIDATION_BODY_RE.fullmatch(val_body):
            return True
    return False


def _is_exempt_email_hit(rel: str, hit: bytes) -> bool:
    digest = hashlib.sha256(hit).hexdigest()
    for prefix, allowed_digests in _EXEMPT_COMMIT_TRAILER_SHA256.items():
        if rel.startswith(prefix) and digest in allowed_digests:
            return True
    return False


def _is_exempt_phone_hit(rel: str, hit: bytes) -> bool:
    digest = hashlib.sha256(hit).hexdigest()
    return (rel, digest) in _EXEMPT_VERBATIM_PHONE_SHA256


def _validate_git_config_worktree(repo_root: pathlib.Path, git_dir: pathlib.Path) -> None:
    """Refuse symlink/non-regular .git/config and any core.worktree resolving outside repo_root."""
    cfg_rel = git_dir.relative_to(repo_root).as_posix() + "/config"
    cfg_st = safe_lstat_rel(repo_root, cfg_rel)
    if cfg_st is None:
        return
    if stat.S_ISLNK(cfg_st.st_mode) or not stat.S_ISREG(cfg_st.st_mode):
        raise UnsafeFileError("refused unsafe .git/config entry")
    cfg_text = safe_read_text(repo_root, cfg_rel, max_bytes=1024 * 1024)
    in_core = False
    for raw_line in cfg_text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith(("#", ";")):
            continue
        if line.startswith("[") and "]" in line:
            sec = line[1 : line.index("]")].strip().lower()
            in_core = sec == "core"
            continue
        if in_core and "=" in line:
            key, val = line.split("=", 1)
            if key.strip().lower() == "worktree":
                # Strip inline comment outside quotes and surrounding quotes.
                wt_raw = val.split("#", 1)[0].split(";", 1)[0].strip().strip('"').strip("'")
                if not wt_raw or _has_control_chars(wt_raw):
                    raise UnsafeFileError("refused invalid core.worktree in .git/config")
                candidate = pathlib.Path(wt_raw)
                if not candidate.is_absolute():
                    candidate = git_dir / candidate
                try:
                    resolved_wt = candidate.resolve(strict=True)
                except OSError:
                    raise UnsafeFileError("refused unresolvable core.worktree in .git/config") from None
                if not resolved_wt.is_relative_to(repo_root):
                    raise UnsafeFileError("refused external core.worktree outside repository root")


def _validate_git_entry(repo_root: pathlib.Path) -> pathlib.Path | None:
    """Validate .git strictly: refuse symlinks, external gitdir:, and external core.worktree."""
    st_git = safe_lstat_rel(repo_root, ".git")
    if st_git is None:
        return None
    if stat.S_ISLNK(st_git.st_mode):
        raise UnsafeFileError("refused symbolic link .git entry")
    if stat.S_ISREG(st_git.st_mode):
        content = safe_read_text(repo_root, ".git", max_bytes=4096)
        first_line = content.splitlines()[0] if content.splitlines() else ""
        if not first_line.startswith("gitdir:"):
            raise UnsafeFileError("malformed .git pointer file")
        raw_target = first_line[len("gitdir:") :].strip()
        if not raw_target or _has_control_chars(raw_target):
            raise UnsafeFileError("invalid gitdir target in .git file")
        candidate = pathlib.Path(raw_target)
        if not candidate.is_absolute():
            candidate = repo_root / candidate
        try:
            resolved = candidate.resolve(strict=True)
        except OSError:
            raise UnsafeFileError("unresolvable gitdir target in .git file") from None
        if not resolved.is_relative_to(repo_root):
            raise UnsafeFileError("refused external gitdir outside repository root")
        git_dir = resolved
    elif stat.S_ISDIR(st_git.st_mode):
        git_dir = repo_root / ".git"
    else:
        raise UnsafeFileError("refused non-directory/non-regular .git entry")

    git_rel = git_dir.relative_to(repo_root).as_posix()
    idx_st = safe_lstat_rel(repo_root, f"{git_rel}/index")
    if idx_st is not None and (stat.S_ISLNK(idx_st.st_mode) or not stat.S_ISREG(idx_st.st_mode)):
        raise UnsafeFileError("refused unsafe .git/index entry")
    _validate_git_config_worktree(repo_root, git_dir)
    return git_dir


# What a hit of pii.EMAIL and of pii.PHONE is made of. Both patterns try every byte of the tree; these find first,
# and quickly, the few places where a hit can lie, and the pattern itself then judges those. An e-mail hit holds an
# `@` and no line end. A telephone hit begins with a digit, `(` or `+`, has seven or more bytes, all of them digits,
# spaces or `.()+-`, and looks at one byte on either side. That is so of these very patterns, so they are named by
# digest: when packages/spine/pii.py changes one, the whole file goes through the new pattern again, until somebody
# has looked at what a hit of the new one is made of.
_NARROWED_PATTERNS_SHA256 = {
    "email": "5d5e2ca63d1a899b9067d162841616d36496a82f5a3540471d303c0b8d5986d6",
    "phone": "9f412666ada05657678a6f361dece454733b2e8a01dc3ed8572f018b1b60c37a",
}
_PHONE_STRETCH_RE = re.compile(rb"[0-9(+][0-9 .()+-]{6,}")


def _is_narrowed_pattern(kind: str, pattern: re.Pattern[bytes]) -> bool:
    digest = hashlib.sha256(b"%d:%s" % (pattern.flags, pattern.pattern)).hexdigest()
    return digest == _NARROWED_PATTERNS_SHA256[kind]


def _email_hits(data: bytes) -> list[bytes]:
    """pii.EMAIL.findall(data)."""
    if not _is_narrowed_pattern("email", pii.EMAIL):
        return pii.EMAIL.findall(data)
    hits: list[bytes] = []
    at = data.find(b"@")
    while at >= 0:
        end = data.find(b"\n", at)
        end = len(data) if end < 0 else end
        hits += pii.EMAIL.findall(data[data.rfind(b"\n", 0, at) + 1 : end])
        at = data.find(b"@", end)
    return hits


def _phone_hits(data: bytes) -> list[bytes]:
    """pii.PHONE.findall(data)."""
    if not _is_narrowed_pattern("phone", pii.PHONE):
        return pii.PHONE.findall(data)
    hits: list[bytes] = []
    for stretch in _PHONE_STRETCH_RE.finditer(data):
        hits += pii.PHONE.findall(data[max(0, stretch.start() - 1) : stretch.end() + 1])
    return hits


def _list_repo_files_for_scan(repo_root: pathlib.Path, guard: WallGuard) -> tuple[list[str], int, str]:
    """Return (repo_relative_files, protected_skipped, source_kind).

    Validates .git strictly (refusing symlinks, external gitdir:, unsafe index,
    and external core.worktree), then scans the working tree via `_walk_safe_files`
    (filtering strictly by `_VENDOR_DIRS` and canonical `WallGuard` — NEVER using
    `.gitignore` / `--exclude-standard` as a security filter).
    """
    _validate_git_entry(repo_root)
    files, protected_skipped = _walk_safe_files(repo_root, "", guard)
    return files, protected_skipped, "working_tree_walk"


def check_gate_4_fictional_posture(repo_root: pathlib.Path, guard: WallGuard) -> GateResult:
    files, protected_skipped, scan_source = _list_repo_files_for_scan(repo_root, guard)
    key_findings: list[dict[str, Any]] = []
    pii_findings: list[dict[str, Any]] = []
    files_scanned = 0

    for rel in files:
        if rel.endswith(_KEY_SKIP_SUFFIXES):
            continue
        display_rel = safe_display_path(rel, guard)
        if scan.KEYS.search(rel):
            key_findings.append({"file": "<redacted-filename>", "line": 0, "kind": "key_shape_in_path"})
        rel_bytes = rel.encode("utf-8", errors="replace")
        if any(not pii.registered_email(hit) for hit in pii.EMAIL.findall(rel_bytes)):
            pii_findings.append({"file": "<redacted-filename>", "kind": "non_fictional_email_in_path"})
        if any(not pii.ALLOWED_PHONE.search(hit) for hit in pii.PHONE.findall(rel_bytes)):
            pii_findings.append({"file": "<redacted-filename>", "kind": "non_fictional_phone_in_path"})

        data = safe_read_bytes(repo_root, rel)
        files_scanned += 1
        text = data.decode("utf-8", errors="replace")
        for line_no, line in enumerate(text.split("\n"), 1):
            if scan.KEYS.search(line):
                key_findings.append({"file": display_rel, "line": line_no, "kind": "key_shape"})

        if rel == _PII_SELF_TEST_REL or rel.endswith(_PII_SKIP_SUFFIXES):
            continue
        for hit in _email_hits(data):
            if not pii.registered_email(hit) and not _is_exempt_email_hit(rel, hit):
                pii_findings.append({"file": display_rel, "kind": "non_fictional_email"})
                break
        for hit in _phone_hits(data):
            if not pii.ALLOWED_PHONE.search(hit) and not _is_exempt_phone_hit(rel, hit):
                pii_findings.append({"file": display_rel, "kind": "non_fictional_phone"})
                break

    infra_gate_a_closed = _check_infra_gate_a_closed(repo_root)

    ready = (
        files_scanned > 0
        and not key_findings
        and not pii_findings
        and (infra_gate_a_closed is not False)
    )
    if ready:
        summary = (
            f"Clean across {files_scanned} scanned file(s) "
            f"(0 key shapes, 0 non-fictional PII leaks, {protected_skipped} protected path(s) skipped)"
        )
    else:
        reasons: list[str] = []
        if files_scanned == 0:
            reasons.append("no files scanned")
        if key_findings:
            reasons.append(f"{len(key_findings)} key-shape finding(s)")
        if pii_findings:
            reasons.append(f"{len(pii_findings)} non-fictional PII finding(s)")
        if infra_gate_a_closed is False:
            reasons.append("infra/gate.tf Gate A structural guard is missing, defaulted, or altered")
        summary = "; ".join(reasons)

    return GateResult(
        number=4,
        id="fictional_posture_and_no_leaks",
        name="Fictional-Only Posture & Zero Live-Data Leaks",
        status="pass" if ready else "fail",
        ready=ready,
        evaluated_in_overall=True,
        summary=summary,
        details={
            "scan_source": scan_source,
            "files_scanned": files_scanned,
            "protected_skipped": protected_skipped,
            "key_shape_count": len(key_findings),
            "non_fictional_pii_count": len(pii_findings),
            "key_findings": key_findings[:50],
            "pii_findings": pii_findings[:50],
            "infra_gate_a_closed": infra_gate_a_closed,
        },
    )


# ---------------------------------------------------------------------------
# Gate 5: Dependency Locks & Pinned Container Digests
# ---------------------------------------------------------------------------

class _SafeInMemoryPath:
    """Adapter exposing .name and .read_text() over already-hardened-read text."""

    def __init__(self, name: str, text: str) -> None:
        self.name = name
        self._text = text

    def read_text(self, encoding: str = "utf-8") -> str:
        return self._text


def _load_db_image_reader():
    reader_path = TOOL_REPO_ROOT / "road" / "runner" / "guest-image" / "database_image.py"
    return runpy.run_path(str(reader_path))["database_ref"]


def check_gate_5_dependency_locks(repo_root: pathlib.Path) -> GateResult:
    issues: list[str] = []
    locked_package_count = 0
    ci_lock_ok = False
    dockerfile_ok = False
    dockerfile_image_count = 0
    test_db_image_ok = False

    # 1. road/requirements.txt
    try:
        req_text = safe_read_text(repo_root, dependencies.CI_LOCK)
    except FileNotFoundError:
        issues.append(f"{dependencies.CI_LOCK} is missing")
    else:
        try:
            pins = dependencies.locked_packages(_SafeInMemoryPath("requirements.txt", req_text))
        except ValueError as exc:
            issues.append(sanitize_text(f"{dependencies.CI_LOCK}: {exc}"))
        else:
            locked_package_count = len(pins)
            ci_lock_ok = True

    # 2. Dockerfile base images pinned with SHA-256 digests
    try:
        docker_text = safe_read_text(repo_root, "Dockerfile")
    except FileNotFoundError:
        issues.append("Dockerfile is missing")
    else:
        try:
            images = dependencies.external_images(docker_text)
        except ValueError as exc:
            issues.append(sanitize_text(f"Dockerfile: {exc}"))
        else:
            dockerfile_image_count = len(images)
            if any(not dependencies.IMAGE.fullmatch(img) for img in images):
                issues.append("Dockerfile external base image(s) missing SHA-256 digest pin")
            else:
                dockerfile_ok = True

    # 3. packages/spine/tests/db_util.py static IMAGE pinned with SHA-256 digest
    db_util_rel = "packages/spine/tests/db_util.py"
    try:
        db_util_bytes = safe_read_bytes(repo_root, db_util_rel)
    except FileNotFoundError:
        issues.append(f"{db_util_rel} is missing")
    else:
        try:
            database_ref = _load_db_image_reader()
            db_img = database_ref(db_util_bytes)
        except (ValueError, SyntaxError, RecursionError, MemoryError):
            issues.append(f"{db_util_rel}: test database image must be a static string literal")
        else:
            if not dependencies.IMAGE.fullmatch(db_img):
                issues.append(f"{db_util_rel}: test database image missing SHA-256 digest pin")
            else:
                test_db_image_ok = True

    ready = ci_lock_ok and dockerfile_ok and test_db_image_ok and not issues
    if ready:
        summary = (
            f"CI lock valid ({locked_package_count} hashed wheel pin(s)), "
            f"{dockerfile_image_count} Dockerfile base image(s) and test DB image pinned by SHA-256 digest"
        )
    else:
        summary = "; ".join(issues)

    return GateResult(
        number=5,
        id="dependency_locks_and_digests",
        name="Dependency Locks & Pinned Container Digests",
        status="pass" if ready else "fail",
        ready=ready,
        evaluated_in_overall=True,
        summary=summary,
        details={
            "ci_lock_ok": ci_lock_ok,
            "locked_package_count": locked_package_count,
            "dockerfile_ok": dockerfile_ok,
            "dockerfile_image_count": dockerfile_image_count,
            "test_db_image_ok": test_db_image_ok,
            "issues": issues,
        },
    )


# ---------------------------------------------------------------------------
# Gate 6: Security / Floor Surface Presence & Non-Trivial Parseability
# ---------------------------------------------------------------------------

def _extract_waived_gate_checks_static(source: str) -> list[str]:
    """Read GATE_CHECK_WAIVERS keys statically from evals/run_evals.py via AST."""
    try:
        tree = ast.parse(source)
    except (SyntaxError, RecursionError, ValueError, MemoryError):
        return []
    for node in tree.body:
        target_name = None
        value_node = None
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            target_name = node.targets[0].id
            value_node = node.value
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            target_name = node.target.id
            value_node = node.value
        if target_name == "GATE_CHECK_WAIVERS" and isinstance(value_node, ast.Dict):
            keys = [
                sanitize_text(k.value)
                for k in value_node.keys
                if isinstance(k, ast.Constant) and isinstance(k.value, str)
            ]
            return sorted(keys)
    return []


def _python_surface_has_nontrivial_code(source: str, rel: str) -> tuple[bool, str | None]:
    """Verify a required Python surface parses cleanly and has >=1 non-trivial statement."""
    try:
        tree = ast.parse(source, filename=rel)
    except SyntaxError as exc:
        return False, f"{rel}: Python syntax error ({exc.msg})"
    except (RecursionError, ValueError, MemoryError) as exc:
        return False, f"{rel}: Python parse error ({type(exc).__name__})"
    if _nodes_within_depth(tree, _MAX_TEST_AST_DEPTH) is None:
        return False, f"{rel}: Python parse error (AST depth exceeds {_MAX_TEST_AST_DEPTH})"
    for idx, stmt in enumerate(tree.body):
        if isinstance(stmt, ast.Pass):
            continue
        if (
            isinstance(stmt, ast.Expr)
            and isinstance(stmt.value, ast.Constant)
            and (stmt.value.value is Ellipsis or (idx == 0 and isinstance(stmt.value.value, str)))
        ):
            continue
        return True, None
    return False, f"{rel}: Python surface has no executable statements"


def check_gate_6_security_surfaces(repo_root: pathlib.Path) -> GateResult:
    present: list[str] = []
    missing: list[str] = []
    empty: list[str] = []
    invalid: list[str] = []
    by_category: dict[str, dict[str, list[str]]] = {}
    waived_gate_checks: list[str] = []

    for category, rels in REQUIRED_SURFACES_BY_CATEGORY.items():
        cat_present: list[str] = []
        cat_missing: list[str] = []
        cat_empty: list[str] = []
        cat_invalid: list[str] = []
        for rel in rels:
            try:
                data = safe_read_bytes(repo_root, rel)
            except FileNotFoundError:
                missing.append(rel)
                cat_missing.append(rel)
                continue
            text = data.decode("utf-8", errors="replace")
            if len(data) == 0 or not any(not ch.isspace() for ch in text):
                empty.append(rel)
                cat_empty.append(rel)
                continue
            if rel.endswith(".py"):
                ok_py, py_err = _python_surface_has_nontrivial_code(text, rel)
                if not ok_py:
                    invalid.append(py_err or f"{rel}: invalid Python surface")
                    cat_invalid.append(rel)
                    continue
            present.append(rel)
            cat_present.append(rel)
            if rel == "evals/run_evals.py":
                waived_gate_checks = _extract_waived_gate_checks_static(text)
        by_category[category] = {
            "present": cat_present,
            "missing": cat_missing,
            "empty": cat_empty,
            "invalid": cat_invalid,
        }

    total_required = sum(len(v) for v in REQUIRED_SURFACES_BY_CATEGORY.values())
    ready = not missing and not empty and not invalid
    if ready:
        waived_note = (
            f"; oracle waived checks owed before live: {', '.join(waived_gate_checks)}"
            if waived_gate_checks
            else ""
        )
        summary = (
            f"All {len(present)}/{total_required} required security/floor/drill surfaces "
            f"present, parseable, and non-empty{waived_note}"
        )
    else:
        summary = (
            f"{len(present)}/{total_required} surfaces valid "
            f"(missing: {len(missing)}, empty: {len(empty)}, invalid: {len(invalid)})"
        )

    return GateResult(
        number=6,
        id="security_and_floor_surfaces",
        name="Security & Floor Surface Presence",
        status="pass" if ready else "fail",
        ready=ready,
        evaluated_in_overall=True,
        summary=summary,
        details={
            "total_required": total_required,
            "present_count": len(present),
            "missing_count": len(missing),
            "empty_count": len(empty),
            "invalid_count": len(invalid),
            "present": sorted(present),
            "missing": sorted(missing),
            "empty": sorted(empty),
            "invalid": sorted(invalid),
            "by_category": by_category,
            "owed_waived_gate_checks": waived_gate_checks,
        },
    )


# ---------------------------------------------------------------------------
# Gate 7: Founder Explicit Go-Live Authorization Gate (Wall 1)
# ---------------------------------------------------------------------------

def check_gate_7_founder_go_live(repo_root: pathlib.Path, *, mode: str) -> GateResult:
    infra_gate_a_closed = _check_infra_gate_a_closed(repo_root)
    evaluated_in_overall = mode == "go-live"
    return GateResult(
        number=7,
        id="founder_go_live_authorization",
        name="Founder Explicit Go-Live Authorization (Wall 1)",
        status="blocked",
        ready=False,
        evaluated_in_overall=evaluated_in_overall,
        summary=WALL_1_STATUS_TEXT,
        details={
            "wall_1_go_live": WALL_1_STATUS_TEXT,
            "blocking_go_live": True,
            "excluded_from_technical_verdict": not evaluated_in_overall,
            "infra_gate_a_closed": infra_gate_a_closed,
        },
    )


# ---------------------------------------------------------------------------
# Evaluation Orchestration & Rendering
# ---------------------------------------------------------------------------

def evaluate_repository(repo_root: pathlib.Path, *, mode: str) -> dict[str, Any]:
    canonical_map = _load_canonical_map()
    guard = WallGuard(canonical_map)

    gate1 = check_gate_1_expected_failures(repo_root, guard)
    gate2 = check_gate_2_migrations_and_ledgers(repo_root, guard)
    gate3 = check_gate_3_wall_and_entry_integrity(repo_root, canonical_map)
    gate4 = check_gate_4_fictional_posture(repo_root, guard)
    gate5 = check_gate_5_dependency_locks(repo_root)
    gate6 = check_gate_6_security_surfaces(repo_root)
    gate7 = check_gate_7_founder_go_live(repo_root, mode=mode)

    gates = [gate1, gate2, gate3, gate4, gate5, gate6, gate7]
    technical_ready = all(g.ready for g in gates[:6])
    go_live_ready = False  # Wall 1 can NEVER be opened by this CLI.
    overall_ready = technical_ready if mode == "technical" else False

    evaluated_gates = [g for g in gates if g.evaluated_in_overall]
    passed_count = sum(1 for g in gates if g.status == "pass")
    failed_count = sum(1 for g in gates if g.status == "fail")
    blocked_count = sum(1 for g in gates if g.status == "blocked")

    report = {
        "schema_version": SCHEMA_VERSION,
        "mode": mode,
        "dry_run": mode == "technical",
        "overall_ready": overall_ready,
        "technical_ready": technical_ready,
        "go_live_ready": go_live_ready,
        "wall_1_go_live": WALL_1_STATUS_TEXT,
        "verdict": "ready" if overall_ready else "not_ready",
        "summary": {
            "total_gates": len(gates),
            "evaluated_gates": len(evaluated_gates),
            "passed": passed_count,
            "failed": failed_count,
            "blocked": blocked_count,
        },
        "gates": [g.to_dict() for g in gates],
    }
    return _sanitize_payload(report)


def render_json(report: dict[str, Any]) -> str:
    return json.dumps(report, indent=2, sort_keys=False, ensure_ascii=False) + "\n"


def render_markdown(report: dict[str, Any]) -> str:
    lines: list[str] = [
        "# Pre-Live Readiness Report",
        "",
        f"- **Mode:** {md_code_span(report['mode'])}",
        f"- **Verdict:** {md_code_span(report['verdict'])}",
        f"- **Technical Readiness (Gates 1-6):** {md_code_span('ready' if report['technical_ready'] else 'not_ready')}",
        f"- **Go-Live Authorization (Wall 1):** {md_escape_prose(report['wall_1_go_live'])}",
        (
            f"- **Summary:** {report['summary']['passed']} passed, "
            f"{report['summary']['failed']} failed, "
            f"{report['summary']['blocked']} blocked "
            f"({report['summary']['evaluated_gates']}/{report['summary']['total_gates']} evaluated)"
        ),
        "",
        "| # | Gate | Status | Evaluated | Summary |",
        "|---|---|---|---|---|",
    ]
    for gate in report["gates"]:
        status_cell = md_code_span(gate["status"].upper())
        eval_cell = "yes" if gate["evaluated_in_overall"] else "dry-run-only"
        lines.append(
            f"| {gate['number']} "
            f"| {md_escape_prose(gate['name'])} "
            f"| {status_cell} "
            f"| {eval_cell} "
            f"| {md_escape_prose(gate['summary'])} |"
        )

    for gate in report["gates"]:
        if gate["status"] == "pass":
            continue
        lines.append("")
        lines.append(f"## Gate {gate['number']}: {md_escape_prose(gate['name'])}")
        lines.append("")
        lines.append(f"- **Status:** {md_code_span(gate['status'])}")
        lines.append(f"- **Summary:** {md_escape_prose(gate['summary'])}")
        details = gate["details"]
        if gate["id"] == "standing_expected_failures":
            if details.get("files"):
                lines.append("- **Affected files:** " + ", ".join(md_code_span(f) for f in details["files"]))
            if details.get("malformed"):
                for item in details["malformed"][:20]:
                    lines.append(f"- **Malformed mark:** {md_escape_prose(item)}")
        elif gate["id"] == "migrations_and_ledgers":
            for key in ("duplicate_versions", "missing_versions", "missing_ledgers"):
                if details.get(key):
                    lines.append(f"- **{md_escape_prose(key)}:** " + ", ".join(md_code_span(v) for v in details[key]))
            for key in ("ledger_errors", "stray_entries", "self_record_errors"):
                for item in details.get(key, [])[:20]:
                    lines.append(f"- **{md_escape_prose(key)}:** {md_escape_prose(item)}")
        elif gate["id"] == "wall_and_entry_integrity":
            if details.get("missing_files"):
                lines.append("- **Missing files:** " + ", ".join(md_code_span(f) for f in details["missing_files"]))
            if details.get("missing_wall_classes"):
                lines.append(
                    "- **Missing wall classes:** "
                    + ", ".join(md_code_span(c) for c in details["missing_wall_classes"])
                )
            for item in details.get("misclassified_critical_paths", [])[:20]:
                lines.append(f"- **Misclassified path:** {md_escape_prose(item)}")
        elif gate["id"] == "fictional_posture_and_no_leaks":
            for item in details.get("key_findings", [])[:20]:
                lines.append(f"- **Key shape:** {md_code_span(item['file'])} line {item['line']}")
            for item in details.get("pii_findings", [])[:20]:
                lines.append(
                    f"- **Non-fictional PII:** {md_code_span(item['file'])} ({md_code_span(item['kind'])})"
                )
        elif gate["id"] == "dependency_locks_and_digests":
            for item in details.get("issues", []):
                lines.append(f"- **Issue:** {md_escape_prose(item)}")
        elif gate["id"] == "security_and_floor_surfaces":
            if details.get("missing"):
                lines.append("- **Missing surfaces:** " + ", ".join(md_code_span(f) for f in details["missing"]))
            if details.get("empty"):
                lines.append("- **Empty surfaces:** " + ", ".join(md_code_span(f) for f in details["empty"]))
            for item in details.get("invalid", [])[:20]:
                lines.append(f"- **Invalid surface:** {md_escape_prose(item)}")

    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# CLI Entry Point
# ---------------------------------------------------------------------------

def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="prelive_readiness.py",
        description="Read-only offline pre-live readiness gate verifier (3_Engineering.md §8).",
    )
    parser.add_argument(
        "--repo",
        default=None,
        help="Path to target repository root (default: this repository root).",
    )
    parser.add_argument(
        "--mode",
        choices=("go-live", "technical", "dry-run"),
        default=None,
        help="Evaluation mode: 'go-live' (default; Wall 1 always blocked) or 'technical'/'dry-run' (Gates 1-6).",
    )
    parser.add_argument(
        "--allow-fictional-dry-run",
        action="store_true",
        help="Evaluate technical readiness (Gates 1-6) separately from Wall 1 authorization.",
    )
    parser.add_argument(
        "--format",
        choices=("json", "markdown"),
        default="markdown",
        help="Output format (default: markdown).",
    )
    parser.add_argument(
        "--exit-code",
        action="store_true",
        help="Exit 0 when all evaluated gates are ready, 1 when not ready, 2 on error/refusal.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.allow_fictional_dry_run and args.mode == "go-live":
        print(
            "prelive_readiness: refused contradictory flags --mode go-live with --allow-fictional-dry-run",
            file=sys.stderr,
        )
        return 2

    if args.allow_fictional_dry_run or args.mode in ("technical", "dry-run"):
        effective_mode = "technical"
    else:
        effective_mode = "go-live"

    try:
        raw_repo = args.repo if args.repo is not None else str(TOOL_REPO_ROOT)
        repo_root = validate_repo_root(raw_repo)
        report = evaluate_repository(repo_root, mode=effective_mode)
        output = render_json(report) if args.format == "json" else render_markdown(report)
    except (ReadinessError, tier.PortableNameError, OSError, UnicodeError) as exc:
        print(f"prelive_readiness: refused: {sanitize_text(str(exc))}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"prelive_readiness: internal refusal ({type(exc).__name__})", file=sys.stderr)
        return 2

    sys.stdout.write(output)
    if args.exit_code:
        return 0 if report["overall_ready"] else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
