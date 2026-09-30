*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4715 (L8 re-cut, pull request 315)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 13 of 13 in that transcript.*

# MAKER 4715: L8 re-cut as pull request 315, the same carry and records as #314 except the subject, the log line and the permitted message changes

## Summary
- **Pull request:** https://github.com/librationhq/platform/pull/315
  - Title (the new subject): `land: r16 part 8 — the governed fictional emergency handoff (0127 whole, final form) and the candidate's remainder, stack commits #89–#152 with the second 0127 amendment and the E-27 cure (rulings 89, 122, 123)`.
  - Base `main`. Created 2026-09-30T10:15:40Z (15:45:42 IST).
- **Branch:** `claude/land-l8-r2-2026-09-30`. **Pushed sha: `8dcc64ef9cc7e9e6b5e2cbf90d9a6922c264ee1c`**, tree `d2bdc1685510d3e418a042a4c8260c1d349291a6`.
- **Worktree:** `~/Work/.libration-platform-worktrees/land-l8-r2-2026-09-30`, clean with no ignored files.
- **The carry:** the 69 commits end at product head `b52dcd4470733949aac368311b30d46afcd24277`, tree `e89f7ef75a887bc589889b9eb4fa61144ca725cc`. That is the same tree as #314's product head `6c56a347`.
- **#314 is untouched:** its branch is still at `1c9705fc` and I did not touch its pull request.
- **Checks, read once at 15:45:51 IST:** eight were `in_progress` (the deterministic checker, the door (libration-door), shards 2–6 and console witnesses (vitest)); shard 1 was `queued`.
- **Not done, by instruction:** no merge, no waiting, no force-push, nothing pushed to `main`. No agents, no container.

## Basis
- `main` = `fba1b16222028d82775f5ca0db7b975a9ee79918`. `git fetch` then `rev-parse origin/main` printed it at 15:41:58 IST and again before the push.
- Main's push CI on `fba1b162`: `success-condition (the oracle)	completed	success	2026-09-30T09:19:28Z` and `console witnesses (vitest)	completed	success`.
- **Open pull requests: one**, #314, head `1c9705fc…`. The hand closes it after this push. It was still open when I pushed at 15:45 IST.

## As #314, with the new shas
- **The carry.** The same three steps with `cherry-pick -x`, all exit 0. #148's trailer amend used the identical message file.
  - Before the amend, the carried #148 message was byte-equal to #314's original (`rb-orig-cmp=0`).
  - #148's r2 copy is `d88107a1…`, carrying the same four trailers.
  - Script result: `patch-id equal 69 of 69 ; -x naming stack sha 69 ; messages equal to the #314 carry 69 of 69`. The shas differ from #314's only by commit time.
- **The proof you asked for:** `git diff --quiet 6c56a347 HEAD --` gave `eq-6c56a347 exit=0`, and both trees are `e89f7ef75a887bc589889b9eb4fa61144ca725cc`.
- **The other carry checks:**
  - The invariant against `5d5a58eb` gave `invariant exit=0`, at the product head and at the records head.
  - `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0).
  - `check_source` printed `PASS 14 files bound`.
  - The REFUSED control printed `main's contract over the head's files: REFUSED — Refused: source differs from reviewed contract: packages/spine/tests/test_living_loop.py`, and `the head's contract over the same files: PASS, 14 files bound`.
- **The records.**
  - I restored the records with `git checkout 1c9705fc… -- evidence exchange/CHECKER_CHANGES.md exchange/GOVERNED_HANDOFF_CONTRACT_4650.md` (exit 0), then appended the new log line.
  - **The diff between the two records trees:** `git diff --stat 1c9705fc HEAD` gives `session/HANDOFF_LOG.md | 2 +-`, `1 file changed, 1 insertion(+), 1 deletion(-)`. Nothing else differs. Against the product head the records commit is `123 files changed, 15952 insertions(+)`, as #314.
  - The new log line reads `## 2026-09-30 15:42 IST — landing: r16 part 8 — … stack commits #89–#152 of codex/governed-handoff-root-r3 (numbered from ac26388c) with the second 0127 amendment and the E-27 cure, 69 commits, … — cut from main fba1b16222028d82775f5ca0db7b975a9ee79918 (re-cut of #314, closed before any door for its subject's undefined count)`.
  - The log is still append-only against `main` (byte-prefix True, 785 bytes appended). It now has 1,538 lines, sha256 `fba062f8ef00b35e`.
  - The evidence, register, contract and oracle and web files are the same bytes as #314's, so the file table of my #314 report stands, except the log's digest.

