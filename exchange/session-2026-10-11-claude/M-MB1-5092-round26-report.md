*Saved verbatim by the orchestrating hand from maker 5092's round-26 SubagentHandback message (MB-1 LAND round 13: door 5144's B1 and B2 cured, A2–A4 applied, its round 1 carried as history; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:44 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed. Not carried.*

MAKER 5092, round 26 (MB-1 LAND round 13): COMPLETE.

**Result.** Door 5144's B1 and B2 are cured, A2, A3 and A4 are applied, and door 5144's round 1 is carried as history because the cap allows it.
- The window now refuses any evidence path the texts name that this landing does not carry. A new control shows it refusing on the old token.
- The dry run on stand10 exits 0: "diff: 768385 bytes", with a 25,433-byte stand-in named `DOOR-MB1-banner-r2-5144.md` as the signing report.
- **Expected real diff: 743,559 bytes plus door 5144's round-2 report. Room under 800,000: 56,441.**

**Arithmetic for the carry decision** (your test, then my measure):
- Your test: 721,672 + 20,300 + about 21,000 = 762,972, under 780,000. So round 1 is carried.
- Measured: 721,672 + 20,965 (round 1's own diff bytes) + 922 (this round's text growth) = 743,559. Plus about 21,000 for round 2, that is about 764,559, under 780,000.
- The 922 is: doors README +807, makers README +87, banner block +17, entry +11.

**STATE**
- **Clock** (`date`): opened 18:37:08 IST, closed 18:43:20 IST, 2026-10-15.
- **Load** (1-minute): 4.69 at open, 3.52 before the controls, 3.06 before the dry run, 3.78 at close.
- **H:**
  - at open: `d0673da15` (an ancestor of H), porcelain 2 (your work in flight);
  - at close: `904684eab` ("records: door 5144 refused MB-1 on two tokens; round 13 dispatched …"), porcelain 0.
- **W:** `db89321a7`, porcelain 0. Nothing written in H or W.
- **What I did not run:** no fetch; no gh CLI (`$R9/bin/gh` is the stand-in script); no container. The only module run was `test_capability_ledger`, inside the dry run: "Ran 3 tests in 0.585s OK".
- **Round 12b's files** are kept with `cp -p` in `<S>/mb1-land/round9/r12b/` (39 files). Round 12b's SUMS verified first.
- **Door 5144's report**, `exchange/session-2026-10-11-claude/DOOR-MB1-banner-5144.md`: sha16 **`d068eabd5a70912d`**, **241 lines, 20,462 bytes**, ends REFUSED.
  - That is your saved file. Your message gave 239 lines and 19,799 bytes; the report's own A6 uses those figures.
  - Its headings: :191 `**B1. The message cites door 5087's round-1 report at a path the landing does not create.**` and :202 `**B2. The entry's last sentence is false: "The landing message carries every ruling it cites with its line." (`log-entry-landing-mb1.txt`, line 6).**`.
  - Guard: raw `[]`, net `[]`, account 0.
- **Ruling 241's line** on stand10's main: `exchange/RULINGS_2026-10-11.md:29` opens `**Ruling 241 — what the public records may carry of the foun…`.

**BEFORE → AFTER** (`build_r13.py`, 22 replacements, each asserted by count)

*Message*
1. **B1, line 14:** `(evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-5087.md):` becomes `(evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-5087.redacted.md):`.
2. **B2:** "the hand reads as outside ruling 241's withholding;" becomes "the hand reads as outside ruling 241's withholding (exchange/RULINGS_2026-10-11.md:29);".
3. **Counts:** "carries twelve files … 43 paths are staged, 33 added" becomes "carries thirteen files … 44 paths are staged, 34 added and 10 modified".
4. **List:**
   - "ten records" becomes "eleven records";
   - `…/DOOR-MB1-banner-5144.md` is added after r5;
   - "__BANNER_DOOR__ (the fresh banner door's report)" becomes "__BANNER_DOOR__ (the fresh banner door's round 2)";
   - "Five are byte-equal" becomes "Six are byte-equal".
