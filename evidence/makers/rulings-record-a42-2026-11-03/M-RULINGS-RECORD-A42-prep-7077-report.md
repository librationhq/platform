*Saved verbatim from the report of maker 7077 on RULINGS-RECORD-A42; nothing below this line is added or removed.*

#7077 — MAKER, landing prep of rulings-record-a42 (id `RULINGS-RECORD-A42`): one manifest commit on the unit's doored head, on `claude/rra42-prep-7077` at `83f946e027dcbccb4a6db4288ea9c4bd9b398cfb`

Worker 7077 (Opus 5.5, xhigh), stream L, under root 6319. I checked the brief's sha256 against the value I was given before reading it, and they matched. STARTED records `2026-11-03T03:28:46.506820+00:00`, so the mandatory stop is 05:58:46Z and the hard stop 06:08:46Z. Every time below comes from `date -u` or a script's UTC clock.

Notation: W is the reviews folder, H the hand's checkout, `<T>` my worktree (made by the brief's own `worktree add` command), `<F>` my fresh GitHub clone of main, `<S>` my scratch folder, `<S>/i/origin.git` my stand-in origin, `<S>/hand` a stand-in of H's REC holding my saves (H itself is never written), `<S>/merged` the merged tree of witness 3. Paths such as `scripts/…`, `evidence/…`, `msgs/…` and `saves/…` are relative to this report's own folder.

## Status first

- **Built on:** `0425d03853b0f0472635645d559519f746e45e30`, the head of `claude/rulings-record-a42-7028` (one commit over `029dfb7f1`, adding only `exchange/RULINGS_2026-10-29.md`, +115). The worktree command printed `HEAD is now at 0425d0385 exchange: record the founder's ten choices of 2026-10-29 as rulings 315 to 324`. `git merge-base 39432d8cf 0425d0385` printed `029dfb7f175f6b45dd6539b794fff385b06fb052`.
- **Main for every measurement:** `39432d8cf3698e2c5c53c455cf8a6389da70b460` in `<F>` (`git clone --branch main --single-branch`; `rev-parse HEAD` printed it; porcelain 0). It is #348 to #350 over `029dfb7f1` (`git log --oneline --first-parent 029dfb7f1..39432d8cf`, three lines).
- **The branch:** two commits over `029dfb7f1`: the unit's own `0425d0385` unchanged, then mine.

| # | commit | tree | parent | message |
|---|---|---|---|---|
| 2 | `83f946e027dcbccb4a6db4288ea9c4bd9b398cfb` | `341ae4dfe3971b91e4aa6a2f276359d6372e238c` | `0425d0385` | `msgs/m1.txt` |

- **Branch sha pushed:** none to origin. `83f946e02` was pushed only to my stand-in `<S>/i/origin.git`, after witness 8 read clean.
- **What this prep changed:** it added one file, `tools/landing/manifests/rulings-record-a42.toml`, in one commit. It wrote no other file in the tree. Outside the tree it wrote ten saves under `saves/`, its scripts, evidence and message, and this report.

**Re-measured claims of the brief.**
- rulings-record-a42 at `0425d0385`: one commit over `029dfb7f1`; `git diff --stat 029dfb7f1 0425d0385` printed `1 file changed, 115 insertions(+)`. True.
- Doors 7060 (ordinary) and 7061 (bypass): each FINAL.md's last line is `SAFE`, and each heading names head `0425d0385`. True.
- **"precheck 7054 SAFE" is not true of this unit.** 7054 is the precheck of t3-trail-ledger (its brief and heading, and the ledger row registered 2026-11-02T18:09:49Z). The precheck of this unit at `0425d0385` that ends `SAFE` is **7052** (heading: every check passed, check 5 under KNOWN-ROOT, check 10 complete; last line `SAFE`). I placed 7052, and did not place 7054.

## The rulings file's own screen (brief: stop for root on a NEW hit)

Instrument: W/6509's `r241_6509.py`, sha256 `52c7294d196ffd55ebe27cd0103b9a31357568ffa8d0d84bafdd2d1e46233ee2`; corpus line `corpus: rulings blobs 18 founder files 14 normalized chars 1389738 distinct windows 1314544`.
- `--textfile` on the file at the tip (`evidence/r241-rulings-file.txt`): `FAILING HITS: 5 | by class: {'NEW': 5} | T1 0 T2 5 | messages 0`.
- Range mode over `029dfb7f1..0425d0385` (`evidence/r241-range-unit.txt`): `FAILING HITS: 5 | by class: {'NEW': 5} | T1 0 T2 5 | messages 1`.
- The five rows by location and length only: lines 7 (31), 9 (51), 13 (301), 15 (206) and 43 (27). Each names one corpus file, the hand's A42 founder record in root's folder.
- These are the same five rows, line for line and length for length, that precheck 7052 and doors 7060 and 7061 measured and judged at this head (the founder's own operative clauses inside the record's quotation marks and blockquote). No row is new beside the doored set.
- **My reading, which root must confirm:** the brief's stop is for a hit beyond what the doors judged, since all three doors report these five rows and root ordered this prep on their verdicts. I therefore went on. If root meant the class NEW as such, every later step of this prep waits on root's word. This is For root item 1.

