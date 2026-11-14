*Saved verbatim from the report of maker 8290 on BANNER-COPIES-ENDINGS; nothing below this line is added or removed.*

#8290 — MAKER: BANNER-COPIES-ENDINGS, the quotation-mark narrowing

## For root

- HEAD `55c3778cc1805abe590d4ae773990d00cb11b858` on `claude/banner-copies-endings-recut-8290` (two commits over `ecfdbbb3b`, not pushed): `7cc786695` the five sentences, `55c3778cc` the manifest's record.
- (1) manifest `what_it_is`: "one holding a quotation mark" → "one holding a straight double quotation mark" (no parenthesised character: the field rule refuses a backticked `"` as a quotation with no letter, below).
- (2) register, first bullet: "that holds a quotation mark" → "that holds a straight double quotation mark (`"`)".
- (3) row T13: "one holding a quotation mark" → "one holding a straight double quotation mark (`"`)".
- (4) `placed`'s docstring: "one holding a quotation mark" → "one holding a straight double quotation mark (`"`)" (the docstring re-wrapped over three lines).
- (5) W3's docstring: "last line holding a quotation mark" → "last line holding a straight double quotation mark (`"`)" (re-wrapped over two lines).
- SYNTAX TREE: `tools/landing/texts.py: ecfdbbb3b vs 7cc786695 equal by ast without docstrings: True` (differing node `placed`, its docstring); the test module the same (`True`); control `False`. So round three's 3.14 whole run (`Ran 174 tests in 744.896s | OK`) stands for the code.
- RUNS on main `a6c4fe3b1` merged with the head: whole module 3.12 `Ran 174 tests in 1383.938s | OK`; witnesses `Ran 7 tests in 51.464s | OK` (3.12) and `Ran 7 tests in 45.406s | OK` (3.14); wording and text readers `Ran 6 tests in 39.439s | OK` (3.12); `test_corpus` `Ran 53 tests … OK`, `test_fictional_register` `Ran 13 tests … OK` (3.12).
- DRY (i) on main `a6c4fe3b1` (interim, local date 2026-11-14): `CHECK: every pre-merge refusal passed for BANNER-COPIES-ENDINGS on main at a6c4fe3b1; register entry 64 is next; nothing written`; `PACKAGE 04a00176b3b1cb99`; message 12,508 bytes; banner 92 lines, longest 78. The final pair over this report's save: `COMPLETION-r4.json`.
- SAVES root copies: `DOOR-BANNER-COPIES-ENDINGS-banner-8306.md` (45,177 bytes, sha256 `b3962e9f5a78b237…`) and `M-BANNER-COPIES-ENDINGS-words-8290-report.md` (this report; `COMPLETION-r4.json`). `lane` 5, `not_carried` 3.
- SCANS ecfdbbb3b..head: `push set ecfdbbb3b..55c3778cc: 20 objects {'commit': 2, 'tree': 12, 'blob': 6}; commits 2 | walled paths: 0 | hits by class: {'person-data:email': 2}` (each the trailer); `wall paths: 0 of 5 changed paths; control-character paths: 0`; `person terms: NEW 0, INHERITED 0, over 20 new object(s) of ecfdbbb3b..55c3778cc`. Screen: `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 2`. STOP: none.

## 1. The five sentences, and the search for a sixth

