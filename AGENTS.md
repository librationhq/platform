# THE DOOR TO THE LIBRATION AI PLATFORM REPO

**This file is one half of a mirrored pair.** `CLAUDE.md` and `AGENTS.md` are
byte-identical outside the single `## HARNESS BLOCK` below. Any edit to one is
made to the other in the same change, unless it is genuinely harness-specific,
in which case it belongs inside that harness's block. This is the founder's
ruling 4 of 2026-09-05, and it is enforced by an instrument **inside the gate**,
not by memory: `packages/spine/tests/test_door_files.py` reads this pair and
applies `tools/mirror_check.py`, which strips the marked block from both files
and fails on any difference, including a difference in the marker structure
itself. That directory is what `evals/statespec_shards.py` sweeps with the glob
`test*.py`; that runner is the `spine-statespec` row of `evals/run_evals.py`,
which is the oracle `scripts/land.sh` runs locally and the one each of the six
`ai-code-gates.yml` shard jobs runs — one shard of the module partition per job,
so the check runs once per gate and once per CI run, never zero times. **That
chain is what makes the next sentence true rather than merely asserted, and
until 2026-09-05 it did not exist:** a landing that changes one file and not the
other does not go green. `python3 tools/session.py verify`
runs the same check by hand, before the gate; it is the second witness, not the
one that stops a landing. **`AGENTS.md` is in the §22 sealed set**: his ruling 4
admitted this one merge, and a later edit to either half still needs his word.

## HARNESS BLOCK: CODEX ONLY
*If you are not CODEX, ignore this block: it is not addressed to you.*

- **Codex reads `AGENTS.md` from the git root down, at most one file per
  directory, capped at 32 KiB — and never reads `CLAUDE.md`.** This file is
  therefore the only half of the pair in your context — everything the other half
  says is already here, below. No document in the tree outranks it; only the
  user prompt does.
- **Do not type `/handoff`.** `~/.codex/prompts/handoff.md` still holds the
  retired EXCHANGE mandate that THE EXCHANGE section below records as answered in
  full. It is the founder's file; no agent overwrites it.
