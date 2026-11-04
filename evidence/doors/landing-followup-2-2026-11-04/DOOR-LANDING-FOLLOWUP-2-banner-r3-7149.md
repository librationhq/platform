*Saved verbatim from the report of door 7149 on LANDING-FOLLOWUP-2; nothing below this line is added or removed.*

#7149 — DOOR (banner, the signing door, round 3): LANDING-FOLLOWUP-2's third dry package on main ea6cf2656, tip e4e718aea — SAFE

PACKAGE 463e69cb23076772

Worker 7149, a door of the banner vantage, in stream L under root 6319. I made no part of engine-followup-2 or of its landing preps, and judged no earlier round of it. The final maker's report, the claim I read whole, is `M-LANDING-FOLLOWUP-2-prep-r4-7125-report.md` (26,128 bytes as saved, sha256 16 hex `b9837c7ab235678d`, the DRY-STAMP's `final_maker`). I also read doors 7097's and 7123's reports and Q-007-SUBSTITUTE-1 whole. Of the other model doors I read only the blocking sections of 7030, 7059 and 7083 and the advisory headings of 7055, 7066 and 7088, to sweep their classes (section 10), and none of their briefs. I checked the brief's sha256 with `shasum -a 256` before reading it, and it printed the value I was given. My start file records 2026-11-03T23:38:24Z, so my mandatory stop is 2026-11-04T02:08:24Z. Every time below is UTC from the system clock unless it says IST.

**Verdict in one line.** My own dry reproduced the PACKAGE digest, the DRY-STAMP and all twelve output files byte for byte. The replay re-derives with 0 mismatches. Door 7097's refused row and door 7123's refused sentences are gone at their class: on the real main ea6cf2656 the merge paragraph has the digest maker 7125 measured on its two stand-ins, and no hand-fed sentence asserts main's state since the base. The B1 measure is green, all 20 saves equal their sources, the 15 pins hold, no text, manifest row or commit message screens NEW, the guard passes everywhere, and origin holds the original commits. I hold seven advisories and no blocking finding. Verdict: SAFE.

Notation. `<H>` is the hand's checkout, `<E>` root's ceremony folder for this unit, `<W>` the reviews folder and `<S>` my scratch folder, each named in words only. I read `<H>` and `<E>` and wrote in neither. My scripts and captures are copied to `scripts/` and `evidence/` beside this report in `<W>`. For engine runs I made a fresh clone of main in `<S>` (`git clone -q --reference <the hand's common object store> --branch main --single-branch` from origin, `clone=0`), then fetched the prep branches and the unit's two branches into remote-tracking refs (`fetch=0`). I ran each engine from its own folder with `PYTHONDONTWRITEBYTECODE=1 python3 -B -m tools.landing`, `--hand <H>`, `--tip e4e718aea07e624b78d3125c32d55591e6729b5c`, and the manifest copied from the tip's blob under its committed name into `<S>`.

## 0. The package is root's

