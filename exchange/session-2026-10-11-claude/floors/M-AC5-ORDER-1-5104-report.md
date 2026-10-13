*Saved verbatim by the orchestrating hand from maker 5104's SubagentHandback message (M-AC5-ORDER-1 under ruling 264 on `claude/ac5-order1-5104` off main `e397136c5`, tip `f49fc4b61`; cut by the fifth strike after its commits and finished after the resume; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:30 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

## MAKER 5104 · AC5-ORDER-1 (ruling 264): the hand-back

I'm Claude Opus 5.5. The commit trailers name Claude Fable 5.1 because the brief asked for that, and every commit body says it was made by Opus 5.5. Nothing was pushed. I ran no `gh` command, no fetch, spawned no agent, and wrote nothing under H.

**Result:** all five items are done and committed. A landed low-confidence-language card now sorts ahead of earlier ordinary cards. The reduced re-measure went from 6 of 6 inverted on main to 0 of 6 at the tip, with the same seed. Every run the brief lists is green at the tip. One `test_pipeline` timing test failed once on a heavily loaded host and was green on the re-run.

### 0. State
- **At start (02:27 IST, `date`):** main is `e397136c595aa51ca14dbf7da33827b55ab3850f`. I created worktree W at `/Users/deepankerseth/Work/.libration-platform-worktrees/ac5-order1-5104` on `claude/ac5-order1-5104` with the brief's command.
- **Pins:**
  - `grep CARD_SHA256 3_Engineering.md` gives `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a`.
  - `shasum -a 256 1_Vision.md` gives `512407f882187748…`.
- **Your resume check after the cut (07:19:48 IST):**
  - W HEAD is `f49fc4b61258fcd78c3206c4db2308d93cc00f56`, porcelain 0, no uncommitted edits.
  - No process of mine is running. Containers named 5104: 0, so nothing needed removing.
  - My last run before the cut had finished: the wall-clock check in §3, capture `<scratch>/5104/ac5-wallclock-tip.log`.
- **What was done at the cut:**
  - All five brief items were complete and committed: the red witness, migration 0129, the witness green, the reduced-run measurement (both runs finished and their records are in scratch) and the register entry.
  - Left at the cut: the rest of the tip runs (journeys 1–5, `test_console`, `test_suite_integrity`, `test_tenancy_guard`, re-runs of the text guards, the apply harness, archmap). All of them were run between 07:20 and 07:28.
- **At close (07:27:58 IST):** W HEAD `f49fc4b61`, porcelain 0, containers named 5104: 0. H's HEAD now reads `ee828ab2a`; that move is not mine.

### 1. Which fact at landing time says "this is a low-confidence-language card"
It is a **report attribute**: `spine.reports.intake_priority = 'lep_low_confidence'`.
- It is set at intake by the damper's model-free `priority_of` (`packages/spine/intake/damper.py`) and never changes after that (`test_triage`'s `test_an_ADMITTED_report_carries_its_tier`).
- It is already in the record before the pass starts, and it is the same column `tier_rank` reads.
- The understanding pipeline has **no language-confidence step**. `pipeline.py`'s steps are u1–u8, and none of them judges language.
- The landing payload (`_land_the_card`) carries only `cause: "card_deadline"`, `card_landing_seconds` and `_actor`. No tier is needed there.

So an "LEP landing" is an `understand.card_landed` event on a card that carries a `lep_low_confidence` report. Both facts exist the moment the card lands, so I did not need any nearest-lawful substitute.

### 2. Commits (`git log --oneline e397136c5..HEAD`, oldest first)
1. `839806dd0` AC5-ORDER-1, red first: the witness module `packages/spine/tests/test_lep_landing_floor.py`.
2. `167851103` Migration 0129, plus the `"0129": ["CREATE OR REPLACE VIEW"]` allowance in `test_migrations.ALLOWED_WEAKENINGS`.
3. `a30fe8773` `ARCHITECTURE_MAP.md` regenerated.
4. `616c01aec` The provisional register entry in `exchange/CHECKER_CHANGES.md`.
5. `5dcc1577b` 0129's header: two exact quotations (0114, `order.py`) replace paraphrase. No SQL changed.
6. `f49fc4b61` A dated note under the register entry giving the full revert order. Appended; the entry itself is not edited.

