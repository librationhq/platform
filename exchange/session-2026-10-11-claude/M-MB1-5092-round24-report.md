*Saved verbatim by the orchestrating hand from maker 5092's round-24 SubagentHandback message (MB-1 LAND round 12: the cap decision applied — door 5113's and door 5126's round-1 reports out of the carry and named; the #335 sentence; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:11 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed. Not carried.*

MAKER 5092, round 24 (MB-1 LAND round 12): COMPLETE.

Your cap decision is applied:
- Door 5113's report and door 5126's round 1 are out of the carry.
- Door 5126's round 4 is re-pinned.
- The sentence on pull request three hundred thirty-five is in the message and the doors README.
- Every count moved with them.

The dry run on stand10 exits 0. Its stand-in report is 25,433 bytes and SAFE, named `DOOR-MB1-banner-r0-0000.md`, and it gives "diff: 746353 bytes". **Expected real diff: 721,524 bytes plus the fresh door's report. Room: 78,476.**

**One thing beyond your words:** the doors README's line 3 also names records door 5136's report among those not carried. The #335 sentence quotes its headings in that README, so line 3 is false without it. That makes five uncarried door reports, not the four you named.

**STATE**
- **Clock** (`date`): opened 18:04:33 IST, closed 18:09:41 IST, 2026-10-15.
- **Load** (1-minute): 4.49 at open, 4.69 before the controls, 4.57 before the dry run.
- **H:**
  - at open: `a84b381bf`, porcelain 0;
  - at 18:09:34: still `a84b381bf`, but porcelain 4 (your work in flight; a by-path listing a moment later printed nothing);
  - at close (18:09:41): `388f4dc35` ("records: RULINGS-2's package built …"), porcelain 0.
- **W:** `db89321a7`, porcelain 0. Nothing written in H or W.
- **What I did not run or touch:** no fetch; no gh CLI (`$R9/bin/gh` is round 9's stand-in script); no container; clone4 not touched. The only module run was `test_capability_ledger`, inside the window's dry run: "Ran 3 tests in 0.629s OK".
- **Round 11's files** are kept with `cp -p` in `<S>/mb1-land/round9/r11/` (41 files). Round 11's SUMS verified 33 of 33 first.
- **Measured inputs:**
  - `DOOR-MB1-banner-r4-5126.md`: `46d3cc5848517be3`, 140 lines, 17,080 bytes, SAFE.
  - `DOOR-MB1-records-5136.md`: `b52662ca736554a8`, 237 lines, ends REFUSED.
  - Round 5's line 14 holds round 1's B1 and B2 headings verbatim (True), and its line 16 holds round 3's B1 (True).

**BEFORE → AFTER, every moved sentence** (`build_r12.py` makes 26 replacements, each asserted by count)

*Banner*
- After 5113's quoted verdict, added "Its report is saved in the hand's checkout and not carried."
- The carry sentence:
  - before: "door 5113's refusal, door 5126's carried rounds and the fresh banner door's report among them, … twelve records, seven byte for byte and five as labelled copies"
  - after: "door 5126's rounds four and five and the fresh banner door's report among them, … ten records, five byte for byte and five as labelled copies"
- The door 5126 sentence:
  - before: "Its round two (SAFE) and round three (REFUSED) are saved in the hand's checkout and are not carried; round three's B1 heading is carried in its round five, which with its round four (each SAFE) is carried."
  - after: "That round one, its round two (SAFE) and its round three (REFUSED) are saved in the hand's checkout and are not carried; the headings of rounds one and three are carried in its round five, which with its round four (each SAFE) is carried."
- The banner carries no #335 sentence, per your default. It wraps to 85 lines + 1 blank.

*Entry*
- 5113:
  - before: "…as the reason for doing exactly that.”; the rulings…"
  - after: "…as the reason for doing exactly that.”, its report saved in the hand's checkout and not carried; the rulings…"
- 5126:
  - before: "; its round 2 (SAFE) and round 3 (REFUSED) are saved … round 3's B1 heading being carried in its round 5, …"
  - after: "; that round 1, its round 2 (SAFE) and its round 3 (REFUSED) are saved … the headings of rounds 1 and 3 being carried in its round 5, …"
- The carry sentence:
  - before: "door 5113's refusal, door 5126's carried rounds … five of the twelve as labelled copies."
  - after: "door 5126's rounds 4 and 5 and the fresh banner door's report among them … five of the ten as labelled copies."

*Message*
1. "carries fourteen files … 45 paths are staged, 35 added" becomes "carries twelve files … 43 paths are staged, 33 added and 10 modified".
2. "twelve records and two READMEs:" becomes "ten records and two READMEs:", and the list loses `…/DOOR-MB1-banner-5113.md` and `…/DOOR-MB1-banner-5126.md`.
3. "Seven are byte-equal" becomes "Five are byte-equal".
4. The history sentence:
   - before: "Door 5088's round 1, door 5113's report and door 5126's round 1 are refusals, carried as history."
   - after: "Door 5088's round 1 is a refusal, carried as history. Door 5113's report and door 5126's rounds 1, 2 and 3 are saved in the hand's checkout at exchange/session-2026-10-11-claude/ and are not carried; door 5126's round 5 carries the headings of its rounds 1 and 3."
5. The A3 list gains "M-MB1-5092-round23-report.md (round 11)" before "and this round's report".
6. The 5113 bullet's path becomes "(exchange/session-2026-10-11-claude/DOOR-MB1-banner-5113.md, saved in the hand's checkout and not carried)".
7. The 5126 round-1 bullet's path becomes "(exchange/session-2026-10-11-claude/DOOR-MB1-banner-5126.md, saved in the hand's checkout and not carried)".
8. A new bullet before the fresh door's: "- Pull request three hundred thirty-five, the round-10 cut, was gated GREEN and refused by records door 5136 under its headings “**B1. A carried README states a carry the commit did not make: `evidence/doors/mb-1-2026-10-12/README.md:3` says "The landing carries the door reports its texts quote or whose verdicts they state", and message :19 states the verdict of a report the commit does not carry.**”, “**B2. The entry retells door 5113's refusal in the hand's words beside the door's name: "Banner door 5113 refused this landing's earlier package, the first finding under rule 36; …" (`log-entry-landing-mb1.txt`, line 6).**” and “**B3. The doors README's signing row names an earlier cut as what the signing report judged.**” (exchange/session-2026-10-11-claude/DOOR-MB1-records-5136.md:171, :173 and :175), closed by the hand the same day; its report is saved in the hand's checkout and not carried."
   - The headings are taken from 5136's lines by script, each as its whole bold span.
