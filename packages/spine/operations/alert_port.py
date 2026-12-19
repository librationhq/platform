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
_MAX_CANONICAL_NODES = 100_000
_MAX_INT_DIGITS = 4300
_MAX_INT_ABS = 10**_MAX_INT_DIGITS - 1
_MAX_INT_BITS = _MAX_INT_ABS.bit_length()
_MAX_TIMEOUT_SECONDS = 86_400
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


def _is_valid_timeout(value):
    t = type(value)
    if t is int:
        return 0 < value <= _MAX_TIMEOUT_SECONDS
    if t is float:
        return math.isfinite(value) and 0.0 < value <= _MAX_TIMEOUT_SECONDS
    return False


def _check_canonical_str(value):
    if type(value) is not str:
        raise ValueError('invalid_json_value')
    if _LONE_SURROGATE_RE.search(value) is not None:
        raise ValueError('invalid_json_surrogate')
    return value


def _check_canonical_int(value):
    bits = value.bit_length()
    if bits > _MAX_INT_BITS or (bits == _MAX_INT_BITS and abs(value) > _MAX_INT_ABS):
        raise ValueError('json_integer_too_large')
    return value


def _materialize_canonical(value):
    """Copy `value` into a fresh tree of exact JSON built-ins (`None`, `bool`,
    `int`, finite `float`, `str`, `list`, `dict`), rejecting subclasses,
    non-str keys, lone UTF-16 surrogates, non-finite floats, oversized ints,
    cycles, depth > `MAX_JSON_DEPTH`, and exponential shared-DAG fan-out."""
    val_type = type(value)
    if value is None or val_type is bool:
        return value
    if val_type is int:
        return _check_canonical_int(value)
    if val_type is float:
        if not math.isfinite(value):
            raise ValueError('non_finite_json_number')
        return value
    if val_type is str:
        return _check_canonical_str(value)
    if val_type is dict:
        root = {}
        nodes = 1 + len(value)
        if nodes > _MAX_CANONICAL_NODES:
            raise ValueError('json_value_too_large')
        active = {id(value)}
        stack = [(id(value), iter(value.items()), root, 1)]
    elif val_type is list:
        root = []
        nodes = 1 + len(value)
        if nodes > _MAX_CANONICAL_NODES:
            raise ValueError('json_value_too_large')
        active = {id(value)}
        stack = [(id(value), iter(value), root, 1)]
    else:
        raise ValueError('invalid_json_value')

    while stack:
        src_id, it, target, depth = stack[-1]
        try:
            entry = next(it)
        except StopIteration:
            stack.pop()
            active.remove(src_id)
            continue

        if type(target) is dict:
            key, item = entry
            if type(key) is not str:
                raise ValueError('invalid_json_key')
            if _LONE_SURROGATE_RE.search(key) is not None:
                raise ValueError('invalid_json_surrogate')
        else:
            key = None
            item = entry

        item_type = type(item)
        if item is None or item_type is bool:
            clean = item
        elif item_type is int:
            clean = _check_canonical_int(item)
        elif item_type is float:
            if not math.isfinite(item):
                raise ValueError('non_finite_json_number')
            clean = item
        elif item_type is str:
            clean = _check_canonical_str(item)
        elif item_type is dict:
            child_id = id(item)
            if child_id in active:
                raise ValueError('cyclic_json_value')
            next_depth = depth + 1
            if next_depth > MAX_JSON_DEPTH:
                raise ValueError('json_nesting_too_deep')
            clean = {}
            if type(target) is dict:
                target[key] = clean
            else:
                target.append(clean)
            child_len = len(item)
            if child_len:
                nodes += child_len
                if nodes > _MAX_CANONICAL_NODES:
                    raise ValueError('json_value_too_large')
                active.add(child_id)
                stack.append((child_id, iter(item.items()), clean, next_depth))
            continue
        elif item_type is list:
            child_id = id(item)
            if child_id in active:
                raise ValueError('cyclic_json_value')
            next_depth = depth + 1
            if next_depth > MAX_JSON_DEPTH:
                raise ValueError('json_nesting_too_deep')
            clean = []
            if type(target) is dict:
                target[key] = clean
            else:
                target.append(clean)
            child_len = len(item)
            if child_len:
                nodes += child_len
                if nodes > _MAX_CANONICAL_NODES:
                    raise ValueError('json_value_too_large')
                active.add(child_id)
                stack.append((child_id, iter(item), clean, next_depth))
            continue
        else:
            raise ValueError('invalid_json_value')

        if type(target) is dict:
            target[key] = clean
        else:
            target.append(clean)

    return root


