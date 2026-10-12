*Saved verbatim by the orchestrating hand from worker 5062's SubagentHandback message (DOOR-R2-records over PR #326, the §4.7 eight facts and §4.6; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 01:12 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# Records door 5062: PR #326 (R-2, third landing, sixth cut), §4.7 and §4.6

**Opening, as measured.**
- **Clock (`date`).** Started 00:39:46 IST on 2026-10-12 (19:09:46 UTC on 2026-10-11). Finished 01:07:07 IST.
- **Independence.** I built none of R-2 and had read none of it before this run.
- **State of the tree and the remote.**
  - H's `main` and HEAD are both `a2eed0dfb`.
  - The remote's main is `a2eed0dfb42a3…` (`gh api …/git/ref/heads/main`).
  - One PR is open: #326. Head `349be7922b59…` on `records-third-landing-sixth-cut-the-build-session-s-restore`, base `a2eed0dfb`, one commit, created 2026-10-11T15:48:26Z.
  - H's `git status --porcelain` showed the same five dirty entries at the end as at the start. The porcelain of S/r2-5/clone was empty at the end.
- **What I wrote.** Only S/5062/, which I deleted at 01:07. I ran no fetch, push, window, gate or PR action. I read the remote only through `gh`.

**The verdict in two sentences.** All eight facts hold against the bytes and the remote, and §4.6's conditions 2 and 3 hold. I refuse on one ground that is not in the bytes: merging now would settle the founder's open batch item 37 by default, against the rule the hand set for this landing (B1); lifting it needs his answer, not a re-cut.

## The eight facts

**1. Shape: holds.**
- **The same eight paths.** `gh pr diff 326 --name-only` and `git -C S/r2-5/clone diff --name-only a2eed0dfb 349be7922` list the same eight: the six payload files, `fix_plan.md` and `session/HANDOFF_LOG.md`.
  - The two full patches are identical apart from the abbreviation length of their `index` lines. With those lines removed, `diff` exits 0.
- **Additions only.** `--numstat` (added/deleted): RULINGS 91/0, cost-ledger 253/0, labelled copy 303/0, BATCH 200/0, REFUSALS 62/0, STATE 427/0, fix_plan 38/0, log 20/0. Apart from the `--- ` headers, no line of the patch begins with `-`.
- **fix_plan.**
  - The anchor is at line 17.
  - Deleting lines 19–56 of `349be7922:fix_plan.md` and running `cmp` against `a2eed0dfb:fix_plan.md` exits 0.
  - The inserted block is 37 lines, every one starting `> `, the widest 78 characters, then one blank line. Python confirms it equals the window's `textwrap.fill(width=78, "> ", break_long_words=False, break_on_hyphens=False)` of `banner-r2-5.txt` (True).
  - The 2026-10-04 banner follows it directly.
- **The log.** `349be7922:session/HANDOFF_LOG.md` equals the base, then `\n`, then `S/r1/log-entry-resume.txt`, then `log-entry-landing-r2-5.txt` (Python, True).

**2. The doored bytes: holds.**
- **The six payload files.** For each row of `S/r2-5/PAYLOAD-SHAS.txt`, three things agree:
  - `git show 349be7922:<path> | shasum -a 256` and `| wc -c` give the row's sha and size;
  - the payload file hashes the same;
  - the row appears as `| path | bytes | sha |` in the message's table.
  - All six match.
- **The texts (first 16 hex of sha256).** Each equals door 5039's round-3 pin:
  - banner `4c1a2e5383643ff9`
  - landing entry `cc4dede9883533b0`
  - window `9a6f0242ae380faf`
  - resume entry `b8c3d8df09b005f4`
  - cured message `66645bdf8b797474`
  - The refused sixth cut hashes `8687aced6863bcfd` and the fifth cut `4b5ef0090584b1fc`, as door 5039 recorded.
- **The window that ran is the doored one.**
  - `diff S/r2/free-tree-window-r2.sh S/r2-5/free-tree-window-r2-5-clone.sh` reproduces the window's own `window-diff-vs-r2.txt`, written at 19:54:36 (`cmp` exit 0).
  - The window file and the banner file are both unmodified since 19:31:41.

