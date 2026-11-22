"""An interrupted launch must discard its owned database even if Docker has not started it."""
from contextlib import redirect_stderr
import io
import os
from pathlib import Path
import signal
import subprocess
import sys
import unittest
from unittest.mock import patch

from tools import fictional_journey as journey


class CreatedDatabaseCleanup(unittest.TestCase):
    def test_interrupt_between_docker_create_and_start_releases_the_database(self):
        run = subprocess.run
        docker = ["docker", "--host", journey.local_docker_host()]
        self.addCleanup(signal.signal, signal.SIGTERM, signal.getsignal(signal.SIGTERM))

        def present(cid):
            args = [*docker, "ps", "--all", "--quiet", "--no-trunc", "--filter", "id=" + cid]
            return run(args, text=True, capture_output=True, check=True, timeout=30).stdout.strip() == cid

        for publish_id in (False, True):
            with self.subTest(cidfile_already_published=publish_id):
                owned = []

                def interrupt_between_create_and_start(args, **kwargs):
                    if args[0] != "docker" or "run" not in args:
                        return run(args, **kwargs)
                    # Hold Docker at the real "created" state, before "docker run" starts the process.
                    create = list(args)
                    create[create.index("run")] = "create"
                    create.remove("--detach")
                    i = create.index("--cidfile")
                    cidfile = Path(create[i + 1])
                    if not publish_id:
                        del create[i:i + 2]
                    result = run(create, capture_output=True, text=True, check=True, timeout=30)
                    cid = result.stdout.strip()
                    self.assertRegex(cid, r"^[0-9a-f]{64}$")
                    owned.append(cid)
                    self.assertEqual(cidfile.exists(), publish_id)
                    inspected = run([*docker, "inspect", "-f", "{{.State.Status}}", cid],
                                    capture_output=True, text=True, check=True, timeout=30)
                    self.assertEqual(inspected.stdout.strip(), "created")
                    raise KeyboardInterrupt

                try:
                    with patch.dict(os.environ), patch.object(sys, "argv", ["fictional_journey"]), \
                            patch.object(subprocess, "run", side_effect=interrupt_between_create_and_start), \
                            redirect_stderr(io.StringIO()):
                        result = journey.main()
                    self.assertEqual(len(owned), 1)
                    self.assertFalse(result == 0 and present(owned[0]),
                                     "The launcher returned 0 with its own database still present in created state.")
                finally:
                    for cid in owned:
                        if present(cid):
                            run([*docker, "rm", "-v", cid], capture_output=True, check=True, timeout=30)
