"""An interrupted rehearsal must not report successful cleanup for a live database."""
from contextlib import redirect_stderr
import io
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import unittest
from unittest.mock import patch

from tools import fictional_journey as journey


class RehearsalShutdown(unittest.TestCase):
    def test_failed_container_stop_is_not_reported_as_a_successful_exit(self):
        run = subprocess.run
        owned = []
        errors = io.StringIO()
        self.addCleanup(signal.signal, signal.SIGTERM, signal.getsignal(signal.SIGTERM))

        def interrupt_when_started(campus):
            cidfile = campus.ca_path.parent / "container-id"
            container = cidfile.read_text().strip()
            self.assertRegex(container, r"^[0-9a-f]{64}$")
            owned.append(container)
            raise KeyboardInterrupt

        def refused_stop(args, *rest, **kwargs):
            if owned and args[0] == "docker" and args[-2:] == ["stop", owned[0]]:
                return subprocess.CompletedProcess(args, 1, stdout="", stderr="fictional stop failed")
            return run(args, *rest, **kwargs)

        def running():
            answer = run(["docker", "container", "ls", "--quiet", "--no-trunc",
                          "--filter", "id=" + owned[0]], text=True, capture_output=True,
                         check=True)
            return bool(answer.stdout.strip())

        try:
            with patch.dict(os.environ), patch.object(sys, "argv", ["fictional_journey"]), \
                    patch.object(journey, "serve", side_effect=interrupt_when_started), \
                    patch.object(subprocess, "run", side_effect=refused_stop), redirect_stderr(errors):
                result = journey.main()
            self.assertEqual(len(owned), 1)
            self.assertFalse(result == 0 and running(),
                             "The command exited 0 with its own PostgreSQL container still running.")
        finally:
            if owned and running():
                run(["docker", "stop", owned[0]], check=True, capture_output=True, timeout=30)

    def test_occupied_port_is_not_announced_as_the_running_rehearsal(self):
        # A passive fixture owns the documented port. It accepts no requests.
        with socket.socket() as occupied:
            occupied.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            occupied.bind(("127.0.0.1", 8000))
            occupied.listen(1)
            result = subprocess.run([sys.executable, "-m", "tools.fictional_journey"],
                                    cwd=journey.ROOT, capture_output=True, text=True, timeout=120)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(occupied.getsockname(), ("127.0.0.1", 8000))
            self.assertNotIn("Member http://127.0.0.1:8000/", result.stdout,
                             "The advertised member URL was never served by this rehearsal.")
