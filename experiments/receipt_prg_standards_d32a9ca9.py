#!/usr/bin/env python3
"""Isolated browser standards experiment comparing script-free HTML form PRG variants.

Outside the product (referenced to main@d32a9ca9f3a584b1ee9c68adbe7fa5739f7caf60).
Uses only Python stdlib (loopback-only HTTP/1.1 server + RFC 6455 CDP client)
and a fresh isolated local Chrome instance with zero external network access.

Variants compared (all carrying the exact 3 receipt page protections on every response):
  - Variant A (/r/variant-a): POST -> 200 OK (direct HTML body)
  - Variant B (/r/variant-b): POST -> 303 See Other, Location: # (constant 1-byte '#'),
    with exact byte-identical HTML body to Variant A's POST response
  - Variant C (/r/variant-c): POST -> 303 See Other, Location: variant-c (relative
    path-segment without '#'), with exact byte-identical HTML body to Variant A's POST response
"""

from __future__ import annotations

import base64
import hashlib
import html
import json
import os
import platform
import queue
import re
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, urlsplit


# Exact 3 receipt page protections from packages/spine/api/app.py:3328-3330 on d32a9ca9.
RECEIPT_PAGE_HEADERS: dict[str, str] = {
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
    "Cache-Control": "no-store",
}

FIRST_NOTE = "alpha maple cedar"
SECOND_NOTE = "birch willow spruce"
ANSWER_TEXT = "Reply ready: pine oak elm"

VARIANT_CONFIGS: dict[str, dict[str, Any]] = {
    "variant_a": {
        "label": "Variant A (POST -> 200)",
        "path": "/r/variant-a",
        "post_status": 200,
        "post_location": None,
    },
    "variant_b": {
        "label": "Variant B (POST -> 303 Location: # + same body)",
        "path": "/r/variant-b",
        "post_status": 303,
        "post_location": "#",
    },
    "variant_c": {
        "label": "Variant C (POST -> 303 Location: variant-c + same body)",
        "path": "/r/variant-c",
        "post_status": 303,
        "post_location": "variant-c",
    },
}


def render_reading_page(
    *,
    state: str,
    submission_count: int,
    notes: list[str],
    answer: str | None,
) -> bytes:
    """Render script-free HTML document with a single <form method="post"> (no action).

    Intentionally independent of variant name and URL path so Variant A, B, and C
    produce byte-identical HTML bodies for identical server state.
    """
    notes_html = ""
    if notes:
        items = "".join(f"<li>{html.escape(item, quote=True)}</li>" for item in notes)
        notes_html = f'<ul id="notes">{items}</ul>\n'
    answer_html = ""
    if state == "answered" and answer is not None:
        answer_html = f'<p id="answer">Answer: {html.escape(answer, quote=True)}</p>\n'
    doc = (
        "<!doctype html>\n"
        '<html lang="en">\n'
        '<head><meta charset="utf-8"><link rel="icon" href="data:,">'
        "<title>Receipt Standards Experiment</title></head>\n"
        "<body>\n"
        "<h1>Reading Page</h1>\n"
        f'<p id="state">State: {html.escape(state, quote=True)}</p>\n'
        f'<p id="count">Submissions: {submission_count}</p>\n'
        f"{notes_html}"
        f"{answer_html}"
        '<form method="post">\n'
        '<label for="note">Fictional note</label><br>\n'
        '<textarea id="note" name="note" rows="3" required></textarea><br>\n'
        '<button type="submit" id="submit-btn">Send note</button>\n'
        "</form>\n"
        '<p><a id="reload-link" href="">Open this reading page again</a></p>\n'
        "</body>\n"
        "</html>\n"
    )
    return doc.encode("utf-8")


def render_after_page() -> bytes:
    """Render a neutral script-free page used only for Back-from-next-page testing."""
    doc = (
        "<!doctype html>\n"
        '<html lang="en">\n'
        '<head><meta charset="utf-8"><link rel="icon" href="data:,">'
        "<title>Neutral Next Page</title></head>\n"
        "<body>\n"
        "<h1>Neutral Next Page</h1>\n"
        '<p id="after-marker">Arrived at neutral next page.</p>\n'
        "</body>\n"
        "</html>\n"
    )
    return doc.encode("utf-8")


@dataclass
class ScenarioStore:
    variant_key: str
    state: str = "open"
    submission_count: int = 0
    notes: list[str] = field(default_factory=list)
    answer: str | None = None
    telemetry: list[dict[str, Any]] = field(default_factory=list)
    other_requests: list[dict[str, Any]] = field(default_factory=list)
    post_response_bodies: list[bytes] = field(default_factory=list)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def transition_to_answered(self, answer_text: str = ANSWER_TEXT) -> dict[str, Any]:
        with self.lock:
            self.state = "answered"
            self.answer = answer_text
            return {
                "state": self.state,
                "submission_count": self.submission_count,
                "notes": list(self.notes),
                "answer": self.answer,
            }

    def snapshot(self) -> dict[str, Any]:
        with self.lock:
            return {
                "state": self.state,
                "submission_count": self.submission_count,
                "notes": list(self.notes),
                "answer": self.answer,
                "telemetry_count": len(self.telemetry),
            }

    def telemetry_slice(self, start: int = 0) -> list[dict[str, Any]]:
        with self.lock:
            return [dict(item) for item in self.telemetry[start:]]


class ExperimentHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self) -> None:
        self._active_lock = threading.Lock()
        self.active_store: ScenarioStore | None = None
        super().__init__(("127.0.0.1", 0), ExperimentRequestHandler)

    def set_active_store(self, store: ScenarioStore) -> None:
        with self._active_lock:
            self.active_store = store

    def get_active_store(self) -> ScenarioStore:
        with self._active_lock:
            if self.active_store is None:
                raise RuntimeError("No active ScenarioStore configured")
            return self.active_store


def _read_chunked_body(rfile: Any) -> bytes:
    chunks: list[bytes] = []
    while True:
        line = rfile.readline()
        if not line:
            break
        size_str = line.split(b";", 1)[0].strip()
        size = int(size_str, 16)
        if size == 0:
            while True:
                trailer = rfile.readline()
                if not trailer or trailer in (b"\r\n", b"\n"):
                    break
            break
        chunks.append(rfile.read(size))
        rfile.read(2)  # trailing CRLF
    return b"".join(chunks)


class ExperimentRequestHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server: ExperimentHTTPServer

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    def do_GET(self) -> None:
        self._handle("GET")

    def do_POST(self) -> None:
        self._handle("POST")

    def _read_body(self) -> bytes:
        te = self.headers.get("Transfer-Encoding", "")
        if "chunked" in te.lower():
            return _read_chunked_body(self.rfile)
        cl = self.headers.get("Content-Length")
        if cl is not None and cl.strip():
            length = int(cl.strip())
            return self.rfile.read(length) if length > 0 else b""
        return b""

    def _send_html(
        self,
        *,
        status: int,
        body: bytes,
        location: str | None = None,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        for hdr_name, hdr_val in RECEIPT_PAGE_HEADERS.items():
            self.send_header(hdr_name, hdr_val)
        if location is not None:
            self.send_header("Location", location)
        self.end_headers()
        self.wfile.write(body)
        self.wfile.flush()

    def _handle(self, method: str) -> None:
        store = self.server.get_active_store()
        raw_target = self.path
        split = urlsplit(raw_target)
        path = split.path
        query_string = split.query
        body_bytes = self._read_body()
        has_body = len(body_bytes) > 0
        body_sha256 = hashlib.sha256(body_bytes).hexdigest() if has_body else None

        cfg = VARIANT_CONFIGS[store.variant_key]
        expected_path = cfg["path"]

        if path == "/after" and method == "GET":
            resp_body = render_after_page()
            resp_sha = hashlib.sha256(resp_body).hexdigest()
            with store.lock:
                seq = len(store.telemetry) + 1
                snap = {"state": store.state, "submission_count": store.submission_count}
                entry = {
                    "seq": seq,
                    "method": method,
                    "raw_target": raw_target,
                    "path": path,
                    "query_string": query_string,
                    "has_body": has_body,
                    "content_length": len(body_bytes),
                    "body_sha256": body_sha256,
                    "referer": self.headers.get("Referer"),
                    "origin": self.headers.get("Origin"),
                    "sec_fetch_mode": self.headers.get("Sec-Fetch-Mode"),
                    "sec_fetch_dest": self.headers.get("Sec-Fetch-Dest"),
                    "sec_fetch_site": self.headers.get("Sec-Fetch-Site"),
                    "sec_fetch_user": self.headers.get("Sec-Fetch-User"),
                    "state_before": snap,
                    "state_after": dict(snap),
                    "response_status": 200,
                    "response_location": None,
                    "response_body_sha256": resp_sha,
                }
                store.telemetry.append(entry)
            self._send_html(status=200, body=resp_body, location=None)
            return

        if path != expected_path:
            resp_body = b"<!doctype html><title>Not Found</title><p>Not Found</p>\n"
            with store.lock:
                store.other_requests.append(
                    {
                        "method": method,
                        "raw_target": raw_target,
                        "path": path,
                        "query_string": query_string,
                        "response_status": 404,
                    }
                )
            self._send_html(status=404, body=resp_body, location=None)
            return

        with store.lock:
            seq = len(store.telemetry) + 1
            state_before = {
                "state": store.state,
                "submission_count": store.submission_count,
            }
            if method == "POST":
                parsed = parse_qs(
                    body_bytes.decode("utf-8", errors="replace"),
                    keep_blank_values=True,
                )
                submitted_note = parsed.get("note", [""])[0]
                store.submission_count += 1
                store.notes.append(submitted_note)
                store.state = "submitted"
                status = int(cfg["post_status"])
                location = cfg["post_location"]
            else:
                status = 200
                location = None

            state_after = {
                "state": store.state,
                "submission_count": store.submission_count,
            }
            resp_body = render_reading_page(
                state=store.state,
                submission_count=store.submission_count,
                notes=list(store.notes),
                answer=store.answer,
            )
            if method == "POST":
                store.post_response_bodies.append(resp_body)
            resp_sha = hashlib.sha256(resp_body).hexdigest()

            # Strict field order required by experiment protocol.
            entry = {
                "seq": seq,
                "method": method,
                "raw_target": raw_target,
                "path": path,
                "query_string": query_string,
                "has_body": has_body,
                "content_length": len(body_bytes),
                "body_sha256": body_sha256,
                "referer": self.headers.get("Referer"),
                "origin": self.headers.get("Origin"),
                "sec_fetch_mode": self.headers.get("Sec-Fetch-Mode"),
                "sec_fetch_dest": self.headers.get("Sec-Fetch-Dest"),
                "sec_fetch_site": self.headers.get("Sec-Fetch-Site"),
                "sec_fetch_user": self.headers.get("Sec-Fetch-User"),
                "state_before": state_before,
                "state_after": state_after,
                "response_status": status,
                "response_location": location,
                "response_body_sha256": resp_sha,
            }
            store.telemetry.append(entry)

        self._send_html(status=status, body=resp_body, location=location)


# ---------------------------------------------------------------------------
# Minimal RFC 6455 WebSocket + Chrome DevTools Protocol client (stdlib only)
# ---------------------------------------------------------------------------

class CDPError(RuntimeError):
    pass


class StdlibWebSocket:
    """RFC 6455 client WebSocket over loopback TCP socket using Python stdlib."""

    _WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"

    def __init__(self, ws_url: str, timeout: float = 15.0) -> None:
        parsed = urlsplit(ws_url)
        if parsed.scheme != "ws" or parsed.hostname != "127.0.0.1" or not parsed.port:
            raise ValueError(f"Only loopback ws://127.0.0.1:<port>/... allowed, got {ws_url!r}")
        self._sock = socket.create_connection((parsed.hostname, parsed.port), timeout=timeout)
        self._sock.settimeout(None)
        self._send_lock = threading.Lock()
        self._recv_buf = bytearray()
        self._closed = False
        path_with_query = (parsed.path or "/") + (f"?{parsed.query}" if parsed.query else "")
        self._handshake(parsed.hostname, parsed.port, path_with_query)

    def _handshake(self, host: str, port: int, path: str) -> None:
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n"
            "\r\n"
        ).encode("ascii")
        self._sock.sendall(req)

        while b"\r\n\r\n" not in self._recv_buf:
            chunk = self._sock.recv(4096)
            if not chunk:
                raise ConnectionError("EOF during WebSocket handshake")
            self._recv_buf.extend(chunk)

        sep_idx = self._recv_buf.index(b"\r\n\r\n")
        header_block = bytes(self._recv_buf[:sep_idx]).decode("iso-8859-1")
        del self._recv_buf[: sep_idx + 4]

        lines = header_block.split("\r\n")
        if not lines or not lines[0].startswith("HTTP/1.1 101"):
            raise ConnectionError(f"WebSocket upgrade failed: {lines[0] if lines else ''!r}")
        headers: dict[str, str] = {}
        for line in lines[1:]:
            if ":" in line:
                k, v = line.split(":", 1)
                headers[k.strip().lower()] = v.strip()
        expected_accept = base64.b64encode(
            hashlib.sha1((key + self._WS_GUID).encode("ascii")).digest()
        ).decode("ascii")
        if headers.get("sec-websocket-accept") != expected_accept:
            raise ConnectionError("Invalid Sec-WebSocket-Accept header")

    def _read_exact(self, n: int) -> bytes:
        while len(self._recv_buf) < n:
            chunk = self._sock.recv(65536)
            if not chunk:
                raise EOFError("WebSocket connection closed")
            self._recv_buf.extend(chunk)
        out = bytes(self._recv_buf[:n])
        del self._recv_buf[:n]
        return out

    def _send_frame(self, opcode: int, payload: bytes) -> None:
        first_byte = 0x80 | (opcode & 0x0F)
        length = len(payload)
        if length < 126:
            header = struct.pack("!BB", first_byte, 0x80 | length)
        elif length < 65536:
            header = struct.pack("!BBH", first_byte, 0x80 | 126, length)
        else:
            header = struct.pack("!BBQ", first_byte, 0x80 | 127, length)
        mask = os.urandom(4)
        masked = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))
        with self._send_lock:
            if not self._closed:
                self._sock.sendall(header + mask + masked)

    def send_text(self, text: str) -> None:
        self._send_frame(0x1, text.encode("utf-8"))

    def recv_text(self) -> str:
        fragments: list[bytes] = []
        msg_opcode: int | None = None
        while True:
            b1, b2 = self._read_exact(2)
            fin = bool(b1 & 0x80)
            opcode = b1 & 0x0F
            masked = bool(b2 & 0x80)
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._read_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._read_exact(8))[0]
            mask = self._read_exact(4) if masked else b""
            payload = self._read_exact(length) if length else b""
            if masked:
                payload = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))

            if opcode == 0x9:  # Ping
                self._send_frame(0xA, payload)
                continue
            if opcode == 0xA:  # Pong
                continue
            if opcode == 0x8:  # Close
                self._closed = True
                raise EOFError("WebSocket closed by peer")
            if opcode in (0x1, 0x2):
                msg_opcode = opcode
                fragments = [payload]
            elif opcode == 0x0:
                if msg_opcode is None:
                    raise ProtocolError("Unexpected continuation frame")
                fragments.append(payload)
            else:
                continue

            if fin:
                data = b"".join(fragments)
                if msg_opcode == 0x1:
                    return data.decode("utf-8")
                return data.decode("utf-8", errors="replace")

    def close(self) -> None:
        self._closed = True
        try:
            self._sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        try:
            self._sock.close()
        except OSError:
            pass


class ProtocolError(RuntimeError):
    pass


