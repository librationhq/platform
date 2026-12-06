"""Attack on #1175, round two (head e77cf757).

1. The release is undone for every condition the founder released (#447; #575 rows S23-S26, L03, L14, L16). The
   cure's own test, `test_a_released_condition_cannot_smuggle_ternaries_or_prose`, replaces each condition by its
   exact spelling in the live source and asserts that the source changed. Renaming `state === 'refused'`, or only
   wrapping L03 over two lines (which main accepts), turns the words floor red. Trailing white space inside L03's
   `if ( ... )` also makes a pure condition impure. The round-one witness, which this reviewer wrote, has the same
   fault: it names the exact spelling of three released labels (S03, S05, L10) and five released conditions.
2. A released label may still repeat held words, written plainly. The held set holds each kept docket entry whole,
   so the sentences inside a compound entry (a ternary, or text around a value) are not in it. The freeze
   cover's consequence line passes as the heading of the sign-in card. Main refuses it.
3. OPEN, marked below: held words hidden behind an invisible character that the floor's list does not name.

This file does not name a released spelling. It finds each released position by the protected text around it, takes
the held words from the floor's own dockets, and puts each edit in a temporary copy of the console's folder. When a
case must be refused, only the two tests that read the real surfaces count: a self-test that fails because its
example moved is not a refusal. The round-one cases are carried here in that form, so this file can replace
`test_console_panel_sentences_attack_1175.py`.
"""
import importlib
import importlib.util
import pathlib
import re
import shutil
import tempfile
import unittest
from unittest import mock

from packages.spine.tests import test_console_panel_sentences as floor

ROUND_ONE = "packages.spine.tests.test_console_panel_sentences_attack_1175"
SHELL, LATE = floor.SHELL, "LateDisposition.tsx"
TEETH = ("test_NO_UNRATIFIED_SENTENCE_renders_on_ANY_RULED_SURFACE",
         "test_pending_LateDisposition_words_match_the_exact_docket")

_STATUS = r'\{(?P<slot>[^{}<>;]+?)\s*&&\s*\(\s*<p className="refused" role="status">\s*(?=[^\s{<])'
# released position -> (surface, what surrounds it, which match)
POSITIONS = {
    "S03": (SHELL, r'<section className="card signin"[^>]*>\s*<h3>(?P<slot>[^<>{}]+)</h3>', 0),
    "S05": (SHELL, r'<section className="card signin" aria-label="(?P<slot>[^"{}<>]+)"', 0),
    "S23": (SHELL, _STATUS, 0),
    "S24": (SHELL, _STATUS, 1),
    "S25": (SHELL, r'\{(?P<slot>[^{}<>;]+?)\s*\?\s*\(\s*<>\s*<p className="refused" role="status">\s*\{retired\}', 0),
    "S26": (SHELL, r'\{(?P<slot>[^{}<>;]+?)\s*&&\s*<SignIn\s+onSignedIn=', 0),
    "L03": (LATE, r'</section>\s*if\s*\((?P<slot>[^{}<>;]+)\)\s*return null', 0),
    "L10": (LATE, r'<h3>(?P<slot>[^<>{}]+)</h3>\s*\{data\.audiences\.length', 0),
    "L14": (LATE, r'\{(?P<slot>[^{}<>;]+?)\s*&&\s*<p>Final update still needed;', 0),
    "L16": (LATE, r'\{(?P<slot>[^{}<>;]+?)\s*&&\s*<p>This audience is still owed\.', 0),
}


def edited(position, write):
    """-> (surface, its source with the slot at `position` replaced by `write(what stands there)`)."""
    surface, around, which = POSITIONS[position]
    text = floor.source(surface)
    found = list(re.finditer(around, text))
    if len(found) <= which:
        raise AssertionError(f"{position}: the protected text around it moved; re-aim this position")
    start, end = found[which].span("slot")
    return surface, text[:start] + write(text[start:end]) + text[end:]


def red(suite, surface=None, text=None):
    """Run `suite` over a copy of the console's folder where `surface` reads `text` -> the names of failed tests."""
    with tempfile.TemporaryDirectory() as folder:
        copy = pathlib.Path(folder)
        for path in floor.CONSOLE.glob("*.tsx"):
            shutil.copyfile(path, copy / path.name)
        if surface is not None:
            (copy / surface).write_text(text)
        result = unittest.TestResult()
        with mock.patch.object(floor, "CONSOLE", copy):
            suite.run(result)
    return sorted({getattr(t, "test_case", t).id().rsplit(".", 1)[-1] for t, _ in result.failures + result.errors})


def teeth():
    return unittest.TestSuite(floor.TheRuledSurfacesHaveNoOTHERSentences(name) for name in TEETH)


def everything(module):
    return unittest.defaultTestLoader.loadTestsFromModule(module)


def kept():
    """The docket entries #447 did not release, by the floor's own rule."""
    for entry in sorted(floor.SHELL_DOCKET) + list(dict.fromkeys(floor.LATE_DISPOSITION_PENDING)):
        if not entry.startswith(("routine ", "routine_", "{routine === ")) and "'routine " not in entry:
            yield entry


