*Saved verbatim by the orchestrating hand from worker 4962's SubagentHandback message (; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:14 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# INVESTIGATOR 4962: AC-5 to AC-8, measured at main `a2eed0dfb`

**How I measured.** I worked in a scratch `git archive` of `a2eed0dfb` with the walled paths left out unopened. That copy has 1,755 files: main tracks 1,798 and 43 sit under the walls (both counts from `git ls-tree -r --name-only`). I gave the copy a throwaway `git init` + `git add -A` so the `git ls-files` scans could run. `web/node_modules` was copied from the main checkout, not installed with `npm ci`. Against the lock it shows 0 version mismatches and 23 lock entries missing; I did not examine those 23. The ratified text is MFP, short for `exchange/MERGED_FLOORS_PROPOSAL.md`, plus ruling 96's amendment at MFP:99-125. At the end, 0 containers named 4962 were left, the scratch copy was deleted, and the worktree was untouched.

## AC-5
**Ratified text (MFP:57):** "200 runs in the founder lane's two modes (onset begins breaker-CLOSED per D-055 canon) with the sealed lane's five failure shapes distributed across both modes; ≤5.0s maximum per report (the promise is to the individual), p95 reported, zero silent loss, zero ordering inversion of tripwire/LEP priority."
**Also binding:** MFP:108-113 (the pinned small box, a separate load generator, warm-up, preloaded data, three runs with the worst graded) and law 2's run record (MFP:29-33). GROUNDWORK.md:238 and 274.

- **≤5.0s landing, starting breaker-CLOSED — AMBER.** `test_pipeline.py:452` (a healthy 2.0s U1, then a blackhole) and `:2565` (a hang at U1) each assert a landing between 3.5s and 5.0s. Each is a single run on a stubbed provider, and the test composes the path itself (`:2600-2603`). The budget is `card_landing_seconds` 4.5 (`pipeline.py:107`).
- **200 runs × 2 modes × 5 shapes — RED.** The breaker mechanics have unit tests (`:873`, `:996`). There is no campaign and no fault-injecting provider.
- **Maximum and p95 reported — RED.** Nothing reports them.
- **Zero silent loss — RED.** Nothing measures it at volume.
- **Zero tripwire/LEP inversion — AMBER.** Queue order has unit tests (`test_console.py:2210`, `:745-811`), but they do not run under load.
- **Pinned box, load generator, warm-up, preload, 3 runs, run record — RED.** None exists.

**Run:** `test_pipeline` → `Ran 82 tests in 73.142s` / `OK`.
**Ledger:** ledger:141 is AMBER, "timed only in isolation, on a stubbed call". It agrees.

## AC-6 ★
**What was ratified for the ★ (MFP:4-5, 72-74):** "AC-6 = 824 + the grading law".
**Ratified text (MFP:58):** "RATIFY 824 (sealed allocation) AS THE CORPUS + the founder lane's GRADING LAW (100% on hard-invariant/emergency/wrong-recipient/shield classes; ≥95% macro on adjudicated outputs; no stratum below 90%; Wilson intervals + raw confusion matrices; ≥25% adversarial; language floors)." The founder lane's language floor reads "top-3 languages ≥30 each". GROUNDWORK.md:239 and 275.

**Coverage, from the harness's own `coverage_report(load())`:**
- 13 corpus files hold 179 cases.
- 157 count against the 824, leaving 667.
- 36 of the 49 strata are empty: u3 0/96, u5 0/80, u8 0/96, composer 0/96.
- 22 cases do not count: 19 in the two derived strata and 3 AC-14 references (157 + 19 + 3 = 179).
- Languages: en 158, es 13, zh-Hans 3, ar 3, ko 1, vi 1. Adversarial: 106 of 179.

