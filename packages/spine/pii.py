"""The fictional register, in ONE place (D5 piece 2).

This is a fictional-only system: the ONLY person-shaped data that may
appear anywhere is an `@example.{edu,com,org,net}` address (RFC-2606
reserved) or a `555-01xx` telephone number (the NANP fiction range). Real
person-data must never enter the system — least of all a prompt bound for
a model, where it would leave the building.

**This module is the source of truth for the register's two
runtime-relevant consumers.** The door-hardened repo-wide source scan
(`test_fictional_register.py`) imports its patterns and predicate from here,
and the pipeline's runtime precondition (`assert_no_person_data`) reads the
same. So the STATIC guard (no person-data literal in the tree) and the
RUNTIME guard (no person-data in a prompt built from live data) can never
drift — one regex changed is changed for both. The runtime guard is not
redundant with the static one: a prompt is assembled from DB content at run
time, which no source scan can see. (One check keeps its OWN, stricter
copy: the migration-seed test's `example.edu`-only scan of `db/` — and
those files fall under the repo-wide scan here too, so it can open no
false-negative hole.)

Everything here names KIND LABELS ("email", "phone"), never the offending
value — a value echoed into a log or a traceback would commit the very leak
the guard exists to prevent. The patterns are byte-based (the source scan
reads bytes); the str-facing `non_fictional_pii` encodes.

WHAT IS CHECKED: email addresses, and telephone numbers in natural prose
forms (trailing punctuation, dots, parens, long-distance `1-`, bare
ten-digit runs, `+CC` international). NOT CHECKED, and no wording here
implies otherwise: names (no regex separates a fictional surname from a
real one), postal addresses, anything split across lines or base64/JSON-
escaped. Those stay a human-review duty; a guard that pretended to catch
them would be the guard-that-guards-nothing this covenant keeps refusing.
"""

from __future__ import annotations

import re

