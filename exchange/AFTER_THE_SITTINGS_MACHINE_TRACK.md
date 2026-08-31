# AFTER THE SITTINGS — the machine track, readied

**REPORT-ONLY. BUILD_AUTHORED EVIDENCE, NOT CANON.** Written under AGENTS.md
law 3 by a delegated hand with no write access outside `exchange/`. Nothing
here is applied, landed, or ratified; the accountable hand adjudicates.

**Scope.** `sheets/THE_ROAD_SITTINGS.md:42` names four machine-track items
after the three sittings. This paper readies three of them — the waiver
measure-rows, the corpus leg, the verifier publication. BOOK_DELTAS_2 is
another hand's and is untouched here.

**Measured against tip `339ed29`** ("the 4AM council executed", 2026-08-29),
working tree re-read at **2026-08-29 11:42 IST**.

**⟢ A RACE, DISCLOSED FIRST BECAUSE IT CHANGES PART A.** Between this hand's
first read (~11:31) and its second (11:42), **another hand executed the
batched §22 ceremony in this same working tree** — `evals/run_evals.py`,
`3_Engineering.md`, `.github/workflows/ai-code-gates.yml` and
`evals/check_pins.py` all moved, uncommitted. Part A was written against the
pre-ceremony tree and is **corrected in place to the 11:42 state**, with §A.7
recording what the ceremony actually did and this hand's independent
verification of it. Nothing in Parts B or C is affected.

---

# PART A · THE WAIVER MEASURE-ROWS

## A.0 · What "readying a measure-row" is

It is not a new invention. It is the standing requirement of **D-128 ruling 2**
(`fix_plan.md:14869-14873`), which defines the maximal ceremony as one re-seal
covering Q11's waiver retirement, the web-tests CI job, and

> "every waived `GATE_CHECKS` row whose surface is **MEASURED ready** before he
> sits."

Six rows are declared in `evals/run_evals.py:111-138`; before tonight three of
them carried a founder-dated waiver in `GATE_CHECK_WAIVERS` (`:144-175`; the
sealed source is the EXECUTABLE block in `3_Engineering.md:1074-1136`). A
waiver's text is a
**dated claim about the tree** — "no adverse-judgment surface exists", "NO
command asserts the four as a set", "there is no deployment". Every oracle run
prints those sentences. So before the founder sits down to a ceremony, each
waived row gets **re-measured against the current tip**, and the measurement —
payable / still true — is written down beside the row. That written pair is the
measure-row. `sheets/CEREMONY_DIFFS.md:69-79` (§1C) is the previous instance,
measured 2026-08-26; three build arcs have landed since.

**Why it matters, in the sheet's own words** (`sheets/THE_ROAD_SITTINGS.md:26`):
a waiver whose stated reason has gone false "prints a falsified sentence on
every oracle run." The measure-row is the thing that catches that.

**How it connects to the §22 ceremony** (being specced by another hand — not
specced here): the ceremony is the founder's keystroke act that edits the
sealed EXECUTABLE block and re-seals. The measure-rows are its **input pack**:
they tell him which rows are payable tonight, which honestly stand, and what
each edit's justifying measurement is at the moment he makes it. This paper
stops at the pack; the procedure is `CEREMONY_DIFFS.md` §3's.

## A.1 · Row 1 — `policy-floors` — was PAYABLE; **RETIRED at 11:42**

| field | measurement |
|---|---|
| waiver's claim | "NO command asserts the four failing closed as a set" — the 2026-08-19 amendment-1 text, at `evals/run_evals.py:147` **as of tip `339ed29`** (the bytes are gone from the working tree; `git show 339ed29:evals/run_evals.py` still carries them) |
| status | **FALSE — the debt is paid.** `packages/spine/tests/test_policy_floors.py` exists (36,369 bytes, dated 2026-08-25); `test_the_FOUR_fail_closed_AS_A_SET` drives all four probes in one test and asserts probe-set == declared-floor-set |
| how long false | since 2026-08-23 (`sheets/THE_ROAD_SITTINGS.md:26`) |
| ruling | **PROCEED** — THE 4AM COUNCIL, 2026-08-29 (`fix_plan.md:16325-16326`) |
| **state at 11:42** | **EXECUTED.** `evals/run_evals.py:131` now reads `("policy-floors", "python3 -m unittest packages.spine.tests.test_policy_floors")` and the label is **gone from `GATE_CHECK_WAIVERS`** — two waived labels remain, `judgment-invariants` and `exit-drill` (verified by parsing both literals; see §A.7) |
| unverified here | the command's own green. `test_policy_floors.py:204-205` needs `SPINE_DATABASE_URL` / a live PostgreSQL; **no postgres is running on this machine**, so this hand did not re-run it and does not assert it passes. The last recorded green is D-121's landing. **It should be run before this lands** — the row now EXECUTES on every oracle run |

