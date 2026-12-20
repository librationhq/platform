"""Fail-closed RFC-8259 strict JSON request validation (issue #2625).

FastAPI parses `application/json` (and `application/*+json`, including bare
`application/+json`) request bodies with bare `json.loads()`, silently
accepting RFC-8259-forbidden duplicate object keys (last-key-wins) and
non-finite constants (`NaN`, `Infinity`, `-Infinity`). Duplicate keys silently
flip safety-critical fields and create first-key vs last-key parser
differentials with proxies, WAFs, and loggers.

This module provides:
  * `loads_strict_json(raw)`: decodes one UTF-8 RFC-8259 JSON value, refusing
    duplicate object keys at any depth, `NaN`/`Infinity`/`-Infinity`,
    floating-point overflow to non-finite values, and nesting deeper than
    `MAX_JSON_DEPTH` (checked before its own `json.loads` call, matching
    `api/oidc.py`).
  * `require_strict_json(req)`: FastAPI dependency reusable on individual JSON
    endpoints and routers (`app.py`, `record_requests_api.py`, and console
    routers). Running as a route dependency AFTER auth/webhook-signature
    dependencies (and keeping stock `APIRoute` required by the route census)
    preserves `401`/`403`/`503` auth precedence on duplicate-key payloads
    while raising `RequestValidationError` with a static detail that never
    reflects untrusted keys or values (`400` on `/webhooks/sms/inbound`, `422`
    `"Invalid report input."` on `/api/reports`, static `422` elsewhere).
    Note: FastAPI calls `await request.json()` (bounded by
    `RequestBodyLimitMiddleware`'s 256 KiB cap) before solving dependencies,
    so syntactically invalid JSON or CPython-limit overflows fail earlier
    inside FastAPI, whereas duplicate keys, non-finite constants/floats, and
    depth > `MAX_JSON_DEPTH` payloads that bare `json.loads()` accepts are
    rejected here before the endpoint handler executes.
"""
from __future__ import annotations

import email.message
import json
import math

from fastapi import Request
from fastapi.exceptions import RequestValidationError

STRICT_JSON_ERROR_DETAIL = "Invalid strict JSON body."

#: Deterministic ceiling on JSON container nesting depth (`{`/`[`) enforced
#: by `loads_strict_json` before its `json.loads` call, matching `api/oidc.py`.
MAX_JSON_DEPTH = 64


def _reject_duplicate_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Fail-closed `object_pairs_hook` refusing duplicate JSON object keys at any depth."""
    obj: dict[str, object] = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON object key")
        obj[key] = value
    return obj


def _reject_non_finite_constant(_constant: str) -> object:
    """Fail-closed `parse_constant` refusing `NaN`, `Infinity`, and `-Infinity`."""
    raise ValueError("non-RFC-8259 JSON constant")


def _parse_finite_float(token: str) -> float:
    """Fail-closed `parse_float` refusing floating-point overflow to non-finite values."""
    value = float(token)
    if not math.isfinite(value):
        raise ValueError("non-finite JSON number")
    return value


def _check_json_depth(text: str, max_depth: int = MAX_JSON_DEPTH) -> None:
    """Reject JSON nested deeper than `max_depth` in one string-aware O(N) pass."""
    if type(text) is not str:
        raise ValueError("JSON input must be exact str")
    depth = 0
    in_string = False
    escaped = False
    for ch in text:
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
        elif ch == '"':
            in_string = True
        elif ch == "{" or ch == "[":
            depth += 1
            if depth > max_depth:
                raise ValueError("JSON nesting depth exceeded")
        elif ch == "}" or ch == "]":
            if depth > 0:
                depth -= 1


def loads_strict_json(raw: bytes | bytearray | str) -> object:
    """Decode one strict RFC-8259 UTF-8 JSON value, refusing duplicate keys,
    non-finite constants/floats, and excessive nesting depth."""
    raw_type = type(raw)
    if raw_type is bytes or raw_type is bytearray:
        text = bytes(raw).decode("utf-8")
    elif raw_type is str:
        text = raw
    else:
        raise ValueError("JSON input must be exact bytes, bytearray, or str")
    _check_json_depth(text)
    try:
        return json.loads(
            text,
            object_pairs_hook=_reject_duplicate_keys,
            parse_constant=_reject_non_finite_constant,
            parse_float=_parse_finite_float,
        )
    except RecursionError:
        raise ValueError("JSON nesting depth exceeded") from None


def is_json_content_type(content_type: str | None) -> bool:
    """Return True when FastAPI's `get_request_handler` would parse
    `content_type` as JSON (`maintype == "application"` and
    `subtype == "json" or subtype.endswith("+json")`, including bare
    `application/+json`). Uses `email.message.Message` for exact parity."""
    if not content_type:
        return False
    msg = email.message.Message()
    msg["content-type"] = content_type
    if msg.get_content_maintype() != "application":
        return False
    subtype = msg.get_content_subtype()
    return subtype == "json" or subtype.endswith("+json")


_CONTENT_TYPE_HEADER = b"content-type"


def _content_type_values(req: Request) -> list[str]:
    """Read every wire `Content-Type` header from the ASGI scope."""
    raw_list = req.scope.get("headers") or ()
    return [
        val.decode("latin-1")
        for key, val in raw_list
        if key.lower() == _CONTENT_TYPE_HEADER
    ]


async def require_strict_json(req: Request) -> None:
    """FastAPI dependency enforcing strict RFC-8259 JSON on non-empty JSON bodies.

    Parameter is named `req` (not `request`) so `test_notice_templates.OnlyReader`
    does not mistake `req.body()` for a notice-template body reader.
    """
    if not any(is_json_content_type(ct) for ct in _content_type_values(req)):
        return
    raw = await req.body()
    if not raw:
        return
    try:
        loads_strict_json(raw)
    except (UnicodeDecodeError, ValueError, RecursionError):
        raise RequestValidationError([
            {
                "type": "json_invalid",
                "loc": ("body",),
                "msg": STRICT_JSON_ERROR_DETAIL,
            }
        ]) from None
