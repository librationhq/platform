# A43 — THE TWO PANELS' SENTENCES ARE HIS, AND THE GUARD SAYS SO IN FOUR
# TEETH.
#
# **FOUNDER RULING `A43-RAT 2026-08-15`** (the sheet `A43_PANEL_SENTENCES.md`,
# under P-6's *"ONE SHEET, BOTH PANELS"*): 23 rows ruled in three rounds,
# nothing struck. Rows 1–4 were ruled AS CLASSES over all five ceremonies —
# the sign panel, the last inch's resolve act, the refusal, the re-admission
# and the freeze switch — so this file reaches four surfaces, not two.
#
# **WHY A NEW SIBLING AND NOT A WIDENING OF `test_console_lexicon.py`.**
# That guard's power is a DERIVED domain: it reads the migrations, computes
# every `<axis>:<literal>` the six registries admit, and holds the map's keys
# exactly equal to it. **Panel chrome has no registry.** There is nothing to
# derive a domain from, and a chrome sentence put into `lexicon.ts` would go
# red immediately on that guard's own `extra` assertion — *"THE MAP CARRIES A
# WORD NO REGISTRY ADMITS"*. So the map is not the home. What DOES transplant
# is the half that matters: the **cite discipline**, `_CITE` and the two
# checks behind it — an `L<n>` verified against the locked candidate's actual
# line, a ratification cite verified against §11's own register row.
#
# **THE FOUR TEETH, AND EACH ONE IS A DIFFERENT FAILURE:**
#
#   1. PRESENCE — every ratified sentence is really in its file, and carries
#      its marker there. A sentence silently reworded goes red naming itself.
#   2. CITE SHAPE — every marker carries `L<n>` or `A43-RAT <date>` and
#      NOTHING ELSE, so no hand invents an authority by typing one.
#   3. AUTHORITY — the `L` cites are read against the DRAWN HTML (the words
#      are really on that line); the `A43-RAT` cites are read against
#      DESIGN.md §11-A43 (the sitting really settled that sentence). A cite
#      nobody can check is decoration whichever authority it names.
#   4. TOTALITY, HONESTLY BOUNDED — a JSX-text scan over the two panels ONLY,
#      failing on any human-readable string that is not part of a ratified
#      sentence, with a count control so a regex gone deaf reds instead of
#      passing over nothing.
#
# **TOOTH 4 IS THE WHOLE POINT AND ITS CEILING IS DECLARED RATHER THAN
# CLAIMED CLOSED.** Teeth 1–3 make a list that is CORRECT; only tooth 4 makes
# it COMPLETE — without it the next build-authored sentence lands on these
# panels and nothing notices, which is exactly how the fate row's orphan tail
# survived R8's whole sweep and sat on a live surface, unmarked and
# uncitable, until A35 row 12 retired it.
#
# **THE RESIDUAL, NAMED (what the scan CANNOT see):**
#
#   * a sentence assembled from a VARIABLE, or concatenated across a BRANCH
#     into a name this file never reads;
#   * prose in an attribute other than `aria-label` (a `title`, a
#     `placeholder`, an `alt`) — none exist on these two panels today, and
#     one added tomorrow is invisible here;
#   * anything on the THREE ceremonies F2 docketed as A43's second half. The
#     bound is deliberate and it is his own line: a guard that demanded cites
#     for sentences nobody has ruled on would be a red gate against his own
#     queue. `CaseRoom.tsx` is therefore scanned at `RefusePanel` ONLY.
#
# The residual is the reason tooth 4 is *bounded totality* and not
# *totality*. Named, not claimed closed.
#
# No container, no network, stdlib only — it costs its shard nothing and
# rides `evals/statespec_shards.py`'s auto-discovery (`GLOB = "test*.py"`)
# with zero edits to `evals/`, exactly as `test_console_lexicon.py` does.
import pathlib
import re
import unittest

REPO = pathlib.Path(__file__).resolve().parents[3]
CONSOLE = REPO / "web" / "src" / "console"
DESIGN_MD = REPO / "design" / "console" / "DESIGN.md"
CANDIDATE = (REPO / "design" / "console" / "variants"
             / "LOCK-CANDIDATE-the-quiet-cockpit.html")

CASEROOM = "CaseRoom.tsx"
QUARANTINE = "Quarantine.tsx"
ESCALATIONS = "Escalations.tsx"
SHELL = "ConsoleShell.tsx"

