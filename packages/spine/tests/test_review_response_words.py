"""Pin the words seated for a lost review reply on issue #445, 21 November 2026."""
import json
from pathlib import Path
import unittest

WORDS = Path(__file__).resolve().parents[3] / "web" / "src" / "review_response_words.json"


class ReviewResponseWords(unittest.TestCase):
    def test_only_the_seated_words_are_in_the_review_response_copy(self):
        self.assertEqual(json.loads(WORDS.read_text(encoding="utf-8")), {
            "unconfirmed": "We could not confirm that we received your request for review.",
            "retry": "Please try again.",
        })
