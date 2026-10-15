*Saved verbatim by the orchestrating hand from maker 4976's round-9 SubagentHandback message (the minimal appeals path, round 9 on `claude/appeals-recut-4976`, `f96b80351..3ccfd87c5`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 17:39 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. The account's home path and its dash-encoded spelling are replaced by `<HOME>` in this carried copy, 1 time, before carry — ruling 287's one substitution, applied by the hand on 2026-10-15; the pre-substitution bytes are kept in the hand's scratchpad.*

MAKER 4976, round 9 on `claude/appeals-recut-4976`, from `f96b80351`. The three advisories are cured, each in its own commit, plus the round-9 note. Every listed run passes at the tip, and journey 1 and its contract are untouched, so 5063's signature stands. Nothing pushed, fetched or written in H; no `gh`.

**State**
- **Start** (17:29:44 IST, 2026-10-13): HEAD `f96b803518c8f537255e6c7faa03723453ac3af2`, porcelain 0, 0 containers named 4976.
- **Close** (17:38:24): HEAD `3ccfd87c57c1a5c38475c85ae5f15911a440f864`, porcelain 0 (`--ignored` included), 0 `__pycache__`, 0 containers.
- No receipt was printed: none of this round's logs holds a quoted receipt-shaped string.

**The commits** (on top of `f96b80351`)

| commit | item | files (+/−) |
|---|---|---|
| `8c54027eb` | (1) 5063's A1 | app.py +13 −3; test_appeals +46 |
| `933187945` | (2) 5064's A1 | test_appeals +22 |
| `805692e93` | (3) both doors' A2 | receipt_door.py +3 |
| `3ccfd87c5` | (4) the round-9 note | register +42 |

**(1) A fault before the seal (`8c54027eb`).**
- **The change:** in `_contest_from_page`, the call to `deflection_rendered` now catches `(HTTPException, psycopg.Error)` and still answers the deflection page. The appeal stays filed, nothing is sealed, and the card stays `engaged`, unsealed.
- **What the docstring says:**
  - That state is the same as a member page whose render never confirmed: ruling 246's lane, which J6's unlanded pass 1c closes. The next sweep on main does not take it.
  - The lesser case (a fault during `status` after the contest committed) answers MB-1's outage page, safety line first. It is left as it is.
- **Witness:** the route's second connection is patched to raise `psycopg.OperationalError`.
- **Red, run against HEAD:** `AssertionError: Tuples differ: (500, 'Internal Server Error') != (200, "<!doctype html><html lang=en><meta [673 chars]ml>")`
- **Green:** `Ran 2 tests … OK`. The witness asserts:
  - the deflection page byte for byte;
  - the seal's connection was tried (`len(calls) == 2`);
  - the (appeals, seals, overlay) row is `[(1, 0, 'engaged')]`.

**(2) The 409 path seals nothing (`933187945`).**
- **The change:** the emergency witness gains a closed-card case. On a `closed_not_campus` card, an emergency from her receipt page still gets the deflection page ("received") byte for byte, with 0 seals and the card left `closed_not_campus/none`.
- **D5 driven** (a seal inserted on the callback's 409):
  - Against the committed tests, the emergency witness passed under D5. The module's only failure, out of 42 tests, was the seal-fault witness counting D5's extra connection: `3 != 2`.
  - With the new case: `AssertionError: Lists differ: [(1, 'closed_not_campus/none')] != [(0, 'closed_not_campus/none')]`.
- **Green:** `Ran 1 test … OK`.

**(3) The seal attests sending, not seeing (`805692e93`).** One line beside the route's seal in `receipt_door.py`'s docstring, and the same sentence in the round-9 note: "The server seals as it composes the page: the seal records that the deflection was SENT, not that she saw it, and no record may read it as "she saw the guidance"." No new DRAFT words.

**(4) The round-9 note (`3ccfd87c5`).**
- It quotes both round-7 verdicts with their saved paths:
  - 5063: "**Verdict: SAFE. My round-6 B1 is cured.**" (`DOOR-APPEALS-a-r7-5063.md`);
  - 5064: "**Verdict: SAFE, and RULING 123: NO.**" (`DOOR-APPEALS-b-r7-5064.md`).
- It also carries every red, the assertions, journey 1 untouched, the doors owed and the revert line.
- **Assertions, by AST:** test_appeals goes 193 → 200 with none removed. The 7 added are the seal-fault witness's four (receipt absent; the page; `len(calls) == 2`; `[(1, 0, 'engaged')]`) and the closed-card case's three (receipt absent; the page; `[(0, 'closed_not_campus/none')]`).
- **Journey 1:** `git diff --quiet f96b80351 HEAD` over journey 1 and `tools/stranger_sources.json` gives rc=0. Door 5063's signature at `754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d` stands, and so does 5064's NO. No re-binding.

**Runs at the tip** (one per call, `SPINE_TEST_WORKER=4976`). All exit 0 / OK:

| module | result |
|---|---|
| test_appeals | `Ran 42 tests in 37.748s` |
| test_member_door | `Ran 6 tests in 19.562s` |
| test_journey_1_member_reports | `Ran 1 test in 24.560s` |
| test_deflection_channel | `Ran 12 tests in 17.977s` |
| test_human_act_actor | `Ran 10 tests in 18.238s` |
| test_api | `Ran 23 tests in 37.664s` |
| test_suite_integrity | `Ran 6 tests in 36.734s` |
| test_fictional_register | `Ran 13 tests in 11.881s` |
| test_stranger | `Ran 34 tests in 4.539s` |

- Map: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- Person-data guard over `f96b80351..HEAD`: 4 paths, 126 added lines, `line hits 0 [], joined []`.

**Files** (`f96b80351..3ccfd87c5`: 4 files, +126 −3)

| file | + | − | lines | sha256/16 |
|---|---|---|---|---|
| exchange/CHECKER_CHANGES.md | 42 | 0 | 1575 | a82b5fc82bd792f5 |
| packages/spine/api/app.py | 13 | 3 | 1888 | b8a6e1ff33d5501c |
| packages/spine/api/receipt_door.py | 3 | 0 | 416 | 830ea2a6e2a76313 |
| packages/spine/tests/test_appeals.py | 68 | 0 | 1661 | 5a68b0d31ba7e2f5 |

**Not done:** CI's Python 3.12, the full oracle and a real browser were not run. The seal fault was simulated in-process, not reproduced as a real database fault.

**Doors owed** (each round 8 under §4.8b, on the delta `f96b80351..3ccfd87c5`):
1. door 5063;
2. door 5064.

**Revert, newest first:**
`git -C <HOME>/Work/.libration-platform-worktrees/appeals-recut-4976 revert --no-edit 3ccfd87c5 805692e93 933187945 8c54027eb`, then round 8's `f96b80351 8e83f662e 01e50ae6c`. No revert has been run.

Pushed: nothing.

3ccfd87c57c1a5c38475c85ae5f15911a440f864
