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
#: event_literals added at 0002 (the closed vocabulary is schema-global data).
#: The six release tables added at 0005 — PLATFORM VOCABULARY per the
#: in-file tenancy decision (ratified v0 contracts; tenant release-PINNING
#: is tenant-scoped later, the vocabulary itself is not).
GLOBAL_TABLES = {
    "spine.schema_migrations", "spine.event_literals",
    "spine.releases", "spine.taxonomy_leaves", "spine.taxonomy_vocab",
    "spine.ontology_types", "spine.verification_map",
    "spine.verification_params",
}

_CREATE = re.compile(
    r"CREATE TABLE\s+(?P<name>[a-z_][a-z0-9_]*\.[a-z_][a-z0-9_]*)\s*\((?P<body>.*?)\);",
    re.IGNORECASE | re.DOTALL)

#: F-3's COUNTING TRIPWIRE (slice-1 door review): every occurrence of any
#: CREATE-TABLE shape must be classifiable by the strict parser above —
#: IF NOT EXISTS, quoted identifiers, unqualified names, CTAS, SELECT INTO,
#: UNLOGGED, and partition children are all shapes the lint cannot verify,
#: so their mere presence REFUSES the file rather than passing invisibly.
_ANY_CREATE = re.compile(
    r"CREATE\s+(?:GLOBAL\s+|LOCAL\s+|TEMPORARY\s+|TEMP\s+|UNLOGGED\s+)*TABLE",
    re.IGNORECASE)
_SELECT_INTO = re.compile(r"\bSELECT\b[^;]*\bINTO\s+[a-z_\"]", re.IGNORECASE)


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

    def test_counting_tripwire_no_invisible_shapes(self):
        """F-3: a table-creating shape the strict parser cannot classify is a
        refusal, never a silent pass."""
        for p in MIGRATIONS:
            text = p.read_text()
            raw = len(_ANY_CREATE.findall(text))
            strict = len(_CREATE.findall(text))
            self.assertEqual(
                raw, strict,
                f"{p.name}: {raw - strict} CREATE-TABLE shape(s) the lint "
                "cannot classify (IF NOT EXISTS / quoted / unqualified / "
                "CTAS / UNLOGGED / partition child) — rewrite in the strict "
                "shape or extend the parser deliberately")
            self.assertNotRegex(
                text, _SELECT_INTO,
                f"{p.name}: SELECT ... INTO creates a table invisibly — "
                "forbidden shape")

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

    def test_tuple_checks_match_the_model(self):
        """H-5's own law at the schema boundary: 0003's CHECK lists must equal
        the statespec enums byte-for-byte — the model is the source of truth,
        and schema drift from it is refused here, not discovered in prod."""
        from packages.spine.statespec.model import (
            REOPENABLE, Aud, Base, Notice, Overlay, Protect, Resolve)
        sql = next(p for p in MIGRATIONS if p.name.startswith("0003")).read_text()

        def check_list(column: str) -> set[str]:
            m = re.search(
                rf"CHECK \({column} IN \(\s*([^)]+)\)\)", sql, re.DOTALL)
            self.assertIsNotNone(m, f"no CHECK list found for {column}")
            return set(re.findall(r"'([a-z_]+)'", m.group(1)))

        self.assertEqual(check_list("base"), {b.value for b in Base})
        self.assertEqual(check_list("resolve"), {r.value for r in Resolve})
        self.assertEqual(check_list("protect"), {p.value for p in Protect})
        self.assertEqual(check_list("overlay"), {o.value for o in Overlay})
        self.assertEqual(check_list("prior_terminal"),
                         {b.value for b in REOPENABLE})
        self.assertEqual(check_list("status"), {a.value for a in Aud})
        self.assertEqual(check_list("state"), {n.value for n in Notice})

        # G5S3-5: the invariant expressions' embedded sets must also track
        # the model (TERMINALS in I2's base list; OVERLAY_LIVE in its overlay
        # list) — hand-verified once is free to drift silently; this is not.
        from packages.spine.statespec.model import OVERLAY_LIVE, TERMINALS
        i2 = re.search(
            r"CONSTRAINT overlay_blocks_terminals CHECK(.*?)CONSTRAINT ",
            sql, re.DOTALL)
        self.assertIsNotNone(i2)
        base_list, overlay_list = re.findall(r"IN \(([^)]+)\)", i2.group(1))
        self.assertEqual(set(re.findall(r"'([a-z_]+)'", base_list)),
                         {b.value for b in TERMINALS})
        self.assertEqual(set(re.findall(r"'([a-z_]+)'", overlay_list)),
                         {o.value for o in OVERLAY_LIVE})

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
