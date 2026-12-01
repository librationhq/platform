"""Attack on #1184 at 940dd742, round two of the #1172 attack: ruled sentences
planted on another screen in shapes the cured placement reader still does not
read.

The harness is the one the change adopted from round one
(`test_console_panel_placement_attack_1172.Plant`): a fictional tree, one
plant per case, the panel module run as the change's own tests run it. A run
that passes with the plant in place is the defect. Unmarked tests fail today
and block. Marked tests are recorded defects under a condition nobody has said
the reader supports.
"""
import unittest

from packages.spine.tests.test_console_panel_placement_attack_1172 import (
    NO_RECORD, PROMPT, Plant)


def screen(body):
    """A dated new screen holding one fictional component."""
    return lambda self: self.dated("fixtures/Example.tsx", body)


def on_ledger(text):
    """A second use of the shared read warning on Ledger, which already has one."""
    return lambda self: self.appended("Ledger.tsx", text)


class Plants(Plant):
    def run_cases(self, cases):
        self.cases({label: (lambda plant=plant: plant(self)) for label, plant in cases.items()})


class TheCureSeesTheseShapes(Plants):
    def test_control_shapes_the_cure_reads_are_refused(self):
        """The harness is live against the cure: the true branch completing a
        warning, the clause after a mark, and a conditional title on a new
        screen are refused today."""
        self.run_cases({
            "?: true branch completes": screen(
                "export const Example = ({ show }: { show: boolean }) => "
                "<p>the read answered with {show ? <strong>no record</strong> : null}</p>\n"),
            "clause after a mark": screen(
                "export const Example = ({ who }: { who: string }) => "
                f"<label>{{`${{who}}: {PROMPT}`}}</label>\n"),
            "conditional title, new screen": screen(
                "export const Example = ({ x }: { x: boolean }) => "
                f"<p title={{x ? '{PROMPT}' : ''}}>y</p>\n"),
        })


class BlockingShapes(Plants):
    def test_a_ruled_sentence_followed_by_a_clause_mark_on_another_screen_is_refused(self):
        """The cure's clause split compares the clause after `:`, `;`, `—` or
        `–` and never the clause before it, so a ruled sentence followed by a
        mark and a detail, in a template or in JSX text, is read by nobody."""
        self.run_cases({
            "template, dash": screen(
                "export const Example = ({ detail }: { detail: string }) => "
                f"<p>{{`{PROMPT} — ${{detail}}`}}</p>\n"),
            "template, colon": screen(
                "export const Example = ({ who }: { who: string }) => "
                f"<label>{{`{PROMPT}: ${{who}}`}}</label>\n"),
            "text, dash": screen(
                "export const Example = ({ detail }: { detail: string }) => "
                f"<p>{PROMPT} — {{detail}}</p>\n"),
            "second read warning on Ledger": on_ledger(
                "\nexport const Example = ({ d }: { d: string }) => "
                f"<p>{{`{NO_RECORD} — ${{d}}`}}</p>\n"),
        })


class OpenShapes(Plants):
    @unittest.expectedFailure
    def test_a_branch_that_completes_a_ruled_sentence_from_its_far_side_is_refused(self):
        """EXPECTED_FAILURE: the placement reader joins the text before a conditional with its false branch and with the right operand of || and ??, as it joins it with the true branch and the right operand of &&.
        EXPECTED_FAILURE_PATH: packages/spine/tests/console_panel_text.cjs
        """
        self.run_cases({
            "?: false branch": screen(
                "export const Example = ({ hide }: { hide: boolean }) => "
                "<p>the read answered with {hide ? null : <strong>no record</strong>}</p>\n"),
            "|| right operand": screen(
                "export const Example = ({ note }: { note: string }) => "
                "<p>the read answered with {note || <strong>no record</strong>}</p>\n"),
            "?? right operand": screen(
                "export const Example = ({ note }: { note: string | null }) => "
                "<p>the read answered with {note ?? <strong>no record</strong>}</p>\n"),
        })

    @unittest.expectedFailure
    def test_a_ruled_sentence_in_a_conditional_outside_the_children_is_refused(self):
        """EXPECTED_FAILURE: the placement reader walks ?:, || and ?? in a refusal or error argument and in a listed attribute, as it walks them among children (declared residual: an argument that begins with an identifier).
        EXPECTED_FAILURE_PATH: packages/spine/tests/console_panel_text.cjs
        """
        self.run_cases({
            "setRefused ternary": screen(
                "import { useState } from 'react'\n"
                "export function Example({ x }: { x: boolean }) {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                f"  return <button onClick={{() => setRefused(x ? '{PROMPT}' : null)}}>Retry</button>\n}}\n"),
            "new Error fallback": screen(
                "export async function load(detail: string) {\n"
                f"  throw new Error(detail || '{PROMPT}')\n}}\n"
                "export const Example = () => <p>Queue overview</p>\n"),
            "conditional title on Ledger": on_ledger(
                "\nexport const Example = ({ x }: { x: boolean }) => "
                f"<p title={{x ? '{NO_RECORD}' : ''}}>Queue overview</p>\n"),
        })

    @unittest.expectedFailure
    def test_a_ruled_sentence_followed_by_a_parenthesised_detail_is_refused(self):
        """EXPECTED_FAILURE: the placement reader compares a ruled sentence that a parenthesised detail follows in the same text.
        EXPECTED_FAILURE_PATH: packages/spine/tests/console_panel_text.cjs
        """
        self.run_cases({
            "refusal on Ledger": on_ledger(
                "\nexport function Example({ status }: { status: number }) {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                f"  return <button onClick={{() => setRefused(`{NO_RECORD} (${{status}})`)}}>Retry</button>\n}}\n"),
            "text, new screen": screen(
                "export const Example = ({ who }: { who: string }) => "
                f"<label>{PROMPT} ({{who}})</label>\n"),
        })


if __name__ == "__main__":
    unittest.main()
