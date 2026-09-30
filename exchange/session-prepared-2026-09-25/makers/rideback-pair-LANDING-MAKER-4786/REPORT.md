*Saved by the orchestrator from landing maker 4786 (the ride-back pair, pull request 318)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

LANDING MAKER 4786, L9: the reporter ride-back pair. Clock read from `date`: started Thu Oct 1 02:28:33 IST 2026, handed back Thu Oct 1 03:00:43 IST 2026.

Model: Claude Opus 5.5. My definition pins extra-high effort and the founder asked for high. I ran as the harness defined me; I cannot observe my own effort setting.

## Summary
- **Pull request:** #318, https://github.com/librationhq/platform/pull/318 (open). Branch `claude/land-rideback-pair-2026-10-01`, base `main` at `85434a0e40a8baea4ca094a29e73f407a55e47ff`.
- **Head:** `f722d2bb9b5b022bc239f265bb0d188f5f70fde6`, tree `9a3fe2f86f675fe4deb7dfcdede51b4d3cce17ab`. This is the records commit on top of the carry.
- **Product head:** `e32f110a57b2951221b3f9ef1500c99cbfac6811` (tree `2914ae98ec8262f96436dd1321384dfa78f25868`), the last carried commit.
- **C's pin:** `be172a47ce830428870ec5da75bb2749f3dc45f7`. It was C's HEAD at my start; the remote records branch has since moved to `d086d28e`.
- I did not merge, wait or poll. I read the check runs once at 02:59:55 IST: `the deterministic checker`, `shard 1 of 6` to `shard 6 of 6` and `the door (libration-door)` were in_progress; `console witnesses (vitest)` was queued.

## Basis
**Step 0, verified:**
- `git -C W2 fetch origin` exit 0, then `rev-parse origin/main` gave `85434a0e40a8baea4ca094a29e73f407a55e47ff`.
- `gh pr list --state open` printed `[]`.
- Main's push CI on 85434a0e: `ai-code-gates` push run 36753318373 completed/success. Check-runs: `success-condition (the oracle)` success, shards 1–6 success, vitest success, AI review skipped.
- `exchange/RULINGS_2026-09-30.md` on main runs through ruling 160, with no 161. Rulings 122–137 and 147 were first carried to main by `6192c2f3`, ruling 150 by `85434a0e`.
- PR 317 changed 12 paths after aec4670b, all under `exchange/` plus `session/HANDOFF_LOG.md`. None is one of r17's 28 paths.
- The product diff `git diff aec4670b d3c31be4 | wc -c` is 352,670, as briefed.