9. The fresh-door bullet: "as round 11 left it" becomes "as round 12 left it".
10. "A6 (door 5113's carried report cites" becomes "A6 (door 5113's report cites".
11. "the row names this package's round 11" becomes "round 12".
12. "the three labelled copies' first lines" becomes "the five labelled copies' first lines". This was stale since round 11; my miss there.

*Doors README*
- **Line 3:**
  - before: "except door 5126's rounds 2 and 3: their verdicts are stated, and both are saved … round 3's B1 heading is carried at line 16 of round 5."
  - after: "except these door reports, whose verdicts or headings they state: door 5113's report, door 5126's rounds 1, 2 and 3, and records door 5136's report, all saved in the orchestrating hand's checkout at `exchange/session-2026-10-11-claude/` and not carried; the headings of door 5126's rounds 1 and 3 are carried at lines 14 and 16 of its round 5."
- **Line 5:**
  - before: "Five door reports on MB-1 …; three reports of door 5126 …: its round 1 (REFUSED) and its rounds 4 and 5 (SAFE);"
  - after: "Four door reports on MB-1, the receipt's door; two reports of door 5126 …: its rounds 4 and 5 (SAFE);"
- **Line 6:** "Seven files are byte-equal" becomes "Five files are byte-equal".
- **Table:**
  - the rows for 5113 and 5126 round 1 are removed;
  - the round-4 sha moves `2e6ee4e83d235de3` → `46d3cc5848517be3`;
  - the signing row reads "this package as maker 5092's round 12 left it".
- **The history bullet:**
  - before: "**Three refusals are carried as history.** … Door 5113 refused the earlier landing package; the landing message says how this landing answers each. Door 5126 refused this package's round-5 texts; its rounds 2 and 3 are not carried, and its rounds 4 and 5 are; …"
  - after: "**One refusal is carried as history.** Door 5088 refused round 1 and signed round 2 after their cure. Door 5113 refused the earlier landing package, and door 5126 this package's round-5 texts; their reports and door 5126's rounds 2 and 3 are saved in the orchestrating hand's checkout at `exchange/session-2026-10-11-claude/` and not carried, and door 5126's rounds 4 and 5 are carried; the landing message says how each finding and advisory is answered." Then the #335 sentence, with the path in backticks.

