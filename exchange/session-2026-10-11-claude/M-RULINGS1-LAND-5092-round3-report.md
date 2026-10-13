*Saved verbatim by the orchestrating hand from maker 5092's round-9 SubagentHandback message (M-RULINGS1-LAND round 3: the package re-pinned to the frozen 61-line file, the basis in a7faaeeea's shape; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:15 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5092, round 9: RULINGS-1 re-pinned to the frozen 61-line file, basis in `a7faaeeea`'s shape

RULINGS-1's package is now pinned to the frozen 61-line rulings file, and its basis rests on prior rulings only, in `a7faaeeea`'s shape. The dry run passes, and the four controls refuse.

Everything is under `<S>/rulings1-land/`, where `<S>` = `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad`. Round 7's five files are kept as `*.round7.*`. No commit, no push, no gate, `DRY_RUN=1` only. Nothing was written in H or under `/tmp`, and the walls were not opened.

- **Clock (`date`):** start `Tue Oct 13 18:11:27 IST 2026`, close `18:14:38`.
- **Door 5115's report:** read whole (148 lines).
- **Counter-precedent check (A6):** a grep of all three texts for `#326` and "counter-precedent" finds nothing, so there was nothing to drop.

## The payload (frozen)
- **Re-copied and staged.** I copied H's `exchange/RULINGS_2026-10-13.md` over the staged copy and ran `git add`.
  - `cmp` against H → 0, at the start and again at close;
  - numstat `61 0`;
  - 61 lines · 22,582 bytes · sha256 `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b`;
  - staged blob = disk.
- **Content checks:** `grep -c 'Settle ordinary'` → 0, `grep -c '^\*Dated'` → 3 (lines 57, 59, 61), `grep -c '@'` → 0. The person-data rule gives `[]` with and without the exemption.
- **Re-counted:** 19 rulings, 18 of them "Selected" (265 at line 21 is the exception), 5 batches. Lines 45, 49 and 51 are unchanged.
- **Against the 59-line file:** `diff` shows `21c21` and `59a60,61`.
- **H's local commits of the file** (read with `"${c}:path"`):

  | commit | time | lines | sha256/16 |
  |---|---|---|---|
  | `583c3e2f7` | 17:35:11 | 57 | `d6962e99…` |
  | `e30ee3934` | 17:45:11 | 59 | `b3483eb5…` |
  | `eb596eb42` | 18:11:23 | 61 | `47597089…` |

  `eb596eb42` equals the working file.

**Clone at close:** HEAD `659efeedd`. Porcelain is exactly `A  exchange/RULINGS_2026-10-13.md`. 0 unstaged, 0 ignored, and `fix_plan.md` and `session/HANDOFF_LOG.md` equal HEAD.

## The basis: verified on `659efeedd`
- **Rulings 19, 27 and 33 of `exchange/STANDING_AUTHORITY.md`:**
  - **19**, at line 53: "THE STANDING AUTHORITY — RULED 2026-09-13." The hand lands without asking when the oracle is green, a checker that did not build it signed, and the basis is declared.
  - **27**, at line 58: "THE MERGE — RULED 2026-09-13." The hand runs the merge when, among other things, "**at least two** checkers that built none of it have signed".
  - **33**, at line 114: "THE PRESUMED RULING — RULED 2026-09-13."
- **PR-2**, at `PRESUMED_RULINGS.md:61`: "## PR-2 · The rulings record lands by the hand's ceremony, not by his commit — 2026-09-15".
- **The precedent:** `a7faaeeea` is on main (`merge-base --is-ancestor` exit 0) and dated 2026-09-24. Its basis, quoted whole in the message: "founder 2026-09-13 · rulings 19, 27 and 33 of exchange/STANDING_AUTHORITY.md · PR-2 of exchange/PRESUMED_RULINGS.md, a rulings record lands by the hand's ceremony · it records rulings 53 to 62 of 2026-09-23 and rests on none of them · at base 187deac".
- **For the hand:** ruling 27, which the basis now cites, sets a floor of at least two signing checkers at the merge. The basis names one, the banner door; the records door at the pull request would be the second.

