*Saved verbatim from the report of door 8043 on 2026-11-10; nothing below this line is added or removed.*

#8043 — DOOR (banner, the signing door; second reading): T3-TRAIL-LEDGER's dry package on main d8cb12a7d, tip 7ec54e5f6 — SAFE

PACKAGE 5018c3ad9c429c15

Worker 8043, the signing door for T3-TRAIL-LEDGER in stream L under root 6319. I built none of this unit. In this session I was also worker 8026, whose report (W/8026/FINAL.md) was a working read of the head 0c2c855b7 on main 477305100, a main that is gone; it signs nothing, and this report stands alone. Before reading the brief, `shasum -a 256` of W/8043/BRIEF.md printed `0d82e7b62c89fc6951e0316310c242b545b4392c314bf1eeb1a2c4b44f1712ec`, the given value. STARTED records `2026-11-10T03:47:58.432397+00:00`; mandatory stop 07:47:58Z. Times are UTC from the system clock.

Names: W the campaign folder; E root's ceremony folder (read only); H the hand's checkout (read only); TIP `7ec54e5f6f32d1c3a13bfd87e83c63c982d996d5`; T1 `0c2c855b7ab9a1f9282570065c078d50e6217a75` (the head the first reading read); N `d8cb12a7d76a47a5f94ee14ed3082e9d806d3657` (main); N1 `4773051004353b43886a56cd9a52ea9c5c6dd847` (the first reading's main); M `2f2f1ef9f1f56589470fb041146738baefaf373d` (the manifest's base and the merge base); X `efdf3efad3eca7d104d9e813879218957f51ad27` (the head precheck 7215 and doors 7221 and 7222 read); K my clone (`door-8026/clone` under the worktrees folder, fetched at the start); G2 a worktree of K holding my local merge of N and TIP (commit `dec89151e281`, tree `41e1f04344ff593f788f76169e95914ad24c9d7d`, never pushed); G1 the first reading's merge of N1 and T1 (commit `e1ce4943ee86`); F a fresh clone of main brought to N by fast-forward. man:n is a line of the manifest at TIP (E/t3-trail-ledger.toml is byte-equal to it: `cmp` SAME); msg:n a line of E/out/land-msg.txt. Scripts, evidence and logs are under W/8043; the scripts copied from W/8026 are byte copies, their sha256 in W/8043/evidence/script-sources.txt.

## Main and the tip, as I read them

