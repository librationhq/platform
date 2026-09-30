*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4715 (L2, second cut)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 5 of 5 in that transcript.*

## Summary

L2 is cut a second time and open as pull request 307. It is not merged, and I did not wait for CI.

- **Pull request:** 307, https://github.com/librationhq/platform/pull/307, OPEN on base `main`. Checks read once: all nine pending (`gh pr checks` exit 8).
- **Branch pushed:** `claude/land-l2-r16-units-21-22-2026-09-30-r2`. `ls-remote` reads `1305f5325e67720d5364f158fe1dc202df6f1f79`.
- **Head (the records commit):** `1305f5325e67720d5364f158fe1dc202df6f1f79`, tree `9cba9f410dff8cd5b9ef50d86ea500dc5fa738a8`.
- **Product head:** `22509dff2d67029460a8d5b8ce4d3331c73a0a13`, tree `4f996bb033157aec6c88a20920e7f604aed918ca`. That is #306's product-head tree exactly. #54 is carried as `345d404153ba889ecbb60c2e1b8b428a602a402c`.
- **Base:** `origin/main` = `afa45e80d2417333176538d06afd7c9348f62e93`, unchanged.
- **C:** pinned at `47cb3ba1104eebc52d07196a63e96e06986dc132`, clean and equal to its remote. The four new records were read whole there:
  - door 4716's `L2-REPORT.md` (230 lines);
  - door 4704's `REPORT.md` (173 lines, sha256 `ef1c1f71…`);
  - the docket entry stamped 2026-09-30T04:16:26Z;
  - PR-167.
