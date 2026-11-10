*Saved verbatim from the report of maker 8041 on BARE-APPEAL-END; nothing below this line is added or removed.*

#8041 — MAKER bae-replay: BARE-APPEAL-END's nineteen prep commits made again on main d8cb12a7d, so the test module at the tip is the module the landing writes; proved per path; the manifest's engine fields brought to the new base; check and dry pass on main and on a stand-in with one more register entry

**Status: COMPLETE.** Nineteen replayed commits and one manifest commit on `claude/bae-prep-8041`, head `3a0ef8e5403b68226cac2b2a8f5e1fc6569ba84b`, over main N. The replay proof reads `REPLAY PROOF: rows 155 OK 155 MISMATCH 0`, and each of its five controls reads MISMATCH. The test module at the head is blob `183973042c04df3fa0515f801ecf1f5a5435b119`, the file git's merge of T onto `477305100` writes, reproduced three ways. The witness sentence of each dry now gives that module 44, and the file holds 44. No executable byte moved: six `.py` paths AST-equal to the doored head `e89972956` with `new 0`, the test module equal to it plus main's one added method, both `.tsx` blobs equal to T's. Nothing was pushed to origin.

Why: the engine's witness rule counts each test module's total at the tip (main's `tools/landing/facts.py:109-137`, `witnesses`; rendered by `tools/landing/texts.py:454-466`, `witness_sentence`), and main added one test to `packages/spine/tests/test_overlay_release.py` after the unit's base. Root's entry of 2026-11-10 08:21 IST ruled the replay.

Names: W the campaign folder. `<F>` my folder `bae-replay-8041` under the worktrees folder: `<F>/clone` (my clone, which holds the branch), `<F>/headtree` (a detached worktree of the head, where the modules ran), `<F>/origin-i.git` and `<F>/origin-ii.git` (local bare stand-ins borrowing my clone's and the hand's stores), read through `<F>/fresh-i` and `<F>/fresh-ii`, `<F>/eng` (an archive of N's `tools/landing`), `<F>/s` (the stand-in hand and the dries' outputs). `scripts/…`, `evidence/…`, `runs/…`, `screen/…`, `msgs/…`, `drafts/…`, `saves/…` are under W/8041. M = `2f2f1ef9f1f56589470fb041146738baefaf373d` (the prep's base); N = `d8cb12a7d76a47a5f94ee14ed3082e9d806d3657` (main at my start); G = `4773051004353b43886a56cd9a52ea9c5c6dd847` (N's parent, GS1-EM2's landing); T = `177d2996e72b368b1e2642a5fd5c79861eb382e1` (the prep head); Y = `e89972956d87dd13bd5bf38b2b254d996e36d072` (the doored head); R = `abf8c5f55c26f7a327fa085218c844efaca7e8b4` (the replay's last commit); head = `3a0ef8e5403b68226cac2b2a8f5e1fc6569ba84b`; S_ii = `ac716ce4cb5cfe03e26fd84da698fcf8702ef5e6` (the stand-in commit). CC the register of checker changes; "toml" the manifest. The brief's sha256 was checked before my first write. STARTED reads 2026-11-10T02:58:41.551507+00:00; every time is from `date -u`.

## Main

At my start (02:59:01Z) `git ls-remote` of origin printed N for `refs/heads/main`, T for `claude/bae-prep-7265`, Y for `claude/bare-appeal-end-7158`, `0e513588b…` for `refs/pull/368/head` and `c4cb35445…` for `refs/pull/369/head`. N's parent is G, G's parent is M; M is the merge base of N and T. At my finish (06:00:50Z) main read `d8cb12a7d76a47a5f94ee14ed3082e9d806d3657`, unchanged, so no dry on a newer main was owed.

Measured at the start, each as the brief's lead had it: `git rev-list --count M..T` 19, merges 0. The both-sides set over M (`git diff --name-only M N` against `git diff --name-only M T`, compared by `comm -12`): `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md`, `packages/spine/tests/test_overlay_release.py`. `git diff --quiet G N -- packages/spine/tests/test_overlay_release.py` exit 0. `git merge-tree --write-tree` of T onto G and onto N each give that path blob `183973042c04…`. `grep -cE '^\s+def test_'`: M 33, N 34, T 43, that blob 44. M's CC is a byte prefix of N's (643,575 of 652,741 bytes) and of T's (649,326). STREAMS/GATE-ACTIVE and STREAMS/DRAIN absent.

## The branch

`claude/bae-prep-8041` in `<F>/clone`, created at N, then moved to R by `update-ref` after the proof, then the manifest commit. Refs fetched outside refs/heads and checked against the brief: `refs/prep/t` = T, `refs/prep/y` = Y, `refs/prep/pr368` = `0e513588bde52acf0e4c2e35783333106a3ff7ed`, `refs/prep/pr369` = `c4cb354453d493b9ec4555af5d964c98ab76f6fa`. The clone borrows the hand's common store by `--reference`. **Branch sha pushed: none to origin.** The head reached only my two local stand-ins, by `update-ref`, after the A3 scan.

| # | new | parent | original |
|---|---|---|---|
| 1 | `1706f0ef6` | `d8cb12a7d` (N) | `592c3a78e` |
| 2 | `c909bb4db` | `1706f0ef6` | `525ece2bd` |
| 3 | `244dd1642` | `c909bb4db` | `724ad6d11` |
| 4 | `f81e06af7` | `244dd1642` | `ec04ba2e6` |
| 5 | `cb297d1be` | `f81e06af7` | `84df538df` |
| 6 | `d17b8ef6a` | `cb297d1be` | `ed8d609c6` |
| 7 | `2798486e4` | `d17b8ef6a` | `503a3346b` (the register and the map) |
| 8 | `4237b149e` | `2798486e4` | `bfa5db47e` |
| 9 | `55b4960bb` | `4237b149e` | `59c8e5fba` |
| 10 | `a6ed82e0a` | `55b4960bb` | `e4fb5aa91` |
| 11 | `1a0ec847c` | `a6ed82e0a` | `692c46309` |
| 12 | `9f3879158` | `1a0ec847c` | `8ab31cd9f` |
| 13 | `df0791a81` | `9f3879158` | `ee8088b6f` |
| 14 | `20cef2cce` | `df0791a81` | `59de0ea67` |
| 15 | `59f486221` | `20cef2cce` | `9fa231b79` |
| 16 | `3a39a564d` | `59f486221` | `d65ea8f7c` |
| 17 | `86793b9fc` | `3a39a564d` | `bab2f046d` (the manifest) |
| 18 | `09c2b959b` | `86793b9fc` | `f9dd71ebb` |
| 19 | `abf8c5f55` (R) | `09c2b959b` | `177d2996e` (T) |
| 20 | `3a0ef8e54` (head) | `abf8c5f55` | none: item 2's engine fields and item 4's cut, the manifest alone |

Full shas are in COMPLETION.json. Each replayed commit keeps its original's message and author line byte for byte (the proof's `message` and `author` rows); its committer name and address are the original's and its commit date is the replay's.

