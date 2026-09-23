# D10 v2: conservative authored-source census, not a partial JS interpreter.
# Every runtime literal/JSX fragment is inventoried regardless of where or how
# it is used. Existing authority/cite/surface teeth remain. Exact code/machine
# classifications and current source bytes require two independent reviews.
# Per-entry source instances are derived; no entry can borrow another count.
# Missing toolchains/invalid TSX/missing or ambiguous evidence refuse.
import hashlib
import os
import stat
import unicodedata
import json
import subprocess
import pathlib
import re
import unittest
import copy
import tempfile
from unittest.mock import patch

REPO = pathlib.Path(__file__).resolve().parents[3]
CONSOLE = REPO / "web" / "src" / "console"
DESIGN_MD = REPO / "design" / "console" / "DESIGN.md"
CANDIDATE = (REPO / "design" / "console" / "variants"
             / "LOCK-CANDIDATE-the-quiet-cockpit.html")

CASEROOM = "CaseRoom.tsx"
QUARANTINE = "Quarantine.tsx"
ESCALATIONS = "Escalations.tsx"
SHELL = "ConsoleShell.tsx"

#: **THE EXEMPTIONS — NOT THE SUBJECTS.** ~~Tooth 4 iterated the four
#: constants above.~~ RETIRED 2026-08-30. A tuple of four file names is a
#: DECLARED CENSUS: it can only ever cover the surfaces somebody remembered
#: to type, and `Dispatch.tsx` (born 2026-08-29) and `Holds.tsx` (born
#: 2026-08-30) were outside it from the hour they landed. Driven, one string
#: one run: `Quarantine.tsx` → RED, *"renders a human-readable string that
#: is in no ratified row FOR THAT SURFACE"*; the SAME sentence on
#: `Dispatch.tsx` → `Ran 14 tests · OK`. And a whole NEW surface carrying
#: *"Every appeal on this campus has been answered"* was equally invisible.
#:
#: **THIS IS THE SHELL'S OWN LESSON ONE LEVEL UP.** `SHELL_DOCKET` exists
#: because `ConsoleShell.tsx` was exempt as a WHOLE FILE and build prose
#: appended to it was invisible to tooth 4. The panel TUPLE was that same
#: whole-file exemption for five files at once, with nothing written down.
#:
#: **WHAT THIS CURE DOES AND DOES NOT DO, said plainly.** The subject is now
#: derived from the tree, so a surface that ARRIVES is ruled or docketed and
#: never merely new. It does NOT make tooth 4 read the five below: no A43 or
#: A44 row governs them, and a guard demanding cites for sentences the
#: founder has not sat on would be a red gate against his own queue — the
#: same reason `SHELL_DOCKET` records for the shell. **So an unratified
#: sentence on one of these five still escapes, and that is stated here
#: rather than left for a reader to discover.** What changes is that the
#: hole is now the exact size of the queue, in one place, with dates.
#:
#: **NOT A PER-STRING DOCKET, and the reason is measured.** `SHELL_DOCKET`
#: works because the shell is settled. `Dispatch.tsx` is one day old and
#: `Holds.tsx` landed today; pinning 98 strings across five files under
#: active construction would go red on every lawful edit, and a guard that
#: reds on lawful work "would be weakened by whoever met it next — which is
#: how a guard dies", which is this file's own sentence about vendored code.
#: The day one of these reaches a sentence sitting, it leaves this dict for
#: `TABLE` and the tooth below covers it for real.
UNRULED_SURFACES: dict[str, str] = {
    "Entry.tsx":
        "NOT A SURFACE — the shared evidence-entry COMPONENT §5.6 calls "
        "'the console's most load-bearing'. Its words reach a screen "
        "through the surface that passes them, and A44 row 1 pins exactly "
        "those (`said=` / `tier=` on CaseRoom). Ruling it separately would "
        "rule the same sentence twice, in two places that can disagree",
    "Ledger.tsx":
        "Screen 4, the sealed-record READ (§5.7), landed 2026-08-12. A43 "
        "and A44 sat on the ACT panels; no ratified row governs a word on "
        "this one",
    "Storm.tsx":
        "Screen 2, the queue drawn whole — locked by the founder "
        "2026-08-11 and landed 2026-08-28. The LOCK was on the screen, not "
        "on its sentences; it has never been to a sentence sitting",
    "Dispatch.tsx":
        "the dispatcher lane, ruled in council 2026-08-29 as a LANE ('one "
        "lane, both organs … in the Escalations grammar'). The ruling "
        "placed the organ; it did not rule the words, and the words landed "
        "the same day",
    "Holds.tsx":
        "THE LAST MILE arc 1, ruled in council 2026-08-29 and landed "
        "2026-08-30 — today. No sentence sitting has happened since it "
        "existed",
}


def console_surfaces() -> list[str]:
    """Every operator surface the tree HAS. Derived, so a file added
    tomorrow is in this list the day it exists."""
    return sorted(p.name for p in CONSOLE.glob("*.tsx")
                  if not p.name.endswith((".test.tsx", ".spec.tsx")))


def ruled_surfaces() -> list[str]:
    """The derived subject minus the named exemptions."""
    return [n for n in console_surfaces() if n not in UNRULED_SURFACES]

