# DOOR 4533 — M-2: the capability ledger v1 and the test that keeps it honest

*Door 4533, Opus 5.5, an independent checker. I built none of this unit, spawned no agents and changed nothing on the maker's branch. `origin/claude/m2-capability-ledger-4528` still reads `c797b72148363d1c4a4a3be06b4460de558d3027` (`git ls-remote`, 21:31 UTC). I worked in my own detached worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4533` at `c797b721`. Every sabotage and planted lie ran in memory: the source or ledger text was replaced as a string and exec'd, and no file was written. At the end `git clean -fdX` removed the bytecode my first run wrote, and `git status --porcelain --ignored | wc -l` gave `0`. My scripts are in `…/scratchpad/4533/`. I opened no walled path: an audit hook over the module's own run recorded zero walled opens (item 11). Written 2026-09-24 21:32 UTC (2026-09-25 03:02 IST). Ruling 89 applies: only BEHAVIOUR or SECURITY blocks.*

## The mandate, item by item

1. **Diff and bytes.**
   - `git diff --stat origin/main..c797b721` gave `2 files changed, 794 insertions(+)`. `--name-status` gave `A exchange/CAPABILITY_LEDGER.md` and `A packages/spine/tests/test_capability_ledger.py`, and nothing else. `origin/main` is `2a52b6a9`.
   - `wc -l`, `wc -c` and the first 16 hex characters of the sha256 give 271 / 72254 / `95a493ed33633f20` and 523 / 24510 / `37811dadbdf297e9`. Both match the maker's §1.
   - **Red first holds.** `git diff 2dd023a3 c797b721 -- packages/spine/tests/test_capability_ledger.py` adds only the 15-line `ponytail:` comment, so no rule was weakened between red and green. `git ls-tree 2dd023a3 exchange/CAPABILITY_LEDGER.md | wc -l` gave `0`: the ledger is absent at the red commit.
2. **The module under unittest.** From the worktree root, `python3 -m unittest packages.spine.tests.test_capability_ledger -v` printed three `… ok` lines and then `Ran 3 tests in 0.314s` / `OK`. The wall time was 1.59 s.
3. **`__main__` against `## Counts`.**
   - `python3 -m packages.spine.tests.test_capability_ledger > main_counts.txt` exited 0. `diff main_counts.txt ledger_counts.txt` exited 0, where the second file is the fenced block extracted with `awk`. The 15 lines are identical.
   - A third count, an independent `awk -F'|'` over the table, also agrees: `rows 200`; class ac 69, integration 19, journey 20, loop 14, refusal 61, scope 17; state GREEN 62, AMBER 52, RED 56, WAITS-FOUNDER 13, SCOPE-PHASE-2 12, SCOPE-PHASE-4 2, SCOPE-PHASE-5 3.
   - The test really recomputes the block: `check()` compares `_counts_in(text)` with `counts_block(rows)` (`test_capability_ledger.py:383-389`). Planted lie m4 below is refused.
4. **E\*/carve-out membership of every GREEN witness, re-derived without the maker's `kind.py`.**
   - `classify_4533.py` parses INV-4507's own tables:
     - the §3b rows at lines 368–395, which give `E*=171`;
     - the read-only-entry list, `49`, and the "public entry but no §2 artifact" list, `82`. Neither counts as E\*.
     - §4d, which gives 31 module-wide carve-outs, 321 tests named FIRM and 283 CANDIDATE.
   - Result: **58 of the 62 GREEN rows print `OK`.** Each has at least one witness in the 171 or in the FIRM carve-out list. No GREEN row rests on a CANDIDATE-only witness: every CANDIDATE witness is also in E\*.
   - The other four print `NOPE`: L-S1, L-S3, L-S4 and I-5. That is **B2**.
5. **GREEN evidence.**
   - **All 62 rows, mechanically.** `ran_4533.py` looks in each GREEN row's evidence files for a line that names the witness module and carries a green run marker. It found such a line for every module except two:
     - `NORUN R-S7.token test_notify_token` is **B1**;
     - `NORUN R-S8.immutable test_schema_immutability` is established by a chain of lines (A8).
   - `tips_4533.py` checked each GREEN witness `def` with `git show <tip>:…` and the AST, at the tip of a door that ran its module. Every def existed there, except the four witnesses evidenced only by August records. Those four were added on 2026-08-05 (`6bd02c19`) and 2026-08-14 (`8a3839dc`), before the August runs.
   - **Opened by hand** (14 rows):

     | row | evidence line | what it says |
     |---|---|---|
     | R-S7.epoch | `DOOR-4464.md:179` | `test_epoch_hold rc=0 \| Ran 10 tests … \| OK` |
     | R-S7.epoch | `redoor-d122-2026-08-24.md:86` | `… test_notify_token test_notify_dispatch …` → `Ran 69 tests … / OK` |
     | R-S7.page | `DOOR-4464.md:177` | green run of the module |
     | R-S7.stop, R-S7.emergency | `DOOR-4464.md:180`, `:189`, `:190` | green runs of the modules |
     | R-S8.tamper | `DOOR-4510.md:90` | `test_third_party_verifier rc=0 Ran 21 tests … OK` |
     | R-S8.truncation | `DOOR-4510.md:91` | green run of the module |
     | R-S8.egress | `DOOR-4510.md:89` | green run of the module |
     | R-OP.session | `DOOR-4472.md:246` | `test_session Ran 18 tests … OK` |
     | R-OP.reason | `DOOR-4472.md:259` | green run of the module |
     | R-ALL.person-data | `DOOR-4430.md:97` | `Ran 13 tests … / OK` |
     | R-S1.sms-stop | `DOOR-4455.md:102` | `Ran 12 tests … / OK` |
     | L-S7b, R-S7b.reject-draft | `DOOR-4450.md:183-184` | green runs of the modules |
     | L-S1 | `DOOR-4470.md:111` | `test_living_loop … Ran 19 tests … OK (19 methods, 19 ran)` |
     | R-S7b.reopen | `DOOR-4471.md:216` | green run of the module |
     | R-S3.*, R-S4.*, R-S5.*, R-OP.census and others | `DOOR-4522.md:98-138` | the 44 named modules, plus "14 more … all `OK`" at `:138` |

   - The could-not-verify sections of 4522, 4470, 4454, 4506 and 4510 were read. A7 names the one that bears on GREEN rows.