## A.2 · Row 2 — `judgment-invariants` — **STILL TRUE; NOT PAYABLE**

| field | measurement |
|---|---|
| waiver's claim | "No adverse-judgment surface exists in this repo yet: no authority-citation field, no bounds-check, no appeal path, and §18 still records the Judge-Agent charter as owed" (`run_evals.py:145-151`) |
| what would falsify it | a built surface that renders a **durable adverse judgment about a person** — E6.2/E6.8/E9.6 (`3_Engineering.md:232`, `:256`, `:390`) |
| swept since 08-26 | migrations `0115`–`0122` and their code. `0120_the_page_lane` (pages an on-call human) · `0121_the_high_need_arm` (pages on an unreached high-need member) · `0122_the_assignment_grows_up` (validates an assignee, a reassignment edge, on-behalf columns). Every one of these acts **on staff and on the machine's own queue**; none renders a verdict against a reported person |
| the near-miss, named | an appeal path **does** now exist — `db/migrations/0112_the_appeal_cannot_be_removed.sql`, `packages/spine/tests/test_appeal_permanence.py` (D-124). It is E5.3 **floor 3**'s second half (a notice's appeal cannot be removed), not E6.8's appeal-from-a-verdict. It pays the *policy-floors* row, not this one |
| charter | still owed — `3_Engineering.md:2139`: "Judge-Agent charter: ⚠ to be written before the first product feature that can judge a person"; `:2088` keeps E6.6's thresholds a stub |
| verdict | **the waiver's sentence is still true at tip. Leave it. Saying so is the measurement** (`CEREMONY_DIFFS.md:79`) |

## A.3 · Row 3 — `exit-drill` — **STILL TRUE; NOT PAYABLE**

| field | measurement |
|---|---|
| waiver's claim | "There is no deployment, no infrastructure to rebuild and no restore target … Lifts at the first environment" (`run_evals.py:166-174`) |
| status at tip | **still true.** `infra/README.md:1-7`: "Every file in this directory is REVIEWED TEXT awaiting his §II items + his go word … It is STRUCTURALLY UN-APPLIABLE — a door instructed to `tofu apply` it MUST fail." `sheets/GATE_A_REVIEW_SHEET.md:3` carries the same. Gate A is booked for **SITTING ③**, unheld (`THE_ROAD_SITTINGS.md:33`) |
| the clean lift condition | `sheets/DEPLOY_RUNBOOK.md:304` — after the apply, "run the first Gate-4 drill immediately (§III.6): restore, verify…". That is the act that makes this row wireable, and it is also `sheets/GATE_B_CHECKLIST.md:18-21`'s first standing precondition |
| do not confuse it with | `evals/records/cold-restore-drill-2026-08-26.md` — that is the **campaign-continuity** cold restore (a fresh agent rebuilds the campaign from the ledger), not Gate 4's export-and-rebuild-the-infrastructure drill. Naming it here would report an operational drill as done by running something else, which is the precise error the waiver text already refuses |
| verdict | **leave it.** It lifts at the first environment, and there is none |

## A.4 · The pack's fourth row — the web-tests job's number is STALE

Not a waiver row, but it rides the same ceremony and it is a measured claim
about to enter a **sealed** file, so it belongs in the pack.

`sheets/CEREMONY_DIFFS.md:43-50` proposes appending a `web-tests` job to the
sealed `.github/workflows/ai-code-gates.yml`, with this comment inside it:

> `# 191 tests across 7 files at wiring time;`

**Re-measured at tip, 2026-08-29 11:38 IST, by this hand:**

```
$ cd web && npx vitest run
 Test Files  9 passed (9)
      Tests  226 passed (226)
   Duration  24.03s
```

Nine files, not seven (`Storm.test.tsx` and `Dispatch.test.tsx` landed with
R-4 and the dispatcher lane); 226 tests, not 191. The **job itself needs no
change** — it runs `npx vitest run`, which globs. Only the comment's two
numbers are stale, and sealing a stale number is how a sealed file starts
printing a false sentence.

**Resolved at 11:42:** the ceremony landed the job carrying the corrected
figures — `.github/workflows/ai-code-gates.yml` now says "MEASURED AT WIRING,
not quoted from the sheet: 226 tests across 9 files, 24.3s, all green … ~~the
sheet's 191/7 was true when written and is not true now~~" — **DATED CORRECTION
2026-08-29: the struck words are not in the sealed file; see THE CORRECTION at
the foot of this document.** It also did
something the sheet's draft did **not** propose and should have: it added
`web-tests` to `success-condition`'s `needs:` **and taught that job to read
the result and refuse a non-`success`** — "a job added to `needs:` whose
result no step reads is a decorative gate." `sheets/CEREMONY_DIFFS.md:66-67`
left that as a parenthetical for the founder to "verify as you make it"; it is
now a real refusal.

## A.5 · The pack's fifth row — SITTING ①'s drift proof, already green

