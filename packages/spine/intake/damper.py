# §5.0 step (4) — the flood damper. The step the slice-close adversarial
# pass found ABSENT from the code and from every docket, whose named
# consequence is SEC-5: unbounded `unverified` intake × per-tripwire
# handoff-with-human-confirmation is a **denial-of-service on the campus
# safety desk**.
#
# THREE LAWS SHAPE THIS DESIGN, and each one forecloses an easier option:
#
# 1. "no person-attached limit exists in v1 by structure, because any
#    such limit is a judgment and its machinery is not yet built" (§5.0,
#    §18's examples table). So the limiter keys on
#    **tenant × channel × tier × window** and NEVER on identity, IP, or
#    any per-person counter. The obvious rate-limiter — per-sender — is
#    the one the law forbids.
#
# 2. "overflow visibly queued and never dropped" + "no report is ever
#    silently lost — a dropped intake is a P1 incident by definition."
#    So the limiter is **admission control INTO the queue, never a
#    rejection**. Nothing here refuses, and nothing here raises on
#    volume. The fast path is protected; the report still lands.
#
# 3. "the overflow queue orders tripwire-lexicon and LEP/low-confidence-
#    language candidates first" (W5-P2) — because §5.1's LEP triage
#    floor is POST-intake, so without this an unverified LEP report
#    starves at the intake layer beneath the very floor built for it.
#
# NO NEW STATE: the window count is DERIVED from the store's own recent
# history (reports + still-queued overflow). A counter table would be a
# second source of truth that could disagree with the record.
#
# SCOPE, DECLARED HONESTLY — the law has FIVE legs, and one of them is
# NOT closed here:
#
#   **SEC-5 REMAINS OPEN.** The law's rate-limit clause names two
#   targets: `unverified` intake AND **safety-desk handoff issuance**.
#   Only the first is damped here. The §5.8 handoff is unbuilt, so it
#   cannot be limited yet — but SEC-5's actual mechanism is
#   *per-tripwire handoff-with-human-confirmation*, and leg 5's priority
#   ordering CONCENTRATES that attack: a flood seeded with emergency
#   words drains first and becomes handoffs first. So this commit damps
#   the volume and re-points the residue; it does not close SEC-5.
#   Closing it is the §5.8 slice's obligation, recorded in the ledger.
#
# THE GROWTH CONDITION, NAMED (door R3): the backlog clears only while
# arrivals stay UNDER the cap. Above it the queue grows without bound
# and the surface's "it will be picked up" stops being true — that
# threshold is precisely what leg 4's Registry-seeded alarm exists to
# catch, and `overflow_age_seconds` is the reading it will use. Until
# the founder ratifies the number, the age is observable and the
# condition is written down; it is not pretended away.
#
# ponytail: `drain_overflow(limit=N)` is uncapped by the window on
# purpose — a future STANDING worker must impose its own rate, or it
# re-opens the desk-side flood this cap exists to damp. Docketed with
# the worker.
#
# The remaining out-of-scope legs (this lands legs 2a, 3 and 5):
# the content-keyed near-duplicate throttle (leg 1) needs a short-clock
# key store keyed BEFORE a report exists — `intake_meta.report_meta` is
# keyed by report_id and cannot serve it — so it needs **migration
# 0009** (0008 is the read-path indexes) and lands as its own
# door-sized commit inside G-13. The queue-age ALARM (leg 4) needs a
# founder-ratified Registry seed and a pager wire; the wire exists
# since 2026-08-28 (the page lane, `paging.py`) but this alarm is not
# among its ruled triggers, and the SEED is still his — parked as Q-6
# with ranked recommendations, and `overflow_age_seconds` here makes
# the age observable, which is the half that can be honest without his
# number. Both are recorded in the ledger, not silently deferred.
import hashlib
import json
import logging
import re
import unicodedata
import uuid
from datetime import datetime

import psycopg

from packages.spine.intake.intake import PRIORITY_ORDER, engages, intake_report
from packages.spine.reasons import has_visible_character
from packages.spine.tenancy import assert_session_tenant

# Registry seeds — founder-ratifiable values, named here so his number
# replaces a constant rather than a design.
ADMISSION = {
    "unverified_per_window": 20,
    "window_seconds": 60,
}

# The law's claim order (W5-P2), DECLARED — never passed as a query
# parameter again. It appears in three places that must agree: here,
# inline in `_CLAIM_SQL` below, and in 0008's index expression. All
# three are pinned together by `test_claim_order_matches_the_law`,
# because the repo already learned this lesson one migration over —
# 0003's CHECK lists are pinned to the statespec enums with the comment
# "hand-verified once is free to drift silently; this is not."

# Registry seeds for the CONTENT-KEYED throttle (§5.0 step 4's first
# clause) — founder-ratifiable, named so his number replaces a constant
# rather than a design, exactly as ADMISSION is.
BURST = {
    # The 1st report IS the report; the 2nd is CORROBORATION; the 3rd
    # and beyond are a burst. Deliberately generous at the low end:
    # collapsing a second independent witness is the expensive mistake,
    # and queueing is cheap.
    "identical_tolerance": 2,
    # "expires with the burst" (§18) — every hit pushes this out, so the
    # key lives exactly as long as the burst continues and no longer.
    "window_seconds": 60,
}

_PUNCT_EDGE = re.compile(r"^\W+|\W+$", re.UNICODE)
_SPACE = re.compile(r"\s+")


def _ignorable(c: str) -> bool:
    """Carries no meaning a reader could see: format chars and the
    variation selectors. NEVER a nonspacing mark — in Thai, Devanagari,
    Hebrew and Arabic those ARE the word."""
    o = ord(c)
    return (unicodedata.category(c) == "Cf"
            or 0xFE00 <= o <= 0xFE0F or 0xE0100 <= o <= 0xE01EF)

# How many queued submissions a single arrival may carry forward.
_DRAIN_BATCH = 3

# THE WORLD, not the row. PUBLIC: the standing worker must classify
# failures by the same rule the drain does, and one definition is the
# only way that stays true.
# A failure of this class says nothing about the
# submission, so the row stays queued and claimable and drains when the
# world recovers. psycopg's own definition of InterfaceError is "an
# error related to the database INTERFACE rather than the database
# itself"; OSError subsumes TimeoutError and ConnectionError.
# SystemExit and KeyboardInterrupt are BaseException and slip past
# `except Exception` by construction, which is the behaviour we want.
# Everything OUTSIDE this set — DataError, IntegrityError,
# ProgrammingError, ValueError, KeyError, TypeError — is row-shaped, and
# stays poison. Widening here must never narrow that.
WORLD = (psycopg.OperationalError, psycopg.InternalError,
          psycopg.InterfaceError, OSError, MemoryError)

# NOT THE ROW EITHER, AND NOT THE WORLD (founder ruling 160's reading,
# 2026-09-30: "a missing permission is never filed as poison"). A privilege
# the connected role lacks says nothing about the submission, so the row
# stays queued with its words. It is kept OUT of `WORLD` on purpose: the
# standing worker backs off quietly and retries a world failure, and a
# missing grant does not heal by waiting, so it ends the worker loudly
# (`worker.run_forever` lets every non-WORLD error through) ~~and reaches
# the arriving member's request as the error it is.~~ — 2026-11-22 (#510
# round two, F4): the arriving member's request is not where it surfaces.
# `submit_report` catches `MISSING_RIGHT`, and only it, around its
# opportunistic drain, logs one line, and her submission goes on to its
# own disposition. A missing right is about the role, so it must not cost
# her report either.
# The class is SQLSTATE 42501, and PostgreSQL raises it for two causes: a
# grant the role lacks, and a row-security policy that refuses a write
# ("new row violates row-level security policy"; #510 round three ran
# one). Both are about the role's access, never the row or her report,
# so both are held here; the arrival's log line names the SQLSTATE and
# does not claim which.
MISSING_RIGHT = (psycopg.errors.InsufficientPrivilege,)
NOT_THE_ROW = WORLD + MISSING_RIGHT

_log = logging.getLogger(__name__)

# WHAT "ACTIVE" MEANS FOR A QUEUE ROW — ONE DEFINITION FOR EVERY READER
# (founder ruling 160, 2026-09-30: "every reader of the queue must agree on
# what 'active' means"). The runtime role cannot delete (0116), so a row
# that has left the queue STAYS in the table, marked `drained_at` and with
# the person's words removed (`_FINISH_SQL`). A row is active, i.e.
# waiting, while `drained_at IS NULL`: the claim, the backlog pressure
# count, the unchanneled sweep, the oldest-waiting age and the standing
# worker's channel reads all carry this predicate, and 0020/0023's
# `console.intake_backlog` has filtered on the same column since it was
# written. `drained_at` means "left the queue": landed as a report or an
# appeal, or carried to the dead letter.
ACTIVE = "drained_at IS NULL"

# A model-free floor heuristic — NOT language identification. §5.1's LEP
# handling is post-intake and model-fed; this only decides QUEUE ORDER.
# BOTH its error directions are named honestly, because the earlier
# comment claimed only one (door F7):
#   · terse English ("Broken window third floor east wing") trips the
#     ratio and is drained EARLY — harmless to that reporter, but it
#     dilutes the lane, so the ratio stays deliberately low;
#   · a SHORT unaccented non-English report ("La puerta no cierra")
#     falls under the word floor and is drained as `normal` — a real
#     miss, in the starvation class this leg exists to prevent. The
#     floor is 6 words because below that a stopword ratio is noise,
#     not signal. Closing that gap needs the content-key store (leg 1)
#     or the model (§5.1), and it is docketed, not pretended away.
_COMMON_EN = {
    "the", "a", "an", "is", "in", "on", "and", "to", "of", "it",
    "there", "not", "at", "my", "we", "for", "with", "this", "that",
    "has", "was", "are", "be", "from", "by", "about", "out", "up",
    "if", "can", "will", "please", "help", "i", "he", "she", "they",
    "you", "were", "been", "near", "under", "over", "into",
}


# Door F7: an iOS smart apostrophe, an em dash or an emoji is NOT
# language evidence, and flooding the LEP lane with ordinary
# mobile-typed English dilutes the very floor W5-P2 built. Normalise
# those away first — but NEVER fold accents (tripwire._fold does, which
# is why it cannot be reused here): the accent IS the signal.
_TYPOGRAPHIC = str.maketrans({
    "\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"',
    "\u2014": "-", "\u2013": "-", "\u2026": "...",
})


