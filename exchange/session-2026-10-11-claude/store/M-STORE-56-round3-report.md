*Saved verbatim by the orchestrating hand from worker 4965's round-3 SubagentHandback message (M-STORE-56 round 3 on doors 5015/5016; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 17:15 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4965, round 3: all five items are done in three new commits on `claude/store-native56-4965`. The entry, the pinned record and every earlier commit are untouched. Nothing pushed, nothing fetched, tree clean, 0 containers.

**Commits (numstat; lines and sha256 at the tip)**
1. `2d24a5e14` "the launch witness reads the entry's own vocabulary" (item 1): `test_notification_activation_store_support.py` +35/−1.
2. `abb5f719c` "the launch witness names a launcher before the record" (item 2): the same file +3/−2. It now has 1237 lines, sha256 `79c204f2818ce137`.
3. `63d70ce4b` "register entry 32's round-3 note answers both doors" (items 3, 4 and 5): `exchange/CHECKER_CHANGES.md` +32/−0. It now has 811 lines, sha256 `45cc176932aefd1b`. The note is appended; the round-2 note's lines are not edited.

**Item 1: the allow-list.** This is a check of the entry's text, read before the entry is imported.
- **What it does:** it parses the entry's source and requires every import to be in `ENTRY_IMPORTS`: `hashlib`, `json`, `unittest`, `pathlib.Path`, and `.notification_activation_store_support.approved_selectors`. Aliases are recorded as `X as Y`. Every call target, decorator and metaclass, as text, must be in `ENTRY_CALLS`: the 20 the entry makes today, its own `_pin`, `_read` and `native56_drift` among them.
- **The deny-list stays:** all five launchers are still patched.
- **The comment** now reads "A deny-list of five launchers plus an allow-list of the entry's imports and call targets". The note keeps `04a3ad30d`'s subject as history.
- **Red first:** the round-2 witness gave `OK` under both plants. The new witness gave:
  - `import ctypes` plus `ctypes.CDLL(None).system(b"/usr/bin/true")` → `AssertionError: Lists differ: ['ctypes'] != []`, `FAILED (failures=1)`
  - `from os import system` plus `system("/usr/bin/true")` → `AssertionError: Lists differ: ['os.system'] != []`, `FAILED (failures=1)`
- **Door 5016's other shapes**, each also refused by name: `['multiprocessing']`, `['posix']`, `['os']` (forkpty and execv), `['subprocess.Popen as _P']`, `['subprocess']` (a launch at import time), `['unittest.mock.pkgutil.os.system']` (a call through an allowed root), and the `__builtins__` route.
- **Green:** with the plants removed, `OK` on local 3.14.3 and 3.12.14.

**Item 2: assertion order.** The allow-list checks now run first, then the launcher list, then `wasSuccessful()`; the success message carries `result.errors` and `result.failures`.
- **Red first:** I planted a bare `subprocess.run` and admitted it to the allow-list, so only the order was exercised.
  - Old order: `AssertionError: False is not true : the accepted native56 record does not bind this tree`.
  - New order: `AssertionError: Lists differ: ['subprocess.Popen'] != []`.
- **Green:** unplanted, `OK`.

**Item 3: the cure's line count.** A dated line says the five-line widening needs a sixth line, `import ast`, or it raises `NameError`. It also names the allow-list entries the widening would need: `ast` in imports; `ast.parse`, `isinstance`, `getattr`, `ast.literal_eval` and `rows.items` in calls. I measured those calls with `ast` over the five lines.

**Item 4: the trace's scope.** A dated line scopes the earlier claim to the four files it names. It also names, as outside the claim:
- two history files that carry `150ba9b0…`: `exchange/CHECKER_CHANGES.md` and `exchange/store-gate-cures-2026-10-11/AUTHORITY-REPIN.md`;
- the witness module's read of `native-source.json`'s `product_graph`: `:149–158` at `ec14db437`, `:176–185` now;
- its reads of the `authority-index.json` bytes: `:151` and `:1039` at `ec14db437`, `:178` and `:1074` now.

**Item 5: before and after, and the doors.**
- The note quotes the changed and added assertions verbatim, before (at `ec14db437`) and after (at `abb5f719c`), under ruling 235.
- It carries 5015's SAFE ("All nine items the hand listed are answered") and 5016's SAFE ("The delta adds no bypass; it closes four names."), with their paths.
- It names the doors owed on the delta `ec14db437..63d70ce4b`: one ordinary door and one ruling-64(b) door, neither of them maker 4965.
- **Ceiling recorded in the note:** an `exec*` in the entry's text would still end the gate shard's own process before this witness reports, because the shard runner imports the entry too and judges a shard by its return code (door 5016's A3; `evals/statespec_shards.py:522` is sealed). The allow-list refuses that text wherever the witness runs first.

**Runs** (`SPINE_TEST_WORKER=4965`, local Python 3.14.3, once each)
- `test_notification_activation_store`: `Ran 1 test in 0.004s` / `OK`
- `test_notification_activation_store_support`: `Ran 46 tests in 1.300s` / `OK`
- `test_suite_integrity`: `Ran 6 tests in 41.362s` / `OK`
- `tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0
- **Person-data scan** over the added lines of `git diff --text -U0 ec14db437`: CHECKER_CHANGES 32 lines, witness 38 lines. Both returned `[]`, with 0 account-path hits.

**Revert, newest first:** `git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/store-native56-4965" revert --no-edit 63d70ce4b abb5f719c 2d24a5e14`. Each also reverts alone in that order. The round-2 and round-1 revert lines still apply after it.

Branch sha (local, not pushed): 63d70ce4be2a4f7ee57976145d2c670a8639ce1f
