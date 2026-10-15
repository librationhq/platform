*Saved verbatim by the orchestrating hand from maker 4976's round-8 SubagentHandback message (the minimal appeals path, round 8 on `claude/appeals-recut-4976`, `82fb510fa..f96b80351`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:56 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. The account's home path and its dash-encoded spelling are replaced by `<HOME>` in this carried copy, 1 time, before carry — ruling 287's one substitution, applied by the hand on 2026-10-15; the pre-substitution bytes are kept in the hand's scratchpad.*

MAKER 4976, round 8 on `claude/appeals-recut-4976`. B1 is cured on the receipt page's contest route: an emergency written there now gets the §5.8 deflection page and the render seal, the next sweep takes the card, and a queued alarm is told plainly that it waits in line. Door 5064's A1 and A2 are witnessed. Journey 1's bytes did not move, so door 5063's signature at `75407260…` stands and no re-binding was needed. All modules pass at the tip except `test_capability_ledger`'s by-design red. Nothing pushed, no `gh`, and no receipt printed: 0 receipt-shaped strings in any round-8 log.

**State**
- **Start** (12:28:56 IST, 2026-10-13): HEAD `82fb510fad456d3328b6b7ebb9b5008cd68efd02`, porcelain 0, 0 containers named 4976.
- **Close** (12:55:58): HEAD `f96b803518c8f537255e6c7faa03723453ac3af2`, porcelain 0 (`--ignored` included), 0 `__pycache__`, 0 containers.

**The commits** (on top of `82fb510fa`)

| commit | what | files (+/−) |
|---|---|---|
| `01e50ae6c` | B1 cured; 5064's A1/A2 witnessed | map +2 −1; app.py +21 −2; receipt_door.py +33 −4; test_appeals +152 −2; test_member_door +3 |
| `8e83f662e` | the deflection page's words for his sheet | SHEET-DRAFTS +12 |
| `f96b80351` | the round-8 note under entry 33 | register +68 |

**Item 1: B1 (`01e50ae6c`).**
- **The deflection.** When the contest's words trip the wire, `POST /r/{receipt}` answers with `receipt_door.deflection_page` instead of her status page. The page has the safety line, the member page's own deflection heading and two sentences, then a last line.
- **The seal.** When the contest engaged her card, the route seals that render by calling the member page's own callback, `deflection_rendered`. That gives one `redirect.deflection_sealed` and moves the card to `contact_attempted`, which pass 1 takes. If the callback answers 409 (nothing live, e.g. a closed card), nothing is sealed, so no false seal.
- **The queued alarm.** On a full window the last line says it waits in line, and nothing is sealed because nothing is engaged yet.
- The `ponytail:` ceiling that pointed at J6's pass 1c is struck.
- **Red first,** the new witnesses run against HEAD:
  - (h): `Tuples differ: (200,[118 chars]itle>Report status</title><body style='font:16[849 chars]ml>") != (200,[118 chars]itle>If someone may be in danger, call 911 now[546 chars]ml>")`
  - (i): `Tuples differ: (200,[118 chars]itle>Report status</title><body style='font:16[758 chars]ml>") != (200,[118 chars]itle>If someone may be in danger, call 911 now[564 chars]ml>")`
- **Green:** `Ran 4 tests … OK`.
- **What (h) asserts:** the deflection page byte for byte with its headers, one seal, `contact_attempted`, and the sweep producing `[('waiting_proof', None, 'callback_stage')]`.
- **What (i) asserts:** the queued page, overflow +1, 0 seals.
- **Bite:**
  - seal removed: `Lists differ: [(0,)] != [(1,)]`
  - queued alarm told it was received: `…p>We received what you said, and the campus wi… != …p>We saved what you said, but it is still wait…`

**Item 2: 5064's A1 and A2.** One witness, `test_the_RECEIPT_PAGE_route_s_own_REFUSALS_store_NOTHING`, covers:
- a 25,000-character `why`, a blank one and one with a NUL: each 422, her page unchanged, nothing stored;
- a receipt mixing her report id with another report's MAC: refused byte for byte;
- an appeal's own receipt posted: refused byte for byte, nothing written;
- an unsigned receipt with `_conn` patched to raise: refused, so no connection opens.

Bite:
- F1 (refused words filed): `Tuples differ: (200, b"<!doctype html>…[1032 chars]ml>") != (422, b"<!doctype html>…[930 chars]ml>")`
- an unsigned receipt opening a connection first: `AssertionError: a connection opened for an unsigned receipt`

**Item 3: 5063's A1.** It is noted in the register for his weekly lock (ruling 259, class 3). The two sentences are unchanged.

**Item 4: journey 1.** `git diff --quiet 82fb510fa HEAD` over journey 1 and `tools/stranger_sources.json` gives rc=0. Its sha256 is still `754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d`, so no re-binding is owed.

**Item 5: the round-8 note (`f96b80351`).**
- It quotes both verdicts with their saved paths:
  - 5063: "**Verdict: REFUSED, on one blocking finding.**", with its signing sentence verbatim;
  - 5064: "**Verdict: REFUSED, on one blocking finding (B1); RULING 123: NO.**".
