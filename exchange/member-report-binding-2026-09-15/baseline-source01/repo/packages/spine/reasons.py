"""One predicate for "a reason must contain a character a human can see".

**THE COVENANT POINT THIS DEFENDS.** D-078 called the typed reason a
*"covenant point, not a validation nicety"*: every grave act in this system
— signing a notice, refusing one, withdrawing one, ending one, freezing a
campus, putting a destroyed report back, correcting the record — is sealed
with a NAMED HUMAN and their REASON, into tables that forbid repair. The
reason is the only thing a later reader has when they ask why. An act whose
reason is blank is a signature with nothing above it.

**THE DEFEAT, DRIVEN RATHER THAN PREDICTED (2026-08-19).** Every guard in
this repo spelled that law `if not reason.strip():` on the server and
`reason.trim().length > 0` in the console, and BOTH pass a zero-width
character. Against the tree at `bc8f690`, eight console route paths were
driven with `reason` set to one invisible character each:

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
the driver used — the REASON was accepted, and only the id refused. The
`200` is not a bogus anything: **the gravest switch in the product was
thrown, and this campus really stopped sending, on a reason that renders as
nothing at all.** The two 409s behind it are `0083` answering "this switch
is already where you are putting it" — the proof the first one took.

`.strip()` and `.trim()` are whitespace operations, and U+200B / U+200D /
U+FEFF are not whitespace: they are Unicode FORMAT characters (category
`Cf`). The separator-class invisibles (U+3000, U+00A0) were already refused,
which is why the hole read as closed for as long as it did.

**THE ANSWER IS THE UNICODE DATABASE'S OWN, NOT A DENYLIST.** A list of
"characters to also strip" is a guard that is exactly as current as the last
person who remembered to extend it. `str.isprintable()` is defined against
the character database itself — false for every character in the `Other`
(`C*`) and `Separator` (`Z*`) classes, ASCII space excepted — so the
predicate below asks the question the law actually asks and inherits every
future addition to those classes for free.

**IT IS A PREDICATE, NOT A RAISER, AND THAT IS THE POINT.** Each of the
call sites carries its OWN refusal sentence — the covenant's words for that
act, in the founder's register ("an approval with no reason is a signature
with nothing above it", "a refusal nobody can explain is one nobody can
appeal"). A shared function that raised would have to carry ONE sentence and
would delete the other twelve. So this returns a bool and every site keeps
its own words; only the TEST changes.

**IT NEVER REWRITES THE OPERATOR'S WORDS.** It reads and returns a bool. A
reason that is visible-plus-invisible (`"repair done​"`) is ACCEPTED
and stored byte-for-byte as the operator typed it. Refuse or accept, never
silently mutate: a guard that quietly deleted characters out of a sentence
about to be sealed would be the same false record by a politer route.

**THE CLIENT MIRRORS THIS, AND THE MIRROR IS MEASURED.**
`web/src/console/reason.ts` spells the same predicate as
`/[^\\p{C}\\p{Z}]/u` — the complement of `Other` ∪ `Separator`, which is
this function's definition transliterated. Driven across all 1,112,064
non-surrogate code points, the two agree everywhere except 4,803 characters
ASSIGNED in Unicode 17 (Node's ICU) and still UNASSIGNED in Unicode 16
(this Python's `unicodedata`, 16.0.0). **Every one of those 4,803 is in the
fail-safe direction — the console arms, the server refuses — and there are
ZERO in the direction that would block a lawful operator.** The residual is
version skew between two runtimes' character databases, not a difference of
opinion between two predicates, and no spelling of either one removes it.

**A LONE COMBINING MARK PASSES** (U+0301 alone is category `Mn`, printable,
not space). It renders as a stray accent — something a human CAN see — so
that is the honest answer rather than a hole, and it is named here so a
later reader does not have to re-derive it.

**WHAT THIS DOES NOT COVER, SAID PLAINLY.** Two act-level guards in the
same class still spell the old test, because they live in files held by
another arc on this tree and an unrelated cure does not get to edit them:
`notify/compose.py::record_approval` and `notify/confession.py`'s C1b
reason. Both sit BEHIND a cured route (`/notices/{id}/approve` and
`/cards/{id}/corrections` respectively), so no daylight caller reaches them
with an invisible reason today; a non-route caller still can. Flagged, not
designed around.
— RETIRED 2026-08-20 (the visibility-belt arc; marked, never deleted): the
two named guards were converted in that arc's own diff, so this paragraph
describes a state that no longer exists; kept as the record of when the
gap was open.
"""
from __future__ import annotations


def has_visible_character(reason: str | None) -> bool:
    """True when `reason` contains at least one character a human can see.

    Empty, `None`, whitespace-only, and invisible-only (zero-width space,
    zero-width joiner, byte-order mark, and every other `Other`/`Separator`
    character) are all False — they are the absence of a reason wearing the
    shape of one. The value itself is never touched.
    """
    return any(c.isprintable() and not c.isspace() for c in reason or "")
