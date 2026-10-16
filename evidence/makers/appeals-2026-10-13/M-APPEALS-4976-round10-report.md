*Saved verbatim by the orchestrating hand from maker 4976's round-10 SubagentHandback message (the appeals' round 10, 3ccfd87c5..1f069b85a — the round-8 doors' two lines); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 18:10 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. The account's home path and its dash-encoded spelling are replaced by `<HOME>` in this carried copy, 1 time, before carry — ruling 287's one substitution, applied by the hand on 2026-10-15; the pre-substitution bytes are kept in the hand's scratchpad.*

MAKER 4976, round 10 on `claude/appeals-recut-4976`, from `3ccfd87c5`. Both cures and the round-10 note are committed, and all the brief's runs pass at the tip. Journey 1 and `tools/stranger_sources.json` are untouched, so 5063's signature at `754072608c3c…` and 5064's NO stand. Nothing pushed, fetched or written in H, no `gh`, and no receipt printed: none of this round's logs holds a quoted receipt-shaped string.

**State**
- **Start** (18:03:13 IST, 2026-10-13): HEAD `3ccfd87c57c1a5c38475c85ae5f15911a440f864`, porcelain 0, 0 containers named 4976.
- **Close** (18:08:55): HEAD `1f069b85a080808301b4207b03e9107bf7c38cce`, porcelain 0 (`--ignored` included), 0 `__pycache__`, 0 containers.

**The commits**

| commit | item | files (+/−) |
|---|---|---|
| `19a181d1c` | (1) 5064's round-8 A1 | app.py +10 −5; test_appeals +12 −1 |
| `6032737f6` | (2) 5063's round-8 A1 | app.py +4 −1 |
| `1f069b85a` | (3) the round-10 note | register +31 |

**(1) The seal's fault is now logged (`19a181d1c`).**
- The catch around `deflection_rendered` in `_contest_from_page` is split in two.
- The callback's `HTTPException` (nothing live to seal, e.g. a closed card) stays silent, since that case is expected.
- A `psycopg.Error` logs one warning: `"receipt door: the seal failed (%s) on card %s"`, with the exception's class and `st.card_id`. This matches the sibling catch's "receipt door: the contest failed". It never logs her words or a receipt.
- Her page is unchanged: the deflection page, byte for byte.
- The seal-fault witness now wraps the post in `assertLogs("packages.spine.api.app", level="WARNING")`. It asserts exactly one record, `WARNING:packages.spine.api.app:receipt door: the seal failed (OperationalError) on card <her card id>`, and that the log holds neither her receipt nor her words.
- **Red first**, the witness against HEAD: `AssertionError: no logs of level WARNING or higher triggered on packages.spine.api.app`.
- **Green:** `Ran 2 tests … OK`, alongside the emergency witness and its closed-card case.

**(2) The line at the seal call (`6032737f6`).** The comment above the call now reads: "the member page's own seal, at this render (§5.8). It records that the deflection was SENT, not that she saw it". Words only; no witness is possible for a comment.

**(3) The round-10 note (`1f069b85a`).**
- It quotes both round-8 verdicts with their saved paths:
  - 5063: "**Verdict: SAFE.**" (`DOOR-APPEALS-a-r8-5063.md`);
  - 5064: "**Verdict: SAFE, and RULING 123: NO.**" (`DOOR-APPEALS-b-r8-5064.md`).
- It also carries the red, the assertions before and after, journey 1 untouched, the doors owed and the revert line.
- **Assertions, by AST:** test_appeals goes 200 → 203, none removed.
  - Before: `with mock.patch.object(api, "_conn", second_fails):`
  - After: the same line plus `self.assertLogs("packages.spine.api.app", level="WARNING") as logs`, with two added assertions (the single warning, and no receipt or words in it).
- **Journey 1:** `git diff --quiet 3ccfd87c5 HEAD` over journey 1 and the contract gives rc=0.

**Runs at the tip** (one per call, `SPINE_TEST_WORKER=4976`). All exit 0 / OK:

| module | result |
|---|---|
| test_appeals | `Ran 42 tests in 39.475s` |
| test_member_door | `Ran 6 tests in 19.239s` |
| test_journey_1_member_reports | `Ran 1 test in 22.775s` |
| test_deflection_channel | `Ran 12 tests in 20.772s` |
| test_api | `Ran 23 tests in 40.259s` |
| test_suite_integrity | `Ran 6 tests in 37.569s` |
| test_fictional_register | `Ran 13 tests in 11.907s` |
| test_stranger | `Ran 34 tests in 4.502s` |

- Map: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- Person-data guard over `3ccfd87c5..HEAD`: 3 paths, 57 added lines, `line hits 0 [], joined []`.

**Files** (`3ccfd87c5..1f069b85a`: 3 files, +57 −7)

| file | + | − | lines | sha256/16 |
|---|---|---|---|---|
| exchange/CHECKER_CHANGES.md | 31 | 0 | 1606 | fde95fb9ae39256b |
| packages/spine/api/app.py | 14 | 6 | 1896 | 7c3a94ac3e07a34e |
| packages/spine/tests/test_appeals.py | 12 | 1 | 1672 | 437e3fc1adfe4e22 |

**Not done:** CI's Python 3.12, the full oracle and a real browser were not run. The fault is simulated in-process.

**Doors owed:** 5063 and 5064 read round 10 with the landing's texts.

**Revert, newest first:**
`git -C <HOME>/Work/.libration-platform-worktrees/appeals-recut-4976 revert --no-edit 1f069b85a 6032737f6 19a181d1c`, then round 9's `3ccfd87c5 805692e93 933187945 8c54027eb`. No revert has been run.

Pushed: nothing.

1f069b85a080808301b4207b03e9107bf7c38cce
