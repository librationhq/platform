# Attack on pull request 1001 (issue 956): the witness of the clock of a
# report routed to a seat no policy governs.
#
# FINDING, cured (#1194, with #2242): a half-named policy whose acknowledgment
# is TIGHTER than the fallback was loosened to 5 minutes by main.
#
# Fictional campus only; every clock is passed in.
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402

from packages.spine.route import apply as route_apply  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
NOW = datetime(2026, 8, 3, 9, 0, tzinfo=timezone.utc)
CLASS = "access.entrance"
_PROV = Jsonb({"source_document": "attack-1001", "page": 0,
               "ingestion_run": "attack-1001"})


class HalfNamedPolicyOpenTest(unittest.TestCase):
    """A half-named policy keeps its own tighter acknowledgment (#1194)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            cur.execute(
                "SELECT release_id, ontology_release FROM graph.releases "
                "WHERE tenant_id = %s "
                "ORDER BY ratified_at DESC, release_id DESC LIMIT 1", (T1,))
            release, ontology = cur.fetchone()
            tight = {"ack_minutes": {"critical": 2}, "sla_minutes": {}}
            for node, kind, attrs in (
                    ("asset-zz-tight-door", "asset", {}),
                    ("seat-zz-tight-desk", "duty_seat", {}),
                    ("policy-zz-tight-half", "escalation_policy", tight)):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance, attrs) "
                    "VALUES (%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
                    (T1, release, ontology, node, kind, node, _PROV,
                     Jsonb(attrs)))
            for edge_type, src, dst, attrs in (
                    ("route_to", "asset-zz-tight-door", "seat-zz-tight-desk",
                     {"issue_class": CLASS}),
                    ("governed_by", "seat-zz-tight-desk",
                     "policy-zz-tight-half", {})):
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                    "ontology_release, edge_type, src_node, dst_node, "
                    "epistemic_class, provenance, attrs) "
                    "VALUES (%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
                    (T1, release, ontology, edge_type, src, dst, _PROV,
                     Jsonb(attrs)))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def test_a_half_named_policy_never_LOOSENS_its_own_named_acknowledgment(self):
        """Regression for #1194 (cured with #2242): `_clocks` keeps a named
        acknowledgment that is tighter than the fallback when the policy names
        no resolution clock for the urgency, rather than loosening 2 minutes to
        the 5-minute ungoverned fallback."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s, 'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        route_apply.route_card(self.conn, tenant_id=T1, card_id=card,
                               issue_class=CLASS,
                               entities=["asset-zz-tight-door"],
                               urgency="critical",
                               calendar_window="business_hours", now=NOW)
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s "
                        "AND literal = 'route.resolved'", (T1, card))
            payload = cur.fetchone()[0]
        self.assertLessEqual(
            datetime.fromisoformat(payload["ack_deadline"]) - NOW,
            timedelta(minutes=2),
            "the policy's own 2-minute acknowledgment was loosened")


if __name__ == "__main__":
    unittest.main()