#: His cites, one per sitting, each answering to its OWN §11 register row.
#: Matched as a SHAPE below rather than pinned to one date, for the same
#: reason `L\d{2,3}` is not pinned to one line: a second ratification is
#: lawful, an uncited sentence never is.
SITTINGS: dict[str, str] = {
    "A43": "A43-RAT 2026-08-15",
    "A44": "A44-RAT 2026-08-16",
}
RATIFIED = " / ".join(SITTINGS.values())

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

    # ══ A44 · THE SIGN PANEL AND THE LAST INCH — `A44-RAT 2026-08-16` ══
    #
    # ── ROW 1 · the withheld entry, and it is on the AUDIENCE ──────────
    # His drawn pair (L383-384) says REPORTER and is drawn for an
    # incident-evidence list this console does not render; this entry sits at
    # the foot of the DELIVERY LADDER, so what it withholds is the people the
    # notice was SENT TO. The noun is right, the register was behind, and
    # DESIGN.md §5.6's component table was brought level in the same act.
    # Both halves live in `<Entry>` PROPS, which is why `_LITERAL` grew its
    # JSX-attribute arm: without it this row would have ratified unguarded.
    "withheld:said": (
        CASEROOM, ('said="Recipient identities are withheld from this seat"',),
        None),
    "withheld:prov": (
        CASEROOM, ('tier="you act on the audience, not the person"',), None),
    # ── ROW 2 · the act card's kicker — ONE HOME ──────────────────────
    # The sitting's one declared behaviour change. The fragment is the ROUTED
    # form: a hand putting the hard-coded state back reds here by name.
    "sign:kicker": (
        CASEROOM, ("{sentence(`notice_state:${n.state}`) ?? n.state} "
                   "{n.urgency ? ` · ${n.urgency}` : ''} "
                   "{n.harm_correction ? ' · harm correction' : ''}", "parts.push('harm correction')"),
        "Awaiting signature"),
    # ── ROWS 3–8 · THE SIGN PANEL'S REMAINDER ─────────────────────────
    "sign:title": (CASEROOM, ("Approve this notice",), None),
    "sign:noassessment": (
        CASEROOM, ("no sealed assessment in this notice’s lineage — the "
                   "consequence cannot be stated, so this notice cannot be "
                   "signed here",), None),
    "sign:terms": (
        CASEROOM, ("{people === 1 ? ' person' : ' people'} in the bound "
                   "audience · {n.expiry ? ` valid until ${clock(n.expiry)}` "
                   ": ' no expiry set yet'}",), None),
    "sign:termsmeta": (
        CASEROOM, ("cap · channel order withheld from this read — not yet on "
                   "the wire",), None),
    # DRAWN L306, BOTH HALVES — the one row on the A44 sheet that needed no
    # ruling at all. It carries `L306` ALONE: a `RAT` cite over a drawn
    # sentence would be the build granting itself an authority it does not
    # need (the sheet's §5.1).
    "sign:wnote": (
        CASEROOM, ("<b>{people} {people === 1 ? 'phone' : 'phones'} will "
                   "ring.</b>{' '} The hold is the weight.",),
        "phones will ring."),
    "sign:wmeta": (
        CASEROOM, ("a to-be-reached count — the audience this signature "
                   "binds, never a delivery",), None),
    "sign:fallback": (
        CASEROOM, ("the approval was refused (${r.status})",), None),
    # ── ROW 9 · the triad's five labels, ruled as ONE CLASS ───────────
    # Per-instance markers under the class's own keys — none of the five was
    # on §11-A43's F2 docket, which under-enumerated by nine (§0.4 of the
    # A44 sheet, recorded in §11-A44).
    "triad:owner": (CASEROOM, ('<span className="k">Owner</span>',), None),
    "triad:approver": (
        CASEROOM, ('<span className="k">Approved by</span>',), None),
    "triad:reason": (CASEROOM, ('<span className="k">Reason</span>',), None),
    "triad:approved": (
        CASEROOM, ('<span className="k">Approved</span>',), None),
    "triad:expiry": (CASEROOM, ('<span className="k">Expiry</span>',), None),
    # ── ROWS 10–11 · what the triad says when it has no human, no clock ─
    "triad:unsigned": (
        CASEROOM, ("not yet — no human has signed this notice",), None),
    "triad:noexpiry": (
        CASEROOM, ("{n.expiry ? clock(n.expiry) : 'none recorded'}",), None),
    # ── ROWS 12–15 · THE DELIVERY-HONESTY PANEL ───────────────────────
    # Row 12 is the second thing this sitting moved: the build had dropped
    # the drawn word that names what the panel is FOR.
    "delivery:kicker": (
        CASEROOM, ('<div className="kicker">Delivery honesty</div>',),
        "Delivery honesty"),
    "delivery:none": (
        CASEROOM, ("Nothing has been dispatched for this notice yet.",), None),
    # `${d.count} on ${chan(d.channel)}` — the join `on` survives the prop
    # arm but not the WORD test (two letters), so this row is held by tooth 1
    # and its marker, never by the scan. Stated, not assumed.
    "delivery:said": (
        CASEROOM, ("said={`${d.count} on ${chan(d.channel)}`}",), None),
    "delivery:confirmed": (
        CASEROOM, ("`${d.state} · a first-party receipt · the one rung that "
                   "is a read`",), None),
    "delivery:presumed": (
        CASEROOM, ("`the wire proves ${d.state}, no more — never a read`",),
        None),
    # The two marks carry no WORD either — DON'T 5's reason travels beside
    # them from the lexicon. Tooth 1 and the marker hold this one too.
    "delivery:fate": (
        CASEROOM, ("<b>{held ? '◦' : '✕'}</b>{' '} "
                   "{`${d.count} ${chan(d.channel)} · `}",), None),
    # ── ROW 16 · the confession linkage, lead + two tails ─────────────
    # `confession:sealed` carries the WHOLE ternary because that is the one
    # JSX text region the scan meets; `confession:unreadable` carries the
    # second tail alone, so a re-wording of either goes red by its own name.
    "confession:lead": (
        CASEROOM, ("<b>corrects {c.correction_event_id}</b>",), None),
    "confession:sealed": (
        CASEROOM, ("{' '} {c.corrected_literal ? `— "
                   "${sentence(`event:${c.corrected_literal}`) ?? "
                   "c.corrected_literal}` + `, sealed "
                   "${clock(c.corrected_at)}. ` + 'The correction reaches "
                   "the same audience through the same ' + 'machinery.' : "
                   "'— the corrected event is not readable from this seat. "
                   "The tie is ' + 'recorded; the body waits on the "
                   "event.'}",),
        "The correction reaches the same audience through the same"),
    "confession:unreadable": (
        CASEROOM, ("'— the corrected event is not readable from this seat. "
                   "The tie is ' + 'recorded; the body waits on the "
                   "event.'",), None),
    # ── ROWS 17–19 · the room's two read states and the card's name ───
    # The FACE of the first two is FLAGGED (A44 F-C) and not ruled: neither
    # slot has a CSS rule of its own, so both render louder than every
    # sibling failure state on this console. The WORDS are his.
    "case:nocase": (
        CASEROOM, ("<b>✕ no case</b> {` — ${refused}`}",), None),
    "case:nonotice": (
        CASEROOM, ("<p>No notice has been drafted on this card yet.</p>",),
        None),
    "case:h3": (CASEROOM, ("<h3>Notice</h3>",), None),
    "case:readfail": (CASEROOM, ("the read failed (${r.status})",), None),
    "case:norecord": (
        CASEROOM, ("the read answered with no record",), None),
    # ── ROWS 20–21 · THE LAST INCH'S ACT — §11-A31's WORDING half ─────
    # Its tail is DRAWN L306, exactly as the refusal's is. The LAYOUT half of
    # A31 (does this act earn its own act card) stays open.
    "close:wnote": (
        ESCALATIONS, ("<b>One person comes off the last inch.</b>{' '} "
                      "The hold is the weight.",),
        "The hold is the weight."),
    "close:wmeta": (
        ESCALATIONS, ("your claim to have reached them — never a delivery "
                      "the wire proved",), None),
    "close:fallback": (
        ESCALATIONS, ("the close was refused (${r.status})",), None),
    # ── ROWS 22–23 · the card's five read states, and its NAME ────────
    # Every one of these has a quarantine twin he ratified at A43; A42 built
    # that card by taking these atoms byte for byte, so the copies carried
    # his authority while the originals did not. This closes that.
    "esc:kick": (
        ESCALATIONS,
        ("{loud ? 'high need · unreached' : 'unreached'}",), None),
    "esc:calm": (
        ESCALATIONS, ("No one is unreached — every notice’s audience has "
                      "been reached, or its last inch is already worked.",),
        None),
    "esc:count": (
        ESCALATIONS, ("{`${data.escalations.length} unreached · a named "
                      "human is owed`}",), None),
    "esc:unreadable": (
        ESCALATIONS, ("<b>the last inch could not be read from this "
                      "seat</b> {` — ${refused}`}",), None),
    "esc:401": (
        ESCALATIONS, ("'no operator is signed in — the last inch names ' + "
                      "'an unreached person, so it answers only to a "
                      "witnessed seat'",), None),
    "esc:readfail": (ESCALATIONS, ("the read failed (${r.status})",), None),
    "esc:norecord": (
        ESCALATIONS, ("the read answered with no record",), None),
    "esc:aria": (
        ESCALATIONS, ('aria-label="Unreached — the last inch"',), None),
    # ── ROW 24 · the `.escmeta`'s four fragments, docketed as one ─────
    "escmeta:owner": (
        ESCALATIONS, ('<>notice owned by <span className="mono">'
                      '{e.notice_owner_ref}</span></>',), None),
    "escmeta:nocontext": (
        ESCALATIONS, ("<>this notice’s context is not readable from this "
                      "seat</>",), None),
    "escmeta:harm": (
        ESCALATIONS, ("{e.notice_harm_correction && ' · a harm correction: "
                      "this person is owed an apology'}",), None),
    "escmeta:waiting": (ESCALATIONS, ("{' · waiting '}",), None),
}

#: The marker a ratified sentence carries in the surface file, in the place a
#: lexicon entry carries its cite. Bound by KEY and not by POSITION on
#: purpose: a positional parse (the lexicon's, which reads an entry's own
#: block) has nothing to anchor on in JSX, and a key cannot be mistaken for
#: its neighbour. Everything after the key up to the comment terminator is
#: the cite, and item 2 holds it to two shapes and no others.
#: **THE CITES GROUP RUNS TO THE COMMENT'S END, NOT TO THE FIRST `*`.**
#: It was `[^*\n]*`, which stopped dead at the `*` of the closing `*/` —
#: and therefore at ANY `*`, so `A44 key · L304 * ratified by me` handed
#: tooth 2 the string `· L304 ` and the third authority rode along
#: INVISIBLE (the re-door's WAVE-4 F-6). Everything up to `*/` or the end
#: of the line is the cite now, so a hand that types a fourth authority
#: has typed it where the residue check can see it.
_MARK = re.compile(
    r"A4[34] (?P<key>[a-z][a-z0-9.]*:[a-z0-9.]+)(?P<cites>(?:(?!\*/)[^\n])*)")

#: The shapes a cite may take, and no others: a line of the locked candidate,
#: or one of the sittings that ratified the sentence.
_CITE = re.compile(r"L\d{2,3}|A4[34]-RAT \d{4}-\d{2}-\d{2}")
_RAT_CITE = re.compile(r"A4[34]-RAT \d{4}-\d{2}-\d{2}")

#: What may remain of a marker once its cites are struck out: separators and
#: whitespace. Prose here would be a cite nobody checks riding beside one
#: that is checked.
_RESIDUE = re.compile(r"[\s·+,]*")


def flat(text: str) -> str:
    """Whitespace-normalised, so a sentence JSX wrapped across three lines
    reads as the one sentence it renders as."""
    return " ".join(text.split())


def source(name: str) -> str:
    return (CONSOLE / name).read_bytes().decode("utf-8")


def rendered_source(name: str) -> str:
    """The file with its COMMENTS STRUCK — what the surface actually says.

    Tooth 1 reads this and not the raw text, for two reasons measured on this
    tree rather than imagined: a marker comment dropped between the two
    halves of one JSX region would otherwise HIDE that region from its own
    row (the confession line is exactly that shape), and a sentence a comment
    happens to quote is not a sentence the surface renders.
    """
    return _syntax(source(name), "comments")


