*Saved verbatim by the orchestrating hand from maker 5021's round-14b SubagentHandback message (AC-10's eighth cut completed: one early refusal of a banner-door input the banner already names, one control refusing on the window's first output line with the clone unwritten, the dry run exit 0 and byte-identical to round 14's, the five texts unchanged; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 05:10 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand verified the window's sha256/16 e3131b0762cc71bb, SUMS 2b093274eaa287da, the five texts' shas and the banner's zero mentions of round 4's report against the package before door 5120's round 4 was briefed.*

MAKER 5021 — AC-10 round 14b: the window now refuses a banner input the banner already names, before the merge and before any write in the clone

Done. I added one refusal to the window, in the `! grep -qF … || { …; exit 1; }` form, and changed nothing else. The five texts and the four filled copies are byte-identical to round 14 (`cmp` 0 for each), and the five text pins are unchanged.
- **Control:** round 2's report as the input is refused on the window's first output line, and the clone stays at porcelain 0.
- **Dry run:** exit 0 with the real `gh`, and its 168-line output is identical to round 14's.

Nothing was pushed or fetched, there were no `gh` writes, nothing was written in H, and the branch did not move.

Clock: 05:07:04 to 05:08:51 IST, 2026-10-14, by `date`.
Abbreviation: `<L>` = `<S>/5021/land`.

## Kept
`<L>/round14/` holds round 14's five texts, the window, SUMS, `filled/` and `dryrun14/`.

## The window diff (round 14 → 14b; the file goes from 308 to 311 lines)
```
@@ -76,6 +76,9 @@
 [[ "$BANNER_DOOR" =~ ^exchange/session-2026-10-11-claude/(floors/)?DOOR-[A-Za-z0-9-]+\.md$ ]] || { echo "REFUSE: not a door report path under exchange/session-2026-10-11-claude/: $BANNER_DOOR"; exit 1; }
 test -f "$H/$BANNER_DOOR" || { echo "REFUSE: no such report in the hand's checkout: $BANNER_DOOR"; exit 1; }
 [ "$(tail -n 1 "$H/$BANNER_DOOR")" = SAFE ] || { echo "REFUSE: the report does not end SAFE: $BANNER_DOOR"; exit 1; }
+# round 14b: the banner names the banner door's earlier reports, so the input must be one it does not name (refused here,
+# before the merge and any write in <clone>, not at the banner step)
+! grep -qF -- "$BANNER_DOOR" "$BANNER" || { echo "REFUSE: the banner already names $BANNER_DOOR"; exit 1; }
 # every carried record at its pinned bytes in H, with its pinned last line (the signing reports end SAFE; a refusal is history)
```
- **Placement.** The line sits with the input checks (`:76`–`:81`). That is before the pin checks, the `cd`, the base guards, the merge and any write. `$BANNER` is set at `:34`. The line is not conditional on `DRY_RUN`.
- **The form.** It uses `! grep … || {…}`, like the `## 32a` guard, which exempts it from `set -e`. A grep that finds nothing exits 1, and `!` turns that into a pass. `--` guards the pattern. If `$BANNER` were missing, grep would exit 2, the line would pass, and the existing `test -f` loop below would refuse.
- `bash -n` gives exit 0.
- The diff is saved at `<L>/dryrun14b/free-tree-window-ac10.sh.r14-to-r14b.diff`.

## The control (`<L>/dryrun14b/control-banner-input-r2.txt`)
- **Setup.** A fresh `git clone -q --shared <L>/clone <L>/c14b-r2`: HEAD `89416c7b7`, porcelain (`--ignored`) 0.
- **Command:** `DRY_RUN=1 EXPECT_BASE=89416c7b7 LANDMSG=<L>/dryrun14/land-msg-ac10.filled-89416c7b7.txt BANNER_DOOR=exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r2-5120.md bash <L>/free-tree-window-ac10.sh <L>/c14b-r2`.
- **Result:** `control exit 1`. The output is 1 line, and it is the whole output:
```
REFUSE: the banner already names exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r2-5120.md
```
- There was no origin line and no merge output.
- **The clone after:** HEAD `89416c7b7`, porcelain (`--ignored`) 0, no `MERGE_HEAD`, and no `dry.*` temporary directory.