6. **RED/AMBER against the map's gaps.**
   - The gap ids of map §3.2 (lines 450–546; 67 ids) were joined against the ledger's `G-` rows (67). `join -v1` and `join -v2` both printed nothing. The states are RED 51, WAITS-FOUNDER 13 and AMBER 3; no gap row is GREEN.
   - The 13 WAITS-FOUNDER rows are exactly map §3.3's F-gated list:
     - A6-c, A7-d, A13-a, A14-b, A15-e, A16-b;
     - J1-b;
     - I-1g, I-3g, I-6g, I-7g;
     - FM-1, FM-2.
   - I sampled 11 gap rows by their text: LS-1, LS-2, A2-a, A4-c, A6-a, A10-c, A13-a, A15-b, J4-b, I-2g and FM-3. Each capability matches the map's one-liner, and each state follows the map's "after" column:
     - I-2g and FM-3 wait on a gap, not on the founder, so they are RED;
     - A15-b is in flight, so it is RED;
     - A2-a is doored but not landed, so it is RED.
   - The loop rows agree with map §2.1's verdicts: S1, S3, S5 (assignment) and S7b are witnessed E\*; S2 and S7 are witnessed on a stand-in; S6 is partial.
7. **Every mechanism resolves; planted wrong ones are refused.**
   - The control `check(REAL, Tree())` printed `[]`.
   - Planted in the real ledger:
     - d1: `L-S5: organ \`stalee\` is not run by \`worker.beat\``
     - d2: `L-S3: mechanism \`packages.spine.route.apply::route_cardd\` does not import (AttributeError)`
     - d3: `R-S8.immutable: migration \`0006_approvals_and_projectionz.sql\` is not in db/migrations`
     - m6: `L-S1: route \`POST /api/reportz\` is not in the app's served routes`
   - `Tree()` reads 53 served routes, 16 ACs and 10 organs.
8. **The lies, planted in the real ledger's text (`plant_4533.py`).**
   - The ten lies matching the maker's §2 sabotages are all **REFUSED**, each by name:

     | lie | refusal (verbatim) |
     |---|---|
     | m1 | `R-S7.rail: GREEN with no witness` |
     | m2 | `AC-1: floor value has no dated record: …` |
     | m3, a test that exists in another class | `… is not defined in class ApiSliceTest …` |
     | m4 | `counts: the \`## Counts\` block differs from the table …` |
     | m5 | `I-1: claims \`[qualified]\` while the code says ['fake', 'seam']` |
     | m6 | route refused (item 7) |
     | m7 | `table: line 273 is a table line OUTSIDE the one table …` |
     | m8, AC-9 deleted and counts regenerated | `AC-9: ratified in the floors file and has no row` |
     | m9a, m9b | `… a scope row names Phase 2..5 …` |
     | m10 | `R-S7.rail: evidence \`evidence/doors/nope/DOOR-0000.md\` is not a path in this tree` |

   - The maker's own plants are also REFUSED:
     - k1: `… \`test_the_LOOP_ENDS_nowhere\` is not defined in class LivingLoop …`
     - k2, AC-9 set to GREEN: four refusals, one of them `AC-9: GREEN with no mechanism`
     - k3, a row deleted without regenerating the counts: counts drift
   - Fourteen more lies, one for each sub-rule the self-check never plants, were all REFUSED as well:
     - `[absent]` with a mechanism; an integration with no tag; a tag with no `module::symbol`;
     - `unsettled:` with no reason;
     - `SUPERSEDED` pointing at itself; `SUPERSEDED` with no landing;
     - a floor naming another AC; an impossible floor date;
     - a mechanism in no form; an empty mechanism;
     - a witness not in the id form;
     - an absolute evidence path; an evidence path containing `..`;
     - no `## Counts` heading.
   - **My own lies, eight of them, all PASSED.** They are in A1, A3, A10 and A11:
     - OWN-1: G-A9-a moved from RED to AMBER;
     - OWN-2: R-S2.pin moved to GREEN;
     - OWN-3: a row deleted and the counts regenerated;
     - OWN-4: GREEN evidence given as the directory `evidence`;
     - OWN-5: G-A9-a moved to WAITS-FOUNDER;
     - OWN-6: SC-standing moved to SCOPE-PHASE-2;
     - OWN-7: R-S7.rail's witness given `@unittest.skip`;
     - OWN-8: G-LS-1 moved from RED to AMBER.
9. **The teeth, by sabotage (`sabotage_4533.py`).**
   - My own variants of the maker's ten were applied in memory to the module source, and the module's own three TestCase methods were run under each.
   - All ten went **RED**. Each failed as `test_the_SELF_CHECK_every_planted_lie_is_refused_by_name (lie='…')`, for S1 through S10. Examples:
     - S3 lets any `test*` def satisfy the witness; it failed on `lie='a witness test not defined'`.
     - S4 compares only the `rows:` line of the counts; it failed on `lie='a counts block typed by hand'`.
   - The control stayed GREEN at 3 tests. The maker's §2 claim that ten sabotages each go RED is confirmed. X1–X16 went GREEN: see A2.
10. **Shard placement, read-only.**
    - `discover()` found 124 modules, and `check_complete(mods, partition(mods, 6))` returned `[]`.
    - `test_capability_ledger` falls in **shard 1 of 6**, with 21 modules. The list matches the maker's §2 exactly. Shard sizes are `[21, 21, 21, 21, 20, 20]`.
    - The module is swept by `GLOB = "test*.py"` (`evals/statespec_shards.py:140`) with no edit to `evals/`. It is not slow: 0.3 s, with no container.
