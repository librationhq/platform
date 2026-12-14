"""Exact words in the founder's marked records, issue #444.

The fixture holds only the words under review. Selectors use a stable row,
section, or label so surrounding prose can move. Some rows keep their
Markdown marks, as specified in the founder's published digest table.
"""
import json
import re
import unittest
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = Path(__file__).with_name("ratified_member_words_records.json")
SOURCES = (
    "A45_NOTICE_TEMPLATES.md",
    "ARCHITECTURE.md",
    "PRODUCT_RULINGS.md",
    "REHEARSAL.md",
    "crucible/BOOK_II_THE_RATIFIED_DESIGN.md",
    "crucible/BOOK_V_THE_GAP_LIST.md",
    "db/migrations/0103_the_words_a_person_reads_have_a_release.sql",
    "db/migrations/0104_the_words_a_frightened_person_reads_are_his.sql",
    "db/migrations/0106_the_signed_words_cannot_move.sql",
    "exchange/SEATED_SENTENCES_2026-09-24.md",
    "verifier/README.md",
)
SQL_STRING = r"'(?:[^']|'')*'"
CONTINUED_SQL_STRING = rf"{SQL_STRING}(?:[ \t]*\n\s*{SQL_STRING})*"


def words_at(text, row):
    """Read the marked phrase at one unambiguous anchor."""
    if "release" in row:
        release = re.escape(row["release"])
        template = re.escape(row["template"])
        selector = (
            rf"^\s*\('{release}',\s*'{template}',\s*{SQL_STRING},\s*"
            rf"(?:true|false),\s*ARRAY\[[^\]]*\],\s*"
            rf"(?P<words>{CONTINUED_SQL_STRING}),"
        )
    else:
        selector = row["selector"]
    matches = list(re.finditer(selector, text, flags=re.MULTILINE))
    if len(matches) != 1:
        raise ValueError(f"expected one word anchor, found {len(matches)}")
    words = matches[0]["words"]
    if "release" in row:
        return "".join(
            token[1:-1].replace("''", "'") for token in re.findall(SQL_STRING, words)
        )
    return " ".join(unicodedata.normalize("NFC", words).split())


class RatifiedMemberWordsRecords(unittest.TestCase):
    def test_the_marked_record_words_are_exact(self):
        pins = json.loads(FIXTURE.read_text(encoding="utf-8"))
        self.assertEqual(set(pins), set(SOURCES))
        for source, rows in pins.items():
            path = ROOT / source
            self.assertEqual(path.resolve(), path)
            text = path.read_text(encoding="utf-8")
            self.assertTrue(rows, source)
            self.assertEqual(len({row["id"] for row in rows}), len(rows), source)
            for row in rows:
                with self.subTest(source=source, id=row["id"]):
                    try:
                        actual = words_at(text, row)
                    except ValueError as error:
                        self.fail(f"{source} {row['id']}: {error}")
                    self.assertEqual(actual, row["words"])


if __name__ == "__main__":
    unittest.main()