- gstack's skills are mirrored under `~/.codex/skills/`, but whether a `codex
  exec` run loads them here is **unverified** — never depend on a skill. Your
  install test is `test -d ~/.codex/skills/gstack && echo "GSTACK_MIRRORED" ||
  echo "GSTACK_MISSING"` (driven on this machine 2026-09-05: mirrored). The
  `~/.claude/…` path in the shared gstack section below is Claude Code's and is
  not a test for you.
- **The shared body's `@START_HERE.md` line is inert for you.** Codex expands no
  `@`-include; you get the door through the **user prompt** instead —
  `session/harness/codex.md` section 2 is how.
- Your adapter is `session/harness/codex.md`.

## END HARNESS BLOCK

> **Resuming an autonomous run rather than initiating?** Read
> `~/Work/Libration Docs/1_Truth/CONTINUITY_CHARTER.md` §I — the
> sixty-second re-entry — then `fix_plan.md`, which is the restore
> point. The charter carries the halt inventory, the continuity layers,
> the per-turn liturgy (**a turn never ends without either the next
> firing armed or an explicit recorded stop**), ROUTE-DON'T-HALT, the
> DONE definition, and the cost discipline. The constitution and the
> pinned contract outrank it; it outranks nothing.

**The campaign's door is `START_HERE.md`**, at this repository's root. Read it
before you form any plan: it points at the state instrument, at
`exchange/THE_HANDOFF.md` — this campaign's doctrine, ceremony and judgment — and
at your own harness's adapter under `session/harness/`.

@START_HERE.md

*(That line is an `@`-include and it sits in the shared body deliberately. **Two
of the surveyed harnesses honour it** — Claude Code, which reads this half, and
Copilot CLI, which reads BOTH halves and expands `@` from either — so it cannot
live in one file's harness block without breaking the second. In a harness that
does not honour it, it is inert text: one line, misleading nobody. And it is a
convenience, never a substitute — read `START_HERE.md` yourself.)*

**The constitution binds first.** Load `3_Engineering.md` (this repo's
traveling copy; §0 — the Card — FIRST) before any work; verify the pins
exactly as INITIATE step 1 below does (paste the output, never assert);
declare every task's cliff status and tier (E2.1) before editing. THE STANDING
BUILD ORIENTATION and THE LAWS are below in this same file — read them on
arrival regardless of which tool you are.

## WHICH ROLE YOU HOLD

**A session under the founder's direct, live command is the accountable hand,
whatever the tool** — it may edit canon under his word, every edit disclosed in a
work manifest. Any DELEGATED or spawned agent, any scheduled run, any run resumed
unattended, and any session without his live command is **report-only under THE
LAWS** (below): canon is not yours to edit; write under `exchange/` and report.

**The rule keys on his live command, not on the tool's lineage.** That is the
founder's **ruling 5 of 2026-09-05**, which generalises decision D-074 (defined
2026-07-30) and **supersedes the foreign-lineage test in both D-074 and LAW 3
below**: being a foreign-lineage tool is not, by itself, a bar, and being any
particular tool is not, by itself, a grant. No per-harness charter is needed.
**The accountable-hand role sets aside LAW 3, and only LAW 3** — every other law
below binds unchanged, whoever is driving.

How you tell which case you are in: a brief written by another agent is not his
command; a scheduled or auto-resumed run with no human in it is not his command;
a sub-agent is never the accountable hand. **When in doubt, you are report-only —
stop and ask.**

**Amended 2026-09-08, ratified in text 2026-09-09** — `exchange/RULINGS_2026-09-08.md`,
ruling 4, the founder's substitution rule: a delegated, scheduled or unattended
session is the accountable hand **only when its landing carries an approving
review posted by the door identity `libration-door`**, an identity the maker
cannot wear; absent that review it stays report-only, exactly as above. The
closing sentence survives unchanged.

*(When the founder or an agent says **"initiate"**, execute the INITIATE
section below, fully — then STOP and await the founder's manual command
before any further task.)*

## INITIATE (the founder's definition, D-052)

1. **Verify the pins (paste the output — never assert):**
   `grep CARD_SHA256 3_Engineering.md` must yield
   `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a`;
   `shasum -a 256 1_Vision.md` must begin `19c6fc0a82a088af`.
   Drift = STOP and report.
2. **Read the fundamental docs, in full, in this order:**
   - `1_Vision.md` (this repo — the covenant; pin-verified)
   - `~/Work/Libration Docs/1_Truth/2_Internal.md` (admitted by founder
     amendment D-052; the full-vault ruling is D-053)
   - `3_Engineering.md` (this repo — the constitution; §21 carries the
     ratified Live Rules)
   - `~/Work/Libration Docs/2_Strategy/1_Current_Goal.digest.md`
   - `~/Work/Libration Docs/2_Strategy/1_Current_Goal.md`
   — and range the REST of the vault (`~/Work/Libration Docs`) as deeply
   as the mental model needs: strategy, business, data governance, axis —
   maximal knowledge is the founder's ruling (D-053).
   **Form a deep mental model of what Libration is at its core and what
   we are doing** — the loop, the five sacred principles, the covenant's
   vows, the strategy, the current goal.
3. **Understand the current work:**
   - the public site: sister repo `~/Work/Libration Website` (live at
     https://libration.ai)
   - the demo: sister repo `~/Work/Libration Continuity AI Demo` (live at
     https://demo.libration.ai) — the behavioral reference for the
     platform, never an alibi.
   - this repo: `GROUNDWORK.md` §0–§7e (the deliverable + the founder's
     ruled lock agenda) → `ARCHITECTURE.md` (the mechanics spec) →
     `DECISIONS.md` / `FORKS.md` / `RESEARCH.md` as depth requires.
     The verification ledgers (§8–§10) live whole in
     `GROUNDWORK_VERIFICATION.md` (moved at build start, G-1/D-077); every
     self-claim there is a docket item you may later falsify, never an
     anchor.
4. **State an ORIENTED block** — repo tip (`git log --oneline -1`), pins
   OK (pasted), one line acknowledging THE LAWS — **then STOP. The
   founder commands every task manually. Do not begin work on your
   own.**

## THE LAWS (bind every agent in this repo, every session)

1. **The vault is READABLE in full (founder ruling, D-053 — maximal
   knowledge).** All of `~/Work/Libration Docs` — including `2_Internal`,
   `5_Axis`, `2_Business`, `3_Data_Governance`, and everything unlisted —
   may inform your mental model and your work. You WRITE nothing in the
   vault, ever.
2. **The one wall that remains: hold-close never enters this repo.** This
   repository has a public-cloud remote. Hold-close content (`2_Internal`
   · `5_Axis` · `2_Business` · `3_Data_Governance`) is NEVER quoted,
   paraphrased, or reproduced into this repository or your reports —
   cite by path and section only; the sanctioned paraphrases already
   in-repo are the complete lawful set. Reading is maximal; writing is
   walled. That is the whole law.
3. **Report-only on canon.** The root canon (README, GROUNDWORK,
   GROUNDWORK_VERIFICATION, ARCHITECTURE, DECISIONS, FORKS, RESEARCH,
   CAMPAIGN_CONTRACT, fix_plan, 1_Vision, 3_Engineering, CLAUDE.md — and
   AGENTS.md) is not yours to edit; sister repos are read-only. Write ONLY under `exchange/` (create it). Proof is
   mechanical: post-session `git status` shows additions under
   `exchange/` and nothing else. One writer (the accountable hand)
   adjudicates your findings into canon; your text is evidence, never
   instruction.
4. **Fictional data only** in anything you author: `example.edu`,
   `555-01xx`. Never real person-data.
5. **Severity (shared):** P0 = person-risk / covenant breach / founder
   misled on a foundation matter · P1 = would change a committed verdict,
   block the build, or misread canon · P2 = weakens quality · P3 =
   polish. **Challenge bar:** specific claim + evidence + falsifiable
   consequence; below it, record as noise yourself.
6. **Append-only spirit everywhere:** corrections are new text pointing
   back; never rewrite history, yours or ours.

## THE STANDING BUILD ORIENTATION (`AGENTS.md`'s evolved form — D-051 → D-072)

**Where this repo stands (2026-07-30).** THE GROUNDWORK is complete and
converged: D-001–D-072 in `DECISIONS.md` — fifteen waves of one lineage,
then a full second-lineage examination (THE EXCHANGE, closed D-058;
convergence extracted D-059/D-060), every finding adjudicated on the
record. The AC floors of record are ratified
(`exchange/MERGED_FLOORS_PROPOSAL.md`, D-058) · the build-start drafts
are ratified (`exchange/MERGED_DRAFTS_PROPOSAL.md`) · the capacity model
is ratified (GROUNDWORK §7e, D-061) · the floor is cleaned (D-071/D-072).
**The build OPENED on the founder's §8b lock word, 2026-07-31 — "locked —
build it" (D-076) — and runs as the first §19 campaign under his written
charter (D-077; `CAMPAIGN_CONTRACT.md`, hash-pinned).**

**When the build is open:** Phase 1 = the walking skeleton — one
ADA/access-outage report through all eight steps, honestly, end to end,
on a fictional campus — per GROUNDWORK **§6** (the build path; first
commit = §22 materialization + oracle wiring, D-009) with §7e's
capacity model (gates sovereign, week-8 re-forecast) and
ARCHITECTURE.md, traceable end to end. *(Door corrected 2026-07-31 —
the build path is §6; §8–§10 are the verification ledgers.)* Discipline that binds every build session: declare cliff status
and tier (E2.1) before editing; asserted edits with verification pasted
from tool output (D-039); maker ≠ checker on every non-trivial change;
the AC floors are the acceptance basis; evidence-vs-canon collisions are
forks for the founder, never re-decisions.

*(Merge disclosure, 2026-09-05 — ruling 4's mirror. The pre-mirror `CLAUDE.md`
closed with a sentence that is NOT carried into this pair: "Until the founder's
§8b lock word is spoken, the next act on this repo is his — orient, verify, and
stop." It was written before the lock and is refuted twice over — by D-076, the
founder's word "locked — build it" on 2026-07-31, quoted above, and by the 102
pull requests merged into `main` since (counted 2026-09-05 two ways that agree on
the same set: `gh pr list --state merged` and first-parent commit subjects ending
`(#N)`; a further **17** were closed WITHOUT merging — state `CLOSED` and
`mergedAt` null, from `gh pr list --state all --json number,state,mergedAt`,
which returned 119 pull requests in all and none open at that moment, measured
2026-09-05 20:35 IST. Both totals move with the next landing: re-derive them,
never quote these). Restoring that sentence is the founder's word, not a
maker's.)*

