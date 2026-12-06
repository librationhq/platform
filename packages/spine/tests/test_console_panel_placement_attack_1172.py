"""Attack on #1172 at 1ae33d69: ruled sentences planted on another screen in
shapes the placement reader does not read.

Each case builds the same fictional tree the change's own placement tests
build, plants one ruled sentence, and runs the panel module as they do. The
guard claims a ratified sentence cannot be planted on another screen; a run
that passes with the plant in place is the defect. Unmarked tests fail today
and block. Marked tests are recorded defects under a condition nobody has
said the reader supports.
"""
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
REFUSED = "repeats wording ruled for another surface"

# Ruled for ConsoleShell.tsx (the freeze switch), CaseRoom.tsx and the
# shared read warning, as the panel table holds them.
STOP, RESUME = "Hold to stop every send", "Hold to let sends resume"
PROMPT = "Why this notice, in your words"
HOLD = "The hold is the weight."
NO_RECORD = "the read answered with no record"


class Plant(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.tree = Path(temporary.name)
        shutil.copytree(ROOT / CONSOLE, self.tree / CONSOLE)
        (self.tree / PANEL.parent).mkdir(parents=True)
        shutil.copyfile(ROOT / PANEL, self.tree / PANEL)
        shutil.copyfile(ROOT / PARSER, self.tree / PARSER)
        (self.tree / "web/node_modules").symlink_to(ROOT / "web/node_modules",
                                                   target_is_directory=True)
        for path in (CENSUS, DESIGN / "DESIGN.md",
                     DESIGN / "variants/LOCK-CANDIDATE-the-quiet-cockpit.html"):
            (self.tree / path.parent).mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, self.tree / path)
        self.pristine = {p: p.read_bytes() for p in (self.tree / CONSOLE).rglob("*")
                         if p.is_file()}
        self.census = (self.tree / CENSUS).read_bytes()

    def reset(self):
        for path in list((self.tree / CONSOLE).rglob("*")):
            if path.is_file() and path not in self.pristine:
                path.unlink()
        for path, data in self.pristine.items():
            path.write_bytes(data)
        (self.tree / CENSUS).write_bytes(self.census)
        outside = self.tree / "web/src/Aside.tsx"
        if outside.exists():
            outside.unlink()

    def dated(self, name, body):
        """A new console source with its census row, as the change's tests add one."""
        screen = self.tree / CONSOLE / name
        screen.parent.mkdir(parents=True, exist_ok=True)
        screen.write_text(body)
        with (self.tree / CENSUS).open("a") as census:
            census.write(f"\n| `{name}` | 2026-11-22 | Fictional layout preview. |\n")

    def appended(self, name, text):
        with (self.tree / CONSOLE / name).open("a") as screen:
            screen.write(text)

    def panel(self):
        return subprocess.run([sys.executable, "-B", str(PANEL)], cwd=self.tree,
                              capture_output=True, text=True)

    def assert_refused(self):
        result = self.panel()
        self.assertNotEqual(result.returncode, 0,
                            "a ruled sentence stands on another screen and every panel check passed")
        self.assertIn(REFUSED, result.stderr)

    def cases(self, cases):
        for label, plant in cases.items():
            with self.subTest(plant=label):
                self.reset()
                plant()
                self.assert_refused()


class TheHarnessSeesThePlainForm(Plant):
    def test_control_plain_text_of_the_same_sentences_is_refused(self):
        """The harness is live: the same sentences as plain JSX text are refused today."""
        self.cases({
            "freeze line": lambda: self.dated(
                "fixtures/Example.tsx", f"export const Example = () => <p>{STOP}</p>\n"),
            "case-room prompt": lambda: self.dated(
                "fixtures/Example.tsx", f"export const Example = () => <p>{PROMPT}</p>\n"),
            "second read warning on Ledger": lambda: self.appended(
                "Ledger.tsx", f"\nexport const Example = () => <p>{NO_RECORD}</p>\n"),
        })