# **THIS FUNCTION'S ANSWER DEPENDS ON WHICH UNICODE TABLE THE
# INTERPRETER SHIPS** (⟢ 2026-08-30, the unicode-pin door's closing
# finding). `unicodedata.category` reads the table shipped with CPython.
# The measurements compared Python 3.12 (Unicode 15.0.0) and Python 3.14
# (Unicode 16.0.0). The required product checks now use 3.14, like the image.
#
# **THIS IS NOT A PRODUCTION INCIDENT FOR THIS FUNCTION, AND SAYING SO
# ACCURATELY MATTERS MORE THAN MAKING IT SOUND URGENT.** `Dockerfile`'s
# runtime stage — the last `FROM`, the one carrying the `uvicorn` CMD —
# is `FROM python:3.14-slim`, so on THIS leg the SHIPPING interpreter
# is on 16.0.0 and already has the behaviour door F7 intended.
#
# **THAT SENTENCE IS TRUE OF `_script_evidence` AND WAS ONCE READ AS A
# REASSURANCE ABOUT THE WHOLE INTAKE PATH** (⟢ same night, the
# unicode-table door's B1). It is not one. `tripwire._PATTERN`'s `\b`
# leg — the first branch of `priority_of` below, and the emergency
# lane — runs the OTHER WAY: there PRODUCTION is the interpreter that
# misses for the 5,026 code points measured there. Read the sweep
# lower in this block before taking any sentence here as a statement
# about the lane rather than about this function.
#
# The divergence below broke the former Python 3.12 support declaration.
# In #450 the founder set the package minimum to Python 3.14. The function
# still reads the interpreter's table.
#
# Driven on both, over all 1,114,112 code points, through this function:
#
#     _script_evidence(c) is TRUE for  1,106,017 code points at 15.0.0
#                                      1,105,273 code points at 16.0.0
#     difference: 744, ALL in one direction (TRUE at 15.0.0, FALSE at
#     16.0.0). Their category at 16.0.0: So 742 · Sm 2. Their category
#     at 15.0.0: Cn 744 — every one UNASSIGNED. First few: U+2427-2429
#     (SYMBOL FOR DELETE …), U+2FFC-2FFE (IDEOGRAPHIC DESCRIPTION …).
#
# An unassigned code point cannot be recognised as a symbol, so it is
# not stripped, so `ord(c) > 0x24F` reads it as script evidence. That
# runs through `_looks_lep_or_low_confidence` into `priority_of`:
# **`priority_of("… " + c)` returns `normal` on 16.0.0 and
# `lep_low_confidence` on 15.0.0 for all 744 of them.** A member's
# report lands in a different lane depending on which Python ran the
# intake, and nothing in this tree reds. `test_damper`'s
# `test_the_LANE_A_REPORT_LANDS_IN_MOVES_WITH_THE_UNICODE_TABLE` is the
# witness; it derives the comparison from `unicodedata.ucd_3_2_0`, the
# frozen second table every CPython carries, so it runs identically on
# both interpreters instead of being green on one and unrun on the other.
#
# **THE DIRECTION CONVICTS IT AGAINST DOOR F7's OWN INTENT** stated
# above: an emoji "is NOT language evidence, and flooding the LEP lane
# with ordinary mobile-typed English dilutes the very floor W5-P2
# built." On CI's older table those 744 symbols do exactly that
# dilution. **16.0.0's behaviour is the intended one; CI runs the other.**
#
# **THE RULING, AND WHY NOTHING WAS CHANGED HERE.** The obvious cure —
# strip `Cn` alongside `S`, on the ground that an unassigned code point
# is not language evidence either — was driven on both tables and it is
# REFUSED, on two counts:
#
#   1. It moves **819,533** verdicts on 16.0.0, the blessed table. That
#      is a policy change about what an unassigned code point MEANS to
#      the LEP floor, and that ruling is the founder's.
#   2. **It makes the defect worse at the very thing it targets.**
#      Cross-table divergence, measured bare-character over the whole
#      plane: current `strip S` **744** · `strip S + Cn` **5,068** ·
#      `strip nothing` **0** (but that moves 8,487 verdicts on 16.0.0
#      and undoes door F7 outright) · `allowlist letters+marks` **4,936**
#      — where "letters+marks" is stated exactly, because it was once
#      only a label: KEEP `c` iff `c.isalpha() or combining(c)`, drop
#      everything else, then the same `combining or ord > 0x24F` test.
#      That definition gives TRUE for 141,760 at 16.0.0 and 136,824 at
#      15.0.0; **141,760 − 136,824 = 4,936.**
#      The reason is that 4,924 code points became LETTERS across the
#      same bump and were `Cn` on the older table too; stripping `Cn`
#      silences those as well, and there are 6.6x more of them.
#
# **AND NO MEMORYLESS CURE WAS FOUND THAT CONVERGES THE OLDER TABLE
# ONTO THE NEWER ONE — which is a smaller claim than "none exists", and
# the smaller one is the one that was driven.** At 15.0.0 the 744 are
# property-indistinguishable from the overwhelming majority of
# unassigned code points, so any rule that catches them catches all
# `Cn`; only a hardcoded list of 744 could do
# better, and that is memory whose staleness is silent — the exact
# species struck out of `corpus_harness.py` the same night. The class is
# closed by ONE table running everywhere, not by a predicate here.
#
# **THIS PARAGRAPH ONCE SAID "DRIVEN, NOT ARGUED" AND THE ENUMERATION
# IT DESCRIBED HAD NOT BEEN RUN** (⟢ same night, the unicode-table
# door's M1). It claimed the 744 *"collapse into exactly ONE
# property-class … shared with the other 824,601 unassigned code
# points."* Run — a 42-slot vector over all 825,345 `Cn` at 15.0.0:
# category, combining, bidirectional, east_asian_width, mirrored,
# decomposition, name-exists, numeric/digit/decimal, the nine
# `str.is*`, `isidentifier`, `isascii`, `swapcase`, whether each of
# lower/upper/casefold/NFC/NFD/NFKC/NFKD is identity, the four
# `is_normalized` forms, and the nine `ucd_3_2_0` predicates:
#
#     distinct property-classes among ALL 825,345 `Cn`: **TWO**
#        764,241  first U+0378   |   61,104  first U+FA6E
#     what separates them: **east_asian_width** ('N' vs 'W') — and its
#        `ucd_3_2_0` twin. A predicate THIS FILE'S OWN LIST NAMES.
#     the 744: all 744 in the U+0378 class, 0 in the other.
#     **THE CLASS MINUS THE 744 = 763,497**, not 824,601. That figure
#        was `825,345 − 744`, i.e. ALL other `Cn` — which is not the
#        same thing as THE CLASS.
#
# **THE CONCLUSION SURVIVES AND THE SENTENCE DID NOT.** `east_asian_width`
# isolates nothing here — it splits `Cn` into two blocks, and the 744
# sit inside the larger one with 763,497 companions — so no memoryless
# rule separates them and the refusal above is untouched. But an
# enumeration is only a proof once it is run, and this one was written
# as though it had been. It is an exhaustive negative, printed unhedged,
# in the paragraph carrying this file's central refusal, and offered as
# the part a reader would not re-derive. The round that wrote it had
# retracted one exhaustive negative in another file the same night.
#
# **AND RUNNING IT COST A SECOND SENTENCE, IN A THIRD FILE.**
# `test_damper`'s witness said the 4,924 newly-lettered code points
# "are indistinguishable from the 744 there by any property
# `unicodedata` or `str` exposes." At 15.0.0 the 744 are `eaw 'N'`
# 744 / `'W'` 0, and the 4,924 are `'N'` 4,302 / **`'W'` 622** — so the
# same predicate separates 622 of them. **The cost argument survives on
# the 4,302 that it does not separate**, still 5.8x the 744 and still
# silenced by any `Cn` strip. Corrected in that file, with the drive.
#
# **THE REST OF THE INTAKE PATH — AND THE FIRST SWEEP THAT PRODUCED
# THIS LIST WAS THE WRONG SHAPE** (⟢ same night, the unicode-table
# door's B1). It read *"SWEPT RATHER THAN ASSUMED — TWO CLEAN, TWO
# NOT"*, over a list of five. **It asked which FUNCTIONS call
# `unicodedata`. The question it needed was which EXPRESSIONS read the
# table** — and `\b` is not a `unicodedata` call, so no sweep shaped
# like a grep for the module's name could reach it. It missed a leg in
# the emergency lane, in a file it had open in the same minute, whose
# divergence is the very number it printed two functions below.
#
# **RE-SWEPT BY PREDICATE.** AST walk over every `str`/`bytes` literal
# under `packages/spine/` outside `tests/`, matching the regex classes
# that read this table (`\b \B \w \W \s \S \d \D`) — **10 literals in 4
# files**. In a `bytes` pattern each is ASCII-only and table-independent;
# in a `str` pattern each is not:
#
#     pii.py x4 (`rb"…"`)                    bytes  — table-INDEPENDENT
#     proof/tsa.py `r"\s*[0-9a-fA-F]{4} - "`  str   — MEASURED, clean
#     damper.py `_SPACE = r"\s+"`             str   — MEASURED, clean
#     damper.py `_PUNCT_EDGE = r"^\W+|\W+$"`  str   — DIVERGES, 5,004
#     tripwire.py `_PATTERN`'s `\b` x3        str   — DIVERGES, 5,026
#
#   `\s` is **29 code points on BOTH tables, sha-identical over the
#   sorted set** — so the two `\s` legs are clean by measurement, not by
#   assumption. `\w` is 142,940 at 16.0.0 against 137,936 at 15.0.0:
#   **the 5,004.** `\d` is 760 against 680: the 80 newly-`Nd` inside it.
#
# **THE LIST, CORRECTED — EIGHT LEGS: THREE CLEAN, FOUR NOT, ONE
# CONTINGENT.** The old header said *"TWO CLEAN, TWO NOT"* over a list
# of five and the arithmetic never closed. Six bullets follow and two of
# them carry two legs each; every leg is counted into exactly one of the
# three words, so 3 + 4 + 1 = 8 and this header closes.
#
#   · `_ignorable` is table-INVARIANT across these two: **426** code
#     points on both. Clean. (The 426 is the WHOLE function, not the
#     `category(c) == "Cf"` leg the old parenthetical named — `Cf` is
#     170 on both tables, and the other 256 are the variation selectors
#     at U+FE00-FE0F and U+E0100-E01EF. One third of a definition was
#     standing in for all of it.)
#   · `_SPACE` and `proof/tsa.py`'s hexdump matcher read `\s`.
#     **Clean, measured: 29 on both.**
#   · **`tripwire_hit` HAS IT TWICE, AND ITS STAKES ARE THE HIGHEST HERE
#     — it is the FIRST branch of `priority_of` below.**
#     (a) `tripwire._fold` diverges for 95 code points; decorating a
#     keyword from the INSIDE, **372 of 384 (term, mark) pairs evade at
#     15.0.0 and 0 of 384 at 16.0.0** — and that 372 is a FLOOR of the
#     probe sentence, 378 under another carrier.
#     (b) **`_PATTERN`'s `\b`, WHICH THIS LIST ONCE MISSED, AND WHICH
#     RUNS THE OTHER WAY: 330 of 384 evade at 16.0.0 — the interpreter
#     that SHIPS — and 0 of 384 at 15.0.0**, all 330 landing in
#     `lep_low_confidence`. Whole plane, 5,026. Both disclosed at
#     `tripwire.py`, above `_fold` and above `_PATTERN` respectively.
#     2026-09-28 scope correction: these are prior-matcher measurements.
#     v1.6 implements September 2 ruling 14 for EXACT's leading boundary
#     only; see the dated correction above `_PATTERN`. No counts remeasured.
#   · `combining()` itself moved for 12 code points, all at U+0897 or
#     above, every one masked by the `ord(c) > 0x24F` test beside it —
#     so that masking is contingent, not structural.
#   · **`content_key` BELOW HAS THE SAME DEFECT AND ITS OUTPUT IS
#     PERSISTED.** See the note on that function: **5,030** code points
#     produce a different digest on the two tables — of which 5,004 are
#     that same `\w` class, the identical set, reached through `\W`.
#   · **`reasons.has_visible_character` has it too, with the widest
#     blast radius here**: it reads `str.isprintable()`, False for
#     unassigned and True for an assigned symbol — TRUE for 154,809
#     code points at 16.0.0 against 148,997 at 15.0.0, a **5,812**-code-
#     point divergence, all in one direction. It gates `_validate` here
#     and the rest of the tree: `has_visible_character(` appears **63**
#     times outside its own `def`, **58** of them outside `tests/`,
#     including `api/oidc`'s subject check
#     (`if not isinstance(subject, str) or not has_visible_character(subject)`).
#     The earlier note said *"~60 call sites"*, which was a true
#     approximation of a countable thing. Named, measured, NOT cured
#     here: different file, separable ruling.
#
# **WHAT THIS SWEEP STILL DOES NOT COVER**, said rather than implied:
# it is a sweep of REGEX word classes. `locale`, `str.format`,
# `encode('idna')`, collation and every other library that reads the
# same table without naming it are outside it. The predicate list is
# the right shape; this instance of it is not yet exhaustive.
#
# **APPENDED 2026-09-30 (ruling 127, EM-2; door 4738's A6) — NOT COUNTED
# INTO THE EIGHT ABOVE, WHICH ARE THIS SWEEP'S.** `priority_of`'s first
# branch is now `intake.engages`, and on a text that also reads
# `tripwire.reserved_word_hit`, which runs after `tripwire._fold` and adds
# three table-reading expressions of its own: (1) `[^\W_]`, the `\w`
# table; (2) `str.isdecimal` with `unicodedata.decimal`, which reads
# another script's digits as their values; (3) `str.casefold`. Driven over
# the whole plane on both tables (door 4738 on the prototype; maker 4759
# on the built function, the same counts): `c + "SOS"` is held on 15.0.0
# only for 5,026 code points and `"SOS" + c` for 5,030, with none held on
# 16.0.0 only; "911" written in 8 decimal-digit scripts is held on 16.0.0
# only (named by their digit zero: U+10D40, 116D0, 116DA, 11BF0, 16130,
# 16D70, 1CCF0, 1E5F1). The command: for
# every code point c, `reserved_word_hit(c + "SOS")` and
# `reserved_word_hit("SOS" + c)`, and 9-1-1 in every decimal-digit
# script, under python3.12 and python3.14, then the two sets compared.
# The Unicode tripwire defect remains open in #451.
# **APPENDED 2026-10-01 (door 4784's A4):** not exhaustive, and the
# direction splits. A third probe (each code point standing in for one
# character of a reserved word) holds 27 code points on 16.0.0 only and
# none on 15.0.0 only — the 11 OUTLINED LATIN CAPITALs the words spell
# with and the digits 1 and 9 of the same 8 scripts, listed at the
# matching note in `tripwire.py`. Beside the word 15.0.0 holds more;
# for these 16.0.0 does.
# **APPENDED 2026-10-31:** with label v1.15 the rule also holds a text of
# HELP alone; its three probes re-driven with "HELP" (three outlined
# capitals more, held on 16.0.0 only) are at the same note in `tripwire.py`.
def _script_evidence(text: str) -> bool:
    t = text.translate(_TYPOGRAPHIC)
    t = "".join(c for c in t
                if not unicodedata.category(c).startswith("S"))
    return any(unicodedata.combining(c) or ord(c) > 0x24F
               for c in unicodedata.normalize("NFD", t))


def _looks_lep_or_low_confidence(text: str) -> bool:
    if _script_evidence(text):
        return True  # non-Latin-1 script or genuinely accented text
    words = [w.strip(".,;:!?¿¡\"'").lower() for w in text.split()]
    if not words:
        return True
    # A short sentence carries too few function words to judge: "An
    # ordinary report about a door" is plain English with one hit. Below
    # the floor, only script evidence decides — guessing from ratio here
    # would mis-order the queue on sentence length, which is not a
    # language signal at all.
    if len(words) < 6:
        return False
    hits = sum(1 for w in words if w in _COMMON_EN)
    return (hits / len(words)) < 0.15


def priority_of(content_text: str, *,
                source_channel: str | None = None) -> str:
    """The lane a body belongs in, under TODAY's lexicon.

    PUBLIC since C4-3, and for `headroom`'s own reason: the quarantine
    read (`console/quarantine_read.py`) must show an operator which lane a
    DESTROYED report was in, and a second copy of this rule on the console
    would be a second answer to "is this an emergency" — the one question
    on that surface that decides whether a human acts.

    `source_channel` (ruling 127, EM-2): the first branch is the HOLD,
    `intake.engages`, and a reserved word sent by text engages only when
    the channel says it is a text. Keyword-only, so a positional mix-up is
    a `TypeError`; defaulting to `None` (the web's answer) keeps the
    one-argument callers' meaning. A caller that FORGETS it never loses the
    hold — `intake_report` computes that with its own channel — but it
    costs three things: the queue lane (a queued text waits behind LEP and
    older `normal` rows), the landed lane (restored only by
    `intake_report`'s floor on the hold, witnessed by `test_sms_inbound`
    W5), and the quarantine's displayed lane (witnessed by W4b).
    """
    if engages(content_text, source_channel):
        return "tripwire_lexicon"
    if _looks_lep_or_low_confidence(content_text):
        return "lep_low_confidence"
    return "normal"


ALLOWED_CHANNELS = {
    "member_web", "operator_console", "coordinator_relay", "campus_email",
    "outage_page", "perception_self_report",
    # Card 2 (the founder's channel pivot, 2026-08-05): SMS is a
    # REPORTING channel by his ruling — 0078 widened the schema CHECK by
    # exactly this word.
    "member_sms",
}
_ALLOWED_TIERS = {
    "authenticated_member", "operator", "coordinator_relay",
    "email_domain_verified", "unverified",
}


def _validate(*, source_channel: str, verification_tier: str,
              content_text, provenance, occurred_at=None) -> None:
    if (not isinstance(source_channel, str)
            or source_channel not in ALLOWED_CHANNELS):
        raise ValueError(f"unknown source_channel {source_channel!r}")
    if (not isinstance(verification_tier, str)
            or verification_tier not in _ALLOWED_TIERS):
        raise ValueError(f"unknown verification_tier {verification_tier!r}")
    # Refused BY DESIGN rather than by accident: without this, a null
    # body reached an AttributeError deep inside the priority
    # computation, after the lock and after the drain.
    if not isinstance(content_text, str) \
            or not has_visible_character(content_text):
        raise ValueError("content_text must be a non-empty string")
    # Door R4-B: entry validated 3 of the 5 fields it persists, so a bad
    # provenance was accepted and the reporter was told "queued — it
    # will be picked up" when it silently never would be. Refuse it
    # while the reporter is still there to be told.
    if not isinstance(provenance, dict):
        raise ValueError("provenance must be an object (§5.0)")
    for leg in ("source", "chain"):
        if leg not in provenance:
            raise ValueError(
                f"provenance must carry {{source, chain, time}} — "
                f"missing {leg!r} (§5.0)")
    # Door R5-B: R4-B named provenance AND occurred_at; I moved only
    # one, so a bad timestamp still enqueued and the reporter was told
    # "queued" for something that would only ever dead-letter.
    if occurred_at is not None:
        if isinstance(occurred_at, str):
            try:
                datetime.fromisoformat(occurred_at)
            except ValueError:
                raise ValueError(
                    "occurred_at must be an ISO-8601 timestamp") from None
        elif not isinstance(occurred_at, datetime):
            raise ValueError("occurred_at must be a timestamp or None")


# THE ~~TWO~~ THREE HOT STATEMENTS, as constants — because a plan test that
# explains a COPY of the query proves nothing about the query. These are
# the statements the damper issues on the arrival path, and
# `test_admission_count_is_indexed_at_flood_scale` /
# `test_drain_claim_is_indexed_at_flood_scale` /
# `test_appeal_count_is_indexed_at_flood_scale` EXPLAIN these exact
# strings. Change one and the plan test moves with it by construction.
# (The third, `_APPEAL_COUNT_SQL`, joined with the appeal — ruling 252;
# door 5064's A9 — and is served by 0132's `appeals_by_clock`.)
_ADMISSION_COUNT_SQL = (
    "SELECT count(*) FROM spine.reports "
    "WHERE tenant_id = %s AND source_channel = %s "
    "AND verification_tier = 'unverified' "
    "AND received_at > now() - make_interval(secs => %s)")

# The claim reads the queue in the LAW's order — tripwire-lexicon, then
# LEP/low-confidence, then normal (W5-P2). That order is not the text
# collation's, so it is carried by `array_position`.
#
# THE LIST IS WRITTEN HERE, INLINE, AND NOT BOUND AS A PARAMETER — and
# that is the whole design, not a formatting choice. It is a constant of
# the LAW, never caller input, so nothing is gained by binding it and
# one large thing is lost: no index can serve an ORDER BY on a function
# of a bound parameter, and the plan stayed a full scan plus a sort of
# the tenant's entire queue, per row claimed, on the arrival path. Bound
# it and 0010's `intake_overflow_claim_by_channel` silently stops
# being used.
#
# The alternative — moving the order into an ENUM so the ORDER BY could
# be two plain columns — was written and REFUSED at the door, on the
# ground that matters more than the plan: with the order in the TYPE, an
# old schema under new code sorts alphabetically, which puts the
# EMERGENCY LAST, silently, while every call returns success. With the
# order in the STATEMENT, a schema skew can only make this claim SLOW.
# Never trade a loud failure for a quiet one to buy a prettier query.
#
# AND IT IS SCOPED TO ONE CHANNEL (0010). The cap is
# `tenant × channel × tier × window`; a claim scoped only to `tenant`
# forced every caller to decide a PER-CHANNEL budget for rows it could
# not aim, which admits exactly two moves and both are defects — guess
# high and the cap multiplies, guess low and a channel at its cap
# freezes every other channel's queue. Nine cures oscillated between
# those horns before the axis was fixed here instead.
_CLAIM_SQL = (
    "SELECT overflow_id, payload, priority, enqueued_at "
    "FROM spine.intake_overflow "
    "WHERE tenant_id = %s AND source_channel = %s AND " + ACTIVE + " "
    "AND (not_before IS NULL OR not_before <= now()) "
    "ORDER BY array_position("
    "ARRAY['tripwire_lexicon','lep_low_confidence','normal']::text[], "
    "priority), enqueued_at LIMIT 1 FOR UPDATE SKIP LOCKED")

