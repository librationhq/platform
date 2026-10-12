*Saved verbatim by the orchestrating hand from worker 4965's SubagentHandback message (M-STORE56 round 4, on doors 5015 r2 and 5020; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 19:07 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4965, round 4: all five items are done in five new commits on `claude/store-native56-4965`. Every new check went red on a plant before it went green. The entry, the pinned support module (`c4d88fabc9ec115c`), the pinned record (`68086eb593f4b53d`) and all earlier commits are unchanged. Nothing was pushed or fetched; the tree is clean and no container is left.

**Commits (numstat).** Every code change is in `packages/spine/tests/test_notification_activation_store_support.py` (now 1259 lines, sha256 `7421a4cc3dd70e23`):
1. `755795dca`, the launch witness reads the entry's names and attribute chains (item 1): +24/−7.
2. `10176e3da`, the witness's comments say only what it checks (item 2): +10/−7.
3. `db694f95e`, the deny-list assertion says which check failed (item 3): +2/−1.
4. `2099c2816`, the support module's import guard names six launchers (item 4): +2/−1.
5. `b12c7bc71`, the round-4 note under register entry 32 (item 5): `exchange/CHECKER_CHANGES.md` +39/−0, now 850 lines, sha256 `7dcb53ed0f619430`.

**Item 1: the third allow-set, `ENTRY_NAMES`.**
- It holds 28 names and 14 attribute chains, taken from what the entry reads today. The extractor is renamed `_entry_vocabulary` and returns imports, calls and names. The new check runs with the other two, before the entry is imported.
- **Red first.** Each plant sat at module level and wrote a marker file only if a real process ran.
  - **Old witness (round 3):**
    - 8c, `sorted([...], key=unittest.loader.os.system)`: `OK`, and the marker was created.
    - 8e, `class drift: append = unittest.loader.os.system` then `drift.append(...)`: `OK`, marker created.
    - The rebinding (`sorted = __builtins__["__import__"]`, then `len = sorted("posix").system`, then `len(...)`): the marker was created, and the witness went red only as record drift.
  - **New witness:** no marker was created by any plant.
    - 8c and 8e each: `AssertionError: Lists differ: ['unittest.loader', 'unittest.loader.os', 'unittest.loader.os.system'] != []` with `+ [] : a name or attribute chain outside the entry's allow-list`.
    - The rebinding: `Lists differ: ['__builtins__', "sorted('posix').system"] != []`.
    - Each ended `FAILED (failures=1)`.
  - Without the plants: `OK` on local 3.14.3 and local 3.12.14.

**Item 2: the comment wording.**
- The comment at line 92 now names "imports, call targets, names and attribute chains, by text".
- The witness comment now uses the door's wording: the refusal happens before the plant runs only when this test runs before anything imports the entry. In a whole-module run, three sibling tests import the entry first, and in the gate the shard imports it first, so there the red comes after the run.
- I measured the sibling claim: `test_a_changed_or_missing_record_is_refused`, `test_a_drifted_or_missing_pinned_input_is_refused_by_name` and `test_a_repinned_record_still_needs_56_passes_and_the_three_named_inputs` each call `_normal()` and sort before the witness, which runs 25th of 46.

**Item 3: the deny-list message.** I planted `subprocess.run` and admitted it to all three allow-sets so the deny-list is the check reached.
- Before: `Lists differ: ['subprocess.Popen'] != []` followed by a bare `+ []`.
- After: `+ [] : a launcher on the deny-list was called`.

**Item 4: the support module's own guard.** In `test_support_has_no_module_owned_import_io`, `effect_names` gains `system`, `fork`, `posix_spawn`, `posix_spawnp`, `execv` and `execvp`.
- **Red first.** Each of the six calls was planted at the support module's top level inside `if False:`, so nothing ran.
  - Old guard: `OK` for all six.
  - New guard: each gave `AssertionError: '<name>' unexpectedly found in {...}`, `FAILED (failures=1)`.
- After the plants the support module was restored to `c4d88fabc9ec115c`, and the clean run gave `OK`.

**Item 5: the round-4 note.**
- **Verdicts quoted:**
  - 5015 round 2, SAFE: "The gaps below already existed at `ec14db437`; this delta narrows them and opens none."
  - 5020, SAFE: "Every one of the brief's twelve forms reds, in every variant the brief names."
  - Both cite their file paths.
- **What else it carries:** the three plants' reds; before/after quotes of the added and changed assertions (the names check, the deny-list message, the guard's `effect_names`); and the trace-scope span correction from 5015 round 2 A3, at both revisions. I checked every quoted block: each "before" occurs verbatim at `63d70ce4b` and each "after" occurs verbatim at the tip.
- **Doors owed:** on the delta `63d70ce4b..b12c7bc71`, one ordinary door and one ruling-64(b) door, neither of them maker 4965.

**Runs** (`SPINE_TEST_WORKER=4965`, local 3.14.3, once each)
- `test_notification_activation_store`: `Ran 1 test in 0.004s` / `OK`
- `test_notification_activation_store_support`: `Ran 46 tests in 1.282s` / `OK`
- `test_suite_integrity`: `Ran 6 tests in 45.525s` / `OK`
- `tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0
- Person-data scan over the added lines of `git diff --text -U0 63d70ce4b` (CHECKER_CHANGES 39 lines, witness module 38): `[]` for both, and no account path.

**Trailers.** A new attribution instruction arrived mid-task. Each round-4 commit therefore ends with three contiguous trailer lines:
- `Claude-Session: libration-phase-1-784211` (the session trailer your rules name);
- `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`;
- `Claude-Session: https://claude.ai/code/session_0156dvruAeechNVNWiviCYqm` (the new instruction).

`git interpret-trailers --parse` reads all three. `check_landing.py` asks only for a `*-Session` key and the attribution key. If you want only one session line, say which.

**Revert, newest first:**
`git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/store-native56-4965" revert --no-edit b12c7bc71 2099c2816 db694f95e 10176e3da 755795dca`

Each commit also reverts alone in that order, and the earlier rounds' revert lines still apply after it.

Branch sha (local, not pushed): b12c7bc71eeb3a3b235a8f64ec3a50fd3a1ee43c
