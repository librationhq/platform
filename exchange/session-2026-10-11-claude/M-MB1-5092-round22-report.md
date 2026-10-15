*Saved verbatim by the orchestrating hand from maker 5092's round-22 SubagentHandback message (MB-1 LAND round 10, COMPLETE after the resume: the window's STAGING-1 banner-head literals at :166 and :314 moved to 2026-10-14, 19 controls refuse, the dry run on the new stand-in exits 0; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:07 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed. Not carried.*

MAKER 5092, round 22 (MB-1 LAND round 10): COMPLETE. The resume ran.

Both banner-head checks in MB-1's window now expect STAGING-1's final banner, dated 2026-10-14. All 19 controls refused, including both c-date controls with the window's own strings, and the positive dry run on the new stand-in exited 0. Its diff against round 9's dry run is two lines: the stand-in's remote path and the banner-head date.

STATE
- Clock (`date`): the partial ran 15:37:39 to 15:44:40 IST; the resume ran 16:05:07 to 16:06:13 IST, 2026-10-15.
- H across the round, all your records commits, none mine:
  - 19cbd5add at open;
  - f16e75999 at the partial's close;
  - 59791cee1 at the resume;
  - 5260eb5b8 at close ("records: records door 5142 dispatched on #334 …").
- H porcelain is 0 and W porcelain is 0. Nothing was written in H or W. No fetch, no gh CLI, no module, no container.
- The 1-minute load before each run:
  - 5.08 at 16:05:07, before the controls;
  - 4.06 at 16:05, before the dry run.
- Round 9's files are kept with cp -p in <S>/mb1-land/round9/r9/ (25 files; all 21 that round 9's SUMS lists match it).
- $R9/bin/gh, used on PATH for both runs, is round 9's stand-in script, not the gh CLI. It answers only the open-PR count, with 0.

THE LITERAL (both lines)
- The first wrapped line of STAGING-1's final banner is `> **⟢ 2026-10-14 · EVERY STAGED EVENT IS KEPT, BY THE SCHEMA, FOR EVERY WRITER`:
  - measured from <S>/5100/land/banner-staging1.txt, sha16 81ffdcb5b09a49e0, 1 line, 4,715 bytes;
  - wrapped with textwrap.fill width 78 and the "> " prefix, as at free-tree-window-staging1.sh:295.
- It is 78 characters, the same length as the old literal; only the date moved. Filled, it wraps to 67 lines.

BEFORE → AFTER (WINDOW-DIFF-r10-vs-r9.txt):
166c166
< if fp.count(anchor) != 1 or not fp.split(anchor, 1)[1].startswith("> **⟢ 2026-10-13 · EVERY STAGED EVENT IS KEPT, BY THE SCHEMA, FOR EVERY WRITER"):
---
> if fp.count(anchor) != 1 or not fp.split(anchor, 1)[1].startswith("> **⟢ 2026-10-14 · EVERY STAGED EVENT IS KEPT, BY THE SCHEMA, FOR EVERY WRITER"):
314c314
< assert s.split(anchor, 1)[1].startswith("> **⟢ 2026-10-13 · EVERY STAGED EVENT IS KEPT, BY THE SCHEMA, FOR EVERY WRITER"), "STAGING-1's banner must sit directly below the anchor"
---
> assert s.split(anchor, 1)[1].startswith("> **⟢ 2026-10-14 · EVERY STAGED EVENT IS KEPT, BY THE SCHEMA, FOR EVERY WRITER"), "STAGING-1's banner must sit directly below the anchor"

- The window was made by build_r10.py (the template edit, asserting 2 replacements), then pin_5092.py. Results: "typed shas re-checked: 7"; "bash -n exit 0".
- Nothing else in the window moved.

