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
from collections.abc import Iterable, Mapping, Set

from fastapi import HTTPException, Request
from starlette.requests import ClientDisconnect

DEFAULT_MAX_BODY_BYTES = 262_144  # 256 KiB
HANDOFF_MAX_BODY_BYTES = 16_384   # 16 KiB (matches triage/handoff.py::parse_body)

TOO_LARGE_DETAIL = "Request body too large."
INVALID_CONTENT_LENGTH_DETAIL = "Invalid Content-Length header."
INVALID_REQUEST_BODY_DETAIL = "Invalid request body."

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


class _InvalidRequestBody(BaseException):
    """Private malformed-body abort sentinel caught exclusively by
    `RequestBodyLimitMiddleware` so released `memoryview` or non-bytes ASGI
    chunks fail closed with HTTP 400 instead of escaping as HTTP 500."""


def _is_starlette_no_response(exc: BaseException) -> bool:
    return (
        type(exc) is RuntimeError
        and len(exc.args) == 1
        and type(exc.args[0]) is str
        and exc.args[0] == "No response returned."
    )


def _is_only_body_abort_group(
    exc_group: BaseExceptionGroup,
    sentinel_cls: type[BaseException],
) -> bool:
    """Return True iff `exc_group` contains at least one `sentinel_cls` leaf
    and every other leaf is either `sentinel_cls` or Starlette
    `BaseHTTPMiddleware`'s expected `RuntimeError('No response returned.')`."""
    saw_sentinel = False
    stack: list[BaseException] = [exc_group]
    while stack:
        current = stack.pop()
        if issubclass(type(current), BaseExceptionGroup):
            children = BaseExceptionGroup.exceptions.__get__(current)
            if not children:
                return False
            stack.extend(children)
            continue
        if type(current) is sentinel_cls:
            saw_sentinel = True
            continue
        if _is_starlette_no_response(current):
            continue
        return False
    return saw_sentinel


def _require_non_negative_int(value: object, *, name: str) -> int:
    if type(value) is not int or value < 0:
        raise ValueError(f"{name} must be a non-negative int")
    return value


def _exact_str(value: object) -> str:
    if type(value) is str:
        return value
    if issubclass(type(value), str):
        return str.__getitem__(value, slice(None))
    return ""


def _exact_bytes(value: object) -> bytes:
    """Return an exact built-in `bytes` object for an ASGI body chunk without
    trusting subclass `__len__`, `__bool__`, `__bytes__`, or `__buffer__`."""
    if value is None:
        return b""
    if type(value) is bytes:
        return value
    if issubclass(type(value), bytes):
        return bytes.__getitem__(value, slice(None))
    if type(value) is bytearray:
        return bytes(value)
    if issubclass(type(value), bytearray):
        return bytes(bytearray.__getitem__(value, slice(None)))
    if type(value) is memoryview:
        try:
            return value.tobytes()
        except ValueError:
            raise TypeError("released memoryview is not readable") from None
    raise TypeError("request body chunk must be bytes")


def _snapshot_asgi_dict(
    mapping: object,
    *,
    use_dict_items: bool = False,
) -> dict[str, object]:
    """Snapshot an ASGI mapping once into a fresh exact `dict` with exact `str`
    keys so hostile `dict` subclasses, in-place mutation, or colliding
    normalized keys cannot diverge between security checks and downstream
    routing/streaming."""
    if type(mapping) is dict and all(type(k) is str for k in mapping):
        return dict.copy(mapping)
    if type(mapping) is dict or (
        use_dict_items and issubclass(type(mapping), dict)
    ):
        raw_items = dict.items(mapping)
    else:
        raw_items = mapping.items()  # type: ignore[union-attr]
    out: dict[str, object] = {}
    for raw_key, value in raw_items:
        if type(raw_key) is str:
            key = raw_key
        elif issubclass(type(raw_key), str):
            key = _exact_str(raw_key)
        else:
            continue
        if key in out:
            raise ValueError("duplicate ASGI key")
        out[key] = value
    return out


