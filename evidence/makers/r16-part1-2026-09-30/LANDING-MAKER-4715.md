*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4715's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

## Summary

I built L1 and opened its pull request. Nothing is merged, and I did not wait for CI.

- **Pull request:** 303, https://github.com/librationhq/platform/pull/303. It is OPEN on base `main`.
- **Branch pushed:** `claude/land-l1-r16-units-1-20-2026-09-30`. `ls-remote` reads `1fa2dde9a10c098befbaa2ecd1abc0e25f7d7ca3`.
- **Head sha (the records commit):** `1fa2dde9a10c098befbaa2ecd1abc0e25f7d7ca3`, tree `adddb8d6`.
  - The first-made commit was `86f58cad8ce0d71a2b8da2c0aaaba43fe8d14a86`. It was never pushed; I amended it only to add the checker sentence, and the tree is identical.
- **Product head:** `e94eab45ff480e524376188650a68f1fc332e17a`. That is the 52nd carried commit, #53.
- **Tip I built on:** `origin/main` = `6192c2f387c141a850ca3008d9726615b879fdcc`.
- **C's pin:** `c7aad0fc922752e78d5b1639df7fa1e2fe44ebb9` on `claude/checkpoint-continuation-20260923`. Everything from C was read at that pin with `git show`.
- **Backup refs pushed:** 19 non-main `codex/*` branches, listed below.
- **Revert commands:**
  - Before the merge, nothing is on `main`. Closing #303 is the orchestrator's act; the branch and the backups stay as history.
  - After a `--rebase` merge: `git revert --no-edit <landed #1>^..<landed records commit>` on a new branch, which reverts newest first. The per-change revert paths are in register entries 9–13.

## Basis

**What I verified from the bytes**
- `git -C W2 fetch origin` exited 0. `origin/main` read `6192c2f387c141a850ca3008d9726615b879fdcc`. `gh pr list … -q length` printed `0`, and printed `0` again right before the push, with `main` unmoved.
- **W2 at my start:** branch `codex/governed-handoff-root-r3`, `8e9a12daa1a1e827421a13e04ec698b807828b31`, status clean.
  - `rev-list --count ac26388c..8e9a12da` = 152, with 0 merges.
  - The remote backup ref read `8e9a12da`.
- `dedb9b23` and `0ae84714` are ancestors of `origin/codex/governed-handoff-root-r3` (rc 0 each).
- None of the 26 signed tips was on any remote ref before step 1 (`branch -r --contains` was empty for each). That confirms A1.
- `check_landing.py` has its five checks and `BASIS_FORMS` as the brief says.
- `check_source` is a function at `tools/stranger.py` line 132. It returns the contract dict or raises `capture.Refused`.
- Precedents read: `5f149842` (the manifest form and checker sentence) and `6192c2f3` (the trailer order).
- **The plan's figures, measured:**
  - 60 product paths without the log, as expected.
  - The carried commits' `Landing-Basis` values: 52 of 52 say `unattended`, and 35 of 52 carry the word "pending".
  - The stranger draft's figures hold at the carried bytes: 12 paths, +1634 −6, 30 tests.

