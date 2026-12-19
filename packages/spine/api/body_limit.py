"""Streaming ASGI request-body size caps (issue #2579).

Enforces fail-closed pre-validation byte caps on every HTTP request BEFORE
FastAPI/Starlette buffers the payload into RAM:

* `DEFAULT_MAX_BODY_BYTES = 262_144` (256 KiB): well above every lawful JSON
  and form payload across the API (including 20,000-char reports/SMS bodies
  and existing 200 KB validation-refusal tests) while preventing container OOM
  from multi-hundred-megabyte unauthenticated JSON doors.
* `HANDOFF_MAX_BODY_BYTES = 16_384` (16 KiB): matches the explicit `16384`-byte
  contract of `packages/spine/triage/handoff.py::parse_body` on the three
  emergency-handoff POST routes (`artifacts`, `artifacts/{id}/revoke`,
  `emergency-handoffs/{id}/claim`).

Both `Content-Length` (rejected before calling `receive()`, failing closed on
duplicate/malformed/negative/huge values) AND incremental streamed chunk totals
(for chunked transfer encoding or a spoofed small `Content-Length`) are
enforced.
"""
from __future__ import annotations

import json
import re
from typing import Iterable

from fastapi import HTTPException, Request

DEFAULT_MAX_BODY_BYTES = 262_144  # 256 KiB
HANDOFF_MAX_BODY_BYTES = 16_384   # 16 KiB (matches triage/handoff.py::parse_body)

TOO_LARGE_DETAIL = "Request body too large."
INVALID_CONTENT_LENGTH_DETAIL = "Invalid Content-Length header."

_CONTENT_LENGTH_RE = re.compile(rb"\A[ \t]*([0-9]+)[ \t]*\Z")
_HANDOFF_ROUTE_RE = re.compile(
    r"\A/api/console/"
    r"(?:emergency-handoff/artifacts(?:/[^/]+/revoke)?|"
    r"emergency-handoffs/[^/]+/claim)\Z"
)


class _PayloadTooLarge(BaseException):
    """Private streaming-cap abort sentinel caught exclusively by
    `RequestBodyLimitMiddleware` so FastAPI's body-parsing `except Exception`
    and Starlette's inner `ExceptionMiddleware` cannot rewrite 413 into 400 or
    emit non-empty JSON bodies on streamed `HEAD` 413 refusals."""


def _require_non_negative_int(value: object, *, name: str) -> int:
    if type(value) is not int or value < 0:
        raise ValueError(f"{name} must be a non-negative int")
    return value


def _exact_str(value: object) -> str:
    if type(value) is str:
        return value
    if isinstance(value, str):
        return str.__getitem__(value, slice(None))
    return ""


def _exact_bytes(value: object) -> bytes:
    """Return an exact built-in `bytes` object for an ASGI body chunk without
    trusting subclass `__len__`, `__bool__`, `__bytes__`, or `__buffer__`."""
    if value is None:
        return b""
    if type(value) is bytes:
        return value
    if isinstance(value, bytes):
        return bytes.__getitem__(value, slice(None))
    if type(value) is bytearray:
        return bytes(value)
    if isinstance(value, bytearray):
        return bytes(bytearray.__getitem__(value, slice(None)))
    if type(value) is memoryview:
        try:
            return value.tobytes()
        except ValueError:
            raise TypeError("released memoryview is not readable") from None
    raise TypeError("request body chunk must be bytes")


def _strip_root_prefix(path: str, root: str) -> str:
    prefix = root.rstrip("/")
    if prefix and (path == prefix or path.startswith(prefix + "/")):
        path = path[len(prefix):]
    normalized = path.rstrip("/")
    return normalized or "/"


def _effective_path(scope: dict) -> str:
    path = _exact_str(scope.get("path"))
    if "app_root_path" in scope and scope["app_root_path"] is not None:
        raw_root = scope["app_root_path"]
    else:
        raw_root = scope.get("root_path")
    return _strip_root_prefix(path, _exact_str(raw_root))


def _candidate_effective_paths(scope: dict) -> tuple[str, ...]:
    path = _exact_str(scope.get("path"))
    root_path = _exact_str(scope.get("root_path"))
    primary = _strip_root_prefix(path, root_path)
    if "app_root_path" in scope and scope["app_root_path"] is not None:
        app_root = _exact_str(scope["app_root_path"])
        if app_root != root_path:
            secondary = _strip_root_prefix(path, app_root)
            if secondary != primary:
                return (primary, secondary)
    return (primary,)


def max_body_bytes_for_scope(
    scope: dict,
    *,
    default_max_bytes: int = DEFAULT_MAX_BODY_BYTES,
    handoff_max_bytes: int = HANDOFF_MAX_BODY_BYTES,
) -> int:
    """Select the streaming request-body cap for an HTTP ASGI scope."""
    default_cap = _require_non_negative_int(default_max_bytes, name="default_max_bytes")
    handoff_cap = _require_non_negative_int(handoff_max_bytes, name="handoff_max_bytes")
    if any(_HANDOFF_ROUTE_RE.match(p) is not None for p in _candidate_effective_paths(scope)):
        return handoff_cap
    return default_cap


