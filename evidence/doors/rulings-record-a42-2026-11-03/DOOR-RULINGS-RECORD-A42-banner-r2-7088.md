*Saved verbatim from the report of door 7088 on RULINGS-RECORD-A42; nothing below this line is added or removed.*

#7088 — DOOR (banner, the signing door, round 2): RULINGS-RECORD-A42's second dry package on main 39432d8cf, tip a15b2f029 — SAFE

PACKAGE 01dddec1c622649a

Worker 7088, a door of the banner vantage, in stream L under root 6319. I made no part of rulings-record-a42 or of its landing prep, and judged no earlier round of it. The final maker's report, the claim I read whole, is `M-RULINGS-RECORD-A42-prep-r2-7084-report.md` (22,971 bytes as saved, sha256 `5f2f82c57aecdd5fe5543658b00012c96e06ba3bee3317cc6cb73e3a3e527493`, the DRY-STAMP's `final_maker`). I checked the brief's sha256 with `shasum -a 256` before reading it, and it printed the value I was given. My start file records 2026-11-03T06:37:30Z, so my mandatory stop is 09:07:30Z. Every time below is UTC from the system clock unless it says IST.

**Verdict in one line.** My own engine dry, in my own fresh clone of main, reproduced the PACKAGE digest, the DRY-STAMP and all nine text files byte for byte. Door 7083's B1 is cured for this package: the B1 measure I re-ran is red on round 1's texts and green on round 2's. Its B2 is cured: the name comment now names no family, and every clause of it holds against REC and main's manifests. No text, manifest line or commit message has a NEW ruling-241 row outside the rulings file's five admitted lines. Every save equals its header and its source, and each pin matches. The guard passes on everything that enters main. No text names a register entry, and `## 320 · ` heads line 57 at the tip. Nothing here blocks; I record eight advisories. Verdict: SAFE.

Notation. `<H>` is the hand's checkout, `<E>` root's ceremony folder for this unit, `<W>` the reviews folder and `<S>` my scratch folder, each named in words only. I read `<H>` and `<E>` and wrote in neither. For engine runs I made my own fresh clone of main in `<S>` (`git clone --branch main --single-branch` from origin, `clone exit=0`, then a fetch of `claude/rra42-prep-7077` into a remote-tracking ref) and ran main's engine there with `PYTHONDONTWRITEBYTECODE=1 python3 -B -m tools.landing`, giving `<H>` as the hand and writing the output in `<S>`. My scripts live in `<S>/scripts`: `b1_7088.py`, `globs_7088.py`, `saves_7088.py`, `priv_7088.py`, `phone_7088.py` and `cover_7088.py`. The ruling-241 instrument is worker 6509's `r241_6509.py`, sha256 `52c7294d196ffd55ebe27cd0103b9a31357568ffa8d0d84bafdd2d1e46233ee2`, run unchanged from `<W>/6509/scripts`. In the result lines below I cut the trailing peak-RSS and seconds fields.

## 0. The package is root's

