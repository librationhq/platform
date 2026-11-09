*Saved verbatim from the report of maker 7296 on GS1-EM2; nothing below this line is added or removed.*

#7296 — MAKER, gs1-records-fix-2: one manifest-only commit on `claude/gs1-prep-7225` at `b097408f0c44169b35dea08a3f9f36819ea30457`, parent `ab851b19a`: the signing-door comment states its naming rule and names no signer's round; signing doors 7275's and 7292's reports and maker 7264's placed in the records table, each refusal said plainly

**COMPLETE. The replay proof reads `REPLAY PROOF: rows 106 OK 106 MISMATCH 0`. No register byte moved. Check and dry pass on main `2f2f1ef9f` and on a stand-in with one more register entry. No text, manifest row, carried save or bridged message reads NEW on today's corpus of 23 founder files. Nothing is pushed to origin and nothing is landed.**

Worker 7296 (Opus 5.5, high), stream L, under root 6319. The brief's sha256 printed the value I was given before I read it. STARTED records `2026-11-09T18:05:27.375068+00:00`, so my mandatory stop is 23:05:27Z. Every time is UTC from `date -u`.

Notation. W is the reviews folder and H the hand's checkout, read only. `<F>` is my folder `gs1-records-2-7296` under the worktrees folder: `<F>/clone` (my fresh clone, which holds the branch), `<F>/fresh` and `<F>/fresh-ii` (the dries' clones), `<F>/origin-i.git` and `<F>/origin-ii.git` (local stand-ins), `<F>/merged` (the merged tree for the bridged stand-in). `<S>` is `<F>/s`. `scripts/`, `evidence/`, `runs/`, `msgs/` and `saves/` are relative to this report's folder. P is `ab851b19a` (maker 7264's head, which doors 7275 and 7292 read), P0 `ce14a0a75`, T `4a3b01925`, M0 `8d58c293a`, Z `803bcceb8`, B `9a85cec81`, L `54a806cb5`, M main `2f2f1ef9f`, TIP `b097408f0`. "tip:n" is a line of the manifest at P (517 lines); "now:n" a line of it at TIP (639 lines). "shipped" is `W/6509/scripts/r241_6509.py`, sha256 `52c7294d196ffd55…`; "M-set" a copy with only its M line set to main `2f2f1ef9f` (16 hex `61a8c0b275d584e2`); "base-set" a copy with only that line set to M0 (16 hex `a4123e7aaba66f2f`); each digest equals 7264's copies.

Under the brief's W-8 this report quotes no sentence a door refused or read two ways, and no span the screen classes NEW; each is named by location and length, with the new words only.

## M, at start and at finish

- Start, 18:06:04Z: `2f2f1ef9f1f56589470fb041146738baefaf373d	refs/heads/main`, with P on `claude/gs1-prep-7225`, Z on `claude/gs1-em2-recut-7113`, L on `refs/pull/367/head`; origin carries no branch named for #367 (`evidence/lsremote-start.txt`).
- Finish: in COMPLETION.json (`main_last_read`) and `evidence/lsremote-finish.txt`.
- `git diff --name-only M0 M`: 31 paths; the unit's 13 paths meet them at `exchange/CHECKER_CHANGES.md` alone (`evidence/contains.txt`). Main has not moved from `2f2f1ef9f`, so the brief's stop does not fire.

## The branch

`claude/gs1-prep-7225` in `<F>/clone`, one commit over P. **Branch sha pushed: none; root pushes after its own scan.** My stand-ins hold the head by `update-ref`, after the scan below.

| | |
|---|---|
| head | `b097408f0c44169b35dea08a3f9f36819ea30457` |
| parent | `ab851b19a81f374c33a96058c63a1a5e4749de10` (`git rev-list --parents -n 1`) |
| tree | `59d93bdeb195db31b9a581774953d72f76c9c50b` |
| message | `msgs/m-w.txt`, ending with the brief's two trailer lines; screened in file mode under the three copies in a step before the commit: `{} []` each (`evidence/msg-screen.txt`) |

Base proofs (`evidence/contains.txt`): `git rev-parse` of origin's three names printed P, Z and L. `git rev-list --parents M0..P`: eighteen rows, each with one parent; the last three (`eeb75b6ea`, P0, P) each change `tools/landing/manifests/gs1-em2.toml` alone. `git for-each-ref --contains` of each of the eighteen over my clone's 544 remote refs (every origin head and #367's pull ref) names only `claude/gs1-prep-7225`: **no other head stacks on P**, and none holds the first replayed commit.

**File changed:**

| path | added, removed over P | lines | sha256 (16) | blob (12) |
|---|---|---|---|---|
| `tools/landing/manifests/gs1-em2.toml` | +137 −15 | 639 | `f4aabb81c8db2b80` | `224d1901e89f` |

Line map, P to head: tip:13-24 now:13-24; tip:25-27 now:25-31; tip:29 now:33; tip:30-33 now:34-37; tip:34 now:38; tip:36 now:40-41; tip:37-40 now:42-45; tip:42-43 now:47-48; tip:44-46 now:49-51; tip:47-48 now:52-53; tip:50-52 now:55-57; tip:53-54 now:58-59; tip:56-57 now:61-62; tip:58 now:63-64; tip:59-74 now:65-80; now:81-91 new; tip:75-98 now:92-115; tip:192 now:209; tip:193-207 now:210-224; now:225-227 new; tip:208-517 now:228-537; now:538-639 the seventeen new rows.

## The signing-door rule, as worded, and its fit

now:34-37, in place of tip:31-33: in a signing door's `-rN-`, N counts the signing doors that have read a package of this unit, in the order they read one, that door included; the first signing door's save holds no `-rN-`. A precheck's save can hold the same `-rN-` as a signing door's, and the vantage in the name, `banner` for a signing door, keeps the two apart. No signing door's round and no worker stands in the paragraph. `signing_door` stays absent at dry.

Fit, over REC's four banner saves in signing order (names from H's REC listing; `scripts/w1_7296.py`): 7243's save holds none (first); 7250's `-r2-`; 7275's `-r3-`; 7292's `-r4-`. Each fits, and the rule gives the next signing door's save `-r5-`, as `DOOR-GS1-EM2-banner-r5-NNNN.md`. With a stand-in fifth save `DOOR-GS1-EM2-banner-r5-9999.md` appended, the rule still fits all five and gives `-r6-` after it.

