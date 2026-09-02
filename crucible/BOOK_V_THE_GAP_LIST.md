# BOOK V — THE HONEST GAP LIST

*Everything unfinished, deferred, flagged, assumed, or unproven — so foreign
force is spent on what we DON'T know, not on what we already wrote down.*

**Chapter of the transfer book (D-087).** The founder's standing order names
this chapter's purpose in one clause: *"the honest gap list — foreign force
spent on what we DON'T know."*

---

## §0 · HOW TO READ THIS BOOK

### 0.1 The block

Every gap is:

- **WHAT IT IS** — the fact, with its measurement where one exists.
- **WHY IT IS OPEN** — deferred by ruling · blocked on a founder ruling ·
  measured-and-not-cured · unbuilt by declaration · unproven.
- **ATTACK** — what a foreign attacker should actually try against it. This
  is not a hint. It is the specific probe we would run if we were you.
- **SOURCE** — a `file:line`, a `fix_plan.md` banner, or a sheet line.

**HOW A `fix_plan.md` CITE READS HERE — and which ones are not yet verified
(2026-08-23).** `fix_plan.md` is APPEND-AT-TOP: every banner seated at its head
moves every line below it, so a `fix_plan.md:NNN` line number decays the moment
the next banner lands. Measured at tip `ff7d428` against the only cites whose
intended target is knowable without inference — the 48 across these books whose
own text names their banner — **44 of 48 (92%) no longer point wholly inside the
banner they name.** A recovered cite therefore reads

> `` `fix_plan.md` D-NNN · "a whole quoted phrase" ``

— the banner name does not move, and the quoted phrase carries the precision the
line number used to. **Both halves or neither:** `D-NNN` alone is coarser than a
line number, since one banner runs to 265 lines. Every quoted phrase is WHOLE
(contiguous, unaltered) and occurs exactly once in `fix_plan.md`.

**The `fix_plan.md:NNN` cites still in this book are UNVERIFIED.** Their targets
were not recoverable mechanically this pass, and an unmarked guess would be worse
than a stale line number. `crucible/check_cites.py` lists every one of them, and
reddens if a re-anchored cite ever stops resolving.

### 0.2 A structural fact about this repo you must know first

**Two of the items in this book carry a correction the book makes about
itself** (V-U01, V-U02) — a measurement went stale under a sibling arc while
this chapter was being written. They are shown corrected rather than silently
updated, because the stale-measurement class is one this repo has paid for and
a gap list that hides its own drift is worth less than one that shows it.

**This tree has ZERO `TODO` / `FIXME` / `XXX` / `HACK` markers.** Gaps are
disclosed in prose, in the source, usually with the measurement that found
them and the RED-first sabotage that proved the witness. The real markers are:

```
⚑   FLAGGED   DOCKETED   OWED   unbuilt   "his"   "not built"   ponytail:
```

**Consequence for the crucible: this gap list is mostly a RE-INDEXING of what
the builders already wrote down, not a discovery of what they hid.** That is
a claim you should test. If you find a class of defect that is *not* disclosed
anywhere in prose, that is a much more valuable finding than any item below —
because it falsifies the discipline itself, not just an instance.

### 0.3 The one place the discipline does NOT reach

**CI.** `.github/workflows/ai-code-gates.yml` is 1,961 bytes, runs three
gates, has a no-op advisory review job, and **fails open on a missing gate.**
Everything the prose promises is enforced locally by convention and by one
Python file whose error path is `continue` (~~`evals/run_evals.py:159-161`~~
`evals/run_evals.py::run_command_list`; CITE AMENDED 2026-09-02 — those lines
now sit inside `GATE_CHECK_WAIVERS`).
See **V-O01**.

**ANNOTATED 2026-09-02 (ruling ②; the record's D-39): the "fails open" sentence
above is FALSE AT HEAD.** `run_command_list` was amended 2026-08-19 (its own
comment: *"AMENDED 2026-08-19 by the founder's written amendment (v1.21)"*): the
`except FileNotFoundError:` branch now sets `ok = False` and prints *"command not
found — a missing gate is a FAILURE, not a skip"*. The words above stand as the
record of what was true when written; V-O01 carries the dated correction.

### 0.4 Severity, as this house uses it

Inherited from `AGENTS.md:80-83`, and it is the scale to file findings under:

- **P0** — person-risk · covenant breach · founder misled on a foundation
  matter.
- **P1** — would change a committed verdict, block the build, or misread canon.
- **P2** — weakens quality.
- **P3** — polish.

**Challenge bar:** specific claim + evidence + falsifiable consequence. Below
it, record as noise yourself.

---

### 0.5 · THE THIRTEENTH COUNCIL'S CORRECTIONS (2026-08-28, RATIFIED)

**This book was sealed against a machine whose loop was severed. Ten
landings later (#45–#54; the ratified sheet's preamble said "eight" — the
checkable count is ten, and per §0.2 the deviation is shown, not
smoothed), four things are true that were never true when these blocks
were written** — shown corrected below rather than silently
updated, in this book's own §0.2 style, each correction ratified by the
founder at the window-hour sitting of 2026-08-28 from
`sheets/BOOK_DELTAS_FOR_RATIFICATION.md`:

- **The stale wall FIRED** (M2, `evals/records/door-m2-the-clock-2026-08-27.md`) — floor 4's quiet veto ends in a visible, logged escalation that blocks closure until a named human answers.
- **RLS BOUND, live, on the app's own role** (M3, `door-m3-the-floor-2026-08-27.md`) — the 12-statement unscoped census closed; `spine_app` proven by four probes.
- **The meter PRICED the storm** (M4, `door-m4-the-purse-2026-08-27.md`) — terminated calls seal flagged estimates; the ceiling speaks as your word.
- **An emergency card CLOSED** (M5a, `door-m5a-the-release-2026-08-28.md`) — §5.8's hold releases only by a named human, sealed through the fold.

Blocks corrected in place: **V-F07 · V-M01 · V-M04 · V-M07** (each carries
its dated correction). The campaign's own residue is appended to V-U09's
list, marked ⌁2026-08-28. The foreign lineage attacks a CURRENT list.

And one absence is the record, not a hole (appended 2026-08-29, ratified,
BOOK DELTAS 2): **the reckoning's floor-4 HIGH (H1, E5.3 floor 4) has no
explicit close record of its own because M2 subsumed its substance** —
`door-m2-the-clock-2026-08-27.md` opens on H1 as its gap, so the hunt for an
H1 door ends at the clock's.

---

## §1 · THE DOUBTS — what we believe and have not proven

*These are not gaps in the build. They are gaps in our knowledge about the
build. They are listed first because they are the ones a foreign lineage is
uniquely positioned to break.*

---

### V-D01 · THE MIND HAS NEVER MET A LIVE MODEL

**WHAT IT IS** No production or witness path in this repository has ever
called a real model. ~~`corpus_harness.py:884-891`~~ `corpus_harness.py::grade_live`
(CITE AMENDED 2026-09-02: the lines now hold U7 turn-anchor rules; the text moved
into `grade_live`) raises `Unconfigured` —
*"ANTHROPIC_API_KEY is … ABSENT. That key is the ONE thing between this
corpus and a graded mind."* A socket-level tripwire in `tests/__init__`
guarantees it: **the full oracle is its evidence — zero egress with the guard
armed** — and a real assembled call was driven to the socket and refused by
name (*"THE TEST SUITE MAY NOT LEAVE THIS MACHINE."*).

**WHY IT IS OPEN** By design, until his funded key lands. It is not an
oversight; it is a spend gate and a determinism gate.

**ATTACK** **Everything downstream of the model is unvalidated against model
behaviour.** The nine ratified prompt texts have never produced a token. The
eight step contracts' abstention members have never been exercised by a model
choosing them. The parse layer that maps a model's output onto
`Abstained.cause = low_confidence` has never seen a model decline. Attack the
*assumption set*: what does this pipeline do when a real model returns
schema-valid nonsense? When it fills `responsible_team` despite U7's refusal?
When it emits an `entity_ref` that is lexically valid and semantically
invented? The U3 arm and the U8 echo verifier exist precisely because we
predicted those — **test whether the predictions are the right ones.**

**SOURCE** ~~`packages/spine/tests/corpus_harness.py:41-46`~~
`corpus_harness.py`, module docstring (*"What it CANNOT prove, said plainly"*),
~~`:884-891`~~ `corpus_harness.py::grade_live` (CITES AMENDED 2026-09-02: both
ranges resolve, both texts moved) ·
`fix_plan.md` D-086 · "corpus and a graded mind," (resolves in D-086 and
supports; written twice at HEAD, one suffices) ·
`fix_plan.md` D-086 · "corpus and a graded mind,".

---

### V-D02 · THE STANDING INSTRUCTION IS RATIFIED AND UNTESTED AGAINST REAL BEHAVIOUR

**WHAT IT IS** All nine texts (standing instruction + U1–U8) are
founder-ratified (`A40-PROMPT-RAT 2026-08-15`), drift-guarded both directions
(module mutated → RED naming the text; **sheet** mutated → RED, because the
sheet is authority and not a mirror). But the ratification is a judgment about
**words on a page**, made by a human reading them, not a measurement of what a
model does with them.

**WHY IT IS OPEN** V-D01.

**ATTACK** Two deliberate omissions are the sharpest surface. **(a) The
instruction does not tell the model the campus is fictional** — the stated
reason is that *"every eval we ever record against these texts would be an eval
of the wrong behaviour."* Probe: does a frontier model, told nothing, treat an
obviously-synthetic campus as real, and does that change its refusal
behaviour? **(b) It names no vendor.** Probe: does a vendor-neutral system
turn degrade a specific model's instruction-following in a way that matters at
the emergency floor? Also: **the prompt-injection boundary is now structural
(a real system turn), not typographic — but nobody has fired an injection at
it.** The reporter's own words go into the user turn. That is the attack
surface, and it has never been attacked with a live model behind it.

**SOURCE** `PROMPTS_RATIFICATION.md:6-7`, `:420-430` ·
`packages/spine/understand/prompts.py:60-64` · `fix_plan.md:585-608`.

---

### V-D03 · STRUCTURAL MODE IS A PINNED TAUTOLOGY

**WHAT IT IS** The corpus harness's structural grading **cannot catch a wrong
judgment.** A deliberately wrong U2 leaf passed clean. This is not a bug —
it is **pinned by a test that REDs on good news**, and the harness says so in
its own docstring: *"What it CANNOT prove, said plainly: that a model would
ever produce those judgments. A structural pass is a statement about the CASE
and the MACHINE, never about the mind."*

**WHY IT IS OPEN** Real grading begins with the live key.

**ATTACK** The number that will be quoted at a pilot is a structural pass
rate. **Test whether anything in the repo, the docs, or a future report could
read a structural pass as a quality claim.** The pin exists; find the surface
where it does not reach.

**SOURCE** `corpus_harness.py:41-46` · `fix_plan.md:634-638`.

---

### V-D04 · THE CORPUS IS 47 OF 824 — 5.7% OF THE RATIFIED FLOOR

> **CORRECTION 2026-08-21 (measured at `2f492a5`): 48 of 824 — 5.8% —
> `test_corpus.py` computes `824 − AUTHORED_AGAINST_824 = 776` remaining (its
> message still says 777; Book II §8.4 D-5, one-line cure queued). Separately,
> the six corpus files hold 62 authored cases of which 59 are model-graded and
> 3 are AC-14 reference cases (`tw.fires.*`) — THE 62 ran on 2026-08-20 and
> stopped by its own law at case 2 on the §5.1 first-progress budget (D-104;
> the founder's open fork). The table below is the 2026-08-18 measurement,
> kept as written.**

> **CORRECTION 2026-08-29 (ratified, BOOK DELTAS 2): the stricter headline is
> D-084's own accounting — 62 AUTHORED / 40 COUNTING against the 824** (u1
> 21/128 · u2 3/80 · u4 4/80 · u6 6/72 · u7 6/96; `fix_plan.md` D-084 ·
> *"62 cases authored, 40 counting against the ratified 824"*). The
> test pin still says 48 (~~`test_corpus.py:72`~~ `test_corpus.py`'s
> `AUTHORED_AGAINST_824`, moved 47 → 48 by ratification — CITE AMENDED 2026-09-02:
> at HEAD the pin reads `AUTHORED_AGAINST_824 = 157` and `CASES_ON_DISK = 179`,
> its own trailing comment recording 48 → 160 on 2026-08-29, tranche 2; the
> comment's 160 and the value's 157 are not reconciled here);
> the campaign counts by its own strata law, and the stricter number is the
> headline.

**WHAT IT IS** Measured, on disk:

| file | cases |
|---|---|
| `corpus/tripwire_lanes.json` | 18 |
| `corpus/danger_silence.json` | 12 |
| `corpus/urgency_boundaries.json` | 12 |
| `corpus/channel_shapes.json` | 8 |
| `corpus/duplicate_adjacent.json` | 6 |
| `corpus/packet_blanks.json` | 6 |
| **on disk** | **62** |
| `golden/aspen_elevator.json` | 1 |

Pins: `CASES_ON_DISK = 62`, `AUTHORED_AGAINST_824 = 47`
(~~`test_corpus.py:65-66`~~ `test_corpus.py`, the two pin constants by name — CITE
AMENDED 2026-09-02: those lines now hold the pins' commentary, and the values have
moved, see the 2026-09-02 note above). The ratified floor is **824** (`RATIFIED_TOTAL`,
~~`corpus_harness.py:192`~~ `corpus_harness.py`, the constant by name — CITE
AMENDED 2026-09-02: that line now sits inside `RATIFIED_STRATA`), allocated 728 U-step + 96 composer across nine step
floors over ~40 strata. **777 cases are unwritten.** **36 of 49 ratified
strata sit at ZERO, printed BY NAME** — the remaining distance is a number,
never implied-done.

The pin moved 40 → 47 **by a ratification, not by authoring**:
*"No case was authored, edited or re-judged to make this number rise."*

**WHY IT IS OPEN** D-084's campaign is ruled and running in tranches. The
single biggest blocker to u4's 32-case stratum was the urgency band
definitions, now ratified.

**ATTACK** AC-6's grading law demands **100% on hard-invariant / emergency /
wrong-recipient / shield classes**, ≥95% macro, no stratum below 90%, Wilson
intervals + raw confusion matrices. **None of that is computable at n=47 with
36 strata empty.** Attack the *claim structure*: is there anywhere a floor is
reported as "held" when its stratum has zero cases? And attack the **ZERO
TOLERANCE cross-map**, which is explicitly the build's own judgment (see
V-F03).

