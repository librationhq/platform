"""Attack on #1184 at 94a59fca, round three of the #1172 attack.

The harness is the adopted one: a fictional tree, one plant per case, the panel
module run as the change's own tests run it. A run that passes with the plant
in place is the defect. Unmarked tests fail today and block. Marked tests are
recorded defects under a condition nobody has said the reader supports.
"""
import unittest

from packages.spine.tests.test_console_panel_placement_attack_1172 import (
    NO_RECORD, PROMPT)
from packages.spine.tests.test_console_panel_placement_attack_1184 import (
    Plants, on_ledger, screen)

CHOICES = ("{p.pages === 1 ? 'page' : 'pages'}", "{p.held ? 'held' : 'open'}",
           "{p.late ? 'late' : 'on time'}", "{p.acked ? 'acknowledged' : 'unread'}",
           "{p.mine ? 'yours' : 'theirs'}", "{p.urgent ? 'urgent' : 'routine'}")
LABELS = ("{p.page === 1 ? 'paged' : p.page === 2 ? 'seen' : p.page === 3 ? 'taken' : 'closed'}",
          "{p.send === 1 ? 'held' : p.send === 2 ? 'queued' : p.send === 3 ? 'sent' : 'failed'}",
          "{p.clock === 1 ? 'early' : p.clock === 2 ? 'due' : p.clock === 3 ? 'late' : 'past'}")


def status_line(sentence, pieces):
    """One status line: the ruled sentence is the first choice's other branch."""
    rest = "{' · '}".join(pieces)
    return ("\nexport const Example = (p: Record<string, number>) => "
            f"<p>{{p.loaded ? 'loaded' : '{sentence}'}}{{' · '}}{rest}</p>\n")


class Named(Plants):
    def assert_refused(self):
        """Refused, and for the planted sentence: a fixture label that is
        itself a ruled fragment must not stand in for it."""
        result = self.panel()
        self.assertNotEqual(result.returncode, 0,
                            "a ruled sentence stands on another screen and every panel check passed")
        self.assertIn("repeats wording ruled for another surface", result.stderr)
        self.assertTrue(any(f"!= [{sentence!r}]" in result.stderr for sentence in (PROMPT, NO_RECORD)),
                        "the guard refused something other than the planted sentence:\n" + result.stderr)


class TheReaderSeesTheseShapes(Named):
    def test_control_the_same_lines_at_or_under_the_cap_are_refused(self):
        """The same lines with 64 and 32 alternatives are refused, so the
        harness is live and the cap alone separates them from the cases below."""
        self.run_cases({
            "six two-way choices (64)": screen(status_line(PROMPT, CHOICES[:5])),
            "one choice and two labels (32)": screen(status_line(PROMPT, LABELS[:2])),
        })


class BlockingShapes(Named):
    def test_a_ruled_branch_past_the_cap_on_alternatives_is_refused(self):
        """Past 64 alternatives the reader keeps the first 64 and drops the
        rest without a word, so a whole ruled sentence in a branch is unread.
        Round two's reader had no cap and read it."""
        self.run_cases({
            "one choice and three four-way labels": screen(status_line(PROMPT, LABELS)),
            "seven two-way choices": screen(status_line(PROMPT, CHOICES)),
            "the other branch beside a six-choice span": screen(
                "export const Example = (p: Record<string, number>) => "
                f"<p>{{p.ready ? <span>{''.join(CHOICES)}</span> : '{PROMPT}'}}</p>\n"),
            "second read warning on Ledger": on_ledger(status_line(NO_RECORD, LABELS)),
        })

    def test_a_new_top_level_screen_is_not_docketed_by_a_prose_row_alone(self):
        """The bug main's check was written for: a new top-level screen with a
        claim nobody read. Main's panel module refuses it whether or not the
        census names it, because its docket is in this wall file. Here a row in
        a PROSE file is enough."""
        self.dated("Appeals.tsx", "export const Appeals = () => "
                   "<p>Every appeal on this campus has been answered</p>\n")
        result = self.panel()
        self.assertNotEqual(result.returncode, 0,
                            "a new top-level screen passed every panel check on a census row alone")
        self.assertIn("test_EVERY_console_surface_is_RULED_or_DOCKETED_never_merely_NEW",
                      result.stderr)


class OpenShapes(Named):
    @unittest.expectedFailure
    def test_a_ruled_sentence_around_a_piece_that_renders_nothing_is_refused(self):
        """EXPECTED_FAILURE: #447, the placement reader reads the alternative in which a guard is false or a branch is null, where the text on both sides joins.
        EXPECTED_FAILURE_PATH: packages/spine/tests/console_panel_text.cjs
        """
        self.run_cases({
            "guard": screen("export const Example = ({ v }: { v: boolean }) => "
                            "<p>the read answered with {v && <em>slow </em>}no record</p>\n"),
            "null branch": screen("export const Example = ({ v }: { v: boolean }) => "
                                  "<p>the read answered with {v ? <em>slow </em> : null}no record</p>\n"),
        })

    @unittest.expectedFailure
    def test_a_ruled_sentence_followed_by_another_separator_is_refused(self):
        """EXPECTED_FAILURE: #447, the placement reader also ends a clause at a spaced hyphen, a comma or a full stop.
        EXPECTED_FAILURE_PATH: packages/spine/tests/console_panel_text.cjs
        """
        self.run_cases({
            "hyphen": screen(f"export const Example = () => <p>{NO_RECORD} - try again</p>\n"),
            "comma": screen(f"export const Example = () => <label>{PROMPT}, please</label>\n"),
            "full stop": screen(f"export const Example = () => <p>{NO_RECORD}. Try again.</p>\n"),
        })

    @unittest.expectedFailure
    def test_an_ordinary_label_that_holds_one_ruled_word_is_allowed(self):
        """EXPECTED_FAILURE: #447, the clause split compares only ruled sentences, not a ruled single word that begins or ends an ordinary label on another screen.
        EXPECTED_FAILURE_PATH: packages/spine/tests/console_panel_text.cjs
        """
        for label in ("Reason: late", "Owner (night desk)", "Report (destroyed)"):
            with self.subTest(label=label):
                self.reset()
                self.dated("fixtures/Example.tsx", f"export const Example = () => <p>{label}</p>\n")
                result = self.panel()
                self.assertEqual(result.returncode, 0,
                                 "an ordinary label was refused as ruled wording:\n" + result.stderr)


if __name__ == "__main__":
    unittest.main()
