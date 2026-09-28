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

    def submit(self, message):
        deadline = time.monotonic() + self.timeout
        try:
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
                sock.settimeout(self.timeout)
                sock.connect(self.path)
                sock.settimeout(max(0.001, deadline - time.monotonic()))
                sock.sendall((canonical(message) + '\n').encode())
                reply = read_line(sock, deadline)
            return validate_receipt(reply, message, self.receiver_id)
        except (OSError, ValueError, TimeoutError):
            return Outcome('unknown', 'local_boundary_unavailable_or_invalid')