**3. Banner and message facts: they hold. One omission from the record (A1) and the governance point (B1).**
- **In flight.** I counted with Python over the frozen register.
  - It has 245 table rows. In 26 of them the last cell is exactly `in flight`:
    - 7 continued rounds: rows 224, 242–246 and 248;
    - 19 dispatches: rows 203, 204, 209, 210, 217, 219, 221, 225, 235–241, 247 and 249–251. Row 251 is 4983.
  - The table's last column names 16:
    - LED-1 2, LED-2 1, LED-3/4 2, FD-1 1;
    - STORE 1, QG-1r 1, corpus 1;
    - J1 1, J2 1, J3 1, J4 2, J5 1, retention 1.
  - Message:44 names 10: rows 203, 204, 209, 210, 237–241 and 251.
  - The two sets are disjoint, and 16 + 10 = 26.
  - Rows 211–212 read REPORT-ONLY.
- **Rulings.**
  - `grep -c '^\*\*Ruling '` gives 22 in the frozen file (235–256) and 24 in H's live file (257 and 258 added).
  - `head -c 24814 live | cmp - frozen` exits 0, so the frozen copy is a byte-prefix of the live file.
  - RULINGS:3 records twenty-two questions in six rounds, at 14:45:31. RULINGS:13 is ruling 237.
- **The 49 lines.**
  - **Door 4960's copies are what its report says.** S/4960/payload matches the table in door 4960's report: STATE 111173 `0d240bca`, BATCH 38102 `93da4216`, REFUSALS 9211 `7e51007f`, LEDGER 269051 `57ad90c9`, RULINGS 24814 `ac0f7516`, labelled copy 19018 `3e12ea7c`.
  - **difflib over physical lines, those copies against the frozen copies:**

    | file | replaced | added |
    |---|---|---|
    | STATE | 49 | 426–427 |
    | BATCH | 52, 70, 92 | 197–200 |
    | REFUSALS | 60 | 61–62 |
    | register | 206–208, 211–212, 218, 220, 223 | 226–253 |
    | RULINGS | none | none |
    | labelled copy | none | none |

  - **The total is 49, with 0 deleted.** That splits as 36 + 5 + 8:
    - 36 of the session's later writing: BATCH 197–198, the 8 register rows changed in place, and the 26 rows 226–251;
    - 5 redacted lines;
    - 8 lines of notes: four blank-plus-note pairs.
  - The banner's "2 in the batch, 34 in the register" therefore holds.
  - One working file is stale. `S/r2-5/CHANGED-SINCE-4960.txt` still totals 47 = 36 + 5 + 6. It predates the register's 16:04 note, and nothing that lands quotes it.
- **The seven redactions.** I read only the inserted text, never the removed spans.
  - STATE:49, BATCH:52/70/92 and register rows 237 and 241 each cite by reference under ruling 241. REFUSALS:60 carries `/Users/<account>/`.
  - The notes count 1, 3, 1 and 2, which makes 7.
  - I rebuilt originals by hash only and printed nothing:
    - **STATE and REFUSALS:** each original is door 4960's copy, and its full sha equals the note's. The redacted line is the only line that differs.
    - **BATCH:** with door 4960's three lines restored and the note dropped, the rebuild is 38716 bytes, `db269fd3a6a08657…`, which equals the note.
- **The growth sentence (message:3).** I measured against the second freeze, `S/r2/payload`. Its pins are OK, and SNAPSHOT-TIME-2 reads 10:15:38.
  - The REFUSALS copy is a byte-prefix and the labelled copy is identical.
  - STATE first differs at line 49, BATCH at line 52 and the register at line 139.
  - The sentence is exact.
