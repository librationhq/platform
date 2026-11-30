"""A local SES-v2-compatible email provider, run as its OWN process (#502, the email slice).

Test support, never product. It stands where a real email provider would stand, so that the adapter
(`packages/spine/notify/ses_shape.py`) and the started worker can be witnessed against something that accepts,
refuses, stalls and dies, across a real process boundary and a real loopback socket. The SMS fake's sibling
(`sms_provider_fake.py`), whose request reader and silent hold it reuses.

**THE LEDGER IS THE RECEIVING SIDE'S TRUTH.** Every connection is counted, and every request the fake reads is
written to its own SQLite file (WAL, `synchronous=FULL`) and committed BEFORE it decides; its decision is committed
BEFORE it answers. A test reads the ledger after the fake has died. The ledger keeps whether the credential
matched, never a header: no credential is stored.

**AS STRICT AS A PROVIDER, NOT MORE OBLIGING.** Before any scripted fate it checks, in this order: a `Host` header;
the method; the credential; the path `/v2/email/outbound-emails`; a `Content-Type` of `application/json`; a JSON
object holding exactly `FromEmailAddress`, `Destination` (exactly one `ToAddresses` entry) and `Content.Simple`
(a `Subject` and a text `Body`, each with `Data` and `Charset`), and nothing else; a destination shaped like an
address; the configured sender; a subject and a body that are not empty. It does NOT check the fictional register:
a provider would not, so the adapter's own wall is what a witness sees. It offers no idempotency key.

**THE CREDENTIAL IS A PLACEHOLDER, NOT REQUEST SIGNING.** A real SES request is signed (SigV4); this fake checks
one fixed placeholder header and refuses any other (403), so a wrong credential is still refused. Real signing is
owed before any real provider is used. Every shape and error name here is general knowledge of the provider's
public API, NOT verified today against the provider.

The fate of a well-formed request is scripted per destination address: `accept` (200 with a `MessageId`),
`refuse` (400 `MessageRejected`, whose message names the address, as a provider's may), `server_error` (accepted
for processing, then a 500), `throttle` (a 429), `redirect` (a 307), `id_is_the_address` (a 200 whose `MessageId` is the address: no id a record may keep),
`stall` (read, never answered) and `die` (read and recorded, then the process exits).

Run: `python -m packages.spine.tests.email_provider_fake --fd N --ledger PATH --config PATH`. `FakeEmailProvider`
below is the harness a test uses; like the SMS fake's, it closes its own copy of the listener once the child holds
it, so a dead fake really refuses connections.

Fictional data only: `example.edu` addresses, a placeholder credential.
"""
from __future__ import annotations

import argparse
import base64
import hmac
import json
import os
import re
import select
import socket
import sqlite3
import subprocess
import sys
import tempfile
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

from packages.spine.tests.sms_provider_fake import _head, _hold, _read_request

REPO = Path(__file__).resolve().parents[3]
PATH = "/v2/email/outbound-emails"
#: The placeholder scheme the adapter presents (`ses_shape.PLACEHOLDER_SCHEME`): not SigV4.
SCHEME = "LIBRATION-LOOPBACK-PLACEHOLDER"
#: An address's general shape (general knowledge): a local part, `@`, a dotted domain.
ADDRESS = re.compile(r"\A[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\Z")
TOP = frozenset({"FromEmailAddress", "Destination", "Content"})

SCHEMA = """
CREATE TABLE IF NOT EXISTS connections (seq INTEGER PRIMARY KEY, at_fake TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS received (
  seq INTEGER PRIMARY KEY,
  at_fake TEXT NOT NULL,
  method TEXT, path TEXT, to_address TEXT, from_address TEXT, subject TEXT, body TEXT,
  credential_ok INTEGER NOT NULL,
  decision TEXT, status INTEGER, message_id TEXT,
  answered INTEGER NOT NULL DEFAULT 0
);
"""