## The messages' screen

- Range mode over `029dfb7f1..83f946e02` (my head; `evidence/r241-range-head.txt`): `FAILING HITS: 15 | by class: {'NEW': 5, 'PRIOR': 10} | T1 0 T2 15 | messages 2`. No message row fails. The five NEW rows are the rulings file's doored rows above, and the ten PRIOR rows are in my manifest.
- My first message's subject held a 27-character run whose underlying class was NEW (a run that matches a rulings file on main, in a message). I re-worded the subject alone and amended the commit over an identical tree (Slips 4). My message in `--textfile` mode is under witness 7.
- The rulings file is the unit's only T2 file besides my manifest, and its five rows are those above. No message was rebuilt (none has a NEW row).

## The name, and why

`[unit].id = "RULINGS-RECORD-A42"`, `[records].door_tag = "RULINGS-RECORD-A42"`, `globs = ["exchange/session-2026-10-11-claude/*-RULINGS-RECORD-A42-*"]`.
- The ledger names the item `rulings-record-a42`. The id is that name in capitals, so the evidence folders become `rulings-record-a42-<date>`, and the signing door must be named `DOOR-RULINGS-RECORD-A42-banner[-rN]-NNNN.md`.
- REC's top folder holds saves of two earlier rulings records, tagged `RULINGS1` and `RULINGS2` (nineteen names), and its `founder-sitting/` folder two names tagged `RULINGS-RECORDS`. The dash-bounded glob reads the top folder only and matches none of them.
- Save names: the tag, then the door's vantage, then `-rN-` for the unit's later round, then the worker. The doors' round 2 read `0425d0385`; the makers' rounds 2 and 3 are the cure (7028) and its finishing (7032). The prep maker's name says `prep`.
- Under main's engine every save reads as the kind, agent and round intended (`evidence/e2-main-engine.txt`, column 3).
- Witness 5 is below.

## The manifest, field by field

| field | value | source |
|---|---|---|
| `[unit].title` | ten decisions the founder took in one sitting, written down as numbered rulings in a new file of their own | the record's own first paragraph, in my words; no digit (the field rule refuses a digit run) |
| `[unit].branch`, `tip`, `base` | `claude/rra42-prep-7077`; `self`; `029dfb7f1…` | the brief; the merge base |
| `[unit].rulings` | `275 241 287` | the earlier rulings the record cites (its lines 3 and 61) whose lines on main the engine reads as their heading (the probe below) |
| `[deps]` | no key; a comment | ruling 282 (`exchange/RULINGS_2026-10-14.md:19` on main): no migration, no settings row, no register entry, no sealed path |
| `[merge]` | `mechanics = "merge"`, no `[[merge.file]]` row | no file changes on both sides since `029dfb7f1` (the unit adds two files main lacks); the dry printed no resolved file |
| `[basis]` | `founder`, `2026-10-13`, ruling 275 at `exchange/RULINGS_2026-10-13.md:49`, a statement in my words | see "The basis" |
| `[basis].session`, `co_author` | `https://claude.ai/code/session_01RY4PqMGdXLPUnMFHHEmPek`; `Claude Opus 5.5` | main's newest form, `landing-followup-1.toml`, and my commit's trailers |
| `[[basis.cites]]` | three rows: 275, 241, 287 | each opening is its line's heading marker on main (`evidence/rulings-at.txt`) |
| `[records]` | tag and glob above; `final_maker = { path = ".../M-RULINGS-RECORD-A42-prep-7077-report.md", sha256 = "at-dry" }`; 6 lane rows; 4 not_carried rows | "The saves" |
| `split_bytes` | not typed | the dry's code PR line did not ask for one: 45,543 bytes against the default 400,000-byte threshold |
| `[substance]` | `what_it_is`, `what_it_does_not_do`, `what_does_not_change`, `merge_note`, `revert`; no `checker_moves` | the record's text and the diff; `checker_moves` is owed only when the cites name ruling 64 or 89, and they do not |
| `[[decisions]]` | 35 rows covering 40 advisory ids of 7 door and precheck reports | "The decisions" |

