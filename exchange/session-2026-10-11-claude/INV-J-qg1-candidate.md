# INV-J (worker 4872): the QG-1 candidate `a77776208`, rebased onto main `a2eed0dfb`

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule. The harness flagged the hand-back as matching a settings-file pattern; the report only counts occurrences of a string in settings files and the hand read it as a finding.*

----

**Clock:** 2026-10-10 22:51 to 23:04 UTC (`date -u`).
**Tips:** main `a2eed0dfb`, candidate `a77776208`, C `e884b36e9`.
**Abbreviations:** SET = C:`exchange/SETTLEMENT-2026-10-01.md`; MAP = the delivery map in C; QG = the candidate file at `a77776208`.
**File save:** not attempted. I have no Write tool, and this harness tells sub-agents not to write report files. The root can save this text verbatim to `exchange/session-2026-10-11-claude/INV-J-qg1-candidate.md`.
**What I touched:** I read every candidate byte through git objects (`git -C "<main repo>" show a77776208:…`); I never opened the `.codex` QG worktree. My scratch worktree has been removed (`worktree list | grep -c 4872` = 0). The cherry-picks left unreferenced commit objects in the shared object store (`5285940df`, `da1c5b20b`, `a5391ab3c`). I opened no walled path, and no search printed a walled line.

## 0. Corrections to the brief
1. Main is **four** commits past `f05c1bc6`: L12-A1 `71fde761e`, L12-A2 `e961009ea`, L12-B `2ba82fec9`, DL1 `a2eed0dfb` (`git log --oneline f05c1bc6b..a2eed0dfb`). PII-1 is `f05c1bc6` itself, the base.
2. **`a77776208` is not the newest QG code.**
   - `b2dc6b289` contains it (`merge-base --is-ancestor` = 0), and so does `48f616b42`; the two carry identical code.
   - Both add +30/−6 to `test_console_route_guard.py`: a dependant leaf with an empty path is refused, and `_qg_routes` restores the lifespan and both exemption dicts.
   - MAP:740 cites guard `92abe1a6`, which is in that line.
3. **FD1c also edits journey 1 and conflicts with QG-1 textually** (§D). INV-D:183 names only EM-2 and QG-1.
4. **No pager branch exists.** `git branch --list '*pag*'` printed nothing. "The pager" is INV-D's proposed OP-2 (INV-D:231–237), which has no bytes.

## A. The delta against `f05c1bc6`
`git diff --numstat f05c1bc6b a77776208`, split by path class:

| class | files | + | − |
|---|---|---|---|
| product (`api/app.py`, `console_api.py`, `session.py`, `ConsoleShell.tsx`) | 4 | 48 | 14 |
| tests (`packages/spine/tests/*`, `ConsoleShell.test.tsx`) | 9 | 821 | 163 |
| `exchange/` | 50 | 3427 | 3 |
| `evidence/` | 2 | 314 | 0 |
| `ARCHITECTURE.md` | 1 | 13 | 0 |
| **total** | **66** | **4623** | **180** |

**The five commits** (`git diff --name-only c^ c`):
- `438d4acfd` is the independent red witness: tests only.
- `9af00f684` is the product change plus a census edit in the route-guard test.
- `438f7f13c` is records plus `ARCHITECTURE.md`, with no code.
- `e41e0ff92` adds the malformed-message red test.
- `a77776208` is the `session.py` repair.

**What the product change does.**
- **The guard.** It is the existing `require_operator` (`session.py:533`), added as a FastAPI dependency to four reads:
  - `console_queue` (QG `app.py:568–570`);
  - `console_card_evidence` (`app.py:598–601`);
  - `console_send_posture` (`console_api.py:404–406`);
  - `console_card_notices` (`console_api.py:981–984`).
- **Where it sits.** The dependency resolves before the handler opens `_conn()`. The session matrix enforces this with spies: protected `_conn` and the four readers must show a call count of 0 on every refusal (QG `test_session.py`, `qg_refusal_matrix`).
- **`session.py:331–333`.** `_verify_token` now returns None for a non-ASCII message before any signing.
- **`ConsoleShell.tsx`.**
  - `SessionRead` mounts its children only when `session.at === 'in'` (:80–81).
  - Storm (:881–883), CaseRoom (:909–914) and ThisSeat (:961–963) are wrapped in `SessionRead`.
  - It also adds a `DRAFT, not locked` note (:744). That is ruling 147's mark (QG `ARCHITECTURE.md:2104`).

