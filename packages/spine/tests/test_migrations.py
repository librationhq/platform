"""The migration law-lint — D-019's RLS law as a gate (G-5, migration zero).

Landed through v1.20's governed door. Stdlib text-level enforcement of the
laws a server isn't needed to check; the LIVE apply harness (real PostgreSQL
via the recorded Docker protocol, Live rule 2026-07-18) is 0002's named
precondition — this lint is the floor, never the substitute, and says so.

The laws it holds today:
  L1  every CREATE TABLE in spine.* either carries tenant_id or is an
      enumerated GLOBAL control table;
  L2  every non-global table has ENABLE + FORCE ROW LEVEL SECURITY and at
      least one CREATE POLICY;
  L3  migration files are gaplessly numbered and each records itself in
      spine.schema_migrations;
  L4  seeds are fictional-only (@example.edu / 555-01xx registers; the
      demo's PII law carried per D-009) — no real-looking person-data;
  L5  no INSERT carries an inline email/phone outside the fictional
      registers.
"""
from __future__ import annotations

import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

MIGRATIONS = sorted(
    (pathlib.Path(__file__).resolve().parents[3] / "db/migrations").glob("*.sql"))

#: GLOBAL control tables — no tenant rows, no person data, ever. Additions to
#: this list are law changes: reviewed, never convenient.
GLOBAL_TABLES = {"spine.schema_migrations"}

_CREATE = re.compile(
    r"CREATE TABLE\s+(?P<name>[a-z_]+\.[a-z_]+)\s*\((?P<body>.*?)\);",
    re.IGNORECASE | re.DOTALL)


class TestMigrationCorpus(unittest.TestCase):
    def test_migrations_exist_and_gapless(self):
        self.assertTrue(MIGRATIONS, "db/migrations is empty")
        numbers = [int(p.name.split("_")[0]) for p in MIGRATIONS]
        self.assertEqual(numbers, list(range(1, len(numbers) + 1)),
                         f"migration numbering has gaps: {numbers}")

    def test_each_migration_records_itself(self):
        for p in MIGRATIONS:
            text = p.read_text()
            version = p.name.split("_")[0]
            self.assertIn("INSERT INTO spine.schema_migrations", text,
                          f"{p.name}: L3 — no self-record")
            self.assertIn(f"'{version}'", text,
                          f"{p.name}: L3 — records a different version")

    def test_rls_law_every_table(self):
        for p in MIGRATIONS:
            text = p.read_text()
            for m in _CREATE.finditer(text):
                name, body = m.group("name"), m.group("body")
                if name in GLOBAL_TABLES:
                    continue
                self.assertIn("tenant_id", body,
                              f"{p.name}: L1 — {name} lacks tenant_id and is "
                              "not an enumerated global")
                self.assertRegex(
                    text, rf"ALTER TABLE {re.escape(name)} ENABLE ROW LEVEL SECURITY",
                    f"{p.name}: L2 — {name} lacks ENABLE RLS")
                self.assertRegex(
                    text, rf"ALTER TABLE {re.escape(name)} FORCE ROW LEVEL SECURITY",
                    f"{p.name}: L2 — {name} lacks FORCE RLS (never a retrofit, "
                    "never owner-exempt)")
                self.assertRegex(
                    text, rf"CREATE POLICY \w+ ON {re.escape(name)}",
                    f"{p.name}: L2 — {name} has no policy")

    def test_fictional_only_seeds(self):
        email = re.compile(r"[\w.+-]+@([\w-]+\.[\w.-]+)")
        # separator-mandatory so UUID digit runs can never false-match:
        phone = re.compile(r"\b(\d{3})[- .](\d{3})[- .](\d{4})\b")
        for p in MIGRATIONS:
            text = p.read_text()
            for dom in email.findall(text):
                self.assertEqual(dom.lower(), "example.edu",
                                 f"{p.name}: L4 — non-fictional email domain {dom}")
            for _area, exch, last4 in phone.findall(text):
                self.assertTrue(
                    exch == "555" and last4.startswith("01"),
                    f"{p.name}: L5 — phone outside the 555-01xx register")


if __name__ == "__main__":
    unittest.main()