| item | measured | command, then result |
|---|---|---|
| tips on origin | prep `a15b2f02930b852aef1be6500a19baca6d91ed4e`, main `39432d8cf3698e2c5c53c455cf8a6389da70b460` | `git ls-remote https://github.com/librationhq/platform.git` at 06:38:11Z, the two refs |
| my clone | main, clean | `git rev-parse HEAD` gives `39432d8cf…`; `git status --porcelain \| wc -l` gives `0` after my dry and again at the end |
| the commits | 3 over `029dfb7f1`, 0 merges; merge base `029dfb7f175f6b45dd6539b794fff385b06fb052` | `git log --oneline 029dfb7f1..a15b2f029` lists 0425d03, 83f946e and a15b2f0; `git rev-list --count --merges` gives `0`; `git merge-base 39432d8cf a15b2f029`. Over the base, `git diff --numstat --no-renames` gives `115 0` for the rulings file and `406 0` for the manifest. 7084's commit, `git diff --numstat 83f946e02 a15b2f029`, gives `94 19` for the manifest alone |
| the manifest copy | byte-equal to the tip's blob | `git show a15b2f029:tools/landing/manifests/rulings-record-a42.toml \| cmp - <E>/rulings-record-a42.toml` gives `cmp=0` |
| my own `check` | `CHECK: every pre-merge refusal passed for RULINGS-RECORD-A42 on main at 39432d8cf; register entry 41 is next; nothing written`, exit 0 | `--tip a15b2f0…`, the manifest copy under its committed name; the FINAL MAKER line gives sha256 `5f2f82c57aecdd5f` |
| my own `dry` | `PACKAGE 01dddec1c622649a`, exit 0; 70 banner lines plus 1 blank at fix_plan.md line 19, longest 78; the entry goes after the log's line 1723; `The records lane: 8 reports in 1 part(s).` | ran 06:40:00Z to 06:41:13Z. A `cmp` of each of my ten output files against `<E>/out` gives ten `same` lines (the eight texts, `dry/land-msg.txt` and DRY-STAMP.json) |
| DRY-STAMP | date 2026-11-03, base `39432d8cf`, tip `a15b2f029`, final maker `5f2f82c5…`, manifest `1547125d…`, package `01dddec1c622649a`, eight text digests | read as JSON; byte-equal to root's |
| the code PR | my dry measured 72,090 bytes; root's console gives 72,122 | it is in no text; advisory A4 |
| the final maker | the REC save is 22,971 bytes: a 115-byte header line with its newline, one empty line, then W/7084/FINAL.md (22,855 bytes, sha256 `8a3a8508bf19328c40fb0036ab47d46a08af1871227c47d44395c72cf4fda750`, the value in my admission record); its last line is `COMPLETE` | `saves_7088.py` (`form True`, `pin True` against the stamp) |

Because my independent dry reproduced root's texts byte for byte, every generated figure below is the engine's own measure on main's tree. Where I could re-derive a figure by another route, I did, and I say which.

## 1. Door 7083's B1 and B2, at their root

