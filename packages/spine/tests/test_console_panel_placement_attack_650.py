"""Attack on #650 at 243fc7e6: ruled wording a person sees that the placement check does not read.

Fictional mutations in temporary copies, in the shape of `test_console_panel_placement.py`. Each case
was also rendered (React 19.2.8, jsdom 30.0.1) and its wording was on screen; the findings comment on
#650 records those runs. The Quarantine calm line is read from the sentence table, not retyped here.
"""
import importlib.util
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
RED = "repeats wording ruled for another surface"
NO_RECORD = "the read answered with no record"


def ruled(key):
    spec = importlib.util.spec_from_file_location("console_panel_sentences_attack_650", ROOT / PANEL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.TABLE[key][1][0]


class RuledWordingTheReaderDoesNotSee(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.calm = ruled("quarantine:calm")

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

    def new_screen(self, body):
        name = "fixtures/Example.tsx"
        screen = self.tree / CONSOLE / name
        if not screen.exists():
            screen.parent.mkdir(parents=True, exist_ok=True)
            with (self.tree / CENSUS).open("a") as census:
                census.write(f"\n| `{name}` | 2026-11-22 | Fictional layout preview. |\n")
        screen.write_text(body)

    def edit(self, name, old, new):
        path = self.tree / CONSOLE / name
        text = path.read_text()
        self.assertEqual(text.count(old), 1, old)
        path.write_text(text.replace(old, new))

    def check_panel_is_red(self):
        result = subprocess.run([sys.executable, "-B", str(PANEL)], cwd=self.tree,
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0,
                            "the panel checks passed, but the screen shows ruled wording off its panel")
        self.assertIn(RED, result.stderr)

    def test_conditional_text_other_than_a_guard_is_read(self):
        """FINDING 1 (BLOCKING). The change folds `{show && ...}` into the text it guards and has a
        test for it; the same render written as a ternary, an `||` fallback, or inside an open
        dialog shows the same words and is not read (console_panel_text.cjs, collectChild and the
        default-display skip in collectElement)."""
        bodies = {
            "ternary twin of the guarded-emphasis test":
                "export function Example({show}: {show: boolean}) {\n"
                "  return <p>the read answered with {show ? (<strong>no record</strong>) : null}</p>\n}\n",
            "ternary literal":
                "export function Example({show}: {show: boolean}) {\n"
                f"  return <p>{{show ? {self.calm!r} : null}}</p>\n}}\n",
            "or fallback":
                "export function Example({detail}: {detail?: string | null}) {\n"
                f"  return <p>{{detail || '{NO_RECORD}'}}</p>\n}}\n",
            "open dialog":
                "export function Example() {\n"
                "  return <dialog open><p>the read answered with <strong>no record</strong></p></dialog>\n}\n",
        }
        for form, body in bodies.items():
            with self.subTest(form=form):
                self.new_screen(body)
                self.check_panel_is_red()

    def test_a_sixth_dispatch_hold_split_by_a_ternary_is_counted(self):
        """FINDING 1 (BLOCKING). With a seat, the lane shows one more hold sentence than before;
        the source count the check compares stays at five."""
        section = '<section className="dispatch" aria-label="Dispatch — pages and assignments">'
        self.edit("Dispatch.tsx", section,
                  section + "\n      <p>The hold is {seat ? <b>the weight.</b> : null}</p>")
        self.check_panel_is_red()

    def test_ledger_cutoff_input_message_line_is_read(self):
        """FINDING 2 (BLOCKING). Typing a date after one successful read shows the extra warning in
        the cutoff input's own status line, through either handler form; the reader reads only
        `setRefused` and `new Error` (console_panel_text.cjs, visit)."""
        ledger = self.tree / CONSOLE / "Ledger.tsx"
        original = ledger.read_text()
        clear_error = "setDraft(event.target.value); setInputError(null)"
        apply = "  function apply(event:"
        self.assertEqual(original.count(clear_error), 1)
        self.assertEqual(original.count(apply), 1)
        cases = {
            "inline": original.replace(
                clear_error, f"setDraft(event.target.value); setInputError('{NO_RECORD}')"),
            "named": original.replace(apply, f"  function warn() {{ setInputError('{NO_RECORD}') }}\n{apply}")
                             .replace(clear_error, f"{clear_error}; warn()"),
            "inline, another panel's ruled line": original.replace(
                clear_error, f"setDraft(event.target.value); setInputError({self.calm!r})"),
        }
        for form, source in cases.items():
            with self.subTest(handler=form):
                ledger.write_text(source)
                self.check_panel_is_red()

    @unittest.expectedFailure
    def test_a_ruled_sentence_in_an_error_fallback_or_a_variable_is_read(self):
        """FINDING 3 (OPEN). Forms the sentence module already names as unread by its scan: an
        `||` fallback inside `new Error`, and a sentence held in a variable. For placement no
        presence tooth holds the copy, so the planted line shows on another screen unread.
        EXPECTED_FAILURE: a placement reader that reads expression-level text (error fallbacks, variables), or the founder's acceptance of a placement tooth bounded to named forms
        EXPECTED_FAILURE_PATH: packages/spine/tests/console_panel_text.cjs
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_console_panel_sentences.py
        """
        with self.subTest(form="error fallback on Ledger"):
            self.edit("Ledger.tsx", "throw new Error(detail || `the read failed (${r.status})`)",
                      f"throw new Error(detail || {self.calm!r})")
            self.check_panel_is_red()
        with self.subTest(form="variable on a new screen"):
            self.new_screen(f"const WORDS = {self.calm!r}\n"
                            "export function Example() {\n  return <p>{WORDS}</p>\n}\n")
            self.check_panel_is_red()


if __name__ == "__main__":
    unittest.main()
