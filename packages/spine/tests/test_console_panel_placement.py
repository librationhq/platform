"""Fictional screen census and panel placement cases from the #575 review."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
PANEL = Path("packages/spine/tests/test_console_panel_sentences.py")
PARSER = PANEL.with_name("console_panel_text.cjs")
CONSOLE = Path("web/src/console")
DESIGN = Path("design/console")
CENSUS = DESIGN / "SCREEN_CENSUS.md"


class PanelPlacement(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.tree = Path(temporary.name)
        shutil.copytree(ROOT / CONSOLE, self.tree / CONSOLE)
        (self.tree / PANEL.parent).mkdir(parents=True)
        shutil.copyfile(ROOT / PANEL, self.tree / PANEL)
        shutil.copyfile(ROOT / PARSER, self.tree / PARSER)
        (self.tree / "web/node_modules").symlink_to(ROOT / "web/node_modules", target_is_directory=True)
        for path in (CENSUS, DESIGN / "DESIGN.md",
                     DESIGN / "variants/LOCK-CANDIDATE-the-quiet-cockpit.html"):
            (self.tree / path.parent).mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, self.tree / path)

    def new_screen(self, name, body, dated=True):
        screen = self.tree / CONSOLE / name
        screen.parent.mkdir(parents=True, exist_ok=True)
        screen.write_text(body)
        if dated:
            with (self.tree / CENSUS).open("a") as census:
                census.write(f"\n| `{name}` | 2026-11-22 | Fictional layout preview. |\n")

    def check_panel(self, expected=None):
        result = subprocess.run([sys.executable, "-B", str(PANEL)], cwd=self.tree,
                                capture_output=True, text=True)
        if expected is None:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0,
                                "the panel checks unexpectedly passed:\n" + result.stderr)
            self.assertIn(expected, result.stderr)

    def test_existing_shared_sentences_still_pass(self):
        self.check_panel()

    def test_a_dated_top_level_screen_with_ordinary_copy_passes(self):
        self.new_screen("Example.tsx",
                        'export const Example = () => <p>Queue overview</p>\n')
        self.check_panel()

    def test_a_dated_nested_screen_with_ordinary_attributes_passes(self):
        self.new_screen("fixtures/Example.tsx", """export function Example() {
  return <section title="Queue overview" aria-description="Layout preview">
    <input aria-label="Search entries" placeholder="Enter a search term" />
    <img src="/example.png" alt="Example chart" />
  </section>
}
""")
        self.check_panel()

    def test_an_undated_nested_screen_is_rejected(self):
        self.new_screen("fixtures/Example.tsx",
                        'export const Example = () => <p>Queue overview</p>\n',
                        dated=False)
        self.check_panel("give new console surfaces a date in SCREEN_CENSUS.md")

    def test_placing_an_existing_ruled_read_message_on_a_new_screen(self):
        self.new_screen("fixtures/Example.tsx", """export function Example() {
  return <p>the read answered with no record</p>
}
""")
        self.check_panel("repeats wording ruled for another surface")

    def test_emphasis_inside_a_ruled_read_warning_on_a_new_screen(self):
        self.new_screen("fixtures/Example.tsx", """export function Example() {
  return <p>the read answered with <strong>no record</strong></p>
}
""")
        self.check_panel("repeats wording ruled for another surface")

    def test_a_ruled_read_warning_inside_a_fragment_on_a_new_screen(self):
        self.new_screen("fixtures/Example.tsx", """export function Example() {
  return <><p>the read answered with no record</p></>
}
""")
        self.check_panel("repeats wording ruled for another surface")

    def test_guarded_emphasis_can_complete_a_ruled_warning(self):
        self.new_screen("fixtures/Example.tsx", """export function Example({show}: {show: boolean}) {
  return <p>the read answered with {show && (<strong>no record</strong>)}</p>
}
""")
        self.check_panel("repeats wording ruled for another surface")

    def test_separate_paragraphs_keep_their_text_boundaries(self):
        self.new_screen("fixtures/Example.tsx", """export function Example() {
  return <><p>the read answered with{' '}</p><p>no record</p></>
}
""")
        self.check_panel()

    def test_bracing_a_guard_clause_does_not_allow_more_dispatch_warnings(self):
        dispatch = self.tree / CONSOLE / "Dispatch.tsx"
        original = dispatch.read_text()
        guard = 'if (!seat) return <Unsigned act="acknowledge this page" />'
        braced = """if (!seat) {
    return <Unsigned act="acknowledge this page" />
  }"""
        section = ('<section className="dispatch"\n'
                   '             aria-label="Dispatch — pages, assignments and follow-ups">')
        extra = section + '\n      <p>The hold is the weight.</p>'
        self.assertEqual(original.count(guard), 1)
        self.assertEqual(original.count(section), 1)

        dispatch.write_text(original.replace(section, extra))
        self.check_panel("repeats wording ruled for another surface")
        dispatch.write_text(original.replace(guard, braced))
        self.check_panel()
        dispatch.write_text(original.replace(guard, braced).replace(section, extra))
        self.check_panel("repeats wording ruled for another surface")

    def test_placing_a_ruled_prompt_on_a_new_screen(self):
        self.new_screen("fixtures/Example.tsx", """export function Example() {
  return <p>Why this notice, in your words</p>
}
""")
        self.check_panel("repeats wording ruled for another surface")

    def test_placing_an_existing_ruled_read_message_as_an_attribute(self):
        self.new_screen("fixtures/Example.tsx", """export function Example() {
  return <section title="the read answered with no record">Queue overview</section>
}
""")
        self.check_panel("repeats wording ruled for another surface")

    def test_an_existing_hold_sentence_with_equivalent_spacing(self):
        for body in ("<p>The hold is the weight.</p>", '<p>{" "}The hold is the weight.</p>'):
            with self.subTest(body=body):
                screen = self.tree / CONSOLE / "fixtures/Example.tsx"
                self.new_screen("fixtures/Example.tsx",
                                f"export const Example = () => {body}\n",
                                dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

    def test_ledger_warning_in_a_cutoff_input_handler(self):
        ledger = self.tree / CONSOLE / "Ledger.tsx"
        original = ledger.read_text()
        clear_error = "setDraft(event.target.value); setInputError(null)"
        apply = "  function apply(event:"
        warn = "setRefused('the read answered with no record')"
        self.assertEqual(original.count(clear_error), 1)
        self.assertEqual(original.count(apply), 1)
        cases = {
            "inline": original.replace(clear_error, f"{clear_error}; {warn}"),
            "named": original.replace(apply, f"  function warn() {{ {warn} }}\n{apply}")
                             .replace(clear_error, f"{clear_error}; warn()"),
        }
        for form, source in cases.items():
            with self.subTest(handler=form):
                ledger.write_text(source)
                self.check_panel("repeats wording ruled for another surface")

    def test_ledger_cutoff_can_use_a_named_handler_without_a_warning(self):
        ledger = self.tree / CONSOLE / "Ledger.tsx"
        original = ledger.read_text()
        clear_error = "setDraft(event.target.value); setInputError(null)"
        apply = "  function apply(event:"
        self.assertEqual(original.count(clear_error), 1)
        self.assertEqual(original.count(apply), 1)
        named = "  function updateCutoff(value: string) { setDraft(value); setInputError(null) }\n"
        ledger.write_text(original.replace(apply, named + apply)
                                  .replace(clear_error, "updateCutoff(event.target.value)"))
        self.check_panel()

    def test_an_additional_use_on_a_screen_that_already_shares_the_read(self):
        with (self.tree / CONSOLE / "Ledger.tsx").open("a") as ledger:
            ledger.write('\nexport const Example = () => <p>the read answered with no record</p>\n')
        self.check_panel("repeats wording ruled for another surface")


if __name__ == "__main__":
    unittest.main()
