*Saved verbatim by the orchestrating hand from worker 4937's third SubagentHandback message, round 3 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:36 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed. The hand verified before saving: `217e84054` (two commits) over `80ed230a3`, tree clean, numstat as stated, journey 1 unchanged at `fb3aea824dd8ecfc`, `committing` present in `submit`, the receipt sentence in `RESCUE_CLOSED`, not pushed.*

# MAKER 4937, round 3

**Two commits over `80ed230a3`, not the one asked for:** `4e86bebaa` (the cures) and `217e84054` (a test rename). The rename came after a whole-module run went red, and history is append-only, so I did not amend. Local only: not pushed. The tree is clean (0 porcelain lines), the 4937 container count is 0, and the time was 12:35 IST.

Numstat over `80ed230a3`:
- ARCHITECTURE_MAP.md 5/5 (regenerated)
- member_front_door.py 2/1
- web_attempts.py 7/3
- test_fd1c_native_gate.py 79/1

**Cure 1: the 503 lead.** `RESCUE_CLOSED` now has the hand's new wording, pinned whole.
- **Witness:** `test_words_of_a_received_report_are_not_called_unsent_when_unread`.
- **Red on `80ed230a3`:** `AssertionError: 'If you already have a receipt for it, it was received.' not found in "<h1>Receipt cannot be confirmed</h1>…`. The new pin also turned (c) and both paths of the stopped/database-fault test red.

**Cure 2: an error at the COMMIT itself.** Today's answer was a defect, so I fixed it.
- **The witness, and how I made the commit fail:** `test_words_that_may_have_landed_at_a_failed_commit_are_never_unsent`. I patched psycopg's `Transaction.__exit__` so the first main-transaction COMMIT raises `AdminShutdown` (sqlstate 57P01). It runs twice: once with the commit landed, once rolled back.
- **What today's code said:** in both cases the person saw the read-only words under "unsent", even when the report had landed. Red: `AssertionError: Lists differ: ['The ramp at the east entrance of Loop Ha[105 chars], ''] != []` (the not-landed run reads `[106 chars]`).
- **The fix:** `submit` sets `committing` once only the COMMIT remains. Any error after that point, of any sqlstate, goes to `CommitUnconfirmed`. That handler reads the attempt fresh: a landed report shows its receipt; one that did not land gets the standing 503, and the attempt stays ISSUED so it can be sent again.
- **The witness changed after its first red run, so I re-proved the red by sabotage:** removing `committing or` gives the same two `Lists differ` reds. Restored, `cmp` 0.
- **Two fixes to my own witness on the way:** psycopg 3.3.4 names the main transaction `""`, not `None` (`transaction.py:78`); and the fault had to fire only once, because the fresh read after it also commits.

**Green, all four witnesses:** `Ran 4 tests` / `OK`.

**Why the second commit.** The whole module then went red on base test `test_web_authority_stopped_legacy_reports_still_land` with `(200, 'queued') != (200, 'admitted')`. That test posts without raising the damper's limit of 20 unverified reports per 60 s, and the module's 55 s run shares that window. My two new tests each landed one more report before it. I renamed them so they sort after it and marked the ceiling with `ponytail:`. The base test is unchanged.

**Modules on HEAD:**
- test_fd1c_native_gate: `Ran 25 tests in 54.873s` / `OK`
- test_journey_1_member_reports: `Ran 1 test in 20.596s` / `OK`, still `fb3aea824dd8ecfc`
- test_api: `Ran 23 tests in 41.377s` / `OK`
- test_suite_integrity: `Ran 6 tests in 39.666s` / `OK`
- archmap: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`

**AST check:** `base functions: 31; changed or missing in the tree: 0`, and no assertion was removed anywhere. Assertions added:
- received-report test (+7): status 503; `RECEIVED` in main; `<p>{RESCUE_CLOSED}</p>` in main; `RECEIVED` before the read-only box; the read-only words; counts +1; the first send returns 303.
- commit-time test (+10): read-only list empty; "unsent" not in the page. If landed: 200, "The report was initially admitted.", row COMMITTED, counts +1. If not landed: 503, "This does not establish whether an earlier submission was received.", row ISSUED, counts unchanged.

**The two member-facing sentences now in the delta:**
- RESCUE: "Your draft could not be sent from that page. If you already have a receipt for it, it was received. Otherwise your words are below, unsent: check them and send again."
- RESCUE_CLOSED: "Your draft could not be sent from that page, and a new form cannot open right now. If you already have a receipt for it, it was received. Otherwise your words are below, unsent: copy them somewhere safe and send them later from the report page."

Revert: `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/fd1c-python-r3 revert --no-edit 80ed230a396eb2a97f06fe85312e920898ed37c4..217e84054d0514811bfbedde067aee60ca9d7c05`

217e84054d0514811bfbedde067aee60ca9d7c05
