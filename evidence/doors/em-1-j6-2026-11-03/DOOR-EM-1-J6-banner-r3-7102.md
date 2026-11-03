*Saved verbatim from the report of door 7102 on EM-1-J6; nothing below this line is added or removed.*

#7102 DOOR-EM-1-J6-banner-r3: the third banner door on EM-1-J6, the signing door's reading of its fourth dry package against the record

Worker 7102 (Opus 5.5), door, stream L, under root 6319. I built none of this unit, its cure, its fold or its manifest, and I judged no earlier round of it.

PACKAGE 632bfe99a8d086a2

Notation. W is the reviews folder, H the hand's checkout (read only), E root's ceremony folder for this unit (read only), C my own fresh clone of GitHub's main (made for this door, never pushed), and S my scratch folder under the session scratchpad (`<scratchpad>/7102`). Every time is UTC from `date -u`. Figures carry the command that produced them; for the ruling-241 screen I give counts and classes only.

**Verdict in one line.** SAFE. The folded commit's tree is 7076's second tree; my own clone of main re-makes the package with identical bytes; each count, universal and cite I re-measured in the texts and the manifest is true for every member it speaks of; the 36 saves are exact and the 14 lane saves clear main's guard; and nothing that enters main has a NEW screen row, a private path or personal data. Blocking findings: none. Advisories: five.

## 0. Pins and clock

| item | evidence |
|---|---|
| brief | `shasum -a 256 W/7102/BRIEF.md` printed `bc75a263667fa23c487bba5bf16b29971a739455281d066f8258eaada51640e4`, the pinned value |
| clock | W/7102/STARTED did not exist; my first command wrote `2026-11-03T10:56:48.278454+00:00`; mandatory stop 13:26:48Z |
| tips | `git ls-remote https://github.com/librationhq/platform.git` printed `a5e8894dbf08c617af22eb7427ac5cd122adc3f4 refs/heads/claude/em1-j6-prep-7023` and `95510fb1c56c310fae1ef149c56c9d23e499c817 refs/heads/main` |
| my clone C | `git clone` of GitHub, `exit=0`; `git rev-parse HEAD` `95510fb1c…`; `git fetch origin claude/em1-j6-prep-7023`, FETCH_HEAD `a5e8894db…`; `git status --porcelain` 0 lines at the start and after the engine's dry |
| gate marker and oracle | W/STREAMS/GATE-ACTIVE absent at about 11:01Z, 11:10Z and 11:22Z (`ls`: no such file); the brief's oracle count printed `0`; test agents `4` |
| what main moved | `git log --oneline 39432d8cf..95510fb1c`: two commits, the RULINGS-RECORD-A42 landing and its records part; `git diff --name-only 39432d8cf 95510fb1c` touches none of `exchange/CHECKER_CHANGES.md`, `exchange/PROVISIONAL_SETTINGS.md`, `tools/stranger_sources.json`, `ARCHITECTURE_MAP.md`, the migrations or the engine's code; it adds `tools/landing/manifests/rulings-record-a42.toml` and one new rulings file, `exchange/RULINGS_2026-10-29.md` (`diff` of the `RULINGS` names under `exchange/` at `7d9185ace` and `95510fb1c`) |

## 1. The fold (mandate 1)

