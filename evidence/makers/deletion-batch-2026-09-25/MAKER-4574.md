*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 5 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER REPORT: the engine share's cure after door 4569 (maker 4574)

*Maker 4574 (Claude Opus 5.5). Brief: `…/546409d0-…/scratchpad/briefs/batch-engine-cure-MAKER-4574.md`. I spawned no agents. I did not land, merge, open a pull request or touch `main`. I did not judge my own work. Written 2026-09-25 21:22:29Z (2026-09-26 02:52 IST), from `date -u` and `TZ=Asia/Kolkata date` run just before writing. My scratch, logs and scripts are in `/private/tmp/claude-501/-Users-<user>/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4574/` (called `4574/` below).*

## 0. The tip, the two commits, the revert

- **Built on:** `beadafd0ee54921c0a309986961cc6921e510624`, which is the tip of `claude/batch-engine-4557` and one commit on `96a6c051`.
  - At 21:09:17Z, `git fetch origin` and then `git rev-parse` printed `origin/main` = `e04556f53c33540b384a729d2c4e7f25e55865e0` and `origin/claude/batch-engine-4557` = `beadafd0…`.
  - At 21:21:28Z, after the fetch before the push, `origin/main` was unchanged (`e04556f5…`).
- **Worktree:** `~/Work/.libration-platform-worktrees/batch-engine-4574`, on the new branch `claude/batch-engine-4574`. I created it with `git worktree add -b … beadafd0`. I left it in place for the doors.
- **Container:** `spine-intake-test-pg-4574` (`SPINE_TEST_WORKER=4574`, port 10075). Both runners removed it with `docker rm -f -v`. At the end, `docker ps -a --format '{{.Names}}' | grep -c 4574` printed `0`.
- **The two commits** (`git log --oneline origin/main..HEAD`):
  - `2e411352 tests: the engine share restores six tests that carried signal (door 4569 B1, B2, A2, A4) and a section header (A1)` (mine)
  - `beadafd0 test: the deletion batch, engine share (G2a G2b G7 G6a G5 G3a) — 17 deleted, 12 folded into their end-to-end tests, 1 strengthened (maker 4557)`
- **Pushed:** `2e41135207607c9c8f78b5f4e931990b832d2fa3`. After `git fetch`, `git rev-parse HEAD origin/claude/batch-engine-4574` printed that sha on both lines. `git status --porcelain | wc -l` printed `0`.
- **Revert:** `git revert 2e41135207607c9c8f78b5f4e931990b832d2fa3`. This takes the branch back to beadafd0's bytes. To revert the whole share, also run `git revert beadafd0ee54921c0a309986961cc6921e510624`.
- **Trailers** (contiguous, from the brief). The `Claude-Session` line uses this session, as the launching message ordered:
  - `Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a6c051`
  - `Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>`
  - `Claude-Session: https://claude.ai/code/session_01MFUVHVfGpZ7YgBvUT5U49C`

  The harness reminder asked for `Claude Opus 5.5 (1M context)`. I used the brief's form, as maker 4557 did. `check_trailers` parsed both commits.

## 1. What was restored — the ast proof

**How I restored.**
- `4574/restore.py` takes every restored byte from `git show 96a6c051:<file>`.
- `test_criteria_dedupe.py` = the base minus the three dedupe tests that stay deleted: `ONE_PERSON_REACHED_TWICE` (row 25), `DEDUPE_PUTS…` (row 22) and `A_LATER_REASON…` (row 2). Tip→new is `+75/−0`.
- `test_console_posture.py` = the base bytes. The batch's only hunk in that file was row 11 and its pointer comment. `git diff --quiet 96a6c051 HEAD -- …posture.py` gave rc 0.
- `test_notify_compose.py`: row 13's method, taken from the base by ast span, is inserted where it stood.
- **No helper or import was removed with any of the six.** `Audience` and `_aud`/`_r` stayed in the dedupe module. The compose test uses only `self.conn`, and the one import the batch removed (`snapshot_commitment`) served rows 15 and 17, which stay deleted.
- No module-level name had to come back.

**Proof.** `4574/astproof.py` extracts each method with `ast.get_source_segment` from `96a6c051` and from the committed bytes. I ran it on the working bytes before the commit, and again after it with porcelain empty (`astproof.out`). Verbatim:

```
row 24 test_criteria_dedupe::Dedupe.test_HIGH_NEED_SURVIVES_ANY_ORDINARY_MEMBERSHIP lines=11 sha16=a667e678cce9e910 equal=True
row 13 test_notify_compose::TheSignedContent.test_the_trigger_says_WHY_in_the_catalog lines=14 sha16=ae86d44628216e79 equal=True
row 20 test_criteria_dedupe::Dedupe.test_A_PERSON_IS_ONE_PERSON_ACROSS_ENTITIES_NOT_PER_ENTITY lines=7 sha16=14e68da8f8165939 equal=True
row 21 test_criteria_dedupe::Dedupe.test_DEDUPE_PRESERVES_EVERY_FIELD_IT_DOES_NOT_OWN lines=35 sha16=3045442db9ffa7a8 equal=True
row 23 test_criteria_dedupe::Dedupe.test_EVERY_REASON_SURVIVES_THE_MERGE_NOT_THE_FIRST_ONE_FOUND lines=18 sha16=9d11ce9597301a28 equal=True
row 11 test_console_posture::SendPostureTest.test_a_campus_that_never_threw_its_switch_is_OPEN lines=8 sha16=98c50a00cc73707a equal=True
A1 header base:890-891 == work:898-899 equal=True '    # ── 6 · THE PROTECT AXIS MOVES (D-6) ─────────────────────────────────'
ALL EQUAL
```