## Every changed line, old → new
**`banner-rulings1.txt`, line 1 (4 edits inside the one line):**
1. "(59 lines, sha256 `b3483eb55ae9513c…`)" → "(61 lines, sha256 `475970897b525c61…`)"
2. The dated-notes sentence:
   - old: "The file ends with two dated notes (…): its line 57 (17:33 IST) corrects two of its own lines, line 45, …, and the reach … for ruling 265 at line 21; its line 59 (17:44 IST) records that batch 5's heading was re-worded under ruling 241 to cite his continuation word by reference rather than quote it."
   - new: "The file ends with three dated notes (a dated note is a paragraph opening `*Dated`): its line 57 (17:33 IST) corrects line 45, which called the file the hand's untracked record, and the reach the hand had recorded for ruling 265 at line 21; its line 59 (17:44 IST) records that batch 5's heading was re-worded under ruling 241 to cite his continuation word by reference rather than quote it; and its line 61 (18:12 IST) corrects the 17:33 note's own history of line 45, says that line 3's claim is false for ruling 265, and records that line 21 now cites a sentence of his goal statement by reference instead of quoting it."
3. A3: "(its B1, `exchange/…/DOOR-MB1-banner-5113.md`, a file not on main)" → "(its B1, one of four, `…`, a file not on main)"
4. A2 and the basis:
   - old: "is recorded in the file as ruling 275 (its line 49); the basis below rests on that word as his dated word and on ruling 13 (`exchange/RULINGS_2026-09-12.md:262`), not on ruling 275."
   - new: "is recorded in the file as ruling 275 (its line 49), and that is why it lands now. This landing's commit basis rests on prior rulings only: rulings 19, 27 and 33 of `exchange/STANDING_AUTHORITY.md`, presumed ruling PR-2 (`exchange/PRESUMED_RULINGS.md:61`) and ruling 13 (`exchange/RULINGS_2026-09-12.md:262`), in the shape of the rulings landing `a7faaeeea`; it rests on none of the rulings this file records."

**`land-msg-rulings1.txt`, lines 3, 5, 7, 13 and 17 (`diff`: `3c3 5c5 7c7 13c13 17c17`):**
- **Line 3, three edits:**
  - "(added, +59 −0; 20,989 bytes; sha256 b3483eb5…)" → "(added, +61 −0; 22,582 bytes; sha256 475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b)"
  - "…an earlier commit there (583c3e2f7) holds the 57-line text, before line 47's re-wording and line 59's note." → "…earlier commits there hold its earlier texts: 583c3e2f7 the 57-line text, before line 47's re-wording and line 59's note, and e30ee3934 the 59-line text, before line 21's re-wording and line 61's note."
  - "Two dated notes close the file (…): line 57 corrects … — and line 59 records … instead of quoting it." → "Three dated notes close the file (a dated note is a paragraph opening *Dated): line 57 corrects two of its own lines — line 45, which called the file the hand's untracked record, and ruling 265's recorded reach; line 59 records that batch 5's heading now cites his continuation word by reference under ruling 241 instead of quoting it; and line 61 corrects the 17:33 note's own history of line 45 (written at batch 4's close, between 12:20 and 12:28:45 IST, into a file tracked on the hand's local branch since 03:14:58 IST, 35ffbfaad, so false when written), says that line 3's claim is false for ruling 265, and records that line 21 now cites a sentence of his goal statement by reference under ruling 241 instead of quoting it."
