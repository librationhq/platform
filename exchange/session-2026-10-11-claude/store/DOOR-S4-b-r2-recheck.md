*Saved verbatim by the orchestrating hand from worker 4875's second SubagentHandback message (the re-check at 830c3c157; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:40 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR-S4-b re-check (worker 4875): r2 over 758fb6b9e

Subject: `claude/store-gate-cures-4862-r2` at `830c3c1575e0f8dc2ec3785a6294b0ab89aa74b9`, six commits over `758fb6b9e`. A1 and A3 are both cured, nothing is weakened, and there are no blocking findings: **SAFE**.

**How I checked.** Read-only, from a fresh `git archive … db packages` export at `scratchpad/4875/r2`, so no walled path was exported or opened. I wrote no report file and edited nothing in either worktree.
- `db/migrations` is unchanged: the export has 129 files, and the 0129 sha256 begins `93465f2498a932df`.
- The r2 worktree is clean: `git status --porcelain` prints 0 lines.
- I ran one module per shell call with `SPINE_TEST_WORKER=4875`. My container is gone: `docker ps -a | grep -c 4875` printed `0` at 07:38:58 IST.

## 1 · The STORE gate's checks, before (758fb6b9e) and after (830c3c157)
The harness changed by 35 lines added and 8 removed, in six hunks (`git diff -U0`). All six are accounted for below.

| check | status | evidence |
|---|---|---|
| Step 1, the frozen 0129 digest (r2 :1136) | unchanged | no hunk |
| Steps 3/3b and the anchor, matview and policy checks | unchanged | no hunk |
| D1 `check_d1_functions`, including D6's catalogue half | unchanged | no hunk |
| **D2 `check_d2_custody`** (:802) | **strengthened** | `store_hook_facts` now reads the registrar's six flags from `pg_roles` (:652). `_role_flags_bad` (:794) refuses any raised flag for either role, and a missing registrar is refused by name. The invalidator's message is byte-identical to before. |
| D3, D4 shape, D4 guards, D5 | unchanged | no hunk |
| D7 | not code | it is the review that follows the code (the harness block comment, ~:211) |
| **The bind probe** (:2403–2422) | **strengthened** | reads `epoch` before the named throw and asserts `moved == 2` after the lift (:2417) |
| The other 14 expect_fail probes in the 0083 block | unchanged | no hunk |

**Baseline gate on my export:** exit 0, 169 stdout lines, last line `db-apply: GREEN`. The stdout is byte-identical to the 758fb6b9e run (`cmp` exit 0); its sha256 begins `94616793a83e2410`.

**A1 is cured.** I drove G6: a scratch `0130` containing `ALTER ROLE spine_activation_registrar BYPASSRLS;`.
- Result: `exit=1`, refused with `["D2: spine_activation_registrar must be NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE NOREPLICATION; it carries ['bypassrls']"]`.
- At 758fb6b9e the same case was GREEN.

**A3 is cured.** I drove G4: a scratch `0130` dropping `activation_policy_source`, with D5 switched off in the scratch harness.
- Result: `exit=1`, refused with `AssertionError: activation.global_source_epoch moved by 0 across the named throw and lift, not 2: …`.
- At 758fb6b9e the same case was GREEN.
- Only the hook can move this counter: 0129's guard `global_epoch_before_update` requires `current_user = spine_activation_invalidator` and `epoch+1`. So `moved == 2` witnesses the hook's global branch firing once per admitted change.

**The definer witness's seven new negatives bite.** I removed the registrar check in a scratch copy and ran `MockedCatalogueTest.test_each_negative_is_refused_naming_its_condition`: `FAILED (failures=7)`. The failing cases were exactly the registrar with each of `login`, `superuser`, `bypassrls`, `createdb`, `createrole`, `replication`, and the registrar absent. On r2 the full module gives `Ran 13 tests in 45.200s` / `OK`, with `native branch: 0129 PRESENT`.

## 2 · Every assertion in the ten changed test files (AST, 758fb6b9e → r2)
**Method.** `py/astdiff.py` collects every `assert` statement and every `self.assert*`/`fail` call per function, and compares the before and after sets.

| file | asserts before / after | removed | added |
|---|---|---|---|
| test_access_matrix | 11 / 11 | 2 | 2 |
| test_tenant_coherence | 10 / 10 | 2 | 2 |
| test_console | 171 / 171 | 0 | 0 |
| test_console_posture | 39 / 39 | 0 | 0 |
| test_freeze | 32 / 32 | 0 | 0 |
| test_governed_handoff | 796 / 796 | 0 | 0 |
| test_governed_handoff_races | 334 / 334 | 0 | 0 |
| test_migrations | 34 / 34 | 0 | 0 |
| definer_catalog | 50 / 50 | 0 | 0 |
| test_spend | 31 / 31 | 0 | 0 |

**The four changed assertions are pin values only.** Each one is still an `assertEqual` on the same live count, in the same function:
- `len(self.surfaces)` 85→89
- `len(self.roles)` 5→7
- `governed` 53→61
- `len(triggers)` 456→492

Nothing was removed without replacement. Each test's own live measurement now covers the new value, and both modules pass on r2:
- `test_access_matrix`: `Ran 6 tests in 16.341s` / `OK`
- `test_tenant_coherence`: `Ran 6 tests in 15.756s` / `OK`

