*Offered copy (branch session GOAL [a03a17], 2026-09-26 01:10 IST): measured at `origin/main` `96a6c051` (25 September 2026) unless a branch is named inside; the record has since moved to `e04556f5` (journey 4 landed 01:02 IST on the 26th) — what aged is listed in `CROSSCHECK-2026-09-26.md`. 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4); nothing else differs from the report the agent wrote. Offered to the build session for its own verification, docket line and records landing; not landed by the offering hand.*

# JP-4 — The capability ledger, audited against the bytes

*Investigator JP-4 (Opus 5.5), report only; no agents spawned; nothing made, changed, committed or pushed. Repository `~/Work/Libration AI Platform`, `origin/main` fetched at 23:22 IST 2026-09-25: tip `96a6c05129f70a03cc4f224ec58ea096cd113305` ("evidence: journey 2's door (4552), the maker's report, the J-2 ledger rows, the log line") — the brief's `96a6c051`, unmoved. Every read and run was in a detached throwaway worktree of that tip, `~/Work/.libration-platform-worktrees/jp-4`, removed at the end. Walls kept: no walled path opened (every search excluded `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`); the vault not touched; no person-data met. The four columns are the founder's, as defined in the brief's COMMON; where a reading was needed I took the conservative one and say so.*

## 0. The account in one screen

- **The ledger's own counts are true.** 204 rows; GREEN 54, AMBER 58, RED 62, WAITS-FOUNDER 12, SCOPE-PHASE-2 12, SCOPE-PHASE-4 2, SCOPE-PHASE-5 3, SUPERSEDED 1 (`CAPABILITY_LEDGER.md:99-115`); the checker's `__main__` regenerates the block identically, and JP-4's independent parse agrees (§1).
- **Every citation resolves.** All 191 witness citations name a module, class and `def` that exist on `main`; all 204 evidence citations are tracked files on `main` (§3).
- **The suite is green on `main`, run by JP-4:** 129 of 129 test modules, 2549 tests, 0 red, one process per module under a private database (§1). CI's run on the same tip is green on all six shards and the console's vitest job.
- **In the founder's columns:** PROVEN 53 · BUILT, NOT PROVEN 58 · IN PROGRESS 1 · NOT STARTED 91 · superseded 1 (= 204).
- **Of the 54 GREEN rows, 53 meet the PROVEN bar and 1 (L-S5) does not**, on the conservative reading that every witness a row cites must be unhedged (§3). Every PROVEN row is a refusal, except the protect track (L-S7b). L-S5 (assign and coordinate) is GREEN in the ledger and falls only on the conservative reading. The other loop steps, all five journeys and every integration are AMBER or worse, most because their witness drives the published verifier's OpenSSL path that two doors could not verify on CI, or because they run over fake wires, a stubbed mind and a local test time-stamp authority.
- **What the PROVEN rows prove, and what they do not.** 34 of the 54 GREEN rows rest entirely on one door's re-run table (door 4522, reviewing the R-1 engine unit at `64b004d7`); 15 GREEN rows have no end-to-end (E\*) witness at all and are carried by carve-out tests, several of them direct library calls rather than a public entry (for example R-S4.packet's `compose_packet`, R-S7.emergency's `run_send` against a test adapter) (§7, §8).
- **Two rows are stale** (G-A15-b, R-S7b.store) and the checker cannot see it (§8).

## 1. The oracle run

**What ran, and why not the published form.** The brief prefers the oracle exactly as CI runs it (`.github/workflows/ai-code-gates.yml:104-108`: `SPINE_SHARDS=6 SPINE_SHARD_INDEX=k python evals/run_evals.py`, one job per shard). JP-4 did not run it: `run_evals.py` is the full oracle, which JP-4's standing walls forbid; and its `spine-statespec` row (`evals/statespec_shards.py`) overrides `SPINE_TEST_WORKER` with the shard index and names its containers `spine-intake-test-pg-1..6` machine-wide (`statespec_shards.py:351`, `:500`), while its `db-apply` row uses the fixed container `spine-scratch-pg` (`db/apply_harness.py:107`). Other workers' containers were live on this machine (`spine-intake-test-pg-4556`, `spine-intake-test-pg-4564`, `docker ps -a` at 23:26 IST). The brief's `SPINE_TEST_WORKER=jp4` cannot be used as written: `db_util.py:24` reads it with `int(...)`. JP-4 used worker **9404** → container `spine-intake-test-pg-9404`, port 14905 (`db_util.py:24-27`), unused before the run.

**What JP-4 ran instead — the same suite, CI's partition, serially:**
1. `/private/tmp/…/scratchpad/drive.py`: imports `evals/statespec_shards.py` (import only — `main()` is not called and no lock is taken), calls its own `discover()` and `partition(mods, 6)`, asserts `check_complete` is empty (129 modules; shard sizes 22/22/22/21/21/21), then runs every module **serially, one process each**: `SPINE_TEST_WORKER=9404 PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest packages.spine.tests.<module>` with `cwd` = the worktree, capturing stdout+stderr to a log and the exit status from `subprocess.run(...).returncode` (no pipe). Order: `test_capability_ledger`, then every module a GREEN row cites, then every module an AMBER row cites, then the rest in partition order. Started Fri Sep 25 23:26:07 IST 2026.
2. `python3 -B evals/check_pins.py` (run as `cd <worktree> && python3 -B evals/check_pins.py`; read-only; it needs the worktree as its directory). Exit 0.
3. The oracle's drift and Card guards only, by importing `evals/run_evals.py` and calling `run_drift_guard()` and `run_card_guard()` (not `main()`). Exit 0.
4. `python3 -B -m packages.spine.tests.test_capability_ledger` (the counts generator). Exit 0; output identical to `CAPABILITY_LEDGER.md:99-115`.
5. The console's vitest once: `npm --prefix <worktree>/web ci` (exit 0, 167 packages), then `npx vitest run` with `cwd` = `<worktree>/web`.

**Environment, and how it differs from CI.** macOS (Darwin 25.6.0), Python 3.14.3 (CI: 3.12), psycopg 3.3.4 / fastapi 0.141.1 / uvicorn 0.52.0 / httpx 0.28.1 (CI's pins; `procrastinate` is not installed here and nothing in `packages/` imports it), OpenSSL 3.6.3 (CI: the `ubuntu-24.04` image's, version not printed), node v26.0.0 (CI: 22). One module per process, where CI runs a shard's modules in one process — cross-module effects inside a shard are not exercised here.

