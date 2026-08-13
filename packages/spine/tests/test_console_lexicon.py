# PILOT ARC A · R8 — THE LEXICON'S TOTALITY, MACHINE-PROVEN.
#
# **FOUNDER RULING R8, 2026-08-12:** *"A20: HIS DRAWN SENTENCES ARE LAW. One
# lexicon map (literal → his sentence, machine-checked TOTAL so no literal
# escapes), sweep all surfaces; raw literals survive only in the mono
# machine-voice where the drawings themselves used them; unmapped literals =
# §11 flags."*
#
# `web/src/console/lexicon.ts` is that map. This module is the "machine-checked
# TOTAL" half, and it is the whole point of the arc: a lexicon nothing verifies
# is a lexicon that goes stale the first time a migration mints a word, and a
# stale lexicon fails SILENTLY — the surface renders a bare machine term where
# the operator expects a sentence, and nothing anywhere goes red.
#
# **THAT IS NOT HYPOTHETICAL. IT HAD ALREADY HAPPENED, and this guard's own
# derivation is what found it.** 0091 gave `restore_reach_tasks.reason` two
# words and `Escalations.tsx::why()` handled two. **0094 widened the CHECK to
# three** (`channel_failed`, ruling R6's fast-path for a dead channel) and
# nothing gave the third any words, so the last inch — the one surface that
# exists because a real person was not reached — renders `channel_failed` bare
# to an operator today. DON'T 5 says a reason is never bare. One CHECK moved;
# no test anywhere had a reason to notice.
#
# **WHAT THIS MODULE ASSERTS, and why each one is a different failure:**
#
#   1. TOTALITY — the map's keys are EXACTLY the six registries' words minus
#      the three the drawings deliberately keep raw. A word the schema gains
#      goes RED naming it; a key for a word no registry admits goes RED too
#      (a sentence for a dead literal is a claim about a word that cannot
#      arrive).
#   2. AUTHORITY — every sentence that is not `null` cites a line of the
#      founder's locked candidate, **and that line really contains those
#      words.** A cite nobody checks is decoration; this reads the HTML.
#   3. DISCLOSURE — the entries that are NOT his are named in
#      `BUILD_AUTHORED`, are real keys, and are not `null`. The map's whole
#      authority claim is "these are his", so the exceptions must be listed
#      where the claim is made.
#   4. THE TWO HOMES RE-AGREE — DESIGN.md §11-A35's unmapped list is exactly
#      the map's `null` keys. §11 is where he rules; a register that has
#      quietly fallen behind the code is a ruling surface showing him last
#      month's questions.
#
# No container, no network, stdlib only — it costs its shard nothing, and it
# rides `evals/statespec_shards.py`'s auto-discovery (`GLOB = "test*.py"`)
# with zero edits to `evals/`, exactly as `test_console_design.py` does.
import pathlib
import re
import unittest

REPO = pathlib.Path(__file__).resolve().parents[3]
LEXICON_TS = REPO / "web" / "src" / "console" / "lexicon.ts"
MIGRATIONS = REPO / "db" / "migrations"
DESIGN_MD = REPO / "design" / "console" / "DESIGN.md"
CANDIDATE = (REPO / "design" / "console" / "variants"
             / "LOCK-CANDIDATE-the-quiet-cockpit.html")

#: The six registries a rendering surface can be handed a word from, each
#: named by the column that IS the registry. The axis prefix is the map's key
#: namespace and it is load-bearing: `endpoint_suppressed` is a delivery state
#: AND a restore-reach reason, with two different meanings and two different
#: sentences.
REGISTRIES = (
    # (axis, table, column) — read from the LAST declaration in migration
    # order, which is not the first: 0006 declared six delivery states and
    # **0070 dropped that CHECK and declared nine**; 0091 declared two
    # restore-reach reasons and **0094 declared three**. A guard that read
    # the CREATE TABLE and stopped would be total over a schema that has not
    # existed since migration 70.
    ("notice_state", "spine.notices", "state"),
    ("urgency", "spine.notices", "urgency"),
    ("delivery", "spine.delivery_projections", "state"),
    ("channel", "spine.delivery_projections", "channel"),
    ("reason", "spine.restore_reach_tasks", "reason"),
)

