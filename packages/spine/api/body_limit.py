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
from starlette.exceptions import HTTPException as StarletteHTTPException

DEFAULT_MAX_BODY_BYTES = 262_144  # 256 KiB
HANDOFF_MAX_BODY_BYTES = 16_384   # 16 KiB (matches triage/handoff.py::parse_body)
MAX_CONSECUTIVE_EMPTY_CHUNKS = 32
MAX_EMPTY_CHUNKS = 64

TOO_LARGE_DETAIL = "Request body too large."
INVALID_CONTENT_LENGTH_DETAIL = "Invalid Content-Length header."
TOO_MANY_EMPTY_CHUNKS_DETAIL = "Too many empty request body chunks."

_CONTENT_LENGTH_RE = re.compile(rb"\A[ \t]*([0-9]+)[ \t]*\Z")
_HANDOFF_ROUTE_RE = re.compile(
    r"\A/api/console/"
    r"(?:emergency-handoff/artifacts(?:/[^/]+/revoke)?|"
    r"emergency-handoffs/[^/]+/claim)\Z"
)


def _effective_path(scope: dict) -> str:
    path = scope.get("path") or ""
    root = (scope.get("app_root_path") or scope.get("root_path") or "").rstrip("/")
    if root and (path == root or path.startswith(root + "/")):
        path = path[len(root):]
    normalized = path.rstrip("/")
    return normalized or "/"


def max_body_bytes_for_scope(
    scope: dict,
    *,
    default_max_bytes: int = DEFAULT_MAX_BODY_BYTES,
    handoff_max_bytes: int = HANDOFF_MAX_BODY_BYTES,
) -> int:
    """Select the streaming request-body cap for an HTTP ASGI scope."""
    if _HANDOFF_ROUTE_RE.match(_effective_path(scope)) is not None:
        return handoff_max_bytes
    return default_max_bytes


def check_content_length(
    headers: Iterable[tuple[bytes, bytes]],
    max_bytes: int,
) -> tuple[int, str] | None:
    """Validate all wire `Content-Length` header occurrences fail-closed.

    Returns `None` if absent or a valid non-negative ASCII integer `<= max_bytes`,
    or `(status_code, detail)` (`400` for duplicate/malformed, `413` for > cap).
    """
    values = [v for k, v in headers if k.lower() == b"content-length"]
    if not values:
        return None
    if len(values) > 1:
        return (400, INVALID_CONTENT_LENGTH_DETAIL)
    match = _CONTENT_LENGTH_RE.match(values[0])
    if match is None:
        return (400, INVALID_CONTENT_LENGTH_DETAIL)
    digits = match.group(1).lstrip(b"0") or b"0"
    if len(digits) > 18 or int(digits) > max_bytes:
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


async def read_bounded_body(
    req: Request,
    *,
    max_bytes: int,
    max_consecutive_empty_chunks: int = MAX_CONSECUTIVE_EMPTY_CHUNKS,
    max_empty_chunks: int = MAX_EMPTY_CHUNKS,
) -> bytes:
    """Stream an HTTP request body up to `max_bytes` without buffering past
    the cap or spinning on empty `http.request` chunks (#2579, #3339).
    Used as defense-in-depth inside routes that read raw bytes so standalone
    router mounts enforce the same streaming limits."""
    err = check_content_length(req.scope.get("headers") or (), max_bytes)
    if err is not None:
        status_code, detail = err
        raise HTTPException(status_code=status_code, detail=detail)
    cached = getattr(req, "_body", None)
    if cached is not None:
        if len(cached) > max_bytes:
            raise HTTPException(status_code=413, detail=TOO_LARGE_DETAIL)
        return cached
    chunks: list[bytes] = []
    total = 0
    stream_empty_consecutive = 0
    stream_empty_total = 0
    recv_empty_consecutive = 0
    recv_empty_total = 0

    orig_receive = getattr(req, "_receive", None)
    wrapped_receive = False
    if callable(orig_receive):
        async def bounded_receive():
            nonlocal recv_empty_consecutive, recv_empty_total
            message = await orig_receive()
            if message.get("type") == "http.request":
                body = message.get("body") or b""
                if not body:
                    recv_empty_consecutive += 1
                    recv_empty_total += 1
                    if (
                        recv_empty_consecutive > max_consecutive_empty_chunks
                        or recv_empty_total > max_empty_chunks
                    ):
                        raise HTTPException(
                            status_code=400, detail=TOO_MANY_EMPTY_CHUNKS_DETAIL,
                        )
                else:
                    recv_empty_consecutive = 0
            return message

        req._receive = bounded_receive
        wrapped_receive = True

    try:
        async for chunk in req.stream():
            if not chunk:
                stream_empty_consecutive += 1
                stream_empty_total += 1
                if (
                    stream_empty_consecutive > max_consecutive_empty_chunks
                    or stream_empty_total > max_empty_chunks
                ):
                    raise HTTPException(
                        status_code=400, detail=TOO_MANY_EMPTY_CHUNKS_DETAIL,
                    )
                continue
            stream_empty_consecutive = 0
            total += len(chunk)
            if total > max_bytes:
                raise HTTPException(status_code=413, detail=TOO_LARGE_DETAIL)
            chunks.append(chunk)
    finally:
        if wrapped_receive:
            req._receive = orig_receive
    return b"".join(chunks)


