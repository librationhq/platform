"""Finite fictional receiver fixture, independently durable and independently read.

No observer evaluator imported. Same ID and exact payload reuse one receipt;
receipt is returned only after the receiver's own SQLite commit completes.

The socket's path appears only once the receiver listens, so a test that waits
for the path never meets a refused connection. A connected client has the
receiver's whole budget to send its line: the page road connects, commits its
intent row in the database and only then writes, and how long that takes is not
this fixture's to judge. A client that goes away ends its read at once.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import socket
import sqlite3
import time
from uuid import uuid4

from packages.spine.operations.alert_port import BOUNDARY, canonical, read_line


#: Seconds. Each only ends a hang; no test asserts either.
HANG = 30
DRAIN_HANG = 10  # below ProcessFixture.close_children's 15 s for a child to end


def _hold(gate):
    """A send in flight for as long as the test wants: say that the page was
    read (`<gate>.read`), then answer once the test writes `<gate>.release`."""
    Path(f'{gate}.read').touch()
    end = time.monotonic() + HANG
    while not Path(f'{gate}.release').exists() and time.monotonic() < end:
        time.sleep(0.02)


def accept(conn, message, receiver_id, refuse_first):
    required = ('message_id', 'episode_id', 'kind', 'boundary')
    if (not isinstance(message, dict) or any(k not in message for k in required)
            or message['kind'] not in ('opening', 'recovery', 'page') or message['boundary'] != BOUNDARY):
        return dict(outcome='refused', reason='invalid_message')
    body = canonical(message)
    conn.execute('BEGIN IMMEDIATE')
    try:
        conn.execute('INSERT INTO requests(message_id,payload) VALUES (?,?)', (message['message_id'], body))
        existing = conn.execute('SELECT payload,receipt FROM messages WHERE message_id=?', (message['message_id'],)).fetchone()
        count = conn.execute('SELECT COUNT(*) FROM requests WHERE message_id=?', (message['message_id'],)).fetchone()[0]
        if existing:
            result = (dict(outcome='accepted', receipt=json.loads(existing[1])) if existing[0] == body else
                      dict(outcome='refused', reason='payload_mismatch'))
        elif count <= refuse_first:
            result = dict(outcome='refused', reason='temporary_refusal')
        else:
            receipt = dict(receipt_id=str(uuid4()), boundary=BOUNDARY, receiver_id=receiver_id,
                           message_id=message['message_id'], episode_id=message['episode_id'],
                           payload_sha256=hashlib.sha256(body.encode()).hexdigest())
            conn.execute('INSERT INTO messages VALUES (?,?,?)', (message['message_id'], body, canonical(receipt)))
            result = dict(outcome='accepted', receipt=receipt)
        conn.execute('COMMIT')
        return result
    except BaseException:
        if conn.in_transaction:
            conn.execute('ROLLBACK')
        raise


def _serve_client(client, conn, args, read_deadline):
    with client:
        try:
            message = read_line(client, read_deadline)
            if args.page_gate and isinstance(message, dict) and message.get('kind') == 'page':
                _hold(args.page_gate)  # for the resume race
            response = accept(conn, message, args.receiver_id, args.refuse_first)
            client.settimeout(HANG)
            client.sendall((canonical(response) + '\n').encode())
        except (OSError, ValueError, TimeoutError):
            pass  # journal remains independently readable


def serve(args):
    path = Path(args.socket)
    # Register closure before acquiring each owned resource; never replace a
    # socket supplied by somebody else. This fixture owns only a fresh path.
    if path.exists() or Path(args.state).exists():
        raise ValueError('fixture_requires_fresh_state')
    conn = None
    sock = None
    bound = None
    stop = False

    def _stop(*_args):
        nonlocal stop
        stop = True

    prev_int = signal.signal(signal.SIGINT, _stop)
    prev_term = signal.signal(signal.SIGTERM, _stop)
    prev_blocked = set()
    if hasattr(signal, 'pthread_sigmask'):
        prev_blocked = (
            signal.pthread_sigmask(signal.SIG_UNBLOCK, {signal.SIGINT, signal.SIGTERM})
            & {signal.SIGINT, signal.SIGTERM}
        )
    try:
        conn = sqlite3.connect(args.state, isolation_level=None)
        conn.execute('PRAGMA synchronous=FULL')
        conn.execute('CREATE TABLE messages(message_id TEXT PRIMARY KEY,payload TEXT,receipt TEXT)')
        conn.execute('CREATE TABLE requests(sequence INTEGER PRIMARY KEY,message_id TEXT,payload TEXT)')
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        fresh = path.with_name(path.name + '.new')
        sock.bind(str(fresh))
        bound = fresh
        sock.listen(4)
        os.rename(fresh, path)
        bound = path
        deadline = time.monotonic() + args.budget
        parent = os.getppid()  # a test process that is gone leaves nobody to stop this one
        while not stop and time.monotonic() < deadline and os.getppid() == parent:
            if args.finish_file is not None and args.finish_file.exists():
                break
            sock.settimeout(min(0.2, max(0.001, deadline - time.monotonic())))
            try:
                client, _ = sock.accept()
            except (TimeoutError, InterruptedError):
                continue
            _serve_client(client, conn, args, deadline)
        # Drain any connections already queued in the listening socket before exit.
        sock.setblocking(False)
        while True:
            try:
                client, _ = sock.accept()
            except InterruptedError:
                continue
            except BlockingIOError:
                break
            _serve_client(client, conn, args, time.monotonic() + DRAIN_HANG)
    finally:
        try:
            if sock:
                sock.close()
            if bound:
                bound.unlink(missing_ok=True)
            if conn:
                conn.close()
        finally:
            if prev_blocked:
                signal.pthread_sigmask(signal.SIG_BLOCK, prev_blocked)
            signal.signal(signal.SIGINT, prev_int)
            signal.signal(signal.SIGTERM, prev_term)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=('serve', 'export'))
    parser.add_argument('--state', required=True)
    parser.add_argument('--socket')
    parser.add_argument('--receiver-id')
    parser.add_argument('--budget', type=float)
    parser.add_argument('--finish-file', type=Path)
    parser.add_argument('--refuse-first', type=int, default=0)
    parser.add_argument('--page-gate')
    args = parser.parse_args()
    if args.command == 'serve':
        if args.budget is None or not 0 < args.budget <= 3600 or not args.socket or not args.receiver_id:
            parser.error('finite fixture configuration required')
        serve(args)
    else:
        conn = sqlite3.connect(Path(args.state).resolve().as_uri() + '?mode=ro', uri=True)
        try:
            messages = [dict(message_id=m, payload=json.loads(p), receipt=json.loads(r)) for m, p, r in
                        conn.execute('SELECT message_id,payload,receipt FROM messages ORDER BY rowid')]
            print(canonical(dict(boundary=BOUNDARY, messages=messages)))
        finally:
            conn.close()


if __name__ == '__main__':
    main()
