# MAKER REPORT — worker 4432 (Claude Opus 5.5) — G-1 + the D10 product cure + the D10 v3 guard, jointly on post-P0 `main`

*Transcribed verbatim by the orchestrator from the maker's hand-back message: the harness refused the maker's own file write ("Subagents should return findings as text, not write report files"), so the maker returned this text and the orchestrator committed it unchanged on the maker's branch. Pushed sha of the maker's work, stated by the maker in its hand-back: `1cc8f97d096df08b2ff36f6ab69525ae3beba5dd`; the orchestrator verified it against `origin/claude/g1-d10-on-main-4432`.*

**The guard is GREEN on the joint unit.** At `1cc8f97d` (G-1, then the guard, then the product cure), `test_console_panel_sentences` gave `Ran 28 tests in 13.766s` / `OK`, and again `Ran 28 tests in 16.450s` / `OK`.

## 0 · Tip, worktree and commits
- **Tip.** `git -C …/claude-continuation-20260923 fetch origin main` → `* branch main -> FETCH_HEAD`. `git rev-parse origin/main` → `555d21e45d93a373c92f6ebf99b384982c6759fc`. That is the expected tip, and P0's `0124_a_shreddable_home_for_ai_prose.sql` is on it.
- **Worktree.** `worktree add -b claude/g1-d10-on-main-4432 …/g1-d10-4432 origin/main` → `Preparing worktree (new branch 'claude/g1-d10-on-main-4432')` · `set up to track 'origin/main'` · `HEAD is now at 555d21e4`. I then ran `git branch --unset-upstream`, so a bare push could not reach `main`. The push used an explicit refspec to the branch's own name.
- **Commits:** 1. `9e5d39cb` — G-1. 2. `e18e76f1` — the guard, cherry-picked. 3. `1cc8f97d` — the product cure.
- **Trailers.** Each commit parses to exactly three trailers under `git log -1 --format=%B | git interpret-trailers --parse`: `Landing-Basis: unattended · rulings 70 and 89 · exchange/RULINGS_2026-09-24.md (work branch, not a landing)`; the co-author line, which differs from the brief — it reads `Claude Opus 5.5 (1M context) <…>` because this session's harness attribution rule prescribes that exact string; `Claude-Session: https://claude.ai/code/session_01Az16BvjZgmM8v6eUn1D1Bc`.
- **The source branch moved while I worked.** `claude/checkpoint-continuation-20260923` went from `99b5c663` to `de898e9a` before I copied anything. The new commit is records only: rulings 92–93, touching `exchange/RULINGS_2026-09-24.md` only. `git diff --stat c484288d <branch> -- packages web db evals tools design A43… A44…` prints nothing. Ruling 92 orders exactly this unit.

## 1 · G-1's file list: where each name came from, and what I left out
**Where the names came from:**
- **(a) `evidence/maps/workstreams-2026-09-24.md`, entry G-1, on the checkpoint branch.** Named there: `packages/spine/api/console_api.py`, `packages/spine/criteria/people.py`, `packages/spine/notify/compose.py`; the new files `packages/spine/approval_lock.py`, `packages/spine/notify/approval_review.py` and `db/migrations/0125_the_review_opening_stays_private.sql`; `web/src/console/CaseRoom.tsx`, `CaseRoom.test.tsx`, `ApprovalReview.test.tsx`. It says only "seven test modules", without names.
- **(b) `evidence/doors/approval-review-2026-09-14/`.** `README.md` (12 lines) names no file and no module. `COPY-MANIFEST.json` names only the 49 copied reviewer artifacts. The seven test modules are named in the cure-review manifests there: `code-review-two-cure-manifest-final.json` and `code-review-one-cure-manifest.json`. Both have 21 paths with identical hashes, base `eb18e296`, head `8cdf05de`. Of those 21, 16 are product and 5 are evidence. The seven tests are `test_approval_review`, `test_console_approve`, `test_console_reject`, `test_full_loop_rehearsal`, `test_living_loop`, `test_notify_compose` and `test_reason_visible`. The manifest spells the migration `0124_…` (before the rename).
- **(c) Cross-check.** `git diff --name-only eb18e296 c484288d -- packages web db evals tools` lists exactly the 16 (5 A, 11 M) and nothing else.