**What the engine admits for rulings the unit itself introduces** (`scripts/probe_7077.py`, main's engine run read-only on variants of the committed manifest; `evidence/probe-rulings.txt`). Verbatim:
- `(0) the committed manifest, cites: PASS`
- `(1) [unit].rulings adds 315, no cite row, cites: REFUSE: [unit].rulings names ruling 315, and no [[basis.cites]] row cites a line on main that heads it (rule 36)`
- `(2) [unit].rulings adds 315, field rule: REFUSE: [unit].rulings names ruling 315, which no rulings file on main heads (rule 36)`
- `(3) a cite row for 315 at its heading in the unit's file, cites: REFUSE: exchange/RULINGS_2026-10-29.md:5 does not open '## 315 · '`
- `(4) the same row read in the hand's checkout (at = hand), cites: REFUSE: no such report in the hand's checkout: exchange/RULINGS_2026-10-29.md`
- `(5) a founder basis on 315 at its heading, cites: REFUSE: [basis].ruling names ruling 315, and no [[basis.cites]] row cites a line on main that heads it (rule 36)`
- `(6) a typed field naming ruling 315, field rule: REFUSE: [substance].merge_note names ruling 315, which no rulings file on main heads (rule 36)`
- `(7) a cite row for the standing records process at its line, cites: REFUSE: exchange/RULINGS_2026-10-16.md:21's opening '## 298 — ' is not exactly its line's heading marker: a cite's words are its `what``
- `(8) a cite row for the overruled earlier ruling at the line the file cites, cites: REFUSE: exchange/RULINGS_2026-09-08.md:380's opening '10. ' is not exactly its line's heading marker: a cite's words are its `what``
- `engine map: {10: ('exchange/RULINGS_2026-09-12.md', 199), 298: None, 314: None, 315: None, 324: None} highest mapped 293`

So the engine admits the unit's own rulings in no typed field. Even a hand-checkout cite (4), were H to hold the file, sets no ruling number: by checks.py:241-248 such a row is skipped before `_ruling` is set. The form I typed leaves them out of every typed field, and names them only in a manifest comment. That form is true and the engine admits it, so this is not the brief's stop. Two earlier rulings the record cites cannot be typed either:
- the one the record names as narrowly overruled: its line is a numbered-list line, and the engine's map gives that number to another file's heading;
- the standing records process at `exchange/RULINGS_2026-10-16.md:21`: its heading form is not one the engine reads.

**The basis.** The record's own first paragraph says its landing rests on ruling 275 and on the line `exchange/RULINGS_2026-10-16.md:21`, with his dated choices of that session. Ruling 275 is headed on main in a form the engine reads, so `founder` on 275 is admitted, and the record names it. The second line can be neither a cite nor the basis's ruling (probe 7), so the statement names it by file and line, which the field rule admits as a `path:line` cite.
- The founder's choices themselves are kept in root's A42 record in W/6319. No `FOUNDER-RULINGS-A42-*` file exists. The screen names the A42 directive file as the corpus of the five rows, and an A42 questions file sits beside it. The manifest names neither path.
- The precedent for this form is the record of 2026-10-14, landed as #337 before the engine existed. Its basis rested on his word in session, recorded in the file it carried, and on ruling 275's road (`git log -1 --format=%B fafca3c`).
- The alternative is `unattended` with a gloss, the form root confirmed for NA-1. I did not take it: the rulings the landing rests on are in rulings files on main. For root item 3.

**Checks behind the substance.**
- `git diff --stat 029dfb7f1 83f946e02`: two files added, the rulings file (+115) and the manifest (+331).
- The ten headings are at the rulings file's lines 5, 23, 33, 41, 49, 57, 63, 69, 82 and 90 (`evidence/rulings-at.txt`, the tip's map). The three closing sections are at 105, 109 and 113.
- The earlier overruling: the file's lines 19 and 29 each name that earlier ruling as overruled for one purpose, and its line 111 says it is the only earlier ruling named as overruled, by two of the ten.
- The record says its numbering follows the highest number on main when it was prepared and that a landing re-checks it. At `39432d8cf`, no rulings file changed since `029dfb7f1` (`git diff --stat 029dfb7f1 39432d8cf -- 'exchange/RULINGS_*' 'exchange/STANDING_AUTHORITY.md'` printed nothing). The highest heading-like number over the 17 rulings files is 314, at `exchange/RULINGS_2026-10-17.md:5`, and none is 315 or above. That is my measurement, not the landing's re-check.

**Re-sweep after the last edit.** The first full form screened `NEW 6` in my own prose (`evidence/r241-manifest-draft1.txt`). I re-worded each, screened four more times, and re-ran the field rule after each edit. The dry's texts then showed me four sentences to make true:
- the merge note said one added file where the unit adds two;
- the reversal's scope left the manifest out;
- the title and one bullet stated a universal about later units that a later landing could falsify.
I re-worded all four, re-screened, and amended the unpushed commit (Slips 4). I then re-read every comment, field and row against its source.

## The decisions

`scripts/coverage_7077.py` (`evidence/decisions-coverage.txt`), verbatim:
```
reports 7; ids in the reports 40; ids in the rows 40; rows 35
missing []
extra []
duplicates []
```
- The ids, by the engine's heading form (`evidence/advisory-ids.txt`): 7020 A1-A7, 7024 A1-A5, 7025 A1-A6, 7037 A1-A6, 7052 A1-A6, 7060 A1-A7, 7061 A1-A3.
- Rows that rest on the record:
  - 7024 A1 to A4 are answered by the cure maker 7028's commit and report, as door 7060 measured in its A7 (each cured).
  - 7020 A5 is answered by 7028's checker, whose map mode prints that row (7028's report says so).
  - 7020 A3 is taken: 7017's report is held for exactly those two runs.
  - The precheck rows are noted as the precheck's own measures.
- **Every row whose disposition opens "left with the hand" (12 rows) is my proposal. No root ruling covers it.** Each is listed for root.

## The saves, their screen and their placement

