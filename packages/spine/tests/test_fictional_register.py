# THE FICTIONAL REGISTER, MACHINE-CHECKED.
#
# `pii-lint` — "no person-data in prompts, logs, or agent memory" — was
# one of six GATE_CHECKS placeholders that WARNED and never passed, and
# wiring it was anchor-branch (Q-10, the founder's). **WIRED 2026-08-19 by
# his written amendment (v1.21):** this module and its runtime companion
# `test_pii.py` ARE the `pii-lint` gate check now, and a missing gate is a
# FAILURE rather than a warning. The sentence this replaces said the gate
# "cannot enforce this yet" — true when written, false since that act, and
# a comment that outlives its fact is the small end of the class this
# campaign keeps finding at the large end.
#
# THE FIRST VERSION GAVE A FALSE REASON FOR ITS OWN EXISTENCE, and a
# door caught it: it said the golden transcript was "the first file in
# this repo carrying anything shaped like a person's details". The
# golden transcript carries no address, no telephone number and no
# person name at all, and `contracts.py` had carried a fictional
# `j.okonkwo@example.edu` and `+1-555-0142` since before it existed.
# The true reason is the plainer one — 100 files carry the fictional
# register and nothing machine-checked any of them.
#
# WHAT THIS CAN AND CANNOT DO, and the first version of this paragraph
# got it wrong in the direction that flatters. It said "addresses and
# phone numbers are checked", which reads as a promise about POSTAL
# addresses; only EMAIL addresses are checked, and a door proved the
# telephone half was entirely VACUOUS — 78 emails matched across 60
# files and ZERO phone numbers, while the repo's own fictional
# `+1-555-0142` in `contracts.py` went unseen by the pattern.
#
# CHECKED: email addresses, and telephone numbers in the natural prose
# forms (trailing punctuation, dots, parens, long-distance `1-`, bare
# ten-digit runs, `+CC` international in two to four groups of two to four
# digits, unseparated `+` international (E.164) — PII-1).
#
# NOT CHECKED, and no wording here should imply otherwise: **names** (no
# regex separates a fictional surname from a real one), **postal
# addresses**, anything split across lines, and anything base64- or
# JSON-escaped. Nor these **telephone shapes**, a list that is NOT
# exhaustive (PII-1; plan door 4751's A3; the same list as `pii.py`'s
# header): an unseparated `+` number of seven digits or fewer; a
# percent-encoded `+` (`%2B`); a `+` followed by a space; the `00`
# international prefix, separated or not; a bare run longer than ten digits
# (an eleven-digit run starting 1, or an international number written
# without its `+`), outside the ruled Q-39 band; seven-digit local numbers
# outside the fiction range; 3+7 and slash groupings; national trunk forms
# and `+44 (0)`; international groupings the `+CC` branch cannot group
# (`+33 6 NN NN NN NN`, `+91 NNNNN NNNNN`); non-ASCII separators, digits or
# plus signs; a dialling URI whose digits carry no telephone shape
# (`addresses_a_person` sees the scheme; `non_fictional_pii` does not).
# Those stay a human review duty. A guard that pretended
# otherwise would be exactly the guard-that-guards-nothing this slice
# keeps finding — and claiming coverage in a header is the same lie as
# claiming it in a test name.
#
# TWO CEILINGS OF THE TRACKED-TREE SUBJECT, NAMED 2026-09-24 (ruling 88,
# SR-2(ii); door 4430 A2 and A4). The subject and its witness now share
# ONE source — git's index, as the `git` on PATH reads it — so a narrowing
# at that layer (a skip-worktree or sparse index entry, a shim on PATH)
# moves both at once and no set difference in this file can see it; ~~both
# walks strip every `GIT_*` variable, which closes the environment half of
# that and nothing more~~ — WITHDRAWN THE SAME DAY (the bypass door on
# `ebfd2216`): the walks run git with the operator's environment untouched,
# the one `scripts/land.sh` binds and commits under, so an exported
# `GIT_INDEX_FILE` or `GIT_DIR` moves the subject, the witness and land.sh's
# bound tree together, and the paths scanned are the paths land.sh binds by
# construction. And a local run made BEFORE `git add` is blind to
# a new file by the ruling's own definition, because no index lists it yet,
# so the second net on every pull request is check 5 of
# `evals/check_landing.py`, which reads every ADDED line of the range.
import ast
import hashlib
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

# THE WITNESS'S OWN SPELLINGS OF THREE MODULES — see `_WITNESS_ROOT` below.
import os as _w_os
import pathlib as _w_pathlib
import subprocess as _w_subprocess

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

ROOT = pathlib.Path(__file__).resolve().parents[3]

#: THE PATTERNS AND THE `registered_email` PREDICATE NOW LIVE IN
#: `packages/spine/pii.py` — the ONE definition of the register, shared
#: with the pipeline's runtime outbound-prompt guard (D5 piece 2) so the
#: STATIC source scan here and the RUNTIME prompt guard there can never
#: drift: one regex changed is changed for both. The design notes (why the
#: hex boundary, why membership-not-suffix) travelled with them. This
#: test's job is unchanged — prove the shared patterns are non-vacuous, do
#: not cry wolf, catch a planted violation, and REACH ~~every tree~~ every
#: TRACKED FILE (superseded 2026-09-24, ruling 88) — and it
#: now guards the runtime rule too, since they are the same rule.
from packages.spine.pii import (  # noqa: E402
    EMAIL as _EMAIL, PHONE as _PHONE, ALLOWED_PHONE as _ALLOWED_PHONE,
    registered_email as _registered_email)

#: **DERIVE, NEVER ENUMERATE** — the law `test_tenancy_guard.py::EXEMPT`
#: wrote on 2026-08-05, about a three-element literal list of modules, and
#: broken HERE by the same shape for the eleven days since. ~~"The first
#: version scanned three trees and missed four"~~ — RETIRED 2026-08-30,
#: and retired rather than deleted because the CURE it records IS the
#: defect: the answer to a missed tree was to TYPE FOUR MORE NAMES, and
#: the guard whose whole subject is *no person-data literal anywhere in
#: this tree* then read 7 of the repo's 14. `crucible`, `design`, `infra`,
#: `research`, `scripts`, `sheets` and `verifier` — the trees holding
#: transcribed human deliberation — were invisible BY CONSTRUCTION.
#: Driven with a control, one string, one run: `specs/_PLANT.md` → RED on
#: both legs; `scripts/_PLANT.md` → `Ran 6 tests · OK`.
#:
#: ~~**THE SUBJECT IS NOW THE REPO'S OWN TOP-LEVEL DIRECTORIES.** Nothing
#: below names a tree; a tree created tomorrow is scanned the day it
#: exists, and `_VENDOR` is the exemption list rather than the subject.~~
#: — SUPERSEDED 2026-09-24 by the founder's ruling 88 (SR-2(ii)): **THE
#: SUBJECT IS THE TRACKED TREE OF THE COMMIT UNDER TEST**, read from the
#: index by `git ls-files` in `_files` below, never the filesystem. Still
#: no tree is named; a tree born tomorrow is scanned the day it is staged;
#: `_VENDOR` is still an exemption list and not the subject. What changed:
#: an untracked or ignored file — another hand's worktree under the
#: checkout, `.claude/`, a scratch clone, `.env` — is out of scope BY
#: DEFINITION, because no commit carries it and no gate ships it.
#:
#: **THE WIDENING, MEASURED AT ONE TIP — and the first version of this
#: line was a MIS-DATED PAIR.** It read *"7 trees / ~100 files → 16 trees
#: / 593 files"*, which puts the seven trees' file count as it stood WHEN
#: THE FLOOR WAS WRITTEN beside the sixteen trees' count TODAY, and so
#: overstates the widening about 5.7×. Re-measured 2026-08-30 at one tip:
#: the same seven trees plus the root now hold **511** files and the
#: sixteen hold **597** — a 1.17× widening, and the widening cost ZERO new
#: email findings and exactly one phone finding, pinned below.
#:
#: **AND THE TRUE STORY OF THE OLD `> 90` FLOOR IS BETTER THAN THE ONE
#: THAT PAIR TOLD.** It was not written vacuous. At ~100 files it was 11%
#: of slack — a real backstop — and DRIFT loosened it: the same seven
#: trees are 511 files today, so `> 90` is 82% of slack and seven whole
#: trees could vanish under it. A count floor does not decay because
#: somebody wrote a bad number; it decays because the tree grows and the
#: number does not. That is why the witness below now carries no number at
#: all.
_SKIP_SUFFIX = (".pyc", ".sha256")
#: VENDORED CODE IS NOT OURS AND IS NOT SCANNED. `web/node_modules`
#: carries ~40 real maintainer addresses in upstream LICENSE and
#: package.json files. They are not person-data this system collected,
#: and a guard that went red on every `npm install` would be weakened by
#: whoever met it next — which is how a guard dies.
_VENDOR = frozenset({"node_modules", ".next", "dist", "build", ".venv",
                     "__pycache__", ".git"})

#: ONE NAMED EXCEPTION, not a widened rule. A foreign examiner (Codex
#: GPT-5.6 Sol, EXAM 2, sealed 2026-07-28 under `MANIFEST.sha256`) used
#: `route-agent-7@example.app` for a software agent in a report stamped
#: fictional-data-only. `example.app` is registrable, so it does not
#: join `_ALLOWED_DOMAINS` — and the report is ANOTHER OFFICE'S SEALED
#: RECORD, which this hand may not edit to make its own test green.
#: Pinned as one address in one file so the sealed lane keeps being
#: scanned: a REAL leak there still fires, loudly, and routes to the
#: founder rather than to a cure.
_SEALED_FOREIGN = {("exchange/sealed-lane/EXAM2_HORIZON.md",
                    b"route-agent-7@example.app")}

