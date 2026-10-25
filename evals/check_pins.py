#!/usr/bin/env python3
"""check_pins.py — the canon-pins gate (Build Phase 1's first testable unit; D-009/D-076).

Real checks only (E3.3): the Vision pin, the §19 mission-contract pin
(E19.1/E19.7 — the campaign's agent-unwritable anchor, D-077), and the
presence of the canonical file set. Workspace gates (tests, typecheck, lint,
build) join GATES as D-009 items 2–4 create the surfaces they run against.
"""
from __future__ import annotations
import hashlib, os, re, sys

# Changes ONLY when 1_Vision.md is amended through the covenant's own process;
# re-seat here in the same act that re-seats the constitution's pin (E4.1).
VISION_SHA256 = "512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21"

# The §19 campaign mission contract (CAMPAIGN_CONTRACT.md, seated 2026-07-31,
# D-077; Amendment 1 = v1.20's START MANIFEST, D-078). Founder-amendment-only
# (E19.7 v1.20); re-pinned here in the same act as each written amendment.
# History: bb8b5149… (D-077 seating) → f508e55a… (v1.20, D-078) → da40bbda…
# (v1.21, 2026-08-19: the oracle-core row moves from a relation to the §22
# constant below, FO-1 order 4) → this value (Amendment 2, the software buildout
# sequence, 2026-09-24, ruling 66). Post-act shas recorded in the append-only D-078.
CONTRACT_SHA256 = "58bcff0f366c56d882292d38cadad0f919ce57039919270d61b4397182df6e37"

# The ratified AC floors of record (exchange/MERGED_FLOORS_PROPOSAL.md, D-058)
# — a START MANIFEST member (v1.20, D-078): the acceptance basis may not
# drift; lowering any floor requires a founder-recorded amendment with
# evidence (the artifact's own law), re-pinned here in that same act.
FLOORS_SHA256 = "a82123745586a55fa4476d06895274d45a9e3048bc6fc14615d603a45d513024"

CANONICAL = [
    "README.md", "GROUNDWORK.md", "GROUNDWORK_VERIFICATION.md",
    "ARCHITECTURE.md", "DECISIONS.md", "FORKS.md", "RESEARCH.md",
    "1_Vision.md", "3_Engineering.md", "CAMPAIGN_CONTRACT.md",
    "fix_plan.md",
]

