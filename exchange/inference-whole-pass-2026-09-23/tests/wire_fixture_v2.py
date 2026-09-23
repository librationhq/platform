"""Draft finite seven-stage peer: real sockets and frames, never model evidence.

Uses the qualified ordered peer's framing/cleanup base unchanged. This draft is
not selected for execution. One peer serves one actual captured pass.
"""
import copy
import json
import select
import socket
import struct
import time
import threading
from uuid import UUID

from inference_ordered_wire import (_Server, _exact, _close, _cstring, _bind, _uuid_bytes,
    DB_PORT, RELAY_PORT, MAX_FRAME, MAX_BYTES, LIFETIME, HTTP_PORTS)

STEPS = ('u1', 'u2', 'u3', 'u4', 'u6', 'u7', 'u8')


class WholePassRelay(_Server):
    """Whole-pass transport; one actual U1 final-observation ACK can be lost.

    Other stage and pass SQL travels unchanged. The intervention requires exact
    producer identities copied before SQL, actual terminal COMMIT, actual final
    observation Bind, and real COMMIT CommandComplete plus idle ReadyForQuery.
    No database result or exception is fabricated. The 256 accept limit is a
    fixed test-instrument limit, not a product policy or automatic expansion.
    """
    def __init__(self, *, drop_observation_ack=False):
        if type(drop_observation_ack) is not bool:
            raise ValueError('Explicit finite relay mode required.')
        self.drop_observation_ack = drop_observation_ack
        self.attempt_id = None
        self.observation_ids = None
        self.terminal_binding = None
        self.terminal_committed = False
        self.commits = []
        self.startups = []  # At most 256 connections, each with at most two negotiation facts.
        self.selected = None
        self.hit = threading.Event()
        self._intervened = False
        super().__init__(RELAY_PORT)

    def expect_attempt(self, attempt_id):
        with self.lock:
            if type(attempt_id) is not UUID or self.attempt_id is not None:
                raise AssertionError('Bind one actual U1 attempt before dispatch SQL.')
            self.attempt_id = attempt_id

    def expect_observation(self, value):
        ids = (value.tenant_id, value.settlement_id, value.run_id, value.observation_id)
        with self.lock:
            if (self.observation_ids is not None or value.attempt_id != self.attempt_id
                    or any(type(v) is not UUID for v in ids)):
                raise AssertionError('Bind one actual original final observation before SQL.')
            self.observation_ids = ids

    def _accept(self):
        while not self.stop.is_set():
            try:
                peer, _ = self.listener.accept()
            except socket.timeout:
                continue
            except OSError as exc:
                if not self.stop.is_set():
                    with self.lock:
                        self.errors.append(type(exc).__name__)
                return
            with self.lock:
                if self.stop.is_set():
                    _close(peer)
                    return
                self.accepts += 1
                if self.accepts > 256:
                    peer.close()
                    self.errors.append('whole_pass_accept_limit')
                    return
                self.sockets.add(peer)
                thread = threading.Thread(target=self._run, args=(peer,),
                    name='whole-pass-relay-peer', daemon=False)
                self.threads.append(thread)
            thread.start()

    def handle(self, peer):
        deadline = time.monotonic() + LIFETIME
        upstream = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        upstream.settimeout(3)
        with self.lock:
            if self.stop.is_set():
                _close(upstream)
                return
            self.sockets.add(upstream)
        phase, backend_pid, pending = None, None, b''
        statements, total, observed_ids = {}, 0, None
        try:
            upstream.connect(('127.0.0.1', DB_PORT))
            startup_record = {'negotiations': [], 'pg3': False}
            with self.lock:
                if len(self.startups) >= 256:
                    raise ValueError('Whole-pass startup record bound exceeded.')
                self.startups.append(startup_record)
            negotiated = set()
            # The ordinary pipeline connection may ask for SSL/GSS before PG3;
            # the strict attempt opener already disables both. Forward each real
            # request and only the real owned server's N response. This relay
            # neither invents a refusal nor terminates encrypted transport.
            for _ in range(3):
                head = _exact(peer, 4, deadline)
                length = struct.unpack('!I', head)[0]
                if not 8 <= length <= MAX_FRAME:
                    raise ValueError('Whole-pass startup frame bound exceeded.')
                startup = _exact(peer, length - 4, deadline)
                code = struct.unpack('!I', startup[:4])[0]
                total += length
                if total > MAX_BYTES:
                    raise ValueError('Whole-pass relay byte bound exceeded.')
                if code == 196608:
                    upstream.sendall(head + startup)
                    with self.lock:
                        startup_record['pg3'] = True
                    break
                if length != 8 or code not in (80877103, 80877104) or code in negotiated:
                    raise ValueError('Only distinct SSL/GSS requests before plaintext PG3 are admitted.')
                negotiated.add(code)
                upstream.sendall(head + startup)
                response = _exact(upstream, 1, deadline)
                total += 1
                with self.lock:
                    startup_record['negotiations'].append({'request_code': code,
                                                          'server_response_hex': response.hex()})
                if response != b'N':
                    raise ValueError('Owned server did not refuse the actual encryption negotiation.')
                peer.sendall(response)
            else:
                raise ValueError('Whole-pass startup negotiation bound exceeded.')
            while not self.stop.is_set():
                if time.monotonic() >= deadline:
                    raise TimeoutError('Whole-pass relay lifetime expired.')
                ready, _, _ = select.select([peer, upstream], [], [], .1)
                for source in ready:
                    target = upstream if source is peer else peer
                    kind = _exact(source, 1, deadline)
                    size_bytes = _exact(source, 4, deadline)
                    size = struct.unpack('!I', size_bytes)[0]
                    data = _exact(source, size - 4, deadline)
                    frame = kind + size_bytes + data
                    total += len(frame)
                    if total > MAX_BYTES:
                        raise ValueError('Whole-pass relay byte bound exceeded.')
                    if source is peer:
                        if kind == b'P':
                            name, offset = _cstring(data, 0)
                            query, _ = _cstring(data, offset)
                            statements[name] = query
                            if len(statements) > 64:
                                raise ValueError('Whole-pass statement bound exceeded.')
                        elif kind == b'B':
                            name, values = _bind(data)
                            query = statements.get(name, b'')
                            terminal = (b'spine.store_fictional_ordered_terminal(' in query
                                        or b'spine.store_fictional_diagnosed_terminal(' in query)
                            observation = b'spine.store_fictional_ordered_observation(' in query
                            if terminal or observation:
                                expected = 8 if observation else 15 if b'diagnosed_terminal(' in query else 14
                                if len(values) != expected:
                                    raise AssertionError('Actual whole-pass terminal/observation Bind shape differs.')
                                attempt = _uuid_bytes(values[1])
                                with self.lock:
                                    selected = attempt == self.attempt_id
                                if selected and terminal:
                                    binding = tuple(_uuid_bytes(values[n]) for n in range(8))
                                    with self.lock:
                                        if self.terminal_binding is not None and binding != self.terminal_binding:
                                            raise AssertionError('Selected terminal identities changed.')
                                        self.terminal_binding = binding
                                    phase, observed_ids = 'settlement', binding
                                elif selected:
                                    ids = tuple(_uuid_bytes(values[n]) for n in (0, 2, 3, 4))
                                    with self.lock:
                                        terminal_ids = self.terminal_binding
                                        if (ids != self.observation_ids or not self.terminal_committed
                                                or terminal_ids is None
                                                or ids[:3] != (terminal_ids[0], terminal_ids[2], terminal_ids[6])):
                                            raise AssertionError('Selected original observation correlation differs.')
                                    phase, observed_ids = 'observation', ids
                        target.sendall(frame)
                        if kind == b'X':
                            return
                        continue
                    if kind == b'K':
                        backend_pid = struct.unpack_from('!I', data)[0]
                    if kind == b'C' and data == b'COMMIT\0' and phase is not None:
                        pending = frame
                        continue
                    if pending:
                        if kind != b'Z' or data != b'I':
                            raise AssertionError('Actual COMMIT lacks idle ReadyForQuery.')
                        record = dict(phase=phase, attempt_id=str(self.attempt_id),
                            backend_pid=backend_pid, tag='COMMIT', ready='I', dropped=False,
                            ids=tuple(str(v) for v in observed_ids))
                        with self.lock:
                            self.commits.append(record)
                            if phase == 'settlement':
                                self.terminal_committed = True
                            drop = phase == 'observation' and self.drop_observation_ack and not self._intervened
                            if drop:
                                self._intervened = True
                                self.selected = record
                        if drop:
                            record['dropped'] = True
                            self.hit.set()
                            return
                        target.sendall(pending + frame)
                        pending, phase, observed_ids = b'', None, None
                    else:
                        target.sendall(frame)
        finally:
            _close(upstream)
            with self.lock:
                self.sockets.discard(upstream)


