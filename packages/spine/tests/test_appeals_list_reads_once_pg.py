"""PostgreSQL 18 witness: what the appeals list reads for one open contest.

  1. a contest looks up its own card's reports, not every report of the campus
     (`appeal._emergency_card_uuid_sql` has to enter the index under row
     security);
  2. what the list says of each contest and each seat is what the answer's own
     check (`appeal._contests`) says: every kind of act, sealed and staged,
     before and after her contest, and a quarantined one.

The statement is the one the shipped read sends, planned on its connection, in
its role, with its parameters. Rows are counted, never time.

Fictional data only.
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import appeal  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

WIDE = "00000000-0000-4000-8000-0000000651a3"
SEATS = ("dean-rivera", "ops-lead", "r-okafor", "seat-a", "seat-b")


def _conn(tenant, role=None):
    dsn = make_conninfo(db_util.DSN, options=f"-c role={role}") if role else db_util.DSN
    conn = psycopg.connect(dsn, autocommit=True)
    conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
    return conn


class _Sent(psycopg.Cursor):
    """Keeps the list's own statement as it was sent."""
    seen: list = []

    def execute(self, query, params=None, **kw):
        if isinstance(query, str) and "FROM spine.appeals a" in query:
            self.seen.append((query, params))
        return super().execute(query, params, **kw)


def _looked(plan, table):
    """The rows a plan's scans of `table` looked at: kept and thrown away."""
    looked, nodes = 0, [plan]
    while nodes:
        node = nodes.pop()
        nodes += node.get("Plans", [])
        if node.get("Relation Name") == table:
            looked += node["Actual Loops"] * (
                node["Actual Rows"] + node.get("Rows Removed by Filter", 0)
                + node.get("Rows Removed by Index Recheck", 0))
    return round(looked)