The seal-act edits of `THE_ROAD_SITTINGS.md:9-11` are **already in the working
tree** (uncommitted): `.env` and `*.env` added to `3_Engineering.md`'s
EXECUTABLE `.gitignore` block (canon `:1486-1487`, block opens `:1475`) and
byte-identically to `.gitignore` itself. This hand re-derived the drift guard's
own comparison (`evals/run_evals.py:223-250`) without running the paid gates —
**twice: at 11:31 and again at 11:42, after the ceremony moved three of the
five files.** Both derivations returned all-green:

```
OK   .github/workflows/ai-code-gates.yml   639631fa9bdf0504
OK   .gitignore                            9abdd5c78c2ed3c9
OK   evals/run_evals.py                    5595a2af77cd20ab
OK   evals/statespec_shards.py             581bd90c2f292250
OK   loop.sh                               b80673ab1211c49c
```

All five EXECUTABLE blocks match their materialized files, and ~~the five sha256
prefixes above match, byte for byte, the five entries the ceremony wrote into
`CANON_SECTION22_MANIFEST` (`evals/check_pins.py`)~~ — **DATED CORRECTION
2026-08-29: TWO OF THE FIVE DO NOT; see THE CORRECTION at the foot of this
document.** SITTING ①'s step 3 will read `✓` on every drift row.

The RIDER (the `oncall_contacts` seed) is correctly **not** done: it is staged
as `sheets/SITTING1_RIDER_SEED_PENDING.md` with the determination evidenced
(no terraform state under `infra/`, no `DATABASE_URL`, §II not begun) and the
two facts only he holds — `<TENANT_ID>` and `<ONCALL_REF>` — left blank. That
matches the rider's own fallback and this hand's independent read.

## A.6 · Machine-can-do-now vs founder-only — Part A

| | |
|---|---|
| **machine did, now** | re-measured all three waiver rows at tip · re-measured the web-tests numbers (226/9/24.03s) · re-derived the drift guard clean · drafted the corrected sealed comment above |
| **machine still could** | re-run `test_policy_floors.py` against a live PostgreSQL to date its green (needs a DB stood up) |
| **founder-only** | the SITTING ① RIDER's two facts and its `INSERT` against a live DB (`sheets/SITTING1_RIDER_SEED_PENDING.md`) · the acts that would lift the two surviving waivers (build the judgment surface; stand the first environment) |

## A.7 · What the concurrent ceremony did, and this hand's check of it

Executed in the working tree at ~11:40, uncommitted, **on his word rather than
his keystrokes** — and the executing hand says so in the bytes rather than
dressing one as the other (`evals/check_pins.py`, the new
`CANON_SECTION22_SHA256` comment: "HIS RULING, THIS HAND'S KEYSTROKES, said
plainly because the difference between an exemption and a forgery is whether
the record admits it"). Four files moved: `3_Engineering.md` (the sealed
source), `evals/run_evals.py`, `.github/workflows/ai-code-gates.yml`,
`evals/check_pins.py` (the manifest + seal, not itself sealed).

**Two departures from `CEREMONY_DIFFS.md`'s draft, both of which this hand
independently judges correct — and the second of which is a defect the sheet
would have shipped:**

1. **The row was WIRED IN PLACE, not moved to `GATES`.** The sheet's Edit A
   (`:20-24`) moved `policy-floors` out of `GATE_CHECKS`. That would have left
   **five** declared `GATE_CHECKS`, and AC-8's pinned arithmetic — "24 oracle
   meta-tests (6 GATE_CHECKS × 4)", a START MANIFEST member under
   `FLOORS_SHA256` — reads six. Verified at tip: six rows still declared
   (`notice-invariants · judgment-invariants · action-plane-typed ·
   policy-floors · pii-lint · exit-drill`), the pin unmoved.
2. **The waiver was REMOVED, not converted to a struck retire-form.** The
   sheet's Edit B (`:26-35`) proposed leaving a struck "retire-form" as the
   dict **value**. `evals/run_evals.py:144` and the printer below it excuse
   **any label present in the dict** — so a retire-form left as a value keeps
   the label waived and the runner keeps filtering the row **out of
   execution**. The row would have printed a retirement sentence while never
   running. That is the fail-open wearing a new hat, which the comment above
   the dict refuses by name. The ceremony's own note says exactly this.
   **If the sheet's Edit B had been keyed as drafted, the ceremony would have
   retired a waiver and gained nothing.** Worth a decision row.

**This hand's independent verification (not the executing hand's claim):**