**The open list.**
- **On main** (measured by importing the test module): 51 console rows, 8 ungated.
  - The 4 bootstrap routes, plus queue, evidence and send-posture, sit in `RATIFIED_PUBLIC`.
  - Notices sits in `DOCKETED_OPEN`.
  - `whoami` is already gated.
- **On the candidate:** `RATIFIED_PUBLIC` holds exactly the 4 bootstrap pairs (`test_console_route_guard.py:90–110`) and `DOCKETED_OPEN = {}` (:144).

**"Fires both ways": the witnesses.**
- `test_the_DOCKET_is_not_a_ratification` pins `DOCKETED_OPEN` empty (:540–566).
- `test_only_the_EXACT_FOUR_bootstrap_pairs_are_public` (:569–573).
- `test_public_and_docket_pins_REFUSE_quiet_data_exemptions` (:575–595) plants an exemption in each dict, and removes each bootstrap pair in turn; each pin must fail.
- `test_totality_REFUSES_new_openings_stale_exemptions_and_missing_bootstrap` (:724–767). Each of these must fail the totality tooth: an ungated route, a stale exemption after gating, and a missing bootstrap pair.
- Mount, cycle, budget and depth controls: QG_M1–M5, C1–C2, F1–F2 (:639–721).

**The session witness.** `qg_refusal_matrix` asks 18 reads. It sends the absent cookie to all 18 and six bad credentials (malformed, bad signature, expired, foreign tenant, missing seat, disabled seat) to the 4 newly guarded reads. For each it requires:
- a 401 with the flat body;
- no sensitive value in the response;
- the expected directory call count;
- zero protected `_conn` and reader calls.

Then an authenticated 200 control runs, and a removed session must get 401 again. `MalformedSessionMessageTest` holds 5 tests.

**Other edits.** Six other database-backed modules now sign in before the guarded reads: `test_api`, `test_console_ledger`, `test_console_notices`, `test_full_loop_rehearsal`, and journeys 1 and 3.

## B. Rebase onto `a2eed0dfb` (scratch, detached)
**The full cherry-pick of the five commits:**
- Commits 1–2 applied cleanly.
- **Commit 3 (`438f7f13c`) stopped on two conflicts:**
  - `exchange/CHECKER_CHANGES.md`, a content conflict at the file's tail (merged lines 702–741). Main's DL1 block (`a2eed0dfb`, +25: "Unnumbered preparation note, 2026-10-03 — DL1 integration" and "## DL1 observed local evidence") collides with the candidate's "## 32 · 2026-10-02 — QG-1 route occurrence census…".
  - `exchange/PROVISIONAL_SETTINGS.md`, add/add. Both sides created the file: main through L12-A2 `e961009ea` (193 lines), the candidate with 160 lines. Their shared imported prefix merges; the conflict is at merged lines 154–203. Main's PS-90–97 (FD1 cohort), PS-98–101 (FD1 web) and PS-102–103 (RA1) collide with the candidate's "QG-1 imported registration provenance".
- I aborted there.

**The code-only replay (commits 1, 2, 4, 5; this omits the records commit and resolves nothing):**
- Commits 1, 2 and 4 applied cleanly.
- Commit 5 conflicted only in `CHECKER_CHANGES.md` (its +4 lines); its `session.py` hunk staged cleanly.
- The resulting tree differs from `a77776208` under `packages/` and `web/` only by DL1's two delivery-receipt test files.

**Other facts:**
- Main's four commits share only those 2 exchange files with the candidate (`comm -12` of the two name lists).
- Main's checker register ends at `## 31`, so 32 is free on main.

## C. Test runs
Common setup:
- Command: `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4872 PYTHONPATH=<scratch> python3 -P -m unittest …`.
- `-P` stops the session worktree from shadowing the scratch tree; I checked the module `__file__`s first.
- Python 3.14.3; CI installs 3.12, so this is not the same oracle. Docker 29.8.1.

