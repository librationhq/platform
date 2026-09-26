*Saved by the hand from records door 4629's hand-back messages, verbatim: the harness refuses sub-agents' report files, so the door returns each report as text (its first line says so) and the hand writes it here unchanged; every later hand-back of the door (a re-check) is appended after the first in order, each opening with the door's own first line.*

**Returned as text: I did not write the report file.** The brief asks for it at `P/doors/records-13-DOOR-4629.md`. This harness tells sub-agents not to write report `.md` files and to return findings as text, and my toolset has no file-write tool, so I did not work around that. This message is the whole report, for the hand to save verbatim at that path.

Abbreviations:
- `P/` is the hand's scratchpad, `/private/tmp/claude-501/-Users-<user>/546409d0-…/scratchpad/`.
- `T/` is `/private/tmp/claude-501/-Users-<user>/383a960a-…/tasks/`.
- `M/` is my scratch, `…/383a960a-…/scratchpad/door-4629/`.
- `E/` is the evidence-branch worktree `~/Work/.libration-platform-worktrees/claude-continuation-20260923`. I only read it, with `git -C`.
- "the repo" is `~/Work/Libration AI Platform`.

# RECORDS DOOR 4629: records part 13 of 2026-09-26, pull request #300

I am door 4629, a records door (Opus 5.5, briefed at xhigh; I did not read the effort back). I made nothing in this landing, spawned no agents, and wrote nothing in any worktree except that my own throwaway worktree got a bytecode cache (slip 2 below). I judged in a detached throwaway worktree of `3319b582` at `~/Work/.libration-platform-worktrees/door-4629`. I have removed it: `git worktree remove` rc 0, and `worktree list | grep -c door-4629` prints 0. I read THE_HANDOFF §2, §3, §4.7, §5 and §8 before any command chain.

**My own slips, disclosed.**
1. **A `cd`.** One command (the person-data scan) began with `cd /private/tmp 2>/dev/null;`, which the brief forbids. Every path in it was absolute, and it touched no repository.
2. **A bytecode cache.** One `python3 -c "import session"` ran without `PYTHONDONTWRITEBYTECODE` and wrote an ignored `tools/__pycache__/` in my throwaway worktree. `git status --porcelain` stayed empty, and the cache went with the worktree.
3. **A `cmp -n` misreading.** My first prefix check used BSD `cmp -n N base tip` and printed "EOF on <base>" with rc 1 for all three files. I re-measured two ways: `head -c N tip | cmp - base` (rc 0 ×3) and Python `startswith` (True ×3). The prefix holds.
4. **Harmless command errors.** One zsh loop failed on `$c:exchange`, where zsh read `:e` as a modifier; I re-ran it with `${c}`. A few `grep -o` context searches hit ugrep's complexity limit, and I replaced them with a Python context reader (`M/ctx.py`).

**Where I read beyond the repository, none of it walled:**
- the cut captures and scripts under `P/`;
- the agents' transcripts under `T/`: first lines, resume messages and SubagentHandback inputs only;
- `E/` via `git -C`;
- the header of the memory file whose name starts `libration-cofounder-`, for the name to scan for;
- gh.

I did not read the hand's own transcript.

## The tip and the bytes

- **The pull request.** PR #300: OPEN, head `claude/land-records-13v2-2026-09-26` at `3319b5828ef9266161b437f84646547de4ea9e17`, one commit. Its parent is `5f149842d9425cb4c025468a844960d7ebd4fea3`, which is `origin/main` after my fetch at 15:42 IST and the merge-base.
- **What it touches** (`git diff --numstat origin/main HEAD`, 4 files, +830/−0):
  - `evidence/doors/records-part12-2026-09-26/DOOR-4625.md` +786 (A);
  - `exchange/DOCKET-2026-09-26.md` +23;
  - `exchange/digests/cost-ledger-2026-09-26.md` +19;
  - `session/HANDOFF_LOG.md` +2.
- **The commit.** Committed 2026-09-26 15:41:18 +0530.
- **The PR body and title.** The body equals the commit message with the subject and the three trailers removed, plus the standard footer (`diff`). The title equals the subject.
- **The trailers**, read with `git interpret-trailers --parse`: `Landing-Basis: unattended · rulings 89 99 100 110 · the review: records door 4629 (…) · exchange/RULINGS_2026-09-25.md (records only)`, `Co-Authored-By`, `Claude-Session`.
- **CI on #300** (gh checks): the oracle, the deterministic checker, six shards, vitest and the advisory review all SUCCESS. The CI door check shows FAILURE, and its review is a could-not-judge COMMENT ("the harness exited 1: {"duration_api_ms":0,…").

## Append-only

- **Byte-prefixes.** Main's bytes are a byte-prefix of each extended file (`head -c N | cmp` rc 0, and Python `startswith` True):
  - the docket: 213,652 → 243,278 bytes (+29,626), lines 251 → 274;
  - the register: 81,043 → 101,946 (+20,903), lines 144 → 163;
  - the log: 123,967 → 124,172 (+205), lines 1518 → 1520.
- **Deletions.** The numstat shows zero deletions in all four files.
- **The ledger.** It is untouched: `git diff --quiet origin/main HEAD -- exchange/CAPABILITY_LEDGER.md` gives rc 0.
- **The log line.** `## 2026-09-26 15:41 IST — records part 13 … no ledger row moves; ruling 89's one line — cut from main 5f149842`. Its time is the script's `NOW`, and the commit time is 15:41:18. The base is right.