# ── §22's CONTENT, not its existence (FO-1 resolution, 2026-08-19) ───────────
#
# `3_Engineering.md` sits in CANONICAL above, which only ever asked whether the
# file EXISTS. Its §22 `EXECUTABLE` blocks — the acceptance-oracle core, the
# sharded runner, the loop, the CI workflow, the ignore file — were pinned by a
# RELATION instead: "drift-guarded byte-exact against the canon's §22 on every
# run". The canon in that sentence was this repo's own traveling copy, so a hand
# that edited an embedded block and re-materialized its file moved BOTH SIDES of
# the comparison. The check was structurally incapable of objecting, and did not
# object five times across two days and 535 lines. A mirror cannot refuse.
#
# WHAT THE SEAL ACTUALLY DOES — STATED SMALLER THAN THE FIRST DRAFT, BECAUSE THE
# FIRST DRAFT WAS FALSE. That draft said "a number nobody inside the loop can
# move". An independent door DROVE it and returned GREEN: edit a §22 block, move
# both constants below in the same commit, and this check passes. The overclaim
# was one commit away from being law. Corrected by the founder's ruling 4 at
# `1_Truth/decisions/2026-08-19-amendment-1-the-four-rulings-the-seal-act-needed.md`
# (vault `f17bd89`).
#
# THE TRUE CLAIM: the seal makes the motion VISIBLE AND REVIEWABLE, not
# impossible. Moving §22 now costs a SECOND FILE and a DIFFABLE HASH CHANGE that
# no reviewer can miss, and under E17.1 as amended v1.18 a change moving a §18
# pin row or a guard constant is SEMANTIC BY DEFINITION — so it is a reviewed
# act with an arc. That is strictly more than the relation it replaced, which
# moved both sides of its own comparison and printed green five times. It is not
# an impossibility proof, and it must never be sold as one.
#
# (The stronger claim is available and was considered: seal `check_pins.py`
# itself, so the constants cannot move unwatched either. The founder did not
# take it here. It remains its own act, not a debt this one owes.)
#
# WHO MAY MOVE IT: the founder, in a written amendment, in the SAME ACT that
# lands the block change — never this file alone, never a delegate, and never an
# E8.12 envelope (writes to the constitution are E9.3 actions, envelope-
# inadmissible forever). He seats it by his own hand in the vault's §18
# Registry, repo-keyed to `librationhq/platform` — one seal per repo, because
# each traveler's block set is genuinely its own — and it is mirrored here
# because CI has no vault: the number must travel inside the enforcement root or
# the gate cannot run at all. A traveling copy's §22 MAY now evolve; that
# evolution is lawful only when he re-seals this manifest in the act that lands
# it. Editing a block without re-sealing is the fork this pin exists to refuse.
#
# BOTH CONSTANTS ARE SEALED, and each guards the other. The manifest is the
# printable evidence §18 carries beside the number so any reader can recompute
# it; the sha256 is the number he signs. A hand that moves one and not the other
# breaks the pair — which is the point: a pin that drifts from its subject is
# exactly as bad as a subject that drifts from its pin.
CANON_SECTION22_MANIFEST = (
    "34c88f3081f4b41da4ec0043642da4a554c07dc526d00286439f4e54a2f99a98  .github/workflows/ai-code-gates.yml\n"
    "9abdd5c78c2ed3c922f1e0ae25139e879c4ea0cbacdfc8fa626c0530ee86f9ac  .gitignore\n"
    "adb83571c3c7697d698f13c92eac6509acb750e383b12cc97d51ee69907d5d69  evals/run_evals.py\n"
    "581bd90c2f29225025e832c6612473fafcabf1fb7e5a25d59890d5078a7b2a89  evals/statespec_shards.py\n"
    "b80673ab1211c49c8b40583b134cecc18afc91f36d64655454880721b93a2fb8  loop.sh\n"
)
# THE SEAL'S OWN HISTORY, WHOLE, BECAUSE A NUMBER THAT MOVED TWICE AND SHOWS ONE
# VALUE IS THE KIND OF RECORD THIS ACT EXISTS TO REFUSE:
#   fc30223b…  SEALED 2026-08-19 — the set as it stood at tip f4a7001.
#   e89d9400…  re-sealed in the same act — the amendments move three blocks.
#              THAT ACT WAS REFUSED by an independent door (four findings), so
#              this value never became law and is recorded as reached, not held.
#   e95023b3…  RE-SEALED after the founder's four rulings (amendment 1, vault
#              `f17bd89`): GATE_CHECKS waived in place rather than deleted, the
#              unrecorded quotation removed, the third-site attribution
#              corrected, and this file's own overclaim corrected.
#   a9a1127f…  RE-SEALED under AMENDMENT 2 (vault `780d9bf`,
#              `1_Truth/decisions/2026-08-19-amendment-2-the-gate-runs-its-
#              shards-in-parallel.md`), his ruling *matrix the shards as
#              parallel CI jobs*, recorded BEFORE the workflow was touched.
#              TWO blocks move together and neither is meaningful alone: the
#              workflow gains a six-way shard matrix plus one aggregating
#              context, and `statespec_shards.py` gains the SPINE_SHARD_INDEX
#              knob that matrix drives — so CI runs a SLICE OF THIS RUNNER'S
#              OWN PARTITION rather than a second scheme.
#              ~~← in force.~~ — DATED CORRECTION 2026-08-29: SUPERSEDED by
#              `631793ab…` at the foot of this list. The old words are kept
#              because they were true from 2026-08-19 to 2026-08-29; what was
#              wrong was leaving them unqualified once the value moved.
#              (`evals/records/door-the-road-walk-2026-08-29.md`, DOOR 1, F-S2.)
#              **HOW THIS VALUE WAS PRODUCED, because that is the part a
#              reader must be able to check:** it is `sha256` of the manifest
#              printed above, and the manifest is `section22_manifest()` read
#              off the canon — mechanically derived by the delegated hand,
#              not chosen. What is HIS and is not done by writing it here is
#              the SEATING in the vault's §18 Registry; this file is the
#              mirror CI reads because CI has no vault.
#              (The list's closing law sentence stood HERE until 2026-08-29,
#              when appending the entry below left it mid-list, above the
#              newest value instead of governing it. Restored to the foot of
#              the list — same words, F-S2.)
#   631793ab…  RE-SEALED 2026-08-29 — THE BATCHED §22 CEREMONY (CEREMONY_DIFFS.md).
#              HIS RULING, THIS HAND'S KEYSTROKES, said plainly because the
#              difference between an exemption and a forgery is whether the
#              record admits it: he ruled the ceremony (Eighth Council ruling 6,
#              re-affirmed with the §22 re-seal risk seen; the Ninth Council's
#              ruling 2 for the web job) and granted a written exemption on
#              2026-08-29 for the mechanics; this hand executed them under his
#              live command. THREE FILES MOVED: `.gitignore` (the seal-act of
#              SITTING ① — `.env`/`*.env`, the funded key's protection promoted
#              out of one machine-local exclude), `evals/run_evals.py` (the
#              policy-floors row WIRED in place and its waiver entry REMOVED —
#              retired, not restyled, because a retire-form left as a dict VALUE
#              keeps the label waived and the runner filters waived labels out of
#              execution: the row would have printed a retirement while never
#              running), and `.github/workflows/ai-code-gates.yml` (the console's
#              226 witnesses across 9 files wired into CI for the first time, and
#              `success-condition` taught to REFUSE their red — a job added to
#              `needs:` whose result no step reads is a decorative gate).
#              ← IN FORCE. This is the value `CANON_SECTION22_SHA256` carries
#              below and the one CI enforces; every entry above it is history.
#   ae2e290f…  RE-SEALED 2026-09-24, BY HIS HAND: act 10 of his enacting commit
#              (by the hand under ruling 98, his words adopted; ruling 93,
#              exchange/RULINGS_2026-09-24.md). ONE block moves:
#              `.github/workflows/ai-code-gates.yml` 8212386c… -> 694d3454…,
#              the six oracle shards gaining the locked Node 22 / `npm ci`
#              toolchain the web-tests job already uses, for the D10 copy
#              guard's TypeScript extractor (rulings 70, 92). The other four
#              blocks and the Card are unchanged. The `631793ab…` entry
#              above, and its "← IN FORCE", describe the state before this
#              act and stand unedited; its full value, kept in the tree:
#              631793abf38f88f809a96cf55d41ed17223f27aab97f1dbc1f8f2445a7e3c983
#              Bytes prepared 2026-09-14 and read by two doors:
#              exchange/wording-enactment-2026-09-14/section22-preparation/.
#              ← IN FORCE. This is the value `CANON_SECTION22_SHA256` carries
#              below and the one CI enforces; every entry above it is history.
#   d405f18b…  RE-SEALED 2026-10-13 UNDER HIS STANDING AUTHORITY, NOT BY HIS
#              HAND, and said so: rulings 259 (class 6) and 270 of 2026-10-13
#              (exchange/RULINGS_2026-10-13.md) let the hand pin a dependency
#              from the allowlist he named (bcrypt, argon2-cffi, cryptography)
#              in the sealed files when a door demands it, disclosed in the
#              landing, never a live key. The door was 5029 (its A3); ruling
#              270's question names item 51 of the 2026-10-11 founder batch,
#              which put these four files and this re-seal to him. ONE block
#              moves: `.github/workflows/ai-code-gates.yml` 694d3454… ->
#              34c88f30…, its install line gaining "bcrypt==5.0.0"
#              (LOGIN-LOG-1: the console login verifies the password in the
#              application, so the database never receives it). The other
#              four blocks and the Card are unchanged. The keystrokes are maker
#              5105's (Claude Opus 5.5) under the hand's brief; the value is the
#              sha256 of the manifest above, derived by `section22_manifest()`,
#              not chosen. The vault's §18 seating is his and is owed after the
#              merge. The `ae2e290f…` entry above and its "← IN FORCE" describe
#              the state before this act and stand unedited; its full value,
#              kept in the tree:
#              ae2e290f6285936c215d80fd7a9776483fe1b54111515f4d8ee3e0d3ff653f9a
#              ← IN FORCE. This is the value `CANON_SECTION22_SHA256` carries
#              below and the one CI enforces; every entry above it is history.
#              DATED CORRECTION 2026-10-13 (door 5109's A3, door 5110's A2),
#              under the same rulings: "The door was 5029 (its A3)" above
#              promoted a recommendation to a demand. Door 5029's A3 called
#              the login pre-existing design outside its unit, worth a docket
#              line and not its unit's to cure. The demand is item 51 of the
#              2026-10-11 founder batch (investigator 5093's finding) and ruling
#              270's question, which names item 51. The entry's words stand
#              unedited; the seal and both constants are unaffected. Ruling 274
#              of 2026-10-13: his rulings are his act for this pin.
# A §22 change re-seals by his hand, in the same act, or it is a fork.

