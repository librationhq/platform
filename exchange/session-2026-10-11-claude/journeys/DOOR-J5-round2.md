*Saved verbatim by the orchestrating hand from worker 4948's second SubagentHandback message, round 2 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:54 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

DOOR 4948, round 2, on `deeb8afb3` (one commit over `84490ed13`). I built none of it. Worktree `status --porcelain --ignored`: 0 lines before, 0 after. Numstat matches the brief: console_api 13/6, paging 8/6, test_health_seam 9/10, handoff 4/3.

**A1 is cured.** `handoff.py:32` now imports `oncall_contact`, and `handoff.py:1547` calls `oncall_contact(cur, t)`. The query that runs is the same, on the same cursor. On the tip, `git grep -nP 'oncall_contacts' -- '*.py'` outside tests finds only one product SELECT, at `paging.py:98`. The other hits are two docstring or comment mentions (`console_api.py:552`, `dispatch_read.py:23`) and `db/apply_harness.py:263/265`, which runs its SQL through psql. The function's callers are `paging.py:173`, `handoff.py:1547` and `console_api.py:649`, and nothing else calls it. "THE ONE PYTHON READ" is true of product code.

**A2 is true.** `assemble_window` is called once, inside `def main` (`worker.py:2361`, call at :2442), and `window.py` says the window is read once at boot.

**A3 is done.** The docstring reads `~~SEVEN~~ EIGHT FIELDS`, and the comment beside the check is gone.

**A4 is true.** The organ helper (`worker.py:1733-1735`) returns `{"unconfigured": seam_name}` without running organ 8 (`:1828`), and `sweep_pages`, the any-hour arm included, runs inside organ 8.

**AST check** (same definition as round 1). From round 1 to round 2: test_health_seam has 88 → 88 assert/fail calls in test functions (90 counting helpers), with 0 removed, 0 added and 0 statements changed outside docstrings. test_paging has 64 → 64 (66 with helpers), also 0/0/0. Measured against the base, the only changes are the ones round 1 recorded.

**Modules, whole:**
- test_governed_handoff: `Ran 91 tests in 632.514s` / `OK`. It ran in the background, and its exit 0 came before any other database module started.
- test_paging: `Ran 14 tests in 16.161s` / `OK`
- test_health_seam: `Ran 31 tests in 17.303s` / `OK`
- test_tenancy_guard: `Ran 11 tests in 17.377s` / `OK`
- test_suite_integrity: `Ran 6 tests in 38.421s` / `OK`
- test_console_panel_sentences: `Ran 16 tests in 0.099s` / `OK` (no database, run alongside)
- archmap: `byte-equal to regeneration`

## BLOCKING
**None.**

## Advisory
- **A1. "THE ONE PYTHON READ" leaves out test code.**
  - Test fixtures read the table directly, for example `test_governed_handoff.py:1435` and `:2117`.
  - Cure: say "product" instead of leaving the claim unqualified.
- **A2. "SQL ... outside Python" is a loose description of `db/apply_harness.py`.**
  - It is a Python file that sends its SQL to psql.

## Could not verify
- CI on Python 3.12; I ran 3.14 locally.
- A sabotage of the handoff's call. That would need another 10-minute run, which the brief did not ask for.

Containers for 4948 at the end: `0`. Scratch is deleted.

SAFE