## The message, sentence by sentence

| claim | measurement | holds / false |
|---|---|---|
| "the resume's fourth stretch … (from records part 12's landing, #297, merged at 14:25 IST by the docket's own line, to this cut)" | #297 mergedAt 08:55:31Z, which is 14:25:31 IST. The docket line is tip line 254, `(14:25 IST) **#297 merged …**`; main's docket has 251 lines and no #297 line. Parts 11 and 12 said "second" and "third" stretch. | The time holds. The bound is loose: the new lines begin at 14:12 and 14:16, before the merge (A2). |
| "cut from main 5f149842" | parent = origin/main = merge-base | holds |
| "Files extended under cmp …: 2 — DOCKET (+29626 bytes; main's 213652 …); cost-ledger (+20903 bytes; main's 81043 …)" | my byte counts above; `P/copies-records-13v2.txt` prints the same two lines | holds |
| "New files through copy-report.py: 1 … 0 carry this cut's own account-name disclosure (none); 1 carry no disclosure (DOOR-4625.md)" | The file's first three lines are the hand's `*Saved by the hand …*` note, a blank, and the door's `**I did not write the report file.** …`. None starts `*Landed copy:`. copy-report printed 0 / 0 / 0 redactions, and `P/copy-report.py:47` writes a disclosure only when a count is non-zero. | holds |
| "Modified files … beyond the copy step's extensions …: session/HANDOFF_LOG.md" | name-status: A DOOR-4625.md; M docket, register, log | holds |
| "The cut's guard scanned the added lines of all 4 staged files for the build machine's account name and found it in none." | The run log prints "the added lines of 4 staged file(s) … 0 added line(s) carry it". My own scan finds 0 hits in all 830 added lines. | holds |
| "The ledger step: none (no row moves; the ledger untouched)." | `diff --quiet` rc 0 | holds |
| "The counts after: rows: 212 · class loop: 16 · ac: 72 · journey: 25 · integration: 19 · refusal: 63 · scope: 17 · GREEN 59 · AMBER 59 · RED 64 · WAITS-FOUNDER 12 · SCOPE-PHASE-2 12 · -4 2 · -5 3 · SUPERSEDED 1" | the module's own printer at the tip, run by me (`python -m packages.spine.tests.test_capability_ledger`, cwd the tip): identical 15 lines, rc 0 | holds |
| "The docket's new lines are 23, file lines 252–274; their labels …: [23 labels]" | I re-extracted `- \((HH:MM IST)\) \*\*(.+?)\*\*` from tip lines 252–274. `"; ".join(labels)` equals the message's span exactly: 23 labels, in order, with their times. | holds |
| "The landings those lines record as merged …: #297 (records part 12), #298 (…), #299 (the verifiers unit)" | The only `**#N merged` lines are 254, 271 and 273. gh gives #297 MERGED 08:55:31Z (main 47c82414), #298 MERGED 09:54:22Z (8829ce77), #299 MERGED 10:09:42Z (5f149842). | holds |
| "Records door 4629's verdicts on this part's earlier cuts …: none yet." | No new line names door 4629. The first cut (records-13) died at the generator (`P/cut-records-13-run.log`: `AssertionError` at stdin line 24) with no push. | holds |
| "No product or test file moves (0 paths under packages/, web/, db/, verifier/ or tools/)." | name-status: none | holds |
| trailer: "records door 4629 (dispatched on the part's first cut and resumed by message on each later cut it reviews …)" | I was dispatched on `3319b582`, the part's second cut and the first pushed. The first cut was never pushed or reviewed, and no line records it. | loose (A1) |

## The docket's new lines (252–274)

I checked every quoted span mechanically (`M/quotes.py`: straight-quoted spans, `…` split, whitespace joined) against the named reports (under `evidence/` at the tip), the captures, #297's message and the gh reviews. Every span misses only on markdown (A3). All 48 hex tokens resolve (`git cat-file -t`): the commits are commits, the four blobs are blobs, and the three 16-hex sha256 prefixes are file hashes, which I checked separately. Line by line:

- **252.**
  - Base `52cbd514` = `2eb54603^`, and the six files hold.
  - Both clauses are in #297's message verbatim.
  - check_landing "✓ all five checks clean": there is no capture of the 12v4 run. The deterministic checker passed on #297 in CI (see Could not verify).
  - Door 4625 was resumed at 14:12:34 IST (`T/affc0f…` line 735).
  - The register figures match row 145.
- **253.**
  - The quoted SAFE sentence is in DOOR-4625 (L761). The source bolds "**None.**", so this is markup only (A3).
  - A16 and A17 are fair paraphrases of L766–770.
  - "13, as the harness said, not the 17" is derived from the door's "My last hand count was 4 over the harness's" (17 − 4 = 13). The second re-check's transcript has 13 tool_use blocks.
  - Rows 144, 145 and 147 are as pointed.
- **254.** #297 MERGED, main `47c82414` = its merge commit. The six files landed; I checked `2eb54603`'s tree. #297's checks: two required SUCCESS, CI door FAILURE with a COMMENT review.
- **255.**
  - The parents are `c02f1bad^=c2ed568c`, `a462969e^=e163e359` and `c5d3222f^=b7bc2e7f`, and all three commits touch test files only (numstat).
  - The quotes are in MAKER-4622 (L9, L12, L21–27, L310–318), with the bold stripped and one list rendered as a semicolon run (A3).
  - 3 + 11 = 14 holds.
  - The register figures equal row 148.
