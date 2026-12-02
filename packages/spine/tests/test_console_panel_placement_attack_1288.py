"""Attack on #1288 at 97f4d4af: ruled sentences planted on another screen in
shapes the placement reader neither reads nor refuses.

The harness is the adopted one: a fictional tree, one plant per case, the panel
module run as the change's own tests run it. A plant counts as caught when the
panel module fails, either because a ratified sentence repeats on another
surface or because the reader fails closed. A run that passes with the plant in
place is the defect. Unmarked tests fail today and block. Marked tests are
recorded defects under a condition nobody has said the reader supports.
"""
import unittest

from packages.spine.tests.test_console_panel_placement_attack_1172 import (
    PROMPT, REFUSED, STOP)
from packages.spine.tests.test_console_panel_placement_attack_1184 import (
    Plants, screen)

# Ruled for CaseRoom.tsx, as the panel table holds them.
REFUSAL = "A refusal ends this notice. It can never be signed or sent afterwards."
CLOSED = "placement reader fails closed on unrecognized prose-bearing shapes"


def on_dispatch(text):
    """New lines on Dispatch, a real screen that is not ruled for these sentences."""
    return lambda self: self.appended("Dispatch.tsx", text)


class Caught(Plants):
    def assert_refused(self):
        result = self.panel()
        self.assertNotEqual(result.returncode, 0,
                            "a ruled sentence stands on another screen and every panel check passed")
        self.assertTrue(REFUSED in result.stderr or CLOSED in result.stderr,
                        "the panel module failed for another reason:\n" + result.stderr[-2000:])


class TheReaderSeesTheseShapes(Caught):
    def test_control_the_same_calls_through_window_and_dom_text_are_refused(self):
        """The harness is live: the window-qualified forms of the same calls
        fail closed, and a DOM text sink with the same sentence is read."""
        self.run_cases({
            "window.confirm": screen(
                "export const Example = () => "
                f"<button onClick={{() => {{ if (!window.confirm('{REFUSAL}')) return }}}}>Refuse</button>\n"),
            "self.alert": screen(
                f"export const Example = () => <button onClick={{() => self.alert('{STOP}')}}>Stop</button>\n"),
            "textContent": screen(
                "export const Example = () => "
                f"<p ref={{(el) => {{ if (el) el.textContent = '{PROMPT}' }}}} />\n"),
        })


class BlockingShapes(Caught):
    def test_a_ruled_sentence_shown_by_a_browser_dialog_is_refused(self):
        """The browser's own dialogs, called as they are usually written,
        show a ruled sentence to the operator; the reader neither reads the
        literal nor refuses the call, while their window-qualified forms
        fail closed."""
        self.run_cases({
            "confirm on a new screen": screen(
                "export const Example = () => "
                f"<button onClick={{() => {{ if (!confirm('{REFUSAL}')) return }}}}>Refuse</button>\n"),
            "alert on a new screen": screen(
                f"export const Example = () => <button onClick={{() => {{ alert('{STOP}') }}}}>Stop</button>\n"),
            "prompt on a new screen": screen(
                f"export const Example = () => <button onClick={{() => {{ prompt('{PROMPT}') }}}}>Ask</button>\n"),
            "confirm on Dispatch": on_dispatch(
                "\nexport const Extra = () => "
                f"<button onClick={{() => {{ if (!confirm('{REFUSAL}')) return }}}}>Refuse</button>\n"),
        })


class OpenShapes(Caught):
    @unittest.expectedFailure
    def test_a_ruled_sentence_completed_by_a_component_prop_is_refused(self):
        """EXPECTED_FAILURE: the placement reader reads a literal that a console screen passes to a prop which a console component renders, beyond children and the listed text attributes (declared residual: prose passed through an unrecognised component prop); open issue #447, whose Done names a sentence planted on another screen.
        EXPECTED_FAILURE_PATH: packages/spine/tests/console_panel_text.cjs
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_console_panel_sentences.py
        """
        def banner(self):
            self.dated("fixtures/Banner.tsx",
                       "export function Banner({ message }: { message: string }) {\n"
                       "  return <p>{message}</p>\n}\n")
            self.dated("fixtures/Example.tsx",
                       "import { Banner } from './Banner'\n"
                       f"export const Example = () => <Banner message=\"{PROMPT}\" />\n")
        self.run_cases({
            # Dispatch's own Unsigned renders CaseRoom's ruled noseat:sign sentence.
            "Unsigned on Dispatch": on_dispatch(
                '\nexport const Extra = () => <Unsigned act="approve this notice" />\n'),
            "a console component's prop": banner,
        })

    @unittest.expectedFailure
    def test_a_ruled_sentence_given_to_a_dom_method_outside_the_lists_is_refused(self):
        """EXPECTED_FAILURE: the placement reader reads or refuses DOM methods that show their string argument and are outside its lists, such as setCustomValidity and execCommand('insertText'); open issue #447.
        EXPECTED_FAILURE_PATH: packages/spine/tests/console_panel_text.cjs
        """
        self.run_cases({
            "setCustomValidity": screen(
                "export const Example = () => <input ref={(el) => { if (el) { "
                f"el.setCustomValidity('{PROMPT}'); el.reportValidity() }} }}}} />\n"),
            "execCommand insertText": screen(
                "export const Example = () => <div contentEditable onFocus={() => { "
                f"document.execCommand('insertText', false, '{PROMPT}') }}}} />\n"),
        })


if __name__ == "__main__":
    unittest.main()
