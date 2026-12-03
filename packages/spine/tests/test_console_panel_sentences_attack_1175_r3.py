"""Attack on #1175, round three (head 23183735): words written as a JavaScript comment inside JSX text.

JSX text is not JavaScript. Between two tags, `/* ... */` and `// ...` are ordinary characters, and the page shows
them. The words floor reads every surface through `_COMMENTS`, which strikes both shapes wherever they stand, so the
words inside them never reach a tooth. Main (6aa3d9bb) has the same blind spot: a new paragraph of that shape passes
its floor too. The fault is older than this change, and the change does not make it reachable, so it is OPEN.

Since round three, `routine_docket_view` also strikes comments before it checks a released label. A released label
that renders seated or held words therefore passes, as long as those words are written in a comment shape.

Each case takes a surface's real source, adds the words at one place, and runs the two tests that read the real
surfaces on a copy of the console's folder.
"""
import pathlib
import re
import shutil
import tempfile
import unittest
from unittest import mock

from packages.spine.tests import test_console_panel_sentences as floor

SHELL, LATE = floor.SHELL, "LateDisposition.tsx"
TEETH = ("test_NO_UNRATIFIED_SENTENCE_renders_on_ANY_RULED_SURFACE",
         "test_pending_LateDisposition_words_match_the_exact_docket")
HELD = "Hold to stop every send"  # a seated freeze label on this same surface


def red(surface=None, text=None):
    """The teeth that fail on a copy of the console folder where `surface` reads `text`."""
    with tempfile.TemporaryDirectory() as folder:
        copy = pathlib.Path(folder)
        for source in floor.CONSOLE.glob("*.tsx"):
            shutil.copyfile(source, copy / source.name)
        if surface is not None:
            (copy / surface).write_text(text)
        result = unittest.TestResult()
        with mock.patch.object(floor, "CONSOLE", copy):
            unittest.TestSuite(floor.TheRuledSurfacesHaveNoOTHERSentences(n) for n in TEETH).run(result)
    return sorted({t.id().rsplit(".", 1)[-1] for t, _ in result.failures + result.errors})


def after(surface, anchor, words):
    """The surface's source with `words` written just after the first match of `anchor`."""
    text = floor.source(surface)
    found = re.search(anchor, text)
    if found is None:
        raise AssertionError(f"{surface}: the text this case writes after moved; re-aim it")
    return surface, text[:found.end()] + words + text[found.end():]


def in_slot(surface, anchor, words):
    """The surface's source with the slot matched by `anchor` (group `slot`) replaced by `words`."""
    text = floor.source(surface)
    found = re.search(anchor, text)
    if found is None:
        raise AssertionError(f"{surface}: the released slot this case writes in moved; re-aim it")
    return surface, text[:found.start("slot")] + words + text[found.end("slot"):]


CASES = (
    ("a new paragraph on the shell, /* */",
     after(SHELL, r'<span className="k">Sends</span>', "<p>/* Every campus has been reached. */</p>")),
    ("a new paragraph on late disposition, /* */",
     after(LATE, r"</summary>", "<p>/* Everyone on this card was reached. */</p>")),
    ("a new paragraph on the shell, // with the tag on the next line",
     after(SHELL, r'<span className="k">Sends</span>', "<p>// Every campus has been reached.\n</p>")),
    ("seated words in the released sign-in heading, /* */",
     in_slot(SHELL, r'<section className="card signin"[^>]*>\s*<h3>(?P<slot>[^<>{}]+)</h3>',
             f"Console /* {HELD} */")),
)


class WordsInACommentShapeStillShow(unittest.TestCase):
    def test_control_the_teeth_pass_on_the_unchanged_sources(self):
        self.assertEqual([], red())

    @unittest.expectedFailure
    def test_OPEN_words_written_as_a_comment_inside_JSX_text_are_seen(self):
        """EXPECTED_FAILURE: #447, the floor strikes JavaScript comments inside JSX text, where they are shown words; waits for a scan that strikes comments only in code and in `{/* */}` containers
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_console_panel_sentences.py
        """
        accepted = [label for label, (surface, text) in CASES if not red(surface, text)]
        self.assertEqual([], accepted)


if __name__ == "__main__":
    unittest.main()