# Batch twin of `_CLAIM_SQL` used when `_drain_locked` runs inside an already-
# open caller transaction (`INTRANS`, e.g. `POST /api/reports`'s
# `_receive_ordinary_web_report`): claims up to `limit` rows in the exact same
# index-backed law order so all batch `staging_quarantine` and `spine.cards`
# locks can be pre-acquired in strict ascending order before landing any row.
_CLAIM_BATCH_SQL = _CLAIM_SQL.replace("LIMIT 1 ", "LIMIT %s ")


# The backlog read, BOUNDED (door P2-1). The first version of this
# counted the tenant's whole queue and the migration excused it as an
# unfixable O(queue) ceiling — "a counter table would be a second source
# of truth". That was a false dichotomy: the damper never needs the
# COUNT, only the predicate `landed + queued >= cap`, so counting past
# `cap` buys nothing. Capping the count at `cap` is DECISION-IDENTICAL,
# provably: if queued >= cap then landed + cap >= cap holds for every
# landed >= 0, exactly as landed + queued >= cap does; and if
# queued < cap the two are the same number. `queued` is used in that
# comparison and nowhere else — `headroom` reads only `landed`.
#
# It mattered because `window_counts` runs TWICE per submission, so
# unbounded it made the defence's own work Θ(arrivals × queue) — growing
# quadratically in the flood, which is the disqualifying property this
# whole slice exists to remove.
_BACKLOG_COUNT_SQL = (
    "SELECT count(*) FROM ("
    "SELECT 1 FROM spine.intake_overflow WHERE tenant_id = %s AND "
    + ACTIVE + " LIMIT %s) q")

# THE MARK AND THE SCRUB, ONE STATEMENT (founder ruling 160, 2026-09-30:
# "a drained row is marked terminal and the person's words are removed from
# it in the same transaction as its transfer"). Every way a row leaves the
# queue runs it inside the transaction that carries the row away: the
# drain's landing, the drain's dead letter, the unchanneled sweep's dead
# letter. Nothing is deleted; the runtime role cannot (0116).
#
# WHAT A DONE ROW KEEPS, and why none of it is her words or her contact:
# `overflow_id` and `tenant_id` (identity and the RLS key); `priority`
# (the lane the law sorted it in, which ruling 172 keeps until removal);
# `enqueued_at` and
# `not_before` (the queue's own clocks); `drained_at` (the mark); and the
# payload cut to the one key `source_channel` is GENERATED from, so the
# column keeps naming the door it came through — only when that is a
# lawful channel word (the column is NULL otherwise, and then the payload
# is `{}`, because an unlawful channel string is whatever was written).
# WHAT IS REMOVED: everything else in the payload — her words
# (`content_text`), her contact (`reporter_ref`), her own "when"
# (`occurred_at`), `provenance`, `verification_tier`, and an appeal's
# `where`/`when`/`report_id`, and a web row's `queued_report_id`.
# ONE KEPT IDENTIFIER IS NOW ALSO HERS (#485): a web row reserved at
# queueing has `overflow_id` equal to her report's id. That is an id and
# not her words or her contact, and it is what lets her one reference lead
# from the queue to her report.
#
# The `AND drained_at IS NULL` guard makes the mark happen ONCE: a row
# another transaction finished first matches nothing, and the caller
# treats that as "not mine to finish".
_FINISH_SQL = (
    "UPDATE spine.intake_overflow SET drained_at = now(), "
    "payload = CASE WHEN source_channel IS NULL THEN '{}'::jsonb "
    "ELSE jsonb_build_object('source_channel', source_channel) END "
    "WHERE tenant_id = %s AND overflow_id = %s AND " + ACTIVE + " "
    "RETURNING overflow_id")


def _finish_queued_row(cur, *, tenant_id: str, overflow_id) -> bool:
    """Mark one queue row done and remove the person's words from it, in
    the caller's transaction. True when this call finished it; False when
    it was already done (or is not this tenant's to see)."""
    cur.execute(_FINISH_SQL, (tenant_id, overflow_id))
    return cur.fetchone() is not None

# THE APPEAL IS A REPORT-CLASS WRITE ON THE WEB DOOR (ruling 252; door 5050's
# B1): an appeal writes permanent rows, so every appeal landed in the window
# is load against `member_web`'s cap exactly as a landed report is.
# ~~Anchored appeals are not counted: each needs a receipt token, and only an
# admitted report mints one.~~ — doors 5063 and 5064, B1: one receipt bounded
# nothing once its words tripped the wire, so anchored appeals count too, and
# an anchored alarm is gated by this cap (`appeal.submit_appeal`).
_APPEAL_COUNT_SQL = (
    "SELECT count(*) FROM spine.appeals WHERE tenant_id = %s "
    "AND created_at > now() - make_interval(secs => %s)")


def window_counts(conn, *, tenant_id: str,
                   source_channel: str) -> tuple[int, int]:
    """(landed_in_window, queued_backlog_bounded_at_cap).

    Returned SEPARATELY, and that separation is load-bearing (door
    R2-1): the backlog is pressure for the ADMISSION decision, but it
    must never gate the DRAIN, or a queue at or past the cap can never
    empty and one flood bricks member intake forever.

    The backlog reading SATURATES at `cap` — see `_BACKLOG_COUNT_SQL`.
    It is a pressure signal, not a census. Said exactly (door F5): after
    the saturation NOTHING here reads the queue's true SIZE, and
    `overflow_age_seconds` does not either — it reads the queue's AGE,
    which is the quantity leg 4's alarm watches. That is defensible
    (every row is visibly in the table; nothing is lost) but it is not
    the same quantity, and the two must not be spoken of as one.
    """
    secs = ADMISSION["window_seconds"]
    cap = ADMISSION["unverified_per_window"]
    with conn.cursor() as cur:
        cur.execute(_ADMISSION_COUNT_SQL, (tenant_id, source_channel, secs))
        landed = cur.fetchone()[0]
        if source_channel == "member_web":
            cur.execute(_APPEAL_COUNT_SQL, (tenant_id, secs))
            landed += cur.fetchone()[0]
        # NO age filter (door F1): an old backlog is still load. With
        # a window filter here, an unbounded queue stopped registering
        # after 60s and the door reopened at full rate while the queue
        # grew forever.
        cur.execute(_BACKLOG_COUNT_SQL, (tenant_id, cap))
        queued = cur.fetchone()[0]
    return landed, queued


def content_key(text: str) -> bytes:
    """A stable digest of the NORMALISED report body.

    Not a person-key and not a re-identifier: derived from the words
    alone, living behind the sequestration wall on a short clock. See
    0011's header for why it carries no salt.

    HOW NEAR IS "NEAR": not very, and the law knows it. This collapses
    THE SAME REPORT arriving repeatedly — not two people describing one
    event in their own words. That is not a gap being smuggled past;
    §5.0 step 4 names the evasion and its answer in one breath —
    "varied-content reports evade the content-keyed throttle" — which is
    precisely why the structural rate limit exists alongside it. This
    clause is the cheap first line; the cap is the backstop.
    """
    # **THIS DIGEST MOVES WITH THE UNICODE TABLE, AND UNLIKE THE LANE
    # ABOVE IT IS WRITTEN TO THE DATABASE** (⟢ 2026-08-30, the
    # unicode-pin door's closing finding, swept here; OPEN, not cured —
    # the support ruling is in the block above `_script_evidence`). Driven on
    # both measured tables, appending each of the 1,114,112 code points to
    # one body: **5,030 produce a different key at 15.0.0 (Python 3.12)
    # than at 16.0.0 (Python 3.14)**, and
    # the divergence runs through TWO channels, not one:
    #   · `_PUNCT_EDGE`'s `\W` class, which is `str`'s word-character
    #     table: **5,004** code points change class between the two. An
    #     unassigned trailing code point is stripped as punctuation;
    #     the same code point, once assigned, is kept. The 5,004 are
    #     **4,924 that became LETTERS plus 80 that became DIGITS
    #     (`Nd`)** — `\w` is alphanumerics, so both halves move it.
    #   · **NFKC alone, for 26 code points — NOT "casefold, for 26
    #     newly-CASED letters"** (⟢ same night, the unicode-table door's
    #     m1: the count was right, the noun was wrong, in a round about
    #     letterhood). They are U+1CCD6-U+1CCEF, OUTLINED LATIN CAPITAL
    #     LETTER A..Z, **category `So` at 16.0.0 — symbols, not letters
    #     — and `Cn` at 15.0.0. NONE of them is cased on either table**
    #     (`casefold(c) != c` holds for 0 of 26 at both). The channel is
    #     NFKC on its own: `NFKC(U+1CCD6)` is `'A'` at 16.0.0 and the
    #     unchanged code point at 15.0.0, so `.casefold()` downstream
    #     meets an ASCII capital on one table and a symbol on the other.
    #
    # **THAT 5,004 IS THE SAME SET `tripwire._PATTERN`'s `\b` READS, AND
    # THIS NOTE HELD IT FIRST** (⟢ the same door's B1). `\b` is the edge
    # of `\w`; `\W` is its complement; one class, one flip set. Driven
    # both ways, the sorted flip sets are byte-identical — sha256
    # `3f940e4e…` for the `\w` class and for `\bgas\b` alike, and that
    # 5,004 is a strict subset of this function's 5,030, the remainder
    # being exactly the 26 above. **The measurement that convicted the
    # emergency lane was printed here, against this function, and not
    # carried one file over.** It is carried now, in both directions.
    #
    # **The consequence is not a wrong answer, it is a MISSED MATCH that
    # persists**: a key written by one interpreter and looked up by
    # another never collides, so the burst throttle silently stops
    # counting a repeat across a Python upgrade. Nothing reds on it.
    # **THE EXPOSURE IS OBSERVED, NOT REASONED, AND IT IS BOUNDED BY A
    # CLOCK.** The digest is the primary key the burst count collides
    # on: `0011_content_keys.sql` declares
    # `PRIMARY KEY (tenant_id, source_channel, content_key)` and
    # `record_content_key` below counts through `ON CONFLICT` on exactly
    # that key. **The one bound this note used to leave unstated is the
    # CLOCK**: `record_content_key` writes
    # `expires_at = now() + make_interval(secs => BURST["window_seconds"])`
    # and `window_seconds` is **60**, pushed out again on every hit. So a
    # mixed-interpreter deployment loses burst collapse only for as long
    # as the burst itself lives — at most 60 seconds of silence per key,
    # not indefinitely. That narrows the blast radius without touching
    # the mechanism, and it is a bound the earlier note reasoned toward
    # and never stated.
    #
    # CASEFOLD FIRST. `"İ".casefold()` is `i` + U+0307, a COMBINING
    # mark — so a strip that ran before casefold left casefold's own
    # output untouched and `İstanbul` never matched `istanbul`.
    t = unicodedata.normalize("NFKC", text).casefold()
    # DROP ONLY WHAT CARRIES NO MEANING. The first version dropped every
    # `Mn` (nonspacing mark), and a door showed what that costs: NFKC
    # composes Latin accents, so English and Spanish were unharmed and
    # the damage fell ENTIRELY on scripts where marks are LEXICAL.
    # Thai มีเสือในอาคาร ("there is a TIGER in the building") and
    # มีเสื้อในอาคาร ("there is a SHIRT in the building") collapsed to one
    # key. So did ประตูไม่ล็อค and ประตูไมล็อค — the NEGATION. So did
    # Devanagari कर्म/करम, Hebrew niqqud and Arabic harakat.
    #
    # Three mechanisms aimed at one population at once: the tripwire
    # lexicon is EN+ES only, so a non-English emergency is not carved
    # out of the throttle; the mark-strip made false collapse likely for
    # exactly those bodies; and a collapsed row is `lep_low_confidence`,
    # the lane W5-P2 built so that "an unverified LEP report could
    # starve at the intake layer" would not happen. Format characters
    # and variation selectors carry no meaning; marks do.
    t = "".join(c for c in t if not _ignorable(c))
    # Whitespace REMOVED, not collapsed: a zero-width space between
    # words leaves no space at all once dropped, so `the<ZWSP>gate` must
    # normalise the same as `the gate`.
    t = "".join(t.split())
    stripped = _PUNCT_EDGE.sub("", t)
    # …and when normalising leaves NOTHING, the body is its own key: an
    # all-symbol body (`!!!`, `🔥🔥🔥`) or an all-invisible one otherwise
    # hashed the empty string and every such report shared one key.
    return hashlib.sha256((stripped or t or text).encode("utf-8")).digest()


def record_content_key(conn, *, tenant_id: str, source_channel: str,
                       key: bytes) -> int:
    """Count this content within its burst; return how many times seen.

    **THE CALLER MUST HOLD the arrival path's advisory lock for this
    tenant × channel.** Not a style note: a door built the schedule that
    proves it. Without the lock, transaction B's expiry DELETE cannot
    see transaction A's uncommitted row, so B's `ON CONFLICT` lands on a
    row already expired at B's `now()` and returns 2 where 1 is correct
    — an expired burst still counting. This function is public and
    `worker.py` is the obvious next caller, so the requirement is stated
    here rather than left in the caller's shape.

    The CASE restores that safety belt. I deleted it once, having
    reasoned that the DELETE above removes every expired row so the
    conflict can only hit a live one. That reasoning was right about the
    LOCKED path and wrong in general — a DELETE only removes what its
    own snapshot can see. Recording the correction rather than the
    conclusion: the branch is reachable, and "I sabotaged it and nothing
    failed" proved only that the suite runs serially.

    THE EXPIRY DELETE IS SCOPED TO THIS ROW, and that is a retreat made
    on purpose. Tenant-wide it took row locks across EVERY channel and
    held them for the rest of `submit_report`'s transaction — measured
    blocking an `outage_page` arrival 1.71s behind a `member_web` one —
    which is the exact cross-channel coupling 0010 and the worker exist
    to abolish. A PK seek cannot do that. What the retreat costs is
    honest and named in `sweep_expired_keys`: the write path can only
    ever enforce the clock for the key it touches.
    """
    secs = BURST["window_seconds"]
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO intake_meta.content_keys "
            "(tenant_id, source_channel, content_key, expires_at) "
            "VALUES (%s, %s, %s, now() + make_interval(secs => %s)) "
            "ON CONFLICT (tenant_id, source_channel, content_key) "
            "DO UPDATE SET seen_count = CASE "
            "  WHEN content_keys.expires_at < now() THEN 1 "
            "  ELSE content_keys.seen_count + 1 END, "
            "expires_at = now() + make_interval(secs => %s) "
            "RETURNING seen_count",
            (tenant_id, source_channel, key, secs, secs))
        return cur.fetchone()[0]


def headroom(conn, *, tenant_id: str, source_channel: str) -> int:
    """How many more `unverified` reports this window admits.

    ONE definition, because there were briefly two: the standing worker
    recomputed `cap - landed` for itself, so a change to the admission
    rule would have moved the arrival path and left the worker damping
    to the old law. The law's arithmetic lives here and both callers ask.
    """
    landed, _queued = window_counts(conn, tenant_id=tenant_id,
                                    source_channel=source_channel)
    return ADMISSION["unverified_per_window"] - landed


