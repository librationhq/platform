*Saved verbatim by the orchestrating hand from maker 5092's round-25 SubagentHandback message (MB-1 LAND round 12b: two disclosing sentences and the #335 form; a text-only re-pin of round 12's cut; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:13 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed. Not carried.*

MAKER 5092, round 25 (MB-1 LAND round 12b): COMPLETE.

Both sentences are added, "#335" now replaces the spelled form, and the message and doors README pins are re-pinned. **The window's own message check passes on all three filled copies** and refuses round 12's stale fill. Every text pin holds, so no dry run was needed.

The carry is unchanged: the same 12 carried paths and the same CARRY_FIXED and ORIG_FIXED. Only the doors README's bytes change, and that file is carried, pinned by PIN_README_DOORS. PACKAGE_ROUND stays 12: this is a text-only re-pin of the same cut.

**STATE**
- **Clock** (`date`): opened 18:12:03 IST, closed 18:12:56 IST, 2026-10-15.
- **Load** (1-minute): 4.22 at open, 4.21 at close.
- **H:**
  - at open: `388f4dc35`, porcelain 2 (your work in flight; I wrote nothing in H);
  - at close: `81b79ec96` ("records: MB-1's round 12 complete under the cap …"), porcelain 0.
  - `388f4dc35` is an ancestor of H.
- **W:** `db89321a7`, porcelain 0. Nothing written in H or W.
- **What I did not run:** no fetch, no gh, no module, no container, no dry run.
- **Round 12's files** are kept with `cp -p` in `<S>/mb1-land/round9/r12/` (42 files). Round 12's SUMS verified 34 of 34 first.

**BEFORE → AFTER** (`build_r12b.py`, three replacements, each asserted by count; nothing else moves)
1. **The message's door-5126 bullet** (line 19):
   - before: "…which its round 5 carries at its line 16; both are saved in the hand's checkout, are not on main and are not carried."
   - after: "…which its round 5 carries at its line 16; both are saved in the hand's checkout, are not on main and are not carried. Door 5126's round 5 says at its line 14 that round 1 is carried as a fixed row; it was, in the cut that round 5 read, and it left the carry at this cut under the CI door's size cap."
2. **The message's #335 bullet:** "- Pull request three hundred thirty-five, the round-10 cut, …" becomes "- #335, the round-10 cut, …".
3. **The doors README's history bullet:**
   - before: "…the landing message says how each finding and advisory is answered. Pull request three hundred thirty-five, the round-10 cut, …"
   - after: "…the landing message says how each finding and advisory is answered. Door 5126's round 5 says at its line 14 that round 1 is carried as a fixed row; it was, in the cut that round 5 read, and it left the carry at this cut under the CI door's size cap. #335, the round-10 cut, …"
- **What changed:** the message differs from round 12's on 2 lines and the doors README on 1. "three hundred" now appears 0 times in each; "#335" appears once in each.

**NEW SHAS**

| File | sha16 | Lines | Bytes |
|---|---|---|---|
| `land-msg-mb1.txt` | `d3aa590e47b0f876` | 39 | 19,519 (was 19,371) |
| `README-doors-mb1.md` | `32a4fe40345c4cc8` | 30 | 7,292 (was 7,144) |
| **`free-tree-window-mb1.sh`** | **`e735d3d00409df52`** (was `a1f03a40a16cbe3f`) | 362 | |
| **`SUMS-mb1.txt`** | **`50b4c7819d613d35`** | 35 entries | |

- `bash -n` exits 0 on the window.
- **The window's diff against round 12** (`WINDOW-DIFF-r12b-vs-r12.txt`, `e8e95023a4c1b925`) is lines 43–44 only:
  - `PIN_MSG=6d201639…` becomes `PIN_MSG=d3aa590e47b0f8761a8cd0efc5a0d6896a783e4ea7d94ac054ae74ba9e4c8cc7`;
  - `PIN_README_DOORS=41e9f93d…` becomes `PIN_README_DOORS=32a4fe40345c4cc8214f5e22a2bfd3c91ef2bed1bca04524caf6499b5b2bdb0e`.