#: ONE ADDRESS IN ONE TREE — `_SEALED_FOREIGN`'s FORM *AND* ITS REASON,
#: ruled by the founder on 2026-09-05 (ruling 6) the hour the evidence
#: landing went RED on 34 files at once and he refused the two wider cures.
#: 34, not 33: the capture asserts "First list contains 34 additional
#: elements". The thirty-fourth was the banner draft in `fix_plan.md`,
#: whose prose was reworded, so 33 is what this pin covers and 34 is what
#: the gate found. An earlier draft of this comment said 33.
#:
#: **WHAT THE HIT IS:** `noreply@anthropic.com`, the address a commit
#: trailer carries, quoted inside the commit-message drafts and door
#: reports that `evidence/` holds verbatim. Measured, because an earlier
#: draft of this comment said "gate captures" and none of them carries it:
#: the 33 files are 24 `land-msg-*.txt` drafts, 8 door reports and one
#: manifest. `evidence/captures/` holds no e-mail address at all. It is a NO-REPLY ROBOT ADDRESS — it reaches
#: nobody, it names nobody, and it is person-data in no sense this register
#: means. `anthropic.com` is registrable and real, so it does not join
#: `_ALLOWED_DOMAINS`; widening the register for it would exempt every
#: address at that domain in every tree, which is three widenings past what
#: was ruled.
#:
#: **WHY THE FILES ARE NOT EDITED INSTEAD — the cure two sweeps would have
#: reached for.** These are CLOSED RECORDS OF WHAT WAS SAID AND FOUND. A
#: commit-message draft with the trailer redacted no longer matches the
#: commit it exists to record, and a door report with a line removed is no
#: longer what that door found: the thing that
#: makes it evidence is that nothing was changed after the fact, and the
#: hand that wants the green would be the hand rewriting the record. That
#: is the conflict of interest `_VERBATIM_RECORD` refuses one screen down
#: and the one every guard in this file exists to refuse.
#:
#: **AND BOTH SWEEPS THAT READ IT SAID IT WAS FINE.** The migration's own
#: credential sweep and its banner door each read this address and classed
#: it a safe prose hit; the guard disagreed and was right to. That is the
#: whole reason this is a NAMED PIN CARRYING A WITNESS rather than a line
#: in the register: a human read is what the machine check exists to
#: outlast.
#:
#: **EACH ROW IS ONE ADDRESS AND ONE TREE, AND IT IS DELIBERATELY BLIND TO
#: EVERYTHING ELSE.** *Not the domain* — any other local part at a row's
#: domain, anywhere, still fires. *Not the directory* — any other
#: address under `evidence/` still fires. *Not the address at large* — this
#: exact address at any path outside `evidence/` still fires, and that is
#: not a hypothetical: it is the one refusal this pin was written knowing
#: it would leave standing. `evidence/` keeps being scanned in full, so a
#: REAL leak there fires loudly and routes to the founder rather than to a
#: cure — the property `_SEALED_FOREIGN` was pinned narrowly to keep, and
#: the only property that makes an exemption survivable. Driven rather than
#: claimed: `test_the_COMMIT_TRAILER_pin_is_ONE_ADDRESS_IN_ONE_TREE` runs
#: each of those three widenings against this rule and each one REDS.
#:
#: **BY LITERAL, NOT BY DIGEST, AND THE DIFFERENCE IS THE REASON.**
#: `_VERBATIM_RECORD` hides its value because copying a non-fiction-range
#: telephone number into a second file would COMMIT the leak it is pinning.
#: There is nothing to leak here, and a pin a door cannot read is a pin a
#: door cannot falsify.
#:
#: **THE SECOND ROW** is Codex's own no-reply address: the one address every
#: `Codex-Session` commit on main carries in its `Co-Authored-By` line, which
#: the landing engine reads from this table for a Codex manifest's trailer
#: (`trailer_address` in `tools/landing/texts.py`). It is pinned as the first
#: is, by its exact bytes and under `evidence/` only, and the test named above
#: drives each widening against both rows.
_COMMIT_TRAILER = {("evidence/", b"noreply@anthropic.com"),
                   ("evidence/", b"noreply@openai.com")}


def _exempt_email(rel: str, hit: bytes) -> bool:
    """**THE EMAIL SCAN'S NAMED EXCEPTIONS, IN ONE PLACE** — so the witness
    can drive the rule the scan actually applies instead of a copy of it.
    Every row is a pin and none is a rule: one address at one path, or one
    address under one tree. Every other address on this tree, in every other
    file, answers to `registered_email` alone.

    Inlined in the scan until 2026-09-05, which meant `_SEALED_FOREIGN`
    could be widened with nothing to notice. **~~"A widening now has to
    come through this function, and this function has a test."~~ — STRUCK
    THE SAME DAY IT WAS WRITTEN, REFUTED BY A DOOR BY CONSTRUCTION.**
    Dropping the sealed pin's PATH half exempts `route-agent-7@example.app`
    in all sixteen trees, and the whole oracle returned `GREEN ran=24`: no
    leg named the sealed address or its path, and the mutation cited in
    support was `return True`, which every exemption shape catches. **A
    FOLD IS NOT A WITNESS.** The legs are, and they are named here so the
    claim is one grep from falsifiable:
    `test_the_SEALED_FOREIGN_pin_is_ONE_ADDRESS_AT_ONE_PATH` (that pin's
    narrowness), `test_the_COMMIT_TRAILER_pin_is_ONE_ADDRESS_IN_ONE_TREE`
    (this one's), and `test_THE_EXEMPTION_TABLES_HOLD_EXACTLY_THESE_ROWS`
    (what may be IN either table, which is the half no logic leg can
    reach)."""
    return ((rel, hit) in _SEALED_FOREIGN
            or any(hit == addr and rel.startswith(tree)
                   for tree, addr in _COMMIT_TRAILER))


#: ONE NUMBER IN ONE FILE, PER ROW (four rows since PII-1, below) —
#: `_SEALED_FOREIGN`'s FORM, and deliberately NOT
#: its reason. Saying which half is borrowed is the point.
#:
#: **IT IS NOT ANOTHER OFFICE'S SEALED RECORD.** `research/FORK_SWEEP_RAW.md`
#: is this house's own agent transcript, under no `MANIFEST.sha256`, and
#: this hand could physically edit it. What forbids the edit is narrower and
#: sufficient: the file opens *"RAW FORK SWEEP (agent output, verbatim;
#: 2026-08-08)"* and states its own discipline in its first eight lines —
#: *"The agent's record stays verbatim"* — with the 2026-08-09 correction
#: APPENDED ABOVE rather than edited in, so the discipline is a precedent
#: the file has already exercised, not a claim about it. The hand that wants
#: the green would be the hand rewriting the record, which is the conflict
#: of interest every other guard here exists to refuse.
#:
#: **WHAT THE HIT IS:** a FORMAT-COMPARISON EXAMPLE inside a backtick code
#: span, in a line contrasting two spellings of one number in a discussion
#: of opt-out normalization (D25). It is nobody's contact and reaches
#: nobody. **A code span is NOT a general exemption** — a real number
#: pasted into a fence is still a leak — so the carve-out is this value in
#: this file and nothing wider, and `research/` keeps being scanned.
#:
#: **PINNED BY DIGEST, NOT BY LITERAL.** Curing this guard must not COPY a
#: non-fiction-range number into a second file; a `bytes` pin like the one
#: above would do exactly that. A DIFFERENT number in the same file still
#: fires, and this one appearing anywhere else still fires.
#:
#: **THREE MORE ROWS, 2026-09-30 (PII-1; investigator 4748's plan §1 and
#: its fork F-1 option (a), plan door 4751's §5).** The pattern learned to
#: see an unseparated `+` number (E.164) and three landed records carry one
#: that no scan had ever seen, so no check is weaker for pinning them: main's
#: pattern could not produce any of these hits, and every hit it refused
#: is still refused or still pinned. Each value occurs once in its
#: file, and all three are `+1555` then digits outside 01xx — 555-prefixed,
#: so none is an assignable number. The same reason as the first row: the
#: hand that wants the green would be the hand rewriting the record, and the
#: founder refused redacting landed transcripts (ruling 6 of 2026-09-05).
#:  - `research/FORK_SWEEP_RAW.md` (line 447): the E.164 spelling in the
#:    SAME format-comparison example as the first row — the example's two
#:    spellings of one number, now both seen;
#:  - `exchange/blind-investigation-2026-09-01/FABLE-RECORD.md` (line 98): a
#:    door's evidence line quoting a suppression row its own test run read
#:    back — the record of what that door found;
#:  - `fix_plan.md` (line 17788): a scenario's example sender, eight digits,
#:    in the ledger that is append-only (THE_HANDOFF §2.3).
#: The line numbers are where each value sits today and are NOT part of the
#: pin — the table's form is (path, digest) — so the same value added again
#: on another line of the same file would pass. That ceiling is the table's,
#: not this change's.
_VERBATIM_RECORD = {
    ("research/FORK_SWEEP_RAW.md",
     "a28583fa6bb7d64371561ad4c4d8beef22b78b808ea89665d4cc01aee6a4105d"),
    ("research/FORK_SWEEP_RAW.md",
     "8a59780bb8cd2ba022bfa5ba2ea3b6e07af17a7d8b30c1f9b3390e36f69019e4"),
    ("exchange/blind-investigation-2026-09-01/FABLE-RECORD.md",
     "7a8e1bad42416f9a364e27b5494f2499090def39371344dfe39915f3c5dd1a75"),
    ("fix_plan.md",
     "905a43770135d0e3915dc6e53354c7f71b9619a37adef11e55e6876dd5f2501e"),
}


#: ~~`def _trees(): … ROOT.iterdir() … p.is_dir() and p.name not in _VENDOR`~~
#: — RETIRED 2026-09-24 (ruling 88, SR-2(ii)). It read every directory that
#: happened to sit under the checkout, and RED a sibling session on a
#: worktree no commit carried. Its one virtue — *"there is no name to
#: forget"* — survives in `_files`: `git ls-files` names nothing either.


def _scannable(path) -> bool:
    """THIS MODULE ITSELF IS NOT SCANNED — BY A DERIVATION, NOT BY A NAME.

    It carries the planted violation `test_a_PLANTED_violation_is_caught`
    needs, so it cannot scan itself. ~~`path.name !=
    pathlib.Path(__file__).name`~~ excused ANY file anywhere in the tree that
    happened to take this name; one path is one exemption.

    **~~`SELF = pathlib.Path(__file__).resolve()` AT MODULE SCOPE~~ —
    RETIRED 2026-08-30, driven by a door and re-driven here.** `SELF` was a
    NAME, and a name can be AIMED. The witness read THE SAME NAME, so
    retargeting it moved both sides in one edit. Driven at this tip, one
    runtime mutation each, the witness leg (`_everything()` vs the scan)
    alone:

        SELF = .env                              subject and witness the
        SELF = evals/check_pins.py               SAME size, missing=0,
        SELF = packages/spine/api/console_api.py extra=0 -> GREEN, each time

    The totals are deliberately not quoted: they are a repo-wide count that
    moves whenever any lane lands a file, and the finding is that the two
    sides AGREE while a file the operator chose sits outside the scan.
    `.env` is the exact file a door once planted a violation in and was not
    caught. *"One path, not a list" is true about BLAST RADIUS and silent
    about WHICH PATH.*

    So there is no path-valued name left to aim. This side derives its own
    self-path from `__file__`; `_everything()` derives its own with
    `samefile()`, which asks the filesystem for identity rather than
    comparing a string. A one-sided edit reds, which is the only property a
    witness can have.
    """
    return (path.is_file() and not path.name.endswith(_SKIP_SUFFIX)
            and not _VENDOR & set(path.parts)
            and path.resolve() != pathlib.Path(__file__).resolve())


def _files(root=ROOT):
    """THE SUBJECT IS THE TRACKED TREE — ruling 88 of 2026-09-24, SR-2(ii):
    *"the scanner's subject is the tracked tree of the commit under test,
    never the filesystem."* `git ls-files` reads the INDEX, which is what
    `scripts/land.sh` binds to the tree twice per gate and what CI checks
    out, ~~so the bytes scanned are the bytes a commit carries and no
    others~~ — STRUCK 2026-09-24 (ruling 88; door 4430 A5): the PATHS come
    from the index, the BYTES from the working tree (`read_bytes()` on each
    path). They are the bytes a commit carries only where the working tree
    matches the index — always in CI's fresh checkout, and under `land.sh`
    except a FOUNDER_HELD path with a staged side, scanned as it sits on
    disk and committed as the index holds it: a gap older than this
    function, which `land.sh` declares itself (*"THE HELD PATHS ARE ON DISK
    WHILE THE ORACLE RUNS"*).
    The vendor and suffix exclusions and the self-exclusion still apply,
    through `_scannable`, so no tooth moved. `root` is a parameter only so
    the witness can be driven against a throwaway repo; it defaults to this
    one, and a `root` that is not a repository REFUSES (`check=True`) rather
    than scanning nothing.

    ~~**EVERY `GIT_*` VARIABLE IS STRIPPED FROM GIT'S ENVIRONMENT**
    (2026-09-24, door 4430 A3). Git exports absolute `GIT_DIR` and
    `GIT_INDEX_FILE` to a hook in a linked worktree, and either one lists
    ANOTHER repository's index under `-C root`. …~~ — WITHDRAWN THE SAME DAY
    by the bypass door on `ebfd2216`, and kept here so the next hand does not
    put it back. The strip was a NEW LOCAL BYPASS: `scripts/land.sh` passes
    the operator's environment straight through, so with `GIT_INDEX_FILE` or
    `GIT_DIR` exported it binds and commits the index THAT names, while a
    stripped walk scanned `root`'s own — green on paths land.sh never bound.
    **THIS WALK RUNS GIT WITH THE OPERATOR'S ENVIRONMENT, UNTOUCHED**, so the
    index it lists is the index land.sh's `git write-tree` records under that
    same environment: subject, witness and land.sh agree by construction, and
    leg 6 of `test_the_SUBJECT_is_the_TRACKED_tree_and_NOT_the_FILESYSTEM`
    drives it. Only the TEST's own git, on its throwaway repositories, is
    scrubbed.

    ~~**THE ROOT HALF WAS `ROOT.glob("*.md")` AND THAT WAS A SUFFIX
    CENSUS.** `.env`, `Dockerfile`, `.dockerignore`, `.gitignore` and
    `loop.sh` were invisible — a door planted a violation in a root `.md`
    and it was caught, planted the identical one in `.env` and it was
    not. The root is a directory like any other and is read like one.~~
    — history, kept: under `git ls-files` the root is not a half at all,
    just more tracked paths; `.env` is ignored and therefore out of scope,
    which is the ruling and not a regression."""
    listed = subprocess.run(["git", "-C", str(root), "ls-files", "-z"],
                            capture_output=True, check=True).stdout
    for rel in filter(None, listed.split(b"\0")):
        path = root / os.fsdecode(rel)
        if _scannable(path):
            yield path


