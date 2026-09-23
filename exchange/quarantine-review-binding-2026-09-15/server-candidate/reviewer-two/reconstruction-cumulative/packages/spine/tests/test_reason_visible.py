"""A REQUIRED REASON MUST CONTAIN A CHARACTER A HUMAN CAN SEE.

D-078 called the typed reason a *"covenant point, not a validation
nicety"*. Until 2026-08-19 every guard in this repo spelled that law
`if not reason.strip():` (server) and `reason.trim().length > 0`
(console), and **both pass a zero-width character** — U+200B, U+200D and
U+FEFF are Unicode FORMAT characters, not whitespace, so neither routine
sees them. Driven against `bc8f690`, eight console route paths took an
invisible reason:

    route          ZWSP U+200B  ZWJ U+200D  BOM U+FEFF   U+3000  "  "
    readmit        404          404         404          422     422
    withdraw       404          404         404          422     422
    approve        404          404         404          422     422
    reject         404          404         404          422     422
    resolve        404          404         404          422     422
    freeze         200          409         409          422     422
    freeze/lift    200          409         409          422     422
    correction     404          404         404          422     422

24 route×character pairs walked past the guard. The 404s are the bogus id
the driver carried — the REASON was accepted and only the id refused. The
`200` is not a bogus anything: the gravest switch in the product was
thrown and this campus really stopped sending, sealed with a reason that
renders as nothing, into a table that forbids repair.

**THIS FILE IS THE CLASS'S WITNESS, NOT ONE ROUTE'S** (§21 CLASS-EDIT).
One predicate — `packages/spine/reasons.py::has_visible_character` — now
answers the question at every site, so this drives every site: the seven
guard sites in `console_api.py` across their eight route paths, and the
act-level guards behind them that a non-route caller reaches directly.

**TWO SITES ARE NOT DRIVEN HERE AND THE ABSENCE IS DELIBERATE**, not an
oversight: `notify/compose.py::record_approval` and `notify/confession.py`'s
C1b reason still spell the old test, because both files are HELD by another
arc on this tree and an unrelated cure does not get to edit a held file.
Both sit behind a cured route, so no daylight caller reaches them with an
invisible reason; a non-route caller still can. Flagged for the arc that
owns those files. — RETIRED 2026-08-20: the hold is over and both are cured
and driven below.

**THE CLASS WIDENED, 2026-08-20 — IT WAS NEVER ONLY THE REASON.** The first
pass cured the leg the door drove: the REASON. Every one of these acts has a
second leg — the NAME — and a third class sits beside them: the
presence-of-a-secret check that decides whether the machine calls itself
configured. Swept with `ast` rather than by eye, 23 emptiness gates across
13 modules still asked the question with `.strip()` — plus a 24th leg in a
14th module, `notify/freeze.py`'s actor leg, which asked it with nothing at
all (`if not actor_ref`) on the gravest switch in the product. All 24 now
route through the one predicate, and `NoGateMayGoBackToStrip` below makes the
regrowth structurally impossible rather than a thing somebody must remember.

**AND THE STORE SAYS IT TOO, SINCE `0107`.** Until then the law had a server
half and no other: the schema spelled it `btrim(x) <> ''`, which strips ASCII
space and nothing else, so U+200B, U+FEFF, U+00AD and U+3000 all walked into
columns that forbid repair — measured on the shipped chain, including a real
`send_freeze_episodes` row carrying a reason that renders as nothing.
`spine.is_visible_text` is the SQL half of the predicate below and
`db/apply_harness.py` drives every column of the class — ten probes,
ten constraints, each refusing by its own name (three added on the belt
door's BLOCKING-2: the previously-undriven approver_ref and the two
`_reason` twins, isolated behind visible `_by` values).

Hand-run: `SPINE_TEST_WORKER=3703 python3 -m unittest
packages.spine.tests.test_reason_visible -v`.
"""
import ast
import os
import pathlib
import re
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake.damper import readmit_quarantined  # noqa: E402
from packages.spine.notify.compose import (  # noqa: E402
    compose_notice, record_approval)
from packages.spine.notify.confession import (  # noqa: E402
    mint_correction_audience)
from packages.spine.notify.correction import issue_correction  # noqa: E402
from packages.spine.notify.freeze import set_freeze  # noqa: E402
from packages.spine.notify.lifecycle import (  # noqa: E402
    expire_notice, reject_notice, resolve_notice, withdraw_notice)
from packages.spine.notify.restore_reach import (  # noqa: E402
    resolve_restore_reach_task)
from packages.spine.protect import discharge_audience  # noqa: E402
from packages.spine.reasons import has_visible_character  # noqa: E402
from packages.spine.route.apply import override  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
PW = "meridian-sandbox"
SEAT = "dean-rivera"

#: Every one of these renders as NOTHING. The first three are the ones that
#: defeated `.strip()`/`.trim()`; the last two were already refused and are
#: kept so the cure is proven not to have LOST ground.
INVISIBLE = {
    "zero_width_space": "​",
    "zero_width_joiner": "‍",
    "byte_order_mark": "﻿",
    "ideographic_space": "　",
    "two_ascii_spaces": "  ",
    "mixed_invisibles": "﻿​‍　",
    "empty": "",
}

REAL = "the pump repair is confirmed by facilities"
#: **THE FICTIONAL "SECRET" FOR THE KEY-PRESENCE WITNESS.** It is one
#: zero-width space and nothing else — there is no key material here to leak,
#: on purpose: the gate this drives asks only whether the value SHOWS
#: ANYTHING, and a test that pasted a real-looking token to ask that question
#: would be putting a credential shape in the repo to prove a boolean.
FICTIONAL_INVISIBLE_KEY = "\u200b"
#: The operator's words, with an invisible character riding along. This must
#: be ACCEPTED — and stored byte for byte. A guard that quietly deleted
#: characters out of a sentence about to be sealed would be the same false
#: record by a politer route.
VISIBLE_PLUS_INVISIBLE = "the pump repair is confirmed​"


class Predicate(unittest.TestCase):
    """The shared law itself, with no route and no database around it."""

    def test_every_invisible_reason_is_refused(self):
        for name, value in INVISIBLE.items():
            with self.subTest(name):
                self.assertFalse(has_visible_character(value))

    def test_a_real_reason_passes(self):
        self.assertTrue(has_visible_character(REAL))

    def test_a_visible_reason_carrying_an_invisible_still_passes(self):
        """Refuse or accept — never rewrite. The predicate returns a bool
        and touches nothing, so the operator's words reach the seal
        unchanged."""
        self.assertTrue(has_visible_character(VISIBLE_PLUS_INVISIBLE))

    def test_none_is_refused_rather_than_raising(self):
        self.assertFalse(has_visible_character(None))

    def test_the_old_spelling_would_have_passed_three_of_them(self):
        """The defect, pinned. `.strip()` is a WHITESPACE operation and the
        format characters are not whitespace — which is exactly why this
        hole read as closed for as long as it did."""
        for name in ("zero_width_space", "zero_width_joiner",
                     "byte_order_mark", "mixed_invisibles"):
            with self.subTest(name):
                self.assertTrue(INVISIBLE[name].strip())
                self.assertFalse(has_visible_character(INVISIBLE[name]))


#: **THE ACTING-PANEL CENSUS LIVES IN `test_console_design.py`** — ONE
#: definition, shared, never two that can drift (`packages/spine/pii.py` is
#: the precedent). It lives THERE and not here because that module is a pure
#: source scan with no container, no network and no third-party import, and
#: this one imports `psycopg` and fourteen spine modules at module scope:
#: the shared rule must sit on the side that costs the other side nothing.
#: `_mask_noncode` is that module's own lexer, reused rather than re-spelled
#: — comments, strings, template literals and regex literals blanked, so no
#: tooth below can be triggered by a comment that quotes an expression, nor
#: evaded by one that hides in a string.
#: ~~`ACT_PANELS`~~ dropped from this import 2026-08-30 with the count floor
#: that was its only use here: `armed >= len(ACT_PANELS)` is gone, and a name
#: imported for a docstring is a dependency that reads as a dependency.
#: `acting_panels()` is the subject; the list itself is guarded where it
#: lives.
from packages.spine.tests.test_console_design import (  # noqa: E402
    _REASON_STATE, _mask_noncode, acting_panels,
    panel_source as _panel_source)


