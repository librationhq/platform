"""Overlapping socket-pair fixtures leave the HTTP connector as they found it."""
import socket
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, closing
from http.client import HTTPConnection
from threading import Event
from unittest.mock import patch

from packages.spine.tests.local_wire import LocalWire


class FixtureCleanup(unittest.TestCase):
    def setUp(self):
        self.original = HTTPConnection.connect
        self.addCleanup(setattr, HTTPConnection, "connect", self.original)
        self.enterContext(patch.object(socket.socket, "bind", side_effect=PermissionError))
        self.enterContext(patch.object(socket, "create_connection",
                                       side_effect=AssertionError("Unexpected IP connection")))

    def exchange(self, wire, body):
        peer = wire.accept()
        peer.settimeout(1)
        peer.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 3\r\nConnection: close\r\n\r\n" + body)
        with closing(HTTPConnection("127.0.0.1", wire.port, timeout=1)) as connection:
            connection.request("GET", "/fictional")
            self.assertEqual(connection.getresponse().read(), body)
        self.assertIn(b"GET /fictional HTTP/1.1", peer.recv(4096))

    def test_out_of_order_exit_restores_the_original_connector(self):
        second_entered = Event()
        first_finished = Event()

        def finish_second(wire):
            with wire.client_connection():
                second_entered.set()
                self.assertTrue(first_finished.wait(5))

        with (closing(LocalWire()) as first, closing(LocalWire()) as second,
              ThreadPoolExecutor(1) as pool):
            try:
                with first.client_connection():
                    worker = pool.submit(finish_second, second)
                    self.assertTrue(second_entered.wait(5))
            finally:
                first_finished.set()
            worker.result(timeout=5)

        self.assertIs(HTTPConnection.connect, self.original)

    def test_first_fixture_can_exit_before_second_worker(self):
        second_entered = Event()
        first_finished = Event()

        def finish_second(wire):
            with wire.client_connection():
                second_entered.set()
                self.assertTrue(first_finished.wait(5))
                self.exchange(wire, b"two")

        with (closing(LocalWire()) as first, closing(LocalWire()) as second,
              ThreadPoolExecutor(1) as pool):
            try:
                with first.client_connection():
                    worker = pool.submit(finish_second, second)
                    self.assertTrue(second_entered.wait(5))
            finally:
                first_finished.set()
            worker.result(timeout=5)

        self.assertIs(HTTPConnection.connect, self.original)

    def test_first_worker_can_exchange_while_second_is_still_active(self):
        second_entered = Event()
        first_exchanged = Event()

        def finish_second(wire):
            with wire.client_connection():
                second_entered.set()
                self.assertTrue(first_exchanged.wait(5))
                self.exchange(wire, b"two")

        with (closing(LocalWire()) as first, closing(LocalWire()) as second,
              ThreadPoolExecutor(1) as pool):
            with first.client_connection():
                worker = pool.submit(finish_second, second)
                try:
                    self.assertTrue(second_entered.wait(5))
                    self.exchange(first, b"one")
                finally:
                    first_exchanged.set()
                worker.result(timeout=5)

        self.assertIs(HTTPConnection.connect, self.original)

    def test_nested_fixture_restores_outer_connection_after_an_exception(self):
        with closing(LocalWire()) as outer, closing(LocalWire()) as inner:
            with outer.client_connection():
                with self.assertRaisesRegex(ValueError, "fictional"):
                    with inner.client_connection():
                        self.exchange(inner, b"two")
                        raise ValueError("fictional")
                self.exchange(outer, b"one")
        self.assertIs(HTTPConnection.connect, self.original)

    def test_pair_context_refuses_other_destinations(self):
        with closing(LocalWire()) as wire, wire.client_connection():
            with closing(HTTPConnection("example.edu", wire.port)) as connection:
                with self.assertRaisesRegex(AssertionError, "Unexpected HTTP test destination"):
                    connection.request("GET", "/fictional")
        self.assertIs(HTTPConnection.connect, self.original)

    def test_first_same_thread_scope_can_close_before_second(self):
        with (closing(LocalWire()) as first, closing(LocalWire()) as second,
              ExitStack() as first_scope, ExitStack() as second_scope):
            first_scope.enter_context(first.client_connection())
            second_scope.enter_context(second.client_connection())
            first_scope.close()
            self.exchange(second, b"two")
        self.assertIs(HTTPConnection.connect, self.original)
