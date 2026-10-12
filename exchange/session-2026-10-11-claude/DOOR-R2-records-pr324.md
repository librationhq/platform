*Saved verbatim by the orchestrating hand from worker 4925's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 09:28 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# RECORDS DOOR, PR #324 (records landing R-2), worker 4925

I am an independent, read-only door and wrote none of this landing. I checked head `db27b2d02459f3cc2f774e9ffb70f6fb9dd7f47e` (parent `a2eed0dfb`, one commit), fetched from GitHub into my scratch clone `…/scratchpad/4925/clone`. Clock: 09:24:12 IST, read from `date`.

**1. Diff = payload.**
- `git diff --name-status a2eed0dfb db27b2d02` shows 5 files added (A) and 2 modified (M), with 877 insertions and 0 deletions. No other path is touched.
- For each of the five added files, the sha256 and `cat-file -s` of the blob equal `PAYLOAD-SHAS.txt` and the frozen copy. All five print MATCH: 146446/0b41541f…, 19018/3e12ea7c…, 26725/3e74562f…, 2550/3231433c…, 57463/db930ef9….
- `fix_plan.md`: difflib finds a single `insert` (lines 17→17..36) and nothing else. The block is 19 lines and sits directly under `## Now` and its blank line. Its widest line is 78 characters. Joining the block's lines gives `banner-r2.txt` exactly, and it equals the window's own `textwrap.fill(width=78, "> ")` (`free-tree-window-r2-clone.sh:47`).
- `session/HANDOFF_LOG.md`: the head file equals the base file followed by `"\n"`, then `log-entry-resume.txt`, then `log-entry-landing-r2.txt`, byte for byte.

**2. Message.**
- `git log -1 --format=%B` is 7191 bytes and the file is 7190. They are equal once the trailing newline is set aside.
- `git interpret-trailers --parse` finds three trailers, `Landing-Basis`, `Claude-Session` and `Co-Authored-By`, with every pipe status 0.
- `check_landing.py --base a2eed0dfb --head db27b2d…` passes all five checks ("✓ all five checks clean"), exit 0. Person-data was clean over 877 lines in 7 files.
- `check_landing.py --message land-msg-r2.txt` also exits 0.
- The PR title equals the commit subject, and the PR body equals the message body (7010 = 7010).
- Identities: the R-2 author and committer are both "Deepanker Seth". Main's last ten commits have that author on all ten, and committer "Deepanker Seth" on six and "GitHub" on four. I compared addresses by hash only and printed none.

**3. Counts and shas against the remote bytes.**
- The table's five sizes and sha256s match (item 1).
- The landed copy carries the door's figures:
  - 117 files: copy :116.
  - 169 lines in 81 files, and 30 in 26: :129.
  - 58 residue lines: :153.
  - 13 line numbers named for cure: :163–167 (1+1+1+2+8).
  - "about 9": :196.
  - 107 unread reports: :197 and :244.
  - 183 files with `claude-501`: :240.
  - 115 report paths: :231–232.
- Eight advisories, A1–A8, at :220–240.
- Three rounds: rounds 1–2 are in the copy (:251 SAFE, :303 REFUSED). Round 3 is local only (original :330 SAFE).
- Re-check figures: row 121 and lines 1–120 at copy :275 and :301. B1's three lines are at :280.
- Thirteen batch items: FOUNDER-BATCH headings 1–12 plus item 13 at :126.
- The nine tips in the landing entry equal FOUNDER-BATCH:143–151.
- Prefixes: the first 56003 bytes of STATE hash to `7af414e7…` and the first 2105 bytes of REFUSALS to `06b6a7f4…`. Both equal the door's 08:05 values.
- Copy: its body, with the two header lines dropped, equals the local original's first 18,574 bytes (whose sha is `a2443ed2…`, as the header says) after the `/Users/<name>` substitution. That prefix holds exactly 3 occurrences.
- Register :121 records Opus 5.5 at xhigh. The copy has no served-model line.

**4. Paths.**
- On the branch: the five files, `exchange/HANDOFF-2026-10-01-usage-limit-stop.md`, `tools/session.py`, `exchange/CHECKER_CHANGES.md` and `tools/stranger_sources.json` all resolve.
- `exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md` and the `FOUNDER-RELEASES…json` are absent from the branch, as the landing entry says. Both exist at local `820f50b8`, and the release file's sha256 there begins `945a60e91ebdec24`, as cited.
- `DEFINER-GATE-POLICY-PROPOSAL*` is absent from the branch (0), as the message says.
- I sampled ten report paths, every 11th of 101 tokens: all ten are ABSENT and none of their basenames appears anywhere on the branch.
- The pins on the branch equal the resume entry: CARD `e6859954…`; Vision `512407f882187748aefa…`.

**5. Basis.** `Landing-Basis: founder 2026-10-11 · his continuation command…` parses. The message says the command exists only in the session and that a records door must write NOT ESTABLISHED. **NOT ESTABLISHED**: the PR has no reviews and no comments (`gh pr view --json reviews,comments` returns both empty), and the branch has no October rulings file.