11. **Security.**
    - `audit_4533.py` ran the module's three tests under `sys.addaudithook`:
      - `net/subprocess events: []`
      - `walled opens: []`
      - the only repository files opened as data were `exchange/CAPABILITY_LEDGER.md`, `exchange/MERGED_FLOORS_PROPOSAL.md` and `packages/spine/worker.py`; everything else was imported modules.
    - `os.environ` was unchanged. `sys.path` gains the repository root, which is pre-existing behaviour from `test_console_route_guard.py:62`.
    - No database or network is reached: the run makes no socket event, and `psycopg` is never connected.
    - **Person data:** `packages.spine.pii.non_fictional_pii` returned `[]` on every line of both files. An email/phone regex found nothing. The only capitalised word pairs are "The Counts", "The Twilio" and "The Judge"; no person is named.
12. **§7's unsettled rows:** my reading of each is in A6.

## BLOCKING

- **B1. R-S7.token is GREEN on evidence that does not show its witness green.**
  - **The row.** `exchange/CAPABILITY_LEDGER.md:223` has two witnesses, `tests/test_notify_token.py::TypeLock::test_A_TOKEN_CANNOT_BE_BUILT_BY_AN_ORDINARY_CALLER` and `…::test_A_REVOKED_TOKEN_DOES_NOT_LOAD`. It cites one evidence path, `evals/records/redoor-d127-2026-08-25.md`.
  - **What the record says.** It names `test_notify_token` three times. Every mention is a file whose docstring was cured (`:35`, `:54`), never a run:
    - `grep -n -o -E 'test_[A-Za-z_]+' evals/records/redoor-d127-2026-08-25.md | … | uniq -c` gives `3 test_notify_token`, `2 test_notify_compose`, `2 test_console_ledger`, `1 test_console`.
    - Its two run statements are "Re-ran myself, one process: **150 tests OK** across the seven suites" (`:29`) and "one-process `python3 -m unittest` over the three modules: **Ran 96 tests, OK**" (`:58`). Neither lists its modules.
    - The three cured files include `confession.py`, which is not a test module, so "the three modules" cannot be read off the text.
  - **No other door fills the gap.** `git grep -l -E 'test_notify_token|notify_token' -- evidence/doors …` printed nothing. My run-marker scan printed `NORUN R-S7.token test_notify_token -> None`.
  - **Why it blocks.** By the charter, this is a GREEN row whose evidence path does not show the witness green. The ledger's own law (`:43`, "GREEN only by evidence a stranger can open") is not met for this row. Neither is the maker's §7, which says "Row evidence names door reports that ran the witness module green".
  - **The cure is one cell.** `evals/records/redoor-d122-2026-08-24.md:86` names the module in a green run: "GREEN reproduced: `python3 -m unittest packages.spine.tests.test_tenancy_guard test_notify_token test_notify_dispatch test_notify_compose` → **`Ran 69 tests in 80.231s / OK`**". Both witness defs predate that run: `git log -S` puts them first at `6bd02c19`, 2026-08-05. The alternatives are to cite a fresh door run, or to hold the row AMBER until one exists.
- **B2. Four GREEN rows — L-S1, L-S3, L-S4 and I-5 — have no witness in E\* or in the carve-out list. The ledger admits their witness to E\* by a rule the doctrine does not allow.**
  - **The witness.** Each of the four rows rests on `tests/test_living_loop.py::LivingLoop::test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT`. I-5's other witness, `test_worker_seams::ProcessEntryAnchors::test_the_PROCESS_ENTRY_anchors_with_the_local_TSA_and_SAYS_when_not`, is on the inventory's "driven through a public entry but ending in no §2 artifact" list and in no carve-out.
  - **Why it is outside the lists.** The loop-ends test was added in `e7cfdbb1` (U11e), after the inventory's tree `cc207fd5`: `git show cc207fd5:packages/spine/tests/test_living_loop.py | grep LOOP_ENDS` printed nothing. So it is not among §3b's 171 ids, and it is not in §4d.
  - **My classifier's output.** `classify_4533.py` prints `NOPE L-S1 :: test_living_loop::LivingLoop::test_the_LOOP_ENDS_… [NONE]`, the same for L-S3 and L-S4, and `NOPE I-5 :: … [NONE] ;; test_worker_seams::… [no-artifact]`.
  - **The ledger's own admission rule.** The header (`CAPABILITY_LEDGER.md:5`) says: "A test added after that inventory's tree (`cc207fd5`) counts as E\* only where the 4526 map classified it under the same rule".
  - **What the doctrine on `main` says instead.**
    - The set "is named, not assumed … and the list grows only by a dated append here" (`exchange/TESTING_DOCTRINE.md:18`).
    - "E\* grows only by a dated append here" (`:74`).
    - Ruling 110, recorded at §8.5 of the continuation's copy, keeps "E\* as §2 wrote it; the inventory's 171 tests rest on it unchanged".
    - No append admits this test: `grep -n LOOP_ENDS` over both copies of the doctrine printed nothing.
    - The brief's own definition (E\* is the §3b table, 171 tests) gives the same answer.
  - **The rows' substance is not in doubt.** I read the test against §2's letter, and it qualifies:
    - its public entries are the member's `POST /api/reports` (`test_living_loop.py:2441` → `_report` at `:672`) and the worker's own `beat` (`:2497`, `:2523`);
    - its artifact is the published verifier's verdict on the route-served export, run in its own process (`:2556`), with exit 0 and `GREEN:` asserted (`:2560-2562`).
  - **The cure is a records act, not a rewrite.** Either the hand makes a dated append to `exchange/TESTING_DOCTRINE.md` §8 admitting this test to E\*, and the ledger's header then cites that append instead of map 4526; or the four rows go AMBER until the append lands.

## Advisory