- **256.**
  - `3addb883` exists only as local tag `scratch/batch-unpushed-tip-3addb883`, which is not on the remote. It was committed 14:31:15 IST.
  - `rev-list --count 47c82414..` = 14, and 58 paths hold.
  - I recomputed 40 of 47 identical blobs myself, for both `3addb883` and `c141929f`.
  - **"eighteen reports copied" is false: the cut copied 17 (B3).**
  - The NOPUSH printed lines have no capture (Could not verify).
- **257.**
  - The label and the words it corrects are line 256's, verbatim.
  - Door 4571 was resumed at 14:32:00, and doors 4576 and 4582 at 14:33:12 each. Rows 150 and 151 are right.
  - Door 4570's transcript is `P/../tasks/aa28fff…output`, the other window's tasks directory. None is in `T/`.
- **258.**
  - Door 4627's first line is at 14:36:25.
  - `a462969e` numstat: `220 0 packages/spine/tests/test_console.py`.
  - The brief path is present in `E/`, and rows 152 and 149 are right.
- **259.**
  - `8d3977aa` (14:39:33) says "the batch's re-checks asked (4571, 4576, 4582); door 4627 on the console restores; line 256 corrected".
  - Its numstat is `15 0 …/briefs/batch-console-restore-DOOR-4627.md` and `66 5 …/scripts/cost-ledger-2026-09-26.md`, with no docket file.
  - `01a45e1b` adds docket lines 257–259 and rows 149–152.
- **260.**
  - `3dc3a528^` = `47c82414`, on `claude/verifier-nesting-4626` (remote too).
  - The seven-file numstat equals row 153's table, and 19 lines removed holds (the test files' 1).
  - The witnesses are at `test_proof_verify.py:1186/:1226` and `test_third_party_verifier.py:563/:594` at `3dc3a528`.
  - Main's blobs: `verify_libration_export.py` fc8a9839, `verify.py` 9fb5a007, `export.py` 0ce56913.
  - `worker.py:1528` holds `verify_export(read_export(path),`.
  - The seven slips are MAKER-4626 §11 items 1–7.
  - The door's first line is 13:59:08, and the hand-back is at 14:39:40.
- **261.** Door 4628's first line is 14:44:42. Row 154 holds.
- **262.**
  - Every quote is in DOOR-4576 R6 (L431–458). A5, A6 and A7 are as described.
  - **"cumulative over the run, the re-check and this confirmation" names three passes. Door 4576 had two (B2).**
- **263.**
  - Every quote is in DOOR-4627 (L200–237).
  - `test_verification.py:64–66` at `e163e359` holds the quoted phrase, and `git blame` gives `e163e359` for all three lines.
  - Row 156 holds.
- **264.** Maker 4622 was resumed at 14:55:50. Row 157 holds.
- **265.**
  - Every quote is in BYPASS-4571's re-check (L546–581).
  - A8–A12 are as described: A12 says "131, not the 129".
  - The verdict line reads `NO` (L581) and the earlier `YES` (L387). Row 158 holds.
- **266.**
  - `d713d39e^` = `a462969e`, numstat `8 3`, and hunk `@@ -64,3 +64,8 @@` (new lines 64–71).
  - The docstring closes at line 76, and there are 19 `def test_` at both ends.
  - The bullet sha256/16 is `717d6d8fe54a0645` and the patch `efd867b5d507deff` at `E/` `d26c5d1b`, as the maker's report states.
  - Door 4627 was resumed at 15:02:47.
  - The quotes are in MAKER-4622.
- **267.** Every quote is in DOOR-4582's confirmation (L547–585). A8, A9 and A10 are as described. Row 160 holds.
- **268.**
  - The quotes are in DOOR-4627's addendum.
  - The bullet word-diff `d26c5d1b → d6361217` changes exactly "deleted test's own" → "of five of them, in the test's own" and "A2;" → "A2, one phrase in its A6 words;".
  - The new sha256/16 is `336344f94bc937af`, and the patch is +1/−0.
  - The tag exists.
- **269.**
  - Every quote is in `P/cut-batch-run.log`, and it copies 19 reports.
  - The tip is `c141929f` (gh headRefOid).
  - The fourteen `-x` sources are the thirteen at `3addb883` plus `d713d39e` (sorted diff).
  - The fourteen named shas are `47c82414..c141929f` less the records commit, in order.
- **270.**
  - The quotes are in DOOR-4628.
  - The saved copy `E/…/doors/verifier-nesting-DOOR-4628.md` and `P/doors/verifier-nesting-DOOR-4628.md` are each the note line, a blank, the SubagentHandback text (29,111 chars, 15:13:51 IST) exactly, and "\n".
  - #299's message discloses A10, A12 and A14.
- **271.**
  - MERGED 09:54:22Z, which is 15:24:22 IST. Main is `8829ce77`.
  - The checks' names are gh's.
  - The CI door's Reason is verbatim (review 09:40:48Z).
  - Shard durations run 9 min 7 s to 12 min 37 s ("9 to 13 minutes" holds).
  - The landed paths hold: 19 evidence reports, CHECKER_CHANGES +59, TESTING_DOCTRINE +1/−0 and the log +2.
