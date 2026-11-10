"""The wire gate's done bar lists the six go-live items, and the two other gate documents point at it.

It reads three files from the repository root. In `WIRE_GATE_CHECKLIST.md` it cuts §4, from its `## 4 ·` heading
to the next `---` line or the end, and asserts that §4 holds each item 4a to 4f by its label and by the code path
or name the item must carry. In `infra/README.md` and `exchange/ACTIVATION_SHEET.md` it asserts exactly one line
naming `WIRE_GATE_CHECKLIST.md` and `§4`, and in `infra/README.md` exactly one line outside the quoted runbook order
(not a `>` line) naming `WIRE_GATE_CHECKLIST.md` and each of `4a`, `4c` and `4d`.

It checks presence only: that each item is listed and that each pointing line and the Gate A line stand. It does not
read whether an item is ticked, and it does not test that any item is true or that any is met.
"""
import pathlib
import re
import unittest

REPO = pathlib.Path(__file__).resolve().parents[3]
CHECKLIST = "WIRE_GATE_CHECKLIST.md"
POINTERS = ("infra/README.md", "exchange/ACTIVATION_SHEET.md")
GATE_A = "infra/README.md"
GATE_A_ITEMS = ("4a", "4c", "4d")

#: Each item's label, and the words its text must carry.
# ponytail: a text key, not a meaning check; a reworded item that keeps its label and its words passes.
ITEMS = {
    "4a": ("app.py", "console_api.py"),
    "4b": ("dispatch.py", "lifecycle.py"),
    "4c": ("deflection-rendered",),
    "4d": ("2b", "2c", "confession.py", "test_confession.py", "restore_reach.py"),
    "4e": ("appeal.py",),
    "4f": ("handoff.py",),
}
ITEM = re.compile(r"^- \[[ xX]\] \*\*(4[a-z]) · ", re.M)


def read(rel):
    return (REPO / rel).read_text(encoding="utf-8")


def done_bar(text):
    """§4 of the checklist: from its `## 4 ·` heading to the next `---` line, or to the end."""
    start = re.search(r"^## 4 · .*$", text, re.M)
    if start is None:
        return ""
    end = re.search(r"^---\s*$", text[start.end():], re.M)
    return text[start.start():start.end() + end.start()] if end else text[start.start():]


def items(section):
    """{label: the item's text, from its label to the next item or the end of the section}."""
    found = list(ITEM.finditer(section))
    return {m.group(1): section[m.start():(found[i + 1].start() if i + 1 < len(found) else len(section))]
            for i, m in enumerate(found)}


def pointing_lines(text):
    return [ln for ln in text.split("\n") if CHECKLIST in ln and "§4" in ln]


def gate_a_lines(text):
    return [ln for ln in text.split("\n")
            if not ln.startswith(">") and CHECKLIST in ln and all(i in ln for i in GATE_A_ITEMS)]


class TheDoneBarListsTheSixGoLiveItems(unittest.TestCase):
    def test_each_item_stands_in_section_4_by_its_label_and_its_words(self):
        bar = items(done_bar(read(CHECKLIST)))
        for label, words in ITEMS.items():
            with self.subTest(item=label):
                self.assertIn(label, bar, f"{CHECKLIST} §4 holds no item {label}")
                for w in words:
                    self.assertIn(w, bar[label], f"{CHECKLIST} §4 item {label} does not name {w}")

    def test_the_bars_opening_sentence_names_the_six(self):
        self.assertIn("4a–4f", done_bar(read(CHECKLIST)).split("\n\n")[1],
                      f"the opening sentence of {CHECKLIST} §4 does not name 4a–4f")


class TheOtherGateDocumentsPointAtTheDoneBar(unittest.TestCase):
    def test_each_holds_exactly_one_line_pointing_at_section_4(self):
        for rel in POINTERS:
            with self.subTest(document=rel):
                self.assertEqual(len(pointing_lines(read(rel))), 1,
                                 f"{rel} does not hold exactly one line naming {CHECKLIST} and §4")

    def test_the_gate_a_runway_holds_exactly_one_line_naming_4a_4c_and_4d(self):
        self.assertEqual(len(gate_a_lines(read(GATE_A))), 1,
                         f"{GATE_A} does not hold exactly one line outside the quote naming {CHECKLIST} and "
                         + ", ".join(GATE_A_ITEMS))


if __name__ == "__main__":
    unittest.main()