The same rule elsewhere: now:40-41 names the final maker as the landing-prep maker whose commit is this branch's head, at the path `[records].final_maker` names (no worker in the comment; the path names mine). now:49-51: `prep` for the first prep, then `prep-rN` for each later prep to make a commit, N counting the preps with a commit on this branch, that prep included: 7225 `prep`, 7239 `prep-r2`, 7245 `prep-r3`, 7264 `prep-r4`, this commit `prep-r5`. The texts-only precheck's `-r3-` (now:48) is a past fact, untouched.

## The placement of 7264's, 7275's and 7292's reports

Measured through main's `carry.report` (`<F>/fresh`'s tools/landing) in the stand-in hand, and screened in carried form under the three copies on 23 founder files (`evidence/e2-draft.txt`; the whole table is below):

| save | bytes | sha256 | read as | last | B headings | NEW shipped, base-set, M-set | private-reference lines | guard | placed |
|---|---|---|---|---|---|---|---|---|---|
| `M-GS1-EM2-prep-r4-7264-report.md` | 43,414 | `44926a58e31200d65d579b03f0914d46c84c2c6b01c714ac04be5b8971dd1cc3` | maker 7264, round 4 | COMPLETE | 0 | 0, 0, 0 | 0 | passes | lane, pinned, now:225, after 7250's |
| `DOOR-GS1-EM2-banner-r3-7275.md` | 36,402 | `68abde2b2875aa5c1f9db0263ffc6bb776960c5e0a5ae8aaf0ed857d6cf2e5d0` | door 7275, round 3 | REFUSED | 1 | 0, 0, 0 | 0 | passes | lane, pinned, `last = "REFUSED"`, now:226 |
| `DOOR-GS1-EM2-banner-r4-7292.md` | 34,213 | `7e73777d22fbb6e2b80895751dc5a4d034d2287b2815b65f2cf35b2df857f645` | door 7292, round 4 | REFUSED | 1 | 0, 0, 0 | 0 | passes | lane, pinned, `last = "REFUSED"`, now:227, last |

- Each save in H's REC re-measured: bytes and sha256 as the brief's lead read them; each body from line 3 byte-equal to its W FINAL.md (`cmp` 0 each); each opens with the save line now:43-45 describes (`evidence/saves-draft.txt`: `head-form True blank True body==FINAL True`, `pin True`, row `last` equal to what `carry.report` reads).
- By the rule 7234 took, all three go in the lane: NEW 0 under the M-set copy (and the other two), the guard passing, no private reference. No `not_carried` row is added. Each door report's own self-screen is a claim; these are my measures.
- Lane order (now:211-227): the unit's nine, 7225, 7239, 7243, 7245, 7250, then 7264, 7275, 7292.
- The final maker becomes `exchange/session-2026-10-11-claude/M-GS1-EM2-prep-r5-7296-report.md`, `sha256 = "at-dry"` (now:209).

### What the texts print for them (dries at my head, draft save)

- `land-msg.txt:51`, the doors count: `12 door reports carried, of the 16 door reports the hand saved and this manifest names as of this commit (…); of the carried, 5 ending REFUSED and 7 ending SAFE; `DOOR-GS1-EM2-texts-r3-7234.md` and `DOOR-GS1-EM2-ordinary-7147.md`, not carried, end REFUSED and are not quoted; a held door report's ending is given only where it is REFUSED, the one test made of its last line`.
- The doors list: 7243 at `land-msg.txt:59` (REFUSED, its B heading), 7250 at `:60` (SAFE), **7275 at `:61`: `` `DOOR-GS1-EM2-banner-r3-7275.md` (door 7275, round 3) ``, its opening heading, `REFUSED`, its one B heading quoted, `— in the records lane, part 2`; 7292 at `:62`: `` `DOOR-GS1-EM2-banner-r4-7292.md` (door 7292, round 4) ``, its opening heading cut at 240 characters, `REFUSED`, its one B heading quoted, `— in the records lane, part 2`.** So a stranger reading the message sees that 7275 and 7292 each ended REFUSED, and on what, in each door's own heading.
- The Not carried line prints 7234's, 7113's, 7147's, 7178's and the review's reasons as before; the review's still says it ends RECORDS REFUSED and on what. Nothing of mine joins it.
- The records line (`land-msg.txt:65`): the lane carries 17 reports, 11 door and 6 maker, of 22 other reports; the final maker named `M-GS1-EM2-prep-r5-7296-report.md`.

## Doors 7275's and 7292's rows

One `[[decisions]]` row per `**A<n>.` heading the engine reads, `door` the door's number and `round` what `carry.report` reads from the name; each disposition checked against the report's own text, in fresh words, quoting none of it and retelling no ground; none asks a doored byte to move. The engine prints each heading beside its row (`land-msg.txt:114-130`).

| door, id | now | disposition, in short | checked against |
|---|---|---|---|
| 7275 A1 | :539-543 | noted: the generated basis line's words on the gate's capture read as not false with the landing tool's paragraph; no field holds either | W/7275/FINAL.md:172-174 |
| 7275 A2 | :545-549 | noted: the generated sentence on cited rulings true under its own scope, a stricter reading set beside | :175-177 |
| 7275 A3 | :551-555 | noted, as 7250's A1 row: the basis's word on its ruling true, a competing reading beside | :178 and its section 3 |
| 7275 A4 | :557-561 | noted, as 7250's A2 row: the comment on why a report is kept back true and narrower than the hand's weighing | :179 |
| 7275 A5 | :563-567 | noted, as 7250's A3 row: the law list not false on an earlier ruling | :180 |
| 7275 A6 | :569-573 | noted, as 7250's A6 row: counts true on the founder files of its day | :181 |
| 7275 A7 | :575-579 | noted: the engine's clause on a held report's ending true by its one test; another generated line names that ending | :182-184 |
| 7275 A8 | :581-585 | left with the hand: the branches that door names must outlive the squash | :185 |
| 7275 A9 | :587-591 | left with the hand: whether a dated record speaks of the history that door names; nothing asks a rewrite | :186 |
| 7292 A1 | :593-597 | taken as words: the records table now names 7275's report, and the header says which head it read and how it ended | W/7292/FINAL.md:171-173; now:25-28, now:226 |
| 7292 A2 | :599-603 | left with the hand: a clash between a kept branch's name and the name the landing tools derive | :174-176 |
| 7292 A3 | :605-609 | noted, as 7275's A4 | :177 |
| 7292 A4 | :611-615 | noted, as 7275's A5 | :178 |
| 7292 A5 | :617-621 | noted, as 7275's A6 | :179 |
| 7292 A6 | :623-627 | noted, as 7275's A3 | :180 |
| 7292 A7 | :629-633 | noted: the two generated lines another signing door read with the paragraph stand where that door left them | :181 |
| 7292 A8 | :635-639 | noted: that door says the date moves at the host's midnight and the engine will not run a package whose date has moved | :182 |