def _canonicalize_headers(
    raw_headers: object,
) -> tuple[list[tuple[bytes, bytes]] | None, tuple[int, str] | None]:
    """Snapshot ASGI `headers` once into exact `(bytes, bytes)` pairs."""
    if raw_headers is None:
        return [], None
    if isinstance(raw_headers, (bytes, bytearray, memoryview, str, Mapping, Set)):
        return None, (400, INVALID_CONTENT_LENGTH_DETAIL)
    try:
        iterator = iter(raw_headers)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None, (400, INVALID_CONTENT_LENGTH_DETAIL)
    out: list[tuple[bytes, bytes]] = []
    try:
        for entry in iterator:
            if type(entry) is tuple and len(entry) == 2:
                raw_k, raw_v = entry
            else:
                if isinstance(
                    entry, (bytes, bytearray, memoryview, str, Mapping, Set)
                ):
                    return None, (400, INVALID_CONTENT_LENGTH_DETAIL)
                pair = tuple(entry)
                if len(pair) != 2:
                    return None, (400, INVALID_CONTENT_LENGTH_DETAIL)
                raw_k, raw_v = pair
            if raw_k is None or raw_v is None:
                return None, (400, INVALID_CONTENT_LENGTH_DETAIL)
            key = _exact_bytes(raw_k)
            val = _exact_bytes(raw_v)
            out.append((key, val))
    except (TypeError, ValueError):
        return None, (400, INVALID_CONTENT_LENGTH_DETAIL)
    return out, None


def _strip_root_prefix(path: str, root: str) -> str:
    prefix = root.rstrip("/")
    if prefix and (path == prefix or path.startswith(prefix + "/")):
        path = path[len(prefix):]
    normalized = path.rstrip("/")
    return normalized or "/"


def _effective_path(scope: dict) -> str:
    if type(scope) is not dict or not all(type(k) is str for k in scope):
        scope = _snapshot_asgi_dict(scope, use_dict_items=True)
    path = _exact_str(scope.get("path"))
    if "app_root_path" in scope and scope["app_root_path"] is not None:
        raw_root = scope["app_root_path"]
    else:
        raw_root = scope.get("root_path")
    return _strip_root_prefix(path, _exact_str(raw_root))