#: **THE ARMING EDGE, DERIVED FROM THE PLATFORM AND NOT FROM A NAME.**
#: ~~`_ARMING = re.compile(r"^\s*const\s+ready\s*=")`~~ — RETIRED 2026-08-30.
#: A door drove ten escapes past it in one sitting, and the two that say
#: everything are these: `const canSubmit = …` (no law makes the identifier
#: `ready` binding, and `Dispatch.tsx` already renders `disabled={!ready}`
#: from a PROP rather than from a local binding), and
#: `const ready = hasVisibleCharacter(note) || reason.length > 0`, which
#: carried the required substring while arming on an EMPTY reason. A regex
#: on a binding NAME plus a SUBSTRING test is a spelling census twice over.
#:
#: **WHAT ACTUALLY ARMS A CONTROL IS `disabled`.** That is not a house
#: convention anybody may rename — it is the HTML property that decides
#: whether a press reaches a handler, and React passes it through. So the
#: subject is every `disabled={…}` in the panel, resolved BACKWARDS through
#: whatever local bindings feed it, and the prop names that carry arming
#: across this file's own hold components are themselves DERIVED from where
#: `disabled` reads an identifier the block never bound.
_DISABLED = re.compile(r"\bdisabled\s*=\s*\{")
#: **`const` ONLY, AND THAT IS A LANGUAGE GUARANTEE RATHER THAN A HOUSE
#: HABIT.** ~~`(?:const|let|var)`~~ — RETIRED 2026-08-30, driven by a door:
#:
#:     let ready = hasVisibleCharacter(reason) && !sending
#:     if (!sending) ready = true
#:
#: `_BINDING` matched the DECLARATION and nothing else, so the reassignment
#: was invisible and this guard certified a stale value — all four legs
#: GREEN, arming on an empty reason. The cure is not a regex for `ready =`:
#: an assignment and a JSX attribute (`<Hold ready={ready}>`, which this
#: repo really writes) are the same characters, and telling them apart by
#: spacing is the spelling census this file exists to refuse. `const` is the
#: language's own promise that the binding cannot be reassigned. A `let` or
#: `var` is simply not resolved — it stays an opaque atom, so every disjunct
#: carrying it is UNGATED and the act REDS. Fail closed, no third state.
_BINDING = re.compile(r"\bconst\s+(\w+)\s*=(?!=)")
#: **A LINE IS NOT A STATEMENT — the other half of the same door's find.**
#:
#:     const ready = hasVisibleCharacter(reason)
#:         ? true : true
#:
#: `_bindings` read one line and took only `&&`/`||` continuations, so the
#: ternary tail was dropped, the value read as the bare gate, every disjunct
#: looked gated and the control armed ALWAYS — four legs GREEN.
#: `_CONTINUES` is the set of tokens that **cannot begin a JavaScript
#: statement** (so a line opening with one is the previous statement
#: continuing), and `_DANGLES` is the mirror: an operator with nothing after
#: it. Neither is a taste list — between them plus bracket depth they say
#: "this expression is not finished yet", which is a fact about the text.
_CONTINUES = re.compile(r"^\s*(?:&&|\|\||\?\?|\?\.|[?:.,)\]]|[=!<>]=|[*%])")
_DANGLES = re.compile(r"(?:&&|\|\||\?\?|[?:,+\-*/%<>=&|^])\s*$")
_IDENT = re.compile(r"[A-Za-z_$][\w$]*")
#: Top-level component boundaries: this house writes every panel and every
#: act as a `function Name(` or `const Name = (` at column zero.
_BLOCK = re.compile(r"^(?:export\s+(?:default\s+)?)?"
                    r"(?:function\s+(\w+)|const\s+(\w+)\s*=)", re.M)
#: Words that are not identifiers a binding could resolve.
_KEYWORDS = frozenset({"true", "false", "null", "undefined", "typeof",
                       "void", "new", "await", "in", "of", "this"})


def _brace_span(src: str, masked: str, open_at: int) -> str:
    """The text inside the `{…}` at `open_at`, brace-balanced OVER `masked`
    and returned from `src`.

    **IT USED TO FAIL OPEN, AND A GUARD THAT FAILS OPEN IS THE SUBJECT OF
    THIS WHOLE MODULE.** ~~`return src[open_at + 1:]`~~ — RETIRED
    2026-08-30. When the walk ran off the end it handed the caller EVERY
    REMAINING CHARACTER OF THE BLOCK as if that were the expression inside
    the braces, and `arming_edges` then reported an edge carrying whatever
    `hasVisibleCharacter` happened to appear later in the file. Driven at
    this tip on a /tmp copy: one `'{'` inside a string literal, the act's
    gate stripped to `true`, and a `hasVisibleCharacter(reason)` rendered
    further down — the runaway span swallowed it and the panel passed GREEN
    with NOTHING arming on the reason. It raises now: an expression this
    routine cannot read is a RED, never a pass.
    **A MEDIUM, and recorded as one** — reaching it needs a brace no
    balanced source has.

    **AND IT WALKS THE MASKED TEXT**, which is the same defect's other
    face: the old walk counted braces inside strings, template literals and
    comments, so `disabled={label === '{' ? … }` closed the span early and
    lost the gate. `_mask_noncode` keeps offsets and length exactly, so the
    index found in `masked` slices `src`.
    """
    depth = 0
    for i in range(open_at, len(masked)):
        depth += (masked[i] == "{") - (masked[i] == "}")
        if depth == 0:
            return src[open_at + 1:i]
    raise ValueError(
        "unbalanced `{` at offset %d — this guard cannot read the "
        "expression that arms the control here, and an arming expression it "
        "cannot read must never be reported as one it approved:\n%s"
        % (open_at, src[open_at:open_at + 160]))


def blocks(src: str) -> list[tuple[str, str]]:
    """`(component name, source)` for every top-level block in the file.

    **AND IT NEVER RETURNS AN EMPTY LIST FOR A FILE THAT HAS CONTENT — the
    silent-blindness fix.** `_BLOCK` needs a declaration at COLUMN ZERO, so
    a panel whose act is declared inside another scope (the ordinary React
    nested-component shape) or exported anonymously yielded `[]`, every
    caller's loop ran ZERO times, and **no assertion was made about that
    panel at all**. Driven at this tip on a /tmp copy: `Quarantine.tsx`
    indented one space with its gate replaced by `true` gave `blocks=0
    acts=0` and passed **GREEN** on both legs of the arming tooth.

    The fallback is the file itself as one block. That is not a
    consolation prize: `_bindings`, `_DISABLED` and `_REASON_STATE` all work
    over any span, so the nested panel is really SCANNED rather than merely
    reported missing — the lawful reformat stays green and the stripped gate
    reds. Naming the block after the file keeps the failure message able to
    say where it is.

    **WHY NOT PARSE.** `_BLOCK` is a pattern where a parser belongs, and the
    honest answer is that Python's stdlib has no JavaScript parser and this
    module may not grow a dependency to get one. The fallback makes the
    pattern's failure LOUD instead of silent, which is the property that was
    missing; a real parser stays owed.
    """
    masked = _mask_noncode(src)
    starts = [(m.start(), m.group(1) or m.group(2))
              for m in _BLOCK.finditer(masked)]
    if not starts:
        return [("<whole file — no declaration at column zero>", src)]
    out = []
    for k, (at, name) in enumerate(starts):
        end = starts[k + 1][0] if k + 1 < len(starts) else len(src)
        out.append((name, src[at:end]))
    return out


def _resolve(expr: str, bindings: dict[str, str], depth: int = 0) -> str:
    """`expr` with every locally-bound identifier replaced by `(its value)`,
    transitively. Unresolved identifiers are left standing — they are props,
    and `arming_props` turns them into edges of their own."""
    if depth > 4:
        return expr
    def sub(m):
        name = m.group(0)
        if name in bindings:
            return "(" + _resolve(bindings[name], bindings, depth + 1) + ")"
        return name
    return _IDENT.sub(sub, expr)


def _depth(text: str) -> int:
    """Net bracket depth of `text` — masked text, so no quote can lie."""
    return sum(c in "([{" for c in text) - sum(c in ")]}" for c in text)


def _statement(text: str) -> str:
    """`text` up to its first DEPTH-ZERO `;` — one statement, not a line.

    **A THIRD ESCAPE OF THE SAME SPECIES, FOUND HERE RATHER THAN BY A
    DOOR.** `ungated` matches atom TEXT, so an atom that merely CONTAINS the
    predicate reads as gated:

        const ready = true; const q = hasVisibleCharacter(reason)

    The whole line was one binding value, `_parse` made it one opaque atom,
    the substring was present, every disjunct looked gated — **GREEN, and
    the control arms ALWAYS.** Driven at this tip against the module as it
    stood: GREEN. `;` at depth zero ends the statement, which is a fact
    about the language; measured across all six acting panels, cutting there
    changes **0** of today's bindings.
    """
    depth = 0
    for i, c in enumerate(text):
        depth += c in "([{"
        depth -= c in ")]}"
        if c == ";" and depth == 0:
            return text[:i]
    return text


def _dangles(text: str) -> bool:
    """Does `text` end on an operator with nothing after it?

    **A BLANKED LITERAL IS AN OPERAND, and forgetting that over-read six
    bindings when this was first written.** `_mask_noncode` replaces a
    string's contents with spaces, so `n.urgency === 'critical'` arrives as
    `n.urgency ===` followed by blanks — a COMPLETE comparison that reads as
    a dangling `===` the moment the tail is stripped, and the walk then
    swallowed the next statement whole. Driven at this tip before the fix:
    `CaseRoom::Kicker::attn`, `CaseRoom::Delivery::held` and
    `Quarantine::QRow::loud` each ate the statement below them. A run of
    blanks stands for the value it replaced.
    """
    return bool(_DANGLES.search(re.sub(r"\s{2,}", " x ", text)))