- **Ruling 123:** read whole on `main` (`exchange/RULINGS_2026-09-30.md`, lines 15–19).
- **Untouched:** #306's branch (still at `403aa7bb`) and its worktree `land-l2-2026-09-30`. No new backup ref was pushed.
- **Revert:**
  - before a merge, `gh pr close 307` (the orchestrator's act);
  - after a `--rebase` merge, `git revert --no-edit <landed #54>^..<landed records commit>`. Entry 14 carries #54's own revert path.

## What changed from #306

### The records commit's message

Every other sentence, the subject and the manifest rows are byte-identical to #306's.

1. **A1 of door 4704.**
   - Old: "each carried commit's last `cherry picked from commit` line names its stack sha (77475881, 66325fbb), both contained in origin/codex/governed-handoff-root-r3, and each carried commit's `git patch-id --stable` equals its stack commit's."
   - New: "each carried commit's last `cherry picked from commit` line names its stack sha; the originals 77475881 and 66325fbb are on origin/codex/governed-handoff-root-r3, and the carried copies are on this landing branch only; each carried commit's `git patch-id --stable` equals its stack commit's."
2. **Re-cut disclosure** (added after "…its own sha256 at this landing's product head."; a departure, see below).
   - New: "This is L2's second cut: pull request 306 (refs/pull/306/head = 403aa7bb) carried the same two commits, and each carried commit here has the same tree and the same `git patch-id --stable` as its counterpart there; landing door 4716 refused #306 on one finding, its B1: "#54 lands a re-binding of the named replay's source contract without ruling 123's "refusal recorded first", and the landing does not rest on ruling 123 at all." #306 was closed unmerged. Ruling 123 governs #54's re-binding (PR-167, in exchange/PRESUMED_RULINGS.md on the records branch at 47cb3ba1), and its conditions are set out below and in register entry 14. Door 4716's L2 report is exchange/session-prepared-2026-09-25/doors/l1-LANDING-DOOR-4716/L2-REPORT.md on the records branch at 47cb3ba1."
3. **#54's review chain gains ruling 123** (inserted after "Root did not build the candidate.").
   - New: "Under ruling 123, since #54 changes the bound file packages/spine/tests/stranger_capture.py and re-binds its digest in tools/stranger_sources.json: the ordinary door 4645 signed exactly 77475881; the refusal was recorded first, by the root's own run at 09:46:01 IST (exchange/DOCKET-2026-09-26.md on the records branch at 47cb3ba1, the entry stamped 2026-09-30T04:16:26Z) — with main's contract, "`tools/stranger.py`'s `check_source()` raised `Refused: source differs from reviewed contract: packages/spine/tests/stranger_capture.py`", and with the head's own contract "it PASSES"; bypass door 4704 ("I built none of #54"), charged only with ruling 123's question, answered "NO": "It binds no unreviewed bytes.", "The one moved digest, `d1fc9c4d…`, is the sha256 of `stranger_capture.py` at `77475881`, the exact commit ordinary door 4645 signed.", "It does not weaken the instrument." — and reproduced the refusal and the pass four ways, the carried head and 77475881 each with its own contract and with main's: "This reproduces the refusal and the pass the docket records.""
4. **Reviewer count.**
   - Old: "Each unit has two reviewers that built none of it, each saying so in its own words above."
   - New: "Each unit has at least two reviewers that built none of it, each saying so in its own words above."
   - Reason: #54 now has three (4645, the root, 4704).
5. **The ninth copy.**
   - Old: "Evidence, 8 new files, each copied from the records branch at bdbf3926 through copy-report.py (the same blob, 88cc30ac, at c7aad0fc and at bdbf3926):"
   - New: "Evidence, 9 new files. Eight are copied from the records branch at bdbf3926 through copy-report.py (the same blob, 88cc30ac, at c7aad0fc, at bdbf3926 and at 47cb3ba1):"
6. **The ninth copy, continued.**
   - Old: "and R9-RUNTIME-EVIDENCE-DOOR-4645.md. copy-report.py redacted nothing in them; all 8 are byte-equal to their sources: 4 of the 8 sources carry a first-line disclosure of an earlier redaction, kept unchanged, and the other 4 are unredacted,"
   - New: "and R9-RUNTIME-EVIDENCE-DOOR-4645.md. The ninth, bypass door 4704's report, is copied the same way from the records branch at 47cb3ba1, as evidence/doors/stranger-explain-verdict-2026-09-30/BYPASS-4704-ruling-123.md. copy-report.py redacted nothing in them; all 9 are byte-equal to their sources: 4 of the 9 sources carry a first-line disclosure of an earlier redaction, kept unchanged, and the other 5 are unredacted,"
7. **The guard count.**
   - Old: "person-data guard over every line of the 8 copies and of the appended text: 0 flagged."
   - New: "… of the 9 copies …"
8. **The register sentence.**
   - Old: "#54's instrument change (the capture's anchored verdict check, its four new tests and its re-bound digest; ruling 64)."
   - New: "#54's instrument change (the capture's anchored verdict check, its four new tests and its re-bound digest; rulings 64 and 123, with ruling 123's five conditions each set out with its evidence)."
9. **The backup times.** #306's sentence would be false for this cut.
   - Old: "before this landing's branch was created at 09:25:26 IST and its commits carried at 09:25:27 IST (the branch's reflog)."
   - New: "before #306's branch was created at 09:25:26 IST and carried at 09:25:27 IST, and before this cut's branch was created at 09:56:47 IST and carried at 09:56:48 IST (the branches' reflogs)."
10. **The checker sentence.**
    - Old: "…whose tree is 84fff75c7d99910cd0cd35ba84f25c4643717fee, this commit's own tree (3 commits, 17 paths; 0 digest claims added, 0 checkable; person-data clean over 885 added lines in 17 files)…"
    - New: "…whose tree is 9cba9f410dff8cd5b9ef50d86ea500dc5fa738a8, this commit's own tree (3 commits, 18 paths; 0 digest claims added, 0 checkable; person-data clean over 1064 added lines in 18 files)…"
11. **The basis trailer** (instruction (1), with one departure).
    - Old: "Landing-Basis: founder 2026-09-30 · ruling 122 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), ruling 124 (the same file), rulings 89 64 (exchange/RULINGS_2026-09-24.md) · the review: landing door 4716 (dispatched by the orchestrator on this pushed cut; its report is carried by the next records part)"
    - New: "Landing-Basis: founder 2026-09-30 · rulings 122 and 123 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), ruling 124 (the same file), rulings 89 64 (exchange/RULINGS_2026-09-24.md) · the review: landing door 4716 (dispatched by the orchestrator on this pushed cut; its report is carried by the next records part); the second door under ruling 123: bypass door 4704 (its report is carried in this records commit as evidence/doors/stranger-explain-verdict-2026-09-30/BYPASS-4704-ruling-123.md)"
- **Not added,** as instructed: any sentence on L1's #49 meeting ruling 123 in substance. That is left to the next records part.

### Register entry 14 (three changes; every other line byte-identical to #306's)

1. **Heading.** "(L2 #54; rulings 64 and 89)" became "(L2 #54; rulings 64, 89 and 123)".
2. **Old bullet:** "- **The doors:** ordinary door 4645: "Bounded SAFE at `77475881…`.", "independent checker, not this unit's maker", "This is a source/synthetic instrument signature only." — `…/DOOR-4645.md`. The root's bypass: "Bounded SAFE for the three-path…" and "Root did not build the candidate." — `…/BYPASS-HAND.md`."
3. **New bullets, replacing it:** the whole "**Ruling 123 — …**" bullet with its five numbered conditions, then "- **The other doors:** the root's bypass … Door 4645 besides its verdict: "independent checker, not this unit's maker", "This is a source/synthetic instrument signature only."". Both are verbatim under The register entry below.

### The log line
- Old: "## 2026-09-30 09:28 IST — landing: r16 units 21–22 (#54–#55 of codex/governed-handoff-root-r3); two unit doors, two bypasses and the R9 composition and runtime-evidence doors under evidence/; register entry 14; no ledger row moves — cut from main afa45e80…"
- New: "## 2026-09-30 09:58 IST — landing: r16 units 21–22 (#54–#55 of codex/governed-handoff-root-r3); two unit doors, two bypasses, the ruling-123 bypass door 4704 and the R9 composition and runtime-evidence doors under evidence/; register entry 14; no ledger row moves — cut from main afa45e80d2417333176538d06afd7c9348f62e93"
- The time was read from the clock ("2026-09-30 09:58 IST"). The door-4704 clause is a departure, see below.

### The pull-request body
1. **Added opening paragraph:** "L2's second cut. Pull request 306 … (PR-167), and this cut rests on them."
2. **Added after "Each carried commit's patch-id equals its stack commit's.":** "The originals `77475881` and `66325fbb` are on `origin/codex/governed-handoff-root-r3`; the carried copies are on this landing branch only."
3. **Under #54, added a "Ruling 123" sub-list:** the ordinary door 4645 at exactly `77475881`; the refusal recorded first, quoted; door 4704's "NO" with its quoted reasons and the path of the carried report.
4. **The backup sentence.** "This landing's branch was created at 09:25:26 IST and its commits carried at 09:25:27 IST." became "#306's branch was created at 09:25:26 IST and carried at 09:25:27; this cut's branch was created at 09:56:47 IST and carried at 09:56:48 IST."
5. **The register sentence** now names rulings 64 and 123, and the five conditions.
6. **The evidence sentence** now reads 9 copies (eight at `bdbf3926`, the ninth at `47cb3ba1`).
7. **The checks sentence.** "17 paths … (the same tree, `84fff75c`)" became "18 paths … (the same tree, `9cba9f41`)".
8. **The basis line** is the new trailer.
9. **The checkers sentence.** "Each unit here has two such checkers" became "at least two".
10. **Unchanged:** the merge sentence, which already names door 4716's re-check.

## Basis

**Verified from the bytes**
- `origin/main` = `afa45e80…`, before the cut and again right before the push.
- `gh pr list --state open … length` → `0`, both times.
- `gh pr view 306` → "CLOSED mergedAt=null closedAt=2026-09-30T04:15:59Z head=403aa7bb…". `refs/pull/306/head` = `403aa7bb`.
- **Door 4716's B1**, as quoted, is at `L2-REPORT.md:180`.
- **The docket entry** stamped 2026-09-30T04:16:26Z records the root's refusal run at 09:46:01 IST: with `main`'s contract (blob `39f736c64884`), "`tools/stranger.py`'s `check_source()` raised `Refused: source differs from reviewed contract: packages/spine/tests/stranger_capture.py`"; with the head's own contract, "it PASSES". The next docket entry, door 4704's NO, is stamped 04:25:08Z, so the ruling's order holds.
- **Door 4704's report:**
  - its answer is "NO" on its own line, with the quoted reasons;
  - its field-by-field comparison and the four-way reproduction table are as quoted in entry 14;
  - "## BLOCKING / **None.**" and verdict SAFE.
- **A1 measured:** `merge-base --is-ancestor` against `origin/codex/governed-handoff-root-r3` gives yes for `77475881` and `66325fbb`, and no for the carries `345d4041` and `22509dff`.
- **PR-167:** "ruling 123 governs #54's re-binding …; the cure is made in the ruling's own order".

**Found wrong:** the coordinator's message is paraphrase in two places, so I quoted the bytes instead.
- It quotes door 4704 as "NO — it binds no unreviewed bytes … the one moved digest is the sha256 …". The report writes "NO" on its own line, then "**It binds no unreviewed bytes.** The one moved digest, `d1fc9c4d…`, is the sha256 of …".
- Its trailer text "(its report is carried by the next records part)" for door 4704 is false here, because instruction (3) carries that report in this commit.

## The carry

**Worktree and cherry-pick**
- `git -C W2 worktree add -b claude/land-l2-r16-units-21-22-2026-09-30-r2 "~/Work/.libration-platform-worktrees/land-l2-r2-2026-09-30" origin/main` exited 0. Reflog: created 09:56:47 IST.
- `cherry-pick -x 0ae84714..66325fbb` exited 0, no conflict. Reflog: 09:56:48 IST.
- `rev-list --count origin/main..HEAD` = 2 (3 with the records commit).

**Identity**
- `345d4041`: `-x` names `77475881`; patch-id equal to the stack and to #306's `de2d3e64`; tree equal to #306's.
- `22509dff`: `-x` names `66325fbb`; patch-id equal to the stack and to #306's `8b199649`; tree equal to #306's.

**Invariant, archmap, check_source**
- `git diff --quiet 66325fbb HEAD -- . ':(exclude)exchange' ':(exclude)evidence' ':(exclude)session/HANDOFF_LOG.md'` exited 0.
- `archmap --check`: "byte-equal to regeneration", exit 0.
- `check_source()`: "PASS — 14 files bound, 6 required ids", exit 0.

**Paths:** 7 product paths, as in #306, +455 −13. No sealed, walled or `web/` path.

## The records commit

**Evidence: 9 files**
- Copied by `S/4715/copy_l2r2.py` (`copy_l2.py` with the r2 worktree and a ninth entry) through `copy-report.py`: blob `88cc30ac` at `c7aad0fc`, `bdbf3926` and `47cb3ba1`.
- The eight of #306 come from `bdbf3926`. Their blobs are the same at `47cb3ba1` (8 of 8), and they are byte-equal to #306's copies (8 of 8).
- The ninth comes from `47cb3ba1`: `exchange/session-prepared-2026-09-25/doors/stranger-explain-verdict-BYPASS-DOOR-4704/REPORT.md` → `evidence/doors/stranger-explain-verdict-2026-09-30/BYPASS-4704-ruling-123.md`. It is 173 lines, sha256/16 `ef1c1f713099980e`, byte-equal to its source.
- Redactions: 0. Digest-claim lines: 0. Person-data: 0.

**Appended files**
- `exchange/CHECKER_CHANGES.md`: +20 −0, 281 lines, sha256/16 `c177d62c799b6b07`; 77909 → 84176 bytes, `main`'s bytes a prefix.
- `session/HANDOFF_LOG.md`: +2 −0, 1526 lines, sha256/16 `17c2454d56d9d714`; 124939 → 125269 bytes, `main`'s bytes a prefix. The line is quoted under What changed from #306.

**Unchanged from #306:** the other 8 evidence files and the 7 product files, with the line counts and sha256/16 in my #306 report.

## The register entry

Appended verbatim after entry 13. All 30 quotations were checked verbatim against the sources and the docket by script.

## 14 · 2026-09-30 — the named replay reads the published verifier's one anchored conclusion, wherever its explanation puts it, and re-binds its own capture file (L2 #54; rulings 64, 89 and 123)

- **What changed:** three paths (+126 −9 by numstat).
  - `packages/spine/tests/stranger_capture.py` (+27 −8): a `verifier_verdict(stdout, returncode, expected)` helper (lines 49–66 at this landing's head, 18 lines by `ast`) replaces the four `stdout.startswith(…)` checks in the capture's completion, retained-export validation and additional-verification paths.
  - `packages/spine/tests/test_stranger.py` (+98 −0): the module holds 30 tests on `main` and 34 at this landing's product head (`def test_` counted in each); ordinary door 4645: "Removing the single additive block restores the entire old file byte-for-byte." and "No old test was weakened or replaced."
  - `tools/stranger_sources.json` (+1 −1): in door 4645's words, "only the capture-file digest changes, from `110d6ddd7b510bce9d4134955b7a4a6dea3334f8a31a928b8a72feff9dafcbe1` to `d1fc9c4d31d0e7c44cd83ace1a497d89f47e6f3103e3a2b94f18925191a51f14`"; `check_source()` passes at this landing's product head with that digest, which is the file's own sha256 there.
  - What is refused now that was not, and accepted now that was refused — door 4645: "Missing, duplicate, contradictory, malformed or invented-layer conclusions fail."; "Additional-original verification also uses it and requires `head pinned and reached` on the returned GREEN conclusion itself; a diagnostic elsewhere cannot supply the pin assertion."; and a lawful conclusion preceded by the verifier's `--explain` diagnostics, which the old prefix check refused, is accepted. The root's bypass measured it on 24 synthetic observations: "On0ae, eight of24 desired outcomes hold." and "On774, all24 desired outcomes hold: all eight lawful observations accepted, all16 malformed/conflicting observations refused."
- **Why:** the named replay's first actual run failed on a false refusal; the runtime-evidence door 4645 records it as "evidence_complete=false with `Refused: original CLI outcome does not match control`", and door 4645 gives the cause: "Checking whether the entire stdout begins with GREEN/RED contradicts that real CLI behavior." The replay run at the cut after this repair is recorded by the same runtime-evidence door: "Stage1 tests_complete/evidence_complete are true; ceremony_complete is false and resource_cleanup remains unmeasured in the original instrument."
- **Commit:** maker 4651 made `77475881` on `0ae84714` (`evidence/makers/stranger-explain-verdict-2026-09-30/MAKER-4651.md`); the stack commit is the same sha, carried as L2's #54 and found on `main` by its `cherry picked from commit 77475881…` line.
- **Ruling 123 — this is a re-binding of a bound file (`packages/spine/tests/stranger_capture.py` is one of the fourteen files `tools/stranger_sources.json` binds), so its five conditions, each with its evidence:**
  1. **The changed file signed by an ordinary door:** door 4645, "Bounded SAFE at `77475881def7f3594806c7e94623d0ab50b100c8`." — `evidence/doors/stranger-explain-verdict-2026-09-30/DOOR-4645.md`.
  2. **One digest per changed bound file:** one. Of #54's three paths only `stranger_capture.py` is bound; bypass door 4704 compared `0ae84714`'s contract with `77475881`'s field by field: "top-level keys, `reviewed_base` (`ac26388c`), the 6 `required_ids` and the 14 names (in order) are all equal" and "exactly one digest differs: `stranger_capture.py` `110d6ddd7b51…` → `d1fc9c4d31d0…`".
  3. **The refusal recorded first:** the root's own run at 09:46:01 IST, recorded in `exchange/DOCKET-2026-09-26.md` on the records branch `claude/checkpoint-continuation-20260923` (the entry stamped 2026-09-30T04:16:26Z, read at `47cb3ba1`): at L2's product head with `main`'s contract (blob `39f736c64884`) written over the head's, "`tools/stranger.py`'s `check_source()` raised `Refused: source differs from reviewed contract: packages/spine/tests/stranger_capture.py`"; with the head's own contract, "it PASSES". Bypass door 4704 reproduced the refusal and the pass four ways (the carried head and `77475881`, each with its own contract and with `main`'s): "This reproduces the refusal and the pass the docket records." The refusal (04:16:26Z) precedes door 4704's NO (docket, 04:25:08Z).
  4. **A second door, charged only with "does this bind unreviewed bytes or weaken the instrument?", answering NO in writing:** bypass door 4704 ("I built none of #54"), `exchange/session-prepared-2026-09-25/doors/stranger-explain-verdict-BYPASS-DOOR-4704/REPORT.md` on the records branch at `47cb3ba1`, carried as `evidence/doors/stranger-explain-verdict-2026-09-30/BYPASS-4704-ruling-123.md`. Its answer: "NO". "It binds no unreviewed bytes." "The one moved digest, `d1fc9c4d…`, is the sha256 of `stranger_capture.py` at `77475881`, the exact commit ordinary door 4645 signed." "It does not weaken the instrument." Its blocking findings: "**None.**"
  5. **A register entry, a revert path and the digest:** this entry; the revert and the digest below.
- **The other doors:** the root's bypass: "Bounded SAFE for the three-path explanation-verdict repair at 77475881def7f3594806c7e94623d0ab50b100c8, parent 0ae8471493caf1601b450aa4cb9a6fc67549a374." and "Root did not build the candidate." — `evidence/doors/stranger-explain-verdict-2026-09-30/BYPASS-HAND.md`. Door 4645 besides its verdict: "independent checker, not this unit's maker", "This is a source/synthetic instrument signature only."
- **Disclosed ceiling (door 4645's words):** "The declared boundary is conclusion framing and expected exit status, not a new cryptographic verifier or a complete English-message grammar."
- **Revert:** `git revert` of the landed #54. The maker: "An additive revert of `77475881def7f3594806c7e94623d0ab50b100c8` restores the known prefix false refusal; none was executed."; door 4645: "The proposed additive revert restores the known false refusal; it is not a recommended safe operational state or authorization to rewrite history." and "Restoring that one digest restores the complete old JSON contract." The revert has not been run.
- **Digest:** the next digest after the landing.

## Checks

**check_landing, first-made commit** (tree `9cba9f41`)
- Exit 0: "3 commit(s) 18 path(s)", five ✓, "✓ all five checks clean".
- Its figures were parsed by script into the checker sentence.

**check_landing, final commit; the push was gated on exit 0, the clean line, and `main` = `afa45e80`**

```
check_landing exit=0
check_landing: base origin/main  head HEAD  3 commit(s)  18 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 3 commit(s), parsed by `git interpret-trailers --parse`
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 1064 added line(s) in 18 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean
 * [new branch]        claude/land-l2-r16-units-21-22-2026-09-30-r2 -> claude/land-l2-r16-units-21-22-2026-09-30-r2
push exit=0
```

**The rest**
- **`check_landing --message`** exited 0, printing "founder 2026-09-30 · rulings 122 and 123 …". The trailers parse as `Landing-Basis`, `Co-Authored-By`, `Claude-Session`, `Co-Authored-By`. The committed message equals the final draft (`cmp` exit 0).
- **Paths:** 7 product, 7 `evidence/doors`, 2 `evidence/makers`, `CHECKER_CHANGES.md`, `HANDOFF_LOG.md` = 18.
- **Byte-prefixes:** both True.
- **Person-data guard** over the 11 records paths' added text: 609 lines, 0 flagged, 0 account-name, 0 claim-shaped.
- **archmap:** exit 0.
- **Tests:** worker 4715, from the r2 root via `os.chdir`: `python3 -B -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii` → "Ran 27 tests in 25.851s", "OK", exit 0. My container was absent before and after.
- **Message quotations:** 32 extracted. 30 are verbatim in the sources, the docket or door 4716's report; rule 28's is verbatim modulo line-wrap. The other 2 are reflog wording and the message quoting itself.
- **The pull request:** `gh pr create` printed https://github.com/librationhq/platform/pull/307 and exited 0.

## The message and the body

**The records commit's message** (`git log -1 --format=%B 1305f532`, equal to `S/4715/l2r2-msg-committed.txt`)
- It is #306's message (verbatim in my #306 report) with exactly the eleven replacements listed under What changed from #306, applied by `S/4715/build_msg_l2r2.py`, which asserts one match per replacement.
- The resulting account paragraphs, the unchanged manifest header and rows, the checker sentence and the trailer paragraph are as quoted there. The 7 manifest rows are byte-identical to #306's.
- Its new trailer paragraph, verbatim:

```
Landing-Basis: founder 2026-09-30 · rulings 122 and 123 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), ruling 124 (the same file), rulings 89 64 (exchange/RULINGS_2026-09-24.md) · the review: landing door 4716 (dispatched by the orchestrator on this pushed cut; its report is carried by the next records part); the second door under ruling 123: bypass door 4704 (its report is carried in this records commit as evidence/doors/stranger-explain-verdict-2026-09-30/BYPASS-4704-ruling-123.md)
Co-Authored-By: Claude Fable 5.1 <[an address-shaped token the person-data guard refuses, redacted]>
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>
```

**The body** (`S/4715/l2r2-pr-body.md`) is #306's body with the ten changes listed above, applied by asserted replacement. It keeps the merge-conditions paragraph and ends with the merge sentence naming door 4716's re-check, then the attribution line.

## What I did not do, and where I departed

**Not done, as required**
- No merge, no wait, no poll.
- No push to `main`, no force-push.
- No touch of #306's branch or worktree. No new backup push.
- No sentence on L1's #49 (left to the next records part).

**Departures, each because the instructed text would be false or silent**
1. **The trailer's door-4704 parenthesis** names this commit's evidence path, not "the next records part", because this commit carries the report (instruction (3)).
2. **A re-cut disclosure sentence** was added to the message. The records should not be silent about #306; this matches L1's r2/r3 practice.
3. **The backup sentence** now carries #306's times and this cut's measured times. #306's wording ("this landing's branch was created at 09:25:26") would be false for this cut.
4. **"Each unit has two reviewers"** became "at least two": #54 now has three.
5. **The log line** adds "the ruling-123 bypass door 4704". The brief's fixed wording ("two unit doors, two bypasses and the R9 … doors") would under-count the carried door reports.

**Not run:** `test_tenancy_guard` and `test_suite_integrity`, as for #306. The brief allows two modules. Door 4651's run of #55 included both, and the R9 oracle is GREEN.

## Could not verify

- **The doors' and makers' own runs** (door 4704 ran none by its brief). Read, not re-run.
- **#307's CI:** pending at my single read.
- **Hold-close by paraphrase:** a marker scan cannot see it.
- **Whether reused ids** are one agent.

## Closure

- **The r2 worktree** stays in place for door 4716's re-check: `~/Work/.libration-platform-worktrees/land-l2-r2-2026-09-30`, on `claude/land-l2-r16-units-21-22-2026-09-30-r2` at the pushed head `1305f532`. `status --porcelain --ignored` shows 0 lines.
- **#306's worktree** `land-l2-2026-09-30` is left in place at `403aa7bb`, and its remote branch is unchanged.
- **Scratch** is only under `S/4715/`. New this round: `l2r2src/`, `l2src/doors/stranger-explain-verdict-BYPASS-DOOR-4704/`, `copy_l2r2.py`, `register_entry_14_r2.md`, `build_msg_l2r2.py`, `l2r2-msg-*.txt`, `l2r2-pr-body*.{md,json}`, `check_l2r2_*.txt`, `unittest_l2r2.txt`, `C_PIN_L2R2`.
- **My container** `spine-intake-test-pg-4715` is absent. Other agents' containers were not touched.
- **W2** was not edited by me. C was only read (pin `47cb3ba1`).
- **Walls:** no walled path was opened, and nothing was read from the vault.
