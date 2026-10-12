*Saved verbatim by the orchestrating hand from worker 4874's second SubagentHandback message (the re-check at 830c3c157; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:56 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR-S4-a re-check: `claude/store-gate-cures-4862-r2` at 830c3c157 (worker 4874)

**Verdict: SAFE.** Both of my refusals are lifted:
- **B1** (the arrival witness in `test_freeze` was refused by the hook instead of by 0083's own trigger): now **13 tests OK**.
- **B2** (the access matrix refused the `activation` schema's grants and surfaces): now **6 tests OK**.

Every run I was asked for passed, the gate printed `db-apply: GREEN`, and nothing blocks.

This was read-only. Times are IST from `date`, 07:32 to 07:55.
- **Export:** I tested a `git archive` copy of 830c3c157 in my scratch folder `4874/r2`. I removed `sheets`, `exchange/founder-lane` and `exchange/sealed-lane` with `rm -rf` without opening them.
- **Container:** each run used `SPINE_TEST_WORKER=4874`, one module per shell call. At the end `docker ps -a | grep -c 4874` printed 0.
- **The r2 worktree:** `git status --porcelain` shows 0 lines and HEAD is `830c3c1575e0f8dc2ec3785a6294b0ab89aa74b9`.
- **No report file was written,** as you asked.

## The delta
- `git log` lists the six commits over 758fb6b9e.
- `git diff --numstat 758fb6b9e 830c3c157` matches your figures for all 11 files.
- `git diff --quiet … -- db/migrations/` printed `mig=0`, so 0129 is unchanged.
- **The harness (cure 3) only adds checks:**
  - D2 now also reads the registrar's six role flags from the live server, through the helper `_role_flags_bad`. The invalidator's refusal message is unchanged.
  - The bind probe now asserts that `activation.global_source_epoch` moved by exactly 2 across the named throw and lift.

## (1) B1 and the four modules swept in the same commit (`94174282e`)
**Each edit is an honest restatement under D6, not a test bent to pass.** Every write now acts under the context a real writer would carry:
- **A campus row is written under its own campus:**
  - `test_freeze` opens a new connection bound to the arriving campus, at `:443-450`.
  - `test_console_posture` re-binds its connection in `_campus_freeze`.
  - In `test_governed_handoff`, `_second_tenant` seats the operator copy under the new tenant.
  - In the races module, the owner-disable act and `_freeze` for a campus bind their campus.
- **A global `send_policy` write goes under the fixture campus.** These are the races module's `_freeze(None)` and its cap change, and `test_spend`'s rolled-back re-price. This is D6's defensive clause; my earlier probe showed the hook never reads the tenant on that branch.

No expectation was weakened:
- Assertion counts are equal in each file before and after: 32/32, 39/39, 772/772, 326/326, 31/31.
- The one assertion that moved, into a `try` in `test_governed_handoff`, is byte-identical.
- `test_freeze` still requires the message "already where you are putting it", which only 0083's trigger raises.

| run | result |
|---|---|
| `test_freeze` | `Ran 13 tests in 15.783s` / `OK` |
| `test_console_posture` | `Ran 11 tests in 16.319s` / `OK` |
| `test_spend` | `Ran 11 tests in 16.044s` / `OK` |
| `test_governed_handoff_races` | `Ran 57 tests in 391.456s` / `OK` |
| `test_governed_handoff` | `Ran 91 tests in 600.213s` / `OK` |

## (2) B2: the access matrix (`315a46e23`)
**The cited migration lines say what the reasons claim:**
- `0129:644` is one `GRANT SELECT` on the four activation tables to `spine_app` and the registrar.
- `:649` is the registrar's column-level UPDATE on `campus_control`.
- `:653` and `:654` are its column-level INSERTs on `notice_bundles` and `notice_acts`.
- The four tables are created at `:25/31/41/71`.
- ENABLE and FORCE RLS are at `:101-102`, `:105-106` and `:109-110`.
- The two roles are created at `:6-9`.

**Measured live on 129 migrations:**
- The registrar has table-level SELECT on exactly those four tables.
- The invalidator has table-level privileges on 0 relations.
- Both new roles show login, superuser and bypassrls as `false`.

**The registrar really reads all four tables:**
- In `authority.py` at `:293`, `:300` and `:380`.
- In the 0129 functions it may execute, at lines 163, 165 and 335.

The surface pin moves 85→89 and the role pin 5→7, each with its record. The role pin's record cites D2's live check, which this delta now makes true for both roles. Result: `Ran 6 tests in 16.124s` / `OK`.

## (3) The console belt probe (`3b0406a83`)
**Why the probe needed a grant.** Policy `r1.md:86` (sha256 `009b5592…`) requires restrictive global defaults for objects created later, and `0129:13` revokes PUBLIC's EXECUTE globally. So the probe's own function `pg_temp.leak` could no longer be called by the reader role. The probe now grants that EXECUTE explicitly, which restores its premise that the reader can call the function.

**The probe still witnesses what it claims:**
- The guard `assertTrue(notices)` (`:1800`) still proves the attack reached its condition.
- **Sabotage, in my export:** I added a scratch `0130` that recreates `console.card_evidence` without its tenant belt (`0124:205`, `WHERE a.tenant_id = spine.current_tenant()`). The probe went red: `FAILED (failures=1)`, `AssertionError: 'LEAKED:<foreign card id>' unexpectedly found in […]`.
- After I removed the file, the whole module passed: `Ran 54 tests in 16.793s` / `OK`.

## (4) The coherence pins (`830c3c157`)
I re-measured with the file's own predicates on 129 migrations:
- **Governed foreign keys:** `governed total=61`, of which 8 start in `activation`, so 53 before 0129.
- **The ninth key:** 0129 has 9 foreign keys in `activation`. The ninth, `campus_control.tenant_id → spine.tenants`, is excluded by the predicate as the registry's own edge.
- **Internal RI triggers:** `internal RI on tenant tables total=492`, of which 36 come from those 9 keys, so 456 before. None is in any mode but ENABLE ALWAYS (`not A=0`).

Result: `Ran 6 tests in 16.157s` / `OK`.

## (5) The gate
- Run 07:32:50–07:33:42, exit 0, 129 `• applied` lines, 169 stdout lines.
- The last line is `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.
- The stdout sha256 begins `94616793a83e2410`, the same as my earlier tip run. The new assertions print nothing when they hold.

## Disclosure
- The 192 added lines, run through main's `pii.py`, give `[]`.
- The one credential-shaped hit is the column name `password_hash` on the moved `test_governed_handoff` line, which carries no value.
- In the commit messages the only email tokens are 6× `noreply@anthropic.com`.

## BLOCKING
**None.**

## Advisory
- **A1. `test_console_posture`'s `_campus_freeze` leaves the class connection bound to the last campus it threw.**
  - The handoff helpers restore the prior binding; this one does not.
  - It is harmless today, because the connection is a superuser and every read carries its own tenant predicate.
- **A2. In the races module, the owner-disable act and `cap_change` leave the side connection bound to their campus.** `_freeze` restores whatever binding it finds, so this is consistent, but it is not stated anywhere.
- **A3. The bind probe's new epoch read assumes 0129 is applied.**
  - So that probe no longer follows the harness's "0129 absent ⇒ inert" rule.
  - The `ponytail:` comment discloses this.
- **A4. Removing only the security barrier is a sabotage the belt probe does not catch (outside this delta).** A scratch `0130` with `ALTER VIEW console.card_evidence RESET (security_barrier)` stayed green (`Ran 1` / `OK`): the current shape of the view holds the belt without the barrier.
- **A5. Two smaller points:**
  - `test_access_matrix`'s teardown leaves its container running. I removed mine with `docker rm -f -v`.
  - The coherence records cite FD1c's +5/+24 as unmeasured.

## Could not verify
- The full oracle, and modules that reach the six hooked tables only through product code. I did not re-run the maker's 75-module sweep; I ran only the seven modules you named.
- CI under Python 3.12. Every run here was Python 3.14.3.
- The two items that stay open and were not in this re-check: the stale authority pin (AUTHORITY-REPIN.md) and the 56-selector entry's PRECONDITION.

SAFE