def submit_report(conn, *, tenant_id: str, source_channel: str,
                  reporter_ref, verification_tier: str,
                  content_text: str, provenance: dict,
                  occurred_at=None, report_id=None,
                  _drain: bool = True) -> dict:
    """The damped intake door. Returns a disposition — NEVER a refusal.

    `admitted`  → the report landed on the sealed path immediately.
    `overflowed`→ the report is VISIBLY QUEUED with its priority and
                  will land when drained. It is not lost, and the
                  reporter is owed an honest "received, not yet
                  processed" — which the surface must say.

    THE QUEUED WEB REPORT'S ID (#485): a fresh `member_web` filing that
    queues reserves its report's id here, so its `overflow_id` IS the id
    the drain (or a re-admission) later files the report under; the
    payload carries it as `queued_report_id`. `report_id` is a
    re-admission's: the id the row reserved when it was first queued. It is
    filed under that id when admitted, and when queued again it rides the
    new row's payload, whose `overflow_id` the database picks (the finished
    first row already holds the id). Nothing else reserves an id.
    """
    # Validate BEFORE anything is enqueued (door R2-2's root cause): the
    # overflow path used to accept unvalidated input, so the queue could
    # hold a row the drain would choke on forever — and that choke landed
    # on whichever member happened to arrive next.
    _validate(source_channel=source_channel,
              verification_tier=verification_tier,
              content_text=content_text, provenance=provenance,
              occurred_at=occurred_at)
    # Parse ONCE (door R6): `fromisoformat` accepts shapes `timestamptz`
    # does not (ISO week dates), so validating the string and then
    # persisting the same string let entry and storage disagree — the
    # reporter was told "queued" for something that could only
    # dead-letter. Normalising here makes the two speak one dialect by
    # construction, which shuts the class rather than the instance.
    if isinstance(occurred_at, str):
        occurred_at = datetime.fromisoformat(occurred_at)

    # ponytail: the advisory lock serialises admission per
    # tenant × channel — measured ~7ms per queued submission, so ~7s at
    # 1000-way concurrency, and `hashtext` is int4 so two keys can
    # collide and serialise against each other (harmless to
    # correctness). Known ceiling, named rather than discovered later;
    # the upgrade path is a partitioned counter if a tenant ever
    # approaches it.
    # ponytail: 2026-09-30 (ruling 127, EM-2) — no new lock, and the rule
    # adds compute inside this one on `member_sms` only: at most three
    # `reserved_word_hit` calls for the arrival (the carve-out, the lane,
    # the landing) and one per queued text it drains (at most
    # `_DRAIN_BATCH`). At the 20,000-character field cap door 4738 measured
    # 2.1–7.9 ms a call on its prototype, and maker 4759 1.25–4.07 ms on the
    # built function (python 3.14, the door's four bodies), beside
    # 9.47–12.20 ms per `tripwire_hit` in the same run. Ceiling: the text
    # is folded once per call; the upgrade is one `engages` result
    # threaded from here into `intake_report` if the lock's hold time
    # ever matters.
    # ONE DECISION, ONE LOCK (door F6): the read-then-write was a
    # check-then-act race — 40 simultaneous submissions each read a load
    # below the cap and all admitted, so the real cap was cap + workers.
    # A transaction-scoped advisory lock keyed on the SAME structural
    # axis as the limiter itself (tenant × channel — never a person)
    # makes the decision serial without a lock table.
    cap = ADMISSION["unverified_per_window"]
    # OPPORTUNISTIC DRAIN (door F1; W6-3 deadlock cure #2108): run each
    # drained overflow row in its OWN top-level transaction when the
    # connection is idle so `spine.cards FOR SHARE` locks acquired for row
    # O1 commit and release BEFORE row O2 is claimed (preventing AB-BA
    # deadlocks `40P01` against concurrent multi-card `readmit_quarantined`
    # when O1 links to C_high and O2 links to C_low < C_high). Each per-row
    # transaction acquires the same `tenant:channel` advisory lock and
    # checks `cap - landed > 0` before claiming one row. Inside a caller-
    # managed enclosing transaction (`INTRANS`), cap opportunistic drain to
    # `limit=1` so two overflow rows never retain card locks together.
    drained_top_level = False
    if _drain and _conn_is_idle(conn):
        drained_top_level = True
        try:
            for _ in range(_DRAIN_BATCH):
                with conn.transaction():
                    with conn.cursor() as cur:
                        cur.execute(
                            "SELECT pg_catalog.pg_advisory_xact_lock("
                            "pg_catalog.hashtext(%s))",
                            (f"{tenant_id}:{source_channel}",))
                    landed, _queued = window_counts(
                        conn, tenant_id=tenant_id,
                        source_channel=source_channel)
                    if cap - landed <= 0 or _queued == 0:
                        break
                    status, _item = _drain_one_locked(
                        conn, tenant_id=tenant_id,
                        source_channel=source_channel)
                    if status == "empty":
                        break
        except MISSING_RIGHT as exc:
            _log.warning(
                "intake: the opportunistic drain on %s was refused by "
                "an access rule (%s, SQLSTATE %s insufficient_privilege"
                "); this arrival goes on and the queue waits for the "
                "standing worker",
                source_channel, type(exc).__name__, exc.sqlstate)

    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(
                "SELECT pg_catalog.pg_advisory_xact_lock("
                "pg_catalog.hashtext(%s))",
                (f"{tenant_id}:{source_channel}",))

        # Nested caller-owned transaction path (e.g. `POST /api/reports`'s
        # `_receive_ordinary_web_report`): still drains up to
        # `min(_DRAIN_BATCH, headroom)` rows, using `_drain_batch_in_tx` to
        # pre-lock all batch `staging_quarantine` rows (ASC) and `spine.cards`
        # rows (ASC) BEFORE landing row 1 so AB-BA deadlocks (`40P01`) remain
        # impossible.
        if _drain and not drained_top_level:
            landed, _queued = window_counts(conn, tenant_id=tenant_id,
                                            source_channel=source_channel)
            headroom = cap - landed
            if headroom > 0 and _queued > 0:
                try:
                    _drain_locked(conn, tenant_id=tenant_id,
                                  source_channel=source_channel,
                                  limit=min(_DRAIN_BATCH, headroom))
                except MISSING_RIGHT as exc:
                    _log.warning(
                        "intake: the opportunistic drain on %s was refused by "
                        "an access rule (%s, SQLSTATE %s insufficient_privilege"
                        "); this arrival goes on and the queue waits for the "
                        "standing worker",
                        source_channel, type(exc).__name__, exc.sqlstate)

        landed, queued = window_counts(conn, tenant_id=tenant_id,
                                        source_channel=source_channel)

        # §5.0 step 4's FIRST clause: a burst of near-duplicates is
        # COLLAPSED. It cannot mean DISCARDED — the same step says
        # "overflow visibly queued and never dropped… no report is ever
        # silently lost; a dropped intake is a P1 incident by
        # definition" — so a near-duplicate past the tolerance is moved
        # OFF THE FAST PATH AND INTO THE QUEUE: visibly queued, drained
        # in the law's order, never lost. That protects the fast path,
        # and therefore the safety desk, from a same-content burst.
        #
        # The OTHER half of "collapsed" — many reports becoming ONE desk
        # item carrying a corroboration count — needs §5.2's card merge,
        # which is unbuilt. This lands the admission half and says so.
        #
        # **THE SAFETY CARVE-OUT, and the most important line in this
        # leg: a tripwire-lexicon hit is NEVER content-throttled.** Two
        # people reporting "there is a fire in the west stairwell"
        # inside one minute is CORROBORATION OF AN EMERGENCY, and
        # queueing the second because it resembles the first would be
        # exactly backwards on the gravest path this system has.
        #
        # That carve-out is safe, and here is WHY rather than an
        # assurance that it is: the structural cap still binds every one
        # of those reports. The carve-out removes only the `burst` term
        # below — `landed + queued >= cap` is untouched — so a flood of
        # identical emergency-worded junk still lands at most `cap` per
        # window and the desk's load is unchanged. What it buys is that
        # the SECOND genuine witness to a fire is not treated as noise.
        # What it costs is nothing the cap was not already paying for.
        # …and NOT once the cap has already decided (door P3-10): under
        # the varied-content flood the law says evades this throttle,
        # the only measurable output was hundreds of digests of members'
        # words written into the sequestered store for content that will
        # never repeat. Write nothing the decision cannot use.
        # 2026-09-30 (ruling 127, EM-2): the carve-out is the HOLD's, so a
        # texted reserved word — a third "SOS" inside a minute is
        # corroboration too — is never content-throttled either.
        burst = 0
        if (verification_tier == "unverified" and landed + queued < cap
                and not engages(content_text, source_channel)):
            burst = record_content_key(
                conn, tenant_id=tenant_id, source_channel=source_channel,
                key=content_key(content_text))
        # ONCE. `priority_of` was evaluated only on the overflow
        # branch (and twice on it), so a report ADMITTED on the fast
        # path — the common case, and every case when there is no flood
        # — carried no tier at all and §5.1a(iv)'s floor had nothing to
        # sort by. Two call sites on two branches can also disagree.
        priority = priority_of(content_text, source_channel=source_channel)
        damped = (verification_tier == "unverified"
                  and (landed + queued >= cap
                       or burst > BURST["identical_tolerance"]))
        if not damped:
            out = intake_report(
                conn, tenant_id=tenant_id, source_channel=source_channel,
                reporter_ref=reporter_ref,
                verification_tier=verification_tier,
                content_text=content_text, provenance=provenance,
                occurred_at=occurred_at, intake_priority=priority,
                report_id=report_id)
            return {"disposition": "admitted", **out}

        payload = {
            "source_channel": source_channel, "reporter_ref": reporter_ref,
            "verification_tier": verification_tier,
            "content_text": content_text, "provenance": provenance,
            "occurred_at": occurred_at.isoformat() if hasattr(
                occurred_at, "isoformat") else occurred_at,
        }
        # A row the BURST collapsed is not claimable until that burst
        # expires (0012); a row the CAP queued is claimable at once.
        # Without this the throttle shed exactly one report ever,
        # because the next arrival's opportunistic drain re-landed it.
        # …and NEVER for a lane the law protects. Deferral pushes a row
        # behind every claimable one, so deferring an
        # `lep_low_confidence` row reinstates exactly the starvation
        # W5-P2 exists to prevent — measured: an LEP row queued FIRST
        # lost to five later `normal` rows. A tripwire row is already
        # carved out of the burst count entirely; this carves out the
        # other protected lane from the DEFERRAL.
        deferred = (burst > BURST["identical_tolerance"]
                    and priority == "normal")
        # #485: the id her report will be filed under, fixed now (see the
        # docstring). Only a fresh web filing reserves one and keys its row
        # by it; a re-admission carries the id it already holds.
        key = (uuid.uuid4() if report_id is None
               and source_channel == "member_web" else None)
        if report_id is not None or key is not None:
            payload["queued_report_id"] = str(report_id or key)
        with conn.cursor() as cur:
            cur.execute(
                # `source_channel` is GENERATED from the payload (0010)
                # and must NOT be written here: ONE source of truth, so
                # the sweep and the drain can never disagree about what
                # channel a row belongs to.
                "INSERT INTO spine.intake_overflow "
                "(overflow_id, tenant_id, payload, priority, not_before) "
                "VALUES (COALESCE(%s::uuid, gen_random_uuid()), %s, %s, %s, "
                "CASE WHEN %s THEN now() + make_interval(secs => %s) END) "
                "RETURNING overflow_id",
                (key, tenant_id, json.dumps(payload), priority, deferred,
                 BURST["window_seconds"]))
            overflow_id = cur.fetchone()[0]
    # For a fresh web filing, `overflow_id` is the reserved report id.
    return {"disposition": "overflowed", "overflow_id": str(overflow_id)}


def _open_queued_appeal(conn, tenant_id: str, payload: dict,
                        queued_at) -> dict:
    """A queued ~~un-anchored~~ appeal — door 5064's A4: un-anchored, or an
    anchored alarm ~~opened by its receipt token's hash, which the door
    proved before it queued~~ (round 5b, 2026-10-12: by the report id the
    door read from her receipt before it queued, the receipt itself never
    queued) (`appeal.submit_appeal`) — opened at the
    drain by the appeal organ (imported here, late: `appeal.py` imports
    this module). ponytail: a
    POISONED appeal row takes the queue's dead-letter path like a report's,
    and a re-admission would file it as a report; an appeal-aware readmit
    when one is ever quarantined."""
    from packages.spine import appeal
    said = payload["appeal"]
    return appeal.open_appeal(
        conn, tenant_id=tenant_id, by=payload["reporter_ref"],
        words=payload["content_text"], where=said.get("where"),
        when=said.get("when"), report_id=said.get("report_id"),
        # the moment it was RECEIVED survives the queue, as the report
        # branch's `arrived_at` keeps it (door F5; door 5064's A8)
        provenance={**payload.get("provenance", {}),
                    "time": payload.get("provenance", {}).get("time")
                    or queued_at.isoformat()})


def drain_overflow(conn, *, tenant_id: str, source_channel: str,
                   limit: int = 20) -> list[dict]:
    """Drain ONE CHANNEL in the law's own order — atomically, row by row.

    `source_channel` is REQUIRED (0010): the cap is per channel, so a
    claim that could not be aimed at one forced every caller to guess a
    budget, and both possible guesses were defects.

    EACH row is CLAIMED and LANDED and FINISHED inside ONE transaction
    (door F3): `FOR UPDATE SKIP LOCKED` so two drainers can never take
    the same row, and the landing + the finish commit together so no
    crash schedule can land a report twice. A duplicate in the
    INSERT-only chain can never be removed, so it must never be written.

    ~~The row is DELETED rather than stamped (door F4): once the typed
    Report and its sealed event exist, THEY are the record — leaving the
    payload behind would keep the reporter's words and contact in a
    table no crypto-shred touches.~~ — founder ruling 160 (2026-09-30):
    the runtime role cannot delete (0116), so the row is MARKED
    (`drained_at`) and its words are REMOVED, in the landing's own
    transaction (`_FINISH_SQL` names what is scrubbed and what is kept).
    Door F4's point survives whole: once the Report exists it is the
    record, and the queue keeps none of her words or contact. A done row
    is not active (`ACTIVE`), and old done rows are removed by a
    maintenance role, never the runtime (ruling 172, #516).
    """
    return _drain_locked(conn, tenant_id=tenant_id,
                         source_channel=source_channel, limit=limit)


def _conn_is_idle(conn) -> bool:
    """True when `with conn.transaction():` opens and commits a real
    top-level transaction (releasing all row/advisory locks on exit) rather
    than a savepoint inside an enclosing caller-managed transaction."""
    info = getattr(conn, "info", None)
    status = getattr(info, "transaction_status", None)
    if status is None:
        return bool(getattr(conn, "autocommit", False))
    return status == psycopg.pq.TransactionStatus.IDLE


def _extract_source_quarantine_ids(shield_meta: object) -> list[str]:
    """Return canonical sorted ancestor `quarantine_id`s from `_w6_3_shield`
    metadata (supporting both plural `source_quarantine_ids` and legacy
    singular `source_quarantine_id`)."""
    if not isinstance(shield_meta, dict):
        return []
    found: set[str] = set()
    raw_list = shield_meta.get("source_quarantine_ids")
    if isinstance(raw_list, list):
        for item in raw_list:
            if isinstance(item, str):
                canon = _canonical_uuid(item)
                if canon is not None:
                    found.add(canon)
    raw_one = shield_meta.get("source_quarantine_id")
    if isinstance(raw_one, str):
        canon = _canonical_uuid(raw_one)
        if canon is not None:
            found.add(canon)
    return sorted(found)


