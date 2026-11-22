"""Independent console wording and layout regressions from PR 575."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
TESTS = Path("packages/spine/tests")
DESIGN = Path("design/console")
SOURCE = Path("web/src/console")
PANEL = "test_console_panel_sentences.py"
LEXICON = "test_console_lexicon.py"


class OperatorWording(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tree = Path(temp.name)
        (self.tree / TESTS).mkdir(parents=True)
        for module in (PANEL, LEXICON):
            shutil.copyfile(ROOT / TESTS / module, self.tree / TESTS / module)
        shutil.copytree(ROOT / "web/src", self.tree / "web/src")
        (self.tree / "db").mkdir()
        (self.tree / "db/migrations").symlink_to(ROOT / "db/migrations", target_is_directory=True)
        (self.tree / DESIGN / "variants").mkdir(parents=True)
        for name in ("DESIGN.md", "SCREEN_CENSUS.md", "variants/LOCK-CANDIDATE-the-quiet-cockpit.html"):
            shutil.copyfile(ROOT / DESIGN / name, self.tree / DESIGN / name)

    def new_screen(self, body):
        path = self.tree / SOURCE / "fixtures/Example.tsx"
        path.parent.mkdir(exist_ok=True)
        path.write_text(body)
        with (self.tree / DESIGN / "SCREEN_CENSUS.md").open("a") as census:
            census.write("\n| `fixtures/Example.tsx` | 2026-11-22 | Fictional layout preview. |\n")

    def check(self, module, expected=None):
        ran = subprocess.run([sys.executable, "-B", str(TESTS / module)], cwd=self.tree,
                             env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
                             capture_output=True, text=True)
        if expected:
            self.assertNotEqual(ran.returncode, 0, "the wording check unexpectedly passed:\n" + ran.stderr)
            self.assertIn(expected, ran.stderr)
        else:
            self.assertEqual(ran.returncode, 0, ran.stderr)


    def test_dated_nested_screen_with_an_optional_numeric_layout_setting(self):
        self.new_screen("""export function Example({width}: {width?: number}) {
  return <section style={{ maxWidth: width ?? 640 }}>Example list</section>
}
""")
        self.check(PANEL)
        self.check(LEXICON)

    def test_dated_nested_screen_with_defaulted_parameter(self):
        self.new_screen("""export function Example({width = 640}: {width?: number}) {
  return <section style={{ maxWidth: width }}>Example list</section>
}
""")
        self.check(PANEL)
        self.check(LEXICON)

    def test_placing_an_existing_ruled_read_message_on_a_new_screen(self):
        self.new_screen("""export function Example() {
  return <p>the read answered with no record</p>
}
""")
        self.check(PANEL, "repeats wording ruled for another surface")

    def test_placing_a_ruled_prompt_on_a_new_screen(self):
        self.new_screen("""export function Example() {
  return <p>Why this notice, in your words</p>
}
""")
        self.check(PANEL, "repeats wording ruled for another surface")

    def test_ordinary_attributes_and_multiple_numeric_style_defaults(self):
        self.new_screen("""export function Example({layout}: {
  layout?: { width?: number; gap?: number; opacity?: number; zIndex?: number }
}) {
  return <section title="Queue overview" aria-description="Layout preview"
    style={{ maxWidth: layout?.width ?? 640, gap: layout?.gap ?? 8,
             opacity: layout?.opacity ?? .5, zIndex: layout?.zIndex ?? -1 }}>
    <input aria-label="Search entries" placeholder="Enter a search term" />
    <img src="/example.png" alt="Example chart" />
  </section>
}
""")
        self.check(PANEL)
        self.check(LEXICON)

    def test_a_style_default_leaves_a_nearby_word_fallback_checked(self):
        self.new_screen("""import { sentence } from '../lexicon'
export function Example({raw, width}: {
  raw: string; width?: number
}) {
  const said = sentence(`notice_state:${raw}`)
  return <section style={{ maxWidth: width ?? 640 }}>
    {said ?? raw + ' in this queue'}
  </section>
}
""")
        self.check(LEXICON, "?? raw + ' in this queue'")

    def test_a_numeric_word_fallback_outside_style_is_rejected(self):
        self.new_screen("""import { sentence } from '../lexicon'
export function Example({raw}: {raw: string}) {
  return <p>{sentence(`notice_state:${raw}`) ?? 640}</p>
}
""")
        self.check(LEXICON, "?? 640}</p>")

    def test_an_existing_ruled_read_message_as_an_attribute(self):
        self.new_screen("""export function Example() {
  return <section title="the read answered with no record">Queue overview</section>
}
""")
        self.check(PANEL, "repeats wording ruled for another surface")

    def test_an_existing_hold_sentence_without_the_jsx_space(self):
        self.new_screen("""export function Example() {
  return <p>The hold is the weight.</p>
}
""")
        self.check(PANEL, "repeats wording ruled for another surface")

    def test_an_existing_hold_sentence_with_a_differently_quoted_space(self):
        self.new_screen("""export function Example() {
  return <p>{" "}The hold is the weight.</p>
}
""")
        self.check(PANEL, "repeats wording ruled for another surface")

    def test_an_additional_use_on_a_screen_that_already_shares_the_read(self):
        with (self.tree / SOURCE / "Ledger.tsx").open("a") as ledger:
            ledger.write('\nexport const Example = () => <p>the read answered with no record</p>\n')
        self.check(PANEL, "repeats wording ruled for another surface")


if __name__ == "__main__":
    unittest.main(verbosity=2)
