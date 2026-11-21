"""One real byte stream between an HTTP client and its test peer."""
from contextlib import contextmanager
from contextvars import ContextVar
from http.client import HTTPConnection
import socket
from threading import Lock
from unittest.mock import patch


_active_wires = ContextVar("local_http_wires", default=())
_connect_lock = Lock()
_connect_patch = None
_connect_users = 0


class _WireScope:
    def __init__(self, wire):
        self.wire = wire


@contextmanager
def _connect_through_pair(wire):
    """One installed dispatcher, with a separate active wire per context."""
    global _connect_patch, _connect_users
    with _connect_lock:
        if _connect_users == 0:
            previous_connect = HTTPConnection.connect

            def connect(connection):
                for scope in reversed(_active_wires.get()):
                    active = scope.wire
                    if active is None:
                        continue
                    destination = (connection.host, connection.port)
                    if type(connection) is not HTTPConnection or destination != ("127.0.0.1", active.port):
                        raise AssertionError("Unexpected HTTP test destination")
                    active.client.settimeout(connection.timeout)
                    connection.sock = active.client
                    return
                return previous_connect(connection)

            _connect_patch = patch.object(HTTPConnection, "connect", connect)
            _connect_patch.start()
        _connect_users += 1
    scope = _WireScope(wire)
    _active_wires.set((*_active_wires.get(), scope))
    try:
        yield
    finally:
        # An ExitStack can close an earlier scope while a later one is active.
        # Clear the binding in copied contexts as well as removing it here.
        scope.wire = None
        _active_wires.set(tuple(active for active in _active_wires.get() if active is not scope))
        with _connect_lock:
            _connect_users -= 1
            if _connect_users == 0:
                _connect_patch.stop()
                _connect_patch = None


class LocalWire:
    def __init__(self):
        self.client = None
        self.listener = socket.socket()
        self.listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            self.listener.bind(("127.0.0.1", 0))
        except PermissionError:
            self.listener.close()
            # A sandbox may forbid IP listeners. An anonymous pair stays
            # inside this process and still implements recv, shutdown and EOF.
            self.client, self.peer = socket.socketpair()
            self.port = 47123
        else:
            self.listener.listen(1)
            self.port = self.listener.getsockname()[1]

    def accept(self):
        if self.client is None:
            return self.listener.accept()[0]
        return self.peer

    @contextmanager
    def client_connection(self):
        if self.client is None:
            yield
            return
        with _connect_through_pair(self):
            yield

    def close(self):
        self.listener.close()
        if self.client is not None:
            self.client.close()
            self.peer.close()
