*Saved verbatim by the orchestrating hand from maker 5100's round-10b SubagentHandback message (STAGING-1's package: the clock time dropped from three texts, MAKER_R7 pinned by name; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:03 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. Not carried by the round-10 cut.*

MAKER 5100, STAGING-1, round 10b. I took my two round-10 hand items: the clock time is dropped from three texts, and MAKER_R7 is pinned by name in the window. The changes are in the package only. Nothing was pushed or fetched, no `gh`, no module and no container was used, nothing was written in H or W, <L>/clone and <L>/realrun were not touched, and there was no `cd` in a chain. Branch sha pushed: none; claude/staging1-5100 stays at fcffe8192.

Pinning MAKER_R7 forced one sentence beyond the brief's letter. Message :58 had said door 5121's round-3 A1 was left; it now says taken (see change 4).

## STATE

**Clock** (`date`, local system clock): opened 2026-10-14 11:49:08 IST, closed 11:51:39 IST.

**H**, at open and at close: e5c77353c, the same commit.
- Porcelain is 4, all the hand's own work: RULINGS_2026-10-14.md, the cost ledger and STATE-2026-10-11.md are modified, and M-STAGING-1-5100-round10-report.md is untracked.
- No commit landed between e5c77353c and HEAD.
- All 12 fixed rows match their pinned shas ("ok" ×12).
- STATE :1332 still opens FOLD-ROLE-1 (`grep -c` → 1).

**What I wrote, and where:**
- Round 10's package is kept at <L>/round10/ (b06e40af, 1b5c07a1, 53a0a632, 34e2057e, 68d83fbf, b29b5022, efd57732, 07578512), together with round 10's dry-run (b) capture.
- The edited files are in <L>.
- The before → after record is <L>/r10b-edits.txt, and the window diff is <L>/r10b-window.diff.
- Captures are in <L>/dryrun/.
- <S>/5100/window-standinH.sh was rebuilt from the new window. It differs from the window on one line only, the `H=` line.
- probe-b porcelain (with ignored files) is 0. W porcelain (with ignored files) is 0, and there are 0 containers.

## Changes, before → after

1. **The clock time, dropped (item 1).** Nothing else in these sentences moved. `grep -c 11:18` gives 0 in all five texts.
   - Message :44: "…; the hand closed it at 11:18 IST;" → "…; closed by the hand the same day;"
   - Banner: " The hand closed it at 11:18 IST. " → " The hand closed it the same day. "
   - Doors README :34: " The hand closed it at 11:18 IST. " → " The hand closed it the same day. "
2. **The MAKER_R7 pin (item 2).** One guard line beside the BANNER_DOOR guards, at window :88:
   `[ "$R7" = M-STAGING-1-5100-round7-report.md ] || { echo "REFUSE: MAKER_R7 must be the maker-round-7 report the texts name (the round-7 cut): $R7"; exit 1; }`
   - `R7` is the basename of MAKER_R7. The window fills `__R7_NAME__` and `__MAKER_R7__` with R7, so the fill now equals M-STAGING-1-5100-round7-report.md or the window refuses.
3. **Ordering (a consequence of item 2).** I placed the pin above the existing R7 fixed-row guard (`! grep -q -x -F "$R7" <<< "$FIXED_NAMES" …`).
   - Without that, the round-6 report, which is a fixed row, meets "would overwrite a carried file" first, and c-new-5 could never show the pin's string.
   - The fixed-row guard stays at :89. It can now fire only if the round-7 report is ever made a fixed row.
4. **The advisory account (a consequence of item 2).**
   - Message :58 before: "- banner door 5121's door-round-3 A1 is left as named, the hand passing the maker-round-7 report as MAKER_R7 and reading the fill before the run, and its A2 is a note under the append-only law, as the hand's save header on that report says;"
   - After: "- banner door 5121's door-round-3 A1 is taken in maker round 10, the window refusing any MAKER_R7 but the maker-round-7 report by name, and its A2 is a note under the append-only law;"
   - The window header gains: "# MAKER_R7 is pinned by name to the maker-round-7 report (banner door 5121's door-round-3 A1)."
5. **The descriptors (one line).** This is a text-only re-pin of the same cut, so PACKAGE_ROUND stays 10 and the signing row still reads "the landing package, as maker 5100's round 10 left it".

## Files changed (<L>)

| file | lines r10 → r10b | bytes r10 → r10b | sha16 |
|---|---|---|---|
| land-msg-staging1.txt | 71 → 71 | 14681 → 14624 | 64994f62360d865a |
| banner-staging1.txt | 1 → 1 | 4715 → 4715 (the replacement is the same length) | 81ffdcb5b09a49e0 |
| README-doors-staging1.md | 39 → 39 | 7199 → 7199 (the same) | 4701685f5d26b17b |
| free-tree-window-staging1.sh | 329 → 331 | 31304 → 31556 | f682b6425d8e49b5 |
| SUMS-staging1.txt | 38 → 38 | 3634 → 3652 | 6e69ed49c9d7b66e |

- These are unchanged: the entry (68d83fbf3aac6963), the makers README (efd577325446bbc0), the resolver (a304b044a5b7cf35) and descriptors_5100.py (1b5c07a198400529).
- The SUMS file's full sha256 is 6e69ed49c9d7b66e6bc0f052e3b60bf42de2c5ea56ff08eb268f28705a7d887f. Its rows moved for the message, the banner, the doors README and the window, plus its header line.

## The window diff against round 10

