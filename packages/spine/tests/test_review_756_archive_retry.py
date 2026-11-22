"""Retry an ordinary CLI migration after the filesystem interrupted its backup."""
import errno
import hashlib
import json
import os
import resource
import signal
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import MagicMock, patch

from evals.tranche import run_tranche as cli


class InterruptedArchive(TestCase):
    def test_intact_checkpoint_can_still_be_resumed(self):
        case = cli.load_cases(["packet_blanks.json"])[0]
        row = {"id": case["id"], "classes": case["classes"], "route": "continue", "passed": True,
               "disagreements": [], "carried": [], "spend_total_usd": 0}
        original = (json.dumps({"results": [row]}, indent=2) + "\r\n").encode()
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "run.json"
            out.write_bytes(original)
            conn = MagicMock()
            conn.cursor.return_value.__enter__.return_value.fetchone.return_value = ("fictional-tenant",)
            with (patch.dict(os.environ, TRANCHE_OUT=str(out), TRANCHE_FILES="packet_blanks.json",
                             SPINE_DATABASE_URL="fictional-unused"),
                  patch.object(cli.psycopg, "connect", return_value=conn),
                  patch.object(cli, "route_in_force", return_value=MagicMock()),
                  patch.object(cli, "load_cases", return_value=[case]),
                  patch.object(cli.worker, "assemble_understanding") as assemble,
                  redirect_stdout(StringIO())):
                limit = resource.getrlimit(resource.RLIMIT_FSIZE)
                original_signal = signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
                try:
                    resource.setrlimit(resource.RLIMIT_FSIZE, (len(original) // 2, limit[1]))
                    try:
                        rc = cli.main()
                    except OSError as exc:
                        self.assertIn(exc.errno, (errno.EFBIG, errno.ENOSPC))
                    else:
                        self.assertNotEqual(rc, 0)
                finally:
                    resource.setrlimit(resource.RLIMIT_FSIZE, limit)
                    signal.signal(signal.SIGXFSZ, original_signal)
                self.assertEqual(out.read_bytes(), original)
                self.assertEqual(cli.main(), 0)
                assemble.assert_not_called()
                digest = hashlib.sha256(original).hexdigest()
                self.assertEqual(Path(f"{out}.legacy-{digest}").read_bytes(), original)
                self.assertIsNone(json.loads(out.read_bytes())["results"][0]["passed"])
