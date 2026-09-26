*Landed copy: 1 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER REPORT — the front share's second cure: four tests restored after door 4586's B1 · maker 4615

*Maker 4615 (Claude Opus 5.5). Brief: `scratchpad/briefs/batch-front-cure2-MAKER-4615.md` (session `546409d0…`). I spawned no agents and delegated nothing. I opened no walled path: not `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`, and not the vault. I touched no sealed path, never touched main, did not amend and did not force-push. No line I touched carries ⌁ or ⚑ (`git diff | grep -c '⌁\|⚑'` → 0).*

*No product byte is in my commit. `git diff --name-only 96a6c051 HEAD -- . ':!packages/spine/tests'` → 0 lines. Every σ was applied only for a run, with HEAD, the product file's sha256, `git status --porcelain` and `git diff --stat` asserted before and after (§4).*

*Container `spine-intake-test-pg-4615` (`SPINE_TEST_WORKER=4615`): the driver removed it before and after every run. At the end, `docker ps -a --format '{{.Names}}' | grep -c spine-intake-test-pg-4615` → `0`.*

*Scratch: `/private/tmp/claude-501/-Users-<user>/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4615/`. It is a copy of maker 4591's scratch. 4591's `runs/` and `rec/` were renamed `runs-4591-copy/` and `rec-4591-copy/`, so `runs/` holds only my logs. Door 4586's three σ diffs were copied to `d4586/`, and I applied them only from those copies. `fnsha.py`, `restore.py` and `runmods.py` were re-pointed to the 4615 worktree, worker and container. `fnsha.py` gained one optional argument, a list file. `redfirst4615.py` is new. The originals in `…/4591/` and `…/4586/` are untouched.*

## 0. The tip and the commit
- **Built on:** `claude/batch-front-4591` = `353394b006d355a9f777d8439cdb0a570e742ec7`, as the brief pins it.
  - Command: `git worktree add -b claude/batch-front-4615 ~/Work/.libration-platform-worktrees/batch-front-4615 353394b0…` → `HEAD is now at 353394b0 …`, rc 0.
  - Before that, `ls-remote` showed no `claude/batch-front-4615` on origin and the path did not exist.
- **Ancestry:** `merge-base --is-ancestor 96a6c051 HEAD` → rc 0. `… e11a0f5a HEAD` → rc 1. origin/main was `e11a0f5af1a0b2c3e95654ddf8cca9ba73a1815f` at my last fetch (2026-09-26T04:03:03Z). The branch was not re-cut onto it, and the brief did not ask for that.
- **The commit:** `d24cbdb7b01924752024d51c3c490d01311e6d74`. Subject: `tests: the front share restores four more tests - the return-value witnesses door 4586 found (B1; the share now removes 7)`.
- `git log --oneline -5`:
  ```
  d24cbdb7 tests: the front share restores four more tests - the return-value witnesses door 4586 found (B1; the share now removes 7)
  353394b0 tests: the front share restores 12 more tests - the last 13 rows probed on E*, none named E* red (the share now removes 11)
  199c7e03 tests: the front share restores the tests that carried signal (door 4566 B1, B2, A2; 10 of the 23 probed)
  2b96f669 tests: the deletion batch, front share (G1) — 38 tests out, 6 folded into the full loop
  96a6c051 evidence: journey 2's door (4552), the maker's report, the J-2 ledger rows, the log line
  ```
- **Trailers**, read by `git interpret-trailers --parse` from the commit (contiguous, last paragraph):
  ```
  Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a6c051
  Co-Authored-By: Claude Opus 5.5 (1M context) <[an address-shaped token the person-data guard refuses, redacted]>
  Claude-Session: https://claude.ai/code/session_01PuS3uYbJxNCrCLeJoAQQBE
  ```
- **Pushed:** `claude/batch-front-4615` = `d24cbdb7b01924752024d51c3c490d01311e6d74`. `git ls-remote origin refs/heads/claude/batch-front-4615` printed the same sha. `git status --porcelain | wc -l` → `0`.
- **Revert:** `git revert d24cbdb7b01924752024d51c3c490d01311e6d74` returns the branch to `353394b0`'s bytes.

### Files changed by `d24cbdb7`
Numstat is `git diff --numstat 353394b0 HEAD`; lines are `wc -l` at HEAD; sha256 is the first 16 hex.

| file | +/− | lines | sha256 |
|---|---|---:|---|
| packages/spine/tests/test_full_loop_rehearsal.py | +13 −0 | 1122 | a2c7aa1c50cb901e |
| packages/spine/tests/test_pipeline.py | +66 −0 | 3067 | 0d84ab94ed6c4ac4 |
| packages/spine/tests/test_walk_front.py | +38 −0 | 262 | d3464005067b64b5 |

All three changes are pure additions, +117 −0. What each file gained:
- **`test_pipeline.py` (+66):** the three test functions, restored by `restore.py`, each with the blank line after it.
- **`test_walk_front.py` (+38):**
  - CONFIDENT, with its `# ── the seam: a confident report card, understood and routed ──` header comment and trailing blank (30 + 1 + 1 lines);
  - `from packages.spine.route.resolve import Assignment  # noqa: E402`, back at its base position. The share removed it with CONFIDENT, its only user (door 4586 §2);
  - 4 docstring lines, the marking (§1).
- **`test_full_loop_rehearsal.py` (+13):** comments only, the marking and A5 (§1).

`git diff 96a6c051 -- packages/spine/tests` now shows `-    def test_` **7** times and `+    def test_` **0** times. The 7:
- `test_under_the_limit_admits_straight_through` (S03);
- `test_volume_never_raises_and_never_refuses` (S04);
- `test_poison_in_the_queue_never_fails_a_members_report` (S08);
- `test_fold_seals_the_chain`;
- `test_unverified_report_still_enters` (S02);
- `test_a_CLEAN_run_does_not_land_the_card_in_triage`;
- `test_the_ROUTING_SEAL_names_the_REAL_AI_RUN_that_chose_the_LEAF`.

`test_pipeline.py`'s only remaining difference from `96a6c051` is the deletion of `test_a_CLEAN_run…`. In `test_walk_front.py` the remaining differences are the deletion of `…ROUTING_SEAL…` and the module-docstring note (the share's 2026-09-25 lines plus my dated line).

## 1. The four restorations

| test | file | lines at `96a6c051` (def..end) | lines at `d24cbdb7` | sha256-16 (both) |
|---|---|---|---|---|
| `PipelineTest.test_all_eight_steps_run_and_are_sealed` | test_pipeline.py | 606-616 | 606-616 | dfb5787c69a7ab21 |
| `PipelineTest.test_a_NON_STREAMING_client_that_answers_in_time_is_HONOURED` | test_pipeline.py | 1134-1145 | 1134-1145 | c377bbd8908810d2 |
| `DegradedLandingTest.test_a_CLEANLY_understood_card_reads_UNDERSTOOD_end_to_end` | test_pipeline.py | 2179-2218 | 2179-2218 | 005ee69e42030342 |
| `FrontSeam.test_a_CONFIDENT_report_card_walks_UNDERSTAND_to_ROUTED` | test_walk_front.py | 141-171 | 150-180 | 9f95dd9234512fda |

CONFIDENT sits 9 lines lower than at base: the share's 5-line docstring note plus my 4-line dated line (the import is back where it was, net 0).

**The marking, in maker 4575's `RESTORED (door … )` form.** 4575 marked door 4566's B1 pair beside their folds in `test_full_loop_rehearsal`, and I did the same:
- **Fold-block header, after 4575's dated line** (3 lines): `(2026-09-26, door 4586 B1: three more carried a returned value no line here reads, and are RESTORED beside their fold the same way; the routing-seal witness is the one of the six still deleted.)`
- **Beside the `all_eight` / `NON_STREAMING` fold comment:** `RESTORED (door 4586 B1): both tests also pin the RETURNED claims count (8), which no line here reads; they stay its witness.`
- **Beside the `CLEANLY` fold comment:** `RESTORED (door 4586 B1): the test also pins that a clean pass RETURNS no degraded step, which this queue read does not; it stays the witness of that.`
- **In `test_walk_front`'s module docstring.** CONFIDENT was E-named, not folded, so there is no fold comment for it. The share's 2026-09-25 note says "the confident walk and the routing-seal witness left this module", which is now false for the confident walk. I left that line byte-identical and added a dated line after it: `(2026-09-26, door 4586 B1: the confident walk is RESTORED — no end-to-end test asserts the walk's returned `issue_class`, so it stays the witness of that. The routing-seal witness stays folded.)`

**Door 4586's A5: made.** After the fold comment that ties `test_a_NON_STREAMING…` to the `ai_runs` count of 8, I added four comment lines: `NON_STREAMING's law (a completed call inside the budget IS progress) is also carried by step ②'s route line above, `walked["route"] == "continue"`, which reds first under it (door 4586 A5).`
- I named the route line by its content, not as `:600`. A line number in a code comment goes stale on the next edit above it. Today the line is `test_full_loop_rehearsal.py:600` at both `353394b0` and `d24cbdb7`, because all my insertions sit below it.

**The folds are unchanged.** Every assertion and SQL line in `test_full_loop_rehearsal` is byte-identical to `353394b0`; the +13 are all `#` lines. Measured after the push, on the diff saved to `fullloop_diff.txt`: added lines that are not `#` comments → `0`, added comment lines → `13`, `^-` lines → `1` (the `--- a/` header only).

## 2. The ast proof (maker 4591's `fnsha.py`, my copy, over the four)
At the tip it can fail. `fnsha.py 353394b0` → exit 1:
```
test_pipeline.py::PipelineTest.test_all_eight_steps_run_and_are_sealed  96a6c051 L606-616 dfb5787c69a7ab21  353394b0 LNone-None None  equal=False
test_pipeline.py::PipelineTest.test_a_NON_STREAMING_client_that_answers_in_time_is_HONOURED  96a6c051 L1134-1145 c377bbd8908810d2  353394b0 LNone-None None  equal=False
test_pipeline.py::DegradedLandingTest.test_a_CLEANLY_understood_card_reads_UNDERSTOOD_end_to_end  96a6c051 L2179-2218 005ee69e42030342  353394b0 LNone-None None  equal=False
test_walk_front.py::FrontSeam.test_a_CONFIDENT_report_card_walks_UNDERSTAND_to_ROUTED  96a6c051 L141-171 9f95dd9234512fda  353394b0 LNone-None None  equal=False
MISMATCH 4
```
On the commit, `fnsha.py d24cbdb7` → exit 0 (`fnsha_d24c.out`):
```
test_pipeline.py::PipelineTest.test_all_eight_steps_run_and_are_sealed  96a6c051 L606-616 dfb5787c69a7ab21  d24cbdb7 L606-616 dfb5787c69a7ab21  equal=True
test_pipeline.py::PipelineTest.test_a_NON_STREAMING_client_that_answers_in_time_is_HONOURED  96a6c051 L1134-1145 c377bbd8908810d2  d24cbdb7 L1134-1145 c377bbd8908810d2  equal=True
test_pipeline.py::DegradedLandingTest.test_a_CLEANLY_understood_card_reads_UNDERSTOOD_end_to_end  96a6c051 L2179-2218 005ee69e42030342  d24cbdb7 L2179-2218 005ee69e42030342  equal=True
test_walk_front.py::FrontSeam.test_a_CONFIDENT_report_card_walks_UNDERSTAND_to_ROUTED  96a6c051 L141-171 9f95dd9234512fda  d24cbdb7 L150-180 9f95dd9234512fda  equal=True
ALL EQUAL 4
```
- The same result on the working tree before the commit: `fnsha.py WT` → exit 0, `ALL EQUAL 4`.
- An extra check the brief did not ask for: over the 27 restored earlier plus these 4, `fnsha.py WT restored31.json` → exit 0, `ALL EQUAL 31`, with 31 `equal=True` lines. No earlier restore was disturbed.
- `restore.py` printed, rc 0 each:
  - `packages/spine/tests/test_pipeline.py restored ['test_a_CLEANLY_understood_card_reads_UNDERSTOOD_end_to_end', 'test_a_NON_STREAMING_client_that_answers_in_time_is_HONOURED', 'test_all_eight_steps_run_and_are_sealed']`
  - `packages/spine/tests/test_walk_front.py restored ['test_a_CONFIDENT_report_card_walks_UNDERSTAND_to_ROUTED']`

## 3. Red first, then green — each restored test alone, under door 4586's σ, on `d24cbdb7`
**How it was run.** `redfirst4615.py` ran on the committed tree. For each row it:
1. asserted HEAD = `d24cbdb7`, `git status --porcelain` empty and `git diff --stat` empty;
2. ran `git apply --check` and then `git apply` from my copy of the door's diff;
3. ran the one test alone (`runmods.run`, container removed before and after) — red;
4. ran `git apply -R`;
5. asserted porcelain and `diff --stat` empty, HEAD unchanged, and the product file's sha256 back to its value before the σ;
6. ran the one test alone again — green.

The driver exits 1 unless every row is red and then green. Output, verbatim (`redfirst4615.out`, exit 0), 2026-09-26T03:57:39Z → 03:59:49Z:
```
D4586-CLAIMS diff b7e6d9b3e686c581 on packages/spine/understand/pipeline.py | test_pipeline.PipelineTest.test_all_eight_steps_run_and_are_sealed
  red  : ['Ran 1 test in 15.524s'] ['FAILED (failures=1)'] rc=1 | test_pipeline.py:611 in test_all_eight_steps_run_and_are_sealed: self.assertEqual(len(out["claims"]), 8) | AssertionError: 7 != 8
  sigma: file sha cd2045df7ef0b831 -> eecf8e0ce46210a1 -> cd2045df7ef0b831; restored=True; porcelain+diff --stat empty=True; HEAD unchanged=True
  green: ['Ran 1 test in 15.730s'] ['OK'] rc=0
D4586-CLAIMS diff b7e6d9b3e686c581 on packages/spine/understand/pipeline.py | test_pipeline.PipelineTest.test_a_NON_STREAMING_client_that_answers_in_time_is_HONOURED
  red  : ['Ran 1 test in 15.647s'] ['FAILED (failures=1)'] rc=1 | test_pipeline.py:1143 in test_a_NON_STREAMING_client_that_answers_in_time_is_HONOURED: self.assertEqual(len(out["claims"]), 8) | AssertionError: 7 != 8
  sigma: file sha cd2045df7ef0b831 -> eecf8e0ce46210a1 -> cd2045df7ef0b831; restored=True; porcelain+diff --stat empty=True; HEAD unchanged=True
  green: ['Ran 1 test in 15.425s'] ['OK'] rc=0
D4586-DEG diff 3629779b06a959cc on packages/spine/understand/pipeline.py | test_pipeline.DegradedLandingTest.test_a_CLEANLY_understood_card_reads_UNDERSTOOD_end_to_end
  red  : ['Ran 1 test in 15.774s'] ['FAILED (failures=1)'] rc=1 | test_pipeline.py:2204 in test_a_CLEANLY_understood_card_reads_UNDERSTOOD_end_to_end: self.assertFalse(out["degraded"]) | AssertionError: ['u5'] is not false
  sigma: file sha cd2045df7ef0b831 -> ffab69c989e83d86 -> cd2045df7ef0b831; restored=True; porcelain+diff --stat empty=True; HEAD unchanged=True
  green: ['Ran 1 test in 15.751s'] ['OK'] rc=0
D4586-RET diff fd101a272a3d9a8d on packages/spine/walk.py | test_walk_front.FrontSeam.test_a_CONFIDENT_report_card_walks_UNDERSTAND_to_ROUTED
  red  : ['Ran 1 test in 16.116s'] ['FAILED (failures=1)'] rc=1 | test_walk_front.py:161 in test_a_CONFIDENT_report_card_walks_UNDERSTAND_to_ROUTED: self.assertEqual(out["issue_class"], "access.vertical_transport") | AssertionError: None != 'access.vertical_transport'
  sigma: file sha a3a2302da83f292a -> 0436f73246c1635e -> a3a2302da83f292a; restored=True; porcelain+diff --stat empty=True; HEAD unchanged=True
  green: ['Ran 1 test in 16.188s'] ['OK'] rc=0
RED FIRST THEN GREEN: ALL 4
```
**The σ hunks, as the door wrote them** (my copies' sha256-16 equal the door's own diffs: `shasum` of `…/4586/runs/B09/B10/B11…sigma.diff` → `fd101a272a3d9a8d`, `b7e6d9b3e686c581`, `3629779b06a959cc`):
- **D4586-CLAIMS** (`B10-CLAIMS-T.sigma.diff`, `pipeline.py` `@@ -1876,7 +1876,7 @@ def _run_pass`):
  `-    return {"claims": claims, "runs": runs, "route": route,` → `+    return {"claims": {s: c for s, c in claims.items() if s != "u5"}, "runs": runs, "route": route,`
- **D4586-DEG** (`B11-DEG-T.sigma.diff`, `pipeline.py` `@@ -1877,7 +1877,7 @@ def _run_pass`):
  `-            "landed": landed, "degraded": degraded, "causes": causes}` → `+            "landed": landed, "degraded": degraded or ["u5"], "causes": causes}`
- **D4586-RET** (`B09-RET-T.sigma.diff`, `walk.py` `@@ -147,7 +147,7 @@ def understand_and_route`):
  `-            "issue_class": u2.leaf, "entities": entities,` → `+            "issue_class": None, "entities": entities,`

The red lines match the door's B09–B11. CONFIDENT fails at `:161` here and at `:152` at base, the 9-line offset of §1.

Before the commit, the four also ran plain together (`PRECOMMIT_four`): `Ran 4 tests in 47.171s` / `OK`, rc 0.

## 4. The touched modules in one process, before → after
**The command.** `runmods.py <tag>` over `test_pipeline test_walk_front test_full_loop_rehearsal test_tenancy_guard test_suite_integrity`, as `python3 -m unittest -v` with `SPINE_TEST_WORKER=4615`, the container removed before and after.
- `test_full_loop_rehearsal` is in the set because I touched its comments.
- `test_tenancy_guard` and `test_suite_integrity` are in the set under the SQL wall: the restored tests carry SQL statements. §7 has more.

**The runs:**
- **Before** (`353394b0`, clean tree; 03:52:25Z → 03:54:45Z): `Ran 100 tests in 137.719s` / `OK` (rc 0, 0 FAIL/ERROR heads)
- **After** (`d24cbdb7`, clean tree; 03:59:55Z → 04:02:15Z): `Ran 104 tests in 139.232s` / `OK` (rc 0, 0 FAIL/ERROR heads)

**Per module.** Distinct ids were counted from each log's `-v` lines with `grep -oE '^test… \(packages\.spine\.tests\.…\)' | sort -u | sed … | sort | uniq -c`. My first count used a regex that missed tests with docstrings; see §9.