- **A1. The test checks a row's columns only when the row is GREEN. A hand can therefore move a row out of RED without the oracle noticing, and "no red row" is what triggers ruling 108.**
  - **What passes.** With the counts regenerated, each of these planted states produced no refusal:
    - OWN-1: G-A9-a moved from RED to AMBER (mechanism `—`, no witness, no evidence);
    - OWN-8: G-LS-1 moved from RED to AMBER (a loop row with floor `n/a`, so no AMBER condition holds by its columns);
    - OWN-5: G-A9-a moved to WAITS-FOUNDER (not an F-gated gap);
    - OWN-6: SC-standing, which is Phase 1 by ruling 113, moved to SCOPE-PHASE-2.
  - **The vocabulary overlaps.** AMBER's disjunct "its floor is `UNMEASURED`" (`CAPABILITY_LEDGER.md:30`) holds for every unbuilt `ac` row, so RED (`:34`) and AMBER overlap with no precedence stated.
  - **The design's clause is half-enforced.** Design §2.1's refusal "a row's `state` says BUILT while `witness` is empty" is enforced for GREEN alone (`test_capability_ledger.py:333-341`).
  - **Why it does not block.**
    - No current row exploits it: each of the five AMBER rows whose mechanism is `—` carries an `unsettled:` reason. They are G-LS-3, G-A2-d, R-S7b.store, SC-P1.dependency-register and SC-P1.judge-charter.
    - The maker does not claim this check.
    - The ledger's law "A state changes only by a landing whose door cites the witness" (`:42`) is the backstop.
  - **Suggested cure.**
    - State that RED dominates, and refuse it mechanically: a row whose mechanism is `—` and whose evidence is not `unsettled:` may be only RED, WAITS-FOUNDER with non-empty evidence, SCOPE-PHASE-n with non-empty evidence, or SUPERSEDED.
    - Extend ceiling (b)'s merge-base comparison so that a state leaving RED must bring a new witness or new evidence.
- **A2. Sixteen of the checker's sub-rules have no planted lie, so deleting any one of them leaves all three tests green.**
  - **Each rule works today.** Item 8's fourteen extra lies were each refused.
  - **But the sabotages survive.** Each in-memory sabotage X1–X16 printed `GREEN … (ran 3; failed: [])`.
  - **The most consequential gaps:**
    - X1 removes "GREEN with no mechanism". This is a brief-named failure mode, and one clause of the test header's own line 6.
    - X10 lets the floors-file regex in `Tree.__init__` (`:171-173`) read no AC. Rule 10 then goes silently vacuous: it fails open, because the self-check passes `required_acs={"AC-1"}` and never reads `Tree.acs`. Today `len(tree.acs)` is 16. By contrast, `Tree.routes` and `Tree.organs` fail closed when empty.
    - X15 and X6 cover supersession: a row superseded by itself, and a superseded row with no landing named.
    - X2–X4 cover the integration sub-rules.
  - **Suggested cure.** One `LIES` entry for each sub-rule, and `assertEqual(len(self.tree.acs), 16)`. The maker's "at least one [lie] per rule" (§6) holds only at rule granularity.
- **A3. The witness check is static, so it cannot see a witness that the loader would skip or never run.**
  - OWN-7 put `@unittest.skip('lost')` on R-S7.rail's witness in an in-memory AST: `check()` gave no refusal.
  - A module-level `def test_*` would satisfy the no-class witness form (`WITNESS`, `:93`; the scope choice at `:265`), but unittest never collects module-level functions. None exists today: `git grep -n -E '^def test' -- 'packages/spine/tests/*.py'` printed nothing.
  - Design §2.1 asks for "a `witness` test id is not in the loader". The AST check is stricter than the loader in one direction (an inherited test is refused) and looser in these two.
- **A4. The inventory and the map are cited by paths that are not in the tree, so a stranger cannot re-derive E\*/carve-out membership from `main`.**
  - `CAPABILITY_LEDGER.md:5` cites `exchange/investigations/capability-map-INV-4526.md` and `…/testing-inventory-INV-4507.md`. `exchange/investigations/` does not exist at `c797b721`.
  - The map's digest prefix matches the header: `shasum -a 256 … | cut -c1-16` gave `2483f33da7a73bfb`.
  - Ceiling (a) is disclosed. Landing both files is what lets its upgrade happen, and it would make the B2 class of check mechanical.
- **A5. The ledger's law line attributes to design §0 a completion scope that §0 does not state.**
  - **Completion.** `CAPABILITY_LEDGER.md:47` says: "Functional completion means no RED row within Phase 1's scope on the current `main`, by the oracle (design §0)". Design §0 says: "no red row within the committed scope (GROUNDWORK §6 Phases 1–5 as software; simulators named as such)".
  - **The records point both ways.** Map §5 item 26 leaves the claim's scope to the founder. Ruling 113's "not built before the completion claim" points to Phase 1 first.
  - **Readiness.** The line says readiness "also needs every floor measured, which means no AMBER `ac` row". §0 lists more: "the ledger green, the floors held, every claimed integration with current evidence, the full oracle green, the required independent reviews complete, the five roles' journeys walked".
  - **Suggested cure.** Quote §0 and name the open question. The SCOPE-PHASE-n state, which holds 17 rows, is what carries the difference.
