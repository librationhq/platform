*Saved verbatim by the orchestrating hand from maker 5092's round-22 SubagentHandback message (MB-1 LAND round 10, PARTIAL under the load rule: the window's STAGING-1 banner-head literals moved to 2026-10-14, a new stand-in and two date controls built, the dry run and controls not yet run; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:46 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed. Not carried.*

MAKER 5092, round 22 (MB-1 LAND round 10): PARTIAL. **resume.**

The load rule stopped me before the dry run. The 1-minute load read 16.41 at 15:44:30 IST and 16.75 at the last reading, both above 8. Everything before the dry run is done. Not run yet: the controls and the dry run, because each one runs the window just as the dry run does. So the control strings and the dry-run diff are not established. No module was run.

STATE
- Clock (`date`): opened 15:37:39 IST, closed 15:44:40 IST, 2026-10-15.
- H at open was 19cbd5add. H at close is f16e75999 ("records: STAGING-1's gate running from clone3 …"), which is your commit, not mine.
- H porcelain is 0 and W porcelain is 0. Nothing was written in H or W. No fetch, no gh, no module, no container.
- Round 9's files are kept with cp -p in <S>/mb1-land/round9/r9/ (25 files):
  - the 21 files SUMS lists, plus SUMS itself, the template, dry-run-stand-r9.txt and records-door-brief-5136-draft.txt;
  - all 21 match round 9's SUMS by sha256 and bytes;
  - round 9's SUMS sha16 is e4afeaa8257d8ef9.

THE LITERAL
- STAGING-1's final banner <S>/5100/land/banner-staging1.txt: sha16 81ffdcb5b09a49e0, 1 line, 4,715 bytes, as you measured.
- I wrapped it with STAGING-1's own rule (free-tree-window-staging1.sh:295: textwrap.fill width 78 with the "> " prefix). The first line is:
  > **⟢ 2026-10-14 · EVERY STAGED EVENT IS KEPT, BY THE SCHEMA, FOR EVERY WRITER
- It is 78 characters, the same length as before; only the date moved.
- Filled with evidence/doors/staging-1-2026-10-13/DOOR-STAGING1-banner-5140.md, the banner wraps to 67 lines. 5100's final dry run (<S>/5100/land/round10/dry-b.txt:42) says the same: "Would insert 67 banner lines + 1 blank".

BEFORE → AFTER. diff of r9's window against the new one (also saved as WINDOW-DIFF-r10-vs-r9.txt):
166c166
< if fp.count(anchor) != 1 or not fp.split(anchor, 1)[1].startswith("> **⟢ 2026-10-13 · EVERY STAGED EVENT IS KEPT, BY THE SCHEMA, FOR EVERY WRITER"):
---
> if fp.count(anchor) != 1 or not fp.split(anchor, 1)[1].startswith("> **⟢ 2026-10-14 · EVERY STAGED EVENT IS KEPT, BY THE SCHEMA, FOR EVERY WRITER"):
314c314
< assert s.split(anchor, 1)[1].startswith("> **⟢ 2026-10-13 · EVERY STAGED EVENT IS KEPT, BY THE SCHEMA, FOR EVERY WRITER"), "STAGING-1's banner must sit directly below the anchor"
---
> assert s.split(anchor, 1)[1].startswith("> **⟢ 2026-10-14 · EVERY STAGED EVENT IS KEPT, BY THE SCHEMA, FOR EVERY WRITER"), "STAGING-1's banner must sit directly below the anchor"