`astproof rc=0`. On the A1 line, both pairs are 1-based line numbers (blank line, header), which I confirmed with `sed -n` on both commits: base 890–891 and HEAD 898–899.

## 2. The header (A1)

- **Where it goes.** In `test_console_holds.py`, base line 890 (blank) and line 891 (`    # ── 6 · THE PROTECT AXIS MOVES (D-6) ─…`) are restored after the row 18 fold's last line (`"claims a move that did not happen")`). They sit before `def test_the_LAST_obligation_ending_moves_the_PROTECT_AXIS_to_protect_complete(`.
- **Diff.** Tip→new is `+2/−0`. At HEAD they are lines 898 (blank) and 899 (header); at base they were 890 and 891.
- **What stays.** The row 18 fold is kept, since row 18 is not in the restore list.

## 3. The `ponytail:` line corrected

**Which fold is touched.** Rows 20, 21, 23 and 24 were FOLDs into FL (`test_full_loop_rehearsal::…ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE`). Rows 11 and 13 were DELETE "nothing caught" rows, so they had no fold. The FL comment block that lists the nine folded tests is kept byte-identical, and only its `ponytail:` line changed (`+10/−2`).

**Before:**
```
        # ponytail: WREN is reached twice through ONE entity by two sources;
        # the several-entities shape of the dedupe fold is not walked here.
```
**After:**
```
        # ponytail: WREN is reached twice through ONE entity by two sources,
        # her declaration last, and every sealed field sits at this walk's
        # own values — one shape. The shapes it does not walk stay carried
        # by the restored test_criteria_dedupe tests (door 4569 B1, A2):
        # test_A_PERSON_IS_ONE_PERSON_ACROSS_ENTITIES_NOT_PER_ENTITY and
        # test_EVERY_REASON_SURVIVES_THE_MERGE_NOT_THE_FIRST_ONE_FOUND
        # (several entities), test_HIGH_NEED_SURVIVES_ANY_ORDINARY_MEMBERSHIP
        # (the high-need reason in either order) and
        # test_DEDUPE_PRESERVES_EVERY_FIELD_IT_DOES_NOT_OWN (every field
        # dedupe does not own, at a non-default value).
```

**Other stale mentions.** No other `ponytail:` line existed in the touched files (`grep -n ponytail` over the five). The only other pointer that the restores made false was the posture comment ("the campus-OPEN default's witness was deleted…"). It went away when the file returned to its base bytes.

## 4. Red first, then green, under each σ (pasted)

**The runner.** `4574/sigrun.py` runs each σ in turn. Output is in `4574/sigrun.out` and per-run logs are in `4574/logs/`. For each σ it:
1. asserts that porcelain equals exactly my five modified test files;
2. records the target's sha256/16 and runs `git apply` on door 4569's own diff from `…/383a960a-…/scratchpad/4569/sigma/`, where all five survive;
3. runs each restored test id in its own `python3 -m unittest` process with `SPINE_TEST_WORKER=4574`;
4. runs `git checkout -- <target>`, re-checks the sha, and runs each test again;
5. re-asserts porcelain.

This happened on the uncommitted cure, before the commit; the committed bytes are those bytes (porcelain 0 after the commit). The σ were applied to the tip WITH the restored tests. Verbatim (`sigrun rc=0`):

