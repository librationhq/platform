"""Database smoke and RLS/queue-cap witnesses for tools/ac5_collector.py. #577 owns timed qualification."""

import os
import unittest
from unittest.mock import patch

import psycopg
from psycopg.conninfo import make_conninfo

from packages.spine.console.queue import read_queue
from packages.spine.tests import db_util
from tools import ac5_collector as collector, ac5_qualification as qualifier

APP_LOGIN = "ac5_collector_app_login"
APP_PASSWORD = "ac5-fictional-app-login"


def _make_app_login(cls):
    with psycopg.connect(db_util.DSN, autocommit=True) as owner:
        owner.execute("DROP ROLE IF EXISTS " + APP_LOGIN)
        owner.execute(
            "CREATE ROLE " + APP_LOGIN + " LOGIN PASSWORD '" + APP_PASSWORD
            + "' NOSUPERUSER NOBYPASSRLS NOINHERIT NOCREATEDB NOCREATEROLE NOREPLICATION"
        )
        owner.execute("GRANT spine_app, spine_console_reader TO " + APP_LOGIN)
    cls.addClassCleanup(_drop_app_login)
    cls.app_dsn = make_conninfo(
        db_util.DSN, user=APP_LOGIN, password=APP_PASSWORD, options="-c role=spine_app",
    )


def _drop_app_login():
    db_util.stop_db()
    admin = db_util.DSN.rsplit("/", 1)[0] + "/template1"
    with psycopg.connect(admin, autocommit=True) as conn:
        conn.execute("DROP ROLE IF EXISTS " + APP_LOGIN)