**The population, measured.** `scripts/popscan_7077.py` counted lines naming `rulings-record-a42`, the rulings file, `315 to 324` or `rra42` in every W unit's BRIEF, FINAL and REPORT files from 5159 to 7999. It found 45 units (`evidence/population-scan.txt`), and I read each one's brief heading.
- **On this unit (10 reports):** maker 7017 and precheck 7020, doors 7024 and 7025 (round 1, head `8fad0ab40` on `964299d78`); makers 7028 and 7032, prechecks 7037 and 7052, doors 7060 and 7061 (round 2, head `0425d0385`).
- **Registered with no report:** 7047 holds `STOPPED-BY-ROOT` and no FINAL.md or REPORT.md.
- **Excluded, each about another item:**
  - live-model-suite (6735, 6738, 6740, 6741, 6746, 6750, 6756, 6757, 6767, 6774);
  - engine-followup-2 (7015, 7016, 7018, 7019, 7022, 7029, 7035, 7041, 7042, 7045, 7046, 7050, 7058, 7068, 7069);
  - t3-trail-ledger (7026, and 7054 by its brief);
  - LANDING-FOLLOWUP-1's banner doors (7030, 7033, 7038, 7055) and EM-1-J6's (7059, 7066);
  - rulings-record-seating (7071, which appends a further ruling to the same file; brief only).
  Their briefs and reports name this record as a basis, a dependency or a train row.
- No file name in H's REC, at any depth, carries a `-NNNN` form of any of this unit's workers' numbers today, so all ten saves are new. A `find` over REC for those numbers and for `*RULINGS-RECORD*` printed two names, both in REC's `founder-sitting/` folder and both of an earlier unit tagged `RULINGS-RECORDS` (workers 5194 and 5196). My glob is dash-bounded and reads REC's top folder only, so it reaches neither (witness 5).

Each save is decision H's header line, one empty line, then the FINAL.md bytes unchanged (`scripts/saves_7077.py`). Its byte check printed `equal True` for all ten (`evidence/saves-check.txt`).

Screen: `scripts/e2_7077.py`, W/7023's `e2_7023.py` with only its glob and docstring changed. It runs carry.report, carried_bytes and guard with main's engine in `<F>`, then `r241_6509.py --textfile` on the carried bytes against `0425d0385`, and counts E2-P's private-reference lines (`evidence/e2-main-engine.txt`). Main's engine is the only engine of this prep.

| save (`saves/`) | bytes | sha256 (16) | read as | subs | NEW | PRIOR | E2-P | guard | last | placed |
|---|---|---|---|---|---|---|---|---|---|---|
| `M-RULINGS-RECORD-A42-7017-report.md` | 38,452 | `257ccec783186a36` | maker 7017, first | 4 | 2 | 7 | 0 | passes | other | not_carried |
| `DOOR-RULINGS-RECORD-A42-precheck-7020.md` | 37,224 | `e8ce495bda605f5c` | door 7020, first | 0 | 0 | 7 | 3 | passes | SAFE | not_carried |
| `DOOR-RULINGS-RECORD-A42-ordinary-7024.md` | 36,661 | `8a62c07eefac4840` | door 7024, first | 0 | 0 | 5 | 0 | passes | REFUSED | lane |
| `DOOR-RULINGS-RECORD-A42-bypass-7025.md` | 53,453 | `012c3dbc35a67f72` | door 7025, first | 0 | 0 | 3 | 0 | passes | SAFE | lane |
| `M-RULINGS-RECORD-A42-r2-7028-report.md` | 46,374 | `cec4a359263d4290` | maker 7028, 2 | 3 | 0 | 9 | 0 | passes | other | lane |
| `M-RULINGS-RECORD-A42-r3-7032-report.md` | 28,044 | `b489e5a828fb88be` | maker 7032, 3 | 2 | 0 | 5 | 0 | passes | other | lane |
| `DOOR-RULINGS-RECORD-A42-precheck-r2-7037.md` | 46,934 | `52e37c9309a8c1d0` | door 7037, 2 | 0 | 0 | 8 | 18 | passes | REFUSED | not_carried |
| `DOOR-RULINGS-RECORD-A42-precheck-r2-7052.md` | 58,446 | `bc5560d07edf3e7c` | door 7052, 2 | 0 | 0 | 16 | 22 | passes | SAFE | not_carried |
| `DOOR-RULINGS-RECORD-A42-ordinary-r2-7060.md` | 43,719 | `b8ea96582a6be611` | door 7060, 2 | 0 | 0 | 2 | 0 | passes | SAFE | lane |
| `DOOR-RULINGS-RECORD-A42-bypass-r2-7061.md` | 59,302 | `3b84207f2703ec7b` | door 7061, 2 | 0 | 0 | 8 | 0 | passes | SAFE | lane |

- E2 holds four reports. 7017 holds two NEW runs (lengths 29 and 30); one corpus file is a rulings file on main and the other a founder file in root's folder.
- The three prechecks are held for E2-P lines alone. By pattern only (`scripts/privclass_7077.py`, `evidence/e2p-classes.txt`): 40 lines are leading-tilde paths. Three lines, one in each precheck, also hold a path under the system's temporary folders. No span is printed.
- The lane is 6 reports, 267,553 bytes as saved (sum of the six save sizes); the dry says one part.
- The full sha256 of every lane row is in the manifest and `evidence/saves-check.txt`. The final maker's save (`M-RULINGS-RECORD-A42-prep-7077-report.md`, this file under its header) is written after this file is final. Its sha256, guard and screen are in COMPLETION.json.