CONTROLS
- Command: PATH="$R9/bin:$PATH" bash "$R9/controls_r10.sh" "$R9" > "$R9/controls-run-r10.txt" 2>&1
- Result: "controls exit 0". All 19 controls exit 1; "CONTROL DID NOT REFUSE" appears 0 times.
- The two c-date controls, verbatim:
  - [c-date :166 the old banner head (2026-10-13) directly under the Now anchor (round 9's stand-in, bea2abefc)] exit 1: REFUSE: STAGING-1's banner is not directly under the Now anchor: MB-1 lands directly after STAGING-1
  - (c-date :314 window: 1 line put back, at line 166c166)
  - [c-date :314 the same stand-in through a window whose :166 still expects 2026-10-13] exit 1: AssertionError: STAGING-1's banner must sit directly below the anchor
- Controls 1 to 17 also refused, each with the string it refused with in round 8. On the new base:
  - control 1 reads "REFUSE: HEAD 3e19db3f4 != 1b983a141";
  - controls 3 and 13 make throwaway commits, now 305e1f55c and 0d5ba3850.
- Control 14 refused at the person-data guard and control 15 at "the carried files are 13, not 12". Both checks sit beyond the :166 guard, so the move to stand10 kept them biting at their own checks.
- Closing lines of the run: "stand-in porcelain after the controls: stand10 0, HEAD 3e19db3f4; stand 0, HEAD bea2abefc" and "ctl deleted".

POSITIVE CASE (the dry run)
- stand10 is round 9's stand-in bea2abefc plus one commit, 3e19db3f4. That commit replaces STAGING-1's round-8 banner block (53 lines + 1 blank, 2026-10-13) with the final banner:
  - filled with evidence/doors/staging-1-2026-10-13/DOOR-STAGING1-banner-5140.md;
  - wrapped as its window inserts it, 67 lines + 1 blank under the Now anchor.
- Its bare remote is stand10-main.git, with main at 3e19db3f4.
- Command: PATH="$R9/bin:$PATH" DRY_RUN=1 SKIP_LEDGER=1 EXPECT_BASE=3e19db3f4 LANDMSG="$R9/filled/land-msg-mb1.r10.stand-3e19db3f4.txt" BANNER_DOOR=exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r2-5120.md bash "$R9/free-tree-window-mb1.sh" "$R9/stand10" > "$R9/dry-run-stand-r10.txt" 2>&1
- Result: "dry run exit 0". Its order line and its banner step passed the new literal. stand10's porcelain afterwards is 0 and its HEAD is 3e19db3f4.

DRY-RUN DIFF, WHOLE (diff "$R9/r9/dry-run-stand-r9.txt" "$R9/dry-run-stand-r10.txt"; "diff exit 1"):
2c2
<   origin: https://github.com/librationhq/platform.git, rewritten by url.insteadOf to /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/mb1-land/round9/stand-main.git for this read (a stand-in, admitted under DRY_RUN only; a real run REFUSES it)
---
>   origin: https://github.com/librationhq/platform.git, rewritten by url.insteadOf to /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/mb1-land/round9/stand10-main.git for this read (a stand-in, admitted under DRY_RUN only; a real run REFUSES it)
28c28
< banner inserted directly under the Now anchor at fix_plan.md line 19 (86 lines + 1 blank, longest 78; no line opens a list, a heading, a quote, a fence or a table; no at-sign; person-data [] for the banner and the entry), above: > **⟢ 2026-10-13 · EVERY STAGED EVENT IS KEPT, BY THE SCHEMA
---
> banner inserted directly under the Now anchor at fix_plan.md line 19 (86 lines + 1 blank, longest 78; no line opens a list, a heading, a quote, a fence or a table; no at-sign; person-data [] for the banner and the entry), above: > **⟢ 2026-10-14 · EVERY STAGED EVENT IS KEPT, BY THE SCHEMA

- Line 2 differs by the stand-in's bare-remote path. Line 28 is the banner-head line. Nothing else moved: the window's sha is not printed by the dry run, and the base sha appears in none of its lines.

SWEEP OF THE FIVE TEXTS: 0 HITS. No text names STAGING-1's banner date, and none gives 2026-10-13 as STAGING-1's date. I swept with a Python regex for "2026-10-1[34]" and case-insensitive "staging":
- Every 2026-10-13 hit is the rulings' date: banner 1, land message 3 lines, log entry 1.
- The 2026-10-14 hits are the copies' date (land message line 11) and the READMEs' "Written by maker 5092 on 2026-10-14" (line 3 of each).
- The STAGING-1 hits name it with no date.
No text was changed.

SHAS
- WINDOW SHA16: 5d491e494599c8db (round 9's was 38841ff63f968374).
- SUMS SHA16: 744eb76f9658a484 (22 entries; all 22 verify at close):
  - 17 unchanged;
  - the window moved;
  - new: controls_r10.sh, build_r10.py, stand10_swap.py, filled/land-msg-mb1.r10.stand-3e19db3f4.txt.
- records-door-brief-5136-draft.txt is re-pinned to the new window sha16 (one token).

FINAL TABLE OF CHANGED FILES (sha16 / lines / bytes, all under <S>/mb1-land/round9/)
- free-tree-window-mb1.template.sh: 004e9cb8a5d2d4ee / 348 / 34,361
- free-tree-window-mb1.sh: 5d491e494599c8db / 348 / 34,954
- records-door-brief-5136-draft.txt: 17c6eef90ad273c6 / 19 / 12,230
- SUMS-mb1.txt: 744eb76f9658a484 / 22 / 2,120
- new controls_r10.sh: 9bc8c882349f8380 / 92 / 10,195
- new build_r10.py: 6ebabea555ae13bc / 13 / 1,009
- new stand10_swap.py: 190f0b6c8f4f217f / 18 / 1,505
- new filled/land-msg-mb1.r10.stand-3e19db3f4.txt: 7fc7555d07efa92b / 35 / 14,953 (differs from r9's fill only by the base sha, checked)
- new WINDOW-DIFF-r10-vs-r9.txt: da462ec259b7706d / 8 / 700
- new controls-run-r10.txt: 97b8fef843a1e3fa / 24 / 4,560
- new dry-run-stand-r10.txt: d69734bb4a34068b / 34 / 4,441
- new stand10/fix_plan.md: ded951d56cd11242 / 22,704 / 1,544,910 (round 9's stand-in's is 81e5f45cea167a8f)

Also new: the stand10/ stand-in and stand10-main.git/. Round 9's stand/ is untouched: HEAD bea2abefc, porcelain 0.

FOR THE HAND
1. MB-1's window now refuses unless STAGING-1's final banner (2026-10-14) sits directly under the Now anchor. So it will refuse against a main carrying the round-8 banner, as c-date :166 shows.
2. The controls' base is now stand10, the stand-in for main after STAGING-1's final package. Round 9's stand-in stays as the c-date negative case. Without the move, controls 13 to 15 would have stopped at :166.
3. The stand-in's HANDOFF_LOG still carries STAGING-1's round-8 entry. MB-1's window reads no line of STAGING-1's entry: it only appends after the log's end. The dry run reports "after its line 1627", unchanged from round 9.
4. The real BANNER_DOOR for MB-1 must still be one of door 5126's rounds 4 to 9. The stand-in banner report is admitted only under DRY_RUN; control 16 shows a real run refuses it.

REVERT
cp -p "$R9/r9/free-tree-window-mb1.template.sh" "$R9/r9/free-tree-window-mb1.sh" "$R9/r9/SUMS-mb1.txt" "$R9/r9/records-door-brief-5136-draft.txt" "$R9/"
rm -rf "$R9/stand10" "$R9/stand10-main.git" "$R9/controls_r10.sh" "$R9/build_r10.py" "$R9/stand10_swap.py" "$R9/filled/land-msg-mb1.r10.stand-3e19db3f4.txt" "$R9/WINDOW-DIFF-r10-vs-r9.txt" "$R9/controls-run-r10.txt" "$R9/dry-run-stand-r10.txt"

BRANCH SHA PUSHED: none. MB-1's branch claude/mb1-recut-5080 is still at db89321a77e298cbfa467c5c88e9bcd054e9a361. All three reads agree: H's local ref, H's refs/remotes/origin/ ref (as of its last fetch; I did not fetch), and W's HEAD.
