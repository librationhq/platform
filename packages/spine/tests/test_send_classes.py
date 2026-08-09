"""Q-20 (seeded as ruled, card 9 2026-08-09) — THE SIX ARE NAMED."""
import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import psycopg  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

SIX = ["administrative_required", "community_notice", "emergency_alert",
       "health_advisory", "safety_notice", "service_disruption"]


class SendClasses(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def test_exactly_the_ruled_six_with_honest_seeding(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT class, ratified_by FROM spine.send_classes "
                        "ORDER BY class")
            rows = cur.fetchall()
        self.assertEqual([r[0] for r in rows], SIX,
                         "exactly the founder's ruled six, no more, no less")
        for cls_, by in rows:
            self.assertIn("SEED AWAITING RATIFICATION (Q-20 topic axis", by)
            self.assertIn("orthogonal re-rule 2026-08-09", by,
                          f"{cls_} must carry the honest re-rule record")


if __name__ == "__main__":
    unittest.main()