## The earlier lineage

None to place apart. The round-1 reports judged an earlier head of the same item on an older base, and the brief puts every report on the item into a save with a lane or not_carried row. All four round-1 reports are saved and placed above, so no comment form under root's ruling (3) is used.

## Witnesses, each with its verbatim result line

**1. Scope** (`evidence/w1.txt` holds the commands):
- `git diff --name-only 0425d03853b0f0472635645d559519f746e45e30 83f946e027dcbccb4a6db4288ea9c4bd9b398cfb` printed `tools/landing/manifests/rulings-record-a42.toml` alone.
- No commit was rebuilt. `archmap --check` at my head: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `archmap exit=0`.
- The added lines hold no home path, no W path, no account name and no walled path. The A3 scan below found none of these classes, and the manifest's private-reference line count is 0.
- Worktree porcelain: 0 lines.

**2. check and dry, over a fresh clone of main at `39432d8cf`, main's own `tools/landing` on PYTHONPATH** (`scripts/standin_7077.sh`, `scripts/w2_7077.sh`; `evidence/standin.txt`, `evidence/w2-i-r3-check.txt`, `evidence/w2-i-r3-dry.txt`):
- stand-in: `i standin main 39432d8cf3698e2c5c53c455cf8a6389da70b460 clone HEAD 39432d8cf3698e2c5c53c455cf8a6389da70b460 origin-url <S>/i/origin.git ls-remote 39432d8cf369 porcelain 0`.
- `check`: `CHECK: every pre-merge refusal passed for RULINGS-RECORD-A42 on main at 39432d8cf; register entry 41 is next; nothing written`.
- `dry`: `PACKAGE 62ace45613ab3bbe — the texts are in <S>/i/w2-i-r3-out; the signing door's report must quote this line.` (`evidence/w2-i-r3-dry.txt`; tip `83f946e02`)
- That run used a placeholder of my report in the stand-in hand (a header and two lines, never saved in W or REC), because this report did not yet exist. Its digest stands for that run only. Witness 6's run with this report's saved form is in COMPLETION.json.
- The merge lines (land-msg.txt:13-14): `The merge is `git merge --no-ff --no-commit 83f946e02`, then quit, so no merge state is left. The gate's commit is one commit on main.` and `On this base 2 branch-side files land at the tip's blob (`exchange/RULINGS_2026-10-29.md` and `tools/landing/manifests/rulings-record-a42.toml`).` The banner gives `0 clean merges` and `0 resolved files`.
- The code PR: `The code PR: its diff, measured as the CI door measures it, is 45,543 bytes, against the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it.`
- The records lane: `The records lane: 6 reports in 1 part(s).`
- fix_plan and log: `Would insert 64 banner lines + 1 blank at fix_plan.md line 19, directly under the Now anchor (longest line 78); would append the six-line entry after the log's line 1723.`
- The counts the texts state, each checked against my population:
  - "5 door reports carried, of the 8 door reports the hand saved and this manifest names": 7024, 7025, 7060 and 7061 in the lane plus the signing placeholder; 7 door saves plus the placeholder.
  - "of the carried, 1 ending REFUSED and 4 ending SAFE": 7024; the other three and the placeholder.
  - The held 7037 is named as ending REFUSED. It is the only held door report whose last line is REFUSED.
  - "6 reports, 4 door and 2 maker or investigator, of the 10 other reports": the lane and the four held.
  - "19 rows quote their door's own heading … 16 rows name their ids only": the rows of 7024, 7025, 7060 and 7061, and those of 7020, 7037 and 7052.
- A real run differs: it reads open pull requests, refuses the stand-in origin, and pins the real final maker's bytes.
- Earlier heads, each pushed only to my stand-in (Slips 4): `5e023382e` gave `PACKAGE 48b05f421891933d`; `da41257cb` gave `PACKAGE 8176b7efa1066dee` and `358559930` (the same tree) `PACKAGE 5fb4cb9a4200247c`, each `CHECK` passing, with a code PR of 45,465 bytes and one records part.