5. **History:** "Door 5088's round 1 is a refusal, carried as history." becomes "Door 5088's round 1 and the fresh banner door's round 1 are refusals, carried as history."
6. **A2:** "…M-MB1-5092-round23-report.md (round 11), and this round's report…" becomes "…M-MB1-5092-round23-report.md (round 11), M-MB1-5092-round24-report.md (round 12), M-MB1-5092-round25-report.md (round 12b), and this round's report…".
7. **A3, the fresh-door bullet:**
   - before: "- The fresh banner door, under ruling 237's different-door clause (…:13), on this package as round 12 left it: its report is the one named above as the fresh banner door's, and the window refuses it unless it ends SAFE."
   - after: "- The fresh banner door, under ruling 237's different-door clause (exchange/RULINGS_2026-10-11.md:13): its round 1, on this package's round-12b cut (evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-5144.md), blocking “**B1. …**” and “**B2. …**” [both pasted whole from :191 and :202]; REFUSED. Its round 2, on this package as round 13 left it, is the report named above as the fresh banner door's round 2, and the window refuses it unless it ends SAFE."
8. "the row names this package's round 12;" becomes "round 13;".
9. **Added after "and A4 restates round 4's.":** "The fresh banner door's round-1 findings: its B1 is answered by the labelled copy's path in door 5087's line above, and the window now refuses any evidence path the texts name that this landing does not carry; its B2 by giving ruling 241 its line in this paragraph. Of its round-1 advisories, A2 (the list of maker 5092's uncarried reports), A3 (the round the signing door reads) and A4 (that window check) are applied, and A1, A5, A6, A7 and A8 are noted."

*Doors README*
- **Line 5:** "…its rounds 4 and 5 (SAFE); and the fresh banner door's report, which the window copies at run time." becomes "…its rounds 4 and 5 (SAFE); and two reports of the fresh banner door: its round 1 (REFUSED) and its round 2, which the window copies at run time."
- **Line 6:** "Five files are byte-equal" becomes "Six files are byte-equal".
- **New row:** "| `DOOR-MB1-banner-5144.md` | the fresh banner door (ruling 237), round 1 | this package as maker 5092's round 12b left it | REFUSED | `d068eabd5a70912d` |".
- **Signing row:**
  - before: "| the fresh banner door's report, named in the banner | the fresh banner door (ruling 237, …:13) | this package as maker 5092's round 12 left it |"
  - after: "| the fresh banner door's round-2 report, named in the banner | the fresh banner door (ruling 237, `exchange/RULINGS_2026-10-11.md:13`), round 2 | this package as maker 5092's round 13 left it |"
- **Line 20** gains: "…; if any file here holds this machine's account name; and if the landing's texts name an evidence path under this directory or `evidence/makers/mb-1-2026-10-12/` that the landing does not carry."
- **History bullet:**
  - before: "**One refusal is carried as history.** Door 5088 refused round 1 and signed round 2 after their cure. Door 5113 …"
  - after: "**Two refusals are carried as history.** Door 5088 refused round 1 and signed round 2 after their cure. The fresh banner door refused this package's round-12b cut under its headings “**B1. …**” and “**B2. …**” (`DOOR-MB1-banner-5144.md` here, its lines 191 and 202); its round 2 is the report the window copies at run time. Door 5113 …"
- Line 3's five uncarried reports are unchanged.

*Makers README*
- The A2 list gains `M-MB1-5092-round24-report.md` (round 12) and `M-MB1-5092-round25-report.md` (round 12b), and keeps "and this round's report once the hand saves it".

*Banner*
- "the fresh banner door's report among them" becomes "the fresh banner door's rounds one and two among them".
- "ten records, five byte for byte" becomes "eleven records, six byte for byte".

*Entry*
- "the fresh banner door's report among them" becomes "the fresh banner door's rounds 1 and 2 among them".
- "five of the ten" becomes "five of the eleven".

*Counts and the evidence-path sweep*
- "5144" appears 0 times in the banner and in the entry.
- The new window check's run on the dry run: "texts: the banner, the message, the entry, the two READMEs and the ledger name 13 evidence paths here, each a carried file".

**B2 holds** (`rulings_r13.py` masks every quotation and requires each named ruling's CITES row, with its file:line given in the message):
- "ruling 13 … 64 … 89 … 123 … 125 … 144 … 235 … 237 … 241: line given (exchange/RULINGS_2026-10-11.md:29) … 265 … 276"
- "11 rulings named outside quotations; 0 without a line", exit 0.
- **Round 12b's message fails it:** "ruling 241: NO LINE (not in the window's CITES)", "1 without a line", exit 1.
- So the entry's "The landing message carries every ruling it cites with its line" now holds.
- **Disclosure:** my first version of the scan missed possessives ("ruling 241's"). I fixed it before relying on it.