Applied by program to exact strings, each found once (`r4/evidence/msg6.txt` is the commit's message). How the character is written: in the register and row T13 (Markdown) as `` (`"`) ``; in `placed`'s docstring and W3's docstring (Python triple-quoted strings) as the same three characters, a lone `"` inside `"""…"""`, which parses (`ast.parse` of both files ran before the commit); in the manifest's `what_it_is` (a TOML literal `'''` string) I left the character out: the manifest's field rule (`tools/landing/manifest.py:258-260`) refuses a quotation whose inner text holds no letter, and `` `"` `` is one (`r4-fieldrule.txt`: `'`"`' letter in inner: False`); the words "a straight double quotation mark" say the same thing without it. The manifest parses (`tomllib`).

The search for a sixth (`git diff -U0 dd62f6483 HEAD` added lines matching `quotation mark`, case-insensitive, read one by one): the five above; the refusal's own text in `texts.py:196` ("it holds a quotation mark") and its assertion in W3, which are code and true whenever they fire (the mark refused is U+0022, whose name is QUOTATION MARK), left as root ruled no code byte; the pairing sentences ("a quotation mark or a backtick in the banner stands unpaired", in the register, T13, the manifest and W5's docstring), left as root ruled; and sentences about the banner's own quotation marks ("inside quotation marks", "with the quotation mark or the stop beside it", "the banner's quotation marks … pair"), which say nothing of what `placed` refuses. No sixth.

`git diff --name-only ecfdbbb3b 7cc786695` and `… 55c3778cc`: the five files (`r4/evidence/astproof.txt`); the first commit's changed lines are the five sentences (8 added, 7 removed, the re-wraps of the two docstrings included); the second commit changes the manifest's `[records]` alone.

## 2. Code unchanged, by syntax tree