The lead's expectation held but for one word I chose: on 7292 A8 I wrote what that door says of the engine, rather than that a later signing reads a fresh dry, since that clause would say what a door that has not run will read (door 7214's B1 class).

### Their For root lists, and maker 7264's

- **Door 7275's** (its line 211, three items): a bullet at now:81-85, in the form of door 7250's. Item 1 (save and place): the records table names it (now:226). Item 2 (text alone, no count; the run in the hand's own landing tool; its cure the hand's): stated; this commit moves no byte of the unit for it. Item 3 (the date moves at the host's midnight; a moved main or a new founder file owes a fresh dry and screen, the message with the tool's paragraph included): stated; For root item 5 below.
- **Door 7292's** (its line 206, three items): a bullet at now:86-91. Item 1 (save and place; its name against the old comment): named at now:227, and the comment now states its rule. Item 2 (text alone, no count; its cure moves the head, so package, screen and signing are made again): this commit is that cure, in words alone. Item 3 (settle where 7275's report stands and the kept branch): the first done by now:226; the second the hand's (root records the branch deleted, DECISIONS 23:30 IST).
- The lead-in (now:61-64) adds that doors 7275 and 7292 each read maker 7264's head.
- **Maker 7264's report's For root list** is the hand's, not a door's: the comment gives makers' lists no bullet (now:61 speaks of items a door's report lists), so it gets none.

### The refusals, said plainly (now:25-29)

Added after 7264's sentence: signing doors 7275 and 7292 each read that maker's head, and each report ends REFUSED, on text alone: door 7275's on a paragraph of the hand's own landing tool, with no byte of the unit's tree in question, and door 7292's on a comment of this manifest, as that head held it, that named a signing door's round, with no byte of the unit's code or tests in question; then a later landing-prep maker made one more commit, which changes the manifest alone. Measures: each door's first line names tip `ab851b19a` and its last line is `REFUSED`; W/7275/FINAL.md:168 says the ground is text alone and no byte of the unit's tree is in question; W/7292/FINAL.md:167 says the ground is text alone and no byte of the unit's code or tests is in question. I used each door's own measure: 7292's ground is on a manifest comment, which is a byte of the unit's tree, so "the unit's tree" would be false of it. No refused sentence is named or quoted.

## THE SWEEP TABLE

Program: `scripts/universals_7296.py` over my manifest and the d1 texts (`evidence/universals.txt`): `MANIFEST sentences with a brief term: 61 | further sentences with no/neither/nor/nothing/not: 79`; texts: land-msg 51, banner 21, log 13. I read all of them. "7264's" marks a row I carried over and did not re-test. The last two columns are the one-more-signer test: (S) would the sentence be false if one more signing door read my head and its save stood in REC as `-r5-`; (R) would it be false if one more prep maker committed over mine.

### Each sentence I changed, and its neighbours

