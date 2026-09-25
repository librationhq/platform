*Landed copy: 5 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# DISPOSITIONS — G1 (intake + understanding), ruling 99's fan-out, wave 2 (INV-4540)

> **FINAL — version 6, written 2026-09-25T12:40Z (18:10 IST) after all 427 σ ran.** Versions 0–5 were written by literal Bash heredocs (the Write tool was disabled in this session until the second resume); this one is written with the Write tool and extended with Edit calls whose text is literal in the transcript. **Two interruptions, disclosed:** the harness's usage limit (HTTP 429) stopped my session at ≈04:40Z (resumed 06:23Z) and again at ≈09:55Z (resumed 10:36Z). The background σ runner kept running through the first; it was killed by the second in the middle of σ G1-281 with that σ's edit still applied (`git status` showed ` M packages/spine/understand/runs.py`). I reverted it by hand (`git checkout -- packages/spine/understand/runs.py`, then `git status --porcelain` empty), removed my container, set the partial run aside as `runs/G1-281-record_step-c-cause.killed-partial`, and re-ran G1-281 whole; its ledger row is the re-run. The stop-watcher I had armed to skip the 22 tier-3 σ died with the session, so the tier-3 σ ran too — all 427 σ are in the ledger. Evidence: `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/4540/` (`trace/`, `line_index.json`, `sig/s1…s6*.py`, `sigma/<σ>.diff`, `runs/<σ>/<module>.{json,log}`, `ledger/<σ>.json`, `baseline_before/`, `baseline_after/`, `estar_named.json`, `carve_final.py`). **The scratchpad is volatile (lost once to a reboot on this date); nothing here is committed anywhere.**