`r4/evidence/astproof.txt`: `tools/landing/texts.py: ecfdbbb3b vs 7cc786695 equal by ast without docstrings: True`; `top-level statements 66 at ecfdbbb3b, 66 at 7cc786695; differ ['placed']`; `packages/spine/tests/test_landing_engine.py: ecfdbbb3b vs 7cc786695 equal by ast without docstrings: True`, `differ ['LandingEngine']` (W3's docstring); control (a pair of revisions whose code differs): `False`.

## 3. The runs

On a scratch worktree at main `a6c4fe3b1` merged with the head, the register resolved as `register-append` reads it (`r4/evidence/landing-tree.txt`: `register: main's file whole (3794 lines) + the unit's 15 lines after dd62f6483's file`; `landing-shaped merge f0d1cbd1e4ed0dcea034919c1d81468b5381588b`, local only; it differs from main in the unit's five paths); `python3 tools/archmap.py --check` there: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `exit 0`. Through my runner (`SPINE_TEST_WORKER=8290`, `PYTHONDONTWRITEBYTECODE=1`, one module at a time, no gate marker):
- `r4-510-w7-312 | Python 3.12.14 | 2026-11-14T09:45:10Z..2026-11-14T09:46:10Z | unittest procs at start 3 | docker 0.456746s | exit 0 | Ran 7 tests in 51.464s | OK`
- `r4-511-w7-314 | Python 3.14.3 | 2026-11-14T09:46:11Z..2026-11-14T09:47:01Z | unittest procs at start 3 | docker 0.180575s | exit 0 | Ran 7 tests in 45.406s | OK`
- `r4-512-text-312 | Python 3.12.14 | 2026-11-14T09:47:02Z..2026-11-14T09:47:52Z | unittest procs at start 3 | docker 0.079126s | exit 0 | Ran 6 tests in 39.439s | OK`
- `r4-513-corpus-312 | Python 3.12.14 | 2026-11-14T09:47:53Z..2026-11-14T09:49:53Z | unittest procs at start 3 | docker 0.116512s | exit 0 | Ran 53 tests in 117.159s | OK`
- `r4-514-fictional-312 | Python 3.12.14 | 2026-11-14T09:49:54Z..2026-11-14T09:50:54Z | unittest procs at start 3 | docker 0.156916s | exit 0 | Ran 13 tests in 50.700s | OK`
- `r4-910-engine-312 | Python 3.12.14 | 2026-11-14T09:50:55Z..2026-11-14T10:14:06Z | unittest procs at start 3 | docker 0.311112s | exit 0 | Ran 174 tests in 1383.938s | OK`

The tests of the engine module that read the register, the catalogue map or the architecture map as text, found by search of the module's test methods for `CHECKER_CHANGES`, `CATALOGUE_MAP`, `ARCHITECTURE_MAP`, `__doc__`, `get_docstring`, `getdoc` and `getsource` (`r4/evidence/text-readers.txt`): fourteen, every one of them in the whole-module run; four of them by name in `r4-512-text-312` with the two wording tests (`test_every_generated_text_copies_no_ruling_in_its_own_words`, `test_each_banner_label_that_opens_the_hands_words_says_so`). No test reads a docstring as text (no `__doc__`, `get_docstring`, `getdoc` or `getsource` in the module). Also `test_corpus` and `test_fictional_register`, which read every tracked file.

## 4. The record

Door 8306's report saved in the unit form (`saves/DOOR-BANNER-COPIES-ENDINGS-banner-8306.md`, header "door 8306"). The lane test at the manifest's base `dd62f6483` (`scripts/lane-r2.py`, `runs/r4-600-lane-*.txt`):
- `DOOR-BANNER-COPIES-ENDINGS-banner-8306.md`: `{'NEW': 2, 'PRIOR': 13}`, guard passes, tilde 2, tmp 1 → `not_carried`, with the precedent's reason for that combination (the screen; a leading-tilde path and a path under the system's temporary folders);
- `M-BANNER-COPIES-ENDINGS-recut-8290-report.md` (round three's report, which root has put in the hand's record folder, byte-equal to my save): `{'PRIOR': 1}`, guard passes, 0 0 0 → `lane`.
The manifest now: `final_maker` = `M-BANNER-COPIES-ENDINGS-words-8290-report.md` (this report); `lane` 5 (8281, 8284, 8285, my rounds one and three); `not_carried` 3 (8280, 8293, 8306). The banner says of door 8306's report: `` `DOOR-BANNER-COPIES-ENDINGS-banner-8306.md`, not carried, ends REFUSED and is not quoted `` (interim banner lines 67-68); no text of mine recounts its finding.

## 5. The dries and the copied endings

Interim pair on main `a6c4fe3b1` (`runs/r4-810-dries-interim.txt`, `scripts/dries-r4.py`, stand-in hand = the record folder plus the 8306 save and an interim save; local date 2026-11-14):
- `stand-in i engine main check: exit 0 | CHECK: every pre-merge refusal passed for BANNER-COPIES-ENDINGS on main at a6c4fe3b1; register entry 64 is next; nothing written`
- `stand-in i engine main dry: exit 0 | … The records lane: 5 reports in 1 part(s). | PACKAGE 04a00176b3b1cb99`; my head's engine the same
- `stand-in ii engine main check: exit 0 | CHECK: every pre-merge refusal passed for BANNER-COPIES-ENDINGS on main at b5880264c; register entry 65 is next; nothing written`; `stand-in ii engine main dry: exit 0 | … PACKAGE 4f3efbb893e9e6c8`; my head's engine the same
- `Would insert 92 banner lines + 1 blank at fix_plan.md line 19, directly under the Now anchor (longest line 78)`; messages 12,508 (i) and 12,520 (ii) bytes; every text passed `carry.guard`; `END 2026-11-14T09:45:02Z worst 0`.

Copied endings on banner (i) (`r4/evidence/endings-interim.txt`): 8281 `SAFE`, 8284 `REFUSED` (its B heading quoted whole), 8285 `REFUSED` (both B headings quoted whole), each `in the banner's doors count … True | in the message: True`; door 8306 held: its ending is given by the engine as `ends REFUSED` and its heading is not quoted (main's form). `banner lines opening with a spelled number: [49]`: as before, line 49 opens `seven`, the engine's own witness count (`the witnesses it adds: 7 …`), not a report's words.

The final pair runs after this file's last byte over its save on the main of that hour, with the copied endings read again: `COMPLETION-r4.json`.

## Gate waits

None this round: the runner logged no gate wait (no `r4-` line in `evidence/gate-waits.txt`), no ceiling wait; the watcher read the marker absent throughout (`gate-waits/watch.log`). DRAIN and NO-NEW-WORKERS absent. My containers at the close: `0`.

## Slips

None this round beyond the records above.

COMPLETE
