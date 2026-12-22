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
#      the FIVE raw words (three the drawings keep raw, two he ruled raw as an
#      axis). A word the schema gains goes RED naming it; a key for a word no
#      registry admits goes RED too (a sentence for a dead literal is a claim
#      about a word that cannot arrive). BOTH exclusions are PINNED, because
#      an exclusion shrinks the domain.
#   2. AUTHORITY — every sentence that is not `null` cites its authority, in
#      one of exactly two shapes: a line of the founder's locked candidate —
#      **and that line really contains those words**, this reads the HTML — or
#      the sitting that ratified it, `A35-RAT <date>`, **and that sitting's
#      result is really recorded in his register**, item 4 reads the row. A
#      cite nobody checks is decoration whichever authority it names. **ONE
#      ENTRY, AND ONLY ONE, CARRIES A THIRD SHAPE (EX1, and its migration):**
#      `reason:dispatch_expired`'s sentence is the one issue 483 approves
#      verbatim, cited `issue 483`. The issue is not a file this test can
#      read, so the entry is pinned instead, its words and its cite byte for
#      byte (`ISSUE_483_ENTRY`); the shape admits no other key.
#   3. DISCLOSURE — the entries that are NOT his are named in
#      `BUILD_AUTHORED`, are real keys, and are not `null`. **There are none
#      left** — `A35-RAT 2026-08-14` ratified the last two — so the
#      declaration is DELETED and the guard holds the map to never marking an
#      entry build-authored without one. Every tooth returns with the set.
#   4. THE TWO HOMES RE-AGREE — DESIGN.md §11-A35's unmapped list is exactly
#      the map's `null` keys, and §11's `A35-RAT` row is exactly what the
#      sitting settled (the sentences citing it, plus the two words it ruled
#      raw). §11 is where he rules; a register that has quietly fallen behind
#      the code is a ruling surface showing him last month's questions.
#   5. NO SECOND HOME — no console surface falls back from a lexicon read to
#      prose written at the call site. R8's sweep left exactly one such
#      sentence alive (the fate row's tail, which was not a map entry and so
#      was nobody's to cite); row 12's ratification retired it and this
#      refuses the next one structurally.
#   6. NO RAW DETAIL (door 4480 A3, 2026-09-24) — every `detail` the web
#      code touches passes W-1's typeof rule first, so a validation 422's
#      LIST never reaches a page as "[object Object]"; the guarded readers
#      are pinned by equality, so a scan over nothing goes red.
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

#: **HIS EIGHT DRAWN SENTENCES, PINNED BY TEXT** — the same law
#: `DELIBERATELY_RAW` uses, and the residual the lexicon cure left open.
#:
#: `cite_refusal` proves a sentence is ON the line it cites. It cannot prove
#: it is THE sentence: `'event:report.received'` cites L426, whose text reads
#: *"Case opened — gas odor, …"*, so swapping his headline `Case opened` for
#: `gas odor` passes all three clauses — same line, real English, not another
#: registry's literal, whole-word-bounded — and the ledger's headline would
#: then read a phrase he wrote as a DETAIL wearing his authority as a NAME.
#: Every drawn cite has that shape; a line long enough to be worth citing is
#: long enough to donate a second phrase.
#:
#: So the drawn map is pinned the way the raw words are: BY NAME, WITH ITS
#: TEXT AND ITS CITE. `cite_refusal` still runs over every one of them —
#: this pin is the second lock, not a replacement — and a sentence that
#: changes moves BOTH, which is what makes a change deliberate rather than
#: silent. A ninth drawn sentence is a new row here, with its L-number.
DRAWN = {
    "event:correction.issued": ("Correction issued", "L438"),
    "event:notice.resolved": ("Notice ended", "L430"),
    "event:report.received": ("Case opened", "L426"),
    "notice_state:pending_approval": ("awaiting signature", "L295, L339, L465"),
    "delivery:endpoint_suppressed": ("they texted STOP — honored ahead of the roster", "L355"),
    "channel:email": ("email", "L300, L467"),
    "channel:sms": ("SMS", "L300, L393, L467"),
    "channel:voice": ("voice", "L393"),
}

#: The founder's ratification cite. The A35 sheet returned FULLY RULED on
#: 2026-08-14 — 16 candidates ratified as drafted, the 2 already-live
#: build-authored sentences ratified unchanged, 2 words ruled RAW as an axis,
#: nothing struck. This is what a ratified sentence carries where a drawn one
#: carries its `L<n>`, and `_CITE` below admits both shapes and no others.
RATIFIED = "A35-RAT 2026-08-14"

