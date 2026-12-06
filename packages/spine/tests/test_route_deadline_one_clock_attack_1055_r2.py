# Issue 1055 · the attack, confirm round: a STARTED worker's stale organ
# reads the wall clock once, when the organ STARTS, and the routed arm runs
# last of the organ's first four arms. A routed card whose sealed deadline
# passes while the organ's earlier arms are still running is compared with
# the clock read before it passed.
#
# On main the routed arm compared the sealed deadline with the database's
# clock at the moment its own statement ran, so that card was escalated, and
# its page sent, by that beat. With the change the started sweep reads the
# host's wall clock when the organ starts (`worker.beat`, the stale organ's
# `datetime.now(timezone.utc)`), before the approval, waiting-card and
# assignment arms run, so the same card waits one more beat (the 30-second
# cadence plus the next beat's run up to its sweep) before the on-call is
# paged. Round one's cure moved the read from the beat's start to the
# organ's start; the gap is narrower, and it is the same gap.
#
# The construction holds the state open by itself, never by the machine's
# speed: a second session holds the row of a card nobody has moved (born
# five hours ago, so the waiting-card arm must mark it), as a concurrent act
# on that card would. The started beat routes a card with a one-minute
# window, then its stale organ starts and blocks in the waiting-card arm on
# that row (the task's key on the card, or the card's waiting axis, waits on
# it). The test confirms, from the database, that the organ is blocked
# there while the database's clock is still before the sealed deadline; it
# releases the row only once the database's clock is past the deadline.
# When the routed arm runs, the deadline has passed on every clock the
# process has.
#
# Fictional data only; every tenant is a fresh fictional campus.
import os
import pathlib
import sys
import threading
import time
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage.ratify import ratify  # noqa: E402

SEAT = "tomas-adeyemi-1055"
PW = "meridian-sandbox"
ONCALL = "oncall-attack-r2-1055"
CLASS = "access.entrance"
ASSET = "asset-zz-b1055-west-lift"
DESK = "seat-zz-b1055-lift-desk"
POLICY = "policy-zz-b1055-lift"
BAND = "urgent"
ROUTED_KIND = "card_waiting_owner_assigned"
#: Bounds on each wait, so a construction that does not hold fails loudly
#: instead of hanging. They decide nothing about the property.
BLOCK_WAIT_S = 50
PASS_WAIT_S = 120

_PROV = Jsonb({"source_document": "issue-1055-attack-r2", "page": 0,
               "ingestion_run": "issue-1055-attack-r2"})


def _after_hours(_moment):
    return "after_hours"