**Clauses:**
- **824 cases — RED.** 157 of 824.
- **The sealed allocation — AMBER.** `RATIFIED_STRATA` sums to 824 (`corpus_harness.py:149-208`), but it was transcribed from a walled file and I cannot check it.
- **100% on the zero-tolerance classes — AMBER.** The code is at `:2438`. The mapping from the risk classes to step strata is described in the code as "a judgment nobody has ruled" (`:246-253`). One of those strata, `u4.person_implicating_raise`, holds 0 cases.
- **Macro ≥95%, stratum ≥90%, Wilson, adversarial ≥25% — the code is GREEN** (`:2390`, `:2445-2459`). There has been no graded run of 824 against them.
- **Raw confusion matrices — AMBER.** The code keeps only passed/failed counts per stratum (`:2473`).
- **Language floors — RED.** `:2464` checks the first three language codes alphabetically, not a ruled top 3. Only en reaches 30.
- **Runs in CI, regression red in CI — AMBER.** It runs in structural mode only, which "catches a REWRITE but not a WRONG JUDGMENT" (`test_corpus.py:2254`).
- **Graded live run — RED.** The last record, `evals/records/the-47-split-2026-08-28.json`, ran 59 cases and passed 28. The live seam refuses without a key. Rulings 251 and 253 put the Claude-graded run inside Phase 1.

**Run:** `test_corpus` → `Ran 53 tests in 30.539s` / `OK`; it prints "authored (countable): 157" and "REMAINING OF 824: 667".
**Ledger:** ledger:142 says "179 of 824", and G-A6-b at ledger:170 says "remaining 645". Both count every loaded case, so they overstate by 22 against the harness's own definition.

## AC-7 ★
**What was ratified for the ★ (MFP:5, 75-76):** "AC-7 = full manual depth + CDC ≥90".
**Ratified text (MFP:59):** "Sealed depth + founder-lane instruments: the 50-row matrix, exhaustive automated scans, 24 journeys × 3 modalities (72 runs), all 4 AT pairs, 6 degraded profiles — PLUS the CDC Clear Communication Index ≥90 on every outbound template and the one-bar network profile." The sealed lane also carries FK ≤8 and ≥95% of sentences ≤20 words. GROUNDWORK.md:240 and 276-287.

**What a machine can measure on main:**
- **Axe — AMBER.** `web/src/a11y.test.tsx:264-349` scans three routes (/, /console, /emergency-help) plus the console's degraded state, in jsdom. It does not cover states × breakpoints, because jsdom gives every box 0×0 (`:391-403`). `/n/{token}` and `/stop-email` are not scanned.
- **Focus moved to the result, and the live-region announcement — AMBER.** Both are tested for intake only (`:173-210`). No test covers a console approval announcement or focus on route change.
- **FK and sentence length — AMBER.** The check covers `web/src/**/*.tsx` only (`test_readability_floor.py:301`). The templates were measured once, in a comment (`:19-23`), and nothing guards them. Whether the ≥95% applies pooled or per surface is open (`:187-192`).
- **The ten console acts with no screen — RED.** `test_journey_2_operator_accepts.py:191-193` lists them, and the scan at `:712-717` still finds them all undrawn.

**What only a human run can give, with no record on main:** `design/ACCESSIBILITY_MATRIX.md` exists (landed ccebbdf52) and has 50 rows (30 A, 20 AA); every row is NOT VERIFIED. There is no record of the 72 runs, the 4 AT pairs, the 6 degraded profiles, the one-bar profile or the CDC ≥90 scores. **RED.**

**Runs:** web suite → `Test Files 11 passed (11)` / `Tests 371 passed (371)`; `test_readability_floor` → `Ran 4 tests` / `OK`; `test_journey_2_operator_accepts` → `Ran 1 test in 21.380s` / `OK`.
**Ledger:** ledger:143 is AMBER, which agrees. Its wording overstates twice. "axe on every surface" is wrong because the server pages are not scanned. "the CDC readability floor on the templates" is wrong because CDC is not automated (`test_readability_floor.py:157-162`) and the guard covers web/src, not the templates. G-A7-c (ledger:174, "The 50-row WCAG matrix document", RED) is stale: the document has been on main since 2026-09-28, though it declines to promote the row itself (matrix:13).