```
== D4569-N1 target=packages/spine/criteria/people.py porcelain-as-expected=True
  apply rc=0  sha16 2e243784c103a2cf -> d1daa97a9646bf67
  [D4569-N1-red-…] rc=1 Ran 1 test in 0.000s / FAILED (failures=1)
      FAIL: test_HIGH_NEED_SURVIVES_ANY_ORDINARY_MEMBERSHIP (…Dedupe.test_HIGH_NEED_SURVIVES_ANY_ORDINARY_MEMBERSHIP) (order=[True, False])
      File "…/batch-engine-4574/packages/spine/tests/test_criteria_dedupe.py", line 73, in test_HIGH_NEED_SURVIVES_ANY_ORDINARY_MEMBERSHIP
      AssertionError: False is not true
  restored sha16=2e243784c103a2cf RESTORED-OK
  [D4569-N1-green-…] rc=0 Ran 1 test in 0.000s / OK
  porcelain-after-as-expected=True
== D4569-J1 target=db/migrations/0106_the_signed_words_cannot_move.sql porcelain-as-expected=True
  apply rc=0  sha16 725aeec037d580cf -> 96e05febba9550d7
  [D4569-J1-red-…] rc=1 Ran 1 test in 17.001s / FAILED (failures=1)
      FAIL: test_the_trigger_says_WHY_in_the_catalog (…TheSignedContent.test_the_trigger_says_WHY_in_the_catalog)
      File "…/batch-engine-4574/packages/spine/tests/test_notify_compose.py", line 981, in test_the_trigger_says_WHY_in_the_catalog
      AssertionError: 'D-086' not found in 'The clause (2)\'s immutability-after-approval rule — the half that refuses the change at rest. §5.6\'s sentence "any change to CONTENT after approval invalidates it" is TRUE mechanically, by three guards together: (1) this trigger refuses a post-approval content
  restored sha16=725aeec037d580cf RESTORED-OK
  [D4569-J1-green-…] rc=0 Ran 1 test in 17.062s / OK
  porcelain-after-as-expected=True
== D4569-B2 target=packages/spine/criteria/people.py porcelain-as-expected=True
  apply rc=0  sha16 2e243784c103a2cf -> a87fe510b78db99f
  [D4569-B2-red-…] rc=1 Ran 1 test in 0.002s / FAILED (failures=1)
      FAIL: test_DEDUPE_PRESERVES_EVERY_FIELD_IT_DOES_NOT_OWN (…) (field='rules_applied')
      File "…/test_criteria_dedupe.py", line 189, in test_DEDUPE_PRESERVES_EVERY_FIELD_IT_DOES_NOT_OWN
      AssertionError: Tuples differ: () != (('contains', 'fwd'),)
  restored sha16=2e243784c103a2cf RESTORED-OK
  [D4569-B2-green-…] rc=0 Ran 1 test in 0.000s / OK
  porcelain-after-as-expected=True
== D4569-M1 target=packages/spine/criteria/people.py porcelain-as-expected=True
  apply rc=0  sha16 2e243784c103a2cf -> 395e1da2731ca351
  [D4569-M1-red-…A_PERSON…] rc=1 Ran 1 test in 0.000s / FAILED (failures=1)
      File "…/test_criteria_dedupe.py", line 120, in test_A_PERSON_IS_ONE_PERSON_ACROSS_ENTITIES_NOT_PER_ENTITY
      AssertionError: 3 != 1
  [D4569-M1-red-…EVERY_REASON…] rc=1 Ran 1 test in 0.000s / FAILED (failures=1)
      File "…/test_criteria_dedupe.py", line 56, in test_EVERY_REASON_SURVIVES_THE_MERGE_NOT_THE_FIRST_ONE_FOUND
      AssertionError: 3 != 1
  restored sha16=2e243784c103a2cf RESTORED-OK
  [D4569-M1-green-…A_PERSON…] rc=0 Ran 1 test in 0.000s / OK
  [D4569-M1-green-…EVERY_REASON…] rc=0 Ran 1 test in 0.000s / OK
  porcelain-after-as-expected=True
== D4569-L1 target=packages/spine/console/posture.py porcelain-as-expected=True
  apply rc=0  sha16 752890f70a61bf36 -> fe854b6ed08d3c7a
  [D4569-L1-red-…] rc=1 Ran 1 test in 16.617s / FAILED (failures=1)
      File "…/test_console_posture.py", line 171, in test_a_campus_that_never_threw_its_switch_is_OPEN
      AssertionError: False is not true
  restored sha16=752890f70a61bf36 RESTORED-OK
  [D4569-L1-green-…] rc=0 Ran 1 test in 16.129s / OK
  porcelain-after-as-expected=True
container removed rc=0
ALL RED-THEN-GREEN
```

**Lines elided.** Where a line reads `…`, I shortened only the path or the repeated test id. The first three runs keep their `FAIL:` line; for M1 and L1 I show the file/line and assertion lines only. The full lines are in `4574/sigrun.out`.

**What each red matches.**
- The failing assertions are the ones door 4569 reported at base: N1 `:86`, J1 `:1069`, B2 `:232`, M1 `:147`/`:69` and L1 `:171`.
- The line numbers now differ because the three dedupe tests that stay deleted sit above them.
- **Not re-run by me:** that nothing else at the tip catches these σ. That is door 4569's measurement (§3, B1, B2, A2, A4), and it did not change: I added no E\* assertion.

## 5. The modules in one process (Ran N, before → after)

**The run.** `4574/suite.py` is adapted from door 4569's `suite.py`. It runs maker 4557's 19 modules in shard order, all in ONE process with one `TextTestRunner` per module, followed by `test_tenancy_guard` and `test_suite_integrity`. Those two run because the restored tests carry SQL: posture's `tenant_id = %s` SELECT and compose's `obj_description` read.
- Started 21:14:34Z and ended 21:21:11Z. Log: `4574/suite_tip.log`.
- Header: `tip-4574 modules 129 | shards [22, 22, 22, 21, 21, 21] | check_complete [] | sha16 c1efd675d8ad4feb`, identical to the line of maker 4557 and door 4569.
- End: `tip-4574 TOTAL-BAD 0` · `suite exit 0` · `container removed rc 0` · `wrapper rc=0`.

**Figures.** "Before" is maker 4557's after-figure at beadafd0 (its §6.1, the same as door 4569's tip column). "After" is my line, verbatim.

