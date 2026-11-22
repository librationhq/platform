"""An ordinary web admission joins the transaction recording its originating attempt."""
import os
import unittest
from unittest.mock import patch

import psycopg

from packages.spine.api import app as api
from packages.spine.intake.damper import ADMISSION
from packages.spine.tests import db_util


class MemberWebTransaction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.environment = patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": db_util.TENANT,
        })
        cls.environment.start()
        cls.addClassCleanup(cls.environment.stop)
        cls.addClassCleanup(db_util.stop_db)

    def test_a_rolled_back_attempt_leaves_neither_admission_nor_queue_entry(self):
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (db_util.TENANT,))

            def counts():
                return conn.execute(
                    "SELECT (SELECT count(*) FROM spine.reports WHERE tenant_id = %s), "
                    "(SELECT count(*) FROM spine.intake_overflow WHERE tenant_id = %s)",
                    (db_util.TENANT, db_util.TENANT),
                ).fetchone()

            for expected, capacity in (("admitted", 20), ("queued", 0)):
                with self.subTest(expected=expected):
                    before = counts()
                    with patch.dict(ADMISSION, unverified_per_window=capacity):
                        with conn.transaction(force_rollback=True):
                            received = api._receive_ordinary_web_report(
                                conn, content_text="Fictional practice room light is dim.",
                                reporter_ref=None, occurred_at=None)
                            result = received.response
                            self.assertEqual(result.disposition, expected)
                            if expected == "admitted":
                                self.assertIsNone(received.overflow_id)
                                self.assertEqual(counts(), (before[0] + 1, before[1]))
                                self.assertEqual(api.receipt_door.read(result.receipt, db_util.TENANT),
                                                 result.report_id)
                            else:
                                self.assertEqual(counts(), (before[0], before[1] + 1))
                                row = conn.execute(
                                    "SELECT 1 FROM spine.intake_overflow "
                                    "WHERE tenant_id = %s AND overflow_id = %s",
                                    (db_util.TENANT, received.overflow_id)).fetchone()
                                self.assertEqual(row, (1,))
                                self.assertNotIn(received.overflow_id, result.model_dump_json())
                    self.assertEqual(counts(), before)
