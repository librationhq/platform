"""Machine-readable field-purpose manifest guard — Layer B (live PostgreSQL).

Companion to `packages/spine/tests/test_field_purpose_manifest.py` (Layer A,
zero-DB). Separated into its own module so `road/suite.py`'s `no_database()`
runs Layer A automatically inside `road/check-fast`, while this module runs
against live PostgreSQL to verify:
  1. `pg_catalog` column bijection over ALL non-system schemas (using POSIX
     regex `n.nspname !~ '^pg_(toast|temp)'`, never unescaped `LIKE '_'`) and
     ALL persisted relation kinds (`r`, `p`, `f`, `m`).
  2. Live `pg_catalog.pg_trigger` immutability guards (`BEFORE` and `AFTER`
     unconditional DELETE triggers) and `pg_catalog.pg_rewrite` unconditional
     `ON DELETE DO INSTEAD` rules against `retention_basis` in
     `db/field_purposes.toml`.
"""
import copy
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_field_purpose_manifest import (  # noqa: E402
    IN_PLACE_SCRUBBABLE_COLUMNS,
    MANIFEST_PATH,
    MIGRATIONS_DIR,
    derive_columns_from_migrations,
    forbids_delete_unconditionally,
    load_manifest,
    rule_forbids_delete_unconditionally,
    trigger_when_is_unconditional,
    validate_immutable_table_retentions,
    validate_manifest,
)


