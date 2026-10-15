*Labelled copy made by maker 5092 at 17:47:51 IST, 2026-10-15, for MB-1's landing: the original is `exchange/session-2026-10-11-claude/journeys/M-MB1-RECUT-5080-round2-report.md` in the orchestrating hand's checkout, committed on its local session branch at `35ffbfaad` (2026-10-13 03:14:58 IST; not pushed), sha256 25c184570cf69e73307cc588b816c6f55038066403ec8bc9bb14f82d18a0447d. On the hand's instruction on the account name, this copy replaces this machine's home path by the token `<HOME>`, exactly 1 time as a path; nothing else differs.*

*Saved verbatim by the orchestrating hand from worker 5080's round-2 SubagentHandback message (M-MB1-RECUT round 2 on claude/mb1-recut-5080, 98d3f142b..db89321a7; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 11:41 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5080, round 2 on `claude/mb1-recut-5080` (report)

Worker 5080. Door 5088's two blocking findings are cured: journey 1, `test_member_door`, `test_deflection_channel` and `test_disposition_preflight` now compare the status page byte for byte, with its whole header set. Every leak shape the doors found is red. All seven modules I was asked to run are OK, and the landing check is clean. No door has read round 2 yet: ruling 123's conditions 1 and 2 are re-asked of doors 5087 and 5088.

I committed only to my own branch. I did not push, fetch, run `gh`, edit another worktree or spawn an agent. I read both door reports whole before editing. The ledger and matrix rows are drafted only, in my scratch.

**Clock** (`date`, IST): started Mon Oct 12 07:07:26, closed 07:30:24.

## State
- **At start:** HEAD `98d3f142b09674b487f5176daaf3cfbb2903492c`, porcelain 0, containers named 5080: 0.
- **At close:** HEAD `db89321a77e298cbfa467c5c88e9bcd054e9a361`, porcelain 0, containers named 5080: 0. Not pushed.

## The items

**1. B1, the page compared byte for byte, with its whole header set (`cc0f717eb`).**
- Journey 1 gains `_page_html(texts)` (`:295`) and `_page_headers(api, body)` (`:323`).
  - `_page_html` builds the page's exact bytes from the expected sentences through `ride_back._html`'s shell. It does not call `receipt_door.render`, so a change inside the renderer cannot move the expectation with it.
  - Its `ponytail:` names the ceiling: the shell is shared, so a change inside the shell moves both sides.
- Journey 1 asserts the bytes and the headers at ④'s opened page (`:615-619`) and at all five `shown` calls (`:788-794`).
- `test_member_door`'s `_says` asserts the same for every M-case (`:197-202`).
- **The raw fixture loops are kept,** ahead of the byte compare. They add no case now. My standing law forbids deleting an assertion, so removing them is the hand's call, as a checker change.
- **Red,** in a scratch copy with the route sabotaged, each restored with `cmp` 0:
  - another report's id in a hidden span: journey 1 `FAILED` at `:615`; keyed past `received`, `FAILED` at `:865` via `shown` `:788` ("her status page of her closed report carries bytes beyond its words"); `test_member_door` `FAILED` (M5 `:475`);
  - her report id as `uuid.hex`: journey 1 `FAILED` at `:615`; member_door `FAILED (failures=2)` (M1 `:260`, M5 `:475`);
  - her card id in an `X-Card` header: journey 1 `FAILED` at `:617` ("her receipt page carries a header beyond its own"); member_door `FAILED (failures=2)`.
- **Green** in W: member_door `Ran 6 tests in 19.907s` / `OK`; journey 1 `Ran 1 test in 24.772s` / `OK`.

**2. B2, deflection, plus preflight per 5088's A4 (`07ca60559`).**
- Deflection's `read()` (`:282-287`) and preflight's `status()` (`:170-171`) now assert two things:
  - the page equals, byte for byte, the page its own words make (`_page_html(_page_texts(…))`);
  - the header set is exactly the page's own.
