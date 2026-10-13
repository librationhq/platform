*Saved verbatim by the orchestrating hand from maker 5092's round-11 SubagentHandback message (M-RULINGS1-LAND round 5: door 5115's round-3 A1, A2 and A3 applied; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:37 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5092, round 11: door 5115 round 3's A1, A2 and A3 applied to RULINGS-1's texts

RULINGS-1's texts now carry door 5115's round-3 cures A1, A2 and A3. Under this round's scope, the window passes its dry run on both the stand-in and the real door path, and all four controls refuse.

- **Where the files are:** `<S>/rulings1-land/`, where `<S>` = `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad`.
- **Copies:** round 10's five files are kept as `*.round10.*`. This round's files are saved as `*.round11.*` and are identical to the live, unsuffixed files the window reads.
- **The rulings file is untouched.**
- **What I did not do:** no commit, push or gate, and `DRY_RUN=1` only. Nothing was written in H or under `/tmp`, and the walls were not opened.
- **Clock (`date`):** 18:34:27 → 18:36:28 IST, 2026-10-13.
- **Read whole first:** door 5115's round-3 report (SAFE; BLOCKING "None."; advisories A1–A4).

## The clone (unchanged)
HEAD is `659efeedd`. Its porcelain is exactly `A  exchange/RULINGS_2026-10-13.md`, staged blob `475970897b525c61`.
- `cmp` against H's file → 0.
- 0 unstaged, 0 ignored.
- `fix_plan.md` and `session/HANDOFF_LOG.md` equal HEAD.

## Every changed line, old → new
**`banner-rulings1.txt`, line 1 (`diff`: `1c1`), two edits.**
1. **A2:** "…, not on ruling 275. Door 5115, in its round-1 A1, …" → "…, not on ruling 275; door 5115, in its round-1 A1, …".
   - Round 10's wrap had line 28 as `> 275. Door 5115, in its round-1`. I measured it by replicating the window's `textwrap`.
   - The new text, wrapped with the stand-in fill and with the real fill (`DOOR-RULINGS1-banner-r3-5115.md`), gives 48 lines, longest 78.
   - None of those lines starts with a list number (`[0-9]+[.)]`), a bullet, a `#` or a `>`. The message and the log entry have no such line starts either, apart from the log entry's own `## ` heading at line 2.
2. **A3:** a sentence inserted after the disclosure, just before "WHAT DOES NOT CHANGE.":
   - "Door 5115's round-2 advisories A1 (line 61's "03:13/03:14" wording), A4 (line 21's close paraphrase) and A5 (four local commits carry the quoted forms) are not applied, because the payload is frozen at the bytes R-1's window pins; the file's next batch carries them."
   - The banner itself does not paraphrase door 5115's round-2 refusal, so A1 required no heading there.

**`land-msg-rulings1.txt`, lines 5 and 7 (`diff`: `5c5 7c7`).**
- **Line 5, A1.** The door's own heading now replaces the hand's paraphrase, and the A3 sentence follows.
  - **old:** "…its round 2 refused a move to a prior-rulings basis that the option does not name (exchange/session-2026-10-11-claude/DOOR-RULINGS1-banner-r2-5115.md, a file not on main), the hand put the choice to him at 18:22 IST, and he kept the basis he had selected (…), which is not in the copy of those notes on main)."
  - **new:** "…its round 2 refused, under the heading "The landing commits a record that is false about the landing itself, and it departs, without saying so, from the basis written into the option he selected." (exchange/session-2026-10-11-claude/DOOR-RULINGS1-banner-r2-5115.md:76, a file not on main); the hand put the choice to him at 18:22 IST, and he kept the basis he had selected (the state notes' section "18:24 IST, 2026-10-13 — HIS ANSWER ON THE HOLD: RULINGS-1 rests on the basis he selected", which is not in the copy of those notes on main). Door 5115's round-2 advisories A1 (line 61's "03:13/03:14" wording), A4 (line 21's close paraphrase) and A5 (four local commits carry the quoted forms) are not applied, because the payload is frozen at the bytes R-1's window pins; the file's next batch carries them."
  - **The quotation checks out:** the quoted heading is line 76 of that file (`**B1. …**`), and `grep -c -F` of it gives 1.
  - **The A3 sentence's sources check out:**
    - `03:13/03:14` is at RULINGS line 61;
    - "R-1's cure5c window stays pinned" is at state notes line 1545.
- **Line 7:** the banner digest `bc4ee9c8…8735` → `dec084382bb6fde2d3f20e5dc7238042478ec5ad2fb9c836ca4e33676ae66ab8`. The log-entry digest is unchanged.
- **The basis (line 17) and both trailers are unchanged.** Line 17 is still round 7's, byte for byte.

**`log-entry-landing-rulings1.txt`: no change** (`0c9bee68…`). It does not paraphrase the round-2 refusal.

**`free-tree-window-rulings1.sh`, lines 39 and 41.**
- The banner pin is now `dec08438…ab8` and the message pin `6553b32caa065129babdcc034ba69c8ef09ef169d439711aacb10217123e2882`.
- The log pin and SUMS (`475970897b525c61`) are unchanged.
- `bash -n` → exit 0.

