"""A local Twilio-compatible SMS provider, run as its OWN process (#502).

Test support, never product. It stands where a real SMS provider would stand,
so that the adapter (`packages/spine/notify/twilio_shape.py`) can be witnessed
against something that stalls, refuses, answers late, answers twice and dies,
across a real process boundary and a real loopback socket.

**THE LEDGER IS THE RECEIVING SIDE'S TRUTH.** Every request the fake reads is
written to its own SQLite file (WAL, `synchronous=OFF`) and committed BEFORE it
decides; its decision is committed BEFORE it answers. A test reads the ledger
after the fake has died, so "received and accepted, then died" and "never
received" can be told apart. The ledger keeps whether the credential matched,
never a header: no credential is stored.

**AS STRICT AS A PROVIDER, NOT MORE OBLIGING** (the attacker's §7, and round
one's review of #847). Before any scripted fate it checks, in a provider's
order: a `Host` header; the method; the account path; the credential; a
`Content-Type` of `application/x-www-form-urlencoded`; the parameters (`To`,
`From`, `Body` and nothing else); a `To` that is a dialable North American
number WITH an area code, refusing area codes that begin 0 or 1, service codes
(N11), codes whose middle digit is 9, and 555; the configured sender; and a
body of at most 1600 UTF-16 code units (the provider's count: a character
outside the Basic Multilingual Plane counts two). It honours no client
reference and offers no lookup. Its ledger also records whether the request
asked to close the connection. Every shape and error code here is general knowledge of
the provider's public API, NOT verified today against the provider (#550 owns
that, in founder-authorized staging).

The fate of an accepted-for-processing request is scripted per `To`:
`accept`, `refuse`, `refuse_string_code`, `throttle`, `server_error`,
`interim` (a 1xx, then the answer), `redirect` (302, 303, 307, 308), `stall`,
`slow_accept` (the answer one byte at a time), `close_mid_body`,
`cut_close_delimited`, `close_delimited`, `chunked`, `hold_open`, `twice`,
`wrong_shape`, `garbage`, `trickle` (an answer whose body never ends, one byte
at a time, faster than any read times out), `die`, `accept_then_die`. One fate cannot be keyed
by `To`, because the fake never reads far enough to learn it: `never_read`
(configured for the whole fake) accepts every connection and never reads a
byte, so a large request fills the socket buffers and the writer blocks.

Run: `python -m packages.spine.tests.sms_provider_fake --fd N --ledger PATH
--config PATH`. The listener is the test's, handed over by file descriptor; the
fake binds nothing itself. `FakeProvider` below is the harness a test uses: it
starts the process, waits for readiness, and CLOSES ITS OWN COPY of the
listener, so that a dead fake really refuses connections (the attacker's P2: a
parent that keeps its copy makes a dead fake look like a stall).

Fictional data only: numbers `+1 NPA 555 01xx`, a placeholder credential.
"""
from __future__ import annotations

import argparse
import base64
import hmac
import json
import os
import re
import secrets
import select
import socket
import sqlite3
import struct
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qsl

REPO = Path(__file__).resolve().parents[3]

#: A dialable North American number with an area code: `+1`, then ten digits,
#: area code and exchange each starting 2-9 (general knowledge).
DIALABLE = re.compile(r"\A\+1[2-9]\d{2}[2-9]\d{6}\Z")
#: The provider's single-message body limit, in characters (general knowledge).
BODY_LIMIT = 1600
PARAMS = frozenset({"To", "From", "Body"})
#: The fake reads a request of up to this many bytes, so that a request far
#: larger than one socket write (the adapter's `sendall` witness) is read whole.
REQUEST_LIMIT = 16 * 1024 * 1024

#: Error codes (general knowledge, not verified today).
AUTH_FAILED = 20003
METHOD_NOT_ALLOWED = 20004
NOT_FOUND = 20404
TOO_MANY = 20429
INVALID_TO = 21211
BODY_REQUIRED = 21602
FROM_NOT_OWNED = 21606
BODY_TOO_LONG = 21617
INVALID_PARAMETER = 21609
BAD_REQUEST = 20001

SCHEMA = """
CREATE TABLE IF NOT EXISTS connections (seq INTEGER PRIMARY KEY, at_fake TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS received (
  seq INTEGER PRIMARY KEY,
  at_fake TEXT NOT NULL,
  method TEXT, path TEXT, to_number TEXT, from_number TEXT,
  body BLOB, body_chars INTEGER, body_units INTEGER, asked_close INTEGER,
  credential_ok INTEGER NOT NULL,
  decision TEXT, status INTEGER, sid TEXT,
  answered INTEGER NOT NULL DEFAULT 0
);
"""