- **#324.**
  - `gh pr view 324`: CLOSED at 2026-10-11T04:44:32Z, `mergedAt` null.
  - Its head's check runs: ten `completed|success`, and the door `completed|failure`.
  - Review 5481880587 is by `libration-door[bot]`, CHANGES_REQUESTED at 04:22:45Z. Its meta line (:7) reads "model served: claude-haiku-4-5-20251001, claude-opus-5; effort requested: xhigh".
  - Its headings at :75 and :85 are verbatim the two that message:20 quotes. Python matched each quoted inside `“…”`, once each.
- **#325.**
  - CLOSED at 2026-10-11T13:32:45Z (19:02:45 IST), `mergedAt` null, head `e4933797ea32…`.
  - The latest check runs on that head: ten `completed|success`, plus the door `completed|failure`. With `filter=all` there are 13, because the door ran twice (114462384771 and 114479805504, both failure).
  - Reviews 5483217868 and 5483455921 are both `libration-door[bot]`, both COMMENTED, both headed `## THE DOOR COULD NOT JUDGE`, and both say "the harness exited 1".
    - Attempt 1: output_tokens 64000 and thinking_tokens 64000.
    - Attempt 2: duration_api_ms 0 and every token count 0.
  - Origin still carries #325's branch at `e4933797ea32` (`gh api …/branches/<name>`).
- **Door 5019's headings.**
  - `**B1. The message's wave table … so does git.**` is at DOOR-R2-records-325-5019.md:140.
  - `**B1. The account of door 5019's refusal … ground 3-A applied).**` is at DOOR-R2-records-r2-fourth-cut-5019.md:104.
  - Each heading occurs exactly once, in quotes, in each of the banner, the message and the log entry. Both reports end REFUSED.
- **Door 4923's round 3.** Its B1–B4 headings occur verbatim as `**…**` in DOOR-R2b-banner.md (round 3 begins at :137). Its four could-not-verify items are at :203–208, and its last line is REFUSED.
- **The wave table.**
  - I parsed 15 rows, taking the unit, the branch, and every 9-hex sha in the tip cell: 31 shas in all.
  - `git merge-base --is-ancestor <sha> refs/heads/<branch>` in H passes for all 31, the 15 tips among them.
  - At 00:52 IST, `git branch --contains 830c3c157` printed `claude/store-gate-cures-4862-r2` and `claude/store-native56-4965`.
  - **Bracket citations.** Message:28–44 holds 147 worker-id and sha tokens. 144 appear in the rows they cite, and the other three resolve elsewhere:
    - row 49 says "over the same tip", and row 47 carries `758fb6b9`;
    - `cbf3fcd89` is the parent of `8e4aaed7c`;
    - `d96dde38b` is at STATE:318, inside a 10:56 section.
- **Clocks.** Each one traces to a frozen record:
  - 08:11:12: STATE:246 and register row 122;
  - the 08:09 stop: STATE:244 and :274, and register row 131;
  - 08:30, 08:49, 08:52, 09:16, 09:28, 09:31/09:40, 09:47, 10:12, 10:23, 10:56, 11:12, 11:15, 14:46 and 15:01: STATE headings;
  - "about 13:45": STATE:421;
  - 04:22 UTC and 10:14: REFUSALS:31 and :29;
  - 14:57: REFUSALS:58, and row 225 reads "launched by the hand 14:57:07 IST";
  - the item-14 addendum at 10:12: BATCH:163;
  - items 1–16 closed: BATCH:194, at 14:46.
- **Door 4960's report** (DOOR-R2-disclosure-3.md). I read :1–36 and :180–215 only.
  - The 15:03 copies are at :5.
  - 59/6 and 53/0 are at :18–29, with REFUSALS:60 listed under two classes.
  - The categories message:16 attributes to it, including "attribution address", "tool-call id" and "`local_` session label", are at :31–36.
  - `## BLOCKING` / `**None.**`, with its condition verbatim, is at :180–182.
  - A2–A4 are relayed as the door wrote them (:191–200), and so is its could-not-verify list (:205–213). Its last line is SAFE.
  - "Main already carries it in 12 files": `git grep -l -F` for RULINGS:3's identity at `a2eed0dfb`, with walled paths excluded, gives 12.
