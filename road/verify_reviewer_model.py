#!/usr/bin/env python3
"""road/verify_reviewer_model.py: deterministic served-model attestation from a harness transcript.

    verify_reviewer_model.py --transcript FILE [--expected-model MODEL]
                             [--verdict-file FILE] [--maker-model MODEL]
                             [--max-bytes N] [--json]

Reads a JSONL harness transcript strictly (fail-closed) and extracts served-model identifiers ONLY from
structured harness metadata fields on assistant/response/session records — never from untrusted user,
tool, or assistant prose text. Fails closed on missing, unreadable, symlinked, oversize, non-UTF-8,
empty, malformed, non-object, duplicate-key, unattested, conflicting, or mixed-model transcripts, and on
any mismatch against `--expected-model`, `--verdict-file`, or cross-family separation against
`--maker-model`. Never prints raw transcript or verdict body content.

Exit codes:
    0  served-model attestation verified
    1  attestation or policy verification failed (missing/mixed model, mismatch, same family, verdict error)
    2  usage, I/O, or transcript format/parse error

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
from typing import Iterable

MAX_TRANSCRIPT_BYTES = 64 * 1024 * 1024
MAX_VERDICT_BYTES = 1 * 1024 * 1024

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

_MODEL_ID_RE = re.compile(r"\A[A-Za-z0-9][A-Za-z0-9._:/-]{0,127}\Z", re.ASCII)
_SEGMENT_RE = re.compile(r"\A[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?\Z", re.ASCII)
_TAG_RE = re.compile(r"\A[A-Za-z0-9][A-Za-z0-9._-]*\Z", re.ASCII)
_ASCII_LETTER_RE = re.compile(r"[A-Za-z]", re.ASCII)
_VERSION_TOKEN_RE = re.compile(r"\A(?:\d|[vr]\d)", re.ASCII)
_TRAILING_VERSION_RE = re.compile(r"\d+(?:\.\d+)*\Z", re.ASCII)
_VERDICT_MODEL_LINE_RE = re.compile(r"\A[ \t]*served[-_ ]model[ \t]*:[ \t]*(.*)\Z", re.IGNORECASE | re.ASCII)
_VERDICT_BOUNDARY_RE = re.compile(r"\A(?:```|~~~|#|FINDING\b)", re.ASCII)

_TIER_TOKENS = frozenset({
    "mini",
    "nano",
    "micro",
    "small",
    "medium",
    "large",
    "max",
    "pro",
    "plus",
    "ultra",
    "lite",
    "light",
    "fast",
    "turbo",
    "flash",
    "base",
    "chat",
    "instruct",
    "preview",
    "latest",
    "exp",
    "experimental",
    "thinking",
    "reasoning",
    "high",
    "xhigh",
    "low",
    "opus",
    "sonnet",
    "haiku",
    "coder",
    "codex",
    "vision",
    "instant",
    "realtime",
    "audio",
    "embed",
    "distill",
    "air",
    "spark",
})

_IO_ERROR_CODES = frozenset({
    "invalid_argument",
    "invalid_expected_model",
    "invalid_maker_model",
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
    else:
        head = value
    segments = head.split("/")
    if not all(_SEGMENT_RE.fullmatch(seg) for seg in segments):
        return False
    return bool(_ASCII_LETTER_RE.search(segments[-1]))


def model_family(model_id: str) -> str:
    """Derive a deterministic model family identifier from `model_id`."""
    if not is_valid_model_id(model_id):
        raise ValueError("invalid model identifier")
    normalized = model_id.lower()
    if ":" in normalized:
        normalized = normalized.split(":", 1)[0]
    if "/" in normalized:
        normalized = normalized.rsplit("/", 1)[1]
    parts = re.split(r"([-_])", normalized, maxsplit=1)
    head = parts[0]
    tail = "".join(parts[1:])
    if "." in head:
        dot_parts = head.split(".")
        prefix_end = len(dot_parts)
        for idx, part in enumerate(dot_parts):
            if _VERSION_TOKEN_RE.match(part):
                prefix_end = idx
                break
        if prefix_end >= 2:
            head = ".".join(dot_parts[prefix_end - 1:])
            normalized = head + tail
    tokens = [tok for tok in re.split(r"[-_.]+", normalized) if tok]
    if not tokens:
        raise ValueError("cannot derive model family")
    seen_alpha = bool(_ASCII_LETTER_RE.search(tokens[0]))
    for idx in range(1, len(tokens)):
        if seen_alpha and _VERSION_TOKEN_RE.match(tokens[idx]):
            tokens = tokens[:idx]
            break
        if _ASCII_LETTER_RE.search(tokens[idx]):
            seen_alpha = True
    while True:
        stripped = _TRAILING_VERSION_RE.sub("", tokens[-1])
        if stripped != tokens[-1] and sum(ch.isalpha() for ch in stripped) >= 2:
            tokens[-1] = stripped
        if len(tokens) > 1 and tokens[-1] in _TIER_TOKENS:
            tokens.pop()
            continue
        break
    family = "-".join(tokens)
    if not _ASCII_LETTER_RE.search(family):
        raise ValueError("cannot derive model family")
    return family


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
    """Open a regular non-symlink file atomically, enforce a strict byte bound, and decode strict UTF-8."""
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
        return b"".join(chunks).decode("utf-8")
    except UnicodeDecodeError:
        raise AttestationError("invalid_utf8", "input file is not valid UTF-8", EXIT_IO_ERROR) from None


def parse_verdict_text(text: str) -> tuple[str, str]:
    """Extract `(verdict, declared_served_model)` strictly from a findings/verdict document."""
    lines = _split_lines_strict(text)
    if not lines:
        raise AttestationError("verdict_missing_header", "verdict file is empty", EXIT_VERIFICATION_FAILED)
    first = lines[0].strip()
    if not first.startswith("VERDICT: ") or first[9:] not in VERDICTS:
        raise AttestationError(
            "verdict_missing_header",
            "verdict first line must be `VERDICT: PASS`, `VERDICT: BLOCK`, or `VERDICT: CANNOT JUDGE`",
            EXIT_VERIFICATION_FAILED,
        )
    verdict = first[9:]
    matches: list[str] = []
    for line in lines[1:]:
        stripped = line.strip()
        if not stripped or _VERDICT_BOUNDARY_RE.match(stripped):
            break
        m = _VERDICT_MODEL_LINE_RE.match(line)
        if m is not None:
            matches.append(m.group(1))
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
        if has_type:
            if not isinstance(rec_type, str) or rec_type not in TRUSTED_RECORD_TYPES:
                continue
        else:
            if record.get("role") != "assistant":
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

        if payload_obj is not None and "type" in payload_obj:
            p_type = payload_obj["type"]
            allowed_payload = (
                (isinstance(p_type, str) and p_type in TRUSTED_RECORD_TYPES)
                or (p_type == "message" and payload_obj.get("role") == "assistant")
            )
            if not allowed_payload:
                if rec_type == "assistant":
                    raise AttestationError(
                        "invalid_record_structure",
                        f"untrusted payload type in assistant record at line {lineno}",
                        EXIT_IO_ERROR,
                    )
                continue

        non_assistant_role = False
        for _name, obj in containers:
            if "role" in obj and obj["role"] != "assistant":
                non_assistant_role = True
                break
        if non_assistant_role:
            if rec_type == "assistant":
                raise AttestationError(
                    "invalid_record_structure",
                    f"non-assistant role in assistant record at line {lineno}",
                    EXIT_IO_ERROR,
                )
            continue

        record_models: set[str] = set()
        for container_name, obj in containers:
            for model_key in MODEL_KEYS:
                if model_key in obj:
                    val = obj[model_key]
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
    max_transcript_bytes: int = MAX_TRANSCRIPT_BYTES,
    max_verdict_bytes: int = MAX_VERDICT_BYTES,
) -> VerificationResult:
    """Verify deterministic served-model attestation for a harness transcript."""
    if verdict_path is not None and verdict_text is not None:
        return _failure_result(
            error_code="invalid_argument",
            reason="verdict_path and verdict_text are mutually exclusive",
        )
    if expected_model is not None and not is_valid_model_id(expected_model):
        return _failure_result(
            error_code="invalid_expected_model",
            reason="expected_model is not a valid model identifier",
        )
    maker_fam: str | None = None
    if maker_model is not None:
        if not is_valid_model_id(maker_model):
            return _failure_result(
                error_code="invalid_maker_model",
                reason="maker_model is not a valid model identifier",
                expected_model=expected_model,
            )
        try:
            maker_fam = model_family(maker_model)
        except ValueError:
            return _failure_result(
                error_code="invalid_maker_model",
                reason="cannot derive model family for maker_model",
                expected_model=expected_model,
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
    try:
        sole_family = model_family(sole_model)
    except ValueError:
        return _failure_result(
            error_code="invalid_model_value",
            reason="cannot derive model family for attested served_model",
            served_models=served_models,
            attested_records=attested_records,
            total_records=total_records,
            expected_model=expected_model,
            maker_model=maker_model,
            maker_fam=maker_fam,
        )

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
                reason=f"reviewer family {sole_family} matches maker family {maker_fam}",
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
        reason=f"verified served_model={sole_model} family={sole_family} attested_records={attested_records}",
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
    parser.add_argument("--maker-model", default=None, help="maker served model (enforces distinct model family)")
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