| module | before (353394b0) | after (d24cbdb7) | at 96a6c051 (door 4586's AST) |
|---|---:|---:|---:|
| test_pipeline | 79 | 82 | 83 |
| test_walk_front | 3 | 4 | 5 |
| test_full_loop_rehearsal | 1 | 1 | 1 |
| test_tenancy_guard | 11 | 11 | — |
| test_suite_integrity | 6 | 6 | — |

- The set difference of ids, after minus before (`comm -13`), is exactly the four restored ids. `comm -23` (removed) is empty.
- The before-run figures for pipeline (79) and walk_front (3) equal door 4586's §5 counts at the same tip.

## 5. archmap and check_landing (pasted)
Each ran as its own command: a Python subprocess with `cwd` set to the worktree, whose exit code is the command's exit code. No pipe was involved.

`python3 tools/archmap.py --check` (`archmap4615.out`):
```
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
archmap exit=0
```
`python3 evals/check_landing.py --base 96a6c051 --head HEAD` (`check_landing4615.out`):
```
check_landing: base 96a6c051  head HEAD  4 commit(s)  5 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 4 commit(s), parsed by `git interpret-trailers --parse`
  · d24cbdb declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a
  · 353394b declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a
  · 199c7e0 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a
  · 2b96f66 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 92 added line(s) in 3 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
check_landing exit=0
```
**Then, as a separate command:**
- `git -C …/batch-front-4615 push origin claude/batch-front-4615:refs/heads/claude/batch-front-4615` → `push exit=0` and ` * [new branch]        claude/batch-front-4615 -> claude/batch-front-4615` (`push4615.out`).
- Afterwards, `git status --porcelain | wc -l` → `0`.

## 6. The register entry text (the share's paragraph)
This rewrites maker 4591's §7 for the share after `d24cbdb7`, with door 4586's A1 and A3 applied. The landed shas exist only at the landing, so every `<landed sha …>` stays a placeholder for the hand to fill.

> Deletion batch · front share (G1, investigator 4540) · maker 4555, cured after door 4566 by maker 4575, probed to completion by maker 4591, cured after door 4586 by maker 4615 · branch `claude/batch-front-4615` (`2b96f669` + `199c7e03` + `353394b0` + `d24cbdb7`) · **7 tests removed** (not 38):
> - 2 with E named: `test_fold_seals_the_chain` → the full loop; `test_a_CLEAN_run_does_not_land_the_card_in_triage` → the living loop.
> - 1 folded into `test_full_loop_rehearsal::…ONE_INCIDENT…` step ②: `test_the_ROUTING_SEAL_names_the_REAL_AI_RUN_that_chose_the_LEAF`. The other five folds' assertions stay in step ② too, beside their restored tests (door 4566 B1 ×2, door 4586 B1 ×3).
> - 4 "nothing caught" rows that stay deleted:
>   - 3 because σ reddens a named E\* test (S02–S04);
>   - 1, S08, because no one-hunk σ of its own law reddens it. The admission-path σ S02 and S03 do redden it, and both are refused by named E\*, so it is REDUNDANT with E\*.
>
> **All 23 "nothing caught" rows are probed on both halves:** 10 by maker 4575 (S01–S10, with E\* run on the 9 whose T went red) and 13 by maker 4591 (S11–S23, S19 included).
>
> **E\* at the landing is 200** (doctrine §8.9: the 195 named tests of §8.8 plus the five journey rehearsals).
> - Every E\* run behind this entry was made at `96a6c051`'s product bytes over the 195 named tests.
> - Maker 4591's 13 σ and door 4586's three return-value σ also ran the four journey rehearsals present at `96a6c051` (journeys 1, 2, 3 and 5), green under each.
> - Journey 4 (`test_journey_4_maintainer_recovers`, on main after `96a6c051`) is not measured under any σ. The measured set is therefore 199 of the 200.
>
> **31 restored**, byte-equal to `96a6c051`:
> - door 4566 B1 ×2 and B2 ×6;
> - the U7 over-refusal control (A2; S19, whose E\* run is green);
> - 18 "nothing caught" rows that a one-hunk σ reddened with all 195 named E\* tests green: 6 by maker 4575 (S01, S05, S06, S07, S09, S10) and 12 by maker 4591 (S11–S18, S20–S23);
> - door 4586 B1 ×4, restored by maker 4615: three folds and one with E named, each carrying a return-value assertion that no E\* test makes:
>   - D4586-CLAIMS: `test_all_eight_steps_run_and_are_sealed`, `test_a_NON_STREAMING_client_that_answers_in_time_is_HONOURED`;
>   - D4586-DEG: `test_a_CLEANLY_understood_card_reads_UNDERSTOOD_end_to_end`;
>   - D4586-RET: `test_a_CONFIDENT_report_card_walks_UNDERSTAND_to_ROUTED`.
>
>   Each is red at `96a6c051` under its σ, with E\* plus the four journeys green (door 4586's E08–E10: `Ran 526 tests` / `OK` each).
>
> E\*-red rows: 3 (S02, S03, S04).
>
> Revert: `git revert <landed sha of d24cbdb7> <landed sha of 353394b0> <landed sha of 199c7e03> <landed sha of 2b96f669>` (newest first).

Arithmetic, one line each:
- rows: 23 = 3 E\*-red + 1 (S08) + 1 A2 + 6 + 12;
- restored: 31 = 2 + 6 + 1 + 6 + 12 + 4;
- removed: 7 = 2 E named + 1 fold + 4 "nothing caught";
- total: 38 = 31 + 7.

**Checked against the bytes:**
- the 7 are the 7 `-    def test_` lines of §0;
- the 31 are `ALL EQUAL 31` (§2);
- door 4586's E08/E09/E10 lines were copied from its logs by `grep -E '^Ran |^OK|^FAILED'`: `Ran 526 tests in 599.926s` / `OK`, `Ran 526 tests in 602.219s` / `OK`, `Ran 526 tests in 604.730s` / `OK`, each with 0 FAIL/ERROR heads.

## 7. What the brief asked that I did differently, and what I could not measure
- **Order: the σ were applied after the local commit, not before it.** The brief asks both that "every σ is applied to measure and reverted before anything is committed" and that `git status --porcelain` be empty around each σ. With the restored tests uncommitted, porcelain cannot be empty, so I committed first and then ran the σ on a clean tree. The driver asserted HEAD unchanged and porcelain and `diff --stat` empty around each σ, and I pushed only after all σ were reversed. No σ byte is in any commit: the commit precedes every σ, and `git diff --name-only 96a6c051 HEAD -- . ':!packages/spine/tests'` is empty. Before committing, the four ran green plain (`PRECOMMIT_four`) and the ast proof passed on the working tree. I took this reading on my own, and it is the hand's to accept.
- **Two modules beyond the brief's run list.** I added `test_tenancy_guard` and `test_suite_integrity` to the one-process run (11 + 6 tests, both OK before and after). The wall every brief inherits requires them when a change adds SQL statements, and the restored tests carry SQL. Makers 4575 and 4591 ran the same pair.
- **Additions beyond a byte restore, all in tests and all disclosed in §1:**
  - the 3-line dated header in the full-loop fold block (the announcing sentence, §3.15);
  - the 4-line dated note in `test_walk_front`'s docstring, the only place CONFIDENT's departure was announced;
  - A5, named by content rather than `:600`.
  - I edited no existing line; every change is an added line.
- **Door 4586's A2 (S18's disclosure: `test_living_loop…ASSEMBLED_MIND…` goes red under S18 and is outside the named E\*) is not in the register text.** The brief named only A1 and A3. The hand may add it.
- **Not re-measured by me: E\* under the three σ.** The "E\* green" half rests on door 4586's E08–E10, which I copied from its logs and did not re-run. I re-drove only the red-then-green of each restored test.
- **Journey 4: not measured** under any σ. It is not in `96a6c051`'s tree.
- **Not re-run at main's product bytes.** `git diff --quiet 96a6c051 e11a0f5a -- packages/spine/understand/pipeline.py packages/spine/walk.py` → rc 0, so the three σ targets are byte-identical at origin/main `e11a0f5a`. Whether any act changes at main's other product bytes is **not established**.
- **The re-cut: not examined beyond one file.** `test_walk_front.py` changed on main since `96a6c051`. My three-way `git merge-file` (mine, base `96a6c051`, main `e11a0f5a`) gave 0 conflicts, and the result parses. That is the only file I checked, and the combined cut is the orchestrator's.
- **Not CI.** Every run was local: Python 3.14.3, macOS. CI pins 3.12 on Linux.

## 8. The revert
`git revert d24cbdb7b01924752024d51c3c490d01311e6d74` returns `claude/batch-front-4615` to `353394b0`'s bytes, where the share removes 11.

## 9. Slips, disclosed
- **A relative path in a command chain (the §3.20 shape).** My first re-pointing command was `for f in fnsha.py restore.py runmods.py; do sed -i '' … $f; done` with bare file names. It ran in the harness's cwd, not my scratch. All three `sed` calls failed with `No such file or directory` and changed nothing. The same chain then did what I meant it to: `mv` of `restored.json`, `runs/` and `rec/` inside my scratch, by absolute path. I re-ran the `sed` by absolute path. It touched no repository and no record.
- **A wrong count regex, caught before use.** My first per-module count matched only id lines ending ` ... ` on the same line, so tests with docstrings were missed (34 pipeline ids, for example). A second version grouped and sorted wrongly. The third (`sort -u` over ids, module extracted, `sort | uniq -c`) sums to 100 and 104, equal to each log's `Ran N`. Only the third is reported.
- One command's `echo =====` was read by zsh as an `=`-expansion (`===== not found`). It had no effect.

## 10. Cost
- **Tokens:** the session counter read 14,961,481 left after I read the brief and 14,813,896 at the last measurement before this report, **≈ 0.15 M tokens** (≈ 0.19 M from the 15,000,000 at spawn). This is the counter's figure, not a billing figure.
- **Wall time:** first command 09:18:37 IST (2026-09-26T03:48:37Z), last measurement 04:04:07Z, **≈ 16 min** before writing this report. Local compute, all on `spine-intake-test-pg-4615`, run in sequence:
  - before-run 138.2 s;
  - pre-commit run of the four 47.7 s;
  - red/green ×4 ≈ 2 min 10 s;
  - after-run 139.7 s.
- **Tool uses:** about 57, not machine-counted.
- **Agents spawned:** none. Nothing was delegated.

/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/batch-front-cure2-MAKER-4615.md