**DESCRIPTORS** (PACKAGE_ROUND = 13; the pattern now accepts "12b", compared as text; door rows r4 = 9, r5 = 10, 5144 = 12b):
- `OK land-msg-mb1.txt:23 round 13 (narration)`
- `OK README-doors-mb1.md:16 round 9`
- `OK …:17 round 10`
- `OK …:18 round 12b (door row DOOR-MB1-banner-5144.md)`
- `OK …:19 round 13 (narration)`
- `5 descriptor(s), 0 failing; package round 13`, exit 0.

**WINDOW** **sha16 `9271368bcd937dcf`** (was `e735d3d00409df52`), 370 lines; `bash -n exit 0`.
- `pin_5092.py` adds `__SHA_5144R1__` (d068eabd…) and reports "typed shas re-checked: 4".
- **The diff against round 12b** (`WINDOW-DIFF-r13-vs-r12b.txt`, `fb416ea71c31f9d9`, 58 lines):
  - header: "round 12" → "round 13"; "ten records" → "eleven records";
  - the five text pins;
  - CARRY_FIXED gains `d068eabd…9445 H $X/DOOR-MB1-banner-5144.md $ED REFUSED`;
  - CITES gains `("exchange/RULINGS_2026-10-11.md", 29, "**Ruling 241 — ")`;
  - the carry block takes the six text paths (banner, message, entry, both READMEs, ledger);
  - the new evidence-path check, 6 lines after the count;
  - 12 → 13 "(eleven records and two READMEs)"; "12 carried" → "13 carried"; (33, 10, 43) → (34, 10, 44);
  - the staged print and the residue line (43 → 44).

**CONTROLS** (`controls_r13.sh`). Result "controls exit 0"; 27 lines read `] exit 1:`; "CONTROL DID NOT REFUSE" appears 0 times.
- Controls 1–14, 16–23 and both c-date controls keep their strings. The throwaway commits are now control 3 at `3277b8b21` and control 13 at `ce5cc075f`. Control 21 reads "…diff is 762418 bytes, over the CI door's 1000-byte cap…".
- **Control 15:** "REFUSE: the carried files are 14, not 13 (eleven records and two READMEs): […]".
- **Check a:** "DOOR-MB1-banner-r2-5144.md =~ ^DOOR-MB1-banner(-r[0-9]+)?-[0-9]{4}\.md$: True; among the fixed rows' names, README.md or rounds 2 and 3: False".
- **Check b:** "the wrap with the fill evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-r2-5144.md: 85 lines + 1 blank, longest 78, bad []".
- **NEW control 24** (the old token; PIN_MSG re-pinned in a window copy, "1 line changed"): "REFUSE: the texts or the ledger name evidence paths this landing does not carry: ['evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-5087.md']".
- **NEW control 25:** "REFUSE: the banner door's report does not end SAFE: exchange/session-2026-10-11-claude/DOOR-MB1-banner-5144.md". It is also a fixed row now.