# ── the fake process ─────────────────────────────────────────────────────
class Ledger:
    def __init__(self, path):
        self._lock = threading.Lock()
        self._db = sqlite3.connect(path, check_same_thread=False,
                                   isolation_level=None)
        self._db.execute("PRAGMA journal_mode=WAL")
        # OFF: a commit outlives the killed process without a forced write, and more the fake does not need. Forced
        # writes put the speed of the disk into every answer.
        self._db.execute("PRAGMA synchronous=OFF")
        self._db.executescript(SCHEMA)

    def _now(self):
        return datetime.now(timezone.utc).isoformat()

    def connection(self):
        with self._lock:
            self._db.execute("INSERT INTO connections (at_fake) VALUES (?)",
                             (self._now(),))

    def received(self, **row) -> int:
        with self._lock:
            cur = self._db.execute(
                "INSERT INTO received (at_fake, method, path, to_number, "
                "from_number, body, body_chars, body_units, asked_close, "
                "credential_ok) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (self._now(), row["method"], row["path"], row["to"],
                 row["sender"], row["body"], row["chars"], row["units"],
                 int(row["asked_close"]), int(row["credential_ok"])))
            return cur.lastrowid

    def decided(self, seq, decision, status, sid=None):
        with self._lock:
            self._db.execute("UPDATE received SET decision = ?, status = ?, "
                             "sid = ? WHERE seq = ?",
                             (decision, status, sid, seq))

    def answered(self, seq):
        with self._lock:
            self._db.execute("UPDATE received SET answered = 1 WHERE seq = ?",
                             (seq,))


def _reason(status):
    return {100: "Continue", 103: "Early Hints", 200: "OK", 201: "Created",
            302: "Found", 303: "See Other", 307: "Temporary Redirect",
            308: "Permanent Redirect", 400: "Bad Request",
            401: "Unauthorized", 404: "Not Found", 405: "Method Not Allowed",
            429: "Too Many Requests", 500: "Internal Server Error"}.get(
                status, "Status")


def _head(status, headers):
    lines = [f"HTTP/1.1 {status} {_reason(status)}"]
    lines += [f"{k}: {v}" for k, v in headers]
    return ("\r\n".join(lines) + "\r\n\r\n").encode("ascii")


def _json_reply(status, payload, extra=()):
    body = json.dumps(payload).encode("utf-8")
    return _head(status, [("Content-Type", "application/json"),
                          ("Content-Length", str(len(body))),
                          ("Connection", "close"), *extra]) + body


def _error(status, code, message, extra=()):
    return _json_reply(status, {"code": code, "message": message,
                                "status": status}, extra)


def _accepted_body(sid, to, sender, text):
    return {"sid": sid, "status": "queued", "to": to, "from": sender,
            "body": text, "error_code": None, "error_message": None}


def _units(text):
    """The provider's count of a body: UTF-16 code units (general knowledge)."""
    return len(text.encode("utf-16-le")) // 2


def _dialable_area(npa):
    """A service code (N11), a middle digit 9, or 555 is no dialable area code
    (general knowledge); codes beginning 0 or 1 fail `DIALABLE` already."""
    return npa[1:] != "11" and npa[1] != "9" and npa != "555"


def _new_sid():
    return "SM" + secrets.token_hex(16)


def _read_request(conn):
    """The request's head and body, or None if the client closed early."""
    conn.settimeout(10)
    data = b""
    while b"\r\n\r\n" not in data:
        chunk = conn.recv(65536)
        if not chunk:
            return None
        data += chunk
        if len(data) > REQUEST_LIMIT:
            return None
    head, _, rest = data.partition(b"\r\n\r\n")
    lines = head.split(b"\r\n")
    try:
        method, path, _version = lines[0].decode("ascii").split(" ", 2)
    except ValueError:
        return None
    headers = {}
    for line in lines[1:]:
        name, _, value = line.decode("latin-1").partition(":")
        headers[name.strip().lower()] = value.strip()
    length = int(headers.get("content-length", "0") or "0")
    if length > REQUEST_LIMIT:
        return None
    while len(rest) < length:
        chunk = conn.recv(65536)
        if not chunk:
            return None
        rest += chunk
    return method, path, headers, rest[:length]