class WholePassPeer(_Server):
    def __init__(self, configs, answers, *, modes=None, held=(), on_request=None, usage=None):
        if set(configs) != set(STEPS) or set(answers) != set(STEPS):
            raise ValueError('Exactly seven called stages required.')
        self.configs = dict(configs)
        self.answers = copy.deepcopy(answers)
        self.models = {v['manifest'].requested_model_id: k for k, v in configs.items()}
        if len(self.models) != 7:
            raise ValueError('Distinct exact requested models identify concurrent stages.')
        self.modes = dict(modes or {})
        if not set(self.modes) <= set(STEPS) or any(v not in
                ('refusal', 'error_refusal', 'truncate', 'stall') for v in self.modes.values()):
            raise ValueError('Unknown declared fictional wire outcome.')
        if not set(held) <= set(STEPS):
            raise ValueError('Unknown held stage.')
        self.usage = dict(usage or {})
        if (not set(self.usage) <= set(STEPS) or any(type(v) is not tuple or len(v) != 2
                or any(type(n) is not int or not 0 <= n <= (1 << 63) - 1 for n in v)
                for v in self.usage.values())):
            raise ValueError('Exact per-field integral fictional usage required.')
        self.received = {s: threading.Event() for s in STEPS}
        self.releases = {s: threading.Event() for s in STEPS}
        for s in set(STEPS) - set(held):
            self.releases[s].set()
        self.on_request = on_request
        self.requests = {}
        self.request_order = []
        self.completed = []
        super().__init__(HTTP_PORTS[0])

    def close(self):
        for event in self.releases.values():
            event.set()
        super().close()

    def frames(self, step):
        manifest = self.configs[step]['manifest']
        protocol = manifest.scope.settings.wire
        mode = self.modes.get(step)
        incoming, outgoing = self.usage.get(step, (17, 5))
        answer = json.dumps(self.answers[step], separators=(',', ':'))
        if protocol == 'anthropic':
            frames = [
                {'type': 'message_start', 'message': {'model': manifest.requested_model_id,
                    'usage': {'input_tokens': incoming}}},
                {'type': 'content_block_delta', 'delta': {'type': 'text_delta', 'text': answer}},
            ]
            if mode == 'error_refusal':
                frames.extend([
                    {'type': 'message_delta', 'delta': {'stop_reason': 'refusal'}},
                    {'type': 'error', 'error': {'type': 'api_error', 'message': 'Fictional provider fault.'}},
                ])
            elif mode != 'truncate':
                frames.extend([
                    {'type': 'message_delta', 'delta': {'stop_reason': 'refusal' if mode == 'refusal' else 'end_turn'},
                        'usage': {'output_tokens': outgoing}},
                    {'type': 'message_stop'},
                ])
        elif protocol == 'openai_compat':
            frames = [{'model': manifest.requested_model_id, 'choices': [{'delta': {'content': answer}}]}]
            if mode in ('refusal', 'error_refusal'):
                frames.append({'choices': [{'delta': {'refusal': 'Fictional wire refusal.'}}]})
            if mode == 'error_refusal':
                frames.extend([
                    {'choices': [], 'usage': {'prompt_tokens': incoming}},
                    {'error': {'type': 'api_error', 'message': 'Fictional provider fault.'}},
                ])
            elif mode != 'truncate':
                frames.extend([{'choices': [], 'usage': {'prompt_tokens': incoming, 'completion_tokens': outgoing}}, '[DONE]'])
        else:
            raise AssertionError('Unexpected qualified protocol.')
        return frames

    def handle(self, peer):
        deadline = time.monotonic() + LIFETIME
        header = bytearray()
        while not header.endswith(b'\r\n\r\n'):
            header.extend(_exact(peer, 1, deadline))
            if len(header) > 65536:
                raise ValueError('HTTP header bound exceeded.')
        lines = bytes(header).split(b'\r\n')
        headers = {}
        for line in lines[1:-2]:
            key, value = line.split(b':', 1)
            key = key.lower()
            if key in headers:
                raise ValueError('Duplicate fixture request header.')
            headers[key] = value.strip()
        if b'transfer-encoding' in headers or b'content-length' not in headers:
            raise ValueError('Exact bounded Content-Length request required.')
        size = int(headers[b'content-length'])
        if not 0 < size <= MAX_FRAME:
            raise ValueError('Fixture body bound exceeded.')
        body = _exact(peer, size, deadline)
        decoded = json.loads(body)
        if not isinstance(decoded, dict) or decoded.get('model') not in self.models:
            raise AssertionError('Unknown actual requested model.')
        step = self.models[decoded['model']]
        settings = self.configs[step]['manifest'].scope.settings
        expected_path = b'/v1/messages' if settings.wire == 'anthropic' else b'/v1/chat/completions'
        if lines[0] != b'POST ' + expected_path + b' HTTP/1.1':
            raise AssertionError('Unexpected method/path/version.')
        if decoded.get('stream') is not True:
            raise AssertionError('Actual request must stream.')
        record = {'step': step, 'request_line': lines[0], 'headers': headers,
                  'body': body, 'decoded': decoded, 'received_at': time.monotonic()}
        with self.lock:
            if step in self.requests:
                raise AssertionError('Duplicate stage POST in one actual pass.')
            self.requests[step] = record
            self.request_order.append(step)
        self.received[step].set()
        if self.on_request is not None:
            self.on_request(step, record)
        while not self.releases[step].wait(.02):
            if self.stop.is_set():
                return
            if time.monotonic() >= deadline:
                raise TimeoutError('Whole-pass fixture release expired.')
        if self.stop.is_set():
            return
        if self.modes.get(step) == 'stall':
            # Real model-down wire: wait for actual client timeout/close, never
            # synthesize a terminal or call the product progress callback.
            while not self.stop.wait(.02):
                if time.monotonic() >= deadline:
                    raise TimeoutError('Whole-pass stall fixture bound exceeded.')
            return
        peer.sendall(b'HTTP/1.1 200 OK\r\nContent-Type: text/event-stream\r\nConnection: close\r\n\r\n')
        for frame in self.frames(step):
            data = frame if isinstance(frame, str) else json.dumps(frame, separators=(',', ':'))
            peer.sendall(b'data: ' + data.encode() + b'\n\n')
        with self.lock:
            self.completed.append((step, time.monotonic()))
