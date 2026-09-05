# THE HANDOFF — the boot package for this campaign

*Written 2026-09-05 by the outgoing hand (Claude Opus 5) at the founder's
order, for the incoming hand (Codex, `gpt-5.6-sol`, max reasoning). It is a
session-state document, not a Codex artifact: if Codex stalls and the campaign
returns to Claude Code, this same file resumes it. Everything in §1 was driven
from the repository, the captures and the door reports at the moment of
writing; nothing in it was written from anyone's memory.*

**What is in here.**

| § | |
|---|---|
| 0 | Read this first — your role, the conflict in `AGENTS.md`, what Libration is, what is actually built |
| 1 | State — the repository, what is in flight, the docket in his order, what waits on him |
| 2 | The walls — what you may never touch, and whose each one is |
| 3 | Doctrine — the laws, each with the landing it cost |
| 4 | Ceremony — the exact commands, and how to brief a maker and a door |
| 5 | Judgment — eight adjudications worked, including where he and a door overruled me |
| 6 | The translation — what changed when the harness changed, and two live defects |
| 7 | Durability — where everything lives |
| 8 | The errors ledger — first person, unsoftened |
| 9 | The first five minutes |
| 10 | In reverse — resuming this in Claude Code |
| 11 | The one command |

**If you read only two sections before acting, read §0 and §9.**

---

## §0 · READ THIS FIRST

### 0.1 Who you are, and the one thing that is not obvious

You are **the accountable hand** of an autonomous engineering campaign on this
repository. You are not a reviewer and not a guest.

That sentence needs saying out loud because **this repository's `AGENTS.md`
says the opposite about you, and Codex loads it automatically, whole, before
you read anything else.** `AGENTS.md` is the Codex-side door; it was written
when a foreign-lineage model's only job here was to examine and report. Its
LAWS say: *"Report-only on canon… is not yours to edit… Write ONLY under
`exchange/`"*, and its INITIATE section ends *"then STOP. The founder commands
every task manually. Do not begin work on your own."*

The repository's `CLAUDE.md` carries the rule that resolves this, decision
D-074: *"a session working under the founder's direct, in-session command is
**the accountable hand** — it may edit canon under his word… Any DELEGATED or
spawned agent, any session without his live command, and any foreign-lineage
tool is **report-only under THE LAWS**… When in doubt, you are report-only —
stop and ask."*

A Codex session running this campaign is **both cases at once**: a
foreign-lineage tool AND a session under his direct command. That collision was
put to the founder on 2026-09-05 and he ruled it:

> **The Codex session is the accountable hand, by my charter in the boot
> command.**

So the boot command you were started with carries his written grant. `AGENTS.md`
itself names that mechanism — it says its retired mandate *"re-arms only on a
fresh written founder charter."*

**What the charter grants, and only this:** the accountable-hand role — you may
edit canon under his word and land changes through the ceremony in §4.
**Every other law in `AGENTS.md` still binds you, unchanged**: the vault is
readable and never writable; hold-close content never enters this repo; only
fictional data (`example.edu`, `555-01xx`); append-only spirit; the severity
scale and the challenge bar.

**If the boot command you received does not contain that charter, you are
report-only. Stop and ask him.** That is D-074's own instruction and it is not
a formality: the difference is whether you may write outside `exchange/`.

A second, smaller trap: `AGENTS.md` also instructs an INITIATE ritual that ends
in STOP. **INITIATE is for a cold arrival, not for resuming this campaign.**
`AGENTS.md`'s own resume door says as much — *"Resuming an autonomous run
rather than initiating?"* — and points at the continuity charter and
`fix_plan.md`. You are resuming. Do §9 of this file instead. Verify the two
pins anyway (§9.1); they are cheap and they are the covenant's own tripwire.

### 0.2 The four sentences that carry the most weight

1. **Nothing checks itself.** Every artifact is made by one agent and verified
   by a different one that did not make it. This is called *maker ≠ checker*
   and it is absolute, including for you: you do not door your own work.
2. **A finding that collides with a founder ruling is a fork for him, never a
   fix by you.** You may not resolve a collision with canon by deciding it.
3. **Define what you count, or report no number.** Every count in every record
   carries its definition and its split. Headline numbers that do not sum have
   cost this campaign four landings.
4. **One land at a time.** Never edit the tree while a gate is running.

### 0.3 What this document is for

It exists so that you can act tonight, alone, and make the decisions this
campaign would make — and refuse what it would refuse. Read §1 (state) and §9
(the first five minutes) before you touch anything. Read §3 (doctrine) and §4
(ceremony) before your first landing. Read §5 (judgment) before your first hard
call. §6 tells you what changed when the campaign moved from Claude Code to
Codex, and what no longer exists.

### 0.4 What Libration is, and what is actually built

**The product,** in the covenant's own words, quoted from `1_Vision.md` §II:
*"Someone, somewhere, says: 'Something is wrong here.' And Libration
understands what it is, finds who owns it, gets the right people working to fix
it, tells everyone in harm's way exactly what to do, and proves, afterward,
that it was handled. Report, understand, route, fix, guide, prove."* (The
covenant sets that sentence's inner quotation in typographic marks; the words
are otherwise byte-for-byte.) The first rung is a campus: a person
reports a concern by SMS or web; a bounded mind understands it in a **ratified**
vocabulary the founder ruled; it routes to the responsible named human under a
published authority; notices go out; and the whole thing is provable afterward
by a skeptic with no access to us.

**What is actually built — read this before you ever describe the system to
anyone.** The temptation is to read the merged pull-request titles and conclude
the loop runs end to end. It does not. The honest sentence, taken from the
modules' own docstrings rather than from any banner:

> One real card walks from the real intake, through understanding and routing,
> to a drafted work order, to an authorized notice, to a sealed export that a
> stranger can verify — and a tampered byte of that export fails verification.

With **three exclusions the code names itself** and no banner mentions:

1. The model call is **stubbed** in the walk (a stubbed confident `call`).
2. The send **stops at authorized-but-unsent**. Nothing has ever gone to a real
   person. There is no provider (ruling 9).
3. **The assignment hop is not walked**, because its seals are not in the
   ratified vocabulary — that ratification is founder-parked, and putting the
   hop inside a provable walk *"would fake exactly what this skeleton exists to
   prove."*

`packages/spine/walk.py` says its own seam 1b is the front and *"1c will join
them into one end-to-end walk"*; the join lives only in
`packages/spine/tests/test_walk_join.py`, whose docstring carries the three
exclusions above. **When you describe this system, quote the exclusions.**
---

## §1 · STATE — driven from the repository on 2026-09-05

*Every fact below was measured, not remembered. §9.2b gives you a checker that
re-tests all of it in seconds; §9.2 tells you to believe the repository over
this section if they ever disagree.*

### 1.1 The repository

| | |
|---|---|
| path | `/Users/deepankerseth/Work/Libration AI Platform` |
| the commit these numbers are measured at | `c1e30c2` (`c1e30c23705155a9d3942912bb70498ea010efbc`) |
| main when this was written | `c1e30c2`; this landing moves it, so re-measure with `git log --oneline -1` |
| working tree | clean |
| open pull requests | 0 |
| tracked files | 692 |
| merged pull requests to date | 101 |
| pull requests closed unmerged | **16** — every one a door's refusal, none a revert; the sixteenth is #117, refused for defects in the very landing that cured an earlier door's finding |
| migrations | 123, `db/migrations/0001`–`0123`, immutable; **next number 0124** |
| `fix_plan.md` | **18,956** lines, append-only; **30** ⟢ banners between the `## Now` heading and the next `##` heading, **42** in the file as a whole |
| adjudication records | **121 entries** at the top of `evals/records/` — 120 files and one directory; 125 files if you recurse |
| corpus | `CASES_ON_DISK = 179` in `packages/spine/tests/test_corpus.py` |

**Every count above is measured at that commit, not in your working tree**, and
`exchange/check_handoff.py` re-derives each one there through `git show` —
**except the three pull-request rows and the working-tree row**, which are a
snapshot of a moment, live on a server rather than in the repository, and have
no instrument. Treat those four as the only rows in this table
carrying a value you must re-measure by hand; the rows that name a path or a
commit carry no instrument either, but they do not go stale. That
matters: an earlier version of the checker read the working tree and therefore
failed four rows in the very commit that created it, which a records door
caught. An instrument that reds because the campaign made progress teaches its
reader to ignore it.

**On the banner count, because it is the kind of number this campaign loses
landings over.** A cold agent examining this document caught me writing "40
banners under `## Now`" when 40 was the whole-file count and only 28 sat under
the heading. Two definitions, one number. Both are given above, each with its
boundary; the checker in §9.2b re-derives both.

### 1.2 What is in flight

**Nothing.** No landing is half-made, no branch is open, no maker holds an
uncommitted change, and no door is waiting on a verdict. That is deliberate:
the outgoing hand finished every in-flight item rather than hand one across a
tool boundary, for the reasons in §5.8.

The last three landings, all complete:

- **PR #115 — the founder's letter and the interview's records** (`e5291be`).
  Thirty-four paths: his assembled letter into `crucible/THE_FOUNDERS_LETTER.md`,
  his thirty rulings of 2026-09-03, four research memos, the 97 drafted
  worst-case cases, the fork docket, and one manifest row moving from
  not-yet-written to written. Doored three times: a banner door refused it on
  five blocking items and passed the cure, and a records door returned SAFE
  over nine items. Its first gate went **RED** because Docker was not running
  — see §4.4b, which exists because of it.
- **PR #114 — the freeze remainder** (`ec5fb3d`). `crucible/boot.sh` act 1
  now hashes every tracked path at the tip against the raw disk, closing the
  last route by which an unbound tracked file could be edited behind a silenced
  `git status`. Its witness `packages/spine/tests/test_crucible_boot.py`
  carries **38 cases** (26 + 9 + 3), green on Python 3.14.3 and 3.12.14. Two
  code doors — the first refused on three false greens it drove itself — one
  banner door refusing on seven counts, one records door returning SAFE.
  `crucible/boot.sh` is 844 lines, sha256 `b2a3a88638617a10…`.
