*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4715 (round 3)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 3 of 3 in that transcript.*

## Summary

L1 is cut a third time and open as pull request 305 (https://github.com/librationhq/platform/pull/305). It is OPEN on base `main` and not merged, and I did not wait for CI.

- **Branch pushed:** `claude/land-l1-r16-units-1-20-2026-09-30-r3`. `ls-remote` reads `de4f583077cde17db46a2e39defbadff63457f82`.
- **Head (the records commit):** `de4f583077cde17db46a2e39defbadff63457f82`, tree `9acda54dcff6af175d3743503a1aac43b80268a7`.
- **Product head:** `eabc90be426c173b999ec0ddf53789e325eaca8d`, with product tree `4df45e6711a794485c1aabfc7c6d2ef6b4ee54d0`. That tree is identical at #303's `e94eab45` and #304's `e4d79d8a`.
- **Base:** `origin/main` = `6192c2f387c141a850ca3008d9726615b879fdcc`, unchanged.
- **C:**
  - Its HEAD and remote are at `56a20a10ace94f1650a4aac6182fefd268245edb`.
  - `c7aad0fc`, the pin every copy and quotation names, and `4f71ecb5`, the pin named for PR-157, are both its ancestors (rc 0).
  - Door 4716's report is now committed there, in commit `33bed844`. The blob's sha256 is `bbf97907cb5493ec454fda11fa43145aa7b7cd9288a058f51358d0f3c7b33556`, the same bytes I read from disk last round.
- **The two earlier cuts are left in place and untouched:**
  - #303 is CLOSED unmerged, closed at 02:53:05Z; its branch is at `1fa2dde9` and its worktree `land-l1-2026-09-30` is kept.
  - #304 is CLOSED unmerged, closed at 03:08:39Z; its branch is at `6b543c7e` and its worktree `land-l1-r2-2026-09-30` is kept.
- **What this records commit is:** #304's, with only the round-2 corrections plus this round's. Relative to #304:
  - the 58 evidence copies and `exchange/CHECKER_CHANGES.md` are byte-equal;
  - the manifest text is byte-identical;
  - the log line differs only in its time;
  - the message differs in three sentences, listed below.
- **Revert:**
  - Before a merge, `gh pr close 305` (the orchestrator's act).
  - After a `--rebase` merge, `git revert --no-edit <landed #1>^..<landed records commit>` on a new branch; the per-change paths are in entries 9–13.

## What changed from #304

### The message

**Sentence 1.** Old:

"This is L1's second cut: pull request 303 (refs/pull/303/head = 1fa2dde9) carried the same 52 commits, and each carried commit here has the same tree and the same `git patch-id --stable` as its counterpart there; landing door 4716 refused #303's records message on one sentence (its B1), and #303 was closed unmerged. That sentence is corrected below, with the door's advisories A1–A6 and A9; the evidence copies, the manifest and the log line are unchanged but for the log line's time, and register entries 10 and 13 carry A5's and A4's corrections. Door 4716's report is carried by the next records part."

New:

"This is L1's third cut. Pull request 303 (refs/pull/303/head = 1fa2dde9) and pull request 304 (refs/pull/304/head = 6b543c7e) carried the same 52 commits, and each carried commit here has the same tree and the same `git patch-id --stable` as its counterparts there. Landing door 4716 refused #303's records message on one sentence (its B1), and #303 was closed unmerged; #304 carried that sentence corrected, with the door's advisories A1–A6 and A9, and was closed unmerged before its CI finished, because one sentence of its message had been made false by #303's CI (its closing comment says so; the sentence is replaced below). Against #303 the evidence copies and the manifest are unchanged, the log line differs only in its time, and register entries 10 and 13 carry A5's and A4's corrections. Door 4716's report is exchange/session-prepared-2026-09-25/doors/l1-LANDING-DOOR-4716/REPORT.md on the records branch claude/checkpoint-continuation-20260923 at 56a20a10 (sha256 bbf97907cb5493ec454fda11fa43145aa7b7cd9288a058f51358d0f3c7b33556), and the next records part carries it."

**Sentence 2, the false one.** Old:

"By the plan's §H, CI on this pull request is the first Linux and Python 3.12 run of the cut."

New:

"CI on pull request 303 (closed on its door's refusal of one sentence of the records message, not of any product byte) was the first Linux and Python 3.12 run of this cut's product tree: at 1fa2dde9 all ten check runs other than the CI door (the door (libration-door), which reads completed/failure) read completed/success, both required checks among them, the six oracle shards taking 8m59s–12m28s by their own start and end times (read by the raw API at 08:39 IST). Pull request 304 was closed before its CI finished, for the sentence this one replaces. This pull request runs the same product tree — tree 4df45e6711a794485c1aabfc7c6d2ef6b4ee54d0 at #303's product head e94eab45, at #304's e4d79d8a and at this landing's product head — with the corrected records commit."

**Sentence 3, the checker sentence.** The tree changed from "whose tree is ef1eda779035d203568ac7e7761f361eaa145bcd" to "whose tree is 9acda54dcff6af175d3743503a1aac43b80268a7". Every figure is the same, parsed from this round's `check_landing` output by script: 53, 120, 32/17, 37230, 120.

**Re-read against the state at 08:39–08:45 IST and left unchanged, each still true:**
- "the candidate's pushed backup branch has since moved — its remote-tracking ref records an update by push at 07:17:35 IST, not by this landing — to ca85a7df, which contains 8e9a12da". The remote stack ref is still `ca85a7df`.
- The A2 backup times: 18 refs at 07:16:35–07:17:14 IST; `codex/console-session-reads` at 07:33:58; "before this cut". All 19 refs are still on the remote at their recorded tips (19 of 19).
- "read at c7aad0fc", and "PR-157 (4), … at 4f71ecb5". Both pins are ancestors of the records branch tip `56a20a10`.
- "Merged by --rebase, as the last ten product landings were". `main` is unmoved.
- "the run's worktree is gone".
- "The landing door on this head reads their bytes afresh as part of its mandate (PR-157 (3))". PR-163 at `56a20a10` orders door 4716 to re-check the new head.
- The trailer's "landing door 4716 (dispatched by the orchestrator on this pushed cut; its report is carried by the next records part)". The re-check's report is still to come.

### The register and the log

- Register entries 9–13 are unchanged: byte-equal to #304's (round 2's corrections kept). I re-read their "pushed at this landing" phrases. The refs were pushed for L1 before its first cut, and I left them.
- Log line: "## 2026-09-30 08:29 IST — …" became "## 2026-09-30 08:42 IST — …", with the time read from `TZ=Asia/Kolkata date`. The rest of the line is identical.

### The body

**Opening paragraph.** Old:

"L1's second cut. Pull request 303 (`refs/pull/303/head` = `1fa2dde9`) carried the same 52 commits; landing door 4716 refused its records message on one sentence (B1), and it was closed unmerged. Here each carried commit has the same tree and the same `git patch-id --stable` as its counterpart on #303. The records commit is rebuilt with B1 corrected and with the door's advisories A1–A6 and A9 folded in; the commit message lists each correction."

New:

"L1's third cut. Pull requests 303 (`refs/pull/303/head` = `1fa2dde9`) and 304 (`refs/pull/304/head` = `6b543c7e`) carried the same 52 commits; here each carried commit has the same tree and the same `git patch-id --stable` as its counterparts there.
- #303 was closed unmerged after landing door 4716 refused its records message on one sentence (B1).
- #304 carried B1 corrected and the door's advisories A1–A6 and A9. It was closed unmerged before its CI finished, because #303's CI had made one sentence of its message false (its closing comment says so).

This records commit is #304's with that sentence replaced; the commit message says where. Door 4716's report is `exchange/session-prepared-2026-09-25/doors/l1-LANDING-DOOR-4716/REPORT.md` on the records branch `claude/checkpoint-continuation-20260923` at `56a20a10` (sha256 `bbf97907cb5493ec…`)."

**CI paragraph.** Old:

"#303's CI was the first Linux and Python 3.12 run of the cut's product tree. At `1fa2dde9` all ten runs other than `the door (libration-door)` read `completed|success`, both required checks among them, and the door run reads `completed|failure` (read by the raw API at 08:32 IST). This pull request's CI runs the same product tree again."

New:

"CI on pull request 303 was the first Linux and Python 3.12 run of this cut's product tree. #303 was closed on its door's refusal of one sentence of the records message, not of any product byte. At `1fa2dde9` all ten check runs other than the CI door (`the door (libration-door)`, `completed|failure`) read `completed|success`, both required checks among them. The six oracle shards took 8m59s–12m28s by their own start and end times (read by the raw API at 08:39 IST). Pull request 304 was closed before its CI finished, for the sentence this one replaces. This pull request runs the same product tree (tree `4df45e6711a794485c1aabfc7c6d2ef6b4ee54d0` at `e94eab45`, at `e4d79d8a` and at this landing's product head) with the corrected records commit."

**Removed** (no longer true):

"**One sentence in this head's commit message is stale.** The maker found it after the push and before opening this pull request. The sentence: "By the plan's §H, CI on this pull request is the first Linux and Python 3.12 run of the cut." It was true for #303 and is false here, since #303's CI (above) was that first run. The message cannot be amended without a force-push. Whether to record it as a disclosed imprecision or to re-cut is the orchestrator's decision."

**Cut and base.** Old: "product head `e4d79d8a5daa98b217a08db7f770296855620d0c`; head `6b543c7ea58305cd2c99e4fadb66a323431b48f2`, tree `ef1eda77`." New: "product head `eabc90be426c173b999ec0ddf53789e325eaca8d`; head `de4f583077cde17db46a2e39defbadff63457f82`, tree `9acda54d`."

**Checks.** Old: "(the same tree, `ef1eda77`)". New: "(the same tree, `9acda54d`)".

**Unchanged:** the merge sentence, which already names door 4716's re-check ("…after landing door 4716 has signed SAFE on this head (re-check) and CI is green; this pull request is not to be merged by anyone else."), and every other body sentence.

## Checks

**Basis**
- `git fetch origin` exited 0. `origin/main` = `6192c2f387c141a850ca3008d9726615b879fdcc`, both before the cut and right before the push.
- `gh pr list --state open … length` → `0`.
- `gh pr view`: "#303 CLOSED head=1fa2dde9… mergedAt=null closedAt=2026-09-30T02:53:05Z" and "#304 CLOSED head=6b543c7e… mergedAt=null closedAt=2026-09-30T03:08:39Z".
- `ls-remote`: `refs/pull/303/head` = `1fa2dde9…` and `refs/pull/304/head` = `6b543c7e…`.
- #304's closing comment (03:08:38Z) reads "…one sentence of the records commit's message that #303's CI made false…". PR-163 at `56a20a10` records #303's closure.

**Raw API check-runs** (`gh api repos/librationhq/platform/commits/<sha>/check-runs`, read at 08:39 IST)
- At `1fa2dde9`:
  - vitest completed/success (1m42s);
  - shards 1–6 completed/success at 8m59s, 9m41s, 8m59s, 12m28s, 11m22s and 9m03s;
  - "success-condition (the oracle)" completed/success;
  - "the deterministic checker" completed/success;
  - "AI code review (advisory)" completed/success;
  - "the door (libration-door)" completed/failure.
- At `6b543c7e`: vitest completed/success; the checker completed/success; the door completed/failure; shards 1–6 `in_progress` with no end time. #304 was closed at 03:08:39Z.

**Tree ids**
- `e94eab45`, `e4d79d8a` and `eabc90be` all read tree `4df45e6711a794485c1aabfc7c6d2ef6b4ee54d0`.
- `0ae84714` reads `b69a60f8…`; the product invariant against it is below.

**The carry**
- `git -C W2 worktree add -b claude/land-l1-r16-units-1-20-2026-09-30-r3 "~/Work/.libration-platform-worktrees/land-l1-r3-2026-09-30" origin/main` exited 0.
- `cherry-pick -x ac26388c..9ccac87b` exited 0. `cherry-pick -x 0ae84714` exited 0.
- `rev-list --count origin/main..HEAD` = 52, and 53 after the records commit.
- The `-x` order equals W2's #1–#51 and #53 (`cmp` exit 0); 0 are missing from the remote stack ref.
- Patch-ids: 52 EQ against the stack. Against #303's and #304's carried commits: "52 TP" each (tree and patch-id equal).
- `git diff --quiet 0ae84714 HEAD -- . ':(exclude)exchange' ':(exclude)evidence' ':(exclude)session/HANDOFF_LOG.md'` exited 0.
- `archmap --check`: "byte-equal to regeneration", exit 0.
- `check_source()`: "PASS — 14 files bound, 6 required ids", exit 0.

**Rebuild** (`S/4715/copy_all_r3.py` and `manifest_r3.py`, with only the worktree path changed)
- 58 new files; "#304 evidence: 58 | new: 58 | same set: True | byte-equal to #304's: 58".
- `CHECKER_CHANGES.md` is byte-equal to #304's, and `main`'s bytes are a prefix (60590 → 77909).
- Log: `main`'s bytes a prefix (124698 → 124939).
- The manifest is identical to #303's and #304's (`cmp` exit 0): "files=60 identical=55 main=0 multi=4 generated=1 unexplained=0 sum=60".

**Before the push**
- Paths: 60 product, 33 `evidence/doors`, 25 `evidence/makers`, `CHECKER_CHANGES.md`, `HANDOFF_LOG.md` = 120. No sealed or walled path.
- Person-data guard over the 60 records paths' added text: 29430 lines, 0 flagged, 0 account-name occurrences.
- `archmap --check` exit 0.
- Worker 4715, from the r3 root: `python3 -B -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii` → "Ran 27 tests in 24.974s", "OK", exit 0. My container was absent before and after.

**check_landing**, run twice: on the first-made commit (tree `9acda54d`) and on the final one. The push was gated on exit 0, the clean line, and `main` = `6192c2f3`. Output:

```
check_landing exit=0
check_landing: base origin/main  head HEAD  53 commit(s)  120 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 53 commit(s), parsed by `git interpret-trailers --parse`
• digests: ✓ 32 claim(s) added, 17 checkable against the tree
• person-data: ✓ clean over 37230 added line(s) in 120 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean
 * [new branch]        claude/land-l1-r16-units-1-20-2026-09-30-r3 -> claude/land-l1-r16-units-1-20-2026-09-30-r3
push exit=0
```

**The message, checked**
- `check_landing --message` exited 0.
- The committed message equals the final draft (`cmp` exit 0). `grep -c` of the old §H sentence gives 0.

**The pull request**
- `gh pr create` printed https://github.com/librationhq/platform/pull/305 and exited 0.
- `gh pr checks 305`, read once, exited 8. Nine runs pending: vitest, shards 1–6, "the deterministic checker", "the door (libration-door)".

## The message

The committed message of `de4f5830`, verbatim:

```
land: r16 units 1–20 — worker seams through the stored-hold compatibility cure (rulings 89, 122)

L1, the first product landing of the candidate, after records part 14 put the founder's rulings 122–149 on main (ruling 122: the candidate lands on green under ruling 89, in dependency order; investigator 4705's landing plan as door 4708's cures amended it, PR-149 and PR-154). Commits #1–#51 and #53 of codex/governed-handoff-root-r3 (#n counted over git rev-list --reverse ac26388c..8e9a12da; the candidate's pushed backup branch has since moved — its remote-tracking ref records an update by push at 07:17:35 IST, not by this landing — to ca85a7df, which contains 8e9a12da) are cherry-picked with -x onto main at 6192c2f3: 52 commits, no conflict; each carried commit's last `cherry picked from commit` line names its stack sha, 52 of 52 contained in origin/codex/governed-handoff-root-r3. The landed product tree is the cut 0ae84714's exactly outside exchange/, evidence/ and session/HANDOFF_LOG.md (git diff --quiet 0ae84714 HEAD with those three excluded: exit 0). 60 product paths (git diff --name-only origin/main..HEAD before this commit: 15 product source, 29 tests, 8 web, 3 tools, 3 docs, 1 migration — 0126 — and the derived map; 25 added, 35 modified); no sealed path, no walled path; tools/archmap.py --check exit 0; tools/stranger.py's check_source() PASS, 14 files bound. #52 (dedb9b23, R7's integration record, whose only change is two lines of session/HANDOFF_LOG.md reading "unpublished fixed-base integration only; no landing/status change") is not carried (PR-149 (7)); its message is kept at evidence/makers/r16-part1-2026-09-30/R7-INTEGRATION-MESSAGE.md. This is L1's third cut. Pull request 303 (refs/pull/303/head = 1fa2dde9) and pull request 304 (refs/pull/304/head = 6b543c7e) carried the same 52 commits, and each carried commit here has the same tree and the same `git patch-id --stable` as its counterparts there. Landing door 4716 refused #303's records message on one sentence (its B1), and #303 was closed unmerged; #304 carried that sentence corrected, with the door's advisories A1–A6 and A9, and was closed unmerged before its CI finished, because one sentence of its message had been made false by #303's CI (its closing comment says so; the sentence is replaced below). Against #303 the evidence copies and the manifest are unchanged, the log line differs only in its time, and register entries 10 and 13 carry A5's and A4's corrections. Door 4716's report is exchange/session-prepared-2026-09-25/doors/l1-LANDING-DOOR-4716/REPORT.md on the records branch claude/checkpoint-continuation-20260923 at 56a20a10 (sha256 bbf97907cb5493ec454fda11fa43145aa7b7cd9288a058f51358d0f3c7b33556), and the next records part carries it.

The twenty units of exchange/session-prepared-2026-09-25/local-integration-inventory-r16.json (the records branch claude/checkpoint-continuation-20260923, read at c7aad0fc), with makers, doors and door-signed shas as the plan's §B names them, each verdict re-read in its report: worker_cleanup #1–2 (maker 4633; door 4634 SAFE, 989a8d42); fixture_init #3–4 (maker 4646; door 4649 SAFE at 37b4be3a, witness 891cf747); migration_host_docs #5 (maker 4635; door 4636 SAFE at c94da155); sms_help #6–9 (maker 4637; door 4638 SAFE at 4aca8539 and, appended, at 8ea5a6f8); process_export #10–12 (maker 4639; door 4641 SAFE, dbbe5a29); outage_surface #13–15 (maker 4640; door 4642 SAFE at 6fffab7b); walked_reach #16–20 (maker 4643 and the root's fixture-owner change; door 4645 SAFE at 25dc69f7 and at 3314aa48); tripwire_anchor #21–22 (maker 4647; door 4636 SAFE at 82dce495, committed-red df20d00c); readability_allowance #23 (the root; door 4650 SAFE at 5a89646f; bypass 4644 SAFE); late_disposition_preflight #24–28 (maker 4644; door 4645 REFUSED at cb37bcd2, re-check SAFE at ae19132e); pending_preflight_word_docket #29 (the root; door 4651 SAFE at 43456879; bypass 4645 SAFE); fictional_stopped_beat_observer #30–37 (maker 4650; door 4651 REFUSED at e956e6be, re-check SAFE at 1296b7a7; bypass 4645 SAFE); observed_console_session_reads #38–39 (maker 4644; door 4650 SAFE at the standalone b2abf8b4, its appended section covering the picked chain ae19132e→10c831b2); direct_preflight_tenant_guard #40 (maker 4650; door 4651 SAFE, ae19132e→67b51cf5); accessibility_matrix #41 (maker 4645; the Codex root's door SAFE at 7eb61363); server_document_language #42 (the root; door 4645 SAFE at f72717b4); writer_order_prerequisite #43–44 (maker 4650; the Codex root's door SAFE at 4189f050); bounded_stranger_stage1 #45–49 (maker 4651; door 4645 REFUSED at 3a1c4021, re-check SAFE at cc50e961; door 4650 SAFE at 543f302c; the root's bypass on both); stored_terminal_holds #50–51 (maker 4650; door 4645 SAFE at 95f65585; the root's bypass SAFE); stored_hold_integration_compatibility #53 (maker 4650; door 4645 SAFE and the root's bypass bounded SAFE, both at 0ae84714, the cut itself). The R7 composition door 4645 signed SAFE at dedb9b23. #41 and #43–44 have, as their unit review, the Codex root's review by an agent that built none of them, which meets ruling 89's letter; the copies say so in their own words (accessibility_matrix's DOOR-HAND.md: "Reviewer: Codex hand, not maker4645"; writer_order_prerequisite's DOOR-HAND.md: "Maker4650 built it; root did not edit its production or fixture source"). The R7 composition door 4645 is #41's own maker and does not cover #41: "I previously authored the accessibility matrix, so **its substantive claims are excluded from this signature**" (evidence/doors/r16-part1-2026-09-30/R7-COMPOSITION-DOOR-4645.md, line 7); PR-154's words on this point ("covered by the composition door that built none of them") are wrong and are not relied on here. The landing door on this head reads their bytes afresh as part of its mandate (PR-157 (3)).

Evidence, 58 new files. 57 reports are copied through copy-report.py as it stands at c7aad0fc, each unit's ordinary door, its re-check where the first verdict was REFUSED, its bypass where one exists and its maker's account, under evidence/doors/<unit>-2026-09-30/ and evidence/makers/<unit>-2026-09-30/, and the R7 composition door at evidence/doors/r16-part1-2026-09-30/R7-COMPOSITION-DOOR-4645.md; copy-report.py found nothing further to redact in them: 49 of the 57 sources carry a first-line disclosure of an earlier redaction, kept unchanged, and the other 8 are byte-equal, unredacted copies, for which copy-report.py writes none. #52's message is the 58th; copy-report.py redacted its one address-shaped token. Five copies are transformed and say so in their first line (door 4708's A4, PR-154): walked_reach's DOOR-4645.md (4 lines) and MAKER-4643.md (5), outage_surface's MAKER-4640.md (7), fixture_init's INVESTIGATE-4646.md (6) and tripwire_anchor's MAKER-4647.md (5) — after copy-report.py, 27 lines of the shape `<64 hex digits>  <path>` are prefixed with `[sha256 line, transformed at landing] ` by script, and each first line names the original's path, branch, commit and sha256. With that first paragraph and the prefixes removed each of the five is byte-equal to its original, and the other 52 copies are byte-equal to theirs. Not carried, 18 files: the units' plans and design reviews, the parent's browser and visual witnesses, the walked-reach records reviews and proposal (their subject is held, ruling 124), sms_help's public investigation, #53's plan and investigation, and a byte-prefix duplicate of the stored-holds bypass. The repository's person-data guard over every line of the 58 copies and of the appended text: 0 flagged.

The cut's recorded oracle: exchange/session-prepared-2026-09-25/reviewed-local-integration-r8-oracle.log reads "Exact source 0ae8471493caf1601b450aa4cb9a6fc67549a374" and "== RESULT: GREEN ✅ ==", and its closure record reads oracle_exit 0, source_clean true, finished 2026-09-28T07:47:12Z; it is the integrating Codex hand's record, not a door's. Vitest at 0ae84714 is the orchestrator's run on a dependency tree copied from another worktree with the same lock sha256 (exchange/session-prepared-2026-09-25/web-0ae84714-20260930/): "Test Files  11 passed (11)", "Tests  348 passed (348)", and the build "✓ built in 411ms". That log names its run directory, not a sha, and the run's worktree is gone; this landing's web/ tree is 0ae84714's (tree b9aab38b). CI on pull request 303 (closed on its door's refusal of one sentence of the records message, not of any product byte) was the first Linux and Python 3.12 run of this cut's product tree: at 1fa2dde9 all ten check runs other than the CI door (the door (libration-door), which reads completed/failure) read completed/success, both required checks among them, the six oracle shards taking 8m59s–12m28s by their own start and end times (read by the raw API at 08:39 IST). Pull request 304 was closed before its CI finished, for the sentence this one replaces. This pull request runs the same product tree — tree 4df45e6711a794485c1aabfc7c6d2ef6b4ee54d0 at #303's product head e94eab45, at #304's e4d79d8a and at this landing's product head — with the corrected records commit.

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

The landing checker over this cut (evals/check_landing.py --base origin/main --head HEAD): check_landing: ✓ all five checks clean — exit 0 over the records commit as first made, whose tree is 9acda54dcff6af175d3743503a1aac43b80268a7, this commit's own tree (53 commits, 120 paths; 32 digest claims added, 17 checkable and matching, 15 naming no path at head; person-data clean over 37230 added lines in 120 files); it ran again, exit 0, over the amended commit that carries this sentence, before the push, which was gated on that exit status.

Landing-Basis: founder 2026-09-30 · ruling 122 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), ruling 124 (the same file), rulings 89 64 (exchange/RULINGS_2026-09-24.md) · the review: landing door 4716 (dispatched by the orchestrator on this pushed cut; its report is carried by the next records part)
Co-Authored-By: Claude Fable 5.1 <[an address-shaped token the person-data guard refuses, redacted]>
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>
```

(The committed file is `S/4715/msg-r3-committed.txt`, `cmp`-equal to the builder's output. This transcription reproduces #304's unchanged text with the three replacements listed above.)

## Closure

- **The r3 worktree** stays in place for door 4716's re-check: `~/Work/.libration-platform-worktrees/land-l1-r3-2026-09-30`, on `claude/land-l1-r16-units-1-20-2026-09-30-r3` at the pushed head `de4f5830`. `status --porcelain --ignored` shows 0 lines.
- **The earlier worktrees** are in place and untouched: `land-l1-2026-09-30` at `1fa2dde9` and `land-l1-r2-2026-09-30` at `6b543c7e`. Both remote branches still read those shas.
- **Scratch** is only under `S/4715/`. New this round: `copy_all_r3.py`, `manifest_r3.py`, `build_msg_r3.py`, `msg-r3-*.txt`, `pr-body-r3.md`, `check_r3_*.txt`, `unittest_r3.txt`.
- **My container** `spine-intake-test-pg-4715` is absent and port 10216 is free. Other agents' containers were not touched.
- **W2** was not edited by me; its branch is at `ca85a7df`. C was only read.
- **Walls:** no push to `main`, no force-push, no merge, no walled path opened.
