"""Typed fictional Unix-socket acceptance only; no real provider is present."""
from dataclasses import dataclass
import hashlib
import json
import socket
import time

BOUNDARY = 'fictional_local_unix_v1'
MAX_BYTES = 65536


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def payload_digest(payload):
    return hashlib.sha256(canonical(payload).encode()).hexdigest()


@dataclass(frozen=True)
class Outcome:
    kind: str
    reason: str
    receipt: dict | None = None


def validate_receipt(reply, message, receiver_id):
    """Transport success without all boundary identities is unknown."""
    if not isinstance(reply, dict):
        return Outcome('unknown', 'invalid_receipt')
    if reply.get('outcome') == 'refused' and reply.get('reason') in {
            'temporary_refusal', 'payload_mismatch', 'invalid_message'}:
        return Outcome('refused', reply['reason'])
    receipt = reply.get('receipt')
    if reply.get('outcome') != 'accepted' or not isinstance(receipt, dict):
        return Outcome('unknown', 'invalid_receipt')
    expected = dict(boundary=BOUNDARY, receiver_id=receiver_id,
                    message_id=message['message_id'], episode_id=message['episode_id'],
                    payload_sha256=payload_digest(message))
    if any(receipt.get(k) != v for k, v in expected.items()):
        return Outcome('unknown', 'receipt_identity_mismatch')
    if not isinstance(receipt.get('receipt_id'), str) or not receipt['receipt_id']:
        return Outcome('unknown', 'invalid_receipt')
    return Outcome('accepted', 'accepted_at_fictional_boundary', receipt)


def read_line(sock, deadline):
    data = bytearray()
    while len(data) <= MAX_BYTES:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError
        sock.settimeout(remaining)
        chunk = sock.recv(min(4096, MAX_BYTES + 1 - len(data)))
        if not chunk:
            raise ValueError('incomplete_frame')
        data.extend(chunk)
        if b'\n' in data:
            line, _, rest = data.partition(b'\n')
            if rest:
                raise ValueError('extra_frame')
            return json.loads(line)
    raise ValueError('frame_too_large')


class FictionalLocalPort:
    """Only AF_UNIX. Never consult proxies, URLs or ambient sender credentials."""
    def __init__(self, path, receiver_id, timeout):
        self.path, self.receiver_id, self.timeout = path, receiver_id, timeout

    def open(self):
        """Connect to the local Unix socket, writing nothing. Raises OSError on failure."""
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            sock.settimeout(self.timeout)
            sock.connect(self.path)
            return sock
        except BaseException:
            sock.close()
            raise

    def submit(self, message, *, sock=None):
        deadline = time.monotonic() + self.timeout
        try:
            if sock is None:
                sock = self.open()
            with sock:
                sock.settimeout(max(0.001, deadline - time.monotonic()))
                sock.sendall((canonical(message) + '\n').encode())
                reply = read_line(sock, deadline)
            return validate_receipt(reply, message, self.receiver_id)
        except (OSError, ValueError, TimeoutError):
            return Outcome('unknown', 'local_boundary_unavailable_or_invalid')


class _OpenFictionalSmsSend:
    """One open send over `FictionalLocalPort` with its Unix socket connected and nothing written."""
    def __init__(self, port, sock, message):
        self._port, self._sock, self._message = port, sock, message

    def send(self):
        # ponytail: local, so this typed port needs the seam's exceptions only when a page is sent.
        from packages.spine.notify.provider import SendAmbiguous, SendRefused
        sock = self._sock
        self._sock = None
        if sock is None:
            raise SendAmbiguous('local_boundary_unavailable_or_invalid')
        result = self._port.submit(self._message, sock=sock)
        if result.kind == 'accepted':
            return result.receipt['receipt_id']
        if result.kind == 'refused':
            raise SendRefused(result.reason)
        raise SendAmbiguous(result.reason)

    def close(self):
        if self._sock is not None:
            self._sock.close()
            self._sock = None


class FictionalSmsSeam:
    """The SMS seam's shape (`notify/sms.py`: a `wire` name, `open_send`, and
    `send(*, endpoint, body, client_ref)`) over the same fictional Unix
    socket. A fake by its declared name (ruling 71), never a provider's.
    `open_send` connects before `page_delivery._attempt` writes an intent row
    (#502 slice 2), raising `SendNotAttempted` when the socket cannot be
    reached so every owed page stays owed. The receiver records the exact
    frame; `accepted` returns its receipt id as the ref, `refused` raises
    SendRefused, `unknown` SendAmbiguous, so `page_delivery._attempt` settles
    each as it settles any seam."""
    wire = 'fake_local_receiver'

    def __init__(self, port):
        self.port = port

    def _message(self, *, endpoint, body, client_ref):
        return dict(boundary=BOUNDARY, kind='page', message_id=client_ref,
                    episode_id=None, endpoint=endpoint, body=body)

    def open_send(self, *, endpoint, body, client_ref):
        """Connect to the fictional Unix socket without writing bytes.
        Raises `SendNotAttempted` when unreachable or unserializable."""
        from packages.spine.notify.provider import SendNotAttempted
        message = self._message(endpoint=endpoint, body=body, client_ref=client_ref)
        try:
            canonical(message).encode()
        except (TypeError, ValueError):
            raise SendNotAttempted('local_boundary_not_built') from None
        try:
            sock = self.port.open()
        except OSError:
            raise SendNotAttempted('local_boundary_unreachable') from None
        return _OpenFictionalSmsSend(self.port, sock, message)

    def send(self, *, endpoint, body, client_ref):
        open_conn = self.open_send(endpoint=endpoint, body=body, client_ref=client_ref)
        try:
            return open_conn.send()
        finally:
            open_conn.close()