- With the callers' unchanged words comparisons, that is the whole page, as main's JSON equality was. It is stronger than the door's example of equality with a web report's page, because it refuses an addition on either channel. That is why I did not add a web fixture.
- **Red:**
  - door 5088's sabotage (her words in a hidden span only when `source_channel <> 'member_web'`): deflection `FAILED` at `read` `:282`, called at `:292`: `"<!do[631 chars]</p><span hidden>Fictional channel fixture</sp[13 chars]tml>" != "<!do[631 chars]</p></body></html>"`;
  - the hex id: preflight `FAILED` at `status` `:170`, called at `:176`.
- **Green:** deflection `Ran 12 tests in 18.981s` / `OK`; preflight `Ran 6 tests in 19.166s` / `OK`.

**3. 5087's A3, M5's returned case (`8df989ea3`).**
- `test_member_door` M5, `:514-526`: a report filed, its card moved to `triaged`, a `card.reterminalized {"verdict_error": true}` staged, then `_says(receipt, _page(door.REENTERED_TRIAGE, private), "back in triage after a verdict error")`.
- **Red first,** with her report id leaked on the returned page only:
  - before the commit: `Ran 6 tests in 22.996s` / `OK` (the hole);
  - after: `FAILED` at M5 `:525`, "her status page back in triage after a verdict error shows '<report id>'".
- **Green:** `Ran 6 tests in 21.030s` / `OK`.

**4. 5087's A4 and 4818's A5, words (`3738c2061`).**
- The `receipt_door.py` docstring (+5 −1) now names both ceilings:
  - a receipt never expires (PLAN-V2 F-6, his);
  - with `SPINE_SESSION_SECRET` unset, each process signs with its own ephemeral key, so a receipt stops opening after a restart and on another worker.
- The drafted J-1.interrupted row in `…/scratchpad/5080/ledger/` now reads "while the operator-session secret is set and unrotated (…; unset, each process signs with an ephemeral key, so a receipt fails after a restart and across workers)".
  - The ledger test's own `check()` and `_id_refusals()` still return `[]`, and the counts are still AMBER 61 / RED 62.
  - The drafted file's sha256 is now `4c1673778ab28a3f`; the round-1 copy is kept beside it.

**5. 5088's A2 and A3 (`a8fb39ad1`).** A dated correction note in the register, +6 −0:
- 32a's "Not run here: test_stranger" is stale: I ran it OK at `98d3f142b`, and so did both doors.
- The Codex pick's message says "Nothing had ever run on these bytes", where its source said "in any record I found". Its `(cherry picked from …)` line was written by hand after `--no-commit`.

**6. Of the hand's list, I touched only A8's docstring sentence (`b1dea6292`).** It reads: "The register checks addresses and telephone numbers, not names, so a role-typed node labelled with a person's name prints that name: only the graph's labels keep a person off this page."
- 5087's A1 (matrix row M and the 3.1.1 correction ride the landing), A6 (5087's report into J-1.interrupted's evidence cell), A7 (the ruling-235 records land first) and A9 (appeals items 5–7) are untouched. They are left to the landing.

