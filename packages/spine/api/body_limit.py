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

TOO_LARGE_DETAIL = "Request body too large."
INVALID_CONTENT_LENGTH_DETAIL = "Invalid Content-Length header."

_CONTENT_LENGTH_RE = re.compile(rb"\A[ \t]*([0-9]+)[ \t]*\Z")
_HANDOFF_ROUTE_RE = re.compile(
    r"\A/api/console/"
    r"(?:emergency-handoff/artifacts(?:/[^/]+/revoke)?|"
    r"emergency-handoffs/[^/]+/claim)\Z"
)

# Security headers stamped on every 400/413 rejection emitted by this module
# (issue #2707): parity with `app._PAGE_HEADERS` / `app._NOTICE_PAGE_HEADERS`
# and `ask_door.HEADERS`. `DoorPolicy` strips and re-stamps its six headers on
# `/ask*`, so emitting these here never duplicates headers on `/ask*`.
ERROR_SECURITY_HEADERS: tuple[tuple[str, str], ...] = (
    ("Cache-Control", "no-store"),
    ("Referrer-Policy", "no-referrer"),
    ("X-Content-Type-Options", "nosniff"),
    ("X-Robots-Tag", "noindex, nofollow, noarchive"),
)
_BASE_ERROR_HEADERS: tuple[tuple[str, str], ...] = ERROR_SECURITY_HEADERS
_COOKIE_ERROR_HEADERS: tuple[tuple[str, str], ...] = (
    *ERROR_SECURITY_HEADERS,
    ("Vary", "Cookie"),
)


def _effective_path(scope: dict) -> str:
    path = scope.get("path") or ""
    root = (scope.get("app_root_path") or scope.get("root_path") or "").rstrip("/")
    if root and (path == root or path.startswith(root + "/")):
        path = path[len(root):]
    normalized = path.rstrip("/")
    return normalized or "/"


def _needs_vary_cookie(scope: dict) -> bool:
    path = _effective_path(scope)
    return (
        path == "/api/console"
        or path.startswith("/api/console/")
        or path == "/session"
        or path.startswith("/session/")
    )


def error_headers_for_scope(scope: dict | None) -> dict[str, str]:
    """Return fail-closed security headers for a 400/413 body-limit rejection."""
    if scope is not None and _needs_vary_cookie(scope):
        return dict(_COOKIE_ERROR_HEADERS)
    return dict(_BASE_ERROR_HEADERS)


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
    scope: dict | None = None,
) -> None:
    payload = json.dumps({"detail": detail}).encode("utf-8")
    headers = [
        (b"content-type", b"application/json"),
        (b"content-length", str(len(payload)).encode("ascii")),
        *(
            (k.lower().encode("ascii"), v.encode("ascii"))
            for k, v in error_headers_for_scope(scope).items()
        ),
    ]
    await send({
        "type": "http.response.start",
        "status": status_code,
        "headers": headers,
    })
    await send({
        "type": "http.response.body",
        "body": b"" if head_only else payload,
    })


async def read_bounded_body(req: Request, *, max_bytes: int) -> bytes:
    """Stream an HTTP request body up to `max_bytes` without buffering past
    the cap. Used as defense-in-depth inside routes that read raw bytes so
    standalone router mounts enforce the same streaming limit."""
    err_headers = (
        dict(_COOKIE_ERROR_HEADERS)
        if _needs_vary_cookie(req.scope)
        else dict(_BASE_ERROR_HEADERS)
    )
    err = check_content_length(req.scope.get("headers") or (), max_bytes)
    if err is not None:
        status_code, detail = err
        raise HTTPException(
            status_code=status_code, detail=detail, headers=err_headers,
        )
    cached = getattr(req, "_body", None)
    if cached is not None:
        if len(cached) > max_bytes:
            raise HTTPException(
                status_code=413, detail=TOO_LARGE_DETAIL, headers=err_headers,
            )
        return cached
    chunks: list[bytes] = []
    total = 0
    async for chunk in req.stream():
        if not chunk:
            continue
        total += len(chunk)
        if total > max_bytes:
            raise HTTPException(
                status_code=413, detail=TOO_LARGE_DETAIL, headers=err_headers,
            )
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
        self.default_max_bytes = default_max_bytes
        self.handoff_max_bytes = handoff_max_bytes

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
            await _send_json_error(
                send, status_code, detail, head_only=head_only, scope=scope,
            )
            return

        err_headers = error_headers_for_scope(scope)
        total = 0
        exceeded = False
        started = False

        async def limited_receive():
            nonlocal total, exceeded
            if exceeded:
                raise HTTPException(
                    status_code=413, detail=TOO_LARGE_DETAIL, headers=err_headers,
                )
            message = await receive()
            if message.get("type") == "http.request":
                chunk = message.get("body") or b""
                total += len(chunk)
                if total > max_bytes:
                    exceeded = True
                    raise HTTPException(
                        status_code=413,
                        detail=TOO_LARGE_DETAIL,
                        headers=err_headers,
                    )
            return message

        async def tracked_send(message):
            nonlocal started
            if message.get("type") == "http.response.start":
                started = True
            await send(message)

        try:
            await self.app(scope, limited_receive, tracked_send)
        except StarletteHTTPException as exc:
            if exceeded and exc.status_code == 413 and not started:
                await _send_json_error(
                    send, 413, TOO_LARGE_DETAIL, head_only=head_only, scope=scope,
                )
                return
            raise
