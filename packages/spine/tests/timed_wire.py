"""The loopback transport (`notify/wire_transport.py`) over a socket and a clock the test holds.

`TimedWire` stands where the connected socket stands. The provider's bytes arrive at the seconds the test names; a
call that has to wait moves the clock, and ends as the kernel ends it: with the bytes, or at the socket's own timeout.
Every blocking call is recorded with the timeout it was given, so a call without one is a failure and not a hung
suite. No second passes for real, and no other process has to be on time.
"""
import contextlib
import math
import socket
import time
from types import SimpleNamespace
from unittest import mock

from packages.spine.notify import wire_transport


class Unbounded(BaseException):
    """A blocking call was made with no timeout on something that never comes."""


@contextlib.contextmanager
def transport_clock(monotonic):
    """Every reading of the clock inside the transport is `monotonic()`."""
    reader = wire_transport._Reader
    with mock.patch.multiple(
            wire_transport, time=SimpleNamespace(monotonic=monotonic),
            _Reader=lambda sock, deadline: reader(sock, deadline, clock=monotonic)):
        yield


#: A connect no one answers.
NEVER = math.inf


class TimedWire:
    """`arrivals`: `(second, bytes)` in order; `b""` is the provider's close. `connects_at`: the second
    the connect is answered, or `NEVER`. `reads=False`: the provider never reads, so the write never ends."""

    def __init__(self, arrivals=(), *, connects_at=0.0, reads=True):
        self.arrivals, self.connects_at, self.reads = list(arrivals), connects_at, reads
        self.now = 0.0
        self.calls = []                 # (operation, the timeout it was given, when it began)
        self._timeout = None
        self._next = 0

    @contextlib.contextmanager
    def __call__(self):
        with transport_clock(lambda: self.now), mock.patch.object(
                wire_transport, "socket", SimpleNamespace(
                    AF_INET=socket.AF_INET, SOCK_STREAM=socket.SOCK_STREAM, socket=lambda *_: self)):
            yield self

    def _wait(self, operation, until):
        self.calls.append((operation, self._timeout, self.now))
        if until <= self.now:
            return
        if self._timeout is None:
            raise Unbounded(f"{operation} was given no timeout")
        if until > self.now + self._timeout:
            self.now += self._timeout
            raise TimeoutError("timed out") if self._timeout else BlockingIOError()
        self.now = until

    def settimeout(self, seconds):
        self._timeout = seconds

    def connect(self, _address):
        self._wait("connect", self.connects_at)

    def sendall(self, _data):
        self._wait("sendall", 0.0 if self.reads else math.inf)

    def recv(self, _size):
        there = self._next < len(self.arrivals)
        when, data = self.arrivals[self._next] if there else (math.inf, b"")
        self._wait("recv", when)
        self._next += 1
        return data

    def close(self):
        pass
