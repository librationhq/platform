"""Attack on #966: console screens that the screen census does not count.

Each case copies the real console sources and the real register into a
temporary folder, adds one fictional operator screen, points the census at
the copy and runs its own public test, `test_every_console_source_is_accounted_for`.
A screen with no row in the register must turn that test red.

The two named forms below compile under the console's strict TypeScript and
render in its own test harness. Vitest collects only `src/**/*.test.tsx`
(`web/vitest.config.ts`), so a `.spec.tsx` file there is production code and
not a test.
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
PLAIN_SCREEN = (
    "import { createElement } from 'react'\n\n"
    "export function Owners() {\n"
    "  return createElement('p', { className: 'esccalm' }, "
    "'Every report on this campus has an owner.')\n"
    "}\n"
)


class TheCensusCountsEveryConsoleScreen(unittest.TestCase):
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

    def assert_red_naming(self, plant):
        planted, text = self.census_verdict(plant)
        self.assertIn(planted, text,
                      f"the operator screen `{planted}` has no row in the register, "
                      "and the census passed")

    def test_the_copy_of_the_real_console_passes_as_it_is(self):
        _, text = self.census_verdict(lambda console: "")
        self.assertEqual(text, "", "the unchanged copy should pass")

    def test_a_tsx_screen_one_folder_down_is_red(self):
        def plant(console):
            (console / "queue").mkdir()
            (console / "queue" / "Appeals.tsx").write_text(JSX_SCREEN, encoding="utf-8")
            return "queue/Appeals.tsx"
        self.assert_red_naming(plant)

    def test_a_screen_named_spec_is_not_a_test_and_needs_a_row(self):
        """BLOCKING. `test_console_screen_census.py:23` drops `*.spec.tsx` as a
        test file. Vitest never collects it, and `Storm.tsx` can import and render it."""
        def plant(console):
            (console / "queue").mkdir()
            (console / "queue" / "Appeals.spec.tsx").write_text(JSX_SCREEN, encoding="utf-8")
            return "queue/Appeals.spec.tsx"
        self.assert_red_naming(plant)

    def test_a_screen_written_without_jsx_needs_a_row(self):
        """BLOCKING. `test_console_screen_census.py:22` reads only `*.tsx`. A `.ts`
        screen built with `createElement` compiles and renders the same way."""
        def plant(console):
            (console / "queue").mkdir()
            (console / "queue" / "Owners.ts").write_text(PLAIN_SCREEN, encoding="utf-8")
            return "queue/Owners.ts"
        self.assert_red_naming(plant)

    @unittest.expectedFailure
    def test_a_screen_in_a_symlinked_folder_needs_a_row(self):
        """EXPECTED_FAILURE: A symlinked folder under the console source root, which no tracked path uses today; Python 3.13+ `rglob` does not descend into it.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_console_screen_census.py
        EXPECTED_FAILURE_PATH: web/src/console
        """
        def plant(console):
            real = console.parent / "queue-sources"
            real.mkdir()
            (real / "Appeals.tsx").write_text(JSX_SCREEN, encoding="utf-8")
            (console / "queue").symlink_to(Path("..") / "queue-sources",
                                           target_is_directory=True)
            return "queue/Appeals.tsx"
        self.assert_red_naming(plant)


if __name__ == "__main__":
    unittest.main()
