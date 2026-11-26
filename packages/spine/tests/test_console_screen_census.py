"""Keep the dated source register and the panel table complete for the console."""
from datetime import date
from pathlib import Path
import re
from stat import S_ISLNK, S_ISREG
from tempfile import TemporaryDirectory
import unittest

from packages.spine.tests.test_console_panel_sentences import TABLE

REPO = Path(__file__).resolve().parents[3]
CONSOLE = REPO / "web" / "src" / "console"
CENSUS = REPO / "design" / "console" / "SCREEN_CENSUS.md"
HEADER = ("| Source | First landed | Scope |", "|---|---|---|")
ROW = re.compile(r"\| `([^`]+)` \| ([0-9]{4}-[0-9]{2}-[0-9]{2}) \| (.+) \|")
SCRIPT_SUFFIXES = {".ts", ".tsx", ".mts", ".cts", ".js", ".jsx", ".mjs", ".cjs"}
# web/vitest.config.ts collects src/**/*.test.tsx. Declarations carry only types.
EXCLUDED_SUFFIXES = (".test.tsx", ".d.ts", ".d.mts", ".d.cts")


class ConsoleScreenCensus(unittest.TestCase):
    def assert_census_matches(self, console: Path, census: Path, ruled: set[str]):
        self.assertFalse(census.is_symlink(), "unsupported linked console source register")
        self.assertTrue(census.is_file(), f"missing console source register: {census}")
        self.assertFalse(console.is_symlink(), "unsupported linked console root")
        self.assertTrue(console.is_dir(), f"missing console source directory: {console}")

        sources = set()
        errors = []
        for folder, _, files in console.walk(
            on_error=lambda error: errors.append(f"cannot enumerate console sources: {error}")
        ):
            # Path.walk with its default puts symlinked directories in files.
            for filename in files:
                path = folder / filename
                name = path.relative_to(console).as_posix()
                mode = path.lstat().st_mode
                if S_ISLNK(mode):
                    errors.append(f"unsupported linked console path: {name}")
                elif (S_ISREG(mode) and path.suffix in SCRIPT_SUFFIXES
                      and not filename.endswith(EXCLUDED_SUFFIXES)):
                    sources.add(name)

        dated = set()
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

    def test_all_script_sources_need_rows_including_spec_files(self):
        # Review #966, witness a43216eb: .spec.tsx and .ts can both render.
        with TemporaryDirectory() as tmp:
            console = Path(tmp) / "console"
            fixtures = console / "fixtures"
            fixtures.mkdir(parents=True)
            census = Path(tmp) / "SCREEN_CENSUS.md"
            census.write_text("\n".join(HEADER) + "\n", encoding="utf-8")
            for suffix in (".spec.tsx", ".ts", ".mts", ".cts", ".js", ".jsx", ".mjs", ".cjs"):
                with self.subTest(suffix=suffix):
                    filename = f"Example{suffix}"
                    (fixtures / filename).touch()
                    name = f"fixtures/{filename}"
                    with self.assertRaises(AssertionError) as failure:
                        self.assert_census_matches(console, census, set())
                    self.assertIn(f"give {name} a dated row", str(failure.exception))
                    with census.open("a", encoding="utf-8") as register:
                        register.write(f"| `{name}` | 2026-11-22 | Fictional source. |\n")
                    self.assert_census_matches(console, census, set())

    def test_linked_console_paths_are_reported_without_traversal(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            console = root / "console"
            console.mkdir()
            sibling = root / "sibling"
            sibling.mkdir()
            (sibling / "Outside.tsx").touch()
            (console / "queue").symlink_to(Path("..") / "sibling", target_is_directory=True)
            (console / "Broken.tsx").symlink_to(Path("..") / "missing")
            census = root / "SCREEN_CENSUS.md"
            census.write_text("\n".join(HEADER) + "\n", encoding="utf-8")

            with self.assertRaises(AssertionError) as failure:
                self.assert_census_matches(console, census, set())
            self.assertIn("unsupported linked console path: queue", str(failure.exception))
            self.assertIn("unsupported linked console path: Broken.tsx", str(failure.exception))
            self.assertNotIn("Outside.tsx", str(failure.exception))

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

    def test_ignores_collected_tests_declarations_and_directories(self):
        with TemporaryDirectory() as tmp:
            console = Path(tmp) / "console"
            fixtures = console / "fixtures"
            fixtures.mkdir(parents=True)
            (fixtures / "Example.test.tsx").touch()
            (fixtures / "Example.d.ts").touch()
            (fixtures / "Example.d.mts").touch()
            (fixtures / "Example.d.cts").touch()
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