**Nothing in that diff was left out, because the record names all 16.**

**What the record names that I left out, as not product:** `evidence/doors/approval-review-2026-09-14/` (51 files); the manifest's five evidence paths (`evidence/briefs/approval-review-2026-09-14.md`, `evidence/captures/approval-review-{privacy-red,red,ui-red}-2026-09-14.txt`, `evidence/doors/approval-review-design-2026-09-14.md`); five more G-1 captures on the branch (`evidence/captures/approval-review-{oracle,oracle-cure,privacy-cure,web-build-cure,web-cure}-2026-09-14.txt`); the successor delta `exchange/approval-refusal-wording-2026-09-14/` — its `candidate.patch` edits `compose.py` and `test_approval_review.py`; the record says it "is not applied to the tracked product", and it is not applied here.

**Byte provenance.** All 16 blobs at `9e5d39cb` equal `c484288d`'s (16 of 16 "same"). 14 of 16 are byte-identical to the doored cure manifest. The other two are the migration and `test_approval_review.py`. For each, replacing every `0125` with `0124` in the committed bytes reproduces the manifest's sha256 exactly.

**No file needed reconciling.** For each of the 16, `git diff --numstat eb18e296 origin/main -- <path>` is empty. P0 moved files beside G-1, not under it: `envelope.py`, `runs.py`, `pipeline.py`, `db/apply_harness.py`, the four census tests and `test_understand.py`.

## 2 · Census pins re-derived: no pin moved
- **Command:** `SPINE_TEST_WORKER=4432 python3 -m unittest -v packages.spine.tests.<m>`.
- **With G-1 staged, before commit 1:** `test_migrations` → `Ran 10 tests in 0.339s` / `OK`; `test_access_matrix` → `Ran 6 tests in 15.966s` / `OK`; `test_tenant_coherence` → `Ran 6 tests in 16.750s` / `OK`; `test_console` → `Ran 55 tests in 17.168s` / `OK`.
- **At the final HEAD:** 10 tests in 0.367s, 6 in 15.649s, 6 in 15.179s, 55 in 15.882s, each `OK`.

