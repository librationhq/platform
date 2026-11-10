*Saved verbatim from the report of maker 8037 on T3-TRAIL-LEDGER; nothing below this line is added or removed.*

#8037 — MAKER t3-cut-2: one cut-only commit on claude/t3-prep-7249 over 0c2c855b7, the manifest alone

Names: W the campaign folder; H the hand's checkout (read only: its objects and its REC); <F> my folder `t3-cut2-8037` under the worktrees folder, holding `<F>/clone` (my fresh clone, which holds the branch), `<F>/fresh` and `<F>/fresh-ii` (the dries' clones), `<F>/origin-i.git` and `<F>/origin-ii.git` (local stand-ins), `<F>/merged` (a worktree of my clone holding my local merge of main and my head, never pushed); <S> is `<F>/s`, which holds the stand-in hand. M = `2f2f1ef9f1f56589470fb041146738baefaf373d` (the manifest's base and the merge base); TIP = `0c2c855b7ab9a1f9282570065c078d50e6217a75`; X = `efdf3efad3eca7d104d9e813879218957f51ad27`; P = `6828c6e8cae599484aadfdddbfc3850632f37a66`; P8 = `e934173129e1c3d361d1fbcbf04014bca2a9fbf7`; N = main `d8cb12a7d76a47a5f94ee14ed3082e9d806d3657`; head = `7ec54e5f6f32d1c3a13bfd87e83c63c982d996d5`. man:n is a line of the manifest at TIP. `scripts/…`, `evidence/…`, `runs/…`, `msgs/…`, `saves/…` are relative to this report's folder. Times are UTC from `date -u`. STARTED `2026-11-10T02:15:03.907523+00:00`; mandatory stop 07:15:03Z.

## Main, at start and at finish

- Start, 02:15:35Z: `git ls-remote https://github.com/librationhq/platform.git` read `refs/heads/main` N, `refs/heads/claude/t3-prep-7249` TIP, `refs/heads/claude/t3-trail-ledger-7026` X. My clone's `origin/main` read N.
- Finish, 03:10:34Z: `git ls-remote` read main N (no move during my run), `claude/t3-prep-7249` TIP and `claude/t3-trail-ledger-7026` X on origin. The read after the final dries is in COMPLETION.json.

Gate waits: none. STREAMS/GATE-ACTIVE was absent at each read (02:25Z, 02:44Z before the module driver, 03:10Z) and at every poll of the runner, which never wrote evidence/gate-waits.txt; the oracle count read `0` before the driver. Total 0 s; the stop stays 07:15:03Z.

## The commit

| | |
|---|---|
| branch | `claude/t3-prep-7249` in `<F>/clone`, local only; **branch sha pushed: none** (the brief: no push) |
| commit | `7ec54e5f6f32d1c3a13bfd87e83c63c982d996d5` |
| parent | `0c2c855b7ab9a1f9282570065c078d50e6217a75` (TIP) |
| tree | `91e45081551e1a665e3192528d2fe0212e187d54` |
| file | `tools/landing/manifests/t3-trail-ledger.toml`: 456 lines, 22,777 bytes, sha256 `3426ef80f3cab60b` at the head; `git diff --numstat TIP head` → `8 22` |
| message | msgs/manifest.txt, byte-equal to the commit's message (`git cat-file commit HEAD` body, `cmp` → equal); one line and the brief's two trailer lines |

Revert, should root want it (nothing reached origin): `git -C <F>/clone reset --keep 0c2c855b7ab9a1f9282570065c078d50e6217a75` on the checked-out branch.

What moved (scripts/apply_8037.py, each span asserted once on its TIP line; evidence/apply.txt; no cut sentence quoted here):

| label | TIP line | what went |
|---|---|---|
| C1 (8026 B1) | man:422, door 7266 A1 | the clause after `noted`, 45 characters; the disposition is now `noted`, which the engine's field rule takes (`check` exit 0, W-2) |
| C2a | man:198 `merge_note` | the clause pointing at the header comment, 39 characters (it became false when C3a cut the paragraph it points at) |
| C2b | man:392, door 7221 A6 | its last clause, 25 characters |
| C2c | man:428, door 7266 A2 | the clause after `left with the hand`, 37 characters |
| C2d | man:440, door 7266 A4-A5 | its relative clause, 26 characters |
| C3a (8026 A2) | man:6-20 | the header's branch paragraph and who-made lines, every one a comment line (asserted), lines 6-19, and the empty comment line 20 after them, so one separator stays: 1,373 characters with their line feeds |
| C3b (8026 A4) | man:184 `what_it_is` | the sentence beginning "This branch re-words", 334 characters; the field's remaining text is paragraph one and the sentence on where the rows end, and `check` passes |
| E1 (engine field) | man:140 | `final_maker`'s path, `prep-r4-8021` → `prep-r5-8037`; sha256 stays `"at-dry"` |
| E2 (engine field) | after man:154 | one lane row for maker 8021's report, pinned at `fb9c9e261a33dc2c999b3c9abdaa8e9337952aab921ae342c84907f35e0bbbde`, after 7271's row, the form 8021 gave 7271's |

8021's report goes in the lane by the lane test, as 8021 placed 7271's (evidence/place-8021.txt, evidence/lane-screens.txt): H's REC copy 42,831 bytes, sha256 `fb9c9e261a33dc2c…`, the brief's value; its body after the header line and one empty line `cmp`-equal to W/8021/FINAL.md; main's `carry.report` reads `maker 8021 round 4`, last `Status: COMP…`; `carry.guard` passes; its carried form under the shipped and the M-set copies of the screen, on 23 founder files, `classes {'PRIOR': 4}`, `NEW at []`, private lines 0, each.

Nothing else moved for an advisory: 8026's A1, A3, A5, A6 and A7 stand as they are.

## Item (2): the class of B1, swept

Every disposition and hand sentence of the manifest that states a byte fact about this branch, each tested from the head its door read to my head, and over the whole branch from M where the clause can be read that way (scripts/classtest_8037.py; evidence/classtest-tip.txt at TIP, evidence/classtest-head.txt at the head, equal but for the object count). Door heads, from each door's own report in H's REC: 7142 `f27b2dbb4`, 7181 and 7185 `bda876346`, 7215, 7221 and 7222 X, 7266 P.

| line | the sentence, in my words | test | result | kept or cut |
|---|---|---|---|---|
| man:422 | 7266 A1: the trail row that door read keeps its bytes | T1, fields of row 32 at P and at the head; `git log P..head -- exchange/T3_TRAIL.md` | `fields moved … ['prev']`; commits `e26b03cdd`, `888e55020` | cut (C1) |
| man:428 | 7266 A2: that row's act keeps its bytes | T2, row 14 at P and at the head; at `bda876346` and the head; man:308 and :320 | from P: `['prev']` moved, the act equal; over the branch: `['captured', 'act', 'prev']` moved, and man:308/:320 say this branch re-words row 14's act. True only on one reading | cut (C2c) |
| man:392 | 7221 A6: no test byte moves here | T3, `git diff --name-only X head -- packages/spine/tests`; the same from M; the unit's two test blobs against X | 9 paths from X (the base moved under the replay); the unit's `test_check_landing.py` and `test_t3_trail.py` from M; those two blobs equal X's (8026 item 1). True only on one reading | cut (C2b) |
| man:440 | 7266 A4-A5: no byte here moves the text the engine and the bridge write | T4, `git diff --name-only M head -- tools/landing`; `*.py` commits since P; the cited lines in my dry against 8026's dry over TIP | the manifest alone; `*.py` none; land-msg's lines naming the oracle's verdict or Landing-Basis `equal True`; log-entry's such line (the door's log:6) `equal False`, its other sentences carry the records words this manifest drives. True only on one reading | cut (C2d) |
| man:198 | merge_note: the header comment says the commits were made again | grep of the head's header comment after C3a | the paragraph it points at is gone | cut (C2a) |
| man:198 | merge_note: each original commit made again, one for one, on the merge base; the unit's register lines after main's, unchanged | `git merge-base N head`; the replay proof 8021 and 8026 ran over commits my commit does not touch (`REPLAY PROOF: rows 265 OK 265 MISMATCH 0`, W/8021/FINAL.md, W/8026/FINAL.md item 1); my dry's register line | `2f2f1ef9f…`; my parent is TIP; dry: `main's file whole, then the unit's 14 lines over 2f2f1ef9f whole, no line dropped` | kept |
| man:458 | 7266 A8: no byte of that test comment moves here | T5, `git diff --name-only M head -- packages/spine/tests/test_landing_engine.py` | none | kept |
| man:362 | 7221 A1: the sentence kept as it stands, at the two places named | T6a, `evals/check_landing.py` lines 1089-1093 at X and at the head; T6b, X's register line 2267 in the head's register | `equal X vs head True`, `holds the quoted sentence True`; X:2267 holds the door's span `True`, present once in the head's register, at line 3264 | kept |
| man:368 | 7221 A2: the clause that door offers is not made here | T7, the file's blob at X and P8; commits P8..head on it; 8021's cut-only proof over P8..TIP (8026 item 2) | blobs equal `True`; one commit, `20018efdd`, deletions only (`CODE … code tokens new 0 removed 0`) | kept |
| man:344 | 7215 A4: that tree is no object this branch adds, as this prep's report measures | T8, `git rev-list --objects M..head` for `9ae50f2a967d6d975b42623162bee2a02336765c` | `0` among 324 objects; this row is the measure | kept |
| man:278 | 7142 A9: the thirty-second row, which this branch adds | T9, row count at `f27b2dbb4` and at the head | `30` and `32`; row 32 absent at that head | kept |
| man:308, :320 | 7181 A7, 7185 A4: this branch re-words the acts of rows nine and fourteen | T10, rows 9 and 14 at `bda876346` and at the head | row 9 `['captured', 'act']`, row 14 `['captured', 'act', 'prev']` moved; over the branch the re-wording commits are on its log | kept |
| man:350 | 7215 A7: the same, and the branch adds a thirty-second row | T10 from X | the same fields moved; row 32 not at X | kept |
| man:189 | what_it_does_not_do: no product code, member word, route, migration or setting, no sealed path | T11, `git diff --name-status M head` | the unit's 9 paths (door.yml, the map, the checker, the verifier, the register, the trail, two tests, the manifest); none a product path or a sealed path | kept |
| man:21-22, man:470 | each save opens with the one line, then an empty line, then the report's bytes unchanged; 7266 A10 | scripts/saves_8037.py over the stand-in hand (H's 36 saves); scripts/save_8037.sh on mine | 36 of 36 `head-form True blank True body==FINAL True`, each lane pin `True`; mine `blank True body==FINAL True` | kept |
| man:24-26, man:464 | the lane's screen sentence; 7266 A9 | the 13 lane saves' and 8021's carried forms under both copies, 23 founder files (evidence/lane-screens.txt) | `done 02:33:50Z rows 28 rows-with-NEW 0`; guard passes on each | kept (one note in For root) |
| man:446 | 7266 A6: ids in the saved reports stand as their writers wrote them | the saves' `body==FINAL` | `True` on every save | kept |

Read and left outside the class, since none states a byte fact about this branch: the dispositions whose words are `this prep cures nothing here` (a claim about the prep's response, not about bytes), 7206 R1-R3, 7215 A1-A3/A5-A6 and A8-A9, 7221 A3, A4-A5/A7 and A8, 7222 A1 (its clause about the base is that door's measure of the base), 7222 A2-A6 and A7-A8, 7266 A3 and A7; the title, `what_it_is` paragraph one, `checker_moves` and the cites' `what` (claims about what the unit adds, read TRUE by 8026, item 4).

## The witnesses

**W-1 scope.** `git diff --stat TIP head` → ` tools/landing/manifests/t3-trail-ledger.toml | 30 ++++++++--------------------`, ` 1 file changed, 8 insertions(+), 22 deletions(-)`. `tomllib.load` → `toml ok`. The cut-only program (scripts/cutproof_8037.py, 8021's with the allowed spans re-pointed to item (4); evidence/cutproof.txt): `CUT-ONLY tools/landing/manifests/t3-trail-ledger.toml: opcodes {'equal': 24, 'delete': 7, 'replace': 2, 'insert': 1}; deleted 1879 characters; other opcodes 3`, the three being `replace 1->1 at head line 125: final_maker path`, `replace 2->2 at head line 125: final_maker path`, `insert 0->167 at head line 140: lane row for 8021's report`; `CUT-ONLY: paths 1 MISMATCH 0`; `CODE: files 2 MISMATCH 0`; rc 0. The 1,879 characters are the seven spans of the table above (45+39+25+37+26+1,373+334). Red control (evidence/cutproof-control.txt): the head's manifest with three words added to the cured disposition, fed as the head side: `replace 1->1 at head line 408: NOT ALLOWED` (and two more such rows), `CUT-ONLY: paths 1 MISMATCH 3`, rc 1.

**W-2 check and dry**, under N's engine (`<F>/fresh`'s `tools/landing`), the manifest from the head's tree (`cmp` with the head's blob: equal), the stand-in hand <S>/hand holding H's REC's 36 `*-T3-TRAIL-LEDGER-*` saves and my own save (scripts/standin_8037.sh, evidence/standin.txt: `ii main fb2d71cece74a3f725899b04d9ed0ff7cddb486b parents d8cb12a7d76a47a5f94ee14ed3082e9d806d3657 paths [exchange/CHECKER_CHANGES.md ] … porcelain 0`, `i main d8cb12a7d76a47a5f94ee14ed3082e9d806d3657 fresh porcelain 0`). On a draft save of this report (227 bytes, sha256 `bb3a00ee7448ef64…`; carry.report `maker 8037 round 5`, guard passes):
- (i) N: `CHECK: every pre-merge refusal passed for T3-TRAIL-LEDGER on main at d8cb12a7d; register entry 47 is next; nothing written`; `PACKAGE 31a228c8ad8fe170 — the texts are in <S>/w2/w2-pre-i-out; …`.
- (ii) N plus one entry: `CHECK: every pre-merge refusal passed for T3-TRAIL-LEDGER on main at fb2d71cec; register entry 48 is next; nothing written`; `PACKAGE 678bc35cb6bade34 — …`.
- The dry's merge lines: `exchange/CHECKER_CHANGES.md: main's file whole, then the unit's 14 lines over `2f2f1ef9f` whole, no line dropped; a generated landing note numbers the entry`; `ARCHITECTURE_MAP.md: main's side, then regenerated by the tree's own `tools/archmap.py`; 1 row(s) the unit added kept`. The both-sides set (`comm -12` of `git diff --name-only M N` and `M head`; evidence/both-sides.txt): `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md`, each with its `[[merge.file]]` row.
- Hand-fed (scripts/handfed_8037.py; evidence/handfed-pre.txt): `w2-pre-i-out: hand-typed fields read 91; absent from a text []`, the same for ii; the two dries differ only in generated words (DRY-STAMP.json's main, package and digests; the provisional-entry list `47,` → `48,` with the stand-in's entry added, in the banners, the log entry and land-msg; land-msg lines 17 and 114); the eight READMEs byte-identical.
- The PACKAGE lines from dries over this report's real save cannot be in this report (a report cannot hold the digest of its own save): they are in W/8037/COMPLETION.json, from scripts/complete_8037.sh run after this file was final: the save's bytes and sha256, both CHECK and PACKAGE lines, main's carry reading of the save, the hand-fed lines, the screens' last line and any row with a NEW run or a private line, the origin read and this file's sha256.

**W-3 the screens**, `r241_6509.py` (sha256 `52c7294d196ffd55…`, run unchanged, "shipped") and its M-set copy (scripts/r241_6509_mset8037.py, `cmp`-equal to 8021's, its one changed line `M =`), file mode, against main N, corpus 23 founder files (`ls W/6319/FOUNDER-*.md | wc -l` → `23` at 02:25:31Z):
- my commit message, before the commit: `classes {}`, `NEW at []`, private lines 0, each copy; the manifest as committed: `classes {'PRIOR': 12}`, `NEW at []`, private lines 0, each copy (evidence/precommit-screens.txt, `done 02:43:48Z rows 4 rows-with-NEW 0`);
- over the draft dries (scripts/screens_8037.sh; evidence/screens-pre.txt): every text of both dries (land-msg, its dry copy, log-entry, banner, banner-wrapped, DRY-STAMP.json and the eight READMEs), each dry's banner-wrapped joined, each dry's land-msg with the bridge paragraph joined before the trailer block (scripts/join_8037.py: the disclosure as `W/6319/tools/bridge_a44.py` builds it from line 160, sha256 `27b94fe59ce5eeda…`, its tree, capture and web values as placeholders), the manifest as committed, my message, 8021's carried save and my draft save's carried form: 36 files, `done 03:03:09Z rows 72 rows-with-NEW 0`, every row `NEW at []` and private lines 0. The rows over the final dries and the real save are in COMPLETION.json.
No span was printed or quoted.

**W-4** (scripts/w4_8037.py over `git -c core.quotePath=false diff -U0 M head`, by hunk position; evidence/w4.txt): `W-4 2f2f1ef9f..7ec54e5f6: added lines 1831; added lines beginning with a plus sign 0; quoted-path header lines 0`. The 1,831 equals `git diff --numstat M head`'s added total.

**W-5 the A3 scan** (`python3 -I W/6319/tools/push_scan.py <F>/clone N head <F>/clone N`, sha256 `9e80d041a1f4b4c9…`; evidence/a3scan.txt): `push set d8cb12a7d..7ec54e5f6: 324 objects {'commit': 45, 'tree': 185, 'blob': 94}; commits 45`, `walled paths: 0`, `hits by class: {'person-data:email': 45}`, `scanrc=0`. Classed (scripts/a3class_8037.py; evidence/a3class.txt): 45 of 45 messages `email hits 1; without its Co-Authored-By lines 0; Co-Authored-By lines 1; every such address in the engine's trailer set True`: every email hit a Co-Authored-By trailer; no address printed.

**W-6 modules**, serially, on `<F>/merged` (merge commit `f93aa882e680c5b525f2d77cb967ef48a0f497cd`, parents N and the head, tree `41e1f04344ff…`; the register resolved by the manifest's rule, N's file whole then the unit's 14 lines over M; the engine's generated landing note absent; `python3 -I -B <F>/merged/tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`; its manifest `cmp`-equal to the head's), by scripts/w2tests_8037.sh driving scripts/run1_8037.py (marker and oracle polled; my two containers removed before and after each), SPINE_TEST_WORKER=8037, `PYTHONDONTWRITEBYTECODE=1`. `test_landing_engine`'s classes are `Stub` (line 86) and `LandingEngine` (line 644); only `LandingEngine` reads the manifests folder (`:792`, `:811`, `:813`'s `rglob` over `tools/landing`), so it is the class run. The oracle count read `0` and the marker was absent before the launch.
- `test_t3_trail`, 3.12 venv (W/6406/venv312): `Ran 17 tests in 0.160s`, `OK`, `exit 0 wall 5.4s` (runs/test_t3_trail-py312.log).
- `test_landing_engine.LandingEngine`, 3.12 venv: `Ran 127 tests in 1517.153s`, `OK`, `exit 0 wall 1522.3s` (load1 294.84 at its start; runs/test_landing_engine.LandingEngine-py312.log). It loads every real manifest, this one among them.
- `test_t3_trail`, macOS 3.14.3: `Ran 17 tests in 0.050s`, `OK`, `exit 0 wall 5.1s`.
- Driver: launched 02:44:47Z on the merged tree above, `done` 03:10:17Z (runs/w2tests.txt); containers named for 8037 after it: `0`. No red, so nothing was re-run.
- Carried from W/8021/FINAL.md, input bytes unmoved: `test_check_landing` (`Ran 103 tests … OK`) and `test_landing_control` (`Ran 46 tests … OK`). By grep, neither names `CHECKER_CHANGES`, `manifests`, `tools/landing`, `ls-files`, `rglob` or `os.walk`; test_check_landing names `exchange/T3_TRAIL.md` (twice). `git diff --name-only TIP <merged>` (evidence/tip-vs-merged-paths.txt, 28 paths) holds neither module, nor `evals/check_landing.py`, nor `exchange/T3_TRAIL.md`. That their imports reach nothing else among the 28 is my reading of their import lines, not a trace.
- Not carried and not run: `test_fictional_register` walks the tracked tree by `git ls-files`, so it reads the manifest, whose bytes moved; `test_pii` imports `packages.spine.understand`, whose imports I did not trace against the 28 paths main and this commit move (main moved `packages/spine/intake/*` among them). The brief allows only the modules above, so these two are for root (below).

**W-7 the save**: W/8037/saves/M-T3-TRAIL-LEDGER-prep-r5-8037-report.md, made by scripts/save_8037.sh after this file was final: its first line `*Saved verbatim from the report of maker 8037 on T3-TRAIL-LEDGER; nothing below this line is added or removed.*`, one empty line, then this file's bytes unchanged; the script prints `blank True body==FINAL True` and copies it into the stand-in hand (`cmp` equal). Its bytes and sha256 are in COMPLETION.json, since a report cannot hold the digest of its own save. Root copies it into H's REC.

## For root

1. **A later landing must re-measure:** `check`, a fresh dry and a fresh ruling-241 screen on the main of its hour (my dries are on N and on N plus one entry, where the unit lands as entry 47); the both-sides set by the two name lists; every lane save on the newest corpus (23 founder files here); and this report's real save is the final maker's pin.
2. **Not run by me:** `test_fictional_register` and `test_pii` on the merged tree (W-6). CI and the Linux leg: not run; only CI decides on 3.12 Linux.
3. **One lane note, not cut:** door 7222's carried form holds one line that the private-path count reads as a home path and a tilde path (`paths: home-abs 1 tilde-slash 1`, evidence/saves-tip-manifest.txt); 8026 (item 7) read that line masked as one that counts such paths, quotes their prefixes and finds none. The header's lane sentence (man:24-26) says the lane holds no home or temporary path. I did not move it: it is no byte fact about this branch, and no door has ruled it false; a strict reader may.
4. **Declined or left:** C3b's remaining sentence ("The rows end at the thirty-second, …") stays; I read it as standing whole after paragraph one. The class sweep keeps the positive "this branch re-words / adds" clauses (man:278, :308, :320, :350): each is true from its door's head and true of the branch's log; a reader who takes "re-words" against main, which never held the rows, reads 8026's A4 in them.
5. **KEEP-BRANCH:** `claude/t3-prep-7249` and `claude/t3-trail-ledger-7026`. My commit lives only in `<F>/clone`, my stand-ins and `<F>/merged` until root pushes.

## Slips

1. My first commit, `3bf0a3a631fc6cd1af7a3edefd477893a066c26f`, lacked the cut C2d: its test (T4's line comparison) returned after the commit. Nothing had left my clone; I kept that object under the local ref `refs/attempts/8037-first`, reset the local branch to TIP, re-applied every cut with C2d added, re-screened the message (re-worded from four clauses to five) and the manifest, and committed the head above. The module driver that had started on the first commit was stopped by its own PIDs (its first module, `test_t3_trail`, had passed; its logs are under runs/first-attempt/) and relaunched on a merge of the new head; my containers read 0 at the stop. My first check and dry ran on the first commit too (both exit 0); their output folders were overwritten by the dries on the head, which W-2 reports.
2. My first red control for the cut-only program inserted no new character (its new words were a subsequence of TIP's), so it read green; I replaced it with a real insertion, which reads red (W-1).
3. One `echo` of a bare run of equals signs failed under zsh's `=` expansion; it printed an error and ran nothing.
4. The A3 scan of the first commit ran and read the same classes (`scanrc=0`, 45 email hits, all trailers) before it was replaced; W-5 is the scan of the head.

COMPLETE
