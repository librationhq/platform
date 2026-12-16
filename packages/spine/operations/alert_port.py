"""Typed fictional Unix-socket acceptance only; no real provider is present."""
from dataclasses import dataclass
import hashlib
import json
import math
import re
import socket
import time
import unicodedata

from packages.spine.reasons import is_visible_single_line

BOUNDARY = 'fictional_local_unix_v1'
MAX_BYTES = 65536
MAX_JSON_DEPTH = 64
MAX_RECEIPT_ID_LENGTH = 256
RECEIPT_KEYS = frozenset({
    'boundary',
    'receiver_id',
    'message_id',
    'episode_id',
    'payload_sha256',
    'receipt_id',
})
_REFUSED_REASONS = frozenset({'temporary_refusal', 'payload_mismatch', 'invalid_message'})
_LONE_SURROGATE_RE = re.compile(r'[\ud800-\udfff]')
_FORBIDDEN_RECEIPT_CATEGORIES = frozenset({'Cf', 'Cc', 'Cs', 'Zl', 'Zp', 'Cn', 'Co'})
_INVISIBLE_RECEIPT_CHARS = frozenset({
    '\U00013441', '\U00013442',  # Egyptian Hieroglyph full/half blanks
    '\U00016fe4', '\U0001bc9d', '\U0001d159',  # Khitan/Duployan/Musical blanks
    '\u034f', '\u115f', '\u1160', '\u3164', '\uffa0',
    '\u17b4', '\u17b5', '\u180b', '\u180c', '\u180d', '\u180e', '\u180f', '\u2800',
    *(chr(cp) for cp in range(0xFE00, 0xFE10)),
    *(chr(cp) for cp in range(0xE0100, 0xE01F0)),
})


def _is_valid_receipt_id(receipt_id):
    if (not is_visible_single_line(receipt_id)
            or receipt_id[0].isspace()
            or receipt_id[-1].isspace()
            or len(receipt_id) > MAX_RECEIPT_ID_LENGTH):
        return False
    for ch in receipt_id:
        if (not ch.isprintable()
                or ch in _INVISIBLE_RECEIPT_CHARS
                or unicodedata.category(ch) in _FORBIDDEN_RECEIPT_CATEGORIES):
            return False
    return True


def _reject_duplicate_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError('duplicate_json_key')
        obj[key] = value
    return obj


def _reject_non_finite_constant(_token):
    raise ValueError('non_finite_json_constant')


def _parse_finite_float(token):
    value = float(token)
    if not math.isfinite(value):
        raise ValueError('non_finite_json_number')
    return value


def _check_json_depth(text, max_depth=MAX_JSON_DEPTH):
    depth = 0
    in_string = False
    escaped = False
    for ch in text:
        if in_string:
            if escaped:
                escaped = False
            elif ch == '\\':
                escaped = True
            elif ch == '"':
                in_string = False
        elif ch == '"':
            in_string = True
        elif ch == '{' or ch == '[':
            depth += 1
            if depth > max_depth:
                raise ValueError('json_nesting_too_deep')
        elif ch == '}' or ch == ']':
            if depth > 0:
                depth -= 1


def _reject_lone_surrogates(value):
    stack = [value]
    while stack:
        item = stack.pop()
        if type(item) is str:
            if _LONE_SURROGATE_RE.search(item) is not None:
                raise ValueError('invalid_json_surrogate')
        elif type(item) is dict:
            for key, inner in item.items():
                if type(key) is str and _LONE_SURROGATE_RE.search(key) is not None:
                    raise ValueError('invalid_json_surrogate')
                stack.append(inner)
        elif type(item) is list:
            stack.extend(item)


def loads_strict_json(raw):
    """Decode one RFC 8259 JSON value, refusing duplicate keys, non-finite
    numbers, lone UTF-16 surrogates, invalid UTF-8, and deep nesting."""
    if isinstance(raw, (bytes, bytearray)):
        text = bytes(raw).decode('utf-8')
    elif type(raw) is str:
        if _LONE_SURROGATE_RE.search(raw) is not None:
            raise ValueError('invalid_json_surrogate')
        text = raw
    else:
        raise ValueError('invalid_json_input')
    _check_json_depth(text)
    try:
        parsed = json.loads(
            text,
            object_pairs_hook=_reject_duplicate_keys,
            parse_constant=_reject_non_finite_constant,
            parse_float=_parse_finite_float,
        )
    except RecursionError:
        raise ValueError('json_nesting_too_deep') from None
    _reject_lone_surrogates(parsed)
    return parsed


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
    if type(reply) is not dict:
        return Outcome('unknown', 'invalid_receipt')
    outcome = reply.get('outcome')
    if type(outcome) is not str:
        return Outcome('unknown', 'invalid_receipt')
    if outcome == 'refused':
        reason = reply.get('reason')
        if set(reply) == {'outcome', 'reason'} and type(reason) is str and reason in _REFUSED_REASONS:
            return Outcome('refused', reason)
        return Outcome('unknown', 'invalid_receipt')
    receipt = reply.get('receipt')
    if outcome != 'accepted' or set(reply) != {'outcome', 'receipt'} or type(receipt) is not dict:
        return Outcome('unknown', 'invalid_receipt')
    expected = dict(boundary=BOUNDARY, receiver_id=receiver_id,
                    message_id=message['message_id'], episode_id=message['episode_id'],
                    payload_sha256=payload_digest(message))
    for k, v in expected.items():
        actual = receipt.get(k)
        if k == 'episode_id' and v is None and message.get('kind') == 'page':
            if actual is not None:
                return Outcome('unknown', 'receipt_identity_mismatch')
        elif type(actual) is not str or actual != v:
            return Outcome('unknown', 'receipt_identity_mismatch')
    if set(receipt) != RECEIPT_KEYS:
        return Outcome('unknown', 'invalid_receipt')
    receipt_id = receipt.get('receipt_id')
    if not _is_valid_receipt_id(receipt_id):
        return Outcome('unknown', 'invalid_receipt')
    closed = dict(
        boundary=expected['boundary'],
        receiver_id=expected['receiver_id'],
        message_id=expected['message_id'],
        episode_id=expected['episode_id'],
        payload_sha256=expected['payload_sha256'],
        receipt_id=receipt_id,
    )
    return Outcome('accepted', 'accepted_at_fictional_boundary', closed)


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
            return loads_strict_json(line)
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
        except (OSError, ValueError, TimeoutError, RecursionError):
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
