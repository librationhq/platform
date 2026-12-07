"""Zero-DB contract witnesses for #841: the waiting-alarm read uses a leakproof
partial index on `spine.intake_overflow` so `spine_app` (under FORCE RLS) never
scans unrelated waiting rows under the web door's channel lock.

Why a GENERATED ALWAYS STORED `uuid` column (`contested_report_id`) rather than
a raw jsonb expression index: `spine.intake_overflow` carries FORCE ROW LEVEL
SECURITY (`tenant_id = spine.current_tenant()`, security level 0). PostgreSQL
only pushes user-level (`security_level > 0`) predicates and join clauses into
partial-index matching or index scan conditions when every operator/function in
the clause is LEAKPROOF. `jsonb_exists` (`?`), `jsonb_object_field` (`->`),
`jsonb_object_field_text` (`->>`), and `uuid::text` (`CoerceViaIO`) are not
leakproof, so a raw jsonb expression index or `::text` join cannot be pushed
into an index scan under `spine_app`. Deriving `contested_report_id uuid` as a
stored generated column (the same single-source-of-truth pattern as 0010's
`source_channel`) makes every predicate and join operator in `_ALARM_WAITS_SQL`
plain leakproof `uuid_eq` / `texteq` / `IS NULL` / `IS NOT NULL`, and scrubs
automatically to NULL when a done row's payload is scrubbed (ruling 160).
"""
import pathlib
import re
import sys
import tomllib
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.route import apply  # noqa: E402
from packages.spine.tests import test_overflow_mark_and_scrub as scrub  # noqa: E402
from packages.spine.tests.sqltext import strip_comments  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[3]
MIGRATION = ROOT / "db/migrations/0153_intake_overflow_appeal_report_index.sql"
LEDGER = ROOT / "db/migrations/0153_intake_overflow_appeal_report_index.ledger.toml"


def _norm(sql: str) -> str:
    return re.sub(r"\s+", " ", sql).strip()


class WaitingAlarmIndexContractTest(unittest.TestCase):

    def test_migration_defines_generated_uuid_column_and_partial_index(self):
        self.assertTrue(MIGRATION.is_file(), f"missing {MIGRATION.name}")
        self.assertTrue(LEDGER.is_file(), f"missing {LEDGER.name}")
        sql = _norm(strip_comments(MIGRATION.read_text(encoding="utf-8")))

        col = re.search(
            r"ALTER TABLE spine\.intake_overflow ADD COLUMN "
            r"contested_report_id uuid GENERATED ALWAYS AS \((.+?)\) STORED;",
            sql,
        )
        self.assertIsNotNone(
            col,
            "0153 must add contested_report_id uuid GENERATED ALWAYS ... STORED",
        )
        expr = col.group(1)
        self.assertIn("CASE WHEN", expr)
        self.assertIn("payload->'appeal'->>'report_id'", expr)
        self.assertIn("::uuid", expr)

        idx = re.search(
            r"CREATE INDEX intake_overflow_waiting_contested_report "
            r"ON spine\.intake_overflow \(([^)]+)\) WHERE ([^;]+);",
            sql,
        )
        self.assertIsNotNone(
            idx,
            "0153 must create partial index intake_overflow_waiting_contested_report",
        )
        cols = [c.strip() for c in idx.group(1).split(",")]
        self.assertEqual(cols, ["tenant_id", "contested_report_id"])
        pred = idx.group(2)
        for required in (
            "drained_at IS NULL",
            "priority = 'tripwire_lexicon'",
            "contested_report_id IS NOT NULL",
        ):
            self.assertIn(required, pred)
        for non_leakproof in ("->", "->>", "?", "::text"):
            self.assertNotIn(
                non_leakproof,
                pred,
                f"partial index predicate carries non-leakproof {non_leakproof!r}",
            )

        self.assertIn("INSERT INTO spine.schema_migrations", sql)
        self.assertIn("'0153'", sql)

        ledger = tomllib.loads(LEDGER.read_text(encoding="utf-8"))
        self.assertEqual(
            ledger,
            {"weakenings": [], "always_triggers": 0, "enable_rls": 0},
        )

    def test_alarm_waits_sql_aligns_with_partial_index_and_stays_leakproof(self):
        sql = _norm(apply._ALARM_WAITS_SQL)
        # Existing tests hook/patch these exact structural markers and 2 params.
        self.assertTrue(sql.startswith("SELECT EXISTS"), sql)
        self.assertIn("FROM spine.intake_overflow o", sql)
        self.assertEqual(sql.count("%s"), 2, sql)

        # Leakproof join and restriction clauses matching the partial index.
        for clause in (
            "r.tenant_id = o.tenant_id",
            "r.report_id = o.contested_report_id",
            "o.tenant_id = %s",
            "o.drained_at IS NULL",
            "o.priority = 'tripwire_lexicon'",
            "o.contested_report_id IS NOT NULL",
            "r.card_id = %s",
        ):
            self.assertIn(clause, sql)

        for non_leakproof in ("->", "->>", "?", "::text"):
            self.assertNotIn(
                non_leakproof,
                sql,
                f"_ALARM_WAITS_SQL still carries non-leakproof {non_leakproof!r}; "
                "PostgreSQL RLS blocks index pushdown for non-leakproof clauses",
            )

    def test_generated_column_uuid_regex_admits_uuids_and_rejects_poison(self):
        sql = strip_comments(MIGRATION.read_text(encoding="utf-8"))
        m = re.search(r"~\s*'([^']+)'", sql)
        self.assertIsNotNone(m, "0153 must guard ::uuid cast with a regex")
        pattern = m.group(1)
        self.assertTrue(pattern.startswith("^") and pattern.endswith("$"), pattern)
        # PostgreSQL POSIX ERE `$` matches end-of-string (not before '\n').
        compiled = re.compile(r"\A" + pattern[1:-1] + r"\Z")

        sample = str(uuid.uuid4())
        for good in (sample, sample.upper(), "00000000-0000-4000-8000-000000000001"):
            self.assertIsNotNone(compiled.match(good), f"rejected valid UUID {good!r}")

        for poison in (
            "",
            "not-a-uuid",
            "12345",
            sample[:-1],
            sample + "0",
            sample.replace("-", ""),
            " " + sample,
            sample + " ",
            sample + "\n",
            "zzzzzzzz-zzzz-zzzz-zzzz-zzzzzzzzzzzz",
        ):
            self.assertIsNone(compiled.match(poison), f"admitted poison {poison!r}")

    def test_overflow_scrub_columns_accounts_for_contested_report_id(self):
        self.assertIn("contested_report_id", scrub.COLUMNS)
        # test_overflow_mark_and_scrub asserts none of these scrubbed-payload
        # tokens appear anywhere in json.dumps(row) of a done row.
        for forbidden in ("appeal", "direct", "relay", "evening"):
            self.assertNotIn(forbidden, "contested_report_id")


if __name__ == "__main__":
    unittest.main()
