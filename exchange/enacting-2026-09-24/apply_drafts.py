#!/usr/bin/env python3
"""Apply the hand's DRAFTS of the founder's 2026-09-24 enactment to a clean checkout.

The founder runs this himself, on his own fresh branch, reads `git diff`, and edits every
line in his own words before committing. It refuses to run on a tree dirty beyond act 10's
three files (apply_section22.py, step 0), refuses if any anchor is missing (so a moved line is
never silently skipped), and touches exactly the six files named below. It is a draft
applier, not an authority: nothing here enacts anything.

Acts 1 and 2a carry the two addenda answer 30 of 2026-09-14 approved, VERBATIM from their
`## ` headings: read at run time from `exchange/buildout-sequence-preparation-2026-09-14/`
beside this package, and refused unless each file's sha256 is the one answer 30's record
(`exchange/decision-enactment-2026-09-14/public-selections-preview.md`) binds. The only change
to an approved word is ruling 67's one substitution, disclosed in the R2 lead-in. After each
addendum comes a dated READ WITH note (his, drafted for him) that changes no approved word.

Rulings it drafts for (exchange/RULINGS_2026-09-24.md): 66, 67 (R1/R2 with the substitution),
72 (the 6.0 s seed), 77 (lock 1's words), 87 (the five files; the co-keeper's seat), 96 (floors
law 4 for Phase 1: his amendment under floors law 7, appended; law 4's words never rewritten).
"""
from __future__ import annotations
import hashlib, pathlib, re, subprocess, sys

ROOT = pathlib.Path.cwd()
HERE = pathlib.Path(__file__).resolve().parent
def die(msg): print("REFUSED:", msg); sys.exit(2)

st = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True)
if st.returncode != 0: die("not inside a git repository (git status failed)")
# Step 0 (apply_section22.py, act 10) runs before this and changes exactly these paths; any
# other difference means the tree is not a fresh origin/main. The records land on main before
# the branch is cut (README, step 1), so no record file may differ here.
MAY_DIFFER = {"3_Engineering.md", "evals/check_pins.py", ".github/workflows/ai-code-gates.yml"}
if {ln[3:] for ln in st.stdout.splitlines()} - MAY_DIFFER:
    die("the tree differs from origin/main beyond act 10's three files; start from a fresh branch of origin/main")

EDITS = []  # every edit is queued; every anchor is verified before the first byte is written
def edit(path, old, new, count=1): EDITS.append(("edit", path, old, new, count))
def append(path, text): EDITS.append(("append", path, text, None, None))

def run():
    for kind, path, old, new, count in EDITS:
        p = ROOT / path
        if not p.is_file(): die(f"{path}: not a file here")
        if kind == "edit":
            t = p.read_text(encoding="utf-8")
            if t.count(old) != count: die(f"{path}: expected the anchor exactly {count}× and found {t.count(old)}×:\n{old[:120]!r}")
    for kind, path, old, new, count in EDITS:
        p = ROOT / path
        t = p.read_text(encoding="utf-8")
        if kind == "edit":
            p.write_text(t.replace(old, new), encoding="utf-8"); print("drafted:", path)
        else:
            if not t.endswith("\n"): t += "\n"
            p.write_text(t + old, encoding="utf-8"); print("appended:", path)

# ── the approved texts (answer 30 of 2026-09-14), verified by the digests its record binds ─
def approved(name):
    """Answer 30's addendum `name`, from its `## ` heading to its end, and its sha256; refuses
    unless the file hashes to the value public-selections-preview.md records for it."""
    rel = f"exchange/buildout-sequence-preparation-2026-09-14/{name}"
    psp, src = HERE.parent / "decision-enactment-2026-09-14/public-selections-preview.md", HERE.parent.parent / rel
    if not (psp.is_file() and src.is_file()): die(f"answer 30's record or {rel} is missing beside this package ({HERE.parent})")
    bound = re.findall(rf"`{re.escape(rel)}` — SHA-256 `([0-9a-f]{{64}})`", psp.read_text(encoding="utf-8"))
    if len(bound) != 1: die(f"answer 30's binding for {rel} should occur once in public-selections-preview.md; found {len(bound)}")
    raw = src.read_bytes()
    if hashlib.sha256(raw).hexdigest() != bound[0]: die(f"{rel} is not the text answer 30 approved (its sha256 is not {bound[0][:8]}…)")
    body = raw.decode("utf-8")
    if body.count("\n## ") != 1: die(f"{rel}: expected exactly one `## ` heading")
    return body[body.index("\n## ") + 1:], bound[0]