- It records every red and bite and the 17 added assertions by AST: test_appeals 176 → 193, none removed; test_member_door 55 → 55, with only M6's word list growing by the five strings below.
- It also gives the DRAFT words with counts, the doors owed under §4.8b, and the revert line.
- One small disclosure: the drafts entry's heading says "drafted 12:37 IST", but the clock read 12:36:32 when it was written.

**DRAFT words** (also in `exchange/SHEET-DRAFTS.md`; `split()` counts)

| words | text |
|---|---|
| 9 | If someone may be in danger, call 911 now (the heading) |
| 8 | Your words suggest this could be an emergency. |
| 13 | Call 911, or Campus Safety at 555-0199 (demo) — a person answers, immediately. |
| 12 | We received what you said, and the campus will see it too. (contest received) |
| 17 | We saved what you said, but it is still waiting in line. Do not wait for it. (queued) |

The heading and the two middle sentences are the member page's existing deflection words, reused.

**Runs at the tip** (one per call, `SPINE_TEST_WORKER=4976`). All exit 0 / OK unless noted:

| module | result |
|---|---|
| test_appeals | `Ran 41 tests in 55.708s` |
| test_member_door | `Ran 6 tests in 21.564s` |
| test_journey_1_member_reports | `Ran 1 test in 24.483s` |
| test_journey_5_verifier_establishes | `Ran 1 test in 22.666s` |
| test_deflection_channel | `Ran 12 tests in 23.019s` |
| test_disposition_preflight | `Ran 6 tests in 22.818s` |
| test_human_act_actor | `Ran 10 tests in 20.467s` |
| test_governed_handoff | `Ran 91 tests in 675.619s` (12:41:17–12:52:33) |
| test_console | `Ran 54 tests in 20.578s` |
| test_api | `Ran 23 tests in 44.411s` |
| test_readability_floor | `Ran 4 tests in 0.024s` |
| test_suite_integrity | `Ran 6 tests in 43.876s` |
| test_fictional_register | `Ran 13 tests in 15.381s` |
| test_stranger | `Ran 34 tests in 5.586s` |
| test_tenancy_guard | `Ran 11 tests in 21.539s` |
| test_capability_ledger | `Ran 3 tests in 0.677s`, `FAILED (failures=1)` (see below) |

- **test_capability_ledger's one failure** is `"J-1.outsider: route GET /api/reports/{report_id} is not in the app's served routes"`, MB-1's by-design red and the only one.
- **test_governed_handoff and the load:** `uptime` read 13.79 / 13.12 / 9.72 before it and 12.48 / 11.53 / 10.64 after. The shell moved it to the background at its 600 s limit and it finished exit 0. While it ran I started only `test_readability_floor` (12:51:41, no database). Every other run came after it.
- **Map:** `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- **Person-data guard** over `82fb510fa..HEAD`: 7 paths, 291 added lines, `line hits 0 [], joined []`.
- No web file moved, so the web suite was not run.

**Files** (`82fb510fa..f96b80351`: 7 files, +291 −9)

| file | + | − | lines | sha256/16 |
|---|---|---|---|---|
| ARCHITECTURE_MAP.md | 2 | 1 | 1654 | e01b201870fb3167 |
| exchange/CHECKER_CHANGES.md | 68 | 0 | 1533 | 1818410f48ceff75 |
| exchange/SHEET-DRAFTS.md | 12 | 0 | 54 | 31cd03d81fd0b307 |
| packages/spine/api/app.py | 21 | 2 | 1878 | a3c885f5b1e31cc2 |
| packages/spine/api/receipt_door.py | 33 | 4 | 413 | bc297cda10152c72 |
| packages/spine/tests/test_appeals.py | 152 | 2 | 1593 | fadc243732ec0856 |
| packages/spine/tests/test_member_door.py | 3 | 0 | 676 | 7584a3fa419a2d4b |

**Not done, and why**
- **5063's A1 sentences** are left for his weekly lock, as the brief said.
- **A queued emergency contest's card** engages at the drain with no render. That is the same as a queued emergency report and the JSON door's queued contest (ruling 246's lane). The page now says honestly that it waits.
- **Not run:** CI's Python 3.12, the full oracle, a real browser.

**Doors owed** (delta `82fb510fa..f96b80351`, under §4.8b)
1. Door 5063, the ordinary door, re-reading B1's cure.
2. Door 5064, the 64(b) door, re-reading B1's cure.

No new ruling-123 signature is needed while journey 1 stays at `75407260…`; 5063's signature and 5064's NO over it stand.

**Revert, newest first:**
`git -C <HOME>/Work/.libration-platform-worktrees/appeals-recut-4976 revert --no-edit f96b80351 8e83f662e 01e50ae6c`, then round 7's `82fb510fa 687bb8f87 88d3e6f7e 0db7da2ba 6cff863a1 f3c93c7c1 3fec9f975 a32934f50 b1caea522 d72ce1823`. No revert has been run.

Pushed: nothing.

f96b803518c8f537255e6c7faa03723453ac3af2