def _bindings(block: str) -> dict[str, str]:
    """`name -> expression` for every `const` in one block, read to the END OF
    ITS STATEMENT and dropped entirely if it cannot be read that far.

    **~~ONE LINE PLUS `&&`/`||` CONTINUATIONS~~ — RETIRED 2026-08-30, driven
    by a door, and it is the third axis arriving inside the tooth built for
    the second.** The round before replaced a regex over a binding NAME with
    a parser over a binding VALUE — and then read that value with a
    LINE-BASED REGEX, which is the same defect one layer down. Two escapes,
    each one line of ordinary React, neither in the disclosed set:

        const ready = hasVisibleCharacter(reason)     (i)  value truncated:
            ? true : true                                  reads as the bare
                                                           gate. ARMS ALWAYS.
        let ready = hasVisibleCharacter(reason) && !sending
        if (!sending) ready = true                    (ii) value stale:
                                                           ARMS ON EMPTY.

    Both graded **all four legs GREEN**. `_parse` and `_disjuncts` were
    sound the whole time; what fed them was not.

    (i) is closed by reading the statement rather than the line — see
    `_CONTINUES`/`_DANGLES`. (ii) is closed by `_BINDING` taking `const`
    alone, which is the language's own no-reassignment promise.

    **AND A FOURTH, HUNTED HERE RATHER THAN LEFT FOR A DOOR — `setdefault`
    ANSWERED A SCOPE QUESTION BY TAKING WHICHEVER CAME FIRST IN THE TEXT.**
    `blocks()` splits at column zero, so a nested component sits inside its
    parent's block; two `const ready` in one block text are two DIFFERENT
    bindings in two different scopes, and the retired routine resolved the
    outer name to the inner value:

        function Inner() { const ready = hasVisibleCharacter(reason) ... }
        const ready = true            <- the one `disabled={!ready}` reads

    Driven at this tip against the module as it stood: **GREEN, arming
    always.** A name declared twice in one block is now resolved to NOTHING
    — this routine will not guess which scope a reader meant. Measured
    across all six acting panels, exactly one name is affected today
    (`Quarantine::ReadmitAct::body`) and it arms nothing.

    **AND IT FAILS CLOSED, which is the property both escapes lacked.** A
    value still unbalanced or still dangling when the block runs out is NOT
    RECORDED. The name then stays unresolved, `_resolve` leaves it standing
    as an opaque atom, and every disjunct carrying it is ungated — so an
    expression this routine cannot read to the end REDS instead of being
    approved on its first line. `_brace_span` above chose the same way, for
    the same reason, on the same day.

    **THE VALUES COME FROM THE MASKED TEXT, NOT THE RAW** — kept from the
    retired version because the argument is unchanged. A binding whose
    value carried a string could hand `_parse` below a `&&` or a `||` that
    was never an operator, and an operand split on a quoted operator is the
    same species of error as everything else in this file. Blanking can only
    ever REMOVE content, so it cannot manufacture a gate; the cost is that a
    failure message prints `state ===` where the source says
    `state === 'sending'`, which is a legible price for a parse that is
    about code.
    """
    masked, out, twice = _mask_noncode(block), {}, set()
    mlines = masked.splitlines()
    for i, ml in enumerate(mlines):
        m = _BINDING.search(ml)
        if not m:
            continue
        expr, j = [ml[m.end():]], i + 1
        # `lstrip`, never `strip`: a masked literal at end of line IS the
        # blank run `_dangles` needs to see. Stripping it deletes the
        # operand and turns `state === 'sending'` into a dangling `===`.
        while j < len(mlines):
            probe = " ".join(x.lstrip() for x in expr)
            if not (_depth(probe) > 0 or _dangles(probe)
                    or _CONTINUES.match(mlines[j])):
                break
            expr.append(mlines[j])
            j += 1
        probe = " ".join(x.lstrip() for x in expr)
        if _depth(probe) or _dangles(probe):
            continue          # unreadable to its end -> not certifiable
        name = m.group(1)
        if name in out:
            twice.add(name)   # two `const NAME` here: which one is it?
            continue
        out[name] = _statement(" ".join(x.strip() for x in expr))
    for name in twice:
        del out[name]
    return out


def arming_props(src: str) -> dict[str, dict[str, str]]:
    """`component -> {prop name: the `disabled={…}` expression reading it}`.

    Derived: an identifier that a block's `disabled={…}` uses and that the
    block never binds is a prop, and every `<Component … prop={E}>` in this
    file is therefore an arming edge carrying `E`. Nothing here types the
    word `ready`; the file says which word it uses.

    **AND IT CARRIES THE CONSUMER'S EXPRESSION, NOT JUST THE NAME**, because
    the name alone does not say the POLARITY. `<Hold ready={E}>` arms on `E`
    only because `Hold` writes `disabled={!ready}`; a hold component writing
    `disabled={busy}` would arm on `!E` with the identical edge shape. The
    expression is substituted back at the edge (`arming_edges`) so the
    polarity is read off the consumer instead of assumed from the word.
    Two `disabled` sites reading the same prop keep the first — named, not
    hidden: no component in this repo has two.
    """
    out: dict[str, dict[str, str]] = {}
    for name, body in blocks(src):
        masked = _mask_noncode(body)
        bound, props = _bindings(body), {}
        for m in _DISABLED.finditer(masked):
            expr = _brace_span(body, masked, m.end() - 1)
            for ident in _IDENT.findall(expr):
                if ident not in bound and ident not in _KEYWORDS:
                    props.setdefault(ident, expr)
        if props:
            out[name] = props
    return out


def arming_edges(src: str, block: str) -> list[str]:
    """Every condition a control in `block` is **ARMED** under, resolved —
    the `disabled={…}` written here, plus every `<Hold … prop={…}>` this
    file's own hold components read their `disabled` from.

    **ARMED, NOT `disabled` — THE POLARITY IS DONE HERE AND NOT GUESSED
    LATER.** ~~The caller stripped leading `!`s off whatever the edge said
    and called what was left the arming condition.~~ RETIRED 2026-08-30.
    That was polarity by erasure: it read `disabled={!ready}` and
    `<Hold ready={ready}>` as the same claim, which they are, but it read
    `disabled={draft ? false : !ready}` as its own opposite, and a door
    walked a control through that arms whenever `draft` is true. A control
    is armed when its `disabled` expression is FALSE. That is one `!`, put
    here, once, and every negation below is then a real negation the
    structure can reason about.
    """
    bound, edges = _bindings(block), []
    masked = _mask_noncode(block)
    for m in _DISABLED.finditer(masked):
        edges.append("!(" + _brace_span(block, masked, m.end() - 1) + ")")
    for props in arming_props(src).values():
        for prop, disabled_expr in props.items():
            for m in re.finditer(r"\b%s\s*=\s*\{" % re.escape(prop), masked):
                carried = _brace_span(block, masked, m.end() - 1)
                edges.append("!(" + _resolve(disabled_expr,
                                             {prop: carried}) + ")")
    return [" ".join(_resolve(e, bound).split()) for e in edges]