# ── 1. CAMPAIGN_CONTRACT.md — R1, the buildout addendum (answer 30; ruling 66) ──────────────
CONTRACT_ADDENDUM, C_SHA = approved("contract-addendum.md")
R1 = f"""
## Amendment 2 — the software buildout sequence (2026-09-24)

*Enacted 2026-09-24 by the founder's own commit (ruling 66 of 2026-09-24), executed by the
accountable hand under his supervised exception, ruling 98, the words adopted by him: the
contract addendum answer 30 of 2026-09-14 approved for enactment
(`exchange/buildout-sequence-preparation-2026-09-14/contract-addendum.md`, sha256
`{C_SHA[:8]}…`), verbatim from its heading, followed by his READ WITH note.*

{CONTRACT_ADDENDUM}
**READ WITH — the founder's note of 2026-09-24; it changes no approved word.** Later rulings,
recorded in `exchange/RULINGS_2026-09-24.md`, bear on the addendum above as follows:
- "Doctrine's §4.8b HOLD remains the founder's alone to lift" is moot: doctrine-min landed as
  `50e5fd61` (#176), and ruling 89's process has no banner door, so no HOLD can arise; the
  parked amendment's status is his (his selections of 03:40 and 04:09).
- "the four parked packages": of the four, P0 landed as `555d21e4` (#177), restraint as
  `187deac9` (#174) and doctrine-min as `50e5fd61` (#176), and item 1 was handed to the build
  hand by his 04:09 selection. The ceremony amendment (his 04:09 selection) and the stamp, the
  evidence landing, the thirteen-file cure and the handoff note (his 03:40 selection) are
  parked; their status is his.
- The `fix_plan.md` record it cites, "Buildout sequence and execution — selections recorded
  2026-09-14", resolves to `exchange/decision-enactment-2026-09-14/public-selections-preview.md`
  (D1 answer 1, D2 answers 2 and 29, D9 answer 28), landed with the records.
"""
append("CAMPAIGN_CONTRACT.md", R1)

# ── 2. exchange/STANDING_AUTHORITY.md — §AMENDMENT (66), the authority test, R2 (67), the 09-24 entries
edit("exchange/STANDING_AUTHORITY.md",
"""A hand may draft an amendment. Only a commit authored by him enacts it. Run the
verification command against the amending commit, not this one.""",
"""A hand may draft an amendment. Until 2026-09-24 only a commit authored by him enacted
one, and this file's first two enactments (2026-09-13 and 2026-09-24) are his commits, the
second executed by the accountable hand under his supervised exception, ruling 98, the
words adopted by him. From ruling 66 of 2026-09-24: his selection in session, recorded verbatim as a RULED entry
in that day's rulings file, plus the hand's commit carrying his words verbatim and the
session reference, enacts a standing amendment. The covenant (`1_Vision.md`), the Card and
the §22 blocks move only by his hand and the vault's pin ceremony. Run the verification
command against the amending commit, not this one; for an enactment by selection the
authority is the RULED entry it cites, not the committer.""")

edit("exchange/STANDING_AUTHORITY.md",
"""If that does not name the founder, this file is a proposal and nothing more.
""",
"""If that does not name the founder, this file is a proposal and nothing more.

*Amended 2026-09-24 (ruling 66): from that date a change enacted by selection is
authoritative when the RULED entry it cites exists in the rulings file of its date; the
command above then names the hand, and the file is not thereby a proposal. The last
founder-authored change is the 2026-09-24 enactment (executed by the accountable hand under
his supervised exception, ruling 98, the words adopted by him); every later change cites
its ruling.*
""")

STANDING_ADDENDUM, S_SHA = approved("standing-addendum.md")
# Ruling 67's one substitution, the only change to an approved word (disclosed in the lead-in).
STRUCK = ("Delegated or unattended landings retain the approving independent `libration-door` "
          "identity that the maker cannot wear.")
IN_ITS_PLACE = ("Delegated or unattended landings declare their basis and carry the review of a "
                "checker that built none of it (ruling 13 of 2026-09-12; ruling 67 of 2026-09-24).")
