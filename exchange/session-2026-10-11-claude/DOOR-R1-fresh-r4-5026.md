*Saved verbatim by the orchestrating hand from door 5026's round-4 SubagentHandback message (DOOR-R1-fresh round 4 under §4.8b over R-1's cure3 texts; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:15 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5026, round 4 (§4.8b): the cure3 of R-1's fifth cut

**Who checked.** Door 5026, rounds 1–3 before this one.

How I worked:
- Read-only: nothing edited, committed, pushed or fetched; no `gh` write; no shims.
- The window ran only with `DRY_RUN=1`, with `TMPDIR` pointed at my scratch. It was empty afterwards and nothing was left in `/tmp`.
- No `cd` in any command chain. The walled paths are named, never opened.
- I wrote only under `<S>/5026/r4/`: the filled and tampered message copies, the dry-run output, the trailer parse and a word-diff helper.
- Model served: `claude-opus-5-5`, per the harness's system text. The effort setting is not visible to me.
- Clock: start 13:06:39, dry run 13:09:29, end 13:12:04 IST on 2026-10-13 (`date`).

## Measured opening
- **The cure3 files** (lines · bytes · sha256/16), all equal to the brief:
  - message `34 15570 a232cba88363ec2e`
  - log entry `6 4154 3afed03f2d1f3ff9`
  - banner `1 2496 f4f1a814aac50ca0`
  - window `91 11547 af36e4500a04491a`; full sha `af36e4500a04491adb3eaab82a66656dfe9dfa7552a91b122bd75cb50fe1bb99`
  - sentence table: 77 lines, 75 rows
- **The earlier files are untouched:** cure2 message `24219198…`, cure1 entry `02a7201f…`, banner `cb2ed56d…`, cure2 window `f5b41d12…`, and the fifth cut's message `156ec8a6…` and window `0986978d…`.
- **The clone:** HEAD `659efeedd`, 11 A, 0 ignored. `fix_plan.md` is `bf531433…` and the log `244825e2…`.

## 1. My round-3 A1, as applied: cured
**Changes against the earlier cuts** (word-level diffs):
- **Message:** lines 22 and 24 only.
- **Banner:** one clause appended to its freeze sentence.
- **Entry:** the same clause, plus the two report names.

**The message's exceptions clause.** It reads "…R-2's landing is read from main itself, and the facts of this landing's own review after the freeze, door 5026's rounds 2 and 3, the founder's re-ask of 12:20 IST and his ruling 272, are each read from the file it names." It covers every post-freeze fact in the message, and each one names its file:
- **Round 2** names `DOOR-R1-fresh-r2-5026.md`. Its clock line 12 reads 07:19:51–07:33:43, and its verdict line 169 reads `REFUSED`.
- **Round 3** names `DOOR-R1-fresh-r3-5026.md`. Its clock line 13 reads 12:40:50, with the dry run at 12:45:39, and line 122 reads `SAFE`.
- **The re-ask and ruling 272** name `RULINGS_2026-10-13.md` batch 4. Line 35 reads "asked 12:20 IST on 2026-10-13", and line 39 is ruling 272, "R-1's road (item 35)". H's founder batch has no 12:20 entry, so the rulings file is where the re-ask is read from.
- **Nothing else** in the message is dated after the freeze except the base placeholder, which the window fills.

**The banner's and the entry's new clause.** True against the records:
- "07:19 to 07:33" and "12:40 to 12:45" match my reports' `date` lines.
- "Refused a second time … on the landing message's reading of class 1, and signed the cure in its round 3 … under his ruling 272" is true; ruling 272 is at line 39.
- "A file not on main": `git cat-file -e 659efeedd:exchange/RULINGS_2026-10-13.md` fails, and the file is absent from the clone.
- "Carried by MB-1's prepared package": in `<S>/mb1-land/clone2` (HEAD `659efeedd`) the file is staged `A`. `cmp` against H's file → 0, and the index blob hashes `1ad36a6e…`. MB-1's round-3 report says the same at line 52 (its line-5 change) and line 55 (its line-7 change).
- That form is the honest one. It states what the package holds now and claims no landing, unlike "lands with MB-1", which is the class of door 4844's round-1 B2.
- The banner and entry now tell the same history as the message: "refused once", then "refused a second time". The entry's two added report names are absent from main, as are the other two reports (checked at `659efeedd`).

## 2. My round-2 A2, as applied: cured
- **What I meant:** ruling 241's competing reading of the three record lines (round 2, `DOOR-R1-fresh-r2-5026.md:144`–`145`; round 3, `DOOR-R1-fresh-r3-5026.md:111`). I did not mean class 1. Class 1's over-reading is already disclosed in line 24.
- **The new line-22 sentence,** "The competing reading puts them in the class ruling 241 withholds, his selected option texts.", names the competitor by class and quotes no option text. That is what I asked for.
- **The accounting is complete and true under §4.8b:**
  - Round 1: all thirteen advisories (A2–A5 and A8 in the texts; A6, A7, A13 in the window; A9 the freeze; A10 the table; A12 the scan; A1 and A11 agreed).
  - Round 2: all eight. A1, A3 and A5 applied. A2 in line 22. A4 measured by me in round 3. A6 and A7 left to the hand. A8 by design, in my words at round 2 line 159.
  - Round 3: all four. A1 and A2 applied; A3 and A4 left to the hand.
  - Each matches my reports, round 3 lines 49–54 and 103–113.