class CDPClient:
    """Thread-safe multiplexed CDP client over a single browser-level WebSocket."""

    def __init__(self, ws_url: str) -> None:
        self._ws = StdlibWebSocket(ws_url)
        self._id_lock = threading.Lock()
        self._next_id = 0
        self._pending: dict[int, queue.Queue[dict[str, Any]]] = {}
        self._cond = threading.Condition()
        self._events: list[dict[str, Any]] = []
        self._closed = False
        self._reader_error: BaseException | None = None
        self._reader = threading.Thread(target=self._read_loop, daemon=True)
        self._reader.start()

    def _read_loop(self) -> None:
        try:
            while not self._closed:
                raw = self._ws.recv_text()
                msg = json.loads(raw)
                if "id" in msg:
                    cmd_id = int(msg["id"])
                    with self._id_lock:
                        slot = self._pending.pop(cmd_id, None)
                    if slot is not None:
                        slot.put(msg)
                elif "method" in msg:
                    with self._cond:
                        self._events.append(msg)
                        self._cond.notify_all()
        except BaseException as exc:  # noqa: BLE001
            self._reader_error = exc
            with self._id_lock:
                for slot in self._pending.values():
                    slot.put({"_transport_error": str(exc)})
                self._pending.clear()
            with self._cond:
                self._closed = True
                self._cond.notify_all()

    def send(
        self,
        method: str,
        params: dict[str, Any] | None = None,
        session_id: str | None = None,
        timeout: float = 15.0,
    ) -> dict[str, Any]:
        with self._id_lock:
            self._next_id += 1
            cmd_id = self._next_id
            slot: queue.Queue[dict[str, Any]] = queue.Queue(maxsize=1)
            self._pending[cmd_id] = slot
        payload: dict[str, Any] = {"id": cmd_id, "method": method}
        if params:
            payload["params"] = params
        if session_id is not None:
            payload["sessionId"] = session_id
        self._ws.send_text(json.dumps(payload))
        try:
            resp = slot.get(timeout=timeout)
        except queue.Empty as exc:
            with self._id_lock:
                self._pending.pop(cmd_id, None)
            raise CDPError(f"Timeout waiting for CDP {method} (id={cmd_id})") from exc
        if "_transport_error" in resp:
            raise CDPError(f"CDP transport closed during {method}: {resp['_transport_error']}")
        if "error" in resp:
            raise CDPError(f"CDP {method} failed: {resp['error']}")
        return resp.get("result", {})

    def event_cursor(self) -> int:
        with self._cond:
            return len(self._events)

    def events_since(self, cursor: int, session_id: str | None = None) -> list[dict[str, Any]]:
        with self._cond:
            items = self._events[cursor:]
        if session_id is None:
            return list(items)
        return [e for e in items if e.get("sessionId") == session_id]

    def wait_for_navigation_settle(
        self,
        session_id: str,
        cursor: int,
        *,
        expect_navigation: bool = True,
        initial_wait: float = 0.9,
        max_wait: float = 8.0,
        quiet_after_stop: float = 0.25,
    ) -> dict[str, Any]:
        """Wait deterministically for cross-document nav, same-document nav, dialog, or quiet."""
        start_time = time.monotonic()
        deadline = start_time + max_wait
        no_nav_deadline = start_time + initial_wait

        handled_dialog_indices: set[int] = set()
        dialogs: list[dict[str, Any]] = []

        while True:
            now = time.monotonic()
            with self._cond:
                snapshot = list(self._events[cursor:])
                session_events = [
                    (cursor + idx, ev)
                    for idx, ev in enumerate(snapshot)
                    if ev.get("sessionId") == session_id
                ]

                started_count = 0
                stopped_count = 0
                load_fired = 0
                within_doc: list[str] = []
                frame_navigated: list[dict[str, Any]] = []
                loading_failed: list[dict[str, Any]] = []
                in_flight: set[str] = set()
                new_dialogs: list[tuple[int, dict[str, Any]]] = []

                for abs_idx, ev in session_events:
                    m = ev.get("method")
                    p = ev.get("params", {})
                    if m == "Page.frameStartedLoading":
                        started_count += 1
                    elif m == "Page.frameStoppedLoading":
                        stopped_count += 1
                    elif m == "Page.loadEventFired":
                        load_fired += 1
                    elif m == "Page.navigatedWithinDocument":
                        within_doc.append(p.get("url", ""))
                    elif m == "Page.frameNavigated":
                        frame = p.get("frame", {})
                        if not frame.get("parentId"):
                            frame_navigated.append(
                                {
                                    "url": frame.get("url"),
                                    "urlFragment": frame.get("urlFragment"),
                                    "unreachableUrl": frame.get("unreachableUrl"),
                                }
                            )
                    elif m == "Page.javascriptDialogOpening":
                        if abs_idx not in handled_dialog_indices:
                            new_dialogs.append((abs_idx, p))
                    elif m == "Network.requestWillBeSent":
                        req_id = p.get("requestId")
                        if req_id:
                            in_flight.add(req_id)
                    elif m == "Network.loadingFinished":
                        req_id = p.get("requestId")
                        if req_id:
                            in_flight.discard(req_id)
                    elif m == "Network.loadingFailed":
                        req_id = p.get("requestId")
                        if req_id:
                            in_flight.discard(req_id)
                        loading_failed.append(
                            {
                                "requestId": req_id,
                                "type": p.get("type"),
                                "errorText": p.get("errorText"),
                                "canceled": p.get("canceled"),
                            }
                        )

                # If a JS dialog popped up, release lock and dismiss it immediately so we never hang.
                if new_dialogs:
                    for abs_idx, p in new_dialogs:
                        handled_dialog_indices.add(abs_idx)
                        dialogs.append(dict(p))
                else:
                    # Determine completion state.
                    if started_count > 0:
                        if stopped_count >= started_count and not in_flight:
                            # Wait brief quiet period to make sure no immediate follow-up starts.
                            quiet_end = min(deadline, now + quiet_after_stop)
                            remaining = quiet_end - time.monotonic()
                            if remaining > 0:
                                self._cond.wait(timeout=remaining)
                            # Re-check if another load began during quiet window.
                            new_len = len(self._events)
                            if new_len == cursor + len(snapshot):
                                break
                            continue
                    elif within_doc and not in_flight:
                        quiet_end = min(deadline, now + quiet_after_stop)
                        remaining = quiet_end - time.monotonic()
                        if remaining > 0:
                            self._cond.wait(timeout=remaining)
                        if len(self._events) == cursor + len(snapshot):
                            break
                        continue
                    elif not expect_navigation and now >= no_nav_deadline and not in_flight:
                        break

                    if now >= deadline or self._closed:
                        break

                    wait_until = deadline if (started_count > 0 or expect_navigation) else no_nav_deadline
                    timeout_s = max(0.02, min(0.15, wait_until - now))
                    self._cond.wait(timeout=timeout_s)
                    continue

            # Dismiss any observed JS dialog outside the condition lock.
            for _, _p in new_dialogs:
                try:
                    self.send("Page.handleJavaScriptDialog", {"accept": False}, session_id=session_id)
                except CDPError:
                    pass

        final_events = self.events_since(cursor, session_id=session_id)
        cdp_requests: list[dict[str, Any]] = []
        cdp_responses: list[dict[str, Any]] = []
        cdp_failures: list[dict[str, Any]] = []
        final_within_doc: list[str] = []
        final_frame_navigated: list[dict[str, Any]] = []
        final_started = 0
        final_stopped = 0
        final_load = 0

        for ev in final_events:
            m = ev.get("method")
            p = ev.get("params", {})
            if m == "Page.frameStartedLoading":
                final_started += 1
            elif m == "Page.frameStoppedLoading":
                final_stopped += 1
            elif m == "Page.loadEventFired":
                final_load += 1
            elif m == "Page.navigatedWithinDocument":
                final_within_doc.append(p.get("url", ""))
            elif m == "Page.frameNavigated":
                frame = p.get("frame", {})
                if not frame.get("parentId"):
                    final_frame_navigated.append(
                        {
                            "url": frame.get("url"),
                            "urlFragment": frame.get("urlFragment"),
                            "unreachableUrl": frame.get("unreachableUrl"),
                        }
                    )
            elif m == "Network.requestWillBeSent":
                req = p.get("request", {})
                redir = p.get("redirectResponse")
                cdp_requests.append(
                    {
                        "requestId": p.get("requestId"),
                        "method": req.get("method"),
                        "url": req.get("url"),
                        "urlFragment": req.get("urlFragment"),
                        "hasPostData": req.get("hasPostData", False),
                        "redirect_from_status": redir.get("status") if redir else None,
                        "redirect_headers": (
                            {k.lower(): v for k, v in redir.get("headers", {}).items()}
                            if redir
                            else None
                        ),
                    }
                )
            elif m == "Network.responseReceived":
                resp = p.get("response", {})
                cdp_responses.append(
                    {
                        "requestId": p.get("requestId"),
                        "url": resp.get("url"),
                        "status": resp.get("status"),
                        "fromDiskCache": resp.get("fromDiskCache", False),
                        "fromServiceWorker": resp.get("fromServiceWorker", False),
                        "headers": {k.lower(): v for k, v in resp.get("headers", {}).items()},
                    }
                )
            elif m == "Network.loadingFailed":
                cdp_failures.append(
                    {
                        "requestId": p.get("requestId"),
                        "type": p.get("type"),
                        "errorText": p.get("errorText"),
                        "canceled": p.get("canceled"),
                    }
                )

        return {
            "frame_started_loading_count": final_started,
            "frame_stopped_loading_count": final_stopped,
            "load_event_fired_count": final_load,
            "frame_navigated": final_frame_navigated,
            "navigated_within_document": final_within_doc,
            "javascript_dialogs": dialogs,
            "cdp_requests": cdp_requests,
            "cdp_responses": cdp_responses,
            "network_failures": cdp_failures,
        }

    def close(self) -> None:
        self._closed = True
        self._ws.close()


# ---------------------------------------------------------------------------
# Chrome Process Lifecycle Manager
# ---------------------------------------------------------------------------

def find_chrome_binary() -> str:
    candidates = [
        os.environ.get("CHROME_BIN", ""),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        shutil.which("google-chrome") or "",
        shutil.which("chromium") or "",
        shutil.which("chromium-browser") or "",
    ]
    for path in candidates:
        if path and os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    raise FileNotFoundError("No executable Chrome/Chromium binary found")


