"""Issue #2338 — DB trigger guards on six active tenant tables under blanket
`spine_app` UPDATE (`ai_prose`, `report_media`, `intake_overflow`,
`oncall_contacts`, `workorder_projections`, `workorder_create_leases`).

Kill table (every claim verified RED before migration 0162, GREEN after):
  1. `spine.ai_prose`:
     - AFTER INSERT (`ai_prose_after_insert_guard`, lowercase so it fires after
       `RI_ConstraintTrigger_c_*` with no wCTE `NOT EXISTS` escape hatch):
       detached `card_id`, mismatched `person_ref`, multi-slice / multi-person
       `source_refs` (both direct INSERT and single-statement wCTE), non-object
       `prose`, or non-finite `created_at` -> refused (`23514`); same-slice
       multi-report `source_refs` -> allowed.
     - Rewriting live `prose` to non-empty JSON, re-keying identity columns,
       or resurrecting erased prose after shred -> refused (`23514`).
     - Lawful one-way erasure to `'{}'::jsonb` and idempotent re-shred -> allowed.
     - Non-superuser `spine_app` DELETE refused (`42501` without grant; `23514`
       with grant, including under `session_replication_role = replica`);
       superuser DELETE permitted (`member_record_redacted_on_deletion`);
       TRUNCATE refused unconditionally (`23514`).
  2. `spine.report_media`:
     - AFTER INSERT (`report_media_after_insert_guard`, lowercase so it fires
       after `RI_ConstraintTrigger_c_*` with no wCTE escape hatch): non-`pending`
       `scan_state`, wrong-length `commitment`, invisible `content_ref`
       (spaces, `\t\n`, `\u200b`), or non-finite `created_at` (both direct
       INSERT and single-statement wCTE) -> refused (`23514`).
     - Orphan `report_id` still refused by `report_media_tenant_report_fkey`
       (`23503`, preserving apply_harness witness).
     - Overwriting immutable columns or illegal `scan_state` transitions
       (`quarantined -> cleared`, `cleared -> quarantined`, `* -> pending`)
       -> refused (`23514`).
     - Lawful one-way `pending -> cleared` and `pending -> quarantined` -> allowed.
     - Non-superuser `spine_app` DELETE refused (`23514`, including under
       `session_replication_role = replica`); superuser DELETE permitted
       (`member_record_redacted_on_deletion`); TRUNCATE refused for all
       non-superuser roles (even when empty) and for superuser whenever >= 1
       row exists (including under `session_replication_role = replica`), while
       superuser `TRUNCATE spine.reports CASCADE` succeeds on an empty
       `report_media`.
  3. `spine.intake_overflow`:
     - Non-finite timestamps (`not_before = 'infinity'`, `enqueued_at`,
       `drained_at`), non-object `payload`, non-object `_w6_3_shield` on INSERT
       (`"bad"`, `null`, `[]`, `false`), or pre-drained `INSERT` under
       `spine_app` (`drained_at IS NOT NULL`) -> refused (`23514`).
     - Priority downgrade, `not_before` tampering, identity/enqueued_at rewrite,
       mutating any non-`_w6_3_shield` key on a waiting row, setting
       `_w6_3_shield` to a non-object, payload key injection or JSONB array
       amplification (`["a"] -> ["a","a","a"]`) during drain, or un-stamping /
       mutating after `drained_at` under `spine_app` -> refused.
     - Lawful first-time active-row `_w6_3_shield` object attachment (PR #2233)
       succeeds; second write attempting to overwrite/downgrade `_w6_3_shield`
       or drain-time retention of `_w6_3_shield` -> refused (`23514`); lawful
       drain (`damper._FINISH_SQL`) scrubbing `_w6_3_shield` -> allowed.
     - DELETE / TRUNCATE refused for non-superuser roles.
  4. `spine.oncall_contacts`:
     - Malformed `contact_ref` (empty, spaces, control chars, >64 chars) or
       non-finite `created_at` on INSERT / UPDATE -> refused (`23514`).
     - Re-keying `tenant_id`, `channel`, or `created_at` on UPDATE -> refused.
     - Lawful `contact_ref` rotation (`oncall_roster.py` UPSERT) -> allowed.
     - TRUNCATE unconditionally refused; DELETE refused for non-superuser roles.
  5. `spine.workorder_projections`:
     - Direct `'closed'` INSERT, `'draft'` with `external_ref IS NOT NULL`,
       invisible `idempotency_key`/`external_ref` (`\t\n`, `\u200b`), unbound
       `linked`/`status_synced`/`sync_degraded` (`external_ref IS NULL`),
       non-finite clocks, or `updated_at < created_at` -> refused (`23514`).
     - Identity re-keying, illegal regressions (`status_synced -> pushed`,
       `linked -> pushed`, `* -> draft`), `'draft'` or `'push_failed'` carrying
       `external_ref` (including `pushed (external_ref IS NOT NULL) -> push_failed`),
       unbound `linked`/`status_synced`/`sync_degraded`, changing bound
       `external_ref`, clock regression, or unlocking terminal `'closed'` state
       -> refused (`23514`).
     - Lawful lifecycle `draft -> pushed -> linked -> status_synced ->
       sync_degraded -> status_synced -> closed` -> allowed.
     - Non-superuser `spine_app` DELETE refused (`23514`, including under
       `session_replication_role = replica`); superuser DELETE permitted
       (`case_lifecycle`); TRUNCATE refused unconditionally (`23514`).
  6. `spine.workorder_create_leases`:
     - Invisible `claimed_by` (`\t\n`, `\u200b`), non-finite timestamps,
       `expires_at <= claimed_at`, far-future `claimed_at`, pre-expired INSERT
       or expired-to-expired takeover under `spine_app` -> refused (`23514`).
     - Identity re-keying, `claimed_at` mutation while active, shortening
       active `expires_at` (2-step hijack), or stealing an unexpired lease ->
       refused (`23514`).
     - Lawful renewal by same claimant and lawful re-acquisition after expiry
       (with `expires_at > now()`) by either a new claimant or the same
       claimant -> allowed.
     - Non-superuser `spine_app` DELETE refused (`23514`, including under
       `session_replication_role = replica`); superuser DELETE permitted
       (`ephemeral_operational`); TRUNCATE refused unconditionally (`23514`).
"""
import contextlib
import hashlib
import json
import pathlib
import re
import sys
import tomllib
import unittest
import uuid

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from infra import migrate as infra_migrate  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.sqltext import strip_comments  # noqa: E402

T1 = db_util.TENANT
MIGRATION_STEM = "0162_guard_six_untriggered_tenant_tables"
MIGRATION_SQL = REPO / "db" / "migrations" / f"{MIGRATION_STEM}.sql"
MIGRATION_LEDGER = REPO / "db" / "migrations" / f"{MIGRATION_STEM}.ledger.toml"

GUARDED_TRIGGERS = (
    ("spine.ai_prose", "ai_prose_after_insert_guard", "guard_ai_prose_insert"),
    ("spine.ai_prose", "ai_prose_guard", "guard_ai_prose"),
    ("spine.ai_prose", "ai_prose_no_truncate", "guard_ai_prose"),
    ("spine.report_media", "report_media_after_insert_guard", "guard_report_media_insert"),
    ("spine.report_media", "report_media_guard", "guard_report_media"),
    ("spine.report_media", "report_media_no_truncate", "guard_report_media"),
    ("spine.intake_overflow", "intake_overflow_guard", "guard_intake_overflow"),
    ("spine.intake_overflow", "intake_overflow_no_truncate", "guard_intake_overflow"),
    ("spine.oncall_contacts", "oncall_contacts_guard", "guard_oncall_contacts"),
    ("spine.oncall_contacts", "oncall_contacts_no_truncate", "guard_oncall_contacts"),
    ("spine.workorder_projections", "workorder_projections_guard", "guard_workorder_projections"),
    ("spine.workorder_projections", "workorder_projections_no_truncate", "guard_workorder_projections"),
    ("spine.workorder_create_leases", "workorder_create_leases_guard", "guard_workorder_create_leases"),
    ("spine.workorder_create_leases", "workorder_create_leases_no_truncate", "guard_workorder_create_leases"),
)


