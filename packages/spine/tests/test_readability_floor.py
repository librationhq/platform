# AC-7's READABILITY FLOOR, MEASURED — because it is ratified, it
# applies to a surface that ships today, and nothing was checking it.
#
# `exchange/MERGED_FLOORS_PROPOSAL.md` is the floor of record (D-058,
# GROUNDWORK §6: "minima, never targets"). Its AC-7 ★ cell scopes the
# **CDC Clear Communication Index ≥ 90** to "every outbound template".
#
# **⚑ "NONE EXIST YET" WAS TRUE WHEN THIS WAS WRITTEN AND STOPPED BEING
# TRUE ON 2026-08-17.** 0103 seats seven — `spine.notice_templates`, the
# member-facing sentences as a ratified release (founder ruling D-086,
# piece 1). They are BUILD_AUTHORED candidates,
# `notify/templates.py::render_body` refuses to render one, and
# `A45_NOTICE_TEMPLATES.md` carries them for the founder's sitting — so no
# outbound template can reach a person today. But the corpus this file
# measures is no longer all the member-facing prose in the system, and a
# scan that quietly stopped being total is the very defect limit (1) below
# is about.
#
# MEASURED, NOT ASSUMED (2026-08-17 — this module's own `_sentences` and
# `_syllables` run over all seven RENDERED bodies): **FK 4.87** against the
# ≤ 8 floor and **100% of 37 sentences ≤ 20 words** against the ≥ 95%
# floor, worst single sentence 17 words. The templates CLEAR the two
# automatable thirds today; what is owed is the GUARD, not a fix.
#
# **OWED, AND NAMED RATHER THAN QUIETLY DONE:** extending this scan to the
# store means either regex-reading `db/migrations/*.sql` (the shape
# `test_console_lexicon.py` already uses for the registry vocabularies) or
# standing a database up inside a module that is deliberately a pure source
# scan. Both are real choices, and neither belonged in the commit that
# CREATED the corpus — that would be the author of the prose also writing
# the only check on it. It is flagged on A45 (F-A45-6) instead.
#
# AC-7 does NOT so scope **FK ≤ 8** and **≥ 95% of
# sentences ≤ 20 words**: those sit in AC-7, whose subject is
# "Accessibility floor **on both surfaces**". The member surface is a
# surface and it ships, so the floor binds it now.
#
# **IT WAS FAILING WHEN FIRST MEASURED.** 90.5% of sentences were ≤ 20
# words against a ≥ 95% floor — two genuine 21-word offenders, and both
# sat on the paths where it matters most: the in-flight "your report is
# NOT saved" warning and the "do not wait for us" escalation. A
# frightened person reading a 21-word sentence to find a phone number is
# exactly what this floor exists to prevent. Both were split so the
# imperative gets its own sentence; FK improved 5.62 → 4.84 as a
# side-effect, which is the usual sign that a long sentence was doing
# two jobs.
#
# WHAT THIS CANNOT DO, said plainly so nobody reads it as more:
#   1. It measures JSX **text nodes in source**, not the rendered DOM.
#      Only a render is unfoolable, and this suite has no renderer —
#      `web/`'s vitest harness does, and it is in no gate (Q-15). The
#      extraction is therefore inspected rather than trusted: it asserts
#      a floor on how much prose it found, so a parser that silently
#      stops matching fails loudly instead of passing over an empty
#      world.
#   2. It cannot see copy that only exists at runtime (interpolated
#      strings, server-sent text).
#   3. **CDC ≥ 90 is a third of the floor and is NOT automatable here.**
#      It is a 20-item scored instrument with items no parser
#      discharges — "is the main message at the top", "is there a call
#      to action", "does it use the active voice". OWED TO A HUMAN PASS,
#      and named rather than quietly dropped, because an automatable
#      two-thirds must never be allowed to stand in for the whole.
import pathlib
import re
import unittest

WEB = pathlib.Path(__file__).resolve().parents[3] / "web" / "src"

FK_FLOOR = 8.0
SHORT_SENTENCE_WORDS = 20
SHORT_SENTENCE_PCT = 95.0

_JSX_COMMENT = re.compile(r"\{\s*/\*.*?\*/\s*\}", re.S)
_BLOCK_COMMENT = re.compile(r"/\*.*?\*/", re.S)
_LINE_COMMENT = re.compile(r"//[^\n]*")

#: A JSX text node: what sits between a `>` and the next `<` with no
#: brace or bracket between them. **NOT "the file minus the parts that
#: look like code"** — the first version of this scan did that, swept
#: `async function submit(e: React.FormEvent)` in as prose, and reported
#: a confident Flesch-Kincaid of 10.64 over text no person ever reads.
#: It printed what it extracted, which is the only reason that number
#: did not become a recorded fact.
_TEXT_NODE = re.compile(r">([^<>{}]+)<")

#: TypeScript generics look exactly like JSX tags: `useState<Result>
#: ('idle')` makes `>('idle', )<` a perfect text node, and it arrived in
#: the first clean run as a 22-word "sentence". No rendered copy in this
#: codebase contains `=` or `;`, so those two characters separate the
#: cases exactly here. This is still a heuristic over source — see the
#: header's limit (1).
_CODEY = re.compile(r"[=;]")

_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")
_VOWELS = "aeiouy"


def _visible_text(src: str) -> str:
    src = _JSX_COMMENT.sub(" ", src)
    src = _BLOCK_COMMENT.sub(" ", src)
    src = _LINE_COMMENT.sub(" ", src)
    parts = []
    for m in _TEXT_NODE.finditer(src):
        s = " ".join(m.group(1).split())
        if s and re.search(r"[A-Za-z]{2}", s) and not _CODEY.search(s):
            parts.append(s)
    return " ".join(parts)


