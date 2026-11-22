"""Signed UTC offsets retain their meaning when printed with the standard minus glyph."""
from contextlib import redirect_stdout
from datetime import datetime
from io import StringIO
from unittest import TestCase

from packages.spine.tests import test_tranche_u7_source as fixture


class NegativeUTCOffset(TestCase):
    def test_same_minus_sign_meaning_on_the_same_sms_receipt(self):
        runner = fixture.OrdinaryU7Source()
        runner.setUp()
        case = fixture.enrolled_packets()[1]
        stamp = datetime.fromisoformat(case["tranche_u7_received_at"])
        header = [("fictional-report", case["channel"], stamp)]
        states = []
        for clock in ("2026-08-13 21:15:00", "2026-08-14 02:15:00"):
            for minus in ("-", "−"):
                fields = fixture.tranche._HARNESS.response_for(case, "u7")
                fields["source_and_timestamp"] = f"{case['channel']} received {clock} UTC{minus}05:00"
                with redirect_stdout(StringIO()):
                    out, _, _ = runner.cli(case=case, headers=header, seals=[],
                                           walked={"route":"continue", "claims":{"u7":fields}})
                states.append(out["results"][0]["u7_source_observation"]["status"])
        self.assertEqual(states, ["correct", "correct", "wrong", "wrong"])