class SixTableTriggersOfflineContract(unittest.TestCase):
    """Zero-DB structural & corpus checks for migration 0162."""

    def test_migration_and_ledger_files_exist(self):
        self.assertTrue(MIGRATION_SQL.is_file(), f"missing {MIGRATION_SQL.name}")
        self.assertTrue(MIGRATION_LEDGER.is_file(), f"missing {MIGRATION_LEDGER.name}")

    def test_capture_accepts_full_corpus_including_0162(self):
        captured = infra_migrate.capture(REPO / "db" / "migrations")
        versions = [m.version for m in captured]
        self.assertIn("0162", versions)
        self.assertGreaterEqual(versions[-1], "0162")

    def test_sql_lint_and_six_table_trigger_declarations(self):
        raw = MIGRATION_SQL.read_text(encoding="utf-8")
        sql = strip_comments(raw)

        # Forbidden shapes in migration corpus
        self.assertNotRegex(sql, re.compile(r"\bCREATE\s+OR\s+REPLACE\s+FUNCTION\b", re.I))
        self.assertNotRegex(sql, re.compile(r"\bSECURITY\s+DEFINER\b", re.I))
        self.assertNotRegex(sql, re.compile(r"\bstandard_conforming_strings\b", re.I))
        self.assertNotRegex(sql, re.compile(r"\bU&'"))
        self.assertNotRegex(sql, re.compile(r"\bSELECT\b[^;]*\bINTO\s+[a-z_\"]", re.I))
        self.assertNotRegex(sql, re.compile(r"\bBETWEEN\b", re.I))
        self.assertNotRegex(sql, re.compile(r"\bGRANT\s+", re.I))
        # Must use spine.is_visible_text (not raw btrim) and exact jsonb_each (not @>)
        self.assertNotIn("btrim(", sql)
        self.assertNotIn("OPERATOR(pg_catalog.@>)", sql)
        self.assertGreaterEqual(sql.count("spine.is_visible_text("), 5)
        self.assertIn("pg_catalog.jsonb_each(NEW.payload)", sql)
        self.assertIn("'pending'::pg_catalog.text", sql)
        # AFTER INSERT guards must be lowercase so they run after RI_ConstraintTrigger_c_*
        self.assertRegex(sql, re.compile(r"CREATE\s+TRIGGER\s+ai_prose_after_insert_guard\s+AFTER\s+INSERT\s+ON\s+spine\.ai_prose", re.I))
        self.assertRegex(sql, re.compile(r"CREATE\s+TRIGGER\s+report_media_after_insert_guard\s+AFTER\s+INSERT\s+ON\s+spine\.report_media", re.I))

        # Every CREATE FUNCTION must pin search_path = pg_catalog, pg_temp
        fn_blocks = re.findall(
            r"CREATE\s+FUNCTION\s+spine\.([a-z0-9_]+)\(\).*?AS\s+\$\$",
            sql,
            flags=re.I | re.S,
        )
        expected_fns = {fn for _tbl, _trg, fn in GUARDED_TRIGGERS}
        self.assertEqual(set(fn_blocks), expected_fns)
        pinned = re.findall(
            r"CREATE\s+FUNCTION\s+spine\.([a-z0-9_]+)\(\)\s+RETURNS\s+trigger\s+"
            r"LANGUAGE\s+plpgsql\s+SET\s+search_path\s*=\s*pg_catalog\s*,\s*pg_temp\s+AS\s+\$\$",
            sql,
            flags=re.I | re.S,
        )
        self.assertEqual(set(pinned), expected_fns)

        # Exactly 14 ENABLE ALWAYS TRIGGER statements across the 6 tables
        always_rx = re.compile(
            r"ALTER\s+TABLE\s+([a-z_0-9.]+)\s+ENABLE\s+ALWAYS\s+TRIGGER\s+([a-z_0-9]+)",
            re.I,
        )
        found_pairs = set(always_rx.findall(sql))
        expected_pairs = {(tbl, trg) for tbl, trg, _fn in GUARDED_TRIGGERS}
        self.assertEqual(found_pairs, expected_pairs)
        self.assertEqual(len(re.findall(r"ENABLE\s+ALWAYS\s+TRIGGER", sql, re.I)), 14)
        self.assertIn("INSERT INTO spine.schema_migrations", sql)
        self.assertIn("'0162'", sql)

    def test_ledger_toml_matches_migration_counts(self):
        text = MIGRATION_LEDGER.read_text(encoding="utf-8")
        data = tomllib.loads(text)
        self.assertEqual(set(data), {"weakenings", "always_triggers", "enable_rls"})
        self.assertEqual(data["weakenings"], [])
        self.assertEqual(data["always_triggers"], 14)
        self.assertEqual(data["enable_rls"], 0)
        # No stray named= probe citations in comments
        self.assertNotRegex(text, re.compile(r'named=["\']'))