- `git -C H rev-parse '83cbf9c7b916e92daedb0944a4563f634ed50259^{tree}' '4b2492754^{tree}'` printed `2389e3c49692cb4dd3d4437711b3a648553b874e` twice; `git rev-parse '4b2492754^{tree}'` in C printed the same.
- `git log --format='%H %P %s' 7d9185ace..a5e8894db` in C: `4b2492754…` has parent `78f7dd27355ef71a6930180f6fc58a168906f57f`; `a5e8894db…` has parent `4b2492754…`; 18 commits, none with two parents.
- `git diff --name-status 4b2492754 a5e8894db`: `M tools/landing/manifests/em-1-j6.toml`, one line. `git diff --name-status 78f7dd273 4b2492754`: `M packages/spine/tests/test_overlay_release.py`, one line.
- Maker 7076's two commits (`3148d5dda`, `83cbf9c7b`) are in H's store; neither is reachable from origin: `git cat-file -e` of each in C, a clone of every branch head on GitHub, exited `1`, and `grep` of the full `ls-remote` listing (855 refs, pull refs included) for either sha found nothing. So "is not published" (manifest :35; rows for 7081 A6 and 7082 A6) is true as measured today.
- Each earlier prep commit changes only the manifest: `git diff --name-only <c>^ <c>` for `64e476e8f`, `86e19764e`, `b716065f0`, `ac84fe8ec` and `78f7dd273` each printed only `tools/landing/manifests/em-1-j6.toml` (manifest :26-28).
- **The fold message's claims, each measured.** "the module still runs 33 tests under the same names": `grep -oE 'def test_[A-Za-z0-9_]+' | sort` at `78f7dd273` and at `4b2492754`, `diff` empty; `grep -cE '^\s+def test_'` gives 33 at the tip (whose module blob is the fold's) and 11 at `7d9185ace`. "No assertion, wait condition, bound or message changes": my AST script (S/…, `ast.unparse` of every `assert*`/`fail` call and of every wait's four arguments) printed `asserts base 319 fold 319 equal True only-base 0 only-fold 0`; the fold's fifteen `self._until(...)` calls carry exactly the base's fifteen `gh.cutc_until` argument tuples, and the one extra wait tuple at the fold is the helper's own inner call `('sql', 'args', 'bound', 'what')` (`only base: 0`). The eight named witnesses are the eight names in `_TOGETHER` (W-J6-17, -14, -16, the cadence witness the docstring at :1566 calls W-J6-3, -8, -12, -13, -15). "no product code, shared helper or other module is touched": the fold's diff is the one test module. The message names no pull request, CI run or ruling (`git log -1 --format=%B`, read whole).
- **The manifest commit's message** (read whole): each clause matches the diff (the 7066 and 7076 lane rows, 7063 moved from final maker, 7072/7081/7082 held, a row per advisory of the three doors, the header, the dated re-measurement, the three re-worded dispositions, this prep as final maker). No PR number or run id: `git log -2 --format=%B a5e8894db | grep -nE '#[0-9]{3}|[0-9]{9,}'` printed nothing.
- **PR numbers in typed fields.** `git diff -U0 78f7dd273 a5e8894db -- tools/landing/manifests/em-1-j6.toml | grep -E '^[-+]' | grep -nE '#[0-9]{3}\b|actions/runs|PR '` printed only the old and new forms of the dated 2026-10-31 size sentence naming another unit's PR #335, which was on the branch before (`git show 78f7dd273:… | grep -n 'PR #335'` → line 247) and is re-wrapped, not added. The new cure text (:29-36, :323) and every new decisions row name no PR and no run.

## 2. The package, re-made (mandates 2 and 6)

I ran main's engine from C myself (`python3 -B -m tools.landing check|dry --manifest <the tip's blob, extracted to S> --clone C --hand H --out S/mydry --tip a5e8894db…`, `PYTHONDONTWRITEBYTECODE=1`):
- `check exit=0`: `CHECK: every pre-merge refusal passed for EM-1-J6 on main at 95510fb1c; register entry 41 is next; nothing written`, the same line as `E/check-console.txt`.
- `dry exit=0`: the same three resolved-file lines; `Would insert 136 banner lines + 1 blank at fix_plan.md line 19 …; would append the six-line entry after the log's line 1735. The code PR: its diff, measured as the CI door measures it, is 478,143 bytes, against the hand's 650,000-byte threshold …, under it. The records lane: 14 reports in 2 part(s).` and the PACKAGE line above.
- `cmp` of each of my ten texts with E/out: `equal` ten times; `DRY-STAMP.json` equal as JSON (`stamp equal True 632bfe99a8d086a2`). `E/em-1-j6.toml` equals the tip's blob (`cmp` → equal; sha256 `3285a251d0978cb3…`), and the stamp's manifest digest `8649504a…` equals `tools.landing.manifest.digest` of that file, which I recomputed.
- C's porcelain after the dry: 0 lines.

## 3. The texts against the record and the tree (mandate 2)

Every count and universal below was re-derived over its whole population; each held.

| sentence (where) | population and command | result |
|---|---|---|
| 18 commits over `7d9185ace`, none a merge; 18 carry a Co-Authored-By trailer naming Claude Opus 5.5 (land-msg.txt:21; log entry) | `git log 7d9185ace..a5e8894db`; `--format='%(trailers:key=Co-Authored-By,valueonly)' \| grep -c 'Claude Opus 5.5'` | 18 commits, each with one parent; `18`; Landing-Basis trailers `0` |
| 18 files (1 added, 17 modified), +5,048 −60, and the eighteen per-file figures (land-msg.txt:21) | `git diff --numstat --no-renames 7d9185ace a5e8894db`; `--name-status \| cut -f1 \| uniq -c` | each row equal; `total +5048 -60 18`; `1 A`, `17 M` |
| 22 `def test_` added in the overlay module, 22 of its 33 (:32) | `grep -cE '^\s+def test_'` at `7d9185ace` and the tip | 11 and 33 |
| 8 door reports carried of 24 the manifest names; 2 REFUSED, 6 SAFE (:61) | the records table: 7 DOOR rows in the lane + 16 under not_carried + the signing door | lane doors 6442, 6480, 6568, 6583, 6584, 7059, 7066; REFUSED 6568 and 7059 by their last lines; SAFE the other five and the signing door |
| the five held doors that end REFUSED: 6408, 6467, 6487, 6580, 6581 (:61; log entry) | `carry.report(...)["last"]` for all 16 held door saves (S/saves_7102.py) | exactly those five end REFUSED; the other eleven end SAFE |
| 14 lane reports, 7 door and 7 maker or investigator, of the 35 other reports; part 1, 9 files (5 door, 4 maker); part 2, 5 files (2 door, 3 maker) (:71; READMEs) | the 36 rows of the records table less the final maker | equal, name for name |
| 5 carried records redacted, 17 substitutions (:71) | `carry.report(...)["subs"]` over the lane and the final maker | 6340 5, 6442 3, 6527 2, 6572 3, 7076 4; all others 0 |
| 51 decisions rows quote a heading, 65 name ids only (:73) | the 116 rows; coverage below | 116 = 51 + 65; rows for held reports are exactly those printing the held clause |
| register entry 41, after 32-40 (:32) | engine check at 95510fb1c; `git diff --name-only 39432d8cf 95510fb1c` does not touch the register | `register entry 41 is next` |
| README byte, digest and original-digest cells | `wc -c` and `shasum -a 256` of my carried bytes (main's `carry.carried_bytes`) for 6340, 6527, 6572, 7076, 6442 and the final maker | each equal to its README cell (e.g. 7076 `43932` `f9160159274d2095`, original `59cf4106e9e016f8`; final maker `30934` `6ac91089610cf9d8`) |

**The law list (door 7083's B1 measure).** `python3 -I -B W/7089/scripts/proof_b1_7089.py C <manifest> H E/out` (main's `texts.unquoted` and `manifest.QUOTED`, the clone at 95510fb1c): `rulings-file cites in own words, outside the law-list block: 7`, `set aside (file not on main at the base): []`, **`outside law list not in it []`**. Every rulings or standing-authority cite the texts make in their own words is on the law list, and each law-list file is on main at the base.

**Glosses of who did what.** Manifest :17-19 (7066 read the package before the cure and signs nothing now), :21-28 (7089's commit adds the placement; the earlier prep commits and their makers), :29-36 (7076 wrote two commits, this prep's maker folded them, 7072 measured, 7081 and 7082 judged), :54-56 (the four reports on the cure and why each is placed where it is) and :323 / land-msg.txt:6 (the cure in the substance) are each true against the commits above, the reports' own headings and DECISIONS' entries of 08:55, 10:24 and 14:22 IST. The cure sentence's "every assertion, wait condition, bound and message stays as it was" is my AST measure above, not only the doors' word.

**The universals of door 7097's lesson**, each held of every member: "the earlier prep commits each changed only this manifest" (five of five); "one commit that changes a test module and not this manifest" (the fold: one path); "folded them, unchanged … whose tree is exactly the tree of their second" (tree equality); "the first … is not published" (no origin ref reaches `3148d5dda`); "every assertion …" (319 of 319 calls, 15 of 15 waits); the lane comment's "the lane names the reports whose text the ruling-241 screen finds clean in file mode, with no private reference and a passing person-data guard" (fourteen of fourteen, section 5 and section 6); "the reports named under not_carried stay out, each with its own reason" (21 of 21 carry a `why`); 7081 A9's row "makes each stale line of this manifest true at this tip" (I read every comment paragraph and typed sentence at the tip; I found none false, and the three items 7076's §8 listed are re-worded at :21-28, :277 and :264-271).

**The earlier-record comment (:66-83), re-counted today** (`find` in H's REC by file name only, names holding `-EM1-` or `-J6-` and not `-EM-1-J6-`): EM1 74 (journeys 37 DOOR, 2 INV, 27 M, 1 QUAL; top level 2 DOOR, 4 M, 1 ROOT), J6 57 (journeys 36 DOOR, 1 INV, 20 M); 131 in all, 124 under journeys and 7 at the top level, all seven EM1; by prefix 75 DOOR, 51 M, 3 INV, 1 QUAL, 1 ROOT. Each figure of the comment holds.

## 4. The manifest's typed fields (mandate 3)

- **split_bytes and its dated comment (:255-276).** The 2026-11-03 paragraph says maker 7089's dry at 39432d8cf printed 446,054 bytes with a small placeholder in place of each report: W/7089/evidence/w2-i-t1-dry.txt holds `CHECK: … on main at 39432d8cf` and `The code PR: its diff, measured as the CI door measures it, is 446,054 bytes, …` (`grep -o`). The 81,653 figure: `find` of `DOOR-*banner*` in H's REC sorted by size puts `DOOR-EM-1-J6-banner-r2-7066.md` (81,653) first today, above LANDING-FOLLOWUP-1's r5 (81,314); the largest `M-EM-1-J6-*` is still 6491's (114,238). D + A = 446,054 + 195,891 = 641,945; the smallest multiple of 50,000 at or above it is 650,000. At this package, root's dry and mine both print 478,143 bytes with the final maker's real save (30,934 bytes) in place of its placeholder; less that save, about 447,200 remain, and with A the sum stays under 650,000, so the rule still gives the typed value (an estimate, not a dry; advisory A3). The cap sentence and the whole-unit sentence are unchanged from the branch before and stay true.
- **`final_maker`** names `M-EM-1-J6-prep-r4-7089-report.md` at `at-dry`; the dry pinned `6ac91089610cf9d8`, the sha256 of H's save (`saves_7102.py`).
- **`[[decisions]]` coverage** (`python3 -I -B W/7089/scripts/coverage_7089.py S/unitsaves E/em-1-j6.toml`, over copies of the 36 unit saves): `reports 23; ids in the reports 138; ids in the rows 138; rows 116`, `missing []`, `extra []`, `duplicates []`. Door 7066's A1-A14, 7081's A1-A9 and 7082's A1-A7 are each a row. The same heading pattern over every maker and investigator save of the unit, 7072's and 7076's included, found no advisory id (`[]` for each of the 13), so neither owes a row.
- **Each new row against its door's own words.** I read 7066 A1-A14, 7081 A1-A9 and 7082 A1-A7 in W and each row's disposition beside it. 7081 A1's "every one of them red, as the door measured" is its S7-nostart run (all eight ERROR); 7081 A6 and 7082 A6 are answered by the fold (section 1); 7081 A9 by this commit (section 3); 7066 A3 by :304's new words. The rest are noted or left with the unit's makers or the hand, and none claims work as done that was not done.
- **7082 A1** (:998-1002; land-msg.txt:183): dispositioned as a property the five bodies already had before the cure, with the older-than strengthening left with the unit's makers and "not made here". It is not claimed as done. The row's opening "noted as the door measured it" is looser than the door, which measured the AST equality and says its base reading follows from that equality without a run at the base (advisory A1).
- **Lane and not_carried placement** (main's engine at 95510fb1c from C: `carry.report`, `carry.carried_bytes`, `carry.guard`; S/saves_7102.py and S/priv_7102.py). Every reason of the four new placements is true:
  - 7076, lane: guard passes; ruling-241 NEW 0 (section 6); 0 lines on the private-reference patterns (home path, dashed home, leading tilde, the macOS private root, the system temporary folder, the per-user temporary folders, cloud folders); its eleven `scratchpad` mentions are bare words or elided relative forms (`…/scratchpad/7076/…`), and its four home paths are redacted at carry.
  - 7066, lane: guard passes; NEW 0; 0 private-reference lines.
  - 7072, held: guard over main's code `holds 1 receipt-shaped string(s) that name nothing in the tree's code`; 1 leading-tilde line; ruling-241 NEW in file mode: see section 6. Its reason (:313) is true on each of its three counts.
  - 7081, held: 1 line holding the absolute path of its own scratch folder under the system's temporary area; guard passes. Reason (:314) true.
  - 7082, held: guard over main's code `holds 3 receipt-shaped string(s) that name nothing in the tree's code`; 0 private-reference lines; NEW 0 (section 6), so "receipt-shaped strings alone" (:56, :315) holds. Root's ruling keeps it held under E2 over main's code, as for 6487; the reason says "over the code without this unit", which is what I measured (the dry's own guard, over the merged tree, is not what the reason claims).
  - The earlier rows: 6487 still `holds 1 receipt-shaped string(s)` over main's code; 6408 still returns the kind `phone`; 6494 still the digest-claim shape; 6575 one line in the system temporary folder; 6400 one line under the macOS private root; 6494 two tilde lines. Each reason stands.

## 5. The saves (mandate 4)

`python3 -I -B S/saves_7102.py C H W E/em-1-j6.toml` (main's engine from C):
- `glob matches 36 rows 36 equal sets True dupes 0`: the glob `exchange/session-2026-10-11-claude/*-EM-1-J6-*`, matched with case over H's REC, gives exactly the 36 names of the lane, not_carried and final-maker rows.
- For all 36 saves: the first line is the header form the manifest's comment gives (`header True`), and the bytes after it equal one empty line and then W/<worker>/FINAL.md byte for byte (`formH True` ×36), the five new saves (7072, 7076, 7081, 7082, 7089) included.
- For the 14 lane rows: the sha256 of the save equals the row's digest (`sha True` ×14), and each row's `last` equals the save's last line where typed (6442, 6480, 6583, 6584, 7066 SAFE; 6568, 7059 REFUSED).
- `carry.guard` with main's code, over the carried bytes: `passes` for all 14 lane saves and the final maker.
- W/7089/FINAL.md's sha256 is `c867f99528…`, the digest root's admission record gives for it, and the final maker's save body equals it.

## 6. Ruling 241 and the person-data and private-reference guard (mandates 5 and 6)

**Instrument.** `W/6509/scripts/r241_6509.py` (sha256 `52c7294d196ffd55…`), run unchanged with C as its repository and the tip `a5e8894db…` as its head, from S, through S/r241_drive.sh; 49 runs, `exit=0` each (`grep -c exit=0` 49, no other), plus one separate run over the manifest's joined comment paragraphs, whose FAILING line printed and whose exit code I did not capture. Corpus line: `corpus: rulings blobs 18 founder files 16 normalized chars 1392447 distinct windows 1317133`; landed text `1911 text blobs of 1931 non-walled names`. I give counts and classes only.

**Range mode** over `7d9185ace..a5e8894db` (`--frm 7d9185ace…`): `FAILING HITS: 195 | by class: {'BRANCH-MESSAGE': 1, 'PRIOR': 194} | T1 1 T2 194 | messages 18`. The one T1 row is message 7 (`3a23c67f5`) line 7, length 28, the doored message door 7066 classed; its range over `78f7dd273` gave the same total and the same split with 16 messages (I compared totals and classes, not row for row). **No row is NEW**, so no row falls outside root's earlier readings.

**File mode, NEW/PRIOR per input:**

| what enters main | NEW / PRIOR |
|---|---|
| land-msg.txt, banner.txt, banner-wrapped.txt, the wrapped banner with prefixes stripped and lines joined, log-entry.txt | 0/16, 0/10, 0/8, 0/10, 0/7 |
| README-doors.md, README-makers.md, the four README-records files | 0/4, 0/1, 0/1 each |
| the manifest; its 13 comment paragraphs, each joined (wrap-safe) | 0/19; 0/5 |
| the final maker's carried bytes (7089) | 0/9 |
| the lane's carried bytes: 6340, 6442, 6480, 6527, 6568, 6572, 6583, 6584, 7023, 7059, 7062, 7063, 7066, 7076 | 0/15, 0/13, 0/20, 0/16, 0/14, 0/15, 0/14, 0/31, 0/15, 0/15, 0/11, 0/4, 0/9, 0/8 |

NEW 0 in every input that enters main. The held reports, for their reasons only (none enters main): 6344 6/19, 6345 1/12, 6400 7/23, 6408 4/14, 6437 3/7, 6441 4/13, 6452 3/21, 6467 5/30, 6474 2/18, 6487 1/10, 6488 1/19, 6491 4/9, 6494 5/21, 6498 3/10, 6499 2/31, 6575 0/15, 6580 0/0, 6581 0/2, 7072 1/11, 7081 0/10, 7082 0/16. Each matches door 7066's figures but 6487's PRIOR (9 then, 10 now; the founder files grew from 14 to 16 between the two readings, the likely cause, which I did not trace); 7072's one NEW run is its reason's "one run", and 7081's and 7082's 0 bear out that neither is held for the screen.

**The corpus at today's main** (advisory A4): the copy S/r241_mset_7102.py, M set to `95510fb1c`, read `rulings blobs 19 founder files 16` and `1975 text blobs of 1996 non-walled names`; over the ten texts, the joined banner, the manifest and the carried bytes of 7066, 7076, 7089 and 7063 it gave PRIOR only (land-msg.txt 0/16, banner 0/10, 7066 0/10, 7076 0/8, 7089 0/9, 7063 0/4, the manifest 0/19, every README 0/4 or 0/1). NEW 0.

**Person data and private references** (S/priv_7102.py: the tree's own guard through main's `carry.guard`, plus line counts for the home path, its dashed form, the account name, a leading tilde, the macOS private root, the system temporary folder, the per-user temporary folders, cloud folders, the users' home root, wall names and e-mail shapes; values never printed):
- The ten texts and the manifest: `guard passes` for each; 0 lines on every private pattern; one e-mail-shaped line, the land message's attribution trailer (0 shapes that are not the fictional or attribution forms).
- The fourteen lane saves and the final maker, as carried: `guard passes` for each; 0 lines for the home path, its dashed form, the account name, the users' home root, a leading tilde, the macOS private root, the per-user temporary folders and cloud folders; the only e-mail shapes are the attribution address; 7062's two temporary-folder lines are the bare folder name door 7066's A9 already read as no private reference; 6480's one wall-name line is a list of the walls' names, no content. The `scratchpad` mentions are bare words or elided relative forms.
- So the tree's person-data guard, with the attribution trailer set aside as the engine sets it aside, returns nothing for any input that enters main, and the e-mail shapes there are the attribution address alone.

## BLOCKING

**None.**

## Advisory

- **A1. The row for 7082's A1 opens "noted as the door measured it", where the door measured less than that.**
  - Door 7082 measured the syntax-tree equality of the five bodies and the five passing under its wait-skipping run at the head; it says in its own words that the same property at the base is a reading from that equality and that it did not run it there. The row (manifest :998-1002, land-msg.txt:183) goes on to say "since by the door's syntax-tree equality", which is the door's basis, so the sentence is true in substance and claims nothing as done. A later prep could write "noted as the door reasoned from its measured equality".
- **A2. The row for 7059's A3 (manifest :786, land-msg.txt:147) still credits commits `b716065f0` and `ac84fe8ec` with the reason's wording, which this prep's commit re-worded again.**
  - Its gloss, that the reason says "the guard reads that string over the code without this unit", is still true of :304 (the receipt-shape check is part of `carry.guard`, whose docstring names it), and maker 7089 judged it so. Only the attribution is now partial: `a5e8894db` made :304 name the engine's receipt-shape check. No sentence is false; noted for the next prep that touches the row.
- **A3. The code PR at this package is 478,143 bytes, and the dated size paragraph's allowance for the signing door is 81,653 bytes.**
  - The run's code PR will be this figure less the engine's placeholder plus the signing door's save (this report, with its header) and its README row. This report is far under 81,653 bytes, so the run stays well under 650,000. The paragraph's 2026-11-03 figures are dated measurements at 39432d8cf and are true as dated; my estimate that the rule still gives 650,000 at 95510fb1c (about 447,200 + 195,891) is arithmetic on root's and my dry figures less the final maker's save, not a dry with placeholders.
- **A4. Main gained `exchange/RULINGS_2026-10-29.md` after the base, and the brief's instrument draws its rulings corpus at the base.**
  - `r241_6509.py` reads the RULINGS blobs at its fixed M (`7d9185ace`), so that file is outside its corpus (it read 18 rulings blobs and 16 founder files). I ran a copy, S/r241_mset_7102.py, with only its M line set to `95510fb1c` (`diff` shows that one line, line 13) over the ten texts, the joined banner, the manifest and the four new or moved lane saves: PRIOR only, NEW 0 in every one (section 6). The hand may want the shipped instrument's corpus to follow main.
- **A5. Several sentences rest on DECISIONS and on reports rather than on bytes I could re-measure here.**
  - The CI shard's time and its cause (7072), the cure's runtime behaviour and sabotage parity (7076, 7081, 7082), and the hosted run's re-measure "before any merge" (a statement of process). I checked the source-level claims myself (names, assertions, waits, paths) and ran no test of the module.

## Could not verify

- The size of the hand's placeholder for 7089's report in the dated trial dry ("under two hundred bytes"): the placeholder was never saved, as 7089 says.
- The cure's behaviour under CI's Linux 3.12 and the shard's time on the hosted run: the brief named no test for this door, and I ran none of the module's tests. The engine's dry ran its own merged-tree step, which may run the capability-ledger test module in a temporary copy (main's `merged.py:153-162`); the gate marker was absent then.
- Whether any origin pull ref holds a commit built on `3148d5dda`: no ref's head is either unfolded commit and C's clone of every branch head does not reach them; pull refs were checked by head sha only.

## Slips and disclosures

- My first engine invocation used `python3 -I -m tools.landing`, which isolated mode cannot import from the clone; it failed at import (`check exit=1`, `dry exit=1`, nothing run) and I re-ran without `-I`. C stayed clean (porcelain 0).
- One read-only `git log` format in C printed the commits' author field to my own console; nothing of it is in this report or any file.
- Several redundant background waiters on my screen logs; each only read a log file.
- The ruling-241 instrument wrote its `--json` files into S; nothing was written in E, H or any worktree. My writes: W/7102 (STARTED, clone.log, FINAL.md) and S, plus the clone C, a folder named for this door beside the other worktrees, which root may delete.

SAFE