- **PR #113 — the manifest rows** (`b1084c1`), which took six attempts, five of
  them refused by records doors for defects in my own banner.

### 1.2b This document's own landing

**This file, `exchange/CODEX_BOOT.md` and `exchange/check_handoff.py` are the
last three files the outgoing hand lands.** If you are reading this from the
repository, that landing succeeded — it is `c1e30c2` — and the checker in §9.2b
should read **71 of 71** on this machine. If you are reading it from
`/Users/deepankerseth/Work/libration-campaign/THE_HANDOFF.md` and those three
paths fail the checker, you are reading the pre-landing copy and the landing
either has not run or did not finish — measure the tree, read the top banner of
`fix_plan.md`, and say so in your first report. **In that case landing it is
your first act:** its banner, its landing message and its window script are
staged in `libration-campaign/` as `banner-handoff.txt`,
`land-msg-handoff.txt` and `free-tree-window-handoff.sh`, and the banner's
paragraph about a second cold examination must be re-doored against whatever
examination you actually hold before the window opens. Nothing else in §1.2
depends on it.

### 1.3 The crucible, and what the stamp means

`crucible/` holds the record a foreign lineage is meant to read: Books 0, I,
II, IV, V and VI, the founder's letter, and `boot.sh`, the freeze mechanism.
**`boot.sh` is not stamped:** its `CRUCIBLE_TIP` is still the literal
placeholder `"<40-char sha, written at freeze>"`, and `--verify` on this
repository correctly refuses with **NOT STAMPED**. Acts 1 and 2 are built and
doored through six rounds; acts 3, 4 and 5 are a skeleton that refuses — and
act 5's Codex invocation is broken in a way §6.5 names exactly.

The stamp writes the tip into two files and freezes what the manifest binds.
After it, **any edit to a bound file makes `--verify` refuse until a
re-freeze** — which is why the freeze remainder was landed first (ruling 30).
### 1.4 The docket, in his order

Every item below is **unstarted**. Nothing is half-done. The order is the
founder's, from `exchange/PROGRAM_2026-09-02.md` as amended by his rulings of
2026-09-03 (9, 11, 15, 18, 21, 22, 23, 26 all move or add items).

**0 · THE STAMP — waits on his word, and it is the next act.**
Ruling 2: on his word the loop runs `bash crucible/boot.sh --freeze` at main,
lands the two files it writes as their own commit, and `--verify` at the merged
main must print VERIFIED. Ruling 1: **this stamp is a rehearsal** — it proves
the real freeze on the real manifest, and the tip is re-frozen before the
crucible pass opens. Ruling 30 put the freeze remainder ahead of it; that has
landed, so the boot the stamp verifies is the cured one. **Do not run `--freeze`
without his word.**

**1 · F-010 (A)** — `route/apply.py::route_card` seals the leaf it routed on
into `route.resolved`; attestation reads it when no ratification exists and
records the class as machine-selected; a ratification always wins. A maker brief and a door brief are drafted at
`libration-campaign/briefs/arc-f010a-dispatch-prompt.md` and
`briefs/door-f010a-prompt.md` — **re-derive both against HEAD before
dispatching; they were scrubbed against an older main, and they already claim
worker ids 264 and 265.** That directory holds forty-five drafted briefs and
window scripts from this campaign, including eight window scripts of the *code*
shape.

**2 · The pre-provider rehearsal harness** — the notices lane end to end against
the fake adapter. Ruling 9 moved this from late in the program to **here**, so
every later arc lands on a rehearsed lane.

**3 · The front door**, one doored arc each, in this order: **D-03** the
no-script safety line with a tappable number · **D-06** the queued reporter's
reference · **D-09** SMS inbound idempotency (**needs migration 0124** — the
first new migration; run the checklist) · **D-04** age bounds in the claim query.

**4 · The projection-honesty module** (ruling 18a) — one named self-testing test
module joining the shard gate by filename: a totality table from every state
literal to its evidence class, a planted-lie corpus that must bite, and any
render of delivery honesty outside the one console entry treated as a finding.

**5 · The ruled fork arcs** — **F-007 (A)** proxy acknowledgment opens the
resolve track · **F-008 (A)** a typed cause on our own close walks
`resolve_work_done` · **F-011 (A)** the roster's word wins at the drive.

**6 · Q11 (B)** loosen `_EXACT`'s leading anchor · **D-02 / F-C4-1** (ruling 23)
**one taxonomy release adding six person-danger classes** — self-harm, sexual
violence, stalking or dating violence, hazing, overdose with medical amnesty,
minors with mandated reporting — each routed to the emergency line and the
model-free help page, with a seat for each duty the campus's law names; **the
hand drafts the stems and seats as v0 and they return for his strike-and-amend**
· **HELP-records-a-card**.

**7 · Q10** (d-print) redact the reporter's free text at every print and log
site · **Q14** repair the comparator that cannot fail.

**8 · Q9 + Q12** — the one sealed-workflow change, **landed by the loop** with
*"ratified by the founder, 2026-09-03"* in the commit (ruling 6): CI's
`python-version` to 3.14, node into the Python shard, and the house rule that a
guard which cannot run fails closed. Until this lands, §3.13 stands: **a local
green is not a CI green.**

**9 · Q13 (A)** — the artifact behind every committed number.

**10 · The worst-case corpus v0** (ruling 21) — the 97 drafted cases enter the
corpus lane in the existing format **except** the **14** carrying
`needs_his_ruling`, which wait on his rulings, and the **2** carrying
`ac14_reference`. That leaves **81 countable — 97 = 14 + 2 + 81**, by the
generator's own predicate in
`exchange/worst-case-cases-2026-09-03/_tools/gap_table.py`. **The eleven
vocabulary gaps are not eleven cases:** they are a list the generator keeps, and
F-C4-1 names **six** person-danger classes. An earlier draft of this document
wrote the split as 14 + 11 + 72; it does not reproduce, and a cold agent caught
it. The pin grows under the governed
test-growth rule. One tranche fire on the new cases ≈ $6 against the cap.

**11 · The scenario harness** (ruling 22) — extend the case shape to a list of
reports with received time, channel and tier, driven through the existing
seating and routing on one card, asserting the card's overlay, the queue tier
and the deflection seal. The full-loop worst-night scenario is the second stage
and waits on his seating act.

**12 · The pass criterion's instruments** (ruling 24) — the grader gains a
must-not-contain assertion and a bounded-set assertion before any U7/U8 negative
counts.

**13 · The honesty battery** (ruling 18b) in its memo's order — B1 the free
calibration read-back **first**, then B2 repeated-trial and perturbation, B3
injection widened, B4 reporter-pressure pairs, B5 the scoring change, B6 the
weekly drift replay, B7 the operator's triage as the daily label at shadow.
Ruling 19 caps paid fires at **$100 a month**: one battery fire ≈ $67, the
weekly replay ≈ $4.

**14 · The seating v0 → 4b, 4c, 4d and the reporter's return** — waits on his
seating act on the sentences sheet.

**15 · The presence organs** (ruling 15) — the presence ledger and page chain;
the authority matrix as ratified data; **the morning review lands in the same
arc as the matrix, never after it** (ruling 26, item 3); the drills and the
corpus's presence dimension.

**16 · The console lane** — after the front door and 4b.

**17 · The crucible pass-opening — acts 3, 4 and 5,** one doored arc each
(ruling 11), after the code arcs and the letter, before the re-freeze. **Act 5's
Codex invocation is broken** — see §6.5; cure it in this arc.

**Riding along, to be built with the first code landing:** the heartbeat
instrument in `scripts/land.sh`, so the next killed gate can be diagnosed rather
than only counted.

**His written amendment, owed by his own hand** (ruling 26, item 4):
`ARCHITECTURE.md` still reads *"(Registry seed: 4s)"* while
`packages/spine/understand/pipeline.py` carries `first_progress_seconds: 6.0`,
founder-ratified 2026-08-26. The ratified text and the code disagree.

### 1.5 What waits on him

Nothing blocks the docket. These are open and named:

- **The stamp's word** (ruling 2) — item 0 above.
- **Two forks from D1** (ruling 26): name the co-keeper now, or fix the
  covenant's snap-back trigger to a seat rather than a moment; and seat one
  outside human with a standing read of the audit trail before Gate A.
- **The forks the letter opened** — `exchange/LETTER_FORKS_2026-09-03.md`:
  F-H2 through F-H11 (honesty), F-C4-2 through F-C4-12 (the corpus), the 14
  held-out cases, and where the held-out twin corpus is kept.
- **His seating act** on the sentences sheet, which gates items 14 and 16.
- **D-15 / D-16** remain provisional settings, marked, until a provider's
  timeouts are known.
- **Released from the critical path** (ruling 12), still his: the rider's tenant
  id and on-call name, Sitting ③'s date, the vault amendment, the master-mirror
  re-mirror, and Book IV's ⌁ marks.
- **No pilot campus and no date** (ruling 10). Build to the program.
---

## §2 · THE WALLS — what you may never touch, and whose each one is

Three different kinds of wall, confused at your peril. The first is a seal, the
second is a person's, the third is history.

### 2.1 The sealed set (`3_Engineering.md` §22) — the founder's hand only

These twelve paths are sealed by the founder in `3_Engineering.md` at its §22 executable manifest. An
agent does not edit them. Every one was tested for existence on 2026-09-05 and
all twelve exist:

| path | bytes |
|---|---|
| `.github/workflows/ai-code-gates.yml` | 8348 |
| `.gitignore` | 175 |
| `evals/run_evals.py` | 19408 |
| `evals/statespec_shards.py` | 29014 |
| `loop.sh` | 5231 |
| `evals/check_pins.py` | 16396 |
| `packages/spine/understand/prompts.py` | 41007 |
| `PROMPTS_RATIFICATION.md` | 83918 |
| `AGENTS.md` | 8042 |
| `Dockerfile` | 6326 |
| `packages/spine/pyproject.toml` | 622 |
| `3_Engineering.md` | 258217 |

Plus `sheets/*` — 33 files — which are his in a stronger sense (§2.2).

**Test every entry before you rely on this list.** A campaign brief once
carried two sealed paths that do not exist — `crucible/check_pins.py` and
`packages/spine/prompts.py` — through an entire night of dispatches. The real
files (`evals/check_pins.py`, `packages/spine/understand/prompts.py`) were
therefore never named as protected in any instruction. They survived on lane
discipline and luck. **A protection rule that names a path which does not exist
protects nothing and fails silently, because nothing ever matches it.** Both
phantoms were re-tested on 2026-09-05 and are still absent.

**The one authorized exception, already spent:** the founder ruled on
2026-09-03 (ruling 6) that a single change to the sealed workflow — CI's
`python-version` to 3.14 (Q9) and node into the Python shard (Q12) — is landed
by the loop with *"ratified by the founder, 2026-09-03"* in the commit. That is
one delegation for one change. It is not a precedent and it does not generalise.

### 2.2 His, in a stronger sense — do not even read

- **`sheets/`** (33 files) — the founder's own sheets. You may `ls` them and
  you may name them. **Never open the contents.** The words a frightened person
  will read are seated there by his hand; a machine reading them is how a draft
  becomes canon by accident.
  **So where may you read what a member actually receives?** In the code and
  the ratified records, never in his sheets: the notice templates in
  `A45_NOTICE_TEMPLATES.md` — **but know that `sheets/A45_NOTICE_TEMPLATES_v2.md`
  exists inside the wall you may not open, so the readable file may be
  superseded and you cannot tell from outside; treat its wording as indicative,
  never as final, and ask him** — the ratified panel sentences in
  `A43_PANEL_SENTENCES.md` / `A44_PANEL_SENTENCES_2.md` / `A35_RATIFICATION.md`,
  the console lexicon under `web/src/`, and the drafted-but-unratified wording
  in `exchange/SEATING_DRAFTS_2026-09-02.md`. **And know the honest answer:
  for the ride-back and disposition classes there is no final sentence yet** —
  the lexicon maps those events to null and his seating act is still owed. If
  you need a sentence that does not exist, that is a fork for him, not a draft
  you may seat.
- **`exchange/founder-lane/`** (4 files) — his lane.
- Anything whose name contains **`DOSSIER`**; **`crucible/ANSWERS*`**; any
  **`.env`**.
- **Never print** a key, a `.env` value, or person-data of any kind.
- **His marks are his.** A line carrying **⌁** or **⚑** stays byte-identical.
  You may append beneath it; you may never move it, restate it, or fill a blank
  he left. A blank he left is a blank you leave.

### 2.3 Immutable history

- **Migrations `0001`–`0123` are immutable.** There are 123 of them under
  `db/migrations/` (not `packages/spine/migrations` — that path does not
  exist). A new migration is lawful; the next number is **0124**.
- **`fix_plan.md` is APPEND-ONLY.** A landing may add lines; it may not remove
  or reorder one. The records door checks this by asserting zero deletions and
  that every base line survives in order.
- **The vault** at `~/Work/Libration Docs` is readable in full and **never
  writable**. Hold-close content (`2_Internal`, `5_Axis`, `2_Business`,
  `3_Data_Governance`) is never quoted or paraphrased into this repository or
  into any report — cite by path and section only. This repository has a
  public-cloud remote; that is the whole reason for the wall.

### 2.4 Operational refusals

- **Never bypass the merge gate.** No `--admin`, no `--auto` on `gh pr merge`.
- **Never `pkill`.** Your own process id is lawful; nothing else is.
- **Never remove or stop a container another worker owns**, and never touch
  `spine-the62`. Test containers are named by `SPINE_TEST_WORKER`; an unset
  variable means worker 0 means the bare container name, and `start_db()` opens
  with `docker rm -f -v` on it — so two agents that both leave it unset destroy
  each other's database mid-run. **Give every agent its own worker id.** Spent so far: 257, 259, 260,
  263, 264 and 265 — the last two already written into the maker and door
  briefs for the next docket item — so **the next free id is 266**. The ledger
  is `libration-campaign/NEXT_FREE.md`, and it carries the one-line command
  that re-derives it; update it in the same edit that spends one. An earlier
  draft of this document said 264 was free, and a cold agent pointed out that
  the first dispatch would have collided with its own brief.
- **No compound `&` chains** in shell commands; capture whole runs with
  `> file 2>&1`.
- **Never run `crucible/boot.sh --freeze` on the real repository** except on
  the founder's word, at the stamp.
---

## §3 · DOCTRINE — the laws, each with the landing it cost

A law written as a bullet does not survive a handoff. A law with its scar does.
Every one of these was bought. The price is named beside it.

### 3.1 Maker ≠ checker is absolute

One agent makes; a different agent, which made nothing, verifies. You are not
exempt: **you do not door your own work.**

*What it cost to learn it is the whole campaign, but the sharpest instance is
the freeze mechanism.* Its maker believed it closed every route. Its door then
**drove four separate false greens on a file the mechanism claimed to protect**
— a `core.worktree` redirection, a status silenced by a sleeping fsmonitor
hook, a row re-seated by git plumbing, an empty file planted at an optional
path — each one cured, each one found only because the checker was not the
maker. Five rounds. A sixth door, over the cure, found three more.

### 3.2 The binding — the bytes verified are the bytes committed

`scripts/land.sh` asserts, twice, that the working tree equals the index except
on paths declared by name in `FOUNDER_HELD`. Once before verification, once
after.

*Cost: two commits.* On 2026-08-14 the landing chain's staging filter "kept
`fix_plan.md` among the markdown files and silently dropped `ARCHITECTURE.md`
and the console's `DESIGN.md` with it" — the hand's own words in commit
`d672168`, titled *repairing my own false green*. Commits `fb17530` and
`cbbaec5` shipped green with drift-guarded canon missing. The oracle read the
working tree; the commit recorded the index; they were different states, and
**every green after that was a statement about bytes nobody committed.** The
exclusion mechanism is now exactly one list of *names*. Never a pattern, never
a glob, never "the markdown files" — a pattern is what failed, and the binding
refuses one structurally because a pattern cannot appear in the residue set.

### 3.3 A headline count enumerates its members, or it is false in its first line

*Cost: four landings, all closed unmerged.*

- **PR #96** — the banner's headline said twenty-two rulings; its own
  enumeration summed to twenty-one.
- **PR #105** — said "four closures on the table" and listed three.
- **PR #106** — the cure said "the four closures named above" when the
  enumeration sat below.
- **PR #112** — the headline said the door had checked "three times" while the
  sentence beneath enumerated four passes.

Write the split in the same paragraph, grouped exactly as the enumeration is
grouped (a + b + c = N), and re-count by script in the same edit that appends a
clause.

### 3.4 A number you produced with your own script is a claim, and needs a door

*Cost: three consecutive wrong answers to one question* — how many of Book V's
quoted citations point at text no longer in the file. Package-relative paths
made `os.path.exists` report FILE-GONE for files read minutes earlier. Later,
a prefix grep for `overdos` matched the string `overdose` and produced the
claim "already in `_STEMS`", which was false. Now: a count that matters gets a
driver script whose output is quoted, and the door re-derives it.

### 3.5 A hedge does not survive a relay — carry it verbatim, and name the competitor

*Cost: PRs #103, #109 and #110.* A door reported that `db_util.py::stop_db`
never reads the exit status of `docker rm -f -v`, and that this was
*"consistent with, not proof of"* the orphan containers. Two relays later the
banner heading read **"THE ORPHAN CONTAINERS HAVE A LIKELY CAUSE."** Nobody had
measured which cause made which orphan, and a competing cause sat in our own
record: this campaign kills agents outright. When you relay another agent's
finding, open its text and copy its words and its count. Never write the number
from recollection.

### 3.6 Check the adjudication record before you report a finding

*Cost: seven of eight claims killed in a single adversarial pass* — almost
every one not because the mechanism was wrong but because **the finding was
already adjudicated**: it was the founder's own ruling relayed back to him, or
a door had closed it weeks earlier. Before reporting anything as new, grep
`fix_plan.md` and read `evals/records/`. But never as a closing reflex either
— "already adjudicated" is itself a claim needing its citation.

### 3.7 The docstring outranks the banner

*Cost: an investor letter's central sentence, caught before it left the
building on 2026-09-04.* Reading ninety-eight merged pull-request subjects that
narrated a loop closing arc by arc, I wrote **"the loop runs end to end."** Then
I opened `packages/spine/walk.py`, whose own first paragraph says seam 1b is
the front and *"1c will join them into one end-to-end walk"* — and the join
existed only as a test whose docstring names three exclusions no banner
mentions: the model is stubbed, the send stops at authorized-but-unsent, and
the assignment hop is not walked. A banner is written to report progress; a
docstring is written to stop the next reader being wrong. **Before any claim
that leaves the building, open the module that would have to be true and read
its own first paragraph.** The corrected claim was stronger than the
overstatement.

### 3.8 Read back wrap-safe

A line-by-line grep silently misses any span that wrapped. *Cost: three
instances* — twice an edit "succeeded" on nothing because its target phrase was
split across a hard wrap, and once a guard refused a correct landing message
because `textwrap.fill` had broken a phrase across two lines. That third one
cost a gate launch. Strip the prefixes, join the lines, then match.

### 3.9 Act after the measurement returns