| location | words, as my head has them | population tested | falsifier | class | S | R |
|---|---|---|---|---|---|---|
| now:13-25 | as built; each commit made again; two exceptions; 7234's ending; 7239's, 7245's, 7264's commits; 7243 REFUSED; 7250 SAFE; #367 closed | unchanged words; W-3, 106 rows; `evidence/contains.txt` | none | TRUE, 7264's | holds | holds |
| now:25-28 | doors 7275 and 7292 each read that maker's head; each ends REFUSED, on text alone; 7275's on a paragraph of the hand's landing tool, no byte of the unit's tree in question; 7292's on a comment of this manifest as that head held it, naming a signing door's round, no byte of the unit's code or tests in question | first and last lines of both reports; :168 and :167 | none | TRUE | holds: it speaks of P | holds |
| now:28-29 | a later landing-prep maker then made one more commit, which changes the manifest alone | W-2 name-status | none | TRUE | holds | holds: it names no worker and does not say last |
| now:29-31 | doors 7212's and 7213's reports read the original head; ten of twelve paths; entry's bytes | W-2: ten paths MISMATCH 0; addition equal | none | TRUE | holds | holds |
| now:33-34 | the signing door: a banner door reading the PACKAGE line, its name's form, its text naming the final maker's save | unchanged words | none | TRUE, 7264's | holds | holds |
| now:35-36 | the `-rN-` rule: N counts signing doors that read a package, in order, that door included; the first holds none | REC's four banner saves in signing order fit; with a stand-in `-r5-` save, five of five fit (W-1 stale rows) | a signing door saved outside the rule | TRUE | **holds** | holds |
| now:36-37 | a precheck's save can hold the same `-rN-`; the vantage keeps them apart | 7234 `texts-r3` beside 7275 `banner-r3`; 7170 `precheck-r2` beside 7250 `banner-r2` | none | TRUE | holds | holds |
| now:38 | `signing_door` absent at dry, named before `run` | the dries | none | TRUE, 7264's | holds | holds |
| now:40-41 | the landing-prep maker whose commit is this branch's head, at the path `[records].final_maker` names | `rev-parse`; the table's path is mine | a later prep that leaves the path | TRUE | holds | holds once that prep sets the path, which it must |
| now:41-42 | saved after that commit; pinned at the dry | `at-dry`; DRY-STAMP's `final_maker` | none | TRUE, 7264's | holds | holds |
| now:42-45 | every save opens with one italic line … | 23 of 23 saves the table names, the draft of mine included: `head-form True` (`evidence/saves-draft.txt`) | a save written in another form | TRUE | holds if the next save keeps the form, as 7275's and 7292's did | holds |
| now:47-48 | the tag, vantage, `-rN-` for the unit's second and third rounds and their checks; `-r3-` for the texts-only precheck; a signing door's by the count above | 23 names | none | TRUE, 7264's | holds | holds |
| now:49-51 | `prep`, then `prep-rN` for each later prep with a commit, N counting them, that prep included | 7225, 7239, 7245, 7264, mine: `prep` to `prep-r5`; worker 7236 made no commit and has no save | a prep saved outside the rule | TRUE | holds | **holds** |
| now:52-53 | DOOR- and M-; a precheck saved as a door; the CI review's engine name outside the glob | `saves_7296.py`: `named outside the glob ['DOOR-CI-367-libration-door.md']`, `glob - rows []` | none | TRUE, 7264's | holds | holds |
| now:55-56 | the lane: no new run, no private reference, a passing guard | the 17 lane rows' carried forms under three copies: `lane NEW 0`, `lane priv 0`, `lane guard 0` | a further founder file: For root | TRUE today | holds | holds |
| now:56 | not_carried rows stay out, each with its own reason | 5 rows, 5 reasons | none | TRUE, 7264's | holds | holds |
| now:57 | kept back for what its bytes hold, never for its verdict | held: 7234, 7147, 7178, the review on a screen row, 7113 on a guard line; carried REFUSED now 7148, 7179, 7243, 7275, 7292; held SAFE 7178 | root's fuller weighing (7275 A4, 7292 A3) | TRUE | holds | holds |
| now:57-59 | the first prep's report after the unit's own; after it, prep and signing-door reports in the order of the heads they made or read, a prep's before its doors', doors in reading order | rows now:220-227 against heads T, `eeb75b6ea`, P0, P (W-1); with a stand-in row for a door that read my head appended, still in order (W-1 stale) | a row placed out of that order | TRUE | **holds** | holds: a later prep's report stands before its doors' and after P's |
| now:61-64 | no heading; whose lists stand here, 7275's and 7292's added | `## For root` at W/7275/FINAL.md:211 and W/7292/FINAL.md:206 | none | TRUE | holds | holds |
| now:64-66 | doors 7147, 7148, 7178, 7179; the CI review's bullet | unchanged | none | TRUE, 7264's | holds | holds |
| now:67-80 | doors 7212's, 7213's, 7243's, 7250's items | unchanged | none | TRUE, 7264's | holds | holds |
| now:81-85 | door 7275's three items | W/7275/FINAL.md:213-215 | none | TRUE | holds | holds |
| now:86-91 | door 7292's three items; the comment now states its rule; this commit the cure in words | W/7292/FINAL.md:208-210; now:35-37 | none | TRUE | holds | holds |
| now:92-102 | 7204's, 7234's and the CI review's bullets | unchanged | none | TRUE, 7264's | holds | holds |
| now:104-107 | the basis comment | unchanged | none | TRUE, 7264's | holds | holds |
| now:109-115 | sixteen older reports; the reports the texts count: lane, not_carried rows, final maker, signing door | unchanged; the doors count's 16 door reports = 12 carried + 4 held | none | TRUE | holds | holds |
| now:209 | the final maker's path | the save, at dry | none | TRUE | holds | **false: a later prep must set its own path** |
| now:211-227 | seventeen lane rows, pinned | `pins 17, pins equal 17` (e2) | none | TRUE | holds | holds |
| now:230-234 | the five held reasons | carried forms re-screened today: 7234 NEW 1, 2, 2; 7147 1, 0, 0; 7178 2, 1, 1; the review 1, 1, 1; 7113 guard `REFUSED (other class)` | a further founder file: For root | TRUE today | holds | holds |
| `merge_note` | each commit after the one that adds the manifest changes the manifest alone | T adds it; `eeb75b6ea`, P0, P and TIP each `M` that path alone | none | TRUE | holds | holds if the later commit changes the manifest alone |
| now:538-639 | doors 7275's and 7292's seventeen rows | each against its report, table above; field rule; cover line | none | TRUE | holds | holds |

**The one-more-signer column, over every sentence of the manifest's comments and hand fields**: every sentence holds if one more signing door reads my head and its save stands as `-r5-`. The sentences I did not change name past doors, rules or fixed bytes, and none names a door's round to come. If one more prep maker committed over mine, one hand field is falsified and must be touched by that prep: `[records].final_maker`'s path (now:209), with its row in the lane added by that prep's own placement. No comment sentence names my worker.

### A row for each of 7275's and 7292's A headings, B1s and For root items

| item | where | class |
|---|---|---|
| 7275 A1-A9 | a row each, now:539-591, above | noted (A1-A7), left with the hand (A8, A9) |
| 7275 B1 | the header, now:26-27, in fresh words as far as its heading; no row (a B heading is not a decision); the doors list quotes the heading | said plainly |
| 7275 For root 1-3 | now:81-85 | done, stated, stated |
| 7292 A1-A8 | a row each, now:593-639 | taken (A1), left with the hand (A2), noted (A3-A8) |
| 7292 B1 | cured at its root: now:34-37 states the rule and names no round; now:27-28 says what the ground was on | cured in words |
| 7292 For root 1-3 | now:86-91 | done, done, the hand's |

### Door 7292's section 2 rows on lines I moved

| its row | at my head | class |
|---|---|---|
| tip:13-27, true, silent on 7275 (its A1) | now:13-31, the two refusals added | TRUE |
| tip:29-33, false (its B1) | now:33-38, the rule; no round | TRUE |
| tip:37-40 | now:42-45, unchanged | TRUE |
| tip:42-48 | now:47-53, the prep rule | TRUE |
| tip:50-51 | now:55-56, the lane's measure re-run | TRUE today |
| tip:52 | now:57, re-tested over the new rows | TRUE |
| tip:92-98 | now:109-115, unchanged | TRUE |
| tip:194-214 | now:211-234, three lane rows added | TRUE today |
| tip:482-517 | now:502-537, unchanged; cover line | TRUE |

### Under the landing orders

Against (i) main `2f2f1ef9f` and (ii) that plus one register entry, stand-in `97a49861e`: `hand-typed fields read 95; absent from a text []` on each (`evidence/handfed-draft.txt`). All six READMEs `byte-identical`. My added sentences print alike in the two dries and each is true in both: none speaks of what main holds; each speaks of this branch, its saved reports, or a rule. Lines that differ, all generated: the base's sha at `land-msg.txt:21`, `45,` to `46,` and the landings list at `:31`, the reversal's number at `:136`, the same number and list in both banners, `log-entry.txt:2`, DRY-STAMP's base, package and digests.