def markers(name: str) -> list[tuple[str, str, int]]:
    """`(key, cite text, 1-based line)` for EVERY A43/A44 marker occurrence
    in one surface — a LIST, and that is the cure, not a style choice.

    **A DICT LET A DUPLICATE KEY HIDE A FORGED CITE** (the re-door's
    WAVE-4 F-3 and bc8f690's P2-2, the same defect twice). `{m.group(
    "key"): m.group("cites")}` keeps the LAST occurrence, so a marker
    typed ABOVE a genuine one — same key, an invented authority — was
    overwritten before teeth 2 and 3 ever read it, and the forgery passed
    all four. `triad:approver` is a LIVE duplicate on this tree
    (`CaseRoom.tsx` :151 and :172): the A44 sheet ruled the triad's five
    labels AS ONE CLASS and the *Approved by* label renders on BOTH
    branches, so both instances carry the cite exactly as §5.1 asks —
    the cite goes at the sentence, and there are two sentences.

    **SO THE GUARD BECAME PER-INSTANCE RATHER THAN THE MARKER BEING
    DELETED**, which is the second of the two cures a door offered and
    the one that does not make a live surface LESS cited. Every
    occurrence is checked, so a duplicate cannot mask anything: the
    forged marker is read on its own line and reds on its own line.
    Removing one of the two genuine markers would have left a ratified
    sentence standing at a place with no cite, to buy a dict.
    """
    return markers_in(source(name))


def markers_in(text: str) -> list[tuple[str, str, int]]:
    """The same read, over TEXT — so a sabotage can plant a marker and ask
    what the guard makes of it without writing to a live surface."""
    return [(m.group("key"), m.group("cites"),
             text[:m.start()].count("\n") + 1)
            for m in _MARK.finditer(text)]


def every_marker() -> list[tuple[str, str, int, str]]:
    """Every marker OCCURRENCE on every RULED surface, with its file.

    ~~`for name in (CASEROOM, QUARANTINE, ESCALATIONS, SHELL)`~~ — RETIRED
    2026-08-30. **A DOOR FOUND IT FORTY LINES BELOW A DERIVATION OF THE
    IDENTICAL SET, in this file, on the afternoon that derivation landed.**
    `ruled_surfaces()` above already computes exactly these four names, from
    the tree minus `UNRULED_SURFACES`; this walked a typed tuple of them.

    It is a SUBJECT list, not an exemption, and it feeds five live guards —
    including the forged-cite tooth. Its failure mode is precise and silent:
    the day a sitting rules `Holds.tsx`, `UNRULED_SURFACES` loses that entry,
    the derivation grows to five, this tuple still walks four, and a forged
    authority typed on the newly-ruled surface is read by nobody. Driven at
    this tip: uncured, the forged cite passes every tooth; derived, it is
    named at its own line.
    """
    return [(key, cites, line, name)
            for name in ruled_surfaces()
            for key, cites, line in markers(name)]


def marked_keys(name: str) -> set[str]:
    return {key for key, _, _ in markers(name)}


#: How many lines a marker may sit from the sentence it cites. MEASURED at
#: this tip, never guessed: the widest genuine gap on these four surfaces
#: is ELEVEN lines (`quarantine:age`, whose fragment is the tail of a long
#: JSX region), and this is that plus one line of slack.
_NEAR = 12


def design_row(tag: str) -> str:
    """DESIGN.md §11's row for ONE sitting — where he recorded what it
    settled. Each sitting answers to its own row, so a cite is checked
    against the sitting it names and never against its neighbour's."""
    rows = [ln for ln in DESIGN_MD.read_text().splitlines()
            if ln.startswith(f"| **{tag}**")]
    assert len(rows) == 1, (f"DESIGN.md §11 must carry exactly one {tag} row "
                            f"— the record of the sitting; found {len(rows)}")
    return rows[0]


# ── the THREE scanned surfaces, and NOTHING ELSE (tooth 4's bound) ───────
#
# **`refuse_panel()` RETIRED AT A44.** It existed for one reason, written in
# its own docstring — *"the rest of that file is F2's docket"* — and the
# moment he ruled that docket the reason stopped being true. `CaseRoom.tsx`
# now enters the scan WHOLE, beside `Escalations.tsx`, `Quarantine.tsx` and
# the `ConsoleShell.tsx` exception named in the module docstring.

_MACHINERY = re.compile(r"\{[^{}'\"`]*\}")
_PUNCT_LITERAL = re.compile(r"(['\"`])[^A-Za-z'\"`]*\1")
_LEXICON_CALL = re.compile(r"sentence\(`[^`]*`\)")
_SCANNER = REPO / "tools" / "console_strings.cjs"
_CATALOG = REPO / "design" / "console" / "COPY_CATALOG.json"


LEGACY_SOURCE_UNITS = 175  # Measured existing A43/A44/docket source pieces; catalog entries cannot change it.
_SYNTAX_RESULTS = {}


def _syntax_many(requests):
    missing = list(dict.fromkeys((text, mode) for text, mode in requests
                                 if (text, mode) not in _SYNTAX_RESULTS))
    if not missing:
        return
    try:
        proc = subprocess.run(
            ["node", str(_SCANNER)], cwd=REPO,
            input=json.dumps([{"text": text, "mode": mode} for text, mode in missing]),
            capture_output=True, text=True, timeout=30,
        )
    except FileNotFoundError:
        # A NAMED REFUSAL, never a skip or a stack trace: without `node` the
        # copy census cannot run, and a guard that cannot see is red. The
        # oracle shard installs no Node and no `web/node_modules` until the
        # §22 workflow change lands (ruling 70 of 2026-09-24; the package's
        # `section22-preparation/`). A missing `typescript` refuses one line
        # down, by the extractor's own stderr.
        raise AssertionError(
            "console syntax extraction refused: `node` is not on PATH. The D10 "
            "guard needs Node 22 and the locked web toolchain (`npm --prefix "
            "web ci`); the oracle shard installs neither until the sealed "
            "workflow change lands") from None
    if proc.returncode:
        raise AssertionError("console syntax extraction refused: " + proc.stderr)
    data = json.loads(proc.stdout)
    assert isinstance(data, list) and len(data) == len(missing), "invalid parser response"
    for key, result in zip(missing, data):
        if key[1] == "comments":
            assert isinstance(result, str), "invalid uncommented source"
        elif key[1] == "records":
            assert isinstance(result, list)
            for row in result:
                assert set(row) == {"text", "start", "end", "line", "column", "kind"}
                assert isinstance(row["text"], str) and row["kind"] in {"literal", "template", "jsx", "regex"}
                assert all(type(row[k]) is int for k in ("start", "end", "line", "column"))
                assert 0 <= row["start"] < row["end"] and row["line"] > 0 and row["column"] > 0
        else:
            assert isinstance(result, list) and all(isinstance(v, str) for v in result), "invalid copy census"
        _SYNTAX_RESULTS[key] = result


def _syntax(text: str, mode: str = "source"):
    _syntax_many([(text, mode)])
    return _SYNTAX_RESULTS[(text, mode)]


def human_records(text: str):
    """All authored runtime literals and fixed JSX regions; no flow guessing.

    Unicode letters, including one-letter labels, count. Punctuation remains
    held by the existing exact-presence rows. Dynamic interpolations alone
    introduce no authored words. Types/import paths/comments do not emit copy.
    """
    rows = []
    for raw in _syntax(text, "records"):
        row = {**raw, "text": flat(raw["text"])}
        bare = row["text"] if row["kind"] in {"literal", "regex"} else _MACHINERY.sub("", _PUNCT_LITERAL.sub("", row["text"]))
        if any(unicodedata.category(ch).startswith("L") for ch in bare) or re.search(r"&#(?:[0-9]+|x[0-9a-f]+);", bare, re.I):
            rows.append(row)
    return rows


def human_strings(text: str) -> list[str]:
    return [row["text"] for row in human_records(text)]


def source_digest(name):
    return hashlib.sha256(source(name).encode("utf-8")).hexdigest()


def actual_instances(entry):
    _syntax_many([(f, "fragment") for f in entry["fragments"]])
    permitted = set().union(*(_scan_pieces(f) for f in entry["fragments"]))
    return [row for row in human_records(source(entry["surface"])) if row["text"] in permitted]


def validate_instances(entry):
    actual = actual_instances(entry)
    assert entry["source_sha256"] == source_digest(entry["surface"]), "copy classification is not bound to current surface bytes"
    assert entry["instances"] == actual, "source instances changed or were charged to another entry"
    assert entry["scan_units"] == len(actual), "per-entry occurrence count is not derived from its actual source"
    if entry["authority"] == "founder-adopted":
        assert len(actual) == 1, "W1-W6 adopted one occurrence each; expansion is reserved"
    return actual