#: His cite for this sitting. Matched as a SHAPE below rather than pinned to
#: one date, for the same reason `L\d{2,3}` is not pinned to one line: a
#: second ratification is lawful, an uncited sentence never is.
RATIFIED = "A43-RAT 2026-08-15"

#: **THE RATIFIED TABLE.** `key -> (file, fragments, drawn)`.
#:
#: `fragments` are the sentence AS THE SOURCE WRITES IT, whitespace-normalised
#: — several are more than one fragment because JSX splits a sentence across
#: an element boundary (`<b>…</b>{' '} The hold is the weight.`) or across two
#: expression containers (`{' · destroyed '}` … `{' ago'}`). Splitting them
#: here rather than asserting on a prettified reconstruction is what makes
#: tooth 1 a check on the FILE and not on this file's idea of it.
#:
#: `drawn` is the fragment an `L` cite must really carry, and it is not always
#: the whole sentence: row 4's lead clause is his and its tail is the build's,
#: row 7's tail is his and its head is the build's.
TABLE: dict[str, tuple[str, tuple[str, ...], str | None]] = {
    # ── ROW 1 · the accountability line, ruled as a class ──────────────
    # His two DRAWN forms stand untouched; the three acts he did not draw
    # unify on `<past-participle> by {name}`.
    "act:sign.small": (
        CASEROOM, ("signs {seat.display_name} · reason required · sealed",),
        "signs R. Okafor · reason required · sealed"),
    "act:freeze.small": (
        SHELL, ("signs {seat.display_name} · reason required · recorded as an "
                "episode",), None),
    "act:close.small": (
        ESCALATIONS,
        ("closed by {seat.display_name} · reason required · sealed",), None),
    "act:refuse.small": (
        CASEROOM,
        ("refused by {seat.display_name} · reason required · sealed",), None),
    "act:readmit.small": (
        QUARANTINE,
        ("re-admitted by {seat.display_name} · reason required · sealed",),
        None),
    # ── ROW 2 · the reason well's question ────────────────────────────
    "ask:sign": (CASEROOM, ("Why this notice, in your words",), None),
    "ask:close": (ESCALATIONS, ("How you reached them, in your words",), None),
    "ask:refuse": (CASEROOM, ("Why you are refusing, in your words",), None),
    "ask:readmit": (
        QUARANTINE,
        ("Why this should not have been destroyed, in your words",), None),
    "ask:freeze": (
        SHELL, ("{throwing ? 'Why this campus stops, in your words' "
                ": 'Why it is safe to send again, in your words'}",), None),
    # ── ROW 3 · the hold label ────────────────────────────────────────
    "hold:sign": (CASEROOM, ("Hold to sign",), "Hold to sign"),
    "hold:close": (ESCALATIONS, ("Hold to close the last inch",), None),
    "hold:refuse": (CASEROOM, ("Hold to refuse",), None),
    "hold:readmit": (QUARANTINE, ("Hold to put it back",), None),
    "hold:freeze": (
        SHELL, ("{throwing ? 'Hold to stop every send' "
                ": 'Hold to let sends resume'}",), None),
    # ── ROW 4 · no seat, no act — his lead clause, the build's tail ───
    "noseat:sign": (
        CASEROOM, ("Asking is free; acting signs your name. Sign in to "
                   "approve this notice.",),
        "asking is free; acting signs your name"),
    "noseat:close": (
        ESCALATIONS, ("Asking is free; acting signs your name. Sign in to "
                      "close this last inch.",),
        "asking is free; acting signs your name"),
    "noseat:refuse": (
        CASEROOM, ("Asking is free; acting signs your name. Sign in to "
                   "refuse this notice.",),
        "asking is free; acting signs your name"),
    "noseat:readmit": (
        QUARANTINE, ("Asking is free; acting signs your name. Sign in to put "
                     "this back.",),
        "asking is free; acting signs your name"),
    "noseat:freeze": (
        SHELL, ("Asking is free; acting signs your name. Sign in to move this "
                "switch.",),
        "asking is free; acting signs your name"),
    # ── ROWS 5–9 · THE REFUSAL PANEL ──────────────────────────────────
    "refuse:title": (CASEROOM, ("Refuse this notice",), None),
    # ROUND 2's CUT: `Nobody is reached, and` left this row; the terms row
    # carries PERMANENCE and the weight-note keeps the consequence.
    "refuse:terms": (
        CASEROOM, ("A refusal ends this notice. It can never be signed or "
                   "sent afterwards.",), None),
    "refuse:wnote": (
        CASEROOM, ("<b>Nobody is reached, and this notice ends here.</b>{' '} "
                   "The hold is the weight.",),
        "The hold is the weight."),
    "refuse:wmeta": (
        CASEROOM, ("your reason is sealed on the record under your name — "
                   "nothing carries it to the drafter",), None),
    "refuse:fallback": (
        CASEROOM, ("the refusal was refused (${r.status})",), None),
    # ── ROWS 10–13 · THE QUARANTINE CARD'S ACT ────────────────────────
    "readmit:wnote": (
        QUARANTINE, ("<b>It goes back through the real intake door.</b>{' '} "
                     "The hold is the weight.",),
        "The hold is the weight."),
    "readmit:wmeta": (
        QUARANTINE, ("the cap and the lexicon decide again — it does not jump "
                     "the queue",), None),
    "readmit:fallback": (
        QUARANTINE, ("the re-admission was refused (${r.status})",), None),
    "readmit:noreport": (
        QUARANTINE, ("Not a queued report — this is a staged event the record "
                     "could not fold, so there is nothing here to put back "
                     "through intake.",), None),
    # ── ROWS 14–23 · THE QUARANTINE CARD'S READ ───────────────────────
    "quarantine:aria": (
        QUARANTINE,
        ('aria-label="Destroyed — what the machine could not process"',), None),
    "quarantine:count": (
        QUARANTINE, ("{`${data.quarantined.length} destroyed · never became a "
                     "report`}",), None),
    "quarantine:kick": (
        QUARANTINE,
        ("{loud ? 'emergency lane · destroyed' : 'destroyed'}",), None),
    "quarantine:nochannel": (
        QUARANTINE, ("the payload names no channel",), None),
    "quarantine:age": (QUARANTINE, ("{' · destroyed '}", "{' ago'}"), None),
    "quarantine:calm": (
        QUARANTINE,
        ("The machine has destroyed nothing that is still unreconciled.",),
        None),
    "quarantine:unreadable": (
        QUARANTINE, ("<b>what the machine destroyed could not be read from "
                     "this seat</b> {` — ${refused}`}",), None),
    "quarantine:401": (
        QUARANTINE, ("'no operator is signed in — what a campus ' + "
                     "'destroyed answers only to a witnessed seat'",), None),
    "quarantine:readfail": (
        QUARANTINE, ("the read failed (${r.status})",), None),
    "quarantine:norecord": (
        QUARANTINE, ("the read answered with no record",), None),
    "quarantine:overflowed": (
        QUARANTINE, ("<b>it went back into the queue, not onto the desk</b> "
                     "{' — the window was full, so it waits its turn in the "
                     "law’s own ' + 'order. It is not lost and it did "
                     "not jump the queue.'}",), None),
}