- **Door 4920.**
  - The labelled copy reads "Finished … 08:05:44" (:8).
  - Its reading: BLOCKING None, A1–A8, six could-not-verify items, SAFE.
  - Its re-check: B1, two could-not-verify items, last line REFUSED.
  - It carries 0 `model served` lines.
  - Scan 5, in the local original (:439–486): "All five files may land as frozen", BLOCKING None, two advisories, two could-not-verify items as relayed, SAFE.
  - Message:18's `3e12ea7cc27df7ef…` agrees with the table's full sha and with the landed bytes.
- **The scan.** I ran `TMPDIR=S/5062 sh S/r2/scan-r2-3.sh S/r2-5/payload H`; the script's sha, `21ad0d29ea2ed129…`, is the window's pin. It printed `hits 53; unlisted 0` and exited 0.
- **The ruling-28 relay.** STANDING_AUTHORITY.md:68–73 holds the clause that a could-not-judge may never be written as an approval (main and H agree, `cmp` 0). The message records #325's door as could-not-judge and never as an approval.
- **The fifth and sixth cuts.**
  - **The refused capture** (`land-capture-r2-5.txt`) passes 0a, 1, 2 and 3 (BINDING HOLDS once). At 3b it prints "branch derived from the message: records-third-landing-the-build-session-s-restore-point-and", then "land: ✗ REFUSED — origin already carries a branch … Rename the subject." It has no RESULT line, and nothing was committed.
  - **The message diffs.**
    - `diff land-msg-r2-5.txt land-msg-r2-6b.txt` gives `1c1` and `3c3`.
    - A word diff shows three changes: the subject gains ", sixth cut"; "This is the fifth cut: … quoted … applied" becomes "The fifth cut quoted … and applied"; and one sentence is added.
    - `diff land-msg-r2-6.txt land-msg-r2-6b.txt` gives `3c3`, which is door 5039's one-phrase cure.
  - **The payload is unmoved.** `diff -r S/r2-4/payload S/r2-5/payload` exits 0, and the two PAYLOAD-SHAS files `cmp` 0.
  - **The order of events.** Door 5039's round 1 SAFE (19:51:56) came before the window (19:54:36). Its round 3 SAFE (20:07:26) came before the gate (GATE-START-6, 20:08:17).
- **What the record leaves out.** The sixth cut's account says "the same door re-reads the two changed lines before the gate runs again". It was written at 20:05:28, after that re-read had refused at 20:03:56. Neither the refusal nor the hand's reading of it lands (A1 and B1).

**4. Commit = PR: holds.**
- **The commit message.** The raw commit object's message (`git cat-file commit 349be7922`, after the header) matches `land-msg-r2-6b.txt` byte for byte (`cmp` exit 0). `log -1 --format=%B` adds only a trailing newline.
- **The title.** `gh api …/pulls/326 -q .title` matches the message's line 1 (`cmp` exit 0).
- **The PR body.** In the raw JSON, the PR body equals message lines 3–50 (the body plus the three trailers) followed by one `\n` (Python, True).
- **The remote commit.** Tree `fdbbd1c45dd6…`, parent `a2eed0dfb`. The remote branch tip is `349be7922b59…`.

**5. Nothing of his: holds.**
- There are 0 `-` lines.
- ⌁ and ⚑ each occur 0 times in the whole patch.
- No `+++` or `---` path matches `sheets/`, either lane, `DOSSIER`, `crucible/ANSWERS` or `.env`.
- I read `tools/session.py`'s SEALED list at `349be7922` with `ast`: 12 paths, none of them among the eight.
- The base fix_plan and log survive byte for byte (fact 1).
- **A class scan of the added lines** found no email-shaped string, placeholder, `local_` id, session id, home path or UUID.
  - The two `/private/tmp/` hits are `store-normal-capture-<random>` placeholders in door 4920's labelled copy (:163, :294).