#: **THE WITNESS'S OWN EXCLUSIONS, SPELLED SEPARATELY ON PURPOSE — and the
#: duplication IS the instrument, not a lapse from the one-definition law.**
#:
#: ~~`_everything()` called `_scannable()`~~ — RETIRED 2026-08-30, driven by
#: a door. `_everything()` genuinely walked `ROOT.iterdir()` on its own
#: account, so a narrowed `_trees()` was caught; but both halves then called
#: `_scannable()`, so `_VENDOR` and `_SKIP_SUFFIX` applied to SUBJECT AND
#: WITNESS IDENTICALLY and the set difference below was **empty by
#: construction** for two of the three vectors its own RED text named.
#: Driven at this tip, 605 files, one runtime mutation each, one run:
#:
#:     _VENDOR |= {'research'}     files=600 witness=600  -> GREEN
#:     _VENDOR |= {'sheets'}       files=572 witness=572  -> GREEN
#:     _SKIP_SUFFIX += ('.py',)    files=394 witness=394  -> GREEN  <- 211
#:     _SKIP_SUFFIX += ('.tsx',)   files=581 witness=581  -> GREEN
#:
#: **211 of 605 files could leave the person-data scan and the witness
#: whose entire job is to notice that would report a clean difference.**
#: The `.md` vector RED, and only through the hand-typed
#: `assertIn("ARCHITECTURE.md", …)` one leg up — a single named file
#: standing in for a census. *The declared census did not disappear; it
#: moved into the one list the witness could not see.*
#:
#: So the witness keeps its OWN copies. `packages/spine/pii.py`'s
#: one-definition law is about a RULE THE PRODUCT KEEPS — one regex, shared,
#: so the static scan and the runtime guard can never disagree. This is the
#: opposite kind of object: a witness that shares its subject's definition
#: is not a witness at all. Two spellings that MUST agree, where a one-sided
#: edit REDS, is the only shape that can testify about the other.
#:
#: **WHAT THIS COSTS, said plainly:** widening the subject — deleting a name
#: from `_VENDOR`, dropping a suffix from `_SKIP_SUFFIX`, moving `ROOT` —
#: now REDS on the assertions below until the same edit is made here. That is
#: the price and it is the point: the change is made twice, deliberately, and
#: it shows in the diff. Silence was the defect.
#:
#: **AND `ROOT` IS HERE SINCE 2026-08-30 BECAUSE IT WAS THE THIRD SHARED
#: NAME AND NOBODY HAD COUNTED.** The round that built this pair enumerated
#: what the witness disowns — `_trees()`, `_VENDOR`, `_SKIP_SUFFIX` — and
#: named `SELF` as the one thing left shared. It read `ROOT` too. One
#: character, driven at this tip (`parents[3]` -> `parents[2]`, so `ROOT`
#: becomes `<repo>/packages`):
#:
#:     ROOT = parents[2]   files=217  witness=217  missing=0  extra=0
#:                         -> set difference CLEAN IN BOTH DIRECTIONS
#:                         the scan collapses to `packages/` ALONE and
#:                         EVERY FILE OUTSIDE IT leaves the person-data scan
#:
#: **AND THE TOTAL IS DELIBERATELY NOT WRITTEN HERE.** The drive above first
#: read 606 files and, an hour later, 608 — two other lanes landed door
#: records while it ran. A tip-total in a comment decays by the hour, which
#: is the exact defect the `> 90` floor above is a monument to. What does not
#: decay is the SHAPE: 217 files remain, everything else leaves, and the
#: witness sees none of it go.
#:
#: The only assertion that reddened was a hand-typed `assertIn` on a path
#: literal — the declared-census instrument this whole arc exists to retire,
#: standing in as the real backstop for the largest vector there is. Both
#: `assertIn`s are gone now and this pair carries the load.
#:
#: **THE ENUMERATION IS NO LONGER TYPED, IT IS DERIVED.** See
#: `test_the_WITNESS_SHARES_NO_NAME_WITH_THE_SUBJECT` below: it walks this
#: module's own AST, takes the transitive closure of module-level names read
#: from `_files` and from `_everything`, and asserts the intersection is
#: EMPTY. A name added to one side and forgotten on the other reds there
#: before it can go silent here — which is what three rounds of hand-counting
#: could not do.
#:
#: **AND ITS OWN IMPORTS, SINCE 2026-09-24** (ruling 88; door 4430 A1).
#: Both walks call git now, and the round that made them do it exempted
#: imports from the closure to keep the intersection empty — which stopped
#: it seeing two collapses it used to see: both walks calling ONE imported
#: helper, and an `import … as` line re-aiming a name both read. The
#: exemption is withdrawn. The witness reads `_w_os`, `_w_pathlib` and
#: `_w_subprocess` instead — the same modules under names only it reads — so
#: the unmodified closure finds nothing shared, and an import re-aimed at the
#: subject's name moves the subject alone, which the set difference sees.
_WITNESS_ROOT = _w_pathlib.Path(__file__).resolve().parents[3]
_WITNESS_VENDOR = frozenset({"node_modules", ".next", "dist", "build",
                             ".venv", "__pycache__", ".git"})
_WITNESS_SKIP = (".pyc", ".sha256")


def _everything(root=_WITNESS_ROOT) -> set[str]:
    """**THE WITNESS'S OWN WALK — it does NOT go through `_trees()`, and
    since 2026-08-30 it does NOT go through `_scannable()` either.**

    The first cured witness iterated `_trees()`, which is the expression
    `_files()` is built from, so a tree that left the subject left its own
    witness in the SAME edit — in zero edits, in fact: the two were one
    expression wearing two names. Driven by a door: restoring the exact
    seven-name tuple the cure was written to kill passed GREEN.

    The second still called `_scannable()`, which reads the two live
    exclusion lists, so a suffix or a vendor name added there narrowed BOTH
    SIDES at once — see `_WITNESS_VENDOR` above for the drive.

    **AND THE THIRD SHARED NAME WAS `ROOT`, WHICH THE ROUND THAT WROTE THIS
    PARAGRAPH DID NOT COUNT.** It disowned `_trees()`, `_VENDOR` and
    `_SKIP_SUFFIX` by name and read `ROOT` in the very next line. Driven at
    this tip: `parents[3]` -> `parents[2]` narrowed the subject to
    `<repo>/packages` and this function narrowed with it — **217 against 217,
    missing 0, extra 0, clean in both directions, and every file outside
    `packages/` gone from the person-data scan.** `_WITNESS_ROOT` is this
    function's own.

    **AND `SELF` WAS THE FOURTH, AND IT WAS THE WORST**, because it was
    CHOOSEABLE: one line aimed the exemption at any single file in the repo
    and this witness certified the total anyway — `.env` included, the exact
    file a door once planted in and was not caught. There is no such name now.
    `_scannable()` derives its self-path from `__file__`; this side asks
    `samefile()`, which is the filesystem's answer rather than a string's.

    So every name this function reads is its own. ~~It shares NOTHING with
    the subject~~ — SUPERSEDED 2026-09-24 (ruling 88; door 4430 A1, A6): it
    shares no NAME with the subject — derived, not asserted: see
    `test_the_WITNESS_SHARES_NO_NAME_WITH_THE_SUBJECT` — and since that date
    its names include its own `_w_os`, `_w_pathlib` and `_w_subprocess`.
    What it DOES share is git's index and the `git` on PATH (the module
    header's first ceiling), and `__file__`, which the interpreter binds —
    and, since the bypass door on `ebfd2216` the same day, the operator's
    environment, on purpose: it is the one `land.sh` binds under.

    **AND SINCE 2026-09-24 IT DOES NOT WALK THE FILESYSTEM EITHER** (ruling
    88, SR-2(ii)). ~~`for top in _WITNESS_ROOT.iterdir(): … top.rglob("*")`~~
    — it asks `git ls-files` for the tracked tree, ON ITS OWN ACCOUNT: its
    own `git` call from its own `_WITNESS_ROOT`, ~~its own `GIT_*` strip~~
    (withdrawn the same day — see `_files`), its
    own vendor and suffix lists, `samefile()` for itself. A subject NARROWED
    — a pathspec added to its `git` call, a moved `ROOT`, a widened
    `_VENDOR` — still reds on the set difference below; a subject that
    quietly WIDENS back to `iterdir()` reds the other way, on the untracked
    files only it can see ~~. Both driven in a throwaway repo by~~ — and
    ONLY where such a file exists (superseded 2026-09-24, door 4430 A6). A
    clean checkout, which is CI's, has none, so there this pair stays GREEN
    on a widened subject: leg 1 of
    `test_the_SUBJECT_is_the_TRACKED_tree_and_NOT_the_FILESYSTEM` carries
    the widening, in a throwaway repo that plants untracked files by
    construction, and its leg 4 drives the narrowing.
    """
    out = set()
    listed = _w_subprocess.run(["git", "-C", str(root), "ls-files", "-z"],
                               capture_output=True, check=True).stdout
    for rel in filter(None, listed.split(b"\0")):
        path = root / _w_os.fsdecode(rel)
        if (path.is_file() and not path.name.endswith(_WITNESS_SKIP)
                and not _WITNESS_VENDOR & set(path.parts)
                and not path.samefile(__file__)):
            out.add(path.relative_to(root).as_posix())
    return out


