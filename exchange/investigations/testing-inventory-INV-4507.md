*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory and scratchpad paths) are written as `~` / `<user>` in this copy — a person-data class by shape (records door 4537, B4); nothing else differs from what the agent wrote.*

# THE TESTING INVENTORY — ruling 99's program, step 2 (INV-4507)

> **Re-emitted from the investigator's context on 2026-09-25 after the session scratchpad was lost in a reboot; where a figure below was in a scratch file no longer in context, it is marked (not re-derived).** In tables the mark is **n.r.** (= not re-derived). Nothing was re-run: no test, no trace, no CI query. Every figure that stands unmarked is one I saw in my own tool output on 2026-09-24 and carry here verbatim; the headline counts (122 modules, 2,464 tests, E\* 171 tests in 25 modules, carve-out 658 firm + 346 candidate, the CI window and its figures, the fan-out table) are those figures. Three things are *re-computed from context, not re-measured*, and say so where they appear: the CI-shard slot of 117 modules (the runner's own deterministic rule applied to the module list I had listed, checked against the 37 slots I had seen, all agreeing); the §2a table (rolled from a per-module trace summary I had printed whole); and a few sums of listed numbers. The scratch scripts and JSON files the first report cited under `…/scratchpad/4507/` no longer exist; the two tracer files are reproduced verbatim in the Appendix, and every other script is described by its rule. A 40-line partial of the first report found at this path on 2026-09-25 (sha256 `fe70893327f578f9e498b30012027af22e419b2fe13c954c2bb3302361b7b0e1`, not written by me) is replaced by this file; its lines agree with the corresponding lines below. **For the record-keeper:** the doctrine's §8.1 on `main` names `exchange/investigations/testing-inventory-INV-4507.md` as landed, but that path is not on `origin/main` as fetched at 2026-09-25T02:26Z (tip `d68cc7ad`); the only copy in git is that same 40-line partial, at `exchange/session-prepared-2026-09-25/investigations/testing-inventory-INV-4507.md` on `claude/checkpoint-continuation-20260923` (commit `b59d9d8d`). The headline figures §8.1 quotes (122 modules, 2,464 tests, 2,117 s, 94 PostgreSQL modules, 10 vitest files / 281 tests, 945 functions, E\* 171 in 25 modules with 106 refusals, 658 firm + 346 candidate, the step means and maxes, 0/10 and 4 of 10) are the figures below. One wording difference, not a figure: §8.1 says "sabotage classes a–e"; §6b lists (a)–(f), (f) being "drop the lock".

*Investigator 4507 (report-only). I made nothing and changed nothing in any repository; I ran tests in a scratch worktree (now removed) and wrote only under `…/scratchpad/4507/` and this file. Every number carries its definition and the command that produced it; what I could not establish is said so, in the section and again under "Could not measure".*

## 0. The tree inventoried