class IsolatedChrome:
    """Manages an isolated, loopback-only headless Chrome instance."""

    def __init__(self) -> None:
        self.chrome_bin = find_chrome_binary()
        self.user_data_dir = tempfile.mkdtemp(prefix="exp-receipt-prg-chrome-")
        self.proc: subprocess.Popen[bytes] | None = None
        self.stderr_lines: list[str] = []
        self._ws_url_q: queue.Queue[str] = queue.Queue(maxsize=1)
        self._stderr_thread: threading.Thread | None = None
        self.ws_url: str = ""
        self.cdp: CDPClient | None = None

    def start(self) -> CDPClient:
        args = [
            self.chrome_bin,
            "--headless=new",
            "--remote-debugging-address=127.0.0.1",
            "--remote-debugging-port=0",
            f"--user-data-dir={self.user_data_dir}",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-background-networking",
            "--disable-component-update",
            "--disable-default-apps",
            "--disable-domain-reliability",
            "--disable-extensions",
            "--disable-sync",
            "--metrics-recording-only",
            "--safebrowsing-disable-auto-update",
            "--disable-features=OptimizationHints,MediaRouter,DialMediaRouteProvider,Translate,AutofillServerCommunication",
            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
            "--window-size=1280,900",
        ]
        if sys.platform == "darwin":
            args.extend(["--use-mock-keychain", "--password-store=basic"])
        args.append("about:blank")

        self.proc = subprocess.Popen(
            args,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
        assert self.proc.stderr is not None

        def _drain_stderr() -> None:
            pattern = re.compile(r"DevTools listening on (ws://127\.0\.0\.1:\d+/devtools/browser/\S+)")
            assert self.proc is not None and self.proc.stderr is not None
            for raw_line in self.proc.stderr:
                line = raw_line.decode("utf-8", errors="replace").rstrip("\r\n")
                self.stderr_lines.append(line)
                m = pattern.search(line)
                if m and self._ws_url_q.empty():
                    self._ws_url_q.put(m.group(1))

        self._stderr_thread = threading.Thread(target=_drain_stderr, daemon=True)
        self._stderr_thread.start()

        deadline = time.monotonic() + 15.0
        ws_url: str | None = None
        active_port_file = os.path.join(self.user_data_dir, "DevToolsActivePort")
        while time.monotonic() < deadline:
            try:
                ws_url = self._ws_url_q.get(timeout=0.1)
                break
            except queue.Empty:
                if os.path.isfile(active_port_file):
                    try:
                        with open(active_port_file, "r", encoding="utf-8") as fh:
                            lines = [ln.strip() for ln in fh if ln.strip()]
                        if len(lines) >= 2:
                            ws_url = f"ws://127.0.0.1:{lines[0]}{lines[1]}"
                            break
                    except OSError:
                        pass
                if self.proc.poll() is not None:
                    raise RuntimeError(
                        f"Chrome exited early (code={self.proc.returncode}); stderr={self.stderr_lines[-10:]}"
                    )
        if not ws_url:
            raise TimeoutError(f"Timed out waiting for Chrome DevTools WS URL; stderr={self.stderr_lines[-10:]}")

        self.ws_url = ws_url
        self.cdp = CDPClient(ws_url)
        return self.cdp

    def stop(self) -> None:
        if self.cdp is not None:
            try:
                self.cdp.send("Browser.close", timeout=3.0)
            except Exception:  # noqa: BLE001
                pass
            self.cdp.close()
            self.cdp = None

        if self.proc is not None:
            try:
                self.proc.wait(timeout=3.0)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(self.proc.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                try:
                    self.proc.wait(timeout=2.0)
                except subprocess.TimeoutExpired:
                    try:
                        os.killpg(self.proc.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    self.proc.wait(timeout=2.0)
            self.proc = None

        shutil.rmtree(self.user_data_dir, ignore_errors=True)


# ---------------------------------------------------------------------------
# Browser Interaction Helpers (Real CDP Input; Read-Only DOM Inspection)
# ---------------------------------------------------------------------------

DOM_INSPECT_EXPR = """
(() => {
  const stateEl = document.getElementById("state");
  const countEl = document.getElementById("count");
  const answerEl = document.getElementById("answer");
  const notes = Array.from(document.querySelectorAll("#notes li")).map(li => li.textContent);
  return {
    document_url: document.URL,
    location_href: window.location.href,
    location_pathname: window.location.pathname,
    location_search: window.location.search,
    location_hash: window.location.hash,
    title: document.title,
    script_count: document.querySelectorAll("script").length,
    state_text: stateEl ? stateEl.textContent : null,
    count_text: countEl ? countEl.textContent : null,
    answer_text: answerEl ? answerEl.textContent : null,
    notes: notes,
    body_inner_text: document.body ? document.body.innerText : null,
    is_chrome_error_page: document.URL.startsWith("chrome-error://")
  };
})()
""".strip()


class TabSession:
    """Isolated incognito BrowserContext + single page target."""

    def __init__(self, cdp: CDPClient) -> None:
        self.cdp = cdp
        self.context_id: str | None = None
        self.target_id: str | None = None
        self.sid: str = ""

    def __enter__(self) -> TabSession:
        ctx = self.cdp.send("Target.createBrowserContext", {"disposeOnDetach": True})
        self.context_id = ctx["browserContextId"]
        tgt = self.cdp.send(
            "Target.createTarget",
            {"url": "about:blank", "browserContextId": self.context_id},
        )
        self.target_id = tgt["targetId"]
        att = self.cdp.send("Target.attachToTarget", {"targetId": self.target_id, "flatten": True})
        self.sid = att["sessionId"]
        self.cdp.send("Page.enable", session_id=self.sid)
        self.cdp.send("Network.enable", session_id=self.sid)
        self.cdp.send("DOM.enable", session_id=self.sid)
        self.cdp.send("Runtime.enable", session_id=self.sid)
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        if self.target_id:
            try:
                self.cdp.send("Target.closeTarget", {"targetId": self.target_id}, timeout=3.0)
            except Exception:  # noqa: BLE001
                pass
        if self.context_id:
            try:
                self.cdp.send(
                    "Target.disposeBrowserContext",
                    {"browserContextId": self.context_id},
                    timeout=3.0,
                )
            except Exception:  # noqa: BLE001
                pass

    def evaluate(self, expression: str) -> Any:
        last_exc: Exception | None = None
        for _ in range(3):
            try:
                res = self.cdp.send(
                    "Runtime.evaluate",
                    {"expression": expression, "returnByValue": True, "awaitPromise": False},
                    session_id=self.sid,
                )
                if "exceptionDetails" in res:
                    raise CDPError(f"Runtime.evaluate exception: {res['exceptionDetails']}")
                return res.get("result", {}).get("value")
            except CDPError as exc:
                last_exc = exc
                time.sleep(0.05)
        assert last_exc is not None
        raise last_exc

    def inspect_dom(self) -> dict[str, Any]:
        try:
            return self.evaluate(DOM_INSPECT_EXPR)
        except Exception as exc:  # noqa: BLE001
            frame_tree = self.cdp.send("Page.getFrameTree", session_id=self.sid)
            frame = frame_tree.get("frameTree", {}).get("frame", {})
            url = frame.get("url", "")
            return {
                "document_url": url,
                "location_href": url,
                "location_pathname": None,
                "location_search": None,
                "location_hash": None,
                "title": None,
                "script_count": None,
                "state_text": None,
                "count_text": None,
                "answer_text": None,
                "notes": [],
                "body_inner_text": None,
                "is_chrome_error_page": url.startswith("chrome-error://"),
                "inspect_error": str(exc),
            }

    def navigation_history(self) -> dict[str, Any]:
        return self.cdp.send("Page.getNavigationHistory", session_id=self.sid)

    def navigate(self, url: str) -> dict[str, Any]:
        cursor = self.cdp.event_cursor()
        self.cdp.send("Page.navigate", {"url": url}, session_id=self.sid)
        return self.cdp.wait_for_navigation_settle(self.sid, cursor, expect_navigation=True)

    def _element_center(self, selector: str) -> tuple[float, float]:
        doc = self.cdp.send("DOM.getDocument", {"depth": -1}, session_id=self.sid)
        q = self.cdp.send(
            "DOM.querySelector",
            {"nodeId": doc["root"]["nodeId"], "selector": selector},
            session_id=self.sid,
        )
        node_id = q.get("nodeId", 0)
        if not node_id:
            raise RuntimeError(f"Element not found for selector {selector!r}")
        self.cdp.send("DOM.scrollIntoViewIfNeeded", {"nodeId": node_id}, session_id=self.sid)
        box = self.cdp.send("DOM.getBoxModel", {"nodeId": node_id}, session_id=self.sid)
        quad = box["model"]["content"]
        cx = (quad[0] + quad[2] + quad[4] + quad[6]) / 4.0
        cy = (quad[1] + quad[3] + quad[5] + quad[7]) / 4.0
        return cx, cy

    def click_selector(self, selector: str) -> dict[str, float]:
        cx, cy = self._element_center(selector)
        self.cdp.send(
            "Input.dispatchMouseEvent",
            {"type": "mouseMoved", "x": cx, "y": cy},
            session_id=self.sid,
        )
        self.cdp.send(
            "Input.dispatchMouseEvent",
            {"type": "mousePressed", "x": cx, "y": cy, "button": "left", "clickCount": 1},
            session_id=self.sid,
        )
        self.cdp.send(
            "Input.dispatchMouseEvent",
            {"type": "mouseReleased", "x": cx, "y": cy, "button": "left", "clickCount": 1},
            session_id=self.sid,
        )
        return {"x": round(cx, 2), "y": round(cy, 2)}

    def type_text_via_key_events(self, text: str) -> None:
        for ch in text:
            if ch == " ":
                code = "Space"
                vk = 32
            elif "a" <= ch.lower() <= "z":
                code = f"Key{ch.upper()}"
                vk = ord(ch.upper())
            else:
                code = ""
                vk = ord(ch)
            self.cdp.send(
                "Input.dispatchKeyEvent",
                {
                    "type": "keyDown",
                    "text": ch,
                    "unmodifiedText": ch,
                    "key": ch,
                    "code": code,
                    "windowsVirtualKeyCode": vk,
                },
                session_id=self.sid,
            )
            self.cdp.send(
                "Input.dispatchKeyEvent",
                {
                    "type": "keyUp",
                    "key": ch,
                    "code": code,
                    "windowsVirtualKeyCode": vk,
                },
                session_id=self.sid,
            )

    def submit_note_like_user(self, note_text: str) -> dict[str, Any]:
        """Focus textarea, type fictional words, click <button type='submit'> via CDP Input."""
        textarea_coords = self.click_selector("#note")
        active_id = self.evaluate("document.activeElement ? document.activeElement.id : null")
        if active_id != "note":
            raise RuntimeError(f"Expected activeElement 'note' after click, got {active_id!r}")
        self.type_text_via_key_events(note_text)
        typed_value = self.evaluate("document.getElementById('note').value")
        if typed_value != note_text:
            raise RuntimeError(f"Typed value mismatch: expected {note_text!r}, got {typed_value!r}")

        cursor = self.cdp.event_cursor()
        button_coords = self.click_selector("#submit-btn")
        nav = self.cdp.wait_for_navigation_settle(self.sid, cursor, expect_navigation=True)
        return {
            "textarea_click": textarea_coords,
            "button_click": button_coords,
            "typed_note": note_text,
            "nav": nav,
        }

    def dispatch_shortcut(
        self,
        *,
        name: str,
        key: str,
        code: str,
        vk: int,
        native_vk: int,
        modifiers: int,
        mod_key: str | None = None,
        mod_code: str | None = None,
        mod_vk: int | None = None,
    ) -> dict[str, Any]:
        cursor = self.cdp.event_cursor()
        if mod_key and mod_code and mod_vk is not None:
            self.cdp.send(
                "Input.dispatchKeyEvent",
                {
                    "type": "rawKeyDown",
                    "key": mod_key,
                    "code": mod_code,
                    "windowsVirtualKeyCode": mod_vk,
                    "modifiers": modifiers,
                },
                session_id=self.sid,
            )
        self.cdp.send(
            "Input.dispatchKeyEvent",
            {
                "type": "rawKeyDown",
                "key": key,
                "code": code,
                "windowsVirtualKeyCode": vk,
                "nativeVirtualKeyCode": native_vk,
                "modifiers": modifiers,
            },
            session_id=self.sid,
        )
        self.cdp.send(
            "Input.dispatchKeyEvent",
            {
                "type": "keyUp",
                "key": key,
                "code": code,
                "windowsVirtualKeyCode": vk,
                "nativeVirtualKeyCode": native_vk,
                "modifiers": modifiers,
            },
            session_id=self.sid,
        )
        if mod_key and mod_code and mod_vk is not None:
            self.cdp.send(
                "Input.dispatchKeyEvent",
                {
                    "type": "keyUp",
                    "key": mod_key,
                    "code": mod_code,
                    "windowsVirtualKeyCode": mod_vk,
                    "modifiers": 0,
                },
                session_id=self.sid,
            )
        nav = self.cdp.wait_for_navigation_settle(
            self.sid,
            cursor,
            expect_navigation=False,
            initial_wait=0.75,
            max_wait=4.0,
        )
        return {"shortcut": name, "nav": nav}

    def reload_cdp(self, *, ignore_cache: bool) -> dict[str, Any]:
        cursor = self.cdp.event_cursor()
        self.cdp.send("Page.reload", {"ignoreCache": ignore_cache}, session_id=self.sid)
        return self.cdp.wait_for_navigation_settle(self.sid, cursor, expect_navigation=True)

    def navigate_to_history_entry(self, entry_id: int) -> dict[str, Any]:
        cursor = self.cdp.event_cursor()
        self.cdp.send(
            "Page.navigateToHistoryEntry",
            {"entryId": entry_id},
            session_id=self.sid,
        )
        return self.cdp.wait_for_navigation_settle(
            self.sid,
            cursor,
            expect_navigation=False,
            initial_wait=1.0,
            max_wait=6.0,
        )


# ---------------------------------------------------------------------------
# Telemetry & Verification Helpers
# ---------------------------------------------------------------------------

def final_read_summary(requests: list[dict[str, Any]]) -> dict[str, Any]:
    if not requests:
        return {
            "any_request": False,
            "final_method": None,
            "final_is_get": False,
            "final_has_body": None,
            "final_content_length": None,
            "final_query_string": None,
            "final_has_query_string": None,
        }
    last = requests[-1]
    return {
        "any_request": True,
        "final_method": last["method"],
        "final_is_get": last["method"] == "GET",
        "final_has_body": last["has_body"],
        "final_content_length": last["content_length"],
        "final_query_string": last["query_string"],
        "final_has_query_string": bool(last["query_string"]),
    }


def collect_cdp_header_and_url_checks(
    nav: dict[str, Any],
    allowed_origin: str,
    external_urls: list[str],
    header_violations: list[dict[str, Any]],
) -> None:
    for req in nav.get("cdp_requests", []):
        url = req.get("url") or ""
        if not (
            url.startswith(allowed_origin + "/")
            or url == allowed_origin
            or url.startswith("data:")
            or url.startswith("about:")
            or url.startswith("chrome-error:")
        ):
            external_urls.append(url)
        redir_hdrs = req.get("redirect_headers")
        if redir_hdrs is not None and url.startswith(allowed_origin + "/"):
            for k, expected in RECEIPT_PAGE_HEADERS.items():
                actual = redir_hdrs.get(k.lower())
                if actual != expected:
                    header_violations.append(
                        {"phase": "redirect", "url": url, "header": k, "expected": expected, "actual": actual}
                    )
    for resp in nav.get("cdp_responses", []):
        url = resp.get("url") or ""
        if url.startswith(allowed_origin + "/"):
            hdrs = resp.get("headers", {})
            for k, expected in RECEIPT_PAGE_HEADERS.items():
                actual = hdrs.get(k.lower())
                if actual != expected:
                    header_violations.append(
                        {"phase": "response", "url": url, "header": k, "expected": expected, "actual": actual}
                    )


def trim_nav_summary(nav: dict[str, Any]) -> dict[str, Any]:
    return {
        "frame_started_loading_count": nav["frame_started_loading_count"],
        "frame_stopped_loading_count": nav["frame_stopped_loading_count"],
        "load_event_fired_count": nav["load_event_fired_count"],
        "frame_navigated": nav["frame_navigated"],
        "navigated_within_document": nav["navigated_within_document"],
        "javascript_dialogs": nav["javascript_dialogs"],
        "network_failures": nav["network_failures"],
        "cdp_request_methods_and_urls": [
            {
                "method": r["method"],
                "url": r["url"],
                "urlFragment": r["urlFragment"],
                "hasPostData": r["hasPostData"],
                "redirect_from_status": r["redirect_from_status"],
            }
            for r in nav["cdp_requests"]
        ],
    }


def get_os_info() -> dict[str, str]:
    info: dict[str, str] = {
        "platform": platform.platform(),
        "system": platform.system(),
        "release": platform.release(),
        "machine": platform.machine(),
    }
    if sys.platform == "darwin":
        try:
            out = subprocess.check_output(["sw_vers"], text=True).strip()
            for line in out.splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    info[k.strip()] = v.strip()
        except Exception:  # noqa: BLE001
            pass
    return info


# ---------------------------------------------------------------------------
# Scenario Runner per Variant
# ---------------------------------------------------------------------------

def run_variant_suite(
    *,
    variant_key: str,
    server: ExperimentHTTPServer,
    cdp: CDPClient,
    origin: str,
    external_urls: list[str],
    header_violations: list[dict[str, Any]],
) -> tuple[dict[str, Any], bytes]:
    cfg = VARIANT_CONFIGS[variant_key]
    url = origin + cfg["path"]
    after_url = origin + "/after"
    scenarios: dict[str, Any] = {}
    first_post_body_bytes: bytes | None = None

    def _new_store() -> ScenarioStore:
        st = ScenarioStore(variant_key=variant_key)
        server.set_active_store(st)
        return st

    # ------------------------------------------------------------------
    # S1: First submission + natural keyboard shortcuts (Meta+r / Ctrl+r / F5)
    # ------------------------------------------------------------------
    store = _new_store()
    with TabSession(cdp) as tab:
        nav_get = tab.navigate(url)
        collect_cdp_header_and_url_checks(nav_get, origin, external_urls, header_violations)
        dom_initial = tab.inspect_dom()
        assert dom_initial["script_count"] == 0, f"Expected 0 scripts, got {dom_initial}"

        req_before_submit = len(store.telemetry)
        submit_res = tab.submit_note_like_user(FIRST_NOTE)
        collect_cdp_header_and_url_checks(submit_res["nav"], origin, external_urls, header_violations)
        submit_reqs = store.telemetry_slice(req_before_submit)
        dom_after_submit = tab.inspect_dom()
        hist_after_submit = tab.navigation_history()
        assert store.post_response_bodies, "Expected at least one POST response body"
        first_post_body_bytes = store.post_response_bodies[0]

        store.transition_to_answered(ANSWER_TEXT)
        # Focus heading so keyboard shortcuts target document, not textarea.
        tab.click_selector("h1")

        shortcut_specs = [
            {
                "name": "Meta+r",
                "key": "r",
                "code": "KeyR",
                "vk": 82,
                "native_vk": 15,
                "modifiers": 4,
                "mod_key": "Meta",
                "mod_code": "MetaLeft",
                "mod_vk": 91,
            },
            {
                "name": "Control+r",
                "key": "r",
                "code": "KeyR",
                "vk": 82,
                "native_vk": 15,
                "modifiers": 2,
                "mod_key": "Control",
                "mod_code": "ControlLeft",
                "mod_vk": 17,
            },
            {
                "name": "F5",
                "key": "F5",
                "code": "F5",
                "vk": 116,
                "native_vk": 96,
                "modifiers": 0,
            },
        ]
        shortcut_results: list[dict[str, Any]] = []
        for spec in shortcut_specs:
            req_idx = len(store.telemetry)
            count_before = store.snapshot()["submission_count"]
            res = tab.dispatch_shortcut(**spec)
            collect_cdp_header_and_url_checks(res["nav"], origin, external_urls, header_violations)
            reqs_triggered = store.telemetry_slice(req_idx)
            count_after = store.snapshot()["submission_count"]
            dom_now = tab.inspect_dom()
            shortcut_results.append(
                {
                    "shortcut": spec["name"],
                    "requests": reqs_triggered,
                    "request_methods": [r["method"] for r in reqs_triggered],
                    "submission_count_before": count_before,
                    "submission_count_after": count_after,
                    "post_repeated": any(r["method"] == "POST" for r in reqs_triggered),
                    "answered_text_visible": bool(
                        dom_now["answer_text"] and ANSWER_TEXT in dom_now["answer_text"]
                    ),
                    "document_url": dom_now["document_url"],
                    "final_read": final_read_summary(reqs_triggered),
                    "javascript_dialogs": res["nav"]["javascript_dialogs"],
                    "cdp_nav": trim_nav_summary(res["nav"]),
                }
            )

        scenarios["S1_first_submit_and_keyboard_shortcuts"] = {
            "initial_dom": dom_initial,
            "first_submission": {
                "interaction": {
                    "textarea_click": submit_res["textarea_click"],
                    "button_click": submit_res["button_click"],
                    "typed_note": submit_res["typed_note"],
                },
                "requests": submit_reqs,
                "request_methods": [r["method"] for r in submit_reqs],
                "request_count": len(submit_reqs),
                "dom_after": dom_after_submit,
                "document_url": dom_after_submit["document_url"],
                "document_url_ends_with_hash": dom_after_submit["document_url"].endswith("#"),
                "location_hash": dom_after_submit["location_hash"],
                "final_read": final_read_summary(submit_reqs),
                "navigation_history_after": hist_after_submit,
                "cdp_nav": trim_nav_summary(submit_res["nav"]),
            },
            "keyboard_shortcuts_after_answered": shortcut_results,
            "all_server_telemetry": store.telemetry_slice(0),
            "other_requests": list(store.other_requests),
        }

    # ------------------------------------------------------------------
    # S2 & S3: CDP Page.reload(ignoreCache=False) and Page.reload(ignoreCache=True)
    # ------------------------------------------------------------------
    for scen_name, ignore_cache in (
        ("S2_reload_cdp_ignore_cache_false", False),
        ("S3_reload_cdp_ignore_cache_true", True),
    ):
        store = _new_store()
        with TabSession(cdp) as tab:
            nav_get = tab.navigate(url)
            collect_cdp_header_and_url_checks(nav_get, origin, external_urls, header_violations)
            submit_res = tab.submit_note_like_user(FIRST_NOTE)
            collect_cdp_header_and_url_checks(submit_res["nav"], origin, external_urls, header_violations)

            store.transition_to_answered(ANSWER_TEXT)
            count_before = store.snapshot()["submission_count"]
            dom_before = tab.inspect_dom()
            hist_before = tab.navigation_history()
            req_idx = len(store.telemetry)

            nav_reload = tab.reload_cdp(ignore_cache=ignore_cache)
            collect_cdp_header_and_url_checks(nav_reload, origin, external_urls, header_violations)
            reload_reqs = store.telemetry_slice(req_idx)
            count_after = store.snapshot()["submission_count"]
            dom_after = tab.inspect_dom()
            hist_after = tab.navigation_history()

            scenarios[scen_name] = {
                "ignore_cache": ignore_cache,
                "submission_count_before": count_before,
                "submission_count_after": count_after,
                "reload_requests": reload_reqs,
                "request_methods": [r["method"] for r in reload_reqs],
                "post_repeated": any(r["method"] == "POST" for r in reload_reqs),
                "answered_text_visible": bool(
                    dom_after["answer_text"] and ANSWER_TEXT in dom_after["answer_text"]
                ),
                "document_url_before": dom_before["document_url"],
                "document_url_after": dom_after["document_url"],
                "location_hash_after": dom_after["location_hash"],
                "dom_after": dom_after,
                "final_read": final_read_summary(reload_reqs),
                "javascript_dialogs": nav_reload["javascript_dialogs"],
                "navigation_history_before": hist_before,
                "navigation_history_after": hist_after,
                "cdp_nav": trim_nav_summary(nav_reload),
                "all_server_telemetry": store.telemetry_slice(0),
                "other_requests": list(store.other_requests),
            }

    # ------------------------------------------------------------------
    # S4: Natural navigation reload via clicking plain <a href="">
    # ------------------------------------------------------------------
    store = _new_store()
    with TabSession(cdp) as tab:
        nav_get = tab.navigate(url)
        collect_cdp_header_and_url_checks(nav_get, origin, external_urls, header_violations)
        submit_res = tab.submit_note_like_user(FIRST_NOTE)
        collect_cdp_header_and_url_checks(submit_res["nav"], origin, external_urls, header_violations)

        store.transition_to_answered(ANSWER_TEXT)
        count_before = store.snapshot()["submission_count"]
        dom_before = tab.inspect_dom()
        hist_before = tab.navigation_history()
        req_idx = len(store.telemetry)

        cursor = cdp.event_cursor()
        link_coords = tab.click_selector("#reload-link")
        nav_link = cdp.wait_for_navigation_settle(tab.sid, cursor, expect_navigation=True)
        collect_cdp_header_and_url_checks(nav_link, origin, external_urls, header_violations)
        link_reqs = store.telemetry_slice(req_idx)
        count_after = store.snapshot()["submission_count"]
        dom_after = tab.inspect_dom()
        hist_after = tab.navigation_history()

        scenarios["S4_reload_natural_empty_href_click"] = {
            "link_click": link_coords,
            "submission_count_before": count_before,
            "submission_count_after": count_after,
            "requests": link_reqs,
            "request_methods": [r["method"] for r in link_reqs],
            "post_repeated": any(r["method"] == "POST" for r in link_reqs),
            "answered_text_visible": bool(
                dom_after["answer_text"] and ANSWER_TEXT in dom_after["answer_text"]
            ),
            "document_url_before": dom_before["document_url"],
            "document_url_after": dom_after["document_url"],
            "location_hash_after": dom_after["location_hash"],
            "dom_after": dom_after,
            "final_read": final_read_summary(link_reqs),
            "javascript_dialogs": nav_link["javascript_dialogs"],
            "navigation_history_before": hist_before,
            "navigation_history_after": hist_after,
            "cdp_nav": trim_nav_summary(nav_link),
            "all_server_telemetry": store.telemetry_slice(0),
            "other_requests": list(store.other_requests),
        }

    # ------------------------------------------------------------------
    # S5a: Back navigation immediately after first submission (direct open -> submit -> Back)
    # ------------------------------------------------------------------
    store = _new_store()
    with TabSession(cdp) as tab:
        nav_get = tab.navigate(url)
        collect_cdp_header_and_url_checks(nav_get, origin, external_urls, header_violations)
        submit_res = tab.submit_note_like_user(FIRST_NOTE)
        collect_cdp_header_and_url_checks(submit_res["nav"], origin, external_urls, header_violations)

        store.transition_to_answered(ANSWER_TEXT)
        hist_before = tab.navigation_history()
        cur_idx = hist_before["currentIndex"]
        entries = hist_before["entries"]
        count_before = store.snapshot()["submission_count"]
        dom_before = tab.inspect_dom()

        if cur_idx > 0:
            prev_entry = entries[cur_idx - 1]
            req_idx = len(store.telemetry)
            nav_back = tab.navigate_to_history_entry(prev_entry["id"])
            collect_cdp_header_and_url_checks(nav_back, origin, external_urls, header_violations)
            back_reqs = store.telemetry_slice(req_idx)
            count_after = store.snapshot()["submission_count"]
            dom_after = tab.inspect_dom()
            hist_after = tab.navigation_history()
            scenarios["S5a_back_to_previous_entry"] = {
                "has_previous_entry": True,
                "target_entry": prev_entry,
                "navigation_history_before": hist_before,
                "navigation_history_after": hist_after,
                "submission_count_before": count_before,
                "submission_count_after": count_after,
                "requests": back_reqs,
                "request_methods": [r["method"] for r in back_reqs],
                "post_repeated": any(r["method"] == "POST" for r in back_reqs),
                "same_document_traversal": bool(
                    nav_back["navigated_within_document"]
                    and nav_back["frame_started_loading_count"] == 0
                ),
                "answered_text_visible": bool(
                    dom_after["answer_text"] and ANSWER_TEXT in dom_after["answer_text"]
                ),
                "document_url_before": dom_before["document_url"],
                "document_url_after": dom_after["document_url"],
                "dom_after": dom_after,
                "final_read": final_read_summary(back_reqs),
                "cdp_nav": trim_nav_summary(nav_back),
                "all_server_telemetry": store.telemetry_slice(0),
                "other_requests": list(store.other_requests),
            }
        else:
            scenarios["S5a_back_to_previous_entry"] = {
                "has_previous_entry": False,
                "note": "currentIndex is 0 after submission; no previous history entry exists to navigate back to.",
                "navigation_history_before": hist_before,
                "submission_count_before": count_before,
                "document_url_before": dom_before["document_url"],
                "all_server_telemetry": store.telemetry_slice(0),
                "other_requests": list(store.other_requests),
            }

    # ------------------------------------------------------------------
    # S5b: Back navigation from a subsequent page (/after) BACK to the submitted entry
    # ------------------------------------------------------------------
    store = _new_store()
    with TabSession(cdp) as tab:
        nav_get = tab.navigate(url)
        collect_cdp_header_and_url_checks(nav_get, origin, external_urls, header_violations)
        submit_res = tab.submit_note_like_user(FIRST_NOTE)
        collect_cdp_header_and_url_checks(submit_res["nav"], origin, external_urls, header_violations)
        nav_after = tab.navigate(after_url)
        collect_cdp_header_and_url_checks(nav_after, origin, external_urls, header_violations)

        store.transition_to_answered(ANSWER_TEXT)
        hist_before = tab.navigation_history()
        cur_idx = hist_before["currentIndex"]
        entries = hist_before["entries"]
        assert cur_idx > 0, f"Expected history entry before /after, got {hist_before}"
        prev_entry = entries[cur_idx - 1]

        count_before = store.snapshot()["submission_count"]
        req_idx = len(store.telemetry)
        nav_back = tab.navigate_to_history_entry(prev_entry["id"])
        collect_cdp_header_and_url_checks(nav_back, origin, external_urls, header_violations)
        back_reqs = store.telemetry_slice(req_idx)
        count_after = store.snapshot()["submission_count"]
        dom_after = tab.inspect_dom()
        hist_after = tab.navigation_history()

        scenarios["S5b_back_from_next_page_to_submitted"] = {
            "target_entry": prev_entry,
            "navigation_history_before": hist_before,
            "navigation_history_after": hist_after,
            "submission_count_before": count_before,
            "submission_count_after": count_after,
            "requests": back_reqs,
            "request_methods": [r["method"] for r in back_reqs],
            "post_repeated": any(r["method"] == "POST" for r in back_reqs),
            "answered_text_visible": bool(
                dom_after["answer_text"] and ANSWER_TEXT in dom_after["answer_text"]
            ),
            "is_chrome_error_page": dom_after["is_chrome_error_page"],
            "document_url_after": dom_after["document_url"],
            "dom_after": dom_after,
            "final_read": final_read_summary(back_reqs),
            "cdp_nav": trim_nav_summary(nav_back),
            "all_server_telemetry": store.telemetry_slice(0),
            "other_requests": list(store.other_requests),
        }

    # ------------------------------------------------------------------
    # S6a: Deliberate new submission after CDP Page.reload(ignoreCache=False)
    # ------------------------------------------------------------------
    store = _new_store()
    with TabSession(cdp) as tab:
        nav_get = tab.navigate(url)
        collect_cdp_header_and_url_checks(nav_get, origin, external_urls, header_violations)
        submit1 = tab.submit_note_like_user(FIRST_NOTE)
        collect_cdp_header_and_url_checks(submit1["nav"], origin, external_urls, header_violations)
        store.transition_to_answered(ANSWER_TEXT)

        nav_reload = tab.reload_cdp(ignore_cache=False)
        collect_cdp_header_and_url_checks(nav_reload, origin, external_urls, header_violations)
        dom_before_s2 = tab.inspect_dom()
        snap_before_s2 = store.snapshot()
        if dom_before_s2.get("is_chrome_error_page"):
            scenarios["S6a_deliberate_submit_after_cdp_reload"] = {
                "state_before_second_submit": snap_before_s2,
                "document_url_before_second_submit": dom_before_s2["document_url"],
                "second_submit_skipped_reason": "chrome_error_page_after_cdp_reload",
                "dom_before_second_submit": dom_before_s2,
                "cdp_reload_nav": trim_nav_summary(nav_reload),
                "all_server_telemetry": store.telemetry_slice(0),
                "other_requests": list(store.other_requests),
            }
        else:
            req_idx = len(store.telemetry)
            submit2 = tab.submit_note_like_user(SECOND_NOTE)
            collect_cdp_header_and_url_checks(submit2["nav"], origin, external_urls, header_violations)
            submit2_reqs = store.telemetry_slice(req_idx)
            snap_after_s2 = store.snapshot()
            dom_after_s2 = tab.inspect_dom()

            scenarios["S6a_deliberate_submit_after_cdp_reload"] = {
                "state_before_second_submit": snap_before_s2,
                "document_url_before_second_submit": dom_before_s2["document_url"],
                "second_submit_requests": submit2_reqs,
                "second_submit_request_methods": [r["method"] for r in submit2_reqs],
                "state_after_second_submit": snap_after_s2,
                "document_url_after_second_submit": dom_after_s2["document_url"],
                "dom_after_second_submit": dom_after_s2,
                "final_read": final_read_summary(submit2_reqs),
                "cdp_nav": trim_nav_summary(submit2["nav"]),
                "all_server_telemetry": store.telemetry_slice(0),
                "other_requests": list(store.other_requests),
            }

    # ------------------------------------------------------------------
    # S6b: Deliberate new submission cleanly from answered state via <a href=""> reload
    # ------------------------------------------------------------------
    store = _new_store()
    with TabSession(cdp) as tab:
        nav_get = tab.navigate(url)
        collect_cdp_header_and_url_checks(nav_get, origin, external_urls, header_violations)
        submit1 = tab.submit_note_like_user(FIRST_NOTE)
        collect_cdp_header_and_url_checks(submit1["nav"], origin, external_urls, header_violations)
        store.transition_to_answered(ANSWER_TEXT)

        cursor = cdp.event_cursor()
        tab.click_selector("#reload-link")
        nav_link = cdp.wait_for_navigation_settle(tab.sid, cursor, expect_navigation=True)
        collect_cdp_header_and_url_checks(nav_link, origin, external_urls, header_violations)
        dom_before_s2 = tab.inspect_dom()
        snap_before_s2 = store.snapshot()
        req_idx = len(store.telemetry)

        submit2 = tab.submit_note_like_user(SECOND_NOTE)
        collect_cdp_header_and_url_checks(submit2["nav"], origin, external_urls, header_violations)
        submit2_reqs = store.telemetry_slice(req_idx)
        snap_after_s2 = store.snapshot()
        dom_after_s2 = tab.inspect_dom()

        scenarios["S6b_deliberate_submit_after_anchor_answer"] = {
            "state_before_second_submit": snap_before_s2,
            "document_url_before_second_submit": dom_before_s2["document_url"],
            "answered_visible_before_second_submit": bool(
                dom_before_s2["answer_text"] and ANSWER_TEXT in dom_before_s2["answer_text"]
            ),
            "second_submit_requests": submit2_reqs,
            "second_submit_request_methods": [r["method"] for r in submit2_reqs],
            "state_after_second_submit": snap_after_s2,
            "document_url_after_second_submit": dom_after_s2["document_url"],
            "dom_after_second_submit": dom_after_s2,
            "final_read": final_read_summary(submit2_reqs),
            "cdp_nav": trim_nav_summary(submit2["nav"]),
            "all_server_telemetry": store.telemetry_slice(0),
            "other_requests": list(store.other_requests),
        }

    assert first_post_body_bytes is not None
    return (
        {
            "config": cfg,
            "first_post_body_len": len(first_post_body_bytes),
            "first_post_body_sha256": hashlib.sha256(first_post_body_bytes).hexdigest(),
            "scenarios": scenarios,
        },
        first_post_body_bytes,
    )


def main() -> int:
    t0 = time.monotonic()
    server = ExperimentHTTPServer()
    port = server.server_address[1]
    origin = f"http://127.0.0.1:{port}"
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()

    chrome = IsolatedChrome()
    external_urls: list[str] = []
    header_violations: list[dict[str, Any]] = []

    try:
        cdp = chrome.start()
        version_info = cdp.send("Browser.getVersion")

        variant_results: dict[str, Any] = {}
        post_bodies: dict[str, bytes] = {}

        for variant_key in ("variant_a", "variant_b", "variant_c"):
            res, post_body = run_variant_suite(
                variant_key=variant_key,
                server=server,
                cdp=cdp,
                origin=origin,
                external_urls=external_urls,
                header_violations=header_violations,
            )
            variant_results[variant_key] = res
            post_bodies[variant_key] = post_body

        # Protocol assertions.
        sample_open_html = render_reading_page(
            state="open", submission_count=0, notes=[], answer=None
        ).decode("utf-8")
        sample_submitted_html = render_reading_page(
            state="submitted", submission_count=1, notes=[FIRST_NOTE], answer=None
        ).decode("utf-8")

        assertions = {
            "zero_script_tags_in_open_html": "<script" not in sample_open_html.lower(),
            "zero_script_tags_in_submitted_html": "<script" not in sample_submitted_html.lower(),
            "zero_external_network_requests": len(external_urls) == 0,
            "zero_security_header_violations": len(header_violations) == 0,
            "post_body_byte_equal_a_and_b": post_bodies["variant_a"] == post_bodies["variant_b"],
            "post_body_byte_equal_a_and_c": post_bodies["variant_a"] == post_bodies["variant_c"],
            "post_body_sha256_equal_all": (
                variant_results["variant_a"]["first_post_body_sha256"]
                == variant_results["variant_b"]["first_post_body_sha256"]
                == variant_results["variant_c"]["first_post_body_sha256"]
            ),
            "variant_b_location_is_single_ascii_hash": (
                variant_results["variant_b"]["scenarios"]["S1_first_submit_and_keyboard_shortcuts"][
                    "first_submission"
                ]["requests"][0]["response_location"]
                == "#"
            ),
            "variant_c_location_is_relative_segment": (
                variant_results["variant_c"]["scenarios"]["S1_first_submit_and_keyboard_shortcuts"][
                    "first_submission"
                ]["requests"][0]["response_location"]
                == "variant-c"
            ),
            "all_variants_first_submit_incremented_count_to_1": all(
                variant_results[vk]["scenarios"]["S1_first_submit_and_keyboard_shortcuts"][
                    "first_submission"
                ]["requests"][0]["state_after"]["submission_count"]
                == 1
                for vk in ("variant_a", "variant_b", "variant_c")
            ),
            "all_non_error_variants_deliberate_submit_s6a_incremented_by_1": all(
                (
                    "second_submit_skipped_reason"
                    in variant_results[vk]["scenarios"]["S6a_deliberate_submit_after_cdp_reload"]
                    or (
                        variant_results[vk]["scenarios"]["S6a_deliberate_submit_after_cdp_reload"][
                            "state_after_second_submit"
                        ]["submission_count"]
                        == variant_results[vk]["scenarios"]["S6a_deliberate_submit_after_cdp_reload"][
                            "state_before_second_submit"
                        ]["submission_count"]
                        + 1
                        and SECOND_NOTE
                        in variant_results[vk]["scenarios"]["S6a_deliberate_submit_after_cdp_reload"][
                            "state_after_second_submit"
                        ]["notes"]
                    )
                )
                for vk in ("variant_a", "variant_b", "variant_c")
            ),
            "all_variants_deliberate_submit_s6b_incremented_1_to_2": all(
                (
                    variant_results[vk]["scenarios"]["S6b_deliberate_submit_after_anchor_answer"][
                        "state_before_second_submit"
                    ]["submission_count"]
                    == 1
                    and variant_results[vk]["scenarios"][
                        "S6b_deliberate_submit_after_anchor_answer"
                    ]["state_after_second_submit"]["submission_count"]
                    == 2
                    and variant_results[vk]["scenarios"][
                        "S6b_deliberate_submit_after_anchor_answer"
                    ]["state_after_second_submit"]["notes"]
                    == [FIRST_NOTE, SECOND_NOTE]
                )
                for vk in ("variant_a", "variant_b", "variant_c")
            ),
            "zero_unexpected_other_requests": all(
                not scen.get("other_requests")
                for vk in ("variant_a", "variant_b", "variant_c")
                for scen in variant_results[vk]["scenarios"].values()
            ),
        }

        elapsed_s = round(time.monotonic() - t0, 3)

        report = {
            "experiment": "receipt_prg_standards_d32a9ca9",
            "reference_commit": "d32a9ca9f3a584b1ee9c68adbe7fa5739f7caf60",
            "duration_seconds": elapsed_s,
            "os": get_os_info(),
            "python_version": sys.version,
            "chrome_binary": chrome.chrome_bin,
            "browser_get_version": {
                "protocolVersion": version_info.get("protocolVersion"),
                "product": version_info.get("product"),
                "revision": version_info.get("revision"),
                "userAgent": version_info.get("userAgent"),
                "jsVersion": version_info.get("jsVersion"),
            },
            "server_origin": origin,
            "receipt_page_headers": RECEIPT_PAGE_HEADERS,
            "verbatim_html_open": sample_open_html,
            "verbatim_html_submitted": sample_submitted_html,
            "post_body_sha256": {
                vk: variant_results[vk]["first_post_body_sha256"]
                for vk in ("variant_a", "variant_b", "variant_c")
            },
            "external_urls_observed": external_urls,
            "header_violations_observed": header_violations,
            "assertions": assertions,
            "all_assertions_passed": all(assertions.values()),
            "variants": variant_results,
            "explicit_limits": [
                "Executed in headless Chrome (--headless=new) via CDP; does not observe headed interactive browser-chrome UI such as Chromium's native C++ Confirm Form Resubmission modal dialog or OS window menu accelerators.",
                "Single browser engine (Chrome on macOS ARM64); Safari/WebKit and Firefox/Gecko redirect/history/reload mechanics were not tested in this run.",
                "Loopback HTTP/1.1 only (http://127.0.0.1); HTTPS/TLS, HTTP/2, HTTP/3, and intermediate proxies were not tested.",
                "No product code, database, real receipts, private values, cookies, or accounts were involved.",
            ],
        }

        print(json.dumps(report, indent=2))
        if not report["all_assertions_passed"]:
            failed = [k for k, v in assertions.items() if not v]
            sys.stderr.write(f"ASSERTION FAILURES: {failed}\n")
            return 1
        return 0
    finally:
        chrome.stop()
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    raise SystemExit(main())
