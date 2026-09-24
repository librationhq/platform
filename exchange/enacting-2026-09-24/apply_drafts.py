#!/usr/bin/env python3
"""Apply the hand's DRAFTS of the founder's 2026-09-24 enactment to a clean checkout.

The founder runs this himself, on his own fresh branch, reads `git diff`, and edits every
line in his own words before committing. It refuses to run on a tree dirty beyond act 10's
three files (apply_section22.py, step 0) and step 1's two record files, refuses if any
anchor is missing (so a moved line is never silently skipped), and touches exactly the five
files named below. It is a draft applier, not an authority: nothing here enacts anything.

Rulings it drafts for (exchange/RULINGS_2026-09-24.md): 66, 67 (R1/R2 with the substitution),
72 (the 6.0 s seed), 77 (lock 1's words), 87 (the five files; the co-keeper's seat).
"""
from __future__ import annotations
import pathlib, subprocess, sys

ROOT = pathlib.Path.cwd()
def die(msg): print("REFUSED:", msg); sys.exit(2)

st = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True)
if st.returncode != 0: die("not inside a git repository (git status failed)")
# Step 0 (apply_section22.py, act 10) and step 1 (the two record files) run before this and
# change exactly these paths; any other difference means the tree is not a fresh origin/main.
MAY_DIFFER = {"3_Engineering.md", "evals/check_pins.py", ".github/workflows/ai-code-gates.yml",
              "exchange/RULINGS_2026-09-24.md", "exchange/SEATED_SENTENCES_2026-09-24.md"}
if {ln[3:] for ln in st.stdout.splitlines()} - MAY_DIFFER:
    die("the tree differs from origin/main beyond act 10's three files and step 1's two record files; start from a fresh branch of origin/main")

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

# ── 1. CAMPAIGN_CONTRACT.md — R1, the buildout addendum (answer 30; rulings 66) ───────────
R1 = """
## Amendment 2 — the software buildout sequence (2026-09-24)

**Authority:** answer 30 of 2026-09-14 (the exact addendum, approved for enactment) and
ruling 66 of 2026-09-24 (`exchange/RULINGS_2026-09-24.md`), enacted by the founder's own
commit. The charter in §C stands verbatim; where this amendment and the clauses above
differ, this amendment governs; every other clause of this contract stands unchanged.

> **Software buildout sequence amendment.** The functional software capabilities committed in GROUNDWORK §6, Phases 1–5, may be implemented, integrated and qualified before the comprehensive adversarial examination, using fictional data and specifically authorized development or vendor-sandbox services. This is an exception to the previous requirement that next-phase software build wait for the preceding phase's acceptance. It is not an exception to any real-data, real-person, provider, infrastructure, spend, signing or deployment crossing.
>
> The pre-examination completion claim is "the agreed functional buildout is complete and ready for the separate comprehensive adversarial examination." It requires a finite capability-to-acceptance map, the applicable ratified floors, current evidence for each claimed integration, the full oracle, independent review and complete operational journeys within the declared scope. A simulator or unqualified adapter is identified as such and cannot earn a vendor-integration claim. No essential in-scope defect is deferred to that examination.
>
> Actual campus shadow, limited live use and expansion acceptance remain separate, sovereign gates, earned in their committed order. Shadow retains zero sends and joint founder/campus acceptance. Counterpart-specific duration, samples, operating coverage and failure conditions are ratified when a counterpart exists. Perception and the reserved horizon retain their existing conditions. Full program completion still requires every committed phase to be accepted; software completion and the comprehensive examination do not substitute for field evidence.
>
> Review after completed slices and before phase gates continues. The amendment grants no authority over sealed amendments, safeguard/checker changes reserved by the current ruling, actual refusals, consequential policy conflicts, activation, real-person/data crossings, freeze/stamp, repository settings or the four parked packages. The actual acceptance floors and their lowering protections remain in force except for separately identified founder amendments.

*The one change from the approved text: its title read "candidate for ratification"; it is
enacted. `CONTRACT_SHA256` is re-seated in this same act (`reseat_pins.py`) and the post-act
digests are appended to D-078.*
"""
append("CAMPAIGN_CONTRACT.md", R1)

# ── 2. exchange/STANDING_AUTHORITY.md — §AMENDMENT (66), the authority test, R2 (67), the 09-24 entries
edit("exchange/STANDING_AUTHORITY.md",
"""A hand may draft an amendment. Only a commit authored by him enacts it. Run the
verification command against the amending commit, not this one.""",
"""A hand may draft an amendment. Until 2026-09-24 only a commit authored by him enacted
one, and this file's first two enactments (2026-09-13 and 2026-09-24) are his commits.
From ruling 66 of 2026-09-24: his selection in session, recorded verbatim as a RULED entry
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
founder-authored change is the 2026-09-24 enactment; every later change cites its ruling.*
""")