## 3. The window
- **Against the cure2 window,** `diff` shows lines 5, 24, 32, 34–36, 49, 52, 67 and 72.
- **The three pins** equal the measured shas of the banner `f4f1a814…5256`, the entry `3afed03f…7d14` and the message `a232cba8…04ad` (with the fill mapped back).
- **Unchanged:** 91 lines, line 60 still `python3 -I -`, and `bash -n` passes. The self-check against the third cut's window gives exactly its named hunks.
- **The guard on line 49:** `[ ! -e exchange/RULINGS_2026-10-13.md ] || { echo "REFUSE: …"; exit 1; }`. It runs after `cd "$D"`, so it tests the clone. Line 38 already refuses any dirty or untracked path, so "exists" can only mean "tracked on the base". The condition is correct.
- **Its controls.**
  - The dry run proves it passes when the file is absent from main.
  - My C8 below proves it refuses when the file is present.
  - The hand's ordering, R-1 before MB-1, follows. I see no reason against it.
  - Of R-1's other "not on main" targets (the later state-notes lines, the batch lines, the four door reports), MB-1's 41 staged paths touch none. Only this one file needs the guard.

## 4. Dry run at `659efeedd`, controls, checker, scans
`EXPECT_BASE=659efeedd LANDMSG=<S>/5026/r4/land-msg-cure3-filled-659efeedd.txt DRY_RUN=1 TMPDIR=<S>/5026/r4/tmp bash free-tree-window-r1-5.cure3.sh`. The filled copy is my own `sed` fill and differs from the cure only on line 24. Exit 0:
```
hits 66; unlisted 0
DRY RUN — nothing written. Would insert 34 banner lines + 1 blank (+35 -0) at fix_plan.md line 19, directly under the Now anchor, above: > **⟢ 2026-10-12 · THE RI HARDENER NAMES ITS CATALOGS AND PI
  first: > **⟢ 2026-10-11 · THE CODEX CLOSEOUT AND THE THREE SETTLED ANSWERS JOIN
  last:  > integration, under Q93, is planned to follow; it has not yet been gated.
  longest line 78 chars
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621: ## 2026-10-11 — records landing: the Codex closeout and the three settled answers join mai
DRY RUN — every refusal passed; the window was not opened
```

**Controls,** all exit 1:
- Placeholder (the unfilled cure3) → `REFUSE: placeholder left`
- Tampered word ("from the file it names" → "from the freeze") → `REFUSE: the message differs from the pinned bytes beyond its base sha`
- Wrong base `e397136c5` → `REFUSE: HEAD 659efeedd != e397136c5`
- C8, the window piped with line 49's test pointed at the present `RULINGS_2026-10-11.md` → `hits 66; unlisted 0`, then `REFUSE: exchange/RULINGS_2026-10-13.md is on main, and the texts call it a file not on main`

Afterwards the clone was untouched: 11 A, 0 ignored, the same shas, and mtimes 12:30:02, 02:57:13 and `.git/index` 12:30:10.

**Checks.**
- `python3 -I <clone>/evals/check_landing.py --message land-msg-r1-5.cure3.txt` → exit 0; the filled copy → exit 0. I did not print the value.
- Trailers: `git interpret-trailers --parse` exit 0, exactly three (Landing-Basis, Claude-Session, Co-Authored-By). The blank line and trailer block are byte-identical to r1-3's.
- Person-data with main's `pii.py`: banner `[]`, entry `[]`, message `[(34, ['email'])]`, the attribution trailer.
- Door 4960's span-list classes hit only message lines 22, 32 and 33, as before.
- Quotations: 31 fragments, all verbatim by count against door 4841's labelled copy, door 4844's report, my four reports, the frozen state notes and both rulings files. A 32nd is a command shape.
- Banner wrap: 34 lines, longest 78, and it joins back to the text. Entry: 6 lines, starting with a blank line and `## `.

## 5. The seven new table rows: every cited line resolves
- **B10b:** round 2 lines 12, 129, 169; round 3 lines 13, 122; rulings line 39; MB-1's report lines 52 and 55; window line 49.
- **M16c:** `RULINGS_2026-10-11.md:29` carries "option texts you selected"; round 3 lines 108–111; round 2 lines 144–145.
- **M30e:** round 1 lines 127 and 141–174; round 3 line 109.
- **M30f:** round 2 lines 141–159; round 3 lines 49–54 and 108–111.
- **M30g:** round 3 lines 97–99 (`**None.**`), 122 and 103–113 (A1–A4; line 114 is the blank that closes the list).
- **M30h:** rulings lines 35 and 39; round 3 lines 103–107.
- **L4b:** as B10b; the two reports are absent from main.

## BLOCKING

**None.**

## Advisory

- **A1. Line 22's next sentence now has a shifted antecedent.**
  - After the inserted sentence, "The hand put that reading to the founder" reads as the competing reading. Batch line 253 put the door's reading to him and asked "say if you read it otherwise".
  - "The hand put its reading" would be exact.
  - "Them … his selected option texts" also takes in the Q94 r3 packet's line 7, which is question text.
- **A2. "Carried by MB-1's prepared package" is true now but carries no date or citation.**
  - It is true at 13:1x. If MB-1 is re-cut without the file, it goes stale on main.
  - A clock or a citation of MB-1's report would anchor it.
- **A3. The texts say round 3 signed "the cure" (the cure2 bytes).**
  - The cure3 bytes that land are read by this round 4, which no text names. A records door asking which door read the landed bytes will need this report.
- **A4. Carried over from round 3.**
  - Check the window's sha (`af36e450…bb99`) immediately before the run.
  - The freeze is dated 02:58:25.

## Could not verify
- **A real run of the window, and the gate.** Neither has run; I ran only the dry run.
- **The founder's continuation command.** It exists only in the session.
- **His rulings 271–274 beyond the hand's record of them.**
- **That `cut/` equals the live files at 02:58:25.**
- **That the Codex session wrote the Q92 R2 packet.**
- **My slip:** one read-only call ended with `echo ====`, which zsh rejected. No effect.

SAFE