#: **THE GUARD'S SILENCE, MADE TO LOOK DIFFERENT FROM ITS SUCCESS.**
#: `shared == []` reads exactly the same whether the closure found nothing
#: or LOOKED IN THE WRONG PLACE — which is how the assignment-graph blindness
#: below survived four rounds with every leg green. So before the verdict is
#: believed, the closure is handed sources it is KNOWN to have been blind to
#: and must name the object the two walks share in each.
#:
#: ~~Two shapes: the bare alias and the same alias wearing a type
#: annotation.~~ **RETIRED 2026-08-30 — IT WAS THIS ARC'S OWN DECLARED-CENSUS
#: DEFECT ONE LAYER UP: two typed shapes standing in for a coverage
#: property.** A door found that dropping the very `AugAssign` the round
#: before had added left the two-shape probe at `['_BASE']` while
#: `_WITNESS_VENDOR |= _VENDOR` went silent. Re-driven at this tip, one
#: runtime strip of `_name_closure` at a time against that probe: **SIX OF
#: SEVEN STRIPS PASSED IT** — `AugAssign`, `ClassDef` tracking, transitivity,
#: tuple targets, chained targets, and the RHS walk — and the only one that
#: reddened was `AnnAssign`, which is one of the two shapes the probe typed.
#: *It distinguished TOTAL blindness from success. It could not distinguish
#: "looked in the wrong place", which is what its header claimed.*
#:
#: **SO THE SHAPES ARE NO LONGER TYPED TWICE.** Every shape `_name_closure`
#: follows is written HERE, once, and its docstring names none of its own —
#: it names this table. A shape cannot be claimed in prose without being
#: driven, because the prose holds no shapes. Each row is a source, not a
#: file: the proof costs no live defect here.
_PROBE = """
import pathlib
_BASE = pathlib.Path(__file__).resolve().parents[3]
%s
def _files():
    return ROOT
def _everything():
    return _WITNESS_ROOT
"""

#: `(shape, the binding lines, the names the two walks MUST be found to
#: share)`. Driven row by row, and driven THE OTHER WAY TOO: every row GREEN
#: unstripped, every row RED for at least one one-line strip of
#: `_name_closure`, and — since 2026-09-01 — every ARM of `_module_scope` red
#: for at least one row, DERIVED rather than listed. The list that stood here
#: named ~~"each of the four arms"~~ of a walker that descends FIVE, and the
#: fifth, `cases`, was the one no row reached: stripped, 0 of 13 red, while
#: `handlers` alone red 1 and the descent entirely red 4. A typed mapping
#: beside a declaration is the shape every defeat in this file has worn. See
#: `test_every_ARM_of_the_walker_has_a_ROW_THAT_DIES_WITHOUT_IT`.
_CLOSES = (
    ("a plain module-level `X = Y`",
     "ROOT = _BASE\n_WITNESS_ROOT = _BASE", ["_BASE"]),
    ("an alias wearing a TYPE ANNOTATION (`AnnAssign`)",
     "ROOT: pathlib.Path = _BASE\n_WITNESS_ROOT: pathlib.Path = _BASE",
     ["_BASE"]),
    ("the witness WIDENED FROM the subject (`AugAssign`)",
     "_ALT = frozenset({'x'})\nROOT = frozenset()\nROOT |= _ALT\n"
     "_WITNESS_ROOT = frozenset()\n_WITNESS_ROOT |= _ALT", ["_ALT"]),
    ("a tuple target",
     "ROOT, _WITNESS_ROOT = _BASE, _BASE", ["_BASE"]),
    ("a chained `a = b = c`",
     "ROOT = _WITNESS_ROOT = _BASE", ["_BASE"]),
    ("a direct `_WITNESS_ROOT = ROOT`",
     "ROOT = _BASE\n_WITNESS_ROOT = ROOT", ["ROOT", "_BASE"]),
    ("a function-call indirection",
     "def _pick(p):\n    return p\nROOT = _pick(_BASE)\n"
     "_WITNESS_ROOT = _pick(_BASE)", ["_BASE", "_pick"]),
    ("a hop through a dict literal (transitivity does this one)",
     "_T = {'r': _BASE}\nROOT = _T['r']\n_WITNESS_ROOT = _T['r']",
     ["_BASE", "_T"]),
    ("a module-level `class` NAME",
     "class _K:\n    pass\nROOT = _K\n_WITNESS_ROOT = _K", ["_K"]),
    ("a binding inside a module-level `if` BODY",
     "if True:\n    ROOT = _BASE\n    _WITNESS_ROOT = _BASE", ["_BASE"]),
    ("a binding inside an `except` HANDLER",
     "ROOT = _BASE\ntry:\n    _WITNESS_ROOT = pathlib.Path(_CONFIGURED)\n"
     "except NameError:\n    _WITNESS_ROOT = ROOT", ["ROOT", "_BASE"]),
    ("a binding inside a `finally`",
     "ROOT = _BASE\ntry:\n    pass\nfinally:\n    _WITNESS_ROOT = ROOT",
     ["ROOT", "_BASE"]),
    ("a binding inside an `else` — the env-guarded witness root",
     "import os\nROOT = _BASE\nif os.environ.get('W'):\n"
     "    _WITNESS_ROOT = pathlib.Path(os.environ['W'])\nelse:\n"
     "    _WITNESS_ROOT = ROOT", ["ROOT", "_BASE"]),
    # The `cases` arm, unreached by the twelve rows above until 2026-09-01.
    ("a binding inside a `match` CASE",
     "ROOT = _BASE\nmatch ROOT:\n    case _:\n        _WITNESS_ROOT = ROOT",
     ["ROOT", "_BASE"]),
    # THE ONLY ROW THAT SEPARATES DEPTH 1 FROM DEPTH 2, and the shape is not
    # contrived: `packages/spine/proof/tsa.py:140-156` binds `tsq` and `tsr`
    # at module scope three compounds deep, inside `if __name__` / `with` /
    # `for`. Row 10 differs from this one by exactly one level of nesting.
    ("a binding TWO compounds deep — `proof/tsa.py` ships THREE",
     "ROOT = _BASE\nif True:\n    if True:\n        _WITNESS_ROOT = ROOT",
     ["ROOT", "_BASE"]),
    # THE IMPORT ROWS, 2026-09-24 (ruling 88; door 4430 A1). ~~"An import
    # both walks read is not a knob … until this module REBINDS it"~~, and
    # the two rows that drove it, WITHDRAWN THE DAY THEY WERE WRITTEN: the
    # exemption they drove went blind to the two shapes below, which the
    # unmodified rule catches. An import BOTH walks read is one object under
    # one name — a knob, however it came to be bound — so the witness now
    # imports its own. Each row below is GREEN on the rule as it stands and
    # RED on that exemption, and on a strip of `defined |= imported`.
    ("a DRY collapse: both walks CALL one IMPORTED helper",
     "from shlex import split as _tracked\ndef ROOT():\n"
     "    return _tracked(1)\ndef _WITNESS_ROOT():\n    return _tracked(2)",
     ["_tracked"]),
    ("an `import … as` REBINDING of a name both walks read",
     "import subprocess\nimport shlex as subprocess\ndef ROOT():\n"
     "    return subprocess.run(1)\ndef _WITNESS_ROOT():\n"
     "    return subprocess.run(2)", ["subprocess"]),
)


def _reads(fn, defined: set[str]) -> set[str]:
    """The module-level names `fn` LOADS, its own locals subtracted."""
    local = {a.arg for a in fn.args.args}
    for n in ast.walk(fn):
        if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            local.add(n.id)
        elif isinstance(n, ast.Lambda):
            local |= {a.arg for a in n.args.args}
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            local.add(n.name)
            local |= {a.arg for a in n.args.args}
    return {n.id for n in ast.walk(fn)
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)
            and n.id in defined and n.id not in local}


#: **THE ARMS, WRITTEN ONCE.** `_module_scope` descends these and nothing
#: else, so an arm absent here does not exist — and every element is driven by
#: `test_every_ARM_of_the_walker_has_a_ROW_THAT_DIES_WITHOUT_IT`, which is
#: what a prose list of four could not do for the fifth.
_ARMS = ("body", "orelse", "finalbody")      #: attrs holding a statement list
_GROUPS = ("handlers", "cases")             #: attrs holding objects w/ `.body`


def _module_scope(body):
    """Every statement at MODULE SCOPE — including the ones written inside a
    module-level compound statement, AT ANY DEPTH, whose bodies bind at module
    scope exactly like any other line. A function or class body is a DIFFERENT
    scope and is not descended. WHICH compounds is not typed here either:
    `_ARMS`/`_GROUPS` is the one answer and `_CLOSES` drives every element.

    **THIS EXISTS BECAUSE `for n in tree.body` IS *TOP-LEVEL NODES* AND THE
    DOCSTRING BELOW SAID *MODULE-LEVEL*.** The whole defeat lived in the gap
    between those two words — see `_name_closure`."""
    for n in body:
        yield n
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        for part in _ARMS:
            yield from _module_scope(getattr(n, part, ()))
        for group in (g for a in _GROUPS for g in getattr(n, a, ())):
            yield from _module_scope(group.body)


