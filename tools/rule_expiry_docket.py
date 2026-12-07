#!/usr/bin/env python3
"""Rule-expiry weekly docket CLI (3_Engineering.md §6 OWED; OPERATIONS.md).

Lists expirable rules (machine checks, incident-driven reviewer lines, and
process guards) that have gone past their configured age and landing-count
thresholds (default: > 180 calendar days and >= 200 landings, whichever is
longer per 3_Engineering.md §6) without a catch so their removal can go to
the founder's weekly docket.

Walls (WALL-* in road/path_map.toml; 3_Engineering.md §2), product promises
(3_Engineering.md §7; FLOOR / FLOOR-TEST), and product tests (PRODUCT / TEST)
are not rules in this sense, never expire, and fail closed if a caller tries
to classify them as expirable.

Strictly read-only, pure Python standard library, zero network access.
Exit codes:
  0  computed cleanly (or no due rules when --exit-code is set)
  1  one or more expirable rules are due (only when --exit-code is set)
  2  validation, input, security, or repository inspection error
"""

from __future__ import annotations

import argparse
from collections.abc import Callable
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tomllib
from typing import Any
import unicodedata

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from road import tier  # noqa: E402

SCHEMA_VERSION = 1
DEFAULT_MAX_AGE_DAYS = 180
DEFAULT_MIN_LANDINGS = 200
MAX_INPUT_BYTES = 4 * 1024 * 1024

EXPIRABLE_KINDS = frozenset({"machine_check", "reviewer_line", "process_guard"})
PROTECTED_KINDS = frozenset({"wall", "promise", "product_test"})
ALL_KINDS = EXPIRABLE_KINDS | PROTECTED_KINDS

WALL_CLASSES = frozenset(
    {"WALL-FOUNDER", "WALL-LAW", "WALL-RULE", "WALL-CHECKS", "WALL-WORDS"}
)
PROMISE_CLASSES = frozenset({"FLOOR", "FLOOR-TEST"})
PRODUCT_TEST_CLASSES = frozenset({"PRODUCT", "TEST"})
EXPIRABLE_PATH_CLASSES = frozenset({"TOOL", "PROSE"})
REDACTED_FOUNDER_PATH = "<protected:WALL-FOUNDER>"

_ISO_DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}\Z", re.ASCII)
# Block both C0 (U+0000-U+001F, U+007F) and C1 (U+0080-U+009F, incl. CSI U+009B).
_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f-\x9f]")
_PATHSPEC_WILDCARDS = frozenset("*?[]")
_UNCOMMITTED_BLAME_SHA = "0" * 40

# Patterns are matched against NFKD-normalized, Mn/Cf/ignorable-stripped,
# §->section-expanded, non-alphanumeric-collapsed lowercase ASCII text so
# combining marks, Markdown bold/punctuation, §2/§7, and WALL-* document names
# cannot smuggle protected walls, promises, floors, or Card gates.
_PROMISE_RATIONALE_RE = re.compile(
    r"\b(?:"
    r"card|"
    r"gates?\s*[1-7]|"
    r"promises?|"
    r"floors?\s*(?:test|\d+)|"
    r"policy floors?|"
    r"test policy floors?|"
    r"test appeal permanence|"
    r"test fictional register|"
    r"test schema immutability|"
    r"apply harness|"
    r"product rulings?|"
    r"rulings?\s*\d+|"
    r"section 7"
    r")\b",
    re.ASCII,
)
_WALL_RATIONALE_RE = re.compile(
    r"\b(?:"
    r"his words|"
    r"founder s words|"
    r"ratified word(?:s|ing)|"
    r"founder s ratified|"
    r"hold close|"
    r"the wall|"
    r"walls?\s*(?:founder|law|rule|checks|words|1[0-2]|[1-9])|"
    r"w(?:1[0-2]|[1-9])(?: [1-9])?|"
    r"section 2|"
    r"1 vision md|"
    r"the vision|"
    r"3 engineering md|"
    r"goal md|"
    r"operations md|"
    r"approval md|"
    r"agents md|"
    r"claude md|"
    r"codeowners|"
    r"path map toml|"
    r"attack identity toml|"
    r"approval identity toml|"
    r"prompts ratification|"
    r"a35 ratification|"
    r"a43 panel sentences|"
    r"a44 panel sentences|"
    r"a45 notice templates|"
    r"seated sentences|"
    r"merged floors proposal|"
    r"activation sheet|"
    r"wire gate checklist|"
    r"merged drafts proposal|"
    r"test prompts py|"
    r"test notice templates py|"
    r"test console panel sentences py|"
    r"test console lexicon py|"
    r"check pins py|"
    r"run evals py|"
    r"statespec shards py|"
    r"vitest config|"
    r"founder lane|"
    r"sealed lane|"
    r"dossier|"
    r"crucible answers"
    r")\b",
    re.ASCII,
)

_ALLOWED_REGISTRY_TOP_KEYS = frozenset({"schema_version", "rules"})
_ALLOWED_RULE_KEYS = frozenset(
    {
        "id",
        "kind",
        "path",
        "title",
        "trigger",
        "incident",
        "reason",
        "description",
        "introduced_on",
        "last_catch_on",
        "catch_count",
        "landings_since_reference",
        "measured_cost",
        "how_to_undo",
        "first_recommendation",
        "second_recommendation",
        "notes",
    }
)
_ALL_RULE_TEXT_KEYS = (
    "id",
    "title",
    "trigger",
    "incident",
    "reason",
    "description",
    "notes",
    "measured_cost",
    "how_to_undo",
    "first_recommendation",
    "second_recommendation",
)
_ALLOWED_CATCHES_TOP_KEYS = frozenset({"schema_version", "catches"})
_ALLOWED_CATCH_KEYS = frozenset({"rule_id", "caught_on", "note", "pr"})


