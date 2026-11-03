*Saved verbatim from the report of door 7144 on WEB-CURE; nothing below this line is added or removed.*

#7144 — DOOR (banner, the signing door, round 2): WEB-CURE's second dry package on main 50c98fca5, tip 5b7ede38b — SAFE

PACKAGE d2e2d648a8bb0914

Worker 7144, a door of the banner vantage, in stream L under root 6319. I built no part of the web cure or of its landing preps and judged no earlier round of it. The final maker's report I read whole is `M-WEB-CURE-prep-r3-7138-report.md` (22,630 bytes as saved, sha256 16 hex `6c85cf39c151afd3`, the DRY-STAMP's `final_maker`). I also read whole door 7134's report, maker 7126's and maker 7085's. I checked the brief's sha256 with `shasum -a 256` before reading it, and it printed the value I was given. STARTED records 2026-11-03T19:05:56Z, so my mandatory stop is 21:35:56Z. Times are UTC from the system clock.

**Verdict in one line.** My own dry reproduces the PACKAGE and all twelve output files byte for byte. Door 7134's B1 is cured at its root: the branch's last commit now adds the manifest and does nothing else, a kind the clause names. Every count, citation, screen, guard, save and web run I measured holds. I found one loose clause in the re-worded prose, which I grade advisory and state with its competing reading. The banner lane held one refusal before this report. This report is SAFE.

Notation. `<H>` is the hand's checkout, `<E>` root's ceremony folder, `<S>` my scratch folder and W the reviews folder. I read `<H>` and `<E>` and wrote in neither. Scripts and captures are beside this report, under `scripts/` and `evidence/`, with paths masked.

## 0. The package is root's

| item | command, then result |
|---|---|
| tips on origin | `git ls-remote https://github.com/librationhq/platform.git`, at the start and again at 19:27:14Z: `claude/webcure-prep-7138` at `5b7ede38bcbd5e8869fe7cb9dfd46f4ab6416db8`, `main` at `50c98fca56a8e7582fc20b75118fb3c0e0097103`; at the start also `claude/web-cure-r241-6579` at `9088116b47dc…` |
| my clone | fresh from origin, `--branch main --single-branch`, with the hand's store as reference: `clone=0`; `rev-parse HEAD` printed `50c98fca5…`; porcelain `0` before and after the engine runs |
| the base | `git merge-base 50c98fca5 5b7ede38b` printed `7d9185acef112b0da5b3123350f9de6e9428066c` |
| the manifest copy | `git show` of the tip's blob, then `cmp` against `<E>/web-cure.toml`: `cmp=0`; blob `250760bd3433c2293954fd1313d5032fb07fd23b`, 33,211 bytes, sha256 16 hex `c7eaff229f328de9` |
| my `check`, main's engine | exit 0: `CHECK: every pre-merge refusal passed for WEB-CURE on main at 50c98fca5; register entry 42 is next; nothing written` |
| my `dry`, main's engine | exit 0, the PACKAGE above; 115 banner lines at fix_plan.md line 19; the entry after the log's line 1753 (`wc -l` gives 1753); the code PR 126,439 bytes; `The records lane: 12 reports in 2 part(s).` |
| against root's | `cmp -s` of my twelve output files against `<E>/out`: twelve `same` lines (ten texts, DRY-STAMP.json, `dry/land-msg.txt`) |

So every generated figure below is the engine's own measure on main's tree. Where I re-derived one by another route, I say so.

## 1. Door 7134's B1, at its root

`git diff --name-status 9088116b4 5b7ede38b` prints exactly `A	tools/landing/manifests/web-cure.toml`, and `git rev-list --count 9088116b4..5b7ede38b` prints `1`. The clause stands at the tip's `exchange/CHECKER_CHANGES.md:2204`. It says the entry is written in the fourth commit and names four kinds for later ones. By `git diff --numstat --no-renames` per commit, and `-U0` hunks:

| commit | what it changes | the clause's kind |
|---|---|---|
| `a45d1a91e`, the fourth | the register +35, the settings file +8 | writes the entry |
| `4a79d27bb` | the register +2 −2, hunks at `:2204`, `:2230`, inside the entry | re-words lines |
| `b928ce4ba` | the register +1 −1, hunk at `:2204` | re-words a line |
| `9088116b4` | the register +14 −1 (hunk at `:2204`, then `:2236-2248` at the entry's end); `web/src/ReportPage.test.tsx` +5 −5, hunks at `:21`, `:201`, `:214`, `:305`, and one line moved from `:352` to `:359` | re-words, adds at the end, and changes the test lines those added lines name; I read the added lines, and they name exactly these |
| `5b7ede38b` | adds the manifest, +686 | adds the landing's manifest |

So the three rows (manifest `:428`, `:584`, `:614`; land-msg.txt:97, :123, :128) hold, and the strict and loose readings door 7134 set out no longer differ. `git merge-base --is-ancestor` exits 1 for `7bacd4b2e` and for `e093de326`, so neither earlier prep commit is on this branch.

Every other sentence about the branch's commits, read against that shape:
- The header's lines 18-20 hold: one commit, no other path, the only prep commit, and two earlier forms on branches this branch does not hold (`claude/webcure-prep-7126` is on origin at `e093de326`, whose parent is `7bacd4b2e`).
- Each row opening "answered by a later commit on the branch" names a commit that this branch holds and that follows the door's head: 6548 at `4a79d27bb` (A1 by `9088116b4`, A2 by `b928ce4ba`), 6567 at `4a79d27bb` (A3 by `9088116b4`), 6573, 6576 and 6577 at `b928ce4ba` (by `9088116b4`).
- land-msg.txt:17, "8 commits over 7d9185ace, none a merge" and "8 carry a Co-Authored-By trailer": each of the eight prints `coauth=1 lb=0`, and the log shows one parent each. The line's +1,168 −16 is the sum of its six rows, and `git diff --stat` prints the same.
- The entry's "written in the fourth" holds: the fourth commit over the base is `a45d1a91e`. Door 7134's own heading, carried at land-msg.txt:56, speaks of its own tip, which its opening names; see A7.

## 2. Each generated text against the record and the tree (mandate 1)

**The base.** I read every hand-fed sentence against main `50c98fca5`, the main I dried on. A sweep of the manifest for `main`, `landed`, `today`, `currently`, `now`, `already`, `since`, `next`, `still`, `yet`, `moved`, `merged` and `before this` (`scripts/sweep_7144.py`) prints no line stating what main has done since the base. `now` describes the unit's own change, `since` is causal, `merged` speaks of the unit's own number, and `already` (the row on 6478 A7) speaks of a line of `packages/spine/api/app.py`, which is unmoved. land-msg.txt:3 is dated, "At this unit's base". The merge note hands the measured facts to the engine's lines, which do state them at land-msg.txt:20-22 and :27. The class door 7123 refused is absent.

**The sentences 7138 moved** (`git diff e093de326 5b7ede38b`, read line by line, and read afresh):
- "registered as `PS-107` under `exchange/PROVISIONAL_SETTINGS.md`": true of the row.
- "the register of checker changes gains the unit's entry", twice: true.
- `revert`, "the branch's own commit ids named by the entry and by the settings row are not in the history after a squash": the entry names `199090293`, `b038c1abf` and `6849e7b7e`, the settings row `6849e7b7e`; the engine's merge leaves one commit. True.
- The four rows, "the receipt condition that the three sentences leave out stands in the entry": the entry's commit 3 bullet names the existing receipt condition, its Limits bullet names receiptless admissions, and its member-words bullet names the nonempty fictional-campus receipt. True.
- "Where the admission returned a receipt, which it does for the fictional campus": see A1. True of the normal path; a failed mint is an exception the sentence does not state.
- The gloss drops the label: section 4.
- The nine new rows on door 7134's advisories, read against that report. The range rows bear out A1's. A2's cites stand in doored lines, and `grep -n 'app\.py' tools/landing/*.py` prints nothing, so no engine check reads them. A3's gloss holds no label. A5's defect is on the same line in 6576's and 6577's B1 (`web/src/ReportPage.test.tsx:214`), read in both. A6's two headings stand at land-msg.txt:92 and :119. The rest leave an act with the hand or point at the table. All hold.

**What it is, does not do, does not change, checker moves** (land-msg.txt:3-15, :142), against `git diff 7d9185ace 5b7ede38b -- web/` and main's `app.py`. The base's page posts with `void fetch` and shows the recorded-step sentence unconditionally. At the tip a rejection, a non-ok answer, an unreadable body and a non-confirming acknowledgment all reach one `failed` state; the sentence and the status region are conditional as stated; the timer covers headers and body; `finally` clears it; the effect's cleanup aborts nothing; no automatic retry exists. The `a11y.test.tsx` clauses match the diff, and the test titles in the diff match each named witness.

**The numbers** (land-msg.txt:27).
- Main's register holds the landing notes at lines 2218, 2238, 2257, 2281 and 3145; my merged register adds entry 42's at line 3195, and its one heading stands once.
- The last migration is `0133_native_refusal_reaches_triage.sql` (from `029dfb7f1`); the unit adds none.
- **The anchors, by another route than the engine's run:** the tree's own `packages/spine/tests/sqltext.py` `strip_comments` over `db/migrations/*.sql` of my merged tree: `133 files: ALWAYS 112 RLS 64`. Door 7134 left these unverified. See Slips 4.
- `tools/stranger_sources.json` binds 14 files (`bound files 14`), and that file names none of the unit's paths.
- The diff adds 8 `it(` lines and 4 `.each` tables; the module holds 10 and 4.
- None of the six paths is in `tools/session.py`'s `SEALED`.

**The merge** (land-msg.txt:19-25). `merge.register_append` requires each shape the note states: the tip's addition over the base, then either one hunk or a clean merge equal to main's file then the addition. The `must` and `may` sets admit a clean or one-hunk settings file, and with no row refuse a conflict, as the comment at the manifest's `:81-83` says.

**The law list** (land-msg.txt:30-48). `scripts/law_7144.py`: all 19 rows' lines on main open with their markers and number. Each gloss, read against its opening and the unit's text, holds.

**Door 7083's B1 measure** (`scripts/b1_7144.py`, door 7134's copy with only its temp folder re-pointed): `B1 out: own-words rulings-file cites 46, outside the law list 0`; `named outside the list []`; `outside list []`.