R2_AND_RULINGS = """
---

## THE RULINGS OF 2026-09-24 — THE BUILD-PHASE AMENDMENTS (enacted by the founder's commit)

Given in session on 2026-09-24 and recorded verbatim, question, options and selection, in
`exchange/RULINGS_2026-09-24.md` (rulings 63–90, each RULED). The entries below say what
each changes in THIS file and nothing else; the record is there.

**R2 — Standing execution and checker scope (answer 30 of 2026-09-14; enacted with ruling
67's substitution, disclosed here).** *The accepted functional buildout carries sustained
ordinary feature/cure implementation and technical milestone progression, subject to its
recorded boundaries. Ordinary product regression tests that preserve existing acceptance
rules, thresholds, required-check selection and safeguards may accompany an independently
reviewed feature or cure under the ordinary merge authority. The reserved checker-change
exception covers gate/reviewer machinery, acceptance rules or thresholds, required-check
selection, and anything that weakens or replaces a safeguard. Every sealed-file change
remains reserved regardless of this classification. Ordinary merges still require the full
oracle, declared retrievable basis, at least two independent approving checkers and no
actual refusal. Delegated or unattended landings declare their basis and carry the review
of a checker that built none of it (ruling 13 of 2026-09-12). The four parked packages and
all other expressly reserved acts remain excluded.* — The sentence "Delegated or unattended
landings retain the required independent `libration-door` approval identity" of the
approved text is struck by ruling 67 and replaced by the sentence in its place; the
checker-change exception and the two-checker floor in this text are narrowed by 64 and 89
below for the build phase.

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
protection and every sealed file stay his.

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

**Also RULED that day, recorded there and not repeated here:** 65 (one accountable hand per
repository at a time), 69–86 and 90 — readings of the floors, the plan, the clocks, the
words and the offices, not of this file.
"""
append("exchange/STANDING_AUTHORITY.md", R2_AND_RULINGS)

# ── 3. ARCHITECTURE.md — the 6.0 s seed (72) and lock 1's words (77) ─────────────────────
edit("ARCHITECTURE.md",
"budget (Registry seed: 4s)** — no first token/streaming progress within it",
"budget (Registry seed: 6.0 s — founder-ratified 2026-08-26, D-135; this line read 4 s until the founder's hand corrected it 2026-09-24, ruling 72)** — no first token/streaming progress within it")

edit("ARCHITECTURE.md",
"""1. *Type lock:* `dispatch()` accepts only an `ApprovalToken` constructible
   solely from a persisted approval row — unreachable states over discipline.""",
"""1. *Authorization lock:* the dispatch-plane entrypoints `claim_for_send` and
   `proceed_to_wire` (`packages/spine/notify/dispatch.py`) pin and re-verify
   §5.7's authorization epoch before any send, and an `ApprovalToken` is
   constructible solely by `load_token` from a persisted approval row —
   unreachable states over discipline. *(Amended by the founder's hand
   2026-09-24, ruling 77, to name the symbols the tree carries; the AS BUILT
   note below keeps the words this replaced.)*""")

edit("ARCHITECTURE.md",
"""   > (`dispatch.py:14-19`). Reconciling this sentence's words with the symbols
   > the tree carries is the founder's; the ratified words are untouched.""",
"""   > (`dispatch.py:14-19`). Reconciling this sentence's words with the symbols
   > the tree carries is the founder's; the ratified words are untouched.
   > **Reconciled 2026-09-24 by the founder's hand (ruling 77):** lock 1 now
   > names the epoch fence at `claim_for_send`/`proceed_to_wire` and
   > `load_token` as the token's only producer. The words it replaced were:
   > "`dispatch()` accepts only an `ApprovalToken` constructible solely from a
   > persisted approval row — unreachable states over discipline." Locks 2 and
   > 3 are unchanged.""")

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

*Amended 24 September 2026 — the fourth amendment: the co-keeper's seat named before it is filled, and the day plural hands become permanent fixed to the earlier of a second keeper's acceptance or the first authorization of real reports or real data. A restraint added, nothing loosened. Chosen by the founder in session (answer 36 of 14 September 2026; ruling 87 of 24 September 2026) and enacted by his own hand; declarations: `1_Truth/decisions/2026-09-24-vision-amendment-4.md`.*
""")

run()
print("\nDrafts applied. Now: git diff — read every hunk and edit it in your own words; then run reseat_pins.py.")
