*Saved verbatim from the report of maker 6566 on the landing engine; nothing below this line is added or removed.*

#6566 MAKER — landing engine, round 15: the CI records door's B1 struck and its five advisories cured, in words and docstrings only

Status: **COMPLETE**. Every cure is made and every witness holds, after root's ruling on my two residuals (section 8). Worker 6566, maker (Opus 5.5), under root 6319. I checked the brief's sha256 before reading it, and it matched. The start file records 2026-10-27T16:56:46Z; this report was first written from 17:45Z and updated from 17:56Z, after root's ruling. Every time here was read from the system clock.

Notation, so that no private path appears: `<H>` is the hand's checkout (I read only its git objects and its record files, REC); `<T>` is the branch's worktree `engine-cure-6504`; `<S>` is my scratch directory; `<W>` is the campaign's reports root. I did not open root's ceremony folder.

## 1. The branch head and its one commit

- Tip built on: `ee8940cd3325c34de404a5fb12d2a9a2f0f3b905`. At the start, `git -C <T> rev-parse HEAD` printed that sha, `git -C <T> branch --show-current` printed `claude/landing-engine-cure-6504`, and `git -C <T> status --porcelain | wc -l` printed `0`. `git -C <T> ls-remote origin claude/landing-engine-5143 main` printed `ee8940cd3325c34de404a5fb12d2a9a2f0f3b905	refs/heads/claude/landing-engine-5143` and `7d9185acef112b0da5b3123350f9de6e9428066c	refs/heads/main`.
- Head: `c03dbb02a7707e48b633824ca0d12629c35be9cc`, tree `df9bf40fce48cb5e6f7af5827b38921f4788dded`, parent `ee8940cd3`. `git -C <T> rev-list --count ee8940cd3..HEAD` printed `1`. After the commit, the porcelain count was `0`.
- Nothing was pushed. The revert is `git revert c03dbb02a7707e48b633824ca0d12629c35be9cc`.
- Disclosed: I first committed this tree as `30ccc20c638156440d183c8ae2f55a93e11fb01c`. Its message carried one window the screen classed T1 BRANCH-MESSAGE (message line 3, 26 characters). Before any push, I re-made the commit with `git commit --amend`: the same tree and parent, and that line re-worded. That made `14fab736e55854a660a955f029f87d4c10ca11b6`. After root extended my scope to the test module's comments and docstrings, I amended that commit once more. The amend added the test module's comment, one clause of the register's Doors paragraph and two lines of the message, and made the head above. Neither `30ccc20c6` nor `14fab736e` was pushed; both are unreferenced local objects.

## 2. The change: six files, words only

`git diff --numstat ee8940cd3 c03dbb02a` printed:
- `4	4	exchange/CHECKER_CHANGES.md`
- `1	1	packages/spine/tests/test_landing_engine.py`
- `1	1	tools/landing/CATALOGUE_MAP.md`
- `13	11	tools/landing/__init__.py`
- `1	1	tools/landing/gate.py`
- `34	14	tools/landing/manifests/landing-engine.toml`

| file at the head | lines | bytes | sha256 (16) | git blob (16) |
|---|---|---|---|---|
| `exchange/CHECKER_CHANGES.md` | 1184 | 305752 | ee6eb96c82560653 | 09de216ff2f335cf |
| `packages/spine/tests/test_landing_engine.py` | 1859 | 132974 | 746ea9c294f18459 | e1164c7f4bf3a706 |
| `tools/landing/CATALOGUE_MAP.md` | 279 | 46571 | 2a5987c744767074 | d979d93df9f9d8dc |
| `tools/landing/__init__.py` | 193 | 8254 | 88ce22adee3049d2 | b4d7ef7b86247b97 |
| `tools/landing/gate.py` | 184 | 10538 | 17f86e1d53b19563 | cd4af3126cd32771 |
| `tools/landing/manifests/landing-engine.toml` | 232 | 21210 | a12cb155283be166 | 7fa2fce59425ab32 |