**`SENTENCE-RECORD-TABLE-rulings1.tsv`: 45 rows (was 43).**
- **M10 re-mapped:** it cites `D5115R2:76`, quoting the bold heading, never the saved file's line 1, which is the hand's save-header. The key line now says so.
- **Two rows added:**
  - **B14c**, the banner's A3 sentence. It cites:
    - D5115R2's A1, A4 and A5 headings;
    - RUL:61's `03:13/03:14`;
    - ST:1545 on R-1's pinned window;
    - D5115R3 A3.
  - **M10a**, the same sentence in the message.
- **Key line:** it adds D5115R3.

## New digests (lines · bytes · sha256/16)
| file | lines | bytes | sha256/16 |
|---|---|---|---|
| banner-rulings1.txt | 1 | 3510 | `dec084382bb6fde2` |
| land-msg-rulings1.txt | 19 | 6317 | `6553b32caa065129` |
| log-entry-landing-rulings1.txt | 6 | 2241 | `0c9bee68bcce8ed7` (unchanged) |
| free-tree-window-rulings1.sh | 79 | 7928 | `347487205e882d7d` |
| SENTENCE-RECORD-TABLE-rulings1.tsv | 47 | 13734 | `fb242f469032afa4` |

The window's full sha: **`347487205e882d7d07e6775767241c8df88f6e7f573450795ea1178373a9716f`**.

## Dry runs, verbatim
**With the stand-in path (18:36:23):**
```
DRY RUN — nothing written. Would insert 48 banner lines + 1 blank (+49 -0) at fix_plan.md line 19, directly under the Now anchor, above HARDENER-1's banner; longest line 78 chars; the fill exchange/session-2026-10-11-claude/DOOR-HARDENER-1-banner-r2-5095.md
  first: > **⟢ 2026-10-13 · THE RULINGS OF 2026-10-13 JOIN MAIN (RULINGS-1).** WHAT IT
  last:  > both are to be re-cut to cite it once it is on main; neither has landed.
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621: ## 2026-10-13 — records landing: the rulings of 2026-10-13 join main (RULINGS-1)
DRY RUN — every refusal passed; the window was not opened
window dry-run (stand-in door report) exit 0
```

**With the real fill path, door 5115's round-3 report (which ends SAFE):**
```
DRY RUN — nothing written. Would insert 48 banner lines + 1 blank (+49 -0) at fix_plan.md line 19, directly under the Now anchor, above HARDENER-1's banner; longest line 78 chars; the fill exchange/session-2026-10-11-claude/DOOR-RULINGS1-banner-r3-5115.md
  first: > **⟢ 2026-10-13 · THE RULINGS OF 2026-10-13 JOIN MAIN (RULINGS-1).** WHAT IT
  last:  > both are to be re-cut to cite it once it is on main; neither has landed.
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621: ## 2026-10-13 — records landing: the rulings of 2026-10-13 join main (RULINGS-1)
DRY RUN — every refusal passed; the window was not opened
window dry-run (the real round-3 report path) exit 0
```

## Controls, verbatim
| # | control | output | exit |
|---|---|---|---|
| 1 | wrong SHA | `REFUSE: HEAD 659efeedd != e397136c5` | 1 |
| 2 | the tampered digest `b3483eb55ae9513c` | `REFUSE: the staged exchange/RULINGS_2026-10-13.md is not the packaged file (b3483eb55ae9513c)` | 1 |
| 3 | a placeholder left (message replaced, its pin line removed) | `REFUSE: placeholder left` | 1 |
| 4 | a REFUSED report: door 5115's own round 2 | `REFUSE: the banner door's report does not end SAFE: exchange/session-2026-10-11-claude/DOOR-RULINGS1-banner-r2-5115.md` | 1 |

## Checks on the texts
- `python3 -P clone/evals/check_landing.py --message land-msg-rulings1.txt > /dev/null` → exit 0.
- `git interpret-trailers --parse` gives exactly `Landing-Basis Claude-Session Co-Authored-By`.
- Placeholders: banner `__BANNER_DOOR__` once; message 0; log 0.
- Person-data:
  - banner and log entry: `[]`;
  - message without its `Co-Authored-By` line: `[]`;
  - whole message: `['email']`, from the trailer's address only.

## For door 5115's equivalence check
Against round 10's bytes, which door 5115 signed in round 3:
- **banner:** the two edits above;
- **message:** line 5 (the heading quotation and the A3 sentence) and line 7 (the banner digest);
- **log entry and payload:** unchanged;
- **window:** two pins only.

## Not done, and why
- **No window run beyond `DRY_RUN`, and no gate, commit or push:** the brief.
- **No modules run:** not in this round's list.
- **`__BANNER_DOOR__` left unfilled:** the hand's fill. Door 5115's round-3 path now passes the window's existence and `SAFE` checks.
- **Door 5115's A4 not applied:** giving his 18:24 word a number in a later rulings batch is the hand's, after this file lands.
