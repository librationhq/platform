*Saved verbatim from the report of door 7230 on 2026-11-05; nothing below this line is added or removed.*

#7230 — DOOR (banner, the signing door): RULINGS-RECORD-SEATING's dry package on main 8d58c293a, tip 7c582b89e — SAFE

PACKAGE d44cfec3c6ed8986

Worker 7230, a banner-vantage door in stream L under root 6319. I built none of this unit and judged no earlier round of it. `shasum -a 256` of the brief printed the value I was given before I read it. STARTED records 2026-11-05T02:45:25Z, so my mandatory stop is 06:45:25Z. Times are UTC from the system clock. I read whole: the manifest, every generated text, the record's prose lines at the tip, the final maker's report, door 7220's report and the Blocking and Advisory sections of precheck 7205. The record's table I measured by program.

**Verdict in one line.** I sign. The cure reaches only the manifest; the title, the statement and the cite row now limit his act as the record does, and the old words stand once only, inside a refusal that denies them; the two refused reports are carried and say so in every text that counts them; every save, cite, count, screen and guard holds; every commit the texts name that a squash leaves off main is on origin. Eleven advisories, none on behaviour, security or a false text.

Notation. W is the reviews folder, E root's folder `landing-seating-6319`, H the hand's checkout, REC its session folder, `<S>` my scratch folder. M is main `8d58c293a`, D the first doored head `6fba9fe85`, X the first prep's head `67c261d5a`, TIP the head I sign. R:n is a line of the record at TIP, tip:n a line of the manifest at TIP, msg:n a line of `land-msg.txt`. A sentence or a span is named by location, length and class and never quoted. My scripts and captures are under this report's folder, `scripts/` and `evidence/`.

## 0. The package is root's, and the base

| item | command, then result |
|---|---|
| refs on origin | `git ls-remote https://github.com/librationhq/platform.git` at 02:45Z: `claude/seating-prep-7229` at `7c582b89e71b3168df6517c6a4c055296fe84183`, `claude/seating-prep-7196` at `67c261d5a0c2…`, `claude/rulings-record-seating-7071` at `6fba9fe853f7…`, `main` at `8d58c293aef9b1041783ec15ff0bfb449e4902cf` (finish: section 11) |
| the manifest copy | `git show TIP:tools/landing/manifests/rulings-record-seating.toml`, `cmp` against E's: `manifest_cmp=0` |
| my `check`, main's engine, my fresh clone | exit 0: `CHECK: every pre-merge refusal passed for RULINGS-RECORD-SEATING on main at 8d58c293a; register entry 44 is next; nothing written` (`evidence/check.txt`) |
| my `dry`, the same | exit 0, the PACKAGE above; 76 banner lines plus 1 blank at fix_plan.md line 19 (longest 78); the entry after the log's line 1783; the code PR 92,459 bytes; `The records lane: 2 reports in 1 part(s).`; dry clone porcelain 0 (`evidence/dry.txt`) |
| against root's | `diff -rq` of my out folder and E's: exit 0, no line |
| the stamp | each text's sha256 equals its DRY-STAMP row; `land-msg == dry/land-msg True`; the engine's own digest of the manifest equals the stamp's `a7aa087b4…` (the raw file's sha256 differs, as it should, since that digest sets the signing door aside) (`evidence/misc.txt`) |

**The base I read the hand's sentences against is main 8d58c293a,** and `git merge-base M TIP` prints that same commit. None asserts main's state since the base, and there is no since. `grep -n -i -w` over the manifest for main, landed, today, currently, now, already, next, still, yet, latest, unchanged and since prints 14 lines: tip:9, tip:24 and tip:38 speak of this manifest's own preps; tip:28 of a save's bytes; tip:125, tip:130 and tip:135 use "already" of the ten rulings, of lines in the record and of paths the repository holds; tip:292's "still" is of reports kept back; the rest are "now" in dispositions, each of this commit's change to this file. The engine's "on main at this landing's base" is dated to the base.

## 1. The cure's reach (mandate 1)