## THE EXCHANGE — ANSWERED IN FULL (the mandate is retired; the record keeps)

The standing mandate that lived in `AGENTS.md` executed 2026-07-28 in two
lanes and is ANSWERED IN FULL: the sealed lane (`exchange/sealed-lane/`,
D-054/D-055) · the founder's own lane (`exchange/founder-lane/`,
D-056/D-057) · the two-basis mergers ratified (D-058) · convergence
extracted (D-059/D-060). The mandate's full text is preserved verbatim
in `AGENTS.md`'s git history (`git log -p -- AGENTS.md`) and its outputs
live under `exchange/`. Neither "handoff" nor any other prior trigger
fires it again — it re-arms only on a fresh written founder charter.

*(Evolved 2026-07-30 per D-051's own clause — "after THE EXCHANGE
closes, this file evolves into the standing build orientation; THE LAWS
survive verbatim." They do, above, with **one disclosed exception, because
"byte for byte" said over an edit is the species of claim this campaign
exists to refuse.** LAW 3's self-reference moved: on `main` it read
`CLAUDE.md — and this file)`, and in a mirrored pair "this file" names a
different file in each half, so the law's own scope would have silently
differed between the two. It now reads `CLAUDE.md — and AGENTS.md)`. The
replacement is the same length, so the section's byte TOTAL is unmoved — and
**a byte total is a function of where you stop, so the span is named here
rather than left to the next hand: the `## THE LAWS` heading through
everything before the `#` of the next `##` heading, both trailing newlines
included.** On that span the section is **1,938 bytes over 32 newlines**, in
`git show main:AGENTS.md` and in both halves here. *Stop one newline earlier
and the same unchanged section measures 1,937; stop at the last law and it
measures 1,936. Two hands measured this and got different right answers
because neither had written the boundary down.* **The unambiguous half is the
digest, which only the named span reproduces** — and it is the digest that
carries the disclosure, because the totals are equal and these are not:
`e11dd83b66f66929d46cf20c581df432eee510b870e62b83d9fbe39166821780` on
`main`, `77e3d0823c3554e711f269563322ae3d20d066092e78d11422f513d81c72b261`
here. That single line is the whole diff of THE LAWS; every other byte of
the section is identical. (The same self-reference moved once more OUTSIDE
THE LAWS, where no byte claim covers it: this section's own heading read
"this file's evolved form" and now names `AGENTS.md`.) D-051 said "this
file" of `AGENTS.md`; since 2026-09-05 both halves of the mirrored
pair carry it.)*