#: `@example.{edu,com,org,net}` for people — reserved by standard for
#: fiction. A domain must BE one of these or a subdomain of it; a bare
#: suffix test let look-alikes like `notexample.edu` and `subexample.com`
#: through, so the predicate below tests membership, not `endswith`.
EMAIL = re.compile(rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
ALLOWED_DOMAINS = (b"example.edu", b"example.com", b"example.org",
                   b"example.net")

#: NANP-shaped, deliberately loose: better to flag a version string that
#: looks like a phone number than to miss a phone number that looks like a
#: version string. The discriminating boundary is HEX, not `.-`: excluding
#: `[\d.-]` made `1-617-555-0142` and sentence-final numbers invisible,
#: while dropping the lookarounds matched a nil UUID and sha256 digests.
#: Hex boundaries take the digests and the UUID while keeping every prose
#: form — a check must be BOTH non-vacuous and quiet enough to be believed.
PHONE = re.compile(
    rb"(?<![0-9A-Fa-f])"
    rb"(?:\+\d{1,3}[ .-]?|1[ .-])?"            # +1, +44, long-distance 1-
    rb"(?:\(\d{3}\)[ .]?|\d{3}[ .-])\d{3}[ .-]\d{4}"
    rb"(?![0-9A-Fa-f])"
    # bare, as people paste them — NANP-tightened by the founder's Q-39
    # ruling (2026-08-08): a bare run must START [2-9], because no valid
    # NANP number begins 0 or 1. This kills the epoch/id false-positive
    # class (a 2026 Unix epoch starts '17…') with ZERO loss of real US
    # numbers; a bare run starting 2-9 that is not a phone still
    # over-refuses, fail-safe, as ruled.
    rb"|(?<![0-9A-Fa-f])[2-9]\d{9}(?![0-9A-Fa-f])"
    rb"|\+\d{1,3}(?:[ .-]\d{2,4}){2,4}")      # +CC space-grouped intl form
ALLOWED_PHONE = re.compile(rb"555[ .-]?01\d\d")

#: **A TELEPHONE NUMBER WEARING A URI SCHEME.** `tel:` and `sms:` are the
#: two the browser dials; `mailto:` and `callto:` are the same class one
#: protocol over. `PHONE` never sees them as anything (the digits after
#: the colon may be grouped any way at all) and `EMAIL` misses `mailto:`
#: on a bare host. Added at the re-door's WAVE-3 f89d4c7 F-2.
DIALLING_URI = re.compile(rb"\b(?:tel|sms|mailto|callto):", re.I)
#: **THE REPO'S OWN FICTIONAL SEVEN-DIGIT FORM.** `555-0142` and `5550142`
#: are what the register mints and therefore the only shapes this system's
#: OWN corpus and model runs can produce — and `PHONE` matches neither
#: (its NANP branches all want an area code, and its bare branch wants
#: ten digits). A shape check that cannot fire on the only person-shapes
#: this machine may hold is a shape check that can never fire.
FICTIONAL_LOCAL_PHONE = re.compile(
    rb"(?<![0-9A-Fa-f])555[ .-]?01\d\d(?![0-9A-Fa-f])")


def addresses_a_person(text: str) -> bool:
    """Is this string a WAY TO REACH A PERSON — an address, a telephone
    number, or a URI that dials one?

    **SHAPE ONLY, AND THE FICTIONAL EXEMPTION IS DELIBERATELY NOT
    APPLIED.** `non_fictional_pii` above asks whether person-data is
    REAL; this asks whether a string is a way to reach somebody at all.
    `@example.edu` and `555-01xx` are the only person-shapes this system
    may hold, so they are the only ones its own corpus and its own model
    runs can produce — a check that exempted them could never fire on
    this tree. Over-refusal is the safe direction here: the callers use
    this to REFUSE a claim, never to admit one.
    """
    data = text.encode("utf-8", "surrogatepass")
    return bool("@" in text
                or DIALLING_URI.search(data)
                or PHONE.search(data)
                or FICTIONAL_LOCAL_PHONE.search(data))


def registered_email(hit: bytes) -> bool:
    """True iff `hit`'s domain IS an allowed fiction domain or a dotted
    subdomain of one. Membership, not a bare suffix: an `endswith` test
    would wrongly admit look-alikes whose domain merely ends in the
    register — `notexample.edu`, `subexample.com` — so the domain must BE
    an allowed one or a `.`-separated subdomain of it."""
    domain = hit.lower().rsplit(b"@", 1)[-1]
    return any(domain == d or domain.endswith(b"." + d)
               for d in ALLOWED_DOMAINS)


def non_fictional_pii(text: str) -> list[str]:
    """The KINDS of non-fictional person-data in `text`, or `[]` if it is
    clean. Distinct, sorted, and VALUE-FREE — safe to put in a log or an
    exception. Reads the same patterns the repo-wide source scan does."""
    data = text.encode("utf-8", "surrogatepass")
    kinds: set[str] = set()
    for hit in EMAIL.findall(data):
        if not registered_email(hit):
            kinds.add("email")
    for hit in PHONE.findall(data):
        if not ALLOWED_PHONE.search(hit):
            kinds.add("phone")
    return sorted(kinds)


class PersonalDataInPrompt(Exception):
    """A prompt or input-ref bound for the model carries real-looking
    person-data.

    Raised as a PRECONDITION — before the card moves off `received` and
    before any model call — because in a fictional-only system this is a
    data-integrity breach, not an operational condition to triage. The
    message names the STEP, the WHERE, and the KINDS, never the value: the
    leak this guards against must not be re-committed into a traceback.
    """

    def __init__(self, *, where: str, kinds: list[str],
                 step: str | None = None):
        self.where = where
        self.kinds = kinds
        self.step = step
        at = f"step {step!r} " if step else ""
        super().__init__(
            f"non-fictional person-data ({', '.join(kinds)}) in {at}{where}; "
            "this is a fictional-only system (@example.edu / 555-01xx only) "
            "and real person-data must never reach the model")


def assert_no_person_data(prompts: dict[str, str],
                          input_refs: list[str]) -> None:
    """Raise `PersonalDataInPrompt` if any prompt value or any input-ref
    carries non-fictional person-data. The pipeline's outbound precondition
    — every string that could reach `call` is checked up front, so the
    model is never asked with a dirty one.

    FAIL-SAFE BY DESIGN — BAND RULED (Q-39, founder, 2026-08-08): the
    register's phone pattern stays deliberately loose, NANP-tightened at
    the one edge that was pure noise: a bare 10-digit run counts as a
    phone only when it starts [2-9] (no valid NANP number begins 0/1), so
    a Unix epoch or a leading-0/1 id no longer over-refuses. A bare run
    starting 2-9 that is not a phone STILL refuses — over-refusal parks a
    card to a human, under-refusal is a leak, and the ruled band keeps
    erring on the refusing side. The tighten lives in the ONE shared
    register, so the repo-wide source scan narrowed identically — no
    drift."""
    for step, text in prompts.items():
        dirty = non_fictional_pii(text)
        if dirty:
            raise PersonalDataInPrompt(where="prompt", kinds=dirty, step=step)
    for ref in input_refs:
        dirty = non_fictional_pii(ref)
        if dirty:
            raise PersonalDataInPrompt(where="input_ref", kinds=dirty)