`evidence/replay.txt`, my own commands:
- `git rev-list --parents M..TIP`: three commits, each one parent: `268d4b1af` over M, X over it, TIP over X.
- `git diff --name-status --no-renames X TIP`: `M tools/landing/manifests/rulings-record-seating.toml`, nothing else; numstat `141 29`.
- The record's blob: TIP `f634a0331aaf11c34f97b52a423114574d6a3f6b`, X and D the same; M `af2e7c0e8a92…`.
- `git diff --name-only --diff-filter=A M TIP -- '*.py'` counts 0, and over X the same. So the CI shard deal does not move.
- M's record is a byte prefix of TIP's: `M bytes 12389 TIP bytes 19005 M prefix of TIP True lines 115 161`.
- TIP's tree `010b97376…` equals `git merge-tree --write-tree M TIP`.
- `git interpret-trailers --parse` on each of the three messages: the Co-Authored-By line present, no Landing-Basis (`evidence/misc.txt`).

The maker's claim holds as stated.

## 2. 7220's B1, over its whole population (mandate 2)

**What the record says.** R:123 limits his act to each sentence for members that the page listed, 25 in all. R:157 says a member sentence the table does not hold is not seated by this ruling. The table counts by program: `25 rows`, 18 as drafted, 6 with the revision, 1 in his own words, as R:125 says.

**Every text the title and statement enter** (`scripts/sweep.py`, wrap-safe: prefixes stripped, whitespace collapsed, case folded; `evidence/sweep.txt`; each pair counts the phrase in the text, then with quoted door headings removed):

| text | title's old phrase | statement's old phrase | the cite row's old phrase | short form, whole / outside quoted headings | new limit |
|---|---|---|---|---|---|
| land-msg.txt, dry/land-msg.txt | 0 | 0 | 0 | 1 / 0 | msg:1, msg:23, msg:82 |
| banner.txt, banner-wrapped.txt | 0 | 0 | 0 | 1 / 0 | line 1 |
| log-entry.txt | 0 | 0 | 0 | 0 / 0 | heading and basis line |
| README-doors.md, README-makers.md, README-records-1-doors.md | 0 | 0 | 0 | 0 / 0 | the "What these files are" paragraph |
| the manifest | 0 | 0 | 0 | 0 / 0 | tip:2-3, tip:67, tip:85, tip:105, tip:131 |

So each now says both halves. The READMEs, which 7220 found carried the title and no narrowing, carry the narrowing in the title itself. The title's "by this ruling" keeps R:157's own limit and does not deny a seating elsewhere.

**The class, every hand sentence.** I read each hit of each/every/all/any/the with sentence(s), and of members with read or words (`evidence/sweep.txt`). tip:125 is limited by "that the page listed", and its "each sentence" of the table is of that list. tip:99 is "his seated sentences" under "the appended section keeps". tip:131 is the limit itself. tip:132, tip:133 and tip:244 are "the sentences" of this section. tip:292's "records sentence" is another matter. **No universal over members' sentences wider than the 25 remains.** I agree with the maker's table of the sweep, row by row.

**The quoted heading.** The engine pastes 7220's B1 heading at msg:35 and in the banner's THE DOORS paragraph. **A reader cannot fairly take it for the unit's claim,** for four reasons, each read in the bytes: it stands in quotation marks after that door's number, file name and REFUSED; its first clause says what the old title said, as a thing the title said; its second clause, in the same heading, denies it with the 25; and the unit's own title, at msg:1 and the banner's line 1, gives the limit before the reader reaches it, with msg:5 saying the title and the statement were re-worded after that door. The log entry and the READMEs name the report and do not paste the heading. It is the form section 4.7 of the handoff asks for: an account of a refusal in the door's own words.

## 3. The new records lane (mandate 3)

**The placement, read against the bytes.** `evidence/saves.txt`: `glob matches 8 lane 2 held 5 final M-RULINGS-RECORD-SEATING-prep-r2-7229-report.md`; 7205 and 7220 each `pin True`, `row last REFUSED True`. Lane plus held is the "7 other reports" of msg:38 and the READMEs, and with the signing door that is the "6 door reports" of msg:33: 7080, 7093, 7094, 7205, 7220 and the signing door.

