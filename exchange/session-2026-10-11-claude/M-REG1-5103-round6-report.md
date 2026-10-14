*Saved verbatim by the orchestrating hand from maker 5103's round-6 SubagentHandback message (REG-1: door 5131's round-2 B1 and B2 cured, A1–A4 taken, the re-freeze list with three false window and message sentences corrected, door 5131's round 2 carried; 14 carried = 10 + 4; the dry run and a real run into tw7 exit 0; 21 controls on the final pins; then round 6b pinned on the hand's re-cut headers and stopped on the load hold before its runs; the harness refuses sub-agent report writes); extracted by the hand from the agent's task output at 10:51 IST, 2026-10-14 (the second-to-last hand-back). Disclosure: the text below is the agent's own; nothing added or removed. Not carried.*

MAKER 5103, round 6 complete, plus round 6b: PARTIAL, stopped at the load hold. Round 6 (door 5131's round-2 cures and the re-freeze) is complete on its final pins: the dry run, the real run and all 21 controls refuse or pass as they should, and every check is clean. Round 6b (the hand's re-cut of door 5131's two save headers) is pinned, but its runs have not started. At 10:29:40 IST `uptime` read `load averages: 14.37 12.36 8.80`, so per your hold I ran nothing further. No module was run. Nothing was pushed or fetched, no `gh` was used, nothing was written in H or W, and no container named 5103 exists. `<S>` = the scratchpad, `L` = `<S>/5103/land/`. Clock: 10:04 to 10:30 IST (`date`).

**Tip built on, and branch sha pushed.**
- REG-1's tip is `claude/reg1-5103` at `74ecb4351` (origin ref, read only).
- The stand-in main is `025aa6b5c` in `sr2`.
- **Branch sha pushed: none.** No branch commit this round.
- Round 5b's files are kept as `*.r5b.*` (17), round 6's as `*.r6.*` (14), and the harnesses as `realrun.r5b.sh` and `realrun.r6.sh`.

## WHERE I STOPPED (round 6b) and WHAT REMAINS

**Done in 6b.**
- **The two rows, measured by me.** These match the hand's reads, last lines unchanged and REFUSED:
  - `DOOR-REG1-banner-5131.md`: `b878cd299caf581e` → `b5d289d9e2eef7b6`, 149 lines.
  - `DOOR-REG1-banner-r2-5131.md`: `d5402a14f11bec06` → `a0b6b8dbb497ebac`, 105 lines.
  - Their headers say "re-cut at 10:26 IST", not 10:29. Each header is still one line, so every heading line is unchanged: B :116/:118 and A :121–:139 in the first read; B :83/:85 and A :88–:96 in the second.
  - Guard on both: raw [] net [], 0 SSH spellings, 0 account names.
- **`carry-fixed.txt`** re-derived to `7ce8dfbaa684026a`, 11 rows.
- **Doors README.**
  - The two rows' sha16 cells changed (before → after above).
  - New paragraph after the table: `**The banner door's two reads, `DOOR-REG1-banner-5131.md` and `DOOR-REG1-banner-r2-5131.md`.** Their save headers were re-cut by the hand on 2026-10-14 to the bare form, each header saying so.`
  - "Their" needs an antecedent, so the bold lead names both files.
  - It sits after the table, not beside the "refusals, as history" headings, so nothing stands beside those headings.
  - pii []; the README now has 44 newlines.
- **`hstand`** refreshed: 11 of 11 rows `cmp`-equal to H.
- **Re-pin.** Window `afcd0624155e5487`, README-doors `498d6dfd29811aaf`, carry-fixed `7ce8dfbaa684026a`. The message is unchanged (`c806ee7d44dbbc58`), and so are the fills (`cmp`).
  - `bash -n` exit 0.
  - `quotes_5103.py` → `72 quotations checked; failures []`.
  - SUMS: 18 lines, `db74ff0052099cbd`. Versus round 6, only the window, README-doors and carry-fixed lines changed.
- **Window round 6 → 6b** (`diff`): `51c51` PIN_README_DOORS, and `70,71c70,71` the two rows' sha256 (b5d289d9… and a0b6b8db…). Nothing else.
- **Re-derived on the 6b pins:**
  - `harness/free-tree-window-reg1.realrun.sh` (`dee6ea2a38e09556`, 4 lines differ);
  - `controls6b/window-safe-row-pinned-refused.sh` (`3eb02d968c832022`);
  - new: `controls6b/window-refused-row-pinned-safe-5131r2.sh` (`4f88f385406bc4ee`, r2-5131's row pinned with last line SAFE);
  - new: `controls6b/window-old-sha-5131r1.sh` (`6cd3c74eeabc6580`, r1-5131's row carrying its pre-re-cut sha).

**Remaining when you say "resume", each preceded by `uptime`.**
1. The dry run on sr2 (fill `filled/r6-standin-025aa6b5c.txt`, H_DRY=hstand, `BANNER_DOOR=…/DOOR-REG1-banner-5199.md`).
2. A real run into a fresh `tw8`.
3. The row controls on the 6b pins:
   - c4 twice, one byte added to each 5131 row in an H_DRY copy;
   - c5 (DOOR-REG1-b-5108 row pinned REFUSED);
   - c5-class on r2-5131 (pinned SAFE);
   - the old-sha control on r1-5131;
   - c5b (`BANNER_DOOR` = r2-5131, real H).
4. Then the final hand-back.

The other 15 controls (c1–c3, c6–c20 less c18's input change) ran on round 6's final pins. Those pins differ from 6b's only in the two rows and PIN_README_DOORS, which none of those controls exercises.

## ROUND 6: changes, before → after, with the source lines

**B1** (DOOR-REG1-banner-r2-5131.md:83, whole):
`**B1. The texts say this door's round-2 report reads the package "as maker 5103's round 5 leaves it"; the package it reads is round 5b's.** The phrase appears in five places: doors README `:5` and its banner-door row `:26` ("the landing package, as maker 5103's round 5 leaves it"), message `:41`, the banner ("its report on the package as round five leaves it") and the entry `:6`. The cut I read has window `6101fe4b1acccf42` and message `a488d05d7d38ebbc`, which round 5b re-pinned (`M-REG1-5103-round5b-report.md:48`). Round 5's own cut is window `b660adb2b7e9b567` and message `25f88c51b2778d7a` (`-round5-report.md:105-106`), kept as `free-tree-window-reg1.r5.sh` and `land-msg-reg1.r5.txt`; it differs from this cut in the message, in 4 lines (`diff`). The README, the banner and the entry are byte-unchanged since round 5 (`cmp`), so the cell has stood through the re-cut. The hand's record and brief treat 5b as its own round ("rounds 5 and 5b", "the round-5b cut"), and AC-10's signed message names "rounds 15 and 15b". Door 5132 refused LOGIN-LOG-1's package at 09:46, in its own heading (`DOOR-LOGIN-banner-5132.md:207`): "**B1. The doors README's banner-door row says the banner door read "the landing package, as maker 5105's round 3 left it"; the package it reads is round 5b's.**" **Cure:** "as maker 5103's rounds 5 and 5b leave it" in all five places, then re-pin.`

Now "round 6 leaves it" in all five places, with the signing door generic (the fill supplies its name; "5134" appears 0 times in the texts and in the window):
- doors README `:5`: `…the banner door's first read of this landing package, and its report on the package as maker 5103's round 5 leaves it.` → `…the banner door's two reads of this landing package, and the signing banner door's report on the package as maker 5103's round 6 leaves it.`
- doors README `:26` row: `| __BANNER_NAME__ | 5131, the banner door | 2 | the landing package, as maker 5103's round 5 leaves it |` → `| __BANNER_NAME__ | the signing banner door | as its name numbers it | the landing package, as maker 5103's round 6 leaves it |`
- New row before it: `| DOOR-REG1-banner-r2-5131.md | 5131, the banner door | 2 | the landing package, as maker 5103's rounds 5 and 5b left it | … | REFUSED | <sha16> |`
- message `:41`: `Its report on the package as round 5 leaves it is __BANNER_DOOR__.` → `:41` `Its second read, of the package as rounds 5 and 5b left it, is DOOR-REG1-banner-r2-5131.md, carried here, and ends REFUSED: "<r2 B1>" "<r2 B2>"`, then `:42` `The signing banner door's report, on the package as maker 5103's round 6 leaves it, is __BANNER_DOOR__.`
- message `:40`: `The banner door read these texts before the window.` → `The banner door, door 5131, read the texts twice before this cut.`
- banner: `… the banner door's first read and its report on the package as round five leaves it, `__BANNER_DOOR__`, are carried …` → `… Its second read, as rounds five and 5b left it, `DOOR-REG1-banner-r2-5131.md`, ends refused: "<r2 B1>" "<r2 B2>" Under rule 38 the six door reports on the unit's rounds, the banner door's two reads and the signing banner door's report on the package as round six leaves it, `__BANNER_DOOR__`, are carried …`
- entry `:6`: `the banner door's first read of this package and its report on the package as round 5 leaves it are carried` → `the banner door's two reads of this package and the signing banner door's report on the package as round 6 leaves it are carried`

**B2** (DOOR-REG1-banner-r2-5131.md:85, whole):
`**B2. The message says "Every report named here is carried under evidence/doors/reg-1-2026-10-14/ by its own name", but the same paragraph names three reports the commit carries under evidence/makers/.** The sentence opens the paragraph at message `:35`, which runs unbroken to `:41`. Line `:39` names `M-REG1-5103-report.md`, `M-REG1-5103-round2-report.md` and `M-REG1-5103-round4-report.md` and says they "are carried under evidence/makers/reg-1-2026-10-14/". The window's `CARRY_FIXED` rows send them there, and the dry run lists them there. Nothing is missing from the carry; the sentence states a location that the commit's layout, and line `:39`, contradict. Door 5132 refused LOGIN-LOG-1 on the same structure, in its own heading (`DOOR-LOGIN-banner-5132.md:214`): "**B2. The message says "Every report named here is carried under evidence/doors/login-log-1-2026-10-14/ by its own name", but the same paragraph names reports the commit carries under evidence/makers/.**" **Disclosure:** this sentence and line `:39` already stood in round 4's message, at `:35` and `:39`, and my round 1 passed them. That is my miss, not a new defect of round 5. **Cure:** "Every door report named here …", then re-pin.`

- message `:35`: `Every report named here is carried under evidence/doors/…` → `Every door report named here is carried under evidence/doors/reg-1-2026-10-14/ by its own name.` (`:39`, the makers line, is otherwise untouched; see the re-freeze for its cut phrase).

**A1** (`:88`, `- **A1. The hand's 09:07 amendment to the carried round-4 report's header also removed "(+32 −11)" from that header's earlier sentence.**`)
- The round-4 report row is re-pinned: `f54850e669f920d4…` → `cb0933b2e7fb39ecf687c04aa5a5e3d2a941d391ac9e10da471e746975e881e5`. I measured it: 195 lines, the same last line, guard raw/net [], 0 SSH spellings, 0 account names.
- Makers README `:17` cell: `f54850e669f920d4` → `cb0933b2e7fb39ec`.
- The quotation at its `:5` ("Nothing pushed, no fetch…") still holds by line.
- In the texts this heading is named by id and line only, `door 5131's round-2 A1 (DOOR-REG1-banner-r2-5131.md:88)`, because it carries the barred figure, as with round 1's A1.

**A2** (`:91`, `**A2. The round-5 report (`:59`) and this round's brief place the RLS and policy lines at `74ecb4351:…0129…:31-33`.**`)
- No text cites those line numbers.
- **Correction of my round-5 figure:** `git show 74ecb4351:…0129… | grep -n` gives `107:ALTER TABLE spine.operator_roles ENABLE ROW LEVEL SECURITY;`, `108:… FORCE ROW LEVEL SECURITY;` and `109:CREATE POLICY tenant_isolation ON spine.operator_roles`.
- My `:31-33` numbered the lines after I had filtered out the comment lines.

**A3** (`:93`, `**A3. The makers README `:22` and the message `:46` list the reports of rounds 3 and 5 as not carried, and do not name round 5b's.**`)
- makers README `:22`: `maker 5103's reports of rounds 3 and 5, on this landing package;` → `maker 5103's reports of rounds 3, 5, 5b and 6, on this landing package; the texts rest on none of their words.`
- message `:47`: `Maker 5103's reports of rounds 3 and 5, on this package, are at …` → `Maker 5103's reports of rounds 3, 5, 5b and 6, on the landing package, are at exchange/session-2026-10-11-claude/ in the hand's checkout and are not carried.`

**A4** (`:96`, `**A4. Message `:61` sits under "every figure below is in maker 5103's round-4 report", so "the window's own dry run and its real run" reads as round 4's runs.**`)
- runs `:64` before: `- the window's own dry run and its real run into a throwaway copy of the stand-in: the four conflicts resolved by their rules, the migration re-keyed to its pinned bytes, archmap --check byte-equal, the harness carrying both sides' patches, test_migrations.py's two anchor assertions equal to the merged corpus's own counts (113 and 65), read by the window and not run, migrations 0001 to 0133 contiguous, check_source PASS, the person-data guard [] on every carried record once the trailer's one address is set aside; the window runs no module.`
- after: `- round 4's dry run of the window and its real run into the throwaway committed as 4bb4fff91: the four conflicts resolved by their rules, the migration re-keyed to its pinned bytes, test_migrations.py's two anchor assertions equal to the merged corpus's own counts (113 and 65), read by the window and not run, migrations 0001 to 0133 contiguous, check_source PASS; the window runs no module.`
- I dropped three items that are not in the round-4 report: `grep -n -F` gives 0 hits for "archmap", for "patch", and for any "pii []" line for every carried record.
- Kept items with their round-4 report lines: conflicted :28; `0001-0133 contiguous` and `113 and RLS 65` :33; `check_source: PASS` :34; 4bb4fff91 :42–46.

**Door 5131's round 2 carried as history.**
- It is a fixed row with last line `REFUSED`: round 6 sha16 `d5402a14f11bec06`, 6b `a0b6b8dbb497ebac`. Guard-clean, 0 SSH spellings, 0 account names.
- It is named by path and its two headings verbatim, with nothing after them, in the message (`:41`), the banner, and the doors README (`**The refusals, as history.** Two reports here end REFUSED. The banner door's first read, …: "B1" "B2" Its second read, `DOOR-REG1-banner-r2-5131.md`: "B1" "B2"`).
- Its A1–A4 are taken by heading at message `:56`, with A1 by id and line.
- New `:57`: `- round 6's cures, in these texts' words: the round-4 report is carried as the hand last amended it; no text cites the migration's row-security lines by number; the makers README and this message name the reports of rounds 3, 5, 5b and 6 as not carried; the runs paragraph names its dry run and real run as round 4's;`

**Counts.**
- CARRY_FIXED 10 → 11.
- Carry 13 → 14: 10 under doors (8 fixed door reports + the signing report + README) and 4 under makers (3 + README).
- message `:45` `the eight door reports saved there before this cut — the unit's two code doors' three rounds and the banner door's two reads, each of which ends REFUSED — and the signing banner door's report named above, and README.md (10 files);`
- `:47` `That is 14 files: 12 reports and two READMEs` … `these 14 records`.
- doors README `:3` "nine reports", `:12` and `:42` "eight fixed files".
- window `N_CARRIED=14 … (10 under ED, 4 under EM)`, `= 11` rows, recount `!= 10 … (10 under {ED}, 4 under {EM})`.
- Account-name line: "both round-3 reports and both of the banner door's reads carry none".

## THE RE-FREEZE: every state sentence (cut, round, count, file status), source, and whether it changed

**Sources.**
- **C** — `carry-fixed.txt`: 11 rows, each with sha, path, directory and last line (6b `7ce8dfbaa684026a`; round 6 `f6a4d5a97af7c71b`). Also the window's `N_CARRIED`/recount (SUMS line 1).
- **H** — a door's heading, quoted verbatim, checked by line by `quotes_5103` (72).
- **R4** — the carried round-4 report, row 11 (`cb0933b2…`).
- **D** — the dry run and real run on 025aa6b5c with resolver `0c603a8b…` (SUMS line 3).
- **G** — git on the tip `74ecb4351`/`e397136c5`, unchanged since round 2 and not a SUMS file.
- **S** — SUMS.

Message lines are those of the pinned `land-msg-reg1.txt`.

**Changed (all now true of the cut that lands).**
- M:35 "Every door report named here is carried…" (C)
- M:38 "round 3, the landing package as maker 5103's round 3 left it" (C; it said "this landing package")
- M:39 "of round 4, on the landing package as that round left it" (C; it said "on this landing package")
- M:40 "read the texts twice before this cut" (C)
- M:41 the second read and its two headings (C+H)
- M:42 the signing report "as maker 5103's round 6 leaves it" (C)
- M:44 "the signing banner door's at the path the window was given" (C)
- M:45 eight door reports, 10 files (C)
- M:47 14 files / 12 reports / rounds 3, 5, 5b and 6 not carried / 14 records (C)
- M:56–57 round 6 taken and cures (H; texts)
- M:64 round 4's runs (R4)
- B: the second read and its headings; the two reads and the signing report "as round six leaves it" (C+H)
- E:6 (C)
- DR:3 nine reports (C); DR:5 (C); DR:12 eight fixed files (C); DR:26–27 rows (C); DR:31 two refusals (C+H); DR:40 account names (C); DR:42 eight fixed door files (C); 6b DR:29 the header sentence (C, the rows' new sha)
- MR:5 "on the landing package" (R4); MR:17 sha (C); MR:22 not carried (C)
- W:15–16 the carry shape (C)
- W:17 rounds 3 to 6 (S)
- W:58–60 the fixed records (C)
- W:76–78 (C)

**Corrected during the re-freeze.** These were false in round 5b and in my first round-6 pin:
- **W:14–16** said "every door and maker report of the unit the hand saved". The hand also saved the uncarried round-3, 5 and 5b reports. Now: "every door report on the unit the hand saved, maker 5103's reports of rounds 1, 2 and 4, the signing banner door's report and two READMEs: 14 files".
- **W:58–60** said "every door and maker report of REG-1 the hand saved". Now: "saved by the hand at …: every door report on REG-1 before this cut (8: …) and maker 5103's reports of rounds 1, 2 and 4 (3)".
- **M:40** said "read these texts". Now "read the texts twice before this cut".

**Unchanged, and still true of this cut.**
- **Message.**
  - M:5 15 commits; rounds 1/2 ranges; 10 files +713 −12; reflog (G).
  - M:5 doors signed 74ecb4351 in round 2, wrote lines in round 3 (C).
  - M:7 five files at the tip's blob, four conflict (D: `conflicted:` 4).
  - M:8 35 lines, 0 dropped (D).
  - M:10 112 → 113 (D).
  - M:12 0129 to 0132, lands as 0133, seven-line note (D; S PIN_MIG).
  - M:13 round 3 on 3a61da7d7; "those files' bytes are the same on the round-4 stand-in". Still true: tw7's 10 branch-side blobs equal 4bb4fff91's on 025aa6b5c (D).
  - M:15 product counts (four roles, two seats, eight grants) (G).
  - M:21–25 entry 32 read as 39; anchors 106 → 107, 64 → 65, 53 → 54, 456 → 460, 85 → 86; five ## 32 on the stand-in; RULING 123 quotes (G/D/H).
  - M:36–38 the doors' rounds and verdicts (C last lines + H).
  - M:46 makers 3 files / 4 files (C).
  - M:50–55, M:58 advisory headings and rounds (H).
  - M:59 (C).
  - M:61–63 runs on the round-4 stand-in, 4bb4fff91, the module lines, db-apply (R4).
  - M:69 basis: doors 5107/5108 signed (C).
- **Banner.** Fifteen commits, ten files, +713 −12 (G); five land, four conflict, 0129 → 0133 (D); "both signed … every report on the unit's three rounds ends safe" (C); the first read "as round four left it" with its headings (C+H); makers rounds one, two and four (C).
- **Entry.** E:4 15 commits, 10 files, +713 −12, 0133, entry 39 (G/D); E:6 doors and "three rounds ends SAFE" (C).
- **Doors README.**
  - DR:5 two branch rounds (G); DR:11 door rounds and RULING 123 lines (C/H).
  - Rows DR:19–25 (C).
  - DR:29 "Every report on the unit's three rounds ends SAFE" (C).
  - DR:34–36 (C/G; left advisories H).
  - DR:40 "287 files under evidence/ at 89416c7b7" (G, main).
- **Makers README.** MR:3 three reports (C); MR:15–16 rows (C/G); MR:20–21 (R4, C/G); MR:24 account names 2/1/0 (C); MR:26 (C).
- **Window header.** W:2–13 (D/G); W:21–31 usage (S).

**No sentence describes an earlier cut as the one that lands.**
- Every "left it" names its round: rounds 3, 4, and 5/5b.
- Only round 6 "leaves it".
- The old phrases "round 5 leaves it", "Every report named here is carried" and "the window's own dry run" now occur only inside door 5131's quoted headings: 0 occurrences outside them in each text (measured).
- The full machine list (225 rows: 47 changed, 178 same, including heading fragments) is at `L/measure/r6/refreeze-final.txt`, with source classes in `refreeze-annotated.txt`.

## Window diff, round 5b → round 6 final (`git diff --no-index --numstat`: 17 16)
- `15,17c15,17` carry shape → 14 files, as corrected above; `rounds 3 to 5` → `rounds 3 to 6`.
- `48,52c48,52` five PINs: BANNER `9ac18a9b…`, LOGENTRY `cb054d37…`, MSG `c806ee7d…`, README_DOORS `083f21a5…` (6b: `498d6dfd…`), README_MAKERS `7654fef5…`.
- `58,60c58,60` the fixed-records comment, as corrected above.
- `70a71` + the r2-5131 row (REFUSED); `73c74` the round-4 row → `cb0933b2…`.
- `75,77c76,78` `= 11` rows; FIXED_NAMES + `DOOR-REG1-banner-r2-5131.md`; `N_CARRIED=14 … (10 under ED, 4 under EM)`.
- `277c278` recount `!= 10 … (10 under {ED}, 4 under {EM})`.
- Resolver: `cmp`-equal, `0c603a8b249294de`.
- The masked diff is at `L/measure/r6/window-r5b-r6-final.diff`.

## Runs on round 6's final pins (window `a6832c3eb814921e`, message `c806ee7d44dbbc58`)
- **Re-pin and syntax.** `bash -n` exit 0. Re-pin: window `a6832c3eb814921e`, template `9694b8ba9a56857a`, message `c806ee7d44dbbc58`, src `2087a916e37b4b57`, runs `95e9c3ec574a0bf9`, banner `9ac18a9bc51fd880`, entry `cb054d378f23711c`, README-doors `083f21a5eecfb46b`, README-makers `7654fef54cd75c9c`, carry-fixed `f6a4d5a97af7c71b`. SUMS: 18 lines, `7515bdb997fb3427`.
- **Dry run on sr2** (filled `r6-standin-025aa6b5c.txt`, `5be8379d99c09928`; stand-in input `DOOR-REG1-banner-5199.md`, 24 characters like 5134's name, `39110a978976e75a`, never carried for real). Load 4.34. Exit 0:
  - `J6 on the base: its 25 register headings once each; none of REG-1's 2 register headings; no entry 39`
  - `migrations: 133, 0001-0133 contiguous; test_migrations asserts the merged corpus's ALWAYS 113 and RLS 65`
  - `check_source: PASS, 14 bound files, required_ids 6, reviewed_base ac26388c`
  - 14 `carried:` lines, all `pii []`
  - `staged: 24 paths = 10 branch-side + 14 carried records; no sealed path; the working tree equals the index`
  - `Would insert 59 banner lines + 1 blank (+60 -0) at fix_plan.md line 19`
  - `longest line 78 chars; …; no @; person-data [] for the banner and the entry`
  - `Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1633`
- **Real run into `tw7`.** Harness `a3ffb5cac6535e92`; it differs from the window in 4 lines. The push URL was GitHub's SSH form, removed before the commit. Exit 0:
  - `staged: 24 paths = 10 branch-side + 14 carried records…`
  - `banner inserted directly under the Now anchor (59 lines, longest 78)`
  - `fix_plan: +60 -0   log: +6 -0`
  - `residue: 26 lines … as expected`
  - `READY`
  - Committed as `74d25b61f0a95ed33727e4c358ad2e810fb42a68` (parent 025aa6b5c): `26 files changed, 2423 insertions(+), 12 deletions(-)`. Outside evidence: 12 files, +800 −12 (branch-side +734 −12, fix_plan +60, log +6). Evidence: 14 files, +1623.
  - `branch-side files compared: 10; same blob as 4bb4fff91: 10`.
- **Controls, 21, one per call, in `controls6f/`.** All on the final round-6 pins, each refusing with the window's or resolver's own string:
  - c1 `REFUSE: HEAD 025aa6b5c != 850569f16`
  - c2 `REFUSE: main does not hold J6's 25 register headings once each (0 of 25), so this is not REG-1's turn`
  - c3 `REFUSE: main already holds 1 of REG-1's 2 register headings`
  - c4 (one byte added to the new r2-5131 row) `REFUSE: exchange/session-2026-10-11-claude/DOOR-REG1-banner-r2-5131.md in the hand's checkout is not the pinned bytes`
  - c5 `REFUSE: exchange/session-2026-10-11-claude/DOOR-REG1-b-5108.md does not end with its pinned last line`
  - c5b (`BANNER_DOOR` = r2-5131) `REFUSE: the report does not end SAFE: exchange/session-2026-10-11-claude/DOOR-REG1-banner-r2-5131.md`
  - c6 `REFUSE: a push URL of origin is not the GitHub remote: https://github.com/someone-else/platform.git`
  - c7 `REFUSE: a push URL of origin is not the GitHub remote: <S>/5103/land/sr2-remote.git`
  - c8 `REFUSE: git rewrites origin to <S>/5103/land/sr2-remote.git (a url.<base>.insteadOf), which is not the GitHub remote`
  - c9 `REFUSE: the message differs from the pinned bytes beyond its two fills`
  - c10 `REFUSE: a conflict marker is left in exchange/CHECKER_CHANGES.md`
  - c11 `REFUSE: the carried records are 14 files, not 15 (10 under evidence/doors/reg-1-2026-10-14, 4 under evidence/makers/reg-1-2026-10-14)`
  - c12 (base = tw7's 74d25b61f) `REFUSE: main's last migration is 0133, not the appeals' 0132, so this is not REG-1's turn and 0133 is not its number`
  - c13 `REFUSE (resolver): the register hunk's second side with its context is not the tip's register`
  - c14 `REFUSE (resolver): packages/spine/tests/test_migrations.py: a hunk side is not a contiguous run of its own file`
  - c15 `REFUSE (resolver): … an asserted anchor is not its own corpus's count: base (106, 64) vs (106, 64), main (112, 64) vs (113, 64), tip (107, 65) vs (107, 65)`
  - c16 `REFUSE: test_migrations.py does not assert the merged corpus's anchors (114, 65)`
  - c17: the current resolver gives `REFUSE (resolver): db/apply_harness.py: the hunk's second side is not REG-1's whole probe_0129_operator_roles as the tip holds it`; the round-3 resolver exits 0.
  - c18 `REFUSE: the banner door's report is not named DOOR-REG1-banner-[rN-]NNNN.md: DOOR-AC10-banner-r2-5120.md`
  - c19 `REFUSE: main already holds a register entry 39`
  - c20 `REFUSE: main already holds an evidence directory for REG-1`
- **Checks.**
  - `check_landing.py --message`: `check_landing_exit=0`.
  - `interpret-trailers --parse`: `Landing-Basis Claude-Session Co-Authored-By`. The last blank line is 68 of 71, '@' is on lines 5 and 71, and no line opens with '#'.
  - Guard: message `['email']` raw, `[]` without the trailer; banner, entry and both READMEs `[]`. The eleven rows are raw/net [], with 0 runs of 43 characters, 0 digest-claim lines and 0 SSH spellings; account names `door files 3 with 8 | maker files 2 with 3`.
  - Banner wrap: 59 lines, longest 78, bad [] for DOOR-REG1-banner-5134.md, -r2-5134 and -r12-5135.
  - `DOOR-REG1-banner-5134` appears 0 times in the five texts and in the window.
  - `quotes_5103.py` → `72 quotations checked; failures []`. It was extended with door 5131 r2's B1, B2, A2, A3 and A4 by line.
  - Token trace: of 96 distinct tokens in the five texts, only the two sha16s of carried files are outside the carried rows, and none sits only in the uncarried reports of rounds 3, 5 and 5b.

**Disclosed: a superseded pass.** My first round-6 pin (window `f0278d6cb8ffae74`) had a full set of runs (`controls6/`, `tw6` = 01f9b20f3) before the re-freeze found the three false sentences above. The final pins re-ran everything (`controls6f/`, `tw7`). Both throwaway trees are `667baba3902f`.

## Files at the stop (6b pins; lines | sha16)
- `free-tree-window-reg1.sh` 369 | afcd0624155e5487
- `README-doors-reg1.md` 44 newlines | 498d6dfd29811aaf
- `carry-fixed.txt` 11 | 7ce8dfbaa684026a
- `SUMS-reg1.txt` 18 | db74ff0052099cbd
- unchanged from round 6's final pins:
  - message 71 | c806ee7d44dbbc58
  - src 67 | 2087a916e37b4b57
  - runs 5 | 95e9c3ec574a0bf9
  - banner 1 | 9ac18a9bc51fd880
  - entry 6 | cb054d378f23711c
  - makers README 26 | 7654fef54cd75c9c
  - template 359 | 9694b8ba9a56857a
  - carry_5103.py 41 | 465fb1d306e96eb6
  - pin_5103.py 38 | 786b1f39a0f09b0b
  - quotes_5103.py 99 | cecae54f749ad63f
  - resolver 0c603a8b249294de
- harness realrun 369 | dee6ea2a38e09556

**Revert.** Nothing is in git. To go back to round 6's final pins, copy each `L/*.r6.*` over its live name, plus `harness/free-tree-window-reg1.realrun.r6.sh`. For round 5b, use the `*.r5b.*` twins. Scratch to remove when done: `tw6`, `tw7`, `controls6/`, `controls6f/`, `controls6b/`, `ctl8-remote.git`, `ctl9-remote.git`. ctl4's main and ctl4-remote's main now point at dd5095559.

The window's input will be `DOOR-REG1-banner-5134.md`; the by-name guard admits it, and the banner wraps clean for it. Waiting on "resume" to run the 6b dry run, the real run and the row controls.