**The main-state check,** `grep -nE '\b(main|landed|today|currently|now|already|next)\b'` over my manifest, 17 lines, each read (`evidence/mainstate-grep.txt`): now:68 a door's "now walked"; now:77, :79, :84 "main", each a door's rule that a move of main owes a fresh dry; now:87, :90, :597 "now", of the manifest's own words; now:232 "for now", of a hold; now:239, :240, :248 "now", of what the unit does; now:333 the Ceiling line at the doored head; now:363 "next", of a test method; now:399 a door's quotation; now:423, :459, :501 the manifest's own words. None asserts main's state since the base. tip:45's "next", of preps, is gone.

**What a moved main can falsify in the unit's added sentences** (the class of W/7156, W/7162, W/7160): of the 31 paths M0..M, the manifest names the register alone, as a merge row whose words hold either way. My added sentences name no file main moved.

**Refusal classes self-checked.** 7097, 7123, 7156, 7232: the table and the landing orders. 7134: the merge note re-tested. 7162: each comment row above. 7083's B1: `outside the law list 0`, `[]`, below. 7214's B1: no sentence names a door that has not run or says what one will read; the next signing door's save is given only by the rule. 7220's B1: each count above has its population. 7234's B2: now:81-91. 7243's B1 and 7275's B1 (a phrase a founder file holds): no run NEW (W-7), the bridged message included. The records door's G1: no sentence of mine describes the bridge paragraph's content beyond the doors' headings; the bridged message was screened and read by stand-in fields. 7292's B1 (a number the next signing falsifies): the one-more-signer column; W-1's stale rows. I read these classes by the names W/7264/BRIEF.md and W/7292/FINAL.md give them, and did not open their B1 sections.

## The witnesses, each on my real head