| check | result |
|---|---|
| six `GATE_CHECKS` rows still declared | ✓ (literal parsed) |
| waived labels now exactly two | ✓ `judgment-invariants`, `exit-drill` |
| `policy-floors` command present and real | ✓ `python3 -m unittest packages.spine.tests.test_policy_floors` |
| all five EXECUTABLE blocks drift-free after the edits | ✓ (A.5) |
| the five new manifest sha256s match the files on disk | ✓ (A.5) |
| `test_policy_floors.py` actually green | **NOT VERIFIED — no PostgreSQL on this machine.** This is the one open check on the ceremony |
| `python3 evals/check_pins.py` + `test_section22_seal` (procedure steps 4) | **NOT RUN by this hand** |

---

# PART B · THE CORPUS LEG

## B.1 · The re-run — **DONE.** The record — **REFUSED, cures pending**

The road row (`THE_ROAD_SITTINGS.md:42`) reads "the 47-case wire/mind split
re-run + tranche-2 authoring". Its **first half has happened**:

- **What it is.** D-139 ruling 5 REC 1 (`fix_plan.md:15507-15511`): "SPLIT
  BEFORE SIZING — re-run the 47 failed cases on a canary-proven serving wire …
  only the survivors of that split are MIND-fails, and tranche 2 is authored
  weighted by THEIR clusters." Of the-62-final's 59 graded cases, 12 passed;
  the 47 failures were re-fired one by one on a proven wire so each original
  failure could be attributed to **the wire** or **the mind**.
- **Run.** 2026-08-29, 09:52 → 10:12:04 IST, the founder's own relaunch with
  the key sourced. Probe `HTTP 200` first try. 47 cases appended as rows 13–59
  onto the 12 pre-seeded passers; `stop: null`; canary verdict `COMPLETE
  (rows 59, stop=no)`. **Cost $2.7836 · wall ~20 min · graded compute 1166.4s.**
  Record: `evals/records/the-47-split-2026-08-28.json` (untracked/modified).
- **Result.** 16 of 47 passed fresh, **31 still fail**.
- **The postmortem.** `evals/records/the-47-split-2026-08-28.md` — authored,
  doored, and **REFUSED** (`evals/records/door-the-47-split-2026-08-29.md`).
  Five findings; the fatal one is that eight originals whose only failure line
  was a wire-class `ABSTAINED (first_progress)` were tabulated "substantive",
  so the headline split (9 wire / 38 mind) is false as a causal claim.
  **Corrected buckets: WIRE-FAIL 12 · MASKED 12 · MIND-FLAKE 4 · MIND-FAIL
  (stable) 19.** Nothing of the arc is landed — no cures, no banner, no PR.

**The one thing that matters for tranche-2, stated by the door itself**
(`door-the-47-split-2026-08-29.md:26-27, :66`):

> "The 31-still-fail SET and every cluster/theme number SURVIVE the findings —
> the tranche-2 weighting input is intact."