| item | command, then result |
|---|---|
| tips on origin | `git ls-remote https://github.com/librationhq/platform.git` at my start and again at each time under section 12: `claude/efu2-prep-7125` at `e4e718aea07e624b78d3125c32d55591e6729b5c`, `main` at `ea6cf2656021fcec4f40478bf9750deb8cd0d623` |
| my clone | `git rev-parse HEAD` gives `ea6cf2656…`; `git status --porcelain \| wc -l` gives `0` after each engine run |
| the commits | `git rev-list --count 39432d8cf..e4e718aea` gives `25`, with `--merges` `0`; `git merge-base ea6cf2656 e4e718aea` gives `39432d8cf3698e2c5c53c455cf8a6389da70b460` |
| the manifest copy | `git show` of the tip's blob, then `cmp` against `<E>/landing-followup-2.toml`: `cmp=0` |
| my `check`, main's engine | exit 0: `CHECK: every pre-merge refusal passed for LANDING-FOLLOWUP-2 on main at ea6cf2656; register entry 43 is next; nothing written` |
| my `dry`, main's engine | exit 0, the PACKAGE id above; 110 banner lines plus 1 blank at fix_plan.md line 19; the entry after the log's line 1759 (`wc -l` of main's log gives 1759); the code PR 177,132 bytes; 15 reports in 2 parts |
| against root's | `cmp -s` of my twelve output files against `<E>/out`: twelve `same` lines (the ten texts, DRY-STAMP.json and `dry/land-msg.txt`) |

Because my dry reproduced root's texts byte for byte, every generated figure is the engine's own measure on main's tree. Where I re-derived a figure by another route, I say so.

**The base.** Under Q-007 §1.1 item 6: I read every hand-fed sentence against main `ea6cf2656`, the main I dried on. It holds EM-1-J6 (#354) and WEB-CURE (#358) past the unit's base.

## 1. The replay (mandate 1)

`replay_7149.py`, plumbing only, against my clone (`evidence/replay.txt`):
- `git diff --name-only --no-renames 7390939a7 9910c3296` names 7 paths. For each of the 6 other than the register, the blob at `f42c4f037` equals `9910c3296`'s: `R==U True` six times.
- The register: `register B prefix of U True`; `register RT == B0 + (U - B) True addition bytes 9686`.
- Every other path equals `39432d8cf`'s: `paths B0..RT outside unit paths []`.
- The four later commits, each with the previous as its parent: `882bc4db4` `A` the manifest; `95f73e716`, `642123fc9` and `e4e718aea` each `M` the manifest; nothing else.
- Final line: `RESULT mismatches 0 []`. Root's ruling that the replay owes no new code doors holds on this proof.
- Pairs of the 21 originals with the 21 re-made commits (`evidence/pairs.txt`): `21 21`; `register-touching 6 messages same 10 appended 11 bad []`. Each of the 11 appended messages gains exactly a Co-Authored-By and a Claude-Session line, and each of the 10 others already holds those two lines together, as the header comment says. The first re-made commit's parent is `39432d8cf`.
- Main since the base: `git diff --name-only --no-renames 39432d8cf ea6cf2656` names 66 paths, the unit 8, and `comm -12` prints only `exchange/CHECKER_CHANGES.md`, which is no engine path. Under `tools/landing/` main added three manifests of other units (`em-1-j6.toml`, `rulings-record-a42.toml`, `web-cure.toml`) and no engine file; `git diff --stat 95510fb1c ea6cf2656 -- tools/landing` lists the first and last of those alone.

## 2. Each generated text against the record and the tree (mandate 2)

- **What changes** (land-msg.txt:19, the banner, the log entry). `git diff --numstat --no-renames 39432d8cf e4e718aea` gives the eight rows the text lists; I summed them to +1,181 −27. Per commit over the 25: `Co-Authored-By: Claude Opus 5.5` occurs once in 14 and twice in 11, and `landing-basis` occurs in none.
- **The witnesses.** An AST count of the tip's module gives `test methods 125`. The diff adds 8 `def test_` lines, removes 0, and adds no `skip` or `expectedFailure` line. Its two removed lines are fixture text, neither a test method. All 13 test names the entry gives in backticks and all 5 the manifest gives exist once at the tip. The catalogue map names each of the 8 new ones (`map=1` eight times).
- **The numbers** (land-msg.txt:28, the banner).
  - Register. Main's file starts with the base's file (`True`). It holds 6 landing notes, 37 to 42, the last at line 3195. `git log` subjects give `(#354)` for EM-1-J6 at `fe53f429b` and `(#358)` for WEB-CURE at `ea6cf2656`. The list's earlier members equal the web cure's own landed message.
  - Migrations. `git diff --name-only 39432d8cf ea6cf2656 -- db/` is empty, and `0133_native_refusal_reaches_triage.sql` was added by `029dfb7f1` (#347). `packages/spine/tests/test_migrations.py` holds the anchors at `:1969` (112) and `:1975` (64).
  - Sealed set and stranger sources. `tools/stranger_sources.json` binds `stranger files 14`, `overlap set()`. `tools/session.py`'s `SEALED` holds 12 names, `overlap set()`. Main changed the stranger file since the base and the unit did not.
- **The merge** (land-msg.txt:21-26, the banner). Seven files at the tip's blob and one resolved: true by the path lists above. land-msg.txt:23 is true by `merge.py:43-79` and by my computation of the merged file (section 4). The hand's paragraph is under section 10.
- **The law list** (land-msg.txt:30-41). I printed the first 14 characters of each cited line on main, and each opens with its marker: `## 64 · ` at RULINGS_2026-09-24.md:78; `**278 — `, `**279 — `, `**286 — `, `**287 — `, `**290 — ` at RULINGS_2026-10-14.md lines 7, 9, 31, 33, 43; `## 320 · ` at RULINGS_2026-10-29.md:57; `## 13. ` at RULINGS_2026-09-12.md:262; `## 123 · ` at RULINGS_2026-09-30.md:15; rules 36 and 38 at STANDING_AUTHORITY.md:143 and :158. None of those six files changed between `95510fb1c` and `ea6cf2656` (`git diff --stat … | wc -l` gives `0`). I did not re-read each ruling's body against its gloss; doors 7097 and 7123 did, and those files have not moved.
- **Door 7083's B1 measure** (`b1_7149.py`, door 7123's copy with only its temp folder re-pointed; main's `PATH_LINE`, `QUOTED`, `RULING_REF`; the wrapped banner also read joined; `evidence/b1.txt`): `B1 out: own-words rulings-file cites 33, outside the law list 0`; `law-list rulings [13, 64, 123, 278, 279, 286, 287, 290, 320]; rulings the texts name [13, 64, 123, 278, 279, 286, 287, 290, 320]; named outside the list []`; `outside list []`. So the log entry's sentence that the message lists every ruling its own words cite holds.
- **The doors** (land-msg.txt:43-52). 9 carried of 12: eight lane doors (7018, 7019, 7041, 7042, 7068, 7069, 7097, 7123) plus the signing door; the three others are the held prechecks 7016, 7035, 7058. 4 end REFUSED (7018, 7041, 7097, 7123) and 5 SAFE, the signing door's placeholder included. `heads_7149.py`: each quoted opening heading equals the report's first non-empty line after the save header, or its first 240 characters where it is longer (`heading ok True` eight times); each verdict equals the report's last line; each quoted refusal heading is verbatim in its report (`True` eight times).
- **The records** (land-msg.txt:54, the log entry, the READMEs). Code lane 4 files. Records lane 15 reports (8 door, 7 maker) of 19 other saves: 15 lane rows plus 4 held. From the saves table, part 1's 7 files sum to 377,739 bytes and part 2's 8 to 377,477, each under 400,000. No save carries a home-path substitution (`subs 0` twenty times), so carried bytes equal saved bytes (`carried==saved True` twenty times). `readme_rows_7123.py` over `<E>/out`: `rows 16 bad 0`; the seventeenth row is the signing door's placeholder.
- **The advisories list** (land-msg.txt:56-126). 70 rows: 57 quote headings and 13 name ids only (`rows quoting 57 rows ids only 13 not verbatim []`). I read the three held prechecks' A headings against the 13 rows, and the rows hold. I read the rows on doors 7097 and 7123 against those reports and the manifest's diffs:
  - 7097's A1 and A4, "the third prep": `642123fc9`'s manifest changes those two bullets.
  - 7097's A7: `checks.py` refuses a named signing door's report that does not end SAFE.
  - 7123's A2: its report says the figure changes no disposition.
  - 7123's A5: 7078's save has the universal in its heading and states the register's exception in its body.
  - 7123's A6, "the fourth prep": `e4e718aea`'s diff changes the merge paragraph.
  - Map line 281 holds what the rows on 7019's A8 and 7042's A3 cite.
- **What does not change** (land-msg.txt:128). `manifest.py` and `merge.py` are outside the unit's 8 paths; `checks.py` changes in one hunk inside `inputs`, adding refusals only.
- **Labels.** Each byte figure is called bytes, each line figure lines, and the numstat figure names its command. The wrapped banner read with its `> ` prefixes removed equals banner.txt word for word but for two numerals the wrap spells out (A7).
- **The manifest's comments**, which land with it, each compared with what the repository and the ledger hold:
  - :7-8 true: the first follow-up landed as one squashed commit, `9a23214bf`.
  - :9-12 true by section 1.
  - :13-15 true by the prep commits and DECISIONS, with one reading (A2).
  - :17-20 true: `landing-engine.toml:135` globs `*ENGINE*`, `landing-followup-1.toml:103` globs `*-LANDING-FOLLOWUP-1-*`, and no glob on main matches this unit's names.
  - :22-25 and :27-28 true of this head.
  - :28-31 true of all 20 saves.
  - :33-38 true: the lane order at the tip is the one they state, and the ledger holds no door on 7078's package.
  - :40-43 true by section 10.
  - :54-55 the same comment as the first follow-up's manifest, true of the 8 paths.

## 3. The manifest's typed fields (mandate 3)

- **`[unit].rulings = "64 278 279 286 287 320"`** with six `[[basis.cites]]` rows; 320 at `exchange/RULINGS_2026-10-29.md:57`, `## 320 · ` on main. My `check` passed rule 36's pass. The subject ends `(rulings 64 278 279 286 287 320)`.
- **`[basis]`**: founder 2026-09-24, ruling 64 at `exchange/RULINGS_2026-09-24.md:78`. The statement is unchanged from the rounds doors 7097 and 7123 read, and this unit is the kind of change that ruling governs. `co_author` is the commits' model. The session link equals the web cure's landed trailer and 7125's trailer (see Could not verify).
- **`[[decisions]]`** (`evidence/cover.txt`): `rows 70 ids in rows 98 ids in reports 98`, `missing [] extra [] dup rows [] dup report []`, over every bold A or R heading in the eleven door saves (7016 12, 7018 11, 7019 9, 7035 10, 7041 11, 7042 9, 7058 7, 7068 10, 7069 6, 7097 7, 7123 6).
- **Placement and population.** `grep -n -i 'engine-followup-2\|efu2\|landing-followup-2' <W>/STREAMS/L/LEDGER.md` prints 23 rows: 7015, 7016, 7018, 7019, 7022, 7029, 7035, 7041, 7042, 7045, 7046, 7050, 7058, 7068, 7069, 7078, 7079, 7091, 7097, 7101, 7123, 7125 and this unit. 7079 is A26's narrowed gate, another unit, by its own row. 7046's folder holds `STOPPED-BY-ROOT`. That leaves 20 reports. REC holds exactly 20 names matching the glob (`glob 20 named 20 unnamed [] absent []`).
  - Lane 15: 7015, 7018, 7019, 7022, 7029, 7041, 7042, 7050, 7068, 7069, 7078, 7091, 7097, 7101, 7123, in that order, as the header comment says.
  - Not carried 4: 7016, 7035 and 7058 (leading-tilde paths: my pattern counts 4, 12 and 9) and 7045 (`NEW 2`, its lines 85 and 86, length 24 each, one corpus file each, `exchange/PRESUMED_RULINGS.md`, under the M-set copy; `NEW 2` under the shipped copy too). Each `why` is true by count, and the engine's `redact` replaces only the home path and its dash spelling.
  - Final maker: 7125, `at-dry`, admitted with `tip = "self"`.

## 4. The register entry (mandate 4)

The unit's addition is 15 lines, 9,686 bytes, after main's line 3195, its heading `## 40 (provisional, engine-followup-2) · 2026-11-01 — …`.
- The italic note's three sentences, against the merged tree:
  - (1) Entered by the maker on the unit's own branch: the entry's bytes are the original makers', unchanged by any prep (section 1).
  - (2) The number is provisional and the landing generates it: `register entry 43 is next`, and `merge.py:74-75` appends the generated note after the entry.
  - (3) Ruling 320 is cited from main once the record numbering it has landed, before this unit: `## 320 · ` heads RULINGS_2026-10-29.md:57 on main, landed by #352 (`ead2fdcb2`), an ancestor of main.
  - All three are true.
- The number 43: `highest note 42 count notes 6`, with 41 taken by EM-1-J6 and 42 by the web cure. The addition's one `## ` heading stands once in main's file plus the addition (`heads 1 [1]`). The generated note, computed with `merge.py`'s own expression, reads that the entry from the heading `40 (provisional, engine-followup-2) · 2026-11-01` lands as entry 43; the quoted heading equals land-msg.txt:28's and the banner's. In a throwaway shared clone, the engine's merge command prints `CONFLICT (content): Merge conflict in exchange/CHECKER_CHANGES.md`, exit 1, one conflict hunk, and 7 other paths staged.
- The body's other sentences describe the engine at the tip, which equals the doored head path for path. I read them against the unit's whole engine diff and the tip's carry.py. `write.append_entry`'s guard, `carry.saved_form`, `carry.marker_shapes`, `carry.report`'s comparison, `carry.lanes`' ruling-320 call and `checks.inputs`' two refusals match. Each of `substitution_sentence`'s four sites stands beside `redaction_sentence` (texts.py:525, 647-648, 699, 719). `saves_clause` stands at the three sites the entry names. The carry diff touches no line of `guard`. The three loose clauses earlier doors weighed stay advisory (A3).

## 5. The engine changes (mandate 5)

I ran `check` and `dry` again with the tip's `tools/landing` (extracted by `git archive e4e718aea tools/landing` into `<S>`, run from there, the import path confirmed by printing `tools.landing.__file__`) against the same clone, manifest and hand: `check` exit 0 with the same CHECK line; `dry` exit 0, `PACKAGE 712c74a7fb052f39`, the code PR 177,461 bytes (329 more), every other summary figure equal. `diff -rq` of the two output folders, then a word diff (`evidence/wdiff.txt`), gives every difference:
- `land-msg.txt` and `dry/land-msg.txt` line 54, and `log-entry.txt` line 6: one inserted sentence, `No carried report is a save with withheld spans.`
- Each of the six READMEs: the table head's `original sha256, if redacted` becomes `the hand's file's sha256, if `<HOME>` was written`, two columns are added (`spans withheld, if a save` and `the writer's report's sha256, if a save`), each row gains `— | —`, and the rule paragraph's digest sentence names the hand's file before that redaction, standing in `its own` column instead of `the last`.
- DRY-STAMP.json: the package id and the eight digests of the texts that differ (land-msg.txt, log-entry.txt and the six READMEs).
- `banner.txt` and `banner-wrapped.txt`: equal.

No sentence the main-engine texts state about the engine's behaviour is false of the engine after this landing. The README's head with no save is unchanged, as the entry says. I also exercised the tip's `carry.report` on a fictional fixture (`evidence/saveform.txt`, fifteen cases). A good save reads `withheld=2`. A count that disagrees, a count of 0, no empty line 3, a line 1 not matched whole, a marker under no header, a zero-led marker, a non-ASCII digit, a noun that disagrees, a zero-width character inside the first word, full-width brackets, the same look-alike in an ordinary report, another number and another role each refuse, each message naming the file (A4 on the two counts one message adds). A combining mark inside a word is read as ordinary text, which is the ceiling land-msg.txt:11 names.

## 6. The saves (mandate 6)

`saves_7149.py` uses main's `carry.report`, `carry.carried_bytes` and `carry.guard` from my clone and withholds the guard's message if it refuses. Each save is the header line `*Saved verbatim from the report of <role> <N> on LANDING-FOLLOWUP-2; nothing below this line is added or removed.*`, one empty line, then `<W>/<N>/FINAL.md` byte for byte (`form True` twenty times). `shasum -a 256` of `<W>/7125/FINAL.md` and `<W>/7123/FINAL.md` begin `c5d60155f7c6af07efee` and `e5a59983810998c0ddf5`, the values in my admission record.

| save | bytes | sha256 (16) | placed | pin | read as | last | guard |
|---|---|---|---|---|---|---|---|
| `M-LANDING-FOLLOWUP-2-7015-report.md` | 40,697 | `77df4b94f47b5c0b` | lane | equal | maker 7015, first | other | passes |
| `DOOR-LANDING-FOLLOWUP-2-ordinary-7018.md` | 65,593 | `db9452a9eab17052` | lane | equal | door 7018, first | REFUSED | passes |
| `DOOR-LANDING-FOLLOWUP-2-bypass-7019.md` | 49,565 | `100627f2cad228bb` | lane | equal | door 7019, first | SAFE | passes |
| `M-LANDING-FOLLOWUP-2-r2-7022-report.md` | 38,166 | `0d17ff9a4c71dcf9` | lane | equal | maker 7022, 2 | other | passes |
| `M-LANDING-FOLLOWUP-2-r2-7029-report.md` | 41,231 | `655334108d210d90` | lane | equal | maker 7029, 2 | other | passes |
| `DOOR-LANDING-FOLLOWUP-2-ordinary-r2-7041.md` | 72,587 | `531637d698b7f508` | lane | equal | door 7041, 2 | REFUSED | passes |
| `DOOR-LANDING-FOLLOWUP-2-bypass-r2-7042.md` | 69,900 | `bb89a3fad71d92a7` | lane | equal | door 7042, 2 | SAFE | passes |
| `M-LANDING-FOLLOWUP-2-r3-7050-report.md` | 62,624 | `f15ab5d45118f3e2` | lane | equal | maker 7050, 3 | other | passes |
| `DOOR-LANDING-FOLLOWUP-2-ordinary-r3-7068.md` | 72,863 | `04863b57047ae329` | lane | equal | door 7068, 3 | SAFE | passes |
| `DOOR-LANDING-FOLLOWUP-2-bypass-r3-7069.md` | 76,057 | `0b07bba34ee07f09` | lane | equal | door 7069, 3 | SAFE | passes |
| `M-LANDING-FOLLOWUP-2-prep-7078-report.md` | 54,581 | `758afb1f977e8f06` | lane | equal | maker 7078, first | COMPLETE | passes |
| `M-LANDING-FOLLOWUP-2-prep-r2-7091-report.md` | 24,484 | `c6131586f95ee161` | lane | equal | maker 7091, 2 | COMPLETE | passes |
| `DOOR-LANDING-FOLLOWUP-2-banner-7097.md` | 32,246 | `e5f92c643259f720` | lane | equal | door 7097, first | REFUSED | passes |
| `M-LANDING-FOLLOWUP-2-prep-r3-7101-report.md` | 22,142 | `353cadbe7ba7bd40` | lane | equal | maker 7101, 3 | COMPLETE | passes |
| `DOOR-LANDING-FOLLOWUP-2-banner-r2-7123.md` | 32,480 | `6491f1cf1f345d60` | lane | equal | door 7123, 2 | REFUSED | passes |
| `DOOR-LANDING-FOLLOWUP-2-precheck-7016.md` | 48,127 | `92d8459443cff7d8` | held | — | door 7016, first | SAFE | passes |
| `DOOR-LANDING-FOLLOWUP-2-precheck-r2-7035.md` | 79,861 | `1e5bd49c8b66cde9` | held | — | door 7035, 2 | SAFE | passes |
| `M-LANDING-FOLLOWUP-2-r3-7045-report.md` | 50,795 | `346cd7531629d111` | held | — | maker 7045, 3 | other | passes |
| `DOOR-LANDING-FOLLOWUP-2-precheck-r3-7058.md` | 73,386 | `9549b47c4c90616a` | held | — | door 7058, 3 | SAFE | passes |
| `M-LANDING-FOLLOWUP-2-prep-r4-7125-report.md` | 26,128 | `b9837c7ab235678d` | final maker | the stamp's | maker 7125, 4 | COMPLETE | passes |

The full sha256 of each lane save equals its manifest row (`pin True` fifteen times), and each lane row that types a `last` (the eight doors) equals its save's last line. The glob matches exactly these twenty and no other name.

## 7. Ruling 241 (mandate 7)

Counts and classes only; no span is printed, quoted or paraphrased here. `r241_6509.py` printed sha256 `52c7294d196ffd55…` by `shasum` and ran unchanged ("shipped"). I also ran a copy whose only change is its M line set to main `ea6cf2656` ("M-set", sha256 16 hex `310cae2db512fde3`; `diff` shows line 13 alone), because the shipped M predates `exchange/RULINGS_2026-10-29.md`. Corpus lines: shipped `rulings blobs 18 founder files 17 normalized chars 1396687 distinct windows 1321097`; M-set `rulings blobs 19 founder files 17 normalized chars 1408951 distinct windows 1332526`.

- **Range mode**, `--frm 39432d8cf3698e2c5c53c455cf8a6389da70b460` to the tip, both copies: `FAILING HITS: 17 | by class: {'BRANCH-MESSAGE': 1, 'PRIOR': 16} | T1 1 T2 16 | messages 25`. The T1 row is message 19 (`e1d0b4546`) line 12, length 25, the doored message the replay kept. The T2 rows are the manifest's :72, length 15, and :154, length 28, and fourteen in the doored engine, test and register lines. NEW 0.
- **`--textfile`**, each file of `<E>/out` and the manifest copy; each row reads the same under both copies, each with exit 0 (`evidence/screens.txt`):

| file | result |
|---|---|
| land-msg.txt, and dry/land-msg.txt | PRIOR 3, NEW 0 each |
| banner.txt | PRIOR 2, NEW 0 |
| banner-wrapped.txt | PRIOR 1, NEW 0 |
| the wrapped banner, prefixes stripped and lines joined | PRIOR 2, NEW 0 |
| log-entry.txt | PRIOR 1, NEW 0 |
| README-doors.md | PRIOR 2, NEW 0 |
| the five other READMEs | PRIOR 1 each, NEW 0 |
| DRY-STAMP.json | 0 hits |
| the manifest | PRIOR 2, NEW 0 |

- **The saves**, `--textfile` on the saved bytes under both copies: every lane save and the final maker NEW 0 (the final maker `PRIOR 2`; 7123's `PRIOR 8`; among the lane saves the sole row that differs between the copies is 7019, PRIOR 11 and PRIOR 12). Held: 7045 `NEW 2, PRIOR 4` under both, its reason; 7016 (PRIOR 18 and 20), 7035 and 7058 NEW 0, held for another class.

No NEW row stands in any text, the manifest, any of the 25 messages or any carried save.

## 8. The person-data and private-reference guard (mandate 8)

`priv_7149.py` runs main's `carry.guard` over every file in `<E>/out` (twelve), the manifest, the twenty saves and the 25 commit messages: `items 58`, `guard refusals []`. Pattern counts over the same set (counts only, no value printed):
- home path 0, account name 0, temporary folder 0, phone shape 0, and e-mail other than the trailer's no-reply address or example domains 0, everywhere.
- Leading-tilde paths (4, 12, 9) and the users-folder shape (2, 2, 2) occur only in the three held prechecks. None is carried.
- A bracketed name for the worktrees folder occurs in lane saves 7022 (5), 7029 (9), 7050 (11) and 7097 (4), and in held 7045 (7). Each is a name standing for a folder, with no home path or account name. Doors 7097 and 7123 weighed them.
- W/6591's private-reference pattern (`e2p_7125.py`, unchanged; `evidence/e2p.txt`): `E2-P lines []` for every text, the manifest, every lane save and the final maker; lines only in the three held prechecks.

Everything carried is fictional by these measures: no person, no real address, no real number. No member-facing words are in the package, and I wrote none here.

## 9. KEEP-BRANCH (mandate 9)

- `git ls-remote` at each time under section 12: `claude/engine-followup-2-7022` at `9910c329691057edd032b69b934c5a304c1ee334` and `claude/engine-followup-2-7015` at `058e107d43f55fad3e0025013c75c4f86e6d6c83`.
- `git merge-base --is-ancestor`, by exit status: `058e107d4` and `7390939a7` are on both; `954442dc2` and `9910c3296` on `-7022`; none of the four is an ancestor of main or of the tip.
- Every commit id in the texts and the manifest, by where it sits: `39432d8cf`, `50c98fca5`, `95510fb1c`, `964299d78` and `ea6cf2656` are on main; `e4e718aea` is the tip; `642123fc9` and `95f73e716` lie beneath the tip; the texts hold them solely in the headings quoted at land-msg.txt:50-51; `058e107d4`, `954442dc2`, `9910c3296` and `7390939a7` stand only inside the quoted opening headings at land-msg.txt:44-49, each with its branch or its door's words. No text says any of them is on main. My pattern over the 20 saves, looking for a claim that puts those four commits on main, matched nothing; that is the reach of one pattern and no more.
- `f42c4f037`, `882bc4db4`, `95f73e716`, `642123fc9` and `e4e718aea` are all ancestors of origin's `claude/efu2-prep-7125` (exit 0 each); `e4e718aea` is on neither `-7101` nor `-7091` (A1).

## 10. Doors 7097's and 7123's findings, at their class

- **7097's B1.** The row at land-msg.txt:104 names the first prep, the original commits and the register's exception, and `evidence/pairs.txt` proves it true of all 21 pairs. The merge paragraph's first sentence and the header comment hold by the same proof. A search of the manifest for `blob` finds line 11, that row's line 448, and line 158's generated-lines sentence, which is true of land-msg.txt:22.
- **7123's B1.** The merge paragraph no longer says which files main changed and no longer says whether the register conflicts. I measured each clause on the main I dried on:
  - It is a register append that holds either way: `git merge-tree --write-tree --name-only` exits 0 over `95510fb1c` and 1 over `50c98fca5` and `ea6cf2656`; `clean_ok = true` at manifest :63; `merge.py:50-60` handles both.
  - The result it states: `merge.py:61` and `:74-75`.
  - Any other shape refuses: `merge.py:45-48`, `:52-60`.
  - Its statement of what the engine's lines give: land-msg.txt:22-23 and :28, and the banner's "A MERGED STATE" and "THE NUMBERS".
  - Its digest is `a2fd1d48e25dc346`, 733 characters: maker 7125's figure on its stand-ins, now also the figure on the real main. land-msg.txt:26 equals the manifest's field, and the field stands whole in `dry/land-msg.txt`, banner.txt and the joined wrapped banner.
- **The disclosed departure.** Q-007 §1.1 item 1 describes the engine as printing which files both sides changed and whether a hunk arose. `merge.py:78-79` returns the same sentence for a conflict and a clean merge, and no generated text names a both-sides list. So 7125's narrowing keeps the substitute's bound and avoids a false parenthetical. Root accepted it at 22:18 IST (A6).
- **Every hand-fed sentence against `ea6cf2656`.** I read the header comments, the `[substance]` fields, the `not_carried` reasons, the cites' `what`, and all 70 rows as rendered, and I searched the manifest for the words `main`, `trunk`, `other side`, `since`, `moved`, `landed`, `already`, `conflict`, `clean`, `hunk`, `next` and `unmoved`, and for a bare 41, 42 or 43 (none). The sentences that touch time or main:
  - Comment :13, ruling 320's heading on the trunk: true, and it stays true.
  - Comment :41: says what the paragraph does not name, and that holds.
  - Rows and bullets saying "landed manifest", "landed record": about what the unit edits.
  - Row 7058 A5, "the base moved after the precheck read the unit": a move before the base was chosen.
  - Row 7123 A6: the fourth prep's act, and a statement that I measured as true above.
  - Reason 7045: about that save's screen.
  - None asserts main's state since the base. Each file, count and entry number that depends on the base stands only in engine-generated lines.
- **Against the earlier dry.** The word diff of `<E>/r3-old/out` (main `50c98fca5`, tip `642123fc9`) against `<E>/out` (`evidence/wdiff-r3.txt`) shows, in the message and the banner, moved date, branch, tip, count, entry, list and population cells, the merge paragraph, and 7123's added rows and lines. `50c98fca5` now stands in a text only in the headings quoted from 7123's report, which name that main as theirs.
- **The maker's report as a claim.** I re-measured these of 7125's: the replay; the digest of the paragraph; the absence of `41` and `42`; the lane order; 7045's rows; the save sizes and digests; the guard and private-reference results. Each holds. Its witnesses on `50c98fca5` and on its stand-ins stand as its own; I did not rebuild them. Its tests ran on a merge over `50c98fca5`, not this main.
- **The model doors' classes, swept here.** A row giving a change to the wrong maker (7030's B1): the rows naming the first, third and fourth preps match those commits' diffs. The co-author (7030's B2): Claude Opus 5.5, the 25 commits' and the web cure's. The final maker's comment (7059's B1): true of `e4e718aea`, the last commit to touch the manifest. A dated measure in a comment (7059's B3): the manifest holds none. Names beyond the rows (7059's B4): outside its rows, the manifest names only the signing door's name form and the register. A cite outside the law list (7083's B1): section 2. The glob's parenthesis (7083's B2): section 2's comment line.