## The dry run (`<L>/dryrun14b/dry-run-89416c7b7.txt`)
- **Setup.** A fresh `git clone -q --shared <L>/clone <L>/dry14b`: HEAD `89416c7b7`, on `main`, tip `commit`, porcelain (`--ignored`) 0.
- **Command:** `DRY_RUN=1 EXPECT_BASE=89416c7b7 LANDMSG=<L>/dryrun14/land-msg-ac10.filled-89416c7b7.txt BANNER_DOOR=exchange/session-2026-10-11-claude/floors/DOOR-AC10-a-r8-5074.md bash <L>/free-tree-window-ac10.sh <L>/dry14b`. The banner input is the stand-in, door 5074's round 8.
- **Result:** `window exit 0`, 168 lines.
- **Lines that differ from round 14's dry run: none.** `diff <L>/round14/dryrun14/dry-run-89416c7b7.txt <L>/dryrun14b/dry-run-89416c7b7.txt` exits 0.
  - So the new line was reached, passed for a path the banner does not name, and printed nothing.
  - The `:172` open-PR read with the real `gh` passed silently, which means 0 open PRs.
- **The hand's real input.** `grep -c 'DOOR-AC10-banner-r4-5120.md' <L>/banner-ac10.txt` gives `0`, so door 5120's round-4 report passes this line.
- **Cleanup.** Both throwaways (`dry14b`, `c14b-r2`) showed porcelain (`--ignored`) 0 and were deleted with `rm -rf`, exit 0. None is left.

## The doors README
No row was added, per your answer.

## shas
- **The window** `free-tree-window-ac10.sh`: `e3131b0762cc71bb0248233c91b6bef0419b492356561f959f0069ad4887fc0e` (311 lines; round 14 was `eb824d89a1ea5938`).
- **SUMS** `SUMS-ac10.txt`: `2b093274eaa287da135a8185f8fbf8f679ab88b5a0b2a33f07e33228ffd894a8` (54 lines).
  - The header now reads "eighth cut (maker 5021, rounds 14 and 14b, 2026-10-14)".
  - Every row was recomputed: 19 branch rows from the tip, 23 carried rows from H, and 11 package rows. The script asserted that only the window's row moves, and it did (`eb824d89a1ea5938` → `e3131b0762cc71bb`). That row appears once.
- **The five texts**, unchanged (`cmp` against `round14/` gives 0 for each). Their pins in the window are identical to round 14's: `diff` of the `^PIN_` lines exits 0.
  - `PIN_BANNER=c2446d69949f1187ae92e02ccec94a676f5f52923d860a35ef49269ddd58cc9b`
  - `PIN_LOGENTRY=5f61cd93547261f095bb0dc54b3cadfeeb11f68ea469c97f8d48cf55c10bc5c7`
  - `PIN_MSG=bddb4bf9fab67217f4eb12a4197a28a61eda2ef999eab14569a5ef34ddce8638`
  - `PIN_README_DOORS=697da6ff944808d580aab6af72a995343ceb1a09f95ef79396909a7be0d667b5`
  - `PIN_README_MAKERS=643a3f84e2000da3b43ac2f98dab7598d94550b673e0744dcf9d5ebb32384f44`
  - `PIN_RESOLVER=84eeedcfaabfd557…` and `PIN_RULINGS13=475970897b525c61…` are unchanged.
- **The four `filled/` copies** are `cmp` 0 against `round14/filled/`.
- **The hand's filled message** for `89416c7b7` is unchanged: `<L>/dryrun14/land-msg-ac10.filled-89416c7b7.txt`, `e7bc29436ce60c8bab1bff0593db7c10c949d81bd30549b7d4b5cd19123eb1b7`.

## Wrap check (unchanged banner)
The r3 and r4 fills each give "87 lines, longest 78, bad 0".

## Skipped, as you directed
- The window pin-off control: SUMS is not a window input.
- A message pin-off control: the message pin did not move.

## State
- **The branch:** `<W>` HEAD `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`, porcelain 0, origin ref the same sha.
- **The hand's clone `<L>/clone`:** HEAD `89416c7b7`, porcelain (`--ignored`) 0.
- There was no `cd` in any chain, no shell variable named `path`, no fetch and no `gh` write.

## Revert
- `cp -p <L>/round14/free-tree-window-ac10.sh <L>/round14/SUMS-ac10.txt <L>/`. The texts are already round 14's.
- The branch has nothing to revert.

## Branch sha
Unchanged and not pushed: `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`.

dd03c699c6cd655817424d6db86c9a7ef0fd74cb