- **Line 5, two edits:**
  - "(its B1; exchange/…/DOOR-MB1-banner-5113.md, a file not on main)" → "(its B1, one of four; …)"
  - The why and the basis:
    - old: "…recorded in the file as ruling 275 (line 49); this landing's basis rests on that word as his dated word and on ruling 13 (…:262), not on ruling 275."
    - new: "…recorded in the file as ruling 275 (line 49), and that is why it lands now. This landing's commit basis rests on prior rulings only, in the shape of the rulings landing a7faaeeea (2026-09-24, on main), whose basis reads "founder 2026-09-13 · rulings 19, 27 and 33 of exchange/STANDING_AUTHORITY.md · PR-2 of exchange/PRESUMED_RULINGS.md, a rulings record lands by the hand's ceremony · it records rulings 53 to 62 of 2026-09-23 and rests on none of them · at base 187deac": rulings 19, 27 and 33 of exchange/STANDING_AUTHORITY.md (lines 53, 58 and 114), presumed ruling PR-2 (exchange/PRESUMED_RULINGS.md:61) and ruling 13 (exchange/RULINGS_2026-09-12.md:262), all on main; it rests on none of the rulings this file records."
- **Line 7, two digests:** banner `9b50728b…` → `4fa7a870a3859833648f7ff2a0cba0661de566e6eccc34bb6be1a0cd495167db`; log entry `09421054…` → `98d495e975c626a3b88746beee2e27dd44d4d8c22c8ea648abba0c30f4086d0a`.
- **Line 13:** "…over its 59 lines" → "…over its 61 lines".
- **Line 17, the basis, replaced whole with your words:** `Landing-Basis: founder 2026-09-13 · rulings 19, 27 and 33 of exchange/STANDING_AUTHORITY.md · PR-2 of exchange/PRESUMED_RULINGS.md, a rulings record lands by the hand's ceremony · it records rulings 259 to 277 of 2026-10-13 and rests on none of them · on ruling 13's three conditions (exchange/RULINGS_2026-09-12.md:262): the oracle's verdict in the gate's capture, a checker that built none of it signed (the banner door named in the banner), and the basis declared here`. The two trailers are unchanged and contiguous.

**`log-entry-landing-rulings1.txt`, lines 4 and 6 (still 6 lines):**
- **Line 4:**
  - "(59 lines, sha256 `b3483eb5…`)" → "(61 lines, sha256 `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b`)"
  - "(an earlier commit there holds the 57-line text)" → "(earlier commits there hold its 57-line and 59-line texts)"
  - "two dated notes close it: line 57 corrects …, and line 59 records … under ruling 241." → "three dated notes close it: line 57 corrects line 45 and ruling 265's recorded reach; line 59 records that batch 5's heading now cites his continuation word by reference under ruling 241; and line 61 corrects the 17:33 note's history of line 45, line 3's claim for ruling 265 and line 21's quoted span, which now cites his goal statement by reference."
  - "(the door's B1, `…`, a file not on main)" → "(the door's B1, one of four, `…`, a file not on main)"
- **Line 6:**
  - old: "Basis: his word given in session at 17:31–17:32 IST …, to land this file first before any landing cites it (recorded in the file as ruling 275 and not cited as a ruling here, under rule 36), on ruling 13's three conditions (…:262); …"
  - new: "Why now: his word given in session at 17:31–17:32 IST through the question tool, to land this file first before any landing cites it, recorded in the file as ruling 275. Basis: prior rulings only, in the shape of the rulings landing `a7faaeeea` — rulings 19, 27 and 33 of `exchange/STANDING_AUTHORITY.md`, presumed ruling PR-2 (`exchange/PRESUMED_RULINGS.md:61`) and ruling 13's three conditions (`exchange/RULINGS_2026-09-12.md:262`); it records rulings 259 to 277 and rests on none of them; the banner door is named in this landing's banner, and a records door reads the pull request."

**`free-tree-window-rulings1.sh`, lines 33 and 39–41:** the SUMS digest `b3483eb55ae9513c` → `475970897b525c61`, and the three text pins re-set (banner `4fa7a870…`, log `98d495e9…`, message `098e1dccb635c0db5f695b36b0f3085bc8c8842ffb53b00b661d5ef724c269d3`). The `cmp` reference is still H's path, which now holds the frozen bytes. `bash -n` → exit 0.