class StartedSweepReadsItsClockBeforeTheRoutedArm(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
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
        policy whose window for the band is one minute."""
        n = uuid.uuid4().hex[:12]
        self.tenant = str(uuid.UUID(f"00000000-0000-4000-8000-{n}"))
        release = f"zz-attack-r2-1055-{n}/v1"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, 'Attack campus 1055 r2', true)",
                (self.tenant, f"zz-attack-r2-1055-{n}"))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (self.tenant,))
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', "
                "'issue-1055-attack-r2', '2026-08-01', 'fictional')",
                (release,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,'{}')",
                (self.tenant, release, self.ontology))
            for node_id, node_type, attrs in (
                    (ASSET, "asset", {}),
                    (DESK, "duty_seat", {}),
                    (POLICY, "escalation_policy",
                     {"ack_minutes": {BAND: 1}, "sla_minutes": {BAND: 240}})):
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
                "(%s, %s, 'Tomas Adeyemi', crypt(%s, gen_salt('bf')))",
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

    def test_a_STARTED_sweep_escalates_a_routed_card_whose_window_passed_while_its_earlier_arms_ran(self):  # noqa: E501
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s, 'triage_review') RETURNING card_id",
                        (self.tenant,))
            card = str(cur.fetchone()[0])
            # A card nobody has moved, born five hours ago: the waiting-card
            # arm (240 minutes) must mark it on this beat.
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s, 'received') RETURNING card_id", (self.tenant,))
            waiting = str(cur.fetchone()[0])
            cur.execute("UPDATE spine.cards SET created_at = now() - "
                        "make_interval(mins => 300) WHERE tenant_id = %s "
                        "AND card_id = %s", (self.tenant, waiting))
        ratify(self.conn, tenant_id=self.tenant, card_id=card,
               issue_class=CLASS, entity_ref=ASSET, urgency=BAND,
               safety_adjacent=False, actor_ref=SEAT,
               reason="the west lift door will not open")

        # The concurrent act: a second session holds the waiting card's row.
        holder = psycopg.connect(db_util.DSN)
        holder.execute("SELECT set_config('app.tenant_id', %s, true)",
                       (self.tenant,))
        holder.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                       "AND card_id = %s FOR UPDATE", (self.tenant, waiting))
        holder_pid = holder.info.backend_pid
        worker_pid = self.conn.info.backend_pid
        seen: dict = {}

        def release_once_the_deadline_has_passed():
            try:
                with psycopg.connect(db_util.DSN, autocommit=True) as m:
                    end = time.monotonic() + BLOCK_WAIT_S
                    while True:
                        blocked, at, query = m.execute(
                            "SELECT %s = ANY(pg_blocking_pids(%s)), "
                            "  clock_timestamp(), (SELECT query FROM "
                            "  pg_stat_activity WHERE pid = %s)",
                            (holder_pid, worker_pid, worker_pid)).fetchone()
                        if blocked or time.monotonic() > end:
                            break
                        time.sleep(0.02)
                    seen["blocked"], seen["blocked_at"] = blocked, at
                    seen["query"] = query
                    if not blocked:
                        return
                    row = m.execute(
                        "SELECT (payload->>'ack_deadline')::timestamptz "
                        "FROM spine.event_staging WHERE tenant_id = %s "
                        "AND card_id = %s AND literal = 'route.resolved'",
                        (self.tenant, card)).fetchone()
                    if row is None:
                        return
                    seen["deadline"] = deadline = row[0]
                    end = time.monotonic() + PASS_WAIT_S
                    while not m.execute("SELECT clock_timestamp() > %s",
                                        (deadline,)).fetchone()[0]:
                        if time.monotonic() > end:
                            return
                        time.sleep(0.05)
                    seen["released_at"] = m.execute(
                        "SELECT clock_timestamp()").fetchone()[0]
            finally:
                holder.rollback()
                holder.close()

        releaser = threading.Thread(
            target=release_once_the_deadline_has_passed)
        releaser.start()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (self.tenant,))
        try:
            out = worker.beat(self.conn, tenant_id=self.tenant,
                              window_at=_after_hours)
        finally:
            releaser.join(PASS_WAIT_S + BLOCK_WAIT_S + 10)
        self.assertFalse(releaser.is_alive(), "the releasing session hung")

        # The construction held: the stale organ was blocked in its
        # waiting-card arm while the database's clock was still before the
        # sealed deadline, and was released only after it.
        self.assertTrue(seen.get("blocked"),
                        f"the beat never waited on the held row: {seen}")
        # The waiting-card arm's two writes (`escalation.open_task`): the
        # task row, whose key on the card waits on the held row, or the axis.
        self.assertTrue((seen.get("query") or "").startswith((
            "INSERT INTO spine.escalation_tasks",
            "UPDATE spine.cards SET stale_pending")),
            f"the beat waited somewhere other than the waiting-card arm: "
            f"{seen}")
        self.assertIn("deadline", seen, "the card was not routed before the "
                      f"stale organ ran: {seen}")
        self.assertLess(seen["blocked_at"], seen["deadline"],
                        "the stale organ started after the deadline: the "
                        "construction did not hold")
        self.assertIn("released_at", seen,
                      "the database's clock never passed the deadline")
        self.assertGreater(seen["released_at"], seen["deadline"])
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(out["ratified"]["routed"], 1, out["ratified"])
        self.assertEqual(out["stale"]["card_tasks"], 1, out["stale"])

        with self.subTest("the sweep escalated the card on the beat its "
                          "window passed in"):
            self.assertEqual(out["stale"]["routed_tasks"], 1, out["stale"])
        with self.subTest("the on-call was paged about it on that beat"):
            self.assertEqual(self._pages(card), [ROUTED_KIND], out["page"])


if __name__ == "__main__":
    unittest.main()
