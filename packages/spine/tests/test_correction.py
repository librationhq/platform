"""harm_correction piece B — CORRECTIONS ARE EVENTS, NEVER EDITS (§5.6).

A real card is walked so a real event exists to correct; issue_correction
appends a `correction.issued` that points back at it, and it folds into
the sealed chain like any other event. The corrected event is never
touched.
"""
import pathlib, sys, unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import psycopg  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.correction import issue_correction  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T = db_util.TENANT
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
RELEASE = "correction-graph/v1"


class Correction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (piece B)',"
                "'2026-08-10','the confession campus') ON CONFLICT DO NOTHING",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING",
                (T, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"corr"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class,"
                " provenance) VALUES (%s,%s,%s,'space-corr-1','space',"
                "'Confession Hall','asserted_fact','{\"source_document\":"
                "\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                (T, RELEASE, cls.ontology))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    _n = 0

    def _a_sealed_notice_event(self):
        """Walk a card so a real notice.approved event exists to correct."""
        type(self)._n += 1
        ref = f"corr-{self._n:03d}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,'space-corr-1','residence',"
                "%s,'sis.housing',%s,%s)",
                (T, ref, NOW - timedelta(days=30), NOW - timedelta(hours=1),
                 NOW))
        d = assess_and_draft(self.conn, tenant_id=T, card_id=card,
                             entities=["space-corr-1"], owner_ref="ops-lead",
                             now=NOW)
        record_approval(self.conn, tenant_id=T, notice_id=d["notice_id"],
                        approver_ref="dean-rivera",
                        reason="the outage affects Confession Hall")
        fold_staging(self.conn, tenant_id=T)
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id FROM spine.events WHERE card_id=%s "
                        "AND literal='notice.approved'", (card,))
            return card, str(cur.fetchone()[0]), ref

    def test_a_correction_points_BACK_and_leaves_the_original_UNTOUCHED(self):
        card, ev, ref = self._a_sealed_notice_event()
        with self.conn.cursor() as cur:
            cur.execute("SELECT row_hash FROM spine.events WHERE event_id=%s",
                        (ev,))
            before = cur.fetchone()[0]
            cur.execute("SELECT notice_id FROM spine.notices WHERE "
                        "card_id=%s LIMIT 1", (card,))
            notice = str(cur.fetchone()[0])
        is_harm = issue_correction(
            self.conn, tenant_id=T, card_id=card, corrects_event_id=ev,
            reason="the room range was wrong; residents were misdirected",
            actor_ref="dean-rivera",
            harmed_recipients=[ref], corrects_notice_id=notice)
        self.assertTrue(is_harm, "naming harmed people IS the classing")
        fold_staging(self.conn, tenant_id=T)
        with self.conn.cursor() as cur:
            cur.execute("SELECT row_hash FROM spine.events WHERE event_id=%s",
                        (ev,))
            self.assertEqual(cur.fetchone()[0], before,
                             "corrections are EVENTS — the original event "
                             "must be byte-identical after")
            cur.execute(
                "SELECT actor_type, actor_ref, payload FROM spine.events "
                "WHERE card_id=%s AND literal='correction.issued'", (card,))
            atype, aref, payload = cur.fetchone()
            self.assertEqual((atype, aref), ("human", "dean-rivera"))
            self.assertEqual(payload["corrects_event_id"], ev)
            self.assertEqual(payload["harmed_recipients"], [ref])

    def test_a_correction_with_no_harmed_people_is_not_a_harm_correction(self):
        card, ev, ref = self._a_sealed_notice_event()
        is_harm = issue_correction(
            self.conn, tenant_id=T, card_id=card, corrects_event_id=ev,
            reason="a typo in the building name", actor_ref="ops-lead")
        self.assertFalse(is_harm)

    def test_an_anonymous_or_reasonless_correction_is_refused(self):
        card, ev, ref = self._a_sealed_notice_event()
        with self.assertRaises(ValueError):
            issue_correction(self.conn, tenant_id=T, card_id=card,
                             corrects_event_id=ev, reason="x", actor_ref=" ")
        with self.assertRaises(ValueError):
            issue_correction(self.conn, tenant_id=T, card_id=card,
                             corrects_event_id=ev, reason="", actor_ref="d")

    def test_naming_harmed_people_with_only_empty_refs_FAILS_LOUD(self):
        """The safety floor never fails quiet: a caller who named harmed
        people but handed empty refs is refused, not silently declassed
        to a routine correction (the door's R3)."""
        card, ev, ref = self._a_sealed_notice_event()
        with self.assertRaises(ValueError):
            issue_correction(self.conn, tenant_id=T, card_id=card,
                             corrects_event_id=ev, reason="who was harmed?",
                             actor_ref="dean-rivera",
                             harmed_recipients=["", "  "])

    def test_corrects_notice_id_binds_the_corrected_notice(self):
        """C1's dependency: a harm_correction records WHICH notice's
        guidance it corrects, so the re-notify can borrow that notice's
        release. A real notice on the card binds; the payload carries it."""
        card, ev, ref = self._a_sealed_notice_event()
        with self.conn.cursor() as cur:
            cur.execute("SELECT notice_id FROM spine.notices WHERE "
                        "card_id=%s LIMIT 1", (card,))
            notice = str(cur.fetchone()[0])
        issue_correction(
            self.conn, tenant_id=T, card_id=card, corrects_event_id=ev,
            reason="the guidance in this notice harmed residents",
            actor_ref="dean-rivera", harmed_recipients=[ref],
            corrects_notice_id=notice)
        fold_staging(self.conn, tenant_id=T)
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.events WHERE card_id=%s "
                        "AND literal='correction.issued'", (card,))
            self.assertEqual(cur.fetchone()[0]["corrects_notice_id"], notice)

    def test_corrects_notice_id_of_a_nonexistent_notice_is_refused(self):
        card, ev, ref = self._a_sealed_notice_event()
        with self.assertRaises(ValueError):
            issue_correction(
                self.conn, tenant_id=T, card_id=card, corrects_event_id=ev,
                reason="pointing at a notice that never was",
                actor_ref="dean-rivera",
                corrects_notice_id="00000000-0000-4000-8000-000000000000")

    def test_a_correction_of_a_nonexistent_event_is_refused(self):
        card, _, ref = self._a_sealed_notice_event()
        with self.assertRaises(ValueError):
            issue_correction(
                self.conn, tenant_id=T, card_id=card,
                corrects_event_id="00000000-0000-4000-8000-000000000000",
                reason="correcting the void", actor_ref="dean-rivera")


if __name__ == "__main__":
    unittest.main()