def loads_strict_json(raw):
    """Decode one RFC 8259 JSON value, refusing duplicate keys, non-finite
    numbers, lone UTF-16 surrogates, invalid UTF-8, and deep nesting."""
    raw_type = type(raw)
    if raw_type is bytes or raw_type is bytearray:
        text = raw.decode('utf-8')
    elif raw_type is str:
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
    clean = _materialize_canonical(value)
    return json.dumps(clean, sort_keys=True, separators=(',', ':'), allow_nan=False)


def payload_digest(payload):
    return hashlib.sha256(canonical(payload).encode('utf-8')).hexdigest()


@dataclass(frozen=True)
class Outcome:
    kind: str
    reason: str
    receipt: dict | None = None


def validate_receipt(reply, message, receiver_id, *, _payload_sha256=None):
    """Transport success without all boundary identities is unknown."""
    if type(reply) is not dict or any(type(k) is not str for k in reply):
        return Outcome('unknown', 'invalid_receipt')
    if (type(receiver_id) is not str
            or _LONE_SURROGATE_RE.search(receiver_id) is not None
            or type(message) is not dict):
        return Outcome('unknown', 'invalid_receipt')
    msg_id = message.get('message_id')
    ep_id = message.get('episode_id')
    msg_kind = message.get('kind')
    is_page = type(msg_kind) is str and msg_kind == 'page'
    if type(msg_id) is not str:
        return Outcome('unknown', 'invalid_receipt')
    if type(ep_id) is not str and not (ep_id is None and is_page):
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
    if (outcome != 'accepted'
            or set(reply) != {'outcome', 'receipt'}
            or type(receipt) is not dict
            or any(type(k) is not str for k in receipt)):
        return Outcome('unknown', 'invalid_receipt')
    if _payload_sha256 is None:
        try:
            digest = payload_digest(message)
        except (ValueError, TypeError, OverflowError, RecursionError):
            return Outcome('unknown', 'invalid_receipt')
    elif type(_payload_sha256) is str:
        digest = _payload_sha256
    else:
        return Outcome('unknown', 'invalid_receipt')
    expected = dict(
        boundary=BOUNDARY,
        receiver_id=receiver_id,
        message_id=msg_id,
        episode_id=ep_id,
        payload_sha256=digest,
    )
    for k, v in expected.items():
        actual = receipt.get(k)
        if k == 'episode_id' and v is None and is_page:
            if actual is not None:
                return Outcome('unknown', 'receipt_identity_mismatch')
        elif type(actual) is not str or actual != v:
            return Outcome('unknown', 'receipt_identity_mismatch')
    if set(receipt) != RECEIPT_KEYS:
        return Outcome('unknown', 'invalid_receipt')
    receipt_id = receipt.get('receipt_id')
    if type(receipt_id) is not str or not _is_valid_receipt_id(receipt_id):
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
        if (type(path) is not str or not path or '\x00' in path
                or _LONE_SURROGATE_RE.search(path) is not None):
            raise ValueError('invalid_socket_path')
        if (type(receiver_id) is not str or not receiver_id
                or _LONE_SURROGATE_RE.search(receiver_id) is not None):
            raise ValueError('invalid_receiver_id')
        if not _is_valid_timeout(timeout):
            raise ValueError('invalid_timeout')
        self.path, self.receiver_id, self.timeout = path, receiver_id, timeout

    def open(self):
        """Connect to the local Unix socket, writing nothing. Raises OSError or
        ValueError on invalid port settings or connection failure."""
        path = self.path
        receiver_id = self.receiver_id
        timeout = self.timeout
        if (type(path) is not str or not path or '\x00' in path
                or _LONE_SURROGATE_RE.search(path) is not None):
            raise ValueError('invalid_socket_path')
        if (type(receiver_id) is not str or not receiver_id
                or _LONE_SURROGATE_RE.search(receiver_id) is not None):
            raise ValueError('invalid_receiver_id')
        if not _is_valid_timeout(timeout):
            raise ValueError('invalid_timeout')
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            sock.settimeout(float(timeout))
            sock.connect(path)
            return sock
        except BaseException:
            sock.close()
            raise

    def submit(self, message, *, sock=None):
        try:
            path = self.path
            receiver_id = self.receiver_id
            timeout = self.timeout
            if (type(path) is not str or not path or '\x00' in path
                    or _LONE_SURROGATE_RE.search(path) is not None
                    or type(receiver_id) is not str or not receiver_id
                    or _LONE_SURROGATE_RE.search(receiver_id) is not None
                    or not _is_valid_timeout(timeout)):
                return Outcome('unknown', 'local_boundary_unavailable_or_invalid')
            if type(message) is not dict:
                return Outcome('unknown', 'local_boundary_unavailable_or_invalid')
            msg_id = message.get('message_id')
            ep_id = message.get('episode_id')
            msg_kind = message.get('kind')
            is_page = type(msg_kind) is str and msg_kind == 'page'
            if type(msg_id) is not str:
                return Outcome('unknown', 'local_boundary_unavailable_or_invalid')
            if type(ep_id) is not str and not (ep_id is None and is_page):
                return Outcome('unknown', 'local_boundary_unavailable_or_invalid')
            wire_text = canonical(message)
            wire_bytes = wire_text.encode('utf-8')
            if len(wire_bytes) + 1 > MAX_BYTES:
                return Outcome('unknown', 'local_boundary_unavailable_or_invalid')
            digest = hashlib.sha256(wire_bytes).hexdigest()
            deadline = time.monotonic() + float(timeout)
            if sock is None:
                sock = self.open()
            with sock:
                sock_ref = sock
                sock = None
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError
                sock_ref.settimeout(remaining)
                sock_ref.sendall(wire_bytes + b'\n')
                reply = read_line(sock_ref, deadline)
            summary = {'message_id': msg_id, 'episode_id': ep_id}
            if is_page:
                summary['kind'] = 'page'
            return validate_receipt(
                reply,
                summary,
                receiver_id,
                _payload_sha256=digest,
            )
        except (OSError, ValueError, TypeError, KeyError, TimeoutError, OverflowError, RecursionError):
            return Outcome('unknown', 'local_boundary_unavailable_or_invalid')
        finally:
            if sock is not None:
                sock.close()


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
        if type(client_ref) is not str:
            raise SendNotAttempted('local_boundary_not_built')
        message = self._message(endpoint=endpoint, body=body, client_ref=client_ref)
        try:
            wire_bytes = canonical(message).encode('utf-8')
        except (TypeError, ValueError, OverflowError, RecursionError):
            raise SendNotAttempted('local_boundary_not_built') from None
        if len(wire_bytes) + 1 > MAX_BYTES:
            raise SendNotAttempted('local_boundary_not_built')
        try:
            sock = self.port.open()
        except (OSError, ValueError):
            raise SendNotAttempted('local_boundary_unreachable') from None
        return _OpenFictionalSmsSend(self.port, sock, message)

    def send(self, *, endpoint, body, client_ref):
        open_conn = self.open_send(endpoint=endpoint, body=body, client_ref=client_ref)
        try:
            return open_conn.send()
        finally:
            open_conn.close()