def _drain_one_locked(conn, *, tenant_id: str,
                      source_channel: str) -> tuple[str, dict | None]:
    """Claim and land (or dead-letter) AT MOST ONE row for `source_channel`.

    Returns `("drained", item)`, `("poison", None)`, or `("empty", None)`.
    """
    claimed: dict = {}
    item: dict | None = None
    try:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(_CLAIM_SQL, (tenant_id, source_channel))
                row = cur.fetchone()
            if row is None:
                claimed["empty"] = True
            else:
                overflow_id, payload, priority, queued_at = row
                claimed["id"] = overflow_id
                claimed["payload"] = payload
                # Strip internal W6-3 inheritance metadata before landing
                # so it never leaks into `reports.provenance`, `cards`, or
                # `events`, while keeping `claimed["payload"]` intact if
                # the row later dead-letters into `staging_quarantine`.
                shield_meta = None
                source_quarantine_ids: list[str] = []
                if isinstance(payload, dict) and _W6_3_SHIELD_KEY in payload:
                    payload = dict(payload)
                    shield_meta = payload.pop(_W6_3_SHIELD_KEY)
                    source_quarantine_ids = _extract_source_quarantine_ids(
                        shield_meta)
                # GLOBAL LOCK ORDER: `advisory_lock -> intake_overflow ->
                # staging_quarantine (ascending quarantine_id) ->
                # spine.cards (ascending card_id)`. Lock ALL ancestor source
                # quarantine rows BEFORE `_resolve_drain_w6_3_shield` locks
                # `spine.cards FOR SHARE` so drain and `readmit_quarantined`
                # share one acyclic lock order.
                if source_quarantine_ids:
                    with conn.cursor() as cur:
                        cur.execute(
                            "SELECT 1 FROM spine.staging_quarantine "
                            "WHERE tenant_id = %s "
                            "  AND quarantine_id = ANY (%s::uuid[]) "
                            "ORDER BY quarantine_id "
                            "FOR UPDATE",
                            (tenant_id, source_quarantine_ids))
                drain_refs: list[str] = []
                drain_elevated = False
                if shield_meta is not None:
                    with conn.cursor() as cur:
                        drain_refs, drain_elevated = (
                            _resolve_drain_w6_3_shield(
                                cur, tenant_id=tenant_id,
                                shield_meta=shield_meta))
                if "appeal" in payload:
                    # ruling 252 (door 5050's B1): an un-anchored appeal
                    # queued past the web cap opens when it drains.
                    out = _open_queued_appeal(conn, tenant_id, payload,
                                              queued_at)
                else:
                    out = intake_report(
                        conn, tenant_id=tenant_id,
                        source_channel=payload["source_channel"],
                        reporter_ref=payload.get("reporter_ref"),
                        verification_tier=payload["verification_tier"],
                        content_text=payload["content_text"],
                        provenance=payload["provenance"],
                        occurred_at=payload.get("occurred_at"),
                        arrived_at=queued_at,
                        intake_priority=priority,
                        report_id=payload.get("queued_report_id"))
                with conn.cursor() as cur:
                    if drain_refs or drain_elevated:
                        _propagate_w6_3_shield(
                            cur, tenant_id=tenant_id,
                            card_id=out.get("card_id"),
                            report_id=out.get("report_id"),
                            implicated_refs=drain_refs,
                            elevate=drain_elevated)
                    if source_quarantine_ids and out.get("card_id"):
                        # W6-3 BACKLINK (#2108): persist `readmitted_card_id`
                        # on EVERY reconciled ancestor source quarantine row
                        # in ascending UUID order (already locked `FOR UPDATE`)
                        # so post-drain implication on `C_new` hides all
                        # ancestors uniformly on `POST /readmit` (no 409 oracle).
                        for src_qid in source_quarantine_ids:
                            cur.execute(
                                "UPDATE spine.staging_quarantine "
                                "SET staging_row = staging_row "
                                "|| pg_catalog.jsonb_build_object("
                                "'readmitted_card_id'::text, %s::text) "
                                "WHERE tenant_id = %s AND quarantine_id = %s",
                                (str(out["card_id"]), tenant_id, src_qid))
                    # census W1 — MARKED AND SCRUBBED, never deleted
                    # (ruling 160), in the same transaction as the
                    # landing above. The claim holds this row's lock,
                    # so it is still active here; if it is not, the
                    # landing must not commit.
                    if not _finish_queued_row(cur, tenant_id=tenant_id,
                                              overflow_id=overflow_id):
                        raise RuntimeError(
                            f"queue row {overflow_id} was finished by "
                            "another transaction while this one held "
                            "its claim")
                item = {"priority": priority,
                        "overflow_id": str(overflow_id),
                        **out}
    except Exception as exc:  # the row is poison, not the queue
        if "id" not in claimed or isinstance(exc, NOT_THE_ROW):
            raise
        # FRESH transaction: the row's own has already rolled back,
        # so the dead-letter write cannot ride it.
        with conn.transaction():
            with conn.cursor() as cur:
                if _finish_queued_row(cur, tenant_id=tenant_id,
                                      overflow_id=claimed["id"]):
                    cur.execute(
                        "INSERT INTO spine.staging_quarantine "
                        "(tenant_id, staging_row, reason) "
                        "VALUES (%s, %s, %s)",
                        (tenant_id, json.dumps(
                            {"source": INTAKE_SOURCE,
                             "overflow_id": str(claimed["id"]),
                             "payload": claimed["payload"]}),
                         f"undrainable intake_overflow row: "
                         f"{type(exc).__name__}"))
        return "poison", None
    if claimed.get("empty"):
        return "empty", None
    return "drained", item


def _land_claimed_row(conn, *, tenant_id: str, overflow_id, payload,
                      priority, queued_at,
                      prelocked: bool = False) -> tuple[str, dict | None]:
    """Land one already-claimed `intake_overflow` row inside its own
    savepoint/transaction, dead-lettering poison rows cleanly."""
    claimed_payload = payload
    item: dict | None = None
    try:
        with conn.transaction():
            # Strip internal W6-3 inheritance metadata before landing so it
            # never leaks into `reports.provenance`, `cards`, or `events`,
            # while keeping `claimed_payload` intact if the row later
            # dead-letters into `staging_quarantine`.
            shield_meta = None
            source_quarantine_ids: list[str] = []
            if isinstance(payload, dict) and _W6_3_SHIELD_KEY in payload:
                payload = dict(payload)
                shield_meta = payload.pop(_W6_3_SHIELD_KEY)
                source_quarantine_ids = _extract_source_quarantine_ids(
                    shield_meta)
            if source_quarantine_ids and not prelocked:
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT 1 FROM spine.staging_quarantine "
                        "WHERE tenant_id = %s "
                        "  AND quarantine_id = ANY (%s::uuid[]) "
                        "ORDER BY quarantine_id "
                        "FOR UPDATE",
                        (tenant_id, source_quarantine_ids))
            drain_refs: list[str] = []
            drain_elevated = False
            if shield_meta is not None:
                with conn.cursor() as cur:
                    drain_refs, drain_elevated = (
                        _resolve_drain_w6_3_shield(
                            cur, tenant_id=tenant_id,
                            shield_meta=shield_meta))
            if "appeal" in payload:
                out = _open_queued_appeal(conn, tenant_id, payload, queued_at)
            else:
                out = intake_report(
                    conn, tenant_id=tenant_id,
                    source_channel=payload["source_channel"],
                    reporter_ref=payload.get("reporter_ref"),
                    verification_tier=payload["verification_tier"],
                    content_text=payload["content_text"],
                    provenance=payload["provenance"],
                    occurred_at=payload.get("occurred_at"),
                    arrived_at=queued_at,
                    intake_priority=priority,
                    report_id=payload.get("queued_report_id"))
            with conn.cursor() as cur:
                if drain_refs or drain_elevated:
                    _propagate_w6_3_shield(
                        cur, tenant_id=tenant_id,
                        card_id=out.get("card_id"),
                        report_id=out.get("report_id"),
                        implicated_refs=drain_refs,
                        elevate=drain_elevated)
                if source_quarantine_ids and out.get("card_id"):
                    for src_qid in source_quarantine_ids:
                        cur.execute(
                            "UPDATE spine.staging_quarantine "
                            "SET staging_row = staging_row "
                            "|| pg_catalog.jsonb_build_object("
                            "'readmitted_card_id'::text, %s::text) "
                            "WHERE tenant_id = %s AND quarantine_id = %s",
                            (str(out["card_id"]), tenant_id, src_qid))
                if not _finish_queued_row(cur, tenant_id=tenant_id,
                                          overflow_id=overflow_id):
                    raise RuntimeError(
                        f"queue row {overflow_id} was finished by "
                        "another transaction while this one held "
                        "its claim")
            item = {"priority": priority,
                    "overflow_id": str(overflow_id),
                    **out}
    except Exception as exc:  # the row is poison, not the queue
        if isinstance(exc, NOT_THE_ROW):
            raise
        with conn.transaction():
            with conn.cursor() as cur:
                if _finish_queued_row(cur, tenant_id=tenant_id,
                                      overflow_id=overflow_id):
                    cur.execute(
                        "INSERT INTO spine.staging_quarantine "
                        "(tenant_id, staging_row, reason) "
                        "VALUES (%s, %s, %s)",
                        (tenant_id, json.dumps(
                            {"source": INTAKE_SOURCE,
                             "overflow_id": str(overflow_id),
                             "payload": claimed_payload}),
                         f"undrainable intake_overflow row: "
                         f"{type(exc).__name__}"))
        return "poison", None
    return "drained", item


def _drain_batch_in_tx(conn, *, tenant_id: str, source_channel: str,
                       limit: int) -> list[dict]:
    """Drain up to `limit` rows inside an enclosing caller transaction
    (`INTRANS`) while preserving the strict global acyclic lock order:
    `advisory_lock(T:channel) -> intake_overflow (SKIP LOCKED) ->
    staging_quarantine (ASC FOR UPDATE) -> spine.cards (ASC FOR SHARE)`.

    Claim + batch pre-locking run inside a savepoint so a role-level refusal
    (`MISSING_RIGHT`, SQLSTATE 42501) rolls back cleanly without aborting the
    enclosing arrival transaction.
    """
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(_CLAIM_SQL.replace("LIMIT 1 ", "LIMIT %s "),
                        (tenant_id, source_channel, limit))
            rows = cur.fetchall()
        if not rows:
            return []
        all_src_qids: set[str] = set()
        all_linked_cids: set[str] = set()
        has_appeal = False
        appeal_report_ids: set[str] = set()
        for _oid, raw_payload, _prio, _qat in rows:
            if not isinstance(raw_payload, dict):
                continue
            if _W6_3_SHIELD_KEY in raw_payload:
                meta = raw_payload.get(_W6_3_SHIELD_KEY)
                all_src_qids.update(_extract_source_quarantine_ids(meta))
                if isinstance(meta, dict):
                    raw_cards = meta.get("linked_card_ids")
                    if isinstance(raw_cards, list):
                        for item in raw_cards:
                            if isinstance(item, str):
                                canon = _canonical_uuid(item)
                                if canon is not None:
                                    all_linked_cids.add(canon)
            if "appeal" in raw_payload:
                has_appeal = True
                said = raw_payload.get("appeal")
                if isinstance(said, dict):
                    raw_rid = said.get("report_id")
                    if isinstance(raw_rid, str):
                        canon = _canonical_uuid(raw_rid)
                        if canon is not None:
                            appeal_report_ids.add(canon)
        if has_appeal:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT pg_catalog.pg_advisory_xact_lock("
                    "pg_catalog.hashtext(%s))",
                    (f"{tenant_id}:appeal",))
        has_appeal_cards = False
        if appeal_report_ids:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT card_id::text FROM spine.reports "
                    "WHERE tenant_id = %s AND report_id = ANY (%s::uuid[])",
                    (tenant_id, sorted(appeal_report_ids)))
                for (cid,) in cur.fetchall():
                    if isinstance(cid, str):
                        canon = _canonical_uuid(cid)
                        if canon is not None:
                            all_linked_cids.add(canon)
                            has_appeal_cards = True
        if all_src_qids:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT 1 FROM spine.staging_quarantine "
                    "WHERE tenant_id = %s "
                    "  AND quarantine_id = ANY (%s::uuid[]) "
                    "ORDER BY quarantine_id "
                    "FOR UPDATE",
                    (tenant_id, sorted(all_src_qids)))
        if all_linked_cids:
            with conn.cursor() as cur:
                if has_appeal_cards:
                    cur.execute(
                        "SELECT c.card_id FROM spine.cards c "
                        "WHERE c.tenant_id = %(t)s "
                        "  AND c.card_id::text = ANY (%(card_ids)s::text[]) "
                        "ORDER BY c.card_id "
                        "FOR NO KEY UPDATE OF c",
                        {"t": tenant_id,
                         "card_ids": sorted(all_linked_cids)})
                else:
                    cur.execute(
                        _RECHECK_LINKED_CARDS_SQL,
                        {"t": tenant_id,
                         "card_ids": sorted(all_linked_cids)})
                cur.fetchall()
    drained = []
    for overflow_id, payload, priority, queued_at in rows:
        _status, item = _land_claimed_row(
            conn, tenant_id=tenant_id, overflow_id=overflow_id,
            payload=payload, priority=priority, queued_at=queued_at,
            prelocked=True)
        if item is not None:
            drained.append(item)
    return drained


def _drain_locked(conn, *, tenant_id: str, source_channel: str,
                  limit: int) -> list[dict]:
    if limit <= 0:
        return []
    if not _conn_is_idle(conn) and limit > 1:
        return _drain_batch_in_tx(
            conn, tenant_id=tenant_id, source_channel=source_channel,
            limit=limit)
    drained = []
    for _ in range(limit):
        status, item = _drain_one_locked(
            conn, tenant_id=tenant_id, source_channel=source_channel)
        if status == "empty":
            break
        if item is not None:
            drained.append(item)
    return drained


def sweep_expired_keys(conn, *, tenant_id: str) -> int:
    """Delete every expired content key for this tenant. Returns count.

    THE CLOCK IS ONLY AS REAL AS WHATEVER CALLS THIS. 0011 claimed the
    short clock was "a REAL DELETION and not a column nobody enforces",
    and a door measured that claim false: the only DELETE lived inside
    `record_content_key`, which is called only for `unverified`
    ~~non-tripwire arrivals~~ arrivals that place no hold — neither the
    tripwire nor, on a text, a reserved word (2026-10-01, door 4784's A8;
    ruling 127). So the sweep stopped for a tenant that went
    quiet, a tenant whose traffic was verified-tier, and — worst — a
    tenant whose traffic was all emergency-worded, which is a campus IN
    AN EMERGENCY, when digests matter most. 300 expired digests of
    members' words, still stored. The carve-out had silently disabled
    the clock, and nobody had named the coupling.
    """
    with conn.cursor() as cur:
        cur.execute(
            "DELETE FROM intake_meta.content_keys "
            "WHERE tenant_id = %s AND expires_at < now()", (tenant_id,))
        return cur.rowcount


def sweep_unchanneled(conn, *, tenant_id: str, limit: int = 20) -> int:
    """Dead-letter queue rows that name no usable channel. Returns count.

    Such a row can never land — `intake_report` refuses an unknown
    channel — so it consumes no desk capacity and must never be charged
    against any channel's headroom.

    **THAT PREMISE USED TO SAY "TRUE BY CONSTRUCTION" AND IT WAS FALSE
    FOR TWO MIGRATIONS.** It read: *"true by construction only because
    the column is GENERATED from the payload (0010)"* — and being
    GENERATED only guarantees the column cannot disagree with the
    payload about a channel the EXPRESSION KNOWS. `0078` ratified
    `member_sms` on `spine.reports` and left 0010's `CASE` at its
    original six words, so a lawful `member_sms` submission past the cap
    was queued with a NULL column and destroyed by THIS function on the
    next tick — the identical harm the paragraph below memorialises,
    reopened on the founder's own SMS pivot and measured at tip on
    2026-08-14. `0100` widens the expression; `test_damper`'s totality
    witness referees all four homes of that vocabulary so the third
    recurrence fails a test instead of a person. The honest premise is
    therefore: this predicate is safe only while every ratified channel
    is in the expression, and something now checks that.

    When the column was merely COPIED, a lawful `member_web` payload
    with a NULL column reached this function and was deleted as poison,
    under a recorded reason that was a lie about it — ten real member
    reports, measured, in the ordinary deploy window. Never let this
    predicate read a column some other writer is responsible for
    filling. Before this it was invisible to a
    channel-scoped claim and sat forever with its age climbing; the
    first attempt at a cure instead widened the worker's lock and
    headroom set to ALL SIX channels for one such row, which let a
    single full channel freeze the whole tenant's queue. A row that
    cannot land does not belong in the rate path at all — it belongs in
    the dead-letter, which is where this puts it.
    """
    swept = 0
    for _ in range(limit):
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    # ACTIVE: a done row's scrubbed payload is `{}`, so its
                    # column is NULL too, and without this it would be
                    # swept again on every tick (ruling 160).
                    "SELECT overflow_id, payload FROM spine.intake_overflow "
                    "WHERE tenant_id = %s AND source_channel IS NULL AND "
                    + ACTIVE + " "
                    "ORDER BY enqueued_at LIMIT 1 FOR UPDATE SKIP LOCKED",
                    (tenant_id,))
                row = cur.fetchone()
                if row is None:
                    return swept
                overflow_id, payload = row
                cur.execute(
                    "INSERT INTO spine.staging_quarantine "
                    "(tenant_id, staging_row, reason) VALUES (%s, %s, %s)",
                    (tenant_id, json.dumps(
                        {"source": INTAKE_SOURCE,
                         "overflow_id": str(overflow_id),
                         "payload": payload}),
                     "queue row names no usable source_channel"))
                # census W3 — marked and scrubbed in the dead letter's own
                # transaction, never deleted (ruling 160). The row is
                # claimed above, so it is still active here.
                if not _finish_queued_row(cur, tenant_id=tenant_id,
                                          overflow_id=overflow_id):
                    raise RuntimeError(
                        f"queue row {overflow_id} was finished by another "
                        "transaction while this one held its claim")
        swept += 1
    return swept


