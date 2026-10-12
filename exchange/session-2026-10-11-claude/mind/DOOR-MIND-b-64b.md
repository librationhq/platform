*Saved verbatim by the orchestrating hand from worker 5001's SubagentHandback message (DOOR-MIND-b, the ruling-64(b) vantage over the mind on Claude; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:52 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5001: ruling 64(b), the third vantage over the mind unit (M-MIND, maker 4975)

**Subject:** branch `claude/mind-claude-4975` at `0deb5b21df2d4ebb9f886d9fc5704c6b361c5cbb`, one commit over main `a2eed0dfb` (merge-base `a2eed0dfb42a3416b5ef437168285d245d555c81`). Worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/mind-claude-4975`.
**Clock (`date`, IST):** opened Sun Oct 11 16:18:47 2026, closed 16:49:07.
**Subject state:** HEAD `0deb5b21d…` and porcelain 0 at the start; HEAD `0deb5b21df2d4ebb9f886d9fc5704c6b361c5cbb` and porcelain 0 at the end. I wrote nothing in any worktree.
**Docker:** containers whose name carries 5001: 0 before, 0 after (`docker ps -a --format '{{.Names}}' | grep -c 5001`).
**Scratch:** `/private/tmp/claude-501/5001/` held a `git archive` export of 0deb5b21d with the walled paths excluded (I checked that `sheets/`, `exchange/founder-lane/` and `exchange/sealed-lane/` were absent; `find` returned no `*DOSSIER*`, `.env` or `crucible/ANSWERS*`). Every sabotage was driven there and each file was restored from git. The driver printed "equal to 0deb5b21d: True" every time. The directory is deleted, and `ls` confirms it is gone.
**Interpreter:** local Python 3.14.3. CI uses 3.12, which I did not run.

**Answer to ruling 64(b), in short:** the unit removes, weakens or silently changes no existing check. Three of its new checks can be bypassed, and one is vacuous with respect to the ruling's words (A1, A3, A4, A5). I drove each case. In every one the product behaves correctly, so each is a witness gap, not a defect. The unit introduces none of the product gaps I found (A2, A6–A8).

**(1) What changed, and what existing tests read it.**
- `git diff --name-only a2eed0dfb 0deb5b21d -- packages/spine/tests evals tools scripts .github` prints exactly `evals/mind_cost.py` and `packages/spine/tests/test_mind_claude.py`. `--name-status` shows both as `A` (new). The whole diff is 7 files: M `ARCHITECTURE_MAP.md`, A `evals/mind_cost.py`, M `exchange/PROVISIONAL_SETTINGS.md`, A `packages/spine/tests/test_mind_claude.py`, M `pipeline.py`, M `router.py`, M `worker.py`. No existing test module changed: confirmed.
- **Docstring-blind AST comparison** (I blanked the docstrings, then compared top-level nodes, a2eed0dfb against 0deb5b21d):
  - `pipeline.py`: no node changed. The change is docstring-only.
  - `router.py`: no node changed. Four assignments were added (`CLAUDE_FIRST_PASS`, `CLAUDE_UNDERSTANDING`, `FIRST_PASS_STEPS`, `CLAUDE_PUBLISHED_USD_PER_MTOK`).
  - `worker.py`: three nodes changed (`_ingredients`, `assemble_understanding`, `main`) and two imports were added (`STEPS`, `spend_ceiling_reached`). `understanding_gaps` is unchanged apart from its docstring.
- **Sealed set and pins:** none of the 7 files is in `tools/session.py`'s `SEALED` list (12 entries, read with `ast.literal_eval`). `evals/check_pins.py`, `tools/session.py` and `evals/run_evals.py` name none of the three production files.
- **Importers.** Definition: files under `packages/spine/tests`, `evals`, `tools`, `scripts` and `.github` at 0deb5b21d matching `git grep -l -E "understand\.router|understand import .*router|understand\.pipeline|understand import .*pipeline|spine\.worker|spine import .*worker"`, excluding the two `evals/records/` data files. Result: **48 files, 2 of them new, so 46 existing.**
- **Existing files that touch the changed functions.** Definition: `git grep -c -E "assemble_understanding|understanding_gaps|_ingredients"`. Result: **8 existing files**, plus `test_mind_claude.py`. `.model_for(` on an assembled mind appears only in `test_model_routing` (2) and `test_mind_claude` (1). For each existing file, what it asserts, and whether a behaviour change could pass it:
  - **`test_model_routing`** (17 tests, run, OK). On the shipped table it asserts the exact `understanding_gaps` lists: `[FW_KEY_ENV]`, then `[]` with a key. On a bare campus: `[fallback key, "model route (awaiting ratification)"]`, then `[FW key, "model price (awaiting his number)"]`. It asserts `UnknownProvider` for an openrouter wildcard. For `assemble_understanding` it asserts `build_call` is called once with provider fireworks and the seed model, that `model_for("u1")` and `model_for("u8")` both equal the seed pair, and that `health.provider` is fireworks. **Every one of these legs runs on a table that holds only a wildcard.** The single step-row test (`test_a_STEP_SPECIFIC_ratified_route_BEATS_the_wildcard`: u2 on anthropic over a fireworks wildcard) asserts only `route_in_force`. Under this unit that same table makes `understanding_gaps` raise `ValueError`. That is a stricter, loud change no existing test sees (A9). The per-step behaviour itself is invisible to this module; only `test_mind_claude` witnesses it.
  - **`test_living_loop`** (20 tests, run, OK). Every assembler leg uses the explicit-model path, `model=("fictional-sonnet","alias")`, which keeps the old shape: one pair for all steps, one call. It asserts the malformed-model refusal on 4 shapes, which still raises through the per-pair loop; the shipped-campus gaps `[routed_key, "calendar_window"]`; the ceiling leg (8 `spend_ceiling` abstentions, `needs_operator`); and `worker.main(["--once"])` at :1776. That `main` run has no key, so it returns `None` at the gap, before the new spend read. A change confined to the routed multi-model branch passes this module untouched.
  - **`test_reason_visible`** calls `_ingredients(conn, "a-model-the-witness-names", None)` on the explicit-model branch (`routes` is None). Its three-way unpack still holds. It asserts the invisible-key gap. Not run; reasoned from the source only.
  - **Comment or scan only, unaffected:** `test_health_seam` (docstring mention), `test_pipeline` (comment at :2809; 82 tests, run, OK), `test_tranche_stop_law` (source scan of `evals/tranche/run_tranche.py`, which is unchanged), and `tests/__init__.py` (prose).
  - **`evals/tranche/run_tranche.py`** is a caller on the wildcard path. A table naming two providers would now make it raise.
  - **Tests that drive `main`, none run:** `test_worker_seams`, `test_journey_4_maintainer_recovers` and `test_process_export`. All three boot with no provider key: journey 4 pops the routed key at :239, and the other two contain 0 key-env references. So `assemble_understanding` returns `None` at the gap before the new boot read. Reasoned from the source only.

**(2) `test_mind_claude.py`: its witnesses and the sabotages.**
- **Inventory** (`ast` walk; calls whose name starts `assert` or `fail`, texts via `ast.unparse`): 6 tests holding **48 calls (43 distinct texts)**, plus 1 call in helpers (`_report`: `assertEqual(r.status_code, 200, r.text)`). Per test:
  - `ShippedCampus.test_the_SHIPPED_rows_change_NOTHING_one_call_and_its_own_key`: 6
  - `ClaudeCampus.test_THREE_REPORTS_…_KEY_stays_off_the_record`: 23
  - `test_the_MIND_answering_NORMAL_never_LOWERS_a_TRIPWIRE`: 5
  - `test_a_TRIPPED_breaker_is_SAID_at_boot_and_the_LEXICON_still_holds`: 7
  - `test_UNCONFIGURED_names_the_ANTHROPIC_key_and_builds_nothing`: 3
  - `test_an_UNPRICED_first_pass_or_a_SECOND_provider_REFUSES_the_mind`: 4
- **Sabotages.** Each was driven in the export with `SPINE_TEST_WORKER=5001` and the module run whole:

| id | sabotage (site) | result |
|---|---|---|
| a1 | lower the overlay when U1 `emergency_like` is False, in `_run_pass` before the route decision (pipeline merge) | RED, floor test only: `('tripwire_lexicon', 'none', 1) != ('tripwire_lexicon', 'engaged', 1)` |
| a2 | the same lowering in `walk.understand_and_route` after `run_pipeline` returns (worker write-back) | RED, floor test only, same message |
| a3 | `route/apply.py::_write` writes engaged→none on every routed write (the card's own state write) | RED, 2 failures: the THREE_REPORTS emergency lane and the floor test |
| **a4** | the a1 site, but keyed on U1 **`campus_relevant` is False** | **GREEN**: test_mind_claude `Ran 6 … OK`; test_journey_1_member_reports `Ran 1 … OK`; test_living_loop `Ran 20 … OK`; test_pipeline `Ran 82 … OK` |
| c0 | the maker's (c): `log.info` of the key in `assemble_understanding` | RED, THREE_REPORTS at :387 |
| **k1** | the key written to **stderr** in `assemble_understanding` | **GREEN** `Ran 6 … OK`; the fixture key occurred 4 times in captured stderr |
| k2 | the key appended to the routed `model_version`, which is sealed into `ai_runs` | RED through the `event_staging` check at :398 (`17 != 0`). A probe counted 8 `ai_runs` rows carrying it in `model_version`, 0 in the witness's columns |
| d0 | the maker's (d): the provider check disabled | RED: `ValueError not raised` |
| **d1** | the provider check narrowed to `{wildcard, u1}` | **GREEN** `Ran 6 … OK` |
| **c1** | `CLAUDE_FIRST_PASS = "claude-fable-5-1"` (the founder's two models collapsed onto the expensive one) | **GREEN** `Ran 6 … OK` |

- **(a) The floor.** The test that catches it is the floor test. It still catches a lowering at all three other sites (a1, a2, a3), because it reads `spine.cards` directly after the beat. It does not catch a lowering keyed on U1's other answer (a4).
  - On the unchanged export, a tripwire card ("Smell of gas…") whose U1 answer is `campus_relevant=False` lands at `('tripwire_lexicon', 'engaged', 'triage_review', 'none', 1)`, so the product holds. Under a4 it lands at `('tripwire_lexicon', 'none', 'triage_review', 'none', 1)`.
  - **No production guard refuses the lowering on its own.** Intake sets `overlay` only on the card INSERT (`intake/intake.py:113,148`). The damper's priority is re-floored by `intake_report`, but only at intake. The DB catalogue shows `spine.cards` has one user trigger, `card_hold_consistency` (holds, not overlay direction). The only overlay constraints are the value CHECK and `overlay_blocks_terminals` (0003). The statespec is Python, and raw SQL bypasses it, as a3 shows.
- **(b) The intake tier.** The test that catches the maker's sabotage is the floor test (and the THREE_REPORTS emergency lane). I did not reproduce the maker's exact sabotage, because its site was not named.
  - The at-rest gap is real and pre-existing. The catalogue shows `spine.reports` has **0 user triggers**. `spine_app` holds `INSERT, SELECT, UPDATE` on it (granted by `db/migrations/0116_the_role_that_rls_binds.sql:50`, `GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA spine TO spine_app`).
  - Driven as `spine_app`: `UPDATE spine.cards SET overlay='none'` returned rowcount 1, and `UPDATE spine.reports SET intake_priority='normal'` returned rowcount 1. The lane went from `('tripwire_lexicon','engaged','received','none',1)` to `('normal','none','received','none',3)`. That is A2.
- **(c) The key.** The test reads every record on the root logger (`_captured`), `json.dumps(out)`, `ai_runs.output || input_refs || prompt_hash`, and `event_staging.payload`. It reads neither stderr nor stdout (k1 passes; `worker.py` has 5 `print(` sites) nor the console. `grep -c -E "console|stderr|stdout|capsys|redirect_std"` on the module returns 0. A key placed in a sealed `ai_runs` column it does not read *was* caught, indirectly, through `event_staging` (k2).
- **(d) A second provider.** The test that catches it is `test_an_UNPRICED_first_pass_or_a_SECOND_provider_REFUSES_the_mind`. It seats only **u1** on fireworks (:481–483), so a check narrowed to u1 passes (d1). The unchanged product does refuse u4 on fireworks: probe output `REFUSED ValueError: the routes in force name more than ONE provider for one pass (anthropic, fireworks)…`.
  - **One provider named twice with different models**, driven on the unchanged export: u1 haiku plus u2 `claude-third-fixture` (priced) under a fable wildcard gives `gaps=[]`, calls built for `['claude-fable-5-1', 'claude-haiku-5-5', 'claude-third-fixture']`, `model_for` per step, `provider=anthropic`. That is admitted by design: one provider, one breaker, each pair priced by its own row.

**(3) The constants.**
- In production code, `CLAUDE_FIRST_PASS`, `CLAUDE_UNDERSTANDING` and `FIRST_PASS_STEPS` are referenced only in `router.py:79–95` and `evals/mind_cost.py:29–47`. No dispatch path reads them.
- The test's "u1 asks haiku, u2 onward ask fable" runs through rows the test seats itself (`test_mind_claude.py:252–253`, `_seat(…, model_id=HAIKU)` and `_seat(step=None, …, model_id=FABLE)`). Those rows feed the production routed path unchanged: `_ingredients` → `route_in_force` per step (`worker.py:2061`) → `assemble_understanding` → one call per model, with `model_for=lambda step: pairs[step]` (`worker.py:2251`). The double records `req["model"]` off the wire.
- So the product behaves the same from a seated table, with one difference: the witness hands in scripted prompts (`_prompt`), not the ratified builder.
- **A seated row naming fable for u1 is refused nowhere.** On the unchanged export it gives `gaps=[]` and one call, built for `claude-fable-5-1`, with `model_for u1=('claude-fable-5-1', …)`. Swapping the constant itself keeps the module green (c1).

**(4) The ceiling** (unchanged export, the fake double, the ceiling set to the month's spend plus two full reports, $0.3486927):
- Reports 0 and 1: `provider connections +7` each. The spend went $0.1744618 → $0.3486927, and `reached=True` after report 1.
- Reports 2 and 3: `provider connections +0`, `causes={'spend_ceiling'}`, lane `('normal','none','triage_review','none',3)`, `errors={}`. Every pass abstains to the triage queue.
- **A new tenant id:** `reached = False` while T1 reads `True`. The breaker is **per tenant** (`spend.py:172`, `WHERE a.tenant_id = %s`) over one global `ai_spend_ceiling` row.
- **A clock rolled back one month:** `reached = False`. `pipeline.py:1650` passes no `now`, so `spend.py:203` uses the process clock, while `ai_runs.created_at` defaults to the database's `now()` (`0004_intake_and_cures.sql:163`).
- **A row reset, as `spine_app`:**
  - `DELETE FROM spine.ai_runs`: refused, `InsufficientPrivilege`.
  - `UPDATE spine.ai_runs SET tokens_in=0…`: refused, `RaiseException: INSERT-only at rest…`.
  - `DELETE` of the ceiling row: refused, `InsufficientPrivilege`.
  - **`UPDATE` of the ceiling row with `usd_month` set to 1e9: `OK rowcount=1`, and afterwards `reached = False`.**
- Every pass reaches the model only through `_run_pass`, the only dispatch path: `run_pipeline` (`pipeline.py:1387`) is called from `walk.py:63` and `replay.py:154`, and the call site is `pipeline.py:329`.

**(5) `evals/mind_cost.py`.**
- It asserts nothing: 0 `assert` statements, and two `SystemExit` input guards (an unexpected column header, a missing COPY block).
- No runner or CI job reads it. `git grep mind_cost` finds only its own docstring, `exchange/PROVISIONAL_SETTINGS.md:198,202,203`, a comment in `test_mind_claude.py:59` and `router.py:77`.
- My read-only re-run exited 0 and reproduces the maker's figures exactly: `per report: mean $0.1745, median $0.1860, max $0.2790, min $0.0000`; `no estimated row: mean $0.1898 over 34 reports, max $0.2790`; `ceiling per report: $0.7080`; `ceiling per minute: $14.16; at the mean $3.49`; `reports per $200 month: 1146 … 1054`.

**(6) Modules, once each, on the subject worktree** (the brief's command, one module per shell call):

| module | result | wall (date to date) |
|---|---|---|
| test_mind_claude | `Ran 6 tests in 37.716s` · `OK` | 16:22:09–16:22:48 |
| test_model_routing | `Ran 17 tests in 40.357s` · `OK` | 16:23:10–16:23:51 |
| test_living_loop | `Ran 20 tests in 47.670s` · `OK` | 16:24:22–16:25:11 |
| test_pipeline | `Ran 82 tests in 74.923s` · `OK` | 16:25:34–16:26:49 |
| test_suite_integrity | `Ran 6 tests in 41.035s` · `OK` | 16:26:58–16:27:40 |

## BLOCKING

**None.**

## Advisory

- **A1. The floor witness covers one U1 answer, and a lowering keyed on the other one passes everything I ran (a4).**
  - Ruling 253's condition is "the mind can only add, never remove, a tripwire". The witness feeds the mind only `emergency_like=False, campus_relevant=True` (`test_mind_claude.py:405`). A lowering keyed on U1's `campus_relevant=False` passes test_mind_claude, test_journey_1_member_reports, test_living_loop and test_pipeline.
  - Journey 1's off-campus leg (`test_journey_1_member_reports.py:654–657`) sees `contact_attempted`, not `engaged`.
  - The product holds today: no understand path writes `overlay`. The floor rests on that discipline plus this witness.
  - Cure, for the orchestrator to dispatch: run the floor leg over U1's answer combinations (relevant × emergency) and U4 urgency, asserting overlay and tier after each.
- **A2. The tripwire's overlay and the intake tier can be changed at rest by the app role. This is pre-existing, not this unit.**
  - `spine.reports` has 0 user triggers. `spine.cards` has only `card_hold_consistency`. `spine_app` holds UPDATE on both (`0116_the_role_that_rls_binds.sql:50`).
  - Driven above: both UPDATEs returned rowcount 1, and the lane fell from tier 1/engaged to tier 3/none.
  - The maker named the intake half; the overlay half is the same class.
  - A schema guard against lowering `engaged`, or any `intake_priority` UPDATE, is a schema act with its own door. I name it for the hand.
- **A3. The key witness does not read stderr, stdout or the console.**
  - Writing the key to stderr passes (k1: the fixture key appeared 4 times in captured stderr; module OK).
  - The worker has 5 `print(` sites. `/api/console/health` is never called by the module.
  - Cure: capture `sys.stderr`/`sys.stdout` in the key leg, and read the console's health field.
- **A4. The second-provider witness seats only u1 (:481–483).** A check narrowed to `{wildcard, u1}` passes (d1). The product itself refuses u4 on a second provider (probe). Cure: seat a non-u1 step on fireworks in the same leg.
- **A5. Nothing pins or enforces the founder's two model names.**
  - Setting `CLAUDE_FIRST_PASS` to fable keeps the module green (c1), because the fixture seats whatever the constant says.
  - A seated u1 row naming fable is admitted (`gaps=[]`, one fable call). Ruling 253's "cheap first pass" therefore lives only in whoever seats the activation rows.
  - PS-104/PS-105 inherit the constants. The door on the activation (the live switch) should check the seated rows against ruling 253's words.
- **A6. The $200 breaker is per tenant, and paid review is not counted.**
  - Ruling 255: "The breaker trips at $200 per calendar month across the mind and any paid review". The code evaluates one global ceiling row against each tenant's spend separately (`spend.py:172`): a new tenant id read `reached=False` beside a tripped T1.
  - The maker disclosed the paid-review exclusion, not the per-tenant one. `PROVISIONAL_SETTINGS` calls the month's wall "the one dollar limiter".
  - This contradicts the ruling only once a second tenant runs. It is pre-existing. It is a fork for the hand to settle before the live switch, not a fix for a maker.
- **A7. The breaker uses two clocks (pre-existing).** The gate windows by the worker process's UTC clock (`pipeline.py:1650` → `spend.py:203`). Rows are stamped by the database clock (`0004:163`). Asking with a clock one month behind returns `False` over a tripped month.
- **A8. The app role can raise the ceiling (pre-existing).** `spine_app` UPDATE of `ai_spend_ceiling` succeeded (`usd_month` → 1e9, and `reached` went True→False). `send_policy_bump` moves the version, but nothing refuses. DELETE of the ceiling row and DELETE or UPDATE of `ai_runs` are refused.
- **A9. A table naming two providers now ends the whole worker at boot.**
  - `ValueError` is raised (`worker.py:2071–2072`) inside `main` before `run_forever` (`worker.py:2526–2533`), so every organ stops, not only the mind.
  - Before this unit, a step row on another provider was silently ignored.
  - This is loud and intended, with the existing precedent that `UnknownProvider` already raises at boot. Meanwhile the console's `mind` field, keyed by the wildcard's provider (`console_api.py:594–596`), would still read "configured".
- **A10. PS-105's per-minute bound depends on the default `--interval`, and ruling 255 says "rate limits".**
  - The bound holds only at the default (`worker.py:2461`). `--interval 0` is accepted ("0 beats without pause"), and then 20 passes a minute is not a bound.
  - The ruling's word is "rate limits". The unit records ceilings that no code enforces in dollars, as the maker says plainly (the `ponytail:` at `worker.py:2236–2240`). Whether "rate limits" requires enforcement is the hand's reading to make.
- **A11. `evals/mind_cost.py` gates nothing and no runner reads it.** Its figures are the maker's own script's output (THE_HANDOFF §3.4). This door re-ran it and matched every figure. I did not independently derive the published rates it uses (`router.py:92–95`).
- **A12. The witness borrows `test_living_loop`'s fixtures** (`FakeProvider`, `prepare_living_campus`, `_chunk`, `_frame`), so a change there moves this witness. Its two-model legs use scripted prompts, not the ratified builder.
- **A13. The boot-time breaker line through `main` is witnessed only by the direct `assemble_understanding(tenant_id=T1)` call.** Every test that drives `main` boots without a key. Reverting `main`'s `tenant_id=tenant_id` would, by my reading, pass every test. Not driven.

## Could not verify

- **The published rates** in `CLAUDE_PUBLISHED_USD_PER_MTOK`: $0.10/$0.50 for claude-haiku-5-5 and $10.00/$50.00 for claude-fable-5-1. I read no vendor page. The maker cites a cached reference table dated 2026-10-06.
- **Modules not run, reasoned from the source only:** test_reason_visible, test_worker_seams, test_journey_4_maintainer_recovers, test_process_export, test_health_seam, test_tranche_stop_law, and the rest of the 46 existing importers. The full oracle was not run (the never-line). Neither was CI on Python 3.12.
- **The maker's own intake-tier sabotage (b)** was not reproduced, because its site was not named. Only the at-rest gap was driven.
- **That a4 is caught nowhere in the full suite** is not established. It is established only for the four modules named in (2).
- **Live Claude behaviour** is out of reach of a door against a double: fable's thinking counted inside `max_tokens=2048`, its default effort, server-side fallbacks.
- **Disclosures, my own slips:**
  - A `git ls-tree` name listing printed file names under `sheets/` and per-directory counts for `exchange/founder-lane/` (4) and `exchange/sealed-lane/` (6). No walled file was opened, and the names are not reproduced here.
  - One `cd` into my scratch probes directory in a command chain, to edit my own probe file.
  - The fictional fixture key constant (`test_mind_claude.py:51`) appeared once in my tool output, in sabotage c0's assertion message. It is not reproduced here.
  - Two probe calls piped their output (`2>&1 | grep` and `| sed`), so those shell exits were the filter's. The evidence used is the per-target exit and `Ran …/OK/FAILED` lines.
  - My first importer grep used `\b`, which silently missed the `from packages.spine.understand import router` form. I re-ran it without `\b`, giving the 48 above.

SAFE