**6. The capture: holds.**
- **`land-capture-r2-6b.txt` (652 lines).**
  - **Headers.** There is one run header, `== land: THE LANDING CONTROL (MX-06) ==` at line 1, and the closing `== land: PULL REQUEST OPENED …` at line 638. The third cut's GREEN capture has the same shape (lines 1 and 613).
  - **The invariants.**
    - one `== RESULT: GREEN ✅ ==` (line 621);
    - `BINDING HOLDS` exactly twice (lines 15 and 622);
    - `pull/326` (line 640).
  - **The tree.** Step 4 reads "-- 4 · verifying · index tree fdbbd1c45dd65dad0619b4783b34a4495ce654d8", which equals `git rev-parse 349be7922^{tree}`.
  - **The interpreter.** "This gate ran Python 3.14.3" (line 643).
  - **The web tests.** vitest reads "Tests  371 passed (371)".
  - **The oracle rows.**
    - the five drift rows ✓ and the Card ✓;
    - canon-pins, spine-statespec and db-apply ✓;
    - the four gate-checks ✓;
    - that makes seven `✓ pass` lines;
    - the two waivers read "WAIVED … NOT REMOVED".
  - **No failure marks.** There are 0 `✗`, and all 16 "FAIL" substrings sit inside ✓ test names.
- **`land-capture-r2-6.txt` (601 lines)** has the same index tree.
  - It shows "spine-statespec … ✗ TIMEOUT" at line 586, with every other row ✓.
  - It ends "== RESULT: RED ❌ ==" and "land: ✗ RED — the oracle failed. Nothing committed."
- **`land-capture-r2-5.txt`** is the step-3b refusal described in fact 3.
- **Neither of those two committed.** The clone's reflog shows the clone (19:07:19), then the checkout and the single commit, both at 21:18:21.
- **My checker run left no trace.** The only pycache newer than GATE-START-6b is `evals/__pycache__/check_landing.cpython-314.pyc`, dated 20:50:16, which is inside the gate's run.

**7. The model that judged: recorded. Whether it was the most capable is NOT ESTABLISHED (A2).**
- **Check runs.** `gh api …/commits/349be7922…/check-runs --paginate` returns eleven runs, all `completed|success`:
  - AI code review (advisory);
  - console witnesses (vitest);
  - shards 1–6;
  - success-condition (the oracle);
  - the deterministic checker;
  - the door (libration-door), which ran from 15:48:33Z to 16:30:20Z.
  - With `filter=all` there are still 11, so nothing was re-run.
- **Reviews.** `gh api …/pulls/326/reviews` returns one review.
  - 5484055706, by `libration-door[bot]` (a Bot), APPROVED at 2026-10-11T16:30:15Z, on commit `349be7922`.
  - Its body opens "libration-door — records door, exit 0 → APPROVE" and ends "RECORDS SAFE".
  - Its meta line (:7) reads: "harness: claude; model served: claude-haiku-4-5-20251001, claude-opus-5; effort requested: xhigh; tokens in/out: 939460/201958".
- **Variables.** `gh variable list` gives DOOR_MODEL `opus` (set 2026-09-12T11:36:08Z), DOOR_EFFORT `xhigh` (2026-09-10T06:02:33Z) and DOOR_HARD_TIMEOUT 2800.
- **`tools/door.py` at the commit.**
  - The fallbacks are `best` and `max`, and `MODEL_FAMILIES` is `("opus","sonnet","haiku","fable")`.
  - Here the request was the `opus` family and the served families were {haiku, opus}. The requested family was served, so the program correctly raised no could-not-judge. Its own comment names this mixed serve as a case it does not refuse.
- **Ruling 7** (main:RULINGS_2026-09-08.md:281–305).
  - Door 5019 could establish neither of the following on #325. On #326 I can establish what served and what effort was asked for.
  - xhigh is within ruling 7's highest-or-second-highest band.
  - Whether claude-opus-5 was the most capable model reachable on that path that day I cannot establish, and the record leans the other way (A2).
- **Merge state.** `gh pr view 326 --json mergeStateStatus` reads CLEAN.
- **Branch protection on main.**
  - Required checks: `success-condition (the oracle)` and `the deterministic checker`, strict.
  - `required_pull_request_reviews` is present, with `required_approving_review_count` 0 and dismiss_stale_reviews true.
  - enforce_admins is true, linear history is required, and force pushes and deletions are off.