**Data changes beside the assertions:**
- `GRANTED` gains 4 reasons.
- definer `NEGATIVES` gains 7 cases, and `exact_facts` gains `registrar`.
- `test_migrations` changes only an L6 comment, which now says D2 reads both roles' flags. That is true at :802–814.

**The context-class edits change only which connection's `app.tenant_id` a write runs under.** No grant, assertion or expected message changed.
- `test_freeze` still requires 0083's own "already where you are putting it" through `assertRaisesRegex`. The arrivals now come from a seat connection bound to the arriving campus, so only 0083 can raise.
- On r2: `test_freeze` 13 OK, `test_console_posture` 11 OK, `test_spend` 11 OK, `test_migrations` 10 OK.

## 3 · The pinned cells, the role pin and the derivations, against 0129's bytes
**Cited lines, printed from the export:**
- :644 `GRANT SELECT ON activation.global_source_epoch,…campus_control,…notice_bundles,…notice_acts TO spine_app,spine_activatio…`
- :649 the registrar's column-level UPDATE on `campus_control`
- :653 and :654 its column-level INSERTs
- :25, :31, :41, :71 the four CREATE TABLEs
- :101–102, :105–106, :109–110 ENABLE and FORCE RLS on the three tenant tables
- :6–9 the two `CREATE ROLE … NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE NOREPLICATION`

Every reason in the four cells matches those bytes, and matches `STORE_RELATION_GRANTS`, where the registrar's SELECT on the four tables is table-level (`None`).

**The role pin's record holds.** It cites 0129:6–9 and Q92 R2, which the harness records as "The founder's release of 2026-10-11". Its claim "asserted live by the harness's D2" is true at r2. At 758fb6b9e it would have been half false, because the registrar was not checked.

**Each derivation re-measured** on the catalogue that `test_tenant_coherence` left running (129 migrations):

| pin | derivation | measured |
|---|---|---|
| surfaces 89 | 85 + 4 | 4 relations of kind r/v/m/p in `activation` |
| roles 7 | 5 + 2 | `spine_activation_invalidator, spine_activation_registrar, spine_app, spine_console_owner, spine_console_reader, spine_graph_owner, spine_routing_reader` |
| governed 61 | 53 + 8 | 9 foreign keys from `activation`: 8 composite `(tenant_id, …)`, and `campus_control→spine.tenants (tenant_id)`, which the record excludes as the registry's own edge |
| internal RI 492 | 456 + 36 | 36 internal foreign-key triggers on those 9 keys |

## 4 · The belt-probe grant does not weaken the probe
- **Why it is needed.** 0129:13 reads `ALTER DEFAULT PRIVILEGES REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC, spine_app, …`, which is global, with no `IN SCHEMA`. So the attacker's `pg_temp.leak` is no longer callable by PUBLIC.
- **What the grant does.** `GRANT EXECUTE ON FUNCTION pg_temp.leak(text) TO {READER_ROLE}` restores exactly the attack's precondition: a function the reader can call.
- **Both assertions are unchanged** (AST: 0 removed in `test_console`):
  - the non-vacuity guard `assertTrue(notices, "the leaky qual never ran at all…")`;
  - the claim `assertNotIn(f"LEAKED:{foreign_card}", notices, …)`.
- **Without the grant the probe errors; it does not pass.** The maker's red is `InsufficientPrivilege`. So the grant cannot make a leak read green.
- On r2: `test_console` `Ran 54 tests in 16.388s` / `OK`.

## BLOCKING
**None.**

## Advisory
- **A1. Test connections keep the campus binding they were last given.**
  - `test_console_posture._campus_freeze` re-binds the shared class connection and never restores it. The races `W16a`/`W16b` lambdas leave `side` bound.
  - No assertion depends on this: these connections are `postgres`, which bypasses RLS, and a global write accepts any UUID.
  - This is hygiene, not a weakening.
- **A2. My earlier A4 is open by design, not cured.** D6's tenant precondition binds no campus on a global change. A wrong but well-formed UUID still lands a global throw. That is 0129's design and for the orchestrator.
- **A3. Three modules leave their container running.**
  - `test_access_matrix`, `test_tenant_coherence` and `test_console_posture` each left `spine-intake-test-pg-4875` up. The count read `1` after each.
  - I removed it with `docker rm -f -v`, or the next module's start did.
  - The maker named only `test_access_matrix`.
- **A4. Both new coherence pin messages carry a figure nobody measured.** They state that FD1c's branch moves the pins by "+5" and "+24". Both are labelled "not measured here", and both must be re-measured on rebase.
- **A5. The new bind check is a bare Python `assert`, like the harness's other probe assertions.** `python -O` would strip it. This pattern predates these commits; I did not check how the oracle invokes the harness.

## Could not verify
- `test_governed_handoff` (about 610 s) and `test_governed_handoff_races` (about 410 s): not run by me. The maker reports 91 OK and 57 OK.
- CI under Python 3.12, and the full oracle: not run.
- The drafted CHECKER_CHANGES entry for the belt probe: not reviewed.
- FD1c's branch: not measured.

Scratch captures are in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4875/`:
- the gate runs: `gate-r2-G1_r2.*`, `gate-r2-G6_registrar_bypassrls.*`, `gate-r2-G4_detach_d5off.*`
- the module runs: `r2-*.out`
- the negatives sabotage: `neg-sabotage.out`
- the AST comparison: `py/astdiff.py`

SAFE
