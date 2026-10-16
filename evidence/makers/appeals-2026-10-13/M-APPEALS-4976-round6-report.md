*Saved verbatim by the orchestrating hand from maker 4976's round-6 SubagentHandback message (M-APPEALS round 6 on `claude/appeals-recut-4976`, `3a45ca946..39f4e7ac6`: doors 5063 r4 and 5064 r4's advisories cured, journey 1 re-bound again; the round was cut by the fourth strike with its commits made and finished after the resume; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:01 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. The account's home path and its dash-encoded spelling are replaced by `<HOME>` in this carried copy, 1 time, before carry — ruling 287's one substitution, applied by the hand on 2026-10-15; the pre-substitution bytes are kept in the hand's scratchpad.*

MAKER 4976, round 6 on `claude/appeals-recut-4976`. All ten items were committed before the cut, and the round-6 note is final apart from one wrong sentence, corrected by an appended line. At the tip `39f4e7ac6`, every run in the list passes except `test_capability_ledger`, whose one failure is MB-1's by-design J-1.outsider row. Journey 1 was re-bound again, so ruling 123's two doors are owed again. Nothing pushed or fetched, no `gh`, no PR.

**The cut.** The session limit stopped me at about 14:15 IST on 2026-10-12. By then all eleven round-6 commits through `c53ad7f69` were made, and I was partway through the module runs: at that tip test_appeals, test_member_door, journeys 1 and 5, test_human_act_actor, test_deflection_channel, test_disposition_preflight, test_console, test_api, test_suite_integrity and test_fictional_register had passed. "Now the product change in `_appeal`" was from earlier; that change is `071204109`. I resumed at 01:46:51 IST on 2026-10-13 and found HEAD at `c53ad7f6999de77d13335cd1ea0eb8115206869e`, porcelain 0 lines, 0 containers named 4976, matching the hand's measurement.

**State at close** (01:55:36 IST): HEAD `39f4e7ac6ecae99ede298b459f1b709c9d3cd8f5`; porcelain 0, `--ignored` included; 0 `__pycache__`; 0 containers; `web/node_modules`, `dist` and `tsbuildinfo` removed. My scratch copies are deleted, and no log of mine holds a quoted string shaped like a receipt.

**The commits** (all on top of `3a45ca946`; nothing rewritten)

| commit | item | files (+/−) |
|---|---|---|
| `cf7dc3272` | 1, 5064 A1 | test_appeals +36 −1 |
| `7bae2bb16` | 2, 5064 A2 | test_appeals +31 −0 |
| `4bc431cd5` | 3, 5064 A3 | test_appeals +10 −1 |
| `d91efacdb` | 4, 5064 A4 | test_appeals +37 −2 |
| `071204109` | 5, 5063 A2 | app.py +13 −9; test_appeals +25 −0 |
| `ba8bcd52a` | 8, 5064 A8 / 5063 A4 | test_human_act_actor +9 −1 |
| `beed4aca6` | 9, 5063 A3 | disposition_read.py +5 −2 |
| `e037cbafd` | 6, 5064 A6 / 5063 A5 | journey 1 +19 −5 |
| `5d8376437` | 6, journey 1 re-bound | stranger_sources +1 −1 |
| `3fc069e34` | 7, the citation | register +9 |
| `c53ad7f69` | 10, the round-6 note | register +65 |
| `39f4e7ac6` | correction after resume | register +8 |

- **Item 1, `cf7dc3272`:** the four-answers and nobody-holds-it witnesses now compare each page whole, bytes and full header set, and check the receipt is absent first.
  - At HEAD, K1, K2 and K3 each passed (`Ran 2 tests … OK`).
  - With the new witnesses:
    - K1 red: `"<!do[583 chars]</p><span hidden>a17c5435-4663-4fb1-92fb-9fbc2[244 chars]tml>" != "<!do[583 chars]</p><p>You do not need to report it again. <sm[188 chars]tml>"`
    - K2 red: `"<!do[585 chars]p><p>2026-10-12</p><p>You do not need to repor[203 chars]tml>" != …`
    - K3 red: `"<!do[289 chars]/h1><span hidden>c555510b-c200-42b4-9157-b47e7[233 chars]tml>" != "<!do[289 chars]/h1><p>You said this was wrong. <small>DRAFT —[177 chars]tml>"`
  - Green: `Ran 2 tests … OK`.