def _hold(conn, seconds=60.0):
    """Keep the socket open, writing nothing, until the client goes away or
    the time runs out."""
    end = time.monotonic() + seconds
    conn.setblocking(False)
    while time.monotonic() < end:
        ready, _, _ = select.select([conn], [], [], 0.2)
        if ready:
            try:
                if not conn.recv(4096):
                    return
            except (BlockingIOError, InterruptedError):
                continue
            except OSError:
                return


def _unread(conn, seconds=60.0):
    """Keep an accepted connection open without reading from it."""
    time.sleep(seconds)
    try:
        conn.close()
    except OSError:
        pass


class Fake:
    def __init__(self, listener, ledger, config):
        self.listener = listener
        self.ledger = ledger
        self.account = config["account"]
        self.secret = config["secret"]
        self.sender = config["sender"]
        self.fates = config.get("fates", {})
        self.default = config.get("default", {"fate": "accept"})
        self.never_read = bool(config.get("never_read", False))
        self.path = f"/2010-04-01/Accounts/{self.account}/Messages.json"
        token = base64.b64encode(
            f"{self.account}:{self.secret}".encode("ascii")).decode("ascii")
        self._expected_auth = f"Basic {token}"

    def serve(self):
        while True:
            conn, _ = self.listener.accept()
            self.ledger.connection()
            if self.never_read:
                # Hold the connection, read nothing, answer nothing.
                threading.Thread(target=_unread, args=(conn,), daemon=True).start()
                continue
            threading.Thread(target=self._one, args=(conn,), daemon=True).start()

    def _one(self, conn):
        try:
            self._handle(conn)
        except OSError:
            pass
        finally:
            try:
                conn.close()
            except OSError:
                pass

    def _handle(self, conn):
        request = _read_request(conn)
        if request is None:
            return
        method, path, headers, raw = request
        credential_ok = hmac.compare_digest(
            headers.get("authorization", "").encode("latin-1"),
            self._expected_auth.encode("ascii"))
        try:
            params = parse_qsl(raw.decode("ascii"), keep_blank_values=True,
                               strict_parsing=bool(raw), encoding="utf-8",
                               errors="strict")
        except (UnicodeDecodeError, ValueError):
            params = None
        fields = dict(params or ())
        to, sender, text = (fields.get("To"), fields.get("From"),
                            fields.get("Body"))
        seq = self.ledger.received(
            method=method, path=path, to=to, sender=sender,
            body=text.encode("utf-8") if text is not None else None,
            chars=len(text) if text is not None else None,
            units=_units(text) if text is not None else None,
            asked_close=headers.get("connection", "").lower() == "close",
            credential_ok=credential_ok)

        def refuse(status, code, message, decision="refused", extra=()):
            self.ledger.decided(seq, decision, status)
            conn.sendall(_error(status, code, message, extra))
            self.ledger.answered(seq)

        # The provider's own checks, in its order, before any fate.
        if not headers.get("host"):
            return refuse(400, BAD_REQUEST, "Bad Request")
        if method != "POST":
            return refuse(405, METHOD_NOT_ALLOWED, "Method not allowed")
        if not credential_ok:
            return refuse(401, AUTH_FAILED, "Authenticate")
        if path != self.path:
            return refuse(404, NOT_FOUND, "The requested resource was not found")
        content_type = headers.get("content-type", "").partition(";")[0]
        if content_type.strip().lower() != "application/x-www-form-urlencoded":
            return refuse(400, BAD_REQUEST,
                          "The request's content type is not form-encoded")
        if params is None or set(fields) - PARAMS or len(params) != len(fields):
            return refuse(400, INVALID_PARAMETER, "Invalid parameter")
        if not to or not DIALABLE.match(to) or not _dialable_area(to[2:5]):
            return refuse(400, INVALID_TO,
                          f"The 'To' number {to} is not a valid phone number.")
        if sender != self.sender:
            return refuse(400, FROM_NOT_OWNED,
                          f"The From phone number {sender} is not a valid, "
                          "SMS-capable inbound phone number for your account.")
        if not text:
            return refuse(400, BODY_REQUIRED, "Message body is required.")
        if _units(text) > BODY_LIMIT:
            return refuse(400, BODY_TOO_LONG,
                          "The concatenated message body exceeds the 1600 "
                          "character limit.")
        fate = dict(self.default)
        fate.update(self.fates.get(to, {}))
        self._fate(conn, seq, fate, to, sender, text)

    def _fate(self, conn, seq, fate, to, sender, text):
        name = fate["fate"]
        ledger = self.ledger

        def accept(decision="accepted", status=201):
            sid = _new_sid()
            ledger.decided(seq, decision, status, sid)
            return sid

        def answer(data):
            conn.sendall(data)
            ledger.answered(seq)

        if name == "accept":
            status = int(fate.get("status", 201))
            sid = accept(status=status)
            answer(_json_reply(status, _accepted_body(sid, to, sender, text)))
        elif name == "refuse_numeric_code":
            # An integer code that spells the number: only a bounded code may
            # reach a refusal's text.
            ledger.decided(seq, "refused", 400)
            answer(_json_reply(400, {"code": int(to[1:]), "message": "refused",
                                     "status": 400}))
        elif name == "json_not_object":
            # An accepting status whose JSON body is not an object.
            accept()
            body = json.dumps(fate.get("value", [])).encode()
            answer(_head(201, [("Content-Type", "application/json"),
                               ("Content-Length", str(len(body))),
                               ("Connection", "close")]) + body)
        elif name == "bad_sid":
            sid = accept()
            answer(_json_reply(201, {**_accepted_body(sid, to, sender, text),
                                     "sid": fate["sid"]}))
        elif name == "length_and_chunked":
            # Both framings at once: a reply no reader may trust.
            sid = accept()
            body = json.dumps(_accepted_body(sid, to, sender, text)).encode()
            answer(_head(201, [("Content-Type", "application/json"),
                               ("Content-Length", "2"),
                               ("Transfer-Encoding", "chunked"),
                               ("Connection", "close")])
                   + f"{len(body):x}\r\n".encode() + body + b"\r\n0\r\n\r\n")
        elif name == "chunk_without_crlf":
            # Chunk data not followed by its CRLF.
            sid = accept()
            body = json.dumps(_accepted_body(sid, to, sender, text)).encode()
            answer(_head(201, [("Content-Type", "application/json"),
                               ("Transfer-Encoding", "chunked"),
                               ("Connection", "close")])
                   + f"{len(body):x}\r\n".encode() + body + b"XX0\r\n\r\n")
        elif name == "switching":
            # 101 is not an interim answer to skip.
            sid = accept()
            answer(_head(101, [("Upgrade", "h2c"), ("Connection", "Upgrade")])
                   + _json_reply(201, _accepted_body(sid, to, sender, text)))
        elif name == "bad_header_line":
            sid = accept()
            body = json.dumps(_accepted_body(sid, to, sender, text)).encode()
            answer(b"HTTP/1.1 201 Created\r\nno colon on this line\r\n"
                   + f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode()
                   + body)
        elif name == "other_version":
            sid = accept()
            data = _json_reply(201, _accepted_body(sid, to, sender, text))
            answer(fate.get("version", "HTTP/2.0").encode() + data[len(b"HTTP/1.1"):])
        elif name == "big_reply":
            # An accept with its sid, padded past the adapter's 64 KiB cap.
            sid = accept()
            answer(_json_reply(201, {**_accepted_body(sid, to, sender, text),
                                     "pad": "x" * (70 * 1024)}))
        elif name == "no_content_with_length":
            # 204 or 304 carrying a Content-Length: neither has a body to read.
            status = int(fate["status"])
            sid = accept(status=status)
            body = json.dumps(_accepted_body(sid, to, sender, text)).encode()
            data = _head(status, [("Content-Length", str(len(body)))])
            if fate.get("send_body", True):
                data += body
            conn.sendall(data)
            ledger.answered(seq)
            _hold(conn, float(fate.get("seconds", 60)))
        elif name == "chunked_open_trailer":
            # The last chunk, then a trailer section that never ends.
            sid = accept()
            body = json.dumps(_accepted_body(sid, to, sender, text)).encode()
            conn.sendall(_head(201, [("Content-Type", "application/json"),
                                     ("Transfer-Encoding", "chunked")])
                         + f"{len(body):x}\r\n".encode() + body
                         + b"\r\n0\r\nX-Trailer: 1\r\n")
            _hold(conn, float(fate.get("seconds", 60)))
        elif name == "reset_after_close_delimited":
            # A close-delimited body that LOOKS complete, then a reset where its
            # close should be: a reset is never the end of the body.
            sid = accept()
            body = json.dumps(_accepted_body(sid, to, sender, text)).encode()
            conn.sendall(_head(201, [("Content-Type", "application/json"),
                                     ("Connection", "close")]) + body)
            time.sleep(float(fate.get("after", 0.3)))
            conn.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER,
                            struct.pack("ii", 1, 0))
            conn.close()
        elif name == "refuse":
            ledger.decided(seq, "refused", 400)
            answer(_error(400, INVALID_TO,
                          f"The 'To' number {to} is not a valid phone number."))
        elif name == "refuse_string_code":
            # A code field that is not a number, carrying the endpoint: only a
            # bounded integer may survive into a refusal's text.
            ledger.decided(seq, "refused", 400)
            answer(_json_reply(400, {"code": to, "message": f"refused {to}",
                                     "status": 400}))
        elif name == "throttle":
            ledger.decided(seq, "throttled", 429)
            answer(_error(429, TOO_MANY, "Too Many Requests",
                          extra=(("Retry-After", "1"),)))
        elif name == "server_error":
            # Accepted for processing, then an error answered: why a 5xx is
            # ambiguous and never a refusal.
            accept(status=500)
            answer(_error(500, 20500, "Internal Server Error"))
        elif name == "interim":
            sid = accept()
            interim = int(fate.get("status", 100))
            extra = [("Link", "</x>; rel=preload")] if interim == 103 else []
            answer(_head(interim, extra)
                   + _json_reply(201, _accepted_body(sid, to, sender, text)))
        elif name == "redirect":
            status = int(fate["status"])
            # 302 and 303 after a POST mean "processed, look elsewhere"; 307
            # and 308 promise the request was not processed.
            if status in (302, 303):
                accept(status=status)
            else:
                ledger.decided(seq, "not_processed", status)
            answer(_head(status, [("Location", "http://127.0.0.1:9/elsewhere"),
                                  ("Content-Length", "0"),
                                  ("Connection", "close")]))
        elif name == "stall":
            ledger.decided(seq, "stalled", None)
            _hold(conn, float(fate.get("seconds", 60)))
        elif name == "slow_accept":
            sid = accept()
            data = _json_reply(201, _accepted_body(sid, to, sender, text))
            gap = float(fate.get("gap", 0.05))
            for i in range(len(data)):
                conn.sendall(data[i:i + 1])
                time.sleep(gap)
            ledger.answered(seq)
        elif name == "close_mid_body":
            sid = accept()
            data = _json_reply(201, _accepted_body(sid, to, sender, text))
            conn.sendall(data[: len(data) - 20])
            # then the connection closes, short of its Content-Length
        elif name == "cut_close_delimited":
            # A close-delimited answer whose body LOOKS complete, but whose
            # close never comes: only the far end's close proves it is all
            # there, and a deadline reached first must never stand in for it
            # (the attacker's P4).
            sid = accept()
            body = json.dumps(_accepted_body(sid, to, sender, text)).encode()
            conn.sendall(_head(201, [("Content-Type", "application/json"),
                                     ("Connection", "close")]) + body)
            _hold(conn, float(fate.get("seconds", 60)))
        elif name == "close_delimited":
            sid = accept()
            body = json.dumps(_accepted_body(sid, to, sender, text)).encode()
            answer(_head(201, [("Content-Type", "application/json"),
                               ("Connection", "close")]) + body)
        elif name == "chunked":
            sid = accept()
            body = json.dumps(_accepted_body(sid, to, sender, text)).encode()
            half = len(body) // 2
            chunks = b"".join(f"{len(p):x}\r\n".encode() + p + b"\r\n"
                              for p in (body[:half], body[half:]))
            answer(_head(201, [("Content-Type", "application/json"),
                               ("Transfer-Encoding", "chunked"),
                               ("Connection", "close")])
                   + chunks + b"0\r\n\r\n")
        elif name == "hold_open":
            sid = accept()
            body = json.dumps(_accepted_body(sid, to, sender, text)).encode()
            answer(_head(201, [("Content-Type", "application/json"),
                               ("Content-Length", str(len(body)))]) + body)
            _hold(conn, float(fate.get("seconds", 60)))
        elif name == "twice":
            sid = accept()
            other = _new_sid()
            answer(_json_reply(201, _accepted_body(sid, to, sender, text))
                   + _json_reply(201, _accepted_body(other, to, sender, text)))
        elif name == "wrong_shape":
            accept()
            if fate.get("json", True):
                answer(_json_reply(201, {"id": "not-a-message-id",
                                         "status": "queued"}))
            else:
                data = b"<html>queued</html>"
                answer(_head(201, [("Content-Type", "text/html"),
                                   ("Content-Length", str(len(data))),
                                   ("Connection", "close")]) + data)
        elif name == "garbage":
            accept()
            answer(b"HTTP/9 what\r\n\r\nnonsense")
        elif name == "trickle":
            # Accepted, then a close-delimited body that never ends: one byte
            # every `gap` seconds, until the client goes away. No read ever
            # times out; only the deadline can end the call.
            accept()
            conn.sendall(_head(201, [("Content-Type", "application/json"),
                                     ("Connection", "close")]))
            gap = float(fate.get("gap", 0.0001))
            end = time.monotonic() + float(fate.get("seconds", 60))
            while time.monotonic() < end:
                conn.sendall(b" ")
                time.sleep(gap)
        elif name == "die":
            # Received and recorded, never decided, never answered.
            os._exit(3)
        elif name == "accept_then_die":
            accept()
            os._exit(3)
        else:
            raise SystemExit(f"unknown fate {name!r}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sms_provider_fake")
    ap.add_argument("--fd", type=int, required=True)
    ap.add_argument("--ledger", required=True)
    ap.add_argument("--config", required=True)
    args = ap.parse_args(argv)
    with open(args.config, encoding="utf-8") as f:
        config = json.load(f)
    listener = socket.socket(fileno=args.fd)
    ledger = Ledger(args.ledger)
    print("ready", flush=True)
    Fake(listener, ledger, config).serve()


