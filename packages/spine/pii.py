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
ten-digit runs, `+CC` international in two to four groups of two to four
digits, unseparated `+` international (E.164)). NOT CHECKED, and no
wording here implies otherwise: names (no regex separates a fictional
surname from a real one), postal addresses, anything split across lines
or base64/JSON-escaped. Nor these telephone shapes — a list that is NOT
exhaustive (PII-1; plan door 4751's A3): an unseparated `+` number of
seven digits or fewer; a percent-encoded `+` (`%2B`); a `+` followed by a
space; the `00` international prefix, separated or not; a bare run longer
than ten digits (an eleven-digit run starting 1, or an international
number written without its `+`), outside the ruled Q-39 band; seven-digit
local numbers outside the fiction range; 3+7 and slash groupings;
national trunk forms and `+44 (0)`; international groupings the `+CC`
branch cannot group (`+33 6 NN NN NN NN`, `+91 NNNNN NNNNN`); non-ASCII
separators, digits or plus signs; a dialling URI whose digits carry no
telephone shape (`addresses_a_person` sees the scheme; `non_fictional_pii`
does not). Those stay a human-review duty; a guard that pretended to catch
them would be the guard-that-guards-nothing this covenant keeps refusing.
"""

from __future__ import annotations

import re
import unicodedata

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
#: Leading numeric/country prefix groups before a NANP body (`+CC`, optional
#: trunk groups like `-0-` or `(0)`, multi-group exit codes like `011-CC-`,
#: `NNNN-`, or long-distance `1 `). Absorbing them into the hit prevents
#: multi-group international or prefixed numbers from being truncated down to
#: a trailing `NPA-555-01xx` substring and exempted by `ALLOWED_PHONE` (#2737).
_PHONE_PREFIX = (
    rb"\+\d{1,3}(?:[ .-]\(\d{1,3}\)|[ .-]\d{1,4}){0,2}[ .-]?"
    rb"|(?:\d++[.-]){1,3}"
    rb"|1[ .-]"
)

PHONE = re.compile(
    # NANP grouped form (evaluated before generic `+CC` so `+1` NANP numbers
    # do not swallow trailing space-separated prose, ZIP codes, or a second
    # paired fictional number; trailing space-separated extensions are then
    # judged uniformly by `_phone_context_refuses_exemption`, while tight
    # hyphen/dot extensions and multi-group prefixes are captured whole here).
    rb"(?<![0-9A-Fa-f])"
    rb"(?:" + _PHONE_PREFIX + rb")?"
    rb"(?:\(\d{3}\)[ .-]?|\d{3}[ .-])\d{3}[ .-]\d{4}"
    rb"(?:(?:[.-]\d++)++(?!\d)|(?![0-9A-Fa-f]))"
    # +CC grouped international form (including optional trunk `(0)` / single-
    # digit group and possessive trailing extensions) for non-NANP or short
    # `+1` fictional shapes.
    rb"|\+\d{1,3}(?:[ .-]\(\d{1,3}\)|[ .-]\d)?(?:[ .-]\d{2,4}){2,4}"
    rb"\d*+(?:[.-]\d++)*+(?!\d)"
    # bare, as people paste them — NANP-tightened by the founder's Q-39
    # ruling (2026-08-08): a bare run must START [2-9], because no valid
    # NANP number begins 0 or 1. This kills the epoch/id false-positive
    # class (a 2026 Unix epoch starts '17…') with ZERO loss of real US
    # numbers; a bare run starting 2-9 that is not a phone still
    # over-refuses, fail-safe, as ruled.
    rb"|(?<![0-9A-Fa-f])"
    rb"(?:" + _PHONE_PREFIX + rb")?"
    rb"[2-9]\d{9}(?:(?:[.-]\d++)++(?!\d)|(?![0-9A-Fa-f]))"
    # E.164 (PII-1) — how a text-message provider writes EVERY number: `+`,
    # then 8-15 digits, no separator. The `+` is what the hex boundaries
    # above stand in for: the hex digests, UUIDs and epochs this tree
    # carries are not written after one. So this branch takes no hex
    # lookaround — and must not: a provider's signing string glues a
    # number to the next field's name (`…From+1…Digits…`, `Called+1…`),
    # and a hex lookaround loses it. `(?!\d)` keeps E.164's ceiling. NOT a
    # bare run: Q-39's band above is untouched. Appended LAST, so at any
    # start the earlier branches win — with ONE span that moves: `+` then
    # ten digits starting 2-9 was the bare branch's ten alone and is now
    # the `+`'s eleven bytes (`ALLOWED_PHONE` names what that refuses).
    # ponytail: fail-safe over-refusal of any `+` then 8-15 digits that is
    # no number — a base64 digest that happens to carry one (constructed by
    # plan door 4751, none in the tree), semver build metadata, `x+NNNNNNNN`
    # arithmetic, a signed quantity, a form-encoded body whose space before
    # an 8-digit number is written `+`. Upgrade: decode the field (a form
    # body, a base64 value) before the scan, if one ever blocks real work.
    # ponytail: the missing hex LOOK-BEHIND is witnessed at pattern level
    # only — `test_the_TELEPHONE_pattern_is_not_vacuous`'s `Called+…` form
    # is its one witness, and that test walks the tracked tree, which no
    # sabotaged scanner may do (ruling 63; plan door 4751's A8), so its
    # sabotage is shown by a probe of the form, never by running the test.
    # Upgrade: a pattern-only leg for that form, outside the tree walk.
    rb"|\+\d{8,15}(?:[.-]\d++)*+(?!\d)")
#: THE WHOLE HIT MUST BE A NANP FICTION NUMBER — mutually exclusive `+1` or
#: long-distance `1`, optional balanced area code, then 555-01xx, and nothing
#: after (#2737). Unanchored, the rule admitted any hit that merely CONTAINED
#: the fiction digits (measured: a real-shaped bare ten whose area code ends
#: 55 and whose exchange is 501 read as fiction, and its E.164 spelling would
#: have too).
#: ponytail: over-refuses two spellings of FICTION, fail-safe (Q-39:
#: over-refusal parks a card to a human) and disclosed rather than
#: witnessed (plan door 4751's A2, classes iv and v) — the short `+1`
#: fiction followed by a separated group of two to four digits (an
#: opening-hours sentence: the `+CC` branch takes the group into the hit,
#: and the whole hit is then no longer the fiction), and `+NPA55501xx`, a `+`
#: straight before a bare ten with no country code (the E.164 branch now
#: starts that hit at the `+`, and no fiction spelling starts `+` then an
#: area code). Upgrade: admit those two spellings by name if a fictional
#: campus ever needs to write them.
ALLOWED_PHONE = re.compile(
    rb"\A(?:\+1[ .-]?|1[ .-])?(?:\(\d{3}\)[ .-]?|\d{3}[ .-]?)?555[ .-]?01\d\d\Z")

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


_ASCII_CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_IGNORED_CATEGORIES = frozenset({
    "Cf", "Cs", "Co", "Cn", "Mn", "Mc", "Me", "Zl", "Zp",
})
#: Non-`Cf` invisible fillers/blanks (aligned with `subject_access_core.py`),
#: including CGJ, Hangul fillers, Khmer invisible vowels, Braille blank,
#: Egyptian Hieroglyph / Khitan / Duployan / Musical blanks, and reserved
#: default-ignorable singletons.
_EXTRA_IGNORABLE_CPS = frozenset({
    0x034F, 0x115F, 0x1160, 0x17B4, 0x17B5, 0x2065, 0x2800,
    0x3164, 0xFFA0, 0x13441, 0x13442, 0x16FE4, 0x1BC9D, 0x1D159, 0xE0000,
})

#: O(1) bounded context windows around an `ALLOWED_PHONE` hit so international,
#: double-1, 4+-digit prefixes, or trailing numeric extensions (separated by
#: space, TAB, slash, dot, dash, or parentheses) cannot truncate into a
#: fictional exemption while keeping paired fictional numbers and ordinary
#: campus prose clean (#2737).
_PREFIX_CTX_WINDOW = 48
_SUFFIX_CTX_WINDOW = 24
_PHONE_PREFIX_EXT_RE = re.compile(
    rb"(?:"
    rb"(?:\A|[^\d])(?:00|011)(?:[ .\t/-]++(?:\(\d{1,3}\)|\d{1,4})){1,6}[ .\t/-]++"
    rb"|(?:\A|[^\d])1[ .\t/-]++1[ .\t/-]++"
    rb"|\+\d{1,4}(?:[ .\t/-]++(?:\(\d{1,3}\)|\d{1,4})){0,6}[ .\t/-]++"
    rb"|(?:\A|[^\d])\d{4,}[\t/-]++"
    rb")\Z"
)
_PHONE_DOUBLE_ONE_PREFIX_RE = re.compile(rb"(?:\A|[^\d])1[ .\t/-]++\Z")
_PHONE_FOUR_DIGIT_SPACE_PREFIX_RE = re.compile(rb"(?:\A|(?<=[^\d]))\d{4,}[ ]+\Z")
_PHONE_TIGHT_SUFFIX_EXT_RE = re.compile(rb"\A(?:[ ]*[\t/][ ]*\d++|[ ]*\(\d++\))")
_PHONE_SPACE_SUFFIX_EXT_RE = re.compile(
    rb"\A[ ]+(?:(\d{1,4})|(\d{6,}))(?![0-9A-Za-z])(?:[ ]+([A-Za-z]{1,16}))?"
)
#: Location, date, and identifier prose words that naturally precede a 4-digit
#: room/year/ticket number before a fictional phone (e.g. `Room 4023 ...`,
#: `In 2026 ...`), distinct from raw international/numeric prefixes.
_PROSE_PREFIX_WORDS = frozenset({
    b"room", b"rm", b"bldg", b"building", b"hall", b"suite", b"ste",
    b"apt", b"floor", b"fl", b"unit", b"box", b"wing", b"office", b"desk",
    b"lot", b"in", b"on", b"at", b"since", b"from", b"during", b"year",
    b"yr", b"by", b"before", b"after", b"until", b"circa", b"case",
    b"ticket", b"issue", b"report", b"card", b"ref", b"no", b"num",
    b"number", b"id",
})
#: Quantity/time unit words that naturally follow a small count after a
#: fictional phone in campus prose (e.g. `24 hours`, `2 times`), distinct
#: from bare/unlabeled numeric extensions.
_PROSE_SUFFIX_UNITS = frozenset({
    b"am", b"pm",
    b"sec", b"secs", b"second", b"seconds",
    b"min", b"mins", b"minute", b"minutes",
    b"hr", b"hrs", b"hour", b"hours",
    b"day", b"days", b"night", b"nights",
    b"wk", b"wks", b"week", b"weeks",
    b"mo", b"mos", b"month", b"months",
    b"yr", b"yrs", b"year", b"years",
    b"time", b"times", b"try", b"tries",
    b"people", b"persons", b"students", b"staff",
    b"floor", b"floors", b"room", b"rooms",
    b"feet", b"ft", b"meters", b"miles", b"percent",
})


def _is_ignorable_char(ch: str) -> bool:
    """True for code points stripped in the normalized scan view (#2738):
    non-whitespace C0/DEL/C1 controls (`Cc` other than TAB/LF/CR), Unicode
    format characters (`Cf`), lone UTF-16 surrogates (`Cs`), private-use code
    points (`Co`), unassigned code points (`Cn`), combining marks (`Mn`/`Mc`/
    `Me`), line/paragraph separators (`Zl`/`Zp`: `U+2028`, `U+2029`), blank
    fillers (`U+2800`, `U+13441`, `U+13442`, `U+16FE4`, `U+1BC9D`, `U+1D159`),
    all 66 Unicode noncharacters (`U+FDD0..U+FDEF`, `nFFFE`, `nFFFF`), and
    non-`Cf` `Default_Ignorable_Code_Point` characters.
    """
    cp = ord(ch)
    if cp < 0x80:
        return (cp < 0x20 and cp not in (9, 10, 13)) or cp == 0x7F
    if 0x80 <= cp <= 0x9F:
        return True
    if unicodedata.category(ch) in _IGNORED_CATEGORIES:
        return True
    if 0xFDD0 <= cp <= 0xFDEF or (cp & 0xFFFF) in (0xFFFE, 0xFFFF):
        return True
    return (
        cp in _EXTRA_IGNORABLE_CPS
        or 0x180B <= cp <= 0x180F
        or 0xFE00 <= cp <= 0xFE0F
        or 0xFFF0 <= cp <= 0xFFF8
        or 0xE0002 <= cp <= 0xE001F
        or 0xE0080 <= cp <= 0xE00FF
        or 0xE0100 <= cp <= 0xE01EF
        or 0xE01F0 <= cp <= 0xE0FFF
    )


def _fold_confusable_char(ch: str) -> str:
    """Fold non-ASCII punctuation/space confusables to ASCII after NFKC->NFKD:
    all Unicode `Pd` dashes + `U+2212`/`U+2043` -> `-`, all Unicode `Zs`
    spaces (including `U+1680` Ogham Space Mark) -> `' '`, RFC 3490/UTS #46
    ideographic full stops (`U+3002`, `U+FF61`) -> `.`, and plus confusables
    (`U+2795`, `U+FE62`, `U+FF0B`) -> `+`."""
    cp = ord(ch)
    if cp < 0x80:
        return ch
    cat = unicodedata.category(ch)
    if cat == "Pd" or cp in (0x2212, 0x2043):
        return "-"
    if cat == "Zs":
        return " "
    if cp in (0x3002, 0xFF61):
        return "."
    if cp in (0x2795, 0xFE62, 0xFF0B):
        return "+"
    return ch


def _require_exact_str(value: object, *, label: str = "text") -> str:
    """Require an exact ``str`` (refusing ``str`` subclasses such as
    ``BenignPiiStr`` and non-strings) without echoing the rejected value."""
    if type(value) is not str:
        raise TypeError(
            f"{label} must be an exact str, got {type(value).__name__}"
        )
    return value


def _normalize_for_scan(text: str) -> str:
    """Normalized scan view for `addresses_a_person` and `non_fictional_pii`
    (#2738): strips invisible/control/combining/surrogate/PUA/unassigned/
    line-sep/noncharacter/blank code points before and after `NFKC -> NFKD`
    folding (covering fullwidth/small `@` `U+FF20`/`U+FE6B`, NFKC-confusable
    ASCII letters/digits/punctuation/spaces, and combining-mark obfuscation),
    then folds Unicode `Pd` dashes, `Zs` spaces, ideographic full stops, and
    heavy plus signs to ASCII. Plain ASCII without non-whitespace controls
    returns unchanged."""
    text = _require_exact_str(text, label="text")
    if text.isascii() and _ASCII_CTRL_RE.search(text) is None:
        return text
    stripped = "".join(ch for ch in text if not _is_ignorable_char(ch))
    folded = unicodedata.normalize(
        "NFKD", unicodedata.normalize("NFKC", stripped))
    return "".join(
        _fold_confusable_char(ch) for ch in folded if not _is_ignorable_char(ch)
    )


def _phone_context_refuses_exemption(
    data: bytes,
    match: re.Match[bytes],
    *,
    prev_allowed_end: int = 0,
    next_allowed_start: int | None = None,
) -> bool:
    """O(1) boundary check on the bytes immediately surrounding an
    `ALLOWED_PHONE` hit, clamped to neighboring `ALLOWED_PHONE` spans so
    paired lawful fictional numbers never cross-trigger each other. Refuses
    exemption when adjacent to international/double-1/raw 4+-digit prefixes
    or tight/parenthesized/1-to-4-digit numeric extensions, while keeping
    ordinary campus prose (units like `24 hours`/`2 times`, attached suffixes
    like `9am`, 5-digit ZIP codes, and labeled room/year prefixes) clean."""
    a_limit = len(data) if next_allowed_start is None else next_allowed_start
    before = data[max(prev_allowed_end, match.start() - _PREFIX_CTX_WINDOW):match.start()]
    after = data[match.end():min(a_limit, match.end() + _SUFFIX_CTX_WINDOW)]

    if _PHONE_TIGHT_SUFFIX_EXT_RE.match(after) is not None:
        return True
    sm = _PHONE_SPACE_SUFFIX_EXT_RE.match(after)
    if sm is not None:
        if sm.group(2) is not None:
            return True
        unit = sm.group(3)
        if unit is None or unit.lower() not in _PROSE_SUFFIX_UNITS:
            return True

    if _PHONE_PREFIX_EXT_RE.search(before) is not None:
        return True
    hit = match.group(0)
    if (hit.startswith((b"1 ", b"1-", b"1."))
            and _PHONE_DOUBLE_ONE_PREFIX_RE.search(before) is not None):
        return True
    pm = _PHONE_FOUR_DIGIT_SPACE_PREFIX_RE.search(before)
    if pm is not None:
        lead = before[:pm.start()].rstrip(b" ")
        if not lead:
            return True
        if lead.endswith(b"#"):
            return False
        word = lead.rsplit(None, 1)[-1].rstrip(b":,.").lower()
        if word not in _PROSE_PREFIX_WORDS:
            return True
    return False


def _addresses_a_person_view(text: str) -> bool:
    text = _require_exact_str(text, label="text")
    data = text.encode("utf-8", "surrogatepass")
    return bool("@" in text
                or DIALLING_URI.search(data)
                or PHONE.search(data)
                or FICTIONAL_LOCAL_PHONE.search(data))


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

    Scans BOTH raw `text` and `_normalize_for_scan(text)` (#2738), failing
    closed if either view matches.
    """
    text = _require_exact_str(text, label="text")
    if _addresses_a_person_view(text):
        return True
    normalized = _normalize_for_scan(text)
    return normalized != text and _addresses_a_person_view(normalized)


def registered_email(hit: bytes) -> bool:
    """True iff `hit`'s domain IS an allowed fiction domain or a dotted
    subdomain of one. Membership, not a bare suffix: an `endswith` test
    would wrongly admit look-alikes whose domain merely ends in the
    register — `notexample.edu`, `subexample.com` — so the domain must BE
    an allowed one or a `.`-separated subdomain of it."""
    if type(hit) is not bytes:
        raise TypeError(
            f"hit must be an exact bytes, got {type(hit).__name__}"
        )
    domain = hit.lower().rsplit(b"@", 1)[-1]
    return any(domain == d or domain.endswith(b"." + d)
               for d in ALLOWED_DOMAINS)


def _scan_non_fictional_pii(text: str, kinds: set[str]) -> None:
    text = _require_exact_str(text, label="text")
    data = text.encode("utf-8", "surrogatepass")
    if b"@" in data:
        for hit in EMAIL.findall(data):
            if not registered_email(hit):
                kinds.add("email")
    matches = list(PHONE.finditer(data))
    if not matches:
        return
    allowed = [bool(ALLOWED_PHONE.search(m.group(0))) for m in matches]
    for idx, match in enumerate(matches):
        if not allowed[idx]:
            kinds.add("phone")
            continue
        prev_end = matches[idx - 1].end() if idx > 0 and allowed[idx - 1] else 0
        next_start = (matches[idx + 1].start()
                      if idx + 1 < len(matches) and allowed[idx + 1]
                      else len(data))
        if _phone_context_refuses_exemption(
            data, match, prev_allowed_end=prev_end,
            next_allowed_start=next_start,
        ):
            kinds.add("phone")


def non_fictional_pii(text: str) -> list[str]:
    """The KINDS of non-fictional person-data in `text`, or `[]` if it is
    clean. Distinct, sorted, and VALUE-FREE — safe to put in a log or an
    exception. Reads the same patterns the repo-wide source scan does, and
    scans BOTH raw `text` and `_normalize_for_scan(text)` (#2738), failing
    closed if either view matches."""
    text = _require_exact_str(text, label="text")
    kinds: set[str] = set()
    _scan_non_fictional_pii(text, kinds)
    normalized = _normalize_for_scan(text)
    if normalized != text:
        _scan_non_fictional_pii(normalized, kinds)
    return sorted(kinds)


def _sanitize_step(step: object) -> str | None:
    """Return `step` only when it is a short, printable exact `str` carrying
    no person-data or ignorable/control characters; otherwise `None` so an
    untrusted prompt key can never leak PII or control chars into exceptions
    or logs (#3489)."""
    if type(step) is not str or not step or len(step) > 128:
        return None
    if not step.isprintable() or any(_is_ignorable_char(ch) for ch in step):
        return None
    if non_fictional_pii(step) or addresses_a_person(step):
        return None
    return step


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
        safe_step = _sanitize_step(step)
        self.step = safe_step
        at = f"step {safe_step!r} " if safe_step else ""
        super().__init__(
            f"non-fictional person-data ({', '.join(kinds)}) in {at}{where}; "
            "this is a fictional-only system (@example.edu / 555-01xx only) "
            "and real person-data must never reach the model")


def assert_no_person_data(prompts: dict[str, str],
                          input_refs: list[str] | tuple[str, ...]) -> None:
    """Raise `PersonalDataInPrompt` if any prompt key, prompt value, or
    input-ref carries non-fictional person-data. The pipeline's outbound
    precondition — every string that could reach `call` is checked up front,
    so the model is never asked with a dirty one.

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
    if type(prompts) is not dict:
        raise TypeError(
            f"prompts must be an exact dict, got {type(prompts).__name__}"
        )
    t_refs = type(input_refs)
    if t_refs is not list and t_refs is not tuple:
        raise TypeError(
            "input_refs must be an exact list or tuple, "
            f"got {t_refs.__name__}"
        )
    prompt_items = tuple(dict.items(prompts))
    refs = tuple(
        list.__iter__(input_refs) if t_refs is list else tuple.__iter__(input_refs)
    )
    for step, text in prompt_items:
        step = _require_exact_str(step, label="prompt key")
        text = _require_exact_str(text, label="prompt value")
        dirty_step = non_fictional_pii(step)
        if dirty_step:
            raise PersonalDataInPrompt(where="prompt_key", kinds=dirty_step)
        dirty = non_fictional_pii(text)
        if dirty:
            raise PersonalDataInPrompt(where="prompt", kinds=dirty, step=step)
    for ref in refs:
        ref = _require_exact_str(ref, label="input_ref")
        dirty = non_fictional_pii(ref)
        if dirty:
            raise PersonalDataInPrompt(where="input_ref", kinds=dirty)
