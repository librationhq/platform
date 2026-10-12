*Saved verbatim by the orchestrating hand from worker 4968's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:13 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4968: the ACT-0 register entry and the activation-sheet line. Clock (IST, from `date`): 15:00:23 to about 15:09.

**Where I started:** W = `/Users/deepankerseth/Work/.libration-platform-worktrees/act0-product-4870`. `status --porcelain` printed 0 lines and HEAD was `8e4aaed7c0b681c8d2fca84568752e8b6ed36c1c`; `log -8` matched the eight ACT-0 commits.

**No entry owed. I made no commit and changed no file.**
- `git diff --name-only a2eed0dfb 8e4aaed7c -- packages/spine/tests evals tools .github` prints two files:
  - `packages/spine/tests/test_activation_enclosure.py`
  - `packages/spine/tests/test_terminal_organ.py`
- Both changes are additions only. Numstat is `463 0` and `77 0`, and the diff has 0 removed lines. Nothing under `evals`, `tools` or `.github` changed. `git grep enclosure 8e4aaed7c -- evals tools .github` exits 1.
- No door names a checker change. Doors 4880, 4881, 4894 and 4924 contain no "checker change", "register" or bypass finding.
- The register already treats new witnesses as "added coverage, not a checker change" (CHECKER_CHANGES.md:315, :668).
- **This contradicts the batch.** FOUNDER-BATCH:120 says ACT-0 owes "the entry (item 2)". On these bytes it does not. If you read it differently, say so and I will write the entry.

**The activation-sheet line, drafted for you to append to `exchange/ACTIVATION_SHEET.md`:**
- The batch's phrase traces to STATE:89 ("the activation-sheet line as the hand's act"). It is the line settlement row 195 asks for ("built behind its fake with an activation line"). The Codex ACT-0 plan proposed it at plan:59 (`e884b36e9`).
- This line records what landed. The inventory rows stay a later unit's (enclosure.py:44-46).
- Verbatim:

> **ACT-0 · the common campus enclosure — built behind its fake, landed 2026-10-11 (settlement row 195); no act of yours.** `packages/spine/enclosure.py` reads the campus's own row, `spine.tenants.synthetic`, from the database, never from a request, and refuses `not_fictional` on anything but `True`. It declares one capability, `ride_back.terminal` (purposes `terminal_select` and `terminal_commit`), so on a campus that is not fictional the ride-back terminal closes no card unverified. On now: the fictional campus only. Kept off: every real-campus capability; none is declared, and each waits on ACT-1's trusted evidence. Not yet built: the flip inventory, its generator and this sheet's ACT-0 inventory rows (a later unit's); `ride_back._fictional` and `triage/handoff.py::_fictional` still read the column on their own. Refusals: an undeclared capability or purpose (`DeclarationError`); an aborted transaction or an unset, unreadable or mismatched tenant context (`ValueError`); a held read outside a transaction (`transaction_required`); a campus whose row is not `True` (`not_fictional`). Each names the capability, the purpose and a code, never a value.

**Runs at `8e4aaed7c` in W.** All ran in W (through `env -C`), with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4968 PYTHONPATH=W python3 -P -m unittest -v`, one module per call. Every run exited 0, and no output contained a skip or an expected failure:
- test_activation_enclosure: `Ran 8 tests in 39.845s` / `OK`
- test_terminal_organ: `Ran 30 tests in 25.320s` / `OK`
- test_tenancy_guard: `Ran 11 tests in 18.290s` / `OK`
- test_suite_integrity: `Ran 6 tests in 40.439s` / `OK`
- test_archmap: `Ran 13 tests in 6.047s` / `OK`
- test_verification: `Ran 47 tests in 191.525s` / `OK`
- test_living_loop: `Ran 20 tests in 37.609s` / `OK`
- test_cascade_wire: `Ran 11 tests in 17.054s` / `OK`
- test_journey_4_maintainer_recovers: `Ran 1 test in 27.306s` / `OK`
- test_journey_3_recipient_guided: `Ran 1 test in 30.560s` / `OK`
- `tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`

Python is 3.14.3; CI uses 3.12, so these runs are not the CI oracle. The doors' grep found only door 4894's command line, so these are the modules in its §4 table.

**Cleanup:** journey 4 again left 13 ignored `__pycache__/` directories in W (70 `.pyc` files, all timestamped 15:08:01, during my run), as door 4894's A8 predicted. I removed exactly those. `status --porcelain --ignored` now prints 0 lines, and my container count for 4968 is 0.

**Not done:**
- No entry was written, for the reasons above, so there is no entry heading or doors line to quote.
- I did not write the sheet line into the sheet; that is your act.
- Nothing pushed or fetched; I opened no walled path.

**Revert:** nothing to revert (no commit).

8e4aaed7c0b681c8d2fca84568752e8b6ed36c1c