## 11. Slips, disclosed

1. A zsh `$TIP:tools/…` spec without braces lost its first character to the `:t` modifier, the campaign's known trap. So my first manifest copy was empty: `cmp` said so, and the engine refused `[unit].id is missing` twice. Nothing else ran on it. I re-ran braced (`show=0`, `cmp=0`).
2. One `echo` of a bare `======` failed under zsh and ended that chain after the read before it had printed; I re-ran the rest.
3. My first M-set copy, by a loose `sed`, dropped the instrument's EMPTY constant. I saw it in the `diff`, re-made the copy and ran only the second.
4. One chain held a stray `sed -i '' … /dev/null`, a no-op with no target of mine; it changed nothing.
5. My clone holds main's whole tree, which includes names under walled folders. I opened none. One `git ls-tree -r --name-only e4e718aea | grep -c` walked the names to print a count for a tool's file name, and printed no walled name. The instrument and the guard use their own walled exclusions.
6. Beyond the named checks, each read-only or in `<S>`: the throwaway merge of section 4 (removed), the fictional-fixture run of section 5, the word diff against `<E>/r3-old`, and a read-only run of the tip's input rules and `carry.report` over `web-cure.toml` and `em-1-j6.toml` (A5). I ran no repository test and created no container (`docker ps -a` with my id's filter counts 0).
7. To judge the texts I printed on my terminal: the texts and the manifest whole; the register entry; the first 14 characters of the cited ruling lines; the A headings of the three held prechecks; door 7068's A8 to A10; parts of the engine and the test module. None is quoted here beyond file names, the texts' and manifest's own words and code identifiers.
8. A long wait I started in the foreground was moved to the background by the tool; it only read.
9. My first attempt to write this report used a tool not available here; I wrote it by a quoted heredoc. In that draft I had typed three claims from memory and, on checking, corrected them before the write: one `blob` count, one on the fixture lines being replaced, and the reach of the earlier-dry diff.