*Makers README*
- The A3 list gains "`M-MB1-5092-round23-report.md` (round 11)".

*Sweep of the five texts:*
- 0 hits each: "5144", "the other three", "rule-36 finding", "four of its", "5113's carried report", "round 11 left", and `mb-1-2026-10-12/DOOR-MB1-banner-5126.md`.
- "first finding under" hits once each in the message and the doors README, both inside 5136's B2 heading quoted verbatim.

**DESCRIPTORS** (`descriptors_5092.py`, PACKAGE_ROUND = 12; door rows r4 = 9, r5 = 10):
- `OK land-msg-mb1.txt:23 round 12 (narration)`
- `OK README-doors-mb1.md:16 round 9 (door row DOOR-MB1-banner-r4-5126.md)`
- `OK README-doors-mb1.md:17 round 10 (door row DOOR-MB1-banner-r5-5126.md)`
- `OK README-doors-mb1.md:18 round 12 (narration)`
- `4 descriptor(s), 0 failing; package round 12`, exit 0.

**WINDOW** **sha16 `a1f03a40a16cbe3f`** (was `b94d38c007234cb5`), 362 lines, 36,418 bytes; `bash -n exit 0`.
- `pin_5092.py` no longer fills the 5113 and 5126-r1 shas, and reports "typed shas re-checked: 4".
- ORIG_FIXED is unchanged: neither removed file was the original of a copy.
- The diff against round 11 (`WINDOW-DIFF-r12-vs-r11.txt`, `27c6bd411b9f20d5`, 46 lines) moves:
  - header lines 2 ("round 11" → "round 12") and 7 ("twelve records" → "ten records");
  - the five text pins;
  - CARRY_FIXED: the 5113 and 5126 rows removed, r4 `2e6ee4e8…` → `46d3cc5848517be33ace744f7508bacf1502c3f8507c467fb3b4d3f1b8e377cf`;
  - the evidence count 14 → 12, with "(ten records and two READMEs)";
  - "the 14 carried" → "the 12 carried";
  - the split (35, 10, 45) → (33, 10, 43);
  - the staged print line;
  - the residue "45 staged" → "43 staged".
- The fixed-name check reads CARRY_FIXED, so it moved with it.