if STANDING_ADDENDUM.count(STRUCK) != 1: die("the sentence ruling 67 strikes is not found exactly once in the approved standing addendum")
STANDING_ADDENDUM = STANDING_ADDENDUM.replace(STRUCK, IN_ITS_PLACE)

R2_AND_RULINGS = f"""
---

## THE RULINGS OF 2026-09-24 — THE BUILD-PHASE AMENDMENTS (enacted by the founder's commit, by the hand under ruling 98, his words adopted)

*Enacted 2026-09-24 by the founder's own commit (ruling 66 of 2026-09-24), executed by the
accountable hand under his supervised exception, ruling 98, the words adopted by him: R2,
the standing addendum answer 30 of 2026-09-14 approved for enactment
(`exchange/buildout-sequence-preparation-2026-09-14/standing-addendum.md`, sha256
`{S_SHA[:8]}…`), verbatim from its heading except one sentence, which ruling 67 struck and
replaced with ruling 13's rule; the approved text read
"{STRUCK[:-1]}".
His READ WITH note and this file's entries for the rulings of 2026-09-24 follow it.*

{STANDING_ADDENDUM}
**READ WITH — the founder's note of 2026-09-24; it changes no approved word.** Later rulings,
recorded in `exchange/RULINGS_2026-09-24.md`, bear on the addendum above as follows:
- "only a commit genuinely authored by the founder enacts an amendment to this file" is
  amended by ruling 66's second step: after this commit, his selection in session, plus the
  hand's commit carrying his words verbatim and the session reference, enacts a standing
  amendment (§AMENDMENT above, as this commit amends it); the covenant, the Card and the five
  §22 blocks stay his own hand.
- "at least two independent approving checkers" is narrowed for the build phase by ruling 89
  to one review by an agent that built none of it, in which only a behaviour or security
  finding blocks. The founder-reserved checker-change exception is narrowed by ruling 64: an
  instrument change lands by the hand with one more door charged only with the bypass
  question, its register entry, a revert path and his digest, while the five §22 blocks, the
  Card, `1_Vision.md`, the contract's manifest, `evals/check_pins.py`, branch protection and
  every sealed file stay his (entries 64 and 89 below).
- "doctrine's §4.8b HOLD is not lifted" is moot: doctrine-min landed as `50e5fd61` (#176),
  and ruling 89's process has no banner door, so no HOLD can arise; the parked amendment's
  status is his (his selections of 03:40 and 04:09).
- "rule 33 cannot supply a missing answer to a consequential question reserved to the founder"
  stands whole: SR-7 (ruling 88) presumes only a finding that collides with a ruling, after 72
  hours of silence and only where a revert restores the prior state, nothing reaches a person,
  no anchor moves and no never-line item is touched; it supplies no answer to a question
  reserved to him.
- "all four parked packages remain excluded": of the four, P0 landed as `555d21e4` (#177),
  restraint as `187deac9` (#174) and doctrine-min as `50e5fd61` (#176), and item 1 was handed
  to the build hand by his 04:09 selection. The ceremony amendment (his 04:09 selection) and
  the stamp, the evidence landing, the thirteen-file cure and the handoff note (his 03:40
  selection) are parked; their status is his.
- The `fix_plan.md` record it cites, "Buildout sequence and execution — selections recorded
  2026-09-14", resolves to `exchange/decision-enactment-2026-09-14/public-selections-preview.md`
  (D2 answers 2 and 29), landed with the records.

## THE 2026-09-24 ENTRIES AGAINST THIS FILE

Given in session on 2026-09-24 and recorded verbatim, question, options and selection, in
`exchange/RULINGS_2026-09-24.md` (rulings 63–98; each RULED, except 91 and 98, which he gave
in his own words). The entries below say what each changes in THIS file and nothing else; the
record is there.

**63 · THE SCANNER'S MACHINE EXCEPTION — RULED 2026-09-24; narrows 20.** The repository's
unmodified person-data scanner, run by machine as part of the oracle, may read every
tracked path, the never-open set included, and reports file names and violation classes
only. No hand reads, prints or relays what it scanned; the hand still never opens the
never-open set. Changing the scanner is a checker change.

**64 · INSTRUMENT CHANGES LAND BY THE HAND — RULED 2026-09-24; narrows 27's EXCEPT.** A
change to a checker, gate, guard, workflow or `tools/` instrument lands by the hand when a
door of a different vantage, charged only with "enumerate every check before and after;
does any weaken or gain a bypass?", answers NO in writing; the change is entered in the
append-only `exchange/CHECKER_CHANGES.md` (what changed, why, the doors, the revert
command); a revert path exists; and he is told in the digest. The five §22 blocks, the
Card, `1_Vision.md`, `CAMPAIGN_CONTRACT.md`'s manifest, `evals/check_pins.py`, branch
protection and every sealed file stay his — read with 95 below, which narrows the pin constants
`VISION_SHA256` and `CONTRACT_SHA256` to the hand's mechanical re-seat when his selection enacts
a text he ratified by digest.

**66 · ENACTMENT — RULED 2026-09-24; amends §AMENDMENT above.**

**68 · THE VAULT'S ONE WIDTH — RULED 2026-09-24; narrows 20.** The session he personally
drives may read the whole vault, read-only, and writes nothing in it. A delegated agent
receives no vault path in any brief. Hold-close never enters this repository or a report
except cited by path and section. 20's clause reads "opens the never-open set".

**87 · THE PERSON-DATA REPORT RULE — RULED 2026-09-24; standing.** A document about a
person-data violation names the class and the cure, never the value.

**88 · SEVEN STANDING RULES — RULED 2026-09-24.** SR-2(ii) the scanner's subject is the
tracked tree of the commit under test, never the filesystem (a checker change). SR-2(iii)
raw rehearsal records stay on pushed evidence branches, pinned by digest from the landed
report, never on `main`; no per-record exemption is asked. SR-3 migration numbers are
allocated at landing time by the landing hand; never a founder act. SR-6 rulings 18 of
2026-09-12 and 56 of 2026-09-23 are standing. SR-7 extends 33: on a collision with a ruling
the hand files the fork and takes the conservative reading; after 72 hours from the digest
naming it, and only where a revert restores the prior state, nothing reaches a person, no
anchor moves and no never-line item is touched, it proceeds under its first recommendation
as a PRESUMED RULING and says so; the never-line is never crossed by silence. SR-10 a
one-page digest daily at 09:00 IST; the weekly batch in Monday's digest; a phase-gate
digest; a page only for a P0 or a never-line collision. SR-11 the three stages of "done" as
the brief states them.

**89 · THE LIGHTER PROCESS — RULED 2026-09-24; narrows 27, 61 of 2026-09-23, and 64 for the
build phase.** A product or records landing needs green CI (the oracle and the deterministic
checker, three trailers), one review by an agent that built none of it in which only a
behaviour or security finding blocks, a declared basis, a short commit body and a one-line
log entry; the CI door is advisory; the build hand merges on green. An instrument change
needs the same and one more door charged only with the bypass question, its register entry,
a revert path and his digest. Maker ≠ checker by agent is unchanged; the sealed set, branch
protection, the freeze and the stamp stay his (20).

**94 · THE ADDENDA'S SHAPE — RULED 2026-09-24.** The two addenda answer 30 bound by digest
are enacted verbatim, with 67's one substitution and dated READ WITH notes that change no
approved word.

**95 · SR-12 — RULED 2026-09-24; extends 66's second step, narrows 64.** A text he ratified by
digest in session is enacted by the hand's commit carrying the bytes verbatim, the session
reference and a dated READ WITH note, reviewed by one independent door, the pin constants
the enactment moves (`VISION_SHA256`, `CONTRACT_SHA256`, `VISION_SHA_PREFIX`, the seven
Vision pin sites) re-seated by the same script his own commit (by the hand under ruling 98,
his words adopted) uses. Not covered: `1_Vision.md`, the Card, the five §22 blocks and their
seal, `FLOORS_SHA256` and any narrowing of a floor.

**96 · FLOORS LAW 4 FOR PHASE 1 — RULED 2026-09-24.** His amendment under floors law 7,
enacted by his own hand (act 11; by the hand under ruling 98, his words adopted): the timed
and load floors run on the pinned small box for Phase 1 and again on production-shaped
staging at Phase 2's exit; no floor number changes.

**97 · THE SES SANDBOX GRANT — RULED 2026-09-24; a bounded grant under 20.** One fictional
send per rehearsal to his own verified recipient, SES in its sandbox, the key in his `.env`
read by the application process only, each row disclosed in the export as a real wire; on
his word "the SES domain is verified" (85).

**98 · THE SUPERVISED ONE-TIME EXCEPTION — RULED 2026-09-24, in session by remote control;
amends 20 and 66 for one sitting only.** The hand runs the enacting package's steps in his
checkout under his live watch, the commit authored under his identity with the words adopted
by him in the session; not a new default; the merge and the vault acts on his word.

**Also RULED that day, recorded there and not repeated here:** 65 (one accountable hand per
repository at a time), 69–86, 90, 92 and 93 — readings of the floors, the plan, the clocks,
the words, the offices and the §22 seal, not of this file — and 91, the mind at the top and
the hands below, which he gave in his own words.
"""
append("exchange/STANDING_AUTHORITY.md", R2_AND_RULINGS)

