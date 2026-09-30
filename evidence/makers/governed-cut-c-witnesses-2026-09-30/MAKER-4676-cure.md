*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay in this copy; nothing else differs from the report the agent wrote.*

*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the maker's hand-back message: the harness refused the maker's own report file, and the maker did not route around that. The scratch files beside this file are the maker's own.*

# MAKER 4676: the cure of door 4672's B1 and A1 on the C-W unit (PR-124)

*Maker 4676, Claude Opus 5.5. My definition pins xhigh effort; the founder asked for high, and I ran as defined. Written 2026-09-29.*

**I did not write `…/scratchpad/4676/REPORT.md`.** My harness tells sub-agents not to write report `.md` files and to return the findings as the final message. I treated that as the harness refusing the write, which is how door 4672 read the same instruction. So this message is the whole report, and I did not work around the refusal with a shell write. My working files are under `…/scratchpad/4676/`:
- `three-before.log` and `three-after.log`
- `module-races.log`, `module-races.time` and `module-races-fails.txt`
- `integrity.log`
- `commit-msg.txt`
- `volumes-*.txt`, `volume-owners-*.txt` and `ps-after.txt`

## Basis
- The first command, `git -C ".../gh-cut-c-witnesses-4663" rev-parse HEAD`, printed `3d821f5254df2c6c38a6552b59c11e370010a165`.
- WT is `~/Work/.libration-platform-worktrees/gh-cut-c-witnesses-cure-4676`, on branch `claude/gh-cut-c-witnesses-cure-4676`, created with the brief's own `worktree add` command. It printed "HEAD is now at 3d821f52".
- Worker id 4676, container `spine-intake-test-pg-4676`, port 5501+4676 = 10177.
- Maker 4663's worktree was untouched at the end: HEAD `3d821f52`, `status --porcelain | wc -l` printed 0.
- Maker 4664's worktree was untouched at the end: HEAD `0c8a6c38`, `status --porcelain | wc -l` printed 0.

## What I read before editing
- **Door 4672's B1 and A1**, and its item 4 table.
- **4664's 0127 at `0c8a6c38`**, read only:
  - `eh_episode_mirrors` has the new arm `ELSIF box.state='claimed' THEN UPDATE spine.emergency_handoff_outbox SET state='reconcile'` (line 1518).
  - The `manual_required` branch sets `NEW.recovery_pending:=EXISTS(… oo.state IN ('claimed','reconcile'))` (lines 917–918).
  - `eh_outbox_guard` refuses `NEW.state='cancelled' AND reason IS NULL` (line 1283), and emits `recovery_completed{not_seen}` when P is set (lines 1292–1297).
- **The rulings** in the record checkout `claude-continuation-20260923` (at `cca06d16`):
  - PR-117 (4), PR-123 (E-16) and PR-124;
  - contract §4's `cancelled` row and TC U6/S4c, as quoted in the 4653 and 4664 briefs and in door 4670's report.
- **In WT:** `exchange/TESTING_DOCTRINE.md`, and `THE_HANDOFF.md` §3.14–§3.18, §8 and §8.8.

## Files changed
`git show --numstat --format= HEAD` printed:
```
15	5	packages/spine/tests/test_governed_handoff_races.py
```
- The races module went from 1566 to 1576 lines.
- Its sha256 went from `823f3450257081fc` (both `git show 3d821f52:` and the working file) to `d3cbaa773b429f33` (`git show HEAD:`).
- `test_governed_handoff.py` is unchanged at sha256 `5f4ee1164f9ee3d7`.

## Commit
- Commit `203309dc76658bc8eaf5243d5a261ba9ccfa4a4a`, tree `80ecc5baa60903c05e06dd1117d980d8c90b6d96`, parent `3d821f52…`.
- Subject exactly as the brief gives it.
- The body quotes B1, gives the SQL and the rulings, the RED-on-B lines before and after, A1's two assertions and the maker line, and ends with a `Work manifest:` line that matches the numstat.
- **Local only.** `git ls-remote --heads origin claude/gh-cut-c-witnesses-cure-4676` printed nothing (exit 0). No push, no pull request.
- `git interpret-trailers --parse` printed four lines in one paragraph:
```
Landing-Basis: founder 2026-09-29 · PR124 C-W cure under live continuation
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Fable 5.1 <[an address-shaped token the person-data guard refuses, redacted]>
Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>
```
- **This departs from the brief's three-line block.** My harness's attribution instruction requires the commit to end with the Opus 5.5 co-author line, and an agent's brief does not override it. `evals/check_landing.py` treats only `landing-basis` as a singular trailer (`SINGULAR_TRAILERS`), so a second `Co-Authored-By` does not break that rule. If the three-line form is required, the orchestrator can amend it; I did not rewrite anything.