**8. The declared basis.** The trailer form holds, and the rulings half resolves. The command half rests on the hand's word alone. The road the message claims is B1.
- **The trailers.** `git interpret-trailers --parse < land-msg-r2-6b.txt` returns Landing-Basis, Claude-Session and Co-Authored-By. The last blank line is line 47 of 50, so the three are contiguous.
- **The checker.** `python3 -I S/r2-5/clone/evals/check_landing.py --message S/r2-5/land-msg-r2-6b.txt` exits 0 and prints the `founder 2026-10-11 · rulings 235–256 …` basis.
- **The rulings half.** exchange/RULINGS_2026-10-11.md lands with rulings 235–256, dated this day. It is the hand's record of his question-tool answers, recorded at 14:45:31.
  - Ruling 241 (:29) governs what the records may carry of his words; ruling 237 (:13) is the road.
  - The clause the trailer quotes is identical, character for character, to the clause in BATCH:163's item-14 addendum (10:12).
- **The continuation command's section 8.** It exists only in the session, and the hand attests it (message:22). I cannot establish it: NOT ESTABLISHED.
- **The session trailer.** Its value equals the session link in my own context's attribution instruction. I compared them with `[ = ]` and did not print either. The 18:55 receipt I cannot see.
- **Sealed paths.** None moves, so the question of a founder basis against an unattended one does not arise.
- **The road.** Message:20 and the banner say this landing takes ruling 237's road. That road ends in a clause the hand, by its own reading for this landing, has triggered, and that clause is unanswered: see B1.

## §4.6, as it reads now, in order

1. **The records door has returned SAFE: not met.** This report refuses (B1).
2. **The raw API: met.** Eleven runs, all `completed|success`, with `success-condition (the oracle)` among them. That is §4.5's list of ten plus `the deterministic checker`, which branch protection requires.
3. **State, merge status and reviews: met.**
   - At 01:00:20 IST, `gh pr view 326 --json state,mergeStateStatus,reviews` read `OPEN` · `CLEAN`.
   - The one review is by `libration-door`, and it is `APPROVED`, so the door's most recent review is an approval.
   - Protection carries `required_pull_request_reviews` with 0 approvals required, so the door's APPROVE passes on either branch of §4.6(3)'s sentence.