#: The marker a ratified sentence carries in the surface file, in the place a
#: lexicon entry carries its cite. Bound by KEY and not by POSITION on
#: purpose: a positional parse (the lexicon's, which reads an entry's own
#: block) has nothing to anchor on in JSX, and a key cannot be mistaken for
#: its neighbour. Everything after the key up to the comment terminator is
#: the cite, and item 2 holds it to two shapes and no others.
_MARK = re.compile(r"A43 (?P<key>[a-z][a-z0-9.]*:[a-z0-9.]+)(?P<cites>[^*\n]*)")

#: The two shapes a cite may take, and no others: a line of the locked
#: candidate, or the sitting that ratified the sentence.
_CITE = re.compile(r"L\d{2,3}|A43-RAT \d{4}-\d{2}-\d{2}")
_RAT_CITE = re.compile(r"A43-RAT \d{4}-\d{2}-\d{2}")

#: What may remain of a marker once its cites are struck out: separators and
#: whitespace. Prose here would be a cite nobody checks riding beside one
#: that is checked.
_RESIDUE = re.compile(r"[\s·+,]*")


def flat(text: str) -> str:
    """Whitespace-normalised, so a sentence JSX wrapped across three lines
    reads as the one sentence it renders as."""
    return " ".join(text.split())


def source(name: str) -> str:
    return (CONSOLE / name).read_text()


def markers(name: str) -> dict[str, str]:
    """`key -> the cite text` for every A43 marker in one surface."""
    return {m.group("key"): m.group("cites")
            for m in _MARK.finditer(source(name))}