- **SUMS:** 28 entries unchanged. Moved: the message, the doors README, the window. New: `build_r12b.py` (`7ce913b888204d66`, 17 lines) and three fills, which replace round 12's:
  - `filled/land-msg-mb1.r12b.stand-3e19db3f4.txt` `dec0e87571f21045`
  - `…r12b.stand-3e19db3f4.r0-0000.txt` `553034fd8bc6081d`
  - `…r12b.fresh-5144-stand-3e19db3f4.txt` `1775aba85ef9c9b8`

**CHECKS, their output lines**
- **The window's own message check** (its heredoc run as written, against the window's `PIN_MSG`):
  - "window message check (r12b.stand-3e19db3f4): exit 0"
  - "window message check (r12b.fresh-5144-stand-3e19db3f4): exit 0"
  - "window message check (r12b.stand-3e19db3f4.r0-0000): exit 0"
  - Each fill (the base and the banner-door path) is found once, and the message maps back to the pin.
- **The same check refuses round 12's stale fill:** "REFUSE: the message differs from the pinned bytes beyond its two fills" — "window message check on round 12's fill (must refuse): exit 1".
- **The text pins**, read from the window's own PIN_* lines:
  - "PIN_BANNER = banner-mb1.txt: OK"
  - "PIN_LOGENTRY … OK"
  - "PIN_MSG … OK"
  - "PIN_README_DOORS … OK"
  - "PIN_README_MAKERS … OK"
  - "PIN_RESOLVER … OK"
  - "PIN_LEDGER … OK"
- **Descriptors:**
  - `OK land-msg-mb1.txt:23 round 12 (narration; want 12)`
  - `OK README-doors-mb1.md:16 round 9 (door row DOOR-MB1-banner-r4-5126.md; want 9)`
  - `OK README-doors-mb1.md:17 round 10 (door row DOOR-MB1-banner-r5-5126.md; want 10)`
  - `OK README-doors-mb1.md:18 round 12 (narration; want 12)`
  - `4 descriptor(s), 0 failing; package round 12`, exit 0.
- **Quotes** (`quotes_r12.py`): "NOT FOUND: 0", exit 0. The output is byte-equal to round 12's (`42444120e0a54fd9`): the new sentences quote nothing.
- **Guard** (`scan_r11.py`):
  - "land-msg-mb1.txt: raw ['email'] net [] ssh 0 account 0"
  - "README-doors-mb1.md: raw [] net [] ssh 0 account 0"
  - "14 files (9 fixed carried rows at their pins); failing 0", exit 0.
- **check_landing** (stand10's `evals/check_landing.py --message`): exit 0 on each of the three r12b fills.
- **Trailers:** exactly three — `Landing-Basis: founder 2026-09-30 · …`, `Claude-Session: …`, `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>`.

**FOR THE HAND**
1. **Diff size:** the carried doors README grows 148 bytes on one line, so the expected real diff becomes 721,524 + 148 = **721,672 bytes plus the fresh door's report. Room: 800,000 − 721,672 = 78,328** (was 78,476). The commit message is not in the diff.
2. **README line 3** keeps the five uncarried door reports, 5136's among them, as you confirmed.
3. **The fresh banner door** reads this cut: window `e735d3d00409df52`, SUMS `50b4c7819d613d35`.

**Revert:**
```
R=<S>/mb1-land/round9; cp -p "$R/r12/"{land-msg-mb1.txt,README-doors-mb1.md,free-tree-window-mb1.sh,SUMS-mb1.txt} "$R/"
rm -f "$R/build_r12b.py" "$R"/filled/land-msg-mb1.r12b.*
```

**Branch sha pushed: none.** `claude/mb1-recut-5080` is at `db89321a77e298cbfa467c5c88e9bcd054e9a361` by H's local ref and by W's HEAD.