def _candidate_effective_paths(scope: dict) -> tuple[str, ...]:
    if type(scope) is not dict or not all(type(k) is str for k in scope):
        scope = _snapshot_asgi_dict(scope, use_dict_items=True)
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
    canon_headers, hdr_err = _canonicalize_headers(headers)
    if hdr_err is not None:
        return hdr_err
    assert canon_headers is not None
    values: list[bytes] = [
        val for key, val in canon_headers if key.lower() == b"content-length"
    ]
    if not values:
        return None
    if len(values) > 1:
        return (400, INVALID_CONTENT_LENGTH_DETAIL)
    match = _CONTENT_LENGTH_RE.match(values[0])
    if match is None:
        return (400, INVALID_CONTENT_LENGTH_DETAIL)
    stripped_digits = match.group(1).lstrip(b"0")
    digits = stripped_digits if stripped_digits else b"0"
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
    try:
        raw_scope = req.scope
    except (AttributeError, TypeError, ValueError):
        raise HTTPException(
            status_code=400, detail=INVALID_CONTENT_LENGTH_DETAIL
        ) from None
    if type(raw_scope) is not dict:
        raise HTTPException(
            status_code=400, detail=INVALID_CONTENT_LENGTH_DETAIL
        )
    try:
        scope_for_headers = _snapshot_asgi_dict(raw_scope)
    except (AttributeError, TypeError, ValueError):
        raise HTTPException(
            status_code=400, detail=INVALID_CONTENT_LENGTH_DETAIL
        ) from None
    err = check_content_length(scope_for_headers.get("headers"), cap)
    if err is not None:
        status_code, detail = err
        raise HTTPException(status_code=status_code, detail=detail)
    cached = getattr(req, "_body", None)
    if cached is not None:
        try:
            exact_cached = _exact_bytes(cached)
        except (TypeError, ValueError):
            raise HTTPException(
                status_code=400, detail=INVALID_REQUEST_BODY_DETAIL
            ) from None
        if len(exact_cached) > cap:
            raise HTTPException(status_code=413, detail=TOO_LARGE_DETAIL)
        return exact_cached
    chunks: list[bytes] = []
    total = 0
    receive = getattr(req, "_receive", None)
    bound_stream = getattr(req, "stream", None)
    use_direct_receive = (
        callable(receive)
        and getattr(bound_stream, "__func__", None) is Request.stream
        and getattr(bound_stream, "__self__", None) is req
    )
    if use_direct_receive:
        if getattr(req, "_stream_consumed", False):
            raise RuntimeError("Stream consumed")
        while not getattr(req, "_stream_consumed", False):
            raw_message = await receive()
            try:
                msg = (
                    raw_message
                    if type(raw_message) is dict
                    and all(type(k) is str for k in raw_message)
                    else _snapshot_asgi_dict(raw_message)
                )
            except (AttributeError, TypeError, ValueError):
                raise HTTPException(
                    status_code=400, detail=INVALID_REQUEST_BODY_DETAIL
                ) from None
            msg_type = _exact_str(msg.get("type"))
            if msg_type == "http.request":
                try:
                    chunk = _exact_bytes(msg.get("body"))
                    more_body = bool(msg.get("more_body", False))
                except (TypeError, ValueError):
                    raise HTTPException(
                        status_code=400, detail=INVALID_REQUEST_BODY_DETAIL
                    ) from None
                if not more_body:
                    req._stream_consumed = True
                if chunk:
                    total += len(chunk)
                    if total > cap:
                        raise HTTPException(status_code=413, detail=TOO_LARGE_DETAIL)
                    chunks.append(chunk)
            elif msg_type == "http.disconnect":
                req._is_disconnected = True
                raise ClientDisconnect()
        return b"".join(chunks)
    async for raw_chunk in req.stream():
        try:
            chunk = _exact_bytes(raw_chunk)
        except (TypeError, ValueError):
            raise HTTPException(
                status_code=400, detail=INVALID_REQUEST_BODY_DETAIL
            ) from None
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
        if (
            type(scope) is dict
            and all(type(k) is str for k in scope)
            and type(scope.get("type")) is str
            and scope["type"] != "http"
        ):
            await self.app(scope, receive, send)
            return

        try:
            snap_scope = _snapshot_asgi_dict(scope)
        except (AttributeError, TypeError, ValueError):
            if issubclass(type(scope), dict):
                is_http = False
                head_only = False
                for raw_k, raw_v in dict.items(scope):
                    exact_k = _exact_str(raw_k)
                    if exact_k == "type" and _exact_str(raw_v) == "http":
                        is_http = True
                    elif exact_k == "method" and _exact_str(raw_v).upper() == "HEAD":
                        head_only = True
                if is_http:
                    await _send_json_error(
                        send, 400, INVALID_CONTENT_LENGTH_DETAIL, head_only=head_only,
                    )
                    return
            raise
        scope_type = _exact_str(snap_scope.get("type"))
        if "type" in snap_scope:
            snap_scope["type"] = scope_type
        if scope_type != "http":
            await self.app(snap_scope, receive, send)
            return

        if "path" in snap_scope:
            snap_scope["path"] = _exact_str(snap_scope["path"])
        if "root_path" in snap_scope:
            snap_scope["root_path"] = _exact_str(snap_scope["root_path"])
        if "app_root_path" in snap_scope and snap_scope["app_root_path"] is not None:
            snap_scope["app_root_path"] = _exact_str(snap_scope["app_root_path"])
        if "method" in snap_scope:
            snap_scope["method"] = _exact_str(snap_scope["method"])

        head_only = _exact_str(snap_scope.get("method")).upper() == "HEAD"

        if "query_string" in snap_scope and snap_scope["query_string"] is not None:
            if type(snap_scope["query_string"]) is not bytes:
                await _send_json_error(
                    send, 400, INVALID_REQUEST_BODY_DETAIL, head_only=head_only,
                )
                return

        canon_headers, hdr_err = _canonicalize_headers(snap_scope.get("headers"))
        if hdr_err is not None:
            status_code, detail = hdr_err
            await _send_json_error(send, status_code, detail, head_only=head_only)
            return
        assert canon_headers is not None
        snap_scope["headers"] = canon_headers

        max_bytes = max_body_bytes_for_scope(
            snap_scope,
            default_max_bytes=self.default_max_bytes,
            handoff_max_bytes=self.handoff_max_bytes,
        )

        err = check_content_length(canon_headers, max_bytes)
        if err is not None:
            status_code, detail = err
            await _send_json_error(send, status_code, detail, head_only=head_only)
            return

        total = 0
        exceeded = False
        invalid_body = False
        started = False

        async def limited_receive():
            nonlocal total, exceeded, invalid_body
            if exceeded:
                raise _PayloadTooLarge()
            if invalid_body:
                raise _InvalidRequestBody()
            raw_message = await receive()
            if exceeded:
                raise _PayloadTooLarge()
            if invalid_body:
                raise _InvalidRequestBody()
            try:
                snap = _snapshot_asgi_dict(raw_message)
            except (AttributeError, TypeError, ValueError):
                invalid_body = True
                raise _InvalidRequestBody() from None
            msg_type = _exact_str(snap.get("type"))
            if "type" in snap:
                snap["type"] = msg_type
            if msg_type == "http.request":
                try:
                    chunk = _exact_bytes(snap.get("body"))
                    more_body = bool(snap.get("more_body", False))
                except (TypeError, ValueError):
                    invalid_body = True
                    raise _InvalidRequestBody() from None
                total += len(chunk)
                if total > max_bytes:
                    exceeded = True
                    raise _PayloadTooLarge()
                snap["body"] = chunk
                if "more_body" in snap:
                    snap["more_body"] = more_body
            return snap

        async def tracked_send(message):
            nonlocal started
            snap = _snapshot_asgi_dict(message)
            msg_type = _exact_str(snap.get("type"))
            if "type" in snap:
                snap["type"] = msg_type
            if msg_type == "http.response.start":
                started = True
            await send(snap)

        try:
            await self.app(snap_scope, limited_receive, tracked_send)
        except _PayloadTooLarge:
            if exceeded and not started:
                await _send_json_error(
                    send, 413, TOO_LARGE_DETAIL, head_only=head_only,
                )
                return
            raise
        except _InvalidRequestBody:
            if invalid_body and not started:
                await _send_json_error(
                    send, 400, INVALID_REQUEST_BODY_DETAIL, head_only=head_only,
                )
                return
            raise
        except BaseExceptionGroup as exc_group:
            if not started:
                if exceeded and _is_only_body_abort_group(exc_group, _PayloadTooLarge):
                    await _send_json_error(
                        send, 413, TOO_LARGE_DETAIL, head_only=head_only,
                    )
                    return
                if invalid_body and _is_only_body_abort_group(
                    exc_group, _InvalidRequestBody
                ):
                    await _send_json_error(
                        send, 400, INVALID_REQUEST_BODY_DETAIL, head_only=head_only,
                    )
                    return
            raise
        finally:
            if type(scope) is dict:
                for _meta_key in (
                    "app",
                    "route",
                    "endpoint",
                    "path_params",
                    "router",
                    "app_root_path",
                    "state",
                ):
                    if _meta_key in snap_scope:
                        scope[_meta_key] = snap_scope[_meta_key]
