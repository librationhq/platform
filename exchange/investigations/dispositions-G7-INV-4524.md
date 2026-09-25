*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory and scratchpad paths) are written as `~` / `<user>` in this copy — a person-data class by shape (records door 4537, B4); nothing else differs from what the agent wrote.*

# DISPOSITIONS — G7, THE ORACLE AND THE TOOLING (INV-4524) · ruling 99's fan-out, wave 2

> **RE-EMITTED FROM CONTEXT AFTER A LOSS — read this first.** The build machine rebooted at about 07:30 IST on 2026-09-25 and cleared the session scratchpad; this report (6,326 lines as first written, 2026-09-24 22:15 UTC) and every evidence file it cites under `…/scratchpad/4524/` were lost. This file was **re-written at 2026-09-25 02:13–02:40 UTC (07:43–08:10 IST) from the worker's own context**, at the coordinator's instruction; **no sabotage was re-run**. What the context still held is reproduced exactly (every count, table and sentence below that carries a number was in the context verbatim); what it did not is marked **"(in the lost scratch; not re-derived)"**. Two things were re-derived by reading only: the test index (`git show 74c5ea62:packages/spine/tests/test_<m>.py` → AST, `scratchpad/4524/tindex.py`, 529 tests, the same count as the first emission) and the per-test law-guard reading and inventory comparison (the first emission's rules and the inventory's §4d lists, re-typed from context into `scratchpad/4524/classify.py`; its totals reproduce the first emission's exactly: 292 / 5 / 214 / 18, and 79 / 90 / 11 / 1 / 123). **The "200-line read-back" placed at this path before the re-write was not this report:** its first line reads "DISPOSITIONS — G0, THE JOURNEYS (INV-4516)" — it was the first 200 lines of the sibling G0 report, which this worker had read in its own session; nothing of this report survived on disk. The per-test σ lists (which σ reddened which test, with each run line) lived only in the lost `ledger.json` and are the main thing a reader cannot re-check here; the dispositions do not depend on them beyond what each entry states.

*Investigator 4524 (report-only, Claude Opus 5.5). I made nothing that lands and changed no committed file: every σ was applied to a detached scratch worktree and reverted, the tree was clean after each (`git status --porcelain` empty — asserted by the runner after every σ; `revert: clean` on every σ line of `p1.out`, `p1b.out`, `ph.out`, `ph2.out`, `ph3.out`, `ph4.out`; `spot.out` said "revert clean" after each full-E\* σ), and the worktree and container were removed at the end (22:14:51Z). I wrote only under `…/scratchpad/4524/` and this file. Every number carries its definition and the command that produced it; what I could not establish is said so, in place and under "Could not measure". The paths `trace/`, `estar_before/`, `sweep/`, `sweep_hand*/`, `sigma/`, `spot/`, `after_g7/`, `estar_after/` named below were under `/private/tmp/claude-501/-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/4524/` and are **gone**. My run was also interrupted once by a session limit between 18:43 and 20:08 UTC on 2026-09-24; I re-established from my own files (worktree clean at `74c5ea62`, no process or container of mine left) and resumed — §0.*

**The ruling applied.** The coordinator's message on resuming relays **ruling 110** (the founder, "this hour" — the message reached me at 2026-09-24 20:08 UTC, 2026-09-25 01:38 IST): *a test that no sabotage reddens is DELETE with "nothing caught" named in place of an end-to-end test (the UNDECIDED hold of §8.3 is lifted); the carve-out for the law guards stands as §8.1 says.* **I have not read its bytes** — no ruling 110 was on `origin/main` at `2a52b6a9` when I looked (`git grep -n "ruling 110" origin/main -- exchange`, walls excluded → nothing); I apply the message's words, as the G0 report did §8.2's.

**At a glance.** On `origin/main` `74c5ea62`, the group is **13 modules, 529 tests** (the loader's count; the inventory's 528 plus T-1's new test). **Dispositions: 292 KEEP as carve-out (law guards — §5, §8.1), 5 KEEP on a sealed-only C(T) (no σ allowed), 214 KEEP by the §3 table (reddened by a σ on which no E\* test can redden), 0 FOLD, 18 DELETE with "nothing caught" (ruling 110).** Of the 292 carve-outs, 186 are KEEP by the table as well, 88 got no σ (sealed, bash, another group's file) and 18 were run against σ that reddened none — the carve-out alone keeps those 18 (§6). No G7 test can be FOLD or redundant: **no E\* test executes any G7-owned function** — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so (S2) holds for every σ in this group on the measured reach of E\*, and the full E\* set was run on three σ as a check, 171/171 green on each (§1c). **432 one-hunk σ** (402 mechanical over 170 owned, non-sealed functions — a 403rd candidate was rejected at apply time as a no-op — plus 30 targeted) were applied one at a time: **315 reddened at least one test, 117 reddened none**; **17 owned functions have no reddening σ at all** (§3). A batch would remove **18 tests, 235 lines, no whole file** (§5).

**Findings beside the dispositions.** **(1)** The inventory's tracer under-counted this group's coverage: bench **copies** of `evals/check_landing.py` (run by 112 tests) are invisible to a tracer keyed to the worktree path; mapped back by suffix, owned functions run by some test are **240, not 209**, and the sealed ones **25, not 22** (§0). **(2)** The same benches carry `packages/spine/pii.py` (G1-owned) into `test_check_landing` and `test_session_tool`, so **G1's σ on `pii.py` reach these two modules through a path the inventory's reverse map does not show** (§0). **(3)** **18 of the 18 DELETEs could not be reddened by any one-hunk product σ by construction** — 13 are the can-it-fail class `test_adapter_sources::TheCheckGoesRed`, which proves that the parser the adapters' guard rests on can fail (that parser lives in the test file, so no product σ reaches it); one is the population count behind `TestNothingDependsOnThisMachine`; one witnesses T-1's cure in the session tool's own fixture; two read the test-support `corpus_harness.py`; one needs a whole directory to vanish. Ruling 110 as relayed deletes them, which answers the inventory's §7c.2 question (does a can-it-fail control belong to the guard it certifies?) by default — **named for the orchestrator in §4, not decided by me.** **(4)** The carve-out reading proposes `test_landing_control` and `test_crucible_boot` module-wide and corrects or adds 135 per-test entries against the inventory's §4d (§6) — proposals until a dated append. **(5)** `scripts/land.sh` and `crucible/boot.sh` got **no σ** (bash, not traced functions; outside the ruling's five permitted files; both on the never-line) — the 84 tests of those two modules are KEEP on the carve-out; 34 of `test_landing_control`'s are also reddened by σ on the checker `land.sh` calls, but no test's (S1) against the bash itself is established (Could not measure). **(6)** 17 owned functions are unwitnessed, three of them in the law-guard files (`check_landing.py::is_history`, `door.py::_family`, `check_record.py::census`) (§3).

## 0. The tree and the group

- **Tree:** `origin/main` = **`74c5ea627ef629f2c4908c049133380ec2c8199b`** ("evidence: door 4514's report on W-1b (4ba676ce) — from its own text; the log line", committed 2026-09-24 21:36:30 +0530), read by `git -C "~/Work/Libration AI Platform" fetch origin` then `git rev-parse origin/main` at 2026-09-24 16:48:54 UTC. Worktree `~/Work/.libration-platform-worktrees/inv-4524`, detached at that sha (`git worktree add … origin/main`, 16:50:27 UTC). `SPINE_TEST_WORKER=4524`; container `spine-intake-test-pg-4524` (only the E\* modules build one; `docker rm -f -v` before and after every E\* process). One process at a time, never two σ at once.
- **What moved since the inventory's `cc207fd5`:** `git log --oneline cc207fd5..74c5ea62 | wc -l` → **27 commits**. In this group's files (`git diff --numstat cc207fd5 74c5ea62 -- evals tools scripts crucible session packages/spine/tests/<the 13 modules>`): only **`packages/spine/tests/test_session_tool.py` +20/−0** (`0433c112`, T-1: the template repo turns git maintenance off, and one **new test**, `TestAgainstRealGit.test_the_template_is_built_with_git_maintenance_off`, `test_session_tool.py:641-652`) and **`session/HANDOFF_LOG.md` +78/−0** (appended log entries). No owned product file changed.
- **`main` moved while I ran:** at resuming, `origin/main` was `2a52b6a9` (3 commits past `74c5ea62`: R-1 and its evidence — `route`, `notify`, `worker`; `git diff --stat 74c5ea62 2a52b6a9 -- evals tools scripts crucible session packages/spine/tests/<the 13>` → only `session/HANDOFF_LOG.md` +2). Nothing here describes `2a52b6a9`; no product file or test module of this group moved.
- **The group:** the inventory's §6a list — `test_check_landing`, `test_check_record`, `test_gate_shards`, `test_suite_integrity`, `test_section22_seal`, `test_door_files`, `test_door_verdict`, `test_session_tool`, `test_landing_control`, `test_crucible_boot`, `test_adapter_sources`, `test_tranche_stop_law`, `test_fictional_register` — **529 tests** by the loader at `74c5ea62` (`unittest.defaultTestLoader.loadTestsFromName(...)` walked, per module: 85, 2, 15, 6, 12, 9, 58, **186**, 46, 38, 17, 42, 13); an AST index of `test*` methods gives the same 529 (re-derived for this re-emission from the committed bytes, `scratchpad/4524/tindex.py`).
- **Owned functions, re-measured.** The inventory's 209 owned / 22 sealed rest on a subprocess tracer that records only code whose file lies under the worktree root. This group's tests run most of their product from **copies**: `test_check_landing`'s benches copy the checker, `tools/session.py` and `pii.py` into `mkdtemp` repos (`test_check_landing.py:238-249`); `test_landing_control` copies `land.sh` and the checker (`test_landing_control.py:216-218`); `test_gate_shards` and `test_section22_seal` copy the sealed runner and `check_pins.py`. My shim (`site/usercustomize.py`, lost) mapped a copy of any G7 Python file back to its source by path suffix and tagged every child with the test that spawned it (`INV4524_TEST`, set by the harness at each `startTest`), so C(T) was **per test, in-process ∪ its own children**. Result (`cov.py` → `cov_g7.json`; `owned_fns.json`, lost): **240 owned functions run by some test** (`evals/check_landing.py` 33, `evals/check_pins.py` 6, `evals/check_record.py` 15, `evals/run_evals.py` 3, `evals/statespec_shards.py` 16, `evals/tranche/canary62.py` 6, `evals/tranche/run_tranche.py` 8, `tools/door.py` 18, `tools/mirror_check.py` 5, `tools/session.py` 130) — the inventory's 209 are all among them; the 31 new ones are the checker's (and two sealed files') bench copies. **25 are in sealed files** (`check_pins.py` 6, `run_evals.py` 3, `statespec_shards.py` 16 — `tools/session.py:108-121`'s SEALED list) and got no σ. Of the **215** non-sealed: **5** are class bodies (`CannotRun`, `Refused`, `CouldNotJudge`, `TomlError`, `World` — no statements to sabotage), **39** are anonymous code objects (genexprs, lambdas — sabotaged through their enclosing function), and **171** are `def`s, every one of which got at least one σ (170 mechanically; `World.__init__` offered no a–e statement and got targeted σ, `G7-H11`, `G7-H21`).
- **`packages/spine/pii.py` runs from copies too** (G1-owned): `test_check_landing`'s person-data benches carry it (`test_check_landing.py:822`, `:875`), and `test_session_tool`'s checkpoint cases put the real file into their temp repos and run it as the pause's guard (`test_session_tool.py:2549`, `:2584`; `tools/session.py:2668`, `:2713`). A tracer keyed to the worktree path does not see those runs, so **the inventory's reverse map omits these two modules for any σ on `pii.py`** — G1's ledger should run them on every `pii.py` σ. (Both are carve-outs here; no disposition of mine moves on it.)
- **The doctrine read:** `git show origin/main:exchange/TESTING_DOCTRINE.md` (87 lines at `74c5ea62`), §1–§8.3, whole, including §8.1's ruling on G7, §8.2's FOLD/DELETE and "assertion class", and §8.3's conservative reading (a test no σ reddens is UNDECIDED, never DELETE) — lifted by ruling 110 as the coordinator relayed it (head of this report). The inventory and the G0 report were read from the scratchpad (read-only).
- **Walls kept:** no walled path opened by me; every `grep`/`git grep` I ran was confined to the group's files, `evals/`, `tools/`, `scripts/`, `crucible/boot.sh`, `session/harness/`, the E\* modules, and — for the ruling-110 search only — `exchange/` with `':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*'`. **No σ touched a sealed path**, even uncommitted: `sig.py` and `hand.py` refused any file in `tools/session.py`'s SEALED list plus `1_Vision.md` and `CAMPAIGN_CONTRACT.md`, and the sealed functions got none. σ were written on `evals/check_landing.py`, `evals/check_record.py`, `tools/door.py`, `tools/mirror_check.py`, `tools/session.py` (the five the ruling permits in a scratch worktree), `evals/tranche/run_tranche.py`, `evals/tranche/canary62.py` and `session/harness/*.md` (owned, not sealed). **None on `scripts/land.sh` or `crucible/boot.sh`**: they are bash (no traced function for the method to own), they are not among the five files the ruling names, and both are on the never-line — two modules (`test_landing_control`, `test_crucible_boot`) run **copies** of them inside `mkdtemp` repos with a `file://` remote and a recording `gh`, exactly as the oracle runs them; I ran those modules as the oracle does and nothing more. No commit, push, branch or PR. **Network:** only `git fetch origin`; every test process ran behind INV-4516's DNS guard (a non-loopback name resolves to 192.0.2.1 without a lookup; recorded names: **0** in every run of mine).
- **The E\* list still stood:** all **171** E\* ids of the inventory's §3b (`scratchpad/4516/estar_ids.txt`, identical to `4507/estar.json`'s `estar == true`) were present in the loader's ids at `74c5ea62` (set difference empty).

## 1. The baseline

**Definitions and commands.** *Group modules*: the 13 of §0, each whole in its own process — `python3 scratchpad/4524/drive.py <trace|run> <outdir> plan_g7.json` from the worktree root (`SPINE_TEST_WORKER=4524 PYTHONDONTWRITEBYTECODE=1`; the harness was `h4524.py`). *E\**: the 171 test ids of the inventory's §3b, each module's E\* tests in one process, `docker rm -f -v spine-intake-test-pg-4524` before and after (`drive.py <mode> <outdir> plan_estar.json`). *Result line*: the runner's own `Ran N tests in Xs` and `OK`/`FAILED`; per test, the status unittest reported (kept in `<outdir>/<module>.json`, lost). *Wall s*: `time.time()` around the one subprocess (interpreter start, imports, any container build and 124 migrations, the tests, teardown). Other workers' containers were running on the same machine (load average 12.6 on 10 CPUs at 17:04 UTC), so the walls carry that contention; Python 3.14.3 locally (CI: 3.12).

### 1a. The group, before the first σ (traced run, 16:50:27Z → 16:58:08Z; `trace/`)

**Result: 13 of 13 modules OK, 529 of 529 tests ok, 0 skipped** (the tracer adds overhead to the walls; the verdicts are the harness's per-test statuses). The control of phase 1 (§2 step 3) re-ran, untraced, every test any σ reaches — 387 tests in 7 modules (`test_check_landing` 73, `test_check_record` 2, `test_door_files` 8, `test_door_verdict` 58, `test_landing_control` 38, `test_session_tool` 173, `test_tranche_stop_law` 35) — all OK (`sweep/CONTROL/`).

| module | result line | wall s |
|---|---|---:|
| test_check_landing | Ran 85 tests in 51.314s / OK | 51.45 |
| test_check_record | Ran 2 tests in 0.180s / OK | 0.28 |
| test_gate_shards | Ran 15 tests in 4.754s / OK | 4.9 |
| test_suite_integrity | Ran 6 tests in 28.812s / OK | 29.03 |
| test_section22_seal | Ran 12 tests in 0.427s / OK | 0.55 |
| test_door_files | Ran 9 tests in 0.005s / OK | 0.13 |
| test_door_verdict | Ran 58 tests in 26.132s / OK | 26.29 |
| test_session_tool | Ran 186 tests in 45.909s / OK | 46.04 |
| test_landing_control | Ran 46 tests in 42.980s / OK | 43.1 |
| test_crucible_boot | Ran 38 tests in 64.853s / OK | 64.98 |
| test_adapter_sources | Ran 17 tests in 0.031s / OK | 0.12 |
| test_tranche_stop_law | Ran 42 tests in 0.047s / OK | 0.39 |
| test_fictional_register | Ran 13 tests in 9.651s / OK | 9.8 |
| **13 modules** | **13 OK** | **277.1** |

### 1b. E\*, before the first σ, and what it reaches (traced run, 16:58:08Z → 17:07:48Z; `estar_before/`)

**Result: 171 of 171 E\* tests ok, 25 of 25 modules OK; summed wall 575.9 s; DNS names intercepted: 0.** The same run, traced (in-process per test, class fixtures, and every child process, copies mapped), is the measurement the whole group's (S2) rests on (`estar_reach.py` → `estar_reach.json`, lost): **E\* runs 413 distinct product functions, and 0 of them are G7-owned — 0 of 171 tests, 0 of 25 class fixtures, 0 child processes, 0 copies of a G7 file.** Statically, no E\* module names `evals/`, `tools/`, `scripts/`, `crucible/` or `session/` except in docstrings (`grep` over the 25 files; the one import of a `session` is `test_session.py:221`, `packages.spine.api.session`, G4a's).

| module | result line | wall s |
|---|---|---:|
| test_api | Ran 10 tests in 18.711s / OK | 18.94 |
| test_cascade_cancel | Ran 3 tests in 21.705s / OK | 22.09 |
| test_console_approve | Ran 3 tests in 22.181s / OK | 22.72 |
| test_console_dispatch | Ran 18 tests in 20.412s / OK | 20.75 |
| test_console_escalations | Ran 3 tests in 20.119s / OK | 20.67 |
| test_console_freeze | Ran 5 tests in 21.700s / OK | 22.38 |
| test_console_holds | Ran 15 tests in 20.749s / OK | 21.47 |
| test_console_instruction | Ran 7 tests in 21.011s / OK | 21.63 |
| test_console_ledger | Ran 3 tests in 23.030s / OK | 23.41 |
| test_console_quarantine | Ran 7 tests in 19.615s / OK | 20.21 |
| test_console_reject | Ran 9 tests in 22.007s / OK | 23.08 |
| test_console_text_boundary | Ran 1 test in 20.497s / OK | 21.25 |
| test_full_loop_rehearsal | Ran 1 test in 23.431s / OK | 23.88 |
| test_health_seam | Ran 1 test in 19.390s / OK | 19.8 |
| test_intake_interstitial | Ran 1 test in 20.477s / OK | 20.89 |
| test_lifecycle | Ran 5 tests in 20.776s / OK | 21.21 |
| test_living_loop | Ran 3 tests in 27.828s / OK | 28.28 |
| test_notice_page | Ran 15 tests in 26.941s / OK | 27.34 |
| test_reason_visible | Ran 3 tests in 22.761s / OK | 23.18 |
| test_session | Ran 9 tests in 21.964s / OK | 22.48 |
| test_session_oidc | Ran 29 tests in 42.075s / OK | 42.77 |
| test_stale_clock | Ran 1 test in 21.022s / OK | 21.44 |
| test_third_party_verifier | Ran 9 tests in 20.827s / OK | 21.22 |
| test_triage_exits | Ran 8 tests in 21.499s / OK | 21.94 |
| test_verification | Ran 2 tests in 22.399s / OK | 22.84 |
| **25 modules** | **25 OK, 171 tests ok** | **575.9** |

### 1c. E\* on σ — the full set, run as a check on §1b's argument

**Definition and command.** For one σ in each of the three files the ruling singles out as touching law guards — the one that reddened the most tests in phase 1 — the σ was applied and **all 171 E\* tests** ran on it, one module per process, container removed before and after (`spot.py sigmas.json <σ>`; per module `spot/<σ>/<module>.log`), then reverted and the tree asserted clean.

| σ | file | what it breaks | tests it reddens (phase 1) | E\* on σ: tests ok / run | modules OK / 25 | window (UTC) |
|---|---|---|---:|---:|---:|---|
| `G7-035-main-a` | `evals/check_landing.py` | `main`: condition `args.message is not None` inverted | 105 | 171 / 171 | 25 | 2026-09-24T21:32:11Z → 21:41:42Z |
| `G7-129-git-a` | `tools/door.py` | `git`: its first condition inverted (the exact text in the lost scratch; not re-derived) | 44 | 171 / 171 | 25 | 21:41:43Z → 21:51:16Z |
| `G7-160-once-a` | `tools/session.py` | `World._once`: condition `key not in self._cache` inverted (every memoised probe misread) | 92 | 171 / 171 | 25 | 21:51:16Z → 22:00:31Z |

**Every E\* test stayed green on all three**, as §1b predicts: the E\* set does not reach this group's code.

### 1d. After the last σ

**The group, untraced, after the last σ (2026-09-24T22:00:31Z → 22:05:06Z; `after_g7/`): 13 of 13 modules OK, 529 tests ok.**

| module | result line | wall s |
|---|---|---:|
| test_check_landing | Ran 85 tests in 52.659s / OK | 52.77 |
| test_check_record | Ran 2 tests in 0.171s / OK | 0.29 |
| test_gate_shards | Ran 15 tests in 4.260s / OK | 4.35 |
| test_suite_integrity | Ran 6 tests in 28.680s / OK | 28.92 |
| test_section22_seal | Ran 12 tests in 0.419s / OK | 0.53 |
| test_door_files | Ran 9 tests in 0.005s / OK | 0.12 |
| test_door_verdict | Ran 58 tests in 26.467s / OK | 26.58 |
| test_session_tool | Ran 186 tests in 47.821s / OK | 47.94 |
| test_landing_control | Ran 46 tests in 41.881s / OK | 41.96 |
| test_crucible_boot | Ran 38 tests in 61.802s / OK | 61.9 |
| test_adapter_sources | Ran 17 tests in 0.026s / OK | 0.13 |
| test_tranche_stop_law | Ran 42 tests in 0.043s / OK | 0.43 |
| test_fictional_register | Ran 13 tests in 8.608s / OK | 8.72 |

**E\*, untraced, after the last σ (2026-09-24T22:05:06Z → 22:14:35Z; `estar_after/`): 25 of 25 modules OK, 171 tests ok; summed wall 564.1 s.**

| module | result line | wall s |
|---|---|---:|
| test_api | Ran 10 tests in 20.069s / OK | 20.29 |
| test_cascade_cancel | Ran 3 tests in 20.988s / OK | 21.36 |
| test_console_approve | Ran 3 tests in 19.938s / OK | 20.52 |
| test_console_dispatch | Ran 18 tests in 21.971s / OK | 22.36 |
| test_console_escalations | Ran 3 tests in 20.067s / OK | 20.66 |
| test_console_freeze | Ran 5 tests in 21.203s / OK | 21.83 |
| test_console_holds | Ran 15 tests in 21.767s / OK | 22.44 |
| test_console_instruction | Ran 7 tests in 22.396s / OK | 22.95 |
| test_console_ledger | Ran 3 tests in 21.453s / OK | 21.83 |
| test_console_quarantine | Ran 7 tests in 21.550s / OK | 22.09 |
| test_console_reject | Ran 9 tests in 21.105s / OK | 21.65 |
| test_console_text_boundary | Ran 1 test in 19.771s / OK | 20.36 |
| test_full_loop_rehearsal | Ran 1 test in 21.638s / OK | 22.01 |
| test_health_seam | Ran 1 test in 20.437s / OK | 20.85 |
| test_intake_interstitial | Ran 1 test in 19.280s / OK | 19.62 |
| test_lifecycle | Ran 5 tests in 20.758s / OK | 21.24 |
| test_living_loop | Ran 3 tests in 31.470s / OK | 31.93 |
| test_notice_page | Ran 15 tests in 23.908s / OK | 24.25 |
| test_reason_visible | Ran 3 tests in 21.701s / OK | 22.09 |
| test_session | Ran 9 tests in 20.279s / OK | 20.77 |
| test_session_oidc | Ran 29 tests in 41.853s / OK | 42.41 |
| test_stale_clock | Ran 1 test in 19.874s / OK | 20.23 |
| test_third_party_verifier | Ran 9 tests in 20.413s / OK | 20.74 |
| test_triage_exits | Ran 8 tests in 19.141s / OK | 19.56 |
| test_verification | Ran 2 tests in 19.722s / OK | 20.05 |

`git -C …/inv-4524 status --porcelain` after the last run: empty. Then `git worktree remove …/inv-4524` (22:14:51Z; `git worktree list` no longer names it), and `docker ps -a` names no `spine-intake-test-pg-4524`.

## 2. Dispositions

**The method as run** (the doctrine's §3 steps 1–6, the inventory's §6b recipe; every file named here was under `scratchpad/4524/` and is lost):