def every_marker() -> dict[str, str]:
    out: dict[str, str] = {}
    for name in (CASEROOM, QUARANTINE, ESCALATIONS, SHELL):
        out.update(markers(name))
    return out


def a43_row() -> str:
    """DESIGN.md §11's A43 row — where he recorded what the sitting settled."""
    rows = [ln for ln in DESIGN_MD.read_text().splitlines()
            if ln.startswith("| **A43**")]
    assert len(rows) == 1, ("DESIGN.md §11 must carry exactly one A43 row — "
                            f"the record of the sitting; found {len(rows)}")
    return rows[0]


# ── the two panels, and NOTHING ELSE (tooth 4's declared bound) ───────

def refuse_panel() -> str:
    """`CaseRoom.tsx`'s `RefusePanel` alone.

    The rest of that file is F2's docket — ~20 build-authored sentences the
    sitting did not reach — and scanning them would demand cites for
    sentences nobody has ruled on.
    """
    src = source(CASEROOM)
    start = src.index("function RefusePanel(")
    return src[start:src.index("\nexport function ", start)]


_COMMENTS = re.compile(r"\{/\*.*?\*/\}|/\*.*?\*/|//[^\n]*", re.S)
#: A JSX text region: everything between a `>` and the next `<`. Deliberately
#: NOT `[^<>{}]+` — three of the ratified sentences live inside expression
#: containers (a ternary, a template literal), and a scan that skipped braces
#: would be blind to exactly the shapes a new sentence is likeliest to arrive
#: in. **`(?<!=)` is load-bearing and it was MEASURED, not guessed:** without
#: it an arrow function's `=>` opens a "text region" that runs to the next
#: generic, and the scan reports `useState` calls as prose — a guard crying
#: about the machinery is one whose next reader loosens it.
_JSX_TEXT = re.compile(r"(?<!=)>([^<>]+)<", re.S)
#: The literal forms the sheet named, plus the one attribute that carries
#: prose on these panels.
_LITERAL = re.compile(r"""new Error\(\s*(['"`])(.+?)\1"""
                      r"""|setRefused\(\s*(['"`])(.+?)\3"""
                      r"""|aria-label=(")(.+?)\5""", re.S)
#: An expression container with no string in it is machinery, never prose:
#: `{seat.display_name}`, `{n.notice_id}`, `{age(q.quarantined_at)}`.
_MACHINERY = re.compile(r"\{[^{}'\"`]*\}")
#: The two ends of a text region that are not text at all: the CLOSE of the
#: expression before it (`)} …`) and the OPEN of the one after it (`… {queued
#: && (`). Both are quote-free by construction — a `{` that holds a string is
#: a sentence in an expression container, which is precisely what three of
#: the ratified rows are, so the classes exclude quotes and those survive.
_TRAILING_CLOSE = re.compile(r"^[^{}'\"`]*\}")
_LEADING_OPEN = re.compile(r"\{[^{}'\"`]*$")


def rendered(body: str) -> list[str]:
    """The `return ( … )` blocks — the only places JSX renders.

    **THE BOUND IS ON THE SCAN'S DOMAIN AND IT COSTS NOTHING IT WANTED.** A
    `>`…`<` scan over a whole `.tsx` reads TypeScript as prose: `useState<T>`
    and `) => void` between them open a region that swallows the file's
    machinery, and a guard that reds on `const [reason, setReason]` is one
    the next reader loosens rather than obeys. Parens are counted with string
    literals skipped, so a `(` inside a sentence cannot end the block early.
    """
    out, i = [], 0
    while (at := body.find("return (", i)) != -1:
        j, depth, quote = at + len("return ("), 1, ""
        while j < len(body) and depth:
            ch = body[j]
            if quote:
                if ch == "\\":
                    j += 1
                elif ch == quote:
                    quote = ""
            elif ch in "'\"`":
                quote = ch
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            j += 1
        out.append(body[at:j])
        i = j
    return out


