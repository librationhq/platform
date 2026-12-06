"""Machine-readable field-purpose manifest guard — Layer B (live PostgreSQL).

Companion to `packages/spine/tests/test_field_purpose_manifest.py` (Layer A,
zero-DB). Separated into its own module so `road/suite.py`'s `no_database()`
runs Layer A automatically inside `road/check-fast`, while this module runs
against live PostgreSQL to verify `pg_catalog` over ALL non-system schemas
and ALL persisted relation kinds (`r`, `p`, `f`, `m`).
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_field_purpose_manifest import (  # noqa: E402
    MANIFEST_PATH,
    MIGRATIONS_DIR,
    derive_columns_from_migrations,
    load_manifest,
    validate_manifest,
)


class FieldPurposeLiveSchema(unittest.TestCase):
    """Layer B (live PostgreSQL): full `pg_catalog` bijection and rolled-back probes."""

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
        foreign tables (`f`), and materialized views (`m`)."""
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
              AND n.nspname NOT LIKE 'pg_toast%'
              AND n.nspname NOT LIKE 'pg_temp%'
            ORDER BY n.nspname, c.relname, a.attnum
            """
        )
        return {(row[0], row[1], row[2]) for row in cur.fetchall()}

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


if __name__ == "__main__":
    unittest.main()