## AC-8
**Ratified text (MFP:60):** "Sealed's 24 per-gate meta-tests (superset of the per-command mutations) + the founder lane's empty-command-list harness mutation + the full 1,440-case injection corpus … 12/12-equivalent mutation adequacy is implied: every meta-test's red case must make the aggregate red." The sealed lane's 24 are "6 GATE_CHECKS × 4: passes / absent / nonzero / falsely-reported". GROUNDWORK.md:241 and 288-294.

- **Six checks executed or waived, and not-found is a FAILURE — GREEN on GROUNDWORK's text.** Four are wired (`run_evals.py:120-147`). Two are waived (`:153-184`), dated 2026-08-19 and citing vault f17bd89, which I did not read. A missing command fails (`:269-278`). This is tested by T7, T8 and T8b (`test_section22_seal.py:338`, `:368`, `:437`).
- **The four wired modules — GREEN in scratch.**
  - test_console_notices: 12 tests OK.
  - test_understand: 42 OK.
  - test_policy_floors: 5 OK.
  - test_fictional_register: 13 OK. Its first run gave 5 errors because `git ls-files` exited 128 (no repository); it went green once the scratch copy was indexed.
  - test_pii: 18 OK.
- **Full oracle green — NOT ESTABLISHED.** I did not run it. STATE:268 says R-2's gate was GREEN in a fresh clone; that capture is not on main.
- **24 meta-tests — RED.** Only three generic runner tests exist.
- **Empty-list mutation — AMBER.** The guard at `run_evals.py:324-327` has no test that drives it. Emptying GATE_CHECKS does turn T8 red (`:394`).
- **1,440-case injection corpus — RED.** Seven drafted cases sit in `exchange/worst-case-cases-2026-09-03/wc_D_…`, and no test uses them.

**Runs:** `test_section22_seal` → `Ran 12 tests` / `OK`; `test_gate_shards` → `Ran 15 tests` / `OK`.
**Ledger:** ledger:144 is AMBER, which agrees.

## Open lists for the founder
1. AC-5: the CPU and memory pins for the small box. Ruling 96 (RULINGS_2026-09-24.md:1342) names none.
2. AC-5: how many runs each of the five shapes gets in each mode, plus the warm-up and the preload scale.
3. AC-6: which strata are the zero-tolerance classes (`corpus_harness.py:246-269`).
4. AC-6: which three languages are the "top-3".
5. AC-7: what the 24 journeys are (GROUNDWORK names 8), what the 3 modalities are, which browser and platform go with each of the 4 AT pairs, what the 6 degraded profiles are, and which WCAG 2.1 edition applies (the matrix chose 2018 and says that was not his choice, at :9).
6. AC-7: whether the ≥95% applies pooled, per surface or per template.
7. AC-7: whether CDC is scored on the DRAFT templates, given that ruling 251 keeps the final wording in Phase 2.
8. AC-8: what a "falsely-reported" test means, how the 6×4 applies to the two waived rows, and what the 1,440 corpus's 9 surfaces and 8 families are.

## What an unlanded branch closes
No ledger row or state note names a branch for these four floors, so I read no branch tip. The corpus-sweep branch (STATE:264) fixes a RED caused by the test environment in nested checkouts. It closes no clause above.

## What needs a human run
- AC-7 needs these runs: the 72 journey runs, the 4 AT pairs, the 6 degraded profiles plus the one-bar profile, verification of all 50 matrix rows, and CDC ≥90 scores for every template.
- AC-7 also has parts a machine could cover but nothing on main does yet: layout-browser scans, axe on the server pages, console focus witnesses, a templates guard, and the ten screens.
- AC-6's live grading needs his key (ruling 256).
- AC-5 needs his pins.

## Could not establish
- Whether the full oracle is green at `a2eed0dfb`.
- Whether `RATIFIED_STRATA` matches the walled sealed lane.
- The vault waiver record.
- Whether items 3 and 6 were ruled after their cited dates.
- Why 23 lock packages are absent from the copied `node_modules`.
- The person-data scan ran over 1,755 files, not main's 1,798.

REPORT-ONLY
