*Saved verbatim from the report of maker 8018 on LEDGER-FORM; nothing below this line is added or removed.*

#8018 — MAKER, ledger-form-cut: one cut-only commit `8bf496e1c` on `claude/ledger-form-cure-7269` over `5ea06af77`; the cut list applied, the sweep's four E cuts and one more narrowing, maker 7298's report pinned in the lane, this report the final maker; no code token moved

**COMPLETE. Every byte my commit changes is a deletion inside the edit scope, except the two record fields. `check` and `dry` pass on main as it stood when I read it last before this report (it moved once during my work) and on a stand-in with one more register entry. No code token moved: both code files are AST-equal to T and T0 with docstrings aside. Every text, manifest, message and carried save screened before this report was saved reads NEW 0; the real-save screens, run after, are in COMPLETION.json. Nothing is pushed to origin and nothing is landed.**

Worker 8018 (Opus 5.5, high), stream L, under root 6319. `shasum -a 256` of the brief printed the value I was given before I read it. STARTED records `2026-11-09T21:29:51.205935+00:00`; mandatory stop 02:29:51Z. Every time is UTC from `date -u` or a script's own stamp.

Notation. W is the reviews folder; H the hand's checkout, read only. `<F>` is my folder `ledger-form-cut-8018` under the worktrees folder: `<F>/clone` (my fresh clone, which holds the branch), `<F>/fresh` and `<F>/fresh-ii` (the dries' clones), `<F>/origin-i.git` and `<F>/origin-ii.git` (local stand-ins), `<F>/merged` (the merged tree), `<S>` = `<F>/s` (the stand-in hand and the dries' outputs). `scripts/`, `evidence/`, `runs/`, `msgs/`, `saves/` are relative to this report's folder. M0 `2f2f1ef9f`, P `f9d79f4f2`, S `c2f408499`, T `18f60aee6`, T0 `5ea06af77` (my parent), TIP `8bf496e1c` (mine). man:n, reg:n, tle:n, mg:n are lines at T0 as the brief defines them; tip:n is a line of the same file at TIP. "shipped" is `W/6509/scripts/r241_6509.py` (sha256 16 hex `52c7294d196ffd55`, as the brief read); "M0-set" is `scripts/r241_6509_mset8018.py`, a byte copy of 7298's M-set copy (16 hex `61a8c0b275d584e2`), which differs from the shipped copy in its M line alone (`diff`: one line), set to `2f2f1ef9f`; "M1-set" is `scripts/r241_6509_msetM1_8018.py`, the shipped copy with its M line alone set to `477305100` (`diff`: one line). M1 is `4773051004353b43886a56cd9a52ea9c5c6dd847`, main as I read it at 22:53:01Z.

This report quotes no sentence any door or the precheck refused or read two ways; each is named by its location and its length in characters.

## M, at start and at finish

- Start, 21:30:11Z (`evidence/lsremote-start.txt`): main `2f2f1ef9f1f56589470fb041146738baefaf373d`; `claude/ledger-form-cure-7269` `5ea06af772f864f1309b164a9280ad45afcc7a34` (T0); `claude/ledger-form-7248` `18f60aee63cb9513bf4cd1946df7c73c84b8ad05` (T).
- At 22:53:01Z, after the modules (`evidence/lsremote-mid.txt`): **main had moved to M1** `4773051004353b43886a56cd9a52ea9c5c6dd847`, one single-parent commit over M0 (a protection landing in the engine's `land:` form); both branch names unchanged.
- What M1 moved (`evidence/main-moved.txt`): 19 paths; of the unit's five paths only the register, and M0's register is a byte prefix of M1's; no rulings-named file; in `tools/landing` only another unit's manifest. So the brief's stop does not fire, and I re-ran on M1 every step the brief binds to M: the stand-ins, the A3 scan, `check` and `dry`, the hand-fed, B1 and part measures, the merged tree and bridged messages, and (with the real save) every text screen under the M1-set copy. The draft-save screens below were run on M0's corpus before main moved.
- Finish: the read after my last step is COMPLETION.json's `main_last_read` and `evidence/lsremote-finish.txt`.

## The branch

`claude/ledger-form-cure-7269` in `<F>/clone`, exactly one commit over T0. **Pushed to origin: nothing.** My two local stand-ins hold the head by `update-ref`, after the A3 scan.

| | |
|---|---|
| head | `8bf496e1c5be78b351b181036e2b11f5d6aa04a5` |
| parent | `5ea06af772f864f1309b164a9280ad45afcc7a34` (`git rev-list --parents -n 1`) |
| message | `msgs/commit.txt`, screened in file mode under both copies in a step before the commit, `{} []` each (`evidence/msg-screen.txt`); the raw committed body equals the file byte for byte (`raw-commit-body-byte-equal`); it ends with the brief's two trailer lines |

Base proofs (`evidence/contains.txt`): the clone was made from GitHub with H's common store as `--reference`; fetching origin's two names printed `fetch cure-7269: 5ea06af772f864f1309b164a9280ad45afcc7a34` and `fetch 7248: 18f60aee63cb9513bf4cd1946df7c73c84b8ad05`. `git rev-list --parents M0..T0`: four rows, one parent each (T0 on T, T on S, S on P, P on M0). `git for-each-ref --contains P` over the clone's 554 remote refs names only `origin/claude/ledger-form-7248` and `origin/claude/ledger-form-cure-7269`; `missing objects among remote refs: 0`. The local branch was made at T0 by `checkout -b`; no rebase, no amend, no cherry-pick.

**Files changed** (T0 to TIP, `git diff --numstat`; sha256 of the file at TIP, 16 hex):

| path | added, removed over T0 | lines at TIP | sha256 (16) |
|---|---|---|---|
| `exchange/CHECKER_CHANGES.md` | +0 −7 | 3265 | `2df2ee4850e21c27` |
| `packages/spine/tests/test_landing_engine.py` | +2 −2 | 3079 | `3e674cfa8a782c43` |
| `tools/landing/manifests/ledger-form.toml` | +16 −59 | 290 | `779ab668545fc7ee` |
| `tools/landing/merged.py` | +1 −1 | 165 | `318e629983f1474f` |

## THE CUT TABLE

Applied by `scripts/cut_8018.py`, which deletes each span only if it occurs exactly once, reading every span from T0's bytes before any cut (`evidence/cut.txt`); the register's spans are searched only from the entry's heading on. Lengths are the characters deleted. "tip:" gives where the narrowed line stands at TIP, or the TIP line after which removed lines stood.

| item | ground | applied | at T0 | at TIP | chars |
|---|---|---|---|---|---|
| 1 | B1 | applied, inside the E1 deletion of the whole records paragraph | man:37-43 | removed, after tip:9 | (in 1,332) |
| 2 | B3 | applied | man:123 | tip:80 | 222 |
| 3 | B3 | applied: each disposition now ends at its class | man:201, :207, :249, :273, :285, :321 | tip:158, :164, :206, :230, :242, :278 | 130, 178, 145, 90, 78, 107 |
| 4 | B4 | applied, the whole bullet | reg:3262 | removed, after tip reg:3259 | 698 |
| 5 | B3 | applied, the three sub-bullets | reg:3266-3268 | removed, after tip reg:3262 | 1,330 |
| 6 | B2 | applied | tle:12 | tle:12 | 25 |
| 7 | B5 | applied, with its following comment line | man:7-15 | removed, before tip:7 | 928 |
| 8 | A2 | applied, with its following comment line | man:20-25 | removed, before tip:7 | 465 |
| 9 | A3 | applied, with its following comment line | man:16-19 | removed, before tip:7 | 336 |
| 10 | A4 | applied: the basis and merge paragraphs with their separating comment lines; the `[deps]` comment (`check` admits the bare table: CHECK passed on all four dries); the merge note's two closing sentences | man:45-51; man:62-63; man:133 | removed after tip:9; removed after tip:19; tip:90 | 585; 135; 216 |
| 11 | A6 | applied, three clauses | man:171; man:255; man:309 | tip:128; tip:212; tip:266 | 82; 47; 60 |
| 12 | A7 | applied, with one of the two blank lines its removal left adjacent | reg:3258-3259 | removed, after tip reg:3257 | 367 |
| 13 | A8 | applied; the section comment keeps its tag and rule | tle:3032 | tle:3032 | 78 |
| 14 | A9 | applied, both | man:118; mg:155 | tip:75; mg:155 | 64; 76 |
| 15 | B5's last clause | applied, inside the E1 deletion | man:34-37 | removed, after tip:9 | (in 1,332) |
| E1 | A54 rule 4 (a copy of what the lane rows hold) and rule 2 (it names prechecks and doors) | applied: what items 1 and 15 left (the lane-order sentence) went with them, the whole paragraph and its comment line | man:31-44 | removed, after tip:9 | 1,332 |
| E2 | A54 rule 2 (a later act of the hand and of the dry) | applied; the final-maker sentence now ends at the manifest, and the deletion spans two line breaks, so T0's man:26 and the tail of man:28 join as tip:7; the save-form sentence stays, since my save keeps that header (W-5's glob table: `head-form True` on all ten saves) | man:26-28 | tip:7 | 127 |
| E3 | A54 rule 2 (a door's question) | applied | man:86 | tip:42 | 54 |
| E4 | A54 rule 4 (a later step; a copy of the heading's own provisional label) | applied: no tool reads the bullet (`git grep` of its label over `tools`, `evals` and the test folders: 0), and `check` passed on all four dries without it | reg:3272 | removed, after tip reg:3265 | 91 |
| S1 | the orphan re-read: with the italic line gone (item 12), the clause after item 11's cut spoke of a line no longer in the tree | applied, a further narrowing of 7279 A2's disposition | man:171 | tip:128 | 44 |
| A10 | the catalogue's count line | declined, as the lead read it: the file is outside my edit scope, and cutting its last sentence would let the kept sentence before it read falsely, in the way door 7282's A1 named | `tools/landing/CATALOGUE_MAP.md:11` | unchanged | 0 |
| A11 | the method name and P's message | declined: the name is a code token (W-3 holds it unchanged) and P's message is an earlier commit's; no cut reaches either | tle:3047; P | unchanged | 0 |
| A12 | the bridge paragraph | declined: it is the installed tool's text, not this unit's | `W/6319/tools/bridge_a44.py:163-170` | unchanged | 0 |
| A1, A5, A13 | no cut item | declined: A1 is the trade-off the precheck reported and did not grade; A5 is true and stays true; A13's final-maker move is the records field below | — | — | 0 |

Totals (W-2): 25 hunks, 69 lines removed, 19 added; of the added, 16 are removed lines with spans deleted, one is the joined E2 line, and two are the record fields (16 + 1 + 2 = 19).

### What the sweep kept, and why

The program's population at T0 is 132 sentences (`scripts/w1_8018.py`: the manifest's comment paragraphs, its title, basis statement, cites' words, substance fields line by line, 33 dispositions, the register entry's non-empty lines, and the comments and docstring lines the unit added in the two code files over M0), of which 43 hold a term of the A54.3 scan. The precheck's 140 holds 8 bridge sentences and 3 catalogue sentences outside my edit scope; over the same scope it counts 129, and my program counts 132, so the floor holds. At TIP the population is 88 sentences and 20 term hits, each classed by digest (`scripts/w1_classes_8018.py`):

- ENGINE-FIELD (4): the basis statement (ruling 64's gloss against its cite; `[basis]` stays); the `revert` field and the register's two Revert sentences, in the reviewed-reversal form, byte for byte.
- DECISIONS-ROW (14): dispositions that speak of their own row's door against that door's cited advisory: 7262 A1 and A3, 7279 A1, A2 (narrowed), A3 and A5, 7282 A1, A5, A6, A7 and A9, 7283 A2 (narrowed) and A3, 7295 A1.
- BEHAVIOUR (2): the register's checker-moves sentence on the catalogue's row and count line; the refusal test's docstring (its interpreter-version clause, true as scoped).

Kept, tested, with no term hit: man:4-5 (tip:4-5), the tip rule, true by `check`'s own reading of `--tip`; the merge note's first two sentences; `checker_moves`, which the cites of ruling 64 require; `what_it_does_not_do` item 3 and reg:3270 (tip reg:3264), the ordinary path; the register's ceilings heading (reg:3265, tip reg:3262) over its one remaining item (reg:3269, tip reg:3263): the executable-bit item is a behaviour of `shutil.copyfile` and was measured (maker 7258's report, its row E, `W/7258/FINAL.md:122`), so the heading stays true over what remains under it.

### The orphan re-read

Each changed paragraph was read again joined (W-1's population joins every comment paragraph and docstring before it splits):

- The manifest's header (tip:1-9): the title comment, the tip rule, and the final-maker paragraph with its save-form sentence. The final maker's sentence names whose report it is and holds at TIP (this commit heads the branch and touches the manifest; `final_maker` names my save). No paragraph now refers to a removed one.
- `[deps]` stands as a bare table; `check` passed on all four dries.
- The six dispositions of item 3 now read as the class alone; no other row leans on them. 7279 A2 lost its last clause (S1). 7283 A2, after item 11, keeps the door's measured ceiling under one git setting, which W/7283/FINAL.md:25-29 holds. 7295 A2, after item 11, keeps the engine's date rule (`tools/landing/__main__.py:116-117` at M).
- The register entry (tip reg:3256-3265): heading, the disclosure bullet, what changed, witnesses, checker moves, the ceilings heading with one item, what it does not do, Revert. "What it does not do" keeps its scope clause naming the two variables; it is true as scoped, and nothing it points to was cut.
- tle:11-12 and mg:154-155 each end at a full stop; the H32 section comment keeps its tag.

## The records fields

- **Maker 7298's report**: re-measured in H's REC, `M-LEDGER-FORM-prep-7298-report.md`, 51,298 bytes, sha256 `89604261252878ea7670375ae28e602ab6e81157728ef364f8ff38806816d5f2`, byte-equal to `W/7298/saves/` (`cmp`). Its carried form under both copies: NEW 0 under the shipped copy and 0 under the M0-set copy, 7 PRIOR rows, 0 private-path lines (`evidence/e2-draft.txt`); main's `carry.guard` passes; `carry.door_of` reads `('7298', None)`. By the rule 7234 took it goes in `lane`, pinned, with no `last`, directly after 7269's row (tip:64).
- **The final maker**: `final_maker = { path = "exchange/session-2026-10-11-claude/M-LEDGER-FORM-cut-8018-report.md", sha256 = "at-dry" }` (tip:59). `carry.door_of` reads `('8018', None)`; the glob `*-LEDGER-FORM-*` matches it (`evidence/door-of.txt`).
- **No other row** is added and no decisions row moves: `scripts/cover_8018.py` over the five W reports, `reports 5 ; ids in the reports 33 {7262: 4, 7279: 5, 7282: 9, 7283: 9, 7295: 6} ; ids in the rows 33 ; rows 33`, `missing [] extra [] duplicated []`; `scripts/coverage_8018.py` over the stand-in hand's door saves, each door `missing [] extra []`, `ids in reports 33 ids in rows 33 rows 33` (`evidence/cover.txt`).
- **The records lane's part**, with the draft save (`scripts/partbytes_8018.py`, `evidence/partbytes-draft.txt`, `evidence/partbytes-m1-draft.txt`), on all four dries: `part 1: files 9, in the hand 355,672 bytes, its diff as part_bytes counts it 375,530 bytes (reserve 8,000 included), threshold 400,000`. Under the threshold, so the stop does not fire. The final maker's save is not in this part: the engine carries it in the code pull request.
- **The glob check** (`scripts/saves_8018.py`, `evidence/saves-draft.txt`): `named outside the glob []`, `glob matches 10 lane 9 held 0`, `glob - rows [] rows - glob [] final in glob True final exists True`; every save `head-form True blank True`, each lane save `pin True`, each door row's `last` equal to what `carry.report` reads. The stand-in hand holds byte copies of REC's nine `*-LEDGER-FORM-*` saves (`evidence/rec-copies.txt`, `cmp` equal) and my save; no name holding the precheck's number stands there (`any holding 8006: False`).

## The witnesses, each on TIP

- **W-1, red then green** (`scripts/w1_8018.py`, `evidence/w1.txt`; labels and digests only):
  - `W-1(a) at 5ea06af77: rows 28 GREEN 0 RED 28`; `W-1(a) at 8bf496e1c: rows 28 GREEN 28 RED 0` (one row per cut item and E item; item 3's six and item 11's three are a row each).
  - `W-1(b) at 5ea06af77: sentences 132 term hits 43 by class {'BEHAVIOUR': 2, 'CUT': 25, 'DECISIONS-ROW': 12, 'ENGINE-FIELD': 4} CUT 25`; `W-1(b) at 8bf496e1c: sentences 88 term hits 20 by class {'BEHAVIOUR': 2, 'DECISIONS-ROW': 14, 'ENGINE-FIELD': 4} CUT 0`.
  - CUT hits at T0 per blocking row: B1 6 (man:32-43); B3 7 (7282 A2 and A3, 7283 A1, A5 and A7, 7295 A4, reg:3268); B4 2 (reg:3262); B5 2 (man:7-14). B2's sentence (tle:12) holds no scan term, so the term scan gives it no hit; its cut row (item 6) is RED at T0 and GREEN at TIP. The advisory rows' hits: man:16-18 1, man:20-24 3, man:48-51 1, the cite 1, 7279 A2 1, 7283 A2 1 (6 + 7 + 2 + 2 + 8 = 25).
  - Controls: one cut span planted back in a scratch copy of TIP's text turns both parts red: the records paragraph, `rows 28 GREEN 27 RED 1` and `CUT 6`; one disposition clause, `rows 28 GREEN 27 RED 1` and `CUT 1`.
- **W-2, the delta proof** (`scripts/w2_8018.py`, `evidence/w2.txt`):
  - `name-status: ['M exchange/CHECKER_CHANGES.md', 'M packages/spine/tests/test_landing_engine.py', 'M tools/landing/manifests/ledger-form.toml', 'M tools/landing/merged.py'] all within the edit scope: True`
  - `BLOBS T0..tip outside the scope: rows 2060 MISMATCH 0; paths only at tip []; paths only at T0 []`; `walled subtrees equal 3 of 3 (43 walled names, compared by subtree only)`; `control: one wrong expected id: MISMATCH (rows 1)`.
  - `CUT-ONLY: hunks 25 removed lines 69 added lines 19; record fields added 2 of 2 (final_maker, lane row 7298); hunks refused []`. One hunk is tested over its lines joined, since E2's deletion crosses two line breaks: `hunk tools/landing/manifests/ledger-form.toml -7,22 +7: cut-only over the hunk joined (removed 22 lines, added 1)`; every other added line is its removed line with spans deleted. Control (one word planted in a scratch copy of the test module's changed lines): `hunks refused ['packages/spine/tests/test_landing_engine.py -12 +12', 'packages/spine/tests/test_landing_engine.py -3032 +3032'] CONTROL`.
  - `register: main's file at M0 a byte prefix of the tip's True; M0 lines 3254; first changed line 3258, entry heading 3256, at or after it True`.
- **W-3, the AST proof** (`scripts/ast_8018.py`, `evidence/w3.txt`):
  - `tools/landing/merged.py 5ea06af77..8bf496e1c: ast without docstrings equal; code tokens 2072 and 2072 equal; code tokens new 0`
  - `packages/spine/tests/test_landing_engine.py 5ea06af77..8bf496e1c: ast without docstrings equal; code tokens 32639 and 32639 equal; code tokens new 0`
  - Control (one code token changed in a scratch copy): `UNEQUAL ... code tokens new 1` for each file.
  - T to T0 and T to TIP, the same script: `ast without docstrings equal ... code tokens new 0` for both files at both, so the code doors 7282 and 7283 read stands unchanged at TIP.
- **W-4, the field rule before the commit** (`scripts/fieldcheck_8018.py` with main's engine, on the working manifest, `evidence/fieldrule.txt`): `FIELD RULE PASS rows 33`; control (one disposition given a carry word): `FIELD RULE REFUSED: [[decisions]] door 7295 A4 disposition says 'lane': a disposition or a reason may not assert a carry; the engine generates carry facts`. The committed manifest passed the same rule inside `check` on all four dries.
- **W-5, the proof**: main's engine (`<F>/fresh`, a fresh clone of main; its tools/landing on PYTHONPATH), my committed manifest, the stand-in hand of ten saves. **These lines are with a short labelled draft standing in for this report;** this file's bytes move the pin, and COMPLETION.json holds the lines with the real save, on M1.
  - On M1 (`evidence/dries-m1-draft.txt`): `d3 check exit=0: CHECK: every pre-merge refusal passed for LEDGER-FORM on main at 477305100; register entry 46 is next; nothing written`; `d3 dry exit=0: PACKAGE e5b7d1321d267734 — the texts are in <S>/w2/w2-d3-out; the signing door's report must quote this line.`
  - On M1's stand-in with one more register entry, `c75c94578` (one parent `477305100`, one path `exchange/CHECKER_CHANGES.md`, in the engine's `land:` subject form, `evidence/standin-m1.txt`): `d4 check exit=0: CHECK: every pre-merge refusal passed for LEDGER-FORM on main at c75c94578; register entry 47 is next; nothing written`; `d4 dry exit=0: PACKAGE 68f9043ad4510e1a — the texts are in <S>/w2/w2-d4-out; the signing door's report must quote this line.`
  - Earlier, on M0 and its stand-in `0c8496a50` (`evidence/standin.txt`, `evidence/w2-d1-*.txt`, `evidence/w2-d2-*.txt`): `d1 check exit=0: CHECK: every pre-merge refusal passed for LEDGER-FORM on main at 2f2f1ef9f; register entry 45 is next; nothing written`, `PACKAGE d81c7a2657dd5f53`; `d2 check exit=0: CHECK: every pre-merge refusal passed for LEDGER-FORM on main at 0c8496a50; register entry 46 is next; nothing written`, `PACKAGE a6fa417316c7b24e`. Clone porcelain 0 before and after every run.
  - Hand-fed (`scripts/handfed_8018.py`): on M1, `w2-d3-out: hand-typed fields read 50; absent from a text []` and the same for d4 (`evidence/handfed-m1-draft.txt`); on M0 the same for d1 and d2 (`evidence/handfed-draft.txt`). The four READMEs `byte-identical` in each pair; every line that differs is generated (the base's sha, the entry number and the landings list, the wrapped banner's line breaks, DRY-STAMP's base, package and digests).
  - Door 7083's B1 measure, each of the four dries: `own-words rulings-file cites 31, outside the law list 0`, `named outside the list []`, `outside list []` (`evidence/b1-d*-draft.txt`).
  - The code PR (`evidence/partbytes-m1-draft.txt`): d3 `... is 53,117 bytes, against the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it. The records lane: 9 reports in 1 part(s).`; d4 the same at 52,105 bytes. The records part, each of the four dries: `part 1: files 9, in the hand 355,672 bytes, its diff as part_bytes counts it 375,530 bytes (reserve 8,000 included), threshold 400,000`.
  - `evals/check_landing.py --base M0 --head TIP` (venv 3.12, `evidence/check-landing.txt`): `sealed set: ✓`, `append-only: ✓ 2 path(s) checked`, `digests: ✓`, `person-data: ✓ clean over 367 added line(s) in 5 file(s)`; `trailers: ✗ REFUSED 5 commit(s)`; `check_landing: ✗ REFUSED — check(s) 3`, `exit=1`: the KNOWN-ROOT refusal on a maker's head, and no other check refused.
- **W-6, the A3 scan**, before my head went to a stand-in, and again on M1 before the M1 stand-ins took it: `push set 2f2f1ef9f..8bf496e1c: 50 objects {'commit': 5, 'tree': 31, 'blob': 14}; commits 5` and `push set 477305100..8bf496e1c: 50 objects {'commit': 5, 'tree': 31, 'blob': 14}; commits 5`; each `walled paths: 0`, `hits by class: {'person-data:email': 5}` at the five messages, `scan exit=0` (`evidence/a3-scan.txt`, `evidence/a3-scan-m1.txt`). `a3class`, five rows each run, each `email hits 1; without its Co-Authored-By lines 0; Co-Authored-By lines 1; every such address in the engine's trailer set True` (`evidence/a3-class.txt`, `evidence/a3-class-m1.txt`). I wrote only to my stand-ins and my merged clone.
- **W-7, the screens**, on 23 founder files (`evidence/founder-count-start.txt`: 23, the newest A52's, modified Nov 5 14:48:06 2026 local time; 23 again at 22:53Z; the read after my last screen is in `evidence/founder-count-end.txt` and COMPLETION.json):
  - **`--textfile`, draft save, on M0's corpus** under the shipped and M0-set copies (`scripts/screens_text_8018.sh`, `evidence/screens-draft.txt`): every text of both M0 dries (land-msg, its dry copy, log entry, banner, wrapped banner, the four READMEs, DRY-STAMP), each dry's joined wrapped banner, each dry's bridged message and its paragraph alone, the committed manifest and my commit message: `done 22:45:46Z rows 56 rows-with-NEW-or-exit 0`, 28 items under two copies, every row exit 0, no NEW; 18 rows `{}`, 26 `{'PRIOR': 1}`, 12 `{'PRIOR': 2}`; the manifest, my commit message, both paragraphs and both DRY-STAMPs read `{}` under each copy.
  - **With the real save, on M1** under the shipped and M1-set copies: every text of both real-save dries, their joined banners and bridged messages and paragraphs, the manifest and my message: COMPLETION.json's `screens_with_real_save` (`evidence/screens-final.txt`).
  - **The bridged message** (`scripts/bridged_8018.py`, a copy of 7298's, which takes the `disclosure` expression out of `W/6319/tools/bridge_a44.py` by `ast`, from its line 163; that file's sha256 read `27b94fe59ce5eeda60b54622f03ec8246908efbcfba6e46b9fc92449d6b3468c`, as briefed): stand-in fields, my merged tree and a zero digest. On M1 the merged tree is `7844fb7d1e55`, made at TIP by main's own `merge.merge` at entry 46 (`evidence/merged-m1.txt`: `main's file a byte prefix True addition follows it whole True`, porcelain 0, `archmap --check exit 0`); on M0 it was `144d6e22e0dd` at entry 45 (`evidence/merged.txt`). Each dry: `disclosure chars 807 sentences 8 bridged lines 95 trailer lines 3 paragraph at line 91` (`evidence/bridged.txt`, `evidence/bridged-m1.txt`).
  - **Range M0..TIP** (`evidence/screens-range.txt`): under the shipped and M0-set copies, each `FAILING HITS: 1 | by class: {'BRANCH-MESSAGE': 1} | T1 1 T2 0 | messages 5`, **NEW 0**; the one row, by position, `BRANCH-MESSAGE message 1 (f9d79f4f2) line 3 len 12`, P's row, unchanged from the earlier doors' range rows; my message adds none. Under the M1-set copy, with the real save: `evidence/screens-final.txt`.
  - **Carried forms** of 7298's save and of my draft save (`scripts/e2_8018.py`, `evidence/e2-draft.txt`): 7298's row `NEW 0` under each copy, `PRIOR 7`, 0 private-path lines, guard passes, pin equal; my draft save's row `NEW 0` under each copy, guard passes; `saves 2 {'lane NEW': 0, 'lane priv': 0, 'lane guard': 0, 'pins': 1, 'pins equal': 1, 'source equal': 1}` (the draft is not FINAL.md, so its source column reads False). Both rows with the real save, under the M1-set copy: COMPLETION.json's `e2_with_real_save`.
- **W-8, the modules** at TIP, serially, worker 8018, `PYTHONDONTWRITEBYTECODE=1`, W/6406/venv312, through `scripts/run1_8018.py`, which polls GATE-ACTIVE and the oracle before and during each; GATE-ACTIVE absent and the oracle count 0 at launch (21:45:28Z; test-agent count 9). Modules found by `git grep -l` of each path's name under the test folders and `evals/`: `test_landing_engine` (it names the manifests folder, the register and the engine); `test_appeals` and `test_overlay_release` name the register in comments only and read no byte of it, so they are not run. Results (`runs/modules.txt`, each module's log):
  - `test_landing_engine rc=0`: `Ran 127 tests in 2685.519s`, `OK`
  - `test_capability_ledger rc=0`: `Ran 3 tests in 20.251s`, `OK`
  - `test_check_landing rc=0`: `Ran 85 tests in 686.704s`, `OK`
  - `test_archmap rc=0`: `Ran 13 tests in 99.709s`, `OK`
  - `test_pii rc=0`: `Ran 18 tests in 230.889s`, `OK`
  - `test_fictional_register rc=0`: `Ran 13 tests in 137.869s`, `OK`
  - `python3 -I -B tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, rc 0.
  - No red, so no re-run was owed. `docker ps -a` names holding my number: `0` (no container created).
- **W-9**: this report's saved form under both copies and main's guard (`scripts/selfscreen_8018.sh`): the result for the final save is in `evidence/selfscreen.txt` and COMPLETION.json's `selfscreen`.

## The saves root copies into REC

Under `exchange/session-2026-10-11-claude/`, from `saves/`:

| file | bytes | sha256 |
|---|---|---|
| `M-LEDGER-FORM-cut-8018-report.md` | in COMPLETION.json | in COMPLETION.json |

The nine other saves the table names already stand in H's REC with the pins above (`evidence/rec-copies.txt`). The precheck's report is not among them and has no save.

## For root

1. **Sentences outside the edit scope.** `tools/landing/CATALOGUE_MAP.md:11` (A10) and the method name at tle:3047 with its catalogue row (A11) stand as the precheck left them. Door 7295's carried B1 heading names a records-paragraph sentence that is now gone with its whole paragraph; that report is a pinned save and stays as saved. 7295 A1's disposition (tip:260) says the table names "both" prechecks' reports: true of the table, whose door rows name two prechecks; I kept it, and a reader who knows the precheck that cut list came from may read the word against three.
2. **Rule 3 and the ceilings heading.** reg:3265 (tip reg:3262) keeps "measured and not fixed" over the one item left, the executable bit, which maker 7258 measured (its report's row E); the heading names no witness. I read it true and kept it; a signer reading rule 3 strictly may ask for the narrowing to its first word, a cut.
3. **Main moved while I worked**, to `477305100` (another unit's landing); my entry's number is now 46 on it. **What a later landing re-measures at this slot:** `check` and `dry` on the main of that day with my save in REC; the texts' date (my dries stamp 2026-11-10); the screens on that day's corpus, the bridged message by the installed tool included; the records part, 375,530 of 400,000 bytes as the engine counts it, so one more report there would split it into two parts; and if a further maker commits, its own final-maker path and my report's row.
4. **KEEP-BRANCH.** P, S, T and T0 stand named in the generated texts and the saved reports; origin's two names hold them, and after root's push the first holds TIP.

## Gate waits

GATE-ACTIVE was absent at each of my reads and at every poll the runner made; `evidence/gate-waits.txt` was never written. **Total wait 0 s, deadline not extended.**

## What I did not do, and what I could not establish

- That a signing door reads these cuts as I do; none has read them.
- CI's result, or the modules on Linux: the macOS 3.12 venv only.
- That no close paraphrase of a ruling stands in my words: the screens see shared runs, not meaning.
- That no other head stacks on P in clones I cannot read.
- The bridged paragraph's real fields at a gate: my merged tree and a zero digest stand in.
- `r241_lead.py`: not run; the brief's W-7 names the shipped instrument, the M-set copy and the range, and the range covers the messages and added lines the lead reads.
- The real-save screens, dries and self-screen: they run after this report's bytes are fixed, so their results stand in COMPLETION.json and `evidence/`, not here.

## Slips

1. One read-only `git grep` command of mine began with a `cd` into my clone (the search for test modules); it wrote nothing, and I re-ran the search with `git -C`.
2. My first launch of the text screens passed the file list as one unsplit string (zsh does not split an unquoted variable), so its two runs exited 1 on a missing file and screened nothing; I relaunched through a bash script that holds the list as an array. The failed capture was overwritten.
3. My first two runs of `cut_8018.py` stopped on their own guards (a span read across a line break in the wrong place, and one span that occurred twice until a later cut ran first); each stop wrote nothing, and the fixed script ran once.
4. My clone holds main's whole tree, walled names included. I opened none; W-2 compares those names by subtree.
5. I read `exchange/THE_HANDOFF.md` §8 (its opening entries, through my clone) only after my commit and most of my commands, not before my first record as the standing instructions ask; I then re-checked every count in my commit message and in this report against its enumeration.

## Revert

The branch lives in `<F>/clone` and my two local stand-ins. To drop my work: `git -C <F>/clone checkout -B claude/ledger-form-cure-7269 5ea06af772f864f1309b164a9280ad45afcc7a34`, or delete `<F>`; T0 stands on origin untouched.

## Commands, with their result lines

Each is quoted where it is used above, with its script under `scripts/` and its capture under `evidence/` or `runs/`. `scripts/SOURCES.txt` records every copied script's source sha256 and its changes.

| command | result line |
|---|---|
| `shasum -a 256 W/8018/BRIEF.md` | the pinned value |
| `git ls-remote <origin> main and the two branches` (21:30:11Z) | main `2f2f1ef9f…`, cure `5ea06af77…`, 7248 `18f60aee6…` |
| `cut_8018.py <F>/clone` | `written 4 files` |
| `fieldcheck_8018.py` | `FIELD RULE PASS rows 33` |
| `try_8018.sh msgs/commit.txt` | `shipped rc 0 {} []`, `mset rc 0 {} []` |
| `git commit -F msgs/commit.txt` | `8bf496e1c5be78b351b181036e2b11f5d6aa04a5` |
| `push_scan.py <F>/origin-i.git M0 TIP <engine> M0` | `walled paths: 0`, `scan exit=0` |
| `w2_8018.sh TIP i d1`, `… ii d2` (M0); `… i d3`, `… ii d4` (M1) | the CHECK and PACKAGE lines above |
| `standin_8018.sh M1`; `push_scan.py <F>/origin-i.git M1 TIP <engine> M1` | `ii main c75c945784b0a9d37e40e93811ebb0c1ac9c2799 parents 4773051004353b43886a56cd9a52ea9c5c6dd847`; `scan exit=0` |
| `w1_8018.py` (T0, TIP, two plants) | `RED 28` / `CUT 25` at T0; `RED 0` / `CUT 0` at TIP |
| `w2_8018.py` | `hunks refused []`; control refuses two |
| `ast_8018.py` | `code tokens new 0` ×2; control `new 1` ×2 |
| `check_landing.py --base M0 --head TIP` | `check_landing: ✗ REFUSED — check(s) 3` |
| `merged_8018.py <F> TIP 45` | `archmap --check exit 0` |
| `modules_8018.sh` | `runs/modules.txt` |

COMPLETE
