*Saved verbatim by the orchestrating hand from worker 4941's fifth SubagentHandback message, round 5 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:45 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed. Its drafted register entry is a draft; door 4942 reads it line by line before the hand carries it, and the hand writes it only when item 2 clears.*

# DOOR 4941, round 5: `725724341` over `e6606a2b3`

**Verdict: SAFE.** The module-wide setUp removes the order dependence, and the legacy test is back to its base bytes. Every check below passed.

**Tree:** HEAD `725724341d552216cee82083384b4cffb44880e0`, `0` porcelain lines before and after. Numstat 37/39 on the test module only.

**Method:** runs on a `git archive` copy of the tip, with `PYTHONPATH` set as before.

## 1. AST comparison
- **What I counted:** methods of `NativeFrontDoor`, compared with `ast.dump`; assertions as every `self.assert*(…)` call, compared as a multiset of source text.
- **Base:** `base methods: 31 | changed at r5: [] | Page identical: True`.
- **Legacy test:** `legacy test ast.dump equals 410cb41a0: True`.
- **Assertions:** `226 -> 226 | removed: {} | added: {}`.
- **Methods:** `only in r4: ['_admitting'] | only in r5: ['setUp']`; `_admitting` occurrences 8 → 0.
- **The three base methods that patch the cap inline** (`_queue_web_reports`, `test_a_contradicted_queue_row…`, `test_an_owner_failure…`) are unchanged: `True`.

## 2. Order runs, with the window before the legacy test
| order | legacy position | window | result |
|---|---|---|---|
| default | 25 of 25 | `22 of bare cap 20` | `Ran 25` / `OK` |
| reversed | 1 of 25 | `0` | `Ran 25` / `OK` |
| the eight unpatched landing tests last | 25 of 25 | `22` | `Ran 25` / `OK` |

I measured which base tests land a member_web report with no inline patch. Eight, matching door 4942: `test_a_slow_composer…`, `test_every_native_page…`, `test_family_12…`, `test_family_1…`, `test_family_6…`, `test_family_7_a_fault…`, `test_family_7_a_resend…` and the legacy test.

## 3. S9: the setUp patch made a no-op
Patching `{}` instead of the limit: `FAIL: test_web_authority_stopped_legacy_reports_still_land`, `AssertionError: Tuples differ: (200, 'queued') != (200, 'admitted')`, `Ran 25 tests` / `FAILED (failures=1)`. The file was restored afterwards and printed `restored-identical: True`.

## 4. Tests that mean to queue
- Line `1052` (`_queue_web_reports`) patches `"unverified_per_window": 0` inside, nested in setUp's patch, and asserts `("COMMITTED", "queued")` at `:1056`.
- Its callers, at `:1106`, `:1127`, `:1149` and `:1195`, all pass in every order above.

## 5. Modules on the tip
| run | result |
|---|---|
| test_fd1c_native_gate | `Ran 25 tests in 53.815s` / `OK` |
| test_journey_1_member_reports | `Ran 1 test in 20.803s` / `OK`; sha256 `fb3aea824dd8ecfc…` |
| test_api | `Ran 23 tests in 37.906s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 37.871s` / `OK` |
| archmap `--check` | `byte-equal to regeneration` |

## BLOCKING
**None.**

## Advisory
- **A1. The bypass door ruling 64 asks for is still owed for this change.** The new `setUp` (`:182`) changes what every base test in the module runs under, so it is an instrument change.

## Could not verify
- Behaviour under Python 3.12, and the window on CI.
- End state: container count for 4941 `0`, scratch deleted, tree `0` lines (13:44 IST).

```
## NN · 2026-10-11 — FD1c's native-gate module raises the damper's admission limit for every test in one setUp, so no verdict depends on the order the others ran in (FD1c option 2, round 5; rulings 64 and 89)

- **What changed:** `packages/spine/tests/test_fd1c_native_gate.py`, commit `725724341` by maker 4937. `NativeFrontDoor.setUp` (new; the class had none) patches `damper.ADMISSION["unverified_per_window"]` to 1000 with `mock.patch.dict`, started in setUp and stopped by `addCleanup`. The round-4 wrapper on `test_web_authority_stopped_legacy_reports_still_land` is removed; its `ast.dump` equals `410cb41a0`'s. The helper `_admitting()` and its 8 call sites are deleted.
- **Counts** (door 4941; methods compared by `ast.dump`, assertions as a multiset of `self.assert*` calls): base methods 31, changed 0; assertions 226 → 226, removed 0, added 0; the three base methods that patch the cap inline are unchanged.
- **Why:** the damper's 20-per-60 s window is shared by every report the module lands. Before this round, eight tests landed member_web reports unpatched, the last of them at 18 of 20 (door 4942's correction). Door 4941 measured the window before the legacy test at 22 in default order.
- **The control:** S9, the setUp patch made a no-op: `(200, 'queued') != (200, 'admitted')`, `FAILED (failures=1)`. Default, reversed and eight-unpatched-last orders are all `Ran 25` / `OK`.
- **Ceiling:** every test in this class now runs under a cap of 1000. A test that must observe the real cap has to say so inside itself, as `_queue_web_reports` does with 0. The damper's cap is not the subject of this module.
- **Doors:** ordinary door 4941 (round 5), SAFE; bypass door: owed.
- **Revert:** `git revert 725724341`. That restores the round-4 wrapper, which keeps the module green.
- **Digest:** the next digest after the landing.
```

SAFE