**CONTROLS** (`controls_r12.sh`, on stand10). Command: `PATH="$R9/bin:$PATH" bash controls_r12.sh "$R9"`. Result "controls exit 0"; 25 lines read `] exit 1:`; "CONTROL DID NOT REFUSE" appears 0 times.
- **Controls 1 to 14** keep round 11's strings. The shas of the throwaway commits change: control 3 is now at `a3de7ea09` and control 13 at `9c8df4c8e`.
- **Control 15** (the row now anchored after round 5's): "REFUSE: the carried files are 13, not 12 (ten records and two READMEs): […]"
- **Control 16:** "REFUSE: the banner door's report is not named as an MB-1 banner-door report (DOOR-MB1-banner(-rN)-NNNN.md): DOOR-AC10-banner-r2-5120.md"
- **Control 17 (r2 as input):** "REFUSE: DOOR-MB1-banner-r2-5126.md is door 5126's round 2 or 3, saved in the hand's checkout and not carried; it is never the banner door's report"
- **c-date, order guard:** "REFUSE: STAGING-1's banner is not directly under the Now anchor: MB-1 lands directly after STAGING-1"
- **c-date, banner step:** "AssertionError: STAGING-1's banner must sit directly below the anchor" ("1 line put back, at line 172c172")
- **Control 18 (r5 as input):** "REFUSE: DOOR-MB1-banner-r5-5126.md would overwrite a carried file (a fixed row)"
- **Control 19 (r4 as input):** "REFUSE: DOOR-MB1-banner-r4-5126.md would overwrite a carried file (a fixed row)"
- **Control 20:** "REFUSE: evidence/doors/mb-1-2026-10-12/DOOR-MB1-b-5088.redacted.md holds this machine's account name (read from the home directory, never typed): …"
- **Control 21:** "REFUSE: the landing's diff is 740386 bytes, over the CI door's 1000-byte cap (tools/door.py MAX_DIFF_BYTES): it could not read it whole"
- **Check a:** "DOOR-MB1-banner-5144.md =~ ^DOOR-MB1-banner(-r[0-9]+)?-[0-9]{4}\.md$: True; among the fixed rows' names, README.md or rounds 2 and 3: False"
- **Check b:** "the wrap with the fill evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-5144.md: 85 lines + 1 blank, longest 78, bad []; first '> **⟢ 2026-10-15 · THE RECEIPT'S DOOR OPENS ONE REPORT'S STATUS AND NOTHING'"
- **Check c, 5113 as input, shown as you asked:**
  - "[check c: DOOR-MB1-banner-5113.md] =~ the name rule: True; a fixed row's name: False; its last line: REFUSED"
  - "[check c: DOOR-MB1-banner-5126.md] =~ the name rule: True; a fixed row's name: False; its last line: REFUSED"
- **Control 22:** "REFUSE: the banner door's report does not end SAFE: exchange/session-2026-10-11-claude/DOOR-MB1-banner-5113.md"
- **Control 23:** "REFUSE: the banner door's report does not end SAFE: exchange/session-2026-10-11-claude/DOOR-MB1-banner-5126.md"
- **End of run:** "stand-in porcelain after the controls: stand10 0, HEAD 3e19db3f4; stand 0, HEAD bea2abefc"; "ctl deleted".

**DRY RUN** on stand10 (`3e19db3f4`), DRY_RUN=1 with the ledger test.
- **The stand-in H copy:** `<S>/mb1-land/round9/standH/` held the four fixed H rows, the five originals, and `DOOR-STAGING1-records-5142.md` (25,433 bytes, SAFE, raw pii `[]`, account 0) copied as `exchange/session-2026-10-11-claude/DOOR-MB1-banner-r0-0000.md` (sha16 `bc2847efcf852781`).
- **The window copy** differs from the window in line 33 only (`H=` the stand-in copy).
- **Command:** `PATH="$R9/bin:$PATH" DRY_RUN=1 EXPECT_BASE=3e19db3f4 LANDMSG=$R9/filled/land-msg-mb1.r12.stand-3e19db3f4.r0-0000.txt BANNER_DOOR=exchange/session-2026-10-11-claude/DOOR-MB1-banner-r0-0000.md bash standH/free-tree-window-mb1.standH.sh $R9/stand10`.
- **Result: exit 0.** "  diff: 746353 bytes against HEAD, evidence/captures/ excluded as tools/door.py excludes it; its cap is 800000". Saved as `dry-run-stand-r12-r0-0000.txt`, `34fe6909f567e65a`.
- The stand-in H copy was removed afterwards: it held copies of H's originals, which hold the account name.

**Its diff against round 11's second run, whole** (`DRYRUN-DIFF-r12-vs-r11.txt`, `4ba109fe83e53fd8`):
```
1d0
<   banner door: DOOR-AC10-a-r3-5074.md is not named as an MB-1 banner-door report (a stand-in, admitted under DRY_RUN only; a real run REFUSES it)
14d12
<   carried: evidence/doors/mb-1-2026-10-12/DOOR-AC10-a-r3-5074.md  164c4e490710d5f7  pii []  ends SAFE
19,21c17,18
<   carried: evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-5113.md  2865219446f6b719  pii []  ends REFUSED
<   carried: evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-5126.md  c7022154a0b5d028  pii []  ends REFUSED
<   carried: evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-r4-5126.md  2e6ee4e83d235de3  pii []  ends SAFE
---
>   carried: evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-r0-0000.md  bc2847efcf852781  pii []  ends SAFE
>   carried: evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-r4-5126.md  46d3cc5848517be3  pii []  ends SAFE
23c20
<   carried: evidence/doors/mb-1-2026-10-12/README.md  80cfec3c4b543f40  pii []
---
>   carried: evidence/doors/mb-1-2026-10-12/README.md  41e9f93d3e3ebac6  pii []
27,30c24,27
<   carried: evidence/makers/mb-1-2026-10-12/README.md  1e9ecad6095c733f  pii []
<   staged: 45 paths = 30 branch-side + the ledger + 14 carried (35 added, 10 modified); the working tree equals the index; no migration, no sealed path; no carried file holds the account name
<   test_capability_ledger on the merged tree: Ran 3 tests in 0.571s OK 
< banner inserted directly under the Now anchor at fix_plan.md line 19 (84 lines + 1 blank, longest 78; no line opens a list, a heading, a quote, a fence or a table; no at-sign; person-data [] for the banner and the entry), above: > **⟢ 2026-10-14 · EVERY STAGED EVENT IS KEPT, BY THE SCHEMA
---
>   carried: evidence/makers/mb-1-2026-10-12/README.md  3bfecec9004a802d  pii []
>   staged: 43 paths = 30 branch-side + the ledger + 12 carried (33 added, 10 modified); the working tree equals the index; no migration, no sealed path; no carried file holds the account name
>   test_capability_ledger on the merged tree: Ran 3 tests in 0.629s OK 
> banner inserted directly under the Now anchor at fix_plan.md line 19 (85 lines + 1 blank, longest 78; no line opens a list, a heading, a quote, a fence or a table; no at-sign; person-data [] for the banner and the entry), above: > **⟢ 2026-10-14 · EVERY STAGED EVENT IS KEPT, BY THE SCHEMA
33,36c30,33
<   diff: 796747 bytes against HEAD, evidence/captures/ excluded as tools/door.py excludes it; its cap is 800000
<   fix_plan: +85 -0   log: +6 -0   (removed must be 0)
<   residue: 47 lines (the 45 staged + fix_plan + log), as expected
<   inserted bytes: fix_plan.md block sha256 83f171ce16b45d16, log entry sha256 0197328a28ed9537
---
>   diff: 746353 bytes against HEAD, evidence/captures/ excluded as tools/door.py excludes it; its cap is 800000
>   fix_plan: +86 -0   log: +6 -0   (removed must be 0)
>   residue: 45 lines (the 43 staged + fix_plan + log), as expected
>   inserted bytes: fix_plan.md block sha256 f918df76dd5a1d2d, log entry sha256 3f7ad8c6d6e75a16
```
- The banner-door line is gone because the stand-in now carries a banner-door name, so the name rule admits it.
- stand10's porcelain is 0; no `dry.*` or `ledger.*` directory is left.

**EXPECTED REAL DIFF** (`diffsize_r12.py`, `diffsize-r12.txt`, `1e694781151dff54`). Each file was measured as git's own added-file diff, in a scratch repo with core.abbrev=7 (deleted).

| | #335 | round 12 | change |
|---|---|---|---|
| carried evidence (fresh report excluded) | 231,847 | 191,824 | **−40,023** |
| fix_plan block ('+' lines) | 6,514 | 6,448 | **−66** |
| log entry | 3,019 | 3,509 | **+490** |

- Carried evidence in round 12, by file:

| File | Diff bytes |
|---|---|
| a-5087 copy | 25,968 |
| a-r2 | 14,365 |
| b-5088 copy | 18,241 |
| b-r2 | 12,963 |
| r4 | 17,491 |
| r5 | 14,745 |
| doors README | 7,393 |
| 5073 copy | 29,923 |
| 5080 r1 copy | 34,340 |
| 5080 r2 copy | 11,953 |
| makers README | 4,442 |

- What leaves: 5113 (23,861 in #335) and 5126 round 1 (38,806 in #335).
- **Expected = 761,123 − 40,023 − 66 + 490 = 721,524 bytes, plus the fresh door's report.**
- **Room under 800,000: 78,476 diff bytes.** A report of N bytes over L lines adds about N + L + 140. The 25,433-byte stand-in adds 25,944.
- **Cross-check:** stand10 746,353 − 25,944 = 720,409, which is 1,115 below the real-base figure — the same offset as in round 11 (1,114).
- The 761,123 is #335's base `35ce008d8`. If main moves before MB-1 lands (RULINGS-2 is being packaged), the window's own measure at run time is the one that binds.

**THE OTHER CHECKS**
- **Quotes** (`quotes_r12.py`, adds 5136 as a source): every span is found, 5136's three headings in both texts; "NOT FOUND: 0", exit 0. Saved as `quotes-r12.txt`, `42444120e0a54fd9`.
- **Guard** (`scan_r11.py`), over the five texts and the 9 fixed rows at their pins:
  - every file: raw `[]`, net `[]`, ssh 0, account 0;
  - except the message: raw `['email']` (the trailer address), net `[]`;
  - "14 files (9 fixed carried rows at their pins); failing 0", exit 0. Saved as `scan-r12.txt`.
- **check_landing** (stand10's `evals/check_landing.py --message`): exit 0 on each of the three fills — the stand-in, `DOOR-MB1-banner-5144.md` and `r0-0000`.
- **Trailers:** exactly three — `Landing-Basis: founder 2026-09-30 · …`, `Claude-Session: …`, `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>`.

**FILES CHANGED** (sha16 / lines, under `<S>/mb1-land/round9/`)

| File | sha16 | Lines |
|---|---|---|
| `banner-mb1.txt` | `d583e8b4a3725683` | 1 (6,152 bytes) |
| `land-msg-mb1.txt` | `6d201639411f2ed5` | 39 |
| `log-entry-landing-mb1.txt` | `3f7ad8c6d6e75a16` | 6 |
| `README-doors-mb1.md` | `41e9f93d3e3ebac6` | 30 |
| `README-makers-mb1.md` | `3bfecec9004a802d` | 22 |
| `free-tree-window-mb1.sh` | `a1f03a40a16cbe3f` | 362 |
| `free-tree-window-mb1.template.sh` | `d4df704cdade6ab7` | 362 |
| `pin_5092.py` | `3cb9b4f7028b690f` | 31 |
| `descriptors_5092.py` | `b7dcb92be6a3dfa5` | 35 |
| new `build_r12.py` | `630c17a48e27145f` | 72 |
| new `build_r12_window.py` | `74918486ec748c00` | 19 |
| new `ctl12_new.txt` | `77768131dc8d1288` | 8 |
| new `controls_r12.sh` | `e433a8e38e9ffa51` | 131 |
| new `quotes_r12.py` | `2c08898ac12d38d3` | 24 |
| new `diffsize_r12.py` | `51c69bf120ac4c2a` | 46 |
| new `filled/land-msg-mb1.r12.stand-3e19db3f4.txt` | `ae52c2924aa68a3b` | 39 |
| new `filled/land-msg-mb1.r12.stand-3e19db3f4.r0-0000.txt` | `2dd0cac67f047ad4` | 39 |
| new `filled/land-msg-mb1.r12.fresh-5144-stand-3e19db3f4.txt` | `961ebca4c587a592` | 39 |
| `SUMS-mb1.txt` | **`6a80144785bb8a46`** | 34 entries |

- **SUMS:** 16 entries unchanged (the resolver, the ledger, the five copies, `redact9.py`, `redact11.py`, `build_r11*`, `held_runs`, `scan_carry`, `scan_r11`, `wrapcheck_r7`, `stand10_swap`). Dropped: `controls_r11.sh`, `ctl11_build.py`, `ctl11_new.txt`, `diffsize_r11.py`, `quotes_r11.py` and round 11's three fills; all kept in `r11/`.
- **Outputs:**
  - `controls-run-r12.txt` `697ddc874fc3e452`
  - `dry-run-stand-r12-r0-0000.txt` `34fe6909f567e65a`
  - `DRYRUN-DIFF-r12-vs-r11.txt` `4ba109fe83e53fd8`
  - `WINDOW-DIFF-r12-vs-r11.txt` `27c6bd411b9f20d5`
  - `diffsize-r12.txt` `1e694781151dff54`
  - `quotes-r12.txt` `42444120e0a54fd9`
  - `scan-r12.txt` `08aa108010513c2f`
- `controls_r12.sh` was made from `r11/controls_r11.sh` by an inline script, not saved as a file; `controls_r12.sh` itself is the artifact.

**FOR THE HAND**
1. **Doors README line 3 names five uncarried door reports, not four:** records door 5136's report is added, because the #335 sentence in that README quotes its headings. Strike it if you read the clause otherwise.
2. **The real run:**
   - BANNER_DOOR = the fresh door's report under `exchange/session-2026-10-11-claude/`, named `DOOR-MB1-banner-NNNN.md`, ending SAFE;
   - LANDMSG filled with that path and the real base;
   - expect "diff: about 721,524 plus the report's bytes" against the window's measure.
3. **Door 5126's round 5 (carried), line 14** still calls round 1 "carried as a fixed row". It is a carried report's own words; not mine to edit. A save-header note, if you want one.
4. **The hand's sentence** reads "Pull request three hundred thirty-five", spelled out as you gave it. Elsewhere the message writes "(#329)".
5. Carried forward from round 11: A7 (the README branch parenthetical) is untouched. If the landing slips past midnight, the 2026-10-15 heads need the one-line re-cut.

**Revert:**
```
R=<S>/mb1-land/round9; cp -p "$R/r11/"{banner-mb1.txt,land-msg-mb1.txt,log-entry-landing-mb1.txt,README-doors-mb1.md,README-makers-mb1.md,free-tree-window-mb1.sh,free-tree-window-mb1.template.sh,pin_5092.py,descriptors_5092.py,SUMS-mb1.txt} "$R/"
```
Then remove this round's new files listed above.

**Branch sha pushed: none.** `claude/mb1-recut-5080` is at `db89321a77e298cbfa467c5c88e9bcd054e9a361` by H's local ref, by H's `origin/` ref as last fetched (no fetch made) and by W's HEAD.