| shard · module | before (4557) | after (4574), verbatim | Δ |
|---|---:|---|---:|
| 1 · test_adapter_sources | 16 | `Ran 16 tests in 0.024s` OK | 0 |
| 1 · test_campus_window | 6 | `Ran 6 tests in 16.353s` OK | 0 |
| 1 · test_criteria_expand | 27 | `Ran 27 tests in 34.209s` OK | 0 |
| 1 · test_graph_release | 22 | `Ran 22 tests in 16.923s` OK | 0 |
| 1 · test_route | 29 | `Ran 29 tests in 51.146s` OK | 0 |
| 2 · test_criteria_people | 23 | `Ran 23 tests in 16.681s` OK | 0 |
| 2 · test_notify_compose | 20 | `Ran 21 tests in 34.300s` OK | **+1** |
| 2 · test_proof_merkle | 1 | `Ran 1 test in 16.571s` OK | 0 |
| 3 · test_criteria_seal | 34 | `Ran 34 tests in 17.431s` OK | 0 |
| 4 · test_console_holds | 27 | `Ran 27 tests in 20.999s` OK | 0 |
| 4 · test_console_posture | 10 | `Ran 11 tests in 16.622s` OK | **+1** |
| 4 · test_freeze | 13 | `Ran 13 tests in 16.888s` OK | 0 |
| 5 · test_criteria_declared | 24 | `Ran 24 tests in 16.015s` OK | 0 |
| 5 · test_full_loop_rehearsal | 1 | `Ran 1 test in 17.764s` OK | 0 |
| 5 · test_third_party_verifier | 21 | `Ran 21 tests in 28.101s` OK | 0 |
| 6 · test_criteria_dedupe | 9 | `Ran 13 tests in 0.001s` OK | **+4** |
| 6 · test_proof_chain | 1 | `Ran 1 test in 15.937s` OK | 0 |
| 6 · test_q34_q35 | 2 | `Ran 2 tests in 16.440s` OK | 0 |
| 6 · test_tranche_stop_law | 40 | `Ran 40 tests in 0.014s` OK | 0 |
| x · test_tenancy_guard | 11 | `Ran 11 tests in 16.637s` OK | 0 |
| x · test_suite_integrity | 6 | `Ran 6 tests in 26.596s` OK | 0 |

**Totals.** The 19 modules go 326 → 332 (+6). The six restored tests account for all of it, and no other figure moved.

**Cross-check.** `4574/removed.py` counts `test*` methods by AST: `total base 355 maker-tip 326 work 332 | removed at work 23 in 14 modules | restored 6`.

## 6. The corrected counts (door 4569 A1, re-derived by command)

- **"17 tests in 14 modules" (beadafd0's message) should read 12 modules.** The count was taken with `awk` over the maker's §2 table (rows whose act is DELETE, module = the text before `::`, then `sort | uniq -c`): `DELETE rows: 17  distinct modules: 12`. The modules are `test_adapter_sources`, `test_console_posture`, `test_criteria_declared`, `test_criteria_dedupe`, `test_criteria_expand`, `test_criteria_seal` (2), `test_freeze`, `test_graph_release`, `test_notify_compose` (4), `test_proof_chain`, `test_q34_q35` and `test_tranche_stop_law` (2). All 29 removals span 15 modules.
- **After this cure** (the same `awk` without rows 11 and 13, then rows 20, 21, 23 and 24):
  - `DELETE rows kept deleted: 15 modules: 11`
  - `FOLD rows kept folded: 8` (rows 18, 19, 22, 25, 26, 27, 28, 29)
  - 15 + 8 = **23 removed, in 14 modules** (by the AST count above).
  - `test_console_posture` loses nothing now.
  - My commit message carries these figures.
- **The maker's §4.8 "6 of the 13" lists seven.**
  - The σ ids under "pre-existing" are `042 198 279 278 177 007 008` (`grep -oE` over lines 186–189 of its report; `wc -l` gives 7).
  - The "moved assertion" list is `206 166 280 200 188 S51` (6), and σ 188 is row 1's, a DELETE row.
  - The maker's §6.3 FOLD list numbers **12** fold-σ runs (`G2a-042 G2b-198 G2b-206 G2b-278 G2b-279 G2b-280 G2b-200 G2b-166 G2b-177 G6a-S51 G5-007 G5-008`, counted with `grep -c`).
  - So the correct sentence is: **in 7 of the 12 fold-σ runs** E went red at a pre-existing assertion; in the other 5 it went red at the moved assertion. σ 188 is a DELETE row's σ and belongs to neither.
- **Rows 11–13 cite G3a:379/374/365. The right lines are 380/372/364.** I read these in the maker's cited source, the scratchpad copy `…/546409d0-…/scratchpad/investigations/dispositions-G3a-INV-4517.md`, with `sed -n`:
  - 380 = `…test_a_campus_that_never_threw_its_switch_is_OPEN` (row 11)
  - 372 = `…test_an_ON_CONFLICT_DO_NOTHING_records_NOTHING` (row 12)
  - 364 = `…test_the_trigger_says_WHY_in_the_catalog` (row 13)
  - The wrong citations are 379 = `display_AGREES`, 374 = `three_tenant_acts` and 365 = `AN_UNCHANGED_EPOCH_PROCEEDS`.
  - **A second offset to know:** the landed copy `exchange/investigations/dispositions-G3a-INV-4517.md` (landed by `d107ad49`) has two header lines prepended, so in the repository the same rows are at **382 / 374 / 366**.

## 7. The walls, and the landing checker

**archmap.** `python3 …/batch-engine-4574/tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (`archmap rc=0`).

**Landing checker, each run by its own exit status and never through a pipe:**
- `--base e04556f53c33540b384a729d2c4e7f25e55865e0 --head HEAD` (the current origin/main, as the brief says) exited **1**: `check_landing: ✗ REFUSED — git did not confirm base e04556f53c33 as an ancestor of head HEAD. Both shas are in this checkout, so this is the range as given.`
  - My branch is cut from beadafd0, which sits on 96a6c051, so current main is not its ancestor. This is the same refusal door 4569 recorded (its §7).
- `--base 96a6c05129f70a03cc4f224ec58ea096cd113305 --head HEAD` exited **0**. `git merge-base HEAD e04556f5` prints `96a6c051…`, so this is the branch's merge-base with current main. The output:
  - `check_landing: base 96a6c05129f7  head HEAD  2 commit(s)  18 path(s)`
  - `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
  - `• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer`
  - `• trailers: ✓ 2 commit(s), parsed by \`git interpret-trailers --parse\``
  - `• digests: ✓ 0 claim(s) added, 0 checkable against the tree`
  - `• person-data: ✓ clean over 124 added line(s) in 9 file(s) …`
  - `check_landing: ✓ all five checks clean`
- **The push.** It was gated on that 96a6c051 run: `python3 …/check_landing.py --base 96a6c051… --head HEAD > check_landing_prepush.log 2>&1 && git -C <worktree> push -u origin claude/batch-engine-4574 > push.log 2>&1`. The chain printed `push-chain rc=0`, and the log's last line was `check_landing: ✓ all five checks clean`. Push result: `* [new branch]        claude/batch-engine-4574 -> claude/batch-engine-4574`.

**Main's move.** `git diff --name-only 96a6c051 origin/main` touches none of my five files (`grep -c` gives 0). The landing must still be re-cut on current main (the landing-branch rule, and door 4569's A8).

