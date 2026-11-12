*Saved verbatim from the report of maker 8180 on RULINGS-RECORD-A43; nothing below this line is added or removed.*

#8180 — MAKER, ROUND 3 (a record finish): a43-record-renumbered. The [records] table of the manifest finished in one commit on NEW

**Status: COMPLETE, READY at HEAD2 `62e3edd8082fb8577899ecfd1923ac72458f5fe1` on `claude/rulings-record-a43-recut-8178` in my clone; nothing pushed.** One commit on NEW changes only the manifest's `[records]` table: I am its final maker, 8178's report is a `lane` maker row, 7112's withheld form stays `not_carried` with its reason kept. The final pair over my real save runs after this file's last byte; its lines are in COMPLETION.json and ev/final-dries.txt, and if either of its four runs does not exit 0 this status does not stand.

Names: W the campaign folder; P = `libration-worktrees/rulings-a43-finish-8180`; C = P/clone; S = P/s (scratch: worktrees `m2-wt` at M2, `nw-wt` at NEW, the engine archive `eng-M2`, the stand-in hand `hand`). M = `645ff234817c9727cf4f17340fcbe53f467df12e`; NEW = `ea6ccbb1b1e1d34569270792b24b7f8a09d9300d`; M2 = `a7da1b34d8b838444af227059b50637d62a519a5`. The clock started at 2026-11-11T18:18:38.951496+00:00 (W/8180/STARTED).

## 0. Main and the clone (ev/main-start.txt, ev/stack.txt, ev/stack-origin.txt)

- Main at start, 18:19:57Z, local date 2026-11-11: `a7da1b34d8b838444af227059b50637d62a519a5	refs/heads/main`, `ls-remote rc=0` (M2).
- Clone by the brief's recipe: `fetch origin rc=0` (refspec `+refs/heads/main:refs/remotes/origin/main` only), `fetch 8178 rc=0` (8178's clone by path, refspec `+refs/heads/claude/rulings-record-a43-recut-8178:refs/heads/claude/rulings-record-a43-recut-8178`); `branch ea6ccbb1b1e1d34569270792b24b7f8a09d9300d parent 645ff234817c9727cf4f17340fcbe53f467df12e` (NEW, parent M); refs naming codex `0`; refs in all `3` (the branch, origin/main, and the tag `crucible-baseline`, which the origin fetch followed automatically). `checkout rc=0`, porcelain `0`.

## 1. Stack check

