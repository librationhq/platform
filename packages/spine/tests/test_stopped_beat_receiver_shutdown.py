"""A fixture shutdown must preserve every complete page already on its socket."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
import signal
import threading
import time
import unittest
from unittest import mock

from packages.spine.operations import alert_port
from packages.spine.tests.test_beat_watch import ProcessFixture, RECEIVER


class StoppedBeatReceiverShutdown(ProcessFixture, unittest.TestCase):
    def test_finish_drains_queued_pages_and_returns_the_committed_receipts(self):
        address = self.directory / "r.sock"
        state = self.directory / "receiver.sqlite"
        finished = self.directory / "receivers.finished"
        receiver_id = "fictional-queued-receiver"
        receiver = self.spawn(RECEIVER, "serve", "--socket", address, "--state", state,
                              "--receiver-id", receiver_id, "--budget", 30, "--finish-file", finished)
        port = alert_port.FictionalLocalPort(str(address), receiver_id, 10)
        payloads = [dict(boundary=alert_port.BOUNDARY, kind="page", message_id=f"fictional-queue-{n}",
                         episode_id=None, endpoint="+12025550171", body=f"Fictional queued page {n}")
                    for n in range(3)]

        # The first receipt proves that the receiver is listening and has committed.
        deadline = time.monotonic() + 10
        while True:
            first = port.submit(payloads[0])
            if first.kind == "accepted" or receiver.poll() is not None or time.monotonic() >= deadline:
                break
            time.sleep(0.01)
        self.assertEqual(first.kind, "accepted")

        # submit reaches read_line only after the whole request was written. The
        # barrier holds both readers there while the real receiver is paused.
        written = threading.Barrier(3, timeout=5)
        read_line = alert_port.read_line

        def read_after_writes(sock, deadline):
            written.wait()
            return read_line(sock, deadline)

        with ThreadPoolExecutor(max_workers=2) as pool:
            with mock.patch.object(alert_port, "read_line", read_after_writes):
                receiver.send_signal(signal.SIGSTOP)
                try:
                    pid, status = os.waitpid(receiver.pid, os.WUNTRACED)
                    self.assertEqual(pid, receiver.pid)
                    self.assertTrue(os.WIFSTOPPED(status))
                    pending = [pool.submit(port.submit, payload) for payload in payloads[1:]]
                    written.wait()
                    finished.touch()
                finally:
                    receiver.send_signal(signal.SIGCONT)
                results = [first, *(future.result(timeout=12) for future in pending)]

        self.close_children()
        self.assertEqual(receiver.returncode, 0)
        self.assertFalse(address.exists())
        messages = json.loads(self.run_child(RECEIVER, "export", "--state", state).stdout)["messages"]
        self.assertCountEqual([message["payload"] for message in messages], payloads)
        self.assertEqual([result.kind for result in results], ["accepted"] * 3)
        receipts = [result.receipt for result in results]
        self.assertCountEqual([(message["payload"], message["receipt"]) for message in messages],
                              list(zip(payloads, receipts)))
