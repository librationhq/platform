*Saved verbatim from the report of door 7083 on RULINGS-RECORD-A42; nothing below this line is added or removed.*

#7083 — DOOR (banner, the signing door): RULINGS-RECORD-A42's dry package on main 39432d8cf, tip 83f946e02 — REFUSED

PACKAGE a446a7ea487bea00

Worker 7083, a door of the banner vantage. I made no part of rulings-record-a42 or its landing prep and judged no earlier round of it. The final maker's report, the claim I read whole, is `M-RULINGS-RECORD-A42-prep-7077-report.md` (38,435 bytes, sha256 `678e0f6a0acc95de48ee86318e88dfd0fef3e007a4f6ca90e8d63965fd07cdb4`). My start file records 2026-11-03T05:19:51Z, so my mandatory stop is 07:49:51Z. Every time below is UTC from the system clock unless it says IST.

**The host's date.** `date` at 05:27:27Z read `Tue Nov  3 10:57:27 IST 2026`. The stamp is dated 2026-11-03, so `run` on this host can use this package only until the local date turns, at 2026-11-03T18:30Z.

**Verdict in one line.** Every figure, digest, count and save I re-derived matches root's package, and my own engine dry in my own clone reproduced the PACKAGE digest and all eight texts byte for byte; no text screens a NEW ruling-241 row, holds a private reference or person data, or names a register entry; but two sentences entering main are false of this unit: the log entry says the landing message's law list carries every ruling its own words cite, while the message's own words cite two rulings by file and line that the list does not carry (B1), and the manifest's name comment enumerates the earlier RULINGS-tagged units incompletely (B2). REFUSED, with two blocking findings and eleven advisories.

Notation. `<H>` is the hand's checkout, `<E>` root's ceremony folder for this unit, `<W>` the reviews folder and `<S>` my scratch folder; each is named in words only. I read `<H>` and `<E>` only. For engine runs I made my own fresh clone of main in `<S>` (`git clone --branch main --single-branch` from origin, then a fetch of `claude/rra42-prep-7077` into a remote-tracking ref) and ran main's engine there with `PYTHONDONTWRITEBYTECODE=1 python3 -B -m tools.landing`, the hand given as `<H>`, the output in `<S>`. My scripts live in `<S>/scripts` (`saves_7083.py`, `cover_7083.py`, `guard_7083.py`, `prep_7083.py`, `r241_driver_7083.sh`). The ruling-241 instrument is worker 6509's `r241_6509.py`, sha256 `52c7294d196ffd55ebe27cd0103b9a31357568ffa8d0d84bafdd2d1e46233ee2`, and a copy in `<S>` whose one change is M set to `39432d8cf3698e2c5c53c455cf8a6389da70b460` (sha256 `dbfb5541fae78620e683199ca761b2a471b8690521e89a0c565d6774d8105662`; `diff` shows line 13 alone). In result lines below I cut the trailing peak-RSS and seconds fields.

## 0. The package is root's