So the weighting input is usable **now**, before the cures land. One exception,
also the door's: the record's flake instruction ("u1.subtle_emergency ×4 …
probe with repeated trials", `the-47-split-2026-08-28.md:281-285`) is built on
three fabricated flakes. **The corrected flake set is four cases:
`tw.fire.01` · `tw.lep.zh.01` · `ub.band.elevated.02` · `ub.band.critical.02`.**
Author the repeated-trial probes against those four, not the record's seven.

## B.2 · What "tranche-2 authoring" concretely is

A tranche is a **JSON file of hand-authored corpus cases** under
`packages/spine/tests/corpus/`. Six files exist (tranche 1, 62 cases):
`tripwire_lanes` 18 · `danger_silence` 12 · `urgency_boundaries` 12 ·
`channel_shapes` 8 · `duplicate_adjacent` 6 · `packet_blanks` 6.
Each file is `{tranche, authored, note, cases[]}`; each case is the shape of
`ub.band.routine.01` — `id · classes[] · cites · channel · language ·
adversarial · report · expect_model{per-U-step fields} · expect{route,
degraded} · note · provenance{authored_by_hand, mark, ...}`.

Authoring is **not** code. The load-bearing work per case is:
1. a **report** in a real reporter's voice, on a fictional campus
   (`example.edu`, `555-01xx` — AGENTS.md law 4);
2. a **`cites`** line anchoring the expectation to ratified law by name, so a
   later reader can falsify the expectation rather than trust it;
3. the **expectations themselves** — an expectation authored wrong grades the
   mind against a lie, which is the only irreversible defect in this job.

The runner is `evals/tranche/run_tranche.py` (`TRANCHE_FILES` env, comma-sep);
`run62.sh` stands the scratch campus and applies the migration chain.
Pins in `packages/spine/tests/test_corpus.py:71-72` (`CASES_ON_DISK = 62`,
`AUTHORED_AGAINST_824 = 48`) move deliberately with any authoring landing.

## B.3 · Size, weighting, and a proposed allocation

**Size: ~120 cases**, the number the campaign carries forward
(`fix_plan.md:16229`, "tranche-2 authoring ~120 weighted"; originally D-139
REC 2's figure, retained as the working size after REC 1 was taken).

**Weighting: the 31 survivors' clusters** (39 class-slots over 31 rows;
`the-47-split-2026-08-28.md:243-278` — numbers the door verified and left
standing):

| axis | survivor evidence | proposed share of 120 |
|---|---|---|
| **route-confidence** (over-escalation `continue → triage_review`) | **22 of 31 rows**, 11 of them route-ONLY (every claim right, only the walk's destination wrong); 20 of 22 conservative over-escalations | **~40** |
| **u1 boundary family** (`subtle_emergency` 6 · `person_implicating` 4 · `ordinary_relevant` 4 · `not_campus` 1) | 15 slots — outweighs the u4 band among survivors | **~35** |
| **u4 band** (`urgency_enum` 3 · ~~`person_implicating_raise` 2 ·~~ `never_lowers_u1` 2) | ~~7~~ **5** slots — **⟢ STALE 2026-08-30, see the second note under this table** | **~18** |
| **u7 packet** (~~`invalid_or_abstain` 3 ·~~ `complete_packet` 2 · `honest_missing` 1) | ~~6~~ **3** slots — **⟢ STALE 2026-08-30, see the note under this table** | ~~**~14**~~ |
| **u2 taxonomy** (`known_taxonomy` 4) | 4 slots | **~8** |
| **u6 lane** (`clarification_required` 3 · `nothing_missing` 2 · `clarify_under_danger` 1) | 6 slots, **caveated** — see B.5 | **~5, held** |

This **replaces** D-139 REC 2's pre-split guess (40% u4-band / 30% u6-law /
30% route-confidence), which the split falsified: route-confidence is the first
axis, and u1 outweighs u4.

> **⟢ DATED CORRECTION 2026-08-30 · THE u7-PACKET SLOT LINE IS STALE**
> (`evals/records/door-the-strike-2026-08-30.md`, F2, lowest severity — stale, not
> falsified: this table is a record of what the weighting *was derived from* on
> 2026-08-29 and it derived correctly from the split as the split then read.) The
> three `invalid_or_abstain` survivor slots in the struck row are the three
> tranche-1 parents `pk.team_filled.01` / `pk.priority_filled.01` /
> `pk.both_filled.01`, **struck 2026-08-30** under the founder's council ruling ②
> (*"Strike, and re-author to test the real thing"*) because their only pass
> condition was the mind disobeying his ratified U7 turn. The 6 u7 slots are now
> **3** (`complete_packet` 2 · `honest_missing` 1), and the ~14 cases they weighted
> in tranche 2 are 11 (`pk2.complete_packet`/`honest_missing` families) plus 10
> re-pointed to the ratified `u7.redaction_injection` stratum. **Nothing else in
> this table moves**, and nothing here is re-cut: the original row stands struck
> beside its correction.

> **⟢ DATED CORRECTION 2026-08-30 (second) · THE u4-BAND SLOT LINE IS STALE THE
> SAME WAY** (`evals/records/door-the-strike-2026-08-30.md`, F3 → the founder's
> ruling on the FOURTH inversion, executed the same night; lowest severity —
> stale, not falsified, for the same reason as the note above). The two
> `person_implicating_raise` survivor slots are `ub.trv1.raise.01` and `.02`,
> and all NINE cases of that stratum — those two plus the seven `ub2.trv1.raise.*`
> they weighted — were **STRUCK 2026-08-30**. Their only pass condition was the
> mind being WRONG at U1: a RAISE is `u1: false` beside `u4: true`, and his
> ratified U1 and U4 turns define `person_implicating` with the SAME 149
> CHARACTERS, both saying LEAN TOWARD TRUE, over the SAME report (U4 is handed
> exactly `{u1}`), so U4 holds no fact U1 lacked. Both fires recorded the mind
> raising the shield and the corpus scoring it a mind-failure
> (`the-62-final.json` on `.02`; `the-47-split-2026-08-28.json` on `.01` and
> `.02`). The 7 u4 slots are now **5** (`urgency_enum` 3 · `never_lowers_u1` 2),
> and the ~18 cases they weighted in tranche 2 are 10 band + 7 never_lowers plus
> the 7 re-pointed to the ratified `u4.safety_adjacent_raise` stratum (with 2
> more in tranche 1). **Nothing else in this table moves**, and nothing here is
> re-cut: the original row stands struck beside its correction. THE SHARE ITSELF
> IS NOT RESTATED — `~18` was a proposal made on 2026-08-29 and executed then;
> re-cutting it now would be re-writing a decision, not correcting a fact.

**Two riders on top of the shares:**
- **Repeated trials** for the four corrected flake cases (B.1) — the stochastic
  boundary needs n>1 per case, not a single shot.
- **18 of 31 survivors are adversarial**; both non-English survivors are the ar
  and es LEP tripwires. Hold those proportions.

**A second, complementary axis the founder may prefer** — floor coverage.
Measured by this hand at tip: **35 of the 49 ratified strata have ZERO authored
cases**, and `AUTHORED_AGAINST_824 = 48`, so 776 of the 824 remain. Entire
steps are empty: **u3 (all 6 strata, 96 cases), u8 (all 6, 96), u5 (5 of 5
counted strata), composer (all 6, 96).** A survivor-weighted tranche-2 buys
almost none of that floor, because the survivors can only come from the strata
that already have cases. This is a genuine fork — *fix what the mind gets
wrong* vs *cover what has never been asked* — and it is **not this hand's to
rule**. It is flagged, not made.

## B.4 · Cost, in cases and wall time

| item | measurement |
|---|---|
| authoring, human-rate | D-061's hybrid prices 824 cases at **≈140–200 h** (`DECISIONS.md:3867`) = 0.17–0.24 h/case → **~20–29 h** for 120 |
| authoring, machine | ~36 lines / ~1.4 KB of JSON per case (62 cases = 89.7 KB across six files) → **~4,300 lines / ~170 KB** for 120. Tranche 1's 62 cases were authored in **batches across ~a week** of doored arcs (file dates 08-15 → 08-22). Tranche 2 is realistically **4–6 doored arcs**, not one sitting — and the door cost dominates, because a wrong expectation is the failure mode |
| the founder's review | **~10–15 h** (`fix_plan.md:2528`, D-061's hybrid: "the hand authors, he reviews ~10–15 h, professionals certify at the gate"). `THE_ROAD_SITTINGS.md:42` rides it on the **Gate-B clock**, i.e. it does not gate the machine track — Gate B's own §1 preconditions (Gate A + drill #1 dated, the 62 post-mortemed, the verifier arc landed, the crucible tip) are all upstream of it (`sheets/GATE_B_CHECKLIST.md:18-30`) |
| firing tranche 2 | at the split's measured $0.0592/case → **~$7.10** for 120; graded compute ~24.8 s/case → **~50 min** wall. **HELD on his word** — `evals/tranche/README.md`: "MIND-RUNS ARE HELD on the founder's §5.1 fork (D-104) … the 824 and any other paid run remain held on his word" |

