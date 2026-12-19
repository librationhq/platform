"""Subject-access redactor foundation primitives (PR-504a, part 1 of #504).

Immutable, fail-closed, linear-time core shared by the single-pass text
scanner (PR-504b) and the W6-3 bundle redactor + verifier (PR-504c):
  1. Closed types, bounds, and `REDACTION_MARKER` single source of truth.
  2. Iterative exact-type JSON validator & preorder walker with push-time
     visit budgeting, strict depth cap (never silently drops subtrees),
     active-ancestor cycle detection, diamond-DAG edge accounting, and
     lone UTF-16 surrogate / non-finite float / oversized bigint rejection.
  3. Canonical normalization for identities, report IDs (UUID and non-UUID),
     and strict ASCII control/enum tokens (`canonical_token`,
     `canonical_appeal_via`, `canonical_claim_kind`) blocking invisible
     padding, `REDACTION_MARKER` spoofing, and Long S / Kelvin / homoglyph
     confusables.
  4. Deterministic UTF-8 canonical JSON bytes and SHA-256 hashing.
  5. Iterative recursive implicated-ref collector across nested `provenance`
     / `meta` / `implicated_refs` / `implicated_scope` subtrees, failing closed
     on depth/visit/cycle violations and non-string/malformed entries.

Zero regexes, zero text scanning, standard library only.
"""
from __future__ import annotations

import hashlib
import json
import math
from typing import Any, Iterator
import unicodedata
import uuid

__all__ = [
    "APPEAL_VIA_RECEIPT", "APPEAL_VIA_SELF_ASSERTED",
    "CLAIM_KIND_REPORT", "CLAIM_KIND_UNCOVERED", "IMPLICATED_REF_KEYS",
    "MAX_DEPTH", "MAX_INT_DIGITS", "MAX_STRING_BYTES", "MAX_TOTAL_BYTES",
    "MAX_VISITS", "REDACTION_MARKER", "SubjectAccessValidationError",
    "canonical_appeal_via", "canonical_bundle_bytes",
    "canonical_bundle_sha256", "canonical_claim_kind",
    "canonical_identity", "canonical_report_id", "canonical_token",
    "collect_implicated_refs", "nfkc_casefold", "strip_invisible_chars",
    "validate_json_value", "walk_json_preorder",
]

REDACTION_MARKER = "[REDACTED]"
_REDACTION_MARKER_CF = REDACTION_MARKER.casefold()
_REPORTER_OF_PREFIX = "reporter-of:"

MAX_DEPTH = 64
MAX_VISITS = 50_000
MAX_STRING_BYTES = 2 * 1024 * 1024
MAX_TOTAL_BYTES = 16 * 1024 * 1024
MAX_INT_DIGITS = 4300

APPEAL_VIA_SELF_ASSERTED = "self_asserted"
APPEAL_VIA_RECEIPT = "receipt"
CLAIM_KIND_UNCOVERED = "uncovered_claim"
CLAIM_KIND_REPORT = "report"
IMPLICATED_REF_KEYS = frozenset({"implicated_refs", "implicated_ref", "implicated_scope"})

_DEFAULT_MAX_INT_ABS = 10**MAX_INT_DIGITS - 1
_DEFAULT_MAX_INT_BITS = _DEFAULT_MAX_INT_ABS.bit_length()

_CONTROL_CATEGORIES = frozenset({"Cc", "Zl", "Zp"})
_FORMAT_INVISIBLE_CATEGORIES = frozenset({"Cf", "Co"})
_ASCII_HEX_LOWER = frozenset("0123456789abcdef")
_UUID_HYPHEN_INDICES = frozenset({8, 13, 18, 23})
_EXTRA_INVISIBLE_CHARS = frozenset({
    "\U00013441", "\U00013442",  # Egyptian Hieroglyph full/half blanks
    "\U00016fe4", "\U0001bc9d", "\U0001d159",  # Khitan/Duployan/Musical blanks
    "\u034f", "\u115f", "\u1160", "\u3164", "\uffa0",
    "\u17b4", "\u17b5", "\u180b", "\u180c", "\u180d", "\u180f", "\u2800",
    *(chr(cp) for cp in range(0xFE00, 0xFE10)),
    *(chr(cp) for cp in range(0xE0100, 0xE01F0)),
})
_VISIT, _EXIT = 0, 1