#: **THE OPERAND STRUCTURE, BECAUSE A SPLIT COULD NOT DO IT.**
#:
#: ~~`_armed_when` + `_or_operands`: strip the wrapping `!`s and parens, then
#: split what is left on its depth-ZERO `||`.~~ RETIRED 2026-08-30, and
#: retired on a structural argument rather than on a missed case. A door put
#: it exactly: **`A && (draft || pending)` (lawful) and `(A || draft) &&
#: !sending` (an escape) are INDISTINGUISHABLE to a depth-zero split.** Both
#: have their `||` one paren deep; `_closes_at_end` strips only a paren that
#: wraps the WHOLE expression, so in both cases the split returned ONE
#: operand containing the predicate and both passed. Deepening the split
#: cannot separate them either — it would red the lawful one. The
#: information that tells them apart is not where the `||` sits, it is what
#: the `&&` and the `||` are operands OF.
#:
#: So the expression is PARSED — `!`, `&&`, `||`, parentheses and `? :`,
#: over atoms this module deliberately does not look inside — and put in
#: DISJUNCTIVE NORMAL FORM. The law then states itself in one line: **the
#: control is armed only when the reason is visible IFF every disjunct of
#: its armed condition contains the gate.**
#:
#:     A && (draft || pending)     -> [A,draft] [A,pending]      GREEN
#:     (A || draft) && !sending    -> [A,!S]    [draft,!S]       RED
#:     !S && (draft || A)          -> [!S,draft] [!S,A]          RED
#:     draft ? false : !ready      -> a disjunct with no A at all RED
#:
#: **TWO CEILINGS, NAMED — AND THE FIRST ONE IS ORDINARY, NOT EXOTIC.**
#: ~~`negate(hasVisibleCharacter(reason))`~~ was the example here until
#: 2026-08-30, and it flattered the ceiling: nobody writes `negate()`. The
#: honest example is **`useMemo`, which is the standard React idiom for
#: exactly this gate.** `atom()` stops looking at bracket depth zero, so a
#: disjunction carried INSIDE brackets is invisible and the whole call reads
#: as one atom containing the gate's spelling. Six one-line shapes, all
#: driven at this tip against the real pipeline, all four legs GREEN before
#: the `|` rule below:
#:
#:     useMemo(() => hasVisibleCharacter(reason) || draft, [reason, draft])
#:     Boolean(hasVisibleCharacter(reason) || draft)
#:     (hasVisibleCharacter(reason), true)          <- ARMS ALWAYS
#:     [hasVisibleCharacter(reason), true][pick]    <- ARMS ON `pick`
#:     const check = () => …|| draft; const ready = check()
#:     draft | hasVisibleCharacter(reason)          <- ONE CHARACTER from `||`
#:
#: (`??`, destructuring, an optional call and a ternary gated on the
#: CONDITION only all fail CLOSED — driven, all four RED.)
#:
#: **THE `|` RULE, TAKEN BECAUSE IT IS ONE LINE AND FAIL-CLOSED.** An atom
#: only counts as carrying the gate if what SURROUNDS the gate inside it
#: holds no `|`. That reds four of the six — `useMemo`, `Boolean`, the arrow
#: indirection and the single `|` — and it cannot invent a GREEN, because it
#: only ever REMOVES a certification. Measured before shipping, exactly as a
#: widening must be: **50 atoms across every arming edge in `web/src`, 0
#: carry the gate beside a `|`,** so it reds nothing lawful today. A lawful
#: `useMemo(() => hasVisibleCharacter(reason) && !sending, [reason])` stays
#: GREEN — it has no `|` — which is the shape that made the comma too broad
#: to use: the deps array puts a comma in every lawful `useMemo`.
#:
#: **~~SO TWO OF THE SIX SURVIVE, AND THEY ARE THE TWO THAT ARM ALWAYS.~~
#: STRUCK 2026-08-30 — A CLOSED ACCOUNTING OF AN OPEN CLASS.** The `|`
#: arithmetic above is exact, the two it names do survive, and both
#: decisions it records were right. What was wrong is the SHAPE of the
#: sentence: a count implies the survivors are countable, and they are not.
#: Driven at this tip through `ungated()`, ten shapes GREEN — the two named
#: and EIGHT MORE, not one of them carrying a `|`:
#:
#:     Boolean(draft ? true : gate)               \
#:     useMemo(() => draft ? true : gate, deps)    |
#:     [draft, gate].some(Boolean)                 |  arm whenever `draft`
#:     Math.max(Number(draft), Number(gate)) > 0   |
#:     `${gate}${draft}`.includes('true')         /
#:     maybe?.(gate)                              arms on whatever it does
#:     Boolean(!gate)                             ARM ONLY WHEN THE REASON
#:     useMemo(() => !gate, [reason])             IS EMPTY
#:
#: **AND THE LAST TWO ARE WORSE THAN EITHER DISCLOSED SURVIVOR.** They do
#: not arm too often; they arm on the EXACT NEGATION of this file's whole
#: subject — the control is live precisely while the reason is invisible —
#: and the guard certifies them as gated.
#:
#: **AND A FOURTEENTH, FOUND 2026-08-31, WORSE THAN BOTH OF THOSE:**
#: `useCallback(() => hasVisibleCharacter(reason), [reason])`. From React's
#: own source — `mountCallback`/`updateCallback` each `return callback`
#: where `mountMemo` returns `nextCreate()` — the binding is a FUNCTION,
#: always truthy, `!ready` always false, **the control ARMED ALWAYS**, and
#: the `|` rule GREENS it. No `useCallback` in `web/src` is a gate today.
#:
#: **SO THE CEILING IS A CLASS AND IS NAMED AS ONE: any expression that can
#: go truthy WITHOUT the gate, inside brackets `_parse` does not look into,
#: spelling no `|` while it does it** — not a list anybody can finish.
#: `_OPAQUE_ALT` removes exactly ONE spelling from it, the disjunction, the
#: one member recognisable without reading the atom. **AND IT DOES NOT CLOSE
#: BY WIDENING THE PATTERN:** `,` reds every lawful `useMemo`, whose deps
#: array puts one in each. DNF is syntactic too, so a contradictory disjunct
#: (`!draft && draft`) reads as ungated — neither shape exists in this repo.
#:
#: **AND THE PARSER THAT WOULD CLOSE IT CANNOT RUN HERE**, on ONE leg: the
#: `gates` job's five steps carry no `setup-node` and no `npm ci`,
#: `web/.gitignore:1` is `node_modules/`, and `git ls-files web/node_modules`
#: returns 0 — so no parser, babel or the DECLARED `typescript`, is on disk
#: when this shard runs. **A guard that cannot fire in CI is an ABSENT one**,
#: and skip-if-absent is F62 by this repo's own ruling — `test_section22_seal`
#: T6, *"a skip that always skips is the silent pass this whole repair exists
#: to kill."* The debt `blocks()` records stays owed; node lives in vitest.

#: Atom text carrying a DISJUNCTION `_parse` could not see into — ONE
#: SPELLING out of the open class the ceiling note names, not the ceiling.
_OPAQUE_ALT = re.compile(r"\|")
_TERNARY_SAFE = ("?.", "??")


def _parse(expr: str):
    """`expr` as a boolean tree over OPAQUE atoms: `('atom', text)`,
    `('!', x)`, `('&&', x, y)`, `('||', x, y)`, `('?:', c, t, f)`."""
    pos = 0

    def ws():
        nonlocal pos
        while pos < len(expr) and expr[pos].isspace():
            pos += 1

    def atom():
        nonlocal pos
        start, depth = pos, 0
        while pos < len(expr):
            c = expr[pos]
            if c in "([{":
                depth += 1
            elif c in ")]}":
                if depth == 0:
                    break
                depth -= 1
            elif depth == 0:
                if expr.startswith("&&", pos) or expr.startswith("||", pos):
                    break
                if c == "?" and expr[pos:pos + 2] not in _TERNARY_SAFE:
                    break
                if c == ":":
                    break
            pos += 1
        return ("atom", expr[start:pos].strip())

    def unary():
        nonlocal pos
        ws()
        if expr.startswith("!", pos) and expr[pos:pos + 2] != "!=":
            pos += 1
            return ("!", unary())
        if expr.startswith("(", pos):
            save = pos
            pos += 1
            node = cond()
            ws()
            if expr.startswith(")", pos):
                pos += 1
                ws()
                # A parenthesised BOOLEAN group only if a boolean boundary
                # follows it. `(a || b).length > 0` is an atom, not a group.
                if (pos >= len(expr) or expr.startswith(("&&", "||", ")"), pos)
                        or expr[pos] in "?:"):
                    return node
            pos = save
        return atom()

    def andx():
        nonlocal pos
        node = unary()
        while True:
            ws()
            if not expr.startswith("&&", pos):
                return node
            pos += 2
            node = ("&&", node, unary())

    def orx():
        nonlocal pos
        node = andx()
        while True:
            ws()
            if not expr.startswith("||", pos):
                return node
            pos += 2
            node = ("||", node, andx())

    def cond():
        nonlocal pos
        node = orx()
        ws()
        if expr.startswith("?", pos) and expr[pos:pos + 2] not in _TERNARY_SAFE:
            pos += 1
            yes = cond()
            ws()
            if expr.startswith(":", pos):
                pos += 1
            return ("?:", node, yes, cond())
        return node

    return cond()


def _disjuncts(node, negate: bool = False) -> list[list[tuple[bool, str]]]:
    """`node` in DNF: a list of conjunctions, each a list of
    `(is_positive, atom text)`. `negate` pushes `!` inward (De Morgan)."""
    kind = node[0]
    if kind == "atom":
        return [[(not negate, node[1])]]
    if kind == "!":
        return _disjuncts(node[1], not negate)
    if kind == "?:":
        _, c, yes, no = node
        return _disjuncts(("||", ("&&", c, yes), ("&&", ("!", c), no)), negate)
    left, right = _disjuncts(node[1], negate), _disjuncts(node[2], negate)
    out = ([x + y for x in left for y in right]
           if (kind == "&&") != negate else left + right)
    if len(out) > 64:
        raise ValueError("this arming expression has more than 64 disjuncts; "
                         "this guard will not report an opinion it cannot "
                         "compute")
    return out


def _tight(text: str) -> str:
    return "".join(text.split())


def ungated(expr: str, reason: str) -> list[str]:
    """The disjuncts of `expr` that do NOT run through
    `hasVisibleCharacter(reason)` — empty means the control is armed only
    when THAT reason is visible."""
    want = _tight("hasVisibleCharacter(%s)" % reason)
    bad = []
    for conj in _disjuncts(_parse(expr)):
        if not any(pos and want in _tight(atom)
                   and not _OPAQUE_ALT.search(_tight(atom).replace(want, ""))
                   for pos, atom in conj):
            bad.append(" && ".join(("" if pos else "!") + atom
                                   for pos, atom in conj))
    return bad


#: **WHAT THE ACT PUTS ON THE WIRE AS ITS `reason`.** An object-literal
#: property named `reason` — `{ reason }`, `{ reason: note }`,
#: `{ assignee_ref: …, ack_minutes: …, reason }` — read off the MASKED
#: block so no comment or string can forge one.
#:
#: **THIS IS THE ARGUMENT, AND THE ARGUMENT IS THE WHOLE POINT.** A door
#: walked `const ready = hasVisibleCharacter(note) && !sending` past both
#: legs of this tooth while the panel went on posting `{ reason }`: leg one
#: forbids only OTHER TESTS OF `reason`, and `hasVisibleCharacter(note)` is
#: not one; leg two asked only whether the SUBSTRING `hasVisibleCharacter`
#: appeared in the edge, and it did. **Neither leg asked what the predicate
#: was applied to** — and leg two's substring test was the very instrument
#: this file condemns two screens up as *"a spelling census twice over"*.
#: One identifier from shipped code, arming a submit the server 422s.
#:
#: **THE CEILING, NAMED:** this reads every `reason` property in the act
#: block, not provably the fetch payload, so an object literal carrying a
#: `reason` key that never reaches the wire would be accepted as the sent
#: reason. Proving the payload needs the call graph through this file's own
#: `post()` helper, which is a name; the property is a shape.
_SENT_REASON = re.compile(r"[{,]\s*reason\s*(?::\s*([^,}]+?))?\s*(?=[,}])")