class BlockingShapes(Plant):
    def test_a_ruled_line_in_a_conditional_branch_on_another_screen_is_refused(self):
        """The freeze switch's two lines, written in the shell's own ternary
        shape on another screen, and a ruled prompt as a fallback operand."""
        self.cases({
            "ternary, the shell's own shape": lambda: self.dated(
                "fixtures/Example.tsx",
                "export function Example({ lifting }: { lifting: boolean }) {\n"
                f"  return <button>{{lifting ? '{STOP}' : '{RESUME}'}}</button>\n}}\n"),
            "|| fallback": lambda: self.dated(
                "fixtures/Example.tsx",
                "export function Example({ note }: { note: string }) {\n"
                f"  return <label>{{note || '{PROMPT}'}}</label>\n}}\n"),
            "?? fallback": lambda: self.dated(
                "fixtures/Example.tsx",
                "export function Example({ note }: { note: string | null }) {\n"
                f"  return <label>{{note ?? '{PROMPT}'}}</label>\n}}\n"),
        })

    def test_a_ruled_sentence_inside_a_template_literal_on_another_screen_is_refused(self):
        """The ruled sentence stands whole in the template's text; only a count precedes it."""
        self.cases({
            "hold sentence after a count": lambda: self.dated(
                "fixtures/Example.tsx",
                "export function Example({ n }: { n: number }) {\n"
                f"  return <p className=\"wnote\">{{`${{n}} phones will ring. {HOLD}`}}</p>\n}}\n"),
            "prompt after a name": lambda: self.dated(
                "fixtures/Example.tsx",
                "export function Example({ who }: { who: string }) {\n"
                f"  return <label>{{`${{who}}: {PROMPT}`}}</label>\n}}\n"),
        })

    def test_a_second_read_warning_inside_an_open_dialog_on_Ledger_is_refused(self):
        """The change's own test refuses a second use of the shared read
        warning on Ledger. An open dialog is displayed, but the reader takes
        the tag's closed default (display none) and skips the whole subtree,
        text and inline handlers alike."""
        self.cases({
            "text": lambda: self.appended(
                "Ledger.tsx",
                f"\nexport const Example = () => <dialog open><p>{NO_RECORD}</p></dialog>\n"),
            "inline handler": lambda: self.appended(
                "Ledger.tsx",
                "\nexport function Example() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <dialog open><button onClick={() => "
                f"setRefused('{NO_RECORD}')}}>Retry</button></dialog>\n}}\n"),
        })


class OpenShapes(Plant):
    @unittest.expectedFailure
    def test_a_ruled_sentence_held_in_a_constant_is_refused(self):
        """EXPECTED_FAILURE: #447, the placement reader resolves an identifier bound to a string constant, in the screen or in a console module it imports (declared residual: a sentence assembled from a variable).
        EXPECTED_FAILURE_PATH: packages/spine/tests/console_panel_text.cjs
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_console_panel_sentences.py
        """
        def module():
            self.dated("words.ts", f"export const ASK = '{PROMPT}'\n")
            self.dated("fixtures/Example.tsx",
                       "import { ASK } from '../words'\n"
                       "export const Example = () => <label>{ASK}</label>\n")
        self.cases({
            "same file": lambda: self.dated(
                "fixtures/Example.tsx",
                f"const ASK = '{PROMPT}'\nexport const Example = () => <label>{{ASK}}</label>\n"),
            ".ts module": module,
        })

    @unittest.expectedFailure
    def test_a_ruled_sentence_built_from_parts_the_reader_does_not_join_is_refused(self):
        """EXPECTED_FAILURE: #447, the placement reader joins text across a named Fragment, an inline component, an array child and a parenthesised concatenation, as it joins across <>, inline tags and a flat concatenation.
        EXPECTED_FAILURE_PATH: packages/spine/tests/console_panel_text.cjs
        """
        self.cases({
            "named Fragment": lambda: self.dated(
                "fixtures/Example.tsx",
                "import { Fragment } from 'react'\n"
                "export const Example = () => "
                "<p>Why this notice, <Fragment>in your words</Fragment></p>\n"),
            "inline component": lambda: self.dated(
                "fixtures/Example.tsx",
                "const Em = ({ children }: { children: string }) => <em>{children}</em>\n"
                "export const Example = () => <p>Why this notice, <Em>in your words</Em></p>\n"),
            "array child": lambda: self.dated(
                "fixtures/Example.tsx",
                "export const Example = () => <p>{['Why this notice, ', 'in your words']}</p>\n"),
            "parenthesised concatenation": lambda: self.dated(
                "fixtures/Example.tsx",
                "export const Example = () => <p>{'Why this notice, ' + ('in your ' + 'words')}</p>\n"),
        })

    @unittest.expectedFailure
    def test_a_ruled_sentence_as_a_submit_inputs_face_is_refused(self):
        """EXPECTED_FAILURE: #447, the attribute list read for placement covers the displayed face of a button-type input, its value.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_console_panel_sentences.py
        """
        self.cases({
            "submit value": lambda: self.dated(
                "fixtures/Example.tsx",
                f"export const Example = () => <input type=\"submit\" value=\"{PROMPT}\" />\n"),
        })

    @unittest.expectedFailure
    def test_a_ruled_sentence_from_a_component_outside_the_console_folder_is_refused(self):
        """EXPECTED_FAILURE: #447, the placement scan reads the components a console screen renders from outside web/src/console.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_console_panel_sentences.py
        """
        def outside():
            (self.tree / "web/src/Aside.tsx").write_text(
                f"export const Aside = () => <p>{PROMPT}</p>\n")
            self.dated("fixtures/Example.tsx",
                       "import { Aside } from '../../Aside'\n"
                       "export const Example = () => <section><Aside /></section>\n")
        self.cases({"web/src/Aside.tsx": outside})

    @unittest.expectedFailure
    def test_a_ruled_sentence_with_an_invisible_character_is_refused(self):
        """EXPECTED_FAILURE: #447, the placement reader strips format characters such as U+200B before it compares wording.
        EXPECTED_FAILURE_PATH: packages/spine/tests/console_panel_text.cjs
        """
        self.cases({
            "zero-width space": lambda: self.dated(
                "fixtures/Example.tsx",
                "export const Example = () => <p>Why this\u200b notice, in your words</p>\n"),
        })


if __name__ == "__main__":
    unittest.main()