**THE OTHER CHECKS**
- **Quotes** (`quotes_r13.py`, door 5144's round 1 added as a source): both headings found in the message and the doors README; "NOT FOUND: 0", exit 0.
- **Guard** (`scan_r11.py`), over the five texts and the 10 fixed rows at their pins:
  - every file: raw `[]`, net `[]`, ssh 0, account 0;
  - except the message: raw `['email']` (the trailer address), net `[]`;
  - "15 files (10 fixed carried rows at their pins); failing 0", exit 0.
- **The window's own message check:**
  - `filled/land-msg-mb1.r13.stand-3e19db3f4.txt` (stand-in fill): exit 0.
  - `…r13.fresh-r2-5144-stand-3e19db3f4.txt` (the `DOOR-MB1-banner-r2-5144.md` fill, used by the dry run as well): exit 0.
  - Each fill is found once and maps back to PIN_MSG.
- **check_landing --message:** exit 0 on both fills.
- **Trailers:** exactly three (Landing-Basis, Claude-Session, Co-Authored-By).

**DRY RUN** on stand10 (`3e19db3f4`), DRY_RUN=1 with the ledger test.
- **The stand-in H copy:** the six fixed H rows (door 5144's round 1 among them), the five originals, and `DOOR-STAGING1-records-5142.md` (25,433 bytes, SAFE) copied as `DOOR-MB1-banner-r2-5144.md`. The window copy differs in the `H=` line only. The stand-in H copy was removed afterwards.
- **Result: exit 0.** "  diff: 768385 bytes against HEAD, evidence/captures/ excluded as tools/door.py excludes it; its cap is 800000". Saved as `dry-run-stand-r13-r2-5144.txt`, `af8fbb5ebd36ae43`.
- **Its diff against round 12's**, whole (`DRYRUN-DIFF-r13-vs-r12.txt`, `af1bcc0c0ae3e8b5`):
```
3c3
<   rule 36: 13 cited lines open as cited, on main at this base; ruling 144's option carries the quoted sentence
---
>   rule 36: 14 cited lines open as cited, on main at this base; ruling 144's option carries the quoted sentence
10a11
>   texts: the banner, the message, the entry, the two READMEs and the ledger name 13 evidence paths here, each a carried file
17c18,19
<   carried: evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-r0-0000.md  bc2847efcf852781  pii []  ends SAFE
---
>   carried: evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-5144.md  d068eabd5a70912d  pii []  ends REFUSED
>   carried: evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-r2-5144.md  bc2847efcf852781  pii []  ends SAFE
20c22
<   carried: evidence/doors/mb-1-2026-10-12/README.md  41e9f93d3e3ebac6  pii []
---
>   carried: evidence/doors/mb-1-2026-10-12/README.md  e35d665cd08e2334  pii []
24,26c26,28
<   carried: evidence/makers/mb-1-2026-10-12/README.md  3bfecec9004a802d  pii []
<   staged: 43 paths = 30 branch-side + the ledger + 12 carried (33 added, 10 modified); the working tree equals the index; no migration, no sealed path; no carried file holds the account name
<   test_capability_ledger on the merged tree: Ran 3 tests in 0.629s OK 
---
>   carried: evidence/makers/mb-1-2026-10-12/README.md  6babf10993aaf83d  pii []
>   staged: 44 paths = 30 branch-side + the ledger + 13 carried (34 added, 10 modified); the working tree equals the index; no migration, no sealed path; no carried file holds the account name
>   test_capability_ledger on the merged tree: Ran 3 tests in 0.585s OK 
30c32
<   diff: 746353 bytes against HEAD, evidence/captures/ excluded as tools/door.py excludes it; its cap is 800000
---
>   diff: 768385 bytes against HEAD, evidence/captures/ excluded as tools/door.py excludes it; its cap is 800000
32,33c34,35
<   residue: 45 lines (the 43 staged + fix_plan + log), as expected
<   inserted bytes: fix_plan.md block sha256 f918df76dd5a1d2d, log entry sha256 3f7ad8c6d6e75a16
---
>   residue: 46 lines (the 44 staged + fix_plan + log), as expected
>   inserted bytes: fix_plan.md block sha256 93470ee9f7e81be1, log entry sha256 369bd9066e7c9296
```
- The round-12 dry run's README line shows `41e9f93d…` because that run predates round 12b.

**EXPECTED REAL DIFF** (`diffsize_r13.py`, `diffsize-r13.txt`, `8fdefacd3ee9d4ab`). Each carried file was measured as git's own added-file diff (core.abbrev=7, scratch repo deleted).

| | #335 | round 13 | change |
|---|---|---|---|
| carried evidence (round-2 report excluded) | 231,847 | 213,831 | **−18,016** |
| fix_plan block | 6,514 | 6,465 | **−49** |
| log entry | 3,019 | 3,520 | **+501** |

- Door 5144's round 1 accounts for 20,965 of the 213,831. The doors README is 8,348 and the makers README 4,529.
- **Expected = 761,123 − 18,016 − 49 + 501 = 743,559 bytes, plus door 5144's round-2 diff bytes. Room: 56,441.**
- A report of N bytes over L lines adds N + L + about 262 (door 5144's A5; the script's text now says so).
- **Cross-check:** stand10's 768,385 − 25,944 (the stand-in's diff) = 742,441, which is 1,118 below the real-base figure — the same offset as before.

**FILES CHANGED** (sha16 / lines, under `<S>/mb1-land/round9/`)

| File | sha16 | Lines |
|---|---|---|
| `banner-mb1.txt` | `193094b2b4e13f30` | 1 (6,166 bytes) |
| `land-msg-mb1.txt` | `5f7c73f3bde9238d` | 39 |
| `log-entry-landing-mb1.txt` | `369bd9066e7c9296` | 6 |
| `README-doors-mb1.md` | `e35d665cd08e2334` | 31 |
| `README-makers-mb1.md` | `6babf10993aaf83d` | 22 |
| `free-tree-window-mb1.sh` | `9271368bcd937dcf` | 370 |
| `free-tree-window-mb1.template.sh` | `dd36e45b043143f1` | 370 |
| `pin_5092.py` | `31edf9789ee4d3a0` | 31 |
| `descriptors_5092.py` | `0c6c98da6b208ac9` | 35 |
| new `build_r13.py` | `d74f242d2ea92709` | 54 |
| new `build_r13_window.py` | `23538da527574363` | 28 |
| new `ctl13_new.txt` | `a26ebdea63bbbf2c` | 7 |
| new `controls_r13.sh` | `e5edec9e53d8c384` | 138 |
| new `quotes_r13.py` | `d776a51d14fad4da` | 24 |
| new `rulings_r13.py` | `370c1377c16f2550` | 19 |
| new `diffsize_r13.py` | `5cabb11b99322e42` | 47 |
| new `filled/land-msg-mb1.r13.stand-3e19db3f4.txt` | `129a41afefe29e6b` | 39 |
| new `filled/land-msg-mb1.r13.fresh-r2-5144-stand-3e19db3f4.txt` | `b1c5ee816d605ed4` | 39 |
| **`SUMS-mb1.txt`** | **`d6a4ed4e24ead0d3`** | 36 entries |

- **SUMS:** 18 entries unchanged. Dropped (kept in `r12b/`): `build_r12b.py`, `controls_r12.sh`, `ctl12_new.txt`, `diffsize_r12.py`, `quotes_r12.py` and round 12b's three fills.
- **Outputs:**
  - `controls-run-r13.txt` `f16b5a915b17d7be`
  - `dry-run-stand-r13-r2-5144.txt` `af8fbb5ebd36ae43`
  - `DRYRUN-DIFF-r13-vs-r12.txt` `af1bcc0c0ae3e8b5`
  - `WINDOW-DIFF-r13-vs-r12b.txt` `fb416ea71c31f9d9`
  - `diffsize-r13.txt` `8fdefacd3ee9d4ab`
  - `quotes-r13.txt` `3be931f80499f279`
  - `scan-r13.txt` `ec20da571d7de4d4`

**FOR THE HAND**
1. **The real run:**
   - BANNER_DOOR = `exchange/session-2026-10-11-claude/DOOR-MB1-banner-r2-5144.md`, door 5144's round 2, which must end SAFE;
   - LANDMSG filled with `evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-r2-5144.md` and the real base;
   - the window refuses `DOOR-MB1-banner-5144.md` as input (control 25).
2. **The cap:** expect "diff: about 743,559 plus round 2's bytes". If RULINGS-2 lands first and moves main, the window's own measure binds (door 5144's A6).
3. **Door 5144's round-1 header (line 1)** says "this report is carried as history if the cap allows, else named as not carried". It is now carried.
4. **Descriptors:** the pattern was widened to accept "12b"; this is disclosed in the descriptors script header.

**Revert:**
```
R=<S>/mb1-land/round9; cp -p "$R/r12b/"{banner-mb1.txt,land-msg-mb1.txt,log-entry-landing-mb1.txt,README-doors-mb1.md,README-makers-mb1.md,free-tree-window-mb1.sh,free-tree-window-mb1.template.sh,pin_5092.py,descriptors_5092.py,SUMS-mb1.txt} "$R/"
```
Then remove this round's new files listed above.

**Branch sha pushed: none.** `claude/mb1-recut-5080` is at `db89321a77e298cbfa467c5c88e9bcd054e9a361` by H's local ref and by W's HEAD.