**What 0129 does:**
- It re-states `spine.card_triage_signals` using 0113's text whole, with one OR arm added to `degraded`: `EXISTS(card_landed) AND EXISTS(report with intake_priority='lep_low_confidence')`. Every subquery is keyed `tenant_id = c.tenant_id AND card_id = c.card_id`.
- Same columns, same owner (restated with `ALTER VIEW … OWNER`), comment restated with one sentence added, no grant.
- The header says the number is provisional and how the re-key works. For contiguity it cites the two checks I verified: `test_migrations`' `test_migrations_exist_and_gapless`, and the release runner's gap refusal witnessed by `test_migration_release`. The brief says three checks enforce contiguity; I verified two and did not identify a third.
- The header answers 0114 with a dated paragraph: the ruling, 5025's measurement, and why every other landing still sorts as before.
- **Effect on ranks:**
  - A landed ordinary card gets rank 3 either way, and its landing does not floor it.
  - A landed tripwire card is already rank 1.
  - A landed LEP card goes to rank 2. That ties it with real LEP outage victims (by arrival between them) and puts it above ordinary outage victims. That is the cost 0114 named, which ruling 264 accepted for LEP landings only.

### 3. Every red and green, verbatim
- **Witness on main (02:37:59):** F1 `AssertionError: 1 not less than 0 : triage_order: the low-confidence-language card that LANDED on its deadline sorts behind an ordinary card received earlier — the inversion ruling 264 cures (AC-5, mechanism 2)`. F2 `ok`. Totals: `Ran 2 tests in 38.676s` / `FAILED (failures=1)`.
  - One earlier attempt errored instead: `KeyError: 'degraded'`, `FAILED (errors=2)`. That was my test's bug (`triage_order` returns `floored`), fixed before commit 1.
- **Green with the cure (02:39:40):** `Ran 2 tests in 23.340s` / `OK`.
- **Sabotage S1, the LEP guard removed from the new arm (02:40:22):** F2 `AssertionError: True is not false`. Totals: `Ran 2 tests in 26.151s` / `FAILED (failures=1)`. Restored with `git checkout`.
  - Only the `floored` assertion catches this, because a floored ordinary card stays at rank 3.
- **L6 refusal, the allowance removed (02:42:25):** `test_migrations` gives `Ran 10 tests in 0.467s` / `FAILED (failures=1)`, `AssertionError: Lists differ: ['CREATE OR REPLACE VIEW'] != []`, naming the 0129 file. Restored.

**Tip runs, one module per shell call, `SPINE_TEST_WORKER=5104`:**

| Run | Tip | Verbatim result |
|---|---|---|
| test_lep_landing_floor | `f49fc4b61` | `Ran 2 tests in 128.689s` / `OK` |
| test_migration_release | `f49fc4b61` | `Ran 18 tests in 174.807s` / `OK` |
| test_schema_immutability | `f49fc4b61` | `Ran 5 tests in 99.340s` / `OK` |
| test_pipeline (03:13) | `f49fc4b61` | `Ran 82 tests in 227.019s` / `FAILED (failures=1)`, see below |
| test_pipeline (07:20) | `f49fc4b61` | `Ran 82 tests in 80.552s` / `OK` |
| test_living_loop | `f49fc4b61` | `Ran 20 tests in 150.034s` / `OK` |
| journey 1 | `f49fc4b61` | `Ran 1 test in 29.774s` / `OK` |
| journey 2 | `f49fc4b61` | `Ran 1 test in 28.997s` / `OK` |
| journey 3 | `f49fc4b61` | `Ran 1 test in 33.481s` / `OK` |
| journey 4 | `f49fc4b61` | `Ran 1 test in 30.459s` / `OK` |
| journey 5 | `f49fc4b61` | `Ran 1 test in 24.445s` / `OK` |
| test_console | `f49fc4b61` | `Ran 54 tests in 21.712s` / `OK` |
| test_suite_integrity | `f49fc4b61` | `Ran 6 tests in 43.104s` / `OK` |
| test_tenancy_guard (the SQL wall) | `f49fc4b61` | `Ran 11 tests in 21.883s` / `OK` |
| test_fictional_register | `f49fc4b61` | `Ran 13 tests in 13.939s` / `OK` |
| test_stranger | `f49fc4b61` | `Ran 34 tests in 6.526s` / `OK` |
| test_migrations | `f49fc4b61` | `Ran 10 tests in 0.544s` / `OK` |
| apply harness | `f49fc4b61` | exit 0; 129 `• applied` lines, including `• applied 0129_a_card_landed_for_low_confidence_language_keeps_its_floor.sql · sha reconciled 6da5f15be947…` and the 0113 probe line; `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL` |
| `tools/archmap.py --check` | `f49fc4b61` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| person-data guard | `e397136c5..f49fc4b61` | `• person-data: ✓ clean over 378 added line(s) in 5 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)`, exit 0 |
| ruling 123 | `e397136c5..f49fc4b61` | `changed 5 bound 14 intersection []` |