def _scan_pieces(fragment: str) -> set[str]:
    return {flat(s) for s in _syntax(fragment, "fragment")}


def surface_fragments() -> dict[str, set[str]]:
    """`file -> every string tooth 4 may lawfully meet on THAT surface`."""
    _syntax_many([(f, "fragment") for _, fragments, _ in TABLE.values() for f in fragments]
                 + [(f, "fragment") for entry in catalog() for f in entry["fragments"]])
    out: dict[str, set[str]] = {}
    for name, fragments, _ in TABLE.values():
        for fragment in fragments:
            out.setdefault(name, set()).update(_scan_pieces(fragment))
    for entry in catalog():
        for fragment in entry["fragments"]:
            out.setdefault(entry["surface"], set()).update(_scan_pieces(fragment))
    return out


#: **THE SHELL'S DOCKET — WHAT WAS A FILE-SHAPED EXEMPTION, ENUMERATED.**
#:
#: `ConsoleShell.tsx` carries A43-ruled sentences (teeth 1–3 already check
#: them) beside sentences nobody has ruled on: §11-A32's flagged set, the
#: seventh fallback A43's six-member class never measured, the sign-in
#: form's own chrome, and the sandbox banner. **NONE OF THEM IS RULED AND
#: THIS FILE DOES NOT PRETEND OTHERWISE** — an exemption is not a cite.
#: What changes is that the hole is now the exact size of the queue: 26
#: strings, each written out, each re-checked above for still being on the
#: surface. A twenty-seventh is a new sentence and reds.
#:
#: **FOUR OF THEM ARE MACHINERY, NOT PROSE, AND ARE NAMED AS SUCH** — the
#: region splitter's `_LEADING_OPEN` class is quote-free by construction,
#: so an expression that OPENS with a quoted comparison (`{state ===
#: 'refused' && (`) survives the strike and reaches the scan looking like
#: words. They are listed here rather than by widening the strike, because
#: widening it would blind the scan to the three ratified sentences that
#: genuinely live inside expression containers.
SHELL_DOCKET: set[str] = {
    # §11-A32's flagged five and the seventh fallback — A44's own docket.
    "{throwing ? 'Lift the cover' : 'Lift the cover to thaw'}",
    "{throwing ? 'Every send stops. The ones already held stop too.' "
    ": 'Sends can move again. The fence re-opens; nothing is re-sent ' "
    "+ 'by lifting.'}",
    # the sign-in ceremony's chrome
    "Sign in to the console",
    "Sign in with your campus account",
    "Operator sign-in",
    "Operator handle",
    "Password",
    "{state === 'sending' ? 'Signing in…' : 'Sign in'}",
    "The handle and password did not match an active seat.",
    "The sign-in could not be sent. Please try again.",
    # the posture rail
    "This seat",
    "Sends",
    "could not read",
    "{posture.sends_open ? 'open' : posture.thrown_by ? 'frozen' "
    ": 'frozen · no episode recorded'}",
    "Thrown by",
    "Reason",
    "Since",
    "Last beat",
    "no heartbeat recorded",
    # the non-production banner (E15.1's own sentence, not a panel row)
    "SANDBOX",
    "LIBRATION",
    "— non-production · every person and place is fictional · nothing "
    "here can reach a phone",
    # MACHINERY — expression opens the region splitter cannot strike.
    "{state === 'refused' && (",
    "{state === 'failed' && (",
    "{state === 'retired' ? (",
    "{seat.at === 'out' &&",
}


_D10_MARK = re.compile(r"COPY (?P<key>[a-z][a-z0-9.]*:[a-z0-9.]+)(?P<cites>(?:(?!\*/)[^\n])*)")
_CLASSES = frozenset({"navigation-or-field-label", "loading-empty-retry",
    "existing-interface-instruction", "existing-implementation-limit", "equivalent-accessibility-text"})
_FOUNDER_D10 = frozenset({"review:summary", "review:attribution", "review:limit",
    "review:reload", "review:invalid", "review:unavailable"})


def catalog():
    data = json.loads(_CATALOG.read_text())
    assert set(data) == {"version", "entries"} and data["version"] == 2
    assert isinstance(data["entries"], list)
    return data["entries"]


