*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# DISPOSITIONS — G2b (criteria + the state model), ruling 99's fan-out, wave 2 (INV-4542)

*Investigator 4542 (report-only; Claude Opus 5.5). I made nothing that lands and changed no committed file: every sabotage σ was applied in my own detached worktree `~/Work/.libration-platform-worktrees/inv-4542`, run, and reverted with `git checkout -- <file>` before the next; the driver (`scratchpad/4542/sab.py`) refuses to start a σ unless `git status --porcelain` is empty, asserts every σ is exactly one hunk (`git diff -U0` shows one `@@`) and outside `tools/session.py`'s `SEALED` list, and checks the tree again after. `git status --porcelain` was empty after every σ and is empty now; `spine-intake-test-pg-4542` is absent (`docker ps -a --format '{{.Names}}' | grep -c 4542` → 0). I spawned no agents; no σ touched a sealed path; no walled path was opened. Evidence root (named `S/` below): `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/4542/` — the σ definitions (`sig_model.py`, `sig_crit.py`, `sig_extra.py` → `sigmas.json`), each σ's diff and run records (`sigma/<σ id>/<σ id>.diff`, `{A,B,Bx,C}_<module>.{json,log}`, `meta_<phase>.json`), the ledger (`ledger2.jsonl`, `brest.jsonl`), the trace (`trace/`, `lines/`), the plans (`plans.json`), and the verdict scripts (`final_disp.py`, `verdict_notes.py`, `render_*.py`). The session was stopped twice by the harness's usage limit (HTTP 429, the coordinator's notes); the background runs kept going, and two runs interrupted by my own restarts were set aside and re-run whole (§1).*

**At a glance.** On `origin/main` `d68cc7ad`: **280 σ** over G2b's five owned files (`criteria/expand.py`, `criteria/people.py`, `statespec/model.py`, `statespec/explore.py`, `statespec/table.py`). **250 reddened at least one test; 22 reddened nothing on any covering test; 4 edit code no test executes or a branch no test enters; 2 were void and re-run correctly; 2 are equivalent mutants.** Of the **334 tests** in G2's 12 modules, the **169 in my seven modules** dispose as: **KEEP (§5) 34 · KEEP 114 · FOLD into E 10 · DELETE naming E 4 · UNDECIDED 3** (each "DELETE — nothing caught" unless G5's or G3a's ledger shows a σ that reddens it) · **for G6's ledger 4** (SQL, no product Python). Of the **165 in 4541's five modules**, **25 are KEEP** because a G2b σ is their sole witness; **140 are recorded for 4541's ledger.** Every FOLD and DELETE names one E: `test_full_loop_rehearsal::FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` — the only E\* test that went red in any run (on 18 of the 276 valid σ; the E\* screen runs it first and stops at the first red, so on those 18 σ the other covering E\* tests were not run). E\* is 172 of 172 green before the first σ and after σ 279. **Findings beside the dispositions (§3):** the explorer's own law checks — invariants I2, I3, I4, I5, I7, the invariant recorder, the invariant list, and all four commutation checks — can each be switched off with every test green (only I1 and I6 have a can-it-fail control); the release filter of the criteria edge walk (`expand.py:429`) is unwitnessed; `model.py::enabled` and `explore.py::_terminal_committing` have no caller, and `explore.py::main` is run by nothing in the gate.

## 0. The tree and the group

- **Tree:** `origin/main` = **`d68cc7ad0fe37dcbac4ced9c6538e7af70cb1bc8`** ("evidence, exchange: M-2's door (4533 SAFE) …", committed 2026-09-25 04:17:30 +0530), read by `git -C "…/Libration AI Platform" fetch -q origin` then `git worktree add --detach …/inv-4542 origin/main` at about 02:52Z. **46 commits** since the inventory's `cc207fd5` (`git log --oneline cc207fd5..HEAD | wc -l`); in G2b's owned files **3 files, +50/−24** (`git diff --shortstat cc207fd5..HEAD -- packages/spine/criteria packages/spine/statespec`: `model.py`, `explore.py`, `TRANSITIONS.generated.md`; commits `d8626a32`, `bb6514bb` — the U11f-b rename of the reopen edge to `audience_added` riding `impact.assessed`).
- **The group:** G2's 12 modules hold **334 tests** (the loader's count, `unittest.defaultTestLoader.loadTestsFromName`, `S/g2_ids.json`): the inventory's 333 plus one new `test_route` test (`RouteSealAndStateTest.test_the_ENGINE_refuses_WHOLE_an_effect_it_cannot_write`, `test_route.py:694-735`). Per module: route 30, route_properties 26, criteria_declared 26, criteria_dedupe 16, criteria_expand 28, criteria_people 25, criteria_seal 36, campus_window 6, statespec 33, assignment 28, assignment_words 5, workorder 75.
- **Ownership.** I own `packages/spine/criteria` and `packages/spine/statespec` (2,882 lines: `expand.py` 505, `people.py` 1,260, `model.py` 854, `explore.py` 200, `table.py` 63, `wc -l`); 38 `def`s and 94 lambdas by AST, 132 def/lambda code objects, of which **129 are run by some test** in the clean trace and 3 by none: `model.py::enabled` (`:666`), `explore.py::_terminal_committing` (`:100`) — neither has a caller in the tree (`git grep -n '_terminal_committing\|enabled(' -- 'packages/*.py' 'tools/*.py' 'evals/*.py'` prints only the two definitions) — and `explore.py::main` (`:182`, run only as `python3 -m …explore`; nothing in `evals/`, `.github/` or the tests runs it). **I dispose** the tests of `test_statespec`, the five `test_criteria_*` modules and `test_assignment_words` (their subject is my code); in 4541's modules (`test_route`, `test_route_properties`, `test_campus_window`, `test_assignment`, `test_workorder`) I dispose a test only where a G2b σ is its sole witness (KEEP is final on one such σ) and record every other test for 4541's ledger.
- **E\*** = 172 test ids: the inventory's §3b 171 plus `test_living_loop::…LOOP_ENDS_AT_RESOLVED…` (doctrine §8.7). I took the list from investigator 4518's regeneration (`scratchpad/4518/estar.json`, sha256 `96079ae8…9665`, copied to `S/estar_from_4518.json`) and checked it rather than trusting it: its per-module counts equal §3b's table plus §8.7, and all 90 test names §3b carries in full are in it (the 82 names §3b marks n.r. are 4518's regeneration, not re-derived by me). No test in G2 is an E\* member.
- **C(T)** is traced, not read: my tracer `S/per_test_l.py` is the inventory's `per_test.py` verbatim except that the key carries the code object's first line (`::qualname@<co_firstlineno>`), because `model.py`'s ~90 `actions.<locals>.<lambda>` would otherwise collapse to one name (`diff` against the inventory appendix: the header comment, that one line, and the tool-id name). The subprocess shim is the inventory's `usercustomize.py` verbatim. For criteria code I also traced **lines** (`S/per_test_lines.py`, `sys.monitoring` LINE events on the two owned directories only) in the 42 modules that run criteria functions.
- **Walls kept.** No walled path opened; searches ran over `packages/`, `tools/`, `evals/`, `.github/` or carried the exclusions. No sealed file edited. Fictional data only.

### How a σ was run (the method, and the narrowings I made, with their reasons)

**Per σ, three phases** (`S/coord2.py`; the first ten σ by its predecessor `S/coord.py`, whose A/C records `coord2.py` re-used):
- **A** — the covering tests in G2's 12 modules, plus `test_archmap` (a 4-second drift guard over the explorer's counts, G7's module), plus, for a criteria σ whose text a scanner reads, the seven static scanners that `rglob` `packages/spine/*.py` (`S/scanners.py`). *Covering* = the tests (and the class fixtures) that executed the edited code on the clean tree: for model/explore/table σ, the tests that ran the edited code object (the trace keys by first line); for criteria σ, the tests that executed a line of the edited statement (the line trace; a changed line inside a multi-line expression emits no line event of its own, so the whole innermost statement counts); for module-level constants, the functions that read the name (`S/const_refs.py`, an AST walk) and the test modules that name it (`S/manual_cover.py`).
- **B** — the E\* screen: the covering E\* tests (named 172 only), run **only if** some G2 test outside the carve-out reddened in A and was not yet established KEEP by an earlier σ; journeys first (`test_full_loop_rehearsal`, `test_living_loop`, `test_console_ledger`, `test_third_party_verifier`), stopping at the first E\* red. If no E\* test executes the edited code, none can redden on it (inventory §6b.3) and nothing is run. A B that ends with no E\* red **establishes** every non-carved G2 test red on that σ as KEEP (`S/established.json`, 133 tests).
- **C** — the uncaught check: if nothing reddened in A (and B), every other covering test in the suite, most-covering module first, stopping at the first red.

**Budget.** The first ten σ took 1,361 s (mean 136 s; σ 142 alone 1,004 s, all in C over 42 modules). Projected over the plans at the clean-trace module walls, the unnarrowed run would have been A ≈ 2.7 h + B ≤ 10.0 h + C ≤ 35.3 h — past the brief's ~10 h. So, beyond lazy B and stop-at-first-red above, I narrowed twice, each stated here and checked afterwards:
1. **Branch narrowing (plan v2, from 07:29Z; the 113 σ run after it):** a σ that disables a branch (its `if` made `False`, or a `return`/`continue` put at the head of its body) changes only runs that *entered* that branch, so its covering tests are those that executed a line of the branch body (`S/branch_want.py`). In practice it narrowed **14 σ** (168, 183, 184, 187, 208, 214, 221, 225–228, 239, 267, 273 — the plans compared, `S/plans_v1.json` vs `S/plans.json`; the other 14 σ it would narrow had already run under the unnarrowed plan); by construction the tests it drops are those whose clean run never executed a line of the branch body.
2. **E\*-core screen (from 07:51Z; 110 σ):** B ran the four journey modules only. **Completed afterwards for every σ it touched:** the remaining covering E\* modules ran on all 39 σ whose core screen had ended green (`S/brest.py` → `S/brest.jsonl`, 12:00:51Z → 13:34:19Z): **0 of 39 reddened any E\* test.** (Before the narrowing, on the 34 σ whose B ran every covering E\* module, a non-journey E\* test never reddened where the journeys had not.) So no disposition below rests on the core screen alone.

**Fixture-red is not signal** (inventory §6b rule 8): my runner (`S/run_mod.py`) records a class fixture error apart (`fixture:` entries); none occurred on any σ. It also counts a failing `subTest` as the test's failure (unittest's `addSubTest` does not call `addFailure`, so a runner that ignores it reads a failing subTest as ok).

## 1. The baseline

| when (UTC, 2026-09-25) | what ran | modules | tests | result | command |
|---|---|---:|---:|---|---|
| 02:53Z → 03:36:52Z | the whole suite, traced, one module per process (**includes every E\* module whole: the E\* baseline before the first σ**) | 125 | 2,527 | all OK (125 of 125 `rc 0`; summed module wall 2,605.2 s) | `python3 S/trace_all.py S/trace` → `S/trace/summary.jsonl` |
| 03:37Z → 03:54:33Z | owned-file line trace | 42 | — | all OK | `python3 S/trace_lines.py S/lines <42 modules>` |
| 03:55:28Z → 03:59:38Z | G2's 12 + `test_archmap`, the σ runner, clean tree | 13 | 343 | all OK | `python3 S/baseline.py before …` → `S/baseline/before/` |
| 11:31:49Z → 11:48:51Z | after σ 279: G2's 12 + `test_archmap`; then **the 172 named E\* tests**, one module per process | 13 + 25 | 343 + 172 | all OK; **E\* 172 of 172 ok** (summed wall 689.7 s) | `S/baseline.py after …`, `S/baseline.py after_estar $(cat S/estar_specs.txt)` → `S/after.out` |
| → 11:56:16Z | after σ 280 (the last σ): G2's 12 + `test_archmap` | 13 | 343 | all OK, `TREE_CLEAN` | `S/baseline.py after_final …` |

The E\* after-run preceded σ 280 by 5 minutes; the tree's bytes after σ 280 are the pinned bytes again (`git status --porcelain` empty), and σ 280's own E\* screen ran on it (§ appendix). **Set aside, not counted:** a partial C phase of σ 162 (14 module runs) and a partial B phase of σ 169, each interrupted when I stopped the coordinator to change the plan; both σ were re-run whole (`meta_*_interrupted_partial.json` in their directories). The first after-baseline attempt (11:25Z) was stopped before its first module finished so that σ 278–279 could run first; nothing from it is used.

**The σ ledger, counted** (`S/ledger2.jsonl`, one record per σ, 280 records, 280 distinct ids): **caught 250** (≥ 1 test red on it anywhere it ran) · **uncaught 22** (every covering test run, all green) · **unreached 4** (σ 070, 103, 147: no test executes the edited line; σ 150: no test enters the edited branch — the v1 plan ran all 371 covering tests green on it) · **void 2** (σ 140, 161: their SQL `%s IS NOT NULL` could not type the parameter, so every run crashed on `IndeterminateDatatype` — they tested nothing; re-written correctly as σ 261, 262) · **equivalent 2** (σ 186, 247: the refusal just before the edited line makes the change unobservable). Classes (inventory §6b): **c** 140 · **b** 84 · **d** 32 · **a** 17 · **e** 6 · **f** 1. By file: `people.py` 131, `model.py` 89, `expand.py` 39, `explore.py` 17, `table.py` 4. Runs: 1,181 module runs recorded in `ledger2.jsonl` (re-used first-pass records not counted twice; 11,357 test executions), plus the first ten σ's original runs (`S/ledger.jsonl`) and 39 E\*-completion runs (`S/brest.jsonl`). **E\* reddened on 18 valid σ** (008, 013, 014, 146, 166, 177, 178, 188, 198, 199, 200, 206, 207, 210, 266, 278, 279, 280) — always the full-loop rehearsal, first in the journey order. Five σ were caught only outside G2's modules (015 `test_pipeline`, 075 `test_notice_page`, 076 `test_archmap`, 253 and 257 `test_confession`).

## 2. Dispositions

**How each verdict was reached** (doctrine §3, §8.2, §8.5 ruling 110). "T red on σ" = T FAIL or ERROR in its module's run with σ applied (its class fixture standing), green at baseline. **KEEP** = some σ reddens T and no named E\* test reddens on it (the σ marked `*` or `°` below). **FOLD into E / DELETE naming E** = every σ that reddens T also reddens E; **the FOLD/DELETE line I drew (§8.2):** DELETE when on every such σ E fails on the same property T asserts (or both only crash); FOLD when on some such σ T fails an assertion that E does not make (E crashed elsewhere, or failed on a different property) — that assertion moves into E. **DELETE — nothing caught** = no σ reddens T (ruling 110). **KEEP (§5)** = carved (the reason given). Any FOLD, DELETE or "nothing caught" whose C(T) also runs another group's functions is **conditional** on that group's ledger and says so.

**Legend for the per-test entries.** `red on σ:` lists σ numbers (the appendix row gives the sabotage); `*` = its covering E\* tests ran and none reddened; `°` = no E\* test executes the edited code; `†` = an E\* test reddened on it; no mark = E\* not run on that σ because every non-carved G2 test red on it was already established KEEP by an earlier σ, or only carved tests reddened; `ᴱ` = T errored (a crash) rather than failed an assertion. **Run lines:** T's on σ n are `S/sigma/G2b-<n>-…/A_<module>.{json,log}` (or `C_…`); the E\* lines are `B_<module>.*` and `Bx_<module>.*` there; the diff is `<σ id>.diff` beside them. C(T) counts the G2b functions T's own body ran (trace) and names the other groups' files it ran.

