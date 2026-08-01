# G-14 piece 5 · THE CLIENT SEAM. RED-FIRST.
#
# §5.1: "no first token/streaming progress within it ⇒ THE CALL ABORTS".
# A runner can only stop WAITING; only the layer holding the socket can
# stop the call. Every law here is witnessed against a local server that
# refuses, stalls, dribbles, half-answers or answers — no credential,
# which is also the only honest way to witness an abort.
#
# `test_a_DRIBBLING_stream_is_aborted_at_the_hard_timeout` is the one to
# protect: it is the only witness that fails when the obvious
# implementation (socket timeout only) is chosen, and the measurement
# behind it is that `http.client(timeout=1.0)` let a 3.07s dribbling
# call COMPLETE, because every recv resets the socket timeout.
import pathlib
import socket
import sys
import threading
import time
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.understand.client import (  # noqa: E402
    CallAborted, stream_call)

_HEAD = (b"HTTP/1.1 200 OK\r\nContent-Type: text/event-stream\r\n"
         b"Transfer-Encoding: chunked\r\n\r\n")


def _chunk(payload: bytes) -> bytes:
    return b"%x\r\n%s\r\n" % (len(payload), payload)


class _Server:
    """A provider that misbehaves on request."""

    def __init__(self, mode):
        self.mode = mode
        self.sock = socket.socket()
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(1)
        self.port = self.sock.getsockname()[1]
        self._t = threading.Thread(target=self._serve, daemon=True)
        self._t.start()

    def _serve(self):
        try:
            c, _ = self.sock.accept()
        except OSError:
            return
        try:
            c.recv(65536)
            if self.mode == "silent":
                time.sleep(30)                      # accepted, never answers
                return
            c.sendall(_HEAD)
            if self.mode == "dribble":
                # A first token ARRIVES — so first-progress is satisfied
                # and the budget under test is the HARD one — and then
                # the stream degrades to keepalive noise forever. This is
                # what a degraded streaming endpoint actually looks like,
                # and it satisfies any per-recv socket timeout.
                c.sendall(_chunk(b"data: {\"t\":1}\n\n"))
                while True:
                    time.sleep(0.1)
                    c.sendall(_chunk(b": keepalive\n"))
            if self.mode == "token_then_hang":
                c.sendall(_chunk(b"data: {\"t\":1}\n\n"))
                time.sleep(30)
                return
            if self.mode == "slow_but_healthy":
                # Progresses INSIDE the first-progress budget and then
                # keeps working past it — a long, legitimate answer.
                c.sendall(_chunk(b"data: {\"t\":1}\n\n"))
                time.sleep(0.5)
                c.sendall(_chunk(b"data: {\"t\":2}\n\n"))
                c.sendall(_chunk(b"data: [DONE]\n\n"))
                c.sendall(b"0\r\n\r\n")
                return
            if self.mode == "good":
                c.sendall(_chunk(b"data: {\"t\":1}\n\n"))
                c.sendall(_chunk(b"data: {\"t\":2}\n\n"))
                c.sendall(_chunk(b"data: [DONE]\n\n"))
                c.sendall(b"0\r\n\r\n")
        except OSError:
            pass                                    # we hung up on it
        finally:
            try:
                c.close()
            except OSError:
                pass

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


class ClientSeamTest(unittest.TestCase):
    def _call(self, mode, *, first=0.4, hard=1.0, on_progress=None):
        srv = _Server(mode)
        self.addCleanup(srv.close)
        return stream_call(
            host="127.0.0.1", port=srv.port, path="/v1/messages",
            headers={"content-type": "application/json"},
            body={"model": "test", "stream": True},
            on_progress=on_progress or (lambda: None),
            first_progress_seconds=first, hard_timeout_seconds=hard)

    def test_a_SILENT_provider_is_aborted_at_the_first_progress_budget(self):
        started = time.monotonic()
        with self.assertRaises(CallAborted) as caught:
            self._call("silent")
        elapsed = time.monotonic() - started
        self.assertEqual(caught.exception.cause, "first_progress")
        self.assertLess(elapsed, 1.0,
                        f"waited {elapsed:.2f}s on a 0.4s budget — the 30s "
                        "backstop is never the detection mechanism")

    def test_a_DRIBBLING_stream_is_aborted_at_the_hard_timeout(self):
        """THE ONE. Its first token arrives, so first-progress is
        satisfied; then it emits a keepalive every 0.1s forever. Every
        recv resets a socket timeout, so a client that set only that
        would read this stream until the provider tired of it —
        measured at 3.07s against a 1.0s socket timeout."""
        started = time.monotonic()
        with self.assertRaises(CallAborted) as caught:
            self._call("dribble", first=0.2, hard=0.8)
        elapsed = time.monotonic() - started
        self.assertEqual(caught.exception.cause, "hard_timeout")
        self.assertLess(elapsed, 2.0,
                        f"a dribbling stream ran {elapsed:.2f}s past a 0.8s "
                        "hard timeout — the socket timeout is per RECV and "
                        "bounds no call at all")

    def test_an_ABORTED_call_ENDS_ITS_THREAD(self):
        """The leak the runner structurally cannot fix. A client that
        merely returns leaves the worker parked on a socket for the life
        of the process."""
        before = threading.active_count()
        done = threading.Event()

        def work():
            try:
                self._call("silent", first=0.3, hard=0.6)
            except Exception:                       # noqa: BLE001
                pass
            finally:
                done.set()

        t = threading.Thread(target=work, name="u-step-probe")
        t.start()
        self.assertTrue(done.wait(3.0), "the call never ended")
        t.join(2.0)
        self.assertFalse(t.is_alive(), "the worker thread outlived its call")
        # Count ONLY the client's own watchdogs. The worker thread is
        # asserted directly above; the fake provider's handler is asleep
        # by design; and `test_pipeline` deliberately orphans `u-step-`
        # threads against a hung provider, so counting those measured
        # the rest of the suite rather than this client. This witness
        # has now read the harness instead of the code TWICE — the first
        # time it counted every thread in the process.
        def ours():
            return [x for x in threading.enumerate()
                    if x.name.startswith("u-client-")]
        deadline = time.monotonic() + 3.0
        while ours() and time.monotonic() < deadline:
            time.sleep(0.05)
        self.assertEqual(ours(), [],
                         f"threads left behind by an aborted call: {ours()}")

    def test_the_FIRST_TOKEN_reports_progress_before_completion(self):
        """§5.1 puts the budget on PROGRESS, not on latency — a seam
        that only returned a finished response could not tell 'the
        provider is thinking' from 'the provider is dead'."""
        seen = []
        with self.assertRaises(CallAborted):
            self._call("token_then_hang", first=0.3, hard=0.9,
                       on_progress=lambda: seen.append(time.monotonic()))
        self.assertEqual(len(seen), 1,
                         "progress must be reported exactly once, on the "
                         "first token")

    def test_a_SLOW_but_HEALTHY_stream_is_NOT_aborted(self):
        """The converse of the deadline switch, and the reason the
        watchdog is an object rather than a one-shot timer: once a first
        token arrives, `first_progress` stops applying. A watchdog that
        never switched would kill every answer longer than 4s — which is
        most real ones."""
        out = self._call("slow_but_healthy", first=0.2, hard=3.0)
        self.assertEqual(len(out["events"]), 2,
                         "a healthy answer was killed by a budget that "
                         "stopped applying the moment it began")

    def test_a_REFUSED_connection_is_not_dressed_as_a_timeout(self):
        srv = _Server("good")
        port = srv.port
        srv.close()                                 # nothing is listening
        started = time.monotonic()
        with self.assertRaises(OSError) as caught:
            stream_call(host="127.0.0.1", port=port, path="/v1/messages",
                        headers={}, body={}, on_progress=lambda: None,
                        first_progress_seconds=4.0, hard_timeout_seconds=30.0)
        self.assertNotIsInstance(caught.exception, CallAborted,
                                 "WE did not abort this — the provider "
                                 "refused, and the row must say so")
        self.assertLess(time.monotonic() - started, 1.0)

    def test_a_WELL_BEHAVED_stream_returns_its_events(self):
        out = self._call("good", first=1.0, hard=3.0)
        self.assertEqual(len(out["events"]), 2)


if __name__ == "__main__":
    unittest.main()
