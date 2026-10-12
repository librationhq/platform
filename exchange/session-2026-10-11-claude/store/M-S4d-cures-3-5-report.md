*Saved verbatim by the orchestrating hand from worker 4862's SubagentHandback message (cure rounds 3–5; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:19 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed.*

# M-S4: cure rounds 3–5 (worker 4862)

Branch **`claude/store-gate-cures-4862-r2`**, worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/store-gate-cures-r2`. It is cut from `758fb6b9e302bc1832f8048e1553d74af3fcc25c`, as instructed; the old worktree was not touched. Its tip is **`315a46e23bdcd30830af7cfbf80b99ff277a9a35`**, which you can fast-forward `claude/store-gate-cures-4862` onto. **Nothing is pushed.**

Times are IST from `date`, 05:43–07:17. My container `spine-intake-test-pg-4862` is gone: `docker ps -a` prints 0 lines. The last module, `test_access_matrix`, does not stop its container in `tearDownClass`, so I removed it with `docker rm -f -v`.

**Bottom line:**
- **Cure 3 is done.**
- **Cure 4 is done,** but the 75-module sweep found two more reds outside its class, reported below and not cured.
- **Cure 5 is STOPPED.** The approved policy requires the global default revoke, and I measured that scoping it would make new activation functions callable by everyone.
- **The gate is GREEN** on the tip, and **all ten listed modules pass**.

## Commits (in order, on 758fb6b9e)
| sha | subject | numstat |
|---|---|---|
| `43212b6b95f0d516867f4f9f77a7ae07e0123a3c` | STORE: D2 asks the live server for the registrar's six role flags (door 4875 A1) | `db/apply_harness.py` 21/8; `test_migrations.py` 3/2; `test_notification_activation_store_definer_catalog.py` 9/0 |
| `e5fa7d360270ee4381ec0d2eb08b69df57fecead` | STORE: the bind probe witnesses the hook's global branch: the global epoch moves by 2 (door 4875 A3) | `db/apply_harness.py` 14/0 |
| `94174282ee48f4ba465078b8f468a8162ac099ec` | STORE: the suite's freeze and operator writes act under the campus they write (door 4874 B1 and the sweep, Road B) | `test_console_posture.py` 26/17; `test_freeze.py` 10/2; `test_governed_handoff.py` 9/1; `test_governed_handoff_races.py` 16/3; `test_spend.py` 4/0 |
| `315a46e23bdcd30830af7cfbf80b99ff277a9a35` | STORE: the access matrix registers 0129's activation surfaces, the registrar's four SELECTs and its two roles (door 4874 B2) | `test_access_matrix.py` 53/4 |

Each commit body carries its red and green lines and ends with the Claude-Session and Co-Authored-By paragraph. `git diff --quiet 758fb6b9e HEAD -- db/migrations` returned 0, so **0129 and every migration are unchanged**.

**sha256 at the tip:**

| file | lines | sha256 |
|---|---|---|
| **`db/apply_harness.py`** | 3470 | **`c0ab717b5085a9c7022ab44926aa82f155aebcedba8b162c71f87565edc15edb`** |
| `test_access_matrix.py` | 540 | `1c2310c7838c7686b331b52ddad4df5beb10552c0d85d8be52e2f503c66b16c8` |
| `test_console_posture.py` | 431 | `ae0645cee53fd58e20d59467f422b123000e5c5bf3ff8290ea86647752e87ddc` |
| `test_freeze.py` | 572 | `7dfdbc27a66e031f97418c9bf45a5d3fe477aba08eb9162663f1f98f2e5abb66` |
| `test_governed_handoff.py` | 3906 | `fe3602f51870ec284d50ffc3f318989a58fbc35d37e6edd87409f20e8af19ac1` |
| `test_governed_handoff_races.py` | 3063 | `0b657ea0fec0ef433fd67884dfca4f0734253070e3db640fb8c1e28e546b1b40` |
| `test_migrations.py` | 2036 | `521a75ecc95013c8a23075cdef736b06f1b47f8b9e29d057425bbe394113c2ac` |
| `test_notification_activation_store_definer_catalog.py` | 792 | `a82478748ffd212679692e97e46a989e614b8effd99987d9690c868e3dec86dc` |
| `test_spend.py` | 475 | `ab20fee2d9ddd01363f0ec0cd6f495c43d5cc59c2273544bc867f85201253df8` |

## Cure 3, item 1 (A1): the registrar's six flags
**What changed:**
- `store_hook_facts` also reads the registrar's flags from `pg_roles`.
- `check_d2_custody` refuses each raised flag, by role and flag, through one helper that both roles share; the invalidator's message is byte for byte what it was. A missing registrar is refused by name.
- The definer witness gains seven negatives (each flag, and the registrar absent).
- The L6 comment now says D2 reads both roles' flags.

**Red:**
- G6 before (scratch `0130` with `ALTER ROLE spine_activation_registrar BYPASSRLS;`): `exit=0`, `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.
- The witness's new negatives before the harness change: `AssertionError: False is not true : refusal must name "D2: spine_activation_registrar must be NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE NOREPLICATION; it carries ['bypassrls']"; got []`, then `Ran 12 tests in 0.036s` / `FAILED (failures=7)`.

