"""Exact rendered text of the fictional notices and correction in #444's drawing."""

from html.parser import HTMLParser
from pathlib import Path
from unicodedata import normalize
import unittest


DRAWING = (
    Path(__file__).resolve().parents[3]
    / "design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html"
)


class _DrawingCopy(HTMLParser):
    """Read the two draft wells and the two parts of the correction."""

    def __init__(self):
        super().__init__()
        self.drafts: list[str] = []
        self.prior: list[str] = []
        self.corrected: list[str] = []
        self._draft: list[str] | None = None
        self._correction = False
        self._correction_span = ""

    def handle_starttag(self, tag, attrs):
        classes = set((dict(attrs).get("class") or "").split())
        if tag == "div" and {"well", "draftwell"} <= classes:
            self._draft = []
        if tag == "div" and "correction" in classes:
            self._correction = True
        if self._correction and tag == "span":
            if "was" in classes:
                self._correction_span = "was"
            elif "lbl" in classes:
                self._correction_span = "label"

    def handle_endtag(self, tag):
        if tag == "div" and self._draft is not None:
            self.drafts.append(_words(self._draft))
            self._draft = None
        if tag == "div" and self._correction:
            self._correction = False
        if tag == "span" and self._correction:
            self._correction_span = ""

    def handle_data(self, data):
        if self._draft is not None:
            self._draft.append(data)
        if self._correction_span == "was":
            self.prior.append(data)
        elif self._correction and not self._correction_span:
            self.corrected.append(data)


def _words(pieces):
    return " ".join(normalize("NFC", "".join(pieces)).split())


class FounderBrowserDesignTextPins(unittest.TestCase):
    def setUp(self):
        self.copy = _DrawingCopy()
        self.copy.feed(DRAWING.read_text(encoding="utf-8"))
        self.copy.close()

    def test_both_fictional_notice_bodies(self):
        # T-255, T-256
        self.assertEqual(self.copy.drafts, [
            "“Water service to Cadwell Commons is interrupted while a main is repaired. "
            "Kitchens close at 21:00 tonight; breakfast moves to Hargrove Hall. Updates "
            "follow here. — Meridian Ridge Facilities”",
            "“Leave Halvorsen Hall now by the nearest stairwell exit. A gas odor is being "
            "investigated. Do not use elevators. Gather at the Quad flagpole. "
            "— Meridian Ridge Safety”",
        ])

    def test_both_quoted_halves_of_the_correction(self):
        self.assertEqual(_words(self.copy.prior), "“Rooms 200–340 affected.”")  # T-257
        self.assertEqual(  # T-258
            _words(self.copy.corrected),
            "→ “Rooms 300–340 affected. We wrote the wrong range; this corrects the record.”",
        )
