"""The socket-pair fixture refuses any other destination and leaves the HTTP connector as it found it."""
import socket
import unittest
from contextlib import closing
from http.client import HTTPConnection
from unittest.mock import patch

from packages.spine.tests.local_wire import LocalWire


class FixtureCleanup(unittest.TestCase):
    def setUp(self):
        self.original = HTTPConnection.connect
        self.addCleanup(setattr, HTTPConnection, "connect", self.original)
        self.enterContext(patch.object(socket.socket, "bind", side_effect=PermissionError))
        self.enterContext(patch.object(socket, "create_connection",
                                       side_effect=AssertionError("Unexpected IP connection")))

    def test_pair_context_refuses_other_destinations(self):
        with closing(LocalWire()) as wire, wire.client_connection():
            with closing(HTTPConnection("example.edu", wire.port)) as connection:
                with self.assertRaisesRegex(AssertionError, "Unexpected HTTP test destination"):
                    connection.request("GET", "/fictional")
        self.assertIs(HTTPConnection.connect, self.original)
