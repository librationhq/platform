"""One real byte stream between an HTTP client and its test peer."""
from contextlib import contextmanager
from contextvars import ContextVar
from http.client import HTTPConnection
import socket
from threading import Lock
from unittest.mock import patch


_active_wire = ContextVar("local_http_wire", default=None)
_connect_lock = Lock()
_connect_patch = None
_connect_users = 0


@contextmanager
def _connect_through_pair(wire):
    """One installed dispatcher, with a separate active wire per context."""
    global _connect_patch, _connect_users
    with _connect_lock:
        if _connect_users == 0:
            previous_connect = HTTPConnection.connect

            def connect(connection):
                active = _active_wire.get()
                if active is None:
                    return previous_connect(connection)
                destination = (connection.host, connection.port)
                if type(connection) is not HTTPConnection or destination != ("127.0.0.1", active.port):
                    raise AssertionError("Unexpected HTTP test destination")
                active.client.settimeout(connection.timeout)
                connection.sock = active.client

            _connect_patch = patch.object(HTTPConnection, "connect", connect)
            _connect_patch.start()
        _connect_users += 1
    token = _active_wire.set(wire)
    try:
        yield
    finally:
        _active_wire.reset(token)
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
