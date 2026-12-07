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

    def is_founder_path(self, rel: str) -> bool:
        tier.require_portable_name(rel)
        return tier.classify(rel, self._map)[0] == "WALL-FOUNDER"

    def is_founder_subtree(self, rel_dir: str) -> bool:
        """True iff every ordinary child inside rel_dir is WALL-FOUNDER (not merely an ancestor)."""
        tier.require_portable_name(rel_dir)
        return tier.classify(f"{rel_dir}/__probe_child__", self._map)[0] == "WALL-FOUNDER"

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


def _collect_expected_failure_aliases(tree: ast.Module) -> tuple[set[str], set[str]]:
    """Collect direct/aliased expectedFailure names and unittest/unittest.case module aliases."""
    aliases: set[str] = {"expectedFailure"}
    mod_aliases: set[str] = {"unittest"}
    for node in ast.walk(tree):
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
        for node in ast.walk(tree):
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


_JSX_TAG_NAME_RE = re.compile(r"[A-Za-z_$][A-Za-z0-9_$.-]*")


def _is_jsx_open_tag(source: str, pos: int) -> str | None:
    """Look ahead from `<` at `pos` to decide if it begins a JSX opening tag or fragment.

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
    j = m_tag.end()
    if j >= n:
        return None
    # Immediately after tag name must be `>`, `/>`, or whitespace (rejects `<T,>`, `<T>(`, `a<b`, etc.).
    nxt = source[j]
    if nxt == ">":
        # Reject TS generic `<T>(...)` if immediately followed by `(`? In TSX `<T>(` is invalid anyway,
        # and in JSX `<div>(` can occur only in text; still check `nxt` cleanly.
        return tag_name
    if nxt == "/" and j + 1 < n and source[j + 1] == ">":
        return tag_name
    if nxt not in " \t\r\n":
        return None
    # Verify attributes up to closing `>` or `/>` look like JSX attributes (balanced quotes/braces, no `;`).
    brace_depth = 0
    while j < n:
        c = source[j]
        if brace_depth > 0:
            if c == "{":
                brace_depth += 1
            elif c == "}":
                brace_depth -= 1
            elif c in ("'", '"'):
                q = c
                j += 1
                while j < n:
                    if source[j] == "\\" and j + 1 < n:
                        j += 2
                        continue
                    if source[j] == q or source[j] == "\n":
                        break
                    j += 1
            j += 1
            continue
        if c in ("'", '"'):
            q = c
            j += 1
            while j < n:
                if source[j] == "\\" and j + 1 < n:
                    j += 2
                    continue
                if source[j] == q or source[j] == "\n":
                    break
                j += 1
            j += 1
            continue
        if c == "{":
            brace_depth = 1
            j += 1
            continue
        if c == "/" and j + 1 < n and source[j + 1] == ">":
            return tag_name
        if c == ">":
            return tag_name
        if c in (";", ")", "]"):
            return None
        j += 1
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
                        seg_len = 1 + len(nested_tag)
                        _emit_blank(source[i : i + seg_len], is_comment=False)
                        nest_stack.append(["jsx_tag", nested_tag])
                        i += seg_len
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
                    seg_len = 1 + len(jsx_tag)
                    _emit_blank(source[i : i + seg_len], is_comment=False)
                    nest_stack.append(["jsx_tag", jsx_tag])
                    i += seg_len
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


def _normalize_js_bool_true(expr: str) -> bool:
    """Return True if a JS/TS expression is `true`, `(true)`, `true as const`, etc."""
    cur = expr.strip()
    while True:
        prev = cur
        if cur.startswith("(") and cur.endswith(")") and _scan_balanced(cur, 0, "(", ")") == len(cur):
            cur = cur[1:-1].strip()
        cur = re.sub(r"\s+(?:as|satisfies)\s+[A-Za-z0-9_$.<>|\[\] \t]+$", "", cur).strip()
        if cur.endswith("!"):
            cur = cur[:-1].strip()
        if cur == prev:
            break
    return cur == "true"


def _normalize_js_prop_key(key_raw: str) -> str | None:
    """Extract property name from unquoted, quoted, template, or computed `[...]` key."""
    cur = key_raw.strip()
    if cur.startswith("[") and cur.endswith("]") and _scan_balanced(cur, 0, "[", "]") == len(cur):
        cur = cur[1:-1].strip()
    if cur in ("fails", "'fails'", '"fails"', "`fails`"):
        return "fails"
    return None


def _options_object_has_fails_true(raw_obj: str, stripped_obj: str) -> bool:
    """Check if a JS/TS object literal `{ ... }` sets top-level property `fails` to `true`."""
    s = stripped_obj.strip()
    if not (s.startswith("{") and s.endswith("}")):
        return False
    first_brace = stripped_obj.find("{")
    last_brace = stripped_obj.rfind("}")
    if first_brace < 0 or last_brace <= first_brace:
        return False
    inner_stripped = stripped_obj[first_brace + 1 : last_brace]
    inner_raw = raw_obj[first_brace + 1 : last_brace]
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
            continue
        if (
            _normalize_js_prop_key(seg_raw[:colon_idx]) == "fails"
            and _normalize_js_bool_true(seg_stripped[colon_idx + 1 :])
        ):
            return True
    return False


_VITEST_IMPORT_RE = re.compile(
    r"\bimport\s*\{([^}]*)\}\s*from\s*['\"](?:vitest|@vitest/runner)['\"]",
    re.DOTALL,
)
_EXTEND_ALIAS_RE = re.compile(
    r"\b(?:const|let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)"
    r"(?:\s*:\s*[^=;\n]+)?\s*=\s*"
    r"[A-Za-z_$][A-Za-z0-9_$.]*\s*\.\s*extend\s*(?:<[^;()]*>)?\s*\("
)
_DESTRUCT_FAILS_RE = re.compile(
    r"\b(?:const|let|var)\s*\{([^}]*)\}(?:\s*:\s*[^=;\n]+)?\s*=\s*"
    r"(?:[A-Za-z_$][A-Za-z0-9_$]*\s*(?:\??\.)\s*)*([A-Za-z_$][A-Za-z0-9_$]*)\b"
)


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


def _scan_web_expected_failures(source: str, *, is_jsx: bool = True) -> tuple[list[int], list[int]]:
    """Return (active_fails_lines, orphan_comment_mark_lines) for a JS/TS/JSX test file."""
    stripped, no_comments, comment_mark_lines, template_end_map = _strip_js_comments_and_strings(
        source, is_jsx=is_jsx
    )
    fails_lines: list[int] = []
    n = len(stripped)

    # 1. Collect Vitest test roots: `it`, `test`, import aliases, `.extend(...)` aliases, and local aliases.
    roots = {"it", "test"}
    for m_imp in _VITEST_IMPORT_RE.finditer(no_comments):
        for spec in m_imp.group(1).split(","):
            parts = spec.strip().split()
            if len(parts) == 3 and parts[0] in ("it", "test") and parts[1] == "as":
                roots.add(parts[2])
    for m_ext in _EXTEND_ALIAS_RE.finditer(stripped):
        roots.add(m_ext.group(1))
    # Fixed-point propagation for local aliases (`const myIt = it`, `const myIt = vitest.it`, typed aliases).
    changed = True
    while changed:
        changed = False
        root_alt_cur = "|".join(re.escape(r) for r in sorted(roots, key=len, reverse=True))
        local_alias_re = re.compile(
            rf"\b(?:const|let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)"
            rf"(?:\s*:\s*[^=;\n]+)?\s*=\s*"
            rf"(?:[A-Za-z_$][A-Za-z0-9_$]*\s*(?:\??\.)\s*)*(?:{root_alt_cur})\b"
            rf"(?!\s*(?:\??\.|\[|\())"
        )
        for m_loc in local_alias_re.finditer(stripped):
            alias_name = m_loc.group(1)
            if alias_name not in roots:
                roots.add(alias_name)
                changed = True

    # 2. Collect destructured `fails` aliases: `const { fails } = it`, `const { fails: myFails } = vitest.test`.
    direct_fails_names: set[str] = set()
    destruct_spans: list[tuple[int, int]] = []
    for m_des in _DESTRUCT_FAILS_RE.finditer(stripped):
        if m_des.group(2) not in roots:
            continue
        destruct_spans.append((m_des.start(), m_des.end()))
        for entry in m_des.group(1).split(","):
            seg = entry.strip()
            if not seg:
                continue
            if ":" in seg:
                lhs, rhs = seg.split(":", 1)
                if lhs.strip() == "fails":
                    rhs_name = rhs.strip().split("=", 1)[0].strip()
                    if _IDENT_RE.fullmatch(rhs_name):
                        direct_fails_names.add(rhs_name)
            else:
                lhs_name = seg.split("=", 1)[0].strip()
                if lhs_name == "fails":
                    direct_fails_names.add("fails")

    root_alt = "|".join(re.escape(r) for r in sorted(roots, key=len, reverse=True))
    # Allow property prefixes (`vitest.test`, `globalThis.it`) and parenthesized roots (`(it)`, `(vitest.test)`).
    root_re = re.compile(rf"(?<![A-Za-z0-9_$])(?:{root_alt})\b")

    for m in root_re.finditer(stripped):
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

        has_fails_mod = False
        # Parse chained `.mod`, `?.mod`, `['mod']`, `?.['mod']` segments (with generics & args/templates).
        while pos < n:
            if stripped[pos : pos + 2] == "?.":
                pos = _skip_ws(stripped, pos + 2)
                if pos >= n:
                    break
                if stripped[pos] == "[":
                    end_br = _scan_balanced(stripped, pos, "[", "]")
                    if end_br is None:
                        break
                    inner_key = no_comments[pos + 1 : end_br - 1].strip()
                    if len(inner_key) >= 2 and inner_key[0] == inner_key[-1] and inner_key[0] in ("'", '"', "`"):
                        mod = inner_key[1:-1]
                    else:
                        break
                    next_pos = end_br
                else:
                    m_mod = _IDENT_RE.match(stripped, pos)
                    if not m_mod:
                        break
                    mod = m_mod.group(0)
                    next_pos = m_mod.end()
            elif stripped[pos] == ".":
                pos = _skip_ws(stripped, pos + 1)
                m_mod = _IDENT_RE.match(stripped, pos)
                if not m_mod:
                    break
                mod = m_mod.group(0)
                next_pos = m_mod.end()
            elif stripped[pos] == "[":
                end_br = _scan_balanced(stripped, pos, "[", "]")
                if end_br is None:
                    break
                inner_key = no_comments[pos + 1 : end_br - 1].strip()
                if len(inner_key) >= 2 and inner_key[0] == inner_key[-1] and inner_key[0] in ("'", '"', "`"):
                    mod = inner_key[1:-1]
                else:
                    break
                next_pos = end_br
            else:
                break

            if mod not in _VITEST_MODIFIERS:
                has_fails_mod = False
                break
            if mod == "fails":
                has_fails_mod = True
            raw_after = next_pos
            pos = _skip_ws(stripped, next_pos)
            # Optional TypeScript generic arguments `<...>`
            if pos < n and stripped[pos] == "<":
                end_gen = _scan_balanced(stripped, pos, "<", ">")
                if end_gen is not None:
                    raw_after = end_gen
                    pos = _skip_ws(stripped, end_gen)
            # Parameterized modifier calls like `.each([...])`, `.for([...])`, `.skipIf(cond)`
            # OR tagged template tables like `.each\`a | b\n...\``
            if mod in ("each", "for", "skipIf", "runIf", "extend"):
                raw_pos = _skip_ws(no_comments, raw_after)
                if raw_pos < n and mod in ("each", "for") and raw_pos in template_end_map:
                    pos = _skip_ws(stripped, template_end_map[raw_pos])
                elif pos < n and stripped[pos] == "(":
                    end_arg = _scan_balanced(stripped, pos, "(", ")")
                    if end_arg is None:
                        break
                    pos = _skip_ws(stripped, end_arg)

        # Optional generic directly before final call (e.g. `it<Ctx>(...)` or `test.fails<Ctx>(...)`)
        if pos < n and stripped[pos] == "<":
            end_gen = _scan_balanced(stripped, pos, "<", ">")
            if end_gen is not None:
                pos = _skip_ws(stripped, end_gen)

        if pos >= n:
            continue

        # Tagged template table form (e.g. `it.fails.each`...``)
        if has_fails_mod and (stripped[pos] == "(" or no_comments[pos] == "`"):
            fails_lines.append(stripped.count("\n", 0, m.start()) + 1)
            continue

        # Direct call form `it(...)` / `test.concurrent(...)` / `it.each`...`(...)` -> check options arg
        if stripped[pos] == "(":
            end_call = _scan_balanced(stripped, pos, "(", ")")
            if end_call is None:
                continue
            if has_fails_mod:
                fails_lines.append(stripped.count("\n", 0, m.start()) + 1)
                continue
            # Inspect non-first arguments that are object literals `{...}` (never callback bodies).
            arg_spans = _split_top_level_args(stripped[pos + 1 : end_call - 1], pos + 1)
            for arg_idx, (a_start, a_end) in enumerate(arg_spans):
                if arg_idx == 0:
                    continue
                arg_stripped = stripped[a_start:a_end]
                arg_raw = no_comments[a_start:a_end]
                first_non_ws = _skip_ws(arg_stripped, 0)
                if first_non_ws < len(arg_stripped) and arg_stripped[first_non_ws] == "{":
                    if _options_object_has_fails_true(arg_raw, arg_stripped):
                        fails_lines.append(stripped.count("\n", 0, m.start()) + 1)
                        break

    # 3. Direct calls to destructured `fails` aliases (`fails(...)`, `myFails(...)`)
    if direct_fails_names:
        df_alt = "|".join(re.escape(nm) for nm in sorted(direct_fails_names, key=len, reverse=True))
        df_re = re.compile(rf"(?<![A-Za-z0-9_$.])(?:{df_alt})\b")
        for m_df in df_re.finditer(stripped):
            if any(s <= m_df.start() < e for s, e in destruct_spans):
                continue
            pos = _skip_ws(stripped, m_df.end())
            if pos < n and stripped[pos] == "<":
                end_gen = _scan_balanced(stripped, pos, "<", ">")
                if end_gen is not None:
                    pos = _skip_ws(stripped, end_gen)
            if pos < n and (stripped[pos] == "(" or no_comments[pos] == "`"):
                fails_lines.append(stripped.count("\n", 0, m_df.start()) + 1)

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


def _scan_python_test_source(
    source: str,
    rel: str,
    display_rel: str,
) -> tuple[dict[str, dict[str, Any]], list[str]]:
    """Scan one Python test module for decorators, functional wraps, and EXPECTED_FAILURE docstrings."""
    marks: dict[str, dict[str, Any]] = {}
    malformed: list[str] = []
    module_label = display_rel[:-3].replace("/", ".") if display_rel.endswith(".py") else display_rel
    try:
        tree = ast.parse(source, filename=display_rel)
    except SyntaxError as exc:
        malformed.append(sanitize_text(f"{display_rel}: syntax error ({exc.msg})"))
        return marks, malformed

    aliases, mod_aliases = _collect_expected_failure_aliases(tree)

    def _walk_class(cls: ast.ClassDef, prefix: str) -> None:
        qual_cls = f"{prefix}.{cls.name}" if prefix else cls.name
        class_aliases = set(aliases)
        # Collect local aliases defined directly in this class scope.
        for stmt in _iter_scope_statements(cls.body):
            if isinstance(stmt, ast.Assign) and _is_xfail_expr(stmt.value, class_aliases, mod_aliases):
                for tgt in stmt.targets:
                    if isinstance(tgt, ast.Name):
                        class_aliases.add(tgt.id)
            elif (
                isinstance(stmt, ast.AnnAssign)
                and stmt.value is not None
                and isinstance(stmt.target, ast.Name)
                and _is_xfail_expr(stmt.value, class_aliases, mod_aliases)
            ):
                class_aliases.add(stmt.target.id)

        for stmt in _iter_scope_statements(cls.body):
            if isinstance(stmt, ast.ClassDef):
                _walk_class(stmt, qual_cls)
                continue
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if not stmt.name.startswith(expected_failures.TEST_PREFIX):
                    continue
                test_id = f"{module_label}.{qual_cls}.{stmt.name}"
                has_dec = any(_is_xfail_expr(d, class_aliases, mod_aliases) for d in stmt.decorator_list)
                if has_dec:
                    marks[test_id] = {
                        "file": display_rel,
                        "test_id": test_id,
                        "source": "decorator",
                        "condition": "",
                    }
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
                continue
            # Functional wrapping inside class: `test_foo = expectedFailure(test_foo)` or AnnAssign
            wrap_targets: list[ast.AST] = []
            if (
                isinstance(stmt, ast.Assign)
                and isinstance(stmt.value, ast.Call)
                and _is_xfail_expr(stmt.value.func, class_aliases, mod_aliases)
            ):
                wrap_targets = list(stmt.targets)
            elif (
                isinstance(stmt, ast.AnnAssign)
                and isinstance(stmt.value, ast.Call)
                and _is_xfail_expr(stmt.value.func, class_aliases, mod_aliases)
            ):
                wrap_targets = [stmt.target]
            for tgt in wrap_targets:
                if isinstance(tgt, ast.Name) and tgt.id.startswith(expected_failures.TEST_PREFIX):
                    test_id = f"{module_label}.{qual_cls}.{tgt.id}"
                    marks.setdefault(
                        test_id,
                        {
                            "file": display_rel,
                            "test_id": test_id,
                            "source": "functional_wrap",
                            "condition": "",
                        },
                    )

    for stmt in _iter_scope_statements(tree.body):
        if isinstance(stmt, ast.ClassDef):
            _walk_class(stmt, "")
        else:
            mod_wrap_targets: list[ast.AST] = []
            if (
                isinstance(stmt, ast.Assign)
                and isinstance(stmt.value, ast.Call)
                and _is_xfail_expr(stmt.value.func, aliases, mod_aliases)
            ):
                mod_wrap_targets = list(stmt.targets)
            elif (
                isinstance(stmt, ast.AnnAssign)
                and isinstance(stmt.value, ast.Call)
                and _is_xfail_expr(stmt.value.func, aliases, mod_aliases)
            ):
                mod_wrap_targets = [stmt.target]
            for tgt in mod_wrap_targets:
                if (
                    isinstance(tgt, ast.Attribute)
                    and isinstance(tgt.value, ast.Name)
                    and tgt.attr.startswith(expected_failures.TEST_PREFIX)
                ):
                    test_id = f"{module_label}.{tgt.value.id}.{tgt.attr}"
                    marks.setdefault(
                        test_id,
                        {
                            "file": display_rel,
                            "test_id": test_id,
                            "source": "functional_wrap",
                            "condition": "",
                        },
                    )

    return marks, malformed


def check_gate_1_expected_failures(repo_root: pathlib.Path, guard: WallGuard) -> GateResult:
    py_marks: dict[str, dict[str, Any]] = {}
    py_malformed: list[str] = []
    py_files_scanned = 0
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

    py_all_files, py_protected = _walk_safe_files(repo_root, tests_dir, guard)
    protected_skipped += py_protected
    for rel in py_all_files:
        if not rel.endswith(".py"):
            continue
        source = safe_read_text(repo_root, rel)
        py_files_scanned += 1
        display_rel = safe_display_path(rel, guard)
        file_marks, file_malformed = _scan_python_test_source(source, rel, display_rel)
        py_marks.update(file_marks)
        py_malformed.extend(file_malformed)

    # 2. Web marks under web/src/**/*.test.*
    web_marks: list[dict[str, Any]] = []
    web_files_scanned = 0
    web_files, web_protected = _walk_safe_files(repo_root, "web/src", guard)
    protected_skipped += web_protected
    for rel in web_files:
        base = rel.rsplit("/", 1)[-1]
        if ".test." not in base:
            continue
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

    ready = py_files_scanned > 0 and total_marks == 0 and malformed_count == 0
    if py_files_scanned == 0:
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


_PG_ANCHORED_INSERT_MIG_RE = re.compile(
    r"\A\s*INSERT\s+INTO\s+(?:spine|\"spine\")\s*\.\s*(?:schema_migrations|\"schema_migrations\")\s*(?P<rest>.*)\Z",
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


def _sql_has_migration_self_record(sql: str, version: str) -> bool:
    """Verify an actual top-level INSERT INTO spine.schema_migrations targeting the `version` column."""
    for code_only, literals in _pg_split_top_level_statements(sql):
        m_ins = _PG_ANCHORED_INSERT_MIG_RE.match(code_only)
        if not m_ins:
            continue
        rest = m_ins.group("rest")
        version_idx = 0
        if rest.startswith("("):
            col_end = _scan_balanced(rest, 0, "(", ")")
            if col_end is None:
                continue
            cols = [
                _pg_normalize_ident(c)
                for c in rest[1 : col_end - 1].split(",")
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

def _extract_card_sha_static(repo_root: pathlib.Path) -> tuple[str | None, str | None]:
    """Require a single unique static 64-hex CARD_SHA256 binding via database_image.database_ref."""
    try:
        src_bytes = safe_read_bytes(repo_root, "evals/run_evals.py")
    except FileNotFoundError:
        return None, "evals/run_evals.py is missing (CARD_SHA256 pin unverifiable)"
    try:
        database_ref = _load_db_image_reader()
        val = database_ref(src_bytes, variable="CARD_SHA256")
    except SyntaxError:
        return None, "evals/run_evals.py has invalid Python syntax"
    except ValueError:
        return None, "evals/run_evals.py must carry one unique static CARD_SHA256 string literal"
    if not re.fullmatch(r"[0-9a-f]{64}", val):
        return None, "evals/run_evals.py CARD_SHA256 must be a static 64-hex string literal"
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
            target_founder_globs = {
                r["glob"]
                for r in target_map["rules"]
                if r["class"] == "WALL-FOUNDER" and not r["retired"]
            }
            # Verify both exact glob preservation AND effective classification (catching earlier shadowing rules)
            # without ever logging or emitting any WALL-FOUNDER glob or synthesized sample path.
            founder_samples_ok = bool(canonical_founder_globs) and canonical_founder_globs.issubset(
                target_founder_globs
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

_HCL_HEREDOC_START_RE = re.compile(r"<<(-)?([A-Za-z_][A-Za-z0-9_]*)[ \t]*(?:\r?\n|\Z)")


def _lex_hcl_strip_comments_strings_heredocs(
    text: str,
) -> tuple[str, dict[str, str], set[str]]:
    """Strip HCL comments (`#`, `//`, `/* */`), heredocs, and string literal interiors.

    Handles nested HCL2 `${...}` and `%{...}` template interpolations (including
    nested quoted strings and comments inside interpolations) so quote-desync
    attacks cannot escape string lexing. Returns `(stripped_hcl, string_map, interp_tokens)`.
    """
    out: list[str] = []
    string_map: dict[str, str] = {}
    interp_tokens: set[str] = set()
    i = 0
    n = len(text)

    def _consume_hcl_string(start: int) -> tuple[int, str, bool]:
        """Consume HCL2 double-quoted string starting at `start` (pointing at `"`)."""
        j = start + 1
        buf: list[str] = []
        has_interp = False
        while j < n:
            c = text[j]
            nxt_c = text[j + 1] if j + 1 < n else ""
            if c == "\\" and j + 1 < n:
                buf.append(nxt_c)
                j += 2
                continue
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
                depth = 1
                j += 2
                while j < n and depth > 0:
                    ic = text[j]
                    inxt = text[j + 1] if j + 1 < n else ""
                    if ic == '"':
                        j, _inner_val, _inner_interp = _consume_hcl_string(j)
                        continue
                    if ic == "/" and inxt == "*":
                        j += 2
                        while j < n:
                            if text[j] == "*" and j + 1 < n and text[j + 1] == "/":
                                j += 2
                                break
                            j += 1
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
                continue
            if c == '"':
                j += 1
                break
            buf.append(c)
            j += 1
        return j, "".join(buf), has_interp

    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""

        # Heredoc `<<EOF ... EOF` or `<<-EOF ... EOF`
        if ch == "<" and nxt == "<":
            m_hd = _HCL_HEREDOC_START_RE.match(text, i)
            if m_hd:
                indented = m_hd.group(1) == "-"
                marker = m_hd.group(2)
                j = m_hd.end()
                out.append(" __HCL_HEREDOC__ \n")
                while j < n:
                    nl = text.find("\n", j)
                    line_end = n if nl < 0 else nl
                    line_txt = text[j:line_end].rstrip("\r")
                    candidate = line_txt.lstrip(" \t") if indented else line_txt
                    j = n if nl < 0 else nl + 1
                    out.append("\n")
                    if candidate == marker:
                        break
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
            while j < n:
                if text[j] == "*" and j + 1 < n and text[j + 1] == "/":
                    j += 2
                    break
                j += 1
            out.append(" ")
            i = j
            continue

        out.append(ch)
        i += 1
    return "".join(out), string_map, interp_tokens


_HCL_VAR_HEADER_RE = re.compile(
    r'\bvariable\s+(?:"(__HCL_STR_\d+__)"|([A-Za-z_][A-Za-z0-9_-]*))\s*\{'
)
_HCL_STR_TOK_RE = re.compile(r'"(__HCL_STR_\d+__)"')
_HCL_VALIDATION_BODY_RE = re.compile(
    r"\A\s*(?:"
    r"condition\s*=\s*var\.gate_a_go\s*!=\s*var\.gate_a_go"
    r"\s+error_message\s*=\s*(?:\"__HCL_STR_\d+__\"|__HCL_HEREDOC__)"
    r"|"
    r"error_message\s*=\s*(?:\"__HCL_STR_\d+__\"|__HCL_HEREDOC__)"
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
            NO template interpolation (`${`/`%{`) in its strings, an intact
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
        other_hcl, other_strings, _other_interp = _lex_hcl_strip_comments_strings_heredocs(
            safe_read_text(repo_root, rel)
        )
        if _hcl_declares_gate_a_go(other_hcl, other_strings):
            return False

    if not has_gate_tf:
        return False

    raw_tf = safe_read_text(repo_root, "infra/gate.tf")
    hcl, string_map, interp_tokens = _lex_hcl_strip_comments_strings_heredocs(raw_tf)
    gate_var_bodies = _hcl_declares_gate_a_go(hcl, string_map)
    if len(gate_var_bodies) != 1 or gate_var_bodies[0] == "<unbalanced>":
        return False
    var_body = gate_var_bodies[0]

    # Fail closed if any string inside variable "gate_a_go" uses `${...}` or `%{...}` interpolation.
    if any(m_tok.group(1) in interp_tokens for m_tok in _HCL_STR_TOK_RE.finditer(var_body)):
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
        for hit in pii.EMAIL.findall(data):
            if not pii.registered_email(hit) and not _is_exempt_email_hit(rel, hit):
                pii_findings.append({"file": display_rel, "kind": "non_fictional_email"})
                break
        for hit in pii.PHONE.findall(data):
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
        except (ValueError, SyntaxError):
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
    except SyntaxError:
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
