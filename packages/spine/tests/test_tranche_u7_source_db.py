"""The tranche can recover a routed U7 through its real report and prose envelope."""
import unittest

import psycopg

from evals.tranche import run_tranche as tranche
from packages.spine.tests import db_util
from packages.spine.tests.test_tranche_u7_source import enrolled_packets
from packages.spine.understand.runs import record_step


class SeatedU7Source(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def test_compare_a_real_report_header_and_its_stored_fictional_claim(self):
        case = enrolled_packets()[0]
        response = tranche._HARNESS.response_for(case, "u7")
        response["source_and_timestamp"] = "member_sms 2026-08-14T02:14:00Z"
        with psycopg.connect(db_util.DSN) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT tenant_id FROM spine.tenants WHERE synthetic LIMIT 1")
                tenant = str(cur.fetchone()[0])
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
                cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id", (tenant,))
                card = str(cur.fetchone()[0])
            tranche.seat_the_case(conn, case, tenant_id=tenant, card_id=card,
                                  received=case[tranche.u7_source.DECLARATION])
            headers = tranche._seated_reports(conn, tenant, card)
            [(report, channel, _)] = headers
            self.assertEqual(channel, "member_web")
            run_id, _ = record_step(
                conn, tenant_id=tenant, card_id=card, step="u7", response=response,
                input_refs=[f"report:{report}"], model_id="corpus-scripted",
                model_version="structural", prompt="Ordinary fictional packet")
            self.assertIsNone(tranche._retained_u7(conn, tenant, card, card))
            stored_run_id, fields = tranche._retained_u7(conn, tenant, card, report)
            self.assertEqual(stored_run_id, str(run_id))
            self.assertEqual(fields["source_and_timestamp"], response["source_and_timestamp"])
            source = tranche.u7_source.observe(case, fields, headers, tranche._HARNESS.CHANNELS)
            self.assertEqual(source["status"], "wrong")
            bad, _ = tranche.grade_case_model(case, {"u7": fields}, source_observation=source)
            self.assertEqual(len(bad), 1, bad)
            self.assertIn("u7.source_and_timestamp", bad[0])