def check_content_length(
    headers: Iterable[tuple[bytes, bytes]],
    max_bytes: int,
) -> tuple[int, str] | None:
    """Validate all wire `Content-Length` header occurrences fail-closed.

    Returns `None` if absent or a valid non-negative ASCII integer `<= max_bytes`,
    or `(status_code, detail)` (`400` for duplicate/malformed, `413` for > cap).
    """
    cap = _require_non_negative_int(max_bytes, name="max_bytes")
    values: list[bytes] = []
    for k, v in headers:
        try:
            key = _exact_bytes(k)
        except (TypeError, ValueError):
            if isinstance(k, memoryview):
                return (400, INVALID_CONTENT_LENGTH_DETAIL)
            continue
        if key.lower() == b"content-length":
            try:
                values.append(_exact_bytes(v))
            except (TypeError, ValueError):
                return (400, INVALID_CONTENT_LENGTH_DETAIL)
    if not values:
        return None
    if len(values) > 1:
        return (400, INVALID_CONTENT_LENGTH_DETAIL)
    match = _CONTENT_LENGTH_RE.match(values[0])
    if match is None:
        return (400, INVALID_CONTENT_LENGTH_DETAIL)
    digits = match.group(1).lstrip(b"0") or b"0"
    if len(digits) > 18 or int(digits) > cap:
        return (413, TOO_LARGE_DETAIL)
    return None


async def _send_json_error(
    send,
    status_code: int,
    detail: str,
    *,
    head_only: bool = False,
) -> None:
    payload = json.dumps({"detail": detail}).encode("utf-8")
    await send({
        "type": "http.response.start",
        "status": status_code,
        "headers": [
            (b"content-type", b"application/json"),
            (b"content-length", str(len(payload)).encode("ascii")),
        ],
    })
    await send({
        "type": "http.response.body",
        "body": b"" if head_only else payload,
    })


async def read_bounded_body(req: Request, *, max_bytes: int) -> bytes:
    """Stream an HTTP request body up to `max_bytes` without buffering past
    the cap. Used as defense-in-depth inside routes that read raw bytes so
    standalone router mounts enforce the same streaming limit."""
    cap = _require_non_negative_int(max_bytes, name="max_bytes")
    err = check_content_length(req.scope.get("headers") or (), cap)
    if err is not None:
        status_code, detail = err
        raise HTTPException(status_code=status_code, detail=detail)
    cached = getattr(req, "_body", None)
    if cached is not None:
        exact_cached = _exact_bytes(cached)
        if len(exact_cached) > cap:
            raise HTTPException(status_code=413, detail=TOO_LARGE_DETAIL)
        return exact_cached
    chunks: list[bytes] = []
    total = 0
    async for raw_chunk in req.stream():
        chunk = _exact_bytes(raw_chunk)
        if not chunk:
            continue
        total += len(chunk)
        if total > cap:
            raise HTTPException(status_code=413, detail=TOO_LARGE_DETAIL)
        chunks.append(chunk)
    return b"".join(chunks)


class RequestBodyLimitMiddleware:
    """Pure-ASGI streaming request-body byte-cap middleware.

    * Passes non-HTTP scopes (`lifespan`, `websocket`) straight through.
    * Rejects invalid/duplicate `Content-Length` with `400` and oversized
      `Content-Length` with `413` BEFORE calling `receive()`.
    * Wraps `receive()` so chunked bodies or bodies that exceed a spoofed
      small `Content-Length` abort with `413` as soon as cumulative bytes
      exceed the route's cap without buffering remaining chunks into RAM.
    """

    def __init__(
        self,
        app,
        *,
        default_max_bytes: int = DEFAULT_MAX_BODY_BYTES,
        handoff_max_bytes: int = HANDOFF_MAX_BODY_BYTES,
    ) -> None:
        self.app = app
        self.default_max_bytes = _require_non_negative_int(
            default_max_bytes, name="default_max_bytes"
        )
        self.handoff_max_bytes = _require_non_negative_int(
            handoff_max_bytes, name="handoff_max_bytes"
        )

    async def __call__(self, scope, receive, send) -> None:
        if _exact_str(scope.get("type")) != "http":
            await self.app(scope, receive, send)
            return

        max_bytes = max_body_bytes_for_scope(
            scope,
            default_max_bytes=self.default_max_bytes,
            handoff_max_bytes=self.handoff_max_bytes,
        )
        head_only = _exact_str(scope.get("method")).upper() == "HEAD"

        err = check_content_length(scope.get("headers") or (), max_bytes)
        if err is not None:
            status_code, detail = err
            await _send_json_error(send, status_code, detail, head_only=head_only)
            return

        total = 0
        exceeded = False
        started = False

        async def limited_receive():
            nonlocal total, exceeded
            if exceeded:
                raise _PayloadTooLarge()
            message = await receive()
            if message.get("type") == "http.request":
                raw_chunk = message.get("body")
                chunk = _exact_bytes(raw_chunk)
                total += len(chunk)
                if total > max_bytes:
                    exceeded = True
                    raise _PayloadTooLarge()
                if raw_chunk is not chunk:
                    message = {**message, "body": chunk}
            return message

        async def tracked_send(message):
            nonlocal started
            if message.get("type") == "http.response.start":
                started = True
            await send(message)

        try:
            await self.app(scope, limited_receive, tracked_send)
        except _PayloadTooLarge:
            if exceeded and not started:
                await _send_json_error(
                    send, 413, TOO_LARGE_DETAIL, head_only=head_only,
                )
                return
            raise
