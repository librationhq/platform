#!/usr/bin/env python3
"""Rule-expiry weekly docket CLI (3_Engineering.md §6 OWED; OPERATIONS.md).

Lists expirable rules (machine checks, incident-driven reviewer lines, and
process guards) that have gone past their configured age threshold without a
catch so their removal can go to the founder's weekly docket.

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
DEFAULT_MAX_AGE_DAYS = 60
DEFAULT_MIN_LANDINGS = 0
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
_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]")
_PATHSPEC_WILDCARDS = frozenset("*?[]")

# Patterns are matched against NFKD-normalized, Cf/ignorable-stripped,
# separator-collapsed lowercase text so Unicode/NBSP/ZWSP/dash/underscore
# tricks cannot smuggle protected walls, promises, floors, or Card gates.
_PROMISE_RATIONALE_RE = re.compile(
    r"\b(?:"
    r"the card|"
    r"gates? [1-7]|"
    r"the promises?|"
    r"product promises?|"
    r"floors? (?:test|[1-4])|"
    r"policy floors?|"
    r"test policy floors?|"
    r"product rulings?|"
    r"section 7"
    r")\b",
    re.ASCII,
)
_WALL_RATIONALE_RE = re.compile(
    r"\b(?:"
    r"his words|"
    r"ratified word(?:s|ing)|"
    r"founder'?s ratified|"
    r"walls? (?:founder|law|rule|checks|words|[1-9]|1[0-2])|"
    r"3 engineering\.md|"
    r"1 vision\.md|"
    r"the vision|"
    r"section 2|"
    r"prompts ratification"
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
    """Normalize text for protection scanning (NFKD, strip Cf/ignorable, collapse separators)."""
    nfkd = unicodedata.normalize("NFKD", text)
    stripped = "".join(
        ch
        for ch in nfkd
        if unicodedata.category(ch) != "Cf" and not tier._IGNORABLE.match(ch)
    )
    lowered = stripped.casefold().replace("\u2019", "'").replace("\u2018", "'")
    collapsed = re.sub(r"[\s\-_/]+", " ", lowered)
    return collapsed.strip()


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


def _load_structured_file(path: Path, *, label: str) -> dict[str, Any]:
    raw = _read_regular_file_bytes(path, label=label, external_cli_path=True)
    suffix = path.suffix.lower()
    if suffix == ".json":
        try:
            loaded = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise RuleExpiryError(f"invalid JSON in {label}: {exc}") from exc
    elif suffix == ".toml":
        try:
            loaded = tomllib.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
            raise RuleExpiryError(f"invalid TOML in {label}: {exc}") from exc
    else:
        raise RuleExpiryError(f"{label} must have a .json or .toml suffix")
    _require(isinstance(loaded, dict), f"{label} root must be an object/table")
    return loaded


def _resolve_repo_root(repo: Path | str) -> Path:
    repo_path = Path(repo)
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
    # Precompile case-insensitive regexes for ALL rules so PRODUCT/TEST/INSTRUMENT
    # paths cannot be smuggled via case-folding or Unicode NFKD folding (P0-2).
    loaded["folded_rules"] = [
        (r["class"], tier._glob_re(r["glob"], True))
        for r in loaded["rules"]
    ]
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


def _require_non_shallow_repo(repo_root: Path) -> None:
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


def _is_promisor_repo(repo_root: Path) -> bool:
    proc = _run_git(repo_root, ["config", "--get", "remote.origin.promisor"])
    return proc.returncode == 0 and proc.stdout.strip().lower() == "true"


def _git_introduced_on(repo_root: Path, rel_path: str) -> date:
    """Derive exact UTC introduction date of rel_path from offline git commit metadata."""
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
    try:
        moment = datetime.fromisoformat(lines[0])
    except ValueError as exc:
        raise RuleExpiryError(f"unparseable git timestamp for {clean}") from exc
    if moment.tzinfo is None:
        raise RuleExpiryError(f"git timestamp missing timezone offset for {clean}")
    return moment.astimezone(timezone.utc).date()


def _git_row_introduced_on(repo_root: Path, rel_path: str, lineno: int) -> date:
    """Derive per-row UTC commit date via offline git blame; fall back on blobless promisor clones."""
    clean = _validate_rel_path(rel_path)
    _check_no_symlink_inside_repo(repo_root, clean)
    _require_non_shallow_repo(repo_root)
    proc = _run_git(
        repo_root,
        ["blame", "--porcelain", "-L", f"{lineno},{lineno}", "--", clean],
    )
    if proc.returncode == 0:
        for line in proc.stdout.splitlines():
            if line.startswith("committer-time "):
                raw_ts = line.split(" ", 1)[1].strip()
                if raw_ts.isdigit():
                    return datetime.fromtimestamp(int(raw_ts), tz=timezone.utc).date()
        raise RuleExpiryError(f"git blame output missing committer-time for {clean}:{lineno}")
    # Partial blobless clones (--filter=blob:none) omit historical blobs offline;
    # fall back deterministically to the file's commit-metadata introduction date.
    if _is_promisor_repo(repo_root) and (
        "Cannot read blob" in proc.stderr or "promisor" in proc.stderr.lower()
    ):
        return _git_introduced_on(repo_root, clean)
    raise RuleExpiryError(
        f"git blame failed for {clean}:{lineno}: {proc.stderr.strip() or proc.returncode}"
    )


def _git_landings_since(repo_root: Path, reference_date: date, as_of: date) -> int:
    """Count first-parent commits strictly after reference_date through end of as_of (UTC)."""
    _require_non_shallow_repo(repo_root)
    after_iso = f"{(reference_date + timedelta(days=1)).isoformat()}T00:00:00Z"
    before_iso = f"{as_of.isoformat()}T23:59:59Z"
    proc = _run_git(
        repo_root,
        [
            "rev-list",
            "--count",
            "--first-parent",
            f"--after={after_iso}",
            f"--before={before_iso}",
            "HEAD",
        ],
    )
    if proc.returncode != 0 or not proc.stdout.strip().isdigit():
        raise RuleExpiryError("could not determine landing count from git history")
    return int(proc.stdout.strip())


def _classify_reviewer_rationale(text: str) -> str | None:
    """Return 'promise' or 'wall' if normalized text cites a non-expiring protection."""
    normalized = _normalize_rationale(text)
    if _PROMISE_RATIONALE_RE.search(normalized):
        return "promise"
    if _WALL_RATIONALE_RE.search(normalized):
        return "wall"
    return None


def _parse_markdown_table_rows_with_lines(
    lines: list[str], start_idx: int
) -> list[tuple[int, list[str]]]:
    rows: list[tuple[int, list[str]]] = []
    in_table = False
    for offset, line in enumerate(lines[start_idx:], start=start_idx + 1):
        stripped = line.strip()
        if not stripped:
            if in_table:
                break
            continue
        if stripped.startswith("#"):
            break
        if stripped.startswith("|") and stripped.endswith("|"):
            cells = [cell.strip() for cell in stripped[1:-1].split("|")]
            if all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells if cell):
                in_table = True
                continue
            if not in_table:
                in_table = True
                continue
            rows.append((offset, cells))
        elif in_table:
            break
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

    # 2. Protected walls (§2) and promises (§7) from 3_Engineering.md.
    eng_path = repo_root / "3_Engineering.md"
    if eng_path.is_symlink():
        raise RuleExpiryError("refusing symbolic link inside repository: 3_Engineering.md")
    if eng_path.exists():
        eng_lines = _read_repo_file_text(repo_root, "3_Engineering.md").splitlines()
        for idx, line in enumerate(eng_lines):
            if line.strip() == "## 2. The walls":
                for _lineno, row in _parse_markdown_table_rows_with_lines(eng_lines, idx + 1):
                    if len(row) >= 2 and row[0].isdigit():
                        rules.append(
                            {
                                "id": f"law:wall-{int(row[0]):02d}",
                                "kind": "wall",
                                "path": "3_Engineering.md",
                                "title": _truncate_text(row[1], 120),
                                "reason": "3_Engineering.md section 2 wall",
                            }
                        )
            elif line.strip() == "## 7. The product's promises, and what keeps each":
                for p_idx, (_lineno, row) in enumerate(
                    _parse_markdown_table_rows_with_lines(eng_lines, idx + 1), 1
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

    # 3. REVIEW.md trigger table: separate protected Card/promise/wall rows from
    #    expirable incident-driven reviewer lines (per-row commit dates).
    review_path = repo_root / "REVIEW.md"
    if review_path.is_symlink():
        raise RuleExpiryError("refusing symbolic link inside repository: REVIEW.md")
    if review_path.exists():
        review_lines = _read_repo_file_text(repo_root, "REVIEW.md").splitlines()
        for idx, line in enumerate(review_lines):
            if line.strip() == "## Lines that fire only when a change touches their subject":
                for row_idx, (lineno, row) in enumerate(
                    _parse_markdown_table_rows_with_lines(review_lines, idx + 1), 1
                ):
                    if len(row) < 3:
                        continue
                    trigger, _ask, why = row[0], row[1], row[2]
                    digest = hashlib.sha256(trigger.encode("utf-8")).hexdigest()[:8]
                    protected_kind = _classify_reviewer_rationale(f"{trigger} {why}")
                    if protected_kind is not None:
                        rules.append(
                            {
                                "id": f"review-protected:{row_idx:02d}-{digest}",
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
                                "id": f"review-line:{row_idx:02d}-{digest}",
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

    # 4. Non-wall check scripts in tools/ (TOOL class, regular files matching check_*.py).
    tools_dir = repo_root / "tools"
    if tools_dir.is_symlink():
        raise RuleExpiryError("refusing symbolic link inside repository: tools")
    if tools_dir.exists() and tools_dir.is_dir():
        for entry in sorted(tools_dir.iterdir(), key=lambda p: p.name):
            if not (entry.name.startswith("check_") and entry.name.endswith(".py")):
                continue
            rel = f"tools/{entry.name}"
            # Classify BEFORE any stat/symlink diagnostic so WALL-FOUNDER names never leak (P0-1).
            klass, _ = tier.classify(rel, path_map)
            display_label = REDACTED_FOUNDER_PATH if klass == "WALL-FOUNDER" else rel
            st = os.lstat(entry)
            if stat.S_ISLNK(st.st_mode):
                raise RuleExpiryError(f"refusing symbolic link inside repository: {display_label}")
            if not stat.S_ISREG(st.st_mode):
                continue
            _check_no_symlink_inside_repo(repo_root, rel, display_label=display_label)
            if klass not in EXPIRABLE_PATH_CLASSES:
                continue
            intro = _git_introduced_on(repo_root, rel).isoformat()
            rules.append(
                {
                    "id": f"tool-check:{entry.stem}",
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


def _load_registry_rules(registry_path: Path) -> list[dict[str, Any]]:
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


def _load_catches(catches_path: Path) -> dict[str, list[dict[str, Any]]]:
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
                or (isinstance(pr_val, str) and bool(pr_val.strip()) and len(pr_val) <= 40),
                f"catches[{idx}].pr must be a positive integer or short string",
            )
        grouped.setdefault(rule_id, []).append({"caught_on": caught_on, "note": note})
    return grouped


def _folded_non_expirable_match(clean_path: str, path_map: dict[str, Any]) -> str | None:
    """Match folded path case-insensitively against ALL path-map rules to block smuggling (P0-2)."""
    folded = tier.fold(clean_path)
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
        path_class, _ = tier.classify(clean_path, path_map)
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
        protected_reason = _classify_reviewer_rationale(rationale_text)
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
        raw_rules = _load_registry_rules(Path(registry_path))
        source = "registry"
    else:
        raw_rules = discover_repo_rules(repo_root, path_map)
        source = "repo"

    catches_by_rule: dict[str, list[dict[str, Any]]] = {}
    if catches_path is not None:
        catches_by_rule = _load_catches(Path(catches_path))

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

        # Scan ALL text fields of expirable rules (including id, cost, undo, recommendations) (P0-3).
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
        if raw.get("landings_since_reference") is not None:
            parsed_inline_landings = _parse_int(
                raw["landings_since_reference"],
                field=f"rule '{rule_id}'.landings_since_reference",
                minimum=0,
            )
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


def _md_code_span(value: Any, *, in_table: bool = False) -> str:
    """CommonMark §6.1 safe inline code span immune to backtick breakout and bidi/control chars."""
    text = _strip_invisible_and_control("" if value is None else str(value))
    if in_table:
        # GFM parses table cell pipes before code spans; escape pipes inside table cells.
        text = text.replace("|", "\\|")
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
        help="Optional landing count floor (whichever is longer per 3_Engineering.md §6; default: 0).",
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

    output = render_json(result) if args.format == "json" else render_markdown(result)
    sys.stdout.write(output)
    if args.exit_code and result["summary"]["due_count"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