def entry_digest(entry):
    return hashlib.sha256(json.dumps({k: v for k, v in entry.items() if k != "reviews"},
        sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def shell_pieces():
    _syntax_many([(s, "fragment") for s in SHELL_DOCKET])
    return set().union(*(_scan_pieces(s) for s in SHELL_DOCKET))


def identity(value):
    assert isinstance(value, str) and value.strip() and "\n" not in value and "\r" not in value
    assert not any(unicodedata.category(ch).startswith("C") for ch in value), "control/format characters are not reviewer identity"
    return " ".join(unicodedata.normalize("NFKC", value).split()).casefold()


def read_review(relative):
    """Open only the permitted literal path, without following any symlink.

    Directory descriptors prevent a checked intermediate directory being
    swapped for a symlink before the read. Device/inode identity also catches
    hard links. No forbidden-name target is opened just to discover its name.
    """
    assert isinstance(relative, str)
    rel = pathlib.PurePosixPath(relative)
    assert relative == rel.as_posix(), "review path must use its canonical spelling"
    assert not rel.is_absolute() and rel.parts[:2] == ("evidence", "doors")
    assert len(rel.parts) >= 3 and ".." not in rel.parts
    forbidden = ("dossier", ".env", "answers", "sealed-lane", "founder-lane", "vault", "sheets")
    assert not any(word in part.casefold() for part in rel.parts for word in forbidden), "protected review path"
    root = REPO.resolve(strict=True)
    directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in rel.parts[:-1]:
            nxt = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
            os.close(directory); directory = nxt
        fd = os.open(rel.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        with os.fdopen(fd, "rb") as file:
            meta = os.fstat(file.fileno())
            assert stat.S_ISREG(meta.st_mode), "review evidence must be a regular file"
            body = file.read()
        return body, (meta.st_dev, meta.st_ino), str(root.joinpath(*rel.parts))
    finally:
        os.close(directory)


def validate_reviews(entry, purpose):
    assert len(entry["reviews"]) >= 2, "routine/machine classification requires two independent semantic approvals"
    people, paths, physical = set(), set(), set()
    for review in entry["reviews"]:
        assert set(review) == {"reviewer", "path", "sha256"}
        who = identity(review["reviewer"])
        assert who != identity(entry["maker"]), "maker identity cannot review its own classification"
        body, inode, canonical = read_review(review["path"])
        assert hashlib.sha256(body).hexdigest() == review["sha256"], "review bytes changed"
        lines = body.decode("utf-8").splitlines()
        headers = [line[len("D10-REVIEWER "):] for line in lines if line.startswith("D10-REVIEWER ")]
        assert len(headers) == 1 and identity(headers[0]) == who, "review must declare exactly one matching identity"
        scope = (entry["key"], entry_digest(entry), purpose)
        applicable = []
        for line in lines:
            fields = line.split()
            if not fields or fields[0] != "D10-COPY-REVIEW":
                continue # Ordinary prose, including an overall guard refusal, is not a scoped disposition.
            assert len(fields) == 5, "malformed scoped review disposition"
            _, key, digest, disposition, reviewed_purpose = fields
            assert re.fullmatch(r"[a-z][a-z0-9.]*:[a-z0-9.]+", key) and re.fullmatch(r"[0-9a-f]{64}", digest), "malformed scoped review identity"
            assert reviewed_purpose in {"classification-and-truthfulness", "machine-classification-and-source-context"}, "unknown scoped review purpose"
            assert disposition in {"APPROVE", "REFUSE"}, "unknown scoped review disposition"
            if (key, digest, reviewed_purpose) == scope:
                applicable.append(disposition)
        assert applicable == ["APPROVE"], "review does not approve this exact entry and source context: one unambiguous scoped APPROVE is required"
        people.add(who); paths.add(canonical); physical.add(inode)
    assert len(people) >= 2 and len(paths) >= 2 and len(physical) >= 2, "two distinct reviewer identities and physical records are required"


def validate_entry(entry):
    expected = {"key", "surface", "fragments", "scan_units", "authority", "classification",
                "maker", "behavioral_basis", "reviews", "source_sha256", "instances"}
    assert set(entry) == expected, "catalog entry fields differ from D10 contract"
    assert re.fullmatch(r"[a-z][a-z0-9.]*:[a-z0-9.]+", entry["key"])
    assert entry["surface"] in ruled_surfaces(), "catalog does not widen surface exemptions"
    assert isinstance(entry["fragments"], list) and all(isinstance(f, str) and flat(f) for f in entry["fragments"])
    assert len(entry["fragments"]) == len(set(entry["fragments"])), "duplicate fragment"
    assert type(entry["scan_units"]) is int and entry["scan_units"] >= 0
    assert isinstance(entry["maker"], str) and entry["maker"].strip()
    assert isinstance(entry["behavioral_basis"], str) and entry["behavioral_basis"].strip()
    assert isinstance(entry["reviews"], list) and isinstance(entry["instances"], list)
    assert re.fullmatch(r"[0-9a-f]{64}", entry["source_sha256"])
    validate_instances(entry)
    if entry["authority"] == "reviewed-machine":
        assert entry["key"] == "machine:" + entry["surface"][:-4].lower()
        assert entry["classification"] == "code-and-existing-machine-values"
        validate_reviews(entry, "machine-classification-and-source-context")
        return
    assert entry["fragments"] and entry["scan_units"] > 0
    assert entry["classification"] in _CLASSES, "unapproved routine-copy class"
    if entry["authority"] == "founder-adopted":
        assert entry["key"] in _FOUNDER_D10 and entry["surface"] == CASEROOM
        assert entry["reviews"] == [], "do not disguise feature review as the founder's adoption"
        record = (REPO / "A43_PANEL_SENTENCES.md").read_text()
        for fragment in entry["fragments"]:
            row = f"| `{entry['key']}` | `{fragment}` |"
            assert record.splitlines().count(row) == 1, "founder exact wording not in the adopted record"
        assert "D10 — bounded routine interface wording, adopted 2026-09-14" in record
    else:
        assert entry["authority"] == "reviewed-routine", "invented authority"
        validate_reviews(entry, "classification-and-truthfulness")


class TheD10CatalogHasAuthority(unittest.TestCase):
    def test_every_catalog_entry_has_a_real_authority_and_local_marker(self):
        entries = catalog()
        keys = [e["key"] for e in entries]
        self.assertEqual(len(keys), len(set(keys)), "duplicate catalog key")
        self.assertEqual(_FOUNDER_D10, {e["key"] for e in entries if e["authority"] == "founder-adopted"})
        self.assertEqual(set(ruled_surfaces()), {e["surface"] for e in entries if e["authority"] == "reviewed-machine"})
        for entry in entries:
            with self.subTest(key=entry["key"]):
                validate_entry(entry)
                if entry["authority"] == "reviewed-machine":
                    continue # Exact instances plus the whole source hash replace prose markers for code data.
                body = source(entry["surface"])
                visible = flat(rendered_source(entry["surface"]))
                for fragment in entry["fragments"]:
                    self.assertIn(flat(fragment), visible)
                marks = [m for m in _D10_MARK.finditer(body) if m.group("key") == entry["key"]]
                self.assertTrue(marks, "catalog row lacks its marker at the source")
                for instance in actual_instances(entry):
                    self.assertTrue(any(abs(body[:mark.start()].count("\n") + 1 - instance["line"]) <= _NEAR for mark in marks), "an authored copy occurrence lacks its local authority marker")
                for mark in marks:
                    cite = "D10-RAT 2026-09-14" if entry["authority"] == "founder-adopted" else "D10-REVIEW"
                    self.assertEqual(cite, mark.group("cites").strip().strip("·").strip())
                    line = body[:mark.start()].count("\n")
                    window = flat("\n".join(_syntax(body, "comments").splitlines()[max(0, line-_NEAR):line+_NEAR+1]))
                    self.assertTrue(any(flat(f) in window for f in entry["fragments"]), "marker not at its copy")
        for where in ruled_surfaces():
            for mark in _D10_MARK.finditer(source(where)):
                self.assertIn(mark.group("key"), keys, "invented catalog marker")
                self.assertEqual(where, next(e["surface"] for e in entries if e["key"] == mark.group("key")))


class TheRatifiedSentencesAreReallyThere(unittest.TestCase):
    """TOOTH 1 · PRESENCE. A ratified sentence silently reworded goes red."""

    def test_every_ratified_sentence_is_IN_ITS_FILE(self):
        checked = 0
        for key, (name, fragments, _) in TABLE.items():
            body = flat(rendered_source(name))
            for fragment in fragments:
                checked += 1
                self.assertIn(
                    flat(fragment), body,
                    f"{key} is a RATIFIED sentence ({RATIFIED}) and "
                    f"{name} does not say it. Either the surface was "
                    "re-worded without going back to him, or this table has "
                    "drifted off the file — and a table that has drifted is "
                    "a guard checking last week's words")
        # MEASURED at this tip, not estimated: 41 fragments over A43's 40
        # sentences, 46 over A44's 46.
        self.assertGreaterEqual(
            checked, 87, f"the presence check read {checked} fragments — the "
            "table carries 87 across 86 sentences, so it has been thinned")

    def test_every_ratified_sentence_carries_ITS_MARKER_in_that_file(self):
        """The cite lives where the sentence lives, never only in a table
        here: a guard that carried the authority itself would be this build
        vouching for its own prose."""
        for key, (name, _, _) in TABLE.items():
            self.assertIn(
                key, marked_keys(name),
                f"{key} is ratified and {name} carries no `A43 {key}` / "
                f"`A44 {key}` marker at the sentence. §5.1 of the sheet: the "
                "cite goes in the SURFACE FILE, in the same place a lexicon "
                "entry carries its")

    def test_every_marker_SITS_AT_the_sentence_it_cites(self):
        """**"AT THE SENTENCE" WAS A DOCSTRING CLAIM AND NOTHING MORE**
        (bc8f690's P3-1). The presence check above asks whether the marker
        is in the FILE; §5.1 of the sheet asks for it *"in the same place a
        lexicon entry carries its"*, and a file-level test is satisfied by
        every marker piled at the top of the file, hundreds of lines from
        the words they vouch for — which is a cite nobody can follow, and
        the reason a lexicon entry carries its own.

        **THE BOUND IS MEASURED, NOT CHOSEN.** Every one of the markers on
        this tree sits within ELEVEN lines of a fragment of its row
        (`quarantine:age`, whose row's fragment is the tail of a long JSX
        region); twelve is that measurement plus one line of slack, and it
        is two orders of magnitude away from "somewhere in the file".
        """
        for key, _cites, line, where in every_marker():
            with self.subTest(key=key, at=f"{where}:{line}"):
                lines = rendered_source(where).splitlines()
                window = flat("\n".join(
                    lines[max(0, line - 1 - _NEAR):line + _NEAR]))
                self.assertTrue(
                    any(flat(f) in window for f in TABLE[key][1]),
                    f"{where}:{line} carries the `{key}` cite and the "
                    f"sentence it cites is not within {_NEAR} lines of it. "
                    "A cite belongs AT the words it vouches for — one "
                    "filed somewhere else in the file is an authority the "
                    "next reader cannot follow back to a sentence")

    def test_no_marker_names_a_sentence_THIS_TABLE_NEVER_HEARD_OF(self):
        """The other direction, and it is the one that catches a forged
        authority: a marker is only as good as the row behind it."""
        stray = sorted({key for key, _, _, _ in every_marker()} - set(TABLE))
        self.assertEqual(
            [], stray,
            "a surface carries an A43/A44 cite for a sentence that is in no "
            f"ratified row: {stray}. A cite is not a decoration a hand adds "
            "to keep a sentence — it is a claim that he ruled on it")


class TheCitesHaveAShapeAndNothingElse(unittest.TestCase):
    """TOOTH 2 · CITE SHAPE."""

    def test_every_marker_carries_a_cite_of_ONE_OF_TWO_SHAPES(self):
        # EVERY OCCURRENCE, not one per key: a forged cite on a duplicated
        # key used to be overwritten before it was ever read (WAVE-4 F-3).
        for key, cites, line, where in sorted(every_marker()):
            with self.subTest(key=key, at=f"{where}:{line}"):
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
                    f"`L<n>` nor an `A4x-RAT <date>`: {left.strip()!r}. Two "
                    "shapes and no others — a third is an authority nobody "
                    "can check, typed beside two that can")


class TheAuthoritiesAreREAD(unittest.TestCase):
    """TOOTH 3 · AUTHORITY. A cite nobody checks is decoration whichever
    authority it names — so both shapes are read against their source."""

    def test_every_L_cite_is_REALLY_ON_that_line_of_the_drawing(self):
        lines = CANDIDATE.read_text().splitlines()
        checked = 0
        for key, cites, _line, _where in sorted(every_marker()):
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
        # MEASURED at this tip: 14 cites over 7 lines — A43's nine (L304 the
        # drawn accountability line, L500 `Hold to sign`, L280 the no-seat
        # lead clause over five ceremonies, L306 the weight-note's tail) plus
        # A44's five: L295 (`Awaiting signature`, the words the act kicker
        # now takes from the one home), L399 (`Delivery honesty`, the word
        # this sitting put back), L410 (the confession's drawn last
        # sentence), and L306 twice more — the sign panel's weight-note,
        # which is drawn in BOTH halves and therefore carries no RAT cite at
        # all, and the last inch's.
        self.assertGreaterEqual(
            checked, 14, f"the drawn-cite verification checked {checked} "
            "(line, fragment) pairs — the harvest is 14")

    def test_every_RATIFIED_cite_is_RECORDED_IN_HIS_REGISTER(self):
        """**WHAT MAKES THE RATIFICATION CITE CHECKABLE.**

        A drawn cite is checked against the candidate's HTML. A ratified cite
        has no HTML — the authority is a sitting — so it is checked against
        the surface where he rules: §11-A43 and §11-A44 must each name
        EXACTLY the sentences their own sitting settled. Without this,
        `A44-RAT 2026-08-16` is a string any hand can type above any sentence
        it wants to keep. **Read PER SITTING**, so a key ruled at one
        ceremony cannot be covered by the other's row.
        """
        for tag, cite in SITTINGS.items():
            with self.subTest(sitting=tag):
                row = design_row(tag)
                self.assertIn(
                    cite, row,
                    f"the {tag} row does not name the cite the surfaces "
                    "carry, so nothing ties those sentences to a sitting")
                stamp = re.compile(rf"{tag}-RAT \d{{4}}-\d{{2}}-\d{{2}}")
                cited = {k for k, c, _, _ in every_marker()
                         if stamp.search(c)}
                listed = set(
                    re.findall(r"`([a-z][a-z0-9.]*:[a-z0-9.]+)`", row))
                self.assertEqual(
                    sorted(cited), sorted(listed),
                    f"THE SURFACES AND HIS {tag} REGISTER DISAGREE ABOUT "
                    "WHAT HE RATIFIED. Either a sentence carries his cite "
                    "and the register never recorded that ruling — a build "
                    "granting itself his authority one sentence at a time — "
                    "or the register claims a ruling no surface carries: "
                    f"{sorted(cited ^ listed)}")


class TheRuledSurfacesHaveNoOTHERSentences(unittest.TestCase):
    """TOOTH 4 · TOTALITY, HONESTLY BOUNDED.

    Teeth 1–3 make a list that is CORRECT. Only this one makes it COMPLETE.
    Its ceiling is in the module docstring, by name, rather than claimed
    closed — a scan that cannot see a sentence assembled from a variable is
    a scan with a residual, and a residual nobody states is a totality claim
    that is false.
    """

    #: **FOUR SURFACES NOW — `ConsoleShell.tsx` IS IN THE SCAN** (the
    #: re-door's WAVE-4 F-5). It was exempt as a WHOLE FILE, so build prose
    #: appended to any sentence on it was invisible to tooth 4 and only
    #: tooth 1's substring check stood between the shell and an unruled
    #: claim. The reason for the exemption was real and is UNCHANGED —
    #: §11-A32's flagged-and-never-ruled sentences are the founder's own
    #: queue, and a guard demanding cites for them would be a red gate
    #: against it — so the exemption stops being a FILE and becomes a
    #: LIST: `SHELL_DOCKET` names every one of them, by its exact string.
    #: A sentence that grows on that surface tomorrow is on neither list
    #: and reds.
    def panels(self) -> list[tuple[str, str]]:
        return [(name, source(name)) for name in ruled_surfaces()]

    def test_NO_UNRATIFIED_SENTENCE_renders_on_ANY_RULED_SURFACE(self):
        """**PER SURFACE, AND WHOLE-STRING** (bc8f690's P2-1).

        `allowed` was ONE flat join of all 87 fragments across all files
        and the test was `assertIn(said, allowed)` — a substring test
        against a haystack that contained every ratified word in the
        console. Three ways to pass without being ratified, and the first
        was DRIVEN on main: a sentence ruled for one panel planted on
        another (*every notice's audience has been reached*, a delivery
        claim, is a substring of the delivery-honesty rows and would pass
        on any surface); a string that is a fragment of a longer sentence;
        and a string spanning the JOIN between two unrelated fragments.

        So the scan compares AGAINST THAT SURFACE'S OWN ROWS, and by
        EQUALITY. `_scan_pieces` derives the comparison set from each
        fragment with the SAME regexes the scan itself uses, because a
        fragment is the sentence AS THE SOURCE WRITES IT
        (`<span className="k">Owner</span>`) while the scan sees the text
        region inside it (`Owner`) — one normaliser, so the two halves
        cannot drift into a rule nobody can satisfy.
        """
        allowed = surface_fragments()
        found = 0
        for where, body in self.panels():
            for said in human_strings(body):
                found += 1
                if where == SHELL and said in shell_pieces():
                    continue
                # `self.fail` and not `assertIn`: the haystack is a hundred
                # ratified strings, and a refusal that prints all of them is
                # one the next reader scrolls past instead of reading.
                # `.get`, not `[…]`: a surface that is in the derived
                # subject and in no ratified row at all has NO key here, and
                # a KeyError is a crash where a refusal belongs. An empty
                # set makes every one of its sentences fail by the ordinary
                # sentence below, which is the message a reader can act on.
                if said not in allowed.get(where, frozenset()):
                    self.fail(
                        f"{where} renders a human-readable string that is in "
                        f"no ratified row FOR THAT SURFACE: {said!r}. This "
                        "is the failure this house has already had — the "
                        "fate row's orphan tail survived R8's whole sweep on "
                        "a live surface, unmarked and uncitable. Put it on "
                        "the next sheet, or cite the row it belongs to")
        # The baseline counts the existing governed source units after the
        # parser correction, excluding the catalog's exact occurrence units.
        # Each catalog record contributes its measured units; adding routine
        # copy does not require changing the safeguard. Neither units nor a
        # review record can authorize an unlisted string.
        owned = set()
        for entry in catalog():
            for row in validate_instances(entry):
                token = (entry["surface"], row["start"], row["end"], row["kind"])
                self.assertNotIn(token, owned, "one source instance was charged to multiple entries")
                owned.add(token)
        expected = LEGACY_SOURCE_UNITS + sum(e["scan_units"] for e in catalog())
        self.assertEqual(expected, found, f"copy census changed: expected {expected}, found {found}")
        shell_body = flat(rendered_source(SHELL))
        for historical in SHELL_DOCKET:
            self.assertIn(flat(historical), shell_body, "historical shell docket no longer present")

    def test_EVERY_console_surface_is_RULED_or_DOCKETED_never_merely_NEW(self):
        """**THE CENSUS TOOTH — what the four-constant tuple could not be.**

        Tooth 4 makes the ratified list COMPLETE *for the surfaces it walks*.
        This makes the set of surfaces it walks complete, which is the one
        question a list of names can never answer about itself.

        Driven 2026-08-30: a whole new `Appeals.tsx` carrying *"Every appeal
        on this campus has been answered"* — a delivery claim, on an
        operator's screen, about a real campus — was invisible to all 14
        checks in this module. It is named here.
        """
        derived = set(console_surfaces())
        accounted = set(surface_fragments()) | set(UNRULED_SURFACES)
        self.assertEqual(
            [], sorted(derived - accounted),
            "an operator surface exists that no ratified sheet governs and "
            "no docket names. It is not enough that its sentences look "
            "reasonable — nobody has read them at a sitting. Put it on the "
            "next sheet, or write it into UNRULED_SURFACES with the reason "
            "it is waiting and the date it landed")
        # AND THE DOCKET MUST NOT OUTLIVE ITS SUBJECT — the same law
        # `SHELL_DOCKET` is held to five lines below: a standing exemption
        # for something that is gone is a hole waiting for the next one.
        self.assertEqual(
            [], sorted(set(UNRULED_SURFACES) - derived),
            "UNRULED_SURFACES names a console surface the tree no longer "
            "has; delete the entry rather than leaving it to be inherited")

    def test_every_UNRULED_SURFACE_carries_its_REASON(self):
        """An exemption list without reasons is the declared census again,
        wearing a different name."""
        for name, why in UNRULED_SURFACES.items():
            with self.subTest(surface=name):
                self.assertGreater(
                    len(why.split()), 8,
                    f"{name} is outside tooth 4 with no reason a reader can "
                    "weigh, and no way to tell a debt from a decision")

    def test_the_SCAN_would_SEE_a_sentence_nobody_ratified(self):
        """**THE SABOTAGE, STANDING.** A guard whose scan is subtly wrong
        passes on a panel that has grown a sentence, and nothing says so.
        Driven here rather than by hand: a new paragraph in the quarantine
        card's own grammar is seen, and named."""
        # A span preserves valid TSX even when the paragraph is a root return.
        # The previous pair of sibling paragraphs was syntactically invalid.
        planted = source(QUARANTINE).replace(
            '<p className="esccalm">',
            '<p className="esccalm"><span>Everything is fine, we think.</span>', 1)
        self.assertIn("Everything is fine, we think.", human_strings(planted))

    def test_the_SCAN_would_SEE_a_sentence_planted_in_a_JSX_ATTRIBUTE(self):
        """**THE SECOND SABOTAGE, AND IT IS A44's OWN.** The whole reason
        `_PROP` exists is that row 1's sentence never touches a text node.
        A scan that reads text nodes only would pass over a `said=` prop that
        had grown a new claim — so the claim is planted and the scan must
        name it."""
        planted = source(CASEROOM).replace(
            'said="Recipient identities are withheld from this seat"',
            'said="We think everyone got it."', 1)
        self.assertIn("We think everyone got it.", human_strings(planted))

    def test_the_SCAN_would_SEE_a_sentence_in_an_ARROW_COMPONENT(self):
        """**THE THIRD SABOTAGE — WAVE-4's F-4.** `rendered()` found
        `return ( … )` and nothing else, so a component written as an
        arrow with a JSX body put words on a ruled surface INVISIBLY. The
        shape is planted whole and the scan must name its sentence."""
        planted = source(QUARANTINE) + (
            "\nconst Aside = () => <p>Nothing here needs a human.</p>\n")
        self.assertIn("Nothing here needs a human.", human_strings(planted))
        # …and the paren-less `return`, the same hole one keyword over.
        bare = source(QUARANTINE) + (
            "\nfunction Note() { return <p>We handled it quietly.</p> }\n")
        self.assertIn("We handled it quietly.", human_strings(bare))

    def test_a_RATIFIED_sentence_PLANTED_ON_ANOTHER_SURFACE_is_REFUSED(self):
        """**THE FOURTH SABOTAGE — bc8f690's P2-1, driven on main.** The
        old `allowed` was one flat join over every file, tested with
        `assertIn`, so a delivery claim planted on any panel passed. The
        per-surface set refuses it by the only question that matters:
        did he rule THIS sentence for THIS surface?
        """
        allowed = surface_fragments()
        claim = "every notice's audience has been reached"
        for where in (QUARANTINE, CASEROOM, ESCALATIONS, SHELL):
            with self.subTest(where=where):
                self.assertNotIn(claim, allowed[where])
        # AND THE CONTROL ON THE CONTROL: a sentence really ruled for a
        # surface is admitted there and refused one file over — otherwise
        # the assertion above would pass against an empty set.
        self.assertIn("Delivery honesty", allowed[CASEROOM])
        self.assertNotIn("Delivery honesty", allowed[QUARANTINE])

    def test_a_FORGED_CITE_on_a_DUPLICATED_KEY_is_READ(self):
        """**THE FIFTH SABOTAGE — WAVE-4's F-3 / bc8f690's P2-2.** The
        marker table was a dict and the LAST occurrence won, so a marker
        typed above a genuine one was overwritten before teeth 2 and 3
        read it. Per-instance, both are read — and the forged one is
        found at its own line with its own bogus authority."""
        forged = [c for k, c, _ in markers_in(source(CASEROOM).replace(
            "{/* A44 triad:approver · A44-RAT 2026-08-16 */}",
            "{/* A44 triad:approver · A99-RAT 1999-01-01 */}", 1))
            if k == "triad:approver"]
        self.assertEqual(2, len(forged), "the live duplicate is two markers")
        self.assertTrue(any("A99-RAT" in c for c in forged),
                        "the forged cite was masked by its own duplicate — "
                        "the dict is back and teeth 2+3 read past it")

    def test_a_THIRD_AUTHORITY_HIDING_BEHIND_A_STAR_is_READ(self):
        """**THE SIXTH SABOTAGE — WAVE-4's F-6.** The cites group stopped
        at the first `*`, so anything typed after one rode along
        unchecked. It is read now, and tooth 2's residue check is what
        refuses it."""
        hidden = [c for k, c, _ in markers_in(source(CASEROOM).replace(
            "{/* A44 triad:reason · A44-RAT 2026-08-16 */}",
            "{/* A44 triad:reason · A44-RAT 2026-08-16 * and ruled by me */}",
            1)) if k == "triad:reason"][0]
        self.assertIn("and ruled by me", hidden)
        self.assertRegex(_CITE.sub("", hidden), r"[A-Za-z]",
                         "the smuggled authority must survive the cite "
                         "strike, which is what makes tooth 2 red on it")


class TheSyntaxBoundaryIsHeld(unittest.TestCase):
    def test_runtime_type_argument_expressions_are_seen_but_types_are_not(self):
        fixtures = [
            "class Message extends makeLabel('Unreviewed words.') {}",
            "const Message = class extends makeLabel('Unreviewed words.') {}",
            "class Message extends (makeLabel('Unreviewed words.') as typeof Component) {}",
            "class Message extends makeLabel('Unreviewed words.')<'Invisible type words'> {}",
            "const message = makeLabel('Unreviewed words.')<'Invisible type words'>;",
        ]
        for body in fixtures:
            with self.subTest(body=body):
                self.assertEqual(['Unreviewed words.'], human_strings(body))
        types = ("interface Shape<T>{}; interface Named extends Shape<'Invisible interface words'> {}"
            "class Base<T>{}; class Child extends Base<'Invisible argument words'>"
            " implements Shape<'Invisible implements words'> {}"
            "type Value = ReturnType<typeof makeLabel<'Invisible query words'>>;")
        self.assertEqual([], human_strings(types))

    def test_types_comments_and_projection_do_not_become_prose(self):
        text = "type State = 'Invisible prose'; // hidden words\n" + (
            "function View(){if (!seat) return <p/>\n"
            "const review: Projection | null = record ? {...record} : null;"
            "return <p>Visible words</p>}")
        self.assertEqual(["Visible words"], human_strings(text))
        self.assertEqual("const x = 1;", _syntax("const x = 1; // x", "comments").rstrip())
        self.assertNotIn("comment only", _syntax("function V(){return <p>{/* comment only */}Words here</p>}", "comments"))
        self.assertIn("Read https://example.edu/help", human_strings("function V(){return <p>Read https://example.edu/help</p>}"))

    def test_fallback_local_helper_state_and_assignment_are_seen(self):
        bodies = [
            "function V(){throw new Error(body?.detail || 'Unreviewed words.')}",
            "const missing='Unreviewed words.';function V(){throw new Error(missing)}",
            "function words(){return 'Unreviewed words.'};function V(){return <p>{words()}</p>}",
            "function V(){return <p>{format('Unreviewed words.')}</p>}",
            "function V(){const [words,setWords]=useState('');setWords('Unreviewed words.');return <p>{words}</p>}",
            "let words='';words='Unreviewed words.';function V(){return <p>{words}</p>}",
            "function V(){const words=[];words.push('Unreviewed words.');return <p>{words.join(' ')}</p>}",
        ]
        for body in bodies:
            with self.subTest(body=body):
                self.assertIn('Unreviewed words.', human_strings(body))

    def test_prose_attributes_and_both_branches_are_seen(self):
        for attr in ('aria-label', 'aria-description', 'title', 'placeholder', 'alt', 'said', 'tier', 'label', 'onLabel', 'data-guidance'):
            self.assertIn('Unreviewed words.', human_strings(f'function V(){{return <p {attr}="Unreviewed words."/>}}'))
        self.assertIn('unreviewed second clause.', human_strings("function V(){throw new Error('First clause ' + 'unreviewed second clause.')}"))
        self.assertIn('Unreviewed words.', human_strings("function V(){setRefused(ok ? detail : 'Unreviewed words.')}"))

    def test_invalid_production_tsx_refuses(self):
        with self.assertRaisesRegex(AssertionError, 'invalid TSX'):
            human_strings('function V(){return <p>Unclosed')

    def test_missing_node_refuses_by_name(self):
        _SYNTAX_RESULTS.clear()
        with patch('subprocess.run', side_effect=FileNotFoundError('node')):
            with self.assertRaisesRegex(AssertionError, 'extraction refused: `node` is not on PATH'):
                human_strings('function V(){return <p>Words</p>}')


class TheSourceAndReviewBindingsAreHeld(unittest.TestCase):
    def test_scoped_dispositions_require_one_unambiguous_approval(self):
        entry = {'key':'fixture:copy', 'maker':'Fixture Maker', 'source_sha256':'0'*64, 'reviews':[]}
        purposes = ('classification-and-truthfulness', 'machine-classification-and-source-context')
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp); folder = root/'evidence'/'doors'; folder.mkdir(parents=True)
            def record(name, who, claims):
                data = ('SYNTHETIC ADVERSARIAL FIXTURE; NOT REVIEW AUTHORITY\n'
                    + f'D10-REVIEWER {who}\n' + claims).encode()
                (folder/name).write_bytes(data)
                return {'reviewer':who, 'path':'evidence/doors/'+name, 'sha256':hashlib.sha256(data).hexdigest()}
            with patch.dict(globals(), {'REPO':root}):
                for purpose in purposes:
                    prefix = f"D10-COPY-REVIEW {entry['key']} {entry_digest(entry)}"
                    approve = f'{prefix} APPROVE {purpose}\n'
                    refuse = f'{prefix} REFUSE {purpose}\n'
                    def check(second):
                        entry['reviews'] = [record('one.md', 'Fixture One', approve), record('two.md', 'Fixture Two', second)]
                        validate_reviews(entry, purpose)
                    # Overall guard refusal and other exact scopes cannot withdraw this approval.
                    check(approve + 'Mechanism REFUSED — NOT SAFE TO LAND. Separate copy approval remains.\n')
                    check(approve + f'D10-COPY-REVIEW other:copy {entry_digest(entry)} REFUSE {purpose}\n')
                    check(approve + f"D10-COPY-REVIEW {entry['key']} {'1'*64} REFUSE {purpose}\n")
                    check(approve + f'{prefix} REFUSE {next(p for p in purposes if p != purpose)}\n')
                    for claims in (refuse, approve+refuse, refuse+approve, approve+approve,
                                   approve+f'{prefix} WITHDRAW {purpose}\n',
                                   approve+f'{prefix} UNKNOWN {purpose}\n',
                                   approve+f'{prefix} REFUSE {purpose} unexplained\n',
                                   approve+f'{prefix} REFUSE\n',
                                   approve+f'{prefix} APPROVE unknown-purpose\n'):
                        with self.subTest(purpose=purpose, claims=claims):
                            with self.assertRaises(AssertionError):
                                check(claims)

    def test_every_reported_local_syntax_attack_is_seen(self):
        fixtures = [
            "const words='Unreviewed words.';function V(){return <p>{`${words}`}</p>}",
            "function words(){return 'Unreviewed words.'};function V(){return <p>{`${words()}`}</p>}",
            "const copy={message:'Unreviewed words.'};function V(){return <p>{copy['message']}</p>}",
            "const {msg}={msg:'Unreviewed words.'};function V(){return <p>{msg}</p>}",
            "const copy=['Unreviewed words.'];function V(){return <p>{copy[0]}</p>}",
            "const props={title:'Unreviewed words.'};function V(){return <p {...props}/>}",
            "const msg='Unreviewed words.';function V(){return <p {...{'aria-label':msg}}/>}",
            "function sentence(){return 'Unreviewed words.'};function V(){return <p>{sentence()}</p>}",
            "const copy={nested:{msg:'Unreviewed words.'}};function V(){return <p>{copy.nested.msg}</p>}",
            "const copy={'Unreviewed words.':1};function V(){return <p>{Object.keys(copy)}</p>}",
            "enum Copy { message='Unreviewed words.' };function V(){return <p>{Copy.message}</p>}",
        ]
        _syntax_many([(body, "records") for body in fixtures])
        for body in fixtures:
            with self.subTest(body=body):
                self.assertIn('Unreviewed words.', human_strings(body))
        self.assertIn('चेतावनी', human_strings("function V(){return <p>चेतावनी</p>}"))
        self.assertIn('I', human_strings("function V(){return <p>I</p>}"))
        self.assertIn('&#85;&#110;', human_strings("function V(){return <p>&#85;&#110;</p>}"))

    def test_global_census_cannot_borrow_an_unrelated_entry(self):
        original = source
        appended = original(SHELL) + "\nfunction ExtraSeat(){return <p>no operator signed in</p>}\n"
        seat = copy.deepcopy(next(e for e in catalog() if e['key']=='seat:out'))
        unrelated = copy.deepcopy(next(e for e in catalog() if e['key']=='review:summary'))
        with patch.dict(globals(), {'source':lambda name: appended if name==SHELL else original(name)}):
            # Update this claim so the failure proves per-entry instances,
            # not merely the earlier whole-source digest check.
            seat['source_sha256'] = source_digest(SHELL)
            with self.assertRaisesRegex(AssertionError, 'source instances changed'):
                validate_instances(seat)
            unrelated['scan_units'] += 1
            with self.assertRaisesRegex(AssertionError, 'per-entry occurrence'):
                validate_instances(unrelated)

    def test_reusing_a_machine_value_requires_new_source_context_review(self):
        original = source
        entry = copy.deepcopy(next(e for e in catalog() if e['key']=='machine:consoleshell'))
        changed = original(SHELL) + "\nfunction AddedUse(){return <p>{OIDC_START}</p>}\n"
        # No new literal: the authored-literal count alone is insufficient.
        self.assertEqual(human_strings(original(SHELL)), human_strings(changed))
        with patch.dict(globals(), {'source':lambda name: changed if name==SHELL else original(name)}):
            with self.assertRaisesRegex(AssertionError, 'current surface bytes'):
                validate_instances(entry)

    def test_physical_review_identity_and_source_binding(self):
        entry={'key':'fixture:copy','maker':'Fixture Maker','surface':'Fixture.tsx',
               'source_sha256':'0'*64,'instances':[], 'reviews':[]}
        purpose='classification-and-truthfulness'
        with tempfile.TemporaryDirectory() as tmp:
            root=pathlib.Path(tmp); folder=root/'evidence'/'doors';folder.mkdir(parents=True)
            def body(who, extra=''):
                return ('SYNTHETIC ADVERSARIAL FIXTURE; NOT REVIEW AUTHORITY\n'
                    + f'D10-REVIEWER {who}\n' + extra
                    + f"D10-COPY-REVIEW {entry['key']} {entry_digest(entry)} APPROVE {purpose}\n").encode()
            def ref(name, who, data):
                (folder/name).write_bytes(data)
                return {'reviewer':who,'path':'evidence/doors/'+name,'sha256':hashlib.sha256(data).hexdigest()}
            with patch.dict(globals(),{'REPO':root}):
                entry['reviews']=[ref('one.md','Fixture One',body('Fixture One')),ref('two.md','Fixture Two',body('Fixture Two'))]
                validate_reviews(entry,purpose) # control: two actual files and identities
                original=copy.deepcopy(entry['reviews'])
                entry['reviews'][1]['path']='evidence/doors/./one.md'
                with self.assertRaisesRegex(AssertionError,'canonical spelling'):
                    validate_reviews(entry,purpose)
                entry['reviews']=copy.deepcopy(original)
                (folder/'alias.md').symlink_to(folder/'one.md')
                entry['reviews'][1]['path']='evidence/doors/alias.md'
                with self.assertRaises(OSError):validate_reviews(entry,purpose)
                entry['reviews']=copy.deepcopy(original)
                entry['reviews'][0]=ref('one.md','Fixture One',body('Fixture One','D10-REVIEWER Fixture Two\n'))
                with self.assertRaisesRegex(AssertionError,'exactly one'):
                    validate_reviews(entry,purpose)
                # Same file, same identity under normalized spelling.
                entry['reviews']=[ref('one.md','Fixture One',body('Fixture One')),ref('two.md',' fixture ONE ',body('fixture ONE'))]
                with self.assertRaisesRegex(AssertionError,'two distinct'):
                    validate_reviews(entry,purpose)
                entry['reviews']=[ref('one.md','  FIXTURE MAKER  ',body('FIXTURE MAKER')),original[1]]
                with self.assertRaisesRegex(AssertionError,'maker identity'):
                    validate_reviews(entry,purpose)
                entry['reviews']=[ref('one.md','Fixture One',body('Fixture One')),ref('two.md','Fixture Two',body('Fixture Two'))]
                entry['source_sha256']='1'*64
                with self.assertRaisesRegex(AssertionError,'exact entry and source context'):
                    validate_reviews(entry,purpose)
                with patch('os.open') as opened:
                    for path in ('evidence/doors/DoSsIeR-copy.md','evidence/doors/test.ENV.local','evidence/doors/ANSWERS.md'):
                        with self.assertRaisesRegex(AssertionError,'protected review path'):read_review(path)
                    opened.assert_not_called()
                # A symlinked trusted subdirectory is refused before a read.
                alias=root/'linked';alias.mkdir();(alias/'evidence').symlink_to(root/'evidence')
                with patch.dict(globals(),{'REPO':alias}):
                    with self.assertRaises(OSError):read_review('evidence/doors/one.md')
                os.mkfifo(folder/'pipe.md')
                with self.assertRaisesRegex(AssertionError,'regular file'):
                    read_review('evidence/doors/pipe.md')
                # The physical identity returned for hardlinks is identical.
                os.link(folder/'one.md',folder/'hard.md')
                self.assertEqual(read_review('evidence/doors/one.md')[1],read_review('evidence/doors/hard.md')[1])


if __name__ == "__main__":
    unittest.main()
