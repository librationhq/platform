"""Needs PostgreSQL: a model answer holding a code point `jsonb` cannot store abstains and seals."""
import unittest

import psycopg

from packages.spine.tests import db_util
from packages.spine.understand.client import _loads_strict
from packages.spine.understand.runs import record_step

T = db_util.TENANT


class UnstorableTextInAClaim(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))

    def test_the_step_abstains_and_seals(self):
        for escape in (r"\ud800", r"\u0000"):
            with self.subTest(escape):
                card = self.conn.execute(
                    "INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id", (T,)).fetchone()[0]
                answer = _loads_strict('{"rationale": "r", "confidence": 0.8, "affected_entities": [], '
                                       '"suggested_recipient_groups": ["facilities%s"]}' % escape)
                _, claim = record_step(
                    self.conn, tenant_id=T, card_id=str(card), step="u8", model_id="fictional-model",
                    model_version="v1", prompt="p", input_refs=["report:1"], response=answer)
                self.assertEqual(getattr(claim, "cause", None), "invalid_output")
                self.assertEqual(self.conn.execute(
                    "SELECT count(*) FROM spine.ai_runs WHERE card_id = %s", (card,)).fetchone()[0], 1)


if __name__ == "__main__":
    unittest.main()