#: **RULED RAW — A SECOND EXCLUSION, WITH A DIFFERENT KIND OF EVIDENCE, AND
#: THAT IS WHY IT IS A SECOND SET AND NOT TWO MORE ROWS ABOVE.**
#:
#: `DELIBERATELY_RAW` means *the drawing itself writes the machine's term and
#: glosses it*, and every member pays for that claim with lines of the locked
#: candidate that `test_every_DELIBERATELY_RAW_word_is_ON_the_lines_it_cites`
#: reads. These two cannot pay it, and the measurement is the point:
#:
#:   · **`elevated` does not appear in the locked candidate at all** — not as
#:     the class, not as a word. There is no line to cite.
#:   · **`routine` appears twice and never as the urgency class** — L291
#:     *"Three routine items hold for morning"* and L314's ask-well example
#:     *"hold everything routine"*, both ordinary English. A cite to either
#:     would pass the word-bounded check and be false, which is the exact
#:     failure that guard's own docstring names: a domain shrink passing on a
#:     line that does not carry the word, a cite that READS verified.
#:
#: So filing them above would have forced one of two things: a false cite, or
#: a guard branched to skip its own check for two of its members. Both bend a
#: guard around a ruling. Their authority is not a drawing — it is his ruling
#: on the sheet ("the two you never drew match the two you did"), so they are
#: held HERE, cited to the sitting, and pinned by their own test. The pin that
#: moved is this one, and it moved WITH the ruling; `DELIBERATELY_RAW` stays
#: exactly three, because his DRAWN raw words did not move.
RULED_RAW = {
    "urgency:routine": RATIFIED,
    "urgency:elevated": RATIFIED,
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


#: A SEEDED LITERAL, IN EVERY SHAPE A MIGRATION MAY LAWFULLY WRITE IT.
#:
#: **THE OLD SHAPE WAS `\\(\\s*'([a-z_]+\\.[a-z_]+)'\\s*,` AND IT WAS BLIND
#: TWICE OVER** (the 2026-08-21 re-door's R8-2). It demanded a COMMA after the
#: literal, so a single-column seed — `INSERT INTO spine.event_literals
#: (literal) VALUES ('freeze.thrown')`, which `spine.event_literals` admits
#: because only `literal` is `PRIMARY KEY`-and-required-by-name — closed with
#: `)` and was never seen. And it admitted no DIGIT, so `card.v2_merged` was
#: invisible too. Either way the word would reach a console surface with no
#: map entry, the totality test would stay GREEN over a domain missing it, and
#: §11-A35 would never carry it onto his sheet. That is the arc's own failure
#: mode — a stale lexicon failing SILENTLY — reached through the guard.
#:
#: Widened to end on `,` OR `)` and to admit digits in both halves. **The
#: widening is behaviour-preserving on today's tree, MEASURED: 82 literals
#: before, the same 82 after, no word gained and none lost** — it buys the
#: shapes tomorrow may use, not a different reading of today's migrations.
#:
#: **THE CEILING, NAMED (the module is stdlib-only and container-free by
#: choice, so the derivation is a regex over SQL TEXT and not a query against
#: a live table).** Three lawful seeding shapes remain unreadable and none is
#: used today: `INSERT … SELECT` from another relation, a literal assembled by
#: concatenation, and a seed inside a `DO $$ … $$` block. There is also no
#: CHECK on `literal`'s SHAPE — 0002 declares it `text PRIMARY KEY` — so a
#: literal that is not `namespace.word` in `[a-z0-9_]` is admitted by the
#: SCHEMA and invisible HERE. A migration that reaches for any of the four
#: must widen this pattern in the same act.
_LITERAL = re.compile(r"\(\s*'([a-z0-9_]+\.[a-z0-9_]+)'\s*[,)]")


def literals_in(sql: str) -> frozenset[str]:
    """Every `spine.event_literals` literal a piece of SQL TEXT seeds.

    Split out from `event_literals()` so the derivation itself can be driven
    with SQL that is not on disk — which is how
    `test_the_derivation_SEES_every_shape_a_migration_may_seed` proves the
    pattern reads a shape BEFORE a migration ships one, without touching a
    shipped migration to do it.
    """
    out: set[str] = set()
    for stmt in _statements(sql):
        if "INSERT INTO spine.event_literals" not in stmt:
            continue
        out |= set(_LITERAL.findall(stmt))
    return frozenset(out)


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
        out |= literals_in(path.read_text())
    return frozenset(out)


def the_domain() -> frozenset[str]:
    """Every `<axis>:<literal>` a console surface can be handed, minus the
    five raw words: the three the drawings keep raw and the two he ruled raw
    as an axis. Both exclusions shrink the domain, so both are pinned."""
    keys = {f"event:{lit}" for lit in event_literals()}
    for axis, table, column in REGISTRIES:
        keys |= {f"{axis}:{w}" for w in registry_words(table, column)}
    return frozenset(keys - set(DELIBERATELY_RAW) - set(RULED_RAW))


def every_literal() -> frozenset[str]:
    """THE MACHINE'S OWN VOCABULARY — every wire word any registry admits,
    lower-cased and stripped of its axis. The five raw words are IN it: they
    are excluded from the MAP's obligations, not from the schema."""
    return frozenset(
        w.lower() for w in (set(event_literals())
                            | {w for _, t, c in REGISTRIES
                               for w in registry_words(t, c)}))


#: A markup tag. Replaced by a HARD BOUNDARY (a newline) rather than deleted,
#: so a "sentence" can neither be read out of an attribute nor straddle two
#: elements to make itself true.
_TAG = re.compile(r"<[^>]*>")


def cite_refusal(said: str, line: str, own_literal: str,
                 literals: frozenset[str]) -> str:
    """`''` when `line` really carries `said` as a phrase the founder wrote;
    otherwise THE REASON it does not, in words a failure message can print.

    **THE PREDICATE, STATED — AND IT IS THE P1 THE 2026-08-21 RE-DOOR FOUND.**
    This check was `assertIn(sentence, cited_line)`: a bare substring, over a
    line of HTML. So `'event:report.received': 'critical'` cited to L426
    PASSED — `critical` is a fragment of that line, sitting in the urgency
    kicker's own span — and so did `'channel:email': 'mail'`, and so would
    `'h5'` or `'class="kicker"'`. Any fragment of any cited line could wear
    his authority on the ledger headline, which is the one thing the whole
    arc exists to make impossible.

    Three clauses, and each one refuses a forgery the other two admit:

      1. **NOT ANOTHER REGISTRY'S WIRE LITERAL.** A sentence that IS a
         machine word — on an axis that is not its own key's — is the wire
         wearing a human slot, whatever line carries it. This is what refuses
         `report.received → 'critical'`: `critical` is `urgency`'s word. A key
         may of course render its OWN literal (`channel:email` → `email`,
         `channel:sms` → `SMS`, `channel:voice` → `voice`: three of his eight
         drawn words are the wire's own term, kept because a map that omits
         the words he DID write is not total), so the key's own literal is
         exempted and nothing else is.
      2. **IN THE LINE'S TEXT, NOT ITS MARKUP.** Tags become hard boundaries,
         so `h5`, `span`, `kicker` and `class="kicker"` are not on any line —
         and no sentence may be assembled across an element boundary.
      3. **WHOLE-WORD-BOUNDED** (`(?<!\\w)…(?!\\w)`). This is what refuses
         `channel:email → 'mail'`: `mail` lives inside `email`. It is the
         same tooth `test_every_DELIBERATELY_RAW_word_is_ON_the_lines_it_cites`
         already had and this check did not.

    **WHY THERE IS NO PHRASE-BOUNDARY CLAUSE AND NO LENGTH FLOOR, MEASURED
    RATHER THAN ASSUMED.** The obvious fourth clause — the sentence must sit
    between phrase delimiters (line edge, `.,;:—–()"'`, `·`) — was tested
    against his own thirteen cites and REFUSES THREE OF THEM: `SMS` on L393
    (`SMS first · voice follows`), `email` on L300 (`SMS, then email`) and
    `voice` on L393 (`voice follows`) each have a bare space and an ordinary
    English word on one side. Nor can a length gate rescue it: the shortest
    sentence on the map is `SMS` at **3** characters, so any floor at N ≥ 3
    catches exactly the three cites the clause would break. A rule that
    refuses his own drawing is not a stricter guard, it is a wrong one — so
    the wire-literal clause does that work instead, and it does it for a
    reason that is about AUTHORSHIP rather than about typography.
    """
    said = said.strip().lower()
    if said in literals and said != own_literal.strip().lower():
        return ("it IS another registry's wire literal — the machine's own "
                "word wearing a human slot, whatever line carries it")
    text = _TAG.sub("\n", line).lower()
    if not re.search(r"(?<!\w)%s(?!\w)" % re.escape(said), text):
        return "the line's TEXT does not carry those words as a whole phrase"
    return ""


#: One entry: its key, whether it answers with a sentence, and the text of the
#: entry ITSELF — its own line, its value's continuation lines, and any cite
#: comment indented UNDER it. See `parse_lexicon` for the boundary and why the
#: old one (run to the next entry) was a hole.
_ENTRY = re.compile(r"^  '(?P<key>[^']+)':\s*(?P<val>null\b|')", re.M)

#: **THE BLOCK BOUNDARY, AND IT IS THE FILE'S OWN CONVENTION, MEASURED.** In
#: `lexicon.ts` a comment at indent 2 is a LEADING note introducing what comes
#: after it; a comment at indent 4 is a CONTINUATION of the entry above it —
#: which is where the three multi-line `reason:` sentences carry their
#: `A35-RAT` cite. Measured over the whole map body on 2026-08-21: 86 comment
#: lines at indent 2, 3 at indent 4, nothing else. `_ENTRY_ENDS` is the first
#: shape; `_COMMENT_INDENT` proves the convention is still total, because a
#: parse that silently guesses a boundary is the defect this cures.
_ENTRY_ENDS = re.compile(r"^  //", re.M)
_COMMENT_INDENT = re.compile(r"^( *)//", re.M)

#: The two shapes a cite may take, and no others: a line of the locked
#: candidate, or the sitting that ratified the sentence. The date is matched
#: as a shape rather than pinned to one sitting for the same reason `L\d{2,3}`
#: is not pinned to one line — a second ratification is lawful; an uncited
#: sentence never is.
_CITE = re.compile(r"L\d{2,3}|A35-RAT \d{4}-\d{2}-\d{2}")
_RAT_CITE = re.compile(r"A35-RAT \d{4}-\d{2}-\d{2}")

#: **THE ONE ENTRY WHOSE AUTHORITY IS ISSUE 483 (EX1, its migration), PINNED BYTE
#: FOR BYTE.** The fifth last-inch reason's operator sentence is the one the
#: issue approves verbatim: *"The notice expired before dispatch finished.
#: The record does not confirm reach for this person. A human must check the
#: last inch."* No file on the road carries that approval, so this pin is the
#: check: a changed word, a changed cite, or the `issue 483` cite on any
#: other key goes RED. Founder-approved with the pull request that seats it.
ISSUE_483_KEY = "reason:dispatch_expired"
ISSUE_483_ENTRY = (
    "'reason:dispatch_expired': 'The notice expired before dispatch "
    "finished. The record does '\n"
    "    + 'not confirm reach for this person. A human must check the last "
    "inch.',\n"
    "    // issue 483 (EX1): approved verbatim")


def parse_lexicon() -> tuple[dict[str, bool], dict[str, str]]:
    """(key → answers-with-a-sentence, key → the entry's own text).

    Deliberately a TEXT parse and not a JS one: the cites are comments, and a
    comment is exactly the thing every structured reader throws away. Item 2
    below reads them.
    """
    text = LEXICON_TS.read_text()
    body = text[text.index("export const LEXICON"):]
    body = body[:body.index("\n}\n")]
    # THE CONVENTION THE BOUNDARY RESTS ON, CHECKED RATHER THAN ASSUMED.
    indents = {len(m.group(1)) for m in _COMMENT_INDENT.finditer(body)}
    assert indents <= {2, 4}, (
        f"lexicon.ts comments now sit at indents {sorted(indents)}. This "
        "parse reads indent 2 as a LEADING note (it belongs to what follows) "
        "and indent 4 as a CONTINUATION of the entry above; a third indent "
        "means the block boundary below is guessing, and a guessed boundary "
        "is exactly how a neighbour's cite came to satisfy an uncited "
        "sentence")
    hits = list(_ENTRY.finditer(body))
    answers, blocks = {}, {}
    for i, m in enumerate(hits):
        end = hits[i + 1].start() if i + 1 < len(hits) else len(body)
        # **THE FIX FOR THE RE-DOOR'S c9f0232 F2 (2026-08-21).** This used to
        # run each entry's block to the NEXT ENTRY'S START, which swallowed
        # the next entry's LEADING comment — so an uncited sentence was
        # satisfied by its NEIGHBOUR's `A35-RAT` cite, and the authority check
        # was driven GREEN on main with a real sentence citing nothing at all.
        # The block now stops at the first leading note, which is the standard
        # reading (a comment above a thing belongs to the thing below it) and
        # keeps the indent-4 continuation cites where they belong.
        lead = _ENTRY_ENDS.search(body, m.end(), end)
        if lead is not None:
            end = lead.start()
        answers[m.group("key")] = m.group("val") != "null"
        blocks[m.group("key")] = body[m.start():end]
    return answers, blocks


def build_authored() -> frozenset[str]:
    """The declared exceptions, or NOTHING when the declaration is gone.

    It is gone as of `A35-RAT 2026-08-14`: the two sentences it disclosed were
    put to the founder as candidates and he ratified both, so there is nothing
    left to except. Its own guard demanded the deletion rather than an empty
    set ("an empty exception list that still exists reads as 'nothing to
    disclose'"), and the guard below keeps every tooth for the day one comes
    back — an absent declaration is not a licence, it is the stronger claim,
    and item 2 then holds EVERY sentence to a cite with no exception at all.
    """
    text = LEXICON_TS.read_text()
    at = text.find("export const BUILD_AUTHORED")
    if at < 0:
        return frozenset()
    block = text[at:]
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

    def test_the_derivation_SEES_every_shape_a_migration_may_seed(self):
        """**THE DOMAIN IS ONLY AS TOTAL AS THE READ THAT DERIVES IT.**

        Every other assertion here compares the map against `the_domain()`.
        If the derivation cannot SEE a seeded word, the map is total over a
        domain with a hole in it and every one of those assertions passes
        while a word reaches a console surface bare — the exact silent
        staleness the module's header calls the whole point of the arc, one
        layer down.

        Two shapes the pattern was blind to on 2026-08-21, driven through the
        derivation as SQL TEXT — no migration is touched to test a migration
        shape, and no shipped file is edited to make a guard go red:

          · **single-column** — `spine.event_literals` has one required
            column named in the seed (`literal` is the PRIMARY KEY;
            `namespace`/`added_version` are `NOT NULL` and would have to be
            defaulted, which a migration may lawfully do), so a seed can end
            the literal on `)` and never on `,`.
          · **a digit in the word** — nothing in 0002 constrains the
            literal's SHAPE, so `card.v2_merged` is as lawful as
            `card.merged`.
        """
        self.assertIn(
            "freeze.thrown",
            literals_in("INSERT INTO spine.event_literals (literal) "
                        "VALUES ('freeze.thrown');"),
            "the derivation cannot see a SINGLE-COLUMN seed. A migration "
            "that mints a word this way adds it to the schema and not to "
            "`the_domain()`, so the totality test stays green over a domain "
            "missing it and the word renders raw with nobody asked to rule "
            "on it (§11-A34 poses exactly this `freeze.*` question)")
        self.assertIn(
            "card.v2_merged",
            literals_in("INSERT INTO spine.event_literals (literal, "
                        "namespace, added_version, note)\n"
                        "VALUES ('card.v2_merged', 'card', 'v2', NULL);"),
            "the derivation cannot see a literal carrying a DIGIT. Nothing "
            "in the schema forbids one, so this is a word the migrations may "
            "lawfully mint tomorrow and the map would never be asked for")
        # THE CONTROL: a widened pattern that reads MORE of today's tree than
        # the old one did would be a different bug wearing the cure's clothes.
        # The real migrations must still derive the same vocabulary, and the
        # two shapes above must not be findable in them — they are futures.
        self.assertEqual(
            frozenset(), event_literals() & {"freeze.thrown", "card.v2_merged"},
            "a migration now seeds one of the probe's invented words. The "
            "probe is about a SHAPE the derivation must read, not a word the "
            "schema has — re-word the probe")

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

    def test_the_RULED_RAW_words_are_real_and_are_NOT_in_the_map(self):
        """Same two teeth as the drawn-raw set: a decision about a word that
        exists, and never in both places at once."""
        answers, _ = parse_lexicon()
        every = ({f"event:{lit}" for lit in event_literals()}
                 | {f"{axis}:{w}" for axis, t, c in REGISTRIES
                    for w in registry_words(t, c)})
        for key in RULED_RAW:
            self.assertIn(key, every,
                          f"{key} is excluded from the map as 'ruled raw' and "
                          "no registry admits it — the exclusion is guarding "
                          "a word that does not exist")
            self.assertNotIn(key, answers,
                             f"{key} is BOTH ruled raw AND in the map. One of "
                             "the two is wrong and the surface will pick "
                             "whichever it reads first")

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
        """**EXTENDED, NOT LOOSENED, FOR THE RATIFICATION (E19.7).**

        A word can reach this map two ways now: he DREW it, or he RULED on it.
        The old shape admitted only the first, so seating his ratified
        sentences under it would have meant either a fake `L<n>` or a guard
        that stopped asking — one more sentence cited to a line that does not
        carry it, or the check deleted. `_CITE` gains the second shape and
        keeps the first; a sentence with NEITHER still goes RED, which is the
        whole tooth. What backs the new shape is
        `test_every_RATIFIED_sentence_is_recorded_in_the_register` below: the
        drawn cites are checked against the HTML, and the ratified ones
        against his own register, because a cite nobody can check is
        decoration whichever authority it names.
        """
        answers, blocks = parse_lexicon()
        mine = build_authored()
        for key, has_sentence in answers.items():
            if key == ISSUE_483_KEY:
                # the third shape, for this key alone: pinned, never matched
                self.assertTrue(has_sentence)
                self.assertNotIn(key, mine)
                self.assertEqual(
                    blocks[key].strip(), ISSUE_483_ENTRY,
                    "the sentence issue 483 approves, or its cite, changed")
                continue
            self.assertNotIn(
                "issue 483", blocks[key],
                f"{key} borrows the cite pinned to {ISSUE_483_KEY} alone")
            if not has_sentence or key in mine:
                continue
            self.assertRegex(
                blocks[key], _CITE.pattern,
                f"{key} answers with a sentence and cites neither a line of "
                "the locked candidate nor the sitting that ratified it. Every "
                "word on this map is his — drawn, with its L-number, or "
                f"ratified, with {RATIFIED!r} — and an uncited sentence is "
                "this build writing the record's prose")

    def test_every_cited_line_really_carries_those_words(self):
        """The strongest form of "his, verbatim": read the HTML.

        **RE-GRADED, NEVER LOOSENED (E19.7).** The old expectation was
        `assertIn(sentence, cited_line)` and every pair that passed it still
        passes: `cite_refusal` is strictly stronger, and the harvest it
        verifies is the same 8 sentences over the same 13 cites. What it adds
        is the three clauses that predicate's own docstring states — the ones
        a bare substring did not have, and through which two forgeries walked.
        """
        answers, blocks = parse_lexicon()
        mine = build_authored()
        lines = CANDIDATE.read_text().splitlines()
        literals = every_literal()
        checked, on_lines, sentences = 0, set(), set()
        for key, has_sentence in answers.items():
            if not has_sentence or key in mine:
                continue
            said = re.search(r"':\s*'([^']*)'", blocks[key]).group(1)
            for n in (int(x) for x in re.findall(r"L(\d{2,3})", blocks[key])):
                self.assertLessEqual(n, len(lines),
                                     f"{key} cites L{n}, past the end of the "
                                     "candidate")
                why = cite_refusal(said, lines[n - 1], key.split(":", 1)[1],
                                   literals)
                self.assertEqual(
                    "", why,
                    f"{key} renders {said!r} and cites L{n} — {why}: "
                    f"{lines[n - 1][:90]!r}. The sentence is not his")
                checked += 1
                on_lines.add(n)
                sentences.add(key)
        # A loop that checked nothing passes exactly like one that checked.
        # MEASURED, not estimated: 8 sentences carrying 13 cites between them,
        # over 10 distinct lines of the candidate (`channel:sms` alone cites
        # three). An earlier draft of this floor said "8 over 11" — a number
        # nobody had counted, which would have let five cites go missing.
        self.assertGreaterEqual(checked, 13, "the cite-verification checked "
                                f"{checked} (line, sentence) pairs — the "
                                "harvest is 8 sentences carrying 13 cites")
        # **AND THE OTHER TWO NUMBERS THAT SENTENCE CLAIMED, NOW ENFORCED**
        # (the 2026-08-21 re-door's R8-7). `checked` counts PAIRS, so three
        # sentences all citing L300 satisfied a floor of 13 while nine of the
        # ten lines went unread — the comment said "over 10 distinct lines"
        # and nothing anywhere counted them. Both halves of the harvest are
        # floored now: 8 sentences, 10 distinct lines of the candidate.
        self.assertGreaterEqual(
            len(on_lines), 10,
            f"the cite-verification read {len(on_lines)} DISTINCT lines of the "
            "candidate — the harvest is 8 sentences over 10 distinct lines, "
            "and a floor on pairs alone is satisfied by one line cited "
            f"thirteen times: {sorted(on_lines)}")
        self.assertGreaterEqual(
            len(sentences), 8,
            f"the cite-verification covered {len(sentences)} SENTENCES — the "
            "harvest is the 8 words he drew, and a sentence that quietly "
            f"stopped citing a line is one nobody is checking: "
            f"{sorted(sentences)}")

    def test_the_DRAWN_sentences_are_HIS_EXACT_WORDS_and_no_other(self):
        """**THE SECOND LOCK ON HIS AUTHORITY** — the residual `cite_refusal`
        cannot close from where it stands.

        That predicate asks whether a sentence is ON the line it cites. This
        asks whether it is THE sentence. The gap between the two is one
        substitution wide: `'event:report.received': 'gas odor'` cited to L426
        passes all three clauses — his own line, his own words, whole-word
        bounded, no other registry's literal — and the ledger headline would
        read the DETAIL of an incident where the NAME of the act belongs.

        The map's L-cited entries are held to `DRAWN`, key for key and
        character for character, INCLUDING the cite. A drawn sentence that
        changes moves both, in one act, by a hand that meant to."""
        answers, blocks = parse_lexicon()
        mine = build_authored()
        on_map = {}
        for key, has_sentence in answers.items():
            if not has_sentence or key in mine:
                continue
            cites = ", ".join(f"L{n}" for n in
                              re.findall(r"L(\d{2,3})", blocks[key]))
            if not cites:
                continue
            said = re.search(r"':\s*'([^']*)'", blocks[key]).group(1)
            on_map[key] = (said, cites)
        self.assertEqual(
            on_map, DRAWN,
            "the DRAWN map moved. Every sentence here is the founder's, "
            "verbatim, with the line of the locked candidate it came from — "
            "and a fragment of a cited line is not the sentence he wrote, "
            "however truly that line carries it")

    def test_the_authority_check_REFUSES_a_fragment_of_the_cited_line(self):
        """**THE P1, PLANTED AND REFUSED — IN MEMORY, NEVER ON THE MAP.**

        The 2026-08-21 re-door drove `'event:report.received': 'critical'` and
        `'channel:email': 'mail'` onto the real map and the guard stayed GREEN
        13/13: the check was `assertIn`, so ANY fragment of a cited line —
        another axis's wire word, a tag name, an attribute — could wear his
        authority on the ledger headline. The forgeries are driven through
        `cite_refusal` HERE instead of onto `lexicon.ts`, for the reason this
        module exists: the map may carry no sentence he did not give, not even
        for the length of a test run. Each row names the clause that refuses
        it; a clause that goes soft loses its own row.
        """
        lines = CANDIDATE.read_text().splitlines()
        literals = every_literal()
        for key, said, n, clause in (
            # 1 — another registry's wire literal (`urgency:critical`), which
            # IS on L426, inside the kicker span beside his headline.
            ("event:report.received", "critical", 426, "wire literal"),
            # 3 — `mail` lives inside `email`, on both of that key's cites.
            ("channel:email", "mail", 300, "word boundary"),
            ("channel:email", "mail", 467, "word boundary"),
            # 2 — markup: a tag name, an attribute, and an element that wraps
            # the very sentence being cited.
            ("event:report.received", "h5", 426, "markup"),
            ("event:report.received", 'class="kicker"', 426, "markup"),
            ("notice_state:pending_approval", "div", 295, "markup"),
            # 2 again, and it is the CONTROL ON THE `\n`: this straddles an
            # element boundary, so it is refused only because a tag becomes a
            # HARD boundary. A normalisation that deleted tags to nothing
            # would splice his headline onto the kicker's word and accept it —
            # the one row here the old `assertIn` also refused, kept because
            # the clause it guards is the one a cure could get subtly wrong.
            ("event:report.received", "Halvorsen Hall critical", 426,
             "straddles two elements"),
        ):
            why = cite_refusal(said, lines[n - 1], key.split(":", 1)[1],
                               literals)
            self.assertNotEqual(
                "", why,
                f"THE AUTHORITY CHECK ACCEPTS A FORGERY: {key} → {said!r} "
                f"cited to L{n} passes, and it should be refused on the "
                f"{clause} clause. A fragment of a cited line is not a "
                f"sentence he wrote: {lines[n - 1][:90]!r}")

    def test_the_sentences_that_are_NOT_his_are_named_as_such(self):
        """**THE DECLARATION IS GONE, AND ITS TEETH ARE NOT.**

        `A35-RAT 2026-08-14` ratified both sentences it disclosed, so the set
        was DELETED rather than emptied — which is what the old assertion
        below asked for in its own failure message. Every tooth it had still
        bites the moment a `BUILD_AUTHORED` declaration comes back: non-empty,
        real keys, no null exceptions. And while it is absent, the map may not
        keep CLAIMING exceptions it no longer has — a header still advertising
        build-authored entries after the last one was ratified is the same
        drift in prose that the register test refuses in the list.
        """
        answers, _ = parse_lexicon()
        text = LEXICON_TS.read_text()
        if "export const BUILD_AUTHORED" not in text:
            self.assertNotIn(
                "BUILD-AUTHORED §11-A35", text,
                "the BUILD_AUTHORED declaration is gone and the map still "
                "MARKS an entry as build-authored. One of the two is a lie "
                "about whose sentence that is")
            return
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

    def test_A20_carries_the_DERIVED_counts_and_not_last_months(self):
        """**A20 QUOTES SIX NUMBERS ABOUT THE MAP AND NOTHING HELD ANY OF
        THEM.** 0102 minted one literal; A35's list moved because a guard
        forced it, §5.7's ledger prose moved because it was read — and A20
        sat there reading *106 words · `event_literals` 81 · 111 in all · 81
        event literals · 80 still wait*, every one of them false, in the
        register where he rules. Silent rot in a ruling surface is the class
        this file exists for; the C5-7 door caught it.

        **THIS DERIVES, IT DOES NOT RESTATE.** Every number comes from the
        MIGRATIONS through the same functions the totality test uses — the
        registry sizes from their CHECKs, the literal count from the
        `event_literals` INSERTs, the unmapped count from the map's own null
        keys. Nothing here is a constant a hand can bring into agreement with
        the prose; bring the prose into agreement with the schema or this
        stays red.

        THE COST, NAMED: the anchors are prose fragments, so re-wording that
        sentence reddens this and the new wording must be re-seated. That is
        the same bargain `test_A35_carries_exactly_the_unmapped_words`
        already makes, and it is the cheaper half — a re-seat is a diff
        somebody reads, and the alternative is what was there before, which
        was nothing.
        """
        answers, _ = parse_lexicon()
        sizes = {axis: len(registry_words(t, c)) for axis, t, c in REGISTRIES}
        n_events = len(event_literals())
        n_all = n_events + sum(sizes.values())
        n_domain = len(the_domain())
        n_unmapped = len([k for k, has in answers.items() if not has])

        row = [ln for ln in DESIGN_MD.read_text().splitlines()
               if ln.startswith("| **A20**")]
        self.assertEqual(1, len(row), "DESIGN.md §11 must carry exactly one "
                                      "A20 row — the lexicon's own flag")
        row = row[0]
        for anchor in (
            f"TOTAL over {n_domain} words",
            # ONE anchor, SIX derived numbers: the six registries in the
            # order the row lists them, so a registry that grows and a row
            # that does not are the same failure.
            f"(`spine.event_literals` {n_events} · "
            f"`notices.state` {sizes['notice_state']} · "
            f"`notices.urgency` {sizes['urgency']} · "
            f"`delivery_projections.state` {sizes['delivery']} · "
            f"`.channel` {sizes['channel']} · "
            f"`restore_reach_tasks.reason` {sizes['reason']}, "
            f"**{n_all} in all**)",
            f"it is {n_events} event literals and {n_all} words in all",
            f"{n_unmapped} still wait",
        ):
            # `assertIn` would print the ENTIRE 2.5 KB row as the haystack and
            # bury the sentence that matters — the same defect the C5-7 door
            # caught in `test_console_design.py`. Searched here, asserted on
            # the boolean.
            self.assertTrue(
                anchor in row,
                "§11-A20's count has fallen behind the schema — the register "
                "is telling him a number that was true last month. Derived "
                f"now: {n_domain} in the map, {n_events} event literals, "
                f"{n_all} words across the six registries, {n_unmapped} "
                f"still unmapped. Missing anchor: {anchor!r}")

    def test_every_RATIFIED_sentence_is_recorded_in_the_register(self):
        """**WHAT MAKES THE NEW CITE SHAPE CHECKABLE.**

        A drawn cite is checked against the candidate's own HTML. A ratified
        cite has no HTML — the authority is a sitting — so it is checked
        against the surface where he rules: §11's `A35-RAT` row must name
        EXACTLY the words that sitting settled. That is the 18 sentences the
        map now cites to it PLUS the 2 it ruled raw, which is the whole result
        of the sitting and nothing else. Without this, `A35-RAT 2026-08-14` is
        a string any hand can type above any sentence it wants to keep.
        """
        _, blocks = parse_lexicon()
        cited = {k for k, b in blocks.items() if _RAT_CITE.search(b)}
        row = [ln for ln in DESIGN_MD.read_text().splitlines()
               if ln.startswith("| **A35-RAT**")]
        self.assertEqual(1, len(row), "DESIGN.md §11 must carry exactly one "
                                      "A35-RAT row — the record of what the "
                                      "ratification sitting settled")
        self.assertIn(RATIFIED, row[0],
                      "the A35-RAT row does not name the cite the map's "
                      "sentences carry, so nothing ties them to a sitting")
        listed = set(re.findall(r"`([a-z_]+:[a-z_.]+)`", row[0]))
        self.assertEqual(
            sorted(cited | set(RULED_RAW)), sorted(listed),
            "THE MAP AND HIS REGISTER DISAGREE ABOUT WHAT HE RATIFIED. Either "
            "a sentence carries his cite and the register never recorded that "
            "ruling — a build granting itself his authority one word at a "
            "time — or the register claims a ruling the map does not carry: "
            f"{sorted(set(listed) ^ (cited | set(RULED_RAW)))}")


def _without_key_and_chan(line: str) -> str:
    """`line` with its React `key={…}` attribute and its `chan(d.channel)`
    calls CUT OUT — brace- and paren-balanced, because both hold a template
    (`key={`${d.channel}-${d.state}`}`) and a naive `[^}]*` stops at the wrong
    brace. What is left is the part of the line a PERSON reads."""
    out, i, n = [], 0, len(line)
    while i < n:
        for opener, close in (("key={", "}"), ("chan(", ")")):
            if line.startswith(opener, i):
                j, depth = i + len(opener), 1
                pair = {"{": ("{", "}"), "(": ("(", ")")}[opener[-1]]
                while j < n and depth:
                    depth += {pair[0]: 1, pair[1]: -1}.get(line[j], 0)
                    j += 1
                i = j
                break
        else:
            out.append(line[i])
            i += 1
    return "".join(out)


class TheMapIsTheOnlyHome(unittest.TestCase):
    """R8's other half: no second home for a wire word's human sentence.

    **THIS IS THE GUARD THE ORPHAN NEEDED AND DID NOT HAVE.** R8 swept every
    surface's inline prose into the map and one sentence survived the sweep —
    the fate row's fallback tail (`"… · did not reach the channel"`), an
    unratified, unmarked sentence living OUTSIDE the map, on a surface,
    because a FALLBACK is not a map entry and nothing here read the call
    sites. `A35-RAT 2026-08-14` ratified the word it was standing in for
    (`delivery:failed`) and the tail was deleted; this refuses the next one
    structurally rather than by review.
    """

    #: The surfaces, not their tests: a test may legitimately spell a sentence
    #: out to assert on it.
    #:
    #: **"FOUR SURFACES" WAS PROSE, NOT A MEASUREMENT — CORRECTED 2026-08-21
    #: (the re-door's c9f0232 F7).** This glob takes whatever is in the
    #: directory, which on `4d41ebc` is SIX files — `CaseRoom`,
    #: `ConsoleShell`, `Entry`, `Escalations`, `Ledger`, `Quarantine` — of
    #: which THREE carry a `??` at all. Nothing here needs a count (the site
    #: pin below carries it), so the number is stated once, dated, and the
    #: guard keeps deriving rather than trusting it.
    SURFACES = sorted(p for p in (REPO / "web" / "src" / "console").glob("*.tsx")
                      if not p.name.endswith(".test.tsx"))

    #: EVERY `??` on these surfaces is a lexicon fallback — MEASURED, all
    #: EIGHT of them: the kicker's two, the channel helper, the confession
    #: line, the last inch's `why`, the case-room's second notice_state, and
    #: the two that fall back off a hoisted `said` (the fate row and the
    #: ledger headline). The orphan lived on one of the hoisted pair, which is
    #: exactly why this scan is unqualified rather than anchored on
    #: `sentence(`: a guard that only reads the direct form would have watched
    #: the orphan's slot and never seen it.
    FALLBACK = re.compile(r"\?\?")

    #: **THE ONE SHAPE A FALLBACK MAY TAKE: a bare read of the wire's own
    #: field.** `x ?? n.state` renders the machine's word raw, which is what
    #: `null` MEANS. Anything else on the right of `??` is a call site
    #: composing — a concatenation, a template, a parenthesised expression, a
    #: ternary — and every one of those can carry prose that never reaches the
    #: map, never gets a cite and never reaches his sheet.
    _BARE_READ = re.compile(
        r"\s*[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*\s*(?=[)\]},;]|$)")

    #: **THE SITES, PINNED BY NAME (the re-door's c9f0232 F3, 2026-08-21).**
    #: The floor was `>= 7` over EIGHT live sites, so a surface could lose a
    #: lexicon read entirely and still pass — the one failure this scan's
    #: vacuity guard existed to catch. `(surface, the field it falls back to)`
    #: rather than a line number, so his drawings may move without reddening
    #: the gate while a READ disappearing cannot. Measured on main at
    #: `4d41ebc`. Adding a row here is the second half of adding a fallback.
    FALLBACK_SITES = sorted([
        ("CaseRoom.tsx", "n.state"),            # the kicker
        ("CaseRoom.tsx", "n.urgency"),          # the kicker's urgency half
        ("CaseRoom.tsx", "channel"),            # chan(), the one home
        ("CaseRoom.tsx", "d.state"),            # the fate row's hoisted `said`
        ("CaseRoom.tsx", "c.corrected_literal"),  # the confession line
        ("CaseRoom.tsx", "n.state"),            # the notice list's own kicker
        ("Escalations.tsx", "e.reason"),        # the last inch's `why`
        ("Ledger.tsx", "literal"),              # the ledger headline
    ])

    def test_no_surface_composes_prose_where_the_map_answers_null(self):
        """**RE-GRADED, NEVER LOOSENED (E19.7) — the re-door's c9f0232 F3.**

        The old expectation was a FIRST-CHARACTER test: the character after
        `??` must not be `'`, `"` or a backtick. Every pair that passed it
        still passes; what it could not see is everything a call site can
        compose without STARTING in a quote —

            said ?? d.state + ' — did not reach the channel'
            said ?? (`${d.state} — did not reach the channel`)
            said ?? d.state ? 'one sentence' : 'another'

        — three shapes, all driven past the old guard on main, each of them
        an unratified sentence living outside the map on a live surface,
        which is the exact orphan this class was written to make impossible.
        The right of `??` must now BE a bare read of the wire's field and
        nothing else.

        And the vacuity floor becomes an EQUALITY: `>= 7` over 8 live sites
        let a surface drop a lexicon read and still pass green.

        **AND THE SCAN READS THE FILE, NOT ITS LINES (the cargo-2 door's
        non-blocking N3, 2026-08-21).** It used to walk `splitlines()` and
        anchor `$` at each line's end, so the composition only had to start
        on the NEXT line to be invisible:

            said ?? d.state
              + ' — did not reach the channel'

        — `d.state` sits at a line end, the old `$` was satisfied, and the
        prose lived one newline away with the gate green. Prettier writes
        exactly this shape when a JSX expression grows past the print width,
        so it is what a formatter produces rather than what an attacker
        contrives. Reading the whole text makes the whitespace run span
        newlines and makes `$` mean END OF FILE, so the terminator after a
        bare read has to be a real one — `)`, `]`, `}`, `,` or `;`. Line
        numbers are counted from the match offset, so a failure still names
        `file:line`.
        """
        sites = []
        for path in self.SURFACES:
            text = path.read_text()
            for m in self.FALLBACK.finditer(text):
                read = self._BARE_READ.match(text, m.end())
                i = text.count("\n", 0, m.start()) + 1
                self.assertIsNotNone(
                    read,
                    f"{path.name}:{i} falls back to something OTHER than "
                    "the wire's own word. On these surfaces every `??` is "
                    "a lexicon fallback and `null` means render the "
                    "literal raw — a concatenation, template, "
                    "parenthesised expression or ternary composed at the "
                    "call site is a sentence with no entry, no cite and "
                    "no way onto his sheet, which is exactly the orphan "
                    f"row 12 retired: "
                    f"{text[m.start():m.start() + 70].strip()!r}")
                sites.append((path.name, read.group(0).strip()))
        # A scan that matched nothing passes exactly like one that scanned —
        # and a scan that matched SEVEN of eight passes a floor of seven.
        self.assertEqual(
            sorted(sites), self.FALLBACK_SITES,
            "the console's lexicon fallbacks are not the pinned set. A site "
            "that VANISHED is a surface that stopped asking the map and now "
            "renders whatever it likes; a site that APPEARED is a new slot "
            "owed a row above, so a reviewer sees the console's reach into "
            f"his words grow: found {sorted(sites)}")

    def test_no_surface_renders_a_CHANNEL_without_asking_the_map(self):
        """**A CALL SITE THAT NEVER ASKS HAS NO `??` TO FIND.**

        The scan above reads FALLBACKS, so it sees a slot that asks the map
        and then composes prose when the answer is `null`. It is structurally
        blind to the other half — a slot that renders the wire's word and
        never asks at all. That slot has no `??`, no string literal and no
        `sentence(`; it is simply `${d.channel}`, and the surface then spells
        `138 on sms` in the human voice one row above a fate rendering `SMS`.
        Two words for one wire term, ten pixels apart, with every witness in
        this file green — the 2026-08-21 re-door's R8-5.

        `CaseRoom.tsx`'s `chan()` helper exists precisely so the ladder and
        the fates cannot drift, and its own docstring says so. This is what
        holds its call sites to it: the delivery row's channel may reach the
        source only through `chan(` — or inside a React `key=`, which is
        identity for the reconciler and never a word a person reads.

        **THE TWO EXEMPTIONS ARE CUT OUT OF THE LINE, NOT APPLIED TO IT
        (2026-08-21, the lexicon cure's residual (b)).** They used to be
        LINE-SCOPED — `"chan(" in line or "key=" in line` — so one line
        carrying both a lawful key and a raw read passed on the key's
        account: `key={...}>{`sent on ${d.channel}`}` is a single line with
        `key=` in it and a raw channel rendered in a human slot beside it,
        which is the very defect this guard was written for, wearing the
        guard's own exemption. Now the `key={…}` attribute (brace-balanced,
        because its value is a template holding `${d.channel}`) and the
        `chan(d.channel)` call are REMOVED from the line, and what remains
        may not mention the field at all.

        **THE CEILING, NAMED.** This is `d.channel` and not every wire field,
        because the sibling field is `d.state` and the drawings RULE it raw in
        two slots: `.prov`'s tier line is the mono machine voice he fills with
        machine words himself (L378), and the fate row's `said ?? d.state`
        falls back to the term by design. A blanket rule would go red on his
        own drawing. The channel is the field with a lexicon axis that renders
        in a HUMAN-voice slot on both rows, so it is the field held here; a
        second such field arrives with its own row.
        """
        seen = 0
        for path in self.SURFACES:
            for i, line in enumerate(path.read_text().splitlines(), 1):
                if "d.channel" not in line:
                    continue
                seen += 1
                self.assertNotIn(
                    "d.channel", _without_key_and_chan(line),
                    f"{path.name}:{i} renders the delivery row's CHANNEL "
                    "without asking the lexicon. `chan()` is the one home for "
                    "that word (his `SMS`, `email`, `voice` — L300/L393/L467), "
                    "and a slot that reads the wire directly spells a channel "
                    "one way here and his way in the next row, with no `??` "
                    f"anywhere for the scan above to find: {line.strip()[:70]!r}")
        # Same law as the scan above: a loop that matched nothing passes
        # exactly like one that matched. Four sites — the ladder rung and the
        # fate row, each beside its own React key.
        self.assertGreaterEqual(seen, 4, f"the channel scan found {seen} "
                                "`d.channel` sites — the delivery panel writes "
                                "4, so a rung or a fate has lost its channel "
                                "read entirely")


def _code_of(text: str) -> str:
    """`text` with every comment and every string or template CHARACTER
    blanked to a space — newlines kept, so an offset still names its line —
    and the code inside a template's `${…}` kept as code. Two quoted words
    stay visible because they are the rule's own: `'string'` (so `===
    'string'` is read, not assumed) and `'detail'` (so `body['detail']`
    cannot hide a read behind a quote).

    ponytail: a hand lexer, not a TypeScript parser. A `'` or `"` with no
    partner before its line ends is taken for JSX text (`can't`) and passed
    over; JSX text whose apostrophe DOES pair with a later quote on its line,
    a `//` in JSX text, or a regex literal holding a quote or `//` could
    blank code to that line's end. None is on the tree at `bd48f85c`
    (measured); the upgrade is TypeScript's own scanner, in the vitest suite.
    """
    out, n = list(text), len(text)

    def blank(a: int, b: int) -> None:
        for k in range(a, b):
            if out[k] != "\n":
                out[k] = " "

    def template(i: int) -> int:  # i: just past the opening backtick
        start = i
        while i < n:
            if text[i] == "\\":
                i += 2
            elif text[i] == "`":
                blank(start, i)
                return i + 1
            elif text.startswith("${", i):
                blank(start, i)
                i = start = code(i + 2, hole=True)
            else:
                i += 1
        blank(start, n)
        return n

    def code(i: int, hole: bool = False) -> int:
        depth = 0
        while i < n:
            c = text[i]
            if text.startswith("//", i):
                j = text.find("\n", i)
                j = n if j < 0 else j
                blank(i, j)
                i = j
            elif text.startswith("/*", i):
                j = text.find("*/", i + 2)
                j = n if j < 0 else j + 2
                blank(i, j)
                i = j
            elif c in "'\"":
                j = i + 1
                while j < n and text[j] not in (c, "\n"):
                    j += 2 if text[j] == "\\" else 1
                if j < n and text[j] == c:
                    if text[i + 1:j] not in ("string", "detail", "object",
                                             "message"):
                        blank(i + 1, j)
                    i = j + 1
                else:
                    i += 1  # no partner on its line: JSX text, not a string
            elif c == "`":
                i = template(i + 1)
            elif hole and c == "{":
                depth += 1
                i += 1
            elif hole and c == "}":
                if depth == 0:
                    return i + 1
                depth -= 1
                i += 1
            else:
                i += 1
        return n

    code(0)
    return "".join(out)


#: W-1's rule exactly as its fourteen throw sites spell it (the first is
#: `Dispatch.tsx:223-224`): the typeof line, then — nothing between them but
#: whitespace and comments — the throw it guards, falling back to a template.
_GUARDED_THROW = re.compile(
    r"const\s+detail\s*=\s*typeof\s+(\w+)\?\.detail\s*===\s*'string'\s*"
    r"\?\s*\1\.detail\s*:\s*null\s*"
    r"throw\s+new\s+Error\(\s*detail\s*\|\|\s*(`[^`]*`)\s*\)")
#: The sign-in's 410 (`ConsoleShell.tsx`), guarded before W-1: the same
#: typeof test, its fallback a fixed sentence instead of `null`.
_GUARDED_TERNARY = re.compile(
    r"typeof\s+(\w+)\.detail\s*===\s*'string'\s*\?\s*\1\.detail\s*:\s*"
    r"('[^'\n]*')")
#: Structured dict-or-string `detail` rule (issue #652 Appeals: 403 NotThisSeat,
#: 409 already_yours, 503 CardBusy return `{code, message}` while 404/409/422
#: return strings and validation 422 returns a list): string `detail`, OR a
#: non-null non-array object whose `.message` is a string, else `null`, directly
#: above `throw new Error(detail || \`...\`)`.
_GUARDED_DICT_OR_STR_THROW = re.compile(
    r"const\s+detail\s*=\s*typeof\s+(\w+)\?\.detail\s*===\s*'string'\s*"
    r"\?\s*\1\.detail\s*:\s*"
    r"\1\?\.detail\s*!==\s*null\s*&&\s*"
    r"typeof\s+\1\?\.detail\s*===\s*'object'\s*&&\s*"
    r"!Array\.isArray\(\s*\1\.detail\s*\)\s*&&\s*"
    r"typeof\s+\(\s*\1\.detail\s+as\s+\{\s*message\?:\s*unknown\s*\}\s*\)"
    r"\.message\s*===\s*'string'\s*"
    r"\?\s*\(\s*\1\.detail\s+as\s+\{\s*message:\s*string\s*\}\s*\)\.message\s*"
    r":\s*null\s*"
    r"throw\s+new\s+Error\(\s*detail\s*\|\|\s*(`[^`]*`)\s*\)")
#: The one type that may name the field: `unknown`, which forces the typeof.
_UNKNOWN_TYPE = re.compile(r"\{\s*detail\?:\s*unknown\s*\}")
_DETAIL = re.compile(r"\bdetail\b")


def _raw_detail_reads(text: str) -> tuple[list[int], list[str]]:
    """`(lines, sites)` for one source: every line whose CODE touches
    `detail` outside the shapes above (default deny — a helper, a
    destructure, `body['detail']` all land here), and the fallback of every
    guarded reader, read from the source at the matched span."""
    code = _code_of(text)
    covered, sites = set(), []
    for shape in (_GUARDED_THROW, _GUARDED_TERNARY,
                  _GUARDED_DICT_OR_STR_THROW):
        for m in shape.finditer(code):
            covered.update(range(*m.span()))
            sites.append(text[m.start(2) + 1:m.end(2) - 1])
    for m in _UNKNOWN_TYPE.finditer(code):
        covered.update(range(*m.span()))
    lines = sorted({code.count("\n", 0, m.start()) + 1
                    for m in _DETAIL.finditer(code)
                    if m.start() not in covered})
    return lines, sites


class NoReaderRendersARawDetail(unittest.TestCase):
    """**DOOR 4480 A3 — A CLASS GUARD FOR THE NEXT REFUSAL READER.**

    W-1 (`c8a1c90e`) gave twelve readers the rule the two `post()` helpers
    already kept — `const detail = typeof body?.detail === 'string' ?
    body.detail : null`, then `throw new Error(detail || <fallback>)` — so a
    validation 422's LIST earns the fallback instead of `[object Object]`.
    Its 24 vitest witnesses hold those twelve sites; a THIRTEENTH written
    `body?.detail ||` passed every one of them. This scan is default deny:
    every `detail` the web code touches must sit inside the rule, the
    sign-in's guarded ternary or an `unknown` type, and the guarded readers
    are pinned by equality beside the `??` pin's own sites.

    It reads CODE, not comments or strings (`_code_of`), over every
    non-test `.ts`/`.tsx` under `web/src` — the console and the member
    surface both, so a helper in another file is read too.
    """

    WEB_SRC = REPO / "web" / "src"
    SOURCES = sorted(p for p in WEB_SRC.rglob("*")
                     if p.suffix in (".ts", ".tsx") and not p.name.endswith(
                         (".test.ts", ".test.tsx", ".spec.ts", ".spec.tsx")))

    #: `(file, fallback)` for every guarded reader, measured at `bd48f85c`.
    #: Adding a row here is the second half of adding a reader.
    READER_SITES = sorted([
        ("console/Appeals.tsx", "${fallback} (${r.status})"),
        ("console/CardNoticeActions.tsx", "${fallback} (${r.status})"),
        ("console/CardWorkActions.tsx", "${fallback} (${r.status})"),
        ("console/CaseRoom.tsx", "the approval was refused (${r.status})"),
        ("console/CaseRoom.tsx", "the refusal was refused (${r.status})"),
        ("console/CaseRoom.tsx", "the read failed (${r.status})"),
        ("console/ConsoleHealth.tsx", "${fallback} (${r.status})"),
        ("console/ConsoleShell.tsx", ""),
        ("console/ConsoleShell.tsx",
         "This campus signs in through its identity provider."),
        ("console/ConsoleShell.tsx", "the switch was refused (${r.status})"),
        ("console/Dispatch.tsx", "${fallback} (${r.status})"),
        ("console/Dispatch.tsx", "the read failed (${r.status})"),
        ("console/EmergencyHandoff.tsx", "${fallback} (${r.status})"),
        ("console/Escalations.tsx", "the close was refused (${r.status})"),
        ("console/Escalations.tsx", "the read failed (${r.status})"),
        ("console/Holds.tsx", "${fallback} (${r.status})"),
        ("console/Holds.tsx", "the read failed (${r.status})"),
        ("console/Ledger.tsx", "the read failed (${r.status})"),
        ("console/OnCallRoster.tsx", "${fallback} (${r.status})"),
        ("console/Quarantine.tsx",
         "the re-admission was refused (${r.status})"),
        ("console/Quarantine.tsx", "the read failed (${r.status})"),
        ("console/SeriousEvent.tsx", "${fallback} (${r.status})"),
        ("console/StaleTasks.tsx", "${fallback} (${r.status})"),
        ("console/Storm.tsx", "the read failed (${r.status})"),
    ])

    def test_the_scan_reads_code_not_comments_or_strings(self):
        """The witness of the scan's own failure mode: a comment or string
        QUOTING a reader is no reader, a commented-out rule licenses nothing,
        and code inside a template's `${…}` is code."""
        rule = ("const detail = typeof body?.detail === 'string' ? "
                "body.detail : null\n"
                "throw new Error(detail || `the read failed (${r.status})`)\n")
        self.assertEqual(_raw_detail_reads(rule),
                         ([], ["the read failed (${r.status})"]))
        self.assertEqual(_raw_detail_reads(
            "// was `body?.detail ||`\n/* parsed.detail || */\n"
            "const s = 'body?.detail || x'\n"), ([], []))
        self.assertEqual(_raw_detail_reads("// " + rule)[0], [2])
        self.assertEqual(_raw_detail_reads(
            rule.replace("'string'", "'object'"))[0], [1, 2])
        self.assertEqual(_raw_detail_reads(
            "throw new Error(`${body.detail}`)\n")[0], [1])
        self.assertEqual(_raw_detail_reads(
            "throw new Error(body['detail'] || 'x')\n")[0], [1])
        # Guarded dict-or-string rule (e.g. Appeals 403 NotThisSeat / 503 CardBusy)
        dict_rule = (
            "const detail = typeof parsed?.detail === 'string'\n"
            "  ? parsed.detail\n"
            "  : parsed?.detail !== null\n"
            "    && typeof parsed?.detail === 'object'\n"
            "    && !Array.isArray(parsed.detail)\n"
            "    && typeof (parsed.detail as { message?: unknown }).message === 'string'\n"
            "    ? (parsed.detail as { message: string }).message\n"
            "    : null\n"
            "throw new Error(detail || `${fallback} (${r.status})`)\n"
        )
        self.assertEqual(_raw_detail_reads(dict_rule),
                         ([], ["${fallback} (${r.status})"]))
        self.assertTrue(_raw_detail_reads(
            dict_rule.replace("    && !Array.isArray(parsed.detail)\n", ""))[0])
        self.assertTrue(_raw_detail_reads(
            dict_rule.replace("parsed?.detail !== null\n    && ", ""))[0])
        self.assertTrue(_raw_detail_reads(
            dict_rule.replace("(parsed.detail as { message: string }).message",
                              "parsed.detail"))[0])
        self.assertTrue(_raw_detail_reads(
            dict_rule.replace(
                "    && typeof (parsed.detail as { message?: unknown }).message === 'string'\n",
                ""))[0])
        self.assertTrue(_raw_detail_reads(
            dict_rule.replace("message === 'string'", "message === 'object'"))[0])
        self.assertTrue(_raw_detail_reads(
            dict_rule.replace("typeof parsed?.detail === 'object'",
                              "typeof parsed.detail === 'object'"))[0])

    def test_every_detail_a_page_can_render_passed_the_typeof_rule(self):
        console = [p for p in self.SOURCES
                   if p.parent.name == "console" and p.suffix == ".tsx"]
        self.assertTrue(console, "no `web/src/console/*.tsx` found — a scan "
                        "over nothing passes exactly like one that scanned")
        bad, sites = [], []
        for path in self.SOURCES:
            text = path.read_text()
            name = path.relative_to(self.WEB_SRC).as_posix()
            lines, found = _raw_detail_reads(text)
            bad += [f"{name}:{i}: {text.splitlines()[i - 1].strip()[:70]}"
                    for i in lines]
            sites += [(name, s) for s in found]
        self.assertEqual([], bad, "a reader touches `detail` without W-1's "
                         "typeof rule — a validation 422's LIST would render "
                         "as \"[object Object]\" (door 4480 A3). Read it "
                         "through `typeof body?.detail === 'string' ? "
                         "body.detail : null` directly above its throw")
        self.assertEqual(sorted(sites), self.READER_SITES,
                         "the guarded readers are not the pinned set: one "
                         "VANISHED (a file moved, renamed or skipped) or one "
                         "APPEARED and is owed a row")


if __name__ == "__main__":
    unittest.main()