**B1 (the law list and the log sentence).** I wrote my own measure, `b1_7088.py`. For each text, it removes the `manifest.QUOTED` spans and the quoted advisory headings. It then collects every `manifest.PATH_LINE` cite into `exchange/RULINGS_*` or `exchange/STANDING_AUTHORITY.md`, and every `manifest.RULING_REF` number. It compares both with the law-list rows of land-msg.txt. The wrapped banner is read with its prefixes stripped and its lines joined.
- Round 1's texts (`<E>/out-r1-a446a7ea`), red. land-msg.txt: outside the list, `exchange/RULINGS_2026-09-08.md:380` and `exchange/RULINGS_2026-10-16.md:21`. log-entry.txt: the same two. The banner and the joined wrapped banner: the first. These are door 7083's two cites.
- Round 2's texts, green. In every text, the only path-line cite outside the list is `exchange/RULINGS_2026-10-29.md:1`, the unit's own file's title line (`# RULINGS — 2026-10-29` at the tip). It is not a ruling, and main does not hold that file. Every `ruling N` the own words name is in the list (`not in list []` for all nine texts).
- The log sentence (log-entry.txt, main's `texts.refusal_sentence`, tools/landing/texts.py:203-225) is therefore true of this package as the engine's own terms define a cite.
- The cure is in the manifest. The last sentence of `what_it_is` (manifest :119) and the second clause of `[basis].statement` (:73) now name neither ruling by number or by file and line. I read the record at the tip: lines 19 and 29 each overrule ruling 10 for one purpose, and line 19 says it stands outside those purposes. So the new sentence holds, including "each for a single purpose" and "otherwise stands". On main, `exchange/RULINGS_2026-10-16.md` line 21 heads ruling 298, in a file dated 2026-10-16 that records his choices of that date, and it makes the separate records road standing for later rulings files. So "a later choice of his, of the sixteenth of October" holds. The root cause in the engine stands (advisory A1). Whether a reference in words counts as a cite is advisory A2.

**B2 (the name comment).** At the tip, manifest :7-10 list no family. They say the glob matches no saved name of any earlier unit whose tag begins with RULINGS, at the top level or below it, nor any other manifest's saved names, and that none of this unit's names matches another manifest's glob.
- REC by file name only: `ls -1d *-RULINGS-RECORD-A42-*` at the top level lists 13 names, exactly this unit's saves, and `find . -name '*RULINGS-RECORD-A42*'` at any depth gives `13`.
- The RULINGS-family names at REC's top level are RULINGS1, RULINGS1-LAND and RULINGS2. In `founder-sitting/` they are RULINGS, RULINGS-PREPARATION and RULINGS-RECORDS, plus two candidate rulings files. The glob matches none of them.
- `globs_7088.py` reads the globs of main's five other manifests (k1-native-refusal, landing-engine, landing-followup-1, living-loop-clock and staging-1, six patterns in all). None matches any of the 13 names (`of mine 0` six times), and the 13 names overlap none of their matches (`mine over theirs 0` six times).
- B2 is cured, and the clause is true over the whole population.

**Neighbours of the cure ("an addition falsifies its neighbours").** `diff` of round 1's land-msg.txt against round 2's changes lines 4, 8, 11, 13, 33, 41 and 43, adds 38 and 79-89, and changes 97. Each changed line is generated from the new tip or the new population, or is one of the cured sentences. I re-read every comment paragraph of the manifest at the tip against the tree:
- :12-15 (the earlier banner door is not this package's signing door, and its report is in the lane): true (lane row :107).
- :17-24 (the final maker is the prep maker whose commit is the tip, the latest to change this manifest): true, since `a15b2f029` is the tip and the last commit to touch the file.
- :26-30 (the lane's three tests; the earlier prep maker's report is in the lane; one precheck was stopped before it wrote a report): true. See sections 4 and 5, lane row :106, and `<W>/7047`, which holds `STOPPED-BY-ROOT` and no FINAL.md.
- :32-40: the record's line 3 names rulings 275 and 298 as its landing's basis. Line 21 on main opens with `## 298`, which `manifest.HEADING` does not match (`HEADING False`). The statement names that ruling by its date alone. All true.
- :42-48: the earlier rulings the record names are 10, 241, 275, 287 and 298 (by `RULING_REF` over the file at the tip). The engine reads 241, 275 and 287 as headings (`HEADING True`), and these are exactly `[unit].rulings`. Ruling 10's line, `exchange/RULINGS_2026-09-08.md:380`, opens with a numbered-list marker (`HEADING False`), and `## 10.` at `exchange/RULINGS_2026-09-12.md:199` is the line the engine reads for 10 (`HEADING True`, number 10). All true.
- :50-51 (the first prep added this one file; the second changed this file alone): true by the numstats above.
- The decision rows that cite the header comment (7020 A2, 7037 A2, 7052 A2) still hold at :42-48.
- The rows that say "this prep's check and dry read the moved trunk" (7052 A5, 7060 A7) hold for both preps, whose engine runs read main `39432d8cf`, past the base.

## 2. Each generated text against the record and the tree (mandate 1)

- **What changes, the numbers, the merged state.** 3 commits, none a merge. Each carries `Co-Authored-By: Claude Opus 5.5` (`grep -c` on `git log -1 --format=%B` gives `1` for each), and none carries a Landing-Basis line (`0` each). 2 files added, +521 −0 (115 + 406). Main's last migration is `0133_native_refusal_reaches_triage.sql` (`git ls-tree --name-only 39432d8cf db/migrations/ \| tail -1`), and the unit touches no `db/` path (`grep -c '^db/'` gives `0`). The ENABLE ALWAYS anchor 112 and the RLS anchor 64 equal LANDING-FOLLOWUP-1's landed message (`git log -1 --format=%B 9a23214`), and `git diff --stat 9a23214 39432d8cf -- db/` is empty. `tools/stranger_sources.json` binds 14 files. Neither added path is among main's 12 SEALED paths. Since the base, main changed `exchange/CHECKER_CHANGES.md` and no rulings file (`git diff --name-only 029dfb7f1 39432d8cf -- exchange/`). All held.
- **What it is, does not do, does not change** (land-msg.txt:3-9 and :91, the banner, the log entry). I read the rulings file at the tip by its headings, preamble and closing sections. There are ten headings, 315 at line 5 to 324 at line 90. The preamble names three question rounds and his session of 2026-10-29. The closing sections are at lines 105, 109 and 113. Each gloss in `what_it_is` matches its heading; for example, 317 is a spend cap on each of the two keys, and 324 is four standing delegations. The cured does-not-do bullet (7083 A9) now lists credential, key, spending and review page. It is true: none of them is set up by the file, whose line 113 says preparing it establishes no implementation of anything it permits.
- **The law list** (land-msg.txt:21-31). Ten rows: 275, 241, 287, 13, 123, 278, 279 and 290, then rules 36 and 38. My `check` passed rule 36's heading test, and I re-tested the three typed cites with `manifest.HEADING` (275, 241 and 287 each `True`). Every ruling the own words cite is in the list (section 1).
- **The doors** (land-msg.txt:33-39, the banner, the log entry). 6 door reports are carried, of 9. The 6 are 7024, 7025, 7060, 7061 and 7083 plus the signing door; the 9 add the held 7020, 7037 and 7052. Of the carried, 2 end REFUSED (7024 and 7083) and 4 SAFE. The SAFE count includes the signing door's, which holds only if a signing door signs SAFE. Each quoted opening heading is the report's own line 1 without its `#`. `carry.report` finds 2 B headings in 7024 and 2 in 7083, and the texts quote those four. 7037, held, ends REFUSED (one B heading) and is named, not quoted, as the stated rule says.
- **The records** (land-msg.txt:41, the log entry, the READMEs). The code lane holds 4 files under rule 38. The records lane holds 8 reports, 5 door and 3 maker (7028, 7032 and 7077), of 12 other reports: 8 in the lane plus 4 held. It is 1 part. Its eight carried files total 338,977 bytes by my sum of `carry.carried_bytes`, under the 400,000-byte threshold. 2 carried records have `<HOME>`, with 5 substitutions (7028 3, 7032 2; 7077, 7083 and the final maker 0). The README rows' bytes and digests equal my carried files: 7028 46,519 `9ec22dd3f9de6577`, original `cec4a359263d4290`; 7032 28,203 `134c6fd83f257ca1`, original `b489e5a828fb88be`; 7083 32,685 `08d5b2e7d80f1272`; the final maker 22,971 `5f2f82c57aecdd5f`. Every byte figure is labelled as bytes.
- **The advisories list** (land-msg.txt:43-89). 46 rows. 30 quote a heading: 7024's five, 7025's five, 7060's six, 7061's three and 7083's eleven. 16 name ids only: 7020's six, 7037's five and 7052's five. Held. I read each of the eleven new 7083 dispositions against door 7083's Advisory section. Ten match its words. The A11 row paraphrases the door more broadly (advisory A3).

## 3. The manifest's typed fields (mandate 2)

- **`[unit].rulings = "275 241 287"`, with no typed field for 315 to 324.** A heading-like scan of main's 18 `exchange/RULINGS_*` and STANDING_AUTHORITY files (`git ls-files`, walled names filtered) gives `highest heading-like 314 at or above 315 []`. So rule 36 bars any typed field for 315 to 324 before this record lands, and the typed form passes `check`. No text says the unit records no ruling. Each says ten decisions, one numbered heading for each, and the law list is headed as the law the unit is built to. Every text stays true of a unit whose purpose is those ten rulings. That the ten numbers go unnamed is door 7083's A2, dispositioned as left with the hand.
- **`[basis]`: founder, ruling 275 at `exchange/RULINGS_2026-10-13.md:49`.** Ruling 275 set the road a rulings file takes, alone and before any landing cites it. Ruling 298 made that road standing, and the record's line 3 names both, with his choices of 2026-10-29. The Landing-Basis types 275 and gives 298 in words with its date (section 1). That basis is true. The standing grant is 298's, as door 7083's A1 said, and the cure answers that advisory in words.
- **`[[decisions]]` coverage** (`cover_7088.py`, every `**A<n>.` heading in each door save of the lane and of not_carried): `rows 46 ids 51 decided 51`, with nothing missing, extra or duplicated, and no row keyed to a report that is absent. Per report, 7024 5, 7025 6, 7060 7, 7061 3, 7083 11, 7020 7, 7037 6 and 7052 6. Door 7083's B1 and B2 have no row: main's engine refuses any id not of the form `[AR][1-9][0-9]?` (tools/landing/texts.py:363 and the refusal in `advisories`). The texts quote both B headings in the door's own words, and the tip's commit message states their cure.
- **Placement and population.** `grep -n -i 'rulings-record-a42' <W>/STREAMS/L/LEDGER.md` prints 14 rows, registering 7017, 7020, 7024, 7025, 7028, 7032, 7037, 7047, 7060, 7061, 7077, 7083, 7084 and 7088. Ledger row 255 registers 7052, whose line is cut before it names the unit; its report's heading names this unit and head `0425d0385`.
  - Reports on the unit: 7047 has none, and 7088 is this report, the signing door's. That leaves 13 saved reports.
  - The lane holds 8: 7024, 7025, 7028, 7032, 7060, 7061, 7077 and 7083.
  - Not carried are 4: 7017, 7020, 7037 and 7052.
  - The final maker is 7084.
  - Each placement meets the lane comment's three tests (sections 5 and 6). Each held reason is true by counts. 7017's carried bytes screen `NEW 2`. The prechecks' carried bytes hold 3, 18 and 22 leading-tilde lines and one temporary-folder line each (advisory A5).

## 4. The saves (mandate 3)

`saves_7088.py` uses main's `carry.report`, `carry.carried_bytes` and `carry.guard` from my clone, and withholds the guard's message if it refuses. 13 REC files match the glob `*-RULINGS-RECORD-A42-*`, and no saved name is left unplaced (`covered []`). Each is one header line of the manifest's form, one empty line, then `<W>/<unit>/FINAL.md` byte for byte (`form True` 13 times).

| save | bytes | sha256 (16) | placed | pin = sha | read as | last | subs | carried guard |
|---|---|---|---|---|---|---|---|---|
| `DOOR-RULINGS-RECORD-A42-ordinary-7024.md` | 36,661 | `8a62c07eefac4840` | lane | yes | door 7024, first | REFUSED | 0 | passes |
| `DOOR-RULINGS-RECORD-A42-bypass-7025.md` | 53,453 | `012c3dbc35a67f72` | lane | yes | door 7025, first | SAFE | 0 | passes |
| `M-RULINGS-RECORD-A42-r2-7028-report.md` | 46,374 | `cec4a359263d4290` | lane | yes | maker 7028, 2 | other | 3 | passes |
| `M-RULINGS-RECORD-A42-r3-7032-report.md` | 28,044 | `b489e5a828fb88be` | lane | yes | maker 7032, 3 | other | 2 | passes |
| `DOOR-RULINGS-RECORD-A42-ordinary-r2-7060.md` | 43,719 | `b8ea96582a6be611` | lane | yes | door 7060, 2 | SAFE | 0 | passes |
| `DOOR-RULINGS-RECORD-A42-bypass-r2-7061.md` | 59,302 | `3b84207f2703ec7b` | lane | yes | door 7061, 2 | SAFE | 0 | passes |
| `M-RULINGS-RECORD-A42-prep-7077-report.md` | 38,435 | `678e0f6a0acc95de` | lane | yes | maker 7077, first | COMPLETE | 0 | passes |
| `DOOR-RULINGS-RECORD-A42-banner-7083.md` | 32,685 | `08d5b2e7d80f1272` | lane | yes | door 7083, first | REFUSED | 0 | passes |
| `M-RULINGS-RECORD-A42-7017-report.md` | 38,452 | `257ccec783186a36` | held | — | maker 7017, first | other | 4 | passes |
| `DOOR-RULINGS-RECORD-A42-precheck-7020.md` | 37,224 | `e8ce495bda605f5c` | held | — | door 7020, first | SAFE | 0 | passes |
| `DOOR-RULINGS-RECORD-A42-precheck-r2-7037.md` | 46,934 | `52e37c9309a8c1d0` | held | — | door 7037, 2 | REFUSED | 0 | passes |
| `DOOR-RULINGS-RECORD-A42-precheck-r2-7052.md` | 58,446 | `bc5560d07edf3e7c` | held | — | door 7052, 2 | SAFE | 0 | passes |
| `M-RULINGS-RECORD-A42-prep-r2-7084-report.md` | 22,971 | `5f2f82c57aecdd5f` | final maker | the stamp's | maker 7084, 2 | COMPLETE | 0 | passes |

The full sha256 of each of the eight lane saves equals its manifest row (`pin True` eight times), and the final maker's equals the DRY-STAMP's. The two new sources match my admission record: W/7083/FINAL.md is 32,570 bytes with sha256 `ef74bef5…`, and W/7084/FINAL.md 22,855 bytes with `8a3a8508…` (`shasum -a 256`; `wc -c`).

## 5. Ruling 241 (mandate 4)

Counts and classes only; no span is printed, quoted or paraphrased here. Corpus line of every run: `corpus: rulings blobs 18 founder files 15 normalized chars 1390940 distinct windows 1315717`.

- **Range mode**, `--frm 029dfb7f175f6b45dd6539b794fff385b06fb052` to `a15b2f029`: `FAILING HITS: 15 | by class: {'NEW': 5, 'PRIOR': 10} | T1 0 T2 15 | messages 3`. The five NEW rows are at `exchange/RULINGS_2026-10-29.md` lines 7, 9, 13, 15 and 43 (lengths 31, 51, 301, 206 and 27), the admitted set. The ten PRIOR rows are all in the manifest. None of the three messages fails.
- **`--textfile`:**

| file | result |
|---|---|
| land-msg.txt, and dry/land-msg.txt | PRIOR 8, NEW 0 each |
| banner.txt, banner-wrapped.txt, the wrapped banner with its prefixes stripped and its lines joined | PRIOR 1 each, NEW 0 |
| log-entry.txt | PRIOR 1, NEW 0 |
| README-doors.md, README-makers.md, README-records-1-doors.md, README-records-1-makers.md | PRIOR 1 each, NEW 0 |
| DRY-STAMP.json | 0 hits |
| the manifest at the tip | PRIOR 10, NEW 0 |
| the manifest's ten comment paragraphs, each joined into one line | PRIOR 4, NEW 0 |
| the new lane report 7083, carried | PRIOR 9, NEW 0 |
| the lane report 7077, carried | PRIOR 7, NEW 0 |
| the final maker 7084, carried | PRIOR 5, NEW 0 |
| the held 7017, carried | NEW 2, PRIOR 7 (held for it) |

So no NEW row stands anywhere in a generated text, the manifest or a message. The only NEW rows are the rulings file's five admitted lines and the held maker report. The other six lane reports' carried bytes are unchanged (their pins hold); door 7083 measured each as NEW 0, and I did not re-run them.

This report, screened before I finished: see section 10.

## 6. The person-data and private-reference guard (mandate 5)

`priv_7088.py` runs main's `carry.guard`, the tree's own person-data guard plus its receipt, digest-claim and account-name checks, over every file in my dry's output, the manifest, the three commit messages, and the carried bytes of the eight lane saves and the final maker. It passes on all 23.
- A pattern count over the same set (counts only): home path, account name, leading-tilde, temporary-folder, user-folder and hand-worktree shapes are `0` everywhere.
- The only e-mail shape is the commit trailer's no-reply address, once in land-msg.txt and once in each message (my filter admits only that address or an example.edu one; I printed neither).
- Every 10-digit phone shape in the carried reports lies inside a hex run of 16 or more characters. `phone_7088.py` classes them by form only: 7025 3, 7028 3, 7032 6, 7060 6, 7061 6 and 7077 2, all `inside hex run>=16`.
- Fictional data only: no person, no real address, no real number. No member-facing words are in the package, and I wrote none here.

## 7. The landing order (mandate 6)

- `## 320 · ` heads line 57 of `exchange/RULINGS_2026-10-29.md` at the tip (`git show a15b2f029:exchange/RULINGS_2026-10-29.md \| grep -n '^## '`). Main changed no rulings file since the base, and no file on main heads 315 or above, so the merged tree heads 315 to 324 where the tip does. engine-followup-2's cite of ruling 320 can stand once this record lands.
- No text of this package names a register entry. Every "register" in the eight texts and the manifest is "no register entry" or "retain existing register history": land-msg.txt:7, :17 and :95 (twice), the banner twice, the wrapped banner at its lines 20 and 39, and manifest :63, :122 and :128. The unit changes no register file. "register entry 41 is next" stands in the check console only.

## 8. Slips, disclosed

1. One `echo` of a bare `=====` failed under zsh (`==== not found`), and one `grep -o` pattern exceeded ugrep's limits and printed an error. Both only read.
2. My first glob script split each glob at its first slash and reported 0 matches. I fixed it to the last slash and re-ran; the result above is the re-run.
3. A loop over main's `land:` commits ran past the tool's 120 s limit and finished in the background. It only read history.
4. One `sleep` before a read was blocked by the harness and ran nothing.
5. To judge the texts and the basis, I printed on my terminal: the manifest and the texts whole; the rulings file's headings, preamble and closing sections and its lines naming ruling 10; ruling 298 on main with its file's opening lines; and the first 600 characters of ruling 275's line. None is quoted here.
6. Two of my `python3 -I -c` reads imported main's modules from my clone without `-B`. `git status --porcelain` in my clone stayed `0`.
7. My clone holds main's whole tree, which includes names under walled folders. I opened none. My heading scan read `git ls-files 'exchange/RULINGS_*.md'` with walled names filtered. A directory-name check of REC's 19 subfolders matched no walled name (`0`).

## 9. The clock at finish

`date` at 07:02:25Z read `Tue Nov  3 12:32:25 IST 2026`. The local date is still 2026-11-03, the stamp's, so `run` on this host can use this package until 2026-11-03T18:30Z. I wrote this report before the mandatory stop at 09:07:30Z.

## 10. This report, screened

Before I finished, I screened this file with `r241_6509.py --textfile` and ran `priv_7088.py`'s guard and pattern counts over it. The results are below.

- `r241_6509.py --textfile` on this file: `FAILING HITS: 13 | by class: {'PRIOR': 13} | T1 0 T2 13 | messages 0`, so NEW 0. My first draft screened NEW 1, a 30-character run in the verdict paragraph's last sentence. I re-worded that sentence and re-screened.
- `selfguard_7088.py` (main's `carry.guard` plus counts): the guard passes. The account name, home path, leading-tilde, temporary-folder, user-folder, hand-worktree and e-mail shapes are each 0.

## BLOCKING

**None.**

## Advisory

- **A1. B1 is cured in this manifest; its root cause in the engine stands.**
  - The log sentence states a universal (tools/landing/texts.py:212-213), and `law_list` can carry only typed cites and `ruling N` names whose heading the engine reads (texts.py:452-480). `check` does not refuse a manifest's `path:line` into a rulings file that the list cannot carry, so a later manifest could re-open B1 unseen.
  - Root's 11:29 IST entry in DECISIONS queues this for the engine follow-up. A refusal in `check`, or a narrowed sentence, would close it.
- **A2. The texts now refer to rulings 298 and 10 in words only.**
  - "a later choice of his, of the sixteenth of October" (land-msg.txt:97, log-entry.txt) and "one earlier ruling" (land-msg.txt:4, the banner, the log entry). I read "cite" as the engine's own field rules use it, a number (`RULING_REF`) or a location (`PATH_LINE`), and under that reading the log sentence holds. Under the competing reading, any reference however phrased, it would not hold for either ruling.
  - A reader of the landed texts cannot reach either ruling's line from them. The landed manifest's comment keeps 298's line (:34) and describes 10's, and the record keeps both lines.
- **A3. The decision row for 7083's A11 paraphrases the door more broadly than it wrote.**
  - Manifest :406 and land-msg.txt:89 say "every landing so far bears it", ending "as the door wrote". Door 7083 wrote "every engine landing so far".
  - Of the 23 first-parent `land:` commits on main, 6 bear the phrase "in the hand's words". The four engine landings (e8f0f0e, 964299d, 029dfb7, 9a23214) bear it 3 times each, and two earlier landings (f3ed164, 35ce008) once each; 17 bear it 0 times.
  - In its own clause, after "the label is the engine's own" and with "over a prep maker's words", the row reads as engine landings, and that holds. Optional at the next manifest commit: "every engine landing so far".
- **A4. The code PR's byte figure again did not reproduce to the byte.**
  - My dry measured 72,090 bytes and root's console gives 72,122: the same 32-byte offset door 7083 saw in round 1 (84,061 against 84,093). The figure is in no text, and both are far under the threshold. The cause is not established.
- **A5. Two held reasons name the tilde paths and not the temporary-folder line.**
  - 7037's and 7052's carried bytes each hold one temporary-folder line besides their 18 and 22 tilde lines. Their `why` names the tilde paths only. That is true and sufficient, but less complete than 7020's, which names both.
- **A6. Door 7083's B1 and B2 have no disposition in any generated text.**
  - The engine refuses B ids in `[[decisions]]`, so a reader of the landing message sees 7083 REFUSED and then the signing door. Only the tip's commit message, which enters main's history through the merge, says the manifest was cured. The same holds for 7024's B findings. A cure line for a carried refusal could be an engine follow-up.
- **A7. The gate's route is root's step after this report.**
  - If spine-statespec times out, root's 11:29 IST entry sends the landing through A44.1's bridge, with the note in the PR body. The frozen texts say the full oracle's verdict is the gate capture's (land-msg.txt:93), and the Landing-Basis names the gate's capture and CI. Neither claims a green gate.
  - The record's line 113 lists the whole gate among what was required (7061 A3, left with the hand and the ordinary door).
- **A8. Door 7083's A2, A3, A7 and A8 carry forward as dispositioned, and I concur.**
  - My numbering measure at 39432d8cf: the highest heading-like number is 314, and none is 315 or above. Root's own re-check at the landing base is still owed (7060 A1, 7061 A1, 7083 A7).

## Could not verify

- Root's `run` and `gate`, CI's verdict, and the records part's own texts: they come after this report.
- Root's 72,122-byte code PR figure (A4).
- The ENABLE ALWAYS 112 and RLS 64 anchors by any instrument other than main's engine. They equal LANDING-FOLLOWUP-1's landed message, and `db/` is unchanged since.
- The A42 founder record in root's folder: I did not read it, and the screen reads it as corpus.
- Whether each of the four engine landings carried the label over a prep maker's words (A3): I counted the label, not who drafted beneath it.
- Precheck 7047's absent report: its folder holds `STOPPED-BY-ROOT` and no FINAL.md. I have no other evidence.
- The six earlier lane reports' screens: their pins hold, and I relied on door 7083's NEW 0 for them rather than re-running.

SAFE
