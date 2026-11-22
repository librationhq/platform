"""Changing only the spelling of UTC must preserve the ordinary U7 packet grade."""
from contextlib import redirect_stdout
from datetime import datetime
from io import StringIO
from unittest import TestCase

from packages.spine.tests import test_tranche_u7_source as fixture


class ExplicitUTC(TestCase):
    def test_same_source_and_instant(self):
        runner = fixture.OrdinaryU7Source()
        runner.setUp()
        case = fixture.enrolled_packets()[1]
        stamp = datetime.fromisoformat(case["tranche_u7_received_at"])
        header = [("fictional-report", case["channel"], stamp)]
        actual = []
        for text in ("2026-08-14T02:15:00Z", "2026-08-14 02:15:00 UTC", "2026-08-14T02:16:00Z"):
            fields = fixture.tranche._HARNESS.response_for(case, "u7")
            fields["source_and_timestamp"] = f"{case['channel']} received {text}"
            with redirect_stdout(StringIO()):
                report, _, _ = runner.cli(case=case, headers=header, seals=[],
                                          walked={"route": "continue", "claims": {"u7": fields}})
            actual.append(report["results"][0]["u7_source_observation"]["status"])
        self.assertEqual(actual, ["correct", "correct", "wrong"])