def sent_reasons(block: str) -> set[str]:
    return {" ".join((m.group(1) or "reason").split())
            for m in _SENT_REASON.finditer(_mask_noncode(block))}


#: **THE REASON MAY BE TESTED ONLY THROUGH THE PREDICATE.** Any of these on
#: the reason binding is a second, private spelling of the law the server
#: keeps — which is how the two halves drifted in the first place.
#: `(?<![\w.$])` is load-bearing: `posture.reason && …` on the shell is a
#: READ of the send-posture's stored reason for rendering, not a test of the
#: operator's own binding, and a bare `\breason` matches inside it.
_R = r"(?<![\w.$])reason\b"
_OTHER_TEST = re.compile(
    r"(?:!\s*" + _R
    + r"|" + _R + r"\s*(?:\.length|\.trim|\.replace|\?\.|===|!==|==|!=|\?)"
    + r"|\bBoolean\s*\(\s*reason\s*\)"
    + r"|" + _R + r"\s*(?:&&|\|\|))")


class ConsoleGateIsShared(unittest.TestCase):
    """The console's button must not arm where the server would refuse.

    A per-panel `reason.trim()` is how the two halves drifted in the first
    place, so the class edit is pinned STRUCTURALLY: no acting panel may
    grow its own spelling of this law back.
    """

    def test_no_panel_gates_on_trim(self):
        """**THE LEXICAL BELT, AND ITS LIMITS ARE THE POINT OF THIS
        DOCSTRING.** It forbids ONE SPELLING — the substring
        `reason.trim()` — and one spelling is not the law.

        Driven 2026-08-30, one file, one run, one spelling apart: a new
        acting panel arming on `reason.trim().length > 0` is caught here;
        the SAME panel arming on `reason.length > 0` gave `Ran 2 tests ·
        OK`, armed on a reason the server refuses. That is what a denylist
        of known-bad spellings buys, and `reason.ts` already wrote the
        sentence this deserves about its own predicate: *"Not a denylist of
        known-bad characters — a denylist is only as current as whoever
        last remembered to extend it."*

        **SO THE LAW MOVED TO THE ARMING SITE**, one test down, where it is
        an ALLOWLIST — every `const ready = …` must ROUTE THROUGH the shared
        predicate, whatever the hand reaching for it would have spelled.
        This check stays as the belt for a gate written OUTSIDE a `ready`
        binding, and it stays scoped to the one spelling that actually
        happened in this repo rather than growing into a spelling census
        that would need extending forever.

        **AND IT SCANS COMMENTS.** `read_text()` is the whole file, so this
        can be triggered by PROSE — a comment quoting the defect reds — and
        evaded by code that spells it any other way. Test files are exempt
        BY NAME for exactly that reason: the witnesses quote
        `reason.trim()` to pin the defect they exist for, and a guard that
        forbade naming it would push the documentation out of the repo to
        stay green. What may not carry it is a SURFACE.
        """
        web = pathlib.Path(__file__).resolve().parents[3] / "web" / "src"
        offenders = [str(p.relative_to(web)) for p in web.rglob("*.tsx")
                     if not p.name.endswith(".test.tsx")
                     and "reason.trim()" in p.read_text()]
        self.assertEqual(offenders, [])

    def test_the_REASON_is_never_TESTED_except_through_the_predicate(self):
        """**THE PROPERTY TOOTH, LEG ONE — and it is keyed on the REASON,
        not on any binding name.**

        The law is not *"do not spell it `trim`"* and it is not *"the line
        beginning `const ready` must contain the predicate"*. It is: **the
        console decides whether this reason may be sent by asking the ONE
        question the server asks, and by asking no other.** So this reads
        every acting panel whole — comments, strings and template literals
        blanked by the shared lexer — and refuses any OTHER test of the
        reason binding at all.

        That is what kills the door's escape a substring check could never
        see: `const ready = hasVisibleCharacter(note) || reason.length > 0`
        CONTAINS the predicate and arms on an EMPTY reason. `reason.length`
        is here regardless of what surrounds it, and regardless of what the
        binding it feeds is called.
        """
        for panel in acting_panels():
            code = _mask_noncode(_panel_source(panel))
            for m in _OTHER_TEST.finditer(code):
                line = code[:m.start()].count("\n") + 1
                with self.subTest(panel=panel, line=line):
                    self.fail(
                        f"{panel}:{line} tests the operator's reason with "
                        f"{m.group(0).strip()!r} instead of "
                        "`hasVisibleCharacter(reason)`. Every private "
                        "spelling of this law is a second law that can "
                        "disagree with the server's — U+200B passes "
                        "`.length > 0`, `.trim()`, `!reason` and `reason "
                        "!== ''` alike, and the server refuses it. Ask the "
                        "shared predicate, or do not ask")

    def test_every_control_that_ARMS_an_act_routes_through_the_gate(self):
        """**THE PROPERTY TOOTH, LEG TWO — what arms the submit control,
        however it is spelled and wherever it is bound.**

        ~~Read the line `const ready = …` and require the substring.~~ —
        RETIRED 2026-08-30, driven with ten escapes. `ready` is a house
        habit no law makes binding; `Dispatch.tsx` and `Holds.tsx` already
        arm through a PROP of that name on a local hold component, which the
        retired regex could not follow; and a substring is satisfied by a
        predicate sitting beside an unguarded disjunct.

        **`disabled` IS THE PROPERTY.** It is not a convention anybody may
        rename — it is what decides whether a press reaches a handler. So
        the subject is every `disabled={…}` in the panel, resolved backwards
        through the block's own bindings; and where a block's `disabled`
        reads an identifier the block never bound, that identifier IS a prop
        and every `prop={…}` in this file becomes an edge of its own. The
        word `ready` is nowhere below: the file says which word it uses.

        **ONE THING IS REQUIRED OF EVERY ACT THAT COLLECTS A REASON, and it
        is a claim about the OPERAND STRUCTURE and the ARGUMENT, not about
        spelling:** some control in it must be armed under a condition
        every disjunct of which runs through `hasVisibleCharacter` applied
        to **the binding the act actually posts as its reason**
        (`sent_reasons`). See `_parse` for why a split could not say that
        and `_SENT_REASON` for why the argument had to be named.

        **THE CEILING, NAMED:** a block may still carry a second submit
        armed on nothing, and a gate written only inside the submit handler
        with the control never disabled is out of reach of any check that
        is not a TypeScript parser. `test_no_panel_gates_on_trim` remains
        the belt for the one such shape this repo has produced.

        **AND THE WITNESS IS PER PANEL NOW, WITH NO NUMBER IN IT.**
        ~~`armed >= len(ACT_PANELS)`~~ — RETIRED 2026-08-30. Eight gated
        controls against a floor of six is 25% of slack, and a door drove
        two whole panels out of the scan under it: `blocks()` returned `[]`
        for a panel not declared at column zero, the loop ran zero times,
        the count fell 8 → 6 and the floor held. The file's own sentence
        convicts it — *"a hand-typed number with slack in it is a declared
        census wearing a comparison operator"*. Every declared acting panel
        must now yield at least one act, and every act at least one gated
        control; there is nothing left to be short of.
        """
        for panel in acting_panels():
            src = _panel_source(panel)
            acts = 0
            for name, body in blocks(src):
                if not _REASON_STATE.search(_mask_noncode(body)):
                    continue          # an act that collects no reason
                acts += 1
                edges = arming_edges(src, body)
                sent = sent_reasons(body)
                with self.subTest(panel=panel, act=name):
                    self.assertTrue(
                        sent,
                        f"{panel}::{name} collects an operator's typed "
                        "reason and this guard cannot see it go anywhere: "
                        "no object literal in the act carries a `reason` "
                        "property. Either the act sends no reason, or it "
                        "sends one in a shape this tooth cannot read — and "
                        "it will not certify a gate whose subject it cannot "
                        "name")
                    passes = {r: [e for e in edges if not ungated(e, r)]
                              for r in sorted(sent)}
                    # **`all`, NOT `any` — THE reason, not A reason.**
                    # ~~`any(passes.values())`~~ RETIRED 2026-08-30, driven
                    # by a door. With `any`, a block naming two reasons
                    # passed on whichever one happened to be gated: a decoy
                    # `const decoy = { reason: note }` with the gate on
                    # `note`, while the wire carried `{ reason }`, graded
                    # GREEN. The existential turned a named false-RED
                    # ceiling into a FALSE GREEN on this arc's headline
                    # defect. Every reason this act puts on the wire must be
                    # gated, because this tooth cannot say which one the
                    # fetch takes — `_SENT_REASON` names that ceiling — and
                    # a guard that cannot tell them apart must require all
                    # of them, never pick the flattering one.
                    self.assertTrue(
                        all(passes.values()),
                        f"{panel}::{name} posts {sorted(sent)} as its "
                        "reason and at least one of those is NOT gated: "
                        "ungated reasons "
                        f"{sorted(r for r, v in passes.items() if not v)}. "
                        "Nothing that arms a control in this act is armed "
                        "only when that reason is visible. Arming "
                        "conditions seen: "
                        + (" | ".join(
                            f"{e!r} — ungated: {ungated(e, sorted(sent)[0])}"
                            for e in edges) or "(none at all)")
                        + ". The server refuses a reason with no visible "
                        "character. A predicate applied to some OTHER "
                        "binding, or sitting beside an unguarded `||`, or "
                        "reachable only down one arm of a ternary, is not a "
                        "gate — it is a control that arms where the server "
                        "refuses, which is the drift this whole module "
                        "exists for")
            # A panel that yields no ACT passes exactly like one that does.
            with self.subTest(panel=panel):
                self.assertTrue(
                    acts,
                    f"{panel} is a declared acting panel and this scan found "
                    "no act in it at all — no block carrying the house's "
                    "reason-state marker. Either the block splitter has gone "
                    "blind to how this file is written, or the panel stopped "
                    "collecting a reason and its name must leave ACT_PANELS "
                    "in the same commit. Silence here is the whole defect: "
                    "every assertion above is made INSIDE this loop")

    def test_every_acting_panel_imports_the_shared_gate(self):
        """**THE SUBJECT IS `test_console_design.ACT_PANELS`** — keyed on
        file identity, with the derivation checking it in both directions
        there. ~~`("Quarantine.tsx", "CaseRoom.tsx", "ConsoleShell.tsx",
        "Escalations.tsx")`~~ — RETIRED 2026-08-30: that tuple was complete
        the day it was typed (2026-08-19) and stopped being complete on
        2026-08-29 (`Dispatch.tsx`) and 2026-08-30 (`Holds.tsx`).

        ~~And then the census became the derivation alone, which a
        one-token reformat could shrink.~~ — also retired, the same day, by
        a door that drove it. The list is the census and the derivation
        guards the list; the two directions live in `test_console_design.py`
        beside the list itself.

        ============================================================
        **LEDGER · THE BINDING DEFEAT OF THE TWO `assertIn`s BELOW.**
        Ruled NOT A FATAL and LANDING AS OWED (door, 2026-08-30). Recorded
        in full because an owed defect that is not written down is an
        undisclosed one.
        ============================================================

        **(a) THE DEFECT, AND ITS FOUR-LEG DRIVE.** The two assertions below
        ask whether two STRINGS appear in a panel's source. Delete the real
        import; keep `from './reason'` alive in a COMMENT; declare a private
        `function hasVisibleCharacter(s) { return s.length > 0 }`. Driven at
        this tip against the module AS CURED THIS ROUND, all four legs of
        this class, in memory, nothing written: `test_no_panel_gates_on_trim`
        GREEN · `test_the_REASON_is_never_TESTED_except_through_the_predicate`
        GREEN · `test_every_control_that_ARMS_an_act_routes_through_the_gate`
        GREEN · this test GREEN. A lawful control panel passes all four too,
        so the legs are not simply inert. `'\u200b'.length > 0` is true, so
        that panel arms a submit the server answers with a 422.

        **THIS ROUND'S CURES DID NOT CLOSE IT AND DID NOT TRY.** `_bindings`
        now reads a statement rather than a line, takes `const` only, and
        refuses a doubly-declared name; `all` replaced `any`. Not one of
        those asks what an identifier REFERS to, which is the whole defect
        here. Driven, not assumed: the four GREENs above are from the cured
        module.

        **(b) THE ARMING TOOTH IS COMPLICIT, NOT MERELY SILENT.** `ungated`
        decides an atom is the gate by TEXT — `want in _tight(atom)`. It
        never asks what the identifier `hasVisibleCharacter` is BOUND to, so
        a private function of that name reads exactly like the shared
        predicate. The tooth built to stop a spelling census is itself
        deciding on a spelling, one layer in.

        **(c) BLAST RADIUS.** Any one of the six acting panels, one edit
        each, independently. **No live instance exists:** verified
        2026-08-30 at this tip — all six of `CaseRoom.tsx`,
        `ConsoleShell.tsx`, `Dispatch.tsx`, `Escalations.tsx`, `Holds.tsx`,
        `Quarantine.tsx` carry the real structural import and none declares
        a local `hasVisibleCharacter`; no other console surface names the
        predicate at all. The pair is verbatim at `4f4da5e`, and the round
        that touched it changed only the SUBJECT (a four-name tuple to
        `acting_panels()`, 4 -> 6), which is strictly a widening. A residual
        is not a regression.

        **(d) THE CURE SHAPE.** Assert the import STRUCTURALLY — a real
        `import { … hasVisibleCharacter … } from './reason'` — **and** that
        the panel declares no local binding of that name. Both halves are
        needed: the first alone is satisfied while a shadowing local
        declaration takes over the call site.

        **(e) AND THE CHEAP BELT IS NOT CHEAP — the door's correction, which
        I drove rather than accepted.** `_mask_noncode` blanks STRING
        LITERALS, and `'./reason'` is a string literal. Measured at this tip,
        one line each: a token living only in a `//` or `/* */` comment is
        GONE after masking (so masking really does close the comment half),
        but `from './reason'` is **also gone from the LAWFUL import** —
        asserting it over masked text would red every honest panel. The
        private declaration survives masking as ordinary code, which is
        precisely why a name-token test cannot tell it from the import.
        **Two regexes, not one token.** That is why this is owed rather than
        done in the same breath as the rest.
        """
        for panel in acting_panels():
            with self.subTest(panel):
                text = _panel_source(panel)
                # OWED, and the ledger above says exactly what these two
                # cannot do. They are kept verbatim from `4f4da5e` on the
                # campaign's own standard — a residual is not a regression,
                # and a cure written in the same breath as five others is
                # how an undriven regex ships.
                self.assertIn("hasVisibleCharacter", text)
                self.assertIn("from './reason'", text)