**Pins, old → new:** ENABLE ALWAYS TRIGGER anchor 62 → 62 (also measured directly with the test's own `strip_comments` over the 125 files); ENABLE ROW LEVEL SECURITY anchor 56 → 56; gapless numbering 0001–0124 → 0001–0125, no file count pinned; `ALLOWED_WEAKENINGS`: no entry needed for 0125; access-matrix surfaces 76 → 76; governed foreign keys 35 → 35; internal RI triggers 348 → 348; console-owner column-grant table unchanged (`spine.approvals` is not in it).

**Why nothing moved.** 0125, with comments stripped, contains 0 of CREATE TABLE, VIEW, REFERENCES, ENABLE ROW LEVEL, GRANT; 1 ADD COLUMN and 1 CHECK; one "TRIGGER" token, which sits inside the COMMENT ON string.

**I edited none of the four census files.** No other pin exists: `tools/session.py` derives the next migration and stores none; `crucible/BOOK_0_MANIFEST.md` states the count as a command; no test pins the module count, which is now 118 → 119.

**The note is not on the branch.** `exchange/NOTE-FOR-THE-OTHER-HAND-2026-09-23.md` is absent from the checkpoint branch, from `main` and from the instruments branch. I read it off-tree at `/Users/deepankerseth/Work/libration-campaign/NOTE-FOR-THE-OTHER-HAND-2026-09-23.md`. Its item 3 names `test_migrations` plus three census files.

## 3 · The cherry-pick
- `git cherry-pick --no-commit c8a34601` → exit 0, **no conflicts**. All nine blobs equal `c8a34601`'s. P0 (`50e5fd61..555d21e4`) touched none of the nine.
- The commit carries my message and trailers. The original's trailer read "rulings 70 and 88".
- It withholds what 4424 withheld (§1.3): the sealed `ai-code-gates.yml` hunk; the CaseRoom cure hunk, which I applied myself in §4. It carries the product cure's two ConsoleShell hunks.
- Not taken: `3d713137` (the register's subject) and `2330b722` (the 4424 report).

## 4 · The product cure
- `product-cure.patch` sha256 is `961f10d863a8a30dff329e862f7a5f8d8527a43fb57a766f653e927af9b9da5a`. It is the same at `claude/checkpoint-continuation-20260923`.
- It has 12 hunks: CaseRoom 4 (−439, −446, −472, −650); ConsoleShell 5; ConsoleShell.test 3.
- `git apply --check` on the whole patch fails: `error: patch failed: web/src/console/ConsoleShell.tsx:71` and `…ConsoleShell.test.tsx:70`. The cherry-pick had already applied those hunks. `git apply --3way --check` prints `error: repository lacks the necessary blob to perform 3-way merge.` / `Falling back to direct application...`, then the same two failures. The patch has no `index` lines, so 3-way has no base to work from.
- The ConsoleShell pair is already present: `git apply --check -R --include=ConsoleShell.tsx --include=ConsoleShell.test.tsx` → exit 0; `cmp` against the package's adjacent copies → identical.
- **Applying the CaseRoom hunks:** `git apply --3way --include='web/src/console/CaseRoom.tsx' product-cure.patch` → the same fallback message, exit 0, +9/−3. All four hunks landed at the patch's own line numbers. **No hunk needed hand reconciliation.**
- **CaseRoom sha256 through the commits:** main `98bac2ce…`; G-1 `a0b5db14…`, which equals the cure manifest; after the cure `0d876978cc3405b371ae5a75bf031c78c6b22d687cbf75d47df26dfa026bce39`, which equals the catalog pin. ConsoleShell `3354a0b9…`, Escalations `ba641301…` and Quarantine `6fed48f1…` each equal their catalog pin.

## 5 · Files changed (main..1cc8f97d): +/−, lines after, sha256/16, commit
| file | +/− | lines | sha256/16 | commit |
|---|---|---|---|---|
| A43_PANEL_SENTENCES.md | +89/−0 | 683 | 967dcde79ea274c7 | e18e76f1 |
| A44_PANEL_SENTENCES_2.md | +13/−0 | 716 | aa39b54341efb22a | e18e76f1 |
| db/migrations/0125_the_review_opening_stays_private.sql | +19/−0 | 19 | 3218d2049d687441 | 9e5d39cb |
| design/console/COPY_CATALOG.json | +3187/−0 | 3187 | 7471bdcc98479c7c | e18e76f1 |
| evidence/doors/d10-source-review-one-2026-09-14.md | +212/−0 | 212 | 206d1857b41aa2da | e18e76f1 |
| evidence/doors/d10-source-review-two-2026-09-14.md | +186/−0 | 186 | 91f52e593147d24b | e18e76f1 |
| packages/spine/api/console_api.py | +33/−4 | 3207 | bf25e61fff33a614 | 9e5d39cb |
| packages/spine/approval_lock.py | +61/−0 | 61 | ad4b2ba1e1a3e92c | 9e5d39cb |
| packages/spine/criteria/people.py | +6/−0 | 1266 | ce674b7796495387 | 9e5d39cb |
| packages/spine/notify/approval_review.py | +91/−0 | 91 | 7b025c2be983e16d | 9e5d39cb |
| packages/spine/notify/compose.py | +83/−17 | 847 | b5d937254916a759 | 9e5d39cb |
| packages/spine/tests/test_approval_review.py | +474/−0 | 474 | dffe6c38b5c90e57 | 9e5d39cb |
| packages/spine/tests/test_console_approve.py | +6/−0 | 422 | ec2f9ca9e0466ea0 | 9e5d39cb |
| packages/spine/tests/test_console_panel_sentences.py | +487/−324 | 1454 | 570f5843d2a5f27d | e18e76f1 |
| packages/spine/tests/test_console_reject.py | +6/−0 | 570 | 994199f7383e073f | 9e5d39cb |
| packages/spine/tests/test_full_loop_rehearsal.py | +6/−2 | 1043 | 8ef54e7fe04525a3 | 9e5d39cb |
| packages/spine/tests/test_living_loop.py | +15/−5 | 2206 | 89f0377c2d20bc0b | 9e5d39cb |
| packages/spine/tests/test_notify_compose.py | +33/−20 | 1006 | 4e22f0c59cb9d72c | 9e5d39cb |
| packages/spine/tests/test_reason_visible.py | +3/−1 | 1578 | a80b8f0be0ab2c0a | 9e5d39cb |
| tools/console_strings.cjs | +85/−0 | 85 | a53c97d688bc3e4e | e18e76f1 |
| web/src/console/ApprovalReview.test.tsx | +89/−0 | 89 | cf6d42b4e3bbd56c | 9e5d39cb |
| web/src/console/CaseRoom.test.tsx | +49/−10 | 1131 | 058e6bffc2e26f76 | 9e5d39cb |
| web/src/console/CaseRoom.tsx | +120/−11 | 1049 | 0d876978cc3405b3 | 9e5d39cb +114/−11, 1cc8f97d +9/−3 |
| web/src/console/ConsoleShell.test.tsx | +55/−0 | 950 | eafd2df72b2eae67 | e18e76f1 |
| web/src/console/ConsoleShell.tsx | +25/−11 | 937 | 3354a0b9e8e0554c | e18e76f1 |

Per-commit totals: `9e5d39cb`: 16 files, +1088/−70. `e18e76f1`: 9 files, +4339/−335. `1cc8f97d`: 1 file, +9/−3.

**Walls.** The 25 changed paths hit none of: the 12 sealed paths in `tools/session.py`'s `SEALED`, `1_Vision.md`, `CAMPAIGN_CONTRACT.md`, `CLAUDE.md`, `.github/`, `sheets/`, either lane, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`, or migrations 0001–0124. A grep of the added lines for email and phone shapes found only `@router.get`. That is a grep, not a run of the register.

## 6 · Commands and their verbatim result lines
**Setup and pre-commit checks:** `npm --prefix web ci` → exit 0, `added 167 packages, and audited 168 packages in 1s`, typescript 5.9.3. Local toolchain: node v26.0.0, npm 11.12.1, Python 3.14.3. The census runs are in §2.

**The guard at the final HEAD:** `Ran 28 tests in 13.766s` / `OK`.

**Control run.** I reset CaseRoom.tsx to `e18e76f1`'s bytes (G-1 without the cure, `a0b5db14…`) and ran the guard: `Ran 28 tests in 13.899s` / `FAILED (failures=9)`. The nine are the ones 4424 reported: seven subtests (review:summary, attribution, limit, reload, invalid, unavailable, and machine:caseroom); `test_NO_UNRATIFIED_SENTENCE…`; `test_global_census_cannot_borrow…`. Each fails with `copy classification is not bound to current surface bytes`. Restored with `git checkout -- web/src/console/CaseRoom.tsx`. The sha is back to `0d876978…` and porcelain is empty.

**Web:** `npm --prefix web test` → `Test Files  11 passed (11)` / `Tests  284 passed (284)` / `Duration  28.14s`. Of those: ConsoleShell.test 56, CaseRoom.test 63, ApprovalReview.test 2. jsdom scrollTo warnings remain. `npm --prefix web run build` (tsc -b plus vite) → exit 0, `✓ built in 442ms`.

**Module runs at HEAD `1cc8f97d` with a clean tree,** one module per process, `SPINE_TEST_WORKER=4432`, container `spine-intake-test-pg-4432` on 9933: test_console_panel_sentences `Ran 28 tests in 16.450s` / `OK` · test_approval_review `Ran 15 tests in 19.902s` / `OK` · test_notify_compose `Ran 23 tests in 33.097s` / `OK` · test_console_approve `Ran 12 tests in 16.973s` / `OK` · test_console_reject `Ran 14 tests in 17.277s` / `OK` · test_reason_visible `Ran 22 tests in 32.040s` / `OK` · test_full_loop_rehearsal `Ran 1 test in 16.400s` / `OK` · test_confession `Ran 53 tests in 21.378s` / `OK` · test_suite_integrity `Ran 6 tests in 23.848s` / `OK` · test_migrations, test_access_matrix, test_tenant_coherence, test_console: see §2 · test_living_loop `Ran 18 tests in 24.333s` / `OK` (its tearDownClass stopped my database) · then test_console_route_guard `Ran 7 tests in 0.021s` / `OK` (G-1 adds `GET /notices/{notice_id}/approval-review`) · test_health_seam `Ran 31 tests in 17.897s` / `OK` (its tearDownClass calls `stop_db`).

**Total:** 16 distinct modules. Their `Ran` lines sum to 307 (28+15+23+12+14+22+1+53+6+10+6+6+55+18+7+31), all `OK`. The sum counts the guard's runner run only once.

**Container and push:** `docker ps -a --filter name=spine-intake-test-pg-4432` → no rows, so no removal was needed. Containers `-1019` and `-732` belong to others; I never touched them and they are still present. Push → `* [new branch] claude/g1-d10-on-main-4432 -> claude/g1-d10-on-main-4432`. `git ls-remote` → `1cc8f97d096df08b2ff36f6ab69525ae3beba5dd`.

## 7 · The guard on this combination
**GREEN: 28 of 28** on G-1 plus the product cure plus the guard. The control shows the result depends on the cure's bytes: without the CaseRoom cure it fails with nine failures. I did not measure CI. By 4424 §1.7, which is read from the sealed workflow's bytes and not observed, every Python shard would fail on this guard until the founder's workflow change (ruling 93, act 10) adds Node 22 and `npm ci`.

## 8 · What I did not do, and why
- **Report file:** not written and not committed; the harness refused it (the orchestrator transcribed this text instead).
- **Sealed paths:** I touched no sealed path, including the workflow. The workflow change belongs to the founder (ruling 93).
- **Guard and catalog:** not edited; they were not needed, because the guard passes.
- **Records and other commits:** not brought — G-1's evidence and records (§1), the refusal-wording delta, `3d713137`.
- **Runs:** not run: the full oracle, `scripts/land.sh`, `crucible/boot.sh`, `test_fictional_register.py`; not run: `db/apply_harness.py` (its container is fixed as `spine-scratch-pg` and it runs `docker rm -f -v` on that name, and that container is not mine; migration 0125 was still applied by every database-backed module through `start_db`, which applies all 125 files with ON_ERROR_STOP=1).
- **Repository actions:** no PR, no merge, no force-push, no push to `main`.
- **Walled paths:** I opened nothing under `sheets/`, either lane, `*DOSSIER*`, `ANSWERS` or `.env`.
- **Records I left alone:** `evidence/NEXT_FREE.md` not updated for 4432; THE_HANDOFF §2.3 not edited (it says "the next number is 0124", which has been stale since P0; the next number is 0126 on this branch).

## 9 · Reverts
- **The branch was never landed, so deleting it undoes everything:** `git push origin --delete claude/g1-d10-on-main-4432`; `git -C …/claude-continuation-20260923 worktree remove …/g1-d10-4432`; `git branch -D claude/g1-d10-on-main-4432`.
- **Commit by commit, newest first:** 1. `git revert 1cc8f97d` 2. `git revert e18e76f1` 3. `git revert 9e5d39cb`. Reverting `9e5d39cb` first would conflict on CaseRoom.tsx.
- **If this lands:** the repository has no down-migrations (0124's own header says so). A database that has applied 0125 therefore needs a later forward migration to undo it.

The worktree stays at `/Users/deepankerseth/Work/.libration-platform-worktrees/g1-d10-4432`, clean, with `web/node_modules` installed for the doors.