- 03:48:00Z `git ls-remote https://github.com/librationhq/platform.git`: `refs/heads/main` d8cb12a7d76a…, `refs/heads/claude/t3-prep-7249` 7ec54e5f6f32… (= TIP), `refs/heads/claude/t3-trail-ledger-7026` efdf3efad3ec… (= X).
- `git log N1..N`: one commit, `d8cb12a7d`, parent N1, the LEDGER-FORM landing (#369). `git log T1..TIP`: one commit, `7ec54e5f6`, parent T1, maker 8037's. `git merge-base N TIP` → M.
- 04:43:52Z `git ls-remote`: main N, `claude/t3-prep-7249` TIP, `claude/t3-trail-ledger-7026` X: nothing moved during my run.

## 1. What moved

`git diff --stat N1 N`: 11 files, 919 insertions, 4 deletions: four evidence files of LEDGER-FORM's records (`evidence/doors/ledger-form-2026-11-10/DOOR-LEDGER-FORM-banner-r2-8024.md` and its README, `evidence/makers/ledger-form-2026-11-10/M-LEDGER-FORM-cut-8018-report.md` and its README), `exchange/CHECKER_CHANGES.md` (+13), `fix_plan.md` (+77), `packages/spine/tests/test_landing_engine.py` (61 lines changed), `session/HANDOFF_LOG.md` (+6), `tools/landing/CATALOGUE_MAP.md`, `tools/landing/manifests/ledger-form.toml` (new) and `tools/landing/merged.py` (5 lines changed).
- Among the unit's 9 paths: `exchange/CHECKER_CHANGES.md` only (item 3).
- The engine: `tools/landing/merged.py`, `tools/landing/CATALOGUE_MAP.md` and a new file in `tools/landing/manifests/`; `evals/check_landing.py` does not move (`git diff --quiet N1 N -- evals` rc 0 by the stat above: no evals path).
- Inputs of the rows I ran: the engine (my dry; `test_landing_engine`, which also reads the manifests folder and is itself moved), the register (read by the dry), fix_plan.md and the session log (the dry's banner and log anchors), the tracked tree (`test_fictional_register`, `test_pii`). No governed path: no rulings file, none of clause (c)'s four files, not tools/session.py and none of the twelve SEALED paths is among the 11.

## 2. The texts

- **My own dry on N** (F at N, `git status --porcelain` 0 lines before and after; `tools.landing dry --manifest E/t3-trail-ledger.toml --clone F --hand H --out W/8043/dry-out --tip TIP`, run through `runpy` with F first on the path), rc 0: `FINAL MAKER: exchange/session-2026-10-11-claude/M-T3-TRAIL-LEDGER-prep-r5-8037-report.md at sha256 d5869f4c51b2cd5c, pinned at this dry run (the manifest says at-dry)`; `TIP: 7ec54e5f6f32d1c3a13bfd87e83c63c982d996d5, from --tip, …`; the two merge-row lines (the register: main's file whole, then the unit's 14 lines over `2f2f1ef9f`; the map: regenerated, 1 row kept); `PACKAGE 5018c3ad9c429c15`. `diff -rq E/out W/8043/dry-out` → no difference, rc 0: every file byte-equal to root's package, DRY-STAMP.json and dry/land-msg.txt included. E/check-console.txt: `CHECK: every pre-merge refusal passed for T3-TRAIL-LEDGER on main at d8cb12a7d; register entry 47 is next; nothing written`.
- **Against the package I read first** (E/prev-9a1d40706999102c/out, which `diff -rq` shows byte-equal to my first dry, W/8026/dry-out), by `git diff --no-index --word-diff`: README-records-1-doors, -1-makers, -2-doors, -2-makers and -3-doors are byte-equal; every other differing word is one of:
  - a generated line: the tip (`0c2c855b7` → `7ec54e5f6`), the commit count (44 → 45), the added total (+1,845 → +1,831) and the manifest's (+470 → +456), the base (`477305100` → `d8cb12a7d`), the entry number (46 → 47) and the provisional-entry list (`… and 45 (GS1-EM2 #368)` gains `46 (LEDGER-FORM #369)`), the final maker (`prep-r4-8021` → `prep-r5-8037`, 42,831 → 22,461 bytes, `fb9c9e261a33dc2c` → `d5869f4c51b2cd5c`), the records counts (13 → 14 reports, 35 → 36 other reports, part 3 from 2 to 3 files with 8021's report named, README-records-3-makers gaining its row), the manifest digest (`6d6beaab…` → `2398fcff…`) and DRY-STAMP.json's dates, digests and package;
  - a cut I can name (item 8): msg:4, log-entry.txt:4 and banner.txt:1 lose the sentence beginning "This branch re-words" (C3b); msg:25 and the banner lose "as the manifest's header comment says" (C2a); msg:95 loses "no test byte moves here" (C2b); msg:100 the clause of 7266 A1 (C1) and 7266 A2's (C2c); msg:103 7266 A4-A5's relative clause (C2d).
  No hand sentence is new and none is reworded: every hand sentence in the new texts is byte-equal to one in the texts I read, less a span item 8 names.
- **Hand sentences that speak of main, a base or a number, re-read against N:** "The rows end at the thirty-second, so an act after that row's is not among them" (man:170): governed paths on main since the trail's genesis base (`git log 029dfb7f..N` over every rulings file, the four files clause (c) adds, tools/session.py and the twelve SEALED paths) are `ead2fdcb2` and `5d5786a19` alone, rows 26 and 32; LEDGER-FORM touches none. The law list's cites (msg:29-48) are checked by `check` on N (passed) and no rulings file or exchange/STANDING_AUTHORITY.md moved. The register entry's late-row count (31: 22 + 2 + 7, W/7026/BRIEF.md:139-145 for clause (d)) and its two rulings-file rows: unchanged and still true on N. merge_note's last sentence says nothing of the other side by design. The message's own "ruling N" words still name only listed rulings and rules 36 and 38.

## 3. The merged tree

`git rev-parse <G1|G2>:<path>` for the unit's 9 paths: `.github/workflows/door.yml`, `ARCHITECTURE_MAP.md`, `evals/check_landing.py`, `evals/t3_trail.py`, `exchange/T3_TRAIL.md`, `packages/spine/tests/test_check_landing.py`, `packages/spine/tests/test_t3_trail.py` EQUAL; `tools/landing/manifests/t3-trail-ledger.toml` moved by the unit (item 8); `exchange/CHECKER_CHANGES.md` moved by both sides. Its merge row, re-derived (byte comparison in Python): G1's register = N1's file + the unit's addition over M → True; G2's = N's file + the unit's addition → True; the unit's addition is the same bytes at T1 and TIP → True; N's file extends N1's by 13 lines → True; `git merge-tree --write-tree N TIP` conflicts in the register alone, which its row resolves, as my dry's merge line says. The map: N does not move it (`git diff --quiet N1 N -- ARCHITECTURE_MAP.md` rc 0) and `python3 -I -B G2/tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. G2's tree equals the tree maker 8037 reports for its own merge (`41e1f04344ff…`).

check_landing over the landing range on G2 (`python3 -I -B G2/evals/check_landing.py --base N --head dec89151e281`), macOS 3.14 and the 3.12 venv: `• sealed set: ✓ none of the 12 sealed paths touched`, `• append-only: ✓`, `• digests: ✓`, `• person-data: ✓ clean over 1831 added line(s) in 9 file(s)`, `• T3 trail: ✓ chain verifies over 32 row(s) at head (0 at base, its bytes kept as a prefix); 0 governed path(s) touched`, `• trailers: ✗ REFUSED 46 commit(s)`, `check_landing: ✗ REFUSED — check(s) 3`, rc 1 each: check 3 alone, on maker commits and my local merge commit, KNOWN-ROOT. The verifier at G2: `verifies: 32 row(s), last row sha256 30083e93c2bc5abe107b59aec4a81b5584403941832de27a7ce70fcdf4bbf6bc`.

## 4. Ruling 241

`python3 -I W/6509/scripts/r241_6509.py --textfile <file> K d8cb12a7d…` (sha256 `52c7294d196ffd55ebe27cd0103b9a31357568ffa8d0d84bafdd2d1e46233ee2`), `ls W/6319/FOUNDER-*.md | wc -l` → `23` (at 04:43:52Z, after the screens; no founder file is newer than 2026-11-05), corpus `rulings blobs 18 founder files 23` on every package row (evidence/screens/summary.txt, rc 0 each):
- banner-wrapped 4 PRIOR; banner 7; land-msg 13; log-entry 4; README-doors 5; README-makers 1; each README-records-k-doors/makers 1; DRY-STAMP.json 0; dry/land-msg 13; the manifest 12; the land-msg with the bridge paragraph joined 13. `NEW rows 0` on every row. **No NEW row.**
- Over the saves' carried forms (N's `carry.carried_bytes`), file mode: the base-set copy (scripts/r241_6509_mset8026.py, the shipped file with only `M =` set to the manifest's base, `cmp`-equal to 8021's and 8037's), corpus `rulings blobs 19 founder files 23`, over all 37, and the shipped copy over the 14 lane saves and the final maker's: the 30 lane and final-maker rows read NEW 0, so the lane sentence (man:9-11) holds on today's corpus with 8021's report in the lane; the 11 held saves whose reason names a new run read NEW 1 to 10 (7026, 7044, 7054, 7064, 7145, 7164, 7185, 7206, 7210, 7215, 7221), the other 11 NEW 0, which their reasons do not claim. 68 rows, rc 0 each (evidence/screens/summary.txt). No span was printed. This report itself, screened as written: NEW 0 under each copy, and the guard passes.

The two counts, by `scripts/w4_8043.py K M TIP` over `git -c core.quotePath=false diff -U0 --no-renames M TIP`, read by hunk position: `W-4 2f2f1ef9f..7ec54e5f6: added lines 1831; added lines beginning with a plus sign 0; quoted-path header lines 0; numstat added total 1831` — root's 0 of 1,831 and 0. Red control (a throwaway commit over TIP adding a file whose name holds a double quote, with a line that begins with a plus sign; unreferenced): `added lines 1833; added lines beginning with a plus sign 1; quoted-path header lines 2`.

## 5. Runs

Every module of my first reading, re-run, since an input of each moved: the manifest (read by `test_landing_engine` and by any tree walk), the engine and `test_landing_engine.py` (moved by N), and the merged tree as a whole. On G2, macOS `/opt/homebrew/bin/python3` 3.14.3 unless named, SPINE_TEST_WORKER=8043, PYTHONDONTWRITEBYTECODE=1, one module at a time per stream by W/8043/scripts/run1_8043.py (my first reading's runner with 8026 changed to 8043: five lines), which records the load, polls GATE-ACTIVE and the oracle, and removes my two containers; launched 03:51Z, the oracle count `0` and the test-agent count 4 before:
- `test_t3_trail`: `Ran 17 tests in 0.181s`, `OK` (load1 331.12); under the 3.12 venv: `Ran 17 tests in 0.086s`, `OK`.
- `test_landing_control`: `Ran 46 tests in 357.438s`, `OK` (load1 330.15).
- `test_pii`: `Ran 18 tests in 226.029s`, `OK` (load1 334.92).
- `test_fictional_register` (added: it walks the tracked tree, so it reads the moved manifest; maker 8037 left it for root): `Ran 13 tests in 156.204s`, `OK` (load1 338.06).
- `test_check_landing`: `Ran 103 tests in 979.115s`, `OK` (load1 312.26).
- `test_landing_engine`, whole (on N it has the classes `Stub` at line 86 and `LandingEngine` at line 644; `LandingEngine` reads the manifests folder): `Ran 127 tests in 1956.788s`, `OK` (load1 330.15).

Each exit 0; no red, so nothing was re-run. Gate waits: none; GATE-ACTIVE was absent at every read (about 03:50Z, 03:55Z, 04:09:50Z, 04:43:52Z) and at every poll of the runner, which never wrote evidence/gate-waits.txt. Containers named for 8043 after the runs: 0.

## 6. The bridge paragraph, the saves, KEEP-BRANCH

- **Bridge:** `shasum -a 256 W/6319/tools/bridge_a44.py` → `27b94fe59ce5eeda60b54622f03ec8246908efbcfba6e46b9fc92449d6b3468c`, the value door 7290 signed. Its sources on N: neither oracle file moved (no evals path among N's 11), `evals/run_evals.py:267` `timeout=1800`, `.github/workflows/ai-code-gates.yml` six shards and `python-version: "3.12"` (neither moved); the unit touches no workflow but door.yml, comment lines only. For this unit no sentence of it would be false when the bridge runs; the one reading I hold advisory is A4. Joined before the trailer block of the new land-msg (scripts/join_8026.py, runtime values as placeholders): item 4's bridged row.
- **The saves against the new dry's rows** (`scripts/saves_8026.py H E/t3-trail-ledger.toml W`, evidence/saves.txt): `glob files 37 manifest rows 37 only in glob [] only in rows []`; 37 of 37 `OK` (header line, one empty line, then W/<n>/FINAL.md's bytes; each lane sha256 equal to its row); the new lane row `M-T3-TRAIL-LEDGER-prep-r4-8021-report.md` 42,831 bytes, sha256 `fb9c9e261a33dc2c…`, equal to its row; the final maker `M-T3-TRAIL-LEDGER-prep-r5-8037-report.md` 22,461 bytes, sha256 `d5869f4c51b2cd5c…`, the value the dry pins, its body W/8037/FINAL.md (sha256 `4990aef2…`, the admitted value). `SAVES: 37 MISMATCH 0`.
- **The guards at N's engine** (G2's `tools/landing`, equal to N's but for the unit's manifest: `git diff --stat N HEAD -- tools/landing` → 1 file, 456 insertions): `carry.guard` over the 14 lane saves' and the final maker's carried forms → `GUARD: 15 refused 0`; over every E/out text, the manifest and the trail, with a private-path scan → `TEXTS: 16 bad 0`; the lane saves' carried forms: temporary, home and leading-tilde paths 0 in each but 7222's (A6); the not_carried reasons' mechanical classes (evidence/notcarried.txt) byte-equal to my first reading's (`diff` rc 0): each named cause present. Fictional data only; no address or value printed.
- **The revert line:** msg:114 opens `Reversal: Open a reviewed reversal PR for T3-TRAIL-LEDGER`, the reviewed-reversal form.
- **KEEP-BRANCH:** both `claude/t3-prep-7249` (= TIP) and `claude/t3-trail-ledger-7026` (= X) are on origin (the 03:48:00Z read). Every hex token in E/out, the manifest, the trail and the unit's added lines that resolves to a commit is on main or on `origin/claude/t3-prep-7249` (`7ec54e5f6`, `6828c6e8c`), except `04bd4dad17e7` inside door 7165's quoted heading (msg:79), a door's bench commit (A5). Every unit commit a squash leaves off main is on origin.

## 7. Anything the landing made false

Where I looked: every hand sentence and docstring line the unit adds, by `git diff -U0 M TIP` grepped for `tools/landing`, `merged.py`, `CATALOGUE`, `test_landing_engine`, register line cites and "line 3 of": the only hits are the manifest's first line (the engine by name), the register entry's heading, its Revert line's pointer to the register's line 3 (N's line 3 equals N1's), row 20's act, and 7221 A1's cite of X's register line 2267 (X's bytes, which do not move). Disposition 7266 A8 ("a test comment outside the unit's paths, and no byte of it moves here"): N moved `test_landing_engine.py`, but the unit's branch does not (`git diff --name-only M TIP` has no such path), so on the branch the sentence holds, as on N1. Item 2's re-reading of main, base and number sentences found none false. **No sentence the unit carries is made false by LEDGER-FORM's landing.**