#: The marker the two writers above put on a REPORT-shaped quarantine row.
#: `store/fold.py`'s rows carry no `source` key: they are an unfoldable
#: STAGED EVENT, not a report, and nothing may push one through intake.
#:
#: **PUBLIC, AND THE TWO WRITERS NOW SPELL IT RATHER THAN RETYPING IT (the
#: re-door's quarantine F-7, 2026-08-21).** The literal stood in FOUR places —
#: both writers, this constant, and a second constant over in
#: `console/quarantine_read.py` — with nothing holding them equal, on the one
#: string that decides whether a destroyed report can be put back. One home;
#: the reader imports it, on `priority_of`'s own precedent.
INTAKE_SOURCE = "spine.intake_overflow"

#: Internal top-level key carried on `spine.intake_overflow.payload` (NEVER
#: inside `provenance`) when an `overflowed` quarantine re-admission must
#: propagate W6-3 `implicated_refs` + `elevated` shield at `drain_overflow()`
#: time. Stripped before landing and scrubbed on `_finish_queued_row`.
_W6_3_SHIELD_KEY = "_w6_3_shield"

# Exact Unicode 16.0 `Cf` (Format) code points (170 scalars across 21 ranges),
# matching migration 0109's Unicode 16.0 `Cf` subset identically in Python and
# PostgreSQL ARE so invisible format controls (BOM, ZWSP, SHY, ZWJ, bidi
# overrides/isolates, tag characters) never split or bypass W6-3 matching.
_CF_PY_RE = re.compile(
    "[\u00ad\u0600-\u0605\u061c\u06dd\u070f\u0890-\u0891\u08e2\u180e"
    "\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u206f\ufeff"
    "\ufff9-\ufffb\U000110bd\U000110cd\U00013430-\U0001343f"
    "\U0001bca0-\U0001bca3\U0001d173-\U0001d17a"
    "\U000e0001\U000e0020-\U000e007f]+"
)
_CF_PG_CLASS = (
    r"[\u00ad\u0600-\u0605\u061c\u06dd\u070f\u0890-\u0891\u08e2\u180e"
    r"\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u206f\ufeff"
    r"\ufff9-\ufffb\U000110bd\U000110cd\U00013430-\U0001343f"
    r"\U0001bca0-\U0001bca3\U0001d173-\U0001d17a"
    r"\U000e0001\U000e0020-\U000e007f]+"
)
# Exact 29 Python `str.isspace()` code points (ASCII + U+001C..U+001F + U+0085
# + U+00A0 + Unicode spaces), mirrored identically in Python and PostgreSQL ARE.
_WS_PY_CHARS = (
    "\t\n\v\f\r \x1c-\x1f\x85\xa0\u1680\u2000-\u200a"
    "\u2028\u2029\u202f\u205f\u3000"
)
_WS_PG_CHARS = (
    r"\t\n\v\f\r \u001c-\u001f\u0085\u00a0\u1680\u2000-\u200a"
    r"\u2028\u2029\u202f\u205f\u3000"
)
_WS_EDGE_RE = re.compile(f"^[{_WS_PY_CHARS}]+|[{_WS_PY_CHARS}]+$")
_WS_PG_EDGE = f"^[{_WS_PG_CHARS}]+|[{_WS_PG_CHARS}]+$"
_UUID_WRAP_RE = re.compile(
    f"^(?:[{_WS_PY_CHARS}]|\\{{|urn:|uuid:)+|[{_WS_PY_CHARS}}}]+$"
)
_UUID_PG_WRAP = (
    f"^([{_WS_PG_CHARS}]|\\{{|urn:|uuid:)+|[{_WS_PG_CHARS}}}]+$"
)
_UUID_HEX32_RE = re.compile(r"^[0-9a-f]{32}$")


def _sql_norm_ref(expr: str) -> str:
    """Pure-SQL equivalent of `_norm_ref`: strip all 170 Unicode 16.0 `Cf`
    scalars -> NFKC -> locale-independent PG18 `casefold` under
    `pg_unicode_fast` -> strip all 29 edge whitespace scalars, fully
    `pg_catalog`-qualified."""
    return (
        "pg_catalog.regexp_replace("
        "pg_catalog.casefold("
        "(pg_catalog.normalize("
        f"pg_catalog.regexp_replace({expr}, '{_CF_PG_CLASS}', '', 'g'), "
        "'NFKC')) COLLATE pg_catalog.\"pg_unicode_fast\") "
        "COLLATE pg_catalog.\"default\", "
        f"'{_WS_PG_EDGE}', '', 'g')"
    )


def _sql_uuid32(expr: str) -> str:
    """Pure-SQL equivalent of `_canonical_uuid_hex`: `_sql_norm_ref` -> strip
    whitespace and `{}` / `urn:` / `uuid:` wrappers (including whitespace
    inside wrappers) -> strip `-`."""
    return (
        "pg_catalog.replace("
        f"pg_catalog.regexp_replace({_sql_norm_ref(expr)}, "
        f"'{_UUID_PG_WRAP}', '', 'g'), "
        "'-', '')"
    )


def _norm_ref(value: str) -> str:
    """Canonical W6-3 ref normalizer matching `_sql_norm_ref` identically over
    all 1,112,064 Unicode 16.0 scalars: strip `Cf` -> NFKC -> full Unicode
    `casefold` -> trim all 29 edge whitespace scalars."""
    s = _CF_PY_RE.sub("", value)
    s = unicodedata.normalize("NFKC", s)
    s = s.casefold()
    return _WS_EDGE_RE.sub("", s)


def _trim_ws(value: str) -> str:
    """Strip all 29 Python `str.isspace()` code points (ASCII + U+001C..U+001F
    + U+0085 + U+00A0 + Unicode spaces)."""
    return _WS_EDGE_RE.sub("", value)


def _canonical_uuid_hex(value: str) -> str | None:
    """Strict 32-hex lowercase UUID normalizer matching `_sql_uuid32`
    identically over all Unicode 16.0 strings (handles `Cf`, fullwidth NFKC,
    hyphenated, 32-hex, `{braced}`, `{ spaced }`, `urn:uuid:`,
    `{urn:uuid:...}`, `uuid:`, `urn:`, repeated prefixes; rejects malformed
    hex and non-UUID handles)."""
    norm = _norm_ref(value)
    if not norm:
        return None
    stripped = _UUID_WRAP_RE.sub("", norm).replace("-", "")
    if _UUID_HEX32_RE.fullmatch(stripped) is None:
        return None
    return stripped


def _canonical_uuid(value: str) -> str | None:
    h = _canonical_uuid_hex(value)
    if h is None:
        return None
    return f"{h[0:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:32]}"


def uuid_hex_refs(refs) -> list[str]:
    """Extract canonical 32-hex lowercase UUIDs from a collection of operator
    refs without touching non-UUID handles (so hyphens in handles like
    `dean-rivera` are never collapsed)."""
    out = set()
    for ref in refs:
        if not isinstance(ref, str):
            continue
        h = _canonical_uuid_hex(ref)
        if h is not None:
            out.add(h)
    return sorted(out)


_OPERATORS_LOOKUP_SQL = (
    "SELECT handle, operator_id::text FROM spine.operators "
    "WHERE tenant_id = %(t)s "
    f"  AND ({_sql_norm_ref('handle')} = ANY (%(rs)s::text[]) "
    "       OR pg_catalog.lower(operator_id::text) = ANY (%(rs)s::text[]) "
    f"       OR ({_sql_uuid32('handle')} OPERATOR(pg_catalog.~) '^[0-9a-f]{{32}}$' "
    f"           AND {_sql_uuid32('handle')} = ANY (%(hs)s::text[])))"
)


def _expand_propagated_refs(cur, *, tenant_id: str,
                            raw_refs: list[str]) -> list[str]:
    """Preserve every distinct exact-case ref spelling from `raw_refs` AND
    append canonicalized forms plus resolved `spine.operators.handle` /
    `operator_id` so `console.queue`'s exact `= ANY(c.implicated_refs)` check
    never drops an exact handle (e.g. `'dean-rivera'` behind `'  DEAN-RIVERA  '`)."""
    expanded: list[str] = []
    seen_exact: set[str] = set()
    norm_keys: set[str] = set()

    def _keep(value: object) -> None:
        if not isinstance(value, str) or not has_visible_character(value):
            return
        if value not in seen_exact:
            seen_exact.add(value)
            expanded.append(value)
        norm = _norm_ref(value)
        if norm:
            norm_keys.add(norm)
            if norm not in seen_exact:
                seen_exact.add(norm)
                expanded.append(norm)
            canon = _canonical_uuid(norm)
            if canon is not None:
                norm_keys.add(canon)
                if canon not in seen_exact:
                    seen_exact.add(canon)
                    expanded.append(canon)

    for ref in raw_refs:
        _keep(ref)
    if norm_keys:
        cur.execute(
            _OPERATORS_LOOKUP_SQL,
            {"t": tenant_id,
             "rs": sorted(norm_keys),
             "hs": uuid_hex_refs(norm_keys)},
        )
        for handle, operator_id in cur.fetchall():
            _keep(handle)
            _keep(operator_id)
    return expanded


_RECHECK_LINKED_CARDS_SQL = """
SELECT c.card_id,
       c.implicated_refs,
       EXISTS (
           SELECT 1
           FROM spine.reports er
           WHERE er.tenant_id = %(t)s
             AND er.card_id = c.card_id
             AND er.shield_level = 'elevated'
       ) AS is_elevated
FROM spine.cards c
WHERE c.tenant_id = %(t)s
  AND c.card_id::text = ANY (%(card_ids)s::text[])
ORDER BY c.card_id
FOR SHARE OF c
"""


def _resolve_drain_w6_3_shield(cur, *, tenant_id: str,
                               shield_meta: object) -> tuple[list[str], bool]:
    """Merge persisted `_w6_3_shield` metadata with live `spine.cards` state
    (locked `ORDER BY c.card_id FOR SHARE OF c`) so both pre-overflow and
    late post-overflow implications propagate onto the drained card without
    dropping exact-case handles."""
    if not isinstance(shield_meta, dict):
        return [], False
    raw_collected: list[str] = []
    seen_raw: set[str] = set()

    def _add_ref(ref: object) -> None:
        if not isinstance(ref, str) or not has_visible_character(ref):
            return
        if ref not in seen_raw:
            seen_raw.add(ref)
            raw_collected.append(ref)

    raw_refs = shield_meta.get("implicated_refs")
    if isinstance(raw_refs, list):
        for r in raw_refs:
            _add_ref(r)
    any_elevated = bool(shield_meta.get("any_elevated"))

    raw_cards = shield_meta.get("linked_card_ids")
    linked_ids: list[str] = []
    if isinstance(raw_cards, list):
        seen_cards: set[str] = set()
        for item in raw_cards:
            if not isinstance(item, str):
                continue
            canon = _canonical_uuid(item)
            if canon is not None and canon not in seen_cards:
                seen_cards.add(canon)
                linked_ids.append(canon)
    linked_ids.sort()
    if linked_ids:
        cur.execute(
            _RECHECK_LINKED_CARDS_SQL,
            {"t": tenant_id, "card_ids": linked_ids},
        )
        for _cid, live_refs, live_elevated in cur.fetchall():
            if live_elevated:
                any_elevated = True
            if live_refs:
                for r in live_refs:
                    _add_ref(r)
    merged_refs = _expand_propagated_refs(
        cur, tenant_id=tenant_id, raw_refs=raw_collected)
    return merged_refs, any_elevated


def _propagate_w6_3_shield(cur, *, tenant_id: str,
                           card_id: str | None,
                           report_id: str | None,
                           implicated_refs: list[str],
                           elevate: bool) -> None:
    """Propagate monotonic `implicated_refs` union and `shield_level =
    'elevated'` onto a newly minted card/report inside the caller's
    transaction."""
    if implicated_refs and card_id:
        cur.execute(
            "UPDATE spine.cards SET implicated_refs = ARRAY("
            "SELECT DISTINCT x FROM pg_catalog.unnest("
            "COALESCE(implicated_refs, '{}'::text[]) || %s::text[]) "
            "AS x) WHERE tenant_id = %s AND card_id = %s",
            (implicated_refs, tenant_id, card_id))
    if (elevate or implicated_refs) and report_id:
        cur.execute(
            "UPDATE spine.reports SET shield_level = 'elevated' "
            "WHERE tenant_id = %s AND report_id = %s",
            (tenant_id, report_id))


def resolve_operator_refs(cur, *, tenant_id: str,
                          operator_ref: str) -> list[str]:
    """Canonical casefolded/NFKC/Cf-stripped refs for one operator in this
    tenant.

    One home (shared with `console/quarantine_read.py`) for W6-3
    `implicated_refs` matching: includes the supplied ref itself (plus its
    canonical lowercase hyphenated UUID when `operator_ref` parses under the
    strict UUID canonicalizer), and when it matches a directory row in
    `spine.operators` (by normalized handle or operator_id, scoped to
    `tenant_id`), both that row's handle (and its canonical UUID when the
    handle is UUID-shaped) and UUID string so a W6-3 `implicated_refs` entry
    spelled in any form matches uniformly.
    """
    norm = _norm_ref(operator_ref)
    if not norm:
        return []
    candidates = {norm}
    canon = _canonical_uuid(norm)
    if canon is not None:
        candidates.add(canon)
    cur.execute(
        _OPERATORS_LOOKUP_SQL,
        {"t": tenant_id,
         "rs": sorted(candidates),
         "hs": uuid_hex_refs(candidates)},
    )
    refs = set(candidates)
    for handle, operator_id in cur.fetchall():
        if isinstance(handle, str):
            norm_handle = _norm_ref(handle)
            if norm_handle:
                refs.add(norm_handle)
                canon_handle = _canonical_uuid(norm_handle)
                if canon_handle is not None:
                    refs.add(canon_handle)
        if isinstance(operator_id, str):
            norm_oid = _norm_ref(operator_id)
            if norm_oid:
                refs.add(norm_oid)
                canon_oid = _canonical_uuid(norm_oid)
                if canon_oid is not None:
                    refs.add(canon_oid)
    return sorted(refs)