- **272.**
  - Every quote is in `P/cut-verifier-nesting-run.log`. The evidence line is verbatim in `P/blobs-verifier-nesting.txt` (401 chars).
  - Blobs: `12203a9f5194` at `3dc3a528`, `70e4bd5b470d` at `5ef5be99`, and main's `57fcf111` touches the file.
  - The run copies 2 reports.
- **273.**
  - MERGED 10:09:42Z, which is 15:39:42 IST. Main is `5f149842`.
  - The Reason is verbatim.
  - The landed paths match. R-S8.tamper stays AMBER (its −/+ rows).
- **274.** Maker 4630's first line is 15:40:13. The brief path is present, and row 163 holds.

## The register's new rows (145–163)

- **Pointers.** Every row pointer resolves: rows 144, 145, 138, 141 and 142 as named, and docket line 251. The docket's "register row N" pointers 149–163 each land on the row they describe.
- **Verdicts.** Each row's verdict matches its report's last verdict line:
  - 145 REFUSED (hand-back 2 ends `REFUSED`), 147 SAFE;
  - 155 SAFE on `c02f1bad`, 156 SAFE, 158 NO, 160 SAFE, 161 SAFE, 162 SAFE.
- **Figures in words.** I checked them against the reports, and they hold. Examples:
  - 153: the numstat table;
  - 155: "Ran 89 tests in 123.813s", and the could-not-verify list equal to R6's;
  - 158: "56 removed (… console 21 + 1 vitest)", "131 modules, six shards";
  - 160: A8–A10 and the could-not-verify list;
  - 161: "152 lines, the first 151 main's";
  - 162: "ten … (six of the maker's, four of its own)" = s2, s3, s4, s7, s10, s11 + n1–n4; "487 tests in 24 modules (53 exports, 2,658 staged payloads)"; "nine-variant".
- **"Cumulative" and "as notified for this resume" wording, against the earlier rows:**
  - 4625: 304,964 (row 137) → 309,510 (142, "the run and the re-check") → 338,274 (145, "two re-checks") → 360,500 (147, "three re-checks"). Consistent: four passes in `T/affc0f…`.
  - 4582: rows 22 and 36 and row 160's "the run, the re-check and this confirmation". Consistent: three passes.
  - 4571: row 127's "the run and the resume" and row 158's "both passes". Consistent with its three prompts: the run, the network-error resume, and the re-check.
  - 4627: row 161's "the run and this confirmation". Consistent.
  - 4622: row 159's "as notified for this resume" at 441,707 < row 148's 448,684, with "the basis … not established". Honest as worded.
  - **4576: row 155's "the run, the re-check and this confirmation" names three passes. There is one earlier row (17, the run, itself "re-check of the notify share's cure c2ed568c") and one resume (B2).**
- **Harness figures.** I can corroborate the tool-use figures only. Counting tool_use blocks per pass in each transcript gives exactly the rows' figures:
  - 4625: 13, 9; 4622: 208, 25; 4576: 35; 4582: 29; 4571: 36; 4627: 69, 12; 4626: 142; 4628: 124.
  - Each wall figure is 2–13 s longer than the transcript's prompt-to-hand-back span.
  - I could not verify the tokens.

## The copy

- **Byte-equal.** `evidence/doors/records-part12-2026-09-26/DOOR-4625.md` at the tip is byte-equal to `P/doors/records-12-DOOR-4625.md`: `diff` rc 0, 67,686 bytes, 786 lines each.
- **Nothing redacted.** The redactions number 0 / 0 / 0, so there is no redaction disclosure, and none is owed (the brief expected one; A6).
- **The body.** It is the hand's note line, then the four SubagentHandback inputs of door 4625, each found exactly once:
  - 27,839 chars at 13:40:16 IST;
  - 16,569 at 14:05:36;
  - 11,460 at 14:10:58;
  - 10,957 at 14:16:04 IST.
  - The only residue is one "\n\n" between them and a final "\n".
- **The saved-verbatim claim holds.** The hand's note line does not (B1).

## The walls

