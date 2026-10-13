*Saved verbatim by the orchestrating hand from maker 5092's round-7 SubagentHandback message (M-RULINGS1-LAND round 2: the package re-pinned to the 59-line rulings file); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 17:50 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5092, round 7: RULINGS-1 re-pinned to the 59-line rulings file

RULINGS-1's package is now pinned to the 59-line rulings file. The dry run passes, and all four controls refuse as they should. Base: main at `659efeedd`, in `<S>/rulings1-land/`, where `<S>` = `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad`.

No commit, no push, no gate, `DRY_RUN=1` only. Nothing written in H or under `/tmp`; the walls were not opened. Round 6's five files are kept beside the new ones as `*.round6.*`.

- **Clock (`date`):** start `Tue Oct 13 17:45:02 IST 2026`, close `Tue Oct 13 17:48:41 IST 2026`.
- **The hand committed the file while I worked.** H showed the 59-line file uncommitted at 17:45. By close it was committed at `e30ee3934` on H's local branch, and H's porcelain was empty. I re-worded one sentence in the message and one in the log entry so they stay true; both are listed below.

## The payload
- I re-copied H's `exchange/RULINGS_2026-10-13.md` over the staged copy and ran `git add`.
- **Measured:**
  - `cmp` against H → 0, at the start and again at close;
  - numstat `59 0`;
  - 59 lines · 20,989 bytes · sha256 `b3483eb55ae9513cf8077e3872cb59d85dd1a16c905d76d624583ed61642af36`;
  - staged blob = disk = `b3483eb55ae9513c`;
  - `grep -c '@'` → 0, `grep -c 'THE LIMITS ARE BACK'` → 0;
  - the person-data rule `[]`, with and without the exemption.