**Results.**
```
• vision pin: ✓ intact
• contract pin: ✓ intact
• floors pin: ✓ intact
• §22 seal: ✓ intact (5 blocks)
• canonical set: ✓ all present
```
```
• drift: ✓ loop.sh
• drift: ✓ evals/run_evals.py
• drift: ✓ .github/workflows/ai-code-gates.yml
• drift: ✓ .gitignore
• drift: ✓ evals/statespec_shards.py
• card:  ✓ intact
drift_ok True card_ok True
```
Every module's result line (`module · CI shard · exit status · unittest's Ran line · verdict line · wall`), copied from `results.tsv`:
```
test_capability_ledger	shard2	rc=0	Ran 3 tests in 0.590s	OK	1.8s
test_access_matrix	shard6	rc=0	Ran 6 tests in 20.531s	OK	20.7s
test_api	shard2	rc=0	Ran 23 tests in 40.103s	OK	40.4s
test_cascade_cancel	shard4	rc=0	Ran 22 tests in 19.671s	OK	20.1s
test_channel_suppressions	shard6	rc=0	Ran 13 tests in 57.876s	OK	58.6s
test_consent_carveout	shard4	rc=0	Ran 2 tests in 29.089s	OK	29.5s
test_console_approve	shard5	rc=0	Ran 12 tests in 25.332s	OK	26.2s
test_console_dispatch	shard1	rc=0	Ran 23 tests in 27.209s	OK	27.6s
test_console_escalations	shard2	rc=0	Ran 20 tests in 22.175s	OK	23.0s
test_console_freeze	shard3	rc=0	Ran 15 tests in 21.036s	OK	21.9s
test_console_holds	shard4	rc=0	Ran 27 tests in 22.814s	OK	23.6s
test_console_instruction	shard5	rc=0	Ran 12 tests in 21.219s	OK	22.0s
test_console_ledger	shard6	rc=0	Ran 9 tests in 20.659s	OK	21.1s
test_console_quarantine	shard5	rc=0	Ran 25 tests in 23.406s	OK	24.3s
test_console_reject	shard6	rc=0	Ran 14 tests in 25.097s	OK	26.7s
test_console_route_guard	shard1	rc=0	Ran 7 tests in 0.025s	OK	0.9s
test_console_text_boundary	shard2	rc=0	Ran 8 tests in 25.482s	OK	26.4s
test_epoch_hold	shard2	rc=0	Ran 10 tests in 64.189s	OK	64.6s
test_fictional_register	shard3	rc=0	Ran 13 tests in 9.903s	OK	10.0s
test_lifecycle	shard5	rc=0	Ran 35 tests in 25.455s	OK	25.9s
test_living_loop	shard6	rc=0	Ran 20 tests in 45.388s	OK	46.1s
test_notice_page	shard6	rc=0	Ran 18 tests in 27.723s	OK	28.3s
test_notify_dispatch	shard3	rc=0	Ran 17 tests in 26.880s	OK	27.2s
test_notify_token	shard4	rc=0	Ran 20 tests in 24.043s	OK	24.2s
test_reason_visible	shard2	rc=0	Ran 22 tests in 46.800s	OK	47.3s
test_session	shard4	rc=0	Ran 18 tests in 20.615s	OK	21.2s
test_sms_inbound	shard1	rc=0	Ran 13 tests in 18.907s	OK	19.2s
test_stale_clock	shard3	rc=0	Ran 23 tests in 20.139s	OK	20.6s
test_stop_during_hold	shard5	rc=0	Ran 7 tests in 18.884s	OK	19.7s
test_tenancy_guard	shard2	rc=0	Ran 11 tests in 19.314s	OK	19.5s
test_triage_exits	shard2	rc=0	Ran 36 tests in 18.645s	OK	19.1s
test_verification	shard5	rc=0	Ran 20 tests in 20.208s	OK	20.6s
test_workorder	shard3	rc=0	Ran 75 tests in 21.602s	OK	21.9s
test_corpus	shard3	rc=0	Ran 53 tests in 35.569s	OK	35.9s
test_gate_shards	shard6	rc=0	Ran 15 tests in 4.803s	OK	4.9s
test_intake	shard4	rc=0	Ran 18 tests in 21.194s	OK	21.4s
test_journey_1_member_reports	shard6	rc=0	Ran 1 test in 24.031s	OK	24.8s
test_journey_2_operator_accepts	shard1	rc=0	Ran 1 test in 26.678s	OK	27.6s
test_journey_3_recipient_guided	shard2	rc=0	Ran 1 test in 32.095s	OK	32.6s
test_journey_5_verifier_establishes	shard3	rc=0	Ran 1 test in 20.971s	OK	21.5s
test_overlay_release	shard1	rc=0	Ran 8 tests in 20.019s	OK	20.3s
test_paging	shard2	rc=0	Ran 12 tests in 22.174s	OK	22.6s
test_pipeline	shard2	rc=0	Ran 83 tests in 80.205s	OK	80.5s
test_policy_floors	shard4	rc=0	Ran 5 tests in 21.125s	OK	21.5s
test_proof_verify	shard3	rc=0	Ran 14 tests in 26.438s	OK	26.7s
test_readability_floor	shard1	rc=0	Ran 4 tests in 0.020s	OK	0.1s
test_revoked_during_hold	shard6	rc=0	Ran 7 tests in 22.533s	OK	23.2s
test_route_properties	shard2	rc=0	Ran 26 tests in 24.136s	OK	24.4s
test_schema_immutability	shard4	rc=0	Ran 5 tests in 23.492s	OK	23.7s
test_send_worker	shard3	rc=0	Ran 20 tests in 22.708s	OK	23.0s
test_statespec	shard4	rc=0	Ran 33 tests in 3.567s	OK	3.7s
test_third_party_verifier	shard5	rc=0	Ran 21 tests in 37.359s	OK	37.8s
test_tsa_charter	shard3	rc=0	Ran 9 tests in 6.746s	OK	6.9s
test_worker_seams	shard3	rc=0	Ran 13 tests in 24.046s	OK	24.4s
test_confession	shard1	rc=0	Ran 53 tests in 31.835s	OK	32.2s
test_adapter_sources	shard1	rc=0	Ran 17 tests in 0.025s	OK	0.1s
test_campus_window	shard1	rc=0	Ran 6 tests in 19.589s	OK	19.8s
test_check_landing	shard1	rc=0	Ran 85 tests in 56.979s	OK	57.1s
test_console_lexicon	shard1	rc=0	Ran 19 tests in 0.647s	OK	0.7s
test_criteria_expand	shard1	rc=0	Ran 28 tests in 43.433s	OK	43.7s
test_drain_worker	shard1	rc=0	Ran 14 tests in 24.984s	OK	25.2s
test_graph_release	shard1	rc=0	Ran 24 tests in 19.199s	OK	19.4s
test_member_surface_floor	shard1	rc=0	Ran 5 tests in 0.002s	OK	0.1s
test_notice_templates	shard1	rc=0	Ran 47 tests in 124.065s	OK	124.4s
test_proof_export	shard1	rc=0	Ran 2 tests in 21.923s	OK	22.3s
test_route	shard1	rc=0	Ran 30 tests in 80.018s	OK	80.3s
test_send_deferral	shard1	rc=0	Ran 9 tests in 22.592s	OK	23.0s
test_taxonomy	shard1	rc=0	Ran 8 tests in 21.584s	OK	22.0s
test_triage	shard1	rc=0	Ran 19 tests in 24.094s	OK	24.4s
test_walk_join	shard1	rc=0	Ran 1 test in 20.065s	OK	20.5s
test_check_record	shard2	rc=0	Ran 2 tests in 0.169s	OK	0.3s
test_console_notices	shard2	rc=0	Ran 16 tests in 24.432s	OK	24.9s
test_criteria_people	shard2	rc=0	Ran 25 tests in 21.956s	OK	22.3s
test_health_seam	shard2	rc=0	Ran 31 tests in 22.224s	OK	22.7s
test_memberships	shard2	rc=0	Ran 13 tests in 20.734s	OK	21.0s
test_notify_compose	shard2	rc=0	Ran 24 tests in 44.296s	OK	44.7s
test_proof_merkle	shard2	rc=0	Ran 2 tests in 21.673s	OK	22.0s
test_send_policy	shard2	rc=0	Ran 10 tests in 22.740s	OK	23.1s
test_spend	shard2	rc=0	Ran 11 tests in 20.883s	OK	21.2s
test_walking_skeleton	shard2	rc=0	Ran 5 tests in 19.333s	OK	19.7s
test_appeal_permanence	shard3	rc=0	Ran 9 tests in 20.552s	OK	20.8s
test_cascade	shard3	rc=0	Ran 14 tests in 0.001s	OK	0.1s
test_client	shard3	rc=0	Ran 28 tests in 6.736s	OK	6.9s
test_console_panel_sentences	shard3	rc=0	Ran 16 tests in 0.098s	OK	0.2s
test_criteria_seal	shard3	rc=0	Ran 36 tests in 22.663s	OK	22.9s
test_human_act_actor	shard3	rc=0	Ran 10 tests in 21.302s	OK	22.0s
test_migration_release	shard3	rc=0	Ran 18 tests in 44.515s	OK	44.6s
test_pii	shard3	rc=0	Ran 14 tests in 21.532s	OK	21.9s
test_reassess	shard3	rc=0	Ran 4 tests in 21.109s	OK	21.5s
test_runs_domain_separation	shard3	rc=0	Ran 3 tests in 0.000s	OK	0.2s
test_tenant_coherence	shard3	rc=0	Ran 6 tests in 22.306s	OK	22.5s
test_console	shard4	rc=0	Ran 55 tests in 22.175s	OK	22.5s
test_archmap	shard4	rc=0	Ran 13 tests in 4.752s	OK	4.8s
test_console_posture	shard4	rc=0	Ran 11 tests in 19.386s	OK	19.6s
test_correction	shard4	rc=0	Ran 7 tests in 19.291s	OK	19.7s
test_crucible_boot	shard4	rc=0	Ran 38 tests in 60.139s	OK	60.2s
test_freeze	shard4	rc=0	Ran 14 tests in 20.331s	OK	20.6s
test_landing_control	shard4	rc=0	Ran 46 tests in 46.758s	OK	46.8s
test_migrations	shard4	rc=0	Ran 10 tests in 0.399s	OK	0.5s
test_provider	shard4	rc=0	Ran 12 tests in 18.925s	OK	19.3s
test_replay	shard4	rc=0	Ran 11 tests in 18.824s	OK	19.1s
test_terminal_organ	shard4	rc=0	Ran 23 tests in 24.926s	OK	25.4s
test_understand	shard4	rc=0	Ran 42 tests in 18.542s	OK	18.8s
test_damper	shard5	rc=0	Ran 60 tests in 28.025s	OK	28.2s
test_assignment	shard5	rc=0	Ran 28 tests in 19.101s	OK	19.4s
test_cascade_wire	shard5	rc=0	Ran 12 tests in 21.515s	OK	21.8s
test_criteria_declared	shard5	rc=0	Ran 26 tests in 18.892s	OK	19.1s
test_door_files	shard5	rc=0	Ran 9 tests in 0.004s	OK	0.1s
test_full_loop_rehearsal	shard5	rc=0	Ran 1 test in 19.041s	OK	19.5s
test_intake_interstitial	shard5	rc=0	Ran 4 tests in 17.876s	OK	18.2s
test_model_routing	shard5	rc=0	Ran 17 tests in 35.710s	OK	36.2s
test_oidc_expiry	shard5	rc=0	Ran 11 tests in 1.173s	OK	1.3s
test_prompts	shard5	rc=0	Ran 42 tests in 33.633s	OK	33.9s
test_provider_health	shard5	rc=0	Ran 5 tests in 16.592s	OK	16.8s
test_restore_reach	shard5	rc=0	Ran 16 tests in 16.567s	OK	16.8s
test_section22_seal	shard5	rc=0	Ran 12 tests in 0.341s	OK	0.4s
test_session_oidc	shard5	rc=0	Ran 40 tests in 35.463s	OK	36.0s
test_assignment_words	shard6	rc=0	Ran 5 tests in 16.096s	OK	16.3s
test_console_design	shard6	rc=0	Ran 20 tests in 0.132s	OK	0.2s
test_criteria_dedupe	shard6	rc=0	Ran 16 tests in 0.001s	OK	0.1s
test_door_verdict	shard6	rc=0	Ran 58 tests in 24.328s	OK	24.4s
test_openai_adapter	shard6	rc=0	Ran 27 tests in 0.156s	OK	0.3s
test_proof_chain	shard6	rc=0	Ran 2 tests in 17.319s	OK	17.6s
test_q34_q35	shard6	rc=0	Ran 3 tests in 16.588s	OK	17.0s
test_send_classes	shard6	rc=0	Ran 1 test in 16.773s	OK	17.0s
test_session_tool	shard6	rc=0	Ran 186 tests in 42.321s	OK	42.4s
test_suite_integrity	shard6	rc=0	Ran 6 tests in 28.186s	OK	28.3s
test_tranche_stop_law	shard6	rc=0	Ran 42 tests in 0.058s	OK	0.4s
test_walk_front	shard6	rc=0	Ran 5 tests in 18.853s	OK	19.2s
#DONE total_wall=3006.7s modules=129
```
- **Modules:** 129; **exit 0:** 129; **non-zero:** 0; **tests:** 2549 (sum of the Ran lines); **lines carrying `skipped`:** 0.
- **Red modules:** none.
- **Driver's own last lines:** `driver exit 0 · Sat Sep 26 00:16:14 IST 2026`.
- **vitest:** `npx vitest run` exit 0; `Test Files  10 passed (10)` · `Tests  281 passed (281)` · `Duration  30.34s (transform 1.89s, setup 0ms, import 4.74s, tests 75.54s, environment 12.22s)`; wall 32.2s
- **Total wall time of the module run:** 3006.7s (the driver's own clock).

**CI's run of the same tip, read from the API** (`gh api repos/librationhq/platform/actions/runs?head_sha=96a6c051…` and `…/runs/36145808852/jobs`), for comparison only — it is not JP-4's run and not a door's record:
```
36145808852	ai-code-gates	push	main	completed	success	2026-09-25T14:11:21Z	2026-09-25T14:25:01Z
108106571637	console witnesses (vitest)	completed	success	2026-09-25T14:11:26Z	2026-09-25T14:13:15Z
108106571717	shard 1 of 6	completed	success	2026-09-25T14:11:25Z	2026-09-25T14:23:27Z
108106571755	shard 3 of 6	completed	success	2026-09-25T14:11:25Z	2026-09-25T14:21:21Z
108106571765	shard 5 of 6	completed	success	2026-09-25T14:11:25Z	2026-09-25T14:22:59Z
108106571777	shard 4 of 6	completed	success	2026-09-25T14:11:25Z	2026-09-25T14:21:36Z
108106571936	shard 6 of 6	completed	success	2026-09-25T14:11:25Z	2026-09-25T14:18:09Z
108106571953	shard 2 of 6	completed	success	2026-09-25T14:11:26Z	2026-09-25T14:24:54Z
108111586448	success-condition (the oracle)	completed	success	2026-09-25T14:24:57Z	2026-09-25T14:25:00Z
108111625191	AI code review (advisory)	completed	skipped	2026-09-25T14:25:01Z	2026-09-25T14:25:00Z
```
Each shard log ends `== RESULT: GREEN ✅ ==` with `canon-pins`, `spine-statespec`, `db-apply` and the four wired GATE_CHECKS `✓ pass` and the two waived ones printed as waivers; the runner image is `ubuntu-24.04`. The vitest job printed `Test Files  10 passed (10)` and `Tests  281 passed (281)`. The logs print no per-module line (the shard runner's output is shown only on failure, `run_evals.py:282-288`).

## 2. Every row: id · state · column · reason

Column rules. **GREEN →** PROVEN when every cited witness exists on `main` and passes in JP-4's run, a cited door report on `main` shows its module run green at a tree where the witness's `def` already stood unchanged (or, for an August record with no pinned tree, at the commit that added the record), and **no cited witness is `HEDGED`**. The ledger's own rule is looser — "at least one witness is E\* or carve-out and is not `HEDGED`" (`CAPABILITY_LEDGER.md:65`), and a hedged witness "may be listed beside a clean one; it never carries a GREEN alone" (`test_capability_ledger.py:271-273`) — so on the ledger's reading L-S5 would be PROVEN; JP-4 takes the brief's stricter reading and says so. The rule the brief asks to be quoted: "at least one witness is E\* or carve-out and is not `HEDGED`" (`CAPABILITY_LEDGER.md:65`) and "**The hedge is never promoted.** A door's could-not-verify keeps a row AMBER." (`CAPABILITY_LEDGER.md:87`). **AMBER →** BUILT, NOT PROVEN, with the row's own missing piece, except the three `unsettled:` rows with no mechanism (NOT STARTED, conservative). **RED →** NOT STARTED, except G-A2-a (IN PROGRESS: built off `main`) and G-A15-b (BUILT, NOT PROVEN: the row is stale). **WAITS-FOUNDER →** NOT STARTED (the founder's act comes first). **SCOPE-PHASE-n →** NOT STARTED, except I-9 (the OIDC crossing is built and unconfigured). In the reason, "E\*" means a witness is named in the inventory's §3b list, "E\*?" that the list is partial for that module, "carve-out, not E\*" that no witness is E\*.

| id | state | column | reason |
|---|---|---|---|
| L-S1 | AMBER | BUILT, NOT PROVEN | only E* witness is HEDGED (loop-ends, OpenSSL 3.0.x); SMS path isolated only |
| L-S2 | AMBER | BUILT, NOT PROVEN | mind stubbed in the witness; last real-provider run 2026-08-26 passed 12 of 59 |
| L-S3 | AMBER | BUILT, NOT PROVEN | only witness HEDGED; human override is API-only, no screen (G-A7-a) |
| L-S4 | AMBER | BUILT, NOT PROVEN | only witness HEDGED (loop-ends test's verifier path) |
| L-S4.close | AMBER | BUILT, NOT PROVEN | loop test closes by stand-in; doors 4482/4495: resolve road 'written, not walked' |
| L-S5 | GREEN | BUILT, NOT PROVEN | conservative: cites HEDGED loop-ends witness; unhedged pair passes, DOOR-4522 green |
| L-S5.verify | AMBER | BUILT, NOT PROVEN | attestation built and witnessed; reporter ride-back (G-LS-1) and sample sends missing |
| L-S6 | AMBER | BUILT, NOT PROVEN | five of six steps; doubt-margin step 2 not invoked; only witness HEDGED |
| L-S7 | AMBER | BUILT, NOT PROVEN | fake wires only (ruling 71); no provider wired; only witness HEDGED |
| L-S7b | GREEN | PROVEN | passes here; door 4450/4522 ran module green, def unchanged; E*? |
| L-S8 | AMBER | BUILT, NOT PROVEN | local test authority only; no production signer (G-I-6g); witnesses HEDGED |
| AC-1 | AMBER | BUILT, NOT PROVEN | one scenario; β not walked; no real understanding or wire; floor UNMEASURED; HEDGED |
| AC-2 | AMBER | BUILT, NOT PROVEN | lock-1 type check off send path; G-1 not on main; policy floors unsettled; UNMEASURED |
| AC-3 | AMBER | BUILT, NOT PROVEN | isolated witnesses; exhaustive pair matrix (G-A3) missing; floor UNMEASURED |
| AC-4 | AMBER | BUILT, NOT PROVEN | retry ladder owed; SEC-5 open; floor UNMEASURED |
| AC-5 | AMBER | BUILT, NOT PROVEN | timed only in isolation on a stubbed call; campaign G-FM-1 waits founder |
| AC-6 | AMBER | BUILT, NOT PROVEN | 179 of 824 cases; no graded run since 2026-08-26; UNMEASURED |
| AC-7 | AMBER | BUILT, NOT PROVEN | automated axe/readability only; 10 acts lack screens; no assistive-technology run |
| AC-8 | AMBER | BUILT, NOT PROVEN | 4 of 6 gate checks wired, 2 waived; meta-suite (G-A8-a) missing |
| AC-9 | RED | NOT STARTED | no as-of query layer, no witness |
| AC-10 | AMBER | BUILT, NOT PROVEN | create lease only; resume, reaper, dead-letter not wired |
| AC-11 | AMBER | BUILT, NOT PROVEN | routing properties at depth 24 vs floor 2,000; recipient suite missing |
| AC-12 | AMBER | BUILT, NOT PROVEN | tamper refusals built (HEDGED); salted commitment, second signer, load legs missing |
| AC-13 | RED | NOT STARTED | no producer, no member record route; only the appeal table (0112) |
| AC-14 | AMBER | BUILT, NOT PROVEN | tripwire 2 of 12 lanes; reassess_notice has no production caller |
| AC-15 | AMBER | BUILT, NOT PROVEN | reopen performer + model co-gate only; merge, retention, restore, exit missing |
| AC-16 | AMBER | BUILT, NOT PROVEN | read half withholds; no elevation producer; export carries whole tenant chain |
| G-LS-1 | RED | NOT STARTED | ride-back ask not built; mechanism — |
| G-LS-2 | RED | NOT STARTED | ruling 76 story as one E* test: not built, not walked |
| G-LS-3 | AMBER | NOT STARTED | step 2 not invoked; Phase-1 scope unsettled (map §5 item 14); no mechanism |
| L-S4.machine-done | RED | NOT STARTED | row says 'not built as promised'; witness unit owed (ruling 115) |
| L-S7.zero-audience | RED | NOT STARTED | ruling 118's rest not built; mechanism — |
| G-A1-a | RED | NOT STARTED | scenario generator / 30-run harness not built |
| G-A1-b | RED | NOT STARTED | late_not_campus performer not built |
| G-A2-a | RED | IN PROGRESS | G-1+D10 built off main; door 4436 SAFE, bypass 4437 NO; waits founder act 10 |
| G-A2-b | RED | NOT STARTED | load_token not on the wire path |
| G-A2-c | RED | NOT STARTED | lock matrices and race harness not built |
| G-A2-d | AMBER | NOT STARTED | conservative: E5.3 floors exist, unsettled whether they are AC-2's lock 3 |
| G-A3 | RED | NOT STARTED | 0089 edge-list generator not built |
| G-A4-a | RED | NOT STARTED | SMS deflection seal and queued-web writer not built |
| G-A4-b | RED | NOT STARTED | retry ladder and SEC-5 limit not built |
| G-A4-c | RED | NOT STARTED | emergency_handoff artifact class not built |
| G-A4-d | RED | NOT STARTED | ~40-trace matrix not built |
| G-A6-a | AMBER | BUILT, NOT PROVEN | grade() partly built; no confusion matrix; no door cited (evidence empty) |
| G-A6-b | RED | NOT STARTED | 645 cases unauthored |
| G-A6-c | WAITS-FOUNDER | NOT STARTED | WAITS-FOUNDER: graded real-provider runs |
| G-A7-a | RED | NOT STARTED | screens for 10 API-only acts not built |
| G-A7-b | RED | NOT STARTED | browser-driven task scripts not built |
| G-A7-c | RED | NOT STARTED | WCAG matrix document not written |
| G-A7-d | WAITS-FOUNDER | NOT STARTED | WAITS-FOUNDER: professional auditor's manual runs |
| G-A8-a | RED | NOT STARTED | oracle meta-suite not built |
| G-A8-b | RED | NOT STARTED | injection corpus not built |
| G-A9-a | RED | NOT STARTED | as-of query layer not built |
| G-A9-b | RED | NOT STARTED | generative history harness not built |
| G-A9-c | RED | NOT STARTED | 23P01 leg not built |
| G-A10-a | RED | NOT STARTED | resume/ambiguity/reaper/dead-letter not wired |
| G-A10-b | RED | NOT STARTED | ambiguity reopen migration not built |
| G-A10-c | RED | NOT STARTED | U12 wire/event candidate not built |
| G-A10-d | RED | NOT STARTED | kill harness not built |
| G-A11-a | RED | NOT STARTED | property depth not raised |
| G-A11-b | RED | NOT STARTED | recipient-resolution property suite not built |
| G-A12-a | RED | NOT STARTED | salted commitment and second signer not built |
| G-A12-b | RED | NOT STARTED | tamper corpus not built |
| G-A13-a | WAITS-FOUNDER | NOT STARTED | WAITS-FOUNDER: member session and status door |
| G-A13-b | RED | NOT STARTED | appeal producer and route not built |
| G-A13-c | RED | NOT STARTED | departed-member door not built |
| G-A13-d | RED | NOT STARTED | post-shred answer not built |
| G-A13-e | RED | NOT STARTED | identity × record matrix not built |
| G-A14-a | RED | NOT STARTED | reassess_notice caller not built |
| G-A14-b | WAITS-FOUNDER | NOT STARTED | WAITS-FOUNDER: ten script lanes, native-speaker review |
| G-A14-c | RED | NOT STARTED | false-redirect ceiling not measured |
| G-A15-a | RED | NOT STARTED | merge performer not built |
| G-A15-b | RED | BUILT, NOT PROVEN | row STALE: U11i on main (worker.py:1246), door 4525 SAFE; row names no witness |
| G-A15-c | RED | NOT STARTED | retention performers not built |
| G-A15-d | RED | NOT STARTED | restore target not built |
| G-A15-e | WAITS-FOUNDER | NOT STARTED | WAITS-FOUNDER: tenant-exit ceremony (KEK act) |
| G-A15-f | RED | NOT STARTED | worst-night harness not built |
| G-A16-a | RED | NOT STARTED | elevation producer not built |
| G-A16-b | WAITS-FOUNDER | NOT STARTED | WAITS-FOUNDER: shield-officer seats |
| G-A16-c | RED | NOT STARTED | shielded export view not built |
| G-A16-d | RED | NOT STARTED | registry-matrix legs not built |
| G-J1-b | SUPERSEDED→G-J1-b2 | — (superseded) | superseded by G-J1-b2 (ruling 116); counted there |
| G-J4-a | RED | NOT STARTED | door 4447 A2: ship infra/migrate.py or state host prerequisite — open |
| G-J4-b | RED | NOT STARTED | no process-level (uvicorn + worker) E* test |
| G-J4-c | RED | NOT STARTED | no watcher on last_beat_at |
| G-J5-c | RED | NOT STARTED | public verifier mirror not synced with P-1…P-2d (network act) |
| G-I-1g | WAITS-FOUNDER | NOT STARTED | WAITS-FOUNDER: Twilio account and toll-free verification |
| G-I-2g | RED | NOT STARTED | Twilio form-body webhook + signature not built (after G-I-1g) |
| G-I-3g | WAITS-FOUNDER | NOT STARTED | WAITS-FOUNDER: SES domain |
| G-I-4g | RED | NOT STARTED | SNS signature validation not built (after G-I-3g) |
| G-I-6g | WAITS-FOUNDER | NOT STARTED | WAITS-FOUNDER: TSA pair, ceiling, authority's name |
| G-I-7g | WAITS-FOUNDER | NOT STARTED | WAITS-FOUNDER: funded key and monthly ceiling |
| G-FM-1 | WAITS-FOUNDER | NOT STARTED | WAITS-FOUNDER: AC-5 campaign on the pinned box |
| G-FM-2 | WAITS-FOUNDER | NOT STARTED | WAITS-FOUNDER: AC-12 throughput run on the pinned box |
| G-FM-3 | RED | NOT STARTED | anchor-freshness measurement not run (rides G-FM-2) |
| G-FM-4 | RED | NOT STARTED | restore leg not timed (rides G-A15-d) |
| J-1 | AMBER | BUILT, NOT PROVEN | no member follow-up route; rehearsal witness HEDGED; door 4550 SAFE (after a REFUSED round) |
| J-2 | AMBER | BUILT, NOT PROVEN | ten console acts have no screen; witnesses HEDGED; door 4552 SAFE (after REFUSED round) |
| J-3 | AMBER | BUILT, NOT PROVEN | fake wires only; no reply path; page has no content; HEDGED; door 4551 SAFE |
| J-4 | AMBER | BUILT, NOT PROVEN | send crash, restore unhandled; no door ran uvicorn; witness drives neither outage nor restart |
| J-5 | AMBER | BUILT, NOT PROVEN | as-of question unaskable (AC-9); witnesses HEDGED; door 4549 SAFE |
| J-1.distress | AMBER | BUILT, NOT PROVEN | SMS tripwire card dead-ends; retry ladder, SMS seal, 10 lanes, SEC-5 missing |
| J-1.ambiguity | AMBER | BUILT, NOT PROVEN | API only, no screen; U3 abstention not walked |
| J-all.inaccessible | AMBER | BUILT, NOT PROVEN | automated scans only; no assistive-technology run; ten acts no screen |
| J-1.interrupted | RED | NOT STARTED | no member session or status door; rehearsal witnesses the absence only |
| J-2.interrupted | AMBER | BUILT, NOT PROVEN | no server-side revocation: a copied token outlives logout |
| J-2.unavailable | AMBER | BUILT, NOT PROVEN | pager is a seam; no seat binding; backup seat missing; ack arm not walked |
| J-3.stale-approval | AMBER | BUILT, NOT PROVEN | fence partly isolated; G-1 not on main; J-3 witness HEDGED |
| J-3.delivery | AMBER | BUILT, NOT PROVEN | ambiguous send never reconciled; no reaper/dead-letter; holds fixture-only |
| J-all.privacy | AMBER | BUILT, NOT PROVEN | no elevation producer; door 4550 measured export giving any seat reporters' contacts |
| J-1.appeals | RED | NOT STARTED | nothing produces an appeal; absence witnessed only |
| G-J1-b2 | RED | NOT STARTED | email opt-out link and its witness not built |
| J-1.outsider | RED | NOT STARTED | reopen_verdict_error not performed; not walked |
| I-1 | AMBER | BUILT, NOT PROVEN | [seam] nothing can reach a phone; fakes under tests only; witness HEDGED |
| I-2 | AMBER | BUILT, NOT PROVEN | [fake] JSON not Twilio's form body; unauthenticated in the sandbox |
| I-3 | AMBER | BUILT, NOT PROVEN | [seam] no SES adapter; fakes only; witness HEDGED |
| I-4 | AMBER | BUILT, NOT PROVEN | [sandbox] unauthenticated; SES never drove it |
| I-5 | AMBER | BUILT, NOT PROVEN | [test-TSA] both witnesses HEDGED; test_worker_seams isolated |
| I-6 | AMBER | BUILT, NOT PROVEN | [charter] no production signer; offline re-verification only; HEDGED |
| I-7 | AMBER | BUILT, NOT PROVEN | [unconfigured] mind off until founder's funded key; last real run 12/59 passed |
| I-8 | AMBER | BUILT, NOT PROVEN | [stub] CMMS stub can never return Created; witness isolated |
| I-9 | SCOPE-PHASE-2 | BUILT, NOT PROVEN | OIDC crossing built, witnessed (door 4472), unconfigured; SSO proper is Phase 2 |
| I-10 | AMBER | BUILT, NOT PROVEN | [seam] pager channel is a seam; claims only that the law ran |
| I-11 | AMBER | BUILT, NOT PROVEN | [standalone] witnesses HEDGED; public mirror not synced (G-J5-c) |
| I-12 | SCOPE-PHASE-2 | NOT STARTED | Phase 2: cloud is reviewed text, not an act |
| I-13 | SCOPE-PHASE-2 | NOT STARTED | Phase 2: SIS adapters demand-pulled, absent |
| R-S1.body | GREEN | PROVEN | passes here; door 4472 ran module green, def unchanged; E* |
| R-S1.forged | GREEN | PROVEN | passes here; door 4472 ran module green, def unchanged; E* |
| R-S1.oversize | GREEN | PROVEN | passes here; door 4472 ran module green, def unchanged; E* |
| R-S1.deflection | GREEN | PROVEN | passes here; door 4472 ran module green, def unchanged; E* |
| R-S1.handoff | GREEN | PROVEN | passes here; door 4472 ran module green, def unchanged; E* |
| R-S1.handoff-state | AMBER | BUILT, NOT PROVEN | witnesses isolated (library calls), not E* |
| R-S1.sms-stop | GREEN | PROVEN | passes here; door 4455 ran module green, def unchanged; carve-out, not E* |
| R-S1.sms-body | AMBER | BUILT, NOT PROVEN | witness isolated: not E*, not carved out (row's own words) |
| R-S2.funded-key | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; carve-out, not E* |
| R-S2.spend | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; carve-out, not E* |
| R-S2.malformed | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; carve-out, not E* |
| R-S2.pin | AMBER | BUILT, NOT PROVEN | witness isolated; evidence an August record |
| R-S3.session | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E* |
| R-S3.state | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E* |
| R-S3.blank | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E*? |
| R-S3.safety | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E* |
| R-S3.overlay | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E* |
| R-S4.lease | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; carve-out, not E* |
| R-S4.packet | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; carve-out, not E* |
| R-S5.seat | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E* |
| R-S5.second | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E*? |
| R-S5.other-seat | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E* |
| R-S5.session | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E*? |
| R-S5.tenant | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E* |
| R-S5.body | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E*? |
| R-S5.attest-code | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E* |
| R-S5.open-escalation | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E* |
| R-S7.approve | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E* |
| R-S7.epoch | GREEN | PROVEN | passes here; door 4464/redoor-d122 ran module green, tree unpinned (Aug record); carve-out, not E* |
| R-S7.token | GREEN | PROVEN | passes here; door redoor-d122 ran module green, tree unpinned (Aug record); carve-out, not E* |
| R-S7.freeze | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E* |
| R-S7.reject | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E*? |
| R-S7.stop | GREEN | PROVEN | passes here; door 4464 ran module green, def unchanged; carve-out, not E* |
| R-S7.emergency | GREEN | PROVEN | passes here; door 4464 ran module green, def unchanged; carve-out, not E* |
| R-S7.expired | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E* |
| R-S7.rail | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E* |
| R-S7.instruction | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E* |
| R-S7.webhook | GREEN | PROVEN | passes here; door 4472 ran module green, def unchanged; E* |
| R-S7.ceiling | AMBER | BUILT, NOT PROVEN | witnesses isolated; exhaustive matrix is G-A3 |
| R-S7.page | GREEN | PROVEN | passes here; door 4464 ran module green, def unchanged; E* |
| R-S7b.holds | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E*? |
| R-S7b.discharge | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E* |
| R-S7b.reject-draft | GREEN | PROVEN | passes here; door 4450/4522 ran module green, def unchanged; E*? |
| R-S7b.reopen | GREEN | PROVEN | passes here; door 4471/4522 ran module green, def unchanged; E*? |
| R-S7b.store | RED | NOT STARTED | no DB CHECK for I1/I5; engine refuses instead (R-S7b.holds); map §5 item 7 |
| R-S8.tamper | AMBER | BUILT, NOT PROVEN | every witness HEDGED (OpenSSL 3.0.x could-not-verify) |
| R-S8.truncation | AMBER | BUILT, NOT PROVEN | every witness HEDGED |
| R-S8.export-gate | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E* |
| R-S8.immutable | AMBER | BUILT, NOT PROVEN | no tracked record names the module green (redoor-d124:67) |
| R-S8.egress | AMBER | BUILT, NOT PROVEN | every witness HEDGED |
| R-OP.session | GREEN | PROVEN | passes here; door 4472 ran module green, def unchanged; E* |
| R-OP.census | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; carve-out, not E* |
| R-OP.text | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E* |
| R-OP.reason | GREEN | PROVEN | passes here; door 4472 ran module green, def unchanged; E* |
| R-OP.names | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E*? |
| R-OP.quarantine | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E* |
| R-OP.escalation | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; E* |
| R-ALL.tenancy | GREEN | PROVEN | passes here; door 4522 ran module green, def unchanged; carve-out, not E* |
| R-ALL.roles | GREEN | PROVEN | passes here; door door-page-lane ran module green, tree unpinned (Aug record); carve-out, not E* |
| R-ALL.person-data | GREEN | PROVEN | passes here; door 4430 ran module green, def unchanged; carve-out, not E* |
| R-ALL.shield | GREEN | PROVEN | passes here; door 4472 ran module green, def unchanged; carve-out, not E* |
| SC-standing | RED | NOT STARTED | Phase 1 by ruling 113; nothing built |
| SC-P1.dependency-register | RED | NOT STARTED | register is a stub (3_Engineering.md:2156) |
| SC-P1.judge-charter | AMBER | NOT STARTED | charter unwritten; not due until a judging feature (waiver run_evals.py:158) |
| SC-P2.sso | SCOPE-PHASE-2 | NOT STARTED | Phase 2 |
| SC-P2.cmms-live | SCOPE-PHASE-2 | NOT STARTED | Phase 2 |
| SC-P2.sis | SCOPE-PHASE-2 | NOT STARTED | Phase 2 |
| SC-P2.reach | SCOPE-PHASE-2 | NOT STARTED | Phase 2 |
| SC-P2.redaction-eval | SCOPE-PHASE-2 | NOT STARTED | Phase 2 |
| SC-P2.criteria-v2 | SCOPE-PHASE-2 | NOT STARTED | Phase 2 |
| SC-P2.graph-pipeline | SCOPE-PHASE-2 | NOT STARTED | Phase 2 |
| SC-P2.hecvat-vpat | SCOPE-PHASE-2 | NOT STARTED | Phase 2 |
| SC-P2.threat-model | SCOPE-PHASE-2 | NOT STARTED | Phase 2 |
| SC-P4.kill-drill | SCOPE-PHASE-4 | NOT STARTED | Phase 4 |
| SC-P4.live-delivery | SCOPE-PHASE-4 | NOT STARTED | Phase 4 |
| SC-P5.wedges | SCOPE-PHASE-5 | NOT STARTED | Phase 5 |
| SC-P5.perception | SCOPE-PHASE-5 | NOT STARTED | Phase 5 |
| SC-P5.multilingual | SCOPE-PHASE-5 | NOT STARTED | Phase 5 by ruling 113 |

## 3. Totals, and the GREEN crosswalk

| column | rows |
|---|---|
| NOT STARTED | 91 |
| BUILT, NOT PROVEN | 58 |
| PROVEN | 53 |
| IN PROGRESS | 1 |
| — (superseded) | 1 |
| **total** | **204** |

By ledger state (rows per column):
- **AMBER:** BUILT, NOT PROVEN 55, NOT STARTED 3
- **GREEN:** BUILT, NOT PROVEN 1, PROVEN 53
- **RED:** NOT STARTED 60, IN PROGRESS 1, BUILT, NOT PROVEN 1
- **WAITS-FOUNDER:** NOT STARTED 12
- **SUPERSEDED:** — (superseded) 1
- **SCOPE-PHASE-2:** BUILT, NOT PROVEN 1, NOT STARTED 11
- **SCOPE-PHASE-4:** NOT STARTED 2
- **SCOPE-PHASE-5:** NOT STARTED 3

**The GREEN crosswalk (54 rows).**
- **PROVEN: 53.** Each: every witness exists on `main` (module, class, `def`, by syntax tree and by `grep`) and passed in JP-4's run; a cited door or record on `main` holds a green run line for each witness module; each witness's `def` stood byte-identical to `main`'s at that door's tree (doors 4522 `64b004d7`, 4472 `2964a05c`, 4455 `8f831ce3`, 4464 `298078c5`, 4450 `5e44bab4`, 4471 `92bed13b`, 4430 `3d713137` — trees read from the door files and the ledger's list, `CAPABILITY_LEDGER.md:10-27`), or, for the three rows on August records (R-S7.epoch in part, R-S7.token, R-ALL.roles), existed at the commit that added the record; and none is `HEDGED`.
- **BUILT, NOT PROVEN: 1** — L-S5: cites the `HEDGED` loop-ends witness beside two unhedged ones (conservative reading, above). By cause: HEDGED 1 · no door citation 0 · witness missing 0 · witness red 0 · witness module not run 0.
- **Door verdicts behind the GREEN rows, as the doors wrote them:** `DOOR-4522.md:19` "**SAFE: no BEHAVIOUR or SECURITY defect found.**"; `DOOR-4472.md:413` `SAFE`; `DOOR-4455.md:208` `SAFE`; `DOOR-4464.md:361` `SAFE`; `DOOR-4450.md:364` `SAFE`; `DOOR-4471.md:430` `SAFE`; `DOOR-4430.md:471` `SAFE` (after a `REFUSED` round at `:239`). The August records carry no verdict word.
- **Caveats that do not change the column but belong in the account:** 34 GREEN rows rest entirely on door 4522's re-run of "every law each door drove" at `64b004d7`, a tree that is not an ancestor of `main` (`DOOR-4522.md:88-135`; `CAPABILITY_LEDGER.md:27`); 15 GREEN rows have no E\* witness and rest on carve-out tests (R-S1.sms-stop, R-S2.funded-key, R-S2.spend, R-S2.malformed, R-S4.lease, R-S4.packet, R-S7.epoch, R-S7.token, R-S7.stop, R-S7.emergency, R-OP.census, R-ALL.tenancy, R-ALL.roles, R-ALL.person-data, R-ALL.shield); 11 more cannot be settled from the landed inventory (§9).

**Static checks over all rows (method step 1).** Witness citations: 191; every one names an existing module, class and `def` on `main` — misses 0. Evidence citations: 204; every one is tracked on `main` — misses 0. Evidence that does not mention a cited witness module (whole-token search), all on AMBER rows: AC-3 (`test_cascade_cancel`), AC-5 (`test_pipeline`), AC-16 (`test_access_matrix`, `test_api`), J-all.privacy, R-S8.tamper, R-S8.truncation (`test_journey_5_verifier_establishes`), I-4, R-S7.ceiling (`test_cascade_cancel`), I-7 (`test_living_loop`) — 10 row-module pairs. G-A6-a (AMBER) cites no evidence at all.

## 4. The WAITS-FOUNDER rows, verbatim (12)

These are the founder's holds; the capability cell is copied byte for byte from `exchange/CAPABILITY_LEDGER.md` at `96a6c051`, with its line.

- **G-A6-c** (`CAPABILITY_LEDGER.md:166`; evidence `evidence/maps/sweep-2-founder-dependencies-2026-09-24.md`): The graded runs on the real provider
- **G-A7-d** (`CAPABILITY_LEDGER.md:170`; evidence `evidence/maps/sweep-2-founder-dependencies-2026-09-24.md`): The 72 manual runs by the professional auditor, over 4 assistive-technology pairs
- **G-A13-a** (`CAPABILITY_LEDGER.md:184`; evidence `evidence/maps/sweep-2-founder-dependencies-2026-09-24.md`): Member session, and the member's own record and status door (U7). Member authentication beyond `unverified` (Q-36) is his
- **G-A14-b** (`CAPABILITY_LEDGER.md:190`; evidence `evidence/maps/sweep-2-founder-dependencies-2026-09-24.md`): The ten missing script lanes (2,372 utterances), and the affirmative-control and forced-refusal legs as a lane runner. The native-speaker review is his (ruling 84)
- **G-A15-e** (`CAPABILITY_LEDGER.md:196`; evidence `evidence/maps/sweep-2-founder-dependencies-2026-09-24.md`): The tenant-exit ceremony with the held/discovery carve-out (W8-1). The KEK act is his
- **G-A16-b** (`CAPABILITY_LEDGER.md:199`; evidence `exchange/RULINGS_2026-09-24.md`): The shield-officer seat and its named-backup seat. Both are his to create (ruling 75)
- **G-I-1g** (`CAPABILITY_LEDGER.md:207`; evidence `evidence/maps/sweep-2-founder-dependencies-2026-09-24.md`): [absent] The Twilio adapter behind `SmsAdapter`, witnessed against a local fake that stalls, refuses and dies. It waits on his Twilio account and toll-free verification (ruling 85)
- **G-I-3g** (`CAPABILITY_LEDGER.md:209`; evidence `evidence/maps/sweep-2-founder-dependencies-2026-09-24.md`): [absent] The SES adapter, with fictional mail to his verified recipient only (ruling 97). It waits on his domain (ruling 85)
- **G-I-6g** (`CAPABILITY_LEDGER.md:211`; evidence `evidence/maps/sweep-2-founder-dependencies-2026-09-24.md`): [absent] A production signer: RFC-3161 over HTTP to the authority he names, with the CA pin. It waits on the TSA pair (F-7), and on the ceiling and the authority's name under ruling 111
- **G-I-7g** (`CAPABILITY_LEDGER.md:212`; evidence `evidence/maps/sweep-2-founder-dependencies-2026-09-24.md`): [absent] The real mind in a running process, with one rehearsal recorded under law 2. It waits on the funded key and the monthly ceiling (F-5)
- **G-FM-1** (`CAPABILITY_LEDGER.md:213`; evidence `evidence/maps/sweep-2-founder-dependencies-2026-09-24.md`): The AC-5 campaign: a separate load generator, a fault-injecting provider (five shapes, two modes), and 200 timed reports × 3 runs with the worst graded, on the pinned box whose pins are his
- **G-FM-2** (`CAPABILITY_LEDGER.md:214`; evidence `evidence/maps/sweep-2-founder-dependencies-2026-09-24.md`): The AC-12 throughput and contention run: 2,000 ev/s × 60 min on a hot tenant while 3 others hold their rate, with preload, 3 runs, on the pinned box whose pins are his

The checker allows WAITS-FOUNDER only on the map's thirteen F-gated gaps (`test_capability_ledger.py:226-228`); the thirteenth, G-J1-b, is now SUPERSEDED→G-J1-b2 (ruling 116). Three RED rows wait behind these: G-I-2g (after G-I-1g), G-I-4g (after G-I-3g) and G-FM-3 (throughout G-FM-2); J-2.unavailable (AMBER) names G-A16-b as its missing backup seat.

## 5. The 62 RED rows, grouped by cause

A RED row names no mechanism on `main` (the checker refuses RED over a built mechanism unless the capability says the unit is in flight, `test_capability_ledger.py:645-648`). Grouped by what the record says the cause is; every row is in exactly one group.

**(a) A defect or open finding a door recorded — 1 row.**
- **G-J4-a** — door 4447's advisory 2 (non-blocking; the door's verdict on U2 was `SAFE`, `DOOR-4447.md:218`): "U2: new prerequisites on the release host. python3 must be on PATH, and `infra/migrate.py` must travel with `migrate.sh`. The image does not ship `infra/` (Dockerfile:89 copies only `packages/`…). If anything is missing the step fails closed." (`DOOR-4447.md:199`).

**(b) Built, but not on `main` — or on `main` and the row is stale — 2 rows.**
- **G-A2-a** — G-1 and D10 built jointly off `main`; "door SAFE; bypass door NO; lands after your act 10 (CI needs the Node step)" (`exchange/digests/2026-09-24.md:14`); the cost ledger names door 4436 "(SAFE; 7 advisories…)" and bypass door 4437 "(NO: no check weakened/skipped/bypassed; one pre-existing bypass noted, §4)" (`exchange/digests/cost-ledger-2026-09-24.md:19-20`). No `G-1` landing is in `main`'s log. Whether act 10 has since happened is not established by JP-4 (§9).
- **G-A15-b** — the row says U11i is "in flight … not on `main`"; U11i is on `main` with door 4525 `SAFE` (§8 item 7). The row is stale, not unbuilt.

**(c) Built in part; the end-to-end walk is what is missing — 1 row.**
- **G-LS-2** — ruling 76's accessible-entrance story as one E\* test from `POST /api/reports` to `resolved` "by beats and routes only (the console close, no protect `UPDATE`, a fresh tenant), judged GREEN by the published CLI". Its parts are AMBER rows (L-S1…L-S8); the one walk is not written.

**(d) New work owed by the founder's rulings of 2026-09-25 — 5 rows** (ruling numbers from the rows' own text; each cites `exchange/RULINGS_2026-09-25.md`, except SC-standing which cites none).
- **SC-standing** (ruling 113: the member's standing surface is Phase 1); **L-S4.machine-done** (ruling 115: "Not built as promised … a witness unit is owed"); **G-J1-b2** (ruling 116: email opt-out per channel; "Not built"); **J-1.outsider** (ruling 117: "nothing performs the statespec's `reopen_verdict_error` yet"); **L-S7.zero-audience** (ruling 118).

**(e) A network act not taken — 1 row.**
- **G-J5-c** — "Sync the public verifier mirror with P-1 … P-2d (docket item 4). This is a network act." JP-4 did not inspect the public mirror (§9).

**(f) Not built, and whether it is owed is an open question — 1 row.**
- **R-S7b.store** — the database refusing a terminal while an audience is owed (I1) or a notice is live (I5). The engine refuses both today (R-S7b.holds is GREEN); the store does not. "Whether it is owed is map §5 item 7. Migrations' CHECKs are the hand's side (ruling 100), so a presumed ruling may supersede this row."

**(g) Not built — 51 rows.** The capability-map gaps and the unbuilt acceptance criteria: AC-9, AC-13, G-LS-1, G-A1-a, G-A1-b, G-A2-b, G-A2-c, G-A3, G-A4-a, G-A4-b, G-A4-c, G-A4-d, G-A6-b, G-A7-a, G-A7-b, G-A7-c, G-A8-a, G-A8-b, G-A9-a, G-A9-b, G-A9-c, G-A10-a, G-A10-b, G-A10-c, G-A10-d, G-A11-a, G-A11-b, G-A12-a, G-A12-b, G-A13-b, G-A13-c, G-A13-d, G-A13-e, G-A14-a, G-A14-c, G-A15-a, G-A15-c, G-A15-d, G-A15-f, G-A16-a, G-A16-c, G-A16-d, G-J4-b, G-J4-c, G-I-2g, G-I-4g, G-FM-3, G-FM-4, J-1.interrupted, J-1.appeals, SC-P1.dependency-register (51 rows).
Of these, four wait on another row: G-I-2g "comes after G-I-1g" and G-I-4g "comes after G-I-3g" (both of those WAITS-FOUNDER); G-FM-3 is "measured throughout G-FM-2" (WAITS-FOUNDER); G-FM-4 "rides G-A15-d".

**Superseded:** none of the 62 RED rows is superseded. The one SUPERSEDED row, G-J1-b, points at G-J1-b2, which is RED and carries its work (the pinned pair, `test_capability_ledger.py:243-246`).

## 6. The scope rows, by phase

The `scope` class holds 17 rows; the SCOPE-PHASE-n states also number 17 (12 + 2 + 3), but they are not the same 17: three `scope` rows are Phase 1 (RED or AMBER), and three `integration` rows carry SCOPE-PHASE-2.

| phase | rows (state) | what the phase is |
|---|---|---|
| **1 — the walking skeleton** | SC-standing (RED), SC-P1.dependency-register (RED), SC-P1.judge-charter (AMBER, `unsettled:`) | "one ADA/access-outage report through all eight steps, honestly, on the synthetic campus"; non-goals "no real campus data, no SMS/push, no live CMMS, no SSO (local auth), no Perception" (`GROUNDWORK.md:206-222`); the contract's deliverable, "Acceptance = AC-1..16, each an oracle check, at the RATIFIED floors" (`CAMPAIGN_CONTRACT.md:17-25`). SC-standing is Phase 1 by ruling 113. The dependency register is "live from Phase 1" (`GROUNDWORK.md:400`) and a stub (`3_Engineering.md:2156`). The Judge-Agent charter is owed "before any feature that judges a person — no such feature exists in Phases 1–4 by design" (`GROUNDWORK.md:402-403`). |
| **2 — pilot-able** | SC-P2.sso, SC-P2.cmms-live, SC-P2.sis, SC-P2.reach, SC-P2.redaction-eval, SC-P2.criteria-v2, SC-P2.graph-pipeline, SC-P2.hecvat-vpat, SC-P2.threat-model; I-9 (OIDC crossing, built, unconfigured), I-12 (cloud), I-13 (SIS) — all SCOPE-PHASE-2 | SSO, the first live CMMS adapter against a vendor sandbox, demand-pulled SIS, SMS and push reach with the CSP bake-off, the redaction eval, criteria engine v2, the graph pipeline on real documents, HECVAT/VPAT, threat-model drills; "*Exit:* the §7.5 'first real campus, shadow' gate is fully satisfiable" (`GROUNDWORK.md:352-377`). |
| **3 — shadow pilot** | none | "Real reports read-only beside the campus's existing process; **zero sends**" (`GROUNDWORK.md:379-384`). No ledger row names Phase 3. JP-4's reading, not the record's: Phase 3 is field work, and the contract keeps field acceptance separate from software completion (`CAMPAIGN_CONTRACT.md:212`). |
| **4 — limited live** | SC-P4.kill-drill, SC-P4.live-delivery (SCOPE-PHASE-4) | "first real sends on the ADA/access wedge … kill switch + serious-event transition drilled, delivery-state measurement live" (`GROUNDWORK.md:386-392`). |
| **5 — expand** | SC-P5.wedges, SC-P5.perception, SC-P5.multilingual (SCOPE-PHASE-5) | second campus, adjacent wedges on the same four objects, Perception only on the founder's wedge-proof judgment (`GROUNDWORK.md:394-398`); multilingual intake is Phase 5 by ruling 113, "not built before the completion claim". |

**What "the committed scope" means for completion is open, and the founder's.** The software-sequence amendment lets Phases 1–5's functional software be built before the examination (`CAMPAIGN_CONTRACT.md:208`); the ledger names the open question — "Is 'the committed scope' Phase 1 alone, or all of §6's functional software (Phases 1–5)? That is the capability map's §5 item 26, and it is his" (`CAPABILITY_LEDGER.md:94`). Under either reading, 60 of the 62 RED rows are Phase-1 rows by the checker's own rule (every `ac`, `loop`, `journey`, `refusal` row and every map gap is Phase 1, `test_capability_ledger.py:231-234`); the other two are the Phase-1 `scope` rows SC-standing and SC-P1.dependency-register.

## 7. What the ledger's own checker enforces, and what it does not

`packages/spine/tests/test_capability_ledger.py` (1,258 lines at `96a6c051`) parses the table and refuses the ways the ledger can lie. It is static: it imports mechanisms and reads the app's route table, the beat's organ calls, migration files and `git ls-files`; it never runs a witness (`test_capability_ledger.py:182-184`). It passed in JP-4's run (`test_capability_ledger shard2 rc=0 Ran 3 tests … OK`), and its `__main__` reproduces the `## Counts` block byte for byte (§1).