- **Sealed paths.** None of the 4 paths is in `tools/session.py` `SEALED` (12 entries, read by import).
- **Person-data.** `packages/spine/pii.py` `non_fictional_pii` returns `[]` for each file's added lines: 786, 23, 19 and 2 lines, 830 in all. check_landing's capture also says "clean over 830 added line(s) in 4 file(s)".
- **Names.** The build machine's account name and the co-founder's first name and surname occur 0 times in the 830 added lines, the commit message and the PR body.
- **The ledger module.** `SPINE_TEST_WORKER=4629 python3 -m unittest packages.spine.tests.test_capability_ledger` (cwd the tip) gives `Ran 3 tests in 0.539s` / `OK`, rc 0.
- **A clean tree.** `git status --porcelain` printed 0 lines after my runs. `--ignored` showed only my slip-2 `tools/__pycache__/`.
- **Nothing walled.** Nothing under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env` or the vault was opened. No repository-wide search was run.

## BLOCKING

**B1. The copy's first line misdescribes its own contents: it says "the re-check" where the file carries three.** Line 1 of `evidence/doors/records-part12-2026-09-26/DOOR-4625.md`, the hand's own words, reads "…the door returned each report as text (its first line says so) and the hand wrote it here unchanged; the re-check is appended after the first report." Below it the file carries four hand-backs: the first report and three re-checks, each self-labelled ("This message is the re-check …", "… the second re-check …", "… the third re-check …"). The note was true when door 4625 read it at its second cut; its S2 row A14 says "Both of my hand-backs sit in it byte-for-byte". It was carried unchanged onto a file whose population grew. That is door 4625's own B5 in its words: "true of the first cut's population … and was carried unchanged onto a cut whose population grew". It is also the class door 4562 refused as B9 (register row 6: "'both rounds' of the door report, which holds four"). **The cure:** the note in `P/doors/records-12-DOOR-4625.md` is the hand's text, not the door's. Something like "the three re-checks are appended after the first report, each opening with the door's own first line", then a re-cut.

**B2. Docket line 262 and register row 155 say door 4576's harness figure is "cumulative over the run, the re-check and this confirmation", naming three passes. Door 4576 had two.** `T/a706092d…` holds two prompts:
- the dispatch, at 02:39:27 IST on 2026-09-26 (hand-back 03:14:50);
- one resume, at 14:33:12 (hand-back 14:44:47).

It shows 101 and 35 tool_use blocks. The register has one earlier row for it: row 17, the run, whose task is itself "re-check of the notify share's cure c2ed568c", at 258,860. Row 155's own words say its report "now carries two verdicts". The report's verdict lines are L287 `SAFE` (for `c2ed568c`) and L472 `SAFE` (for `c02f1bad`). The door's own cost for the second pass, "about 0.09 M", fits 351,811 − 258,860 = 92,951 over two passes. The phrase is correct in row 160 for door 4582, which has three passes (rows 22, 36, 160), and was carried to door 4576, where it is false. **The cure:** a dated correction line and a correction row pointing at line 262 and row 155: "cumulative over the run (its re-check of `c2ed568c`) and this confirmation".

**B3. Docket line 256 says the batch's second unpushed cut had "eighteen reports copied, maker 4622's among them"; it copied seventeen.** Three measurements agree:
- `git diff --name-status 3addb883~1 3addb883` shows 17 added files under `evidence/`: DOOR-4565, 4566, 4569, 4570, 4576, 4582, 4586, and MAKER-4554, 4555, 4556, 4557, 4573, 4574, 4575, 4591, 4615, 4622.
- `P/cut-batch-nopush.sh` (mtime 14:30, before the 14:31:15 commit) lists 17 `:evidence/` entries in `REPORTS`.
- Bypass door 4571's own R1 (BYPASS-4571.md L~433) says "7 door and 10 maker reports under `evidence/`".

The pushed cut's 19 (line 269, `P/cut-batch-run.log`) is these 17 plus BYPASS-4571 and DOOR-4627, neither of which existed or was carried at 14:32. The figure sits outside the line's quoted spans, so it is the hand's own count, not the script's print. That is §3.18: "figures are copied, never summarised". **The cure:** a dated correction line pointing at line 256.

## Advisory

- **A1. The trailer's "dispatched on the part's first cut" is loose for this part.** I was dispatched on `3319b582`, the part's second cut and the first to be pushed.
  - The first cut (suffix records-13) died at the generator's assertion (`P/cut-records-13-run.log`: `AssertionError`, stdin line 24) with no push. No line of this unit records it.
  - "the part's first pushed cut" would be exact. The first cut's refusal belongs in the next part's docket.
  - Door 4625 took the same kind of trailer wording as advisory (its A12). I follow that.
- **A2. The message bounds the stretch "from records part 12's landing, #297, merged at 14:25 IST".** Its own new lines begin at 14:12 (line 252, part 12's fourth cut pushed) and 14:16 (line 253, door 4625's SAFE), both before the merge.
  - Part 12's message bounded its stretch by its first new line ("from records part 11's ninth cut at 11:39 IST").
  - "from records part 12's fourth cut at 14:12 IST" would match. B1–B3 force a re-cut, so this cure costs nothing extra.
- **A3. Several quotations drop or alter the source's markdown.** The words and figures hold in every case:
  - line 253 and row 147: "None. B6 and B7 …", where the source reads "**None.** B6 and B7 …";
  - row 147: "the substance is true; …", where the source reads "The substance is true; …";
  - line 255 and row 148: MAKER-4622's bold and backticks are dropped ("B1's nine are restored, byte-equal to `96a6c051`" is "**B1's nine are restored**, …" in the source; row 148 also drops the backticks);
  - line 255: "56 … front 7 …; engine 20; notify 7; console 22" renders a bulleted list as a semicolon run;
  - lines 260, 262 and row 153: "E*" where the source has the escaped `E\*`, which renders the same.
  - Lines 263 and 265 keep the bold, so the practice is not uniform.
- **A4. Row 161 breaks the table.** Its task cell quotes "ast after docstring equal: True | bytes after docstring equal: True | def test_ equal: True" with unescaped `|`, so a markdown renderer splits the row into extra columns and shifts its model, token, tool-use and wall cells. My own cell parse did the same. Escape the bars as `\|` in a later row or correction.
- **A5. Row 152 says door 4570 "could not be resumed".** Its own parenthesis and line 257 say a cross-window resume "was not tried". "Could not" states an impossibility nobody measured; "was not resumed" is the measured form. I confirmed where the transcript sits: the other window's tasks directory.
- **A6. Three premises in my brief differ from the bytes.** None affects the unit.
  - (a) The copy carries no redaction disclosure, because all three counts are 0 and copy-report writes none then. Its first line is the hand's saved-verbatim note from the source, and the message's "1 carry no disclosure" is right.
  - (b) #297's merge time cannot be read from main's docket: main ends at line 251 (14:11). It is tip line 254, and the message's "by the docket's own line" is true of the tip.
  - (c) The saved 4625 file has one hand note line, not one per re-check. Each re-check opens with the door's own first line naming which re-check it is.

## Could not verify

- **Every harness token figure** in lines 252–274 and rows 145–163. The task notifications are in the hand's transcript, which is not mine to read. I corroborated the tool-use figures (they equal the per-pass tool_use counts) and the wall figures (within 2–13 s of the transcript spans), but not the tokens.
- **The NOPUSH run's printed lines quoted in line 256** ("cherry-picked 13 commit(s): …", "NOPUSH: the landing is cut and checked at 3addb883 … nothing pushed"). No capture exists. From git I re-derived 14 commits and 58 paths, the 13 `-x` sources and 40 of 47 identical blobs. I did not re-derive the "5 … and 2 …" split.
- **Line 252's check_landing "✓ all five checks clean" for #297's cut.** No capture of the 12v4 run exists. CI's "the deterministic checker" passed on #297.
- **The hand's own probes** in lines 255, 258, 260 and 266: the ast walk "12 of 12", the thirteen-commit cherry-pick probe, the five names present or absent, `git apply --check`. I checked what git shows (parents, numstats, line numbers, blobs, callers, hashes), not the probes.
- **Line 259's cause** "`set -e; false; echo …` printed its echo". This is the hand's test, and I did not re-run it.
- **Line 268's time** "removed at 15:07 IST". This is the hand's act; the tag's existence I did verify.
- **Whether door 4570 could have been resumed across windows.** Neither the hand nor I tried it.

## Cost

- **Tokens:** about 0.26 M by my context counter: 14,986,905 after reading the brief, 14,735,180 at the last reading before writing this report. The write adds a little. It is not a billing figure.
- **Tool uses:** about 108, counted by hand, including this hand-back.
- **Wall time:** 15:42:32 IST (the first command's `date`) to about 16:08 IST.
- **Machine time:** one ledger-module run (0.5 s) and one person-data scan; no suite, no container, no σ.
- **Agents spawned:** none. **Delegated:** nothing.

REFUSED

**I did not write a file.** This harness tells sub-agents not to write report `.md` files. This message is the re-check, to be appended verbatim to `P/doors/records-13-DOOR-4629.md` after the first report. `P/`, `T/`, `M/` and `E/` are as defined in the first report.

## Re-check at 809ad876 (#301, the re-cut), written 2026-09-26 16:12 IST

### R0. What was run

- **The tip.**
  - `git fetch` at 16:06:33 IST gave `origin/main` = `5f149842d9425cb4c025468a844960d7ebd4fea3`, unchanged.
  - PR #301 is OPEN on `claude/land-records-13v3-2026-09-26` at `809ad87620585992dc79c31ce8f407c9861539ae`: one commit, parent `5f149842`, committed 16:05:54 +0530.
  - #300 is CLOSED at 10:35:46Z (16:05:46 IST) with mergedAt null, and `ls-remote` finds none of its branch.
  - Only the v3 branch exists, locally and on the remote. The `records-13` and `records-13v2` branches are gone.
- **Where I judged.** In a detached throwaway worktree `door-4629-r2`, now removed: `git worktree remove` rc 0, and `worktree list | grep -c door-4629` prints 0.
- **The diff** (`git diff --numstat origin/main HEAD`, 4 files, +840/−0):
  - `evidence/doors/records-part12-2026-09-26/DOOR-4625.md` +786 (A);
  - the docket +30;
  - the register +22;
  - `session/HANDOFF_LOG.md` +2.
- **The PR body and title.** The body equals the message less the subject and the trailers, plus the standard footer. The title equals the subject.
- **The trailers**, read with `git interpret-trailers --parse`: `Landing-Basis: unattended · … the review: records door 4629 (dispatched on the part's first pushed cut and resumed by message on each later cut it reviews, …)`, `Co-Authored-By`, `Claude-Session`.
- **CI on #301 at 16:11 IST.** The deterministic checker and vitest are SUCCESS, the six shards were still IN_PROGRESS, and the CI door is a could-not-judge COMMENT (10:36:52Z). I do not gate on CI.

### R1. Append-only

- **Byte-prefixes.** Main's bytes are a byte-prefix of each file (Python `startswith` True):
  - the docket: 213,652 → 250,013 (+36,361), lines 251 → 281;
  - the register: 81,043 → 104,660 (+23,617), lines 144 → 166;
  - the log: +205.
- **#300's bytes are kept.** #300's docket and register are each a byte-prefix of #301's. Lines 252–274 and rows 145–163 are unchanged, and the new material is lines 275–281 and rows 164–166 only.
- **No deletions.** Zero `-` lines in all four files.
- **The ledger.** `git diff --quiet origin/main HEAD -- exchange/CAPABILITY_LEDGER.md` gives rc 0.
- **The log line.** `## 2026-09-26 16:05 IST — records part 13 … ruling 89's one line — cut from main 5f149842`.

### R2. Each finding against the cure

| finding | the cure at 809ad876 | status |
|---|---|---|
| B1 (the copy's note) | Line 1 now reads "… the door's later hand-backs (its re-checks) are appended after the first report in order, each opening with the door's own first line naming which re-check it is." It is `cmp`-equal to `P/doors/records-12-DOOR-4625.md`, and lines 2–786 are identical to #300's copy (`diff` rc 0). The body after the note equals `"\n\n".join` of the four SubagentHandback texts plus "\n", each found once. The three re-checks open "This message is the re-check …", "… the second re-check …" and "… the third re-check …". | cured |
| B2 (door 4576's "cumulative") | Line 280 and row 165 point at line 262 (label and 14:46 IST exact) and row 155. They name the two passes, give row 17 as the run, and give my true form verbatim: "cumulative over the run (its re-check of `c2ed568c`) and this confirmation". | cured |
| B3 ("eighteen reports") | Line 279 points at line 256 (label and 14:32 IST exact) and gives my three measurements. Its "the pushed cut's 19 are those 17 plus BYPASS-4571 and DOOR-4627" is exact: `diff` of the two records commits' `evidence/` lists shows only those two added. | cured |
| A1 (the trailer) | "dispatched on the part's first pushed cut" | cured |
| A2 (the stretch bound) | "from its first new docket line, at 14:12 IST, to this cut; records part 12's landing, #297, merged at 14:25 IST by the docket's own line". The generator reads `{tfirst}` from the line (`P/cut-records-13.sh:58`). | cured |
| A3 (markup in quotations) | Lines 253–273 and rows 145–163 are append-only and unchanged. | stands, cosmetic |
| A4 (row 161's bars) | Row 165 gives the escaped reading. Row 161 itself still splits for a renderer: 10 unescaped bars, where every other new row has 8. That is all the append-only law allows. | cured in the record |
| A5 (row 152) | Row 165 gives "door 4570 was not resumed (… a cross-window resume was not tried)". | cured |
| A6 (the brief's premises) | Needed no cure. | n/a |

### R3. The message, sentence by sentence

Every sentence holds against the bytes. The first-report table stands for the unchanged clauses, and these are the changed ones:

- **The byte counts.** The two extensions give +36,361 / 213,652 and +23,617 / 81,043, which are my measurements and `P/copies-records-13v3.txt` alike.
- **The new lines.** They number 30, file lines 252–281. My re-extraction of the 30 labels, joined with "; ", equals the message's span exactly.
- **The landings recorded as merged.** #297, #298 and #299 remain the only `**#N merged` lines (254, 271 and 273), and all three are MERGED on gh.
- **Records door 4629's verdicts.** "#300 (REFUSED)", from line 278, the only `**Records door 4629 SAFE|REFUSED` line.
- **The ledger counts.** They equal the module's own printer at the tip: rows 212 … SUPERSEDED 1. `P/ledger-records-13v3.txt` is identical to v2's.
- **The guard.** It printed "the added lines of 4 staged file(s) … 0 added line(s) carry it", and my own scan finds 0 in 840 lines.
- **The rest.** The copy's first three lines carry no `*Landed copy:` line, and 0 paths move under packages/, web/, db/, verifier/ or tools/.

### R4. The docket's new lines (275–281)

I checked every quoted span mechanically against my saved report, the run logs and the reports (`M/r2/quotes2.py`). The only spans matching nothing outside the docket itself are the founder's words in line 277 and the hand's own proposed forms.

- **275.**
  - Every quoted run line is verbatim in `P/cut-records-13v2-run.log`, including "message generated: 3989 bytes; 23 new docket lines" and "pushed claude/land-records-13v2-2026-09-26 tip 3319b582".
  - #300 was opened 10:11:23Z (15:41:23 IST).
  - The first attempt matches `P/cut-records-13-run.log` (mtime 15:40): it ends at `File "<stdin>", line 24` / `AssertionError`, with no "message generated", no check_landing and no push. With `set -eo pipefail` the commit step is never reached, and no `records-13` branch remains anywhere.
  - "the generator now reads the tip's docket" holds (`p12=[l for l in tip_docket …]`). The first attempt's own code is not preserved (see Could not verify).
- **276.**
  - My transcript's first line (`T/a4f41fa…`) is 10:12:26Z (15:42:26 IST).
  - Row 164 is my dispatch row.
  - The brief at `E/…/briefs/records-13-DOOR-4629.md` is `cmp`-equal to the one I was given.
- **277.**
  - The founder's quotation is the hand's relay from its own transcript, which I do not read (see Could not verify).
  - "the two required checks stand green (they do at 15:57 IST)" holds: #300's deterministic checker completed 10:11:38Z and the oracle 10:24:13Z (15:54:13 IST).
  - The handoff note `exchange/HANDOFF-2026-09-26-afternoon.md` exists on the evidence branch, added in `558e102a` at 15:58:52. The branch is pushed: the remote equals HEAD `de987d08`. See A9 for the tense.
- **278.**
  - My saved report (`E/…/doors/records-13-DOOR-4629.md`, `cmp`-equal to `P/doors/records-13-DOOR-4629.md`) is the hand's note line, a blank, my SubagentHandback text (27,167 chars, 16:03:49 IST) exactly, and "\n". That is saved verbatim.
  - The three B headings are copied exactly.
  - The A1–A6 summaries are fair.
  - The could-not-verify list is partial (A8).
- **279.** Pointer, label, figure and measurements all hold (R2).
- **280.** Pointer, label, row 17 and the true form all hold (R2).
- **281.**
  - Closed at 16:05:46 IST, its branch deleted.
  - Row 166 is my hand-back row.
  - Its "(next line)" and "door 4629 resumed on it by message" point past this cut (A9, A10).

### R5. The register's new rows (164–166)

- **164.** My dispatch at 15:42 IST, from my transcript's first line, and the brief path hold.
- **165.** It points at rows 155, 152 and 161, and each resolves. Its quotations of rows 155 and 152 are in those rows, and its escaped form is row 161's text with `\|`.
- **166.**
  - The B1–B3 quotations are my headings verbatim.
  - My counts "about 108, counted by hand" and "about 0.26 M by my context counter" are verbatim.
  - The harness figure of 117 tool uses equals the 117 tool_use blocks in my first pass (`T/a4f41fa…`). My hand count was 9 under.
  - 21 min 37 s is 14 s over my transcript's span (15:42:26 → 16:03:49 IST).
  - I could not verify 279,941 tokens.
  - "every other sentence of the message held" and the one-item could-not-verify list are A7 and A8.
- **Table shape.** Every new row has 8 unescaped bars except row 161.

### R6. The walls

- **Sealed paths.** None of the 4 paths is sealed.
- **Person-data.** `packages/spine/pii.py` returns `[]` for each file's added lines (786, 30, 22, 2; 840 in all), and check_landing's capture says "clean over 840 added line(s) in 4 file(s)".
- **Names.** The build machine's account name and the co-founder's first name and surname occur 0 times in the added lines, the message and the PR body.
- **The ledger module.** `SPINE_TEST_WORKER=4629 python3 -m unittest packages.spine.tests.test_capability_ledger` gives `Ran 3 tests in 0.534s` / `OK`, rc 0.
- **A clean tree.** `git status --porcelain --ignored` printed 0 lines before removal.
- **Nothing walled.** Nothing walled was opened, and no repository-wide search was run.

### BLOCKING at 809ad876

**None.**
- B1, B2 and B3 are cured, and so are A1, A2, A4 and A5.
- I found no false statement of fact in the 30 new lines, the 22 new rows, the message or the trailers against the bytes, git, gh or the transcripts.

### Advisory at 809ad876

- **A7. Row 166 says "every other sentence of the message held".** My first report's table marked two sentences "loose" rather than "holds": the stretch bound (A2) and the trailer's "first cut" (A1).
  - The row goes straight on to "A1–A6 advisory", and line 278 describes both, so the record read whole does not mislead.
  - A later row could say "held, the stretch bound and the trailer's wording loose (A1, A2)".
- **A8. Line 278 and row 166 relay my could-not-verify only in part.** Line 278 lists three items and row 166 one, neither marked "among them". My list had seven. The four missing items:
  - line 252's check_landing for #297's cut (no capture);
  - line 259's `set -e` cause (the hand's test, not re-run);
  - line 268's "removed at 15:07 IST" (the hand's act);
  - whether door 4570 could have been resumed across windows.
  - THE_HANDOFF §3.17 asks that a door's hedges travel whole. A dated line in the next part naming the four would close it.
- **A9. Two lines record acts ahead of the acts.** This is the class line 257 names, though here each act did follow.
  - Line 277 was committed at 15:57:36 (`E/` `dea74ddf`). It says, under "Taken:", "the handoff note is exchange/HANDOFF-2026-09-26-afternoon.md on the evidence branch, the branch pushed; the memory's resume point rewritten". The note was added at 15:58:52. The memory I did not check.
  - Line 281 is in the 16:05:54 commit. It says "door 4629 resumed on it by message", and my resume arrived at 16:06:27 IST (`T/a4f41fa…` line 465).
  - Both are now true, except the unchecked memory. Future-tense wording would have been exact.
- **A10. Line 281's "(next line)" resolves only on the evidence branch.** It is `E/` docket line 282 ("(16:07 IST) **Records part 13 re-cut from main `5f149842`, pushed and opened as #301**"). #301's docket is a byte-prefix of that one. In this landing the pointer has nothing below it, and it lands with part 14 (the shape of door 4625's A17).
- **A3 stands**, cosmetic. Row 161's rendering stands too: the law allows only the correction row.

### Could not verify at 809ad876

- **The founder's words in line 277** ("We're close to the session limit … Then stop."). They are relayed from the hand's transcript, which I do not read.
- **The first attempt's generator code.** `P/cut-records-13.sh` has since been edited (mtime 16:05). Its stdin line 24 still falls on the `#297 merged` lookup, which is consistent with line 275's account, but the old line itself is not preserved.
- **"the memory's resume point rewritten"** (line 277).
- **The harness token figure of row 166** (279,941), and every other harness token figure.
- **#301's shards.** They were still running at 16:11 IST.

### Cost of this re-check

- **Tokens:** about 0.05 M by my context counter: 14,723,279 after my first hand-back, about 14,675,000 at this writing. It is not a billing figure.
- **Tool uses:** 26 by my own count this time, including this hand-back. My first pass's harness figure of 117 equals its transcript's tool_use count, so my "about 108" was 9 under.
- **Wall time:** 16:06:33 IST (the first command's `date`) to about 16:14 IST.
- **Machine time:** one ledger-module run and one person-data scan.
- **Agents spawned:** none. **Delegated:** nothing.

SAFE