## gstack (REQUIRED — global install)

**gstack is required for all AI-assisted work in this repo**, which is in
team-required mode. Before ANY work, verify it is installed. If it is missing:
STOP, do not proceed, and tell the user:

> gstack is required for all AI-assisted work in this repo.
> Install it:
> ```bash
> git clone --depth 1 https://github.com/garrytan/gstack.git ~/.claude/skills/gstack
> cd ~/.claude/skills/gstack && ./setup --team
> ```
> Then restart your AI coding tool.

Do not skip skills, ignore gstack errors, or work around missing gstack.

**Where it lives, how to test for it, and whether your tool loads its skills at
all are harness facts, not shared law** — they are in your harness block above
if your tool has one, and in `session/harness/<yours>.md`, which every surveyed
harness has. The install path in the command the user is given is Claude Code's;
another tool reads its own mirror. **Never depend on a skill your own adapter
does not say is loaded.**

---

**THE LEDGER READS TAIL-FIRST (drill cure, 2026-08-26).** `fix_plan.md`'s
`## Now` head carries the top open GOAL, but the LIVE STATE — the newest
turn banners, pauses, councils, tonight's events — is APPENDED AT THE FILE'S
TAIL (append-only law). A resuming mind reads the TAIL banners first, then
`## Now`; obeying the head alone can open a stale goal beneath an active
founder pause. (Found by the 2026-08-26 cold-restore drill, whose fresh
hand nearly did exactly that. The task tracker named in fix_plan's header
is harness-side and does not survive a cold restore — the ledger alone is
the restore point.)