| tree | modules | verbatim result |
|---|---|---|
| main `a2eed0dfb` | suite_integrity + route_guard | `Ran 15 tests in 36.472s` / `OK` (exit 0) |
| main | route_guard alone | `Ran 9 tests in 0.035s` / `OK` |
| candidate as-is `a77776208` | suite_integrity + route_guard + session | `Ran 50 tests in 53.215s` / `FAILED (failures=1)` (exit 1) |
| code-only replay on main | the same three | `Ran 50 tests in 52.597s` / `FAILED (failures=1)` |
| replay code + `b2dc6b289`'s route-guard file | route_guard | `Ran 21 tests in 0.107s` / `OK` |

**The one failure, in both 50-test runs.**
- Test: `FAIL: test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE`.
- Message: `AssertionError: Lists differ: ['test_session.py::MalformedSessionMessageTest'] != []`.
- **Everything else passed:** route guard 21/21; session 23/23 (18 SessionSeamTest plus 5 Malformed).
- **Cause.** `test_suite_integrity.py:320–342` counts any `.TENANT` or `.DSN` attribute, or any `.connect` call, inside a class as a database read. `MalformedSessionMessageTest` uses `db_util.TENANT` only as a fictional string (QG `test_session.py:584, 589, 597, 611`) and never calls `start_db()`.
- **Consequence.** The candidate tip is RED on a statespec module that the gate runs. The class came in with `e41e0ff92`. MAP:13 records only "five token tests".
- The class also sits after `if __name__ == "__main__":` (:526; the class is at :530). The loader collects it, but a direct script run would not.

**Sabotage check of the guard (red direction).**
- Setup: on the replay tree, I restored main's `app.py` and `console_api.py` and ran the candidate's route-guard test.
- Result: `Ran 21 tests` / `FAILED (failures=1)`. The totality tooth named the four data GETs (evidence, notices, queue, send-posture) as ungated and undeclared.

**Map.** Regenerating `ARCHITECTURE_MAP.md` on the replay tree with `python3 -P tools/archmap.py` gives a 0-line diff against main's map. The candidate's records list map drift as outstanding (QG `ARCHITECTURE.md:2104`; `ORDINARY-RECORDS.md:50`); by this measurement it is not needed.

**Not run:**
- Web tests: the scratch tree had no `web/node_modules`. I did not install, and I did not borrow the main checkout's.
- Excluded by the brief: journeys 1 and 3, `test_api`, `test_console_ledger`, `test_console_notices`, `test_full_loop_rehearsal`, `test_stranger`, `test_capability_ledger`.

**Container.** `spine-intake-test-pg-4872` is absent after the runs (`docker ps -a` count 0). `db_util` removes containers with `rm -f -v` (`db_util.py:49`). I did not check volumes independently.

## D. What the landing would re-bind, and the contested files
**Bound files.** I compared sha256 digests of the 14 files in main's `tools/stranger_sources.json` against the base, main and the candidate.
- 12 match their pins everywhere.
- `test_journey_1_member_reports.py` moves from pin `65c7ab56d8c6` to `56ab5b5eb655`.
- `test_journey_3_recipient_guided.py` moves from pin `6a16e7bf691c` to `82588d5132de`.
- The candidate does not edit `stranger_sources.json`.
- `tools/stranger.py:132–149` (`check_source`) raises "source differs from reviewed contract" on any mismatch. It is called at `test_stranger.py:344, 387, 428, 474` and `stranger.py:165, 181, 233`. By reading (not run), `test_stranger` would not pass on the candidate as it stands.
- **So the landing waits on ruling 194** (`RULINGS_2026-09-30.md:444–446`) and act 1 (SET:195).
- I grepped for `stranger_sources` with counts only. It appears 0 times in `~/.claude/settings.json`, `~/.claude/settings.local.json`, the project's `.claude/settings.json` and this worktree's `.claude/settings.json`; the project's `settings.local.json` does not exist. So the permission rule is not established in those files.

**The bound edit cannot be split off.** Main's journey 1 lists the four GETs in `SESSIONLESS` and asserts `with_words == {"GET /api/console/queue"}` (`f05` line 549). Guarding the queue therefore requires editing a bound file.