class RuleExpiryError(ValueError):
    """Fail-closed validation, schema, path-safety, or inspection error."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise RuleExpiryError(message)


def _has_invisible_format_char(text: str) -> bool:
    for ch in text:
        if unicodedata.category(ch) == "Cf" or tier._IGNORABLE.match(ch):
            return True
    return False


def _strip_invisible_and_control(text: str) -> str:
    cleaned = text.replace("\r", " ").replace("\n", " ").replace("\t", " ")
    out = "".join(
        ch
        for ch in cleaned
        if not _CONTROL_RE.match(ch)
        and unicodedata.category(ch) != "Cf"
        and not tier._IGNORABLE.match(ch)
    )
    return " ".join(out.split())


def _normalize_rationale(text: str) -> str:
    """NFKD + strip Mn/Cf/ignorable + expand § -> 'section ' + collapse non-alnum."""
    expanded = text.replace("\u00a7", " section ")
    nfkd = unicodedata.normalize("NFKD", expanded)
    stripped = "".join(
        ch
        for ch in nfkd
        if unicodedata.category(ch) not in ("Mn", "Cf")
        and not tier._IGNORABLE.match(ch)
    )
    lowered = stripped.casefold()
    collapsed = re.sub(r"[^a-z0-9]+", " ", lowered)
    return " ".join(collapsed.split())


def _require_clean_text(value: Any, *, field: str, max_len: int = 500, allow_empty: bool = False) -> str:
    _require(isinstance(value, str), f"{field} must be a string")
    if not allow_empty:
        _require(bool(_strip_invisible_and_control(value)), f"{field} must contain visible characters")
    _require(len(value) <= max_len, f"{field} exceeds maximum length ({max_len})")
    return value


def _parse_iso_date(value: Any, *, field: str) -> date:
    if type(value) is date:
        return value
    _require(
        isinstance(value, str) and bool(_ISO_DATE_RE.fullmatch(value)),
        f"{field} must be an ASCII ISO-8601 date YYYY-MM-DD",
    )
    year = int(value[0:4])
    month = int(value[5:7])
    day = int(value[8:10])
    try:
        return date(year, month, day)
    except ValueError as exc:
        raise RuleExpiryError(f"{field} is not a valid calendar date: {value}") from exc


def _parse_int(value: Any, *, field: str, minimum: int) -> int:
    _require(type(value) is int and value >= minimum, f"{field} must be an integer >= {minimum}")
    return value


def _safe_classify(rel_path: str, path_map: dict[str, Any]) -> tuple[str, dict[str, Any] | None]:
    try:
        return tier.classify(rel_path, path_map)
    except tier.PortableNameError as exc:
        raise RuleExpiryError(f"path failed portable/writable check: {exc}") from exc


def _safe_fold(rel_path: str) -> str:
    try:
        return tier.fold(rel_path)
    except tier.PortableNameError as exc:
        raise RuleExpiryError(f"path failed portable Unicode fold check: {exc}") from exc


def _validate_rel_path(raw_path: Any, *, field: str = "path") -> str:
    _require(isinstance(raw_path, str) and bool(raw_path), f"{field} must be a non-empty relative path")
    _require(not _CONTROL_RE.search(raw_path), f"{field} contains a control character")
    _require("\\" not in raw_path, f"{field} must use '/' separators")
    _require(not raw_path.startswith("/"), f"{field} must be repo-relative, not absolute")
    _require(not raw_path.endswith("/"), f"{field} must not end with '/'")
    _require(not (len(raw_path) >= 2 and raw_path[1] == ":"), f"{field} must not carry a drive prefix")
    _require(not any(ch in _PATHSPEC_WILDCARDS for ch in raw_path), f"{field} contains disallowed pathspec wildcard")
    segments = raw_path.split("/")
    for seg in segments:
        _require(seg not in ("", ".", ".."), f"{field} contains disallowed traversal or empty segment")
    try:
        tier.require_writable(raw_path)
    except tier.PortableNameError as exc:
        raise RuleExpiryError(f"{field} failed portable/writable path check: {exc}") from exc
    return raw_path


def _is_darwin_system_alias(path: Path) -> bool:
    if sys.platform != "darwin":
        return False
    text = str(path)
    if text not in ("/var", "/tmp", "/etc"):
        return False
    try:
        return os.readlink(path) == f"private{text}"
    except OSError:
        return False


def _reject_path_traversal_and_symlinks(path: Path, *, label: str) -> None:
    """Reject '..' segments and non-OS symlinks anywhere along an external CLI path."""
    _require(".." not in path.parts, f"refusing '..' traversal segment in {label}")
    base = Path(path.anchor) if path.is_absolute() else Path.cwd()
    rel_parts = path.parts[1:] if path.is_absolute() else path.parts
    current = base
    for part in rel_parts:
        if part in ("", "."):
            continue
        current = current / part
        if current.is_symlink() and not _is_darwin_system_alias(current):
            raise RuleExpiryError(f"refusing symbolic link in {label}")


def _check_no_symlink_inside_repo(repo_root: Path, rel_path: str, *, display_label: str | None = None) -> Path:
    """Verify no path component inside repo_root is a symlink and target stays contained."""
    shown = display_label if display_label is not None else rel_path
    current = repo_root
    for segment in rel_path.split("/"):
        current = current / segment
        if current.is_symlink():
            raise RuleExpiryError(f"refusing symbolic link inside repository: {shown}")
    if current.exists():
        resolved = current.resolve(strict=True)
        if not resolved.is_relative_to(repo_root):
            raise RuleExpiryError(f"path escapes repository root: {shown}")
        st = os.lstat(current)
        if stat.S_ISLNK(st.st_mode):
            raise RuleExpiryError(f"refusing symbolic link inside repository: {shown}")
        if not (stat.S_ISREG(st.st_mode) or stat.S_ISDIR(st.st_mode)):
            raise RuleExpiryError(f"refusing non-regular file inside repository: {shown}")
    return current


def _read_regular_file_bytes(path: Path, *, label: str, external_cli_path: bool = False) -> bytes:
    """Read a regular non-symlink file using O_NOFOLLOW | O_NONBLOCK and a strict size bound."""
    if external_cli_path:
        _reject_path_traversal_and_symlinks(path, label=label)
    try:
        if path.is_symlink():
            raise RuleExpiryError(f"refusing symbolic link for {label}")
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        fd = os.open(path, flags)
    except RuleExpiryError:
        raise
    except OSError as exc:
        raise RuleExpiryError(f"cannot open {label}: {exc.strerror or exc}") from exc

    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise RuleExpiryError(f"{label} must be a regular file")
        if st.st_size > MAX_INPUT_BYTES:
            raise RuleExpiryError(f"{label} exceeds size limit ({MAX_INPUT_BYTES} bytes)")
    except BaseException:
        os.close(fd)
        raise

    with os.fdopen(fd, "rb") as fh:
        data = fh.read(MAX_INPUT_BYTES + 1)
    if len(data) > MAX_INPUT_BYTES:
        raise RuleExpiryError(f"{label} exceeds size limit ({MAX_INPUT_BYTES} bytes)")
    return data


def _read_repo_file_text(repo_root: Path, rel_path: str) -> str:
    clean = _validate_rel_path(rel_path)
    target = _check_no_symlink_inside_repo(repo_root, clean)
    raw = _read_regular_file_bytes(target, label=clean)
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise RuleExpiryError(f"{clean} is not valid UTF-8") from exc


def _json_no_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, value in pairs:
        if key in out:
            raise RuleExpiryError(f"duplicate JSON key: {key!r}")
        out[key] = value
    return out


def _load_structured_file(path: Path | str, *, label: str) -> dict[str, Any]:
    if isinstance(path, str):
        _require(bool(_strip_invisible_and_control(path)), f"{label} path must be non-empty")
    file_path = Path(path)
    raw = _read_regular_file_bytes(file_path, label=label, external_cli_path=True)
    suffix = file_path.suffix.lower()
    if suffix == ".json":
        try:
            loaded = json.loads(raw.decode("utf-8"), object_pairs_hook=_json_no_duplicate_keys)
        except RuleExpiryError:
            raise
        except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
            raise RuleExpiryError(f"invalid JSON in {label}: {exc}") from exc
    elif suffix == ".toml":
        try:
            loaded = tomllib.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, tomllib.TOMLDecodeError, RecursionError) as exc:
            raise RuleExpiryError(f"invalid TOML in {label}: {exc}") from exc
    else:
        raise RuleExpiryError(f"{label} must have a .json or .toml suffix")
    _require(isinstance(loaded, dict), f"{label} root must be an object/table")
    return loaded


def _resolve_repo_root(repo: Path | str) -> Path:
    if isinstance(repo, str):
        _require(bool(_strip_invisible_and_control(repo)), "--repo must be a non-empty directory path")
    repo_path = Path(repo)
    _require(bool(str(repo_path)), "--repo must be a non-empty directory path")
    _reject_path_traversal_and_symlinks(repo_path, label="--repo")
    if not repo_path.exists() or not repo_path.is_dir():
        raise RuleExpiryError("repository path does not exist or is not a directory")
    return repo_path.resolve(strict=True)


def _load_path_map(repo_root: Path) -> dict[str, Any]:
    map_rel = "road/path_map.toml"
    map_path = _check_no_symlink_inside_repo(repo_root, map_rel)
    _read_regular_file_bytes(map_path, label=map_rel)
    try:
        loaded = tier.load_map(str(map_path))
    except Exception as exc:
        raise RuleExpiryError(f"cannot load {map_rel}: {exc}") from exc

    # Precompile case-insensitive regexes for ALL rules AND folder prefixes of
    # non-expirable /** globs (e.g., tools/landing from tools/landing/**) (P0-2, P1-5).
    folded_rules: list[tuple[str, re.Pattern[str]]] = []
    wall_doc_tokens: set[str] = set()
    promise_doc_tokens: set[str] = set()
    for r in loaded["rules"]:
        klass = r["class"]
        glob = r["glob"]
        folded_rules.append((klass, tier._glob_re(glob, True)))
        if klass not in EXPIRABLE_PATH_CLASSES and glob.endswith("/**"):
            folder_glob = glob[:-3]
            if folder_glob:
                folded_rules.append((klass, tier._glob_re(folder_glob, True)))
        # Collect concrete non-wildcard WALL-* and FLOOR/FLOOR-TEST document names from path_map.toml
        # (excluding REVIEW.md itself, which expirable reviewer_line rules legitimately reference).
        if not any(ch in "*?[]" for ch in glob):
            basename = glob.rsplit("/", 1)[-1]
            if basename != "REVIEW.md":
                token = _normalize_rationale(basename)
                if len(token) >= 6:
                    if klass in WALL_CLASSES:
                        wall_doc_tokens.add(token)
                    elif klass in PROMISE_CLASSES:
                        promise_doc_tokens.add(token)
    loaded["folded_rules"] = folded_rules
    loaded["wall_doc_re"] = (
        re.compile(
            r"\b(?:" + "|".join(re.escape(tok) for tok in sorted(wall_doc_tokens)) + r")\b",
            re.ASCII,
        )
        if wall_doc_tokens
        else None
    )
    loaded["promise_doc_re"] = (
        re.compile(
            r"\b(?:" + "|".join(re.escape(tok) for tok in sorted(promise_doc_tokens)) + r")\b",
            re.ASCII,
        )
        if promise_doc_tokens
        else None
    )
    return loaded


def _git_env() -> dict[str, str]:
    env = dict(os.environ)
    env["GIT_NO_LAZY_FETCH"] = "1"
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GIT_LITERAL_PATHSPECS"] = "1"
    return env


def _run_git(repo_root: Path, args: list[str]) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            ["git", "-C", str(repo_root), *args],
            env=_git_env(),
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as exc:
        raise RuleExpiryError(f"cannot execute git: {exc.strerror or exc}") from exc


def _require_git_toplevel(repo_root: Path) -> None:
    """Verify repo_root is a self-contained git repository root (no .git symlink or external gitdir)."""
    dot_git = repo_root / ".git"
    if dot_git.is_symlink():
        raise RuleExpiryError("refusing symbolic link at .git")
    proc = _run_git(repo_root, ["rev-parse", "--show-toplevel"])
    if proc.returncode != 0:
        raise RuleExpiryError(
            f"git repository check failed: {proc.stderr.strip() or proc.returncode}"
        )
    raw_top = proc.stdout.strip()
    _require(bool(raw_top), "git rev-parse --show-toplevel returned empty output")
    try:
        toplevel = Path(raw_top).resolve(strict=True)
    except OSError as exc:
        raise RuleExpiryError(f"cannot resolve git toplevel: {exc}") from exc
    if toplevel != repo_root:
        raise RuleExpiryError(
            "repository path is not a git repository root (refusing to read enclosing parent repository)"
        )
    for flag in ("--git-dir", "--git-common-dir"):
        dir_proc = _run_git(repo_root, ["rev-parse", "--path-format=absolute", flag])
        if dir_proc.returncode != 0 or not dir_proc.stdout.strip():
            raise RuleExpiryError(f"git rev-parse {flag} failed")
        try:
            resolved_git_dir = Path(dir_proc.stdout.strip()).resolve(strict=True)
        except OSError as exc:
            raise RuleExpiryError(f"cannot resolve git {flag}: {exc}") from exc
        if not resolved_git_dir.is_relative_to(repo_root):
            raise RuleExpiryError(
                f"git metadata directory ({flag}) escapes repository root"
            )


def _require_non_shallow_repo(repo_root: Path) -> None:
    _require_git_toplevel(repo_root)
    proc = _run_git(repo_root, ["rev-parse", "--is-shallow-repository"])
    if proc.returncode != 0:
        raise RuleExpiryError(
            f"git repository check failed: {proc.stderr.strip() or proc.returncode}"
        )
    answer = proc.stdout.strip().lower()
    if answer == "true":
        raise RuleExpiryError("cannot derive git dates or landing counts from a shallow clone")
    if answer != "false":
        raise RuleExpiryError("unexpected response from git rev-parse --is-shallow-repository")


def _is_partial_clone(repo_root: Path) -> bool:
    """Detect any promisor/partial clone generically across all remote names."""
    promisor = _run_git(repo_root, ["config", "--get-regexp", r"^remote\..*\.promisor$"])
    if promisor.returncode == 0:
        for line in promisor.stdout.splitlines():
            parts = line.strip().split()
            if len(parts) >= 2 and parts[-1].lower() == "true":
                return True
    partial_ext = _run_git(repo_root, ["config", "--get", "extensions.partialclone"])
    if partial_ext.returncode == 0 and bool(_strip_invisible_and_control(partial_ext.stdout)):
        return True
    return False


def _git_introduced_on(repo_root: Path, rel_path: str) -> date:
    """Derive latest UTC addition date of rel_path from offline git commit metadata."""
    clean = _validate_rel_path(rel_path)
    target = _check_no_symlink_inside_repo(repo_root, clean)
    if target.exists():
        st = os.lstat(target)
        if not stat.S_ISREG(st.st_mode):
            raise RuleExpiryError(f"cannot derive introduction date for non-regular path: {clean}")
    _require_non_shallow_repo(repo_root)
    proc = _run_git(
        repo_root,
        [
            "log",
            "--diff-filter=A",
            "--no-renames",
            "--reverse",
            "--format=%cI",
            "--",
            clean,
        ],
    )
    if proc.returncode != 0:
        raise RuleExpiryError(f"git log failed for {clean}: {proc.stderr.strip() or proc.returncode}")
    lines = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    if not lines:
        raise RuleExpiryError(f"no git introduction commit found for {clean}")
    # Take lines[-1] (LATEST addition commit) so deleted-then-re-added scripts are not backdated (P1-2).
    try:
        moment = datetime.fromisoformat(lines[-1])
    except ValueError as exc:
        raise RuleExpiryError(f"unparseable git timestamp for {clean}") from exc
    if moment.tzinfo is None:
        raise RuleExpiryError(f"git timestamp missing timezone offset for {clean}")
    return moment.astimezone(timezone.utc).date()


def _git_row_introduced_on(repo_root: Path, rel_path: str, lineno: int) -> date:
    """Derive per-row UTC commit date via offline git blame; fail closed on partial/uncommitted state."""
    clean = _validate_rel_path(rel_path)
    _check_no_symlink_inside_repo(repo_root, clean)
    _require_non_shallow_repo(repo_root)
    if _is_partial_clone(repo_root):
        raise RuleExpiryError(
            f"cannot derive per-row git blame date for {clean}:{lineno} in a partial/blobless clone "
            "(full local blob history is required; never fabricating file-birth dates)"
        )
    proc = _run_git(
        repo_root,
        ["blame", "--porcelain", "-L", f"{lineno},{lineno}", "--", clean],
    )
    if proc.returncode != 0:
        raise RuleExpiryError(
            f"git blame failed for {clean}:{lineno}: {proc.stderr.strip() or proc.returncode}"
        )
    out_lines = proc.stdout.splitlines()
    _require(bool(out_lines), f"git blame returned empty output for {clean}:{lineno}")
    first_tokens = out_lines[0].split()
    _require(bool(first_tokens), f"malformed git blame header for {clean}:{lineno}")
    commit_sha = first_tokens[0]
    if commit_sha == _UNCOMMITTED_BLAME_SHA:
        raise RuleExpiryError(
            f"{clean}:{lineno} has uncommitted working-tree changes; commit before evaluating rule expiry"
        )
    for line in out_lines:
        if line.startswith("committer-time "):
            raw_ts = line.split(" ", 1)[1].strip()
            if raw_ts.isascii() and raw_ts.isdigit():
                return datetime.fromtimestamp(int(raw_ts), tz=timezone.utc).date()
    raise RuleExpiryError(f"git blame output missing committer-time for {clean}:{lineno}")


def _git_landings_since(repo_root: Path, reference_date: date, as_of: date) -> int:
    """Count first-parent commits strictly after reference_date through end of as_of (UTC)."""
    _require_non_shallow_repo(repo_root)
    try:
        next_day = reference_date + timedelta(days=1)
    except OverflowError as exc:
        raise RuleExpiryError(
            f"reference_date ({reference_date.isoformat()}) overflows supported date range for landing calculation"
        ) from exc
    # Compute exact UTC epoch bounds in Python so dates >= 2100-01-01 (including 9999-12-31)
    # are counted accurately instead of hitting git's --before ISO year limit (P1-2).
    after_ts = int(datetime(next_day.year, next_day.month, next_day.day, 0, 0, 0, tzinfo=timezone.utc).timestamp())
    before_ts = int(datetime(as_of.year, as_of.month, as_of.day, 23, 59, 59, tzinfo=timezone.utc).timestamp())
    proc = _run_git(repo_root, ["log", "--first-parent", "--format=%ct", "HEAD"])
    if proc.returncode != 0:
        raise RuleExpiryError("could not determine landing count from git history")
    count = 0
    for line in proc.stdout.splitlines():
        raw = line.strip()
        if not raw:
            continue
        if not (raw.isascii() and (raw.isdigit() or (raw.startswith("-") and raw[1:].isdigit()))):
            raise RuleExpiryError("unparseable commit timestamp from git log")
        ts = int(raw)
        if after_ts <= ts <= before_ts:
            count += 1
    return count


def _classify_reviewer_rationale(text: str, path_map: dict[str, Any] | None = None) -> str | None:
    """Return 'promise' or 'wall' if normalized text cites a non-expiring protection."""
    normalized = _normalize_rationale(text)
    if _PROMISE_RATIONALE_RE.search(normalized):
        return "promise"
    if _WALL_RATIONALE_RE.search(normalized):
        return "wall"
    if path_map is not None:
        promise_doc_re = path_map.get("promise_doc_re")
        if promise_doc_re is not None and promise_doc_re.search(normalized):
            return "promise"
        wall_doc_re = path_map.get("wall_doc_re")
        if wall_doc_re is not None and wall_doc_re.search(normalized):
            return "wall"
    return None


def _split_gfm_table_row(line: str) -> list[str] | None:
    """Split a GFM pipe table row respecting backslash parity (\\| vs \\\\|) and inline backticks."""
    s = line.strip()
    if not s or "|" not in s:
        return None
    if s.startswith("|"):
        s = s[1:]

    # Track whether the row terminates with an unescaped trailing pipe so we drop only
    # the synthetic empty cell after the closing delimiter while preserving \\| parity.
    trailing_unescaped_pipe = False
    if s.endswith("|"):
        bs = 0
        idx = len(s) - 2
        while idx >= 0 and s[idx] == "\\":
            bs += 1
            idx -= 1
        trailing_unescaped_pipe = (bs % 2 == 0)

    cells: list[str] = []
    buf: list[str] = []
    i = 0
    n = len(s)
    code_fence = 0  # 0 when outside inline code span; >0 equals opening backtick run length

    while i < n:
        ch = s[i]
        if ch == "`":
            j = i
            while j < n and s[j] == "`":
                j += 1
            run_len = j - i
            if code_fence == 0:
                k = j
                matched = False
                while k < n:
                    if s[k] == "`":
                        m = k
                        while m < n and s[m] == "`":
                            m += 1
                        if m - k == run_len:
                            matched = True
                            break
                        k = m
                    else:
                        k += 1
                if matched:
                    code_fence = run_len
            elif run_len == code_fence:
                code_fence = 0
            buf.append(s[i:j])
            i = j
            continue

        if ch == "\\":
            j = i
            while j < n and s[j] == "\\":
                j += 1
            bs = j - i
            if j < n and s[j] == "|":
                buf.append("\\" * (bs // 2))
                if bs % 2 == 1:
                    buf.append("|")
                elif code_fence == 0:
                    cells.append("".join(buf).strip())
                    buf = []
                else:
                    buf.append("|")
                i = j + 1
                continue
            # CommonMark §2.4 / §6.1 (P1-3): outside a code span, an odd run of backslashes
            # escapes the immediately following backtick so it does NOT open a code span;
            # an even run leaves the backtick unescaped. Inside a code span, backslashes do
            # not escape closing backticks.
            if code_fence == 0 and j < n and s[j] == "`" and bs % 2 == 1:
                buf.append(s[i : j + 1])
                i = j + 1
                continue
            buf.append(s[i:j])
            i = j
            continue

        if ch == "|" and code_fence == 0:
            cells.append("".join(buf).strip())
            buf = []
            i += 1
            continue

        buf.append(ch)
        i += 1

    if trailing_unescaped_pipe and not "".join(buf).strip():
        return cells
    cells.append("".join(buf).strip())
    return cells


def _is_gfm_separator_row(cells: list[str]) -> bool:
    return bool(cells) and all(bool(re.fullmatch(r":?-{1,}:?", cell)) for cell in cells)


def _fence_open(line: str) -> tuple[str, int] | None:
    m = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
    if not m:
        return None
    fence = m.group(1)
    # Per CommonMark §4.5, backtick info strings cannot contain backticks.
    if fence[0] == "`" and "`" in line[m.end():]:
        return None
    return fence[0], len(fence)


def _fence_close(line: str, fence_char: str, fence_len: int) -> bool:
    m = re.match(rf"^ {{0,3}}{re.escape(fence_char)}{{{fence_len},}}[ \t]*\Z", line)
    return bool(m)


_ATX_HEADING_RE = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+|$)")


def _atx_heading_text(line: str) -> tuple[int, str] | None:
    """Parse a CommonMark §4.2 ATX heading (0..3 leading spaces, 1..6 '#', space/tab/EOL)."""
    m = _ATX_HEADING_RE.match(line)
    if not m:
        return None
    level = len(m.group(1))
    rest = line[m.end():].strip(" \t")
    rest = re.sub(r"(?:^|[ \t])#+[ \t]*\Z", "", rest).strip(" \t")
    return level, rest


def _is_indented_code_line(line: str) -> bool:
    """Return True if line is indented >= 4 columns (spaces or tab expansion; CommonMark §4.4)."""
    if not line or not line.strip(" \t"):
        return False
    cols = 0
    for ch in line:
        if ch == " ":
            cols += 1
        elif ch == "\t":
            cols += 4 - (cols % 4)
        else:
            break
        if cols >= 4:
            return True
    return False


def _parse_markdown_table_rows_with_lines(
    lines: list[str],
    start_idx: int,
    *,
    rel_path: str,
    expected_cols: int | None = None,
) -> list[tuple[int, list[str]]]:
    """Parse first GFM table after start_idx, skipping fenced/indented code blocks and failing closed on bad widths."""
    rows: list[tuple[int, list[str]]] = []
    in_fence: tuple[str, int] | None = None
    in_table = False
    header_cols: int | None = None

    i = start_idx
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()

        if in_fence is not None:
            if _fence_close(line, in_fence[0], in_fence[1]):
                in_fence = None
            i += 1
            continue

        opened = _fence_open(line)
        if opened is not None:
            if in_table:
                break
            in_fence = opened
            i += 1
            continue

        if not stripped:
            if in_table:
                break
            i += 1
            continue

        if _is_indented_code_line(line):
            if in_table:
                break
            i += 1
            continue

        if _atx_heading_text(line) is not None:
            break

        if not in_table:
            if "|" in stripped and i + 1 < n and not _is_indented_code_line(lines[i + 1]):
                header_cells = _split_gfm_table_row(line)
                sep_cells = _split_gfm_table_row(lines[i + 1])
                if (
                    header_cells is not None
                    and sep_cells is not None
                    and len(header_cells) == len(sep_cells)
                    and _is_gfm_separator_row(sep_cells)
                ):
                    header_cols = len(header_cells)
                    if expected_cols is not None and header_cols != expected_cols:
                        raise RuleExpiryError(
                            f"malformed Markdown table header at {rel_path}:{i + 1}: "
                            f"expected {expected_cols} columns, got {header_cols}"
                        )
                    in_table = True
                    i += 2
                    continue
            i += 1
            continue

        # Inside table body: every pipe-bearing line is a data row; enforce column count.
        if "|" not in stripped:
            break
        row_cells = _split_gfm_table_row(line)
        assert row_cells is not None and header_cols is not None
        if len(row_cells) != header_cols:
            raise RuleExpiryError(
                f"malformed Markdown table row at {rel_path}:{i + 1}: "
                f"expected {header_cols} columns, got {len(row_cells)}"
            )
        rows.append((i + 1, row_cells))
        i += 1

    return rows


def _truncate_text(text: str, limit: int = 120) -> str:
    clean = " ".join(text.split())
    if len(clean) <= limit:
        return clean
    cut = clean[: limit - 3].rsplit(" ", 1)[0].rstrip(" ,;:")
    return (cut or clean[: limit - 3]) + "..."


def _optional_text(raw: dict[str, Any], key: str, *, rule_id: str, default: str) -> str:
    value = raw.get(key)
    if value is None:
        return default
    cleaned = _require_clean_text(value, field=f"rule '{rule_id}'.{key}", max_len=500, allow_empty=True)
    return cleaned if _strip_invisible_and_control(cleaned) else default


def _discover_tool_check_paths(
    repo_root: Path,
    base_rel: str,
    *,
    recursive: bool,
    path_map: dict[str, Any],
) -> list[str]:
    """Safely discover regular check_*.py files under base_rel without following symlinks."""
    base_path = repo_root / base_rel
    base_klass, _ = _safe_classify(base_rel, path_map)
    base_display = REDACTED_FOUNDER_PATH if base_klass == "WALL-FOUNDER" else base_rel
    if base_path.is_symlink():
        raise RuleExpiryError(f"refusing symbolic link inside repository: {base_display}")
    if not base_path.exists() or not base_path.is_dir():
        return []

    found: list[str] = []

    def _walk(dir_path: Path, dir_rel: str) -> None:
        for entry in sorted(dir_path.iterdir(), key=lambda p: p.name):
            rel = f"{dir_rel}/{entry.name}"
            klass, _ = _safe_classify(rel, path_map)
            display_label = REDACTED_FOUNDER_PATH if klass == "WALL-FOUNDER" else rel
            st = os.lstat(entry)
            if stat.S_ISLNK(st.st_mode):
                if entry.name.startswith("check_") and entry.name.endswith(".py"):
                    raise RuleExpiryError(f"refusing symbolic link inside repository: {display_label}")
                if recursive and entry.is_dir():
                    raise RuleExpiryError(f"refusing symbolic link directory inside repository: {display_label}")
                continue
            if stat.S_ISDIR(st.st_mode):
                if entry.name == "__pycache__":
                    continue
                if recursive:
                    _walk(entry, rel)
                continue
            if not stat.S_ISREG(st.st_mode):
                continue
            if not (entry.name.startswith("check_") and entry.name.endswith(".py")):
                continue
            _check_no_symlink_inside_repo(repo_root, rel, display_label=display_label)
            if klass not in EXPIRABLE_PATH_CLASSES:
                continue
            if _folded_non_expirable_match(rel, path_map) is not None:
                continue
            found.append(rel)

    _walk(base_path, base_rel)
    return found


def _iter_unfenced_lines(lines: list[str]) -> list[tuple[int, str]]:
    """Return (index, line) pairs strictly outside fenced code blocks (P0-1)."""
    out: list[tuple[int, str]] = []
    in_fence: tuple[str, int] | None = None
    for idx, line in enumerate(lines):
        if in_fence is not None:
            if _fence_close(line, in_fence[0], in_fence[1]):
                in_fence = None
            continue
        opened = _fence_open(line)
        if opened is not None:
            in_fence = opened
            continue
        out.append((idx, line))
    return out


def discover_repo_rules(repo_root: Path, path_map: dict[str, Any]) -> list[dict[str, Any]]:
    """Derive expirable rules and protected non-expiring inventory from repository files."""
    rules: list[dict[str, Any]] = []

    # 1. Protected path-map entries: WALL-*, FLOOR / FLOOR-TEST, PRODUCT / TEST.
    for idx, entry in enumerate(path_map["rules"], 1):
        klass = entry["class"]
        glob = entry["glob"]
        if klass in WALL_CLASSES:
            safe_glob = "<founder-wall-pattern>" if klass == "WALL-FOUNDER" else glob
            rules.append(
                {
                    "id": f"path-map:wall-{idx:03d}",
                    "kind": "wall",
                    "title": f"{klass}: {safe_glob}",
                    "reason": f"road/path_map.toml class {klass}",
                }
            )
        elif klass in PROMISE_CLASSES:
            rules.append(
                {
                    "id": f"path-map:promise-{idx:03d}",
                    "kind": "promise",
                    "title": f"{klass}: {glob}",
                    "reason": f"road/path_map.toml class {klass}",
                }
            )
        elif klass in PRODUCT_TEST_CLASSES:
            rules.append(
                {
                    "id": f"path-map:product-test-{idx:03d}",
                    "kind": "product_test",
                    "title": f"{klass}: {glob}",
                    "reason": f"road/path_map.toml class {klass}",
                }
            )

    # 2. Protected walls (§2) and promises (§7) from 3_Engineering.md (skipping fenced/indented code blocks).
    eng_path = repo_root / "3_Engineering.md"
    if eng_path.is_symlink():
        raise RuleExpiryError("refusing symbolic link inside repository: 3_Engineering.md")
    if eng_path.exists():
        eng_lines = _read_repo_file_text(repo_root, "3_Engineering.md").splitlines()
        for idx, line in _iter_unfenced_lines(eng_lines):
            heading = _atx_heading_text(line)
            if heading == (2, "2. The walls"):
                for _lineno, row in _parse_markdown_table_rows_with_lines(
                    eng_lines, idx + 1, rel_path="3_Engineering.md"
                ):
                    if len(row) >= 2 and row[0].isascii() and row[0].isdigit():
                        rules.append(
                            {
                                "id": f"law:wall-{int(row[0]):02d}",
                                "kind": "wall",
                                "path": "3_Engineering.md",
                                "title": _truncate_text(row[1], 120),
                                "reason": "3_Engineering.md section 2 wall",
                            }
                        )
            elif heading == (2, "7. The product's promises, and what keeps each"):
                for p_idx, (_lineno, row) in enumerate(
                    _parse_markdown_table_rows_with_lines(
                        eng_lines, idx + 1, rel_path="3_Engineering.md"
                    ),
                    1,
                ):
                    if len(row) >= 2 and row[0]:
                        rules.append(
                            {
                                "id": f"law:promise-{p_idx:02d}",
                                "kind": "promise",
                                "path": "3_Engineering.md",
                                "title": _truncate_text(row[0], 120),
                                "reason": "3_Engineering.md section 7 promise",
                            }
                        )

    # 3. REVIEW.md trigger table: GFM pipe-aware parse, skipping fenced/indented headings/blocks,
    #    full-row protection scan, stable content-hash IDs, per-row git blame dates.
    review_path = repo_root / "REVIEW.md"
    if review_path.is_symlink():
        raise RuleExpiryError("refusing symbolic link inside repository: REVIEW.md")
    if review_path.exists():
        review_lines = _read_repo_file_text(repo_root, "REVIEW.md").splitlines()
        for idx, line in _iter_unfenced_lines(review_lines):
            if _atx_heading_text(line) == (2, "Lines that fire only when a change touches their subject"):
                seen_review_digests: set[str] = set()
                for lineno, row in _parse_markdown_table_rows_with_lines(
                    review_lines, idx + 1, rel_path="REVIEW.md", expected_cols=3
                ):
                    trigger, ask, why = row[0], row[1], row[2]
                    canonical_trigger = " ".join(trigger.split())
                    digest = hashlib.sha256(canonical_trigger.encode("utf-8")).hexdigest()[:12]
                    if digest in seen_review_digests:
                        pair_key = f"{canonical_trigger}\n{' '.join(ask.split())}"
                        digest = hashlib.sha256(pair_key.encode("utf-8")).hexdigest()[:12]
                    seen_review_digests.add(digest)
                    protected_kind = _classify_reviewer_rationale(" ".join(row), path_map)
                    if protected_kind is not None:
                        rules.append(
                            {
                                "id": f"review-protected:{digest}",
                                "kind": protected_kind,
                                "path": "REVIEW.md",
                                "title": _truncate_text(trigger, 120),
                                "trigger": _truncate_text(trigger, 240),
                                "reason": _truncate_text(why, 240),
                            }
                        )
                    else:
                        row_intro = _git_row_introduced_on(repo_root, "REVIEW.md", lineno).isoformat()
                        rules.append(
                            {
                                "id": f"review-line:{digest}",
                                "kind": "reviewer_line",
                                "path": "REVIEW.md",
                                "title": _truncate_text(trigger, 120),
                                "trigger": _truncate_text(trigger, 240),
                                "incident": _truncate_text(why, 240),
                                "introduced_on": row_intro,
                                "measured_cost": "reviewer attention when trigger matches diff",
                                "how_to_undo": "git revert the REVIEW.md line-removal commit",
                                "first_recommendation": "Remove reviewer line from REVIEW.md table",
                                "second_recommendation": "Retain line for one more review cycle with catch tracking",
                            }
                        )
                break

    # 4. Complete TOOL check surface discovery: tools/**/check_*.py, crucible/check_*.py,
    #    scripts/**/check_*.py (P1-2).
    discovered_tool_checks: list[str] = []
    discovered_tool_checks.extend(
        _discover_tool_check_paths(repo_root, "tools", recursive=True, path_map=path_map)
    )
    discovered_tool_checks.extend(
        _discover_tool_check_paths(repo_root, "crucible", recursive=False, path_map=path_map)
    )
    discovered_tool_checks.extend(
        _discover_tool_check_paths(repo_root, "scripts", recursive=True, path_map=path_map)
    )
    for rel in sorted(discovered_tool_checks):
        intro = _git_introduced_on(repo_root, rel).isoformat()
        rules.append(
            {
                "id": f"tool-check:{rel}",
                "kind": "machine_check",
                "path": rel,
                "title": f"Tool check script: {rel}",
                "introduced_on": intro,
                "measured_cost": "manual / CI run time of tool script",
                "how_to_undo": f"git revert removal of {rel}",
                "first_recommendation": f"Archive or remove {rel} via PR",
                "second_recommendation": f"Keep {rel} in watch-only mode with explicit catch log",
            }
        )

    return rules


def _load_registry_rules(registry_path: Path | str) -> list[dict[str, Any]]:
    data = _load_structured_file(registry_path, label="registry")
    unknown_top = sorted(set(data) - _ALLOWED_REGISTRY_TOP_KEYS)
    _require(not unknown_top, f"registry contains unknown top-level keys: {unknown_top}")
    if "schema_version" in data:
        _require(
            type(data["schema_version"]) is int and data["schema_version"] == SCHEMA_VERSION,
            f"registry schema_version must be {SCHEMA_VERSION}",
        )
    raw_rules = data.get("rules")
    _require(isinstance(raw_rules, list), "registry must contain a 'rules' list")
    out: list[dict[str, Any]] = []
    for idx, item in enumerate(raw_rules):
        _require(isinstance(item, dict), f"registry rule at index {idx} must be an object")
        unknown_keys = sorted(set(item) - _ALLOWED_RULE_KEYS)
        _require(not unknown_keys, f"registry rule at index {idx} contains unknown keys: {unknown_keys}")
        out.append(dict(item))
    return out


def _load_catches(catches_path: Path | str) -> dict[str, list[dict[str, Any]]]:
    data = _load_structured_file(catches_path, label="catches")
    unknown_top = sorted(set(data) - _ALLOWED_CATCHES_TOP_KEYS)
    _require(not unknown_top, f"catches contains unknown top-level keys: {unknown_top}")
    if "schema_version" in data:
        _require(
            type(data["schema_version"]) is int and data["schema_version"] == SCHEMA_VERSION,
            f"catches schema_version must be {SCHEMA_VERSION}",
        )
    raw_catches = data.get("catches")
    _require(isinstance(raw_catches, list), "catches must contain a 'catches' list")
    grouped: dict[str, list[dict[str, Any]]] = {}
    for idx, item in enumerate(raw_catches):
        _require(isinstance(item, dict), f"catch entry at index {idx} must be an object")
        unknown_keys = sorted(set(item) - _ALLOWED_CATCH_KEYS)
        _require(not unknown_keys, f"catch entry at index {idx} contains unknown keys: {unknown_keys}")
        rule_id = _require_clean_text(item.get("rule_id"), field=f"catches[{idx}].rule_id", max_len=120)
        _require(not _CONTROL_RE.search(rule_id), f"catches[{idx}].rule_id contains a control character")
        caught_on = _parse_iso_date(item.get("caught_on"), field=f"catches[{idx}].caught_on")
        note = ""
        if "note" in item and item["note"] is not None:
            note = _require_clean_text(item["note"], field=f"catches[{idx}].note", max_len=500, allow_empty=True)
        if "pr" in item and item["pr"] is not None:
            pr_val = item["pr"]
            _require(
                (type(pr_val) is int and pr_val >= 1)
                or (
                    isinstance(pr_val, str)
                    and bool(_strip_invisible_and_control(pr_val))
                    and len(pr_val) <= 40
                ),
                f"catches[{idx}].pr must be a positive integer or visible short string",
            )
        grouped.setdefault(rule_id, []).append({"caught_on": caught_on, "note": note})
    return grouped


def _folded_non_expirable_match(clean_path: str, path_map: dict[str, Any]) -> str | None:
    """Match folded path case-insensitively against ALL path-map rules & folder prefixes (P0-2, P1-5)."""
    folded = _safe_fold(clean_path)
    for klass, regex in path_map["folded_rules"]:
        if klass not in EXPIRABLE_PATH_CLASSES and regex.fullmatch(folded):
            return klass
    return None


def _enforce_path_protection(
    *,
    rule_id: str,
    kind: str,
    rel_path: str | None,
    repo_root: Path,
    path_map: dict[str, Any],
    rationale_text: str,
) -> tuple[str | None, str | None]:
    """Validate path safety and refuse any attempt to mark a wall, promise, or product test expirable."""
    if kind == "machine_check":
        _require(rel_path is not None, f"rule '{rule_id}' of kind 'machine_check' requires a repo-relative path")

    path_class: str | None = None
    safe_path = rel_path
    if rel_path is not None:
        clean_path = _validate_rel_path(rel_path, field=f"rule '{rule_id}'.path")
        # Classify BEFORE any filesystem inspection or path-echoing error so WALL-FOUNDER never leaks (P0-1).
        path_class, _ = _safe_classify(clean_path, path_map)
        display_path = REDACTED_FOUNDER_PATH if path_class == "WALL-FOUNDER" else clean_path
        safe_path = display_path if (kind in PROTECTED_KINDS and path_class == "WALL-FOUNDER") else clean_path

        if kind in EXPIRABLE_KINDS and _has_invisible_format_char(clean_path):
            raise RuleExpiryError(
                f"rule '{rule_id}': path contains disallowed Unicode format/ignorable character: {display_path}"
            )

        if kind in ("machine_check", "process_guard"):
            if path_class == "WALL-FOUNDER":
                raise RuleExpiryError(
                    f"rule '{rule_id}': cannot classify WALL-FOUNDER path as an expirable rule"
                )
            if path_class in WALL_CLASSES:
                raise RuleExpiryError(
                    f"rule '{rule_id}': cannot classify wall path ({path_class}) as an expirable rule: {display_path}"
                )
            if path_class in PROMISE_CLASSES:
                raise RuleExpiryError(
                    f"rule '{rule_id}': cannot classify promise/floor path ({path_class}) "
                    f"as an expirable rule: {display_path}"
                )
            if path_class in PRODUCT_TEST_CLASSES:
                raise RuleExpiryError(
                    f"rule '{rule_id}': cannot classify product/test path ({path_class}) "
                    f"as an expirable rule: {display_path}"
                )
            if path_class not in EXPIRABLE_PATH_CLASSES:
                raise RuleExpiryError(
                    f"rule '{rule_id}': path class {path_class} is not eligible for expirable rules: {display_path}"
                )
            folded_hit = _folded_non_expirable_match(clean_path, path_map)
            if folded_hit is not None:
                if folded_hit == "WALL-FOUNDER":
                    raise RuleExpiryError(
                        f"rule '{rule_id}': cannot classify WALL-FOUNDER path as an expirable rule"
                    )
                raise RuleExpiryError(
                    f"rule '{rule_id}': folded path matches non-expirable class {folded_hit}: {display_path}"
                )
        elif kind == "reviewer_line":
            if path_class == "WALL-FOUNDER":
                raise RuleExpiryError(
                    f"rule '{rule_id}': cannot classify WALL-FOUNDER path as an expirable rule"
                )
            _require(
                clean_path == "REVIEW.md",
                f"rule '{rule_id}': reviewer_line path must be 'REVIEW.md', got '{display_path}'",
            )

        target = _check_no_symlink_inside_repo(repo_root, clean_path, display_label=display_path)
        if kind == "machine_check" and target.exists():
            st = os.lstat(target)
            if not stat.S_ISREG(st.st_mode):
                raise RuleExpiryError(
                    f"rule '{rule_id}': machine_check path must be a regular file, not a directory: {display_path}"
                )

    if kind in EXPIRABLE_KINDS:
        protected_reason = _classify_reviewer_rationale(rationale_text, path_map)
        if protected_reason is not None:
            raise RuleExpiryError(
                f"rule '{rule_id}': {kind} cites a protected {protected_reason} and cannot expire"
            )

    return safe_path, path_class


def build_docket(
    *,
    repo: Path | str,
    as_of: date,
    registry_path: Path | str | None = None,
    catches_path: Path | str | None = None,
    max_age_days: int = DEFAULT_MAX_AGE_DAYS,
    min_landings: int = DEFAULT_MIN_LANDINGS,
    git_dates: bool = False,
) -> dict[str, Any]:
    """Evaluate expirable rules and protected inventory deterministically as of `as_of`."""
    _require(isinstance(as_of, date) and not isinstance(as_of, datetime), "as_of must be a datetime.date")
    _parse_int(max_age_days, field="max_age_days", minimum=1)
    _parse_int(min_landings, field="min_landings", minimum=0)

    repo_root = _resolve_repo_root(repo)
    path_map = _load_path_map(repo_root)

    if registry_path is not None:
        raw_rules = _load_registry_rules(registry_path)
        source = "registry"
    else:
        raw_rules = discover_repo_rules(repo_root, path_map)
        source = "repo"

    catches_by_rule: dict[str, list[dict[str, Any]]] = {}
    if catches_path is not None:
        catches_by_rule = _load_catches(catches_path)

    seen_ids: set[str] = set()
    due_rules: list[dict[str, Any]] = []
    active_rules: list[dict[str, Any]] = []
    protected_entries: list[dict[str, Any]] = []
    protected_by_kind = {"wall": 0, "promise": 0, "product_test": 0}

    for idx, raw in enumerate(raw_rules):
        rule_id = _require_clean_text(raw.get("id"), field=f"rules[{idx}].id", max_len=120)
        _require(not _CONTROL_RE.search(rule_id), f"rules[{idx}].id contains a control character")
        _require(rule_id not in seen_ids, f"duplicate rule id: {rule_id}")
        seen_ids.add(rule_id)

        kind = raw.get("kind")
        _require(
            isinstance(kind, str) and kind in ALL_KINDS,
            f"rule '{rule_id}': unknown kind {kind!r}; expected one of {sorted(ALL_KINDS)}",
        )

        title = (
            _require_clean_text(raw["title"], field=f"rule '{rule_id}'.title", max_len=300)
            if raw.get("title") is not None
            else rule_id
        )
        for opt_key in (
            "trigger",
            "incident",
            "reason",
            "description",
            "notes",
            "measured_cost",
            "how_to_undo",
            "first_recommendation",
            "second_recommendation",
        ):
            if raw.get(opt_key) is not None:
                _require_clean_text(
                    raw[opt_key],
                    field=f"rule '{rule_id}'.{opt_key}",
                    max_len=500,
                    allow_empty=True,
                )

        # Validate landings_since_reference type for ALL rules including protected ones (P2-1).
        parsed_inline_landings: int | None = None
        if raw.get("landings_since_reference") is not None:
            parsed_inline_landings = _parse_int(
                raw["landings_since_reference"],
                field=f"rule '{rule_id}'.landings_since_reference",
                minimum=0,
            )

        # Scan ALL text fields of expirable rules (P0-2, P0-3).
        rationale_parts = [
            raw[k]
            for k in _ALL_RULE_TEXT_KEYS
            if isinstance(raw.get(k), str)
        ]
        safe_path, path_class = _enforce_path_protection(
            rule_id=rule_id,
            kind=kind,
            rel_path=raw.get("path"),
            repo_root=repo_root,
            path_map=path_map,
            rationale_text=" ".join(rationale_parts),
        )

        # Parse and validate dates (even for protected entries when supplied).
        intro_raw = raw.get("introduced_on")
        introduced_on: date | None = None
        if intro_raw is not None:
            introduced_on = _parse_iso_date(intro_raw, field=f"rule '{rule_id}'.introduced_on")
        elif kind in EXPIRABLE_KINDS:
            if git_dates and safe_path is not None:
                introduced_on = _git_introduced_on(repo_root, safe_path)
            else:
                raise RuleExpiryError(
                    f"rule '{rule_id}': missing introduced_on (pass explicit date or --git-dates)"
                )

        if introduced_on is not None and introduced_on > as_of:
            raise RuleExpiryError(
                f"rule '{rule_id}': introduced_on ({introduced_on.isoformat()}) is in the future relative to {as_of.isoformat()}"
            )

        last_catch_raw = raw.get("last_catch_on")
        inline_last_catch_on: date | None = None
        if last_catch_raw is not None:
            inline_last_catch_on = _parse_iso_date(last_catch_raw, field=f"rule '{rule_id}'.last_catch_on")
            if inline_last_catch_on > as_of:
                raise RuleExpiryError(
                    f"rule '{rule_id}': last_catch_on ({inline_last_catch_on.isoformat()}) is in the future relative to {as_of.isoformat()}"
                )
            if introduced_on is not None and inline_last_catch_on < introduced_on:
                raise RuleExpiryError(
                    f"rule '{rule_id}': last_catch_on ({inline_last_catch_on.isoformat()}) precedes introduced_on ({introduced_on.isoformat()})"
                )

        last_catch_on = inline_last_catch_on

        catch_count_raw = raw.get("catch_count")
        if catch_count_raw is not None:
            catch_count = _parse_int(catch_count_raw, field=f"rule '{rule_id}'.catch_count", minimum=0)
            if catch_count == 0 and last_catch_on is not None:
                raise RuleExpiryError(
                    f"rule '{rule_id}': catch_count is 0 but last_catch_on is set"
                )
            if catch_count > 0 and last_catch_on is None:
                raise RuleExpiryError(
                    f"rule '{rule_id}': catch_count is {catch_count} but last_catch_on is missing"
                )
        else:
            catch_count = 1 if last_catch_on is not None else 0

        # Merge external catch events for this rule, validating temporal invariants.
        extra_events = catches_by_rule.get(rule_id, [])
        catch_notes: list[str] = []
        for event in extra_events:
            caught_on = event["caught_on"]
            if caught_on > as_of:
                raise RuleExpiryError(
                    f"rule '{rule_id}': catch event ({caught_on.isoformat()}) is in the future relative to {as_of.isoformat()}"
                )
            if introduced_on is not None and caught_on < introduced_on:
                raise RuleExpiryError(
                    f"rule '{rule_id}': catch event ({caught_on.isoformat()}) precedes introduced_on ({introduced_on.isoformat()})"
                )
            if last_catch_on is None or caught_on > last_catch_on:
                last_catch_on = caught_on
            catch_count += 1
            if event["note"]:
                catch_notes.append(event["note"])

        if kind in PROTECTED_KINDS:
            protected_by_kind[kind] += 1
            protected_entries.append(
                {
                    "id": rule_id,
                    "kind": kind,
                    "title": title,
                    "path": safe_path,
                    "path_class": path_class,
                    "expirable": False,
                    "due": False,
                    "status": "protected",
                    "reason": _optional_text(
                        raw, "reason", rule_id=rule_id, default=f"protected {kind}; never expires"
                    ),
                }
            )
            continue

        assert introduced_on is not None
        inline_reference_date = inline_last_catch_on if inline_last_catch_on is not None else introduced_on
        reference_date = last_catch_on if last_catch_on is not None else introduced_on
        age_days = (as_of - reference_date).days

        landings_val: int | None = None
        if parsed_inline_landings is not None:
            if reference_date != inline_reference_date:
                if min_landings > 0 and git_dates:
                    landings_val = _git_landings_since(repo_root, reference_date, as_of)
                else:
                    raise RuleExpiryError(
                        f"rule '{rule_id}': external catches advanced reference_date from "
                        f"{inline_reference_date.isoformat()} to {reference_date.isoformat()}, "
                        "invalidating inline landings_since_reference"
                    )
            else:
                landings_val = parsed_inline_landings
        elif min_landings > 0:
            landings_val = _git_landings_since(repo_root, reference_date, as_of)

        age_exceeded = age_days > max_age_days
        landings_exceeded = True if min_landings == 0 else (landings_val is not None and landings_val >= min_landings)
        is_due = age_exceeded and landings_exceeded

        measured_cost = _optional_text(
            raw, "measured_cost", rule_id=rule_id, default="not measured (record before loosening)"
        )
        how_to_undo = _optional_text(
            raw, "how_to_undo", rule_id=rule_id, default="git revert the removal commit"
        )
        first_rec = _optional_text(
            raw, "first_recommendation", rule_id=rule_id, default="Remove rule via weekly docket approval"
        )
        second_rec = _optional_text(
            raw,
            "second_recommendation",
            rule_id=rule_id,
            default="Keep rule in watch-only mode for one additional cycle",
        )

        record: dict[str, Any] = {
            "id": rule_id,
            "kind": kind,
            "title": title,
            "path": safe_path,
            "path_class": path_class,
            "expirable": True,
            "introduced_on": introduced_on.isoformat(),
            "last_catch_on": last_catch_on.isoformat() if last_catch_on is not None else None,
            "reference_date": reference_date.isoformat(),
            "age_days": age_days,
            "days_remaining": max(0, max_age_days - age_days),
            "catch_count": catch_count,
            "landings_since_reference": landings_val,
            "due": is_due,
            "status": "due" if is_due else "active",
            "measured_cost": measured_cost,
            "how_to_undo": how_to_undo,
            "first_recommendation": first_rec,
            "second_recommendation": second_rec,
        }
        if catch_notes:
            record["catch_notes"] = catch_notes

        if is_due:
            due_rules.append(record)
        else:
            active_rules.append(record)

    # Fail closed if --catches references any unknown rule_id.
    unknown_catch_ids = sorted(set(catches_by_rule) - seen_ids)
    _require(not unknown_catch_ids, f"catches reference unknown rule_id(s): {unknown_catch_ids}")

    due_rules.sort(key=lambda r: (-r["age_days"], r["id"]))
    active_rules.sort(key=lambda r: (-r["age_days"], r["id"]))
    protected_entries.sort(key=lambda r: (r["kind"], r["id"]))

    return {
        "schema_version": SCHEMA_VERSION,
        "as_of": as_of.isoformat(),
        "max_age_days": max_age_days,
        "min_landings": min_landings,
        "source": source,
        "summary": {
            "total_evaluated": len(due_rules) + len(active_rules) + len(protected_entries),
            "expirable_count": len(due_rules) + len(active_rules),
            "due_count": len(due_rules),
            "active_count": len(active_rules),
            "protected_count": len(protected_entries),
            "protected_by_kind": protected_by_kind,
        },
        "due_rules": due_rules,
        "active_rules": active_rules,
        "protected_entries": protected_entries,
    }


def _md_cell(value: Any) -> str:
    """Escape prose for safe single-line Markdown table cells, headings, and bullets."""
    text = _strip_invisible_and_control("" if value is None else str(value))
    text = text.replace("\\", "\\\\")
    for ch in ("|", "`", "[", "]", "(", ")", "!"):
        text = text.replace(ch, "\\" + ch)
    text = text.replace("<", "&lt;").replace(">", "&gt;")
    return text


def _escape_gfm_table_pipes(text: str) -> str:
    """Escape backslashes immediately preceding '|' and '|' itself (2k+1 backslashes, always odd) (P2-1)."""
    return re.sub(
        r"(\\*)(\|)",
        lambda m: "\\" * (2 * len(m.group(1)) + 1) + "|",
        text,
    )


def _md_code_span(value: Any, *, in_table: bool = False) -> str:
    """CommonMark §6.1 safe inline code span immune to backtick breakout and bidi/control chars."""
    text = _strip_invisible_and_control("" if value is None else str(value))
    if in_table:
        text = _escape_gfm_table_pipes(text)
    longest = max((len(m.group(0)) for m in re.finditer(r"`+", text)), default=0)
    fence = "`" * (longest + 1)
    if not text or text.startswith("`") or text.endswith("`") or (text.startswith(" ") and text.endswith(" ")):
        return f"{fence} {text} {fence}"
    return f"{fence}{text}{fence}"


def _md_path_cell(path: str | None) -> str:
    if path is None:
        return "(none)"
    return _md_code_span(path, in_table=True)


def render_json(docket_data: dict[str, Any]) -> str:
    return json.dumps(docket_data, indent=2) + "\n"


def render_markdown(docket_data: dict[str, Any]) -> str:
    summary = docket_data["summary"]
    p_kinds = summary["protected_by_kind"]
    show_landings = docket_data["min_landings"] > 0
    lines: list[str] = [
        f"# Rule-Expiry Weekly Docket (as of {docket_data['as_of']})",
        "",
        "Basis: `3_Engineering.md` §6 (rule expiry) and `OPERATIONS.md` (founder weekly docket; "
        "no rule is ever changed through a brief or a tool).",
        "",
        f"- **Threshold:** `> {docket_data['max_age_days']}` calendar days without a catch"
        + (
            f" and `>= {docket_data['min_landings']}` landings"
            if show_landings
            else ""
        ),
        f"- **Source:** {_md_code_span(docket_data['source'])}",
        f"- **Expirable rules evaluated:** {summary['expirable_count']} "
        f"({summary['due_count']} due, {summary['active_count']} active)",
        f"- **Protected non-expiring entries (never expire):** {summary['protected_count']} "
        f"(walls: {p_kinds['wall']}, promises: {p_kinds['promise']}, "
        f"product tests: {p_kinds['product_test']})",
        "",
        "## Due for Removal (Founder Weekly Docket)",
        "",
    ]

    due = docket_data["due_rules"]
    if not due:
        lines.append("None — no expirable rule has exceeded the expiry threshold without a catch.")
        lines.append("")
    else:
        if show_landings:
            lines.append("| Rule ID | Kind | Path | Reference Date | Age (days) | Landings | Total Catches |")
            lines.append("| --- | --- | --- | --- | ---: | ---: | ---: |")
        else:
            lines.append("| Rule ID | Kind | Path | Reference Date | Age (days) | Total Catches |")
            lines.append("| --- | --- | --- | --- | ---: | ---: |")
        for rule in due:
            landings_col = f" {rule['landings_since_reference']} |" if show_landings else ""
            lines.append(
                f"| {_md_code_span(rule['id'], in_table=True)} | "
                f"{_md_code_span(rule['kind'], in_table=True)} | "
                f"{_md_path_cell(rule['path'])} | {rule['reference_date']} | "
                f"{rule['age_days']} |{landings_col} {rule['catch_count']} |"
            )
        lines.append("")
        for rule in due:
            landings_note = (
                f", {rule['landings_since_reference']} landings"
                if show_landings and rule["landings_since_reference"] is not None
                else ""
            )
            lines.extend(
                [
                    f"### {_md_code_span(rule['id'])} — {_md_cell(rule['title'])}",
                    f"- **What the rule caught:** 0 catches since {rule['reference_date']} "
                    f"({rule['age_days']} days{landings_note}; total recorded catches: {rule['catch_count']})",
                    f"- **Measured cost:** {_md_cell(rule['measured_cost'])}",
                    f"- **How to undo:** {_md_cell(rule['how_to_undo'])}",
                    f"- **First recommendation:** {_md_cell(rule['first_recommendation'])}",
                    f"- **Second recommendation:** {_md_cell(rule['second_recommendation'])}",
                    "",
                ]
            )

    lines.append("## Active Expirable Rules (Not Due)")
    lines.append("")
    active = docket_data["active_rules"]
    if not active:
        lines.append("None.")
        lines.append("")
    else:
        if show_landings:
            lines.append("| Rule ID | Kind | Path | Reference Date | Age (days) | Landings | Days Remaining |")
            lines.append("| --- | --- | --- | --- | ---: | ---: | ---: |")
        else:
            lines.append("| Rule ID | Kind | Path | Reference Date | Age (days) | Days Remaining |")
            lines.append("| --- | --- | --- | --- | ---: | ---: |")
        for rule in active:
            landings_col = f" {rule['landings_since_reference']} |" if show_landings else ""
            lines.append(
                f"| {_md_code_span(rule['id'], in_table=True)} | "
                f"{_md_code_span(rule['kind'], in_table=True)} | "
                f"{_md_path_cell(rule['path'])} | {rule['reference_date']} | "
                f"{rule['age_days']} |{landings_col} {rule['days_remaining']} |"
            )
        lines.append("")

    lines.extend(
        [
            "## Protected Non-Expiring Inventory (Never Expire)",
            "",
            "Walls (`3_Engineering.md` §2; `WALL-*`), product promises (`3_Engineering.md` §7; "
            "`FLOOR` / `FLOOR-TEST`), and product tests (`PRODUCT` / `TEST`) are excluded from "
            "expiry and never appear on the removal docket.",
            "",
            f"- **Walls:** {p_kinds['wall']}",
            f"- **Promises:** {p_kinds['promise']}",
            f"- **Product tests:** {p_kinds['product_test']}",
            "",
        ]
    )
    return "\n".join(lines)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="rule_expiry_docket.py",
        description="List expirable rules due for the founder's weekly docket (3_Engineering.md §6).",
    )
    parser.add_argument("--registry", help="Path to a JSON or TOML rule registry file.")
    parser.add_argument("--catches", help="Path to a JSON or TOML catch-events file.")
    parser.add_argument(
        "--repo",
        default=str(REPO_ROOT),
        help="Repository checkout to inspect (read-only).",
    )
    parser.add_argument(
        "--as-of",
        dest="as_of",
        help="Evaluation date in YYYY-MM-DD (UTC).",
    )
    parser.add_argument(
        "--max-age-days",
        type=int,
        default=DEFAULT_MAX_AGE_DAYS,
        help=f"Calendar days without a catch before a rule is due (default: {DEFAULT_MAX_AGE_DAYS}).",
    )
    parser.add_argument(
        "--min-landings",
        type=int,
        default=DEFAULT_MIN_LANDINGS,
        help=f"Landing count floor (whichever is longer per 3_Engineering.md §6; default: {DEFAULT_MIN_LANDINGS}).",
    )
    parser.add_argument(
        "--git-dates",
        action="store_true",
        help="Allow resolving missing introduced_on dates from offline git commit history.",
    )
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format: markdown (default) or json.",
    )
    parser.add_argument(
        "--exit-code",
        action="store_true",
        help="Exit 1 if one or more expirable rules are due, 0 if none are due.",
    )
    return parser


def main(argv: list[str] | None = None, *, clock: Callable[[], date] | None = None) -> int:
    parser = _build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        code = exc.code if isinstance(exc.code, int) else 2
        return 0 if code == 0 else 2

    try:
        if args.as_of is not None:
            as_of = _parse_iso_date(args.as_of, field="--as-of")
        elif clock is not None:
            as_of = clock()
        else:
            as_of = datetime.now(timezone.utc).date()

        result = build_docket(
            repo=args.repo,
            as_of=as_of,
            registry_path=args.registry,
            catches_path=args.catches,
            max_age_days=args.max_age_days,
            min_landings=args.min_landings,
            git_dates=args.git_dates,
        )
    except RuleExpiryError as exc:
        print(f"rule_expiry_docket.py: error: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"rule_expiry_docket.py: error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2

    output = render_json(result) if args.format == "json" else render_markdown(result)
    sys.stdout.write(output)
    if args.exit_code and result["summary"]["due_count"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