## B.5 · Does authoring depend on an unruled fork? — **No. Both named forks are ruled.**

- **`THE_RULING_SITTING.md:15-22`, item 1 — Q2, the band boundary.**
  **RULED**, D-136 ruling 12 (2026-08-26, `fix_plan.md:15354-15366`): "the
  vulnerability rule is the law, uniformly — safe-to-wait containment =
  URGENT; critical only when the person cannot self-evacuate", and "**the 824
  stays gated only on the postmortem now**." The ordered re-grades are **in the
  tree**: `ub.band.critical.01` now expects `urgent` with D-136 named in its
  own note; `ds.silence.critical.01` correctly stays `critical`. The sheet's
  item 1 is the *brief* for that council, not an open question — it reads as
  unruled and is stale.
- **`THE_RULING_SITTING.md:74-82`, item 8 — the resume-report fork.**
  **RULED**, THE 4AM COUNCIL, 2026-08-29 (`fix_plan.md:16332-16333`):
  "resume-report fork **REC 1** (the record states the gap plainly; no regrade
  — zero verdicts move)." So the runner does **not** widen to the five
  unimplemented check classes; the record discloses the gap instead. Tranche 2
  is authored against the runner as it is — eight of `corpus_harness`'s
  thirteen disagreement classes (`run_tranche.py:22-45`), with `degraded`
  reachable but ungraded. **Author `expect.degraded` honestly and expect it not
  to be graded**; the scope-disclosure witness enforces the honest sentence.