**Every sentence on what is carried, each true by my reading:**
- msg:33: 3 carried of 6, 2 ending REFUSED and 1 SAFE, the SAFE being the signing placeholder, which `run` refuses unless it ends SAFE. A held door's ending is not given, and each of the three held doors ends SAFE (`last 'SAFE'`), so no refusal is hidden.
- msg:34-35: each line gives the report's file name, its opening heading and the word REFUSED, and places it in part 1 of the second lane. The banner's paragraph on doors does the same for each, by name, verdict and heading.
- msg:38: this commit's 4 files, the lane's 2, and one pull request after this one, which the dry's records line confirms. `No carried record contains the home path`: home path count 0 in all three carried saves and each text (`evidence/priv.txt`), and this report (section 12). `No carried report is a save with withheld spans`: `subs 0` on each and no withheld header.
- The log's closing sentence names the two refusals; `README-records-1-doors.md`'s verdict cells read REFUSED, measured by the engine from each last line.
- The five `why` rows: the counts in section 7 equal each row; 7080's second count is `tilde total 8`, all in its save. 7196's row: its lines 12, 287 and 291 hold what the row says (nothing on origin at its date; `PACKAGE dde4de0722facfdf`; 42,790 bytes).

**Is a refused report's carrying stated plainly? Yes.** The two refusals stand in the message, the banner, the log and the records README, each with the door's own heading or verdict, and msg:5 says in the hand's words what each read: the commit before this manifest's last change, and that commit's package. Two lines read short of plain, neither false: A1.

**Against the records door's charter.** `door.yml` runs `tools/door.py`, whose mandate is section 4.7 of the handoff, read at head. Item 3 asks that an account of another door's refusal be copied from that door's own text: the engine's two are, and msg:5's account of 7205 is drawn from that report's B1 and its check 7 (section 6). Items 1, 2, 4 and 8 are the gate's and the CI door's to read on the merged commit. Nothing in the charter speaks to which reports are carried, so I read no ground there for this placement. What the CI door, a model, will do I cannot say.

**Against A42 item 6.** The directive's route is a visible marker in place of each failing span, and it hopes to see most reports reach the record; ruling 320 on main records his pick of that route and does not decide the case of later holds. No sentence here misstates this: the rows say the hand keeps each back, and tip:292 leaves any route for those reports with the hand. So the placement falsifies no text. Whether it best serves the aim is A2.

**Their ruling-241 rows, by class and location only.** `--textfile` under both instruments, carried reports' saves, `evidence/screens.txt`: 7205 `PRIOR 14` under each, 7220 `PRIOR 9` under each. **NEW 0 on both, so there is no NEW row to class.** "Clean" in tip:31-32 means NEW 0 with PRIOR rows standing, as 7207's A4 read that word. `carry.guard`: `guard passes` on each. Private-reference lines by 7220's pattern: `carried:…7205 priv []`, `carried:…7220 priv []`. Each names one or two founder files' names alone (save lines: 7205's 259; 7220's 99 and 143), a name and no words; `git grep -l` of such names under `evidence/` at M counts 4, so the house has carried this form.

## 4. 7229's words (mandate 4)