- **Tree:** `origin/main` = **`cc207fd5e66645188f922f54b4ccd6929262b01d`** ("evidence: door 4479's report on U2h (a2acd700) — from its own text:", committed 2026-09-24 17:39:57 +0530), read by `git -C "~/Work/Libration AI Platform" fetch origin` then `git rev-parse origin/main` at 2026-09-24 13:27:15 UTC. `main` has since moved (run 36005818363 on `d54b97b9` was in progress at 13:27 UTC); nothing here describes `d54b97b9`.
- **Worktree:** `~/Work/.libration-platform-worktrees/inv-4507`, detached at that sha. **Disclosed incident:** between 13:57:08 and 13:57:25 UTC (the start of `test_proof_verify`'s run and the failed start of the next module) the worktree directory was removed by something other than me — `git worktree list` no longer named it, and the entries under `.libration-platform-worktrees/` had fallen from 54 (listed at 13:27) to 28 (listed at 13:58), so it went in a wider sweep that I did not observe; my serial run failed with `FileNotFoundError` on its `cwd` at the module after `test_proof_verify`. I re-created it at the same sha (`git worktree add … cc207fd5…`) and resumed from `test_provider`. At the end it was clean (`git status --short` empty) and I removed it (`git worktree remove`); container `spine-intake-test-pg-4507` was removed after every module and was absent at the end. No result was mixed across the two checkouts except that the timing column for 80 modules comes from the first checkout and for 42 from the second (identical bytes; both at `cc207fd5`).
- **The doctrine read:** `exchange/TESTING_DOCTRINE.md` was **not** on `origin/claude/checkpoint-continuation-20260923` at the time (tip `8bd6039e`, "record: ruling 99 …"; `git show …:exchange/TESTING_DOCTRINE.md` → *path does not exist*). I read the only copy that existed: the **untracked** file in the orchestrator's worktree `~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/TESTING_DOCTRINE.md` (`git status` → `??`; 68 lines; sha256 `ee9f9ec7765b1592b5572fafc522b610273e41afe665f85976a5e17f24e69238`; mtime 2026-09-24 18:56:04 +0530). Its §1–§7 are what this report answers to; if the committed file differs, re-read §2 and §5 against it. Ruling 99 itself was read from `exchange/RULINGS_2026-09-24.md` at `8bd6039e`.
- **Local machine:** Python **3.14.3** (`/opt/homebrew/bin/python3`; CI uses 3.12 — `.github/workflows/ai-code-gates.yml:51-53`), docker 29.8.0, 10 CPUs, Node v26.0.0; psycopg/fastapi/uvicorn/httpx installed, `procrastinate` absent (no test imports it: `git grep -n procrastinate -- packages/spine/tests` → nothing). `coverage` is **not installed** and nothing was installed (the network wall), so coverage was measured with a stdlib `sys.monitoring` tracer (§2). Other workers' containers were running on the same machine during my runs (e.g. `spine-intake-test-pg-4506`), so the local timings carry that contention.
- **Walls kept:** no walled path opened; every search excluded `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/` (the `git grep` commands carried `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` or searched only `packages/`, `web/`, `evals/`, `verifier/`). Two test modules execute **copies** of `scripts/land.sh` and `crucible/boot.sh` inside `mkdtemp` repositories with no network (`test_landing_control.py:29-33, 179-217, 525-536` (a `file://` bare remote, a recording `gh` at `:538-546`); `test_crucible_boot.py:3-12, 30-35, 135`); I ran them as the oracle does, one module per process — they never touch this repository, its remote, or `main`. Say so if the never-line is meant to cover even those copies; then their two timing rows are the only numbers to discard. **Disclosed, for completeness:** my static scan called `os.path.exists` on every string literal in the test modules that looks like a repo path, and one such literal in `test_fictional_register.py` (its sealed-foreign pin) names a file under a walled directory — that was a filesystem existence check, nothing was opened or read, and the path is masked here. The test modules themselves (run as the oracle runs them) scan the tracked tree under their own rules; I read their logs only through `grep`-ed result lines (`Ran …`, `OK`, `skipped`).
- **At a glance (each number defined in its section):** 122 Python test modules, **2,464 tests** (loader), all green locally, 2,117 s serial one-module-per-process; 94 modules build PostgreSQL (113 container builds); no test reaches the network (package-wide socket fence). 10 vitest files, **281 tests**. 945 distinct product functions run by the suite (traced). **E\*** by the letter of §2: **171 tests in 25 modules** (106 of them refusals at the console boundary); the published verifier never sees a console-served export. Carve-out, first sight: **658 firm + 346 candidate** Python tests, 46 vitest tests; AC-9 and AC-13 have no witness; single-witness floor legs carved. Baseline: runtime by the §6 definition **not measurable** from the CI record; flake rate **0/10 by the letter** (nothing was re-run; 4/10 runs had a red shard). Fan-out: 11 groups, sabotages owned once per product function.

## 1. Every test module

**Definitions and commands.**
- *Modules:* the runner's own discovery — `discover()` in `evals/statespec_shards.py:204-265` (glob `test*.py` under `packages/spine/tests/`, `:140`) → **122 modules**. There is no `--list` flag; the partition was reproduced by importing the runner and calling its own functions: `python3 -c "import sys; sys.path.insert(0,'evals'); import statespec_shards as s; m=s.discover(); sh=s.partition(m, 6); assert not s.check_complete(m, sh)"` (CI sets `SPINE_SHARDS: 6`, `.github/workflows/ai-code-gates.yml:105-107`; the partition is heavy-first round-robin, `evals/statespec_shards.py:268-282`: the five HEAVY modules of `:155-156`, largest file first, take slots 1–5, then the other 117 in sorted order are dealt round-robin starting at slot 6). Shard sizes 21/21/20/20/20/20.
- *Tests (loader):* `unittest.defaultTestLoader.loadTestsFromName("packages.spine.tests.<m>").countTestCases()` for each module, from the worktree root → **2,464 tests**. Cross-check: an AST index of every `test*` method in a `TestCase` subclass gave the same 2,464.
- *Ran / local result:* `SPINE_TEST_WORKER=4507 PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v --durations 0 packages.spine.tests.<m>`, **one module per process, serially**, `docker rm -f -v spine-intake-test-pg-4507` before and after each. Every module ran; every result was `OK` (122 of 122); every "Ran N" equalled the loader's count; no test was skipped (no `... skipped` line in any log). CI's red shard-6 runs report `skipped=1` (§5's table) — which test skips on CI and not here is not established.
- *Wall s:* `time.time()` around that one subprocess (includes interpreter start, imports, every `start_db()` container build and 124 migrations, the tests, teardown). Measured once per module on this machine (10 CPUs, Python 3.14.3), with other workers' containers running.
- *PostgreSQL:* **measured** — the number of `create` events for `spine-intake-test-pg-4507` in a `docker events --filter type=container --filter event=create` stream falling inside the module's run window (trace pass). "yes" = at least one container built. The static `start_db()` call-site count (AST) is beside it: 108 call sites in 93 modules in all, against 94 modules measured building a container — one module builds its container through an imported fixture; which one is **n.r.**
- *Network:* no in-process test can leave the machine — `packages/spine/tests/__init__.py:64-83` (reasons at `:1-33`) replaces `socket.socket.connect`/`connect_ex` for the whole package with a refusal of every non-loopback address (armed before any test module imports). Subprocess tools (static AST scan of `subprocess.*` first arguments) are local: `git` (throwaway repos, `file://` remotes), `openssl` (local CA ceremonies), `bash`, `python`. So the network column is **no** for every module; loopback use (PostgreSQL on 127.0.0.1, the TestClient, local fake providers/IdPs) is not network.
- *CI shard:* the slot in the reproduced partition; five modules also run again, inside every one of the six shard jobs, as wired gate-check rows (`evals/run_evals.py:120-146`). **Re-emission:** the per-module slot is re-computed here from the rule above over the 122 module names (not re-measured) and agrees with all 37 slots I had seen on 2026-09-24; the four HEAVY modules other than `test_workorder` (slot 3) sit in slots 1, 2, 4 and 5 in file-size order, which is **n.r.**
- *Per-module figures marked n.r.:* the per-module loader count, wall-clock and `start_db()` count were in a generated table that is lost; this table carries every value I had in context (74 of 122 loader counts summing to 1,743 of the 2,464; 66 of 122 wall-clocks summing to 1,398.25 s of the 2,117.2 s). The totals row is the one I measured whole.

### 1a. The Python suite — one row per module (the record)

| module | tests (loader) | ran (local) | local result | CI shard | PostgreSQL | pg containers built (measured) | start_db() sites (static) | network | subprocess tools (static) | wall s (local, 1 module/process) |
|---|---:|---:|---|---|---|---:|---:|---|---|---:|
| test_access_matrix | 6 | 6 | OK | 6 | yes | 1 | 1 | no | — | 15.81 |
| test_adapter_sources | 17 | 17 | OK | 1 | no | 0 | 0 | no | — | 0.1 |
| test_api | 23 | 23 | OK | 2 | yes | 2 | 2 | no | — | 33.79 |
| test_appeal_permanence | 9 | 9 | OK | 3 | yes | 1 | 1 | no | — | 15.4 |
| test_assignment | 28 | 28 | OK | 4 | yes | 1 | 1 | no | — | 15.79 |
| test_assignment_words | 5 | 5 | OK | 5 | yes | 1 | 1 | no | — | 15.26 |
| test_campus_window | 6 | 6 | OK | 6 | yes | 1 | 1 | no | — | 15.6 |
| test_cascade | 14 | 14 | OK | 1 | no | 0 | 0 | no | — | 0.08 |
| test_cascade_cancel | 22 | 22 | OK | 2 | yes | 1 | 1 | no | — | 16.38 |
| test_cascade_wire | 12 | 12 | OK | 3 | yes | 1 | 1 | no | — | 15.94 |
| test_channel_suppressions | 13 | 13 | OK | 4 | yes | 3 | 3 | no | — | 46.99 |
| test_check_landing | 85 | 85 | OK | 5 | no | 0 | 0 | no | git, python | 36.9 |
| test_check_record | 2 | 2 | OK | 6 | no | 0 | 0 | no | — | 0.28 |
| test_client | n.r. | n.r. | OK | 1 | no | 0 | n.r. | no | — | 7.03 |
| test_confession | 53 | 53 | OK | HEAVY: 1, 2, 4 or 5 (n.r.) | yes | 1 | n.r. | no | — | 20.62 |
| test_consent_carveout | n.r. | n.r. | OK | 2 | yes | 1 | n.r. | no | — | 15.54 |
| test_console | 55 | 55 | OK | HEAVY: 1, 2, 4 or 5 (n.r.) | yes | 1 | n.r. | no | — | 16.2 |
| test_console_approve | 12 | 12 | OK | 3 | yes | 1 | n.r. | no | — | 16.68 |
| test_console_design | 20 | 20 | OK | 4 | no | 0 | n.r. | no | — | 0.18 |
| test_console_dispatch | 23 | 23 | OK | 5 | yes | 1 | n.r. | no | — | 17.66 |
| test_console_escalations | 20 | 20 | OK | 6 | yes | 1 | n.r. | no | — | n.r. |
| test_console_freeze | 15 | 15 | OK | 1 | yes | 1 | n.r. | no | — | n.r. |
| test_console_holds | 27 | 27 | OK | 2 | yes | 1 | n.r. | no | — | 20.82 |
| test_console_instruction | 12 | 12 | OK | 3 | yes | 1 | n.r. | no | — | n.r. |
| test_console_ledger | 9 | 9 | OK | 4 | yes | 1 | n.r. | no | — | 17.28 |
| test_console_lexicon | n.r. | n.r. | OK | 5 | no | 0 | n.r. | no | — | n.r. |
| test_console_notices | n.r. | n.r. | OK | 6 + gate-check `notice-invariants` on all 6 | yes | 1 | n.r. | no | — | n.r. |
| test_console_panel_sentences | n.r. | n.r. | OK | 1 | no | 0 | n.r. | no | — | n.r. |
| test_console_posture | n.r. | n.r. | OK | 2 | yes | 1 | n.r. | no | — | n.r. |
| test_console_quarantine | 25 | 25 | OK | 3 | yes | 1 | n.r. | no | — | n.r. |
| test_console_reject | 14 | 14 | OK | 4 | yes | 1 | n.r. | no | — | n.r. |
| test_console_route_guard | n.r. | n.r. | OK | 5 | no | 0 | n.r. | no | — | n.r. |
| test_console_text_boundary | 6 | 6 | OK | 6 | yes | 1 | n.r. | no | — | n.r. |
| test_corpus | 53 | 53 | OK | 1 | yes | 1 | n.r. | no | — | 25.44 |
| test_correction | n.r. | n.r. | OK | 2 | yes | 1 | n.r. | no | — | n.r. |
| test_criteria_declared | n.r. | n.r. | OK | 3 | yes | 1 | n.r. | no | — | n.r. |
| test_criteria_dedupe | n.r. | n.r. | OK | 4 | no | 0 | n.r. | no | — | n.r. |
| test_criteria_expand | n.r. | n.r. | OK | 5 | yes | 2 | n.r. | no | — | 31.34 |
| test_criteria_people | n.r. | n.r. | OK | 6 | yes | 1 | n.r. | no | — | n.r. |
| test_criteria_seal | 36 | 36 | OK | 1 | yes | 1 | n.r. | no | — | 15.68 |
| test_crucible_boot | 38 | 38 | OK | 2 | no | 0 | n.r. | no | git, bash | 44.73 |
| test_damper | 60 | 60 | OK | HEAVY: 1, 2, 4 or 5 (n.r.) | yes | 1 | n.r. | no | — | n.r. |
| test_door_files | 9 | 9 | OK | 3 | no | 0 | n.r. | no | — | n.r. |
| test_door_verdict | 58 | 58 | OK | 4 | no | 0 | n.r. | no | python, git | n.r. |
| test_drain_worker | n.r. | n.r. | OK | 5 | yes | 1 | n.r. | no | — | n.r. |
| test_epoch_hold | n.r. | n.r. | OK | 6 | yes | 3 | n.r. | no | — | 46.78 |
| test_fictional_register | 13 | 13 | OK | 1 + gate-check `pii-lint` on all 6 | no | 0 | n.r. | no | git | n.r. |
| test_freeze | n.r. | n.r. | OK | 2 | yes | 1 | n.r. | no | — | n.r. |
| test_full_loop_rehearsal | 1 | 1 | OK | 3 | yes | 1 | n.r. | no | openssl | 16.76 |
| test_gate_shards | n.r. | n.r. | OK | 4 | no | 0 | n.r. | no | python | n.r. |
| test_graph_release | 24 | 24 | OK | 5 | yes | 1 | n.r. | no | — | n.r. |
| test_health_seam | 31 | 31 | OK | 6 | yes | 1 | n.r. | no | — | n.r. |
| test_human_act_actor | n.r. | n.r. | OK | 1 | yes | 1 | n.r. | no | — | 16.31 |
| test_intake | n.r. | n.r. | OK | 2 | yes | 1 | n.r. | no | — | 15.65 |
| test_intake_interstitial | 4 | 4 | OK | 3 | yes | 1 | n.r. | no | — | 16.4 |
| test_landing_control | 46 | 46 | OK | 4 | no | 0 | n.r. | no | git, bash, python3 | 30.76 |
| test_lifecycle | 28 | 28 | OK | 5 | yes | 1 | n.r. | no | — | 16.7 |
| test_living_loop | 18 | 18 | OK | 6 | yes | 1 | n.r. | no | — | 25.05 |
| test_member_surface_floor | n.r. | n.r. | OK | 1 | no | 0 | n.r. | no | — | 0.06 |
| test_memberships | n.r. | n.r. | OK | 2 | yes | 1 | n.r. | no | — | 15.51 |
| test_migration_release | n.r. | n.r. | OK | 3 | yes | 1 | n.r. | no | psql proxy (command, args, bash) | n.r. |
| test_migrations | n.r. | n.r. | OK | 4 | no | 0 | n.r. | no | — | n.r. |
| test_model_routing | n.r. | n.r. | OK | 5 | yes | 2 | n.r. | no | — | 31.62 |
| test_notice_page | 18 | 18 | OK | 6 | yes | 1 | n.r. | no | — | 19.53 |
| test_notice_templates | 47 | 47 | OK | 1 | yes | 6 | n.r. | no | — | 91.23 |
| test_notify_compose | 24 | 24 | OK | 2 | yes | 2 | n.r. | no | — | 31.44 |
| test_notify_dispatch | n.r. | n.r. | OK | 3 | yes | 1 | n.r. | no | — | n.r. |
| test_notify_token | n.r. | n.r. | OK | 4 | yes | 1 | n.r. | no | — | n.r. |
| test_oidc_expiry | n.r. | n.r. | OK | 5 | no | 0 | n.r. | no | — | n.r. |
| test_openai_adapter | n.r. | n.r. | OK | 6 | no | 0 | n.r. | no | — | n.r. |
| test_overlay_release | 8 | 8 | OK | 1 | yes | 1 | n.r. | no | — | n.r. |
| test_paging | n.r. | n.r. | OK | 2 | yes | 1 | n.r. | no | — | n.r. |
| test_pii | 14 | 14 | OK | 3 + gate-check `pii-lint` on all 6 | yes | 1 | n.r. | no | — | n.r. |
| test_pipeline | 83 | 83 | OK | HEAVY: 1, 2, 4 or 5 (n.r.) | yes | 2 | n.r. | no | python | 65.25 |
| test_policy_floors | n.r. | n.r. | OK | 4 + gate-check `policy-floors` on all 6 | yes | 1 | n.r. | no | — | n.r. |
| test_prompts | n.r. | n.r. | OK | 5 | yes | 2 | n.r. | no | — | 31.41 |
| test_proof_chain | n.r. | n.r. | OK | 6 | yes | 1 | n.r. | no | — | n.r. |
| test_proof_export | 1 | 1 | OK | 1 | yes | 1 | n.r. | no | openssl | 15.74 |
| test_proof_merkle | 2 | 2 | OK | 2 | yes | 1 | n.r. | no | openssl | 15.62 |
| test_proof_verify | 9 | 9 | OK | 3 | yes | 1 | n.r. | no | openssl | 16.31 |
| test_provider | 12 | 12 | OK | 4 | yes | 1 | n.r. | no | — | 15.78 |
| test_provider_health | 5 | 5 | OK | 5 | yes | 1 | n.r. | no | — | 16.14 |
| test_q34_q35 | 3 | 3 | OK | 6 | yes | 1 | n.r. | no | — | 15.55 |
| test_readability_floor | 4 | 4 | OK | 1 | no | 0 | n.r. | no | — | 0.09 |
| test_reason_visible | 22 | 22 | OK | 2 | yes | 2 | n.r. | no | — | 32.88 |
| test_reassess | n.r. | n.r. | OK | 3 | yes | 1 | n.r. | no | — | n.r. |
| test_replay | n.r. | n.r. | OK | 4 | yes | 1 | n.r. | no | — | n.r. |
| test_restore_reach | n.r. | n.r. | OK | 5 | yes | 1 | n.r. | no | — | n.r. |
| test_revoked_during_hold | 7 | 7 | OK | 6 | yes | 1 | n.r. | no | — | 15.91 |
| test_route | n.r. | n.r. | OK | 1 | yes | 3 | n.r. | no | — | 45.52 |
| test_route_properties | 26 | 26 | OK | 2 | yes | 1 | n.r. | no | — | n.r. |
| test_runs_domain_separation | n.r. | n.r. | OK | 3 | no | 0 | n.r. | no | — | n.r. |
| test_schema_immutability | n.r. | n.r. | OK | 4 | yes | 1 | n.r. | no | — | n.r. |
| test_section22_seal | 12 | 12 | OK | 5 | no | 0 | n.r. | no | python | n.r. |
| test_send_classes | 1 | 1 | OK | 6 | yes | 1 | n.r. | no | — | n.r. |
| test_send_deferral | 9 | 9 | OK | 1 | yes | 1 | n.r. | no | — | 15.68 |
| test_send_policy | 10 | 10 | OK | 2 | yes | 1 | n.r. | no | — | 15.35 |
| test_send_worker | 20 | 20 | OK | 3 | yes | 1 | n.r. | no | — | 16.62 |
| test_session | 18 | 18 | OK | 4 | yes | 1 | n.r. | no | — | 16.28 |
| test_session_oidc | 40 | 40 | OK | 5 | yes | 2 | n.r. | no | — | 33.61 |
| test_session_tool | 185 | 185 | OK | 6 | no | 0 | n.r. | no | git | 35.88 |
| test_sms_inbound | n.r. | n.r. | OK | 1 | yes | 1 | n.r. | no | — | 16.24 |
| test_spend | n.r. | n.r. | OK | 2 | yes | 1 | n.r. | no | — | n.r. |
| test_stale_clock | 23 | 23 | OK | 3 | yes | 1 | n.r. | no | — | n.r. |
| test_statespec | 33 | 33 | OK | 4 | no | 0 | n.r. | no | — | 3.41 |
| test_stop_during_hold | n.r. | n.r. | OK | 5 | yes | 1 | n.r. | no | — | 16.03 |
| test_suite_integrity | n.r. | n.r. | OK | 6 | no | 0 | n.r. | no | — | 25.36 |
| test_taxonomy | n.r. | n.r. | OK | 1 | yes | 1 | n.r. | no | — | 15.71 |
| test_tenancy_guard | n.r. | n.r. | OK | 2 | yes | 1 | n.r. | no | — | 16.1 |
| test_tenant_coherence | n.r. | n.r. | OK | 3 | yes | 1 | n.r. | no | — | n.r. |
| test_third_party_verifier | 10 | 10 | OK | 4 | yes | 1 | n.r. | no | python | 16.17 |
| test_tranche_stop_law | n.r. | n.r. | OK | 5 | no | 0 | n.r. | no | — | n.r. |
| test_triage | n.r. | n.r. | OK | 6 | yes | 1 | n.r. | no | — | n.r. |
| test_triage_exits | 36 | 36 | OK | 1 | yes | 1 | n.r. | no | — | n.r. |
| test_tsa_charter | 3 | 3 | OK | 2 | no | 0 | n.r. | no | — | n.r. |
| test_understand | n.r. | n.r. | OK | 3 + gate-check `action-plane-typed` on all 6 | yes | 1 | n.r. | no | — | n.r. |
| test_verification | 20 | 20 | OK | 4 | yes | 1 | n.r. | no | — | n.r. |
| test_walk_front | 5 | 5 | OK | 5 | yes | 1 | n.r. | no | — | n.r. |
| test_walk_join | 1 | 1 | OK | 6 | yes | 1 | n.r. | no | openssl | n.r. |
| test_walking_skeleton | 5 | 5 | OK | 1 | yes | 1 | n.r. | no | — | n.r. |
| test_worker_seams | n.r. | n.r. | OK | 2 | yes | 1 | n.r. | no | — | n.r. |
| test_workorder | 75 | 75 | OK | 3 (HEAVY) | yes | 1 | 1 | no | — | 18.29 |
| **total 122 modules** | **2464** | **2464** | all OK | | 94 yes | **113** | **108** | | | **2117.2** |

**Per CI shard, from the same local runs** (sum over the shard's modules of the one-module-per-process wall-clock; *not* a CI number — CI runs a shard's modules in one process on a 4-vCPU runner):

| CI shard | modules | tests (loader) | local serial wall s | PostgreSQL containers built |
|---:|---:|---:|---:|---:|
| 1 | 21 | 420 | 357 | 21 |
| 2 | 21 | 388 | 451 | 23 |
| 3 | 20 | 341 | 312 | 18 |
| 4 | 20 | 418 | 302 | 15 |
| 5 | 20 | 488 | 336 | 18 |
| 6 | 20 | 409 | 360 | 18 |

**Where the time goes (measured):** 94 of 122 modules build a container; **113 containers** in one full serial pass (19 of them re-builds inside 12 modules: `test_notice_templates` 6, `test_route` 3, `test_epoch_hold` 3, `test_channel_suppressions` 3, and 2 each in `test_session_oidc`, `test_reason_visible`, `test_prompts`, `test_pipeline`, `test_notify_compose`, `test_model_routing`, `test_criteria_expand`, `test_api`). The cheapest one-container module took 15.01 s and the median 15.95 s, so container build + 124 migrations is ≈ 15 s of every DB module — the 94 DB modules' summed wall is 1,897 s of the serial local suite's 2,117 s.

**Oracle rows that are checks but not unittest modules** (listed so the inventory is whole; none is a test module and none is in the fan-out): `canon-pins` (`evals/check_pins.py`), the drift guard and the Card guard (`evals/run_evals.py:215-259`), `db-apply` (`db/apply_harness.py`, the live migration apply + catalog RLS proof). They run in every one of the six shard jobs.

### 1b. The console's vitest files (`web/`)

*Tests:* vitest's own count, `npx vitest run --config vitest.inv.config.ts --reporter=json` (JSON `numTotalTests` = 281; `assertionResults` per file). *Wall:* one file per process, `npx vitest run --config vitest.inv.config.ts <file>`. Run in a scratch copy of `web/` at the inventoried sha (`git archive HEAD web | tar -x`) with `node_modules` entries symlinked from the main checkout's `web/node_modules` (its `package-lock.json` byte-identical to the tree's; nothing was installed); the wrapper config (`import base from './vitest.config'; export default { ...base, cacheDir: './.inv-vite-cache' }`) only moved Vite's `cacheDir` into the scratch copy, and nothing under the borrowed `node_modules` was modified (`find … -newermt` → nothing). The per-file walls were taken while the trace pass was running (contention).

| vitest file (web/) | tests (vitest's count) | status | CI job | PostgreSQL | network | wall s, file alone | in-suite duration s (vitest JSON) |
|---|---:|---|---|---|---|---:|---:|
| src/a11y.test.tsx | 14 | passed | `console witnesses (vitest)` (not sharded) | no | no (jsdom; `fetch` stubbed in every file) | 2.22 | 0.40 |
| src/console/CaseRoom.test.tsx | 69 | passed | `console witnesses (vitest)` (not sharded) | no | no (jsdom; `fetch` stubbed in every file) | 13.1 | 12.04 |
| src/console/ConsoleShell.test.tsx | 33 | passed | `console witnesses (vitest)` (not sharded) | no | no (jsdom; `fetch` stubbed in every file) | 29.55 | 28.03 |
| src/console/Dispatch.test.tsx | 26 | passed | `console witnesses (vitest)` (not sharded) | no | no (jsdom; `fetch` stubbed in every file) | 10.36 | 8.77 |
| src/console/Escalations.test.tsx | 27 | passed | `console witnesses (vitest)` (not sharded) | no | no (jsdom; `fetch` stubbed in every file) | 8.49 | 6.96 |
| src/console/Holds.test.tsx | 29 | passed | `console witnesses (vitest)` (not sharded) | no | no (jsdom; `fetch` stubbed in every file) | 11.29 | 9.79 |
| src/console/Ledger.test.tsx | 21 | passed | `console witnesses (vitest)` (not sharded) | no | no (jsdom; `fetch` stubbed in every file) | 1.93 | 0.36 |
| src/console/Quarantine.test.tsx | 30 | passed | `console witnesses (vitest)` (not sharded) | no | no (jsdom; `fetch` stubbed in every file) | 9.92 | 8.72 |
| src/console/Storm.test.tsx | 13 | passed | `console witnesses (vitest)` (not sharded) | no | no (jsdom; `fetch` stubbed in every file) | 1.36 | 0.28 |
| src/console/reason.test.tsx | 19 | passed | `console witnesses (vitest)` (not sharded) | no | no (jsdom; `fetch` stubbed in every file) | 1.24 | 0.06 |
| **10 files** | **281** | all passed | | | | | whole suite 30.8 s wall (`/usr/bin/time -p npx vitest run`) |

## 2. The coverage map — module → product code it runs

**Tool, not reading.** `coverage` is not installed and could not be (network wall), so the map was measured with a stdlib tracer on the interpreter's own monitoring API (`sys.monitoring`, PEP 669): `PY_START` is recorded once per code object and then disabled; `restart_events()` re-arms it at every test boundary, so each test gets its own set.
- In-process: `per_test.py <module> <out.json>` (verbatim in the Appendix) runs the module under `unittest` in one process and writes, per test id, every repo function (`path::qualname`, outside `packages/spine/tests/`) whose code started during that test, plus what ran in fixtures/import (`"fixtures"`).
- Subprocesses: `trace_site/usercustomize.py` (Appendix) on `PYTHONPATH` (with `INV_TRACE_DIR`/`INV_TRACE_ROOT`) records the same per child Python process, per module (this is how the published verifier, `tools/door.py`, `tools/session.py`, `evals/*.py` run as scripts, are seen).
- Run: the same serial, one-module-per-process run as §1, `SPINE_TEST_WORKER=4507`, with `per_test.py` in place of `python3 -m unittest` (the trace pass, 14:10–14:47 UTC). The union over tests + fixtures + subprocesses is the module's coverage. **945** distinct product functions ran under at least one module.
- Not traced: SQL. Every module that builds a container applies all 124 migrations (`packages/spine/tests/db_util.py:29` globs `db/migrations/[0-9]*.sql`, `:74-79` applies each at every `start_db()`), so a DB module covers the whole schema, not a measured subset.
- Python modules that read product files **as text** (static guards: SQL lint, CSS/TSX guards, canon extractors) cover those bytes though no function of them "runs"; they show 0 or few traced functions below.
- `web/src`: each vitest file's static transitive import closure over `web/src` (2b).

### 2a. Module → product code (traced)

**Re-emission:** the first report's 2a rolled the function-level map up to one cell per module listing every product *file* with its function count; that table is lost (**n.r.**). What survives in context whole is the per-module summary below, printed from the same trace on 2026-09-24: the number of distinct product functions the module ran (calls, not `<module>` bodies), the PostgreSQL containers it built (measured, §1), and its top four product areas by a specificity-weighted score (each traced function in file *f* adds 1 / (number of modules that run any function of *f*), summed per area — high = code few other modules reach). The file-level and function-level detail regenerates from the Appendix's tracer.

| module | distinct product functions run (traced, calls only) | PostgreSQL containers (⇒ all of `db/migrations/*` applied) | top product areas, specificity-weighted score (area = `packages/spine/<area>` unless named otherwise) |
|---|---:|---:|---|
| test_access_matrix | 0 | 1 | — (no product function ran in-process or in a traced subprocess) |
| test_adapter_sources | 0 | 0 | — (no product function ran in-process or in a traced subprocess) |
| test_api | 204 | 2 | `api` 2.0, `intake` 1.1, `console` 0.8, `understand` 0.5 |
| test_appeal_permanence | 0 | 1 | — (no product function ran in-process or in a traced subprocess) |
| test_assignment | 37 | 1 | `assign` 0.3, `statespec` 0.2, `route` 0.1, `store` 0.1 |
| test_assignment_words | 9 | 1 | `statespec` 0.1 |
| test_campus_window | 2 | 1 | `window` 0.7 |
| test_cascade | 4 | 0 | `notify` 0.1 |
| test_cascade_cancel | 227 | 1 | `api` 1.8, `notify` 0.8, `console` 0.7, `understand` 0.4 |
| test_cascade_wire | 136 | 1 | `notify` 2.0, `criteria` 0.4, `statespec` 0.2, `understand` 0.2 |
| test_channel_suppressions | 238 | 3 | `api` 1.7, `notify` 1.0, `console` 0.7, `understand` 0.4 |
| test_check_landing | 7 | 0 | `evals` 5.0, `tools` 0.7 |
| test_check_record | 15 | 0 | `evals` 15.0 |
| test_client | 41 | 0 | `understand` 0.7, `pii` 0.0 |
| test_confession | 193 | 1 | `notify` 3.4, `worker` 1.1, `understand` 0.4, `criteria` 0.4 |
| test_consent_carveout | 124 | 1 | `notify` 1.0, `criteria` 0.4, `statespec` 0.2, `understand` 0.2 |
| test_console | 37 | 1 | `triage` 0.5, `console` 0.3, `understand` 0.2, `store` 0.2 |
| test_console_approve | 245 | 1 | `api` 2.2, `console` 0.8, `notify` 0.7, `understand` 0.4 |
| test_console_design | 0 | 0 | — (no product function ran in-process or in a traced subprocess) |
| test_console_dispatch | 236 | 1 | `api` 2.5, `console` 0.8, `understand` 0.4, `workorder` 0.4 |
| test_console_escalations | 250 | 1 | `api` 2.3, `notify` 0.8, `console` 0.8, `understand` 0.4 |
| test_console_freeze | 197 | 1 | `api` 2.3, `console` 0.8, `understand` 0.4, `notify` 0.4 |
| test_console_holds | 220 | 1 | `api` 2.5, `console` 0.8, `notify` 0.6, `triage` 0.4 |
| test_console_instruction | 243 | 1 | `api` 2.3, `console` 0.8, `notify` 0.7, `understand` 0.4 |
| test_console_ledger | 270 | 1 | `api` 2.3, `store` 1.1, `console` 0.9, `proof` 0.7 |
| test_console_lexicon | 0 | 0 | — (no product function ran in-process or in a traced subprocess) |
| test_console_notices | 225 | 1 | `api` 1.7, `console` 0.8, `notify` 0.7, `understand` 0.4 |
| test_console_panel_sentences | 0 | 0 | — (no product function ran in-process or in a traced subprocess) |
| test_console_posture | 5 | 1 | `notify` 0.1, `console` 0.1, `reasons` 0.0 |
| test_console_quarantine | 216 | 1 | `api` 2.3, `intake` 1.3, `console` 0.8, `understand` 0.4 |
| test_console_reject | 248 | 1 | `api` 2.3, `notify` 0.9, `console` 0.7, `understand` 0.4 |
| test_console_route_guard | 163 | 0 | `api` 1.6, `console` 0.7, `understand` 0.4, `statespec` 0.2 |
| test_console_text_boundary | 229 | 1 | `api` 2.8, `console` 0.8, `verification` 0.5, `triage` 0.5 |
| test_corpus | 145 | 1 | `understand` 2.3, `statespec` 0.2, `notify` 0.2, `workorder` 0.1 |
| test_correction | 103 | 1 | `notify` 0.6, `criteria` 0.4, `statespec` 0.2, `understand` 0.2 |
| test_criteria_declared | 33 | 1 | `criteria` 0.2, `statespec` 0.1, `workorder` 0.1, `tenancy` 0.0 |
| test_criteria_dedupe | 16 | 0 | `criteria` 0.1, `workorder` 0.1 |
| test_criteria_expand | 49 | 2 | `criteria` 0.4, `statespec` 0.1, `workorder` 0.1, `tenancy` 0.0 |
| test_criteria_people | 34 | 1 | `criteria` 0.2, `statespec` 0.1, `workorder` 0.1, `tenancy` 0.0 |
| test_criteria_seal | 37 | 1 | `criteria` 0.2, `statespec` 0.1, `workorder` 0.1, `tenancy` 0.0 |
| test_crucible_boot | 0 | 0 | — (no product function ran in-process or in a traced subprocess) |
| test_damper | 28 | 1 | `intake` 2.8, `store` 0.1, `reasons` 0.0 |
| test_door_files | 5 | 0 | `tools` 5.0 |
| test_door_verdict | 18 | 0 | `tools` 18.0 |
| test_drain_worker | 29 | 1 | `intake` 3.3, `store` 0.1, `reasons` 0.0 |
| test_epoch_hold | 117 | 3 | `notify` 0.8, `criteria` 0.4, `statespec` 0.2, `understand` 0.2 |
| test_fictional_register | 3 | 0 | `pii` 0.0 |
| test_freeze | 3 | 1 | `notify` 0.1, `reasons` 0.0 |
| test_full_loop_rehearsal | 405 | 1 | `notify` 3.0, `api` 2.8, `understand` 1.5, `proof` 1.2 |
| test_gate_shards | 14 | 0 | `evals` 14.0 |
| test_graph_release | 0 | 1 | — (no product function ran in-process or in a traced subprocess) |
| test_health_seam | 209 | 1 | `api` 2.5, `understand` 0.8, `console` 0.8, `statespec` 0.2 |
| test_human_act_actor | 183 | 1 | `api` 1.6, `console` 0.8, `intake` 0.5, `understand` 0.4 |
| test_intake | 15 | 1 | `store` 0.3, `intake` 0.2, `tenancy` 0.0, `reasons` 0.0 |
| test_intake_interstitial | 199 | 1 | `api` 1.9, `intake` 1.1, `console` 0.7, `understand` 0.6 |
| test_landing_control | 0 | 0 | — (no product function ran in-process or in a traced subprocess) |
| test_lifecycle | 275 | 1 | `statespec` 3.0, `api` 2.4, `notify` 2.3, `console` 0.7 |
| test_living_loop | 480 | 1 | `api` 2.9, `notify` 2.8, `understand` 2.7, `worker` 2.7 |
| test_member_surface_floor | 0 | 0 | — (no product function ran in-process or in a traced subprocess) |
| test_memberships | 0 | 1 | — (no product function ran in-process or in a traced subprocess) |
| test_migration_release | 5 | 1 | `infra` 5.0 |
| test_migrations | 9 | 0 | `statespec` 0.1 |
| test_model_routing | 199 | 2 | `api` 1.8, `understand` 1.1, `console` 0.8, `worker` 0.7 |
| test_notice_page | 239 | 1 | `api` 1.8, `notify` 1.0, `console` 0.7, `understand` 0.4 |
| test_notice_templates | 128 | 6 | `notify` 0.5, `understand` 0.4, `criteria` 0.4, `statespec` 0.3 |
| test_notify_compose | 80 | 2 | `notify` 0.5, `criteria` 0.2, `understand` 0.2, `statespec` 0.1 |
| test_notify_dispatch | 87 | 1 | `notify` 0.6, `criteria` 0.2, `understand` 0.2, `statespec` 0.1 |
| test_notify_token | 14 | 1 | `notify` 0.2, `tenancy` 0.0 |
| test_oidc_expiry | 9 | 0 | `api` 0.2, `reasons` 0.0 |
| test_openai_adapter | 38 | 0 | `understand` 1.2 |
| test_overlay_release | 152 | 1 | `api` 1.0, `console` 0.6, `triage` 0.4, `understand` 0.4 |
| test_paging | 108 | 1 | `paging` 1.3, `worker` 0.9, `escalation` 0.4, `understand` 0.4 |
| test_pii | 64 | 1 | `understand` 1.2, `pii` 0.1 |
| test_pipeline | 117 | 2 | `understand` 1.5, `intake` 1.1, `walk` 0.3, `statespec` 0.2 |
| test_policy_floors | 133 | 1 | `notify` 1.1, `criteria` 0.4, `statespec` 0.2, `understand` 0.2 |
| test_prompts | 136 | 2 | `understand` 1.7, `statespec` 0.2, `notify` 0.2, `workorder` 0.1 |
| test_proof_chain | 102 | 1 | `notify` 0.5, `criteria` 0.4, `statespec` 0.2, `understand` 0.2 |
| test_proof_export | 126 | 1 | `proof` 1.2, `store` 1.0, `notify` 0.5, `criteria` 0.4 |
| test_proof_merkle | 111 | 1 | `store` 1.1, `notify` 0.5, `criteria` 0.4, `statespec` 0.2 |
| test_proof_verify | 120 | 1 | `store` 1.0, `notify` 0.5, `criteria` 0.4, `proof` 0.2 |
| test_provider | 83 | 1 | `understand` 2.8, `pii` 0.1 |
| test_provider_health | 33 | 1 | `understand` 0.6, `pii` 0.0 |
| test_q34_q35 | 116 | 1 | `notify` 0.8, `criteria` 0.4, `statespec` 0.2, `understand` 0.2 |
| test_readability_floor | 0 | 0 | — (no product function ran in-process or in a traced subprocess) |
| test_reason_visible | 234 | 2 | `api` 2.7, `notify` 0.8, `understand` 0.8, `console` 0.8 |
| test_reassess | 111 | 1 | `notify` 1.0, `criteria` 0.4, `statespec` 0.2, `understand` 0.2 |
| test_replay | 86 | 1 | `understand` 4.3, `pii` 0.1, `tenancy` 0.0 |
| test_restore_reach | 111 | 1 | `notify` 0.7, `criteria` 0.4, `statespec` 0.2, `understand` 0.2 |
| test_revoked_during_hold | 245 | 1 | `api` 1.7, `notify` 1.2, `console` 0.7, `understand` 0.4 |
| test_route | 38 | 3 | `route` 0.4, `statespec` 0.2, `reasons` 0.0 |
| test_route_properties | 13 | 1 | `route` 0.2 |
| test_runs_domain_separation | 16 | 0 | `understand` 0.2 |
| test_schema_immutability | 0 | 1 | — (no product function ran in-process or in a traced subprocess) |
| test_section22_seal | 8 | 0 | `evals` 8.0 |
| test_send_classes | 0 | 1 | — (no product function ran in-process or in a traced subprocess) |
| test_send_deferral | 119 | 1 | `notify` 0.9, `criteria` 0.4, `statespec` 0.2, `understand` 0.2 |
| test_send_policy | 107 | 1 | `notify` 0.6, `criteria` 0.4, `statespec` 0.2, `understand` 0.2 |
| test_send_worker | 129 | 1 | `notify` 1.1, `criteria` 0.4, `statespec` 0.2, `understand` 0.2 |
| test_session | 196 | 1 | `api` 2.4, `console` 0.8, `understand` 0.4, `statespec` 0.2 |
| test_session_oidc | 202 | 2 | `api` 2.6, `console` 0.7, `understand` 0.4, `statespec` 0.2 |
| test_session_tool | 130 | 0 | `tools` 43.3 |
| test_sms_inbound | 201 | 1 | `api` 1.9, `intake` 1.1, `console` 0.7, `understand` 0.5 |
| test_spend | 68 | 1 | `understand` 1.6, `pii` 0.1 |
| test_stale_clock | 244 | 1 | `api` 2.2, `worker` 1.0, `console` 0.7, `escalation` 0.6 |
| test_statespec | 37 | 0 | `statespec` 6.3 |
| test_stop_during_hold | 238 | 1 | `api` 1.7, `notify` 1.1, `console` 0.7, `understand` 0.4 |
| test_suite_integrity | 171 | 0 | `api` 1.6, `understand` 1.1, `console` 0.7, `tools` 0.7 |
| test_taxonomy | 63 | 1 | `understand` 1.3, `pii` 0.1 |
| test_tenancy_guard | 2 | 1 | `tenancy` 0.0 |
| test_tenant_coherence | 0 | 1 | — (no product function ran in-process or in a traced subprocess) |
| test_third_party_verifier | 126 | 1 | `verifier` 11.0, `store` 1.0, `proof` 0.7, `notify` 0.5 |
| test_tranche_stop_law | 92 | 0 | `evals` 14.0, `understand` 0.4, `statespec` 0.2, `notify` 0.2 |
| test_triage | 21 | 1 | `intake` 0.8, `triage` 0.5, `store` 0.1, `tenancy` 0.0 |
| test_triage_exits | 238 | 1 | `api` 2.3, `worker` 1.0, `console` 0.7, `understand` 0.4 |
| test_tsa_charter | 4 | 0 | `proof` 2.0 |
| test_understand | 43 | 1 | `understand` 1.5, `store` 0.2, `tenancy` 0.0, `pii` 0.0 |
| test_verification | 245 | 1 | `api` 2.3, `console` 0.7, `understand` 0.5, `verification` 0.5 |
| test_walk_front | 234 | 1 | `api` 1.7, `understand` 1.5, `console` 0.7, `walk` 0.7 |
| test_walk_join | 243 | 1 | `understand` 1.5, `proof` 1.2, `store` 1.1, `intake` 1.1 |
| test_walking_skeleton | 109 | 1 | `notify` 0.7, `criteria` 0.4, `statespec` 0.2, `understand` 0.2 |
| test_worker_seams | 125 | 1 | `worker` 1.7, `store` 1.1, `understand` 0.4, `window` 0.3 |
| test_workorder | 137 | 1 | `workorder` 2.6, `understand` 0.4, `route` 0.4, `statespec` 0.3 |

Modules with 0 traced functions are static guards over text, SQL-only modules (the schema is their product) or subprocess-only harnesses; §7b classifies them.

### 2b. `web/src` — static import closure per vitest file

Method: every relative `import`/`from` in each `*.test.tsx`, resolved (`.tsx`, `.ts`, `/index.*`, `?raw` stripped) and followed transitively over `web/src` (no instrumented coverage exists for `web/`).

| vitest file | `web/src` modules reached |
|---|---|
| `a11y.test.tsx`, `console/ConsoleShell.test.tsx`, `console/Ledger.test.tsx` | the whole router tree: `router.tsx`, `ReportPage.tsx`, `EmergencyHelp.tsx`, `SafetyLine.tsx`, `tokens.css`, every `console/*.tsx`, `console/lexicon.ts`, `console/reason.ts`, `console/console-shell.css`, `console/console-tokens.css` |
| `console/CaseRoom.test.tsx` | `console/CaseRoom.tsx`, `console/Entry.tsx`, `console/lexicon.ts`, `console/reason.ts` |
| `console/Dispatch.test.tsx` | `console/Dispatch.tsx`, `console/reason.ts` |
| `console/Escalations.test.tsx`, `console/reason.test.tsx` | `console/Escalations.tsx`, `console/lexicon.ts`, `console/reason.ts` |
| `console/Holds.test.tsx` | `console/Holds.tsx`, `console/reason.ts` |
| `console/Quarantine.test.tsx` | `console/Quarantine.tsx`, `console/reason.ts` |
| `console/Storm.test.tsx` | `console/Storm.tsx` |
| *(reached by no vitest file)* | `main.tsx` |

Python modules that read `web/src` as text (`grep -l -E "\"web\"|web/src" packages/spine/tests/test_*.py`; most build the path with `pathlib`): `test_console_design`, `test_console_lexicon`, `test_console_panel_sentences`, `test_member_surface_floor`, `test_readability_floor`, and part of `test_reason_visible` (the console's `reason.ts` gate).

## 3. The end-to-end set E\*

**§2's test, applied literally, per test.** A test is in E\* iff it has an ENTRY and an ARTIFACT, both read from its own per-test trace (§2) and its own body:
- ENTRY — *API*: a FastAPI route handler ran during the test (the 49 product routes, enumerated by importing `packages.spine.api.app` and walking `app.routes` through its included routers: 35 in `api/console_api.py`, 9 in `api/app.py`, 5 in `api/session.py`), or the test body itself calls the `TestClient` (a `require_operator` dependency or the app's validation handler can refuse before the handler runs). Sign-in/out is the entry's ceremony, not a driven feature, except in `test_session`/`test_session_oidc`. A test that only reaches GET routes is "read-only entry" (listed apart), except the two GETs that *are* their feature (`console_card_export`, the member's `notice_page`, which records its own fetch). *BEAT*: `packages/spine/worker.py::beat` ran. *CLI*: the test runs `verifier/verify_libration_export.py` as a subprocess.
- ARTIFACT — *VERIFIED*: `packages/spine/proof/verify.py::verify_export` ran, or the CLI's verdict/exit is asserted. *READBACK*: a GET route handler ran (the record read back through its own reader). *REFUSAL*: the body asserts a 4xx status from a route (regex over the body: `status_code , 4xx` / `4xx , …status_code` / `status_code == 4xx` / `(4xx, 4xx` / `in (4xx`).
- Not artifacts under §2's words: rows read back with the test's own SQL, and a route's 200 alone.

### 3a. The named candidates, one by one (read against §2: *public entry* — the console API, the worker's beat, the stranger's CLI — *to a verifiable, repeatable artifact*)

| candidate (module::Class.test) | entry actually used | artifact actually asserted | verdict by §2 |
|---|---|---|---|
| `test_full_loop_rehearsal::FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` | console API through the real app: `POST /api/reports` (`test_full_loop_rehearsal.py:551-561`), `/webhooks/sms/inbound` (`:398`), sign-in (`:487`), approve (`:628-637`), escalations (`:801-832`), freeze/lift (`:920-937`); **but dispatch and fold are driven by direct organ calls** — `run_send` (`:674`, `:751`, `:931`, `:943`), `fold_staging` (`:711`, `:724`, `:956`), `checkpoint_card` (`:957`) — not by the worker's beat | the export **served by the console route** (`:966`), written to a file, verified by `packages/spine/proof/verify.py::verify_export` against a pinned CA (`:974`), the story's order and counts asserted on the verified chain (`:980-1027`), one tampered byte refused at `chain` (`:1034-1041`) | **E\*** — the closest thing in the tree to the doctrine's model. Two divergences named: the organs between the API calls are called by the test, not by the beat; and the verifier is the in-repo `proof/verify.py`, **not** the published `verifier/verify_libration_export.py`. |
| `test_living_loop::LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` | the member's `POST /api/reports` (`test_living_loop.py:671-677`), then **`worker.beat`** (via `_beat`, `:527-531`) for every organ, console acts through the API (approve, freeze/lift, ledger, corrections, confessions, escalations) | the export read back through its own route (`:1124`, `GET /api/console/cards/{id}/export`, asserted from `:1125` on); **not cryptographically verified** — the beat's signer is a fake (`:1103`, `:1108`, `b"fake-token"`; the file says a real token is `test_proof_verify.py`'s subject, `:1097-1100`) | **E\*** (a stored record read back through its own reader). The only journey driven by the worker's beat. |
| `test_living_loop` — its 17 other tests | mixed; classified per test by the trace in 3b | — | see 3b (2 more are E\*) |
| `test_walk_join::JoinSeam.test_ONE_CARD_walks_INTAKE_to_UNSENT_and_is_PROVABLE` | **library calls**, not a public entry: `submit_report` (`test_walk_join.py:196`, the function behind `POST /api/reports`), `understand_and_route` (`:214`), `record_approval` (`:285`), `export_card` (`:325`) | export → file → `verify_export` (`:331`), tamper refused (`:354`) | **Not E\*** by the letter (entry fails; artifact holds). A composed integration witness; E\*-adjacent. |
| `test_walking_skeleton` (5 tests) | library calls: `assess_and_draft` (`test_walking_skeleton.py:139`), `record_approval` (`:173`), `claim_for_send`/`proceed_to_wire` (`:201-204`) | domain state read by SQL; stops at an authorized-but-unsent outbox item — "NOTHING SENDS, AND NOTHING IS FOLDED INTO THE PROOF CHAIN YET" (`:18-21`) | **Not E\*** (no public entry, no read-back through a product reader). |
| `test_walk_front` (5 tests) | `run_pipeline`/`route_card` with a stubbed `call` (library); one test reads `GET /api/intake/safety-posture` (`test_walk_front.py:225`, `:245`) | card state by SQL; the interstitial flag read through its route | **Not E\*** for the walks; `test_a_provider_OUTAGE_during_walks_FIRES_the_interstitial` is **read-only-entry** (the feature is driven by library calls; only its effect is read through the API) — listed separately in 3b. |
| `test_third_party_verifier` (10 tests) | **the stranger's CLI**: `subprocess.run([python, verifier/verify_libration_export.py, …])` (`test_third_party_verifier.py:44-45`, `:115-118`, `:211-214`) over a bundle file; the bundle itself is built by library calls (`assess_and_draft`, `record_approval`, `fold_staging`, `export_card`, imports `:30-35`), not through the console export route | exit code + the named failing layer (refusals at the boundary) and GREEN on the untampered bundle | **E\*** for the verifier feature: 9 tests. `test_z_the_tool_imports_NO_libration_code` is an AST check of the tool (no entry) → not E\*. **The only tests in the tree that run the published verifier**; no test hands a console-served export to it. |
| `test_proof_export::ProofExport.test_export_round_trips_through_a_FILE_and_a_tampered_FILE_fails` | library `export_card` → file | `verify_export` pass + tamper fail | **Not E\*** (no public entry). |
| `test_console_ledger::ConsoleLedgerTest.test_the_export_ROUTE_round_trips_through_verify_export` | `GET /api/console/cards/{id}/export` | `verify_export` on the route's bytes | **E\*** (the export feature driven through its entry to a verified artifact). |
| `test_send_worker` (20), `test_send_deferral` (9), `test_send_policy` (10), `test_send_classes` (1) | `run_send`/`_drive_queued` called directly (20 call sites in `test_send_worker.py`), or SQL/library only; 0 API calls, 0 `beat` calls (`grep -c` on each file) | domain rows by SQL | **Not E\*** (the worker's organ, not its beat). |

### 3b. E\* by test (mechanical, from the rule above)

**171 tests in 25 modules.** Entry/artifact mix over the 171: API-drive 162, CLI 9, BEAT 3 (all in `test_living_loop`); REFUSAL 106, READBACK 71, VERIFIED 11. Summed local wall-clock of the 25 modules that hold them: 485 s.

**Re-emission:** the per-module counts below are complete (they sum to 171). The first report listed every E\* test by name; the generated list is lost, and only the names that were on my screen are carried — where a module's list is incomplete, the rest is marked "+N n.r.". The rule regenerates the list exactly from the per-test trace.

| module | E\* tests / module tests | E\* tests (Class.test_…) — entry → artifact |
|---|---|---|
| test_api | 10/23 | `ApiSliceTest.`: `test_deflection_seal_malformed_id_is_422`, `test_deflection_seal_refused_without_live_deflection`, `test_empty_content_is_refused`, `test_every_bad_REPORT_body_gets_the_fixed_422_under_a_root_path_too`, `test_forged_tier_and_channel_refused_at_the_edge`, `test_handoff_confirmed_without_a_session_is_401`, `test_invalid_tier_is_refused_typed`, `test_oversize_reporter_ref_refused_door_f3`, `test_provenance_is_server_derived_door_f2`, `test_provenance_shape_enforced_at_the_edge` (all API-drive→REFUSAL; the ten names are from an earlier partial run of the rule; the final run's first five names and its count, 10, agree with it — the last five are carried, not re-confirmed) |
| test_cascade_cancel | 3/22 | `CascadeCancel.test_a_BAD_BODY_is_refused_422_with_nothing_echoed_under_a_root_path_too`, `…test_an_UNKNOWN_event_word_is_refused_by_naming_the_KNOWN_ones`, `…test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY` (API-drive→REFUSAL) |
| test_console_approve | 3/12 | `ApproveRoute.test_a_BLANK_reason_refuses_422`, `…test_a_MISSING_or_CROSS_TENANT_notice_is_the_FLAT_404`, `…test_a_NON_APPROVABLE_state_refuses_409_and_never_RE_SIGNS` (API-drive→REFUSAL) |
| test_console_dispatch | 18/23 | `Dispatch.test_a_GHOST_or_DEPARTED_seat_is_refused_WITHOUT_its_ref`, `…test_a_GHOST_seat_refuses_at_assign_time_and_writes_NOTHING`, `…test_a_MISSING_or_CROSS_TENANT_id_answers_the_FLAT_404_and_the_rival_stands`, `…test_a_REASSIGNED_AWAY_seat_cannot_ack_the_OLD_row_and_flip_the_LIVE_one` (API-drive→REFUSAL); +14 n.r. |
| test_console_escalations | 3/20 | `Escalations.test_a_BLANK_reason_refuses_422_and_the_task_STAYS_OPEN`, `…test_a_MISSING_or_CROSS_TENANT_task_is_the_FLAT_404`, `…test_a_SECOND_close_refuses_409_and_NAMES_THE_OPERATOR_not_the_person` (API-drive→REFUSAL) |
| test_console_freeze | 5/15 | `FreezeRoute.test_LIFTING_an_unfrozen_campus_is_409_and_NAMES_NOBODY`, `…test_a_BLANK_reason_refuses_422_in_BOTH_directions`, `…test_a_DOUBLE_THROW_is_409_naming_the_STANDING_owner`, `…test_a_reason_the_SCHEMA_would_refuse_is_refused_AT_THE_EDGE` (API-drive→REFUSAL); +1 n.r. |
| test_console_holds | 15/27 | `Holds.test_ONE_of_TWO_notices_on_a_slot_serves_the_audience_and_clause_3_STILL_HOLDS` (API-drive→READBACK), `…test_THE_LOOP_CLOSES` (API-drive→READBACK+REFUSAL), `…test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM` (API-drive→READBACK), `…test_a_DISCHARGE_over_a_LIVE_NOTICE_REFUSES_and_NAMES_THE_HONEST_ACT` (API-drive→REFUSAL); +11 n.r. |
| test_console_instruction | 7/12 | `InstructionRoute.test_PERSON_DATA_in_the_typed_line_is_REFUSED_VALUE_FREE`, `…test_a_BLANK_line_is_REFUSED_and_null_is_the_way_to_clear`, `…test_a_BRACE_in_the_typed_line_ROLLS_THE_WRITE_BACK`, `…test_a_SIGNED_notices_words_CANNOT_BE_RETYPED` (API-drive→REFUSAL); +3 n.r. |
| test_console_ledger | 3/9 | `ConsoleLedgerTest.test_a_SIGNED_IN_seat_STILL_GETS_the_whole_sealed_proof` (API-drive→READBACK), `…test_both_card_ROUTES_refuse_FLAT_with_no_enumeration_oracle` (API-drive→READBACK+REFUSAL), `…test_the_export_ROUTE_round_trips_through_verify_export` (API-drive→VERIFIED+READBACK+REFUSAL) |
| test_console_quarantine | 7/25 | `Quarantine.test_a_BLANK_reason_refuses_422_and_the_row_STAYS_ON_THE_SURFACE`, `…test_a_CROSS_TENANT_row_is_the_FLAT_404_and_the_RIVAL_row_STANDS`, `…test_a_FOLD_shaped_row_is_VISIBLE_and_REFUSES_re_admission`, `…test_a_REFUSED_re_entry_leaves_NO_SEAL_IN_THE_CHAIN` (API-drive→REFUSAL); +3 n.r. |
| test_console_reject | 9/14 | `RejectRoute.test_SIGN_THEN_REFUSE_ON_A_DRAFT_still_409s_and_the_SIGNATURE_STANDS`, `…test_a_BLANK_reason_refuses_422_THE_COVENANT_OWES_THE_DRAFTER`, `…test_a_DRAFT_CARRYING_DELIVERY_ROWS_is_REFUSED_AND_NOTHING_MOVES`, `…test_a_FLOWN_notice_can_NEVER_be_refused_…` (name truncated on screen) (API-drive→REFUSAL); +5 n.r. |
| test_console_text_boundary | 1/6 | `TextBoundaryRoutes.test_B1_the_SIGN_IN_route_refuses_a_NUL_or_a_surrogate_value_free` (API-drive→REFUSAL) |
| test_full_loop_rehearsal | 1/1 | `FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (API-drive→VERIFIED+READBACK+REFUSAL) |
| test_health_seam | 1/31 | `HealthSeam.test_the_REAL_api_routes_are_untouched_by_the_mount` (API-drive→READBACK+REFUSAL) |
| test_intake_interstitial | 1/4 | `Interstitial.test_an_open_breaker_ELEVATES_the_safety_line` (API-drive→READBACK) |
| test_lifecycle | 5/28 | `Lifecycle.test_route_409_for_a_non_approved_notice_and_422_for_blank_reason`, `…test_route_REFUSES_a_body_that_TRIES_to_name_a_withdrawer`, `…test_route_REFUSES_without_a_session`, `…test_route_flat_404_for_a_notice_this_seat_cannot_see` (API-drive→REFUSAL), `…test_the_PAGE_fi…` (name truncated on screen) |
| test_living_loop | 3/18 | `LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` (API-drive+BEAT→READBACK+REFUSAL), `…test_an_EXPIRED_APOLOGY_NEVER_FLIES_and_the_sweeper_ENDS_it` (API-drive+BEAT→READBACK), `…test_the_RAIL_REFUSES_A_SECOND_ARM_AT_THE_SCHEMA` (API-drive+BEAT→READBACK) |
| test_notice_page | 15/18 | `NoticePage.test_RE_FETCHES_are_counted_and_never_RE_DATE_the_first` (API-drive→READBACK), `…test_a_BOGUS_token_is_a_flat_404_no_enumeration_oracle` (API-drive→READBACK+REFUSAL), `…test_a_FAST_DLR_does_NOT_END_the_window_EARLY`, `…test_a_PREFETCH_inside_the_ruled_window_is_NOT_COUNTED` (API-drive→READBACK); +11 n.r. |
| test_reason_visible | 3/22 | `Routes.test_a_correction_refuses_an_all_INVISIBLE_harmed_name`, `Routes.test_a_real_reason_still_reaches_past_the_guard`, `Routes.test_every_route_refuses_every_invisible_reason` (API-drive→REFUSAL) |
| test_session | 9/18 | `SessionSeamTest.test_a_tampered_token_is_refused` (API-drive→REFUSAL), `…test_an_EXPIRED_session_token_is_refused` (API-drive→READBACK+REFUSAL), `…test_login_body_cannot_smuggle_an_identity`, `…test_login_is_an_anti_oracle` (API-drive→REFUSAL), `…test_login_then_whoami_carries_the_operator`; +4 n.r. |
| test_session_oidc | 29/40 | `OidcCrossingTest.test_LOSING_a_secret_fails_OPEN_by_default_and_CLOSED_under_the_latch`, `…test_TWO_INTERLEAVED_flows_each_get_their_OWN_token` (API-drive→READBACK+REFUSAL), `…test_a_DISABLED_seat_cannot_cross` (API-drive→READBACK), `…test_a_DISCOVERY_DOCUMENT_CLAIMING_ANOTHER_ISSUER_is_refused…` (name truncated on screen); +25 n.r. |
| test_stale_clock | 1/23 | `StaleClock.test_an_OPEN_escalation_BLOCKS_closing_the_card_as_a_409` (API-drive→REFUSAL) |
| test_third_party_verifier | 9/10 | `TheStandaloneVerifier.test_a_CANONICAL_tamper_is_refused_by_name`, `…test_a_CHAIN_tamper_is_refused_by_name`, `…test_a_MALFORMED_seq_range_is_UNUSABLE_not_a_crash`, `…test_a_MERKLE_tamper_is_refused_by_name`, `…test_a_TIMESTAMP_tamper_is_refused_by_name`, `…test_a_pinned_head_NOT_REACHED_is_refused_as_truncation`, `…test_a_pinned_head_that_MATCHES_the_chain_is_GREEN`, `…test_an_UNANCHORED_event_is_refused_by_name`, `…test_z_the_UNTAMPERED_bundle_is_GREEN` (CLI→VERIFIED) |
| test_triage_exits | 8/36 | `TriageExits.test_a_MISSING_safety_adjacent_is_REFUSED_never_defaulted`, `…test_a_wrong_state_ratify_is_a_409_not_a_500`, `…test_an_ENGAGED_OVERLAY_refuses_not_campus_as_a_409_NOT_a_crash`, `…test_manual_route_REFUSES_without_a_witnessed_session` (API-drive→REFUSAL); +4 n.r. |
| test_verification | 2/20 | `Attestation.test_an_UNKNOWN_code_is_refused_naming_the_SET_never_the_callers_word`, `…test_the_ROUTE_seals_the_SESSIONS_human_and_refuses_like_its_siblings` (API-drive→REFUSAL) |

**Read-only entry — 49 tests** (the feature is driven by library calls; only its effect is read through a GET) — listed for the orchestrator's ruling, NOT counted in E\*. Names carried: `test_walk_front::FrontSeam.test_a_provider_OUTAGE_during_walks_FIRES_the_interstitial`, `test_api::ApiEvidenceTest.test_the_EVIDENCE_endpoint_carries_the_shield_it_did_not_write`, `test_console_dispatch::Dispatch.test_the_READ_refuses_unsigned_401_flat_and_ANSWERS_a_witnessed_seat`, `test_console_holds::Holds.test_a_card_with_NO_holds_reports_four_empty_answers`, `test_health_seam::HealthSeam.test_healthz_answers_WITHOUT_a_session`, `test_health_seam::HealthSeam.test_healthz_answers_the_SAME_when_the_world_is_broken`; the other 43 names n.r.

**Driven through a public entry but ending in no §2 artifact — 82 tests** (they assert on SQL rows or return values after an API call or a beat; not E\* by the letter, E\* if the orchestrator reads a SQL read-back as "a stored record read back"). Names n.r.

### 3c. What E\* does not cover — facts the fan-out must carry

1. **The model artifact is never produced end to end.** The doctrine's model is "the export a stranger can verify with our published verifier". The published verifier (`verifier/verify_libration_export.py`) runs only in `test_third_party_verifier`, over a bundle built by library calls; the console-served export is verified only by the in-repo `packages/spine/proof/verify.py` (`test_full_loop_rehearsal`, `test_console_ledger::…test_the_export_ROUTE_round_trips_through_verify_export`). **No test hands a console-served export to the published verifier.**
2. **The worker's beat is an entry in exactly one module** (`test_living_loop`, 3 E\* tests). Every other dispatch/fold/anchor in E\* is a direct organ call (`run_send`, `fold_staging`, `checkpoint_card`), and the living loop's anchor uses a fake signer — so no E\* test anchors with a real RFC-3161 token through the beat.
3. **Most of E\* is refusals at the console boundary** (106 of 171). They are E\* by §2's words, but a refusal E\* test reddens only on sabotages of its own guard; as the "E" for other tests' sabotages the effective set is the few journeys: `test_full_loop_rehearsal` (1 test), `test_living_loop`'s beat journey, `test_third_party_verifier` (9), `test_console_ledger`'s export round trip — together 4 modules, **75.3 s** locally (16.76 + 25.05 + 16.17 + 17.28). I recommend E\*-core = those tests for the per-σ screen, and the full E\* for any σ that E\*-core does not redden before a DELETE is written — the orchestrator's call, recorded by a dated append to the doctrine's §2 as it requires.
4. **E\* is named here, not assumed**, but it is mechanical: fixture-only entries are not seen (a test whose only API call is in `setUpClass` is not counted), and the REFUSAL detector is a regex over the body (a body that mentions a 4xx it asserts *against* is counted). Each fan-out owner confirms the E\* members in its own modules against the doctrine's text before using them.

## 4. The carve-out list (doctrine §5), by test

Three parts, each by a stated rule; the per-test list (4d) is generated by that rule from the loader's test ids and is **first sight**: it over-includes (a keyword in a name is not proof of a boundary) and can under-include (a test that witnesses a boundary without saying so in its name is missed unless its whole module is carved). The fan-out investigator confirms each carve-out before any disposition; a test *absent* from the list is **not** thereby cleared for deletion.

### 4a. The guards that are themselves the law (the founder's list, §5 bullet 1)

| guard | where it runs | tests (all carved) |
|---|---|---|
| person-data scanner | `packages/spine/tests/test_fictional_register.py` — gate-check row `pii-lint` (`evals/run_evals.py:145`, on all six shard jobs) + its own shard 1 | 13: `FictionalRegisterTest.*` (all) |
| its runtime companion (same register, `packages/spine/pii.py`) | `test_pii.py` — same `pii-lint` row + its own shard 3 | 14: `PiiDetectorTest.*` (9), `PiiPipelineTest.*` (5) |
| the §22 seal and the pin tests | `test_section22_seal.py` (drives `evals/check_pins.py` as a subprocess, `test_section22_seal.py:256`) | 12: `Section22Seal.*` (T0–T9, the two extractions) |
| the canon pins themselves | `evals/check_pins.py` — oracle row `canon-pins` (`evals/run_evals.py:46`); **not a unittest module** | the row (never deletable); its witnesses are `test_section22_seal` above, plus `test_session_tool::TestTheCheckRowsCanGoRed.*` for the session tool's own pin rows |
| the mirror test | `test_door_files.py` (drives `tools/mirror_check.py`) | 9: `DoorFileMirror.*` (2), `MirrorCheckGoesRed.*` (7) |
| the drift and Card guards | `evals/run_evals.py` `run_drift_guard` / `run_card_guard` (`:215-259`, Card pin `CARD_SHA256` at `:211`), run first on every oracle job; **not unittest modules** | the two rows (never deletable). No unittest drives them directly; `test_section22_seal::Section22Seal.test_the_two_extractions_agree_block_for_block` reads the same EXECUTABLE blocks. |

**Not named in §5 but guarding the checkers — the orchestrator's ruling needed (I carve nothing here on my own reading):** `test_suite_integrity` (the suite runs every test it defines), `test_gate_shards` (the sharded gate runs every module and still goes red), `test_check_landing` (the landing checker: sealed set, append-only, trailers, person data), `test_check_record`, `test_landing_control`, `test_crucible_boot` (the founder's freeze can refuse), `test_session_tool` (walls, sealed list, handoff log), `test_door_verdict`, `test_adapter_sources`, `test_tranche_stop_law`. They test tooling, not the product; the §3 method sabotages product code and would rarely redden them, so **left to §3's table they would read "DELETE (asserts nothing about the product)"** — which would delete the oracle's own teeth. 4d's rule catches those of their tests whose names say walls, sealed paths, person data, append-only, but the question is module-wide and is yours.

### 4b. Security refusals and privacy boundaries — the rule

Applied to every one of the 2,464 test ids:

- **(M) module-wide** — every test of a module whose subject IS the boundary:

| module | boundary |
|---|---|
| `test_fictional_register` | LAW: person-data scanner (pii-lint) |
| `test_pii` | LAW: person-data runtime companion (pii-lint) |
| `test_section22_seal` | LAW: §22 seal + check_pins |
| `test_door_files` | LAW: CLAUDE.md/AGENTS.md mirror |
| `test_tenancy_guard` | tenancy/RLS: unset tenant context |
| `test_tenant_coherence` | tenancy/RLS: tenancy in the key |
| `test_access_matrix` | tenancy/RLS: role x surface privilege matrix (AC-16) |
| `test_graph_release` | privilege: class gate |
| `test_memberships` | privacy: anti-locating (membership only via typed joins) |
| `test_notify_dispatch` | authorization epoch |
| `test_epoch_hold` | authorization epoch across hold |
| `test_notify_token` | type lock (ApprovalToken) |
| `test_session` | session/acting-plane guard |
| `test_session_oidc` | OIDC identity crossing |
| `test_oidc_expiry` | signed-token expiry |
| `test_console_route_guard` | authorization census (require_operator) |
| `test_proof_verify` | proof verifier refusals |
| `test_third_party_verifier` | published verifier refusals |
| `test_proof_export` | export tamper refusal |
| `test_tsa_charter` | TSA token verifier / no egress |
| `test_schema_immutability` | immutable-at-rest refusals |
| `test_console_text_boundary` | text boundary (422) |
| `test_reason_visible` | visible-reason boundary |
| `test_channel_suppressions` | consent: STOP honored |
| `test_consent_carveout` | consent carve-out (emergency never silenced) |
| `test_stop_during_hold` | consent: STOP during hold |
| `test_revoked_during_hold` | declaration revoked during hold |

- **(N) by test name** in every other module — the test's NAME matches one of these (case-insensitive), except where a word means something else in a module (read, not guessed):

| class | regex over the test name | not applied in |
|---|---|---|
| person-data | `person.?data¦\bpii\b¦_pii_¦PERSON_DATA¦real_person` | — |
| tenancy/RLS | `foreign¦(?<![a-z])rival¦tenant¦\brls\b¦_rls_¦superuser¦privilege¦cross.?campus¦other_campus` | — |
| session/authn | `without_a_session¦no_session¦unset_session¦session_(operator¦seat¦tenant)¦cannot_see_this_tenant¦sign.?in¦cookie¦401¦403¦unauth¦forged_seat¦ghost¦departed¦require_operator¦a_machine_cannot` | — |
| authorization epoch/fence | `epoch¦fence¦freeze¦frozen¦kill.?switch¦\bcap\b¦_cap_¦revok¦stale_auth¦unapproved¦never_approves¦approv\w*_its_own` | `test_check_landing`, `test_crucible_boot`, `test_door_verdict`, `test_drain_worker`, `test_prompts`, `test_session_tool` |
| consent | `\bstop\b¦_stop_¦consent¦suppress¦opt.?out` | `test_adapter_sources`, `test_check_landing`, `test_client`, `test_door_verdict`, `test_tranche_stop_law` |
| proof/tamper | `tamper¦forg¦broken_chain¦unanchored¦immutable¦insert.?only¦append.?only¦never_edit¦rewrit` | — |
| non-disclosure | `leak¦withh¦shield¦names?_nobody¦enumerat¦oracle¦reporter¦anonym¦redact¦shred` | — |
| egress/spend | `real_provider¦leave_this_machine¦egress¦allowlist¦spend_ceiling¦funded_key¦never_reaches?_the_(wire¦ledger¦sealed)` | — |
| walls/hold-close | `(?<![a-z])walls?(?![a-z])¦walled¦hold.?close¦never.?open_lane¦sealed_(path¦file)¦founder.?lane` | — |
| injection/typed edge | `inject¦typed_edge¦validationerror¦firewall¦malformed_model` | — |
| refusal (generic) | `refus¦reject¦forbid¦denied¦deny` | — |

(`¦` stands for the regex alternation bar, escaped for the table.) A test whose ONLY match is *refusal (generic)* is listed as a **CANDIDATE**, not firm: a refusal is not necessarily a *security* refusal (a state-machine guard refuses too).

- **(F) the only witness of a ratified floor leg** — from 4c's last column: module-wide `test_corpus` (AC-6), `test_route_properties` (AC-11), `test_readability_floor` (AC-7 readability); by test `test_statespec::TestExhaustiveModelCheck.*` (AC-15, 4 tests), `test_statespec::TestLateNotCampusGuard.test_unserved_audience_blocks` (AC-1 D-059), `test_workorder::WorkOrderTest.test_ONE_HUNDRED_concurrent_creates_yield_EXACTLY_ONE_row` (AC-10), `test_pipeline::DegradedLandingTest.test_AC5_a_raw_report_reaches_the_operator_under_5_SECONDS` (AC-5), `test_gate_shards::RunnerVerdictTest.test_a_FAILING_shard_makes_the_runner_exit_NONZERO` (AC-8), `test_full_loop_rehearsal::FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (AC-1 scenario), `test_lifecycle::Lifecycle.test_REJECTING_every_draft_NEVER_completes_the_protect_track` (AC-1 D-057 at the store). A test caught by F and M is counted once, under F.

### 4c. The ratified floors (`exchange/MERGED_FLOORS_PROPOSAL.md`, AC-1…AC-16) → the tests that witness them

**Method (first sight).** A test witnesses a floor leg if (i) its own text, its class docstring or its module docstring names the floor (`git grep -n -E "AC-<n>([^0-9]|$)" -- packages/spine/tests web/src`, excluding the walled paths), or (ii) its subject is the floor cell's named subject (read from the module headers). "Floor number met" is not judged here — no test in the tree runs any floor at its ratified count (e.g. AC-6's 824-case corpus: the tree's `packages/spine/tests/corpus/*.json` hold **179** cases, counted as the sum of each file's `cases` array; AC-12's load legs and AC-13 have no witness at all). The carve-out question is **legs with exactly one witness**, and those tests are listed in the last column.

| floor | leg (from the merged-floor cell) | witnessing tests found | witnesses | carved out as the ONLY witness |
|---|---|---|---:|---|
| AC-1 | D-057 negative leg: reject/withdraw every draft ⇒ completion red | `test_lifecycle::Lifecycle.test_REJECTING_every_draft_NEVER_completes_the_protect_track` (docstring names it, `test_lifecycle.py:620-621`), `test_lifecycle::Lifecycle.test_NEITHER_path_completes_protect_VACUOUSLY`; model level `test_statespec::TestDischargeLaw.test_reject_never_completes_protect`, `.test_withdraw_never_completes_protect` (`test_statespec.py:103-106`), `TestRejectMatchesSign.test_a_REFUSED_DRAFT_still_never_completes_protect` | 5 | **`test_lifecycle::Lifecycle.test_REJECTING_every_draft_NEVER_completes_the_protect_track`** — the only witness at the store (the other four are model-level or a vacuity control); carved conservatively, reading "at the store" as its own leg |
| AC-1 | D-059 leg: late `closed_not_campus` with an owed audience ⇒ red | model level only: `test_statespec::TestLateNotCampusGuard.test_unserved_audience_blocks`. At the store the leg is pinned as **NOT enforced**: `test_console_holds::Holds.test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM` (`test_console_holds.py:798`; docstring `:54-66`: the store "enforces NEITHER the discharge law over `spine.audiences` (I1) nor terminals-clean over `spine.notices` (I5)") | 1 | **`test_statespec::TestLateNotCampusGuard.test_unserved_audience_blocks`** |
| AC-1 | end-to-end golden scenarios, verifier as a separate process | one scenario: `test_full_loop_rehearsal::…test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (in-process verifier); separate-process verifier: `test_third_party_verifier` (9 CLI tests, library-built bundle); model spine `test_statespec::TestWalkingSkeletonPath.test_happy_path` ("AC-1's spine at model level", `test_statespec.py:72`) | 3 modules | **`test_third_party_verifier`** (the only separate-process verifier; already carved as a security refusal) · **`test_full_loop_rehearsal`'s one test** (the only scenario verified end to end through the console export) |
| AC-2 | authorization-epoch negatives, zero provider calls | `test_notify_dispatch` (all), `test_epoch_hold` (all), `test_q34_q35`, `test_revoked_during_hold`, `test_stop_during_hold`, `test_send_policy`, `test_walking_skeleton::…test_A_REAL_CARD_WALKS_TO_AN_AUTHORIZED_BUT_UNSENT_OUTBOX_ITEM` ("Zero provider calls proves the epoch", `test_walking_skeleton.py:22`), `test_living_loop` freeze leg | many | — ; the **200×2 worker-race leg has no witness** (`test_walking_skeleton.py:22-23` says so) |
| AC-3 | per-channel delivery state machine (replay, out-of-order, forged higher state, demotion, honesty ceiling) | no test names AC-3; by subject: `test_cascade_cancel` (DLR moves; the `_DLR_MOVE` walk bound, `test_cascade_cancel.py:925`), `test_notice_page` (a fetch is never a state move — the honesty ceiling), `test_send_worker` | several | — ; the exhaustive pair matrix + 1,000 sequences/channel: **no witness** |
| AC-4 | state-machine obligations incl. handoff confirmation / premature terminalization | `test_overlay_release` (8), `test_statespec::TestOverlayHold` (4), `test_console_holds::Holds.test_THE_LOOP_CLOSES`, `test_api::ApiSliceTest.test_handoff_confirmed_without_a_session_is_401`; tripwire obligation `test_intake` tripwire tests (6) | many | — (store-level handoff performers: only `test_overlay_release`) |
| AC-5 | ≤5.0 s landing, breaker begins CLOSED, onset shape | `test_pipeline::PipelineTest.test_AC5s_TRANSITION_SHAPE_is_UNDER_the_floor_since_D135` (`test_pipeline.py:452`), `…test_the_breaker_starts_CLOSED` (`:912`), `DegradedLandingTest.test_AC5_a_raw_report_reaches_the_operator_under_5_SECONDS` (`:2585`), `DegradedLandingTest.test_a_DEGRADED_run_lands_the_card_in_triage_review` (`:2286`), 6 more `PipelineTest` breaker/hang tests (`:372`, `:537`, `:644`, `:694`, `:750`, `:771`), `test_client::ClientSeamTest.test_the_CONNECT_is_bounded_by_the_call_s_own_budget` (`test_client.py:658`) | 11 | **`test_pipeline::DegradedLandingTest.test_AC5_a_raw_report_reaches_the_operator_under_5_SECONDS`** (the only test that times the 5.0 s number on the landing) |
| AC-6 | the golden corpus + grading law | `test_corpus` (53 tests) — the only module | 1 module | **all of `test_corpus`** |
| AC-7 | accessibility + readability (CDC/FK) | `test_readability_floor` (4) — the only readability witness; automated WCAG scans: `web/src/a11y.test.tsx` (14) + the `axe` test in each console vitest file; `test_console_design` contrast ledger | several | **all of `test_readability_floor`**; **all of `web/src/a11y.test.tsx`** (the only route-census axe scan) |
| AC-8 | 24 per-gate oracle meta-tests; 1,440-case injection corpus | `test_section22_seal::Section22Seal.test_T7_the_fail_open_amendment_is_load_bearing`, `.test_T8_six_declared_four_wired_two_waived_in_place`, `.test_T8b_an_unwaived_placeholder_cannot_be_added_quietly`; `test_gate_shards::RunnerVerdictTest.test_a_FAILING_shard_makes_the_runner_exit_NONZERO`. Injection corpus: **no witness** (`test_understand` holds the typed edge, not a corpus) | few | the three `test_section22_seal` tests (already carved: law guard) and **`test_gate_shards::RunnerVerdictTest.test_a_FAILING_shard_makes_the_runner_exit_NONZERO`** |
| AC-9 | generated histories vs a reference model; 23P01 leg | **no witness found** (`git grep 23P01` in tests: none; the one AC-9 mention is a comment in `test_pipeline::PipelineTest.test_a_missing_model_pin_or_prompt_is_REFUSED_not_defaulted`, `test_pipeline.py:1615`) | 0 | — (unwitnessed floor) |
| AC-10 | 100 concurrent CMMS create races on one key (the create LEASE) | `test_workorder::WorkOrderTest.test_ONE_HUNDRED_concurrent_creates_yield_EXACTLY_ONE_row` ("AC-10, founder lane, verbatim floor", `test_workorder.py:213-218`) | 1 | **`test_workorder::WorkOrderTest.test_ONE_HUNDRED_concurrent_creates_yield_EXACTLY_ONE_row`**; the 3,000-kill matrix and the 15-minute ambiguity leg: **no witness** |
| AC-11 | property suite over routing | `test_route_properties` (26) — the only module (`test_route_properties.py:1-49`; its `test_the_depth_is_BELOW_the_ratified_floor_TRIPWIRE` pins that the depth is below the 2,000/property floor) | 1 module | **all of `test_route_properties`** |
| AC-12 | verifier tamper families; throughput/freshness load legs | tamper: `test_proof_verify` (9), `test_third_party_verifier` (10); load legs: **no witness** | 2 modules | — (tamper families: both carved as security refusals) |
| AC-13 | member/departed record answers, uniform failure shape | **no witness found** | 0 | — (unwitnessed floor) |
| AC-14 | tripwire lanes (12 × 200) | `test_intake` tripwire tests (6), the corpus tripwire lanes via `test_corpus`, `test_sms_inbound::SmsInbound.test_a_TRIPWIRE_body_gets_the_emergency_redirect_in_the_reply`, `test_triage` tripwire ordering (3) | many | — |
| AC-15 | worst-night replays; the H-5 executable-spec co-gate | `test_statespec::TestExhaustiveModelCheck` (4 tests; "AC-15's co-gate seed", `test_statespec.py:48-50`); replays: **no witness** | 1 class | **all four `test_statespec::TestExhaustiveModelCheck` tests** |
| AC-16 | registry-generated access matrix; non-disclosure; retro-elevation | `test_access_matrix` (6; `test_access_matrix.py:1`), `test_api::ApiEvidenceTest.test_the_EVIDENCE_endpoint_carries_the_shield_it_did_not_write` (`test_api.py:533-548`), `test_console::ConsoleReadPathTest.test_X2_the_shield_resolves_at_READ_TIME_from_the_ancestors_CURRENT_level` (`test_console.py:1405-1466`), `…test_a_SHREDDED_card_withholds_its_evidence_and_its_DIGEST`, `test_tenant_coherence::TenantCoherenceTest.test_the_TENANCY_LAW_is_NOT_VACUOUS` | 5+ | **all of `test_access_matrix`** (the only generated matrix; already carved as tenancy/RLS) |

### 4d. The carve-out list, by test (Python suite)

**Totals (by 4b's rule over the loader's 2,464 ids): FIRM 658 tests; CANDIDATE (generic refusal only) 346 tests; 1,004 tests caught in 106 of 122 modules.** *FIRM* = rule M, rule F, or a rule-N class other than generic refusal; *CANDIDATE* = the name matches only "refusal (generic)" — the fan-out owner decides whether it is a security refusal.

By rule: **M 316** tests (every test of the 27 modules of 4b; F claims none of them), **F 93** (`test_corpus` 53 + `test_route_properties` 26 + `test_readability_floor` 4 + 10 single tests), **N 595** (of which 346 caught by generic refusal alone). Label counts over the N-caught tests (a test can carry several labels): refusal (generic) 427, non-disclosure 60, tenancy/RLS 51, session/authn 39, authorization epoch/fence 38, walls/hold-close 32, proof/tamper 24, consent 15, egress/spend 8, person-data 6, injection/typed edge 1.

Modules with no test caught by the rule (16 of 122 — which does **not** clear their tests): `test_adapter_sources`, `test_assignment_words`, `test_check_record`, `test_console_design`, `test_drain_worker`, `test_intake_interstitial`, `test_member_surface_floor`, `test_paging`, `test_proof_chain`, `test_proof_merkle`, `test_provider_health`, `test_runs_domain_separation`, `test_send_classes`, `test_suite_integrity`, `test_walk_front`, `test_walk_join`.

**Re-emission:** the first report carried here one row per module with every caught test named (`Class.test — label [rule]`). That generated list is lost and is **n.r.**; the M and F parts are named in full above, and the N part is exactly reproducible — apply 4b's regexes to the test *names* from `unittest`'s loader at `cc207fd5`, with the "not applied in" exclusions, and classify as stated. I do not re-type N-caught names from memory: the names I saw on screen were from earlier drafts of the regexes and would not match the final counts.

### 4e. The console's vitest files (vitest's own test names)

| file | carved | why |
|---|---|---|
| `src/a11y.test.tsx` | ALL 14 | FLOOR AC-7: the only route-census `axe` scan (e.g. "axe — the necessary layer, never the sufficient one scans EVERY route the router declares — the census, not a list") and the two named AC-7 failures (focus move, live region) |
| `src/console/CaseRoom.test.tsx` | 3 of 69: "…finds no violation on the act panel", "…finds no violation on the case-room", a third whose name ends "…finds no axe violation with BOTH …" (full name n.r.) | FLOOR AC-7: this surface's automated WCAG scan |
| `src/console/ConsoleShell.test.tsx` | 2 of 33: "…finds no violation on /console, and REPORTS what it could not judge", "axe — the freeze switch finds no violation on the throw face" | same |
| `src/console/Dispatch.test.tsx` | 1 of 26: "…finds no violation on the lane with every act armed" | same |
| `src/console/Escalations.test.tsx` | 2 of 27: "…finds no violation on the act on a queue row", "…finds no violation on the last-inch surface" | same |
| `src/console/Holds.test.tsx` | 1 of 29: "…finds no violation on the lane with every act armed" | same |
| `src/console/Ledger.test.tsx` | 1 of 21: "…finds no violation on the ledger, clean or broken" | same |
| `src/console/Quarantine.test.tsx` | 2 of 30: "…finds no violation on the act on a destroyed row", "…finds no violation on the dead-letter surface" | same |
| `src/console/Storm.test.tsx` | 1 of 13: "the queue, drawn whole in the ceremony's grammar has no serious axe violations" | same |
| `src/console/reason.test.tsx` | ALL 19 | boundary: the console's visible-reason gate (`hasVisibleCharacter` refuses zero-width and format characters), the client half of `test_reason_visible` |

"…" marks the part of a name that was cut on my screen — for all but the third CaseRoom test it is the describe prefix "axe — the necessary layer, never the sufficient one"; the carried tails are verbatim. **46 of 281** vitest tests carved (rule: every test whose full name contains "axe", plus the two whole files). The rest of the vitest suite renders components against a stubbed `fetch`: UI-side gating ("offers NO act when no one is at the seat") is not the security boundary — the server's `require_operator` is — so none of it is carved on that ground; the G8 owner decides it by §3.

## 5. The baseline measures (doctrine §6), by definition

**The window.** The ten most recent *completed* `ai-code-gates` runs on `main` at 13:27 UTC on 2026-09-24, ending at the inventoried tree's own run: `gh run list --branch main --workflow ai-code-gates.yml --limit 12 --json databaseId,headSha,event,status,conclusion,attempt,createdAt` (the newest row, 36005818363 on d54b97b9, was `in_progress` and is after the inventoried sha — excluded). Per run: `gh run view <id> --json databaseId,headSha,attempt,conclusion,createdAt,updatedAt,jobs`. Run ids, newest first: **35997344679, 35995678552, 35989883287, 35984048247, 35982567715, 35980692700, 35977783731, 35976526604, 35973377869, 35972143769** (all `event=push`, all created 2026-09-24 07:54–12:10 UTC).

### 5a. Runtime — the definition is NOT measurable from the CI record as it stands

*Definition (§6):* the wall-clock of each oracle shard's `spine-statespec` row, mean and max over the window.

**Not established.** On a green run the row's wall-clock is not in the record:
- `evals/run_evals.py:265` prints the row's header, `:267` runs it with `capture_output=True`, and on success `:283` prints only `  ✓ pass` — the runner's own `wall …s` line (`evals/statespec_shards.py:539-543`) is printed only inside the failure tail (`:287`, last 15 lines).
- Python's stdout is block-buffered under Actions (no `PYTHONUNBUFFERED` in `.github/workflows/ai-code-gates.yml` or `evals/`), so every line of the oracle step carries the same timestamp. Measured: in run 35997344679 shard 1 (`gh run view --job 107625320406 --log`), all 24 oracle lines from `== run_evals: the oracle ==` to `== RESULT: GREEN ✅ ==` are stamped `2026-09-24T12:21:09.52…`, although the step ran 12:10:22 → 12:21:09.

So the row's own start/end cannot be read off a green job; any number I gave for it would be an estimate, and none is given.

**What IS measured (labelled, not substitutes):**

1. Per shard, the duration of the job step `Run the oracle` (which runs EVERY oracle row — drift, Card, canon-pins, spine-statespec, db-apply and the four wired gate-checks — not the statespec row alone) and of the whole job, from `jobs[].steps[].startedAt/completedAt` and `jobs[].startedAt/completedAt`. Cells are `step s / job s`:

| run id | head sha | created (UTC) | attempt | conclusion | shard 1 | shard 2 | shard 3 | shard 4 | shard 5 | shard 6 |
|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| 35997344679 | cc207fd5 | 2026-09-24T12:10 | 1 | success | 647 / 668 | 733 / 758 | 590 / 607 | 380 / 399 | 544 / 565 | 603 / 624 |
| 35995678552 | bd1f50a9 | 2026-09-24T11:53 | 1 | failure | 644 / 668 | 652 / 681 | 424 / 445 | 513 / 532 | 575 / 604 | 604 / 620 **FAILURE** |
| 35989883287 | f2bdb7b7 | 2026-09-24T10:53 | 1 | failure | 644 / 658 | 640 / 659 | 576 / 587 | 519 / 532 | 582 / 594 | 540 / 552 **FAILURE** |
| 35984048247 | 829dc8de | 2026-09-24T09:54 | 1 | success | 663 / 676 | 723 / 735 | 578 / 588 | 513 / 525 | 473 / 490 | 524 / 538 |
| 35982567715 | 99d5b0ad | 2026-09-24T09:39 | 1 | success | 565 / 577 | 720 / 732 | 606 / 620 | 504 / 516 | 594 / 608 | 606 / 617 |
| 35980692700 | 1dbe9ab8 | 2026-09-24T09:21 | 1 | failure | 648 / 662 | 724 / 735 | 501 / 516 | 584 / 601 | 570 / 585 | 543 / 557 **FAILURE** |
| 35977783731 | 8a6815b9 | 2026-09-24T08:52 | 1 | failure | 572 / 585 | 649 / 661 **FAILURE** | 492 / 507 | 638 / 651 | 544 / 565 | 696 / 710 |
| 35976526604 | d4f8ecca | 2026-09-24T08:39 | 1 | success | 593 / 608 | 581 / 594 | 503 / 516 | 579 / 596 | 589 / 602 | 680 / 696 |
| 35973377869 | 3f0d8c1c | 2026-09-24T08:07 | 1 | success | 575 / 586 | 653 / 671 | 444 / 461 | 560 / 572 | 395 / 412 | 443 / 457 |
| 35972143769 | 3cf43416 | 2026-09-24T07:54 | 1 | success | 565 / 576 | 537 / 557 | 527 / 538 | 645 / 657 | 615 / 626 | 451 / 469 |

| shard | 'Run the oracle' step: mean s | max s | job: mean s | max s | n |
|---:|---:|---:|---:|---:|---:|
| 1 | 611.6 | 663 | 626.4 | 676 | 10 |
| 2 | 661.2 | 733 | 678.3 | 758 | 10 |
| 3 | 524.1 | 606 | 538.5 | 620 | 10 |
| 4 | 543.5 | 645 | 558.1 | 657 | 10 |
| 5 | 548.1 | 615 | 565.1 | 626 | 10 |
| 6 | 569.0 | 696 | 584.0 | 710 | 10 |

   Caveat: the partition's contents are not constant across the window (run 35977783731 on 8a6815b9 ran "20 of **121** modules" on shard 2; the later trees have 122), so "shard k" names a slot, not a fixed module set.

2. The `spine-statespec` row's own wall-clock where the record DOES carry it — the four red shards, whose failure tail includes the runner's verdict line:

| run | shard | row wall (printed) | tests | `Run the oracle` step | step − row (the other rows) | failing test |
|---|---:|---:|---:|---:|---:|---|
| 35995678552 (bd1f50a9) | 6 | 444.4 s | 408 (errors=1, skipped=1) | 604 s | 160 s | `test_session_tool` `make_repo` → `shutil.copytree` of the session template raced git's `.git/objects/maintenance.lock` (`test_session_tool.py:164` in the CI traceback) |
| 35989883287 (f2bdb7b7) | 6 | 397.9 s | 408 | 540 s | 142 s | same signature |
| 35980692700 (1dbe9ab8) | 6 | 400.4 s | 408 | 543 s | 143 s | same signature |
| 35977783731 (8a6815b9) | 2 | 486.3 s | 363 (failures=1) | 649 s | 163 s | `test_migration_release` `command` (`test_migration_release.py:91`): `psql … FATAL: the database system is not yet accepting connections` |

   Commands: `gh run view --job <job id> --log` for jobs 107619899466, 107601168765, 107571586397, 107562247183, then the lines after `• gate: spine-statespec`. Four values, all from red shards; they are not a sample of green rows and are not offered as the mean/max the definition asks for.

**What would make the definition measurable** (a checker change, the orchestrator's and founder's call, not made here): the row's wall printed on success — `evals/run_evals.py` is canon-embedded (drift-guarded) — or `PYTHONUNBUFFERED=1` on the oracle step of `.github/workflows/ai-code-gates.yml` (also a drift-guarded EXECUTABLE block), after which the row's header line and the next row's header line carry real timestamps.

### 5b. Flake rate

*Definition (§6):* the number of runs in which a shard failed and a re-run of the same bytes passed, divided by the number of runs, over the same window.

**By the letter: 0 / 10 = 0.0.** Every run in the window has `attempt = 1` (`gh run view <id> --json attempt`), and `gh run list --workflow ai-code-gates.yml --commit <sha>` returns exactly one run for each of the ten head shas — no re-run of the same bytes exists in the window, so the numerator is 0.

**Why that 0 is not evidence of stability (said plainly):** 4 of the 10 runs were red on one shard (35995678552, 35989883287, 35980692700 on shard 6; 35977783731 on shard 2) and none was re-run, so the definition could not see a flake even if all four were flakes. Three of the four carry one signature (the session-template copy racing git's background `maintenance.lock`) on three different trees; the docket calls it "the template race" and names T-1 (#210) as its cure (`exchange/DOCKET-2026-09-24.md` on the checkpoint branch, 18:45 IST entry). The fourth is a container that was not yet accepting connections. Whether either is a flake in the definition's sense is **not established** — establishing it requires a re-run of the same bytes. Recommendation for the before/after measure: re-run every red `main` shard once (`gh run rerun <id> --failed`, the orchestrator's act) so the definition has a numerator to count.

## 6. The fan-out partition and the sabotage method

### 6a. The partition — one owner per group, sabotages owned per product function

**Why this shape.** Test coverage overlaps heavily across modules — the column "functions its modules run in OTHER groups' areas" shows it (e.g. a console-act module runs `statespec/model.py`, `notify/*`, `understand/*` through the app). No partition of *test modules* can make coverage disjoint. What CAN be made disjoint is the **sabotage ownership**: every traced product function (945 in all) belongs to exactly one group by the path it lives in, so each σ is written, applied and run **once**, by one owner, and never collides; the σ ledger (diff + every covering test's red/green + E\* run lines) is shared, and each owner then writes the per-test dispositions for the tests in its modules from the ledger. Test modules were assigned to the group owning the product area their traced calls weight most (specificity-weighted, §2a's score; an automatic first cut), then adjusted by hand where a module's subject is plainly another area; the table was computed from the trace and the timing passes.

**Definitions of the columns.** *owned product functions* = traced functions (not `<module>`) whose file lies in the group's areas, run by any test anywhere → the σ count at **one σ per function** (a floor; §3 asks for one per assertion class). *in sealed files* = of those, functions in `tools/session.py`'s SEALED paths (no σ allowed, 6b rule 6). *run only in fixtures* = owned functions no test body runs (a σ there reddens whole classes; see rule 8). *est. serial σ wall* = Σ over owned, non-sealed, test-run functions of (the local wall-clock of every module whose tests run that function + every module whose E\* tests run it), one worker, no parallelism. *carved-out tests* = firm + candidate from §4d.

| group | modules | tests | local wall s (sum) | owned product functions run by ANY test (σ, 1/function) | in sealed files (no σ) | run only in fixtures | functions its modules run in OTHER groups' areas | carved-out tests (§4, firm+candidate) | E\* tests | est. serial σ wall, 1 worker (h) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| G1 intake + understanding | 21 | 489 | 389 | 175 | 11 | 0 | 198 | 134 | 1 | 7.2 |
| G2 route + criteria + statespec + workorder | 12 | 333 | 209 | 130 | 0 | 0 | 61 | 103 | 0 | 10.3 |
| G3a notify: authorization, epoch, fence | 13 | 137 | 250 | 37 | 0 | 0 | 231 | 91 | 0 | 3.6 |
| G3b notify: delivery, channels, corrections | 13 | 261 | 307 | 72 | 0 | 0 | 273 | 105 | 23 | 4.6 |
| G4a console reads + session + authorization | 13 | 268 | 234 | 133 | 0 | 0 | 279 | 170 | 59 | 4.0 |
| G4b console acts | 12 | 227 | 206 | 100 | 0 | 0 | 320 | 106 | 75 | 1.8 |
| G5 proof + store + worker + verifier | 9 | 65 | 147 | 89 | 0 | 16 | 137 | 43 | 9 | 2.6 |
| G6 schema: SQL laws in db/migrations | 8 | 74 | 109 | 0 | 0 | 0 | 9 | 57 | 0 | 0.0 |
| G7 oracle + tooling (orchestrator's ruling first, §4a) | 13 | 528 | 206 | 209 | 22 | 7 | 171 | 181 | 0 | 1.4 |
| G8 console surface (web/src) + its text guards | 5 | 62 | 1 | 0 | 0 | 0 | 0 | 7 | 0 | 0.0 |
| G0 journeys (E*-core owners) | 3 | 20 | 58 | 0 | 0 | 0 | 507 | 7 | 4 | 0.0 |

(Row sums: 122 modules; 2,464 tests; 1,004 carved; 171 E\*.)

- **G1 intake + understanding** — owns `packages/spine/intake`, `packages/spine/understand`, `packages/spine/triage`, `packages/spine/pii.py`; modules: `test_intake`, `test_damper`, `test_drain_worker`, `test_triage`, `test_pipeline`, `test_understand`, `test_taxonomy`, `test_client`, `test_provider`, `test_provider_health`, `test_openai_adapter`, `test_model_routing`, `test_replay`, `test_spend`, `test_prompts`, `test_runs_domain_separation`, `test_corpus`, `test_pii`, `test_intake_interstitial`, `test_sms_inbound`, `test_walk_front`
- **G2 route + criteria + statespec + workorder** — owns `packages/spine/route`, `packages/spine/criteria`, `packages/spine/statespec`, `packages/spine/walk.py`, `packages/spine/window.py`, `packages/spine/workorder`; modules: `test_route`, `test_route_properties`, `test_criteria_declared`, `test_criteria_dedupe`, `test_criteria_expand`, `test_criteria_people`, `test_criteria_seal`, `test_campus_window`, `test_statespec`, `test_assignment`, `test_assignment_words`, `test_workorder`
- **G3a notify: authorization, epoch, fence** — owns `packages/spine/notify/compose.py`, `packages/spine/notify/dispatch.py`, `packages/spine/notify/token.py`, `packages/spine/notify/freeze.py`, `packages/spine/notify/reassess.py`, `packages/spine/notify/draft.py`, `packages/spine/protect.py`, `packages/spine/reasons.py`; modules: `test_notify_compose`, `test_notify_dispatch`, `test_notify_token`, `test_epoch_hold`, `test_q34_q35`, `test_revoked_during_hold`, `test_stop_during_hold`, `test_send_policy`, `test_freeze`, `test_console_posture`, `test_walking_skeleton`, `test_policy_floors`, `test_reassess`
- **G3b notify: delivery, channels, corrections** — owns `packages/spine/notify` (all files not named in G3a); modules: `test_cascade`, `test_cascade_wire`, `test_cascade_cancel`, `test_send_worker`, `test_send_deferral`, `test_channel_suppressions`, `test_consent_carveout`, `test_notice_page`, `test_notice_templates`, `test_confession`, `test_correction`, `test_restore_reach`, `test_lifecycle`
- **G4a console reads + session + authorization** — owns `packages/spine/api/session.py`, `packages/spine/api/oidc.py`, `packages/spine/api/app.py`, `packages/spine/console`; modules: `test_session`, `test_session_oidc`, `test_oidc_expiry`, `test_console_route_guard`, `test_health_seam`, `test_api`, `test_console`, `test_console_notices`, `test_console_ledger`, `test_console_escalations`, `test_console_text_boundary`, `test_reason_visible`, `test_human_act_actor`
- **G4b console acts** — owns `packages/spine/api/console_api.py`, `packages/spine/assign`, `packages/spine/escalation.py`, `packages/spine/paging.py`, `packages/spine/verification.py`; modules: `test_console_approve`, `test_console_reject`, `test_console_freeze`, `test_console_instruction`, `test_console_dispatch`, `test_console_holds`, `test_console_quarantine`, `test_overlay_release`, `test_paging`, `test_stale_clock`, `test_triage_exits`, `test_verification`
- **G5 proof + store + worker + verifier** — owns `packages/spine/proof`, `packages/spine/store`, `packages/spine/worker.py`, `packages/spine/tenancy.py`, `verifier`, `infra`; modules: `test_proof_chain`, `test_proof_export`, `test_proof_merkle`, `test_proof_verify`, `test_third_party_verifier`, `test_tsa_charter`, `test_worker_seams`, `test_tenancy_guard`, `test_migration_release`
- **G6 schema: SQL laws in db/migrations** — owns `db`; modules: `test_access_matrix`, `test_appeal_permanence`, `test_graph_release`, `test_memberships`, `test_schema_immutability`, `test_tenant_coherence`, `test_send_classes`, `test_migrations`
- **G7 oracle + tooling (orchestrator's ruling first, §4a)** — owns `evals`, `tools`, `scripts`, `crucible`, `session`; modules: `test_check_landing`, `test_check_record`, `test_gate_shards`, `test_suite_integrity`, `test_section22_seal`, `test_door_files`, `test_door_verdict`, `test_session_tool`, `test_landing_control`, `test_crucible_boot`, `test_adapter_sources`, `test_tranche_stop_law`, `test_fictional_register`
- **G8 console surface (web/src) + its text guards** — owns `web`; modules: `test_console_design`, `test_console_lexicon`, `test_console_panel_sentences`, `test_member_surface_floor`, `test_readability_floor` (and the 10 vitest files)
- **G0 journeys (E\*-core owners)** — owns no product area; modules: `test_full_loop_rehearsal`, `test_living_loop`, `test_walk_join`

All traced product functions: 945; owned by no group: 0. Ownership is by longest path: G3a's eight named files are carved out of G3b's `packages/spine/notify`, and G4a/G4b split `packages/spine/api` file by file.

**Groups whose σ are not Python functions (no traced function to own):**
- **G6 schema** — its product is SQL. `db/migrations/[0-9]*.sql` (124 files) carries 57 `CREATE POLICY`, 58 `CREATE TRIGGER`, 192 `CHECK (`, 57 `GRANT`, 58 `FORCE ROW LEVEL SECURITY` (`cat db/migrations/[0-9]*.sql | grep -c -E …`) ≈ **422 schema laws → ≈ 422 σ**. Which DB modules touch which table is not traced; running all 94 DB modules per σ (1,897 s ≈ 32 min each, their summed local wall) is not feasible, so per σ run G6's 8 modules (109 s) + E\*-core (75 s): **≈ 21.6 h serial** (422 × 184 s), and the full DB set only for a σ that nothing in that screen reddens. G6 should own **every** migration σ, including laws exercised mainly by other groups' modules.
- **G8 console surface** — `web/src` has 16 product files, 5,828 lines, 74 top-level `function`/arrow-`const` definitions (`grep -c -E '^\s*(export )?(function|const) [A-Za-z_]+\s*(=\s*(\(|async)|\()'`) → ≈ 74 σ; per σ the vitest files that import the file (1–30 s each, 1b) + the five Python text guards (< 1 s): **≈ 0.3 h serial**. **No E\* test renders the console**, so by §3's table every vitest test that some σ reddens is KEEP (no E reddens on it); only decorating tests (no σ reddens them) can go.
- **G0 journeys** — owns no σ. Its owner (i) establishes the E\* baseline (all 171 green, runtime) before any σ runs and after the last, (ii) writes the dispositions for the 15 non-E\* tests of `test_living_loop` and `test_walk_join`'s one test from the shared ledger.
- **G7 oracle + tooling** — its σ would edit `evals/check_landing.py`, `evals/check_record.py`, `tools/door.py`, `tools/mirror_check.py`, `tools/session.py` (22 of its 209 traced functions are in sealed `evals/` files and get no σ). **Recommend the orchestrator rules §4a's question before this group is dispatched**; left to §3 its tests read "asserts nothing about the product".

**Parallelism.** Each group is one worker id (own worktree, own `spine-intake-test-pg-W` on port `5501+W`, own `SPINE_TEST_WORKER=W`) and can run beside the others; memory is the cap (`evals/statespec_shards.py:41-47`: a migrating container peaks ~150–180 MiB; the runner caps itself at 6). At ≤ 6 concurrent groups the long poles are G6 (≈ 21.6 h) and G2 (≈ 10.3 h: `statespec/model.py` and `route/*` are run by tests in dozens of modules, so each σ there runs many modules) — both can be split across two worker ids by halving their owned function list. Nothing here was run to calibrate these hours; they are sums of measured module runtimes under the stated formula.

### 6b. The sabotage method — one recipe, re-runnable by a stranger, the same for every group

For group *G* with owner worker id *W* (its own worktree at the pinned sha, its own `SPINE_TEST_WORKER=W`, so its container `spine-intake-test-pg-W` and port `5501+W` collide with no other group):

1. **C(T) per test, from the trace, not from reading.** Re-run the tracer used here (`per_test.py`, Appendix; stdlib `sys.monitoring`, `PY_START` re-armed at every test boundary) on each module of *G*: `SPINE_TEST_WORKER=W PYTHONDONTWRITEBYTECODE=1 python3 per_test.py <module> out.json` from the worktree root. `out.json["tests"][test_id]` is the list of `path::qualname` product functions that ran during that test; `["fixtures"]` is what ran in `setUpClass`/import. (Subprocess code — the published verifier, `tools/*.py`, `evals/*.py` run as scripts — is captured only at module level, by the `usercustomize.py` shim on `PYTHONPATH`; SQL in `db/migrations/*` is not traced at all — every DB-building module covers all migrations.)
2. **Enumerate sabotages over the group's OWNED functions** (the product areas assigned to *G* in 6a): for each owned function that any test in the suite runs (6a's σ column — ownership is suite-wide), at least one σ per assertion class the covering tests make — (a) invert the guarding condition, (b) delete the refusal/raise branch, (c) change the constant (threshold, literal, status code), (d) skip the write (drop the INSERT/stage/seal call), (e) swallow the error (`except …: pass`), (f) drop the lock (`FOR UPDATE`, advisory lock, CAS predicate). For SQL-enforced laws (CHECKs, triggers, RLS policies, grants) the σ is a one-hunk edit to the migration file — `start_db()` rebuilds every container from the on-disk migrations (`packages/spine/tests/db_util.py:29` globs `db/migrations/[0-9]*.sql`; `:74-79` applies each at every `start_db()`), so a migration σ takes effect on the next module run. Each σ is one hunk, named `G-<n>-<function>-<class>`, kept as `git diff > σ.diff`.
3. **Run.** `git apply σ.diff`; run every module of the suite that the reverse coverage map says runs the sabotaged function (not only *G*'s — the verdict is per test, wherever it lives): `SPINE_TEST_WORKER=W python3 -m unittest -v packages.spine.tests.<m>`; record each test red/green with the run line. If any test reddened, run **E\*** on σ (§3's list; practical subset: the E\* tests whose traced C(E) contains the sabotaged function — an E\* test that never executes the sabotaged Python function cannot change verdict on it, **except** for SQL σ, module-level code and subprocess-executed code, where the whole E\* list runs). `git checkout -- .` after each σ; never two σ at once.
4. **Verdict per test** by the doctrine's §3 table; every KEEP/FOLD/DELETE cites σ's diff, T's run line, and the E\* run lines. Carved-out tests (§4) are still run (their red/green is evidence for the others) but always KEEP.
5. **Sanity rails.** Before the first σ, the group runs its modules and E\* on the clean tree (all green, the baseline); after the last σ, `git status --short` is empty. A σ that reddens nothing at all is itself a finding (the function is unwitnessed), recorded, not discarded.
6. **No σ touches a sealed path, even uncommitted in a scratch worktree** — `tools/session.py:108-121`'s `SEALED` list names product and oracle bytes: `packages/spine/understand/prompts.py`, `evals/run_evals.py`, `evals/statespec_shards.py`, `evals/check_pins.py`, `.github/workflows/ai-code-gates.yml`, `loop.sh`, `.gitignore`, `packages/spine/pyproject.toml` (plus the canon files). A test whose covered functions lie only in sealed files cannot be disposed by σ; it stays KEEP unless the orchestrator rules a method for it. (The traced functions in sealed files are counted in 6a's "in sealed files" column.)
7. **Deleting a whole module can need a sealed edit** (for step 4's batches, found while inventorying): `evals/statespec_shards.py:155-156` names five HEAVY modules (`test_pipeline`, `test_workorder`, `test_console`, `test_damper`, `test_confession`) and REFUSES TO RUN if one disappears (`:436-444`); `evals/run_evals.py:124-145` runs `test_console_notices`, `test_understand`, `test_policy_floors`, `test_fictional_register`, `test_pii` by name as gate-check rows (a missing command is a FAILURE, `:268-279`); `evals/check_landing.py:139` holds `test_fictional_register.py` as the register guard; `tools/session.py:1431-1438` measures `test_crucible_boot.py`'s `def test_` count and `test_corpus.py`'s `CASES_ON_DISK`. Deleting TESTS inside these modules needs no sealed edit; deleting the MODULES does — the founder's act.
8. **Fixture-red is not signal.** A σ in code that a class's `setUpClass` runs reddens every test of the class at once; record it as *fixture-red* for that class, not as (S1) for each test — only a σ that reddens a test while its class fixture still stands says something about that test.

## 7. Redundancy at first sight (no dispositions)

### 7a. Modules whose code appears to be exercised end to end already

*Measure:* for each module holding no E\* test, the share of its traced product functions (§2, calls only) that at least one E\* test (§3b) also runs. The 171 E\* tests run **390** distinct product functions of the 945 the suite runs. Across the 82 modules holding no E\* test the median share is **43 %**. Modules at ≥ 60 %:

| module (holds no E\* test) | its traced product functions also run by some E\* test | share |
|---|---:|---:|
| `test_tenancy_guard` | 2 / 2 | 100% |
| `test_freeze` | 3 / 3 | 100% |
| `test_triage` | 20 / 21 | 95% |
| `test_intake` | 13 / 15 | 87% |
| `test_route_properties` | 11 / 13 | 85% |
| `test_damper` | 23 / 28 | 82% |
| `test_console_posture` | 4 / 5 | 80% |
| `test_oidc_expiry` | 7 / 9 | 78% |
| `test_drain_worker` | 22 / 29 | 76% |
| `test_cascade` | 3 / 4 | 75% |
| `test_walk_join` | 180 / 243 | 74% |
| `test_route` | 26 / 38 | 68% |
| `test_proof_export` | 81 / 126 | 64% |
| `test_cascade_wire` | 87 / 136 | 64% |
| `test_confession` | 122 / 193 | 63% |
| `test_proof_verify` | 75 / 120 | 62% |
| `test_consent_carveout` | 75 / 124 | 60% |
| `test_send_worker` | 78 / 129 | 60% |

For reference, the E\*-holding modules' own shares ranged from 62 % (`test_full_loop_rehearsal`), 58 % (`test_living_loop`), 56 % (`test_third_party_verifier`) down to 21 % (`test_session`).

Read with care: a function *run* by an E\* test is not an assertion *made* about it — `test_tenancy_guard` scores 100 % because its two traced functions are the tenancy helpers every DB test calls, while its subject is the RLS behaviour of the schema (SQL, untraced). The candidates this points the fan-out at first are `test_triage`, `test_intake`, `test_damper`, `test_drain_worker` (the intake path the journeys walk), `test_walk_join` (74 % — a library-level walk overlapping the journeys': report → routed → approved → an export verified by `proof/verify.py`, entered by library calls instead of the API) and the `test_proof_*` modules against `test_full_loop_rehearsal`/`test_console_ledger`'s verified exports. Also noticed: **`test_walk_join` and `test_full_loop_rehearsal` walk overlapping stories** (a report → routed → approved → an export verified by `proof/verify.py`), one by library calls, one through the API; and `test_proof_export`'s single test (library export → file → verify → one tampered byte refused) and `test_console_ledger::…test_the_export_ROUTE_round_trips_through_verify_export` (route → verify, compared with a direct `export_card`) verify the same export path — the file-tamper leg is in the former and in `test_full_loop_rehearsal`, not in the latter.

### 7b. Modules that test code that no longer exists

**None found.** All 122 modules import and all 2,464 tests pass on this tree (§1), so no test calls a symbol that is gone. What looks like "no product code" in the trace is explained, module by module: **631 tests in 70 modules** ran no product function in their own body; **484 tests in 40 modules** ran none in their body **and** their class fixture. Every one of those 40 modules builds the schema (the SQL is the product), runs product code in a subprocess, or reads repo files as text; the one exception is `test_door_files::DoorFileMirror.test_both_door_files_exist` (asserts the two door files exist). Per test, the 484 split: **122** assert on the database's own behaviour, **64** drive product code in a child process (traced per module only), **217** read product/canon bytes as text, **81** show none of the three by a keyword read of their own body (the reads may sit in helpers or fixtures; not examined) — the first of them on my screen were in `test_cascade_cancel`, `test_access_matrix`, `test_door_files`, `test_console_panel_sentences`, `test_suite_integrity`, `test_statespec` and `test_readability_floor`; the full list of the 81 is **n.r.** (This four-way split was computed on 2026-09-24 after the first report's 7b was drafted; the counts are carried from that output.)

**Re-emission:** the per-module counts of the 484 and the PostgreSQL/subprocess columns are carried; the "tests in module" denominators are carried where I had them, and the "reads text" column only for the six rows I saw plus `test_door_files`.

| module | tests whose body AND class fixture ran no product function / tests in module | builds PostgreSQL (the SQL is the product) | runs product in a subprocess (static tools) | reads repo files as text |
|---|---|---|---|---|
| `test_check_landing` | 83/85 | no | git, python | yes |
| `test_landing_control` | 46/46 | no | git, bash, python3 | yes |
| `test_crucible_boot` | 38/38 | no | git, bash | yes |
| `test_graph_release` | 24/24 | yes | no | no |
| `test_door_verdict` | 22/58 | no | python, git | yes |
| `test_console_design` | 20/20 | no | no | yes |
| `test_migration_release` | 18/n.r. | yes | psql proxy (command, args, bash) | n.r. |
| `test_adapter_sources` | 17/17 | no | no | n.r. |
| `test_console_lexicon` | 17/n.r. | no | no | n.r. |
| `test_console_panel_sentences` | 16/n.r. | no | no | n.r. |
| `test_corpus` | 16/53 | yes | no | n.r. |
| `test_notice_templates` | 16/47 | yes | no | n.r. |
| `test_gate_shards` | 13/n.r. | no | python | n.r. |
| `test_memberships` | 13/n.r. | yes | no | n.r. |
| `test_session_tool` | 12/185 | no | git | n.r. |
| `test_appeal_permanence` | 9/9 | yes | no | n.r. |
| `test_migrations` | 9/n.r. | no | no | n.r. |
| `test_channel_suppressions` | 8/13 | yes | no | n.r. |
| `test_tenancy_guard` | 8/n.r. | yes | no | n.r. |
| `test_prompts` | 7/n.r. | yes | no | n.r. |
| `test_section22_seal` | 7/12 | no | python | n.r. |
| `test_tranche_stop_law` | 7/n.r. | no | no | n.r. |
| `test_access_matrix` | 6/6 | yes | no | n.r. |
| `test_tenant_coherence` | 6/n.r. | yes | no | n.r. |
| `test_member_surface_floor` | 5/n.r. | no | no | n.r. |
| `test_reason_visible` | 5/22 | yes | no | n.r. |
| `test_schema_immutability` | 5/n.r. | yes | no | n.r. |
| `test_suite_integrity` | 5/n.r. | no | no | n.r. |
| `test_assignment_words` | 4/5 | yes | no | n.r. |
| `test_freeze` | 4/n.r. | yes | no | n.r. |
| `test_readability_floor` | 4/4 | no | no | n.r. |
| `test_model_routing` | 3/n.r. | yes | no | n.r. |
| `test_openai_adapter` | 2/n.r. | no | no | n.r. |
| `test_pipeline` | 2/83 | yes | python | n.r. |
| `test_statespec` | 2/33 | no | no | n.r. |
| `test_cascade_cancel` | 1/22 | yes | no | n.r. |
| `test_door_files` | 1/9 | no | no | no |
| `test_notify_compose` | 1/24 | yes | no | n.r. |
| `test_send_classes` | 1/1 | yes | no | n.r. |
| `test_understand` | 1/n.r. | yes | no | n.r. |

Tests that assert code is **gone** (absence guards — they witness a removal, not dead code; a σ that re-introduces the removed shape is their sabotage): `test_corpus::TheLiveSeamRefusesHonestly.test_the_STALE_REFUSAL_IS_GONE_FROM_THE_WHOLE_TREE`, `test_prompts::TheA46SentencesAreTheFoundersOwnBytes.test_the_RETIRED_ORDER_is_GONE_from_the_shipped_U6_turn`, `test_reason_visible::NoGateMayGoBackToStrip.test_no_module_gates_emptiness_on_strip`, `test_section22_seal::Section22Seal.test_T4_the_CANON_FILE_override_is_gone`, `test_send_worker::SendWorker.test_the_LITERAL_is_GONE_from_the_send_module`, `test_session_tool::TestNoCountIsAsserted.test_the_claim_machinery_is_gone`, `test_notice_templates::SelectionAndFill.test_a_CRITICAL_and_a_ROUTINE_notice_no_longer_read_alike`, `…test_a_CONFESSION_and_the_notice_it_corrects_no_longer_read_alike`, `test_session_tool::TestTheStaleDeclaration.test_the_verifiers_exact_false_claim_no_longer_reads_agree`.

### 7c. Two kinds of test the §3 table would mis-dispose — a rule is needed before the fan-out

1. **Gap pins** — tests that assert a *known defect* is still there, so that fixing it turns them red: `test_console_holds::Holds.test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM` (the store enforces neither the I1 discharge law nor I5, `test_console_holds.py:54-66`, `:798`), `test_console::ConsoleReadPathTest.test_the_EXISTENCE_SCOPING_debt_has_a_tripwire`, `…test_the_CLEARED_VIEWER_branch_is_OWED_and_this_is_its_tripwire`, `…test_a_MERGE_that_REPOINTS_a_report_LAUNDERS_the_shred_TRIPWIRE`, `test_route_properties::RoutePropertyTest.test_the_depth_is_BELOW_the_ratified_floor_TRIPWIRE`, `test_walking_skeleton::WalkingSkeletonBackSeam.test_STEP_2_NOT_RUN_IS_A_DISCLOSED_NARROWING_NOT_A_SILENT_FLOOR`, `test_criteria_seal::SealAssessment.test_THE_RATIFIED_DOUBT_CEILING_IS_DECLARED_ABSENT_NOT_SUBSTITUTED`, `test_landing_control::TheAugustFourteenthShape.test_the_old_chains_hand_filter_STILL_LANDS_the_false_green`. Their purpose is to go red when the defect is FIXED, which no sabotage models; whatever §3's table says about them, it says nothing about the disclosure they carry — deleting one erases a recorded debt.
2. **Can-it-fail controls** — tests that prove a guard's fixture reaches its condition, e.g. `test_access_matrix::…test_the_matrix_is_NOT_VACUOUS`, `test_console_route_guard::…test_the_WALK_IS_NOT_VACUOUS`, `test_fictional_register::…test_the_TELEPHONE_pattern_is_not_vacuous`, `…test_the_EMAIL_scan_is_NOT_VACUOUS_AND_THE_PIN_DID_NOT_SWALLOW_IT`, `test_tenant_coherence::…test_the_governed_set_is_NOT_VACUOUS`, `…test_the_TENANCY_LAW_is_NOT_VACUOUS`, `test_corpus::TheStructuralMode.test_a_PHANTOM_entity_is_CAUGHT_and_the_guard_is_not_vacuous`, `test_lifecycle::Lifecycle.test_NEITHER_path_completes_protect_VACUOUSLY`. Their natural sabotage empties the guard's fixture, not the product, so §3 may find no product σ that reddens them and read them "DELETE"; they belong to the guard they certify.

(Names found by `grep -i -E "TRIPWIRE|VACU|ADVISORY|OWED|NOT_YET|DISCLOSED|NARROWING"` over the test index, then read; the list is not claimed complete.)

### 7d. Duplicated fixtures and helpers (for step 4's batches)

Method: AST of every test module; module-level functions/classes and underscore-methods of test classes compared by name and by `ast.dump` of their body with docstrings stripped. 78 helper names recur in more than one module; 17 bodies are byte-equivalent (≥ 4 lines) across modules.

**(i) Byte-equivalent helpers** — same AST (docstrings stripped) in more than one module, ≥ 4 lines (all 17):

| copies | lines each | helper, module:line |
|---:|---:|---|
| 9 | 4 | `test_console_quarantine:Quarantine._q` @161, `test_damper:DamperTest._q` @75, `test_human_act_actor:HumanActActor._q` @428, `test_intake:IntakeSliceTest._q` @52, `test_pipeline:PipelineTest._q` @107, `test_replay:GoldenSetTest._q` @293, `test_taxonomy:TaxonomyTest._q` @96, `test_triage:TriageFloorTest._q` @54, `test_understand:RunEnvelopeTest._q` @398 |
| 8 | 9 | `test_channel_suppressions:Adapter` @42, `test_consent_carveout:Adapter` @38, `test_epoch_hold:Adapter` @70, `test_lifecycle:Adapter` @73, `test_q34_q35:Adapter` @37, `test_revoked_during_hold:Adapter` @82, `test_send_deferral:Adapter` @48, `test_stop_during_hold:Adapter` @61 |
| 2 | 18 | `test_full_loop_rehearsal:FakeWire` @227, `test_living_loop:FakeWire` @137 |
| 2 | 11 | `test_policy_floors:_Rollback` @172, `test_restore_reach:_Rollback` @78 |
| 2 | 9 | `test_cascade_wire:SmsAdapter` @51, `test_confession:SmsAdapter` @86 |
| 2 | 8 | `oidc_expiry_rsa:_rs256_sign` @32, `test_session_oidc:_rs256_sign` @85 |
| 4 | 4 | `test_console_approve:ApproveRoute._sign_in` @130, `test_console_freeze:FreezeRoute._sign_in` @109, `test_console_instruction:InstructionRoute._sign_in` @159, `test_console_reject:RejectRoute._sign_in` @167 |
| 3 | 5 | `test_check_landing:_asm` @85, `test_console_instruction:_asm` @73, `test_pii:_asm` @30 |
| 3 | 5 | `test_console_dispatch:Dispatch._sign_in` @175, `test_console_holds:Holds._sign_in` @313, `test_verification:Attestation._sign_in` @200 |
| 2 | 6 | `test_channel_suppressions:SuppressionMint._state` @149, `test_consent_carveout:ConsentCarveout._state` @139 |
| 2 | 6 | `test_revoked_during_hold:RevokedDuringHold._bring_forward` @222, `test_stop_during_hold:StopDuringHold._bring_forward` @162 |
| 2 | 6 | `test_revoked_during_hold:RevokedDuringHold._withheld_seals` @236, `test_stop_during_hold:StopDuringHold._withheld_seals` @175 |
| 2 | 5 | `test_corpus:TheStructuralMode._card` @1879, `test_provider:ProviderTokenFlowTest._card` @388 |
| 2 | 5 | `test_full_loop_rehearsal:FullLoopRehearsal._sign_in` @485, `test_living_loop:LivingLoop._sign_in` @665 |
| 2 | 5 | `test_pii:PiiPipelineTest._scalar` @133, `test_spend:SpendTest._scalar` @86 |
| 2 | 5 | `test_stale_clock:StaleClock._sign_in` @144, `test_triage_exits:TriageExits._sign_in` @115 |
| 2 | 4 | `test_console_text_boundary:TextBoundaryRoutes._q` @86, `test_verification:Attestation._q` @159 |

**(ii) Same helper NAME, divergent bodies, in ≥ 3 modules** (the batches' likelier consolidation work — each divergence must be read before any merge; module lists marked "…" were cut on my screen):

| helper | modules | distinct bodies | modules (without the `test_` prefix) |
|---|---:|---:|---|
| `_sign_in` | 18 | 11 | console_approve console_dispatch console_escalations console_freeze console_holds console_instruction console_ledger console_quarantine console_reject console_text_boundary full_loop_rehearsal health_ … |
| `_card` | 17 | 16 | assignment console_dispatch console_holds console_notices console_text_boundary corpus criteria_seal human_act_actor overlay_release paging pipeline provider route spend stale_clock triage_exits verif … |
| `_q` | 16 | 6 | assignment_words console_quarantine console_text_boundary damper drain_worker freeze human_act_actor intake pipeline prompts provider replay taxonomy triage understand verification |
| `_run` | 11 | 12 | db_util corpus door_verdict gate_shards pii pipeline replay route_properties taxonomy third_party_verifier walk_front |
| `_staged` | 10 | 10 | console_dispatch console_escalations console_holds full_loop_rehearsal lifecycle living_loop paging stale_clock triage_exits verification |
| `Adapter` | 9 | 2 | channel_suppressions consent_carveout epoch_hold lifecycle notice_page q34_q35 revoked_during_hold send_deferral stop_during_hold |
| `_row` | 7 | 7 | assignment console_escalations notice_templates pipeline restore_reach stop_during_hold tranche_stop_law |
| `_sealed` | 7 | 7 | console_dispatch console_escalations console_holds human_act_actor notify_compose prompts triage_exits |
| `_state` | 6 | 5 | cascade_cancel channel_suppressions consent_carveout console_holds console_reject session_tool |
| `_rows` | 6 | 6 | cascade_wire full_loop_rehearsal lifecycle living_loop revoked_during_hold sms_inbound |
| `_drafted` | 6 | 6 | console_approve console_instruction console_notices console_reject lifecycle notice_templates |
| `_refused` | 5 | 5 | console_text_boundary freeze landing_control sms_inbound verification |
| `_generate_local_tsa` | 5 | 5 | full_loop_rehearsal proof_export proof_merkle proof_verify walk_join |
| `_walk` | 5 | 5 | proof_chain proof_export proof_merkle proof_verify statespec |
| `_notice` | 4 | 4 | cascade_wire channel_suppressions console_escalations restore_reach |
| `_asm` | 4 | 2 | check_landing console_instruction openai_adapter pii |
| `_read` | 4 | 4 | console_dispatch console_escalations console_quarantine door_verdict |
| `_resolve` | 4 | 5 | console_escalations criteria_people reason_visible route |
| `_approved` | 4 | 4 | console_notices lifecycle notify_compose revoked_during_hold |
| `_confident` | 4 | 4 | full_loop_rehearsal living_loop walk_front walk_join |
| `_arm` | 3 | 3 | __init__ full_loop_rehearsal session_oidc |
| `EmailAdapter` | 3 | 3 | cascade_wire confession notice_page |
| `_chunk` | 3 | 1 | client living_loop provider |
| `_seals` | 3 | 3 | console_approve console_reject workorder |
| `_ratify` | 3 | 3 | console_text_boundary notice_templates triage_exits |
| `_submit` | 3 | 3 | damper drain_worker triage |
| `_load` | 3 | 4 | door_verdict section22_seal tranche_stop_law |
| `_health` | 3 | 3 | health_seam provider_health walk_front |
| `_approved_notice` | 3 | 3 | notify_dispatch policy_floors reassess |
| `_claim` | 3 | 3 | pipeline taxonomy understand |
| `_prompts` | 3 | 3 | replay spend walk_front |
| `_dispatching_notice` | 3 | 3 | revoked_during_hold send_deferral stop_during_hold |

**Shared infrastructure already factored** (not duplicates): `packages/spine/tests/db_util.py` (the container), `corpus_harness.py`, `sqltext.py`, `oidc_expiry_rsa.py` — though `oidc_expiry_rsa.py`'s `_rs256_sign`, `_b64u`, `_int_b64u` are byte-equivalent copies of `test_session_oidc`'s own (`oidc_expiry_rsa:_rs256_sign` @32, `test_session_oidc:_rs256_sign` @85). The five OpenSSL local-TSA ceremonies (`_generate_local_tsa` in `test_full_loop_rehearsal`, `test_proof_export`, `test_proof_merkle`, `test_proof_verify`, `test_walk_join`, 21–26 lines each, five distinct bodies) are the largest same-name family.

**Runtime redundancy, not test redundancy:** 12 modules rebuild their container more than once per run (19 extra builds ≈ 19 × 15 s ≈ 4.8 min of the serial local suite; list in §1). Folding their classes onto one `setUpClass` container is a runtime lever the batches may take without deleting any test.

## Could not measure

- **Item 1.** Nothing was missing from the first report's table; two qualifications: the wall-clocks are one local run each under Python 3.14.3 (CI: 3.12) on a machine shared with other workers' containers, so they size groups and are not CI numbers; and the "network: no" column rests on the package-wide socket fence plus a static scan of subprocess tools, not on a packet capture. **In this re-emission** 48 of the 122 per-module loader counts, 56 of the wall-clocks, 108 of the per-module `start_db()` counts, the HEAVY slot of four modules and the one module that builds its container through an imported fixture are **n.r.** (lost with the scratchpad); the totals stand.
- **Item 2.** SQL is not traced: every DB-building module covers `db/migrations/*` wholesale and the map cannot say which CHECK/trigger/policy a module exercises. Code run in a subprocess (the published verifier, `tools/*.py`, `evals/*.py` as scripts, `bash` copies) is captured only per module, not per test, and only for Python children that inherit `PYTHONPATH`. `web/src` coverage is a static import closure (no instrumented coverage: `@vitest/coverage-v8` is not installed and the network wall forbids installing it). **In this re-emission** the file-level roll-up of 2a is **n.r.**; the per-module function counts and area scores stand.
- **Item 3.** E\* is classified mechanically from per-test traces; calls made in `setUpClass` are attributed to the class fixture, not to a test, so a test whose only public-entry call happens in its fixture is under-counted. The published verifier is never run on a console-served export by any test — that E\* gap is a fact, not a measurement failure. **In this re-emission** 81 of the 171 E\* names (and the tails of 3 more), 43 of the 49 read-only names and all 82 no-artifact names are **n.r.**; every count stands.
- **Item 4.** The per-test carve-out is a stated keyword/module rule, first sight: over- and under-inclusion are both possible and are the fan-out's to confirm. Floor witnesses are from explicit floor references and module subjects; no floor is met at its ratified number by any test, and AC-9 and AC-13 have no witness at all. **In this re-emission** the per-test N-rule list is **n.r.** (the rule and every count stand).
- **Item 5.** **Runtime by the doctrine's definition is not established**: a passing `spine-statespec` row's wall-clock is not in the CI record (buffered stdout; the row prints only `✓ pass`). Only proxies (step and job durations) and four red rows' printed walls are given. **The flake rate is 0/10 by the letter only because nothing in the window was re-run**; whether the four red shards were flakes is not established.
- **Item 6.** Sabotage counts are estimated at one σ per owned covered function (a floor — the method asks for one per assertion class) and wall-clock per group from local module runtimes; no sabotage was run to calibrate either.
- **Item 7.** First sight only: function-level overlap with E\* is not assertion-level redundancy, and an empty traced C(T) does not by itself mean a test asserts nothing (static guards read product bytes as text). No disposition is made or implied.

## Appendix — the two tracer files, verbatim (so a stranger can re-run §2 and §6b step 1)

`per_test.py` (run from the worktree root: `SPINE_TEST_WORKER=W PYTHONDONTWRITEBYTECODE=1 python3 per_test.py <module> <out.json>`):

```python
# INV-4507 per-test function tracer: runs ONE test module in-process under unittest, recording for each test
# the repo functions (outside packages/spine/tests) whose code started while that test ran (sys.monitoring PY_START,
# re-armed at every test boundary). Code that runs between tests (setUpClass/setUpModule) is attributed to
# "fixture:<class>". usage: python3 per_test.py <module> <out.json>
import json, os, sys, time, unittest
ROOT = os.getcwd()
sys.path.insert(0, ROOT)
TESTS = os.path.join(ROOT, "packages", "spine", "tests") + os.sep
mon = sys.monitoring
TOOL = 3
cur = set()
def _start(code, off):
    f = code.co_filename
    if f.startswith(ROOT) and not f.startswith(TESTS):
        cur.add(f"{f[len(ROOT)+1:]}::{code.co_qualname}")
    return mon.DISABLE
mon.use_tool_id(TOOL, "inv4507-pertest")
mon.register_callback(TOOL, mon.events.PY_START, _start)
mon.set_events(TOOL, mon.events.PY_START)
per, fixtures, status, dur = {}, {}, {}, {}
class R(unittest.TextTestResult):
    def startTest(self, test):
        if cur:
            k = "fixture:" + ".".join(test.id().split(".")[:-1])
            fixtures.setdefault(k, set()).update(cur)
        cur.clear(); mon.restart_events()
        self._t0 = time.monotonic()
        status[test.id()] = "ok"
        super().startTest(test)
    def stopTest(self, test):
        per[test.id()] = sorted(cur); dur[test.id()] = round(time.monotonic() - self._t0, 3)
        cur.clear(); mon.restart_events()
        super().stopTest(test)
    def addFailure(self, t, e): status[t.id()] = "FAIL"; super().addFailure(t, e)
    def addError(self, t, e): status[getattr(t, "id", lambda: str(t))()] = "ERROR"; super().addError(t, e)
    def addSkip(self, t, r): status[t.id()] = "skip"; super().addSkip(t, r)
    def addExpectedFailure(self, t, e): status[t.id()] = "xfail"; super().addExpectedFailure(t, e)
    def addUnexpectedSuccess(self, t): status[t.id()] = "xpass"; super().addUnexpectedSuccess(t)
suite = unittest.defaultTestLoader.loadTestsFromName("packages.spine.tests." + sys.argv[1])
res = unittest.TextTestRunner(resultclass=R, verbosity=1, stream=sys.stderr).run(suite)
if cur:
    fixtures.setdefault("fixture:<teardown>", set()).update(cur)
json.dump({"tests": per, "status": status, "dur": dur,
           "fixtures": {k: sorted(v) for k, v in fixtures.items()},
           "ran": res.testsRun, "ok": res.wasSuccessful()}, open(sys.argv[2], "w"), indent=0)
sys.exit(0 if res.wasSuccessful() else 1)
```

`trace_site/usercustomize.py` (put its directory on `PYTHONPATH`, set `INV_TRACE_DIR=<dir>` and `INV_TRACE_ROOT=<worktree root>`; each Python child writes `<pid>.tsv`; `usercustomize`, not `sitecustomize`, so Homebrew's own `sitecustomize` still runs):

```python
# INV-4507 function-level tracer (stdlib sys.monitoring, PY_START once per code object).
# Active only when INV_TRACE_DIR is set; writes <pid>.tsv of (file, firstlineno, qualname) under INV_TRACE_ROOT.
import os, sys
_out = os.environ.get("INV_TRACE_DIR")
_root = os.environ.get("INV_TRACE_ROOT")
if _out and _root and hasattr(sys, "monitoring"):
    import atexit
    _mon = sys.monitoring
    _TOOL = 4  # free tool id (0 debugger,1 coverage,2 profiler,5 optimizer)
    _seen = set()
    def _start(code, offset):
        f = code.co_filename
        if f.startswith(_root):
            _seen.add((f[len(_root) + 1:], code.co_firstlineno, code.co_qualname))
        return _mon.DISABLE
    try:
        _mon.use_tool_id(_TOOL, "inv4507")
        _mon.register_callback(_TOOL, _mon.events.PY_START, _start)
        _mon.set_events(_TOOL, _mon.events.PY_START)
    except Exception:
        pass
    def _dump():
        os.makedirs(_out, exist_ok=True)
        with open(os.path.join(_out, f"{os.getpid()}.tsv"), "w") as fh:
            for f, l, q in sorted(_seen):
                fh.write(f"{f}\t{l}\t{q}\n")
    atexit.register(_dump)
```

The serial runner was §1's command in a loop: for each module of `discover()`, `docker rm -f -v spine-intake-test-pg-4507`, time the one subprocess, parse `Ran N tests in` and the `OK`/`FAILED` line, `docker rm -f -v` again (in the trace pass, `per_test.py <module> <out.json>` in place of `python3 -m unittest`, with the `usercustomize` shim on `PYTHONPATH`). Container builds were counted from a `docker events --filter type=container --filter event=create --format '{{.Time}} {{.Actor.Attributes.name}}'` stream running for the whole pass, each event assigned to the module whose `[t0, t1]` window contains it (the later-started one on a shared second), because the daemon's event buffer drops a finished module's `create` quickly (measured: a `--since/--until` query for a finished 16-second module returned nothing).

---

Cost: this worker only — the 2026-09-24 inventory about 0.52 M tokens (≈ 520 k by the context counter when the first report was written), and this re-emission about 0.06 M more (by the same counter); no agents spawned; local compute on 2026-09-24 ≈ 2 × 35 min of serial test runs (one timing pass, one trace pass) plus ≈ 2 min of vitest; nothing re-run for the re-emission.