**The doors** (land-msg.txt:50-57). 7 carried of 15: 6548, 6567, 6577, 6597, 6598, 7134 and the signing door's placeholder; 8 held: 6457, 6475, 6478, 6479, 6540, 6573, 6576, 6594. 3 end REFUSED (6567, 6577, 7134); 4 end SAFE with the placeholder. Of the held, only 6576 ends REFUSED. `scripts/quotes_7144.py` prints `opens-equal True last-equal True` for all six named, each with its B heading verbatim.

**The records** (land-msg.txt:59, the log entry, the READMEs). 12 lane of 22 others, 6 door and 6 maker. Part 1 holds 8 files (346,058 bytes by README rows), part 2 holds 4 (139,336). Subs by `carry.report`: 6471 2, 6570 3, 6579 2, 6592 3, so 4 records and 10 substitutions, and the READMEs carry those four original digests.

**The advisories list** (land-msg.txt:61-140). `rows quote 44 ids only 35 not verbatim []`, 79 rows. I read all 116 advisories' lines, each cut at 420 or 520 characters, against their rows, and door 7134's nine whole. Each row holds. The three "list" rows (6567 A6, 6576 A10, 6577 A6) say a row decides each listed advisory: every listed id has its row. The universal "none asking a change of the unit's bytes" holds of each precheck advisory it covers; door 6573's A1 has its own row.

**The manifest's comments.** `find` in REC's `journeys/`: `-WEB-CURE-` 7, `-WEB-INTEGRATION-` 2, `-WEB-HELPER-` 2, `-WEB-REJECTION-` 1; 9 `DOOR`, 3 `M`; 2 holding `-EM1-`; by worker 5196 2, 5204 1, 5206 2, 5207 1, 5208 3, 5209 3; `-5204.md` adds the one INCIDENT file; `-5199.md` gives one door file and one incident file. All as typed. The round-2 trees equal round 1's: `ef23a1d3c` and `199090293` share `878544eeb846…`, `406ecc83d` and `b038c1abf` share `9d382b4a6d0b…`. DECISIONS line 70 is the record of 03:57 IST it cites.

**Bytes are labelled bytes.** The 126,439 is the dry's console figure, labelled as measured the CI door's way, and stands in no text. README sizes are the carried files'.