def _extract_quarantine_links(staging_row) -> dict[str, list[str]]:
    """Extract every candidate card/report/staging/event/appeal id from a
    quarantine `staging_row` JSONB value without raising on unexpected shapes."""
    row = staging_row if isinstance(staging_row, dict) else {}
    payload = row.get("payload")
    if not isinstance(payload, dict):
        payload = {}
    appeal = payload.get("appeal")
    if not isinstance(appeal, dict):
        appeal = {}
    subjects = payload.get("subjects")
    if not isinstance(subjects, dict):
        subjects = {}
    emergency = payload.get("emergency")
    if not isinstance(emergency, dict):
        emergency = {}
    provenance = payload.get("provenance")
    if not isinstance(provenance, dict):
        provenance = {}
    contest = provenance.get("contest")
    if not isinstance(contest, dict):
        contest = {}

    def _add(target: set[str], value: object) -> None:
        if not isinstance(value, str):
            return
        canon = _canonical_uuid(value)
        if canon is not None:
            target.add(canon)

    card_ids: set[str] = set()
    for src, key in ((row, "card_id"), (row, "readmitted_card_id"),
                     (payload, "card_id"), (appeal, "card_id"),
                     (emergency, "card_id")):
        _add(card_ids, src.get(key))
    subj_cards = subjects.get("card")
    if isinstance(subj_cards, list):
        for item in subj_cards:
            _add(card_ids, item)
    w63_meta = payload.get(_W6_3_SHIELD_KEY)
    if isinstance(w63_meta, dict):
        meta_cards = w63_meta.get("linked_card_ids")
        if isinstance(meta_cards, list):
            for item in meta_cards:
                _add(card_ids, item)

    report_ids: set[str] = set()
    for src, key in ((row, "report_id"), (row, "overflow_id"),
                     (payload, "report_id"), (payload, "queued_report_id"),
                     (appeal, "report_id"), (emergency, "report_id"),
                     (contest, "report_id")):
        _add(report_ids, src.get(key))
    subj_reports = subjects.get("report")
    if isinstance(subj_reports, list):
        for item in subj_reports:
            _add(report_ids, item)

    staging_ids: set[str] = set()
    _add(staging_ids, row.get("staging_id"))

    event_ids: set[str] = set()
    for src, key in ((row, "event_id"), (payload, "event_id")):
        _add(event_ids, src.get(key))

    appeal_ids: set[str] = set()
    for src, key in ((row, "appeal_id"), (payload, "appeal_id"),
                     (appeal, "appeal_id"), (contest, "appeal_id")):
        _add(appeal_ids, src.get(key))
    subj_appeals = subjects.get("appeal")
    if isinstance(subj_appeals, list):
        for item in subj_appeals:
            _add(appeal_ids, item)

    notice_ids: set[str] = set()
    for src, key in ((row, "notice_id"), (payload, "notice_id")):
        _add(notice_ids, src.get(key))
    subj_notices = subjects.get("notice")
    if isinstance(subj_notices, list):
        for item in subj_notices:
            _add(notice_ids, item)

    task_ids: set[str] = set()
    for src, key in ((row, "task_id"), (payload, "task_id")):
        _add(task_ids, src.get(key))
    subj_tasks = subjects.get("task")
    if isinstance(subj_tasks, list):
        for item in subj_tasks:
            _add(task_ids, item)

    page_ids: set[str] = set()
    for src, key in ((row, "page_id"), (payload, "page_id")):
        _add(page_ids, src.get(key))
    subj_pages = subjects.get("page")
    if isinstance(subj_pages, list):
        for item in subj_pages:
            _add(page_ids, item)

    assignment_ids: set[str] = set()
    for src, key in ((row, "assignment_id"), (payload, "assignment_id")):
        _add(assignment_ids, src.get(key))
    subj_assignments = subjects.get("assignment")
    if isinstance(subj_assignments, list):
        for item in subj_assignments:
            _add(assignment_ids, item)

    episode_ids: set[str] = set()
    for src, key in ((row, "episode_id"), (payload, "episode_id")):
        _add(episode_ids, src.get(key))
    subj_episodes = subjects.get("episode")
    if isinstance(subj_episodes, list):
        for item in subj_episodes:
            _add(episode_ids, item)

    return {
        "card_ids": sorted(card_ids),
        "report_ids": sorted(report_ids),
        "staging_ids": sorted(staging_ids),
        "event_ids": sorted(event_ids),
        "appeal_ids": sorted(appeal_ids),
        "notice_ids": sorted(notice_ids),
        "task_ids": sorted(task_ids),
        "page_ids": sorted(page_ids),
        "assignment_ids": sorted(assignment_ids),
        "episode_ids": sorted(episode_ids),
    }


# Lock every card linked to one quarantine row in deterministic `card_id`
# order (`FOR UPDATE OF c`) BEFORE inspecting `reconciled_at`, `source`, or
# `payload`, so:
#   1. an operator implicated concurrently by `route/apply.py` cannot slip
#      through `readmit_quarantined` (PostgreSQL READ COMMITTED re-fetches
#      the newly committed `implicated_refs` after waiting on the card lock);
#   2. an implicated operator receives the exact same `LookupError` (HTTP 404)
#      as for a nonexistent row, eliminating every 409 existence oracle;
#   3. `is_elevated` rides the same lock so bystander re-admission propagates
#      both `implicated_refs` and `shield_level = 'elevated'` onto `C_new`.
_LOCK_LINKED_CARDS_SQL = (
    "SELECT c.card_id, "
    "       c.implicated_refs, "
    "       EXISTS ("
    "           SELECT 1 "
    "           FROM spine.reports er "
    "           WHERE er.tenant_id = %(t)s "
    "             AND er.card_id = c.card_id "
    "             AND er.shield_level = 'elevated'"
    "       ) AS is_elevated "
    "FROM spine.cards c "
    "WHERE c.tenant_id = %(t)s "
    "  AND ("
    "      c.card_id::text = ANY (%(card_ids)s::text[]) "
    "      OR EXISTS ("
    "          SELECT 1 "
    "          FROM spine.reports r "
    "          WHERE r.tenant_id = %(t)s "
    "            AND r.card_id = c.card_id "
    "            AND r.report_id::text = ANY (%(report_ids)s::text[])"
    "      ) "
    "      OR EXISTS ("
    "          SELECT 1 "
    "          FROM spine.event_staging s "
    "          WHERE s.tenant_id = %(t)s "
    "            AND s.card_id = c.card_id "
    "            AND ("
    "                s.staging_id::text = ANY (%(staging_ids)s::text[]) "
    "                OR (s.literal = 'quarantine.readmitted' "
    "                    AND " + _sql_uuid32("s.payload->>'quarantine_id'")
    + " = pg_catalog.replace(%(qid_text)s::text, '-', ''))"
    "            )"
    "      ) "
    "      OR EXISTS ("
    "          SELECT 1 "
    "          FROM spine.events e "
    "          WHERE e.tenant_id = %(t)s "
    "            AND e.card_id = c.card_id "
    "            AND ("
    "                e.event_id::text = ANY (%(event_ids)s::text[]) "
    "                OR (e.literal = 'quarantine.readmitted' "
    "                    AND " + _sql_uuid32("e.payload->>'quarantine_id'")
    + " = pg_catalog.replace(%(qid_text)s::text, '-', ''))"
    "            )"
    "      ) "
    "      OR EXISTS ("
    "          SELECT 1 "
    "          FROM spine.appeals a "
    "          WHERE a.tenant_id = %(t)s "
    "            AND a.card_id = c.card_id "
    "            AND a.appeal_id::text = ANY (%(appeal_ids)s::text[])"
    "      ) "
    "      OR EXISTS ("
    "          SELECT 1 "
    "          FROM spine.notices n "
    "          WHERE n.tenant_id = %(t)s "
    "            AND n.card_id = c.card_id "
    "            AND ("
    "                n.notice_id::text = ANY (%(notice_ids)s::text[]) "
    "                OR EXISTS ("
    "                    SELECT 1 "
    "                    FROM spine.restore_reach_tasks rrt "
    "                    WHERE rrt.tenant_id = %(t)s "
    "                      AND rrt.notice_id = n.notice_id "
    "                      AND rrt.task_id::text = ANY (%(task_ids)s::text[])"
    "                )"
    "            )"
    "      ) "
    "      OR EXISTS ("
    "          SELECT 1 "
    "          FROM spine.escalation_tasks et "
    "          WHERE et.tenant_id = %(t)s "
    "            AND et.card_id = c.card_id "
    "            AND et.task_id::text = ANY (%(task_ids)s::text[])"
    "      ) "
    "      OR EXISTS ("
    "          SELECT 1 "
    "          FROM spine.pages p "
    "          WHERE p.tenant_id = %(t)s "
    "            AND p.card_id = c.card_id "
    "            AND p.page_id::text = ANY (%(page_ids)s::text[])"
    "      ) "
    "      OR EXISTS ("
    "          SELECT 1 "
    "          FROM spine.assignment_states asg "
    "          WHERE asg.tenant_id = %(t)s "
    "            AND asg.card_id = c.card_id "
    "            AND asg.assignment_id::text = ANY (%(assignment_ids)s::text[])"
    "      ) "
    "      OR EXISTS ("
    "          SELECT 1 "
    "          FROM spine.emergency_handoffs eh "
    "          WHERE eh.tenant_id = %(t)s "
    "            AND eh.card_id = c.card_id "
    "            AND eh.episode_id::text = ANY (%(episode_ids)s::text[])"
    "      )"
    "  ) "
    "ORDER BY c.card_id "
    "FOR UPDATE OF c"
)


def _readmit_origin_time(conn, tenant_id: str, locator: object, quarantined_at: datetime) -> datetime:
    """Use the finished queue row while retention still preserves its original clock."""
    if not isinstance(locator, str):
        return quarantined_at
    try:
        overflow_id = uuid.UUID(locator)
    except ValueError:
        return quarantined_at

    with conn.cursor() as cur:
        cur.execute(
            "SELECT enqueued_at FROM spine.intake_overflow "
            "WHERE tenant_id = %s AND overflow_id = %s AND drained_at IS NOT NULL",
            (tenant_id, overflow_id))
        row = cur.fetchone()
    return row[0] if row else quarantined_at


class _LockOrderRetry(Exception):
    """Internal sentinel used by `readmit_quarantined` to roll back and
    re-acquire locks from scratch in strict global order when a row's channel
    or ancestor set changed between the non-locking peek and `FOR UPDATE`."""


