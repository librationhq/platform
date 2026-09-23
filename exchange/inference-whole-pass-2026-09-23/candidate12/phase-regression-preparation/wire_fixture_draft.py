"""Finite fictional loopback peers; actual sockets, no product substitutions.

The PostgreSQL relay is plaintext test transport to the owned DB only. It can
withhold one real COMMIT acknowledgement, or pause one real connection startup.
No SQL result is invented and no payload/credential enters its evidence records.
"""
import json
import select
import socket
import struct
import threading
import time
from uuid import UUID

DB_PORT = 9878
RELAY_PORT = 9891
HTTP_PORTS = (9890,)
MAX_FRAME = 262144
MAX_BYTES = 8 * 1024 * 1024
LIFETIME = 45


def _close(sock):
    try:
        sock.shutdown(socket.SHUT_RDWR)
    except OSError:
        pass
    try:
        sock.close()
    except OSError:
        pass


def _exact(sock, size, deadline):
    if not 0 <= size <= MAX_FRAME:
        raise ValueError('Fixture frame bound exceeded.')
    parts = []
    while size:
        remaining = deadline-time.monotonic()
        if remaining <= 0:
            raise TimeoutError('Fixture connection bound exceeded.')
        sock.settimeout(min(remaining, 1))
        try:
            data = sock.recv(size)
        except socket.timeout:
            continue
        if not data:
            raise EOFError
        parts.append(data); size -= len(data)
    return b''.join(parts)


def _cstring(data, offset):
    end = data.index(b'\0', offset)
    return data[offset:end], end+1


def _bind(data):
    _, offset = _cstring(data, 0)
    statement, offset = _cstring(data, offset)
    count = struct.unpack_from('!H', data, offset)[0]; offset += 2+2*count
    count = struct.unpack_from('!H', data, offset)[0]; offset += 2
    if count > 32:
        raise ValueError('Too many fixture parameters.')
    values = []
    for _ in range(count):
        length = struct.unpack_from('!i', data, offset)[0]; offset += 4
        if length == -1:
            values.append(None)
        else:
            if not 0 <= length <= MAX_FRAME or offset+length > len(data):
                raise ValueError('Invalid fixture bind frame.')
            values.append(data[offset:offset+length]); offset += length
    return statement, values


def _uuid_bytes(value):
    if value is None:
        raise ValueError('Missing attempt UUID.')
    return UUID(bytes=value) if len(value) == 16 else UUID(value.decode('ascii'))


class _Server:
    def __init__(self, port):
        self.port = port
        self.lock = threading.Lock()
        self.stop = threading.Event()
        self.threads = []
        self.sockets = set()
        self.errors = []
        self.disconnects = []
        self.accepts = 0
        self.listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.listener.bind(('127.0.0.1', port))
        self.listener.listen(8)
        self.listener.settimeout(.1)
        self.thread = threading.Thread(target=self._accept, name='dispatch-fixture-listener', daemon=False)
        self.thread.start()

    def _accept(self):
        while not self.stop.is_set():
            try:
                peer, _ = self.listener.accept()
            except socket.timeout:
                continue
            except OSError as exc:
                if self.stop.is_set(): return
                with self.lock: self.errors.append(type(exc).__name__)
                return
            with self.lock:
                if self.stop.is_set():
                    _close(peer); return
                self.accepts += 1
                if self.accepts > 16:
                    peer.close(); self.errors.append('accept_limit'); return
                self.sockets.add(peer)
                thread = threading.Thread(target=self._run, args=(peer,),
                    name='dispatch-fixture-peer', daemon=False)
                self.threads.append(thread)
            thread.start()

    def _run(self, peer):
        try:
            self.handle(peer)
        except EOFError:
            pass
        except (BrokenPipeError, ConnectionResetError) as exc:
            # Expected when the real client aborts before all fixture bytes.
            with self.lock: self.disconnects.append(type(exc).__name__)
        except OSError as exc:
            if not self.stop.is_set():
                with self.lock: self.errors.append(type(exc).__name__)
        except BaseException as exc:
            with self.lock: self.errors.append(type(exc).__name__)
        finally:
            _close(peer)
            with self.lock: self.sockets.discard(peer)

    def close(self):
        self.stop.set()
        for name in ('release', 'response_release'):
            event = getattr(self, name, None)
            if event is not None: event.set()
        self.listener.close()
        deadline = time.monotonic()+5
        self.thread.join(max(0, deadline-time.monotonic()))
        with self.lock: sockets = tuple(self.sockets)
        for sock in sockets: _close(sock)
        for thread in tuple(self.threads): thread.join(max(0, deadline-time.monotonic()))
        if self.thread.is_alive() or any(t.is_alive() for t in self.threads):
            raise AssertionError('Fixture thread survived cleanup.')
        if self.sockets:
            raise AssertionError('Fixture socket survived cleanup.')


