"""Fictional screen census and panel placement cases from the #575 review."""
import os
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

    def check_panel(self, expected=None, *, env=None):
        run_env = os.environ.copy()
        if env:
            run_env.update(env)
        result = subprocess.run([sys.executable, "-B", str(PANEL)], cwd=self.tree,
                                env=run_env, capture_output=True, text=True)
        if expected is None:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0,
                                "the panel checks unexpectedly passed:\n" + result.stderr)
            self.assertIn(expected, result.stderr)
        return result

    def test_existing_shared_sentences_still_pass(self):
        self.check_panel()

    def test_a_new_top_level_screen_requires_wall_words_docket_not_prose_census_alone(self):
        self.new_screen("Example.tsx",
                        'export const Example = () => <p>Queue overview</p>\n',
                        dated=True)
        self.check_panel("test_EVERY_console_surface_is_RULED_or_DOCKETED_never_merely_NEW")

    def test_a_dated_nested_screen_with_ordinary_attributes_passes(self):
        self.new_screen("fixtures/Example.tsx", """export function Example() {
  return <section title="Queue overview" aria-description="Layout preview">
    <input aria-label="Search entries" placeholder="Enter a search term" />
    <img src="/example.png" alt="Example chart" />
  </section>
}
""")
        self.check_panel()

    def test_an_undocketed_top_level_screen_is_rejected(self):
        self.new_screen("Example.tsx",
                        'export const Example = () => <p>Queue overview</p>\n',
                        dated=False)
        self.check_panel("an operator surface exists that no ratified sheet governs and no docket names")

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

    def test_a_ruled_sentence_before_a_clause_mark_or_detail_is_refused(self):
        cases = {
            "template ending em-dash detail": (
                "fixtures/Example.tsx",
                "export function Example({ detail }: { detail: string }) {\n"
                "  return <p>{`the read answered with no record — ${detail}`}</p>\n}\n",
            ),
            "template ending colon detail": (
                "fixtures/Example.tsx",
                "export function Example({ who }: { who: string }) {\n"
                "  return <label>{`Why this notice, in your words: ${who}`}</label>\n}\n",
            ),
            "jsx text with em-dash": (
                "fixtures/Example.tsx",
                "export const Example = () => <p>the read answered with no record — retry later</p>\n",
            ),
            "jsx text with en-dash": (
                "fixtures/Example.tsx",
                "export const Example = () => <p>Why this notice, in your words – required</p>\n",
            ),
            "jsx text with semicolon": (
                "fixtures/Example.tsx",
                "export const Example = () => <p>Hold to stop every send; confirm first</p>\n",
            ),
            "between two clause marks": (
                "fixtures/Example.tsx",
                "export const Example = () => <p>Note: Why this notice, in your words — required</p>\n",
            ),
            "parenthetical detail": (
                "fixtures/Example.tsx",
                "export const Example = () => <p>Why this notice, in your words (optional)</p>\n",
            ),
            "template parenthetical detail": (
                "fixtures/Example.tsx",
                "export function Example({ code }: { code: number }) {\n"
                "  return <p>{`the read answered with no record (${code})`}</p>\n}\n",
            ),
            "inside parentheses": (
                "fixtures/Example.tsx",
                "export const Example = () => <p>Warning (Hold to stop every send)</p>\n",
            ),
        }
        for label, (name, body) in cases.items():
            with self.subTest(case=label):
                screen = self.tree / CONSOLE / name
                self.new_screen(name, body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

    def test_a_second_read_warning_with_dash_detail_on_Ledger_is_refused(self):
        ledger = self.tree / CONSOLE / "Ledger.tsx"
        original = ledger.read_text()
        cases = {
            "jsx template": (
                original + "\nexport function Example({ d }: { d: string }) {\n"
                "  return <p>{`the read answered with no record — ${d}`}</p>\n}\n"
            ),
            "setRefused template": (
                original + "\nexport function Example({ d }: { d: string }) {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused(`the read answered with no record — ${d}`)}>Retry</button>\n}\n"
            ),
        }
        for label, source in cases.items():
            with self.subTest(form=label):
                ledger.write_text(source)
                self.check_panel("repeats wording ruled for another surface")
        ledger.write_text(original)
        self.check_panel()

    def test_branch_and_fallback_operands_join_adjacent_text(self):
        cases = {
            "ternary false branch": (
                "export function Example({ fast }: { fast: boolean }) {\n"
                "  return <p>the read answered with {fast ? 'nothing' : 'no record'}</p>\n}\n"
            ),
            "ternary true branch with suffix": (
                "export function Example({ fast }: { fast: boolean }) {\n"
                "  return <p>{fast ? 'the read answered with ' : 'ordinary '}no record</p>\n}\n"
            ),
            "ternary false inline element": (
                "export function Example({ fast }: { fast: boolean }) {\n"
                "  return <p>the read answered with {fast ? <strong>nothing</strong> : <strong>no record</strong>}</p>\n}\n"
            ),
            "|| right operand": (
                "export function Example({ detail }: { detail: string }) {\n"
                "  return <p>the read answered with {detail || 'no record'}</p>\n}\n"
            ),
            "?? right operand": (
                "export function Example({ detail }: { detail: string | null }) {\n"
                "  return <p>the read answered with {detail ?? 'no record'}</p>\n}\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(case=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")
        self.new_screen(
            "fixtures/Example.tsx",
            "export function Example({ fast }: { fast: boolean }) {\n"
            "  return <p>the read answered with {fast ? 'nothing' : 'a summary'}</p>\n}\n",
            dated=False,
        )
        self.check_panel()

    def test_conditional_and_fallback_refusals_errors_and_attributes_are_refused(self):
        cases = {
            "setRefused ternary": (
                "export function Example({ x }: { x: boolean }) {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused(x ? 'the read answered with no record' : null)}>Retry</button>\n}\n"
            ),
            "setRefused &&": (
                "export function Example({ show }: { show: boolean }) {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused(show && 'Why this notice, in your words')}>Ask</button>\n}\n"
            ),
            "setRefused template ternary": (
                "export function Example({ fast }: { fast: boolean }) {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused(`the read answered with ${fast ? 'nothing' : 'no record'}`)}>Retry</button>\n}\n"
            ),
            "new Error ||": (
                "export function Example({ detail }: { detail: string }) {\n"
                "  function fail() { throw new Error(detail || 'the read answered with no record') }\n"
                "  return <button onClick={fail}>Retry</button>\n}\n"
            ),
            "new Error ??": (
                "export function Example({ detail }: { detail: string | null }) {\n"
                "  function fail() { throw new Error(detail ?? 'Hold to stop every send') }\n"
                "  return <button onClick={fail}>Stop</button>\n}\n"
            ),
            "attribute ternary": (
                "export function Example({ flag }: { flag: boolean }) {\n"
                "  return <section title={flag ? 'Queue overview' : 'the read answered with no record'}>Queue overview</section>\n}\n"
            ),
            "attribute ||": (
                "export function Example({ note }: { note: string }) {\n"
                "  return <input placeholder={note || 'Why this notice, in your words'} />\n}\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(case=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

    def test_exceeding_the_branch_budget_fails_closed_instead_of_truncating(self):
        choices = "{' · '}".join((
            "{p.a ? 'one' : 'two'}",
            "{p.b ? 'three' : 'four'}",
            "{p.c ? 'five' : 'six'}",
            "{p.d ? 'seven' : 'eight'}",
            "{p.e ? 'nine' : 'ten'}",
            "{p.f ? 'eleven' : 'twelve'}",
        ))
        planted = (
            "export const Example = (p: Record<string, boolean>) => "
            "<p>{p.loaded ? 'loaded' : 'Why this notice, in your words'}{' · '}"
            f"{choices}</p>\n"
        )
        ordinary = (
            "export const Example = (p: Record<string, boolean>) => "
            "<p>{p.loaded ? 'loaded' : 'ready'}{' · '}"
            f"{choices}</p>\n"
        )
        self.new_screen("fixtures/Example.tsx", planted)
        # Under the default budget (4096), all 128 branches are evaluated and
        # the planted sentence is refused by name.
        full = self.check_panel("repeats wording ruled for another surface")
        self.assertIn("Why this notice, in your words", full.stderr)
        # Lowering the budget below 128 must fail closed (naming file, line,
        # and branch cap) rather than silently truncating branches and passing.
        for label, body in (("ordinary 128-branch expression", ordinary),
                            ("planted 128-branch expression", planted)):
            with self.subTest(case=label):
                self.new_screen("fixtures/Example.tsx", body, dated=False)
                budget = self.check_panel(
                    "exceeds 32 text branches",
                    env={"CONSOLE_PANEL_MAX_BRANCHES": "32"},
                )
                self.assertIn("fixtures/Example.tsx:", budget.stderr)


if __name__ == "__main__":
    unittest.main()