**3. The merged tree** (`<S>/merged`: a shared clone of `<F>`; `git merge --no-ff --no-commit 83f946e02` printed `Automatic merge went well`, and the staged set is the two added files; merged commit `626d08c42ad4b9389cf390c914655bac67296307`, parents `39432d8cf` and `83f946e02`, tree `b8c71735f`, never pushed). merge.py resolves nothing here, since no `[[merge.file]]` row exists and no file changed on both sides. `archmap --check` on it: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `merged archmap exit=0`. Runs (`scripts/w3_7077.sh`; `evidence/w3-log.txt`), one module at a time, worker 7077, GATE-ACTIVE absent and the oracle count 0 before each:
- `04:48:28Z mac314-test_landing_engine: Python 3.14.3 Ran 117 tests in 532.814s OK  skip-lines 0 mac314-test_landing_engine exit=0`
- `04:49:14Z mac314-test_fictional_register: Python 3.14.3 Ran 13 tests in 45.096s OK  skip-lines 0 mac314-test_fictional_register exit=0`
- `04:50:12Z mac314-test_pii: Python 3.14.3 Ran 18 tests in 57.216s OK  skip-lines 0 mac314-test_pii exit=0`
- `04:52:39Z mac314-test_suite_integrity: Python 3.14.3 Ran 6 tests in 145.057s OK  skip-lines 0 mac314-test_suite_integrity exit=0`
- `04:52:55Z mac314-test_stranger: Python 3.14.3 Ran 34 tests in 15.219s OK  skip-lines 0 mac314-test_stranger exit=0`
- `05:00:24Z venv312-test_landing_engine: Python 3.12.14 Ran 117 tests in 448.056s OK  skip-lines 0 venv312-test_landing_engine exit=0` (a bare `python3.12 -m venv` in `<S>`, first on PATH, as RECIPE section 6 sets the interpreter; its pip line was not run, since the module imports only the standard library and `tools.landing`)
- `my containers before removal: []`, then `my containers after: [] merged porcelain 0`.
- GATE-ACTIVE was absent and the oracle count read 0 at each start (the log's start lines), so the runner logged no wait.

The same six runs on the merged tree of `da41257cb`, before the third amend (merged commit `344df83421ae2d5c738d61970f470829e6815c00`; `evidence/w3-run1-da41257cb/`), were all green:
- `04:16:38Z mac314-test_landing_engine: Python 3.14.3 Ran 117 tests in 842.859s OK  skip-lines 0 mac314-test_landing_engine exit=0`
- `04:18:05Z mac314-test_fictional_register: Python 3.14.3 Ran 13 tests in 84.069s OK  skip-lines 0 mac314-test_fictional_register exit=0`
- `04:20:39Z mac314-test_pii: Python 3.14.3 Ran 18 tests in 151.056s OK  skip-lines 0 mac314-test_pii exit=0`
- `04:23:58Z mac314-test_suite_integrity: Python 3.14.3 Ran 6 tests in 197.322s OK  skip-lines 0 mac314-test_suite_integrity exit=0`
- `04:24:20Z mac314-test_stranger: Python 3.14.3 Ran 34 tests in 20.602s OK  skip-lines 0 mac314-test_stranger exit=0`
- `04:34:21Z venv312-test_landing_engine: Python 3.12.14 Ran 117 tests in 599.362s OK  skip-lines 0 venv312-test_landing_engine exit=0`
- `my containers before removal: []`, then `my containers after: [] merged porcelain 0`.
- GATE-ACTIVE was absent and the oracle count read 0 at each start, so the runner logged no wait. The load average stood near 125 at 04:19Z, which is why the times are long.

`test_landing_engine` loads `staging-1.toml` and `landing-engine.toml` by name and no manifest folder (its lines 690 and 709). It does not load this manifest, so the brief's premise that it loads every real manifest does not hold at this tree. The module does read every `exchange/*RULINGS*` file (its line 516), the new one included. My manifest's load and field rule under main's engine are shown by `check` (witness 2).

**4. The dry's rendered texts and the manifest** (`scripts/texts_7077.sh`; `evidence/w4-texts-r3.txt`, the texts of PACKAGE `62ace45613ab3bbe`; the texts of the two earlier heads' dries gave the same nine lines, `evidence/w4-texts-r1.txt` and `w4-texts-r2.txt`), each `NEW 0` with private-reference lines 0:
- `land-msg.txt exit=0: FAILING HITS: 8 | by class: {'PRIOR': 8} | T1 0 T2 8 | messages 0 | private-reference lines 0`
- `banner.txt exit=0: FAILING HITS: 1 | by class: {'PRIOR': 1} | T1 0 T2 1 | messages 0 | private-reference lines 0`
- `banner-wrapped.txt exit=0: FAILING HITS: 1 | by class: {'PRIOR': 1} | T1 0 T2 1 | messages 0 | private-reference lines 0`
- `banner-wrapped-joined.txt exit=0: FAILING HITS: 1 | by class: {'PRIOR': 1} | T1 0 T2 1 | messages 0 | private-reference lines 0`
- `log-entry.txt exit=0: FAILING HITS: 1 | by class: {'PRIOR': 1} | T1 0 T2 1 | messages 0 | private-reference lines 0`
- `README-doors.md`, `README-makers.md`, `README-records-1-doors.md`, `README-records-1-makers.md`: each `FAILING HITS: 1 | by class: {'PRIOR': 1} | T1 0 T2 1 | messages 0 | private-reference lines 0`
- the manifest as committed (`evidence/r241-manifest-final.txt`): `FAILING HITS: 10 | by class: {'PRIOR': 10} | T1 0 T2 10 | messages 0`
- The rulings 315 to 324 are named in the texts only inside quoted door headings, which the engine sets aside from its law list.