**`SENTENCE-RECORD-TABLE-rulings1.tsv`:** still 41 rows; 14 re-mapped (B2, B9, B11, B13, B14, M2, M3, M6, M10, M11, M17, M19, L2, L3). The key line now names the frozen file and its three local commits, defines three dated notes, and adds keys PR and A7F. B14 and M19 say what rulings 19, 27 and 33 and PR-2 are, by their opening lines.

## New digests (lines · bytes · sha256/16)
| file | lines | bytes | sha256/16 |
|---|---|---|---|
| banner-rulings1.txt | 1 | 2772 | `4fa7a870a3859833` |
| land-msg-rulings1.txt | 19 | 5570 | `098e1dccb635c0db` |
| log-entry-landing-rulings1.txt | 6 | 2164 | `98d495e975c626a3` |
| free-tree-window-rulings1.sh | 79 | 7928 | `44146ca6275474d3` |
| SENTENCE-RECORD-TABLE-rulings1.tsv | 43 | 10956 | `34ef9995814b88e3` |

The window's full sha: **`44146ca6275474d30a7f35fb6e249e3be3eb07e98aab45f0eac71007c134ce5c`**.

## Dry run, verbatim
With the same stand-in path, at 18:14:32:
```
DRY RUN — nothing written. Would insert 39 banner lines + 1 blank (+40 -0) at fix_plan.md line 19, directly under the Now anchor, above HARDENER-1's banner; longest line 78 chars; the fill exchange/session-2026-10-11-claude/DOOR-HARDENER-1-banner-r2-5095.md
  first: > **⟢ 2026-10-13 · THE RULINGS OF 2026-10-13 JOIN MAIN (RULINGS-1).** WHAT IT
  last:  > re-cut to cite it once it is on main; neither has landed.
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621: ## 2026-10-13 — records landing: the rulings of 2026-10-13 join main (RULINGS-1)
DRY RUN — every refusal passed; the window was not opened
window dry-run (stand-in door report) exit 0
```

## Controls, verbatim
| # | control | output | exit |
|---|---|---|---|
| 1 | wrong SHA | `REFUSE: HEAD 659efeedd != e397136c5` | 1 |
| 2 | the previous digest `b3483eb55ae9513c` | `REFUSE: the staged exchange/RULINGS_2026-10-13.md is not the packaged file (b3483eb55ae9513c)` | 1 |
| 3 | a placeholder left (message replaced, its pin line removed) | `REFUSE: placeholder left` | 1 |
| 4 | a REFUSED report path (`DOOR-MB1-banner-5113.md`) | `REFUSE: the banner door's report does not end SAFE: exchange/session-2026-10-11-claude/DOOR-MB1-banner-5113.md` | 1 |

## Checks on the texts
- `python3 -P clone/evals/check_landing.py --message land-msg-rulings1.txt > /dev/null` → exit 0.
- `git interpret-trailers --parse` gives exactly `Landing-Basis Claude-Session Co-Authored-By`.
- Placeholders: banner `__BANNER_DOOR__` once; message 0; log 0.
- Person-data:
  - the banner `[]` and the log entry `[]`;
  - the message without its `Co-Authored-By` line `[]`;
  - the whole message `['email']`, from the trailer's address only.

## Not done, and why
- **The window was not run beyond `DRY_RUN`, and there was no gate, commit or push:** the brief.
- **No modules were run:** not in this round's list.
- **`__BANNER_DOOR__` is unfilled:** the hand fills it after a fresh banner door signs.

MB-1's round-8 texts are untouched by this round. They pin the rulings file's bytes at `b3483eb5…` in their window (`RULBYTES`). That pin and the message sentence naming the sha must move to `47597089…` at MB-1's staging round.