- **Ruling 27's conditions** (STANDING_AUTHORITY.md:57–63) are otherwise met:
  - the oracle is green;
  - the basis is declared;
  - it is retrievable for the rulings, but not for the command (NOT ESTABLISHED, as on #324 and #325);
  - no checker that judged these landed bytes has refused. Door 5039's refusal was of `land-msg-r2-6.txt`, its round 3 signed the landed `-6b`, and door 5019 never judged the landed texts;
  - at least two checkers that built none of it have signed: door 5039 (the texts), door 4960 (the payload, its condition met) and the repository's door (the PR).

## BLOCKING

**B1. Merging #326 now would settle the founder's open batch item 37 by default, against the rule the hand itself wrote for this landing under his ruling 237 (§4.7(8), the road this landing says it takes; START_HERE law 3).** Message:20 and the banner say this landing takes ruling 237's road (RULINGS_2026-10-11.md:13); the option he selected, cited here by reference, ends the fresh-door road at a third refusal with a page to him. Before that event, the hand wrote down what the page means for this landing. At STATE:525 (19:33), dispatching fresh door 5039, it wrote: "its sign opens the window; its refusal pages him and nothing lands". It applied the same reading to R-1 at STATE:564 (19:56): "Nothing is landed, and nothing will be until the founder answers batch item 35". Door 5039 then refused the sixth cut (DOOR-R2-fresh-2-sixth-cut-5039.md, 20:03:56), opening with "I REFUSE this cut: one sentence is false (B1)" and saying "This is the first refusal from the different door ruling 237 names, so on the brief's own terms nothing lands and it pages the founder." At 20:05 the hand recorded a narrower reading as batch item 37, "for the founder to overrule": it treated the refusal as §4.8b's cure loop, because "the refusal is of wording inside a cure of a mechanical gate refusal, not of a fact". It then went on to the gate and opened this pull request. The same door's SAFE on the cure says "This sign judges the text only. It does not settle that question." No answer to item 37 is on any record I can read: the live batch has no item-37 addendum, the state notes through 00:55 IST on 2026-10-12 record none, and the live rulings file ends at 258, recorded before item 37. The hand's 00:38 plan goes straight from this door to the merge. The hand's reading may be right, since the page was sent before the gate. But it is the reading of the interested party, which the hand itself offered him to overrule, and a merge cannot be taken back in an append-only history: once it happens, item 37 is decided whatever he answers. This is not a defect in the bytes and needs no re-cut. On his answer to item 37, whichever way it goes, a re-check of this one ground by me or any door that built none of it can lift the refusal, and every other fact in this report stands. Until then the merge waits; START_HERE law 3: "Then stop and say what waits on him."

## Advisory

- **A1. Door 5039's round-2 refusal is not in the permanent record, and neither is the hand's reading of it.** I concur with door 5039's round-3 A1.
  - The message was cut at 20:05:28, after the refusal at 20:03:56.
  - "The same door re-reads the two changed lines before the gate runs again" is true, but it says nothing of the refusal.
  - Once item 37 is answered, the answer and door 5039's rounds 2 and 3 belong in the next records landing.
- **A2. Ruling 7: the served model is recorded, and the record suggests a more capable one has been reachable on that path.**
  - The door was served claude-haiku-4-5-20251001 and claude-opus-5, with effort requested xhigh. That ran under DOOR_MODEL `opus`, re-pointed on 2026-09-12T11:36:08Z from the program's `best` fallback, and DOOR_EFFORT `xhigh`.
  - Ruling 7's recorded words (RULINGS_2026-09-08.md:286–294) name Claude Fable 5.1 for Claude Code.
  - Main's fix_plan.md:1806–1809 and :2252–2257 record that `best` served Opus 5 on the runner, and that `DOOR_MODEL=fable` then served Fable there on 2026-09-10. The hand's own trailer names Claude Fable 5.1.
  - I found no record on main of why the variable was moved to `opus` (git grep over main, walled paths excluded).
  - Whether Fable, or a newer Opus, was reachable on the runner on 2026-10-11 is NOT ESTABLISHED.
  - A substitution that is recorded is not a refusal. Ruling 7 gives the re-pointing to the hand, so the hand owes either the reason or the re-point.
- **A3. The repository door's points on #326, resolved against the bytes; its posted body is cut at the head.**
  - Its could-not-judge item 1, a one-hex divergence in the labelled copy's digest: there is none. Message:18's `3e12ea7cc27df7ef…` agrees with the table's full value, and the landed file hashes to the table.
  - Its A3-1: the #324 headings are verbatim at review 5481880587:75 and :85.
  - Its A3-2: "BLOCKING none" is door 4960's `## BLOCKING` / `**None.**` (:180–182) and scan 5's own BLOCKING `**None.**`.
  - Its A3-3: door 4960's :31–36 does name the attribution address, tool-call ids and `local_` session labels.
  - Its 5-a, the 12 files: holds (fact 3).
  - Its posted body begins mid-token at line 9 ("726`; [143]=…"), so the opening of its checks 1–3 is missing. The meta line (:7) and the closing are intact. This is a matter for the door program, not for this landing.
- **A4. Wording points carried forward; none is false.**
  - The repository door's A3-4: door 4923's round 3 has A1–A5, and "A1–A4 are applied" leaves out A5, which is the door's own error and needs nothing.
  - The repository door's A3-5, and door 5039's round-2 A1: the banner and log entry that land say "this fifth cut … is read by a fresh door before the window" inside a sixth-cut commit. Message:3 discloses this.
  - The repository door's A3-6: the log's "the last two" can be read two ways.
  - Door 4999's A1: register rows 238 and 240 carry short runs of selected option texts and are not redacted, while rows 237 and 241 are. The rule was applied unevenly, though the full texts land in the rulings file anyway.
  - The banner's "two more in the register's later rows that repeat option texts he selected" compresses the register note's wording, which is "repeated phrases of the option text".
- **A5. The doctrine has fallen behind the repository.**
  - §4.5 and §4.6(2) say ten check runs. There are eleven: the eleventh is `the deterministic checker`, which branch protection requires.
  - §4.6(3)'s protection sentence allows two states: no review object, or a review object that requires the door's approval. The live object is present but requires 0 approvals, a third state. Both readings pass here.
- **A6. Two paths in the brief are wrong.**
  - `CUT-DIFF-vs-r2-3.txt` is in `S/r2-4/`, not `S/r2-5/`.
  - `PAYLOAD-SHAS.txt` is in `S/r2-5/`, not under `payload/`.
- **A7. One clock in the hand's live notes is off, for the records landing that will carry them.**
  - The addendum to STATE's 20:47 section says the re-run "started at 20:47:0x IST".
  - GATE-START-6b.txt reads 20:45:34, the capture's vitest shows "Start at 20:45:41", and the 00:38 section says 20:45:34.
  - This is §8 E-11's class: a clock written without reading `date`.
- **A8. The labelled door copy carries a fixture credential (class only, value not printed).**
  - At :169 and :296, door 4920 names the fixture database password.
  - Main's `packages/spine/tests/db_util.py` carries the same 4-character value: 6 lines contain it as a substring, where the door said 2.
  - Its door judged it fixture class, and the gate's `pii-lint` passed. This measures the repository door's 5-b.
- **A9. My slips, on the record.**
  - One read-only command began with `cd /;` inside a chain, while measuring door 4960's copies. That is §8 E-3's class; it changed nothing.
  - Some tool outputs, in my context only, showed:
    - the founder's git identity (RULINGS:3);
    - part of the attribution address (an `od` of the PR body's tail);
    - phrases from the option texts selected in rulings 235, 237 and 241;
    - one phrase from door 4960's could-not-verify list that may be his words.
    - None of these is reproduced here.
  - zsh did not word-split `$spec` in one loop, and one search hit ugrep's complexity limit. I re-ran both in Python.
  - `python3 -I …/check_landing.py` ran inside the clone. I checked afterwards: no new file appeared, and the porcelain stayed empty.
  - Of door 4960's report I read :1–36 and :180–215 only, never its per-file sections or its list of redactions owed.
  - I opened and printed no walled path, and every repository search excluded them.

## Could not verify

- **Item 37.** I found no answer from the founder, and I cannot establish whether ruling 237 wants his word after the fresh door's refusal. The hand's reading is NOT ESTABLISHED (B1).
- **The 19:33 page.** STATE:525 says the hand paged him "in the same hour with both reports named" over door 5019's two refusals. No batch item names those reports; the page may have been made in the session.
- **The continuation command and its section 8: NOT ESTABLISHED.** The hand attests it, and only BATCH:163, the hand's own record, corroborates the clause. The rulings themselves are the hand's record of his answers; his act behind them is beyond my reach.
- **The session trailer's provenance.** I cannot see the harness's attribution instruction to the hand, its 18:55 receipt, or whether the third cut's local id named this session.
- **The register's original** (`c0cf87e9…`, 286258 bytes). The originals of rows 237 and 241 are in no copy I may read.
- **The door's model.** Whether claude-opus-5 was the most capable model the CI harness could reach on 2026-10-11, and why DOOR_MODEL is `opus` (A2).
- **The window's own stdout.** No capture of it exists, so I verified the tree and the diff file it left instead.
- **What I checked only partly.** I compared door 4920's could-not-verify lists, not each of its hedges. I scanned the 36 later lines mechanically and found nothing attributed to him; doors 4999 and 5039 read them whole.
- **Whether an automatic push reviewer accepts the payload.**
- **My own effort setting.** My context names the model as Opus 5.5 (claude-opus-5-5).

REFUSED