**Green:**
- G6 after: `exit=1`, with `db-apply: ✗ the STORE composition requires the exact activation.invalidate_owned_source() hook, and it failed Q92 R2 admission: ["D2: spine_activation_registrar must be NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE NOREPLICATION; it carries ['bypassrls']"]`.
- Gate without the scratch `0130`: `exit=0`, `db-apply: GREEN`.

## Cure 3, item 2 (A3): the bind moves the global epoch by 2
**What changed:** the bind probe reads `activation.global_source_epoch.epoch` before the named throw and after the lift, and asserts it moved by exactly 2. A `ponytail:` comment says the read assumes 0129 is applied.

**Red:**
- G4 before (scratch `0130` drops `activation_policy_source`; the scratch harness's D5 returns `[]`): `exit=0`, `db-apply: GREEN`.
- G4 after: `exit=1`, with `AssertionError: activation.global_source_epoch moved by 0 across the named throw and lift, not 2: 0129's activation_policy_source hook did not take its global branch once per admitted send_policy change (D6), so the bind witnessed 0083 alone`.

**Green:** gate `exit=0`, 169 stdout lines, sha256 `94616793…`, identical to `gate-c1c`. The new assertions print nothing when they hold.

**The two new assertions:**
```
        epoch_before = int(psql(epoch_sql, user="postgres"))
        ...
        moved = int(psql(epoch_sql, user="postgres")) - epoch_before
        assert moved == 2, \
```

## Cure 4, B1: `test_freeze`
Each arriving campus is now thrown from a connection bound to that campus.

**Red:**
```
psycopg.errors.RaiseException: ACT1 refusal
DETAIL:  CONTEXT_INVALID
CONTEXT:  PL/pgSQL function activation.invalidate_owned_source() line 34 at RAISE
```
That was followed by `AssertionError: "already where you are putting it" does not match …`, then `Ran 13 tests in 17.197s` / `FAILED (failures=1)`.

**Green:** `Ran 13 tests in 15.742s` / `OK`. The test can only pass if 0083's own "already where you are putting it" refusal is the one raised.

## Cure 4, the sweep
**Which modules:** every module under `packages/spine/tests` with a write to one of 0129's six hooked tables (tenants, operators, notices, approval_tokens, tenant_send_freeze, send_policy) or a `set_freeze(` call. That is 75 modules.

**Lines examined:** 360 grep lines (`<scratch>/4862/sweep-lines.txt`): 48 `set_freeze` calls and 312 SQL writes (tenants 80, operators 43, notices 100, approval_tokens 15, tenant_send_freeze 22, send_policy 52). I read the write context in full only for the modules that went red. For the rest, a green run on real PostgreSQL is the evidence.

**Result:** 69 OK, 6 red. Every module was run, one at a time, on my container, with the B1 cure already in the tree:
```
test_assignment 28 OK | test_beat_watch 17 OK | test_campus_window 6 OK | test_cascade_cancel 20 OK
test_cascade_wire 11 OK | test_channel_suppressions 13 OK | test_confession 53 OK | test_consent_carveout 2 OK
test_console 54 FAILED (errors=1) | test_console_approve 11 OK | test_console_dispatch 23 OK
test_console_escalations 16 OK | test_console_freeze 15 OK | test_console_holds 25 OK | test_console_instruction 12 OK
test_console_ledger 9 OK | test_console_notices 12 OK | test_console_posture 11 FAILED (errors=6)
test_console_quarantine 25 OK | test_console_reject 14 OK | test_console_text_boundary 8 OK | test_criteria_people 23 OK
test_damper 57 OK | test_deflection_channel 12 OK | test_delivery_receipt_matrix 16 OK | test_disposition_preflight 6 OK
test_epoch_hold 10 OK | test_freeze 13 OK | test_governed_handoff 91 FAILED (errors=6)
test_governed_handoff_races 57 FAILED (failures=2, errors=4) | test_health_seam 31 OK | test_human_act_actor 10 OK
test_journey_2_operator_accepts 1 OK | test_ledger_as_recorded 4 OK | test_lifecycle 35 OK | test_living_loop 20 OK
test_memberships 13 OK | test_notice_page 23 OK | test_notice_templates 47 OK | test_notify_compose 21 OK
test_notify_dispatch 17 OK | test_notify_token 20 OK | test_overlay_release 11 OK | test_paging 12 OK
test_policy_floors 5 OK | test_proof_chain 1 OK | test_proof_export 2 OK | test_proof_merkle 1 OK | test_proof_verify 19 OK
test_q34_q35 2 OK | test_reason_visible 22 OK | test_reassess 4 OK | test_reassess_identity 14 OK | test_restore_reach 16 OK
test_revoked_during_hold 7 OK | test_route_properties 26 OK | test_schema_immutability 5 OK | test_send_deferral 6 OK
test_send_policy 10 OK | test_send_worker 20 OK | test_session_oidc 40 OK | test_spend 11 FAILED (errors=1)
test_stale_clock 21 OK | test_stop_during_hold 7 OK | test_store_hold_upgrade 1 OK | test_store_terminal_holds 21 OK
test_tenancy_guard 11 OK | test_tenant_coherence 6 FAILED (failures=2) | test_terminal_organ 28 OK
test_third_party_verifier 26 OK | test_triage_exits 36 OK | test_verification 47 OK | test_worker_seams 19 OK
test_workorder 76 OK | test_writer_order 12 OK
```
(The numbers are `Ran N`; the full result lines are in `<scratch>/4862/sweep/SUMMARY.txt`.)

**Four of the six reds are the context class, and are cured in `94174282e`:**

| module | red | cure | green |
|---|---|---|---|
| `test_console_posture` | 6 errors, line 34 | campus throws re-bind the same connection to that campus, so the attribution test's transactions still wrap them | `Ran 11 tests in 16.258s` / `OK` |
| `test_governed_handoff` | 6 errors at `_second_tenant`, line 34 | the operator copy is seated under the new tenant, and the prior context restored | `Ran 91 tests in 610.123s` / `OK` |
| `test_governed_handoff_races` | 2 failures, 4 errors (`_second_tenant` line 34; `_freeze` line 17) | see below | `Ran 57 tests in 410.509s` / `OK` |
| `test_spend` | 1 error, line 17, `UPDATE spine.send_policy … ai_spend_ceiling` (0129 checks the tenant before it filters by key) | the rolled-back re-price binds the fixture campus | `Ran 11 tests in 16.052s` / `OK` |

For `test_governed_handoff_races`:
- `_freeze` now binds the side connection to the thrown campus, or to the fixture campus for the global switch, and restores it afterwards.
- A first re-run still gave `FAILED (failures=1, errors=1)`: W16b's cap change raised line 17, and W16a failed with `Lists differ: [('claimed', 1)] != [('reconcile', 1)]`, because its owner-disable UPDATE had no context. Both acts now bind their campus.

No grant, assertion or expected message was changed.

**Two reds are other classes. I did not cure them.**
1. **`test_console`** (`test_the_tenant_BELT_holds_even_when_RLS_DOES_NOT`): `psycopg.errors.InsufficientPrivilege: permission denied for function leak`. This is cure 5's subject; see below.
2. **`test_tenant_coherence`**, two count pins that 0129's foreign keys moved:
   - `AssertionError: 492 != 456 : the internal RI trigger count moved to 492 …` (`test_tenant_coherence.py:387`)
   - `AssertionError: 61 != 53 : the governed foreign-key count moved to 61 …` (`:285`)

   **This is a reviewed law registration, like B2, and outside cure 4's class.** It needs your word to proceed.

## Cure 4, B2: `test_access_matrix`
**Red** (captured from the unedited file, which I restored from HEAD for the run):
```
AssertionError: Items in the first set but not the second:
('spine_activation_registrar', 'activation.notice_acts', 'SELECT')
('spine_activation_registrar', 'activation.notice_bundles', 'SELECT')
('spine_activation_registrar', 'activation.global_source_epoch', 'SELECT')
('spine_activation_registrar', 'activation.campus_control', 'SELECT') : NEW GRANTS appeared that nobody wrote a reason for: […]
AssertionError: 89 != 85 : the surface count moved to 89. …
Ran 6 tests in 17.210s / FAILED (failures=2)
```

**After the four reasons and the 85→89 pin,** the hidden role pin went red, as I had predicted: `AssertionError: 7 != 5 : the role count moved to 7. …` / `Ran 6 tests in 16.307s` / `FAILED (failures=1)`.

**Then the role pin 5→7,** with its record: 0129:6-9, Q92 R2, both roles' six NO-flags asserted live by D2. Result: **`Ran 6 tests in 16.221s` / `OK`.**

**Registered, and only what 0129 grants:**
- the registrar's four table-level SELECTs (0129:644);
- the surfaces (0129:25/31/41/71);
- the two roles.

spine_app's SELECT on the four tables already passes under the runtime-role rule. **The role-pin move needs your review:** it was hidden behind the surface failure, so it was not in the brief.

## Cure 5: STOPPED, as the brief says when the policy demands a global revoke
**The policy text** (`DEFINER-GATE-POLICY-PROPOSAL.r1.md`, sha256 `009b5592…`, line 86, the "Defaults/future objects" row) reads: *"Actual-creator global and activation-schema defaults restrictive as contracted; later-created activation function receives no PUBLIC/application/registrar/invalidator EXECUTE by default"*.

**PostgreSQL semantics make line 13's global form necessary.** A schema-scoped default can only add to the global defaults, never remove from them, and PUBLIC holds EXECUTE on new functions globally by default. I measured this on 129 migrations, in rolled-back transactions (`<scratch>/4862/defacl-probe.out`).

**0129 as frozen.** `pg_default_acl`: `<global> {postgres=X/postgres}`, `spine {spine_app=X/postgres}`. New functions:

| schema | public | spine_app | console_reader |
|---|---|---|---|
| activation | false | false | false |
| spine | false | **true** | false |
| pg_temp | false | false | false |

**Line 13 scoped `IN SCHEMA activation`,** simulated by restoring the global default and keeping activation's revoke. New functions:

| schema | public | spine_app | console_reader |
|---|---|---|---|
| **activation** | **true** | **true** | **true** |
| spine | true | true | true |
| pg_temp | true | true | true |

So the cure as briefed would make every new activation function callable by everyone. That breaks policy line 86, and the harness's D3 `default_execute` check would refuse the admission. The D3 consequence is read from `check_d3_privileges`, not run.

**A correction to the premise.** spine_app does **not** lose EXECUTE on future `spine.*` functions: 0116's `ALTER DEFAULT PRIVILEGES IN SCHEMA spine GRANT EXECUTE ON FUNCTIONS TO spine_app` still applies (measured `spine … spine_app=true`). What the global revoke takes away is PUBLIC's EXECUTE on functions the applier creates later in every schema. That is what denies the reader role the test's `pg_temp.leak`.

**The options, which are yours to choose:**
1. **(Recommended)** Keep 0129 as frozen and change `test_console`'s belt probe to `GRANT EXECUTE ON FUNCTION pg_temp.leak(text)` to the reader role right after creating it. The attack's premise is a function the reader can call. Under the policy's restrictive global default, the creator has to grant that explicitly. The probe's assertion that the leak does not happen is unchanged.
2. Amend the policy and 0129 (a new policy candidate). Note that no per-schema default can reach `pg_temp`, so this alone would not restore `test_console`.

## The gate and the ten modules, on tip `315a46e23`
**Gate:** `exit=0`, last line `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`, 169 stdout lines, sha256 `94616793a83e241059ee98da2af22e42879c2ccebcb6cfbab1f1838bac8c21ac`.

| module | result |
|---|---|
| definer witness | `Ran 13 tests in 45.569s` / `OK` (`native branch: 0129 PRESENT`) |
| support | `Ran 44 tests in 1.213s` / `OK` |
| test_migrations | `Ran 10 tests in 0.469s` / `OK` |
| test_tenancy_guard | `Ran 11 tests in 16.869s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 38.316s` / `OK` |
| test_archmap | `Ran 13 tests in 5.652s` / `OK` |
| test_freeze | `Ran 13 tests in 16.211s` / `OK` |
| test_console_freeze | `Ran 15 tests in 16.850s` / `OK` |
| test_console_posture | `Ran 11 tests in 15.948s` / `OK` |
| test_access_matrix | `Ran 6 tests in 16.313s` / `OK` |

On cure 3's own tip `e5fa7d360`, the six cure-3 modules also passed: 13, 44, 10, 11, 6 and 13, all `OK`.

## Still open
- **`test_console`** waits on your choice in cure 5.
- **`test_tenant_coherence`'s two pins** need a reviewed registration.
- **The stale authority pin** (AUTHORITY-REPIN.md) is unchanged.
- **The 56-entry PRECONDITION** is unchanged.
- **Not run:** CI under Python 3.12, and the full oracle.
- **The sweep covers only modules with direct writes or `set_freeze` calls.** A module that reaches the hooked tables only through product code was not swept.
- **Hygiene:** `test_access_matrix`'s `tearDownClass` leaves its container running.

## Revert
To undo the r2 commits, keeping history: `git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/store-gate-cures-r2" revert --no-edit 758fb6b9e302bc1832f8048e1553d74af3fcc25c..315a46e23bdcd30830af7cfbf80b99ff277a9a35`.

To discard the branch entirely (your call): `git -C "/Users/deepankerseth/Work/Libration AI Platform" worktree remove "/Users/deepankerseth/Work/.libration-platform-worktrees/store-gate-cures-r2"`, then `git -C "/Users/deepankerseth/Work/Libration AI Platform" branch -D claude/store-gate-cures-4862-r2`.

## Files are in
`/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4862/`
- gate runs: `gate-G6-*`, `gate-G4-*`, `gate-r2a.*`, `gate-r2b.*`, and `tip4/gate.*`
- sweep: `sweep/SUMMARY.txt`, one `sweep/<module>.out` per module, and `sweep-lines.txt`
- re-runs: `rerun/`
- B2 runs: `c4b-matrix-red.out`, `c4b-matrix-mid.out`, `c4b-matrix-green.out`
- `defacl-probe.out`
- tip results: `tip4/SUMMARY.txt`