class SubjectAccessValidationError(ValueError):
    """Fail-closed error for structural, type, budget, or encoding violations."""


def _require_positive_int(value: object, name: str) -> int:
    if type(value) is not int or value <= 0:
        raise SubjectAccessValidationError(f"{name} must be a positive exact int")
    return value


def _int_bounds(max_int_digits: object) -> tuple[int, int]:
    digits = _require_positive_int(max_int_digits, "max_int_digits")
    if digits > MAX_INT_DIGITS:
        raise SubjectAccessValidationError(
            f"max_int_digits exceeds ceiling ({MAX_INT_DIGITS})")
    if digits == MAX_INT_DIGITS:
        return _DEFAULT_MAX_INT_BITS, _DEFAULT_MAX_INT_ABS
    limit_abs = 10**digits - 1
    return limit_abs.bit_length(), limit_abs


def _validate_str_bytes(value: object, *, max_string_bytes: int,
                        label: str = "string") -> tuple[str, int]:
    if type(value) is not str:
        raise SubjectAccessValidationError(
            f"{label} must be exact str, got {type(value).__name__}")
    if len(value) > max_string_bytes:
        raise SubjectAccessValidationError(
            f"{label} exceeds max_string_bytes ({max_string_bytes})")
    try:
        encoded = value.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise SubjectAccessValidationError(
            f"{label} contains lone UTF-16 surrogate") from exc
    byte_len = len(encoded)
    if byte_len > max_string_bytes:
        raise SubjectAccessValidationError(
            f"{label} exceeds max_string_bytes ({max_string_bytes})")
    return value, byte_len


def _validate_str(value: object, *, max_string_bytes: int,
                  label: str = "string") -> str:
    return _validate_str_bytes(
        value, max_string_bytes=max_string_bytes, label=label)[0]


def _validate_int(value: int, *, limit_bits: int, limit_abs: int) -> None:
    bits = value.bit_length()
    if bits > limit_bits or (bits == limit_bits and abs(value) > limit_abs):
        raise SubjectAccessValidationError("int exceeds max_int_digits")