**5. Saves and globs** (`scripts/globs_7077.py`; `evidence/w5-globs.txt`):
- `my names 11; matched by my glob 11; unmatched []`
- `H's REC top folder today: 1375 entries; matched by my glob []`
- My names matched by none of the globs on main (`*-K1-NATIVE-REFUSAL-*`, `*ENGINE*`, `*-LANDING-FOLLOWUP-1-*`, `*-LIVING-LOOP-CLOCK-*`, `*STAGING*`, `DOOR-CI-333-libration-door.md`), nor by those on the local prep branches `claude/efu2-prep-7078`, `claude/em1-j6-prep-7023`, `claude/na1-prep-7001` and `claude/rp1-prep-7006`: `my names matched []` on every row.
- Every lane save passes carry.guard at main's engine (the table). Each lane row's sha256 equals its save's: the manifest's rows were typed from `evidence/saves-check.txt`, and `check` passed, which refuses a pin that differs.

**6. This report** enters main in the code lane as the final maker. Its screen, its saved form's guard and screen, and witness 6's `check` and `dry` with that saved form in place are in COMPLETION.json, since they run on this file's final bytes. It names no home path, no worktree path and no account name.

**7. My message** (`msgs/m1.txt`) is in my own words, quotes no ruling, and ends with the brief's two trailers. Committed body: `commit body equals msgs/m1.txt: True`. `--textfile` screen of the final message (`evidence/r241-msg.txt`): `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0`. The range screen over my head finds no message row (above).

