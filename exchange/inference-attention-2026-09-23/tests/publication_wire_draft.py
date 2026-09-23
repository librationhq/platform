"""Disabled Q5 publication relay draft; actual loopback COMMIT loss only.

Derived from reviewed whole wire-v2 startup/framing and the ordered _Server.
No SQL, request, result, error, timestamp or receipt is fabricated. One exact
publication Bind and its actual COMMIT/idle ReadyForQuery select the loss.
"""
import select
import socket
import struct
import threading
import time
from uuid import UUID
from inference_ordered_wire import (_Server, _exact, _close, _cstring, _bind,
    _uuid_bytes, DB_PORT, RELAY_PORT, MAX_FRAME, MAX_BYTES, LIFETIME)


class PublicationRelay(_Server):
    def __init__(self, tenant_id, observation_id, *, drop_ack=True):
        if (type(tenant_id) is not UUID or type(observation_id) is not UUID
                or type(drop_ack) is not bool):
            raise ValueError('Exact original publication identities and finite mode required.')
        self.expected = (tenant_id, observation_id)
        self.drop_ack = drop_ack
        self.commits, self.startups = [], []
        self.hit = threading.Event()
        self._intervened = False
        self.selected = None
        # Inherited fixed16 accept ceiling, 45-second connection lifetime,
        # MAX_FRAME/MAX_BYTES and shared5 cleanup. No automatic expansion.
        super().__init__(RELAY_PORT)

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
                if len(self.startups) >= 16:
                    raise ValueError('Publication startup record bound exceeded.')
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
                    raise ValueError('Publication startup frame bound exceeded.')
                startup = _exact(peer, length - 4, deadline)
                code = struct.unpack('!I', startup[:4])[0]
                total += length
                if total > MAX_BYTES:
                    raise ValueError('Publication relay byte bound exceeded.')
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
                raise ValueError('Publication startup negotiation bound exceeded.')
            while not self.stop.is_set():
                if time.monotonic() >= deadline:
                    raise TimeoutError('Publication relay lifetime expired.')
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
                        raise ValueError('Publication relay byte bound exceeded.')
                    if source is peer:
                        if kind == b'P':
                            name, offset = _cstring(data, 0)
                            query, _ = _cstring(data, offset)
                            statements[name] = query
                            if len(statements) > 64:
                                raise ValueError('Publication statement bound exceeded.')
                        elif kind == b'B':
                            name, values = _bind(data)
                            query = statements.get(name, b'')
                            if b'spine.publish_fictional_attempt_observation(' in query:
                                if len(values) != 2:
                                    raise AssertionError('Publication Bind must carry two actual UUIDs.')
                                ids = tuple(_uuid_bytes(value) for value in values)
                                if ids != self.expected:
                                    raise AssertionError('Publication Bind differs from the original observation.')
                                phase, observed_ids = 'publication', ids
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
                        record = dict(phase=phase, backend_pid=backend_pid,
                            tag='COMMIT', ready='I', dropped=False,
                            ids=tuple(str(value) for value in observed_ids))
                        with self.lock:
                            self.commits.append(record)
                            drop = self.drop_ack and not self._intervened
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
