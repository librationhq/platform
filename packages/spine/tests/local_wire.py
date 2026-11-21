"""One real byte stream between an HTTP client and its test peer."""
from contextlib import nullcontext
from http.client import HTTPConnection
import socket
from unittest.mock import patch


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

    def client_connection(self):
        if self.client is None:
            return nullcontext()

        def connect(connection):
            destination = (connection.host, connection.port)
            if type(connection) is not HTTPConnection or destination != ("127.0.0.1", self.port):
                raise AssertionError("Unexpected HTTP test destination")
            self.client.settimeout(connection.timeout)
            connection.sock = self.client

        return patch.object(HTTPConnection, "connect", connect)

    def close(self):
        self.listener.close()
        if self.client is not None:
            self.client.close()
            self.peer.close()