# ── 3. ARCHITECTURE.md — the 6.0 s seed (72) and lock 1's words (77) ─────────────────────
# One anchor (main's bytes) for the seed and the sentence's two promise clauses, reconciled with
# D-135: a 6.0 s first-progress abort cannot land a card inside 5 s; the per-card landing
# deadline (`card_landing_seconds` = 4.5 s, derived from AC-5's 5.0 s floor) does.
edit("ARCHITECTURE.md",
"""breaker (cures the ≤5s promise; first-failure bound per X-12 — the foreign
lineage showed the FIRST hung call could ride the 30s backstop while the
breaker was still closed):** every U-step call carries a **first-progress
budget (Registry seed: 4s)** — no first token/streaming progress within it
⇒ the call aborts, the card lands raw in `triage_review` inside the ≤5s
promise, and the failure feeds the breaker; a provider health state""",
"""breaker (the per-card landing deadline below cures the ≤5s promise; first-failure bound per X-12 — the foreign
lineage showed the FIRST hung call could ride the 30s backstop while the
breaker was still closed):** every U-step call carries a **first-progress
budget (Registry seed: 6.0 s — founder-ratified 2026-08-26, D-135; this line read 4 s until the founder's hand corrected it 2026-09-24, ruling 72; by the hand under ruling 98, his words adopted)** — no first token/streaming progress within it
⇒ the call aborts and the failure feeds the breaker; the first-progress budget bounds a single call's wait, while the per-card landing deadline (`card_landing_seconds` = 4.5 s, D-135) is what lands the card raw in `triage_review` inside the ≤5s
promise *(reconciled 2026-09-24 with D-135, ruling 72)*; a provider health state""")