class PGRelay(_Server):
    """One attempt, fixed DB, one selected failure/gate; bounded actual protocol.

    drop_phase suppresses COMMIT C + idle Z only after matching the actual bound
    attempt and phase function call. pause_phase holds that same acknowledgment.
    startup_gate pauses the next connection after before_connect's real COMMIT;
    this mode requires a single caller and checks later phase correlation.
    """
    def __init__(self, attempt_id, *, drop_phase=None, pause_phase=None, startup_gate=False, acceptance_ids=None, observation_ids=None, deferred_observation=False, health_error_tenant=None):
        if type(attempt_id) is not UUID:
            raise ValueError('Exact fixture attempt required.')
        if drop_phase not in (None, 'prepared', 'before_connect', 'before_request', 'settlement', 'acceptance', 'observation'):
            raise ValueError('Unknown drop phase.')
        if pause_phase not in (None, 'prepared', 'before_connect', 'before_request', 'settlement', 'acceptance', 'observation'):
            raise ValueError('Unknown pause phase.')
        if sum((drop_phase is not None, pause_phase is not None, startup_gate)) > 1:
            raise ValueError('One finite relay intervention only.')
        if acceptance_ids is not None and (type(acceptance_ids) is not tuple or len(acceptance_ids)!=3
                or any(type(v) is not UUID for v in acceptance_ids)):
            raise ValueError('Exact acceptance/run/staging fixture identities required.')
        if ('acceptance' in (drop_phase,pause_phase)) != (acceptance_ids is not None):
            raise ValueError('Acceptance intervention requires exact identities only.')
        if observation_ids is not None and (type(observation_ids) is not tuple or len(observation_ids)!=4
                or any(type(v) is not UUID for v in observation_ids)):
            raise ValueError('Exact tenant/settlement/run/observation identities required.')
        if type(deferred_observation) is not bool or (deferred_observation and observation_ids is not None):
            raise ValueError('One exact observation binding mode required.')
        if ('observation' in (drop_phase,pause_phase)) != (observation_ids is not None or deferred_observation):
            raise ValueError('Observation intervention requires exact identities only.')
        if health_error_tenant is not None and type(health_error_tenant) is not UUID:
            raise ValueError('Exact fictional health-error tenant required.')
        self.health_error_tenant = health_error_tenant
        self.observation_ids = observation_ids
        self.deferred_observation = deferred_observation
        self.acceptance_ids = acceptance_ids
        self.terminal_binding = None
        self.automatic_observation_ids = None
        self.attempt_id = attempt_id
        self.drop_phase, self.pause_phase, self.startup_gate = drop_phase, pause_phase, startup_gate
        self.hit, self.release = threading.Event(), threading.Event()
        self.commits = []
        self.health_errors = []  # passive exact-query SQLSTATE evidence only
        self.selected = None
        self._intervened = False
        self._pause_startup = False
        self.startup_resumed = False
        super().__init__(RELAY_PORT)

    def expect_observation(self, value):
        # Instrument calls once at the real persist_observation entry, before
        # any wire SQL. It copies actual fixed IDs, never makes an observation.
        ids = (value.tenant_id, value.settlement_id, value.run_id, value.observation_id)
        if (not self.deferred_observation or self.observation_ids is not None
                or value.attempt_id != self.attempt_id or any(type(x) is not UUID for x in ids)):
            raise AssertionError('Deferred observation binding repeated or differs.')
        self.observation_ids = ids

    def _wait_gate(self, deadline):
        self.hit.set()
        while not self.release.wait(.02):
            if self.stop.is_set(): raise EOFError
            if time.monotonic() >= deadline:
                raise TimeoutError('Fixture gate expired.')
        if self.stop.is_set(): raise EOFError

    def handle(self, peer):
        deadline = time.monotonic()+LIFETIME
        with self.lock:
            gated = self._pause_startup
            if gated:
                self._pause_startup = False
                if self._intervened: raise AssertionError('Relay intervention repeated.')
                self._intervened = True
        if gated:
            self._wait_gate(deadline)
            self.startup_resumed = True
        upstream = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        upstream.settimeout(3)
        with self.lock:
            if self.stop.is_set():
                _close(upstream); return
            self.sockets.add(upstream)
        phase = None; backend_pid = None; statements = {}; total = 0; pending = b''
        terminal_ids = observed_run = observed_event = observation_bind = None
        health_bind = None
        try:
            upstream.connect(('127.0.0.1', DB_PORT))
            head = _exact(peer, 4, deadline)
            length = struct.unpack('!I', head)[0]
            startup = _exact(peer, length-4, deadline)
            if startup[:4] != struct.pack('!I', 196608):
                raise ValueError('Only explicit plaintext PG3 startup is admitted.')
            upstream.sendall(head+startup)
            while not self.stop.is_set():
                if time.monotonic() >= deadline: raise TimeoutError('Relay lifetime expired.')
                ready, _, _ = select.select([peer, upstream], [], [], .1)
                for source in ready:
                    target = upstream if source is peer else peer
                    kind = _exact(source, 1, deadline)
                    size_bytes = _exact(source, 4, deadline)
                    size = struct.unpack('!I', size_bytes)[0]
                    data = _exact(source, size-4, deadline)
                    frame = kind+size_bytes+data
                    total += len(frame)
                    if total > MAX_BYTES: raise ValueError('Relay byte bound exceeded.')
                    if source is peer:
                        if kind == b'P':
                            name, off = _cstring(data, 0); query, _ = _cstring(data, off)
                            statements[name] = query
                            if len(statements) > 64: raise ValueError('Statement bound exceeded.')
                        elif kind == b'B':
                            name, values = _bind(data); query = statements.get(name, b'')
                            health_bind = None
                            if self.health_error_tenant is not None and b'spine.admit_fictional_attempt_health(' in query:
                                if (len(values) != 2 or _uuid_bytes(values[0]) != self.health_error_tenant
                                        or _uuid_bytes(values[1]) != self.attempt_id):
                                    raise AssertionError('Unexpected health admission bind identity.')
                                health_bind = tuple(_uuid_bytes(value) for value in values)
                            if b'spine.record_fictional_dispatch_phase(' in query:
                                if len(values) != 9 or _uuid_bytes(values[1]) != self.attempt_id:
                                    raise AssertionError('Unexpected dispatch bind identity.')
                                phase = values[8].decode('ascii')
                                if phase not in ('prepared','before_connect','before_request'):
                                    raise AssertionError('Unexpected dispatch phase.')
                            elif (b'spine.store_fictional_attempt_observation(' in query
                                    or b'spine.store_fictional_ordered_observation(' in query):
                                expected = 8 if b'ordered_observation(' in query else 7
                                if len(values)!=expected or _uuid_bytes(values[1])!=self.attempt_id:
                                    raise AssertionError('Unexpected linked observation attempt.')
                                observation_bind=tuple(_uuid_bytes(values[n]) for n in (0,2,3,4))
                                if any(type(v) is not UUID for v in observation_bind):
                                    raise AssertionError('Missing linked observation identities.')
                                if 'observation' in (self.drop_phase,self.pause_phase):
                                    # Selected ACK intervention keeps its exact
                                    # prebound or before-SQL producer binding.
                                    if observation_bind!=self.observation_ids:
                                        raise AssertionError('Unexpected selected observation identities.')
                                else:
                                    # A new automatic final can traverse an
                                    # otherwise transparent dispatch relay.
                                    # Bind it to the actual earlier terminal
                                    # Bind, even across separate DB owners.
                                    with self.lock:
                                        bound=self.terminal_binding
                                        if (bound is None or observation_bind[:3]!=(bound[0],bound[2],bound[6])
                                                or (self.automatic_observation_ids is not None
                                                    and observation_bind!=self.automatic_observation_ids)):
                                            raise AssertionError('Automatic observation differs from terminal binding.')
                                        self.automatic_observation_ids=observation_bind
                                phase='observation'
                            elif b'spine.store_fictional_stage_result(' in query:
                                if (len(values)!=11 or _uuid_bytes(values[1])!=self.attempt_id
                                        or tuple(_uuid_bytes(values[n]) for n in (5,6,7))!=self.acceptance_ids):
                                    raise AssertionError('Unexpected acceptance bind identities.')
                                phase = 'acceptance'
                            elif (b'spine.store_fictional_terminal_meter(' in query
                                    or b'spine.store_fictional_ordered_terminal(' in query):
                                expected = 14 if b'ordered_terminal(' in query else 13
                                if len(values)!=expected or _uuid_bytes(values[1])!=self.attempt_id:
                                    raise AssertionError('Unexpected terminal meter bind identity.')
                                binding=tuple(_uuid_bytes(values[n]) for n in range(8))
                                if any(type(v) is not UUID for v in binding):
                                    raise AssertionError('Missing terminal identities.')
                                with self.lock:
                                    if self.terminal_binding is not None and binding!=self.terminal_binding:
                                        raise AssertionError('Terminal binding changed in relay.')
                                    self.terminal_binding=binding
                                terminal_ids=binding[2:]
                                phase='settlement'
                            elif b'INSERT INTO spine.ai_runs' in query:
                                if len(values)!=21:raise AssertionError('Unexpected owned run parameter shape.')
                                observed_run=(_uuid_bytes(values[0]),_uuid_bytes(values[18]))
                            elif b'INSERT INTO spine.event_staging' in query:
                                if len(values)!=6:raise AssertionError('Unexpected owned event parameter shape.')
                                observed_event=(_uuid_bytes(values[0]),_uuid_bytes(values[5]))
                            elif b'spine.store_fictional_nonpositive_result(' in query:
                                if (len(values)!=2 or _uuid_bytes(values[1])!=self.attempt_id
                                        or self.acceptance_ids is None
                                        or observed_run!=(self.acceptance_ids[1],self.acceptance_ids[0])
                                        or observed_event!=(self.acceptance_ids[2],self.acceptance_ids[0])):
                                    raise AssertionError('Unexpected nonpositive member identities.')
                                phase='acceptance'
                            elif b'spine.settle_fictional_inference_attempt(' in query:
                                if len(values) != 4 or _uuid_bytes(values[1]) != self.attempt_id:
                                    raise AssertionError('Unexpected settlement bind identity.')
                                phase = 'settlement'
                        target.sendall(frame)
                        if kind == b'X': return
                        continue
                    if kind == b'E' and health_bind is not None:
                        # Forward the unchanged server ErrorResponse. Retain only
                        # its bounded SQLSTATE, never query text, detail or values.
                        offset = 0; states = []
                        while offset < len(data) and data[offset] != 0:
                            field = data[offset:offset+1]
                            value, offset = _cstring(data, offset+1)
                            if field == b'C': states.append(value)
                        if (offset != len(data)-1 or len(states) != 1 or len(states[0]) != 5
                                or any(c not in b'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ' for c in states[0])):
                            raise AssertionError('Health admission SQLSTATE shape differs.')
                        with self.lock:
                            if len(self.health_errors) >= 2:
                                raise AssertionError('Health admission error bound exceeded.')
                            self.health_errors.append(dict(tenant_id=str(health_bind[0]),
                                attempt_id=str(health_bind[1]), backend_pid=backend_pid,
                                sqlstate=states[0].decode('ascii')))
                    if kind == b'Z':
                        health_bind = None
                    if kind == b'K':
                        backend_pid = struct.unpack_from('!I', data)[0]
                    if kind == b'C' and data == b'COMMIT\0' and phase is not None:
                        pending = frame
                        continue
                    if pending:
                        if kind != b'Z' or data != b'I':
                            raise AssertionError('Selected COMMIT lacks idle ReadyForQuery.')
                        record = dict(phase=phase, attempt_id=str(self.attempt_id),
                                      backend_pid=backend_pid, tag='COMMIT', ready='I', dropped=False)
                        if phase=='settlement' and terminal_ids is not None:
                            for key,value in zip(('settlement_id','dispatch_id','request_id','acceptance_id','run_id','staging_id'),terminal_ids):
                                record[key]=str(value)
                        if phase=='observation':
                            for key,value in zip(('tenant_id','settlement_id','run_id','observation_id'),observation_bind):
                                record[key]=str(value)
                            record['automatic_pass_through']='observation' not in (self.drop_phase,self.pause_phase)
                            if record['automatic_pass_through']:
                                record['request_id']=str(self.terminal_binding[4])
                        if phase=='acceptance':
                            record['acceptance_id'],record['run_id'],record['staging_id']=map(str,self.acceptance_ids)
                        with self.lock:
                            self.commits.append(record)
                            selected = (phase == self.drop_phase or phase == self.pause_phase)
                            if selected:
                                if self._intervened: raise AssertionError('Relay intervention repeated.')
                                self._intervened = True; self.selected = record
                            if self.startup_gate and phase == 'before_connect':
                                self._pause_startup = True
                        if selected and phase == self.drop_phase:
                            record['dropped'] = True; self.hit.set(); return
                        if selected: self._wait_gate(deadline)
                        target.sendall(pending+frame); pending = b''
                    else:
                        target.sendall(frame)
        finally:
            _close(upstream)
            with self.lock: self.sockets.discard(upstream)


