"""Keep the dated source register and the panel table complete for the console."""
from datetime import date
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest

from packages.spine.tests.test_console_panel_sentences import TABLE

REPO = Path(__file__).resolve().parents[3]
CONSOLE = REPO / "web" / "src" / "console"
CENSUS = REPO / "design" / "console" / "SCREEN_CENSUS.md"
HEADER = ("| Source | First landed | Scope |", "|---|---|---|")
ROW = re.compile(r"\| `([^`]+\.tsx)` \| ([0-9]{4}-[0-9]{2}-[0-9]{2}) \| (.+) \|")


class ConsoleScreenCensus(unittest.TestCase):
    def assert_census_matches(self, console: Path, census: Path, ruled: set[str]):
        self.assertTrue(census.is_file(), f"missing console source register: {census}")
        sources = {
            path.relative_to(console).as_posix()
            for path in console.rglob("*.tsx")
            if path.is_file() and not path.name.endswith((".test.tsx", ".spec.tsx"))
        }
        dated = set()
        errors = []
        for line_number, line in enumerate(census.read_text(encoding="utf-8").splitlines(), 1):
            line = line.strip()
            if not line.startswith("|") or line in HEADER:
                continue
            row = ROW.fullmatch(line)
            if row is None or not row[3].strip():
                errors.append(f"{census.name}:{line_number}: expected a path, date and scope")
                continue
            name, landed, _scope = row.groups()
            try:
                date.fromisoformat(landed)
            except ValueError:
                errors.append(f"{census.name}:{line_number}: invalid date for {name}")
            if name in dated:
                errors.append(f"duplicate dated census path: {name}")
            dated.add(name)

        for name in sorted(sources - dated - ruled):
            errors.append(f"give {name} a dated row in {census.name}")
        for name in sorted(dated - sources):
            errors.append(f"remove stale dated row from {census.name}: {name}")
        for name in sorted(ruled - sources):
            errors.append(f"panel sentence table refers to a missing console source: {name}")
        for name in sorted(dated & ruled):
            errors.append(f"remove dated row for {name}; the panel sentence table accounts for it")
        self.assertFalse(errors, "\n" + "\n".join(errors))

    def test_every_console_source_is_accounted_for(self):
        ruled = {name for name, _fragments, _drawn in TABLE.values()}
        self.assert_census_matches(CONSOLE, CENSUS, ruled)

    def test_new_sources_require_dates_at_every_depth(self):
        with TemporaryDirectory() as tmp:
            console = Path(tmp) / "console"
            census = Path(tmp) / "SCREEN_CENSUS.md"
            census.write_text("\n".join(HEADER) + "\n", encoding="utf-8")
            for name in ("Example.tsx", "views/Example.tsx", "fixtures/ops/views/Example.tsx"):
                with self.subTest(source=name):
                    path = console / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text("export const Example = () => <div />;\n", encoding="utf-8")
                    with self.assertRaises(AssertionError) as failure:
                        self.assert_census_matches(console, census, set())
                    self.assertIn(f"give {name} a dated row", str(failure.exception))

                    with census.open("a", encoding="utf-8") as register:
                        register.write(f"| `{name}` | 2026-11-22 | Fictional layout preview. |\n")
                    self.assert_census_matches(console, census, set())

    def test_removed_source_requires_removing_its_dated_row(self):
        with TemporaryDirectory() as tmp:
            console = Path(tmp) / "console"
            console.mkdir()
            path = console / "Example.tsx"
            path.touch()
            census = Path(tmp) / "SCREEN_CENSUS.md"
            census.write_text(
                "| `Example.tsx` | 2026-11-22 | Fictional layout preview. |\n",
                encoding="utf-8",
            )
            self.assert_census_matches(console, census, set())

            path.unlink()
            with self.assertRaisesRegex(AssertionError, "remove stale dated row"):
                self.assert_census_matches(console, census, set())

            census.write_text("\n".join(HEADER) + "\n", encoding="utf-8")
            self.assert_census_matches(console, census, set())

    def test_ignores_test_files_and_directories_named_like_sources(self):
        with TemporaryDirectory() as tmp:
            console = Path(tmp) / "console"
            fixtures = console / "fixtures"
            fixtures.mkdir(parents=True)
            (fixtures / "Example.test.tsx").touch()
            (fixtures / "Example.spec.tsx").touch()
            (fixtures / "Example.tsx").mkdir()
            census = Path(tmp) / "SCREEN_CENSUS.md"
            census.write_text("\n".join(HEADER) + "\n", encoding="utf-8")

            self.assert_census_matches(console, census, set())

    def test_a_ruled_source_has_no_second_record(self):
        with TemporaryDirectory() as tmp:
            console = Path(tmp) / "console"
            console.mkdir()
            (console / "Example.tsx").touch()
            census = Path(tmp) / "SCREEN_CENSUS.md"
            census.write_text(
                "| `Example.tsx` | 2026-11-22 | Fictional layout preview. |\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(AssertionError, "panel sentence table accounts for it"):
                self.assert_census_matches(console, census, {"Example.tsx"})

    def test_a_dated_source_requires_a_real_calendar_date(self):
        with TemporaryDirectory() as tmp:
            console = Path(tmp) / "console"
            console.mkdir()
            (console / "Example.tsx").touch()
            census = Path(tmp) / "SCREEN_CENSUS.md"
            census.write_text(
                "| `Example.tsx` | 2026-02-30 | Fictional layout preview. |\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(AssertionError, "invalid date for Example.tsx"):
                self.assert_census_matches(console, census, set())