## 8. The cure of the first reading's B1, first

- `git diff --name-status T1 TIP` → `M tools/landing/manifests/t3-trail-ledger.toml` alone. Maker 8037's cut-only proof, run by me (`cutproof_8037.py K T1 TIP`, sha256 `6f190d7c…`): `CUT-ONLY tools/landing/manifests/t3-trail-ledger.toml: opcodes {'equal': 24, 'delete': 7, 'replace': 2, 'insert': 1}; deleted 1879 characters; other opcodes 3`, the three `replace 1->1 at head line 125: final_maker path`, `replace 2->2 at head line 125: final_maker path`, `insert 0->167 at head line 140: lane row for 8021's report`; `CUT-ONLY: paths 1 MISMATCH 0`; `CODE: files 2 MISMATCH 0`; rc 0. I read `git diff T1 TIP` whole: seven deletions and the two engine fields, nothing else.
- **C1 (the B1 clause):** 7266 A1's disposition reads `noted` (man:408); the field rule takes it (`check` passed on N, E/check-console.txt, and my dry rc 0). Cured: the sentence that was false is gone and nothing replaces it.
- **C2a-C2d:** merge_note now ends its first sentence at "…on the merge base." (TRUE: `REPLAY PROOF: rows 265 OK 265 MISMATCH 0`, run by me at the first reading over objects this commit does not touch; see A7 for its referent); 7221 A6 "left with the hand: a gap in that one test, which the door says one assertion would hold" (TRUE of 7221's A6, W/7221/FINAL.md:37-39); 7266 A2 "left with the hand"; 7266 A4-A5 "left with the hand: text the engine and the bridge write" (TRUE: 7266's A4 concerns the Landing-Basis limb, A5 the bridge's naming of its authority). Each is narrower than before; none is left orphaned or ungrammatical.
- **C3a, the header's branch paragraph and who-made lines (man:6-20 at T1):** gone; the header now runs from the tip line to the saves line with one separator. No remaining sentence pointed at it except merge_note's clause, cut as C2a (`grep -n "header comment"` at TIP: 7266 A9 and A10 only, which point at the lane and saves sentences, both kept). My first reading's A2 no longer applies.
- **C3b, the sentence my first reading's A4 named (what_it_is):** gone; what_it_is is paragraph one and "The rows end at the thirty-second, …", which stands alone (item 2). The same history stays, true of each door's head, in dispositions 7181 A7, 7185 A4 and 7215 A7 (man:294, :306, :336): A2.
- **The maker's table of every byte-fact sentence it kept** (W/8037/FINAL.md, item (2)), re-read: merge_note's remaining claims; 7266 A8 (item 7); 7221 A1 (`evals/check_landing.py` is the same blob at T1 and TIP, and its lines 1089-1093 hold the sentence 7221 A1 names; X's register line 2267 is the Who-can-cause line); 7221 A2 (the file's only commit since P8 is `20018efdd`, deletions only); 7215 A4 (no `9ae50f2a…` object in M..TIP: my first reading's `objects_7254.py` run read `malformed tree occurs 0`, and `git rev-list --objects T1..TIP` is one commit, four trees on the manifest's path and the manifest's blob); 7142 A9; 7181 A7, 7185 A4, 7215 A7 (rows 9 and 14 re-worded and row 32 added against each door's head, field by field at X in my first reading); what_it_does_not_do (the 9 paths: no product, member, route, migration, setting or sealed path); the saves and lane sentences and 7266 A9-A10 (item 6 and item 4); 7266 A6. I found none false.

## Carried from the first reading, inputs unmoved

`git diff --name-only T1 TIP` → the manifest alone, so every proof over the trail, the register entry and the code files carries. Each was run by me at the first reading on 2026-11-10, between my stamps 00:25:54Z and 00:33:48Z, with N1 as main:
- maker 8021's delta proof over P8..T1 `DELTA PROOF: rows 51 OK 49 MOVED-AS-RULED 2 MISMATCH 0` and its four controls, each `control prove rc=1`; `prove_7249.py` `REPLAY PROOF: rows 265 OK 265 MISMATCH 0`; `delta_7254.py` `rows 226 OK 177 MOVED-AS-RULED 49 MISMATCH 0`; `delta_7271.py` `rows 231 OK 207 MOVED-AS-RULED 24 MISMATCH 0`; 8021's cut-only proof over P8..T1 `CUT-ONLY: paths 5 MISMATCH 0`, `CODE: files 2 MISMATCH 0`;
- the 32 trail acts against their records (no act false; classes in A1), rows 2-5, 26 and 32 against their commits on main;
- the register entry's, the trail header's and the docstrings' sentences read whole.
`objects_7254.py` over M..T1 does not carry for the object count (`objects 318`): the new commit adds objects of the manifest's path only.

## BLOCKING

**None.**

## Advisory

- **A1. Trail rows 10, 13, 14 and 19 read two ways; row 23's reach clause is not established; row 29 is stale-prone (exchange/T3_TRAIL.md:41, :44, :45, :50, :54, :60). Carried, inputs unmoved.**
  - Row 10 drops the record's usage-cap condition (A42 line 12) behind "now … later"; row 13 drops the conditions of A42 line 22; row 14 calls the stand-in's choice a "ruling" and "the time to object" for seven days; row 19's "prune its worktree manifest" names neither of A43 line 53's two objects exactly; row 23's "reaches model requests only" is not in DECISIONS.md:262 and I have no measure of the token's scope (in the tree the secret reaches only `tools/door.py`'s `claude -p` child); row 29's "now" predates A54.2. None is false; a narrowing cut rewrites the chain from its row.
- **A2. Three dispositions keep "this branch re-words …" (man:294, :306, :336; 7181 A7, 7185 A4, 7215 A7). Re-run.**
  - TRUE against each door's head and of the branch's log; on main the trail arrives whole, so a reader taking "re-words" against main reads history main never held.
- **A3. The register's Revert line names the doors as what keeps a landed row's bytes once check 6 is gone (exchange/CHECKER_CHANGES.md:3268 at TIP). Carried, inputs unmoved.**
  - TRUE as measured: the trail is not in `ALWAYS_APPEND_ONLY` (`evals/check_landing.py:212`) and no test pins a row's bytes. The doors judge; they pin nothing.
- **A4. The bridge paragraph states CI's run as green when the pull request opens (bridge_a44.py:160-167). Re-run (sha256 and sources).**
  - Bridge text, no byte of this unit; every other sentence is guarded by the bridge's own checks.
- **A5. Bench ids in carried words resolve to no origin ref (msg:79's `04bd4dad17e7`, and many in the lane saves' carried bytes). Re-run for the texts; carried for the saves, whose bytes are unmoved.**
  - Doors' and makers' constructed objects (fictional example.edu authors or deliberately malformed objects), never this branch's; 7266's A6 and its disposition stand.
- **A6. The lane sentence (man:9-11) says the lane holds no home or temporary path; one line of 7222's carried form names the home and tilde prefixes. Re-run.**
  - Read masked, the line is a count of such paths that quotes their prefixes and finds none; I read it as no path, so the sentence holds. Maker 8037 (For root 3) leaves it to a stricter reader.
- **A7. merge_note's "the unit's original commits" (man:184) lost its referent with C3a.**
  - TRUE (the replay proof); the manifest no longer says which commits those are, and the carried reports do.
- **A8. The trail header's bold heading "It only grows" (exchange/T3_TRAIL.md:7) reads as a guarantee. Carried, inputs unmoved.**
  - The line points at check 6's limits.

Dropped from the first reading: its B1 (cured, item 8); its A2 and A4 (their sentences cut, item 8); its A8, that main had moved after the dry (this package is dried on the main I read).

## Could not verify

- CI and the Linux leg: not run; only CI decides on 3.12 Linux.
- Whether the CI door's credential reaches model requests only (row 23).
- The vault commit behind rows 6-8: behind the walls; the W record they cite is TRUE.
- The engine's generated landing note in the register: absent from my merged tree G2, so no test of mine read it.
- The remaining reading of row 23's reach clause, and of 7222's prefix line (A6), by a stricter reader.

## Slips, disclosed

1. Several of my long waits were moved to the background by the harness and two copies of the same wait ran at once; they only read files.
2. The carried forms I wrote for the saves screen (W/8043/carried, 37 files, copies of reports already in W) were deleted after the screens ended; my W-4 control commit is an unreferenced object in K only.
3. I wrote only in W/8043, my scratch folder and my own clones under `door-8026` (G2 is a new worktree of K; F was fast-forwarded to N); nothing in E, H or any other worktree; no push.

SAFE