def _name_closure(root: str, src: str | None = None) -> set[str]:
    """Every module-level name reachable from `root`, TRANSITIVELY — this
    module reading its own AST. Nothing here is typed: the one input is an
    entry point, and which names it reaches is the file's answer, not mine.
    `src` exists so this can be pointed at a source it is HANDED, which is
    how the probe in `test_the_WITNESS_SHARES_NO_NAME_WITH_THE_SUBJECT`
    proves the walk still works without needing a live defect in this file.

    **IT FOLLOWS BINDINGS AT MODULE SCOPE, ADDED 2026-08-30 BECAUSE A DOOR
    DEFEATED THE VERSION THAT DID NOT.** Following function bodies alone
    made two names bound to ONE OBJECT invisible, so the ordinary DRY
    refactor of the duplication this file deliberately keeps —
    `_BASE = …parents[3]; ROOT = _BASE; _WITNESS_ROOT = _BASE` — collapsed
    the witness onto the subject, cut the scan to **217 files** — the
    `packages/` subtree alone, which is the half of that figure that does
    NOT decay — and every leg
    stayed GREEN. Two more, one line each: `_WITNESS_VENDOR = _VENDOR` and
    `_WITNESS_SKIP = _SKIP_SUFFIX`. The stated price — *"the change is made
    twice, deliberately, and it shows in the diff"* — was FALSE after any of
    them, and all three are ONE-SIDED, which is the whole class this guard
    exists to close.

    **AND THAT SENTENCE SAID *MODULE-LEVEL* WHILE THE CODE READ `tree.body`,
    WHICH IS *TOP-LEVEL NODES*.** They are not the same thing, and the whole
    of the next defeat lived in the gap between the two words: a
    module-level binding written inside a module-level `if`, `try` or
    `if/else` never entered `defined` at all, so `_reads` filtered the name
    out of BOTH walks and the intersection came back empty. **Not a missed
    alias — a silently vanished name.** Re-driven at this tip, each spelling
    PLANTED ON DISK and the real suite run against it, against ONE NAMED
    narrowing — `ROOT`'s `parents[3]` -> `parents[2]`, the collapse to
    `<repo>/packages` — so that the only variable across the eight is the
    SPELLING of the witness alias:

        before `_module_scope`, ALL EIGHT   -> 217 files, missing 0,
        if · try · if/else · walrus ·        extra 0, shared [], both
        global · for · with…as · match      closures non-empty, suite OK
        after it, the first three          shared ['ROOT'], suite FAILED

    **AND THE TOTAL IS NOT WRITTEN HERE, FOR THE REASON THIS FILE ALREADY
    GIVES ONE SCREEN UP.** The first draft of this paragraph read
    `611 -> 217`, and the tree moved to 612 inside the same sitting while
    the drive was running — a tip-total in a comment decays by the hour,
    which is the exact defect the `> 90` floor is a monument to. What does
    not decay is the SHAPE: the scan collapses to the `packages/` subtree
    and EVERY FILE OUTSIDE IT leaves the person-data scan, in every one of
    the eight spellings, with the witness reporting a clean difference in
    both directions.

    It never needed a parser: the parser was already here and did not
    recurse. `_module_scope` is eight lines.

    **THE FIVE THAT STILL WALK THROUGH, NAMED RATHER THAN GLOSSED — because
    the one thing this file may not do again is claim a coverage it does not
    have.** Descending compound bodies closes the three above only because
    what sits inside them is an `Assign`. The other five do not bind with an
    assignment at all, and this walk learns nothing from any of them:

        (_WITNESS_ROOT := ROOT)     ast.NamedExpr — a binding inside an
                                    EXPRESSION, legal anywhere a value goes
        global _WITNESS_ROOT        the `global` sits at module scope; the
                                    assignment it governs sits in a function
        for _W in (ROOT,):          ast.For.target
        with … as _W:               ast.withitem.optional_vars
        match ROOT: case _W:        ast.MatchAs.name

    All five still reach 217 files with every leg green — driven on disk
    AFTER the cure, not predicted. Closing them is a BINDING-FORM WALKER:
    every node that can bind a name, rather than every node that looks like
    `X = Y`. That is a wider job than this round bought, and it is written
    down so the next hand inherits it as a KNOWN HOLE rather than finding it
    as a defeat. **AND NONE OF THESE IS EXOTIC — THE HOUSE ALREADY WRITES
    THEM, DERIVED AT THIS TIP RATHER THAN ASSERTED.**
    `packages/spine/tests/__init__.py` binds at module scope inside a `for`
    (one `For`, binding `_name`). And a repo-wide AST scan for module-scope
    constants driven from the environment returns **three**, of which
    `evals/statespec_shards.py` holds two — including

        ROOT = pathlib.Path(os.environ.get("SPINE_TESTS_ROOT", REPO)).resolve()

    **an env-guarded module constant named `ROOT`, already shipped.** So the
    env-guarded witness root is not one `if` away from idiom this house
    writes; it is that idiom, spelled as a statement instead of a call, and
    it RESURRECTS the `SELF` defect the earlier round retired — a name that
    can be AIMED — while hiding from the closure built to catch exactly
    that. That is why the three that ARE assignments were the three worth
    closing first, and why the remaining five are a debt with a name rather
    than a limit on the books.

    (~~`db_util.py` and `test_landing_control.py`~~ — the second was
    RELAYED AND IS WRONG, struck before it landed. `db_util.py` does bind
    `WORKER` from `os.environ`; `test_landing_control.py` binds NOTHING
    from it. Its only `os.environ` is inside a string LITERAL — a shim it
    writes to disk — so it is a substring match wearing a citation, which
    is the exact instrument this file exists to refuse.)

    **EVERY SHAPE THIS FOLLOWS IS WRITTEN ONCE, IN `_CLOSES` ABOVE, AND
    THIS DOCSTRING DELIBERATELY NAMES NONE OF THEM.** It used to name seven
    in prose while the probe typed two, and a door showed exactly what a
    two-element probe buys: strip the `AugAssign` the round before had just
    added and it still returned `['_BASE']` while `_WITNESS_VENDOR |=
    _VENDOR` went silent. Re-driven at this tip, one runtime strip at a
    time, **six of seven passed** — `AugAssign`, `ClassDef` tracking,
    transitivity, tuple targets, chained targets and the RHS walk — and the
    one that reddened, `AnnAssign`, was one of the two the probe typed. *A
    prose list beside a two-element probe is this arc's own declared census
    one layer up.* So the claim and the probe are ONE OBJECT now:
    `test_the_WITNESS_SHARES_NO_NAME_WITH_THE_SUBJECT` drives every row of
    `_CLOSES`, and a shape absent from `_CLOSES` is a shape this file does
    not claim. None of it costs the shipped file anything: it carries zero
    module-level `AugAssign` and zero module-level `AnnAssign`, and the
    closures are byte-identical with and without either.

    **THE `is` TRAP, NAMED SO IT IS NOT "FIXED" INTO THE FILE.** The obvious
    cheaper guard — `assert _SKIP_SUFFIX is not _WITNESS_SKIP` — is already
    FALSE on the shipped, correct file: CPython interns identical constant
    tuples, so `_SKIP_SUFFIX is _WITNESS_SKIP` is `True` today (3.14.3,
    driven). Identity would red a clean file. Names are the question here.

    **STILL OPEN, NAMED RATHER THAN GLOSSED:** a value reached through a
    module-level CLASS BODY (`class K: R = _BASE` … `K.R`). Closing it means
    walking class bodies and attribute access, which is not free, and it is
    a contrived shape next to the one-line refactor above. The class NAME is
    tracked; the attribute is not. **AND AN IMPORT REACHED THROUGH AN
    ALIAS** — named 2026-09-24 (door 4430 A1), older than that day:
    `- imported` below drops it, so `import subprocess`, `subprocess =
    _BASE`, `ROOT = subprocess`, `_WITNESS_ROOT = subprocess` shares `_BASE`
    and reads `[]` here. On the shipped file the two roots are built from
    `pathlib` and `_w_pathlib`, so a module re-aimed under either name moves
    one side only, and the set difference sees it."""
    tree = ast.parse(pathlib.Path(__file__).read_text()
                     if src is None else src)
    body = list(_module_scope(tree.body))
    fns = {n.name: n for n in body
           if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    defined, imported, alias = set(fns), set(), {}
    for n in body:
        if isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            tgts = {x.id
                    for t in (n.targets if isinstance(n, ast.Assign)
                              else [n.target])
                    for x in ast.walk(t) if isinstance(x, ast.Name)}
            defined |= tgts
            rhs = {x.id for x in ast.walk(n.value)
                   if isinstance(x, ast.Name)} if n.value else set()
            for t in tgts:
                alias[t] = alias.get(t, set()) | rhs
        elif isinstance(n, ast.ClassDef):
            defined.add(n.name)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            imported |= {(a.asname or a.name).split(".")[0] for a in n.names}
    defined |= imported
    # ~~`knobs = defined - (imported - set(alias))` — "AN IMPORT IS A KNOB
    # ONLY ONCE THIS MODULE REBINDS IT … never aimable from here without a
    # module-scope assignment"~~ — WITHDRAWN 2026-09-24, the day it was
    # written (ruling 88; door 4430 A1). FALSE: `import shlex as subprocess`
    # aims `subprocess` with no assignment at all, and two walks calling ONE
    # imported helper share it however it is bound; both went GREEN under
    # it. The rule below is the pre-cure rule, unchanged. The `subprocess`
    # and `os` it found shared are gone because the witness imports its own
    # (`_w_subprocess`, `_w_os`, `_w_pathlib`), not because it stopped looking.
    # KeyError here is the RED: an entry point this test names has been
    # renamed away, and the derivation must not quietly walk nothing.
    fns[root]
    seen, todo, out = set(), [root], set()
    while todo:
        f = todo.pop()
        if f in seen:
            continue
        seen.add(f)
        # `X = Y` AT MODULE SCOPE IS ONE OBJECT UNDER TWO NAMES, so reaching
        # X reaches Y. `& defined` is THE SAME PREDICATE `_reads` applies, and
        # it is load-bearing: without it `__file__` and `frozenset` — read by
        # both sides, bound by neither — RED THE SHIPPED FILE. `- imported` is
        # the other half: ~~both walks legitimately read `pathlib`~~ — until
        # 2026-09-24, when the witness took its own `_w_pathlib` (door 4430
        # A1); on the shipped file it now does no work, and it is the hole
        # named under STILL OPEN above. Both were
        # false REDs on a clean tree before this line was driven.
        linked = (alias.get(f, set()) & defined) - imported
        out |= linked
        todo += linked
        for name in (_reads(fns[f], defined) if f in fns else ()):
            out.add(name)
            if name in fns or name in alias:
                todo.append(name)
    return out


class FictionalRegisterTest(unittest.TestCase):
    def test_every_email_address_is_in_the_fictional_register(self):
        # **THE FAILURE NAMES THE FILE AND THE CLASS, NEVER THE VALUE.**
        # The first version interpolated the match itself. A guard whose
        # RED prints the address it found copies the leak into the CI log,
        # into the terminal scrollback and into whatever record quotes the
        # run — and this guard exists precisely because a person's details
        # must not travel. `grep` is one command away for the hand that
        # needs it, and that hand is looking at the file already.
        bad = []
        for path in _files():
            rel = path.relative_to(ROOT).as_posix()
            for hit in _EMAIL.findall(path.read_bytes()):
                if _registered_email(hit) or _exempt_email(rel, hit):
                    continue
                bad.append(rel)
        self.assertEqual(sorted(set(bad)), [],
                         "these files carry an EMAIL ADDRESS outside the "
                         "fictional register — the repo is T0 and NO real "
                         "person-data may appear in it, in a fixture least "
                         "of all. The value is deliberately not printed")

    def test_every_telephone_number_is_in_the_fictional_register(self):
        bad = []
        for path in _files():
            rel = path.relative_to(ROOT).as_posix()
            for hit in _PHONE.findall(path.read_bytes()):
                if _ALLOWED_PHONE.search(hit):
                    continue
                if (rel, hashlib.sha256(hit).hexdigest()) in _VERBATIM_RECORD:
                    continue
                bad.append(rel)
        # FILE AND CLASS, NEVER THE VALUE — see the sibling above.
        self.assertEqual(sorted(set(bad)), [],
                         "these files carry a TELEPHONE NUMBER outside "
                         "555-01xx, which is the range reserved for fiction. "
                         "The value is deliberately not printed")

    def test_the_TELEPHONE_pattern_is_not_vacuous(self):
        """A door measured ZERO phone matches across 60 files while the
        repo carried a fictional `+1-555-0142` the pattern could not
        see. A check that never fires on real content is not a check,
        and asserting a clean tree stays clean proves nothing.

        **THE E.164 FORMS (PII-1, investigator 4748's plan §5 W2; plan
        door 4751's A6 and A7), AND WHAT THEY ARE REDUNDANT WITH.**
        Deleting the pattern's E.164 alternative outright is refused end
        to end by `test_your_number_never_reaches_the_mind` as well, so
        these forms add no signal on that sabotage. Their own signal is
        the boundaries: a hex look-ahead on that alternative loses the
        number glued to `Digits`, and a hex look-behind loses the one
        right after `Called` — the provider's signing string glues fields
        together exactly so. All fiction: a real-shaped value here would
        be the leak this file exists to refuse."""
        seen = sum(len(_PHONE.findall(p.read_bytes())) for p in _files())
        self.assertGreater(seen, 0,
                           "the telephone pattern matches NOTHING in this "
                           "repo — it is vacuous, not clean")
        for form in (b"617-555-0142.", b"1-617-555-0142", b"617.555.0142",
                     b"(617) 555-0142", b"(617)555-0142", b"6175550142",
                     # E.164, unseparated: bare, short, a webhook body,
                     # glued on both sides, hex right before the `+`, a URI
                     b"+16175550142", b"+15550142",
                     b"To=+16175550142&From=+16175550143",
                     b"Caller+16175550142Digits", b"Called+16175550142",
                     b"tel:+16175550142",
                     b"+1-555-0142", b"+44 20 7946 0958"):
            with self.subTest(form=form.decode()):
                self.assertTrue(_PHONE.findall(form),
                                "a natural prose form of a telephone "
                                "number is invisible to the pattern")

    def test_the_TELEPHONE_pattern_does_not_cry_wolf(self):
        """The other edge of the same blade. A pattern loose enough to
        see every prose form matched a nil UUID and two sha256 digests
        — and a check that fires on every hash gets weakened by whoever
        meets it next, which is how a guard dies.

        **E.164'S EDGES (PII-1, the plan's W3; plan door 4751's A5).**
        Quiet before the cure and after it. A `+` then sixteen digits is
        past E.164's fifteen (dropping the alternative's `(?!\\d)` reds
        it); a `+` then seven is under the alternative's floor (lowering
        the floor to seven reds it); the UTC offsets, the millisecond
        epoch and the run id are no telephone number at all (an
        alternative that forgot its `+` reds on the epoch, the run id and
        the basic-format stamp)."""
        for quiet in (b"00000000-0000-4000-8000-000000000001",
                      b"245e655f6e8202920641c8a69673bb5b9477ef779f1b94ac",
                      b"b70a55060fa63f6e8075175727b415ed23923a",
                      b"version 1.20.0400", b"2026-08-02T07:45:00Z",
                      # Q-39 (ruled 2026-08-08): a bare Unix epoch starts
                      # '1' and is no valid NANP number — quiet by law.
                      b"1754640300",
                      # E.164's ceiling and floor, and `+` strings that
                      # are not numbers (a microsecond epoch, 2**20).
                      b"+1759236000000000", b"+1048576 bytes",
                      b"2026-09-30T18:20:00+00:00",
                      b"2026-09-30T18:20:00+05:30", b"20260930T182000+0530",
                      b"1759236000000", b"run 10987654321"):
            with self.subTest(quiet=quiet.decode()):
                self.assertFalse(_PHONE.findall(quiet),
                                 "a digest, a UUID or a timestamp read as "
                                 "a telephone number")

    def test_the_scan_REACHES_EVERY_FILE_THE_REPO_HAS(self):
        """The witness that this witness is not inert.

        Three times in this slice a test passed because it could not
        reach the condition it named. A register check that silently
        scanned nothing would be the fourth — and the golden transcript
        is the exact file the docket says nothing machine-checks.

        **THE WITNESS HAS FAILED FOUR TIMES AND EACH TIME THE SAME WAY: it
        was made out of the thing it was witnessing.** A `> 20` floor, then
        a `> 90` floor, then a seven-name tuple that could only ever name
        the seven names the scan already had, then a loop over `_trees()` —
        which is the expression `_files()` is BUILT from, so a tree left the
        subject and its own witness in one edit. A door drove exactly that:
        the original seven-name tuple restored, `research/` deleted from the
        walk, a three-tree subject — all three GREEN.

        **AND THEN THE FOURTH, WHICH IS THE SAME DEFECT ONE LAYER DOWN.**
        The walk stopped sharing `_trees()` and kept sharing `_scannable()`,
        so the two EXCLUSION lists still applied to both sides at once.
        Driven at this tip: `_SKIP_SUFFIX += ('.py',)` took **211 of 605**
        files out of the person-data scan and this test passed GREEN,
        because the witness lost the same 211. The RED text below named that
        vector by name while being unable to see it.

        So the witness now shares ~~NO expression~~ no NAME with the subject
        — superseded 2026-09-24 (door 4430 A6): both walks run the one
        command `git -C <root> ls-files -z`, spelled twice; the witness's
        own `_w_subprocess`, root, ~~`GIT_*` strip,~~ exclusion sets and
        `samefile()` are independent of the subject's, and git's index and
        the `git` on PATH are shared by construction (the module header's
        first ceiling) — as, since the bypass door the same day, is the
        operator's environment, which `land.sh` binds under. It walks
        ~~`ROOT.iterdir()`~~ — since 2026-09-24, `git ls-files` (ruling 88)
        — on its own account and applies its OWN
        `_WITNESS_VENDOR` and `_WITNESS_SKIP`. ~~Re-driven at this tip, one
        runtime mutation each, one run: `_trees()` cut to three trees RED
        (198 files) · `_VENDOR |= {'research'}` RED (5) · `_VENDOR |=
        {'sheets'}` RED (33) · `.py` RED (211) · `.tsx` RED (24) · `.md`
        RED (153).~~ — that tip's drive, of a `_trees()` retired 2026-09-24
        (ruling 88). Re-driven the same day against the tracked-tree
        subject, one in-memory mutation each: `_VENDOR |= {'research'}` ·
        `{'sheets'}` · `_SKIP_SUFFIX += ('.py',)` · `('.md',)` · a pathspec
        on the subject's own `git` call — each RED on the set difference,
        with its counts left out for the reason given at `_WITNESS_ROOT`.
        The clean tree is GREEN, and it is the only thing that
        is: there is no number left in this test to loosen.
        """
        scanned = {p.relative_to(ROOT).as_posix() for p in _files()}
        # ~~`assertIn("packages/spine/tests/golden/aspen_elevator.json", …)`
        # and `assertIn("ARCHITECTURE.md", …)`~~ — DELETED 2026-08-30, and
        # they are the reason this paragraph exists. A door narrowed `ROOT`
        # by one character; the set difference below stayed clean in both
        # directions because the witness read `ROOT` too, and THESE TWO
        # LINES were the only thing that reddened. A witness whose real
        # backstop for its largest vector is two typed path literals is a
        # declared census wearing an `assertIn`, which is the instrument
        # this arc was convened to retire. `_WITNESS_ROOT` carries that
        # vector now, and carries it as a set difference naming every
        # file outside `packages/` rather than as two names somebody
        # remembered to type.
        # THE ROOT HALF, WITHOUT NAMING A ROOT FILE. Asserting `Dockerfile`
        # by name would red the day it is renamed; asserting that SOMETHING
        # at the root with a suffix other than `.md` is scanned is the
        # property `ROOT.glob("*.md")` failed to have.
        self.assertTrue(
            [f for f in scanned if "/" not in f and not f.endswith(".md")],
            "the root half of the walk reaches only `.md` files again — "
            "`Dockerfile` and `loop.sh` are back outside the scan")
        # **NO NUMBER. THE WITNESS IS A SET DIFFERENCE, AND ITS OTHER SIDE
        # IS NOT `_trees()`.** Every count floor this witness has worn has
        # failed the same way: `> 20` let half the tree vanish, `> 90` let
        # SEVEN WHOLE TREES vanish, and `> 400` — 33% of slack against 597
        # — was the same species one size up. A hand-typed number with
        # slack in it is a declared census wearing a comparison operator,
        # and it decays every day the tree grows. `_everything()` asks
        # `git ls-files` on its own account, so there is nothing for a
        # narrowed subject to take with it.
        self.assertEqual(
            sorted(_everything() - scanned), [],
            "files this repo HAS are not being scanned for person-data. "
            "The subject has been narrowed — a pathspec on its `git ls-files`, "
            "a suffix added to `_SKIP_SUFFIX`, a name added to `_VENDOR` — "
            "and every register assertion above is now silent about the "
            "files listed here")
        self.assertEqual(
            sorted(scanned - _everything()), [],
            "the scan reaches files the witness cannot see. EITHER "
            "`_everything()` has gone deaf and can no longer prove the scan "
            "is total, OR the subject was WIDENED on one side only — a name "
            "deleted from `_VENDOR`, a suffix dropped from `_SKIP_SUFFIX` — "
            "and `_WITNESS_VENDOR`/`_WITNESS_SKIP` were not widened with "
            "it. If the widening is what you meant, make it twice, in this "
            "commit: the second spelling is what lets this test say anything "
            "at all about the first")

    def test_the_SUBJECT_is_the_TRACKED_tree_and_NOT_the_FILESYSTEM(self):
        """RULING 88 OF 2026-09-24 (SR-2(ii)), DRIVEN IN A THROWAWAY REPO —
        never in this tree, because the proof needs a planted violation.

        Four legs, and the two that could pass on the old file are named:
        (1) a stray UNTRACKED directory and an untracked root file beside a
        tracked one are NOT scanned — RED on the `iterdir()` walk this
        replaces; (2) a TRACKED file carrying a violation IS still caught,
        by the same shared patterns — the tooth that must survive the cure;
        (3) the witness sees exactly what the subject sees — true of the old
        pair too, and here so that (4) means something; (4) a subject aimed
        at a subtree is caught by the witness as a non-empty difference.
        The planted bytes are the ones `test_a_PLANTED_violation_is_caught`
        already carries; ~~no new number enters this file~~ — true, and not
        enough (door 4430 B1, 2026-09-24): the line that RETYPED them was an
        added line, and check 5 of `evals/check_landing.py` refuses a range
        in which any added line carries a non-fictional shape. They are READ
        now, by name, from that test's own `planted` in this module's AST, so
        no line of this test spells them.

        **(5), 2026-09-24 (door 4430 A3): legs 1-4 run twice, the second
        time with `GIT_DIR` and `GIT_INDEX_FILE` exported at a scratch
        repository** — as git exports them, absolute, to a hook in a linked
        worktree — and that repository's index must be byte-identical after.
        Inherited, they sent `git init` to re-initialise it and `git add` to
        stage this test's fixture INTO it. So every git here gets `-C` and an
        environment with every `GIT_*` variable gone, the global and system
        config pinned off and `HOME` in the temp dir; ~~the two walks strip
        `GIT_*` too, and the second pass is what proves they do~~ — withdrawn
        the same day (the bypass door on `ebfd2216`). The export now covers
        the TEST's own git alone; the walks follow whatever environment they
        are given, so legs 1-4 hand them a neutral one.

        **(6), the same day (the bypass door on `ebfd2216`): with
        `GIT_INDEX_FILE` exported at a scratch index, the subject and the
        witness list THAT index, and it is the index `git write-tree` —
        `scripts/land.sh`'s bind — records under the same environment.**
        Scanned, witnessed and bound are one set by construction. A walk that
        scrubs its environment again reads the repository's own index and
        reds here."""
        # THE PLANTED BYTES BY REFERENCE (B1): the other test's own `planted`,
        # read from this module's AST — nothing on any line here retypes it.
        planted = next(
            ast.literal_eval(n.value)
            for f in ast.walk(ast.parse(pathlib.Path(__file__).read_bytes()))
            if getattr(f, "name", "") == "test_a_PLANTED_violation_is_caught"
            for n in f.body
            if isinstance(n, ast.Assign)
            and ast.unparse(n.targets[0]) == "planted")
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp).resolve()

            def scrubbed(**pin):
                # BUILT AT CALL TIME, so leg 5's export is what it strips.
                # `XDG_CONFIG_HOME` goes too: git's user ignore file under it
                # would route around `HOME`. `pin` is leg 6's one deliberate
                # variable, and nothing else is let back in.
                env = {k: v for k, v in os.environ.items()
                       if not k.startswith("GIT_") and k != "XDG_CONFIG_HOME"}
                env.update(GIT_CONFIG_GLOBAL=os.devnull,
                           GIT_CONFIG_NOSYSTEM="1", HOME=str(tmp), **pin)
                return env

            def git(where, *args, **pin):
                subprocess.run(["git", "-C", str(where), *args],
                               env=scrubbed(**pin), check=True)

            outer = tmp / "outer"         # the repository a hook's env names
            outer.mkdir()
            git(outer, "init", "-q")
            (outer / "a.md").write_bytes(b"fictional only\n")
            git(outer, "add", "a.md")
            index = outer / ".git" / "index"
            before = index.read_bytes()
            aimed = {"GIT_DIR": str(outer / ".git"),
                     "GIT_INDEX_FILE": str(index)}
            for n, exported in enumerate(({}, aimed)):
                with self.subTest(exported=sorted(exported)):
                    repo = tmp / str(n)
                    repo.mkdir()
                    with mock.patch.dict(os.environ, exported):
                        git(repo, "init", "-q")
                        (repo / "kept").mkdir()
                        (repo / "kept" / "note.md").write_bytes(planted)
                        (repo / "README.md").write_bytes(b"fictional only\n")
                        git(repo, "add", "kept/note.md", "README.md")
                    (repo / "stray").mkdir()             # untracked directory
                    (repo / "stray" / "note.md").write_bytes(planted)
                    (repo / "stray.md").write_bytes(planted)   # untracked file
                    # NEUTRAL, because the walks follow the environment they
                    # are handed (leg 6) and legs 1-4 are about `repo` alone.
                    with mock.patch.dict(os.environ, scrubbed(), clear=True):
                        scanned = {p.relative_to(repo).as_posix()
                                   for p in _files(repo)}
                        self.assertEqual(
                            scanned, {"README.md", "kept/note.md"},
                            "the subject is reading the FILESYSTEM again: an "
                            "untracked directory or file beside a tracked "
                            "one entered the scan")
                        caught = [p.relative_to(repo).as_posix()
                                  for p in _files(repo)
                                  if [h for h in _EMAIL.findall(p.read_bytes())
                                      if not _registered_email(h)]
                                  or [h for h in _PHONE.findall(p.read_bytes())
                                      if not _ALLOWED_PHONE.search(h)]]
                        self.assertEqual(caught, ["kept/note.md"],
                                         "a TRACKED violation is no longer "
                                         "caught")
                        self.assertEqual(_everything(repo), scanned,
                                         "the witness and the subject disagree "
                                         "on a clean throwaway repo, so the "
                                         "difference below cannot be read")
                        narrowed = {p.relative_to(repo).as_posix()
                                    for p in _files(repo / "kept")}
                        self.assertEqual(
                            sorted(_everything(repo) - narrowed),
                            ["README.md"],
                            "the witness certified a subject aimed at ONE "
                            "subtree — a narrowed subject is exactly what it "
                            "exists to catch")
            self.assertEqual(
                index.read_bytes(), before,
                "this test's own git reached ANOTHER repository's index: with "
                "`GIT_DIR`/`GIT_INDEX_FILE` exported — as git does inside a "
                "hook in a linked worktree — it staged the fixture there. "
                "Every git here needs `-C` and a scrubbed environment")
            # LEG 6 — THE INDEX LAND.SH BINDS IS THE INDEX SCANNED. A scratch
            # index holding only `stray.md`, which `repo`'s own index does not
            # list; then, under ONE environment that exports it, the two
            # walks and land.sh's bind (`git write-tree`) are each asked.
            scratch = tmp / "scratch.index"
            git(repo, "add", "stray.md", GIT_INDEX_FILE=str(scratch))
            with mock.patch.dict(os.environ,
                                 scrubbed(GIT_INDEX_FILE=str(scratch)),
                                 clear=True):
                scanned = {p.relative_to(repo).as_posix()
                           for p in _files(repo)}
                tree = subprocess.run(["git", "-C", str(repo), "write-tree"],
                                      capture_output=True, check=True)
                bound = {os.fsdecode(p) for p in subprocess.run(
                    ["git", "-C", str(repo), "ls-tree", "-r", "--name-only",
                     "-z", tree.stdout.strip()],
                    capture_output=True, check=True).stdout.split(b"\0") if p}
                self.assertEqual(
                    scanned, {"stray.md"},
                    "with `GIT_INDEX_FILE` exported the subject did NOT read "
                    "that index, so it scans one index while `scripts/land.sh` "
                    "binds another — a green run on paths land.sh never bound")
                self.assertEqual(_everything(repo), scanned,
                                 "the witness read a different index from the "
                                 "subject under one environment")
                self.assertEqual(bound, scanned,
                                 "`git write-tree` — land.sh's bind — records "
                                 "a different set from the one scanned")

    def test_the_WITNESS_SHARES_NO_NAME_WITH_THE_SUBJECT(self):
        """**THE ENUMERATION, DERIVED — and it exists because three
        consecutive rounds enumerated it BY HAND and three got it wrong.**

        The witness above can only testify about the subject if it reads none
        of the subject's names. That claim has been made in this file's prose
        four times, and each time somebody counted the names by eye:

          · round one disowned `_trees()` and still shared `_scannable()`
          · round two disowned `_scannable()` and still shared `_VENDOR`
            and `_SKIP_SUFFIX` through it
          · round three disowned all three by name — and read **`ROOT`** in
            the next line without noticing, and called **`SELF`** safe on a
            property (*"one path, not a list"*) that is true about blast
            radius and silent about which path

        Every one of those was a door's find, never the author's. So the
        count stops being a sentence and becomes a computation: parse this
        module, take the transitive closure of module-level names read from
        `_files` (the subject's walk) and from `_everything` (the witness's),
        and require the intersection to be EMPTY.

        Derived at this tip, before the cure — `{'ROOT', 'SELF',
        '_SKIP_SUFFIX', '_VENDOR'}` against `{'ROOT', 'SELF',
        '_WITNESS_SKIP', '_WITNESS_VENDOR'}`, **shared = `['ROOT',
        'SELF']`** — and after it, `[]`.

        **THE CEILING, NAMED RATHER THAN GLOSSED.** This asks about NAMES,
        which is the right question for *"do the two walks share a knob"* and
        the wrong one for everything else: it cannot tell what a name is
        BOUND to, so two independent names holding the same wrong value are
        invisible here. And `__file__` is read by both sides and is not in
        this set — no line of this module binds it, the interpreter does, so
        reaching it is a two-sided edit by construction, the same class as
        editing `_VENDOR` and `_WITNESS_VENDOR` together. That price is
        named above as the price and the point. What this closes is the
        ONE-SIDED edit, which is the only thing a witness can close.
        """
        # DOES THE GUARD'S SILENCE DIFFER FROM ITS SUCCESS? Not until this
        # leg: `[]` below is only worth reading if the walk can still SEE.
        # **AND NOT UNTIL 2026-08-30 DID IT ASK THAT ABOUT MORE THAN TWO
        # SHAPES.** Six of seven capability strips walked through the
        # two-shape version. So the shapes are not typed here: every shape
        # `_name_closure` claims to follow is a row of `_CLOSES`, and every
        # row is driven. A claim that is not probed cannot be written down,
        # because the claim IS the probe.
        for shape, binding, expect in _CLOSES:
            with self.subTest(shape=shape):
                src = _PROBE % binding
                self.assertEqual(
                    sorted(_name_closure("_files", src)
                           & _name_closure("_everything", src)), expect,
                    "THE CLOSURE NO LONGER FOLLOWS " + shape + ", so the "
                    "empty intersection below is SILENCE, NOT SUCCESS: a "
                    "witness aliased onto the subject in THAT spelling reads "
                    "as a clean witness while both walks share one object. "
                    "Probe source: " + src)
        subject = _name_closure("_files")
        witness = _name_closure("_everything")
        # NOT VACUOUS, AND NOT BY A NUMBER — this file's own law forbids a
        # hand-typed floor with slack in it. A derivation that has gone blind
        # returns the empty set for both walks, and an empty intersection
        # would then mean nothing at all. Each walk must read SOMETHING.
        self.assertTrue(subject, "the subject's name closure is empty — this "
                        "derivation has gone blind and its verdict below is "
                        "worth nothing")
        self.assertTrue(witness, "the witness's name closure is empty — see "
                        "above; an empty intersection proves nothing here")
        self.assertEqual(
            sorted(subject & witness), [],
            "THE WITNESS READS A NAME THE SUBJECT READS, so a one-sided edit "
            "to that name moves BOTH walks and the set difference in "
            "`test_the_scan_REACHES_EVERY_FILE_THE_REPO_HAS` is empty by "
            "construction. That is how `ROOT` hid: `parents[3]` -> "
            "`parents[2]` collapsed the scan to `packages/` alone — 217 "
            "files — and the witness certified the total. Give it its own "
            "spelling — `_WITNESS_ROOT`, `_WITNESS_VENDOR`, `_WITNESS_SKIP` "
            "are the precedent — or the witness is not a witness. Shared: ")

    def test_every_ARM_of_the_walker_has_a_ROW_THAT_DIES_WITHOUT_IT(self):
        """**THE ARM-TO-ROW MAPPING, COMPUTED — because the typed one drifted
        inside the round that wrote it.** The header listed *"the four arms of
        `_module_scope`"* beside a walker descending five, and the fifth,
        `cases`, was the unwitnessed one — stripped, 0 of 13 rows red, while
        its own docstring claimed `match`. The over-claim and the omission
        agreed with each other, which is why no reader caught it.

        So no arm is named here: `_ARMS + _GROUPS` IS the descent, and a sixth
        arm is driven the day it is written. **THE CEILING** — this derives
        ARM coverage, not ROW coverage, and DEPTH is not an arm: the recursion
        below depth 1 is checked by the two-compounds-deep row of `_CLOSES`
        alone."""
        def reds():
            return [shape for shape, binding, expect in _CLOSES
                    if sorted(_name_closure("_files", _PROBE % binding)
                              & _name_closure("_everything", _PROBE % binding))
                    != expect]

        arms = _ARMS + _GROUPS
        # THE OUTER HALF, AND IT IS TWO-SIDED. An empty arm list runs the loop
        # zero times and passes green on nothing; a table that is ALREADY red
        # makes every strip below "die" for a reason that is not the arm.
        # Neither is distinguishable from success without these two lines.
        self.assertTrue(arms, "`_module_scope` descends NOTHING — the loop "
                        "below runs zero times and proves nothing")
        self.assertEqual(reds(), [], "`_CLOSES` is not green UNSTRIPPED, so "
                         "every arm below dies vacuously and this test says "
                         "nothing about any of them. Fix the rows first")
        g, orig = globals(), (_ARMS, _GROUPS)
        for arm in arms:
            with self.subTest(arm=arm):
                g["_ARMS"] = tuple(a for a in orig[0] if a != arm)
                g["_GROUPS"] = tuple(a for a in orig[1] if a != arm)
                try:
                    dead = reds()
                finally:
                    g["_ARMS"], g["_GROUPS"] = orig
                self.assertTrue(dead, "NO ROW OF `_CLOSES` DIES WITHOUT THE `"
                                + arm + "` ARM of `_module_scope`. The walker "
                                "descends it and the docstring claims it, yet "
                                "every row passes with it removed — so a hand "
                                "that deletes it is told nothing, and a "
                                "witness aliased onto the subject in THAT "
                                "spelling reads as a clean witness. Add a row "
                                "whose binding is reachable ONLY through that "
                                "arm, or delete the arm")

    def test_the_COMMIT_TRAILER_pin_is_ONE_ADDRESS_IN_ONE_TREE(self):
        """**THE EXEMPTION, DRIVEN — because an exemption nobody drives is a
        hole with a comment over it.**

        **AND THE HONEST THING ABOUT THESE LEGS FIRST, because this file has
        been beaten four times by tests that could not fail.** Three of the
        four below CANNOT RED ON THE FILE THIS REPLACED. Before the pin
        nothing under `evidence/` was exempt, so *"a different address there
        still fires"* was true for free, and a witness that passes on the
        state it was written to distinguish is the vacuous shape this
        module's own header records. **What they discriminate is not
        before-and-after, it is NARROW-FROM-WIDE** — each is one of the two
        cures the founder refused, or the domain widening he was never
        offered, written as a refusal. They were driven that way and only
        that way: each loosening substituted at runtime for `_exempt_email`,
        one at a time, against these legs.

            hit == addr (drop the tree)          -> RED on `fix_plan.md`
            rel.startswith(tree) (drop the addr) -> RED on the planted one
            hit.endswith(b"@anthropic.com")      -> RED on the other local
            hit.endswith(b"@openai.com")         -> RED on the other local
            return True                          -> RED on all three

        The FIRST leg is the only one that dies on the old file, and it is
        here because without it the three refusals are all satisfied by an
        exemption that does nothing at all. Every leg runs once per row."""
        inside = "evidence/captures/land-capture-arc1.txt"
        for pinned in (b"noreply@anthropic.com", b"noreply@openai.com"):
            with self.subTest(pinned=pinned.decode()):
                self._one_address_in_one_tree(pinned, inside)

    def _one_address_in_one_tree(self, pinned, inside):
        local, _, domain = pinned.partition(b"@")
        # A local part that could not be anybody, at the same real domain.
        other = b"not-the-pinned-address@" + domain

        self.assertTrue(
            _exempt_email(inside, pinned),
            "the pin does not exempt the address it was written for, so "
            "every refusal below is satisfied by an exemption that does "
            "nothing — and the transcripts under `evidence/` red the gate")
        self.assertFalse(
            _exempt_email(inside, other),
            "NOT THE DOMAIN. A different local part at the pinned domain is "
            "exempt under `evidence/`, so the pin has become a domain and "
            "every address that domain can mint travels with it")
        self.assertFalse(
            _exempt_email(inside, b"j.smith@realuniversity.edu"),
            "NOT THE DIRECTORY. Any address at all is exempt under "
            "`evidence/`, so 163 files have left the person-data scan and "
            "a real leak dropped into one of them is now silent")
        self.assertFalse(
            _exempt_email("fix_plan.md", pinned),
            "NOT THE ADDRESS AT LARGE. The pinned address is exempt "
            "OUTSIDE `evidence/`, which is the whole repo wider than what "
            "was ruled — and the founder was shown this exact path")
        # **BYTE-EXACT, AND NARROWER THAN THE REGISTER ON PURPOSE.**
        # `registered_email` lowercases its domain; this pin does not, so a
        # case spelling of the pinned address FIRES. Nothing said so until a
        # door widened the pin to `hit.lower() == PIN` and all 24 tests
        # passed — the report had claimed "the exact bytes" as a property no
        # leg held, which is this file's first recorded defect wearing a
        # different hat.
        for variant in (b"NoReply@" + domain, local + b"@" + domain.capitalize(),
                        pinned.upper()):
            with self.subTest(variant=variant.decode()):
                self.assertFalse(
                    _exempt_email(inside, variant),
                    "a CASE VARIANT of the pinned address is exempt, so the "
                    "pin is no longer the exact bytes it was ruled to be and "
                    "every spelling of that local part travels with it")
        # `evidence/` IS A TREE, NOT A SUBSTRING. `startswith` is the
        # cheapest right answer and these are the three ways it is got
        # wrong: a root file whose name starts with the word, a sibling
        # tree whose name starts with it, and the word appearing deeper.
        for elsewhere in ("evidence.md", "evidence-lane/x.md",
                          "packages/spine/evidence/x.md"):
            with self.subTest(rel=elsewhere):
                self.assertFalse(
                    _exempt_email(elsewhere, pinned),
                    "this path is NOT under the pinned tree and the pin "
                    "reached it anyway — `evidence/` has become a name "
                    "match rather than a directory")
        # THE SCAN'S WHOLE DECISION, not just its exemption half. This leg
        # is the one that reds if the cure is moved into `pii.py` instead —
        # `ALLOWED_DOMAINS += (b"anthropic.com",)` leaves every leg above
        # green and exempts that domain in all 16 trees at once.
        self.assertFalse(
            _registered_email(other) or _exempt_email(inside, other),
            "the scan's whole decision — the register OR the pins — admits "
            "a non-register address under `evidence/`. If the pinned domain "
            "was added to the register, that is a widening of the whole "
            "repo wearing this pin's clothes")

    def test_the_SEALED_FOREIGN_pin_is_ONE_ADDRESS_AT_ONE_PATH(self):
        """**THE OLDER PIN, DRIVEN AT LAST — and it took a door to notice it
        never had been.** `_SEALED_FOREIGN` has been unwitnessed since it was
        written: the scan's live run proves the pinned pair is SKIPPED, and
        nothing at all proved it is skipped NOWHERE ELSE. Driven: dropping
        its path half (`hit in {addr for _, addr in _SEALED_FOREIGN}`) makes
        a foreign examiner's address exempt in all sixteen trees with the
        full oracle GREEN at 24 tests.

        Three legs, one per half plus the positive that stops the other two
        being satisfied by a pin that does nothing. This is `_COMMIT_TRAILER`'s
        test one shape down — one address at ONE PATH rather than under one
        tree — and it is written here rather than folded into that one
        because a test whose name claims one pin and whose body drives two
        is the prose-vs-code gap this file exists to refuse."""
        sealed_path = "exchange/sealed-lane/EXAM2_HORIZON.md"
        sealed_addr = b"route-agent-7@example.app"
        self.assertTrue(
            _exempt_email(sealed_path, sealed_addr),
            "the sealed-lane pin does not exempt the pair it was written "
            "for — another office's sealed record reds this gate, and the "
            "two refusals below are satisfied by a pin that does nothing")
        self.assertFalse(
            _exempt_email("evidence/x.md", sealed_addr),
            "NOT THE ADDRESS AT LARGE. The sealed examiner's address is "
            "exempt OUTSIDE its own sealed record, so `example.app` now "
            "travels the whole repo on one office's waiver")
        self.assertFalse(
            _exempt_email(sealed_path, b"j.smith@realuniversity.edu"),
            "NOT THE FILE. Any address at all is exempt inside the sealed "
            "record, so the one lane whose whole purpose is to keep being "
            "scanned has left the person-data scan")

    def test_THE_EXEMPTION_TABLES_HOLD_EXACTLY_THESE_ROWS(self):
        """**A PIN ON THE PINS — because every leg above constrains the
        exemptions' LOGIC and not one of them constrains their CONTENTS.**

        A door drove what that permits: adding the row `("packages/",
        b"j.smith@realuniversity.edu")` to `_COMMIT_TRAILER` exempts a
        REAL-LOOKING PERSON ADDRESS under `packages/` with **every leg in
        this module green**, and so does `("evidence/",
        b"careers@anthropic.com")`. Three other rows it tried do red — but
        only because they collide with the probe pairs L2 and L4 happen to
        use, which is accident, not coverage.

        **AND THE ROUTE IN WAS THIS PIN'S OWN STATED VIRTUE.** The change
        that added `_COMMIT_TRAILER` argued that a second pin the founder
        later rules is *"a data row, not a logic edit"* — which is exactly
        the property that lets an exemption be widened by a hand that reads
        this pin as a licence. So the table is pinned to its bytes: a row
        added, removed or altered REDS here until the same hand changes this
        assertion too. That is this file's own idiom — *the change is made
        twice, deliberately, and it shows in the diff* — and it is what the
        founder's *"one address, under one directory"* means as a machine
        check rather than as a sentence.

        **ALL THREE TABLES, not the one the door named.** `_SEALED_FOREIGN`
        and `_VERBATIM_RECORD` carry the identical exposure today; pinning
        two of three would leave the class open at the row nobody looked at.
        A NEW pin is not forbidden by this — it is made VISIBLE, which is the
        whole of what a ruled exemption needs."""
        self.assertEqual(
            _SEALED_FOREIGN,
            {("exchange/sealed-lane/EXAM2_HORIZON.md",
              b"route-agent-7@example.app")},
            "`_SEALED_FOREIGN` no longer holds exactly the one pair the "
            "EXAM 2 waiver covers. If a row was added, say whose ruling "
            "added it, in the comment above it, and change this assertion "
            "in the same commit")
        self.assertEqual(
            _COMMIT_TRAILER, {("evidence/", b"noreply@anthropic.com"),
                              ("evidence/", b"noreply@openai.com")},
            "`_COMMIT_TRAILER` no longer holds exactly its two rows, the one "
            "the founder ruled on 2026-09-05 and Codex's — each ONE address "
            "under ONE tree. A "
            "row here exempts a person-shaped string from the whole "
            "person-data scan under whatever prefix it names; it is his to "
            "rule, and it must show in the diff twice")
        self.assertEqual(
            _VERBATIM_RECORD,
            {("research/FORK_SWEEP_RAW.md",
              "a28583fa6bb7d64371561ad4c4d8beef22b78b808ea89665d4cc01aee6a4105d"),
             ("research/FORK_SWEEP_RAW.md",
              "8a59780bb8cd2ba022bfa5ba2ea3b6e07af17a7d8b30c1f9b3390e36f69019e4"),
             ("exchange/blind-investigation-2026-09-01/FABLE-RECORD.md",
              "7a8e1bad42416f9a364e27b5494f2499090def39371344dfe39915f3c5dd1a75"),
             ("fix_plan.md",
              "905a43770135d0e3915dc6e53354c7f71b9619a37adef11e55e6876dd5f2501e")},
            "`_VERBATIM_RECORD` no longer holds exactly the four digests the "
            "verbatim-record carve-out covers. Same rule as its two "
            "siblings: a row is a ruling, and a ruling shows in the diff")

    def test_the_EMAIL_scan_is_NOT_VACUOUS_AND_THE_PIN_DID_NOT_SWALLOW_IT(self):
        """**THE EMAIL HALF NEVER HAD THE LEG ITS TELEPHONE SIBLING HAS**,
        and an exemption is exactly the change that makes the absence
        matter. A door proved the telephone half entirely vacuous once —
        zero matches across 60 files — and nothing in this file would have
        said a word if the email half went the same way. An
        `_exempt_email` that returned True for everything leaves every
        other assertion here GREEN and the person-data scan dead.

        Two floors, no number typed, no slack in either: the pattern must
        find SOMETHING on this tree, and something it finds must still be
        answered by the REGISTER rather than by a pin. A count with slack in
        it is the instrument this file has retired four times over."""
        seen = by_register = 0
        for path in _files():
            rel = path.relative_to(ROOT).as_posix()
            for hit in _EMAIL.findall(path.read_bytes()):
                seen += 1
                # **~~`seen - exempted > 0`~~ — RETIRED THE DAY IT WAS
                # WRITTEN.** A door read the prose beside it (*"answered by
                # the REGISTER rather than by a pin"*) against the code and
                # found a REFUSED hit satisfies that subtraction just as
                # well: with `registered_email` answering nothing, 52 files
                # became refused and the leg still held. The main assertion
                # reds loudly there, so nothing hid — but a leg that says
                # REGISTER and computes NOT-A-PIN is the prose-vs-code gap
                # this module is a monument to. It now counts the thing it
                # names.
                if _registered_email(hit) and not _exempt_email(rel, hit):
                    by_register += 1
        self.assertGreater(seen, 0,
                           "the EMAIL pattern matches NOTHING in this repo "
                           "— it is vacuous, not clean, and the register "
                           "assertions above are asserting about nobody")
        self.assertGreater(by_register, 0,
                           "NOT ONE email hit on this tree is answered by "
                           "the fictional REGISTER: either the pins have "
                           "swallowed the scan or the register predicate "
                           "has stopped answering, and the assertions above "
                           "are green about nobody")

    def test_a_PLANTED_violation_is_caught(self):
        """And that it would actually fire. Asserting a clean tree is
        clean proves nothing about a dirty one."""
        planted = b"contact j.smith@realuniversity.edu or 415-555-2671"
        self.assertTrue([h for h in _EMAIL.findall(planted)
                         if not _registered_email(h)])
        # The suffix bug the door found, pinned so it cannot return.
        self.assertFalse(_registered_email(b"dean@notexample.edu"))
        self.assertFalse(_registered_email(b"dean@subexample.com"))
        self.assertTrue(_registered_email(b"dean@mail.example.edu"))
        self.assertTrue(
            [h for h in _PHONE.findall(planted) if not _ALLOWED_PHONE.search(h)])


if __name__ == "__main__":
    unittest.main()
