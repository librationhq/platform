#!/usr/bin/env python3
"""road/verify_reviewer_model.py: deterministic served-model attestation from a harness transcript.

    verify_reviewer_model.py --transcript FILE [--expected-model MODEL]
                             [--verdict-file FILE] [--maker-model MODEL]
                             [--lineages-file FILE] [--max-bytes N] [--json]

Reads a JSONL harness transcript strictly (fail-closed) and extracts served-model identifiers ONLY from
structured harness metadata fields on allowlisted assistant/response/session records — never from untrusted
user, tool, or assistant prose text. Cross-family separation reads its lineage mapping from a founder-owned
TOML file (`road/model_lineages.toml` by default) and fails closed on unknown or ambiguous lineages.
Never prints raw transcript or verdict body content.

Exit codes:
    0  served-model attestation verified
    1  attestation or policy verification failed (missing/mixed model, mismatch, unknown/same lineage, verdict error)
    2  usage, I/O, lineage-config, or transcript format/parse error

Standard library only; runs on Python 3.12+."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import errno
import json
import os
import re
import stat
import sys
import tomllib
from typing import Iterable

MAX_TRANSCRIPT_BYTES = 64 * 1024 * 1024
MAX_VERDICT_BYTES = 1 * 1024 * 1024
MAX_LINEAGES_BYTES = 1 * 1024 * 1024

DEFAULT_LINEAGES_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model_lineages.toml")

EXIT_OK = 0
EXIT_VERIFICATION_FAILED = 1
EXIT_IO_ERROR = 2

VERDICTS = ("PASS", "BLOCK", "CANNOT JUDGE")
TRUSTED_RECORD_TYPES = frozenset({
    "assistant",
    "response",
    "model_response",
    "turn_context",
    "response_metadata",
    "session_meta",
})
METADATA_CONTAINERS = ("message", "metadata", "turn_metadata", "harness_metadata")
MODEL_KEYS = ("served_model", "model")

_MODEL_ID_RE = re.compile(r"\A[A-Za-z0-9][A-Za-z0-9._:/@-]{0,127}\Z", re.ASCII)
_SEGMENT_RE = re.compile(r"\A[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?\Z", re.ASCII)
_TAG_RE = re.compile(r"\A[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?\Z", re.ASCII)
_REVISION_RE = re.compile(r"\A[A-Za-z0-9](?:[A-Za-z0-9_-]*[A-Za-z0-9])?\Z", re.ASCII)
_ASCII_LETTER_RE = re.compile(r"[A-Za-z]", re.ASCII)

_LINEAGE_NAME_RE = re.compile(r"\A[a-z0-9][a-z0-9_-]{0,63}\Z", re.ASCII)
_LINEAGE_PREFIX_RE = re.compile(r"\A[a-z0-9][a-z0-9._-]{0,127}\Z", re.ASCII)

_HEADER_KV_RE = re.compile(r"\A[A-Za-z][A-Za-z0-9 _-]{0,40}:[ \t]+", re.ASCII)
_VERDICT_MODEL_LINE_RE = re.compile(r"\Aserved[-_ ]model:[ \t]*(.*)\Z", re.IGNORECASE | re.ASCII)
_FINDING_LINE_RE = re.compile(r"\AFINDING\b", re.ASCII)
_NON_REASON_PREFIX_RE = re.compile(r"\A(?:```|~~~|#|<!--|FINDING\b)", re.ASCII)

_IO_ERROR_CODES = frozenset({
    "invalid_argument",
    "invalid_expected_model",
    "invalid_maker_model",
    "invalid_lineages_config",
    "missing_file",
    "symlink_refused",
    "non_regular_file",
    "file_too_large",
    "unreadable_file",
    "invalid_utf8",
    "empty_transcript",
    "malformed_json",
    "non_object_record",
    "duplicate_json_key",
    "invalid_record_structure",
    "invalid_model_value",
    "conflicting_record_models",
})


class AttestationError(Exception):
    """Fail-closed attestation or input error carrying a stable machine code."""

    def __init__(self, code: str, message: str, exit_code: int = EXIT_VERIFICATION_FAILED) -> None:
        super().__init__(message)
        self.code = code
        self.exit_code = exit_code


class _DuplicateKeyError(ValueError):
    """Raised when a single JSON object declares the same key more than once."""


@dataclass(frozen=True)
class VerificationResult:
    ok: bool
    served_model: str | None
    served_models: list[str]
    model_family: str | None
    attested_records: int
    total_records: int
    verdict: str | None
    verdict_model: str | None
    expected_model: str | None
    maker_model: str | None
    maker_family: str | None
    cross_family: bool | None
    error_code: str | None
    reason: str

    def to_dict(self) -> dict[str, object]:
        return {
            "ok": self.ok,
            "served_model": self.served_model,
            "served_models": list(self.served_models),
            "model_family": self.model_family,
            "attested_records": self.attested_records,
            "total_records": self.total_records,
            "verdict": self.verdict,
            "verdict_model": self.verdict_model,
            "expected_model": self.expected_model,
            "maker_model": self.maker_model,
            "maker_family": self.maker_family,
            "cross_family": self.cross_family,
            "error_code": self.error_code,
            "reason": self.reason,
        }


def is_valid_model_id(value: object) -> bool:
    """Return True iff `value` is a strict, single-token ASCII served-model identifier."""
    if type(value) is not str or not _MODEL_ID_RE.fullmatch(value):
        return False
    if ":" in value:
        head, tag = value.split(":", 1)
        if not _TAG_RE.fullmatch(tag):
            return False
    elif "@" in value:
        head, revision = value.split("@", 1)
        if not _REVISION_RE.fullmatch(revision):
            return False
    else:
        head = value
    segments = head.split("/")
    if not all(_SEGMENT_RE.fullmatch(seg) for seg in segments):
        return False
    return bool(_ASCII_LETTER_RE.search(segments[-1]))


def _strip_leading_bom(text: str) -> str:
    return text[1:] if text.startswith("\ufeff") else text


def _split_lines_strict(text: str) -> list[str]:
    """Split text strictly on LF (stripping a single trailing CR per line); never splits on U+2028/U+2029."""
    if not text:
        return []
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return [line[:-1] if line.endswith("\r") else line for line in lines]


def _strict_object_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    obj: dict[str, object] = {}
    for key, val in pairs:
        if key in obj:
            raise _DuplicateKeyError(f"duplicate key: {key}")
        obj[key] = val
    return obj


def _reject_json_constant(token: str) -> object:
    raise ValueError(f"disallowed JSON constant: {token}")


def _read_regular_utf8_file(path: str | os.PathLike[str], max_bytes: int) -> str:
    """Open a regular non-symlink file non-blockingly, enforce a strict byte bound, and decode strict UTF-8."""
    if type(max_bytes) is not int or max_bytes <= 0:
        raise AttestationError("invalid_argument", "max_bytes must be a positive integer", EXIT_IO_ERROR)
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    try:
        fd = os.open(path, flags)
    except (ValueError, TypeError):
        raise AttestationError("invalid_argument", "input path is invalid", EXIT_IO_ERROR) from None
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            raise AttestationError("symlink_refused", "refusing symbolic link input", EXIT_IO_ERROR) from None
        if exc.errno == errno.ENOENT:
            raise AttestationError("missing_file", "input file does not exist", EXIT_IO_ERROR) from None
        if exc.errno == errno.EISDIR:
            raise AttestationError("non_regular_file", "input path is not a regular file", EXIT_IO_ERROR) from None
        if os.path.islink(path):
            raise AttestationError("symlink_refused", "refusing symbolic link input", EXIT_IO_ERROR) from None
        raise AttestationError("unreadable_file", f"cannot open input file (errno {exc.errno})", EXIT_IO_ERROR) from None

    chunks: list[bytes] = []
    total = 0
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise AttestationError("non_regular_file", "input path is not a regular file", EXIT_IO_ERROR)
        if st.st_size > max_bytes:
            raise AttestationError("file_too_large", f"input exceeds {max_bytes} byte limit", EXIT_IO_ERROR)
        while True:
            remaining = (max_bytes + 1) - total
            chunk = os.read(fd, min(65536, remaining))
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                raise AttestationError("file_too_large", f"input exceeds {max_bytes} byte limit", EXIT_IO_ERROR)
            chunks.append(chunk)
    except OSError as exc:
        raise AttestationError("unreadable_file", f"cannot read input file (errno {exc.errno})", EXIT_IO_ERROR) from None
    finally:
        os.close(fd)

    try:
        return _strip_leading_bom(b"".join(chunks).decode("utf-8"))
    except UnicodeDecodeError:
        raise AttestationError("invalid_utf8", "input file is not valid UTF-8", EXIT_IO_ERROR) from None


def load_lineages(path: str | os.PathLike[str] | None = None) -> dict[str, tuple[str, ...]]:
    """Load and strictly validate a founder-owned `[lineages]` TOML mapping."""
    target = DEFAULT_LINEAGES_PATH if path is None else path
    try:
        text = _read_regular_utf8_file(target, MAX_LINEAGES_BYTES)
    except AttestationError as exc:
        raise AttestationError(
            "invalid_lineages_config",
            f"cannot load lineages config ({exc.code})",
            EXIT_IO_ERROR,
        ) from None
    try:
        raw = tomllib.loads(text)
    except tomllib.TOMLDecodeError:
        raise AttestationError(
            "invalid_lineages_config",
            "lineages config is not valid TOML",
            EXIT_IO_ERROR,
        ) from None
    if set(raw) != {"lineages"} or not isinstance(raw["lineages"], dict) or not raw["lineages"]:
        raise AttestationError(
            "invalid_lineages_config",
            "lineages config must contain only a non-empty [lineages] table",
            EXIT_IO_ERROR,
        )
    out: dict[str, tuple[str, ...]] = {}
    seen_prefixes: dict[str, str] = {}
    for name, prefixes in raw["lineages"].items():
        if type(name) is not str or not _LINEAGE_NAME_RE.fullmatch(name):
            raise AttestationError(
                "invalid_lineages_config",
                "lineages config contains an invalid lineage name",
                EXIT_IO_ERROR,
            )
        if not isinstance(prefixes, list) or not prefixes:
            raise AttestationError(
                "invalid_lineages_config",
                f"lineage {name} must declare a non-empty list of prefixes",
                EXIT_IO_ERROR,
            )
        cleaned: list[str] = []
        for pref in prefixes:
            if type(pref) is not str or not _LINEAGE_PREFIX_RE.fullmatch(pref.lower()):
                raise AttestationError(
                    "invalid_lineages_config",
                    f"lineage {name} contains an invalid prefix entry",
                    EXIT_IO_ERROR,
                )
            norm_pref = pref.lower()
            owner = seen_prefixes.get(norm_pref)
            if owner is not None and owner != name:
                raise AttestationError(
                    "invalid_lineages_config",
                    f"duplicate prefix declared across lineages {owner} and {name}",
                    EXIT_IO_ERROR,
                )
            seen_prefixes[norm_pref] = name
            cleaned.append(norm_pref)
        out[name] = tuple(cleaned)
    return out


def _prefix_matches_candidate(candidate: str, prefix: str) -> bool:
    if prefix.endswith(("-", ".")):
        return candidate.startswith(prefix)
    if candidate == prefix:
        return True
    return candidate.startswith(prefix) and candidate[len(prefix)] in ("-", ".", "_")


def resolve_lineage(model_id: str, lineages: dict[str, tuple[str, ...]]) -> str:
    """Resolve `model_id` to its sole canonical lineage or fail closed with `unknown_model_lineage`."""
    if not is_valid_model_id(model_id):
        raise ValueError("invalid model identifier")
    normalized = model_id.lower()
    for sep in (":", "@"):
        if sep in normalized:
            normalized = normalized.split(sep, 1)[0]
    target = normalized.rsplit("/", 1)[-1]

    matched: set[str] = set()
    for lineage_name, prefixes in lineages.items():
        if any(_prefix_matches_candidate(target, pref) for pref in prefixes):
            matched.add(lineage_name)

    if len(matched) == 0:
        raise AttestationError(
            "unknown_model_lineage",
            f"model {model_id} matches no configured lineage",
            EXIT_VERIFICATION_FAILED,
        )
    if len(matched) > 1:
        raise AttestationError(
            "unknown_model_lineage",
            f"model {model_id} ambiguously matches multiple lineages: {', '.join(sorted(matched))}",
            EXIT_VERIFICATION_FAILED,
        )
    return next(iter(matched))


def parse_verdict_text(text: str) -> tuple[str, str]:
    """Extract `(verdict, declared_served_model)` strictly from a findings/verdict document."""
    lines = _split_lines_strict(_strip_leading_bom(text))
    if not lines:
        raise AttestationError("verdict_missing_header", "verdict file is empty", EXIT_VERIFICATION_FAILED)
    first = lines[0].strip(" \t")
    if not first.startswith("VERDICT: ") or first[9:] not in VERDICTS:
        raise AttestationError(
            "verdict_missing_header",
            "verdict first line must be `VERDICT: PASS`, `VERDICT: BLOCK`, or `VERDICT: CANNOT JUDGE`",
            EXIT_VERIFICATION_FAILED,
        )
    verdict = first[9:]
    if verdict == "BLOCK" and not any(_FINDING_LINE_RE.match(line) for line in lines[1:]):
        raise AttestationError(
            "verdict_block_missing_finding",
            "a BLOCK verdict must contain at least one line starting with FINDING",
            EXIT_VERIFICATION_FAILED,
        )

    start_idx = 1
    if verdict == "CANNOT JUDGE" and len(lines) > 1:
        second = lines[1]
        if (
            second.strip(" \t")
            and second[0] not in " \t"
            and not _NON_REASON_PREFIX_RE.match(second)
            and not _VERDICT_MODEL_LINE_RE.match(second)
            and not _HEADER_KV_RE.match(second)
        ):
            start_idx = 2

    matches: list[str] = []
    for line in lines[start_idx:]:
        if _FINDING_LINE_RE.match(line):
            break
        m = _VERDICT_MODEL_LINE_RE.match(line)
        if m is not None:
            matches.append(m.group(1))
            continue
        if not _HEADER_KV_RE.match(line):
            break

    if not matches:
        raise AttestationError(
            "verdict_missing_served_model",
            "verdict declares no `Served model:` header line",
            EXIT_VERIFICATION_FAILED,
        )
    if len(matches) > 1:
        raise AttestationError(
            "verdict_multiple_served_models",
            f"verdict declares {len(matches)} served-model lines; expected exactly one",
            EXIT_VERIFICATION_FAILED,
        )
    raw_value = matches[0].strip(" \t")
    if len(raw_value) >= 2 and raw_value[0] == "`" and raw_value[-1] == "`":
        raw_value = raw_value[1:-1]
    if not is_valid_model_id(raw_value):
        raise AttestationError(
            "verdict_invalid_served_model",
            "verdict `Served model:` value is not a valid model identifier",
            EXIT_VERIFICATION_FAILED,
        )
    return verdict, raw_value


def _is_synthetic_api_error_record(record: dict[str, object]) -> bool:
    """Return True strictly for synthetic API error assistant stubs carrying no other model metadata."""
    if record.get("type") != "assistant" or record.get("isApiErrorMessage") is not True:
        return False
    if "role" in record and record["role"] != "assistant":
        return False
    msg = record.get("message")
    if not isinstance(msg, dict) or msg.get("model") != "<synthetic>":
        return False
    if "role" in msg and msg["role"] != "assistant":
        return False
    if "served_model" in msg:
        return False
    if any(k in record for k in MODEL_KEYS):
        return False
    for container_key in ("metadata", "turn_metadata", "harness_metadata", "payload"):
        sub = record.get(container_key)
        if isinstance(sub, dict) and any(k in sub for k in MODEL_KEYS):
            return False
    return True


def _extract_models_from_containers(
    containers: list[tuple[str, dict[str, object]]],
    *,
    lineno: int,
    rec_type: str | None,
) -> set[str]:
    record_models: set[str] = set()
    for container_name, obj in containers:
        for model_key in MODEL_KEYS:
            if model_key in obj:
                val = obj[model_key]
                if (
                    rec_type == "session_meta"
                    and container_name == "payload"
                    and model_key == "model"
                    and val is None
                ):
                    continue
                if not is_valid_model_id(val):
                    raise AttestationError(
                        "invalid_model_value",
                        f"invalid {model_key} value in {container_name} at line {lineno}",
                        EXIT_IO_ERROR,
                    )
                record_models.add(val)
    if len(record_models) > 1:
        raise AttestationError(
            "conflicting_record_models",
            f"conflicting served-model fields at line {lineno}",
            EXIT_IO_ERROR,
        )
    return record_models


def parse_transcript_lines(lines: Iterable[str]) -> tuple[list[str], int, int]:
    """Parse JSONL transcript lines strictly and return `(sorted_served_models, attested_records, total_records)`."""
    observed: set[str] = set()
    attested_records = 0
    total_records = 0

    for lineno, raw_line in enumerate(lines, 1):
        if not raw_line.strip():
            continue
        total_records += 1
        try:
            record = json.loads(
                raw_line,
                object_pairs_hook=_strict_object_pairs,
                parse_constant=_reject_json_constant,
            )
        except _DuplicateKeyError:
            raise AttestationError(
                "duplicate_json_key",
                f"duplicate JSON key at line {lineno}",
                EXIT_IO_ERROR,
            ) from None
        except (ValueError, RecursionError):
            raise AttestationError(
                "malformed_json",
                f"malformed JSON at line {lineno}",
                EXIT_IO_ERROR,
            ) from None

        if not isinstance(record, dict):
            raise AttestationError(
                "non_object_record",
                f"non-object JSON record at line {lineno}",
                EXIT_IO_ERROR,
            )

        has_type = "type" in record
        rec_type = record.get("type")

        if has_type and rec_type == "PLANNER_RESPONSE":
            untrusted_planner = (
                record.get("source") != "MODEL"
                or ("role" in record and record["role"] != "assistant")
            )
            if untrusted_planner:
                if any(k in record for k in MODEL_KEYS):
                    raise AttestationError(
                        "invalid_record_structure",
                        f"untrusted PLANNER_RESPONSE carries model metadata at line {lineno}",
                        EXIT_IO_ERROR,
                    )
                continue
            record_models = _extract_models_from_containers([("record", record)], lineno=lineno, rec_type=rec_type)
            if len(record_models) == 1:
                observed.update(record_models)
                attested_records += 1
            continue

        if has_type and rec_type == "response_item":
            if "role" in record and record["role"] != "assistant":
                continue
            payload = record.get("payload")
            if not isinstance(payload, dict) or payload.get("type") != "message" or payload.get("role") != "assistant":
                continue
            record_models = _extract_models_from_containers([("payload", payload)], lineno=lineno, rec_type=rec_type)
            if len(record_models) == 1:
                observed.update(record_models)
                attested_records += 1
            continue

        if has_type:
            if not isinstance(rec_type, str) or rec_type not in TRUSTED_RECORD_TYPES:
                continue
        else:
            if record.get("role") != "assistant":
                continue

        if _is_synthetic_api_error_record(record):
            continue

        containers: list[tuple[str, dict[str, object]]] = [("record", record)]
        for key in METADATA_CONTAINERS:
            if key in record and record[key] is not None:
                val = record[key]
                if not isinstance(val, dict):
                    raise AttestationError(
                        "invalid_record_structure",
                        f"invalid {key} container at line {lineno}",
                        EXIT_IO_ERROR,
                    )
                containers.append((key, val))

        payload_obj: dict[str, object] | None = None
        if has_type and "payload" in record and record["payload"] is not None:
            payload = record["payload"]
            if isinstance(payload, dict):
                payload_obj = payload
                containers.append(("payload", payload))
            elif rec_type in ("turn_context", "session_meta"):
                raise AttestationError(
                    "invalid_record_structure",
                    f"invalid payload container at line {lineno}",
                    EXIT_IO_ERROR,
                )

        untrusted_container = False
        for name, obj in containers:
            if "role" in obj and obj["role"] != "assistant":
                untrusted_container = True
                break
            if name != "record" and "type" in obj:
                c_type = obj["type"]
                allowed_type = (
                    (isinstance(c_type, str) and c_type in TRUSTED_RECORD_TYPES)
                    or (c_type == "message" and obj.get("role") == "assistant")
                )
                if not allowed_type:
                    untrusted_container = True
                    break

        if untrusted_container:
            if rec_type == "assistant":
                raise AttestationError(
                    "invalid_record_structure",
                    f"untrusted nested container in assistant record at line {lineno}",
                    EXIT_IO_ERROR,
                )
            continue

        if (
            rec_type in ("response", "model_response")
            and payload_obj is not None
            and "type" not in payload_obj
            and payload_obj.get("role") != "assistant"
        ):
            containers = [(name, obj) for name, obj in containers if name != "payload"]

        record_models = _extract_models_from_containers(
            containers,
            lineno=lineno,
            rec_type=rec_type if isinstance(rec_type, str) else None,
        )
        if len(record_models) == 1:
            observed.update(record_models)
            attested_records += 1

    if total_records == 0:
        raise AttestationError("empty_transcript", "transcript contains no records", EXIT_IO_ERROR)
    return sorted(observed), attested_records, total_records


def _failure_result(
    *,
    error_code: str,
    reason: str,
    served_model: str | None = None,
    served_models: list[str] | None = None,
    model_fam: str | None = None,
    attested_records: int = 0,
    total_records: int = 0,
    verdict: str | None = None,
    verdict_model: str | None = None,
    expected_model: str | None = None,
    maker_model: str | None = None,
    maker_fam: str | None = None,
    cross_family: bool | None = None,
) -> VerificationResult:
    return VerificationResult(
        ok=False,
        served_model=served_model,
        served_models=list(served_models or ()),
        model_family=model_fam,
        attested_records=attested_records,
        total_records=total_records,
        verdict=verdict,
        verdict_model=verdict_model,
        expected_model=expected_model,
        maker_model=maker_model,
        maker_family=maker_fam,
        cross_family=cross_family,
        error_code=error_code,
        reason=reason,
    )


def verify_transcript(
    transcript_path: str | os.PathLike[str],
    *,
    expected_model: str | None = None,
    verdict_path: str | os.PathLike[str] | None = None,
    verdict_text: str | None = None,
    maker_model: str | None = None,
    lineages_path: str | os.PathLike[str] | None = None,
    max_transcript_bytes: int = MAX_TRANSCRIPT_BYTES,
    max_verdict_bytes: int = MAX_VERDICT_BYTES,
) -> VerificationResult:
    """Verify deterministic served-model attestation for a harness transcript."""
    if verdict_path is not None and verdict_text is not None:
        return _failure_result(
            error_code="invalid_argument",
            reason="verdict_path and verdict_text are mutually exclusive",
        )
    if verdict_text is not None:
        if type(verdict_text) is not str:
            return _failure_result(
                error_code="invalid_argument",
                reason="verdict_text must be a string",
            )
        if type(max_verdict_bytes) is not int or max_verdict_bytes <= 0:
            return _failure_result(
                error_code="invalid_argument",
                reason="max_verdict_bytes must be a positive integer",
            )
        if len(verdict_text.encode("utf-8")) > max_verdict_bytes:
            return _failure_result(
                error_code="file_too_large",
                reason=f"verdict_text exceeds {max_verdict_bytes} byte limit",
            )
    if expected_model is not None and not is_valid_model_id(expected_model):
        return _failure_result(
            error_code="invalid_expected_model",
            reason="expected_model is not a valid model identifier",
        )
    if maker_model is not None and not is_valid_model_id(maker_model):
        return _failure_result(
            error_code="invalid_maker_model",
            reason="maker_model is not a valid model identifier",
            expected_model=expected_model,
        )

    lineages: dict[str, tuple[str, ...]] | None = None
    if maker_model is not None or lineages_path is not None:
        try:
            lineages = load_lineages(lineages_path)
        except AttestationError as exc:
            return _failure_result(
                error_code=exc.code,
                reason=str(exc),
                expected_model=expected_model,
                maker_model=maker_model,
            )

    maker_fam: str | None = None
    if maker_model is not None:
        assert lineages is not None
        try:
            maker_fam = resolve_lineage(maker_model, lineages)
        except AttestationError as exc:
            return _failure_result(
                error_code=exc.code,
                reason=str(exc),
                expected_model=expected_model,
                maker_model=maker_model,
            )

    try:
        raw_transcript = _read_regular_utf8_file(transcript_path, max_transcript_bytes)
        served_models, attested_records, total_records = parse_transcript_lines(
            _split_lines_strict(raw_transcript)
        )
    except AttestationError as exc:
        return _failure_result(
            error_code=exc.code,
            reason=str(exc),
            expected_model=expected_model,
            maker_model=maker_model,
            maker_fam=maker_fam,
        )

    if len(served_models) == 0:
        return _failure_result(
            error_code="no_attested_model",
            reason="no served-model metadata found in trusted harness records",
            served_models=[],
            attested_records=attested_records,
            total_records=total_records,
            expected_model=expected_model,
            maker_model=maker_model,
            maker_fam=maker_fam,
        )

    if len(served_models) > 1:
        return _failure_result(
            error_code="mixed_served_models",
            reason=f"multiple served models observed in session: {', '.join(served_models)}",
            served_models=served_models,
            attested_records=attested_records,
            total_records=total_records,
            expected_model=expected_model,
            maker_model=maker_model,
            maker_fam=maker_fam,
        )

    sole_model = served_models[0]
    sole_family: str | None = None
    if maker_model is not None:
        assert lineages is not None
        try:
            sole_family = resolve_lineage(sole_model, lineages)
        except AttestationError as exc:
            return _failure_result(
                error_code=exc.code,
                reason=str(exc),
                served_model=sole_model,
                served_models=served_models,
                attested_records=attested_records,
                total_records=total_records,
                expected_model=expected_model,
                maker_model=maker_model,
                maker_fam=maker_fam,
            )
    else:
        optional_lineages = lineages
        if optional_lineages is None:
            try:
                optional_lineages = load_lineages(None)
            except AttestationError:
                optional_lineages = None
        if optional_lineages is not None:
            try:
                sole_family = resolve_lineage(sole_model, optional_lineages)
            except AttestationError:
                sole_family = None

    verdict: str | None = None
    verdict_model: str | None = None
    if verdict_path is not None or verdict_text is not None:
        try:
            doc = _read_regular_utf8_file(verdict_path, max_verdict_bytes) if verdict_path is not None else verdict_text
            assert doc is not None
            verdict, verdict_model = parse_verdict_text(doc)
        except AttestationError as exc:
            return _failure_result(
                error_code=exc.code,
                reason=str(exc),
                served_model=sole_model,
                served_models=served_models,
                model_fam=sole_family,
                attested_records=attested_records,
                total_records=total_records,
                expected_model=expected_model,
                maker_model=maker_model,
                maker_fam=maker_fam,
            )
        if verdict_model != sole_model:
            return _failure_result(
                error_code="verdict_model_mismatch",
                reason=f"verdict declares {verdict_model} but transcript attests {sole_model}",
                served_model=sole_model,
                served_models=served_models,
                model_fam=sole_family,
                attested_records=attested_records,
                total_records=total_records,
                verdict=verdict,
                verdict_model=verdict_model,
                expected_model=expected_model,
                maker_model=maker_model,
                maker_fam=maker_fam,
            )

    if expected_model is not None and sole_model != expected_model:
        return _failure_result(
            error_code="expected_model_mismatch",
            reason=f"expected {expected_model} but transcript attests {sole_model}",
            served_model=sole_model,
            served_models=served_models,
            model_fam=sole_family,
            attested_records=attested_records,
            total_records=total_records,
            verdict=verdict,
            verdict_model=verdict_model,
            expected_model=expected_model,
            maker_model=maker_model,
            maker_fam=maker_fam,
        )

    cross_family: bool | None = None
    if maker_fam is not None:
        cross_family = sole_family != maker_fam
        if not cross_family:
            return _failure_result(
                error_code="same_model_family",
                reason=f"reviewer lineage {sole_family} matches maker lineage {maker_fam}",
                served_model=sole_model,
                served_models=served_models,
                model_fam=sole_family,
                attested_records=attested_records,
                total_records=total_records,
                verdict=verdict,
                verdict_model=verdict_model,
                expected_model=expected_model,
                maker_model=maker_model,
                maker_fam=maker_fam,
                cross_family=False,
            )

    family_part = f" family={sole_family}" if sole_family is not None else ""
    return VerificationResult(
        ok=True,
        served_model=sole_model,
        served_models=served_models,
        model_family=sole_family,
        attested_records=attested_records,
        total_records=total_records,
        verdict=verdict,
        verdict_model=verdict_model,
        expected_model=expected_model,
        maker_model=maker_model,
        maker_family=maker_fam,
        cross_family=cross_family,
        error_code=None,
        reason=f"verified served_model={sole_model}{family_part} attested_records={attested_records}",
    )


def _sanitize_line(text: str) -> str:
    cleaned = "".join(ch if ch.isprintable() and ch not in "\r\n" else "?" for ch in str(text))
    cleaned = cleaned.replace("##[", "#\\x23[")
    if cleaned.lstrip().startswith("::"):
        cleaned = "\\" + cleaned
    return cleaned


def _exit_code_for(result: VerificationResult) -> int:
    if result.ok:
        return EXIT_OK
    if result.error_code in _IO_ERROR_CODES:
        return EXIT_IO_ERROR
    return EXIT_VERIFICATION_FAILED


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--transcript", required=True, help="path to JSONL harness transcript")
    parser.add_argument("--expected-model", default=None, help="expected served model requested by the brief")
    parser.add_argument("--verdict-file", default=None, help="path to reviewer findings/verdict file")
    parser.add_argument("--maker-model", default=None, help="maker served model (enforces distinct lineage)")
    parser.add_argument(
        "--lineages-file",
        default=None,
        help="path to TOML lineage config (default: road/model_lineages.toml)",
    )
    parser.add_argument(
        "--max-bytes",
        type=int,
        default=MAX_TRANSCRIPT_BYTES,
        help="maximum allowed transcript size in bytes",
    )
    parser.add_argument("--json", action="store_true", dest="as_json", help="emit machine-readable JSON output")
    args = parser.parse_args(argv)

    result = verify_transcript(
        args.transcript,
        expected_model=args.expected_model,
        verdict_path=args.verdict_file,
        maker_model=args.maker_model,
        lineages_path=args.lineages_file,
        max_transcript_bytes=args.max_bytes,
    )
    if args.as_json:
        print(json.dumps(result.to_dict(), sort_keys=True))
    elif result.ok:
        print(_sanitize_line(f"OK: {result.reason}"))
    else:
        print(_sanitize_line(f"FAIL [{result.error_code}]: {result.reason}"))
    return _exit_code_for(result)


if __name__ == "__main__":
    sys.exit(main())