## 12. The clock at finish

The oracle count read `0` and the gate marker was absent before my screens began and at 00:14:38Z, when `git ls-remote` also read main, the tip and the unit's two branches unchanged, as it had at 23:57:59Z. `date` then read `Wed Nov  4 05:44:38 IST 2026`, the stamp's local date. I wrote this report before the mandatory stop at 02:08:24Z.

## 13. This report, screened

Before finishing I screened this file in its saved form (the header line, an empty line, this file) with `r241_6509.py --textfile` (shipped) and the M-set copy, and ran `carry.report` and `carry.guard` under main's engine and the tip's, the private-reference pattern and the pattern counts over it. My first draft screened NEW 2, runs of my own in two sentences. I localized them by position, sentence by sentence, printing no span, and re-worded them in three edits. The final lines are in `evidence/self-screen.txt`. Both copies read `FAILING HITS: 12 | by class: {'PRIOR': 12} | T1 0 T2 12 | messages 0`, so NEW 0. The guard passes under both engines (read as door 7149, round 3, `subs 0`, last line `SAFE`, no B heading). `E2-P lines []`, and the home-path, account-name, users-folder, leading-tilde and temporary-folder counts are each 0, with no e-mail. The PACKAGE line and the final maker's file name stand as `run` requires.

## BLOCKING