class HTTPPeer(_Server):
    """One finite plaintext endpoint; headers/body stay in fictional memory."""
    def __init__(self, *, port=HTTP_PORTS[0], frames=(), hold=False):
        if port not in HTTP_PORTS: raise ValueError('Undeclared endpoint port.')
        self.frames = tuple(frames)
        self.hold = hold
        self.accepted, self.received, self.response_release = (threading.Event() for _ in range(3))
        self.requests = []
        super().__init__(port)

    def handle(self, peer):
        self.accepted.set(); deadline = time.monotonic()+LIFETIME
        header = bytearray()
        while not header.endswith(b'\r\n\r\n'):
            header.extend(_exact(peer, 1, deadline))
            if len(header) > 65536: raise ValueError('HTTP header bound exceeded.')
        lines = bytes(header).split(b'\r\n')
        headers = {}
        for line in lines[1:-2]:
            key, value = line.split(b':', 1); headers[key.lower()] = value.strip()
        size = int(headers.get(b'content-length', b'0'))
        body = _exact(peer, size, deadline)
        with self.lock: self.requests.append((lines[0], headers, body))
        self.received.set()
        if self.hold:
            while not self.response_release.wait(.02):
                if self.stop.is_set(): return
                if time.monotonic() >= deadline: raise TimeoutError('HTTP fixture hold expired.')
        peer.sendall(b'HTTP/1.1 200 OK\r\nContent-Type: text/event-stream\r\nConnection: close\r\n\r\n')
        for frame in self.frames:
            data = frame if isinstance(frame, str) else json.dumps(frame, separators=(',', ':'))
            peer.sendall(b'data: '+data.encode()+b'\n\n')