**Contested files** (trial merges in memory with `git merge-tree --write-tree`):
- **`app.py` against EM-2** (`3d383b9d4`, based on `aec4670ba`).
  - EM-2's hunks: `aec` lines 35, 263–271, 710, 764, 811 and 822 (the `sms_inbound` span).
  - QG's hunks: `f05` lines 26, 568, 596 and 615.
  - No conflict in `app.py` or journey 1. The only conflicts are `ARCHITECTURE_MAP.md` and `stranger_sources.json`, neither of which QG touches; EM-2 is stale against main (its register ends at `## 24`).
  - EM-2 also re-binds journey 1, so whichever unit lands second re-binds it again.
- **`app.py` against FD1c** (`3cc18d0e4`, based on `a2eed0dfb`).
  - FD1c's one hunk appends 130 lines after `mount_console` at line 1656, so there is no overlap with QG in `app.py`.
  - **Journey 1 does conflict, in one hunk** (merged lines 211–231). QG rewrites the closing `SESSIONLESS` line and the `#:` comment after it; FD1c adds 5 routes to `SESSIONLESS`. FD1c does not re-bind journey 1 either.
- **`console_api.py` against the pager.** QG's hunks are at `f05` lines 4, 399, 410 and 973. Main's pager routes are at `console_api.py:2817, 2859, 3005, 3217`. No overlap.

## E. What the card still owes (MAP:740; `ORDINARY-RECORDS.md:48–52`)

| owed item | doable now on main's tree, without the owned fixture or Q94? |
|---|---|
| Unit checks | **Yes**, on main's `db_util`. Partly done here. Needs the integrity cure; the six other edited database-backed modules are unrun. |
| Bypass | **Yes**, by a door, using in-memory plants. |
| Rendering | **Yes**: `npm --prefix web ci` from the lockfile, then `npm --prefix web test` (`ConsoleShell.test.tsx` +263/−54). |
| E-star | **Partly.** The sabotage runs use main's fixture. But the E* list is records candidate `5851311b5` (113 names), whose commit says "IN_PROGRESS, independent candidate review and full gates unrun". Its digest also says it does not admit QG's replacement selector. This is a records/door dependency. |
| Two stale journey bindings and physical act 1 | **No.** It waits on ruling 194 / act 1. |
| Combined gates and CI | Only after act 1 and the cure. No owned fixture needed. |
| Two final sign-offs | After the combined gates. |
| Reproduction (stranger clone) | After act 1 (`check_source` refuses mismatched digests). |

None of these needs R291/R287 or Q94. The card (SET:130) names neither.

## F. Smallest honest next unit: QG-1r, the candidate's code re-cut on main
**Owns:**
- Product: `api/app.py`, `console_api.py`, `session.py` (one hunk each set, as in the candidate), `ConsoleShell.tsx`.
- Tests: `ConsoleShell.test.tsx`; `test_console_route_guard.py` taken from `b2dc6b289`; `test_session.py`; `test_api.py`; `test_console_ledger.py`; `test_console_notices.py`; `test_full_loop_rehearsal.py`; journeys 1 and 3; `stranger_sources.json` under act 1.
- Records: one `CHECKER_CHANGES` entry, numbered against main's tail; a `PROVISIONAL_SETTINGS` append after PS-103; the `ARCHITECTURE.md` correction; the J-QG-1 ledger row.

**One cure:** `MalformedSessionMessageTest` must stop reading `db_util.TENANT`, for example by using a literal fictional tenant. It should also move above `if __name__`.

**Witnesses, red first on main's product:**
1. The totality tooth (shown red here).
2. `qg_refusal_matrix`.
3. The malformed-message tests with `session.py:331–333` removed. I did not re-run this one; the records claim its red.
4. The ConsoleShell boundary tests.
5. Then green: suite integrity after the cure; journeys 1 and 3 with re-bound digests; and a stranger run that ends in the verifiable export.

**Order:** before FD1c and EM-2, so that journey 1's `SESSIONLESS` is re-cut and re-bound once.

## G. Unknowns
- Whether the six other edited database-backed modules pass at `a2eed0dfb` plus the candidate.
- Web results, and behaviour under Python 3.12.
- Whether act 1 happened by some route not visible here. Main's pins equal main's files.
- How FD1c's new sessionless GETs meet QG's `with_words`/`with_ids == set()` assertions.
- The "37/37 real-app pass" for `92abe1a6` in MAP:740, which I did not verify.
- Who sequences `app.py` and journey 1 across QG-1, FD1c, EM-2 and EM-1. EM-1's conflicts with QG-1 are main-lineage docstrings, not QG's hunks.