- **Item 2, `7bae2bb16`:** an appeal's receipt opens nothing on a campus that is not fictional, tested the way MB-1's M4 tests the report page.
  - Red under C2: `Tuples differ: (200, b"<!doctype html><html lang=en><meta[531 chars]ml>") != (404, b"<!doctype html><html lang=en><meta[451 chars]ml>")`. Green: OK.
- **Item 3, `4bc431cd5`:** the T8 witness now files `range(20)` → `range(23)` reports, pinned as 20 admitted and 3 queued, and asserts her queued anchored alarm drains first, at tripwire priority.
  - Under C3 the committed witness passed (OK). The new one fails: `AssertionError: 'appeal_id' not found in {'priority': 'normal', …`. Green: OK.
- **Item 4, `d91efacdb`:** an alarm's receipt is proved before it queues (new campus T9; its flag is turned off and restored after).
  - Red under C1b: `Tuples differ: (200, b'{"disposition":"queued","card_id":[131 chars]ll}') != (404, b"<!doctype html><html lang=en><meta[451 chars]ml>")`. Green: OK.
- **Item 5, `071204109` (behaviour change):** an un-anchored appeal on a campus that is not fictional now gets a reply with the disposition, `card_id`, `appeal_id` and the 911 flags, and no `words`, `mark` or receipt.
  - Red first, the new witness run against HEAD: `Tuples differ: ('appealed', 'You said this was wrong. A named human h[28 chars]ked') != ('appealed', None, None)`.
  - Green: `Ran 3 tests … OK`, alongside the two-people and nobody-holds-it witnesses.
- **Item 8, `ba8bcd52a`:** the fixture now has `"via": "receipt"`, plus `tripwire` (with `TRIPWIRE_VERSION` imported) and a fictional `provenance`. Data only: the AST count is 44 → 44 assertion sites, so no red is possible. 10 OK.
- **Item 9, `beed4aca6`:** the comment now says "her receipt", corrected in place (lawful for a comment), with the old words and the date beside it. It also says no page offers a late contest. That surface is the founder's under item 38; nothing was built for it.
- **Item 6, `e037cbafd`:** journey 1 can no longer print a receipt when an assertion fails. The meaning is unchanged; by AST, 119 → 123 sites:
  - The reply-dict equality loses its `"receipt"` key; the receipt is now checked separately by `self.assertTrue(appealed.json()['receipt'] is None, …)`.
  - Three `self.assertFalse(<receipt> in <page>, …)` checks run before the pages' equality checks.
  - The ④ loop and `shown` loop keep their `assertNotIn` calls unchanged, but no longer list the receipt.
  - Bite: with her receipt leaked into her page, journey 1 fails at `AssertionError: True is not false : her receipt page carries her receipt`. That log holds no receipt-shaped string; its only 43-character runs are the test name, a file path and separator lines. Green: OK.