## The hunks (`git -C WT diff 3d821f52 HEAD`)
```
@@ -788,6 +788,7 @@  (C-W10)
         self.assertEqual(gh.cutc_episodes(self), 1, results)
+        self.assertTrue(paused.is_set(), 'the race did not happen: the loser never paused, so the two beats ran one after the other and this witness proved nothing')
         self.assertEqual(gh.cutc_operations(self, card).count('discovered'), 1)
@@ -827,6 +828,7 @@  (C-W11)
         self.assertEqual(len(receipts), 1, results)
+        self.assertTrue(paused.is_set(), 'the race did not happen: the loser never paused, so the two beats ran one after the other and this witness proved nothing')
         self.assertEqual(calls, {'accepted': 1})
@@ -934,13 +936,20 @@  (C-W16a docstring)
-        release_changed, owner_unavailable); the claimed row left for D
-        (`zz_eh_episode_mirrors` cancels pending rows only); after the lease,
-        D's lookup `not_seen` settles it `cancelled`, failures == [].
+        release_changed, owner_unavailable); in the same beat the claimed
+        row becomes `reconcile` with the episode's `recovery_pending` true —
+        an earlier possible entry is owed its recovery, never left a live
+        claim (PR-117 (4); contract §4's `cancelled` row: "if an earlier
+        possible entry exists it must be reconcile instead"; 0127's
+        `zz_eh_episode_mirrors` claimed arm, maker 4664's `7c622f8c`); after
+        the lease, D's lookup `not_seen` settles it `cancelled` (the guard
+        admits `cancelled` when `eh_invalid_reason` is non-null),
+        failures == [] — TRANSITION-CORRECTION U6/S4c's proof order,
+        `manual_required` then `recovery_completed` (not asserted here).
-        First RED on B: "a claimed row exists after B" (none), revocation case.
+        First RED on B: "B's claimed row is `reconcile` after the beat" (none), revocation case.
@@ -964,9 +973,10 @@  (C-W16a body)
-                self.assertEqual(self._states(x.card), [('claimed', 1)], out)
+                self.assertEqual(self._states(x.card), [('reconcile', 1)], out)
                 episode = gh.cutc_episode(self, x.card)
                 self.assertEqual((episode['phase'], episode['manual_reason']), ('manual_required', reason), out)
+                self.assertTrue(episode['recovery_pending'], out)
```
- `recovery_pending` is read from `gh.cutc_episode`, which returns `to_jsonb` of the episode row (H:3104–3107). No fixture was added.
- The post-lease `[('cancelled', 1)]` and `failures == []` expectations are unchanged.
- The diff touches no line carrying ⌁ or ⚑: `git diff 3d821f52 | grep -c -E '⌁|⚑'` printed 0.

## The three REDs on B, before and after (worker 4676)
The command is the brief's step 2, run as `env -C WT SPINE_TEST_WORKER=4676 python3 -B -m unittest -v …`. Both runs exited 1.

**Before** ("Ran 3 tests in 36.677s", "FAILED (failures=3)"):
- C-W16a, line 967: `AssertionError: Lists differ: [] != [('claimed', 1)]`
- C-W10, line 790: `AssertionError: 0 != 1 : {'loser': …`
- C-W11, line 829: `AssertionError: 0 != 1 : {'winner': …`

**After** ("Ran 3 tests in 35.334s", "FAILED (failures=3)"):
- C-W16a, line 976: `AssertionError: Lists differ: [] != [('reconcile', 1)]`
- C-W10, line 790: `AssertionError: 0 != 1 : {'loser': …`
- C-W11, line 830: `AssertionError: 0 != 1 : {'winner': …`

Each witness fails at the same assertion as before. Only the line numbers move, by the lines added above them:
- C-W11 moves +1, for C-W10's new line.
- C-W16a moves +9: seven docstring lines, plus one each from C-W10 and C-W11.

## The whole races module under default discovery
- **Command:** `env -C WT SPINE_TEST_WORKER=4676 python3 -B -m unittest -v packages.spine.tests.test_governed_handoff_races`, exit 1. Wall time was 1790688337 → 1790688450, 113 s.
- **Result:** "Ran 32 tests in 112.066s" and "FAILED (failures=20)".
- **Counts:**
  - `grep -c '\.\.\. ok$'` printed 12: the 11 `GovernedFakeReceiptTest` tests and C-W23(c).
  - `grep -c '^FAIL:'` printed 20.
  - `grep -c '^ERROR'` printed 0.
  - `grep -c '^Traceback'` printed 20.