- **What changed between the 57-line and 59-line files** (`diff`): `47c47` (batch 5's heading re-worded) and `57a58,59` (a blank line and the new note at line 59).
- **Counts, re-measured by script:**
  - 19 rulings (a paragraph opening `**NNN — `) at the same lines;
  - 18 of them "Selected", the exception being 265 at line 21;
  - 5 batches;
  - **2 dated notes** (a paragraph opening `*Dated`), at lines 57 and 59;
  - lines 21, 45, 47, 49 and 51 still carry what the texts cite.
- **In H's checkout** (local refs only, no network): `e30ee3934` holds the 59-line text and `583c3e2f7` the 57-line `d6962e99…`. No upstream is configured, and no remote-tracking ref contains either commit.

## The clone at close
HEAD `659efeedd` on `main`. Porcelain is exactly `A  exchange/RULINGS_2026-10-13.md`. 0 unstaged, 0 ignored. `fix_plan.md` and `session/HANDOFF_LOG.md` equal HEAD.

## Every changed line, old → new
**`banner-rulings1.txt`, line 1 (two edits inside the one line):**
1. "One file, `exchange/RULINGS_2026-10-13.md` (57 lines, sha256 `d6962e99429e8485…`)" → "One file, `exchange/RULINGS_2026-10-13.md` (59 lines, sha256 `b3483eb55ae9513c…`)"
2. "The file ends with a dated correction (its line 57, 17:33 IST) of two of its own lines: line 45, which called the file the hand's untracked record, and the reach the hand had recorded for ruling 265 at line 21." → "The file ends with two dated notes (a dated note is a paragraph opening `*Dated`): its line 57 (17:33 IST) corrects two of its own lines, line 45, which called the file the hand's untracked record, and the reach the hand had recorded for ruling 265 at line 21; its line 59 (17:44 IST) records that batch 5's heading was re-worded under ruling 241 to cite his continuation word by reference rather than quote it."

**`land-msg-rulings1.txt`, lines 3, 7 and 13:**
- **Line 3, three edits:**
  1. "(added, +57 −0; 20,291 bytes; sha256 d6962e99…f8ba)" → "(added, +59 −0; 20,989 bytes; sha256 b3483eb55ae9513cf8077e3872cb59d85dd1a16c905d76d624583ed61642af36)"
  2. "…in its session checkout, where it is committed on the hand's local session branch and not pushed." → "…in its session checkout, where it is committed on the hand's local session branch and not pushed; an earlier commit there (583c3e2f7) holds the 57-line text, before line 47's re-wording and line 59's note."
     - This is the second wording. The first, written while H's file was uncommitted, said "its session checkout's working tree". I changed it after the hand committed `e30ee3934`.
  3. "A dated correction at the file's end (line 57) corrects two of its own lines: line 45, which called the file the hand's untracked record, and ruling 265's recorded reach." → "Two dated notes close the file (a dated note is a paragraph opening *Dated): line 57 corrects two of its own lines — line 45, which called the file the hand's untracked record, and ruling 265's recorded reach — and line 59 records that batch 5's heading now cites his continuation word by reference under ruling 241 instead of quoting it."
- **Line 7, two digests:** banner `df4bf3cb…1008` → `9b50728b7850f84dd63d85f25b7fdc47674e72b25df4f11738fba79be567b3c0`; log entry `15b48e74…96e3` → `09421054e5e295091485f178c494d259cedcbfe5c121090fbfd5c3832882a3d8`.
- **Line 13:** "packages/spine/pii.py's rule over its 57 lines" → "…over its 59 lines".
- The basis paragraph and the two trailers are unchanged.

**`log-entry-landing-rulings1.txt`, line 4 (still 6 lines in all):**
1. "(57 lines, sha256 `d6962e99…f8ba`), copied byte for byte from the hand's session checkout, where it is committed on the hand's local session branch and not pushed:" → "(59 lines, sha256 `b3483eb55ae9513cf8077e3872cb59d85dd1a16c905d76d624583ed61642af36`), copied byte for byte from the hand's session checkout, where it is committed on the hand's local session branch and not pushed (an earlier commit there holds the 57-line text):"
2. "a dated correction (line 57) corrects line 45 and ruling 265's recorded reach." → "two dated notes close it: line 57 corrects line 45 and ruling 265's recorded reach, and line 59 records that batch 5's heading now cites his continuation word by reference under ruling 241."

**`free-tree-window-rulings1.sh`, lines 33 and 39–41 (`diff`: `33c33 39,41c39,41`):**
- the SUMS digest `d6962e99429e8485` → `b3483eb55ae9513c`;
- the three text pins → banner `9b50728b…b3c0`, log entry `09421054…a3d8`, message `6098f0bf1d9ea338a05fa38715e23135965ff6b9425a8df27285290b5805e2f6`.
- The `cmp` reference is unchanged: it is H's path, and it now holds the 59-line bytes. `bash -n` → exit 0.

**`SENTENCE-RECORD-TABLE-rulings1.tsv`:** still 41 rows.
- Re-mapped: B2, B9 (line 57 and line 59 with their quotes, and line 47's heading), M2, M3 (the commit facts `e30ee3934`/`583c3e2f7`), M6, M11, M17, L2.
- The key line names the new bytes and the earlier commit, and defines "a dated note".

## New digests (lines · bytes · sha256/16)
| file | lines | bytes | sha256/16 |
|---|---|---|---|
| banner-rulings1.txt | 1 | 2319 | `9b50728b7850f84d` |
| land-msg-rulings1.txt | 19 | 4570 | `6098f0bf1d9ea338` |
| log-entry-landing-rulings1.txt | 6 | 1771 | `09421054e5e29509` |
| free-tree-window-rulings1.sh | 79 | 7928 | `15075a2cc1d64b6f` |
| SENTENCE-RECORD-TABLE-rulings1.tsv | 43 | 9643 | `407d1a01c7a8efce` |

The window's full sha: **`15075a2cc1d64b6fb39c91f2ce6a199035c7808bcdc32340f65da323c87273f1`**.

## Dry run, verbatim
Run with the same stand-in path (`DOOR-HARDENER-1-banner-r2-5095.md`) at 17:48:37, on the final bytes:
```
DRY RUN — nothing written. Would insert 32 banner lines + 1 blank (+33 -0) at fix_plan.md line 19, directly under the Now anchor, above HARDENER-1's banner; longest line 78 chars; the fill exchange/session-2026-10-11-claude/DOOR-HARDENER-1-banner-r2-5095.md
  first: > **⟢ 2026-10-13 · THE RULINGS OF 2026-10-13 JOIN MAIN (RULINGS-1).** WHAT IT
  last:  > re-cut to cite it once it is on main; neither has landed.
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621: ## 2026-10-13 — records landing: the rulings of 2026-10-13 join main (RULINGS-1)
DRY RUN — every refusal passed; the window was not opened
window dry-run (stand-in door report) exit 0
```
An identical dry run at 17:46:41, before the commit re-wording, also passed.

## Controls on the final window, verbatim
| # | control | output | exit |
|---|---|---|---|
| 1 | wrong SHA | `REFUSE: HEAD 659efeedd != e397136c5` | 1 |
| 2 | the previous digest as a tampered digest | `REFUSE: the staged exchange/RULINGS_2026-10-13.md is not the packaged file (d6962e99429e8485)` | 1 |
| 3 | a placeholder left (message replaced by a copy carrying `__HAND_WRITES__`, its pin line removed) | `REFUSE: placeholder left` | 1 |
| 4 | a REFUSED report path (`DOOR-MB1-banner-5113.md`) | `REFUSE: the banner door's report does not end SAFE: exchange/session-2026-10-11-claude/DOOR-MB1-banner-5113.md` | 1 |

## Message and text checks
- `python3 -P clone/evals/check_landing.py --message land-msg-rulings1.txt > /dev/null` → exit 0.
- `git interpret-trailers --parse` gives exactly `Landing-Basis Claude-Session Co-Authored-By`.
- Placeholders: banner `__BANNER_DOOR__` only; message 0; log 0.
- Person-data: banner `[]`, log entry `[]`, message without its `Co-Authored-By` line `[]`. The whole message gives `['email']`, from the trailer's address only.

## Not done, and why
- **The window was not run beyond `DRY_RUN`, and there was no gate, commit or push:** the brief.
- **No modules were run:** not in this round's list.
- **`__BANNER_DOOR__` is unfilled:** the hand fills it after a fresh banner door signs.
- **For the hand:** if H's file changes again, the staged copy, SUMS, the message's file sha and the window's pins all move, and the window's `cmp` against H would refuse until then.