**Walls kept:**
- **Never-open paths.** I opened nothing under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env` or the vault. My one repository-wide `git grep` carried every exclusion.
- **Sealed and product files.** No sealed path and no product file is in the commit. The σ touched `criteria/people.py`, `db/migrations/0106…sql` and `console/posture.py`, each only uncommitted, and each was restored and hash-checked (`RESTORED-OK` ×5).
- **Commands.** No `cd` in any command, and no `&` chain.
- **Data.** Fictional only: the restored bytes are main's own fixtures.

## 8. Files changed (commit 2e411352 over beadafd0)

The +/− figures come from `git diff --numstat beadafd0 HEAD`. Line counts are from `wc -l`. The sha256/16 is of `git show HEAD:<file>`.

| file | +/− | lines now | sha256 (16) |
|---|---|---:|---|
| `packages/spine/tests/test_console_holds.py` | +2 / −0 | 1208 | `bf61f727c4aba60b` |
| `packages/spine/tests/test_console_posture.py` | +8 / −2 | 422 | `d7e9ddde203493ac` (= its bytes at 96a6c051) |
| `packages/spine/tests/test_criteria_dedupe.py` | +75 / −0 | 243 | `fd4b00341733a522` |
| `packages/spine/tests/test_full_loop_rehearsal.py` | +10 / −2 | 1126 | `c1913014298adfd2` |
| `packages/spine/tests/test_notify_compose.py` | +15 / −0 | 985 | `7c5f961c092db07d` |

**5 files, +110 / −4.** The branch as a whole over 96a6c051 is `18 files changed, 124 insertions(+), 610 deletions(-)`. It was 19 files before; posture is now unchanged from main.

## 9. What the brief asked that I did not do, and why

1. **"Use the current origin/main sha" as the checker's base.** I ran it, and it refused on ancestry (§7), as the brief's own premise predicts for a non-ancestor base. I gated the push on the run against the branch's merge-base with current main (96a6c051), which is what door 4569 did. **If the hand wanted the push only after a pass against e04556f5, that pass needs a re-cut on current main,** which is the landing's job, not this unit's.
2. **The ponytail line versus the comment block.** I kept the fold's comment block byte-identical, as the brief says, and corrected only its `ponytail:` line. The block's list still names the four restored tests among "FOLDED". Their assertions do live in FL; the tests now also live. I did not reword the list, because the brief says to keep it. **If the hand wants the list itself to mark the four as "carried here AND kept", that edit needs its own brief.**
3. **Rows 11 and 13 had no fold comment to correct.** They were DELETE rows, so there was nothing in an E\* test. The posture pointer comment went with the file's return to base bytes. The compose file had no pointer for row 13.
4. **Not re-measured by me:** that no E\* catches the five σ at this tip. That is door 4569's measurement, and nothing I changed touches an E\* assertion. **The four-way merged FL** (4554/4555/4556/4557) was still not run by me; it was outside this brief.
5. **pyflakes** is not installed (`No module named pyflakes`), so I have no lint line. The one-process run imports and runs every touched module green.
6. **`test_capability_ledger`** was not run: it is outside the brief's module list. None of the six names appears in `exchange/CAPABILITY_LEDGER.md` (the `git grep` of the six names at the tip matched only the G3a investigation, posture and FL).

## 10. Cost

- **Tokens:** about 152,000. This is from this session's context counter (14,957,859 at the brief's read, about 14,806,000 at this writing). It is not a billing figure.
- **Tool uses:** about 45, counted by hand, so an estimate.
- **Wall time:** 21:09:17Z (first fetch) to 21:22:29Z, about 13 minutes, from `date -u`.
- **Machine time** (serial, worker 4574):
  - σ runs: 5 σ, 12 test runs, about 1.5 min.
  - One-process suite of 21 modules: 21:14:34Z → 21:21:11Z, 6 min 37 s.
- **Agents spawned:** none. **Deliberately not delegated:** everything; the brief forbids it.

Report path: /private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/batch-engine-cure-MAKER-4574.md

## Second commit after door 4582 (b7bc2e7f712cbf570b057e6a29ceea8caca9a788)

*Appended 2026-09-25 22:37:58Z (2026-09-26 04:07 IST), from `date -u` and `TZ=Asia/Kolkata date`. This was ordered by the coordinator's message after door 4582 (`…/546409d0-…/scratchpad/doors/batch-engine-recheck-DOOR-4582.md`, SAFE; its A1 and A2 were acted on). I spawned no agents. Scripts and outputs are in `4574/`: `restore2.py`, `reword.py`, `astproof2.py` and `.out`, `sigrun2.py` and `.out`, `logs2/`, `suite_tip2.log`, `removed2.out`, `check_landing2_prepush.log`, `push2.log`.*

### The tip and the commit

- **Built on `2e411352`.** At 22:29:30Z, `git rev-parse HEAD origin/claude/batch-engine-4574` printed `2e41135207607c9c8f78b5f4e931990b832d2fa3` on both lines, and porcelain was 0. Main was `3978695a7583fc5cf4118c0bad045e05fc4ea26a`; `git merge-base HEAD origin/main` → `96a6c051…`.
- **One new commit, pushed:** `b7bc2e7f712cbf570b057e6a29ceea8caca9a788`, `tests: the engine share keeps row 25 as well, and the full-loop fold's comment stops calling five kept tests folded (door 4582 A1, A2)`. No amend and no force: push.log shows `2e411352..b7bc2e7f  claude/batch-engine-4574 -> claude/batch-engine-4574`.
- **After the push:** following `git fetch`, `git rev-parse HEAD origin/claude/batch-engine-4574` printed `b7bc2e7f…` on both lines, and porcelain was 0.
- **Trailers:** the same three as the first commit (Landing-Basis, `Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>`, and `Claude-Session` of this session).
- **Revert:** `git revert b7bc2e7f712cbf570b057e6a29ceea8caca9a788`. That returns the branch to `2e411352`.

