*Saved verbatim from the report of maker 8053 on T3-TRAIL-LEDGER; nothing below this line is added or removed.*

#8053 — MAKER t3-ci-cure: one commit on claude/t3-prep-7249 over 7ec54e5f6, the manifest alone

Names: W is the campaign folder and H the hand's checkout (I read only its objects and its REC). <F> is my folder `t3-ci-cure-8053` under the worktrees folder. It holds `<F>/clone`, my fresh clone, which holds the branch; `<F>/fresh` and `<F>/fresh-ii`, the dries' clones; `<F>/origin-i.git` and `<F>/origin-ii.git`, the local stand-ins; `<F>/merged`, a worktree of my clone holding my local merge, never pushed; and `<F>/s`, the stand-in hand and work files. HEAD0 = `7ec54e5f6f32d1c3a13bfd87e83c63c982d996d5`. HEAD = `59337b088c45c9f4b3e51bc873fa6b1b18f3ac5f`. N = main `d8cb12a7d76a47a5f94ee14ed3082e9d806d3657`. MB = `2f2f1ef9f1f56589470fb041146738baefaf373d`, the merge base and the manifest's base. "h0:n" is a line of the manifest at HEAD0 and "hd:n" a line at HEAD. `scripts/…`, `evidence/…`, `runs/…`, `msgs/…` and `saves/…` are relative to this report's folder. Times are UTC from `date -u`. STARTED is `2026-11-10T06:04:27.220666+00:00`, so the mandatory stop is 11:04:27Z. Before I read the brief, `shasum -a 256` of BRIEF.md gave the brief's value.

## Main, at start and at finish

- **Start, 06:05:17Z.** `git ls-remote https://github.com/librationhq/platform.git` read `refs/heads/main` N, `refs/heads/claude/t3-prep-7249` HEAD0 and `refs/heads/claude/keep-t3-pr370` `d940361919def243e86f41722a7865df43e1ea4f`. In my clone, `origin/claude/t3-prep-7249` = HEAD0 and `origin/main` = N.
- **Mid-run, 06:28:15Z.** main N, and `claude/t3-prep-7249` HEAD0 (evidence/mid-ls-remote.txt).
- **Finish.** The read made after this file was final is in COMPLETION.json (`ls_remote`).
- **Over main.** `git rev-list --count origin/main..HEAD0` → `45` commits, from `def1c7799` to `7ec54e5f6`. `git merge-base origin/main HEAD0` → MB.
- **Containing refs.** `git for-each-ref --contains HEAD0 refs/remotes refs/heads` → `refs/heads/claude/t3-prep-7249` and `refs/remotes/origin/claude/t3-prep-7249` only. No other origin head contains HEAD0.

## The commit

| | |
|---|---|
| branch | `claude/t3-prep-7249` in `<F>/clone`, local only. **Branch sha pushed: none** (the brief says no push). |
| commit | `59337b088c45c9f4b3e51bc873fa6b1b18f3ac5f`, tree `a019322e33e95c7ad5e6fdd517c70d4f2b9b1caa` |
| parent | HEAD0 (stacked, no rebase) |
| file | `tools/landing/manifests/t3-trail-ledger.toml`: 450 lines, 22,650 bytes, sha256 `3bbcc030c31aabae` (HEAD0: 456 lines, 22,777 bytes, `3426ef80f3cab60b`). `git diff --numstat HEAD0 HEAD` → `15 21`. |
| message | msgs/manifest.txt, byte-equal to the commit's body (`git cat-file commit HEAD`, `cmp` → equal). It is one line plus the brief's two trailer lines. |

Revert, should root want it (nothing reached origin): `git -C <F>/clone reset --keep 7ec54e5f6f32d1c3a13bfd87e83c63c982d996d5` on the checked-out branch.

**What moved.** scripts/apply_8053.py asserts each span once on its HEAD0 line (evidence/apply.txt).