CANON_SECTION22_SHA256 = "d405f18b12f75b8d9e60070fca3af6af184cee098e06257c92e5b6301a73208e"

# The canon is read from a FIXED path. No environment override exists anywhere
# in the oracle any more — `CANON_FILE` removed at all three sites: the two
# oracle sites under FO-1 order 5, and `loop.sh`, which FO-1 expressly DEFERRED
# and which is ratified at `1_Truth/decisions/`
# `2026-08-19-amendment-1-the-four-rulings-the-seal-act-needed.md` (`f17bd89`).
# A variable that repoints the reference document is a bypass with no logging.
CANON_PATH = "3_Engineering.md"

_BEGIN = re.compile(r"^<!-- EXECUTABLE: (\S+) BEGIN -->$")
_END = re.compile(r"^<!-- EXECUTABLE: \S+ END -->$")


def section22_manifest(path: str = CANON_PATH) -> str:
    """The canonical §22 manifest: `<sha256>  <path>` per block, sorted by path.

    THE CANONICAL FORM IS PART OF THE SEAL — the extraction rules, the sort
    order, the two-space separator, the trailing newline. Change any of them and
    the number means something else while still looking like a hash.

    Extraction is the DRIFT GUARD'S OWN METHOD, deliberately: `run_evals.py`
    materializes the files from these same regions, so a manifest built any other
    way would seal something the machine does not actually run.

    **WHY THIS FUNCTION IS COPIED HERE INSTEAD OF IMPORTED FROM THE ORACLE.**
    `evals/run_evals.py` is itself one of the blocks this function hashes. A
    verifier that imported its extractor from its own subject could be taught to
    return the sealed answer by editing that subject — the mirror all over again,
    one layer in. So the extractor lives in the enforcement root, whose own
    post-act sha256 is recorded out-of-band in the append-only D-078, and
    `packages/spine/tests/test_section22_seal.py` drives this function and the
    oracle's drift-guard extraction against the same canon and asserts they agree
    block-for-block — so the two copies cannot drift without a witness going red.

    TOTAL, NEVER A SUBSET: every block the canon declares appears in the
    manifest. A block added to §22 and not to the seal moves this number, which
    is what makes an unsealed addition visible rather than merely uncovered.
    """
    blocks: dict[str, str] = {}
    name: str | None = None
    buf: list[str] = []
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            if m := _BEGIN.match(line):
                name, buf = m.group(1), []
                continue
            if name and _END.match(line):
                blocks[name] = "\n".join(buf) + "\n"
                name = None
                continue
            if name and not line.startswith("```"):
                buf.append(line)
    return "".join(
        f"{hashlib.sha256(b.encode()).hexdigest()}  {n}\n"
        for n, b in sorted(blocks.items())
    )