- **W-1** (`scripts/w1_7296.py`, `scripts/try_7296.sh`; `evidence/w1-instrument.txt`, `evidence/w1-rows.txt`). The instrument, `--textfile` over the manifest, same corpus, positions only: at P, each copy `{'PRIOR': 7} []`; at my head, each copy `{'PRIOR': 7} []`. Rows, labels only: `W-1 at ab851b19a: rows 14 GREEN 1 RED 13`; `W-1 at b097408f0: rows 14 GREEN 14 RED 0`. The one row green at P is the merge note, kept by design and labelled so. **Staleness witness**: REC's four banner names plus a stand-in `DOOR-GS1-EM2-banner-r5-9999.md` and one more lane row for it: `STALE at b097408f0 listing 5 banner saves: rows 5 TRUE 5 FALSE 0`; the same test over P's manifest `STALE at ab851b19a listing 5 banner saves: rows 5 TRUE 0 FALSE 5`, among them the row that tests a round tied to the door that reads this head (tip:31-32), so the test can fail.
- **W-2** (`scripts/w2_blobs_7296.py`, `evidence/w2.txt`; its printed `T` is P, which I passed as its T argument, and the capture's first line says so):
  - `name-status: ['M\ttools/landing/manifests/gs1-em2.toml'] exactly the manifest: True`
  - `BLOBS T..tip: rows 2047 MISMATCH 0; paths only at tip []; paths only at T []`
  - `walled subtrees equal 3 of 3`
  - `control: one wrong expected id: MISMATCH (rows 1)`
  - `TEN PATHS tip against Z: rows 10 MISMATCH 0`
  - `register: base's file a prefix at tip True B's a prefix at Z True addition equal True addition bytes 5119`
  - register blob at P and at my head: `4111efd7334953b7eff5f76acf2a4d2bda22fa94` both.
- **W-3** (`scripts/prove_7296.py`, a copy of prove_7292.py; full shas, `a1e36dc73d22985aa5580523bcfbcbe3deeed9d9` as T's parent, an ancestor of my head; `evidence/replay-proof.txt`): `REPLAY PROOF: rows 106 OK 106 MISMATCH 0`, its rows' first three columns equal to door 7292's capture by `diff` (0 lines). Control, one byte in `tripwire.py` on a stand-in ref (`scripts/control_7296.sh`, `evidence/replay-control.txt`): `REPLAY PROOF: rows 106 OK 103 MISMATCH 3`, `control prove rc=1`, `control ref deleted`.
- **W-4.** Field rule before the commit, on the working manifest (`evidence/fieldrule.txt`): `FIELD RULE PASS rows 63`; its control, one row given a carry word: `FIELD RULE REFUSED: [[decisions]] door 7292 A2 disposition says 'lane': a disposition or a reason may not assert a carry; the engine generates carry facts`. The committed manifest passes the same rule inside `check` (W-5). Cover (`evidence/cover.txt`): `scripts/coverage_7296.py` over the stand-in hand's saves, each door `missing [] extra []`, 7275 `ids 9 rows 9`, 7292 `ids 8 rows 8`, `ids in reports 96 ids in rows 96 rows 63`; `scripts/cover_7296.py` over the W reports, 7275 and 7292 added: `missing [] extra [] duplicated []`; its control, one id typed twice: `missing [(7292, 'A8')] extra [] duplicated [(7292, 'A7')]`.
- **W-5**, main's engine, my committed manifest, the stand-in hand holding every save (7234's, 7243's, 7245's, 7250's, 7264's, 7275's, 7292's, the review's and mine). **These lines are with a short draft standing in for this report, labelled as such;** this file's bytes move the pin, and COMPLETION.json holds the lines with the real save (`evidence/dries-draft.txt`):
  - `d1 check exit=0: CHECK: every pre-merge refusal passed for GS1-EM2 on main at 2f2f1ef9f; register entry 45 is next; nothing written`
  - `d1 dry exit=0: PACKAGE 1d9a865377c809af — the texts are in <S>/w2/w2-d1-out; the signing door's report must quote this line.`
  - `d2 check exit=0: CHECK: every pre-merge refusal passed for GS1-EM2 on main at 97a49861e; register entry 46 is next; nothing written`
  - `d2 dry exit=0: PACKAGE bab73b89c6220485 — the texts are in <S>/w2/w2-d2-out; the signing door's report must quote this line.`
  - The stand-in main `97a49861e`: one parent `2f2f1ef9f`, one path `exchange/CHECKER_CHANGES.md`, in the engine's `land:` subject form (`evidence/standin.txt`).
  - Door 7083's B1, each dry: `own-words rulings-file cites 43, outside the law list 0`, `named outside the list []`, `outside list []` (`evidence/b1-d1-draft.txt`, `evidence/b1-d2-draft.txt`).
  - Code PR, (i): `The code PR: its diff, measured as the CI door measures it, is 196,671 bytes, against the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it. The records lane: 17 reports in 2 part(s).` Part 1, 8 files, 350,720 bytes in the hand; part 2, 9 files (7213, 7243, 7250, 7275, 7292, 7225, 7239, 7245, 7264), 357,641 bytes in the hand; each under the threshold. The lane grew by 114,029 bytes.
  - What the texts print for 7234, 7243, 7250, 7275, 7292 and the review: above, under "What the texts print for them".
  - `carry.guard` over both dries' texts, the manifest and my message: `guard items 26 refusals []` (`evidence/guard-draft.txt`).
  - `evals/check_landing.py --base M0 --head <head>` (`evidence/check-landing.txt`): sealed set, append-only, digests and person-data each pass; `check_landing: ✗ REFUSED — check(s) 3`, trailers, `19 commit(s)`: the KNOWN-ROOT refusal on a maker's head, and no other check refused.
- **W-6** (`push_scan.py`), before my head went to any stand-in (`evidence/a3-scan.txt`), its exit read alone: `push set 2f2f1ef9f..b097408f0: 120 objects {'commit': 19, 'tree': 73, 'blob': 28}; commits 19`, `walled paths: 0`, `hits by class: {'person-data:email': 19}`, `scan exit=0`. `a3class` (`evidence/a3-class.txt`), 19 rows, each: `email hits 1; without its Co-Authored-By lines 0; Co-Authored-By lines 1; every such address in the engine's trailer set True`. I wrote only to my two stand-ins and my merged clone.
- **W-7, the screens, on 23 founder files.** `ls W/6319/FOUNDER* | wc -l` read 23 before my first screen, the newest A52's, modified 2026-11-05 14:48:06 IST (`evidence/founder-count-start.txt`); the read after my last screen is in `evidence/founder-count-end.txt` and COMPLETION.json.
  - **`--textfile`,** both dries' texts and the manifest under three copies (`evidence/screens-draft.txt`): `done 18:45:48Z rows 57 rows-with-NEW 0`; every row exit 0, its classes empty or PRIOR (the manifest `{'PRIOR': 7}`, each land message `{'PRIOR': 8}`, the log entry `{'PRIOR': 4}`, each banner form 3 or 5, the READMEs 1 or 3, DRY-STAMP `{}`), and private lines 0 on all 57. My message, each copy, before the commit: `{} []`.
  - **The bridged message** (`scripts/bridged_7296.py`, a copy of door 7292's, which takes the `disclosure` expression out of `W/6319/tools/bridge_a44.py` by `ast`; that file's sha256 read `27b94fe59ce5eeda60b54622f03ec8246908efbcfba6e46b9fc92449d6b3468c`, door 7290's; stand-in fields: my merged tree `1e55b5830b36`, a zero digest; `evidence/bridged.txt`: `disclosure chars 803 sentences 8 bridged lines 142 trailer lines 3 paragraph at line 138`, for each dry). Under the three copies (`scripts/bridgedscreen_7296.sh`, `evidence/screens-bridged.txt`): each dry's bridged message `{'PRIOR': 8} []`; its paragraph alone `{} []`. The tool was never run.
  - **Range M0..head under each copy** (`evidence/screens-range.txt`), each: `FAILING HITS: 66 | by class: {'BRANCH-MESSAGE': 5, 'NEW': 1, 'PRIOR': 60} | T1 5 T2 61 | messages 19`, then `after:  {'BRANCH-MESSAGE': 5, 'PRIOR': 60, 'SEALED': 1} | rows 66 | NEW 0 | rows re-classed 1`. Against W/7264's rows (`scripts/rangecmp_7296.py`, `evidence/range-compare.txt`): outside the manifest `mine-only [] 7264-only []` for each copy; the one NEW is `packages/spine/intake/tripwire.py:188`, re-classed SEALED, unchanged; the manifest's rows are 7264's seven PRIOR rows moved (now:97, :150, :231, :234, :241, :252, :254), none mine-only. My commit message has no row.
  - **The lead,** `r241_lead.py` copied with only M set (byte-equal to W/7264's copy), run from `screen/`, its pickle deleted unread: `T1 lines 351 T2 added non-empty lines 2561`, `rulings files 19 founder files 23`, `FAILING HITS: 72` (W/7264 read 72; the lead lists hits unclassed). Its manifest rows sit 17 to 20 lines on from 7264's, with three more, at now:225-227, the new lane rows' paths; the instrument classes none of those NEW. `ls` of `screen/` prints 0.
  - **Carried forms** (`evidence/e2-draft.txt`), the whole table below.
- **W-8**, this report's saved form under the three copies and main's guard, by `scripts/selfscreen_7296.sh` (`evidence/selfscreen.txt`; COMPLETION.json holds the read of the final save): no NEW, guard passes, no home path, no path into a temporary folder; no line shaped as a digest claim; no bold B heading.
- **W-9** at my head, serially, worker 7296, `PYTHONDONTWRITEBYTECODE=1`, W/6406/venv312 (`runs/`), the runner polling the marker and the oracle before and during each; GATE-ACTIVE absent and the oracle count 0 before the start (test-agent count 6):
  - `test_pii`: `Ran 18 tests in 108.111s`, `OK`.
  - `test_fictional_register`: `Ran 13 tests in 60.852s`, `OK`.
  - `python3 -I -B tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, rc 0.
  - `test_landing_engine`: not owed. `grep -c gs1-em2` on main's module prints `0`, and its `:779` opens the units it names (`staging-1`) only (`runs/w9-extra.txt`).
  - `git diff --name-status --diff-filter=A M0 <head>`: `A	tools/landing/manifests/gs1-em2.toml` alone: no Python test module is added.
  - `docker ps -a` names holding my number: `0`.

### The carried-form table (`evidence/e2-draft.txt`, `M-GS1-EM2-prep-r5-7296-report.md` the short draft; 23 founder files)

| save | bytes | sha256 (16) | read as | source equal | subs | NEW shipped | NEW base-set | NEW M-set | PRIOR | E2-P | guard | last | placed | pin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `DOOR-GS1-EM2-banner-7243.md` | 32,339 | 20ad3faa7f063bd6 | door 7243, first | True | 0 | 0 | 0 | 0 | 8 | 0 | passes | REFUSED | lane | equal |
| `DOOR-GS1-EM2-banner-r2-7250.md` | 31,018 | 5db73c3886337169 | door 7250, 2 | True | 0 | 0 | 0 | 0 | 9 | 0 | passes | SAFE | lane | equal |
| `DOOR-GS1-EM2-banner-r3-7275.md` | 36,402 | 68abde2b2875aa5c | door 7275, 3 | True | 0 | 0 | 0 | 0 | 10 | 0 | passes | REFUSED | lane | equal |
| `DOOR-GS1-EM2-banner-r4-7292.md` | 34,213 | 7e73777d22fbb6e2 | door 7292, 4 | True | 0 | 0 | 0 | 0 | 6 | 0 | passes | REFUSED | lane | equal |
| `DOOR-GS1-EM2-bypass-7148.md` | 64,915 | 8a521f8960f2a3d0 | door 7148, first | True | 0 | 0 | 0 | 0 | 20 | 0 | passes | REFUSED | lane | equal |
| `DOOR-GS1-EM2-bypass-r2-7179.md` | 44,896 | e4a8ebb433faac35 | door 7179, 2 | True | 0 | 0 | 0 | 0 | 12 | 0 | passes | REFUSED | lane | equal |
| `DOOR-GS1-EM2-bypass-r3-7213.md` | 43,952 | 98d27bcf3a54e8fb | door 7213, 3 | True | 0 | 0 | 0 | 0 | 9 | 0 | passes | SAFE | lane | equal |
| `DOOR-GS1-EM2-ordinary-7147.md` | 33,817 | fa5575e96012d81d | door 7147, first | True | 0 | 1 | 0 | 0 | 7 | 0 | passes | REFUSED | not_carried | - |
| `DOOR-GS1-EM2-ordinary-r2-7178.md` | 31,804 | c2d799369beaba7d | door 7178, 2 | True | 0 | 2 | 1 | 1 | 14 | 0 | passes | SAFE | not_carried | - |
| `DOOR-GS1-EM2-ordinary-r3-7212.md` | 44,329 | 8dbc7f730c00f9ff | door 7212, 3 | True | 0 | 0 | 0 | 0 | 11 | 0 | passes | SAFE | lane | equal |
| `DOOR-GS1-EM2-precheck-7139.md` | 39,452 | fe6137b8909ebfb7 | door 7139, first | True | 0 | 0 | 0 | 0 | 16 | 0 | passes | SAFE | lane | equal |
| `DOOR-GS1-EM2-precheck-r2-7170.md` | 31,715 | f5ca9de48661b0e1 | door 7170, 2 | True | 0 | 0 | 0 | 0 | 8 | 0 | passes | SAFE | lane | equal |
| `DOOR-GS1-EM2-precheck-r3-7204.md` | 54,105 | 6f90892a71b1a2ec | door 7204, 3 | True | 0 | 0 | 0 | 0 | 16 | 0 | passes | SAFE | lane | equal |
| `DOOR-GS1-EM2-texts-r3-7234.md` | 29,784 | cc8fc3afba993a14 | door 7234, 3 | True | 0 | 1 | 2 | 2 | 8 | 0 | passes | REFUSED | not_carried | - |
| `M-GS1-EM2-7113-report.md` | 34,933 | 3f675a61b6613ed6 | maker 7113, first | True | 3 | 0 | 0 | 0 | 13 | 0 | REFUSED (other class) | other | not_carried | - |
| `M-GS1-EM2-prep-7225-report.md` | 59,418 | d66d4093436aa1eb | maker 7225, first | True | 0 | 0 | 0 | 0 | 16 | 0 | passes | COMPLETE | lane | equal |
| `M-GS1-EM2-prep-r2-7239-report.md` | 39,426 | 396ab09e98d2611d | maker 7239, 2 | True | 0 | 0 | 0 | 0 | 12 | 0 | passes | COMPLETE | lane | equal |
| `M-GS1-EM2-prep-r3-7245-report.md` | 37,459 | aeb79cc5a7324757 | maker 7245, 3 | True | 0 | 0 | 0 | 0 | 9 | 0 | passes | COMPLETE | lane | equal |
| `M-GS1-EM2-prep-r4-7264-report.md` | 43,414 | 44926a58e31200d6 | maker 7264, 4 | True | 0 | 0 | 0 | 0 | 12 | 0 | passes | COMPLETE | lane | equal |
| `M-GS1-EM2-prep-r5-7296-report.md` | 244 | cca3da3a03a31d59 | maker 7296, 5 | False | 0 | 0 | 0 | 0 | 0 | 0 | passes | COMPLETE | final maker | - |
| `M-GS1-EM2-r2-7157-report.md` | 31,296 | 875a53c3a82cb831 | maker 7157, 2 | True | 0 | 0 | 0 | 0 | 14 | 0 | passes | other | lane | equal |
| `M-GS1-EM2-r3-7187-report.md` | 40,012 | 5d18a81fb3511bcc | maker 7187, 3 | True | 0 | 0 | 0 | 0 | 10 | 0 | passes | other | lane | equal |
| `DOOR-CI-367-libration-door.md` | 14,294 | 219bb23f79d2c403 | door None, first | True | 0 | 1 | 1 | 1 | 15 | 0 | passes | other | not_carried | - |

`saves 23 {'lane NEW': 0, 'lane priv': 0, 'lane guard': 0, 'pins': 17, 'pins equal': 17, 'source equal': 22}`. The NEW rows stand in the held saves only: 7147's and 7178's against a founder file, 7234's against a founder file and a rulings file, the review's against a rulings file (names by class only). My own save's row is the short stand-in, so `source equal` is False there; COMPLETION.json holds the row with the real save.

## The saves root copies into REC

Under `exchange/session-2026-10-11-claude/`:

| file | bytes | sha256 |
|---|---|---|
| `saves/M-GS1-EM2-prep-r5-7296-report.md` | in COMPLETION.json | in COMPLETION.json |

7264's, 7275's and 7292's saves already stand in H's REC, and their pins read equal. REC does not hold my save yet; the engine reads the path, so it must stand there before any dry.

## For root

1. **The next signing door's save is `DOOR-GS1-EM2-banner-r5-NNNN.md`**, by the rule at now:35-36; `signing_door` is named before `run`.
2. **Sentences outside the manifest I read as false.** Maker 7264's carried report (now a lane row) says at its For root item 6 that the next signing door's save holds `-r3-`: two signing doors then read its head, holding `-r3-` and `-r4-`, so that forward sentence is false of the record; it is a pinned save and stays as saved. Door 7292's carried B1 heading says a sentence lands false in main's tree: true of P, and this commit removes the sentence, so a reader of main finds the heading describing a manifest line that no longer exists, which the header's new sentence (now:27-28) explains. Door 7275's For root item 1 says the manifest expects `-r3-`: true of P. The CI review's A2 (the generated log entry's sentence on cited rulings), reported by 7264, stands as it reported it.
3. **KEEP-BRANCH.** My words name no commit by id. The texts and carried reports name `a1e36dc73`, `4a3b01925`, `eeb75b6ea`, `ce14a0a75`, `ab851b19a` and, once pushed, `b097408f0`, with the replay's other commits, held only on `claude/gs1-prep-7225`; the fourteen originals, `a882f4ac7`, `adfd12f64` and `803bcceb8` among them, only on `claude/gs1-em2-recut-7113`. **L (`54a806cb5`) is now named by carried texts**: 7264's carried form twice, 7275's three times, 7292's five times (and the held review three times), and `git for-each-ref --contains` finds it on #367's pull ref alone (`refs/pull/367/head`), since root deleted the branch. That ref stays while the pull request exists; nothing here deletes or makes it.
4. **Counts on a live corpus.** now:55-56 over the seventeen lane rows, and now:232 and now:233 with exact counts, each read on 23 founder files. A founder file that repeats a run of a lane report, or of 7147's or 7178's, makes a sentence false with no byte of the unit moving; 7234's held row now also reads NEW against a rulings file on main (`RULINGS_2026-10-29.md`), and its reason (a floor) still holds. Root's rule to re-screen after any founder file catches each.
5. **A later landing must re-measure at this slot:** `check` and `dry` on the main of that day; the date in the texts (my draft dries stamp 2026-11-09; the host's midnight, IST, passed at 18:30Z during this unit, so any dry after it carries 2026-11-10); the screens on the corpus of that day, the bridged message by the installed tool's template included; my save must stand in REC before any dry; part 2 now holds 357,641 bytes against 400,000, so a further door report there may pass the threshold and split a part; L's ref, above.
6. **Where my method chose:** all three reports in the lane, by their measures; one row per id, as 7250's rows stand; on 7292 A8, the door's own words on the engine rather than what a later signing reads; the header names 7292's ground by its own measure (code or tests), not by "the unit's tree", since its ground was a manifest comment.

## Gate waits

GATE-ACTIVE was absent at each of my reads, and the runner polled it and the oracle during each module; `evidence/gate-waits.txt` was never written. **Total wait 0 s, deadline not extended.**

## What I did not do, and what I could not establish

- That a signing door reads these words as I do; none has read them.
- CI's result, or the modules on Linux: the macOS 3.12 venv only, as the method note says.
- That no close paraphrase of a ruling stands in my words: the screens see what they see.
- That no other head stacks on P in clones I cannot read.
- The bridged paragraph's real fields at a gate: I used my merged tree and a zero digest as stand-ins, as door 7292 did; I made no red control for the bridged screen, since the template file the doors used as one is not among my admitted sources. The held saves' NEW rows show the same copies return NEW on today's corpus.
- 7264's sweep rows marked as its own: read, not re-run.
- I ran no test beyond the two modules, as the brief orders. No code byte changes, so W-1 holds the doctrine's first-red order.

## Slips

1. I read `exchange/THE_HANDOFF.md` §8 (on main, through my clone) after my first commands and my commit, not before them as the standing instruction asks; I read it before writing this report.
2. My first placement run of `e2_7296.py` over P's manifest ran its three copies one after another and was slow under host load (97-131); I stopped it by its PID (`kill` of my own process), having measured the three new saves by `scripts/try_7296.sh` on their carried forms instead (each `{'PRIOR': N} []` under the three copies, E2-P 0, guard passes), then changed e2 to run the three copies side by side; the table above is that changed script's.
3. My first edits left two comment lines over-long (the final-maker and prep sentences joined onto their next lines); I re-applied the edits from P with the wrap fixed, before any commit.
4. `coverage.py`, copied from 7292, would have sat on the module runner's path under a module's name; I renamed it `coverage_7296.py` before the runs.
5. My two launches with `nohup … &` used the shell's `&`, as the brief directs for long runs.
6. Words on my terminal: the manifest at P whole, W/7264/FINAL.md, W/7264/BRIEF.md, W/7275/FINAL.md and W/7292/FINAL.md whole, the DECISIONS entries named, Q-012 §1, Q-007 §1.1, NOTES, the ruling-241 rule, and the landing message's doors section (the B headings of 7148, 7179, 7243, 7275 and 7292 among them). None is copied here beyond the engine lines quoted as results.
7. My clone holds main's whole tree, walled names included. I opened none. W-2 compares those names by subtree.

## Revert

The branch lives in `<F>/clone` and my stand-ins. To drop my work: `git -C <F>/clone checkout -B claude/gs1-prep-7225 ab851b19a`, or delete `<F>`; P, Z and L stand on origin untouched. After a landing, the reviewed reversal the entry describes applies.

## Commands, with their result lines

Each is quoted where it is used above, with its script under `scripts/` and its capture under `evidence/`. `scripts/SOURCES.txt` records every copied script's source sha256 and its changed-line count (`scripts/repoint_7296.py` made the copies by named replacements, then by hand: e2, one, completion, index, modules, screens, run1, control, cover, prove, rangecmp, saves, merged); written new: `edits_7296.py`, `w1_7296.py`, `bridgedscreen_7296.sh`.

COMPLETE