How the harness and the guard were run:
- **Apply harness:** `python3 -I -B -c "…h.CONTAINER='spine-scratch-pg-5104'…"`, the form makers 5081/5085/5100 used, because `db/apply_harness.py:109` hard-codes `spine-scratch-pg`.
- **Person-data guard:** `check_landing.check_person_data` driven directly with `pii.py` and the register's exemption, using the scratch script `pii_scan.py`.

**The `test_pipeline` failure, and what is established about it:**
- At 03:13, under load averages 34–46, `test_AC5_a_raw_report_reaches_the_operator_under_5_SECONDS` failed on a timing check: `AssertionError: 6.102562540909275 not less than 5.0`.
- At 03:20 I re-ran that one test three times in one process. The first two passed; the third was refused by the test's own premise, `'overflowed' != 'admitted'` (repeating it shares the damper window).
- At 07:20, under load about 4, the whole module was green.
- Whether 0129 played any part is **not established** by a controlled comparison against main. Host load is the likely cause, but that is my inference.

### 4. The reduced campaign: what I ran and what it measured
- **What I ran:**
  - The instrument's own engine: maker 5025's `evals/ac5_campaign.py` at `ffa1b9009`, read-only, sha256/16 `160d70d0122b477d`.
  - It ran from two scratch exports (`git archive`), each overlaid with 5025's `ac5_campaign.py`, `db_util.py` (`925cdee7d794d1c8`) and `test_ac5_model_down.py` (`c56b6ca89dd0a365`):
    - (a) main `e397136c5`, 128 migrations, `migration_files_sha256` `d71486b0466f1f2b`;
    - (b) the cure at `5dcc1577b`'s code, 129 migrations, `ca5a3d61a137ffaa`.
  - The driver, `<scratch>/5104/driver.py`, sets `SMOKE` to: 1 run, no warm-up, preload 150, mode A `{refusal 5, 5xx 5, extreme_latency 60}`, mode B `{open_breaker 4, half_open_retrip 1}`, seed 5104. Same seed means the same submission sequence in both runs.
  - The database box was pinned (cpus 2.0, memory 8 GiB). The host was shared: 5–7 other containers, load average 13–47. `code_sha` is empty in both records because the exports have no `.git`.
- **Control on main** (`records-main/ac5-reduced-20261012T211527.json`, sha256 `01484224cb7c2d26…`; 02:45–02:55 IST):
  - Verdict RED. Reasons: `mode_a: 48 over 5.0 s` and `mode_a: 6 priority card(s) behind an earlier ordinary one`.
  - Mode A: 70 timed, 0 lost. LEP cards that landed on the deadline: **6, all 6 inverted**. Inverted cards that were not LEP landings: 0.
  - Mode B: 5 timed, 0 inverted.
- **Cured** (`records-cured/ac5-reduced-20261012T212544.json`, sha256 `fd1d16502a9ec413…`; 02:55–03:05 IST):
  - Verdict RED on one reason only: `mode_a: 48 over 5.0 s`, which is mechanism 1 (AC5-FLOOR-1), not this unit.
  - Mode A: 70 timed, 0 lost. LEP landings: **6, 0 inverted**. Inversions across all 75 timed cards: 0.
  - Counts by (priority, landed) are identical between the runs: LEP landed 6, LEP not landed 1, normal landed 50, normal not landed 9, tripwire landed 4 in mode A.