def walk_json_preorder(
    value: Any, *, max_depth: int = MAX_DEPTH, max_visits: int = MAX_VISITS,
    max_string_bytes: int = MAX_STRING_BYTES,
    max_total_bytes: int = MAX_TOTAL_BYTES,
    max_int_digits: int = MAX_INT_DIGITS,
) -> Iterator[tuple[tuple[str | int, ...], Any]]:
    """Iteratively validate and yield `(path, node)` pairs in preorder."""
    depth_cap = _require_positive_int(max_depth, "max_depth")
    visit_cap = _require_positive_int(max_visits, "max_visits")
    str_cap = _require_positive_int(max_string_bytes, "max_string_bytes")
    total_bytes_cap = _require_positive_int(max_total_bytes, "max_total_bytes")
    limit_bits, limit_abs = _int_bounds(max_int_digits)

    def _walk() -> Iterator[tuple[tuple[str | int, ...], Any]]:
        visits = 1
        total_bytes = 0
        str_byte_cache: dict[int, tuple[str, int]] = {}
        int_byte_cache: dict[int, tuple[int, int]] = {}
        ancestors: set[int] = set()
        cur_path: list[str | int] = []
        stack: list[tuple[Any, ...]] = [(_VISIT, None, value, 0, False)]

        def _charge_bytes(delta: int) -> None:
            nonlocal total_bytes
            total_bytes += delta
            if total_bytes > total_bytes_cap:
                raise SubjectAccessValidationError(
                    "serialized JSON byte budget exceeded "
                    f"(max_total_bytes={total_bytes_cap})")

        def _charge_str(text: object, label: str) -> None:
            if type(text) is not str:
                raise SubjectAccessValidationError(
                    f"{label} must be exact str, got {type(text).__name__}")
            sid = id(text)
            cached = str_byte_cache.get(sid)
            if cached is not None and cached[0] is text:
                byte_len = cached[1]
            else:
                if total_bytes + len(text) + 2 > total_bytes_cap:
                    raise SubjectAccessValidationError(
                        "serialized JSON byte budget exceeded "
                        f"(max_total_bytes={total_bytes_cap})")
                _, raw_utf8_len = _validate_str_bytes(
                    text, max_string_bytes=str_cap, label=label)
                escaped_len = len(json.dumps(text, ensure_ascii=False))
                byte_len = raw_utf8_len + (escaped_len - len(text))
                str_byte_cache[sid] = (text, byte_len)
            _charge_bytes(byte_len)

        def _charge_int(num: int) -> None:
            nid = id(num)
            cached = int_byte_cache.get(nid)
            if cached is not None and cached[0] is num:
                byte_len = cached[1]
            else:
                _validate_int(num, limit_bits=limit_bits, limit_abs=limit_abs)
                byte_len = len(str(num))
                int_byte_cache[nid] = (num, byte_len)
            _charge_bytes(byte_len)

        while stack:
            frame = stack.pop()
            if frame[0] == _EXIT:
                ancestors.remove(frame[1])
                if frame[2]:
                    cur_path.pop()
                continue

            _, seg, node, depth, has_seg = frame
            node_type = type(node)
            if node is None:
                _charge_bytes(4)
            elif node_type is bool:
                _charge_bytes(4 if node else 5)
            elif node_type is int:
                _charge_int(node)
            elif node_type is float:
                if not math.isfinite(node):
                    raise SubjectAccessValidationError(
                        "non-finite float is not valid JSON")
                _charge_bytes(3 if node == 0.0 else len(repr(node)))
            elif node_type is str:
                _charge_str(node, "string")
            elif node_type is list or node_type is dict:
                obj_id = id(node)
                if obj_id in ancestors:
                    raise SubjectAccessValidationError(
                        "cyclic container reference detected")
                child_count = len(node)
                if child_count > 0:
                    if visits + child_count > visit_cap:
                        raise SubjectAccessValidationError(
                            f"visit budget exceeded (max_visits={visit_cap})")
                    next_depth = depth + 1
                    if next_depth > depth_cap:
                        raise SubjectAccessValidationError(
                            f"nesting depth exceeded (max_depth={depth_cap})")
                    _charge_bytes(
                        child_count + 1 if node_type is list
                        else 2 * child_count + 1)
                    visits += child_count
                    ancestors.add(obj_id)
                    if has_seg:
                        cur_path.append(seg)
                    path_tuple = tuple(cur_path)
                    stack.append((_EXIT, obj_id, has_seg))
                    children = (
                        ((i, node[i]) for i in range(child_count - 1, -1, -1))
                        if node_type is list
                        else reversed(node.items())
                    )
                    for child_seg, child in children:
                        if node_type is dict:
                            _charge_str(child_seg, "dict key")
                        ct = type(child)
                        if (ct is list or ct is dict) and id(child) in ancestors:
                            raise SubjectAccessValidationError(
                                "cyclic container reference detected")
                        stack.append((_VISIT, child_seg, child, next_depth, True))
                    yield (path_tuple, node)
                    continue
                _charge_bytes(2)
            else:
                raise SubjectAccessValidationError(
                    f"unsupported JSON value type: {node_type.__name__}")

            if has_seg:
                cur_path.append(seg)
                path_tuple = tuple(cur_path)
                cur_path.pop()
            else:
                path_tuple = ()
            yield (path_tuple, node)

    return _walk()


def validate_json_value(
    value: Any, *, max_depth: int = MAX_DEPTH, max_visits: int = MAX_VISITS,
    max_string_bytes: int = MAX_STRING_BYTES,
    max_total_bytes: int = MAX_TOTAL_BYTES,
    max_int_digits: int = MAX_INT_DIGITS,
) -> None:
    """Validate `value` fail-closed against exact JSON, depth, visit, and DAG rules."""
    for _ in walk_json_preorder(
        value, max_depth=max_depth, max_visits=max_visits,
        max_string_bytes=max_string_bytes, max_total_bytes=max_total_bytes,
        max_int_digits=max_int_digits,
    ):
        pass