**Re-binding (`324283015`).**
- `check_source` at `b1dea6292`, 07:23:07: `REFUSED (Refused): source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
- Digest `d7fee6f1287b7f35099d4587810821da53035a49f93a6f90fe7969f3efa5fe83` → `3daaecf52295e689aec5ecfcd7a806b3c2572c149e5466a7e8a9c6a11e4becc2` (56,994 bytes).
- At 07:23:31: `PASS: 14 files, required_ids 6 reviewed_base ac26388c`. Only journey 1's digest differs.

**EM-1 collision, recomputed.** EM-1 is now at `a947eb415`, and its journey 1 is unchanged since `50385f18f`. The conflict is the same single block (`:103-146`), and the same hunk resolves it. The resolved file now hashes to `74bcd2e4f9b8b4c52507e3ba5a1d5d015e156d08493ef50d4e3c24c7707fe697` (57,830 bytes).

**7. The round-2 note (`db89321a7`).** Appended to the register, +69 −0:
- both verdicts quoted, with their paths;
- the commit map;
- every added assertion, with what it sits beside;
- every red;
- the re-binding;
- ruling 123 re-asked: condition 1 asks door 5087 to sign `3daaecf5…` in words; condition 2 asks door 5088 to re-read and answer again;
- the runs, the advisories left to the hand, and the revert order.

**Nothing was removed.** The removed lines are three import lines widened to import more names, one re-wrapped docstring line and the contract's old digest. Assertion calls by syntax tree: journey 1 98 → 102, member_door 52 → 54, deflection 43 → 45, preflight 50 → 52. Test counts are unchanged.

## 8. Runs after the last code commit (one module per call, `SPINE_TEST_WORKER=5080`)
| module | result |
|---|---|
| test_member_door | `Ran 6 tests in 18.570s` / `OK` |
| test_journey_1_member_reports | `Ran 1 test in 20.035s` / `OK` |
| test_deflection_channel | `Ran 12 tests in 17.355s` / `OK` |
| test_disposition_preflight | `Ran 6 tests in 17.157s` / `OK` |
| test_stranger | `Ran 34 tests in 4.684s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 35.039s` / `OK` |
| test_fictional_register (after the note) | `Ran 13 tests in 11.460s` / `OK` |

- `npm --prefix web test`: `Test Files  11 passed (11)` / `Tests  375 passed (375)`.
- `tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- Person-data guard over round 2's 186 added lines: `[]`.
- `evals/check_landing.py --base a2eed0dfb… --head db89321a7…`: `✓ all five checks clean`, 23 commits, 0 digest claims, person-data clean over 5629 added lines.

## Files (round 2, `98d3f142b..db89321a7`)
| + | − | sha256 (16) | file |
|---|---|---|---|
| 75 | 0 | 86e49037fc2d66aa | exchange/CHECKER_CHANGES.md |
| 8 | 1 | 8aac02bcb12a0c46 | packages/spine/api/receipt_door.py |
| 13 | 1 | 219d540e871494bb | packages/spine/tests/test_deflection_channel.py |
| 7 | 1 | e1608515498b74e5 | packages/spine/tests/test_disposition_preflight.py |
| 55 | 0 | 3daaecf52295e689 | packages/spine/tests/test_journey_1_member_reports.py |
| 27 | 1 | adbc5c6ded93f765 | packages/spine/tests/test_member_door.py |
| 1 | 1 | 017b8655f8e225c7 | tools/stranger_sources.json |

## Revert, newest first
`git -C <HOME>/Work/.libration-platform-worktrees/mb1-recut-5080 revert db89321a7 a8fb39ad1 324283015 b1dea6292 3738c2061 8df989ea3 07ca60559 cc0f717eb`, then round 1's `98d3f142b 398223c8d 284e8cb7a 68e10fd35 474625022 1eb503ebb e176afe09 62e7d7e31 38db00f19 33082948d 9eff425d9 a6cd038ac c7464ab08 5e7839e2e aa3d4f281`.

`324283015` and `cc0f717eb` revert together, never one alone. Nothing is pushed, so `git -C H branch -D claude/mb1-recut-5080` plus removing the worktree also undoes everything.

## What I did not do, and why
- **No door has read round 2.** Ruling 123's conditions 1 and 2 are asked, not met.
- **The raw fixture loops are kept,** as explained under item 1.
- **I did not add a web-report fixture to deflection.** The byte compare against the expected page is stronger and needs none.
- **Not touched:** 5087's A1, A6, A7 and A9; 5088's A1 (ruling 125's location in the brief) and A5 (the digest is valid on this base only). They are the hand's or the landing's. `exchange/CAPABILITY_LEDGER.md` and the matrix are untouched (ruling 125).
- **`test_capability_ledger` was not re-run.** It is red by design until the hand applies the drafted rows, and the rows still check `[]`.
- **Disclosed:** I issued the seven final module runs in one tool block. The logs' birth and modification times (07:25:21 → 07:25:40 → 07:26:01 → … → 07:27:17) show they ran one after another, each starting as the previous ended, so no container was shared.
- Scratch is `…/scratchpad/5080/r2/`: sabotage script, logs, messages and `mf2/resolved.py`. No walled path was opened.