- **7220's A1, the day.** tip:85 names the twenty-ninth of October and tip:45 names the seating's day the same way. The statement no longer says the same day; the phrase stands only inside the quoted A1 heading at msg:64. True.
- **7220's A2, the limit's true name.** tip:40 says the weekly limit on one account; DECISIONS 2026-11-04 22:02 IST names an account's weekly limit and lists the prep maker. The same sentence says that maker wrote no report: `W/7189/FINAL.md` exists, 1,526 bytes, a heading and the placeholder `BODY-TBD`, so it is a skeleton and no report, and 7196's brief calls it so. Its partial commits do not reach this branch: `merge-base --is-ancestor` of `dc78793a6` and of `0e7a846c2` to TIP each exit 1.
- **SCREEN LEFT against M, not NOTES' `029dfb7f1`.** I re-ran it (`STREAMS/tools/r241_lead.py`, line 9's M set to M): `FAILING HITS: 23`, as the maker reads, with no row in TIP's message; the two message rows stand in messages 1 and 2 (lengths 24, 26). **The reason holds:** `git cat-file -e 029dfb7f1:exchange/RULINGS_2026-10-29.md` exits 128, `029dfb7f1` is an ancestor of `ead2fdcb2`, and `ead2fdcb2` is the landing that added the file; so against NOTES' main the record's 115 landed lines, and every landing since, would count as this unit's. It is no weakening: over `029dfb7f1..M` the rulings files changed lost 0 lines (`evidence/misc3.txt`), so M's corpus holds what that one's held among them, and any of the unit's own lines that one would catch, this one catches. The lead has no NEW class; the instrument's classes in section 7 are what read the rows.
- **The bash 3.2 PATH fault. Confirmed as to the script; its effect on their 3.12 rows is not established, by me either.** `tests_7205.sh:55` holds the `$(case …)` form; `/bin/bash` here is 3.2.57; `grep -c 'command substitution'` prints 24 on 7205's driver output and 22 on 7196's, 0 on 7229's lane logs. So 7205's sentence that the venv's bin stood first on PATH (its FINAL's line 267, in a carried report) says more than its driver did: A3.
  - **No text rests on those rows.** `grep -n -E '3\.12|venv|PATH'` over the manifest and each generated text prints no line.
  - **msg:5's figures do not rest on PATH.** Those runs name the test `test_child_timeout…`; its child is started by `sys.executable`, and `grep -c python3` over the test module prints 0 (`evidence/child-and-325.txt`).
  - **The one 3.12 row of 7205's table,** `test_landing_engine`, stands re-run by 7229 on TIP with the bin first (`tests_7229.sh:37`): `Python 3.12.14`, `Ran 125 tests in 935.844s`. That is the maker's capture, read and not re-run by me.

## 5. No member-facing word (mandate 5)

The diff is the record's 46 added lines and the manifest. `git diff --quiet M TIP -- web packages db evals session fix_plan.md exchange/CHECKER_CHANGES.md exchange/CAPABILITY_LEDGER.md 3_Engineering.md 1_Vision.md` exits 0. By program, of the table's 25 sentences the 20 of 12 characters or more stand 0 times in each generated text, the manifest, and the three carried saves (`evidence/misc.txt`). The record's own words say what he seated and seat nothing. I list no member word for his seating: this unit writes none. I did not re-run test_stranger; 7220 §4 stands as the brief says.

## 6. Each generated text's truth (mandate 6)