**SOURCE** `packages/spine/tests/test_corpus.py:54-66` ·
~~`corpus_harness.py:186-201`~~ `corpus_harness.py`, `RATIFIED_STRATA` and
`RATIFIED_TOTAL` (CITE AMENDED 2026-09-02: the range now lands mid-table) ·
~~`fix_plan.md:626-643`~~ `fix_plan.md` D-084 · "printed BY NAME — the remaining distance is a number" ·
~~`:508-513`~~ `fix_plan.md` D-086 · "Count 40 → 47 of 824"
(CITES AMENDED 2026-09-02, ruling ②).

---

### V-D05 · CI HAS BEEN A SINGLE WITNESS SINCE AUG-14

**WHAT IT IS** Every `ai-code-gates` run since `8a3839d` (12:17Z Aug-14)
failed in 4 seconds, zero steps, no logs. GitHub's own annotation: *"The job
was not started because recent account payments have failed or your spending
limit needs to be increased."* **All of that day's landings (`c9f0232` →
`94846b2`) and everything after are verified by the LOCAL oracle only** —
each ran the full sharded suite green through the gated chain, so nothing
landed unverified, **but the independent runner has not re-witnessed a single
one.**

Also, and separately: this is the **second** billing episode; the first
(2026-08-12, ~19:40 IST) had every visible run failing in ~5s for the same
reason, and there was an earlier resolved instance on 2026-06-30.

**WHY IT IS OPEN** One click in GitHub Billing & plans. **The founder's, and
recorded as his without nagging.**

**ATTACK** The whole tree state since Aug-14 rests on **one runner, one
interpreter (3.14), one machine.** See V-O02 for the Python version split —
the local runner is *not* the one CI would run. Find a defect that is green on
3.14 and red on 3.12, or vice versa; the record already contains one
(`dataclasses.replace` raising different types), and it went undetected for
40 CI runs.

**SOURCE** `fix_plan.md:698-709` · `fix_plan.md:1473-1482` ·
`fix_plan.md:12205-12231`.

---

### V-D06 · THE E16.7 WITNESS IS UNVESTED, AND ITS TRIGGER IS READ THREE WAYS

**WHAT IT IS** E16.7(3) requires *"at first production deployment — the first
time Libration stands between a real person and harm — a named external human
witness … not the founder, not under the company's keys."* §18's table shows
that row **⚠ pre-trigger**. The constitution attaches a hard consequence:
**"a trigger passed unvested is a witness P0"** — and inside a campaign, a
P0 pauses the campaign.

**The trigger has been read three different ways across the record, and they
are not the same moment:**

1. **Shadow** — F-003's original trigger (~~`ARCHITECTURE.md:1857,1859`~~
   `ARCHITECTURE.md` §7 · The trust fabric, the activation table's *First real
   campus, shadow* and *First real send* rows — CITE AMENDED 2026-09-02: the lines
   now hold the KEK / dedicated-DB paragraph).
2. **The Phase-1 signing-key ceremony** — D-048.4 seated the *class* (a senior
   technical peer under NDA) *before* the ceremony, because the item-3
   second-control need arrives there.
3. **The first real member datum** — the two-gate deploy reading
   (`DEPLOY_RUNBOOK.md:20-50`), which says Gate A (fictional-data staging,
   production-grade infra, real spend, real TLS) **likely does not trigger it**.

**A live inconsistency, additionally:** ~~`ARCHITECTURE.md:1858`~~ `ARCHITECTURE.md`
§7's activation table, the *First paying institution* row (CITE AMENDED 2026-09-02) lists
*"Executor for `1_Truth/` named"* as owed at first paying institution with the
same P0 clause, while `3_Engineering.md` §18 still shows that row
`⚠ pre-trigger`. Consistent (the trigger has not fired), but both lines must
be read together.

**WHY IT IS OPEN** **The founder has not ruled the reading.** The runbook
surfaces it and explicitly does not decide it, and names the consequence: if
he rules the stricter reading, **the witness seat becomes item 0 of the
hands-list and everything below waits on it.**