*Investigator 4540 (report-only; Claude Opus 5.5). I made nothing that lands and changed no committed file: every σ was applied in my own detached worktree and reverted before the next (`git status --porcelain` asserted empty by the engine after each, and empty at the end, 12:35:57Z). I spawned no agents. No σ touched a sealed path (`tools/session.py:108-121`'s `SEALED`; `packages/spine/understand/prompts.py` is in it and got no σ). No test reached a real model provider (§2b-2). Container `spine-intake-test-pg-4540` absent at the end (`docker ps -a` → 0 matches). The worktree `inv-4540` is left in place, clean and detached, so the orchestrator can re-derive any row; remove it with `git -C "~/Work/Libration AI Platform" worktree remove ~/Work/.libration-platform-worktrees/inv-4540`.*

## 0. The tree and the group

- **Tree:** `origin/main` = **`d68cc7ad0fe37dcbac4ced9c6538e7af70cb1bc8`** ("evidence, exchange: M-2's door (4533 SAFE), …", committed 2026-09-25 04:17:30 +0530), read by `git -C "~/Work/Libration AI Platform" fetch -q origin` (exit 0) then `git rev-parse origin/main` at 2026-09-25T02:48:37Z. Worktree `~/Work/.libration-platform-worktrees/inv-4540`, `git worktree add --detach … d68cc7ad…`. `SPINE_TEST_WORKER=4540`.
- **What moved since the inventory's `cc207fd5`:** 46 commits (`git log --oneline cc207fd5..HEAD | wc -l`). In G1's owned paths only `triage/ratify.py` (+7) and `triage/release.py` (+5/−1) changed (`git diff --shortstat cc207fd5..HEAD -- packages/spine/intake packages/spine/understand packages/spine/triage packages/spine/pii.py` → 2 files, +12/−1), both docstring-only: each file's AST with docstrings blanked is identical at both shas (checked in-process). **None of G1's 21 test modules changed** (`git diff --shortstat` empty for each).
- **The group (inventory §6a):** owns `packages/spine/intake`, `packages/spine/understand`, `packages/spine/triage`, `packages/spine/pii.py`. **21 modules, 489 tests** (unittest's `Ran N` per module in the clean trace; equals the inventory's 489): intake 18, damper 60, drain_worker 14, triage 19, pipeline 83, understand 42, taxonomy 8, client 28, provider 12, provider_health 5, openai_adapter 27, model_routing 17, replay 11, spend 11, prompts 42, runs_domain_separation 3, corpus 53, pii 14, intake_interstitial 4, sms_inbound 13, walk_front 5.
- **Owned code objects run by some test:** 197 (the reverse map's `_func` keys at this tree — named functions, classes, genexprs, lambdas); 12 of them in the sealed `understand/prompts.py` (the inventory counted 11) — no σ there. Named `def`s in the 18 non-sealed owned files: 125 (AST).
- **E\* (172 tests):** the inventory's generated list is lost (its §3b prints 90 of 171 names). I re-derived it by the inventory's own §3 rule over my per-test trace, restricted to test ids present at `cc207fd5`: ENTRY = a non-GET product route handler ran (49 routes, enumerated by walking `app.routes` plus the console and session routers), or a feature GET (`console_card_export`, `notice_page`), or the body posts through the `TestClient`, or `worker.beat` ran, or the stranger's CLI (sign-in counts as the feature only in `test_session`/`test_session_oidc`; the AST check `test_z_the_tool_imports_NO_libration_code` excluded); ARTIFACT = `verify_export` ran or the CLI verdict is asserted, a GET handler ran, or the body asserts a 4xx. **Result: 171 tests, and every one of the 25 modules' counts equals the inventory's §3b table**; every E\* name §3b prints is in the set. Plus doctrine §8.7's one (`test_living_loop::…test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT`) = **172** (`estar_named.json`). G1 holds one: `test_intake_interstitial::Interstitial.test_an_open_breaker_ELEVATES_the_safety_line`.
- **Walls kept:** no walled path opened; every search ran over the worktree's `packages/`, `evals/`, `tools/`, or carried `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. Fictional data only; no key or person-data printed.

## 1. The baseline and the method

**Method as run** (inventory §6b, one recipe; every deviation named):
1. **C(T) from the trace, at LINE level for G1's files.** The appendix's `per_test.py` was re-created byte-identical (sha256 `d46c488b568620d0c2075fb6f6697e19ff35be0a1d00704bfba40b70b0cd96e1`, the digest G3a reported) and extended into `per_test_lines.py`: the same `sys.monitoring` `PY_START` tracing, per-test re-arm and `fixture:<class>` attribution, plus LINE events armed on G1-owned code objects only, subTest failures recorded as the test's FAIL, and each failure's first line kept. The appendix's `usercustomize.py` shim (sha256 `b89db2c9…a59a8`) rode `PYTHONPATH` for child processes (the tracer's own process excluded). One module per process, container removed before and after each: `SPINE_TEST_WORKER=4540 PYTHONDONTWRITEBYTECODE=1 python3 per_test_lines.py <module> <out.json>` from the worktree root.
2. **Clean trace of the suite, 2026-09-25T02:53:54Z → 03:36:00Z: 123 modules, 2,443 tests, 123 of 123 OK, summed wall 2,493.7 s.** Not run: `test_landing_control` and `test_crucible_boot` (they execute copies of `scripts/land.sh` and `crucible/boot.sh`; the inventory traced 0 product functions in either; kept off the never-line on the conservative reading). Reverse coverage map: `build_index.py` → `line_index.json` (2,160 G1-owned lines hit, 197 owned code objects).
3. **427 σ, one hunk each, over owned functions only** — `s1_intake.py` (intake/pii/triage) 144, `s2_understand.py` 154, `s3_pipeline.py` 104, `s4_constants.py` 3 and `s5_gaps.py` 11 (added after the clean trace showed tests that read constants or signatures no σ reached), `s6_targeted.py` 11 (G1-417…427, added at 07:30Z and 10:40Z for the 12 tests no pending σ could reach — one σ per assertion class those tests make). Each σ is an exact old→new text edit asserted to occur once in the pristine file (`git show HEAD:<file>`), to compile, and to make exactly one `@@` hunk (`sab.py validate` → 427 valid). By class (inventory §6b): **c** wrong constant/predicate 274 · **b** delete a refusal 80 · **d** skip a write 49 · **a** invert a guard 9 · **f** drop a lock/CAS 9 · **e** swallow an error 6. By file: `understand/pipeline.py` 106, `intake/damper.py` 75, `understand/client.py` 43, `understand/runs.py` 34, `understand/provider.py` 21, `understand/contracts.py` 20, `intake/intake.py` 16, `triage/ratify.py` 16, `pii.py` 15, `understand/health_store.py` 15, `understand/router.py` 14, `understand/spend.py` 11, `intake/worker.py` 10, `understand/replay.py` 9, `intake/tripwire.py` 7, `triage/release.py` 6, `triage/order.py` 5, `understand/taxonomy.py` 4.
4. **Which modules a σ runs (a narrowing of §6b step 3, stated):** a σ that edits statement S can change a test only if the clean run executed S. The trigger is the enclosing statement's lines (for a guard weakened to `if False and (…)`, the raise/body line — a weakened guard changes nothing where the clean run never entered it); module constants and class bodies resolve through their use sites plus a static grep of the test files that read them; a function a child process ran (per-module subprocess trace) adds that module. The run set **R** is those modules. **Phase A1:** the G1 modules in R — whole, or only the test classes whose tests or fixtures hit the trigger (no G1 module has `setUpModule`) — except the two fully carved modules; **A2:** `test_corpus`/`test_pii`, only when A1 reddened nothing (their tests are KEEP whatever happens; their red decides "unwitnessed"). **B (the E\* check):** runs iff A1 reddened a G1 test outside the carve-out that has no E\*-checked sole-witness σ yet (otherwise recorded `b_skipped`); B1 = `test_living_loop`/`test_full_loop_rehearsal`, B2 (only if B1 reddened no named E\*) = the other E\* modules in R — in both, only modules where a named E\* test or its class fixture executed the trigger. **C (only if nothing reddened yet):** the three journey modules in R, then other covering modules cheapest-first up to 120 s, stopping at the first red. **E\* modules outside R are green by construction** (the line-level argument) and are recorded as "not reached", never as run. The first 11 σ ran under a wider rule (v1: B over every E\* module in R, `test_walk_join` in B1); each ledger row names its rule.
5. **Runner:** apply σ → `git diff` saved (`sigma/<σ>.diff`) → modules one per process (`run_tests.py`, plain unittest, per-test status) → `git checkout -- <file>` → `git status --porcelain` asserted empty. **Harness deviation, disclosed:** σ runs and both untraced baselines set `INV_FAST_DB=1`, under which my runner replaces `db_util.start_db` in-process with a copy using the same image, container name, port, flags, readiness wait and 2 s settle and applying the SAME 124 migrations in the SAME order with `ON_ERROR_STOP`, through ONE `psql` with a `\connect` (a fresh session) before each file instead of one `docker exec` per file. No worktree file changes. Validated by the baselines below (46 modules, all OK, twice).
6. **Hung modules, re-run.** Three σ hung a module past its 4×-baseline cap (`TIMEOUT`, per-test status unwritten): G1-153 and G1-408 on `test_client`, G1-299 on `test_pipeline`. Each was re-run with the same σ and a per-test `SIGALRM` (`INV_TEST_TIMEOUT` = 30 s for `test_client`, 60 s for `test_pipeline`, 12:20–12:35Z), which turns a hung test into an ERROR and lets the rest run: G1-153 → 7 red, G1-408 → 9 red, G1-299 → 12 red; none reddened a named E\* test (the E\* modules in R had already run green on the same σ in phase C). One σ, G1-189 (U4's `urgency` opened to `str`), made `test_corpus` fail at import (`corpus_harness.py:2302` reads `U4Urgency.model_fields["urgency"].annotation.__args__`): all 53 of its (carved) tests are unrun = red; recorded as `import_red`.
7. **Cost measured on the first ten σ and the budget set (§6 of the brief):** 903 s of module wall for 10 σ (A1 461 s against an estimate of 453 s; B/C 442 s), ≈ 90 s/σ, projecting ≈ 10.4 h for 416 σ — over the ~10 h line. So the v2 phase rules of step 4 were adopted at 04:06Z (E\*-test-level narrowing of B; B skipped once a test's KEEP was established), measured after the restart at ≈ 56 s/σ. Machine load (other workers) rose to 14–17 on 10 CPUs from ≈07:00Z; the whole run took **8.22 h of module wall over 1,886 module runs** (phases: A1 1,404 · A2 79 · B1 115 · B2 61 · C 227) plus the three re-runs.

**Clean tree, untraced, through the σ runner, before the first σ (2026-09-25T03:37:27Z → 03:47:19Z): 46 modules, 984 tests, 46 of 46 OK, 0 red, `git status --porcelain` empty before and after; summed wall 586.0 s.** G1's 21 (walls s): intake 8.92, damper 16.55, drain_worker 14.29, triage 9.09, pipeline 51.88, understand 9.25, taxonomy 9.19, client 6.83, provider 9.3, provider_health 9.88, openai_adapter 0.2, model_routing 19.06, replay 9.52, spend 9.41, prompts 19.17, runs_domain_separation 0.16, corpus 26.49, pii 9.08, intake_interstitial 9.48, sms_inbound 9.59, walk_front 9.79 (489 tests). The journeys: living_loop 19 tests / 23.49 s, walk_join 1 / 9.07, full_loop_rehearsal 1 / 10.6. The 22 other E\* modules, all OK: api 23, cascade_cancel 22, console_approve 12, console_dispatch 23, console_escalations 20, console_freeze 15, console_holds 27, console_instruction 12, console_ledger 9, console_quarantine 25, console_reject 14, console_text_boundary 8, health_seam 31, lifecycle 35, notice_page 18, reason_visible 22, session 18, session_oidc 40, stale_clock 23, third_party_verifier 21, triage_exits 36, verification 20. **All 172 named E\* tests ok.**

**Clean tree, after the last σ (2026-09-25T12:08:09Z → 12:18:53Z): the same 46 modules, 984 tests, 46 of 46 OK, 0 red, `git status --porcelain` empty before and after; summed wall 637.1 s. All 172 named E\* tests ok.**

## 2. Dispositions

**Disposition key** (doctrine §3 with §8.2, §8.5/ruling 110 and §8.6/PR-17): **KEEP** = some σ reddens T while its class fixture stands and no named E\* test reddens on that σ (the sole-witness σ is named) · **KEEP (§5)** = carved, read test by test (§2c) · **KEEP (named E\*)** · **KEEP (rule 6)** = inventory §6b rule 6: T's asserted bytes are produced by the sealed `understand/prompts.py` / `PROMPTS_RATIFICATION.md`, so no σ may dispose it · **FOLD into E** / **DELETE (E named)** = every σ that reddens T also reddens a named E (FOLD when T asserts something about that σ no E asserts, per §8.2 — a reading of two bodies, flagged as judgment) · **DELETE — nothing caught** = no G1 σ reddens T (ruling 110; "nothing caught" named in place of E) · **UNDECIDED** = the method could not dispose T (§4). **Every non-KEEP disposition is provisional** on the ledgers of the groups whose code or SQL C(T) also runs (named per test): a G1 FOLD/DELETE says only that every **G1** σ reddening T also reddens E, or that no G1 σ reddened it.

| disposition | tests | test-function lines (`def` through last line, summed; AST at `d68cc7ad`) |
|---|---:|---:|
| KEEP — by the table (a sole-witness σ, E\* green) | 242 | 5,857 |
| KEEP (§5) — carve-out | 146 | 4,892 |
| KEEP (rule 6) — sealed coverage | 26 | 318 |
| KEEP (named E\*) | 1 | 14 |
| FOLD into E (provisional) | 15 | 547 |
| DELETE, E named (provisional) | 3 | 90 |
| DELETE — nothing caught (ruling 110; provisional) | 46 | 1,012 |
| UNDECIDED — no discriminating σ | 8 | 135 |
| UNDECIDED — gap pin | 2 | 51 |
| **total** | **489** | **12,916** |

**By module:** intake 18 = K 8 · §5 4 · FOLD 2 · DEL-E 1 · NC 3 — damper 60 = K 37 · §5 13 · FOLD 3 · NC 7 — drain_worker 14 = K 13 · NC 1 — triage 19 = K 15 · NC 4 — pipeline 83 = K 64 · §5 1 · FOLD 7 · DEL-E 1 · NC 6 · U-nd 3 · U-gap 1 — understand 42 = K 8 · §5 21 · FOLD 1 · NC 11 · U-nd 1 — taxonomy 8 = K 4 · §5 2 · NC 2 — client 28 = K 25 · §5 3 — provider 12 = K 7 · §5 3 · NC 2 — provider_health 5 = K 5 — openai_adapter 27 = K 21 · §5 6 — model_routing 17 = K 11 · §5 3 · NC 3 — replay 11 = K 10 · NC 1 — spend 11 = K 7 · §5 2 · NC 2 — prompts 42 = K 2 · §5 12 · r6 26 · NC 1 · U-gap 1 — runs_domain_separation 3 = K 3 — corpus 53 = §5 53 — pii 14 = §5 14 — intake_interstitial 4 = E\* 1 · NC 3 — sms_inbound 13 = K 1 · §5 8 · U-nd 4 — walk_front 5 = K 1 · §5 1 · FOLD 2 · DEL-E 1.

### 2a. The σ ledger, counted

*Definitions:* **unreached** = no clean-trace test (or fixture, or traced child) executes the edited statement, so R is empty and nothing can redden; **reddened** = at least one test FAIL/ERROR (subTests included) with its class fixture standing, in any module the σ ran (G1-189's import failure counted); **E\* red** = at least one of the 172 named E\* tests red; **fixture-red** = a class's `setUpClass`/module load failed (never counted as signal; G1-189's import failure is the only such event and it hit only carved tests).

**427 σ written; 15 unreached; 412 ran; 349 reddened ≥ 1 test (313 a G1 test); 63 reddened none; 22 reddened a named E\* test; 0 fixture-red besides G1-189's import. 1,886 module runs, 8.22 h of module wall.** (`gen.py counts`.) The full per-σ ledger is the Appendix.

**Per owned file** (σ written · unreached · reddened · E\* red · ran and reddened none):

| file | σ | unreached | reddened | E\* red | survived |
|---|---:|---:|---:|---:|---:|
| `intake/intake.py` | 16 | 2 | 14 | 1 | 0 |
| `intake/damper.py` | 75 | 2 | 68 | 12 | 5 |
| `intake/tripwire.py` | 7 | 0 | 5 | 0 | 2 |
| `intake/worker.py` | 10 | 1 | 7 | 0 | 2 |
| `pii.py` | 15 | 0 | 11 | 0 | 4 |
| `triage/order.py` | 5 | 0 | 3 | 0 | 2 |
| `triage/ratify.py` | 16 | 3 | 9 | 0 | 4 |
| `triage/release.py` | 6 | 0 | 5 | 0 | 1 |
| `understand/client.py` | 43 | 0 | 38 | 0 | 5 |
| `understand/contracts.py` | 20 | 0 | 11 | 1 | 9 |
| `understand/health_store.py` | 15 | 0 | 12 | 3 | 3 |
| `understand/provider.py` | 21 | 1 | 17 | 0 | 3 |
| `understand/replay.py` | 9 | 0 | 7 | 0 | 2 |
| `understand/router.py` | 14 | 0 | 10 | 0 | 4 |
| `understand/runs.py` | 34 | 2 | 28 | 1 | 4 |
| `understand/spend.py` | 11 | 0 | 6 | 0 | 5 |
| `understand/taxonomy.py` | 4 | 1 | 1 | 0 | 2 |
| `understand/pipeline.py` | 106 | 3 | 97 | 4 | 6 |
| **total** | **427** | **15** | **349** | **22** | **63** |

**The 22 σ a named E\* test caught:** G1-011 `intake_report-d-stage` (full loop; living loop ONE_INCIDENT, LOOP_ENDS) · G1-054 `submit_report-c-cap`, G1-056 `…-a-neverqueue`, G1-067 `_drain_locked-b-noquarantine`, G1-069 `…-d-w2delete`, G1-403 `ALLOWED_CHANNELS-c-sms` (each: `test_console_quarantine` BLANK_reason, SECOND_readmit ×2 — their fixtures route through the damper) · G1-071 `sweep_unchanneled-c-null`, G1-072 `…-d-quarantine` (`test_console_quarantine` REFUSED_re_entry, ARRIVAL_PATH_REFUSES) · G1-076 `readmit-b-reason`, G1-077 `readmit-f-cas`, G1-078 `readmit-c-lookup`, G1-079 `readmit-b-source`, G1-082 `readmit-d-event` (`test_console_quarantine`'s readmit refusals) · G1-200 `DbProviderHealth._ensure-d` (full loop, interstitial, living loop ×4) · G1-206 `DbProviderHealth.record-d-open`, G1-207 `DbProviderHealth.is_open-c` (interstitial) · G1-280 `record_step-c-literal`, G1-370 `_run_pass-c-noinput`, G1-402 `STEPS_WITHOUT_AN_INPUT-c` (full loop) · G1-342 `_ambiguous-c-rankorder`, G1-368 `_run_pass-d-enter`, G1-405 `STEPS-c-u8` (full loop, living loop ×4).

### 2b. Findings a reader should not have to dig for

1. **The end-to-end set reaches little of G1.** Of 349 reddening σ, 22 (6 %) reddened a named E\* test. `client.py` (38 reddening σ), `provider.py` (17), `router.py` (10), `replay.py` (7), `spend.py` (6), `pii.py` (11), `tripwire.py` (5), `intake/worker.py` (7) and all of `triage/` (17): **0 caught by any E\***. The damper's 12 E\*-caught σ are caught by `test_console_quarantine` (G4b's E\*), whose fixtures happen to route reports through the damper; the journeys catch only whole-path breaks of the pipeline and the durable breaker. The model-boundary refusals, the provider adapters, the tripwire lexicon, the triage floor order, the prose-withholding and person-data seams are witnessed below the end-to-end line only.
2. **The stand-in mind; the real provider is unreachable.** Every G1 test runs a stand-in model: a Python `call` stub (`test_pipeline`, `test_walk_front`, `test_full_loop_rehearsal`) or a loopback fake speaking documented SSE frames (`test_client._Server`, `test_provider._FakeAnthropic`, `test_openai_adapter.OpenAIWire`, `test_living_loop.FakeProvider`). The package's socket fence (`packages/spine/tests/__init__.py:64-83`, per the inventory) refuses every non-loopback connect, `build_call` refuses a non-loopback host override (`router.py:182`, witnessed by G1-248), and no funded key exists here. **So the adapters' σ (`client.py`, `provider.py`, `router.py`) are measured only against their own local fakes; whether a real Anthropic/Moonshot/Fireworks stream matches those fakes is not established by any test.**
3. **Security- and privacy-relevant survivors (named, not tests to delete):**
   - `triage/release.py::confirm_handoff` — G1-141 (the `assert_session_tenant` call skipped) survived in 3 modules; `understand/runs.py::_prose_slice` — G1-261 (same guard skipped) survived. Whether RLS (G6's) stands behind both is G6's question.
   - `pii.py::addresses_a_person` — G1-104 (dialling-URI leg removed), G1-105 (phone leg removed) and G1-112 (`PHONE`'s international leg) each survived: on every witnessed input the legs overlap (a `tel:` URI also carries a phone-shaped number) — two guards in series; no test isolates one leg.
   - `understand/health_store.py::DbProviderHealth.record` — G1-201 (the `FOR UPDATE` on the outcomes row dropped) survived: no concurrent-record witness for the durable breaker (the in-process breaker's lock is witnessed).
   - `understand/contracts.py` — the pydantic field bounds are unwitnessed except `confidence` (G1-184 reddened): G1-183 (empty `rationale`), 185 (empty `leaf`), 186/187 (candidate `rank` 0, negative `score`), 188 (empty `graph_release_ref`), 190 (U1 may omit `person_implicating`), 191 (duplicate without evidence), 192 (`failure_kind` unbounded), 409 (empty U7 `issue_description`) all survived; G1-189 (U4 `urgency` opened to any string) was caught only by `test_corpus`'s import.
   - `triage/ratify.py::dispose_not_campus` — G1-137 (the Python base guard) and G1-138 (sealed under the wrong actor) survived; G1-136 unreached. Nothing reads a not-campus disposition's sealed actor.
4. **Hangs are signal.** G1-299 (`_spawn` runs a U-step synchronously, so the budget cannot abandon it) hung `test_pipeline`; G1-153 (a fired watchdog does not close the socket) and G1-408 (the watchdog thread never starts) hung `test_client`. With a per-test alarm they redden 12, 7 and 9 tests; no E\* test notices any of them.
5. **Ruling 110 applied:** no disposition was ever written UNDECIDED-pending under §8.3 (this group started after ruling 110); "nothing caught" rows are DELETE with "nothing caught" named, each provisional (46).

### 2c. The carve-out (§5), read test by test

**The inventory's first-sight rule re-applied to G1's ids gives 134 = 96 firm + 38 candidate** (equal to its §6a figure; `carve_first.py`). Read one by one against §5 (a law guard; a security refusal or privacy boundary — with §8.4's reading that a refusal of malformed input at the model or open-net boundary is a security refusal; the only witness of a ratified floor):

| first sight | CONFIRMED | REJECTED |
|---|---:|---:|
| firm (96) | 92 | 4 |
| candidate (38) | 20 | 18 |

**ADDED by reading: 34.** **Carved in all: 112 + 34 = 146.** A test joins the carve-out only by a dated append to the doctrine (§5's last line); the ADDs are recommendations for that append.

**REJECTED (22) — disposed by the table instead:** `client…test_a_REFUSED_connection_is_not_dressed_as_a_timeout` (candidate; a TCP refusal named honestly — diagnostic, not a refusal we make) · `damper…test_cap_holds_under_concurrency_door_f6` (firm; the SEC-5 damper admits or queues and never refuses — a rate property; **the orchestrator may widen**, §4) · `damper…test_the_CAP_COUNTS_the_UNVERIFIED_TIER_ALONE` (firm; a fairness property of the limiter) · `damper…test_volume_never_raises_and_never_refuses` (candidate; asserts the absence of a refusal) · `model_routing…test_price_in_force_REFUSES_an_unpriced_pair_and_a_SEED_price_is_not_a_price` (candidate; pricing configuration) · `pipeline.DegradedLandingTest` `test_a_CALLER_HELD_TRANSACTION_is_refused_even_on_AUTOCOMMIT`, `test_a_MISSING_card_is_refused`, `test_a_NON_AUTOCOMMIT_connection_is_REFUSED_at_the_lease`, `test_the_pipeline_REFUSES_a_card_past_the_start_states`, `PipelineTest.test_a_missing_model_pin_or_prompt_is_REFUSED_not_defaulted` (candidates; caller-side preconditions of the runner) · `pipeline…test_ASKING_NOTHING_under_danger_is_the_RULED_ANSWER_not_a_refusal` (candidate; asserts a lawful claim is NOT refused) · `replay…test_an_empty_or_malformed_transcript_is_refused` (candidate; a harness artifact check) · `taxonomy…test_a_missing_release_is_REFUSED_not_defaulted` (candidate; configuration) · `triage…test_a_SHREDDED_report_keeps_the_tier_it_was_admitted_with` (firm; an ordering property after a shred) · `triage…test_a_model_REFUSAL_floors_the_queue_too` (candidate; "refusal" is the model's stop reason) · `triage…test_a_report_with_NO_TIER_is_refused_BY_NAME`, `…test_intake_REFUSES_a_MISSING_tier_rather_than_defaulting`, `…test_intake_REFUSES_a_tier_it_does_not_know` (candidates; integrity/internal preconditions) · `understand…test_a_SEALED_CLAIM_REFUSES_REBINDING_all_by_itself` (candidate; in-process immutability) · `understand…test_ai_work_is_attributed_to_the_run_not_an_anonymous_job` (firm; accountability, keyword "anonym") · `understand…test_an_unknown_step_is_refused_at_the_door` (candidate) · `understand…test_the_run_ROLLS_BACK_when_its_proof_event_is_refused` (candidate; atomicity).

**ADDED (34):** `client` `test_every_returned_frame_is_BOUNDED`, `test_the_TOTAL_is_bounded_even_when_every_frame_is_legal` (an untrusted provider's input bounded, §8.4), `test_model_TEXT_containing_the_terminal_frame_does_not_end_it` (injection) · `damper` `test_drained_row_leaves_no_plaintext_behind_door_f4`, `test_the_content_key_is_not_a_person_key`, `test_the_limit_is_not_person_attached` (privacy: no person-keyed counter or residue) · `intake` `test_content_commitment_is_salted_door_f2` (privacy) · `openai_adapter` `test_the_no_key_law_is_inherited_verbatim`, `test_the_RE_MINTED_provider_is_constructible_ONLY_with_its_key_and_names_its_ceremony` (egress/spend), `test_the_key_is_stripped_before_it_can_reach_a_header` (security) · `prompts` `test_no_DUTY_SEAT_reaches_a_prompt`, `test_F1_MEMBERSHIP_CANNOT_LAUNDER_a_person_shaped_id`, `test_F3_an_ADDRESS_among_the_entities_is_named_a_PERSON_not_a_typo`, `test_F3_an_ADDRESS_in_a_U3_CANDIDATE_is_named_a_PERSON_not_a_typo` (privacy), `test_the_standing_instruction_is_the_SYSTEM_turn_and_not_the_users` (injection boundary) · `provider` `test_the_STANDING_INSTRUCTION_TRAVELS_AS_ITS_OWN_TURN`, `test_the_OPENAI_SIBLING_carries_the_SAME_BOUNDARY` (injection boundary) · `sms_inbound` `test_START_re_enables_by_the_same_two_step` (consent) · `spend` `test_over_the_ceiling_the_pass_abstains_whole_to_a_human` (egress/spend) · `taxonomy` `test_an_off_release_leaf_ABSTAINS_and_seals_no_completion` (§8.4) · `understand` `test_a_model_may_NOT_claim_a_fact_about_the_WIRE_or_the_BUDGET`, `test_confidence_is_bounded`, `test_an_off_contract_response_ABSTAINS_and_never_completes`, `test_a_DUCK_TYPED_abstention_cannot_seal_a_completion` (§8.4: overreaching model output refused before the seal), `test_u8_groups_are_categories_and_never_people`, `test_u4_may_raise_person_implicating_but_never_lower_it`, `test_an_abstaining_step_is_never_read_as_saying_no` (the reporter shield, TRV-1/TRV-2), `test_NO_PROSE_reaches_the_unerasable_row`, `test_no_prose_reaches_the_PROOF_PAYLOAD_either`, `test_the_PARAPHRASE_is_ERASED_by_the_ACT_that_erases_the_REPORT`, `test_the_UNERASABLE_row_keeps_a_SALTED_commitment_and_NO_PROSE`, `test_the_prompt_is_pinned_by_HASH_never_stored` (privacy: a paraphrase of a person's words never reaches an unerasable row), `test_the_console_READER_cannot_reach_the_PROSE_STORE_at_all` (privilege boundary) · `walk_front` `test_a_PHANTOM_top_candidate_never_reaches_ROUTE_CARD` (§8.4).

**CONFIRMED (112):** `test_corpus` 53 (the only witness of AC-6, module-wide) · `test_pii` 14 (the person-data law guard's runtime companion, the `pii-lint` gate row) · `pipeline…test_AC5_a_raw_report_reaches_the_operator_under_5_SECONDS` (the only test timing AC-5) · and 44 by name, each with its boundary in §2d (the damper's seven edge refusals past and before the throttle and its two tenancy scopes; the three shred/erasure tests of `test_intake`; `understand`'s recipient-list breach, unrequested-field refusal, struck-U7-field refusal, the five prose-withholding/erasure tests and the empty shield ancestry; `taxonomy`'s shield-ancestry test; `provider`'s no-key refusal; `openai_adapter`'s allowlist, unknown provider and non-loopback refusals; `model_routing`'s insert-only tables, SEED-never-answers and unknown-provider refusal; `spend`'s ceiling wall; `prompts`' person-shaped-id, phantom-entity, wrong-release refusals, the PII-clean prompt and prose withholding; `sms_inbound`'s seven consent/edge tests).

### 2d. Per test

**Fixed shape** (one line per test, in source order; printed by `gen.py per_test_md2` from the ledger and pasted here): name and `def` line · **disposition** · for KEEP, the sole-witness σ (a σ that reddened T, whose E\* check ran with no named E\* red) · `[§5 …]` the carve reading of §2c, or `[named E*]` · "red on" = every σ (G1-nnn) that reddened T with its class fixture standing · for non-KEEP rows, C(T)'s count of G1 functions run in T's own body and the other groups whose code it runs, then the reasoning and what the row is provisional on. **σ diffs:** `sigma/G1-nnn-<name>.diff`; **T's run line:** `runs/G1-nnn-<name>/<module>.{json,log}` (the module's `Ran N tests … / OK|FAILED (…)` line and each test's status); **E\* run lines:** the same directory's E\* module files (phases B1/B2/C); all under `…/scratchpad/4540/`. The σ themselves are in the Appendix.

#### `test_intake` (18)
- `IntakeSliceTest.test_report_lands_atomically` :57 — **FOLD into E** · red on 011 · C(T): 4 G1 fn, other G3a,G5 · E = `test_full_loop_rehearsal::…ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (asserts the card lands `received/none` with the server-witnessed tier and channel); T's distinct assertions — `shield_level = 'default'` and the staged payload's `tripwire = {version, hit: False}` — move into E (provisional)
- `IntakeSliceTest.test_intake_is_one_transaction` :85 — **DELETE — nothing caught** · red on none · C(T): 1 G1 fn, other G3a · provisional on G3a/G6
- `IntakeSliceTest.test_fold_seals_the_chain` :100 — **DELETE (E named)** · red on 011 · C(T): 4 G1 fn, other G3a,G5 · E = the full loop (its export is verified by `proof/verify.py`, whose chain layer recomputes `row_hash = sha256(prev ‖ canonical)` and the linkage T asserts); provisional on G5 (the fold is G5's code)
- `IntakeSliceTest.test_tripwire_fires_overlay_english` :141 — **KEEP**, sole σ 091 · red on 007 009 011 091
- `IntakeSliceTest.test_tripwire_is_multilingual` :162 — **KEEP**, sole σ 091 · red on 007 091
- `IntakeSliceTest.test_tripwire_recall_bias_door_f1` :176 — **KEEP**, sole σ 088 091 · red on 088 089 090 091
- `IntakeSliceTest.test_fold_actor_mapping_door_f7` :199 — **KEEP**, sole σ 012 · red on 011 012
- `IntakeSliceTest.test_unverified_report_still_enters` :222 — **DELETE — nothing caught** · red on none · C(T): 4 G1 fn, other G3a,G5 · provisional on G3a/G5/G6
- `IntakeSliceTest.test_provenance_seals_with_its_law_shape` :236 — **KEEP**, sole σ 005 · red on 005 006 011
- `IntakeSliceTest.test_fold_quarantines_poison_and_keeps_going` :265 — **FOLD into E** · red on 011 · C(T): 4 G1 fn, other G3a,G5 · E = the full loop; T's poison-quarantine assertion is made by no E — it moves in, or (likelier) G5's ledger makes T the only witness of the fold's quarantine σ → KEEP; provisional on G5
- `IntakeSliceTest.test_quarantine_preserves_the_actor_door_f4` :313 — **DELETE — nothing caught** · red on none · C(T): 0 G1 fn, other G3a,G5 · provisional on G3a/G5/G6
- `IntakeSliceTest.test_tripwire_reaches_bystander_shooting_phrasings_door_f11` :337 — **KEEP**, sole σ 091 · red on 091
- `IntakeSliceTest.test_tripwire_reaches_the_gravest_english` :390 — **KEEP**, sole σ 091 · red on 091
- `IntakeSliceTest.test_the_TRIPWIRE_FOLD_DEPENDS_ON_THE_INTERPRETERS_UNICODE_TABLE` :412 — **KEEP**, sole σ 023 091 · red on 023 086 091
- `IntakeSliceTest.test_shred_erases_when_reporter_is_literally_anonymous` :544 — **KEEP (§5)** [§5 CONFIRM] · red on none
- `IntakeSliceTest.test_shred_refuses_when_it_erases_nothing` :569 — **KEEP (§5)** [§5 CONFIRM] · red on none
- `IntakeSliceTest.test_content_commitment_is_salted_door_f2` :585 — **KEEP (§5)** [§5 ADD] · red on 010 011 013
- `IntakeSliceTest.test_shred_kills_the_commitment_door_f2` :626 — **KEEP (§5)** [§5 CONFIRM] · red on 010 011 013

#### `test_damper` (60)
- `DamperTest.test_under_the_limit_admits_straight_through` :86 — **DELETE — nothing caught** · red on none · C(T): 17 G1 fn, other G3a,G5 · provisional on G3a/G5/G6
- `DamperTest.test_past_the_limit_overflows_and_is_never_dropped` :93 — **FOLD into E** · red on 054 056 · C(T): 16 G1 fn, other G3a,G5 · E = `test_console_quarantine::Quarantine.test_a_SECOND_readmit_SEALS_NOTHING` (its fixture fills the window to the cap and relies on the overflow); T's 'queued, carries the body, undrained' assertions move into E (provisional; §4c-4)
- `DamperTest.test_volume_never_raises_and_never_refuses` :108 — **DELETE — nothing caught** [§5 REJECT] · red on none · C(T): 16 G1 fn, other G3a,G5 · provisional on G3a/G5/G6
- `DamperTest.test_the_limit_is_not_person_attached` :120 — **KEEP (§5)** [§5 ADD] · red on 054 056
- `DamperTest.test_verified_intake_is_not_damped_by_unverified_flood` :134 — **KEEP**, sole σ 053 · red on 053
- `DamperTest.test_overflow_orders_tripwire_and_lep_first` :143 — **KEEP**, sole σ 023 024 035 062 065 091 · red on 022 023 024 035 054 056 057 062 065 089 091
- `DamperTest.test_same_priority_drains_oldest_first` :167 — **KEEP**, sole σ 411 · red on 056 411
- `DamperTest.test_a_burst_of_identical_reports_collapses_to_the_queue` :237 — **KEEP**, sole σ 044 · red on 044 055 056
- `DamperTest.test_the_burst_throttle_never_drops_anything` :256 — **DELETE — nothing caught** · red on none · C(T): 17 G1 fn, other G3a,G5 · provisional on G3a/G5/G6
- `DamperTest.test_an_emergency_is_never_content_throttled` :264 — **KEEP**, sole σ 091 · red on 052 089 091
- `DamperTest.test_the_content_key_is_not_a_person_key` :278 — **KEEP (§5)** [§5 ADD] · red on 044 055 056
- `DamperTest.test_the_key_expires_with_the_burst` :297 — **KEEP**, sole σ 045 · red on 045
- `DamperTest.test_the_short_clock_clears_the_key_the_write_path_touches` :312 — **KEEP**, sole σ 045 · red on 045
- `DamperTest.test_the_worker_is_what_makes_the_clock_real` :332 — **KEEP**, sole σ 070 · red on 070 096
- `DamperTest.test_the_throttle_actually_sheds_load` :352 — **KEEP**, sole σ 044 · red on 036 044 055 056 058
- `DamperTest.test_a_collapsed_row_is_deferred_not_dropped` :372 — **KEEP**, sole σ 044 · red on 022 044 055 056 058
- `DamperTest.test_the_key_expiry_is_EXTENDED_by_each_hit` :390 — **KEEP**, sole σ 046 · red on 046
- `DamperTest.test_near_duplicates_collapse_and_different_reports_do_not` :408 — **KEEP**, sole σ 015 039 044 · red on 015 039 040 041 042 043 044 055 056
- `DamperTest.test_marks_are_the_word_in_scripts_that_use_them` :423 — **KEEP**, sole σ 015 · red on 015 040 041 043
- `DamperTest.test_a_collapsed_LEP_report_keeps_its_lane` :450 — **KEEP**, sole σ 024 044 · red on 024 044 055 056 057 059
- `DamperTest.test_symbol_only_bodies_are_not_all_one_key` :468 — **DELETE — nothing caught** · red on none · C(T): 16 G1 fn, other G3a,G5 · provisional on G3a/G5/G6
- `DamperTest.test_the_burst_window_is_short` :479 — **KEEP**, sole σ 412 · red on 412
- `DamperTest.test_the_key_is_scoped_to_tenant_and_channel` :488 — **KEEP (§5)** [§5 CONFIRM] · red on none
- `DamperTest.test_drained_overflow_becomes_a_real_report` :530 — **KEEP**, sole σ 065 · red on 054 056 065
- `DamperTest.test_two_drainers_never_double_land_door_f3` :548 — **KEEP**, sole σ 062 065 · red on 037 054 056 062 065
- `DamperTest.test_drain_preserves_occurred_at_door_f5` :589 — **DELETE — nothing caught** · red on none · C(T): 18 G1 fn, other G3a,G5 · provisional on G3a/G5/G6
- `DamperTest.test_drained_row_leaves_no_plaintext_behind_door_f4` :614 — **KEEP (§5)** [§5 ADD] · red on 065
- `DamperTest.test_backlog_keeps_the_door_damped_door_f1` :640 — **KEEP**, sole σ 034 · red on 034 054 056
- `DamperTest.test_cap_holds_under_concurrency_door_f6` :660 — **KEEP**, sole σ 048 [§5 REJECT] · red on 048 054 056
- `DamperTest.test_full_queue_still_drains_door_r2_1` :700 — **KEEP**, sole σ 033 065 · red on 033 049 056 065
- `DamperTest.test_poison_in_the_queue_never_fails_a_members_report` :724 — **DELETE — nothing caught** · red on none · C(T): 17 G1 fn, other G3a,G5 · provisional on G3a/G5/G6
- `DamperTest.test_unknown_channel_is_refused_at_entry_not_enqueued` :748 — **KEEP (§5)** [§5 CONFIRM] · red on none
- `DamperTest.test_any_undrainable_row_quarantines_door_r3a` :782 — **KEEP**, sole σ 005 · red on 005 049 067 068 069
- `DamperTest.test_TWO_RACING_DRAINERS_FILE_ONE_DEAD_LETTER_NOT_TWO` :833 — **KEEP**, sole σ 005 · red on 005 067 068 069
- `DamperTest.test_empty_content_refused_at_entry` :944 — **KEEP (§5)** [§5 CONFIRM] · red on 027
- `DamperTest.test_infrastructure_failure_never_files_a_good_row_as_poison` :959 — **KEEP**, sole σ 066 · red on 054 056 066
- `DamperTest.test_bad_provenance_refused_at_entry_door_r4b` :1010 — **KEEP (§5)** [§5 CONFIRM] · red on 028
- `DamperTest.test_world_shaped_failures_never_delete_a_good_row_door_r5a` :1028 — **KEEP**, sole σ 066 · red on 054 056 066
- `DamperTest.test_data_failures_are_still_poison_door_r5a` :1069 — **KEEP**, sole σ 005 · red on 005 067 068 069
- `DamperTest.test_bad_occurred_at_refused_at_entry_door_r5b` :1088 — **KEEP (§5)** [§5 CONFIRM] · red on 031
- `DamperTest.test_odd_but_valid_timestamp_dialects_land_door_r6` :1108 — **KEEP**, sole σ 061 065 · red on 061 065
- `DamperTest.test_queue_age_is_observable` :1135 — **FOLD into E** · red on 054 056 · C(T): 17 G1 fn, other G3a,G5 · E as above; T's `overflow_age_seconds` assertion is made by no E (provisional; §4c-4)
- `DamperTest.test_admission_count_is_indexed_at_flood_scale` :1205 — **KEEP**, sole σ 033 · red on 033
- `DamperTest.test_drain_claim_is_indexed_at_flood_scale` :1221 — **KEEP**, sole σ 035 · red on 035 038
- `DamperTest.test_queue_age_read_is_indexed_at_flood_scale` :1237 — **DELETE — nothing caught** · red on none · C(T): 0 G1 fn, other — · provisional on G6
- `DamperTest.test_a_neighbours_flood_does_not_slow_this_tenants_intake` :1254 — **KEEP (§5)** [§5 CONFIRM] · red on none
- `DamperTest.test_backlog_read_saturates_at_the_cap` :1304 — **KEEP**, sole σ 034 · red on 034 054 056 067 069
- `DamperTest.test_claim_order_matches_the_law` :1323 — **KEEP**, sole σ 035 404 411 · red on 035 404 411
- `DamperTest.test_an_UNROUTABLE_channel_PAST_THE_THROTTLE_is_refused_not_QUEUED` :1479 — **KEEP (§5)** [§5 CONFIRM] · red on 025 034 054 056
- `DamperTest.test_a_BAD_PROVENANCE_PAST_THE_THROTTLE_is_refused_not_QUEUED` :1532 — **KEEP (§5)** [§5 CONFIRM] · red on 029 034 054 056
- `DamperTest.test_the_bad_TIMESTAMP_refusal_is_THE_DOORS_OWN_sentence` :1570 — **KEEP (§5)** [§5 CONFIRM] · red on 030
- `DamperTest.test_NO_DIGEST_of_a_members_words_is_written_once_the_CAP_decides` :1619 — **KEEP (§5)** [§5 CONFIRM] · red on 056
- `DamperTest.test_the_CAP_COUNTS_the_UNVERIFIED_TIER_ALONE` :1669 — **KEEP**, sole σ 032 [§5 REJECT] · red on 032
- `DamperTest.test_a_FAILURE_BEFORE_THE_CLAIM_re_raises_ITSELF` :1713 — **KEEP**, sole σ 065 · red on 065
- `DamperTest.test_the_MOMENT_WE_RECEIVED_IT_survives_the_drain` :1768 — **KEEP**, sole σ 063 065 · red on 006 011 063 065
- `DamperTest.test_a_SHORT_report_is_NOT_judged_by_its_STOPWORD_RATIO` :1816 — **KEEP**, sole σ 024 · red on 021 024
- `DamperTest.test_the_LANE_A_REPORT_LANDS_IN_MOVES_WITH_THE_UNICODE_TABLE` :1853 — **KEEP**, sole σ 016 019 024 · red on 016 017 019 024
- `DamperTest.test_EVERY_HOME_OF_THE_CHANNEL_VOCABULARY_SAYS_THE_SAME_WORDS` :2016 — **FOLD into E** · red on 403 · C(T): 0 G1 fn, other — · its assertion class IS the vocabulary-drift σ G1-403, which E = `test_console_quarantine::Quarantine.test_a_SECOND_readmit_SEALS_NOTHING` also catches (its fixture's channel breaks); T's comparison against 0078/0100's SQL homes is made by no E — provisional on G6 (§4c-4)
- `DamperTest.test_a_QUEUED_member_sms_report_LANDS_and_is_never_SWEPT` :2095 — **KEEP**, sole σ 034 065 · red on 034 038 054 056 065 071 403
- `DamperTest.test_EVERY_HOME_OF_THE_TIER_VOCABULARY_SAYS_THE_SAME_WORDS` :2147 — **KEEP**, sole σ 415 · red on 415

#### `test_drain_worker` (14)
- `DrainWorkerTest.test_a_standing_tick_drains_a_queue_no_arrival_would_touch` :93 — **KEEP**, sole σ 033 065 093 · red on 033 056 065 093
- `DrainWorkerTest.test_a_tick_with_a_full_window_lands_nothing` :106 — **KEEP**, sole σ 047 · red on 047 071 099
- `DrainWorkerTest.test_one_tick_never_lands_more_than_the_cap` :123 — **KEEP**, sole σ 047 · red on 047 099
- `DrainWorkerTest.test_the_queue_empties_as_the_window_rolls` :139 — **KEEP**, sole σ 033 065 093 · red on 033 065 093 097
- `DrainWorkerTest.test_poison_in_the_queue_never_stops_the_tick` :155 — **KEEP**, sole σ 033 065 093 · red on 033 056 065 067 068 069 071 093 097
- `DrainWorkerTest.test_poison_at_the_HEAD_of_the_queue_costs_only_itself` :169 — **KEEP**, sole σ 033 093 · red on 033 056 067 068 069 071 093 097 100
- `DrainWorkerTest.test_a_tick_on_an_empty_queue_is_a_noop` :192 — **DELETE — nothing caught** · red on none · C(T): 6 G1 fn, other — · provisional on G6
- `DrainWorkerTest.test_no_channel_exceeds_its_cap_when_several_are_queued` :212 — **KEEP**, sole σ 047 · red on 038 047 056 099
- `DrainWorkerTest.test_concurrent_ticks_cannot_exceed_the_cap` :271 — **KEEP**, sole σ 047 · red on 047 098 099
- `DrainWorkerTest.test_a_tick_racing_arriving_members_cannot_exceed_the_cap` :305 — **KEEP**, sole σ 048 · red on 048 098
- `DrainWorkerTest.test_a_channel_at_cap_does_not_block_a_channel_with_room` :346 — **KEEP**, sole σ 033 065 093 · red on 033 038 056 065 071 093
- `DrainWorkerTest.test_a_row_written_without_the_column_is_landed_never_swept` :387 — **KEEP**, sole σ 033 065 093 · red on 033 065 071 093 097
- `DrainWorkerTest.test_a_row_with_no_source_channel_does_not_freeze_the_queue` :431 — **KEEP**, sole σ 033 093 · red on 033 056 071 073 093 095
- `DrainWorkerTest.test_a_partly_full_window_admits_exactly_its_remainder` :453 — **KEEP**, sole σ 033 047 093 · red on 033 047 056 093 097 099

#### `test_triage` (19)
- `TriageFloorTest.test_an_ADMITTED_report_carries_its_tier` :95 — **KEEP**, sole σ 024 · red on 014 024
- `TriageFloorTest.test_a_SHREDDED_report_keeps_the_tier_it_was_admitted_with` :105 — **KEEP**, sole σ 119 [§5 REJECT] · red on 119 120
- `TriageFloorTest.test_the_card_takes_the_STRONGEST_tier_among_its_reports` :120 — **KEEP**, sole σ 119 404 · red on 119 404
- `TriageFloorTest.test_a_degraded_queue_puts_tripwire_first_then_LEP` :137 — **KEEP**, sole σ 024 091 119 · red on 014 024 089 091 119
- `TriageFloorTest.test_a_NON_degraded_queue_is_NOT_reordered` :150 — **KEEP**, sole σ 119 · red on 119
- `TriageFloorTest.test_a_malformed_answer_is_NOT_the_outage_the_floor_is_for` :165 — **KEEP**, sole σ 119 · red on 119
- `TriageFloorTest.test_a_DRAINED_report_carries_its_tier_to_the_report_row` :200 — **KEEP**, sole σ 064 · red on 014 064
- `TriageFloorTest.test_a_TRIPWIRE_hit_can_never_land_BELOW_its_own_lane` :215 — **KEEP**, sole σ 065 091 · red on 007 008 014 065 091
- `TriageFloorTest.test_intake_REFUSES_a_tier_it_does_not_know` :238 — **KEEP**, sole σ 001 [§5 REJECT] · red on 001
- `TriageFloorTest.test_intake_REFUSES_a_MISSING_tier_rather_than_defaulting` :246 — **KEEP**, sole σ 427 [§5 REJECT] · red on 427
- `TriageFloorTest.test_a_model_REFUSAL_floors_the_queue_too` :258 — **KEEP**, sole σ 024 119 [§5 REJECT] · red on 014 024 119
- `TriageFloorTest.test_EVERY_outage_cause_floors_the_queue` :296 — **KEEP**, sole σ 024 119 · red on 014 024 119
- `TriageFloorTest.test_ONE_slow_step_is_a_hiccup_not_an_outage` :331 — **KEEP**, sole σ 024 119 · red on 014 024 119
- `TriageFloorTest.test_a_TRIPWIRE_card_sorts_first_even_when_NOTHING_degraded` :360 — **KEEP**, sole σ 091 119 · red on 014 089 091 119
- `TriageFloorTest.test_the_floor_TRIGGER_SETS_are_the_laws_two_clauses` :378 — **DELETE — nothing caught** · red on none · C(T): 0 G1 fn, other — · provisional on G6
- `TriageFloorTest.test_a_report_with_NO_TIER_is_refused_BY_NAME` :423 — **DELETE — nothing caught** [§5 REJECT] · red on none · C(T): 0 G1 fn, other — · provisional on G6
- `TriageFloorTest.test_the_per_card_report_index_EXISTS` :440 — **DELETE — nothing caught** · red on none · C(T): 0 G1 fn, other — · provisional on G6
- `TriageFloorTest.test_the_sort_ASKS_for_a_deterministic_tiebreak` :453 — **DELETE — nothing caught** · red on none · C(T): 0 G1 fn, other — · provisional on G6
- `TriageFloorTest.test_the_queue_says_WHY_a_card_sits_where_it_does` :473 — **KEEP**, sole σ 119 · red on 119

#### `test_pipeline` (83)
- `PipelineTest.test_a_LATER_ROUND_SEES_what_an_EARLIER_ROUND_CLAIMED` :139 — **KEEP**, sole σ 278 · red on 278 342 401 405
- `PipelineTest.test_a_MUTATING_BUILDER_CANNOT_MOVE_THE_ROUTE` :199 — **KEEP**, sole σ 358 · red on 358 368 383 405
- `PipelineTest.test_a_step_the_MODEL_DECLINED_seals_as_DECLINED_not_as_FAILED` :297 — **KEEP**, sole σ 256 281 335 · red on 256 280 281 335 368 370 383 402 405
- `PipelineTest.test_an_HONEST_DECLINATION_does_not_open_the_CIRCUIT` :339 — **KEEP**, sole σ 380 · red on 368 370 380 402 405
- `PipelineTest.test_a_provider_that_PROGRESSES_then_goes_SILENT_is_not_carried_to_the_backstop` :372 — **KEEP**, sole σ 299 321 322 325 381 · red on 299 321 322 323 324 325 365 368 381 405
- `PipelineTest.test_AC5s_TRANSITION_SHAPE_is_UNDER_the_floor_since_D135` :452 — **KEEP**, sole σ 299 321 335 · red on 299 321 335 365 368 374 375 383 398 405
- `PipelineTest.test_a_DRIBBLING_provider_is_BOUNDED_by_the_hard_cap` :537 — **KEEP**, sole σ 299 302 · red on 299 302 323 324 368 405
- `PipelineTest.test_all_eight_steps_run_and_are_sealed` :606 — **FOLD into E** · red on 342 405 · C(T): 41 G1 fn, other — · E = the full loop; T's `ai_runs` count of 8 per card moves in (provisional)
- `PipelineTest.test_u1_GATES_everything_when_it_abstains` :618 — **KEEP**, sole σ 381 · red on 368 381 401 405
- `PipelineTest.test_a_not_campus_verdict_stops_before_the_model_works_further` :631 — **KEEP**, sole σ 351 381 · red on 351 368 381 401 405
- `PipelineTest.test_a_LANDED_card_whose_mind_says_CONTINUE_is_ENRICHED_not_yanked` :644 — **KEEP**, sole σ 299 322 325 · red on 299 322 325 342 365 368 374 375 405
- `PipelineTest.test_an_ABANDONED_probe_holder_can_NEVER_latch_the_circuit` :694 — **KEEP**, sole σ 299 302 313 315 322 325 · red on 299 302 309 313 315 322 323 324 325 326 364 365 368 374 375 399 405
- `PipelineTest.test_a_hung_call_is_abandoned_inside_the_FIRST_PROGRESS_budget` :750 — **KEEP**, sole σ 299 321 · red on 299 321 324 368 405
- `PipelineTest.test_a_GLACIAL_but_successful_provider_OPENS_the_breaker` :771 — **KEEP**, sole σ 313 315 · red on 311 313 315 400
- `PipelineTest.test_the_breaker_opens_and_later_steps_are_SKIPPED_not_silent` :796 — **KEEP**, sole σ 313 315 · red on 313 315 368 371 399 405
- `PipelineTest.test_a_SKIPPED_step_seals_NO_latency` :821 — **KEEP**, sole σ 281 313 · red on 281 313 368 371 399 405
- `PipelineTest.test_GARBAGE_from_a_live_provider_still_feeds_the_breaker` :843 — **KEEP**, sole σ 313 315 · red on 313 315 333 368 399 405
- `PipelineTest.test_the_rolling_window_STAYS_rolling` :863 — **KEEP**, sole σ 308 · red on 308
- `PipelineTest.test_the_health_lock_admits_exactly_ONE_half_open_probe` :873 — **KEEP**, sole σ 313 317 · red on 309 313 314 317 318
- `PipelineTest.test_the_breaker_starts_CLOSED` :912 — **DELETE — nothing caught** · red on none · C(T): 1 G1 fn, other — · provisional on G6 (the class builds PostgreSQL; T itself reads only `ProviderHealth().is_open`)
- `PipelineTest.test_the_breaker_reopens_the_circuit_after_its_window` :917 — **KEEP**, sole σ 313 315 316 · red on 313 315 316
- `PipelineTest.test_the_SAMPLE_FLOOR_stops_one_error_from_opening_it` :931 — **KEEP**, sole σ 310 · red on 310
- `PipelineTest.test_the_window_is_evaluated_on_EVERY_record_including_a_success` :947 — **KEEP**, sole σ 310 313 315 · red on 310 313 315 399
- `PipelineTest.test_RECOVERY_closes_the_circuit` :962 — **KEEP**, sole σ 313 315 · red on 313 314 315 399
- `PipelineTest.test_reading_is_open_NEVER_latches_the_circuit` :977 — **KEEP**, sole σ 313 315 · red on 313 315
- `PipelineTest.test_the_open_window_RE_ARMS_on_a_failed_probe` :996 — **KEEP**, sole σ 313 316 · red on 313 316
- `PipelineTest.test_a_sample_floor_ABOVE_the_window_still_opens` :1012 — **KEEP**, sole σ 313 315 · red on 313 315
- `PipelineTest.test_a_never_dispatched_step_is_NOT_blamed_on_the_provider` :1028 — **KEEP**, sole σ 281 · red on 281 368 405
- `PipelineTest.test_the_first_progress_budget_binds_EVERY_step_not_just_the_first` :1071 — **KEEP**, sole σ 299 321 · red on 299 321 324 368 370 402 405
- `PipelineTest.test_an_INSTANT_failure_is_a_TRANSPORT_ERROR_not_a_fabricated_timeout` :1108 — **KEEP**, sole σ 332 · red on 307 332 368 386 405
- `PipelineTest.test_a_NON_STREAMING_client_that_answers_in_time_is_HONOURED` :1134 — **FOLD into E** · red on 342 405 · C(T): 40 G1 fn, other — · E = the full loop (its stub never calls on_progress and still routes); T's 8-claims count moves in (provisional)
- `PipelineTest.test_the_CLIENTS_own_abort_cause_survives_into_the_row` :1147 — **KEEP**, sole σ 329 · red on 307 329 368 405
- `PipelineTest.test_an_UNMODELLED_abort_cause_does_not_take_the_card_down` :1164 — **KEEP**, sole σ 146 332 335 · red on 146 307 332 335 368 383 405
- `PipelineTest.test_a_hung_provider_does_NOT_own_the_process_exit` :1193 — **KEEP**, sole σ 299 · red on 299
- `PipelineTest.test_only_the_step_that_TOOK_the_probe_can_give_it_back` :1215 — **KEEP**, sole σ 313 317 · red on 313 317 318
- `PipelineTest.test_A_PROBE_THAT_NEVER_REACHED_THE_WIRE_IS_GIVEN_BACK` :1228 — **KEEP**, sole σ 299 313 315 381 · red on 299 313 315 319 368 372 373 381 401 405
- `PipelineTest.test_A_STEP_THAT_RAN_OUT_OF_TIME_IS_A_FAILURE_THE_CIRCUIT_SEES` :1297 — **KEEP**, sole σ 326 381 · red on 326 365 368 381 401 405
- `PipelineTest.test_a_window_of_ZERO_neither_grows_forever_nor_stops_rolling` :1338 — **KEEP**, sole σ 308 · red on 308 314
- `PipelineTest.test_an_unresolved_u3_that_will_not_say_no_match_reaches_an_operator` :1359 — **KEEP**, sole σ 338 339 · red on 338 339 368 383 405
- `PipelineTest.test_a_LONE_candidate_is_not_ambiguous_but_a_MIS_RANKED_pair_is` :1371 — **KEEP**, sole σ 340 · red on 340 342 405
- `PipelineTest.test_a_leaf_the_release_does_not_carry_FAILS_SAFE_to_an_operator` :1400 — **KEEP**, sole σ 298 · red on 298
- `PipelineTest.test_the_half_open_probe_is_spent_by_ONE_step_within_a_round` :1409 — **KEEP**, sole σ 313 316 · red on 313 316 368 371 405
- `PipelineTest.test_an_AMBIGUOUS_u3_reaches_an_operator_but_a_hedged_u5_does_not` :1429 — **KEEP**, sole σ 338 · red on 338 341 342 368 383 397 405
- `PipelineTest.test_an_open_circuit_skips_the_NEXT_ROUND_immediately` :1458 — **KEEP**, sole σ 313 316 · red on 313 316 368 371 399 405
- `PipelineTest.test_the_u1_gate_is_NOT_bypassed_when_round_one_is_skipped` :1479 — **KEEP**, sole σ 313 316 381 · red on 313 316 368 371 381 401 405
- `PipelineTest.test_the_degraded_cause_is_the_real_cause` :1499 — **KEEP**, sole σ 380 389 · red on 368 380 382 389 405
- `PipelineTest.test_unknown_no_match_and_low_confidence_reach_an_operator` :1518 — **KEEP**, sole σ 336 338 · red on 336 337 338 368 383 396 405
- `PipelineTest.test_a_degraded_run_still_reaches_the_operator_with_its_claims` :1544 — **KEEP**, sole σ 335 380 · red on 335 368 380 383 405
- `PipelineTest.test_the_rounds_are_actually_PARALLEL` :1560 — **KEEP**, sole σ 299 · red on 299 405
- `PipelineTest.test_a_degraded_LATER_round_still_frees_the_card_in_time` :1580 — **KEEP**, sole σ 299 321 · red on 299 321 368 405
- `PipelineTest.test_a_missing_model_pin_or_prompt_is_REFUSED_not_defaulted` :1612 — **KEEP**, sole σ 362 [§5 REJECT] · red on 362 414
- `PipelineTest.test_the_pipeline_seals_its_own_verdict` :1631 — **UNDECIDED (no discriminating σ)** · red on 405 · C(T): 41 G1 fn, other — · reddened only by the whole-path break G1-405, which E\* also catches; no σ of T's own assertion class reddened it
- `PipelineTest.test_a_degraded_pipeline_seals_DEGRADED_not_completed` :1641 — **KEEP**, sole σ 380 · red on 368 380 382 405
- `PipelineTest.test_U5_IS_NEVER_ASKED_and_the_ROW_SAYS_SO` :1655 — **FOLD into E** · red on 370 402 405 · C(T): 41 G1 fn, other — · E = the full loop (reddened on G1-370/G1-402: U5 dispatched); T's sealed row wording (`not_dispatched`/`no_recall_producer`) is made by no E (provisional)
- `PipelineTest.test_a_SKIPPED_U5_neither_DEGRADES_the_pass_nor_PULLS_A_HUMAN` :1700 — **FOLD into E** · red on 342 405 · C(T): 41 G1 fn, other — · E = the full loop; T's `degraded == []` assertion moves in (provisional)
- `PipelineTest.test_a_REAL_not_dispatched_STILL_degrades_and_routes` :1732 — **KEEP**, sole σ 334 335 · red on 334 335
- `PipelineTest.test_the_SKIP_is_decided_BEFORE_the_CIRCUIT_is_ASKED` :1751 — **FOLD into E** · red on 368 370 402 405 · C(T): 36 G1 fn, other — · E = the full loop (on G1-370/G1-402); T's half-open ordering assertion is made by no E (provisional)
- `PipelineTest.test_RECALL_HAS_NO_PRODUCER_and_this_REDS_the_DAY_ONE_LANDS` :1789 — **UNDECIDED (gap pin)** · red on 402 · C(T): 0 G1 fn, other — · pins a disclosed open defect; no σ models its closing (inventory §7c-1); reddened only on 402, which E\* also caught
- `PipelineTest.test_a_CLARIFYING_QUESTION_under_a_DANGER_SIGNAL_is_KEPT_and_MARKED` :1821 — **KEEP**, sole σ 256 · red on 256 343 344 345 384 390 405
- `PipelineTest.test_a_pass_with_NO_DANGER_seals_NO_responder_only_FACT` :1896 — **UNDECIDED (no discriminating σ)** · red on 405 · C(T): 42 G1 fn, other — · reddened only by the whole-path break G1-405; no σ of T's own assertion class reddened it
- `PipelineTest.test_NO_SEND_PATH_MAY_CONSUME_the_drafted_question` :1913 — **DELETE — nothing caught** · red on none · C(T): 0 G1 fn, other — · provisional on G6 (a static law over the send paths; its σ would be a new consumer, which no product σ models)
- `PipelineTest.test_SAFETY_ADJACENT_ALONE_is_NOT_DANGER_and_the_QUESTION_SURVIVES` :1975 — **FOLD into E** · red on 342 405 · C(T): 42 G1 fn, other — · E = the full loop (route continues); T's `clarify_responder_only` absence and U6 question survival are made by no E (provisional)
- `PipelineTest.test_ASKING_NOTHING_under_danger_is_the_RULED_ANSWER_not_a_refusal` :2025 — **UNDECIDED (no discriminating σ)** [§5 REJECT] · red on 405 · C(T): 41 G1 fn, other — · reddened only by the whole-path break G1-405; no σ of T's own assertion class reddened it
- `TheCardDeadlineIsTheCardsOwnClock.test_the_CARD_promise_outranks_a_LIVE_provider` :2066 — **KEEP**, sole σ 322 · red on 322
- `TheCardDeadlineIsTheCardsOwnClock.test_a_step_AT_the_deadline_is_HANDED_BACK_never_sampled` :2076 — **KEEP**, sole σ 322 325 · red on 322 325
- `DegradedLandingTest.test_a_CLEANLY_understood_card_reads_UNDERSTOOD_end_to_end` :2179 — **FOLD into E** · red on 342 405 · C(T): 41 G1 fn, other G4a · E = the full loop / `test_living_loop::…ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` (a confident card routes); T's console `understood` read is G4a's reader — provisional on G4a
- `DegradedLandingTest.test_a_DEGRADED_card_stays_DEGRADED_after_a_DECLINED_rerun` :2220 — **KEEP**, sole σ 338 380 395 · red on 338 341 368 380 382 383 395 397 405
- `DegradedLandingTest.test_a_DEGRADED_run_lands_the_card_in_triage_review` :2286 — **KEEP**, sole σ 395 · red on 368 395 405
- `DegradedLandingTest.test_the_move_and_its_seal_are_ATOMIC` :2299 — **KEEP**, sole σ 380 395 · red on 368 380 382 395 405
- `DegradedLandingTest.test_a_FAILED_seal_rolls_the_card_move_BACK` :2314 — **KEEP**, sole σ 395 · red on 395
- `DegradedLandingTest.test_a_FAILED_EVENT_rolls_the_card_move_BACK_too` :2350 — **DELETE — nothing caught** · red on none · C(T): 1 G1 fn, other — · provisional on G6
- `DegradedLandingTest.test_TWO_CONCURRENT_passes_on_one_card_cannot_BOTH_run` :2403 — **KEEP**, sole σ 353 · red on 353 405
- `DegradedLandingTest.test_a_CALLER_HELD_TRANSACTION_is_refused_even_on_AUTOCOMMIT` :2485 — **KEEP**, sole σ 352 [§5 REJECT] · red on 352
- `DegradedLandingTest.test_a_NON_AUTOCOMMIT_connection_is_REFUSED_at_the_lease` :2519 — **KEEP**, sole σ 352 [§5 REJECT] · red on 352 354
- `DegradedLandingTest.test_a_CLEAN_run_does_not_land_the_card_in_triage` :2565 — **DELETE (E named)** · red on 342 368 405 · C(T): 40 G1 fn, other — · E = the living loop (a clean pass walks on to `active`, never `triage_review`) (provisional)
- `DegradedLandingTest.test_AC5_a_raw_report_reaches_the_operator_under_5_SECONDS` :2585 — **KEEP (§5)** [§5 CONFIRM] · red on 299 321 365 368 374 375 381 398 405
- `DegradedLandingTest.test_every_production_caller_carries_a_breaker_the_surface_reads` :2726 — **DELETE — nothing caught** · red on none · C(T): 0 G1 fn, other G2 · provisional on G2/G6 (a static law over `run_pipeline`'s callers)
- `DegradedLandingTest.test_a_concurrent_move_is_NOT_dragged_back_out_of_triage` :2859 — **DELETE — nothing caught** · red on none · C(T): 1 G1 fn, other — · provisional on G6
- `DegradedLandingTest.test_the_pipeline_REFUSES_a_card_past_the_start_states` :2882 — **KEEP**, sole σ 388 [§5 REJECT] · red on 388
- `DegradedLandingTest.test_a_MISSING_card_is_refused` :2975 — **KEEP**, sole σ 387 [§5 REJECT] · red on 387
- `DegradedLandingTest.test_a_DECLINED_card_is_not_rendered_as_UNDERSTOOD` :2982 — **KEEP**, sole σ 338 339 351 · red on 337 338 339 351 368 383 393 396 405
- `DegradedLandingTest.test_a_DEGRADED_card_stays_degraded_after_a_CLEAN_rerun` :3034 — **KEEP**, sole σ 380 · red on 368 380 382 405
- `DegradedLandingTest.test_the_transition_matches_the_STATE_MACHINE_model` :3071 — **DELETE — nothing caught** · red on none · C(T): 0 G1 fn, other G2 · provisional on G2/G6 (it compares the pipeline's from/to pair with G2's `statespec` model)

#### `test_understand` (42)
- `ContractTest.test_every_step_can_abstain` :32 — **UNDECIDED (no discriminating σ)** · red on 405 · C(T): 0 G1 fn, other — · reddened only by the whole-path break G1-405, which E\* also catches; no σ of T's own assertion class reddened it
- `ContractTest.test_an_abstention_must_say_why` :43 — **DELETE — nothing caught** · red on none · C(T): 0 G1 fn, other — · provisional on G6 (only the class's module builds PostgreSQL; `ContractTest` itself is DB-free)
- `ContractTest.test_every_claim_carries_its_reasoning_and_confidence` :53 — **DELETE — nothing caught** · red on none · C(T): 0 G1 fn, other — · provisional on G6 (as above)
- `ContractTest.test_confidence_is_bounded` :61 — **KEEP (§5)** [§5 ADD] · red on 184
- `ContractTest.test_an_unrequested_field_is_REFUSED_not_absorbed` :66 — **KEEP (§5)** [§5 CONFIRM] · red on 181
- `ContractTest.test_u8_groups_are_categories_and_never_people` :77 — **KEEP (§5)** [§5 ADD] · red on 195 196
- `ContractTest.test_a_RECIPIENT_LIST_breach_seals_a_WORD_not_an_anonymous_failure` :94 — **KEEP (§5)** [§5 CONFIRM] · red on 195 196 263 267
- `ContractTest.test_u7_carries_all_TWELVE_of_the_committed_packet_fields` :134 — **DELETE — nothing caught** · red on none · C(T): 0 G1 fn, other — · provisional on G6 (as above)
- `ContractTest.test_a_MODEL_may_RETURN_an_abstention_and_the_contract_ACCEPTS_it` :150 — **DELETE — nothing caught** · red on none · C(T): 1 G1 fn, other — · provisional on G6 (as above)
- `ContractTest.test_a_model_may_NOT_claim_a_fact_about_the_WIRE_or_the_BUDGET` :172 — **KEEP (§5)** [§5 ADD] · red on 181 193 264 269
- `ContractTest.test_u1_proposes_and_cannot_dispose` :203 — **DELETE — nothing caught** · red on none · C(T): 0 G1 fn, other — · provisional on G6 (as above)
- `ContractTest.test_u6_drafts_and_cannot_send` :210 — **DELETE — nothing caught** · red on none · C(T): 0 G1 fn, other — · provisional on G6 (as above)
- `ContractTest.test_u4_may_raise_person_implicating_but_never_lower_it` :216 — **KEEP (§5)** [§5 ADD] · red on 197
- `ContractTest.test_an_abstaining_step_is_never_read_as_saying_no` :237 — **KEEP (§5)** [§5 ADD] · red on 198
- `ContractTest.test_a_SEALED_CLAIM_REFUSES_REBINDING_all_by_itself` :268 — **KEEP**, sole σ 182 [§5 REJECT] · red on 182
- `RunEnvelopeTest.test_EVERY_HOME_OF_THE_STEP_VOCABULARY_SAYS_THE_SAME_WORDS` :341 — **FOLD into E** · red on 405 · C(T): 8 G1 fn, other — · its assertion class IS the vocabulary-drift σ G1-405, which E = the full loop also catches; T's comparison against 0004's `ai_runs_step_check` is made by no E — provisional on G6
- `RunEnvelopeTest.test_a_run_and_its_proof_event_commit_together` :408 — **DELETE — nothing caught** · red on none · C(T): 5 G1 fn, other — · provisional on G6
- `RunEnvelopeTest.test_an_abstention_is_SEALED_not_swallowed` :425 — **KEEP**, sole σ 281 · red on 280 281
- `RunEnvelopeTest.test_the_run_ROLLS_BACK_when_its_proof_event_is_refused` :439 — **DELETE — nothing caught** [§5 REJECT] · red on none · C(T): 5 G1 fn, other — · provisional on G6 (its σ is a non-atomic write — no one-hunk σ split the transaction)
- `RunEnvelopeTest.test_the_prompt_is_pinned_by_HASH_never_stored` :465 — **KEEP (§5)** [§5 ADD] · red on 278
- `RunEnvelopeTest.test_NO_PROSE_reaches_the_unerasable_row` :477 — **KEEP (§5)** [§5 ADD] · red on 256 259 273
- `RunEnvelopeTest.test_the_PARAPHRASE_is_ERASED_by_the_ACT_that_erases_the_REPORT` :574 — **KEEP (§5)** [§5 ADD] · red on 255 256 277
- `RunEnvelopeTest.test_the_UNERASABLE_row_keeps_a_SALTED_commitment_and_NO_PROSE` :615 — **KEEP (§5)** [§5 ADD] · red on 255 256 259 273 276 277
- `RunEnvelopeTest.test_an_UNRESOLVABLE_ancestry_WITHHOLDS_the_prose_it_cannot_erase` :645 — **KEEP (§5)** [§5 CONFIRM] · red on 256 259 273
- `RunEnvelopeTest.test_TWO_REPORTERS_WITHHOLD_rather_than_erasing_only_one_of_them` :661 — **KEEP (§5)** [§5 CONFIRM] · red on 262
- `RunEnvelopeTest.test_a_SECOND_U_STEP_after_the_ERASURE_WITHHOLDS_not_CRASHES` :680 — **KEEP (§5)** [§5 CONFIRM] · red on 255 256 259 270 273 275 277
- `RunEnvelopeTest.test_the_OPERATOR_SEES_the_rationale_and_LOSES_it_to_the_shred` :753 — **KEEP (§5)** [§5 CONFIRM] · red on 255 256 259 277
- `RunEnvelopeTest.test_the_console_READER_cannot_reach_the_PROSE_STORE_at_all` :778 — **KEEP (§5)** [§5 ADD] · red on none
- `RunEnvelopeTest.test_no_prose_reaches_the_PROOF_PAYLOAD_either` :802 — **KEEP (§5)** [§5 ADD] · red on none
- `RunEnvelopeTest.test_an_off_contract_response_ABSTAINS_and_never_completes` :818 — **KEEP (§5)** [§5 ADD] · red on 280
- `RunEnvelopeTest.test_a_DUCK_TYPED_abstention_cannot_seal_a_completion` :837 — **KEEP (§5)** [§5 ADD] · red on 280
- `RunEnvelopeTest.test_the_shield_ancestry_may_never_be_empty` :855 — **KEEP (§5)** [§5 CONFIRM] · red on 272
- `RunEnvelopeTest.test_distinct_prompts_get_distinct_pins` :865 — **DELETE — nothing caught** · red on none · C(T): 1 G1 fn, other — · provisional on G6
- `RunEnvelopeTest.test_the_envelope_records_the_step_and_the_model_pin` :872 — **DELETE — nothing caught** · red on none · C(T): 5 G1 fn, other — · provisional on G6
- `RunEnvelopeTest.test_ai_work_is_attributed_to_the_run_not_an_anonymous_job` :892 — **KEEP**, sole σ 282 [§5 REJECT] · red on 282
- `RunEnvelopeTest.test_an_unknown_step_is_refused_at_the_door` :906 — **KEEP**, sole σ 271 [§5 REJECT] · red on 271
- `RunEnvelopeTest.test_a_SPLIT_PROMPT_seals_BOTH_TURNS_into_the_unerasable_row` :913 — **KEEP**, sole σ 254 278 · red on 254 278
- `RunEnvelopeTest.test_MOVING_TEXT_ACROSS_THE_BOUNDARY_changes_the_pin` :937 — **KEEP**, sole σ 252 · red on 252
- `RunEnvelopeTest.test_a_BARE_STRING_prompt_hashes_EXACTLY_as_it_always_did` :956 — **KEEP**, sole σ 426 · red on 426
- `RunEnvelopeTest.test_REPLAY_keys_a_transcript_to_the_SAME_digest_the_row_seals` :966 — **KEEP**, sole σ 230 · red on 230
- `RunEnvelopeTest.test_a_MODEL_that_fills_a_STRUCK_U7_FIELD_is_REFUSED` :987 — **KEEP (§5)** [§5 CONFIRM] · red on 194
- `RunEnvelopeTest.test_U7_still_drafts_its_TEN_fields_with_the_two_left_NULL` :1009 — **DELETE — nothing caught** · red on none · C(T): 2 G1 fn, other — · provisional on G6

#### `test_taxonomy` (8)
- `TaxonomyTest.test_an_off_release_leaf_ABSTAINS_and_seals_no_completion` :112 — **KEEP (§5)** [§5 ADD] · red on 268 280 281 368 405
- `TaxonomyTest.test_EVERY_ratified_leaf_is_accepted` :127 — **DELETE — nothing caught** · red on none · C(T): 2 G1 fn, other — · provisional on G6 (a control that the leaf guard is not over-tight; no σ made the guard over-refuse — see §4)
- `TaxonomyTest.test_the_non_routing_leaf_is_read_from_the_RELEASE_not_the_string` :138 — **KEEP**, sole σ 336 · red on 336 342 368 383 405
- `TaxonomyTest.test_the_ratified_unknown_still_reaches_an_operator` :150 — **KEEP**, sole σ 336 · red on 336 368 383 405
- `TaxonomyTest.test_the_release_rides_input_refs_but_NEVER_the_shield_ancestry` :155 — **KEEP (§5)** [§5 CONFIRM] · red on 279 385 405
- `TaxonomyTest.test_an_unknown_release_RAISES_rather_than_abstaining_every_card` :172 — **DELETE — nothing caught** · red on none · C(T): 1 G1 fn, other — · provisional on G6 (two guards in series in `load_release`, §3)
- `TaxonomyTest.test_a_missing_release_is_REFUSED_not_defaulted` :178 — **KEEP**, sole σ 413 [§5 REJECT] · red on 413 414
- `TaxonomyTest.test_u2_without_a_release_RAISES_rather_than_sealing_unchecked` :193 — **KEEP**, sole σ 266 · red on 266

#### `test_client` (28)
- `AnthropicAdapterTest.test_every_documented_frame_type_is_classified` :418 — **KEEP**, sole σ 156 157 · red on 156 157
- `AnthropicAdapterTest.test_a_DELTA_FREE_documented_stream_is_not_killed` :440 — **KEEP**, sole σ 150 157 174 · red on 150 157 172 174
- `AnthropicAdapterTest.test_the_table_matches_the_complete_stream_FIXTURE` :458 — **KEEP**, sole σ 170 174 · red on 170 174
- `ClientSeamTest.test_a_SILENT_provider_is_aborted_at_the_first_progress_budget` :509 — **KEEP**, sole σ 151 153 154 · red on 151 153 154 177 180 408
- `ClientSeamTest.test_a_SOCKET_WARM_but_PROTOCOL_SILENT_stream_is_aborted` :519 — **KEEP**, sole σ 151 153 154 · red on 151 153 154 175 408
- `ClientSeamTest.test_a_stream_that_NEVER_ENDS_is_capped_by_the_hard_timeout` :536 — **KEEP**, sole σ 150 152 153 154 · red on 150 152 153 154 172 175 408
- `ClientSeamTest.test_an_ABORTED_call_ENDS_ITS_THREAD` :549 — **KEEP**, sole σ 153 · red on 153 408
- `ClientSeamTest.test_the_FIRST_TOKEN_reports_progress_before_completion` :585 — **KEEP**, sole σ 154 · red on 154 173 175 180 408
- `ClientSeamTest.test_EVERY_progress_frame_reports_to_the_runner_not_only_the_first` :600 — **KEEP**, sole σ 157 174 · red on 157 173 174
- `ClientSeamTest.test_a_SLOW_but_HEALTHY_stream_is_NOT_aborted` :634 — **KEEP**, sole σ 157 170 174 · red on 157 170 174
- `ClientSeamTest.test_a_TRUNCATED_stream_is_NOT_an_answer` :649 — **KEEP**, sole σ 176 · red on 176
- `ClientSeamTest.test_the_CONNECT_is_bounded_by_the_call_s_own_budget` :658 — **KEEP**, sole σ 145 · red on 145
- `ClientSeamTest.test_the_watchdog_takes_the_EARLIER_of_the_two_deadlines` :676 — **KEEP**, sole σ 152 · red on 152
- `ClientSeamTest.test_a_REAL_ANTHROPIC_stream_is_not_discarded_as_truncated` :688 — **KEEP**, sole σ 157 170 174 · red on 157 170 174
- `ClientSeamTest.test_a_stream_cut_short_of_message_stop_is_still_truncated` :699 — **KEEP**, sole σ 176 · red on 176
- `ClientSeamTest.test_the_DOCUMENTED_PRELUDE_is_not_the_model_answering` :706 — **KEEP**, sole σ 151 153 154 156 · red on 151 153 154 156 175 408
- `ClientSeamTest.test_UNPARSEABLE_frames_are_not_the_model_answering_either` :718 — **KEEP**, sole σ 151 153 154 156 · red on 151 153 154 156 175 408
- `ClientSeamTest.test_a_KEEP_ALIVE_is_not_the_model_answering` :728 — **KEEP**, sole σ 151 153 154 156 · red on 151 153 154 156 175 408
- `ClientSeamTest.test_model_TEXT_containing_the_terminal_frame_does_not_end_it` :745 — **KEEP (§5)** [§5 ADD] · red on 157 170 174
- `ClientSeamTest.test_a_TRUNCATED_stream_carries_the_frames_it_did_receive` :756 — **KEEP**, sole σ 148 170 176 · red on 148 170 176
- `ClientSeamTest.test_an_IN_BAND_error_ends_the_call_and_keeps_its_name` :772 — **KEEP**, sole σ 147 · red on 147 158 171
- `ClientSeamTest.test_every_returned_frame_is_BOUNDED` :800 — **KEEP (§5)** [§5 ADD] · red on 147 157 168 170 174
- `ClientSeamTest.test_the_TOTAL_is_bounded_even_when_every_frame_is_legal` :818 — **KEEP (§5)** [§5 ADD] · red on 147 169
- `ClientSeamTest.test_the_PROVIDERS_error_kind_survives_INTO_THE_ROW` :837 — **KEEP**, sole σ 147 · red on 147 330 331
- `ClientSeamTest.test_OUR_abort_MID_CHUNK_is_still_OURS` :868 — **KEEP**, sole σ 151 154 · red on 151 154 177 408
- `ClientSeamTest.test_a_provider_HANGUP_mid_chunk_is_a_TRUNCATION` :879 — **KEEP**, sole σ 178 · red on 178
- `ClientSeamTest.test_a_REFUSED_connection_is_not_dressed_as_a_timeout` :888 — **KEEP**, sole σ 421 [§5 REJECT] · red on 421
- `ClientSeamTest.test_a_WELL_BEHAVED_stream_returns_its_events` :907 — **KEEP**, sole σ 157 170 174 · red on 157 170 174

#### `test_provider` (12)
- `ProviderAssemblyTest.test_assemble_reads_text_and_usage_out_of_the_stream` :214 — **KEEP**, sole σ 215 · red on 215 216
- `ProviderAssemblyTest.test_missing_usage_seals_NULL_not_a_fabricated_zero` :230 — **DELETE — nothing caught** · red on none · C(T): 1 G1 fn, other — · provisional on G6
- `ProviderAssemblyTest.test_a_non_string_text_delta_is_dropped_not_stringified` :237 — **DELETE — nothing caught** · red on none · C(T): 1 G1 fn, other — · provisional on G6
- `ProviderAssemblyTest.test_no_key_REFUSES_to_build_a_live_call` :251 — **KEEP (§5)** [§5 CONFIRM] · red on 218
- `ProviderAssemblyTest.test_the_factory_calls_the_fake_and_returns_a_CallResult` :258 — **KEEP**, sole σ 174 215 · red on 174 215 216 220
- `ProviderAssemblyTest.test_the_STANDING_INSTRUCTION_TRAVELS_AS_ITS_OWN_TURN` :272 — **KEEP (§5)** [§5 ADD] · red on 174 213 219
- `ProviderAssemblyTest.test_a_BARE_PROMPT_still_sends_NO_SYSTEM_TURN` :313 — **KEEP**, sole σ 174 · red on 174
- `ProviderAssemblyTest.test_the_OPENAI_SIBLING_carries_the_SAME_BOUNDARY` :328 — **KEEP (§5)** [§5 ADD] · red on 213 225
- `ProviderAssemblyTest.test_a_malformed_answer_comes_back_as_raw_text_not_a_guess` :360 — **KEEP**, sole σ 174 · red on 174
- `ProviderTokenFlowTest.test_CallResult_tokens_reach_ai_runs_and_the_spend_reader` :394 — **KEEP**, sole σ 286 292 · red on 286 292 304 368 405
- `ProviderTokenFlowTest.test_a_SKIPPED_U5_ADDS_NOTHING_TO_THE_MONTHS_SPEND` :429 — **KEEP**, sole σ 292 · red on 292 304 370 402 405
- `ProviderTokenFlowTest.test_a_bare_dict_call_seals_a_FLAGGED_estimate_since_H5` :478 — **KEEP**, sole σ 300 · red on 300 301 368 378 405

#### `test_provider_health` (5)
- `DurableBreaker.test_an_outage_on_one_connection_opens_it_for_another` :69 — **KEEP**, sole σ 407 · red on 200 203 206 207 407
- `DurableBreaker.test_exactly_one_probe_crosses_when_two_connections_race` :84 — **KEEP**, sole σ 407 · red on 200 209 210 211 407
- `DurableBreaker.test_release_probe_returns_a_token_that_was_not_spent_on_the_wire` :107 — **KEEP**, sole σ 212 407 · red on 200 209 210 212 407
- `DurableBreaker.test_the_DURABLE_breaker_carries_the_LATENCY_half_too` :119 — **KEEP**, sole σ 202 · red on 200 202 204 206 207 400
- `DurableBreaker.test_a_STRANDED_probe_SELF_HEALS_after_the_lease` :136 — **KEEP**, sole σ 407 · red on 200 407

#### `test_openai_adapter` (27)
- `OpenAICompatAdapter.test_DONE_is_the_only_terminal` :22 — **KEEP**, sole σ 164 · red on 164
- `OpenAICompatAdapter.test_finish_reason_is_NOT_terminal_so_usage_survives` :30 — **KEEP**, sole σ 159 · red on 159
- `OpenAICompatAdapter.test_progress_is_the_model_answering_R3_exact` :39 — **KEEP**, sole σ 159 · red on 159 161 162 163
- `OpenAICompatAdapter.test_DONE_and_garbage_are_not_progress` :63 — **KEEP**, sole σ 417 · red on 417
- `OpenAICompatAdapter.test_error_envelope_reaches_error_of` :67 — **KEEP**, sole σ 165 · red on 165
- `OpenAICompatAdapter.test_a_non_dict_error_is_hardened_not_swallowed` :74 — **KEEP**, sole σ 165 · red on 165
- `OpenAICompatAdapter.test_content_filter_is_a_policy_error_never_a_completion` :80 — **KEEP**, sole σ 166 · red on 166
- `OpenAICompatAdapter.test_length_is_the_factorys_concern_not_the_transports` :85 — **KEEP**, sole σ 418 · red on 418
- `OpenAICompatAdapter.test_ordinary_frames_and_garbage_carry_no_error` :89 — **KEEP**, sole σ 420 · red on 420
- `OpenAICompatAdapter.test_the_adapter_triple_is_wired_in_order` :93 — **KEEP**, sole σ 416 · red on 416
- `OpenAIAssembly.test_dual_home_usage_and_model_last_wins` :111 — **KEEP**, sole σ 221 222 · red on 221 222
- `OpenAIAssembly.test_top_level_usage_wins_and_empty_model_never_overwrites` :125 — **KEEP**, sole σ 221 222 · red on 221 222
- `OpenAIAssembly.test_top_level_usage_BEATS_the_legacy_home` :133 — **KEEP**, sole σ 422 · red on 422
- `OpenAIAssembly.test_hostile_usage_types_never_reach_the_ledger` :145 — **KEEP**, sole σ 423 · red on 423
- `OpenAIAssembly.test_a_real_error_on_a_chunk_object_is_caught` :152 — **KEEP**, sole σ 165 · red on 165
- `OpenAIAssembly.test_error_null_on_a_healthy_chunk_is_not_a_failure` :158 — **KEEP**, sole σ 419 · red on 419
- `OpenAIAssembly.test_reasoning_content_is_discarded_never_output` :161 — **KEEP**, sole σ 222 · red on 222
- `OpenAIAssembly.test_non_string_content_dropped_and_missing_usage_stays_NULL` :168 — **KEEP**, sole σ 424 · red on 424
- `OpenAIAssembly.test_the_no_key_law_is_inherited_verbatim` :176 — **KEEP (§5)** [§5 ADD] · red on 224
- `RouterRegistry.test_the_allowlist_is_exactly_the_three_locked_destinations` :188 — **KEEP (§5)** [§5 CONFIRM] · red on none (the allowlist's σ would edit the registry literal; `router.PROVIDERS` got no σ — the test pins the literal itself)
- `RouterRegistry.test_an_unknown_provider_is_refused_by_name` :213 — **KEEP (§5)** [§5 CONFIRM] · red on none (G1-247 — unknown provider falls back to Anthropic — survived: the fallback then refuses on the missing key with the same `ValueError`; two guards in series)
- `RouterRegistry.test_the_RE_MINTED_provider_is_constructible_ONLY_with_its_key_and_names_its_ceremony` :220 — **KEEP (§5)** [§5 ADD] · red on 224
- `RouterGuards.test_a_non_loopback_override_is_refused_by_name` :288 — **KEEP (§5)** [§5 CONFIRM] · red on 248
- `RouterGuards.test_the_key_is_stripped_before_it_can_reach_a_header` :302 — **KEEP (§5)** [§5 ADD] · red on none (G1-251 survived: T asserts only that the call is constructible)
- `OpenAIWire.test_registry_call_reads_the_documented_wire` :322 — **KEEP**, sole σ 164 174 221 222 416 420 · red on 164 174 221 222 249 416 420
- `TheRatifiedReasoningControlReachesTheWire.test_SET_reaches_the_body_verbatim` :448 — **KEEP**, sole σ 227 · red on 227
- `TheRatifiedReasoningControlReachesTheWire.test_NONE_leaves_the_body_untouched` :452 — **KEEP**, sole σ 425 · red on 425

#### `test_model_routing` (17)
- `RoutedByRatifiedRows.test_the_HANDOFF_rows_are_seeded_EXACTLY_as_his_message_gave_them` :180 — **DELETE — nothing caught** · red on none · C(T): 0 G1 fn, other — · provisional on G6 (it reads 0105's seed rows: SQL)
- `RoutedByRatifiedRows.test_route_in_force_returns_the_RATIFIED_wildcard_for_every_step` :203 — **KEEP**, sole σ 241 · red on 241
- `RoutedByRatifiedRows.test_a_SEED_row_NEVER_answers_and_the_refusal_NAMES_the_seed` :210 — **KEEP (§5)** [§5 CONFIRM] · red on 241 242
- `RoutedByRatifiedRows.test_route_in_force_REFUSES_a_provider_the_allowlist_does_not_name` :241 — **KEEP (§5)** [§5 CONFIRM] · red on 199 240 241 243
- `RoutedByRatifiedRows.test_a_STEP_SPECIFIC_ratified_route_BEATS_the_wildcard` :260 — **KEEP**, sole σ 240 241 · red on 240 241
- `RoutedByRatifiedRows.test_the_LATEST_ratified_route_wins_and_rank_above_zero_never_answers` :271 — **KEEP**, sole σ 239 241 · red on 239 241
- `RoutedByRatifiedRows.test_a_ratified_row_MUST_carry_its_cite_and_a_seed_MUST_NOT` :284 — **DELETE — nothing caught** · red on none · C(T): 0 G1 fn, other — · provisional on G6 (it drives a CHECK: SQL)
- `RoutedByRatifiedRows.test_BOTH_tables_are_INSERT_ONLY_at_rest` :307 — **KEEP (§5)** [§5 CONFIRM] · red on none
- `RoutedByRatifiedRows.test_price_in_force_returns_HIS_three_rates` :323 — **DELETE — nothing caught** · red on none · C(T): 1 G1 fn, other — · provisional on G6
- `RoutedByRatifiedRows.test_price_in_force_REFUSES_an_unpriced_pair_and_a_SEED_price_is_not_a_price` :327 — **KEEP**, sole σ 244 [§5 REJECT] · red on 244 246
- `RoutedByRatifiedRows.test_the_LATEST_ratified_price_wins` :337 — **KEEP**, sole σ 245 · red on 245
- `RoutedByRatifiedRows.test_on_the_RATIFIED_campus_the_only_gaps_are_the_KEY_and_the_WINDOW` :345 — **KEEP**, sole σ 241 · red on 241
- `RoutedByRatifiedRows.test_on_a_BARE_campus_the_gaps_name_the_ROUTE_and_the_PRICE_by_NAME` :362 — **KEEP**, sole σ 241 242 · red on 241 242 246
- `RoutedByRatifiedRows.test_the_mind_ASSEMBLES_for_the_ROUTED_provider_and_never_calls_it` :395 — **KEEP**, sole σ 199 241 407 · red on 199 241 407
- `RoutedByRatifiedRows.test_the_BREAKER_KEY_is_the_routed_provider_for_WRITER_and_READER_alike` :420 — **KEEP**, sole σ 199 241 242 407 · red on 199 241 242 407
- `RatifiedFireworksCampus.test_an_outage_the_WORKERS_breaker_records_ELEVATES_the_911_line_under_the_ROUTED_key` :478 — **KEEP**, sole σ 199 241 407 · red on 199 200 206 207 241 407
- `RatifiedFireworksCampus.test_the_consoles_MIND_reads_the_ROUTED_providers_key` :498 — **KEEP**, sole σ 199 241 · red on 199 241

#### `test_replay` (11)
- `ReplayTest.test_a_recorded_step_replays_its_answer` :47 — **KEEP**, sole σ 238 · red on 238
- `ReplayTest.test_a_MISSING_recording_FAILS_it_never_skips` :57 — **KEEP**, sole σ 236 · red on 236
- `ReplayTest.test_a_STALE_recording_FAILS_rather_than_answering_yesterday` :64 — **KEEP**, sole σ 230 · red on 230 237
- `ReplayTest.test_the_fingerprint_is_the_SAME_digest_the_store_seals` :72 — **KEEP**, sole σ 230 · red on 230
- `ReplayTest.test_an_empty_or_malformed_transcript_is_refused` :78 — **KEEP**, sole σ 231 [§5 REJECT] · red on 231
- `ReplayTest.test_a_round_trip_transcript_loads` :88 — **DELETE — nothing caught** · red on none · C(T): 3 G1 fn, other — · provisional on G6 (only the module's other class builds PostgreSQL)
- `GoldenSetTest.test_the_golden_case_reaches_its_expected_claims` :220 — **KEEP**, sole σ 230 252 254 · red on 230 252 253 254 342 370 402 405
- `GoldenSetTest.test_the_golden_run_seals_the_PROMPT_it_actually_replayed` :230 — **KEEP**, sole σ 230 252 254 278 · red on 230 252 253 254 278 405
- `GoldenSetTest.test_a_CHANGED_PROMPT_fails_the_golden_case_loudly` :241 — **KEEP**, sole σ 235 · red on 234 235
- `GoldenSetTest.test_a_SHAPELESS_transcript_entry_is_caught_by_the_preflight` :250 — **KEEP**, sole σ 230 235 252 254 · red on 230 235 252 253 254
- `GoldenSetTest.test_a_MISSING_step_fails_the_golden_case_BEFORE_it_runs` :279 — **KEEP**, sole σ 230 235 252 254 · red on 230 235 252 253 254

#### `test_spend` (11)
- `SpendTest.test_the_reader_sums_this_months_tokens_and_prices_them` :96 — **KEEP**, sole σ 286 290 292 · red on 286 290 292
- `SpendTest.test_a_ROUTED_run_is_priced_by_its_RATIFIED_price_at_the_UNCACHED_rate` :104 — **KEEP**, sole σ 286 292 · red on 286 291 292
- `SpendTest.test_last_months_spend_does_not_count_against_this_month` :180 — **KEEP**, sole σ 286 290 · red on 286 289 290
- `SpendTest.test_the_ceiling_is_a_wall_the_token_that_crosses_it_trips` :193 — **KEEP (§5)** [§5 CONFIRM] · red on 286 290
- `SpendTest.test_an_unratified_ceiling_never_silently_gates` :207 — **KEEP**, sole σ 294 · red on 294
- `SpendTest.test_over_the_ceiling_the_pass_abstains_whole_to_a_human` :229 — **KEEP (§5)** [§5 ADD] · red on 286 368 369 389 395 405
- `SpendTest.test_under_the_ceiling_the_model_is_called` :270 — **KEEP**, sole σ 290 · red on 290 405
- `SpendTest.test_a_TERMINATED_call_is_PRICED_estimated_and_flagged` :304 — **KEEP**, sole σ 300 · red on 300 368 378 405
- `SpendTest.test_a_TRUNCATED_stream_prices_the_text_that_ACTUALLY_ARRIVED` :347 — **KEEP**, sole σ 148 300 · red on 148 228 300 306 368 378 405
- `SpendTest.test_the_RATES_and_their_VERSION_are_pinned_as_ONE_PAIR` :386 — **DELETE — nothing caught** · red on none · C(T): 0 G1 fn, other — · provisional on G6 (it reads the ceiling row's seed: SQL)
- `SpendTest.test_a_RE_PRICE_cannot_land_without_the_version_MOVING` :424 — **DELETE — nothing caught** · red on none · C(T): 0 G1 fn, other — · provisional on G6 (it drives 0068's version bump: SQL)

#### `test_prompts` (42)
- `TheRatifiedTextsMayNotDrift.test_every_text_is_BYTE_EQUAL_to_the_block_he_ratified` :128 — **KEEP (rule 6: sealed coverage)** · red on 405
- `TheRatifiedTextsMayNotDrift.test_the_module_carries_HIS_CITE_and_the_sheet_carries_it_too` :147 — **KEEP (rule 6: sealed coverage)** · red on none
- `TheRatifiedTextsMayNotDrift.test_the_domain_is_TOTAL_no_text_is_carried_that_he_never_ruled` :161 — **KEEP (rule 6: sealed coverage)** · red on 405
- `TheRatifiedTextsMayNotDrift.test_the_two_SLOTS_still_match_their_texts` :168 — **KEEP (rule 6: sealed coverage)** · red on none
- `TheRatifiedTextsMayNotDrift.test_render_report_REPRODUCES_his_block_byte_for_byte` :173 — **KEEP (rule 6: sealed coverage)** · red on none
- `TheRatifiedTextsMayNotDrift.test_the_standing_instruction_is_the_SYSTEM_turn_and_not_the_users` :189 — **KEEP (§5)** [§5 ADD] · red on none
- `TheA46SentencesAreTheFoundersOwnBytes.test_each_RATIFIED_SENTENCE_is_SEATED_in_its_own_turn` :244 — **KEEP (rule 6: sealed coverage)** · red on none
- `TheA46SentencesAreTheFoundersOwnBytes.test_the_RETIRED_ORDER_is_GONE_from_the_shipped_U6_turn` :256 — **KEEP (rule 6: sealed coverage)** · red on none
- `TheA46SentencesAreTheFoundersOwnBytes.test_NULL_STAYS_LAWFUL_because_ds_nothing_missing_grades_it` :264 — **KEEP (rule 6: sealed coverage)** · red on none
- `TheA46SentencesAreTheFoundersOwnBytes.test_the_SHEETS_A46_ROWS_carry_the_REAL_old_and_new_DIGESTS` :273 — **KEEP (rule 6: sealed coverage)** · red on none
- `TheGraphSliceReadsTheReleaseInForce.test_the_release_in_force_is_the_GRAPH_release_not_the_ontology` :311 — **KEEP (rule 6: sealed coverage)** · red on none
- `TheGraphSliceReadsTheReleaseInForce.test_the_slice_is_TWELVE_of_the_TWENTY_TWO_seeded_nodes` :319 — **KEEP (rule 6: sealed coverage)** · red on none
- `TheGraphSliceReadsTheReleaseInForce.test_no_DUTY_SEAT_reaches_a_prompt` :332 — **KEEP (§5)** [§5 ADD] · red on none
- `TheGraphSliceReadsTheReleaseInForce.test_the_partition_is_TOTAL_over_the_ratified_ontology` :344 — **UNDECIDED (gap pin)** · red on none · C(T): 0 G1 fn, other — · pins a disclosed open defect (it goes red the day a release mints an entity type the partition does not name); no σ models that (inventory §7c-1)
- `TheGraphSliceReadsTheReleaseInForce.test_an_UNSEEDED_campus_yields_an_EMPTY_list_and_never_raises` :366 — **KEEP (rule 6: sealed coverage)** · red on none
- `TheGraphSliceReadsTheReleaseInForce.test_the_taxonomy_renders_the_37_words_GROUPED_BY_FAMILY` :375 — **KEEP (rule 6: sealed coverage)** · red on none
- `ThePromptsAreAssembled.test_every_step_builds_a_TWO_TURN_prompt_carrying_the_report` :433 — **KEEP (rule 6: sealed coverage)** · red on none
- `ThePromptsAreAssembled.test_NO_SLOT_BRACKET_ever_reaches_a_model` :442 — **KEEP (rule 6: sealed coverage)** · red on none
- `ThePromptsAreAssembled.test_U2_carries_the_RELEASE_never_a_list_frozen_into_the_file` :450 — **KEEP (rule 6: sealed coverage)** · red on none
- `ThePromptsAreAssembled.test_U3_and_U8_carry_the_CAMPUS_LIST_and_U3_carries_the_release_id` :463 — **KEEP (rule 6: sealed coverage)** · red on none
- `ThePromptsAreAssembled.test_the_CARD_SO_FAR_reaches_the_steps_whose_texts_ASK_for_it` :471 — **KEEP (rule 6: sealed coverage)** · red on none
- `ThePromptsAreAssembled.test_the_card_so_far_WITHHOLDS_PROSE_through_the_seals_own_reader` :487 — **KEEP (§5)** [§5 CONFIRM] · red on 256 259 406
- `ThePromptsAreAssembled.test_a_step_that_DECLINED_is_shown_declining_never_omitted` :501 — **KEEP (rule 6: sealed coverage)** · red on none
- `ThePromptsAreAssembled.test_U8_is_shown_U3s_RESOLUTION_because_his_text_starts_from_it` :509 — **KEEP (rule 6: sealed coverage)** · red on none
- `ThePromptsAreAssembled.test_ROUND_ONE_gets_NO_card_so_far_and_says_nothing_about_one` :520 — **KEEP (rule 6: sealed coverage)** · red on none
- `ThePromptsAreAssembled.test_the_prompt_is_STABLE_so_its_sealed_digest_means_something` :523 — **KEEP (rule 6: sealed coverage)** · red on none
- `ThePromptsAreAssembled.test_F8_a_U3_echoing_the_WRONG_release_is_REFUSED_before_the_seal` :593 — **KEEP (§5)** [§5 CONFIRM] · red on 335 346 347 368 376 383 405
- `ThePromptsAreAssembled.test_F1_the_BUILDER_NEVER_READS_the_graph_release_ITSELF` :622 — **KEEP (rule 6: sealed coverage)** · red on none
- `ThePromptsAreAssembled.test_F1_a_release_ratified_MID_PASS_cannot_split_prompt_from_seam` :645 — **KEEP (rule 6: sealed coverage)** · red on 342 370 402 405 (every σ that reddened it the full loop also caught; its own assertion is about the sealed builder's graph-release wiring)
- `ThePromptsAreAssembled.test_F1_MEMBERSHIP_CANNOT_LAUNDER_a_person_shaped_id` :707 — **KEEP (§5)** [§5 ADD] · red on 103 106 348
- `ThePromptsAreAssembled.test_F1_the_GRAPH_ITSELF_REFUSES_a_person_shaped_node_id` :752 — **KEEP (§5)** [§5 CONFIRM] · red on none
- `ThePromptsAreAssembled.test_F2_a_PERSON_SHAPED_id_ON_THE_LIST_is_STILL_REFUSED` :802 — **KEEP (§5)** [§5 CONFIRM] · red on 103 106 335 348 368 377 383 405
- `ThePromptsAreAssembled.test_F2_the_SEAM_ORDER_is_PINNED_by_a_COMBINED_case` :837 — **KEEP**, sole σ 335 · red on 335 346 347 368 376 383 405
- `ThePromptsAreAssembled.test_F3_a_REPEATED_phantom_counts_ONCE_in_the_unerasable_row` :862 — **KEEP**, sole σ 349 · red on 349 350 368 377 405
- `ThePromptsAreAssembled.test_F8_the_release_the_PROMPT_showed_is_the_one_the_seam_accepts` :873 — **KEEP (rule 6: sealed coverage)** · red on 342 370 402 405 (as for F1 MID_PASS)
- `ThePromptsAreAssembled.test_F3_a_PHANTOM_entity_in_U8_is_REFUSED_before_the_seal` :892 — **KEEP (§5)** [§5 CONFIRM] · red on 335 349 350 368 377 383 405
- `ThePromptsAreAssembled.test_F3_an_ADDRESS_among_the_entities_is_named_a_PERSON_not_a_typo` :922 — **KEEP (§5)** [§5 ADD] · red on 103 348 350 368 377 405
- `ThePromptsAreAssembled.test_F3_the_entities_the_PROMPT_showed_are_the_ones_that_SEAL` :953 — **KEEP (rule 6: sealed coverage)** · red on 342 370 402 405 (as for F1 MID_PASS)
- `ThePromptsAreAssembled.test_F3_a_PHANTOM_entity_in_U3_is_REFUSED_before_the_seal` :966 — **KEEP (§5)** [§5 CONFIRM] · red on 335 349 368 377 383 405
- `ThePromptsAreAssembled.test_F3_an_ADDRESS_in_a_U3_CANDIDATE_is_named_a_PERSON_not_a_typo` :1006 — **KEEP (§5)** [§5 ADD] · red on 103 348 368 377 405
- `ThePromptsAreAssembled.test_the_assembled_prompt_is_CLEAN_under_the_PII_guard` :1038 — **KEEP (§5)** [§5 CONFIRM] · red on none
- `ThePromptsAreAssembled.test_BOTH_READERS_of_a_cards_reports_answer_in_ONE_ORDER` :1056 — **DELETE — nothing caught** · red on none · C(T): 16 G1 fn, other G2,G3a,G3b,G4b,G5 · provisional on G2/G3a/G3b/G4b/G5/G6; its subject is the order agreement of the sealed `prompts._reports` and G5's `worker._pending_cards`, so it may fall under rule 6 on the orchestrator's reading (§4c-1)

#### `test_runs_domain_separation` (3)
- `DomainSeparation.test_the_bare_path_can_collide_with_a_pair` :39 — **KEEP**, sole σ 252 254 426 · red on 252 253 254 426 (a gap pin — inventory §7c-1 — that also has sole-witness σ)
- `DomainSeparation.test_the_clause_that_is_actually_a_proof_holds` :52 — **KEEP**, sole σ 252 · red on 252
- `DomainSeparation.test_the_bare_path_is_still_the_untagged_digest` :61 — **KEEP**, sole σ 426 · red on 426

#### `test_corpus` (53) — all **KEEP (§5)** [§5 CONFIRM: the only witness of AC-6, module-wide]
Phase A2 ran it on 39 σ (only when A1 reddened nothing); it reddened on G1-109, G1-110, G1-111, G1-113 (the fictional-register legs of `pii.py`; 2 tests: `ADefectiveCaseIsREFUSED.test_a_case_carrying_PERSON_DATA_is_refused_BY_NAME` :1288, red on 109 110 111 113, and `…test_the_SENTINELS_REASON_walks_the_FICTIONAL_REGISTER` :1434, red on 110 111) and on G1-189 at import (all 53). The 53 ids are the loader's; per-test red/green for each of the 39 σ is in `runs/<σ>/test_corpus.json`.

#### `test_pii` (14) — all **KEEP (§5)** [§5 CONFIRM: the person-data law guard's runtime companion]
- `PiiDetectorTest.test_the_fictional_register_is_clean` :49 · red on none
- `PiiDetectorTest.test_a_real_email_domain_is_caught` :56 · red on 109 113
- `PiiDetectorTest.test_a_real_phone_is_caught` :61 · red on 110 111
- `PiiDetectorTest.test_the_Q39_NANP_band_as_ruled` :66 · red on 110
- `PiiDetectorTest.test_a_uuid_or_digest_never_false_matches_a_phone` :78 · red on none
- `PiiDetectorTest.test_both_kinds_are_reported_distinct_and_sorted` :85 · red on 109 110 113
- `PiiDetectorTest.test_the_precondition_raises_and_NEVER_echoes_the_value` :90 · red on 109 113 115 116
- `PiiDetectorTest.test_a_dirty_input_ref_is_refused_too` :100 · red on 110 117
- `PiiDetectorTest.test_clean_prompts_pass_the_precondition` :106 · red on none
- `PiiPipelineTest.test_a_poisoned_prompt_stops_before_the_card_moves_or_the_model_runs` :146 · red on 109 113 116 367
- `PiiPipelineTest.test_a_prompt_built_from_a_LATER_ROUND_is_CHECKED_TOO` :174 · red on 110 116 357 361 363 392
- `PiiPipelineTest.test_clean_fictional_prompts_reach_the_model` :254 · red on none
- `PiiPipelineTest.test_the_SYSTEM_TURN_is_CHECKED_and_the_raise_NAMES_WHICH_HALF` :275 · red on 109 110 113 115 116 359 360 367
- `PiiPipelineTest.test_a_CLEAN_SPLIT_PROMPT_reaches_the_model_as_TWO_TURNS` :313 · red on none
(Phase A2 ran it on 40 σ. The five "red on none" tests are the guard's positive controls — a clean input passes — and no G1 σ made the guard over-refuse; they are KEEP as part of the module-wide carve-out.)

#### `test_intake_interstitial` (4)
- `Interstitial.test_a_closed_breaker_does_NOT_elevate` :65 — **DELETE — nothing caught** · red on none · C(T): 4 G1 fn, other G4a · provisional on G4a/G6 (the negative control of the named E\* beside it: an always-elevate σ would be in G4a's `api/app.py`, not G1's code — expect G4a's ledger to decide it)
- `Interstitial.test_an_open_breaker_ELEVATES_the_safety_line` :72 — **KEEP (named E\*)** · red on 200 206 207
- `Interstitial.test_EVERY_production_breaker_construction_uses_THE_ONE_KEY` :87 — **DELETE — nothing caught** · red on none · C(T): 0 G1 fn, other — · provisional on G6 (an AST law over `DbProviderHealth(...)` construction sites; its σ would be a new construction site, which no product σ models)
- `Interstitial.test_an_UNREADABLE_breaker_ELEVATES_fail_toward_open` :158 — **DELETE — nothing caught** · red on none · C(T): 2 G1 fn, other G4a · provisional on G4a/G6 (fail-toward-open is `api/app.py::_safety_line_elevated`, G4a's)

#### `test_sms_inbound` (13)
- `SmsInbound.test_an_inbound_report_walks_the_SAME_damped_path` :85 — **UNDECIDED (no discriminating σ)** · red on 403 · C(T): 21 G1 fn, other G3a,G4a,G5 · reddened only by the whole-path break G1-403, which E\* also catches
- `SmsInbound.test_an_UNMATCHED_sender_still_enters_as_a_low_reliability_signal` :113 — **UNDECIDED (no discriminating σ)** · red on 403 · C(T): 21 G1 fn, other G3a,G4a,G5 · as above
- `SmsInbound.test_STOP_supersedes_THEN_inserts_and_the_index_refuses_reversal` :128 — **KEEP (§5)** [§5 CONFIRM] · red on none
- `SmsInbound.test_a_repeated_STOP_is_IDEMPOTENT_no_undeletable_churn` :156 — **KEEP (§5)** [§5 CONFIRM] · red on none
- `SmsInbound.test_the_STOP_reply_is_an_ANTI_ORACLE` :177 — **KEEP (§5)** [§5 CONFIRM] · red on none
- `SmsInbound.test_START_re_enables_by_the_same_two_step` :187 — **KEEP (§5)** [§5 ADD] · red on none
- `SmsInbound.test_a_TRIPWIRE_body_gets_the_emergency_redirect_in_the_reply` :207 — **KEEP**, sole σ 091 · red on 089 091 403
- `SmsInbound.test_the_SAFETY_LINE_LEADS_every_reply_shape` :217 — **UNDECIDED (no discriminating σ)** · red on 403 · C(T): 20 G1 fn, other G3a,G3b,G4a,G5 · as above
- `SmsInbound.test_the_consent_replies_are_TRUTHFUL_and_CONDITIONAL` :236 — **KEEP (§5)** [§5 CONFIRM] · red on none
- `SmsInbound.test_a_reserved_EMERGENCY_word_still_ENTERS_intake` :250 — **UNDECIDED (no discriminating σ)** · red on 403 · C(T): 20 G1 fn, other G3a,G4a,G5 · as above
- `SmsInbound.test_a_NUL_is_REFUSED_400_and_a_well_formed_STOP_still_opts_out` :315 — **KEEP (§5)** [§5 CONFIRM] · red on none
- `SmsInbound.test_a_LONE_SURROGATE_is_REFUSED_400_nothing_echoed_nothing_written` :346 — **KEEP (§5)** [§5 CONFIRM] · red on none
- `SmsInbound.test_EVERY_validation_refusal_is_the_fixed_400_under_a_root_path_too` :362 — **KEEP (§5)** [§5 CONFIRM] · red on none
(The SMS webhook's handler, consent writes and reply shapes are G4a's `api/app.py` and G3b's `notify/sms.py`; G1's σ reach only the intake path under them.)

#### `test_walk_front` (5)
- `FrontSeam.test_a_CONFIDENT_report_card_walks_UNDERSTAND_to_ROUTED` :141 — **DELETE (E named)** · red on 200 342 368 405 · C(T): 44 G1 fn, other G2,G5 · E = the full loop (it drives `walk.understand_and_route` on a confident card and asserts `continue`, the Assignment's owner and the sealed `route.resolved`); provisional on G2 (`walk.py`, `route/*`)
- `FrontSeam.test_a_TRIAGE_REVIEW_card_is_LEFT_for_a_human` :174 — **KEEP**, sole σ 351 395 · red on 200 351 368 395 405
- `FrontSeam.test_a_PHANTOM_top_candidate_never_reaches_ROUTE_CARD` :189 — **KEEP (§5)** [§5 ADD] · red on 200 335 349 368 377 383 405
- `FrontSeam.test_a_provider_OUTAGE_during_walks_FIRES_the_interstitial` :212 — **FOLD into E** · red on 200 206 207 368 405 · C(T): 40 G1 fn, other G2,G4a · E = `test_intake_interstitial::Interstitial.test_an_open_breaker_ELEVATES_the_safety_line` (on G1-206/G1-207); T's distinct assertion — walks against a dead provider are what open the durable breaker — moves into E; provisional on G2/G4a
- `FrontSeam.test_the_ROUTING_SEAL_names_the_REAL_AI_RUN_that_chose_the_LEAF` :252 — **FOLD into E** · red on 200 342 368 405 · C(T): 44 G1 fn, other G2,G5 · E = the full loop; T's `ai_run_id` in the routing seal is made by no E; provisional on G2

## 3. Unwitnessed functions

*Definition:* an owned function is **unwitnessed outright** when every σ written over it ran and reddened nothing, or was unreached; **partly unwitnessed** when some of its σ survived. Two kinds are separated: **∅ unreached** (no clean-trace test executes the edited statement) and **ran and survived**. (G1-189, which only broke `test_corpus`'s import, is counted as reddening.)

**Owned functions with NO reddening σ at all (19 by the engine's grouping, 18 counting G1-189 as witnessing `U4Urgency`):**
- `intake/damper.py::overflow_age_seconds` — G1-085 (`min` → `max`, the queue age reads the youngest row): survived; `test_queue_age_is_observable` asserts only `>= 0`.
- `intake/worker.py::_connect` — G1-102 ∅ (only `run_forever`, `# pragma: no cover`, calls it). `intake/worker.py::_still_queued` — G1-094 (a deferred row counts as claimable) survived.
- `triage/ratify.py::_lawful_bases` — G1-135 (every base lawful) survived; `ratify.py:399-408`'s docstring says the engine (`commit_action`) refuses behind the Python check — inferred, not separately measured. `triage/ratify.py::dispose_not_campus` — G1-137, G1-138 survived, G1-136 ∅ (§2b-3).
- `understand/client.py::_Watchdog.__init__` — G1-149 (the clock starts after connect) survived; `_Watchdog.cancel` — G1-155 survived.
- `understand/contracts.py` — `Abstained` (192), `DuplicateCandidate` (191), `EntityCandidate` (186, 187), `U1Relevance` (190), `U2Classification` (185), `U3Resolution` (188), `U7PacketDraft` (409) survived; `U4Urgency` (189) only via `test_corpus`'s import (§2b-3).
- `understand/pipeline.py::_ms` — G1-320 (latency recorded in seconds) survived: no test pins a latency's unit.
- `understand/router.py::NoRatifiedRoute` — G1-410 (no longer a `LookupError`) survived.
- `understand/spend.py::_month_window` — G1-284 (December's year rollover) and G1-285 (the window ends on the 28th) survived: the tests take the month from the run date (25 September).
- `understand/taxonomy.py::load_release` — G1-295 (unknown id not refused) survived — for an unknown id the leafless-release refusal behind it raises the same `ValueError` (two guards in series, read from `taxonomy.py:76-88`); G1-296 (`kind = 'taxonomy'` dropped) survived — no test passes a non-taxonomy release id; G1-297 ∅.

**Survivors inside otherwise-witnessed functions (each a named, unwitnessed failure mode):** `damper._script_evidence` G1-018 (typographic normalisation skipped) · `damper._looks_lep_or_low_confidence` G1-020 (a wordless body not low-confidence) · `damper._DRAIN_BATCH` G1-050 (1 instead of 3) · `damper.submit_report` G1-051 (content keys recorded for verified tiers) · `damper._validate` G1-026 ∅ (the tier leg — `test_damper.py:765`'s own comment says it is subsumed) · `damper.readmit_quarantined` G1-080 ∅ · `intake.intake_report` G1-002, G1-003 ∅ (the damper's `_validate` refuses first) · `tripwire.TRIPWIRE_VERSION` G1-092 (tests compare to the constant) · `tripwire._fold` G1-087 (lower-casing dropped; survived in the 10 modules it ran — why no test notices was not examined) · `worker.drain_tick` G1-101 (the age never reported) · `pii.PHONE` G1-112, `pii.addresses_a_person` G1-104/105, `pii.PersonalDataInPrompt.__init__` G1-114 (§2b-3) · `triage/order.py` G1-121 (a refused card not reported floored), G1-122 (cards outside `triage_review` listed) · `ratify.ratify` G1-132 (Python base guard; the engine CAS refuses), G1-127/131 ∅ · `release.confirm_handoff` G1-141 (§2b-3) · `client.openai_is_progress` G1-160 · `client.stream_call` G1-167 (a 4xx read as a stream), G1-179 (the watchdog never cancelled) · `contracts._Claim` G1-183 · `health_store.DbProviderHealth.admit` G1-208 (an open breaker admits a probe immediately), `.record` G1-201, G1-205 (threshold `>=`→`>`) · `pipeline.ProviderHealth.record` G1-312 (same, in-process) · `pipeline._await_round` G1-327 (an aborted call not recorded against the provider), G1-328 ∅ · `pipeline._round_prompts` G1-355, G1-356 ∅ · `pipeline._run_pass` G1-366 (a missing prompt proceeds — `_round_prompts` refuses behind it) · `pipeline._run_step.on_progress` G1-303 · `pipeline._seal_pipeline` G1-394 (`gated_at_u1` sealed False always) · `provider._assemble` G1-214, `._assemble_openai` G1-223, `.chars_in_events` G1-229 ∅, `make_openai_compat_call.call` G1-226 (usage not requested) · `replay.verify_transcript` G1-232, G1-233 (the per-call checks refuse behind the preflight) · `router.build_call` G1-247 (unknown provider falls back), G1-250 (path ignored), G1-251 (the key not stripped — `test_the_key_is_stripped…` asserts only constructibility) · `runs._prose_slice` G1-261 (§2b-3), G1-260 ∅ · `runs._withhold_and_keep_prose` G1-258 (prose inside lists of objects), G1-257 ∅ · `runs.parse_response` G1-265 · `runs.record_step` G1-274 (confidence not stored) · `spend._priced_spend` G1-287, G1-288 · `spend.spend_ceiling_reached` G1-293 (`>=`→`>`; `test_spend.py:193-197` says the equality case is unreachable in whole tokens).

**No σ at all (by design):** the 12 owned code objects in the sealed `understand/prompts.py`; compiler-generated `__annotate__` objects; the modules' `<module>` bodies except the constants σ'd above; genexprs/lambdas inside σ'd functions.

## 4. UNDECIDED, and the readings only the orchestrator can make

*Definition:* UNDECIDED = a test the method could not dispose. **10 tests:**

**4a. No discriminating σ (8)** — every σ that reddened T is a whole-path break that a named E\* also catches (G1-200: the durable breaker's row is never created, every breaker call raises; G1-368: the card never enters understanding, every pass fails; G1-403: `member_sms` dropped from the damper's vocabulary, every SMS arrival refused; G1-405: `u8` dropped from `STEPS`, every pass raises), and no σ of T's own assertion class reddened it. By the letter of §3 T is FOLD/DELETE; by §3 step 2 ("at least one σ per assertion class T makes") the method owes T a sharper σ first. `test_pipeline` `PipelineTest.test_ASKING_NOTHING_under_danger_is_the_RULED_ANSWER_not_a_refusal`, `…test_a_pass_with_NO_DANGER_seals_NO_responder_only_FACT`, `…test_the_pipeline_seals_its_own_verdict` (405 only; `…test_the_rounds_are_actually_PARALLEL` was in this list until G1-299's re-run reddened it — it is KEEP, sole G1-299) · `test_understand` `ContractTest.test_every_step_can_abstain` (405) · `test_sms_inbound` `test_a_reserved_EMERGENCY_word_still_ENTERS_intake`, `test_an_UNMATCHED_sender_still_enters_as_a_low_reliability_signal`, `test_an_inbound_report_walks_the_SAME_damped_path`, `test_the_SAFETY_LINE_LEADS_every_reply_shape` (403). **The reading is mine and is the orchestrator's to confirm:** it is the analogue of G4b's UNDECIDED for its connection σ.

**4b. Gap pins (2)** (inventory §7c-1: a test that pins a disclosed open defect and goes red when it is fixed; no σ models the fix): `test_pipeline::PipelineTest.test_RECALL_HAS_NO_PRODUCER_and_this_REDS_the_DAY_ONE_LANDS` (reddened only on G1-370/G1-402, which the full loop also catches) · `test_prompts::TheGraphSliceReadsTheReleaseInForce.test_the_partition_is_TOTAL_over_the_ratified_ontology` (nothing caught). The other three gap pins in G1 are KEEP by the table: `test_intake…test_the_TRIPWIRE_FOLD_DEPENDS_ON_THE_INTERPRETERS_UNICODE_TABLE` (sole G1-023), `test_damper…test_the_LANE_A_REPORT_LANDS_IN_MOVES_WITH_THE_UNICODE_TABLE` (sole G1-019), `test_runs_domain_separation…test_the_bare_path_can_collide_with_a_pair` (sole G1-426).

**4c. Readings only the orchestrator can make:**
1. **Rule 6 applied to 26 `test_prompts` tests** whose asserted bytes are produced by the sealed builder (`prompts_for`, `render_*`, `_reports`, `STEP_TURNS`, `PROMPTS_RATIFICATION.md`): KEEP until he rules a method (inventory §6b rule 6). A test that also runs non-sealed G1 code (e.g. `runs._withhold_prose`) is still here when no σ of that code reddened it.
2. **§8.4's reading extended** to the 21 carve readings whose reason cites §8.4 (9 ADD, 12 CONFIRM — `carve_final.py`): refusals of malformed input at the open-net intake edge, of malformed or overreaching **model output**, and of **untrusted provider streams** are read as security refusals, as §8.4 ruled for a malformed model shape. If he reads §5 narrower, those 21 fall to their table readings (§2d prints each one's red σ).
3. **The SEC-5 damper's cap under concurrency** (`test_cap_holds_under_concurrency_door_f6`, REJECTED as not a refusal): the damper is a denial-of-service defence of the safety desk; he may read it as a security boundary. Its table reading is KEEP (sole σ G1-048).
4. **Three FOLD rows rest on E\* tests of another group** whose fixtures merely route through G1's code (`test_console_quarantine` for the damper's overflow σ G1-054/056/403). §3 counts any E\* red; whether an E\* test that is red because its **fixture** broke "refuses that σ" in (S2)'s sense is his reading. If not, `test_damper…test_past_the_limit_overflows_and_is_never_dropped`, `…test_queue_age_is_observable` and `…test_EVERY_HOME_OF_THE_CHANNEL_VOCABULARY_SAYS_THE_SAME_WORDS` become KEEP.
5. **Over-refusal controls.** `test_taxonomy…test_EVERY_ratified_leaf_is_accepted`, `test_intake_interstitial…test_a_closed_breaker_does_NOT_elevate` and `test_pipeline…test_the_breaker_starts_CLOSED` prove a guard does not refuse or fire too much; no G1 σ made those guards over-refuse, so each is "DELETE — nothing caught" by ruling 110's letter. PR-17 (§8.6) keeps a guard's can-it-fail control with the guard; whether its mirror — a can-it-over-refuse control — is kept the same way is his reading.

**4d. Provisional dispositions (64 = 46 nothing caught + 15 FOLD + 3 DELETE-E):** each stands only if the named groups' σ ledgers do not make T the only witness of something (per test in §2d: G2 for `walk.py`/`route`/`statespec`, G3a/G3b for `notify`/`reasons`, G4a/G4b for the API readers and console, G5 for the fold, store, envelope and worker, G6 for every DB module's SQL). **A batch should take none of them until those ledgers are joined.**

## 5. What a batch would remove

*Definitions:* "tests" = test methods; "lines" = `def` line through the method's last line, summed (AST at `d68cc7ad`); a module is "emptied" only if every one of its tests has a non-KEEP disposition. Helpers and fixtures are not counted.

| disposition | tests | lines | by module |
|---|---:|---:|---|
| DELETE — nothing caught (provisional) | 46 | 1,012 | intake 3, damper 7, drain_worker 1, triage 4, pipeline 6, understand 11, taxonomy 2, provider 2, model_routing 3, replay 1, spend 2, prompts 1, intake_interstitial 3 |
| FOLD into E (provisional) | 15 | 547 | intake 2, damper 3, pipeline 7, understand 1, walk_front 2 |
| DELETE, E named (provisional) | 3 | 90 | intake 1, pipeline 1, walk_front 1 |

**What a batch could take from this report today: nothing firm.** Every non-KEEP row is provisional on another group's ledger (§4d) and several on the orchestrator's readings (§4c). If those come back empty, the ceiling is **64 tests, 1,649 test-function lines, from 14 of the 21 modules; no module emptied** — so no batch from this report needs a sealed edit (inventory §6b rule 7: `test_pipeline`, `test_damper` are HEAVY, `test_understand` and `test_pii` are gate rows; none is emptied). Each FOLD first moves its named assertion into the named E (§2d), then deletes T. Likely to turn KEEP when their owners report (a prediction, not a measurement): `test_intake…test_fold_quarantines_poison_and_keeps_going` (G5's fold σ); the four `test_triage` SQL tripwires and `test_damper…test_queue_age_read_is_indexed_at_flood_scale` (G6's migration σ); `test_pipeline…test_every_production_caller_carries_a_breaker_the_surface_reads` (a text law over the callers of `run_pipeline`, whose σ would be a new caller — no product σ models it).

**Conditional on other groups' ledgers, by group** (of the 64 non-KEEP rows, those whose traced C(T) runs that group's code): G5 — 16 (the fold, envelope, store, tenancy helpers, worker); G3a — 15 (mostly `reasons.has_visible_character` on the intake path); G2 — 6 (`walk.py`, `route`, `statespec`); G4a — 4 (`api/app.py`'s readers); G4b — 1; G3b — 1; G6 — up to all 64 (every such row sits in a module that builds PostgreSQL; which SQL law a test exercises is not traced, inventory Could-not-measure item 2). Counted by `gen.py` over the per-test trace; `owners.py` maps each traced function to its group by the inventory §6a's longest-prefix rule.

## Could not measure

- **The line-level narrowing is an argument, not a proof.** An E\* module outside R is recorded "not reached", not run. Exact for deterministic code; a racy path could differ run to run. G3a checked the same narrowing on 3 σ with 10 complement module runs (all green); I did not repeat that check.
- **104 σ skipped phase B** because every non-carved G1 test they reddened already had an E\*-checked sole-witness σ; their reds are recorded but whether a named E\* test would also redden on them is not measured (it cannot change a G1 disposition; other groups reading this ledger should not treat those rows as "E\* green").
- **Class-level subsets** (phase A1 ran only the classes whose tests or fixtures hit the trigger) mean a module's other classes were not run on that σ; by the line-level argument they cannot redden.
- **Three hung module runs** (G1-153, G1-408, G1-299) were attributed by a re-run with a per-test alarm; tests after a hung one did run in the re-run, but a test that hangs is recorded ERROR by the alarm, not by its own assertion.
- **G1-189** broke `test_corpus` at import: its 53 carved tests are recorded red as a module, not per test.
- **The real providers are unreachable** (§2b-2): no σ result says anything about a real provider's wire.
- **FOLD vs DELETE** (§8.2) and the §4a "whole-path" set are readings of test bodies, flagged as judgment in each row.
- **Other groups' Python and all SQL in C(T)** are not G1's σ; every non-KEEP row is provisional on them (§4d).
- **Wall-clock numbers** are local, Python 3.14.3, on a machine shared with other workers (load average 14–17 on 10 CPUs from ≈07:00Z); they size the work and are not CI numbers.
- **Evidence lives only in the volatile scratchpad**; a stranger re-deriving a row must re-run the σ (`python3 sab.py run <σ id>` from `…/scratchpad/4540/`) at `d68cc7ad`.
- `test_landing_control` and `test_crucible_boot` were not traced (§1 step 2).

## Cost

This worker only: ≈ **0.82 M tokens** (the context counter read 14,986,518 left after the first tool call and 14,166,466 when this version was assembled); **no agents spawned**; local compute ≈ 42 min clean trace (02:53:54Z–03:36:00Z), 10 + 11 min of untraced baselines, **8.22 h of σ module wall** over 1,886 module runs (03:47:55Z → 12:07:28Z, with the two interruptions), and ≈ 17 min of hung-module re-runs (12:19Z–12:35Z). Nothing was delegated; everything here is my own measurement.

## Appendix — the σ ledger (427 rows, one per σ)

Printed by `gen.py ledger_md2` from `ledger/<σ>.json` into `frag_ledger.md` and copied here by script (not retyped); the only change is the `(v1)` mark on the 11 rows whose ledger records `phase_rule` v1.

*Columns:* σ number (id `G1-nnn-<name>`; diff `sigma/G1-nnn-<name>.diff`; exact old→new text in `sig/s*.py`) · name · class (§6b: a invert guard, b delete refusal, c wrong constant/predicate, d skip write, e swallow error, f drop lock/CAS) · file:line of the edit (under `packages/spine/`, at `d68cc7ad`) · what it breaks · **R** = modules in the run set (§1 step 4; 0 = unreached) · phases actually run, as `phase:number of modules` (A1, A2, B1, B2, C as defined in §1 step 4; `+rerun` = hung module re-run with a per-test alarm, §1 step 6; `(v1)` = the wider first-11 rule) · red all/G1 = tests red in any module / in G1's modules (where the first number is larger, the extra reds are in other groups' modules, listed per module under `results` in `ledger/<σ>.json`) · E\* red = named E\* tests red.

| σ | name | cl | edit at | what it breaks | R | phases run | red all/G1 | E\* red |
|---|---|---|---|---|---:|---|---|---:|
| 001 | `intake_report-b-priority` | b | `intake/intake.py:49` | unknown intake_priority accepted | 1 | A1:1 (v1) | 1/1 | 0 |
| 002 | `intake_report-b-channel` | b | `intake/intake.py:51` | unknown source_channel accepted at intake | 0 | ∅ | 0/0 | 0 |
| 003 | `intake_report-b-tier` | b | `intake/intake.py:53` | unknown verification_tier accepted at intake | 0 | ∅ | 0/0 | 0 |
| 004 | `intake_report-a-blankref` | a | `intake/intake.py:79` | a whitespace/invisible reporter_ref is not normalised to nobody | 4 | A1:3 C:1 | 1/0 | 0 |
| 005 | `intake_report-b-provenance` | b | `intake/intake.py:88` | provenance without source/chain accepted | 2 | A1:2 | 4/4 | 0 |
| 006 | `intake_report-c-provtime` | c | `intake/intake.py:109` | provenance.time never filled by the server | 15 | A1:7 | 2/2 | 0 |
| 007 | `intake_report-c-overlay` | c | `intake/intake.py:113` | a tripwire hit never engages the overlay | 15 | A1:7 | 3/3 | 0 |
| 008 | `intake_report-a-floorup` | a | `intake/intake.py:131` | tier may contradict the tripwire (no floor-upward) | 4 | A1:2 | 1/1 | 0 |
| 009 | `intake_report-c-sealedhit` | c | `intake/intake.py:138` | sealed payload says tripwire hit=False always | 15 | A1:7 | 1/1 | 0 |
| 010 | `intake_report-d-commitment` | d | `intake/intake.py:159` | content commitment not sealed in report.received | 15 | A1:7 | 2/2 | 0 |
| 011 | `intake_report-d-stage` | d | `intake/intake.py:174` | report.received never staged | 15 | A1:7 B1:2 | 12/9 | 3 |
| 012 | `intake_report-c-actor` | c | `intake/intake.py:141` | sealed actor is always anonymous | 15 | A1:7 B1:2 B2:2 | 2/1 | 0 |
| 013 | `intake_report-c-dekperson` | c | `intake/intake.py:157` | DEK envelope filed under anonymous, not the reporter | 15 | A1:7 | 2/2 | 0 |
| 014 | `intake_report-c-prioritycol` | c | `intake/intake.py:171` | reports.intake_priority always normal | 15 | A1:7 | 8/8 | 0 |
| 015 | `_ignorable-c-cf` | c | `intake/damper.py:120` | format characters no longer ignorable in content_key | 10 | A1:5 B1:3 B2:2 (v1) | 2/2 | 0 |
| 016 | `_script_evidence-c-symbols` | c | `intake/damper.py:386` | symbols/emoji count as script evidence | 11 | A1:6 B1:3 B2:2 (v1) | 1/1 | 0 |
| 017 | `_script_evidence-c-threshold` | c | `intake/damper.py:387` | non-Latin script is not evidence (only combining marks) | 11 | A1:6 | 1/1 | 0 |
| 018 | `_script_evidence-c-typographic` | c | `intake/damper.py:384` | typographic punctuation not normalised before script test | 11 | A1:6 C:5 | 0/0 | 0 |
| 019 | `_looks_lep-a-script` | a | `intake/damper.py:392` | script evidence ignored by the LEP heuristic | 1 | A1:1 (v1) | 1/1 | 0 |
| 020 | `_looks_lep-c-empty` | c | `intake/damper.py:395` | a wordless body is not low-confidence | 11 | A1:6 C:5 | 0/0 | 0 |
| 021 | `_looks_lep-c-floor` | c | `intake/damper.py:402` | the 6-word floor lowered to 2 | 11 | A1:6 | 1/1 | 0 |
| 022 | `_looks_lep-c-ratio` | c | `intake/damper.py:405` | stopword ratio threshold 0.15 -> 0.5 | 10 | A1:5 | 2/2 | 0 |
| 023 | `priority_of-a-tripwire` | a | `intake/damper.py:417` | tripwire lane never assigned by priority_of | 7 | A1:4 B2:2 (v1) | 6/2 | 0 |
| 024 | `priority_of-a-lep` | a | `intake/damper.py:419` | LEP lane never assigned | 2 | A1:2 | 9/9 | 0 |
| 025 | `_validate-b-channel` | b | `intake/damper.py:441` | unknown channel accepted at the damper's edge | 2 | A1:1 (v1) | 1/1 | 0 |
| 026 | `_validate-b-tier` | b | `intake/damper.py:443` | unknown tier accepted at the damper's edge | 0 | ∅ | 0/0 | 0 |
| 027 | `_validate-b-content` | b | `intake/damper.py:449` | empty/invisible content accepted at the edge | 1 | A1:1 | 1/1 | 0 |
| 028 | `_validate-b-provdict` | b | `intake/damper.py:455` | non-object provenance accepted at the edge | 1 | A1:1 | 1/1 | 0 |
| 029 | `_validate-b-provlegs` | b | `intake/damper.py:457` | provenance legs unchecked at the edge | 1 | A1:1 | 1/1 | 0 |
| 030 | `_validate-b-occurred-iso` | b | `intake/damper.py:469` | non-ISO occurred_at accepted | 1 | A1:1 | 1/1 | 0 |
| 031 | `_validate-b-occurred-type` | b | `intake/damper.py:472` | non-timestamp occurred_at accepted | 1 | A1:1 | 1/1 | 0 |
| 032 | `window_counts-c-tier` | c | `intake/damper.py:484` | admission count counts every tier, not unverified | 12 | A1:6 B1:3 B2:2 (v1) | 1/1 | 0 |
| 033 | `window_counts-c-window` | c | `intake/damper.py:485` | admission window widened by a day | 12 | A1:6 B1:2 B2:2 | 10/10 | 0 |
| 034 | `window_counts-c-backlog` | c | `intake/damper.py:542` | queued backlog never counted as pressure | 12 | A1:6 B1:2 B2:2 | 5/5 | 0 |
| 035 | `_drain_locked-c-claimorder` | c | `intake/damper.py:521` | queue claimed in reverse law order (emergency last) | 12 | A1:6 B1:2 B2:2 | 3/3 | 0 |
| 036 | `_drain_locked-c-notbefore` | c | `intake/damper.py:519` | deferred (not_before) rows claimed early | 12 | A1:6 | 1/1 | 0 |
| 037 | `_drain_locked-f-skiplocked` | f | `intake/damper.py:522` | claim takes no row lock | 12 | A1:6 | 1/1 | 0 |
| 038 | `_drain_locked-c-channelscope` | c | `intake/damper.py:517` | claim not scoped to its channel | 12 | A1:6 | 4/4 | 0 |
| 039 | `content_key-c-casefold` | c | `intake/damper.py:648` | content key not case-folded | 10 | A1:5 B1:3 B2:2 (v1) | 1/1 | 0 |
| 040 | `content_key-c-ignorable` | c | `intake/damper.py:665` | invisible format characters kept in content key | 10 | A1:5 | 2/2 | 0 |
| 041 | `content_key-c-space` | c | `intake/damper.py:669` | whitespace kept in content key | 10 | A1:5 | 2/2 | 0 |
| 042 | `content_key-c-punct` | c | `intake/damper.py:670` | edge punctuation kept in content key | 10 | A1:5 | 1/1 | 0 |
| 043 | `content_key-c-raw` | c | `intake/damper.py:674` | content key digests the raw text (no normalisation) | 10 | A1:5 | 2/2 | 0 |
| 044 | `record_content_key-c-count` | c | `intake/damper.py:716` | burst counter never grows | 10 | A1:5 B1:3 B2:2 (v1) | 6/6 | 0 |
| 045 | `record_content_key-c-expiry` | c | `intake/damper.py:715` | an expired key keeps counting (no reset) | 10 | A1:5 B1:2 B2:2 | 2/2 | 0 |
| 046 | `record_content_key-c-push` | c | `intake/damper.py:717` | a hit does not push the key's expiry out | 10 | A1:5 B1:2 B2:2 | 1/1 | 0 |
| 047 | `headroom-c-landed` | c | `intake/damper.py:733` | headroom ignores what already landed | 1 | A1:1 (v1) | 5/5 | 0 |
| 048 | `submit_report-f-lock` | f | `intake/damper.py:781` | per tenant x channel admission lock dropped | 12 | A1:6 B1:3 B2:2 (v1) | 2/2 | 0 |
| 049 | `submit_report-a-drainfirst` | a | `intake/damper.py:798` | arrival never carries the queue forward | 12 | A1:6 | 2/2 | 0 |
| 050 | `submit_report-c-drainbatch` | c | `intake/damper.py:124` | an arrival carries at most one queued report | 12 | A1:6 C:6 | 0/0 | 0 |
| 051 | `submit_report-c-burstverified` | c | `intake/damper.py:843` | content keys recorded for verified tiers too | 12 | A1:6 C:6 | 0/0 | 0 |
| 052 | `submit_report-a-burst-tripwire` | a | `intake/damper.py:844` | tripwire reports enter the burst throttle | 12 | A1:6 | 1/1 | 0 |
| 053 | `submit_report-c-dampedtier` | c | `intake/damper.py:854` | verified tiers are damped too | 12 | A1:6 B1:2 B2:2 | 1/1 | 0 |
| 054 | `submit_report-c-cap` | c | `intake/damper.py:855` | cap off by one (>= -> >) | 12 | A1:6 B1:2 B2:2 | 31/14 | 3 |
| 055 | `submit_report-c-tolerance` | c | `intake/damper.py:856` | identical-burst tolerance effectively removed | 12 | A1:6 | 6/6 | 0 |
| 056 | `submit_report-a-neverqueue` | a | `intake/damper.py:857` | a damped report is admitted, never queued | 4 | A1:2 B2:1 | 47/30 | 3 |
| 057 | `submit_report-c-queuepriority` | c | `intake/damper.py:897` | queued rows all get priority normal | 4 | A1:2 | 2/2 | 0 |
| 058 | `submit_report-c-deferred` | c | `intake/damper.py:884` | a burst duplicate is never deferred | 4 | A1:2 | 2/2 | 0 |
| 059 | `submit_report-c-deferonlynormal` | c | `intake/damper.py:885` | tripwire/LEP burst duplicates deferred too | 4 | A1:2 | 1/1 | 0 |
| 060 | `submit_report-d-payloadref` | d | `intake/damper.py:867` | queued payload loses the reporter_ref | 4 | A1:2 C:1 | 3/0 | 0 |
| 061 | `submit_report-c-parseoccurred` | c | `intake/damper.py:762` | ISO occurred_at string not parsed | 1 | A1:1 | 1/1 | 0 |
| 062 | `drain_overflow-c-limit` | c | `intake/damper.py:922` | drain_overflow drains at most one row | 4 | A1:3 B2:1 | 2/2 | 0 |
| 063 | `_drain_locked-c-arrived` | c | `intake/damper.py:957` | drained report's provenance time is drain time, not enqueue | 4 | A1:3 B2:1 | 1/1 | 0 |
| 064 | `_drain_locked-c-priority` | c | `intake/damper.py:974` | drained report loses its queue lane | 4 | A1:3 B2:1 | 1/1 | 0 |
| 065 | `_drain_locked-d-w1delete` | d | `intake/damper.py:976` | a drained row is not deleted from the queue | 3 | A1:3 | 15/15 | 0 |
| 066 | `_drain_locked-e-worldquarantine` | e | `intake/damper.py:995` | a WORLD failure destroys the row into quarantine | 1 | A1:1 | 2/2 | 0 |
| 067 | `_drain_locked-b-noquarantine` | b | `intake/damper.py:995` | a poison row raises instead of being quarantined | 3 | A1:2 B2:1 | 24/6 | 3 |
| 068 | `_drain_locked-d-quarantine` | d | `intake/damper.py:1002` | poison row destroyed with no quarantine record | 3 | A1:2 | 5/5 | 0 |
| 069 | `_drain_locked-d-w2delete` | d | `intake/damper.py:1012` | a quarantined poison row stays in the queue | 3 | A1:2 B2:1 | 24/6 | 3 |
| 070 | `sweep_expired_keys-c-expiry` | c | `intake/damper.py:1038` | expired content keys not swept | 2 | A1:2 | 1/1 | 0 |
| 071 | `sweep_unchanneled-c-null` | c | `intake/damper.py:1084` | sweeper dead-letters channeled rows instead of unchanneled | 3 | A1:2 B2:1 | 9/7 | 2 |
| 072 | `sweep_unchanneled-d-quarantine` | d | `intake/damper.py:1093` | unchanneled row swept with no quarantine record | 2 | A1:1 C:1 | 2/0 | 2 |
| 073 | `sweep_unchanneled-d-w3delete` | d | `intake/damper.py:1099` | unchanneled row not removed from the queue | 2 | A1:1 | 1/1 | 0 |
| 074 | `readmit-b-autocommit` | b | `intake/damper.py:1242` | readmit accepts a caller-owned transaction | 1 | C:1 | 1/0 | 0 |
| 075 | `readmit-b-operator` | b | `intake/damper.py:1249` | readmit by nobody accepted | 1 | C:1 | 1/0 | 0 |
| 076 | `readmit-b-reason` | b | `intake/damper.py:1255` | readmit with no reason accepted | 2 | C:1 | 1/0 | 1 |
| 077 | `readmit-f-cas` | f | `intake/damper.py:1272` | a quarantine row can be re-admitted twice (CAS dropped) | 2 | C:1 | 2/0 | 2 |
| 078 | `readmit-c-lookup` | c | `intake/damper.py:1289` | missing row refused as ValueError, not LookupError | 2 | C:1 | 1/0 | 1 |
| 079 | `readmit-b-source` | b | `intake/damper.py:1301` | an unfoldable staged EVENT is pushed through intake | 1 | C:1 | 1/0 | 1 |
| 080 | `readmit-b-payload` | b | `intake/damper.py:1313` | a payload-less row is readmitted | 0 | ∅ | 0/0 | 0 |
| 081 | `readmit-c-provtime` | c | `intake/damper.py:1327` | readmitted provenance.time not the quarantine time | 1 | C:1 | 1/0 | 0 |
| 082 | `readmit-d-event` | d | `intake/damper.py:1359` | quarantine.readmitted never staged | 1 | C:1 | 3/0 | 1 |
| 083 | `readmit-c-actor` | c | `intake/damper.py:1381` | readmit sealed with the wrong actor | 1 | C:1 | 1/0 | 0 |
| 084 | `readmit-d-tenancy` | d | `intake/damper.py:1263` | readmit skips the session-tenant guard | 2 | C:1 | 1/0 | 0 |
| 085 | `overflow_age-c-min` | c | `intake/damper.py:1402` | queue age reads the youngest row | 2 | A1:2 | 0/0 | 0 |
| 086 | `_fold-c-accents` | c | `intake/tripwire.py:186` | accents not folded before matching | 52 | A1:10 | 1/1 | 0 |
| 087 | `_fold-c-lower` | c | `intake/tripwire.py:185` | text not lowercased before matching | 52 | A1:10 A2:1 C:17 | 0/0 | 0 |
| 088 | `_PATTERN-c-stemanchor` | c | `intake/tripwire.py:293` | stems must match as whole words | 16 | A1:7 B1:2 B2:2 | 1/1 | 0 |
| 089 | `_STEMS-c-fire` | c | `intake/tripwire.py:47` | 'fire' removed from the lexicon | 16 | A1:7 | 6/6 | 0 |
| 090 | `_STEMS-c-fuego` | c | `intake/tripwire.py:69` | 'fuego' removed from the lexicon | 16 | A1:7 | 1/1 | 0 |
| 091 | `tripwire_hit-c-match` | c | `intake/tripwire.py:297` | tripwire only matches at the start of the body | 16 | A1:7 B1:2 B2:2 | 20/12 | 0 |
| 092 | `TRIPWIRE_VERSION-c` | c | `intake/tripwire.py:35` | sealed lexicon version wrong | 15 | A1:7 C:8 | 0/0 | 0 |
| 093 | `_queued_channels-c-null` | c | `intake/worker.py:113` | worker drains no channel | 2 | A1:2 | 8/8 | 0 |
| 094 | `_still_queued-c-notbefore` | c | `intake/worker.py:127` | a deferred row counts as still claimable | 1 | A1:1 | 0/0 | 0 |
| 095 | `drain_tick-d-sweep` | d | `intake/worker.py:138` | tick never dead-letters unchanneled rows | 2 | A1:2 | 1/1 | 0 |
| 096 | `drain_tick-d-expired` | d | `intake/worker.py:144` | tick never sweeps expired content keys | 2 | A1:2 | 1/1 | 0 |
| 097 | `drain_tick-c-maxrows` | c | `intake/worker.py:99` | one row per channel per tick | 1 | A1:1 | 5/5 | 0 |
| 098 | `drain_tick-f-trylock` | f | `intake/worker.py:167` | tick ignores the channel's admission lock | 1 | A1:1 | 2/2 | 0 |
| 099 | `drain_tick-a-headroom` | a | `intake/worker.py:169` | tick drains past the channel's window cap | 1 | A1:1 | 5/5 | 0 |
| 100 | `drain_tick-c-stillqueued` | c | `intake/worker.py:181` | a lost claim race ends the channel's tick | 1 | A1:1 | 1/1 | 0 |
| 101 | `drain_tick-c-age` | c | `intake/worker.py:187` | tick never reports the queue age | 2 | A1:2 | 0/0 | 0 |
| 102 | `_connect-c-tenant` | c | `intake/worker.py:195` | worker connection never sets the tenant | 0 | ∅ | 0/0 | 0 |
| 103 | `addresses_a_person-c-at` | c | `pii.py:100` | an address with a bare @ is not person-addressing | 11 | A1:7 | 4/4 | 0 |
| 104 | `addresses_a_person-b-uri` | b | `pii.py:101` | dialling URIs not person-addressing | 11 | A1:7 A2:1 C:3 | 0/0 | 0 |
| 105 | `addresses_a_person-b-phone` | b | `pii.py:102` | phone numbers not person-addressing | 11 | A1:7 A2:1 C:3 | 0/0 | 0 |
| 106 | `addresses_a_person-b-local` | b | `pii.py:103` | a bare 555-01xx not person-addressing | 11 | A1:7 | 2/2 | 0 |
| 107 | `registered_email-c-suffix` | c | `pii.py:113` | evilexample.edu counts as the fictional domain | 4 | A2:2 C:1 | 1/0 | 0 |
| 108 | `registered_email-c-exact` | c | `pii.py:113` | subdomains of example.edu refused as real | 4 | A2:2 C:1 | 1/0 | 0 |
| 109 | `non_fictional_pii-b-email` | b | `pii.py:124` | real emails not flagged | 3 | A2:2 | 6/6 | 0 |
| 110 | `non_fictional_pii-b-phone` | b | `pii.py:127` | real phones not flagged | 4 | A2:2 | 8/8 | 0 |
| 111 | `ALLOWED_PHONE-c-any555` | c | `pii.py:68` | every 555 number treated as fictional | 4 | A2:2 | 3/3 | 0 |
| 112 | `PHONE-c-intl` | c | `pii.py:67` | international grouped numbers not detected | 46 | A1:7 A2:2 C:13 | 0/0 | 0 |
| 113 | `EMAIL-c-tld` | c | `pii.py:44` | emails with a short TLD not detected | 46 | A1:7 A2:2 | 6/6 | 0 |
| 114 | `PersonalDataInPrompt-c-kinds` | c | `pii.py:146` | the refusal forgets which kinds it found | 1 | A2:1 | 0/0 | 0 |
| 115 | `PersonalDataInPrompt-c-message` | c | `pii.py:150` | refusal message names neither kinds nor step | 1 | A2:1 | 2/2 | 0 |
| 116 | `assert_no_person_data-b-prompts` | b | `pii.py:175` | person-data in a prompt passes | 1 | A2:1 | 4/4 | 0 |
| 117 | `assert_no_person_data-b-refs` | b | `pii.py:179` | person-data in an input_ref passes | 1 | A2:1 | 1/1 | 0 |
| 118 | `triage_order-d-tenancy` | d | `triage/order.py:133` | triage order skips the session-tenant guard | 2 | A1:1 C:1 | 1/0 | 0 |
| 119 | `triage_order-c-rank` | c | `triage/order.py:87` | triage floor ignores the law's rank (FIFO) | 2 | A1:1 | 10/10 | 0 |
| 120 | `triage_order-c-tier` | c | `triage/order.py:137` | tier label off by the 1-based index | 2 | A1:1 | 1/1 | 0 |
| 121 | `triage_order-c-floored` | c | `triage/order.py:142` | a refused card is not reported floored | 2 | A1:1 C:1 | 0/0 | 0 |
| 122 | `triage_order-c-base` | c | `triage/order.py:86` | triage order lists cards outside triage_review | 2 | A1:1 C:1 | 0/0 | 0 |
| 123 | `_named-b` | b | `triage/ratify.py:58` | ratify/dispose by nobody accepted | 1 | C:1 | 2/0 | 0 |
| 124 | `_reasoned-b` | b | `triage/ratify.py:66` | ratify/dispose with no reason accepted | 1 | C:1 | 3/0 | 0 |
| 125 | `ratify-b-urgency` | b | `triage/ratify.py:171` | urgency outside U4's bands accepted | 1 | C:1 | 1/0 | 0 |
| 126 | `ratify-b-entity` | b | `triage/ratify.py:176` | blank entity accepted | 1 | C:1 | 1/0 | 0 |
| 127 | `ratify-b-issueclass` | b | `triage/ratify.py:181` | blank issue class accepted | 0 | ∅ | 0/0 | 0 |
| 128 | `ratify-c-safety` | c | `triage/ratify.py:189` | safety_adjacent sealed False always | 3 | C:1 | 4/0 | 0 |
| 129 | `ratify-c-actor` | c | `triage/ratify.py:201` | ratification sealed under the wrong actor | 3 | C:1 | 5/0 | 0 |
| 130 | `ratify-f-lock` | f | `triage/ratify.py:274` | ratify reads the base without the card lock | 3 | C:1 | 1/0 | 0 |
| 131 | `ratify-b-missing` | b | `triage/ratify.py:286` | a missing/foreign card is not refused by name | 0 | ∅ | 0/0 | 0 |
| 132 | `ratify-b-base` | b | `triage/ratify.py:291` | ratify from a wrong base accepted (Python guard) | 1 | C:1 | 0/0 | 0 |
| 133 | `ratify-c-reratify` | c | `triage/ratify.py:298` | a second ratification sealed as the first | 1 | C:1 | 6/0 | 0 |
| 134 | `ratify-c-supersedes` | c | `triage/ratify.py:334` | a re-ratification never names what it supersedes | 1 | C:1 | 4/0 | 0 |
| 135 | `_lawful_bases-c-guard` | c | `triage/ratify.py:347` | every base lawful for ratify and not-campus | 1 | C:1 | 0/0 | 0 |
| 136 | `dispose-b-missing` | b | `triage/ratify.py:416` | dispose of a missing/foreign card not refused by name | 0 | ∅ | 0/0 | 0 |
| 137 | `dispose-b-base` | b | `triage/ratify.py:421` | not-campus from a late base accepted (Python guard) | 1 | C:1 | 0/0 | 0 |
| 138 | `dispose-c-actor` | c | `triage/ratify.py:430` | disposition sealed under the wrong actor | 5 | C:5 | 0/0 | 0 |
| 139 | `confirm_handoff-b-actor` | b | `triage/release.py:41` | handoff confirmed by nobody | 1 | C:1 | 2/0 | 0 |
| 140 | `confirm_handoff-b-reason` | b | `triage/release.py:45` | handoff confirmed with no reason | 1 | C:1 | 1/0 | 0 |
| 141 | `confirm_handoff-d-tenancy` | d | `triage/release.py:51` | handoff skips the session-tenant guard | 3 | C:3 | 0/0 | 0 |
| 142 | `confirm_handoff-f-cas` | f | `triage/release.py:55` | handoff confirmed from any overlay (CAS predicate dropped) | 3 | C:3 | 2/0 | 0 |
| 143 | `confirm_handoff-b-rowcount` | b | `triage/release.py:57` | a lost CAS is not refused | 1 | C:1 | 2/0 | 0 |
| 144 | `confirm_handoff-d-stage` | d | `triage/release.py:69` | redirect.handoff_confirmed never staged | 3 | C:3 | 3/0 | 0 |
| 145 | `_socket_timeout-c` | c | `understand/client.py:123` | socket timeout is the larger budget | 5 | A1:3 | 1/1 | 0 |
| 146 | `CallAborted-b-cause` | b | `understand/client.py:149` | an unmodelled abort cause is accepted | 1 | A1:1 | 1/1 | 0 |
| 147 | `ProviderStreamError-c-kind` | c | `understand/client.py:172` | the provider's failure kind is lost | 1 | A1:1 | 4/4 | 0 |
| 148 | `StreamTruncated-c-events` | c | `understand/client.py:187` | a truncated stream forgets its events | 2 | A1:2 | 2/2 | 0 |
| 149 | `_Watchdog-c-started` | c | `understand/client.py:206` | the watchdog's clock starts after connect, not at the call | 4 | A1:3 C:1 | 0/0 | 0 |
| 150 | `_Watchdog.progressed-d` | d | `understand/client.py:234` | progress never re-arms the watchdog | 4 | A1:3 | 2/2 | 0 |
| 151 | `_Watchdog._deadline-c-live` | c | `understand/client.py:242` | the watchdog never enforces first-progress | 4 | A1:3 | 6/6 | 0 |
| 152 | `_Watchdog._deadline-c-hard` | c | `understand/client.py:238` | hard timeout x10 | 4 | A1:3 | 2/2 | 0 |
| 153 | `_Watchdog._watch-d-shutdown` | d | `understand/client.py:257` | a fired watchdog does not close the socket | 1 | A1:1 +rerun | 7/7 | 0 |
| 154 | `_Watchdog._watch-c-cause` | c | `understand/client.py:251` | a fired watchdog records no cause | 1 | A1:1 | 8/8 | 0 |
| 155 | `_Watchdog.cancel-d` | d | `understand/client.py:267` | cancel does not stop the watchdog | 4 | A1:3 C:1 | 0/0 | 0 |
| 156 | `anthropic_is_progress-c-ping` | c | `understand/client.py:343` | a keep-alive ping counts as progress | 3 | A1:2 | 4/4 | 0 |
| 157 | `anthropic_is_terminal-c` | c | `understand/client.py:353` | the wrong frame ends an Anthropic stream | 3 | A1:2 | 8/8 | 0 |
| 158 | `anthropic_error_of-c` | c | `understand/client.py:367` | Anthropic error frames not recognised | 1 | A1:1 | 1/1 | 0 |
| 159 | `openai_is_progress-c-usage` | c | `understand/client.py:415` | a top-level usage frame is not progress | 1 | A1:1 | 2/2 | 0 |
| 160 | `openai_is_progress-c-choiceusage` | c | `understand/client.py:420` | a per-choice usage frame is not progress | 1 | A1:1 | 0/0 | 0 |
| 161 | `openai_is_progress-c-emptycontent` | c | `understand/client.py:425` | an empty content delta counts as progress | 1 | A1:1 | 1/1 | 0 |
| 162 | `openai_is_progress-c-reasoning` | c | `understand/client.py:427` | reasoning deltas are not progress | 1 | A1:1 | 1/1 | 0 |
| 163 | `openai_is_progress-c-tools` | c | `understand/client.py:430` | tool-call deltas are not progress | 1 | A1:1 | 1/1 | 0 |
| 164 | `openai_is_terminal-c` | c | `understand/client.py:444` | the OpenAI terminal sentinel not recognised | 1 | A1:1 | 2/2 | 0 |
| 165 | `openai_error_of-b-error` | b | `understand/client.py:465` | OpenAI error frames not recognised | 1 | A1:1 | 3/3 | 0 |
| 166 | `openai_error_of-b-filter` | b | `understand/client.py:474` | a content-filtered completion not refused | 1 | A1:1 | 1/1 | 0 |
| 167 | `stream_call-c-status` | c | `understand/client.py:552` | a 4xx from the provider is read as a stream | 4 | A1:3 C:1 | 0/0 | 0 |
| 168 | `stream_call-b-frame` | b | `understand/client.py:577` | an oversized frame is not refused | 1 | A1:1 | 1/1 | 0 |
| 169 | `stream_call-b-stream` | b | `understand/client.py:583` | an oversized stream is not refused | 1 | A1:1 | 1/1 | 0 |
| 170 | `stream_call-c-dataonly` | c | `understand/client.py:588` | non-data SSE lines are parsed as events | 4 | A1:3 | 7/7 | 0 |
| 171 | `stream_call-b-errorof` | b | `understand/client.py:600` | an in-stream error frame is not raised | 1 | A1:1 | 1/1 | 0 |
| 172 | `stream_call-d-dogprogress` | d | `understand/client.py:619` | progress not reported to the watchdog | 4 | A1:3 | 2/2 | 0 |
| 173 | `stream_call-d-onprogress` | d | `understand/client.py:620` | progress not reported to the caller | 4 | A1:3 | 2/2 | 0 |
| 174 | `stream_call-c-terminal` | c | `understand/client.py:624` | the terminal frame does not end the read | 4 | A1:3 | 13/13 | 0 |
| 175 | `stream_call-b-dogcause` | b | `understand/client.py:633` | a fired watchdog after a clean EOF is not an abort | 1 | A1:1 | 6/6 | 0 |
| 176 | `stream_call-b-truncated` | b | `understand/client.py:642` | a stream without its terminal frame is accepted | 1 | A1:1 | 3/3 | 0 |
| 177 | `stream_call-b-excabort` | b | `understand/client.py:662` | a socket error after the watchdog fired is not an abort | 1 | A1:1 | 2/2 | 0 |
| 178 | `stream_call-b-incomplete` | b | `understand/client.py:670` | a mid-frame hangup is not a truncation | 1 | A1:1 | 1/1 | 0 |
| 179 | `stream_call-d-cancel` | d | `understand/client.py:676` | the watchdog is never cancelled | 4 | A1:3 C:1 | 0/0 | 0 |
| 180 | `stream_call-c-settimeout` | c | `understand/client.py:545` | the post-connect socket timeout is not widened | 4 | A1:3 | 2/2 | 0 |
| 181 | `_STRICT-c-extra` | c | `understand/contracts.py:62` | claims accept unknown fields | 14 | A1:8 | 2/2 | 0 |
| 182 | `_STRICT-c-frozen` | c | `understand/contracts.py:62` | claims are mutable | 14 | A1:8 B1:2 | 1/1 | 0 |
| 183 | `_Claim-c-rationale` | c | `understand/contracts.py:185` | an empty rationale passes | 14 | A1:8 A2:2 C:4 | 0/0 | 0 |
| 184 | `_Claim-c-confidence` | c | `understand/contracts.py:186` | confidence above 1 passes | 14 | A1:8 | 1/1 | 0 |
| 185 | `U2-c-leaf` | c | `understand/contracts.py:220` | an empty leaf passes the contract | 14 | A1:8 A2:2 C:4 | 0/0 | 0 |
| 186 | `EntityCandidate-c-rank` | c | `understand/contracts.py:228` | rank 0 passes | 14 | A1:8 A2:2 C:4 | 0/0 | 0 |
| 187 | `EntityCandidate-c-score` | c | `understand/contracts.py:230` | negative candidate score passes | 14 | A1:8 A2:2 C:4 | 0/0 | 0 |
| 188 | `U3-c-graphref` | c | `understand/contracts.py:241` | U3 with an empty graph release passes | 14 | A1:8 A2:2 C:4 | 0/0 | 0 |
| 189 | `U4-c-urgency` | c | `understand/contracts.py:253` | urgency vocabulary opened | 14 | A1:8 A2:2 C:4 (import red: test_corpus) | 0/0 | 0 |
| 190 | `U1-c-personimplicating` | c | `understand/contracts.py:207` | U1 may omit person_implicating | 14 | A1:8 A2:2 C:4 | 0/0 | 0 |
| 191 | `DuplicateCandidate-c-evidence` | c | `understand/contracts.py:275` | duplicate with no evidence passes | 14 | A1:8 A2:2 C:4 | 0/0 | 0 |
| 192 | `Abstained-c-failurekind` | c | `understand/contracts.py:148` | failure_kind unbounded | 14 | A1:8 A2:2 C:4 | 0/0 | 0 |
| 193 | `MODEL_DECLINABLE-c` | c | `understand/contracts.py:172` | a model may decline as refusal/spend_ceiling | 13 | A1:8 | 1/1 | 0 |
| 194 | `U7._struck-b` | b | `understand/contracts.py:371` | U7 may fill the struck responsible_team/priority | 2 | A1:1 | 1/1 | 0 |
| 195 | `U8._groups-b` | b | `understand/contracts.py:409` | U8 recipient groups may address a person | 2 | A1:1 | 2/2 | 0 |
| 196 | `U8._groups-c-phone` | c | `understand/contracts.py:409` | a phone-shaped group passes | 3 | A1:2 | 2/2 | 0 |
| 197 | `person_implicating-c-any` | c | `understand/contracts.py:454` | one True among answers no longer implicates | 2 | A1:1 | 1/1 | 0 |
| 198 | `person_implicating-c-none` | c | `understand/contracts.py:452` | no answer reads as 'not implicating' | 2 | A1:1 | 1/1 | 0 |
| 199 | `health_provider-c` | c | `understand/health_store.py:78` | breaker keyed on the default provider, not the route's | 9 | A1:4 B1:2 B2:2 | 9/5 | 0 |
| 200 | `DbProviderHealth._ensure-d` | d | `understand/health_store.py:94` | the provider's health row is never created | 7 | A1:4 B1:2 | 22/12 | 6 |
| 201 | `DbProviderHealth.record-f-lock` | f | `understand/health_store.py:104` | record reads outcomes without the row lock | 7 | A1:4 C:3 | 0/0 | 0 |
| 202 | `DbProviderHealth.record-c-window` | c | `understand/health_store.py:109` | the outcome window never trims | 7 | A1:4 B1:2 | 1/1 | 0 |
| 203 | `DbProviderHealth.record-c-floor` | c | `understand/health_store.py:112` | the min-samples floor is ignored | 7 | A1:4 | 1/1 | 0 |
| 204 | `DbProviderHealth.record-c-slow` | c | `understand/health_store.py:123` | slow successes do not count against the provider | 7 | A1:4 | 1/1 | 0 |
| 205 | `DbProviderHealth.record-c-rate` | c | `understand/health_store.py:125` | breaker threshold off by one (>= -> >) | 7 | A1:4 C:3 | 0/0 | 0 |
| 206 | `DbProviderHealth.record-d-open` | d | `understand/health_store.py:129` | the shared breaker never opens | 4 | A1:4 | 5/5 | 1 |
| 207 | `DbProviderHealth.is_open-c` | c | `understand/health_store.py:150` | the shared breaker always reads closed | 10 | A1:5 B1:2 | 5/5 | 1 |
| 208 | `DbProviderHealth.admit-c-window` | c | `understand/health_store.py:184` | an open breaker admits a probe immediately | 1 | A1:1 | 0/0 | 0 |
| 209 | `DbProviderHealth.admit-c-probelive` | c | `understand/health_store.py:186` | a second probe admitted while one is live | 1 | A1:1 | 2/2 | 0 |
| 210 | `DbProviderHealth.admit-d-probing` | d | `understand/health_store.py:192` | the probe lease is not written | 1 | A1:1 | 2/2 | 0 |
| 211 | `DbProviderHealth.admit-f-lock` | f | `understand/health_store.py:177` | admit reads without the row lock | 5 | A1:2 | 1/1 | 0 |
| 212 | `DbProviderHealth.release_probe-d` | d | `understand/health_store.py:201` | release_probe keeps the lease | 1 | A1:1 | 1/1 | 0 |
| 213 | `_turns-c-system` | c | `understand/provider.py:49` | a Prompt's system turn is dropped | 2 | A1:1 | 2/2 | 0 |
| 214 | `_assemble-c-textdelta` | c | `understand/provider.py:83` | non-text deltas (thinking) assembled into the answer | 2 | A1:1 C:1 | 0/0 | 0 |
| 215 | `_assemble-c-tokensin` | c | `understand/provider.py:93` | input tokens not read from message_start | 2 | A1:1 | 2/2 | 0 |
| 216 | `_assemble-c-tokensout` | c | `understand/provider.py:102` | cumulative output tokens not read from message_delta | 2 | A1:1 | 2/2 | 0 |
| 217 | `_assemble-c-served` | c | `understand/provider.py:98` | the served model is not read (Anthropic) | 1 | C:1 | 1/0 | 0 |
| 218 | `make_anthropic_call-b-key` | b | `understand/provider.py:122` | an unfunded Anthropic call is constructible | 1 | A1:1 | 1/1 | 0 |
| 219 | `make_anthropic_call-c-system` | c | `understand/provider.py:147` | the system turn is not sent (Anthropic) | 2 | A1:1 | 1/1 | 0 |
| 220 | `make_anthropic_call-c-json` | c | `understand/provider.py:161` | the Anthropic answer is never parsed as JSON | 2 | A1:1 | 1/1 | 0 |
| 221 | `_assemble_openai-c-served` | c | `understand/provider.py:194` | the served model is not read (OpenAI) | 1 | A1:1 | 3/3 | 0 |
| 222 | `_assemble_openai-c-content` | c | `understand/provider.py:201` | OpenAI content deltas dropped | 2 | A1:2 | 4/4 | 0 |
| 223 | `_assemble_openai-c-neg` | c | `understand/provider.py:213` | negative/bool prompt_tokens accepted | 1 | A1:1 | 0/0 | 0 |
| 224 | `make_openai_compat_call-b-key` | b | `understand/provider.py:241` | an unfunded OpenAI-compatible call is constructible | 1 | A1:1 | 2/2 | 0 |
| 225 | `make_openai_compat_call-c-system` | c | `understand/provider.py:259` | the system turn is not sent (OpenAI) | 1 | A1:1 | 1/1 | 0 |
| 226 | `make_openai_compat_call-c-usage` | c | `understand/provider.py:265` | usage not requested on the stream | 2 | A1:2 | 0/0 | 0 |
| 227 | `make_openai_compat_call-c-effort` | c | `understand/provider.py:268` | reasoning_effort never sent | 1 | A1:1 | 1/1 | 0 |
| 228 | `chars_in_events-c-openai` | c | `understand/provider.py:330` | OpenAI chars not counted | 1 | A1:1 | 1/1 | 0 |
| 229 | `chars_in_events-c-anthropic` | c | `understand/provider.py:335` | Anthropic chars not counted | 0 | ∅ | 0/0 | 0 |
| 230 | `prompt_fingerprint-c` | c | `understand/replay.py:81` | every prompt has the same fingerprint | 2 | A1:2 | 7/7 | 0 |
| 231 | `load_transcript-b` | b | `understand/replay.py:87` | an empty/non-dict transcript loads | 1 | A1:1 | 1/1 | 0 |
| 232 | `verify_transcript-b-missing` | b | `understand/replay.py:106` | a missing recording passes verification | 1 | A1:1 | 0/0 | 0 |
| 233 | `verify_transcript-b-shape` | b | `understand/replay.py:125` | a malformed recording passes verification | 1 | A1:1 | 0/0 | 0 |
| 234 | `verify_transcript-b-stale` | b | `understand/replay.py:131` | a stale recording passes verification | 1 | A1:1 | 1/1 | 0 |
| 235 | `replay_pipeline-d-verify` | d | `understand/replay.py:153` | replay skips transcript verification | 1 | A1:1 | 3/3 | 0 |
| 236 | `_replay_client-b-missing` | b | `understand/replay.py:177` | the replay client answers a step it has no recording for | 1 | A1:1 | 1/1 | 0 |
| 237 | `_replay_client-b-stale` | b | `understand/replay.py:183` | the replay client answers a stale prompt | 1 | A1:1 | 1/1 | 0 |
| 238 | `_replay_client-d-progress` | d | `understand/replay.py:189` | the replay client reports no progress | 1 | A1:1 | 1/1 | 0 |
| 239 | `route_in_force-c-rank` | c | `understand/router.py:100` | a fallback rank can be the route in force | 10 | A1:4 B1:2 B2:2 | 1/1 | 0 |
| 240 | `route_in_force-c-precedence` | c | `understand/router.py:102` | the wildcard outranks a step's own route | 10 | A1:4 B1:2 B2:2 | 2/2 | 0 |
| 241 | `route_in_force-c-authority` | c | `understand/router.py:107` | a SEED row is the route in force | 10 | A1:4 B1:2 B2:2 | 14/11 | 0 |
| 242 | `route_in_force-b-noroute` | b | `understand/router.py:119` | no ratified route is not refused | 1 | A1:1 | 3/3 | 0 |
| 243 | `route_in_force-b-provider` | b | `understand/router.py:122` | a route may name a provider outside the allowlist | 1 | A1:1 | 1/1 | 0 |
| 244 | `price_in_force-c-authority` | c | `understand/router.py:150` | an unratified price is in force | 3 | A1:1 | 1/1 | 0 |
| 245 | `price_in_force-c-order` | c | `understand/router.py:152` | the oldest price is in force | 3 | A1:1 | 1/1 | 0 |
| 246 | `price_in_force-b-unpriced` | b | `understand/router.py:155` | an unpriced pair is not refused | 1 | A1:1 | 2/2 | 0 |
| 247 | `build_call-b-provider` | b | `understand/router.py:177` | an unknown provider falls back to Anthropic | 4 | A1:2 A2:1 C:1 | 0/0 | 0 |
| 248 | `build_call-b-host` | b | `understand/router.py:182` | a non-loopback host override is allowed | 1 | A1:1 | 1/1 | 0 |
| 249 | `build_call-c-wire` | c | `understand/router.py:196` | the wrong wire adapter per provider | 4 | A1:2 | 1/1 | 0 |
| 250 | `build_call-c-path` | c | `understand/router.py:201` | the provider's path ignored | 2 | A1:2 | 0/0 | 0 |
| 251 | `build_call-c-strip` | c | `understand/router.py:190` | a whitespace key counts as funded | 4 | A1:2 A2:1 C:1 | 0/0 | 0 |
| 252 | `_framed-c` | c | `understand/runs.py:188` | system+user framing loses its length prefixes | 7 | A1:4 | 7/7 | 0 |
| 253 | `prompt_hash-c-tag` | c | `understand/runs.py:216` | the pair hash loses its domain tag | 7 | A1:4 | 5/5 | 0 |
| 254 | `prompt_hash-c-useronly` | c | `understand/runs.py:216` | a Prompt hashes as its user turn only | 7 | A1:4 | 6/6 | 0 |
| 255 | `report_ref-c` | c | `understand/runs.py:238` | report refs lose their prefix | 3 | A1:1 | 4/4 | 0 |
| 256 | `_withhold-c-prose` | c | `understand/runs.py:283` | model prose stored in ai_runs.output | 15 | A1:9 B1:2 | 9/9 | 0 |
| 257 | `_withhold-c-nested` | c | `understand/runs.py:286` | prose inside nested objects not withheld | 0 | ∅ | 0/0 | 0 |
| 258 | `_withhold-c-list` | c | `understand/runs.py:292` | prose inside lists of objects not withheld | 11 | A1:7 A2:1 C:3 | 0/0 | 0 |
| 259 | `_PROSE_FIELDS-c-rationale` | c | `understand/runs.py:88` | rationale is not prose | 15 | A1:9 | 6/6 | 0 |
| 260 | `_prose_slice-c-prefix` | c | `understand/runs.py:332` | non-report refs parsed as report ids | 0 | ∅ | 0/0 | 0 |
| 261 | `_prose_slice-d-tenancy` | d | `understand/runs.py:358` | prose slice read skips the session-tenant guard | 4 | A1:1 C:3 | 0/0 | 0 |
| 262 | `_prose_slice-c-ambiguous` | c | `understand/runs.py:364` | an ambiguous slice (many people) is filed under the first | 4 | A1:1 | 1/1 | 0 |
| 263 | `_law_refused-c` | c | `understand/runs.py:400` | a law refusal is not named as such | 1 | A1:1 | 1/1 | 0 |
| 264 | `parse_response-b-declinable` | b | `understand/runs.py:443` | a model may abstain with any cause | 1 | A1:1 | 1/1 | 0 |
| 265 | `parse_response-c-detailcap` | c | `understand/runs.py:461` | a model's abstention detail is not capped | 2 | A1:2 | 0/0 | 0 |
| 266 | `parse_response-b-u2leaves` | b | `understand/runs.py:463` | u2 parsed against no taxonomy release | 1 | A1:1 | 1/1 | 0 |
| 267 | `parse_response-c-lawkind` | c | `understand/runs.py:472` | an off-contract claim is never named a law refusal | 4 | A1:3 | 1/1 | 0 |
| 268 | `parse_response-b-leaf` | b | `understand/runs.py:474` | a leaf outside the ratified release is accepted | 1 | A1:1 | 1/1 | 0 |
| 269 | `parse_response-b-invalidabstain` | b | `understand/runs.py:440` | a malformed abstention raises instead of abstaining | 2 | A1:2 | 1/1 | 0 |
| 270 | `_slice_already_shredded-c` | c | `understand/runs.py:547` | a shredded slice reads as live | 4 | A1:1 | 1/1 | 0 |
| 271 | `record_step-b-step` | b | `understand/runs.py:596` | an unknown U-step is recorded | 1 | A1:1 | 1/1 | 0 |
| 272 | `record_step-b-refs` | b | `understand/runs.py:604` | a run with no source refs is recorded | 1 | A1:1 | 1/1 | 0 |
| 273 | `record_step-c-withheldmark` | c | `understand/runs.py:613` | the withheld-fields marker is not written | 14 | A1:8 | 4/4 | 0 |
| 274 | `record_step-c-confidence` | c | `understand/runs.py:618` | confidence not stored on the run | 14 | A1:8 A2:2 C:4 | 0/0 | 0 |
| 275 | `record_step-c-shredded` | c | `understand/runs.py:630` | prose re-files under a shredded key | 1 | A1:1 | 1/1 | 0 |
| 276 | `record_step-d-commitment` | d | `understand/runs.py:663` | the prose commitment is not sealed | 4 | A1:1 | 1/1 | 0 |
| 277 | `record_step-d-aiprose` | d | `understand/runs.py:683` | the prose row is never written | 4 | A1:1 | 4/4 | 0 |
| 278 | `record_step-c-prompthash` | c | `understand/runs.py:678` | the run's prompt hash is of nothing | 14 | A1:8 B1:2 | 4/4 | 0 |
| 279 | `record_step-c-sourcerefs` | c | `understand/runs.py:680` | source_refs recorded as input_refs | 14 | A1:8 | 1/1 | 0 |
| 280 | `record_step-c-literal` | c | `understand/runs.py:713` | an abstention sealed as step_completed | 14 | A1:8 B1:2 | 6/5 | 1 |
| 281 | `record_step-c-cause` | c | `understand/runs.py:708` | an abstention's cause not sealed | 13 | A1:8 B1:2 | 5/5 | 0 |
| 282 | `record_step-c-actor` | c | `understand/runs.py:707` | the sealed actor does not name the run | 14 | A1:8 B1:2 | 1/1 | 0 |
| 283 | `record_step-c-served` | c | `understand/runs.py:702` | sealed model_served echoes the request | 14 | A1:8 A2:2 C:4 | 1/0 | 0 |
| 284 | `_month_window-c-dec` | c | `understand/spend.py:99` | December's window breaks (no year rollover) | 15 | A1:8 A2:2 C:5 | 0/0 | 0 |
| 285 | `_month_window-c-next` | c | `understand/spend.py:102` | the month window ends on the 28th | 15 | A1:8 A2:2 C:5 | 0/0 | 0 |
| 286 | `_ceiling-c-order` | c | `understand/spend.py:120` | in/out fallback rates swapped | 15 | A1:8 B1:2 | 6/6 | 0 |
| 287 | `_priced_spend-c-authority` | c | `understand/spend.py:167` | unratified prices price the spend | 15 | A1:8 A2:2 C:5 | 0/0 | 0 |
| 288 | `_priced_spend-c-provider` | c | `understand/spend.py:168` | a provider-less run priced by a row | 15 | A1:8 A2:2 C:5 | 0/0 | 0 |
| 289 | `_priced_spend-c-window` | c | `understand/spend.py:173` | spend counts every month | 15 | A1:8 | 1/1 | 0 |
| 290 | `_priced_spend-c-tenant` | c | `understand/spend.py:172` | spend counts every tenant's runs | 15 | A1:8 B1:2 | 4/4 | 0 |
| 291 | `_priced_spend-c-outrate` | c | `understand/spend.py:162` | output tokens priced at the input rate | 15 | A1:8 | 1/1 | 0 |
| 292 | `spend_this_month-c-rates` | c | `understand/spend.py:188` | the ceiling's usd_month used as the input rate | 5 | A1:3 | 4/4 | 0 |
| 293 | `spend_ceiling_reached-c-ge` | c | `understand/spend.py:205` | spend exactly at the ceiling not refused | 15 | A1:8 A2:2 C:5 | 0/0 | 0 |
| 294 | `spend_ceiling_reached-c-noceiling` | c | `understand/spend.py:200` | no ceiling row reads as reached | 15 | A1:8 B1:2 | 1/1 | 0 |
| 295 | `load_release-b-unknown` | b | `understand/taxonomy.py:76` | an unknown release id is not refused | 1 | A1:1 | 0/0 | 0 |
| 296 | `load_release-c-kind` | c | `understand/taxonomy.py:74` | a non-taxonomy release loads as a taxonomy | 13 | A1:7 A2:2 C:4 | 0/0 | 0 |
| 297 | `load_release-b-empty` | b | `understand/taxonomy.py:84` | a leafless release is not refused | 0 | ∅ | 0/0 | 0 |
| 298 | `routes_to_a_team-c` | c | `understand/taxonomy.py:100` | an unknown leaf routes to a team | 11 | A1:7 B1:2 | 1/1 | 0 |
| 299 | `_spawn-c-sync` | c | `understand/pipeline.py:314` | a U-step runs synchronously (the budget cannot abandon it) | 12 | A1:7 A2:2 C:3 +rerun | 12/12 | 0 |
| 300 | `_run_step-d-dispatched` | d | `understand/pipeline.py:319` | a dispatched step is not marked dispatched | 12 | A1:7 B1:2 | 3/3 | 0 |
| 301 | `_run_step-c-promptchars` | c | `understand/pipeline.py:320` | the paid-for prompt size is not recorded | 12 | A1:7 | 1/1 | 0 |
| 302 | `_run_step-d-lastprogress` | d | `understand/pipeline.py:326` | progress does not re-arm the liveness budget | 9 | A1:6 | 2/2 | 0 |
| 303 | `_run_step-d-firstprogress` | d | `understand/pipeline.py:324` | first progress is not recorded | 9 | A1:6 A2:2 C:1 | 0/0 | 0 |
| 304 | `_run_step-c-tokens` | c | `understand/pipeline.py:336` | the provider's token count is dropped | 3 | A1:2 | 2/2 | 0 |
| 305 | `_run_step-c-served` | c | `understand/pipeline.py:342` | the served model echo is dropped | 3 | A1:2 C:1 | 1/0 | 0 |
| 306 | `_run_step-c-outchars` | c | `understand/pipeline.py:352` | a truncated stream's output size is not estimated | 2 | A1:2 | 1/1 | 0 |
| 307 | `_run_step-e-exc` | e | `understand/pipeline.py:346` | a step's exception is swallowed | 5 | A1:3 | 3/3 | 0 |
| 308 | `ProviderHealth.record-c-window` | c | `understand/pipeline.py:414` | the in-process breaker window never trims | 9 | A1:7 | 2/2 | 0 |
| 309 | `ProviderHealth.record-c-probing` | c | `understand/pipeline.py:414` | a recorded outcome does not end the probe | 9 | A1:7 | 2/2 | 0 |
| 310 | `ProviderHealth.record-c-floor` | c | `understand/pipeline.py:416` | the breaker opens below min_samples | 9 | A1:7 | 2/2 | 0 |
| 311 | `ProviderHealth.record-c-slow` | c | `understand/pipeline.py:426` | slow successes do not count (in-process breaker) | 8 | A1:6 | 1/1 | 0 |
| 312 | `ProviderHealth.record-c-rate` | c | `understand/pipeline.py:428` | breaker threshold off by one (>= -> >) | 8 | A1:6 A2:2 | 0/0 | 0 |
| 313 | `ProviderHealth.record-d-open` | d | `understand/pipeline.py:435` | the in-process breaker never opens | 3 | A1:2 | 17/17 | 0 |
| 314 | `ProviderHealth.record-d-close` | d | `understand/pipeline.py:436` | a recovered provider never closes the breaker | 8 | A1:6 | 3/3 | 0 |
| 315 | `ProviderHealth.is_open-c` | c | `understand/pipeline.py:445` | is_open always reads closed | 1 | A1:1 | 10/10 | 0 |
| 316 | `ProviderHealth.admit-c-window` | c | `understand/pipeline.py:459` | an open breaker admits a probe immediately | 3 | A1:2 | 5/5 | 0 |
| 317 | `ProviderHealth.admit-c-probing` | c | `understand/pipeline.py:464` | a second probe admitted while one is live | 1 | A1:1 | 2/2 | 0 |
| 318 | `ProviderHealth.admit-d-lease` | d | `understand/pipeline.py:466` | the probe lease is not taken | 1 | A1:1 | 2/2 | 0 |
| 319 | `ProviderHealth.release_probe-d` | d | `understand/pipeline.py:476` | release_probe keeps the lease | 1 | A1:1 | 1/1 | 0 |
| 320 | `_ms-c` | c | `understand/pipeline.py:481` | latency recorded in seconds, not ms | 1 | A1:1 | 0/0 | 0 |
| 321 | `_wait_alive-c-live` | c | `understand/pipeline.py:524` | first-progress budget is the hard timeout | 13 | A1:8 B1:2 | 6/6 | 0 |
| 322 | `_wait_alive-c-deadline` | c | `understand/pipeline.py:535` | the card deadline never abandons a step | 1 | A1:1 | 5/5 | 0 |
| 323 | `_wait_alive-c-rearm` | c | `understand/pipeline.py:538` | progress never re-arms the first-progress budget | 1 | A1:1 | 3/3 | 0 |
| 324 | `_wait_alive-c-cause` | c | `understand/pipeline.py:542` | expiry causes swapped | 1 | A1:1 | 5/5 | 0 |
| 325 | `_await_round-c-abandon` | c | `understand/pipeline.py:586` | a step at the card deadline is sealed as an abstention, not awaited | 1 | A1:1 | 4/4 | 0 |
| 326 | `_await_round-d-expiredrecord` | d | `understand/pipeline.py:594` | an expired step is not recorded against the provider | 1 | A1:1 | 2/2 | 0 |
| 327 | `_await_round-d-abortrecord` | d | `understand/pipeline.py:605` | an aborted call is not recorded against the provider | 2 | A1:2 | 0/0 | 0 |
| 328 | `_await_round-b-unmodelled` | b | `understand/pipeline.py:621` | an unmodelled abort cause is sealed as its own word | 0 | ∅ | 0/0 | 0 |
| 329 | `_await_round-c-abortcause` | c | `understand/pipeline.py:626` | an abort's cause is flattened to transport_error | 2 | A1:2 | 1/1 | 0 |
| 330 | `_await_round-c-streamkind` | c | `understand/pipeline.py:638` | a provider stream error's kind is not sealed | 1 | A1:1 | 1/1 | 0 |
| 331 | `_await_round-c-truncated` | c | `understand/pipeline.py:645` | a truncation is not named truncated | 2 | A1:2 | 1/1 | 0 |
| 332 | `_await_round-c-genericdetail` | c | `understand/pipeline.py:659` | an unknown step failure is not named | 4 | A1:2 | 2/2 | 0 |
| 333 | `_await_round-c-answered` | c | `understand/pipeline.py:677` | an invalid output counts as a healthy answer | 12 | A1:7 | 1/1 | 0 |
| 334 | `_structurally_skipped-c` | c | `understand/pipeline.py:696` | any not_dispatched step counts as structurally skipped | 12 | A1:7 B1:2 | 1/1 | 0 |
| 335 | `_needs_an_operator-c-abstained` | c | `understand/pipeline.py:727` | an abstention does not send the card to a human | 9 | A1:6 | 11/11 | 0 |
| 336 | `_needs_an_operator-c-leaf` | c | `understand/pipeline.py:738` | a non-routing leaf does not need an operator | 11 | A1:7 B1:2 | 3/3 | 0 |
| 337 | `_needs_an_operator-c-confidence` | c | `understand/pipeline.py:738` | a low-confidence U2 does not need an operator | 11 | A1:7 | 2/2 | 0 |
| 338 | `_needs_an_operator-c-u3` | c | `understand/pipeline.py:741` | an ambiguous U3 does not need an operator | 1 | A1:1 | 5/5 | 0 |
| 339 | `_ambiguous-c-nomatch` | c | `understand/pipeline.py:754` | an empty candidate list is not ambiguous | 11 | A1:7 B1:2 | 2/2 | 0 |
| 340 | `_ambiguous-c-single` | c | `understand/pipeline.py:757` | one candidate reads as ambiguous | 11 | A1:7 B1:2 | 1/1 | 0 |
| 341 | `_ambiguous-c-gap` | c | `understand/pipeline.py:759` | the candidate gap is ignored | 11 | A1:7 | 2/2 | 0 |
| 342 | `_ambiguous-c-rankorder` | c | `understand/pipeline.py:756` | candidates ordered worst-first | 11 | A1:7 B1:2 | 23/17 | 5 |
| 343 | `_may_be_in_danger-c-emergency` | c | `understand/pipeline.py:836` | U1's emergency_like is ignored | 3 | A1:2 | 1/1 | 0 |
| 344 | `_may_be_in_danger-c-urgency` | c | `understand/pipeline.py:837` | urgent no longer means may-be-in-danger | 3 | A1:2 | 1/1 | 0 |
| 345 | `_no_question-c` | c | `understand/pipeline.py:891` | a clarifying question is never withheld from someone in danger | 12 | A1:7 | 1/1 | 0 |
| 346 | `_graph_release-b` | b | `understand/pipeline.py:934` | U3 naming another graph release is accepted | 1 | A1:1 | 2/2 | 0 |
| 347 | `_graph_release-c-step` | c | `understand/pipeline.py:932` | the graph-release check never runs | 11 | A1:7 | 2/2 | 0 |
| 348 | `_identifier-b-person` | b | `understand/pipeline.py:1132` | a U3/U8 identifier shaped like a person's address passes | 1 | A1:1 | 4/4 | 0 |
| 349 | `_identifier-b-unknown` | b | `understand/pipeline.py:1142` | an identifier not on the campus list passes | 2 | A1:2 | 4/4 | 0 |
| 350 | `_identifier-c-u8` | c | `understand/pipeline.py:1115` | U8's affected entities are not checked | 11 | A1:7 | 3/3 | 0 |
| 351 | `_gated-c` | c | `understand/pipeline.py:1160` | a not-campus-relevant U1 does not gate | 12 | A1:7 B1:2 | 3/3 | 0 |
| 352 | `_card_lease-b-autocommit` | b | `understand/pipeline.py:1256` | the pass runs on a non-autocommit/busy connection | 1 | A1:1 | 2/2 | 0 |
| 353 | `_card_lease-f-lease` | f | `understand/pipeline.py:1269` | a second concurrent pass on one card is admitted | 1 | A1:1 | 1/1 | 0 |
| 354 | `_card_lease-d-unlock` | d | `understand/pipeline.py:1284` | the card lease is never released | 12 | A1:7 | 1/1 | 0 |
| 355 | `_round_prompts-b-type` | b | `understand/pipeline.py:1349` | a lazy builder may return a non-prompt | 0 | ∅ | 0/0 | 0 |
| 356 | `_round_prompts-b-missing` | b | `understand/pipeline.py:1353` | a round with a missing prompt proceeds | 0 | ∅ | 0/0 | 0 |
| 357 | `_round_prompts-d-pii` | d | `understand/pipeline.py:1357` | built prompts are not scanned for person-data | 12 | A1:7 A2:2 | 1/1 | 0 |
| 358 | `_round_prompts-c-deepcopy` | c | `understand/pipeline.py:1348` | the builder receives the live claims (not a copy) | 5 | A1:2 B1:1 | 1/1 | 0 |
| 359 | `_pii_view-c-system` | c | `understand/pipeline.py:1380` | a Prompt's system turn is not scanned | 5 | A1:2 A2:2 | 1/1 | 0 |
| 360 | `_pii_view-c-user` | c | `understand/pipeline.py:1381` | a Prompt's user turn is not scanned | 5 | A1:2 A2:2 | 1/1 | 0 |
| 361 | `run_pipeline-e-land` | e | `understand/pipeline.py:1427` | a pass that raises does not land the card for a human | 2 | A1:1 A2:1 | 1/1 | 0 |
| 362 | `run_pipeline-e-swallow` | e | `understand/pipeline.py:1427` | a pass that raises is swallowed | 2 | A1:1 | 1/1 | 0 |
| 363 | `_land_for_a_human-c-route` | c | `understand/pipeline.py:1489` | a failed pass does not move the card to triage_review | 2 | A1:1 A2:1 | 1/1 | 0 |
| 364 | `_land_the_card-d-event` | d | `understand/pipeline.py:1512` | the deadline landing is sealed under the wrong literal | 1 | A1:1 | 1/1 | 0 |
| 365 | `_land_the_card-d-move` | d | `understand/pipeline.py:1517` | the deadline landing does not move the card | 1 | A1:1 | 6/6 | 0 |
| 366 | `_run_pass-b-missing` | b | `understand/pipeline.py:1572` | a pass with a missing prompt proceeds | 1 | A1:1 | 0/0 | 0 |
| 367 | `_run_pass-d-pii` | d | `understand/pipeline.py:1594` | prompts/input refs are not scanned before the pass | 12 | A1:7 A2:2 | 2/2 | 0 |
| 368 | `_run_pass-d-enter` | d | `understand/pipeline.py:1599` | the card never enters understanding | 12 | A1:7 B1:2 | 68/60 | 5 |
| 369 | `_run_pass-c-spend` | c | `understand/pipeline.py:1647` | the spend ceiling does not stop the pass | 2 | A1:1 | 1/1 | 0 |
| 370 | `_run_pass-c-noinput` | c | `understand/pipeline.py:1707` | a step with no input is dispatched anyway | 12 | A1:7 B1:2 | 13/10 | 1 |
| 371 | `_run_pass-b-breaker` | b | `understand/pipeline.py:1721` | an open breaker does not stop dispatch | 4 | A1:3 | 5/5 | 0 |
| 372 | `_run_pass-d-probeholder` | d | `understand/pipeline.py:1725` | the probe holder is not tracked | 1 | A1:1 | 1/1 | 0 |
| 373 | `_run_pass-e-spawnprobe` | e | `understand/pipeline.py:1734` | a failed spawn keeps the probe lease | 1 | A1:1 | 1/1 | 0 |
| 374 | `_run_pass-c-nodeadline` | c | `understand/pipeline.py:1742` | the card-landing deadline is never armed | 12 | A1:7 | 4/4 | 0 |
| 375 | `_run_pass-d-landcard` | d | `understand/pipeline.py:1753` | the card is not landed at the deadline | 1 | A1:1 | 4/4 | 0 |
| 376 | `_run_pass-c-graphcheck` | c | `understand/pipeline.py:1773` | the graph-release check is skipped | 12 | A1:7 | 2/2 | 0 |
| 377 | `_run_pass-c-listcheck` | c | `understand/pipeline.py:1778` | the campus-list check is skipped | 12 | A1:7 | 7/7 | 0 |
| 378 | `_run_pass-c-estimate` | c | `understand/pipeline.py:1819` | unreported tokens are not estimated | 12 | A1:7 | 3/3 | 0 |
| 379 | `_run_pass-c-mismatch` | c | `understand/pipeline.py:1836` | a served-model mismatch is not recorded | 1 | C:1 | 1/0 | 0 |
| 380 | `_run_pass-c-degraded` | c | `understand/pipeline.py:1847` | an abstained step is not counted degraded | 12 | A1:7 B1:2 | 7/7 | 0 |
| 381 | `_run_pass-c-gate` | c | `understand/pipeline.py:1854` | the U1 gate does not stop later rounds | 5 | A1:3 | 7/7 | 0 |
| 382 | `_run_pass-c-literal` | c | `understand/pipeline.py:1867` | a degraded pass is sealed completed | 12 | A1:7 | 5/5 | 0 |
| 383 | `_run_pass-c-route` | c | `understand/pipeline.py:1872` | a pass needing an operator continues | 12 | A1:7 | 18/18 | 0 |
| 384 | `_run_pass-c-clarify` | c | `understand/pipeline.py:1876` | clarify_responder_only never sealed | 12 | A1:7 | 1/1 | 0 |
| 385 | `_seal-c-taxref` | c | `understand/pipeline.py:1910` | U2's run does not cite its taxonomy release | 12 | A1:7 | 1/1 | 0 |
| 386 | `_seal-c-latency` | c | `understand/pipeline.py:1916` | a step's latency is not recorded | 12 | A1:7 | 1/1 | 0 |
| 387 | `enter_understanding-b-missing` | b | `understand/pipeline.py:1971` | a missing card is not refused by name | 1 | A1:1 | 1/1 | 0 |
| 388 | `enter_understanding-b-state` | b | `understand/pipeline.py:1973` | the pass starts on a card further along | 1 | A1:1 | 1/1 | 0 |
| 389 | `_seal_pipeline-c-cause` | c | `understand/pipeline.py:2004` | the degraded causes are not sealed | 9 | A1:6 | 2/2 | 0 |
| 390 | `_seal_pipeline-c-clarify` | c | `understand/pipeline.py:2006` | clarify_responder_only not sealed | 3 | A1:2 | 1/1 | 0 |
| 391 | `_seal_pipeline-c-mismatch` | c | `understand/pipeline.py:2018` | model_served_mismatch not sealed | 1 | C:1 | 1/0 | 0 |
| 392 | `_seal_pipeline-c-buildfailed` | c | `understand/pipeline.py:2033` | build_failed not sealed | 2 | A1:1 A2:1 | 1/1 | 0 |
| 393 | `_seal_pipeline-c-needsop` | c | `understand/pipeline.py:2002` | needs_operator always False | 12 | A1:7 | 1/1 | 0 |
| 394 | `_seal_pipeline-c-gated` | c | `understand/pipeline.py:1990` | gated_at_u1 always False | 12 | A1:7 A2:2 C:3 | 0/0 | 0 |
| 395 | `_seal_pipeline-d-move` | d | `understand/pipeline.py:2051` | a triage_review route does not move the card | 9 | A1:6 | 6/6 | 0 |
| 396 | `BUDGETS-c-minconf` | c | `understand/pipeline.py:116` | min_confidence 0.4 -> 0 | 11 | A1:7 | 2/2 | 0 |
| 397 | `BUDGETS-c-gap` | c | `understand/pipeline.py:121` | min_candidate_gap 0.15 -> 0 | 11 | A1:7 | 2/2 | 0 |
| 398 | `BUDGETS-c-landing` | c | `understand/pipeline.py:107` | card landing deadline 4.5 s -> 45 s | 12 | A1:7 | 2/2 | 0 |
| 399 | `BREAKER-c-minsamples` | c | `understand/pipeline.py:134` | breaker min_samples 4 -> 40 | 16 | A1:11 | 7/7 | 0 |
| 400 | `BREAKER-c-latency` | c | `understand/pipeline.py:154` | slow-call threshold effectively removed | 15 | A1:10 | 2/2 | 0 |
| 401 | `ROUNDS-c-u1alone` | c | `understand/pipeline.py:170` | U1 does not run alone before the gate | 16 | A1:8 | 6/6 | 0 |
| 402 | `STEPS_WITHOUT_AN_INPUT-c` | c | `understand/pipeline.py:198` | U5 dispatched with no candidate list | 12 | A1:7 B1:2 | 14/11 | 1 |
| 403 | `ALLOWED_CHANNELS-c-sms` | c | `intake/damper.py:426` | the damper's channel vocabulary loses member_sms | 12 | A1:6 B1:2 B2:2 | 22/7 | 3 |
| 404 | `PRIORITY_ORDER-c-order` | c | `intake/intake.py:33` | the law order swaps its first two lanes | 15 | A1:7 B1:2 B2:2 | 2/2 | 0 |
| 405 | `STEPS-c-u8` | c | `understand/contracts.py:64` | the step vocabulary loses u8 | 14 | A1:8 B1:2 | 96/86 | 5 |
| 406 | `_withhold_prose-c` | c | `understand/runs.py:259` | the prose filter's wrapper withholds nothing | 3 | A1:2 | 1/1 | 0 |
| 407 | `DbProviderHealth.__init__-c-key` | c | `understand/health_store.py:91` | the durable breaker ignores the routed provider key | 11 | A1:5 B1:2 B2:2 | 9/7 | 0 |
| 408 | `_Watchdog.start-d` | d | `understand/client.py:218` | the watchdog thread never starts | 4 | A1:3 C:1 +rerun | 9/9 | 0 |
| 409 | `U7-c-issue` | c | `understand/contracts.py:310` | a U7 packet with an empty issue description passes | 14 | A1:8 A2:2 C:4 | 0/0 | 0 |
| 410 | `NoRatifiedRoute-c-base` | c | `understand/router.py:75` | no-ratified-route is no longer a LookupError | 7 | A1:1 C:6 | 0/0 | 0 |
| 411 | `_drain_locked-c-fifo` | c | `intake/damper.py:522` | same-lane rows claimed in no particular order (FIFO dropped) | 12 | A1:6 B1:2 B2:2 | 2/2 | 0 |
| 412 | `BURST-c-window` | c | `intake/damper.py:108` | the burst key's clock is 1,000 hours, not 60 s | 10 | A1:5 B1:2 B2:2 | 1/1 | 0 |
| 413 | `run_pipeline-c-defaultrelease` | c | `understand/pipeline.py:1390` | run_pipeline defaults the taxonomy release a caller forgot | 3 | A1:2 | 1/1 | 0 |
| 414 | `run_pipeline-c-defaultmodel` | c | `understand/pipeline.py:1389` | run_pipeline defaults the model pin a caller forgot | 2 | A1:2 | 2/2 | 0 |
| 415 | `_ALLOWED_TIERS-c-damper` | c | `intake/damper.py:432` | the damper's tier vocabulary loses email_domain_verified | 12 | A1:6 B1:2 B2:2 | 1/1 | 0 |
| 416 | `OPENAI_COMPAT-c-order` | c | `understand/client.py:487` | the OpenAI adapter triple is wired out of order | 4 | A1:3 | 2/2 | 0 |
| 417 | `openai_is_progress-c-nondict` | c | `understand/client.py:413` | a non-object frame counts as progress | 1 | A1:1 | 1/1 | 0 |
| 418 | `openai_error_of-c-length` | c | `understand/client.py:474` | a length-truncated completion is read as a transport error | 1 | A1:1 | 1/1 | 0 |
| 419 | `openai_error_of-c-errnull` | c | `understand/client.py:464` | an `error: null` on a healthy chunk is read as a failure | 1 | A1:1 | 1/1 | 0 |
| 420 | `openai_error_of-e-garbage` | e | `understand/client.py:477` | an unparseable frame is read as an error | 1 | A1:1 | 2/2 | 0 |
| 421 | `stream_call-c-refused` | c | `understand/client.py:673` | a refused connection is dressed as our own timeout | 2 | A1:1 | 1/1 | 0 |
| 422 | `_assemble_openai-c-order` | c | `understand/provider.py:207` | the legacy usage home beats the standard one | 2 | A1:2 | 1/1 | 0 |
| 423 | `_assemble_openai-c-negout` | c | `understand/provider.py:215` | negative/bool completion_tokens accepted | 1 | A1:1 | 1/1 | 0 |
| 424 | `_assemble_openai-c-stringify` | c | `understand/provider.py:201` | non-string content is stringified into the answer | 2 | A1:2 | 1/1 | 0 |
| 425 | `make_openai_compat_call-c-effortnone` | c | `understand/provider.py:268` | reasoning_effort sent as null when not set | 2 | A1:2 | 1/1 | 0 |
| 426 | `prompt_hash-c-baretag` | c | `understand/runs.py:217` | the bare-string prompt path is domain-tagged (every sealed digest moves) | 14 | A1:8 B1:2 | 3/3 | 0 |
| 427 | `intake_report-c-defaultpriority` | c | `intake/intake.py:39` | intake_report silently defaults a missing tier to normal | 1 | A1:1 | 1/1 | 0 |