def _is_default_ignorable_reserved(cp: int) -> bool:
    return (
        cp == 0x2065
        or 0xFFF0 <= cp <= 0xFFF8
        or cp == 0xE0000
        or 0xE0002 <= cp <= 0xE001F
        or 0xE0080 <= cp <= 0xE00FF
        or 0xE01F0 <= cp <= 0xE0FFF
    )


def _is_unicode_noncharacter(cp: int) -> bool:
    return 0xFDD0 <= cp <= 0xFDEF or (cp & 0xFFFE) == 0xFFFE


def _is_format_invisible(ch: str) -> bool:
    cp = ord(ch)
    return (
        unicodedata.category(ch) in _FORMAT_INVISIBLE_CATEGORIES
        or ch in _EXTRA_INVISIBLE_CHARS
        or _is_default_ignorable_reserved(cp)
        or _is_unicode_noncharacter(cp)
    )


def _is_invisible(ch: str) -> bool:
    return (
        unicodedata.category(ch) in _CONTROL_CATEGORIES
        or _is_format_invisible(ch)
    )


def _strip_format_invisibles_unchecked(text: str) -> str:
    return "".join(ch for ch in text if not _is_format_invisible(ch))


def _strip_invisibles_unchecked(text: str) -> str:
    return "".join(ch for ch in text if not _is_invisible(ch))


def _nfkc_casefold_unchecked(text: str) -> str:
    folded = unicodedata.normalize("NFKD", text).casefold()
    folded = unicodedata.normalize("NFKD", folded).casefold()
    return unicodedata.normalize("NFKC", folded)


def strip_invisible_chars(
    value: str, *, max_string_bytes: int = MAX_STRING_BYTES,
) -> str:
    """Remove format/control/separator/blank-filler characters from an exact `str`."""
    str_cap = _require_positive_int(max_string_bytes, "max_string_bytes")
    return _strip_invisibles_unchecked(
        _validate_str(value, max_string_bytes=str_cap, label="string"))


def nfkc_casefold(
    value: str, *, max_string_bytes: int = MAX_STRING_BYTES,
) -> str:
    """Apply idempotent Unicode §3.13 D146 `toNFKC_Casefold` (`NFKD -> casefold -> NFKD -> casefold -> NFKC`) closure."""
    str_cap = _require_positive_int(max_string_bytes, "max_string_bytes")
    return _nfkc_casefold_unchecked(
        _validate_str(value, max_string_bytes=str_cap, label="string"))


def _is_strict_uuid_hex(body: str) -> bool:
    length = len(body)
    if length == 32:
        return all(ch in _ASCII_HEX_LOWER for ch in body)
    if length == 36:
        return (
            body[8] == "-"
            and body[13] == "-"
            and body[18] == "-"
            and body[23] == "-"
            and all(
                ch in _ASCII_HEX_LOWER
                for idx, ch in enumerate(body)
                if idx not in _UUID_HYPHEN_INDICES
            )
        )
    return False


def _maybe_canonical_uuid(text: str) -> str:
    if not text.isascii():
        return text
    lowered = text.lower()
    if lowered.startswith("urn:uuid:"):
        body = lowered[9:]
    elif len(lowered) in (34, 38) and lowered[0] == "{" and lowered[-1] == "}":
        body = lowered[1:-1]
    else:
        body = lowered
    if not _is_strict_uuid_hex(body):
        return text
    return str(uuid.UUID(body))


def canonical_identity(
    value: str, *, max_string_bytes: int = MAX_STRING_BYTES,
) -> str:
    """Normalize an identity reference fail-closed for matching and redaction."""
    str_cap = _require_positive_int(max_string_bytes, "max_string_bytes")
    raw = _validate_str(value, max_string_bytes=str_cap, label="identity")
    normalized = _nfkc_casefold_unchecked(_strip_invisibles_unchecked(raw)).strip()
    if not normalized:
        raise SubjectAccessValidationError("identity must not be empty")
    if normalized == _REDACTION_MARKER_CF:
        raise SubjectAccessValidationError("identity must not be REDACTION_MARKER")
    if normalized.startswith(_REPORTER_OF_PREFIX):
        suffix = normalized[len(_REPORTER_OF_PREFIX):].strip()
        if not suffix or suffix == _REDACTION_MARKER_CF:
            raise SubjectAccessValidationError(
                "reporter-of identity must carry a non-empty non-redacted id")
        if suffix.startswith(_REPORTER_OF_PREFIX):
            raise SubjectAccessValidationError(
                "reporter-of identity must not nest reporter-of: prefix")
        return f"{_REPORTER_OF_PREFIX}{_maybe_canonical_uuid(suffix)}"
    return _maybe_canonical_uuid(normalized)