- **The count method:** `<scratch>/5104/tally.py` over each record and its `.submissions.jsonl`: per mode, the cards with `priority == lep_low_confidence and card_landed`, intersected with `grade.inverted`.
- **Not run:** a first attempt was INCOMPLETE, because the record hashes `test_ac5_model_down.py` and my export lacked it. That record is set aside under `<scratch>/5104/attempt1-incomplete/`. Nothing was written under `evidence/`. The full 1.7 h campaign is the hand's later round.

### 5. Numstat at the tip (e397136c5..f49fc4b61), with lines and sha256/16 of each file at HEAD

| File | +/− | Lines | sha256/16 |
|---|---|---|---|
| `ARCHITECTURE_MAP.md` | +4 −2 | 1620 | `e4f226eca17fc6ea` |
| `db/migrations/0129_a_card_landed_for_low_confidence_language_keeps_its_floor.sql` | +131 −0 | 131 | `6da5f15be947355c` |
| `exchange/CHECKER_CHANGES.md` | +17 −0 | 742 | `0af1ef3d92a793d9` |
| `packages/spine/tests/test_lep_landing_floor.py` | +214 −0 | 214 | `56462eb7f56e94ae` |
| `packages/spine/tests/test_migrations.py` | +12 −0 | 1980 | `3f5f238d196c0551` |

No sealed, walled or bound file is among them.

### 6. What I did not do, and why
- **I did not run `test_triage`, `test_damper` or `test_pii`.** They are not in the brief's run list. `test_triage` holds the floor's own witnesses, including the trigger-set tripwire. From reading, it should stay green: the new arm adds no `cause @>` term, and `test_triage`'s cards carry no `card_landed` event. That is not established by a run, and the ordinary door should run it.
- **I added `test_tenancy_guard`**, which the brief does not list but the SQL wall requires.
- **The trigger-set tripwire does not see this widening.** It reads only `cause @>` words, and the new arm keys on a literal and a tier. The new module witnesses it instead. I did not teach the tripwire, because that would edit an existing checker beyond the brief. The register entry says so for the doors.
- **There is no live re-witness of 0129 in `db/apply_harness.py`.** L6's failure message asks for one; I followed 0022's precedent (a test witness) and left the harness unchanged. A door may require one.
- **One design choice may be a fork for the founder.** The floor is sticky: a landed LEP card keeps rank 2 after a healthy conclusion, which is the ruling's words taken literally. 0114's header says a lawful judgment takes 3–25 s against the 4.5 s card promise, so healthy passes can land, and those LEP cards then stay ahead of later-arriving ordinary cards. The alternative is to lift the floor at a healthy conclusion, at the price of re-sorting an operator's queue under them. It is marked `ponytail:` in 0129 with its upgrade path. I did not decide it beyond the literal reading.
- **No register number, no landed shas, no digest.** Those are the hand's under ruling 235's shape.
- **The cost in tokens was not measured.**

### 7. Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac5-order1-5104 revert --no-edit f49fc4b61 5dcc1577b 616c01aec a30fe8773 167851103 839806dd0`

No reversal has been run.

### 8. Branch
`claude/ac5-order1-5104` at `f49fc4b61258fcd78c3206c4db2308d93cc00f56`, local only, not pushed.

### 9. Doors owed, both fresh, neither having built any of this
- **Ordinary door:**
  - Reads the five files and runs the witness red on main and green at the tip, re-applying sabotage S1.
  - Runs `test_triage`, which I did not.
  - Re-derives section 1's answer and section 4's 6/6 → 0/6 from the two records with `tally.py`.
  - Judges whether the sticky floor is a fork for the founder.
- **64(b) door:** charged "enumerate every check before and after; does any weaken or gain a bypass?" over the `ALLOWED_WEAKENINGS` addition. Equality means a second weakening shape in 0129 is still refused. It should also say whether the trigger-set tripwire's blindness to literal-keyed arms is acceptable, and whether 0129 needs an `apply_harness` re-witness.

All my captures are under `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5104/`.