- The window was made by build_r10.py, which edits the template and asserts 2 replacements, then pin_5092.py. Results: "typed shas re-checked: 7"; "bash -n exit 0"; the window is 348 lines, 34,954 bytes.
- WINDOW SHA16: 5d491e494599c8db (round 9's was 38841ff63f968374).
- SUMS SHA16: 744eb76f9658a484 (22 entries):
  - 17 unchanged;
  - the window moved;
  - new: controls_r10.sh (replaces controls_r8.sh), build_r10.py (replaces build_r9.py), stand10_swap.py, and filled/land-msg-mb1.r10.stand-3e19db3f4.txt (replaces r9's fill; it differs only by the base sha, checked).
- The one other place the package records the window sha is records-door-brief-5136-draft.txt, re-pinned 38841ff63f968374 → 5d491e494599c8db (1 line; r9 copy kept).

FOR THE HAND: THREE EXISTING CONTROLS WOULD NOW STOP AT :166
- Controls 13, 14 and 15 pass through the order guard. On round 9's stand-in, whose banner is still dated 2026-10-13, they would now be stopped at :166 before the check they exist for.
- So I made a new stand-in:
  - stand10 is round 9's bea2abefc plus one commit, 3e19db3f4, made by stand10_swap.py with a fictional example.edu identity.
  - That commit replaces STAGING-1's round-8 banner block (53 lines + 1 blank) with the final banner, filled and wrapped as its window inserts it (67 lines + 1 blank). numstat: "39 25 fix_plan.md".
  - Its bare remote is stand10-main.git, with main at 3e19db3f4.
- controls_r10.sh moves controls 1 to 17 onto stand10 and adds two controls ("bash -n exit 0"):
  - c-date :166 runs the window on round 9's stand-in (bea2abefc, 2026-10-13 head). It must refuse with: "REFUSE: STAGING-1's banner is not directly under the Now anchor: MB-1 lands directly after STAGING-1".
  - c-date :314 runs a copy of the window with only :166 put back to 2026-10-13, on the same stand-in. It must stop at the banner step: "STAGING-1's banner must sit directly below the anchor".
  - The positive case is the dry run on stand10.
  - Not run (load).

SWEEP OF THE FIVE TEXTS: 0 HITS. No text names STAGING-1's banner date, and none gives 2026-10-13 as STAGING-1's date. I swept with a Python regex for "2026-10-1[34]" and case-insensitive "staging" over the five texts:
- Every 2026-10-13 hit is the rulings' date (RULINGS_2026-10-13.md, "his general delegation of 2026-10-13", "the founder's rulings of 2026-10-13"): banner 1, land message 3 lines, log entry 1.
- The 2026-10-14 hits are "labelled copies made on 2026-10-14" (land message line 11) and "Written by maker 5092 on 2026-10-14" (both READMEs, line 3).
- The STAGING-1 hits name it with no date.

TO RESUME (when the load is 8 or below; $R9 = <S>/mb1-land/round9). $R9/bin/gh is round 9's stand-in script, not the gh CLI; it answers only the open-PR count, with 0.
1. PATH="$R9/bin:$PATH" bash "$R9/controls_r10.sh" "$R9" > "$R9/controls-run-r10.txt" 2>&1
2. PATH="$R9/bin:$PATH" DRY_RUN=1 SKIP_LEDGER=1 EXPECT_BASE=3e19db3f4 LANDMSG="$R9/filled/land-msg-mb1.r10.stand-3e19db3f4.txt" BANNER_DOOR=exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r2-5120.md bash "$R9/free-tree-window-mb1.sh" "$R9/stand10" > "$R9/dry-run-stand-r10.txt" 2>&1
3. diff "$R9/r9/dry-run-stand-r9.txt" "$R9/dry-run-stand-r10.txt", pasted whole.

I make no prediction of that diff's content. The base sha (3e19db3f4) and the bare-remote path differ from round 9's stand-in, so lines that print either can appear in it.

FILES CHANGED (sha16 / lines / bytes, all under <S>/mb1-land/round9/)
- free-tree-window-mb1.template.sh: 004e9cb8a5d2d4ee / 348 / 34,361
- free-tree-window-mb1.sh: 5d491e494599c8db / 348 / 34,954
- records-door-brief-5136-draft.txt: 17c6eef90ad273c6 / 19 / 12,230
- SUMS-mb1.txt: 744eb76f9658a484 / 22 / 2,120
- new controls_r10.sh: 9bc8c882349f8380 / 92 / 10,195
- new build_r10.py: 6ebabea555ae13bc / 13 / 1,009
- new stand10_swap.py: 190f0b6c8f4f217f / 18 / 1,505
- new filled/land-msg-mb1.r10.stand-3e19db3f4.txt: 7fc7555d07efa92b / 35 / 14,953
- new WINDOW-DIFF-r10-vs-r9.txt: da462ec259b7706d / 8 / 700
- new stand10/fix_plan.md: ded951d56cd11242 / 22,704 / 1,544,910 (round 9's was 81e5f45cea167a8f)

Also new: the stand10/ stand-in and stand10-main.git/. Round 9's stand/ is untouched: HEAD bea2abefc, porcelain 0.

REVERT
cp -p "$R9/r9/free-tree-window-mb1.template.sh" "$R9/r9/free-tree-window-mb1.sh" "$R9/r9/SUMS-mb1.txt" "$R9/r9/records-door-brief-5136-draft.txt" "$R9/"
rm -rf "$R9/stand10" "$R9/stand10-main.git" "$R9/controls_r10.sh" "$R9/build_r10.py" "$R9/stand10_swap.py" "$R9/filled/land-msg-mb1.r10.stand-3e19db3f4.txt" "$R9/WINDOW-DIFF-r10-vs-r9.txt"

BRANCH SHA PUSHED: none. MB-1's branch claude/mb1-recut-5080 is still at db89321a77e298cbfa467c5c88e9bcd054e9a361. All three reads agree: H's local ref, H's refs/remotes/origin/ ref (as of its last fetch; I did not fetch), and W's HEAD.