Files changed, N → head (`git diff --numstat`; sha256 of the head's blob, first 16 hex; `evidence/files-table.txt`):
| path | lines | sha256 |
|---|---|---|
| `ARCHITECTURE_MAP.md` | +2 -1 | 62138729af054a5b |
| `exchange/CHECKER_CHANGES.md` | +18 -0 | 078dd2db646e2a5c |
| `packages/spine/api/console_api.py` | +19 -8 | 33b5388e2057738a |
| `packages/spine/appeal.py` | +64 -10 | b11c8bacaec083bd |
| `packages/spine/console/holds.py` | +14 -2 | 8866da72162f65a2 |
| `packages/spine/escalation.py` | +6 -0 | 85a3b4814033c7c8 |
| `packages/spine/tests/test_overlay_release.py` | +695 -0 | ae3f8cb933492369 |
| `packages/spine/triage/handoff.py` | +7 -0 | 02f10bc34a44cad0 |
| `packages/spine/triage/release.py` | +67 -15 | 72bdc34a69d96794 |
| `tools/landing/manifests/bare-appeal-end.toml` | +241 -0 | cbc44e9e90e7fe04 |
| `web/src/console/Holds.test.tsx` | +56 -0 | 5790922d20d3feb6 |
| `web/src/console/Holds.tsx` | +27 -0 | e852d8811a982c94 |

The eight code paths other than the test module carry the same sha256 as T's blobs.

Revert of this step, if root wants it gone: `git -C <F>/clone worktree remove --force <F>/headtree`, then `rm -rf <F>`; the branch lives only in that clone, nothing was written in the hand's checkout or on origin, and T, Y and every other unit's branch are untouched.

Stacking (`evidence/stack.txt`): `git log --oneline M..T` lists 19 commits. `git for-each-ref --contains` of `592c3a78e`, `d65ea8f7c` and T over my clone's refs names `refs/prep/t` and `refs/remotes/origin/claude/bae-prep-7265` alone. Over origin's heads by `git ls-remote --heads` (553 heads, 553 present in my store), the heads that contain `592c3a78e` are `refs/heads/claude/bae-prep-7265` alone. **This search does not reach other makers' separate clones.**

## 1. The replay

Builder: `scripts/replay_8041.py <F>/clone M T N` (from 7265's `replay_7265.py`; plumbing only, a temporary index and `commit-tree`). For each original of M..T and each path it touches: CC takes N's file followed by the original's file minus M's file, after a check that M's file is a byte prefix of the original's; the map, at `503a3346b`'s replay alone, takes `tools/archmap.py`'s output over that commit's own tree; the test module takes `git merge-file -p` of N's blob and the original's blob over M's blob, a conflict being a stop; every other touched path takes the original's blob; untouched paths keep the parent's. Result: R, `replay rc=0`. Each of the seven merges was clean.

Before building I compared the three ways of merging the test module at each of the seven commits (`git merge-file` with the myers and with the histogram algorithm, and `git merge-tree --write-tree --merge-base=M N <original>`): all three gave the same blob at every one, `c3de86b13368`, `49ed3f9149b3`, `5f6dae738632`, `6df86ebaf321`, `01e15849b395`, `0ee7995a740a`, `183973042c04`, with 43, 43, 43, 43, 44, 44, 44 `def test_`.

Proof: `scripts/prove_8041.py <F>/clone M T N R head G`, separate from the builder (its own route for the test module by `git merge-tree`, its own map route by `tarfile`), one row per (commit, path), `evidence/replay-proof.txt`. Rows: a `prefix M` row per original; a `path` row per touched path; `untouched equal parent`, `parent`, `message` and `author` per commit; then the final rows over the head. Its final line:

`REPLAY PROOF: rows 155 OK 155 MISMATCH 0`

Its final rows read: `final paths == M..T's 12` (12 paths); the eight code paths other than the test module each `== T blob` (`final code paths at T's blob == 8`); CC `N+T-M`; the map `== regeneration`; the test module `head=183973042c04 merge-tree G T=183973042c04 N T=183973042c04` and `N == G at the path`; the manifest `at the replay tip == T's blob` and `HEAD over the replay tip changes it alone`. The map row at `503a3346b`'s replay: `new=b0f88204fc8e regeneration over this tree`.

The merged test module, three ways (`evidence/gmerge.txt`): `git merge-tree --write-tree G T` at the path gives `183973042c04df3fa0515f801ecf1f5a5435b119`; the engine's own merge command (`tools/landing/merge.py:254-255`, `git -c merge.conflictStyle=merge -c user.name=… -c user.email=… merge --no-ff --no-commit`), run by hand on a throwaway worktree at G with T, leaves that path merged with the same blob on disk and in the index (the unmerged paths are the map and CC, which their rows resolve; the merge was aborted and the worktree removed); and the head's blob is the same. `git diff --quiet G N -- packages/spine/tests/test_overlay_release.py` exits 0.

Controls (`scripts/controls_8041.sh`, `evidence/controls.txt`), one byte more on the throwaway ref `refs/control/8041`, deleted after each:
| path | proof's last line | rc | ref |
|---|---|---|---|
| `packages/spine/triage/release.py` | `REPLAY PROOF: rows 155 OK 152 MISMATCH 3` | `control prove rc=1` | `control ref deleted` |
| `web/src/console/Holds.tsx` | `REPLAY PROOF: rows 155 OK 152 MISMATCH 3` | `control prove rc=1` | `control ref deleted` |
| CC | `REPLAY PROOF: rows 155 OK 153 MISMATCH 2` | `control prove rc=1` | `control ref deleted` |
| `ARCHITECTURE_MAP.md` | `REPLAY PROOF: rows 155 OK 153 MISMATCH 2` | `control prove rc=1` | `control ref deleted` |
| the test module | `REPLAY PROOF: rows 155 OK 153 MISMATCH 2` | `control prove rc=1` | `control ref deleted` |
`git for-each-ref refs/control` then lists 0 refs.

Object line (`scripts/objline_8041.py`, 7265's unchanged; `evidence/objline.txt`): `objects 162 {'commit': 20, 'tree': 97, 'blob': 45} trees fed 97 refused or differing 0`; `ls-tree -r -t entries 2519 repeats 0`.

The register (`scripts/regproof_8041.py <F>/clone N N head`, 8020's unchanged; `evidence/regproof.txt`): `after == main's file + after's addition: True; lines changed 0`, `mojibake marker (U+00E2) in the addition: 0`, `REGISTER PROOF: hunks 1 problems 0`, `regproof rc=0`. And `evidence/reg-addition-cmp.txt`: T's addition over M is 5,751 bytes, the head's addition over N is 5,751 bytes, the two equal, and the head's CC is N's file followed by it. Entry 44's heading stands at the head's CC :3288.

**Bytes that moved outside item 1's rules: none.** No byte of the register entry moved: the engine's `register_append` and `check` took the heading as it stands (`register entry 47 is next` on (i), 48 on (ii); `lands as entry 47` and `48`). The map took its regeneration; nothing was edited by hand.

## 2. The manifest

One commit, `3a0ef8e54`, the manifest alone (`git diff --numstat R head`: `5 8`). By field:
| field | was (at T) | is |
|---|---|---|
| `[unit].branch` | `claude/bae-prep-7265` | `claude/bae-prep-8041` |
| `[unit].base` | M | N |
| `[[merge.file]]` for `packages/spine/tests/test_overlay_release.py`, `line-for-line` | present | removed (four lines with the blank one before it) |
| `[[merge.file]]` CC `register-append` and the map `regenerate-map`, each `clean_ok` | present | unchanged |
| `[records].final_maker` | `…/M-BARE-APPEAL-END-prep-8020-report.md`, `at-dry` | `…/M-BARE-APPEAL-END-prep-8041-report.md`, `at-dry` |
| `[records].lane` | 12 rows | 13: 8020's save added after 7265's, sha256 `83dfdbdec47cf9005771202a8931146c7763c81be99d39a823d2e7cb012b6d03` |
| `[substance].what_it_is` | — | item 4's cut, below |

No other records row moved and no decisions row was added: `not_carried` 2, `decisions` 18.

The merge rows. Over the new merge base N the branch's own side is the twelve paths and main's side is empty, so the both-sides set is empty on (i); on (ii) main's side over N is CC alone (`git diff --stat N S_ii`: 1 file, 6 insertions), so the set is CC; both name lists for each, and the new merge base (N), are in `evidence/both-sides-new.txt`. The engine refuses a declared line-for-line row whose path is not changed on both sides (`tools/landing/merged.py:40-41`), and admits a `clean_ok` row either way. With the two rows that remain, check and dry pass on (i) and on (ii) (item 3).

`final_maker`: `carry.report` reads the name `M-BARE-APPEAL-END-prep-8041-report.md` as `maker 8041, first` (the agent from the name's `-NNNN-report.md`, no round in the name; `tools/landing/carry.py:60-69`), and its save's header names the same role and number (`evidence/e2fast-saves-draft.txt`, over the draft save: `maker 8041, first`, guard `passes`, private lines 0).

8020's report, by the lane test, over its save copied from REC (43,979 bytes, sha256 `83dfdbdec47cf9005771202a8931146c7763c81be99d39a823d2e7cb012b6d03`, equal to W/8020/saves'): the carried bytes under the shipped screen and the copy set to N, `classes {'PRIOR': 3} NEW at [] private lines 0` each (`evidence/screen-save-8020-carried.txt`, `done 03:13:39Z rows 2 rows-with-NEW 0`); private-reference lines 0 and `carry.guard` `passes` (`evidence/e2fast-saves-pre.txt`). So it stands in `lane`.

Coverage (`scripts/coverage_8041.py`, 8020's with the final maker changed to 8041 so 8020's report is read; `evidence/coverage.txt`): every carried report `missing [] extra [] duplicated []`; `reports 15 ids in reports 52 ids on rows 52 rows 18 doors with rows 8`. 8020's report holds no id in the engine's heading form.

The re-read of every hand field and comment against the new base and the remaining rows: the merge comment (toml :26-27, the register and the map each with a row, `clean_ok` admitting both shapes) and `merge_note` (toml :131, the register's append, the map's regeneration, a conflict in any other file refusing) each hold with the two rows: the engine refuses a conflicted path that no row admits (`tools/landing/merge.py:261-262`). `checker_moves`, `revert` and `what_it_does_not_do` say nothing about how the test module merges. No sentence was made false by the new base, so no other cut. Of the unit's added lines, I read every sentence that names a path main changed since M (`intake/tripwire.py`, `damper.py`) or states main's behaviour: the docstring of `_appeal_bodies` and W-BA-END's speak of the grave lists conditionally on the tree holding them, and N's `tripwire.py` holds both lists at `v1.7`; `damper.drain_overflow` and `damper._open_queued_appeal` stand at N's `damper.py:999` and `:974`; the added lines carry no `path:line` cite. None is false over N, so nothing was cut there and no `.py` path moved.

The message, composed fresh (`msgs/manifest-commit.txt`), screened in file mode before the commit in a separate step: shipped and the copy set to N `classes {} NEW at [] private lines 0`, `done 03:15:06Z rows 2 rows-with-NEW 0` (`evidence/screen-msg.txt`). The edited manifest and its title in capitals and with its first letter capital, before the commit: `done 03:17:32Z rows 6 rows-with-NEW 0` (`evidence/screen-manifest-pre.txt`). The committed message equals the screened file byte for byte (`raw message == screened file`).

## 4. The one optional cut

**Narrowed**, on the hand's reading of 2026-11-10. In `what_it_is` the sentence beginning "The seat then confirms" lost its first two clauses, from "The seat" through the semicolon and the space after it, and the word after the cut took a capital (one case flip). What stays of that sentence says that an unreachable person's card stays live until a named human confirms, which the register's ceiling bullet states and W-BA-3 walks. Every remaining sentence of the field is true over its whole population, and the field still says what the unit does: its first sentence names the act on the third kind of card, then the `_same_words` change and the draft mark. The deleted clauses named the walked path, and the ceiling bullet's case of an open `handoff_unconfirmed` task is one where the exit they named refuses after the confirmation.

E1, the cut-only witness (`scripts/cutonly_8041.py <F>/clone R head`, 8020's with item 2's engine lines; `evidence/e1-cutonly.txt`): `inserted 203`, every insertion `engine row`: `head:15 +4 chars` (the branch), `head:17` four spans of 5, 10, 3 and 15 characters (the base), `head:95 +2 chars` (the final maker's number), `head:109 +164 chars` (8020's lane row); `head:118 case flip`. Result: `CUT-ONLY: files 1 inserted chars 203 unadmitted 0`, `e1 rc=0`. Control (`evidence/e1-control.txt`): one word inserted at toml :118 in a throwaway copy, `head:118 +7 chars NOT ADMITTED`, `CUT-ONLY: files 1 inserted chars 210 unadmitted 1`, `e1 control rc=1`.

## 3. The dries (drafts)

Stand-ins (`scripts/standin_8041.sh`, `evidence/standin.txt`): (i) `<F>/origin-i.git` holding N; (ii) `<F>/origin-ii.git` holding S_ii, one single-parent commit on N in the `land:` form (identity `standin-8041` at `example.org`, a fixed date), whose only change appends one fictional entry headed 47 and its landing note to CC (`git diff --stat N S_ii`: 1 file, 6 insertions). Its scan before it entered a stand-in: `walled paths: 0`, `hits by class: none` (`evidence/scan-standin-ii-main.txt`). Each read through a fresh clone whose origin URL is GitHub's, redirected by `insteadOf`. Engine: that fresh clone's `tools/landing` on `PYTHONPATH`. Hand: `<F>/s/hand`, the fifteen saves copied from REC (each sha256 equal to REC's and to W/8020/saves', `evidence/hand-copy.txt`) and my save. Runner: `scripts/w2_8041.sh` (8020's re-pointed).

These lines are **drafts**: dried from the committed head over a 245-byte draft of this report saved as the final maker's. The final maker's sha256 is pinned at the dry, so the final dries over this report's real save print other PACKAGE lines; they stand in `evidence/final-dries.txt` and COMPLETION.json.

**(i) N, draft:**
- `CHECK: every pre-merge refusal passed for BARE-APPEAL-END on main at d8cb12a7d; register entry 47 is next; nothing written`
- `PACKAGE e5ea73d293693181 — the texts are in <S>/w2/w2-h1-i-out; the signing door's report must quote this line.`
- `lands as entry 47`

**(ii) S_ii, draft:**
- `CHECK: every pre-merge refusal passed for BARE-APPEAL-END on main at ac716ce4c; register entry 48 is next; nothing written`
- `PACKAGE 12966fb7e0d36c3f — the texts are in <S>/w2/w2-h1-ii-out; the signing door's report must quote this line.`
- `lands as entry 48`

A trial of the same tree as a throwaway commit (`d0baeb46d`, never on the branch, scanned first, `evidence/scan-t1-*.txt`) dried before I committed: `PACKAGE 48babe2a2736caa3` on (i) and `PACKAGE 98691607ed6d7b4d` on (ii), with `register entry 47` and `48`.

The witness-count pair (`scripts/witness_8041.py`; `evidence/witness-h1-draft.txt`), on each draft dry: the witness sentence reads `10` `def test_` added and the module's total `44`; `grep -cE '^\s+def test_'` over the head's blob `44`, and over the same path in `git merge-tree --write-tree <that main> head` `44`; `WITNESS PAIR: sentence 44 file 44 merge-tree 44 equal True` on (i) and on (ii). `Holds.test.tsx` beside it: `2` calls added, `of the module's 45 calls and 2 .each tables`, the same as T's dry (`evidence/witness-T.txt`, read from the dry texts in W/8020/work, which give the test module 43 against a merged file of 44).

Hand-fed (`scripts/handfed_8041.py`, 8020's unchanged but its docstring; `evidence/handfed-h1-draft.txt`): `w2-h1-i-out: hand-typed fields read 39; absent from a text []` and the same for `w2-h1-ii-out`; the five READMEs `byte-identical`; the lines that differ are all generated: DRY-STAMP's digests, the main named at `land-msg.txt:15`, the entry list at `:25` (47 → 48 and the stand-in's own entry), the number at `:81`, the banners' line 1 (the same list, and in the wrapped banner two figures the engine spells in words on one side and in digits on the other), `log-entry.txt:2`. `handfed rc=0`.

B1 (`scripts/b1_8041.py`; `evidence/b1-h1-draft.txt`): `B1 w2-h1-i-out: own-words rulings-file cites 40, outside the law list 0`, `named outside the list []`, `outside list []`; the same three for `w2-h1-ii-out`.

A3 scan (`W/6319/tools/push_scan.py <F>/clone N head <F>/eng N`, `evidence/scan-head.txt`; over S_ii, `evidence/scan-head-ii.txt`): `push set …: 162 objects {'commit': 20, 'tree': 97, 'blob': 45}; commits 20`, `walled paths: 0`, `hits by class: {'person-data:email': 20}`, at the twenty commit messages. By class (`scripts/a3class_8041.py`, `evidence/a3class.txt`): 20 of 20 `without its Co-Authored-By lines 0; Co-Authored-By lines 1; every such address in the engine's trailer set True`. Kinds and positions only.

## 5. Proofs

- The replay's table and final line, and its five controls red: section 1.
- AST, docstrings removed (`scripts/codeequal_8041.py <F>/clone Y head --paths-from M T`, 8020's plus that option so main's own moves since Y's base are left out; `evidence/e2-py.txt`): `console_api.py`, `appeal.py`, `console/holds.py`, `escalation.py`, `triage/handoff.py`, `triage/release.py` each `ast without docstrings equal` with `new 0 removed 0`; the test module `DIFFERENT; code tokens tip 20146 head 20871 new 725 removed 0`. For it, `scripts/astdelta_8041.py <F>/clone M N Y head` (`evidence/e2-astdelta.txt`): `main added: TextedEmergencyEndsByANamedHumansOwnAttempt.test_a_TEXT_of_RESERVED_WORDS_ALONE_reaches_the_SAME_LAWFUL_END_and_a_STRANGER_VERIFIES_IT`, after `test_a_TEXTED_EMERGENCY_reaches_its_LAWFUL_END_by_a_HUMANS_OWN_ATTEMPT_then_the_CONFIRMATION_and_a_STRANGER_VERIFIES_IT`; `head == the doored head plus main's 1 added node(s): True`, `astdelta rc=0`. Controls: one `not` removed from `triage/release.py` in a throwaway copy, `ast without docstrings DIFFERENT; code tokens tip 754 head 753 new 0 removed 1`, `e2 py control rc=1` (`evidence/e2-py-control.txt`); one assertion turned in the test module's copy, `… main's 1 added node(s): False`, `astdelta control rc=1` (`evidence/e2-astdelta-control.txt`). The two `.tsx` blobs are T's (the proof's final rows).
- `python3 -I tools/archmap.py --check` at the head: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `archmap at head rc=0`. `git diff --name-status N head`: `1 A`, `11 M`; the `A` is `tools/landing/manifests/bare-appeal-end.toml` (`evidence/names.txt`).
- Ruling 241 (the shipped `W/6509/scripts/r241_6509.py`, sha256 `52c7294d196ffd55ebe27cd0103b9a31357568ffa8d0d84bafdd2d1e46233ee2`, and `scripts/r241_6509_nset8041.py`, one line apart, M set to N): my commit message and the manifest, above; the draft dries' 23 texts (the ten of each dry, the two bridged messages, the manifest), both copies, `done 04:09:39Z rows 46 rows-with-NEW 0`, every row `private lines 0` (`evidence/screens-dries-h1-draft.txt`); range over N..head, shipped with `--frm N` and the N-set copy, `by_class {'PRIOR': 17} NEW at []` each (`evidence/screen-range.txt`). The bridged message joins the bridge's paragraph by its own rule (`scripts/bridge_join_8041.py`; `W/6319/tools/bridge_a44.py`, sha256 `27b94fe59ce5eeda60b54622f03ec8246908efbcfba6e46b9fc92449d6b3468c`): `joined: disclosure 755 chars before 3 trailer line(s)` for each. The final dries' texts and this report's save: `evidence/final-dries.txt`.
- Corpus: `ls W/6319/FOUNDER* | wc -l` read `23` at 03:12:24Z before my first screen, newest `FOUNDER-RULINGS-A52-2026-11-05.md`, modified 2026-11-05T14:48:06+0530 (`evidence/corpus-before.txt`); read again at 06:01:23Z before the final screens, `23` with the same newest file and mtime, so no founder file joined and no row was run again; the reading after the last screen stands in `evidence/final-dries.txt`.
- SCREEN LEFT: `W/STREAMS/tools/r241_lead.py` itself copied to `W/8041/r241_lead.py` (source sha256 `48d8afe66d6d886f8cfb45a78ed1445b39c7065779a8d708a684d294c68311eb`), M set to N and nothing else (a one-line `diff`), run in `screen/lead/` over the head, `fails.pkl` removed unread in the same step (`evidence/screen-lead.txt`): `rulings files 19 founder files 23`, `FAILING HITS: 17`, `lead rc= 0`. Every one is at a replayed line: the test module :2504, :2506, :2554, :2672, :2682, :2787 twice; `console_api.py` :1032, :1033, :1042; `appeal.py` :160; `handoff.py` :929, :931; `triage/release.py` :96, :97, :298; CC :3304. Compared with 8020's seventeen by path, line and length (`evidence/screen-lead-compare.txt`), with its test-module lines moved by main's 107 inserted lines above the class and its CC line by N's 32 more register lines: `17 of 17 equal by path, shifted line and length`. None is in my message or the manifest, and the range screens class all 17 PRIOR. No NEW row in a doored byte or a replayed message.
- Root's two counts over `git -c core.quotePath=false diff -U0 N head`, read by hunk position (`scripts/twocounts_8041.py`, `evidence/twocounts.txt`): `added lines 1216; added lines whose text begins with a plus sign 0 []; quoted paths 0` (1,216 is the numstat's added total).
- A3 over N..head: section 3.
- `evals/check_landing.py --base N --head head` in `<F>/clone`, on Python 3.12.14 (W/6406's venv) and 3.14.3 (`evidence/check-landing-312.txt`, `-314.txt`, equal after the first line): `check_landing: base d8cb12a7d76a  head 3a0ef8e5403b  20 commit(s)  12 path(s)`; sealed set, append-only, digests and person-data each `✓` (`person-data: ✓ clean over 1216 added line(s) in 12 file(s)`); `check_landing: ✗ REFUSED — check(s) 3` (the trailers: no landing-basis trailer on a maker head, KNOWN-ROOT); `rc=1` each.

## 6. Runs

Serially, `SPINE_TEST_WORKER=8041`, `PYTHONDONTWRITEBYTECODE=1`, in `<F>/headtree` at the head, by `scripts/run1_8041.py` and `scripts/driver_8041.sh` (8020's with 8020 changed to 8041 and nothing else; the runner polls the gate marker and the oracle count before and during each module, and the driver removes my two containers after each). Before the driver: GATE-ACTIVE absent, the oracle count `0`, the test-agent count `5` (ceiling 12). Interpreters: W/6406's venv `Python 3.12.14`; macOS `Python 3.14.3`.

At the head, in `<F>/headtree` (`runs/head/`, 03:40-06:00Z; `runs/head/driver.txt`), every module whole:
| module | interpreter | result line |
|---|---|---|
| test_overlay_release | 3.12 | `Ran 44 tests in 1527.628s` `OK` |
| test_appeals | 3.12 | `Ran 42 tests in 563.671s` `OK` |
| test_archmap | 3.12 | `Ran 13 tests in 21.446s` `OK` |
| test_fictional_register | 3.12 | `Ran 13 tests in 103.866s` `OK` |
| test_pii | 3.12 | `Ran 18 tests in 204.706s` `OK` |
| test_suite_integrity | 3.12 | `Ran 6 tests in 356.264s` `OK` |
| test_stranger | 3.12 | `Ran 34 tests in 53.488s` `OK` |
| test_landing_engine (whole, every class) | 3.12 | `Ran 127 tests in 1172.466s` `OK` |
| test_landing_engine (whole, every class) | 3.14 | `Ran 127 tests in 1480.460s` `OK` |
| test_pii | 3.14 | `Ran 18 tests in 156.696s` `OK` |

In `test_overlay_release`, each named test `… ok`: W-BA-END (`test_W_BA_END_a_BARE_APPEAL_CARD_reaches_an_END_by_a_HUMANS_OWN_ATTEMPT_and_a_STRANGER_VERIFIES_IT`), W-BA-1 to W-BA-9 (`test_W_BA_1_…` through `test_W_BA_9_a_DRAINED_danger_appeal_reaches_the_SAME_END_by_the_same_ACTS`), and main's `test_a_TEXT_of_RESERVED_WORDS_ALONE_reaches_the_SAME_LAWFUL_END_and_a_STRANGER_VERIFIES_IT`. No module logged a `FAIL:` or `ERROR:` header.

The first start of `test_landing_engine` on 3.14 (04:48:15Z) was stopped by the runner at 04:51:57Z when STREAMS/GATE-ACTIVE appeared (`exit -9 wall 221.1s`); the runner removed my containers, waited, and started it again at 05:32:57Z; the result above is that second, whole run. No red, so no re-run was owed. Containers: `docker ps -a` names none of mine after the driver (count `0`); the head worktree's porcelain `0`.

`npx vitest`-equivalent, once, one lane, in `<F>/clone/web` at the head after `npm ci` (`npm ci rc=0`, `added 167 packages`): `web/node_modules/.bin/vitest run --root <F>/clone/web src/console/Holds.test.tsx src/console/ConsoleShell.test.tsx` (`runs/vitest.log`): `Test Files  2 passed (2)`, `Tests  116 passed (116)`, `vitest rc=0`.

## Gate waits

One wait, recorded by the runner (`evidence/gate-waits.txt`): start 2026-11-10T04:51:57Z (the marker appeared during the first 3.14 start of `test_landing_engine`), end 2026-11-10T05:32:57Z: 41 minutes 0 seconds. Total 41:00, so my mandatory stop moves from 07:58:41Z to 08:39:41Z. During it no test ran and no container of mine existed (`docker ps -a` count `0` at 05:19:35Z). At every other check (03:40:27Z before the driver, the dry runner's own check before each dry, and the runner's polls) the marker was absent and the oracle count `0`.

## What I could not establish

- CI's Linux 3.12 result: not run; a local pass does not prove CI.
- That no other maker's separate clone holds a commit carrying this unit's patches: my search read my clone's refs and origin's heads only.
- The final dries and the screens of this report's saved form, here: they run after this file's last byte, so their lines stand in `evidence/final-dries.txt` and COMPLETION.json, not here.

## Slips

1. In my first register read, three `git show $N:…` calls in zsh had an unbraced variable before a colon; zsh's modifier ate part of each path and git refused each. Nothing was written; re-run with braces.
2. My prover's first form counted nine code paths at T's blobs, as the brief does; the unit has eight (six `.py` beside the test module and two `.tsx`), so the first run read one MISMATCH on that row alone. I corrected the constant to 8 before reading any proof as the witness; the controls ran on the corrected prover.
3. My first AST-delta form compared module-level classes whole, so main's method inside a class read as a replaced class and the witness stopped; I changed it to compare a class by its header at module level and its body as its own container, before reading its result; its control ran on that form.
4. My first code-equality run read every `.py` path changed between Y and the head, which includes main's own moves since Y's base; it stopped on a path absent at Y. I added `--paths-from M T` and re-ran.
5. One command changed directory inside a `&&` chain, into `<F>/clone/web` before `npm ci`; it wrote only that folder's `node_modules`.
6. My first trial of the cut-only witness passed a word where it wanted a commit and git refused; I made the trial commit and ran it on that.

## Commands and result lines

Each with its verbatim result line; paths written with the names above.
- `shasum -a 256 W/8041/BRIEF.md` → `ad8b37a37baf0af36db7a1245e8330aabb181dfedce1012ffb2321685d1dec06`
- `git ls-remote …/platform.git refs/heads/main refs/heads/claude/bae-prep-7265 refs/heads/claude/bare-appeal-end-7158 refs/pull/368/head refs/pull/369/head` (02:59:01Z) → `d8cb12a7d76a47a5f94ee14ed3082e9d806d3657	refs/heads/main`, `177d2996e72b368b1e2642a5fd5c79861eb382e1	refs/heads/claude/bae-prep-7265`, `e89972956d87dd13bd5bf38b2b254d996e36d072	refs/heads/claude/bare-appeal-end-7158`, `0e513588bde52acf0e4c2e35783333106a3ff7ed	refs/pull/368/head`, `c4cb354453d493b9ec4555af5d964c98ab76f6fa	refs/pull/369/head`
- `git clone -q --reference <the hand's common store> …/platform.git <F>/clone` → `clone rc=0`, HEAD `d8cb12a7d76a47a5f94ee14ed3082e9d806d3657`
- `git fetch -q origin +refs/heads/claude/bae-prep-7265:refs/prep/t +refs/heads/claude/bare-appeal-end-7158:refs/prep/y +refs/pull/368/head:refs/prep/pr368 +refs/pull/369/head:refs/prep/pr369` → `fetch rc=0`, the four refs as above
- `git log -3 --format='%H %P' N` → `d8cb12a7d… 477305100…`, `477305100… 2f2f1ef9f…`; `git merge-base N T` → `2f2f1ef9f1f56589470fb041146738baefaf373d`; `git rev-list --count M..T` → `19`, merges `0`
- `git merge-tree --write-tree G T` and `… N T` → trees `6313cb2bf884…` and `61aa9056f0b5…`, the test module `183973042c04df3fa0515f801ecf1f5a5435b119` in each; `git diff --quiet G N -- <the test module>` → `rc=0`
- `git ls-remote --heads …` and a containment loop → `origin heads 553`, `contains-592c refs/heads/claude/bae-prep-7265`, `present 553 absent 0`
- `git branch claude/bae-prep-8041 N` → `branch rc=0`
- `python3 -I scripts/replay_8041.py <F>/clone M T N` → `replay rc=0 abf8c5f55c26f7a327fa085218c844efaca7e8b4`
- `python3 -I scripts/prove_8041.py <F>/clone M T N R R G` (first form) → `REPLAY PROOF: rows 155 OK 154 MISMATCH 1` (slip 2); corrected → `REPLAY PROOF: rows 155 OK 155 MISMATCH 0`, `prove rc=0`
- `git update-ref refs/heads/claude/bae-prep-8041 R N` → `update-ref rc=0`; checkout → HEAD `abf8c5f55…`, porcelain `0`
- `git archive N tools/landing` into `<F>/eng` → `eng rc=0`; the stand-in commit (`commit-tree`) → `SII ac716ce4cb5cfe03e26fd84da698fcf8702ef5e6 tree 60bd5eee94fe9caec2cebca54931c1fa77928a06`; `push_scan.py <F>/clone N S_ii <F>/eng N` → `walled paths: 0`, `hits by class: none`
- `bash scripts/standin_8041.sh N S_ii` → `i main d8cb12a7d… parents 477305100… ls-remote d8cb12a7d76a porcelain 0`; `ii main ac716ce4c… parents d8cb12a7d… ls-remote ac716ce4cb5c porcelain 0`
- `python3 -I scripts/e2fast_8041.py <F>/s <F>/fresh-i <F>/fresh-i BARE-APPEAL-END` (before my save) → `rc=0`, 15 rows, each guard `passes`, each `source equal` `True`
- `bash scripts/parscreen_8041.sh <F>/clone HEAD …` over 8020's carried bytes → `done 03:13:39Z rows 2 rows-with-NEW 0`
- `python3 -I scripts/coverage_8041.py <the hand's REC folder> <the edited manifest>` → `reports 15 ids in reports 52 ids on rows 52 rows 18 doors with rows 8`
- `bash scripts/parscreen_8041.sh …` over `msgs/manifest-commit.txt` → `done 03:15:06Z rows 2 rows-with-NEW 0`; over the manifest and its title's two cases → `done 03:17:32Z rows 6 rows-with-NEW 0`
- trial commit (`commit-tree`, never on the branch) → `T1 d0baeb46dbbb2db8e634a7e7b5a85b57c9ed15f5 tree c5e3cdc58bd2f98c420d1e9ec9ee2bffa14f1a50`; `push_scan.py` on each stand-in → `walled paths: 0`, `hits by class: {'person-data:email': 19}`
- `bash scripts/w2_8041.sh T1 i t1-i` → `t1-i check exit=0: CHECK: … on main at d8cb12a7d; register entry 47 is next; nothing written`, `t1-i dry exit=0: PACKAGE 48babe2a2736caa3 — …`; `… ii t1-ii` → `… on main at ac716ce4c; register entry 48 is next; …`, `t1-ii dry exit=0: PACKAGE 98691607ed6d7b4d — …`
- `git commit -q -F msgs/manifest-commit.txt` (a separate step after the screen) → `commit rc=0`, `3a0ef8e5403b68226cac2b2a8f5e1fc6569ba84b abf8c5f55c26f7a327fa085218c844efaca7e8b4 c5e3cdc58bd2f98c420d1e9ec9ee2bffa14f1a50`; the raw message against the file → `raw message == screened file`; porcelain `0`
- `python3 -I scripts/prove_8041.py <F>/clone M T N R head G` → `REPLAY PROOF: rows 155 OK 155 MISMATCH 0`, `prove rc=0`
- `bash scripts/controls_8041.sh R head` → five `control prove rc=1`, five `control ref deleted`, `controls done`
- `python3 -I scripts/objline_8041.py <F>/clone N head` → `objects 162 {'commit': 20, 'tree': 97, 'blob': 45} trees fed 97 refused or differing 0`, `ls-tree -r -t entries 2519 repeats 0`
- `python3 -I scripts/regproof_8041.py <F>/clone N N head` → `REGISTER PROOF: hunks 1 problems 0`, `regproof rc=0`
- `python3 -I tools/archmap.py --check` in `<F>/clone` at the head → `archmap at head rc=0`
- `git diff --name-status N head` → `1 A`, `11 M`
- `python3 -I scripts/twocounts_8041.py <F>/clone N head` → `added lines 1216; added lines whose text begins with a plus sign 0 []; quoted paths 0`
- `python3 -I scripts/codeequal_8041.py <F>/clone Y head --paths-from M T` → six paths `equal … new 0 removed 0`, the test module `DIFFERENT … new 725 removed 0`, `E2 PY: 2 difference(s)` (the test module's AST and token rows; read by the next line); control → `E2 PY: 4 difference(s)`, `e2 py control rc=1`
- `python3 -I scripts/astdelta_8041.py <F>/clone M N Y head` → `… head == the doored head plus main's 1 added node(s): True`, `astdelta rc=0`; control → `… False`, `astdelta control rc=1`
- `python3 -I scripts/cutonly_8041.py <F>/clone R head` → `CUT-ONLY: files 1 inserted chars 203 unadmitted 0`, `e1 rc=0`; control → `CUT-ONLY: files 1 inserted chars 210 unadmitted 1`, `e1 control rc=1`
- `push_scan.py <F>/clone N head <F>/eng N` → `push set d8cb12a7d..3a0ef8e54: 162 objects {'commit': 20, 'tree': 97, 'blob': 45}; commits 20`, `walled paths: 0`, `hits by class: {'person-data:email': 20}`; over S_ii → the same counts
- `python3 -I scripts/a3class_8041.py <F>/clone N head <F>/eng <F>/fresh-i` → 20 rows of the trailer form (count `20`)
- `evals/check_landing.py --base N --head head`, 3.12.14 and 3.14.3 → `check_landing: ✗ REFUSED — check(s) 3`, `rc=1` each (KNOWN-ROOT)
- `bash scripts/w2_8041.sh head i h1-i` → `h1-i check exit=0: …`, `h1-i dry exit=0: PACKAGE e5ea73d293693181 — …`; `… ii h1-ii` → `h1-ii check exit=0: …`, `h1-ii dry exit=0: PACKAGE 12966fb7e0d36c3f — …`; each `clone porcelain after: 0`
- `python3 -I scripts/witness_8041.py <F>/clone <that main> head <land-msg>` on each draft dry → `WITNESS PAIR: sentence 44 file 44 merge-tree 44 equal True`, `rc=0`; on T's dry texts → `WITNESS PAIR: sentence 43 file 43 merge-tree 44 equal False`
- `python3 -I scripts/handfed_8041.py <F>/fresh-i <the head's manifest> <h1-i> <h1-ii>` → `handfed rc=0`
- `python3 -I scripts/b1_8041.py …` → `B1 w2-h1-i-out: own-words rulings-file cites 40, outside the law list 0`; `B1 w2-h1-ii-out: own-words rulings-file cites 40, outside the law list 0`
- the engine's merge command at G with T, on a throwaway worktree → `engine-form merge rc=1`, `unmerged: ARCHITECTURE_MAP.md exchange/CHECKER_CHANGES.md`, `path blob on disk 183973042c04df3fa0515f801ecf1f5a5435b119; index 183973042c04df3fa0515f801ecf1f5a5435b119`, `removed rc=0`
- `r241_6509.py <F>/clone head --frm N` and the N-set copy → `by_class {'PRIOR': 17} NEW at []` each; `shipped rc=0`, `nset rc=0`
- `python3 -I W/8041/r241_lead.py <F>/clone head` (in `screen/lead/`, `fails.pkl` removed in the same step) → `FAILING HITS: 17`, `lead rc= 0`
- `bash scripts/parscreen_8041.sh` over the 23 draft-dry texts → `done 04:09:39Z rows 46 rows-with-NEW 0`
- `git worktree add --detach <F>/headtree head` → `worktree rc=0`, porcelain `0`
- `nohup bash scripts/driver_8041.sh <F>/headtree head …` → ten `rc=0` rows, `driver done` at 06:00:26Z
- `npm ci` in `<F>/clone/web` → `npm ci rc=0`; vitest → `Test Files  2 passed (2)`, `Tests  116 passed (116)`, `vitest rc=0`
- `git ls-remote …/platform.git refs/heads/main` (06:00:50Z) → `d8cb12a7d76a47a5f94ee14ed3082e9d806d3657	refs/heads/main`

## For root

1. **The save root copies into REC:** this report's own save alone, `M-BARE-APPEAL-END-prep-8041-report.md` under W/8041/saves; its bytes and sha256 are in COMPLETION.json (`final_save`), taken after this file's last byte. REC already holds the fifteen saves the manifest names besides it, 8020's among them, so none of those is copied again.
2. **KEEP-BRANCH ids:** the manifest names `claude/bae-prep-8041`, which origin does not hold until root pushes it, at head `3a0ef8e5403b68226cac2b2a8f5e1fc6569ba84b`, in `<F>/clone`. The unit's added lines name no branch and no commit id.
3. **Where my method chose between readings.** (a) The brief counts nine code paths, seven `.py` beside the test module; the unit's twelve paths hold seven `.py` in all, the test module among them, so the code paths beside it are eight, and my prover asserts eight. (b) The second route for the merged test module: the engine's own merge command run by hand at G, read at the path, rather than a dry on a stand-in at G; a dry at G would have refused at the base field, which now names N. (c) Item 4: of the two cuts open to me, deleting only the clause about the not-campus route would have left "The seat then confirms" standing as a claim about every such card; I took the cut that leaves only the conditional sentence. (d) `[basis].session` still carries the earlier session link; the brief moves the session link in my own commits' trailers, and that field is not one of item 2's, so it stays. (e) `test_landing_engine` ran whole, not limited to classes. (f) The lead screen's seventeen rows matched 8020's after moving its line numbers by the counts main inserted above them (107 in the test module, 32 in CC), with lengths equal.

COMPLETE
