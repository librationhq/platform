*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4715 (L2)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 4 of 4 in that transcript.*

## Summary

L2 is cut and open as pull request 306, not merged; I did not wait for CI.

- **Pull request:** 306, https://github.com/librationhq/platform/pull/306, OPEN on base `main`. Checks read once: all nine pending.
- **Branch pushed:** `claude/land-l2-r16-units-21-22-2026-09-30`. `ls-remote` reads `403aa7bb62f216f4212c0c666f9f0141a197476a`.
- **Head (the records commit):** `403aa7bb62f216f4212c0c666f9f0141a197476a`, tree `84fff75c7d99910cd0cd35ba84f25c4643717fee`.
- **Product head:** `8b1996495ad7d25970cd037a87fcb54bebb2627a` (#55). #54 is carried as `de2d3e642bb20c927f6a4a12f888a97bb78e4bdb`.
- **Base:** `origin/main` = `afa45e80d2417333176538d06afd7c9348f62e93`.
- **C's pin:** `bdbf3926754d3deb48fe650cbd2a03431e063da0` (clean). Every report was read and copied at that pin.
- **Backup ref pushed:** `codex/as-recorded-ledger-4650`, at `7ef5c855734d926c152624986eb66adfa2ca677c`. Its remote-tracking reflog records "update by push" at 09:25:17 IST. That is before this landing's branch was created (09:25:26 IST) and its carry (09:25:27 IST).
- **Revert:** before a merge, `gh pr close 306` (the orchestrator's act). After a `--rebase` merge, `git revert --no-edit <landed #54>^..<landed records commit>`; entry 14 carries #54's own revert path.

## Basis

**Verified from the bytes**
- `git -C W2 fetch origin` exited 0. `origin/main` = `afa45e80d2417333176538d06afd7c9348f62e93`, 53 commits over `6192c2f3` with 0 merges.
- `gh pr list --state open … length` → `0`, at the start and again before the push.
- **`main`'s push CI on `afa45e80`, by the raw API at 09:23 IST:**
  - `success-condition (the oracle)` completed/success (03:41:44Z);
  - shards 1–6 and `console witnesses (vitest)` completed/success;
  - `AI code review (advisory)` completed/skipped;
  - no `the deterministic checker` run, as the brief says.
- The candidate `codex/governed-handoff-root-r3` is at `e07a3e9b81acc8e178f1fb1473628ac00dc64145`, locally and on the remote. Stack #54 = `77475881`, #55 = `66325fbb` (from `rev-list --reverse ac26388c..8e9a12da`).
- **The precedent.** `main`'s L1 records commit `afa45e80` has a message byte-equal to my #305 message (`cmp` exit 0) and tree `9acda54d`.
- **Door 4716's reports:** `P/doors/l1-LANDING-DOOR-4716/REPORT.md` and `RECHECK-REPORT.md`, both at the pin. I read the re-check whole (236 lines; SAFE, no blocking). Its A1 and A2 are applied here:
  - L2 quotes rule 28 whole, proviso included;
  - L2 gives measured push times, not "pushed at this landing".
- **Every report the brief names exists at the pin, and each verdict and independence phrase the brief quotes is verbatim in it:**
  - #54's door 4645: "This is a source/synthetic instrument signature only";
  - #54's bypass: "Root did not build the candidate";
  - #55's door 4651: "I did not build PR52";
  - the R9 composition door: "SAFE for source composition only", exact `66325fbb`, tree `260bdbaf…`.
- **`7ef5c855`:** on no remote ref before step 1. Local `codex/as-recorded-ledger-4650` (and `…-door-4651`) hold it. `git patch-id --stable` of `66325fbb` equals `7ef5c855`'s: `87aed2946ecd936c3fb10140e1ab38f3eb61038b`.
- **The oracle:** the log and closure read exactly as the brief says.
- **Web:** the tree is `b9aab38b` at the cut and at `main`, as the brief says.

**Found wrong:** nothing in the brief.
- Its "the orchestrator read it green at 09:22 IST" is not something I can observe; my own read at 09:23 IST agrees.
- The coordinator's "the three L1 worktrees and local branches are removed" I did not check.

## The carry

**Worktree and cherry-pick**
- `git -C W2 worktree add -b claude/land-l2-r16-units-21-22-2026-09-30 "~/Work/.libration-platform-worktrees/land-l2-2026-09-30" origin/main` exited 0.
- `git -C WT cherry-pick -x 0ae84714..66325fbb` exited 0, no conflict.

**Identity**
- `rev-list --count origin/main..HEAD` = **2** (3 with the records commit).
- `de2d3e64`: its last `-x` line names `77475881`; patch-id EQUAL; in the remote stack ref.
- `8b199649`: its last `-x` line names `66325fbb`; patch-id EQUAL; in the remote stack ref.

**Invariant, archmap, check_source**
- `git diff --quiet 66325fbb HEAD -- . ':(exclude)exchange' ':(exclude)evidence' ':(exclude)session/HANDOFF_LOG.md'` exited 0.
- `archmap --check`: "byte-equal to regeneration", exit 0.
- **`check_source()` PASSES with the re-bound digest:** "14 files bound, 6 required ids; capture digest d1fc9c4d31d0e7c44cd83ace1a497d89f47e6f3103e3a2b94f18925191a51f14". The file's own sha256 at the head is `d1fc9c4d…`; on `main` the contract read `110d6ddd…`.

**Paths**
- 7 product paths, +455 −13 by numstat: 2 product source, 3 tests, 1 tools file, the derived map; 1 added, 6 modified.
- No sealed path, no walled path, no `web/` path. The `web/` tree is `b9aab38b` at `66325fbb`, `afa45e80` and the head.
- The landed product files' sha256 values equal the maker's frozen hashes: `ledger.py` `8df0449c…`, `console_api.py` `79b0e629…`, `test_ledger_as_recorded.py` `cb98d836…`, `ARCHITECTURE_MAP.md` `12a7cbb8…`.

| path | ± | lines | sha256/16 |
|---|---|---|---|
| `ARCHITECTURE_MAP.md` | +8 −3 | 1517 | `12a7cbb89210ff88` |
| `packages/spine/api/console_api.py` | +31 −1 | 3451 | `79b0e629f63b3c4c` |
| `packages/spine/console/ledger.py` | +82 −0 | 339 | `8df0449cb0d51a75` |
| `packages/spine/tests/stranger_capture.py` | +27 −8 | 569 | `d1fc9c4d31d0e7c4` |
| `packages/spine/tests/test_ledger_as_recorded.py` | +208 −0 | 208 | `cb98d8360d9db99b` |
| `packages/spine/tests/test_stranger.py` | +98 −0 | 707 | `092d8f2f83d84887` |
| `tools/stranger_sources.json` | +1 −1 | 27 | `4c27bd33c6fe8c9d` |

## The records commit

**Evidence: 8 files**
- Copied by `S/4715/copy_l2.py` through C's `copy-report.py`: the same blob, `88cc30ac`, at `c7aad0fc` and at `bdbf3926`.
- Redactions: 0 each. Transforms: none, since no source has a `<64 hex>  <path>` line.
- **All 8 are byte-equal to their sources at `bdbf3926`.** 4 sources begin with a first-line redaction disclosure, which is kept; the other 4 have none and needed none.
- Hold-close marker scan: 3 hits, all walls statements ("No sealed/vault/held lane/dossier/answers access…"; "No name-memory, vault or credential content was accessed.").

| source (`exchange/session-prepared-2026-09-25/…` at `bdbf3926`) | landed | lines | sha256/16 |
|---|---|---|---|
| `doors/stranger-explain-verdict-DOOR-4645.md` | `evidence/doors/stranger-explain-verdict-2026-09-30/DOOR-4645.md` | 61 | `d9910fbdca8d92f6` |
| `doors/stranger-explain-BYPASS-root.md` | `evidence/doors/stranger-explain-verdict-2026-09-30/BYPASS-HAND.md` | 29 | `fb36369048e33657` |
| `makers/stranger-explain-verdict-CURE-4651.md` | `evidence/makers/stranger-explain-verdict-2026-09-30/MAKER-4651.md` | 51 | `1d35eaf1d0aa120b` |
| `doors/as-recorded-ledger-DOOR-4651.md` | `evidence/doors/as-recorded-ledger-2026-09-30/DOOR-4651.md` | 68 | `aa37852b24e7f836` |
| `doors/as-recorded-ledger-BYPASS-root.md` | `evidence/doors/as-recorded-ledger-2026-09-30/BYPASS-HAND.md` | 15 | `426845812077a6ee` |
| `makers/as-recorded-ledger-MAKER-4650.md` | `evidence/makers/as-recorded-ledger-2026-09-30/MAKER-4650.md` | 54 | `18155b87cbe489a6` |
| `doors/reviewed-local-integration-r9-DOOR-4645.md` | `evidence/doors/r16-part2-2026-09-30/R9-COMPOSITION-DOOR-4645.md` | 74 | `68ef73b292e3085b` |
| `doors/r9-runtime-evidence-DOOR-4645.md` | `evidence/doors/r16-part2-2026-09-30/R9-RUNTIME-EVIDENCE-DOOR-4645.md` | 62 | `24957da60e04a532` |

**Register and log**
- `exchange/CHECKER_CHANGES.md`: +14 −0, 275 lines, sha256/16 `8da06ee03bb6b9eb`; 77909 → 81927 bytes, `main`'s bytes a prefix. Entry 14 follows entry 13.
- `session/HANDOFF_LOG.md`: +2 −0, 1526 lines, sha256/16 `90cabbc6bf036f8f`; 124939 → 125236 bytes, `main`'s bytes a prefix. The time was read from `TZ=Asia/Kolkata date` → "2026-09-30 09:28 IST":
  `## 2026-09-30 09:28 IST — landing: r16 units 21–22 (#54–#55 of codex/governed-handoff-root-r3); two unit doors, two bypasses and the R9 composition and runtime-evidence doors under evidence/; register entry 14; no ledger row moves — cut from main afa45e80d2417333176538d06afd7c9348f62e93`
- Nothing else: no ledger row, no canon, no product path in the records commit.

## The register entry

Appended verbatim after entry 13 (one blank line before it). All 19 quotations were checked verbatim against the sources by script.

## 14 · 2026-09-30 — the named replay reads the published verifier's one anchored conclusion, wherever its explanation puts it, and re-binds its own capture file (L2 #54; rulings 64 and 89)

- **What changed:** three paths (+126 −9 by numstat).
  - `packages/spine/tests/stranger_capture.py` (+27 −8): a `verifier_verdict(stdout, returncode, expected)` helper (lines 49–66 at this landing's head, 18 lines by `ast`) replaces the four `stdout.startswith(…)` checks in the capture's completion, retained-export validation and additional-verification paths.
  - `packages/spine/tests/test_stranger.py` (+98 −0): the module holds 30 tests on `main` and 34 at this landing's product head (`def test_` counted in each); ordinary door 4645: "Removing the single additive block restores the entire old file byte-for-byte." and "No old test was weakened or replaced."
  - `tools/stranger_sources.json` (+1 −1): in door 4645's words, "only the capture-file digest changes, from `110d6ddd7b510bce9d4134955b7a4a6dea3334f8a31a928b8a72feff9dafcbe1` to `d1fc9c4d31d0e7c44cd83ace1a497d89f47e6f3103e3a2b94f18925191a51f14`"; `check_source()` passes at this landing's product head with that digest, which is the file's own sha256 there.
  - What is refused now that was not, and accepted now that was refused — door 4645: "Missing, duplicate, contradictory, malformed or invented-layer conclusions fail."; "Additional-original verification also uses it and requires `head pinned and reached` on the returned GREEN conclusion itself; a diagnostic elsewhere cannot supply the pin assertion."; and a lawful conclusion preceded by the verifier's `--explain` diagnostics, which the old prefix check refused, is accepted. The root's bypass measured it on 24 synthetic observations: "On0ae, eight of24 desired outcomes hold." and "On774, all24 desired outcomes hold: all eight lawful observations accepted, all16 malformed/conflicting observations refused."
- **Why:** the named replay's first actual run failed on a false refusal; the runtime-evidence door 4645 records it as "evidence_complete=false with `Refused: original CLI outcome does not match control`", and door 4645 gives the cause: "Checking whether the entire stdout begins with GREEN/RED contradicts that real CLI behavior." The replay run at the cut after this repair is recorded by the same runtime-evidence door: "Stage1 tests_complete/evidence_complete are true; ceremony_complete is false and resource_cleanup remains unmeasured in the original instrument."
- **Commit:** maker 4651 made `77475881` on `0ae84714` (`evidence/makers/stranger-explain-verdict-2026-09-30/MAKER-4651.md`); the stack commit is the same sha, carried as L2's #54 and found on `main` by its `cherry picked from commit 77475881…` line.
- **The doors:** ordinary door 4645: "Bounded SAFE at `77475881def7f3594806c7e94623d0ab50b100c8`.", "independent checker, not this unit's maker", "This is a source/synthetic instrument signature only." — `evidence/doors/stranger-explain-verdict-2026-09-30/DOOR-4645.md`. The root's bypass: "Bounded SAFE for the three-path explanation-verdict repair at 77475881def7f3594806c7e94623d0ab50b100c8, parent 0ae8471493caf1601b450aa4cb9a6fc67549a374." and "Root did not build the candidate." — `evidence/doors/stranger-explain-verdict-2026-09-30/BYPASS-HAND.md`.
- **Disclosed ceiling (door 4645's words):** "The declared boundary is conclusion framing and expected exit status, not a new cryptographic verifier or a complete English-message grammar."
- **Revert:** `git revert` of the landed #54. The maker: "An additive revert of `77475881def7f3594806c7e94623d0ab50b100c8` restores the known prefix false refusal; none was executed."; door 4645: "The proposed additive revert restores the known false refusal; it is not a recommended safe operational state or authorization to rewrite history." and "Restoring that one digest restores the complete old JSON contract." The revert has not been run.
- **Digest:** the next digest after the landing.

## Checks

**Backup branch, before the push**
- `codex/as-recorded-ledger-4650` carries 1 commit over `0ae84714` and 4 product paths (map, `console_api.py`, `ledger.py`, the new test).
- Person-data over 329 added lines: 0 flagged, 0 account-name. Commit message: 0 and 0.
- Push: `* [new branch] codex/as-recorded-ledger-4650`, exit 0.
- `ls-remote` → `7ef5c855…`, and the ancestry check gives rc 0.

**The doored-bytes manifest**
- `S/4715/manifest_l2.py` (`manifest.py` with inventory units 21–22 and the L2 worktree): "files=7 identical=6 main=0 multi=0 generated=1 unexplained=0 sum=7"; "picks=2 carried=2 unmapped_picks=[]"; "per-commit hunk mismatches outside the map: 0".
- The counts sum to 7, the number of product files changed.

**check_landing, first-made commit** (tree `84fff75c`)
- `python3 -B <WT>/evals/check_landing.py --base origin/main --head HEAD` exited 0, "3 commit(s) 17 path(s)", five ✓, "✓ all five checks clean".
- Its figures were parsed by script into the checker sentence.

**check_landing, final commit; the push was gated on exit 0, the clean line, and `main` = `afa45e80`**

```
check_landing exit=0
check_landing: base origin/main  head HEAD  3 commit(s)  17 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 3 commit(s), parsed by `git interpret-trailers --parse`
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 885 added line(s) in 17 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean
 * [new branch]        claude/land-l2-r16-units-21-22-2026-09-30 -> claude/land-l2-r16-units-21-22-2026-09-30
push exit=0
```

**The rest**
- `check_landing --message` exited 0. The trailers parse as `Landing-Basis`, `Co-Authored-By`, `Claude-Session`, `Co-Authored-By`. The committed message equals the final draft (`cmp` exit 0).
- **Paths:** 7 product, 6 `evidence/doors`, 2 `evidence/makers`, `CHECKER_CHANGES.md`, `HANDOFF_LOG.md` = 17.
- **Byte-prefixes (`startswith`):** both True.
- **Person-data guard** over the 10 records paths' added text: 430 lines, 0 flagged, 0 account-name, 0 claim-shaped.
- **archmap:** exit 0.
- **Tests:** worker 4715, from the L2 root via `os.chdir`: `python3 -B -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii` → "Ran 27 tests in 25.725s", "OK", exit 0. My container was absent before and after.
- **Message quotations:** 23 found by script. 20 are verbatim in the sources. Ruling 28's is verbatim modulo the file's line-wrap. The other 3 are a check-run name, a reflog message and the message quoting itself.
- **The pull request:** `gh pr create` printed https://github.com/librationhq/platform/pull/306 and exited 0.
- **`gh pr checks 306`, read once:** exit 8. Nine runs pending: vitest, shards 1–6, "the deterministic checker", "the door (libration-door)".

## The message and the body

**The records commit's message, verbatim** (`git log -1 --format=%B 403aa7bb`):

```
land: r16 units 21–22 — the named replay's explained verdict and the stored-time ledger read (rulings 89, 122)

L2 of the product candidate (ruling 122: the candidate lands on green under ruling 89, in dependency order; investigator 4705's landing plan as door 4708's cures amended it, PR-149 and PR-154). Commits #54 and #55 of codex/governed-handoff-root-r3 (#n counted over git rev-list --reverse ac26388c..8e9a12da) are cherry-picked with -x onto main at afa45e80: 2 commits, no conflict; each carried commit's last `cherry picked from commit` line names its stack sha (77475881, 66325fbb), both contained in origin/codex/governed-handoff-root-r3, and each carried commit's `git patch-id --stable` equals its stack commit's. The landed product tree is the cut 66325fbb's exactly outside exchange/, evidence/ and session/HANDOFF_LOG.md (git diff --quiet 66325fbb HEAD with those three excluded: exit 0). 7 product paths (git diff --name-only origin/main..HEAD before this commit: 2 product source, 3 tests, 1 tools file and the derived map; 1 added, 6 modified; +455 −13 by numstat); no sealed path, no walled path; tools/archmap.py --check exit 0; tools/stranger.py's check_source() PASS, 14 files bound, the capture file bound at d1fc9c4d31d0e7c44cd83ace1a497d89f47e6f3103e3a2b94f18925191a51f14, its own sha256 at this landing's product head.

The two units of exchange/session-prepared-2026-09-25/local-integration-inventory-r16.json (units 21 and 22; the records branch claude/checkpoint-continuation-20260923, read at bdbf3926), each review in its report's own words. stranger_explanation_verdict_cure, #54 (77475881, the stack commit is the signed commit): maker 4651; ordinary door 4645, "Bounded SAFE at `77475881def7f3594806c7e94623d0ab50b100c8`.", "independent checker, not this unit's maker", "This is a source/synthetic instrument signature only."; the root's bypass, "Bounded SAFE for the three-path explanation-verdict repair at 77475881def7f3594806c7e94623d0ab50b100c8, parent 0ae8471493caf1601b450aa4cb9a6fc67549a374.", "Root did not build the candidate." bounded_as_recorded_ledger, #55 (66325fbb, whose patch-id equals the signed 7ef5c855's, 87aed2946ecd936c3fb10140e1ab38f3eb61038b): maker 4650; ordinary door 4651, "SAFE within the bounded stored-timestamp ledger specification", "at exact `7ef5c855734d926c152624986eb66adfa2ca677c` against base `0ae8471493caf1601b450aa4cb9a6fc67549a374`", "I did not build PR52"; door 4651 is #54's maker, and its report says so of its own signature: "This signature does not review my own PR51"; the root's bypass, "Bounded semantic checks pass at7ef5c855734d926c152624986eb66adfa2ca677c, base0ae8471493caf1601b450aa4cb9a6fc67549a374.", "Root did not build the unit." The R9 composition door 4645 signed this landing's cut exactly: "**SAFE for source composition only**, exact `66325fbbc8fe63315f4b5d1f0b1a435d8de3d5c1`, tree `260bdbaf3c95e88029760b3592192b4e0f148806`."; in its own words, "I made neither PR51 nor PR52", and, as #54's ordinary door, "PR51's ordinary signature is my earlier exact774 source/synthetic review"; it is also #41's maker (landed in L1) and says so: "I previously made the accessibility matrix, so its substantive claims are explicitly excluded from this signature". The R9 runtime-evidence door 4645: "SAFE as a bounded independent audit of the retained R9 oracle and completed Stage1 evidence at66325fbbc8fe63315f4b5d1f0b1a435d8de3d5c1.", "Stage1 tests_complete/evidence_complete are true; ceremony_complete is false and resource_cleanup remains unmeasured in the original instrument." Each unit has two reviewers that built none of it, each saying so in its own words above.

Evidence, 8 new files, each copied from the records branch at bdbf3926 through copy-report.py (the same blob, 88cc30ac, at c7aad0fc and at bdbf3926): evidence/doors/stranger-explain-verdict-2026-09-30/DOOR-4645.md and BYPASS-HAND.md, evidence/makers/stranger-explain-verdict-2026-09-30/MAKER-4651.md, evidence/doors/as-recorded-ledger-2026-09-30/DOOR-4651.md and BYPASS-HAND.md, evidence/makers/as-recorded-ledger-2026-09-30/MAKER-4650.md, and evidence/doors/r16-part2-2026-09-30/R9-COMPOSITION-DOOR-4645.md and R9-RUNTIME-EVIDENCE-DOOR-4645.md. copy-report.py redacted nothing in them; all 8 are byte-equal to their sources: 4 of the 8 sources carry a first-line disclosure of an earlier redaction, kept unchanged, and the other 4 are unredacted, for which copy-report.py writes none. None carries a `<64 hex digits>  <path>` line, so none is transformed. The repository's person-data guard over every line of the 8 copies and of the appended text: 0 flagged.

The cut's recorded oracle: exchange/session-prepared-2026-09-25/reviewed-local-integration-r9-oracle.log reads "Exact source 66325fbbc8fe63315f4b5d1f0b1a435d8de3d5c1" and "== RESULT: GREEN ✅ ==", and reviewed-local-integration-r9-closure.json reads oracle_exit 0, source_clean true, finished 2026-09-28T08:54:43.840125Z; it is the integrating Codex hand's record, and the R9 runtime-evidence door above audited it. L2 changes no path under web/: the web/ tree is b9aab38b at the cut 66325fbb, at main's afa45e80 and at this landing's head. Vitest's evidence for that tree is L1's CI: "console witnesses (vitest)" read completed/success at L1's pull-request head de4f5830 and on main's push CI at afa45e80 (read by the raw API at 09:29 IST); this pull request's CI runs it again.

Register entry 14 is appended to exchange/CHECKER_CHANGES.md, main's bytes a byte-prefix: #54's instrument change (the capture's anchored verdict check, its four new tests and its re-bound digest; ruling 64). #55 changes no checker, gate, guard, workflow or tools/ file (its four paths: the ledger read, its route, a new test module and the derived map), so it gets no entry. No ledger row moves: exchange/CAPABILITY_LEDGER.md is untouched. session/HANDOFF_LOG.md gains one entry line after a blank line.

The backup ref: 7ef5c855, #55's signed maker commit, was on no remote ref; codex/as-recorded-ledger-4650, the local branch holding it, was pushed from the product checkout's object store at 09:25:17 IST (its remote-tracking ref's reflog, "update by push"), before this landing's branch was created at 09:25:26 IST and its commits carried at 09:25:27 IST (the branch's reflog). 77475881 is itself the stack commit #54.

The carried commits keep their makers' trailers — each `Landing-Basis` there is the maker's own dated declaration at the time it was made (2 of 2 say `unattended`, 2 of 2 say pending, counted with git interpret-trailers --parse), and each `-x` line names the candidate's sha; this landing's own basis and review are on this records commit. Merged by --rebase, as L1 was (its 53 commits stand one by one on main from 6192c2f3 to afa45e80), where exchange/THE_HANDOFF.md §4.6 and scripts/land.sh say --squash (PR-149 (5)), so that each carried commit keeps its own trailers and -x line; the landed shas are assigned by the rebase merge. Two statements depend on how the merge is made, and both are disclosed: "Merged by --rebase" holds only if the live turn merges with --rebase (a --squash would fold away the -x lines); and §4.6 (3)'s letter reads a libration-door COMMENT as a refusal, while this landing's merge conditions (PR-157 (4), in exchange/PRESUMED_RULINGS.md on the records branch at 4f71ecb5) rest on ruling 89, in which the CI door is advisory, and on ruling 28 (rule 28 of exchange/STANDING_AUTHORITY.md), under which "A checker that **cannot** judge is recorded as could-not-judge and does not block, provided the oracle is green and at least two checkers that built none of it signed." — that divergence is disclosed here as the --squash one is.

The doored bytes are the landed bytes, measured at the cut (git rev-parse <commit>:<path>, the blob id of each file the unit's commits touch, at the last picked commit touching it, the generated map excepted): identical for 6 of 6 compared files between the picked commits and this landing's head; 0 file(s) differ only by main's own movement in the file since the maker's base, and 0 file(s) only because several picked commits from separate branches touch the same file, the picked hunk lines (the + and − lines of git diff <commit>^ <commit> -- <path>) byte-identical to each maker's, compared per picked commit at the cut; 1 generated file(s) not compared — regenerated at the landing head and checked byte-equal by tools/archmap.py --check.
- `ARCHITECTURE_MAP.md` — a generated file: the blob at the maker commit `7ef5c855` is not compared; it is regenerated at the landing head and checked byte-equal by tools/archmap.py --check
- `packages/spine/api/console_api.py` — blob `f4179b6f515f` at the maker commit `7ef5c855` (the last of the picked commits touching it), `f4179b6f515f` at the landing head (identical)
- `packages/spine/console/ledger.py` — blob `63c97ac85543` at the maker commit `7ef5c855` (the last of the picked commits touching it), `63c97ac85543` at the landing head (identical)
- `packages/spine/tests/stranger_capture.py` — blob `03dcee25f0ef` at the maker commit `77475881` (the last of the picked commits touching it), `03dcee25f0ef` at the landing head (identical)
- `packages/spine/tests/test_ledger_as_recorded.py` — blob `baad4559c619` at the maker commit `7ef5c855` (the last of the picked commits touching it), `baad4559c619` at the landing head (identical)
- `packages/spine/tests/test_stranger.py` — blob `4a1bf7439bd4` at the maker commit `77475881` (the last of the picked commits touching it), `4a1bf7439bd4` at the landing head (identical)
- `tools/stranger_sources.json` — blob `1441a68bbb1c` at the maker commit `77475881` (the last of the picked commits touching it), `1441a68bbb1c` at the landing head (identical)

The landing checker over this cut (evals/check_landing.py --base origin/main --head HEAD): check_landing: ✓ all five checks clean — exit 0 over the records commit as first made, whose tree is 84fff75c7d99910cd0cd35ba84f25c4643717fee, this commit's own tree (3 commits, 17 paths; 0 digest claims added, 0 checkable; person-data clean over 885 added lines in 17 files); it ran again, exit 0, over the amended commit that carries this sentence, before the push, which was gated on that exit status.

Landing-Basis: founder 2026-09-30 · ruling 122 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), ruling 124 (the same file), rulings 89 64 (exchange/RULINGS_2026-09-24.md) · the review: landing door 4716 (dispatched by the orchestrator on this pushed cut; its report is carried by the next records part)
Co-Authored-By: Claude Fable 5.1 <[an address-shaped token the person-data guard refuses, redacted]>
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>
```

**The pull-request body, verbatim** (file `S/4715/l2-pr-body.md`):

```
L2 of the product candidate: r16 units 21–22, commits #54 (`77475881`) and #55 (`66325fbb`) of `codex/governed-handoff-root-r3`, cherry-picked with `-x` onto `main` at `afa45e80` (L1), then one records commit. Each carried commit's patch-id equals its stack commit's. The product tree is the cut `66325fbb`'s exactly, outside `exchange/`, `evidence/` and `session/HANDOFF_LOG.md`.

**The two units, each review in its report's own words**
1. **stranger_explanation_verdict_cure (#54, `77475881`)** — the named replay reads the published verifier's one anchored conclusion; maker 4651.
   - Ordinary door 4645: "Bounded SAFE at `77475881def7f3594806c7e94623d0ab50b100c8`.", "independent checker, not this unit's maker".
   - The root's bypass: "Bounded SAFE for the three-path explanation-verdict repair at 77475881…", "Root did not build the candidate."
2. **bounded_as_recorded_ledger (#55, `66325fbb`, patch-id equal to the signed `7ef5c855`)** — the authenticated stored-time ledger read; maker 4650.
   - Ordinary door 4651: "SAFE within the bounded stored-timestamp ledger specification", "I did not build PR52". Door 4651 is #54's maker, and says of its signature: "This signature does not review my own PR51".
   - The root's bypass: "Bounded semantic checks pass at7ef5c855…", "Root did not build the unit."

**The composition and runtime-evidence doors**
- **The R9 composition door 4645** signed this cut exactly: "**SAFE for source composition only**, exact `66325fbbc8fe63315f4b5d1f0b1a435d8de3d5c1`, tree `260bdbaf3c95e88029760b3592192b4e0f148806`."
  - "I made neither PR51 nor PR52".
  - It is also #41's maker, and says: "I previously made the accessibility matrix, so its substantive claims are explicitly excluded from this signature".
- **The R9 runtime-evidence door 4645:** "SAFE as a bounded independent audit of the retained R9 oracle and completed Stage1 evidence at66325fbb…"; "Stage1 tests_complete/evidence_complete are true; ceremony_complete is false and resource_cleanup remains unmeasured in the original instrument."

**The backup ref:** `7ef5c855` was on no remote ref. Its local branch `codex/as-recorded-ledger-4650` was pushed at 09:25:17 IST (reflog, "update by push"). This landing's branch was created at 09:25:26 IST and its commits carried at 09:25:27 IST.

**Green at the cut, as recorded:** `exchange/session-prepared-2026-09-25/reviewed-local-integration-r9-oracle.log` reads "Exact source 66325fbbc8fe63315f4b5d1f0b1a435d8de3d5c1" and "== RESULT: GREEN ✅ ==". The closure records `oracle_exit` 0, `source_clean` true, finished 2026-09-28T08:54:43.840125Z.

**Web:** L2 changes no path under `web/`, which is tree `b9aab38b` at the cut, at `main`'s `afa45e80` and at this head. "console witnesses (vitest)" read completed/success at L1's pull-request head `de4f5830` and on `main`'s push CI at `afa45e80` (raw API, 09:29 IST). This pull request's CI runs it again.

**Register entry 14** is appended to `exchange/CHECKER_CHANGES.md`, with `main`'s bytes as a byte-prefix. It covers #54's instrument change: the anchored verdict check, four new tests, and the capture file re-bound from `110d6ddd…` to `d1fc9c4d…`. `check_source()` PASSES at the head. #55 changes no checker and gets no entry. No ledger row moves.

**Evidence:** 8 copies through `copy-report.py`, all byte-equal to their sources at the records branch's `bdbf3926`, with no redaction and no transform. The person-data guard found 0 flagged lines.

**The doored-bytes manifest:** 6 of 6 compared files identical between the picked commits and this head, plus 1 generated file (the map, checked by `archmap --check`); 7 in all.

**Checks before the push:**
- `evals/check_landing.py --base origin/main --head HEAD` → "✓ all five checks clean", exit 0, over 3 commits and 17 paths. It ran on the records commit as first made and again on the amended one (the same tree, `84fff75c`), and the push was gated on that exit status.
- `archmap --check` exit 0.
- `test_fictional_register` + `test_pii` (worker 4715): 27 tests OK.

**Basis:** `Landing-Basis: founder 2026-09-30 · ruling 122 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), ruling 124 (the same file), rulings 89 64 (exchange/RULINGS_2026-09-24.md) · the review: landing door 4716 (dispatched by the orchestrator on this pushed cut; its report is carried by the next records part)`

**Merge conditions, stated in advance (door 4708's A7; PR-157 (4)):**
- the two required checks `success-condition (the oracle)` and `the deterministic checker` are completed/success;
- landing door 4716 has signed SAFE on this head;
- the merge is made by the orchestrator's live turn with `--rebase`.

A `libration-door` verdict of could-not-judge is recorded and does not block. Rule 28 of `exchange/STANDING_AUTHORITY.md`: "A checker that **cannot** judge is recorded as could-not-judge and does not block, provided the oracle is green and at least two checkers that built none of it signed." Each unit here has two such checkers, in their own words above. A `libration-door` REFUSAL blocks.

`--rebase` keeps each carried commit's own trailers and `-x` line, where §4.6 and `scripts/land.sh` say `--squash` (PR-149 (5)); "Merged by --rebase" holds only if the live turn merges so. §4.6 (3)'s letter also reads a `libration-door` COMMENT as a refusal, while these conditions rest on rulings 28 and 89; both divergences are disclosed.

The merge is an act of the orchestrator's live turn after landing door 4716 has signed SAFE on this head (its re-check) and CI is green; this pull request is not to be merged by anyone else.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

## What I did not do, and where I departed

**Not done, as the brief requires**
- No merge, no wait, no poll.
- No push to `main`, no force-push.
- No edit to W2's or C's trees.
- No L3-onward commit; nothing held carried.
- `cut-unit.sh` not run.

**Departures and judgment calls**
1. **Evidence directory names** use hyphens (`stranger-explain-verdict-2026-09-30`, `as-recorded-ledger-2026-09-30`), as this brief names them; L1 used the inventory's underscore unit names.
2. **Rule 28 is quoted whole, proviso included** (door 4716 re-check's A1). The quotation is verbatim except that the file wraps the sentence across three lines.
3. **Entry 14 states the helper's size as I measured it** (18 lines by `ast`), not the maker's and door's "20-line".
4. **#55 gets no register entry.** Its four paths are product (a route, a read helper, a new test module) and the regenerated map. It changes no checker, gate, guard, workflow or `tools/` file.
5. **Tests not run.** #55 adds SQL (a tenant-predicated SELECT in `ledger.py`). I did not run `test_tenancy_guard` or `test_suite_integrity`: the brief allows only the two modules I ran. Door 4651's own run at `7ef5c855` included the whole tenancy guard (11) and suite integrity (6), "57 tests in90.821s, OK". The recorded R9 oracle at the cut is GREEN, and this pull request's CI runs everything.
6. **A stray, no-op Python heredoc** ran inside my backup-branch scan command. It executed nothing, and the real scan followed in the same command.

## Could not verify

- **The reports' own measurements:** each door's and maker's test runs, resource closures and replay details. I read them and quote them; I did not re-execute them.
- **The orchestrator's 09:22 IST read** of `main`'s CI (mine at 09:23 IST agrees).
- **#306's CI:** pending at my single read.
- **Whether each reused agent id** (4645, 4650, 4651, "root") is one agent.
- **Hold-close by paraphrase:** a marker scan cannot see it.

## Closure

- **The landing worktree** stays in place for door 4716: `~/Work/.libration-platform-worktrees/land-l2-2026-09-30`, on `claude/land-l2-r16-units-21-22-2026-09-30` at the pushed head `403aa7bb`. Its upstream is set, and `status --porcelain --ignored` shows 0 lines.
- **Scratch** is only under `S/4715/`. New this landing: `l2src/`, `copy_l2.py`, `manifest_l2.py`, `manifest_l2.txt`, `register_entry_14.md`, `l2-msg-*.txt`, `l2-pr-body.md`, `check_l2_*.txt`, `unittest_l2.txt`, `DOOR-4716-RECHECK.md`, `l2-r9-doors.txt`, `C_PIN_L2`.
- **My container** `spine-intake-test-pg-4715` is absent. Other agents' containers were not touched.
- **W2** is unmoved by me: at `e07a3e9b` on its branch, 0 status lines. C was only read (pin `bdbf3926`).
- **The only refs I pushed:** `codex/as-recorded-ledger-4650` (backup) and the landing branch.
- **Walls:** no walled path was opened, and nothing was read from the vault.