class RequestBodyLimitMiddleware:
    """Pure-ASGI streaming request-body byte-cap middleware.

    * Passes non-HTTP scopes (`lifespan`, `websocket`) straight through.
    * Rejects invalid/duplicate `Content-Length` with `400` and oversized
      `Content-Length` with `413` BEFORE calling `receive()`.
    * Wraps `receive()` so chunked bodies or bodies that exceed a spoofed
      small `Content-Length` abort with `413` as soon as cumulative bytes
      exceed the route's cap without buffering remaining chunks into RAM,
      and aborts with `400` if empty `http.request` chunks exceed the
      bounded empty-chunk caps (#3339).
    """

    def __init__(
        self,
        app,
        *,
        default_max_bytes: int = DEFAULT_MAX_BODY_BYTES,
        handoff_max_bytes: int = HANDOFF_MAX_BODY_BYTES,
        max_consecutive_empty_chunks: int = MAX_CONSECUTIVE_EMPTY_CHUNKS,
        max_empty_chunks: int = MAX_EMPTY_CHUNKS,
    ) -> None:
        self.app = app
        self.default_max_bytes = default_max_bytes
        self.handoff_max_bytes = handoff_max_bytes
        self.max_consecutive_empty_chunks = max_consecutive_empty_chunks
        self.max_empty_chunks = max_empty_chunks

    async def __call__(self, scope, receive, send) -> None:
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return

        max_bytes = max_body_bytes_for_scope(
            scope,
            default_max_bytes=self.default_max_bytes,
            handoff_max_bytes=self.handoff_max_bytes,
        )
        head_only = (scope.get("method") or "").upper() == "HEAD"

        err = check_content_length(scope.get("headers") or (), max_bytes)
        if err is not None:
            status_code, detail = err
            await _send_json_error(send, status_code, detail, head_only=head_only)
            return

        total = 0
        empty_consecutive = 0
        empty_total = 0
        abort_error: tuple[int, str] | None = None
        started = False

        async def limited_receive():
            nonlocal total, empty_consecutive, empty_total, abort_error
            if abort_error is not None:
                raise HTTPException(status_code=abort_error[0], detail=abort_error[1])
            message = await receive()
            if message.get("type") == "http.request":
                chunk = message.get("body") or b""
                if not chunk:
                    empty_consecutive += 1
                    empty_total += 1
                    if (
                        empty_consecutive > self.max_consecutive_empty_chunks
                        or empty_total > self.max_empty_chunks
                    ):
                        abort_error = (400, TOO_MANY_EMPTY_CHUNKS_DETAIL)
                        raise HTTPException(
                            status_code=400, detail=TOO_MANY_EMPTY_CHUNKS_DETAIL,
                        )
                else:
                    empty_consecutive = 0
                    total += len(chunk)
                    if total > max_bytes:
                        abort_error = (413, TOO_LARGE_DETAIL)
                        raise HTTPException(status_code=413, detail=TOO_LARGE_DETAIL)
            return message

        async def tracked_send(message):
            nonlocal started
            if message.get("type") == "http.response.start":
                started = True
            await send(message)

        try:
            await self.app(scope, limited_receive, tracked_send)
        except StarletteHTTPException as exc:
            if abort_error is not None and exc.status_code == abort_error[0] and not started:
                await _send_json_error(
                    send, abort_error[0], abort_error[1], head_only=head_only,
                )
                return
            raise