class Acts(unittest.TestCase):
    """THE UN-BYPASSABLE LAYER — the acts a non-route caller reaches.

    Each guard runs before the act opens a transaction, so a bogus id is
    enough: what is being measured is whether the REASON is refused, and a
    reason that got through would fail later on the id instead.
    """

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _acts(self, reason):
        u = str(uuid.uuid4())
        return {
            # _end_notice's shared guard: resolve · expire · withdraw ·
            # reject · withdraw_approved all route through it.
            "resolve_notice": lambda: resolve_notice(
                self.conn, tenant_id=T1, notice_id=u, actor_ref=SEAT,
                reason=reason),
            "reject_notice": lambda: reject_notice(
                self.conn, tenant_id=T1, notice_id=u, actor_ref=SEAT,
                reason=reason),
            "expire_notice": lambda: expire_notice(
                self.conn, tenant_id=T1, notice_id=u, actor_ref=SEAT,
                reason=reason),
            "withdraw_notice": lambda: withdraw_notice(
                self.conn, tenant_id=T1, notice_id=u, actor_ref=SEAT,
                reason=reason),
            "readmit_quarantined": lambda: readmit_quarantined(
                self.conn, tenant_id=T1, quarantine_id=u,
                operator_ref=SEAT, reason=reason),
            "resolve_restore_reach_task": lambda: resolve_restore_reach_task(
                self.conn, tenant_id=T1, task_id=u, resolver_ref=SEAT,
                reason=reason),
            "issue_correction": lambda: issue_correction(
                self.conn, tenant_id=T1, card_id=u, corrects_event_id=u,
                reason=reason, actor_ref=SEAT),
            "set_freeze": lambda: set_freeze(
                self.conn, actor_ref=SEAT, reason=reason, frozen=True,
                tenant_id=T1),
            "override": lambda: override(
                self.conn, tenant_id=T1, card_id=u, owner_ref=SEAT,
                reason=reason, actor_ref=SEAT),
            # HELD BY ANOTHER ARC UNTIL 2026-08-20, now cured and driven:
            # §5.6's own sentence — "an approval with no reason is a
            # signature with nothing above it".
            "record_approval": lambda: record_approval(
                self.conn, tenant_id=T1, notice_id=u, approver_ref=SEAT,
                reason=reason),
            # THE DISCHARGE LAW's one act (THE LAST MILE, 2026-08-30) — the
            # newest reason-taking store writer, and the gravest: it ends
            # PEOPLE'S CLAIM ON BEING TOLD, so an unexplained one is a campus
            # deciding anonymously that it owed someone nothing.
            "discharge_audience": lambda: discharge_audience(
                self.conn, tenant_id=T1, card_id=u, audience_idx=0,
                actor_ref=SEAT, reason=reason),
        }

    def _named_acts(self, ref):
        """THE OTHER LEG. Every act above also carries a NAME, and the name
        was guarded by `.strip()` (or, in `set_freeze`, by nothing) while its
        reason was already cured. An act signed by an invisible name is the
        same false record as one explained by an invisible reason."""
        u = str(uuid.uuid4())
        return {
            "resolve_notice": lambda: resolve_notice(
                self.conn, tenant_id=T1, notice_id=u, actor_ref=ref,
                reason=REAL),
            "withdraw_notice": lambda: withdraw_notice(
                self.conn, tenant_id=T1, notice_id=u, actor_ref=ref,
                reason=REAL),
            "readmit_quarantined": lambda: readmit_quarantined(
                self.conn, tenant_id=T1, quarantine_id=u,
                operator_ref=ref, reason=REAL),
            "resolve_restore_reach_task": lambda: resolve_restore_reach_task(
                self.conn, tenant_id=T1, task_id=u, resolver_ref=ref,
                reason=REAL),
            "issue_correction": lambda: issue_correction(
                self.conn, tenant_id=T1, card_id=u, corrects_event_id=u,
                reason=REAL, actor_ref=ref),
            "set_freeze": lambda: set_freeze(
                self.conn, actor_ref=ref, reason=REAL, frozen=True,
                tenant_id=T1),
            "override": lambda: override(
                self.conn, tenant_id=T1, card_id=u, owner_ref=SEAT,
                reason=REAL, actor_ref=ref),
            "record_approval": lambda: record_approval(
                self.conn, tenant_id=T1, notice_id=u, approver_ref=ref,
                reason=REAL),
            "compose_notice": lambda: compose_notice(
                self.conn, tenant_id=T1, card_id=u, audience_idx=0,
                owner_ref=ref, entities=["space:aspen-hall"]),
            "discharge_audience": lambda: discharge_audience(
                self.conn, tenant_id=T1, card_id=u, audience_idx=0,
                actor_ref=ref, reason=REAL),
        }

    def test_every_act_refuses_an_invisible_reason(self):
        for act in self._acts(REAL):
            for name, value in INVISIBLE.items():
                with self.subTest(act=act, char=name):
                    with self.assertRaises(ValueError):
                        self._acts(value)[act]()

    #: THE REFUSAL EACH NAME GUARD OWES, so this can never become an EMPTY
    #: WITNESS (the apply harness's own discipline, borrowed): a name that
    #: got past its guard would go on to fail on the bogus id, which is also
    #: a `ValueError` — matching the TYPE alone would have called that a
    #: pass. Each fragment below appears in exactly one guard's sentence.
    NAME_REFUSALS = {
        "resolve_notice": "NAMED human",
        "withdraw_notice": "NAMED human",
        "readmit_quarantined": "NAMED human",
        "resolve_restore_reach_task": "NAMED human",
        "issue_correction": "never anonymous",
        "set_freeze": "never anonymous",
        "override": "needs a named human",
        "record_approval": "signed by nobody",
        "compose_notice": "owned by nobody",
        "discharge_audience": "ended by nobody",
    }

    def test_every_act_refuses_an_invisible_NAME(self):
        """The name leg, driven exactly as the reason leg is — and matched on
        the guard's OWN SENTENCE, not merely on `ValueError`. A real reason
        rides along on every call, so what is measured is the NAME."""
        self.assertEqual(sorted(self.NAME_REFUSALS),
                         sorted(self._named_acts(SEAT)),
                         "an act grew or moved without its refusal sentence")
        for act, fragment in self.NAME_REFUSALS.items():
            for name, value in INVISIBLE.items():
                with self.subTest(act=act, char=name):
                    with self.assertRaisesRegex(ValueError, fragment):
                        self._named_acts(value)[act]()

    def test_the_key_env_gap_reads_an_INVISIBLE_key_as_ABSENT(self):
        """**THE PRESENCE-OF-SECRET CLASS** (`worker.py::_ingredients`). A
        provider key set to one zero-width character is not a configured
        provider, and the old `.strip()` read it as one — the worker would
        have reported NO GAP and then failed at the wire, which is the
        machine telling an operator it is ready when it is not.

        The value is fictional and carries no key material: the gate's whole
        question is whether the value shows anything at all."""
        from packages.spine.understand.health_store import HEALTH_PROVIDER
        from packages.spine.understand.router import PROVIDERS
        from packages.spine.worker import _ingredients
        key_env = PROVIDERS[HEALTH_PROVIDER].key_env
        before = os.environ.get(key_env)
        try:
            for name, value in INVISIBLE.items():
                with self.subTest(char=name):
                    os.environ[key_env] = value
                    gaps, _release, _route = _ingredients(
                        self.conn, "a-model-the-witness-names", None)
                    self.assertIn(key_env, gaps,
                                  "an invisible key read as CONFIGURED")
            os.environ[key_env] = "fictional-sandbox-key-not-a-credential"
            gaps, _release, _route = _ingredients(
                self.conn, "a-model-the-witness-names", None)
            self.assertNotIn(key_env, gaps,
                             "the cure shut a lawful door: a real key now "
                             "reads as absent")
        finally:
            if before is None:
                os.environ.pop(key_env, None)
            else:
                os.environ[key_env] = before

    def test_set_freeze_used_to_pass_a_single_space(self):
        """`set_freeze`'s guard was `if not actor_ref or not reason:` — no
        strip at all, so ONE SPACE armed the gravest switch in the product.
        Weaker than every sibling, on the act that needed it most."""
        self.assertTrue(" ")  # the old guard's whole test
        with self.assertRaises(ValueError):
            self._acts(" ")["set_freeze"]()


