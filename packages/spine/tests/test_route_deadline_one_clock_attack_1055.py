# Issue 1055 · the attack, round one: a STARTED worker's beat reads its clock
# once, at its start, and the stale sweep now compares a routed card's sealed
# deadline with that reading, not with the clock at the moment it sweeps.
#
# A started worker passes no clock: `worker.beat` reads the wall clock once,
# first (`now = now or datetime.now(timezone.utc)`), and the stale organ runs
# near the end of the beat, after the understanding, dispatch and routing
# organs. On main the routed arm compared the sealed deadline with the
# database's clock at the moment it ran, so a deadline that passed while the
# beat was running was escalated, and its page sent, by that beat. With the
# change it is compared with the clock the beat read at its start, so the
# same card waits one more beat (the 30-second cadence plus the next beat's
# run up to its sweep) before the on-call is paged.
#
# The construction holds the state open by itself, never by the machine's
# speed: the campus's window for the band is zero minutes, so routing seals
# the deadline at the beat's own clock; the campus window seam, which the
# routing organ calls before it routes, returns only once the database's
# clock is past the beat's clock. When the sweep runs, the deadline has
# passed on every clock the process has.
#
# Fictional data only; every tenant is a fresh fictional campus.
import os
import pathlib
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage.ratify import ratify  # noqa: E402

SEAT = "rhea-okonkwo-1055"
PW = "meridian-sandbox"
ONCALL = "oncall-attack-1055"
CLASS = "access.entrance"
ASSET = "asset-zz-a1055-east-ramp"
DESK = "seat-zz-a1055-ramp-desk"
POLICY = "policy-zz-a1055-ramp"
BAND = "urgent"
ROUTED_KIND = "card_waiting_owner_assigned"

_PROV = Jsonb({"source_document": "issue-1055-attack", "page": 0,
               "ingestion_run": "issue-1055-attack"})


class StartedBeatSweepsOnItsOwnClock(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (db_util.TENANT,))
            cur.execute(
                "SELECT ontology_release FROM graph.releases "
                "WHERE tenant_id = %s "
                "ORDER BY ratified_at DESC, release_id DESC LIMIT 1",
                (db_util.TENANT,))
            cls.ontology = cur.fetchone()[0]

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def setUp(self):
        """A fictional campus of its own: one asset, one duty seat, one
        policy whose window for the band is zero minutes."""
        n = uuid.uuid4().hex[:12]
        self.tenant = str(uuid.UUID(f"00000000-0000-4000-8000-{n}"))
        release = f"zz-attack-1055-{n}/v1"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, 'Attack campus 1055', true)",
                (self.tenant, f"zz-attack-1055-{n}"))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (self.tenant,))
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', "
                "'issue-1055-attack', '2026-08-01', 'fictional')",
                (release,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,'{}')",
                (self.tenant, release, self.ontology))
            for node_id, node_type, attrs in (
                    (ASSET, "asset", {}),
                    (DESK, "duty_seat", {}),
                    (POLICY, "escalation_policy",
                     {"ack_minutes": {BAND: 0}, "sla_minutes": {BAND: 240}})):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance, attrs) VALUES "
                    "(%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
                    (self.tenant, release, self.ontology, node_id,
                     node_type, node_id, _PROV, Jsonb(attrs)))
            for edge_type, src, dst, attrs in (
                    ("route_to", ASSET, DESK, {"issue_class": CLASS}),
                    ("governed_by", DESK, POLICY, {})):
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                    "ontology_release, edge_type, src_node, dst_node, "
                    "epistemic_class, provenance, attrs) VALUES "
                    "(%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
                    (self.tenant, release, self.ontology, edge_type, src,
                     dst, _PROV, Jsonb(attrs)))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES "
                "(%s, %s, 'Rhea Okonkwo', crypt(%s, gen_salt('bf')))",
                (self.tenant, SEAT, PW))
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s, %s)", (self.tenant, ONCALL))

    def _pages(self, card):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT t.kind FROM spine.pages p "
                "JOIN spine.escalation_tasks t ON t.tenant_id = p.tenant_id "
                "  AND t.task_id = p.subject_id "
                "WHERE p.tenant_id = %s AND p.card_id = %s "
                "  AND p.subject_kind = 'escalation_task'",
                (self.tenant, card))
            return [k for (k,) in cur.fetchall()]

    def test_a_STARTED_beat_escalates_a_routed_card_whose_window_has_passed_when_its_sweep_runs(self):  # noqa: E501
        """A started beat (no clock passed in) routes a card; by the time
        its stale organ runs, the card's sealed deadline has passed on the
        database's clock and on the wall clock. The sweep must escalate it
        and the page lane page the on-call on THAT beat, as on main; with
        the change it waits for the next beat (`escalation.py`, the routed
        arm's `r.ack_deadline < coalesce(%s::timestamptz, now())`, fed the
        beat's start-of-beat clock by `worker.beat`)."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s, 'triage_review') RETURNING card_id",
                        (self.tenant,))
            card = str(cur.fetchone()[0])
        ratify(self.conn, tenant_id=self.tenant, card_id=card,
               issue_class=CLASS, entity_ref=ASSET, urgency=BAND,
               safety_adjacent=False, actor_ref=SEAT,
               reason="the east ramp door will not open")
        beat_clock = []

        def campus_window(moment):
            """Always after hours. The first call (the routing organ's, with
            the beat's own clock) returns only once the database's clock is
            past that clock."""
            if not beat_clock:
                beat_clock.append(moment)
                with self.conn.cursor() as cur:
                    for _ in range(200000):
                        cur.execute("SELECT now() > %s", (moment,))
                        if cur.fetchone()[0]:
                            break
                    cur.execute("SELECT now() > %s", (moment,))
                    self.assertTrue(cur.fetchone()[0],
                                    "the database's clock never passed the "
                                    "beat's: the construction did not hold")
            return "after_hours"

        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (self.tenant,))
        out = worker.beat(self.conn, tenant_id=self.tenant,
                          window_at=campus_window)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(out["ratified"]["routed"], 1, out["ratified"])
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT (payload->>'ack_deadline')::timestamptz, "
                "  (payload->>'ack_deadline')::timestamptz < now() "
                "FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = %s AND literal = 'route.resolved'",
                (self.tenant, card))
            [(deadline, passed)] = cur.fetchall()
        self.assertEqual(deadline, beat_clock[0],
                         "the zero-minute window did not seal the deadline "
                         "at the beat's own clock")
        self.assertTrue(passed)
        with self.subTest("the sweep escalated the card on the beat its "
                          "window passed in"):
            self.assertEqual(out["stale"]["routed_tasks"], 1, out["stale"])
        with self.subTest("the on-call was paged on that beat"):
            self.assertEqual(out["page"]["pages_sent"], 1, out["page"])
            self.assertEqual(self._pages(card), [ROUTED_KIND])


if __name__ == "__main__":
    unittest.main()