```
@@ -14,7 +14,8 @@
-# the one BANNER_DOOR input, guarded by name and against every fixed row, and ruling 237 is cited and checked.
+# the one BANNER_DOOR input, guarded by name and against every fixed row, and ruling 237 is cited and checked;
+# MAKER_R7 is pinned by name to the maker-round-7 report (banner door 5121's door-round-3 A1).
@@ -45,10 +46,10 @@
-PIN_BANNER=b06e40af7b2eda65dad7ddeea46dd37cd002b086424972cc4a20744bb491b1f7
+PIN_BANNER=81ffdcb5b09a49e044337e946625f54df72821358965f148b2cfcdb7424b7322
-PIN_MSG=34e2057e5f3f79619045632eb467b0eb0eeeea54e23b25298371c71700d2a77e   # the message with its three placeholders
-PIN_README_DOORS=b29b50222477c82f6d2430011e7b0f0507f4d3fd3a3cad07b56e85964e4b7ad9
+PIN_MSG=64994f62360d865a4fc46337ad71bfcdfc0fabd3128ce60d3ab6854defd679cc   # the message with its three placeholders
+PIN_README_DOORS=4701685f5d26b17b34166b2762bd3ed68aa5d2247ba50d3b09acfee5fbeef886
@@ (the R7 guards)
+[ "$R7" = M-STAGING-1-5100-round7-report.md ] || { echo "REFUSE: MAKER_R7 must be the maker-round-7 report the texts name (the round-7 cut): $R7"; exit 1; }
 ! grep -q -x -F "$R7" <<< "$FIXED_NAMES" || { echo "REFUSE: $R7 would overwrite a carried file"; exit 1; }
```
- PIN_LOGENTRY, PIN_README_MAKERS, PIN_RESOLVER and PIN_RULINGS13 are unchanged; the re-pin printed "(unchanged)" for the first three.
- `bash -n` → "bash -n exit 0".

## Controls

The 1-minute load was 3.79, 4.49 and 4.35 before the batches; every batch ran under 8.

- **c-new-5**, MAKER_R7 = the round-6 report, run through the stand-in copy with BANNER_DOOR = the stand-in 5140 report:
  - "c-new-5-r7-round6 exit 1: REFUSE: MAKER_R7 must be the maker-round-7 report the texts name (the round-7 cut): M-STAGING-1-5100-round6-report.md"
- **c-new-4, kept**, MAKER_R7 = the round-5 report:
  - "c-new-4-r7-round5 exit 1: REFUSE: MAKER_R7 must be the maker-round-7 report the texts name (the round-7 cut): M-STAGING-1-5100-round5-report.md"
  - Its string changed from round 10's "…would overwrite a carried file", because of the ordering in change 3.

## Checks

- **descriptors_5100.py** → exit 0: "5 descriptor(s), 0 failing; package round 10". The five OK rows are the same as round 10's: README-doors :21 round 7, :22 round 8, :23 round 9, :24 round 9, :26 round 10.
- **Quotes check** (<S>/5100/quotes_5100.py) → exit 0: "0 quotation(s) not found verbatim", 33 FOUND.
- **The guard over the three changed texts**, all with 0 SSH spellings:

| text | sha16 | raw | net | at-signs |
|---|---|---|---|---|
| message | 64994f62360d865a | ['email'] | [] | 1 (the trailer) |
| banner | 81ffdcb5b09a49e0 | [] | [] | 0 |
| doors README | 4701685f5d26b17b | [] | [] | 0 |

- **Wrap:**
  - DOOR-STAGING1-banner-5140.md: 67 lines, longest 78, bad [].
  - DOOR-STAGING1-banner-r2-5140.md: 67 lines, longest 78, bad [].

## Dry run (b): probe-b, through the stand-in-H copy

msg-b is refilled (1b983a141, the 5140 path, the round-7 report) and the run ends "window exit 0". Its diff against round 10's capture, whole (`diff round10/dry-b.txt dryrun/dry-b.txt`, exit 1):
```
35c35
<   carried: evidence/doors/staging-1-2026-10-13/README.md  2be85970f779c1f1  pii []
---
>   carried: evidence/doors/staging-1-2026-10-13/README.md  29ced15b58596a8c  pii []
```
- Only the carried doors README's sha moved. The banner line count is unchanged at 67, because "at 11:18 IST" and "the same day" are both 12 characters.
- Every other line is identical, including "rule 36: 12 cited lines …", "staged: 30 paths = 14 branch-side + 16 carried records …" and "Would insert 67 banner lines + 1 blank (+68 -0)".

## For the hand

1. **The carried round-3 report disagrees with the message.** Its save header (f7453db0) still says A1 "is left as named — the hand passes the round-7 report's path as MAKER_R7 …". That was your decision at that time; message :58 now says the advisory is taken in maker round 10. The record is append-only, so the two will read differently.
2. **c-new-4's refusal string changed** (change 3). If a record cites round 10's c-new-4 string, it is now the pin's string.
3. **Two capture slips.**
   - My first c-new-5 attempt ran on the pinned window with BANNER_DOOR = the r3 report, which is my mistake: it refused on the BANNER_DOOR fixed-row guard ("DOOR-STAGING1-banner-r3-5121.md is a fixed carried row…"). The stand-in run then overwrote that capture.
   - I deleted round 10's dryrun/c-new-4-r7-fixed.txt. Its string, "REFUSE: M-STAGING-1-5100-round5-report.md would overwrite a carried file", is quoted verbatim in my round-10 report.
4. **Carried from round 10, still open:**
   - Ruling 237 at the real base 4de20a160 is not measured; the window's CITES refuses at the run if it is absent.
   - The fresh door 5140's report must exist in H and end SAFE before the window can pass.
   - The real-run harness was not run.

Branch sha pushed: none.