- `git log --oneline M..NEW`: one commit, `ea6ccbb1b exchange: set down the founder's answers of 2026-10-31 as rulings 338 to 362, …`; `git log --oneline M2..NEW`: the same one commit; `git log --oneline M..M2`: one commit, `a7da1b34d … GATE-TO-CI-1 … (#381)`; M2's parent M; merge base of NEW and M2 = M.
- **Measured unlike the brief:** NEW IS on origin. `git ls-remote` at 18:20:41Z: `ea6ccbb1b1e1d34569270792b24b7f8a09d9300d	refs/heads/claude/rulings-record-a43-recut-8178` (the brief's names say "not on origin"). Nothing stacks on it: of origin's 596 heads, my store (through the founder repository's borrowed objects) holds 595 commits; `heads other than NEW's own that contain NEW 0`; one head's commit is not in my store and is not judged. In my clone only the branch contains NEW; in 8178's clone (read only) its branch and its `refs/remotes/origin/…` copy of it; the founder repository has no such commit (`error: no such commit`). HEAD2 is a child of NEW, so a push of HEAD2 to that branch is a fast-forward.

## 2. Item 1, the withheld form, by program (scripts/withheld_8180.py; ev/withheld.txt, 18:23:54Z)

S = `W/8178/saves/M-RULINGS-RECORD-A43-7112-report.md`, R = `W/7112/FINAL.md`. The program prints counts, line numbers, lengths and digests only. Lines are counted as LF-terminated lines (a final LF closes the last line; root's figure of 695 counts the empty piece after the final LF as well).
- `S bytes 68020 sha256 c4631689cde4886b7ba6194c8194f3c493b8084d242a8062401f9ee45d5aaa7a | equal to root's True`
- `R bytes 68097 sha256 ca05bc08651a643556d9a6d4ba4c9d05b758c1949d73393e23a52285d7777091 | equal to 8178's history row True` (R unchanged).
- `S line 1 a header opening and ending with '*': True | its length 217 bytes | S line 2 empty: True`
- `lines R 694 S 696 | S equals R + 2: True`
- `lines of R other than 667 byte-equal to S's line k+2: 693 of 693 | unequal at R lines []`
- `S line 669 differs from R line 667: True | S line 669 length 82 bytes, R line 667 length 378 bytes`
- `S line 1 shares runs of 12 or more characters with R line 667: 0`; `S line 669 shares runs of 12 or more characters with R line 667: 0`
- `trailing newline S True R True | equal True`; `S: GREEN`
- `person_terms --file S: rc 0 ['person terms: NEW 0 in 1 file(s)']`
- Controls, built in memory and never written: control 1 (one byte of S line 100 changed) → `692 of 693 | unequal at R lines [98]`, `RED ['unequal']`; control 2 (S line 669 set to R line 667) → `S line 669 differs from R line 667: False`, `S line 669 shares runs … 366`, `RED ['marker equals the line', 'shared run on S line 669']`.
- `WITHHELD FORM GREEN`, `withheld rc=0`.

## 3. Item 2, the `not_carried` row of the withheld form

**What main's engine does with S** (scripts/savedform_8180.py under M2's engine, s/eng-M2 = `git archive M2 tools/landing`, 39 files; ev/item2-witness.txt):
- `line 1 opens a SAVE_OPEN form: True | SAVE_HEAD matches line 1 whole: False | SAVE_COUNT matches line 2 whole: False | line 2 empty: True | marker-shaped strings after line 1: 0`
- `carry.saved_form: REFUSED: <file> opens a disclosed-substitution save's header but does not match its two lines whole`
- `carry.report: REFUSED: <file> opens a disclosed-substitution save's header but does not match its two lines whole`
So the lead's reading holds: root's one-line header opens with the words `SAVE_OPEN` names and is not the two-line form, and `carry.report` refuses it; the form is safe only as `not_carried`. `checks.inputs` at M2 (tools/landing/checks.py:105-107) reads a `not_carried` row only by `c.hand_file(path)` and its `why`; the only other read of a held file's bytes is texts.py:166-167, its last line compared with `REFUSED` (S's last line is R's).

**The guard** (scripts/guardline_8180.py: main's `carry.guard` with M2's tree s/m2-wt, the refused lines found by bisection with the same guard; kinds by the engine's words with the file named only):
- `guard over the whole text: REFUSED: <file> holds a line check_landing would read as a digest claim`
- `lines the guard refuses alone: [5, 39, 42, 45, 47, 50, 53, 59, 65, 68, 70, 73, 587, 692]`: lines 53, 59, 65 and 68 as a digest claim; the other ten as `<file> carries the account name (ruling 287)`. Neither line 1 nor line 669 is among them.
- Control A (ev/item2-controls.txt; a scratch copy under S without line 53, deleted after: `deleted: True`): still `REFUSED: … digest claim` (three such lines remain).
- Control B (the same without lines 53, 59, 65 and 68): `guard over the whole text: REFUSED: <file> carries the account name (ruling 287) …`: the digest-claim refusal is gone and the next reason is shown.

**The lane test over S** (scripts/lane_8180.py, 8178's copy under M2's engine, the installed screen in `--textfile` mode with reference M2; ev/lane.txt; started 19:37:58Z at load `88.31`, marker absent, after a load wait from 18:36:45Z): `carry.report REFUSED: <file> opens a disclosed-substitution save's header but does not match its two lines whole` | `screen rc 0`, `FAILING HITS: 11 | by class: {'PRIOR': 11} | T1 0 T2 11 | messages 0` | `NEW 0` | `guard REFUSED <file> holds a line check_landing would read as a digest claim` | tilde-path lines `0`, temp-folder lines `0` | `person_terms rc 0 ['person terms: NEW 0 in 1 file(s)']` | `placed not_carried`.

**The reasons** (scripts/whylist_8180.py at M2; ev/why-list.txt): `distinct reasons 115` (8178's list at M held 114; M2's gate-to-ci-1.toml adds one). Of those that name a digest claim, the shortest is the 92-character one (`gs1-em2.toml`, 2 rows), the one NEW's row already holds.

**The `why` of 7112's row: KEPT** (`the person-data guard refuses a line of its own as a digest claim, so the hand keeps it back`). It is true of S's bytes (the guard refuses S as a whole on that ground; lines 53, 59, 65 and 68 alone); it says nothing of the matter or of the line withheld; it is the shortest of main's reasons that says that. The row's bytes are unchanged at HEAD2.

## 4. Item 3, the record (`[records]` only)

**History** (scripts/hist_own_8180.py, 8178's copy with 7112's last line never printed; ev/history.txt, ev/history-diff.txt): `HIST: rows 18 with FINAL 16`; against 8178's run (`rows 17 with FINAL 15`): `rows only in mine: ['8180']`; every row in both has the same bytes and sha256 (16) for its FINAL.md, the one new FINAL.md being 8178's own (`59137 | d542cc9d7b5f243e`, last line its INCOMPLETE status); the only field differing on the other rows is the save column (8178 ran before its saves existed, `save NONE`) and, on 7112's row, the last-line column, which my copy does not print. Body-only folders: 27, the same 27. So the only new rows are 8178's report (now with a FINAL.md) and mine.

**Saves** (scripts/copysaves_8180.py; ev/copysaves.txt): every file of W/8178/saves/ (16) copied by program, each `cmp equal` and `cmp … rc=0`; `COPY: copied 16 not equal 0 | files in W/8180/saves 16 | with the verbatim save's sha256 0 []`. W/8178/held/ is outside the copy (the program reads W/8178/saves/ only and asserts it is not the held folder). Names, bytes and sha256: For root 3.

**8178's report** (ev/mksaves-8178.txt): re-made from W/8178/FINAL.md by my mksaves copy (header `maker 8178`): `M-RULINGS-RECORD-A43-recut-r2-8178-report.md 59253 1bd432aad95d3947aa845d98d54b1c14b242b251b5f0364171f3b088a4d8c3ca body == source: True`; `cmp re-made vs 8178's save rc=0`. Name reading (scripts/names_8180.py under M2's engine; ev/names.txt): `door_of (8178, 2) | longest run 41 | 43-character runs 0 | guard_name passes`. The lane test (ev/lane.txt): `carry.report passes | read as maker 8178 2` | `screen rc 0`, `FAILING HITS: 20 | by class: {'PRIOR': 20} | T1 0 T2 20 | messages 0` | `NEW 0` | `guard passes` | tilde-path lines `0`, temp-folder lines `0` | `person_terms rc 0 ['person terms: NEW 0 in 1 file(s)']` | `home substitutions at carry 0` | `placed lane`. The guard over the save's raw text by my guardline program agrees (`guard over the whole text: passes`; ev/guard-8178.txt). **Placed: a `lane` maker row, no `last`, pinned at `1bd432aad95d3947aa845d98d54b1c14b242b251b5f0364171f3b088a4d8c3ca`, last in the lane list** (its writer began after every other row's).

**My report's name** (ev/names.txt): `M-RULINGS-RECORD-A43-recut-r3-8180-report.md | door_of (8180, 3) | longest run 41 | 43-character runs 0 | guard_name passes`. Control: a name with a 43-character run → `43-character runs 1`, `NAMES: 1 failures 1`, `control rc=1` (my first control named a 52-character run, which the 43-exact class does not read; disclosed in the file and re-run).

**The edit** (scripts/records_edit_8180.py; ev/commit.txt): `manifest lines 56 bytes 4764 | lane 8 not_carried 8 | final_maker M-RULINGS-RECORD-A43-recut-r3-8180-report.md at-dry | mojibake 0 | tomllib loads True`. The table's diff: the `final_maker` line replaced, one row added after 7183's; nothing else.

**Record checks** (scripts/records_8180.py, 8178's copy with the withheld form admitted by its digest alone; over HEAD2's manifest and the stand-in hand holding a DRAFT save of mine; ev/records-draft.txt): `(a) decisions rows 0`; `(b) M-RULINGS-RECORD-A43-7112-report.md: admitted by its sha256 alone, root's withheld form`, `(b) files under the glob 17; opening in the unit form 16; admitted by digest 1`; `(c) lane rows 8, door rows with last 6`; `(d) glob files 17 named 17 equal True unnamed [] missing []`; `RECORDS: failures 0`, `records rc=0`. Controls (scripts/records_ctl_8180.py, a scratch manifest and hand, removed after: `scratch removed True`): `decisions row door 7103: NO DOOR- save`; `(b) M-RULINGS-RECORD-A43-9998-report.md: NOT in the unit form` (a planted other-first-line save still fails beside the admitted one); two `pin or last DIFFERS` (7135's pin, 7182's `last`); `unnamed ['M-RULINGS-RECORD-A43-9998-report.md', 'M-RULINGS-RECORD-A43-9999-report.md']`; `RECORDS: failures 5`, `controls rc=1`.

**Keys** (ev/item4.txt): `tomllib` loads HEAD2's manifest; scripts/keys_8180.py `--same-basis` over NEW's and HEAD2's manifests (its labels say a56 and new; here they are NEW and HEAD2): `keys … 39 new 39; only in a56 []; only in new []`, `[basis] lines 15 vs 15; differing []; comment lines []; [[decisions]] False`, `KEYS EQUAL`, rc 0; scripts/nothing_8180.py keys: `KEYS: old 60 new 62; differing 3, under records 3, outside records 0 []`, the three `records.final_maker.path`, `records.lane.7.path`, `records.lane.7.sha256`.

## 5. HEAD2

| | value |
|---|---|
| sha | `62e3edd8082fb8577899ecfd1923ac72458f5fe1` |
| parent | NEW `ea6ccbb1b1e1d34569270792b24b7f8a09d9300d` |
| branch | `claude/rulings-record-a43-recut-8178` (the manifest's `[unit] branch`), in C only |
| subject | `tools/landing: the record list in the rulings record's manifest names a new final maker's report and places one more maker's report` |
| trailers | the brief's two lines (`git interpret-trailers --parse`); my harness gave the same two |
| files | `M tools/landing/manifests/rulings-record-a43.toml`, numstat `2 1` |

`commit rc=0`, porcelain `0`. Before the commit, in their own steps: person terms over the edited manifest and the message `person terms: NEW 0 in 2 file(s)`, rc 0; r241_screen.py `--textfile` over the message (reference M2; ev/msg-screen.txt; started 20:18:27Z at load 93.25 after a load wait): `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0`, `msg-screen exit=0`.

## 6. Item 4, no byte outside the table moves (scripts/outside_8180.py; ev/item4.txt)

- `git diff --name-status NEW HEAD: 'M\ttools/landing/manifests/rulings-record-a43.toml'`
- `git rev-list --count NEW..HEAD: 1 | HEAD's parent ea6ccbb1b1e1d34569270792b24b7f8a09d9300d | is NEW True`
- `[records] at NEW lines 29..53, at HEAD lines 29..54 (header lines); changed lines 3, outside the table at either side 0`
- `tomllib top-level tables … | unequal outside records []`
- `git rev-parse NEW:exchange/RULINGS_2026-10-31.md a5faa362858274c113c809806448c2b5e5d15074 | HEAD:… a5faa362858274c113c809806448c2b5e5d15074 | equal True`; `NEW:exchange/T3_TRAIL.md 8fd50fe201c6f3b6cc326b88f285d2bf4c545693 | HEAD:… 8fd50fe201c6f3b6cc326b88f285d2bf4c545693 | equal True`
- `git diff --quiet NEW HEAD -- exchange: exit 0`; `OUTSIDE GREEN`, rc 0.
- Beside it: recdiff `[records] old lines 29-52, new lines 29-53; changed lines 3, outside [records] 0`; nothing tree `TREE: paths old 2172 new 2172; added 0 removed 0 changed ['tools/landing/manifests/rulings-record-a43.toml']; outside the manifest []`.
- Controls (scripts/outside_ctl_8180.sh; scratch commits with parent NEW, under no ref: `refs naming either control: 0`): one byte of `[substance]` (`608ba160c…`) → `changed lines 5, outside the table at either side 2`, `unequal outside records ['substance']`, `OUTSIDE RED`, rc 1; one byte of the trail (`d08317ac4…`) → name-status names the trail, `equal False` for the trail, `exchange: exit 1`, `OUTSIDE RED`, rc 1.

## 7. The three scans (ev/scans.txt, 20:20:51Z; root's tools run in place, their sha256 read before use and equal to the brief's: ev/tools-sha.txt)

Engine tree for push_scan and wall_paths: S/m2-wt (main M2's checkout); main argument M2.
- **M..HEAD2** (`645ff2348..62e3edd80`): `push set …: 15 objects {'commit': 2, 'tree': 9, 'blob': 4}; commits 2`, `walled paths: 0`, `hits by class: {'person-data:email': 2}` at `message 62e3edd80` and `message ea6ccbb1b`, `push_scan rc=0`; scripts/a3class_8180.py: each message `email hits 1; without its Co-Authored-By lines 0; Co-Authored-By lines 1; every such address in the engine's trailer set True`; `wall paths: 0 of 3 changed paths; control-character paths: 0`, rc 0; `person terms: NEW 0, INHERITED 0, over 15 new object(s) of 645ff2348..62e3edd80`, rc 0.
- **M2..HEAD2** (`a7da1b34d..62e3edd80`, the main of the hour at the scan): the same push-set line and hits, `walled paths: 0`, rc 0; a3class the same two lines; `wall paths: 0 of 19 changed paths; control-character paths: 0` (the net change counts M2's own 16 paths too, since NEW is based on M), rc 0; `person terms: NEW 0, INHERITED 0, over 15 new object(s) of a7da1b34d..62e3edd80`, rc 0.
- **NEW..HEAD2** (what a push to origin's existing branch adds, since NEW is already there): `push set ea6ccbb1b..62e3edd80: 6 objects {'commit': 1, 'tree': 4, 'blob': 1}; commits 1`, `walled paths: 0`, `hits by class: {'person-data:email': 1}` at `message 62e3edd80` (its trailer: a3class `without its Co-Authored-By lines 0 … True`); `wall paths: 0 of 1 changed paths; control-character paths: 0`; `person terms: NEW 0, INHERITED 0, over 6 new object(s) of ea6ccbb1b..62e3edd80`.
- Control: a throwaway commit (`22bf69908…`) in a scratch clone under S adding one fictional file under a walled folder: `wall paths: 1 of 1 changed paths`, `wall_paths control rc=1`; push_scan's printed line `walled paths: 1`; the scratch clone removed (`yes`).
- `--file` mode: the manifest at HEAD2's bytes and the commit message `person terms: NEW 0 in 2 file(s)` (ev/msg-screen.txt); S `NEW 0` (item 1); 8178's save `NEW 0` (lane test); my FINAL.md and every save under W/8180/saves/: COMPLETION.json (`person_terms_final_md`, `person_terms_saves`).
- scripts/u0_8180.py over `git -c core.quotePath=false diff -U0 NEW HEAD2`: `added lines 2 | added lines whose text begins with a plus sign 0 | quoted header path lines 0 | diff --git lines 1`, rc 0.

## 8. Item 5, the engine, the tests and the dries

**Main**: at start (18:19:57Z) and before the DRAFT dries (21:07:31Z, ev/prep-DRAFT.out): `a7da1b34d8b838444af227059b50637d62a519a5	refs/heads/main`, `ls-remote rc=0`; main did not move in my window up to that reading, so NEW stays as built and the numbering, the trail and the both-sides set are not re-derived on another main. Before the final pair: COMPLETION.json (`main_before_final_pair`) and ev/prep-FINAL.txt.

**Both-sides sets** (scripts/both_8180.sh, `LC_ALL=C comm -12` of the two name lists from the merge base; ev/prep-DRAFT.out): on M2, `merge base 645ff2348…`, `main paths 16 head paths 3`, `both-sides without a row: 0`; on stand-in ii, the same. The final pair's: ev/prep-FINAL.txt.

**Tests on HEAD2's tree** (S/h2-wt, detached at HEAD2, porcelain `0` before and after; scripts/driver_8180.sh and run1_8180.py under nohup, one module per process, `SPINE_TEST_WORKER=8180`, `PYTHONDONTWRITEBYTECODE=1`, the child `python -E -s -B -m unittest -v <target>`; the runner holds on the marker, the oracle count and a one-minute load of 100 or more, read every 10 s; oracle count `0` and unittest processes `8` before the first start; logs under W/8180/runs/h2/; 3.12 = W/6406/venv312/bin/python, 3.14 = /opt/homebrew/bin/python3):

| interpreter | module | start (UTC) | load1 at start | Ran | verdict | end, exit |
|---|---|---|---|---|---|---|
| Python 3.12.14 | the wording test | 20:25:40Z | 98.96 | `Ran 1 test in 29.642s` | `OK` | 20:26:15Z exit 0 |
| Python 3.14.3 | the wording test | 20:26:16Z | 96.32 | `Ran 1 test in 38.134s` | `OK` | 20:26:56Z exit 0 |
| Python 3.12.14 | test_pii | 20:30:54Z | 98.69 | `Ran 18 tests in 114.516s` | `OK` | 20:32:49Z exit 0 |
| Python 3.12.14 | test_fictional_register | 20:33:55Z | 91.01 | `Ran 13 tests in 113.117s` | `OK` | 20:35:51Z exit 0 |
| Python 3.12.14 | test_capability_ledger | 20:45:49Z | 94.60 | `Ran 3 tests in 2.037s` | `OK` | 20:45:59Z exit 0 |
| Python 3.12.14 | test_landing_engine (whole) | 20:46:00Z | 95.05 | `Ran 134 tests in 1046.918s` | `OK` | 21:03:29Z exit 0 |
| Python 3.12.14 | test_corpus | 21:03:50Z | 96.65 | `Ran 53 tests in 192.169s` | `OK` | 21:07:06Z exit 0 |

The wording test is `packages.spine.tests.test_landing_engine.LandingEngine.test_every_generated_text_copies_no_ruling_in_its_own_words`. No red, so no re-run and no matched run at NEW was owed. `python3 -B tools/archmap.py --check` at HEAD2 (cwd the tree, scripts/incwd_8180.py; ev/archmap.txt): `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `exit=0`. My containers: `docker ps -a --filter name=8180` → 0 lines.

**The module list, by my own search at HEAD2** (scripts/modsearch_8180.sh, its name pattern re-pointed to this change's family; ev/modsearch-HEAD2.txt): `count 9` code files naming `landing/manifests|manifests|rulings-record|session-2026-10-11-claude` (test modules among them: test_console_panel_sentences, test_door_verdict, test_hardener_names_its_catalogs, test_landing_engine, test_migrations, test_staging_kept); `count 57` Python files with a tree walker; 32 test modules in either, whose hit lines I read. Reading `tools/landing/manifests/`: test_landing_engine (:792, :811, :826, :894, :1901). Walking the whole tracked tree: test_fictional_register (`ls-files -z` at :400 and :549), test_capability_ledger (`ls-files -z` at :352), test_corpus (`root.rglob("*")` at :2932). test_pii: my search finds no read of the tree in it; run because the brief names it. **Not run, and why:** test_console_panel_sentences, test_hardener_names_its_catalogs, test_migrations, test_staging_kept (each names a session folder file in a comment or a string, :213, :4, :1318, :15; none reads the manifest); test_door_verdict (`manifests` at :834 is the word in a comment about a git status letter); test_check_landing (its benches copy evals/check_landing.py, tools/session.py, packages/spine/pii.py and the trail verifier; no manifest); test_t3_trail (the trail is blob-equal at NEW and HEAD2); test_archmap (`--check` ran instead; its walks cover packages, tests and migrations); the other walkers (console, web sources, migrations, packages, fixtures, their own scratch roots), none over the tracked tree's manifests; and 3.14 runs of all but the wording test (the brief asks 3.12; one at a time under the cap). No SQL statement is added or edited, so test_tenancy_guard and test_suite_integrity are not owed.

**DRAFT check and dry** (labelled DRAFT; over a 6,235-byte DRAFT save of this report as it stood at 20:19:40Z, sha256 `068b684a175aae51…`; ev/dries-DRAFT/dries.txt; local date **2026-11-12**; stand-ins by ev/prep-DRAFT.out: i = M2, ii = `c0bf1b97b8ac8053e9c679f6683d0e143cee7f23`, one single-parent `land:`-form commit on M2 appending one fictional register entry, identity standin-8180 at example.edu, date 2026-11-10T00:00:00Z, scanned before any update-ref: `walled paths: 0`, `hits by class: none`, `wall paths: 0 of 1 changed paths; control-character paths: 0`; the pair begun at load 75.16, marker absent):
- (i) `DRAFT-i-main check exit=0: CHECK: every pre-merge refusal passed for RULINGS-RECORD-A43 on main at a7da1b34d; register entry 55 is next; nothing written`; `DRAFT-i-main dry exit=0: PACKAGE af9aeac012815b34`; `FINAL MAKER: exchange/session-2026-10-11-claude/M-RULINGS-RECORD-A43-recut-r3-8180-report.md at sha256 068b684a175aae51, pinned at this dry run (the manifest says at-dry)`; porcelain after `0`.
- (ii) `DRAFT-ii-main check exit=0: CHECK: every pre-merge refusal passed for RULINGS-RECORD-A43 on main at c0bf1b97b; register entry 56 is next; nothing written`; `DRAFT-ii-main dry exit=0: PACKAGE e5817ff612f860fa`; the same FINAL MAKER line; porcelain after `0`.
- scripts/guard_texts_8180.py over each dry's texts (ev/guard-texts-DRAFT.txt): `guard passed over 12 texts`, rc 0, both.
- `check` and both dries passed with root's withheld form in the hand under its `not_carried` row; nothing in them read it beyond its existence, its reason and (texts.py) its last line.
- An open pull request: `gh pr list` read `1` at 21:07:30Z (#382, opened 20:02:24Z). The engine reads open pull requests only on a real run (checks.py:240-243 prints `DRY: the open pull requests are read only on a real run (this origin is a stand-in)` for a stand-in origin), so no `check` or dry of mine refused for it, and no pull-request wait was owed.

**THE FINAL PAIR** over my real save runs after this file's last byte (scripts/close_8180.py); its CHECK, FINAL MAKER and PACKAGE lines, labelled (i) and (ii), with main and the local date, are in ev/final-dries.txt and COMPLETION.json (`final_dries`), since a file cannot carry the package of a dry over its own save.

## 9. For root's wording ledger only: the screen

- r241_screen.py `--textfile` over the commit message before the commit: `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0`, exit 0 (section 5).
- Range mode over NEW..HEAD2 (`r241_screen.py <C> HEAD2 --frm NEW`; ev/range-screen.txt, ev/range-screen.json; 21:09:59Z, load 85.45): `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 1`, exit 0. My first range run passed M2 where the screen takes the head (slip 4; kept as ev/range-screen-WRONG-ARGS.txt, not a result).
- Plus-leading added lines over NEW..HEAD2: 0 (section 7).

## 10. Waits

- **Gate waits: none.** STREAMS/GATE-ACTIVE was absent at every check (each start line in ev/ records `marker absent`); DRAIN never appeared. Total 0:00:00; my stops stay at 23:18:38Z (mandatory) and 23:28:38Z (hard).
- **Open-pull-request waits: none** (section 8). Total 0:00:00.
- **Load waits (the launch cap; one-minute load 100 or more)**, from ev/load-waits.txt and the runner's stamps in ev/gate-waits.txt: lane test 18:36:45Z to 19:37:58Z (1:01:13); message screen 19:39:45Z to 20:12:21Z (0:32:36, a hold I stopped because its 60-second poll missed every dip, slip 3) and 20:12:28Z to 20:18:27Z (0:05:59); tests 20:20:33Z to 20:25:39Z (0:05:06), 20:26:58Z to 20:30:54Z (0:03:56), 20:32:50Z to 20:33:55Z (0:01:05), 20:35:53Z to 20:45:49Z (0:09:56), 21:03:29Z to 21:03:50Z (0:00:21). Total 2:00:12 (by program). Load at each start is in its line above. The runner's stamps sit in ev/gate-waits.txt under the name `runner wait`: each was a load wait, not a gate wait.

## 11. Self-check

- A byte moved outside `[records]`: no (item 4, `OUTSIDE GREEN`; controls red).
- The rulings file or the trail not blob-equal at NEW and HEAD2: no (`a5faa3628…`, `8fd50fe20…`, each equal).
- A second commit or a merge of main into the branch: no (`rev-list --count NEW..HEAD2` 1, parent NEW).
- A branch name other than the manifest's: no (`claude/rulings-record-a43-recut-8178`).
- Line 667 of 7112's report printed, quoted, described or written anywhere: no; my programs print its length and counts only; my history copy does not print 7112's last line either.
- The held folder opened, hashed or copied: no (the copy program reads W/8178/saves/ only; the verbatim digest came from the brief and no file of mine has it).
- A `why` untrue of its save's bytes or naming the matter: no (7112's kept, true by the guard; no row's `why` changed).
- A save not byte-equal to its source: no (16 of 16 `cmp equal`; 8178's re-made save equal to its copy; mine in COMPLETION.json).
- A save header in a date form: no.
- A save name the receipt guard refuses or `door_of` misreads: no (`(8178, 2)`, `(8180, 3)`, `(7112, None)`, each `guard_name passes`; control red).
- A glob file unnamed: no (`glob files 17 named 17`).
- A row's `last` not its save's last line; a pin not its save's sha256: no (record check (c); controls red).
- Rows out of STARTED order: no (8178's row last in the lane list; its writer began 2026-11-11T16:46:27Z, after every other row's).
- A dry over a draft save presented as final: no (DRAFT labelled; the final pair in ev/final-dries.txt and COMPLETION.json).
- The two final dries on different local dates: see COMPLETION.json (`final_dries`, `local_date_at_start`, `local_date_at_end`); both are planned on 2026-11-12.
- A both-sides path with no row: none (M2 and stand-in ii).
- A hand sentence asserting main's state: none in the manifest or the message (the change is two record lines and one row).
- A module list copied rather than searched: no (my search at HEAD2).
- A ruling's words or a failing span printed into a file: no.
- The person-terms pattern copied anywhere: no.
- A `codex/*` ref fetched: no (`refs naming codex: 0`).
- A write into 8178's clone or folder: no (fetch by path from its clone; its folder read only).
- A test, screen batch or dry run while GATE-ACTIVE existed or at a one-minute load of 100 or more: no test, screen or dry started at 100 or more, and the marker never existed. Two kinds of run went outside the cap's waiting: person_terms in `--file` mode over single files and root's three scans (18:23Z, 20:20Z, loads 144 and 125) and my guard programs (item 2, the guard bisections, 18:28Z to 18:44Z, loads 136 to 202). I read the cap as binding tests, screen batches and dries, not program witnesses or scans; root may read it otherwise (For root 6).

## 12. What I could not establish

- CI's Linux result: not run; the 3.12 venv reproduces CI's interpreter, not CI.
- 3.14 results of every module but the wording test: not run (section 8).
- The real landing commit and `run`: not run (the brief forbids `run`).
- One of origin's 596 heads has a commit my store does not hold, so whether it stacks on NEW is not established by me (section 1).

## 13. Slips, disclosed

1. In zsh, `"$M2:tools/…"` lost its path to the colon modifier in my first read of carry.py (`fatal: ambiguous argument …`); re-run with braces. It wrote nothing.
2. My copier's first pass re-pointed 8144's id inside the provenance comment lines of the copies; caught at once by reading line 2 of a copy, the copier fixed to leave provenance lines alone, and every copy re-made.
3. The message screen's first hold polled the load every 60 s and missed every dip for half an hour; I stopped it (my own process, by its PID) and relaunched with a 10-second poll; the runner's hold was moved to 10 s the same way (SOURCES.txt).
4. My first range screen passed M2 as the screen's head argument (it takes the head screened, with `--frm` the range start), so it screened another range; kept as ev/range-screen-WRONG-ARGS.txt and re-run with the head HEAD2.
5. Once I backgrounded a group with a bare `&` (the item 2 guard controls), outside the `nohup … &` form the brief gives; it ran my own program to its end and wrote ev/item2-controls.txt.
6. Once an exit status went through a pipe (`person_terms rc` in ev/guard-8178.txt is grep's); marked in that file; the lane test ran person terms again with its own status (`rc 0`).
7. My first name-reading control named a 52-character run, which the 43-exact class does not read; marked in ev/names.txt and re-run with a 43-character run (red).

## 14. Programs

Every program under W/8180/scripts/ by lines and sha256 (16 hex) is in ev/scripts-sha.txt, generated by program; each copy's first line names its source and the source's sha256; every change is in scripts/SOURCES.txt. Root's four tools ran in place, never copied, each sha256 read before use and equal to the brief's (ev/tools-sha.txt): r241_screen.py `e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf`, push_scan.py `9e80d041a1f4b4c92505a91b52104cd0912a19f872ef174ae0fa46cb4d501439`, wall_paths.py `ec76e45ba034bf6605eab872f424f9a8b2c12edecc8599299bd1f77df9b251fc`, person_terms.py `2187bec73edf7ae048cf3f741d030b946c84ee056477559568d5f4af46d096db`.

**Commands and result lines** not quoted above: `shasum -a 256 W/8180/BRIEF.md` → `9bc6a83d0f0d34fd17a2826a058cd2ab411e4201da69f01d92361fefa71942aa` (equal to the task's); STARTED written; `git worktree add -q --detach S/m2-wt M2`, `… S/nw-wt NEW`, `… S/h2-wt HEAD2` → `rc=0` each; `git archive M2 tools/landing | tar -x` → `archive rc=0 files 39`; the stand-in hand: `cp -Rp` of REC → `cp rc=0`, `diff -rq` against REC → `diff rc=0`, REC's own files matching the unit's glob `0`, `*DOSSIER*`/`.env` under it `0`, then the 16 saves `cp -p` and each `cmp` equal (ev/hand.txt); `git add` → `add rc=0`, `git commit -q -F W/8180/msgs/commit.txt` → `commit rc=0`. Every other command is in its section with its evidence file.

## 15. What the brief asked that I did not do, and why

- No push, no pull request, no copy into REC, no registration, no pin: root's.
- manifest_8178.py was not copied: it writes the whole manifest, and this round may move `[records]` only; scripts/records_edit_8180.py edits the table's lines alone.
- 8178's landing_shapes copy was not run: HEAD2 touches no governed path and not the trail.
- The 3.14 runs beyond the wording test, and the modules listed as not run in section 8.

**Revert:** nothing is pushed or landed by me. In C, `git -C C worktree remove --force S/m2-wt` (and `S/nw-wt`, `S/h2-wt`), then `git -C C branch -f claude/rulings-record-a43-recut-8178 ea6ccbb1b1e1d34569270792b24b7f8a09d9300d` while another ref is checked out, or delete P. After a landing, the reversal is the reviewed-reversal form the engine generates; the record and its saves stay, as append-only history does.

**Branch sha pushed:** none.

## For root

1. **Stops: none.** Item 1 is green on S; item 2's reason is kept and true; 8178's report passes the lane test (no A59 hit); no byte outside `[records]` moved; every test is green; both DRAFT dries exit 0; the scans are clean. One measured difference from the brief, not a stop: NEW is already on origin's `claude/rulings-record-a43-recut-8178` (section 1); a push of HEAD2 there is a fast-forward adding one commit (NEW..HEAD2: 6 objects, its scan lines in section 7).
2. **THE TABLE** of the renumbering, old to new, copied by program from W/8178/ev/renumber.tsv into W/8180/ev/renumber.tsv (`copied 302 6bf401660d225f4b68e0c52ba24bccd13b8a7bb8f6efbfb66d392b52548b6a8c True`, `cmp rc=0`); its rows, old → new (old heading line): 326→338 (5), 327→339 (11), 328→340 (17), 329→341 (25), 330→342 (33), 331→343 (41), 332→344 (51), 333→345 (57), 334→346 (63), 335→347 (71), 336→348 (77), 337→349 (83), 338→350 (91), 339→351 (97), 340→352 (105), 341→353 (111), 342→354 (117), 343→355 (123), 344→356 (129), 345→357 (135), 346→358 (141), 347→359 (149), 348→360 (157), 349→361 (163), 350→362 (171). The next records unit takes the numbers after 362.
3. **The saves root copies into REC** (W/8180/saves/, 17 with mine; REC holds none of the unit's now: `0`). Root's withheld form of 7112's report is among them; **W/8178/held/ is not among them** and nothing of it was copied. Mine (`M-RULINGS-RECORD-A43-recut-r3-8180-report.md`): bytes and sha256 in COMPLETION.json (`final_save`, `saves`).

| file | bytes | sha256 |
|---|---|---|
| DOOR-RULINGS-RECORD-A43-bypass-7136.md | 69729 | 68f69704bdc257079c0f2f243c9148cbbd34d91c9b2abb1695f199d259385f4a |
| DOOR-RULINGS-RECORD-A43-bypass-r2-7155.md | 70773 | a8c83ab4be9bc9a226b4a7419d2479c7251ac58e8495925017f5c8add8d47edd |
| DOOR-RULINGS-RECORD-A43-bypass-r3-7183.md | 68071 | 14b7fb8f3de96753953bad6111e9abc97b6bae86a5dc8dfe50713b82d9439b80 |
| DOOR-RULINGS-RECORD-A43-ordinary-7135.md | 61625 | 41764e2ee0ecd6849ebc1486d4cea706a025799105153091be902340ae29d3e6 |
| DOOR-RULINGS-RECORD-A43-ordinary-r2-7154.md | 69394 | 96586d523604884dee8e40604547956bf6e5a116bff3c54c9a47b911cbf9721f |
| DOOR-RULINGS-RECORD-A43-ordinary-r3-7182.md | 61638 | a8a0b75786fa1a354b79d682ae71279296f1c21e29cf7bb42daea48b623dd887 |
| DOOR-RULINGS-RECORD-A43-precheck-7124.md | 54232 | 1dd8cd3cfbde4867af2dd7d99e0a7bfb474b35bd76699145f3598702496c1c4b |
| DOOR-RULINGS-RECORD-A43-precheck-r2-7150.md | 58574 | c9d795ec0e441d00528afa7eb5d52721dbc83d429a8b8aa00c6a2a629365955d |
| DOOR-RULINGS-RECORD-A43-precheck-r3-7175.md | 69349 | 74cc65215b6a586ef0fda1394dfe660f5803c28eec3ed12c9af8d05220d13405 |
| INV-RULINGS-RECORD-A43-8169.md | 30148 | e547cc7f9153cff5bed250a8e69f0f09eb82fcdc39352cdbee5d32e4ecca143f |
| M-RULINGS-RECORD-A43-7103-report.md | 53046 | 624590c6f43c824748abb50a060daf2f318891dd362aaad493cd2c0c71814eff |
| M-RULINGS-RECORD-A43-7112-report.md (root withheld form) | 68020 | c4631689cde4886b7ba6194c8194f3c493b8084d242a8062401f9ee45d5aaa7a |
| M-RULINGS-RECORD-A43-7143-report.md | 69181 | cefe4b9734141169380a6e43699ab56b03b2931586031786866c5a65e84fdd5e |
| M-RULINGS-RECORD-A43-7161-report.md | 67682 | ba0424a09f5e934ddff224da816d3430aa681dc81b536b18e7ca24ab63db60de |
| M-RULINGS-RECORD-A43-recut-8175-report.md | 14864 | 6976916bf455b0288a32b5a7ee1a331d137a6560ab9c0e9e1308943d24705011 |
| M-RULINGS-RECORD-A43-recut-r2-8178-report.md | 59253 | 1bd432aad95d3947aa845d98d54b1c14b242b251b5f0364171f3b088a4d8c3ca |

4. **KEEP-BRANCH:** `claude/rulings-record-a43-recut-8178` at HEAD2 `62e3edd8082fb8577899ecfd1923ac72458f5fe1` in my clone only (`libration-worktrees/rulings-a43-finish-8180/clone`), one commit on NEW. The range root pushes: NEW..HEAD2 onto the branch origin already holds at NEW (M..HEAD2 for a fresh branch; M2..HEAD2 against the main of the hour). Scan lines (section 7): M..HEAD2 `walled paths: 0` (two address hits, each the commit's Co-Authored-By trailer), `wall paths: 0 of 3 changed paths; control-character paths: 0`, `person terms: NEW 0, INHERITED 0, over 15 new object(s) of 645ff2348..62e3edd80`; M2..HEAD2 the same lines with `wall paths: 0 of 19 changed paths` and `… of a7da1b34d..62e3edd80`; NEW..HEAD2 `walled paths: 0`, `wall paths: 0 of 1 changed paths; control-character paths: 0`, `person terms: NEW 0, INHERITED 0, over 6 new object(s) of ea6ccbb1b..62e3edd80`.
5. **Wording points:** 8178's For root 5 list stands. New: none; the commit adds two record lines and changes one (`final_maker`); the range screen over NEW..HEAD2 reads `FAILING HITS: 0`.
6. **Where my method chose between readings:**
   - 7112's `why`: kept (the guard refuses S as a digest claim on four lines, none of them line 1 or 669); the guard also refuses ten other lines of S as carrying the account name, and `carry.report` refuses S's header; the shortest true reason names the first refusal the guard returns.
   - 8178's placement: by the lane test under M2's engine, nothing overridden: a `lane` maker row (no `last`, as 7103's), last in the lane list.
   - My save's name: `M-RULINGS-RECORD-A43-recut-r3-8180-report.md`, the `recut` label of the two makers before me and `r3` for this round; `door_of` reads `(8180, 3)`.
   - The cap: I ran person_terms in file mode, the three scans and my guard programs at loads over 100 (section 11), reading the cap as binding tests, screen batches and dries only.
   - The modules: test_pii run though my search finds no tree read in it, because the brief names it.
7. **Waits:** gate waits none (0:00:00); open-pull-request waits none (0:00:00); load waits 2:00:12 in eight spans (section 10).

COMPLETE. Root's: the three scans, the push of NEW..HEAD2 to the branch, the copies into REC, the dries for signing, the pin and a fresh signing door. The head is HEAD2 `62e3edd8082fb8577899ecfd1923ac72458f5fe1` in my clone.