def canonical_report_id(
    value: str, *, max_string_bytes: int = MAX_STRING_BYTES,
) -> str:
    """Normalize UUID or non-UUID report IDs case-insensitively and fail-closed."""
    str_cap = _require_positive_int(max_string_bytes, "max_string_bytes")
    raw = _validate_str(value, max_string_bytes=str_cap, label="report_id")
    for ch in raw:
        if unicodedata.category(ch) in _CONTROL_CATEGORIES:
            raise SubjectAccessValidationError(
                "report_id must not contain control or line-separator chars")
    stripped = _strip_format_invisibles_unchecked(raw)
    normalized = _nfkc_casefold_unchecked(stripped).strip()
    if not normalized:
        raise SubjectAccessValidationError("report_id must not be empty")
    if normalized == _REDACTION_MARKER_CF:
        raise SubjectAccessValidationError("report_id must not be REDACTION_MARKER")
    if normalized.startswith(_REPORTER_OF_PREFIX):
        raise SubjectAccessValidationError(
            "report_id must not start with reserved reporter-of: prefix")
    return _maybe_canonical_uuid(normalized)


def canonical_token(
    value: str, *, max_string_bytes: int = MAX_STRING_BYTES,
) -> str:
    """Strictly normalize an ASCII control/enum token without Unicode confusables."""
    str_cap = _require_positive_int(max_string_bytes, "max_string_bytes")
    raw = _validate_str(value, max_string_bytes=str_cap, label="token")
    for ch in raw:
        if unicodedata.category(ch) in _CONTROL_CATEGORIES:
            raise SubjectAccessValidationError(
                "token must not contain control or line-separator chars")
    cleaned = _strip_format_invisibles_unchecked(raw).strip(" ")
    if not cleaned:
        raise SubjectAccessValidationError("token must not be empty")
    for ch in cleaned:
        code = ord(ch)
        if code < 0x21 or code > 0x7E:
            raise SubjectAccessValidationError(
                "token must contain strictly printable non-space ASCII")
    lowered = cleaned.lower()
    if lowered == _REDACTION_MARKER_CF:
        raise SubjectAccessValidationError("token must not be REDACTION_MARKER")
    return lowered


def canonical_appeal_via(
    value: str, *, max_string_bytes: int = MAX_STRING_BYTES,
) -> str:
    """Normalize an appeal `via` token deterministically (e.g. `self_asserted`)."""
    return canonical_token(value, max_string_bytes=max_string_bytes)


def canonical_claim_kind(
    value: str, *, max_string_bytes: int = MAX_STRING_BYTES,
) -> str:
    """Normalize a claim `kind` token deterministically (e.g. `uncovered_claim`)."""
    return canonical_token(value, max_string_bytes=max_string_bytes)


def _normalize_neg_zero(root: Any) -> Any:
    if type(root) is float:
        return 0.0 if root == 0.0 else root
    if type(root) is not list and type(root) is not dict:
        return root
    clone_root: Any = [] if type(root) is list else {}
    stack: list[tuple[Any, Any]] = [(root, clone_root)]
    while stack:
        src, dst = stack.pop()
        if type(src) is list:
            for item in src:
                it = type(item)
                if it is float and item == 0.0:
                    dst.append(0.0)
                elif it is list:
                    child: Any = []
                    dst.append(child)
                    stack.append((item, child))
                elif it is dict:
                    child = {}
                    dst.append(child)
                    stack.append((item, child))
                else:
                    dst.append(item)
        else:
            for k, item in src.items():
                it = type(item)
                if it is float and item == 0.0:
                    dst[k] = 0.0
                elif it is list:
                    child = []
                    dst[k] = child
                    stack.append((item, child))
                elif it is dict:
                    child = {}
                    dst[k] = child
                    stack.append((item, child))
                else:
                    dst[k] = item
    return clone_root