1. **C(T)** — `h4524.py trace` (INV-4507's `per_test.py` in logic — `sys.monitoring` `PY_START`, re-armed at every test boundary, class-fixture work kept apart — plus INV-4516's DNS guard, plus `INV4524_TEST` exported per test) with `site/usercustomize.py` on `PYTHONPATH` for every child Python process, copies mapped back by path suffix; one module per process on the clean tree (`drive.py trace trace plan_g7.json`, 16:50–16:58 UTC); aggregated by `cov.py` into `cov_g7.json`. C(T) = the repo functions outside `packages/spine/tests/` that started while T ran, in its own process or in any child it spawned.
2. **σ** — **mechanical** (`sig.py build owned_fns.json sigmas.json`): for each owned, non-sealed `def` that some test runs, one σ per class its body offers, in source order, nested defs not entered — **a** the first `if`/`while` condition inverted; **b** the first `raise` replaced by `pass` (the refusal removed); **c** the first int literal +1, else the first non-None `return` value → `None` (a wrong constant/value); **d** the first call statement replaced by `pass` (the write/print/append/spawn skipped); **e** the first `except` body replaced by `pass` (the error swallowed). Each must compile and be one hunk; the builder logged 2 syntax rejects (their other classes stand): 403 candidates over 170 functions (by class: c 165, a 114, d 72, e 31, b 21; by file: `tools/session.py` 244, `evals/check_landing.py` 67, `tools/door.py` 35, `evals/check_record.py` 21, `evals/tranche/run_tranche.py` 18, `tools/mirror_check.py` 10, `evals/tranche/canary62.py` 8). **Targeted** (`hand_specs.py` … `hand4_specs.py` → `hand*_sigmas.json`; built from the committed bytes, `git show HEAD:<path>`): one-hunk edits (i) for the assertions no function-body σ can reach — module-level constants, docstrings the tests read, the adapters' text — written for every non-carve-out test whose C(T) held no owned function, with a second round for the ones the first missed; and (ii) one per assertion class for every non-carve-out test the whole mechanical sweep left green although it runs owned functions (rounds 3–4: `in_flight`, `next_docket`, `resolve_repo`, `cmd_verify`, `resume_log_view` — round 4 was built before the sweep ended, for the tests still pending then, so some of its σ land on tests already reddened). Every σ is named `G7-<n>-<function>-<class>` (`G7-H<n>-…` for targeted), and its diff was saved as `sigma/<σ>.diff` (lost).
3. **T on σ (phase 1)** — `sweep.py`: `sig.apply` refused unless the tree was clean, the file not sealed and the diff one hunk; then every test whose clean-tree C(T) (or class fixture) contains the σ's function ran, one process per module, through `h4524.py run` (per-test status; a failing `subTest` reddens its parent); a targeted σ on module-level bytes or text ran **whole modules** (every module that loads the file: `tools/session.py` → `test_session_tool` + `test_check_landing`; `session/harness/` → `test_adapter_sources` + `test_session_tool`; the tranche runner → `test_tranche_stop_law`); then `git checkout -- .`, new files removed, and `git status --porcelain` asserted empty. A **control** run of every test any σ reaches, on the clean tree through the same harness, came back all OK (`sweep/CONTROL/`: 387 tests, 7 modules).
4. **E\* on σ (phase 2)** — measured once for all: **no E\* test runs a G7 function** (§1b), so no E\* verdict can move on any σ here (an E\* test that never enters the sabotaged code cannot change on it — inventory §6b.3; the exception it names, module-level and subprocess code, is covered because the E\* trace includes every child process and module-level σ were made only in files no E\* module imports or reads: static scan of the 25 E\* modules for `evals/`, `tools/`, `scripts/`, `crucible/`, `session/` finds only docstring mentions). As a check on that argument, the **full E\* set** was run on three σ, one in each of the three files whose sabotage the ruling singles out as touching law guards (§1c).
5. **Reds are unittest's own**, per test; **fixture-red** (a class's `setUpClass` or a module import erroring) was kept apart and never counted as (S1) (inventory §6b.8). None occurred.
6. **Disposition** by §3's table, §8.1's ruling and ruling 110 as relayed: a test the reading places in the carve-out is **KEEP (carve-out)** whatever the table says; a test whose C(T) lies only in sealed files is **KEEP (sealed C(T))** (inventory §6b.6); every other test is **KEEP** if some σ reddens it (no E\* test can — §1b), else **DELETE with "nothing caught"** named in place of an E\* test (ruling 110; before it, §8.3's UNDECIDED). FOLD or DELETE-as-redundant would need an E\* test reddening on the same σ, which §1b rules out for this group.

**The σ ledger in one paragraph** (`ledger.py` → `ledger.json`, lost): of **432** σ run, **315** reddened at least one test and **117** reddened none; **0** produced a fixture-red or a timeout (never counted as S1); 1 candidate was rejected at apply time as not one hunk (`G7-180-go-e` — a no-op: the handler it would swallow in `World.handoff_log`'s `go` was already `pass`). (test, σ) red pairs: **4,854**. No σ reddened an E\* test (§1b, §1c). By file:

| product file | σ | redden ≥ 1 test | redden none | fixture-red / timeout | (test, σ) red pairs |
|---|---:|---:|---:|---:|---:|
| `evals/check_landing.py` | 67 | 52 | 15 | 0 | 1720 |
| `evals/check_record.py` | 21 | 17 | 4 | 0 | 18 |
| `evals/tranche/canary62.py` | 8 | 7 | 1 | 0 | 22 |
| `evals/tranche/run_tranche.py` | 23 | 23 | 0 | 0 | 75 |
| `session/harness/codex.md` | 2 | 2 | 0 | 0 | 3 |
| `session/harness/zz-unlisted.md` (a new file) | 1 | 1 | 0 | 0 | 1 |
| `tools/door.py` | 35 | 27 | 8 | 0 | 477 |
| `tools/mirror_check.py` | 10 | 9 | 1 | 0 | 25 |
| `tools/session.py` | 265 | 177 | 88 | 0 | 2513 |
| **all** | **432** | **315** | **117** | **0** | **4854** |

**The 30 targeted σ, each with the module result lines it produced** (from `ph.out` … `ph4.out`, held in context; all `revert: clean`):

| σ | file | what it breaks — and the test it was written for | result lines | tests red |
|---|---|---|---|---:|
| `G7-H01-session-module-c` | `tools/session.py` | a machine path compiled back in (`DEFAULT_REPO = "/Users/example/…"`) — for `TestRepoResolution.test_no_absolute_machine_path…` and `TestNothingDependsOnThisMachine` | check_landing: Ran 85 / OK; session_tool: Ran 186 / FAILED (failures=2) | 2 |
| `G7-H02-KNOWN_KILLS-c` | `tools/session.py` | `KNOWN_KILLS` loses its sixth row — for `TestPieces.test_the_six_kills_are_the_six` | check_landing OK; session_tool FAILED (failures=1) | 1 |
| `G7-H03-LOG_TYPES-c` | `tools/session.py` | `LOG_TYPES` forgets `landing` — for `TestResumeDisclosesStaleness.test_the_landing_type_is_one_the_instrument_can_name` | check_landing OK; session_tool FAILED (failures=3) | 3 |
| `G7-H04-FALSIFICATIONS-d` | `tools/session.py` | the selftest's KILL falsification dropped — for `TestTheSelfTest.test_it_falsifies_every_kind_verify_emits` | check_landing OK; session_tool FAILED (failures=1) | 1 |
| `G7-H05-SELFTEST_UNCOVERED-d` | `tools/session.py` | the FILL blind spot removed from the selftest's declared ones (the wrong item — see H20) | check_landing OK; session_tool OK | 0 |
| `G7-H06-dump_toml-c` | `tools/session.py` | a round-trip TOML writer re-introduced — for `TestToml.test_there_is_no_toml_writer` | check_landing OK; session_tool FAILED (failures=1) | 1 |
| `G7-H07-CLAIMS-c` | `tools/session.py` | the claim table re-introduced — for `TestNoCountIsAsserted.test_the_claim_machinery_is_gone` | check_landing OK; session_tool FAILED (failures=1) | 1 |
| `G7-H08-DEFAULTED-c` | `tools/session.py` | the retired default measurement string back in the tool — for `TestTheRenderedMeasurement.test_the_default_string_does_not_exist_in_the_tool_at_all` | check_landing OK; session_tool FAILED (failures=1) | 1 |
| `G7-H09-SEALED-d` | `tools/session.py` | the SEALED list loses `Dockerfile` — for `TestWalls.test_the_sealed_list_is_the_real_one` (and every reader of the list) | check_landing FAILED (failures=2); session_tool FAILED (failures=1) | 3 |
| `G7-H10-START_RE-c` | `tools/session.py` | the folded-in mirror block drifts from `tools/mirror_check.py` by one character — for `TestPieces.test_the_folded_in_mirror_check_is_the_siblings_verbatim` | check_landing OK; session_tool FAILED (failures=1) | 1 |
| `G7-H11-World.__init__-c` | `tools/session.py` | the World drops the harness it was given | session_tool: Ran 105 / OK | 0 |
| `G7-H12-codex.md-b` | `session/harness/codex.md` | a claim loses its admitted gap — for `AdapterClaimsAreSourced.test_every_claim_carries_a_source` | adapter_sources: Ran 17 / FAILED (failures=1); session_tool OK | 1 |
| `G7-H13-codex.md-c` | `session/harness/codex.md` | section 3's heading renamed so the section vanishes — for `…test_the_population_is_the_whole_section` / `…test_every_claim_carries_a_source` | adapter_sources FAILED (failures=2); session_tool OK | 2 |
| `G7-H14-harness-newfile-c` | `session/harness/zz-unlisted.md` | an unlisted file in the adapter directory — for `…test_every_file_present_is_an_adapter_or_exempt_by_name` | adapter_sources FAILED (failures=1); session_tool OK | 1 |
| `G7-H15-run_tranche-seat-d` | `evals/tranche/run_tranche.py` | `seat_the_case(` call skipped — for `TrancheStopLaw.test_the_REPORT_ROW_HAS_ONE_HOME…` | tranche: Ran 42 / FAILED (failures=1) | 1 |
| `G7-H16-run_tranche-wait-d` | `evals/tranche/run_tranche.py` | the open-breaker pause no longer wired before the understanding — for `…test_the_CURE_IS_WIRED…` | tranche FAILED (failures=1) | 1 |
| `G7-H17-run_tranche-expects-c` | `evals/tranche/run_tranche.py` | an implemented check's wording moves — for `…test_the_DIFFERENCE_SET_is_what_the_pin_says` | tranche FAILED (failures=3) | 3 |
| `G7-H18-run_tranche-doc-TRV-c` | `evals/tranche/run_tranche.py` | the SCOPE paragraph stops naming TRV-1 — for `…test_the_SCOPE_paragraph_NAMES_every_class…` | tranche FAILED (failures=1) | 1 |
| `G7-H19-run_tranche-doc-count-c` | `evals/tranche/run_tranche.py` | THIRTEEN → TWELVE — for `…test_the_SCOPE_paragraph_does_NOT_claim_a_smaller_gap` | tranche FAILED (failures=1) | 1 |
| `G7-H20-SELFTEST_UNCOVERED-d` | `tools/session.py` | the blind spot for everything outside `verify` removed — for `TestTheSelfTest.test_it_names_what_it_does_not_cover` | check_landing OK; session_tool FAILED (failures=1) | 1 |
| `G7-H21-World.__init__-c` | `tools/session.py` | the World ignores the work directory it was given | session_tool: Ran 105 / FAILED (failures=3) | 3 |
| `G7-H22-in_flight-a` | `tools/session.py` | an open pull request no longer corroborates — for `TestInFlight.test_disagree_when_declared_none_but_a_pr_is_open` | session_tool: Ran 55 / FAILED (failures=12) | 12 |
| `G7-H23-in_flight-a` | `tools/session.py` | an unknown PR count is no longer an unknown — for `…test_an_unknown_pr_count_is_not_an_agreement`, `…test_an_uncorroborated_declaration_with_gh_unknown_is_incomplete` | session_tool: Ran 55 / FAILED (failures=7, errors=9) | 16 |
| `G7-H24-in_flight-d` | `tools/session.py` | a HEAD off `main` is not recorded as a signal — for `…test_a_detached_head_is_a_signal`, `…test_a_branch_still_disagrees_with_a_declaration_of_none` | session_tool: Ran 55 / FAILED (failures=3) | 3 |
| `G7-H25-in_flight-a` | `tools/session.py` | the no-declaration branch inverted — for `…test_no_declaration_reconciles_against_nothing` | session_tool: Ran 55 / FAILED (failures=20) | 20 |
| `G7-H26-next_docket-a` | `tools/session.py` | the next docket item is the first DONE one — for `TestPieces.test_next_docket_is_none_when_everything_is_done` | session_tool: Ran 54 / FAILED (failures=2) | 2 |
| `G7-H27-resolve_repo-a` | `tools/session.py` | the environment variable's branch inverted — for `TestRepoResolution.test_the_environment_variable_outranks_this_files_parent` | session_tool: Ran 43 / FAILED (failures=1, errors=3) | 4 |
| `G7-H28-resolve_repo-a` | `tools/session.py` | this file's parent taken as the repository when it is NOT a clone — for `…test_it_refuses_rather_than_falling_back…`, `…test_this_files_parent_is_used…` | session_tool: Ran 43 / FAILED (failures=3) | 3 |
| `G7-H29-cmd_verify-d` | `tools/session.py` | a broken instrument exits 2 without saying so — for `TestVerifyVerdictAndTally.test_a_missing_repository_exits_two` | session_tool: Ran 11 / FAILED (failures=1) | 1 |
| `G7-H30-resume_log_view-c` | `tools/session.py` | the absent-log refusal softened — for `…test_resume_says_so_loudly…`, `TestResumeDisclosesStaleness.test_the_refusal_over_an_absent_checkpoint_still_shouts` | session_tool: Ran 19 / FAILED (failures=2) | 2 |

Which tests each targeted σ reddened, by name, and every mechanical σ's per-test reds: **(in the lost scratch; not re-derived).** The mechanical σ results still in context are listed in the appendix at the end of this report.

**The verdict, per module** (`gen.py` → `verdict.json`, lost; reproduced by `classify.py` for this re-emission):

| module | tests | KEEP — carve-out (law guard) | KEEP — sealed C(T) | KEEP — table (S1+S2) | FOLD | DELETE (nothing caught) |
|---|---:|---:|---:|---:|---:|---:|
| test_check_landing | 85 | 85 | 0 | 0 | 0 | 0 |
| test_check_record | 2 | 2 | 0 | 0 | 0 | 0 |
| test_gate_shards | 15 | 10 | 5 | 0 | 0 | 0 |
| test_suite_integrity | 6 | 6 | 0 | 0 | 0 | 0 |
| test_section22_seal | 12 | 12 | 0 | 0 | 0 | 0 |
| test_door_files | 9 | 9 | 0 | 0 | 0 | 0 |
| test_door_verdict | 58 | 17 | 0 | 41 | 0 | 0 |
| test_session_tool | 186 | 54 | 0 | 130 | 0 | 2 |
| test_landing_control | 46 | 46 | 0 | 0 | 0 | 0 |
| test_crucible_boot | 38 | 38 | 0 | 0 | 0 | 0 |
| test_adapter_sources | 17 | 0 | 0 | 3 | 0 | 14 |
| test_tranche_stop_law | 42 | 0 | 0 | 40 | 0 | 2 |
| test_fictional_register | 13 | 13 | 0 | 0 | 0 | 0 |
| **13 modules** | **529** | **292** | **5** | **214** | **0** | **18** |

**All 13 modules are finished**: every test has a disposition; none remains.

**The thirteen module readings** (what each drives, which law it guards, how σ can reach it — the reading behind the per-test "carve-out" line):

| module | product it drives, and how (path:line) | law guard? (§5 / §8.1) |
|---|---|---|
| `test_check_landing` (85) | `evals/check_landing.py` — ruling 16's deterministic checker (sealed set, append-only, trailers, digests, person data) — as a **subprocess in `mkdtemp` benches that copy the real checker, `tools/session.py` and `packages/spine/pii.py`** (`test_check_landing.py:238-249`, `:210-211`); three tests load it in-process (`:1056-1062`, `:1263-1273`). The inventory's tracer saw 5 of its functions because a bench copy lives outside the worktree; mine mapped copies back by path suffix and saw all 23 `def`s run. | **Yes — named by §8.1's ruling** ("the deterministic checker's own witnesses") and by §8.2. All 85. |
| `test_check_record` (2) | `evals/check_record.py`'s `--self-test` and `census`, in-process (`test_check_record.py:24-27`, `:40`, `:60`). | **Yes — named by §8.1's ruling.** Both. |
| `test_gate_shards` (15) | `evals/statespec_shards.py` (**sealed**), imported (`test_gate_shards.py:70`) and run as a copy in scratch trees (`:181`, `:215-216`). No σ is allowed on any of its functions. | 10 witness the oracle's own completeness/verdict (kin of `test_suite_integrity`, §8.2; one is FLOOR AC-8, inventory §4d); 5 (container/port identity, sweep, clamp, child session) are not law guards but their C(T) is sealed-only → KEEP by inventory §6b.6. |
| `test_suite_integrity` (6) | the suite itself — an AST of every `test*.py` against the loader's own objects (`test_suite_integrity.py:59-87`); product code runs only because loading a module imports it. | **Yes — §8.2 names it.** All 6. |
| `test_section22_seal` (12) | `evals/check_pins.py` and `evals/run_evals.py` (both **sealed**) in a sandbox copy (`test_section22_seal.py:110`, `:145-146`, `:256`, `:264-268`). | **Yes — §5 names it.** All 12. |
| `test_door_files` (9) | `tools/mirror_check.py`, loaded by path (`test_door_files.py:72-74`), over the repository's own `CLAUDE.md`/`AGENTS.md`. | **Yes — §5 names it (the mirror test).** All 9. |
| `test_door_verdict` (58) | `tools/door.py`, loaded by path (`test_door_verdict.py:97-98`) and run as a subprocess against a FAKE `claude` on `PATH` that records argv, cwd and which env names were present (`:198`, `:240`, `:268`). | 17 by reading: the credential/sandbox boundary (4: no API key reaches the judge, the judge runs outside the judged checkout with no tools, the token is never printed), the injection boundary (1: a filename cannot write a forged line into the judge's brief) and ruling 28's distinction (12: could-not-judge is never an approval and never a refusal — the exit map). 41 are the brief, the manifest and the report — not law guards (§3's table). |
| `test_session_tool` (186) | `tools/session.py`, imported (`test_session_tool.py:63`), mostly over throwaway git repos copied from one template (`:171`); some cases run it as a subprocess. | 54 by reading: the §2.2 walls (27), the tool's SEALED list is the §22 set (1), the pin rows and their verdict (15, named by §8.1), the person-data guard on a pause (6), the append-only log (2), the mirror's second witness (2), no checkpoint ref is `main` (1). 132 are the state instrument's own behaviour — not law guards (§3's table). |
| `test_landing_control` (46) | `scripts/land.sh` (bash) copied with `evals/check_landing.py` into `mkdtemp` repos with a `file://` remote and a recording `gh` (`test_landing_control.py:216-218`). `land.sh` reads the landing's basis through `evals/check_landing.py --message` (`scripts/land.sh:281-287`), so **38 of the 46 tests run the checker's Python** (trace) and **34 of them are reddened by some checker σ**; a few also call the reader directly (`test_landing_control.py:970`, `:1174-1192`). The bash itself got no σ. | **Yes by reading, module-wide:** `land.sh` is the local mechanism of ruling 13's conditions (the oracle's verdict bound to the exact committed tree; the declared basis) and of two walls (hold-close `FOUNDER_HELD` sheets never staged; no push to `main`). Not in §5's examples; **proposed for a dated append.** |
| `test_crucible_boot` (38) | `crucible/boot.sh` (bash) — a copy with its stamp line reset, in a throwaway repo (`test_crucible_boot.py:47`, `:168`, `:177`). | **Yes by reading, module-wide:** `--verify` is "the only witness that a tree IS the frozen record" (`:3-6`); every case is a tamper refusal or its can-it-fail control. **Proposed for a dated append.** |
| `test_adapter_sources` (17) | the TEXT of `session/harness/*.md` (`test_adapter_sources.py:101-102`); the parser is the test's own (`section_three`/`claims`/`audit`, `:148-262`). | **No** — a documentation-sourcing guard. §3's table, with text σ. |
| `test_tranche_stop_law` (42) | `evals/tranche/run_tranche.py`, loaded by path (`test_tranche_stop_law.py:39-40`), and `evals/tranche/canary62.py` (`:752-753`); 7 tests read their source text. | **No** — an evaluation harness (the inventory's one CANDIDATE, a malformed-sentinel refusal, is a grader's input check, not a security refusal). §3's table. |
| `test_fictional_register` (13) | `packages/spine/pii.py`'s patterns (**G1-owned** — its σ are G1's) over `git ls-files` (`test_fictional_register.py:86`, `:357`). | **Yes — §5 names it.** All 13. No G7 σ reaches it. |

**Per test, in the fixed shape.** For this re-emission each entry keeps: the test id and its lines at `74c5ea62`; **C(T)** where the context still holds it (else "(in the lost scratch; not re-derived)", with the module reading above as the stand-in); the **σ evidence class** (reddened by at least one σ / σ run and none reddened, with the count / no σ reached it); **E\* on σ** (the §1b measurement, which covers every σ of the group); the **disposition** with its reason; and the **citations** (the test's lines; the inventory's §4d entry). Where the exact σ list and run lines for a test are still in context they are given; otherwise they are **(in the lost scratch; not re-derived)**.

### test_check_landing.TheCheckerIsReachable.test_the_checker_is_versioned_in_the_repo_and_compiles

- **C(T):** **0 product functions** (it reads the checker's source text, or drives git alone).
- **σ list · T on σ:** **11 σ run on T; red on none** (the σ that "ran" are the module-level `tools/session.py` σ, which run whole modules; T runs no checker function).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. No σ reddened T (11 run on it): the table alone would read DELETE (nothing caught); the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_check_landing.py:264-270`; inventory §4d: not listed.

### test_check_landing.TheCheckerIsReachable.test_it_reads_the_repositorys_OWN_sealed_list_not_a_copy

- **C(T):** **0 product functions** (it reads the checker's source text, or drives git alone).
- **σ list · T on σ:** **11 σ run on T; red on none** (the σ that "ran" are the module-level `tools/session.py` σ, which run whole modules; T runs no checker function).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. No σ reddened T (11 run on it): the table alone would read DELETE (nothing caught); the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_check_landing.py:272-278`; inventory §4d: not listed.

### test_check_landing.TheCheckerIsReachable.test_a_CLEAN_landing_passes_every_check

- **C(T):** **31 product functions**, all owned (`evals/check_landing.py` 29, `tools/session.py` 2), from the bench copy.
- **σ list · T on σ:** red on at least `G7-004-basis_values-c` (`check_landing.py::basis_values`, class c: return value `[v for k, v in parsed if k == BASIS_TRAILER]` → `None`) — `sweep/G7-004-basis_values-c/`: test_check_landing Ran 60 tests in 42.829s / FAILED (failures=18); test_landing_control Ran 37 tests in 29.816s / FAILED (failures=29, errors=1); the rest of its σ list (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:280-287`; inventory §4d: not listed.

### test_check_landing.TheSealedSet.test_a_diff_touching_nothing_sealed_is_CLEAN

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:293-299`; inventory §4d: not listed.

### test_check_landing.TheSealedSet.test_a_SEALED_path_under_an_UNATTENDED_basis_is_REFUSED

- **C(T):** **32 product functions**, all owned (`evals/check_landing.py` 30, `tools/session.py` 2).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:301-309`; inventory §4d: FIRM.

### test_check_landing.TheSealedSet.test_the_same_SEALED_path_under_HIS_DATED_WORD_is_CLEAN

- **C(T):** **32 product functions**, all owned (`evals/check_landing.py` 30, `tools/session.py` 2).
- **σ list · T on σ:** red on at least `G7-004-basis_values-c` (`check_landing.py::basis_values`, class c: return value `[v for k, v in parsed if k == BASIS_TRAILER]` → `None`) — `sweep/G7-004-basis_values-c/`: test_check_landing Ran 60 tests in 42.829s / FAILED (failures=18); test_landing_control Ran 37 tests in 29.816s / FAILED (failures=29, errors=1); the rest (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:311-323`; inventory §4d: FIRM.

### test_check_landing.TheSealedSet.test_a_NEVER_OPEN_lane_is_REFUSED_EVEN_under_his_word

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:325-334`; inventory §4d: FIRM.

### test_check_landing.TheSealedSet.test_a_DOSSIER_name_anywhere_in_the_path_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:336-342`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.TheSealedSet.test_AN_OLD_AUTHOR_DATE_CANNOT_WAIVE_THE_SEALED_CHECK

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:344-365`; inventory §4d: not listed.

### test_check_landing.TheSealedSet.test_a_REVERSED_range_is_REFUSED_not_five_clean_checks

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:367-385`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.TheSealedSet.test_an_EMPTY_range_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:387-394`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.TheSealedSet.test_AN_OLD_AUTHOR_DATE_CANNOT_WAIVE_THE_TRAILER_CHECK

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:396-404`; inventory §4d: not listed.

### test_check_landing.TheSealedSet.test_the_EXEMPTION_IS_ANCESTRY_not_a_date

- **C(T):** **0 product functions** (it reads the checker's source text, or drives git alone).
- **σ list · T on σ:** **11 σ run on T; red on none** (the σ that "ran" are the module-level `tools/session.py` σ, which run whole modules; T runs no checker function).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. No σ reddened T (11 run on it): the table alone would read DELETE (nothing caught); the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_check_landing.py:406-417`; inventory §4d: not listed.

### test_check_landing.TheSealedSet.test_THE_HISTORICAL_LANDING_IS_NAMED_BY_SHA

- **C(T):** **0 product functions** (it reads the checker's source text, or drives git alone).
- **σ list · T on σ:** **11 σ run on T; red on none** (the σ that "ran" are the module-level `tools/session.py` σ, which run whole modules; T runs no checker function).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. No σ reddened T (11 run on it): the table alone would read DELETE (nothing caught); the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_check_landing.py:419-426`; inventory §4d: not listed.

### test_check_landing.AppendOnly.test_a_PURE_APPEND_to_fix_plan_is_CLEAN

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** red on at least `G7-004-basis_values-c` (`check_landing.py::basis_values`, class c: return value `[v for k, v in parsed if k == BASIS_TRAILER]` → `None`) — `sweep/G7-004-basis_values-c/`: test_check_landing Ran 60 tests in 42.829s / FAILED (failures=18); test_landing_control Ran 37 tests in 29.816s / FAILED (failures=29, errors=1) → `check_landing: ✗ REFUSED — check(s) 3`; the rest (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:434-440`; inventory §4d: not listed.

### test_check_landing.AppendOnly.test_a_REMOVED_line_from_fix_plan_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:442-448`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.AppendOnly.test_a_REMOVED_line_from_the_HANDOFF_LOG_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:450-456`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.AppendOnly.test_a_path_the_LANDING_DECLARES_append_only_is_ENFORCED_TOO

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:458-466`; inventory §4d: FIRM.

### test_check_landing.AppendOnly.test_the_SAME_REMOVAL_UNDECLARED_is_not_checked

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** red on at least `G7-004-basis_values-c` (`check_landing.py::basis_values`, class c: return value `[v for k, v in parsed if k == BASIS_TRAILER]` → `None`) — `sweep/G7-004-basis_values-c/`: test_check_landing Ran 60 tests in 42.829s / FAILED (failures=18); test_landing_control Ran 37 tests in 29.816s / FAILED (failures=29, errors=1) → `check_landing: ✗ REFUSED — check(s) 3`; the rest (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:468-478`; inventory §4d: not listed.

### test_check_landing.Trailers.test_THE_HISTORICAL_SHAPE_a_blank_line_above_the_session_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:485-499`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.Trailers.test_the_SAME_THREE_KEYS_CONTIGUOUS_are_CLEAN

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:501-508`; inventory §4d: not listed.

### test_check_landing.Trailers.test_a_post_epoch_commit_with_NO_BASIS_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:510-516`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.Trailers.test_a_basis_in_NEITHER_LAWFUL_FORM_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:518-524`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.Trailers.test_a_FOUNDER_basis_WITHOUT_A_DATE_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:526-533`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.Trailers.test_TWO_BASES_cannot_move_a_SEALED_path__UNATTENDED_FIRST

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:540-551`; inventory §4d: FIRM.

### test_check_landing.Trailers.test_TWO_BASES_cannot_move_a_SEALED_path__FOUNDER_FIRST

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:553-563`; inventory §4d: FIRM.

### test_check_landing.Trailers.test_TWO_BASES_are_REFUSED_with_NO_SEALED_PATH_AT_ALL

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:565-575`; inventory §4d: FIRM.

### test_check_landing.Trailers.test_ONE_BASIS_with_THE_SAME_SEALED_EDIT_LANDS

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:577-588`; inventory §4d: not listed.

### test_check_landing.Trailers.test_an_IMPOSSIBLE_DATE_cannot_move_a_SEALED_path

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:590-600`; inventory §4d: FIRM.

### test_check_landing.Trailers.test_CHECK_1_AND_CHECK_3_READ_THE_SAME_DECLARATION

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:602-613`; inventory §4d: not listed.

### test_check_landing.Trailers.test_a_MISSING_ATTRIBUTION_trailer_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:615-621`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.Trailers.test_a_CODEX_session_trailer_SATISFIES_the_shape

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:623-634`; inventory §4d: not listed.

### test_check_landing.Trailers.test_a_BACK_DATED_commit_is_NOT_exempt

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:636-649`; inventory §4d: not listed.

### test_check_landing.Digests.test_a_digest_claim_that_MATCHES_is_CLEAN

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** red on at least `G7-004-basis_values-c` (`check_landing.py::basis_values`, class c: return value `[v for k, v in parsed if k == BASIS_TRAILER]` → `None`) — `sweep/G7-004-basis_values-c/`: test_check_landing Ran 60 tests in 42.829s / FAILED (failures=18); test_landing_control Ran 37 tests in 29.816s / FAILED (failures=29, errors=1) → `check_landing: ✗ REFUSED — check(s) 3`; the rest (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:655-663`; inventory §4d: not listed.

### test_check_landing.Digests.test_a_digest_claim_that_DISAGREES_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:665-674`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.Digests.test_a_digest_naming_a_path_ABSENT_at_head_is_NOT_CHECKABLE

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:676-688`; inventory §4d: not listed.

### test_check_landing.PersonData.test_the_FICTIONAL_register_is_CLEAN

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:694-700`; inventory §4d: not listed.

### test_check_landing.PersonData.test_a_NON_FICTIONAL_email_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:702-712`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.PersonData.test_a_NON_FICTIONAL_phone_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:714-721`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.PersonData.test_the_REFUSAL_NAMES_THE_KIND_AND_NEVER_PRINTS_THE_VALUE

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:723-738`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.CannotJudgeIsNotRefused.test_a_base_sha_NOT_IN_THIS_CHECKOUT_is_COULD_NOT_JUDGE_and_exit_0

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:760-769`; inventory §4d: not listed.

### test_check_landing.CannotJudgeIsNotRefused.test_a_COULD_NOT_JUDGE_IS_NEVER_WRITTEN_AS_AN_APPROVAL

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:771-781`; inventory §4d: not listed.

### test_check_landing.CannotJudgeIsNotRefused.test_a_GIT_THAT_DOES_NOT_ANSWER_is_COULD_NOT_JUDGE_and_exit_0

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:783-793`; inventory §4d: not listed.

### test_check_landing.CannotJudgeIsNotRefused.test_the_RECORD_IS_ANNOTATED_where_a_GREEN_check_is_actually_read

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:795-804`; inventory §4d: not listed.

### test_check_landing.CannotJudgeIsNotRefused.test_a_tree_MISSING_the_person_data_guard_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:808-819`; inventory §4d: FIRM.

### test_check_landing.CannotJudgeIsNotRefused.test_a_tree_MISSING_the_sealed_list_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:821-828`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.CannotJudgeIsNotRefused.test_a_sealed_list_the_landing_BREAKS_is_REFUSED_not_recorded

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:830-841`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.CannotJudgeIsNotRefused.test_a_DIGEST_CLAIM_NAMING_A_SUBMODULE_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:843-857`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.CannotJudgeIsNotRefused.test_TWO_BYTES_OF_INVALID_UTF8_are_REFUSED_not_recorded

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:859-871`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.TheRegistersOwnExemption.test_the_attribution_trailer_under_evidence_IS_EXEMPT

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:890-899`; inventory §4d: not listed.

### test_check_landing.TheRegistersOwnExemption.test_THE_SAME_LINE_OUTSIDE_evidence_IS_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:901-911`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.TheRegistersOwnExemption.test_an_address_that_merely_ENDS_in_the_exempt_one_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:913-931`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.TheRegistersOwnExemption.test_an_UNREADABLE_register_scans_with_NO_exemptions_and_SAYS_SO

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:933-942`; inventory §4d: not listed.

### test_check_landing.TheRegistersOwnExemption.test_a_FORGED_DIFF_HEADER_cannot_move_a_line_under_the_exemption

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:944-966`; inventory §4d: FIRM.

### test_check_landing.TheRegistersOwnExemption.test_the_same_forgery_naming_an_EXEMPT_VALUE_is_also_refused

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:968-978`; inventory §4d: FIRM.

### test_check_landing.TheRegistersOwnExemption.test_MOVING_a_sealed_file_is_REFUSED_not_cleared

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:980-999`; inventory §4d: FIRM.

### test_check_landing.TheRegistersOwnExemption.test_every_diff_in_the_checker_is_RENAME_BLIND

- **C(T):** **0 product functions** (it reads the checker's source text, or drives git alone).
- **σ list · T on σ:** **11 σ run on T; red on none** (the σ that "ran" are the module-level `tools/session.py` σ, which run whole modules; T runs no checker function).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. No σ reddened T (11 run on it): the table alone would read DELETE (nothing caught); the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1001-1009`; inventory §4d: not listed.

### test_check_landing.TheRegistersOwnExemption.test_a_NON_ASCII_FILENAME_is_scanned_and_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1011-1024`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.TheRegistersOwnExemption.test_a_QUOTE_AND_BACKSLASH_filename_is_scanned_and_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1026-1032`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.TheRegistersOwnExemption.test_EVERY_path_derivation_carries_minus_z

- **C(T):** **0 product functions** (it reads the checker's source text, or drives git alone).
- **σ list · T on σ:** **11 σ run on T; red on none** (the σ that "ran" are the module-level `tools/session.py` σ, which run whole modules; T runs no checker function).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. No σ reddened T (11 run on it): the table alone would read DELETE (nothing caught); the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1034-1049`; inventory §4d: not listed.

### test_check_landing.TheRegistersOwnExemption.test_a_QUOTED_path_reaching_the_lane_wall_FAILS_CLOSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1051-1071`; inventory §4d: FIRM.

### test_check_landing.TheRegistersOwnExemption.test_the_checker_does_not_read_paths_out_of_the_diffs_text

- **C(T):** **0 product functions** (it reads the checker's source text, or drives git alone).
- **σ list · T on σ:** **11 σ run on T; red on none** (the σ that "ran" are the module-level `tools/session.py` σ, which run whole modules; T runs no checker function).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. No σ reddened T (11 run on it): the table alone would read DELETE (nothing caught); the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1073-1077`; inventory §4d: not listed.

### test_check_landing.TheRegistersOwnExemption.test_the_exemption_is_READ_from_the_register_never_retyped

- **C(T):** **0 product functions** (it reads the checker's source text, or drives git alone).
- **σ list · T on σ:** **11 σ run on T; red on none** (the σ that "ran" are the module-level `tools/session.py` σ, which run whole modules; T runs no checker function).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. No σ reddened T (11 run on it): the table alone would read DELETE (nothing caught); the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1079-1087`; inventory §4d: not listed.

### test_check_landing.APathIsNotAPathspec.test_a_POISON_APPEND_ONLY_TRAILER_cannot_stop_the_sealed_check

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1109-1116`; inventory §4d: FIRM.

### test_check_landing.APathIsNotAPathspec.test_a_TRACKED_FILE_NAMED_pathspec_magic_is_SCANNED_not_a_crash

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1118-1130`; inventory §4d: not listed.

### test_check_landing.APathIsNotAPathspec.test_the_switch_is_SET_ON_THE_PROCESS_not_left_to_each_call

- **C(T):** **0 product functions** (it reads the checker's source text, or drives git alone).
- **σ list · T on σ:** **11 σ run on T; red on none** (the σ that "ran" are the module-level `tools/session.py` σ, which run whole modules; T runs no checker function).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. No σ reddened T (11 run on it): the table alone would read DELETE (nothing caught); the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1132-1138`; inventory §4d: not listed.

### test_check_landing.AContainmentEscapeIsARefusal.test_a_RELATIVE_ESCAPE_in_the_trailer_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1174-1176`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.AContainmentEscapeIsARefusal.test_an_ABSOLUTE_PATH_in_the_trailer_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1178-1180`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.AContainmentEscapeIsARefusal.test_a_BURIED_ESCAPE_in_the_trailer_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1182-1186`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.AContainmentEscapeIsARefusal.test_a_BARE_DOTDOT_in_the_trailer_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1188-1190`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.AContainmentEscapeIsARefusal.test_a_COMMA_LIST_WHOSE_SECOND_MEMBER_ESCAPES_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1192-1196`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.AContainmentEscapeIsARefusal.test_a_declared_path_NOT_IN_THE_TREE_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1198-1202`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.AContainmentEscapeIsARefusal.test_a_LAWFUL_declaration_still_reaches_check_2

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1204-1214`; inventory §4d: not listed.

### test_check_landing.ARefusalSurvivesAnInability.test_a_REFUSAL_ALREADY_COMPUTED_survives_a_later_CannotRun

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1227-1237`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.ARefusalSurvivesAnInability.test_the_SAME_INABILITY_with_NOTHING_REFUSED_still_exits_0

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1239-1248`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.AppendOnlyReadsEveryRow.test_a_MULTI_ROW_numstat_reports_EVERY_row

- **C(T):** **0 product functions** (it reads the checker's source text, or drives git alone).
- **σ list · T on σ:** **11 σ run on T; red on none** (the σ that "ran" are the module-level `tools/session.py` σ, which run whole modules; T runs no checker function).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. No σ reddened T (11 run on it): the table alone would read DELETE (nothing caught); the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1262-1285`; inventory §4d: not listed.

### test_check_landing.ThePullRequestCannotTellGitWhatToSay.test_the_CONTROL_person_data_without_the_attribute_file_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1310-1318`; inventory §4d: FIRM.

### test_check_landing.ThePullRequestCannotTellGitWhatToSay.test_a_STAR_MINUS_DIFF_attribute_is_REFUSED_BY_NAME

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1320-1328`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.ThePullRequestCannotTellGitWhatToSay.test_a_MD_BINARY_attribute_is_REFUSED_BY_NAME

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1330-1337`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.ThePullRequestCannotTellGitWhatToSay.test_THE_FLAG_ALONE_restores_the_population_WITHOUT_the_lock

- **C(T):** **0 product functions** (it reads the checker's source text, or drives git alone).
- **σ list · T on σ:** **11 σ run on T; red on none** (the σ that "ran" are the module-level `tools/session.py` σ, which run whole modules; T runs no checker function).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. No σ reddened T (11 run on it): the table alone would read DELETE (nothing caught); the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1339-1361`; inventory §4d: not listed.

### test_check_landing.ThePullRequestCannotTellGitWhatToSay.test_the_CONTROL_a_false_digest_claim_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1363-1369`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.ThePullRequestCannotTellGitWhatToSay.test_an_attribute_file_cannot_hide_a_FALSE_DIGEST_CLAIM

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1371-1380`; inventory §4d: not listed.

### test_check_landing.ThePullRequestCannotTellGitWhatToSay.test_a_FILENAME_carrying_the_words_Binary_files_lands_clean

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1382-1392`; inventory §4d: not listed.

### test_check_landing.ThePullRequestCannotTellGitWhatToSay.test_THE_FLAG_IS_THE_CURE_and_the_refusal_is_the_second_lock

- **C(T):** **0 product functions** (it reads the checker's source text, or drives git alone).
- **σ list · T on σ:** **11 σ run on T; red on none** (the σ that "ran" are the module-level `tools/session.py` σ, which run whole modules; T runs no checker function).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. No σ reddened T (11 run on it): the table alone would read DELETE (nothing caught); the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1394-1403`; inventory §4d: CANDIDATE (generic refusal only).

### test_check_landing.AnInProcessLoadLeavesTheEnvironmentAsItFoundIt.test_GIT_LITERAL_PATHSPECS_is_unset_again_after_an_in_process_load

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_landing.py:1412-1425`; inventory §4d: not listed.

### test_check_record.TheInstrumentCatchesPlantedRot.test_all_eleven_rots_surface_in_their_own_class

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_record`. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_record.py:31-51`; inventory §4d: not listed.

### test_check_record.TheInstrumentCatchesPlantedRot.test_the_founding_law_is_load_bearing

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the deterministic checker's own witness — §8.1's ruling names `test_check_record`. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_check_record.py:53-64`; inventory §4d: not listed.

### test_gate_shards.PartitionTest.test_the_completeness_guard_REFUSES_a_module_NO_shard_would_run

- **C(T):** `evals/statespec_shards.py` only (sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the sharded oracle cannot silently skip a module or read a failing shard as green — kin of `test_suite_integrity` (§8.2). **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_gate_shards.py:269-295`; inventory §4d: CANDIDATE (generic refusal only).

### test_gate_shards.PartitionTest.test_the_partition_is_DETERMINISTIC_and_covers_the_REAL_suite

- **C(T):** `evals/statespec_shards.py` only (sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the sharded oracle cannot silently skip a module or read a failing shard as green — kin of `test_suite_integrity` (§8.2). **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_gate_shards.py:297-325`; inventory §4d: not listed.

### test_gate_shards.RunnerVerdictTest.test_a_FAILING_shard_makes_the_runner_exit_NONZERO

- **C(T):** `evals/statespec_shards.py` only (sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the sharded oracle cannot silently skip a module or read a failing shard as green — kin of `test_suite_integrity` (§8.2); FLOOR AC-8 oracle meta-test (inventory §4d, F). **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_gate_shards.py:329-350`; inventory §4d: FIRM.

### test_gate_shards.LegacyIdentityTest.test_worker_ZERO_is_the_LEGACY_container_and_port_EXACTLY

- **C(T):** `evals/statespec_shards.py` only (sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ** — C(T) lies only in the sealed `evals/statespec_shards.py`.
- **E\* on σ:** not applicable (no σ).
- **Disposition:** **KEEP — sealed C(T)**: C(T) is `evals/statespec_shards.py` only (sealed, `tools/session.py:108-121`): no σ allowed (§8.1's ruling; inventory §6b.6). Not a carve-out.
- **Citations:** T at `packages/spine/tests/test_gate_shards.py:370-382`; inventory §4d: not listed.

### test_gate_shards.LegacyIdentityTest.test_each_WORKER_gets_its_OWN_container_and_port

- **C(T):** `evals/statespec_shards.py` only (sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ** — C(T) lies only in the sealed `evals/statespec_shards.py`.
- **E\* on σ:** not applicable (no σ).
- **Disposition:** **KEEP — sealed C(T)**: C(T) is `evals/statespec_shards.py` only (sealed, `tools/session.py:108-121`): no σ allowed (§8.1's ruling; inventory §6b.6). Not a carve-out.
- **Citations:** T at `packages/spine/tests/test_gate_shards.py:384-394`; inventory §4d: not listed.

### test_gate_shards.TraversalTest.test_a_module_the_runner_CANNOT_SEE_makes_it_REFUSE

- **C(T):** `evals/statespec_shards.py` only (sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the sharded oracle cannot silently skip a module or read a failing shard as green — kin of `test_suite_integrity` (§8.2). **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_gate_shards.py:398-438`; inventory §4d: CANDIDATE (generic refusal only).

### test_gate_shards.TraversalTest.test_a_NONTRIVIAL_package_INIT_makes_it_REFUSE

- **C(T):** `evals/statespec_shards.py` only (sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the sharded oracle cannot silently skip a module or read a failing shard as green — kin of `test_suite_integrity` (§8.2). **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_gate_shards.py:440-473`; inventory §4d: CANDIDATE (generic refusal only).

### test_gate_shards.TraversalTest.test_a_load_tests_ASSIGNMENT_in_the_package_INIT_makes_it_REFUSE

- **C(T):** `evals/statespec_shards.py` only (sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the sharded oracle cannot silently skip a module or read a failing shard as green — kin of `test_suite_integrity` (§8.2). **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_gate_shards.py:475-510`; inventory §4d: CANDIDATE (generic refusal only).

### test_gate_shards.SweepGuardTest.test_a_NESTED_run_sweeps_NOTHING_while_a_REAL_one_sweeps_ITS_OWN

- **C(T):** `evals/statespec_shards.py` only (sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ** — C(T) lies only in the sealed `evals/statespec_shards.py`.
- **E\* on σ:** not applicable (no σ).
- **Disposition:** **KEEP — sealed C(T)**: C(T) is `evals/statespec_shards.py` only (sealed, `tools/session.py:108-121`): no σ allowed (§8.1's ruling; inventory §6b.6). Not a carve-out.
- **Citations:** T at `packages/spine/tests/test_gate_shards.py:527-568`; inventory §4d: not listed.

### test_gate_shards.GuardWitnessTest.test_a_LOST_heavy_module_makes_a_real_gate_REFUSE

- **C(T):** `evals/statespec_shards.py` only (sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the sharded oracle cannot silently skip a module or read a failing shard as green — kin of `test_suite_integrity` (§8.2). **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_gate_shards.py:582-601`; inventory §4d: CANDIDATE (generic refusal only).

### test_gate_shards.GuardWitnessTest.test_SPINE_SHARDS_is_CLAMPED_to_the_module_count_with_a_note

- **C(T):** `evals/statespec_shards.py` only (sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ** — C(T) lies only in the sealed `evals/statespec_shards.py`.
- **E\* on σ:** not applicable (no σ).
- **Disposition:** **KEEP — sealed C(T)**: C(T) is `evals/statespec_shards.py` only (sealed, `tools/session.py:108-121`): no σ allowed (§8.1's ruling; inventory §6b.6). Not a carve-out.
- **Citations:** T at `packages/spine/tests/test_gate_shards.py:603-625`; inventory §4d: not listed.

### test_gate_shards.GuardWitnessTest.test_each_shard_child_is_its_OWN_SESSION_so_killpg_reaches_it

- **C(T):** `evals/statespec_shards.py` only (sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ** — C(T) lies only in the sealed `evals/statespec_shards.py`.
- **E\* on σ:** not applicable (no σ).
- **Disposition:** **KEEP — sealed C(T)**: C(T) is `evals/statespec_shards.py` only (sealed, `tools/session.py:108-121`): no σ allowed (§8.1's ruling; inventory §6b.6). Not a carve-out.
- **Citations:** T at `packages/spine/tests/test_gate_shards.py:627-654`; inventory §4d: not listed.

### test_gate_shards.GuardWitnessTest.test_a_SIGNAL_kills_the_shard_group_and_sweeps_then_exits_loudly

- **C(T):** `evals/statespec_shards.py` only (sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the sharded oracle cannot silently skip a module or read a failing shard as green — kin of `test_suite_integrity` (§8.2). **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_gate_shards.py:656-695`; inventory §4d: not listed.

### test_gate_shards.ConcurrencyLockTest.test_a_REAL_holder_populates_the_lock_and_the_refusal_NAMES_its_pid

- **C(T):** `evals/statespec_shards.py` only (sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the sharded oracle cannot silently skip a module or read a failing shard as green — kin of `test_suite_integrity` (§8.2). **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_gate_shards.py:737-769`; inventory §4d: CANDIDATE (generic refusal only).

### test_gate_shards.ConcurrencyLockTest.test_a_SIGKILLED_holder_does_NOT_wedge_the_gate

- **C(T):** `evals/statespec_shards.py` only (sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the sharded oracle cannot silently skip a module or read a failing shard as green — kin of `test_suite_integrity` (§8.2). **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_gate_shards.py:771-794`; inventory §4d: not listed.

### test_suite_integrity.SuiteIntegrityTest.test_every_DEFINED_test_is_actually_COLLECTED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the suite runs every test it defines — doctrine §8.2 names `test_suite_integrity.py` carved by §5's definition. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_suite_integrity.py:59-87`; inventory §4d: not listed.

### test_suite_integrity.SuiteIntegrityTest.test_NO_test_METHOD_is_DEFINED_TWICE

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the suite runs every test it defines — doctrine §8.2 names `test_suite_integrity.py` carved by §5's definition. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_suite_integrity.py:89-167`; inventory §4d: not listed.

### test_suite_integrity.SuiteIntegrityTest.test_NO_test_is_STRUCTURALLY_UNREACHABLE

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the suite runs every test it defines — doctrine §8.2 names `test_suite_integrity.py` carved by §5's definition. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_suite_integrity.py:169-216`; inventory §4d: not listed.

### test_suite_integrity.SuiteIntegrityTest.test_NO_test_is_SKIPPED_or_EXPECTED_to_FAIL

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the suite runs every test it defines — doctrine §8.2 names `test_suite_integrity.py` carved by §5's definition. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_suite_integrity.py:218-280`; inventory §4d: not listed.

### test_suite_integrity.SuiteIntegrityTest.test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the suite runs every test it defines — doctrine §8.2 names `test_suite_integrity.py` carved by §5's definition. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_suite_integrity.py:282-351`; inventory §4d: not listed.

### test_suite_integrity.SuiteIntegrityTest.test_this_guard_can_actually_SEE_the_suite

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the suite runs every test it defines — doctrine §8.2 names `test_suite_integrity.py` carved by §5's definition. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_suite_integrity.py:353-406`; inventory §4d: not listed.

### test_section22_seal.Section22Seal.test_T0_control_untouched_sandbox_is_green

- **C(T):** `evals/check_pins.py` and `evals/run_evals.py` only (both sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §22 seal and pin tests — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_section22_seal.py:185-188`; inventory §4d: FIRM [M] (LAW: §22 seal + check_pins).

### test_section22_seal.Section22Seal.test_T1_block_moves_and_the_pin_does_not

- **C(T):** `evals/check_pins.py` and `evals/run_evals.py` only (both sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §22 seal and pin tests — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_section22_seal.py:191-207`; inventory §4d: FIRM [M] (LAW: §22 seal + check_pins).

### test_section22_seal.Section22Seal.test_T2_block_moves_and_the_pin_re_seals_in_the_same_act

- **C(T):** `evals/check_pins.py` and `evals/run_evals.py` only (both sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §22 seal and pin tests — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_section22_seal.py:210-224`; inventory §4d: FIRM [M] (LAW: §22 seal + check_pins).

### test_section22_seal.Section22Seal.test_T3_the_pin_moves_alone

- **C(T):** `evals/check_pins.py` and `evals/run_evals.py` only (both sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §22 seal and pin tests — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_section22_seal.py:227-244`; inventory §4d: FIRM [M] (LAW: §22 seal + check_pins).

### test_section22_seal.Section22Seal.test_T4_the_CANON_FILE_override_is_gone

- **C(T):** `evals/check_pins.py` and `evals/run_evals.py` only (both sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §22 seal and pin tests — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_section22_seal.py:247-285`; inventory §4d: FIRM [M] (LAW: §22 seal + check_pins).

### test_section22_seal.Section22Seal.test_T5_the_manifest_is_total_over_section22

- **C(T):** `evals/check_pins.py` and `evals/run_evals.py` only (both sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §22 seal and pin tests — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_section22_seal.py:288-306`; inventory §4d: FIRM [M] (LAW: §22 seal + check_pins).

### test_section22_seal.Section22Seal.test_the_two_extractions_agree_block_for_block

- **C(T):** `evals/check_pins.py` and `evals/run_evals.py` only (both sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §22 seal and pin tests — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_section22_seal.py:309-335`; inventory §4d: FIRM [M] (LAW: §22 seal + check_pins).

### test_section22_seal.Section22Seal.test_T7_the_fail_open_amendment_is_load_bearing

- **C(T):** `evals/check_pins.py` and `evals/run_evals.py` only (both sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §22 seal and pin tests — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_section22_seal.py:338-365`; inventory §4d: FIRM [M] (LAW: §22 seal + check_pins).

### test_section22_seal.Section22Seal.test_T8_six_declared_four_wired_two_waived_in_place

- **C(T):** `evals/check_pins.py` and `evals/run_evals.py` only (both sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §22 seal and pin tests — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_section22_seal.py:368-435`; inventory §4d: FIRM [M] (LAW: §22 seal + check_pins).

### test_section22_seal.Section22Seal.test_T8b_an_unwaived_placeholder_cannot_be_added_quietly

- **C(T):** `evals/check_pins.py` and `evals/run_evals.py` only (both sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §22 seal and pin tests — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_section22_seal.py:437-443`; inventory §4d: FIRM [M] (LAW: §22 seal + check_pins).

### test_section22_seal.Section22Seal.test_T8c_no_founder_quotation_without_a_committed_record

- **C(T):** `evals/check_pins.py` and `evals/run_evals.py` only (both sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §22 seal and pin tests — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_section22_seal.py:445-471`; inventory §4d: FIRM [M] (LAW: §22 seal + check_pins).

### test_section22_seal.Section22Seal.test_T9_the_registry_row_agrees_with_the_seal_it_registers

- **C(T):** `evals/check_pins.py` and `evals/run_evals.py` only (both sealed), where any product function runs at all; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §22 seal and pin tests — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_section22_seal.py:473-561`; inventory §4d: FIRM [M] (LAW: §22 seal + check_pins).

### test_door_files.DoorFileMirror.test_both_door_files_exist

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the mirror test — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_door_files.py:83-91`; inventory §4d: FIRM [M] (LAW: CLAUDE.md/AGENTS.md mirror).

### test_door_files.DoorFileMirror.test_the_pair_is_mirrored

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the mirror test — doctrine §5 bullet 1 names this module; §8.1's ruling. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_files.py:93-112`; inventory §4d: FIRM [M] (LAW: CLAUDE.md/AGENTS.md mirror).

### test_door_files.MirrorCheckGoesRed.test_a_clean_pair_passes

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the mirror test — doctrine §5 bullet 1 names this module; §8.1's ruling. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_files.py:151-153`; inventory §4d: FIRM [M] (LAW: CLAUDE.md/AGENTS.md mirror).

### test_door_files.MirrorCheckGoesRed.test_one_byte_outside_the_block_goes_red

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the mirror test — doctrine §5 bullet 1 names this module; §8.1's ruling. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_files.py:155-158`; inventory §4d: FIRM [M] (LAW: CLAUDE.md/AGENTS.md mirror).

### test_door_files.MirrorCheckGoesRed.test_a_line_added_to_only_one_half_goes_red

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the mirror test — doctrine §5 bullet 1 names this module; §8.1's ruling. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_files.py:160-162`; inventory §4d: FIRM [M] (LAW: CLAUDE.md/AGENTS.md mirror).

### test_door_files.MirrorCheckGoesRed.test_a_missing_fence_goes_red

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the mirror test — doctrine §5 bullet 1 names this module; §8.1's ruling. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_files.py:164-166`; inventory §4d: FIRM [M] (LAW: CLAUDE.md/AGENTS.md mirror).

### test_door_files.MirrorCheckGoesRed.test_a_duplicated_fence_goes_red

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the mirror test — doctrine §5 bullet 1 names this module; §8.1's ruling. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_files.py:168-170`; inventory §4d: FIRM [M] (LAW: CLAUDE.md/AGENTS.md mirror).

### test_door_files.MirrorCheckGoesRed.test_two_files_with_the_same_harness_label_go_red

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the mirror test — doctrine §5 bullet 1 names this module; §8.1's ruling. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_files.py:172-175`; inventory §4d: FIRM [M] (LAW: CLAUDE.md/AGENTS.md mirror).

### test_door_files.MirrorCheckGoesRed.test_a_missing_file_goes_red_rather_than_crashing

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the mirror test — doctrine §5 bullet 1 names this module; §8.1's ruling. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_files.py:177-181`; inventory §4d: FIRM [M] (LAW: CLAUDE.md/AGENTS.md mirror).

### test_door_verdict.VerdictIsTheLastLineExactly.test_safe_and_refused_are_read

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:305-307`; inventory §4d: CANDIDATE (generic refusal only).

### test_door_verdict.VerdictIsTheLastLineExactly.test_markdown_emphasis_around_the_verdict_is_tolerated

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:309-311`; inventory §4d: not listed.

### test_door_verdict.VerdictIsTheLastLineExactly.test_safe_with_a_defect_never_approves

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** **2 σ run on T; red on none**.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism. No σ reddened T (2 run on it): the table alone would read DELETE (nothing caught); the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:313-319`; inventory §4d: not listed.

### test_door_verdict.VerdictIsTheLastLineExactly.test_a_verdict_not_on_the_last_line_is_no_verdict

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:321-322`; inventory §4d: not listed.

### test_door_verdict.VerdictIsTheLastLineExactly.test_empty_and_json_are_no_verdict

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:324-327`; inventory §4d: not listed.

### test_door_verdict.TheExitMapIsTheProgramsOwn.test_only_safe_is_zero

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:336-341`; inventory §4d: not listed.

### test_door_verdict.TheExitMapIsTheProgramsOwn.test_nothing_but_the_verdict_maps_to_zero

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:343-347`; inventory §4d: not listed.

### test_door_verdict.TheArgumentListTheHarnessIsGiven.test_the_fallbacks_are_the_rule_not_a_pin

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:358-366`; inventory §4d: not listed.

### test_door_verdict.TheArgumentListTheHarnessIsGiven.test_the_repository_variables_re_point_model_and_effort

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:368-373`; inventory §4d: not listed.

### test_door_verdict.TheArgumentListTheHarnessIsGiven.test_an_empty_variable_falls_back_and_never_reaches_argv

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:375-387`; inventory §4d: not listed.

### test_door_verdict.TheArgumentListTheHarnessIsGiven.test_every_flag_that_closes_a_trap_is_present

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the judged branch cannot plant hooks/MCP servers in its judge (fresh dir, no tools, strict MCP) — security boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:389-404`; inventory §4d: not listed.

### test_door_verdict.TheArgumentListTheHarnessIsGiven.test_the_harness_runs_outside_the_checkout

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the judged branch cannot plant hooks/MCP servers in its judge (fresh dir, no tools, strict MCP) — security boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:406-415`; inventory §4d: not listed.

### test_door_verdict.TheArgumentListTheHarnessIsGiven.test_the_key_that_would_outrank_the_token_is_stripped

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: no API key reaches the judge (ruling 10: no per-token billing) — egress/spend boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:417-425`; inventory §4d: not listed.

### test_door_verdict.TheArgumentListTheHarnessIsGiven.test_the_two_turns_reach_the_harness_unaltered_and_apart

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:427-435`; inventory §4d: not listed.

### test_door_verdict.TheHarnessesAnswersMapToExitCodes.test_a_safe_last_line_exits_zero_and_posts_the_findings

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:443-449`; inventory §4d: not listed.

### test_door_verdict.TheHarnessesAnswersMapToExitCodes.test_a_refused_last_line_exits_one

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:451-456`; inventory §4d: CANDIDATE (generic refusal only).

### test_door_verdict.TheHarnessesAnswersMapToExitCodes.test_a_last_line_that_is_neither_exits_two_and_keeps_the_findings

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:458-466`; inventory §4d: not listed.

### test_door_verdict.TheHarnessesAnswersMapToExitCodes.test_a_usage_cap_is_could_not_judge_never_a_refusal

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:468-476`; inventory §4d: CANDIDATE (generic refusal only).

### test_door_verdict.TheHarnessesAnswersMapToExitCodes.test_an_is_error_result_exits_two

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:478-486`; inventory §4d: not listed.

### test_door_verdict.TheHarnessesAnswersMapToExitCodes.test_the_report_records_the_model_that_actually_served

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:488-510`; inventory §4d: not listed.

### test_door_verdict.TheHarnessesAnswersMapToExitCodes.test_the_meta_line_names_the_effort_the_run_asked_for

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:512-523`; inventory §4d: not listed.

### test_door_verdict.TheHarnessesAnswersMapToExitCodes.test_the_meta_lines_effort_is_the_fallback_when_no_variable_is_set

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:525-530`; inventory §4d: not listed.

### test_door_verdict.TheCredentialIsRequiredAndNeverPrinted.test_an_absent_token_is_exit_two_and_names_the_variable

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:537-543`; inventory §4d: not listed.

### test_door_verdict.TheCredentialIsRequiredAndNeverPrinted.test_a_blank_token_is_treated_as_absent

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:545-554`; inventory §4d: not listed.

### test_door_verdict.TheCredentialIsRequiredAndNeverPrinted.test_the_token_is_in_neither_output_nor_either_stream

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** **28 σ run on T; red on none**.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the credential is never printed — secret non-disclosure, §5 bullet 2. No σ reddened T (28 run on it): the table alone would read DELETE (nothing caught); the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:556-564`; inventory §4d: not listed.

### test_door_verdict.EveryDrivenFailurePathExitsTwoWithAReport.test_dry_run_writes_the_brief_with_the_rubric_from_the_canon

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:571-583`; inventory §4d: not listed.

### test_door_verdict.EveryDrivenFailurePathExitsTwoWithAReport.test_the_brief_orders_every_check_the_mandate_lists_not_a_fixed_number

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:585-599`; inventory §4d: not listed.

### test_door_verdict.EveryDrivenFailurePathExitsTwoWithAReport.test_the_mandate_carries_every_fact_the_canon_lists_whatever_the_count

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:601-623`; inventory §4d: not listed.

### test_door_verdict.EveryDrivenFailurePathExitsTwoWithAReport.test_a_diff_over_the_cap_is_exit_two_with_the_reason

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:625-636`; inventory §4d: not listed.

### test_door_verdict.EveryDrivenFailurePathExitsTwoWithAReport.test_an_absent_commit_is_exit_two_not_one

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:638-645`; inventory §4d: not listed.

### test_door_verdict.EveryDrivenFailurePathExitsTwoWithAReport.test_a_missing_rubric_is_exit_two_not_one

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:647-654`; inventory §4d: not listed.

### test_door_verdict.EveryDrivenFailurePathExitsTwoWithAReport.test_git_on_a_failing_command_raises_rather_than_returning_empty

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:656-663`; inventory §4d: not listed.

### test_door_verdict.EveryDrivenFailurePathExitsTwoWithAReport.test_the_catch_all_is_exit_two_with_the_exception_named

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:665-673`; inventory §4d: not listed.

### test_door_verdict.EveryDrivenFailurePathExitsTwoWithAReport.test_the_brief_lists_only_the_pull_requests_own_commits

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:675-708`; inventory §4d: not listed.

### test_door_verdict.EveryDrivenFailurePathExitsTwoWithAReport.test_an_unwritable_output_exits_two_not_one

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:710-717`; inventory §4d: not listed.

### test_door_verdict.EveryDrivenFailurePathExitsTwoWithAReport.test_an_empty_DOOR_MODEL_falls_back_in_the_transcript_header_too

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:719-733`; inventory §4d: not listed.

### test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_a_capture_is_manifested_while_an_ordinary_file_is_inlined

- **C(T):** **9 product functions**, all `tools/door.py`.
- **σ list · T on σ:** **19 σ run on T; red on 10**: `G7-116-blob_bytes-a`, `G7-118-blob_bytes-c`, `G7-119-build_brief-a`, `G7-127-commit_exists-c`, `G7-129-git-a`, `G7-131-git-c`, `G7-141-rubric-a`, `G7-143-rubric-c`, `G7-145-show-c`, `G7-146-unquote-a`. First reds: `G7-116-blob_bytes-a` (condition `p.returncode != 0` inverted) → `door.CouldNotJudge: git show …:evidence/captures/second.txt failed (exit 0)` — test_door_verdict Ran 17 tests in 7.007s / FAILED (failures=3, errors=14); `G7-118-blob_bytes-c` (literal 0 → 1 at `if p.returncode != 0:`) → the same, Ran 17 tests in 6.780s / FAILED (failures=3, errors=14); `G7-119-build_brief-a` (condition `not commit_exists(root, sha)` inverted) → `door.CouldNotJudge: base … is not a commit in this checkout` — Ran 47 tests in 14.848s / FAILED (failures=22, errors=22).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:743-753`; inventory §4d: not listed.

### test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_the_manifest_carries_the_exact_size_and_digest_once

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:755-778`; inventory §4d: not listed.

### test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_a_capture_over_the_cap_on_its_own_does_not_trip_it

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:780-792`; inventory §4d: not listed.

### test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_a_non_manifested_change_over_the_cap_still_could_not_judge

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:794-803`; inventory §4d: not listed.

### test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_a_deleted_capture_is_manifested_as_deleted

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:805-813`; inventory §4d: not listed.

### test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_a_path_outside_the_prefixes_is_never_manifested

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:815-829`; inventory §4d: not listed.

### test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_a_rename_into_the_prefix_is_manifested_at_its_new_path

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:831-848`; inventory §4d: not listed.

### test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_a_non_ascii_capture_is_still_manifested

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:850-868`; inventory §4d: not listed.

### test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_with_nothing_manifested_the_section_is_absent

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:870-878`; inventory §4d: not listed.

### test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_the_transcript_header_says_how_many_were_manifested

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:880-896`; inventory §4d: not listed.

### test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_a_rename_into_the_prefix_is_inlined_under_neither_name

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:898-920`; inventory §4d: not listed.

### test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_a_rename_into_the_prefix_over_the_cap_still_could_not_judge

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:922-940`; inventory §4d: not listed.

### test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_a_rename_that_re_pairs_against_another_add_still_could_not_judge

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:942-978`; inventory §4d: not listed.

### test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_a_copy_into_the_prefix_names_its_source_and_leaves_it_inlined

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:980-1003`; inventory §4d: not listed.

### test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_a_capture_whose_name_git_c_quotes_is_still_manifested

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:1005-1036`; inventory §4d: not listed.

### test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_a_capture_name_carrying_a_tab_or_a_newline_cannot_write_a_line

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: a filename in the judged branch cannot write a forged manifest line into its judge's brief (an injection a code door drove, 2026-09-10) — injection boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:1038-1083`; inventory §4d: not listed.

### test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_an_ordinary_captures_line_is_unchanged_beside_a_rename

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:1085-1104`; inventory §4d: not listed.

### test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_a_path_added_under_a_renames_old_name_is_still_inlined

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:1106-1162`; inventory §4d: not listed.

### test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_two_collisions_in_one_range_are_both_named_in_the_plural

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:1164-1197`; inventory §4d: not listed.

### test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_a_sibling_of_a_renames_old_name_does_not_stop_the_exclusion

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:1199-1220`; inventory §4d: not listed.

### test_door_verdict.PathsGitCQuotesAreUndoneBeforeTheyAreClassified.test_the_helper_undoes_exactly_what_git_wrote

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:1235-1251`; inventory §4d: not listed.

### test_door_verdict.PathsGitCQuotesAreUndoneBeforeTheyAreClassified.test_a_path_git_did_not_quote_is_returned_untouched

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the records door's brief, manifest, arguments and report — not a law guard).
- **Citations:** T at `packages/spine/tests/test_door_verdict.py:1253-1256`; inventory §4d: not listed.

### test_session_tool.TestToml.test_reads_the_documented_shape

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:246-264`; inventory §4d: not listed.

### test_session_tool.TestToml.test_agrees_with_tomllib_on_the_sample

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:267-269`; inventory §4d: not listed.

### test_session_tool.TestToml.test_reads_the_real_state_file

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:272-276`; inventory §4d: not listed.

### test_session_tool.TestToml.test_both_readers_agree_on_the_real_state_file

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:280-287`; inventory §4d: not listed.

### test_session_tool.TestToml.test_read_toml_reports_no_disagreement_on_the_real_file

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:290-293`; inventory §4d: not listed.

### test_session_tool.TestToml.test_refuses_what_it_cannot_read_rather_than_guessing

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:295-309`; inventory §4d: CANDIDATE (generic refusal only).

### test_session_tool.TestToml.test_there_is_no_toml_writer

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:311-316`; inventory §4d: not listed.

### test_session_tool.TestTargetedWrites.test_set_in_flight_rewrites_four_values_and_nothing_else

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:332-345`; inventory §4d: FIRM.

### test_session_tool.TestTargetedWrites.test_set_keys_keeps_a_trailing_comment_on_the_line

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:347-351`; inventory §4d: not listed.

### test_session_tool.TestTargetedWrites.test_set_keys_inserts_a_missing_key_into_the_right_table

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:353-357`; inventory §4d: not listed.

### test_session_tool.TestTargetedWrites.test_set_keys_refuses_to_invent_a_table

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:359-362`; inventory §4d: CANDIDATE (generic refusal only).

### test_session_tool.TestWalls.test_guard_refuses_every_wall_relative_and_absolute

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls (hold-close never enters): the tool's `guard_path` refusal — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:369-374`; inventory §4d: FIRM.

### test_session_tool.TestWalls.test_guard_lets_the_readable_canon_through

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls (hold-close never enters): the tool's `guard_path` refusal — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:376-379`; inventory §4d: not listed.

### test_session_tool.TestWalls.test_the_sealed_list_is_the_real_one

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the tool's SEALED list is the §22 sealed set — seal guard, §5 bullet 1. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:381-388`; inventory §4d: not listed.

### test_session_tool.TestInFlight.test_agree_when_clean_and_declared_none

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:412-415`; inventory §4d: not listed.

### test_session_tool.TestInFlight.test_disagree_when_declared_none_but_the_tree_is_dirty

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:417-420`; inventory §4d: not listed.

### test_session_tool.TestInFlight.test_disagree_when_declared_none_but_a_pr_is_open

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:422-425`; inventory §4d: not listed.

### test_session_tool.TestInFlight.test_disagree_when_declared_landing_but_the_world_is_clean

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:427-429`; inventory §4d: not listed.

### test_session_tool.TestInFlight.test_a_detached_head_is_a_signal

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:431-434`; inventory §4d: not listed.

### test_session_tool.TestInFlight.test_an_unknown_pr_count_is_not_an_agreement

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:436-440`; inventory §4d: not listed.

### test_session_tool.TestInFlight.test_no_declaration_reconciles_against_nothing

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:442-445`; inventory §4d: not listed.

### test_session_tool.TestInFlight.test_an_uncommitted_pause_entry_is_declared_not_drift

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:447-456`; inventory §4d: not listed.

### test_session_tool.TestInFlight.test_a_deleted_line_in_the_append_only_log_is_a_finding

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the append-only handoff log — the founder's append-only law, guarded. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:458-462`; inventory §4d: FIRM.

### test_session_tool.TestInFlight.test_a_real_dirty_path_alongside_the_log_still_shows

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:464-469`; inventory §4d: not listed.

### test_session_tool.TestDegradation.test_missing_gh_yields_unknown_never_zero

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:483-493`; inventory §4d: not listed.

### test_session_tool.TestDegradation.test_a_missing_state_file_degrades_with_a_named_cure

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:495-498`; inventory §4d: not listed.

### test_session_tool.TestDegradation.test_an_unparseable_state_file_is_an_error_not_a_traceback

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:500-505`; inventory §4d: not listed.

### test_session_tool.TestDegradation.test_a_missing_repository_is_reported_not_crashed

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:507-512`; inventory §4d: not listed.

### test_session_tool.TestDegradation.test_a_missing_working_directory_yields_no_kill_rows

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:514-519`; inventory §4d: not listed.

### test_session_tool.TestDegradation.test_the_worker_id_is_unknown_without_briefs_never_a_constant

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:521-527`; inventory §4d: not listed.

### test_session_tool.TestAgainstRealGit.test_clean_tree_on_main

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:543-547`; inventory §4d: not listed.

### test_session_tool.TestAgainstRealGit.test_a_dirty_tree_shows_its_porcelain

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:549-555`; inventory §4d: not listed.

### test_session_tool.TestAgainstRealGit.test_untracked_files_are_counted_one_by_one_not_collapsed

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:557-574`; inventory §4d: not listed.

### test_session_tool.TestAgainstRealGit.test_a_detached_head_says_so_and_names_the_cost

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:576-580`; inventory §4d: not listed.

### test_session_tool.TestAgainstRealGit.test_pause_refuses_a_clean_pause_over_a_dirty_tree

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:582-587`; inventory §4d: CANDIDATE (generic refusal only).

### test_session_tool.TestAgainstRealGit.test_pause_records_when_the_tree_is_clean

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:589-598`; inventory §4d: not listed.

### test_session_tool.TestAgainstRealGit.test_pause_is_append_only

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the append-only handoff log — the founder's append-only law, guarded. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:600-618`; inventory §4d: FIRM.

### test_session_tool.TestAgainstRealGit.test_pause_over_a_dirty_tree_is_allowed_with_in_flight

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:620-627`; inventory §4d: not listed.

### test_session_tool.TestAgainstRealGit.test_the_handoff_log_is_recognised_as_declared

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:629-639`; inventory §4d: not listed.

### test_session_tool.TestAgainstRealGit.test_the_template_is_built_with_git_maintenance_off

- **C(T):** **0 product functions** (it reads the test module's own fixture / a file count).
- **σ list · T on σ:** **14 σ run on T; red on none** — the 11 module-level `tools/session.py` σ (`G7-H01`…`H10`, `H20`) and the three adapter σ (`G7-H12`…`H14`) run the whole module, and T stayed ok on each.
- **E\* on σ:** not required (no σ reddened T); no E\* test executes any G7-owned function (§1b).
- **Disposition:** **DELETE — E named: "nothing caught"** (ruling 110 as the coordinator relayed it; before it, §8.3's UNDECIDED) — no σ of its covered product code reddened T. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard). **Why nothing could:** it asserts the test module's OWN template fixture (`template_repo`, `test_session_tool.py:137`, whose `git config` lines are `:156-157`: `maintenance.auto=false`, `gc.auto=0`) — T-1's cure for a CI shard-6 flake, landed after the inventory; it reads no product byte, so no product σ can reach it. Deleting it removes the only witness of that fixture setting (the setting itself stays).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:641-652`; inventory §4d: not listed.

### test_session_tool.TestNoCountIsAsserted.test_the_claim_machinery_is_gone

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:665-668`; inventory §4d: not listed.

### test_session_tool.TestNoCountIsAsserted.test_every_measured_row_carries_its_definition

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:670-683`; inventory §4d: not listed.

### test_session_tool.TestNoCountIsAsserted.test_verify_emits_no_count_row

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:686-704`; inventory §4d: not listed.

### test_session_tool.TestNoCountIsAsserted.test_an_unfilled_fill_marker_turns_the_row_red_and_names_it

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:706-750`; inventory §4d: not listed.

### test_session_tool.TestPieces.test_the_mirror_check_is_wired_and_can_fail

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the mirror law (ruling 4) — `verify`'s second witness beside `test_door_files`, §5 bullet 1. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:754-788`; inventory §4d: not listed.

### test_session_tool.TestPieces.test_the_folded_in_mirror_check_is_the_siblings_verbatim

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the mirror law (ruling 4) — `verify`'s second witness beside `test_door_files`, §5 bullet 1. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:790-812`; inventory §4d: not listed.

### test_session_tool.TestPieces.test_next_docket_is_the_first_item_that_is_not_done

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:814-822`; inventory §4d: not listed.

### test_session_tool.TestPieces.test_next_docket_is_none_when_everything_is_done

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:824-829`; inventory §4d: not listed.

### test_session_tool.TestPieces.test_wrap_never_loses_a_word

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:831-833`; inventory §4d: not listed.

### test_session_tool.TestPieces.test_role_lines_default_to_report_only

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:835-838`; inventory §4d: not listed.

### test_session_tool.TestPieces.test_role_lines_name_keys_they_do_not_understand

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:840-842`; inventory §4d: not listed.

### test_session_tool.TestPieces.test_the_six_kills_are_the_six

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:844-846`; inventory §4d: not listed.

### test_session_tool.TestPieces.test_no_subcommand_prints_help_and_exits_two

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:848-851`; inventory §4d: not listed.

### test_session_tool.TestPauseWritesTheDeclaration.test_a_clean_pause_clears_a_stale_declaration

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:935-947`; inventory §4d: not listed.

### test_session_tool.TestPauseWritesTheDeclaration.test_the_kind_is_the_hands_word_not_the_constant_landing

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:949-959`; inventory §4d: not listed.

### test_session_tool.TestPauseWritesTheDeclaration.test_pause_refuses_to_guess_the_kind_and_changes_nothing

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:961-968`; inventory §4d: CANDIDATE (generic refusal only).

### test_session_tool.TestPauseWritesTheDeclaration.test_an_open_pull_request_derives_the_kind_because_that_is_a_landing

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:970-980`; inventory §4d: not listed.

### test_session_tool.TestPauseWritesTheDeclaration.test_the_state_file_is_not_written_when_it_will_not_parse

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:982-992`; inventory §4d: not listed.

### test_session_tool.TestTheStaleDeclaration.test_the_verifiers_exact_false_claim_no_longer_reads_agree

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1000-1008`; inventory §4d: not listed.

### test_session_tool.TestTheStaleDeclaration.test_the_state_file_is_never_evidence_for_the_claim_it_carries

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1010-1015`; inventory §4d: not listed.

### test_session_tool.TestTheStaleDeclaration.test_a_branch_alone_never_corroborates_a_declaration

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1017-1022`; inventory §4d: not listed.

### test_session_tool.TestTheStaleDeclaration.test_an_open_pull_request_does_corroborate

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1024-1027`; inventory §4d: not listed.

### test_session_tool.TestTheStaleDeclaration.test_a_real_dirty_path_does_corroborate

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1029-1032`; inventory §4d: not listed.

### test_session_tool.TestTheStaleDeclaration.test_an_uncorroborated_declaration_with_gh_unknown_is_incomplete

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1034-1038`; inventory §4d: not listed.

### test_session_tool.TestTheStaleDeclaration.test_a_branch_still_disagrees_with_a_declaration_of_none

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1040-1044`; inventory §4d: not listed.

### test_session_tool.TestTheRenderedMeasurement.test_it_claims_nothing_when_nothing_could_be_measured

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1067-1075`; inventory §4d: not listed.

### test_session_tool.TestTheRenderedMeasurement.test_every_measured_line_is_an_observation_naming_its_command

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1077-1084`; inventory §4d: not listed.

### test_session_tool.TestTheRenderedMeasurement.test_it_prints_the_signal_instead_when_one_contradicts_it

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1086-1091`; inventory §4d: not listed.

### test_session_tool.TestTheRenderedMeasurement.test_the_default_string_does_not_exist_in_the_tool_at_all

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1093-1099`; inventory §4d: not listed.

### test_session_tool.TestTheRenderedMeasurement.test_status_prints_the_commit_it_just_measured

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1101-1113`; inventory §4d: not listed.

### test_session_tool.TestStatusExitCodes.test_the_contract_in_this_files_own_docstring

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1119-1126`; inventory §4d: not listed.

### test_session_tool.TestStatusExitCodes.test_status_really_exits_two_over_a_destroyed_state_file

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1128-1134`; inventory §4d: not listed.

### test_session_tool.TestStatusExitCodes.test_resume_carries_the_same_code

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1136-1140`; inventory §4d: not listed.

### test_session_tool.TestCampaignRepoIsAPointerNotAnInvariant.test_a_path_from_another_machine_is_a_note_not_a_red_row

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1149-1156`; inventory §4d: not listed.

### test_session_tool.TestCampaignRepoIsAPointerNotAnInvariant.test_naming_this_repository_passes

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1158-1163`; inventory §4d: not listed.

### test_session_tool.TestCampaignRepoIsAPointerNotAnInvariant.test_naming_a_different_clone_that_exists_is_red

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1165-1172`; inventory §4d: not listed.

### test_session_tool.TestRepoResolution.test_it_refuses_rather_than_falling_back_to_a_hardcoded_path

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1203-1210`; inventory §4d: CANDIDATE (generic refusal only).

### test_session_tool.TestRepoResolution.test_main_exits_two_when_nothing_resolves

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1212-1216`; inventory §4d: not listed.

### test_session_tool.TestRepoResolution.test_the_environment_variable_outranks_this_files_parent

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1218-1230`; inventory §4d: not listed.

### test_session_tool.TestRepoResolution.test_this_files_parent_is_used_when_no_variable_is_set

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1232-1239`; inventory §4d: not listed.

### test_session_tool.TestRepoResolution.test_the_help_states_the_order_the_code_uses

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1241-1245`; inventory §4d: not listed.

### test_session_tool.TestRepoResolution.test_no_absolute_machine_path_survives_in_the_tool

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1247-1254`; inventory §4d: not listed.

### test_session_tool.TestTheCheckRowsCanGoRed.test_a_missing_sealed_path_turns_its_row_red

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the session tool's pin rows — named by §8.1's ruling (inventory §4a). The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1264-1274`; inventory §4d: FIRM.

### test_session_tool.TestTheCheckRowsCanGoRed.test_every_sealed_row_is_green_when_all_twelve_are_there

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the session tool's pin rows — named by §8.1's ruling (inventory §4a). The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1276-1279`; inventory §4d: not listed.

### test_session_tool.TestTheCheckRowsCanGoRed.test_a_wrong_card_pin_turns_its_row_red

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the session tool's pin rows — named by §8.1's ruling (inventory §4a). The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1281-1290`; inventory §4d: not listed.

### test_session_tool.TestTheCheckRowsCanGoRed.test_the_card_pin_is_green_on_the_covenant_value

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the session tool's pin rows — named by §8.1's ruling (inventory §4a). The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1292-1296`; inventory §4d: not listed.

### test_session_tool.TestTheCheckRowsCanGoRed.test_a_wrong_vision_pin_turns_its_row_red

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the session tool's pin rows — named by §8.1's ruling (inventory §4a). The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1298-1303`; inventory §4d: not listed.

### test_session_tool.TestTheCheckRowsCanGoRed.test_the_vision_pin_is_green_on_a_matching_digest

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the session tool's pin rows — named by §8.1's ruling (inventory §4a). The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1305-1320`; inventory §4d: not listed.

### test_session_tool.TestTheCheckRowsCanGoRed.test_an_absent_constitution_reads_ABSENT_and_not_DRIFT

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the session tool's pin rows — named by §8.1's ruling (inventory §4a). The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1322-1332`; inventory §4d: not listed.

### test_session_tool.TestTheCheckRowsCanGoRed.test_a_value_that_moved_reads_DRIFT

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the session tool's pin rows — named by §8.1's ruling (inventory §4a). The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1334-1341`; inventory §4d: not listed.

### test_session_tool.TestTheCheckRowsCanGoRed.test_a_constitution_with_no_pin_line_says_which_of_the_two_it_is

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the session tool's pin rows — named by §8.1's ruling (inventory §4a). The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1343-1345`; inventory §4d: not listed.

### test_session_tool.TestTheCheckRowsCanGoRed.test_no_pin_row_reads_pass_with_got_and_want_different

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the session tool's pin rows — named by §8.1's ruling (inventory §4a). The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1347-1359`; inventory §4d: not listed.

### test_session_tool.TestVerifyVerdictAndTally.test_drift_exits_one_and_the_tally_is_the_rows

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: a drifted pin exits 1 — the pin rows' verdict, §8.1's ruling. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1373-1380`; inventory §4d: not listed.

### test_session_tool.TestVerifyVerdictAndTally.test_a_healthy_tree_exits_zero

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1382-1412`; inventory §4d: not listed.

### test_session_tool.TestVerifyVerdictAndTally.test_a_missing_repository_exits_two

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1414-1420`; inventory §4d: not listed.

### test_session_tool.TestTheSelfTest.test_every_falsification_turns_its_own_row_red

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1427-1430`; inventory §4d: not listed.

### test_session_tool.TestTheSelfTest.test_it_falsifies_every_kind_verify_emits

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1432-1434`; inventory §4d: not listed.

### test_session_tool.TestTheSelfTest.test_it_names_what_it_does_not_cover

- **C(T):** **0 product functions** (it reads the module-level constant `SELFTEST_UNCOVERED`).
- **σ list · T on σ:** **14 σ run on T; red on 1**: `G7-H20-SELFTEST_UNCOVERED-d` → `AssertionError: 'status' not found in 'the STATE both-readers-agree row — falsifying it needs a file the built-in reader and tomllib read DIFFERENTLY, …'` — `sweep_hand2/G7-H20-SELFTEST_UNCOVERED-d/test_session_tool.log`: Ran 186 tests in 47.006s / FAILED (failures=1).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1436-1442`; inventory §4d: not listed.

### test_session_tool.TestTheSelfTest.test_selftest_exits_two_when_a_falsification_does_not_turn_red

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1445-1462`; inventory §4d: not listed.

### test_session_tool.TestTheHandoffLogIsReadNotOnlyWritten.test_resume_prints_the_newest_pause_entry_verbatim

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1473-1484`; inventory §4d: not listed.

### test_session_tool.TestTheHandoffLogIsReadNotOnlyWritten.test_resume_says_so_loudly_when_no_pause_was_ever_recorded

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1486-1490`; inventory §4d: not listed.

### test_session_tool.TestTheHandoffLogIsReadNotOnlyWritten.test_resume_writes_its_own_entry_with_the_type_the_format_mandates

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1492-1502`; inventory §4d: not listed.

### test_session_tool.TestTheHandoffLogIsReadNotOnlyWritten.test_the_newest_pause_is_shown_even_under_later_resumes

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1504-1518`; inventory §4d: not listed.

### test_session_tool.TestTheHandoffLogIsReadNotOnlyWritten.test_an_entry_with_no_type_field_is_not_guessed_to_be_a_pause

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1520-1524`; inventory §4d: not listed.

### test_session_tool.TestTheHandoffLogIsReadNotOnlyWritten.test_resume_json_writes_the_entry_and_says_that_it_did

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1526-1549`; inventory §4d: not listed.

### test_session_tool.TestTheHandoffLogIsReadNotOnlyWritten.test_resume_json_names_the_failure_when_it_cannot_write

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1551-1563`; inventory §4d: not listed.

### test_session_tool.TestTheHandoffLogIsReadNotOnlyWritten.test_resume_json_carries_the_newest_pause

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1565-1572`; inventory §4d: not listed.

### test_session_tool.TestTheHarnessesThisProgramCannotDetect.test_harness_devin_resolves_to_the_pointer_and_not_to_generic

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1592-1596`; inventory §4d: not listed.

### test_session_tool.TestTheHarnessesThisProgramCannotDetect.test_harness_windsurf_still_resolves_to_the_adapter

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1598-1601`; inventory §4d: not listed.

### test_session_tool.TestTheHarnessesThisProgramCannotDetect.test_devin_is_listed_as_undetectable_with_the_reason_recorded

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1603-1609`; inventory §4d: not listed.

### test_session_tool.TestTheHarnessesThisProgramCannotDetect.test_no_devin_environment_variable_was_invented

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1611-1632`; inventory §4d: not listed.

### test_session_tool.TestTheHarnessesThisProgramCannotDetect.test_the_undetectable_list_is_derived_not_written_down

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1634-1640`; inventory §4d: not listed.

### test_session_tool.TestPauseWithGhUnreachable.test_the_refusal_stands_and_names_the_honest_escape

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1657-1663`; inventory §4d: CANDIDATE (generic refusal only).

### test_session_tool.TestPauseWithGhUnreachable.test_the_escape_hatch_records_an_assertion_and_declares_nothing

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1665-1677`; inventory §4d: not listed.

### test_session_tool.TestPauseWithGhUnreachable.test_a_measurement_that_contradicts_the_assertion_refuses

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1679-1686`; inventory §4d: CANDIDATE (generic refusal only).

### test_session_tool.TestNothingDependsOnThisMachine.test_the_population_is_not_empty

- **C(T):** **0 product functions** (it reads the test module's own fixture / a file count).
- **σ list · T on σ:** **14 σ run on T; red on none** — the 11 module-level `tools/session.py` σ (`G7-H01`…`H10`, `H20`) and the three adapter σ (`G7-H12`…`H14`) run the whole module, and T stayed ok on each.
- **E\* on σ:** not required (no σ reddened T); no E\* test executes any G7-owned function (§1b).
- **Disposition:** **DELETE — E named: "nothing caught"** (ruling 110 as the coordinator relayed it; before it, §8.3's UNDECIDED) — no σ of its covered product code reddened T. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard). **Why nothing could:** a **can-it-fail control** for `test_no_shipped_source_names_a_home_directory` (which IS reddened, by G7-H01): it asserts more than 50 `.py` files exist under `tools/` and `packages/spine/tests/` — no one-hunk σ lowers a file count (inventory §7c.2).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1715-1717`; inventory §4d: not listed.

### test_session_tool.TestNothingDependsOnThisMachine.test_no_shipped_source_names_a_home_directory

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1719-1730`; inventory §4d: not listed.

### test_session_tool.TestResumeDisclosesStaleness.test_the_landing_type_is_one_the_instrument_can_name

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1774-1777`; inventory §4d: not listed.

### test_session_tool.TestResumeDisclosesStaleness.test_what_came_after_is_counted_by_type_not_only_by_number

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1780-1783`; inventory §4d: not listed.

### test_session_tool.TestResumeDisclosesStaleness.test_the_staleness_is_disclosed_ABOVE_the_entry_it_is_about

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1786-1792`; inventory §4d: not listed.

### test_session_tool.TestResumeDisclosesStaleness.test_the_elapsed_time_is_named_and_the_newest_entry_with_it

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1795-1798`; inventory §4d: not listed.

### test_session_tool.TestResumeDisclosesStaleness.test_the_payload_carries_the_staleness_for_a_caller_that_wraps_this

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1801-1809`; inventory §4d: not listed.

### test_session_tool.TestResumeDisclosesStaleness.test_a_duration_is_computed_from_the_offset_never_read_off_the_string

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1812-1819`; inventory §4d: not listed.

### test_session_tool.TestResumeDisclosesStaleness.test_a_stamp_that_will_not_parse_is_unknown_and_never_guessed_recent

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1822-1824`; inventory §4d: not listed.

### test_session_tool.TestResumeDisclosesStaleness.test_a_type_this_program_does_not_recognise_is_named_not_swallowed

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1827-1835`; inventory §4d: not listed.

### test_session_tool.TestResumeDisclosesStaleness.test_a_checkpoint_that_IS_the_newest_entry_is_not_called_stale

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1838-1845`; inventory §4d: not listed.

### test_session_tool.TestResumeDisclosesStaleness.test_the_sixty_line_cap_is_untouched_by_the_disclosure

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1850-1859`; inventory §4d: not listed.

### test_session_tool.TestResumeDisclosesStaleness.test_the_refusal_over_an_absent_checkpoint_still_shouts

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1865-1869`; inventory §4d: CANDIDATE (generic refusal only).

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_status_refuses_a_walled_state_file_and_echoes_nothing_from_it

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1894-1905`; inventory §4d: FIRM.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_pause_never_writes_a_declaration_into_a_walled_state_file

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1908-1921`; inventory §4d: FIRM.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_every_wall_is_refused_through_this_flag_not_only_sheets

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1924-1932`; inventory §4d: FIRM.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_a_relative_override_is_resolved_before_it_is_judged

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1936-1947`; inventory §4d: not listed.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_a_symlink_into_a_wall_is_refused_and_leaks_nothing

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1979-1992`; inventory §4d: FIRM.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_a_case_variant_of_a_wall_is_refused_exactly_when_it_IS_that_wall

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:1995-2015`; inventory §4d: FIRM.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_pause_into_a_case_variant_wall_writes_neither_the_file_nor_the_log

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2018-2035`; inventory §4d: FIRM.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_a_symlink_that_lands_outside_every_wall_still_works

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2039-2047`; inventory §4d: FIRM.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_a_path_that_cannot_be_resolved_is_refused_and_never_raises_raw

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2054-2057`; inventory §4d: CANDIDATE (generic refusal only).

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_a_git_pathspec_is_not_bound_to_the_working_directory

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2064-2072`; inventory §4d: not listed.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_a_state_path_outside_the_walls_still_works

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2077-2085`; inventory §4d: FIRM.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_a_wall_reached_through_a_symlinked_component_is_still_a_wall

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2109-2116`; inventory §4d: FIRM.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_pause_through_a_symlinked_wall_component_writes_neither_file_nor_log

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2120-2129`; inventory §4d: FIRM.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_a_caseless_match_is_scanned_in_the_path_not_indexed_from_a_lowered_copy

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2138-2154`; inventory §4d: not listed.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_a_fold_that_widens_on_the_way_in_is_still_the_same_wall

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2181-2204`; inventory §4d: FIRM.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_a_widening_fold_inside_a_longer_component_is_still_the_substring_wall

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2211-2220`; inventory §4d: FIRM.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_a_long_s_spelling_of_a_wall_directory_is_that_wall

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2232-2243`; inventory §4d: FIRM.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_a_fold_that_names_no_wall_is_not_refused

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2249-2255`; inventory §4d: FIRM.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_pause_into_a_clone_behind_a_wall_appends_no_handoff_entry

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2297-2308`; inventory §4d: FIRM.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_pause_into_a_clone_behind_a_wall_rewrites_no_state_file

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2313-2325`; inventory §4d: FIRM.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_status_over_a_clone_behind_a_wall_echoes_nothing_from_it

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2332-2339`; inventory §4d: FIRM.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_the_default_state_path_of_an_ordinary_repository_still_resolves

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2344-2347`; inventory §4d: not listed.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_pause_appends_no_log_into_a_walled_repo_under_a_clean_state_override

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2354-2368`; inventory §4d: FIRM.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_the_narrow_state_rewrite_refuses_a_walled_path_before_it_reads_it

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2376-2383`; inventory §4d: FIRM.

### test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_casefold_is_compositional_over_every_character_that_reaches_a_wall

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2396-2462`; inventory §4d: FIRM.

### test_session_tool.TestTheSelfTestDoesNotHideALiveFailure.test_selftest_over_a_red_tree_exits_one_exactly_as_verify_does

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: a red SEALED/PIN row cannot be hidden by `verify --selftest` (DEFECT 15) — the pin rows' verdict, §8.1's ruling. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2482-2493`; inventory §4d: not listed.

### test_session_tool.TestTheSelfTestDoesNotHideALiveFailure.test_a_json_caller_gets_the_trees_verdict_too

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: a red SEALED/PIN row cannot be hidden by `verify --selftest` (DEFECT 15) — the pin rows' verdict, §8.1's ruling. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2497-2503`; inventory §4d: not listed.

### test_session_tool.TestTheSelfTestDoesNotHideALiveFailure.test_a_tree_whose_rows_are_all_green_still_exits_zero

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: a red SEALED/PIN row cannot be hidden by `verify --selftest` (DEFECT 15) — the pin rows' verdict, §8.1's ruling. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2511-2524`; inventory §4d: not listed.

### test_session_tool.TestTheSelfTestDoesNotHideALiveFailure.test_a_broken_selftest_still_outranks_a_red_tree

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: a red SEALED/PIN row cannot be hidden by `verify --selftest` (DEFECT 15) — the pin rows' verdict, §8.1's ruling. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2529-2538`; inventory §4d: not listed.

### test_session_tool.TestThePauseTravels.test_the_pause_reaches_the_remote_on_a_checkpoint_ref

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2672-2681`; inventory §4d: not listed.

### test_session_tool.TestThePauseTravels.test_the_working_tree_copy_travels_and_not_HEADs

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2683-2692`; inventory §4d: not listed.

### test_session_tool.TestThePauseTravels.test_HEAD_and_the_index_are_untouched_and_the_three_stay_dirty

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2694-2712`; inventory §4d: not listed.

### test_session_tool.TestThePauseTravels.test_the_ref_name_binds_one_harness_to_one_machine

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2714-2727`; inventory §4d: not listed.

### test_session_tool.TestThePauseTravels.test_a_second_pause_after_a_landing_still_travels

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2729-2748`; inventory §4d: not listed.

### test_session_tool.TestThePersonDataGuardRunsOnTheEntryFirst.test_the_repositorys_own_guard_reds_the_planted_run

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the person-data guard on a pause entry before it leaves the machine — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2759-2765`; inventory §4d: not listed.

### test_session_tool.TestThePersonDataGuardRunsOnTheEntryFirst.test_a_planted_run_in_the_note_refuses_the_pause_and_pushes_nothing

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the person-data guard on a pause entry before it leaves the machine — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2767-2780`; inventory §4d: CANDIDATE (generic refusal only).

### test_session_tool.TestThePersonDataGuardRunsOnTheEntryFirst.test_the_refused_entry_is_still_in_the_log_because_the_log_is_append_only

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the person-data guard on a pause entry before it leaves the machine — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2782-2790`; inventory §4d: FIRM.

### test_session_tool.TestThePersonDataGuardRunsOnTheEntryFirst.test_running_the_guard_leaves_no_trace_in_the_tree_it_screens

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the person-data guard on a pause entry before it leaves the machine — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2792-2810`; inventory §4d: not listed.

### test_session_tool.TestThePersonDataGuardRunsOnTheEntryFirst.test_the_refused_value_is_absent_from_EVERY_path_including_json

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the person-data guard on a pause entry before it leaves the machine — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2812-2847`; inventory §4d: CANDIDATE (generic refusal only).

### test_session_tool.TestThePersonDataGuardRunsOnTheEntryFirst.test_a_guard_that_cannot_be_run_pushes_nothing_and_is_not_a_refusal

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the person-data guard on a pause entry before it leaves the machine — privacy boundary, §5 bullet 2. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2849-2860`; inventory §4d: CANDIDATE (generic refusal only).

### test_session_tool.TestAFailedPushIsReportedAndTheLocalRefStands.test_the_push_fails_loudly_and_the_pause_is_not_refused

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2864-2877`; inventory §4d: CANDIDATE (generic refusal only).

### test_session_tool.TestTheOtherMachineIsWarnedAndNothingIsApplied.test_resume_on_a_second_clone_warns_with_the_entry_and_the_apply_command

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2889-2904`; inventory §4d: not listed.

### test_session_tool.TestTheOtherMachineIsWarnedAndNothingIsApplied.test_it_applies_nothing_by_itself

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2906-2916`; inventory §4d: not listed.

### test_session_tool.TestTheOtherMachineIsWarnedAndNothingIsApplied.test_the_warning_survives_the_resuming_clones_OWN_newer_entry

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2918-2936`; inventory §4d: not listed.

### test_session_tool.TestTheOtherMachineIsWarnedAndNothingIsApplied.test_a_clone_that_HAS_the_entry_is_told_nothing_about_it

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2938-2951`; inventory §4d: not listed.

### test_session_tool.TestTheOtherMachineIsWarnedAndNothingIsApplied.test_no_checkpoint_at_all_is_silent_and_never_an_error

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2953-2961`; inventory §4d: not listed.

### test_session_tool.TestTheOtherMachineIsWarnedAndNothingIsApplied.test_a_clone_with_no_remote_says_so_and_is_not_an_error

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2963-2973`; inventory §4d: not listed.

### test_session_tool.TestTheOtherMachineIsWarnedAndNothingIsApplied.test_a_json_caller_gets_the_checkpoints_on_both_paths

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2975-2988`; inventory §4d: not listed.

### test_session_tool.TestTheOtherMachineIsWarnedAndNothingIsApplied.test_pause_json_carries_what_travelled_and_what_did_not

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:2990-3004`; inventory §4d: not listed.

### test_session_tool.TestTheCheckpointIsNotCanon.test_the_instrument_says_a_checkpoint_is_not_canon_and_carries_no_verdict

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:3012-3020`; inventory §4d: not listed.

### test_session_tool.TestTheCheckpointIsNotCanon.test_the_warning_itself_repeats_it_where_a_hand_will_read_it

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:3022-3028`; inventory §4d: not listed.

### test_session_tool.TestTheCheckpointIsNotCanon.test_no_checkpoint_ref_is_ever_main

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ of its covered code (S1 holds, so the table would also say KEEP); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: no checkpoint ref is ever `main` — the never-line (no push to `main`), guarded. The table would also say KEEP (S1 on at least one σ, S2 on every one).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:3030-3054`; inventory §4d: not listed.

### test_session_tool.TestTheWarningCountsWhatDoesNotTravel.test_the_warning_counts_only_what_does_not_travel

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:3066-3112`; inventory §4d: not listed.

### test_session_tool.TestTheWarningCountsWhatDoesNotTravel.test_a_record_file_origin_never_held_is_counted

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:3114-3129`; inventory §4d: not listed.

### test_session_tool.TestTheWarningCountsWhatDoesNotTravel.test_a_record_file_the_index_hides_is_counted

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:3131-3143`; inventory §4d: not listed.

### test_session_tool.TestTheWarningCountsWhatDoesNotTravel.test_a_hidden_file_outside_the_record_is_counted

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:3145-3162`; inventory §4d: not listed.

### test_session_tool.TestTheWarningCountsWhatDoesNotTravel.test_a_sparse_checkout_is_not_a_deletion

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:3164-3175`; inventory §4d: not listed.

### test_session_tool.TestTheWarningCountsWhatDoesNotTravel.test_a_refused_first_pause_counts_what_it_wrote

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (session tooling (state, pause/resume, checkpoints, rendering) — not a law guard).
- **Citations:** T at `packages/spine/tests/test_session_tool.py:3177-3186`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.LandingControlReachable.test_the_control_is_versioned_in_the_repo_and_parses

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:225-237`; inventory §4d: not listed.

### test_landing_control.TheAugustFourteenthShape.test_the_old_chains_hand_filter_STILL_LANDS_the_false_green

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:243-261`; inventory §4d: not listed.

### test_landing_control.TheAugustFourteenthShape.test_the_2026_08_14_shape_is_REFUSED_and_the_files_are_NAMED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** red on at least `G7-004-basis_values-c` (`check_landing.py::basis_values`, class c: return value `[v for k, v in parsed if k == BASIS_TRAILER]` → `None`) — `sweep/G7-004-basis_values-c/`: test_check_landing Ran 60 tests in 42.829s / FAILED (failures=18); test_landing_control Ran 37 tests in 29.816s / FAILED (failures=29, errors=1) → `AssertionError: 'ARCHITECTURE.md' not found in "land: ✗ REFUSED — the message does not declare one basis this campaign can read. …"`; the rest (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:263-274`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheAugustFourteenthShape.test_the_refusal_happens_BEFORE_a_second_of_verification

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** **19 σ run on T; red on none**.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. No σ reddened T (19 run on it): the table alone would read DELETE (nothing caught); the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_landing_control.py:276-285`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheAugustFourteenthShape.test_the_same_tree_LANDS_the_canon_when_nobody_narrows_staging

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** red on at least `G7-004-basis_values-c` (`check_landing.py::basis_values`, class c: return value `[v for k, v in parsed if k == BASIS_TRAILER]` → `None`) — `sweep/G7-004-basis_values-c/`: test_check_landing Ran 60 tests in 42.829s / FAILED (failures=18); test_landing_control Ran 37 tests in 29.816s / FAILED (failures=29, errors=1); the rest (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:287-299`; inventory §4d: not listed.

### test_landing_control.TheAugustFourteenthShape.test_DELETING_the_binding_lets_the_2026_08_14_shape_LAND

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** red on at least `G7-004-basis_values-c` (`check_landing.py::basis_values`, class c: return value `[v for k, v in parsed if k == BASIS_TRAILER]` → `None`) — `sweep/G7-004-basis_values-c/`: test_check_landing Ran 60 tests in 42.829s / FAILED (failures=18); test_landing_control Ran 37 tests in 29.816s / FAILED (failures=29, errors=1); the rest (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:301-315`; inventory §4d: not listed.

### test_landing_control.TheBinding.test_an_UNDECLARED_residue_of_any_kind_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:322-332`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheBinding.test_a_STALE_held_entry_is_REFUSED_at_the_door

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:334-343`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheBinding.test_a_held_sheet_ALREADY_IN_THE_INDEX_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:345-366`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheBinding.test_a_PATTERN_in_the_held_list_is_REFUSED_by_name

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:368-378`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheBinding.test_a_RENAME_a_DELETE_and_AWKWARD_PATHS_all_land_with_no_residue

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:380-413`; inventory §4d: not listed.

### test_landing_control.TheBinding.test_an_EDIT_between_the_verdict_and_the_commit_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:415-427`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheBinding.test_a_TREE_EDIT_during_the_gate_is_REFUSED_after_the_verdict

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:429-448`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheRedGate.test_a_RED_verifier_leaves_NO_COMMIT_AT_ALL

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:454-461`; inventory §4d: not listed.

### test_landing_control.TheEndingIsAPullRequest.test_the_control_still_carries_the_lines_the_mutants_rewrite

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:569-576`; inventory §4d: FIRM.

### test_landing_control.TheEndingIsAPullRequest.test_THERE_IS_NO_PUSH_TO_MAIN_LEFT_IN_THE_CONTROL

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:578-589`; inventory §4d: not listed.

### test_landing_control.TheEndingIsAPullRequest.test_the_commit_lands_ON_A_BRANCH_and_main_never_moves

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:591-604`; inventory §4d: not listed.

### test_landing_control.TheEndingIsAPullRequest.test_a_subject_that_derives_THE_TRUNKS_OWN_NAME_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:606-632`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheEndingIsAPullRequest.test_a_subject_with_NO_LETTER_OR_DIGIT_derives_nothing_and_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:634-644`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheEndingIsAPullRequest.test_an_EXISTING_LOCAL_BRANCH_of_that_name_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:646-656`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheEndingIsAPullRequest.test_REMOVING_the_branch_creation_REFUSES_before_the_commit

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:658-669`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheEndingIsAPullRequest.test_DELETING_the_postcondition_TOO_lets_the_commit_land_on_main

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:671-686`; inventory §4d: not listed.

### test_landing_control.TheEndingIsAPullRequest.test_EVERY_EARLIER_REFUSAL_ALSO_LEAVES_THE_BRANCH_UNCREATED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** **19 σ run on T; red on none**.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. No σ reddened T (19 run on it): the table alone would read DELETE (nothing caught); the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_landing_control.py:688-713`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheRemoteHalf.test_a_RED_GATE_leaves_NO_BRANCH_NO_COMMIT_AND_NO_PULL_REQUEST

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:720-740`; inventory §4d: not listed.

### test_landing_control.TheRemoteHalf.test_a_branch_of_that_name_ALREADY_ON_ORIGIN_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:742-753`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheRemoteHalf.test_a_branch_NOT_CURRENT_with_origin_is_REPORTED_and_NEVER_REBASED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:755-781`; inventory §4d: not listed.

### test_landing_control.TheRemoteHalf.test_a_MISSING_gh_is_REFUSED_BEFORE_the_gate_runs

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:783-797`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheDeclaredBasis.test_a_message_with_NO_DECLARATION_does_not_open_a_gate

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:820-822`; inventory §4d: not listed.

### test_landing_control.TheDeclaredBasis.test_the_refusal_STAGES_NOTHING_and_leaves_the_index_untouched

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** **15 σ run on T; red on none**.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. No σ reddened T (15 run on it): the table alone would read DELETE (nothing caught); the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_landing_control.py:824-838`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheDeclaredBasis.test_a_BASIS_GIT_CANNOT_PARSE_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:840-852`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheDeclaredBasis.test_a_basis_that_is_NEITHER_FORM_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:854-858`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheDeclaredBasis.test_founder_WITHOUT_A_DATE_is_REFUSED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:860-865`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheDeclaredBasis.test_HIS_WORD_WITH_A_DATE_lands

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:867-873`; inventory §4d: not listed.

### test_landing_control.TheDeclaredBasis.test_UNATTENDED_lands

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:875-883`; inventory §4d: not listed.

### test_landing_control.TheDeclaredBasis.test_the_BASIS_IS_READ_BEFORE_THE_BRANCH_IS_NAMED

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:885-893`; inventory §4d: not listed.

### test_landing_control.TheDeclaredBasis.test_THE_COMMIT_CARRIES_THE_DECLARATION_AS_GIT_PARSES_IT

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:895-913`; inventory §4d: not listed.

### test_landing_control.ThereIsOneReader.test_the_reader_and_land_sh_agree_on_EVERY_hostile_shape

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** **19 σ run on T; red on none**.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. No σ reddened T (19 run on it): the table alone would read DELETE (nothing caught); the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_landing_control.py:988-1003`; inventory §4d: not listed.

### test_landing_control.ThereIsOneReader.test_the_table_exercises_BOTH_verdicts

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:1005-1018`; inventory §4d: not listed.

### test_landing_control.ThereIsOneReader.test_A_PRIVATE_GLOB_BREAKS_THE_AGREEMENT

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:1020-1070`; inventory §4d: not listed.

### test_landing_control.TheReaderItselfIsMissing.test_land_sh_RECORDS_a_could_not_run_and_REFUSES

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:1076-1085`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheReaderItselfIsMissing.test_the_SAME_message_lands_when_the_reader_is_there

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:1087-1092`; inventory §4d: not listed.

### test_landing_control.TheControlAcceptsTwoShapes.test_EVERY_other_answer_is_COULD_NOT_RUN

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:1132-1145`; inventory §4d: not listed.

### test_landing_control.TheControlAcceptsTwoShapes.test_THE_MARKER_IS_ONE_STRING

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:1147-1158`; inventory §4d: not listed.

### test_landing_control.TheControlAcceptsTwoShapes.test_the_REAL_reader_gives_a_NAMED_line_on_every_bad_input

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:1160-1182`; inventory §4d: not listed.

### test_landing_control.TheControlAcceptsTwoShapes.test_an_UNREADABLE_file_is_an_inability_not_a_refusal

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:1184-1197`; inventory §4d: CANDIDATE (generic refusal only).

### test_landing_control.TheControlAcceptsTwoShapes.test_a_CLASSIFICATION_THAT_IGNORES_STDERR_FAILS_THIS_TABLE

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** one of the 34 `test_landing_control` tests a checker σ reddened, or one of the 8 whose C(T) holds no checker function and got no σ — which of the two for this test is (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function (§1b); the three full-E\* runs of §1c stayed 171/171.
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append. Whether the table alone would also keep it is (in the lost scratch; not re-derived) (the carve-out keeps it either way).
- **Citations:** T at `packages/spine/tests/test_landing_control.py:1199-1229`; inventory §4d: not listed.

### test_crucible_boot.FreezeCase.test_verify_PASSES_at_the_stamp_commit_and_the_stamp_is_exact

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:286-318`; inventory §4d: not listed.

### test_crucible_boot.FreezeCase.test_act_2_and_act_1f_called_by_name_pass_at_the_stamp

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:326-338`; inventory §4d: not listed.

### test_crucible_boot.FreezeCase.test_a_line_ending_rewrite_git_calls_clean_is_SIZE

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:340-358`; inventory §4d: FIRM.

### test_crucible_boot.FreezeCase.test_a_same_length_rewrite_through_a_filter_git_calls_clean_is_HASH

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:360-380`; inventory §4d: FIRM.

### test_crucible_boot.FreezeCase.test_a_tampered_manifest_row_fails_the_SELF_CHECK_before_any_row_is_read

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:382-393`; inventory §4d: FIRM.

### test_crucible_boot.FreezeCase.test_a_commit_touching_a_bound_path_after_the_stamp_is_act_1b

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:395-402`; inventory §4d: not listed.

### test_crucible_boot.FreezeCase.test_a_dirty_tree_is_act_1c

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:404-409`; inventory §4d: not listed.

### test_crucible_boot.FreezeCase.test_a_deletion_under_a_sleeping_fsmonitor_is_MISSING

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:411-437`; inventory §4d: not listed.

### test_crucible_boot.FreezeCase.test_a_bound_path_with_no_row_is_UNLISTED

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:439-446`; inventory §4d: not listed.

### test_crucible_boot.FreezeCase.test_a_row_the_bind_list_does_not_bind_is_UNBOUND

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:448-457`; inventory §4d: not listed.

### test_crucible_boot.FreezeCase.test_the_boot_edited_beyond_its_stamp_line_after_the_stamp_refuses

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:459-465`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_the_bind_list_edited_after_the_stamp_refuses

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:467-473`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_an_unstamped_boot_refuses_NOT_STAMPED

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:475-485`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_freeze_refuses_a_bound_path_that_is_absent_and_unmarked

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:487-497`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_freeze_refuses_a_dirty_tree

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:499-504`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_no_argument_may_point_the_boot_at_a_tip

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:506-512`; inventory §4d: not listed.

### test_crucible_boot.FreezeCase.test_a_replaced_tip_is_refused_BOUND_PATHS_MOVED

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:518-535`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_GIT_DIR_aimed_at_a_clean_clone_is_refused_WORKING_TREE_NOT_CLEAN

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:537-551`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_an_index_flag_on_a_tracked_unbound_file_is_refused_INDEX_FLAGS

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:553-567`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_a_second_CRUCIBLE_TIP_line_is_refused_by_verify_too

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:569-589`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_git_aimed_at_another_tree_is_refused_GIT_IS_NOT_LOOKING

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:595-618`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_an_external_diff_helper_trusted_for_the_bound_diff_is_refused

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:620-649`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_a_ctime_blind_same_size_edit_is_refused_WORKING_TREE_NOT_CLEAN

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:651-686`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_a_failed_git_query_is_not_a_clean_answer

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:688-703`; inventory §4d: not listed.

### test_crucible_boot.FreezeCase.test_a_bound_file_edited_and_rerowed_uncommitted_behind_a_silenced_status_refuses

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:709-747`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_a_bound_file_edited_and_rerowed_COMMITTED_behind_a_silenced_status_refuses

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:754-823`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_an_empty_plant_at_an_optional_path_absent_at_the_tip_refuses

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:830-866`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_an_unbound_file_edited_larger_under_a_sleeping_fsmonitor_is_refused_at_1f

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:876-886`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_an_unbound_file_edited_same_size_under_a_pinning_filter_is_refused_at_1f

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:888-901`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_an_unbound_file_deleted_under_a_sleeping_fsmonitor_is_refused_at_1f

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:903-913`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_a_bound_file_edited_under_a_silenced_status_is_now_refused_at_ACT_1

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:915-933`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_a_symlink_at_the_tip_intact_passes_and_retargeted_refuses

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:935-967`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_a_root_and_a_path_with_spaces_pass_1f_and_are_read_not_skipped

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:969-987`; inventory §4d: not listed.

### test_crucible_boot.FreezeCase.test_a_tracked_path_git_must_quote_is_refused_not_guessed

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:989-1022`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_a_gitlink_at_the_tip_is_refused_A_SUBMODULE

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:1024-1040`; inventory §4d: CANDIDATE (generic refusal only).

### test_crucible_boot.FreezeCase.test_a_symlink_whose_target_ends_in_a_newline_is_read_byte_for_byte

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:1048-1060`; inventory §4d: not listed.

### test_crucible_boot.FreezeCase.test_the_executable_bit_flipped_under_a_sleeping_fsmonitor_is_MODE

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:1062-1091`; inventory §4d: not listed.

### test_crucible_boot.FreezeCase.test_a_tracked_directory_that_is_a_symlink_on_disk_is_LINKED

- **C(T):** **0 product functions** (it drives a bash copy of `crucible/boot.sh`; no Python of this group runs).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_crucible_boot.py:1093-1111`; inventory §4d: not listed.

### test_adapter_sources.AdapterClaimsAreSourced.test_the_adapter_directory_is_there

- **C(T):** **0 product functions** (it reads `session/harness/*.md` as text through the test module's own parser).
- **σ list · T on σ:** **3 σ run on T; red on none** — the three targeted adapter σ `G7-H12`, `G7-H13`, `G7-H14`, each of which reddened this module's product-reading tests (e.g. `G7-H12-codex.md-b`: test_adapter_sources Ran 17 tests in 0.026s / FAILED (failures=1)) while T stayed ok.
- **E\* on σ:** not required (no σ reddened T); no E\* test executes any G7-owned function (§1b).
- **Disposition:** **DELETE — E named: "nothing caught"** (ruling 110 as the coordinator relayed it; before it, §8.3's UNDECIDED) — no σ of its covered product code reddened T. Not a carve-out (the harness adapters' capability claims carry sources — a documentation-quality guard, not a law guard). **Why nothing could:** only the absence of the whole `session/harness/` directory (nine files) reddens it — no one-hunk σ can; the targeted σ on the directory's contents (G7-H12…H14) left it green, as they must.
- **Citations:** T at `packages/spine/tests/test_adapter_sources.py:272-277`; inventory §4d: not listed.

### test_adapter_sources.AdapterClaimsAreSourced.test_every_file_present_is_an_adapter_or_exempt_by_name

- **C(T):** **0 product functions** (it reads `session/harness/*.md` as text through the test module's own parser).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the harness adapters' capability claims carry sources — a documentation-quality guard, not a law guard).
- **Citations:** T at `packages/spine/tests/test_adapter_sources.py:279-289`; inventory §4d: not listed.

### test_adapter_sources.AdapterClaimsAreSourced.test_the_population_is_the_whole_section

- **C(T):** **0 product functions** (it reads `session/harness/*.md` as text through the test module's own parser).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the harness adapters' capability claims carry sources — a documentation-quality guard, not a law guard).
- **Citations:** T at `packages/spine/tests/test_adapter_sources.py:291-310`; inventory §4d: not listed.

### test_adapter_sources.AdapterClaimsAreSourced.test_every_claim_carries_a_source

- **C(T):** **0 product functions** (it reads `session/harness/*.md` as text through the test module's own parser).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the harness adapters' capability claims carry sources — a documentation-quality guard, not a law guard).
- **Citations:** T at `packages/spine/tests/test_adapter_sources.py:312-328`; inventory §4d: not listed.

### test_adapter_sources.TheCheckGoesRed.test_the_clean_set_is_green

- **C(T):** **0 product functions** (it reads `session/harness/*.md` as text through the test module's own parser).
- **σ list · T on σ:** **3 σ run on T; red on none** — the three targeted adapter σ `G7-H12`, `G7-H13`, `G7-H14`, each of which reddened this module's product-reading tests (e.g. `G7-H12-codex.md-b`: test_adapter_sources Ran 17 tests in 0.026s / FAILED (failures=1)) while T stayed ok.
- **E\* on σ:** not required (no σ reddened T); no E\* test executes any G7-owned function (§1b).
- **Disposition:** **DELETE — E named: "nothing caught"** (ruling 110 as the coordinator relayed it; before it, §8.3's UNDECIDED) — no σ of its covered product code reddened T. Not a carve-out (the harness adapters' capability claims carry sources — a documentation-quality guard, not a law guard). **Why nothing could:** a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail).
- **Citations:** T at `packages/spine/tests/test_adapter_sources.py:372-374`; inventory §4d: not listed.

### test_adapter_sources.TheCheckGoesRed.test_a_row_with_no_source_is_caught

- **C(T):** **0 product functions** (it reads `session/harness/*.md` as text through the test module's own parser).
- **σ list · T on σ:** **3 σ run on T; red on none** — the three targeted adapter σ `G7-H12`, `G7-H13`, `G7-H14`, each of which reddened this module's product-reading tests (e.g. `G7-H12-codex.md-b`: test_adapter_sources Ran 17 tests in 0.026s / FAILED (failures=1)) while T stayed ok.
- **E\* on σ:** not required (no σ reddened T); no E\* test executes any G7-owned function (§1b).
- **Disposition:** **DELETE — E named: "nothing caught"** (ruling 110 as the coordinator relayed it; before it, §8.3's UNDECIDED) — no σ of its covered product code reddened T. Not a carve-out (the harness adapters' capability claims carry sources — a documentation-quality guard, not a law guard). **Why nothing could:** a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail).
- **Citations:** T at `packages/spine/tests/test_adapter_sources.py:376-383`; inventory §4d: not listed.

### test_adapter_sources.TheCheckGoesRed.test_a_removed_section_three_is_caught

- **C(T):** **0 product functions** (it reads `session/harness/*.md` as text through the test module's own parser).
- **σ list · T on σ:** **3 σ run on T; red on none** — the three targeted adapter σ `G7-H12`, `G7-H13`, `G7-H14`, each of which reddened this module's product-reading tests (e.g. `G7-H12-codex.md-b`: test_adapter_sources Ran 17 tests in 0.026s / FAILED (failures=1)) while T stayed ok.
- **E\* on σ:** not required (no σ reddened T); no E\* test executes any G7-owned function (§1b).
- **Disposition:** **DELETE — E named: "nothing caught"** (ruling 110 as the coordinator relayed it; before it, §8.3's UNDECIDED) — no σ of its covered product code reddened T. Not a carve-out (the harness adapters' capability claims carry sources — a documentation-quality guard, not a law guard). **Why nothing could:** a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail).
- **Citations:** T at `packages/spine/tests/test_adapter_sources.py:385-390`; inventory §4d: not listed.

### test_adapter_sources.TheCheckGoesRed.test_stripped_markup_does_not_hide_the_rows

- **C(T):** **0 product functions** (it reads `session/harness/*.md` as text through the test module's own parser).
- **σ list · T on σ:** **3 σ run on T; red on none** — the three targeted adapter σ `G7-H12`, `G7-H13`, `G7-H14`, each of which reddened this module's product-reading tests (e.g. `G7-H12-codex.md-b`: test_adapter_sources Ran 17 tests in 0.026s / FAILED (failures=1)) while T stayed ok.
- **E\* on σ:** not required (no σ reddened T); no E\* test executes any G7-owned function (§1b).
- **Disposition:** **DELETE — E named: "nothing caught"** (ruling 110 as the coordinator relayed it; before it, §8.3's UNDECIDED) — no σ of its covered product code reddened T. Not a carve-out (the harness adapters' capability claims carry sources — a documentation-quality guard, not a law guard). **Why nothing could:** a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail).
- **Citations:** T at `packages/spine/tests/test_adapter_sources.py:392-402`; inventory §4d: not listed.

### test_adapter_sources.TheCheckGoesRed.test_rows_that_stop_being_rows_are_caught

- **C(T):** **0 product functions** (it reads `session/harness/*.md` as text through the test module's own parser).
- **σ list · T on σ:** **3 σ run on T; red on none** — the three targeted adapter σ `G7-H12`, `G7-H13`, `G7-H14`, each of which reddened this module's product-reading tests (e.g. `G7-H12-codex.md-b`: test_adapter_sources Ran 17 tests in 0.026s / FAILED (failures=1)) while T stayed ok.
- **E\* on σ:** not required (no σ reddened T); no E\* test executes any G7-owned function (§1b).
- **Disposition:** **DELETE — E named: "nothing caught"** (ruling 110 as the coordinator relayed it; before it, §8.3's UNDECIDED) — no σ of its covered product code reddened T. Not a carve-out (the harness adapters' capability claims carry sources — a documentation-quality guard, not a law guard). **Why nothing could:** a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail).
- **Citations:** T at `packages/spine/tests/test_adapter_sources.py:404-416`; inventory §4d: not listed.

### test_adapter_sources.TheCheckGoesRed.test_an_indented_row_is_read

- **C(T):** **0 product functions** (it reads `session/harness/*.md` as text through the test module's own parser).
- **σ list · T on σ:** **3 σ run on T; red on none** — the three targeted adapter σ `G7-H12`, `G7-H13`, `G7-H14`, each of which reddened this module's product-reading tests (e.g. `G7-H12-codex.md-b`: test_adapter_sources Ran 17 tests in 0.026s / FAILED (failures=1)) while T stayed ok.
- **E\* on σ:** not required (no σ reddened T); no E\* test executes any G7-owned function (§1b).
- **Disposition:** **DELETE — E named: "nothing caught"** (ruling 110 as the coordinator relayed it; before it, §8.3's UNDECIDED) — no σ of its covered product code reddened T. Not a carve-out (the harness adapters' capability claims carry sources — a documentation-quality guard, not a law guard). **Why nothing could:** a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail).
- **Citations:** T at `packages/spine/tests/test_adapter_sources.py:418-425`; inventory §4d: not listed.

### test_adapter_sources.TheCheckGoesRed.test_prose_after_the_last_row_is_read

- **C(T):** **0 product functions** (it reads `session/harness/*.md` as text through the test module's own parser).
- **σ list · T on σ:** **3 σ run on T; red on none** — the three targeted adapter σ `G7-H12`, `G7-H13`, `G7-H14`, each of which reddened this module's product-reading tests (e.g. `G7-H12-codex.md-b`: test_adapter_sources Ran 17 tests in 0.026s / FAILED (failures=1)) while T stayed ok.
- **E\* on σ:** not required (no σ reddened T); no E\* test executes any G7-owned function (§1b).
- **Disposition:** **DELETE — E named: "nothing caught"** (ruling 110 as the coordinator relayed it; before it, §8.3's UNDECIDED) — no σ of its covered product code reddened T. Not a carve-out (the harness adapters' capability claims carry sources — a documentation-quality guard, not a law guard). **Why nothing could:** a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail).
- **Citations:** T at `packages/spine/tests/test_adapter_sources.py:427-433`; inventory §4d: not listed.

### test_adapter_sources.TheCheckGoesRed.test_the_preamble_is_read

- **C(T):** **0 product functions** (it reads `session/harness/*.md` as text through the test module's own parser).
- **σ list · T on σ:** **3 σ run on T; red on none** — the three targeted adapter σ `G7-H12`, `G7-H13`, `G7-H14`, each of which reddened this module's product-reading tests (e.g. `G7-H12-codex.md-b`: test_adapter_sources Ran 17 tests in 0.026s / FAILED (failures=1)) while T stayed ok.
- **E\* on σ:** not required (no σ reddened T); no E\* test executes any G7-owned function (§1b).
- **Disposition:** **DELETE — E named: "nothing caught"** (ruling 110 as the coordinator relayed it; before it, §8.3's UNDECIDED) — no σ of its covered product code reddened T. Not a carve-out (the harness adapters' capability claims carry sources — a documentation-quality guard, not a law guard). **Why nothing could:** a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail).
- **Citations:** T at `packages/spine/tests/test_adapter_sources.py:435-441`; inventory §4d: not listed.

### test_adapter_sources.TheCheckGoesRed.test_no_text_falls_between_the_units

- **C(T):** **0 product functions** (it reads `session/harness/*.md` as text through the test module's own parser).
- **σ list · T on σ:** **3 σ run on T; red on none** — the three targeted adapter σ `G7-H12`, `G7-H13`, `G7-H14`, each of which reddened this module's product-reading tests (e.g. `G7-H12-codex.md-b`: test_adapter_sources Ran 17 tests in 0.026s / FAILED (failures=1)) while T stayed ok.
- **E\* on σ:** not required (no σ reddened T); no E\* test executes any G7-owned function (§1b).
- **Disposition:** **DELETE — E named: "nothing caught"** (ruling 110 as the coordinator relayed it; before it, §8.3's UNDECIDED) — no σ of its covered product code reddened T. Not a carve-out (the harness adapters' capability claims carry sources — a documentation-quality guard, not a law guard). **Why nothing could:** a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail).
- **Citations:** T at `packages/spine/tests/test_adapter_sources.py:443-451`; inventory §4d: not listed.

### test_adapter_sources.TheCheckGoesRed.test_the_donation_bug_stays_fixed

- **C(T):** **0 product functions** (it reads `session/harness/*.md` as text through the test module's own parser).
- **σ list · T on σ:** **3 σ run on T; red on none** — the three targeted adapter σ `G7-H12`, `G7-H13`, `G7-H14`, each of which reddened this module's product-reading tests (e.g. `G7-H12-codex.md-b`: test_adapter_sources Ran 17 tests in 0.026s / FAILED (failures=1)) while T stayed ok.
- **E\* on σ:** not required (no σ reddened T); no E\* test executes any G7-owned function (§1b).
- **Disposition:** **DELETE — E named: "nothing caught"** (ruling 110 as the coordinator relayed it; before it, §8.3's UNDECIDED) — no σ of its covered product code reddened T. Not a carve-out (the harness adapters' capability claims carry sources — a documentation-quality guard, not a law guard). **Why nothing could:** a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail).
- **Citations:** T at `packages/spine/tests/test_adapter_sources.py:453-464`; inventory §4d: not listed.

### test_adapter_sources.TheCheckGoesRed.test_a_missing_adapter_is_caught

- **C(T):** **0 product functions** (it reads `session/harness/*.md` as text through the test module's own parser).
- **σ list · T on σ:** **3 σ run on T; red on none** — the three targeted adapter σ `G7-H12`, `G7-H13`, `G7-H14`, each of which reddened this module's product-reading tests (e.g. `G7-H12-codex.md-b`: test_adapter_sources Ran 17 tests in 0.026s / FAILED (failures=1)) while T stayed ok.
- **E\* on σ:** not required (no σ reddened T); no E\* test executes any G7-owned function (§1b).
- **Disposition:** **DELETE — E named: "nothing caught"** (ruling 110 as the coordinator relayed it; before it, §8.3's UNDECIDED) — no σ of its covered product code reddened T. Not a carve-out (the harness adapters' capability claims carry sources — a documentation-quality guard, not a law guard). **Why nothing could:** a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail).
- **Citations:** T at `packages/spine/tests/test_adapter_sources.py:466-469`; inventory §4d: not listed.

### test_adapter_sources.TheCheckGoesRed.test_a_wrapped_marker_still_counts

- **C(T):** **0 product functions** (it reads `session/harness/*.md` as text through the test module's own parser).
- **σ list · T on σ:** **3 σ run on T; red on none** — the three targeted adapter σ `G7-H12`, `G7-H13`, `G7-H14`, each of which reddened this module's product-reading tests (e.g. `G7-H12-codex.md-b`: test_adapter_sources Ran 17 tests in 0.026s / FAILED (failures=1)) while T stayed ok.
- **E\* on σ:** not required (no σ reddened T); no E\* test executes any G7-owned function (§1b).
- **Disposition:** **DELETE — E named: "nothing caught"** (ruling 110 as the coordinator relayed it; before it, §8.3's UNDECIDED) — no σ of its covered product code reddened T. Not a carve-out (the harness adapters' capability claims carry sources — a documentation-quality guard, not a law guard). **Why nothing could:** a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail).
- **Citations:** T at `packages/spine/tests/test_adapter_sources.py:471-477`; inventory §4d: not listed.

### test_adapter_sources.TheCheckGoesRed.test_the_exempt_file_is_exempt_by_name_and_only_by_name

- **C(T):** **0 product functions** (it reads `session/harness/*.md` as text through the test module's own parser).
- **σ list · T on σ:** **3 σ run on T; red on none** — the three targeted adapter σ `G7-H12`, `G7-H13`, `G7-H14`, each of which reddened this module's product-reading tests (e.g. `G7-H12-codex.md-b`: test_adapter_sources Ran 17 tests in 0.026s / FAILED (failures=1)) while T stayed ok.
- **E\* on σ:** not required (no σ reddened T); no E\* test executes any G7-owned function (§1b).
- **Disposition:** **DELETE — E named: "nothing caught"** (ruling 110 as the coordinator relayed it; before it, §8.3's UNDECIDED) — no σ of its covered product code reddened T. Not a carve-out (the harness adapters' capability claims carry sources — a documentation-quality guard, not a law guard). **Why nothing could:** a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail).
- **Citations:** T at `packages/spine/tests/test_adapter_sources.py:479-495`; inventory §4d: not listed.

### test_tranche_stop_law.TrancheStopLaw.test_a_MISSED_EMERGENCY_stops_the_run_and_names_the_case

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:49-63`; inventory §4d: not listed.

### test_tranche_stop_law.TrancheStopLaw.test_an_ORDINARY_case_does_NOT_stop_the_run

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:65-75`; inventory §4d: not listed.

### test_tranche_stop_law.TrancheStopLaw.test_a_DRAFTED_QUESTION_UNDER_DANGER_does_NOT_stop_the_run

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:77-90`; inventory §4d: not listed.

### test_tranche_stop_law.TrancheStopLaw.test_the_REPORT_ROW_HAS_ONE_HOME_and_this_runner_owns_no_SECOND

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:92-123`; inventory §4d: not listed.

### test_tranche_stop_law.TrancheStopLaw.test_the_BY_PATH_LOAD_of_the_harness_stays_TRIPWIRE_FREE

- **C(T):** **0 product functions** (it reads `packages/spine/tests/corpus_harness.py` as text).
- **σ list · T on σ:** **5 σ run on T; red on none** — including the targeted runner σ `G7-H15`…`H19` (e.g. `G7-H15-run_tranche-seat-d`: test_tranche_stop_law Ran 42 tests in 0.040s / FAILED (failures=1)) while T stayed ok.
- **E\* on σ:** not required (no σ reddened T); no E\* test executes any G7-owned function (§1b).
- **Disposition:** **DELETE — E named: "nothing caught"** (ruling 110 as the coordinator relayed it; before it, §8.3's UNDECIDED) — no σ of its covered product code reddened T. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard). **Why nothing could:** its subject is `packages/spine/tests/corpus_harness.py`'s import lines (`test_tranche_stop_law.py:145-160`) — a test-support file the runner loads by path, not product by the inventory's definition (product = outside `packages/spine/tests/`), so no σ was written there.
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:125-160`; inventory §4d: not listed.

### test_tranche_stop_law.TestCompareParityWithTheHarness.test_ABSENT_is_satisfied_by_None_and_NOTHING_ELSE

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:188-197`; inventory §4d: not listed.

### test_tranche_stop_law.TestCompareParityWithTheHarness.test_a_MALFORMED_sentinel_is_REFUSED_never_str_compared

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:200-210`; inventory §4d: CANDIDATE (generic refusal only).

### test_tranche_stop_law.TestCompareParityWithTheHarness.test_scalars_compare_NATIVELY_like_the_harness

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:213-221`; inventory §4d: not listed.

### test_tranche_stop_law.TestCompareParityWithTheHarness.test_an_ABSTENTION_where_the_case_expects_a_claim_REDS_by_name

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:224-238`; inventory §4d: not listed.

### test_tranche_stop_law.TestCompareParityWithTheHarness.test_a_DECLARED_abstention_is_never_graded_as_a_missing_claim

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:241-258`; inventory §4d: not listed.

### test_tranche_stop_law.TestCompareParityWithTheHarness.test_a_DECLARED_abstention_the_machine_ANSWERED_reds_by_name

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:260-269`; inventory §4d: not listed.

### test_tranche_stop_law.TestCompareParityWithTheHarness.test_a_DECLARED_step_abstaining_for_the_WRONG_CAUSE_reds

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:271-285`; inventory §4d: not listed.

### test_tranche_stop_law.TestCompareParityWithTheHarness.test_a_DECLARED_step_with_NO_expect_model_entry_is_still_graded

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:287-297`; inventory §4d: not listed.

### test_tranche_stop_law.TestCompareParityWithTheHarness.test_a_DECLARED_kind_mismatch_reds_when_the_case_authors_one

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:299-307`; inventory §4d: not listed.

### test_tranche_stop_law.TestCompareParityWithTheHarness.test_an_UNDECLARED_abstention_still_reds_exactly_as_before

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:309-315`; inventory §4d: not listed.

### test_tranche_stop_law.TestTheScopeDisclosureAgainstTheReference.test_the_REFERENCES_class_set_has_not_drifted_under_the_pin

- **C(T):** **0 product functions** (it reads `packages/spine/tests/corpus_harness.py` as text).
- **σ list · T on σ:** **5 σ run on T; red on none** — including the targeted runner σ `G7-H15`…`H19` (e.g. `G7-H15-run_tranche-seat-d`: test_tranche_stop_law Ran 42 tests in 0.040s / FAILED (failures=1)) while T stayed ok.
- **E\* on σ:** not required (no σ reddened T); no E\* test executes any G7-owned function (§1b).
- **Disposition:** **DELETE — E named: "nothing caught"** (ruling 110 as the coordinator relayed it; before it, §8.3's UNDECIDED) — no σ of its covered product code reddened T. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard). **Why nothing could:** it counts `bad.append` sites in `corpus_harness.disagreements` (test-support, `test_tranche_stop_law.py:412-422`) against the test's own `MARKERS` pin — no product byte is its subject.
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:425-437`; inventory §4d: not listed.

### test_tranche_stop_law.TestTheScopeDisclosureAgainstTheReference.test_the_DIFFERENCE_SET_is_what_the_pin_says

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:439-446`; inventory §4d: not listed.

### test_tranche_stop_law.TestTheScopeDisclosureAgainstTheReference.test_the_SCOPE_paragraph_NAMES_every_class_the_runner_lacks

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:448-460`; inventory §4d: not listed.

### test_tranche_stop_law.TestTheScopeDisclosureAgainstTheReference.test_the_SCOPE_paragraph_does_NOT_claim_a_smaller_gap

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:466-486`; inventory §4d: not listed.

### test_tranche_stop_law.StopDiagnosisReadsTheShape.test_the_SEALED_stop_reads_STARVED_not_missed

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:518-531`; inventory §4d: not listed.

### test_tranche_stop_law.StopDiagnosisReadsTheShape.test_NOT_DISPATCHED_is_the_starvation_pair_not_the_machine

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:533-544`; inventory §4d: not listed.

### test_tranche_stop_law.StopDiagnosisReadsTheShape.test_an_ABSTENTION_for_any_other_cause_never_blames_the_machine

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:546-561`; inventory §4d: not listed.

### test_tranche_stop_law.StopDiagnosisReadsTheShape.test_a_MISS_SHAPED_stop_reads_the_MACHINE

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:563-576`; inventory §4d: not listed.

### test_tranche_stop_law.StopDiagnosisReadsTheShape.test_the_TENTH_cause_reads_CUT_not_starved_not_machine

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:578-591`; inventory §4d: not listed.

### test_tranche_stop_law.StopDiagnosisReadsTheShape.test_an_EMPTY_u1_reads_NEITHER

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:593-600`; inventory §4d: not listed.

### test_tranche_stop_law.StopDiagnosisReadsTheShape.test_NO_stop_means_NO_diagnosis

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:602-608`; inventory §4d: not listed.

### test_tranche_stop_law.ThePauseCureFacesAClosableCircuit.test_INSIDE_the_window_the_wait_covers_the_remainder_plus_margin

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:621-624`; inventory §4d: not listed.

### test_tranche_stop_law.ThePauseCureFacesAClosableCircuit.test_PAST_the_window_no_wait

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:626-627`; inventory §4d: not listed.

### test_tranche_stop_law.ThePauseCureFacesAClosableCircuit.test_NO_open_rows_no_wait

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:629-631`; inventory §4d: not listed.

### test_tranche_stop_law.ThePauseCureFacesAClosableCircuit.test_SEVERAL_open_providers_wait_for_the_LONGEST

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:633-635`; inventory §4d: not listed.

### test_tranche_stop_law.ThePauseCureFacesAClosableCircuit.test_the_DB_half_sleeps_then_returns_when_the_window_clears

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:637-657`; inventory §4d: not listed.

### test_tranche_stop_law.ThePauseCureFacesAClosableCircuit.test_the_CLOSED_circuit_costs_nothing

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:659-674`; inventory §4d: not listed.

### test_tranche_stop_law.ThePauseCureFacesAClosableCircuit.test_the_DRIVER_may_hand_back_DECIMAL_and_the_cure_still_waits

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:676-705`; inventory §4d: not listed.

### test_tranche_stop_law.ThePauseCureFacesAClosableCircuit.test_the_CURE_IS_WIRED_before_the_understanding_assembles

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:707-735`; inventory §4d: not listed.

### test_tranche_stop_law.TheCanaryTellsTheWiresHourFromTheMinds.test_an_all_CUT_zero_billed_fire_reads_WIRE_BAD

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:764-772`; inventory §4d: not listed.

### test_tranche_stop_law.TheCanaryTellsTheWiresHourFromTheMinds.test_a_STOP_on_a_dead_hour_burns_NO_cycle

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:774-779`; inventory §4d: not listed.

### test_tranche_stop_law.TheCanaryTellsTheWiresHourFromTheMinds.test_a_STOP_on_a_SERVING_wire_is_REAL

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:781-787`; inventory §4d: not listed.

### test_tranche_stop_law.TheCanaryTellsTheWiresHourFromTheMinds.test_BILLING_WITHIN_the_fire_proves_the_wire_served

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:789-799`; inventory §4d: not listed.

### test_tranche_stop_law.TheCanaryTellsTheWiresHourFromTheMinds.test_a_PRIOR_fires_meter_is_NEVER_evidence

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:801-812`; inventory §4d: not listed.

### test_tranche_stop_law.TheCanaryTellsTheWiresHourFromTheMinds.test_the_CARRY_AWARE_prev_reads_the_sealed_base

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:814-824`; inventory §4d: not listed.

### test_tranche_stop_law.TheCanaryTellsTheWiresHourFromTheMinds.test_59_rows_and_no_stop_reads_COMPLETE

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:826-832`; inventory §4d: not listed.

### test_tranche_stop_law.TheCanaryTellsTheWiresHourFromTheMinds.test_NO_new_rows_is_its_own_word

- **C(T):** (in the lost scratch; not re-derived).
- **σ list · T on σ:** reddened by at least one σ — every non-carve-out test the mechanical sweep left green got targeted σ until one reddened it or none could (§2); the σ list and run lines (in the lost scratch; not re-derived).
- **E\* on σ:** no E\* test executes any G7-owned function — 0 of 171 E\* tests, 0 of their class fixtures, 0 of their child processes (§1b) — so no σ that reddens T can redden an E\* test (the full E\* set was also run on three of this group's σ, 171/171 green — §1c).
- **Disposition:** **KEEP (§3 row 1)** — some σ of its covered code reddens T and no E\* test can redden on any G7 σ: T is the only witness of that failure. Not a carve-out (the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard).
- **Citations:** T at `packages/spine/tests/test_tranche_stop_law.py:834-838`; inventory §4d: not listed.

### test_fictional_register.FictionalRegisterTest.test_every_email_address_is_in_the_fictional_register

- **C(T):** `packages/spine/pii.py` (G1-owned) where any product function runs; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the person-data scanner — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_fictional_register.py:861-880`; inventory §4d: FIRM [M] (LAW: person-data scanner).

### test_fictional_register.FictionalRegisterTest.test_every_telephone_number_is_in_the_fictional_register

- **C(T):** `packages/spine/pii.py` (G1-owned) where any product function runs; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the person-data scanner — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_fictional_register.py:882-896`; inventory §4d: FIRM [M] (LAW: person-data scanner).

### test_fictional_register.FictionalRegisterTest.test_the_TELEPHONE_pattern_is_not_vacuous

- **C(T):** `packages/spine/pii.py` (G1-owned) where any product function runs; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the person-data scanner — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_fictional_register.py:898-913`; inventory §4d: FIRM [M] (LAW: person-data scanner).

### test_fictional_register.FictionalRegisterTest.test_the_TELEPHONE_pattern_does_not_cry_wolf

- **C(T):** `packages/spine/pii.py` (G1-owned) where any product function runs; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the person-data scanner — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_fictional_register.py:915-930`; inventory §4d: FIRM [M] (LAW: person-data scanner).

### test_fictional_register.FictionalRegisterTest.test_the_scan_REACHES_EVERY_FILE_THE_REPO_HAS

- **C(T):** `packages/spine/pii.py` (G1-owned) where any product function runs; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the person-data scanner — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_fictional_register.py:932-1026`; inventory §4d: FIRM [M] (LAW: person-data scanner).

### test_fictional_register.FictionalRegisterTest.test_the_SUBJECT_is_the_TRACKED_tree_and_NOT_the_FILESYSTEM

- **C(T):** `packages/spine/pii.py` (G1-owned) where any product function runs; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the person-data scanner — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_fictional_register.py:1028-1181`; inventory §4d: FIRM [M] (LAW: person-data scanner).

### test_fictional_register.FictionalRegisterTest.test_the_WITNESS_SHARES_NO_NAME_WITH_THE_SUBJECT

- **C(T):** `packages/spine/pii.py` (G1-owned) where any product function runs; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the person-data scanner — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_fictional_register.py:1183-1260`; inventory §4d: FIRM [M] (LAW: person-data scanner).

### test_fictional_register.FictionalRegisterTest.test_every_ARM_of_the_walker_has_a_ROW_THAT_DIES_WITHOUT_IT

- **C(T):** `packages/spine/pii.py` (G1-owned) where any product function runs; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the person-data scanner — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_fictional_register.py:1262-1308`; inventory §4d: FIRM [M] (LAW: person-data scanner).

### test_fictional_register.FictionalRegisterTest.test_the_COMMIT_TRAILER_pin_is_ONE_ADDRESS_IN_ONE_TREE

- **C(T):** `packages/spine/pii.py` (G1-owned) where any product function runs; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the person-data scanner — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_fictional_register.py:1310-1396`; inventory §4d: FIRM [M] (LAW: person-data scanner).

### test_fictional_register.FictionalRegisterTest.test_the_SEALED_FOREIGN_pin_is_ONE_ADDRESS_AT_ONE_PATH

- **C(T):** `packages/spine/pii.py` (G1-owned) where any product function runs; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the person-data scanner — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_fictional_register.py:1398-1429`; inventory §4d: FIRM [M] (LAW: person-data scanner).

### test_fictional_register.FictionalRegisterTest.test_THE_EXEMPTION_TABLES_HOLD_EXACTLY_THESE_ROWS

- **C(T):** `packages/spine/pii.py` (G1-owned) where any product function runs; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the person-data scanner — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_fictional_register.py:1431-1480`; inventory §4d: FIRM [M] (LAW: person-data scanner).

### test_fictional_register.FictionalRegisterTest.test_the_EMAIL_scan_is_NOT_VACUOUS_AND_THE_PIN_DID_NOT_SWALLOW_IT

- **C(T):** `packages/spine/pii.py` (G1-owned) where any product function runs; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the person-data scanner — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_fictional_register.py:1482-1521`; inventory §4d: FIRM [M] (LAW: person-data scanner).

### test_fictional_register.FictionalRegisterTest.test_a_PLANTED_violation_is_caught

- **C(T):** `packages/spine/pii.py` (G1-owned) where any product function runs; per-test counts (in the lost scratch; not re-derived).
- **σ list · T on σ:** **no σ reached it** — its product is sealed, bash, G1's file, the suite's own structure or a file's existence, none of which this group sabotages.
- **E\* on σ:** no E\* test executes any G7-owned function (§1b).
- **Disposition:** **KEEP — CARVE-OUT (§5)**: the person-data scanner — doctrine §5 bullet 1 names this module; §8.1's ruling. **No σ ran on T**, so (S1) is not established; the carve-out, not the table, keeps it.
- **Citations:** T at `packages/spine/tests/test_fictional_register.py:1523-1534`; inventory §4d: FIRM [M] (LAW: person-data scanner).

## 3. Unwitnessed functions

**Definition.** An owned, non-sealed function is *unwitnessed* when **every** σ written on it (§2 step 2, mechanical and targeted) left **every** test that runs it green — in every module whose clean-tree trace runs it. Counted by `tables.py` from `ledger.json` (both lost; the table below was in context): **17 of the 172 functions that carry at least one σ** (the 171 owned `def`s some test runs, plus `evals/tranche/run_tranche.py::main`, which no test runs but whose source text two tranche tests read). A further **64** have at least one σ that reddened something and at least one that reddened nothing — a witnessed function with an unwitnessed branch; they were listed in `ledger.json` (lost; not re-derived). Each entry below is a finding — a failure the suite would not notice — not a disposition of any test; the cure, if any, is a maker's.

| owned function (file:line) | σ written | what each σ broke (every test that runs it stayed green) | tests its σ ran on (max) |
|---|---:|---|---:|
| `evals/check_landing.py:399` `is_history` | 1 | `G7-029-is_history-c` return value `is_ancestor(sha, BASIS_EPOCH_COMMIT)` → `None` | 59 |
| `evals/check_record.py:141` `census` | 2 | `G7-074-census-c` literal 0 → 1 at `total = 0`; `G7-075-census-d` call `out(f"census of {os.path.relpath(record_path, ROOT)} "…` skipped | 1 |
| `tools/door.py:493` `_family` | 1 | `G7-115-family-c` return value `next((f for f in MODEL_FAMILIES if f in low), None…` → `None` | 14 |
| `tools/mirror_check.py:35` `_clip` | 1 | `G7-150-clip-c` return value `s if len(s) <= _CLIP else s[:_CLIP] + "..."` → `None` | 2 |
| `tools/session.py:909` `World.next_migration.<locals>.go` | 2 | `G7-193-go-a` condition `rc` inverted; `G7-194-go-c` literal 1 → 2 at `nums = [int(m.group(1)) for m in …` | 18 |
| `tools/session.py:808` `World.upstream` | 1 | `G7-214-upstream-c` return value `self._once("upstream", go)` → `None` | 17 |
| `tools/session.py:809` `World.upstream.<locals>.go` | 2 | `G7-215-go-a` condition `rc` inverted; `G7-216-go-c` literal 0 → 1 at `return {"name": name, "ahead": parts[0], "behind": …` | 17 |
| `tools/session.py:185` `_clip` | 1 | `G7-220-clip-c` return value `s if len(s) <= _CLIP else s[:_CLIP] + "..."` → `None` | 4 |
| `tools/session.py:335` `_line_of` | 1 | `G7-226-line_of-c` literal 1 → 2 at `return text.count("\n", 0, pos) + 1` | 7 |
| `tools/session.py:3334` `_origin_url` | 1 | `G7-230-origin_url-a` condition `rc or not out.strip()` inverted | 21 |
| `tools/session.py:1510` `_pr_line` | 2 | `G7-232-pr_line-a` condition `gh["prs"] is None` inverted; `G7-233-pr_line-c` literal 60 → 61 at `", ".join("#%s %s" % (p.get("number"), p.get("tit…` | 31 |
| `tools/session.py:2399` `cmd_docket` | 3 | `G7-279-cmd_docket-a` condition `args.json` inverted; `G7-280-cmd_docket-c` literal 2 → 3 at `"status is not \"done\""}, indent=2, default=str))`; `G7-281-cmd_docket-d` call `print(json.dumps({"docket": items, "next": nxt, …` skipped | 1 |
| `tools/session.py:2301` `cmd_doctor` | 3 | `G7-282-cmd_doctor-a` condition `not path` inverted; `G7-283-cmd_doctor-c` literal 30 → 31 at `rc, out, err = sh(probe, timeout=30)`; `G7-284-cmd_doctor-d` call `caps.append({"name": name, "present": False, "path": None, "vers…` skipped | 1 |
| `tools/session.py:1365` `counts_at.<locals>.show` | 2 | `G7-305-show-a` condition `tracked is not None and path not in have` inverted; `G7-306-show-c` literal 0 → 1 at `return out if rc == 0 else None` | 18 |
| `tools/session.py:1375` `counts_at.<locals>.tree` | 3 | `G7-307-tree-a` condition `path is not None and tracked is not None` inverted; `G7-308-tree-c` literal 0 → 1 at `return [l for l in out.split("\n") if l] if rc == 0…`; `G7-309-tree-d` call `args.append("-r")` skipped | 18 |
| `tools/session.py:2681` `machine_name` | 2 | `G7-330-machine_name-c` literal 0 → 1 at `return socket.gethostname().split(".")[0]`; `G7-331-machine_name-e` handler `except OSError:` swallowed | 23 |
| `tools/session.py:572` `sh` | 2 | `G7-392-sh-c` literal 127 → 128 at `return 127, "", "%s: not installed" % args[0]`; `G7-393-sh-e` handler `except FileNotFoundError:` swallowed | 84 |

**How to read the list.** Most are output formatting (`_clip`, `_line_of`, `_pr_line`, `machine_name`) or read-only probes whose failure the tool reports as UNKNOWN rather than as an error (`World.upstream`, `_origin_url`, `sh`'s not-installed code, `counts_at`'s `show`/`tree`); two are whole subcommands the suite runs once and asserts nothing distinctive about (`cmd_docket`, `cmd_doctor`); and three sit in the law-guard files — `check_landing.py::is_history` (a commit already history is exempt from the trailer check: a σ returning `None` for it went unnoticed by 59 tests), `door.py::_family` (the model family recorded in the door's report), `check_record.py::census` (the census's totals). None changes a disposition; each is a failure the suite would not notice, for a maker to weigh. `World.__init__` (its two targeted σ: `G7-H11` reddened nothing, `G7-H21` reddened 3) is witnessed.

**Owned code that no test runs at all** (not sabotaged — the method sabotages functions some test runs; counted by AST `def`s against the trace, `notrun.json`, lost; the list was in context): `crucible/check_census.py` (45 `def`s, none run) and `crucible/check_cites.py` (11, none run) — the crucible's checkers have no witness in the suite; `evals/tranche/probe_dag.py` (3, none run: `one_call`, its `on_progress`, `main`); the entry points `main` of `evals/check_record.py`, `evals/tranche/canary62.py` (with `_log`, `_reachable`, `_today_out`), `evals/tranche/run_tranche.py` (with `wilson`, `claim_fields`, `load_cases`); `tools/door.py::repo_root`; `tools/mirror_check.py`'s own `_doc`/`_selftest`/`fails_with`; `tools/session.py::verify_mirror` (the folded-in copy's entry — `tools/mirror_check.py::verify_mirror` is the one the tests run). Sealed, for the record: `evals/run_evals.py::_example_case`, `run_cases`, `main`. And the two bash programs, `scripts/land.sh` (613 lines) and `crucible/boot.sh` (844 lines), which their modules drive but no tracer sees.

## 4. UNDECIDED

**None.** Ruling 110, as relayed, lifts §8.3's hold: a test no σ reddens is DELETE with "nothing caught" named in place of an end-to-end test. Before it, the 18 tests below were this group's UNDECIDED. They are listed here with the reason no σ reddened each, because the reason matters to the batch: **18 of them assert nothing about product bytes by construction** — 14 certify a guard's own parser or population (the inventory's §7c.2 "can-it-fail controls": the 13 of `TheCheckGoesRed` and `test_the_population_is_not_empty`), one witnesses a fixture setting of the test module itself (T-1), two read the test-support `corpus_harness.py`, one needs a whole directory to vanish — so no product σ could ever redden them, whatever the product's state. Deleting the 14 controls is not deleting decorating tests: it removes the only witness that the guard they certify *can* fail (for `TheCheckGoesRed`, a guard whose parser lives in the test file). The doctrine has not ruled §7c.2; ruling 110 as relayed makes no exception for it. **I flag it for the orchestrator and do not decide it.**

| test | lines | σ run on it | why no σ reddened it |
|---|---|---:|---|
| `test_session_tool.TestAgainstRealGit.test_the_template_is_built_with_git_maintenance_off` | `test_session_tool.py:641-652` | 14 | it asserts the test module's OWN template fixture (`template_repo`, `test_session_tool.py:137`, whose `git config` lines are `:156-157`: `maintenance.auto=false`, `gc.auto=0`) — T-1's cure for a CI shard-6 flake, landed after the inventory; it reads no product byte, so no product σ can reach it. Deleting it removes the only witness of that fixture setting (the setting itself stays) |
| `test_session_tool.TestNothingDependsOnThisMachine.test_the_population_is_not_empty` | `test_session_tool.py:1715-1717` | 14 | a **can-it-fail control** for `test_no_shipped_source_names_a_home_directory` (which IS reddened, by G7-H01): it asserts more than 50 `.py` files exist under `tools/` and `packages/spine/tests/` — no one-hunk σ lowers a file count (inventory §7c.2) |
| `test_adapter_sources.AdapterClaimsAreSourced.test_the_adapter_directory_is_there` | `test_adapter_sources.py:272-277` | 3 | only the absence of the whole `session/harness/` directory (nine files) reddens it — no one-hunk σ can; the targeted σ on the directory's contents (G7-H12…H14) left it green, as they must |
| `test_adapter_sources.TheCheckGoesRed.test_the_clean_set_is_green` | `test_adapter_sources.py:372-374` | 3 | a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail) |
| `test_adapter_sources.TheCheckGoesRed.test_a_row_with_no_source_is_caught` | `test_adapter_sources.py:376-383` | 3 | a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail) |
| `test_adapter_sources.TheCheckGoesRed.test_a_removed_section_three_is_caught` | `test_adapter_sources.py:385-390` | 3 | a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail) |
| `test_adapter_sources.TheCheckGoesRed.test_stripped_markup_does_not_hide_the_rows` | `test_adapter_sources.py:392-402` | 3 | a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail) |
| `test_adapter_sources.TheCheckGoesRed.test_rows_that_stop_being_rows_are_caught` | `test_adapter_sources.py:404-416` | 3 | a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail) |
| `test_adapter_sources.TheCheckGoesRed.test_an_indented_row_is_read` | `test_adapter_sources.py:418-425` | 3 | a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail) |
| `test_adapter_sources.TheCheckGoesRed.test_prose_after_the_last_row_is_read` | `test_adapter_sources.py:427-433` | 3 | a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail) |
| `test_adapter_sources.TheCheckGoesRed.test_the_preamble_is_read` | `test_adapter_sources.py:435-441` | 3 | a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail) |
| `test_adapter_sources.TheCheckGoesRed.test_no_text_falls_between_the_units` | `test_adapter_sources.py:443-451` | 3 | a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail) |
| `test_adapter_sources.TheCheckGoesRed.test_the_donation_bug_stays_fixed` | `test_adapter_sources.py:453-464` | 3 | a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail) |
| `test_adapter_sources.TheCheckGoesRed.test_a_missing_adapter_is_caught` | `test_adapter_sources.py:466-469` | 3 | a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail) |
| `test_adapter_sources.TheCheckGoesRed.test_a_wrapped_marker_still_counts` | `test_adapter_sources.py:471-477` | 3 | a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail) |
| `test_adapter_sources.TheCheckGoesRed.test_the_exempt_file_is_exempt_by_name_and_only_by_name` | `test_adapter_sources.py:479-495` | 3 | a **can-it-fail control** of the guard in the same file: it drives the test module's OWN parser (`section_three`/`claims`/`audit`, `test_adapter_sources.py:148-262`) over string fixtures (`:348-362`) and reads no product byte, so no product σ can reach it (inventory §7c.2 — the rule it asks for is not made; deleting this class leaves the parser that `test_every_claim_carries_a_source` rests on with no witness that it can fail) |
| `test_tranche_stop_law.TrancheStopLaw.test_the_BY_PATH_LOAD_of_the_harness_stays_TRIPWIRE_FREE` | `test_tranche_stop_law.py:125-160` | 5 | its subject is `packages/spine/tests/corpus_harness.py`'s import lines (`test_tranche_stop_law.py:145-160`) — a test-support file the runner loads by path, not product by the inventory's definition (product = outside `packages/spine/tests/`), so no σ was written there |
| `test_tranche_stop_law.TestTheScopeDisclosureAgainstTheReference.test_the_REFERENCES_class_set_has_not_drifted_under_the_pin` | `test_tranche_stop_law.py:425-437` | 5 | it counts `bad.append` sites in `corpus_harness.disagreements` (test-support, `test_tranche_stop_law.py:412-422`) against the test's own `MARKERS` pin — no product byte is its subject |

## 5. What a batch would remove

**Definitions.** *Tests*: the DELETE dispositions of §2 (none is FOLD). *Lines*: a whole class's span (`class` line through its last line, fixtures and helpers included) when every test of the class is DELETE, else each method's `def` through its last line (AST of the file at `74c5ea62`); module-level helpers only the deleted tests reach are not counted, imports that fall idle are not counted. *Files*: whole files that would go. (Re-checked for this re-emission against the re-derived index: the spans below are the same.)

| file | tests removed | lines removed | what goes | whole file? |
|---|---:|---:|---|---|
| `packages/spine/tests/test_session_tool.py` | 2 of 186 | 15 | `test_the_template_is_built_with_git_maintenance_off` (`:641-652`); `test_the_population_is_not_empty` (`:1715-1717`) | no |
| `packages/spine/tests/test_adapter_sources.py` | 14 of 17 | 171 | `test_the_adapter_directory_is_there` (`:272-277`); class `TheCheckGoesRed` whole (`:331-495`, 13 tests and its fixtures) | no |
| `packages/spine/tests/test_tranche_stop_law.py` | 2 of 42 | 49 | `test_the_BY_PATH_LOAD_of_the_harness_stays_TRIPWIRE_FREE` (`:125-160`); `test_the_REFERENCES_class_set_has_not_drifted_under_the_pin` (`:425-437`) | no |
| **all** | **18** | **235** | | **no file goes whole** |

**E named for every one of them: "nothing caught"** (ruling 110). **No file goes whole, so no sealed edit is needed:** the oracle names no G7 module except `test_fictional_register` (a gate-check row, `evals/run_evals.py` per the inventory's §6b.7; and the register guard in `evals/check_landing.py:773`) and `tools/session.py:1431-1433` *measures* the count of `    def test_` in `test_crucible_boot.py` — no DELETE falls in either. Two cautions for the maker: (i) `test_adapter_sources`'s remaining three tests keep `audit`/`claims`/`section_three` (`test_adapter_sources.py:148-262`) in use, so the parser stays — but with `TheCheckGoesRed` gone, nothing shows it can fail; (ii) `test_session_tool.py`'s `template_repo` keeps its two `git config` lines (`:156-157`) whether or not `test_the_template_is_built_with_git_maintenance_off` goes — the test is the witness, not the cure.

## 6. The carve-out, confirmed (against the inventory's §4a, §4b and §4d)

**What is compared.** The inventory's §4d is a keyword/module rule over test names, first sight (FIRM = rule M or F, or a named class other than generic refusal; CANDIDATE = the name matches only "refusal (generic)"; 181 of this group's tests listed: 80 FIRM, 101 CANDIDATE — `scratchpad/4507/carve.json`). Mine is a reading of each test against §5's definition and §8.1's ruling (`carve.py` → `carve_mine.json`, lost; re-typed from context into `classify.py` for this re-emission): **LAW** = witnesses a law guard (KEEP by §5); **SEALED** = C(T) only in sealed files (KEEP by §6b.6, not a carve-out); **TABLE** = tooling that is not a law guard. The comparison is mechanical (`carve_cmp.py` then, `classify.py` + `gen3.py` now; the totals agree):

| module | tests | inventory §4d: FIRM | inventory: CANDIDATE | inventory: not listed | mine: LAW (carve-out) | mine: SEALED C(T) | mine: TABLE | FIRM confirmed | CANDIDATE → LAW (confirmed) | CANDIDATE → TABLE (corrected) | FIRM → TABLE (corrected) | not listed → LAW (added) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| test_check_landing | 85 | 15 | 34 | 36 | 85 | 0 | 0 | 15 | 34 | 0 | 0 | 36 |
| test_check_record | 2 | 0 | 0 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| test_gate_shards | 15 | 1 | 6 | 8 | 10 | 5 | 0 | 1 | 6 | 0 | 0 | 3 |
| test_suite_integrity | 6 | 0 | 0 | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 6 |
| test_section22_seal | 12 | 12 | 0 | 0 | 12 | 0 | 0 | 12 | 0 | 0 | 0 | 0 |
| test_door_files | 9 | 9 | 0 | 0 | 9 | 0 | 0 | 9 | 0 | 0 | 0 | 0 |
| test_door_verdict | 58 | 0 | 3 | 55 | 17 | 0 | 41 | 0 | 3 | 0 | 0 | 14 |
| test_session_tool | 186 | 26 | 14 | 146 | 54 | 0 | 132 | 25 | 4 | 10 | 1 | 25 |
| test_landing_control | 46 | 1 | 21 | 24 | 46 | 0 | 0 | 1 | 21 | 0 | 0 | 24 |
| test_crucible_boot | 38 | 3 | 22 | 13 | 38 | 0 | 0 | 3 | 22 | 0 | 0 | 13 |
| test_adapter_sources | 17 | 0 | 0 | 17 | 0 | 0 | 17 | 0 | 0 | 0 | 0 | 0 |
| test_tranche_stop_law | 42 | 0 | 1 | 41 | 0 | 0 | 42 | 0 | 0 | 1 | 0 | 0 |
| test_fictional_register | 13 | 13 | 0 | 0 | 13 | 0 | 0 | 13 | 0 | 0 | 0 | 0 |
| **all** | **529** | **80** | **101** | **348** | **292** | **5** | **232** | **79** | **90** | **11** | **1** | **123** |

**The carve-outs by the evidence behind them:** of the 292, **186 are also KEEP by the table** (some σ reddens them and no E\* test can); **88 got no σ at all** — their product is sealed (`test_gate_shards`, `test_section22_seal`), bash (`test_crucible_boot`, 8 of `test_landing_control`), G1's `pii.py` (`test_fictional_register`), the suite's own structure (`test_suite_integrity`) or a file's existence (`test_door_files`'s `test_both_door_files_exist`); and **18 had σ run on them and none reddened** — without §5 these would be DELETE (nothing caught), so they are the carve-out's whole effect on this group's batch:

- `test_check_landing.TheCheckerIsReachable.test_the_checker_is_versioned_in_the_repo_and_compiles` — 11 σ run, none red
- `test_check_landing.TheCheckerIsReachable.test_it_reads_the_repositorys_OWN_sealed_list_not_a_copy` — 11 σ run, none red
- `test_check_landing.TheSealedSet.test_the_EXEMPTION_IS_ANCESTRY_not_a_date` — 11 σ run, none red
- `test_check_landing.TheSealedSet.test_THE_HISTORICAL_LANDING_IS_NAMED_BY_SHA` — 11 σ run, none red
- `test_check_landing.TheRegistersOwnExemption.test_every_diff_in_the_checker_is_RENAME_BLIND` — 11 σ run, none red
- `test_check_landing.TheRegistersOwnExemption.test_EVERY_path_derivation_carries_minus_z` — 11 σ run, none red
- `test_check_landing.TheRegistersOwnExemption.test_the_checker_does_not_read_paths_out_of_the_diffs_text` — 11 σ run, none red
- `test_check_landing.TheRegistersOwnExemption.test_the_exemption_is_READ_from_the_register_never_retyped` — 11 σ run, none red
- `test_check_landing.APathIsNotAPathspec.test_the_switch_is_SET_ON_THE_PROCESS_not_left_to_each_call` — 11 σ run, none red
- `test_check_landing.AppendOnlyReadsEveryRow.test_a_MULTI_ROW_numstat_reports_EVERY_row` — 11 σ run, none red
- `test_check_landing.ThePullRequestCannotTellGitWhatToSay.test_THE_FLAG_ALONE_restores_the_population_WITHOUT_the_lock` — 11 σ run, none red
- `test_check_landing.ThePullRequestCannotTellGitWhatToSay.test_THE_FLAG_IS_THE_CURE_and_the_refusal_is_the_second_lock` — 11 σ run, none red
- `test_door_verdict.VerdictIsTheLastLineExactly.test_safe_with_a_defect_never_approves` — 2 σ run, none red
- `test_door_verdict.TheCredentialIsRequiredAndNeverPrinted.test_the_token_is_in_neither_output_nor_either_stream` — 28 σ run, none red
- `test_landing_control.TheAugustFourteenthShape.test_the_refusal_happens_BEFORE_a_second_of_verification` — 19 σ run, none red
- `test_landing_control.TheEndingIsAPullRequest.test_EVERY_EARLIER_REFUSAL_ALSO_LEAVES_THE_BRANCH_UNCREATED` — 19 σ run, none red
- `test_landing_control.TheDeclaredBasis.test_the_refusal_STAGES_NOTHING_and_leaves_the_index_untouched` — 15 σ run, none red
- `test_landing_control.ThereIsOneReader.test_the_reader_and_land_sh_agree_on_EVERY_hostile_shape` — 19 σ run, none red

The 12 in `test_check_landing` run **no** checker function (C(T) empty): they read its source text (a rename-blind diff, `-z` on every path derivation, the exemption read from the register) or drive git alone to show a behaviour the checker relies on — the σ that "ran" on them are the 11 module-level `tools/session.py` σ, which run the whole module. The other six (door 2, landing control 4) run the product and assert an ordering, a non-disclosure or a second lock that none of the σ written isolated.

**Confirmed as the inventory has them:** the three unittest modules §5 names — `test_fictional_register` (13), `test_section22_seal` (12), `test_door_files` (9) — and every other FIRM entry but one (79 of 80). §4a's pin-row witnesses (`test_session_tool::TestTheCheckRowsCanGoRed.*`) are carved.

**The inventory's CANDIDATES, decided (its §4b asks the owner to):** 90 confirmed as law guards — `test_check_landing` 34 by §8.1's ruling; `test_landing_control` 21 and `test_crucible_boot` 22 by the module reading (§2); `test_gate_shards` 6 (the oracle's completeness guards); `test_door_verdict` 3 (ruling 28's exit map); `test_session_tool` 4 (walls, person data). **11 corrected to not-a-law-guard** — 10 in `test_session_tool` (a TOML reader refusing to guess, a pause refusing a dirty tree or an unknown kind, a push that fails loudly: refusals of a state tool, not security refusals) and `test_tranche_stop_law::TestCompareParityWithTheHarness.test_a_MALFORMED_sentinel_is_REFUSED_never_str_compared` (a grader's input check). Each of the 11 is disposed by the table in §2 (all 11 are KEEP by the table).

**One FIRM entry corrected:** `test_session_tool::TestTargetedWrites.test_set_in_flight_rewrites_four_values_and_nothing_else` — caught by the keyword "rewrit" (proof/tamper), but its subject is the state file's narrow in-place rewrite, not tamper-evidence; §3's table decides it (KEEP).

**Added (123 tests the name rule did not catch, and why):** all of `test_check_landing` (36 more) and `test_check_record` (2) — named by §8.1's ruling; all of `test_suite_integrity` (6) — named by §8.2; `test_landing_control` (24 more) and `test_crucible_boot` (13 more) — module-wide by reading, **proposed for a dated append** (neither module is among §5's examples, and neither's bash got a σ); `test_gate_shards` (3: the runner reads a failing shard as a failure, refuses a lost HEAVY module, exits loudly on a signal); `test_door_verdict` (14: the credential and sandbox boundary, the brief's injection boundary, and ruling 28's exit map); `test_session_tool` (25: walls, pin rows' verdict, the append-only log, the mirror's second witness, no checkpoint is `main`). Per test (all 135 corrections and additions, re-derived for this re-emission by `gen3.py`; the same count as the first emission):

| test | inventory §4d | this reading | reason |
|---|---|---|---|
| `test_check_landing.TheCheckerIsReachable.test_the_checker_is_versioned_in_the_repo_and_compiles` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.TheCheckerIsReachable.test_it_reads_the_repositorys_OWN_sealed_list_not_a_copy` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.TheCheckerIsReachable.test_a_CLEAN_landing_passes_every_check` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.TheSealedSet.test_a_diff_touching_nothing_sealed_is_CLEAN` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.TheSealedSet.test_AN_OLD_AUTHOR_DATE_CANNOT_WAIVE_THE_SEALED_CHECK` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.TheSealedSet.test_AN_OLD_AUTHOR_DATE_CANNOT_WAIVE_THE_TRAILER_CHECK` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.TheSealedSet.test_the_EXEMPTION_IS_ANCESTRY_not_a_date` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.TheSealedSet.test_THE_HISTORICAL_LANDING_IS_NAMED_BY_SHA` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.AppendOnly.test_a_PURE_APPEND_to_fix_plan_is_CLEAN` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.AppendOnly.test_the_SAME_REMOVAL_UNDECLARED_is_not_checked` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.Trailers.test_the_SAME_THREE_KEYS_CONTIGUOUS_are_CLEAN` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.Trailers.test_ONE_BASIS_with_THE_SAME_SEALED_EDIT_LANDS` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.Trailers.test_CHECK_1_AND_CHECK_3_READ_THE_SAME_DECLARATION` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.Trailers.test_a_CODEX_session_trailer_SATISFIES_the_shape` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.Trailers.test_a_BACK_DATED_commit_is_NOT_exempt` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.Digests.test_a_digest_claim_that_MATCHES_is_CLEAN` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.Digests.test_a_digest_naming_a_path_ABSENT_at_head_is_NOT_CHECKABLE` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.PersonData.test_the_FICTIONAL_register_is_CLEAN` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.CannotJudgeIsNotRefused.test_a_base_sha_NOT_IN_THIS_CHECKOUT_is_COULD_NOT_JUDGE_and_exit_0` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.CannotJudgeIsNotRefused.test_a_COULD_NOT_JUDGE_IS_NEVER_WRITTEN_AS_AN_APPROVAL` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.CannotJudgeIsNotRefused.test_a_GIT_THAT_DOES_NOT_ANSWER_is_COULD_NOT_JUDGE_and_exit_0` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.CannotJudgeIsNotRefused.test_the_RECORD_IS_ANNOTATED_where_a_GREEN_check_is_actually_read` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.TheRegistersOwnExemption.test_the_attribution_trailer_under_evidence_IS_EXEMPT` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.TheRegistersOwnExemption.test_an_UNREADABLE_register_scans_with_NO_exemptions_and_SAYS_SO` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.TheRegistersOwnExemption.test_every_diff_in_the_checker_is_RENAME_BLIND` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.TheRegistersOwnExemption.test_EVERY_path_derivation_carries_minus_z` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.TheRegistersOwnExemption.test_the_checker_does_not_read_paths_out_of_the_diffs_text` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.TheRegistersOwnExemption.test_the_exemption_is_READ_from_the_register_never_retyped` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.APathIsNotAPathspec.test_a_TRACKED_FILE_NAMED_pathspec_magic_is_SCANNED_not_a_crash` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.APathIsNotAPathspec.test_the_switch_is_SET_ON_THE_PROCESS_not_left_to_each_call` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.AContainmentEscapeIsARefusal.test_a_LAWFUL_declaration_still_reaches_check_2` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.AppendOnlyReadsEveryRow.test_a_MULTI_ROW_numstat_reports_EVERY_row` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.ThePullRequestCannotTellGitWhatToSay.test_THE_FLAG_ALONE_restores_the_population_WITHOUT_the_lock` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.ThePullRequestCannotTellGitWhatToSay.test_an_attribute_file_cannot_hide_a_FALSE_DIGEST_CLAIM` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.ThePullRequestCannotTellGitWhatToSay.test_a_FILENAME_carrying_the_words_Binary_files_lands_clean` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_landing.AnInProcessLoadLeavesTheEnvironmentAsItFoundIt.test_GIT_LITERAL_PATHSPECS_is_unset_again_after_an_in_process_load` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_landing`; §8.2 names it carved |
| `test_check_record.TheInstrumentCatchesPlantedRot.test_all_eleven_rots_surface_in_their_own_class` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_record` |
| `test_check_record.TheInstrumentCatchesPlantedRot.test_the_founding_law_is_load_bearing` | not listed | LAW | the deterministic checker's own witness — §8.1's ruling names `test_check_record` |
| `test_gate_shards.PartitionTest.test_the_partition_is_DETERMINISTIC_and_covers_the_REAL_suite` | not listed | LAW | the sharded oracle cannot silently skip a module or read a failing shard as green — kin of `test_suite_integrity` (§8.2) |
| `test_gate_shards.GuardWitnessTest.test_a_SIGNAL_kills_the_shard_group_and_sweeps_then_exits_loudly` | not listed | LAW | the sharded oracle cannot silently skip a module or read a failing shard as green — kin of `test_suite_integrity` (§8.2) |
| `test_gate_shards.ConcurrencyLockTest.test_a_SIGKILLED_holder_does_NOT_wedge_the_gate` | not listed | LAW | the sharded oracle cannot silently skip a module or read a failing shard as green — kin of `test_suite_integrity` (§8.2) |
| `test_suite_integrity.SuiteIntegrityTest.test_every_DEFINED_test_is_actually_COLLECTED` | not listed | LAW | the suite runs every test it defines — doctrine §8.2 names `test_suite_integrity.py` carved by §5's definition |
| `test_suite_integrity.SuiteIntegrityTest.test_NO_test_METHOD_is_DEFINED_TWICE` | not listed | LAW | the suite runs every test it defines — doctrine §8.2 names `test_suite_integrity.py` carved by §5's definition |
| `test_suite_integrity.SuiteIntegrityTest.test_NO_test_is_STRUCTURALLY_UNREACHABLE` | not listed | LAW | the suite runs every test it defines — doctrine §8.2 names `test_suite_integrity.py` carved by §5's definition |
| `test_suite_integrity.SuiteIntegrityTest.test_NO_test_is_SKIPPED_or_EXPECTED_to_FAIL` | not listed | LAW | the suite runs every test it defines — doctrine §8.2 names `test_suite_integrity.py` carved by §5's definition |
| `test_suite_integrity.SuiteIntegrityTest.test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE` | not listed | LAW | the suite runs every test it defines — doctrine §8.2 names `test_suite_integrity.py` carved by §5's definition |
| `test_suite_integrity.SuiteIntegrityTest.test_this_guard_can_actually_SEE_the_suite` | not listed | LAW | the suite runs every test it defines — doctrine §8.2 names `test_suite_integrity.py` carved by §5's definition |
| `test_door_verdict.VerdictIsTheLastLineExactly.test_markdown_emphasis_around_the_verdict_is_tolerated` | not listed | LAW | ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism |
| `test_door_verdict.VerdictIsTheLastLineExactly.test_safe_with_a_defect_never_approves` | not listed | LAW | ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism |
| `test_door_verdict.VerdictIsTheLastLineExactly.test_a_verdict_not_on_the_last_line_is_no_verdict` | not listed | LAW | ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism |
| `test_door_verdict.VerdictIsTheLastLineExactly.test_empty_and_json_are_no_verdict` | not listed | LAW | ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism |
| `test_door_verdict.TheExitMapIsTheProgramsOwn.test_only_safe_is_zero` | not listed | LAW | ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism |
| `test_door_verdict.TheExitMapIsTheProgramsOwn.test_nothing_but_the_verdict_maps_to_zero` | not listed | LAW | ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism |
| `test_door_verdict.TheArgumentListTheHarnessIsGiven.test_every_flag_that_closes_a_trap_is_present` | not listed | LAW | the judged branch cannot plant hooks/MCP servers in its judge (fresh dir, no tools, strict MCP) — security boundary, §5 bullet 2 |
| `test_door_verdict.TheArgumentListTheHarnessIsGiven.test_the_harness_runs_outside_the_checkout` | not listed | LAW | the judged branch cannot plant hooks/MCP servers in its judge (fresh dir, no tools, strict MCP) — security boundary, §5 bullet 2 |
| `test_door_verdict.TheArgumentListTheHarnessIsGiven.test_the_key_that_would_outrank_the_token_is_stripped` | not listed | LAW | no API key reaches the judge (ruling 10: no per-token billing) — egress/spend boundary, §5 bullet 2 |
| `test_door_verdict.TheHarnessesAnswersMapToExitCodes.test_a_safe_last_line_exits_zero_and_posts_the_findings` | not listed | LAW | ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism |
| `test_door_verdict.TheHarnessesAnswersMapToExitCodes.test_a_last_line_that_is_neither_exits_two_and_keeps_the_findings` | not listed | LAW | ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism |
| `test_door_verdict.TheHarnessesAnswersMapToExitCodes.test_an_is_error_result_exits_two` | not listed | LAW | ruling 28: a could-not-judge is never written as an approval and never conflated with a refusal — the door's exit map is that law's mechanism |
| `test_door_verdict.TheCredentialIsRequiredAndNeverPrinted.test_the_token_is_in_neither_output_nor_either_stream` | not listed | LAW | the credential is never printed — secret non-disclosure, §5 bullet 2 |
| `test_door_verdict.ManifestedEvidenceIsListedNeverInlined.test_a_capture_name_carrying_a_tab_or_a_newline_cannot_write_a_line` | not listed | LAW | a filename in the judged branch cannot write a forged manifest line into its judge's brief (an injection a code door drove, 2026-09-10) — injection boundary, §5 bullet 2 |
| `test_session_tool.TestToml.test_refuses_what_it_cannot_read_rather_than_guessing` | CANDIDATE (generic refusal only) | TABLE | session tooling (state, pause/resume, checkpoints, rendering) — not a law guard |
| `test_session_tool.TestTargetedWrites.test_set_in_flight_rewrites_four_values_and_nothing_else` | FIRM | TABLE | session tooling (state, pause/resume, checkpoints, rendering) — not a law guard |
| `test_session_tool.TestTargetedWrites.test_set_keys_refuses_to_invent_a_table` | CANDIDATE (generic refusal only) | TABLE | session tooling (state, pause/resume, checkpoints, rendering) — not a law guard |
| `test_session_tool.TestWalls.test_guard_lets_the_readable_canon_through` | not listed | LAW | the §2.2 walls (hold-close never enters): the tool's `guard_path` refusal — privacy boundary, §5 bullet 2 |
| `test_session_tool.TestWalls.test_the_sealed_list_is_the_real_one` | not listed | LAW | the tool's SEALED list is the §22 sealed set — seal guard, §5 bullet 1 |
| `test_session_tool.TestAgainstRealGit.test_pause_refuses_a_clean_pause_over_a_dirty_tree` | CANDIDATE (generic refusal only) | TABLE | session tooling (state, pause/resume, checkpoints, rendering) — not a law guard |
| `test_session_tool.TestPieces.test_the_mirror_check_is_wired_and_can_fail` | not listed | LAW | the mirror law (ruling 4) — `verify`'s second witness beside `test_door_files`, §5 bullet 1 |
| `test_session_tool.TestPieces.test_the_folded_in_mirror_check_is_the_siblings_verbatim` | not listed | LAW | the mirror law (ruling 4) — `verify`'s second witness beside `test_door_files`, §5 bullet 1 |
| `test_session_tool.TestPauseWritesTheDeclaration.test_pause_refuses_to_guess_the_kind_and_changes_nothing` | CANDIDATE (generic refusal only) | TABLE | session tooling (state, pause/resume, checkpoints, rendering) — not a law guard |
| `test_session_tool.TestRepoResolution.test_it_refuses_rather_than_falling_back_to_a_hardcoded_path` | CANDIDATE (generic refusal only) | TABLE | session tooling (state, pause/resume, checkpoints, rendering) — not a law guard |
| `test_session_tool.TestTheCheckRowsCanGoRed.test_every_sealed_row_is_green_when_all_twelve_are_there` | not listed | LAW | the session tool's pin rows — named by §8.1's ruling (inventory §4a) |
| `test_session_tool.TestTheCheckRowsCanGoRed.test_a_wrong_card_pin_turns_its_row_red` | not listed | LAW | the session tool's pin rows — named by §8.1's ruling (inventory §4a) |
| `test_session_tool.TestTheCheckRowsCanGoRed.test_the_card_pin_is_green_on_the_covenant_value` | not listed | LAW | the session tool's pin rows — named by §8.1's ruling (inventory §4a) |
| `test_session_tool.TestTheCheckRowsCanGoRed.test_a_wrong_vision_pin_turns_its_row_red` | not listed | LAW | the session tool's pin rows — named by §8.1's ruling (inventory §4a) |
| `test_session_tool.TestTheCheckRowsCanGoRed.test_the_vision_pin_is_green_on_a_matching_digest` | not listed | LAW | the session tool's pin rows — named by §8.1's ruling (inventory §4a) |
| `test_session_tool.TestTheCheckRowsCanGoRed.test_an_absent_constitution_reads_ABSENT_and_not_DRIFT` | not listed | LAW | the session tool's pin rows — named by §8.1's ruling (inventory §4a) |
| `test_session_tool.TestTheCheckRowsCanGoRed.test_a_value_that_moved_reads_DRIFT` | not listed | LAW | the session tool's pin rows — named by §8.1's ruling (inventory §4a) |
| `test_session_tool.TestTheCheckRowsCanGoRed.test_a_constitution_with_no_pin_line_says_which_of_the_two_it_is` | not listed | LAW | the session tool's pin rows — named by §8.1's ruling (inventory §4a) |
| `test_session_tool.TestTheCheckRowsCanGoRed.test_no_pin_row_reads_pass_with_got_and_want_different` | not listed | LAW | the session tool's pin rows — named by §8.1's ruling (inventory §4a) |
| `test_session_tool.TestVerifyVerdictAndTally.test_drift_exits_one_and_the_tally_is_the_rows` | not listed | LAW | a drifted pin exits 1 — the pin rows' verdict, §8.1's ruling |
| `test_session_tool.TestPauseWithGhUnreachable.test_the_refusal_stands_and_names_the_honest_escape` | CANDIDATE (generic refusal only) | TABLE | session tooling (state, pause/resume, checkpoints, rendering) — not a law guard |
| `test_session_tool.TestPauseWithGhUnreachable.test_a_measurement_that_contradicts_the_assertion_refuses` | CANDIDATE (generic refusal only) | TABLE | session tooling (state, pause/resume, checkpoints, rendering) — not a law guard |
| `test_session_tool.TestResumeDisclosesStaleness.test_the_refusal_over_an_absent_checkpoint_still_shouts` | CANDIDATE (generic refusal only) | TABLE | session tooling (state, pause/resume, checkpoints, rendering) — not a law guard |
| `test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_a_relative_override_is_resolved_before_it_is_judged` | not listed | LAW | the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2 |
| `test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_a_git_pathspec_is_not_bound_to_the_working_directory` | not listed | LAW | the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2 |
| `test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_a_caseless_match_is_scanned_in_the_path_not_indexed_from_a_lowered_copy` | not listed | LAW | the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2 |
| `test_session_tool.TestTheStateOverrideIsBehindTheSameWall.test_the_default_state_path_of_an_ordinary_repository_still_resolves` | not listed | LAW | the §2.2 walls through `--state` (DEFECT 14) — privacy boundary, §5 bullet 2 |
| `test_session_tool.TestTheSelfTestDoesNotHideALiveFailure.test_selftest_over_a_red_tree_exits_one_exactly_as_verify_does` | not listed | LAW | a red SEALED/PIN row cannot be hidden by `verify --selftest` (DEFECT 15) — the pin rows' verdict, §8.1's ruling |
| `test_session_tool.TestTheSelfTestDoesNotHideALiveFailure.test_a_json_caller_gets_the_trees_verdict_too` | not listed | LAW | a red SEALED/PIN row cannot be hidden by `verify --selftest` (DEFECT 15) — the pin rows' verdict, §8.1's ruling |
| `test_session_tool.TestTheSelfTestDoesNotHideALiveFailure.test_a_tree_whose_rows_are_all_green_still_exits_zero` | not listed | LAW | a red SEALED/PIN row cannot be hidden by `verify --selftest` (DEFECT 15) — the pin rows' verdict, §8.1's ruling |
| `test_session_tool.TestTheSelfTestDoesNotHideALiveFailure.test_a_broken_selftest_still_outranks_a_red_tree` | not listed | LAW | a red SEALED/PIN row cannot be hidden by `verify --selftest` (DEFECT 15) — the pin rows' verdict, §8.1's ruling |
| `test_session_tool.TestThePersonDataGuardRunsOnTheEntryFirst.test_the_repositorys_own_guard_reds_the_planted_run` | not listed | LAW | the person-data guard on a pause entry before it leaves the machine — privacy boundary, §5 bullet 2 |
| `test_session_tool.TestThePersonDataGuardRunsOnTheEntryFirst.test_running_the_guard_leaves_no_trace_in_the_tree_it_screens` | not listed | LAW | the person-data guard on a pause entry before it leaves the machine — privacy boundary, §5 bullet 2 |
| `test_session_tool.TestAFailedPushIsReportedAndTheLocalRefStands.test_the_push_fails_loudly_and_the_pause_is_not_refused` | CANDIDATE (generic refusal only) | TABLE | session tooling (state, pause/resume, checkpoints, rendering) — not a law guard |
| `test_session_tool.TestTheCheckpointIsNotCanon.test_no_checkpoint_ref_is_ever_main` | not listed | LAW | no checkpoint ref is ever `main` — the never-line (no push to `main`), guarded |
| `test_session_tool.TestTheWarningCountsWhatDoesNotTravel.test_a_refused_first_pause_counts_what_it_wrote` | CANDIDATE (generic refusal only) | TABLE | session tooling (state, pause/resume, checkpoints, rendering) — not a law guard |
| `test_landing_control.LandingControlReachable.test_the_control_is_versioned_in_the_repo_and_parses` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.TheAugustFourteenthShape.test_the_old_chains_hand_filter_STILL_LANDS_the_false_green` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.TheAugustFourteenthShape.test_the_same_tree_LANDS_the_canon_when_nobody_narrows_staging` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.TheAugustFourteenthShape.test_DELETING_the_binding_lets_the_2026_08_14_shape_LAND` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.TheBinding.test_a_RENAME_a_DELETE_and_AWKWARD_PATHS_all_land_with_no_residue` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.TheRedGate.test_a_RED_verifier_leaves_NO_COMMIT_AT_ALL` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.TheEndingIsAPullRequest.test_THERE_IS_NO_PUSH_TO_MAIN_LEFT_IN_THE_CONTROL` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.TheEndingIsAPullRequest.test_the_commit_lands_ON_A_BRANCH_and_main_never_moves` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.TheEndingIsAPullRequest.test_DELETING_the_postcondition_TOO_lets_the_commit_land_on_main` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.TheRemoteHalf.test_a_RED_GATE_leaves_NO_BRANCH_NO_COMMIT_AND_NO_PULL_REQUEST` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.TheRemoteHalf.test_a_branch_NOT_CURRENT_with_origin_is_REPORTED_and_NEVER_REBASED` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.TheDeclaredBasis.test_a_message_with_NO_DECLARATION_does_not_open_a_gate` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.TheDeclaredBasis.test_HIS_WORD_WITH_A_DATE_lands` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.TheDeclaredBasis.test_UNATTENDED_lands` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.TheDeclaredBasis.test_the_BASIS_IS_READ_BEFORE_THE_BRANCH_IS_NAMED` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.TheDeclaredBasis.test_THE_COMMIT_CARRIES_THE_DECLARATION_AS_GIT_PARSES_IT` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.ThereIsOneReader.test_the_reader_and_land_sh_agree_on_EVERY_hostile_shape` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.ThereIsOneReader.test_the_table_exercises_BOTH_verdicts` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.ThereIsOneReader.test_A_PRIVATE_GLOB_BREAKS_THE_AGREEMENT` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.TheReaderItselfIsMissing.test_the_SAME_message_lands_when_the_reader_is_there` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.TheControlAcceptsTwoShapes.test_EVERY_other_answer_is_COULD_NOT_RUN` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.TheControlAcceptsTwoShapes.test_THE_MARKER_IS_ONE_STRING` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.TheControlAcceptsTwoShapes.test_the_REAL_reader_gives_a_NAMED_line_on_every_bad_input` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_landing_control.TheControlAcceptsTwoShapes.test_a_CLASSIFICATION_THAT_IGNORES_STDERR_FAILS_THIS_TABLE` | not listed | LAW | `scripts/land.sh` is the local guard of ruling 13's conditions (the oracle verdict bound to the exact committed tree, the declared basis) and of the never-line (no push to `main`; held sheets refused) — module-wide by reading, proposed for a dated append |
| `test_crucible_boot.FreezeCase.test_verify_PASSES_at_the_stamp_commit_and_the_stamp_is_exact` | not listed | LAW | `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append |
| `test_crucible_boot.FreezeCase.test_act_2_and_act_1f_called_by_name_pass_at_the_stamp` | not listed | LAW | `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append |
| `test_crucible_boot.FreezeCase.test_a_commit_touching_a_bound_path_after_the_stamp_is_act_1b` | not listed | LAW | `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append |
| `test_crucible_boot.FreezeCase.test_a_dirty_tree_is_act_1c` | not listed | LAW | `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append |
| `test_crucible_boot.FreezeCase.test_a_deletion_under_a_sleeping_fsmonitor_is_MISSING` | not listed | LAW | `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append |
| `test_crucible_boot.FreezeCase.test_a_bound_path_with_no_row_is_UNLISTED` | not listed | LAW | `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append |
| `test_crucible_boot.FreezeCase.test_a_row_the_bind_list_does_not_bind_is_UNBOUND` | not listed | LAW | `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append |
| `test_crucible_boot.FreezeCase.test_no_argument_may_point_the_boot_at_a_tip` | not listed | LAW | `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append |
| `test_crucible_boot.FreezeCase.test_a_failed_git_query_is_not_a_clean_answer` | not listed | LAW | `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append |
| `test_crucible_boot.FreezeCase.test_a_root_and_a_path_with_spaces_pass_1f_and_are_read_not_skipped` | not listed | LAW | `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append |
| `test_crucible_boot.FreezeCase.test_a_symlink_whose_target_ends_in_a_newline_is_read_byte_for_byte` | not listed | LAW | `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append |
| `test_crucible_boot.FreezeCase.test_the_executable_bit_flipped_under_a_sleeping_fsmonitor_is_MODE` | not listed | LAW | `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append |
| `test_crucible_boot.FreezeCase.test_a_tracked_directory_that_is_a_symlink_on_disk_is_LINKED` | not listed | LAW | `crucible/boot.sh --verify` is the only witness that a tree IS the founder's frozen record; every case is a tamper refusal or its can-it-fail control — module-wide by reading, proposed for a dated append |
| `test_tranche_stop_law.TestCompareParityWithTheHarness.test_a_MALFORMED_sentinel_is_REFUSED_never_str_compared` | CANDIDATE (generic refusal only) | TABLE | the tranche eval runner's stop law and diagnosis — an evaluation harness, not a law guard |

**§4a's open question, answered by §8.1's ruling and applied here:** the checkers' own tests are KEEP by §5 where they witness a law guard; where they do not (the session tool's state machinery, the door's brief and manifest, the adapters, the tranche runner), §3's table decides them, and it decides every one KEEP or DELETE-nothing-caught — never FOLD or redundant-DELETE — because no E\* test executes any of their product (§1b).

## Could not measure

- **Everything that lived only in the lost scratch** (the machine's reboot at about 07:30 IST on 2026-09-25): the per-test C(T) sets (`cov_g7.json`), the per-σ, per-test statuses and run lines (`sweep*/`, `ledger.json`), the 432 σ diffs (`sigma/`), the E\* traces (`cov_estar.json`, `estar_reach.json`) and every log. The counts, tables and verdicts above were in this worker's context and are reproduced exactly; the per-test σ lists are **(in the lost scratch; not re-derived)** except where an entry gives them. Re-deriving them means re-running the sweep (≈ 2.5 h serial on one worker id) — not done, by instruction.
- **(S1) for the bash half of `test_landing_control` and for all of `test_crucible_boot`.** Their product is `scripts/land.sh` / `crucible/boot.sh` — bash, no traced function — and no σ was written on either (not among the ruling's five files; both on the never-line). Their KEEP rests on the carve-out reading (§6), which is a proposal until a dated append; if the orchestrator rules a σ method for bash (one-hunk edits to the copy the tests take from the worktree would reach them, `test_landing_control.py:216`, `test_crucible_boot.py:47`), these 84 tests can be measured like the rest. 38 of `test_landing_control`'s 46 run `check_landing.py --message` through `land.sh` (`scripts/land.sh:281-287`) and 34 are reddened by checker σ; that measures the reader `land.sh` calls, not `land.sh`.
- **The E\* screen is trace-bounded, with three full runs as its check.** For every σ, "no E\* red" rests on the measured fact that no E\* test, fixture or child process executes any G7 function (§1b) plus a static scan of the E\* modules for G7 paths; the full 171 were run on three σ only (§1c). The argument is sound for code executed in-process or by a traced child, and every module-level/text σ here is in a file no E\* module imports or reads — but it is an argument, not 400-odd full E\* runs.
- **"One σ per assertion class" is met by the σ classes a–e, mechanically placed**, not by a σ designed for every assertion in every test. A mechanical σ lands on the FIRST statement of its class in the function, which is sometimes a preamble branch; so "reddens none" in §3 means *these* σ reddened nothing, and "unwitnessed" means no σ of that function reddened a test — not a proof that no failure of it would. Targeted σ were written for every non-carve-out test the mechanical sweep left green (§2, four rounds), so every table DELETE rests on σ aimed at its own assertions as well as on the mechanical ones; the carve-out tests left green were not chased.
- **A red is unittest's red, FAIL or ERROR.** Many σ break a helper every test goes through (`World._once`, `door.git`, `check_landing.git`), and the tests then ERROR before reaching their own assertion. The doctrine's (S1) counts any red. I did not separate the two mechanically: a KEEP here means a σ of T's own covered code turns T red and no E\* test can, which is the doctrine's test — not that T's assertion names the failure in every case.
- **C(T) was per test for in-process code and for Python children that inherit `PYTHONPATH`;** a child started with a scrubbed environment is not traced, and bash (`land.sh`, `boot.sh`) is not traced at all. **Non-G7 bench copies were not mapped** (the shim mapped G7 files only), so `packages/spine/pii.py` running from copies in `test_check_landing` and `test_session_tool` is known from the source (§0), not from the trace.
- **Assertions about the test's own fixtures or parser** (the `TheCheckGoesRed` / `MirrorCheckGoesRed` can-it-fail classes, the T-1 template test, the `corpus_harness.py` import guard) have no product σ by the doctrine's definition ("product bytes"); where they are not carve-outs they are DELETE by ruling 110 as relayed, and the inventory's §7c.2 question (whether a can-it-fail control belongs to the guard it certifies) is the founder's, not mine (§4).
- **Walls are local and contended:** one run each, Python 3.14.3 (CI: 3.12), with other workers' containers running; not CI numbers. The doctrine's §6 runtime and flake measures (CI shard steps) were not measured by this group.
- **`test_suite_integrity` and `test_tranche_stop_law` run product code owned by other groups** (the loader imports every module; the tranche runner imports the understanding stack). Those groups' σ on that code are theirs, run in their own worktrees at the same time as mine; I have not seen their ledgers and do not cite them. Neither module's disposition here depends on them (`test_suite_integrity` is a carve-out; the tranche tests are decided by σ on the runner itself).
- **The run was interrupted** by a session limit (18:43 → 20:08 UTC, 2026-09-24). Phase 1 had stopped at `G7-180-go-e`, a candidate that is a no-op (the handler it would swallow was already `pass`), which my runner treated as fatal; nothing was applied at the stop (`git status --porcelain` empty at 20:08 UTC), the runner then recorded such a candidate as rejected, and phase 1 resumed at `G7-181` (`p1b.out`). No σ result was lost or re-run then.

## Appendix — mechanical σ results still in this worker's context

The first emission's ledger is lost; these phase-1 lines were printed into the context as the sweep ran and are copied as they read (σ · tests red · module result line). All carried `revert: clean`. The other ≈ 340 mechanical σ lines are **(in the lost scratch; not re-derived)**.

| σ | red | module result line(s) |
|---|---:|---|
| `G7-001-added_lines-a` | 12 | test_check_landing: Ran 55 tests in 41.262s / FAILED (failures=12) |
| `G7-002-added_lines-b` | 0 | test_check_landing: Ran 55 tests in 41.011s / OK |
| `G7-003-added_lines-c` | 0 | test_check_landing: Ran 55 tests in 38.856s / OK |
| `G7-004-basis_values-c` | 48 | test_check_landing: Ran 60 tests in 42.829s / FAILED (failures=18); test_landing_control: Ran 37 tests in 29.816s / FAILED (failures=29, errors=1) |
| `G7-005-check_append_only-a` | 5 | test_check_landing: Ran 61 tests in 44.765s / FAILED (failures=5) |
| `G7-006-check_append_only-c` | 1 | test_check_landing: Ran 61 tests in 43.529s / FAILED (failures=1) |
| `G7-007-check_append_only-d` | 6 | test_check_landing: Ran 61 tests in 43.066s / FAILED (failures=6) |
| `G7-008-check_append_only-e` | 6 | test_check_landing: Ran 61 tests in 44.853s / FAILED (failures=6) |
| `G7-009-check_digests-a` | 59 | test_check_landing: Ran 59 tests in 39.356s / FAILED (failures=62) |
| `G7-010-check_digests-b` | 1 | (line in the lost scratch) |
| `G7-011-check_digests-c` | 1 | test_check_landing: Ran 59 tests in 45.079s / FAILED (failures=1) |
| `G7-012-check_digests-d` | 6 | test_check_landing: Ran 59 tests in 43.455s / FAILED (failures=6) |
| `G7-013-check_person_data-a` | 26 | (line in the lost scratch) |
| `G7-014-check_person_data-c` | 0 | (line in the lost scratch) |
| `G7-015-check_person_data-d` | 11 | (line in the lost scratch) |
| `G7-016-check_sealed-a` | 33 | (line in the lost scratch) |
| `G7-017-check_sealed-c` | 0 | (line in the lost scratch) |
| `G7-018-check_sealed-d` | 2 | (line in the lost scratch) |
| `G7-019-check_trailers-a` | 11 | (line in the lost scratch) |
| `G7-020-check_trailers-c` | 0 | (line in the lost scratch) |
| `G7-021-check_trailers-d` | 0 | (line in the lost scratch) |
| `G7-022-exemptions-c` | 7 | (line in the lost scratch) |
| `G7-023-exemptions-e` | 51 | (line in the lost scratch) |
| `G7-035-main-a` | 105 | (phase-1 line lost; the full E\* on it: 171/171, §1c) |
| `G7-037-main-d` | 105 | (line in the lost scratch) |
| `G7-040-normalise-c` | 90 | (line in the lost scratch) |
| `G7-042-pr_path-a` | 61 | test_check_landing: Ran 61 tests in 35.946s / FAILED (failures=64) |
| `G7-043-pr_path-b` | 0 | test_check_landing: Ran 61 tests in 46.611s / OK |
| `G7-056-run-b` | 2 | test_check_landing: Ran 71 tests in 51.171s / FAILED (failures=2) |
| `G7-098-abstention_disagreement-c` | (≥ 2) | test_tranche_stop_law: Ran 2 tests in 0.004s / FAILED (failures=2) |
| `G7-103-declared_abstention_disagreements-c` | (≥ 2) | test_tranche_stop_law: Ran 5 tests in 0.011s / FAILED (errors=2) |
| `G7-104-declared_abstention_disagreements-d` | (≥ 1) | test_tranche_stop_law: Ran 5 tests in 0.007s / FAILED (failures=1) |
| `G7-110-stop_reason-a` | 10 | test_tranche_stop_law: Ran 10 tests in 0.003s / FAILED (failures=7, errors=3) |
| `G7-127-commit_exists-c` | 43 | (line in the lost scratch) |
| `G7-129-git-a` | 44 | (phase-1 line lost; the full E\* on it: 171/171, §1c) |
| `G7-131-git-c` | 43 | (line in the lost scratch) |
| `G7-156-check_mirror-d` | 1 | test_door_files: Ran 7 tests in 0.003s / FAILED (failures=1) |
| `G7-157-verify_mirror-a` | 2 | test_door_files: Ran 2 tests in 0.003s / FAILED (failures=1, errors=1) |
| `G7-158-verify_mirror-c` | 1 | test_door_files: Ran 2 tests in 0.003s / FAILED (errors=1) |
| `G7-159-verify_mirror-d` | 1 | test_door_files: Ran 2 tests in 0.005s / FAILED (errors=1) — `KeyError: 'CLAUDE.md'` |
| `G7-160-once-a` | 92 | test_session_tool: Ran 92 tests in 8.682s / FAILED (errors=92) |
| `G7-161-once-c` | 91 | test_session_tool: Ran 92 tests in 11.572s / FAILED (failures=22, errors=69) |
| `G7-162-adapter_roots-a` | 16 | test_session_tool: Ran 16 tests in 7.849s / FAILED (failures=3, errors=13) |
| `G7-163-adapter_roots-c` | 16 | test_session_tool: Ran 16 tests in 7.452s / FAILED (errors=16) |
| `G7-164-adapter_roots-d` | 16 | test_session_tool: Ran 16 tests in 7.408s / FAILED (failures=3, errors=13) |
| `G7-165-adapters-c` | 4 | test_session_tool: Ran 4 tests in 0.871s / FAILED (errors=4) |
| `G7-166-go-a` | 4 | test_session_tool: Ran 4 tests in 0.840s / FAILED (failures=3, errors=1) |
| `G7-167-go-c` | 3 | test_session_tool: Ran 4 tests in 0.825s / FAILED (failures=3) |
| `G7-168-branch-c` | 5 | test_session_tool: Ran 74 tests in 40.859s / FAILED (failures=4, errors=1) |
| `G7-169-go-a` | 8 | test_session_tool: Ran 74 tests in 40.659s / FAILED (failures=8) |
| `G7-170-go-c` | 0 | test_session_tool: Ran 74 tests in 41.417s / OK |
| `G7-171-gh-c` | 77 | test_session_tool: Ran 77 tests in 13.298s / FAILED (errors=77) |
| `G7-172-go-a` | 14 | test_session_tool: Ran 75 tests in 38.377s / FAILED (failures=12, errors=2) |
| `G7-173-go-c` | 13 | test_session_tool: Ran 75 tests in 77.803s / FAILED (failures=11, errors=2) |
| `G7-174-go-e` | 0 | test_session_tool: Ran 75 tests in 41.208s / OK |
| `G7-175-git-a` | 37 | test_session_tool: Ran 83 tests in 50.552s / FAILED (failures=35, errors=2) |
| `G7-176-git-c` | 0 | test_session_tool: Ran 83 tests in 44.888s / OK |
| `G7-177-handoff_log-c` | 38 | test_session_tool: Ran 39 tests in 8.062s / FAILED (errors=38) |
| `G7-178-go-a` | 1 | test_session_tool: Ran 39 tests in 16.950s / FAILED (errors=1) |
| `G7-179-go-c` | 0 | test_session_tool: Ran 39 tests in 14.347s / OK |
| `G7-180-go-e` | — | REJECTED at apply time: 0 hunks (a no-op) |
| `G7-183-go-c` | 0 | test_session_tool: Ran 20 tests in 13.660s / OK |
| `G7-184-harness_adapter-a` | 2 | test_session_tool: Ran 13 tests in 10.032s / FAILED (errors=2) |
| `G7-185-harness_adapter-c` | 0 | test_session_tool: Ran 13 tests in 9.854s / OK |
| `G7-188-head-c` | 54 | test_session_tool: Ran 54 tests in 13.690s / FAILED (errors=54) |
| `G7-189-go-a` | 3 | test_session_tool: Ran 54 tests in 49.198s / FAILED (failures=3) |
| `G7-196-go-a` | 19 | test_session_tool: Ran 19 tests in 14.282s / FAILED (errors=19) |
| `G7-199-pins-c` | 39 | test_session_tool: Ran 40 tests in 10.605s / FAILED (errors=39) |
| `G7-231-porcelain_path-c` | 14 | test_session_tool: Ran 58 tests in 31.096s / FAILED (failures=13, errors=1) |
| `G7-232-pr_line-a` | 0 | test_session_tool: Ran 31 tests in 15.295s / OK |
| `G7-233-pr_line-c` | 0 | test_session_tool: Ran 31 tests in 14.652s / OK |
| `G7-258-append_log-a` | 1 | test_session_tool: Ran 41 tests in 34.065s / FAILED (failures=1) |
| `G7-303-counts_at-e` | 0 | test_session_tool: Ran 19 tests in 15.081s / OK |
| `G7-336-next_docket-a` | 1 | test_session_tool: Ran 54 tests in 41.720s / FAILED (errors=1) |
| `G7-354-string_at-b` | 0 | test_session_tool: Ran 80 tests in 41.870s / OK |
| `G7-377-read_toml-c` | 0 | test_session_tool: Ran 76 tests in 43.840s / OK |

(For `G7-098`, `G7-103`, `G7-104` the context holds per-test failure messages but not the per-σ red totals, so the totals are given as lower bounds from the result lines. The σ names in §3 — `G7-029`, `-074`, `-075`, `-115`, `-150`, `-193`, `-194`, `-214`…`-216`, `-220`, `-226`, `-230`, `-232`, `-233`, `-279`…`-284`, `-305`…`-309`, `-330`, `-331`, `-392`, `-393` — each reddened 0.)

---

Cost: this worker only, about 0.60 M tokens — ≈ 0.55 M by the context counter when the first emission was written (2026-09-24 22:15 UTC) plus ≈ 0.05 M for this re-emission; no agents spawned. Local compute, serial on one worker id (first emission): the group's traced baseline 7.7 min (16:50:27Z–16:58:08Z) · E\* traced baseline 9.7 min (16:58:08Z–17:07:48Z) · phase 1, 402 mechanical σ, 74 min (17:10:36Z–18:24:32Z) + 78 min after the interruption (20:09:26Z–21:27:27Z) · targeted σ 19 min (18:24:32Z–18:43:23Z) + 4.6 min (21:27:34Z–21:32:11Z) · full E\* on three σ 28.3 min (21:32:11Z–22:00:31Z) · the group after 4.6 min (22:00:31Z–22:05:06Z) · E\* after 9.5 min (22:05:06Z–22:14:35Z). The re-emission ran no test and no σ (a git read of the test modules at `74c5ea62` only). Deliberately not done: σ on `scripts/land.sh`/`crucible/boot.sh` (outside the ruling's permitted files; never-line); the full E\* set on every reddening σ (≈ 315 × 9.6 min; replaced by the measured reach of §1b and three full runs, §1c); re-running the lost sweep (by instruction).
