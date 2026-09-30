*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4715 (round 2, the re-cut)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

## Summary

I re-cut L1 as `-r2` and opened pull request 304. Nothing is merged, and I did not wait for CI.

- **Pull request:** 304, https://github.com/librationhq/platform/pull/304. It is OPEN on base `main`; its checks were read once and all were pending.
- **Branch pushed:** `claude/land-l1-r16-units-1-20-2026-09-30-r2`. `ls-remote` reads `6b543c7ea58305cd2c99e4fadb66a323431b48f2`.
- **Head (the records commit):** `6b543c7ea58305cd2c99e4fadb66a323431b48f2`, tree `ef1eda779035d203568ac7e7761f361eaa145bcd`.
- **Product head:** `e4d79d8a5daa98b217a08db7f770296855620d0c`.
- **Tip built on:** `origin/main` = `6192c2f387c141a850ca3008d9726615b879fdcc`, unchanged.
- **C:** `c7aad0fc…` stays the pin for every copy and quotation. All 64 sources I copy or quote are byte-identical at C's HEAD when I started this round, `4f71ecb55546b12d57f4754fc1f90973515126c5`.
  - C's HEAD and its remote moved to `56a20a10` while I worked; `c7aad0fc` is its ancestor (rc 0).
  - Door 4716's report is untracked in C's working tree (no pin). I read it whole from disk; sha256 `bbf97907cb5493ec…`, 384 lines.
- **Backup refs:** none new. The 19 from #303 still stand, and all precede this cut.
- **The old worktree and branch are untouched:** `land-l1-2026-09-30` at `1fa2dde9`, remote branch `claude/land-l1-r16-units-1-20-2026-09-30` at `1fa2dde9`.

**One new defect, which I found after the push and could not cure.** The r2 message keeps #303's sentence "By the plan's §H, CI on this pull request is the first Linux and Python 3.12 run of the cut." It was true for #303 and is false for #304.
- My own raw-API read of `1fa2dde9` at 08:32 IST shows #303's CI already ran that tree on Linux and Python 3.12. All ten runs other than `the door (libration-door)` read `completed|success`, both required checks among them; the door run reads `completed|failure`.
- A cure needs a force-push, which is forbidden. Pushing a third branch would go beyond the one landing branch I am allowed.
- I did not do either. The #304 body corrects the fact and discloses the stale sentence verbatim. **Whether it is recorded as a disclosed imprecision or triggers an r3 is the orchestrator's decision.**

**Revert commands**
- Before a merge, nothing is on `main`; `gh pr close 304` is the orchestrator's act.
- After a `--rebase` merge: `git revert --no-edit <landed #1>^..<landed records commit>` on a new branch, newest first. The per-change paths are in entries 9–13.

## Basis

**What I verified**
- `git -C W2 fetch origin` exited 0. `origin/main` = `6192c2f387c141a850ca3008d9726615b879fdcc`, before the cut and again before the push.
- `gh pr list --state open … length` printed `0`, both times.
- `gh pr view 303` reads `CLOSED head=1fa2dde9… mergedAt=null`.
- The remote stack ref `codex/governed-handoff-root-r3` is at `ca85a7df`. `8e9a12da` is its ancestor (rc 0). Its reflog: `ca85a7df …@{2026-09-30 07:17:35 +0530}: update by push`. That push was not mine.
- **B1:** every clause of the corrected sentence, checked against the carried copies:
  - `R7-COMPOSITION-DOOR-4645.md:7`: "I previously authored the accessibility matrix, so **its substantive claims are excluded from this signature**";
  - `server_document_language…/DOOR-4645.md:7`: "I made the prior accessibility matrix";
  - accessibility `DOOR-HAND.md:3`: "Reviewer: Codex hand, not maker4645";
  - writer-order `DOOR-HAND.md:3`: "Maker4650 built it; root did not edit its production or fixture source".
  - PR-154 on `main` has "covered by the composition door that built none of them" (1 occurrence).
  - PR-157 (3) at `4f71ecb5` has "door 4716, a fresh agent, reviews the whole pushed L1 head including those bytes".
- **A1:** 49 of the 57 sources begin with a first-line disclosure and 8 do not. `copy-report.py` writes a disclosure only when it redacts (its `if parts`).
- **A2:** clock times from my own reflogs.
  - The 18 backup pushes span 07:16:35–07:17:14 IST.
  - `codex/console-session-reads` was pushed at 07:33:58.
  - #303's branch: created 07:14:03, first cherry-pick 07:18:14, last 07:18:19, commit 07:39:48, amend 07:42:04. The remote ref updated at 07:42:45.
- **A3:** as above.
- **A4:** the quotation is verbatim in `exchange/session-prepared-2026-09-25/makers/store-r7-integration-CURE-4650-artifacts/instrument-register-revert-draft.md` at `c7aad0fc` (1 occurrence), and the file is byte-identical at `4f71ecb5`.
- **A5:** I reproduced it myself with reverse patches on a throwaway index over the r2 product tree, the map excluded:
  - `#40, #39, #29, #28, #27, #26, #25, #24` "applies cleanly";
  - with `#51, #50` added, it "STOPS at #50: … packages/spine/tests/test_store_terminal_holds.py";
  - with `#53, #51, #50` first, it "applies cleanly";
  - `#29..#24` alone "STOPS at #28: … web/src/console/ConsoleShell.tsx:909".
- **A6:** the final message names no unpushed sha. It names only the tree `ef1eda77`, which is this commit's own (`grep` of `86f58cad` and `8dd610db` in the message: 0).
- **A9:**
  - §4.6 (3) at `main` reads "a `REQUEST_CHANGES` or `COMMENT` as the door's most recent review is a refusal until a later run approves".
  - PR-157 (4) at `4f71ecb5` reads "a `libration-door` could-not-judge is recorded and does not block, a `libration-door` REFUSAL blocks (ruling 28)".
  - Ruling 89's question (`RULINGS_2026-09-24.md`, line 993) names "the CI door advisory".

**Found wrong**
- The #303 message's §H sentence is stale for #304 (see Summary).
- The coordinator's A2 wording ("after the carry and before the records commit") is right for #303's carry. For this cut all 19 refs precede the carry, and my message says so.

## The backup refs

No new pushes. The 19 of #303 stand, and their table is unchanged from my #303 report: 26 signed shas, 19 branches, every signed sha an ancestor of its remote tip (rc 0), all 52 picks reachable.