class CollectorDatabase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        _make_app_login(cls)

    def _assert_non_superuser_spine_app(self):
        with psycopg.connect(self.app_dsn, autocommit=True) as conn:
            who = conn.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = session_user"
            ).fetchone()
        self.assertEqual(who, ("spine_app", False, False))

    def _open_queue_total(self, tenant_id):
        with psycopg.connect(self.app_dsn, autocommit=True) as conn:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            return read_queue(conn, tenant_id=tenant_id).total

    def _seed_open_cards(self, tenant_id, count, *, start=0):
        card_ids = []
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
                for idx in range(start, start + count):
                    cur.execute(
                        "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triage_review') RETURNING card_id",
                        (tenant_id,),
                    )
                    card_id = cur.fetchone()[0]
                    card_ids.append(card_id)
                    cur.execute(
                        "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                        "verification_tier, content_text, provenance, intake_priority, received_at) "
                        "VALUES (%s, %s, 'member_web', 'unverified', %s, '{}', 'tripwire_lexicon', "
                        "now() - interval '1 hour')",
                        (tenant_id, card_id, f"Fictional pre-existing open card {idx}."),
                    )
        return card_ids

    def _close_seeded_cards(self, tenant_id, card_ids):
        if not card_ids:
            return
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
                cur.execute(
                    "UPDATE spine.cards SET base = 'closed_not_campus' "
                    "WHERE tenant_id = %s AND card_id = ANY(%s)",
                    (tenant_id, card_ids),
                )

    def test_both_public_routes_see_all_five_fictional_provider_conditions(self):
        self._assert_non_superuser_spine_app()
        cases = {fixture.key: fixture for fixture in qualifier.fixtures()}
        roster = tuple(cases[key] for key in (
            "first_failure-001", "breaker_blocked-002", "model_refusal-001",
            "http_failure-003", "failed_probe-001",
        ))
        with patch.dict(os.environ, {
            "SPINE_DATABASE_URL": self.app_dsn,
            "SPINE_TENANT_ID": db_util.TENANT,
        }):
            run = collector.collect_database_run(
                "fictional-db-smoke", taxonomy_release="issue-taxonomy/v0",
                pace_seconds=0.0, roster=roster,
            )
        self.assertEqual(len(run.observations), len(roster))
        for fixture, row in zip(roster, run.observations, strict=True):
            self.assertIsNone(qualifier.check_case(fixture, row), (fixture.key, row))
            expected = "native_refusal" if fixture.group == "model_refusal" else "outage"
            self.assertEqual(row.assigned_evidence[0], expected)
            self.assertTrue(row.assigned_evidence[1])
            self.assertEqual(row.final_evidence[0], expected)
            self.assertTrue(row.final_evidence[1])
            if row.after_pass is not None:
                for fact in row.after_evidence:
                    self.assertEqual(fact[0], expected)
                self.assertEqual(dict(row.after_pass)[row.intake_id], fixture.effective_rank)
        chronology = qualifier.ac5_chronology.resolve(run, cases)
        self.assertEqual(chronology.failures, [])
        for index, row in enumerate(run.observations):
            pages = chronology.by_receipt[row.intake_id]
            self.assertIn((index, "landing"), pages)
            if row.after_pass is not None:
                self.assertTrue(pages[index, "after"].assigned_proven)
        reports = {row.intake_id: row.priority for row in run.observations}
        problems = qualifier.check_priority(run, reports)
        self.assertTrue(all("source commit overlapped" in reason for reason in problems), problems)
        # Every observed card (ordinary, LEP, tripwire, and refusal-engaged) was retired cleanly.
        self.assertEqual(self._open_queue_total(db_util.TENANT), 0)

    def test_collect_database_run_clears_past_200_card_queue_cap_and_refuses_saturated_queue(self):
        self._assert_non_superuser_spine_app()
        tenant_id = db_util.TENANT
        seeded = []
        self.addCleanup(self._close_seeded_cards, tenant_id, seeded)
        seeded.extend(self._seed_open_cards(tenant_id, 195))
        self.assertEqual(self._open_queue_total(tenant_id), 195)

        # 12 fast fixtures spanning LEP (index % 20 in {3, 9, 16}: -003) and ordinary (-001, -008, -013;
        # zero tripwire rows) push cumulative submissions from #196 through #207 (past the 200-row queue page cap).
        cases = {fixture.key: fixture for fixture in qualifier.fixtures()}
        roster = tuple(cases[key] for key in (
            "breaker_blocked-001", "breaker_blocked-003", "breaker_blocked-008", "breaker_blocked-013",
            "model_refusal-001", "model_refusal-003", "model_refusal-008", "model_refusal-013",
            "http_failure-001", "http_failure-003", "http_failure-008", "http_failure-013",
        ))
        with patch.dict(os.environ, {
            "SPINE_DATABASE_URL": self.app_dsn,
            "SPINE_TENANT_ID": tenant_id,
        }):
            run = collector.collect_database_run(
                "fictional-past-200", taxonomy_release="issue-taxonomy/v0",
                pace_seconds=0.0, roster=roster,
            )
        self.assertEqual(len(run.observations), len(roster))
        for fixture, row in zip(roster, run.observations, strict=True):
            self.assertIsNotNone(row.visible_ns, fixture.key)
            self.assertLessEqual(row.visible_ns - row.arrival_ns, qualifier.LIMIT_NS, fixture.key)
            self.assertIsNone(qualifier.check_case(fixture, row), (fixture.key, row))
        self.assertEqual(self._open_queue_total(tenant_id), 195)

        # Filling the remaining 5 slots to 200 causes upfront refusal before any report is submitted.
        seeded.extend(self._seed_open_cards(tenant_id, 5, start=195))
        self.assertEqual(self._open_queue_total(tenant_id), 200)
        with patch.dict(os.environ, {
            "SPINE_DATABASE_URL": self.app_dsn,
            "SPINE_TENANT_ID": tenant_id,
        }):
            with self.assertRaisesRegex(ValueError, "already holds 200 open cards"):
                collector.collect_database_run(
                    "fictional-saturated", taxonomy_release="issue-taxonomy/v0",
                    pace_seconds=0.0, roster=roster[:1],
                )
        self.assertEqual(self._open_queue_total(tenant_id), 200)