### A1: row 25 restored, byte-equal to main

- **How.** `restore2.py` inserts `test_ONE_PERSON_REACHED_TWICE_IS_ONE_RECIPIENT` and its trailing blank line at the head of `class Dedupe`, taken by ast span from `git show 96a6c051:…`. The diff is `+13/−0`.
- **Base → HEAD for `test_criteria_dedupe.py` is now `−30` only.** Those are the two methods that stay deleted: `DEDUPE_PUTS…` (row 22) and `A_LATER_REASON…` (row 2).
- **No helper or import** was needed: it uses `_r` and `dedupe_recipients`, both present.
- **The proof.** `astproof2.py` compares both `ast.get_source_segment` and the full lines (indent included) from `96a6c051` against the bytes. I ran it on the working bytes (`astproof2.out`) and again after the commit (`astproof2_committed.out`, rc 0, `ALL EQUAL`). Verbatim:

```
row 25 test_criteria_dedupe::Dedupe.test_ONE_PERSON_REACHED_TWICE_IS_ONE_RECIPIENT base=46-57 work=46-57 sha16(full lines)=08967ffea170bdfc equal=True
row 24 test_criteria_dedupe::Dedupe.test_HIGH_NEED_SURVIVES_ANY_ORDINARY_MEMBERSHIP base=78-88 work=78-88 sha16(full lines)=d26222b2e466b846 equal=True
row 13 test_notify_compose::TheSignedContent.test_the_trigger_says_WHY_in_the_catalog base=1056-1069 work=968-981 sha16(full lines)=18aebd1e4e1cad53 equal=True
row 20 test_criteria_dedupe::Dedupe.test_A_PERSON_IS_ONE_PERSON_ACROSS_ENTITIES_NOT_PER_ENTITY base=142-148 work=128-134 sha16(full lines)=e689dcdb2b1dae65 equal=True
row 21 test_criteria_dedupe::Dedupe.test_DEDUPE_PRESERVES_EVERY_FIELD_IT_DOES_NOT_OWN base=202-236 work=172-206 sha16(full lines)=d6555a206ef92b8f equal=True
row 23 test_criteria_dedupe::Dedupe.test_EVERY_REASON_SURVIVES_THE_MERGE_NOT_THE_FIRST_ONE_FOUND base=59-76 work=59-76 sha16(full lines)=143029b0cbb89b5e equal=True
row 11 test_console_posture::SendPostureTest.test_a_campus_that_never_threw_its_switch_is_OPEN base=165-172 work=165-172 sha16(full lines)=974dc389f794022a equal=True
ALL EQUAL
```