| item | HEAD0 line | what went or came | HEAD line |
|---|---|---|---|
| (1) | h0:314-319 | the `[[decisions]]` block `door = 7206`, `round = 8`, ids R1-R3, and the empty line after it: 158 characters with their line feeds | gone; hd:313 empty, then 7215's block |
| (2a) | h0:6-8 | the header's sentence on how every save opens (lines 6-7) and the comment separator after it (line 8): 208 characters. One separator stays (hd:5). | gone |
| (2b) | h0:456 | door 7266 A10's disposition loses everything after `taken up by the hand`: 107 characters | hd:450 `disposition = "taken up by the hand"` |
| (3) | h0:145, 146, 148, 150, 151, 153, 156, 159, 163, 164 | the opening clause `which ends SAFE, and ` (21 characters each) of the reasons for 7034, 7040, 7054, 7065, 7092, 7127, 7153, 7181, 7215 and 7221 | hd:142-162, the same rows |
| (4) E1 | h0:125 | `final_maker` path `prep-r5-8037` → `prep-r6-8053`; sha256 stays `"at-dry"` | hd:122 |
| (4) E2 | after h0:140 | lane rows for 8037's save (sha256 only, as the maker rows have) and for 8043's (sha256 and `last = "SAFE"`), after 8021's | hd:138, hd:139 |
| (4) E3 | after h0:164 | a `not_carried` row for `DOOR-CI-370-libration-door.md`, at the list's end, named by its path. No glob was added. | hd:164 |

No `[[decisions]]` row was added, for 8043 or for the CI review.

## Item (1): G2

