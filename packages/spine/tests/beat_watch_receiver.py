"""Finite fictional receiver fixture, independently kept and independently read.

No observer evaluator imported. Same ID and exact payload reuse one receipt;
receipt is returned only after the receiver's own SQLite commit completes.
"""
import argparse
import hashlib
import json
from pathlib import Path
import signal
import socket
import sqlite3
import time
from uuid import uuid4

from packages.spine.operations.alert_port import BOUNDARY, canonical, read_line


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
            if args.page_delay and isinstance(message, dict) and message.get('kind') == 'page':
                time.sleep(args.page_delay)  # a send in flight, for the resume race
            response = accept(conn, message, args.receiver_id, args.refuse_first)
            client.settimeout(1)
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
    bound = False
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
        # OFF: a commit outlives the killed receiver without a forced write, and more no test needs. Forced writes put
        # the speed of the disk into every answer, and the observer waits 0.4 s for it.
        conn.execute('PRAGMA synchronous=OFF')
        conn.execute('CREATE TABLE messages(message_id TEXT PRIMARY KEY,payload TEXT,receipt TEXT)')
        conn.execute('CREATE TABLE requests(sequence INTEGER PRIMARY KEY,message_id TEXT,payload TEXT)')
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        sock.bind(str(path))
        bound = True
        sock.listen(4)
        deadline = time.monotonic() + args.budget
        while not stop and time.monotonic() < deadline:
            if args.finish_file is not None and args.finish_file.exists():
                break
            sock.settimeout(min(0.2, max(0.001, deadline - time.monotonic())))
            try:
                client, _ = sock.accept()
            except (TimeoutError, InterruptedError):
                continue
            _serve_client(client, conn, args, min(deadline, time.monotonic() + 1))
        # Drain any connections already queued in the listening socket before exit.
        sock.setblocking(False)
        while True:
            try:
                client, _ = sock.accept()
            except InterruptedError:
                continue
            except BlockingIOError:
                break
            _serve_client(client, conn, args, time.monotonic() + 1)
    finally:
        try:
            if sock:
                sock.close()
            if bound:
                path.unlink(missing_ok=True)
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
    parser.add_argument('--page-delay', type=float, default=0)
    args = parser.parse_args()
    if args.command == 'serve':
        if args.budget is None or not 0 < args.budget <= 60 or not args.socket or not args.receiver_id:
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
