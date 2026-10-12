*Saved verbatim by the orchestrating hand from worker 4957's round-3 SubagentHandback message (M-GA round 3: the inheritance pin and the wordings; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:50 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4957, round 3: Gate A for the fake

Both doors' round-2 advisories are taken in two new commits on `claude/gate-a-fake-4957` over `5b292902`. Worktree: `/Users/deepankerseth/Work/.libration-platform-worktrees/gate-a-fake-4957`. Nothing is pushed or fetched, the tree is clean (`git status --porcelain --ignored` gives 0 lines), and 0 containers exist for 4957. I read both round-2 reports whole.

**Commits, numstats and files:**
- `eab37a8c`, the pin cure for 4991 round-2 A1: `test_console.py` +20 −0 (sha256/16 `06cb21154ef12451`, 2360 lines).
- `1868dfc0`, the wordings and the record:
  - `0129_the_app_role_may_read_the_console.sql` +4 −3 (`26d4172c07586e77`, 50 lines)
  - `ACTIVATION_SHEET.md` +1 −1 (`57459375a8baaf02`, 391)
  - `CHECKER_CHANGES.md` +19 −3 (`2eda12b1af7c0d51`, 764)
  - `test_migrations.py` +2 −1, comment only (`985006a4ad2aad72`, 1989)

**1. The pin (a checker change).**
- **What changed:** the pin's existing assertion is byte-identical: `self.assertEqual(members, sorted([applier, "spine_app"]), …)`. One assertion is added under it, reading `pg_auth_members` (`admin_option, inherit_option, set_option`). Before this commit no assertion read those options. The added assertion:
  `self.assertEqual(options, sorted([(applier, False, True, True), ("spine_app", False, False, True)]), …)`
- **Going beyond the ask:** ADMIN is pinned too, one column more than the brief asked for. An admin option would let a member grant the reader to others.
- **Red first.** I planted `WITH INHERIT TRUE, SET TRUE` in the migration with `sed`, ran the test alone, then restored the migration with `git checkout`:
  `AssertionError: Lists differ: [('postgres', False, True, True), ('spine_app', False, True, True)] != [('postgres', False, True, True), ('spine_app', False, False, True)]` · `Ran 1 test in 22.014s` · `FAILED (failures=1)`
- **Green:** at `eab37a8c`, `test_console` gives `Ran 54 tests in 21.726s` · `OK`. At the tip it gives `Ran 54 tests in 38.329s` · `OK`.
- **The register:** the round-3 note quotes the assertion before and after. It names the two doors owed on this change, an ordinary door and a 64(b) door, neither yet, and the bypass question for them.

**2. Each correction's new line (all in `1868dfc0`):**
- **4991 round-2 A2.** The round-2 note now says: "#6 also rewords the migration header and the allowlist comment in `packages/spine/tests/test_migrations.py` (+3 −1, comment only; the data value is unchanged) to say so."
- **4990 round-2 A1.** "Maker 4957's probe of `pg_auth_members` on a fresh database at #6 (door 4990 reproduced it at #9; …"
- **4990 round-2 A2.** In three places: the migration header, the allowlist reason and the round-2 note. Each now says: "the spelling ruling 240 chose for FD1c's cleanup role, applied here by analogy". The message of `2892fdb4` keeps the old words.
- **4990 round-2 A3.**
  - The sheet line now quotes "(the migration after 0128, `GRANT spine_console_reader TO spine_app WITH INHERIT FALSE, SET TRUE;`)".
  - The round-2 note now says: "No commit is rewritten; entry 32's intro and doors line are edited in place in #9, and this note says how."
  - Entry 32's "Why" bullet is kept as written, append-only.
- **The doors line** gains both round-2 verdicts:
  - door 4990, SAFE, its line "So the new step catches something no other step did.";
  - door 4991, SAFE, its line "So the grant's inheritance is now unpinned: a future `INHERIT TRUE` would pass every check.";
  - and the saved paths `…/journeys/DOOR-GA-a-round2.md` and `DOOR-GA-b-round2.md`.
- **Ceilings recorded in the round-3 note, not cured:**
  - 4991 round-2 A3: step 0 asks only the three modules in its tuple.
  - 4990 round-2 A4: `test_access_matrix`'s `tearDownClass` never calls `stop_db`. This predates the branch.

**3. Runs at the tip `1868dfc0`, one module per call, `SPINE_TEST_WORKER=4957`, all OK:**
- the witness: `Ran 1 test in 28.007s`
- `test_console`: `Ran 54 tests in 38.329s`
- `test_migrations`: `Ran 10 tests in 0.541s`
- `test_access_matrix`: `Ran 6 tests in 36.510s`. Its container `spine-intake-test-pg-4957` was left behind, as 4990 A4 says. I removed it with `docker rm -f -v`, and the count is 0 afterwards.
- `test_suite_integrity`: `Ran 6 tests in 52.220s`
- `tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`
- Local Python is 3.14 and CI runs 3.12, so these runs are not the same oracle.

**4. Person-data scan:** `pii.non_fictional_pii` over the added lines.
- Whole unit (`a2eed0dfb..HEAD`): "added lines scanned: 403; files with a non-fictional hit: 0".
- Round 3 only: "added lines scanned: 46; files with a non-fictional hit: 0".

**Disclosed:** the red-first plant was a `sed` edit of the migration in my own worktree, restored by `git checkout`. Porcelain was clean afterwards.

**Revert lines:**
- Round 3 alone: `git revert 1868dfc0 eab37a8c`
- The whole unit: `git revert 1868dfc0 eab37a8c 5b292902 48bca7ae c37ea9ef 2892fdb4 f8625b7c 44060bf5 b1481d8c 7043db49 264283d2`

1868dfc074ba6e9188661a1cd380fa938b832f50