#: DESIGN.md §11-A20 / R8 — *"raw literals survive only in the mono
#: machine-voice where the drawings themselves used them"*. These three are
#: the drawings' own raw words: he writes the machine's term and GLOSSES it
#: rather than replacing it, so a sentence here would be a correction to his
#: hand, not an extraction of it. Excluded from the map's domain BY NAME and
#: with the lines that earn each one — an exclusion without a cite is just a
#: hole with a comment on it.
DELIBERATELY_RAW = {
    # L302 `sent = gateway_accepted` (the mono terms tail) · L400
    # `gateway_accepted is the most this room will claim — never "read"` ·
    # L433 `✓ 138 gateway_accepted — the ceiling claim`
    "delivery:gateway_accepted": (302, 400, 433),
    # L295 `Awaiting signature · urgent · overrides quiet hours, recorded` ·
    # L339 `Urgent · awaiting signature`
    "urgency:urgent": (295, 339),
    # L331 `Critical · tripwire "smell of gas" · needs a decision` · L426 the
    # ledger entry's own kicker · L476
    "urgency:critical": (331, 426, 476),
}


def _statements(sql: str) -> list[str]:
    """SQL split into statements with line comments stripped FIRST.

    The strip is not tidiness. 0091's reason CHECK carries the comment
    `(ARCH:803-807)` between its two words, and a value scan that stops at
    the first `)` reads that comment's paren as the end of the IN-list and
    returns an EMPTY vocabulary — a registry of nothing, which passes a
    subset test and proves less than no test at all.
    """
    return re.sub(r"--[^\n]*", "", sql).split(";")


def registry_words(table: str, column: str) -> frozenset[str]:
    """The words `table.column`'s CHECK admits, as the migrations leave it."""
    found: frozenset[str] = frozenset()
    for path in sorted(MIGRATIONS.glob("*.sql")):
        for stmt in _statements(path.read_text()):
            # Anchored on the statement's own verb + table so a FOREIGN KEY
            # mention cannot lend another table's CHECK to this one: 0069's
            # send-attempt table references `spine.notices` and carries its
            # OWN `state IN (…)`, which an unanchored scan reads as the
            # notice lifecycle. It measured seven wrong words before this
            # anchor existed.
            if not re.match(r"\s*(CREATE|ALTER)\s+TABLE\s+%s\b"
                            % re.escape(table), stmt, re.I):
                continue
            m = re.search(r"CHECK\s*\(\s*%s\s+IN\s*\(([^)]*)\)" % column, stmt)
            if m:
                found = frozenset(re.findall(r"'([^']+)'", m.group(1)))
    return found


def event_literals() -> frozenset[str]:
    """`spine.event_literals` — the closed vocabulary, from its own seeds.

    Read from the INSERTs rather than from `statespec/model.py`'s mirror on
    purpose: the mirror is a copy that has fallen behind before (the
    2026-08-09 vocabulary door's P2-6), and this guard's whole claim is that
    a word the SCHEMA gains cannot slip past. `test_assignment_words.py`
    holds the mirror equal to this set from the other side.
    """
    out: set[str] = set()
    for path in sorted(MIGRATIONS.glob("*.sql")):
        for stmt in _statements(path.read_text()):
            if "INSERT INTO spine.event_literals" not in stmt:
                continue
            out |= set(re.findall(r"\(\s*'([a-z_]+\.[a-z_]+)'\s*,", stmt))
    return frozenset(out)


def the_domain() -> frozenset[str]:
    """Every `<axis>:<literal>` a console surface can be handed, minus the
    words the drawings themselves keep raw."""
    keys = {f"event:{lit}" for lit in event_literals()}
    for axis, table, column in REGISTRIES:
        keys |= {f"{axis}:{w}" for w in registry_words(table, column)}
    return frozenset(keys - set(DELIBERATELY_RAW))


#: One entry: its key, whether it answers with a sentence, and the text from
#: its own line through to the next entry (where its cite lives).
_ENTRY = re.compile(r"^  '(?P<key>[^']+)':\s*(?P<val>null\b|')", re.M)