def human_strings(text: str) -> list[str]:
    """Every human-readable string a reader could meet in `text`."""
    body = _COMMENTS.sub(" ", text)
    found = [m.group(1) for block in rendered(body)
             for m in _JSX_TEXT.finditer(block)]
    # The literal forms are read over the WHOLE body: `new Error(…)` and
    # `setRefused(…)` live in the async handlers, never inside a render.
    found += [m.group(2) or m.group(4) or m.group(6)
              for m in _LITERAL.finditer(body)]
    out = []
    for raw in found:
        said = _LEADING_OPEN.sub("", _TRAILING_CLOSE.sub("", flat(raw))).strip()
        if not said:
            continue
        # Strip the machinery, then ask whether any WORD is left. `{' '}`
        # survives the strip and answers no; `{loud ? 'emergency lane ·
        # destroyed' : 'destroyed'}` survives it and answers yes.
        if re.search(r"[A-Za-z]{3,}", _MACHINERY.sub("", said)):
            out.append(said)
    return out


class TheRatifiedSentencesAreReallyThere(unittest.TestCase):
    """TOOTH 1 · PRESENCE. A ratified sentence silently reworded goes red."""

    def test_every_ratified_sentence_is_IN_ITS_FILE(self):
        checked = 0
        for key, (name, fragments, _) in TABLE.items():
            body = flat(source(name))
            for fragment in fragments:
                checked += 1
                self.assertIn(
                    flat(fragment), body,
                    f"{key} is a RATIFIED sentence ({RATIFIED}) and "
                    f"{name} does not say it. Either the surface was "
                    "re-worded without going back to him, or this table has "
                    "drifted off the file — and a table that has drifted is "
                    "a guard checking last week's words")
        self.assertGreaterEqual(
            checked, 41, f"the presence check read {checked} fragments — the "
            "table carries 41 across 40 sentences, so it has been thinned")

    def test_every_ratified_sentence_carries_ITS_MARKER_in_that_file(self):
        """The cite lives where the sentence lives, never only in a table
        here: a guard that carried the authority itself would be this build
        vouching for its own prose."""
        for key, (name, _, _) in TABLE.items():
            self.assertIn(
                key, markers(name),
                f"{key} is ratified and {name} carries no `A43 {key}` marker "
                "at the sentence. §5.1 of the sheet: the cite goes in the "
                "SURFACE FILE, in the same place a lexicon entry carries its")

    def test_no_marker_names_a_sentence_THIS_TABLE_NEVER_HEARD_OF(self):
        """The other direction, and it is the one that catches a forged
        authority: a marker is only as good as the row behind it."""
        stray = sorted(set(every_marker()) - set(TABLE))
        self.assertEqual(
            [], stray,
            "a surface carries an A43 cite for a sentence that is in no "
            f"ratified row: {stray}. A cite is not a decoration a hand adds "
            "to keep a sentence — it is a claim that he ruled on it")


class TheCitesHaveAShapeAndNothingElse(unittest.TestCase):
    """TOOTH 2 · CITE SHAPE."""

    def test_every_marker_carries_a_cite_of_ONE_OF_TWO_SHAPES(self):
        for key, cites in sorted(every_marker().items()):
            with self.subTest(key=key):
                self.assertTrue(
                    _CITE.search(cites),
                    f"{key} is marked and cites NOTHING. Every sentence on "
                    "these panels is his — drawn, with its L-number, or "
                    f"ratified, with {RATIFIED!r} — and an uncited sentence "
                    "is this build writing the record's prose")
                left = _CITE.sub("", cites)
                self.assertRegex(
                    left, f"^{_RESIDUE.pattern}$",
                    f"{key}'s cite carries something that is neither an "
                    f"`L<n>` nor an `A43-RAT <date>`: {left.strip()!r}. Two "
                    "shapes and no others — a third is an authority nobody "
                    "can check, typed beside two that can")