- **A6. §7's six unsettled rows: whether AMBER with its reason is the honest state for each.**
  - **G-LS-3 (`:101`): honest as unsettled.** Map §5 item 14 is genuinely open. `notify/draft.py:8-10` calls step 2's absence "a disclosed narrowing". Two caveats:
    - The row overlaps SC-P2.criteria-v2 ("ratified doubt-expansion rules", SCOPE-PHASE-2).
    - It is unbuilt, and AMBER does not block the ledger's completion line (A1). It should be settled before any completion claim.
  - **G-A6-a (`:113`): AMBER is honest, but the reason understates the tree.** `packages/spine/tests/corpus_harness.py:2390` defines `wilson()`. `grade()` computes a Wilson interval per stratum, besides the zero-tolerance, macro ≥0.95, stratum ≥0.90, adversarial-share and language legs. No confusion matrix is computed: the word appears only in the docstring that quotes the floor. So the honest reason is "partly built"; the map's "NOT BUILT" is contradicted by the bytes.
  - **G-A2-d (`:107`): honest as unsettled; the conflict in the record is real.**
    - `dispatch.py:36-39` is the code's own words, "POLICY FLOORS — NEITHER BUILT NOR PREVIOUSLY DECLARED", from `e487f50d` (2026-08-05).
    - `test_policy_floors.py` came later (`bbe9ec85`, 2026-08-23). It drives E5.3's four floors, one of them through `run_send`.
    - The `policy-floors` waiver in `run_evals.py` was retired on 2026-08-29.
    - Whether E5.3's floors are the "policy floors" that ARCHITECTURE's action-plane lock re-verifies at the send worker (`ARCHITECTURE.md:615-616`) is not settled.
  - **R-S7b.store (`:238`): less honest than RED.**
    - The row itself says "It does not today", and its witness pins the absence (`test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM`). Nothing of the capability is built.
    - The open question is only whether it is owed (map §5 item 7). Ruling 100, in the same rulings file as 107, 108 and 113, puts "migrations' CHECKs" on the hand's side.
    - So the hand can settle it now: RED, or a presumed ruling that moves it.
  - **SC-P1.dependency-register (`:256`): the record settles more than the reason says.** `3_Engineering.md:2156` reads "Dependency register (E5.7): ⚠ Stub — first entry at the first pinned dependency", and `GROUNDWORK.md:400` reads "dependency register live from Phase 1 (E5.7)". It is in Phase-1 scope and recorded as a stub. That is RED, or AMBER as "partly built" citing `:2156`, not unsettled.
  - **SC-P1.judge-charter (`:257`): AMBER with its reason is acceptable.** The charter is owed only before a feature that can judge a person, and the waiver at `evals/run_evals.py:152-158` names it.
- **A7. One door's could-not-verify is applied to some rows but not to others that share the same OpenSSL path.**
  - Door 4506 recorded it could not verify "OpenSSL 3.0.x (CI's)", and door 4510 "The gate on Linux / CI `ubuntu-latest` … A real Ubuntu binary was not run".
  - L-S8 and I-11 cite this and are AMBER. Both also have other reasons.
  - The GREEN rows whose witnesses drive the same OpenSSL path do not mention it: R-S8.tamper, R-S8.truncation, R-S8.egress, I-5, and L-S1/L-S3/L-S4 through the loop-ends test's CLI run.
  - The oracle runs every shard on `ubuntu-latest` on every pull request, which likely closes the could-not-verify. If so, a row should say that; otherwise the could-not-verify should be applied uniformly.
- **A8. Some cited door runs used trees that differ from `main` on the verifier path, and one August citation reaches its module only through a chain of lines.**
  - **Door 4522's tree is not on `main`.** It ran at `64b004d7`, and `git merge-base --is-ancestor 64b004d origin/main` is false: R-1 landed re-cut as `1ff71846`. `git diff --stat 64b004d origin/main` shows 49 files, among them `verifier/verify_libration_export.py` (328 lines changed) and `packages/spine/proof/verify.py` (244).
  - **So these rows' evidence predates the proof-chain landings.** Rows citing only 4522 for `test_living_loop` (L-S5, R-S2.funded-key, R-S2.spend, R-S2.malformed, R-S7.expired, R-S7.rail) were evidenced against the verifier as it stood before them.
  - **Two citations predate the loop-ends test.** Doors 4426 and 4454 ran `test_living_loop` at 18 tests (`DOOR-4426.md:72`, `DOOR-4454.md:54`), before that test existed. For L-S4 and I-5, only door 4522 (19 tests) covers the witness.
  - **R-S8.immutable reaches its module by a chain.** `redoor-d124` says:
    - at `:25`, that the census is `test_schema_immutability.py:378`;
    - at `:67`, "the three modules … Ran 19 tests … OK (the census that failed at tip under v1 now passes)".
  - **Why this is not an overclaim.** The oracle re-runs every witness on every landing, so none of this claims more than the tree holds. It is thin evidence, and a later landing can refresh it.
- **A9. Adding the module reshuffles the partition, and only shard 1 has been run.** The round-robin partition of 124 modules, compared with and without `test_capability_ledger`, moves **111** modules to a different shard. The maker ran shard 1 (501 tests OK, by its own report). The other five shards run in their new composition for the first time in the landing's CI.
- **A10. Evidence and floor-record paths are checked against the working tree, not the tracked tree, and any existing path counts.**
  - OWN-4 gave a GREEN row the directory `evidence` as its evidence: no refusal.
  - `(REPO / path).exists()` (`:312`) would also accept an untracked local file, or a walled directory present in someone's checkout. CI's fresh clone would refuse such a path, but a local run would not.
  - Suggested cure: existence by `git ls-files`, and a refusal of the walled prefixes.
- **A11. Ceilings (a) and (b) hold exactly as disclosed.**
  - OWN-2: R-S2.pin, whose witness is isolated, flipped to GREEN: no refusal.
  - OWN-3: R-S7.rail deleted and the counts regenerated: no refusal.