- **Item 6, `5d8376437`, journey 1 re-bound under ruling 123:**
  - Refusal first, over `e037cbafd` with the old digest, at 14:08:15 IST: `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
  - After the edit, at 14:08:31: `source contract OK`.
  - The digest moves `d4d558be6f9c6d4ef462a914adf5758c3c45655c133287dbec181ffc33623c38` → `8597d395d58490c6be068457269fbfb91e66746c0e3fb2e64edc6385b5c0ed0f` (68,737 bytes). Journey 5's digest does not move.
- **Item 7, `3fc069e34`:** a dated, appended line points the round-4 citation at `appeals/DOOR-APPEALS-a-over-round3-5063-RESTORED.md`.
- **Item 10, `c53ad7f69`:** the round-6 note under entry 33. It quotes both verdicts with their paths: 5063's "**Verdict: SAFE. No blocking finding.**" with its two signing sentences, and 5064's "**Verdict: SAFE, and RULING 123: NO.**". It carries the door's condition: no record may say her receipt page answers "was I covered, and why not?" until the founder answers item 38, and J-1.appeals' evidence must read "outcome shown; reason sealed, not shown". It also has every red, every changed assertion by AST (test_appeals 143 → 161, none removed), the re-binding and the revert order.
- **After the resume, `39f4e7ac6`:** an appended correction. The note says "Two campuses are added"; round 6 adds one, T9 (T8 is from round 5b). The rest of the note stands as final, and the cut is recorded.

**Runs at `39f4e7ac6`**, once each, one per call, `SPINE_TEST_WORKER=4976`. All exit 0 / OK unless noted:

| module | result |
|---|---|
| test_appeals | `Ran 35 tests in 41.802s` |
| test_member_door | `Ran 6 tests in 27.165s` |
| test_journey_1_member_reports | `Ran 1 test in 31.457s` |
| test_journey_5_verifier_establishes | `Ran 1 test in 24.822s` |
| test_human_act_actor | `Ran 10 tests in 21.998s` |
| test_deflection_channel | `Ran 12 tests in 23.859s` |
| test_disposition_preflight | `Ran 6 tests in 22.305s` |
| test_console | `Ran 54 tests in 19.938s` |
| test_api | `Ran 23 tests in 46.354s` |
| test_suite_integrity | `Ran 6 tests in 44.239s` |
| test_fictional_register | `Ran 13 tests in 14.355s` |
| test_stranger | `Ran 34 tests in 7.844s` |
| test_pii | `Ran 18 tests in 23.547s` |
| test_capability_ledger | `Ran 3 tests in 0.866s`, `FAILED (failures=1)` (see below) |

- **test_capability_ledger's one failure** is `J-1.outsider: route GET /api/reports/{report_id} is not in the app's served routes`. That is MB-1's by-design red, and the only one.
- **Web:** `npm ci` added 167 packages; `npm test` 12 files, 377 passed; `npm run build` clean, "built in 470ms".
- **Map:** `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- **Person-data guard** over `3a45ca946..HEAD`: 7 paths, 268 added lines, `line hits 0 [], joined []`.

**Files** (`3a45ca946..39f4e7ac6`: 7 files, +268 −22; whole branch since `db89321a7`: 26 files, +3296 −96)

| file | + | − | lines | sha256/16 |
|---|---|---|---|---|
| exchange/CHECKER_CHANGES.md | 82 | 0 | 1350 | cfdcb1470d265f83 |
| packages/spine/api/app.py | 13 | 9 | 1800 | acb31f5fae4f5168 |
| packages/spine/console/disposition_read.py | 5 | 2 | 185 | 76fdd44f9fdb29c1 |
| packages/spine/tests/test_appeals.py | 139 | 4 | 1316 | ee9a20f79c946a4b |
| packages/spine/tests/test_human_act_actor.py | 9 | 1 | 1078 | 88c284a963e3fc99 |
| packages/spine/tests/test_journey_1_member_reports.py | 19 | 5 | 1168 | 8597d395d58490c6 |
| tools/stranger_sources.json | 1 | 1 | 27 | 6270124ae96a3107 |

The register is +422/−0 over the whole branch.

**What I did not do, and why**
- **No late-contest form on `/r/{receipt}`.** That surface is the founder's under item 38, as the brief said.
- **5064's A5 is untouched.** Her receipt is now a write capability carried in a URL, while D12 says only "see". That question is for the founder with item 38.
- **Standing as recorded:** the page's `queued={false}` and door 5063's earlier A3.
- **Not run:** CI's Python 3.12, the full oracle, a real browser, and modules outside the list (`test_governed_handoff`, `test_readability_floor`, the rest of `test_damper`).
- **Trailers:** the eleven commits before the cut carry `Claude-Session: https://claude.ai/code/session_0156dvruAeechNVNWiviCYqm`; the post-resume `39f4e7ac6` carries the harness's current `https://claude.ai/code/session_01Chhd87BjKWtsAk8BrQpneN`.

**Doors owed**
- **A fresh ordinary door and a fresh ruling-64(b) door,** each over the record and the delta `3a45ca946..39f4e7ac6`.
- **Ruling 123's two again for journey 1** at `8597d395…`: an ordinary signature over the bound bytes, and the second door's NO. Journey 5's digest did not move, so 5063's signature and 5064's NO over it still stand.

**Revert, newest first:**
`git -C <HOME>/Work/.libration-platform-worktrees/appeals-recut-4976 revert --no-edit 39f4e7ac6 c53ad7f69 3fc069e34 5d8376437 e037cbafd beed4aca6 ba8bcd52a 071204109 d91efacdb 4bc431cd5 7bae2bb16 cf7dc3272`, then round 5b's list. No revert has been run.

Pushed: nothing; the brief says push nothing.

39f4e7ac6ecae99ede298b459f1b709c9d3cd8f5