class TheListReadsOnce(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def _campus(self, tenant, slug):
        db = _conn(tenant)
        self.addCleanup(db.close)
        db.execute("INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                   "synthetic) VALUES (%s, %s, 'Fictional College', true)",
                   (tenant, slug))
        for handle in SEATS:
            db.execute("INSERT INTO spine.operators (tenant_id, handle, "
                       "display_name, password_hash) VALUES (%s, %s, %s, "
                       "crypt('fictional', gen_salt('bf', 4)))",
                       (tenant, handle, handle))
        db.execute("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                   "VALUES (%s, 'ops-lead') ON CONFLICT (tenant_id) DO UPDATE "
                   "SET contact_ref = 'ops-lead'", (tenant,))
        return db

    def _card(self, db, tenant):
        card = db.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                          "(%s, 'received') RETURNING card_id::text",
                          (tenant,)).fetchone()[0]
        report = db.execute(
            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
            "verification_tier, content_text, provenance, intake_priority, "
            "received_at) VALUES (%s, %s, 'member_web', 'unverified', "
            "'Fictional report.', '{}', 'normal', now()) "
            "RETURNING report_id::text", (tenant, card)).fetchone()[0]
        return card, report

    def _act(self, db, tenant, card, literal, ref, **payload):
        return db.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, %s, %s) RETURNING staging_id::text",
            (tenant, card, literal, json.dumps(
                {**payload, "_actor": {"type": "human", "ref": ref}}))
        ).fetchone()[0]

    def _contest(self, tenant, report):
        with _conn(tenant, "spine_app") as app:
            return appeal.open_appeal(app, tenant_id=tenant, by=None,
                                      words="Nobody told me why.",
                                      report_id=report)["appeal_id"]

    def _list(self, tenant, seat):
        """The list as the seat reads it, and its statement's plan as it ran."""
        with _conn(tenant, "spine_app") as app:
            app.cursor_factory, _Sent.seen = _Sent, []
            listed = appeal.open_appeals(app, tenant_id=tenant, seat=seat)
            app.cursor_factory = psycopg.Cursor
            (query, params), = _Sent.seen
            plan = psycopg.ClientCursor(app).execute(
                "EXPLAIN (ANALYZE, TIMING OFF, FORMAT JSON) " + query,
                params).fetchone()[0][0]["Plan"]
        return {row["appeal_id"]: row for row in listed}, plan

    def test_a_contest_looks_up_its_own_reports(self):
        db = self._campus(WIDE, "list-reads-its-card")
        reports = [row[0] for row in db.execute(
            "WITH c AS (INSERT INTO spine.cards (tenant_id, base) "
            "SELECT %(t)s, 'received' FROM generate_series(1, 600) "
            "RETURNING card_id) INSERT INTO spine.reports (tenant_id, "
            "card_id, source_channel, verification_tier, content_text, "
            "provenance, intake_priority, received_at) SELECT %(t)s, card_id, "
            "'member_web', 'unverified', 'Fictional report.', '{}', 'normal', "
            "now() FROM c RETURNING report_id::text", {"t": WIDE})]
        opened = [self._contest(WIDE, report) for report in reports[-3:]]
        db.execute("ANALYZE spine.cards, spine.reports, spine.appeals")
        listed, plan = self._list(WIDE, "dean-rivera")
        self.assertEqual(set(listed), set(opened))
        looked = _looked(plan, "reports")
        self.assertLess(
            looked, len(reports), f"three contests looked at {looked} reports "
            f"of a campus of {len(reports)}: the emergency card's id does not "
            "enter the index")

    def test_the_list_says_what_the_answer_says(self):
        tenant = db_util.TENANT
        db = _conn(tenant)
        self.addCleanup(db.close)
        card, report = self._card(db, tenant)
        other, other_report = self._card(db, tenant)
        # sealed before her contest: an act, and an assignment that names a seat
        self._act(db, tenant, card, "claim.ratified", "dean-rivera")
        self._act(db, tenant, other, "assign.assigned", "worker-seat",
                  assignee="ops-lead", assignment_id=card)
        fold_staging(db, tenant_id=tenant)
        # staged before it and not folded: an act; and one the fold set aside
        self._act(db, tenant, other, "claim.ratified", "r-okafor")
        aside = self._act(db, tenant, card, "claim.ratified", "seat-a")
        db.execute("INSERT INTO spine.staging_quarantine (tenant_id, "
                   "staging_row, reason) VALUES (%s, %s, 'fictional')",
                   (tenant, json.dumps({"staging_id": aside})))
        db.execute("UPDATE spine.event_staging SET folded = true WHERE "
                   "staging_id = %s", (aside,))
        # the clock over her waiting report, answered by a named seat
        db.execute("INSERT INTO spine.escalation_tasks (tenant_id, card_id, "
                   "kind, resolved_at, resolved_by, resolution_note) VALUES "
                   "(%s, %s, 'card_waiting_triage_review', now(), 'seat-b', "
                   "'fictional')", (tenant, card))
        opened = {self._contest(tenant, report): card,
                  self._contest(tenant, other_report): other}
        # after her contest: no seat is contested for this one
        self._act(db, tenant, card, "claim.ratified", "ops-lead")
        said = {}
        for sealed in (False, True):
            if sealed:
                fold_staging(db, tenant_id=tenant)
            for seat in SEATS:
                listed, _ = self._list(tenant, seat)
                for appeal_id, its_card in opened.items():
                    since = db.execute("SELECT created_at FROM spine.appeals "
                                       "WHERE appeal_id = %s", (appeal_id,)
                                       ).fetchone()[0]
                    with _conn(tenant, "spine_app") as app, app.cursor() as cur:
                        want = appeal._contests(cur, tenant, its_card, since,
                                                seat, appeal_id)
                    got = listed[appeal_id]["this_seat"]["code"] == "contested"
                    said[sealed, seat, its_card == card] = got
                    self.assertIs(got, want, (sealed, seat, its_card == card))
        contested = {(seat, mine) for (_, seat, mine), yes in said.items() if yes}
        self.assertEqual(
            contested, {("dean-rivera", True), ("seat-b", True),
                        ("ops-lead", False), ("r-okafor", False)},
            "fixture: every kind of act must name a seat, and only it")


if __name__ == "__main__":
    unittest.main()