- **A12. Rulings 115–118, given after this unit, will move rows. That is the hand's later append, not this unit's defect.**
  - Ruling 116 answers the question G-J1-b waits on: the ruling is per-channel STOP, and the email opt-out link becomes the hand's engineering.
  - Ruling 115 (the machine's `done` stays) bears on L-S4.close and G-LS-2.
  - Ruling 117 adds a reporter-facing triage row after U11i.
  - Ruling 118 bears on L-S7b and AC-15.

## Could not verify

- **No witness module and no shard was run by me.** Every "ran green" above is the cited door's word, checked for internal consistency, the module named, and the def existing at that door's tip. Whether the five reshuffled shards (A9) are green is left to the landing's CI.
- **CI's `ubuntu-latest` OpenSSL 3.0.x behaviour for the verifier witnesses.** CI logs are not in the tree.
- **The August records' tips are not pinned in their text.** I established only that the witness defs predate those runs, not that the bytes the runs saw equal today's.
- **The map and the inventory, beyond the rows I sampled.** I took the inventory's §3b and §4d as its own mechanical output. I did not re-trace a test's entry and artifact except for the loop-ends test (B2).
- **Not run, because the brief does not name them:** `evals/check_landing.py`, the full oracle, and anything on the never-line. The maker reports `check_landing` clean at `c797b721`. I did not inspect the maker's worktree.

Cost: this worker only; the harness counter went from 15,000,000 to about 14,689,000 tokens remaining, which is about 0.31M tokens. No agents were spawned. One worktree (mine) is left clean and detached at `c797b721`. My scratch is `…/scratchpad/4533/`: the scripts audit, classify, evidence, plant, ran, sabotage and tips (each suffixed `_4533.py`), plus four `.txt` files for the counts and the gap joins.

REFUSED

## Re-check (245b27a6)

*Door 4533, 2026-09-24 21:58 UTC (2026-09-25 03:28 IST). What I did:*
- *I ran `git -C …/door-4533 fetch -q origin && git -C …/door-4533 checkout -q 245b27a6`. `git ls-remote` gives `245b27a6d4aef7d7446b3047d9c3e63c12ec8ded` for the maker's branch, and `origin/main` is still `2a52b6a9`.*
- *I read the maker's §11 as a claim and re-ran every check in memory, as before. My new scripts in `…/scratchpad/4533/` are `plant_r2_4533.py`, `sabotage_r2_4533.py` and `classify172_4533.py`.*
- *At the end `git status --porcelain --ignored | wc -l` gave `0`.*
- *I spawned no agents and changed nothing on the branch. The original verdict above stands as written, and this section is appended.*

### What the re-check measured
1. **The diff, the bytes and the counts.**
   - `git diff --stat origin/main..245b27a6` gives `2 files changed, 1042 insertions(+)`, on the same two files and nothing else. Over the cure alone, `c797b721..245b27a6` gives `294 insertions(+), 46 deletions(-)`.
   - The files measure 316 lines / 77,899 bytes / `f9448807652e3d68` and 726 / 36,143 / `dab8cb5c2375635d`. Both match the maker's §11.1.
   - `python3 -m unittest packages.spine.tests.test_capability_ledger -v` gives `Ran 3 tests in 0.384s` / `OK`.
   - `__main__` against the fenced block: `diff` exit 0. The block reads rows 200; GREEN 54, AMBER 58, RED 58, WAITS-FOUNDER 13, SCOPE-PHASE-2 12, SCOPE-PHASE-4 2, SCOPE-PHASE-5 3, SUPERSEDED 0. An independent `awk` count agrees.
   - No row was deleted: the row ids are identical at `c797b721` and `245b27a6`, 200 each.
2. **Which rows moved, and why** (by `parse()` at both tips).
   - Hedged, GREEN → AMBER: L-S1, L-S3, L-S4, I-5, R-S8.tamper, R-S8.truncation, R-S8.egress.
   - Rule 13, GREEN → AMBER: R-S8.immutable.
   - A6, AMBER → RED: R-S7b.store, SC-P1.dependency-register.
   - Same state, other columns changed: L-S5 (its `organ:stale` moved out; the stale clocks are J-2.unavailable's, which is AMBER and still carries `organ:stale`), G-A6-a (now "partly built", with no `unsettled:`) and R-S7.token (its evidence).
   - The movement sums: GREEN −8; AMBER +8 −2; RED +2.
3. **E\*/carve-out membership of the 54 GREEN rows.**
   - Under 172, with the loop-ends test added by doctrine §8.7: all **54 `OK`**, and no GREEN row's counted witness is only a `HEDGED` one.
   - Under the original 171 alone: also **54 `OK`**. So no GREEN row now depends on §8.7.
4. **GREEN evidence.**
   - My run-marker scan (`ran_4533.py`) gives **58 of 58 (row, module) pairs `RUN`, 0 `NORUN`**. R-S7.token resolves to `redoor-d122-2026-08-24.md:86`.
   - `tips_4533.py` shows every GREEN witness `def` exists at the tip of a door that ran its module. The two R-S7.token defs are the exception: they are evidenced by the August record d122, and predate it (`6bd02c19`, 2026-08-05).
   - **My tip map for door 4471 was wrong in the first pass.** I used `3f0d8c1c`, which was `origin/main` at that door's fetch. The reviewed tip is `92bed13b` (`DOOR-4471.md:1`, `:17`), as the cured header says. The reopen witness exists there too: `git show 92bed13b:…/test_console_holds.py | grep -c 'def test_the_REOPEN_door…'` gives `1`.
5. **The hedge, applied uniformly.**
   - The code that calls `openssl` is `proof/tsa.py`, `proof/verify.py`, `store/anchor.py`, `worker.py` and `verifier/verify_libration_export.py`. Fourteen test modules reference it.
   - Of the GREEN rows' witness modules, only `test_console_ledger` and `test_living_loop` are among those fourteen.
     - The `test_console_ledger` witnesses are route refusals.
     - The `test_living_loop` witnesses other than the loop-ends test beat with `sign=None` or a `b"fake-token"` signer (`test_living_loop.py:527-535`, `:1103`, `:1108`).
   - So by reading, no remaining GREEN witness drives the hedged path. I did not run them.
   - Rule 14 refuses a GREEN row whose every witness is `HEDGED`. L-S5 stays GREEN on its two `test_console_dispatch` E\* witnesses, with the loop-ends test listed but not counted.
6. **Re-planted in the real ledger** (`plant_r2_4533.py` plus inline checks).
   - **Refused (22):** the maker's ten, m1–m10, and its three, k1–k3. The route, symbol, migration and witness-module lies, d1–d4; d1 is re-aimed at J-2.unavailable's `organ:stale`. And these, with the refusal each gave:

     | lie | refusal |
     |---|---|
     | OWN-1 | `G-A9-a: AMBER with no mechanism and no \`unsettled:\` reason — an unbuilt row is RED (RED over AMBER)` |
     | OWN-4 | `… is not a tracked file (\`git ls-files\`; a directory or an untracked file is not evidence)` |
     | OWN-5 | `… is not one of the map's thirteen F-gated gaps` |
     | OWN-6 | `SC-standing: \`SCOPE-PHASE-2\`: this row is Phase 1 by ruling 113 of 2026-09-25` |
     | OWN-8 | `G-LS-1: AMBER with no mechanism …` |

   - **Still passing:**
     - OWN-2 and OWN-3: ceilings (a) and (b), as disclosed.
     - OWN-7, a skipped witness: see the A3 row below.
     - New plants that generalise A1: NEW-1 to NEW-6, in A15.
7. **Sabotages** (`sabotage_4533.py` as before; `sabotage_r2_4533.py` for moved hunks and the new rules).
   - **RED:** S1, S3, S5–S9; X1–X11 and X13–X16. S2′, S10′ and X12′ are re-spelled because the rule text moved; all three are RED. The maker's own s4, the compare removed, is RED.
   - **The cure's new rules, all RED:** R10 (the floors check failing closed); R11a–e; R12a–c, where R12b re-spells the check as `exists()`; R13a and R13d; R14a.
   - **GREEN, meaning the sabotage survives:** S4 and S4b (the counts compared in part only), R13b, R13c and R14b. See A14.
   - The control is GREEN, 3 tests.
8. **The shard, and security.**
   - `discover()` gives 124 modules; `check_complete` gives `[]`. `test_capability_ledger` is in shard 1 of 6, as is `test_suite_integrity`.
   - The audit hook over the module's run recorded one subprocess, `('git', ['git', '-C', '…/door-4533', 'ls-files', '-z'])`. It recorded no socket event and `walled opens: []`.
   - The files the run opened as data are the ledger, `MERGED_FLOORS_PROPOSAL.md` and the eight GREEN evidence files. The eight are `redoor-d122` and DOORs 4464, 4522, 4430, 4450, 4471, 4455 and 4472.
   - The new import `from tools.session import NEVER_OPEN, NEVER_OPEN_SUBSTR` reads two constants, `('/sheets/', '/exchange/founder-lane/', '/exchange/sealed-lane/', '/crucible/ANSWERS')` and `('DOSSIER', '.env')`.
   - CI runs the oracle in the `actions/checkout` tree (`ai-code-gates.yml:48`, `:108`), where `git` is present. The image runs no tests.
   - **Person data:** `non_fictional_pii` returns `[]` on every line of both files. The email/phone regex finds nothing. No person is named.

### Each finding's new state

| finding | state at `245b27a6` | evidence |
|---|---|---|
| B1 | **CURED** | R-S7.token cites `redoor-d122-2026-08-24.md` (`:86`: `… test_notify_token … → Ran 69 tests in 80.231s / OK`). Rule 13 now refuses a GREEN row whose evidence has no green-run line for a witness module. It is red first (maker, `cure-red-B`) and bites: my R13a and R13d are RED. My scan finds 58/58. |
| B2 | **CURED** | No GREEN row rests on a test outside the named E\* and the carve-out list: 54/54 `OK` under 171 alone. The header now admits E\* growth only by a dated doctrine append (`CAPABILITY_LEDGER.md:7`). The four loop-ends rows are AMBER under the hedge. See A16 for the append itself. |
| A1 | **PARTLY CURED** | OWN-1, OWN-5, OWN-6 and OWN-8 are refused; rule 11 has four sub-rules, each sabotage RED. The class remains open beyond the pinned rows: A15. |
| A2 | **CURED for X1–X16** | Every X sabotage is RED. The cure left new survivors, among them a regression on the counts compare: A14. |
| A3 | **CLOSED by the neighbouring guard, by reading** | `test_suite_integrity.py:218` (`test_NO_test_is_SKIPPED_or_EXPECTED_to_FAIL`, which asks the object for `__unittest_skip__`) and `:169` (`test_NO_test_is_STRUCTURALLY_UNREACHABLE`) ride shard 1 with the ledger test. I did not drive them. |
| A4 | **UNCHANGED, as disclosed** | The map and the inventory are still not in the tree. The header now says they land with the seventh records landing. Doctrine §8.7 is not on `main` either (`git show origin/main:exchange/TESTING_DOCTRINE.md \| grep -c 8.7` gives `0`). |
| A5 | **CURED** | `CAPABILITY_LEDGER.md:88` quotes design §0 verbatim: a byte comparison with `THE_MEASURING_SYSTEM-2026-09-25.md:6` printed `VERBATIM`. `:90` names map §5 item 26 as his. `:92` quotes readiness as §0's full set. |
| A6 | **ACTED ON** | R-S7b.store → RED (`:283`). SC-P1.dependency-register → RED, citing `GROUNDWORK.md` and `3_Engineering.md` (`:301`). G-A6-a → AMBER "partly built", with the Wilson and confusion-matrix facts (`:158`). G-LS-3, G-A2-d and SC-P1.judge-charter keep `unsettled:`, which I judged honest. |
| A7 | **CURED, uniformly** | See item 5: 7 rows went AMBER, and each names the could-not-verify in its capability. `HEDGED` is kept by hand, as disclosed ceiling (e). |
| A8 | **CURED in the header** | The door trees are listed (`:9-28`). I spot-checked ten against each door's own header, and each names its listed tree. 4522's `64b004d7` is marked as not an ancestor of `main`. R-S8.immutable went AMBER rather than resting on d124's chain, which is the conservative reading. |
| A9 | **UNCHANGED** | The partition is unchanged, since the module name is the same. The five reshuffled shards meet their composition first in the landing's CI. |
| A10 | **CURED** | Existence is checked by `git ls-files` (`_tracked`). Walls are refused by `NEVER_OPEN`. An empty listing fails closed. R12a–c are RED. The one subprocess is local and read-only. |
| A11 | **UNCHANGED by design** | OWN-2 and OWN-3 pass, as disclosed. |
| A12 | **UNCHANGED** | This is the hand's later append. |

### Blocking (re-check)

**None.** No GREEN row lacks an E\*/carve-out witness, a mechanism that resolves, or a named green run in its evidence. No gap row is GREEN. The counts are recomputed. Every tooth the maker's §11 claims turns RED under its sabotage: s1–s10, X1–X16 and the new rules, all RED in my runs. The test is swept by shard 1 and takes 0.38 s. It reaches no database or network and opens no walled path. No person is named.

### Advisory (re-check)

- **A13. Rule 13's green-run marker matches a module's bare short name, and that admits false positives. Today's GREEN rows do not rely on one.**
  - **The probe.** Across the 44 tracked door reports, 24 (door, module) pairs pass `_ran_green` on the short name alone, without the module's full name.
  - **Two false examples:**
    - `DOOR-4494.md:114` passes for `test_intake`, via "`spine-intake-test-pg-4494` … rc=0";
    - `DOOR-4457.md` passes for `test_route`.
  - **Today's rows are sound.** Eight of today's GREEN (row, module) pairs pass by the short name. All eight rest on `DOOR-4522.md:138`'s explicit list, "14 more tip modules ran, also all `OK`: access_matrix, … api, … cascade_cancel …", which records a true run.
  - **Suggested cure.** Require the full module name, or accept the short name only inside a list line of that shape. Ceiling (f) names the door-tree limit, not this one.
- **A14. Five sabotages of the cured checker survive; one of them is a regression the cure introduced.**
  - **S4, the regression.** S4 compares only the `rows:` line of the counts. At `c797b721` it was RED; now it is GREEN. The counts lie still types `rows: 5`, but the fixture grew to 9 rows (`_ROWS`), so the lie differs on the rows line itself.
  - **S4b** ignores the `state` lines, and survives for the same reason.
  - **Neither is a behaviour gap today.** The real compare is whole (`:383-389`), and the maker's s4, with the compare removed, is RED.
  - **R13b** drops the `"FAIL" not in line` exclusion: no lie plants a failing run line.
  - **R13c** empties the `GREEN_RUN` regex: the rule-13 lie's evidence never names the witness module, so the marker itself is unwitnessed.
  - **R14b** stops the module-wide `HEDGED` keys from matching: the only hedge lie uses the exact loop-ends key.
  - **Suggested cure.** Make the counts lie keep `rows: 9` and change one `state` line. Add three lies: a door line `test_console_holds rc=1 Ran 27 tests FAILED`; a line naming the module with no marker; and a GREEN row whose only witness is a `test_third_party_verifier` test.
- **A15. A1's class is closed only for the rows it pins. A hand can still take a Phase-1 row out of RED while the oracle stays green.**
  - **What passes.** Planted in the real ledger with the counts regenerated, each of these gave `[]`:
    - NEW-1: G-A9-a → `SCOPE-PHASE-2`;
    - NEW-2: AC-9 → `SCOPE-PHASE-3`;
    - NEW-3: G-LS-1 → `SCOPE-PHASE-2`;
    - NEW-4: G-A9-a → `SUPERSEDED→AC-9`, with evidence `GROUNDWORK.md`;
    - NEW-5: G-A9-a → AMBER with `unsettled: x`;
    - NEW-6: G-A9-a → AMBER naming an unrelated real mechanism, `packages.spine.worker::beat`.
  - **Where the rule and the text part.** `PHASE_ONE` pins only `SC-standing`. The vocabulary says SCOPE-PHASE-n "is never allowed for a row the rulings put in Phase 1", yet the sixteen ACs and the map's Phase-1 gaps are not pinned.
  - **Why this is advisory.** No current row exploits it: the 17 SCOPE rows are SC-P2/P4/P5.\*, I-9, I-12 and I-13. And the landing law is the backstop.
  - **Suggested cure.**
    - Refuse `SCOPE-PHASE-n` on every `ac`, `loop` and `journey` row and every `G-` id.
    - Refuse `SUPERSEDED→` onto a row that does not name the superseded row's capability.
    - Settle the `unsettled:` rows before any ruling-108 claim.
- **A16. Doctrine §8.7, the hand's text and not the maker's, is not on `main` at this tip, and its last sentence is contradicted by the cured ledger.**
  - Its last sentence says "I-5 is GREEN by the loop-ends witness alone", but the cured ledger holds I-5 AMBER under the hedge (`CAPABILITY_LEDGER.md:230`).
  - Its "E\* is now 172 tests in 25 modules" is right: the loop-ends test's module was already one of the 25.
  - Nothing GREEN rests on §8.7 (item 3). Still, the append should say I-5 is AMBER by the hedge before it lands, and it should land with or before this ledger, so the header's citation resolves.

### Could not verify (re-check)
- **As in the first pass, I ran no witness module and no shard.** The maker reports `test_capability_ledger` with `test_suite_integrity` green (`Ran 9 tests … OK`); I did not reproduce that pair. Whether the five reshuffled shards are green is the landing CI's to show.
- **The hedge's completeness is established by reading only.** It rests on which tests reach `openssl`. I did not trace any GREEN witness at run time.
- **A3's closure rests on reading `test_suite_integrity`.** I did not drive a skipped or module-level witness through it.
- **Not run:** `check_landing`, which the maker reports clean over 7 commits and 1042 lines. I did not check the new commits' trailers.

Cost of the re-check: this worker only. The harness counter went from about 14,674,000 to about 14,597,000 tokens remaining, about 0.08M tokens. No agents were spawned. My worktree is left clean and detached at `245b27a6`.

SAFE
