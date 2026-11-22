"""An interrupted ordinary tranche must still complete each unsealed case once."""
import hashlib
import json
import os
from contextlib import redirect_stdout
from datetime import datetime
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import MagicMock, patch

from evals.tranche import run_tranche as tranche


class ShippedPacketContinuation(TestCase):
    def test_existing_packet_checkpoint_completes_only_the_remaining_cases(self):
        cases = tranche.load_cases(["packet_blanks.json"])
        first, *remaining = cases
        prior = {"id": first["id"], "classes": first["classes"], "route": "continue", "passed": True,
                 "disagreements": [], "carried": [], "spend_total_usd": 0}
        original = (json.dumps({"results": [prior]}, indent=2) + "\r\n").encode()
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "run.json"
            path.write_bytes(original)
            conn = MagicMock()
            cursor = conn.cursor.return_value.__enter__.return_value
            cursor.fetchone.side_effect = [("tenant",), *((case["id"],) for case in remaining), ("tenant",)]
            cursor.fetchall.side_effect = [
                [(case["id"], case["channel"], datetime.fromisoformat(case["tranche_u7_received_at"]))]
                for case in remaining if "tranche_u7_received_at" in case]
            answers = [{"route": "continue", "claims": {"u7": tranche._HARNESS.response_for(case, "u7")}}
                       for case in remaining]
            with (patch.dict(os.environ, TRANCHE_OUT=str(path), TRANCHE_FILES="packet_blanks.json",
                             SPINE_DATABASE_URL="fictional-unused"),
                  patch.object(tranche.psycopg, "connect", return_value=conn),
                  patch.object(tranche, "route_in_force", return_value=MagicMock()),
                  patch.object(tranche, "wait_out_open_breaker"),
                  patch.object(tranche.worker, "assemble_understanding", return_value=MagicMock()) as assemble,
                  patch.object(tranche, "seat_the_case") as seat,
                  patch.object(tranche, "graph_release_in_force", return_value="fictional-graph"),
                  patch.object(tranche, "understand_and_route", side_effect=answers) as walk,
                  patch.object(tranche.spend, "spend_this_month_usd", return_value=0), redirect_stdout(StringIO())):
                self.assertEqual(tranche.main(), 0)
                out = json.loads(path.read_bytes())
                self.assertEqual([row["id"] for row in out["results"]], [case["id"] for case in cases])
                self.assertEqual([call.args[1] for call in seat.call_args_list], remaining)
                self.assertEqual(tranche.main(), 0)
                self.assertEqual(json.loads(path.read_bytes())["results"], out["results"])
                self.assertEqual(assemble.call_count, len(remaining))
                self.assertEqual(walk.call_count, len(remaining))
            archives = list(path.parent.glob("*.legacy-*"))
            if "tranche_u7_received_at" in first:
                self.assertEqual([item.read_bytes() for item in archives], [original])
                self.assertEqual(out["results"][0]["u7_legacy_checkpoint_sha256"], hashlib.sha256(original).hexdigest())
                self.assertIsNone(out["results"][0]["passed"])
            else:
                self.assertEqual(archives, [])
                self.assertEqual(out["results"][0], prior)
                self.assertNotIn("u7_source", out)