def parse_lexicon() -> tuple[dict[str, bool], dict[str, str]]:
    """(key → answers-with-a-sentence, key → the entry's own text).

    Deliberately a TEXT parse and not a JS one: the cites are comments, and a
    comment is exactly the thing every structured reader throws away. Item 2
    below reads them.
    """
    text = LEXICON_TS.read_text()
    body = text[text.index("export const LEXICON"):]
    body = body[:body.index("\n}\n")]
    hits = list(_ENTRY.finditer(body))
    answers, blocks = {}, {}
    for i, m in enumerate(hits):
        end = hits[i + 1].start() if i + 1 < len(hits) else len(body)
        answers[m.group("key")] = m.group("val") != "null"
        blocks[m.group("key")] = body[m.start():end]
    return answers, blocks


def build_authored() -> frozenset[str]:
    text = LEXICON_TS.read_text()
    block = text[text.index("export const BUILD_AUTHORED"):]
    return frozenset(re.findall(r"'([^']+)'", block[:block.index("])")]))


class TheLexiconIsTotal(unittest.TestCase):
    """R8's "machine-checked TOTAL so no literal escapes", as a witness."""

    def test_the_map_is_TOTAL_over_every_registry_a_surface_reads(self):
        answers, _ = parse_lexicon()
        domain = the_domain()
        missing = sorted(domain - set(answers))
        extra = sorted(set(answers) - domain)
        self.assertEqual(
            [], missing,
            "A WORD CAN REACH A CONSOLE SURFACE WITH NO LEXICON ENTRY. The "
            "schema admits it and the map has never heard of it, so it "
            "renders bare and nobody is asked to rule on it. Add it to "
            "web/src/console/lexicon.ts — `null` if the drawings give no "
            f"sentence, which is the honest answer for most: {missing}")
        self.assertEqual(
            [], extra,
            "THE MAP CARRIES A WORD NO REGISTRY ADMITS — a sentence for a "
            "literal that cannot arrive. Either a migration removed it (and "
            "the entry is now a claim about nothing) or the key is "
            f"misspelled and the real word is rendering raw: {extra}")

    def test_the_DELIBERATELY_RAW_set_is_PINNED_to_these_three(self):
        """**AN EXCLUSION SHRINKS THE DOMAIN, SO IT MAY NOT BE A QUIET EDIT.**

        Every other assertion in this module is an equality against something
        the SCHEMA says. This set is the one input a hand writes freely, and
        a fourth entry silently removes a word from the map's obligations —
        the exact shape of hole the arc exists to close, one layer up. Pinned,
        so widening the exclusion is a founder-visible act with a diff.
        """
        self.assertEqual(
            {"delivery:gateway_accepted", "urgency:urgent", "urgency:critical"},
            set(DELIBERATELY_RAW),
            "the drawn-raw exclusions moved. Each one takes a word OUT of the "
            "map's domain, so this set is pinned: change it in DESIGN.md "
            "§11-A20 and here, in the same act, or not at all")

    def test_the_DELIBERATELY_RAW_words_are_real_and_are_NOT_in_the_map(self):
        """An exclusion must be a decision about a word that exists."""
        answers, _ = parse_lexicon()
        every = ({f"event:{lit}" for lit in event_literals()}
                 | {f"{axis}:{w}" for axis, t, c in REGISTRIES
                    for w in registry_words(t, c)})
        for key in DELIBERATELY_RAW:
            self.assertIn(key, every,
                          f"{key} is excluded from the map as 'drawn raw' and "
                          "no registry admits it — the exclusion is guarding "
                          "a word that does not exist")
            self.assertNotIn(key, answers,
                             f"{key} is BOTH excluded as drawn-raw AND in the "
                             "map. One of the two is wrong and the surface "
                             "will pick whichever it reads first")

    def test_every_DELIBERATELY_RAW_word_is_ON_the_lines_it_cites(self):
        """The drawings really do write these raw, on those lines.

        **WORD-BOUNDED, and the door proved why.** A substring test admits
        `notice_state:draft` on L289 — *"The notice … is drafted"* — because
        `draft` sits inside `drafted`. That is a domain shrink passing on a
        line that does not carry the word at all, which is worse than no
        check: it is a cite that reads verified. `\\b` on both ends.
        """
        lines = CANDIDATE.read_text().splitlines()
        for key, cites in DELIBERATELY_RAW.items():
            word = key.split(":", 1)[1]
            for n in cites:
                self.assertRegex(
                    lines[n - 1].lower(), r"\b%s\b" % re.escape(word),
                    f"{key} claims the candidate writes it raw at L{n}, and "
                    f"L{n} does not carry that WORD: {lines[n - 1][:90]!r}")