- **Change.** h0:314-318 (door 7206, round 8, `R1, R2 and R3`, with its disposition) is deleted whole.
- **Witness** (scripts/witness_8053.py, under main's engine `<F>/fresh`, run over the stand-in hand: H's REC's 38 `*-T3-TRAIL-LEDGER-*` saves, `DOOR-CI-370-libration-door.md` and my draft save, each `cmp`-equal to REC). It asks, for each `[[decisions]]` row, whether the hand holds a save named `DOOR-…` whose `carry.report` reading (which applies `carry.door_of`) is that door and that round, with no `-rN-` read as 1.
  - Red at HEAD0 (evidence/witness-HEAD0.txt): `ITEM 1: decisions rows 45; rows with no DOOR- save read as that door and round 1 ['door 7206 round 8 ids R1, R2 and R3']`.
  - Green at HEAD (evidence/witness-head.txt): `ITEM 1: decisions rows 44; rows with no DOOR- save read as that door and round 0 []`.
  - Red control (scripts/ctl_8053.py: the HEAD manifest given a row for maker 7203, and door 7039's round changed to 3; evidence/witness-control.txt): `ITEM 1: decisions rows 45; rows with no DOOR- save read as that door and round 2 ['door 7039 round 3 …', 'door 7203 round 8 ids A1']`.

## Item (2): G1's sentences

- **(a) The header comment's sentence on how every save opens.** No deletion inside it leaves it true of the CI review's save:
  - that save's line 1 names "the CI records door (libration-door) on pull request #370", not a role and a number;
  - its body is the review less one empty line, so it is not "the report's bytes unchanged";
  - the template sits inside one pair of quotes, which a part-deletion would break.

  So the sentence went whole (h0:6-7) with one separator (h0:8). Line 5's separator stays.
- **(b) Door 7266 A10's disposition** is now `taken up by the hand`, a prefix of the old words. It reads whole, as 7266 A9's `taken up by the hand: …` does, and points at nothing. The dry prints it as `- door 7266's round-1 "**A10. The header form of this report's save.**": taken up by the hand` (land-msg.txt:108 of the dry on N). `check` takes it: exit 0 on both mains, W-2.
- **Sweep.** At HEAD, `grep -n -i "save\|header comment\|opens\|names does"` over the manifest finds two lines:
  - hd:426, 7266 A6, "ids inside the saved reports' own words…", which leans on no cut words;
  - hd:444, 7266 A9, "the header comment says which founder files the placement screen read", which points at the lane sentence (hd:6-8), kept.

  No other sentence points at what I cut.
- **Witness** (the same program). It applies each sentence about saves the given manifest holds to every save the HEAD manifest names: the glob's matches, the lane, `not_carried` and the final maker. That is 40 saves: the 38 in REC, the CI review's and mine. The sentences:
  - S-open (h0:6-7) and S-A10 (h0:456's clause): line 1 is the unit form for the writer the name gives, line 2 is empty, and the rest equals W/<n>/FINAL.md (for the CI review, root's W/6319 copy).
  - K-reason (hd:9, "Each report under not_carried gives its own reason").
  - K-bytes (hd:10, "kept back for what its bytes hold"): each reason names the screen, a temporary path, leading-tilde paths or the guard.
  - K-7107 (hd:10, no save of maker 7107).
  - K-A6 (hd:426): each save's text below its header is its writer's text.

  Results:
  - Red at HEAD0: `S-open: in this manifest True; false of 1 ['DOOR-CI-370-libration-door.md']`, the same for S-A10, `ITEM 2: kept sentences about saves false of a save 2`. 8043's re-cut save passes the open form.
  - Green at HEAD: S-open and S-A10 are `not applied (absent)`, and K-reason, K-bytes and K-7107 are false of 0 each. K-A6 at that run is false of 1, my own draft save, whose body is a stand-in and not this file. The run over the real save is in COMPLETION.json (`witness_final`).
  - Red control (HEAD0's sentences over a hand copy with one byte changed in the body of 7099's save; evidence/witness-control-HEAD0-sentences.txt): `S-open … false of 2 ['DOOR-CI-370-libration-door.md', 'DOOR-T3-TRAIL-LEDGER-bypass-r4-7099.md']`. The HEAD-manifest control (evidence/witness-control.txt), with one reason emptied of its cause and the 7099 byte changed: `K-bytes … false of 1 ['M-T3-TRAIL-LEDGER-r2-7031-report.md']`, `K-A6 … false of 1 ['DOOR-T3-TRAIL-LEDGER-bypass-r4-7099.md']`.

## Item (3): the CI door's advisory A1

- **Change.** Ten reasons lose their opening `which ends SAFE, and ` (h0 lines in the table above). After the cut, each reads whole. As `texts.not_carried` prints it (`path, why`), checked in the dry on N:
  - 7034, 7092, 7127, 7153, 7181: "it writes working folders as leading-tilde paths, outside the one home-path substitution the engine makes, so the hand keeps it back". Whole.
  - 7040, 7065: "the person-data guard refuses a receipt-shaped string in it that names nothing in the tree's code, so the hand keeps it back". Whole.
  - 7054: "read at this unit's base, the ruling-text screen classes at least one run in its bytes as new, it writes working folders as leading-tilde paths, and the person-data guard refuses a line of its own as a digest claim, so the hand keeps it back on each count". Whole; "each count" still names three causes.
  - 7215: "read at this unit's base, the ruling-text screen classes at least one run in its bytes as new, and it writes working folders as leading-tilde paths, so the hand keeps it back on both counts". Whole; two causes.
  - 7221: "read at this unit's base, the ruling-text screen classes at least one run in its bytes as new, so the hand keeps it back". Whole, and the same words as the 7044, 7145 and 7206 rows.
- **The engine's sentence holds.** The four `which ends REFUSED, and …` reasons (7064, 7142, 7164, 7185) stay. Each is a held door report whose last line is REFUSED, so the engine's "a held door report's ending is given only where it is REFUSED" (land-msg.txt:50 of the dry on N) is true of the manifest.
- **Witness** (reasons giving an ending other than REFUSED):
  - Red at HEAD0: `ITEM 3: reasons giving an ending other than REFUSED 10 ['7034', '7040', '7054', '7065', '7092', '7127', '7153', '7181', '7215', '7221']`.
  - Green at HEAD: `… 0 []`.
  - Control, with 7221's reason given `which ends SAFE, and ` again: `… 1 ['7221']`.
- **A2 and A3** of that review are not this unit's to cure, and I left them as they stand.

## Item (4): the engine's rows

Each save was read through main's `carry.report` and `carry.guard` in the stand-in hand (scripts/place_8053.py; evidence/place.txt). Its carried form was screened in file mode under the installed screen (W/6319/tools/r241_screen.py, sha256 `e712834801a0dfbe…`) and its base-set copy (scripts/r241_screen_base8053.py, sha256 `c5b4e95a2ed6fac8…`, the one line `M =` set to MB). The corpus held 23 founder files (`ls W/6319/FOUNDER-*.md | wc -l` → `23` at 06:09:55Z). Results are in evidence/place-screens.txt.

| save | bytes | sha256 | engine reading | last | NEW installed, base-set | private-path lines | guard | placed |
|---|---|---|---|---|---|---|---|---|
| `M-T3-TRAIL-LEDGER-prep-r5-8037-report.md` | 22,461 | `d5869f4c51b2cd5cb4957e69a124d0bd3eaeb34958448a0b4aa77783c6312824` | maker 8037, round 5 | COMPLETE | 0, 0 | 0 | passes | lane, pinned, hd:138, after 8021's |
| `DOOR-T3-TRAIL-LEDGER-banner-r2-8043.md` | 24,560 | `c478395991ff5bd8725e175f5f3b0324ce121d06d5724a039d8a3fc64616f1e0` | door 8043, round 2, no B heading | SAFE | 0, 0 | 0 | passes | lane, pinned, `last = "SAFE"`, hd:139, after 8037's |
| `DOOR-CI-370-libration-door.md` | 13,676 | `21b493558f10948bbd99559e0fcad5f0f0831bab9b77f0719839e47a397483ab` | kind door, agent none ("the CI door"), no round, no B heading | RECORDS REFUSED | 1, 1 (its line 189, length 27) | 0 | passes | `not_carried`, hd:164 |

- **The three digests.** Each equals the brief's value (`shasum -a 256` in H's REC).
- **The CI review is held.** Its reason is the shortest form the existing reasons use for a screen hit: "read at this unit's base, the ruling-text screen classes at least one run in its bytes as new, so the hand keeps it back". It gives no ending and no account of the review's grounds. The field rule takes it (`check` exit 0, W-2).
- **8043's save is in the lane.** `check` admits it there: it is no `signing_door` row, and none is typed.
- **The final maker** is `exchange/session-2026-10-11-claude/M-T3-TRAIL-LEDGER-prep-r6-8053-report.md`, sha256 `"at-dry"`.

**The lane sentence (hd:6-8) re-run over all 16 lane rows** (evidence/lane-place.txt, evidence/lane-screens.txt):
- Under both copies: `done 06:24:19Z rows 32 rows-with-NEW 0`, so every row reads NEW 0.
- `carry.guard`: passes on 16 of 16.
- `<HOME>` substitutions: 7203's carried form has 4, disclosed by its carried header line.
- The private-path count reads one line in door 7222's carried form (`home-abs 1 tilde-slash 1`, `private lines 1` under each copy). This is the line 8037 (For root 3) and 8043 (A6) read as a count of such paths that quotes their prefixes. That count is mine; it is not one of the engine's tests, and the engine's tests (the screen and the guard) refuse no lane row. I did not move the row; see For root.

## Item (5): the class, swept

Program: witness_8053.py's `ITEM 5` over the manifest and the hand (H's REC, byte-equal). For every `[[decisions]]`, lane and `not_carried` row it checks:
- the file exists in REC;
- a pinned sha256 equals the file's;
- a decisions row's door is a door's (item (1)'s test);
- a `last` equals `carry.report`'s last line;
- a reason giving an ending matches that last line;
- a decisions row's round equals the round the save's name gives.

| where | rows (decisions, lane, not_carried) | mismatch | test |
|---|---|---|---|
| HEAD0 | 45, 14, 22 | door 7206, R1-R3: no DOOR- save reads as that door and round; the saves under that number are M- | a decisions row's door is a door's |
| HEAD | 44, 16, 23 | none: `MISMATCHES 0` | — |

- **HEAD0 has one mismatch only.** Every lane pin equals its file; every `last` equals the report's (7039, 7098, 7141, 7165, 7266 `REFUSED`; 7099, 7186, 7222 `SAFE`); the ten SAFE and four REFUSED endings each match their report's last line; every decisions round matches its save's name. 7266's save carries no `-rN-` and reads as round 1, its row's round.
- **No sha256 differs from its row, so nothing was re-pinned.**
- **Red control** (evidence/witness-control.txt, six changes plus one hand byte): `ITEM 5: … MISMATCHES 6`. They are the 7039 round, the 7203 maker row, the 7039 `last` set to SAFE, 7099's sha256 after the byte change (`NOT re-pinned`), and 7034's reason given `ends REFUSED` against its SAFE.
- **The final maker** is outside the class rows: `"at-dry"`. The engine pins it at each dry (W-2).

## Witnesses

**W-1 scope and cut-only.**
- `git diff --stat HEAD0 HEAD` → ` tools/landing/manifests/t3-trail-ledger.toml | 36 ++++++++++++----------------`, ` 1 file changed, 15 insertions(+), 21 deletions(-)`.
- `tomllib.load` → `toml ok`.
- **The cut-only proof.** scripts/cutproof_8053.py is 8037's, with ALLOWED re-pointed to item (4)'s four whole lines. Before the character matcher runs, each is removed from the HEAD side (or, for the final maker's line, put back), so no span is admitted inside the matcher. Run as `cutproof_8053.py <F>/clone HEAD0 HEAD` (evidence/cutproof.txt):
  - `CUT-ONLY tools/landing/manifests/t3-trail-ledger.toml: opcodes {'equal': 29, 'delete': 13}; deleted 683 characters; other opcodes 0`;
  - the four rows: `insert 1 whole line at head line 138: lane row for 8037's save`, `… 139: lane row for 8043's save`, `… 164: not_carried row for the CI review`, `replace 1 whole line at head line 122: final_maker path`;
  - `CUT-ONLY: paths 1 MISMATCH 0`, `CODE: files 2 MISMATCH 0`, `rc=0`.
  - The 683 characters are 10×21 + 107 + 158 + 208.
- **Red control** (evidence/cutproof-control.txt): the HEAD manifest with two words added to 7266 A10's disposition gives `replace 14->3 at head line 447: NOT ALLOWED`, `CUT-ONLY: paths 1 MISMATCH 1`, `rc=1`.

**W-2 check and dry** under N's engine (`<F>/fresh`'s `tools/landing`). The manifest comes from HEAD's tree, and the stand-in hand holds the 39 REC files above plus my save. Stand-ins (scripts/standin_8053.sh; evidence/standin.txt): `ii main 5cf00c816467820f3b96e643ae4e5403ac5d6fd9 parents d8cb12a7d76a47a5f94ee14ed3082e9d806d3657 paths [exchange/CHECKER_CHANGES.md ] … porcelain 0` and `i main d8cb12a7d76a47a5f94ee14ed3082e9d806d3657 fresh porcelain 0`. These lines are over a draft save of this report (204 bytes, sha256 `4c5f756b5857c8c1…`, read as `maker 8053 round 6`, guard passes):
- (i) N: `pre-i check exit=0: CHECK: every pre-merge refusal passed for T3-TRAIL-LEDGER on main at d8cb12a7d; register entry 47 is next; nothing written`; `pre-i dry exit=0: PACKAGE a44d9b296fae2dc5 — …`.
- (ii) N plus one entry: `pre-ii check exit=0: CHECK: every pre-merge refusal passed for T3-TRAIL-LEDGER on main at 5cf00c816; register entry 48 is next; nothing written`; `pre-ii dry exit=0: PACKAGE d62550ef00628401 — …`.
- **Hand-fed** (scripts/handfed_8053.py; evidence/handfed-pre.txt): `w2-pre-i-out: hand-typed fields read 91; absent from a text []`, and the same for ii. The two dries differ only in generated words: DRY-STAMP.json's main, package and digests; the provisional-entry list in the banners, the log entry and land-msg; land-msg lines 17 and 114. The eight READMEs are byte-identical.
- **The both-sides set** (`comm -12` of `git diff --name-only MB N` (27 paths) and `MB HEAD` (9 paths); evidence/both-sides.txt): `ARCHITECTURE_MAP.md` and `exchange/CHECKER_CHANGES.md`, each with its `[[merge.file]]` row (hd:37-45). Both dries read them by their rows. Stand-in ii adds only the register, already in the set.
- **The final dries** over this report's real save are in COMPLETION.json (`dry_i`, `dry_ii`, with both CHECK and PACKAGE lines), with their hand-fed lines (scripts/complete_8053.sh, run after this file was final). A report cannot hold its own save's digest.

**W-3 the installed screen.**
- **File mode before the commit** (evidence/precommit-screens.txt): my message `classes {}`, `NEW at []`; the manifest `classes {'PRIOR': 12}`, `NEW at []`; private lines 0 each, `done 06:19:04Z rows 2 rows-with-NEW 0`.
- **File mode over the draft dries** (scripts/screens_8053.sh, under both copies; evidence/screens-pre.txt): every text of both dries (land-msg, its dry copy, log-entry, banner, banner-wrapped, DRY-STAMP.json and the eight READMEs), each dry's banner-wrapped joined, each dry's land-msg with the bridge paragraph joined before the trailer block (scripts/join_8053.py, the template of W/6319/tools/bridge_a44.py from line 160, sha256 `27b94fe59ce5eeda…`, its tree, capture and web values as placeholders), the manifest as committed, my commit message, and the carried forms of 8037's and 8043's saves and of my draft save. Result: 37 files, `done 06:39:44Z rows 74 rows-with-NEW 0`, with every row `rc 0`, `NEW at []` and private lines 0.
- **The rows over the final dries and the real save** are in COMPLETION.json.
- **Range mode** (`python3 -I W/6319/tools/r241_screen.py <F>/clone HEAD --frm MB --json …`; runs/range-screen.txt): `FAILING HITS: 27 | by class: {'BRANCH-MESSAGE': 5, 'PRIOR': 22} | T1 5 T2 22 | messages 46 | …`, `rc=0`, NEW 0. The five BRANCH-MESSAGE rows lie in older commits' messages (`05d90d716`, `156e49ee7`, `d57536993` twice, `def1c7799`), none in mine. The 13 rows on the manifest are PRIOR.
- **No span was printed or quoted.**

**W-4** (scripts/w4_8053.py over `git -c core.quotePath=false diff -U0 MB HEAD`, by hunk position; evidence/w4.txt): `W-4 2f2f1ef9f..59337b088: added lines 1825; added lines beginning with a plus sign 0; quoted-path header lines 0`, and `numstat added total 1825`.

**W-5 the A3 scan.**
- `python3 -I W/6319/tools/push_scan.py <F>/clone N HEAD <F>/clone N` (sha256 `9e80d041a1f4b4c9…`; evidence/a3scan.txt): `push set d8cb12a7d..59337b088: 330 objects {'commit': 46, 'tree': 189, 'blob': 95}; commits 46`, `walled paths: 0`, `hits by class: {'person-data:email': 46}`, `scanrc=0`.
- **The hits, classed** (scripts/a3class_8053.py; evidence/a3class.txt): 46 of 46 messages `email hits 1; without its Co-Authored-By lines 0; Co-Authored-By lines 1; every such address in the engine's trailer set True`. Every email hit is a Co-Authored-By trailer. No address was printed.

**W-6 modules**, serially, on `<F>/merged`:
- **The tree.** Merge commit `269f28cc7755906d875eef647a117ffb03d8b847`, parents N and HEAD, tree `af0b66439b02…`. The register is resolved by the manifest's rule: N's file whole, 652,741 bytes, then the unit's 14 lines (12,799 bytes) over MB. `python3 -I -B tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. Its manifest is `cmp`-equal to HEAD's.
- **The runner.** scripts/w2tests_8053.sh drives scripts/run1_8053.py, which polls the marker and the oracle and removes my two containers before and after each module. SPINE_TEST_WORKER=8053, `PYTHONDONTWRITEBYTECODE=1`. Before the launch at 06:25:58Z: marker absent, oracle count `0`, test-agent count 4.
- **The class.** `test_landing_engine` on N has the classes `Stub` (line 86) and `LandingEngine` (line 644). Only `LandingEngine` reads the manifests folder (lines 792, 811, 813), so it is the class run.
- `test_t3_trail`, 3.12 venv (W/6406/venv312, Python 3.12.14): `Ran 17 tests in 0.049s`, `OK`, `exit 0 wall 5.2s` (runs/test_t3_trail-py312.log).
- `test_landing_engine.LandingEngine`, 3.12 venv: `Ran 127 tests in 1767.044s`, `OK`, `exit 0 wall 1772.4s`, load1 259.34 at its start (runs/test_landing_engine.LandingEngine-py312.log). It loads every real manifest, this one among them.
- `test_t3_trail`, macOS 3.14.3: `Ran 17 tests in 0.049s`, `OK`, `exit 0 wall 5.2s` (runs/test_t3_trail-mac314.log).
- **The driver** ended `2026-11-10T06:55:44Z done` (runs/w2tests.txt). There was no red, so nothing was re-run. `docker ps -a` names for 8053 after it: `0`.

**W-7 the save.** W/8053/saves/M-T3-TRAIL-LEDGER-prep-r6-8053-report.md is made by scripts/save_8053.sh after this file is final. It opens with `*Saved verbatim from the report of maker 8053 on T3-TRAIL-LEDGER; nothing below this line is added or removed.*`, then one empty line, then this file's bytes unchanged. The script prints `blank True body==FINAL True` and copies it into the stand-in hand. Its bytes and sha256 are in COMPLETION.json.

## Gate waits

None. STREAMS/GATE-ACTIVE was absent at every read: 06:05Z, 06:19:48Z before the dries, 06:25Z before the driver (when the oracle count read `0`), 06:55Z, and every 20 s poll of my monitor. The runner never wrote evidence/gate-waits.txt. Total 0 s, so the stop stays 11:04:27Z.

## Slips

1. **A zsh word-split.** My first launch of the lane read and lane screens passed sixteen names as one word under zsh, so both runs failed at once and wrote nothing usable. I re-ran them through a names file.
2. **A crashed reader.** My first fix of the reader script had an f-string syntax error and ran nothing. Before that, one run had written one lane report's last line (108 characters of its own words, no person data) into evidence/lane-place.txt. That file was overwritten by the corrected run, which prints such a line only by its length.
3. **A BSD `xargs` flag.** I passed `xargs -a`, which BSD `xargs` refuses; nothing ran.
4. **A file outside my folders.** One command wrote and then removed a list file under `/tmp`, outside my scratch folder; it held only repository path names.
5. **A label I corrected.** witness_8053.py first labelled a round mismatch "not a door's"; I corrected the label before the recorded runs. The verdicts did not change.

## For root

1. **Copy into REC:** my save, W/8053/saves/M-T3-TRAIL-LEDGER-prep-r6-8053-report.md (bytes and sha256 in COMPLETION.json). It is the final maker's `at-dry` pin.
2. **A later landing must re-measure:**
   - `check`, a fresh dry and the installed screen on the main of its hour (my dries are on N and on N plus one entry);
   - the both-sides set, by the two name lists;
   - every lane save on the newest corpus (23 founder files here);
   - the CI review's hold, which the screen sets today (NEW 1).
3. **Door 7222's lane row.** One line of its carried form counts under the private-path test (`home-abs 1 tilde-slash 1`). The engine's tests (the screen and the guard) do not refuse it, and I did not move it. Whether the lane sentence's "no home or temporary path" holds of it is a reader's call, as 8037 and 8043 left it.
4. **Not run by me:** `test_fictional_register` and `test_pii` on the merged tree (the brief allows only the W-6 modules), CI, and the Linux leg. Only CI decides on 3.12 Linux.
5. **KEEP-BRANCH:** `claude/t3-prep-7249`. My commit lives only in `<F>/clone`, its stand-ins and `<F>/merged` until root pushes.

COMPLETE