def _sentences(text: str) -> list[str]:
    out = []
    for raw in _SENTENCE_END.split(text):
        s = " ".join(raw.split()).strip(" —·|")
        # Two words is a label, not prose. Counting labels would flatter
        # every score this file computes.
        if len(s.split()) >= 3:
            out.append(s)
    return out


def _syllables(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    n, prev_vowel = 0, False
    for ch in w:
        is_vowel = ch in _VOWELS
        if is_vowel and not prev_vowel:
            n += 1
        prev_vowel = is_vowel
    if w.endswith("e") and n > 1 and not w.endswith(("le", "ee")):
        n -= 1
    return max(n, 1)


def _surface_sentences() -> list[tuple[str, str]]:
    found = []
    for path in sorted(WEB.glob("*.tsx")):
        if path.name.endswith((".test.tsx", ".spec.tsx")):
            continue
        for s in _sentences(_visible_text(path.read_text())):
            found.append((path.name, s))
    return found


class ReadabilityFloorTest(unittest.TestCase):
    def test_this_guard_can_actually_SEE_the_member_copy(self):
        """**THE VACUITY HALF, and it comes first on purpose.**

        Every number below is computed from whatever the extractor
        returns. An extractor that silently stops matching — a new JSX
        construct, a file rename, a refactor into a component library —
        returns nothing, and a floor computed over nothing PASSES. That
        is the purest empty witness there is: a green tick meaning "I
        looked at no words at all".

        So the corpus itself is pinned. These bounds are deliberately
        far below today's figures; they exist to catch collapse, not to
        pin the copy.
        """
        found = _surface_sentences()
        self.assertGreaterEqual(
            len(found), 15,
            "the readability scan found almost no prose on the member "
            "surface — the extractor has stopped matching, and every "
            "floor below it is being computed over an empty world")
        files = {name for name, _ in found}
        self.assertGreaterEqual(
            len(files), 3,
            "the scan is reaching only one or two files; the member "
            "surface has more than that and the floor must cover it")

    def test_the_member_surface_meets_AC7s_SENTENCE_LENGTH_floor(self):
        """≥ 95% of sentences ≤ 20 words. **This failed when first
        measured** — 90.5%, two 21-word offenders, both on the degraded
        and urgent paths.

        Long sentences are not a style complaint here. The two that
        failed were the ones a person reads while their report may not
        have saved, or while deciding whether to call 911 — the moments
        with the least attention available to spend on a subordinate
        clause.

        **THE FLOOR'S OWN WEAKNESS AT THIS CORPUS SIZE, MEASURED RATHER
        THAN GUESSED.** I sabotaged this by restoring one of the two
        original offenders verbatim, expecting a catch. It SURVIVED 0/2
        — and the guard was right: 20 of 21 sentences is **95.24%**,
        which clears ≥95%. **A percentage floor over ~21 sentences
        tolerates exactly one over-long sentence, of ANY length.** Two
        over-long sentences (82.6%) is CAUGHT 2/2, so the check has real
        teeth; its discriminating power simply scales with the corpus,
        and the corpus is small because the surface is small. When the
        outbound templates land, the same floor bites much harder. This
        is a property of the ratified floor, not a defect in the check —
        and the check asserts the floor as ratified rather than a
        stricter number of my own invention, because "minima, never
        targets" is the founder's line to move, not mine.
        """
        found = _surface_sentences()
        long = [(name, s) for name, s in found
                if len(s.split()) > SHORT_SENTENCE_WORDS]
        pct = 100.0 * (len(found) - len(long)) / len(found)
        self.assertGreaterEqual(
            pct, SHORT_SENTENCE_PCT,
            f"{pct:.1f}% of member-surface sentences are ≤ "
            f"{SHORT_SENTENCE_WORDS} words; AC-7's ratified floor is ≥ "
            f"{SHORT_SENTENCE_PCT}%. Over-long: "
            + " | ".join(f"[{n}] ({len(s.split())}w) {s}" for n, s in long))

    def test_the_member_surface_meets_AC7s_READING_GRADE_floor(self):
        """Flesch-Kincaid ≤ 8. This one PASSED on first measurement
        (5.62, now 4.84) — recorded as a pass rather than quietly
        dropped, because a floor nobody can fail teaches nothing and a
        floor nobody checked is not a floor.

        **SAME MEASURED CEILING: FK IS A CORPUS AVERAGE.** Four dense
        Latinate sentences dropped into the surface SURVIVED 0/2 — they
        moved the mean from 4.84 to roughly 6.5, still under 8. Making
        the whole corpus dense is CAUGHT 2/2. So this catches a surface
        that has drifted, never a single bad paragraph hiding among good
        ones. That is what the metric the floor NAMES can do; a
        worst-sentence rule would catch more and would be a number I
        invented, which is not mine to add."""
        found = _surface_sentences()
        words = [w for _n, s in found for w in s.split()]
        syllables = sum(_syllables(w) for w in words)
        grade = (0.39 * len(words) / len(found)
                 + 11.8 * syllables / len(words) - 15.59)
        self.assertLessEqual(
            grade, FK_FLOOR,
            f"the member surface reads at Flesch-Kincaid grade "
            f"{grade:.2f}; AC-7's ratified floor is ≤ {FK_FLOOR}. "
            f"({len(words)} words in {len(found)} sentences.) A person "
            "reading this may be frightened, in a second language, or "
            "both")


if __name__ == "__main__":
    unittest.main()