Push times, from the remote-tracking refs' reflogs:
- `worker-seams-cleanup` 07:16:35
- `migration-fixture-init` 07:16:37
- `migration-host-docs` 07:16:39
- `sms-help-card` 07:16:41
- `process-export-witness` 07:16:43
- `readability-allowance-retirement` 07:16:45
- `walked-reach-fixture-owner` 07:16:47
- `tripwire-exact-anchor` 07:16:49
- `preflight-pending-word-docket-r2` 07:16:51
- `stopped-beat-watch` 07:16:57
- `stopped-beat-watch-cure-4650` 07:16:59
- `console-session-reads-standalone` 07:17:01
- `preflight-tenant-guard` 07:17:03
- `accessibility-matrix` 07:17:05
- `server-document-language` 07:17:07
- `store-terminal-fence` 07:17:10
- `stranger-replay-stage1` 07:17:12
- `stranger-reviewed-r6-binding` 07:17:14
- `console-session-reads` 07:33:58

All are IST.

## The carry

**The worktree and the two cherry-picks**
- `git -C W2 worktree add -b claude/land-l1-r16-units-1-20-2026-09-30-r2 "~/Work/.libration-platform-worktrees/land-l1-r2-2026-09-30" origin/main` exited 0.
- `cherry-pick -x ac26388c..9ccac87b` exited 0. `cherry-pick -x 0ae84714` exited 0. There were no conflicts.

**Counts and identity**
- `rev-list --count origin/main..HEAD` = 52 before the records commit, 53 after.
- The last `-x` line of each commit equals W2's #1–#51 and #53 in order (`cmp` exit 0). 0 of them are missing from the remote stack ref.
- **Patch-ids:** 52 of 52 equal to the stack's, and 52 of 52 equal to #303's carried commits.
- **Per-commit trees:** 52 of 52 equal to #303's.

**Invariant, archmap, check_source and paths**
- `git diff --quiet 0ae84714 HEAD -- . ':(exclude)exchange' ':(exclude)evidence' ':(exclude)session/HANDOFF_LOG.md'` exited 0.
- `archmap --check` printed "byte-equal to regeneration", exit 0.
- `check_source()` passed: "14 files bound, 6 required ids", exit 0.
- 60 product paths (25 A, 35 M), the same list as #303 (`cmp` exit 0). No sealed and no walled path.
- The 60 product files, with their line counts and sha256/16, are identical to #303's table (same blobs).

## The records commit

**Evidence**
- 58 files, rebuilt by `S/4715/copy_all_r2.py`: `copy_all.py` with only the worktree path changed, a one-line diff.
- `copy-report.py` redacted 0 in each of the 57 reports and 1 address token in #52's message. The transform prefixed 6, 7, 4, 5 and 5 lines.
- **All 58 are byte-equal to #303's committed copies** (same set). So:
  - the source-to-landed table stands as in my #303 report;
  - the five transformed copies' first lines are verbatim as reported there, each naming `c7aad0fc` and the original's sha256;
  - the byte-proof against the sources carries over (57 of 57).