class TheAuthoritiesAreREAD(unittest.TestCase):
    """TOOTH 3 · AUTHORITY. A cite nobody checks is decoration whichever
    authority it names — so both shapes are read against their source."""

    def test_every_L_cite_is_REALLY_ON_that_line_of_the_drawing(self):
        lines = CANDIDATE.read_text().splitlines()
        checked = 0
        for key, cites in sorted(every_marker().items()):
            # `.get` and not `[key]`: a marker for a key no row carries is
            # already RED one class up, and a KeyError here would replace
            # that named refusal with a stack trace.
            drawn = TABLE.get(key, (None, (), None))[2]
            for n in (int(x) for x in re.findall(r"L(\d{2,3})", cites)):
                self.assertIsNotNone(
                    drawn, f"{key} cites L{n} and names no drawn fragment — "
                    "the cite claims his hand and points at nothing")
                self.assertLessEqual(
                    n, len(lines),
                    f"{key} cites L{n}, past the end of the candidate")
                self.assertIn(
                    drawn.lower(), lines[n - 1].lower(),
                    f"{key} claims his drawing at L{n} and L{n} does not say "
                    f"{drawn!r}: {lines[n - 1][:90]!r}. The clause is not his")
                checked += 1
        # A loop that checked nothing passes exactly like one that checked.
        # MEASURED: 9 cites over 4 lines — L304 (the drawn accountability
        # line), L500 (`Hold to sign`), L280 (the no-seat lead clause, five
        # ceremonies) and L306 (the weight-note's tail, twice).
        self.assertGreaterEqual(
            checked, 9, f"the drawn-cite verification checked {checked} "
            "(line, fragment) pairs — the harvest is 9")

    def test_every_RATIFIED_cite_is_RECORDED_IN_HIS_REGISTER(self):
        """**WHAT MAKES THE RATIFICATION CITE CHECKABLE.**

        A drawn cite is checked against the candidate's HTML. A ratified cite
        has no HTML — the authority is a sitting — so it is checked against
        the surface where he rules: §11-A43 must name EXACTLY the sentences
        the sitting settled. Without this, `A43-RAT 2026-08-15` is a string
        any hand can type above any sentence it wants to keep.
        """
        row = a43_row()
        self.assertIn(RATIFIED, row,
                      "the A43 row does not name the cite the surfaces carry, "
                      "so nothing ties those sentences to a sitting")
        cited = {k for k, c in every_marker().items() if _RAT_CITE.search(c)}
        listed = set(re.findall(r"`([a-z][a-z0-9.]*:[a-z0-9.]+)`", row))
        self.assertEqual(
            sorted(cited), sorted(listed),
            "THE SURFACES AND HIS REGISTER DISAGREE ABOUT WHAT HE RATIFIED. "
            "Either a sentence carries his cite and the register never "
            "recorded that ruling — a build granting itself his authority one "
            "sentence at a time — or the register claims a ruling no surface "
            f"carries: {sorted(cited ^ listed)}")


class TheTwoPanelsHaveNoOTHERSentences(unittest.TestCase):
    """TOOTH 4 · TOTALITY, HONESTLY BOUNDED.

    Teeth 1–3 make a list that is CORRECT. Only this one makes it COMPLETE.
    Its ceiling is in the module docstring, by name, rather than claimed
    closed — a scan that cannot see a sentence assembled from a variable is
    a scan with a residual, and a residual nobody states is a totality claim
    that is false.
    """

    #: The bound: `Quarantine.tsx` whole, `CaseRoom.tsx`'s `RefusePanel`
    #: alone. Its cost is stated in the docstring; F2 docketed the rest.
    def panels(self) -> list[tuple[str, str]]:
        return [(QUARANTINE, source(QUARANTINE)),
                (f"{CASEROOM}::RefusePanel", refuse_panel())]

    def test_NO_UNRATIFIED_SENTENCE_renders_on_either_panel(self):
        allowed = " ".join(flat(f) for _, frags, _ in TABLE.values()
                           for f in frags)
        found = 0
        for where, body in self.panels():
            for said in human_strings(body):
                found += 1
                self.assertIn(
                    said, allowed,
                    f"{where} renders a human-readable string that is in no "
                    f"ratified row: {said!r}. This is the failure this house "
                    "has already had — the fate row's orphan tail survived "
                    "R8's whole sweep on a live surface, unmarked and "
                    "uncitable. Put it on the next sheet, or cite the row it "
                    "belongs to")
        # A scan that matched nothing passes exactly like one that scanned.
        # MEASURED at this tip, not estimated.
        self.assertGreaterEqual(
            found, 29, f"the JSX-text scan found {found} human-readable "
            "strings across the two panels — it reads 29, so the regex has "
            "gone deaf or a panel has lost its words")

    def test_the_SCAN_would_SEE_a_sentence_nobody_ratified(self):
        """**THE SABOTAGE, STANDING.** A guard whose scan is subtly wrong
        passes on a panel that has grown a sentence, and nothing says so.
        Driven here rather than by hand: a new paragraph in the quarantine
        card's own grammar is seen, and named."""
        planted = source(QUARANTINE).replace(
            '<p className="esccalm">',
            '<p className="esccalm">Everything is fine, we think.</p>'
            '<p className="esccalm">', 1)
        self.assertIn("Everything is fine, we think.", human_strings(planted))


if __name__ == "__main__":
    unittest.main()