class TheSentencesAreHis(unittest.TestCase):
    """R8's "HIS DRAWN SENTENCES ARE LAW" — checked, not asserted."""

    def test_every_sentence_cites_a_drawing_line_or_declares_itself_mine(self):
        answers, blocks = parse_lexicon()
        mine = build_authored()
        for key, has_sentence in answers.items():
            if not has_sentence or key in mine:
                continue
            self.assertRegex(
                blocks[key], r"L\d{2,3}",
                f"{key} answers with a sentence and cites no line of the "
                "locked candidate. Every word on this map is either the "
                "founder's with its L-number or declared BUILD_AUTHORED — "
                "an uncited sentence is this build writing the record's prose")

    def test_every_cited_line_really_carries_those_words(self):
        """The strongest form of "his, verbatim": read the HTML."""
        answers, blocks = parse_lexicon()
        mine = build_authored()
        lines = CANDIDATE.read_text().splitlines()
        checked = 0
        for key, has_sentence in answers.items():
            if not has_sentence or key in mine:
                continue
            said = re.search(r"':\s*'([^']*)'", blocks[key]).group(1)
            for n in (int(x) for x in re.findall(r"L(\d{2,3})", blocks[key])):
                self.assertLessEqual(n, len(lines),
                                     f"{key} cites L{n}, past the end of the "
                                     "candidate")
                self.assertIn(
                    said.lower(), lines[n - 1].lower(),
                    f"{key} renders {said!r} and cites L{n}, which does not "
                    f"say it: {lines[n - 1][:90]!r}. The sentence is not his")
                checked += 1
        # A loop that checked nothing passes exactly like one that checked.
        # MEASURED, not estimated: 8 sentences carrying 13 cites between them,
        # over 10 distinct lines of the candidate (`channel:sms` alone cites
        # three). An earlier draft of this floor said "8 over 11" — a number
        # nobody had counted, which would have let five cites go missing.
        self.assertGreaterEqual(checked, 13, "the cite-verification checked "
                                f"{checked} (line, sentence) pairs — the "
                                "harvest is 8 sentences carrying 13 cites")

    def test_the_sentences_that_are_NOT_his_are_named_as_such(self):
        answers, _ = parse_lexicon()
        mine = build_authored()
        self.assertTrue(mine, "BUILD_AUTHORED is empty. If every sentence is "
                              "now the founder's, say so by deleting the set "
                              "— an empty exception list that still exists "
                              "reads as 'nothing to disclose'")
        for key in sorted(mine):
            self.assertIn(key, answers,
                          f"{key} is declared BUILD_AUTHORED and is not a key")
            self.assertTrue(answers[key],
                            f"{key} is declared BUILD_AUTHORED and answers "
                            "null — an exception disclosing nothing")


class TheRegisterAgreesWithTheMap(unittest.TestCase):
    """DESIGN.md §11 is where he rules. It may not fall behind the code."""

    def test_A35_carries_exactly_the_unmapped_words(self):
        answers, _ = parse_lexicon()
        unmapped = {k for k, has in answers.items() if not has}
        row = [ln for ln in DESIGN_MD.read_text().splitlines()
               if ln.startswith("| **A35**")]
        self.assertEqual(1, len(row), "DESIGN.md §11 must carry exactly one "
                                      "A35 row — the unmapped register")
        listed = set(re.findall(r"`([a-z_]+:[a-z_.]+)`", row[0]))
        self.assertEqual(
            sorted(unmapped - listed), [],
            "A WORD IS UNMAPPED IN THE CODE AND ABSENT FROM §11-A35 — the "
            "surface renders it raw and the register never asks him about "
            f"it: {sorted(unmapped - listed)}")
        self.assertEqual(
            sorted(listed - unmapped), [],
            "§11-A35 asks him to rule on a word that is no longer unmapped — "
            f"the register is showing him a settled question: "
            f"{sorted(listed - unmapped)}")


if __name__ == "__main__":
    unittest.main()