edit("ARCHITECTURE.md",
"""1. *Type lock:* `dispatch()` accepts only an `ApprovalToken` constructible
   solely from a persisted approval row — unreachable states over discipline.""",
"""1. *Authorization lock:* the dispatch-plane entrypoints `claim_for_send` and
   `proceed_to_wire` (`packages/spine/notify/dispatch.py`) pin and re-verify
   §5.7's authorization epoch before any send, and an `ApprovalToken` is
   constructible solely by `load_token` from a persisted approval row —
   unreachable states over discipline. *(Amended by the founder's hand
   2026-09-24, ruling 77, to name the symbols the tree carries; by the hand
   under ruling 98, his words adopted; the AS BUILT note below keeps the
   words this replaced.)*""")

edit("ARCHITECTURE.md",
"""   > (`dispatch.py:14-19`). Reconciling this sentence's words with the symbols
   > the tree carries is the founder's; the ratified words are untouched.""",
"""   > (`dispatch.py:14-19`). Reconciling this sentence's words with the symbols
   > the tree carries is the founder's; the ratified words are untouched.
   > **Reconciled 2026-09-24 by the founder's hand (ruling 77; by the hand
   > under ruling 98, his words adopted):** lock 1 now names the epoch fence
   > at `claim_for_send`/`proceed_to_wire` and `load_token` as the token's
   > only producer. The words it replaced were: "*Type lock:* `dispatch()`
   > accepts only an `ApprovalToken` constructible solely from a persisted
   > approval row — unreachable states over discipline." Locks 2 and 3 are
   > unchanged.""")

# ── 4. 3_Engineering.md — the five files (87; FORK_SECTION22_2026-09-05) — SEALED, his re-seal
edit("3_Engineering.md",
"That materializes the four files below, byte-for-byte.",
"That materializes the five files below, byte-for-byte.")