class Ledger:
    def __init__(self, path):
        self._lock = threading.Lock()
        self._db = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        self._db.execute("PRAGMA journal_mode=WAL")
        self._db.execute("PRAGMA synchronous=FULL")
        self._db.executescript(SCHEMA)

    @staticmethod
    def _now():
        return datetime.now(timezone.utc).isoformat()

    def connection(self):
        with self._lock:
            self._db.execute("INSERT INTO connections (at_fake) VALUES (?)", (self._now(),))

    def received(self, **row) -> int:
        with self._lock:
            return self._db.execute(
                "INSERT INTO received (at_fake, method, path, to_address, from_address, subject, body, "
                "credential_ok) VALUES (?,?,?,?,?,?,?,?)",
                (self._now(), row["method"], row["path"], row["to"], row["sender"], row["subject"], row["body"],
                 int(row["credential_ok"]))).lastrowid

    def decided(self, seq, decision, status, message_id=None):
        with self._lock:
            self._db.execute("UPDATE received SET decision = ?, status = ?, message_id = ? WHERE seq = ?",
                             (decision, status, message_id, seq))

    def answered(self, seq):
        with self._lock:
            self._db.execute("UPDATE received SET answered = 1 WHERE seq = ?", (seq,))


def _reply(status, payload, error_type=None):
    body = json.dumps(payload).encode("utf-8")
    extra = [("x-amzn-ErrorType", error_type)] if error_type else []
    return _head(status, [("Content-Type", "application/json"), ("Content-Length", str(len(body))),
                          ("Connection", "close"), *extra]) + body


def _text(part):
    """`part`'s `Data` when it is `{"Data": str, "Charset": "UTF-8"}` exactly, else None."""
    if type(part) is dict and set(part) == {"Data", "Charset"} and part["Charset"] == "UTF-8" \
            and type(part["Data"]) is str:
        return part["Data"]
    return None


def _shape(raw):
    """`(to, sender, subject, body)` of a well-formed request, or None."""
    try:
        doc = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError, RecursionError):
        return None
    if type(doc) is not dict or set(doc) != TOP:
        return None
    dest, content = doc["Destination"], doc["Content"]
    if type(dest) is not dict or set(dest) != {"ToAddresses"} or type(dest["ToAddresses"]) is not list \
            or len(dest["ToAddresses"]) != 1 or type(dest["ToAddresses"][0]) is not str:
        return None
    if type(content) is not dict or set(content) != {"Simple"} or type(content["Simple"]) is not dict \
            or set(content["Simple"]) != {"Subject", "Body"}:
        return None
    body = content["Simple"]["Body"]
    if type(body) is not dict or set(body) != {"Text"}:
        return None
    subject, text = _text(content["Simple"]["Subject"]), _text(body["Text"])
    if subject is None or text is None or type(doc["FromEmailAddress"]) is not str:
        return None
    return dest["ToAddresses"][0], doc["FromEmailAddress"], subject, text