Ruling 13's three conditions:
- (i) **The suite is green in the gate.** CI is still pending.
- (ii) **A checker that built none of it signed.** Door 4920 gave SAFE on the four (local report :249, and the re-check's "may land as frozen" at :269) and SAFE on the copy (:330). Door 4923's round 2 is SAFE (`DOOR-R2b-banner.md:131`). All of these are **local only**, except the copy's rounds 1–2.
- (iii) **The basis is declared in the commit.** The trailer parses.

**6. Disclosure.**
- Main's `pii.non_fictional_pii` over all 877 added lines finds 0 hits.
- `noreply@` appears 0 times in the added files. Its one occurrence is message line 27, the trailer.
- No added line contains an email-shaped string, `sheets/`, `founder-lane`, `sealed-lane`, `DOSSIER`, `crucible/ANSWERS`, `1_Truth`, the hold-close folder names or the account name.
- The remaining hits are classes and labels, not values:
  - `/Users/` appears ×7, each as `/Users/<account>` or a bare class name.
  - `claude-501` appears ×4, as a class name or a count.
  - `/private/tmp` appears ×5: generic, or the `<random>` placeholder.
  - `.env` appears ×9, as a word.
  - "Libration Docs" appears ×1, as a grep-class name at copy :41.
  - `~/` layouts appear ×8, which door 4841 found already on main.
- The message contains no `/Users/`, `claude-501` or `/private/tmp`.

**7. Capture.**
- `land-capture-r2-clone.txt:595`: `== RESULT: GREEN ✅ ==`. This is the only RESULT line.
- BINDING HOLDS appears at :11 and :596.
- The index tree at :15, `3ec10ae0…`, equals `db27b2d02^{tree}`.
- :613 `pr      https://github.com/librationhq/platform/pull/324`.
- The first run, `land-capture-r2.txt:610`, went RED on the same tree. The `spine-statespec` failure lines (:583–587) list only `.claude/worktrees/…` paths, which is environmental, and :612 reads "Nothing committed".
- The message claims nothing about this landing's own gate. "none has been gated at its landing tip" is about the nine build landings.

## BLOCKING

**None.**

## Advisory

- **A1. "none has been gated at its landing tip (STORE's gate ran GREEN on its earlier commits 758fb6b9 and 315a46e23, state notes)" (message:23; banner) leaves out a run this landing's own payload records.**
  - Register :112 records "tip `830c3c157` … tip: gate GREEN (stdout 94616793…)", and FOUNDER-BATCH:148 reads "`830c3c157` (cures 3–6; gate GREEN)".
  - The local report `store/M-S4e-cure-6-report.md:64` shows this was the `db-apply` gate, the same kind of run the parenthetical calls "STORE's gate".
  - Read as `land.sh`, the sentence is true. Read as the parenthetical's own sense of "gate", it is false for STORE. Door 4923's A1 accepted this wording on the premise "no landing gate has run on it".
  - It errs toward understating, and the payload carries the correction. It deserves a later line pointing back to it.
- **A2. The resume entry cites "C's last two sections" of `exchange/HANDOFF-2026-10-01-usage-limit-stop.md`.**
  - The file resolves on the branch, but neither section does: `grep -c '18:46:25\|19:31:05'` returns 0. The sections are at local `e884b36e9:2292` and `:2317`.
  - The landing entry's disclosure covers only "the Codex checkpoint", and R-1's frozen window and message never name this file (count 0). So these two cites will not resolve after R-1 either.
- **A3. The landing proceeds against the session's own explicit stop.**
  - STATE:242 (08:09) says "The next act is the founder's … When his word arrives the order is R-1 → R-2 → …".
  - The message discloses only the reversal of order. The landing entry says the hand froze and doored the payload "after" the stop.
  - Whether section 8 of the earlier continuation command covers R-2 on its own is a question for the founder (see Could not verify).
- **A4. The local `DOOR-R2-restore-point-disclosure.md` now ends REFUSED (:433).** That verdict is from an ACT-0 scan, not R-2. R-2's verdicts are at :249, :301 and :330. Anyone citing the local file should cite by line, not by its last line.

## Could not verify

- **NOT ESTABLISHED:** the founder's continuation command of 2026-10-11 and its section 8 wording. They exist only in the session.
- **CI is not finished.** `gh pr checks 324` exited 8 at 09:24 IST: the deterministic checker, console witnesses (vitest) and shard 5 passed; shards 1, 2, 3, 4 and 6 and "the door (libration-door)" are pending. Merge condition (i) is open until the raw API shows them green (§4.5).
- Whether `claude/checkpoint-continuation-20260923` is on the remote. The brief limits my remote reads.
- The served model of doors 4920 and 4923; neither carries a served-model line.
- Whether an automatic push reviewer accepts these files.

SAFE
