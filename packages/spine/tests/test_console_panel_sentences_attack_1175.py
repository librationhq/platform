"""Attack on #1175 (head 449ada46): a sentence written inside a released CONDITION renders, and the words floor
cannot see it.

The ruling on #447 (rows S23-S26, L14/L47/L72 and L16/L49/L74 of #575) released the condition in front of an
identified JSX branch as scan machinery: code, not words. It says that no unlisted word has been released.
`routine_docket_view` replaces each such condition with a fixed spelling before the scan reads the surface. Its
pattern for the condition, `[^{}<>;]+?`, admits quotes, `?` and `:`. A ternary that renders a string literal, written
inside the condition, is therefore replaced whole, and its sentence never reaches the scan. On main (c588e3be) the
same sources are refused by `test_NO_UNRATIFIED_SENTENCE_renders_on_ANY_RULED_SURFACE` (the shell) and by
`test_pending_LateDisposition_words_match_the_exact_docket` (late disposition).

What it would do to a person: an operator reading a card's late-disposition facts can be told "Final update sent.
Everyone on this card was reached." when nobody was, or a signed-out operator can be told that sends are frozen,
and the floor that keeps the founder's words and the docketed wording on these panels stays green.

Each case takes the surface's real source, writes one rendered sentence inside one released condition, and drives
the floor's own test class with that source in place of the file. The floor must refuse every case. A control first
shows that the same class passes on the unchanged sources, so a refusal below is the planted sentence's doing.

The second class: `routine_docket_view` refuses a released label that repeats seated or held wording (its own test,
`test_a_released_label_cannot_repeat_seated_or_held_words`), but it compares the SOURCE spelling of a JSX text or
attribute slot, `flat(supplied).casefold()`, with the held words. JSX decodes HTML entities in both, so
`Hold to stop every&#32;send` renders exactly the seated `Hold to stop every send` and is accepted; so are `&nbsp;`
and a zero-width space, which a reader cannot see. The same copies written plainly are refused, on main and here.
"""
import unittest
from unittest import mock

from packages.spine.tests import test_console_panel_sentences as floor

LATE = "LateDisposition.tsx"

# (surface, the released condition as the source writes it today, the same condition carrying a rendered sentence)
CASES = (
    (floor.SHELL, "{state === 'refused' && (",
     "{state === 'failed' ? 'Sends are frozen for every campus.' : state === 'refused' && ("),
    (floor.SHELL, "{state === 'failed' && (",
     "{state === 'sending' ? 'Your seat was suspended after a complaint.' : state === 'failed' && ("),
    (floor.SHELL, "{seat.at === 'out' && <SignIn",
     "{seat.at === 'error' ? 'Every person on this campus has been reached.' : seat.at === 'out' && <SignIn"),
    (LATE, "{a.final_update === 'unavailable' && <p>",
     "{a.final_update === 'sent' ? 'Final update sent. Everyone on this card was reached.' "
     ": a.final_update === 'unavailable' && <p>"),
    (LATE, "{a.status === 'unserved' && <p>",
     "{a.status === 'served' ? 'This audience was reached and is owed nothing more.' "
     ": a.status === 'unserved' && <p>"),
)


def floor_result(surface=None, text=None) -> unittest.TestResult:
    """Run the floor's tooth-4 class, with `surface` read as `text` when given."""
    real = floor.source

    def reading(name: str) -> str:
        return text if surface is not None and name == surface else real(name)

    result = unittest.TestResult()
    with mock.patch.object(floor, "source", reading):
        unittest.defaultTestLoader.loadTestsFromTestCase(
            floor.TheRuledSurfacesHaveNoOTHERSentences).run(result)
    return result


class ASentenceInAReleasedConditionIsStillASentence(unittest.TestCase):
    def test_control_the_floor_passes_on_the_unchanged_sources(self):
        result = floor_result()
        self.assertEqual([], [t.id() for t, _ in result.failures + result.errors],
                         "the floor is red on the unchanged tree; the cases below would prove nothing")

    def test_the_floor_refuses_a_sentence_written_inside_each_released_condition(self):
        for surface, condition, planted in CASES:
            with self.subTest(surface=surface, planted=planted):
                real = floor.source(surface)
                self.assertEqual(1, real.count(condition),
                                 f"{surface} no longer writes {condition!r} once; re-aim this case")
                result = floor_result(surface, real.replace(condition, planted))
                self.assertTrue(
                    result.failures or result.errors,
                    f"{surface}: the words floor accepted a new rendered sentence written inside a released "
                    f"condition: {planted!r}. The release covered the condition as code, never a sentence")


# (surface, a released slot as the source writes it today, the slot holding seated or held words in another spelling)
SPELLINGS = (
    (floor.SHELL, "<h3>Sign in to the console</h3>", "<h3>Hold to stop every&#32;send</h3>"),
    (floor.SHELL, "<h3>Sign in to the console</h3>", "<h3>Hold to stop every&nbsp;send</h3>"),
    (floor.SHELL, "<h3>Sign in to the console</h3>", "<h3>Hold to stop every\u200b send</h3>"),
    (floor.SHELL, 'aria-label="Operator sign-in"', 'aria-label="Sign in with your campus&#32;account"'),
    (LATE, "<h3>Audience history</h3>",
     "<h3>No audience rows recorded. This does not establish&#32;readiness.</h3>"),
)


class AReleasedLabelCannotRepeatHeldWordsInAnySpelling(unittest.TestCase):
    def test_the_floor_refuses_held_words_spelled_with_an_entity_or_an_invisible_character(self):
        for surface, slot, spelled in SPELLINGS:
            with self.subTest(surface=surface, spelled=spelled):
                real = floor.source(surface)
                self.assertEqual(1, real.count(slot), f"{surface} no longer writes {slot!r} once; re-aim this case")
                result = floor_result(surface, real.replace(slot, spelled))
                self.assertTrue(
                    result.failures or result.errors,
                    f"{surface}: the words floor accepted a released slot that renders seated or held words: "
                    f"{spelled!r}. The same words written plainly are refused")


if __name__ == "__main__":
    unittest.main()
