"""Attack on #966, round two: what the repaired screen census still skips.

Each case copies the real console sources and the real register into a
temporary folder, changes one thing, points the census at the copy and runs
its own public test, `test_every_console_source_is_accounted_for`.

Round one's linked-folder finding is cured by refusal: any link under the
console turns the census red by its own name, and its target stays unread.
The expected failure below is a new, narrower residual. A file whose name ends
in `.d.ts` is skipped as a type declaration, but nothing checks that it holds
only types: `web/tsconfig.json` sets `skipLibCheck`, so strict `tsc` accepts
runtime code there, and Vite imports, renders and bundles it.
"""
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from packages.spine.tests import test_console_screen_census as census

JSX_SCREEN = (
    "export function Appeals() {\n"
    "  return <p className=\"esccalm\">Every appeal on this campus has been answered.</p>\n"
    "}\n"
)
RUNTIME_IN_A_DECLARATION = (
    "import { createElement } from 'react'\n\n"
    "export function Owners() {\n"
    "  return createElement('p', { className: 'esccalm' }, "
    "'Every report on this campus has an owner.')\n"
    "}\n"
)


class TheRepairedCensusStillCountsEveryConsoleScreen(unittest.TestCase):
    def census_verdict(self, plant):
        """Run the census's own test on a copy of the real console after `plant(console)`."""
        with tempfile.TemporaryDirectory() as tmp:
            console = Path(tmp) / "web" / "src" / "console"
            shutil.copytree(census.CONSOLE, console, symlinks=True)
            register = Path(tmp) / "SCREEN_CENSUS.md"
            shutil.copyfile(census.CENSUS, register)
            planted = plant(console)
            result = unittest.TestResult()
            with mock.patch.object(census, "CONSOLE", console), \
                    mock.patch.object(census, "CENSUS", register):
                census.ConsoleScreenCensus(
                    "test_every_console_source_is_accounted_for").run(result)
            text = "\n".join(t for _, t in result.failures + result.errors)
            return planted, text

    def test_the_copy_of_the_real_console_passes_as_it_is(self):
        _, text = self.census_verdict(lambda console: "")
        self.assertEqual(text, "", "the unchanged copy should pass")

    def test_a_linked_folder_turns_the_census_red_by_its_own_name(self):
        """Round one's Finding 2, cured by refusal rather than by reading the target."""
        def plant(console):
            real = console.parent / "queue-sources"
            real.mkdir()
            (real / "Appeals.tsx").write_text(JSX_SCREEN, encoding="utf-8")
            (console / "queue").symlink_to(Path("..") / "queue-sources",
                                           target_is_directory=True)
            return "queue"
        planted, text = self.census_verdict(plant)
        self.assertIn(f"unsupported linked console path: {planted}", text)

    @unittest.expectedFailure
    def test_a_declaration_named_file_that_renders_needs_a_row(self):
        """EXPECTED_FAILURE: A console file named `.d.ts` that holds runtime code. TypeScript forbids it (TS1183) only when declaration files are checked, and web/tsconfig.json skips them.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_console_screen_census.py
        EXPECTED_FAILURE_PATH: web/src/console
        EXPECTED_FAILURE_PATH: web/tsconfig.json
        """
        def plant(console):
            (console / "queue").mkdir()
            (console / "queue" / "Owners.d.ts").write_text(
                RUNTIME_IN_A_DECLARATION, encoding="utf-8")
            return "queue/Owners.d.ts"
        planted, text = self.census_verdict(plant)
        self.assertIn(planted, text,
                      f"`{planted}` renders an operator screen and has no row, "
                      "and the census passed")


if __name__ == "__main__":
    unittest.main()