**8. The A3 scan** (root's tool, read only; `<S>/i/origin.git` as the repo; `evidence/a3-scan.txt`), over my head before any push:
- `push set 029dfb7f1..83f946e02: 10 objects {'commit': 2, 'tree': 6, 'blob': 2}; commits 2`
- `walled paths: 0`
- `hits by class: {'person-data:email': 2}`, at `['message 83f946e02', 'message 0425d0385']`.
- By class (`scripts/a3class_7077.py`; `evidence/a3-class.txt`), each a false match:
  - `message 83f946e02: email hits whole 1, without the Co-Authored-By line 0; Co-Authored-By lines 1, address in the engine's trailer set True`
  - `message 0425d0385: email hits whole 1, without the Co-Authored-By line 0; Co-Authored-By lines 1, address in the engine's trailer set True`
  The trailer set is the one the engine reads from `test_fictional_register.py`'s `_COMMIT_TRAILER` through its own `tree_attr`.

## Files changed (the whole prep over the doored head)

| path | over `0425d0385` | lines | bytes | sha256 (16) | blob |
|---|---|---|---|---|---|
| `tools/landing/manifests/rulings-record-a42.toml` | added, +331 | 331 | 15,614 | `b52080b33a6734ca` | `d1ad28a8005b3f2a8c7912288c2d01878ad69bd5` |

## For root

1. **The rulings file's five NEW rows.** They are the doored set (above), and I went on. If the brief meant to stop on the class NEW itself, no later step of this prep should be relied on until you rule.
2. **The brief's "precheck 7054"** is t3-trail-ledger's precheck. This unit's SAFE precheck at `0425d0385` is 7052, and the manifest places 7052.
3. **Basis, session and co-author:**
   - founder, ruling 275 at `exchange/RULINGS_2026-10-13.md:49`, date `2026-10-13`, with the standing records process named in the statement by file and line, because the engine cannot cite it;
   - session `https://claude.ai/code/session_01RY4PqMGdXLPUnMFHHEmPek`; co-author `Claude Opus 5.5` (main's newest form, and my commit's trailers).
   - The alternative is `unattended` with a gloss.
   - The engine refuses every form that types the unit's own rulings (the probe), so none is typed. The land message's law list therefore carries 275, 241 and 287 and the engine's own rows, and no row for the ten recorded rulings or for the standing records process.
4. **Dispositions no root ruling covers:** the 12 "left with the hand" rows:
   - 7020 A4;
   - 7025 A1, A2, A4 and A6;
   - 7037 A5; 7052 A5;
   - 7060 A1 and A6;
   - 7061 A1, A2 and A3.
   Also my own readings in the "noted" and "taken" rows. Four of them ask for something at the landing:
   - the numbering re-check that the record itself asks for (7060 A1, 7061 A1): I measured 314 as the highest number on `39432d8cf`, which is not the landing's own re-check;
   - the status line beside a bounded-bridge gate (7060 A6, 7061 A3);
   - the sealed-comment question for his sitting (7025 A4, 7061 A2);
   - the shared key pool (7025 A6).
5. **Placements that are mine:**
   - the three prechecks are held for leading-tilde paths alone, as main's follow-up manifest holds its two prechecks;
   - 7017 is held for two NEW runs;
   - 7024's REFUSED report is placed in the lane, as main's manifests place refused doors, so its two B headings are quoted in the texts;
   - 7037's REFUSED report is held, so the texts name it as ending REFUSED and quote none of it.
6. **The commit ids in landed text:** `029dfb7f1` (the rulings file's first paragraph) and the manifest's `base`. Both are ancestors of main (`git merge-base --is-ancestor` printed yes for each). No KEEP-BRANCH is needed for them.
7. **Later units:**
   - rulings-record-seating (7071) appends to this unit's file, so it builds on this landing.
   - engine-followup-2's doors read rulings of this record (7025 A2). If engine-followup-2 lands first, check and dry need a re-run at this slot, as the brief says.
8. **Beyond rule R1:** nothing. The manifest needed no other change.

## What the real landing must re-measure at this unit's slot

- That main has not moved, or, if engine-followup-2 or another unit landed first, `check` and `dry` again. Then: the register number (41 today; the unit adds no entry), no file changed on both sides, and the code PR's bytes under the threshold.
- The numbering re-check the record asks for: no rulings file on the landing's base heads 315 to 324, and the highest number stays 314.
- That H's REC holds exactly the ten saves, and the final maker's save after it, under the glob, byte for byte.
- The six texts' screen with the real signing door named; the dry's counts beside the population.
- `ls-remote` of origin's `claude/rra42-prep-7077` after the push of `83f946e02`; `git merge-base` of main and the tip stays `029dfb7f1`.

## What the brief asked that I did not do, and what I could not establish

- No push to origin, no save into REC, no write in H's working tree, no landing. Those are reserved to root.
- `split_bytes` is not typed: the dry's code PR line did not ask for one.
- Witness 2 has the one rehearsal the brief names, over main `39432d8cf`.
- Not established:
  - whether root reads the brief's stop as I did (For root 1);
  - the real final maker's sha in a real run;
  - CI's verdict;
  - whether the guard reads a held report's tilde lines the way E2-P does (I opened no matched string).
- Member-facing words: none written.

## Slips, disclosed

1. I launched the first witness-3 runner with `nohup … &`, the form the test rule names for long runs, not the tool's own background switch. The never-line bars chaining commands with `&`. The second runner used the tool's background switch.
2. One command held a `cd /` before a loop, joined by `;` (the population scan's first form). It read only, printed nothing, and I replaced it with a script.
3. I wrote and at once removed a scratch file in the system's temporary folder, not my scratch folder. It held one line of my own placeholder text.
4. The manifest commit was amended three times. Each earlier commit had been pushed only to my scratch stand-in, and each time I deleted and rebuilt the stand-in rather than force-push to it, re-ran the A3 scan, and pushed the new head fresh.
   - The first, `5e023382ef1968f61405ef61ec16226e0ed85cfe`: its dry showed the four sentences under "Re-sweep" false or open. I amended it to `da41257cb99d6c3a153f2f6cda1ba05cefaa0839`.
   - The second amend changed the message's subject alone, after the range screen found a 27-character run with underlying class NEW in it. Rule R3 bars a push of such a message. The tree is unchanged (`06bc85d4c`), and the head is `358559930`.
   - The third amend changed two manifest lines after a last sweep: the name comment had counted the earlier rulings records as two, and REC holds a third tag beside them (`RULINGS-RECORDS`, in a folder below); and one disposition (7025 A3 and A5) said both were wording only, which the door said of A5 alone. The head is `83f946e02`, tree `341ae4dfe`. I rebuilt the stand-in, re-ran the A3 scan, `check`, `dry` and the texts' screen, rebuilt the merged tree, and re-ran every witness-3 module on it.
   - `5e023382e`, `da41257cb` and `358559930` are dangling objects on no branch of H. I screened my message only after the first two commits; I should have screened it before the first commit.
5. My stand-in driver first fetched only main into the single-branch clone, and `check` refused (`REFUSE: the tip 5e023382e is not in this clone`). I added the branch's refspec and re-ran. That refusal was my script's, not the unit's.
6. I fetched `0425d0385` into `<F>`, my own clone, to read it there. Nothing was fetched into H.
7. A zsh loop with `set -- $fl` did not split words and printed git errors for five cited lines. I re-ran the check as a script (`scripts/citedlines_7077.py`).
8. To write dispositions I printed the advisory paragraphs of the three held prechecks, and of the carried doors, on my terminal. To weigh the basis, I printed rulings 275 and 298 on main. None is quoted here.
9. While waiting on the first runner I started two duplicate wait loops (each a `grep` of my own log), and stopped both with the tool's stop command. They touched nothing else.
10. My finalize script still named the second head, `358559930`, when I first ran it after the third amend. Its witness-6 step pushed `358559930` to my stand-in with a forced refspec, moving the stand-in's branch back from `83f946e02`, and ran `check` and `dry` on it (`PACKAGE 40671c81e6133b27`; `CHECK` passed). That was a forced update of a ref in my own scratch stand-in, and those results are not of my head. I corrected the script, deleted and rebuilt the stand-in, re-ran the A3 scan, and pushed `83f946e02` fresh. Witness 6 in COMPLETION.json is the corrected run.
11. My worktree, `<F>` and `<S>/merged` check out whole trees, which include names under walled directories. I opened none of them, and my searches named none.

## Revert

The branch exists in H's local refs and on my stand-in only. To drop the prep: `git -C H worktree remove <T>`, then `git -C H branch -D claude/rra42-prep-7077`, and do not push `83f946e02`. `claude/rulings-record-a42-7028` stays at `0425d0385`. To undo only the manifest on the branch: `git -C <T> revert 83f946e027dcbccb4a6db4288ea9c4bd9b398cfb`. After a landing, the landing commit's own revert applies.

COMPLETE
