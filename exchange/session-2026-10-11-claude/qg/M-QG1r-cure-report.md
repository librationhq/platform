I cured `test_sms_help` in one commit on `claude/qg1r-session-guard-4883`. It went red as you predicted, and is green after the client signs in. The sweep found no other test that reads the four guarded routes without a session. Not pushed, no landing, no network. 05:17–05:24 IST by `date`; worker 4883, Python 3.14.3.

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

## Commit

**`b6b0eef4f4636045924476c979c85d1c30a04708`** — "QG-1r: test_sms_help's client signs in before it reads the human queue". Its parent is `d87ac506f`.
- numstat: `8	0	packages/spine/tests/test_sms_help.py`
- sha256 of the file at the tip: `e0d364a59783d3af84d65b89c18b1b3634aa1fc03b0eac0d679d205a22c3d547` (first 16: `e0d364a59783d3af`)
- The body carries the red and green lines. The last paragraph is the two trailers (`Claude-Session: libration-phase-1-784211`, `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`), and `git interpret-trailers --parse` reads both.

**The cure:** `setUpClass` now signs the class client in as the seeded fictional seat `ops-lead`, using `test_session.PW`, right after the client is created. It raises if that sign-in is refused. This follows commit 7 (`c7fd906c8`, test_api) and `test_process_export.py:180`.
- The SMS webhook (`app.py:714–716`) takes no session dependency, so the module's webhook posts are unchanged.
- `RATIFIED_PUBLIC` and `DOCKETED_OPEN` are untouched, no exemption was widened, and no assertion was removed.
- `test_sms_help` is not one of the 14 bound files, so the prepared register still holds: 14 of 14 postimage digests equal their blobs at `b6b0eef4f`.

## Red, at `d87ac506f`

`test_sms_help`: `Ran 4 tests in 16.888s` / `FAILED (failures=3)`
- `test_HELP_files_a_marked_card_visible_to_human_intake (matched=True)` and `(matched=False)`. Both fail via line 95 into the read at :77–78.
- `test_queued_HELP_keeps_its_intent_until_the_real_drain_files_it` fails at line 151.
- All three: `AssertionError: 401 != 200 : {"detail":"this seat has no witnessed session — an operator must sign in. This refusal does not say whether a session was absent, expired, or forged, deliberately."}`

## Green, on this commit's tree

`test_sms_help`: `Ran 4 tests in 17.621s` / `OK`

## The sweep

**Commands** (run in W, walled paths excluded):
1. `git -C W grep -nE "/queue|send-posture|/evidence|/notices" -- '*.py' ':!sheets' ':!exchange' ':!evidence' ':!crucible/ANSWERS*' ':!*DOSSIER*'` gave 164 lines in 41 files.
2. A second grep looked for paths built indirectly: `cards/{x}/{y}`, string concatenation, and the bare words `"evidence"`, `"notices"`, `"queue"`, `"send-posture"`.
3. A third grep covered non-Python files, plus `web/src`, `scripts`, `crucible` and `infra`.

**Lines examined.** These are every GET of one of the four reads in a test:
- **test_api** `:496` is the 422 probe, signed in since `c7fd906c8`. `:635` and `:652` are evidence reads after the sign-in at `:621–627`.
- **test_console_ledger** `:664` asserts the 401. `:670` comes after `qg_login`.
- **test_console_notices** `:406` asserts the 401. `:415` comes after `qg_login`.
- **test_full_loop_rehearsal** `:790` asserts the 401. `:793`, `:885` and `:1098` come after `_sign_in` (`:792`, `:814`, `:1095`).
- **Journey 1** `:520` asserts the 401. `:568`, `:571`, `:581` and `:587` come after the sign-in.
- **Journey 3** `:246` is the `notices()` helper, which asserts 200 and is used only after `_sign_in`. `:277` and `:347` assert the 401.
- **test_process_export** `:183` comes after the sign-in at `:180`.
- **test_session** `:40–41` is the refusal matrix.
- **test_sms_help** `:77`, `:150` and `:159` were the reds, now cured.

**Discarded as not GETs of the four reads:**
- Act routes: `/notices/{x}/approve|reject|resolve|withdraw|instruction` and `send-posture/freeze[/lift]`.
- Reads of other routes: `test_console_ledger:434` and journey 5 `:208` read ledger and export, which were already guarded.
- A SQL view: `test_console.py:516`.
- Comments, docstrings, and "evidence" or "notices" used as dictionary keys or table names.
- Non-test files: the web tests stub fetch, and the crucible files are markdown.

**Every module the sweep names, run on this commit's tree**, one process per module with `SPINE_TEST_WORKER=4883`:

| module | result |
|---|---|
| test_process_export | `Ran 1 test in 18.220s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 37.596s` / `OK` |
| test_console_route_guard | `Ran 21 tests in 0.109s` / `OK` |
| test_session | `Ran 23 tests in 16.535s` / `OK` |
| test_api | `Ran 23 tests in 35.733s` / `OK` |
| test_console_ledger | `Ran 9 tests in 16.988s` / `OK` |
| test_console_notices | `Ran 12 tests in 16.136s` / `OK` |
| test_full_loop_rehearsal | `Ran 1 test in 16.611s` / `OK` |
| test_journey_1_member_reports | `Ran 1 test in 19.772s` / `OK` |
| test_journey_3_recipient_guided | `Ran 1 test in 28.041s` / `OK` |
| test_sms_help | `Ran 4 tests in 17.621s` / `OK` |

- `test_suite_integrity` is in the table because the commit edits a test class. The cure adds no SQL statement, so `test_tenancy_guard` was not owed and I did not re-run it.
- `web/dist` was absent for this round, because I had removed it last round. Journey 1 therefore took its no-build branch. The earlier round passed it both with and without `web/dist`.
- Limit: this is a static sweep. It cannot rule out a caller that builds these paths some way grep cannot see; the full oracle is the check for that.

## State and revert

- Container `spine-intake-test-pg-4883` is gone (count 0). `git status --porcelain --ignored` on W is empty.
- Branch tip: **`b6b0eef4f4636045924476c979c85d1c30a04708`**, local only, not pushed.
- **Revert this commit alone:** `git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/qg1r-4883" revert --no-edit b6b0eef4f`
- **Revert the whole unit if it ever lands:** `git revert --no-edit ea89861cb^..b6b0eef4f`, together with `git apply exchange/qg1r-binding-2026-10-11/REGISTER.inverse.diff` if the register was applied.
- **Unpushed, removing it is your act:** `git -C "/Users/deepankerseth/Work/Libration AI Platform" worktree remove "/Users/deepankerseth/Work/.libration-platform-worktrees/qg1r-4883"`, then `branch -D claude/qg1r-session-guard-4883`.