def words_inside_compound_entries():
    """Each whole string (three words or more) and each whole sentence (four or more) that a person reads there."""
    said = {}
    for entry in kept():
        if "{" not in entry:
            continue
        joined = re.sub(r"'\s*\+\s*'", "", entry)
        for literal in re.findall(r"'([^']+)'", joined):
            if len(re.findall(r"[A-Za-z]+", literal)) >= 3:
                said[literal.strip(" ·")] = entry
        for outside in re.split(r"\{[^{}]*\}", joined):
            for sentence in re.split(r"(?<=\.)\s+", outside):
                if re.fullmatch(r"[A-Z][^{}<>=]*\.", sentence) and len(sentence.split()) >= 4:
                    said[sentence] = entry
    return said


class TheReleaseStaysARelease(unittest.TestCase):
    #: One lawful edit of each released condition. Each is a condition with no words in it.
    CONDITIONS = (("S23", "isRefused"), ("S24", "isFailed"), ("S25", "isRetired"), ("S26", "signedOut"),
                  ("L14", "updateOwed"), ("L16", "isUnserved"),
                  ("L03", "!read || read.card !== cardId\n      || read.identity !== identity"),
                  ("L03", "\n    !read ||\n    read.card !== cardId ||\n    read.identity !== identity\n  "))
    LABELS = (("S03", "Console access"), ("S05", "Console access"), ("L10", "Audience records"))

    def test_the_floor_accepts_a_lawful_edit_of_each_released_condition_and_label(self):
        for position, new in self.CONDITIONS + self.LABELS:
            with self.subTest(position=position, new=new):
                self.assertEqual([], red(everything(floor), *edited(position, lambda _: new)),
                                 f"{position} was released by #447, and the words floor refuses a lawful edit of it")

    def test_the_round_one_witness_does_not_hold_a_released_spelling(self):
        if importlib.util.find_spec(ROUND_ONE) is None:
            return  # replaced by this file
        witness = importlib.import_module(ROUND_ONE)
        for position, new in self.LABELS + self.CONDITIONS[:1]:
            with self.subTest(position=position, new=new):
                self.assertEqual([], red(everything(witness), *edited(position, lambda _: new)),
                                 f"{position} was released by #447, and the round-one witness pins its spelling")


class HeldWordsStayOutOfAReleasedLabel(unittest.TestCase):
    def test_control_the_teeth_pass_on_the_unchanged_sources(self):
        self.assertEqual([], red(teeth()))

    def test_words_inside_a_kept_compound_entry_are_refused_written_plainly(self):
        said = words_inside_compound_entries()
        self.assertTrue(said, "no kept compound entry was read; the cases would prove nothing")
        for words, entry in said.items():
            for position in ("S03", "L10"):
                with self.subTest(words=words, position=position):
                    self.assertTrue(red(teeth(), *edited(position, lambda _: words)),
                                    f"a released label repeats held words of {entry[:60]!r}: {words!r}")

    def test_round_one_kept_words_in_another_spelling_are_refused(self):
        whole = next(e for e in kept() if not re.search(r"[{}—·]", e) and len(e.split()) >= 4)
        for position in ("S03", "S05", "L10"):
            for gap in ("&#32;", "&nbsp;", "\u200b "):
                words = gap.join(whole.rsplit(" ", 1))
                with self.subTest(position=position, words=words):
                    self.assertTrue(red(teeth(), *edited(position, lambda _: words)),
                                    f"a released label renders held words: {words!r}")

    @unittest.expectedFailure
    def test_OPEN_an_invisible_character_outside_the_list_does_not_hide_held_words(self):
        """EXPECTED_FAILURE: #447, the floor is asked to stop held words hidden on purpose, by any assigned character that Unicode says is not displayed (variation selectors, Mongolian selectors, Khmer inherent vowels)
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_console_panel_sentences.py
        """
        whole = next(e for e in kept() if not re.search(r"[{}—·]", e) and len(e.split()) >= 4)
        first, rest = whole.split(" ", 1)
        accepted = [f"U+{ord(ch):04X}" for ch in "\u17b4\u17b5\u180b\u180d\u180f\ufe00\ufe0f\U000e0100\U000e01ef"
                    if not red(teeth(), *edited("S03", lambda _, ch=ch: f"{first}{ch} {rest}"))]
        self.assertEqual([], accepted)


class ASentenceInAReleasedConditionIsStillASentence(unittest.TestCase):
    def test_round_one_a_sentence_written_in_a_released_condition_is_refused(self):
        for position in ("S23", "S24", "S26", "L14", "L16"):
            for shape in ("ready ? 'Everyone on this card was reached.' : {}",
                          "'Everyone on this card was reached.' || {}",
                          "`Everyone on this card was reached.` || {}",
                          "say('Everyone on this card was reached.') || {}"):
                with self.subTest(position=position, shape=shape):
                    self.assertTrue(red(teeth(), *edited(position, shape.format)),
                                    f"{position}: a new sentence inside a released condition was accepted")


if __name__ == "__main__":
    unittest.main()