## 3. The `app.py` lines and PS-107 after PS-108 (mandate 2)

- `git diff --stat 7d9185ace 50c98fca5 -- packages/spine/api/app.py` prints nothing. In the merged tree `git diff --quiet 50c98fca5 HEAD -- packages/spine/api/app.py` exits 0.
- **The limits bullet, `:531-538`** (merged register line 3176): those lines hold the comment saying the retry cadence and the clock member are owed. True.
- **The settings row, `:456-563`** (merged settings line 226): the route; one `conn.transaction()` at `:474`; `FOR UPDATE OF c` at `:482`. True. **`:561-562`**: the repeat answer with `already_sealed=True`. True.
- The entry's CI cite, `.github/workflows/ai-code-gates.yml:125-129`, holds on main: `setup-node` at `:125`, `node-version: "22"` at `:127`.
- **The order.** My merged tree's rows print `['PS-104', 'PS-105', 'PS-108', 'PS-107']`.
  - The file's own rule says entries are appended and never edited, and asks no number order. The section's heading and note say the id is renumbered if it is taken; it is not taken, so none is owed. Main's `fix_plan.md:109-111` and `em-1-j6.toml:61-62` say the number is kept for a later unit, which reads true with this row.
  - The engine's words say main's file whole, then the unit's 8 lines: `main's file a byte prefix True addition follows it whole True`. The merge note says nothing of the other rows. No text claims contiguity, and `[deps]` types no key. The engine's one reader of the rows' numbers is `settings_contiguous` (checks.py:339-341), which this manifest does not type.

## 4. The manifest's typed fields (mandate 3)

- **The basis.** `kind = "unattended"`, admitted at manifest.py:118. The gloss's clause on what the engine admits is true (checks.py:270-273: a founder basis needs a ruling and a cite whose line heads that number).
- **The letter.** The brief asks after the letter the gloss names. **At this tip the gloss names none:** `grep -c A37` on the manifest prints 0. Root accepts that removal (DECISIONS, 2026-11-04 00:35 IST). "A lettered ruling kept in his own campaign record" stays true: W/6319/FOUNDER-RULINGS-A33-A40-NORTH-STAR.md:33 heads that ruling, the order of landings, and 6447's brief at its line 55 places this cure in it. I cite it by path. The label prints once in the texts, at land-msg.txt:134, inside door 7134's verbatim heading, beside the row saying the gloss dropped it. See A8.
- **`[[decisions]]`.** `scripts/adv_7144.py`: `reports 23 ids in reports 116 ids in rows 116 rows 79 missing [] extra [] dup [] round mismatch []`.
- **The population.** A grep of all three LEDGERs and READY-QUEUE for the unit's words, plus every W unit from 7000 up (`scripts/pop_7144.py`):
  - 23 reports: 6447, 6457, 6471, 6475, 6478, 6479, 6526, 6540, 6548, 6567, 6570, 6573, 6576, 6577, 6579, 6592, 6594, 6597, 6598, 7085, 7126, 7134, 7138.
  - Registered with no FINAL.md or REPORT.md: 6547, 6559, 6564, 6589; the last three hold a retired marker.
  - 7048 and 7051 are FD-1's; the other units from 7000 up only mention the lineage. Streams C and P hold no row on it. READY-QUEUE's rows 13 and 0 name doors 6478/6479 and 6597/6598.
  - Glob: 23 of 23, none unnamed, none absent.
- **The placements.** Lane 12, `not_carried` 10, final maker 1. Lane rows read NEW 0 twice, with 0 private-reference lines. Every `not_carried` reason is true by class (`scripts/held_7144.py`, `scripts/e2p_7144.py`, counts only):
  - 6447: a single path, under the session's working folder. 6475: a single occurrence, see A6, and NEW runs: one in a founder file, one in the rulings file of 2026-09-30.
  - 6457: one leading-tilde line, and NEW runs in the presumed rulings and founder files.
  - 6478: presumed rulings only. 6479: presumed rulings and a founder file.
  - 6526, 6540, 6573, 6594: leading-tilde lines into the Work folders (2, 4, 3, 3).
- **Door 6576's move.** The reason is true. The shipped copy reads NEW 0, since its corpus stops at `7d9185ace`. The copy with M at this main reads NEW 1: `:192`, length 24, kind RUN, corpus `RULINGS_2026-10-29.md`. That file reached main in `ead2fdcb2` on 2026-11-03, and door 6576 registered on 2026-10-27. So "one run of its prose stands in a rulings file newer than the report under the screen" is true of the screen with the current corpus. The same holds of 6526's added clause (`:187`, length 53). See A5.

## 5. The member-facing words (mandate 4)

`scripts/mw_7144.py`, against W/6319/MEMBER-WORDS-SEATED-20261029.json by id, whitespace collapsed as JSX renders:
- `w23-seal-confirmed` and `w25-seal-retry`: equal in source and as rendered.
- `w24-seal-failed`: equal as rendered; its source splits across two lines.
- The recorded-step sentence is main's existing sentence, with its display condition changed; MEMBER-WORDS.md row `:33` says so.
- The mark `DRAFT — not seated` is not among the 25 seated sentences.

Nothing here seats anything: `grep -i -c seat` prints 0 on land-msg.txt, banner.txt, banner-wrapped.txt, log-entry.txt and all six READMEs, and `git grep` of the word in the manifest prints nothing. I wrote no member-facing word, so I add none for his seating. See A4 on the mark.

## 6. The saves (mandate 5)

`scripts/saves_7144.py`, 23 of 23: `hdr=True`, `body==src=True`; `pin=True` for the 12 lane rows at full sha256; each door's pinned `last` equals its save's last line; the final maker's `6c85cf39c151afd3` equals the DRY-STAMP's; `glob matches 23`, `unnamed []`, `absent []`. Main's seven manifests match none of these names by their globs. Main's `carry.guard` passes on each save's carried bytes (section 8).

## 7. Ruling 241 (mandate 6)

Counts and classes only. `r241_6509.py`, sha256 16 hex `52c7294d196ffd55` ("shipped"), and W/7138's copy with only its M line set to `50c98fca5` ("M-set", `45afc1c920408f48`). Corpus lines: shipped `rulings blobs 18 founder files 17`; M-set `rulings blobs 19 founder files 17`.

- **Range over `7d9185ace..5b7ede38b`, shipped:** `FAILING HITS: 5 | by class: {'BRANCH-MESSAGE': 2, 'PRIOR': 3} | T1 2 T2 3 | messages 8`. Both T1 rows have underlying PRIOR (message 2 line 14, message 3 line 9). The T2 rows are `web-cure.toml:93`, `CHECKER_CHANGES.md:2214` and `ReportPage.tsx:399`, each PRIOR. No NEW row.
- **`--textfile`, each row the same under both copies:**

| file | PRIOR | NEW |
|---|---|---|
| land-msg.txt, dry/land-msg.txt, banner.txt, the wrapped banner joined, each of the six READMEs | 1 each | 0 |
| banner-wrapped.txt, log-entry.txt, DRY-STAMP.json | 0 | 0 |
| the manifest | 1 | 0 |

- **The saves, both copies:** every lane save and the final maker read NEW 0.
  - Held, shipped: 6457 NEW 4, 6475 NEW 2, 6478 NEW 2, 6479 NEW 3.
  - Held, M-set: 6457 NEW 3, 6475 NEW 2, 6478 NEW 2, 6479 NEW 2, plus 6526 NEW 1 and 6576 NEW 1.
- **Beyond the shipped instrument:** the M-set range reads `{'BRANCH-MESSAGE': 4, 'PRIOR': 3}`, the same rows plus two T1 rows whose underlying class is NEW (A2).

No NEW row stands in any text, the manifest or any carried save.

## 8. The person-data and private-reference guard (mandate 7)

`scripts/saves_7144.py`, main's `carry.guard` over the twelve output files, the manifest, 23 saves' carried bytes and eight messages: `items 44`, `guard refusals []`. Pattern counts, classes only:
- home path 0, account name 0, users-folder 0, temporary folder 0, var-folders 0, cloud folders 0, vault names 0, phone shape 0, and e-mail other than the trailer's no-reply address and example domains 0, everywhere.
- E2-P's pattern, as W/7138 holds it: 0 lines on all 12 lane saves and the final maker. Leading-tilde lines and lines under the system's private folder occur only in held saves.
- Two classes in carried bytes that are no reference to open: `W/<N>` notation throughout the reports (no account or home), and walled folder names in maker 6592's report, on one line, as search exclusions in a command.

Root's scan of the push set, by its brief: the trailer only. I did not re-run that tool.

## 9. The web suite on the merged tree (mandate 8)

I made the merged tree with main's own `merge.merge` (`scripts/merged_7144.py`): `merged 9bc04b0096be9ab6fa1928d1f9712bdeb5965762 parents 50c98fca5…`, `main's file a byte prefix True addition follows it whole True` for both files, `archmap --check exit 0`, never pushed. The `pre` line of each run recorded GATE-ACTIVE absent and the oracle count 0; I waited at no point.