**RULED 2026-08-20 (correction ratified 2026-08-29, BOOK DELTAS 2; the words
above stand as the record).** The founder confirmed the TWO-GATE reading by
selection in the fifth council of 2026-08-20: **Gate A — the fictional-data
staging deploy — needs no outside witness; Gate B — the real-data cutover —
vests E16.7(3)** — consistent with his same-day E9.3 ruling (*"this is for
later, when the company is actually touching lives"*). Vault
`1_Truth/decisions/2026-08-20-council-5-v122-mint-gateA-instruction-slot.md`
(`937dbb7`, ruling 3); `DEPLOY_RUNBOOK.md` carries it as the §0 append. The
ATTACK below now targets a ruling's substance, not its absence.

**ATTACK** This is the highest-leverage governance finding available. Argue
the stricter reading at full strength: a deploy is a deploy; the clause says
"first production deployment" *before* it explains itself; and the second
control exists precisely because a solo founder's first live system is when a
mistake is cheapest to make and hardest to see. If you can show a plausible
harm path from Gate A — real spend, real TLS, real DNS, a real AWS account
under one person's keys, with an unwitnessed sole operator — the reading is
wrong and the seat is owed now.

**SOURCE** `3_Engineering.md` E16.7 ~~(L573-575)~~, §18 ~~(L1789-1790)~~ (CITES
AMENDED 2026-09-02: both spans moved — E16.7(3) and the §18 Registry's three
⚠ pre-trigger rows are cited by section, and the Registry still shows the witness
row ⚠ pre-trigger) ·
~~`ARCHITECTURE.md:1857-1859`~~ `ARCHITECTURE.md` §7 · The trust fabric, the
activation table · `DEPLOY_RUNBOOK.md:20-55` (resolves as `sheets/DEPLOY_RUNBOOK.md`
and supports) ·
`DECISIONS.md` D-048.4 · Book IV F-P21, F-A05.

---

### V-D07 · THE UNTOUCHED 95% IS SILENCE, NOT A PASS

**WHAT IT IS** The vacuous-witness hunt mutated **~5% of tests, chosen by
covenant weight.** 71 of 74 hunts came back RED — the suite is genuinely
strong in the families that were probed. **The untouched families are named
in the report and are not evidence of anything.**

**WHY IT IS OPEN** Cost. The sweep was ~5% by deliberate choice.

**ATTACK** Pick a family the hunt did not touch and run the same discipline:
delete the exact production line a guard's own name claims to hold. **The
repo's own record contains one that survived a full oracle**: twelve triggers
downgraded `ENABLE ALWAYS` → `ENABLE` in migration 0006 and eleven others,
and **the FULL ORACLE returned GREEN** (~~`test_schema_immutability.py:229-240`~~
`test_schema_immutability.py::test_the_INSERT_ONLY_REFUSAL_SURVIVES_REPLICA_MODE`,
its docstring — CITE AMENDED 2026-09-02: the lines now hold the class SQL and
`ImmutableAtRest.setUpClass`).
That class is documented, not closed.

**SOURCE** ~~`fix_plan.md:1113-1116`~~ `fix_plan.md` C4-4 · "THE HONEST BOUNDARY: 71 of 74 hunts came back RED" ·
~~`test_schema_immutability.py:229-240`~~
`test_schema_immutability.py::test_the_INSERT_ONLY_REFUSAL_SURVIVES_REPLICA_MODE`
(CITES AMENDED 2026-09-02, ruling ②).

---

### V-D08 · THE TRIPWIRE LEXICON IS AN ENUMERABLE PHRASE LIST, IN TWO LANGUAGES

**WHAT IT IS** ~~`intake/tripwire.py:16`~~ `intake/tripwire.py`, `TRIPWIRE_VERSION`
(CITE AMENDED 2026-09-02: the constant now sits below its version history) —
`TRIPWIRE_VERSION = "v1.5"`, still, at HEAD. Its own
docstring: *"Gating leaks BY CONSTRUCTION: it covers the inflections listed
and no others, so this list is never 'done' — it widens at every touch, and a
cheap recall gain always beats carrying a known miss."* **English + Spanish
only.** The file records a real regression: deleting bare `"shooting"` to kill
"shooting a video" **silently killed recall on "there is a shooting in the
student union."**

**WHY IT IS OPEN** It is the deterministic floor beneath the model, and §5.1a
is explicit that *"the tripwire is one input, not the whole floor"* — there is
also an always-present affirmative "Is this an emergency?" control on every
intake surface, and a `stop_reason: refusal` routes **toward** the emergency
screen.

**ATTACK** The phrase list is readable from source. Construct emergency
reports that evade it in EN/ES ("someone's got a gun out", "he's firing",
"can't breathe in here"), and in any third language — **there is no
life-safety tripwire in any language but English and Spanish.** Then measure
what the compensating controls actually catch: does the affirmative control
render on every surface? Does the LEP-tier flooring work? Registry seed 25
commits to *"campus top-3 languages minimum"*.

**SOURCE** `packages/spine/intake/tripwire.py:16-37` ·
`ARCHITECTURE.md:276-278`.

**DRIVEN 2026-09-01 — CONFIRMED, SHARPENED (the record's D-02; ADJ-2 CD-5).**
`tripwire_hit` is False for `911 / SOS / EMERGENCY / URGENT / HELP` (v1.5) and
True only for lexicon stems; no self-harm and no sexual-violence category exists
anywhere accessible (the sealed corpus was not opened — the record's own caveat).
Ruled 2026-09-02 (ruling 9): both categories enter the taxonomy in a new
release, stems his to ratify. See §7's re-rank (new #2).

---

## §2 · THE FOUNDER'S OPEN QUEUE — rulings owed

*Nothing below is a defect. Each is a decision the machine refused to make.
Under Book VI §2 a finding that collides with one of these is a FORK filed for
him, not a defect — but the fact that it is open is itself attackable: several
of these have been open for weeks while the machine grew around them.*

---

### V-F01 · The two-gate deploy reading

See **V-D06**. Owed **before Gate A executes**. **RULED 2026-08-20
(correction ratified 2026-08-29): two-gate confirmed — see V-D06's dated
correction; council 5 ruling 3, vault `937dbb7`; the runbook's §0 append
carries it. No longer owed.**

### V-F02 · The 824-or-848 question

Two derived strata — `u6.clarify_under_danger` (12) and `u5.structural_skip`
(12) — were ruled into the machine **2026-08-14, after D-058 sealed the
allocation on 2026-07-28**, and are deliberately kept OUT of the 824. Fold
them per the expansion rule, or keep them out.
**ATTACK** Two zero-tolerance strata sit outside the headline number. Any
report quoting "824" is quoting a number that does not cover them.
**SOURCE** `corpus_harness.py:181-184` · `fix_plan.md:645-647`.

### V-F03 · The zero-tolerance cross-map is the build's own

`corpus_harness.py:194-201`, verbatim: *"**ZERO TOLERANCE, AND THE MAPPING IS
FLAGGED AS MINE.** … the merger ratified both halves without publishing the
cross-map between them. This is that cross-map, drawn by the accountable hand
… it is the one place in this file where a ratified word had to be pointed at
a ratified stratum by a judgment nobody has ruled. Flagged for his eye."*
AC-6 names classes by **RISK**; the corpus is per-**STEP**.
**ATTACK** Find a class AC-6 names at 100% whose mapped stratum is at zero, or
whose mapping is arguable.

### V-F04 · A structural-skip CAUSE WORD

All nine existing `cause` literals mean *failed* or *blocked*.
`not_dispatched` + `failure_kind` is the nearest honest pair, **not the right
word**. P-4 ruled the pair SUFFICIENT — and the ledger still names the word as
his. **SOURCE** `fix_plan.md:206-208` · `PROMPTS_RATIFICATION.md:1133-1153`.

### V-F05 · Whether an ABSTAINED U4 reads as "not in danger"

Today it does. **The house precedent points the other way** — `None` means
ASK A HUMAN, never *no*. P-3 ruled the narrow reading; the counter-argument is
still recorded as still-his in the ledger **after** the ruling.
**ATTACK** Either the banner is stale or the ruling is narrower than it reads.
Worth a finding either way. **SOURCE** `fix_plan.md:206-210` ·
`PROMPTS_RATIFICATION.md:1109-1127` · Book IV F-W16.

### V-F06 · Whether a human-act literal may EVER carry a machine actor

Today's line — invention refused, declaration folded — is **pinned by witness
4b until he rules**. `fold.py:45-59` carries it as `⚑ HIS, NOT MINE`.

### V-F07 · `claim.ratified` / `protect.obligation_discharged` — named human acts with no producer

Two literals in the closed taxonomy that nothing writes. The derivation tooth
**reds the day one is wired**. *"seating them here would assert law over a
payload shape nobody has specified."* **SOURCE** `store/fold.py:45-59`.

**CORRECTED 2026-08-28 (ratified, Thirteenth Council): SPLIT.**
`claim.ratified` now HAS its producer (`triage/ratify.py`, D-142 — the
ratify route's own docstring: *"THE FIRST HANDS THIS MACHINE HAS EVER
HAD ON A CARD"*), its founder-specified
payload shape (ruling ②), and its HUMAN seat — the tooth fired exactly as
this block predicted, and was answered. `protect.obligation_discharged`
remains as written: no producer, and the fold still reds the day one is
wired.

### V-F08 · The OVERFLOW branch's un-sealed re-admission

`0102_the_re_admission_gets_its_word.sql:77-102` — `⚑ A RE-ADMISSION THAT
OVERFLOWS SEALS NOTHING, AND THAT IS A FLAG, NOT A DESIGN.` Two lawful closes
named, neither invented: widen 0002's card-free namespaces, or seal inside the
drain's transaction that mints the card. **Pinned by a test that reds the day
it changes.**

### V-F09 · The quarantine's human sentences

Every HUMAN sentence on the quarantine card is the build's, listed in §11-A42
for his hand (`Quarantine.tsx:62-69` — `⚑ FLAGGED, NOT SMUGGLED`). Six
unratified sentences **on a destruction surface.**

**CORRECTED 2026-08-29 (ratified, BOOK DELTAS 3): THIS SWEEP CLOSED BEFORE THIS
BLOCK WAS WRITTEN — `A43-RAT 2026-08-15`, round 3, which ratified the card's
whole read and brought §11-A42's held list level with the file in the same act.**
All six carry his cite and are pinned by
`packages/spine/tests/test_console_panel_sentences.py` — `quarantine:count` ·
`ask:readmit` · `hold:readmit` · `readmit:wnote` · `quarantine:calm` ·
`readmit:noreport` — under four teeth (presence, cite shape, authority, bounded
totality), so a silent re-wording reds. Nothing on this surface is unratified.
**The live instance of this class MOVED:** the unswept build-authored sentences
are now Storm's nine (`Storm.tsx:37-48` — ~~`Storm.tsx:33-45`~~, CITE CORRECTED
2026-08-29: the edits of that same day moved the ⚑ block down, and the span is
now tightened to the nine sentences themselves rather than to the docstring's
closing `*/`) and the dispatcher lane's register
(`sheets/DISPATCH_LANE.md` §⚑) — two surfaces outside the guard's four, and both
still owed his reading. *(Ratified by the founder 2026-08-29 — "I give my word. Permission given." — on BOOK_DELTAS_3; applied by the build as his scribe, his ruling and this hand's keystrokes.)*

### V-F10 · A45 — all seven templates, eight flags, nine questions

**The sheet has not returned.** No `⚡ RETURNED AND FULLY RULED` header exists.
All 7 rows are `BUILD_AUTHORED` with NULL cites; F-A…F-H all outstanding;
Q1–Q9 all outstanding. **Consequence, by A45's own law 4 (stricter than
A44's): a shape he has not ruled sends NOTHING** — the card is refused at the
draft rather than getting the generic line it gets today.
**SOURCE** `A45_NOTICE_TEMPLATES.md` whole · `crucible/BOOK_IV` F-W26.

**CORRECTED 2026-08-29 (ratified, BOOK DELTAS 2): THE SHEET RETURNED —
`A45-RAT 2026-08-20`.** Migration
`0104_the_words_a_frightened_person_reads_are_his.sql:56-111` seats all seven
templates **`FOUNDER_RATIFIED`** (and `0106:118-174` seals the ruled v2
bodies, same cite; the v2 sheet is `A45_NOTICE_TEMPLATES_v2.md`). The refusal
law above did its work. Residue, whole: **the CDC human pass** (CDC ≥ 90,
owed to a human grader — F-A45-6) **+ his F-A45-8 fork**, unruled.

### V-F11 · A44's carried-open four

**F-A** the reporter sentence has no home yet (+ `Entry.tsx:50`'s minted
`withheld · ` prefix, build-authored, in no register, in a third file) ·
**F-B** §11-A28 (what the cap is and where it is read) and §11-A31's **layout**
half · **F-C** two sentences in no designed face — *"the case room's failure
sentence and its empty sentence are LOUDER than every sibling state on the
console"* · **F-D** §5.3's DRAFT WELL (see V-U01).
Plus A44's own docket: **§11-A32's five + the seventh fallback**
(*the switch was refused ({status})*, which A43's six-member fallback class
never measured).

### V-F12 · The `/escalations` unauthenticated person-data question + §11-A26 placement

Flagged in-code, decided nowhere. `/escalations` is **the one console read
that names a person** (`member_ref`), and it is now gated (R3) — but the
placement question and the broader posture stay his.

### V-F13 · γ-D2 — person-data vs loudness in logs

The P2-2 refusal logs `member_ref`s at ERROR — **the exact field C2-3 gated on
the wire now flows to an ungated log sink with no retention clock.** Cheap
alternative: log notice_id + count. *"The covenant wants the person visible;
pii-discipline wants person-data out of logs. His call."*

### V-F14 · The harmed person's clock

A harmed person's restore-reach task opens **ORDINARY** today (`high_need` is
False by construction in `mint_correction_audience`) — under R5's split clock
that means the **ALL-LAPSED (slower)** clock for confession tasks. Measured,
not ruled. *"If a harmed person should get the EARLIEST clock, say so and it
is one ruled line."*

### V-F15 · Restore-reach's seven flags

Still open in the queue, notably: **(2) a WIRE-REFUSED send is invisible to
restore-reach** — no accept → no clock → no task — *"the machine knows
instantly and tells no one"*; **(4) the high-need "page" is a MARK** — no
paging channel exists anywhere, measured; **(5)** a hard-failed SMS still
waits the full 30; **(7)** whose time is spent — an operator's (built) or the
person's.

### V-F16 · Q-36 — should a `phone_matched` verification tier exist?

Not ruled either way. Inbound SMS enters as `unverified` with the phone-match
as **provenance**. Recommendation on record: yes, **once Twilio signature
validation lands** — before that, no.

### V-F17 · Q-28 — bot-filtering's N, or stop counting

`fetch_count` is **NOT reach** until this is ruled. iOS/Google Messages fetch
link previews **on receipt**, before a human touches the screen. The inverse
is worse: a prefetch fills `first_fetched_at` for a high-need resident who
never looked, and a future unreached-escalation consumer **skips them**.
Recommendation on record: name N, or rule that the honest answer is to stop
counting.

**RULED 2026-08-07 — AND THIS BLOCK MISSED IT (correction ratified
2026-08-29, BOOK DELTAS 2).** The founder had ruled before this book sealed:
**suppress fetches within 10 SECONDS of dispatch** (the handset-prefetch
window), seeded as a `send_policy` row per the 0067 pattern; counting resumes
after the noise drains (`fix_plan.md` · *"Q-28 RULED"*, the 2026-08-07
rulings card). Implemented. ~~Residue, whole:
the D3-docket fast-DLR narrowing — suppression as built anchors on
`state='gateway_accepted'`…~~ **CORRECTED under his ⌁ 2026-08-29 (the
books door caught the ratified sheet itself stale): that narrowing was
CURED 2026-08-12 — 0089 (`the_accept_moment_stops_moving`) added
`accepted_at` as "the anchor Q-28's prefetch window measures from," and
the one counting path (`api/app.py`'s fetch route, whose own docstring
records the old anchor as measured and cured) anchors on it with no
state predicate. Residue, whole, as the code itself names it:
`fetch_count` is still NOT reach — a forwarded link counts a stranger's
open, and a prefetcher slower than the window counts as a person.**

### V-F18 · The F1 / F2 / A31 mechanical batch — FREEZES OPEN (D-087a)

Per D-087a, this batch **freezes open into Book V** rather than draining
before the crucible:

- **F1 · the volume leak, ~95% cured.** `evals/statespec_shards.py`'s sweep
  still lacks `-v` — **~178MB orphaned per green run, measured**, growing +4
  volumes per green run. The file is **CONSTITUTION-EMBEDDED**; the close is a
  **one-line `3_Engineering.md` amendment, verbatim-ready, HIS HAND.**
- **F2 · the drift guard pins COHERENCE, not AUTHORSHIP.** Editing sheet +
  module in one act is green. Adding the sheet to `check_pins`' CANONICAL list
  is one line — **his call, because it makes the sheet ceremony-bound.**
  **ATTACK: this is a real hole. A single actor who edits both the ratified
  sheet and the module that mirrors it, in one commit, passes the guard.** The
  guard proves the two agree; it does not prove either is his.
- **A31 · §11-A31's layout half.** The wording half closed at A44 after two
  months; **the layout half is explicitly open.**

**SOURCE** ~~`fix_plan.md:613-624`~~ `fix_plan.md` D-086 · "sweep still lacks `-v`" ·
~~`fix_plan.md:549-551`~~ `fix_plan.md` D-086 · "the drift guard pins COHERENCE not AUTHORSHIP" ·
~~`fix_plan.md:516-518`~~ `fix_plan.md` D-086 · "layout half explicitly open"
(CITES AMENDED 2026-09-02, ruling ②) · `A44_PANEL_SENTENCES_2.md:9-10` (resolves
and supports).

### V-F19 · The clock tells; it gives no lever (opened 2026-08-29, ratified)

**~~OPENED AS `V-F14`~~ — ID CORRECTED TO `V-F19` ON 2026-08-29
(`evals/records/door-the-road-walk-2026-08-29.md`, F-B1).** `V-F14` was already
taken by the live gap **V-F14 · The harmed person's clock** (now above, at its own
numeric place), and one address
cannot name two rows in the transfer corpus's own addressing scheme. The row was
also seated out of numeric order, between V-F08 and V-F09; it is moved here to its
numeric place after V-F18, its body preserved byte-for-byte. **Two banner cites
minted in the ledger the same day still read `V-F14` and mean THIS row.** They
are not corrected from here: the ledger is append-only, so that correction is
seated there by append, never by edit — and their line numbers are deliberately
not copied into this book, because a raw ledger line-number cite is the very
legacy shape `check_cites.py` ambers on sight.

**Opened by his ⌁ on BOOK DELTAS 3, 2026-08-29** — the residue his own R-1
ruling left standing, written here so the attacker finds it named rather than
hunting it.

The 4AM council of 2026-08-29 ruled R-1's fork "(a) the waiting-clock arm", and
it landed: `triaged` joined `escalation.py`'s `_CARD_WAITING_BASES`, so W14-4's
birth-age clock now reaches a narrow-recovered card and a named human is paged.
**The clock TELLS someone. It does not give them a lever.** Measured against
`packages/spine/statespec/model.py`: from unratified-`triaged` the only human
acts are `early_not_campus` and `merge`, and **both are gated on
`terminals_unblocked`, which requires `not stale_pending` — the very flag the
escalation this arm opens sets.** `operator_ratify`'s CAS begins one state
earlier (`triage_review`); `manual_route` begins one state later
(`routing_exception`). So a human paged about a real person's report can neither
carry it forward nor honestly close it until they first answer the clock — and
the resolve/re-open race is thirty seconds wide
(`escalation_one_open_per_kind` is partial on `resolved_at IS NULL`;
`BEAT_SECONDS = 30`).

**CURED THE SAME DAY, under the same ⌁:** `operator_ratify`'s guard widened to
`{TRIAGE_REVIEW, TRIAGED}` — the precedent `triage/ratify.py` already set when a
door caught the identical dead end for `early_not_campus`. `stale_pending` does
not gate `operator_ratify`, so the race dissolves: the human ratifies claims
they can read, the card leaves `triaged` on the next beat, its task closes.

**~~"the card leaves `triaged` on the next beat, its task closes"~~ — DATED
CORRECTION 2026-08-29 (`evals/records/door-the-road-walk-2026-08-29.md`, F-T3;
a door drove all three clauses).** The words above stand for the reason they
were right about the half they were right about, and are struck only where
execution proved them false. **ONE of the three clauses is true; TWO are not.**

- **TRUE — the carry-forward half.** `operator_ratify` is genuinely lawful from
  `triaged` (`packages/spine/statespec/model.py`'s `operator_ratify` guard,
  `s.base in (Base.TRIAGE_REVIEW, Base.TRIAGED)`; `packages/spine/triage/ratify.py`'s
  `_RATIFY_BASES = _lawful_bases("operator_ratify")`), and `stale_pending` does
  not gate it. A named human paged about a limbo card CAN now ratify it.
- **FALSE — "its task closes."** Nothing in the ratify path touches
  `spine.escalation_tasks` at all; `ratify.py` does not name the table once.
  The only writer that closes such a row is
  `escalation.resolve_stale_task` (`packages/spine/escalation.py`), which
  demands a named human AND a recorded reason, and clears the card's
  `stale_pending` only when its LAST open task closes.
- **FALSE — "leaves `triaged` on the next beat."** Leaving `triaged` runs
  through organ 6's calendar seam, which reports `unconfigured` on every campus
  — no campus calendar is wired anywhere in the tree. The repo's own witnesses
  say so — `packages/spine/tests/test_triage_exits.py`'s
  `test_the_organ_says_UNCONFIGURED_rather_than_a_QUIET_ZERO` and
  `test_an_UNRATIFIED_triaged_card_NEVER_OCCUPIES_the_window`. Cited by
  NAME, not by line: the line numbers first written here had already
  gone stale inside this correction before it was read once.

**CONSEQUENCE, STATED PLAINLY: the thirty-second resolve/re-open race above is
NOT dissolved — it is untouched for the CLOSING path.** The widen gave the
limbo card a lever; it did not give the human a way to close the clock, and it
did not move the card. Half of the dead end this row opened is still open.

**What remains open and is NOT cured here:** no console surface calls
`GET /api/console/stale`, and the page lane's arm 1 still sits below the
window gate — so a limbo card breaching at 10:00 tells nobody until after 18:00.
*(Ratified by the founder 2026-08-29 — "I give my word. Permission given." — on BOOK_DELTAS_3; applied by the build as his scribe, his ruling and this hand's keystrokes.)*

---

## §3 · THE UNBUILT — named, not built

---

### V-U01 · THE WIRE STILL CARRIES ONE LITERAL, WHATEVER THE NOTICE SAYS

> **✅ CLOSED 2026-08-20 — D-102 (PR #10, `0cef86b`): `_drive_queued` sources
> subject and body FROM THE SIGNED ARTIFACT, recomputes the hash at the wire
> or refuses, appends the per-person link outside the signed bytes; the
> founder-item literal is dead and a grep witness keeps it dead. The text
> below is kept as the record of the gap while it was open.**

**⚠ A CORRECTION THIS BOOK MAKES ABOUT ITSELF, BEFORE ANYTHING ELSE.** The
measurement that opened this arc — *"`spine.notices` has 13 columns and not one
is text a person reads"*, driven end to end against a live database on
2026-08-17 — **is now superseded.** Migration `0103` added
`template_release`, `template_id`, `template_slots` (`:357-359`), and
`notify/templates.py::render_body` renders them to the exact bytes a member
reads. **Cite the 13-column measurement as history, never as current state.**
It is left here rather than deleted because the stale-measurement class is one
this repo has paid for repeatedly (V-V10), and a gap list that quietly updates
itself is worth less than one that shows its own correction.

**WHAT IS STILL TRUE, and it is the half that matters.** The wire has **ONE
call site** (`notify/send.py:627-633`) and it still sends a literal:

> `Campus notice from your institution: {base}/n/{page_token}`

**`send.py` does not call `render_body`** (grepped). So the two consequences
stand unchanged:

- **A CRITICAL EVACUATION and a ROUTINE notice are BYTE-IDENTICAL on the
  wire.** The drawn evacuation copy has no path to a handset.
- **A CONFESSION is BYTE-IDENTICAL to the notice it corrects.**
  `harm_correction` selects the lineage, the cascade and the safety floor — it
  has **never touched the words.**

And the store cannot help, because **all seven templates are `BUILD_AUTHORED`
with NULL cites and `render_body` REFUSES them** — not warns, refuses (V-F10).
**(Corrected 2026-08-29, ratified: the sheet RETURNED — `A45-RAT 2026-08-20`;
0104 seats all seven `FOUNDER_RATIFIED`. See V-F10's dated correction.)**
The member's page still says, in its own voice, that the notice's content is
not published there. So: a named human signs, the machine reaches a real
person's phone, and **the person is told only THAT they were told something.**
The covenant's WHO and WHETHER are provable to the byte; **the WHAT still does
not reach anyone.**

**WHY IT IS OPEN** D-086 ruled the arc in three pieces. **Piece 1 (the
template store) has landed — with all seven templates unratified and
unsendable.** Pieces 2 (content into the binding, and `run_send` sourcing the
wire text from the same signed artifact) and 3 (the read + the well) are
unbuilt.

**ATTACK** Attack the *sequencing*: the system can sign, dispatch, prove, and
seal a notice whose content does not exist. Every proof property in §5.7 holds
over a notice with no words. Is that a coherent state for a covenant machine
to have been in for months? And attack the **draft well**: `CaseRoom.tsx:301`
says *"YOU APPROVE WHAT YOU ARE LOOKING AT"* while the operator looks at a
count, an owner, an expiry and a state.

**SOURCE** `fix_plan.md` D-086 · "(1) THE PRODUCER: RATIFIED TEMPLATES + THE RECORD'S" · `A45_NOTICE_TEMPLATES.md:53-80` ·
`A44_PANEL_SENTENCES_2.md:546-557` (F-D).

---

### V-U02 · A SIGNED NOTICE'S WORDS CAN MOVE UNDER ITS OWN SIGNATURE

> **✅ CLOSED 2026-08-20 — D-102 (PR #10, `0cef86b`): 0106's ENABLE ALWAYS
> trigger freezes the four content columns AND the approval pointer after
> approval (a re-point is refused as "a forged seal made of two real ones";
> clear-to-NULL stays the lawful invalidation); a fourth wire refusal (the
> belt) pins the artifact's content to the notice's own frozen columns. The
> door's ONE ACCEPTED RESIDUAL is the next entry, V-U02a. The text below is
> kept as the record of the gap while it was open.**

**WHAT IT IS** `notify/compose.py:30-43`, `⚑`, verbatim (current text, read at
this tip):
**Amended 2026-09-02 (ruling ②; door finding):** the cite above no longer resolves to that text — at HEAD `notify/compose.py:30-43` reads the D-086 *"THAT PARAGRAPH'S DEBT IS PAID — D-086 PIECE 2"* paragraph, and the quoted words *"HALF OF THAT PARAGRAPH"* occur nowhere in the file (grep, 0 hits); the passage that carried them is superseded by the module docstring's D-086 PIECE 2 note; the marked line above stands as his record of what was read at that tip.

> **⚑ HALF OF THAT PARAGRAPH IS NOW OUT OF DATE, AND THE HALF THAT MATTERS IS
> NOT.** As of 0103 and D-086 piece 1, `spine.notices` DOES carry content — as
> `(template_release, template_id, template_slots)` … **What has NOT changed
> is this module's artifact:** `rendering_artifact` still binds count, criteria
> trace and sample and NOT the content, so §5.6's *"any change to CONTENT after
> approval invalidates it"* still cannot break `artifact_hash`. That is D-086
> piece 2 … because `spine.notices` is UPDATE-able and **today nothing stops a
> signed notice's slots from moving under its own signature.**

**WHY IT IS OPEN** D-086 piece 2, ruled and unbuilt.

**ATTACK** **This is the highest-severity live finding in the notify
subsystem, and piece 1's landing made it sharper rather than softer.** Before
0103 the content did not exist, so the unenforceability was theoretical. Now
`template_slots` is a real, editable, member-facing surface **inside a signed
row**, and `artifact_hash` does not cover it. Drive it: sign a notice, UPDATE
its slots, confirm the signature still verifies, confirm nothing in the
approval chain notices. Then check whether the immutability-after-approval
rule D-086 piece 2 names exists anywhere yet. (It does not.)

**SOURCE** ~~`packages/spine/notify/compose.py:30-43`~~
`packages/spine/notify/compose.py`, module docstring, its flagged paragraph (CITE
AMENDED 2026-09-02: the lines resolve but the text moved on — at HEAD they read
*"THAT PARAGRAPH'S DEBT IS PAID — D-086 PIECE 2"*; the paragraph quoted above is
the pre-D-102 text, kept as the record) ·
~~`db/migrations/0103_*.sql:357-359`~~ `db/migrations/0103_*.sql`, the
`ALTER TABLE spine.notices ADD COLUMN template_release …` statement (CITE AMENDED
2026-09-02: the cited lines no longer hold it) ·
~~`fix_plan.md:372-378`~~ `fix_plan.md` D-086 · "(2) THE BINDING: CONTENT ENTERS THE SIGNED ARTIFACT"
(CITE AMENDED 2026-09-02, ruling ②).

---

### V-U02a · THE CARD-SCOPE GAP — AN AUDIENCE CAN BE SWAPPED UNDER BYTE-IDENTICAL CONTENT (OPEN)

**WHAT IT IS** Named by the piece-2 door at its CONFIRM (PR #10, verdict
in-body, 2026-08-20) and accepted as a residual, not cured: `spine.approvals`
is CARD-scoped (0006) while a notice is per-`audience_idx`. A trigger-
bypassing actor (DDL or superuser — outside every `ENABLE ALWAYS` guard's
model) re-pointing a signed notice between two notices whose FOUR content
fields are byte-identical can swap the sealed AUDIENCE pre-dispatch; the wire
bytes stay the signed bytes by construction, so what the operator read and
what the phone carries cannot differ — what moves is WHO receives it.

**WHY IT STAYED OPEN** The door's three measured reasons: the actor is
already past every at-rest guard and holds a strictly shorter path (direct
`delivery_projections` writes); a wire card-limb would not close intra-card
swaps (two approvals on the same card pass a card check); D-086 clause (2)'s
property holds inside the residual.

**THE HONEST CLOSE** `approvals` gains `notice_id` (or the composite FK) —
schema work with its own witnesses, docketed in fix_plan at D-102. Until then
the compensating guards stand: the hash seals every artifact; the belt pins
content; post-dispatch swaps are inert (audience materialized).

### V-U03 · THE DOUBT-EXPANSION CEILING CONSUMES NOTHING — AUDIENCE EXPANSION IS UNCAPPED

**WHAT IT IS** Two ratified §5.6 thresholds are declared-absent and consumed
by nothing. `criteria/people.py:786-798`:

- `NO_MAGNITUDE_SEEDS` — the B-2 living-audience guard that would consume it
  *"is §5.5 machinery and is **unbuilt**"*. (GROUNDWORK §7d row 6: >5% or >25
  members parks.)
- `NO_DOUBT_EXPANSION_CEILING` — *"nothing in this engine measures an
  expansion against a tenant population; §5.6 states the ceiling as a check on
  the RESOLVED SET before send, and that machinery is **unbuilt**"*.
  (GROUNDWORK §7d row 9: **10% of tenant population**.)

Confirmed at the consumer: `notify/draft.py:165-166` and `:8`.

**WHY IT IS OPEN** Unbuilt by declaration; the absences are **sealed as
self-describing declarations** so an immutable row can never claim they were
consumed.

**ATTACK** **§5.6's stated guarantee is that "campus-wide reach is never
reachable by rule composition alone." Today nothing enforces it.** Construct a
graph release where a doubt margin composes to the whole campus and confirm
nothing parks it. Then check the near-miss the record already documents:
~~`expand.py:465-477`~~ `expand.py::expand` (CITE AMENDED 2026-09-02: the lines now hold the `Expansion(...)` return; the comment moved) — *"THIS IS NOT §5.6's 'DOUBT-EXPANSION CEILING' …
Under the law's name they …"* — an unrelated cap was almost filed under the
ratified ceiling's name.

**SOURCE** `packages/spine/criteria/people.py:786-798` ·
`packages/spine/notify/draft.py:8`, `:165-166` ·
~~`packages/spine/criteria/expand.py:465-477`~~ `packages/spine/criteria/expand.py::expand`,
the comment opening *THIS IS NOT §5.6's "DOUBT-EXPANSION CEILING"* (CITE AMENDED
2026-09-02; the other three resolve and support).

---

### V-U04 · DESTROYED MEMBER REPORTS SIT IN A TABLE WITH THREE WRITERS AND — UNTIL C4-3 — ZERO READERS

**WHAT IT IS** `0100_the_overflow_column_learns_the_founders_sms.sql:64-87`
carries a `§11-CLASS FLAG`: *"Measured 2026-08-14: `spine.staging_quarantine`
has exactly **THREE WRITERS** … and **ZERO READERS** — no query, no view, no
console projection, no API route anywhere in `packages/` or `web/` reads it …
So **destroyed-but-recoverable member reports sit in a table no surface can
open.**"* And: they were *"filed under 'queue row names no usable
source_channel' — a reason that is **FALSE about every one of them**."*

C4-3 built the read surface and the human re-admit. **The migration's flag
text was not updated**, and two residuals remain: the OVERFLOW branch seals
nothing (V-F08), and `0101`'s own flag records what it costs: *"the sealed
chain will show a `report.received` whose actor is the REPORTER, and **nothing
in the chain will say a named operator chose to put it back**"* — cured for the
normal path by `quarantine.readmitted` (C5-7), open on the overflow path.

**WHY IT IS OPEN** Partly cured; the residuals are ruled or flagged.

**ATTACK** The live P1 that produced this was real: **a member's emergency
report — *"There is smoke in the east stairwell"* — was destroyed**, the
surface told the person *"received"*, and it never landed. Attack whether the
cure is total: are there other paths where a report commits and its seal
quarantines, or vice versa? The record contains one such class already (an
`intake.py` reporter default passing **whitespace** as truthy, so a member's
report would COMMIT while its `report.received` seal quarantined **forever**).

**SOURCE** `db/migrations/0100_*.sql:64-87` · `0101_*.sql:51-70` ·
~~`fix_plan.md:1040-1087`~~ `fix_plan.md` C4-4 · "There is smoke in the east stairwell" ·
~~`fix_plan.md:281-294`~~ `fix_plan.md` D-082 · "passes WHITESPACE (truthy), and both intake surfaces accept"
(CITES AMENDED 2026-09-02, ruling ②; the two migration cites resolve and support).

**DRIVEN 2026-09-01 — CONFIRMED, GRAVER (the record's D-01; ADJ-2 F-01).** The
class this block names has a second, wholly-lost path: at role `spine_app` the
opportunistic drain inside `submit_report` raises `InsufficientPrivilege 42501`
before the arrival persists and the whole transaction rolls back — deltas
`reports 0 / overflow 0 / quarantine 0`; `test_access_matrix` asserts
`DELETE=False` and passes green. Latent today (ships as superuser); arms on the
Gate-A `spine_app` swap. See §7's re-rank (new #1).

---

### V-U05 · NO PAGER IS WIRED ANYWHERE

**WHAT IT IS** `store/fold.py:102-115`, `⚑`, verbatim: *"This docstring used
to claim reconciliation, and the F5 door measured that no path exists:
`paged_at` stays NULL (**no pager is wired to this process**) … a
fold-quarantined row is PRESERVED and VISIBLE and terminal at the surface: an
operator can read it and judge it, **and has no act to perform on it**."*
**Amended 2026-09-02 (ruling ②; door finding):** the cite above no longer resolves to that text — at HEAD `store/fold.py:102-115` holds the fold's event-literal list; the reconciliation docstring lives in `store/fold.py::fold_staging`, which now strikes *"no pager is wired to this process"* and reads *"THE PAGER WIRE LANDED 2026-08-28"* (the SUPERSEDED IN PART note below); the marked line above stands as his record of what was read at that tip.
Independently: restore-reach flag (4) — *"the high-need 'page' is a MARK (no
paging channel exists anywhere — measured; §8.4 promises honest visibility,
never a pretended NOC)."*

**SUPERSEDED IN PART AT THE SOURCE — annotated 2026-09-02 (ruling ②).** The quoted
docstring has since struck its own clause: at HEAD `packages/spine/store/fold.py::fold_staging`'s
docstring strikes *"`paged_at` stays NULL (no pager is wired to this process)"* and
continues *"THE PAGER WIRE LANDED 2026-08-28 (the page lane, `paging.py`, under his
rulings)"* — and keeps the other half: *"a named human still has no act to perform
ON it"*; the re-staging route stays owed. The record's D-23 (door-upheld 2026-09-01)
bounds the cure: the page lane's outbound half is *"a row + a seal on
`channel='seam'`, no channel behind it"*. See §7's re-rank (new #4).

**WHY IT IS OPEN** OWED, named. The reconciliation path — the pager wire plus
a route by which a named human can re-stage a refused human-act row with its
actor supplied — is docketed with **who may attribute an act after the fact
named as a ruling.**

**ATTACK** Every "and pages" in the architecture is currently a mark on a row.
Enumerate them and check which surfaces claim otherwise.

**SOURCE** ~~`packages/spine/store/fold.py:102-115`~~
`packages/spine/store/fold.py::fold_staging`, docstring (CITE AMENDED 2026-09-02:
the span now holds the fold's event-literal list) ·
~~`fix_plan.md:10993-10995`~~ `fix_plan.md` § *Queue (E19.5)* · *RESTORE-REACH'S
SEVEN FLAGS (2026-08-12)*, flag (4) (CITE AMENDED 2026-09-02: the passage lives in
the ledger's Queue section inside no banner, so it takes no D-anchor and
`check_cites.py` does not see it)
· ~~`fix_plan.md:303-309`~~ `fix_plan.md` D-082 · "who may attribute an act after the fact".

---

### V-U06 · `outcome_ambiguous` PERSONS NEVER GET A CLOCK OR A HUMAN

**WHAT IT IS** `notify/restore_reach.py:63-68`, verbatim: *"`outcome_ambiguous`
is deliberately NOT dead (canon resends on ambiguity); a person whose only row
is ambiguous **has no accept moment and so no clock** — **that gap is the
wire-refusal gap one state over, it is NOT ruled, and it is flagged rather
than cured here.**"*

And beside it, `:55-62`: *"**the ratified SMS 30-minute window now governs no
reachable row.** … The 30 stays ratified and stays read (a missing row still
refuses); it simply has nothing left to time."*

**WHY IT IS OPEN** Unruled.

**ATTACK** The last inch is the covenant's sharpest promise. Two classes of
person fall out of it silently: a wire-refused send (V-F15 flag 2) and an
ambiguous outcome. Drive both and show what a named human sees. (Answer:
nothing.)

**SOURCE** `packages/spine/notify/restore_reach.py:55-68`.

**DRIVEN 2026-09-01 — CONFIRMED (the record's D-15; ADJ-2 CD-4).**
`outcome_ambiguous` is a terminal with edges in and none out; `mark_ambiguous` has
no heartbeat caller (`worker.py` says so). Ruled 2026-09-02 (ruling 4): its
`older_than_seconds` is one of the two numbers he sets once a provider's timeouts
are known. See §7's re-rank (new #4).

---

### V-U07 · SEC-5 IS OPEN, AND THE PRIORITY ORDER CONCENTRATES THE ATTACK

**WHAT IT IS** `intake/damper.py:31-41`, verbatim: *"**SEC-5 REMAINS OPEN.**
The law's rate-limit clause names two targets: `unverified` intake AND
**safety-desk handoff issuance**. Only the first is damped here. The §5.8
handoff is unbuilt … leg 5's priority ordering CONCENTRATES that attack: a
flood seeded with emergency words drains first and becomes handoffs first."*

**WHY IT IS OPEN** The handoff is unbuilt.

**ATTACK** **Seed a flood with tripwire words and you are fast-tracked to the
human desk.** This is the most directly exploitable design property found in
the sweep. Combine with V-D08: the lexicon is enumerable from source.

**SOURCE** `packages/spine/intake/damper.py:31-41`.

**DRIVEN 2026-09-01 — CONFIRMED at HEAD (the record's D-04; ADJ-2 SF-2).** Through
the shipped `drain_tick`: a sustained tripwire-seeded flood starved a genuine
`normal` report 0 of 12 windows; an identical-volume normal-worded flood drained
it at window 0 — `_CLAIM_SQL` orders by priority, then age. Ruled 2026-09-02
(ruling 3): age-bounding the claim query is in the front-door lane. See §7's
re-rank (new #3).

---

### V-U08 · UNBOUNDED QUEUE GROWTH, KNOWN AND UNALARMED

**WHAT IT IS** `damper.py:43-49`: *"the backlog clears only while arrivals stay
UNDER the cap. Above it the queue grows without bound and the surface's 'it
will be picked up' stops being true — that threshold is precisely what leg 4's
Registry-seeded alarm exists to catch … Until the founder ratifies the number,
the age is observable and the condition is written down; it is not pretended
away."* Legs 1 (content-keyed near-dup throttle) and 4 (queue-age alarm) are
both unbuilt; the seed is parked as **Q-6**.

**ATTACK** Sustained arrivals above the cap. The surface tells a person *"it
will be picked up."*

**SOURCE** `packages/spine/intake/damper.py:43-67`.

---

### V-U09 · The other unbuilt, in one list

Each is named-and-not-built in the source or in canon. None is hidden.

| Item | Where | Note |
|---|---|---|
| **Perception** | `ARCHITECTURE.md:83-84,1860` | schema headroom only; a founder gate |
| **All §5.10 H-seams** | `ARCHITECTURE.md:1466-1589` | H-8 federation NOT built · H-10 actuation defined, never activated · H-13 `agent_work_order` defined, never activated · H-15/H-17 reserved/dormant |
| **The assignment recommendation engine** | `ARCHITECTURE.md:351-352` | "recorded, not built" |
| **The `notice-within-policy` template rung** | `ARCHITECTURE.md:737-743` | "designed for, not enabled" |
| **Auto-merge (U5), U6 template automation, U1 disposition automation** | `ARCHITECTURE.md:262-263,258` | all "later ladder rung" |
| **Per-person rate limiting on reports** | `ARCHITECTURE.md:206-209` | "its machinery is not yet built" — deliberate |
| **The witnessed checkpoint log** | `ARCHITECTURE.md:1140-1147` | a **Phase-3 activation constraint**; mechanism unselected. **X-5's honest limit: this store is split-view-resistant only across holders who compare checkpoints** |
| **The Judge-Agent charter** | `ARCHITECTURE.md:1860` | "written before any person-judging feature" |
| **§5.5 step 2's doubt DECISION** | `criteria/people.py:68,112` | "step 2 is unbuilt, so this marks and does not act" |
| **The production migration runner** | `Dockerfile:106-114` | "a separate, gated release act **that does not exist yet**" — there is no `db/` in the image |
| **The per-card export** | `fix_plan.md:3861-3866` | needs a Merkle consistency proof that does not exist |
| **A standing container/disk reaper** | `fix_plan.md:946-950` | Docker's VM disk silently reached **740 GB** on one session's test containers; the gate watched the code and nothing watched the machine |
| **`uses_route` / `uses_service`** | `fix_plan.md:5618-5619` | two ratified edge types received by NOTHING |
| **TRV-1's reconciler** | `fix_plan.md:648-650` | a law with a function and no production caller |
| **E10.6's SEE half** | `fix_plan.md:6481-6482` | *"the commit said the promise 'is enforced' — only REVOCABLE is"* |
| **The intake worker at Gate A** | `DEPLOY_RUNBOOK.md:348` | deferred; *"required the day real intake arrives"* |
| ⌁2026-08-28 **The assignment lane** | `escalation.py` + the rewritten F-W21 sentinel | was *"writer + ack sweep unbuilt"* — **EXECUTED R-2 the same day** (`evals/records/door-r2-the-assignment-lane-2026-08-28.md`): both acts seal in-transaction under the humans' own names; the ack sweep is the escalation organ's third arm. Its first production caller landed 2026-08-29 with **the dispatcher lane** (#64, `evals/records/door-dispatch-lane-2026-08-29.md`), beside **the page lane** (#62, `evals/records/door-page-lane-2026-08-28.md`); ~~still open: **the assignment-axis fork** — in research by his order, 2026-08-29~~ — **RULED B the same night (2026-08-29 ~05:00): the two literals STAY SUB-MACHINE EVENTS** (fix_plan ⟢THE AXIS RULED — no ratified guard reads assignment; staleness already blocks every terminal through `stale_pending`; the sealed chain backfills, so deferral is free); the sentinel stands as the mapping-gap witness |
| ⌁2026-08-28 **Seed #16's correction lane** | M2 banner | its policy row withheld until its sweep exists — a row nothing reads is a half-handshake |
| ⌁2026-08-28 **The calendar seam** | `worker.py` (the D-094-ratified organ) | was *"the campus-calendar gate is modeled, unwired"* — **EXECUTED R-3 the same day** (`evals/records/door-r3-the-campus-window-2026-08-28.md`): the window assembles FIRST and feeds BOTH organs; every silent failure made a loud refusal |
| ⌁2026-08-28 **Screen 2** | console | was *"the second screen unfetched"* — **EXECUTED R-4 the same day** (`evals/records/door-r4-screen-2-storm-2026-08-28.md`): fetched |
| ⌁2026-08-28 **Abort-discarded frames** | `client.py:634,668` + 0117 header | a hard-timeout's visibly-crossed deltas are not in H5's estimate |
| ⌁2026-08-28 **Deep-SET-list scoping residual** | `test_tenancy_guard` bound statement | named blind spot; no live instance |
| ⌁2026-08-28 **`contact_attempted` retry cadence + floor-4 clock member** | §5.8's own src + M5a banner | one attempt ships under the "Auto-attempt" re-scope; the cadence and clock are OWED |
| ⌁2026-08-28 **Per-engagement deflection dedup** | `app.py` advance comment | owed the day a reengage performer lands |
| ⌁2026-08-28 **Pre-M5a engaged cards** | `app.py` advance comment | heal only on a re-confirmed render — no backfill |
| ⌁2026-08-28 **The wire-tier decision** | `GATE_A_REVIEW_SHEET.md` | at Gate A, on corrected numbers (≈$1,060–1,230/mo business-hours) |

---

## §4 · THE MEASURED HOLES — known and not cured

---

### V-M01 · The $200/mo spend ceiling has a documented bypass

`understand/spend.py:54-58`: *"**The one escape, FLAGGED not built:** the
trigger fires on UPDATE, so a **DELETE + re-INSERT would reset the row to
version 1 with new rates**. `send_policy` has no insert-only covenant (unlike
`spine.releases`), and adding one is a schema act with its own door."*
**ATTACK** Combine with the fact that the ceiling assumes **one paying
campus** (`0080:40`, docketed). And with `_month_window` (`spend.py:65-77`),
whose tz-awareness check is an `assert` — **which vanishes under `python -O`**,
silently mis-bucketing month boundaries.

**ANNOTATED 2026-08-28 (ratified): the escape stands; a blindness this
block never listed is CLOSED.** The row now speaks as **version 3**
(0117: $200 the founder's twice over — card 7 and the re-affirmation —
with a MANDATORY Gate-B re-ratification inside the word). The
DELETE+re-INSERT escape above is **unchanged-open** (`send_policy` still
has no insert-only covenant), and the `python -O` caveat stands. What DID
close: the abort-path $0.00 undercount (H5, `door-m4-the-purse`) — every
terminated call now seals flagged best-available tokens, so the meter
prices the storm it exists for.

### V-M02 · A bcrypt-skip timing oracle, scoped rather than fixed

~~`api/session.py:548-559`~~ `api/session.py::login`, its docstring's *ANTI-ORACLE*
paragraph (CITE AMENDED 2026-09-02: the lines now hold `LoginIn` / `WhoAmI`; the
text moved, and at HEAD continues past the flag with *"IT DID NOT, AND THE SHAPE IS
WHY"* — the SSO crossing did not reintroduce the oracle): *"`crypt()` runs only for a row that already matched
handle+active, so an **unknown handle skips bcrypt and answers ~6-10ms
faster**: the *latency* still distinguishes a real seat from a phantom … which
is why the fix is this honest scope + the flag (§11) rather than constant-work
bolted onto a doomed path. **THE FLAG THE CUTOVER MUST CARRY: SSO must not
reintroduce a skip-work-on-unknown-subject timing oracle.**"*

### V-M03 · Any tenant-less session can read AND WRITE global freeze episodes

`db/apply_harness.py:115-133` (CITE WIDENED 2026-09-02: the *"ONE exception"*
sentence sits in the same `#:` block just past the range, immediately above
`GLOBAL_EPISODE_POLICY`; the INSERT sentence is inside it): the fail-closed law *"no context sees NOTHING"*
has **exactly ONE exception in the system: a connection that has set no tenant
can read the GLOBAL episodes, and write them."* And: *"this policy lets ANY
campus's session INSERT a tenant-NULL episode — a platform-freeze record
naming whoever it likes."*
**ATTACK** Freeze-log forgery across tenants, on the record of the gravest
switch in the system.

**DRIVEN 2026-09-01 — CONFIRMED, WIDENED (the record's D-32; ADJ-1 X-1(iii-a) and
(iii-b)).** An INSERT of a global, tenant-NULL, year-3026, `actor='FORGED'` frozen
row SUCCEEDS; `posture.read_send_posture` then shows it OVER a genuine 2026 throw,
and UPDATE/DELETE/TRUNCATE are all refused, so it is permanent — ADJ-1's words:
*"Corrupts the DISPLAY rail, not the fence"*. A second, independent surface one
row over: an unattributed UPDATE of the blast-radius cap / campus window / AI
spend ceiling, because 0083's attribution triggers are scoped
`WHEN policy_key='global_send_freeze'`. Both role-independent; both survive the
`spine_app` swap. See §7's re-rank (new #5).

### V-M04 · The one console read that names a person runs unbound by RLS

`console/escalation_read.py:57-58`: *"The application connects as `postgres` —
`rolsuper`/`rolbypassrls` — so RLS does not bind and the
`WHERE tenant_id = %s` is the whole belt."*
**ATTACK** A missing predicate on **any** statement in this module is a
cross-tenant person-data leak with no second belt. The cross-tenant witness
exists (F1's cure seeds a genuine second campus, "Rival College"), but it
covers this module — sweep the siblings.

**SUPERSEDED IN PART, 2026-08-28 (ratified, M3 `door-m3-the-floor`).**
The siblings WERE swept: the 12-statement unscoped census is closed, and
tooth two (`test_tenancy_guard`) holds the class at zero mechanically —
every SQL constant, both FORCE-RLS schemas, exemption list EMPTY. The
second belt now EXISTS and is PROVEN: `spine_app` (0116, NOLOGIN
NOSUPERUSER NOBYPASSRLS) — the wrong campus reads ZERO rows live in the
apply harness. **Still true, and the ATTACK survives it:** today's
connection remains the bypassing one; the swap to `spine_app` is Gate A's
§II hands-list act (LOGIN + password, the founder's).

### V-M05 · The card export is not aggregate-only

`console/escalation_read.py:80-82`: *"the export among them is NOT
aggregate-only — its verbatim payloads can carry refs; its route flags it and
the founder's queue carries the question."* It is now gated behind
`require_operator` (C2-3), and the E10.6 affected-person path stays a **future
lawful door** — *"the gate must never become the reason a harmed person cannot
see their own case."*

### V-M06 · FX-7's onset arithmetic is OPEN

The 5-second degraded promise. **Mechanism ② is cured; arithmetic ① is not.**
Measured, breaker CLOSED: a healthy U1 at 1.0s then blackhole = **5.114s**; at
2.0s = **6.102s**. The floor breaks at any healthy-U1 latency above **~0.9s**
— and §5.1 budgets a step at 10s-p95, so *"a one-second U1 is not adversarial,
it is ordinary."* And **AC-5's literal scenario is worse**: measured that way
the onset card takes **9.097s**, because the healthy period's own banked
successes hold the breaker shut. **"The card AC-5's last sentence exists to
protect is the one that waits longest."**
**Cure needed:** an onset-sensitive breaker trigger (consecutive failures
beside the rolling rate) **or a per-card deadline** — three rounds at 4s is
12s against a 5s promise.
**SOURCE** `DECISIONS.md` D-082.

**CURED — annotated 2026-09-02 (ruling ②).** Not a drive: the row's own source
says so — `DECISIONS.md`, *"FX-7 / D-082 — CLOSED BY MEASUREMENT (2026-08-26,
D-135): the per-card deadline lands"*: `BUDGETS["card_landing_seconds"] = 4.5`,
derived from AC-5's 5.0s floor; the tripwire that asserted the defect measured the
healthy-to-blackhole transition at 4.53s and inverted into the fix's standing
witness. Not re-driven here. The words above stand as the record while it was open;
§7's old row 13 takes no rank.

### V-M07 · Stranded cards have no reaper

`understand/pipeline.py:1100-1108`: a dirty prompt built in round 2 or 3
raises mid-pass and **strands the card in `understanding`** — off its start
state, **absent from the §5.1a floor queue**. Docketed as the third door's
P2-1. And separately, §5.7's own sentence names a **reaper and a dead-letter**
that do not exist: *"a stuck claim is a notification that silently never goes
out."*

**NARROWED 2026-08-28 (ratified, M2 `door-m2-the-clock`).** The
waiting-card clock now times `received` / `triage_review` /
`routing_exception` — the quiet-forever class for THOSE bases ends in a
visible escalation that blocks closure until a named human answers.
**Still open, exactly as written above:** the mid-pass strand into
`understanding` is NOT among the clock's bases, and §5.7's reaper and
dead-letter remain unbuilt.

### V-M08 · Confession throughput is one at a time, globally, with an unbounded wait

`notify/confession.py:590` — `ponytail:` *"ONE COARSE LOCK — every in-process
confession serialises"*; `:921` — *"this WAITS (`pg_advisory_lock`), it does
not TRY"*.

### V-M09 · O(chain) memory per ledger read

`console/ledger.py:96` — `ponytail:` *"the whole tenant chain, in memory, per
ledger read."* Unbounded as the chain grows.

### V-M10 · An edge naming no relation is followed regardless of filter

`criteria/expand.py:257-259` — the C5-9 ruling's implementation. It is
**deliberate** and inclusion-biased, and it is an audience over-inclusion
vector.
**ATTACK** Construct a release where unnamed adjacency composes widely, and
combine with V-U03 (no ceiling). This is the pair.

### V-M11 · The freshness law's other half

`member_contacts` still permits `as_of > mirrored_at`; 0072 built only the
`now()` half of 0050's freshness law. Docketed to the next migration.

### V-M12 · A dead duplicate of `assert_active_card`, deliberately not removed

`people.py:350-353` — annotated, docketed, **left in place**: *"deleting a
production line is not a test-hardening arc's to make — owed its own arc +
door."*

### V-M13 · The anti-locating CHECK-violation leak

Measured 2026-08-05: a `CheckViolation` on `spine.memberships` surfaces
`DETAIL: Failing row contains (…, AB1234, aspen-hall-3F, residence, …)` in
**both** the psycopg client error **and the PostgreSQL server log** — the
person↔place pair §5.5 forbids, assembled in a log line outside the guarded
engine. **The pair is INHERENT to the mirror table, so no schema change
removes it.** The lawful cure is a guarded writer, and **there is no Python
writer to these tables today** — so building the sanitizer now would be a
mechanism with no consumer.

---

## §5 · THE VERIFICATION GAPS — where the proof is thinner than it reads

---

### V-V01 · Four test functions with no assertion node at all

AST-verified:

| file:line | test | verdict |
|---|---|---|
| `test_assignment.py:156` | `test_A_DEADLINE_ALREADY_PAST_AT_ASSIGNMENT_TIME_IS_LAWFUL` | **genuinely vacuous-shaped** — two bare `self._assign(...)` calls; passes iff nothing raises. **If `_assign` ever silently no-ops, this is green forever.** |
| `test_schema_immutability.py:209` | `test_the_PROBE_ACTUALLY_EXERCISES_THE_LAW_AND_NOT_A_DEAD_SESSION` | deliberate — it *is* the anti-vacuity discriminator. Note the irony: **the anti-vacuity test is itself assertion-free.** |
| `test_freeze.py:157` | `test_a_bare_sql_flip_without_a_named_human_is_REFUSED` | real; assertions live in a helper, AST-invisible |
| `test_console_design.py:737` | `test_no_console_act_commits_on_an_INLINED_setTimeout_literal` | real; `self.fail(...)` in a loop, AST-invisible |

### V-V02 · Test-count density anomalies

`test_full_loop_rehearsal.py` — **1 test / 881 lines.** `test_walk_join.py` —
**1 test / 359 lines.** `test_migrations.py` — 10 / 1,581. `test_living_loop.py`
— 14 / 1,778. `test_console_panel_sentences.py` — 9 / 844.
**ATTACK** A single monolithic witness that walks an entire loop is a great
integration test and a terrible isolation test. Mutate one production line
inside the walk and see whether the failure names it.

### V-V03 · The gate cannot prove tests RAN

`run_evals.py` reports `✓ pass` from a subprocess **exit code**, and
`python3 -m unittest discover` **exits 0 when it discovers ZERO tests** — so a
broken discovery path would read GREEN. Nothing is wrong today; **the gate
simply cannot prove tests ran.** The cure home is the gate command itself,
which is **anchor-branch** (rides the constitution's embedded §22 block).

### V-V04 · Runtime-bound tests are invisible to every source scan

`evals/statespec_shards.py:181-183` — `setattr(cls, "test_x", fn)` and
`type("D", (TestCase,), {...})` bind a runnable at RUNTIME; *"no source
analysis will ever see it — the DISCLOSED ceiling, not a half-guard."*
Mirrored at `test_suite_integrity.py:23,148,167,351`.
**ATTACK** **An adversarial contributor can hide a deleted test behind a
runtime binding.** Try it.

### V-V05 · Two test-count numbers nobody reconciles

`evals/run_evals.py:56-59` claims *"the same 968 tests."* The tree contains
**1,479 `def test_` functions** across **89 files**. The delta is
parameterized/loop-driven cases and class-level skips — **and nobody
reconciles the two numbers anywhere.**

### V-V06 · The reader-role denial is never exercised

`console/queue.py:340-352`: the denial *"(a superuser may assume any role), so
nothing exercises it."* Mirrored at `test_console.py:157,203,224` —
*"read_queue is resting on an assumption nothing states."*

### V-V07 · A 12-trigger immutability downgrade left the FULL ORACLE GREEN

~~`test_schema_immutability.py:229-240`~~
`test_schema_immutability.py::test_the_INSERT_ONLY_REFUSAL_SURVIVES_REPLICA_MODE`,
its docstring (CITE AMENDED 2026-09-02: the text moved), verbatim: *"RED-first (2026-08-14): with
`ALTER TABLE spine.impact_snapshots ENABLE ALWAYS TRIGGER …` changed to
`ENABLE TRIGGER …` in 0006 — and the same for eleven more triggers — the FULL
ORACLE returned GREEN."* C4-4's .sql sweep cured this by deriving the flag
from `pg_trigger` rather than a list. **The class is documented; the
sweeps then RESTED by ruling.**
**Still silence, named and not swept:** grants (2 of 439), views (0 of 8),
generated columns (0 of 3), **104 unmutated CHECKs.**

### V-V08 · The web surface's own honest ceilings

`web/src/a11y.test.tsx:194-227` — jsdom cannot measure layout, so **REFLOW is
owed**, and *"an assertion here would pass forever and mean nothing."* **Eight
operator tasks are listed as owed** because jsdom cannot verify them.
`Quarantine.test.tsx:199` / `Escalations.test.tsx:139` — *"a surface where
EVERY row were loud would pass a stuck-true just as …"*

### V-V09 · The corpus harness's own guards were shaped like their author

`corpus_harness.py:383-389`: *"**BOTH OF THESE WERE ADDED BECAUSE THE GOLDEN
CASE WAS CARRYING THE DEFECT EACH ONE NAMES, AND THE FIRST VERSION OF THIS
HARNESS WOULD NOT HAVE CAUGHT EITHER.** … A guard that inspects only the
artifacts written after it is a guard shaped like its author's blind spot."*
And `:66-73`: **"NO STALENESS GUARD HERE, AND NONE IS PRETENDED."**

### V-V10 · A refusal message went stale, silently, and shipped

`corpus_harness.py:52-63`: the `Unconfigured` message *"denied that any such
builder existed in `packages/`, and went on denying it after the omnibus
sitting had ratified nine texts."* **Precedent: refusal text in this repo goes
stale silently.**
**ATTACK** Sweep every refusal message for a claim about the tree's state. The
repo has a count-controlled walk for one such class; it does not have one for
all of them.

---

## §6 · THE OPERATIONAL GAPS

---

### V-O01 · CI FAILS OPEN ON A MISSING GATE — the highest-value target in the config

~~`evals/run_evals.py:159-161`~~ (CITE DEAD 2026-09-02: those lines now sit inside
`GATE_CHECK_WAIVERS`; the block below is the PRE-AMENDMENT text, which occurs 0×
in the file at HEAD — kept as the record) — was, verbatim:

```python
        except FileNotFoundError:
            print(f"  ⚠ command not found — NOT counted as a pass (wire this up): {cmd}")
            continue
```

**It does not set `ok = False`.** If *all* gates vanish, the `executed == 0`
guard catches it. But **if one of three gates disappears — a renamed file, a
moved script — the oracle still prints GREEN.**

**ATTACK** Rename `db/apply_harness.py` in a branch. Watch the gate go green
with two gates instead of three. Then check whether anything downstream — a
commit message, a digest, a report — would have said so.

**FALSE AT HEAD — CORRECTED 2026-09-02 (ruling ②; the record's D-39, driven by
ADJ-3 against `82c1059`).** `evals/run_evals.py::run_command_list` was amended
2026-08-19 — its own comment: *"AMENDED 2026-08-19 by the founder's written
amendment (v1.21). This branch used to `continue` WITHOUT touching `ok`"*; ledger
`fix_plan.md` D-091 · "v1.21 IS LAW" — and the `except FileNotFoundError:` branch
now sets `ok = False` and prints *"command not found — a missing gate is a
FAILURE, not a skip"*, returning `(False, 0)`; ADJ-3 drove it live. The ATTACK
above, run today, goes RED. The row this block fed (§7 #1) is struck in place and
takes no rank in §7's re-rank. The words above stand as the record of the gap
while it was open (measured against itself by the first office,
`audits/2026-08-03_monthly.md`, per the same comment; cured 2026-08-19).

### V-O02 · `web/` has ZERO CI coverage

No `npm test`, no `npm ci`, no `tsc` anywhere in `run_evals.py`, the workflow,
or `loop.sh`. **Six vitest suites** — `a11y.test.tsx`, `CaseRoom.test.tsx`,
`ConsoleShell.test.tsx`, `Escalations.test.tsx`, `Ledger.test.tsx`,
`Quarantine.test.tsx` — **never run on any PR.** The only typecheck of `web/`
is inside the Docker build, which CI never builds.

**Recorded as a founder item since 2026-08-11:** *"the web-gate row (wiring
`npm --prefix web test` into GATES is a gate-definition change — his call)."*

**FALSE AT HEAD — CORRECTED 2026-09-02 (ruling ②).** Not a drive of 2026-09-01:
the sealed workflow `.github/workflows/ai-code-gates.yml` now carries a
`web-tests` job — *"console witnesses (vitest)"*: `npm ci`, then `npx vitest run`
in `web/`, its result judged by `success-condition` — wired 2026-08-29 under the
Ninth Council's ruling 2; the job's own comment names *"the crucible manifest's
V-O02"* and records *"226 tests across 9 files, 24.3s, all green"* measured at
wiring (ledger: `fix_plan.md` D-128 · "a web-tests CI job in the sealed
workflow"). Six suites were six on 2026-08-18; the workflow's measured count is
nine files. The Docker-build typecheck sentence above is not re-checked here.
The words above stand as the record of the gap while it was open.

### V-O03 · Six GATE_CHECKS are unwired placeholders — two of them safety-class

`run_evals.py:82-90` — `notice-invariants` · `judgment-invariants` ·
`action-plane-typed` · **`policy-floors`** ("the 4 ratified floors fail closed
(E5.3)") · **`pii-lint`** ("no person-data in prompts, logs, or agent memory")
· `exit-drill`. Each value is literal prose in angle brackets. They hit the
`FileNotFoundError` branch above and **warn forever.**

**Note honestly:** `pii-lint`'s *runtime* half **is** built — a guard at the
pipeline's call boundary, witnessed in the statespec suite — because wiring the
oracle stub is a **canon edit, the founder's hand**, exactly like the 1800s
cap. The stub is the ceremony, not the mechanism. **But `policy-floors` has no
equivalent.**

### V-O04 · `CASES` is empty — the entire Layer-2 behavioural scoring layer

`run_evals.py:97-99`. `PASS_THRESHOLD = 1.0` over an empty list returns `True`
(`run_cases():206-207`).

### V-O05 · Python version divergence, self-disclosed

`Dockerfile:52-54`: *"3.14 — the interpreter the witnesses ran (dev measured
3.14.3). The declared floor is `>=3.12` … and CI installs 3.12 at this tip."*
**The witnesses ran 3.14; CI proves 3.12; production ships 3.14. No gate
closes this.** The record already contains one defect that lived in exactly
this gap for 40 CI runs (V-D05).

**Also recorded as his:** *"CI installs Python 3.12 while the image pins 3.14 —
the workflow is DRIFT-GUARDED canon (materialized from `3_Engineering.md`), so
moving CI to match is HIS HAND."*

### V-O06 · Dependency pins live in three places; only two are guarded

Dockerfile ↔ `pyproject.toml` is guarded
(`test_health_seam.py::test_the_Dockerfiles_pins_MATCH_the_declared_dependencies`).
**The workflow's copy at `ai-code-gates.yml:33-35` is guarded by nothing** —
and it carries a fifth dep (`httpx==0.28.1`) the Dockerfile deliberately omits.

### V-O07 · `loop.sh` swallows failures and commits anyway

`loop.sh:78` — `printf '%s\n' "$PROMPT_TEXT" | $AGENT_CMD || true`: unquoted
`$AGENT_CMD` (word-split; an injection surface via env) and `|| true` swallows
every agent failure. `:70-71` — `git add -A` + auto-commit every iteration;
with `set -uo pipefail` (**no `-e`**), a failing iteration still commits.
`:26-27` — *"Token budgets **cannot be metered tool-agnostically from bash**"*;
`MAX_WALL_SECS` defaults to **0** (unbounded).

### V-O08 · No Postgres service container; Docker-in-runner is a single point of failure

`db-apply` and `spine-statespec` both need Docker on the runner.
`run_evals.py:71-74` discloses it: *"A daemon-down machine reads an honest RED;
CI's runners carry docker natively."* No fallback. And `MAX_SHARDS = 16` with
CI's `ubuntu-latest` at 4 cores means **the measured "291s at 6 workers"
number does not describe CI.**

### V-O09 · The advisory review job does nothing

`ai-code-gates.yml:47-70` — `needs: gates`, PR-only, and its body is **three
`echo` statements.** `:65`: *"Wire your reviewer agent here; keep it ADVISORY
until you trust the signal."* **The job always passes green.**

### V-O10 · Branch protection's required check is absent

`required_status_checks` is **ABSENT** and the effective-rules read returned
`[]`. Classic protection exists (enforce_admins · linear history ·
force-pushes and deletions blocked). The required check
(`success-condition (the oracle)`) *"remains the founder's ~1-minute settings
act, parked as `fix_plan.md` Q-2."* The workflow header comment
(`ai-code-gates.yml:4`) is aspirational, not enforced.

### V-O11 · Two accessibility defects shipped, both flagged

- `console-tokens.css:60-68` — `FLAGGED for the founder`: a hardcoded
  `rgba(16,18,20,.72)` makes dark ink compute to **1.08:1 — INVISIBLE.** The
  string it hides is *"signs R. Okafor · reason required · sealed"* — **the
  accountability line naming who signs.** Its sibling **is** cured at L268,
  which is the evidence this was an oversight.
- `console-tokens.css:110-117` — **2.66:1, under AA, on the word "SANDBOX"
  itself — the non-production marker.**

### V-O12 · 81 of 107 operator words render as raw machine literals

`web/src/lexicon.ts:36-48`: the map is TOTAL over every word the six
registries admit (**107 keys**). **Eighty-one are null.** He drew eight words
and ratified eighteen more; *"the eighty-one that remain have no surface yet."*
**76% of the operator vocabulary is unsentenced.**

### V-O13 · Deploy: only two of the console router's reads are gated

`escalation_read.py:76-80`: *"one of the TWO gated reads on the console router
(the export joined under C2-3); **the sibling reads stay open per the declared
T0 posture**."* §6's deferred SSO is still deferred for the aggregates
(`console_api.py:51`, `:163`, `:465`; `notice_read.py:81`).

### V-O14 · Deploy items still owed at Gate A

From the runbook's own open list: the OIDC posture (which IdP the pilot campus
names) · whether the intake worker runs · the TSA signer (*"until named, beats
fold without anchoring — lawful at Gate A only"*) · the two per-MTok rates
(P-8 seated them as measurement; **the rates themselves are still owed**) ·
`BEAT_SECONDS = 30` is an **unratified knob** · Node 26 build-stage pin is
unruled.

---

## §7 · THE MOST EXPLOITABLE, RANKED

*If the crucible has one pass, spend it here. Ranked by the product of
severity and how quickly a probe would settle it.*

| # | Target | Why | Where |
|---|---|---|---|
| 1 | ~~**CI fails open on a missing gate**~~ **FALSE AT HEAD** — amended 2026-08-19 (v1.21): `evals/run_evals.py::run_command_list` sets `ok = False` on a missing gate (the record's D-39, 2026-09-02) | ~~rename one file → GREEN~~ rename one file → RED | V-O01 |
| 2 | **A signed notice's words can move under its signature** | §5.6's core invariant is unenforceable | V-U02 |
| 3 | **Member reports destroyed under a reason false about them** | the live P1's class; check the cure is total | V-U04 |
| 4 | **The doubt-expansion ceiling consumes nothing** | audience expansion is uncapped; pair with V-M10 | V-U03 |
| 5 | **Tripwire-seeded floods are prioritized to the human desk** | SEC-5, directly exploitable | V-U07 |
| 6 | **47/824 corpus, `grade_live` never run** | no model-quality evidence exists at all | V-D04, V-D01 |
| 7 | **Any tenant-less session can write global freeze episodes** | forgery on the gravest switch | V-M03 |
| 8 | **The tripwire lexicon is enumerable and EN/ES only** | life-safety recall | V-D08 |
| 9 | **`web/` has zero CI coverage** | six suites never run | V-O02 |
| 10 | **The two-gate witness reading — RULED 2026-08-20** (was *"unruled"*; council 5 ruling 3, vault `937dbb7`; runbook §0 append) | attack the ruling's substance, not its absence | V-D06 |
| 11 | **Timing oracle at the seat, scoped not fixed** | and the SSO cutover must not reintroduce it | V-M02 |
| 12 | **No pager anywhere; `outcome_ambiguous` gets no clock** | the last inch has two silent exits | V-U05, V-U06 |
| 13 | **FX-7's onset arithmetic** | a 5s promise that measures 9.097s in AC-5's own scenario | V-M06 |
| 14 | **The 95% the vacuous hunt never touched** | one instance already survived a full green oracle | V-D07, V-V07 |
| 15 | **F2 — the drift guard pins coherence, not authorship** | one actor editing both sides passes | V-F18 |

**Re-ranked 2026-09-02 against the eleven drives of 2026-09-01 (ruling ②).**

*The founder's ruling ② (`exchange/THE_BLIND_INVESTIGATION_2026-09-01.md` §3):
re-rank this table against what the eleven drives found and repair the dead cites
(D-39); then the crucible may stamp `CRUCIBLE_TIP`. The table above is his record
and stands as written, row 1's annotation excepted. "The eleven drives" here means
the eleven labelled verdict paragraphs of
`exchange/blind-investigation-2026-09-01/phase3-verdicts.md` § ADJ-3 (F-16 · F-17 ·
F-18 · X-4 · RM-1 · V-O01 · DEADCITE CLASS · F-15 · F-45 · F-47 · F-48; the
INTERLOCK is their synthesis, not a drive) — of which exactly ONE, V-O01, touches
a row of this table; the rest touch the record and its instruments, and the
DEADCITE CLASS touches this book's own cites, repaired the same day by
strike-and-amend in each cited block. The rows below are therefore also read
against the record's confirmed docket (`THE_BLIND_INVESTIGATION_2026-09-01.md`
§2, D-01…D-61 — every D-number cited below is a DRIVEN verdict there) and
against this book's own dated corrections and cited sources at HEAD. THE RANK
RULE is the book's own product — severity × how quickly a probe settles it — with
the inputs stated per row: (i) severity on §0.4's scale, taken from the record's
own verdict words where a drive exists and from the row's original text where
none does; (ii) probe speed — DRIVEN (settled 2026-09-01; the recipe is in the
record) outranks any estimate; (iii) driven rows sit in the record's own §2
order, which that record declares ranked by cost at the wire; (iv) a row no drive
and no dated correction touched keeps its original inputs and its original order
among its untouched siblings; (v) a row whose target is FALSE AT HEAD or CURED
has no severity and takes no rank — kept, struck, so the record shows it.*

| new # | old # | Target | Standing at HEAD (who says so) | Inputs → rank |
|---|---|---|---|---|
| 1 | 3 | **Member reports destroyed under a reason false about them** | **CONFIRMED, GRAVER (D-01, driven; ADJ-2 F-01)** — the class re-driven: at role `spine_app` the opportunistic drain's `DELETE` raises `InsufficientPrivilege 42501` before the arrival persists and a post-flood submit is WHOLLY LOST (deltas `reports 0 / overflow 0 / quarantine 0`); `test_access_matrix` asserts `DELETE=False` and passes — the record's words: *"the instrument certifies the defect"*. Latent today (ships as superuser); arms on the Gate-A `spine_app` swap. V-U04's own residue (V-F08; 0101's flag) stands. | severity P0 (the record: *"P0 at Gate A"*; person-risk) · DRIVEN · record order 1st of the five driven → **1** |
| 2 | 8 | **The tripwire lexicon is enumerable and EN/ES only** | **CONFIRMED, SHARPENED (D-02, driven; ADJ-2 CD-5)** — `tripwire_hit` is False for `911 / SOS / EMERGENCY / URGENT / HELP` (v1.5); no self-harm and no sexual-violence category exists anywhere accessible (the sealed corpus was not opened — the record's own caveat). RULED 2026-09-02 (`exchange/RULINGS_2026-09-02.md` ruling 9): both categories enter the taxonomy in a new release, stems his to ratify — ruled, not landed. | severity P0 (person-risk; the record: *"a campus-safety intake that cannot name the two gravest personal emergencies"*) · DRIVEN · record order 2nd → **2** |
| 3 | 5 | **Tripwire-seeded floods are prioritized to the human desk** | **CONFIRMED at HEAD (D-04, driven; ADJ-2 SF-2)** — through the shipped `drain_tick`, a sustained tripwire-seeded flood starved a genuine `normal` report 0 of 12 windows; an identical-volume normal-worded flood drained it at window 0; `_CLAIM_SQL` orders by priority, then age. RULED 2026-09-02 (ruling 3): age-bounding the claim query is fourth in the front-door lane. | severity P0 (person-risk: a genuine report starved by construction) · DRIVEN · record order 3rd → **3** |
| 4 | 12 | **No pager anywhere; `outcome_ambiguous` gets no clock** | **CONFIRMED for the `outcome_ambiguous` half (D-15, driven; ADJ-2 CD-4)** — a terminal with edges in and none out; `mark_ambiguous` has no heartbeat caller. **NARROWED for the pager half:** the page lane landed 2026-08-28 — `packages/spine/store/fold.py`'s own docstring now strikes *"no pager is wired to this process"* and reads *"THE PAGER WIRE LANDED 2026-08-28"* (V-U09's rows dated 2026-08-28; V-U05 annotated in place) — but D-23 (door-upheld) finds its outbound half *"a row + a seal on `channel='seam'`, no channel behind it"*, and the re-staging route stays owed. | severity P0 (person-risk; the record: *"drops a person with no task, no page, no clock"*) · DRIVEN · record order 4th → **4** |
| 5 | 7 | **Any tenant-less session can write global freeze episodes** | **CONFIRMED, WIDENED (D-32, driven; ADJ-1 X-1(iii-a) and (iii-b))** — a global, tenant-NULL, year-3026, `actor='FORGED'` frozen row INSERTs, outranks a genuine 2026 throw in `posture.read_send_posture`, and UPDATE/DELETE/TRUNCATE cannot remove it; and a SECOND, independent surface: an unattributed UPDATE of the blast-radius cap / campus window / AI spend ceiling (0083's triggers scoped `WHEN policy_key='global_send_freeze'`). Both role-independent; both survive the `spine_app` swap. V-M03 annotated in place. | severity P1 (record integrity — ADJ-1: *"Corrupts the DISPLAY rail, not the fence"*; a committed verdict misread, not person-risk) · DRIVEN · record order 5th (Seam 3) → **5** |
| 6 | 4 | **The doubt-expansion ceiling consumes nothing** | OPEN — untouched by the drives; the cited declarations stand at HEAD (`criteria/people.py`'s `NO_DOUBT_EXPANSION_CEILING`, read 2026-09-02). | inputs unchanged (§5.6's guarantee unenforced; a fast probe) · first of the untouched → **6** |
| 7 | 6 | **~~47/824~~ corpus, `grade_live` never run** | OPEN — untouched by the drives. The number is superseded by this book's own dated corrections in V-D04 (48; then 62 authored / 40 counting), and at HEAD the pin reads `AUTHORED_AGAINST_824 = 157` · `CASES_ON_DISK = 179` (`packages/spine/tests/test_corpus.py`, grep 2026-09-02 — the pin's own count, not re-derived here). `corpus_harness.py::grade_live` still raises `Unconfigured` without the key: V-D01 stands. | inputs unchanged (no model-quality evidence; a slow probe — it needs the key) · untouched order kept → **7** |
| 8 | 10 | **The two-gate witness reading — RULED 2026-08-20** | RULED (V-D06's dated correction; council 5 ruling 3, vault `937dbb7`) — untouched by the drives; attack the ruling's substance. | inputs unchanged · untouched order kept → **8** |
| 9 | 11 | **Timing oracle at the seat, scoped not fixed** | OPEN, NARROWED at the source — untouched by the drives; `packages/spine/api/session.py::login`'s docstring still carries the ~6-10ms bcrypt skip on the password path, and now answers the flag's SSO half: *"IT DID NOT, AND THE SHAPE IS WHY"* (the SSO crossing does no per-subject work before a validated token). | inputs unchanged (at T0 the three handles are published behind the SANDBOX marker — the source's own scoping) · untouched order kept → **9** |
| 10 | 14 | **The 95% the vacuous hunt never touched** | OPEN — untouched by the drives as such; the record's §2 is itself a fresh sweep of undriven families (79 door-upheld items), which is the probe this row asked for, and the class it names — a witness satisfied by something other than the property it names — recurs there (D-01's `test_access_matrix`). | inputs unchanged · untouched order kept → **10** |
| 11 | 15 | **F2 — the drift guard pins coherence, not authorship** | OPEN — untouched by the drives; a sibling of the same class was driven: D-36 (F-15), *"APPEND-ONLY IS UNGUARDED"* — an in-place rewrite of any sealed banner passes every machine gate. | inputs unchanged · untouched order kept → **11** |
| — | 1 | ~~CI fails open on a missing gate~~ | **FALSE AT HEAD (D-39; ADJ-3 V-O01, driven `(False, 0)`)** — amended 2026-08-19 (v1.21): `evals/run_evals.py::run_command_list` sets `ok = False` and prints *"a missing gate is a FAILURE, not a skip"*. | no severity (the claim is false) → **unranked** |
| — | 2 | ~~A signed notice's words can move under its signature~~ | **CURED** — this book's own V-U02 banner: ✅ CLOSED 2026-08-20, D-102 (PR #10, `0cef86b`); `notify/compose.py`'s flagged paragraph now reads *"THAT PARAGRAPH'S DEBT IS PAID — D-086 PIECE 2"*. Untouched by the drives. The accepted residual is V-U02a — a trigger-bypassing DDL/superuser actor can swap the AUDIENCE, not the words — OPEN, and not what this row names. | no severity for the row as written → **unranked**; V-U02a is not promoted here: no drive touched it |
| — | 9 | ~~`web/` has zero CI coverage~~ | **FALSE AT HEAD** — not a drive: the sealed workflow `.github/workflows/ai-code-gates.yml` carries a `web-tests` job (*"console witnesses (vitest)"*: `npm ci` + `npx vitest run` in `web/`, judged by `success-condition`), wired 2026-08-29; its own comment names *"the crucible manifest's V-O02"*; ledger `fix_plan.md` D-128 · "a web-tests CI job in the sealed workflow". V-O02 annotated in place. | no severity (the claim is false) → **unranked** |
| — | 13 | ~~FX-7's onset arithmetic~~ | **CURED** — not a drive: the row's own source, `DECISIONS.md`, carries *"FX-7 / D-082 — CLOSED BY MEASUREMENT (2026-08-26, D-135): the per-card deadline lands"* (`BUDGETS["card_landing_seconds"] = 4.5`; the tripwire measured 4.53s and inverted into the standing witness). V-M06 annotated in place. | no severity → **unranked** |

Five rows CONFIRMED by a driven verdict, six untouched and kept in their order,
two FALSE AT HEAD and two CURED — fifteen. What the eleven drives and the record
found that this table never carried is NOT added here — a re-rank is not a
re-authoring — and stands in the record's §2 for the crucible to read beside this
table: D-12 (the loop has no ending), D-36 (append-only is unguarded), D-37 (the
CI/production oracle split, driven to a safety inversion on local interpreters —
*"not the literal image/runner"*, the record's own caveat), D-33…D-35 (the
anchor and the quotes instrument). The old table's `Where` cites were checked
one by one the same day: every `path:line` in the eighteen cited blocks that
resolved to moved text is ~~struck and re-cited by symbol or section~~ struck and re-cited by symbol or section, or — where the line carries his flag mark (V-U02's and V-U05's WHAT IT IS lines) — left byte-identical as his record and amended beneath (door finding, 2026-09-02), and every
`fix_plan.md:N` there is re-anchored to §0.1's banner-and-phrase form or, where
no banner holds the passage, to the ledger section that does.

---

## §8 · COUNTS

| Section | Items |
|---|---|
| §1 · Doubts | 8 |
| §2 · Founder's open queue | 18 |
| §3 · Unbuilt (named blocks + the table) | 8 + 16 |
| §4 · Measured holes | 13 |
| §5 · Verification gaps | 10 |
| §6 · Operational gaps | 14 |
| **Total distinct gaps** | **87** |

**Zero `TODO`/`FIXME`/`XXX`/`HACK` markers exist in the tree.** Every gap
above was found by reading prose the builders wrote about their own work.

**The claim this book makes, and that the crucible should try hardest to
break: there is no class of defect in this system that is not disclosed
somewhere in its own source.** If that is false, say so first — it is a
larger finding than anything on this list.

---

## ~~§7~~ §9 · THE CLAIM ABOVE WAS TESTED BEFORE THE CRUCIBLE, AND IT BROKE

*Renumbered 2026-09-02 (ruling ②; the record's D-39): seated after §8 · COUNTS on
2026-08-21 under a second §7, this section gave the book two sections of one
number; it is §9 by its position, §§1–6 and §8 do not move, and no cross-reference
to it as §7 existed at HEAD (grepped the same day).*

*Added 2026-08-21, at the close of the thirteen-commit re-door docket
(`evals/records/redoor-wave{1,2,3,4}-2026-08-21.md`). This section exists
because the sentence above was the most attackable thing in this book, so the
build attacked it first rather than leaving it for a foreign lineage to
collect.*

**THIRTEEN LANDED COMMITS THAT HAD SHIPPED WITHOUT AN INDEPENDENT DOOR WERE
GIVEN ONE, AFTER THE FACT, ON FROZEN TREES.** Thirteen refusals. In every one
the machinery was sound and every named sabotage bit its own witness — but the
defects the doors found were **not disclosed anywhere in the source**, and that
is the claim's undoing. Five examples, each measured, each live on `main` the
morning it was found:

1. **The lexicon's authority check was a substring test.** The guard that made
   `A43-RAT` mean anything asserted only that a sentence appeared *somewhere in*
   its cited drawing line, so `report.received → 'critical'` — a fragment of a
   real line — passed 13/13 and would have rendered on the ledger's human-voice
   headline wearing the founder's authority. Nothing in the file said so.
2. **The immutable-at-rest class was guarded by a FLOOR, not a set.** `>= 18`
   against 23 tables meant the two tables the commit called its gravest finding
   could both lose their triggers with the whole suite green.
3. **The vocabulary guards read a FRAGMENT of the constraint.** They extracted
   words from `ARRAY[...]`, so a widening spelled `OR col = 'x'` outside the
   array was invisible — and a report really did seal with a tier neither
   intake nor damper knows, under a green gate.
4. **`grade_live` would have graded the mind against a prompt with no report in
   it.** The seam minted a bare card and never seated the case's report; the
   witness that forbade this asserted the word "REPORT" appeared in the prompt,
   which U1's own instruction prose satisfies. One founder key away from
   emitting an AC-6 number for a mind shown nothing.
5. **An address was a lawful place-name.** `graph_nodes.node_id`'s only law was
   printable ASCII, so `mallory.witness@example.edu` could be a building: it
   rendered into the campus list the mind is shown, the model echoed it back,
   membership passed it, and it reached `route_card` as a sealed claim.

**WHAT THE CLAIM SHOULD HAVE SAID, AND WHAT IS TRUE INSTEAD.** This system
discloses its **known** gaps with unusual honesty — that part survived and this
book is the evidence. What it does not do, and could not, is disclose the
defects its builders did not know they had. **The undisclosed class has a
shape, and it is the same shape thirteen times: the RECORD and the WITNESS
claiming more than the tree can carry.** Not one of the thirteen refusals was a
broken machine. Every one was a sentence — a docstring, a commit message, a
guard's own name — asserting a property the code did not have, with a witness
too weak to notice. Twice the *cure's own witness* could not see the defect it
was named for, and a door had to say so.

**THE CRUCIBLE SHOULD READ THIS AS AN INVITATION, NOT A CONFESSION.** The
thirteen were the commits whose disclosures said no fresh door had read them.
That set is now empty. The interesting question — the one a foreign lineage is
better placed to answer than the hand that wrote the code — is whether the same
class survives in the commits that *did* get a door: whether a witness that a
door approved is nonetheless satisfied by something other than the property it
names. Every re-door in this docket found at least one. There is no reason to
believe the doored commits are different in kind.

**And the standing count below is now understated.** These thirteen produced
findings that are cured, docketed or open at `main`; the cured ones are in the
fix_plan record (D-108 through D-111), the open ones are the six forks in Book
IV §F-M16 and the P3 docket. This book's §§1-6 were written before that work
and have not been renumbered around it.