- **What it is, msg:3-5.** Each clause read against R:119-127 and R:157-161 and section 1. On msg:5 I read 7205's captures: at load about 320 the base red in pairs 3, 7 and 8, X in 1, 2, 4, 5 and 7; at load about 50 the base in none, X in pair 1, then the whole module `Ran 34 tests … OK` on X. The hedge is carried in full: cause not established, consistent with and not proof of. **"Reads neither of this unit's paths" is wider than 7205's word, the test, so I measured the module:** `grep` over `test_stranger.py` for the record, the manifests' folder, `exchange/`, a walk or `git` prints no line; `tools/stranger.py`'s one `rglob` runs under a passed root, and the sources file holds neither path (`evidence/stranger-reads.txt`). True. Three blobs, `test_stranger.py`, `tools/stranger.py` and `stranger_capture.py`, are equal at M, X and TIP.
- **What it does not do, msg:8-11.** Section 1, R:157 and R:161. The second bullet is R:157's limit. On msg:11: A4.
- **What changes, the merge, msg:13-16.** 3 commits, none a merge; 3 Co-Authored-By; 2 files, 1 added and 1 modified; +386 −0, by section 1's numstat.
- **The numbers, msg:18.** Over TIP's tree with its own stripper (`evidence/numbers.txt`): `migrations 133 last 0133_native_refusal_reaches_triage.sql`, `ALWAYS 112 RLS 64`. `029dfb7f1`'s subject names K1-NATIVE-REFUSAL and #347. `stranger sources files 14`; the diff touches none. `SEALED entries 12 … in sealed []`. No test definition.
- **The law list, msg:20-31.** Door 7083's B1 measure (`scripts/b1.py`; `evidence/b1.txt`): `B1 out: own-words rulings-file cites 33, outside the law list 0`; `law-list rulings [13, 123, 241, 275, 278, 279, 287, 290, 323]; rulings the texts name [13, 123, 241, 275, 278, 279, 287, 290, 323]; named outside the list []`; `outside list []`. So the log's sentence that the message lists every ruling its own words cite holds. I read the opening of 275, 298 and 323 at their lines; the three typed glosses match R:119, R:121 and ruling 323, and msg:23 now carries the limit. Ruling 325 stands in no text or the manifest: `grep -c -w 325` prints 0 for each.
- **The numbering.** `rev 8d58c293a rulings files 18 highest 324 heads >= 325: 0 []`; `rev 7c582b89e rulings files 18 highest 325 heads >= 325: 1 […:117=325]` (`evidence/numbering.txt`).
- **The doors and advisories, msg:33-74.** `scripts/coverage.py`: each door `missing [] extra []`, `ids in reports 34 ids in rows 34 rows 34`, split 16 quoted (7205's 5, 7220's 11) and 18 by id (7080's 7, 7093's 6, 7094's 5), as msg:40 says. I read all 16 new rows against their doors' text. Each "taken" is in the bytes: tip:40, tip:45, tip:85, tip:112-113, tip:120, tip:127. Each "left with the hand" names what is left. 7205 A5's and 7220 A5's "which owns the question" stands on DECISIONS 2026-11-05 06:44 IST. 7220 A8's "this prep's own report states which of its figures are of a stand-in" stands at that report's Result. The 18 earlier rows: the two the maker changed are true on the landing preps' measures.
- **The header comments, which land.** tip:13-18, tip:31-41 and tip:59-63 each true against section 1 and `evidence/saves.txt`. The glob, re-measured (`evidence/globs.txt`): `glob at top 8 below 0`, the unit's own names; 14 other RULINGS-tagged names not matched; `main manifests 12 crossings of this unit's names 0`. The maker's wider read over origin's heads I did not repeat.
- **The basis, msg:82.** Ruling 275 at its line, ruling 298's day named and its number not, the clause now limited and dated. Its form is as 7220 read.
- **The revert line, msg:80.** `Open a reviewed reversal PR …`, its scope the manifest's tip:136, keeping every line of the record and adding a later dated section. The reviewed-reversal form, and true of TIP.

## 7. The saves, ruling 241 and the guards (mandate 7)

- **The saves** (`scripts/saves.py`, 7220's; `evidence/saves.txt`): all eight read `head-form True blank True body==FINAL True` against each worker's FINAL.md. Lane rows' digests equal the bytes: 7220 `8a4910cd…`, 7205 `1e0e5bfe…`. `rows - glob []`; `glob - rows` names the final maker alone, which has its own row, sha256 `1566e31dc871fe0ff78e65a21902ba834c68b6b151a326fe8155e67b65d9342f`, equal to the DRY-STAMP's. The 7229 and 7220 sources equal their admitted digests. Each lane save `guard passes` at main's engine.
- **Ruling 241, `--textfile`** (W/6509's instrument, sha256 `52c7294d196ffd55…`, copied unchanged, and a copy whose `diff` from it is M alone; `scripts/screens.sh`; `evidence/screens.txt`). A clean control reads 0 under each; the planted control, line 350 of 7080's save, written by program and never read, reads `NEW` length 24 under each.

| file | shipped | M set |
|---|---|---|
| land-msg.txt, dry/land-msg.txt | PRIOR 6 each | PRIOR 8 each |
| banner.txt, the joined wrapped banner | PRIOR 2 each | PRIOR 2 each |
| banner-wrapped.txt | PRIOR 1 | PRIOR 1 |
| log-entry.txt | PRIOR 2 | PRIOR 2 |
| README-doors.md, README-makers.md, README-records-1-doors.md | PRIOR 1 each | PRIOR 1 each |
| DRY-STAMP.json | 0 | 0 |
| rulings-record-seating.toml | PRIOR 7 | PRIOR 9 |
| the final maker's save | PRIOR 7 | PRIOR 7 |

**NEW 0 on every text and on the manifest. No row blocks.**
- **Each held reason against the bytes,** M set: 7071 NEW 5, 7080 NEW 1, 7093 NEW 8, 7094 NEW 3, 7196 NEW 0. Each equals its row.
- **The range, `--frm M`.** Shipped `FAILING HITS: 8 | {'BRANCH-MESSAGE': 1, 'PRIOR': 7}`. M set `FAILING HITS: 22 | {'BRANCH-MESSAGE': 2, 'NEW': 6, 'PRIOR': 14}`. The six NEW stand at R:119 (33, 110, 48, 54), R:157 (37) and R:161 (51), each with one corpus file, the record itself: the locations and lengths 7220 §2 classed over the same blob and the same M, as the record repeating its own landed wording under a copy that moves that file into the corpus. R:119, R:157 and R:161 hold no quotation mark, by my own count (`evidence/misc3.txt`). I take that class and add nothing to it. The two message rows stand in the first two messages, which do not reach main (`grep -E -c '%B|%b'` over `tools/landing/*.py` sums to 0; `evidence/misc3.txt`).
- **Person data and private references** (`evidence/priv.txt`, `evidence/privref.txt`). `carry.guard` over the texts, the manifest, the raw saves and the messages refuses one item, 7071's raw save, for its home path; its carried form passes, and it is held. `email total 0` beyond the trailer, `phone10 total 0`. Private-reference lines: 0 in each text, the manifest, the record's added lines and all three carried saves; 5 each in 7071 and 7080, both held. The account holder's name counts 0 in each text and carried save. **Fictional data only:** I add nothing to 7080's and 7220's note on row 14's number, a seated sentence's part, on the same blob.

## 8. KEEP-BRANCH (mandate 8)

`scripts/ids_fast.py` (`evidence/ids-fast.txt`), over the texts, the manifest, the record, the lane saves and the final maker's save, against main and origin's `claude/*` refs:

`written forms resolving 34 distinct commits 22 not commits here 39`. A second method (`evidence/ids-direct.txt`), `merge-base --is-ancestor` of the seven ids below against the five tips origin printed at that moment: each exit 0 as the list below says, 14 exits 0 of 35.

- **The generated texts and the manifest name only TIP and M.** TIP is on `claude/seating-prep-7229`, M on main.
- **The record names `9088116b4`** (R:127): off main, and on origin as the tip of `claude/web-cure-r241-6579`, with three other heads.
- **The final maker's save names** `029dfb7f1` and M on main, and `268d4b1af`, X, D, TIP and `9088116b4`, each on origin.
- **The lane reports name more,** each read: on main, or on origin, but for four. `4b1884074` is the tip of origin's `refs/pull/352/head`. `dc78793a6`, `0e7a846c2`, `295951fa0` and `66de18011` are on no origin ref I read: 7205 and 7220 name them as refs held only in the hand, a dead unit's or another unit's. No text says they are retrievable: A5.

Every commit the texts name that a squash leaves off main is on origin today. Root's three pushes stand. Mandate 8 holds.

## 9. Earlier doors' classes, swept here

- A hand sentence about main true at the base and false on a moved main (7123, 7156): none; base equals main.
- A cite outside the law list (7083's B1): 0. A list omitting a family (7083's B2): the glob comment names no family.
- A universal one case falsifies (7097's B1, 7220's B1): section 2.
- A line naming a door that did not run (7214's B1): the texts name 7080, 7093, 7094, 7205, 7220 and the signing door, and tip:59-63 and msg:5 each say what ran on which commit.
- A row's clause a later commit falsifies (7134's B1): I read the 18 earlier rows against TIP; none speaks past it.

## 10. Slips, disclosed

1. **A bare `=====` under zsh** ended one of my early reads at `not found`, the class the errors ledger names; I re-ran without it.
2. **The errors ledger came after my first commands.** I read section 8 and the curated index after those and before writing any record but STARTED.
3. **A `cd` in a chain.** One dry command held a `cd` into my out folder, left in by me. It wrote nothing, and the later commands use absolute paths. The ledger names this too.
4. **A zsh `$VAR:` eaten by a modifier.** `$TIP:exchange/…` printed a fatal in my first capture of the record's blob. I re-ran with braces and removed those failed lines from my own `evidence/replay.txt` by program; nothing else in it moved.
5. **A pattern too large for this host's `grep -o`** gave errors and no result; I read those lines by a small program instead.
6. **What I printed to my terminal to judge:** the record's R:116-130 and R:156-161 whole (never its table), the manifest, the texts, the final maker's report, and short parts of the A42 directive, rulings 275, 279, 298, 320 and 323, and of DECISIONS. None is copied here. No span was isolated or printed by a screen.
7. **One ref name beyond my lane.** Asking which ref holds `295951fa0`, my read-only query in H's store printed one a43 branch's name. I did nothing with it.
8. **Runs beyond the brief's list,** each read-only. `ids_fast.py`, because 7220's `hexids.py` crawled over 460 refs under this load; I stopped my own `hexids.py` by its pid after about 30 minutes with no result, and used the direct test of section 8 as the second method. The lead at NOTES' base, stopped by its pid after about 26 minutes with no result, so section 4's reason rests on the git facts it names and on no such count. No test ran; no container was made.
9. **Two NEW rows in my first draft of this report,** at two sentences of my own in section 3 under the screen. I re-worded each without seeing a span, and the final bytes read NEW 0.
10. **Where I wrote.** My clone and raw captures are in my scratch folder; scripts and evidence are in this report's folder, as my models' were.

## 11. The clock at finish

Read at the finish, 2026-11-05T03:24:31Z: `main` at `8d58c293a`, `claude/seating-prep-7229` at `7c582b89e` (`evidence/clock.txt`); oracle count 0; marker absent; I made no container; load `120.80 140.76 162.72`. Main did not move in my window, so the base above stands. GATE-ACTIVE was absent at each check, so I record no gate wait.

## 12. This report, screened

I screened this file in its saved form (the save header line, a blank line, then these bytes) under the name `DOOR-RULINGS-RECORD-SEATING-banner-r2-7230.md`, with `scripts/selfscreen.sh`: the instrument in `--textfile` mode under both copies, main's `carry.guard`, and counts of the home path, the account name, the users folder, leading tildes and temp folders. The final bytes' result lines are in `evidence/self-screen.txt`, since a report cannot hold its own digest.

## BLOCKING

**None.**

## Advisory

- **A1. Two generated lines read short of plain on who read what.**
  - The banner's "3 carried door reports read it" counts two that read X and the signing door, which reads the package; 7207's A5 raised the same engine words. msg:5, in the same banner, says what each read, so I read no falsehood.
  - `README-doors.md` and `README-makers.md` say 2 reports follow in the records lane and not that both end REFUSED. Their job is the code lane, and the message, banner and log say it, so this is a reader's convenience. Engine words, if ever.
- **A2. The lane's placement leaves 5 of 9 reports off main, one of them clean. It is the hand's to weigh against A42 item 6's aim.**
  - After this landing main holds the signing door, 7205, 7220 and the final maker. The two reads that passed the record's words, 7093 and 7094 (each SAFE), stand only by name.
  - 7196 reads NEW 0 and could ride the lane with no substitution. Its row's reasons are true, but they apply as well to the carried final maker (next item), and both reports state their stand-in figures as such. The maker says the rows can move and nothing else does.
  - Ruling 320's route could carry 7071, 7080, 7093 and 7094 later; tip:292 leaves that with the hand. Whether it reaches a report held after that choice, that record leaves open: his to say if it is ever asked.
- **A3. Two carried reports hold lines a later fact has overtaken. A carried report is a claim.**
  - The final maker's says nothing is on origin and prints `origin heads 0 []` for TIP; root has since pushed it. Its `PACKAGE 95e837c45cff4206` and 52,312 bytes are of its stand-in, as it says; the dry reads the PACKAGE above and 92,459.
  - 7205's FINAL line 267 on PATH, section 4. The correction stands in the final maker's report, which lands first, under "A driver fault in two earlier reports". A reader of 7205 alone would not see it.
- **A4. msg:11 says the repository's history where R:119 says on main (7220's A7, left as worded).** A branch is in a repository's history too. The record is one line from the reader, and the field rule keeps the word out. I hold it as that door did.
- **A5. Named in the lane reports and on no origin ref I read: `dc78793a6`, `0e7a846c2`, `295951fa0`, `66de18011`.**
  - Each is named as the state of H's refs, not as a thing a reader can fetch. Root's kept-branch list need not hold them for this unit's texts; if root wants a stranger able to fetch every id those reports print, these are the four. Local refs can go.
- **A6. For root at the slot (7093's A1 and A2; 7220's A10).**
  - The numbering re-check is the hand's step; `evidence/numbering.txt` reads clean on M.
  - If the gate lands through the A44.1 bridge, msg:82's "in the gate's capture and in CI" and R:161's "the gate" read with that leg substituted, and the bridge's PR body is the place to say so.
  - KEEP-BRANCH holds `claude/seating-prep-7229`, `claude/seating-prep-7196`, `claude/rulings-record-seating-7071` and `claude/web-cure-r241-6579`.
- **A7. R:161's records review now has a records pull request to stand for; its tense stays (7093's A2, 7094's A2).** It will read stale once landed, in the house's manner at `exchange/RULINGS_2026-10-17.md:22`. The record's bytes rightly stay.
- **A8. Quoted door headings keep their own notation and their own head.** `man:33`, `Manifest line 33`, `X's` and "this very head" at msg:59-67 point at X's manifest; 7220's A8 heading's "final maker" is 7196, not the final maker msg:38 names. Each row's disposition resolves it, tip:62-63 says those doors read the earlier manifest, and I read no falsehood; a careful reader pauses.
- **A9. "High load" and "low load" at msg:5 carry no figure.** The field rule bars the run of digits; the figures are about 320 and about 50, in 7205's report. About 50 is low only on this host's scale.
- **A10. The date in the texts is the host's local date, 2026-11-05.** `run` refuses when it moves, and any move of main re-dries the package; FD-1 and GS-1 may take the lane first, by DECISIONS 2026-11-05 08:15 IST, and then this signature does not reach the re-dried PACKAGE.
- **A11. Product observations carried from 7220's A11, for root, re-measured by no one here.** Neither is this unit's: the not-seated mark beside seated words at `web/src/ReportPage.tsx:414`, and marked sentences outside the 25 on main.

## Could not verify

- CI on this unit, Linux Python 3.12, and any oracle: not run; the brief names no test for this door. The maker's 3.12 run is a venv on macOS, read and not repeated.
- Root's `run`, `gate` and `records`; the texts' sentences on the gate and CI, which speak of events after me.
- What the CI door, a model, will do with a records pull request of two REFUSED reports, or with the quoted headings. Main's `landing-followup-2.toml` carries refused banner doors the same way; I read its manifest, not that door's review.
- The review page and its store: not opened. His act rests on the record, on DECISIONS, and on 7220's by-program reading of the seating evidence over this same blob; I did not re-open that file, since no byte of the table moved.
- Whether the PATH fault changed any result in 7196's or 7205's 3.12 rows: not established. Why `test_stranger` reddens under load: not established, as msg:5 says.
- The maker's globs over every origin head: not repeated; mine covers main's manifests and H's folder.
- That every reader takes "by this ruling of no other" as R:157 does. It says what that line says of this ruling; a reader may ask what other seatings exist, and the title does not answer that.

SAFE