class Routes(unittest.TestCase):
    """~~ALL SEVEN GUARD SITES, ACROSS THEIR EIGHT ROUTE PATHS~~ ALL NINE,
    ACROSS THEIR TEN ROUTE PATHS, DRIVEN (re-counted 2026-08-30 with THE
    LAST MILE's two doors — `resolve_notice`, whose store guard had been
    written at D6 and reachable from nowhere, and `discharge_audience`,
    whose store guard did not exist at all).

    A refused reason answers 422. Anything else is the guard letting the
    invisible reason through AS a reason — which is what this file exists
    to make impossible.
    """

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _paths(self, reason):
        u = str(uuid.uuid4())
        return {
            "readmit": (f"/api/console/quarantine/{u}/readmit",
                        {"reason": reason}),
            "withdraw": (f"/api/console/notices/{u}/withdraw",
                         {"reason": reason}),
            "approve": (f"/api/console/notices/{u}/approve",
                        {"reason": reason, "review_commitment": "0" * 64, "action_commitment": "0" * 64}),
            "reject": (f"/api/console/notices/{u}/reject",
                       {"reason": reason, "review_commitment": "0" * 64}),
            "resolve": (f"/api/console/escalations/{u}/resolve",
                        {"reason": reason, "review_commitment": "0" * 64}),
            "resolve_review": (f"/api/console/escalations/{u}/resolve-review",
                               {"reason": reason}),
            "freeze_review": ("/api/console/send-posture/freeze-review", {"reason":reason}),
            "lift_review": ("/api/console/send-posture/freeze/lift-review", {"reason":reason}),
            "freeze": ("/api/console/send-posture/freeze",
                       {"reason": reason,"review_commitment":"0"*64}),
            "freeze_lift": ("/api/console/send-posture/freeze/lift",
                            {"reason": reason,"review_commitment":"0"*64}),
            "correction": (f"/api/console/cards/{u}/corrections",
                           {"reason": reason,
                            "corrects_event_id": str(uuid.uuid4())}),
            # THE LAST MILE's two doors (2026-08-30). Both refuse an
            # invisible reason at the handler's belt, BEFORE the connection
            # opens, so a blank reason answers 422 and never a 409 wearing a
            # wrong-state sentence (the M5a door's own finding).
            "notice_resolve": (f"/api/console/notices/{u}/resolve",
                               {"reason": reason,"review_commitment":"0"*64}),
            "notice_resolve_review": (f"/api/console/notices/{u}/resolve-review", {"reason":reason}),
            "discharge": (f"/api/console/cards/{u}/audiences/0/discharge",
                          {"reason": reason,"review_commitment":"0"*64}),
            "discharge_review": (f"/api/console/cards/{u}/audiences/0/discharge-review", {"reason":reason}),
        }

    def test_every_route_refuses_every_invisible_reason(self):
        for name, value in INVISIBLE.items():
            for route, (path, body) in self._paths(value).items():
                with self.subTest(route=route, char=name):
                    r = self.client.post(path, json=body)
                    self.assertEqual(r.status_code, 422,
                                     f"{route} answered {r.status_code} to "
                                     f"an invisible reason: {r.text[:160]}")

    def test_a_real_reason_still_reaches_past_the_guard(self):
        """The cure must not have shut a lawful door. A real reason gets
        past the reason guard on every route — it then meets the bogus id
        (404) or, for the freeze, actually acts (200). Never 422."""
        for route, (path, body) in self._paths(REAL).items():
            with self.subTest(route=route):
                r = self.client.post(path, json=body)
                self.assertNotEqual(r.status_code, 422, r.text[:160])

    def test_the_health_page_calls_an_INVISIBLE_key_unconfigured(self):
        """`GET /health` answers `mind: configured|unconfigured` off the same
        presence check the worker uses. An invisible key must read
        `unconfigured` — a page that says the mind is configured when the
        value shows nothing is the surface lying to the person reading it.

        **EVERY provider's key is set, and the POSITIVE CONTROL runs in the
        same test.** The route reads the FALLBACK provider's key and then
        upgrades to the ROUTED one, so setting a single key left this passing
        for the wrong reason — the routed provider simply had no key at all,
        which is `unconfigured` whatever the predicate says. Driven pre-cure,
        that empty witness answered `ok`. Setting all three, plus asserting
        that a visible key still reads `configured`, is what makes the
        `unconfigured` above mean the GATE and not an unset variable.
        """
        from packages.spine.understand.router import PROVIDERS
        keys = sorted({s.key_env for s in PROVIDERS.values()})
        before = {k: os.environ.get(k) for k in keys}
        try:
            for name, value in INVISIBLE.items():
                with self.subTest(char=name):
                    for k in keys:
                        os.environ[k] = value
                    r = self.client.get("/api/console/health")
                    self.assertEqual(r.status_code, 200, r.text)
                    self.assertEqual(r.json()["mind"], "unconfigured")
            # THE CONTROL: a visible (and fictional) key must still read
            # `configured`, or the assertion above proves only that the
            # variable was unset.
            for k in keys:
                os.environ[k] = "fictional-sandbox-key-not-a-credential"
            r = self.client.get("/api/console/health")
            self.assertEqual(r.status_code, 200, r.text)
            self.assertEqual(r.json()["mind"], "configured",
                             "the cure shut a lawful door: a real key reads "
                             "as absent")
        finally:
            for k, v in before.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

    def test_a_correction_refuses_an_all_INVISIBLE_harmed_name(self):
        """The collection leg. `harmed_recipients` decides whether an act is
        an ordinary correction or a CONFESSION owed to named people, so a
        ref that renders as nothing must not survive the filter and quietly
        declass the safety floor."""
        u = str(uuid.uuid4())
        for name, value in INVISIBLE.items():
            with self.subTest(char=name):
                r = self.client.post(
                    f"/api/console/cards/{u}/corrections",
                    json={"reason": REAL,
                          "corrects_event_id": str(uuid.uuid4()),
                          "harmed_recipients": [value]})
                self.assertEqual(r.status_code, 422, r.text[:160])

    def test_the_operators_words_are_sealed_exactly_as_typed(self):
        """NEVER SILENTLY MUTATE — the whole end-to-end, on the gravest
        route. A reason carrying a zero-width character alongside real words
        is ACCEPTED, and the character survives into the sealed episode: the
        guard refuses or accepts, it never edits what a human wrote.

        The episode log cannot be cleared first — 0083 raises *"a freeze
        episode is history: the gravest switch's record is never edited,
        deleted, or truncated"* — so this leaves the campus open and then
        matches on the reason rather than on position.
        """
        def act(path, reason):
            review_path=path+'-review'
            review=self.client.post(review_path,json={"reason":reason})
            if review.status_code!=200:return review
            return self.client.post(path,json={"reason":reason,"review_commitment":review.json()["commitment"]})
        act("/api/console/send-posture/freeze/lift", "reopening for the witness")
        r = act("/api/console/send-posture/freeze", VISIBLE_PLUS_INVISIBLE)
        self.assertEqual(r.status_code, 200, r.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT reason FROM spine.send_freeze_episodes "
                        "WHERE tenant_id = %s AND action = 'frozen'", (T1,))
            sealed = [row[0] for row in cur.fetchall()]
        self.assertIn(VISIBLE_PLUS_INVISIBLE, sealed)
        # byte for byte: the zero-width character the operator's paste
        # carried is still in the sealed record, unedited.
        self.assertIn("​", [s for s in sealed
                                 if s == VISIBLE_PLUS_INVISIBLE][0])
        self.assertEqual(act("/api/console/send-posture/freeze/lift", "the witness is done").status_code,200)