**Enforced (rules 1–24, `test_capability_ledger.py:11-127`; the checks at `:335-759`):**
- **Shape (rules 1, 23, 24).** Exactly one table with the fixed eight-column header; every row has eight cells; no row stranded after the table, no bar-less row, no second table, fence, HTML table or display math anywhere outside the one table and the counts block.
- **Vocabulary (rules 2, 18).** Ids unique and well formed; the class is the one the id names (`ID_CLASS`, `:266-268`); states only GREEN, AMBER, RED, WAITS-FOUNDER, SCOPE-PHASE-2..5, SUPERSEDED→id.
- **Existence (rules 3, 4).** Each witness's module, class and `def` exist, read by syntax tree (`:537-561`); each mechanism imports, or is a route the app serves, an organ `worker.beat` runs, or a migration file (`:507-534`).
- **Floors (rule 5).** A measured floor needs a tracked record under `evidence/floors/`; an `ac` row is never `n/a`. (No floor record exists; every `ac` row is `UNMEASURED`.)
- **GREEN (rules 6, 13–16, 20).** A GREEN row needs a mechanism, a witness, tracked evidence and a floor that is not `UNMEASURED`; not every witness may be `HEDGED` (`:671-673`); and for **each witness module** some cited evidence file must hold a line naming the module as a whole token beside `OK`/`Ran N tests`/`rc=0`/`all OK` in the same segment, with no `FAIL`, `ERROR`, `errors=`, `skipped=`, `Ran 0 tests` or `not OK` on that line (`_ran_green`, `:314-318`; `:674-678`).
- **Evidence (rule 12).** Relative, tracked (`git ls-files`), never behind a wall (`tools/session.py` `NEVER_OPEN`).
- **Integrations (rule 7).** The `[tag]` is a whole word in the mechanism's docstring; `[real]`/`[qualified]` is refused while the docstring says fake/stub/seam/test-TSA/unconfigured/sandbox/simulator.
- **Counts (rule 8)** equal the counts recomputed from the table.
- **States earned (rules 9, 11, 17, 19, 21).** AMBER needs a mechanism and a witness, or an `unsettled:` reason on one of the three pinned `UNSETTLED` rows (`:238`); RED may not name a mechanism unless its capability says "in flight", "not on `main`" or "unlanded" (`IN_FLIGHT`, `:283`); WAITS-FOUNDER only on the thirteen pinned F-gated gaps (`:226-228`); SCOPE-PHASE-n never on `ac`/`loop`/`journey`/`refusal` rows or map gaps, never on `SC-standing`; a supersession needs the target to say `supersedes <id>` and to be neither RED nor superseded, except the one pinned pair G-J1-b → G-J1-b2 (`:243-246`).
- **Scope cannot shrink by omission (rule 10).** Every AC the floors file ratifies has a row.
- **No row deleted (rule 22).** Every id is a line of `exchange/CAPABILITY_LEDGER_IDS.txt`, and its first 204 lines hash to the pinned digest (`IDS_PINNED`, `:257`).
- **It can fail (self-check).** `LIES` and `PLANTED` plant one lie per failure mode and assert each is refused by name (`:828-1233`).

