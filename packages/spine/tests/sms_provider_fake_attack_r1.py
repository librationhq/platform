"""The candidate's provider fake with the attack's fates added (#502 slice 1, attack round one on #847).

Test support, never product. It is the candidate's own `sms_provider_fake.Fake`, extended by subclassing and run as
its OWN process exactly as the candidate's harness runs it (the listener handed over by file descriptor, the parent's
copy closed at once, the same SQLite ledger committed before each decision and each decision before each answer).
The candidate's file is not edited: everything it checks before a fate (method, account path, credential, the three
parameters, a dialable `To`, the owned sender, the body cap) still runs first.

The fates this file adds:

- `wide_header`: the provider ACCEPTS (the ledger holds the decision and the id before a byte is answered), then
  answers one 201 that is complete by its Content-Length framing and carries that id, whose head holds one
  well-formed header line `X-Pad: a<spaces>b`. Spaces inside a field value are legal HTTP; the whole answer stays
  under the adapter's 64 KiB reply cap. `width` sets the number of spaces.

Run: `python -m packages.spine.tests.sms_provider_fake_attack_r1 --fd N --ledger PATH --config PATH`.
Fictional data only: numbers `+1 NPA 555 01xx`, a placeholder credential.
"""
from __future__ import annotations

import argparse
import json
import os
import select
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

from packages.spine.tests import sms_provider_fake as base

MODULE = "packages.spine.tests.sms_provider_fake_attack_r1"


class AttackFake(base.Fake):
    def _fate(self, conn, seq, fate, to, sender, text):
        if fate["fate"] != "wide_header":
            return super()._fate(conn, seq, fate, to, sender, text)
        sid = base._new_sid()
        self.ledger.decided(seq, "accepted", 201, sid)
        body = json.dumps(base._accepted_body(sid, to, sender, text)).encode()
        width = int(fate.get("width", 64000))
        head = base._head(201, [("Content-Type", "application/json"),
                                ("X-Pad", "a" + " " * width + "b"),
                                ("Content-Length", str(len(body))),
                                ("Connection", "close")])
        conn.sendall(head + body)
        self.ledger.answered(seq)
        return None


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sms_provider_fake_attack_r1")
    ap.add_argument("--fd", type=int, required=True)
    ap.add_argument("--ledger", required=True)
    ap.add_argument("--config", required=True)
    args = ap.parse_args(argv)
    with open(args.config, encoding="utf-8") as f:
        config = json.load(f)
    listener = socket.socket(fileno=args.fd)
    ledger = base.Ledger(args.ledger)
    print("ready", flush=True)
    AttackFake(listener, ledger, config).serve()


class AttackFakeProvider(base.FakeProvider):
    """The candidate's harness, starting THIS module. Its `__init__` mirrors `base.FakeProvider.__init__` line for
    line except the module it starts; `stop`, `rows`, `every_cell`, `connections` and `wait_dead` are inherited."""

    def __init__(self, *, account, secret, sender, fates=None, default=None,
                 never_read=False):
        self._dir = tempfile.TemporaryDirectory(prefix="sms-provider-fake-attack-")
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
                [sys.executable, "-m", MODULE,
                 "--fd", str(listener.fileno()), "--ledger",
                 str(self.ledger_path), "--config", str(config_path)],
                cwd=base.REPO, env=env, stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                pass_fds=(listener.fileno(),))
        finally:
            listener.close()
        ready, _, _ = select.select([self.process.stdout], [], [], 15)
        line = self.process.stdout.readline() if ready else b""
        if line.strip() != b"ready":
            self.stop()
            raise RuntimeError("the attack's provider fake did not become ready")


if __name__ == "__main__":
    main()