**Register entries 9–13** (`exchange/CHECKER_CHANGES.md`: +56 −0, 261 lines, sha256/16 `d2e867c9fccbd11f`; 60590 → 77909 bytes, `main`'s bytes a prefix)
- They are #303's entries with three bullets changed, all in entries 10 and 13 (the diff against `1fa2dde9` shows exactly those three lines plus the log line).
- Entries 9, 11 and 12, and every other bullet of 10 and 13, are byte-identical to #303's, which my #303 report quoted whole.
- Entries 10 and 13 as committed, verbatim:

## 10 · 2026-09-30 — the pending preflight wording bounded in the console panel scan's explicit pending docket (L1 #29; rulings 64 and 89; PR-35)

- **What changed:** `packages/spine/tests/test_console_panel_sentences.py` — +115 −0 by numstat; the module holds 15 tests on `main` and 16 at this landing's product head (`def test_` counted in each). In ordinary door 4651's words, the change "uses the existing explicit pending-surface queue, labels the wording prepared/unlanded/not ratified, and adds an exact ordered scanner-output bound", and it does not "reduce any old assertion/count or create an unbounded exemption within the existing scanner's domain". No line of the module is removed.
- **Why:** the late_disposition_preflight unit (L1 #24–#28) adds a console panel whose words are prepared and not ratified. The maker's account records the unchanged module red before the edit, 15 tests with 2 failures naming the new undocketed surface and its first unratified phrase (`evidence/makers/pending_preflight_word_docket-2026-09-30/MAKER-HAND.md`). PR-35 is the presumed ruling the doors read.
- **Commits:** the root hand (Codex) made `43456879` on `ae19132e` (backup ref `codex/preflight-pending-word-docket-r2`, pushed at this landing). It is carried as L1 #29 (stack `7874319c`); its sha on `main` is found by its `cherry picked from commit 7874319c…` line.
- **The doors:** ordinary door 4651: "SAFE for the bounded PR-35 guard-only delta at 4345687966cc149979484ee284f62b080d3c0cf8, based on ae19132e9342c684167a677b56b9b5387204d11e." — `evidence/doors/pending_preflight_word_docket-2026-09-30/DOOR-4651.md`. Bypass door 4645: "SAFE for the bounded instrument delta at `4345687966cc149979484ee284f62b080d3c0cf8`", and "Nothing is skipped or expected-failed." — `evidence/doors/pending_preflight_word_docket-2026-09-30/BYPASS-4645.md`.
- **Revert:** not #29 alone. Door 4651: "Reverting this guard commit alone while preflight remains restores the meaningful undocketed RED. Coordinated reviewed removal of the preflight surface and matching docket may restore an earlier state." The coordinated revert reverses, after review, the landed #40 and #39 first, then #29, #28, #27, #26, #25 and #24, and regenerates the map (`python3 tools/archmap.py > ARCHITECTURE_MAP.md`) rather than reverting its hunk. Applied as reverse patches to this landing's product tree on a throwaway index, the map excluded, that order applies cleanly; without #40 and #39 first it stops at #28 on `web/src/console/ConsoleShell.tsx` (maker 4715's measurement, reproducing landing door 4716's A5). #50–#51 need not be reverted; if they are, #53 must be reverted before them (#50's reverse patch stops on `packages/spine/tests/test_store_terminal_holds.py`, which #53 amended). The revert itself has not been run.
- **Digest:** the next digest after the landing.

## 13 · 2026-09-30 — the oracle's db-apply gate seeds its second tenant's card in that tenant's context, and the migration corpus's ALWAYS anchor moves 62 → 67 (L1 #53; door 4708's B2; rulings 64 and 89)

- **What changed:**
  - `db/apply_harness.py`, the oracle's `db-apply` gate, one line: the existing positive seed `INSERT INTO spine.cards (tenant_id) VALUES ('{T2}') RETURNING card_id;` now runs with `tenant=T2`. The cross-tenant audience insert after it is unchanged and still `expect_fail=True`.
  - `packages/spine/tests/test_migrations.py` (+16 −4): the `ENABLE ALWAYS TRIGGER` anchor's expected count 62 → 67, the `_WEAKENING` note re-measured, and a dated "RE-MEASURED 2026-09-28 (PR48)" paragraph added to the docstring, the earlier dated measurements kept.
  - `packages/spine/tests/test_damper.py` (+9 −1): `setUp` deletes `spine.cards` one tenant at a time under that tenant's `app.tenant_id`, restoring `T` in a `finally`, where it deleted every card at once.
  - The same commit amends the new migration 0126 in place (+20 −24) and adds two methods to `test_store_terminal_holds.py` (+93); those are product and added coverage, not checker changes.
- **Why:** R7 (`dedb9b23`) was RED on the full oracle, stored-hold validation requiring the current tenant context (investigator 4705's plan, §C) and `db-apply` failing. #53 is the cure, and the recorded oracle at `0ae84714` is GREEN (`exchange/session-prepared-2026-09-25/reviewed-local-integration-r8-oracle.log`: "== RESULT: GREEN ✅ ==").
- **Commits:** maker 4650 made `0ae84714` on `dedb9b23`; the stack commit is the same sha, carried as L1 #53, found on `main` by its `cherry picked from commit 0ae84714…` line. The maker's first making, `65ca7236`, carried an inherited machine-account attribution and is not the release (the maker's attribution correction, in its register draft, named under Revert).
- **The doors:** ordinary door 4645: "SAFE for the bounded R7 integration cure at `0ae8471493caf1601b450aa4cb9a6fc67549a374`" — `evidence/doors/stored_hold_integration_compatibility-2026-09-30/DOOR-4645.md`. The root's bypass, "**Bounded SAFE** as the distinct bypass for this candidate and its narrow instrument changes", which measured: "dbapply executable AST differs only tenant=T2 on the existing positive seed; migration guard executable AST differs only expected62→67 after stripping docstrings. All scanner patterns, allowlist and existing negative FK assertions are preserved." Three altered scratch copies of 0126 each tripped exactly one guard — `…/BYPASS-HAND.md`. That bypass also says "Ordinary non-builder judgment, prepared register/revert entry and fresh unchanged full integration oracle remain required."; this is the register entry. The maker's account: `evidence/makers/stored_hold_integration_compatibility-2026-09-30/MAKER-4650.md`.
- **Revert:** `git revert` of the landed #53. The maker's register draft (`exchange/session-prepared-2026-09-25/makers/store-r7-integration-CURE-4650-artifacts/instrument-register-revert-draft.md` on the records branch `claude/checkpoint-continuation-20260923` at commit `c7aad0fc922752e78d5b1639df7fa1e2fe44ebb9`; not carried): it "restores the exact prior five paths without rewriting history. That reintroduces known scanner/count/fixture/FK-name defects; it is not a claim that R7 becomes green." The root's bypass: "Revert or omission restores explicitly RED R7". No live rollback SQL is authorized; whether any database outside the tests has applied 0126 is not established from the bytes (investigator 4705's plan, §F).
- **Digest:** the next digest after the landing.

*Note, same landing: the stored terminal holds unit (L1 #50–#51; ordinary door 4645 SAFE at `95f65585`, the root's bypass SAFE) changes two existing test modules as fixture accommodations and is NOT entered as a checker change. `packages/spine/tests/test_lifecycle.py` (+17 −12) keeps its rail-guard assertion, now inside a rollback-only transaction. `packages/spine/tests/test_terminal_organ.py` (+27 −6) builds two cards with the overlay engaged, and asserts the guard's own reading in a rollback-only block. Its bypass names no instrument or guard change: "Bounded SAFE as the distinct bypass of this stored-hold fence and its corrected refusal contract." If the landing door reads it otherwise, it says so.*

**The log line** (`session/HANDOFF_LOG.md`: +2 −0, 1524 lines, sha256/16 `387da315effaca75`; 124698 → 124939 bytes, `main`'s bytes a prefix). The time was read from `TZ=Asia/Kolkata date` → "2026-09-30 08:29 IST":
`## 2026-09-30 08:29 IST — landing: r16 units 1–20 (#1–#51, #53 of codex/governed-handoff-root-r3); twenty unit doors and the R7 composition door under evidence/; register entries 9–13; no ledger row moves — cut from main 6192c2f3`

## The doored-bytes manifest

- Regenerated by `S/4715/manifest_r2.py` (`manifest.py` with only the worktree path changed) against the product head `e4d79d8a`.
- Its text is **byte-identical to #303's** (`cmp` exit 0). The rows name maker commits and blobs, not the landing sha.
- "files=60 identical=55 main=0 multi=4 generated=1 unexplained=0 sum=60"; "picks=52 carried=52 unmapped_picks=[]"; "per-commit hunk mismatches outside the map: 0".
- The counts sum to 60, the number of product files changed.
- The full text is in the message, unchanged from #303's.

## Checks

**check_landing, first-made commit** (`python3 -B <WT-r2>/evals/check_landing.py --base origin/main --head HEAD`, by absolute path, no `cd`)
- Exit 0: "53 commit(s) 120 path(s)", five ✓, "✓ all five checks clean".
- Its figures were parsed by script into the checker sentence: 53, 120, 32/17, 37230, 120.

**check_landing, final commit; the push was gated on exit 0 plus the clean line.** Output:

```
check_landing exit=0
check_landing: base origin/main  head HEAD  53 commit(s)  120 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 53 commit(s), parsed by `git interpret-trailers --parse`
• digests: ✓ 32 claim(s) added, 17 checkable against the tree
• person-data: ✓ clean over 37230 added line(s) in 120 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean
 * [new branch]        claude/land-l1-r16-units-1-20-2026-09-30-r2 -> claude/land-l1-r16-units-1-20-2026-09-30-r2
push exit=0
```

**The rest**
- `check_landing --message` on the first message exited 0 and printed the basis. The trailers parse as `Landing-Basis`, `Co-Authored-By`, `Claude-Session`, `Co-Authored-By`.
- **Paths:** `git diff --name-only origin/main..HEAD` → 60 product, 33 `evidence/doors`, 25 `evidence/makers`, `exchange/CHECKER_CHANGES.md`, `session/HANDOFF_LOG.md` = 120. No sealed or walled path.
- **Byte-prefixes (`startswith`):** `CHECKER_CHANGES.md` True (60590 → 77909); `HANDOFF_LOG.md` True (124698 → 124939).
- **Person-data guard** over the 60 records paths' added text: 29430 lines, 0 flagged, 0 account-name occurrences. 32 digest-claim-shaped lines remain, which check 4 passes.
- **Tests:** `SPINE_TEST_WORKER=4715 python3 -B -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii`, run from the r2 root via `os.chdir` in Python → "Ran 27 tests in 25.117s", "OK", exit 0. Before and after, my container and port were absent and free.
- **archmap** at the head: "byte-equal to regeneration", exit 0.
- **A6's recorded versions** are unchanged from my #303 report: Python 3.14.3, node v26.0.0, npm 11.12.1; CI pins Python "3.12", Node "22", the pip pins.
- **PR checks, read once:** `gh pr checks 304` exit 8. Nine runs pending: vitest, shards 1–6, "the deterministic checker", "the door (libration-door)". `success-condition` was not yet listed.

## The message and the body

**The records commit's message, verbatim** (`git log -1 --format=%B 6b543c7e`; equal to my final draft, `cmp` exit 0). The 60 manifest rows are byte-identical to #303's message and to my #303 report; they are included here whole.

```
land: r16 units 1–20 — worker seams through the stored-hold compatibility cure (rulings 89, 122)

L1, the first product landing of the candidate, after records part 14 put the founder's rulings 122–149 on main (ruling 122: the candidate lands on green under ruling 89, in dependency order; investigator 4705's landing plan as door 4708's cures amended it, PR-149 and PR-154). Commits #1–#51 and #53 of codex/governed-handoff-root-r3 (#n counted over git rev-list --reverse ac26388c..8e9a12da; the candidate's pushed backup branch has since moved — its remote-tracking ref records an update by push at 07:17:35 IST, not by this landing — to ca85a7df, which contains 8e9a12da) are cherry-picked with -x onto main at 6192c2f3: 52 commits, no conflict; each carried commit's last `cherry picked from commit` line names its stack sha, 52 of 52 contained in origin/codex/governed-handoff-root-r3. The landed product tree is the cut 0ae84714's exactly outside exchange/, evidence/ and session/HANDOFF_LOG.md (git diff --quiet 0ae84714 HEAD with those three excluded: exit 0). 60 product paths (git diff --name-only origin/main..HEAD before this commit: 15 product source, 29 tests, 8 web, 3 tools, 3 docs, 1 migration — 0126 — and the derived map; 25 added, 35 modified); no sealed path, no walled path; tools/archmap.py --check exit 0; tools/stranger.py's check_source() PASS, 14 files bound. #52 (dedb9b23, R7's integration record, whose only change is two lines of session/HANDOFF_LOG.md reading "unpublished fixed-base integration only; no landing/status change") is not carried (PR-149 (7)); its message is kept at evidence/makers/r16-part1-2026-09-30/R7-INTEGRATION-MESSAGE.md. This is L1's second cut: pull request 303 (refs/pull/303/head = 1fa2dde9) carried the same 52 commits, and each carried commit here has the same tree and the same `git patch-id --stable` as its counterpart there; landing door 4716 refused #303's records message on one sentence (its B1), and #303 was closed unmerged. That sentence is corrected below, with the door's advisories A1–A6 and A9; the evidence copies, the manifest and the log line are unchanged but for the log line's time, and register entries 10 and 13 carry A5's and A4's corrections. Door 4716's report is carried by the next records part.

The twenty units of exchange/session-prepared-2026-09-25/local-integration-inventory-r16.json (the records branch claude/checkpoint-continuation-20260923, read at c7aad0fc), with makers, doors and door-signed shas as the plan's §B names them, each verdict re-read in its report: worker_cleanup #1–2 (maker 4633; door 4634 SAFE, 989a8d42); fixture_init #3–4 (maker 4646; door 4649 SAFE at 37b4be3a, witness 891cf747); migration_host_docs #5 (maker 4635; door 4636 SAFE at c94da155); sms_help #6–9 (maker 4637; door 4638 SAFE at 4aca8539 and, appended, at 8ea5a6f8); process_export #10–12 (maker 4639; door 4641 SAFE, dbbe5a29); outage_surface #13–15 (maker 4640; door 4642 SAFE at 6fffab7b); walked_reach #16–20 (maker 4643 and the root's fixture-owner change; door 4645 SAFE at 25dc69f7 and at 3314aa48); tripwire_anchor #21–22 (maker 4647; door 4636 SAFE at 82dce495, committed-red df20d00c); readability_allowance #23 (the root; door 4650 SAFE at 5a89646f; bypass 4644 SAFE); late_disposition_preflight #24–28 (maker 4644; door 4645 REFUSED at cb37bcd2, re-check SAFE at ae19132e); pending_preflight_word_docket #29 (the root; door 4651 SAFE at 43456879; bypass 4645 SAFE); fictional_stopped_beat_observer #30–37 (maker 4650; door 4651 REFUSED at e956e6be, re-check SAFE at 1296b7a7; bypass 4645 SAFE); observed_console_session_reads #38–39 (maker 4644; door 4650 SAFE at the standalone b2abf8b4, its appended section covering the picked chain ae19132e→10c831b2); direct_preflight_tenant_guard #40 (maker 4650; door 4651 SAFE, ae19132e→67b51cf5); accessibility_matrix #41 (maker 4645; the Codex root's door SAFE at 7eb61363); server_document_language #42 (the root; door 4645 SAFE at f72717b4); writer_order_prerequisite #43–44 (maker 4650; the Codex root's door SAFE at 4189f050); bounded_stranger_stage1 #45–49 (maker 4651; door 4645 REFUSED at 3a1c4021, re-check SAFE at cc50e961; door 4650 SAFE at 543f302c; the root's bypass on both); stored_terminal_holds #50–51 (maker 4650; door 4645 SAFE at 95f65585; the root's bypass SAFE); stored_hold_integration_compatibility #53 (maker 4650; door 4645 SAFE and the root's bypass bounded SAFE, both at 0ae84714, the cut itself). The R7 composition door 4645 signed SAFE at dedb9b23. #41 and #43–44 have, as their unit review, the Codex root's review by an agent that built none of them, which meets ruling 89's letter; the copies say so in their own words (accessibility_matrix's DOOR-HAND.md: "Reviewer: Codex hand, not maker4645"; writer_order_prerequisite's DOOR-HAND.md: "Maker4650 built it; root did not edit its production or fixture source"). The R7 composition door 4645 is #41's own maker and does not cover #41: "I previously authored the accessibility matrix, so **its substantive claims are excluded from this signature**" (evidence/doors/r16-part1-2026-09-30/R7-COMPOSITION-DOOR-4645.md, line 7); PR-154's words on this point ("covered by the composition door that built none of them") are wrong and are not relied on here. The landing door on this head reads their bytes afresh as part of its mandate (PR-157 (3)).

Evidence, 58 new files. 57 reports are copied through copy-report.py as it stands at c7aad0fc, each unit's ordinary door, its re-check where the first verdict was REFUSED, its bypass where one exists and its maker's account, under evidence/doors/<unit>-2026-09-30/ and evidence/makers/<unit>-2026-09-30/, and the R7 composition door at evidence/doors/r16-part1-2026-09-30/R7-COMPOSITION-DOOR-4645.md; copy-report.py found nothing further to redact in them: 49 of the 57 sources carry a first-line disclosure of an earlier redaction, kept unchanged, and the other 8 are byte-equal, unredacted copies, for which copy-report.py writes none. #52's message is the 58th; copy-report.py redacted its one address-shaped token. Five copies are transformed and say so in their first line (door 4708's A4, PR-154): walked_reach's DOOR-4645.md (4 lines) and MAKER-4643.md (5), outage_surface's MAKER-4640.md (7), fixture_init's INVESTIGATE-4646.md (6) and tripwire_anchor's MAKER-4647.md (5) — after copy-report.py, 27 lines of the shape `<64 hex digits>  <path>` are prefixed with `[sha256 line, transformed at landing] ` by script, and each first line names the original's path, branch, commit and sha256. With that first paragraph and the prefixes removed each of the five is byte-equal to its original, and the other 52 copies are byte-equal to theirs. Not carried, 18 files: the units' plans and design reviews, the parent's browser and visual witnesses, the walked-reach records reviews and proposal (their subject is held, ruling 124), sms_help's public investigation, #53's plan and investigation, and a byte-prefix duplicate of the stored-holds bypass. The repository's person-data guard over every line of the 58 copies and of the appended text: 0 flagged.

The cut's recorded oracle: exchange/session-prepared-2026-09-25/reviewed-local-integration-r8-oracle.log reads "Exact source 0ae8471493caf1601b450aa4cb9a6fc67549a374" and "== RESULT: GREEN ✅ ==", and its closure record reads oracle_exit 0, source_clean true, finished 2026-09-28T07:47:12Z; it is the integrating Codex hand's record, not a door's. Vitest at 0ae84714 is the orchestrator's run on a dependency tree copied from another worktree with the same lock sha256 (exchange/session-prepared-2026-09-25/web-0ae84714-20260930/): "Test Files  11 passed (11)", "Tests  348 passed (348)", and the build "✓ built in 411ms". That log names its run directory, not a sha, and the run's worktree is gone; this landing's web/ tree is 0ae84714's (tree b9aab38b). By the plan's §H, CI on this pull request is the first Linux and Python 3.12 run of the cut.

Register entries 9–13 are appended to exchange/CHECKER_CHANGES.md, main's bytes a byte-prefix: 9 the readability allowance retired (#23); 10 the pending preflight word docket (#29); 11 the stopped-beat observer (#30–#37); 12 the stranger stage-1 replay and its binding (#45–#49; the prepared draft, corrected to the bytes); 13 the db-apply gate's seed context, the ALWAYS anchor and the damper cleanup (#53; door 4708's B2). The stored-holds unit (#50–#51) gets no entry: its bypass names no instrument or guard change; its fixture accommodations in two existing test modules are disclosed in a note after entry 13. No ledger row moves: exchange/CAPABILITY_LEDGER.md is untouched and the walked-reach RED→AMBER hold stands (ruling 124; PR-149 (4)). session/HANDOFF_LOG.md gains one entry line after a blank line.

Backup refs, pushed from the product checkout's object store before this cut (door 4708's A1, PR-154; ruling 122 allows backups on non-main refs): 18 at 07:16:35–07:17:14 IST, before #303's first cherry-pick at 07:18:14, and codex/console-session-reads at 07:33:58, after #303's carry and before its records commit at 07:39:48 (the times from the remote-tracking refs' and #303's branch's reflogs), so that every door-signed maker tip above and every inventory pick the manifest below names is on a remote ref: codex/worker-seams-cleanup, codex/migration-fixture-init, codex/migration-host-docs, codex/sms-help-card, codex/process-export-witness, codex/readability-allowance-retirement, codex/walked-reach-fixture-owner, codex/tripwire-exact-anchor, codex/preflight-pending-word-docket-r2, codex/stopped-beat-watch, codex/stopped-beat-watch-cure-4650, codex/console-session-reads-standalone, codex/console-session-reads, codex/preflight-tenant-guard, codex/accessibility-matrix, codex/server-document-language, codex/store-terminal-fence, codex/stranger-replay-stage1, codex/stranger-reviewed-r6-binding.

The carried commits keep their makers' trailers — each `Landing-Basis` there is the maker's own dated declaration at the time it was made (all 52 say `unattended`, most say pending), and each `-x` line names the candidate's sha; this landing's own basis and review are on this records commit. (Counted with git interpret-trailers --parse: 52 of 52 declare unattended; 35 of the 52 declarations carry the word pending.) Merged by --rebase, as the last ten product landings were, where exchange/THE_HANDOFF.md §4.6 and scripts/land.sh say --squash (PR-149 (5)), so that each carried commit keeps its own trailers and -x line; the landed shas are assigned by the rebase merge. Two statements depend on how the merge is made, and both are disclosed: "Merged by --rebase" holds only if the live turn merges with --rebase (a --squash would fold away the -x lines); and §4.6 (3)'s letter reads a libration-door COMMENT as a refusal, while this landing's merge conditions (PR-157 (4), in exchange/PRESUMED_RULINGS.md on the records branch claude/checkpoint-continuation-20260923 at 4f71ecb5) rest on ruling 28, under which a could-not-judge is recorded and does not block, and on ruling 89, in which the CI door is advisory — that divergence is disclosed here as the --squash one is.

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

The landing checker over this cut (evals/check_landing.py --base origin/main --head HEAD): check_landing: ✓ all five checks clean — exit 0 over the records commit as first made, whose tree is ef1eda779035d203568ac7e7761f361eaa145bcd, this commit's own tree (53 commits, 120 paths; 32 digest claims added, 17 checkable and matching, 15 naming no path at head; person-data clean over 37230 added lines in 120 files); it ran again, exit 0, over the amended commit that carries this sentence, before the push, which was gated on that exit status.

Landing-Basis: founder 2026-09-30 · ruling 122 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), ruling 124 (the same file), rulings 89 64 (exchange/RULINGS_2026-09-24.md) · the review: landing door 4716 (dispatched by the orchestrator on this pushed cut; its report is carried by the next records part)
Co-Authored-By: Claude Fable 5.1 <[an address-shaped token the person-data guard refuses, redacted]>
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>
```

**The pull-request body, verbatim** (file `S/4715/pr-body-r2.md`):

```
L1's second cut. Pull request 303 (`refs/pull/303/head` = `1fa2dde9`) carried the same 52 commits; landing door 4716 refused its records message on one sentence (B1), and it was closed unmerged. Here each carried commit has the same tree and the same `git patch-id --stable` as its counterpart on #303. The records commit is rebuilt with B1 corrected and with the door's advisories A1–A6 and A9 folded in; the commit message lists each correction.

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

The R7 composition door 4645 signed SAFE at `dedb9b23`. **Independence for #41 and #43–44:** their unit review is the Codex root's, by an agent that built none of them, which meets ruling 89's letter (the copies say so in their own words: "Reviewer: Codex hand, not maker4645"; "Maker4650 built it; root did not edit its production or fixture source"). The R7 composition door 4645 is #41's own maker and does not cover #41: "I previously authored the accessibility matrix, so **its substantive claims are excluded from this signature**" (`evidence/doors/r16-part1-2026-09-30/R7-COMPOSITION-DOOR-4645.md`, line 7). The landing door on this head reads their bytes afresh (PR-157 (3)).

Every door-signed maker tip and every inventory pick is on a pushed non-main backup ref (19 `codex/*` refs, named in the commit message; door 4708's A1). 18 were pushed at 07:16:35–07:17:14 IST, before #303's carry; `codex/console-session-reads` was pushed at 07:33:58, after #303's carry and before its records commit. All 19 precede this cut.

**The cut and the base:** cut `0ae8471493caf1601b450aa4cb9a6fc67549a374`; base `6192c2f387c141a850ca3008d9726615b879fdcc`; product head `e4d79d8a5daa98b217a08db7f770296855620d0c`; head `6b543c7ea58305cd2c99e4fadb66a323431b48f2`, tree `ef1eda77`. 53 commits: 52 carried and the records commit. 120 paths: 60 product, 58 evidence, `exchange/CHECKER_CHANGES.md`, `session/HANDOFF_LOG.md`.

**Green at the cut, as recorded:** `exchange/session-prepared-2026-09-25/reviewed-local-integration-r8-oracle.log` reads "Exact source 0ae8471493caf1601b450aa4cb9a6fc67549a374" and "== RESULT: GREEN ✅ ==" (closure: oracle_exit 0, finished 2026-09-28T07:47:12Z), the integrating Codex hand's record. Vitest at `0ae84714`, the orchestrator's run on a copied dependency tree with the same lock sha256 (`exchange/session-prepared-2026-09-25/web-0ae84714-20260930/`): "Test Files  11 passed (11)", "Tests  348 passed (348)", build "✓ built in 411ms". That log names its run directory, not a sha; this landing's `web/` tree is `0ae84714`'s. #303's CI was the first Linux and Python 3.12 run of the cut's product tree. At `1fa2dde9` all ten runs other than `the door (libration-door)` read `completed|success`, both required checks among them, and the door run reads `completed|failure` (read by the raw API at 08:32 IST). This pull request's CI runs the same product tree again.

**One sentence in this head's commit message is stale.** The maker found it after the push and before opening this pull request. The sentence: "By the plan's §H, CI on this pull request is the first Linux and Python 3.12 run of the cut." It was true for #303 and is false here, since #303's CI (above) was that first run. The message cannot be amended without a force-push. Whether to record it as a disclosed imprecision or to re-cut is the orchestrator's decision.

**Register:** entries 9–13 appended to `exchange/CHECKER_CHANGES.md` (main's bytes a byte-prefix): 9 readability allowance retired (#23); 10 pending preflight word docket (#29); 11 stopped-beat observer (#30–#37); 12 stranger stage-1 replay and binding (#45–#49); 13 the db-apply gate's seed context, the ALWAYS anchor 62→67 and the damper cleanup (#53; door 4708's B2). The stored-holds unit (#50–#51) has no entry: its bypass names no instrument or guard change, and a note after entry 13 discloses its fixture accommodations in two existing test modules. No ledger row moves.

**Transformed copies, disclosed:** five evidence copies carry `<sha256>  <path>` lines that the deterministic checker's check 4 would read as claims about this tree: walked_reach `DOOR-4645.md` and `MAKER-4643.md`, outage_surface `MAKER-4640.md`, fixture_init `INVESTIGATE-4646.md` and tripwire_anchor `MAKER-4647.md`. After `copy-report.py`, a script prefixed 27 such lines with `[sha256 line, transformed at landing] `. Each copy's first line names the transform, its count, and the original's path, branch (`claude/checkpoint-continuation-20260923`), commit (`c7aad0fc`) and sha256. With that paragraph and the prefixes removed, each is byte-equal to its original.

**Checks before the push:** `evals/check_landing.py --base origin/main --head HEAD` → "✓ all five checks clean", exit 0, over 53 commits and 120 paths, run on the records commit as first made and again on the amended one (the same tree, `ef1eda77`); the push was gated on that exit status. `tools/archmap.py --check` exit 0. `check_source()` PASS (14 files). `test_fictional_register` + `test_pii` (worker 4715): 27 tests OK. Person-data guard over the 58 copies and the appended text: 0 flagged. The doored-bytes manifest (in the records commit's message) finds 55 identical, 4 multi-pick with each pick's hunk lines byte-identical, 1 generated; 60 in total.

**Basis:** `Landing-Basis: founder 2026-09-30 · ruling 122 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), ruling 124 (the same file), rulings 89 64 (exchange/RULINGS_2026-09-24.md) · the review: landing door 4716 (dispatched by the orchestrator on this pushed cut; its report is carried by the next records part)`

**Merge conditions, stated in advance (door 4708's A7):** Merges when the two required checks `success-condition (the oracle)` and `the deterministic checker` are completed/success, landing door 4716 has signed SAFE on this head, and the merge is made by the orchestrator's live turn with `--rebase`; a `libration-door` verdict of could-not-judge is recorded and does not block (ruling 28); a `libration-door` REFUSAL blocks. This pull request is not to be merged by anyone else.

Merged by `--rebase`, as the last ten product landings were, where `exchange/THE_HANDOFF.md` §4.6 and `scripts/land.sh` say `--squash` (PR-149 (5)), so each carried commit keeps its own trailers and `-x` line. Two statements depend on how the merge is made:
- "Merged by `--rebase`" holds only if the live turn merges with `--rebase`.
- §4.6 (3)'s letter reads a `libration-door` COMMENT as a refusal. This landing's merge conditions (PR-157 (4)) rest instead on ruling 28 (a could-not-judge is recorded and does not block) and on ruling 89 (the CI door is advisory).

That divergence is disclosed here as the `--squash` one is.

The merge is an act of the orchestrator's live turn after landing door 4716 has signed SAFE on this head (re-check) and CI is green; this pull request is not to be merged by anyone else.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

## What changed from #303

**In the records commit's message** (every other sentence, the subject, the manifest and the trailers are byte-identical)

1. **A3.**
   - Old: "(#n counted over git rev-list --reverse ac26388c..8e9a12da; that branch is the candidate's pushed backup at 8e9a12da)"
   - New: "(#n counted over git rev-list --reverse ac26388c..8e9a12da; the candidate's pushed backup branch has since moved — its remote-tracking ref records an update by push at 07:17:35 IST, not by this landing — to ca85a7df, which contains 8e9a12da)"
2. **Re-cut disclosure** (added at the end of the first account paragraph; no old counterpart).
   - New: "This is L1's second cut: pull request 303 (refs/pull/303/head = 1fa2dde9) carried the same 52 commits, and each carried commit here has the same tree and the same `git patch-id --stable` as its counterpart there; landing door 4716 refused #303's records message on one sentence (its B1), and #303 was closed unmerged. That sentence is corrected below, with the door's advisories A1–A6 and A9; the evidence copies, the manifest and the log line are unchanged but for the log line's time, and register entries 10 and 13 carry A5's and A4's corrections. Door 4716's report is carried by the next records part."
3. **B1.**
   - Old: "Weaker coverage, recorded as PR-154 left door 4708's A3: #41 and #43–44 have only the integrating root's unit review, and the R7 composition door, which built neither, covers them."
   - New: "#41 and #43–44 have, as their unit review, the Codex root's review by an agent that built none of them, which meets ruling 89's letter; the copies say so in their own words (accessibility_matrix's DOOR-HAND.md: "Reviewer: Codex hand, not maker4645"; writer_order_prerequisite's DOOR-HAND.md: "Maker4650 built it; root did not edit its production or fixture source"). The R7 composition door 4645 is #41's own maker and does not cover #41: "I previously authored the accessibility matrix, so **its substantive claims are excluded from this signature**" (evidence/doors/r16-part1-2026-09-30/R7-COMPOSITION-DOOR-4645.md, line 7); PR-154's words on this point ("covered by the composition door that built none of them") are wrong and are not relied on here. The landing door on this head reads their bytes afresh as part of its mandate (PR-157 (3))."
4. **A1.**
   - Old: "copy-report.py found nothing further to redact in them (the records branch's copies carry their own first-line disclosures, unchanged)."
   - New: "copy-report.py found nothing further to redact in them: 49 of the 57 sources carry a first-line disclosure of an earlier redaction, kept unchanged, and the other 8 are byte-equal, unredacted copies, for which copy-report.py writes none."
5. **A2.**
   - Old: "Backup refs, pushed before the cut from the product checkout's object store (door 4708's A1, PR-154; ruling 122 allows backups on non-main refs), so that"
   - New: "Backup refs, pushed from the product checkout's object store before this cut (door 4708's A1, PR-154; ruling 122 allows backups on non-main refs): 18 at 07:16:35–07:17:14 IST, before #303's first cherry-pick at 07:18:14, and codex/console-session-reads at 07:33:58, after #303's carry and before its records commit at 07:39:48 (the times from the remote-tracking refs' and #303's branch's reflogs), so that"
6. **A9** (added after "…the landed shas are assigned by the rebase merge."; no old counterpart).
   - New: "Two statements depend on how the merge is made, and both are disclosed: "Merged by --rebase" holds only if the live turn merges with --rebase (a --squash would fold away the -x lines); and §4.6 (3)'s letter reads a libration-door COMMENT as a refusal, while this landing's merge conditions (PR-157 (4), in exchange/PRESUMED_RULINGS.md on the records branch claude/checkpoint-continuation-20260923 at 4f71ecb5) rest on ruling 28, under which a could-not-judge is recorded and does not block, and on ruling 89, in which the CI door is advisory — that divergence is disclosed here as the --squash one is."
7. **A6.**
   - Old: "…— exit 0 over 6192c2f3..86f58cad, the commit as first made (53 commits, 120 paths; 32 digest claims added, 17 checkable and matching, 15 naming no path at head; person-data clean over 37230 added lines in 120 files); it ran again, …"
   - New: "…— exit 0 over the records commit as first made, whose tree is ef1eda779035d203568ac7e7761f361eaa145bcd, this commit's own tree (53 commits, 120 paths; 32 digest claims added, 17 checkable and matching, 15 naming no path at head; person-data clean over 37230 added lines in 120 files); it ran again, …"
8. **Not changed, and now stale** (found after the push, see Summary): "By the plan's §H, CI on this pull request is the first Linux and Python 3.12 run of the cut."

**In `exchange/CHECKER_CHANGES.md`** (three lines; the full new text is under The records commit)
1. **Entry 10, Revert (A5).**
   - Old: "The coordinated revert reverses the landed #29 and the landed preflight commits #24–#28, newest first, after review, together with every later landed commit that touches the same files (at this landing: #39 on `web/src/console/ConsoleShell.tsx`, #40 on `packages/spine/console/disposition_read.py`, #50–#51 on `packages/spine/api/console_api.py`); it has not been run."
   - New: the entry 10 Revert text quoted under The records commit, from "The coordinated revert reverses, after review, the landed #40 and #39 first…" to "…The revert itself has not been run."
2. **Entry 13, Commits (A4).**
   - Old: "(the maker's attribution correction, in its register draft)."
   - New: "(the maker's attribution correction, in its register draft, named under Revert)."
3. **Entry 13, Revert (A4).**
   - Old: "The maker's draft: it "restores…"
   - New: "The maker's register draft (`exchange/session-prepared-2026-09-25/makers/store-r7-integration-CURE-4650-artifacts/instrument-register-revert-draft.md` on the records branch `claude/checkpoint-continuation-20260923` at commit `c7aad0fc922752e78d5b1639df7fa1e2fe44ebb9`; not carried): it "restores…"

**In `session/HANDOFF_LOG.md`**
- Old: "## 2026-09-30 07:36 IST — landing: …"
- New: "## 2026-09-30 08:29 IST — landing: …" (the rest of the line is identical)

**In the pull-request body**
1. **Added opening paragraph:** "L1's second cut. Pull request 303 … the commit message lists each correction."
2. **Replaced** "The R7 composition door 4645 signed SAFE at `dedb9b23`. Every door-signed maker tip and every inventory pick is on a pushed non-main backup ref (19 `codex/*` refs, named in the commit message; door 4708's A1)." with:
   - the same first sentence;
   - the **Independence for #41 and #43–44** sentences (B1);
   - the backup sentence plus "18 were pushed at 07:16:35–07:17:14 IST, before #303's carry; `codex/console-session-reads` was pushed at 07:33:58, after #303's carry and before its records commit. All 19 precede this cut." (A2)
3. **Cut and base:** added the product head `e4d79d8a…` and the head `6b543c7e…`, tree `ef1eda77`.
4. **Checks:** "run on the first-made commit and again on the amended one" became "run on the records commit as first made and again on the amended one (the same tree, `ef1eda77`)" (A6).
5. **Merge paragraph:** the A9 disclosure added, and the new sentence "The merge is an act of the orchestrator's live turn after landing door 4716 has signed SAFE on this head (re-check) and CI is green; this pull request is not to be merged by anyone else."
6. **The CI sentence:** "By the plan's §H, this pull request's CI is the first Linux and Python 3.12 run of the cut." was replaced with #303's measured CI and the disclosure of the stale message sentence.

**Not changed:**
- the 58 evidence copies (byte-equal to #303's);
- entries 9, 11 and 12, and the other bullets of 10 and 13;
- the manifest, the subject and the trailers.

## What I did not do, and where I departed from this brief

**Not done, as the brief requires**
- No merge, no wait, no poll.
- No push to `main`, no force-push.
- No touch of #303's branch or worktree.
- No new backup push. No sealed file. No edit to W2's or C's trees.

**Departures**
1. **The stale §H sentence** is left in the pushed message. It cannot be amended without a force-push. I corrected it in the body and flagged the decision to the orchestrator; I did not push an r3.
2. **An added re-cut disclosure sentence** in the message (What changed, message item 2). The coordinator listed only corrections; I judged a record that is silent about #303 would mislead.
3. **Entry 10's revert** also names the map regeneration, beyond A5's wording. #25 touches the map, and entries 11 and 12 already direct regeneration.
4. **Door 4716's report is at no commit.** I read it from C's untracked working tree; it was not at C's pin as the coordinator's message said. The message says it "is carried by the next records part".
5. **I did not run `test_tenancy_guard` or `test_suite_integrity`**, as for #303. The brief allows only two modules; the carried SQL is covered by the R8 GREEN at the cut and by #303's green CI on the same product tree.
6. **Slips this round:** none that ran; no `cd` in any chain.

## Could not verify

- **The vitest run's sha:** its log names a directory, and that worktree is gone. The `web/` tree identity is what's established.
- **#304's CI:** pending at my single read.
- **Hold-close by paraphrase:** a marker scan cannot see it.
- **My container's volume:** removal relies on `db_util`'s `docker rm -f -v`. The container's absence is verified.
- **0126 elsewhere:** whether any database outside the tests has applied 0126.
- **Door 4716's report:** its bytes on disk are what I read; it is at no commit.

## Closure

- **The r2 landing worktree** stays in place for door 4716's re-check: `~/Work/.libration-platform-worktrees/land-l1-r2-2026-09-30`, on `claude/land-l1-r16-units-1-20-2026-09-30-r2` at the pushed head `6b543c7e`. Its upstream is set, and `status --porcelain --ignored` shows 0 lines.
- **The old worktree** `land-l1-2026-09-30` is left in place at `1fa2dde9`, untouched, with its remote branch at `1fa2dde9`.
- **Scratch** is only under `S/4715/` (new this round: `copy_all_r2.py`, `manifest_r2.py`, `build_msg_r2.py`, `register_entries_r2.md`, `msg-r2-*.txt`, `pr-body-r2.md`, `check_r2_*.txt`, `unittest_r2.txt`, `DOOR-4716.md` as a read copy).
- **The throwaway A5 simulation** used index files under `S/4715/`, since removed. They left unreferenced blobs in the shared object store; no ref was created.
- **My container** `spine-intake-test-pg-4715` is absent and port 10216 is free. The other agents' containers were not touched.
- **W2** was not edited by me (its branch is at `ca85a7df`, moved by another actor at 07:17). C was only read.
- **Walls:** no walled path was opened, and nothing was read from the vault.