| item | measured | command, then result |
|---|---|---|
| tips on origin | prep `83f946e027dcbccb4a6db4288ea9c4bd9b398cfb`, main `39432d8cf3698e2c5c53c455cf8a6389da70b460` | `git ls-remote https://github.com/librationhq/platform.git` at 05:20:50Z, the two refs |
| my clone | main, clean | `git rev-parse HEAD` gives `39432d8cf…`; `git status --porcelain \| wc -l` gives `0`, again after my dry |
| the commits | 2 over `029dfb7f1`, 0 merges; merge base `029dfb7f175f6b45dd6539b794fff385b06fb052` | `git rev-list --count` gives `2`, with `--merges` `0`; `git merge-base 39432d8cf 83f946e02`. `0425d0385` adds the rulings file; `83f946e02` adds the manifest; `git diff --name-only 0425d0385 83f946e02` lists the manifest alone; `git diff --numstat --no-renames 029dfb7f1 83f946e02` gives `115 0` and `331 0` |
| DRY-STAMP | date 2026-11-03, base `39432d8cf`, tip `83f946e02`, final maker `678e0f6a…`, manifest `66762ec1…`, package `a446a7ea487bea00`, eight texts | read as JSON |
| the eight texts | each sha256 equals its stamp entry; `out/dry/land-msg.txt` equals `out/land-msg.txt` | `shasum -a 256`; `cmp` gives `SAME` |
| the manifest copy | 331 lines, 15,614 bytes, sha256 `b52080b33a6734ca9997b66dedaa264e6db413ab03b470f0dcab19ce5b37a6d1`, byte-equal to the tip's blob | `wc -lc`; `git show 83f946e02:tools/landing/manifests/rulings-record-a42.toml \| cmp -` gives `cmp=0` |
| my own `check` | `CHECK: every pre-merge refusal passed for RULINGS-RECORD-A42 on main at 39432d8cf; register entry 41 is next; nothing written`, exit 0 | in my clone, `--tip 83f946e02…`; my first attempt refused because I named the copy differently (Slips 2) |
| my own `dry` | `PACKAGE a446a7ea487bea00`, exit 0; 64 banner lines + 1 blank at fix_plan.md line 19, longest 78; the entry after the log's line 1723; `The records lane: 6 reports in 1 part(s).` | 05:28:39Z to 05:29:16Z in my clone; each of my eight texts is byte-equal to `<E>`'s (`cmp`, eight `same` lines) and my DRY-STAMP is byte-equal to root's (`stamp-same`) |
| the code PR | my dry measured 84,061 bytes; root's console gives 84,093 | in no text; advisory A4 |
| the final maker | the REC save is 38,435 bytes, sha256 `678e0f6a…` (the stamp's), a 115-byte header, one empty line, then W/7077/FINAL.md (38,319 bytes, sha256 `454e6460cab95915…`, the value W/7077/COMPLETION.json and my admission record give); last line `COMPLETE` | `shasum -a 256`; `saves_7083.py` (`body==FINAL True`) |

Because my independent dry reproduced root's texts byte for byte, every generated figure below (counts, anchors, headings, digests) is the engine's own measure on main's tree; where I could re-derive a figure by another route I did, and I say which.

## 1. Each generated text against the record and the tree (mandate 1)

**What changes, the numbers, the merged state** (land-msg.txt:11-19, the banner's THE NUMBERS and A MERGED STATE, the log entry's first line):
- 2 commits, none a merge; both carry `Co-Authored-By: Claude Opus 5.5` (`git log -1 --format=%B` of each); 2 files added, +446 −0, `exchange/RULINGS_2026-10-29.md` +115 and the manifest +331: held.
- The merge: both files are absent on main (`git cat-file -e 39432d8cf:<path>` fails for each); main's 30 paths changed since `029dfb7f1` include neither; so 2 files at the tip's blob, 0 clean merges, 0 resolved: held. The merge note's "the landing engine's follow-up and its two records parts": `git log --first-parent 029dfb7f1..39432d8cf` lists exactly 9a23214 (`land:` LANDING-FOLLOWUP-1), 7849c9f and 39432d8 (its records parts 1 and 2): held.
- 0133 (K1-NATIVE-REFUSAL #347) stays main's last: `git ls-tree --name-only 39432d8cf db/migrations/` ends `0133_native_refusal_reaches_triage.sql`, last touched by 029dfb7 (#347): held. ENABLE ALWAYS 112 and RLS 64: the engine's measure, equal to LANDING-FOLLOWUP-1's landed message (`git log -1 --format=%B 9a23214`), and `git diff --stat 9a23214 39432d8cf -- db/` is empty, so main's value is unmoved and the unit adds no SQL: held. 14 files bound by `tools/stranger_sources.json` (its `files` list has 14 entries), touched none: held. No sealed path: neither added file is in the sealed set.
- "written down as numbered rulings": at the tip the engine's own heading map (`manifest.rulings_at`) reads 315 to 324 at the rulings file's lines 5, 23, 33, 41, 49, 57, 63, 69, 82 and 90.

**What it is, does not do, does not change** (the hand's paragraphs, land-msg.txt:3-9 and :79, the banner, the log entry). I read the rulings file at the tip whole (115 lines). Each clause of `what_it_is` matches its source: the ten decisions and the three question rounds (the file's line 3), each of the ten glosses against its heading and body, the three closing sections (lines 105, 109, 113), and the one earlier ruling named as narrowly overruled by two of the ten (lines 19, 29 and 111 name ruling 10 at `exchange/RULINGS_2026-09-08.md:380`). `what_it_does_not_do`: no code, test, checker, register entry, settings row or migration (the numstat); no existing file edited (both added); the file grants nothing to its own landing (line 3); a dependent unit cites only after landing (line 3): held (advisory A9 on one word). `what_does_not_change`: held, as the record itself states it at line 111.

**The law list** (land-msg.txt:21-31). Every row's line on main opens with its ruling's heading marker, as rule 36 requires (my own `check` and `dry` passed, and I read each line's opening): 275 at `exchange/RULINGS_2026-10-13.md:49`, 241 at `exchange/RULINGS_2026-10-11.md:29`, 287 at `exchange/RULINGS_2026-10-14.md:33`, 13 at `exchange/RULINGS_2026-09-12.md:262`, 123 at `exchange/RULINGS_2026-09-30.md:15`, 278, 279 and 290 at `exchange/RULINGS_2026-10-14.md:7`, `:9` and `:43`, rules 36 and 38 at `exchange/STANDING_AUTHORITY.md:143` and `:158`. But the list is not every ruling the message's own words cite (B1).

**The doors** (land-msg.txt:33-38, the banner, the log entry). 5 door reports carried of 8: the lane's 7024, 7025, 7060 and 7061 plus the signing door; the 8 adds the held 7020, 7037 and 7052. Of the carried, 1 REFUSED (7024) and 4 SAFE (the three lane SAFEs and the signing door's, which holds only if a signing door signs). 7037, held, ends REFUSED; 7020 and 7052, held, end SAFE and are not named: true to the stated rule. Each quoted opening heading is the report's own line 1 without its `#`, and 7024's two B headings are its own (`carry.report` finds 2; my dry reproduced them).

**The records** (land-msg.txt:40, the log entry, the READMEs). 4 files under rule 38 (the two code-lane reports and two READMEs); 6 lane reports, 4 door and 2 maker, of 10 other reports (6 lane + 4 held); 1 part, its six carried files 267,857 bytes in all (my sum of `carry.carried_bytes`), under the 400,000-byte threshold; 2 carried records with `<HOME>` written, 5 substitutions (7028's 3 and 7032's 2; the final maker's 0); the four held reports named with their reasons; the README rows' bytes and digests equal my carried files (7028 46,519 bytes, `9ec22dd3f9de6577`, original `cec4a359263d4290`; 7032 28,203, `134c6fd83f257ca1`, original `b489e5a828fb88be`): held. "the claim that door read": I read the final maker's report whole.

**The advisories list** (land-msg.txt:42-77): 19 rows quote a heading (7024's five, 7025's five, 7060's six, 7061's three) and 16 name ids only (7020's six, 7037's five, 7052's five): held; the dispositions are judged in section 2.

**Every byte figure is labelled.** Every byte figure in the texts and READMEs is labelled as bytes, as saved or as carried, and each one I checked equals its file.

## 2. The manifest's typed fields (mandate 2)

**`[unit].rulings = "275 241 287"`, and no typed field for 315 to 324.** At main 39432d8cf the engine's map heads 272 numbers, the highest 293; it heads none of 315 to 324 and not 298, and it gives 10 to `exchange/RULINGS_2026-09-12.md:199`, a different ruling from the one the record names at `exchange/RULINGS_2026-09-08.md:380` (my `rulings_at` run over main's `exchange/` names, walled folders filtered). A heading-like scan of main's rulings files finds 314 highest and nothing at 315 or above. So rule 36 bars every typed field from naming 315 to 324 before this record lands, as maker 7077's probe says; the typed form passes `check`. Whether every text stays true of a unit whose purpose is those ten rulings: the subject's parenthetical follows main's convention for the rulings a unit is built on (RULINGS-2 landed as #337 with "rule 36; rulings 13 and 275"), and no text says the unit records no ruling; but the law list leaves out two rulings the message cites by line, and the log entry says it leaves out none (B1); and no own-words sentence anywhere names the ten numbers (advisory A2).

**`[basis]`: founder, ruling 275 at `exchange/RULINGS_2026-10-13.md:49`.** Read on main, ruling 275 settles how the rulings file of 2026-10-13 reached main: alone, first, on his dated word, before the units citing it. Ruling 298 (`exchange/RULINGS_2026-10-16.md:21`) makes that separate records road standing for every later rulings file. The record's own line 3 names both as its landing's basis, with his dated choices of 2026-10-29. So 275 is a true part of the basis, its road's origin; the standing grant this landing actually uses is 298's, which the engine cannot type (its heading form `## N — ` is not one of `manifest.HEADING`'s forms: `HEADING match False`). The statement names 298's line, so the Landing-Basis line is not false; but the law list then omits 298 (B1), and the line's date is 275's, not his choices' (advisory A1).

**`[[decisions]]` coverage** (`cover_7083.py`, the engine's advisory-heading form over each saved door report): 7 door reports, 40 advisory ids, 40 decided ids, 35 rows; no id missing, extra or duplicated; every row's door and round match a saved report. I read each door's Advisory section against its disposition:
- 7024 A1 to A4 "answered … as the next ordinary door measured": door 7060's closing paragraph measures each cured; A5 "which grew after that read": 7024's own corpus figures are larger than the lead's earlier ones.
- 7025 A1, A2, A4, A6 and A3-with-A5: each gloss matches the door's words (A3 and A5 each "equal to V").
- 7060 A1 to A7 and 7061 A1 to A3: each matches; 7060 A2's gloss (runs inside a question's or an offered option's wording, none in his own answer) is the door's own measurement.
- The held prechecks' rows: 7020 A3 (7017 held for two runs) and A5 (7028's checker prints that row: W/7028/FINAL.md, its `--map` paragraph) hold; 7037 A3 and 7052 A3 ("both later maker reports screen with no new run"): my screen gives NEW 0 for both carried reports (section 4).
- Twelve rows say "left with the hand"; root's 10:49 IST entry accepted the prep. Two need an act before `run` (advisories A6 and A7).

**Placement and population.** The ledger grep the brief names (`grep -n -i 'rulings-record-a42' W/STREAMS/L/LEDGER.md`) prints 12 registrations: 7017, 7020, 7024, 7025, 7028, 7032, 7037, 7047, 7060, 7061, 7077 and 7083. It misses 7052, whose ledger row is cut before it names the unit (advisory A5); its brief and report heading name this unit and head `0425d0385`. A scan of every W unit brief from 5000 to 7999 naming the unit found those 13 and units about other items (live-model-suite, engine-followup-2, t3-trail-ledger, LANDING-FOLLOWUP-1's banner door 7033, rulings-record-seating 7071 and 7080, A26's gate 7079), each with its own heading. So the reports on the unit are 10 plus the final maker; 7047 holds `STOPPED-BY-ROOT` and no report (the manifest's comment says so); 7083 is this report. Lane 6 (7024 REFUSED, 7025, 7028, 7032, 7060, 7061), held 4 (7017 for two NEW runs; 7020, 7037 and 7052 for private references), final maker 7077: each placement matches the lane comment's three tests (sections 4 and 5), and each held reason is true (7017's two NEW rows name a main rulings file and a founder file in root's folder; the prechecks' carried bytes hold 3, 20 and 24 leading-tilde paths and one temporary-folder path each; counts only).

**The comments, read against the tree.** Each holds but one: the tip-self paragraph; the signing-door paragraph; the final-maker and save-form paragraph (all 11 saves, section 3); the save-name paragraph (7028 r2 the cure, 7032 r3 its finishing, the r2 doors and prechecks on the cure's head); the lane paragraph; the basis paragraph (the record's line 3; 298's form unread by the engine); the rulings paragraph (none of 315 to 324 headed on the base; 10 on a numbered-list line, its number mapped elsewhere); the scope sentence (`git diff --name-only 0425d0385 83f946e02`). The exception is the name paragraph's enumeration (B2).

## 3. The saves (mandate 3)

`saves_7083.py` (main's `carry.report`, `carry.carried_bytes` and `carry.guard` from my clone; the guard's message withheld if it refuses). 11 REC files match the glob `*-RULINGS-RECORD-A42-*` at REC's top level, and `find` finds no other name holding `RULINGS-RECORD-A42` at any depth. Each is one header line of the manifest's form (114 bytes with its newline for a door, 115 for a maker), one empty line, then that unit's W FINAL.md byte for byte, and each is byte-equal to the file of the same name in W/7077/saves/.

| save | bytes | sha256 (16) | placed | pin = sha | read as | last | subs | carried guard |
|---|---|---|---|---|---|---|---|---|
| `DOOR-RULINGS-RECORD-A42-ordinary-7024.md` | 36,661 | `8a62c07eefac4840` | lane | yes | door 7024, first | REFUSED (typed REFUSED) | 0 | passes |
| `DOOR-RULINGS-RECORD-A42-bypass-7025.md` | 53,453 | `012c3dbc35a67f72` | lane | yes | door 7025, first | SAFE (typed SAFE) | 0 | passes |
| `M-RULINGS-RECORD-A42-r2-7028-report.md` | 46,374 | `cec4a359263d4290` | lane | yes | maker 7028, 2 | other | 3 | passes |
| `M-RULINGS-RECORD-A42-r3-7032-report.md` | 28,044 | `b489e5a828fb88be` | lane | yes | maker 7032, 3 | other | 2 | passes |
| `DOOR-RULINGS-RECORD-A42-ordinary-r2-7060.md` | 43,719 | `b8ea96582a6be611` | lane | yes | door 7060, 2 | SAFE (typed SAFE) | 0 | passes |
| `DOOR-RULINGS-RECORD-A42-bypass-r2-7061.md` | 59,302 | `3b84207f2703ec7b` | lane | yes | door 7061, 2 | SAFE (typed SAFE) | 0 | passes |
| `M-RULINGS-RECORD-A42-7017-report.md` | 38,452 | `257ccec783186a36` | held | — | maker 7017, first | other | 4 | passes |
| `DOOR-RULINGS-RECORD-A42-precheck-7020.md` | 37,224 | `e8ce495bda605f5c` | held | — | door 7020, first | SAFE | 0 | passes |
| `DOOR-RULINGS-RECORD-A42-precheck-r2-7037.md` | 46,934 | `52e37c9309a8c1d0` | held | — | door 7037, 2 | REFUSED | 0 | passes |
| `DOOR-RULINGS-RECORD-A42-precheck-r2-7052.md` | 58,446 | `bc5560d07edf3e7c` | held | — | door 7052, 2 | SAFE | 0 | passes |
| `M-RULINGS-RECORD-A42-prep-7077-report.md` | 38,435 | `678e0f6a0acc95de` | final maker | at-dry; the stamp's | maker 7077, first | COMPLETE | 0 | passes |

The full sha256 of each lane save equals its manifest row (`pin True` six times). The guard over the raw, uncarried bytes refuses for 7017, 7028 and 7032, which hold the home path before its substitution; their carried bytes pass, as the engine carries them.

## 4. Ruling 241 (mandate 4)

Counts and classes only; no span is printed, quoted or paraphrased here. Corpus line of every run: `corpus: rulings blobs 18 founder files 15 normalized chars 1390940 distinct windows 1315717` (one founder file more than the 14 that maker 7077's runs read).

- Range mode, `--frm 029dfb7f175f6b45dd6539b794fff385b06fb052` to `83f946e02`, both instruments: `FAILING HITS: 15 | by class: {'NEW': 5, 'PRIOR': 10} | T1 0 T2 15 | messages 2`. The five NEW rows are at `exchange/RULINGS_2026-10-29.md` lines 7, 9, 13, 15 and 43 (lengths 31, 51, 301, 206 and 27), each naming only the A42 directive file in root's folder: the admitted set. The ten PRIOR rows are all in the manifest. No message row fails.
- `--textfile`, the same result under both instruments:

| file | result |
|---|---|
| land-msg.txt | PRIOR 8, NEW 0 |
| banner.txt, banner-wrapped.txt, the wrapped banner with its prefixes stripped and its lines joined | PRIOR 1 each, NEW 0 |
| log-entry.txt | PRIOR 1, NEW 0 |
| README-doors.md, README-makers.md, README-records-1-doors.md, README-records-1-makers.md | PRIOR 1 each, NEW 0 |
| the manifest | PRIOR 10, NEW 0 |
| the manifest's comment paragraphs, each joined into one line (10 paragraphs) | PRIOR 4, NEW 0 |
| the six lane reports, carried bytes | 7024 PRIOR 5; 7025 PRIOR 3; 7028 PRIOR 9; 7032 PRIOR 5; 7060 PRIOR 2; 7061 PRIOR 8; NEW 0 each |
| the final maker, carried | PRIOR 7, NEW 0 |
| the held reports, carried | 7017 NEW 2 and PRIOR 7; 7020 PRIOR 7; 7037 PRIOR 8; 7052 PRIOR 16 |

So no NEW row stands anywhere but the rulings file's five admitted lines and the held maker report.

The copy with M set to 39432d8cf gives the same class counts as the shipped instrument on all 23 inputs, range and file mode alike, every run exit 0.

This report, screened before I finished: `r241_6509.py --textfile` on this file, both instruments: FAILING HITS: 9 | by class: {'PRIOR': 9} | T1 0 T2 9 | messages 0, NEW 0; and `guard_7083.py`'s checks on it: the guard passes, the account name, home, tilde and temporary-folder paths 0.

## 5. The person-data and private-reference guard (mandate 5)

`guard_7083.py`: main's `carry.guard` over each text, the wrapped-and-joined banner, the manifest and its joined comments, both commit messages and every save's carried bytes passes. A pattern count over the same set (counts only): the account name 0 everywhere; home paths 0 everywhere; leading-tilde, temporary-folder and hand-worktree paths only in the three held prechecks (tilde 3, 20 and 24; one temporary-folder path and one hand-worktree path each); the e-mail shapes are the commit trailer's no-reply address (land-msg.txt and both messages) and one in each held precheck, which my filter set aside as either that address or an example.edu address (I printed neither); every 10-digit phone shape lies inside a hex digest (classified by form, none printed). Fictional data only: no person, no real address, no real number. Member-facing words: none in the package, none written here.

## 6. The landing order (mandate 6)

- `## 320 · ` heads line 57 of `exchange/RULINGS_2026-10-29.md` at the tip, and the engine's map reads it: `320: ('exchange/RULINGS_2026-10-29.md', 57)`. Main's rulings files did not change between `029dfb7f1` and `39432d8cf`, so the merged tree heads 315 to 324 where the tip does, and engine-followup-2's cite of 320 can stand on main once this record lands.
- No text of this package names a register entry by number: every "register" in the eight texts and the manifest is "no register entry" or "retain existing register history" (land-msg.txt:7, :17, :83; the banner twice; the manifest's lines 56, 113 and 119). The unit changes no register file. The "register entry 41 is next" stands in the check console only.

## Slips, disclosed

1. My first clone command piped git into `tail` and then echoed `$?`, which was tail's status, not git's. I then measured the clone (`rev-parse HEAD` gives main's sha; porcelain 0) before relying on it.
2. My first `check` passed the manifest copy under another file name, and the engine refused it as not in the tip's tree. I re-ran it with the committed name; the refusal was mine, not the unit's.
3. To judge the texts and the basis, I printed on my terminal the first 40 characters of each cited ruling line on main, the rulings file at the tip whole, rulings 275 and 298 on main with their neighbouring lines, and the Advisory sections of the seven door reports (the held prechecks' tilde and home paths masked before display). None is quoted here.
4. One `echo` with a leading `=` failed under zsh, and one `awk` range over 7024's report ran past its Advisory section into later sections on my terminal. Both only read and printed.
5. My clone and the engine's temporary shared clone check out whole trees, which hold names under walled folders. I opened none; my heading-map script listed `exchange/` names in memory and filtered the walled folders before reading any file.

## 7. The clock at finish

`date` at 2026-11-03T05:57:48Z read `Tue Nov  3 11:27:48 IST 2026`: the local date is still 2026-11-03, the stamp's. My clock ran from 05:19:51Z; I wrote this report before the mandatory stop at 07:49:51Z.

## BLOCKING

**B1. The log entry says the law list carries every ruling the landing message's own words cite; the message's own words cite two rulings by file and line that the list does not carry.** log-entry.txt:6 (main's `texts.refusal_sentence`, tools/landing/texts.py:203-225) opens with the sentence that the landing message lists, each with its line, every ruling its own words cite, setting aside only one named inside a quotation or a pasted heading. The message's own words cite `exchange/RULINGS_2026-09-08.md:380` at land-msg.txt:4 (the hand's `what_it_is`, which calls it one earlier ruling; the record's lines 19, 29 and 111 call it ruling 10); they also cite `exchange/RULINGS_2026-10-16.md:21` at land-msg.txt:85 (the hand's `[basis].statement` inside the Landing-Basis line; that line on main opens ruling 298, which the record's line 3 names as half its landing's basis). Neither stands inside a quotation or a pasted heading (with `manifest.QUOTED` spans removed, each survives: `survives QUOTED removal True`), and neither is in the law list at land-msg.txt:21-31 (`in law list False`; the list's rows are 275, 241, 287, 13, 123, 278, 279, 290 and rules 36 and 38). Main's own field rule calls such a span a `path:line` cite (tools/landing/manifest.py:33-34, `PATH_LINE`). Root cause: the law list (texts.py:452-469) carries only the typed cites and the rulings the texts name as "ruling N" with a heading the engine reads, and neither ruling can enter it (298's `## N — ` heading and ruling 10's numbered-list line are outside `manifest.HEADING`: `HEADING match False` for both; main's map gives 10 to `exchange/RULINGS_2026-09-12.md:199`), so the manifest names both by line, outside the list, beside an engine sentence that states the universal. The function's docstring (texts.py:204-206) ties the list to `named_rulings`, which reads only the form "ruling N" (texts.py:472-480, through `manifest.RULING_REF`); the sentence that enters main states no such limit. The population is new with this unit: in the four landed engine messages (029dfb7, 9a23214, 964299d and e8f0f0e), every ruling file-and-line cite outside the law list is also in it (my comparison script: `outside law list not in it []` for each; for this package it prints the two cites above, besides the rulings file's own `:1` and two lines inside 7024's quoted B headings). The log entry enters session/HANDOFF_LOG.md, append-only, and the message enters main's history. The cure is root's choice: (a) manifest-only under rule R1, re-word the last sentence of `[substance].what_it_is` and the second clause of `[basis].statement` so that the hand's words neither number nor locate either ruling (the manifest's header comment and the record keep both lines), then `check`, `dry` and a fresh signing door; or (b) an engine change landed before this unit that lets the law list carry a ruling cited by its line whose heading the engine does not read, or that narrows the log sentence to the rulings the message names by number, then the same re-dry. Option (b) reverses root's order (engine-followup-2 after this unit), which is root's to weigh.

**B2. The manifest's name comment lists the earlier RULINGS-tagged units as RULINGS1, RULINGS2 and RULINGS-RECORDS; REC's founder-sitting folder also holds RULINGS-PREPARATION and RULINGS saves.** The manifest at the tip, lines 7-10 (it enters main as `tools/landing/manifests/rulings-record-a42.toml`), says the glob matches no saved name of the earlier units whose tags begin with RULINGS and names them in a parenthesis: RULINGS1 and RULINGS2 at the session folder's top level, RULINGS-RECORDS in a folder below it. Measured by file name only in `<H>`'s REC (`find . -mindepth 2 -name '*RULINGS*'`, and `ls -1 | grep RULINGS` at the top level): `founder-sitting/` holds two RULINGS-RECORDS saves (workers 5194 and 5196), three RULINGS-PREPARATION saves (workers 5187 and 5194) and one save tagged RULINGS with a round mark (worker 5194), beside two candidate rulings files; the top level holds RULINGS1 (8 names), RULINGS1-LAND (8, maker 5092's, which maker 7077 counts with RULINGS1) and RULINGS2 (3). The comment's main claim holds (the glob matches exactly this unit's 11 saves, and none of the six glob patterns in main's manifests matches any of them), but the parenthesis, which reads as the list of those units, leaves out the two other families in the folder below. Maker 7077's third amend added RULINGS-RECORDS to this parenthesis after a search for `*RULINGS-RECORD*` (its Slips 4); the wider search was not run. Cure, manifest-only under rule R1, in the same commit as B1's option (a) if root takes it: name every family (RULINGS1, RULINGS1-LAND and RULINGS2 at the top level; RULINGS, RULINGS-PREPARATION and RULINGS-RECORDS in `founder-sitting/`), or replace the parenthesis by a clause that lists none (any earlier unit whose tag begins with RULINGS, at the top level or below it).

## Advisory

- **A1. The Landing-Basis names ruling 275 and its date; the standing grant this landing uses is ruling 298's.**
  - Ruling 275 settled the road for the rulings file of 2026-10-13; ruling 298 made that road standing for later rulings files; the record's line 3 names both, with his choices of 2026-10-29. The engine can type only 275, and the statement names 298 by line, so the line is not false.
  - If root takes B1's option (a), the statement can still say in words that the road was made standing on 2026-10-16, without the line.
- **A2. No own-words sentence of the package names the ten ruling numbers.**
  - The engine refuses a "ruling N" its map on main does not head (rule 36), so 315 to 324 appear only inside the quoted headings of doors 7024, 7025 and 7061. The texts say ten decisions, one numbered heading for each: true, but a reader of the log entry cannot learn which numbers landed.
  - A candidate for an engine follow-up: a rulings record's own headings, read at the tip, admitted into its own texts.
- **A3. The log heading calls a rulings record a product landing.**
  - It is the engine's fixed label for a code-lane landing (`texts.entry`); LANDING-ENGINE and LANDING-FOLLOWUP-1 bear it for changes that are not product changes, and this message's reversal line classes the change as functional only. The last rulings record, RULINGS-2, was headed "records landing" (main's log line 1647).
- **A4. The code PR's byte figure did not reproduce to the byte.**
  - My dry measured 84,061 bytes; root's console gives 84,093. The figure is in no text, and both are far under the 400,000-byte threshold. The cause is not established.
- **A5. The brief's population grep misses precheck 7052.**
  - Ledger row 255 is cut before it names the unit; 7052's brief and report heading name it. The manifest places 7052; only the measure is short.
- **A6. Door 7060's A6 is left for a landing message this frozen package cannot carry.**
  - If root lands under A44.1's bounded bridge, the note doors 7060 (A6) and 7061 (A3) ask for has no place in these texts; decide the gate's route before the next dry.
- **A7. The numbering re-check the record's line 3 describes is still root's step.**
  - My measure at 39432d8cf: the highest heading-like number is 314 and none is 315 or above; the engine's map heads up to 293. Root's own re-check at the landing base is owed (7060 A1, 7061 A1), and rulings-record-seating's 325 stacks after this record.
- **A8. The subject's parenthetical names rulings 275, 241 and 287 beside a title about numbered rulings.**
  - It follows main's convention for the rulings a unit is built on (RULINGS-2 as #337); a reader could take the three numbers for the recorded ones.
- **A9. The second does-not-do bullet says no delegation comes from the file, whose ruling 324 records four standing delegations.**
  - land-msg.txt:8 and the banner. Read as "the file sets up nothing its rulings permit", it holds; the single word could be read as denying 324. Optional at the next manifest commit.
- **A10. Ruling 287's law-list row carries the hand's gloss, not the engine's.**
  - 287 is also the engine's carry ruling (the redaction sentence names it), so the row belongs under the law the unit is built to; the hand's gloss (that one recorded choice names it) replaces the engine's gloss on masking the home directory. Both are true; optional.
- **A11. The texts label as the hand's words the paragraphs that prep maker 7077 wrote.**
  - The manifest's substance paragraphs, glosses and dispositions are 7077's (its commit 83f946e02 and its report); root accepted and pushed them (root's 10:49 IST entry). Every engine landing so far carries the same label over a prep maker's words; a reader could take them for root's own drafting.

## Could not verify

- Root's `run` and `gate`, CI's verdict, and the records part's own texts: they come after this report.
- Root's 84,093-byte code PR figure (A4).
- The ENABLE ALWAYS 112 and RLS 64 anchors by any instrument other than main's engine: they equal LANDING-FOLLOWUP-1's landed message, and `db/` is unchanged since.
- The A42 founder record in root's folder: I did not read it; the screen reads it as corpus.
- Whether the tree's guard and my pattern count class every held tilde line alike: I counted, and opened no matched string.
- Whether a bare mention of a ruling, with neither number nor line, counts as citing it under the log sentence: this bears on B1's cure (a), and the next signing door judges it.
- Precheck 7047's absent report: its folder holds `STOPPED-BY-ROOT` and no FINAL.md or REPORT.md; I have no other evidence.

REFUSED