class TheConfessionsAudienceDropsInvisibleNames(unittest.TestCase):
    """`mint_correction_audience`'s filter, with no database in the way.

    The guard is the function's FIRST statement, so a `None` connection is
    the proof rather than a shortcut: if the refusal ever moves below a read,
    this stops raising `ValueError` and goes red in the mover's face.
    """

    def test_an_invisible_harmed_ref_is_not_a_named_person(self):
        for name, value in INVISIBLE.items():
            with self.subTest(char=name):
                with self.assertRaises(ValueError):
                    mint_correction_audience(
                        None, tenant_id=T1, card_id=str(uuid.uuid4()),
                        corrected_notice_id=str(uuid.uuid4()),
                        harmed_recipients=[value, value])


class NoGateMayGoBackToStrip(unittest.TestCase):
    """**THE CLASS PIN, AND IT IS A PARSER RATHER THAN A GREP.**

    A regex over source either misses the spelling it did not imagine or
    fires on a comment quoting the defect. `ast` asks the question exactly:
    is a `.strip()` call being evaluated for its TRUTH? That is the whole
    defect — `.strip()` as a value is lawful normalisation and stays
    everywhere it already is; `.strip()` as a BOOLEAN is the law spelled in
    a routine that cannot see a zero-width character.

    Swept against `99d6815` this found 23 `.strip()` sites in 13 modules (plus one bare-truthiness leg in a 14th). All are cured;
    the day a fifteenth grows one, this reds before it reaches a person.
    """

    #: `tests/` is exempt BY NAME, not by accident — the witnesses quote the
    #: defect to pin it, and a rule that forbade naming it would push the
    #: documentation out of the repo to stay green.
    EXEMPT = ("tests",)

    @staticmethod
    def _truth_tested(tree):
        for n in ast.walk(tree):
            if isinstance(n, (ast.If, ast.IfExp, ast.While, ast.Assert)):
                yield n.test
            elif isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
                yield n.operand
            elif isinstance(n, ast.BoolOp):
                yield from n.values
            elif isinstance(n, (ast.ListComp, ast.SetComp, ast.DictComp,
                                ast.GeneratorExp)):
                for gen in n.generators:
                    yield from gen.ifs

    def test_no_module_gates_emptiness_on_strip(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        offenders, scanned = [], 0
        for path in sorted(root.rglob("*.py")):
            if any(path.is_relative_to(root / d) for d in self.EXEMPT):
                continue
            scanned += 1
            for test in self._truth_tested(ast.parse(path.read_text())):
                for call in ast.walk(test):
                    if (isinstance(call, ast.Call)
                            and isinstance(call.func, ast.Attribute)
                            and call.func.attr == "strip"):
                        offenders.append(
                            f"{path.relative_to(root)}:{call.lineno}")
        # not vacuous: the sweep must actually be reading the spine.
        self.assertGreater(scanned, 50)
        self.assertEqual(
            sorted(set(offenders)), [],
            "AN EMPTINESS GATE IS SPELLED `.strip()` AGAIN. `.strip()` is a "
            "whitespace routine and U+200B / U+200D / U+FEFF are not "
            "whitespace, so this asks whether a line was stated and cannot "
            "see that it was not. Call "
            "`packages.spine.reasons.has_visible_character` instead — it is "
            "the same question, asked of the Unicode character database: "
            + str(sorted(set(offenders))))




class TheEdgeRefusesControlCharactersWithWords(unittest.TestCase):
    """Belt-door BLOCKING-1's cure, witnessed: 0107's wall is deliberately
    stricter than the Python guard for multi-character values (a control
    or line-separator character INSIDE a visible line), so every reason
    edge whose value lands in a 0107-guarded column refuses it FIRST as a
    422-shaped ValidationError carrying the guard's own sentence — a
    stricter edge can only turn a 500 into a 422, never the reverse.
    Driven on the six models the cure wired (FreezeIn keeps its older
    in-handler twin, driven in test_console_freeze). The re-door's two
    lessons live here: the edge matches the wall's clause (2) EXACTLY
    (U+2028/U+2029 included), and a witness matches the guard's SENTENCE,
    never the exception TYPE alone — CorrectionIn requires
    corrects_event_id, and a type-only assertRaises would have passed on
    that field's error with the cure absent (this file's own NAME_REFUSALS
    rule)."""

    PLAIN = "the pump repair is confirmed"
    #: **THE BIDI CONTROLS ARE HERE SINCE 2026-08-21 (the re-door's F4b).**
    #: U+202E RIGHT-TO-LEFT OVERRIDE reverses every character after it, so a
    #: reason carrying one renders BACKWARDS on the standing row beside the
    #: name of the human who threw the switch — and it passed both the edge
    #: and 0107's clause (2), because neither class had ever been asked about
    #: a character that REORDERS a line rather than breaking it. All nine are
    #: driven, not U+202E alone: the embeddings and isolates set the same
    #: reordering state (and PDF/PDI pop it), so a class that admitted any of
    #: them would let the reversal in through a different door.
    BIDI = {"LRE": "\u202a", "RLE": "\u202b", "PDF": "\u202c",
            "LRO": "\u202d", "RLO": "\u202e",
            "LRI": "\u2066", "RLI": "\u2067", "FSI": "\u2068",
            "PDI": "\u2069"}
    INSIDE = {"TAB": "\t", "LF": "\n", "CR": "\r", "NUL": "\x00",
              "NEL": "\x85", "LINE SEP": "\u2028", "PARA SEP": "\u2029",
              **BIDI}

    @staticmethod
    def _body(cls, reason):
        body = {"reason": reason}
        if cls.__name__ == "CorrectionIn":
            body["corrects_event_id"] = "00000000-0000-4000-8000-0000000000aa"
        if cls.__name__ in {"ApproveIn", "RejectIn", "ResolveIn"}:
            body["review_commitment"] = "0" * 64
        if cls.__name__ == "ApproveIn":
            body["action_commitment"] = "0" * 64
        return body

    def _models(self):
        from packages.spine.api import console_api as api
        return (api.ReadmitIn, api.WithdrawIn, api.ApproveIn,
                api.RejectIn, api.ResolveIn, api.ResolveReviewIn, api.CorrectionIn,
                api.ResolveNoticeIn, api.DischargeIn)

    def test_a_control_or_separator_INSIDE_a_visible_reason_is_refused_with_the_guards_sentence(self):
        from pydantic import ValidationError
        for cls in self._models():
            for name, ch in self.INSIDE.items():
                with self.subTest(model=cls.__name__, char=name):
                    with self.assertRaisesRegex(ValidationError,
                                                "one line of plain text"):
                        cls.model_validate(
                            self._body(cls, f"{self.PLAIN}{ch}see 42"))

    def test_a_plain_visible_reason_still_passes_every_edge(self):
        for cls in self._models():
            with self.subTest(model=cls.__name__):
                got = cls.model_validate(self._body(cls, self.PLAIN))
                self.assertEqual(got.reason, self.PLAIN)


if __name__ == "__main__":
    unittest.main()