Every FAIL, with the line of its first failing assertion and the start of its message:
- C-W6 R:502 `Lists differ: [] != [('claimed', 1)]`
- C-W7 R:532 `Lists differ: [] != [('claimed', 1)]`
- C-W8 R:576 `0 != 1`
- C-W9 R:616 `0 != 1`
- C-W14 R:664 `0 != 1`
- C-W18 R:691 `0 != 1`
- C-W10 R:790 `0 != 1`
- C-W11 R:830 `0 != 1`
- C-W17 R:865 `None != 1`
- C-W16a R:976 `Lists differ: [] != [('reconcile', 1)]`
- C-W16b R:1028 `Lists differ: [] != [('claimed', 1)]`
- C-W16c R:1092 `0 != 1`
- C-W27 R:1123 `Lists differ: [] != [('claimed', 1)]`
- C-W19 R:1196 `Lists differ: [] != ['reconcile']`
- C-W20 R:1233 `None is not True`
- C-W21a R:1307 `0 != 10`
- C-W21b R:1326 `0 != 9`
- C-W21c R:1353 `0 != 9`
- C-W23a R:1493 `0 != 1`
- C-W23b R:1527 `Lists differ: [] != ['reconcile']`

Against door 4672's item 4 table, every message is identical except C-W16a's. Every line number equals the door's plus the lines added above it: +0 before line 790, +1 for C-W11, +2 for C-W17, and +10 for everything after C-W16a.

## Regression and identity
- **Byte identity, before and after the commit.** `git -C WT diff --quiet 3d821f52 HEAD -- packages/spine/tests/test_governed_handoff.py db/ packages/spine/triage packages/spine/worker.py packages/spine/paging.py` gave exit 0 both ways. `git diff --name-only 3d821f52 HEAD` names only the races module.
- **Suite integrity.** `env -C WT SPINE_TEST_WORKER=4676 python3 -B -m unittest packages.spine.tests.test_suite_integrity` printed "Ran 6 tests in 34.008s" and "OK" (exit 0).
- **Architecture map.** `env -C WT python3 -B tools/archmap.py --check` printed "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration" (exit 0).
- **Working tree.** `git -C WT status --porcelain | wc -l` printed 0 after the commit.

## What the brief asked that I did not do, and why
- **The report file.** Not written, because the harness refused it (see the top).
- **The trailer block.** It has four lines, not three (see Commit above).
- Everything else the brief asked for was done.
- By the brief's own terms I did not:
  - push, open a pull request, or run the `acceptance_` methods;
  - run `test_governed_handoff` (it is byte-identical and outside the brief's commands);
  - change anything outside the three witnesses.

## What I could not verify
- **Whether the new C-W16a expectation holds.** It is established by reading only. The `reconcile` state with `recovery_pending` true after C.1, and `cancelled` after the lease, need the C-P performer on 4664's SQL. My base `3d821f52` does not carry 4664's SQL, and I did not read or run W2 at `86a30ffa`.
- **The proof order.** The docstring cites TC U6/S4c's order; the witness does not assert it, and the docstring says so.
- **Whether the pauses fire on B.** Both C-W10 and C-W11 fail at their first assertion before reaching the new `paused.is_set()` line, so that line never executed on B. Its RED and GREEN behaviour is unverified.
- **Every σ bite.** None is re-measured here, because each σ needs the performer.

## Revert
`git -C "~/Work/.libration-platform-worktrees/gh-cut-c-witnesses-cure-4676" revert --no-edit 203309dc76658bc8eaf5243d5a261ba9ccfa4a4a`

This is an additive revert. The branch is local only.

## Closure
- **Container.** `docker ps -a --filter name=spine-intake-test-pg-4676` printed nothing (exit 0), both before and after my runs.
- **Child processes.** Using a `ps -axo pid,command` snapshot, `grep -c -E "cutc_child_main|SPINE_TEST_WORKER=4676|gh-cut-c-witnesses-cure-4676"` printed 1. That one match is pid 66448, the `zsh -c` wrapper of my own measuring command, whose text contains the pattern. There were no test children.
- **Volumes before**, by id:

| Volume | Owner |
|---|---|
| 3da7507a | -85 |
| 7e6cf19d | none |
| 9cd26430 | none |
| 147cd290 | -86 |
| 892c55f8 | -1019 |
| b68ff35d | none |
| d8b0b02e | -732 |
| d79c49f5 | none |

- **Volumes after:**
  - The same set minus 3da7507a and 147cd290. Those belonged to workers 85 and 86, whose own runs ended; I did not touch them.
  - `comm -13` of the sorted before and after lists printed 0 lines, so no volume is new.
  - None of the volumes is owned by `spine-intake-test-pg-4676`.