# ── the harness a test uses ───────────────────────────────────────────────
class FakeProvider:
    """Start the fake as its own process on a loopback listener this harness
    reserves; read its ledger; kill it. Use as a context manager."""

    def __init__(self, *, account, secret, sender, fates=None, default=None,
                 never_read=False):
        self._dir = tempfile.TemporaryDirectory(prefix="sms-provider-fake-")
        here = Path(self._dir.name)
        self.ledger_path = here / "ledger.sqlite"
        config_path = here / "config.json"
        fd = os.open(config_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump({"account": account, "secret": secret, "sender": sender,
                       "fates": fates or {},
                       "default": default or {"fate": "accept"},
                       "never_read": never_read}, f)
        listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        listener.bind(("127.0.0.1", 0))
        listener.listen(64)
        self.port = listener.getsockname()[1]
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
               "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUNBUFFERED": "1"}
        try:
            self.process = subprocess.Popen(
                [sys.executable, "-m", "packages.spine.tests.sms_provider_fake",
                 "--fd", str(listener.fileno()), "--ledger",
                 str(self.ledger_path), "--config", str(config_path)],
                cwd=REPO, env=env, stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                pass_fds=(listener.fileno(),))
        finally:
            # The parent's copy goes NOW: the child holds its own, and a
            # parent that kept one would answer TCP handshakes for a dead fake.
            listener.close()
        ready, _, _ = select.select([self.process.stdout], [], [], 15)
        line = self.process.stdout.readline() if ready else b""
        if line.strip() != b"ready":
            self.stop()
            raise RuntimeError("the provider fake did not become ready")

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.stop()

    def stop(self):
        if self.process.poll() is None:
            self.process.kill()
        self.process.wait(timeout=10)
        for stream in (self.process.stdout, self.process.stderr):
            if stream is not None:
                stream.close()
        self._dir.cleanup()

    def wait_dead(self, timeout=10.0) -> int:
        return self.process.wait(timeout=timeout)

    def rows(self) -> list[dict]:
        db = sqlite3.connect(f"file:{self.ledger_path}?mode=ro", uri=True)
        try:
            db.row_factory = sqlite3.Row
            return [dict(r) for r in db.execute(
                "SELECT * FROM received ORDER BY seq")]
        finally:
            db.close()

    def every_cell(self) -> str:
        """Every cell of every ledger table, as one text, for a test that
        searches the ledger for what must never be in it."""
        db = sqlite3.connect(f"file:{self.ledger_path}?mode=ro", uri=True)
        try:
            tables = [t for (t,) in db.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'")]
            return "\n".join(" ".join(str(c) for c in row)
                             for t in tables
                             for row in db.execute(f"SELECT * FROM {t}"))
        finally:
            db.close()

    def connections(self) -> int:
        db = sqlite3.connect(f"file:{self.ledger_path}?mode=ro", uri=True)
        try:
            return db.execute("SELECT count(*) FROM connections").fetchone()[0]
        finally:
            db.close()


if __name__ == "__main__":
    main()