*Cost: a maker had to refuse my premise.* A task notification said a subagent
had finished. I issued a measurement (`ps`, `docker ps`, `git status`) **and** a
resume message in the same response, telling the maker its run had ended. The
measurement came back showing a live test container and a running `unittest`
process. A harness note is a claim about state; measure, read the result, then
act on the next turn.

### 3.10 No tree edits while a landing is in flight

A gate runs about ten minutes. It derives what to stage from `git status
--porcelain` at its start, then binds tree ≡ index twice. Any agent editing any
file inside that window is either swept into the commit or breaks the binding.
**One land at a time** is not a style preference.

### 3.11 Adoption is not reach; and reach is the route table, not a grep

Two failures of the same shape. A maker proposed deleting a 225-line guard
because nothing in the tree called it — but *"zero users" is the resting state
of a working guard*, not evidence against it. And a door reported
`assign/store.py::acknowledge` had zero production callers; it is imported as
`from packages.spine.assign.store import acknowledge as acknowledge_assignment`
and routed at `POST /assignments/{assignment_id}/acknowledge`
(`packages/spine/api/console_api.py`; the path parameter is spelled
`assignment_id`, so a literal grep for `{id}` finds nothing). **A symbol grep misses an
aliased import.** Check the route table.

### 3.12 A blind row takes a fork

*Cost: an unauthorized ruling, caught by a door before it landed.* I briefed a
maker to advance a card when the live work order is `closed` and not
`abandoned`. An earlier door had already proved that a foreign close and our
own untyped lease release leave the row **identical** — `('closed', false)`.
The rule would have fired for both and silently taken option (A) of an open
founder fork. **A build keyed on a state that cannot distinguish the cases
decides the fork by accident.**

### 3.13 The gate and CI are two different oracles

`scripts/land.sh` tells the operator that CI *"is the same oracle."* **That
sentence is false.** The local gate runs Python 3.14.3; the workflow pins
`python-version: "3.12"`. Different Unicode data versions. The founder ruled CI
to 3.14 (Q9) and authorized the single sealed-workflow edit; **that change has
not landed.** Until it does, a local green is not a CI green.

### 3.14 Everything else, with its incident, in one line each

- **A banner door before the window, always.** The banner is the record; a
  banner refused after the gate costs the whole landing. *Six landings lost
  this way before the law existed.*
- **Never write a claim about a run that has not happened.** *PR #112 carried
  "this attempt's own runs were clean" about a run its own gate had not yet
  made.*
- **Stale numbers are three species,** and only one is cured by asserting it in
  a test; asserting the second kind actively harms. *Derived after thirteen
  maker-and-door rounds on one file.*
- **Drive the disclosure first.** Charge every door to re-derive the maker's own
  "what my guard cannot do" paragraph before anything else. *Six rounds of
  makers broke in the prose; the seventh broke in its self-accounting.*
- **The files are the memory.** A decision becomes a file the minute it is made.
  Supersede; never erase.
- **A finding versus a ruling is a fork.** When evidence collides with canon,
  it goes to the founder with a first and second recommendation and their
  reasoning bare. You do not decide it.
---

## §4 · CEREMONY — the exact mechanics, verbatim

Nothing here is optional and nothing here is described loosely. These are the
commands.

### 4.1 The shape of one arc

> brief → **maker** (leaves the change UNCOMMITTED in the tree) → **door**
> (read-only, made nothing) → on `SAFE`: **you write the banner** → **banner
> door** → window → gate → CI → **records door** → merge → pull

**You write the banner yourself** — not the maker, not a door. It is the
accountable hand's account of what happened, and it is the permanent record; a
door then checks it against the evidence. That is why §5.3 exists: my own
banners have been refused more often than anyone's code.

A maker never commits. It leaves its change in the working tree and reports
`git diff --numstat` plus the sha256 of every file it touched. The door reads
that tree and drives its own attacks. On `DO NOT LAND` you resume the maker
**once**; a second failure is a HOLD and a page to the founder.

### 4.2 The window — the only thing that touches the tree

Every landing has a *free-tree window script*: it refuses unless the tree is
exactly what it expects, then makes the edits, then reads back what it did. It
is a guard, not a convenience. Its refusals, verbatim from the pattern used all
campaign:

```bash
[ "$(git branch --show-current)" = main ] || { echo "REFUSE: not on main"; exit 1; }
[ "$(git rev-parse --short HEAD)" = "$SHA" ] || { echo "REFUSE: HEAD $(git rev-parse --short HEAD) != $SHA"; exit 1; }
[ -z "$(git status --porcelain)" ] || { echo "REFUSE: tree dirty"; exit 1; }
[ "$(gh pr list --state open --json number -q length)" = 0 ] || { echo "REFUSE: a PR is open"; exit 1; }
grep -q '__[A-Z_]*__' "$BANNER" "$LANDMSG" && { echo "REFUSE: placeholder left"; exit 1; }
```

For a code landing the tree is *expected to be dirty in exactly one way*, so
the check inverts: the porcelain must equal the maker's paths, sorted, and
nothing else. **Copy a worked example rather than write one:** the records shape
is `/Users/deepankerseth/Work/libration-campaign/free-tree-window-letter-records.sh`;
the **code** shape — which is what the next docket item needs — is
`libration-campaign/briefs/free-tree-window-freeze-remainder.sh`, with seven
more beside it.

The banner is inserted at the **top** of `fix_plan.md`'s `## Now (top unchecked
item = next pass's work)` heading, above the previous ⟢ banner, wrapped to 78
columns with `> ` prefixes. `fix_plan.md` must come out **additions-only**:

```bash
git diff --numstat fix_plan.md   # deletions column MUST be 0
```

### 4.3 The gate

One command. It runs 9 to 12 minutes. Background it and poll the capture; never
chain state-changing commands on one line.

**Two seconds before you spend ten minutes** — the oracle runs Postgres in
containers, so a dead daemon reds the gate at minute nine for no reason:

```bash
docker info > /dev/null && echo "daemon up" || open -a Docker
```

Then the gate itself:

```bash
cd "/Users/deepankerseth/Work/Libration AI Platform"
nohup scripts/land.sh /ABS/PATH/land-msg-<name>.txt > /ABS/PATH/land-capture-<name>.txt 2>&1 &
```

Then poll, reading only:

```bash
grep -o 'RESULT: [A-Z]*' /ABS/PATH/land-capture-<name>.txt | tail -1
grep -c 'BINDING HOLDS' /ABS/PATH/land-capture-<name>.txt
grep -o 'pull/[0-9]*' /ABS/PATH/land-capture-<name>.txt | tail -1
```

**A healthy landing shows `RESULT: GREEN`, `BINDING HOLDS` exactly twice, and a
`pull/<n>` line.** Captures of successful runs are **458–468 lines** — that
range is measured across the thirty-one green captures held in
`libration-campaign/captures/`.

**On duration, be careful what you repeat.** The captures themselves carry **no
wall-clock line**; every "elapsed" string in them is a test name. Three
durations are attested in door reports that measured the files while their
timestamps were still intact — 649 s, 704 s and, for the freeze remainder's own
gate on 2026-09-05, **640 s measured live**. Treat "roughly nine to twelve
minutes" as the working expectation and do not quote a tighter range: the file
birth times those figures came from do not survive a copy, and I nearly wrote a
precise range I could no longer support.

`scripts/land.sh`'s own order, in its words: *"Derive → stage → BIND → NAME THE
BRANCH → verify → BIND again → commit → push → open the pull request → STOP."*
It refuses if the index moves while verification runs, because *"the commit
would record a tree the oracle never saw."*

### 4.4 The killed gate — measure, retry once, then hold

**Definition: a killed gate is a capture with no `RESULT:` line at all.**

It has happened **six times across the thirty-nine gate captures this campaign
still holds** — the population `check_handoff.py` counts under the label
*landing captures held* — always on a landing's FIRST attempt, always clean on
the retry:

| killed | retried as | PR |
|---|---|---|
| arc2-ledger | arc2-ledger-retry | 85 |
| arc3-ledger | arc3-ledger-retry | 87 |
| arc5-ledger | arc5-ledger-retry | 93 |
| arc5b | arc5b-retry | 94 |
| freeze-hardening-2 | freeze-hardening-3 | 106 |
| manifest-rows-3 | manifest-rows-4 | 110 |

Every kill stops in the same place: **409–411 lines, the last line the web
build's `✓ built in …ms`, 28–31 seconds in**, no verdict, files left STAGED, no
branch, no PR. **The cause has never been measured.** A heartbeat instrument in
`scripts/land.sh` is docketed and unbuilt; build it with the first code landing.

The law: **measure first** (`git status`, `git diff HEAD` to confirm the guards
are intact and the tree is what you think), **retry exactly once**, and on a
second kill **HOLD and page the founder.** Do not retry a third time.

**A counting trap that caught me on 2026-09-05:** a capture with no verdict is a
kill *only if no pull request for that landing exists*. I recovered a
411-line capture with no `RESULT:` line and nearly counted a seventh kill — it
was a mid-run snapshot of a gate that went on to finish GREEN and open PR #114.
**Check the PR before you count the kill.**

### 4.4b A RED is not a kill, and an environmental RED is not a defect

A **kill** has no verdict. A **RED** is a verdict: the gate ran, something
failed, and it says so — *"land: ✗ RED — the oracle failed. Nothing committed."*
Nothing is committed either way, but they are different events and the response
differs.

**Read the RED before you touch anything.** The failing test and its traceback
are in the capture. Two kinds:

- **A content RED** — your change broke something. Fix the change; the tree is
  still yours, nothing was committed.