- Node v26.0.0 (host), `evidence/web26.out`:
  - `19:18:19Z npm ci exit=0`
  - `19:19:15Z npm test exit=0 | Test Files 12 passed (12) Tests 415 passed (415) | Unhandled lines 0`
  - `19:20:17Z npx vitest run exit=0 | Test Files 12 passed (12) Tests 415 passed (415) | Unhandled lines 0`
  - `19:20:47Z npm run build exit=0 | ✓ built in 1.52s`
- Node v22.23.4, CI's pinned major version, macOS arm64, `evidence/web22.out`:
  - `19:22:30Z npm ci exit=0`
  - `19:23:27Z npm test exit=0 | Test Files 12 passed (12) Tests 415 passed (415) | Unhandled lines 0`
  - `19:24:30Z npx vitest run exit=0 | Test Files 12 passed (12) Tests 415 passed (415) | Unhandled lines 0`
  - `19:25:06Z npm run build exit=0 | ✓ built in 1.82s`

CI's job (`ai-code-gates.yml:120-135`) runs `npm ci` and `npx vitest run` on ubuntu. I ran no Linux run. The host's one-minute load read between 287 and 368 at my reads.

## 10. Slips, disclosed

1. To check the row on 6478 A7 I printed `app.py:436` and `ReportPage.tsx:399` whole on my terminal; the second holds a PRIOR span of the screen. Neither is reproduced here, and no instrument printed it.
2. My first coverage regex took a heading form wider than the engine's and printed 145 ids and one false missing id. I narrowed it to the engine's `**A<n>.` form; only that result is reported.
3. My first engine script stopped on an empty array under `set -u` in macOS's bash, before the engine ran.
4. A first rough stripper of mine printed ALWAYS 113 by counting a shorter phrase with its own comment rule. I replaced it with the tree's own stripper and the engine's regex; only that is reported.
5. `e093de326` was absent from my single-branch clone until I fetched its branch, so two early commands failed and changed nothing. A `tools/capability_ledger*` pathspec failed in zsh, a `=====` echo aborted one read, and I re-ran that read; the six-path diff answers the ledger's question.
6. To judge the texts I printed on my terminal: the texts and the manifest whole; the entry and the settings row; all advisory sections, including held reports', with path patterns masked; a cut of the seated rows; the first lines of Q-007's substitute decision. For the letter I printed one heading cut at 40 characters from W/6319's file and a cut of 6447's brief line 55, which holds a short quotation of that ruling. None is reproduced here.
7. My Node 22 is a copy of door 7134's download from its scratch folder into mine; `shasum` of its tarball is one line of its SHASUMS256 file. Nothing is installed.
8. The web runner holds a `cd` inside a subshell. My clones hold main's whole tree, including names under walled folders; I opened none. Of the five model doors I read the opening sections, B paragraphs and advisory headings, and their briefs' mandates, each cut, not each file whole.
9. I started no container and ran no Python test module.
10. Two rehearsals of this report read NEW 1 on one line of my own in section 4, length 29. I re-worded that line, and I screened the last bytes before copying them here.