**The carve-out, confirmed or rejected** (inventory §4d's rule re-applied to the loader ids at this tree, `S/carve_rule.py` → `S/carve_first_sight.json`; my decisions in `S/carve_mine.py`). In my seven modules the rule catches **39 tests (16 FIRM, 23 CANDIDATE)**: **confirmed 15**, **rejected 21** (a generic "refus/reject/revok" in a name that is a state-machine guard, an integrity refusal of data shape, or a reporting field — not a security refusal or privacy boundary; each named in its entry), **left to the orchestrator 3**. **Added 19** under §5's definition (§8.2): the explorer's law checks at the two-audience bound and the confession walk's invariant control, I2 in its direct form, the three refinement-map closed-literal guards, the two literal-mirror guards of `test_assignment_words`, the anti-locating and privacy boundaries of steps 3–4 and the seal (the active-card guard, no relation over the mirror or the declarations, no deployment role reads a declaration, no diagnosis column, no person or place inline in the sealed trace), the member's revocation (consent), and the immutable-at-rest refusals. **34 carved in all.** Four more are "reading" rows (not carved on my reading alone; §4 item 5); every one of the 7 is KEEP by the table anyway, so no reading changes a disposition. In 4541's modules the rule catches 65 tests (47 FIRM, 18 CANDIDATE); I confirm none of them (4541's to confirm) and mark them in their entries.

| module | tests | KEEP (§5) | KEEP | FOLD into E | DELETE (E named) | DELETE — nothing caught / UNDECIDED | for G6 | for 4541 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `test_statespec` | 33 | 11 | 22 | 0 | 0 | 0 | 0 | — |
| `test_criteria_expand` | 28 | 1 | 24 | 1 | 0 | 2 | 0 | — |
| `test_criteria_people` | 25 | 5 | 18 | 2 | 0 | 0 | 0 | — |
| `test_criteria_declared` | 26 | 11 | 11 | 1 | 1 | 1 | 1 | — |
| `test_criteria_dedupe` | 16 | 0 | 9 | 6 | 1 | 0 | 0 | — |
| `test_criteria_seal` | 36 | 4 | 30 | 0 | 2 | 0 | 0 | — |
| `test_assignment_words` | 5 | 2 | 0 | 0 | 0 | 0 | 3 | — |
| **mine: 7 modules** | **169** | **34** | **114** | **10** | **4** | **3** | **4** | — |
| `test_route` | 30 | — | 8 | — | — | — | — | 22 |
| `test_route_properties` | 26 | — | 0 | — | — | — | — | 26 |
| `test_campus_window` | 6 | — | 0 | — | — | — | — | 6 |
| `test_assignment` | 28 | — | 3 | — | — | — | — | 25 |
| `test_workorder` | 75 | — | 14 | — | — | — | — | 61 |
| **4541's: 5 modules** | **165** | — | **25** | — | — | — | — | **140** |

*Counts from `python3 S/final_disp.py && python3 S/verdict_notes.py` (per (module, verdict)); rows sum to 169 and 165.*

### 2a. My modules — every test

#### test_statespec (33)
- `TestConfessionReopens.test_a_confession_REOPENS_a_completed_track_and_the_law_holds_throughout` — **KEEP (§5)** · C(T): 22 G2b fn · red on σ: 1, 3, 8†, 9°, 10, 11, 13†, 14†, 18*, 47, 52, 53, 66, 67, 87, 92 · carve: added — a law guard: asserts I1–I7 at every step of the confession walk, and that I1 and I6 are FALSE on the naive state (`test_statespec.py:492-497`, the invariants' own can-it-fail control, PR-17)
- `TestConfessionReopens.test_every_reachable_state_is_lawful_at_TWO_audiences` — **KEEP (§5)** · C(T): 24 G2b fn · red on σ: 4, 5, 6, 7, 8†, 21, 22, 23, 24, 25, 27, 28, 29°, 30, 31, 33, 37, 38°, 40, 46ᴱ, 49, 50, 51, 53, 59°, 64, 71*, 74, 96, 97, 259°, 260* · carve: added — a law guard: invariants I1–I7 and the commutation law over every reachable state at the two-audience bound (`explore.py:31` "the law as predicates")
- `TestConfessionReopens.test_on_a_GUIDING_track_the_audience_is_appended_and_protect_stays` — **KEEP** · C(T): 14 G2b fn · red on σ: 8†, 13†, 14†, 18*, 47
- `TestConfessionReopens.test_the_edge_runs_only_on_the_LIVE_track_and_refines_to_a_closed_literal` — **KEEP** · C(T): 4 G2b fn · red on σ: 52, 79*, 85
- `TestCorrectionCycle.test_pending_proof_reopens_merged_does_not` — **KEEP** · C(T): 12 G2b fn · red on σ: 8†, 13†, 14†, 18*, 28, 29°, 31, 43*, 44, 45
- `TestCorrectionCycle.test_reopen_correct_reterminalize` — **KEEP** · C(T): 16 G2b fn · red on σ: 8†, 9°, 11, 13†, 14†, 18*, 29°, 43*, 44, 45, 47, 56, 58, 66, 67
- `TestDischargeLaw.test_completion_requires_verified_never_unverified_resolve` — **KEEP** · C(T): 11 G2b fn · red on σ: 2, 8†, 13†, 14†, 18*, 43*, 44, 47, 260*
- `TestDischargeLaw.test_discharge_seal_completes` — **KEEP** · C(T): 13 G2b fn · red on σ: 2, 8†, 13†, 14†, 18*, 47
- `TestDischargeLaw.test_reject_never_completes_protect` — **KEEP** · C(T): 12 G2b fn · red on σ: 1, 8†, 13†, 14†, 18*, 47, 50 · carve rejected: "reject" names the `notice_reject` action — a state-machine guard
- `TestDischargeLaw.test_withdraw_never_completes_protect` — **KEEP** · C(T): 11 G2b fn · red on σ: 1, 8†, 13†, 14†, 18*, 47, 50
- `TestEscalationAxis.test_stale_moves_nothing_else` — **KEEP** · C(T): 10 G2b fn · red on σ: 4, 8†, 21, 36°
- `TestExhaustiveModelCheck.test_no_commutation_violations` — **KEEP (§5)** · C(T): 0 G2b fn in the body (the explorer runs in the class fixture) · red on σ: 5, 21, 22, 23, 25, 30, 31, 38°, 71*, 259° · carve confirmed: F (AC-15's co-gate seed) and a law guard
- `TestExhaustiveModelCheck.test_no_dead_law` — **KEEP (§5)** · C(T): 0 (fixture) · red on σ: 8†, 9°, 29°, 43*, 44, 52, 72, 96, 97 · carve confirmed: F (AC-15) and a law guard
- `TestExhaustiveModelCheck.test_no_invariant_violations` — **KEEP (§5)** · C(T): 0 (fixture) · red on σ: 4, 5, 6, 7, 21, 22, 23, 24, 25, 27, 28, 29°, 30, 31, 33, 37, 40, 49, 50, 51, 53, 59°, 64, 74, 260* · carve confirmed: F (AC-15) and a law guard
- `TestExhaustiveModelCheck.test_space_is_nontrivial` — **KEEP (§5)** · C(T): 0 (fixture) · red on σ: 8†, 96, 102 · carve confirmed: F (AC-15) and a law guard
- `TestGeneratedTable.test_table_current` — **KEEP** · C(T): 27 G2b fn · red on σ: 1–12, 16–26, 28–35, 37–40, 42–44, 46ᴱ, 47–53, 55–64, 67–69, 71*–74, 80–86, 96, 97, 102, 104–107, 260*, 269* (79 σ; the drift guard of `TRANSITIONS.generated.md`) · carve: left to the orchestrator (§4 item 5)
- `TestLateNotCampusGuard.test_unserved_audience_blocks` — **KEEP (§5)** · C(T): 12 G2b fn · red on σ: 1, 2, 6, 8†, 13†, 14†, 18*, 22, 23, 47 · carve confirmed: F — the only witness of AC-1's D-059 leg (inventory §4c)
- `TestOverlayHold.test_every_terminal_blocked_under_live_overlay` — **KEEP (§5)** · C(T): 24 G2b fn · red on σ: 5, 21, 22, 23, 25, 30, 31, 37, 40, 46ᴱ · carve: added — a law guard: I2 in its direct form over every reachable state
- `TestOverlayHold.test_handoff_confirm_releases` — **KEEP** · C(T): 10 G2b fn · red on σ: 8†, 13†, 38°
- `TestOverlayHold.test_progression_blocked_after_protect_complete` — **KEEP** · C(T): 13 G2b fn · red on σ: 2, 8†, 13†, 14†, 18*, 47, 59°, 60
- `TestOverlayHold.test_reengagement_after_confirmation` — **KEEP** · C(T): 6 G2b fn · red on σ: 5, 8†, 13†, 21, 259°
- `TestRefinementMap.test_every_action_mapped_or_declared` — **KEEP (§5)** · C(T): 4 G2b fn · red on σ: 81 · carve: added — a closed-literal guard (X-16)
- `TestRefinementMap.test_proposals_disjoint_from_table` — **KEEP (§5)** · C(T): 0 · red on σ: 80 · carve: added — a closed-literal guard (X-16)
- `TestRefinementMap.test_real_targets_are_closed_table_literals` — **KEEP (§5)** · C(T): 0 · red on σ: 79*, 84 · carve: added — a closed-literal guard (X-16)
- `TestRejectMatchesSign.test_a_DRAFT_can_be_REJECTED` — **KEEP** · C(T): 9 G2b fn · red on σ: 8†, 9°, 13†, 14†, 18*, 47, 63° · carve rejected (state-machine guard)
- `TestRejectMatchesSign.test_a_REFUSED_DRAFT_still_never_completes_protect` — **KEEP** · C(T): 11 G2b fn · red on σ: 1, 8†, 13†, 14†, 18*, 47, 50, 63° · carve rejected (state-machine guard)
- `TestRejectMatchesSign.test_reject_and_withdraw_are_now_ENABLED_at_exactly_the_same_states` — **KEEP** · C(T): 16 G2b fn · red on σ: 8†, 13†, 14†, 18*, 46ᴱ, 47, 62°, 63° · carve rejected (state-machine guard)
- `TestRejectMatchesSign.test_the_WIDENING_DID_NOT_WIDEN_ANYTHING_ELSE` — **KEEP** · C(T): 10 G2b fn · red on σ: 8†, 9°, 13†, 14†, 18*, 47, 61, 63°, 65
- `TestWalkingSkeletonPath.test_happy_path` — **KEEP** · C(T): 16 G2b fn · red on σ: 8†, 9°, 10, 11, 13†, 14†, 18*, 43*, 44, 45, 47, 66, 67
- `TestWithdrawFromApproved.test_a_WITHDRAWN_notice_CANNOT_DISPATCH_in_the_model` — **KEEP** · C(T): 10 G2b fn · red on σ: 8†, 9°, 13†, 14†, 18*, 47, 64, 65
- `TestWithdrawFromApproved.test_approved_now_has_a_SECOND_exit_besides_dispatch` — **KEEP** · C(T): 10 G2b fn · red on σ: 8†, 9°, 13†, 14†, 18*, 47, 65
- `TestWithdrawFromApproved.test_withdraw_from_approved_does_NOT_serve_the_audience` — **KEEP** · C(T): 12 G2b fn · red on σ: 1, 8†, 9°, 13†, 14†, 18*, 47, 50, 65
- `TestWithdrawFromApproved.test_withdraw_reaches_the_terminal_and_frees_the_card` — **KEEP** · C(T): 12 G2b fn · red on σ: 8†, 9°, 13†, 14†, 18*, 47, 65

#### test_criteria_expand (28)
- `Expansion.test_AN_EMPTY_RULE_SET_REFUSES_INSTEAD_OF_RETURNING_THE_SEEDS` — **UNDECIDED → DELETE (nothing caught) if G5 agrees** · C(T): 1 G2b fn; other: `tenancy.py` · red on σ: none · carve rejected (integrity refusal of data shape) · the release check refuses it first; σ 115 removes that check and the empty-rule check then refuses (T green, run), and σ 117 never reaches T — the sibling `…ON_A_RELEASE_THAT_EXISTS` is KEEP on σ 117 (§4 item 1)
- `Expansion.test_AN_EMPTY_RULE_SET_REFUSES_ON_A_RELEASE_THAT_EXISTS` — **KEEP** · C(T): 6 G2b fn; other: `tenancy.py` · red on σ: 117* · carve rejected (integrity refusal)
- `Expansion.test_AN_UNNAMED_ADJACENCY_AT_THE_MARGIN_IS_FOLLOWED_AND_SAYS_SO` — **KEEP** · C(T): 23 G2b fn; other: `reasons.py`, `tenancy.py`, `workorder/contract.py` · red on σ: 122, 124*, 127°, 133°, 138ᴱ, 146†ᴱ, 176, 177†ᴱ, 178†ᴱ, 207†ᴱ, 210†ᴱ, 254*ᴱ, 266†ᴱ, 278†
- `Expansion.test_AN_UNRESTRICTED_MARGIN_IS_NOT_AN_EMPTY_ONE` — **KEEP** · C(T): 3 G2b fn; other: `tenancy.py` · red on σ: 136*, 266†ᴱ
- `Expansion.test_A_CERTAIN_PATH_IS_NOT_LABELLED_A_DOUBT_INCLUSION` — **KEEP** · C(T): 6 G2b fn; other: `tenancy.py` · red on σ: 122, 133°
- `Expansion.test_A_COMPLETE_ASSESSMENT_DOES_NOT_RAISE_A_FALSE_TRUNCATION` — **KEEP** · C(T): 8 G2b fn; other: `tenancy.py` · red on σ: 110°, 120*, 121
- `Expansion.test_A_DOUBT_EDGE_IS_TRAVERSED_BOTH_WAYS` — **KEEP** · C(T): 8 G2b fn; other: `tenancy.py` · red on σ: 123°
- `Expansion.test_A_DOUBT_MARGIN_NOBODY_RATIFIED_IS_REFUSED` — **KEEP** · C(T): 6 G2b fn; other: `tenancy.py` · red on σ: 116°, 266†ᴱ · carve rejected (integrity refusal)
- `Expansion.test_A_MARK_THE_ENGINE_CANNOT_HONOUR_REFUSES` — **KEEP** · C(T): 1 G2b fn · red on σ: 108* · carve rejected (integrity refusal)
- `Expansion.test_A_NEGATIVE_DEPTH_IS_NOT_A_BOUND` — **KEEP** · C(T): 8 G2b fn; other: `tenancy.py` · red on σ: 112, 120*, 135*, 141°
- `Expansion.test_A_REPEATED_SEED_IS_ONE_SEED` — **UNDECIDED → DELETE (nothing caught) if G5 agrees** · C(T): 6 G2b fn; other: `tenancy.py` · red on σ: none · the dict-keyed `seen` (`expand.py:335-338`) makes a repeated seed one by construction; no one-hunk σ in the set breaks it
- `Expansion.test_A_SEED_THE_RELEASE_NEVER_HEARD_OF_IS_NAMED_NOT_SWALLOWED` — **KEEP** · C(T): 8 G2b fn; other: `tenancy.py` · red on σ: 118*, 119
- `Expansion.test_A_TERMINAL_EDGE_WITH_NOTHING_TO_RECEIVE_IT_IS_A_TRIPWIRE` — **KEEP** · C(T): 1 G2b fn · red on σ: 265* (its source-text leg cannot be reached by one hunk: every terminal edge is named on two non-adjacent lines of `expand.py`, `:39-40`, `:53-59`)
- `Expansion.test_A_WRONG_RELEASE_OR_TENANT_REFUSES_INSTEAD_OF_LOOKING_COMPLETE` — **KEEP (§5)** · C(T): 1 G2b fn; other: `tenancy.py` · red on σ: 113, 114, 115 · carve confirmed: tenancy — another tenant's expansion refused
- `Expansion.test_DOUBT_ONLY_EXPANDS_ONLY_UNDER_DOUBT` — **KEEP** · C(T): 8 G2b fn; other: `tenancy.py` · red on σ: 124*
- `Expansion.test_EVERY_REACHED_ENTITY_CARRIES_WHY` — **KEEP** · C(T): 6 G2b fn; other: `tenancy.py` · red on σ: 125*ᴱ, 130°, 132°
- `Expansion.test_FWD_EXPANDS_AND_NONE_AND_ROUTING_NEVER_DO_NOT` — **KEEP** · C(T): 8 G2b fn; other: `tenancy.py` · red on σ: 126*
- `Expansion.test_HITTING_THE_DEPTH_BOUND_IS_VISIBLE_AND_NAMES_WHAT_IT_DROPPED` — **KEEP** · C(T): 8 G2b fn; other: `tenancy.py` · red on σ: 120*
- `Expansion.test_REV_IS_FOLLOWED_BACKWARDS` — **KEEP** · C(T): 8 G2b fn; other: `tenancy.py` · red on σ: 125*
- `Expansion.test_THE_BOUND_THE_TRAVERSAL_RAN_WITH_IS_THE_BOUND_SEALED` — **KEEP** · C(T): 21 G2b fn; other: `reasons.py`, `tenancy.py`, `workorder/contract.py` · red on σ: 135*, 136*, 137, 138ᴱ, 146†ᴱ, 177†ᴱ, 178†ᴱ, 180, 207†ᴱ, 210†ᴱ, 266†ᴱ, 274*ᴱ, 275*, 278†ᴱ
- `Expansion.test_THE_DOUBT_MARGIN_NARROWS_TO_THE_RELATIONS_ASKED_FOR` — **KEEP** · C(T): 8 G2b fn; other: `tenancy.py` · red on σ: 266†ᴱ, 267°
- `Expansion.test_THE_ENGINE_READS_GRAPH_AND_NEVER_THE_SPINE_BASE_TABLES` — **KEEP** · C(T): 0 (it reads `expand.py`'s source) · red on σ: 276* · carve: left to the orchestrator (§4 item 5)
- `Expansion.test_THE_LAW_IS_RECORDED_NOT_ONLY_THE_OUTCOME` — **KEEP** · C(T): 6 G2b fn; other: `tenancy.py` · red on σ: 126*, 132°, 134, 138
- `Expansion.test_THE_RESULT_RECORDS_THE_BOUNDS_THE_TRAVERSAL_CONSUMED` — **KEEP** · C(T): 3 G2b fn; other: `tenancy.py` · red on σ: 135*
- `Expansion.test_THE_RULES_COME_FROM_THE_ONTOLOGY_NOT_FROM_THIS_MODULE` — **FOLD into E** · C(T): 1 G2b fn · red on σ: 266† · E = the full-loop rehearsal: on σ 266 T fails on the missing `relations` key, E only crashes on the missing high-need flag (`ValueError: the ratified declared_depends_on rule carries no high_need_on_blocks key …`); the relations-reach-the-engine assertion moves into E
- `Expansion.test_THE_SOURCE_CONTAINS_NO_LITERAL_LIST_OF_EDGE_TYPES` — **KEEP** · C(T): 0 (it reads `expand.py`'s source) · red on σ: 277*
- `TheMarginsWholeValueDomain.test_an_EMPTY_or_UNRULED_relation_takes_NULLs_path_under_a_filter` — **KEEP** · C(T): 8 G2b fn; other: `tenancy.py` · red on σ: 128°, 129°, 266†ᴱ, 267°
- `TheMarginsWholeValueDomain.test_the_RECORD_speaks_with_NO_filter_too` — **KEEP** · C(T): 8 G2b fn; other: `tenancy.py` · red on σ: 129°, 266†

#### test_criteria_people (25)
- `ResolvePeople.test_ANOTHER_TENANTS_PERSON_IS_NEVER_IN_THIS_AUDIENCE` — **KEEP (§5)** · C(T): 5 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 146†ᴱ, 262 · carve confirmed: tenancy/privacy
- `ResolvePeople.test_AN_ACTIVE_CARD_MEANS_A_CARD_THAT_EXISTS_AND_IS_NOT_CLOSED` — **KEEP (§5)** · C(T): 5 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 71*, 144, 145, 146†ᴱ, 156 · carve: added — the anti-locating guard (card exists, this tenant's, not terminal)
- `ResolvePeople.test_AN_ENTITY_NOBODY_LIVES_IN_IS_NAMED_NOT_DROPPED` — **KEEP** · C(T): 5 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 146†ᴱ, 272*
- `ResolvePeople.test_AN_ENTITY_WHOSE_PEOPLE_WERE_EXCLUDED_IS_NOT_CALLED_EMPTY` — **KEEP** · C(T): 5 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 146†ᴱ, 158*, 167, 171, 272*
- `ResolvePeople.test_AN_UNPOPULATED_CLASS_IS_A_COVERAGE_GAP_NOT_A_SILENT_ZERO` — **KEEP** · C(T): 5 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 146†ᴱ, 169*, 170
- `ResolvePeople.test_A_CASE_SKEWED_REF_IS_A_NAMED_MISS_NOT_A_SILENT_ONE` — **KEEP** · C(T): 5 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 146†ᴱ, 168*, 272*
- `ResolvePeople.test_A_DEPTH_TRUNCATION_SURVIVES_INTO_THE_AUDIENCE` — **KEEP** · C(T): 5 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 146†ᴱ, 173*
- `ResolvePeople.test_A_DROPPED_CLASS_IS_REFUSED_EVEN_WHEN_OTHERS_SURVIVE` — **KEEP** · C(T): 1 G2b fn · red on σ: 149°, 265* · carve rejected (integrity refusal)
- `ResolvePeople.test_A_MEMBERSHIP_EXACTLY_AT_THE_FRESHNESS_THRESHOLD_IS_FRESH` — **KEEP** · C(T): 5 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 146†ᴱ, 163*
- `ResolvePeople.test_A_MEMBERSHIP_OUTSIDE_THE_WINDOW_IS_NOT_REACHED_BOTH_EDGES` — **KEEP** · C(T): 5 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 146†ᴱ, 270*
- `ResolvePeople.test_A_NAIVE_CLOCK_IS_REFUSED_BY_THE_GUARD_NOT_BY_ARITHMETIC` — **KEEP** · C(T): 5 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 146†ᴱ, 152* · carve rejected (integrity refusal)
- `ResolvePeople.test_A_PERSON_IS_REACHED_THROUGH_A_MEMBERSHIP_VALID_IN_THE_WINDOW` — **KEEP** · C(T): 5 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 146†ᴱ, 271*
- `ResolvePeople.test_A_PERSON_MEMBERSHIP_READ_REQUIRES_AN_ACTIVE_CARD` — **KEEP (§5)** · C(T): 1 G2b fn; other: `reasons.py` · red on σ: none (its blank-card refusal is held twice, σ 142 and σ 154 each uncaught — §3) · carve: added — §5.5's anti-locating guard
- `ResolvePeople.test_A_RESHAPED_RELATION_LAW_REFUSES_INSTEAD_OF_GOING_QUIET` — **KEEP** · C(T): 1 G2b fn · red on σ: 148°, 265* · carve rejected (integrity refusal)
- `ResolvePeople.test_A_SESSION_THAT_CANNOT_SEE_THIS_TENANT_REFUSES` — **KEEP (§5)** · C(T): 5 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 146†ᴱ, 155 · carve confirmed: tenancy/session guard
- `ResolvePeople.test_A_SUPERSEDED_BELIEF_IS_NOT_A_PERSON_IN_THE_AUDIENCE` — **KEEP** · C(T): 5 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 146†ᴱ, 158*
- `ResolvePeople.test_A_TIED_SORT_KEY_RESOLVES_TO_THE_SAME_ROWS_EVERY_REPLAY` — **FOLD into E** · C(T): 5 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 146†ᴱ, 166† · E = the full-loop rehearsal: σ 166 fails T (two tied rows, one reference) and crashes E (`InvalidTextRepresentation: invalid input syntax for type uuid: ""`); σ 146 crashes both. The σ it was written for (162, `valid_from` out of the sort) is uncaught by every covering test, as its own comment says (`test_criteria_people.py:662-696`). Conditional on G3a/G5
- `ResolvePeople.test_EVERY_INPUT_THAT_COULD_SILENTLY_SHORTEN_THE_ANSWER_REFUSES` — **KEEP** · C(T): 2 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 151*, 153, 157 · carve rejected (integrity refusal)
- `ResolvePeople.test_STALENESS_IS_MARKED_AND_ITS_SOURCE_NAMED` — **KEEP** · C(T): 5 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 146†ᴱ, 164*, 172
- `ResolvePeople.test_STEP_ONES_VISIBLE_NARROWINGS_SURVIVE_INTO_THE_AUDIENCE` — **KEEP** · C(T): 5 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 146†ᴱ, 174*, 175
- `ResolvePeople.test_THE_AUDIENCE_IS_NOT_A_STORED_PERSON_LOCATION_SURFACE` — **KEEP (§5)** · C(T): 5 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 146†ᴱ · carve: added — 0051's anti-locating law (no relation depends on the mirror; SQL, G6's σ)
- `ResolvePeople.test_THE_CARD_BINDING_SURVIVES_INTO_THE_AUDIENCE` — **FOLD into E** · C(T): 9 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 146†ᴱ, 177†, 207†ᴱ · E = the full-loop rehearsal: σ 177 fails T on `card_id`, E only through `dedupe`'s refusal ("this audience names no card and no tenant …"); σ 146 and 207 crash both. Conditional on G3a/G5
- `ResolvePeople.test_THE_DOUBT_MARGIN_RIDES_THROUGH_TO_THE_PERSON` — **KEEP** · C(T): 5 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 146†ᴱ, 165*
- `ResolvePeople.test_THE_RULE_VERSIONS_SURVIVE_INTO_THE_AUDIENCE` — **KEEP** · C(T): 5 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 146†ᴱ, 178†, 179*
- `ResolvePeople.test_THE_WINDOW_BOUNDARY_CONVENTION_IS_DECLARED_AND_WITNESSED` — **KEEP** · C(T): 5 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 146†ᴱ, 159*, 160, 270*

#### test_criteria_declared (26)
- `DeclaredDependencies.test_AN_ENTITY_WHOSE_DECLARATIONS_WERE_ALL_REVOKED_IS_NAMED` — **KEEP** · C(T): 4 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 190*, 195*, 266†ᴱ · carve rejected: "revok" names a reporting field
- `DeclaredDependencies.test_AN_UNRATIFIED_ONTOLOGY_REFUSES_RATHER_THAN_FLAGGING_NOBODY` — **UNDECIDED → DELETE (nothing caught) if G3a/G5 agree** · C(T): 3 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: none · carve rejected (integrity refusal) · the refusal has two layers: σ 185 removes the missing-rule refusal (`people.py:534`) and the missing-flag refusal (`:539`) still fires — uncaught everywhere (§4 item 1)
- `DeclaredDependencies.test_A_CASE_SKEWED_DECLARATION_IS_A_NAMED_MISS` — **KEEP** · C(T): 4 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 196*, 266†ᴱ
- `DeclaredDependencies.test_A_DECLARATION_CANNOT_BE_TRUNCATED_AWAY` — **KEEP (§5)** · C(T): 0 (SQL) · red on σ: none · carve: added — immutable-at-rest refusal (TRUNCATE); its σ are G6's
- `DeclaredDependencies.test_A_DECLARATION_CARRIES_ITS_OWN_PLACED_AT` — **KEEP** · C(T): 3 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 266†ᴱ, 268*
- `DeclaredDependencies.test_A_MEMBERS_OWN_DECLARATION_PUTS_THEM_IN_THE_AUDIENCE` — **KEEP** · C(T): 3 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 189*, 194, 266†ᴱ
- `DeclaredDependencies.test_A_REVOCATION_CANNOT_BE_UNDONE_BY_THE_SYSTEM` — **KEEP (§5)** · C(T): 0 (SQL) · red on σ: none · carve: added — consent (E10.6); its σ are G6's
- `DeclaredDependencies.test_A_REVOCATION_IS_MADE_ONCE_AND_NEVER_MOVED` — **KEEP (§5)** · C(T): 0 (SQL) · red on σ: none · carve: added — consent + tamper; its σ are G6's
- `DeclaredDependencies.test_A_REVOKED_DECLARATION_DOES_NOT_NOTIFY` — **KEEP (§5)** · C(T): 3 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 190*, 266†ᴱ · carve confirmed: consent
- `DeclaredDependencies.test_A_RULE_WITHOUT_THE_FLAG_REFUSES` — **KEEP** · C(T): 3 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 187°ᴱ · carve rejected (integrity refusal)
- `DeclaredDependencies.test_A_SESSION_THAT_CANNOT_SEE_THIS_TENANT_REFUSES_THE_UNION` — **KEEP (§5)** · C(T): 3 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 181, 266†ᴱ · carve confirmed: tenancy/session guard
- `DeclaredDependencies.test_EVERY_CONSTRAINT_0054_ADDED_IS_WITNESSED` — **for G6's ledger** · C(T): 0 · asserts 0054's CHECKs by INSERT; SQL σ are G6's
- `DeclaredDependencies.test_HIGH_NEED_COMES_FROM_THE_ONTOLOGY_NOT_FROM_THIS_CODE` — **DELETE (E named)** · C(T): 3 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 188†, 266†ᴱ · E = the full-loop rehearsal: on σ 188 E fails on the same property ("the resident who DECLARED this building blocks them opened ORDINARY — §5.5's most-at-risk mark did not survive to the seat"); on σ 266 both crash. Conditional on G3a/G5; its ontology anchor is SQL (G6)
- `DeclaredDependencies.test_NO_DEPLOYMENT_ROLE_READS_A_DECLARATION` — **KEEP (§5)** · C(T): 0 (SQL) · red on σ: none · carve: added — privacy/privilege boundary; its σ are G6's
- `DeclaredDependencies.test_NO_RELATION_ANYWHERE_DEPENDS_ON_THE_DECLARATIONS` — **KEEP (§5)** · C(T): 0 (SQL) · red on σ: none · carve: added — the anti-locating law on declarations; its σ are G6's
- `DeclaredDependencies.test_ONE_LIVE_DECLARATION_PER_THING_BUT_REVOKE_AND_REPLACE_WORKS` — **KEEP** · C(T): 3 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 190*, 266†ᴱ · carve rejected: "revok" names a uniqueness key
- `DeclaredDependencies.test_STEP_4_APPLIES_THE_RELEASE_THE_EXPANSION_PINNED` — **KEEP** · C(T): 2 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 184°
- `DeclaredDependencies.test_STEP_4_INVALIDATES_A_DEDUPED_SET_IT_ADDS_TO` — **KEEP** · C(T): 7 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 197*, 198†, 207†ᴱ, 266†ᴱ
- `DeclaredDependencies.test_TARGET_KIND_IS_HALF_THE_TARGET_AND_IS_NOT_REWRITABLE` — **KEEP (§5)** · C(T): 0 (SQL) · red on σ: none · carve confirmed: immutable-at-rest refusal; its σ are G6's
- `DeclaredDependencies.test_THE_DECLARATION_CARRIES_NO_DIAGNOSIS_COLUMN` — **KEEP (§5)** · C(T): 0 (SQL) · red on σ: none · carve: added — D-047, the dependency never the diagnosis; its σ are G6's
- `DeclaredDependencies.test_THE_DOUBT_MARGIN_RIDES_INTO_THE_DECLARED_UNION` — **KEEP** · C(T): 3 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 193*, 266†ᴱ
- `DeclaredDependencies.test_THE_INPUT_BOUNDARY_REFUSES_EVERY_SILENT_ZERO` — **KEEP (§5)** · C(T): 2 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 71*, 143, 144, 145, 182, 183 · carve confirmed on a different ground than its name: its cases are step 4's anti-locating guard (blank, not-a-card, missing and TERMINAL card refused)
- `DeclaredDependencies.test_THE_SEALED_REASONS_KEEP_THEIR_ORDER_WHEN_THE_PLAN_CHANGES` — **KEEP** · C(T): 3 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 191*, 199†, 266†ᴱ
- `DeclaredDependencies.test_THE_STAMP_IS_THE_DECLARATIONS_OWN_NOT_MERELY_PRESENT` — **KEEP** · C(T): 3 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 192*, 266†ᴱ
- `DeclaredDependencies.test_THE_UNION_ADDS_TO_WHAT_STEP_3_FOUND` — **FOLD into E** · C(T): 3 G2b fn; other: `reasons.py`, `tenancy.py` · red on σ: 198†, 266†ᴱ · E = the full-loop rehearsal: σ 198 reddens E on the same property ("1 != 4 : the audience is not the hall's four residents"); T's coverage_gap-survives-the-union assertion is made by no E — it moves into E. Conditional on G3a/G5
- `DeclaredDependencies.test_WHAT_A_MEMBER_DECLARED_IS_NOT_REWRITABLE_NOR_DELETABLE` — **KEEP (§5)** · C(T): 0 (SQL) · red on σ: none · carve confirmed: immutable-at-rest refusal; its σ are G6's

#### test_criteria_dedupe (16)
- `Dedupe.test_AN_AUDIENCE_THAT_NAMES_NO_ASSESSMENT_IS_REFUSED` — **KEEP** · C(T): 4 G2b fn · red on σ: 207†ᴱ, 208° · carve: left to the orchestrator (§4 item 5)
- `Dedupe.test_AN_EMPTY_SET_DEDUPES_TO_NOBODY_WITHOUT_CEREMONY` — **KEEP** · C(T): 1 G2b fn · red on σ: 264*
- `Dedupe.test_A_CASE_SKEWED_MEMBER_REF_IS_A_NAMED_PHANTOM` — **KEEP** · C(T): 4 G2b fn · red on σ: 207†ᴱ, 209*, 279†
- `Dedupe.test_A_LATER_REASON_INVALIDATES_THE_DEDUPED_SET` — **DELETE (E named)** · C(T): 4 G2b fn · red on σ: 207†ᴱ, 279† · E = the full-loop rehearsal: σ 279 reddens E on the same property (the person count, "1 != 4"); σ 207 crashes both
- `Dedupe.test_A_MEMBER_WHO_ASKED_TO_BE_TOLD_IS_VISIBLE_ON_THE_PERSON` — **KEEP** · C(T): 2 G2b fn · red on σ: 203*, 206†
- `Dedupe.test_A_PERSON_IS_ONE_PERSON_ACROSS_ENTITIES_NOT_PER_ENTITY` — **FOLD into E** · C(T): 2 G2b fn · red on σ: 206†, 207† · E = the full-loop rehearsal: on σ 206 E fails on the high-need mark, T on the reasons kept per person; σ 207 crashes E. T's reasons/count assertions move into E
- `Dedupe.test_CERTAIN_BY_ANY_PATH_MEANS_CERTAIN` — **KEEP** · C(T): 2 G2b fn · red on σ: 201*, 206†
- `Dedupe.test_DEDUPE_PRESERVES_EVERY_FIELD_IT_DOES_NOT_OWN` — **FOLD into E** · C(T): 4 G2b fn · red on σ: 207†ᴱ, 278† · E = the full-loop rehearsal: on σ 278 T names each dropped field, E only crashes on the missing graph release; the field-by-field carry moves into E
- `Dedupe.test_DEDUPE_PUTS_THE_PEOPLE_ON_THE_AUDIENCE_AND_KEEPS_THE_REASONS` — **FOLD into E** · C(T): 4 G2b fn · red on σ: 207†ᴱ, 278†, 279† · E = the full-loop rehearsal: σ 278 crashes E, σ 279 reddens E on the count; T's reasons-kept and coverage_gap-kept assertions move into E
- `Dedupe.test_EVERY_REASON_SURVIVES_THE_MERGE_NOT_THE_FIRST_ONE_FOUND` — **FOLD into E** · C(T): 2 G2b fn · red on σ: 206†, 207† · E = the full-loop rehearsal: on σ 206 E fails on the high-need mark, T on the reasons kept and their order; σ 207 crashes E. T's reasons assertions move into E
- `Dedupe.test_HIGH_NEED_SURVIVES_ANY_ORDINARY_MEMBERSHIP` — **FOLD into E** · C(T): 2 G2b fn · red on σ: 200†, 206†, 280† · E = the full-loop rehearsal: σ 200 and 206 redden E on the same property (the high-need mark); σ 280 (everyone high-need) reddens E only on seat order ("'rehearsal-nadia' != 'rehearsal-wren'") — T's negative leg moves into E
- `Dedupe.test_NOT_COMPUTED_AND_NOBODY_ARE_DIFFERENT_ANSWERS` — **KEEP** · C(T): 3 G2b fn · red on σ: 263*, 264*ᴱ
- `Dedupe.test_ONE_FRESH_SOURCE_MEANS_THE_PERSON_IS_NOT_A_STALENESS_ARTEFACT` — **KEEP** · C(T): 2 G2b fn · red on σ: 202*, 206†
- `Dedupe.test_ONE_PERSON_REACHED_TWICE_IS_ONE_RECIPIENT` — **FOLD into E** · C(T): 2 G2b fn · red on σ: 206†, 207†, 279† · E = the full-loop rehearsal: on σ 206 E fails on the high-need mark, T on the reasons kept per person; σ 207 crashes E; σ 279 reddens both on the count. T's reasons assertion moves into E
- `Dedupe.test_THE_CONJUNCTION_NO_SINGLE_REASON_SUPPORTS_IS_NAMED` — **KEEP** · C(T): 2 G2b fn · red on σ: 201*, 202*, 204*, 206†
- `Dedupe.test_THE_ORDER_IS_THE_PERSONS_NOT_THE_DICTS` — **KEEP** · C(T): 2 G2b fn · red on σ: 205*, 207†, 279†

#### test_criteria_seal (36)
*C(T), where an entry does not say: 11 G2b fn; the other files it runs are among `reasons.py`, `tenancy.py` and `workorder/contract.py` (`is_name_shaped`, 4541's) — `S/final.json` has each test's exact list.*
- `SealAssessment.test_AN_ASSESSMENT_WITHOUT_A_TENANT_IS_REFUSED` — **KEEP (§5)** · red on σ: 207†ᴱ, 210†ᴱ, 226, 278†ᴱ · carve confirmed: tenancy
- `SealAssessment.test_AN_EMPTY_THRESHOLD_IS_REFUSED_LIKE_A_MISSING_ONE` — **KEEP** · red on σ: 207†ᴱ, 210†, 212*, 214°, 240, 241, 242, 273°, 278† · carve: left to the orchestrator (§4 item 5)
- `SealAssessment.test_AN_UNDEDUPED_AUDIENCE_IS_REFUSED` — **KEEP** · C(T): 1 G2b fn · red on σ: 225°ᴱ, 263* · carve rejected (integrity refusal)
- `SealAssessment.test_A_BARE_BOOLEAN_IS_NOT_A_THRESHOLD` — **KEEP** · red on σ: 207†ᴱ, 210†, 221°, 242, 278†
- `SealAssessment.test_A_CALLER_DICT_CANNOT_SHADOW_WHAT_THE_STEP_RECORDED` — **KEEP** · red on σ: 207†ᴱ, 210†ᴱ, 238*, 258, 278†ᴱ
- `SealAssessment.test_A_DECLARED_ABSENCE_MUST_ACTUALLY_DECLARE_SOMETHING` — **KEEP** · C(T): 10 · red on σ: 207†ᴱ, 210†, 219*, 220, 242, 278†
- `SealAssessment.test_A_NAIVE_AS_OF_IS_REFUSED_NOT_LOCALIZED` — **KEEP** · C(T): 7 · red on σ: 207†ᴱ, 222, 223°, 278† · carve rejected (integrity refusal)
- `SealAssessment.test_A_ONE_IDENTITY_SWAP_UNDER_CONSTANT_COUNT_BREAKS_THE_DIGEST` — **KEEP** · red on σ: 207†ᴱ, 210†ᴱ, 230*, 232, 278†ᴱ
- `SealAssessment.test_A_RECIPIENT_WITH_NO_AS_OF_IS_REFUSED_NOT_SUBSTITUTED` — **KEEP** · C(T): 7 · red on σ: 207†ᴱ, 223°, 278† · carve rejected (integrity refusal)
- `SealAssessment.test_A_STEP_AND_THE_CALLER_CANNOT_BOTH_SUPPLY_A_THRESHOLD` — **KEEP** · C(T): 7 · red on σ: 207†ᴱ, 239°, 278†
- `SealAssessment.test_A_THRESHOLD_CANNOT_NEST_WITHOUT_BOUND` — **KEEP** · red on σ: 207†ᴱ, 210†, 213*, 242, 274*, 278†
- `SealAssessment.test_A_THRESHOLD_SHAPE_THE_ROW_CANNOT_HOLD_IS_A_NAMED_REFUSAL` — **KEEP** · red on σ: 207†ᴱ, 210†, 214°, 216, 217°ᴱ, 242, 274*, 278† · carve: left to the orchestrator (§4 item 5)
- `SealAssessment.test_A_THRESHOLD_THE_LAW_NAMES_AND_NOBODY_SUPPLIES_IS_REFUSED` — **KEEP** · C(T): 7 · red on σ: 207†ᴱ, 273°, 275*, 278† · carve rejected (integrity refusal)
- `SealAssessment.test_EVERY_MISSING_NOT_NULL_REFUSES_RATHER_THAN_GUESSING` — **KEEP** · red on σ: 207†ᴱ, 227°, 228ᴱ, 250ᴱ · carve rejected (integrity refusal)
- `SealAssessment.test_EVERY_WAY_THE_ANSWER_IS_SHORT_RIDES_IN_THE_SEAL` — **KEEP** · red on σ: 207†ᴱ, 210†ᴱ, 254*ᴱ, 255, 278†ᴱ
- `SealAssessment.test_NO_KEY_ESCAPES_THE_CONTENT_LAW` — **KEEP** · C(T): 10 · red on σ: 207†ᴱ, 210†, 214°, 215°, 242, 243, 258, 274*, 278† · carve: left to the orchestrator (§4 item 5)
- `SealAssessment.test_RECIPIENT_COUNT_COUNTS_PEOPLE_NOT_REASONS` — **KEEP** · red on σ: 207†ᴱ, 210†ᴱ, 251*, 278†ᴱ, 279†
- `SealAssessment.test_THE_CONTENT_LAW_HOLDS_ON_BOTH_CHANNELS` — **KEEP** · C(T): 10 · red on σ: 207†ᴱ, 210†, 214°, 242, 278† · carve: left to the orchestrator (§4 item 5)
- `SealAssessment.test_THE_DIGEST_COMMITS_TO_HOW_THE_PERSON_WAS_REACHED` — **KEEP** · red on σ: 207†ᴱ, 210†ᴱ, 229*, 278†ᴱ
- `SealAssessment.test_THE_DIGEST_COMMITS_TO_THE_MEMBERSHIP_EVIDENCE` — **KEEP** · red on σ: 207†ᴱ, 210†ᴱ, 230*, 231, 232, 278†ᴱ
- `SealAssessment.test_THE_DIGEST_IS_THE_SAME_IN_EVERY_SESSION_TIMEZONE` — **KEEP** · red on σ: 207†ᴱ, 210†ᴱ, 224*, 278†ᴱ
- `SealAssessment.test_THE_DOUBT_CEILING_DISTINGUISHES_EVERY_RELATION_FROM_A_LIST` — **KEEP** · red on σ: 207†ᴱ, 210†ᴱ, 274*ᴱ, 278†ᴱ
- `SealAssessment.test_THE_ENGINES_OWN_VALUES_PASS_THE_LAW_IT_IMPOSES` — **DELETE (E named)** · red on σ: 207†ᴱ, 210†ᴱ, 278†ᴱ · E = the full-loop rehearsal: T errors only where E errors (σ 207, 210, 278 — each crashes every seal); σ 242 (the content law not applied in the seal) leaves T green, and σ 273 (the referee never refuses) cannot reach it (T never enters that branch): its assertions restate the seal's own in-function checks. Conditional on G3a/G5 and `workorder/contract.py` (4541)
- `SealAssessment.test_THE_LAWS_THREE_NAMES_COME_FROM_THE_LAW` — **KEEP** · C(T): 0 (it reads ARCHITECTURE.md and the module constant) · red on σ: 212*
- `SealAssessment.test_THE_PROSE_BOUND_IS_ON_THE_ROW_NOT_ONLY_THE_FIELD` — **KEEP** · red on σ: 207†ᴱ, 210†, 218*, 242, 244, 245, 246, 274*, 278†
- `SealAssessment.test_THE_RATIFIED_DOUBT_CEILING_IS_DECLARED_ABSENT_NOT_SUBSTITUTED` — **KEEP** · red on σ: 207†ᴱ, 210†ᴱ, 211°, 273°, 274*ᴱ, 278† (a first-sight gap pin, inventory §7c.1; it is KEEP on σ 211 and 273 regardless)
- `SealAssessment.test_THE_SEALED_CORROBORATION_IS_THE_ANSWER_AND_NOT_THE_KEY` — **KEEP** · red on σ: 204*, 207†ᴱ, 210†ᴱ, 235, 278†ᴱ
- `SealAssessment.test_THE_SEALED_EVENT_COUNTS_PEOPLE_NOT_ROWS` — **KEEP** · red on σ: 207†ᴱ, 210†ᴱ, 252*, 278†ᴱ, 279†
- `SealAssessment.test_THE_SEALED_ROW_CANNOT_BE_CORRECTED` — **KEEP (§5)** · red on σ: 207†ᴱ, 210†ᴱ, 278†ᴱ · carve: added — immutable-at-rest refusal (its trigger is G6's σ)
- `SealAssessment.test_THE_SEALED_THRESHOLDS_DO_NOT_DEPEND_ON_KEY_ORDER` — **KEEP** · red on σ: 207†ᴱ, 210†ᴱ, 275*, 278†ᴱ
- `SealAssessment.test_THE_SEALED_TRACE_NAMES_THE_EDGES_THAT_REACHED_THE_PERSON` — **KEEP** · red on σ: 206†, 207†ᴱ, 210†ᴱ, 236*, 278†ᴱ
- `SealAssessment.test_THE_SEAL_CARRIES_EVERY_THRESHOLD_SECTION_5_6_NAMES` — **DELETE (E named)** · red on σ: 207†ᴱ, 210†ᴱ, 278†ᴱ · E = the full-loop rehearsal: as `…ENGINES_OWN_VALUES…` — T errors only where E errors; σ 242 leaves T green and σ 273 cannot reach it. Conditional on G3a/G5 and `workorder/contract.py` (4541)
- `SealAssessment.test_THE_SEAL_REFUSES_WITH_NO_SESSION_TENANT` — **KEEP (§5)** · C(T): 10 · red on σ: 207†ᴱ, 210†, 249, 278† · carve confirmed: tenancy/session guard
- `SealAssessment.test_THE_SNAPSHOT_AND_ITS_SEAL_LAND_TOGETHER` — **KEEP** · red on σ: 207†ᴱ, 210†ᴱ, 256*ᴱ, 278†ᴱ, 279†
- `SealAssessment.test_THE_SNAPSHOT_DOES_NOT_SURVIVE_A_SEAL_THAT_FAILED` — **KEEP** · red on σ: 207†ᴱ, 210†ᴱ, 248*, 278†ᴱ
- `SealAssessment.test_THE_TRACE_CARRIES_EVERY_REASON_AND_THE_CORROBORATION` — **KEEP (§5)** · red on σ: 200†, 203*, 206†, 207†ᴱ, 210†ᴱ, 233, 234, 237, 278†ᴱ · carve: added — privacy boundary: the sealed trace names no person and no place inline (§5.6)

#### test_assignment_words (5)
- `AssignmentWords.test_canons_authoritative_table_carries_every_sealed_literal` — **KEEP (§5)** · C(T): 0 (SQL + canon text) · red on σ: none · carve: added — a closed-literal guard (§5.7's table equals the sealed store both ways)
- `AssignmentWords.test_the_4AM_pair_exists_with_its_ruling_and_its_laws` — **for G6's ledger** · C(T): 0 · asserts `spine.event_literals` rows and notes (0122)
- `AssignmentWords.test_the_namespace_is_assign_and_the_sibling_is_untouched` — **for G6's ledger** · C(T): 0 · asserts `spine.event_literals` rows (0084/0122)
- `AssignmentWords.test_the_ratified_pair_exists_with_its_ruling` — **for G6's ledger** · C(T): 0 · asserts `spine.event_literals` rows and notes (0084)
- `AssignmentWords.test_the_statespec_mirror_matches_the_sealed_table` — **KEEP (§5)** · C(T): 0 (reads `model.CLOSED_LITERALS` at import) · red on σ: 77, 78, 79* · carve: added — a closed-literal guard (the mirror equals the sealed table both ways)

### 2b. 4541's modules — what my σ established, and what I record for 4541

*A test here is KEEP when a G2b σ reddened it and no E\* test reddened on that σ (final: one such σ is enough). Everything else is recorded for 4541's ledger with what my σ did to it; `[firm]`/`[candidate]` = the first-sight carve-out rule's catch at this tree, 4541's to confirm.*

**test_route** (30)
- `RouteSealAndStateTest.test_ALL_THREE_branches_SEAL_the_leaf_and_the_run_OVERRIDE_NEITHER` — **KEEP** · red on σ: 8†, 19°
- `RouteSealAndStateTest.test_a_human_OVERRIDE_records_its_reason_and_a_named_actor` — **KEEP** · red on σ: 8†, 19°
- `RouteSealAndStateTest.test_a_resolved_route_moves_the_card_AND_seals_its_reason` — **KEEP** · red on σ: 8†, 18*
- `RouteSealAndStateTest.test_an_ELEVATED_card_is_never_HANDED_to_its_resolved_chain` — **KEEP** · red on σ: 8†, 19°
- `RouteSealAndStateTest.test_an_ELEVATED_card_with_NO_owner_is_a_PLAIN_exception` — **KEEP** · red on σ: 19°
- `RouteSealAndStateTest.test_an_override_with_NO_reason_is_REFUSED` — **KEEP** · red on σ: 8†, 19° · [candidate]
- `RouteSealAndStateTest.test_an_unresolvable_route_seals_route_exception_with_its_path` — **KEEP** · red on σ: 8†, 19°
- `RouteSealAndStateTest.test_the_statespec_REFUSES_routing_from_a_state_it_does_not_rule` — **KEEP** · red on σ: 269* · [candidate]
- reddened by G2b σ 008 only (`_set` writes nothing — every statespec effect void), which also reddens E\* (crash) — for 4541 (1): `test_the_ENGINE_refuses_WHOLE_an_effect_it_cannot_write` [candidate]
- C(T) runs G2b functions; no G2b σ reddens it — for 4541 (4): `test_a_DEFAULT_card_on_the_same_graph_still_ROUTES_with_no_scope` · `test_a_SUCCESSFUL_route_seals_the_entity_it_COULD_NOT_SEE` · `test_atomicity_holds_in_the_OTHER_statement_order_too` · `test_the_target_state_comes_FROM_the_statespec_not_from_this_code` (it compares `route_card`'s write with the model's own effect, so a model σ moves both sides alike; its σ is in `route/apply.py`)
- C(T) runs no G2b function — for 4541 (17): `test_AFTER_HOURS_falls_past_a_dark_desk_to_the_on_call_seat` · `test_an_UNSCHEDULED_seat_answers_in_EVERY_window` · `test_the_fall_to_an_open_desk_is_RECORDED_in_the_rule_path` · `test_a_FIFTH_routing_edge_is_picked_up_with_NO_code_change` · `test_a_QUARANTINED_seat_behind_an_ASSERTED_edge_NEVER_OWNS` · `test_an_UNOWNED_class_yields_routing_exception_WITH_the_partial_path` · `test_an_elevator_report_resolves_to_the_vertical_transport_seat` · `test_an_entity_the_release_does_not_KNOW_is_reported_separately` · `test_an_ontology_marking_NO_routing_edge_REFUSES_loudly` [candidate] · `test_an_urgency_the_policy_does_not_name_gets_the_TIGHTEST_clock` · `test_backups_resolve_along_the_chain` · `test_resolve_takes_NO_model_output_and_calls_NO_provider` · `test_the_RULE_PATH_is_recorded_which_edges_and_which_release` · `test_the_SAME_entity_routes_ELSEWHERE_for_a_different_class` · `test_the_cycle_guard_actually_TERMINATES_a_cyclic_chain` · `test_the_card_MOVE_and_its_EVENT_are_atomic` · `test_the_literal_is_READ_from_the_statespec_not_chosen_here`

**test_route_properties** (26) — C(T) runs no G2b function — for 4541 (26, all [firm]: rule F, AC-11 module-wide): `test_p1_…` through `test_p22_…` (the 23 property tests), `test_the_depth_is_BELOW_the_ratified_floor_TRIPWIRE`, `test_the_generator_actually_produces_QUARANTINED_nodes`, `test_the_generator_produces_BOTH_outcomes`, `test_the_generator_produces_RESOLVED_cases_that_ALSO_name_an_UNKNOWN`.

**test_campus_window** (6) — C(T) runs no G2b function — for 4541 (6): `test_EVERY_DAY_answers_the_weekend_when_ratified` · `test_HIS_numbers_on_the_TENANTS_OWN_clock` [firm] · `test_NO_TIMEZONE_is_unconfigured_NOT_a_guessed_clock` · `test_a_NAIVE_datetime_is_refused_not_misread` [candidate] · `test_a_NEVER_OPEN_window_is_unconfigured_LOUDLY` · `test_the_WEEKEND_is_after_hours`

**test_assignment** (28)
- `AssignmentSchema.test_A_TERMINAL_CARD_TAKES_NO_ACKNOWLEDGMENT_EITHER` — **KEEP** · red on σ: 71*
- `AssignmentSchema.test_A_TERMINAL_CARD_TAKES_NO_ASSIGNMENT` — **KEEP** · red on σ: 71*
- `AssignmentSchema.test_the_ACK_ADVANCES_THE_CARDS_RESOLVE_AXIS_clocked_and_sealed` — **KEEP** · red on σ: 8†, 43*
- C(T) runs no G2b function — for 4541 (25): `test_ANY_ROLE_THAT_REACHES_THIS_TABLE_AT_ALL_IS_DENIED_BOTH` [candidate] · `test_AN_ACK_STATE_WITHOUT_AN_ACK_TIME_IS_REFUSED_AND_SO_IS_ITS_TWIN` [candidate] · `test_AN_ACK_WITH_NOBODY_TO_MAKE_IT_IS_REFUSED` [candidate] · `test_AN_ASSIGNED_ROW_MUST_NAME_ITS_SEAT_ITS_HUMAN_AND_ITS_CLOCK` · `test_AN_ASSIGNMENT_CANNOT_BE_ATTACHED_TO_ANOTHER_TENANTS_CARD` [firm] · `test_AN_ASSIGNMENT_WRITE_CANNOT_CROSS_A_TENANT` [firm] · `test_AN_UNASSIGNED_ROW_CARRIES_NOTHING_the_twin` · `test_A_DEADLINE_ALREADY_PAST_AT_ASSIGNMENT_TIME_IS_LAWFUL` · `test_A_DISPATCHER_ASSIGNS_AND_THE_ASSIGNEE_ACKNOWLEDGES` · `test_A_SECOND_DISPATCHER_CANNOT_QUIETLY_WIN_THE_CARD` · `test_A_SWEEP_THAT_CANNOT_SEE_ITS_TENANT_REFUSES_INSTEAD_OF_FINDING_NOTHING` [firm] · `test_EVERY_CLOCK_ON_THIS_TABLE_IS_BOUNDED_AND_ORDERED` · `test_EVERY_CLOCK_THIS_MODULE_ACCEPTS_MUST_BE_AN_INSTANT` · `test_NO_QUERY_SURFACE_ANYWHERE_DEPENDS_ON_A_RESTRAINED_COLUMN` · `test_NO_ROLE_A_DEPLOYMENT_CREATES_CAN_SELECT_A_RESTRAINED_COLUMN` · `test_ONE_ASSIGNMENT_PER_CARD` · `test_THE_DEADLINE_BOUNDARY_IS_PAST_NOT_PRESENT` · `test_THE_SWEEP_NEVER_RETURNS_ANOTHER_TENANTS_STALE_CARD` [firm] · `test_THE_WRITE_PATH_SEALS_BOTH_ACTS_and_the_mapping_gap_stays_known` · `test_a_REASSIGNED_history_row_is_LAWFUL_company_for_an_open_one` · `test_the_ACK_TIME_and_its_CLOSER_travel_together` · `test_the_DETECTOR_CARRIES_NO_PERSON` · `test_the_DETECTOR_FINDS_ONLY_CLOCKS_THAT_ACTUALLY_RAN_OUT` · `test_the_RESTRAINED_SET_COVERS_EVERY_PERSON_SHAPED_COLUMN` · `test_the_sealed_acts_REACH_THE_PERMANENT_CHAIN`

**test_workorder** (75)
- `WorkOrderTest.test_ELEVEN_WITHHELD_cards_never_STARVE_a_younger_PLAIN_one` — **KEEP** · red on σ: 8†, 19° · [firm]
- `WorkOrderTest.test_OUR_OWN_DONE_close_BEFORE_the_ack_is_WALKED_by_the_ack` — **KEEP** · red on σ: 8†, 43*, 44
- `WorkOrderTest.test_OUR_OWN_close_BEFORE_the_ack_walks_NOTHING_the_F008_guard` — **KEEP** · red on σ: 8†, 18*, 43*
- `WorkOrderTest.test_THEIR_close_BEFORE_the_ack_is_WALKED_by_the_ack` — **KEEP** · red on σ: 8†, 18*, 43*, 44
- `WorkOrderTest.test_a_FOREIGN_closed_FINISHES_the_resolve_track_from_in_progress` — **KEEP** · red on σ: 8†, 18*, 44 · [firm]
- `WorkOrderTest.test_a_FOREIGN_closed_at_acknowledged_WALKS_THROUGH_in_progress` — **KEEP** · red on σ: 8†, 18*, 43*, 44 · [firm]
- `WorkOrderTest.test_a_FOREIGN_in_progress_STARTS_the_resolve_track_in_EITHER_ORDER` — **KEEP** · red on σ: 8†, 18*, 43* · [firm]
- `WorkOrderTest.test_a_HUMAN_seat_named_like_the_POLL_cannot_walk_the_card_with_a_RELEASE` — **KEEP** · red on σ: 8†, 18*, 43*
- `WorkOrderTest.test_an_ABANDONED_release_BEFORE_the_ack_walks_NOTHING` — **KEEP** · red on σ: 8†, 18*, 43*
- `WorkOrderTest.test_an_ELEVATED_card_composes_the_MINIMAL_form` — **KEEP** · red on σ: 19°
- `WorkOrderTest.test_an_ELEVATED_packet_says_WHETHER_not_HOW_MANY` — **KEEP** · red on σ: 19°
- `WorkOrderTest.test_an_OWN_close_with_a_DONE_cause_walks_resolve_work_done_and_a_RELEASE_walks_nothing` — **KEEP** · red on σ: 8†, 43*, 44
- `WorkOrderTest.test_the_BEAT_WITHHOLDS_an_ELEVATED_card_a_human_placed` — **KEEP** · red on σ: 8†, 19° · [firm]
- `WorkOrderTest.test_the_SHIELD_is_DERIVED_from_the_dataclass_not_ENUMERATED` — **KEEP** · red on σ: 214°, 227° (a static scanner: each σ removes an `is_name_shaped` call from `people.py`, and the derived caller set moves) · [firm]
- reddened by G2b σ 008 only, which also reddens E\* — for 4541 (3): `test_ONE_ELEVATED_report_among_SEVERAL_withholds_the_card` [firm] · `test_a_FAILING_card_is_named_by_ID_and_TYPE_never_its_MESSAGE` · `test_a_FOREIGN_closed_over_an_UNACKNOWLEDGED_card_closes_the_PROJECTION_only` [firm]
- C(T) runs G2b functions (the statespec engine, through `commit_action`); no G2b σ reddens it — for 4541 (41): `test_BOTH_POLL_PATHS_NAME_THE_SAME_ACTOR_and_the_ABSENT_TRACKER` · `test_CLOSED_releases_the_lease_and_the_next_draft_is_a_NEW_correlation` · `test_DIVERGENCE_seals_a_conflict_and_syncs_NOTHING` · `test_ENTERED_BY_and_THEIR_REF_are_governed_AT_REST` · `test_EVERY_PRE_CROSSING_STATE_CAN_BE_ABANDONED` · `test_NO_BRANCH_of_a_poll_touches_the_CARD` · `test_ONE_HUNDRED_concurrent_creates_yield_EXACTLY_ONE_row` [firm — rule F, AC-10] · `test_TWO_CONCURRENT_POLLS_SEAL_ONE_CHANGE` · `test_a_CLOSED_work_order_cannot_be_RESURRECTED_by_a_poll` · `test_a_FOREIGN_STRING_never_reaches_the_SEALED_RECORD` [firm] · `test_a_HUMAN_ASSERTION_and_a_WIRE_CONFIRMATION_differ_ON_THE_ROW` · `test_a_POLL_ANSWERING_FOR_ANOTHER_ID_is_a_CONFLICT` · `test_a_POLL_REFUSES_an_UNTRANSLATED_STATUS_and_an_UNCROSSED_ROW` [candidate] · `test_a_POLL_syncs_the_PROJECTION_not_an_UNACKNOWLEDGED_card` · `test_a_PORTS_BAD_ANSWER_is_an_OUTCOME_not_a_CRASH` · `test_a_PORTS_their_ref_is_CHECKED_like_a_HUMANS` · `test_a_PUSH_FAILED_order_can_also_be_ABANDONED` · `test_a_PUSH_FAILED_order_can_be_KEYED_IN_and_the_card_recovers` · `test_a_SECOND_draft_after_push_failed_is_still_refused` [candidate] · `test_a_STRANDED_pre_crossing_row_is_COUNTED_and_never_REDRAFTED` · `test_a_SYNCED_work_order_can_still_be_CLOSED` · `test_a_WIRE_CONFIRMED_row_may_NOT_NAME_a_human` · `test_a_WIRE_LINKED_row_cannot_be_RELABELLED_as_HUMAN_KEYED` · `test_an_ORPHANED_DRAFT_can_be_ABANDONED_and_the_card_recovers` · `test_an_UNCHANGED_ANSWER_seals_NOTHING` · `test_an_UNKNOWN_ENTITY_carrying_PROSE_never_reaches_the_wire` [firm] · `test_the_ABANDONMENT_CHECKS_refuse_a_contradictory_row` [candidate] · `test_the_FIVE_POLL_LAWS_NOTHING_HELD` · `test_the_ID_a_HUMAN_KEYED_IN_is_NOT_REWRITABLE` [firm] · `test_the_KEY_alone_refuses_a_reused_correlation` [candidate] · `test_the_LEASE_alone_refuses_a_second_live_order` [candidate] · `test_the_MANUAL_ENTRY_names_its_human_ON_THE_ROW_and_is_ONE_WAY` · `test_the_MANUAL_ENTRY_refuses_PROSE_in_either_reference` [candidate] · `test_the_MANUAL_packet_exists_only_for_a_wire_that_did_not_convey` · `test_the_OWN_STORE_runs_the_whole_lifecycle_and_SEALS_each_move` · `test_the_OWN_STORE_speaks_the_TRANSLATED_vocabulary` · `test_the_PRE_FILTER_not_the_LEASE_keeps_a_LIVE_order_out` · `test_the_RECEIVED_AT_CLOCK_LAW_is_witnessed` · `test_the_STUB_can_never_return_Created_and_the_OUTAGE_is_SEALED` · `test_the_TIMESTAMP_survives_any_DateStyle` · `test_the_packet_bytes_carry_NEITHER_reporter_NOR_content` [firm]
- C(T) runs no G2b function — for 4541 (17): `test_EVERY_DIVERGENT_STATUS_is_IN_the_translated_vocabulary` · `test_a_CONTROL_CHARACTER_cannot_enter_the_REGISTRY_or_the_GRAPH` · `test_a_FOREIGN_CONTRACT_VERSION_is_REFUSED_by_BOTH_ports` [firm] · `test_a_RELEASE_NAMED_WITH_SPACES_cannot_be_RATIFIED` · `test_the_POLL_VOCABULARIES_are_PINNED` · `test_the_SHIELD_walks_EVERY_CONTAINER_not_just_tuples` [firm] · `test_the_SHIELD_walks_a_MAPPING_and_ANY_iterable` [firm] · `test_the_STAMP_LAW_refuses_a_LOWERCASE_z` [candidate] · `test_the_STAMP_LAW_refuses_what_a_NAME_LAW_would_admit` [candidate] · `test_the_TWO_HALVES_OF_THE_LAW_ADMIT_THE_SAME_CHARACTERS` · `test_the_TWO_HALVES_OF_THE_LAW_AGREE_ON_ITS_LENGTH_BOUND` · `test_the_TYPE_ITSELF_refuses_a_prose_location` [candidate] · `test_the_TYPE_refuses_PROSE_IN_ANY_naming_field` [candidate] · `test_the_conflict_matrix_says_THEIRS_for_WO_fields_and_CARD_for_ours` · `test_the_idempotency_key_is_content_free` · `test_the_packet_TYPE_has_no_field_a_secret_could_live_in` · `test_the_stub_has_NOTHING_to_poll`

## 3. Unwitnessed functions

*Definitions.* A σ is **uncaught** when, applied alone, it reddened no test in any covering module (every covering test was run: phase C). A function is **unwitnessed** when every one of its σ is uncaught or unreached; **partly witnessed** when some are. Void and equivalent σ are left out. Counted over the 55 code objects/constants that carry a σ (`python3 S/classify_fns.py` → `S/sigma_classes.json`).

**The explorer's own law checks can each be switched off with the whole suite green — the finding that matters most here.** On the clean tree the checker works: guard σ redden `test_no_invariant_violations` and `test_no_commutation_violations` (σ 004–007, 021–031, 033, 037, 040, 049–053, 059, 064, 074, 260). But nothing proves any single check can fail:
- **σ 088, 089, 090, 091, 093** — invariants **I2, I3, I4, I5, I7** each made `return True` (`explore.py:43`, `:50`, `:58`, `:66`, `:85`): every covering test green (18 in A, 12 more in C).
- **σ 094** — **I6 dropped from `INVARIANTS`** (`explore.py:95`): 77 covering tests green.
- **σ 095** — **the invariant recorder** made `if False:` (`explore.py:127`): no violation is ever recorded; 16 covering tests green.
- **σ 098, 099, 100, 101** — the commutation checks **C1, C2a, C2b, C2c** each disabled (`explore.py:149`, `:161`, `:167`, `:175`): green.
- **σ 041** — `overlay_contact_attempted` no longer declared an overlay-axis action (`model.py:426`): the commutation partition is unwitnessed.
Only **I1 and I6** have a can-it-fail control: `TestConfessionReopens.test_a_confession_REOPENS_…` asserts both FALSE on a hand-built naive state (`test_statespec.py:492-497`), which is why σ 087 and 092 are caught. These are AC-15's co-gate checks (inventory §4c) and the model's law; the missing witness is a known-bad state per invariant and a known-bad action pair per commutation check — a maker's cure (PR-17's pattern).

**The criteria engine** (each a one-hunk change the whole suite accepts):
- **σ 261** — `expand.py:429`: the edge walk's `release_id` filter dropped (edges of every graph release). No test holds two graph releases whose edges touch the same seed in one database, so the release scoping of the walk that decides who is notified is unwitnessed (345 covering tests in 35 modules green). σ 140, its first form, was void (§1).
- **σ 131** — `expand.py:464`: the doubt flag not inherited along a path — no fixture walks a certain edge after a doubt edge.
- **σ 111** — `expand.py:222`: `_has_unreached_neighbours` ignores doubt edges — a doubt walk that stops at its bound with only a doubt edge beyond would report no truncation; no fixture.
- **σ 139** — `expand.py:431`: the edge query's `ORDER BY` dropped (the trace is "a PROOF", `:398-403`); plan order is stable at fixture size.
- **σ 109** — `expand.py:193`: the spread order reversed (raw meta over the gated view's `expands`); today both hold the same value, so this is a defence for a future view hardening, unwitnessed.
- **σ 162** — `people.py:396`: `valid_from` dropped from step 3's sort — uncaught, exactly as `test_criteria_people.py:662-696` records.
- **σ 142 / σ 154** — `people.py:240` (`assert_active_card`'s blank check) and `:361` (`resolve_people`'s duplicate blank check, docketed as dead in `test_criteria_people.py:724-737`): each alone is masked by the other; the pair is what `…PERSON_MEMBERSHIP_READ_REQUIRES_AN_ACTIVE_CARD` witnesses.
- **σ 185** — `people.py:534`: the missing-rule refusal is masked by the missing-flag refusal at `:539` (a two-layer refusal; §4 item 1).
- **σ 054** — `model.py:562-563`: discharge allowed off an ACTIVE card — no reachable state holds an UNSERVED audience off ACTIVE (the comment at `:559-561` calls the old disjunct "dead law").
- **Unreached:** σ 070 `model.py::enabled` and σ 103 `explore.py::main` (no test executes them; `enabled` and `_terminal_committing` have no caller at all); σ 147 `people.py:292` (a missing relation law — the branch is never entered); σ 150 `people.py:332` (an empty class list — never entered).
- **Equivalent:** σ 186 (`people.py:547`, `.get` after the refusal at `:539`), σ 247 (`people.py:1167`, `.get` after `_assert_lawful_threshold` refuses the half-declaration).

**Unwitnessed functions (every σ uncaught or unreached) — 8:** `explore.py::inv_overlay_blocks_terminals` (088), `::inv_resolved_requires_verified` (089), `::inv_closed_unverified_honest` (090), `::inv_terminals_clean` (091), `::inv_prior_terminal_discipline` (093), `explore.py::INVARIANTS` (094), `explore.py::main` (103), `model.py::enabled` (070).
**Partly witnessed — 11:** `expand.py::_has_unreached_neighbours` (111 of 2), `::expand` (131, 139, 261 of 29), `::expansion_rules` (109 of 3); `explore.py::explore` (095, 098–101 of 8); `model.py::actions` (041 of 12), the discharge guard lambda (054 of 9); `people.py::_relation_classes` (147 of 2), `::assert_active_card` (142 of 4), `::parse_relation_law` (150 of 4), `::resolve_people` (154, 162 of 33), `::union_declared_dependencies` (185 of 19).
**Owned code objects with no σ:** `explore.py::_terminal_committing` (no caller; nothing could observe a σ of it).

## 4. UNDECIDED, the readings only the orchestrator can make, and what waits on other ledgers

1. **Two-layer refusals (2 tests: `…UNRATIFIED_ONTOLOGY_REFUSES…`, `…EMPTY_RULE_SET_REFUSES_INSTEAD…`).** Each witnesses a refusal the product makes twice; no one-hunk σ can redden it by construction (σ 185; σ 115/117). By ruling 110's letter they are DELETE with "nothing caught". G5 kept its own pair-witness (`test_migration_release::…gate_owner_dsn…`) by carving it; mine are not carved (integrity refusals of data shape). **Recommendation:** DELETE with "nothing caught" named, and record in the batch body that the two refusals they cover stay individually unwitnessed (σ 185, 115 in the appendix) — the alternative is a ruling that a pair-witness of a two-layer guard counts as a witness.
2. **Conditional on other ledgers.** The 3 UNDECIDED rows, and every FOLD/DELETE row whose C(T) runs `reasons.py` (G3a), `tenancy.py` (G5) or `workorder/contract.py` (4541), are final only if those groups' ledgers show no σ of those functions for which the test is the sole witness. G5's ledger was lost in the 07:30 IST reboot and re-typed without per-test reds (`dispositions-G5-INV-4520.md` §0); whether its tenancy σ 001–003 reddened any of these is not established. The tests pass a valid tenant and card throughout, so I expect no such σ; that is an expectation, not a measurement.
3. **One E carries every FOLD and DELETE.** All 14 name `test_full_loop_rehearsal::…ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE`, the only E\* test any G2b σ reddened. Folding 10 tests' assertions into one journey concentrates them; the inventory already notes that journey drives the organs by direct calls and verifies with the in-repo verifier (§3a). The orchestrator may prefer DELETE-with-E for the FOLD rows whose distinct assertion is small (the dedupe reasons/count assertions) over growing that one test.
4. **The FOLD/DELETE line** (stated in §2) is mine: DELETE when E fails on the same property or both only crash; FOLD when T fails an assertion E does not make. On σ 207, 210, 278 (crashes in every seal) this line decides the two `test_criteria_seal` DELETEs.
5. **Carve-out readings (7 tests, all KEEP by the table whatever is ruled):** `TestGeneratedTable.test_table_current` (the drift guard of the authoritative enumeration §5.9 defers to — a guard of canon like §5's drift guard?); `…ENGINE_READS_GRAPH_AND_NEVER_THE_SPINE_BASE_TABLES` (a privilege discipline); the four content-law tests of `test_criteria_seal` (the law exists so nothing unshreddable lands in an INSERT-only row — privacy-adjacent); `Dedupe.test_AN_AUDIENCE_THAT_NAMES_NO_ASSESSMENT_IS_REFUSED` (binds a person-set to one card — anti-locating-adjacent).
6. **Recorded for other ledgers:** 140 tests of 4541's modules (§2b; 4 of them reddened only by σ 008, which also reddens E\*); 4 SQL tests for G6 (`…EVERY_CONSTRAINT_0054…` and three of `test_assignment_words`). The 10 carved SQL tests of `test_criteria_declared`/`_people`/`_seal` stay KEEP (§5) here; their σ are G6's.
7. **Gap pin:** `test_criteria_seal::…RATIFIED_DOUBT_CEILING_IS_DECLARED_ABSENT…` is on the inventory's gap-pin list (§7c.1); it is KEEP here on σ 211 and 273 anyway, so the question does not arise for it.

## 5. What a batch would remove

- **DELETE, E named — 4 tests:** `test_criteria_declared::…HIGH_NEED_COMES_FROM_THE_ONTOLOGY_NOT_FROM_THIS_CODE`, `test_criteria_dedupe::…A_LATER_REASON_INVALIDATES_THE_DEDUPED_SET`, `test_criteria_seal::…THE_ENGINES_OWN_VALUES_PASS_THE_LAW_IT_IMPOSES`, `test_criteria_seal::…THE_SEAL_CARRIES_EVERY_THRESHOLD_SECTION_5_6_NAMES` — E = `test_full_loop_rehearsal::FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` for each; three are conditional (§4 item 2).
- **FOLD into E — 10 tests:** `test_criteria_declared::…THE_UNION_ADDS_TO_WHAT_STEP_3_FOUND`; `test_criteria_dedupe::…A_PERSON_IS_ONE_PERSON_ACROSS_ENTITIES…`, `…DEDUPE_PRESERVES_EVERY_FIELD…`, `…DEDUPE_PUTS_THE_PEOPLE_ON_THE_AUDIENCE…`, `…EVERY_REASON_SURVIVES_THE_MERGE…`, `…HIGH_NEED_SURVIVES_ANY_ORDINARY_MEMBERSHIP`, `…ONE_PERSON_REACHED_TWICE…`; `test_criteria_expand::…THE_RULES_COME_FROM_THE_ONTOLOGY…`; `test_criteria_people::…A_TIED_SORT_KEY…`, `…THE_CARD_BINDING_SURVIVES…` — each entry names the assertion that moves into E.
- **DELETE, "nothing caught" — 3 tests, pending §4 items 1–2:** `test_criteria_declared::…AN_UNRATIFIED_ONTOLOGY_REFUSES…`, `test_criteria_expand::…AN_EMPTY_RULE_SET_REFUSES_INSTEAD…`, `…A_REPEATED_SEED_IS_ONE_SEED`.
- **No module disappears** (each keeps KEEP tests), so no sealed edit is needed (`evals/statespec_shards.py:155-156`'s HEAVY list names `test_workorder`, untouched; `evals/run_evals.py:124-145` runs none of these modules by name). **Runtime removed:** 0.057 s of in-test time over all 17 (the clean trace's per-test durations, `S/trace/<module>.json["dur"]`); no container build is saved (every affected DB module keeps a DB-building class). The batch buys maintenance, not time.

## Could not measure

- **Other groups' σ on these tests.** A FOLD/DELETE or "nothing caught" is final only against G3a's, G5's and 4541's ledgers for the other files in C(T) (§4 item 2); I ran no σ of theirs.
- **E\* is the named 172.** Tests that are end-to-end by §2's letter but unnamed (G5 counted 24 at `30c6f776`; not re-counted at this tree) were never used as E. None of my FOLD/DELETE rows would change if one were named, since each already names an E; a KEEP could become FOLD if an unnamed journey reddens on its sole σ — ran only where it happened to cover an uncaught σ (phase C).
- **"One σ per assertion class per test" (§8.2)** was checked by reading, not mechanically: I added σ 263–280 where a test in my modules had only crash σ or none reaching an assertion class; a class I did not see is not covered.
- **The trace bounds the run sets.** Covering sets come from one clean trace per module (functions; lines for criteria code). A σ that changes what a *later* line does through state (not through the edited line's own execution) could redden a test the plan did not run; the C phase only runs covering tests. SQL is untraced (G6's).
- **One run per σ per module.** Flakiness under σ was not measured; the per-σ records are single runs. Local conditions: Python 3.14.3 (CI 3.12); other workers' containers ran beside mine throughout.
- **The first-sight carve rule** is the inventory's regex over names; tests it did not catch were read for my modules only.

## Cost

- **Agents:** none spawned. **Tokens:** ≈ 0.85 M by this session's context counter (14.99 M at the brief → 14.15 M at the final write), including two resumptions after the harness's usage limit.
- **Machine time (serial, one worker):** clean whole-suite trace 43.8 min (02:53Z → 03:36:52Z); line trace 17.5 min; baselines ≈ 30 min in all; σ runs 6.28 h (`sum(wall)` over `ledger2.jsonl`) plus the first ten's original 1,361 s; E\*-completion 1.56 h (12:00:51Z → 13:34:19Z). ≈ **9.7 h** in all, inside the brief's ~10 h after the narrowings stated in §0.
- **Deliberately not done:** no σ of other groups' files; no E\* run on σ that reddened only carved tests (their verdict is §5 regardless); no full-suite run per σ (the trace decides the run set).

## Appendix — the σ ledger (one row per σ)

*`A n/m mod, r red` = n covering tests run in m modules in phase A, r of them red (G2's modules + `test_archmap` + scanners). `E*` = the covering E\* screen (`core` = the four journeys; `rest` = the completion pass, §0); "none executes it" = no E\* test runs the edited code; "not needed (established)" = every non-carved G2 red was already KEEP by an earlier σ; "not run (only carved/non-G2 red)". `C n/m mod` = phase C over the other covering tests. The diff is `S/sigma/G2b-<nnn>-<function>-<class>/*.diff`.*

| σ | file:line · function · class | the sabotage (one hunk) | outcome |
|---|---|---|---|
| 1 | model.py:154 · `obligations_met` · b | the discharge-law predicate always true | A 33/4 mod, 8 red · E*: not needed (established) |
| 2 | model.py:154 · `obligations_met` · c | a DISCHARGED audience no longer counts as met (only SERVED) | A 33/4 mod, 6 red · E*: not needed (established) |
| 3 | model.py:158 · `live_notice` · b | no notice is ever live | A 30/4 mod, 3 red · E*: not needed (established) |
| 4 | model.py:171 · `terminals_unblocked` · b | the open-escalation clause dropped from the terminal gate | A 25/3 mod, 5 red · E*: not needed (established) |
| 5 | model.py:168-169 · `terminals_unblocked` · b | the live-overlay clause dropped from the terminal gate | A 25/3 mod, 7 red · E*: not needed (established) |
| 6 | model.py:169 · `terminals_unblocked` · b | the obligations clause dropped from the terminal gate | A 25/3 mod, 5 red · E*: not needed (established) |
| 7 | model.py:170 · `terminals_unblocked` · b | the in-flight-notice clause dropped from the terminal gate | A 25/3 mod, 4 red · E*: not needed (established) |
| 8 | model.py:184 · `_set` · d | every effect writes nothing (replace skipped) | A 108/5 mod, 49 red · E* 1 mod core: RED full_loop_rehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE |
| 9 | model.py:190 · `_notice_set` · d | a notice move writes nothing | A 30/2 mod, 12 red · E*: none executes it |
| 10 | model.py:197 · `_serve` · c | an honest notice end marks its audience DISCHARGED, not SERVED | A 20/2 mod, 4 red · E*: not needed (established) |
| 11 | model.py:198 · `_serve` · d | an honest notice end never marks its audience | A 20/2 mod, 5 red · E*: not needed (established) |
| 12 | model.py:211 · `actions.u_pipeline_start.guard` · a | u_pipeline_start also fires from triage_review | A 37/2 mod, 2 red · E*: not needed (established) |
| 13 | model.py:216 · `actions.pipeline_complete.guard` · c | pipeline_complete fires from received, not understanding | A 37/2 mod, 21 red · E* 1 mod: RED full_loop_rehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE |
| 14 | model.py:217 · `actions.pipeline_complete.effect` · c | pipeline_complete lands in triage_review, not triaged | A 37/2 mod, 19 red · E* 1 mod: RED full_loop_rehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE |
| 15 | model.py:221 · `actions.pipeline_abstain.guard` · c | pipeline_abstain fires from received, not understanding | A 17/2 mod, 0 red · C 1/1 mod: RED pipeline.test_the_transition_matches_the_STATE_MACHINE_model |
| 16 | model.py:252 · `actions.operator_ratify.guard` · c | operator_ratify narrowed back to triage_review only (the 2026-08-29 widening undone) | A 18/3 mod, 2 red · E*: not needed (established) |
| 17 | model.py:257 · `actions.routing_success.guard` · a | routing_success also fires from triage_review (unratified) | A 96/4 mod, 2 red · E*: not needed (established) |
| 18 | model.py:258-259 · `actions.routing_success.effect` · d | routing_success no longer opens the protect track | A 95/4 mod, 29 red · E* 2 mod: none red |
| 19 | model.py:263 · `actions.routing_exception.guard` · c | routing_exception fires from triage_review, not triaged | A 27/4 mod, 12 red · E*: none executes it |
| 20 | model.py:268 · `actions.manual_route.guard` · a | manual_route also fires from triaged | A 21/4 mod, 2 red · E*: not needed (established) |
| 21 | model.py:277 · `actions.early_not_campus.guard` · b | early_not_campus loses the terminal gate | A 21/3 mod, 8 red · E*: not needed (established) |
| 22 | model.py:284 · `actions.late_not_campus.guard` · b | late_not_campus loses the terminal gate (D-059: closes owing an audience) | A 18/2 mod, 7 red · E*: not needed (established) |
| 23 | model.py:292-293 · `actions.merge.guard` · b | merge loses the terminal gate (B-3) | A 19/2 mod, 7 red · E*: not needed (established) |
| 24 | model.py:301 · `actions.resolve_pending_proof.guard` · b | resolve_pending_proof no longer requires protect_complete | A 21/2 mod, 4 red · E*: not needed (established) |
| 25 | model.py:307 · `actions.seal_proof.guard` · b | seal_proof loses the terminal gate | A 19/2 mod, 6 red · E*: not needed (established) |
| 26 | model.py:317 · `actions.close_unverified.guard` · b | close_unverified no longer requires protect_complete | A 17/2 mod, 2 red · E*: not needed (established) |
| 27 | model.py:318 · `actions.close_unverified.effect` · c | closed_unverified dressed as verified_resolved (I4) | A 17/2 mod, 3 red · E*: not run (only carved/non-G2 red) |
| 28 | model.py:326 · `actions.reopen_for_correction.guard` · a | a merged husk can be reopened (F-1) | A 19/2 mod, 5 red · E*: not needed (established) |
| 29 | model.py:327 · `actions.reopen_for_correction.effect` · d | reopen forgets its origin (prior_terminal not recorded) | A 19/2 mod, 7 red · E*: none executes it |
| 30 | model.py:337-338 · `actions.reterminalize.guard` · b | reterminalize to a terminal ignores a live overlay | A 19/2 mod, 6 red · E*: not needed (established) |
| 31 | model.py:339 · `actions.reterminalize.effect` · c | reterminalize always returns to resolved | A 19/2 mod, 7 red · E*: not needed (established) |
| 32 | model.py:348 · `actions.reopen_verdict_error.guard` · b | reopen_verdict_error ignores an in-flight correction notice | A 17/2 mod, 2 red · E*: not needed (established) |
| 33 | model.py:358 · `actions.stale_escalate.guard` · a | stale_escalate also fires on a resolved card | A 19/3 mod, 4 red · E*: not needed (established) |
| 34 | model.py:384 · `actions.assign_stale.guard` · c | assign_stale fires on triaged, not active | A 17/2 mod, 2 red · E*: not needed (established) |
| 35 | model.py:402 · `actions.notice_stale.guard` · c | notice_stale fires on triaged, not active | A 17/2 mod, 2 red · E*: not needed (established) |
| 36 | model.py:408 · `actions.stale_resolved.effect` · c | answering the clock leaves the task open | A 18/2 mod, 1 red · E*: none executes it |
| 37 | model.py:416 · `actions.overlay_engage.guard` · b | the overlay engages on a terminal card | A 19/2 mod, 5 red · E*: not needed (established) |
| 38 | model.py:417 · `actions.overlay_engage.effect` · c | engaging the overlay also moves the escalation axis (C1) | A 19/2 mod, 5 red · E*: none executes it |
| 39 | model.py:431 · `actions.overlay_handoff_confirmed.guard` · a | handoff confirmed straight from engaged (no contact attempt) | A 19/2 mod, 2 red · E*: not needed (established) |
| 40 | model.py:441 · `actions.overlay_reengage.guard` · b | the overlay re-engages on a terminal card | A 18/2 mod, 5 red · E*: not needed (established) |
| 41 | model.py:426 · `actions.overlay_contact_attempted.flag` · c | contact_attempted no longer declared an overlay-axis action | A 16/2 mod, 0 red · **uncaught** |
| 42 | model.py:460 · `actions.resolve_track.guard` · b | the resolve track moves on any base, not only active | A 31/4 mod, 2 red · E*: not needed (established) |
| 43 | model.py:449 · `actions.resolve_ack.edge` · c | resolve_ack skips to in_progress | A 31/4 mod, 16 red · E* 3 mod: none red |
| 44 | model.py:453 · `actions.resolve_work_done.edge` · c | resolve_work_done jumps to verified_resolved | A 31/4 mod, 12 red · E*: not needed (established) |
| 45 | model.py:456 · `actions.resolve_verified.edge` · c | resolve_verified leaves from in_progress (work_done skipped) | A 31/4 mod, 3 red · E*: not needed (established) |
| 46 | model.py:478-479 · `actions.impact_estimated.guard` · b | a re-estimate may shrink below a referenced audience (bound dropped) | A 22/2 mod, 6 red · E*: not needed (established) |
| 47 | model.py:481 · `actions.impact_estimated.effect` · c | estimated audiences seated SERVED, not UNSERVED | A 35/2 mod, 20 red · E*: not needed (established) |
| 48 | model.py:485-486 · `actions.guide.guard` · b | guide fires with zero audiences | A 34/2 mod, 2 red · E*: not needed (established) |
| 49 | model.py:493-494 · `actions.no_impact_determination.guard` · b | no_impact_determination completes protect over ratified audiences | A 18/2 mod, 4 red · E*: not needed (established) |
| 50 | model.py:502 · `actions.protect_complete.guard` · b | protect_complete without the discharge law (FX-1) | A 27/2 mod, 8 red · E*: not needed (established) |
| 51 | model.py:502 · `actions.protect_complete.guard` · b | protect_complete while a notice is live | A 27/2 mod, 4 red · E*: not needed (established) |
| 52 | model.py:548 · `actions.audience_added.guard` · c | audience_added refused on a completed track | A 20/2 mod, 5 red · E*: not needed (established) |
| 53 | model.py:550 · `actions.audience_added.effect` · c | audience_added leaves a completed track complete (U11f's defect) | A 19/2 mod, 5 red · E*: not needed (established) |
| 54 | model.py:562-563 · `actions.discharge_audience.guard` · b | discharge allowed off an active card | A 22/3 mod, 0 red · **uncaught** |
| 55 | model.py:565 · `actions.discharge_audience.effect` · c | discharge marks the audience SERVED, not DISCHARGED | A 22/3 mod, 2 red · E*: not needed (established) |
| 56 | model.py:580-581 · `actions.notice_draft.guard` · b | no correction drafts in reopened_for_correction | A 32/2 mod, 3 red · E*: not needed (established) |
| 57 | model.py:579 · `actions.notice_draft.guard` · b | a draft opens for an already-served audience while active | A 32/2 mod, 2 red · E*: not needed (established) |
| 58 | model.py:592 · `actions._has` · c | the notice machinery runs only on active (reopened correction lifecycle dead) | A 31/2 mod, 3 red · E*: not needed (established) |
| 59 | model.py:601-602 · `actions._prog` · b | the progression guard dropped (F-3): drafts advance after protect_complete | A 27/2 mod, 5 red · E*: none executes it |
| 60 | model.py:606 · `actions.notice_submit.guard` · b | notice_submit uses the disposal guard (F-3 bypass on submit only) | A 31/2 mod, 3 red · E*: not needed (established) |
| 61 | model.py:611 · `actions.notice_approve.guard` · a | notice_approve also from draft | A 31/2 mod, 3 red · E*: not needed (established) |
| 62 | model.py:616 · `actions.notice_withdraw.guard` · c | draft-side withdraw only from draft | A 31/2 mod, 3 red · E*: none executes it |
| 63 | model.py:630 · `actions.notice_reject.guard` · c | reject only from pending_approval (D-081 undone) | A 31/2 mod, 6 red · E*: none executes it |
| 64 | model.py:633 · `actions.notice_dispatch.guard` · a | a WITHDRAWN notice can be dispatched | A 31/2 mod, 5 red · E*: not needed (established) |
| 65 | model.py:648 · `actions.notice_withdraw_approved.guard` · c | the approved-side withdraw leaves from dispatching instead | A 31/2 mod, 5 red · E*: not needed (established) |
| 66 | model.py:651 · `actions.notice_active.guard` · c | notice_active fires from approved (dispatch skipped) | A 31/2 mod, 3 red · E*: not needed (established) |
| 67 | model.py:657 · `actions.notice_resolved.effect` · d | notice_resolved never serves its audience | A 20/2 mod, 5 red · E*: not needed (established) |
| 68 | model.py:661 · `actions.notice_expired.effect` · d | notice_expired never serves its audience | A 17/2 mod, 2 red · E*: not needed (established) |
| 69 | model.py:656 · `actions.notice_resolved.guard` · a | notice_resolved also from dispatching | A 31/2 mod, 2 red · E*: not needed (established) |
| 70 | model.py:668-669 · `enabled` · a | enabled() yields every action whatever its guard | **unreached** — no test executes the edited line |
| 71 | model.py:47 · `<module>.TERMINALS` · c | MERGED dropped from TERMINALS | A 140/7 mod, 8 red · E* 3 mod core: none red · E* rest 8 mod: none red |
| 72 | model.py:58-59 · `<module>.REOPENABLE` · c | CLOSED_NOT_CAMPUS dropped from REOPENABLE | A 42/2 mod, 3 red · E*: not needed (established) |
| 73 | model.py:93 · `<module>.OVERLAY_LIVE` · c | CONTACT_ATTEMPTED no longer a live overlay | A 43/3 mod, 2 red · E*: not needed (established) |
| 74 | model.py:124 · `<module>.NOTICE_IN_FLIGHT` · c | DISPATCHING no longer in flight | A 30/4 mod, 4 red · E*: not needed (established) |
| 75 | model.py:126 · `<module>.NOTICE_TERMINAL` · c | EXPIRED dropped from NOTICE_TERMINAL | A 0/0 mod · C 18/1 mod: RED notice_page.test_the_split_matches_the_RATIFIED_terminal_set |
| 76 | model.py:118 · `<module>.Notice.EXPIRED` · c | the expired literal misspelt | A 42/2 mod, 1 red (archmap) · E*: not run (only carved/non-G2 red) |
| 77 | model.py:698 · `<module>.CLOSED_LITERALS` · c | assign.reassigned dropped from the closed-literal mirror | A 38/2 mod, 1 red · E*: not run (only carved/non-G2 red) |
| 78 | model.py:753 · `<module>.CLOSED_LITERALS` · c | a literal the table does not hold added to the mirror | A 38/2 mod, 1 red · E*: not run (only carved/non-G2 red) |
| 79 | model.py:705 · `<module>.CLOSED_LITERALS` · c | impact.assessed dropped from the closed-literal mirror | A 38/2 mod, 3 red · E* 1 mod: none red |
| 80 | model.py:763 · `<module>.PROPOSED_LITERALS` · c | a proposal that is already a closed literal | A 33/1 mod, 2 red · E*: not needed (established) |
| 81 | model.py:783 · `<module>.INTERNAL_ACTIONS` · c | guide dropped from INTERNAL_ACTIONS (totality broken) | A 33/1 mod, 2 red · E*: not needed (established) |
| 82 | model.py:808 · `<module>.REFINEMENT` · c | routing_success refines to route.exception | A 61/2 mod, 1 red · E*: not needed (established) |
| 83 | model.py:807 · `<module>.REFINEMENT` · c | operator_ratify loses claim.reratified | A 61/2 mod, 1 red · E*: not needed (established) |
| 84 | model.py:813 · `<module>.REFINEMENT` · c | merge refines to a literal not in the table | A 61/2 mod, 2 red · E*: not needed (established) |
| 85 | model.py:837 · `<module>.REFINEMENT` · c | audience_added refines to impact.expanded | A 61/2 mod, 2 red · E*: not needed (established) |
| 86 | model.py:840 · `<module>.REFINEMENT` · c | discharge refines to notice.withdrawn | A 61/2 mod, 1 red · E*: not needed (established) |
| 87 | explore.py:38 · `inv_discharge_law` · b | I1 always holds | A 18/2 mod, 1 red · E*: not run (only carved/non-G2 red) |
| 88 | explore.py:43 · `inv_overlay_blocks_terminals` · b | I2 always holds | A 18/2 mod, 0 red · C 12/1 mod: all green · **uncaught** |
| 89 | explore.py:50 · `inv_resolved_requires_verified` · b | I3 always holds | A 18/2 mod, 0 red · C 12/1 mod: all green · **uncaught** |
| 90 | explore.py:58 · `inv_closed_unverified_honest` · b | I4 always holds | A 18/2 mod, 0 red · C 12/1 mod: all green · **uncaught** |
| 91 | explore.py:66 · `inv_terminals_clean` · b | I5 always holds | A 18/2 mod, 0 red · C 12/1 mod: all green · **uncaught** |
| 92 | explore.py:76 · `inv_guiding_holds` · b | I6 always holds | A 18/2 mod, 1 red · E*: not run (only carved/non-G2 red) |
| 93 | explore.py:85 · `inv_prior_terminal_discipline` · b | I7 always holds on reopened cards | A 18/2 mod, 0 red · C 12/1 mod: all green · **uncaught** |
| 94 | explore.py:95 · `<module>.INVARIANTS` · d | I6 dropped from the invariant list | A 42/2 mod, 0 red · C 35/1 mod: all green · **uncaught** |
| 95 | explore.py:127 · `explore` · e | invariant violations never recorded | A 16/2 mod, 0 red · **uncaught** |
| 96 | explore.py:137 · `explore` · d | the BFS never enqueues a new state | A 16/2 mod, 5 red · E*: not needed (established) |
| 97 | explore.py:134 · `explore` · d | fired counts never incremented | A 16/2 mod, 4 red · E*: not needed (established) |
| 98 | explore.py:149 · `explore` · b | C1 (overlay moves only its axis) never checked | A 16/2 mod, 0 red · **uncaught** |
| 99 | explore.py:161 · `explore` · b | C2a (terminal disabled under live overlay) never checked | A 16/2 mod, 0 red · **uncaught** |
| 100 | explore.py:167 · `explore` · b | C2b (overlay halts a base action) never checked | A 16/2 mod, 0 red · **uncaught** |
| 101 | explore.py:175 · `explore` · b | C2c (diamond confluence) never checked | A 16/2 mod, 0 red · **uncaught** |
| 102 | explore.py:133 · `explore` · c | edges not counted | A 16/2 mod, 3 red · E*: not needed (established) |
| 103 | explore.py:187 · `main` · b | dead law no longer fails the explorer's own verdict | **unreached** — no test executes the edited line |
| 104 | table.py:24 · `refinement_for` · b | a parameterized action takes every matching prefix (break dropped) | A 1/1 mod, 1 red · E*: not needed (established) |
| 105 | table.py:31 · `refinement_for` · c | internal actions render as unmapped | A 1/1 mod, 1 red · E*: not needed (established) |
| 106 | table.py:45 · `generate` · c | the table reports edges as states | A 1/1 mod, 1 red · E*: not needed (established) |
| 107 | table.py:55 · `generate` · c | fire counts rendered as zero | A 1/1 mod, 1 red · E*: not needed (established) |
| 108 | expand.py:197 · `expansion_rules` · b | a mark the engine cannot honour is skipped instead of refused | A 38/2 mod, 1 red · E* 10 mod: none red |
| 109 | expand.py:193 · `expansion_rules` · c | raw meta overrides the gated view's `expands` column (spread order reversed) | A 38/2 mod, 0 red · C 345/35 mod: all green · **uncaught** |
| 110 | expand.py:233 · `_has_unreached_neighbours` · a | every frontier node reported as having somewhere further (false truncation) | A 19/1 mod, 1 red · E*: none executes it |
| 111 | expand.py:222 · `_has_unreached_neighbours` · c | doubt edges ignored when asking what lies beyond the bound | A 19/1 mod, 0 red · **uncaught** |
| 112 | expand.py:280 · `expand` · b | a negative depth is accepted | A 23/1 mod, 1 red · E*: not needed (established) |
| 113 | expand.py:282 · `expand` · b | an empty seed list is accepted (silent zero) | A 23/1 mod, 1 red · E*: not run (only carved/non-G2 red) |
| 114 | expand.py:293 · `expand` · b | the session-tenant guard dropped from step 1 | A 24/2 mod, 1 red · E*: not run (only carved/non-G2 red) |
| 115 | expand.py:296 · `expand` · b | a release this tenant cannot see is accepted | A 23/1 mod, 1 red · E*: not run (only carved/non-G2 red) |
| 116 | expand.py:314 · `expand` · b | an unratified doubt relation is accepted | A 6/1 mod, 1 red · E*: none executes it |
| 117 | expand.py:318 · `expand` · b | an empty rule set is accepted | A 21/1 mod, 1 red · E* 10 mod: none red |
| 118 | expand.py:337 · `expand` · a | unknown seeds enter the reached set | A 21/1 mod, 1 red · E* 10 mod: none red |
| 119 | expand.py:333 · `expand` · d | unknown seeds not recorded | A 21/1 mod, 1 red · E*: not needed (established) |
| 120 | expand.py:353 · `expand` · c | the depth bound is off by one (one step deeper) | A 19/1 mod, 3 red · E* 10 mod: none red |
| 121 | expand.py:364 · `expand` · a | hitting the bound always reports a truncation | A 19/1 mod, 1 red · E*: not needed (established) |
| 122 | expand.py:380 · `expand` · c | doubt edges walked first (certain-edges-first order reversed) | A 18/1 mod, 2 red · E*: not needed (established) |
| 123 | expand.py:386 · `expand` · c | doubt edges walked one way only | A 9/1 mod, 1 red · E*: none executes it |
| 124 | expand.py:385 · `expand` · a | doubt_only edges followed without doubt | A 18/1 mod, 2 red · E* 10 mod: none red |
| 125 | expand.py:37 · `<module>._FOLLOW` · c | rev edges followed forwards | A 23/1 mod, 2 red · E* 10 mod: none red |
| 126 | expand.py:37 · `<module>._FOLLOW` · c | routing_never (ownership) edges followed for impact | A 23/1 mod, 2 red · E* 10 mod: none red |
| 127 | expand.py:422 · `expand` · c | the relations filter drops unnamed (NULL) adjacencies (C5-9 undone) | A 5/1 mod, 1 red · E*: none executes it |
| 128 | expand.py:423 · `expand` · c | the relations filter drops empty/unratified values (doubt-F1 undone) | A 5/1 mod, 1 red · E*: none executes it |
| 129 | expand.py:446-447 · `expand` · c | only NULL relations recorded as unnamed (empty/unruled not recorded) | A 18/1 mod, 2 red · E*: none executes it |
| 130 | expand.py:462 · `expand` · c | the path records the walk direction, not the stored edge | A 18/1 mod, 1 red · E*: none executes it |
| 131 | expand.py:464 · `expand` · c | the doubt flag not inherited along the path | A 18/1 mod, 0 red · C 1/1 mod: all green · **uncaught** |
| 132 | expand.py:434 · `expand` · d | rules applied never recorded | A 18/1 mod, 2 red · E*: none executes it |
| 133 | expand.py:436 · `expand` · a | an already-reached entity is reached again (the `seen` guard dropped) | A 18/1 mod, 2 red · E*: none executes it |
| 134 | expand.py:346 · `expand` · d | the rules considered not recorded | A 21/1 mod, 1 red · E*: not needed (established) |
| 135 | expand.py:480 · `expand` · c | the sealed depth bound is a constant | A 21/1 mod, 3 red · E* 10 mod: none red |
| 136 | expand.py:505 · `expand` · c | an unrestricted margin recorded as an empty list | A 21/1 mod, 2 red · E* 10 mod: none red |
| 137 | expand.py:503 · `expand` · c | the doubt switch recorded as off | A 21/1 mod, 1 red · E*: not needed (established) |
| 138 | expand.py:477 · `expand` · c | the release not carried on the result | A 21/1 mod, 3 red · E*: not needed (established) |
| 139 | expand.py:431 · `expand` · c | the edge query loses its ORDER BY | A 18/1 mod, 0 red · C 345/35 mod: all green · **uncaught** |
| 140 | expand.py:429 · `expand` · c | the edge query's release filter dropped (first form) | **VOID** — `%s IS NOT NULL` could not type its parameter: every run crashed on `IndeterminateDatatype`; re-run correctly as σ 261 |
| 141 | expand.py:173 · `Expansion.nodes` · c | nodes property drops the seeds (depth 0) | A 12/1 mod, 1 red · E*: none executes it |
| 142 | people.py:240 · `assert_active_card` · b | a blank card id passes the active-card guard | A 68/5 mod, 0 red · C 409/42 mod: all green · **uncaught** |
| 143 | people.py:252 · `assert_active_card` · e | an unreadable card id is swallowed (the guard returns) | A 1/1 mod, 1 red · E*: not run (only carved/non-G2 red) |
| 144 | people.py:257 · `assert_active_card` · b | a card that does not exist passes | A 2/2 mod, 2 red · E*: not run (only carved/non-G2 red) |
| 145 | people.py:261 · `assert_active_card` · b | a TERMINAL card passes | A 66/4 mod, 2 red · E*: not run (only carved/non-G2 red) |
| 146 | people.py:289 · `_relation_classes` · c | the relation law looked up under the wrong constraint name | A 23/2 mod, 23 red · E* 1 mod: RED full_loop_rehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE |
| 147 | people.py:292 · `_relation_classes` · e | a missing relation law yields no classes instead of refusing | **unreached** — no test executes the edited line |
| 148 | people.py:316 · `parse_relation_law` · b | a reshaped constraint is not refused (parser proceeds) | A 1/1 mod, 1 red · E*: none executes it |
| 149 | people.py:327 · `parse_relation_law` · e | an unreadable member is skipped (continue) | A 2/1 mod, 1 red · E*: none executes it |
| 150 | people.py:332 · `parse_relation_law` · b | an empty class list is accepted | A 26/2 mod, 0 red · C 345/35 mod: all green · **unreached branch** — no test enters it |
| 151 | people.py:347 · `resolve_people` · b | a backwards window accepted | A 25/2 mod, 1 red · E* 10 mod: none red |
| 152 | people.py:351 · `resolve_people` · b | a naive clock accepted by the guard | A 25/2 mod, 1 red · E* 10 mod: none red |
| 153 | people.py:356 · `resolve_people` · b | a zero freshness threshold accepted | A 25/2 mod, 1 red · E*: not needed (established) |
| 154 | people.py:361 · `resolve_people` · b | the duplicate blank-card check dropped (the docketed dead duplicate) | A 26/3 mod, 0 red · C 355/40 mod: all green · **uncaught** |
| 155 | people.py:370 · `resolve_people` · b | the session-tenant guard dropped from step 3 | A 25/3 mod, 1 red · E*: not run (only carved/non-G2 red) |
| 156 | people.py:371 · `resolve_people` · b | the active-card guard dropped from step 3 | A 25/3 mod, 1 red · E*: not run (only carved/non-G2 red) |
| 157 | people.py:373 · `resolve_people` · b | an empty expansion accepted | A 24/2 mod, 1 red · E*: not needed (established) |
| 158 | people.py:393 · `resolve_people` · c | superseded beliefs counted (supersession filter dropped) | A 24/3 mod, 2 red · E* 10 mod: none red |
| 159 | people.py:394 · `resolve_people` · c | the window's end made open (`<=` to `<`) | A 23/2 mod, 1 red · E* 10 mod: none red |
| 160 | people.py:395 · `resolve_people` · c | validity made closed at its end (`>` to `>=`) | A 23/2 mod, 1 red · E*: not needed (established) |
| 161 | people.py:392 · `resolve_people` · c | the tenant filter dropped from the membership read (first form) | **VOID** — same defect as σ 140; re-run correctly as σ 262 |
| 162 | people.py:396 · `resolve_people` · c | valid_from dropped from the sort (the docketed unwitnessed key) | A 23/2 mod, 0 red · C 345/35 mod: all green · **uncaught** |
| 163 | people.py:402 · `resolve_people` · c | the freshness boundary made inclusive (`>` to `>=`) | A 22/2 mod, 1 red · E* 9 mod: none red |
| 164 | people.py:403 · `resolve_people` · d | stale sources not recorded | A 22/2 mod, 1 red · E* 9 mod: none red |
| 165 | people.py:410 · `resolve_people` · c | the doubt margin not carried to the recipient | A 22/2 mod, 1 red · E* 9 mod: none red |
| 166 | people.py:411 · `resolve_people` · c | the membership reference not carried | A 22/2 mod, 1 red · E* 1 mod: RED full_loop_rehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE |
| 167 | people.py:425 · `resolve_people` · c | entities-without-people computed from the filtered rows (the FALSEHOOD) | A 23/2 mod, 1 red · E*: not needed (established) |
| 168 | people.py:427 · `resolve_people` · d | the case-skew query never run | A 6/3 mod, 1 red · E* 1 mod: none red |
| 169 | people.py:447-448 · `resolve_people` · d | no coverage gap ever reported | A 23/2 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 170 | people.py:447 · `resolve_people` · c | a coverage gap carries no `since` | A 23/2 mod, 1 red · E*: not needed (established) |
| 171 | people.py:453-454 · `resolve_people` · d | entities whose people were all excluded not reported | A 23/2 mod, 1 red · E*: not needed (established) |
| 172 | people.py:450 · `resolve_people` · c | the freshness threshold recorded as zero | A 23/2 mod, 1 red · E*: not needed (established) |
| 173 | people.py:457 · `resolve_people` · c | a depth truncation not carried into the audience | A 23/2 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 174 | people.py:458 · `resolve_people` · d | unfollowed not carried | A 23/2 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 175 | people.py:459 · `resolve_people` · d | unknown seeds not carried | A 23/2 mod, 1 red · E*: not needed (established) |
| 176 | people.py:462-463 · `resolve_people` · d | the unnamed-relation record not carried | A 24/3 mod, 1 red · E*: not needed (established) |
| 177 | people.py:465 · `resolve_people` · c | the card binding not carried | A 24/3 mod, 3 red · E* 1 mod core: RED full_loop_rehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE |
| 178 | people.py:466 · `resolve_people` · d | the graph release not carried | A 23/2 mod, 3 red · E* 1 mod core: RED full_loop_rehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE |
| 179 | people.py:468 · `resolve_people` · d | the rules applied not carried | A 23/2 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 180 | people.py:473 · `resolve_people` · c | the consumed thresholds replaced by a hardcoded set | A 23/2 mod, 1 red · E*: not needed (established) |
| 181 | people.py:512 · `union_declared_dependencies` · b | the session-tenant guard dropped from step 4 | A 18/2 mod, 1 red · E*: not run (only carved/non-G2 red) |
| 182 | people.py:513 · `union_declared_dependencies` · b | the active-card guard dropped from step 4 | A 18/2 mod, 1 red · E*: not run (only carved/non-G2 red) |
| 183 | people.py:515 · `union_declared_dependencies` · b | an empty expansion accepted by step 4 | A 1/1 mod, 1 red · E*: not run (only carved/non-G2 red) |
| 184 | people.py:525 · `union_declared_dependencies` · b | a release other than the one the expansion pinned accepted | A 1/1 mod, 1 red · E*: none executes it |
| 185 | people.py:534 · `union_declared_dependencies` · b | a missing declared_depends_on rule accepted | A 1/1 mod, 0 red · **uncaught** (two-layer refusal) |
| 186 | people.py:547 · `union_declared_dependencies` · e | a rule without the high_need flag reads as not-high-need | A 13/1 mod, 0 red · C 345/35 mod: all green · **EQUIVALENT** (the refusal at `:539` runs first) |
| 187 | people.py:539 · `union_declared_dependencies` · b | a rule without the flag is not refused | A 1/1 mod, 1 red · E*: none executes it |
| 188 | people.py:582 · `union_declared_dependencies` · c | every declaration holder flagged not high-need | A 11/1 mod, 1 red · E* 1 mod: RED full_loop_rehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE |
| 189 | people.py:582 · `union_declared_dependencies` · c | a declared reason not marked declared | A 11/1 mod, 1 red · E* 3 mod: none red |
| 190 | people.py:554 · `union_declared_dependencies` · c | revoked declarations still notify | A 14/2 mod, 3 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 191 | people.py:562 · `union_declared_dependencies` · c | target_kind dropped from the step-4 sort | A 13/1 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 192 | people.py:581 · `union_declared_dependencies` · c | the declaration's placed_at replaced by a constant | A 11/1 mod, 1 red · E* 3 mod: none red |
| 193 | people.py:584 · `union_declared_dependencies` · c | the doubt margin not carried into the declared union | A 11/1 mod, 1 red · E* 3 mod: none red |
| 194 | people.py:572 · `union_declared_dependencies` · c | the declared source word changed | A 11/1 mod, 1 red · E*: not needed (established) |
| 195 | people.py:599 · `union_declared_dependencies` · d | all-revoked entities never reported | A 2/1 mod, 1 red · E* 7 mod: none red |
| 196 | people.py:608 · `union_declared_dependencies` · d | a case-skewed declaration never reported | A 2/1 mod, 1 red · E* 7 mod: none red |
| 197 | people.py:617 · `union_declared_dependencies` · c | a deduped set left standing after step 4 adds to it | A 13/1 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 198 | people.py:618 · `union_declared_dependencies` · c | the union replaces step 3's recipients | A 13/1 mod, 2 red · E* 1 mod core: RED full_loop_rehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE |
| 199 | people.py:583 · `union_declared_dependencies` · c | the membership (dep) reference not carried | A 11/1 mod, 1 red · E* 1 mod: RED full_loop_rehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE |
| 200 | people.py:712 · `dedupe_recipients` · c | high_need ANDed across reasons (an ordinary row erases it) | A 52/5 mod, 2 red · E* 1 mod core: RED full_loop_rehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE |
| 201 | people.py:713 · `dedupe_recipients` · c | under_doubt ORed (a certain path does not clear it) | A 52/5 mod, 2 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 202 | people.py:714 · `dedupe_recipients` · c | stale ORed (one fresh source does not clear it) | A 52/5 mod, 2 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 203 | people.py:715 · `dedupe_recipients` · c | declared ANDed across reasons | A 52/5 mod, 2 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 204 | people.py:716-717 · `dedupe_recipients` · c | corroboration fabricated from the per-axis ANDs | A 52/5 mod, 2 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 205 | people.py:708 · `dedupe_recipients` · c | people in insertion order, not by member_ref | A 54/5 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 206 | people.py:709 · `dedupe_recipients` · c | only the first reason kept | A 52/5 mod, 10 red · E* 1 mod core: RED full_loop_rehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE |
| 207 | people.py:706 · `dedupe_recipients` · c | one person per reason (no merge) | A 52/5 mod, 47 red · E* 1 mod core: RED full_loop_rehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE |
| 208 | people.py:731 · `dedupe` · b | an audience naming no card/tenant is deduped | A 2/2 mod, 1 red · E*: none executes it |
| 209 | people.py:749-750 · `dedupe` · d | member-ref case skew never computed | A 44/5 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 210 | people.py:782 · `not_consumed` · c | a declared absence claims consumed=True | A 129/5 mod, 31 red · E* 2 mod core: RED full_loop_rehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE |
| 211 | people.py:795-796 · `<module>.NO_DOUBT_EXPANSION_CEILING` · c | the doubt ceiling's citation drops its ratified value | A 64/2 mod, 1 red · E*: none executes it |
| 212 | people.py:756-757 · `<module>.SEC_5_6_THRESHOLDS` · c | §5.6's list loses magnitude_seeds | A 38/2 mod, 2 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 213 | people.py:823 · `_assert_no_free_prose` · c | the nesting cap raised to 40 | A 32/2 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 214 | people.py:830 · `_assert_no_free_prose` · b | free-text strings accepted | A 5/2 mod, 5 red · E*: none executes it |
| 215 | people.py:838 · `_assert_no_free_prose` · b | list items not checked | A 7/2 mod, 1 red · E*: none executes it |
| 216 | people.py:842 · `_assert_no_free_prose` · b | nested dict KEYS not checked | A 32/2 mod, 1 red · E*: not needed (established) |
| 217 | people.py:845 · `_assert_no_free_prose` · b | a value of an unmodelled type accepted | A 1/1 mod, 1 red · E*: none executes it |
| 218 | people.py:878-879 · `_assert_lawful_threshold` · b | a half-declaration accepted as content | A 32/2 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 219 | people.py:892 · `_assert_lawful_threshold` · c | a declared absence claiming consumed=True accepted | A 32/2 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 220 | people.py:894 · `_assert_lawful_threshold` · c | an absence citing nothing (blank strings) accepted | A 33/3 mod, 1 red · E*: not needed (established) |
| 221 | people.py:912 · `_assert_lawful_threshold` · b | a bare boolean threshold accepted | A 1/1 mod, 1 red · E*: none executes it |
| 222 | people.py:941-942 · `_as_of_utc` · b | a naive as_of accepted | A 36/2 mod, 1 red · E*: not needed (established) |
| 223 | people.py:943 · `_as_of_utc` · e | a missing as_of digested as the empty string | A 2/1 mod, 2 red · E*: none executes it |
| 224 | people.py:947 · `_as_of_utc` · c | as_of rendered in its own zone, not UTC | A 34/2 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 225 | people.py:996 · `seal_assessment` · b | an un-deduped audience sealed | A 1/1 mod, 1 red · E*: none executes it |
| 226 | people.py:1001 · `seal_assessment` · b | an audience naming no tenant reaches the transaction | A 2/2 mod, 1 red · E*: not run (only carved/non-G2 red) |
| 227 | people.py:1003 · `seal_assessment` · b | a free-text criteria_version sealed | A 2/2 mod, 2 red · E*: none executes it |
| 228 | people.py:1008 · `seal_assessment` · b | an audience with no graph release reaches the INSERT | A 1/1 mod, 1 red · E*: not needed (established) |
| 229 | people.py:1037 · `seal_assessment` · c | the digest drops the declared flag | A 36/2 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 230 | people.py:1039 · `seal_assessment` · c | declared reasons excluded from the digest | A 36/2 mod, 2 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 231 | people.py:1036 · `seal_assessment` · c | the digest material not sorted (row order changes the digest) | A 36/2 mod, 1 red · E*: not needed (established) |
| 232 | people.py:1037 · `seal_assessment` · c | the digest drops member_ref (a one-identity swap digests the same) | A 36/2 mod, 2 red · E*: not needed (established) |
| 233 | people.py:1065 · `seal_assessment` · c | the sealed trace names the PERSON inline (§5.6 reference law broken) | A 34/2 mod, 1 red · E*: not run (only carved/non-G2 red) |
| 234 | people.py:1065 · `seal_assessment` · c | the sealed trace keeps only the first reason reference | A 34/2 mod, 1 red · E*: not run (only carved/non-G2 red) |
| 235 | people.py:1069 · `seal_assessment` · c | the sealed corroboration is a constant False | A 34/2 mod, 1 red · E*: not needed (established) |
| 236 | people.py:1070-1071 · `seal_assessment` · c | the sealed trace names no edge types | A 34/2 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 237 | people.py:1067 · `seal_assessment` · c | the sealed high_need is a constant False | A 34/2 mod, 1 red · E*: not run (only carved/non-G2 red) |
| 238 | people.py:1100 · `seal_assessment` · c | a caller dict entry shadows the typed fields (setdefault) | A 34/2 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 239 | people.py:1107 · `seal_assessment` · b | a threshold supplied by both a step and the caller: the caller wins silently | A 1/1 mod, 1 red · E*: none executes it |
| 240 | people.py:1129 · `seal_assessment` · c | the referee tests `is None` only (an empty threshold passes) | A 33/2 mod, 1 red · E*: not needed (established) |
| 241 | people.py:1130-1131 · `seal_assessment` · c | every integer exempted from the emptiness rule (by type, not name) | A 33/2 mod, 1 red · E*: not needed (established) |
| 242 | people.py:1151 · `seal_assessment` · b | the content law not applied to the merged thresholds | A 32/2 mod, 8 red · E*: not needed (established) |
| 243 | people.py:1150 · `seal_assessment` · b | top-level threshold keys not checked | A 32/2 mod, 1 red · E*: not needed (established) |
| 244 | people.py:1181 · `seal_assessment` · c | the key-count limb raised to 3200 | A 29/2 mod, 1 red · E*: not needed (established) |
| 245 | people.py:1181 · `seal_assessment` · c | the prose limb raised to 400000 | A 29/2 mod, 1 red · E*: not needed (established) |
| 246 | people.py:1181 · `seal_assessment` · c | the serialized-bytes limb raised to 16000000 | A 29/2 mod, 1 red · E*: not needed (established) |
| 247 | people.py:1167 · `seal_assessment` · c | the prose sum indexes `why` directly (KeyError, not ValueError) | A 29/2 mod, 0 red · C 399/37 mod: all green · **EQUIVALENT** (`_assert_lawful_threshold` refuses the half-declaration first) |
| 248 | people.py:1190 · `seal_assessment` · f | the snapshot and its seal no longer one transaction | A 30/3 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 249 | people.py:1192 · `seal_assessment` · b | the session-tenant guard dropped from the seal | A 30/3 mod, 1 red · E*: not run (only carved/non-G2 red) |
| 250 | people.py:1200 · `seal_assessment` · b | the active-card guard dropped from the seal | A 29/3 mod, 1 red · E*: not needed (established) |
| 251 | people.py:1221 · `seal_assessment` · c | recipient_count counts reasons (snapshot) | A 27/2 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 252 | people.py:1233 · `seal_assessment` · c | recipient_count counts reasons (event payload) | A 27/2 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 253 | people.py:1222 · `seal_assessment` · c | the harm_correction lineage always sealed False | A 27/2 mod, 0 red · C 53/1 mod: RED confession.test_ONE_SEALED_CORRECTION_IS_CONFESSED_ONCE |
| 254 | people.py:1244-1245 · `seal_assessment` · d | the unnamed-relation record dropped from the seal | A 27/2 mod, 2 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 255 | people.py:1236 · `seal_assessment` · d | the truncation marker dropped from the seal (sealed false) | A 27/2 mod, 1 red · E*: not needed (established) |
| 256 | people.py:1232 · `seal_assessment` · d | the event names no snapshot | A 27/2 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 257 | people.py:1220 · `seal_assessment` · c | the graph release sealed from nothing (a constant in its place) | A 28/3 mod, 0 red · C 53/1 mod: RED confession.test_the_confession_dispatches_ANCHORED_TO_ITS_OWN_signed_world |
| 258 | people.py:1098 · `seal_assessment` · c | the sealed ontology_release replaced by a constant (not the typed field) | A 34/2 mod, 2 red · E*: not needed (established) |
| 259 | model.py:442 · `actions.overlay_reengage.effect` · c | a second emergency hit leaves the overlay confirmed (no re-engagement) | A 18/2 mod, 4 red · E*: none executes it |
| 260 | model.py:300 · `actions.resolve_pending_proof.guard` · a | the resolved path opens at work_done (verification skipped) | A 21/2 mod, 5 red · E* 1 mod: none red |
| 261 | expand.py:429 · `expand` · c | the edge query drops its release filter (edges of every graph release) — corrected σ 140 | A 18/1 mod, 0 red · C 345/35 mod: all green · **uncaught** |
| 262 | people.py:392 · `resolve_people` · c | the tenant filter dropped from the membership read — corrected σ 161 | A 24/3 mod, 1 red · E*: not run (only carved/non-G2 red) |
| 263 | people.py:161 · `Audience.people` · c | an un-deduped audience reads as 'nobody' (people defaults to () not None) | A 81/5 mod, 2 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 264 | people.py:719 · `dedupe_recipients` · c | an empty recipient set dedupes to None, not the empty set | A 54/5 mod, 2 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 265 | people.py:334 · `parse_relation_law` · c | the parser silently drops the first ratified class | A 26/2 mod, 3 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 266 | expand.py:193 · `expansion_rules` · d | the rule's own keys dropped — only the mark survives (half a law) | A 38/2 mod, 21 red · E* 1 mod core: RED full_loop_rehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE |
| 267 | expand.py:406 · `expand` · b | the doubt-relations filter never applied (0052's defect: nothing read it) | A 5/1 mod, 2 red · E*: none executes it |
| 268 | people.py:582 · `union_declared_dependencies` · c | a member's own declaration marked stale | A 11/1 mod, 1 red · E* 2 mod core: none red · E* rest 1 mod: none red |
| 269 | model.py:257 · `actions.routing_success.guard` · a | routing_success also fires from received | A 96/4 mod, 3 red · E* 2 mod core: none red |
| 270 | people.py:395 · `resolve_people` · c | a membership that ended before the window is still reached (lower bound dropped) | A 23/2 mod, 2 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 271 | people.py:409 · `resolve_people` · c | the entity path not carried to the recipient | A 22/2 mod, 1 red · E* 3 mod core: none red · E* rest 6 mod: none red |
| 272 | people.py:451 · `resolve_people` · d | entities with no membership row never reported | A 23/2 mod, 3 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 273 | people.py:1133 · `seal_assessment` · b | the §5.6 threshold referee never refuses | A 4/1 mod, 3 red · E*: none executes it |
| 274 | people.py:1080 · `seal_assessment` · d | the seal keeps only depth_bound of what the steps recorded (doubt_expansion dropped) | A 34/2 mod, 7 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 275 | people.py:1080 · `seal_assessment` · c | the seal pins depth_bound to 3 whatever the traversal consumed | A 34/2 mod, 3 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 276 | expand.py:294 · `expand` · c | the release check reads the spine base table instead of the graph.* view | A 29/2 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 277 | expand.py:383 · `expand` · c | the engine special-cases an edge type by name | A 28/1 mod, 1 red · E* 3 mod core: none red · E* rest 7 mod: none red |
| 278 | people.py:749-750 · `dedupe` · d | dedupe rebuilds the audience and carries none of the fields it does not own | A 45/6 mod, 37 red · E* 1 mod core: RED full_loop_rehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE |
| 279 | people.py:708 · `dedupe_recipients` · c | only the first person survives the dedupe | A 54/5 mod, 8 red · E* 1 mod core: RED full_loop_rehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE |
| 280 | people.py:712 · `dedupe_recipients` · c | every person flagged high-need whatever the reasons say | A 52/5 mod, 1 red · E* 1 mod core: RED full_loop_rehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE |
