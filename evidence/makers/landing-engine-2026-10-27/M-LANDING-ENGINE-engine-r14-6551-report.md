*Saved verbatim from the report of maker 6551 on the landing engine; nothing below this line is added or removed.*

#6551 MAKER — landing engine, round 14: the catalogue map's rows H2 and H9 made true (banner door 6546's B1), the engine's own register entry made true of the commit, and this round's reports named

Status: **COMPLETE.** Worker 6551, maker (Opus 5.5), under root 6319. Before reading the brief I checked its sha256, and it matched. Clock: the start file records 2026-10-27T12:47:06Z. This report was written from 13:05Z. Every time here was read from the system clock.

Notation, so that no private path appears: `<H>` is the hand's checkout (I read only its git objects and its record files); `<T>` is the branch's worktree `engine-cure-6504`; `<S>` is my scratch directory; `<W>` is the campaign's reports root. I did not open root's ceremony folder.

## 1. The branch head and its one commit

- Tip built on: `e00b5d7ec123beef0728f55aefeff574fbdb2f98`. `git -C <H> ls-remote origin claude/landing-engine-5143 main` printed `e00b5d7ec123beef0728f55aefeff574fbdb2f98	refs/heads/claude/landing-engine-5143` and `7d9185acef112b0da5b3123350f9de6e9428066c	refs/heads/main`.
- Branch: `claude/landing-engine-cure-6504`, in `<T>`. At the start, `git -C <T> rev-parse HEAD` printed `e00b5d7ec123beef0728f55aefeff574fbdb2f98`, and `git -C <T> status --porcelain | wc -l` printed `0`.
- Head: `ee8940cd3325c34de404a5fb12d2a9a2f0f3b905`, tree `ba833a9379e12e76eac98e718251de8ee10bb34b`. It is one commit over the tip, made in `<T>`. After the commit, `git -C <T> status --porcelain | wc -l` printed `0`.
- Nothing was pushed. The revert is `git revert ee8940cd3325c34de404a5fb12d2a9a2f0f3b905`.

## 2. The change: three files, nothing else

`git diff --numstat e00b5d7ec ee8940cd3` printed:
- `2	2	exchange/CHECKER_CHANGES.md`
- `3	3	tools/landing/CATALOGUE_MAP.md`
- `12	6	tools/landing/manifests/landing-engine.toml`

| file at the head | lines | bytes | sha256 (16) | git blob |
|---|---|---|---|---|
| `tools/landing/CATALOGUE_MAP.md` | 279 | 46554 | 0fec00dc1f93c20e | 59ea9f90ef72fde1 |
| `tools/landing/manifests/landing-engine.toml` | 212 | 20210 | 816e98951e23ae45 | 8346675854e21593 |
| `exchange/CHECKER_CHANGES.md` | 1184 | 303657 | 32bf5224a9275fc5 | 95d572a82ed68956 |

No code and no test changed. No test was added.

### (a) The map rows H2 and H9, measured by sabotage

I measured each row in `<S>/sab`, a sparse shared clone at `e00b5d7ec` whose checkout leaves out the walled paths. The script is `<W>/6551/scripts/sab_6551.py`. Each sabotage ran alone and was then restored by `git checkout`; the restored bytes equalled the committed blob, and the porcelain was empty, each time. There were two kinds:
- **S1 (disable).** The check's refusal can no longer fire. A test that really makes the check refuse would turn red. The selection is the whole module.
- **S2 (reach).** The check fires where it should not (H2: no output ever matches a tree; H9: the re-key leaves the old file). A test that passes through the check would turn red.

Verbatim result lines (`<W>/6551/evidence/sab-run.txt`; each run's capture is beside it):
- `H2-S1 sabotaged (tools/landing/merge.py): exit 0 | Ran 94 tests in 95.394s | OK | failing [] | REFUSE lines []`
- `H2-S1 restored (bytes equal the committed blob: True; porcelain empty: True): exit 0 | Ran 94 tests in 91.964s | OK | failing []`
- `H2-S2 sabotaged (tools/landing/merge.py): exit 1 | Ran 1 test in 2.096s | FAILED (failures=1) | failing ['test_a_unit_cut_onto_a_predecessor_lands_by_merge_tree_its_predecessors_entry_once_on_main'] | REFUSE lines ['REFUSE: git merge-tree printed no tree']`
- `H2-S2 restored (bytes equal the committed blob: True; porcelain empty: True): exit 0 | Ran 1 test in 3.388s | OK | failing []`
- `H9-S1 sabotaged (tools/landing/merged.py): exit 0 | Ran 94 tests in 92.564s | OK | failing [] | REFUSE lines []`
- `H9-S1 restored (bytes equal the committed blob: True; porcelain empty: True): exit 0 | Ran 94 tests in 91.611s | OK | failing []`
- `H9-S2 sabotaged (tools/landing/merge.py): exit 1 | Ran 1 test in 2.515s | FAILED (failures=1) | failing ['test_a_migration_rekey_moves_the_units_file_to_the_next_free_number'] | REFUSE lines ["REFUSE: the staged set is not the branch-side files and the records: extra ['db/migrations/0003_c.sql'], missing []"]`
- `H9-S2 restored (bytes equal the committed blob: True; porcelain empty: True): exit 0 | Ran 1 test in 3.433s | OK | failing []`

Reading:
- Under S1, all 94 tests stay green for both rows, so no test of the module makes either check refuse. No existing test can be named.
- Under S2, each row's old named test turns red, with the check's own refusal. That shows the test passes through the check, and that the check refuses the defect it guards against. It does not make either test a tampered-fixture witness.
- So the brief's second branch applies: each witness cell now opens with the dash and gives the reason, in the form of the map's other such rows. The rows' disposition and their 'where' cells are unchanged.
  - **H2:** the cell says the check is exercised by the predecessor test's dry run; that git prints no tree only when the merge itself fails, which no fixture here makes it do; and that the predecessor is checked first (C12 and C13).
  - **H9:** the cell says `merge.migration_rekey` itself removes the old file from the index and the disk, so no fixture leaves it; and that the re-key test passes through the staged-set compare (`merged.after`), which refuses a left one. That last clause is what H9-S2 measured.

**The count line (`CATALOGUE_MAP.md:11`).**
- The rounds that recounted it now include 14.
- The split reads 74 named tampered-fixture witnesses and 42 that name none, each saying why. The E2E-only subset is "7 of the 42", with the same seven rows.
- One sentence is added at the end. It says that round 14 moved H2 and H9 to the dash under door 6546's B1, because a sabotage that stops either check refusing left the whole module green.
- The line's earlier history sentences are unchanged.

**The `what_it_is` sentence, re-checked against all 148 rows.** The sentence did not change: old length 335 characters, new length 335, and the field 1,282 both times. The sentence holds no digit run (`lengths_6551.py`; evidence `sentence-lengths.txt`). My checks at the head:
- `maprows.py` (maker 6539's, unchanged):
  - `rows 148 | distinct ids 148 | dispositions {'implemented': 116, 'generated away': 31, 'dropped': 1}`
  - `rows with an empty 'where' cell: 0`
  - `implemented: 116 | witness cell opens with a dash: 42 (bare dash, no words: 0) | empty witness cell: 0`
- The map scan (`scan_6551.py`, section 5, witness 1):
  - Every named test exists.
  - Of the 74 rows that name a witness, 45 name test methods, and none of those methods lacks a refusal assertion (`self.refuses(` or `assertRaises`).
  - The other 29 rows name subTest rows of the inputs, origin or base tables, or "as <row>". I did not re-verify these beyond the scan's existence checks; door 6546 checked them.
- What is established: the sentence fits every row's shape, and H2 and H9 are measured by sabotage. What is not established by me: that each of the other 72 named witnesses refuses on its own row's check, rather than on another row's. Door 6546 read 16 of them against their tests; I sabotaged none of them.

### (b) The engine's own register entry

Two lines changed, both below the entry's heading at `:1170` (evidence `register-diff.txt`):
- **Doors (`:1182`).** I added the verdict of each door on `26d0dc4bf` and on `e00b5d7ec`, in the entry's own form ("judged …, and its report ends `SAFE`"), quoting no report text:
  - on `26d0dc4bf`: precheck 6524 `SAFE`, ordinary door 6531 `SAFE`, bypass door 6532 `SAFE`, banner door 6534 `REFUSED` (it judged the dry run's package at that commit);
  - disclosure door 6533 `SAFE`, on the push of the commits after `4ef7625d4` up to `26d0dc4bf`;
  - disclosure door 6544 `SAFE`, on the push of `e00b5d7ec`;
  - banner door 6546 `REFUSED`, on the dry run's package at `e00b5d7ec`.

  Maker 6539's span is now bounded "up to `e00b5d7ec`" and called its answer to 6534's B1. Its old clause said the sentences "say what the map gives for every row", which was false at its commit, so it now says only that they are re-worded. A new sentence names the commits after `e00b5d7ec` as maker 6551's answer to 6546's B1 and says what it changes.
- **Reversal (`:1184`).** The cite follows the manifest's `revert` line from `:186` to `:192`. `grep -n '^revert = '` on the head's manifest printed `192`.

The entry's What-it-checks paragraph is unchanged. Its catalogue sentence is the manifest's, and it now holds for every row in the sense of (a).

### (c) The records

- `final_maker = { path = "exchange/session-2026-10-11-claude/M-LANDING-ENGINE-engine-r14-6551-report.md", sha256 = "at-dry" }`. The header comment names maker 6551's round-14 report.
- Maker 6539's round-13 report (sha256 `14f9478e006518104bfd7c4c2d1fc50d7ebd22018099d6af929bd0f0086fc28b`) is **in the lane**.
- Banner door 6546's round-2 report (`0b918bb4406a1427c3f6898137aa1f1489c8c16d46e27be07b77a7e564bf313a`) is **in the lane**.
- Disclosure doors 6533 (`6e0dcd22ee41e91fe4db12dd486520b79f9d7212de762677fc8343aa2b9a1db2`) and 6544 (`0f9ab46dfaaa0a5ba7c6fb3d8d5af86e56c9fc45f0d29d90327032e52d1dfa2b`) are **named not carried**. Each takes the existing reason for a report that names a private working path and holds words the screen classes as new, re-used byte for byte.
- Both new lane rows are pinned by full sha256 with no last-line pin, as are the rows of 6534, 6537 and 6538. Each `shasum -a 256` in `<H>` equalled the brief's pin.
- The header comment's lane sentence now says twelve, adding maker 6539's report to the maker reports it lists and banner door 6546's beside banner door 6534's. Its not-carried sentence says 36, naming the two disclosure doors among them.

**E2's screen at the tip's code** (`e2_6551.py`, maker 6539's `e2.py` re-pointed to these four reports with a wider private-path count added; evidence `e2.txt`):

| report | sha256 (16) | carry.report: kind, agent, round | NEW | PRIOR | private-reference lines | wider private-path lines | guard | last line | placed |
|---|---|---|---|---|---|---|---|---|---|
| `M-LANDING-ENGINE-engine-r13-6539-report.md` | 14f9478e00651810 | maker, 6539, 13 | 0 | 4 | 0 | 0 | passes | other | lane |
| `DOOR-ENGINE-banner-r2-6546.md` | 0b918bb4406a1427 | door, 6546, 2 | 0 | 9 | 13 | 0 | passes | REFUSED | lane (see below) |
| `DOOR-ENGINE-disclosure-6533.md` | 6e0dcd22ee41e91f | door, 6533, None | 1 | 3 | 3 | 3 | passes | SAFE | not carried |
| `DOOR-ENGINE-disclosure-r2-6544.md` | 0f9ab46dfaaa0a5b | door, 6544, 2 | 1 | 5 | 5 | 2 | passes | SAFE | not carried |

Redactions were 0 for each. The screen's result lines, verbatim, in table order:
- `FAILING HITS: 4 | by class: {'PRIOR': 4} | T1 0 T2 4 | messages 0 |`
- `FAILING HITS: 9 | by class: {'PRIOR': 9} | T1 0 T2 9 | messages 0 |`
- `FAILING HITS: 4 | by class: {'NEW': 1, 'PRIOR': 3} | T1 0 T2 4 | messages 0 |`
- `FAILING HITS: 6 | by class: {'NEW': 1, 'PRIOR': 5} | T1 0 T2 6 | messages 0 |`

**Door 6546's placement is my judgment against the instrument's raw count, and root should check it.**
- Maker 6519's private-reference pattern counts 13 lines in 6546's report. I counted each alternative of the pattern (counts and context only; nothing copied here). All 13 lines match on the one word for a session scratch directory. In each, that word is a class label in the door's own table of held reports ("… file name 1") or in its advisory prose about that class. None is a path, a file or a directory.
- The wider pattern counts 0 lines: the home path, its dash form, the account name, the temporary roots, the worktrees and the codex directory. The door's own search of its report found no match.
- E2 holds a report for a NEW hit or a private reference. This report has neither, so it is in the lane.
- Holding it would have needed a reason it does not meet: "its bytes name a private working path" would be false.
- If root reads the class otherwise, the cure is to move that one row to not_carried with a new reason, which would need its own screen.

**How the engine reads each name** (`carry.report`, the kind, agent and round columns above):
- Each name reads as the role, agent and round intended.
- 6533's name carries no round, so it reads as round None. This is the first-read form, as with banner door 6534.
- The final maker's name reads as maker 6551 at round 14 (section 6).

**Coverage** (`counts_6551.py` against `<H>`'s record; evidence `counts.txt`):
- `lane 12 not_carried 39 named 52 dupes 0`
- `hand files 51 unnamed [] named not in hand ['exchange/session-2026-10-11-claude/M-LANDING-ENGINE-engine-r14-6551-report.md']`
- `lane rows 12 sha256 match 12 mismatched []`

The record holds 51 `*ENGINE*` files, and each is carried or named. The 52nd name is the final maker's path, which root saves after this commit.

## 3. The stand-in, `check` and `dry` (witness 3)

The stand-in was built by `standin_6551.sh`, maker 6539's script re-pointed to my scratch. It printed:
- `ee8940cd3325c34de404a5fb12d2a9a2f0f3b905	refs/heads/claude/landing-engine-5143`
- `7d9185acef112b0da5b3123350f9de6e9428066c	refs/heads/main`
- `clone HEAD 7d9185acef112b0da5b3123350f9de6e9428066c branch main porcelain-lines 0`

The hand copy `<S>/hand` is a `cp -p` of the 51 record files; its hash list equalled the originals' on 51 lines. To it I added a provisional final-maker file of 128 bytes: decision H's header, one empty line, one word.

Both commands ran through `eng_6551.py` with the head's code and committed manifest, `--tip` set to the head. Just before, the brief's oracle check printed `0`.

| command | verbatim result line | exit |
|---|---|---|
| check | `CHECK: every pre-merge refusal passed for LANDING-ENGINE on main at 7d9185ace; register entry 37 is next; nothing written` | 0 |
| dry | `PACKAGE 741b22ac2296bcfa — the texts are in <S>/out-trial; the signing door's report must quote this line.` | 0 |

The dry also printed:
- `exchange/CHECKER_CHANGES.md: main's file whole, then the unit's 16 lines over `35ce008d8` whole, no line dropped; a generated landing note numbers the entry`. This is the register's append-only rule against main.
- A code PR diff of 435,734 bytes against the 550,000-byte threshold (the CI door's cap is 800,000), and `The records lane: 12 reports in 1 part(s).`
- 115 banner lines and one blank.

The land message's doors sentence counts `5 door reports carried, of the 26 door reports on this unit, 2 ending REFUSED and 3 ending SAFE`. README-doors names 39 reports as not carried. This PACKAGE is a stand-in figure; root's real push, check and dry come after.

## 4. The rendered texts (witness 4)

`texts_6551.py`, worker 6509's screen in `--textfile` mode, one run per text (evidence `texts-trial.txt`):

| text | rows | NEW | private-reference lines | wider private-path lines | result line (verbatim, peak RSS and seconds cut) |
|---|---|---|---|---|---|
| land-msg.txt | 45 | 0 | 0 | 0 | `FAILING HITS: 13 \| by class: {'PRIOR': 13} \| T1 0 T2 13 \| messages 0` |
| banner.txt | 1 | 0 | 0 | 0 | `FAILING HITS: 7 \| by class: {'PRIOR': 7} \| T1 0 T2 7 \| messages 0` |
| banner-wrapped.txt | 115 | 0 | 0 | 0 | `FAILING HITS: 4 \| by class: {'PRIOR': 4} \| T1 0 T2 4 \| messages 0` |
| log-entry.txt | 3 | 0 | 0 | 0 | `FAILING HITS: 4 \| by class: {'PRIOR': 4} \| T1 0 T2 4 \| messages 0` |
| README-doors.md | 9 | 0 | 0 | 0 | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5 \| messages 0` |
| README-makers.md | 9 | 0 | 0 | 0 | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5 \| messages 0` |
| README-records-1-doors.md | 11 | 0 | 0 | 0 | `FAILING HITS: 4 \| by class: {'PRIOR': 4} \| T1 0 T2 4 \| messages 0` |
| README-records-1-makers.md | 15 | 0 | 0 | 0 | `FAILING HITS: 4 \| by class: {'PRIOR': 4} \| T1 0 T2 4 \| messages 0` |

The total line was `totals by class: {'PRIOR': 46} | NEW 0`. The catalogue sentence occurs once in each of land-msg.txt, banner.txt, banner-wrapped.txt and log-entry.txt, whitespace-joined, and a key phrase of the pre-round-13 sentence occurs 0 times (evidence `sentence-rendered.txt`). The land message now carries door 6546's opening line and its blocking heading, as it carries door 6534's. Both screen inside land-msg.txt's NEW 0.

## 5. The witnesses

**1. The diff, the register, the cites and the map.**
- `git diff --name-only e00b5d7ec ee8940cd3` printed exactly `exchange/CHECKER_CHANGES.md`, `tools/landing/CATALOGUE_MAP.md` and `tools/landing/manifests/landing-engine.toml`.
- `git diff -U0` of the register printed two hunks, `@@ -1182 +1182 @@` and `@@ -1184 +1184 @@`, both in the engine's own entry.
- The append-only witness (`c3_6551.py`, maker 6539's re-pointed from `26d0dc4bf` to `e00b5d7ec`; evidence `c3-head.txt`) printed:
  - `35ce008d8 prefix of H2: True`
  - `H2 addition: lines beginning '## ': 1 | U+00E2 count: 0`
  - `hunks (old, new): [('1182', '1182'), ('1184', '1184')] | all below 1170: True`
- The cites witness (`cites_6551.py`, maker 6539's `cites_6539.py` re-pointed; evidence `cites-head.txt`) was changed in three ways:
  - In MAKERS, maker 6539's span is bounded at `e00b5d7ec`, and the span after it is maker 6551's.
  - In RESTS_ON, the `:192` revert cite is added.
  - One check is added per door on `26d0dc4bf` and `e00b5d7ec`. Each reads the verdict from the door's REC save's last line and the judged commit from the save's first 20 lines. It requires the door's own clause in the entry to give both.

  It printed `RESULT: GREEN (0 failure(s))`, including these lines:
  - `OK    Doors: maker 6539 made 1 commit(s) after 2b2031935 at ee8940cd3…; the sentence names it`
  - `OK    Doors: maker 6551 made 1 commit(s) after 2b2031935 at ee8940cd3…; the sentence names it`
  - `OK    shas cited in the entry: 12, not an ancestor of ee8940cd3…: []`
  - one `OK    Doors: <door>'s REC save ends …` line for each of 6524, 6531, 6532, 6534, 6533, 6544 and 6546.
- The map scan (`scan_6551.py`, worker 6504's scan re-pointed: it also counts the witness split, checks it on the count line, and lists named rows whose test asserts no refusal; evidence `scan-head.txt`) printed `functions named: 89 missing: []`, `tests named: 88 missing: []`, `dispositions: implemented 116 · generated away 31 · dropped 1 — 148 rows`, `count line :11 holds the A-X counts: True`, `implemented 116: witness opens with the dash 42 | names a witness 74`, `named-witness rows whose named test asserts no refusal: []`, `count line :11 holds the split ('74 name a tampered-fixture witness and 42 name none'): True`, `H2 and H9 witness cells open with the dash: ['H2', 'H9']`, and exit 0.
- The red control of the same scan on the map before my edit is evidence `scan-before-map-edit.txt`. It printed `named-witness rows whose named test asserts no refusal: [('H9', 'test_a_migration_rekey_moves_the_units_file_to_the_next_free_number')]` and exited 1. H2's flaw is semantic, so that scan cannot see it; the sabotage above does.
- H2's and H9's sabotage lines are in section 2(a).

**2. Tests at the head.**

Each run used SPINE_TEST_WORKER=6551, PYTHONDONTWRITEBYTECODE=1 and PYTHONPATH set to `<T>`, one process at a time (`runtests_6551.sh`; log `tests-log.txt`). Before each run, the brief's oracle check printed `0`. The test-agent count before each was between 1 and 3.

| run | interpreter | `Ran N tests` | result | `grep -c -i skip` |
|---|---|---|---|---|
| `packages.spine.tests.test_landing_engine` (`run314.txt`) | Python 3.14.3 (macOS) | `Ran 94 tests in 89.973s` | `OK` | 0 |
| the same, in a 3.12 venv (`--without-pip`, its `bin` first on PATH; `run312.txt`) | Python 3.12.14 | `Ran 94 tests in 90.944s` | `OK` | 0 |
| the same under Linux, in the image the brief names, in my container `spine-scratch-pg-6551`, `--rm`, `<T>` mounted read-only (`runlinux.txt`) | Python 3.12.15 | `Ran 94 tests in 239.019s` | `OK` | 0 |
| the five tests that read the committed manifests, by name, `-v` (`realmanifest-tests.txt`) | Python 3.14.3 | `Ran 5 tests in 3.050s` | `OK`, 5 lines ending ` ok` | 0 |
| `packages.spine.tests.test_archmap` (`test_archmap.txt`) | Python 3.14.3 | `Ran 13 tests in 5.451s` | `OK` | 0 |

The five named tests:
- the reversal scopes test;
- the reversal change-classes test;
- the own-manifest-and-register-entry test;
- the network-reads test;
- the control-character title test.

The brief's three are among them. The Linux image printed its platform warning (an amd64 image on an arm64 host), so that run was emulated. After the runs, the log printed `after: porcelain-lines 0 my-containers 0`: `<T>` was untouched and none of my containers was left. The register's append-only rule against main is the dry's line in section 3.

**3. `check` and `dry`:** section 3.

**4. The rendered texts:** section 4.

**5. This report:** section 6.

**6. The commit message** (`<W>/6551/prepared/commit-message.txt`, 21 lines, sha256 `a1793a78a1c0a171`) is in my own words and quotes no ruling. A Python compare found it byte-equal to the head's stored message, and its last two lines are the brief's two trailers. The commit header holds only the keys tree, parent, author and committer.

Screened at the head (evidence `screen-commit-message-head.txt`), it gave `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0`, with 0 private-reference lines and 0 wider private-path lines. Before the commit, the same screen (evidence `screen-precommit.txt`) gave these results, each with 0 private-reference lines and 0 wider private-path lines:
- the manifest whole: `FAILING HITS: 9 | by class: {'PRIOR': 9} | T1 0 T2 9 | messages 0`;
- the manifest's 12 added lines: `FAILING HITS: 1 | by class: {'PRIOR': 1} | T1 0 T2 1 | messages 0`;
- the register's 2 added lines: `FAILING HITS: 2 | by class: {'PRIOR': 2} | T1 0 T2 2 | messages 0`;
- the map's 3 added lines: `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0`.

## 6. This report, screened, and its saved form (witness 5)

Measured on these final bytes by `selfscreen_6551.py` (maker 6539's script, re-pointed), with the screen at the head and `carry` from the tip's code. The code is the same at the head, which changes none:
- The report: `FAILING HITS: 5 | by class: {'PRIOR': 5} | T1 0 T2 5 | messages 0`, with 0 private-reference lines and 0 wider private-path lines.
- Its saved form: decision H's header with role maker and N 6551, one empty line, then these bytes. It gave the same result line, again with 0 private-reference lines and 0 wider private-path lines.
- `carry.guard` on the saved form against the stand-in clone gave `guard: passes`, with substitutions 0. `carry.report` reads the saved form as maker, 6551, round 14, with the last line `COMPLETE`.

This report's own digest is not written here, because writing it would change it. The index beside it gives the digest.

## 7. What the brief asked that I did not do, and what I could not establish

- I did not push, open a pull request or land. Root pushes after its own verification.
- I cured none of door 6546's advisories or door 6534's. The package docstring's over-statement is code and stays with the follow-up unit.
- Not established: that each of the 72 other named witnesses refuses on its own row's check (section 2(a)).
- Door 6546's placement in the lane is my reading of E2 against the raw private-reference count (section 2(c)). Root may read it otherwise.
- The dry's PACKAGE is a stand-in figure with a provisional final-maker file. Root's dry, with the saved report, will print its own.
- No words addressed to members arose.

## 8. Slips

- Twice I put a `cd` at the head of a command chain: once to hash four record files at the start (read-only), and once to launch the sabotage script (all of its paths are absolute). No later command depended on either.
- One count command piped into `tee`, which hid its exit status. Its output was whole, and later runs redirect to a file.
- In one command, zsh read `$HD:t…` as a modifier, and a `git show` of the map at the head failed. Nothing used its empty output; the scan ran on `<T>`, whose porcelain was empty at the head.
- One `echo` of a row of equals signs failed under zsh's equals expansion. Nothing depended on it.
- The cites witness the brief names reads, unchanged from its earlier copies, the final lines of eleven older door reports and the presence of two others, all kept in campaign report folders my brief does not admit. I left those reads as they were; my added checks read only the REC saves.
- The stand-in clone, as in the earlier makers' form, is a full checkout of main in my scratch, walled paths included on disk. I opened none of them. My sabotage clone left them out.

COMPLETE