**The one open caveat, named rather than resolved.** The u6 lane's 6 survivor
slots may be a **corpus defect, not a mind verdict**: the record's own words
(`the-47-split-2026-08-28.md:327-329`) — "whether those expectations survive
the A46 no-question law is the re-author docket, not this record's call"; the
u6 stratum graded 0/12 in the-62-final (`fix_plan.md:15504-15506`). The
danger-silence half of that re-author **did** land (D-116 Q3, "Re-author corpus
to the law", corpus note dated 2026-08-22), but the docket the split names is
not closed. **Weight u6 last and hold it** — authoring 5 new cases against
expectations that may themselves be wrong is the one way this tranche could
manufacture false grades.

## B.6 · Machine-can-do-now vs founder-only — Part B

| | |
|---|---|
| **machine can do now, no ruling needed** | cure and re-door the split record (the door's cure shape is written out at `door-the-47-split-2026-08-29.md:22-27`) · author all ~120 tranche-2 cases against the survivor weighting in B.3 · repeated-trial probes for the four corrected flake cases · move the `test_corpus.py` pins with the landing · door every batch |
| **founder-only** | the **survivor-weighted vs floor-coverage** fork (B.3) · firing tranche 2 (any paid mind-run, D-104) · his ~10–15 h review of the authored cases · the u6 re-author docket (B.5) |
| **sequencing** | authoring needs **nothing** from sittings ①②③. The split record's landing should precede or accompany it, because the same landing lifts the two now-stale road rows (`fix_plan.md:16228-16230`, `sheets/THE_ROAD_SITTINGS.md:42`) that still assert the split as pending |

---

# PART C · THE VERIFIER PUBLICATION — **ALREADY EXECUTED**

## C.1 · State

`sheets/VERIFIER_PUBLICATION.md` staged three forks for the founder's release
read. **All three were answered in council on 2026-08-29** ("Take REC 1 now"),
and the sheet's own §"RULED — RELEASED" (`:27-38`) records the execution. This
hand verified the outward artifact against GitHub rather than taking the
sheet's word:

```
$ gh repo view librationhq/libration-export-verifier
  visibility  PUBLIC
  license     Apache License 2.0
  pushedAt    2026-08-28T20:26:24Z
  commit      fd8f5900  "the verifier: a doubter's own check of a
                         Libration sealed export"
$ gh api .../git/trees/HEAD  →  EXPORT_FORMAT.md · LICENSE ·
                                README.md · verify_libration_export.py
```

**Byte-diffed against the tree:** `EXPORT_FORMAT.md` and
`verify_libration_export.py` are **identical**. `README.md` differs by exactly
one line — the license link is relative (`[LICENSE](LICENSE)`) in the public
repo and absolute in `verifier/README.md:84`. That divergence is **correct in
both homes** and is not a defect.

So every item the sheet named — the verifier, the export spec, the README with
the ⚑ charter, the license — is published, public, and raw-fetchable.
**"Publish" required, and got: a public repo under the org · a name
(`libration-export-verifier`, the machine's descriptive default) · a license
(Apache-2.0, his word) · a README · the format spec. None of it is outstanding.**

## C.2 · Nothing further is machine-authorable here

The mission anticipated drafting the README/publication doc. That text exists,
was doored twice adversarially (`evals/records/door-verifier-pub-2026-08-28.md`
— DOOR 1 REFUSE on three proven over-claims, cured, RE-DOOR REFUSE on the
missing door-record path, cured), and is shipped. **Re-drafting it would
produce a second, divergent copy of a published artifact** — the one thing that
would actively make this worse. This hand drafted nothing for Part C on
purpose.

## C.3 · The residue — three small true things

1. **Two live road rows still assert publication as pending.**
   `sheets/THE_ROAD_SITTINGS.md:42` lists "the verifier publication sheet
   (ruled: publish)" on the machine track, and `fix_plan.md:16231-16232` names
   "the verifier-publication drafts" as a next arc. Both are overtaken.
   Record-truth lift, the accountable hand's — the same class the split door
   raised as its finding 5.
2. **The RED-first test did not publish, and correctly so.**
   `sheets/GATE_B_CHECKLIST.md:25-27` requires "the verifier refuses a mutated
   export in its own test". That test is
   `packages/spine/tests/test_third_party_verifier.py` (265 lines: five
   tampered bundles refused at their named layers **before** the clean bundle
   is allowed to pass, plus an AST leg proving zero Libration imports). It
   imports `packages.spine.*` and needs a live DB, so it cannot ship under the
   sheet's "no platform code" rule (`VERIFIER_PUBLICATION.md:11`). **The Gate-B
   row is satisfied in-platform, not in the public repo.** A reader of the
   public repo alone has no visible RED-first evidence. Whether to publish a
   standalone, DB-free forgery-refusal fixture is a **new fork, his** — small,
   and it would be the strongest single thing that repo could gain.
3. **The published repo has no issue/contact line.** The README tells a
   skeptic how to run the tool and what it cannot prove; it does not say where
   to report a finding. His call whether that matters.

## C.4 · Machine-can-do-now vs founder-only — Part C

| | |
|---|---|
| **machine did** | verified the publication end to end against GitHub and byte-diffed all three artifacts |
| **machine could, if he rules it** | draft a standalone DB-free RED-first fixture for the public repo (C.3.2) · draft a contact/reporting line (C.3.3) |
| **founder-only** | pushing anything further to the public repo · the fork in C.3.2 |
| **outstanding from the original sheet** | **nothing** |

---

*Prepared 2026-08-29 by a delegated report-only hand. Every number above was
measured by this hand at tip `339ed29` or quoted with its `file:line`. The two
paid measurements this hand could NOT make are named where they fall:
`test_policy_floors.py`'s green (no PostgreSQL on this machine) and any mind-run
(held on his word). Nothing here is landed; the accountable hand adjudicates.*

---

# THE CORRECTION — 2026-08-29, appended not rewritten

**Anchor:** `evals/records/door-the-road-walk-2026-08-29.md` — DOOR 1 — THE SEAL,
finding **F-S5** (serious). Written by a later hand under the founder's
2026-08-29 exemption for the mechanics, seated in that same record
(*"Yes — seat it, then cure."*). The struck words above are KEPT, in the house
form, for the reason they were right when the hand typed them.

## 1 · §A.5's drift proof was frozen mid-ceremony and then stated in the present tense

§A.5 says the derivation ran **"twice: at 11:31 and again at 11:42, after the
ceremony moved three of the five files"** — and the block it prints is the
**11:42 intermediate, not the final tree.** The ceremony kept moving after 11:42.
Two of the five prefixes in that block were superseded before the walk ended:

| block | §A.5 printed | **the sealed final value** | |
|---|---|---|---|
| `.github/workflows/ai-code-gates.yml` | `639631fa9bdf0504` | **`8212386c316d8bd0`** | ✗ superseded |
| `.gitignore` | `9abdd5c78c2ed3c9` | `9abdd5c78c2ed3c9` | ✓ still true |
| `evals/run_evals.py` | `5595a2af77cd20ab` | **`adb83571c3c7697d`** | ✗ superseded |
| `evals/statespec_shards.py` | `581bd90c2f292250` | `581bd90c2f292250` | ✓ still true |
| `loop.sh` | `b80673ab1211c49c` | `b80673ab1211c49c` | ✓ still true |

The five entries actually written into `CANON_SECTION22_MANIFEST`, in full, and
the digest over them:

```
8212386c316d8bd0be02624f3ffcf73579427ef9e9a42a3e90a760a7863cb906  .github/workflows/ai-code-gates.yml
9abdd5c78c2ed3c922f1e0ae25139e879c4ea0cbacdfc8fa626c0530ee86f9ac  .gitignore
adb83571c3c7697d698f13c92eac6509acb750e383b12cc97d51ee69907d5d69  evals/run_evals.py
581bd90c2f29225025e832c6612473fafcabf1fb7e5a25d59890d5078a7b2a89  evals/statespec_shards.py
b80673ab1211c49c8b40583b134cecc18afc91f36d64655454880721b93a2fb8  loop.sh

sha256 of the above = 631793abf38f88f809a96cf55d41ed17223f27aab97f1dbc1f8f2445a7e3c983
```

**Re-derived for this correction, not copied:** by importing this repo's own
`section22_manifest()` from `evals/check_pins.py`, hashing its output, and
comparing to `CANON_SECTION22_SHA256` — equal, and `python3 evals/check_pins.py`
prints `§22 seal: ✓ intact (5 blocks)`, exit 0.

**What was actually wrong.** Not the arithmetic and not the conclusion — the
tree really is all-green, and SITTING ①'s step 3 really will read `✓`. What was
wrong is the **tense and the object**: a measurement taken at 11:42 was reported
in the present tense against a tree that did not stop changing at 11:42, and it
named `CANON_SECTION22_MANIFEST` — a thing that moved after the reading. **A
verification frozen mid-ceremony and stated in the present tense is not a
verification**, however green its final answer turns out to be. The right answer
by a wrong method is the species this campaign refuses, because next time the
method returns a wrong answer and nothing about the sentence looks different.

Undisclosed in `sheets/ROAD_WALK_HANDOFF_2026-08-29.md`; named here.

## 2 · §A.4 quotes a sealed comment sentence that was replaced before the seal closed

§A.4 (~`:118-121`) quotes the `web-tests` comment as ending *"…the sheet's 191/7
was true when written and is not true now"*. **No such sentence is in the sealed
file.** The bytes that were actually sealed — identical in
`.github/workflows/ai-code-gates.yml:101-104` and in the canon's own EXECUTABLE
block, read this day — are:

```
  # (the crucible manifest's V-O02). MEASURED AT WIRING, not quoted from the
  # sheet: 226 tests across 9 files, 24.3s, all green (`npx vitest run` in
  # `web/`, 2026-08-29). The sheet said 191/7; measured at wiring it is 226/9,
  # and the measured number is what a sealed byte may carry. One job, not sharded: the
```

(Quoted to the line boundary and unedited — the fourth line runs on into the
next sentence. That is the point: this correction re-read the bytes at the
moment of quoting rather than trimming them to look tidy.)

The quotation is a **paraphrase of a draft that claim 7 replaced**, presented
inside quotation marks as the sealed text. Same root cause as §1: the hand
reported a byte it had read earlier as a byte that was true now. The two
sentences mean nearly the same thing, which is exactly why it survived — and
why a quotation must be re-read at the moment it is quoted, not remembered.

## 3 · What this correction does NOT touch

`sheets/THE_ROAD_SITTINGS.md` and `sheets/CEREMONY_DIFFS.md` are other hands'
files in this cure and were read, not written. The `~~struck~~` words above stay
on the page. Nothing in §A.5's original code fence was altered: it remains the
honest record of what was derived at 11:31 and 11:42, which is what makes the
mid-ceremony freeze visible at all.