## BLOCKING

**None.**

## Advisory

- **A1. One re-worded clause and the title are loose about a failed mint.**
  - `what_it_is` now reads "Where the admission returned a receipt, which it does for the fictional campus" (land-msg.txt:4, banner, log entry). `packages/spine/api/app.py:808-814` mints on a fictional campus inside a `try`; a failed mint logs a warning and returns `receipt=None`, and doors 6478 and 6567 named that case. The title's "ends in failure words and a retry" also omits the receipt condition.
  - **The competing reading, stated in full:** "as on the fictional campus" named an example, while "which it does" could be read as a universal, false of the one error path, which is the class door 7097 refused.
  - I do not adopt it. The sentence holds no quantifier, it describes the path the server takes unless its own mint errors, and land-msg.txt:10 says in the same section that an admission without a receipt gets no new words; the four rows and the entry state the condition. I did not measure how often a mint fails. 7138's "meaning unchanged" is my one point against it, since the new verb asserts a little more. If root re-cuts for any other reason, "which only a fictional campus's can" would be exact.
- **A2. Under the M-set copy, two branch messages read underlying NEW.**
  - Message 1 (`199090293`) line 11, length 29, and message 5 (`4a79d27bb`) line 6, length 54, corpus `RULINGS_2026-10-29.md`. Class BRANCH-MESSAGE, not NEW; the shipped instrument the brief names lists neither. Neither reaches main, and the row at the manifest's `:638` says so. I printed no span.