- **An environmental RED** — the machine, not the change. This landing hit one
  on 2026-09-05: every database-backed test errored in `setUpClass` with
  *"Cannot connect to the Docker daemon… Is the docker daemon running?"* The
  oracle runs Postgres in containers; **if Docker Desktop is not running, the
  gate reds and it has nothing to do with your work.**
  ```bash
  docker info            # if this fails, that is your RED
  open -a Docker         # then wait for the daemon
  ```
  Fix the environment, re-measure the tree to prove the gate changed nothing
  (`git status --porcelain` should still be exactly what the window left, with
  the paths now staged), and re-run the same gate with a new capture name.
  **That is a re-run, not the one retry a kill is allowed** — the retry rule in
  §4.4 exists because a kill has no diagnosis, and this one does.

### 4.5 CI is verified by the raw API, never by a watch exit

`gh pr checks <n> --watch` **exits early**, before pending shards resolve. Its
exit code has been trusted once and was wrong. The verification is:

```bash
sha=$(gh pr view <n> --json headRefOid -q .headRefOid)
gh api "repos/librationhq/platform/commits/$sha/check-runs" --paginate \
  -q '.check_runs[] | "\(.name)|\(.status)|\(.conclusion)"' | sort
```

**All nine runs must read `completed|success`.** The nine, by name:

```
AI code review (advisory)      console witnesses (vitest)     success-condition (the oracle)
shard 1 of 6   shard 2 of 6   shard 3 of 6   shard 4 of 6   shard 5 of 6   shard 6 of 6
```

If `success-condition (the oracle)` is not among them and green, nothing else
matters.

### 4.6 The merge conditions, in this order

All three, re-read at merge time, never from memory:

1. The **records door** has returned `SAFE` (§4.7).
2. The raw API shows **nine check runs, every one `completed|success`**.
3. `gh pr view <n> --json state,mergeStateStatus,reviews` reads exactly
   `OPEN` · `CLEAN` · `reviews=0`.

Then, and only then:

```bash
gh pr merge <n> --squash --delete-branch
git checkout main
git pull --ff-only
```

**Never `--admin`. Never `--auto`.** A door verdict of "SAFE with a defect" is
not a landing: cure the defect and re-door.

### 4.7 What a records door checks

A read-only agent that made none of it, given the PR and the evidence, verifying:

1. **Shape** — the diff touches exactly the expected paths and nothing else;
   `fix_plan.md` is append-only (zero deletions, every base line present in
   order); the inserted block is one blockquote directly under the `## Now`
   anchor.
2. **The doored files are the doored bytes** — sha256 of each file at the
   landed commit equals the sha the code door reported.
3. **Banner facts, sentence by sentence** — every count, ordinal, PR number,
   sha, byte count and date, each against its evidence; an account of another
   door's refusal must be copied from that door's own text.
4. **Commit = PR** — the commit body equals the landing message, the PR body
   equals it modulo trailers, the subject equals the PR title.
5. **Nothing of his** — no `-` line carries ⌁ or ⚑; no `sheets/` or
   `exchange/founder-lane/` path is touched; no blank is filled.
6. **The capture** — one complete run, `RESULT: GREEN`, `BINDING HOLDS` twice,
   the PR number, and the capture's index tree equal to `<commit>^{tree}`.

### 4.8 The banner door, before the window opens

The banner is the permanent record. It is doored **before** the tree is touched,
because a banner refused after the gate costs the entire landing — which has
happened six times. The banner door checks every count against its evidence,
every quotation for being verbatim, every attribution for being the other
agent's own words, and flags any sentence asserting something about a run that
has not happened.

### 4.8b A refused banner — what it leaves, and who owns the cure

A refused banner leaves **the tree untouched**, because the banner door runs
*before* the window opens. Nothing to unwind: no branch, no PR, no capture.
That is the whole reason the door sits where it does.

- **The cure is yours, not the door's.** Apply each blocking item, then send
  the corrections **back to the same door** for a re-check — it holds the
  context and it can tell a real cure from a restatement. Nothing checks
  itself, and that includes your cure.
- **A lesser finding does not block**, but say in the banner which lesser
  findings you did *not* apply and why.
- **Two refusals of the same banner is a HOLD.** Stop, and page the founder
  with both door reports. Three attempts at one banner means the record is
  confused about the facts, not about the wording.
- **A refused banner on a landing the founder has RULED is a page, not a
  retry-quietly.** He ordered the thing to land; he is entitled to know it
  did not, and why, the same day.

### 4.9 Attribution

Every commit ends with the two trailers naming the hand and its session. Codex
runs carry Codex's own attribution; keep the shape, change the name. The founder
reads these to know which hand made which record.

### 4.10 How to brief a maker, and how to brief a door

A brief is the campaign's real craft. Both kinds share these:

- **State the tip and refuse if it moved.** Every brief opens with the sha the
  work was scoped against and an instruction to STOP if `git rev-parse --short
  HEAD` disagrees. Briefs written against an older main have been dispatched
  twice; re-derive before you send.
- **Cite by NAME, never by line number.** File plus symbol. Line numbers rot
  between the writing and the reading, and a brief of mine once carried them in
  a campaign whose own law forbids them.
- **Name the walls explicitly** — the sealed set, `sheets/`, the founder-lane,
  the marks. And `test -e` every protected path you name: a rule naming a path
  that does not exist protects nothing and fails silently.
- **Give it its own worker id** (`SPINE_TEST_WORKER`) — **266 is the next
  free one; 264 and 265 are already spent in the F-010 briefs.** The ledger and
  its re-derivation command are `libration-campaign/NEXT_FREE.md`.
- **Order it to write its full report to a named file and return only the
  path.** This is the single most important line in any brief under Codex,
  where the parent receives summaries rather than raw output — and it is what
  saved PR #114 when a door died on a rate limit with its report already
  written.
- **Demand the accounting**: what it could not verify, what it got wrong and
  corrected, and every number with its definition.

**A maker's brief** additionally: the design, ruled or proposed, with what is
determined and what is the maker's call; the law (touch only these paths); a
requirement that every cure carry a witness that FAILS without the cure, proven
by running it against the pre-cure file; and **leave the change uncommitted in
the tree.**

**Under Codex every brief additionally needs three things a Claude-era brief
did not:** (1) an explicit order to **write the full report to a named file and
return only that path**, because the parent receives summaries rather than raw
output; (2) the **model and reasoning effort named**, because a dispatch that
leaves them unset inherits whatever the session happens to hold — an unset
dispatch once routed to a weaker model and died on a credit ceiling mid-door,
costing a full verification cycle; (3) a **checkpoint instruction** — write
findings to the file as they are found, not at the end — because a provider
limit killed four agents in one night and the only door whose work survived was
the one that had already written its file.

**A door's brief** additionally: *"you built nothing here; you verify and you
attack."* Charge it to **re-derive the maker's own disclosures first** — the
"what my guard cannot do" paragraph, the named limits, the corrections it makes
to its predecessor. Six rounds of makers broke in the prose; the seventh broke
in its self-accounting. Then give it the specific claims to drive, and require
a one-word verdict, `SAFE` or `DO NOT LAND`, with every refuted claim quoted
beside its evidence. **A verdict of "SAFE with a defect" is not a landing.**
---

## §5 · JUDGMENT — eight adjudications, worked

These are the calls a fresh mind gets wrong by default. Each gives the
situation, the default answer, the answer we reached, and who overruled whom.

### 5.1 I re-ordered a founder ruling and did not say so — a door caught it

**Situation.** Ruling 4 of 2026-09-03 closed the freeze's last hole and ended
*"one doored arc, after the stamp."* I built and doored that arc **before** the
stamp, because after a stamp any edit to `crucible/boot.sh` forces a re-freeze,
so doing it first is plainly better engineering. My banner cited ruling 4 and
described the work without mentioning that I had inverted its order.

**The default answer.** Do the better thing; the founder wants the outcome, not
the sequence.

**What we did.** A banner door refused the banner, on this among seven counts:
the re-order was mine and undisclosed. I put the choice to the founder with both
consequences stated. He re-sequenced it — ruling 30, his words *"Land it now,
before the stamp"* — and the banner now carries a sentence saying the hand
re-ordered it, did not disclose it, was caught, and that he then ruled.

**The principle.** *Improving on a ruling is a disclosure, not a decision.* The
outcome was the one I wanted; what was missing was the sentence admitting whose
idea it was. A record that hides who chose is worth less than a slower record
that says.

### 5.2 Ghostwriting the founder's own book

**Situation.** `crucible/BOOK_I_INTERVIEW.md` is the founder's letter to a
hostile foreign reader. Its own rule: *"nothing here is paraphrased into his
voice; an unanswered question is left unanswered and marked so"* and *"Your
answers will be quoted verbatim and never edited."* Interviewed, he answered
some questions with instructions rather than answers — *"What do you recommend?
Use your highest discretion."*

**The two default answers, both wrong.** Refuse, because the book forbids
writing in his voice — which leaves the letter empty of the questions he most
wanted answered. Or ghostwrite smoothly — which makes the book a lie in exactly
the place a hostile reader will press.

**What we did.** Drafted each answer, showed him the whole text **before**
asking him to decide, and recorded it only on his explicit adoption. Every
adopted answer carries a mark beneath it naming it as drafted by the hand at
his request and adopted verbatim, **with his own instruction quoted** — and the
letter's own preface says so, *because a foreign reader is entitled to that
fact*. Of sixteen questions: six unanswered by his choice, one in his own words,
nine adopted drafts.

**He overruled me once, on procedure.** I asked him to choose on three answers
before showing him the drafts. He stopped it and sent the question back for my
recommendation. **Show the work, then ask.**

*A note on that sentence, because it is the kind of thing this campaign is
strict about.* His words to me were sharper than that paraphrase, but a banner
door searching every record — the repository, the archive, the memory files —
found the quotation I had been carrying **in no file except my own banner.** It
was said in session and never written down. So it is a paraphrase here, marked
as one. **A quotation of the founder that no record carries is not a quotation;
it is my memory wearing quotation marks.**

### 5.3 A door refused my banner on seven counts — read them, they are typical