class FieldPurposeLiveSchema(unittest.TestCase):
    """Layer B (live PostgreSQL): full `pg_catalog` bijection, trigger truth,
    and rolled-back negative-control probes."""

    @classmethod
    def setUpClass(cls):
        import psycopg

        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=False)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    @staticmethod
    def _live_catalog_columns(cur) -> set[tuple[str, str, str]]:
        """Every live user column across ALL non-system schemas and persisted
        relation kinds: ordinary tables (`r`), partitioned tables (`p`),
        foreign tables (`f`), and materialized views (`m`).

        Uses POSIX regex `!~ '^pg_(toast|temp)'` rather than SQL `LIKE` so an
        underscore wildcard never exempts user schemas like `pgxtemp` or
        `pgatoast`.
        """
        cur.execute(
            """
            SELECT n.nspname, c.relname, a.attname
            FROM pg_catalog.pg_class c
            JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
            JOIN pg_catalog.pg_attribute a ON a.attrelid = c.oid
            WHERE c.relkind IN ('r', 'p', 'f', 'm')
              AND a.attnum > 0
              AND NOT a.attisdropped
              AND n.nspname NOT IN ('pg_catalog', 'information_schema')
              AND n.nspname !~ '^pg_(toast|temp)'
            ORDER BY n.nspname, c.relname, a.attnum
            """
        )
        return {(row[0], row[1], row[2]) for row in cur.fetchall()}

    @staticmethod
    def _live_no_delete_tables(cur) -> set[tuple[str, str]]:
        """Every non-system persisted relation carrying an unconditional active
        (`ALWAYS` or `ORIGIN`) `BEFORE` or `AFTER` `DELETE` trigger whose
        function forbids deletion, OR an unconditional active `ON DELETE DO
        INSTEAD` rule (e.g. `DO INSTEAD NOTHING`) in `pg_catalog.pg_rewrite`."""
        cur.execute(
            """
            SELECT n.nspname, c.relname, t.tgname, t.tgtype, p.prosrc,
                   t.tgqual IS NULL AS no_qual,
                   pg_catalog.pg_get_triggerdef(t.oid) AS trigdef
            FROM pg_catalog.pg_trigger t
            JOIN pg_catalog.pg_class c ON c.oid = t.tgrelid
            JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
            JOIN pg_catalog.pg_proc p ON p.oid = t.tgfoid
            WHERE NOT t.tgisinternal
              AND t.tgenabled IN ('A', 'O')
              AND (t.tgtype & 8) <> 0
              AND (t.tgtype & 64) = 0
              AND c.relkind IN ('r', 'p', 'f', 'm')
              AND n.nspname NOT IN ('pg_catalog', 'information_schema')
              AND n.nspname !~ '^pg_(toast|temp)'
            ORDER BY n.nspname, c.relname, t.tgname
            """
        )
        found: set[tuple[str, str]] = set()
        for schema, table, _tgname, tgtype, prosrc, no_qual, trigdef in cur.fetchall():
            # Audit both WHEN-less triggers and tautological WHEN clauses
            # (e.g. WHEN (true), WHEN (NOT false), WHEN (OLD IS NOT DISTINCT FROM OLD)).
            if not no_qual and not trigger_when_is_unconditional(trigdef):
                continue
            # RETURN NULL suppresses DELETE only on BEFORE ... FOR EACH ROW
            # triggers ((tgtype & 2) <> 0 AND (tgtype & 1) <> 0); RAISE aborts
            # on both BEFORE and AFTER (row or statement) triggers.
            is_before_row = bool((tgtype & 2) and (tgtype & 1))
            if forbids_delete_unconditionally(prosrc, is_before_row=is_before_row):
                found.add((schema, table))

        cur.execute(
            """
            SELECT n.nspname, c.relname, r.rulename, pg_catalog.pg_get_ruledef(r.oid)
            FROM pg_catalog.pg_rewrite r
            JOIN pg_catalog.pg_class c ON c.oid = r.ev_class
            JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
            WHERE r.ev_type = '4'
              AND r.is_instead
              AND r.ev_enabled IN ('A', 'O')
              AND c.relkind IN ('r', 'p', 'f', 'm')
              AND n.nspname NOT IN ('pg_catalog', 'information_schema')
              AND n.nspname !~ '^pg_(toast|temp)'
            ORDER BY n.nspname, c.relname, r.rulename
            """
        )
        for schema, table, _rulename, ruledef in cur.fetchall():
            if rule_forbids_delete_unconditionally(ruledef):
                found.add((schema, table))
        return found

    def test_live_catalog_matches_manifest_and_static_parser_100_percent(self):
        with self.conn.cursor() as cur:
            live_cols = self._live_catalog_columns(cur)
        self.conn.rollback()

        static_cols = derive_columns_from_migrations(MIGRATIONS_DIR)
        self.assertEqual(
            static_cols,
            live_cols,
            "static migration parser diverged from live PostgreSQL pg_catalog: "
            f"only_static={sorted(static_cols - live_cols)}, "
            f"only_live={sorted(live_cols - static_cols)}",
        )

        manifest = load_manifest(MANIFEST_PATH)
        errors = validate_manifest(manifest, live_cols)
        self.assertEqual(
            errors,
            [],
            "db/field_purposes.toml drifted from live PostgreSQL pg_catalog:\n"
            + "\n".join(errors[:40]),
        )

    def test_live_immutability_triggers_match_manifest_retention_basis(self):
        with self.conn.cursor() as cur:
            no_del_tables = self._live_no_delete_tables(cur)
        self.conn.rollback()

        # Non-vacuity: the migrated schema carries dozens of ENABLE ALWAYS no-DELETE tables
        self.assertGreaterEqual(len(no_del_tables), 45)
        for schema, table, _col in IN_PLACE_SCRUBBABLE_COLUMNS:
            self.assertIn(
                (schema, table),
                no_del_tables,
                f"in-place scrub allowlist references {schema}.{table} which "
                "has no unconditional ENABLE ALWAYS no-DELETE trigger",
            )

        manifest = load_manifest(MANIFEST_PATH)
        errors = validate_immutable_table_retentions(manifest, no_del_tables)
        self.assertEqual(
            errors,
            [],
            "db/field_purposes.toml retention_basis contradicts live PG "
            "ENABLE ALWAYS no-DELETE triggers:\n" + "\n".join(errors[:40]),
        )

    def test_live_catalog_mutation_catches_undocumented_column(self):
        manifest = load_manifest(MANIFEST_PATH)
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    "ALTER TABLE spine.reports "
                    "ADD COLUMN undocumented_probe text"
                )
                mutated_cols = self._live_catalog_columns(cur)
        finally:
            self.conn.rollback()

        errors = validate_manifest(manifest, mutated_cols)
        self.assertTrue(
            any("undocumented column spine.reports.undocumented_probe" in e for e in errors),
            f"expected live mutation check to catch undocumented_probe, got: {errors}",
        )

    def test_live_catalog_mutation_catches_pgxtemp_and_pgatoast_schemas(self):
        """Negative control for the SQL LIKE '_' wildcard bypass: schemas
        named `pgxtemp` and `pgatoast` MUST NOT be mistaken for `pg_temp*` /
        `pg_toast*`."""
        manifest = load_manifest(MANIFEST_PATH)
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    "CREATE SCHEMA pgxtemp "
                    "CREATE TABLE people_leak (id uuid, secret_phone text)"
                )
                cur.execute(
                    "CREATE SCHEMA pgatoast "
                    "CREATE TABLE shadow_leak (secret_note text)"
                )
                mutated_cols = self._live_catalog_columns(cur)
        finally:
            self.conn.rollback()

        errors = validate_manifest(manifest, mutated_cols)
        self.assertTrue(
            any("undocumented column pgxtemp.people_leak.secret_phone" in e for e in errors),
            f"expected live catalog check to catch pgxtemp table, got: {errors}",
        )
        self.assertTrue(
            any("undocumented column pgatoast.shadow_leak.secret_note" in e for e in errors),
            f"expected live catalog check to catch pgatoast table, got: {errors}",
        )

    def test_live_catalog_mutation_catches_new_schema_and_materialized_view(self):
        manifest = load_manifest(MANIFEST_PATH)
        try:
            with self.conn.cursor() as cur:
                cur.execute("CREATE SCHEMA probe_extra")
                cur.execute(
                    "CREATE TABLE probe_extra.leaked (secret_note text)"
                )
                cur.execute(
                    "CREATE MATERIALIZED VIEW probe_extra.leaked_mv "
                    "AS SELECT 1 AS leaked_col"
                )
                mutated_cols = self._live_catalog_columns(cur)
        finally:
            self.conn.rollback()

        errors = validate_manifest(manifest, mutated_cols)
        self.assertTrue(
            any("undocumented column probe_extra.leaked.secret_note" in e for e in errors),
            f"expected live catalog check to catch new-schema table, got: {errors}",
        )
        self.assertTrue(
            any("undocumented column probe_extra.leaked_mv.leaked_col" in e for e in errors),
            f"expected live catalog check to catch materialized view, got: {errors}",
        )

    def test_live_immutability_trigger_probe_catches_retention_lie(self):
        """Negative control proving `pg_trigger` verification catches a
        manifest claiming deletable retention on an ENABLE ALWAYS no-DELETE table."""
        manifest = copy.deepcopy(load_manifest(MANIFEST_PATH))
        manifest["probe_imm"] = {
            "kept_secret": {
                "id": {
                    "purpose": "Primary key for rolled-back live immutability probe.",
                    "data_class": "structural",
                    "retention_basis": "permanent_proof",
                },
                "secret_note": {
                    "purpose": "Probe column falsely claiming deletable retention.",
                    "data_class": "member_content",
                    "retention_basis": "member_record_redacted_on_deletion",
                },
            }
        }
        try:
            with self.conn.cursor() as cur:
                cur.execute("CREATE SCHEMA probe_imm")
                cur.execute(
                    "CREATE TABLE probe_imm.kept_secret "
                    "(id uuid PRIMARY KEY, secret_note text)"
                )
                cur.execute(
                    "CREATE FUNCTION probe_imm.forbid_del() RETURNS trigger "
                    "LANGUAGE plpgsql AS $$ BEGIN "
                    "RAISE EXCEPTION 'probe_imm.kept_secret is never deleted'; "
                    "END $$"
                )
                cur.execute(
                    "CREATE TRIGGER kept_secret_no_del "
                    "BEFORE DELETE ON probe_imm.kept_secret "
                    "FOR EACH ROW EXECUTE FUNCTION probe_imm.forbid_del()"
                )
                cur.execute(
                    "ALTER TABLE probe_imm.kept_secret "
                    "ENABLE ALWAYS TRIGGER kept_secret_no_del"
                )
                no_del_tables = self._live_no_delete_tables(cur)
        finally:
            self.conn.rollback()

        self.assertIn(("probe_imm", "kept_secret"), no_del_tables)
        errors = validate_immutable_table_retentions(manifest, no_del_tables)
        self.assertTrue(
            any("probe_imm.kept_secret.secret_note" in e and "no-DELETE" in e for e in errors),
            f"expected live pg_trigger check to catch retention lie, got: {errors}",
        )

    def test_live_no_delete_detects_after_trigger_before_return_null_and_rewrite_rule(self):
        """Round 2 P1-2 negative controls: AFTER DELETE default-level RAISE,
        BEFORE DELETE FOR EACH ROW RETURN NULL, ON DELETE DO INSTEAD NOTHING
        rule, plus positive control for '--' inside a string literal."""
        manifest = copy.deepcopy(load_manifest(MANIFEST_PATH))
        for tbl in (
            "after_raise",
            "before_ret_null",
            "rule_instead_nothing",
            "when_true_raise",
            "rule_where_true",
            "loop_raise",
        ):
            manifest.setdefault("probe_r2", {})[tbl] = {
                "id": {
                    "purpose": "Primary key for rolled-back Round 2 no-delete probe.",
                    "data_class": "structural",
                    "retention_basis": "permanent_proof",
                },
                "secret_note": {
                    "purpose": "Probe column falsely claiming deletable retention.",
                    "data_class": "member_content",
                    "retention_basis": "member_record_redacted_on_deletion",
                },
            }
        try:
            with self.conn.cursor() as cur:
                cur.execute("CREATE SCHEMA probe_r2")
                # 1. AFTER DELETE trigger using default-level RAISE '...'
                cur.execute(
                    "CREATE TABLE probe_r2.after_raise "
                    "(id uuid PRIMARY KEY, secret_note text)"
                )
                cur.execute(
                    "CREATE FUNCTION probe_r2.forbid_after() RETURNS trigger "
                    "LANGUAGE plpgsql AS $$ BEGIN RAISE 'after no delete'; END $$"
                )
                cur.execute(
                    "CREATE TRIGGER trg_after_raise "
                    "AFTER DELETE ON probe_r2.after_raise "
                    "FOR EACH ROW EXECUTE FUNCTION probe_r2.forbid_after()"
                )
                # 2. BEFORE DELETE FOR EACH ROW trigger returning NULL
                cur.execute(
                    "CREATE TABLE probe_r2.before_ret_null "
                    "(id uuid PRIMARY KEY, secret_note text)"
                )
                cur.execute(
                    "CREATE FUNCTION probe_r2.swallow_del() RETURNS trigger "
                    "LANGUAGE plpgsql AS $$ BEGIN RETURN NULL; END $$"
                )
                cur.execute(
                    "CREATE TRIGGER trg_before_ret_null "
                    "BEFORE DELETE ON probe_r2.before_ret_null "
                    "FOR EACH ROW EXECUTE FUNCTION probe_r2.swallow_del()"
                )
                # 3. ON DELETE DO INSTEAD NOTHING rewrite rule
                cur.execute(
                    "CREATE TABLE probe_r2.rule_instead_nothing "
                    "(id uuid PRIMARY KEY, secret_note text)"
                )
                cur.execute(
                    "CREATE RULE no_del_rule AS ON DELETE TO "
                    "probe_r2.rule_instead_nothing DO INSTEAD NOTHING"
                )
                # 4. BEFORE DELETE ... WHEN (true) tautological trigger
                cur.execute(
                    "CREATE TABLE probe_r2.when_true_raise "
                    "(id uuid PRIMARY KEY, secret_note text)"
                )
                cur.execute(
                    "CREATE TRIGGER trg_when_true "
                    "BEFORE DELETE ON probe_r2.when_true_raise "
                    "FOR EACH ROW WHEN (true) EXECUTE FUNCTION probe_r2.forbid_after()"
                )
                # 5. ON DELETE WHERE true DO INSTEAD NOTHING tautological rule
                cur.execute(
                    "CREATE TABLE probe_r2.rule_where_true "
                    "(id uuid PRIMARY KEY, secret_note text)"
                )
                cur.execute(
                    "CREATE RULE no_del_where_true AS ON DELETE TO "
                    "probe_r2.rule_where_true WHERE true DO INSTEAD NOTHING"
                )
                # 6. Unconditional LOOP RAISE trigger
                cur.execute(
                    "CREATE TABLE probe_r2.loop_raise "
                    "(id uuid PRIMARY KEY, secret_note text)"
                )
                cur.execute(
                    "CREATE FUNCTION probe_r2.forbid_loop() RETURNS trigger "
                    "LANGUAGE plpgsql AS $$ BEGIN LOOP RAISE EXCEPTION 'no del'; END LOOP; END $$"
                )
                cur.execute(
                    "CREATE TRIGGER trg_loop_raise "
                    "BEFORE DELETE ON probe_r2.loop_raise "
                    "FOR EACH ROW EXECUTE FUNCTION probe_r2.forbid_loop()"
                )
                # 7. Positive control: allows DELETE despite '--' in UPDATE error literal
                cur.execute(
                    "CREATE TABLE probe_r2.allows_del "
                    "(id uuid PRIMARY KEY, secret_note text)"
                )
                cur.execute(
                    "CREATE FUNCTION probe_r2.no_update_only() RETURNS trigger "
                    "LANGUAGE plpgsql AS $$ BEGIN "
                    "IF TG_OP = 'UPDATE' THEN RAISE EXCEPTION 'no update -- see docs'; "
                    "END IF; RETURN OLD; END $$"
                )
                cur.execute(
                    "CREATE TRIGGER trg_no_update_only "
                    "BEFORE UPDATE OR DELETE ON probe_r2.allows_del "
                    "FOR EACH ROW EXECUTE FUNCTION probe_r2.no_update_only()"
                )
                no_del_tables = self._live_no_delete_tables(cur)
        finally:
            self.conn.rollback()

        for tbl in (
            "after_raise",
            "before_ret_null",
            "rule_instead_nothing",
            "when_true_raise",
            "rule_where_true",
            "loop_raise",
        ):
            self.assertIn(("probe_r2", tbl), no_del_tables)
        self.assertNotIn(("probe_r2", "allows_del"), no_del_tables)
        errors = validate_immutable_table_retentions(manifest, no_del_tables)
        for tbl in (
            "after_raise",
            "before_ret_null",
            "rule_instead_nothing",
            "when_true_raise",
            "rule_where_true",
            "loop_raise",
        ):
            self.assertTrue(
                any(f"probe_r2.{tbl}.secret_note" in e and "no-DELETE" in e for e in errors),
                f"expected no-DELETE contradiction for {tbl}, got: {errors}",
            )


if __name__ == "__main__":
    unittest.main()