# ── 5. 1_Vision.md — the co-keeper's seat (answer 36; 87) — the covenant, his hand only ──
edit("1_Vision.md",
"""If a change cannot be shown to sharpen the covenant, that is the proof that it must not be made. While this covenant has one keeper, one hand may amend it; from the first day it has more than one, amendment again requires more than one hand — and this sentence may never be softened by one hand alone.
""",
"""If a change cannot be shown to sharpen the covenant, that is the proof that it must not be made. While this covenant has one keeper, one hand may amend it; from the first day it has more than one, amendment again requires more than one hand — and this sentence may never be softened by one hand alone.

And the keeper shall not stand alone for long. We name a second seat now, before anyone fills it: the Libration Covenant Co-keeper, whose duty is independent stewardship of this covenant and concurrence in its amendment. From the earlier of two days — the day another keeper accepts that seat, or the day Libration is first authorized to hold a real campus's reports or a real member's data, shadow use included — amending these words requires more than one human hand, permanently; a later vacancy in either seat never restores the power of one hand alone. No person is appointed by this sentence. The outside reader who examines our governance before the first fictional gate is a different office from this one, and remains required.
""")

edit("1_Vision.md",
"Declarations: `1_Truth/decisions/2026-07-30-vision-amendment-3.md`.*",
"""Declarations: `1_Truth/decisions/2026-07-30-vision-amendment-3.md`.*

*Amended 24 September 2026 — the fourth amendment: the co-keeper's seat named before it is filled, and the day plural hands become permanent fixed to the earlier of a second keeper's acceptance or the first authorization of real reports or real data. A restraint added, nothing loosened. Chosen by the founder in session (answer 36 of 14 September 2026; ruling 87 of 24 September 2026) and enacted by his own hand, executed by the accountable hand under his supervised one-time exception (ruling 98 of 24 September 2026), the words adopted by him; declarations (placed by his hand after this lands): `1_Truth/decisions/2026-09-24-vision-amendment-4.md`.*
""")

# ── 6. exchange/MERGED_FLOORS_PROPOSAL.md — law 4 for Phase 1 (ruling 96), by his amendment under law 7
# APPENDED: law 4's words are never rewritten; they read with this amendment. Refused unless law 4
# and AC-12's "the pinned small box", both of which the amendment reads with, each stand exactly once.
FLOORS = "exchange/MERGED_FLOORS_PROPOSAL.md"
LAW4 = """4. Timed/load tests: separate load generator, production-shaped staging,
   warm-up, preloaded data at scale, three runs with the worst complete run
   graded (founder-lane law 4; sealed §4 environment pinning)."""
floors_text = (ROOT / FLOORS).read_text(encoding="utf-8") if (ROOT / FLOORS).is_file() else ""
for words in (LAW4, "the pinned small box"):
    if floors_text.count(words) != 1: die(f"{FLOORS}: expected exactly once and found {floors_text.count(words)}×:\n{words[:120]!r}")
append(FLOORS, """
## Amendment — 2026-09-24 (floors law 7; ruling 96)

*Recorded by the founder under law 7 above and enacted by his own hand in
his commit of 2026-09-24 (ruling 96, `exchange/RULINGS_2026-09-24.md`),
executed by the accountable hand under his supervised exception, ruling 98,
the words adopted by him. Law 4's words above stand unedited; from this
date law 4 reads with this amendment and with the words AC-12's merged
floor already carries: "the pinned small box".*

**Law 4, for Phase 1.** For Phase 1, the timed and load floors — AC-5,
AC-12's throughput and freshness legs, and AC-15's restore leg — run on
the pinned small box: one container on the build machine with pinned CPU
and memory, the pins recorded in every run's record. The separate load
generator, warm-up, preloaded data at scale and three runs with the worst
complete run graded are kept as law 4 says.

**Again on staging, before any real use.** The same floors are run again
on production-shaped staging at Phase 2's exit, before any real use.

**No floor number changes.** Every number in the merged floor table
stands as ratified (D-058); this amendment changes where Phase 1 measures
the timed and load floors, not the numbers they must meet.

**Why.** Law 4 put these runs on production-shaped staging, which is
Gate A's cloud; ruling 85 keeps AWS/ECS in Phase 2 and ruling 81 puts
Phase 1's sixteen floors first, so as ruled, Phase 1's gate could not be
met inside Phase 1.
""")

run()
print("\nDrafts applied. Now: git diff — read every hunk and edit it in your own words; then run reseat_pins.py.")