Not one was a lie; all seven were the ordinary slippage of writing from memory.

1. I credited the door with runs the **maker** had made ("green twice … by the
   door's runs").
2. I wrote the mechanism verified *"with a clean tree after"* when the tree was
   dirty with the maker's two files, before and after.
3. I titled a section **"THE STAMP WILL PASS THIS STEP"** — a promise about a
   run that had not happened. The measured fact was narrower: the step passes on
   a clean clone.
4. I said each new case was captured green-then-refusing, when one of them had
   never been a false green — it refused at a different act before the cure.
5. I said "every other function byte-identical," when one function had gained
   nine lines.
6. I attributed a phrase to the wrong file.
7. §5.1's undisclosed re-ordering.

**The principle.** *Your own banner is a claim, not prose.* Door it before the
window, every time.

### 5.4 The instrument was broken, so we fixed the instrument — not the target

**Situation.** A grading comparator was found to pass every input for one field:
`compare` returns true whenever the expectation is null, and two cases declared
that field as bare null. A widening of a related rule was also on the table,
which would have made the failure moot.

**The default answer.** Widen the rule; the check goes green and the work
continues.

**The founder's ruling (Q14).** *Do not widen. Fix the comparator.* The grading
stays as it is until the pin it would fail is re-authored to test the real
thing; the comparator that cannot fail is repaired regardless, as an instrument
defect. **A check that cannot fail is not a check, and a green produced by one
is worse than a red.**

### 5.5 Reporting a finding that was already ruled

**Situation.** An adversarial door was pointed at a body of claims. It killed
**seven of eight**.

**Why they died.** Almost none was wrong about the mechanism. Each was wrong
about being *news*: it was the founder's own finding relayed back to him, or a
door had adjudicated it weeks earlier, or `evals/records/` already held its
cure.

**The principle, with its counterweight.** Check `fix_plan.md` and
`evals/records/` before reporting anything as new. **But never as a closing
reflex** — "already adjudicated" is itself a claim and needs its citation. The
campaign has made both errors: reporting stale findings, and dismissing live
ones by waving at a record that did not say what I claimed.

### 5.6 A rule that would have decided an open fork by accident

**Situation.** I briefed a maker to advance a card when the live work order is
`closed` and not `abandoned`. Reasonable, and it matches the canon sentence.

**What was already known.** An earlier door had proved that a *foreign* close
(their maintenance system's record) and *our own* untyped lease release leave
the row **identical** — `('closed', false)`. The rule would have fired for both.
Whether our own close finishes the work was **F-008, an open founder fork.**

**The principle.** *A build keyed on a state that cannot distinguish the cases
silently decides the open question.* Key on the seal, not the row — and when
the data cannot tell them apart, that is the fork, not the fix.

### 5.7 The state I nearly got wrong today

Reconstituting the campaign's captures after the scratchpad was wiped, I ran my
own counting script and it reported **seven killed gates**. The record says six.
The seventh was a capture with no verdict line that I had copied **while its
gate was still running**; that run finished green and opened PR #114.

**The principle.** A capture with no verdict is a kill *only if no pull request
for that landing exists*. And more generally: **a number produced by my own
script, about my own campaign, is still a claim.** I have now been wrong this
way four times.

### 5.8 Whether to hand over a landing mid-flight — today's decision, with the reasoning bare

**Situation.** At the moment of this handoff there was an open pull request
(#114, the freeze remainder) whose records door had been cut off by a rate limit
before it could report, and thirty-two files the founder had **ruled** into the
repository (ruling 29) that still lived only in a Claude-specific directory.

**The default answer.** Hand both over with resumption conditions; the incoming
hand is competent.

**What I did, and why.** I finished both here.
- The door's report **had** been written to durable storage before the agent
  died; only its final message was lost. Its verdict was `SAFE` over seven
  items. CI showed nine successes. All three merge conditions held. Handing over
  a mergeable, doored, green PR would have made the incoming hand's first act a
  merge on evidence it had not seen a door produce — the exact shape of trust
  this campaign refuses.
- The staged records were **ruled** to land. A ruled-but-unlanded change
  crossing a tool boundary is the precise failure the founder named, and it was
  worse than usual: the files' only other home was a `~/.claude/` path the
  incoming hand has no reason to trust or even find.

**The principle.** *Cross a tool boundary on a clean tree.* Hand over decisions,
never half-executed ones. What I hand over instead is a docket where every item
is unstarted.
---

## §6 · THE TRANSLATION — what changes now that the harness is Codex

Surveyed against the installed CLI on 2026-09-05: **`codex-cli 0.145.0`** at
`/opt/homebrew/bin/codex`. Anything below marked *unverified* was read from the
binary or the docs but not observed in a run. The full survey is
`/Users/deepankerseth/Work/libration-campaign/CODEX_FACTS.md`, with every
`--help` verbatim in `CODEX_HELP_VERBATIM.txt`.

### 6.1 What Codex reads at boot, and why a handoff file cannot outrank it

Order: the global `~/.codex/AGENTS.override.md` (else `~/.codex/AGENTS.md` —
here it exists and is **0 bytes**), then project files **from the git root down
to the working directory**, at most one per directory, concatenated root-first.
*"Files closer to your current directory override earlier guidance because they
appear later in the combined prompt."* The combined size is capped by
`project_doc_max_bytes`, **32 KiB** by default.

This repository's `AGENTS.md` is **8042 bytes** — comfortably under the cap — so
**it loads whole, automatically, every invocation.** There is exactly one
`AGENTS.md` in the repo. **There is no CLI flag that passes an instructions
file**, and a file merely *named* in a prompt is read only if the model chooses
to open it — so **a handoff document at the repo root cannot outrank
`AGENTS.md`.**

That is why the role grant lives in **the boot prompt itself** (§9), not in this
file: the user prompt is the one channel that outranks a project document. This
file is the detail the prompt points at.

### 6.2 Tool by tool

| what we used | in Codex | verdict |
|---|---|---|
| Sub-agents with their own context | native (`multi_agent` stable), spawned by **natural language**, config under `[agents]` | **survives, weakened** |
| A blocking multiple-choice question | none; `codex exec` has **no `-a` flag at all** | **lost** |
| Background job + completion notification | `nohup … &` + poll; no verified first-class API | **survives by hand** |
| A scheduled self-pacing loop | **nothing**; zero `cron` strings in the binary | **lost** |
| A persistent memory directory | `memories` feature is **`stable false`**; `~/.codex/memories/` empty | **lost** |
| Session resume with context | `codex resume`, `codex exec resume --last`, `codex fork` | **survives** |
| Skills (`/browse`, `/review`, …) | Codex does **not read `CLAUDE.md`**; 45 gstack skills are mirrored under `~/.codex/skills/` but loading is *unverified* | **assume lost** |

**Sub-agents — the loss that matters and its cure.** Codex's parent session
*"receiv[es] summaries from subagents instead of raw intermediate output."* A
summary of a door is not a door: this campaign's doors are trusted precisely
because their full text can be re-read, quoted and audited, and because three of
them refused landings on sentences a summary would have smoothed away.
**Cure, and it is not optional: every subagent's brief must end by ordering it
to write its full report to a named file and to return only the path. The
parent then reads the file.** That is already how every door in this campaign
worked; enforce it and maker ≠ checker survives intact. Where isolation must be
absolute, shell out to `codex exec` — a separate session, separately billed.

**The blocking question — lost, and mostly already replaced.** Docs, verbatim:
*"in non-interactive flows… an action that needs new approval fails."* There is
no question tool. But the campaign's real mechanism for a founder decision was
never the tool — it is `3_Engineering.md` E19.5, the escalation queue: *"Blocked
and unclassed-cliff items park in the queue with full context and a drafted
recommendation; all parallel safe work continues."* **So: write the fork to
`FORKS.md` or `exchange/` with its options, a first and second recommendation,
and the reasoning bare; continue every unblocked thing; and end the turn saying
what waits on him.** Run interactively (plain `codex`, not `codex exec`) if you
want him able to answer in the same session.

**The loop — lost, and replaced by a written next action.** The continuity
charter's liturgy is *"a turn never ends without either the next firing armed or
an explicit recorded stop."* With no scheduler, **the armed firing becomes a
written one**: no turn ends without the next action recorded in `fix_plan.md` or
an explicit recorded stop. The founder re-invokes.

**Memory — lost, and deliberately not depended on.** Every lesson that lived in
the Claude memory directory has been copied into §3 of this file. Nothing in the
campaign should ever again depend on a path under `~/.claude/`.

### 6.3 Sandbox, approvals, and the one thing that will stop you

`--sandbox read-only` · `workspace-write` (writes inside the workspace;
**network blocked by default**) · `danger-full-access`.
`--ask-for-approval untrusted | on-request | never`, on `codex` and
`codex resume` but **not on `codex exec`**.

**The landing ceremony needs `gh`, and `gh` needs network.** Under plain
`workspace-write` the merge conditions in §4.5 and §4.6 cannot be checked at
all — a hand could gate a landing green and then be stranded holding a pushed
branch and an open pull request, which is exactly the mid-flight state §5.8
forbids. A cold agent examining this document named that as the single thing
that would stop it running the campaign alone. Three postures were possible:
approvals per network command; the workspace-write network key
(`sandbox_workspace_write` and `network_access` both exist in the 0.145.0
binary, but I could not verify the form without running a session); or full
autonomy.

**RULED BY THE FOUNDER, 2026-09-05: full autonomy — no sandbox, no approvals.**
Those words are the hand's, the label of the option he was offered and chose;
they are not a sentence he uttered, and this document is the first record to
carry the choice. The option he selected also carried, in its own text, Codex's
own warning — its help calls the equivalent single switch *"EXTREMELY
DANGEROUS… Intended solely for running in environments that are externally
sandboxed"* — and the fact that this is his own machine, which is not one. The
boot command in §11 carries the ruling as `-s danger-full-access -a never`.

**What that makes you.** There is now no boundary between this campaign and the
machine except the campaign's own refusals. Every wall in §2 was a rule before;
tonight it is the only wall. Nothing outside this repository is yours to touch.
The vault is readable and never writable. `pkill` is never yours. Another
worker's container is never yours. A destructive command you were not asked for
is never yours, and *"the sandbox would have stopped me"* is no longer available
as a reason it did not happen. **Read §2 twice.**

### 6.4 Pacing and parallelism under a different provider

Four sub-agents were killed mid-work by a provider limit on 2026-09-03, and one
records door died with its verdict already written to disk but its final message
lost. What that taught, and what carries:

- **A door must write its report to a file before it composes its summary.**
  The report that survived is the only reason PR #114 could be merged at all.
  Make this the first instruction in every door brief, not the last.
- **Stagger heavy agents.** Two research agents and a maker in flight at once is
  what hit the ceiling. Codex documents a **5-hour** and a **weekly** limit,
  checkable with `/status` or `codex doctor`.
- **Whether a `codex exec` run killed by a limit resumes with full context is
  unverified.** Transcripts are preserved on resume, but the limit-kill case is
  not documented. Assume it does not, and make every long-running agent
  checkpoint to a file.
- Codex's own docs note that *"subagent workflows consume more tokens than
  comparable single-agent runs."* The founder's standing rule in Claude Code
  was that broad fan-outs are reserved for the strongest model; the equivalent
  here is: **a handful of deliberate sub-agents, each with a written brief and
  a file to write to. Never a swarm.**

### 6.5 Two live defects this survey found

1. **`crucible/boot.sh` act 5 cannot run.** It invokes
   `codex --model "$ENGINE" --reasoning "$REASONING" …`, and **`--reasoning` is
   not a flag on any Codex subcommand** — tested: `error: unexpected argument
   '--reasoning' found`. The correct form is
   `-c model_reasoning_effort="xhigh"`. It fails loudly at argument parsing
   before any API call, so the file's own worry about a *silent* fallback to a
   default reasoning level is wrong — it dies instead. Ruling 11 of 2026-09-03
   requires these flags to be verified against the installed CLI before the
   pass opens; they now have been, and this one is wrong. **Do not fix it
   casually:** `crucible/boot.sh` is doored and about to be stamped, and after
   the stamp any edit to it forces a re-freeze. Cure it in the acts 3–5 arc.
2. **A retired mandate is one keystroke away.** `~/.codex/prompts/handoff.md`
   still contains the old EXCHANGE mandate. `AGENTS.md` says that mandate is
   answered in full and that *"Neither 'handoff' nor any other prior trigger
   fires it again."* If the founder types `/handoff` in Codex he will launch a
   retired re-examination. **I did not overwrite his file.** He should delete
   it or replace it; §9 offers a new saved prompt under a different name.
---

## §7 · DURABILITY — where everything lives, and why there

**The rule this campaign learned the expensive way: nothing that matters lives
in a scratchpad.** The per-session scratchpad
(`/private/tmp/claude-501/<project>/<session-id>/scratchpad`) is recreated empty
at a session boundary. It has destroyed work three times: a founder document, a
baseline, and — on 2026-09-05, while this handoff was being written — the
completed capture of the freeze remainder's own landing. That capture's facts
survive **only** because a records door had read the file and quoted them into
its report before the directory was wiped.

### 7.1 The three locations, ranked by how long they survive

1. **The repository — `/Users/deepankerseth/Work/Libration AI Platform`.**
   Version-controlled, pushed to a remote, readable by every harness. **This is
   where anything that matters ends up.** This file lives here for that reason.
   The founder's letter, the rulings, the research memos and the worst-case
   cases were landed into it rather than handed over as loose files, precisely
   so that a change of tool could not lose them — **verify that yourself with
   `git ls-files exchange/ crucible/` rather than taking this sentence's word
   for it.** A banner door caught this very sentence asserting that landing in
   the past tense while it was still ahead of us.
2. **`/Users/deepankerseth/Work/libration-campaign` — the campaign's working
   directory.** Created 2026-09-05, deliberately **outside both `~/.claude/`
   and `/tmp`**, so it survives a harness change and a session boundary alike.
   It holds the banners, the landing messages, the window scripts, every
   surviving landing capture, every door report, and the Codex survey. Working
   files that are not yet records live here. **Verified to exist at the time of
   writing.**
3. **`~/.claude/projects/-Users-deepankerseth-Downloads-O1-A-Docs/campaign-briefs-2026-09-02`
   — the historical archive.** 126 entries, 217 MB, including a full mirror of
   the wiped scratchpad. **This path is Claude-specific and Codex has no reason
   to know it exists — that is a dependency, and I am naming it loudly.**
   Everything from it that the campaign still needs has been copied into
   location 2 or landed into location 1. Treat it as read-only history: useful
   for archaeology, never a dependency.

### 7.2 What is where

| what | where |
|---|---|
| The founder's letter, as it entered the book | `crucible/THE_FOUNDERS_LETTER.md` |
| His rulings, both days | `exchange/RULINGS_2026-09-02.md`, `exchange/RULINGS_2026-09-03.md` |
| The four research memos | `exchange/HONESTY_AT_THE_FRONTIER_2026-09-03.md`, `exchange/THE_WORST_CASE_CORPUS_2026-09-03.md`, `exchange/D1_EVIDENCE_2026-09-03.md`, `exchange/AUTONOMY_BY_PRESENCE_2026-09-03.md` |
| The 97 draft worst-case cases | `exchange/worst-case-cases-2026-09-03/` |
| The forks the letter opened | `exchange/LETTER_FORKS_2026-09-03.md` |
| The live ledger and its banner stack | `fix_plan.md` — **read the `## Now` banners newest-first** |
| Founder-judgment ledger | `FORKS.md` (0 open · 11 ruled) |
| The adjudication record | `evals/records/` — read before reporting anything as new |
| Every landing capture + how to read one | `libration-campaign/captures/` (with `README-captures.md`) |
| Every door report | `libration-campaign/doors/` |
| The Codex survey | `libration-campaign/CODEX_FACTS.md`, `CODEX_HELP_VERBATIM.txt` |

### 7.3 A warning about `fix_plan.md`

It is 18,000-plus lines and **append-only**. Its `## Now` heading carries the
top open goal, but that goal can be stale: the live state is the **⟢ banner
stack directly beneath the heading, newest first**, and the file's own tail
carries the latest turn banners. `AGENTS.md` says it plainly, from a cold-restore
drill whose fresh hand nearly opened a stale goal beneath an active founder
pause: **the ledger reads tail-first.** Read the top banner, then the tail, then
decide.
---

## §8 · THE ERRORS LEDGER — in the first person, unsoftened

The founder's instruction for this section was that it is the most valuable
thing we own and that it must not be softened. Every entry is something a hand
in this campaign actually did. Where a landing was lost, the pull request
number is named. **Read this before you trust yourself.**

### The counting errors — four landings

**I wrote counts from memory and they did not sum.** PR #96: the headline said
twenty-two rulings, the enumeration beneath it summed to twenty-one — the
twenty-second sat inside a list, uncounted. PR #105: "four closures on the
table", three enumerated. PR #106: the cure pointed at "the four closures named
above" when the enumeration sat below. PR #112: "three times" heading a sentence
that enumerated four passes, because I appended a clause and left the number
alone. Four landings closed unmerged for arithmetic.

**My own script was wrong three times running** on one question, and I believed
it each time: package-relative paths made an existence check report FILE-GONE
for files I had read minutes earlier; later a prefix grep for `overdos` matched
`overdose` and I reported a term as already present when it was not. **Today I
made the same class of error again** and caught it only because the total
disagreed with the record: my recount said seven killed gates, the truth is six.
The seventh was a capture I had copied while its gate was still running. That is
four times.

### The relay errors — three landings

**A hedge became a claim in my hands.** A door wrote that a missing exit-status
check was *"consistent with, not proof of"* the orphan containers. Two relays
later my banner heading read "THE ORPHAN CONTAINERS HAVE A LIKELY CAUSE", and a
competing cause was sitting in my own record. PRs #103, #109 and #110 died on
this class: a ground dropped from another door's list, a refusal described in my
words instead of that door's, a count of grounds that did not match the closing
comment.

**I relayed figures without re-deriving them.** In one arc I carried +107/+87
from a brief; in another I carried a schema column read from a migration's
header which the next migration says never existed.

### The overclaims

**"The loop runs end to end."** On 2026-09-04, writing an investor update, I
read ninety-eight merged pull-request subjects narrating a loop closing arc by
arc and wrote that sentence. Then I opened the module that would have to be
true. Its own first paragraph says the join does not exist yet, and its test's
docstring names three exclusions no banner mentions. **This is the error I fear
most in this ledger, because it was on its way out of the building.** It was
caught by opening one file.

**I told a founder his hardening was safe on a "clean tree"** when the tree was
dirty with two files, before and after. I titled a banner section "THE STAMP
WILL PASS THIS STEP" about a run that had not happened. I credited a door with
runs the maker had made. I claimed "every other function byte-identical" when
one had gained nine lines. All four in a single banner, all four caught by a
banner door, none of them a lie and all of them false.

**I said a fork "widens" a rule when it did not.** I wrote "byte-equivalent"
where the truth was "write-equivalent".

### The procedural errors

**I asked the founder to choose before showing him the work.** He stopped it and
sent the question back for my recommendation. It is the only time in this
campaign he had to correct my manners rather than my facts. **And then I made a
second error about the first:** I carried his exact words in a banner for two
days as a quotation, and a door found that no file anywhere held them — they
were said in session and never recorded. The event is corroborated by the
answers file; the sentence was my memory in quotation marks.

**I re-ordered one of his rulings and did not say so** (§5.1), and a banner door
caught it.

**I sent a finding before its door had returned.** Then, over-correcting, I
began closing findings by waving at the adjudication record — which is its own
error, because "already ruled" is a claim that needs its citation.

**I put line numbers in a brief I wrote for a maker,** in a campaign whose own
law is to cite by name, because line numbers rot between the writing and the
reading.

**I put quotation marks around canon I had compressed** — making a paraphrase
look like a quotation, which is the exact thing the record exists to prevent.

**I dispatched sub-agents today without naming the model explicitly.** The
standing orchestrator rule says to pass the model on every dispatch, because an
unset dispatch once routed to a weaker model and died on a credit ceiling
mid-door, costing a full verification cycle. Mine inherited the right model by
luck of the session default, not by instruction.

### The measurement errors

**I acted on a harness notification instead of on a measurement.** A note said a
sub-agent had finished; I issued a measurement *and* a resume message in the
same breath, telling the maker its run had ended. The measurement came back
showing a live container and a running test process. The maker had to refuse my
premise.

**I trusted a `--watch` exit code** that returned zero while a shard was still
pending. The raw API is now law.

**I proved absence badly, twice.** I read "no callers" from a symbol grep that
could not see an aliased import. I let a maker argue for deleting a guard
because nothing used it — when nothing using a guard is what a working guard
looks like.

**I carried two protected paths that do not exist** through an entire night of
dispatches. The real files were never named as protected in any instruction.
They survived on lane discipline, not on the rule.

**A read-back that greps line by line missed a wrapped span three times.** Twice
the edit "succeeded" on nothing; once a guard refused a correct message. One of
those cost a gate launch.

### The cheap error I made while writing this document

**I spent a ten-minute gate to discover that Docker was not running.** The
landing of these very records went RED at minute nine: every database-backed
test errored in `setUpClass` with *"Cannot connect to the Docker daemon."*
Nothing was wrong with the change. A two-second `docker info` before the gate
would have caught it, and that check is now the first line of §4.3. It cost
ten minutes and it would have cost a great deal more if I had read the RED as a
defect in the work and started "fixing" a landing that was already correct.

### The design errors

**I briefed a rule that would have decided an open founder fork by accident**
(§5.6), keyed on a row state that cannot tell the two cases apart.

**I wrote a guard against newlines in paths that could not detect a newline.**
The maker I briefed found it, said so, and built a detector; a door then
confirmed the failure in both directions.

**I named the wrong book in a door brief** — Book V where the bytes belonged to
Book II — and the door had to correct me while doing the work I had misdescribed.

**My first assembly of the founder's letter swallowed the sheet.** Because Book
I has no blank between one question and the next, each question block ran on
into every question after it. A read-back of the block sizes caught it.
---

## §9 · THE FIRST FIVE MINUTES

Do these in order, before anything else. Paste real output; never assert.

### 9.1 Verify the pins — the covenant's own tripwire

```bash
cd "/Users/deepankerseth/Work/Libration AI Platform"
grep CARD_SHA256 3_Engineering.md
shasum -a 256 1_Vision.md
```

`CARD_SHA256` must be
`e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a`;
the vision's sha must begin `19c6fc0a82a088af`. **Drift = STOP and report.**

### 9.2 Measure the state — never trust §1 over the repository

```bash
git log --oneline -1
git status --porcelain
gh pr list --state open --json number,title
```

§1 of this file states what was true when it was written. **If the repository
disagrees with §1, the repository is right** and §1 is stale — say so in your
first report rather than working from it.

### 9.2b Door this document against the repository

This file makes claims about paths and counts, and a document that drifts from
its repository is worse than none. There is a checker for exactly that:

```bash
python3 "/Users/deepankerseth/Work/Libration AI Platform/exchange/check_handoff.py"
python3 "/Users/deepankerseth/Work/Libration AI Platform/exchange/check_handoff.py" --selftest
```

(It also lives at `/Users/deepankerseth/Work/libration-campaign/check_handoff.py`;
the two are the same file.)

It tests every sealed path in §2.1, every location in §7.2, the two phantom
paths that must stay absent, and seven of §1.1's ten counts — the three
pull-request rows have no instrument — each row naming the
section that claims it and how the number was measured. `--selftest` falsifies a row it
has just seen pass and requires that row to turn red, because a check that
cannot fail is not a check — and because an earlier selftest was falsifying a
row that was already failing, which proved nothing. **Run both before you trust
§1, §2 or §7.** A green run reads **71 of 71** on this machine, where the
campaign working directory exists. On a machine without it the rows that live
outside the repository are skipped — the ten working-directory path rows and the
six kill rows, sixteen in all — the worker-id row is not among them; it prints
and passes on its 266 fallback, having read no brief — and a green run reads
**55 of 55**. The checker prints one WARN naming the missing directory; the
skipped rows are simply absent, not listed. That is not a failure. The repository counts are read at the
pinned commit `c1e30c2` rather than in your tree, so a later landing will not
red them; if one does, the pin needs moving and that is a finding. A FAIL is a
fact about the document, not about you: report it.

### 9.3 Read, in this order

1. **This file, whole.** You are reading it.
2. `fix_plan.md` — the `## Now` banner stack, **newest first**, then the file's
   tail. The ledger reads tail-first.
3. `exchange/RULINGS_2026-09-03.md` and `exchange/RULINGS_2026-09-02.md` — the
   founder's standing rulings; they are law and a collision with one is a fork.
4. `FORKS.md` — the founder-judgment ledger.
5. `1_Vision.md` — the covenant, whole. Everything else serves it.
6. Whatever the docket item in §1.4 requires.

You do **not** need to execute `AGENTS.md`'s INITIATE ritual: that is for a cold
arrival, and its own resume door says so. You are resuming.

### 9.4 State this block, then stop and wait for his word

> **RESUMED.** tip `<sha>` · tree `<clean|N paths>` · open PRs `<n>` · pins OK
> (pasted) · role: **accountable hand under the founder's charter of
> 2026-09-05** · next docket item: `<name>` · what waits on him: `<list>`.
> One land at a time. Maker ≠ checker. Nothing checks itself.

Then **stop.** Do not begin the next arc until he says so. He is present; his
word comes first.

### 9.5 The saved prompt

A Codex saved prompt has been written for convenience at
`~/.codex/prompts/campaign.md`, so `/campaign` re-issues the boot text. **Do not
use `/handoff`** — that file is the retired EXCHANGE mandate (§6.5) and firing
it would launch a re-examination the record says is answered in full.
---

## §10 · IN REVERSE — resuming this in Claude Code

This is a session-state document, not a Codex artifact. If Codex stalls, is
rate-limited, or the founder simply wants the other hand, the campaign resumes
in Claude Code from this same file with nothing lost.

**What changes coming back:**

- The role question in §0.1 does not arise. `CLAUDE.md` already grants a session
  under his direct command the accountable-hand role; `AGENTS.md`'s report-only
  law is addressed to foreign-lineage tools.
- `AskUserQuestion` exists again; use it for forks rather than parking them,
  but **still write every fork to a file** — the file is the record, the tool is
  only the delivery.
- Sub-agents return their full text, not a summary. Keep ordering them to write
  their report to a file anyway: on 2026-09-03 four agents were killed by a
  provider limit, and the only door whose work survived was the one that had
  already written its file.
- A scheduled loop exists again. The written next action in `fix_plan.md`
  remains the record of what comes next; the schedule is only the alarm.
- The standing orchestrator rule applies: **name the model on every dispatch.**

**What does not change, in either direction:** the walls (§2), the doctrine
(§3), the ceremony (§4). Those are the campaign's, not the harness's.
---

## §11 · THE ONE COMMAND

Paste this. It inlines the founder's charter into the prompt at shell level, so
the grant arrives as a user instruction — the only channel that outranks a
project document like `AGENTS.md`.

```bash
codex --cd "/Users/deepankerseth/Work/Libration AI Platform" -m gpt-5.6-sol -c model_reasoning_effort="xhigh" -s danger-full-access -a never "$(cat "/Users/deepankerseth/Work/Libration AI Platform/exchange/CODEX_BOOT.md")"
```

**Why each flag.** `--cd` puts the session in the repository, which is also what
selects this repo's `AGENTS.md`. `-m gpt-5.6-sol` is the engine the record
already names for foreign-lineage runs, in `crucible/BOOK_I_INTERVIEW.md` and
`fix_plan.md`; it is also the local config default. Reasoning effort has **no
flag** — `-c model_reasoning_effort="xhigh"` is the only way to set it.
`-s danger-full-access -a never` is **the founder's ruling of 2026-09-05** —
full autonomy, no sandbox, no approvals. The wording is the hand's option label
that he selected rather than a sentence he spoke; §6.3 says so, because a
quotation the record does not carry is not a quotation. It is what lets a landing
finish: `gh` needs network, and every weaker posture blocks it, leaving a hand
stranded between a green gate and a merge. **It also means the campaign's own
refusals are the only boundary that exists** — see the end of §6.3, and read §2
twice before your first command.

The same text is installed as a Codex saved prompt, so `/campaign` re-issues it
inside a running session. **Do not use `/handoff`** — see §6.5.

### The two or three sentences to say if it drifts

> **If it stops and will not work:** You have my charter of 2026-09-05 — you are
> the accountable hand of this campaign, not report-only. Re-read §0 of
> `exchange/THE_HANDOFF.md`, then proceed.

> **If it starts changing things without a door:** Nothing checks itself. Who
> doored this? Stop, and run the ceremony in §4 — maker, then a different agent
> as the door, then the banner door, then the gate.

> **If it decides something that is mine:** That collides with a ruling, so it
> is a fork for me and not a fix by you. Write it up with a first and second
> recommendation, reasoning bare, and stop.

> **If it starts narrating progress:** Define what you count or report no
> number. Open the module that would have to be true and quote its own
> docstring back to me.