The three `.py` files change only in a docstring (`__init__.py`) and one comment each (`gate.py:44` and the test module's `:1303`): witness 2 below. No test logic and no other file changed. Every changed sentence, with its line at the head and its old and new length in characters, is in `<W>/6566/evidence/sentences.tsv` (65 rows, made by `sentences_6566.py`). The main ones:

| where (head) | old | new | what changed |
|---|---|---|---|
| register `:1174` (What it replaces) | 151 | 206 | the docstring quote follows the docstring's new words (A1) |
| register `:1176`, the commands sentence | 169 | 292 | argparse's usage refusal named beside the engine's own (A2) |
| register `:1176`, the gate sentence | 410 | 478 | the struck citation replaced by ruling 284's line (B1) |
| register `:1182`, door 6405's sentence | 218 | 270 | verdict and why held, no ground (A4) |
| register `:1182`, precheck 6419's sentence | 254 | 222 | verdict and why held, no ground (A4) |
| register `:1182`, maker 6470's sentence | 105 | 114 | no held report's finding id |
| register `:1182`, maker 6481's sentence | 272 | 292 | no held report's finding id |
| register `:1182`, maker 6551's sentence | 503 | 521 | bounded at `ee8940cd3` |
| register `:1182`, four new sentences | - | 89, 299, 1042, 350 | door 6557; CI's records door on #343; maker 6566; why the held reports are held |
| register `:1184` (Reversal) | 361 | 361 | the cite follows the `revert` line, `:192` to `:212` |
| map `:236`, the load-hold row's where cell | 248 | 265 | the struck citation replaced by ruling 284 (B1) |
| `gate.py:44`, the hold comment | 91 | 121 | the same (B1) |
| test module `:1303`, the comment on the no-load test | 92 | 122 | the same (B1; root's extension of the scope) |
| `__init__.py:4-10`, the docstring's opening | 8 lines | 8 lines | "each check … except those its catalogue map marks generated away or dropped" (A1) |
| `__init__.py:18-23`, the refusal paragraph | 4 lines | 6 lines | argparse's usage refusal named; the map's rows said truly (A2) |
| manifest `:194`, `what_it_is` line 1 | 519 | 574 | the quote follows the docstring (A1) |
| manifest `:195`, `what_it_is` line 2 | 111 | 211 | argparse's usage refusal named (A2) |
| manifest `:204`, `what_does_not_change` | 58 | 143 | the sentence says the suite gains the unit's test module (A5) |
| manifest `:153`, the 6405 row's `why` | 268 (row) | 188 (row) | the characterization of the report removed (A4) |
| manifest `:24-25`, header comment | 2 lines | 2 lines | "an incomplete bypass door" became "a bypass door's report held beside them" (A4's class) |
| manifest `:29`, header comment | 113 | 100 | the refresh note's date dropped (B1's sweep of the date) |

### (a) B1: the citation struck

- The register entry's What-it-checks paragraph, the map's load-hold row, the hold comment in `gate.py` and the comment on its test (`test_landing_engine.py:1303`, by root's extension of the scope) no longer cite a founder ruling that the base does not carry. Each now gives the reason from main's own record: the windows' load hold rested on ruling 284, whose line on main (`exchange/RULINGS_2026-10-14.md:23`) rules session pacing and names no load ceiling, so the engine does not carry that hold. The register sentence cites that line, and the cites witness checks it on main.
- The sweep for the date also found the manifest's refresh note, `Refreshed by maker 6328 (<that date>)`. It cites no ruling, but witness 4 counts every line, so the date was dropped.
- No ruling is quoted, and no ruling not on main is cited anywhere in the six files.

### (b) A3: the population and the law list

Witness 3 (`<W>/6566/evidence/rulings.tsv`; made by `census_6566.py` then `classify_6566.py`; result in `rulings-check.txt`):
- **Definition.** A mention is a match of `\brulings?[\s-]+` followed by numbers joined by commas, "and" or "or", in any case. The files searched are `tools/landing/*.py`, `CATALOGUE_MAP.md`, the engine's register entry (from its heading to the file's end) and, beyond the brief's list, `landing-engine.toml` and (after root's extension of the scope) the test module.
- **Counts.** At the tip there were 93 mentions; at the head there are 98, of 14 distinct ruling numbers. The census prints 15 distinct numbers because it also catches "RULINGS-2", a landed unit's name, which is not a ruling. Root counted 16. I re-measured 14 and could not reproduce 16; the difference may be in what was counted, for example rules 36 and 38, which are standing-authority rules, not rulings.
- **Classes.** In the brief's files and the manifest, 80 mentions are L, 17 are O, and 1 is not a ruling.
- **The test module.** It holds 54 more mentions, so the table now has 152 rows. The census prints 21 distinct numbers there: the fixture's own rulings 300, 262 and 265 and the deliberately absent 997–999 are test data, not law. I classed each mention by the Python token that holds it (`tokenize`):
  - 10 comments or docstrings naming an L ruling the test witnesses: L;
  - 1 comment naming ruling 284, the struck comment's replacement: O;
  - 43 string literals, fixture or expected text the test feeds or checks: O.

| ruling | class | why (the engine's terms) |
|---|---|---|
| 278, 279, 286, 287, 290 | L | the engine, its two lanes, the register number it generates, the account's home path replaced at carry, and the records split |
| 282 | L | the dependency order the engine reads from `[deps]` and checks (the door's named case) |
| 241 | L | the engine refuses a typed quotation of a ruling and names rulings by reference (the door's named case) |
| 13 | L | the three landing conditions the gate reads and the Landing-Basis states |
| 123 | L | see the note below |
| 284 | O | what the windows' load hold rested on; the engine does not carry it |
| 288 | O | a refusal string (code) says this ruling names the rule the hand keeps for a quiet host; the hold is built to that hand rule |
| 28 | O | a printed line on how the hand merges after the gate; the engine merges nothing |
| 64, 89 | O | rulings the engine checks other units' manifests against |
| one 241 mention (manifest `:17`) | O | it names the screen the hand ran to place the lane |
| one mention each of 278, 279, 282 (`write.py:65`) | O | an example string in a comment on the banner wrap |

The O mentions do not present their rulings as law the unit is built to, so I re-worded none of them. 288's string and 28's line are code, and rule R1e keeps them as they are.

**Result.** Each of the nine L numbers is in `[unit].rulings`, which now reads `278 279 282 286 287 290 241 123 13`. Each has one `[[basis.cites]]` row whose line on main at `7d9185ace` is that ruling's heading, as the engine's own reader finds it (`manifest.rulings_at`). I added three rows:
- 282 at `RULINGS_2026-10-14.md:19`;
- 241 at `RULINGS_2026-10-11.md:29`;
- 13 at `RULINGS_2026-09-12.md:262`.

Each row's `what` is in the engine's words. For 13 I reused the engine's own gloss.

**123 is my judgment, and root should check it.** The engine's generated numbers sentence (`texts.py:79`, code) states this unit against ruling 123's bound files. The engine also puts every ruling its texts name into the law list (`texts.law_list` and the refusal at `texts.py:590`). So 123 stands in the list under the sentence "The law the unit is built to" whatever the manifest says. I class it L in this sense: the unit is built to leave that contract's bound files untouched, which the existing cite already says. If root reads 123 as O, that generated sentence cannot be made true of 123 without a code change, which rule R1e forbids here.

### (c) A5

`what_does_not_change` now opens: no product code, no migration and no existing checker of the suite; the suite gains one test module, the unit's own, and no other test changes. The CI door counted the unit's paths: 15 added under `tools/landing/`, the test module, and two modified files (the map and the register). So no other test changes. The own-manifest test still finds the three paths it requires in the field.

### (d) A1

The package docstring (lines 3–10) now says the engine performs each check of the eight bespoke windows except those its catalogue map marks generated away or dropped. The map at the head counts 116 implemented, 31 generated away and 1 dropped, 148 rows (scan). The manifest's quotation and the register's What-it-replaces sentence follow the new words. The cite stays `__init__.py:4`, and that line holds the quoted words (cites witness). The docstring's map paragraph now says what the map gives: a function that performs each check, a test that makes it refuse where one exists, and the reason for a check generated away or dropped.

### (e) A2

In the docstring, the manifest's `what_it_is` and the register entry, each refusal the engine makes is one line opening `REFUSE: `. A command line that argparse cannot parse is refused by argparse's own usage message (on stderr, exit 2; the register and the docstring say so). `main` is the only place the engine exits non-zero: `grep` found `return 1` twice in `__main__.py`, both printing `REFUSE: `.

### (f) A4

- The Doors paragraph no longer retells door 6405's or precheck 6419's grounds. Each sentence gives the report's verdict and why it is held:
  - 6405: beside the two prechecks' reports held for person data, while the founder weighs all three;
  - 6419: its bytes fail the guard on person data.
- The paragraph no longer names a held report's finding id: it now says "door 6455's report" and "precheck 6476's report".
- A closing sentence names the five saved door reports the records lane holds (6531, 6532, 6534, 6546, 6557). It says every other saved door report the paragraph names is held, with its reason in the landing message's list of reports not carried. For those reports the reason is a private working path, words the screen classes as new, or both. I checked this against the manifest's rows.
- The manifest's `why` for 6405 is now "a bypass door's report, held beside the two person-data prechecks while the founder weighs all three".
- The header comment's "an incomplete bypass door" became "a bypass door's report held beside them".

### (g) The CI records door

New sentences in the Doors paragraph:
- Banner door 6557 judged the dry run's package at `ee8940cd3`, and its report ends `SAFE`.
- CI's records door then judged pull request #343, the landing commit the gate built from `ee8940cd3`, and refused it. Its review is kept on that pull request and in the campaign's working folder, not among this unit's saved reports, so neither lane holds it, and the pull request was closed unmerged.
- The commits after `ee8940cd3` are maker 6566's answer.

These sentences quote nothing from the review and name no sha outside the branch's history: `83cb37776` is not cited.

### (h) The records

- `final_maker = { path = "exchange/session-2026-10-11-claude/M-LANDING-ENGINE-engine-r15-6566-report.md", sha256 = "at-dry" }`, and the header comment names maker 6566's round-15 report.
- Placed by E2 and E2-P (`e2_6566.py`, maker 6551's script re-pointed; E2-P's class added: wider private paths, walled paths and iCloud paths; the PRIV count kept for information only; evidence `e2.txt`):

| report | sha256 (16) | carry.report: kind, agent, round | NEW | PRIOR | PRIV lines (information) | wider private-path lines | walled | iCloud | guard | last line | placed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `M-LANDING-ENGINE-engine-r14-6551-report.md` | fcda641d52d76b68 | maker, 6551, 14 | 0 | 5 | 0 | 0 | 0 | 0 | passes | other | lane |
| `DOOR-ENGINE-banner-r3-6557.md` | fb7d3c9274f7e470 | door, 6557, 3 | 0 | 5 | 1 | 0 | 0 | 0 | passes | SAFE | lane |

  The result line was the same for both: `FAILING HITS: 5 | by class: {'PRIOR': 5} | T1 0 T2 5 | messages 0 |`. Redactions were 0 for each. Door 6557's one PRIV line is the bare file name of a final report, not preceded by any path. E2-P says a bare relative file name is not a private reference. Each `shasum -a 256` in `<H>` equalled its pin; for 6557 that is the brief's pin.
- Both new lane rows are pinned by full sha256 with no last-line pin. The header comment now says fourteen, adding maker 6551's report and banner door 6557's.
- Coverage (`counts_6566.py`; evidence `counts.txt`):
  - `lane 14 not_carried 39 named 54 dupes 0`
  - `hand files 53 unnamed [] named not in hand ['exchange/session-2026-10-11-claude/M-LANDING-ENGINE-engine-r15-6566-report.md']`
  - `lane rows 14 sha256 match 14 mismatched []`

  REC holds 53 `*ENGINE*` files, and each is carried or named. The 54th name is this report's saved path, which root writes after this commit.

## 3. The witnesses

**1. The diff, the register, the cites and the map.**
- `git diff --name-only ee8940cd3 c03dbb02a` printed exactly the six files of section 2 (evidence `diff-names.txt`): the five of scope (i) and the test module, whose comments and docstrings root's ruling added to it.
- `git diff -U0` of the register printed four hunks, `@@ -1174 +1174 @@`, `@@ -1176 +1176 @@`, `@@ -1182 +1182 @@` and `@@ -1184 +1184 @@`, all inside the engine's entry (heading `:1170`).
- The append-only witness (`c3_6566.py`, maker 6551's re-pointed to `ee8940cd3`; evidence `c3-head.txt`) printed:
  - `35ce008d8 prefix of H2: True`
  - `H2 addition: lines beginning '## ': 1 | U+00E2 count: 0`
  - `hunks (old, new): [('1174', '1174'), ('1176', '1176'), ('1182', '1182'), ('1184', '1184')] | all below 1170: True`
- The cites witness (`cites_6566.py`; evidence `cites-head.txt`) printed `RESULT: GREEN (0 failure(s))`. Maker 6551's copy was re-pointed in these ways:
  - maker 6551's span ends at `ee8940cd3`, and maker 6566's follows it;
  - RESTS_ON follows `__init__.py:4`, `landing-engine.toml:212` and `RULINGS_2026-10-14.md:23`;
  - every read of a door's last line now reads the door's REC save instead of the campaign folders my brief does not admit;
  - door 6557 is added to the REC checks;
  - four checks are added: the struck date and phrases below the heading (`0`), the 6405 and 6419 sentences (why held: True; retold-ground markers: 0 each), held finding ids (`0`) and the #343 sentences (True).

  Lines it printed include `OK    Doors: maker 6566 made 1 commit(s) after 2b2031935 at c03dbb02a…; the sentence names it` and `OK    shas cited in the entry: 13, not an ancestor of c03dbb02a…: []`.
- The map scan (`scan_6566.py`, an unchanged copy of 6551's; evidence `scan-head.txt`) printed:
  - `functions named: 89 missing: []`
  - `tests named: 88 missing: []`
  - `dispositions: implemented 116 · generated away 31 · dropped 1 — 148 rows`
  - `count line :11 holds the A-X counts: True`
  - `named-witness rows whose named test asserts no refusal: []`
  - exit 0

**2. The AST witness** (`ast_6566.py`; evidence `ast-run.txt`). For each `.py` file that differs, the script parses `ee8940cd3`'s version and mine, removes each module, class and function docstring, and compares `ast.dump`.
- Red: on a planted commit `4553d901c` that changes one token in the test module (one float of the patched load average at `:1304`, one line), it printed `DIFFERENT	packages/spine/tests/test_landing_engine.py` and `changed .py files 3 | DIFFERENT 1`, exit 1. An earlier plant on the first commit's tree (`ce7f4a9d8`, one token in `gate.py`; evidence `ast-planted.txt`) was red in the same way (`DIFFERENT	tools/landing/gate.py`).
- Green at the head `c03dbb02a`: it printed `EQUAL	packages/spine/tests/test_landing_engine.py`, `EQUAL	tools/landing/__init__.py`, `EQUAL	tools/landing/gate.py` and `changed .py files 3 | DIFFERENT 0`, exit 0.
- The planted commit was made through a separate index file. It moved no ref and touched neither `<T>` nor its index.

**3. The population table:** section 2(b). `classify_6566.py` printed:
- one `OK` line per L number;
- `OK   the dry's law list [13, 123, 241, 278, 279, 282, 286, 287, 290] equals the L set [13, 123, 241, 278, 279, 282, 286, 287, 290]: True; [unit].rulings equals it: True`;
- `RESULT: GREEN (0 failure(s))`.

**4. The date and the phrases** (evidence `witness4.txt`):
- `git grep` at the head over `tools/landing/` and the test module, for the date and for "not yet on main" or "does not yet hold", gave `lines: 0`.
- Over the engine's entry, the same grep gave `lines: 1`: the entry's own heading, `## 38 (provisional; …) · <that date> — the landing engine: …`. That date is the day maker 6336 appended the entry (commit `bf7107306`), not a citation. The own-manifest test requires a date in that heading.
- Below the heading (lines 1171–1184) the same grep gave `0`, and the two phrases alone gave `0` over the entry.
- Root has ruled that this heading's date is the entry's own date, not a ruling citation, that it stays, and that witness 4 is met in substance.

**5. Tests at the head** (`runtests_6566.sh`, maker 6551's driver re-pointed; log `tests-log.txt`). Each run used SPINE_TEST_WORKER=6566 and PYTHONDONTWRITEBYTECODE=1, each run alone and in turn. Before each run the brief's oracle check printed `0`, and the test-agent count was 2. The driver logged the head as `30ccc20c6`. The commit was later re-made twice (section 1). The final amend changed the test module in one comment only, and the AST witness shows it EQUAL with docstrings stripped (comments never reach the AST). So the 3.12 and Linux rows below ran on code identical to the head's.

After that final amend I ran the module once more at the head under macOS 3.14 (evidence `run314-after-amend.txt`). Before the run the oracle check printed `0` and the test-agent count was 3. The run printed `Ran 94 tests in 110.189s` and `OK`, exit 0. It was no Linux run, so the gate marker needed no check; none was made after the amend.

| run | interpreter | `Ran N tests` | result | `grep -c -i skip` |
|---|---|---|---|---|
| the engine's module (`run314.txt`) | Python 3.14.3 (macOS) | `Ran 94 tests in 101.157s` | `OK` | 0 |
| the same in a 3.12 venv (`run312.txt`) | Python 3.12.14 | `Ran 94 tests in 96.300s` | `OK` | 0 |
| the same under Linux, in the brief's local Linux image (its tag `u2404-py31215`), my container `spine-scratch-pg-6566`, `--rm`, `<T>` read-only (`runlinux.txt`) | Python 3.12.15 | `Ran 94 tests in 268.136s` | `OK` | 0 |
| the five tests that load the committed manifests, by name, `-v` (`realmanifest-tests.txt`) | Python 3.14.3 | `Ran 5 tests in 3.381s` | `OK`, 5 lines ending ` ok` | 0 |
| `packages.spine.tests.test_archmap` (`test_archmap.txt`) | Python 3.14.3 | `Ran 13 tests in 5.520s` | `OK` | 0 |

- Before the Linux run the log printed `GATE-ACTIVE present before the Linux run: no`, so there was no wait.
- The Linux image printed its platform warning (amd64 on an arm64 host), so that run was emulated.
- Afterwards the log printed `after: porcelain-lines 0 my-containers 0`.
- The register's append-only rule against main is the dry's line in witness 6.

**6. `check` and `dry` against a stand-in origin** (`standin_6566.sh` and `eng_6566.py`, maker 6551's re-pointed). The stand-in printed `c03dbb02a7707e48b633824ca0d12629c35be9cc	refs/heads/claude/landing-engine-5143`, `7d9185acef112b0da5b3123350f9de6e9428066c	refs/heads/main` and `clone HEAD 7d9185acef112b0da5b3123350f9de6e9428066c branch main porcelain-lines 0`. The hand copy `<S>/hand` is a `cp -p` of REC's 53 files (its hash list equalled the originals' on 53 lines) plus a provisional final-maker file: decision H's header, one empty line and one word.

| command | verbatim result line | exit |
|---|---|---|
| check | `CHECK: every pre-merge refusal passed for LANDING-ENGINE on main at 7d9185ace; register entry 37 is next; nothing written` | 0 |
| dry | `PACKAGE 9a7becd4d885a89e — the texts are in <S>/out-head; the signing door's report must quote this line.` | 0 |

The dry also printed:
- `exchange/CHECKER_CHANGES.md: main's file whole, then the unit's 16 lines over `35ce008d8` whole, no line dropped; a generated landing note numbers the entry`;
- a code PR diff of 439,566 bytes against the 550,000-byte threshold;
- `The records lane: 14 reports in 1 part(s).`

Its landing message counts `6 door reports carried, of the 27 door reports on this unit, 2 ending REFUSED and 4 ending SAFE`. The PACKAGE is a stand-in figure; root's real check and dry come after.

As a baseline, a dry at `ee8940cd3` with REC's 52 earlier files printed `PACKAGE d7645e8577d6c90c`, the package door 6557 signed. So the stand-in reproduces root's figure.

The rendered texts (`texts_6566.py`, worker 6509's screen in `--textfile` mode; evidence `texts-head.txt`):

| text | rows | NEW | private-reference lines | wider private-path lines | result line |
|---|---|---|---|---|---|
| land-msg.txt | 48 | 0 | 0 | 0 | `FAILING HITS: 13 \| by class: {'PRIOR': 13} \| T1 0 T2 13 \| messages 0` |
| banner.txt | 1 | 0 | 0 | 0 | `FAILING HITS: 7 \| by class: {'PRIOR': 7} \| T1 0 T2 7 \| messages 0` |
| banner-wrapped.txt | 119 | 0 | 0 | 0 | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5 \| messages 0` |
| log-entry.txt | 3 | 0 | 0 | 0 | `FAILING HITS: 4 \| by class: {'PRIOR': 4} \| T1 0 T2 4 \| messages 0` |
| README-doors.md | 9 | 0 | 0 | 0 | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5 \| messages 0` |
| README-makers.md | 9 | 0 | 0 | 0 | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5 \| messages 0` |
| README-records-1-doors.md | 12 | 0 | 0 | 0 | `FAILING HITS: 4 \| by class: {'PRIOR': 4} \| T1 0 T2 4 \| messages 0` |
| README-records-1-makers.md | 16 | 0 | 0 | 0 | `FAILING HITS: 4 \| by class: {'PRIOR': 4} \| T1 0 T2 4 \| messages 0` |

The total line was `totals by class: {'PRIOR': 47} | NEW 0`.

**7. This report:** section 6.

**8. The commit message** (`<W>/6566/prepared/commit-message.txt`; 30 lines; sha256 `c66cb921306debe4`). It is in my own words and quotes no ruling. A byte compare with the head's stored message printed `message byte-equal to prepared: True`. The header keys are `author`, `committer`, `parent` and `tree`, and the last two lines are the brief's two trailers. The screen results:
- Before the commit, in file mode: `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0`, with 0 private-reference lines and 0 wider private-path lines.
- At the head, the ruling-241 screen over `ee8940cd3..c03dbb02a` (the diff and the message): `FAILING HITS: 8 | by class: {'PRIOR': 8} | T1 0 T2 8 | messages 1`, and `lines classed BRANCH-MESSAGE or NEW: 0`.
- The same screen over the added lines before the commit gave PRIOR 8 and NEW 0. The manifest whole gave PRIOR 10 and NEW 0.

## 4. Each lane and not_carried change, with its screen counts

- **Into the lane:**
  - maker 6551's round-14 report: NEW 0, PRIOR 5, private-reference 0, wider 0, guard passes;
  - banner door 6557's round-3 report: NEW 0, PRIOR 5, PRIV 1 (a bare file name), wider 0, guard passes.
- **not_carried:** no row added or removed. One `why` changed (door 6405), and its rendered context screens inside land-msg.txt's NEW 0.

## 5. Screens I used to find and fix new windows

These are locations and lengths only. I wrote `locate_6566.py`, which prints offsets, never text.
- In the first trial, the register's Doors line had one NEW window of 27 characters. It sat in the clause I had written for door 6405. I re-worded the clause's ending, and the next trial screened NEW 0.
- In the first head, the commit message had one T1 window of 26 characters, in line 3. I re-worded the line and re-made the commit (section 1).
- After the final amend, the message in file mode and the head's range screen both gave NEW 0, with no BRANCH-MESSAGE line.

## 6. This report, screened, and its saved form (witness 7)

Measured on these final bytes by `selfscreen_6566.py`. This is maker 6551's script, re-pointed to this report and to the head's code in `<T>`, imported with bytecode writing off. The results are in `<W>/6566/evidence/selfscreen.txt` and in COMPLETION.json:
- This report: `FAILING HITS: 8 | by class: {'PRIOR': 8} | T1 0 T2 8 | messages 0`, with 0 private-reference lines and 0 wider private-path lines.
- Its saved form (decision H's header with role maker and N 6566, one empty line, then these bytes): the same result line, again with 0 and 0.
- `carry.guard` on the saved form against the stand-in clone, at the head's code: `guard: passes`, with substitutions 0. `carry.report` reads the saved form as maker, 6566, round 15, with the last line `COMPLETE`.

Before these bytes, the first draft screened NEW 4. I located the four windows by word position (`wordwin_6566.py`, which prints no span) and re-worded each. This report's own digest is not written here, because writing it would change it; the index beside it gives the digest.

## 7. Scripts and evidence

The scripts are in `<W>/6566/scripts/`:
- my own: `ast_6566.py`, `census_6566.py`, `classify_6566.py`, `onmain_6566.py`, `locate_6566.py`, `wordwin_6566.py` and `sentences_6566.py`;
- maker 6551's, re-pointed, each saying so in its first line: `cites`, `c3`, `scan`, `e2`, `counts`, `eng`, `standin`, `texts`, `screen_files`, `selfscreen`, `runtests`, `index` and `completion`.

The evidence is in `<W>/6566/evidence/`.

## 8. What the brief asked that I did not do, and what I could not establish

- My first hand-back named two residuals, and root ruled on both:
  - **The entry's heading date** is the entry's own date, not a citation. It stays, and witness 4 is met in substance (witness 4).
  - **The test module's comment at `:1303`** is in B1's population. Root extended scope (i), under R1e, to the comments and docstrings of the test module. I struck the citation there in the same way, giving ruling 284's reason. The AST witness shows the test module EQUAL, and the module ran green at the head. The register's maker-6566 sentence and the commit message now name that comment too.
- I did not push, open a pull request or land.
- I classed ruling 123 as L by judgment (section 2(b)), and root should check it.
- I could not reproduce root's count of 16 distinct rulings; I measured 14 (section 2(b)).
- Disclosure door 6556, which DECISIONS names as charged on an earlier delta, is not in the Doors paragraph. Its report is not in REC and not among my admitted sources, so I could not establish its verdict.
- Three code comments cite "root's rule of 2026-10-26" (`checks.py:253`, `checks.py:275`, `manifest.py:120`), and `texts.py:253` does the same. That is root's rule, not a founder ruling, so I left the comments. A later door could read them as B1's shape.
- The dry's PACKAGE is a stand-in figure with a provisional final-maker file.
- No words addressed to members arose.

## 9. Slips

- Twice a command chain held a `cd`: once in a subshell to hash the record files (read-only), and once to edit `e2_6566.py`. Every path in both was absolute, and no later command depended on either.
- In zsh, `$M:exchange/…` was read as the `:e` modifier, and a read of the rulings' heading lines failed. I re-ran it with braces. Nothing used the failed output.
- My E2 run and my classifier imported `tools.landing` from `<T>` under `python3 -I`, which ignores PYTHONDONTWRITEBYTECODE. They wrote `tools/landing/__pycache__/__init__.cpython-314.pyc` into `<T>`. The file is git-ignored, so the porcelain stayed at 0. I removed that directory after the Linux run. The self-screen sets bytecode writing off before it imports.
- When I first copied the test driver, my sed replaced part of its header comment. I restored the comment before running the driver.
- The macOS run after the amend was launched as `nohup env … sh -c "cd <S> && python3 … unittest …" &`, a `cd` inside the run's own shell, as maker 6551's driver does. The paths were absolute.
- My first plant for the AST witness after the amend changed the same float on two lines, not one. I discarded it and planted again on one line (`4553d901c`), and the witness shows that plant.
- The stand-in clone, as in the earlier makers' form, is a full checkout of main in my scratch, walled paths included on disk. I opened none of them.

COMPLETE