class Fake:
    def __init__(self, listener, ledger, config):
        self.listener, self.ledger = listener, ledger
        self.sender = config["sender"]
        self.fates = config.get("fates", {})
        token = base64.b64encode(f"{config['account']}:{config['secret']}".encode("ascii")).decode("ascii")
        self._expected = f"{SCHEME} {token}".encode("ascii")

    def serve(self):
        while True:
            conn, _ = self.listener.accept()
            self.ledger.connection()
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
        credential_ok = hmac.compare_digest(headers.get("authorization", "").encode("latin-1"), self._expected)
        shape = _shape(raw)
        to, sender, subject, text = shape if shape is not None else (None,) * 4
        seq = self.ledger.received(method=method, path=path, to=to, sender=sender, subject=subject, body=text,
                                   credential_ok=credential_ok)

        def refuse(status, error_type, message):
            self.ledger.decided(seq, "refused", status)
            conn.sendall(_reply(status, {"message": message}, error_type))
            self.ledger.answered(seq)

        if not headers.get("host"):
            return refuse(400, "BadRequestException", "Bad Request")
        if method != "POST":
            return refuse(405, "MethodNotAllowedException", "Method not allowed")
        if not credential_ok:
            return refuse(403, "UnrecognizedClientException", "The security token included in the request is "
                                                              "invalid.")
        if path != PATH:
            return refuse(404, "NotFoundException", "Not found")
        if headers.get("content-type", "").partition(";")[0].strip().lower() != "application/json":
            return refuse(400, "BadRequestException", "The request's content type is not JSON")
        if shape is None:
            return refuse(400, "BadRequestException", "The request is not a well-formed SendEmail request")
        if not ADDRESS.match(to):
            return refuse(400, "BadRequestException", f"Illegal address: {to}")
        if sender != self.sender:
            return refuse(400, "MailFromDomainNotVerifiedException",
                          f"Email address is not verified: {sender}")
        if not subject or not text:
            return refuse(400, "BadRequestException", "A subject and a body are required")
        self._fate(conn, seq, self.fates.get(to, "accept"), to)

    def _fate(self, conn, seq, fate, to):
        ledger = self.ledger
        if fate == "accept":
            message_id = f"0100{uuid.uuid4().hex[:12]}-{uuid.uuid4()}-000000"
            ledger.decided(seq, "accepted", 200, message_id)
            conn.sendall(_reply(200, {"MessageId": message_id}))
            ledger.answered(seq)
        elif fate == "refuse":
            ledger.decided(seq, "refused", 400)
            conn.sendall(_reply(400, {"message": f"Email address rejected: {to}"}, "MessageRejected"))
            ledger.answered(seq)
        elif fate == "server_error":
            ledger.decided(seq, "accepted", 500)
            conn.sendall(_reply(500, {"message": "Internal Failure"}, "InternalFailure"))
            ledger.answered(seq)
        elif fate == "throttle":
            ledger.decided(seq, "throttled", 429)
            conn.sendall(_reply(429, {"message": "Maximum sending rate exceeded."}, "TooManyRequestsException"))
            ledger.answered(seq)
        elif fate == "redirect":
            ledger.decided(seq, "redirected", 307)
            conn.sendall(_reply(307, {"message": "Temporary redirect"}, "TemporaryRedirect"))
            ledger.answered(seq)
        elif fate == "id_is_the_address":
            ledger.decided(seq, "accepted", 200)
            conn.sendall(_reply(200, {"MessageId": to}))
            ledger.answered(seq)
        elif fate == "stall":
            ledger.decided(seq, "stalled", None)
            _hold(conn, 120.0)
        elif fate == "die":
            os._exit(3)  # received and recorded, never decided, never answered
        else:
            raise SystemExit("unknown fate")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="email_provider_fake")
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


class FakeEmailProvider:
    """Start the fake as its own process on a loopback listener this harness reserves; read its ledger; kill it."""

    def __init__(self, *, account, secret, sender, fates=None):
        self._dir = tempfile.TemporaryDirectory(prefix="email-provider-fake-")
        here = Path(self._dir.name)
        self.ledger_path = here / "ledger.sqlite"
        config_path = here / "config.json"
        fd = os.open(config_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump({"account": account, "secret": secret, "sender": sender, "fates": fates or {}}, f)
        listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        listener.bind(("127.0.0.1", 0))
        listener.listen(64)
        self.port = listener.getsockname()[1]
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "PYTHONDONTWRITEBYTECODE": "1",
               "PYTHONUNBUFFERED": "1"}
        try:
            self.process = subprocess.Popen(
                [sys.executable, "-m", "packages.spine.tests.email_provider_fake", "--fd", str(listener.fileno()),
                 "--ledger", str(self.ledger_path), "--config", str(config_path)],
                cwd=REPO, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                pass_fds=(listener.fileno(),))
        finally:
            listener.close()  # the child holds the only copy now
        ready, _, _ = select.select([self.process.stdout], [], [], 15)
        line = self.process.stdout.readline() if ready else b""
        if line.strip() != b"ready":
            self.stop()
            raise RuntimeError("the email provider fake did not become ready")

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

    def _read(self, sql):
        db = sqlite3.connect(f"file:{self.ledger_path}?mode=ro", uri=True)
        try:
            db.row_factory = sqlite3.Row
            return [dict(r) for r in db.execute(sql)]
        finally:
            db.close()

    def rows(self) -> list[dict]:
        return self._read("SELECT * FROM received ORDER BY seq")

    def connections(self) -> int:
        return len(self._read("SELECT seq FROM connections"))

    def every_cell(self) -> str:
        """Every cell of the received table, as one text, for a search of what must never be in it."""
        return "\n".join(" ".join(str(v) for v in row.values()) for row in self.rows())


if __name__ == "__main__":
    main()