- **A3. The "at main" `app.py` cites have no engine check.**
  - True today (section 3), in doored bytes. A unit that moves `app.py` before this landing leaves them naming lines of an older main. Root holds main still through this window; if main moves, re-read them and re-dry.
- **A4. The mark's words are behind the record.**
  - `DRAFT — not seated` stays on the page and in the witnesses, while DECISIONS records his seating of w23-w25. The texts only describe the mark. `seat-member-words-web` is the queued unit. I list the mark for his eye; nothing is seated here.
- **A5. Door 6576's placement is a protective choice with a cost.**
  - The named instrument reads NEW 0, and a 24-character run is the whole ground; whether it is more than a coincidence of words is not established. The move hides one REFUSED report's text, while its same-line defect stays quoted through 6577. The texts disclose this plainly.
- **A6. Door 6475's reason is true by class, loose by a segment.**
  - Its one occurrence of the system's private folder (`:215`) is the temporary folder's session prefix in a masking note, with no scratch-folder segment. "A path in the session's scratch folder" names the same private location, and the report is held either way.
- **A7. Door 7134's B1 heading stands quoted, with no word that it is cured.**
  - land-msg.txt:56 and the banner carry it, while the rows on 6576 A1, 6597 A8 and 6598 A5 say the clause stays true. The opening quoted on the same line names `tip e093de326`, so it is labelled. The engine refuses a B id in a decision row. A reader who follows the tip finds the shape in section 1.
- **A8. The basis names no ruling a reader can retrieve.**
  - That is the trade root accepted, since on main the label means something else. The gloss says what kind of ruling it is and where it is kept. Row 7134 A3's "says only" is loose, since the gloss also says what the ruling orders and what the engine admits. Harmless.
- **A9. Two things stay with root at the landing.**
  - If the gate ends red on the statespec timeout alone and root uses A44.1, the Landing-Basis's oracle clause carries no word of that; the row on 7134 A8 places the disclosure in the pull request's body, so it must go there. Not judged further: `gate` comes after me.
  - KEEP-BRANCH must cover `claude/webcure-prep-7138`, `claude/webcure-prep-7126` (it alone holds `e093de326` and `7bacd4b2e`) and `claude/web-cure-r241-6579`. All three are on origin today by `ls-remote`.

## Could not verify

- Root's `run`, `gate` and `records`, CI's verdict, and the records parts' own texts: they come after a signing door's SAFE.
- The web suite on Linux. I ran macOS only, on Node 26 and Node 22.
- The Python modules on this merged tree. No mandate names them; 7138 reports the engine and fictional-register modules green on its merged tree of this head, which I did not repeat.
- The pull-request numbers in land-msg.txt:27's list of landings; they are the engine's.
- Whether the runs at 6576's `:192`, 6526's `:187` or the two messages of A2 are more than a coincidence of words. I printed no span.
- The landing's session link. `[basis].session` equals the tip commit's trailer and main's last landing's. My own harness's attribution names another link, and I cannot establish which one root's landing commit should carry. The texts state nothing about it beyond the trailer line.
- Root's A3 scan of the push set: taken from the brief, not re-run.
- Every maker's measured count quoted inside pinned reports. I read them as claims and re-derived only those the texts state.
- The bound in WebKit or Gecko: the doors measured Chrome and Node, and the row says the runtimes they had.

SAFE