def _manifest_diff(want: str, got: str) -> list[str]:
    """Which block moved — by path, saying appeared / removed / changed."""
    w = {ln.split("  ", 1)[1]: ln.split("  ", 1)[0] for ln in want.splitlines() if ln}
    g = {ln.split("  ", 1)[1]: ln.split("  ", 1)[0] for ln in got.splitlines() if ln}
    out = []
    for p in sorted(set(w) | set(g)):
        if p not in w:
            out.append(f"    + {p}  APPEARED (unsealed block: {g[p]})")
        elif p not in g:
            out.append(f"    - {p}  REMOVED (was sealed at {w[p]})")
        elif w[p] != g[p]:
            out.append(f"    ~ {p}  CHANGED  sealed {w[p]}  ->  now {g[p]}")
    return out


def check_section22() -> bool:
    """§22's blocks match the founder's sealed manifest, and the pair is intact."""
    label = "§22 seal"
    seal = hashlib.sha256(CANON_SECTION22_MANIFEST.encode()).hexdigest()
    if seal != CANON_SECTION22_SHA256:
        print(f"• {label}: ✗ THE PIN AND ITS OWN MANIFEST DISAGREE")
        print(f"  CANON_SECTION22_SHA256 = {CANON_SECTION22_SHA256}")
        print(f"  sha256(CANON_SECTION22_MANIFEST) = {seal}")
        print("  One constant was moved without the other. Both are sealed; they")
        print("  move together in the founder's written amendment or not at all.")
        return False
    try:
        got = section22_manifest()
    except FileNotFoundError:
        print(f"• {label}: ✗ {CANON_PATH} MISSING")
        return False
    if got == CANON_SECTION22_MANIFEST:
        print(f"• {label}: ✓ intact ({len(got.splitlines())} blocks)")
        return True
    print(f"• {label}: ✗ §22 HAS MOVED AWAY FROM THE FOUNDER'S SEAL")
    for line in _manifest_diff(CANON_SECTION22_MANIFEST, got):
        print(line)
    print(f"  sealed manifest sha256: {CANON_SECTION22_SHA256}")
    print(f"  computed              : {hashlib.sha256(got.encode()).hexdigest()}")
    print("  THE LAWFUL MOTION: the founder re-seals this manifest in the SAME ACT")
    print("  that lands the block change. Editing the block without re-sealing is")
    print("  the fork this pin exists to refuse — and moving the pin to match a")
    print("  change he did not seal is that same fork wearing the pin's clothes.")
    return False