**Facts in my briefs I found wrong:**
1. "Every commit on r17 already carries an -x line naming its pair-branch source" is false for #14–#16 (9133c95e, fc7782e3, d3c31be4). The hand made them on r17 and they carried none. #1 carries two (f7b82e81 and 2d168052).
2. The trailer text "rulings 123 147 95 (the same file; exchange/RULINGS_2026-09-25.md)" is wrong for ruling 95. It is in `exchange/RULINGS_2026-09-24.md` (heading at line 1282; first on main in c96283f3), not 09-25. My trailer cites "rulings 123 147 (the same file), rulings 95 89 64 (exchange/RULINGS_2026-09-24.md)".
3. The brief calls `U-CU-REPORT.md` the build door's "U-CU re-check". It is not a re-check: it is door 4720's ordinary judgment of maker 4721's separate U-CU unit at `6d4a0260` (hand-back 2 of 2). I landed it as `DOOR-4720-U-CU.md`.
4. The brief expects each re-binding to show "the ordinary door's signature on the file's bytes". For the second re-binding (`5e1e4c4f`, #13) no ordinary door's report names those bytes. Only bypass door 4722's re-check judged it, as PR-174 (2) directed. Register entry 28 says this condition is **not met** and names it for the landing door.
5. The unit brief's trailer lists only `Co-Authored-By: Claude Fable 5.1`; the standing brief's template lists both Fable and Opus. I included both lines (see departures).
- Confirmed as briefed: the design door's sentence "By the bytes, the pair adds, moves and words nothing on the Holds panel." (verbatim), the oracle window 12:27:18Z–12:49:17Z, the copy tool digest `41203bad03da2d84…`, and every r17 sha being pushed.

## The carry
- **The pick:** `git -C WT cherry-pick -x aec4670ba..d3c31be4c`: 16 commits, no conflict.
- **Patch-ids:** `git patch-id --stable` equal for 16 of 16.
- **-x lines:** the last `cherry picked from commit` line names the r17 sha in 16 of 16.
- **Trailers:** 16 of 16 have one Landing-Basis, a session trailer and a co-author. All 16 say `founder 2026-09-30`; none says `unattended`.
- **Pushed refs:** every r17 sha is on `origin/claude/r17-integration`. The pair shas are on the three pushed branches:
  - 2d168052, 0f2f4948, 327fb6f0 and 923b9b40 on `…witness-4696-r2`;
  - 4cf8e55d, dacd962f, 4ca3790f, 411ceb32 and f35b8ad4 on `…build-4718`;
  - 2dedd20d, f6d8f6b5, 6d4a0260 and 5e1e4c4f on `…windows-end-4721`;
  - `f7b82e81` is on no remote ref; it is patch-equal to `2d168052` (927c72fb9b58…), which is pushed.
- **No backup push was needed.**
- **Invariant:**
  - `git diff --quiet d3c31be4 HEAD -- <r17's 28 paths>` exit 0.
  - `git diff --quiet origin/main HEAD -- . <excluding those 28>` exit 0 at the carry.
  - Outside `exchange/`, `evidence/` and the log, the tree equals d3c31be4's: exit 0.
  - No pair path differs between the pair's base `8e9a12da` and `aec4670b`.
- **archmap:** `tools/archmap.py --check` reports "byte-equal to regeneration", exit 0, at the carry head and again at the pushed head.
- **Source contract:** `check_source()` passes with 14 files bound, run with the worktree's `tools/` first on the path. Planted-root controls:
  - main's contract over the head's files: "REFUSED — Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py";
  - the head's contract over the same files: "PASS, 14 files bound".
- **Sealed fifteen and walled paths:** no carried path is among them.

## The records commit
**Evidence, 11 new files.** Each source was first checked byte-equal to C's blob at the pin, then copied through `copy-report.py` (41203bad…). None of the door reports was redacted, and each landed copy is `cmp`-equal to its source. None carries a `<64 hex>  <path>` line. Source (under `P/doors/`) → landed path (under `evidence/doors/rideback-pair-2026-09-30/`):
- `ride-back-PLAN-DOOR-4689/REPORT.md` → `PLAN-DOOR-4689.md` (397 lines, 9e79dd80b36ff8f3)
- `…/RECHECK-REPORT.md` → `PLAN-DOOR-4689-recheck.md` (321 lines, 378ae84a6a189e7b)
- `…/V3-REPORT.md` → `PLAN-DOOR-4689-v3.md` (355 lines, dc0e2787fd568717)
- `ride-back-WITNESS-DOOR-4714/REPORT.md` → `DOOR-4714.md` (221 lines, 40874938348d0c7d)
- `ride-back-BUILD-DOOR-4720/REPORT.md` → `DOOR-4720.md` (430 lines, f18f9816041a7247)
- `…/U-CU-REPORT.md` → `DOOR-4720-U-CU.md` (247 lines, bf50bd88503c6c97)
- `ride-back-PAIR-BYPASS-DOOR-4722/REPORT.md` → `BYPASS-4722.md` (229 lines, 8e32437154439af1)
- `…/RECHECK-REPORT.md` → `BYPASS-4722-recheck.md` (73 lines, ba99dd4ad0ba59fc)
- `ride-back-HOLDS-DESIGN-DOOR-4723/REPORT.md` → `DESIGN-DOOR-4723.md` (242 lines, 33439b2e55e068d5)
- Web run, from my scratch through the same tool, under `evidence/makers/rideback-pair-2026-10-01/web/`:
  - `vitest-summary.txt` (31 lines, 392793e688fc5c81; the account name redacted once, disclosed in its first line);
  - `build-last-lines.txt` (18 lines, c4136891164c8208).

**Register:** `exchange/CHECKER_CHANGES.md` (+105, now 671 lines, e27114cd8bb8d838; main's bytes a byte-prefix: `startswith` True). It gains entries 25–30 and a note:
- 25 · the ALWAYS anchor 104→106 and the RLS anchor 63→64; tenant coherence 50→53 and 440→456; the access matrix 84→85 (#5). I re-counted ALWAYS 106 and RLS 64 myself.
- 26 · the human-act census: sites 17→18, payloads 23→24, the by-name test's words 2→3 (#6, #7), counted by AST.
- 27 · journey 1's first re-binding (#9), with its five conditions.
- 28 · journey 1's second re-binding (#13). **Condition 1 is not met by any ordinary door on record.**
- 29 · the W-NO witness replaced by N1 (#2). The 17 assertions are listed, each re-found in f7b82e81's bytes. **No bypass door wrote an answer for it:** PR-175 (8) presumed door 4722's; door 4722's A8 says it is "outside my charge".
- 30 · canon's closed literal table 92→93 parsed (#15). No door judged it before this landing; ruling 95's door for it is the landing door.
- The note: what is not a checker change (the new witness classes, the model edge and generated table, DESIGN §11 and the lexicon, #14, #16).

**Ledger:**
- `exchange/CAPABILITY_LEDGER.md` (+3 −3, e28cc865e5392fb7): G-LS-1 moves RED → AMBER. Its old words are a byte prefix, followed by a dated sentence. Mechanism, witnesses (six RideBack / RideBackWindowsEnd tests) and evidence (DOOR-4720, DOOR-4720-U-CU, BYPASS-4722) are filled in.
- Counts from the ledger's own tool: before, rows 212 · GREEN 59 · AMBER 59 · RED 64; after, rows 212 · GREEN 59 · AMBER 60 · RED 63. The rest are unchanged.
- `test_capability_ledger` at the committed tree: "Ran 3 tests in 0.617s", OK.
- No other row moves. L-S5.verify's "ride-back … missing (G-LS-1)" is now half stale; it is named for the landing door.

**Log:** `session/HANDOFF_LOG.md` (+2, byte-prefix True), one entry: "2026-10-01 02:51 IST — landing: the reporter ride-back pair … ledger row G-LS-1 RED → AMBER — cut from main 85434a0e…".

## The message
**Subject:** exactly as briefed.

**Body, in L8's order:**
- the carry and the #n definition;
- the 28 product paths (2 added, 26 modified, +4,771 −182);
- the invariant;
- each review chain quoted:
  - plan door 4689: REFUSED on B1, then its re-check "**B1 is cured.**" SAFE, then v3 SAFE;
  - door 4714: SAFE;
  - door 4720: U-RP SAFE and U-CU SAFE;
  - door 4722: NO and NO, then its re-check NO, SAFE;
  - design door 4723: its "no mark is owed" sentence quoted.
- what no door read: #14–#16; #13's bytes had no ordinary door; W-NO had no bypass answer; #4 was only a base (PR-176 "r3 judged with the build");
- the canon enactment: I reproduced it (script re-run gives sha256 d98e7545… = the head's ARCHITECTURE.md), and ruling 150's reading and ruling 95's option are quoted;
- ruling 123: both re-bindings and the controls;
- ruling 124: no added or removed line carries a held name; one context line (DESIGN.md row A21) does; 0128 has no LOCK TABLE;
- ruling 147, for the landing door:
  - the design door's reading;
  - PR-181 (3) and (5);
  - the operator face as its own unit, PR-181 (2);
  - the member page carries the mark, but door 4689's v3 A13 says it uses none of `web/src/tokens.css`;
- **the manifest:** 28 paths, 27 compared: 24 identical and 3 differ (#15 ARCHITECTURE.md, #14 DESIGN.md, #16 Holds.test.tsx, none of them doored); 1 generated file not compared;
- the oracle at d3c31be4, quoted from C (not carried): GREEN, oracle exit 0;
- the web run;
- the register and the ledger;
- the evidence list;
- the red intermediate trees (door 4720's list plus my reading);
- the trailer count by form: 16 say `founder 2026-09-30`, 0 say `unattended`;
- the --rebase disclosure, with rule 28 quoted whole;
- the named-for-the-landing-door list;
- the checker sentence.

**Trailer paragraph:** Landing-Basis (as corrected above), one `Claude-Session` URL line, `Co-Authored-By` Fable 5.1 and `Co-Authored-By` Opus 5.5.

**Quote check:** every double-quoted span was checked by script against the named sources: register 95 spans, message 50 spans, 0 not found.

**PR body:**
- The PR body is the commit body with no subject and no trailers. `pr_body.py` proved subject + blank + body + blank + trailers == the commit object's message.
- Read back from the API: title == subject True; body == file True. No attribution line and no "Generated with" line.

## Checks
- `python3 -B WT/evals/check_landing.py --base origin/main --head HEAD`, exit 0 on both runs (first commit and amended commit), with the push gated on that exit:
  - "check_landing: base origin/main  head HEAD  17 commit(s)  42 path(s)";
  - "trailers: ✓ 17 commit(s)";
  - "digests: ✓ 0 claim(s) added";
  - "person-data: ✓ clean over 7445 added line(s) in 42 file(s)";
  - "check_landing: ✓ all five checks clean".
- `git diff --name-only origin/main..HEAD`: the 28 product paths, 11 `evidence/` files, `CAPABILITY_LEDGER.md`, `CHECKER_CHANGES.md` and `HANDOFF_LOG.md`, 42 in all. Nothing sealed or walled.
- Whole diff: 600,360 bytes (under 700,000).
- Byte-prefix checks: register True, log True.
- At the committed tree, `SPINE_TEST_WORKER=4786`:
  - `test_fictional_register` and `test_pii`: "Ran 27 tests in 28.137s", OK;
  - `test_assignment_words`: "Ran 5 tests in 17.168s", OK (the canon leg is green);
  - `test_capability_ledger`: "Ran 3 tests in 0.617s", OK.
- Web:
  - the lock sha256 `b30a7670…` is equal in both trees, so `node_modules` was copied with `cp -a`;
  - `npm --prefix web test` exit 0: "Test Files  11 passed (11)", "Tests  371 passed (371)";
  - `npm --prefix web run build` exit 0: "✓ built in 417ms".
- `archmap --check` exit 0 at HEAD; `check_source` PASS with 14 files at HEAD.
- `git push -u origin claude/land-rideback-pair-2026-10-01`: exit 0, new branch.
- `gh pr create`: https://github.com/librationhq/platform/pull/318, exit 0.

## What I did not do, and where I departed from the briefs
- **Not carried, as briefed:** the makers' reports, the plans and the oracle capture. They stay on the records branch at the pin.
- **Not moved:** L-S5.verify (the brief names G-LS-1 alone). No E* admission was made.
- **Departures:**
  1. U-CU landed as `DOOR-4720-U-CU.md`, not as a "-recheck" copy.
  2. The web evidence directory is named `evidence/makers/rideback-pair-2026-10-01/`, after my run date.
  3. I added `Co-Authored-By: Claude Opus 5.5` beside Fable, following the standing template and the harness attribution; the unit brief listed Fable alone.
  4. I wrote six register entries. Entries 29 (W-NO REPLACE) and 30 (canon table) go beyond the brief's "at least" list, following door 4722's landing bar, PR-175 (8) and entry 20's precedent.
  5. Ruling 95 is cited from 09-24.
- **Amend:** I amended my own records commit once, before any push, to add the checker sentence, as L8 did.
- **I did not run** `test_console_design` or the full oracle.

## Could not verify
- The quote check proves each span exists verbatim (line wraps normalised) in one of the named sources, not that it sits in the source the sentence attributes it to. I checked the attributions by reading.
- The full oracle is the orchestrator's capture at d3c31be4, which I read; I did not re-run it. Linux CI on #318 was not waited for.
- These red-intermediate claims come from reading the bytes, not from runs: #1–#4 red by design, the canon leg red #5–#14, `test_console_design` red #1–#15.
- Not mine to settle: whether the raw Ledger headline meets ruling 134's visibility (PR-181 (5)), and whether the ask page's tokens meet ruling 147.
- Not measured: the brief's "the pair's reports together are about 580 KB". The nine door reports total 206,384 bytes.

## Slips
1. I ran the cherry-pick through `| tail -5`, and my `${PIPESTATUS[0]}` printed nothing because zsh has no PIPESTATUS. The pipe hid the exit status, the E-2 species. I verified afterwards by state: no CHERRY_PICK_HEAD, a clean tree, 16 commits, patch-ids 16 of 16. It gated nothing.
2. When checking the commit identity I printed the worktree's `git config user.email` (class: an email address; source: the landing worktree's git config) into my own tool output once. It is in no file, commit or report.
3. zsh shell errors, each re-issued correctly:
   - the `$PIN:exchange` modifier;
   - an unquoted `for x in $xs` that did not word-split, so the first -x source list was redone in Python;
   - `echo ======` expansion;
   - running `check_source` from the wrong cwd.
4. The first ledger, pii and assignment-words runs were made before the final tree. I re-ran all three at the committed tree, and the message quotes those runs. Register entry 30 keeps the product-head run "Ran 5 tests in 16.251s", which is true of the product head.
- No harness refusal occurred.

## Closure
- **Landing worktree** `~/Work/.libration-platform-worktrees/land-rideback-pair-2026-10-01`: clean (0 lines, ignored files included) at the pushed head f722d2bb, upstream equal. The copied `node_modules`, `web/dist` and `tsconfig.tsbuildinfo` were removed.
- **Container** `spine-intake-test-pg-4786`: removed with `docker rm -f -v`; count 0. I touched no other container.
- **W2:** status clean; I never edited it. I never edited C.
- **Scratch:** only under `<S>/4786/`. The planted root was removed.
- **Revert** (records commit only): `git -C <tree> revert f722d2bb` before merge. After a rebase merge, revert the landed records commit, then the carried 16 newest first, as the register entries say.