def canonical_bundle_bytes(
    value: Any, *, max_depth: int = MAX_DEPTH, max_visits: int = MAX_VISITS,
    max_string_bytes: int = MAX_STRING_BYTES,
    max_total_bytes: int = MAX_TOTAL_BYTES,
    max_int_digits: int = MAX_INT_DIGITS,
) -> bytes:
    """Validate `value` and emit deterministic UTF-8 canonical JSON bytes."""
    has_neg_zero = False
    for _, node in walk_json_preorder(
        value, max_depth=max_depth, max_visits=max_visits,
        max_string_bytes=max_string_bytes, max_total_bytes=max_total_bytes,
        max_int_digits=max_int_digits,
    ):
        if type(node) is float and node == 0.0 and math.copysign(1.0, node) < 0.0:
            has_neg_zero = True
    target = _normalize_neg_zero(value) if has_neg_zero else value
    try:
        rendered = json.dumps(
            target, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False)
    except RecursionError as exc:
        raise SubjectAccessValidationError(
            "nesting depth exceeded serializer recursion limit") from exc
    return rendered.encode("utf-8")


def canonical_bundle_sha256(
    value: Any, *, max_depth: int = MAX_DEPTH, max_visits: int = MAX_VISITS,
    max_string_bytes: int = MAX_STRING_BYTES,
    max_total_bytes: int = MAX_TOTAL_BYTES,
    max_int_digits: int = MAX_INT_DIGITS,
) -> str:
    """Validate `value` and return the hex SHA-256 of its canonical JSON bytes."""
    return hashlib.sha256(canonical_bundle_bytes(
        value, max_depth=max_depth, max_visits=max_visits,
        max_string_bytes=max_string_bytes, max_total_bytes=max_total_bytes,
        max_int_digits=max_int_digits,
    )).hexdigest()


def _is_implicated_refs_key(key: str) -> bool:
    return _nfkc_casefold_unchecked(_strip_invisibles_unchecked(key)).strip() in IMPLICATED_REF_KEYS


def collect_implicated_refs(
    value: Any, *, max_depth: int = MAX_DEPTH, max_visits: int = MAX_VISITS,
    max_string_bytes: int = MAX_STRING_BYTES,
    max_total_bytes: int = MAX_TOTAL_BYTES,
    max_int_digits: int = MAX_INT_DIGITS,
) -> frozenset[str]:
    """Iteratively collect all canonical implicated identity refs in `value`."""
    str_cap = _require_positive_int(max_string_bytes, "max_string_bytes")
    refs: set[str] = set()
    ident_cache: dict[int, tuple[str, str]] = {}
    implicated_root_depth: int | None = None

    for path, node in walk_json_preorder(
        value, max_depth=max_depth, max_visits=max_visits,
        max_string_bytes=str_cap, max_total_bytes=max_total_bytes,
        max_int_digits=max_int_digits,
    ):
        depth = len(path)
        if implicated_root_depth is not None and depth <= implicated_root_depth:
            implicated_root_depth = None
        if implicated_root_depth is None and depth > 0:
            last_seg = path[-1]
            if type(last_seg) is str and _is_implicated_refs_key(last_seg):
                implicated_root_depth = depth
        if implicated_root_depth is not None:
            node_type = type(node)
            if node_type is str:
                nid = id(node)
                cached = ident_cache.get(nid)
                if cached is not None and cached[0] is node:
                    refs.add(cached[1])
                else:
                    norm = canonical_identity(node, max_string_bytes=str_cap)
                    ident_cache[nid] = (node, norm)
                    refs.add(norm)
            elif node_type is list or node_type is dict:
                continue
            else:
                raise SubjectAccessValidationError(
                    "implicated_refs entry must be str, list, or dict, "
                    f"got {node_type.__name__}")

    return frozenset(refs)