- **Agreement with door 4582.** The six full-lines sha16s for rows 24, 13, 20, 21, 23 and 11 equal door 4582's `byteeq.out` values. Those are the same extraction, so this closes the difference door 4582 noted in its §2.

### A1: red first, then green (pasted, `sigrun2.out`, rc 0)

The runner is the first commit's `sigrun.py`, restricted to one σ and the one test. It expects porcelain to be the two files of this commit, and it ran on those bytes before the commit.

```
== D4569-M1 target=packages/spine/criteria/people.py porcelain-as-expected=True
  apply rc=0  sha16 2e243784c103a2cf -> 395e1da2731ca351
  [D4569-M1-red-test_ONE_PERSON_REACHED_TWICE_IS_ONE_REC] rc=1 Ran 1 test in 0.001s / FAILED (failures=1)
      FAIL: test_ONE_PERSON_REACHED_TWICE_IS_ONE_RECIPIENT (packages.spine.tests.test_criteria_dedupe.Dedupe.test_ONE_PERSON_REACHED_TWICE_IS_ONE_RECIPIENT)
      File "~/Work/.libration-platform-worktrees/batch-engine-4574/packages/spine/tests/test_criteria_dedupe.py", line 55, in test_ONE_PERSON_REACHED_TWICE_IS_ONE_RECIPIENT
      AssertionError: Lists differ: ['member-1', 'member-1', 'member-2'] != ['member-1', 'member-2']
  restored sha16=2e243784c103a2cf RESTORED-OK
  [D4569-M1-green-test_ONE_PERSON_REACHED_TWICE_IS_ONE_REC] rc=0 Ran 1 test in 0.000s / OK
  porcelain-after-as-expected=True
container removed rc=0
ALL RED-THEN-GREEN
```

- **Consistency with door 4582.** The failing line `:55` and the message equal door 4582's base run. Row 25 sits at the same place in the class as at base, since nothing above it was removed.
- **Not re-run by me:** that all 26 E\* modules stay green under M1. That is door 4582's measurement (its §1 and A1), and this commit changes no E\* assertion; FL's change is comment lines only.

### A2: the full-loop comment block reworded

In `test_full_loop_rehearsal.py` the change is `+13/−13` and all of it is comment lines. The block's four header lines ("THE AUDIENCE AS SEALED — FOLDED 2026-09-25 … residents this walk seals):") are unchanged.
- **The FOLDED list** now holds only the four names that stay folded. Their lines are byte-identical and in their order: rows 22, 19, 26 and 27.
- **The five kept tests** (rows 25, 20, 23, 24 and 21) move under a new heading:
  ```
        # One shape carried here; the test itself kept (doors 4569 and 4582:
        # a σ reddens each and leaves this walk green — D4569-M1 the first
        # three, D4569-N1 HIGH_NEED…, D4569-B2 DEDUPE_PRESERVES…):
  ```
  Each name keeps its original line, in its original relative order, and the last carries the full stop.
- **The `ponytail:` line** now names all five as the carriers of the shapes FL does not walk:
  - several entities (ONE_PERSON…, A_PERSON…, EVERY_REASON…);
  - the high-need reason in either order (HIGH_NEED…);
  - every field dedupe does not own, at a non-default value (DEDUPE_PRESERVES…).
- **Where the σ attributions come from.** Each is measured: M1 on rows 25, 20 and 23, N1 on row 24 and B2 on row 21, by door 4569, door 4582 and my own runs. FL stays green under each, by doors 4569 and 4582. The FOLDED sentence is left as it is for the four names that stay. Door 4582 ran rows 22, 19, 26 and 27 under N1, B2 and M1, and all stayed green (its §3), so nothing I know refutes it for them.

### The modules in one process (`suite_tip2.log`, 22:30:48Z → 22:37:30Z)