class SixTableTriggersLivePG(unittest.TestCase):
    """Live PostgreSQL 18 behavioural proofs under restricted `spine_app` + FORCE RLS."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    @contextlib.contextmanager
    def _txn(self, role="spine_app"):
        import psycopg

        with psycopg.connect(db_util.DSN) as conn:
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, true)", (T1,))
                    if role == "spine_app":
                        cur.execute("SET LOCAL ROLE spine_app")
                    yield cur
            finally:
                conn.rollback()

    def _refused(self, cur, sql, params=(), *, constraint=None, sqlstate="23514"):
        import psycopg

        with self.assertRaises(psycopg.Error, msg=f"ADMITTED unexpectedly: {sql}") as cm:
            with cur.connection.transaction():
                cur.execute(sql, params)
        self.assertEqual(cm.exception.sqlstate, sqlstate, str(cm.exception))
        if constraint is not None:
            self.assertEqual(
                cm.exception.diag.constraint_name,
                constraint,
                f"wrong constraint name: {cm.exception}",
            )

    def _make_report(self, cur, card_id, reporter_ref="fictional-2338@example.edu"):
        cur.execute(
            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
            "verification_tier, content_text, provenance, reporter_ref, intake_priority) "
            "VALUES (%s, %s, 'member_web', 'unverified', 'fictional water leak', "
            "'{}'::jsonb, %s, 'normal') RETURNING report_id",
            (T1, card_id, reporter_ref),
        )
        return cur.fetchone()[0]

    def _make_card_and_report(self, cur, reporter_ref="fictional-2338@example.edu"):
        cur.execute(
            "INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id",
            (T1,),
        )
        card_id = cur.fetchone()[0]
        report_id = self._make_report(cur, card_id, reporter_ref=reporter_ref)
        return card_id, report_id

    def _make_ai_run(self, cur, card_id, source_refs):
        cur.execute(
            "INSERT INTO spine.ai_runs (tenant_id, card_id, step, model_id, "
            "model_version, prompt_hash, input_refs, output, source_refs) "
            "VALUES (%s, %s, 'u1', 'fictional-model', '1', %s, '[]'::jsonb, "
            "'{}'::jsonb, %s::jsonb) RETURNING run_id",
            (T1, card_id, hashlib.sha256(b"prompt").digest(), json.dumps(source_refs)),
        )
        return cur.fetchone()[0]

    def test_01_ai_prose_guards_under_spine_app(self):
        prompt_digest = hashlib.sha256(b"prompt").digest()
        with self._txn("spine_app") as cur:
            card_a, report_a = self._make_card_and_report(cur)
            card_b, report_b = self._make_card_and_report(cur)
            card_decoy, _ = self._make_card_and_report(cur)

            run_same = self._make_ai_run(cur, card_a, [f"report:{report_a}"])
            run_ancestor = self._make_ai_run(cur, card_a, [f"report:{report_b}"])

            # Detached card_id on INSERT refused
            self._refused(
                cur,
                "INSERT INTO spine.ai_prose (run_id, tenant_id, card_id, person_ref, prose) "
                "VALUES (%s, %s, %s, %s, '{\"rationale\":\"x\"}'::jsonb)",
                (run_same, T1, card_decoy, "fictional-2338@example.edu"),
                constraint="ai_prose_after_insert_guard",
            )
            # Forged person_ref mismatched from ancestor report refused
            self._refused(
                cur,
                "INSERT INTO spine.ai_prose (run_id, tenant_id, card_id, person_ref, prose) "
                "VALUES (%s, %s, %s, %s, '{\"rationale\":\"x\"}'::jsonb)",
                (run_same, T1, card_a, "decoy@example.edu"),
                constraint="ai_prose_after_insert_guard",
            )
            # Non-object prose on INSERT refused
            self._refused(
                cur,
                "INSERT INTO spine.ai_prose (run_id, tenant_id, card_id, person_ref, prose) "
                "VALUES (%s, %s, %s, %s, '[\"bad\"]'::jsonb)",
                (run_same, T1, card_a, "fictional-2338@example.edu"),
                constraint="ai_prose_after_insert_guard",
            )
            # Non-finite created_at on INSERT refused
            self._refused(
                cur,
                "INSERT INTO spine.ai_prose (run_id, tenant_id, card_id, person_ref, prose, created_at) "
                "VALUES (%s, %s, %s, %s, '{\"rationale\":\"x\"}'::jsonb, 'infinity')",
                (run_same, T1, card_a, "fictional-2338@example.edu"),
                constraint="ai_prose_after_insert_guard",
            )

            # Single-statement wCTE detaching ai_prose onto card_decoy or wrong person_ref refused
            wcte_prose_sql = (
                "WITH r AS ("
                "  INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "  verification_tier, content_text, provenance, reporter_ref, intake_priority) "
                "  VALUES (%s, %s, 'member_web', 'unverified', 'fictional wcte leak', "
                "  '{}'::jsonb, 'victim@example.edu', 'normal') RETURNING report_id"
                "), ar AS ("
                "  INSERT INTO spine.ai_runs (tenant_id, card_id, step, model_id, "
                "  model_version, prompt_hash, input_refs, output, source_refs) "
                "  SELECT %s, %s, 'u1', 'fictional-model', '1', %s, '[]'::jsonb, '{}'::jsonb, "
                "  jsonb_build_array('report:' || r.report_id::text) FROM r RETURNING run_id"
                ") "
                "INSERT INTO spine.ai_prose (run_id, tenant_id, card_id, person_ref, prose) "
                "SELECT ar.run_id, %s, %s, %s, '{\"rationale\":\"wcte note\"}'::jsonb FROM ar"
            )
            self._refused(
                cur,
                wcte_prose_sql,
                (T1, card_a, T1, card_a, prompt_digest, T1, card_decoy, "victim@example.edu"),
                constraint="ai_prose_after_insert_guard",
            )
            self._refused(
                cur,
                wcte_prose_sql,
                (T1, card_a, T1, card_a, prompt_digest, T1, card_a, "wrong@example.edu"),
                constraint="ai_prose_after_insert_guard",
            )
            # Lawful single-statement wCTE matching (card_a, 'victim@example.edu') succeeds
            cur.execute(
                wcte_prose_sql,
                (T1, card_a, T1, card_a, prompt_digest, T1, card_a, "victim@example.edu"),
            )

            # Lawful INSERT on run's own card AND on cross-card ancestor report's card
            cur.execute(
                "INSERT INTO spine.ai_prose (run_id, tenant_id, card_id, person_ref, prose) "
                "VALUES (%s, %s, %s, %s, '{\"rationale\":\"fictional note\"}'::jsonb)",
                (run_same, T1, card_a, "fictional-2338@example.edu"),
            )
            cur.execute(
                "INSERT INTO spine.ai_prose (run_id, tenant_id, card_id, person_ref, prose) "
                "VALUES (%s, %s, %s, %s, '{\"rationale\":\"ancestor note\"}'::jsonb)",
                (run_ancestor, T1, card_b, "fictional-2338@example.edu"),
            )

            # Multi-reporter and multi-card source_refs refused (no single-slice erasure bypass)
            report_a_other_person = self._make_report(
                cur, card_a, reporter_ref="fictional-2338-second@example.edu"
            )
            run_two_reporters = self._make_ai_run(
                cur, card_a, [f"report:{report_a}", f"report:{report_a_other_person}"]
            )
            for candidate_person in (
                "fictional-2338@example.edu",
                "fictional-2338-second@example.edu",
            ):
                self._refused(
                    cur,
                    "INSERT INTO spine.ai_prose (run_id, tenant_id, card_id, person_ref, prose) "
                    "VALUES (%s, %s, %s, %s, '{\"rationale\":\"mixed people\"}'::jsonb)",
                    (run_two_reporters, T1, card_a, candidate_person),
                    constraint="ai_prose_after_insert_guard",
                )
            run_two_cards = self._make_ai_run(
                cur, card_a, [f"report:{report_a}", f"report:{report_b}"]
            )
            for candidate_card in (card_a, card_b):
                self._refused(
                    cur,
                    "INSERT INTO spine.ai_prose (run_id, tenant_id, card_id, person_ref, prose) "
                    "VALUES (%s, %s, %s, %s, '{\"rationale\":\"mixed cards\"}'::jsonb)",
                    (run_two_cards, T1, candidate_card, "fictional-2338@example.edu"),
                    constraint="ai_prose_after_insert_guard",
                )

            # Lawful same-slice multi-report source_refs succeeds
            report_a_same_slice = self._make_report(
                cur, card_a, reporter_ref="fictional-2338@example.edu"
            )
            run_same_slice_multi = self._make_ai_run(
                cur, card_a, [f"report:{report_a}", f"report:{report_a_same_slice}"]
            )
            cur.execute(
                "INSERT INTO spine.ai_prose (run_id, tenant_id, card_id, person_ref, prose) "
                "VALUES (%s, %s, %s, %s, '{\"rationale\":\"same-slice multi\"}'::jsonb)",
                (run_same_slice_multi, T1, card_a, "fictional-2338@example.edu"),
            )

            # Rewriting live prose to another non-empty value refused
            self._refused(
                cur,
                "UPDATE spine.ai_prose SET prose = '{\"rationale\":\"forged\"}'::jsonb "
                "WHERE tenant_id = %s AND run_id = %s",
                (T1, run_same),
                constraint="ai_prose_guard",
            )
            # Re-keying card_id, person_ref, created_at refused
            self._refused(
                cur,
                "UPDATE spine.ai_prose SET card_id = %s, prose = '{}'::jsonb "
                "WHERE tenant_id = %s AND run_id = %s",
                (card_decoy, T1, run_same),
                constraint="ai_prose_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.ai_prose SET person_ref = 'other@example.edu', prose = '{}'::jsonb "
                "WHERE tenant_id = %s AND run_id = %s",
                (T1, run_same),
                constraint="ai_prose_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.ai_prose SET created_at = '2020-01-01T00:00:00Z', prose = '{}'::jsonb "
                "WHERE tenant_id = %s AND run_id = %s",
                (T1, run_same),
                constraint="ai_prose_guard",
            )

            # Lawful one-way shred + idempotent re-shred succeed
            cur.execute(
                "UPDATE spine.ai_prose SET prose = '{}'::jsonb "
                "WHERE tenant_id = %s AND run_id = %s",
                (T1, run_same),
            )
            self.assertEqual(cur.rowcount, 1)
            cur.execute(
                "UPDATE spine.ai_prose SET prose = '{}'::jsonb "
                "WHERE tenant_id = %s AND run_id = %s",
                (T1, run_same),
            )
            self.assertEqual(cur.rowcount, 1)

            # Resurrection after shred refused
            self._refused(
                cur,
                "UPDATE spine.ai_prose SET prose = '{\"rationale\":\"resurrected\"}'::jsonb "
                "WHERE tenant_id = %s AND run_id = %s",
                (T1, run_same),
                constraint="ai_prose_guard",
            )
            # DELETE refused by privilege under spine_app
            self._refused(
                cur,
                "DELETE FROM spine.ai_prose WHERE tenant_id = %s AND run_id = %s",
                (T1, run_same),
                sqlstate="42501",
            )

        # TRUNCATE refused unconditionally; non-superuser spine_app DELETE refused (including under ENABLE ALWAYS replica mode); superuser DELETE permitted per field_purposes.toml
        with self._txn("owner") as cur:
            card_a, report_a = self._make_card_and_report(cur)
            run_id = self._make_ai_run(cur, card_a, [f"report:{report_a}"])
            cur.execute(
                "INSERT INTO spine.ai_prose (run_id, tenant_id, card_id, person_ref, prose) "
                "VALUES (%s, %s, %s, %s, '{\"rationale\":\"x\"}'::jsonb)",
                (run_id, T1, card_a, "fictional-2338@example.edu"),
            )
            self._refused(
                cur,
                "TRUNCATE spine.ai_prose",
                constraint="ai_prose_no_truncate",
            )
            cur.execute("GRANT DELETE ON spine.ai_prose TO spine_app")
            cur.execute("SET LOCAL ROLE spine_app")
            self._refused(
                cur,
                "DELETE FROM spine.ai_prose WHERE tenant_id = %s AND run_id = %s",
                (T1, run_id),
                constraint="ai_prose_guard",
            )
            cur.execute("RESET ROLE")
            cur.execute("SET LOCAL session_replication_role = replica")
            cur.execute("SET LOCAL ROLE spine_app")
            self._refused(
                cur,
                "DELETE FROM spine.ai_prose WHERE tenant_id = %s AND run_id = %s",
                (T1, run_id),
                constraint="ai_prose_guard",
            )
            cur.execute("RESET ROLE")
            cur.execute("SET LOCAL session_replication_role = origin")
            cur.execute(
                "DELETE FROM spine.ai_prose WHERE tenant_id = %s AND run_id = %s",
                (T1, run_id),
            )
            self.assertEqual(cur.rowcount, 1)

    def test_02_report_media_guards_under_spine_app(self):
        good_hash = hashlib.sha256(b"fictional-photo-bytes").digest()
        other_hash = hashlib.sha256(b"other-bytes").digest()
        with self._txn("spine_app") as cur:
            # (a) non-superuser (spine_app) TRUNCATE refused even when empty
            self._refused(
                cur,
                "TRUNCATE spine.report_media",
                sqlstate="42501",
            )
            card_id, report_id = self._make_card_and_report(cur)

            # Orphan report_id with short commitment still fails on FK by name (apply_harness contract)
            self._refused(
                cur,
                "INSERT INTO spine.report_media (tenant_id, report_id, content_ref, commitment) "
                "VALUES (%s, %s, 'ref-orphan', %s)",
                (T1, str(uuid.uuid4()), b"\x00"),
                constraint="report_media_tenant_report_fkey",
                sqlstate="23503",
            )
            # Single-statement wCTE bypass attempts (cleared / 1B hash / invisible ref / infinity) refused
            wcte_media_sql = (
                "WITH r AS ("
                "  INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "  verification_tier, content_text, provenance, reporter_ref, intake_priority) "
                "  VALUES (%s, %s, 'member_web', 'unverified', 'fictional wcte media', "
                "  '{}'::jsonb, 'fictional-2338@example.edu', 'normal') RETURNING report_id"
                ") "
                "INSERT INTO spine.report_media (tenant_id, report_id, content_ref, "
                "commitment, scan_state, created_at) "
                "SELECT %s, r.report_id, %s, %s, %s, %s FROM r"
            )
            for ref, com, state, ts in (
                ("\u200b", b"\x00", "cleared", "infinity"),
                ("s3://fictional/wcte-cleared", good_hash, "cleared", "2026-01-01T00:00:00Z"),
                ("s3://fictional/wcte-short", b"\x00", "pending", "2026-01-01T00:00:00Z"),
                ("\u200b", good_hash, "pending", "2026-01-01T00:00:00Z"),
                ("s3://fictional/wcte-inf", good_hash, "pending", "infinity"),
            ):
                self._refused(
                    cur,
                    wcte_media_sql,
                    (T1, card_id, T1, ref, com, state, ts),
                    constraint="report_media_after_insert_guard",
                )
            # Valid single-statement wCTE succeeds
            cur.execute(
                wcte_media_sql,
                (T1, card_id, T1, "s3://fictional/wcte-ok", good_hash, "pending", "2026-01-01T00:00:00Z"),
            )

            # Existing report with wrong scan_state / commitment length / invisible ref / non-finite clock refused
            for bad_state in ("cleared", "quarantined"):
                self._refused(
                    cur,
                    "INSERT INTO spine.report_media (tenant_id, report_id, content_ref, commitment, scan_state) "
                    "VALUES (%s, %s, 's3://fictional/obj-bypass', %s, %s)",
                    (T1, report_id, good_hash, bad_state),
                    constraint="report_media_after_insert_guard",
                )
            self._refused(
                cur,
                "INSERT INTO spine.report_media (tenant_id, report_id, content_ref, commitment) "
                "VALUES (%s, %s, 's3://fictional/obj-1', %s)",
                (T1, report_id, b"\x00" * 31),
                constraint="report_media_after_insert_guard",
            )
            for bad_ref in ("   ", "\t\n", "\u200b"):
                self._refused(
                    cur,
                    "INSERT INTO spine.report_media (tenant_id, report_id, content_ref, commitment) "
                    "VALUES (%s, %s, %s, %s)",
                    (T1, report_id, bad_ref, good_hash),
                    constraint="report_media_after_insert_guard",
                )
            self._refused(
                cur,
                "INSERT INTO spine.report_media (tenant_id, report_id, content_ref, commitment, created_at) "
                "VALUES (%s, %s, 's3://fictional/obj-1', %s, 'infinity')",
                (T1, report_id, good_hash),
                constraint="report_media_after_insert_guard",
            )

            # Lawful INSERTs for quarantine & clear paths
            cur.execute(
                "INSERT INTO spine.report_media (tenant_id, report_id, content_ref, commitment) "
                "VALUES (%s, %s, 's3://fictional/obj-q', %s) RETURNING media_id",
                (T1, report_id, good_hash),
            )
            m_quar = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.report_media (tenant_id, report_id, content_ref, commitment) "
                "VALUES (%s, %s, 's3://fictional/obj-c', %s) RETURNING media_id",
                (T1, report_id, good_hash),
            )
            m_clr = cur.fetchone()[0]

            # Overwriting commitment / content_ref refused
            self._refused(
                cur,
                "UPDATE spine.report_media SET commitment = %s, scan_state = 'cleared' "
                "WHERE tenant_id = %s AND media_id = %s",
                (other_hash, T1, m_quar),
                constraint="report_media_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.report_media SET content_ref = 's3://fictional/tampered', scan_state = 'cleared' "
                "WHERE tenant_id = %s AND media_id = %s",
                (T1, m_quar),
                constraint="report_media_guard",
            )

            # Lawful one-way pending -> quarantined; then quarantined -> cleared / pending refused
            cur.execute(
                "UPDATE spine.report_media SET scan_state = 'quarantined' "
                "WHERE tenant_id = %s AND media_id = %s",
                (T1, m_quar),
            )
            self._refused(
                cur,
                "UPDATE spine.report_media SET scan_state = 'cleared' "
                "WHERE tenant_id = %s AND media_id = %s",
                (T1, m_quar),
                constraint="report_media_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.report_media SET scan_state = 'pending' "
                "WHERE tenant_id = %s AND media_id = %s",
                (T1, m_quar),
                constraint="report_media_guard",
            )

            # Lawful one-way pending -> cleared; then cleared -> quarantined refused
            cur.execute(
                "UPDATE spine.report_media SET scan_state = 'cleared' "
                "WHERE tenant_id = %s AND media_id = %s",
                (T1, m_clr),
            )
            self._refused(
                cur,
                "UPDATE spine.report_media SET scan_state = 'quarantined' "
                "WHERE tenant_id = %s AND media_id = %s",
                (T1, m_clr),
                constraint="report_media_guard",
            )

        # (a') non-superuser explicitly granted TRUNCATE is still refused by trigger even when empty
        with self._txn("owner") as cur:
            cur.execute("CREATE ROLE test_2338_media_nosuper NOLOGIN NOSUPERUSER NOBYPASSRLS")
            cur.execute("GRANT spine_app TO test_2338_media_nosuper")
            cur.execute("GRANT TRUNCATE ON spine.report_media TO test_2338_media_nosuper")
            cur.execute("SET LOCAL ROLE test_2338_media_nosuper")
            self._refused(
                cur,
                "TRUNCATE spine.report_media",
                constraint="report_media_no_truncate",
            )

        # (c) superuser TRUNCATE spine.reports CASCADE succeeds when report_media is empty
        with self._txn("owner") as cur:
            cur.execute("TRUNCATE spine.reports CASCADE")

        # (b) TRUNCATE (direct + CASCADE, normal + replica mode) refused when >= 1 row exists;
        # non-superuser spine_app DELETE refused (normal + replica mode); superuser DELETE succeeds
        with self._txn("owner") as cur:
            _card, report_id = self._make_card_and_report(cur)
            cur.execute(
                "INSERT INTO spine.report_media (tenant_id, report_id, content_ref, commitment) "
                "VALUES (%s, %s, 's3://fictional/obj-del', %s) RETURNING media_id",
                (T1, report_id, good_hash),
            )
            mid = cur.fetchone()[0]
            self._refused(
                cur,
                "TRUNCATE spine.report_media",
                constraint="report_media_no_truncate",
            )
            self._refused(
                cur,
                "TRUNCATE spine.reports CASCADE",
                constraint="report_media_no_truncate",
            )
            cur.execute("GRANT DELETE ON spine.report_media TO spine_app")
            cur.execute("SET LOCAL ROLE spine_app")
            self._refused(
                cur,
                "DELETE FROM spine.report_media WHERE tenant_id = %s AND media_id = %s",
                (T1, mid),
                constraint="report_media_guard",
            )
            cur.execute("RESET ROLE")
            cur.execute("SET LOCAL session_replication_role = replica")
            self._refused(
                cur,
                "TRUNCATE spine.report_media",
                constraint="report_media_no_truncate",
            )
            self._refused(
                cur,
                "TRUNCATE spine.reports CASCADE",
                constraint="report_media_no_truncate",
            )
            cur.execute("SET LOCAL ROLE spine_app")
            self._refused(
                cur,
                "DELETE FROM spine.report_media WHERE tenant_id = %s AND media_id = %s",
                (T1, mid),
                constraint="report_media_guard",
            )
            cur.execute("RESET ROLE")
            cur.execute("SET LOCAL session_replication_role = origin")
            cur.execute(
                "DELETE FROM spine.report_media WHERE tenant_id = %s AND media_id = %s",
                (T1, mid),
            )
            self.assertEqual(cur.rowcount, 1)

    def test_03_intake_overflow_guards_under_spine_app(self):
        payload = json.dumps({
            "source_channel": "member_web",
            "reporter_ref": "fictional-2338@example.edu",
            "content_text": "fictional smoke alarm",
            "tags": ["a"],
        })
        with self._txn("spine_app") as cur:
            # Non-finite clocks, non-object payload, and pre-drained INSERT refused
            self._refused(
                cur,
                "INSERT INTO spine.intake_overflow (tenant_id, payload, priority, not_before) "
                "VALUES (%s, %s::jsonb, 'normal', 'infinity')",
                (T1, payload),
                constraint="intake_overflow_guard",
            )
            self._refused(
                cur,
                "INSERT INTO spine.intake_overflow (tenant_id, payload, priority, enqueued_at) "
                "VALUES (%s, %s::jsonb, 'normal', '-infinity')",
                (T1, payload),
                constraint="intake_overflow_guard",
            )
            self._refused(
                cur,
                "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
                "VALUES (%s, '[]'::jsonb, 'normal')",
                (T1,),
                constraint="intake_overflow_guard",
            )
            self._refused(
                cur,
                "INSERT INTO spine.intake_overflow (tenant_id, payload, priority, drained_at) "
                "VALUES (%s, %s::jsonb, 'normal', now())",
                (T1, payload),
                constraint="intake_overflow_guard",
            )
            # Non-object `_w6_3_shield` on INSERT refused
            for bad_shield in ("bad", None, [], False):
                bad_payload = json.dumps({
                    "source_channel": "member_web",
                    "reporter_ref": "fictional-2338@example.edu",
                    "content_text": "fictional smoke alarm",
                    "_w6_3_shield": bad_shield,
                })
                self._refused(
                    cur,
                    "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
                    "VALUES (%s, %s::jsonb, 'normal')",
                    (T1, bad_payload),
                    constraint="intake_overflow_guard",
                )

            # Lawful INSERT (tripwire_lexicon)
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
                "VALUES (%s, %s::jsonb, 'tripwire_lexicon') RETURNING overflow_id",
                (T1, payload),
            )
            oid = cur.fetchone()[0]

            # Active-row updates on unshielded row: non-object `_w6_3_shield`, extra key, or mutated sibling key refused
            self._refused(
                cur,
                "UPDATE spine.intake_overflow "
                "SET payload = payload || pg_catalog.jsonb_build_object('_w6_3_shield'::text, '\"bad\"'::jsonb) "
                "WHERE tenant_id = %s AND overflow_id = %s",
                (T1, oid),
                constraint="intake_overflow_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.intake_overflow "
                "SET payload = payload || '{\"_w6_3_shield\":{\"ok\":true},\"extra\":1}'::jsonb "
                "WHERE tenant_id = %s AND overflow_id = %s",
                (T1, oid),
                constraint="intake_overflow_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.intake_overflow "
                "SET payload = payload || '{\"_w6_3_shield\":{\"ok\":true},\"content_text\":\"tampered\"}'::jsonb "
                "WHERE tenant_id = %s AND overflow_id = %s",
                (T1, oid),
                constraint="intake_overflow_guard",
            )

            # Lawful PR #2233 first-time active-row `_w6_3_shield` JSON object attachment succeeds
            cur.execute(
                "UPDATE spine.intake_overflow "
                "SET payload = payload || pg_catalog.jsonb_build_object('_w6_3_shield'::text, %s::jsonb) "
                "WHERE tenant_id = %s AND overflow_id = %s AND drained_at IS NULL",
                (json.dumps({"implicated_refs": ["dean-rivera"], "any_elevated": True}), T1, oid),
            )
            self.assertEqual(cur.rowcount, 1)

            # Write-once `_w6_3_shield`: second write attempting to overwrite/downgrade shield refused
            self._refused(
                cur,
                "UPDATE spine.intake_overflow "
                "SET payload = payload || pg_catalog.jsonb_build_object('_w6_3_shield'::text, %s::jsonb) "
                "WHERE tenant_id = %s AND overflow_id = %s AND drained_at IS NULL",
                (json.dumps({"implicated_refs": [], "any_elevated": False}), T1, oid),
                constraint="intake_overflow_guard",
            )

            # Post-drain smuggling: draining while retaining `_w6_3_shield` in NEW.payload refused
            self._refused(
                cur,
                "UPDATE spine.intake_overflow SET drained_at = now(), "
                "payload = jsonb_build_object('source_channel', source_channel, "
                "'_w6_3_shield', payload->'_w6_3_shield') "
                "WHERE tenant_id = %s AND overflow_id = %s AND drained_at IS NULL",
                (T1, oid),
                constraint="intake_overflow_guard",
            )

            # Priority downgrade refused
            self._refused(
                cur,
                "UPDATE spine.intake_overflow SET priority = 'normal' "
                "WHERE tenant_id = %s AND overflow_id = %s",
                (T1, oid),
                constraint="intake_overflow_guard",
            )
            # Setting not_before = 'infinity' or deferring a waiting row refused
            self._refused(
                cur,
                "UPDATE spine.intake_overflow SET not_before = 'infinity' "
                "WHERE tenant_id = %s AND overflow_id = %s",
                (T1, oid),
                constraint="intake_overflow_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.intake_overflow SET not_before = now() + interval '1 hour' "
                "WHERE tenant_id = %s AND overflow_id = %s",
                (T1, oid),
                constraint="intake_overflow_guard",
            )
            # Rewriting enqueued_at or waiting payload refused
            self._refused(
                cur,
                "UPDATE spine.intake_overflow SET enqueued_at = '2020-01-01T00:00:00Z' "
                "WHERE tenant_id = %s AND overflow_id = %s",
                (T1, oid),
                constraint="intake_overflow_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.intake_overflow SET payload = '{\"source_channel\":\"member_web\",\"content_text\":\"tampered\"}'::jsonb "
                "WHERE tenant_id = %s AND overflow_id = %s",
                (T1, oid),
                constraint="intake_overflow_guard",
            )
            # Draining while injecting new/forged payload key or amplifying JSONB arrays refused
            self._refused(
                cur,
                "UPDATE spine.intake_overflow SET drained_at = now(), "
                "payload = '{\"source_channel\":\"member_web\",\"injected\":\"bad\"}'::jsonb "
                "WHERE tenant_id = %s AND overflow_id = %s",
                (T1, oid),
                constraint="intake_overflow_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.intake_overflow SET drained_at = now(), "
                "payload = '{\"source_channel\":\"member_web\",\"tags\":[\"a\",\"a\",\"a\"]}'::jsonb "
                "WHERE tenant_id = %s AND overflow_id = %s",
                (T1, oid),
                constraint="intake_overflow_guard",
            )
            # Draining with non-finite drained_at refused
            self._refused(
                cur,
                "UPDATE spine.intake_overflow SET drained_at = 'infinity', "
                "payload = jsonb_build_object('source_channel', source_channel) "
                "WHERE tenant_id = %s AND overflow_id = %s",
                (T1, oid),
                constraint="intake_overflow_guard",
            )

            # Lawful drain (`damper._FINISH_SQL`) succeeds even after `_w6_3_shield` was added
            cur.execute(
                "UPDATE spine.intake_overflow SET drained_at = now(), "
                "payload = CASE WHEN source_channel IS NULL THEN '{}'::jsonb "
                "ELSE jsonb_build_object('source_channel', source_channel) END "
                "WHERE tenant_id = %s AND overflow_id = %s AND drained_at IS NULL",
                (T1, oid),
            )
            self.assertEqual(cur.rowcount, 1)

            # Un-stamping drained_at or mutating drained row refused
            self._refused(
                cur,
                "UPDATE spine.intake_overflow SET drained_at = NULL "
                "WHERE tenant_id = %s AND overflow_id = %s",
                (T1, oid),
                constraint="intake_overflow_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.intake_overflow SET drained_at = now() + interval '1 minute' "
                "WHERE tenant_id = %s AND overflow_id = %s",
                (T1, oid),
                constraint="intake_overflow_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.intake_overflow SET payload = '{}'::jsonb "
                "WHERE tenant_id = %s AND overflow_id = %s",
                (T1, oid),
                constraint="intake_overflow_guard",
            )

        # Superuser pre-drained fixture INSERT still works; non-superuser DELETE/TRUNCATE refused by trigger
        with self._txn("owner") as cur:
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, priority, drained_at) "
                "VALUES (%s, %s::jsonb, 'normal', now()) RETURNING overflow_id",
                (T1, payload),
            )
            self.assertIsNotNone(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
                "VALUES (%s, %s::jsonb, 'normal') RETURNING overflow_id",
                (T1, payload),
            )
            oid = cur.fetchone()[0]
            cur.execute("CREATE ROLE test_2338_nosuper NOLOGIN NOSUPERUSER NOBYPASSRLS")
            cur.execute("GRANT spine_app TO test_2338_nosuper")
            cur.execute("GRANT DELETE, TRUNCATE ON spine.intake_overflow TO test_2338_nosuper")
            cur.execute("SET LOCAL ROLE test_2338_nosuper")
            self._refused(
                cur,
                "DELETE FROM spine.intake_overflow WHERE tenant_id = %s AND overflow_id = %s",
                (T1, oid),
                constraint="intake_overflow_guard",
            )
            self._refused(
                cur,
                "TRUNCATE spine.intake_overflow",
                constraint="intake_overflow_no_truncate",
            )

    def test_04_oncall_contacts_guards_under_spine_app(self):
        with self._txn("spine_app") as cur:
            # Invalid contact_ref shapes and non-finite created_at refused on INSERT
            for bad in ("", "has space", "bad\nline", "a" * 65):
                self._refused(
                    cur,
                    "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) VALUES (%s, %s)",
                    (T1, bad),
                    constraint="oncall_contacts_guard",
                )
            self._refused(
                cur,
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref, created_at) "
                "VALUES (%s, 'fictional-2338-oncall', 'infinity')",
                (T1,),
                constraint="oncall_contacts_guard",
            )

            # Lawful INSERT and lawful rotation UPSERT (`oncall_roster.py`) succeed
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, 'fictional-2338-oncall') "
                "ON CONFLICT (tenant_id) DO UPDATE SET contact_ref = EXCLUDED.contact_ref "
                "WHERE oncall_contacts.tenant_id = %s",
                (T1, T1),
            )
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, 'fictional-2338-rotated') "
                "ON CONFLICT (tenant_id) DO UPDATE SET contact_ref = EXCLUDED.contact_ref "
                "WHERE oncall_contacts.tenant_id = %s",
                (T1, T1),
            )

            # Bad contact_ref or created_at rewrite on UPDATE refused
            for bad in ("", "two words", "b" * 65):
                self._refused(
                    cur,
                    "UPDATE spine.oncall_contacts SET contact_ref = %s WHERE tenant_id = %s",
                    (bad, T1),
                    constraint="oncall_contacts_guard",
                )
            self._refused(
                cur,
                "UPDATE spine.oncall_contacts SET created_at = '2020-01-01T00:00:00Z' "
                "WHERE tenant_id = %s",
                (T1,),
                constraint="oncall_contacts_guard",
            )
            self._refused(
                cur,
                "DELETE FROM spine.oncall_contacts WHERE tenant_id = %s",
                (T1,),
                sqlstate="42501",
            )

        with self._txn("owner") as cur:
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, 'fictional-2338-owner') ON CONFLICT (tenant_id) DO NOTHING",
                (T1,),
            )
            self._refused(
                cur,
                "TRUNCATE spine.oncall_contacts",
                constraint="oncall_contacts_no_truncate",
            )
            cur.execute("CREATE ROLE test_2338_oncall_nosuper NOLOGIN NOSUPERUSER NOBYPASSRLS")
            cur.execute("GRANT spine_app TO test_2338_oncall_nosuper")
            cur.execute("GRANT DELETE ON spine.oncall_contacts TO test_2338_oncall_nosuper")
            cur.execute("SET LOCAL ROLE test_2338_oncall_nosuper")
            self._refused(
                cur,
                "DELETE FROM spine.oncall_contacts WHERE tenant_id = %s",
                (T1,),
                constraint="oncall_contacts_guard",
            )

    def test_05_workorder_projections_guards_under_spine_app(self):
        with self._txn("spine_app") as cur:
            card_id, _ = self._make_card_and_report(cur)
            card_other, _ = self._make_card_and_report(cur)

            # Invalid INSERTs refused: direct closed, draft+external_ref, invisible text, unbound linked/status_synced/sync_degraded, bad clocks
            self._refused(
                cur,
                "INSERT INTO spine.workorder_projections (tenant_id, card_id, idempotency_key, state, external_ref) "
                "VALUES (%s, %s, 'k-closed', 'closed', 'WO-CLOSED')",
                (T1, card_id),
                constraint="workorder_projections_guard",
            )
            self._refused(
                cur,
                "INSERT INTO spine.workorder_projections (tenant_id, card_id, idempotency_key, state, external_ref) "
                "VALUES (%s, %s, 'k-draft-ext', 'draft', 'WO-EARLY')",
                (T1, card_id),
                constraint="workorder_projections_guard",
            )
            self._refused(
                cur,
                "INSERT INTO spine.workorder_projections (tenant_id, card_id, idempotency_key, state, external_ref) "
                "VALUES (%s, %s, 'k-fail-ext', 'push_failed', 'WO-EARLY')",
                (T1, card_id),
                constraint="workorder_projections_guard",
            )
            for bad_text in ("   ", "\t\n", "\u200b"):
                self._refused(
                    cur,
                    "INSERT INTO spine.workorder_projections (tenant_id, card_id, idempotency_key) "
                    "VALUES (%s, %s, %s)",
                    (T1, card_id, bad_text),
                    constraint="workorder_projections_guard",
                )
                self._refused(
                    cur,
                    "INSERT INTO spine.workorder_projections (tenant_id, card_id, idempotency_key, state, external_ref) "
                    "VALUES (%s, %s, 'k-bad-ext', 'pushed', %s)",
                    (T1, card_id, bad_text),
                    constraint="workorder_projections_guard",
                )
            for bound_state in ("linked", "status_synced", "sync_degraded"):
                self._refused(
                    cur,
                    "INSERT INTO spine.workorder_projections (tenant_id, card_id, idempotency_key, state) "
                    "VALUES (%s, %s, 'k-unbound', %s)",
                    (T1, card_id, bound_state),
                    constraint="workorder_projections_guard",
                )
            self._refused(
                cur,
                "INSERT INTO spine.workorder_projections (tenant_id, card_id, idempotency_key, created_at) "
                "VALUES (%s, %s, 'k-inf', 'infinity')",
                (T1, card_id),
                constraint="workorder_projections_guard",
            )
            self._refused(
                cur,
                "INSERT INTO spine.workorder_projections (tenant_id, card_id, idempotency_key, created_at, updated_at) "
                "VALUES (%s, %s, 'k-back', now(), now() - interval '1 minute')",
                (T1, card_id),
                constraint="workorder_projections_guard",
            )

            # Lawful INSERT in draft
            cur.execute(
                "INSERT INTO spine.workorder_projections (tenant_id, card_id, idempotency_key) "
                "VALUES (%s, %s, 'idem-2338-1') RETURNING projection_id",
                (T1, card_id),
            )
            pid = cur.fetchone()[0]
            # Setting external_ref while remaining in draft or abandoning draft -> closed refused
            self._refused(
                cur,
                "UPDATE spine.workorder_projections SET external_ref = 'WO-DRAFT', "
                "updated_at = updated_at + interval '1 second' "
                "WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid),
                constraint="workorder_projections_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.workorder_projections SET state = 'closed', external_ref = 'WO-FORGED', "
                "updated_at = updated_at + interval '1 second' "
                "WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid),
                constraint="workorder_projections_guard",
            )
            # Lawful draft -> pushed
            cur.execute(
                "UPDATE spine.workorder_projections SET state = 'pushed', "
                "updated_at = updated_at + interval '1 second' "
                "WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid),
            )
            # Binding newly forged external_ref on pushed -> push_failed refused
            self._refused(
                cur,
                "UPDATE spine.workorder_projections SET state = 'push_failed', external_ref = 'WO-FORGED', "
                "updated_at = updated_at + interval '1 second' "
                "WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid),
                constraint="workorder_projections_guard",
            )
            # Transitioning pushed (with already-bound external_ref='WO-1') -> push_failed refused
            cur.execute(
                "INSERT INTO spine.workorder_projections "
                "(tenant_id, card_id, idempotency_key, state, external_ref) "
                "VALUES (%s, %s, 'idem-2338-pushed-ext', 'pushed', 'WO-1') RETURNING projection_id",
                (T1, card_other),
            )
            pid_pushed_ext = cur.fetchone()[0]
            self._refused(
                cur,
                "UPDATE spine.workorder_projections SET state = 'push_failed', "
                "updated_at = updated_at + interval '1 second' "
                "WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid_pushed_ext),
                constraint="workorder_projections_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.workorder_projections SET state = 'push_failed', external_ref = NULL, "
                "updated_at = updated_at + interval '1 second' "
                "WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid_pushed_ext),
                constraint="workorder_projections_guard",
            )
            # Regressing pushed -> draft, unbound linked / status_synced / sync_degraded, invisible external_ref refused
            self._refused(
                cur,
                "UPDATE spine.workorder_projections SET state = 'draft', "
                "updated_at = updated_at + interval '1 second' "
                "WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid),
                constraint="workorder_projections_guard",
            )
            for bound_state in ("linked", "status_synced", "sync_degraded"):
                self._refused(
                    cur,
                    "UPDATE spine.workorder_projections SET state = %s, "
                    "updated_at = updated_at + interval '1 second' "
                    "WHERE tenant_id = %s AND projection_id = %s",
                    (bound_state, T1, pid),
                    constraint="workorder_projections_guard",
                )
            for bad_ext in ("\t\n", "\u200b"):
                self._refused(
                    cur,
                    "UPDATE spine.workorder_projections SET state = 'linked', "
                    "external_ref = %s, updated_at = updated_at + interval '1 second' "
                    "WHERE tenant_id = %s AND projection_id = %s",
                    (bad_ext, T1, pid),
                    constraint="workorder_projections_guard",
                )
            # Lawful pushed -> linked -> status_synced -> sync_degraded -> status_synced
            cur.execute(
                "UPDATE spine.workorder_projections SET state = 'linked', "
                "external_ref = 'WO-2338', updated_at = updated_at + interval '1 second' "
                "WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid),
            )
            self._refused(
                cur,
                "UPDATE spine.workorder_projections SET state = 'pushed', "
                "updated_at = updated_at + interval '1 second' "
                "WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid),
                constraint="workorder_projections_guard",
            )
            cur.execute(
                "UPDATE spine.workorder_projections SET state = 'status_synced', "
                "updated_at = updated_at + interval '1 second' "
                "WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid),
            )
            # Regressing status_synced -> pushed or linked refused
            for bad_back in ("draft", "pushed", "push_failed", "linked"):
                self._refused(
                    cur,
                    "UPDATE spine.workorder_projections SET state = %s, "
                    "updated_at = updated_at + interval '1 second' "
                    "WHERE tenant_id = %s AND projection_id = %s",
                    (bad_back, T1, pid),
                    constraint="workorder_projections_guard",
                )
            cur.execute(
                "UPDATE spine.workorder_projections SET state = 'sync_degraded', "
                "updated_at = updated_at + interval '1 second' "
                "WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid),
            )
            cur.execute(
                "UPDATE spine.workorder_projections SET state = 'status_synced', "
                "updated_at = updated_at + interval '1 second' "
                "WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid),
            )

            # Identity re-keying, external_ref tampering, clock regression refused
            self._refused(
                cur,
                "UPDATE spine.workorder_projections SET card_id = %s "
                "WHERE tenant_id = %s AND projection_id = %s",
                (card_other, T1, pid),
                constraint="workorder_projections_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.workorder_projections SET idempotency_key = 'idem-forged' "
                "WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid),
                constraint="workorder_projections_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.workorder_projections SET external_ref = 'WO-FORGED' "
                "WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid),
                constraint="workorder_projections_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.workorder_projections SET updated_at = updated_at - interval '10 seconds' "
                "WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid),
                constraint="workorder_projections_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.workorder_projections SET updated_at = 'infinity' "
                "WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid),
                constraint="workorder_projections_guard",
            )

            # Terminal 'closed' lock
            cur.execute(
                "UPDATE spine.workorder_projections SET state = 'closed', "
                "updated_at = updated_at + interval '1 second' "
                "WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid),
            )
            self._refused(
                cur,
                "UPDATE spine.workorder_projections SET state = 'status_synced', "
                "updated_at = updated_at + interval '1 second' "
                "WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid),
                constraint="workorder_projections_guard",
            )

        with self._txn("owner") as cur:
            card_id, _ = self._make_card_and_report(cur)
            cur.execute(
                "INSERT INTO spine.workorder_projections (tenant_id, card_id, idempotency_key) "
                "VALUES (%s, %s, 'idem-2338-del') RETURNING projection_id",
                (T1, card_id),
            )
            pid = cur.fetchone()[0]
            self._refused(
                cur,
                "TRUNCATE spine.workorder_projections",
                constraint="workorder_projections_no_truncate",
            )
            cur.execute("GRANT DELETE ON spine.workorder_projections TO spine_app")
            cur.execute("SET LOCAL ROLE spine_app")
            self._refused(
                cur,
                "DELETE FROM spine.workorder_projections WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid),
                constraint="workorder_projections_guard",
            )
            cur.execute("RESET ROLE")
            cur.execute("SET LOCAL session_replication_role = replica")
            cur.execute("SET LOCAL ROLE spine_app")
            self._refused(
                cur,
                "DELETE FROM spine.workorder_projections WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid),
                constraint="workorder_projections_guard",
            )
            cur.execute("RESET ROLE")
            cur.execute("SET LOCAL session_replication_role = origin")
            cur.execute(
                "DELETE FROM spine.workorder_projections WHERE tenant_id = %s AND projection_id = %s",
                (T1, pid),
            )
            self.assertEqual(cur.rowcount, 1)

    def test_06_workorder_create_leases_guards_under_spine_app(self):
        # Seed pre-expired fixture rows as superuser, then drop privileges to spine_app in same txn
        with self._txn("owner") as cur:
            card_active, _ = self._make_card_and_report(cur)
            card_expired, _ = self._make_card_and_report(cur)
            card_reacquire, _ = self._make_card_and_report(cur)
            cur.execute(
                "INSERT INTO spine.workorder_create_leases (tenant_id, card_id, claimed_by, claimed_at, expires_at) "
                "VALUES (%s, %s, 'worker-old', now() - interval '10 minutes', now() - interval '1 minute')",
                (T1, card_expired),
            )
            cur.execute(
                "INSERT INTO spine.workorder_create_leases (tenant_id, card_id, claimed_by, claimed_at, expires_at) "
                "VALUES (%s, %s, 'worker-a', now() - interval '10 minutes', now() - interval '1 minute')",
                (T1, card_reacquire),
            )
            cur.execute("SET LOCAL ROLE spine_app")

            # Invalid INSERTs refused (infinity, zero/negative duration, pre-expired, far-future claimed_at, invisible claimed_by)
            self._refused(
                cur,
                "INSERT INTO spine.workorder_create_leases (tenant_id, card_id, claimed_by, expires_at) "
                "VALUES (%s, %s, 'w-1', 'infinity')",
                (T1, card_active),
                constraint="workorder_create_leases_guard",
            )
            self._refused(
                cur,
                "INSERT INTO spine.workorder_create_leases (tenant_id, card_id, claimed_by, expires_at) "
                "VALUES (%s, %s, 'w-1', '9999-12-31T00:00:00Z')",
                (T1, card_active),
                constraint="workorder_create_leases_guard",
            )
            self._refused(
                cur,
                "INSERT INTO spine.workorder_create_leases (tenant_id, card_id, claimed_by, claimed_at, expires_at) "
                "VALUES (%s, %s, 'w-1', now(), now())",
                (T1, card_active),
                constraint="workorder_create_leases_guard",
            )
            self._refused(
                cur,
                "INSERT INTO spine.workorder_create_leases (tenant_id, card_id, claimed_by, claimed_at, expires_at) "
                "VALUES (%s, %s, 'w-1', now() - interval '5 minutes', now() - interval '1 minute')",
                (T1, card_active),
                constraint="workorder_create_leases_guard",
            )
            self._refused(
                cur,
                "INSERT INTO spine.workorder_create_leases (tenant_id, card_id, claimed_by, claimed_at, expires_at) "
                "VALUES (%s, %s, 'w-1', now() + interval '1 hour', now() + interval '2 hours')",
                (T1, card_active),
                constraint="workorder_create_leases_guard",
            )
            for bad_by in ("   ", "\t\n", "\u200b"):
                self._refused(
                    cur,
                    "INSERT INTO spine.workorder_create_leases (tenant_id, card_id, claimed_by, expires_at) "
                    "VALUES (%s, %s, %s, now() + interval '5 minutes')",
                    (T1, card_active, bad_by),
                    constraint="workorder_create_leases_guard",
                )

            # Lawful INSERT and renewal by same claimant
            cur.execute(
                "INSERT INTO spine.workorder_create_leases (tenant_id, card_id, claimed_by, expires_at) "
                "VALUES (%s, %s, 'worker-a', now() + interval '5 minutes')",
                (T1, card_active),
            )
            cur.execute(
                "UPDATE spine.workorder_create_leases SET expires_at = now() + interval '10 minutes' "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_active),
            )

            # Unlawful UPDATEs: infinity, expires_at <= claimed_at, 2-step shortening hijack, direct hijack, rewrite claimed_at
            self._refused(
                cur,
                "UPDATE spine.workorder_create_leases SET expires_at = 'infinity' "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_active),
                constraint="workorder_create_leases_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.workorder_create_leases SET expires_at = '9999-12-31T00:00:00Z' "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_active),
                constraint="workorder_create_leases_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.workorder_create_leases SET expires_at = claimed_at "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_active),
                constraint="workorder_create_leases_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.workorder_create_leases SET expires_at = now() + interval '1 second' "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_active),
                constraint="workorder_create_leases_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.workorder_create_leases SET claimed_by = 'worker-hijack', "
                "claimed_at = now(), expires_at = now() + interval '15 minutes' "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_active),
                constraint="workorder_create_leases_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.workorder_create_leases SET claimed_at = now() - interval '1 hour' "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_active),
                constraint="workorder_create_leases_guard",
            )

            # Backdated claimed_at, expired-to-expired takeover, far-future claimed_at, and invisible claimed_by refused
            self._refused(
                cur,
                "UPDATE spine.workorder_create_leases SET claimed_by = 'worker-new', "
                "claimed_at = now() - interval '2 minutes', expires_at = now() + interval '5 minutes' "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_expired),
                constraint="workorder_create_leases_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.workorder_create_leases SET claimed_by = 'worker-new', "
                "claimed_at = now() - interval '30 seconds', expires_at = now() - interval '10 seconds' "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_expired),
                constraint="workorder_create_leases_guard",
            )
            self._refused(
                cur,
                "UPDATE spine.workorder_create_leases SET claimed_by = 'worker-new', "
                "claimed_at = now() + interval '1 hour', expires_at = now() + interval '2 hours' "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_expired),
                constraint="workorder_create_leases_guard",
            )
            for bad_by in ("\t\n", "\u200b"):
                self._refused(
                    cur,
                    "UPDATE spine.workorder_create_leases SET claimed_by = %s, "
                    "claimed_at = now(), expires_at = now() + interval '5 minutes' "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (bad_by, T1, card_expired),
                    constraint="workorder_create_leases_guard",
                )
            # Lawful takeover after lease expiry by a different claimant succeeds
            cur.execute(
                "UPDATE spine.workorder_create_leases SET claimed_by = 'worker-new', "
                "claimed_at = now(), expires_at = now() + interval '5 minutes' "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_expired),
            )
            # Lawful re-acquisition of own expired lease by same claimant ('worker-a') succeeds
            cur.execute(
                "UPDATE spine.workorder_create_leases SET claimed_by = 'worker-a', "
                "claimed_at = now(), expires_at = now() + interval '5 minutes' "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_reacquire),
            )

        with self._txn("owner") as cur:
            card_del, _ = self._make_card_and_report(cur)
            cur.execute(
                "INSERT INTO spine.workorder_create_leases (tenant_id, card_id, claimed_by, expires_at) "
                "VALUES (%s, %s, 'worker-del', now() + interval '5 minutes')",
                (T1, card_del),
            )
            self._refused(
                cur,
                "TRUNCATE spine.workorder_create_leases",
                constraint="workorder_create_leases_no_truncate",
            )
            cur.execute("GRANT DELETE ON spine.workorder_create_leases TO spine_app")
            cur.execute("SET LOCAL ROLE spine_app")
            self._refused(
                cur,
                "DELETE FROM spine.workorder_create_leases WHERE tenant_id = %s AND card_id = %s",
                (T1, card_del),
                constraint="workorder_create_leases_guard",
            )
            cur.execute("RESET ROLE")
            cur.execute("SET LOCAL session_replication_role = replica")
            cur.execute("SET LOCAL ROLE spine_app")
            self._refused(
                cur,
                "DELETE FROM spine.workorder_create_leases WHERE tenant_id = %s AND card_id = %s",
                (T1, card_del),
                constraint="workorder_create_leases_guard",
            )
            cur.execute("RESET ROLE")
            cur.execute("SET LOCAL session_replication_role = origin")
            cur.execute(
                "DELETE FROM spine.workorder_create_leases WHERE tenant_id = %s AND card_id = %s",
                (T1, card_del),
            )
            self.assertEqual(cur.rowcount, 1)

    def test_07_all_fourteen_triggers_are_enable_always_and_search_path_pinned(self):
        with self._txn("owner") as cur:
            for tbl, trg, fn in GUARDED_TRIGGERS:
                schema, rel = tbl.split(".")
                cur.execute(
                    "SELECT t.tgname, t.tgenabled, p.proname, p.prosecdef, p.proconfig "
                    "FROM pg_catalog.pg_trigger t "
                    "JOIN pg_catalog.pg_class c ON c.oid = t.tgrelid "
                    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
                    "JOIN pg_catalog.pg_proc p ON p.oid = t.tgfoid "
                    "WHERE NOT t.tgisinternal AND n.nspname = %s AND c.relname = %s "
                    "AND t.tgname = %s",
                    (schema, rel, trg),
                )
                rows = cur.fetchall()
                self.assertEqual(len(rows), 1, f"missing trigger {tbl}.{trg}: {rows}")
                tgname, tgenabled, proname, prosecdef, proconfig = rows[0]
                self.assertEqual(tgenabled, "A", f"{tbl}.{tgname} is not ENABLE ALWAYS")
                self.assertEqual(proname, fn)
                self.assertFalse(prosecdef, f"{fn} must not be SECURITY DEFINER")
                self.assertIn(
                    "search_path=pg_catalog, pg_temp",
                    proconfig or [],
                    f"{fn} missing pinned search_path: {proconfig}",
                )


if __name__ == "__main__":
    unittest.main()