**None.**

## Advisory

- **A1. KEEP-BRANCH must now cover `claude/efu2-prep-7125`.**
  - land-msg.txt:19, the banner and the log entry name `e4e718aea`, and the reports name the preps' commits. After the squash landing none is an ancestor of main. Of the prep branches, only `-7125` holds them all; `e4e718aea` is on neither `-7101` nor `-7091`. The originals stay on `claude/engine-followup-2-7022` and `-7015`. The row for door 7123's A1 leaves this with the hand, truly.
- **A2. "Outside this file, no prep wrote a byte of the tree" (manifest :15).**
  - Read strictly, the first prep did make new register blobs, from the base's bytes and the unit's. I take "wrote" to mean nothing of its own composing, as door 7123 did, and lines :11-12 state the exception beside it. A comment, not a rendered text.
- **A3. The entry's three loose clauses stay as doored.**
  - "read only at `run`" (7068's A1); "changes no landed manifest, no landed record" (7097's A4); "the law list carries ruling 320 exactly when a text names it" (7097's A3). I find each true in the manifest's flow or on the reading those doors gave. Every one holds a decision row, and rule R1 keeps a prep off the entry's lines. My weight matches that of doors 7097 and 7123. For the second clause, the manifest's bullet has exact words already.
- **A4. "each refuse, naming the file only" (land-msg.txt:4).**
  - `carry.py:117`'s message also gives two counts: the header's and the markers'. It prints no span and no word of the file, which I take to be the sentence's sense, and the test module's docstring says the refusal names the file, never its words. Exact wording would add the two counts. The same words stand in the doored entry, so a change belongs to a later unit.
- **A5. The records parts land in the tip engine's forms, the web cure's batched parts too if they follow this merge.**
  - As door 7123's A4 says for this unit: run from a clone of the merged tree, its parts take section 5's forms, and the row and the does-not-do bullet disclose it in general terms. Each of those forms is true of this population by section 5.
  - The web cure's records lane is batched (DECISIONS, 05:07 IST). If it runs after this merge, it meets the tip's stricter inputs. I measured its 13 carried rows under the tip: `dup []`, `not-carried sharing []`, `report() refusals []`. I did not run `records`.
- **A6. Q-007's text overstates what the engine prints; the engine follow-up it names stays open.**
  - Its §1.1 item 1 parenthetical and §6's first sentence say the engine prints the both-sides files and whether a hunk arose. Main's engine and the tip's print neither (`merge.py:78-79`; merge.py is not in the unit). 7125 disclosed this and root accepted it. Q-007 does not enter main, and no text here repeats it. A later doored unit could print those two facts.
- **A7. Small forms that are true as they stand.**
  - The wrapped banner spells two line-opening numerals, `eight` and `fifteen`, where banner.txt has digits (`write.py`'s `ONES`). Both forms say the same.
  - "Of the checkers, only the engine's test module changes" (land-msg.txt:16) beside "changes no checker outside the engine and its own test module" (:12): `checks.py`'s input check does change, and :6 and :128 say so. The register's own head lists a checker apart from a `tools/` instrument, under which :16 is true; I read it so. The first follow-up's landed bullet uses the same form.

## Could not verify

- Root's `run`, `gate` and `records`, CI's verdict, and the records parts' own texts: they come after this report. The guard over the real records log entries, which this unit's `append_entry` now runs, is witnessed by the test module and my reading only; I generated no real records entry.
- The tests on the unit merged over `ea6cf2656`: 7125's green modules ran on a merge over `50c98fca5`, and no mandate here names a test, so I ran none. Main's move since adds the web cure's page and two test files under `web/`, its register and settings lines, its records and its manifest.
- The ENABLE ALWAYS 112 and RLS 64 anchors by a corpus count of my own: they equal the tree's test module and the last landed message, and `db/` is unchanged since the base.
- The code PR's byte figure by an instrument other than the engine: my dry and root's agree exactly, at 177,132.
- Every "as the later makers record" and "each red under its own sabotage" row: I read the rows on the prechecks, 7097 and 7123 against their reports and took the rest from the texts, the code and doors 7097's and 7123's readings, without re-reading every maker report for every row.
- The hand's save tool, which several rows describe: it is outside the repository (`git ls-tree` of the tip counts 0 of its name) and my brief, beyond the makers' accounts of it.
- The landing's session link. `[basis].session` equals the web cure's landed trailer and 7125's trailer. My own harness's attribution for this run names a different link. I cannot establish which link root's landing commit should carry; the texts state no sentence about it beyond the trailer line, and I hold no finding on it.
- Whether any CI review exists on this unit: I made no GitHub query beyond `git ls-remote`.

SAFE