The same `suite.py` as before (maker 4557's 19 modules in shard order, plus `test_tenancy_guard` and `test_suite_integrity`, all in ONE process), with `SPINE_TEST_WORKER=4574`.
- Header: `tip2-4574 modules 129 | shards [22, 22, 22, 21, 21, 21] | check_complete [] | sha16 c1efd675d8ad4feb`.
- End: `tip2-4574 TOTAL-BAD 0` · `suite exit 0` · `container removed rc 0` · `wrapper rc=0`.
- Every module printed `OK`.
- **Only one figure moved against the first commit's run:** `test_criteria_dedupe` went from `Ran 13` to `Ran 14 tests in 0.001s`.
- The other 20 figures are unchanged: adapter_sources 16, campus_window 6, criteria_expand 27, graph_release 22, route 29, criteria_people 23, notify_compose 21, proof_merkle 1, criteria_seal 34, console_holds 27, console_posture 11, freeze 13, criteria_declared 24, full_loop_rehearsal 1, third_party_verifier 21, proof_chain 1, q34_q35 2, tranche_stop_law 40, tenancy_guard 11 and suite_integrity 6.
- **Sums** (`awk` over the first 19 `Ran` lines): **333**, against maker 4557's 326 (+7) and my first commit's 332 (+1).

### archmap and the landing checker (never through a pipe)

- `python3 …/tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, **rc 0**.
- **The checker, as ordered, against the merge-base 96a6c051:**
  - Command: `python3 …/evals/check_landing.py --base 96a6c05129f70a03cc4f224ec58ea096cd113305 --head HEAD > check_landing2_prepush.log 2>&1 && git -C <worktree> push origin claude/batch-engine-4574 > push2.log 2>&1`.
  - The chain printed **`push-chain rc=0`**.
  - The log:
    - `check_landing: base 96a6c05129f7  head HEAD  3 commit(s)  18 path(s)`
    - `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
    - `• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared …`
    - `• trailers: ✓ 3 commit(s), parsed by \`git interpret-trailers --parse\``
    - `• digests: ✓ 0 claim(s) added, 0 checkable against the tree`
    - `• person-data: ✓ clean over 124 added line(s) in 9 file(s) …`
    - `check_landing: ✓ all five checks clean`
- **Main's move.**
  - `git diff --name-only 96a6c051 origin/main` touches neither file of this commit (count 0).
  - `git merge-tree --write-tree origin/main HEAD` → rc 0: no conflict against `3978695a`.
  - The batch still has to be cut from current main (door 4582's A3).
- **End state:** porcelain 0, and `docker ps -a --format '{{.Names}}' | grep -c 4574` printed `0`.

### Files changed by this commit (`git diff --numstat 2e411352 HEAD`; sha256/16 of `git show HEAD:<file>`)

| file | +/− | lines now | sha256 (16) |
|---|---|---:|---|
| `packages/spine/tests/test_criteria_dedupe.py` | +13 / −0 | 256 | `f10e44851d82835a` |
| `packages/spine/tests/test_full_loop_rehearsal.py` | +13 / −13 | 1126 | `65340663e0f33743` |

- **The other three files keep the sha256s in §8:** test_console_holds, test_console_posture and test_notify_compose.
- **The branch over 96a6c051:** `18 files changed, 124 insertions(+), 597 deletions(-)`.

### The corrected counts (verified; the coordinator's split corrected)

- **The coordinator's message** said the branch "would then remove 22 tests in 14 modules: 14 deleted, 8 folded".
- **The total holds: 22 tests in 14 modules.** `removed.py` (an AST count of `test*` methods, base / maker-tip / work): `total base 355 maker-tip 326 work 333 | removed at work 22 in 14 modules | restored 7`. `test_criteria_dedupe` now reads `base 16 maker-tip 9 work 14 removed 2 restored 5`.
- **The split is wrong: it is 15 deleted and 7 folded.** Row 25 is a **FOLD** row in maker 4557's §2 table (`| 25 | \`test_criteria_dedupe::Dedupe.test_ONE_PERSON_REACHED_TWICE_IS_ONE_RECIPIENT\` | FOLD | FL | G2b:206, G2b:344 |`, by `grep`), not a DELETE row. By `awk` over that table:
  - `DELETE rows kept deleted: 15 modules: 11` (rows 1–10, 12 and 14–17)
  - `FOLD rows kept folded: 7` (rows 18, 19, 22, 26, 27, 28 and 29)
  - 15 + 7 = 22, the same as the AST count.
- **What the 7 folds carry now:**
  - FL ③: rows 19, 22, 26 and 27 (exactly the FOLDED list's four names);
  - FL ⓪: row 28;
  - `test_console_holds`: row 18;
  - `test_third_party_verifier`: row 29.
- **Restored in all: 7 tests.** Rows 11, 13, 20, 21, 23, 24 and 25: two DELETE rows and five FOLD rows.

### What the order asked that I did not do, and why

- **"14 deleted, 8 folded".** I did not state that split, because the bytes and the table give 15 deleted and 7 folded (above). The total of 22 in 14 modules is verified.
- **E\* under M1 at this tip.** Not re-run by me (door 4582's measurement). Nothing I changed touches an E\* assertion.
- **Not run by anyone I can see:** the four-way merged FL (door 4569 A8, door 4582 A3).
- **Door 4582's A4** (records for the landing: the G3a disposition reversal for rows 11 and 13, and the σ path) is a records act for the landing, not code. It was not in my order, so it is not done here.

### Cost of this round

- **Tokens:** about 50,000. This is from this session's context counter (about 14,807,000 at the coordinator's message, about 14,757,000 at this writing). It is not a billing figure.
- **Tool uses:** about 15, counted by hand.
- **Wall time:** 22:29:30Z → 22:37:58Z, about 8.5 minutes.
- **Machine time:** 1 σ run (under 1 s) and the one-process suite (6 min 42 s).
- **Agents spawned:** none.

Report path: /private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/batch-engine-cure-MAKER-4574.md