**Not enforced (the module's own ceilings (a)–(g), `:136-181`, and what JP-4 measured beyond them):**
- **(a) E\*/carve-out membership is not checked.** The ledger's GREEN rule requires "at least one witness is E\* or carve-out" (`CAPABILITY_LEDGER.md:65`); the test cannot see it. JP-4's re-derivation from the landed inventory: 28 GREEN rows have a witness named in §3b's E\*, 15 rest only on carve-out witnesses (not E\*), 11 cannot be settled because the inventory's per-module lists are partial ("+N n.r.", `testing-inventory-INV-4507.md:375`). Door 4533 re-derived it from a fuller list: "No GREEN row rests on a test outside the named E\* and the carve-out list: 54/54 `OK` under 171 alone" (`DOOR-4533.md:318`).
- **(f) The run marker is lexical and says nothing about which tree, which unit or which verdict.** It "proves a door recorded the module green at the door's tree, not that the tree is `main`" (`:166-168`). It does not read the door's verdict: a REFUSED door file that contains a green run line satisfies it. It does not require the door to have judged the capability: 34 of the 54 GREEN rows rest entirely on door 4522's re-run table for the R-1 engine unit (`DOOR-4522.md:90-135`, tree `64b004d7`). JP-4 checked what the test cannot: every GREEN witness `def` existed, byte-identical to `main`, at the tree of the door cited for it, except the hedged loop-ends test (changed since 4522) and the three rows whose evidence is an August record with no pinned tree (§3).
- **(g) A ground shown is not a ground true.** Nothing checks that a witness proves the capability's words, or that the capability's words are current. Two rows are stale today and the test cannot see it (§8): G-A15-b says its unit is "in flight … and not on `main`" while U11i is on `main` with door 4525 SAFE; R-S7b.store says a named test "pins the gap" while that test was inverted on 2026-09-24 and now asserts the refusal.
- **(b) A row deleted together with its id line** passes only when the line lies after the pinned prefix; the prefix is all 204 ids today, so this bites only on rows added later.
- **(c)** The integration tag is a whole-word docstring match; **(d)** no measured floor exists to exercise the positive floor path; **(e)** `HEDGED` is kept by hand, so a new witness on the same OpenSSL path is not hedged until someone adds it.
- **The ledger's law "A state changes only by a landing whose door cites the witness" (`CAPABILITY_LEDGER.md:85`) is not machine-checked.** The test compares no row with the merge base; its pinned sets "only shrink or widen by an edit to this module that a door must read" (`:258-263`).
- **It does not run the witnesses.** Whether they pass is the oracle's job (the `spine-statespec` shards); §1 is JP-4's run of them.

## 8. Where the ledger's text claims more than its witness proves

**Method and sample.** Every GREEN loop row (L-S5, L-S7b; there is no GREEN journey row) was read against its cited tests' assertions. The rest was sampled: every fifth GREEN refusal row in table order (11 rows: R-S1.body, R-S1.sms-stop, R-S3.state, R-S4.packet, R-S5.tenant, R-S7.epoch, R-S7.emergency, R-S7.page, R-S8.export-gate, R-OP.names, R-ALL.person-data), plus J-4 among the AMBER journeys. The header and the non-GREEN rows were read whole for stale or contradictory text. Nothing below changes a state by itself; each is a claim for the hand to adjudicate.

**Claims wider than the cited witnesses (CLAIMED, NOT SUPPORTED by the cited witness):**
1. **L-S5 (GREEN): "manual assignment, acknowledgement and reassignment".** The two unhedged witnesses drive assign and reassign only (`test_console_dispatch.py:359-397`, `:784-836`). The acknowledge route is driven among the cited witnesses only by the HEDGED loop-ends test (`test_living_loop.py:2443`), which the ledger says is "listed but not counted". An uncited test in the same module drives it (`test_console_dispatch.py:422`, `test_the_ASSIGNMENT_ack_starts_the_clock…`), and door 4522 ran that module green, so the capability is very likely witnessed. The row as written does not cite it.
2. **R-S7.epoch (GREEN): "…or expired mid-hold".** The three cited witnesses drive a revocation between claim and wire, a revocation mid-hold and a cap lowered mid-hold (`test_notify_dispatch.py:133`, `test_epoch_hold.py:221`, `:193`). Expiry under the hold is witnessed by an uncited test in the same module (`test_epoch_hold.py:493`).
3. **R-S7.emergency (GREEN): "an urgent notice reaches an opted-out member and a STOPped endpoint".** Both witnesses call `run_send`/`resume_send` directly with a test `Adapter` and assert the adapter recorded the number (`test_consent_carveout.py:146-156`, `test_stop_during_hold.py:280-307`). They prove the consent carve-out's decision; nothing reaches anyone. The ledger's own I-1 says "NOTHING in this repo can reach a phone" (`CAPABILITY_LEDGER.md:234`).
4. **R-ALL.person-data (GREEN): "The tracked tree carries fictional data only".** The witnesses scan tracked, scannable files (vendor and suffix exclusions) for two shapes, email addresses and telephone numbers, with named exemptions (`test_fictional_register.py:211-236`, `:263`, `:313-331`, `:861-896`). They cannot see a name, an address or any other class of person-data. The second half of the row's sentence ("every email address and telephone number is in the fictional register") is what the witness proves, less its named exemptions.
5. **J-4 (AMBER): "model outage and restarts are handled".** The one cited witness runs `worker.main(["--once"])` in-process with nothing configured and checks the boot line and one beat's report (`test_living_loop.py:1650-1686`). It drives neither a model outage nor a restart. The row stays AMBER either way.
6. **TESTING_DOCTRINE.md:108**, cited by the ledger's header as the E\* authority: "54 of 54 GREEN rows are witnessed under the original 171 alone". The door it reports said more carefully "No GREEN row rests on a test outside the named E\* and the carve-out list: 54/54 `OK` under 171 alone" (`DOOR-4533.md:318`). By the landed inventory, 15 GREEN rows have no E\* witness at all and rest on carve-out witnesses (§7(a)); the doctrine's compression drops "and the carve-out list".

**Stale or self-contradicting text (the ledger says less, or other, than the bytes):**
7. **G-A15-b (RED): "The reterminalize performer (U11i). It is in flight (maker 4523) and not on `main`".** U11i is on `main`: `packages/spine/worker.py:1246` (`_corrected`), `:1386`, `:1406`; door 4525's report is on `main` with a final `SAFE` (`evidence/doors/u11i-reterminalize-2026-09-24/DOOR-4525.md:1118`). The ledger contradicts itself: J-1.outsider says "U11i is on `main`" and J-5 says its rehearsal "walks a returned card (U11i)" (`CAPABILITY_LEDGER.md:233`, `:221`). The checker admits the stale RED because the capability says "in flight" (`IN_FLIGHT`).
8. **R-S7b.store (RED): "It does not today, and `test_console_holds::Holds::test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM` pins the gap".** That test was inverted on 2026-09-24 ("INVERTED, as the assertion's own message asked", `test_console_holds.py:831-835`) and now asserts the engine's 409 (`:855-858`). The row's capability (the store itself refuses, by a database CHECK) is still unbuilt — "No CHECK was added" (`:853`) — but the test no longer pins a gap.
9. **Header, `CAPABILITY_LEDGER.md:5`: the capability map and the testing inventory "are not in this tree" "until" the seventh records landing.** Both are on `main` (`exchange/investigations/capability-map-INV-4526.md`, `exchange/investigations/testing-inventory-INV-4507.md`).
10. **Header, `CAPABILITY_LEDGER.md:27`: "4522 (R-1): `64b004d7`. This tree is not an ancestor of `main`".** True, but not singular: none of the eighteen door trees listed at lines 10–27 is an ancestor of `main` (`git merge-base --is-ancestor <tree> 96a6c051` returned 1 for all eighteen), and none has a tree identical to any first-parent commit of `main` (landings are squashed). Singling out 4522 invites the wrong reading that the others are.
11. **Duplicated sentences left by appended updates** (text defects, not overclaims): J-2 "The journey can be walked by API." twice (`:218`); J-3 "There is no reply path There is no reply path." (`:219`); J-all.inaccessible "Ten acts have no screen" twice (`:224`); J-2.interrupted "A 12-hour stateless cookie and re-sign-in" twice (`:226`); J-2.unavailable two sentences twice (`:227`); J-3.stale-approval "G-1 is not on `main` The epoch fence…" run-on and repeated (`:228`); J-3.delivery "An ambiguous send is terminal with no reconcile" twice (`:229`).

**Checked and consistent with the witnesses** (in the sample): L-S7b (the witnesses drive discharge and resolve through the console routes to `protect_complete`, from fixture-seeded audiences and notices, which the row itself discloses), R-S1.body, R-S1.sms-stop, R-S3.state, R-S4.packet (a library call, `compose_packet`), R-S5.tenant, R-S7.page, R-S8.export-gate, R-OP.names.

## 9. Could not verify — and who owns each

1. **The full oracle as CI runs it.** Not run by JP-4: `evals/run_evals.py` is outside JP-4's walls ("never … run the full oracle"); `evals/statespec_shards.py` names its containers `spine-intake-test-pg-1..6` and takes the machine-wide lock `/tmp/spine-shard-gate.lock` (`statespec_shards.py:118-119`, `:351`, `:396-399`), and `db/apply_harness.py` names `spine-scratch-pg` (`db/apply_harness.py:107`) — names every worktree on this machine shares, while other workers' containers were live (`spine-intake-test-pg-4556`, `-4564` at 23:26 IST). What JP-4 ran instead is §1: the same 129 modules, one process each, one private container, plus the drift, Card and pin checks. Not run: `db-apply` and the four GATE_CHECKS' separate invocations (their modules ran in §1). CI's own run on this tip is green (§1); its logs print no per-module line. *Owner: the hand, if a local full-oracle record is wanted.*
2. **The OpenSSL hedge.** JP-4's run used OpenSSL 3.6.3 (Homebrew), not CI's. CI run 36145808852 passed all six shards on runner image `ubuntu-24.04` for `96a6c051`, and the five hedged modules contain no skip (`grep` for `skip` in them: none), so the hedged witnesses ran and passed there — but the log does not print the OpenSSL version, and by the ledger's law the hedge "stands until a door records one" (`CAPABILITY_LEDGER.md:37`). Not verified: the OpenSSL version on the runner; that no hedged test exercised a code path that differs by version. *Owner: a door, dispatched by the hand, to record a CI run's evidence and lift or keep the hedge.*
3. **E\*/carve-out membership of 11 GREEN rows** (L-S5, L-S7b, R-S3.blank, R-S5.second, R-S5.session, R-S5.body, R-S7.reject, R-S7b.holds, R-S7b.reject-draft, R-S7b.reopen, R-OP.names). The landed inventory's lists are partial ("+N n.r."); door 4533 reported all 54 GREEN rows `OK` against a fuller list (`DOOR-4533.md:318`). JP-4 cannot re-derive it from `main`. *Owner: the inventory's author or a door; the doctrine names the rule to regenerate the list (`testing-inventory-INV-4507.md:375`).*
4. **The August records' trees.** R-S7.epoch (in part), R-S7.token and R-ALL.roles rest on `evals/records/redoor-d122-2026-08-24.md` and `door-page-lane-2026-08-28.md`, which pin no tree (`CAPABILITY_LEDGER.md:28`). JP-4 checked only that each witness `def` existed at the commit that added the record to `main` (`a0385087`, `5cd2279d`); the runs themselves happened on trees the records do not name. *Owner: a door, if the hand wants these rows re-evidenced at a pinned tree.*
5. **Whether the founder's act 10 has happened** (G-A2-a: "lands after your act 10"). `main`'s workflow was re-sealed on 2026-09-24 ("the §22 workflow re-sealed", commit `bd1f50a9`) and now carries the Node step; whether that was act 10 is not established by JP-4. *Owner: the hand.*
6. **The public verifier mirror** (G-J5-c, I-11). JP-4 did not inspect the public mirror. *Owner: the hand.*
7. **Anything off `main`.** Units in flight on other branches or worktrees (for example, other sessions' journey-4 work) are not in this audit; IN PROGRESS is assigned only where `main`'s record names bytes built off `main` (G-A2-a). *Owner: the hand, from the docket and the handoff log.*
8. **Whether each capability works for a real person.** Every run here is on the fictional campus, over fake wires, with a stubbed or unconfigured mind and a local test time-stamp authority; the ledger says so row by row (L-S2, L-S7, L-S8, I-1…I-8). This audit measures the platform against its own ledger, not against a real campus. *Owner: the founder's gates (Phases 3–4).*

## 10. Cost

- **Tokens:** the session counter read 14,987,829 tokens left at JP-4's first read (the brief) and 14,609,003 left at its last read before writing this file — about **378,826 tokens** used, by that counter's difference (the counter is the harness's remaining-budget figure, not an instrumented per-call count).
- **Tool uses:** about **150**, counted by hand from the transcript; not instrumented.
- **Wall time:** **23:22:52 IST** 2026-09-25 (`date`, at start) → **00:17:58 IST 2026-09-26** (`date`, when this section was written), about 55 minutes; of it the serial module run took 3,006.7 s by the driver's clock and vitest 32.2 s.
- **Machine resources:** one PostgreSQL container at a time (`spine-intake-test-pg-9404`, port 14905), removed at the end (`docker rm -f -v` exit 0; `docker ps -a --filter name=spine-intake-test-pg-9404` → 0 lines); the worktree removed (`git worktree remove --force` exit 0; the directory no longer exists). `origin/main` re-fetched at the end: still `96a6c051`.
- **Not delegated:** nothing — JP-4 spawns no agents.
