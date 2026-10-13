*Saved verbatim by the orchestrating hand from maker 5092's round-13b SubagentHandback message (RULINGS-1: option 3 in the basis, the message re-pinned; the final bytes for door 5115's round-5 fold); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 21:15 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# Round 13b: option 3 is in, the message is re-pinned, and the package is ready for door 5115's round-5 fold

**Maker 5092. 21:13:29–21:14:12 IST, read from `date`.**

The `Landing-Basis` parenthesis now names door 5115 and where its reports are carried, as you asked. That line is the only text change. The window's message pin is the only window change. Re-pinned, both checks pass and the dry run on clone2 with the r3b stand-in exits 0. Nothing was pushed or fetched, no `gh` writes, nothing written in H, and clone2 is unchanged (`659efeedd`, porcelain exactly `A  exchange/RULINGS_2026-10-13.md`).

## The changed line: message line 17, `Landing-Basis`
**Before:**
`Landing-Basis: founder 2026-10-13 · his word given in session at 17:31–17:32 IST through the question tool, to land this file first before any landing cites it (that word is recorded in the file as ruling 275 and is not cited as a ruling here, under rule 36 — exchange/STANDING_AUTHORITY.md:143) · on ruling 13's three conditions (exchange/RULINGS_2026-09-12.md:262): the oracle's verdict in the gate's capture, a checker that built none of it signed (the banner door named in the banner), and the basis declared here`

**After:**
`Landing-Basis: founder 2026-10-13 · his word given in session at 17:31–17:32 IST through the question tool, to land this file first before any landing cites it (that word is recorded in the file as ruling 275 and is not cited as a ruling here, under rule 36 — exchange/STANDING_AUTHORITY.md:143) · on ruling 13's three conditions (exchange/RULINGS_2026-09-12.md:262): the oracle's verdict in the gate's capture, a checker that built none of it signed (door 5115, the banner door named in the banner, its reports carried under evidence/doors/rulings-1-2026-10-13/), and the basis declared here`

The parenthesis did not name door 5119 before, so I did not add the "5119 is not carried" clause. Message line 9 and the README already say that door 5119's report is written after the commit and is not carried.

## The shas
| file | sha256 | status |
|---|---|---|
| **message** | `3ace32443dc084916493a7981a1f8a6199b74e63c0feb7cecd7b8698cb0f44f9` | 19 lines, 11,359 bytes; was `b17412d7…` |
| **window** | `c1bce7bc8e4f664113183b11612fe0a101304f703e84d58fe3e0db17206406d5` | 117 lines; was `e11d47b6…` |
| banner | `09d696b90bf3c2bf386136fda5a8f12791e0039edf922f0e03424843877e8c6b` | unchanged since phase 2 (`cmp` 0) |
| log entry | `5d13f5d222269c133b466c8a34730f033a87fc06b2ba3d9ec6488cea5af742e8` | unchanged since phase 2 (`cmp` 0) |
| README | `ce82fa3ac98510079eded1afa28e92cdc9c8d53973b5880f3f8cd33f2ae2dc07` | unchanged since phase 2 (`cmp` 0) |
| declared wrap | `e59ed16750b15cadcae9340deaadfaadb8b4d6ad84384b61490c0763d6875360` | unchanged; fill `evidence/doors/rulings-1-2026-10-13/DOOR-RULINGS1-banner-r5-5115.md` |

- **The window diff against phase 2 is one line**, line 55: the message pin `b17412d7…` → `3ace3244…`.
- **The sentence table** (`SENTENCE-RECORD-TABLE-rulings1.tsv`) is now sha256 `a64ccfd454fb06fc…`, still 59 lines and 57 rows. Row M19 is re-recorded and the key line has a round-13b note.
- **Copies:** the message, window and table are saved as `*.round13b.*`. The `*.round13.*` copies stay as the phase-2 versions.

## Checks
- **`bash -n`:** exit 0.
- **`check_landing.py`:** `PYTHONDONTWRITEBYTECODE=1 python3 -P clone2/evals/check_landing.py --message land-msg-rulings1.txt` → exit 0.
- **`git interpret-trailers --parse`:** `Landing-Basis`, `Claude-Session` (`session_01YU286HZGotaSPXtW4kmAR3`), `Co-Authored-By`. The last blank line is 16 of 19, so the three are contiguous.
- **Lines 1–16:** `cmp`-equal to phase 2's.
- **Person-data rule on the whole message:** `['email']`, which is the `Co-Authored-By` attribution address, as before. Lines 1–16 gave `[]` in phase 2 and are byte-identical.

## Dry run on clone2 (21:13:47; r3b standing in for the named report, real round-4 report)
```
...DOOR-RULINGS1-banner-r4-5115.md: lines=143 check5=[] no-exemption=[]
...DOOR-RULINGS1-banner-r3b-5115.md: lines=85 check5=[] no-exemption=[]
...README.md: lines=36 check5=[] no-exemption=[]
TOTAL files=3 lines=264 refused-under-check5=0
DRY RUN — nothing written. Would insert 108 banner lines + 1 blank (+109 -0) at fix_plan.md line 19, ... the fill evidence/doors/rulings-1-2026-10-13/DOOR-RULINGS1-banner-r3b-5115.md
  wrapped bytes inserted: 7900, sha256 e3b1431742a3380e... (the message declares e59ed16750b15cad… for DOOR-RULINGS1-banner-r5-5115.md; a real run refuses any other fill)
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621: ...
Would copy, byte for byte, and stage: ...r4-5115.md -> evidence/.../DOOR-RULINGS1-banner-r4-5115.md; ...r3b-5115.md -> evidence/.../DOOR-RULINGS1-banner-r3b-5115.md; the README -> evidence/.../README.md
DRY RUN — every refusal passed; the window was not opened
window exit 0
```
clone2's porcelain and `diff --stat` were the same before and after.

**Control:** the window run with `LANDMSG` pointed at the phase-2 message (`b17412d7…`) → `REFUSE: the message is not the pinned bytes`, exit 1. The new pin bites.

## Disclosure
I read `interpret-trailers --parse` through `| cut -c1-60` to shorten the lines, so git's own exit status was not seen. All three trailers printed, and `check_landing.py` exits 0 on its own.

## What waits
1. Door 5115's round-5 fold on these final bytes.
2. You save its report at `exchange/session-2026-10-11-claude/DOOR-RULINGS1-banner-r5-5115.md`, ending `SAFE`.
3. You run the window:
   `BANNER_DOOR=exchange/session-2026-10-11-claude/DOOR-RULINGS1-banner-r5-5115.md bash <S>/rulings1-land/free-tree-window-rulings1.sh`
4. Then the gate, writing its capture to `<S>/rulings1-land/land-capture-rulings1-r2.txt`.
