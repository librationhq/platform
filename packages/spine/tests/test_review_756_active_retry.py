"""A completed valid checkpoint remains resumable when migrating its active output runs out of space."""
import errno
import hashlib
import json
import os
import resource
import signal
from contextlib import contextmanager, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import MagicMock, patch

from evals.tranche import run_tranche as cli


@contextmanager
def limited_writes(size):
    prior = resource.getrlimit(resource.RLIMIT_FSIZE)
    handler = signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
    try:
        resource.setrlimit(resource.RLIMIT_FSIZE, (size, prior[1]))
        yield
    finally:
        resource.setrlimit(resource.RLIMIT_FSIZE, prior)
        signal.signal(signal.SIGXFSZ, handler)


class ActiveCheckpointRetry(TestCase):
    def test_retry_after_the_archive_succeeds(self):
        case = cli.load_cases(["packet_blanks.json"])[0]
        row = {"id": case["id"], "classes": case["classes"], "route": "continue", "passed": True,
               "disagreements": [], "carried": [], "spend_total_usd": 0}
        raw = (json.dumps({"results": [row]}, indent=2) + "\r\n").encode()
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "fictional.json"
            out.write_bytes(raw)
            conn = MagicMock()
            conn.cursor.return_value.__enter__.return_value.fetchone.return_value = ("fictional-tenant",)
            with (patch.dict(os.environ, TRANCHE_OUT=str(out), TRANCHE_FILES="packet_blanks.json",
                             SPINE_DATABASE_URL="fictional-unused"),
                  patch.object(cli.psycopg, "connect", return_value=conn),
                  patch.object(cli, "route_in_force", return_value=MagicMock()),
                  patch.object(cli, "load_cases", return_value=[case]),
                  patch.object(cli.worker, "assemble_understanding") as assemble, redirect_stdout(StringIO())):
                with limited_writes(len(raw) + 32):
                    try:
                        rc = cli.main()
                    except OSError as exc:
                        self.assertIn(exc.errno, (errno.EFBIG, errno.ENOSPC))
                    else:
                        self.assertNotEqual(rc, 0)
                digest = hashlib.sha256(raw).hexdigest()
                self.assertEqual(Path(f"{out}.legacy-{digest}").read_bytes(), raw)
                self.assertEqual(cli.main(), 0)
                assemble.assert_not_called()
                report = json.loads(out.read_bytes())
                self.assertIsNone(report["results"][0]["passed"])
                self.assertEqual(report["u7_source"], {"correct":0, "wrong":0, "n":0, "unavailable":1})
