*Saved verbatim by the orchestrating hand from worker 4948's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:23 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

DOOR 4948 on `claude/j5-oncall-health-4947` at `84490ed13`, base `a2eed0dfb`. I built none of it. Worktree `git status --porcelain --ignored | wc -l` gave 0 before and 0 after, and HEAD was unchanged. Scratch was the session scratchpad under `4948/`, now deleted. I archived only `packages db tools` into scratch, so no walled path was ever extracted.

### 1 · Red first, then green
Base code with the tip's `test_paging.py` laid over it, running test_m and test_n:
`AssertionError: None != 'unconfigured' : the beat reported {... 'unconfigured': 'oncall_contact'} and the seat's health read {... 'mind': 'unconfigured'}` (line 413). `AssertionError: None != 'configured'` (line 452). `Ran 2 tests in 16.235s` / `FAILED (failures=2)`. On the tip both pass (module run below).

### 2 · The shared function
`paging.py:86` defines `oncall_contact`. It has two callers: `paging.py:171` (`sweep_pages`) and `console_api.py:642` (`console_health`). A `git grep -nP 'oncall_contact(?!s)'` finds no other caller and no aliased import. The page sweep and the health route both go through that one function, but they are two separate calls on separate connections at different moments. So they agree on the same database state, not on one read. One finding goes against the claim: **there is a third Python reader** of the table, `triage/handoff.py:1545-1546` (`SELECT contact_ref,channel FROM spine.oncall_contacts WHERE tenant_id=%s`, written inline). That makes the docstring's "THE ONE READ" false (A1). The 0127 triggers (:828, :1460) and `db/apply_harness.py:265` also read the table.

### 3 · Whether the agreement witness bites
- Health hard-coded to `"configured"`: test_m fails at line 413 with `'configured' != 'unconfigured'`, `FAILED (failures=1)`.
- `SELECT 1 FROM spine.oncall_contacts LIMIT 1` (ignores the campus): line 413, `'configured' != 'unconfigured'`, `FAILED (failures=1)`.
- Control, the same query with the neighbour row removed: `Ran 2 tests` / `OK`. The maker's account reproduces.
- The campus-blind query is also caught by `test_tenancy_guard`: `test_NO_STATEMENT_TOUCHES_A_TENANT_TABLE_UNSCOPED` gives `{'api/console_api.py': [('oncall_contacts', 'SELECT 1 FROM spine.oncall_contacts LIMIT 1')]} != {}`.

### 4 · Tenancy
`0116:67-68` reads `ALTER DEFAULT PRIVILEGES IN SCHEMA spine GRANT SELECT, INSERT, UPDATE ON TABLES TO spine_app;`, and 0120 has no GRANT. I drove `/api/console/health` with the console logged in as `spine_app` (`('spine_app', False, False)`; `has_table_privilege` True):
- only campus 2 has a contact: campus-1 seat reads `(200, (True, 'unconfigured'))`
- a campus-1 session calling `oncall_contact(cur, T2)` gets `None`; an unscoped count gives `0`
- a campus-2 seat on the campus-1 process: login `401`, health `401`
- campus 1's contact added: `configured`; campus 2's removed: still `configured`; back to campus 2 only: `unconfigured`

As `spine_app`, row-level security blocks even the campus-blind query (`unconfigured`). Only the superuser test connection makes the explicit `tenant_id` filter the sole guard.

### 5 · Modules on the tip
test_paging `Ran 14 tests in 16.425s` OK · test_health_seam `Ran 31 tests in 17.360s` OK · test_console_panel_sentences `Ran 16 tests in 0.108s` OK · test_access_matrix `Ran 6 tests in 16.286s` OK · test_tenancy_guard `Ran 11 tests in 16.744s` OK · test_suite_integrity `Ran 6 tests in 37.883s` OK · `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.

### 6 · `calendar_window`
Nothing the health route reports is false. `configured` only means a row exists. When the calendar is unconfigured, the worker skips the page organ entirely (`worker.py:1836-1839`, the any-hour arm included), and nothing in the health output claims pages are flowing. The `ponytail:` comment's upgrade condition is inaccurate, though: the window is **already** read from the database (`window.py:33-49`, assembled once at worker boot, `worker.py:2441-2444`). Leaving it off the health route is defensible, but for a different reason (A2).

## 64(b)
Definition: the `ast.unparse` multiset of every call whose attribute starts with `assert` or `fail`, inside `def test*`. Helper functions are counted separately.
- **test_health_seam:** 31 test functions before, 31 after. Calls 87 → 88; helpers 2 → 2. One removed: the 7-field `assertEqual(set(body), {...})`. Two added: the same check with `'oncall_contact'` as an 8th field, and `assertIsNone(out.oncall_contact, ...)` in the outage test. One base statement changed. No call was weakened, none narrowed, and none was moved under a condition.
- **test_paging:** 12 → 14 test functions (test_m and test_n). Calls 53 → 64; helpers 0 → 2. The maker's "66" includes those two helper calls. 0 removed, 11 added, 0 base statements changed.
- **The changed set check, driven:** field removed gives `Items in the second set but not the first: 'oncall_contact'` FAILED. Field renamed to `oncall` gives `first...: 'oncall'` / `second...: 'oncall_contact'` FAILED. Extra field `worker_healthy` added gives FAILED. The check is still a whole-set equality and is now stricter.
- The docstring's "SEVEN fields — measured" is now false. The comment beside the check gives the right count to anyone who reads down to the assertion (A3).

## BLOCKING
**None.**

## Advisory
- **A1. "THE ONE READ" is false (`paging.py:89`).**
  - Cure: route `triage/handoff.py:1545` through `oncall_contact`. That file already imports from `paging` at :30. Or narrow the sentence and name handoff.py as the other reader.
- **A2. The `ponytail:` comment gives the wrong reason (`console_api.py:634-639`).**
  - Cure: say the real limit. The worker reads its clock once at boot, so a live read in the health route could disagree with the running worker until it restarts.
- **A3. The docstring still says "SEVEN" (`test_health_seam.py:289-290`).**
  - Cure: strike it in the house style (`~~SEVEN~~ EIGHT`). A comment beside it is not the same as correcting the docstring.
- **A4. The field's docstring does not say `configured` is necessary but not sufficient.**
  - Cure: one sentence on the field itself saying an unconfigured calendar skips paging entirely. Right now only the route's internal comment says so.
- **A5. "cannot disagree" is a property of the code's structure, and no test enforces it.**
  - A correct hand-copied query would pass every witness. Under the testing doctrine, the neighbour row is not the only witness for the campus-blind case (§3).

## Could not verify
CI's Python 3.12 (I ran 3.14 locally). The full oracle (not run, per the brief). That production connects as `spine_app`: inferred from 0116 and `infra/migrate.sh`, not observed on a deployment. I did not run a sabotage against the new outage `assertIsNone`. Containers for 4948 at the end: `0`.

SAFE