## The message: the permitted changes only
`diff` of the two bodies from line 2 on shows 8 changed lines, which are exactly these four:
- **(a) The first paragraph now opens with the re-cut.** It says:
  - this cut replaces pull request 314 (its branch and head `1c9705fc`), which no door judged and which the hand closes for its subject's undefined count;
  - "r16 units 35–46" named units the r16 inventory does not number (it has 34);
  - it is the same carry and the same records bytes, except the one log line and the subject;
  - "#89–#152" is the landing plan's numbering of the candidate's stack from `ac26388c` (#n counted over `git rev-list --reverse ac26388c..<commit>`), the numbering the register entries use, and the second amendment and E-27 are #153–#157 on the same count.
  - I wrote "which the hand closes", not "was closed", because #314 was open when I committed.
- **(b) The backup-refs sentence is replaced with measurements.**
  - `git ls-remote --heads origin`, read at 15:42:59 IST, shows all twenty branches you named, each remote sha equal to the local branch:
    - `0127-amendment-2-4706` ca85a7df, `0127-amendments-4664` 0c8a6c38, `cancel-mirror-4653` 3789d035, `canon-lag-4673` 43d64638;
    - `console-lexicon-4666` 7b3456e4, `cut-c-paths-4686` 1be34465, `cut-c-performer-4677` 419912b4, `cut-c-performer-cure-4680` 276fde73;
    - `cut-c-witnesses-4663` 3d821f52, `cut-c-witnesses-cure-4676` 203309dc, `e27-cure-4717` e07a3e9b, `human-act-census-4668` 2373b9a6;
    - `instruments-4662` 577b9b5b, `reader-scan-4667` 00bbd5a1, `refusal-names-4652` 76248232, `replay-format-4660` 526a6e04;
    - `sms-distress-4691` 249bbac2, `stranger-binding-root` 99b3b45b, `tenant-census-4657` 15f810a4, `witness-words-4694` 0425c9f9.
  - By `git branch -r --contains` after a fetch, every maker sha a door names is on its pushed branch: 750a522e and 3789d035, 76248232, 15f810a4, 745217ce and 526a6e04, 577b9b5b, 7b3456e4, 00bbd5a1, 0c8a6c38, 2373b9a6, 43d64638, 3d821f52, 203309dc, 8f72e59d and 249bbac2.
  - The door-named stack shas are all on `origin/codex/governed-handoff-root-r3`: de98eb61, d60e87e8, 14b3fe70, 21413ccc, 57a8dcc2, 54bc56e4, bb20744b, 419912b4, 276fde73, 1be34465, 0425c9f9, 99b3b45b, 77e8455a, ca85a7df and d1af7320.
  - **Two door-named shas are still on no remote ref:** `c13bb387` (the Cut A commit door 4651 names) and `5812028b` (the frozen fake door 4651 names). Each is patch-equal to a pushed stack commit, #89 and #92.
- **(b), a second place.** The closing "named for the landing door" paragraph also said "the door-signed maker tips are on no remote ref". Leaving it would have left a false sentence, so it now reads that c13bb387 and 5812028b are on no remote ref, each patch-equal to a pushed stack commit. This goes beyond the letter of (c), and I am telling you so.
- **The checker sentence** carries the new tree, `d2bdc168…`. Its counts are unchanged.
- Nothing else in the message changed. Every correction of the brief's facts from my #314 report stands.

## Commands and their verbatim result lines
- **Quote check:** `quotes=112 found=112 missing=0`. #314's message is added to the corpus for its quoted old subject.
- **Person-data walk over the one changed line:** `log appended lines flagged 0`. The message's only flags are its two `Co-Authored-By` trailer lines, as on #314.
- **`check_landing`, first run:** `check_landing exit=0`, printing `70 commit(s)  145 path(s)`, person-data `✓ clean over 27886 added line(s) in 143 file(s)`, and `check_landing: ✓ all five checks clean`.
- **`check_landing`, final run** (after the amend): `check_landing exit=0` and `✓ all five checks clean`. The push was gated on it.
- **The two person-data test modules:** `SPINE_TEST_WORKER=4715 … test_fictional_register test_pii` printed `Ran 27 tests in 28.269s` / `OK`.
- **The push:** `* [new branch] claude/land-l8-r2-2026-09-30 -> claude/land-l8-r2-2026-09-30`. `HEAD` and `origin/…` both read `8dcc64ef9cc7e9e6b5e2cbf90d9a6922c264ee1c`.
- **The pull request body:** built by `S/4715/pr_body_l8r2.py`, which reported `subject + blank + body + blank + trailers == commit object message: True`. The stored body read back as JSON gives `body==file True ; title==subject True`. The body omits the "Generated with Claude Code" line because §4.7 (4) requires byte equality.

## Found wrong, and slips
- **The log line says "closed before any door", but it was written at 15:42 IST, while #314 was still open.** It becomes true only once the hand closes #314 unjudged. The line is in the pushed commit, and I cannot amend a pushed commit.
- No command was refused. No `cd` was used in any command chain in this re-cut.

## Revert
- **Before a merge:** close #315 and delete `claude/land-l8-r2-2026-09-30`. That is the orchestrator's act.
- **After a rebase merge:** `git revert --no-edit fba1b16222028d82775f5ca0db7b975a9ee79918..<main after the merge>`, which runs newest first. The register entries' own reverse orders apply. No revert has been run.

## Closure
- `docker ps -a --filter name=spine-intake-test-pg-4715` printed nothing.
- The r2 worktree has 0 porcelain lines, ignored files included.
- The #314 worktree and branch are unchanged at `1c9705fc`. W2 was not run from.
- Scratch files are all under `S/4715/`: `l8r2-*`, `check_l8r2_*`, `unittest_l8r2.txt`, `pr_body_l8r2.py`. The planted control root `l8r2-control` was removed.