def readmit_quarantined(conn, *, tenant_id: str, quarantine_id: str,
                        operator_ref: str, reason: str) -> dict:
    """**A NAMED HUMAN PUTS A DESTROYED REPORT BACK** (founder ruling C4-3,
    the fourth council 2026-08-14: *"the quarantine gets a read surface +
    human re-admit — behind require_operator; re-entry respects the cap +
    the received_at law; the person UNTOUCHED"*).

    Everything above this line is the machine destroying things it could not
    process, which is the right behaviour and stays. This is the only act in
    this module a HUMAN performs, and it exists because `0100` measured what
    that behaviour costs when the machine is WRONG: a member's emergency SMS
    was dead-lettered under *"queue row names no usable source_channel"*, a
    reason false about it, and nothing in the repo could see it happen.

    **IT RE-ENTERS THROUGH THE REAL DOOR, AND THAT IS THE WHOLE DESIGN.**
    The payload goes back through `submit_report` — not `intake_report`, not
    a direct INSERT — so every law the arrival path enforces decides again,
    with nothing bypassed and nothing special-cased:

      * **THE CAP DECIDES AGAIN.** A re-admitted report is `admitted` only if
        the window has room; otherwise it comes back `overflowed` and waits
        its turn in the law's own order. It does not jump the queue and it
        does not get a private lane. The caller is told WHICH, because "put
        back in the queue" and "landed on the desk" are two different facts
        and a surface that conflated them would be the presumed-vs-confirmed
        falsehood wearing a recovery.
      * **`received_at` IS NOT BACKDATED, and it is not backdated by DOING
        NOTHING — which is the only way this law can be kept.** The column is
        `NOT NULL DEFAULT now()` (0004:79) and `intake_report` deliberately
        never writes it: *"that column is what §5.0 step 4's rate limiter
        counts to measure DESK LOAD. Backdating it removed drained reports
        from the window, which reopened the door at full rate."* So a
        re-admitted report's `received_at` means exactly what it means for
        every other report — **the moment work reached the desk** — and this
        act has no parameter that could say otherwise.
      * **THE LEXICON DECIDES AGAIN.** `submit_report` recomputes the lane
        with `priority_of` and `intake_report` then FLOORS IT UPWARD against
        a fresh ~~tripwire check~~ check of the hold — the tripwire, or on
        a text a reserved word (2026-10-01, door 4784's A8; ruling 127).
        A report the lexicon did not understand when it was queued comes
        back in the emergency lane if it understands it now — which is the
        direction that matters, since the lexicon only grows.
      * **AND THE VALIDATION DECIDES AGAIN**, which is why a payload that
        cannot land NEVER gets marked reconciled: `_validate` raises, the
        whole transaction rolls back, and the row stays open and visible.
        The one thing worse than a destroyed report is a destroyed report
        marked handled.

    A channel-supplied provenance time survives re-entry. When it is absent,
    the quarantine envelope's overflow ID identifies the original queue row.
    A finished row in this tenant supplies its enqueue time. Both database
    timestamps record transaction starts, so overlapping writers can put the
    quarantine timestamp first. An unusable locator or a removed row leaves
    the quarantine creation time as the available receipt.

    **AND SINCE C5-7 THE REVERSAL IS IN THE SEALED CHAIN, NOT ONLY ON THE
    ROW** (the fifth council, 2026-08-14: *"a named human's reversal of the
    machine's destruction belongs in the sealed chain, not only on the
    row"*). Until this ruling the chain showed exactly one event for a
    re-admission — `report.received`, whose actor is the REPORTER — so a
    record the machine had destroyed and a human had overruled was
    indistinguishable from an ordinary arrival, and the operator's judgment
    lived only on `reconciled_by`, a column on a mutable table that no
    verifier reads. 0102 mints `quarantine.readmitted` and this act stages
    it in the SAME transaction as the CAS and the re-entry, card-scoped
    against the card the re-entry mints, actor = the witnessed human.

    **IT SEALS WHEN THE RE-ENTRY LANDS, AND THE LIMIT IS DECLARED RATHER
    THAN HIDDEN.** An `overflowed` re-entry mints no card, `quarantine` is
    not one of 0002's four card-free namespaces, and a card-free seal would
    be refused at the fold and quarantined — the re-admission's own record
    destroyed by the machinery it records. That branch keeps the row's
    account (0101) and nothing more; 0102's header carries the two rulings
    that could close it, neither of which this act invents.

    **THE PERSON IS UNTOUCHED.** Nothing here writes to them, tells them, or
    reads them for any purpose but the lane. What a person is told about a
    report that was destroyed and then restored — after the surface already
    told them it was received — is the T1 question the founder reserved, and
    this act does not answer it in either direction. **The seal is held to
    the same line:** it carries the operator's handle, their reason, the
    machine's reason and the ids — never the reporter's contact and never
    their words (§5.7's envelope law: person-data by ref only).

    **AND THE QUARANTINE COPY IS CUT WHEN THE REPORT EXISTS** (ruling 174,
    #517): on `admitted`, the same transaction that makes her report cuts
    `staging_row` to `source`, `overflow_id` and the payload's
    `source_channel`, so her words and contact live only in the report. On
    `overflowed` no report exists yet and the copy stays whole; cutting it
    at the drain that lands the report is a later slice.

    **THE CAS IS `reconciled_at IS NULL`** — 0002's own column, unwritten by
    anything until this act, and the same predicate `console/
    quarantine_read.py`'s `_OPEN` stands on. A second re-admission therefore
    moves NOTHING and lands NOTHING: `ValueError` naming who reopened it and
    when, so the second operator learns a colleague already did it instead of
    minting a DUPLICATE report from one person's one report (the
    `record_approval` re-sign lesson, with a person's words at stake). A row
    this tenant cannot see — absent, cross-campus, RLS-hidden — is
    `LookupError`, a DIFFERENT fact, so the acting route can answer its flat
    404 and never leak "exists but already handled" for an id this seat has
    no business knowing about.

    **ONLY REPORT-SHAPED ROWS.** `store/fold.py` quarantines an UNFOLDABLE
    STAGED EVENT — `{staging_id, card_id, literal, payload}`, no `source`
    key — which is not a report and never was. Pushing one through intake
    would FABRICATE a report out of an event, so it is refused with a
    `ValueError` that says which shape it found. Those rows are still on the
    read (they are equally invisible today and equally a human's problem);
    re-staging one is a different act nobody has ruled.

    **AUTOCOMMIT IS REQUIRED, AND IT IS REFUSED RATHER THAN ASSUMED**
    (`resolve_restore_reach_task`'s own posture, ARC-β door P2-1). On an
    autocommit connection `conn.transaction()` opens a REAL transaction, so
    the CAS and the landing commit together or not at all. Inside a
    caller-owned transaction they collapse to savepoints under someone
    else's commit, and the row could be marked reconciled by a transaction
    that never lands the report.

    Returns: `quarantine_id`, `disposition` (`admitted` or `overflowed` —
    `submit_report`'s own word, never smoothed), `readmitted_by`,
    `readmitted_at`, plus whichever of `card_id`/`report_id`/`overflow_id`
    the disposition earned.
    """
    if not conn.autocommit:
        raise ValueError(
            "readmit_quarantined requires an AUTOCOMMIT connection: inside a "
            "caller-owned transaction the CAS and the re-entry collapse to "
            "savepoints under somebody else's commit, and a rollback there "
            "would leave a quarantine row marked reconciled by a report that "
            "never landed")
    if not has_visible_character(operator_ref):
        raise ValueError(
            "a destroyed report is put back by a NAMED human — a payload that "
            "re-enters intake on nobody's authority is the machine quietly "
            "undoing its own destruction with no one accountable for the "
            "judgment")
    if not has_visible_character(reason):
        raise ValueError(
            "re-admitting carries its reason: why the recorded reason was "
            "wrong about this payload, or why the defect behind it is cured. "
            "A report put back with no account is a judgment nobody can "
            "review")
    for _attempt in range(3):
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    assert_session_tenant(cur, tenant_id)
                    seat_refs = set(resolve_operator_refs(
                        cur, tenant_id=tenant_id, operator_ref=operator_ref))
                    # GLOBAL LOCK ORDER: `advisory_lock(T:source_channel)` ->
                    # `staging_quarantine (target + ancestors, ASC) FOR UPDATE` ->
                    # `spine.cards (ASC) FOR UPDATE`.
                    # Peek canonical `quarantine_id`, `source`, `source_channel`,
                    # and `_w6_3_shield` BEFORE taking any lock so we NEVER
                    # acquire `pg_advisory_xact_lock` or a lower `quarantine_id`
                    # row lock while already holding a `staging_quarantine` lock.
                    cur.execute(
                        "SELECT quarantine_id::text, "
                        "staging_row->>'source', "
                        "staging_row->'payload'->>'source_channel', "
                        "staging_row->'payload'->'_w6_3_shield' "
                        "FROM spine.staging_quarantine "
                        "WHERE tenant_id = %s AND quarantine_id = %s",
                        (tenant_id, quarantine_id))
                    peek = cur.fetchone()
                    if peek is None:
                        raise LookupError(
                            f"no quarantined row {quarantine_id!r} is readable in "
                            "this tenant")
                    peek_qid, peek_source, peek_channel, peek_w63 = peek
                    locked_channel = None
                    if (peek_source == INTAKE_SOURCE
                            and isinstance(peek_channel, str)
                            and peek_channel in ALLOWED_CHANNELS):
                        cur.execute(
                            "SELECT pg_catalog.pg_advisory_xact_lock("
                            "pg_catalog.hashtext(%s))",
                            (f"{tenant_id}:{peek_channel}",))
                        locked_channel = peek_channel
                    peek_ancestors = (
                        _extract_source_quarantine_ids(peek_w63)
                        if peek_source == INTAKE_SOURCE else []
                    )
                    all_lock_qids = sorted(set(peek_ancestors) | {peek_qid})
                    # Lock target + ALL ancestor quarantine rows in ONE single
                    # ascending `ORDER BY quarantine_id FOR UPDATE` query
                    # matching `_drain_one_locked`'s exact lock order.
                    cur.execute(
                        "SELECT quarantine_id::text, staging_row, created_at, "
                        "reason, reconciled_at, reconciled_by "
                        "FROM spine.staging_quarantine "
                        "WHERE tenant_id = %s "
                        "  AND quarantine_id = ANY (%s::uuid[]) "
                        "ORDER BY quarantine_id "
                        "FOR UPDATE",
                        (tenant_id, all_lock_qids))
                    locked_rows = cur.fetchall()
                    qrow = next(
                        (r for r in locked_rows if r[0] == peek_qid), None)
                    if qrow is None:
                        raise LookupError(
                            f"no quarantined row {quarantine_id!r} is readable in "
                            "this tenant")
                    (canonical_qid, staging_row, quarantined_at,
                     destroyed_reason, reconciled_at, reconciled_by) = qrow
                    # Re-verify channel and ancestor set after locking. NEVER
                    # acquire an advisory lock or another `staging_quarantine`
                    # lock while already holding a row lock — roll back and
                    # retry from scratch instead.
                    row_preview = (
                        staging_row if isinstance(staging_row, dict) else {}
                    )
                    payload_preview = row_preview.get("payload")
                    actual_channel = (
                        payload_preview.get("source_channel")
                        if isinstance(payload_preview, dict) else None
                    )
                    need_channel = (
                        actual_channel
                        if (row_preview.get("source") == INTAKE_SOURCE
                            and isinstance(actual_channel, str)
                            and actual_channel in ALLOWED_CHANNELS)
                        else None
                    )
                    w63_preview = (
                        payload_preview.get(_W6_3_SHIELD_KEY)
                        if isinstance(payload_preview, dict) else None
                    )
                    ancestor_qids = (
                        [aqid for aqid in _extract_source_quarantine_ids(
                            w63_preview)
                         if aqid != canonical_qid]
                        if row_preview.get("source") == INTAKE_SOURCE else []
                    )
                    locked_qid_set = set(all_lock_qids)
                    if ((need_channel is not None
                         and need_channel != locked_channel)
                            or not set(ancestor_qids).issubset(
                                locked_qid_set)):
                        if _attempt < 2:
                            raise _LockOrderRetry()
                        raise RuntimeError(
                            f"quarantined row {canonical_qid!r} changed lock "
                            "scope concurrently across retry attempts")
                    # W6-3 EXISTENCE-SCOPING BEFORE ANY 409 BRANCH OR MUTATION (#2108).
                    # Lock every linked card row (`ORDER BY c.card_id FOR UPDATE OF c`)
                    # so a concurrent `route/apply.py` implication cannot slip past
                    # this check. An implicated operator receives the IDENTICAL
                    # `LookupError` (HTTP 404) as for an absent or cross-tenant row —
                    # never a 409 ("already re-admitted" / "not a queued report" /
                    # payload error) that would confirm the row exists.
                    links = _extract_quarantine_links(staging_row)
                    cur.execute(
                        _LOCK_LINKED_CARDS_SQL,
                        {"t": tenant_id,
                         "qid_text": canonical_qid,
                         **links},
                    )
                    raw_propagated_refs: list[str] = []
                    seen_prop: set[str] = set()
                    linked_card_ids: list[str] = []
                    any_elevated = False
                    for linked_cid, implicated_refs, is_elevated in cur.fetchall():
                        if linked_cid is not None:
                            linked_card_ids.append(str(linked_cid))
                        if is_elevated:
                            any_elevated = True
                        if not implicated_refs:
                            continue
                        for ref in implicated_refs:
                            if not isinstance(ref, str):
                                continue
                            if has_visible_character(ref) and ref not in seen_prop:
                                seen_prop.add(ref)
                                raw_propagated_refs.append(ref)
                            norm_ref = _norm_ref(ref)
                            matched = norm_ref in seat_refs
                            if not matched and norm_ref:
                                canon_ref = _canonical_uuid(norm_ref)
                                matched = (canon_ref is not None
                                           and canon_ref in seat_refs)
                            if matched:
                                raise LookupError(
                                    f"no quarantined row {quarantine_id!r} is readable "
                                    "in this tenant")
                    if isinstance(w63_preview, dict):
                        if w63_preview.get("any_elevated"):
                            any_elevated = True
                        prev_refs = w63_preview.get("implicated_refs")
                        if isinstance(prev_refs, list):
                            for ref in prev_refs:
                                if not isinstance(ref, str):
                                    continue
                                if has_visible_character(ref) and ref not in seen_prop:
                                    seen_prop.add(ref)
                                    raw_propagated_refs.append(ref)
                                norm_ref = _norm_ref(ref)
                                matched = norm_ref in seat_refs
                                if not matched and norm_ref:
                                    canon_ref = _canonical_uuid(norm_ref)
                                    matched = (canon_ref is not None
                                               and canon_ref in seat_refs)
                                if matched:
                                    raise LookupError(
                                        f"no quarantined row {quarantine_id!r} is "
                                        "readable in this tenant")
                    propagated_refs = _expand_propagated_refs(
                        cur, tenant_id=tenant_id, raw_refs=raw_propagated_refs)
                    if reconciled_at is not None:
                        raise ValueError(
                            f"quarantined row {quarantine_id!r} was already "
                            f"re-admitted at {reconciled_at.isoformat()} by "
                            f"{reconciled_by!r} — a second re-admission would mint a "
                            "DUPLICATE report from one person's one report, which is "
                            "the harm this queue exists to end, doubled")
                    # THE CAS. The three columns move TOGETHER — 0101's
                    # `staging_quarantine_reconciled_together` refuses any other
                    # shape, so this statement is the only spelling the schema
                    # admits.
                    cur.execute(
                        "UPDATE spine.staging_quarantine SET reconciled_at = now(), "
                        "reconciled_by = %s, reconciled_reason = %s "
                        "WHERE tenant_id = %s AND quarantine_id = %s "
                        "  AND reconciled_at IS NULL "
                        "RETURNING reconciled_at",
                        (operator_ref.strip(), reason.strip(), tenant_id,
                         quarantine_id))
                    updated = cur.fetchone()
                    if updated is None:
                        raise LookupError(
                            f"no quarantined row {quarantine_id!r} is readable in "
                            "this tenant")
                    (reconciled_at,) = updated
                row_ = staging_row if isinstance(staging_row, dict) else {}
                if row_.get("source") != INTAKE_SOURCE:
                    raise ValueError(
                        f"quarantined row {quarantine_id!r} is not a queued report "
                        f"(its staging_row names source {row_.get('source')!r}, not "
                        f"{INTAKE_SOURCE!r}) — it is an unfoldable staged EVENT, and "
                        "pushing it through intake would fabricate a report out of "
                        "something that never was one")
                payload = row_.get("payload")
                if not isinstance(payload, dict):
                    raise ValueError(
                        f"quarantined row {quarantine_id!r} carries no payload object "
                        "to re-admit — the envelope is a shape this repo did not "
                        "write, and guessing a report out of it is exactly the "
                        "invention this act refuses")
                provenance = payload.get("provenance")
                if isinstance(provenance, dict):
                    provenance = dict(provenance)
                    if provenance.get("time") is None:
                        origin = _readmit_origin_time(
                            conn, tenant_id, row_.get("overflow_id"),
                            quarantined_at)
                        provenance["time"] = origin.isoformat()
                reserved = payload.get("queued_report_id")
                if reserved is not None:
                    try:
                        reserved = uuid.UUID(reserved)
                    except (TypeError, ValueError, AttributeError):
                        raise ValueError(
                            f"quarantined row {quarantine_id!r} names a reserved "
                            "report id that is not an id, so it cannot be filed "
                            "under the id it was given") from None
                out = submit_report(
                    conn, tenant_id=tenant_id,
                    source_channel=payload.get("source_channel"),
                    reporter_ref=payload.get("reporter_ref"),
                    verification_tier=payload.get("verification_tier"),
                    content_text=payload.get("content_text"),
                    provenance=provenance,
                    occurred_at=payload.get("occurred_at"), report_id=reserved,
                    _drain=False)
                if out.get("disposition") == "admitted":
                    new_card_id = out.get("card_id")
                    new_report_id = out.get("report_id")
                    with conn.cursor() as cur:
                        _propagate_w6_3_shield(
                            cur, tenant_id=tenant_id,
                            card_id=new_card_id, report_id=new_report_id,
                            implicated_refs=propagated_refs,
                            elevate=any_elevated)
                        if ancestor_qids and new_card_id:
                            for anc_qid in ancestor_qids:
                                cur.execute(
                                    "UPDATE spine.staging_quarantine "
                                    "SET staging_row = staging_row "
                                    "|| pg_catalog.jsonb_build_object("
                                    "'readmitted_card_id'::text, %s::text) "
                                    "WHERE tenant_id = %s "
                                    "  AND quarantine_id = %s",
                                    (str(new_card_id), tenant_id, anc_qid))
                        cur.execute(
                            "UPDATE spine.staging_quarantine SET staging_row = "
                            "pg_catalog.jsonb_build_object("
                            "'source', staging_row->'source', "
                            "'overflow_id', staging_row->'overflow_id', "
                            "'payload', pg_catalog.jsonb_build_object("
                            "'source_channel', "
                            "staging_row->'payload'->'source_channel')) "
                            "WHERE tenant_id = %s AND quarantine_id = %s",
                            (tenant_id, quarantine_id))
                elif out.get("disposition") == "overflowed":
                    overflow_id = out.get("overflow_id")
                    if overflow_id:
                        all_source_qids = sorted(
                            set(ancestor_qids) | {canonical_qid})
                        shield_meta = {
                            "implicated_refs": list(propagated_refs),
                            "any_elevated": bool(any_elevated),
                            "linked_card_ids": sorted(set(linked_card_ids)),
                            "source_quarantine_id": canonical_qid,
                            "source_quarantine_ids": all_source_qids,
                        }
                        with conn.cursor() as cur:
                            cur.execute(
                                "UPDATE spine.intake_overflow "
                                "SET payload = payload || "
                                "pg_catalog.jsonb_build_object(%s::text, %s::jsonb) "
                                "WHERE tenant_id = %s AND overflow_id = %s AND "
                                + ACTIVE,
                                (_W6_3_SHIELD_KEY, json.dumps(shield_meta),
                                 tenant_id, overflow_id))
                card_id = out.get("card_id")
                if card_id:
                    with conn.cursor() as cur:
                        cur.execute(
                            "INSERT INTO spine.event_staging (tenant_id, card_id, "
                            "literal, payload) "
                            "VALUES (%s,%s,'quarantine.readmitted',%s)",
                            (tenant_id, card_id, json.dumps({
                                "quarantine_id": canonical_qid,
                                "quarantined_at": quarantined_at.isoformat(),
                                "reason": destroyed_reason,
                                "readmitted_by": operator_ref.strip(),
                                "readmitted_reason": reason.strip(),
                                "report_id": out.get("report_id"),
                                "_actor": {"type": "human",
                                           "ref": operator_ref.strip()},
                            })))
            return {"quarantine_id": canonical_qid,
                    "readmitted_by": operator_ref.strip(),
                    "readmitted_at": reconciled_at.isoformat(), **out}
        except _LockOrderRetry:
            continue
    raise RuntimeError(
        f"quarantined row {quarantine_id!r} changed lock scope concurrently "
        "across retry attempts")


def overflow_age_seconds(conn, *, tenant_id: str):
    """Age of the OLDEST still-queued submission, or None if empty.

    W14-2: the quiet-veto clock regime starts at card birth, so the
    pre-card queue needs its own age floor. The ALARM threshold is a
    founder-ratified Registry value and the page would ride the pager
    wire that exists since 2026-08-28 (the page lane — whose quarantine
    arm reads spine.staging_quarantine directly; this alarm is not among
    its ruled triggers); making the age observable is the half that can
    be honest without his number.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT EXTRACT(EPOCH FROM now() - min(enqueued_at)) "
            "FROM spine.intake_overflow "
            # a done row is not waiting (ruling 160; `ACTIVE`)
            "WHERE tenant_id = %s AND " + ACTIVE, (tenant_id,))
        val = cur.fetchone()[0]
    return float(val) if val is not None else None