def _pin(path: str, want: str, label: str, hint: str) -> bool:
    try:
        h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    except FileNotFoundError:
        print(f"• {label}: ✗ {path} MISSING")
        return False
    if h == want:
        print(f"• {label}: ✓ intact")
        return True
    print(f"• {label}: ✗ MISMATCH {h}")
    print(f"  {hint}")
    return False


def main() -> int:
    ok = _pin(
        "1_Vision.md", VISION_SHA256, "vision pin",
        "restore 1_Vision.md verbatim, or re-seat the pin via the covenant's amendment process — never here alone",
    )
    ok = _pin(
        "CAMPAIGN_CONTRACT.md", CONTRACT_SHA256, "contract pin",
        "the mission contract is founder-amendment-only (E19.7 v1.20); re-pin only with his written amendment (D-077/D-078)",
    ) and ok
    ok = _pin(
        "exchange/MERGED_FLOORS_PROPOSAL.md", FLOORS_SHA256, "floors pin",
        "the ratified AC floors are a START MANIFEST member (D-058/D-078); lowering a floor requires a founder-recorded amendment with evidence, re-pinned in the same act",
    ) and ok
    ok = check_section22() and ok
    missing = [f for f in CANONICAL if not os.path.exists(f)]
    if missing:
        print(f"• canonical set: ✗ missing {missing}")
        ok = False
    else:
        print("• canonical set: ✓ all present")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