**What I found wrong or out of date**
1. **The brief's trailer mis-cites ruling 124.** It puts "rulings 89 124 64 (exchange/RULINGS_2026-09-24.md)". Ruling 124 is in `exchange/RULINGS_2026-09-30.md` (heading `## 124 ·` at line 21); 64 and 89 are in the 09-24 file (lines 78 and 989). I corrected the citation (the trailer is quoted under Departures).
2. **Recheck naming.** The brief says `DOOR-<id>-RECHECK.md` "in the precedent's pattern". `main`'s four recheck files all use lowercase `-recheck` (for example `DOOR-4483-recheck.md`). I followed `main`.
3. **W2 moved during my run, not by me.** Its reflog shows `codex/governed-handoff-root-r3@{2026-09-30 07:17:31 +0530}: merge claude/gh-0127-amendment-2-4706: Fast-forward`, now `ca85a7df`.
   - That adds 2 commits, both L8 material (0127's second amendment). The remote ref now reads `ca85a7df` too.
   - `8e9a12da` is its ancestor (rc 0). L1's fixed shas are unaffected, but the brief's "tip 8e9a12da" is now stale.
4. **Two carried picks were on no remote ref.** Inventory picks `4305a4e6` and `10c831b2` (observed_console_session_reads), which the manifest names, sat on local `codex/console-session-reads` only; the brief's tip list did not cover them. That branch also contains listed tips `cb37bcd2` and `ae19132e`, so I pushed it as a step-1 backup (the 19th).
5. **The stranger draft is out of date on one point.** It says "R7 composition review … pending". R7 door 4645 is SAFE at `dedb9b23`; entry 12 says so.

## The backup refs

18 branches were pushed first; `codex/console-session-reads` was pushed after the pick check.
- Before pushing, each branch's added lines against `origin/main` were scanned with `pii.py`, plus an account-name count: 0 and 0 on all 19.
- Commit messages were scanned too: 0 and 0 (the vendor no-reply addresses excluded).
- No walled or records path appeared on any branch.
- The only non-product path on any branch is `session/HANDOFF_LOG.md`, on `stranger-reviewed-r6-binding` (its 50 commits include the R6 integration).

| signed sha | branch | `ls-remote` tip | `merge-base --is-ancestor` |
|---|---|---|---|
| `989a8d42` | `codex/worker-seams-cleanup` | `989a8d42200c` | rc 0 |
| `37b4be3a` | `codex/migration-fixture-init` | `37b4be3af84e` | rc 0 |
| `891cf747` | `codex/migration-fixture-init` | `37b4be3af84e` | rc 0 |
| `c94da155` | `codex/migration-host-docs` | `c94da15509e5` | rc 0 |
| `4aca8539` | `codex/sms-help-card` | `8ea5a6f808ef` | rc 0 |
| `8ea5a6f8` | `codex/sms-help-card` | `8ea5a6f808ef` | rc 0 |
| `dbbe5a29` | `codex/process-export-witness` | `dbbe5a2910bf` | rc 0 |
| `6fffab7b` | `codex/readability-allowance-retirement` | `5a89646ff84b` | rc 0 |
| `25dc69f7` | `codex/walked-reach-fixture-owner` | `3314aa485c71` | rc 0 |
| `3314aa48` | `codex/walked-reach-fixture-owner` | `3314aa485c71` | rc 0 |
| `82dce495` | `codex/tripwire-exact-anchor` | `82dce495b6a2` | rc 0 |
| `df20d00c` | `codex/tripwire-exact-anchor` | `82dce495b6a2` | rc 0 |
| `5a89646f` | `codex/readability-allowance-retirement` | `5a89646ff84b` | rc 0 |
| `cb37bcd2` | `codex/preflight-pending-word-docket-r2` | `4345687966cc` | rc 0 |
| `ae19132e` | `codex/preflight-pending-word-docket-r2` | `4345687966cc` | rc 0 |
| `43456879` | `codex/preflight-pending-word-docket-r2` | `4345687966cc` | rc 0 |
| `e956e6be` | `codex/stopped-beat-watch` | `e956e6bea110` | rc 0 |
| `1296b7a7` | `codex/stopped-beat-watch-cure-4650` | `1296b7a713ce` | rc 0 |
| `b2abf8b4` | `codex/console-session-reads-standalone` | `b2abf8b44cc3` | rc 0 |
| `67b51cf5` | `codex/preflight-tenant-guard` | `67b51cf5596c` | rc 0 |
| `7eb61363` | `codex/accessibility-matrix` | `7eb613638f55` | rc 0 |
| `f72717b4` | `codex/server-document-language` | `f72717b4c8a4` | rc 0 |
| `4189f050` | `codex/store-terminal-fence` | `95f6558528d8` | rc 0 |
| `cc50e961` | `codex/stranger-replay-stage1` | `cc50e961636c` | rc 0 |
| `543f302c` | `codex/stranger-reviewed-r6-binding` | `543f302c7a07` | rc 0 |
| `95f65585` | `codex/store-terminal-fence` | `95f6558528d8` | rc 0 |
| `cb37bcd2`, `ae19132e` (and picks `4305a4e6`, `10c831b2`) | `codex/console-session-reads` | `10c831b2fe4d` | rc 0 (all four) |

- `dedb9b23` and `0ae84714` are on `origin/codex/governed-handoff-root-r3` (rc 0).
- **All 52 inventory picks are now reachable.** Each is on one of these 19 refs or on the stack ref (`branch -r --contains`; 0 missing).
- Every push printed `* [new branch]` and exited 0.

## The carry

**The two cherry-picks**
- `git -C WT cherry-pick -x ac26388c..9ccac87b` exited 0.
- `git -C WT cherry-pick -x 0ae84714` exited 0.
- There were no conflicts.

**Counts and the -x lines**
- `rev-list --count origin/main..HEAD` = **52** before the records commit, and 53 after it.
- The last `-x` line of each carried commit equals W2's #1–#51 and #53 in order (`cmp` exit 0).
- 0 of 52 are missing from `origin/codex/governed-handoff-root-r3`.

**Product invariant, archmap and check_source**
- `git diff --quiet 0ae84714 HEAD -- . ':(exclude)exchange' ':(exclude)evidence' ':(exclude)session/HANDOFF_LOG.md'` exited **0**. The stat without the pathspec shows only R1's 11 `exchange/` files and the log.
- `python3 -B tools/archmap.py --check` printed "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration" and exited 0. It gave the same result again at the final head.
- `stranger.check_source()` passed: "returned the contract; 14 files bound, 6 required ids", exit 0.
  - I ran it via `python3 -B -c` with `sys.path` pointed at `<WT>/tools`; `ROOT` resolves to the landing worktree.

**Files by class**
- 60 product paths: 25 added, 35 modified.
- By class: 15 product source, 29 tests, 8 web, 3 tools, 3 docs, 1 migration (0126) and the derived map.
- No sealed path from the brief's 15 names. No walled path.

**Carried product files** (numstat against `main`, lines at the head, sha256/16)
| path | ± | lines | sha256/16 |
|---|---|---|---|
| `ARCHITECTURE_MAP.md` | +83 −6 | 1512 | `13c9027f70df726c` |
| `db/apply_harness.py` | +1 −1 | 2499 | `a0ec96bd54b8fa7f` |
| `db/migrations/0126_stored_terminal_holds.sql` | +192 −0 | 192 | `1c1c301164bb6ec3` |
| `design/ACCESSIBILITY_MATRIX.md` | +109 −0 | 109 | `01ff84c6daeee04d` |
| `infra/BEAT_WATCH.md` | +197 −0 | 197 | `c15ad11e665f8157` |
| `infra/README.md` | +50 −0 | 209 | `af3a315c676e62e6` |
| `packages/spine/api/app.py` | +37 −22 | 1597 | `33a876f411b4d0f3` |
| `packages/spine/api/console_api.py` | +35 −0 | 3421 | `f7c5ac62e2acc8cc` |
| `packages/spine/console/disposition_read.py` | +179 −0 | 179 | `820e0008b0b4c46d` |
| `packages/spine/intake/damper.py` | +3 −0 | 1409 | `27ccc8febd7da386` |
| `packages/spine/intake/tripwire.py` | +11 −2 | 306 | `6343f1e52ebc8e99` |
| `packages/spine/notify/compose.py` | +21 −8 | 897 | `ddec23b8b4692840` |
| `packages/spine/notify/draft.py` | +24 −7 | 301 | `1414913a3e0b7c75` |
| `packages/spine/notify/lifecycle.py` | +5 −0 | 595 | `1ae8485f7dd7c01d` |
| `packages/spine/notify/locking.py` | +43 −0 | 43 | `47a1788d72d95f03` |
| `packages/spine/notify/reassess.py` | +16 −2 | 258 | `d8eba844439a0f89` |
| `packages/spine/notify/restore_reach.py` | +58 −3 | 978 | `352543434b152dd2` |
| `packages/spine/operations/__init__.py` | +1 −0 | 1 | `52f39cb67c2491ec` |
| `packages/spine/operations/alert_port.py` | +82 −0 | 82 | `3e7f8df46c980ec8` |
| `packages/spine/operations/beat_watch.py` | +609 −0 | 609 | `21b85239e87d8f51` |
| `packages/spine/tests/beat_watch_receiver.py` | +113 −0 | 113 | `d79c87902c9e0356` |
| `packages/spine/tests/stranger_capture.py` | +550 −0 | 550 | `110d6ddd7b510bce` |
| `packages/spine/tests/test_api.py` | +70 −0 | 655 | `a7ddb7ffe9532c47` |
| `packages/spine/tests/test_beat_watch.py` | +539 −0 | 539 | `f017268d45781219` |
| `packages/spine/tests/test_console_panel_sentences.py` | +115 −0 | 1396 | `6c40193a1f4b7a55` |
| `packages/spine/tests/test_damper.py` | +13 −1 | 2203 | `dafaaf70255c20f5` |
| `packages/spine/tests/test_disposition_preflight.py` | +194 −0 | 194 | `5de24c947c1dd998` |
| `packages/spine/tests/test_intake.py` | +20 −0 | 645 | `93afabe5e22d5dc9` |
| `packages/spine/tests/test_intake_interstitial.py` | +7 −0 | 186 | `49ea0cf52eb2ed67` |
| `packages/spine/tests/test_journey_1_member_reports.py` | +8 −1 | 805 | `ee9e7606f33f947b` |
| `packages/spine/tests/test_journey_2_operator_accepts.py` | +8 −1 | 838 | `d9a7c75e87c6287c` |
| `packages/spine/tests/test_journey_3_recipient_guided.py` | +15 −1 | 562 | `6a16e7bf691cbac6` |
| `packages/spine/tests/test_journey_4_maintainer_recovers.py` | +8 −1 | 568 | `0856af7b33f12674` |
| `packages/spine/tests/test_journey_5_verifier_establishes.py` | +8 −1 | 358 | `f81a6049022ac2bb` |
| `packages/spine/tests/test_lifecycle.py` | +74 −65 | 1555 | `0d9a24deef50083b` |
| `packages/spine/tests/test_living_loop.py` | +104 −89 | 2945 | `04402b919bd61dd5` |
| `packages/spine/tests/test_migration_release.py` | +13 −1 | 557 | `c546969f3cc36db1` |
| `packages/spine/tests/test_migrations.py` | +16 −4 | 1907 | `ba05854853499e43` |
| `packages/spine/tests/test_process_export.py` | +248 −0 | 248 | `1464cb71942bf7e2` |
| `packages/spine/tests/test_readability_floor.py` | +5 −1 | 683 | `4f538932a3c481f3` |
| `packages/spine/tests/test_sms_help.py` | +160 −0 | 160 | `d7c0ab71e446b41e` |
| `packages/spine/tests/test_store_hold_api.py` | +166 −0 | 166 | `409977c3cf444aa1` |
| `packages/spine/tests/test_store_hold_upgrade.py` | +168 −0 | 168 | `80dfd7d85258b2aa` |
| `packages/spine/tests/test_store_terminal_holds.py` | +659 −0 | 659 | `2d8a3f04bf410184` |
| `packages/spine/tests/test_stranger.py` | +609 −0 | 609 | `7bb547f32c6cfe6c` |
| `packages/spine/tests/test_terminal_organ.py` | +27 −6 | 1652 | `189dad9faff79f5d` |
| `packages/spine/tests/test_walked_reach.py` | +350 −0 | 350 | `4e12ffa8298ed665` |
| `packages/spine/tests/test_worker_seams.py` | +63 −0 | 844 | `ca36537b173657a3` |
| `packages/spine/tests/test_writer_order.py` | +513 −0 | 513 | `5c83804285cd74bb` |
| `tools/STRANGER_STAGE1.md` | +86 −0 | 86 | `7f252c53148b99f0` |
| `tools/stranger.py` | +313 −0 | 313 | `e5bb2bbf80e15a91` |
| `tools/stranger_sources.json` | +27 −0 | 27 | `3e82eed8fa653904` |
| `web/src/ReportPage.tsx` | +46 −0 | 239 | `4e7012b1d368474a` |
| `web/src/a11y.test.tsx` | +160 −10 | 575 | `14568d2d4d6d0fb9` |
| `web/src/console/CaseRoom.tsx` | +1 −1 | 945 | `7697c8ae21ca4ea6` |
| `web/src/console/ConsoleShell.test.tsx` | +233 −2 | 1158 | `8d8a8de45f0ab0e6` |
| `web/src/console/ConsoleShell.tsx` | +39 −6 | 957 | `b75f2ca3972c514a` |
| `web/src/console/LateDisposition.test.tsx` | +165 −0 | 165 | `d306163a337e5db2` |
| `web/src/console/LateDisposition.tsx` | +120 −0 | 120 | `affd9e9ef66d5f48` |
| `web/src/tokens.css` | +11 −0 | 84 | `4237fd2d04079a9b` |

## The records commit

**Evidence: 58 new files**
- 57 reports went through C's `copy-report.py`, read whole and saved from C at the pin; I ran the saved copy.
- The copies are under `evidence/doors/<unit>-2026-09-30/` and `evidence/makers/<unit>-2026-09-30/`, using the plan's §B unit names.
- `copy-report.py` redacted 0 in each of the 57.
- 49 of the 57 sources already begin with a first-line "*Landed copy*" disclosure. The 8 without one had nothing to redact:
  - accessibility-matrix-DOOR-HAND
  - server-document-language-MAKER-HAND
  - store-writer-order-DOOR-HAND
  - stranger-stage1-BYPASS-HAND
  - stranger-R6-binding-DOOR-4650
  - stranger-R6-binding-BYPASS-HAND
  - store-terminal-BYPASS-HAND
  - store-r7-integration-BYPASS-HAND

Sources (under `exchange/session-prepared-2026-09-25/` at `c7aad0fc`) mapped to landed paths (`D` = `evidence/doors/`, `M` = `evidence/makers/`), with line counts and sha256/16 at the head:

| source | landed | lines | sha256/16 |
|---|---|---|---|
| doors/worker-seams-cleanup-DOOR-4634.md | D worker_cleanup-2026-09-30/DOOR-4634.md | 287 | `deaa8fe49657d70f` |
| makers/worker-seams-cleanup-MAKER-4633.md | M worker_cleanup-2026-09-30/MAKER-4633.md | 309 | `12618e4db85de8de` |
| doors/migration-fixture-DOOR-4649.md | D fixture_init-2026-09-30/DOOR-4649.md | 609 | `0230e77933f8a064` |
| makers/migration-fixture-MAKER-4646.md | M fixture_init-2026-09-30/MAKER-4646.md | 254 | `57a87dcf4b72cdec` |
| makers/migration-fixture-INVESTIGATE-4646.md (T) | M fixture_init-2026-09-30/INVESTIGATE-4646.md | 200 | `e259636fddb10ec2` |
| doors/migration-host-docs-DOOR-4636.md | D migration_host_docs-2026-09-30/DOOR-4636.md | 155 | `820e2769def27fc1` |
| makers/migration-host-docs-MAKER-4635.md | M migration_host_docs-2026-09-30/MAKER-4635.md | 130 | `45f51234f3075c36` |
| doors/sms-help-DOOR-4638.md | D sms_help-2026-09-30/DOOR-4638.md | 231 | `d8a2938102590a84` |
| makers/sms-help-MAKER-4637.md | M sms_help-2026-09-30/MAKER-4637.md | 283 | `e06c2ab10a130004` |
| doors/process-export-DOOR-4641.md | D process_export-2026-09-30/DOOR-4641.md | 237 | `3821a6a60465765e` |
| makers/process-export-MAKER-4639.md | M process_export-2026-09-30/MAKER-4639.md | 332 | `f0c5fd27841c5d4d` |
| doors/intake-outage-DOOR-4642.md | D outage_surface-2026-09-30/DOOR-4642.md | 244 | `a954fa56bdea6d9f` |
| makers/intake-outage-MAKER-4640.md (T) | M outage_surface-2026-09-30/MAKER-4640.md | 221 | `257475fafcf1b4f3` |
| doors/walked-reach-DOOR-4645.md (T) | D walked_reach-2026-09-30/DOOR-4645.md | 476 | `d8e5e14f19012177` |
| doors/walked-fixture-owner-DOOR-4645.md | D walked_reach-2026-09-30/DOOR-4645-fixture-owner.md | 315 | `222df57ab166ed20` |
| makers/walked-reach-MAKER-4643.md (T) | M walked_reach-2026-09-30/MAKER-4643.md | 601 | `b7e28899f8e07b07` |
| makers/walked-fixture-owner-MAKER-HAND.md | M walked_reach-2026-09-30/MAKER-HAND-fixture-owner.md | 225 | `0ee6cd0e8bdd4536` |
| doors/tripwire-anchor-DOOR-4636.md | D tripwire_anchor-2026-09-30/DOOR-4636.md | 642 | `2ede3984189dedd3` |
| makers/tripwire-anchor-MAKER-4647.md (T) | M tripwire_anchor-2026-09-30/MAKER-4647.md | 131 | `c6e85ea9d92a96ff` |
| doors/readability-allowance-DOOR-4650.md | D readability_allowance-2026-09-30/DOOR-4650.md | 227 | `9cd00a01f68b9b26` |
| doors/readability-allowance-BYPASS-4644.md | D readability_allowance-2026-09-30/BYPASS-4644.md | 337 | `39948223bf7907b6` |
| makers/readability-allowance-MAKER-HAND.md | M readability_allowance-2026-09-30/MAKER-HAND.md | 109 | `eb1562274b2df25b` |
| doors/late-disposition-preflight-DOOR-4645.md | D late_disposition_preflight-2026-09-30/DOOR-4645.md | 1453 | `043b81b094bef042` |
| doors/late-disposition-session-RECHECK-4645.md | D late_disposition_preflight-2026-09-30/DOOR-4645-recheck.md | 1733 | `ca21b2be90e60b86` |
| makers/late-disposition-preflight-MAKER-4644.md | M late_disposition_preflight-2026-09-30/MAKER-4644.md | 4170 | `d1504035a4cc09ac` |
| doors/preflight-word-docket-DOOR-4651.md | D pending_preflight_word_docket-2026-09-30/DOOR-4651.md | 393 | `07bd567c33f6b4dc` |
| doors/preflight-word-docket-BYPASS-4645.md | D pending_preflight_word_docket-2026-09-30/BYPASS-4645.md | 584 | `7309b2618152bb13` |
| makers/preflight-word-docket-MAKER-HAND.md | M pending_preflight_word_docket-2026-09-30/MAKER-HAND.md | 326 | `c1b0ae357f4427ae` |
| doors/stopped-beat-watch-DOOR-4651.md | D fictional_stopped_beat_observer-2026-09-30/DOOR-4651.md | 342 | `4153a8e3f4b1339d` |
| doors/stopped-beat-watch-RECHECK-4651.md | D fictional_stopped_beat_observer-2026-09-30/DOOR-4651-recheck.md | 459 | `e94399055ecb1081` |
| doors/stopped-beat-watch-BYPASS-4645.md | D fictional_stopped_beat_observer-2026-09-30/BYPASS-4645.md | 1835 | `16404edc74c5b305` |
| makers/stopped-beat-watch-MAKER-4650.md | M fictional_stopped_beat_observer-2026-09-30/MAKER-4650.md | 901 | `921caafb98949ee1` |
| makers/stopped-beat-watch-CURE-4650.md | M fictional_stopped_beat_observer-2026-09-30/MAKER-4650-cure.md | 589 | `5c207b64dd97daa6` |
| doors/console-session-reads-DOOR-4650.md | D observed_console_session_reads-2026-09-30/DOOR-4650.md | 2130 | `da0859a12b4a55cc` |
| makers/console-session-reads-MAKER-4644.md | M observed_console_session_reads-2026-09-30/MAKER-4644.md | 4526 | `5c1dd069cb478f8f` |
| doors/preflight-tenant-guard-DOOR-4651.md | D direct_preflight_tenant_guard-2026-09-30/DOOR-4651.md | 645 | `de4e01a3d582ab65` |
| makers/preflight-tenant-guard-MAKER-4650.md | M direct_preflight_tenant_guard-2026-09-30/MAKER-4650.md | 446 | `81831c53b0e31af8` |
| doors/accessibility-matrix-DOOR-HAND.md | D accessibility_matrix-2026-09-30/DOOR-HAND.md | 39 | `5abc9cc910f6d646` |
| makers/accessibility-matrix-MAKER-4645.md | M accessibility_matrix-2026-09-30/MAKER-4645.md | 210 | `a7fc97f8f36e31b4` |
| doors/server-document-language-DOOR-4645.md | D server_document_language-2026-09-30/DOOR-4645.md | 167 | `7116f1efecf73cc6` |
| makers/server-document-language-MAKER-HAND.md | M server_document_language-2026-09-30/MAKER-HAND.md | 19 | `537aeb4a792599f9` |
| doors/store-writer-order-DOOR-HAND.md | D writer_order_prerequisite-2026-09-30/DOOR-HAND.md | 21 | `4233112d4203d3ec` |
| makers/store-writer-order-MAKER-4650.md | M writer_order_prerequisite-2026-09-30/MAKER-4650.md | 268 | `0d26800052823759` |
| doors/stranger-stage1-DOOR-4645.md | D bounded_stranger_stage1-2026-09-30/DOOR-4645.md | 161 | `19dc6235d2a54e32` |
| doors/stranger-stage1-CURE-DOOR-4645.md | D bounded_stranger_stage1-2026-09-30/DOOR-4645-recheck.md | 93 | `81a716d2de3b022d` |
| doors/stranger-stage1-BYPASS-HAND.md | D bounded_stranger_stage1-2026-09-30/BYPASS-HAND.md | 47 | `74f35c81cbc75084` |
| doors/stranger-R6-binding-DOOR-4650.md | D bounded_stranger_stage1-2026-09-30/DOOR-4650-r6-binding.md | 46 | `34e40cb351a7eb52` |
| doors/stranger-R6-binding-BYPASS-HAND.md | D bounded_stranger_stage1-2026-09-30/BYPASS-HAND-r6-binding.md | 13 | `3794ca3ccec5fcf2` |
| makers/stranger-stage1-MAKER-4651.md | M bounded_stranger_stage1-2026-09-30/MAKER-4651.md | 467 | `2cc7b276fbcf0145` |
| makers/stranger-R6-binding-MAKER-4651.md | M bounded_stranger_stage1-2026-09-30/MAKER-4651-r6-binding.md | 66 | `4105edc86ab4b579` |
| doors/store-terminal-fence-DOOR-4645.md | D stored_terminal_holds-2026-09-30/DOOR-4645.md | 124 | `a64f83796c243a4d` |
| doors/store-terminal-BYPASS-HAND.md | D stored_terminal_holds-2026-09-30/BYPASS-HAND.md | 48 | `6d7fb535aceb555e` |
| makers/store-terminal-fence-MAKER-4650.md | M stored_terminal_holds-2026-09-30/MAKER-4650.md | 119 | `09e30bf7e89e2ecd` |
| doors/store-r7-integration-DOOR-4645.md | D stored_hold_integration_compatibility-2026-09-30/DOOR-4645.md | 93 | `c0a4bf4dec458437` |
| doors/store-r7-integration-BYPASS-HAND.md | D stored_hold_integration_compatibility-2026-09-30/BYPASS-HAND.md | 36 | `f2e1cf09e041922b` |
| makers/store-r7-integration-CURE-4650.md | M stored_hold_integration_compatibility-2026-09-30/MAKER-4650.md | 67 | `980e86d43139862e` |
| doors/reviewed-local-integration-r7-DOOR-4645.md | D r16-part1-2026-09-30/R7-COMPOSITION-DOOR-4645.md | 109 | `ce03fb3cd04eb8ee` |
| `git -C W2 log -1 --format=%B dedb9b23` | M r16-part1-2026-09-30/R7-INTEGRATION-MESSAGE.md | 72 | `0cb4b597bc03d13e` |

(T) marks the five transformed copies.

**Appended files**
- `exchange/CHECKER_CHANGES.md`: +56 −0, 261 lines, `39646501dd9b1b36`; 60590 → 77289 bytes, `main`'s bytes a prefix.
- `session/HANDOFF_LOG.md`: +2 −0, 1524 lines, `e861cd5c42671a88`; 124698 → 124939 bytes, `main`'s bytes a prefix.

**Proof of the copies (re-run against the committed head)**
- "verified at HEAD: 57 of 57 (52 byte-equal, 5 equal after removing the disclosure and prefixes)".
- #52's message: my first paragraph, then `copy-report.py`'s "*Landed copy: 1 address-shaped token…*" line, then a body byte-equal to the raw message with its one Codex attribution address redacted ("redactions: 1").

**Not carried (18 files)**
- Plans and design reviews: late-not-campus-PLAN-4644, tripwire-anchor-PLAN-4647, stopped-beat-watch-PLAN-4644, store-terminal-holds-PLAN-4645, stopped-beat-watch-REVIEW-4649, store-terminal-holds-REVIEW-4651, late-not-campus-REVIEW-4645.
- Parent browser and visual witnesses: late-disposition-browser-HAND, late-disposition-browser-r2-HAND, console-session-browser-HAND, intake-outage-PARENT-VISUAL.
- The walked-reach records reviews and proposal (their subject is held under ruling 124): walked-reach-EXACT-TEXT-REVIEW-4645, walked-reach-RECORDS-REVIEW-4645, walked-reach-records-PROPOSAL.
- sms-help-public-investigation-4651.
- #53's plan and investigation: store-r7-integration-PLAN-4645, store-r7-integration-INV-4650.
- store-terminal-BYPASS-HAND-at-r7-cut, which is a byte-prefix of the carried store-terminal-BYPASS-HAND (7067 of 7827 bytes).

**Hold-close scan**
- I searched every candidate source for the vault's path names, the walled lanes, DOSSIER, ANSWERS and `.env`: 120 hits.
- Every hit is a walls statement naming lanes the agent did not open. I sampled and read six such lines. No quotation of hold-close content was found; nothing to stop on.

**The five transformed copies: their first lines, verbatim**

The transform ran **after** `copy-report.py`, by `S/4715/copy_all.py`. The script is not carried.

1. `evidence/doors/walked_reach-2026-09-30/DOOR-4645.md`:
   `*Transformed at landing (door 4708's A4; PR-154 (2)): after copy-report.py made this copy, maker 4715's script copy_all.py prefixed 4 line(s) of the form `<64 hex digits>  <path>` (the digest-claim shape that evals/check_landing.py's check 4 reads as a claim about the landing's own tree) with `[sha256 line, transformed at landing]` followed by one space, and wrote this paragraph; nothing else differs from copy-report.py's output. The original is `exchange/session-prepared-2026-09-25/doors/walked-reach-DOOR-4645.md` on the branch `claude/checkpoint-continuation-20260923` at commit `c7aad0fc922752e78d5b1639df7fa1e2fe44ebb9`, sha256 7f6fb85cfe27ad1590a6ce5d685ad44bbf474cef2719f27f3d7ce53cdd9dd233.*`
2. `evidence/makers/walked_reach-2026-09-30/MAKER-4643.md`: the same text with "prefixed 5 line(s)", original `…/makers/walked-reach-MAKER-4643.md`, sha256 aed4d3e94c00a696e99bbeafbd2be052a0d73820ae93b6eadf15e8350ec66a0f.
3. `evidence/makers/outage_surface-2026-09-30/MAKER-4640.md`: the same text with "prefixed 7 line(s)", original `…/makers/intake-outage-MAKER-4640.md`, sha256 e42e1ecc8a2ed9850150423ffe4ff72e863ae761aecdadb5f04203d7fbe7b6d4.
4. `evidence/makers/fixture_init-2026-09-30/INVESTIGATE-4646.md`: the same text with "prefixed 6 line(s)", original `…/makers/migration-fixture-INVESTIGATE-4646.md`, sha256 8995165e4750a8bfc3ef346cab7680ece3671bbb8df0092aa6405895f94da1f5.
5. `evidence/makers/tripwire_anchor-2026-09-30/MAKER-4647.md`: the same text with "prefixed 5 line(s)", original `…/makers/tripwire-anchor-MAKER-4647.md`, sha256 002df5f71f20f83def7f3c20554bcea109e9dc196d4825f145b1335fab736f87.

In each, the redaction line survives as the second paragraph (for example "*Landed copy: 17 occurrence(s) of the build machine's account name … are written as `~` / `<user>`…"). That proves both the disclosure and the redactions are there. 27 lines were prefixed in all.

**The register entries, verbatim** (appended after entry 8, after one blank line)

## 9 · 2026-09-30 — the member readability allowance retired: `DOCKETED_UNDER_FLOOR` emptied once the member surface meets its floor (L1 #23; rulings 64 and 89; PR-33)

- **What changed:** `packages/spine/tests/test_readability_floor.py` — `DOCKETED_UNDER_FLOOR = {"member": 2}` becomes `DOCKETED_UNDER_FLOOR = {}`, under a dated four-line comment (+5 −1 by numstat). `SHORT_SENTENCE_PCT = 95.0`, the extractor, every assertion and every product word are unchanged by this commit.
- **Why:** the outage_surface unit (L1 #13–#15) added one member heading, which the unchanged extractor counts as one sentence; by the figures in its comment the member surface goes from 39 to 40 extracted sentences and from 94.8718% to 95% short, and "The same two long sentences remain." The allowance is then stale, and the module refuses a stale allowance: door 4650 "independently reproduced the stale-allowance failure", and bypass door 4644: "Reintroducing the obsolete allowance fails today".
- **Commits:** the root hand (Codex) made `5a89646f` on `6fffab7b` (backup ref `codex/readability-allowance-retirement`, pushed at this landing). It is carried as L1 #23 (stack `19840c1e`); its sha on `main` is assigned by the rebase merge and is found by its `cherry picked from commit 19840c1e…` line.
- **The doors:** ordinary door 4650: "SAFE within the exact one-constant source scope reviewed below." — `evidence/doors/readability_allowance-2026-09-30/DOOR-4650.md`. Bypass door 4644: "SAFE for the exact diff at 5a89646ff84b87e5ad5d6ceeb3e0c9065e4d9fe0 against 6fffab7bac34c1d6e6ca00048e830e6dafb66699", and "It neither changes the ratified thresholds nor bypasses the implemented assertion." — `evidence/doors/readability_allowance-2026-09-30/BYPASS-4644.md`. The maker's account: `evidence/makers/readability_allowance-2026-09-30/MAKER-HAND.md`.
- **Revert:** `git revert` of the landed #23 together with the landed outage_surface commits #13–#15 (the added corpus unit), newest first. #23 alone is not a green revert: door 4650, "Restoring the allowance alone against the current corpus must reproduce the demonstrated stale-allowance failure"; bypass door 4644, "Restoring the allowance alone is therefore not a green rollback".
- **Digest:** the next digest after the landing.

## 10 · 2026-09-30 — the pending preflight wording bounded in the console panel scan's explicit pending docket (L1 #29; rulings 64 and 89; PR-35)

- **What changed:** `packages/spine/tests/test_console_panel_sentences.py` — +115 −0 by numstat; the module holds 15 tests on `main` and 16 at this landing's product head (`def test_` counted in each). In ordinary door 4651's words, the change "uses the existing explicit pending-surface queue, labels the wording prepared/unlanded/not ratified, and adds an exact ordered scanner-output bound", and it does not "reduce any old assertion/count or create an unbounded exemption within the existing scanner's domain". No line of the module is removed.
- **Why:** the late_disposition_preflight unit (L1 #24–#28) adds a console panel whose words are prepared and not ratified. The maker's account records the unchanged module red before the edit, 15 tests with 2 failures naming the new undocketed surface and its first unratified phrase (`evidence/makers/pending_preflight_word_docket-2026-09-30/MAKER-HAND.md`). PR-35 is the presumed ruling the doors read.
- **Commits:** the root hand (Codex) made `43456879` on `ae19132e` (backup ref `codex/preflight-pending-word-docket-r2`, pushed at this landing). It is carried as L1 #29 (stack `7874319c`); its sha on `main` is found by its `cherry picked from commit 7874319c…` line.
- **The doors:** ordinary door 4651: "SAFE for the bounded PR-35 guard-only delta at 4345687966cc149979484ee284f62b080d3c0cf8, based on ae19132e9342c684167a677b56b9b5387204d11e." — `evidence/doors/pending_preflight_word_docket-2026-09-30/DOOR-4651.md`. Bypass door 4645: "SAFE for the bounded instrument delta at `4345687966cc149979484ee284f62b080d3c0cf8`", and "Nothing is skipped or expected-failed." — `evidence/doors/pending_preflight_word_docket-2026-09-30/BYPASS-4645.md`.
- **Revert:** not #29 alone. Door 4651: "Reverting this guard commit alone while preflight remains restores the meaningful undocketed RED. Coordinated reviewed removal of the preflight surface and matching docket may restore an earlier state." The coordinated revert reverses the landed #29 and the landed preflight commits #24–#28, newest first, after review, together with every later landed commit that touches the same files (at this landing: #39 on `web/src/console/ConsoleShell.tsx`, #40 on `packages/spine/console/disposition_read.py`, #50–#51 on `packages/spine/api/console_api.py`); it has not been run.
- **Digest:** the next digest after the landing.

## 11 · 2026-09-30 — a new instrument: the fictional stopped-beat observer (L1 #30–#37; rulings 64 and 89)

- **What changed:** new files, and the regenerated map. The observer `packages/spine/operations/beat_watch.py`, its port `packages/spine/operations/alert_port.py` and `packages/spine/operations/__init__.py`; the fictional receiver `packages/spine/tests/beat_watch_receiver.py`; the contract `infra/BEAT_WATCH.md`; and the witness module `packages/spine/tests/test_beat_watch.py` (17 tests at this landing's product head), which the oracle's `spine-statespec` shards sweep by their `test*.py` glob. The only existing file #30–#37 change is `ARCHITECTURE_MAP.md` (at #34), regenerated.
- **Why:** the capability the unit's five carried reports name, G-J4-c (an independent observer of a stopped beat); each of the five says "G-J4-c remains RED". The bypass door's scope: "This source is one fictional local mechanism, not production paging or whole-platform health."
- **Commits:** maker 4650 (Codex); eight picks, `ff86d8ef` to `1296b7a7`, on backup refs `codex/stopped-beat-watch` (the refused `e956e6be`) and `codex/stopped-beat-watch-cure-4650` (`1296b7a7`), both pushed at this landing. They are carried as L1 #30–#37 (stack `bac3623b` to `23617d7d`), each found on `main` by its `cherry picked from commit` line.
- **The doors:** ordinary door 4651: "REFUSED at exact source e956e6bea110c7aca1cac93701923a1b8abb0d2f." (a P1: "C2 startup accounting spends pre-expectation time when a NULL observation interval straddles `expected_since`"; and the five source commits carried no `Landing-Basis` trailer) — `evidence/doors/fictional_stopped_beat_observer-2026-09-30/DOOR-4651.md`; its re-check: "SAFE under bounded fictional local source terms at 1296b7a713ce12330c27061ddc690c1bc7cdef22." — `…/DOOR-4651-recheck.md`. Bypass door 4645: "SAFE for the bounded fictional local source at `1296b7a713ce12330c27061ddc690c1bc7cdef22`.", and "I found no weakened, skipped or newly bypassed existing check in this source change" — `…/BYPASS-4645.md`. The maker's accounts: `evidence/makers/fictional_stopped_beat_observer-2026-09-30/MAKER-4650.md` and `MAKER-4650-cure.md`.
- **Disclosed ceilings (the bypass door's list, not re-derived here):** no deployed scheduler, supervisor or check-in deadline; no persistent-volume ownership; no production least-privilege role; no real receiver, subscriber, operator, device or human receipt; no host or region independence; no real clock or storage-loss guarantee; no large-journal capacity.
- **Revert:** `git revert` of the landed #30–#37, newest first; if the map then differs from regeneration (later landed commits also touch it), `python3 tools/archmap.py > ARCHITECTURE_MAP.md` in the same revert. The maker's revert path keeps historical observer journals and receiver receipts; a revert never deletes them.
- **Digest:** the next digest after the landing.

## 12 · 2026-09-30 — a new instrument: the bounded stranger replay, stage 1, and its reviewed source binding (L1 #45–#49; rulings 64 and 89)

*Carried from the prepared draft `exchange/session-prepared-2026-09-25/stranger-stage1-register-entry-prepared.md` (records branch `claude/checkpoint-continuation-20260923`, commit `c7aad0fc`), corrected to the landed bytes; its quoted words are its own.*

- **What changes:** `tools/stranger.py`, a six-test ordinary unittest driver (the five journeys and the capability-ledger test; `check_source()` reads six required ids); explicit capture plumbing, inactive by default, in six test files (the five journeys, +8 −1 each, the removed line in each becoming a captured response, and `test_living_loop.py`, +6); the capture and validation module `packages/spine/tests/stranger_capture.py`; a fourteen-file source contract, `tools/stranger_sources.json` (`check_source()` passes at this landing's product head, 14 files bound); the account `tools/STRANGER_STAGE1.md`; and thirty synthetic instrument tests in `packages/spine/tests/test_stranger.py` (30 `def test_` at the head). Over #45–#49 as carried: 12 paths, +1634 −6 by numstat, the regenerated map included (11 paths, +1631 −5 without it). No product file, published verifier, sealed file or ledger is touched by #45–#49.
- **Why (the draft's words):** "no existing tool retained the named outcomes, ten original served responses and fourteen original CLI invocations with their head/publicCA/mode provenance as a revalidated replay artifact. Aggregate oracle GREEN alone does not supply those named records."
- **Failure controls (the draft's words, not re-derived here):** "original3a accepted invalid chronological streams. Root ordinary phased ten-case red had one lawfulaccept/eightinvalidaccept/onerefusal; unchanged finalcc50 and binding543f probes gave onelawfulaccept/nineinvalidrefusals." and "PR45's old14file contract actually refused the R6 combination; only journey3 and LivingLoop digests changed after exact reviewed source conservation."
- **Commits:** maker 4651. Original source → R7 pick → L1 position: `3b7b6c8e` → `9a5d1042` → #45; `3a1c4021` → `8455ba3e` → #46; `0f714acf` → `1d953b1d` → #47; `cc50e961` → `2fe210b0` → #48; `543f302c` → `3003d9b1` → #49. The originals are on backup refs `codex/stranger-replay-stage1` (to `cc50e961`) and `codex/stranger-reviewed-r6-binding` (`543f302c`), pushed at this landing. The picked identities are evidence only; each landed sha is found on `main` by its `cherry picked from commit` line. The original refusal history stays.
- **The doors:** ordinary door 4645: "REFUSED for the original frozen candidate `3a1c4021734d4eb02f7c47e78657bf5be7237631`." — `evidence/doors/bounded_stranger_stage1-2026-09-30/DOOR-4645.md`; its re-check: "SAFE, limited to the reviewed Stage1 source and synthetic behavior at `cc50e961636cac641338655e141c9eab8302ec02`." — `…/DOOR-4645-recheck.md`. The root's bypass: "REFUSED, P1" on `3a1c4021`, then "bounded SAFE for the PR43 lifecycle/phase/summary correction under this distinct bypass" — `…/BYPASS-HAND.md`. On the binding, ordinary door 4650: "SAFE only for the new M5 delta's conservation on R6 and the two source hash updates", at `543f302c`, its own older writer unit excluded — `…/DOOR-4650-r6-binding.md`; the root's bypass: "bounded SAFE" at `543f302c` — `…/BYPASS-HAND-r6-binding.md`. The R7 composition door 4645, which the draft records as pending, has since signed "SAFE for the unpublished source-composition boundary at `dedb9b2348e1ca6d21e257206b641fc69df990c0`" — `evidence/doors/r16-part1-2026-09-30/R7-COMPOSITION-DOOR-4645.md`. The maker's accounts: `evidence/makers/bounded_stranger_stage1-2026-09-30/MAKER-4651.md` and `MAKER-4651-r6-binding.md`.
- **Ceilings (the draft's words):** "Stage1 has no fresh acquisition/private installation/build/fulloracle/212rowceremony implementation. Its `ceremony_complete=false` and `resource_cleanup=unmeasured` stay explicit" and "Local hashes bind selected files and are not signatures against replacement of the entire instrument/contract. No real-use or adversarial-readiness claim." Both bypasses are by the integrating root hand, which built none of this unit.
- **Revert (the draft's path):** "a single reviewed additive reversal of all five M5 changes, newest first, together with their matching contract and fixture plumbing; regenerate only the derived architecture map" — `git revert` of the landed #49, #48, #47, #46, #45, in that order, then `python3 tools/archmap.py > ARCHITECTURE_MAP.md` if the map differs. Reverting only the two hashes (#49) leaves the contract refusing, deliberately (the root's bypass: "reversingonlythetwohashesrestoresintentionalcontractrefusal"). No reversal has been run.
- **Digest:** the next digest after the landing.

## 13 · 2026-09-30 — the oracle's db-apply gate seeds its second tenant's card in that tenant's context, and the migration corpus's ALWAYS anchor moves 62 → 67 (L1 #53; door 4708's B2; rulings 64 and 89)

- **What changed:**
  - `db/apply_harness.py`, the oracle's `db-apply` gate, one line: the existing positive seed `INSERT INTO spine.cards (tenant_id) VALUES ('{T2}') RETURNING card_id;` now runs with `tenant=T2`. The cross-tenant audience insert after it is unchanged and still `expect_fail=True`.
  - `packages/spine/tests/test_migrations.py` (+16 −4): the `ENABLE ALWAYS TRIGGER` anchor's expected count 62 → 67, the `_WEAKENING` note re-measured, and a dated "RE-MEASURED 2026-09-28 (PR48)" paragraph added to the docstring, the earlier dated measurements kept.
  - `packages/spine/tests/test_damper.py` (+9 −1): `setUp` deletes `spine.cards` one tenant at a time under that tenant's `app.tenant_id`, restoring `T` in a `finally`, where it deleted every card at once.
  - The same commit amends the new migration 0126 in place (+20 −24) and adds two methods to `test_store_terminal_holds.py` (+93); those are product and added coverage, not checker changes.
- **Why:** R7 (`dedb9b23`) was RED on the full oracle, stored-hold validation requiring the current tenant context (investigator 4705's plan, §C) and `db-apply` failing. #53 is the cure, and the recorded oracle at `0ae84714` is GREEN (`exchange/session-prepared-2026-09-25/reviewed-local-integration-r8-oracle.log`: "== RESULT: GREEN ✅ ==").
- **Commits:** maker 4650 made `0ae84714` on `dedb9b23`; the stack commit is the same sha, carried as L1 #53, found on `main` by its `cherry picked from commit 0ae84714…` line. The maker's first making, `65ca7236`, carried an inherited machine-account attribution and is not the release (the maker's attribution correction, in its register draft).
- **The doors:** ordinary door 4645: "SAFE for the bounded R7 integration cure at `0ae8471493caf1601b450aa4cb9a6fc67549a374`" — `evidence/doors/stored_hold_integration_compatibility-2026-09-30/DOOR-4645.md`. The root's bypass, "**Bounded SAFE** as the distinct bypass for this candidate and its narrow instrument changes", which measured: "dbapply executable AST differs only tenant=T2 on the existing positive seed; migration guard executable AST differs only expected62→67 after stripping docstrings. All scanner patterns, allowlist and existing negative FK assertions are preserved." Three altered scratch copies of 0126 each tripped exactly one guard — `…/BYPASS-HAND.md`. That bypass also says "Ordinary non-builder judgment, prepared register/revert entry and fresh unchanged full integration oracle remain required."; this is the register entry. The maker's account: `evidence/makers/stored_hold_integration_compatibility-2026-09-30/MAKER-4650.md`.
- **Revert:** `git revert` of the landed #53. The maker's draft: it "restores the exact prior five paths without rewriting history. That reintroduces known scanner/count/fixture/FK-name defects; it is not a claim that R7 becomes green." The root's bypass: "Revert or omission restores explicitly RED R7". No live rollback SQL is authorized; whether any database outside the tests has applied 0126 is not established from the bytes (investigator 4705's plan, §F).
- **Digest:** the next digest after the landing.

*Note, same landing: the stored terminal holds unit (L1 #50–#51; ordinary door 4645 SAFE at `95f65585`, the root's bypass SAFE) changes two existing test modules as fixture accommodations and is NOT entered as a checker change. `packages/spine/tests/test_lifecycle.py` (+17 −12) keeps its rail-guard assertion, now inside a rollback-only transaction. `packages/spine/tests/test_terminal_organ.py` (+27 −6) builds two cards with the overlay engaged, and asserts the guard's own reading in a rollback-only block. Its bypass names no instrument or guard change: "Bounded SAFE as the distinct bypass of this stored-hold fence and its corrected refusal contract." If the landing door reads it otherwise, it says so.*

**How the register quotations were checked**
- Every quotation was checked verbatim against its source by script.
- One quotation that crossed a comment line-break in the source ("39 to40 …") was replaced by a paraphrase.
- Two statements were tightened to the bytes: #29's revert, and the "remains RED" scope.

**The log line** (after one blank line; time read from `TZ=Asia/Kolkata date` → "2026-09-30 07:36 IST"):
`## 2026-09-30 07:36 IST — landing: r16 units 1–20 (#1–#51, #53 of codex/governed-handoff-root-r3); twenty unit doors and the R7 composition door under evidence/; register entries 9–13; no ledger row moves — cut from main 6192c2f3`

## The doored-bytes manifest

- **Result:** 55 identical of 59 compared files; 0 differ by `main`'s own movement; 4 differ because several picks touch the same file (`app.py` 4 picks, `console_api.py` 3, `test_journey_3` 2, `test_living_loop` 2), with every pick's hunk lines byte-identical to its carried commit's; 1 generated file (the map).
- **The counts sum:** 55 + 0 + 4 + 1 = **60**, the number of product files changed.
- **Generator:** `S/4715/manifest.py`. "files=60 identical=55 main=0 multi=4 generated=1 unexplained=0 sum=60"; "picks=52 carried=52 unmapped_picks=[]"; "per-commit hunk mismatches outside the map: 0".
- `main` moved no product file since `ac26388c`: only `exchange/` (11 files) and `session/` (1).
- **Where the full text is:** the records commit's message, quoted below.
- **Extra check, not in the message:** the blob at each file's last pick equals the blob at its unit's door-signed tip for 56 of 59. The three that differ are explained:
  - `test_journey_3` and `test_living_loop`: `543f302c` is the stage-1 combination built on R6, so its tree carries other units' hunks.
  - `ConsoleShell.tsx`: door 4650 signed the standalone `b2abf8b4`, and its appended section covers the picked chain.

## Checks

**check_landing, first-made commit**
- Command: `python3 -B <WT>/evals/check_landing.py --base origin/main --head HEAD`, on `86f58cad`.
- It exited 0 with "check_landing: ✓ all five checks clean".
- It ran twice. The first run had a `cd` in the chain (a slip); a second run by absolute path produced identical output (`cmp` exit 0).

**check_landing, final commit; the push was gated on it**
- The push ran only if the exit was 0 *and* the output held the line `check_landing: ✓ all five checks clean`.
- Output:

```
check_landing exit=0
check_landing: base origin/main  head HEAD  53 commit(s)  120 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 53 commit(s), parsed by `git interpret-trailers --parse`
• digests: ✓ 32 claim(s) added, 17 checkable against the tree
• person-data: ✓ clean over 37230 added line(s) in 120 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean
```

- The digest detail: 17 claims match (13 `1_Vision.md`, plus `test_tenancy_guard.py`, `test_disposition_preflight.py`, `tenancy.py`, `console/holds.py`), and 15 are "NOT CHECKABLE (no such path at head)".
- `check_landing --message msg-first.txt` exited 0 and printed the basis.

**Paths**
- `git diff --name-only origin/main..HEAD` → 120 paths: 60 product, 33 `evidence/doors/`, 25 `evidence/makers/`, `exchange/CHECKER_CHANGES.md`, `session/HANDOFF_LOG.md`.
- No sealed path, no walled path.

**Byte-prefixes (Python `startswith`)**
- `exchange/CHECKER_CHANGES.md`: True (60590 → 77289).
- `session/HANDOFF_LOG.md`: True (124698 → 124939).

**The two allowed test modules**
- Run from the landing worktree's root (entered by `os.chdir` inside Python, no shell `cd`), with `SPINE_TEST_WORKER=4715`, which gives container `spine-intake-test-pg-4715` on port 10216.
- Before: `docker info` answered 29.8.1; my name and port were free.
- Command: `python3 -B -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii` → "Ran 27 tests in 25.437s", "OK", exit 0.
- After: my container is absent and the port is free. Another agent's `spine-intake-test-pg-*` container was running; I did not touch it.

**Person-data guard walk**
- `pii.non_fictional_pii` per line over the 58 new copies and the appended text of both files: 29430 lines, **0 flagged**, 0 account-name occurrences.

**archmap and manifest sums**
- `python3 -B tools/archmap.py --check` at HEAD printed "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration" and exited 0.
- The manifest counts sum to 60, as above.

**A6: versions on this machine and CI's pins**
- Local: `Python 3.14.3`, `node v26.0.0`, `npm 11.12.1`.
- Local packages: psycopg 3.3.4, psycopg-binary 3.3.4, fastapi 0.141.1, uvicorn 0.52.0, httpx 0.28.1; procrastinate is not installed.
- CI pins, as `.github/workflows/ai-code-gates.yml` states them:
  - `runs-on: ubuntu-latest` (lines 42, 122, 147, 178)
  - `actions/setup-python@v5` with `python-version: "3.12"` (lines 51–53)
  - `python -m pip install --quiet "psycopg[binary]==3.3.4" "fastapi==0.141.1" "uvicorn==0.52.0" "procrastinate==3.9.0" "httpx==0.28.1"` (lines 60–62)
  - `actions/setup-node@v4` with `node-version: "22"` (lines 67–69 and 125–127), then `npm ci` (lines 73 and 131)

**PR checks, read once (no waiting)**
- `gh pr checks 303` exited 8, meaning pending.
- All nine pending: "Console witnesses (vitest)", "shard 1 of 6" through "shard 6 of 6", "the deterministic checker", "the door (libration-door)".
- `success-condition (the oracle)` was not yet listed at that moment.

## The message and the body

**The records commit's message, verbatim** (`git log -1 --format=%B 1fa2dde9`; equal to my final draft, `cmp` exit 0):

```
land: r16 units 1–20 — worker seams through the stored-hold compatibility cure (rulings 89, 122)

L1, the first product landing of the candidate, after records part 14 put the founder's rulings 122–149 on main (ruling 122: the candidate lands on green under ruling 89, in dependency order; investigator 4705's landing plan as door 4708's cures amended it, PR-149 and PR-154). Commits #1–#51 and #53 of codex/governed-handoff-root-r3 (#n counted over git rev-list --reverse ac26388c..8e9a12da; that branch is the candidate's pushed backup at 8e9a12da) are cherry-picked with -x onto main at 6192c2f3: 52 commits, no conflict; each carried commit's last `cherry picked from commit` line names its stack sha, 52 of 52 contained in origin/codex/governed-handoff-root-r3. The landed product tree is the cut 0ae84714's exactly outside exchange/, evidence/ and session/HANDOFF_LOG.md (git diff --quiet 0ae84714 HEAD with those three excluded: exit 0). 60 product paths (git diff --name-only origin/main..HEAD before this commit: 15 product source, 29 tests, 8 web, 3 tools, 3 docs, 1 migration — 0126 — and the derived map; 25 added, 35 modified); no sealed path, no walled path; tools/archmap.py --check exit 0; tools/stranger.py's check_source() PASS, 14 files bound. #52 (dedb9b23, R7's integration record, whose only change is two lines of session/HANDOFF_LOG.md reading "unpublished fixed-base integration only; no landing/status change") is not carried (PR-149 (7)); its message is kept at evidence/makers/r16-part1-2026-09-30/R7-INTEGRATION-MESSAGE.md.

The twenty units of exchange/session-prepared-2026-09-25/local-integration-inventory-r16.json (the records branch claude/checkpoint-continuation-20260923, read at c7aad0fc), with makers, doors and door-signed shas as the plan's §B names them, each verdict re-read in its report: worker_cleanup #1–2 (maker 4633; door 4634 SAFE, 989a8d42); fixture_init #3–4 (maker 4646; door 4649 SAFE at 37b4be3a, witness 891cf747); migration_host_docs #5 (maker 4635; door 4636 SAFE at c94da155); sms_help #6–9 (maker 4637; door 4638 SAFE at 4aca8539 and, appended, at 8ea5a6f8); process_export #10–12 (maker 4639; door 4641 SAFE, dbbe5a29); outage_surface #13–15 (maker 4640; door 4642 SAFE at 6fffab7b); walked_reach #16–20 (maker 4643 and the root's fixture-owner change; door 4645 SAFE at 25dc69f7 and at 3314aa48); tripwire_anchor #21–22 (maker 4647; door 4636 SAFE at 82dce495, committed-red df20d00c); readability_allowance #23 (the root; door 4650 SAFE at 5a89646f; bypass 4644 SAFE); late_disposition_preflight #24–28 (maker 4644; door 4645 REFUSED at cb37bcd2, re-check SAFE at ae19132e); pending_preflight_word_docket #29 (the root; door 4651 SAFE at 43456879; bypass 4645 SAFE); fictional_stopped_beat_observer #30–37 (maker 4650; door 4651 REFUSED at e956e6be, re-check SAFE at 1296b7a7; bypass 4645 SAFE); observed_console_session_reads #38–39 (maker 4644; door 4650 SAFE at the standalone b2abf8b4, its appended section covering the picked chain ae19132e→10c831b2); direct_preflight_tenant_guard #40 (maker 4650; door 4651 SAFE, ae19132e→67b51cf5); accessibility_matrix #41 (maker 4645; the Codex root's door SAFE at 7eb61363); server_document_language #42 (the root; door 4645 SAFE at f72717b4); writer_order_prerequisite #43–44 (maker 4650; the Codex root's door SAFE at 4189f050); bounded_stranger_stage1 #45–49 (maker 4651; door 4645 REFUSED at 3a1c4021, re-check SAFE at cc50e961; door 4650 SAFE at 543f302c; the root's bypass on both); stored_terminal_holds #50–51 (maker 4650; door 4645 SAFE at 95f65585; the root's bypass SAFE); stored_hold_integration_compatibility #53 (maker 4650; door 4645 SAFE and the root's bypass bounded SAFE, both at 0ae84714, the cut itself). The R7 composition door 4645 signed SAFE at dedb9b23. Weaker coverage, recorded as PR-154 left door 4708's A3: #41 and #43–44 have only the integrating root's unit review, and the R7 composition door, which built neither, covers them.

Evidence, 58 new files. 57 reports are copied through copy-report.py as it stands at c7aad0fc, each unit's ordinary door, its re-check where the first verdict was REFUSED, its bypass where one exists and its maker's account, under evidence/doors/<unit>-2026-09-30/ and evidence/makers/<unit>-2026-09-30/, and the R7 composition door at evidence/doors/r16-part1-2026-09-30/R7-COMPOSITION-DOOR-4645.md; copy-report.py found nothing further to redact in them (the records branch's copies carry their own first-line disclosures, unchanged). #52's message is the 58th; copy-report.py redacted its one address-shaped token. Five copies are transformed and say so in their first line (door 4708's A4, PR-154): walked_reach's DOOR-4645.md (4 lines) and MAKER-4643.md (5), outage_surface's MAKER-4640.md (7), fixture_init's INVESTIGATE-4646.md (6) and tripwire_anchor's MAKER-4647.md (5) — after copy-report.py, 27 lines of the shape `<64 hex digits>  <path>` are prefixed with `[sha256 line, transformed at landing] ` by script, and each first line names the original's path, branch, commit and sha256. With that first paragraph and the prefixes removed each of the five is byte-equal to its original, and the other 52 copies are byte-equal to theirs. Not carried, 18 files: the units' plans and design reviews, the parent's browser and visual witnesses, the walked-reach records reviews and proposal (their subject is held, ruling 124), sms_help's public investigation, #53's plan and investigation, and a byte-prefix duplicate of the stored-holds bypass. The repository's person-data guard over every line of the 58 copies and of the appended text: 0 flagged.

The cut's recorded oracle: exchange/session-prepared-2026-09-25/reviewed-local-integration-r8-oracle.log reads "Exact source 0ae8471493caf1601b450aa4cb9a6fc67549a374" and "== RESULT: GREEN ✅ ==", and its closure record reads oracle_exit 0, source_clean true, finished 2026-09-28T07:47:12Z; it is the integrating Codex hand's record, not a door's. Vitest at 0ae84714 is the orchestrator's run on a dependency tree copied from another worktree with the same lock sha256 (exchange/session-prepared-2026-09-25/web-0ae84714-20260930/): "Test Files  11 passed (11)", "Tests  348 passed (348)", and the build "✓ built in 411ms". That log names its run directory, not a sha, and the run's worktree is gone; this landing's web/ tree is 0ae84714's (tree b9aab38b). By the plan's §H, CI on this pull request is the first Linux and Python 3.12 run of the cut.

Register entries 9–13 are appended to exchange/CHECKER_CHANGES.md, main's bytes a byte-prefix: 9 the readability allowance retired (#23); 10 the pending preflight word docket (#29); 11 the stopped-beat observer (#30–#37); 12 the stranger stage-1 replay and its binding (#45–#49; the prepared draft, corrected to the bytes); 13 the db-apply gate's seed context, the ALWAYS anchor and the damper cleanup (#53; door 4708's B2). The stored-holds unit (#50–#51) gets no entry: its bypass names no instrument or guard change; its fixture accommodations in two existing test modules are disclosed in a note after entry 13. No ledger row moves: exchange/CAPABILITY_LEDGER.md is untouched and the walked-reach RED→AMBER hold stands (ruling 124; PR-149 (4)). session/HANDOFF_LOG.md gains one entry line after a blank line.

Backup refs, pushed before the cut from the product checkout's object store (door 4708's A1, PR-154; ruling 122 allows backups on non-main refs), so that every door-signed maker tip above and every inventory pick the manifest below names is on a remote ref: codex/worker-seams-cleanup, codex/migration-fixture-init, codex/migration-host-docs, codex/sms-help-card, codex/process-export-witness, codex/readability-allowance-retirement, codex/walked-reach-fixture-owner, codex/tripwire-exact-anchor, codex/preflight-pending-word-docket-r2, codex/stopped-beat-watch, codex/stopped-beat-watch-cure-4650, codex/console-session-reads-standalone, codex/console-session-reads, codex/preflight-tenant-guard, codex/accessibility-matrix, codex/server-document-language, codex/store-terminal-fence, codex/stranger-replay-stage1, codex/stranger-reviewed-r6-binding.

The carried commits keep their makers' trailers — each `Landing-Basis` there is the maker's own dated declaration at the time it was made (all 52 say `unattended`, most say pending), and each `-x` line names the candidate's sha; this landing's own basis and review are on this records commit. (Counted with git interpret-trailers --parse: 52 of 52 declare unattended; 35 of the 52 declarations carry the word pending.) Merged by --rebase, as the last ten product landings were, where exchange/THE_HANDOFF.md §4.6 and scripts/land.sh say --squash (PR-149 (5)), so that each carried commit keeps its own trailers and -x line; the landed shas are assigned by the rebase merge.

The doored bytes are the landed bytes, measured at the cut (git rev-parse <commit>:<path>, the blob id of each file the unit's commits touch, at the last picked commit touching it, the generated map excepted): identical for 55 of 59 compared files between the picked commits and this landing's head; 0 file(s) differ only by main's own movement in the file since the maker's base, and 4 file(s) only because several picked commits from separate branches touch the same file, the picked hunk lines (the + and − lines of git diff <commit>^ <commit> -- <path>) byte-identical to each maker's, compared per picked commit at the cut; 1 generated file(s) not compared — regenerated at the landing head and checked byte-equal by tools/archmap.py --check.
- `ARCHITECTURE_MAP.md` — a generated file: the blob at the maker commit `460d8097` is not compared; it is regenerated at the landing head and checked byte-equal by tools/archmap.py --check
- `db/apply_harness.py` — blob `e9a03551e65b` at the maker commit `0ae84714` (the last of the picked commits touching it), `e9a03551e65b` at the landing head (identical)
- `db/migrations/0126_stored_terminal_holds.sql` — blob `98741c01d2fe` at the maker commit `0ae84714` (the last of the picked commits touching it), `98741c01d2fe` at the landing head (identical)
- `design/ACCESSIBILITY_MATRIX.md` — blob `8018fc77e9e4` at the maker commit `7eb61363` (the last of the picked commits touching it), `8018fc77e9e4` at the landing head (identical)
- `infra/BEAT_WATCH.md` — blob `712e012accef` at the maker commit `995096f6` (the last of the picked commits touching it), `712e012accef` at the landing head (identical)
- `infra/README.md` — blob `123534bb762a` at the maker commit `c94da155` (the last of the picked commits touching it), `123534bb762a` at the landing head (identical)
- `packages/spine/api/app.py` — blob `6bfd3804af26` at the maker commit `f72717b4` (the last of the picked commits touching it), `802f3c446362` at the landing head (DIFFERS because 4 picked commits from separate branches touch this file, so no single maker blob holds all of them; the picked hunk lines are byte-identical to each maker's, 59 lines in all, compared per picked commit at the cut)
- `packages/spine/api/console_api.py` — blob `554849719bc6` at the maker commit `95f65585` (the last of the picked commits touching it), `cb5746db96ba` at the landing head (DIFFERS because 3 picked commits from separate branches touch this file, so no single maker blob holds all of them; the picked hunk lines are byte-identical to each maker's, 41 lines in all, compared per picked commit at the cut)
- `packages/spine/console/disposition_read.py` — blob `ec4846b339d2` at the maker commit `67b51cf5` (the last of the picked commits touching it), `ec4846b339d2` at the landing head (identical)
- `packages/spine/intake/damper.py` — blob `e0f931d0ba3d` at the maker commit `82dce495` (the last of the picked commits touching it), `e0f931d0ba3d` at the landing head (identical)
- `packages/spine/intake/tripwire.py` — blob `f748e8076dbb` at the maker commit `82dce495` (the last of the picked commits touching it), `f748e8076dbb` at the landing head (identical)
- `packages/spine/notify/compose.py` — blob `1ad1beeb4963` at the maker commit `dc2c34fe` (the last of the picked commits touching it), `1ad1beeb4963` at the landing head (identical)
- `packages/spine/notify/draft.py` — blob `3e6e51925861` at the maker commit `dc2c34fe` (the last of the picked commits touching it), `3e6e51925861` at the landing head (identical)
- `packages/spine/notify/lifecycle.py` — blob `d30ba7d88d2d` at the maker commit `dc2c34fe` (the last of the picked commits touching it), `d30ba7d88d2d` at the landing head (identical)
- `packages/spine/notify/locking.py` — blob `ae3aefc99ac5` at the maker commit `dc2c34fe` (the last of the picked commits touching it), `ae3aefc99ac5` at the landing head (identical)
- `packages/spine/notify/reassess.py` — blob `56635f38318c` at the maker commit `dc2c34fe` (the last of the picked commits touching it), `56635f38318c` at the landing head (identical)
- `packages/spine/notify/restore_reach.py` — blob `a0845fe183af` at the maker commit `25dc69f7` (the last of the picked commits touching it), `a0845fe183af` at the landing head (identical)
- `packages/spine/operations/__init__.py` — blob `ceebc486e3f7` at the maker commit `965030d4` (the last of the picked commits touching it), `ceebc486e3f7` at the landing head (identical)
- `packages/spine/operations/alert_port.py` — blob `5f01650f3c1a` at the maker commit `965030d4` (the last of the picked commits touching it), `5f01650f3c1a` at the landing head (identical)
- `packages/spine/operations/beat_watch.py` — blob `0ac2d8cb7e3e` at the maker commit `995096f6` (the last of the picked commits touching it), `0ac2d8cb7e3e` at the landing head (identical)
- `packages/spine/tests/beat_watch_receiver.py` — blob `b83cb3cf6491` at the maker commit `965030d4` (the last of the picked commits touching it), `b83cb3cf6491` at the landing head (identical)
- `packages/spine/tests/stranger_capture.py` — blob `b71b02901c1b` at the maker commit `cc50e961` (the last of the picked commits touching it), `b71b02901c1b` at the landing head (identical)
- `packages/spine/tests/test_api.py` — blob `5275af01a53b` at the maker commit `82dce495` (the last of the picked commits touching it), `5275af01a53b` at the landing head (identical)
- `packages/spine/tests/test_beat_watch.py` — blob `f81c6854cc4e` at the maker commit `1296b7a7` (the last of the picked commits touching it), `f81c6854cc4e` at the landing head (identical)
- `packages/spine/tests/test_console_panel_sentences.py` — blob `9a610b077780` at the maker commit `43456879` (the last of the picked commits touching it), `9a610b077780` at the landing head (identical)
- `packages/spine/tests/test_damper.py` — blob `4572e7a66543` at the maker commit `0ae84714` (the last of the picked commits touching it), `4572e7a66543` at the landing head (identical)
- `packages/spine/tests/test_disposition_preflight.py` — blob `53bb9f53f033` at the maker commit `cb37bcd2` (the last of the picked commits touching it), `53bb9f53f033` at the landing head (identical)
- `packages/spine/tests/test_intake.py` — blob `183d59ae027d` at the maker commit `82dce495` (the last of the picked commits touching it), `183d59ae027d` at the landing head (identical)
- `packages/spine/tests/test_intake_interstitial.py` — blob `9a7071cea13d` at the maker commit `6fffab7b` (the last of the picked commits touching it), `9a7071cea13d` at the landing head (identical)
- `packages/spine/tests/test_journey_1_member_reports.py` — blob `9f820feac305` at the maker commit `3a1c4021` (the last of the picked commits touching it), `9f820feac305` at the landing head (identical)
- `packages/spine/tests/test_journey_2_operator_accepts.py` — blob `2e7695cc76f4` at the maker commit `3a1c4021` (the last of the picked commits touching it), `2e7695cc76f4` at the landing head (identical)
- `packages/spine/tests/test_journey_3_recipient_guided.py` — blob `ef45ea826ea5` at the maker commit `3a1c4021` (the last of the picked commits touching it), `ccaaa5c98735` at the landing head (DIFFERS because 2 picked commits from separate branches touch this file, so no single maker blob holds all of them; the picked hunk lines are byte-identical to each maker's, 16 lines in all, compared per picked commit at the cut)
- `packages/spine/tests/test_journey_4_maintainer_recovers.py` — blob `bed5c0813a5c` at the maker commit `3a1c4021` (the last of the picked commits touching it), `bed5c0813a5c` at the landing head (identical)
- `packages/spine/tests/test_journey_5_verifier_establishes.py` — blob `d3f136d6e9a8` at the maker commit `3a1c4021` (the last of the picked commits touching it), `d3f136d6e9a8` at the landing head (identical)
- `packages/spine/tests/test_lifecycle.py` — blob `a2f042aaa5ac` at the maker commit `460d8097` (the last of the picked commits touching it), `a2f042aaa5ac` at the landing head (identical)
- `packages/spine/tests/test_living_loop.py` — blob `a1d39ec967c0` at the maker commit `3a1c4021` (the last of the picked commits touching it), `a50ce6a3a98e` at the landing head (DIFFERS because 2 picked commits from separate branches touch this file, so no single maker blob holds all of them; the picked hunk lines are byte-identical to each maker's, 193 lines in all, compared per picked commit at the cut)
- `packages/spine/tests/test_migration_release.py` — blob `7b496dbfa652` at the maker commit `37b4be3a` (the last of the picked commits touching it), `7b496dbfa652` at the landing head (identical)
- `packages/spine/tests/test_migrations.py` — blob `ccb80d14ca24` at the maker commit `0ae84714` (the last of the picked commits touching it), `ccb80d14ca24` at the landing head (identical)
- `packages/spine/tests/test_process_export.py` — blob `0949b2e48209` at the maker commit `dbbe5a29` (the last of the picked commits touching it), `0949b2e48209` at the landing head (identical)
- `packages/spine/tests/test_readability_floor.py` — blob `47ed237022a8` at the maker commit `5a89646f` (the last of the picked commits touching it), `47ed237022a8` at the landing head (identical)
- `packages/spine/tests/test_sms_help.py` — blob `861a35cfb28a` at the maker commit `4aca8539` (the last of the picked commits touching it), `861a35cfb28a` at the landing head (identical)
- `packages/spine/tests/test_store_hold_api.py` — blob `5af7642d88b1` at the maker commit `95f65585` (the last of the picked commits touching it), `5af7642d88b1` at the landing head (identical)
- `packages/spine/tests/test_store_hold_upgrade.py` — blob `b3b5480261f3` at the maker commit `460d8097` (the last of the picked commits touching it), `b3b5480261f3` at the landing head (identical)
- `packages/spine/tests/test_store_terminal_holds.py` — blob `0e0ec61d837c` at the maker commit `0ae84714` (the last of the picked commits touching it), `0e0ec61d837c` at the landing head (identical)
- `packages/spine/tests/test_stranger.py` — blob `3c5087dc4883` at the maker commit `cc50e961` (the last of the picked commits touching it), `3c5087dc4883` at the landing head (identical)
- `packages/spine/tests/test_terminal_organ.py` — blob `1908a814c0bb` at the maker commit `460d8097` (the last of the picked commits touching it), `1908a814c0bb` at the landing head (identical)
- `packages/spine/tests/test_walked_reach.py` — blob `3bb3fb9ae2a6` at the maker commit `3314aa48` (the last of the picked commits touching it), `3bb3fb9ae2a6` at the landing head (identical)
- `packages/spine/tests/test_worker_seams.py` — blob `518523184d1a` at the maker commit `989a8d42` (the last of the picked commits touching it), `518523184d1a` at the landing head (identical)
- `packages/spine/tests/test_writer_order.py` — blob `95235eafee65` at the maker commit `4189f050` (the last of the picked commits touching it), `95235eafee65` at the landing head (identical)
- `tools/STRANGER_STAGE1.md` — blob `86af46741469` at the maker commit `0f714acf` (the last of the picked commits touching it), `86af46741469` at the landing head (identical)
- `tools/stranger.py` — blob `99e3cb4d2e4d` at the maker commit `0f714acf` (the last of the picked commits touching it), `99e3cb4d2e4d` at the landing head (identical)
- `tools/stranger_sources.json` — blob `39f736c64884` at the maker commit `543f302c` (the last of the picked commits touching it), `39f736c64884` at the landing head (identical)
- `web/src/ReportPage.tsx` — blob `cdd351cb4468` at the maker commit `6fffab7b` (the last of the picked commits touching it), `cdd351cb4468` at the landing head (identical)
- `web/src/a11y.test.tsx` — blob `a7554cdbebd2` at the maker commit `83e253b9` (the last of the picked commits touching it), `a7554cdbebd2` at the landing head (identical)
- `web/src/console/CaseRoom.tsx` — blob `da5f60ba4023` at the maker commit `cb37bcd2` (the last of the picked commits touching it), `da5f60ba4023` at the landing head (identical)
- `web/src/console/ConsoleShell.test.tsx` — blob `451adabbb0d1` at the maker commit `10c831b2` (the last of the picked commits touching it), `451adabbb0d1` at the landing head (identical)
- `web/src/console/ConsoleShell.tsx` — blob `f251a70e469b` at the maker commit `10c831b2` (the last of the picked commits touching it), `f251a70e469b` at the landing head (identical)
- `web/src/console/LateDisposition.test.tsx` — blob `663a76511afd` at the maker commit `0fcf1594` (the last of the picked commits touching it), `663a76511afd` at the landing head (identical)
- `web/src/console/LateDisposition.tsx` — blob `5747c20ce421` at the maker commit `ae19132e` (the last of the picked commits touching it), `5747c20ce421` at the landing head (identical)
- `web/src/tokens.css` — blob `c946619bf4e4` at the maker commit `6fffab7b` (the last of the picked commits touching it), `c946619bf4e4` at the landing head (identical)

The landing checker over this cut (evals/check_landing.py --base origin/main --head HEAD): check_landing: ✓ all five checks clean — exit 0 over 6192c2f3..86f58cad, the commit as first made (53 commits, 120 paths; 32 digest claims added, 17 checkable and matching, 15 naming no path at head; person-data clean over 37230 added lines in 120 files); it ran again, exit 0, over the amended commit that carries this sentence, before the push, which was gated on that exit status.

Landing-Basis: founder 2026-09-30 · ruling 122 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), ruling 124 (the same file), rulings 89 64 (exchange/RULINGS_2026-09-24.md) · the review: landing door 4716 (dispatched by the orchestrator on this pushed cut; its report is carried by the next records part)
Co-Authored-By: Claude Fable 5.1 <[an address-shaped token the person-data guard refuses, redacted]>
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>
```

**The pull-request body, verbatim** (file `S/4715/pr-body.md`):

```
L1 of the product candidate: r16 units 1–20, commits #1–#51 and #53 of `codex/governed-handoff-root-r3`, cherry-picked with `-x` onto `main` at `6192c2f3` (records part 14), then one records commit. The product tree is the cut `0ae84714`'s exactly, outside `exchange/`, `evidence/` and `session/HANDOFF_LOG.md`. #52 (`dedb9b23`, R7's two-line HANDOFF_LOG record, "no landing/status change") is not carried; its message is kept at `evidence/makers/r16-part1-2026-09-30/R7-INTEGRATION-MESSAGE.md`.

**The twenty units** (maker; doors; door-signed sha):
1. worker_cleanup #1–2 — maker 4633; door 4634 SAFE (`989a8d42`)
2. fixture_init #3–4 — maker 4646; door 4649 SAFE at `37b4be3a`
3. migration_host_docs #5 — maker 4635; door 4636 SAFE at `c94da155`
4. sms_help #6–9 — maker 4637; door 4638 SAFE at `4aca8539`, appended SAFE at `8ea5a6f8`
5. process_export #10–12 — maker 4639; door 4641 SAFE (`dbbe5a29`)
6. outage_surface #13–15 — maker 4640; door 4642 SAFE at `6fffab7b`
7. walked_reach #16–20 — maker 4643 and the root's fixture-owner change; door 4645 SAFE at `25dc69f7` and at `3314aa48`
8. tripwire_anchor #21–22 — maker 4647; door 4636 SAFE at `82dce495`
9. readability_allowance #23 — the root; door 4650 SAFE at `5a89646f`; bypass 4644 SAFE
10. late_disposition_preflight #24–28 — maker 4644; door 4645 REFUSED at `cb37bcd2`, re-check SAFE at `ae19132e`
11. pending_preflight_word_docket #29 — the root; door 4651 SAFE at `43456879`; bypass 4645 SAFE
12. fictional_stopped_beat_observer #30–37 — maker 4650; door 4651 REFUSED at `e956e6be`, re-check SAFE at `1296b7a7`; bypass 4645 SAFE
13. observed_console_session_reads #38–39 — maker 4644; door 4650 SAFE at the standalone `b2abf8b4`, its appended section covering the picked chain
14. direct_preflight_tenant_guard #40 — maker 4650; door 4651 SAFE (`ae19132e`→`67b51cf5`)
15. accessibility_matrix #41 — maker 4645; the Codex root's door SAFE at `7eb61363`
16. server_document_language #42 — the root; door 4645 SAFE at `f72717b4`
17. writer_order_prerequisite #43–44 — maker 4650; the Codex root's door SAFE at `4189f050`
18. bounded_stranger_stage1 #45–49 — maker 4651; door 4645 REFUSED at `3a1c4021`, re-check SAFE at `cc50e961`; door 4650 SAFE at `543f302c`; the root's bypass on both
19. stored_terminal_holds #50–51 — maker 4650; door 4645 SAFE at `95f65585`; the root's bypass SAFE
20. stored_hold_integration_compatibility #53 — maker 4650; door 4645 SAFE and the root's bypass bounded SAFE, both at `0ae84714`, the cut itself

The R7 composition door 4645 signed SAFE at `dedb9b23`. Every door-signed maker tip and every inventory pick is on a pushed non-main backup ref (19 `codex/*` refs, named in the commit message; door 4708's A1).

**The cut and the base:** cut `0ae8471493caf1601b450aa4cb9a6fc67549a374`; base `6192c2f387c141a850ca3008d9726615b879fdcc`. 53 commits: 52 carried and the records commit. 120 paths: 60 product, 58 evidence, `exchange/CHECKER_CHANGES.md`, `session/HANDOFF_LOG.md`.

**Green at the cut, as recorded:** `exchange/session-prepared-2026-09-25/reviewed-local-integration-r8-oracle.log` reads "Exact source 0ae8471493caf1601b450aa4cb9a6fc67549a374" and "== RESULT: GREEN ✅ ==" (closure: oracle_exit 0, finished 2026-09-28T07:47:12Z), the integrating Codex hand's record. Vitest at `0ae84714`, the orchestrator's run on a copied dependency tree with the same lock sha256 (`exchange/session-prepared-2026-09-25/web-0ae84714-20260930/`): "Test Files  11 passed (11)", "Tests  348 passed (348)", build "✓ built in 411ms". That log names its run directory, not a sha; this landing's `web/` tree is `0ae84714`'s. By the plan's §H, this pull request's CI is the first Linux and Python 3.12 run of the cut.

**Register:** entries 9–13 appended to `exchange/CHECKER_CHANGES.md` (main's bytes a byte-prefix): 9 readability allowance retired (#23); 10 pending preflight word docket (#29); 11 stopped-beat observer (#30–#37); 12 stranger stage-1 replay and binding (#45–#49); 13 the db-apply gate's seed context, the ALWAYS anchor 62→67 and the damper cleanup (#53; door 4708's B2). The stored-holds unit (#50–#51) has no entry: its bypass names no instrument or guard change, and a note after entry 13 discloses its fixture accommodations in two existing test modules. No ledger row moves.

**Transformed copies, disclosed:** five evidence copies carry `<sha256>  <path>` lines that the deterministic checker's check 4 would read as claims about this tree: walked_reach `DOOR-4645.md` and `MAKER-4643.md`, outage_surface `MAKER-4640.md`, fixture_init `INVESTIGATE-4646.md` and tripwire_anchor `MAKER-4647.md`. After `copy-report.py`, a script prefixed 27 such lines with `[sha256 line, transformed at landing] `. Each copy's first line names the transform, its count, and the original's path, branch (`claude/checkpoint-continuation-20260923`), commit (`c7aad0fc`) and sha256. With that paragraph and the prefixes removed, each is byte-equal to its original.

**Checks before the push:** `evals/check_landing.py --base origin/main --head HEAD` → "✓ all five checks clean", exit 0, over 53 commits and 120 paths, run on the first-made commit and again on the amended one; the push was gated on that exit status. `tools/archmap.py --check` exit 0. `check_source()` PASS (14 files). `test_fictional_register` + `test_pii` (worker 4715): 27 tests OK. Person-data guard over the 58 copies and the appended text: 0 flagged. The doored-bytes manifest (in the records commit's message) finds 55 identical, 4 multi-pick with each pick's hunk lines byte-identical, 1 generated; 60 in total.

**Basis:** `Landing-Basis: founder 2026-09-30 · ruling 122 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), ruling 124 (the same file), rulings 89 64 (exchange/RULINGS_2026-09-24.md) · the review: landing door 4716 (dispatched by the orchestrator on this pushed cut; its report is carried by the next records part)`

**Merge conditions, stated in advance (door 4708's A7):** Merges when the two required checks `success-condition (the oracle)` and `the deterministic checker` are completed/success, landing door 4716 has signed SAFE on this head, and the merge is made by the orchestrator's live turn with `--rebase`; a `libration-door` verdict of could-not-judge is recorded and does not block (ruling 28); a `libration-door` REFUSAL blocks. This pull request is not to be merged by anyone else.

Merged by `--rebase`, as the last ten product landings were, where `exchange/THE_HANDOFF.md` §4.6 and `scripts/land.sh` say `--squash` (PR-149 (5)), so each carried commit keeps its own trailers and `-x` line.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

## What I did not do, and where I departed from this brief

**Not done, as the brief requires**
- No merge, no wait, no poll.
- No push to `main`, no force-push, no `--admin`, no `--auto`, no protection change, no `git stash`.
- `cut-unit.sh` not run.
- No sealed file touched. No edit to W2's or C's trees; C was only read.
- The only refs I pushed are the 19 backup branches and my landing branch.

**Departures**
1. **The trailer.**
   - I corrected the ruling-124 citation (Basis, item 1).
   - I added `Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>` as the last trailer line, contiguous. Part 14 (`6192c2f3`) carries the same four-line order (Landing-Basis, Co-Authored-By Fable, Claude-Session, Co-Authored-By Opus), and the harness's attribution rule asks for it.
   - `check_landing` check 3 accepts this shape.
2. **Recheck file names** are `-recheck.md` in lowercase, following `main`'s precedent, not the brief's `-RECHECK.md`.
3. **Second-door file names.** Where a unit has a second ordinary door or a second bypass by the same id, I used suffixes: `DOOR-4645-fixture-owner.md`, `MAKER-HAND-fixture-owner.md`, `DOOR-4650-r6-binding.md`, `BYPASS-HAND-r6-binding.md`, `MAKER-4651-r6-binding.md`, `MAKER-4650-cure.md`.
   - The R7 composition door is at `evidence/doors/r16-part1-2026-09-30/R7-COMPOSITION-DOOR-4645.md`, beside the brief's message path.
4. **Backup branches.** I pushed a minimal covering set, not every containing branch, plus `codex/console-session-reads` (Basis, item 4): 19 in all.
5. **Register (vi).** I wrote no entry for #50–#51. I added an italic note after entry 13 disclosing the two fixture accommodations. The note goes beyond the brief's list; it follows the precedent of entry 2's italic note.
6. **18 reports not carried** (listed under The records commit). The brief asked for door reports and maker reports; these are plans, reviews, witnesses and investigations.
7. **Two modules not run.** I did not run `test_tenancy_guard` or `test_suite_integrity`, though carried commits add SQL (0126; #53's `test_damper` cleanup). The brief allows only the two modules I ran. The carried SQL is covered by the R8 GREEN at the exact cut tree, and CI runs the whole suite.
8. **Slips, disclosed; none changed anything.**
   - One command chain contained `cd <WT> && python3 … check_landing.py` against the no-`cd` wall. The checker derives its repository from its own path; I re-ran it by absolute path and the output was identical (`cmp` exit 0).
   - zsh twice misread my syntax: `$PIN:e…` as a modifier, and `=====` as a command expansion. Both commands failed harmlessly and I re-ran them with braces or quotes.
9. **One loose clause in the pushed message:** "the records branch's copies carry their own first-line disclosures, unchanged". It is true of 49 of the 57; the other 8 have no disclosure and needed none. I did not amend it, since that would need a force-push. This is for door 4716.
10. **The transform script is not carried.** The transform disclosure names `copy_all.py`, which lives only under `S/4715/`, as part 14's script was not carried either.

## Could not verify

- **The vitest run's sha.** That the orchestrator's vitest run ran at `0ae84714`: its log names its run directory only, and that worktree is gone. What I established is that this landing's `web/` tree equals `0ae84714`'s (tree `b9aab38b`, lock blob `51c3e4eb`).
- **CI.** CI results were pending at my single read. Linux and Python 3.12 runtime are unmeasured by me.
- **Hold-close by paraphrase.** Absence of hold-close content is established only as far as a marker scan reaches; a paraphrase without markers is not detectable that way.
- **My container's volume.** Its removal relies on `db_util`'s `docker rm -f -v`. The container's absence is verified; the volume was not listed independently.
- **The reports' internal claims.** I read every carried report's verdict line and the sections I quote, not every report whole.
- **Reused ids.** Whether each reused agent id (4645, 4650, 4651, "root") is one agent.
- **0126 elsewhere.** Whether any database outside the tests has applied 0126.
- **Resource and cost figures** named in the reports; no cost figure of my own run is measured by me.

## Closure

- **The landing worktree** stays in place for door 4716: `~/Work/.libration-platform-worktrees/land-l1-2026-09-30`, on `claude/land-l1-r16-units-1-20-2026-09-30` at the pushed head `1fa2dde9`. Its upstream is `origin/claude/land-l1-r16-units-1-20-2026-09-30`, and `status --porcelain --ignored` shows 0 lines.
- **Scratch** is only under `/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4715/` (scripts `scan_branches.py`, `manifest.py`, `copy_all.py`; sources under `src/`; logs; messages; the body).
- **My container is absent:** `spine-intake-test-pg-4715` does not exist and port 10216 is free. The other agents' containers were not touched.
- **W2:** I did not edit it. It is clean on its branch; another actor fast-forwarded it to `ca85a7df` at 07:17:31 IST. C was only read.
- **Walls:** no walled path was opened, and nothing was read from the vault.
