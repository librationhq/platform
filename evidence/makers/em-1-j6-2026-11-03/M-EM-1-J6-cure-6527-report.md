*Carried by the landing engine, the account's home directory written as `<HOME>` (ruling 287), 2 times; the original's sha256 is `b57e8ccd6eb01c11`, as this directory's README records.*

*Saved verbatim from the report of maker 6527 on EM-1-J6; nothing below this line is added or removed.*

#6527 — maker, EM-1+J6 ruling-241 cure, round 1: COMPLETE

**Branch** `claude/em1-j6-r241-6527`, worktree `<HOME>/Work/libration-worktrees/em1-j6-r241-6527`, **head `81b5ad5d23b5eb6ad4dcb3fab07469c962ae479c`** (tree `270f0c6de9e5cedc9f424a865a6f010ef93caca6`). Built on the READY head `561c7cec83791e53e443b8e992aafd88047548f3` over main `7d9185acef112b0da5b3123350f9de6e9428066c`. Not pushed (the brief forbids a push); nothing landed. Started 2026-10-27T05:05:28Z (W/6527/STARTED); all commits made by 05:37:08Z; driver done 05:44:16Z.

Headline, as measured: the whole screen at HEAD has no NEW row (`FAILING HITS: 174 | by class: {'BRANCH-MESSAGE': 2, 'PRIOR': 172}`), the map screen has none (`{'BRANCH-MESSAGE': 2, 'PRIOR': 1}`), both message rows are PRIOR underneath, the three new messages screen to 0, and the `+` lines of `561c7cec8..HEAD` carry 8 PRIOR rows, each shown carried unchanged from the READY head. The seven guards and W-J6-1 pass on macOS 3.14.3 and Linux 3.12.15 (image), the web suite passes 12/12 files and 395/395 tests, `archmap --check` and `check_pins` exit 0, and `check_landing` prints `11 commit(s)  17 path(s)` and refuses only check 3 (KNOWN-ROOT) on all eleven commits.

## 1. Commits above `e965c3fc1`, and the old-to-new map

| commit | sha | subject | maker |
|---|---|---|---|
| E3' | `ede9de1ae27f876332ff2c0b02e3091eeffa59c0` | EM-1's third commit, rebuilt (subject byte-identical to `2a20100d9`'s) | EM-1's commit (on `claude/em1-recut-6400`), rebuilt by 6527 |
| J1' | `40a3927c3230210cb74120bf1f9df4bc19fea645` | byte-identical to `7533defd5`'s | J6's commit (on `claude/j6-recut-6491`), rebuilt by 6527 |
| J2' | `7bc5048e4a2e88117c1909098f9f4c3cb979156b` | byte-identical to `671c451f5`'s | J6's commit (on `claude/j6-recut-6491`), rebuilt by 6527 |
| J3' | `172509250cd4545aca80de6602cddaf4591f8c76` | byte-identical to `2b0668997`'s | J6's commit (on `claude/j6-recut-6491`), rebuilt by 6527 |
| J4' | `638847eaec1229b9e9bfaebf5b35e252195f776d` | byte-identical to `3824b76c4`'s | J6's commit (on `claude/j6-recut-6491`), rebuilt by 6527 |
| J5' | `34b5a1800077ee6c88d49d1ee038719ad1cf773b` | byte-identical to `561c7cec8`'s | J6's commit (on `claude/j6-recut-6491`), rebuilt by 6527 |
| X1 | `ccb430ab9c06660204752d8c36841a7ab0339ebf` | evidence: delete the folders holding EM-1's 2026-10-01 review reports | 6527 |
| X2 | `3bcaec32f56c1d2436410fd54823d08567deedad` | stack prose: re-word matched lines in place; J6's PS-106 becomes PS-108 | 6527 |
| X3 | `81b5ad5d23b5eb6ad4dcb3fab07469c962ae479c` | register: dated cure note appended after J6's re-cut addendum | 6527 |

Old to new (each tree identical; `evidence/rebuild_map.json`, `evidence/verify_rebuild.txt`):

| original | rebuilt | tree |
|---|---|---|
| `2a20100d9bd7d918e98b77990eaef601019e6a22` | `ede9de1ae27f876332ff2c0b02e3091eeffa59c0` | `33b41f4a61689bc96ac0a784d49c4131b4b943f9` |
| `7533defd5d9da7dc0c8bf5742f6bc51f7e764a0c` | `40a3927c3230210cb74120bf1f9df4bc19fea645` | `93dd6f6dd4dabe68ba2234f6adce0b42c680f5a5` |
| `671c451f5a014723465090ffb2434cc75b727e13` | `7bc5048e4a2e88117c1909098f9f4c3cb979156b` | `af7131b1f9d9689b012ea7883739e18403b00841` |
| `2b06689978ed6869ff5279600ebecf7914f01a2f` | `172509250cd4545aca80de6602cddaf4591f8c76` | `7fc8e8772db4b9f5f3c1323171002cd47384a100` |
| `3824b76c445dbb964d9f9a22c2af3616c242e81c` | `638847eaec1229b9e9bfaebf5b35e252195f776d` | `09f08b3796c993374ce2a6172582cacde4269f96` |
| `561c7cec83791e53e443b8e992aafd88047548f3` | `34b5a1800077ee6c88d49d1ee038719ad1cf773b` | `6a7f801702ac25859d3c46ee6a91a3a4567de8a4` |

Message digests (sha256, 16 hex, of the bytes after the header): E3' `41aa65f9e3a62874` against `2a20100d9`'s `dc4a6f77ddc80c42`, 33 lines each, differing line numbers `[9]`; J1'..J5' equal to their originals (`c735a6bb1c9be13f`, `9d8d2520aeca9d4e`, `326c76f7561360a0`, `6d16ad81f7b640a7`, `0362c539ac381841`). Author and committer name+email digest `ff93c13c857f240a` on both sides for all six; author dates equal; committer dates are the rebuild's clock (2026-10-27T05:08:26Z–05:08:27Z). Branch moved with `git -C T reset --keep 34b5a1800…` after `status --porcelain` was empty and J5''s tree equalled `6a7f80170…` (`evidence/branch_move.txt`).

## 2. Preflight (read-only), every value as read

All values equal the brief's; nothing was fetched. Verbatim in `evidence/preflight.txt`:
- `ls-remote origin refs/heads/main` → `7d9185acef112b0da5b3123350f9de6e9428066c	refs/heads/main` (rc 0); main has not moved.
- READY refs → `561c7cec83791e53e443b8e992aafd88047548f3`, `2a20100d9bd7d918e98b77990eaef601019e6a22`; the eight commit/tree pairs equal the brief's; the chain `7d9185ace..561c7cec8` is the eight commits in order.
- main: register `ef74ee073be79ee4daf03f07bf5d2d1873d8beec` 2200 lines 421501 bytes; settings `bdb87613bc858922db62dce462e25de3203d0c85` 202 lines 44443 bytes. READY: register `ebfb043c01c660b2a03d1b440278a8417e347889` 3049 / 557222; settings `75f48b75190876acd94edf06dd3f5d0507afbe5c` 218 / 48777; map `92bb02369bb21d96ec854b9f0b1aaadfe41c2c39` 1666 lines.
- report files under the two directories: `13`; READY code diff excluding captures: `649138` bytes; founder files: `11`; instrument sha256 `afeb9cab67ed7a908f7b8a27b5d5118d574ef3330d7a87db10f0bd13b04604f0`; `branch --list 'claude/em1-j6-r241-*'` printed nothing; T and P did not exist.

## 3. The instrument and the red at `561c7cec8`

Copied unchanged to `W/6527/scripts/r241_6509.py`; sha256 `afeb9cab67ed7a908f7b8a27b5d5118d574ef3330d7a87db10f0bd13b04604f0` (re-measured after the copy). Results, verbatim:
- corpus: `corpus: rulings blobs 18 founder files 11 normalized chars 1366929 distinct windows 1293038`
- whole: `FAILING HITS: 551 | by class: {'BRANCH-MESSAGE': 3, 'NEW': 122, 'PRIOR': 426} | T1 3 T2 548 | messages 8 | peak RSS bytes 436240384 | seconds 17.1`
- map: `FAILING HITS: 5 | by class: {'BRANCH-MESSAGE': 3, 'NEW': 1, 'PRIOR': 1} | T1 3 T2 2 | messages 8 | peak RSS bytes 493649920 | seconds 4.6`, its NEW row `ARCHITECTURE_MAP.md:832` len 32.
- T1 rows: message 3 (`2a20100d9`) line 9 len 27 underlying NEW; message 3 line 15 len 25 PRIOR; message 7 (`3824b76c4`) line 7 len 28 PRIOR.
- Multiset check (`scripts/red_compare.py`, `evidence/red_compare.txt`): the whole screen's 122 NEW rows plus the map's 1 NEW row against `new_table_561c7cec8.tsv` → `mine rows 123 lead rows 123 equal True`. Split: evidence 71 (10 files), register 22, product code 19 (18 plus the map row), tests 11.
- One difference from the lead's framing, reported first: my first comparison counted the message row in place of the map row and printed `equal False`; the lead's 123 are whole NEW plus map NEW, with the message row outside the table. No instrument was changed.

## 4. Class table (R2), written before any edit

Totals: RE-WORD 53 (the 51 non-evidence rows, the map row, whose words come from `packages/spine/triage/release.py:187`, and the message row in E3'), REPORT 71; SEALED 0; CAPTURE 0; "NEW on code" 0; founder mark on a spanned line: none. Kinds of the 51: register prose 22, comment 19, docstring 9, test title 1. The full table is embedded in section 25 (`evidence/class-table.md`).

## 5. E3': the one re-worded message line

Only line 9 of `2a20100d9`'s message changed (line-number diff `[9]`; 33 lines both sides). No other line of the sentence needed a grammar change: the new line ends so that the carried line 10 continues it. The facts kept: door 5192, journey 1, the digest prefix `242f9825...` (the journey-1 sha256 at `f97e1c88b:tools/stranger_sources.json:17`, measured), ruling 123, condition 1, base `f97e1c88b`. `msgs/e3-line9.txt` screens `FAILING HITS: 0`; the whole E3' message piped in screens one PRIOR row only, line 15, carried unchanged (out of scope).

## 6. X1: the removal, the rows for root, the sweep

X1 is `git rm -r -q` of the two directories and nothing else (`evidence/x1_commit.txt`: 13 `D`). Per file, before removal (blob, bytes and sha256 equal the lead's `removed_files_561c7cec8.tsv` on all 13; file-mode screen piped from git, no text written):

One row per file removed by X1. Root decides each disposition at landing prep. The reason column is a proposal in the maker's own words, screened in file mode, and avoids the words the engine manifest refuses in a reason.

| branch path at the READY head | blob | bytes | sha256 | file-mode FAILING / NEW / PRIOR | whole-diff NEW at the READY head | proposed reason |
|---|---|---|---|---|---|---|
| `evidence/doors/em1-texted-end-2026-10-01/BYPASS-4802.md` | `5fbacbab4252b1194bfd2e4bdfb38b4e6acc581c` | 21276 | `15bb3d01c5f81a34472c2286f30a105214166c9487d7406f5e9b88ad745bb65e` | 18 / 6 / 12 | 6 | Review report, held back whole from this code diff: ruling 279 (exchange/RULINGS_2026-10-14.md:9) keeps review reports apart from a code diff, and ruling 287 (exchange/RULINGS_2026-10-14.md:33) allows a report to be edited only where it is homed, so it is never re-worded here. Screened alone under ruling 241 (exchange/RULINGS_2026-10-11.md:29), it holds 6 rows that match rulings text. |
| `evidence/doors/em1-texted-end-2026-10-01/DOOR-4801.md` | `21cb63fb7cf036c32377947acad4c867cb34e2dd` | 32546 | `c7bfa0465486c4fab4771b69c233fa14ce62f3a1d7c51122e7da3b343347abfe` | 21 / 0 / 21 | 0 | Review report, held back whole from this code diff: ruling 279 (exchange/RULINGS_2026-10-14.md:9) keeps review reports apart from a code diff, and ruling 287 (exchange/RULINGS_2026-10-14.md:33) allows a report to be edited only where it is homed, so it is never re-worded here. |
| `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741-errata-1-recheck.md` | `3021b3933d85932c776d68b9d087f311f5cdf9b6` | 7950 | `e1144fc866e507534401b754718dfecd721e4f1bd8d7da00f71b3814dc2b4b7c` | 7 / 1 / 6 | 1 | Review report, held back whole from this code diff: ruling 279 (exchange/RULINGS_2026-10-14.md:9) keeps review reports apart from a code diff, and ruling 287 (exchange/RULINGS_2026-10-14.md:33) allows a report to be edited only where it is homed, so it is never re-worded here. Screened alone under ruling 241 (exchange/RULINGS_2026-10-11.md:29), it holds 1 rows that match rulings text. |
| `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741-v2-recheck.md` | `144ae544e2f40ea32ea0e7754926f1456072fbb1` | 13728 | `d88800f347c13738ba1028a610b7b5491a982390da3ccff6dc6529d6f4f60d9e` | 7 / 1 / 6 | 1 | Review report, held back whole from this code diff: ruling 279 (exchange/RULINGS_2026-10-14.md:9) keeps review reports apart from a code diff, and ruling 287 (exchange/RULINGS_2026-10-14.md:33) allows a report to be edited only where it is homed, so it is never re-worded here. Screened alone under ruling 241 (exchange/RULINGS_2026-10-11.md:29), it holds 1 rows that match rulings text. |
| `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741.md` | `cfe08f904201677185881b887713092d9967baa1` | 21405 | `6084beb43449d2e489cc89c0e9b283973e5c181e6a35500b8f462266bc253636` | 31 / 6 / 25 | 6 | Review report, held back whole from this code diff: ruling 279 (exchange/RULINGS_2026-10-14.md:9) keeps review reports apart from a code diff, and ruling 287 (exchange/RULINGS_2026-10-14.md:33) allows a report to be edited only where it is homed, so it is never re-worded here. Screened alone under ruling 241 (exchange/RULINGS_2026-10-11.md:29), it holds 6 rows that match rulings text. |
| `evidence/doors/em1-texted-end-2026-10-01/README.md` | `3b38d1e412bdeaaff426b033841ccbaaea87f825` | 3335 | `7a92dd948d5e70a3dadc88c9bc6ff73aa43f6532bd702d677f455f38046f6e2e` | 8 / 0 / 8 | 0 | Review report, held back whole from this code diff: ruling 279 (exchange/RULINGS_2026-10-14.md:9) keeps review reports apart from a code diff, and ruling 287 (exchange/RULINGS_2026-10-14.md:33) allows a report to be edited only where it is homed, so it is never re-worded here. |
| `evidence/makers/em1-texted-end-2026-10-01/MAKER-4765-commit-B.md` | `23564953ffe1fd6e3cfd425baff430dfdf34a243` | 5551 | `968523f761797783340fb66a3ce4f780f38afbe1fae6747f469958c7103cb405` | 4 / 0 / 4 | 0 | Review report, held back whole from this code diff: ruling 279 (exchange/RULINGS_2026-10-14.md:9) keeps review reports apart from a code diff, and ruling 287 (exchange/RULINGS_2026-10-14.md:33) allows a report to be edited only where it is homed, so it is never re-worded here. |
| `evidence/makers/em1-texted-end-2026-10-01/MAKER-4765.md` | `4675e18788a10f1a07b35e3f066ba439f1e202fb` | 17847 | `a7bd464a88b04086bc7e23ce14cf1569182460a2f97a04b21a0f77cbf5e71be9` | 14 / 3 / 11 | 2 | Review report, held back whole from this code diff: ruling 279 (exchange/RULINGS_2026-10-14.md:9) keeps review reports apart from a code diff, and ruling 287 (exchange/RULINGS_2026-10-14.md:33) allows a report to be edited only where it is homed, so it is never re-worded here. Screened alone under ruling 241 (exchange/RULINGS_2026-10-11.md:29), it holds 3 rows that match rulings text. |
| `evidence/makers/em1-texted-end-2026-10-01/MAKER-4788.md` | `247c964f8febc5a36f3b62cb0bf5fb831e46d713` | 23245 | `dbe4bb6abb859e5acb42e4bc063ef8a523d0b11b4a93e92ed9d2b699c05a2c4a` | 32 / 5 / 27 | 5 | Review report, held back whole from this code diff: ruling 279 (exchange/RULINGS_2026-10-14.md:9) keeps review reports apart from a code diff, and ruling 287 (exchange/RULINGS_2026-10-14.md:33) allows a report to be edited only where it is homed, so it is never re-worded here. Screened alone under ruling 241 (exchange/RULINGS_2026-10-11.md:29), it holds 5 rows that match rulings text. |
| `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2-errata-1.md` | `d1d11534821f1de60ca52236bae8218ccdf735e9` | 17788 | `14854011f5858d83666cc90bccf5fa4f73a01f59a88cea761a8980c140642cff` | 19 / 2 / 17 | 2 | Review report, held back whole from this code diff: ruling 279 (exchange/RULINGS_2026-10-14.md:9) keeps review reports apart from a code diff, and ruling 287 (exchange/RULINGS_2026-10-14.md:33) allows a report to be edited only where it is homed, so it is never re-worded here. Screened alone under ruling 241 (exchange/RULINGS_2026-10-11.md:29), it holds 2 rows that match rulings text. |
| `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md` | `f4699844534925c5318c6f234be8d35db7910208` | 50432 | `a260d3c7ab39fc94f8db384baf7ad832ba839abbfb15405770ce3913ad8ec823` | 68 / 13 / 55 | 14 | Review report, held back whole from this code diff: ruling 279 (exchange/RULINGS_2026-10-14.md:9) keeps review reports apart from a code diff, and ruling 287 (exchange/RULINGS_2026-10-14.md:33) allows a report to be edited only where it is homed, so it is never re-worded here. Screened alone under ruling 241 (exchange/RULINGS_2026-10-11.md:29), it holds 13 rows that match rulings text. |
| `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md` | `8afc64514a2dbb76910958fad8273094593d5fa9` | 64954 | `a6a2ae8a9752940c5bee10f906bf9e37e8cb80992dfa4385b8b4343e436e93b9` | 90 / 33 / 57 | 33 | Review report, held back whole from this code diff: ruling 279 (exchange/RULINGS_2026-10-14.md:9) keeps review reports apart from a code diff, and ruling 287 (exchange/RULINGS_2026-10-14.md:33) allows a report to be edited only where it is homed, so it is never re-worded here. Screened alone under ruling 241 (exchange/RULINGS_2026-10-11.md:29), it holds 33 rows that match rulings text. |
| `evidence/makers/em1-texted-end-2026-10-01/README.md` | `6fa9bf56be761a8f4f101f462e183cd49e2a8894` | 3095 | `4c6dc8bb5a4d712f59e28f6ed73eff22ec55cf023f56898e75e506ee16574149` | 7 / 1 / 6 | 1 | Review report, held back whole from this code diff: ruling 279 (exchange/RULINGS_2026-10-14.md:9) keeps review reports apart from a code diff, and ruling 287 (exchange/RULINGS_2026-10-14.md:33) allows a report to be edited only where it is homed, so it is never re-worded here. Screened alone under ruling 241 (exchange/RULINGS_2026-10-11.md:29), it holds 1 rows that match rulings text. |

Totals: 13 files, 283152 bytes; file-mode NEW 71 over 10 files; whole-diff NEW 71.
The file-mode and whole-diff NEW counts differ for two files (MAKER-4765.md 3 against 2; PLAN-INV-4728-v2.md 13 against 14) and agree in total. Not established why; both instruments are the same script, and file mode screens the file alone rather than as part of the whole added text.

**The sweep** (`scripts/x1_sweep.py`, `evidence/x1_sweep.txt`): at J5', 25 matches on 14 added register lines name either directory or one of the 13 files, the same 14 lines from `:2202` to `:2278` the lead found; no other added line names them (six matches elsewhere are main's own text). Judged as read at X1 and on main after the squash:

| line | matches | what it does | TRUE/FALSE at X1 and on main | corrected by |
|---|---|---|---|---|
| 2202 | 2 | says the doors' reports ride in this branch at the doors directory; cites `DOOR-4801.md:138` | FALSE (the files are gone) | X3 note, bullets 1-2 |
| 2220 | 3 | cites `BYPASS-4802.md` lines and its full path | FALSE as a path (the quoted words stay true of the report) | X3 note, bullet 2 |
| 2221 | 3 | cites `DOOR-4801.md` lines and its full path | FALSE as a path | X3 note |
| 2224 | 1 | cites `BYPASS-4802.md:56` | FALSE as a path | X3 note |
| 2227 | 1 | cites `BYPASS-4802.md:165-168` | FALSE as a path | X3 note |
| 2231 | 2 | cites the makers directory's `MAKER-4788.md:225` | FALSE as a path | X3 note |
| 2247 | 2 | cites `DOOR-4801.md:152` and `BYPASS-4802.md:171` | FALSE as a path | X3 note |
| 2248 | 1 | cites `BYPASS-4802.md:137` | FALSE as a path | X3 note |
| 2250 | 2 | cites `DOOR-4801.md:156` and `BYPASS-4802.md:132` | FALSE as a path | X3 note |
| 2253 | 1 | cites `BYPASS-4802.md:137` | FALSE as a path | X3 note |
| 2254 | 1 | cites `DOOR-4801.md:281-283` | FALSE as a path | X3 note |
| 2274 | 4 | cites the makers directory's `PLAN-INV-4728.md:579`, `PLAN-INV-4728-v2.md:355`, `MAKER-4765.md:189` | FALSE as a path | X3 note |
| 2277 | 1 | describes a grep over `DOOR-4801.md` | FALSE as a path | X3 note |
| 2278 | 1 | cites `BYPASS-4802.md:176` | FALSE as a path | X3 note |

**X1's message** cites ruling 279 for all 13 and ruling 241 for the 10 with file-mode NEW rows (71 rows), each by number and file:line, and ends with `Revert: git revert <this commit>.` Full text in section 9.

## 7. X2: line for line

**Lines changed, per path** (every number at the READY head = J5' = HEAD; `drafts/x2_spec.json` holds each line's J5' digest, column ranges and only my words):

| path | lines | kind |
|---|---|---|
| `exchange/CHECKER_CHANGES.md` (25) | re-worded: 2230, 2242, 2255, 2257, 2272, 2342, 2348, 2356, 2395, 2396, 2435, 2454, 2455, 2645, 2655, 2728, 2761, 3043; renumbered: 3009, 3011, 3012, 3013, 3015, 3016, 3032, 3043 | record prose |
| `exchange/PROVISIONAL_SETTINGS.md` (4) | renumbered: 210 (ID cell only), 212, 214, 218 (218 also re-worded so it stays true) | record prose / table row |
| `packages/spine/api/console_api.py` (7) | 154, 155, 1157, 1158, 1161 (docstring); 1029, 1030 (comment) | prose |
| `packages/spine/console/holds.py` (3) | 267, 284 (re-worded), 289 (renumbered) | comment |
| `packages/spine/tests/test_human_act_actor.py` (1) | 167 | comment |
| `packages/spine/tests/test_overlay_release.py` (14) | 615, 1188, 1914 (docstring); 242, 650-653, 792, 993, 994, 1160, 1161, 1347 (comment); 1161 is both re-worded and renumbered; 1188 and 1347 renumbered only | prose |
| `packages/spine/triage/handoff.py` (1) | 891 (renumbered) | comment |
| `packages/spine/triage/release.py` (6) | 32, 33, 34, 187 (docstring), 269 (comment), 140 (renumbered comment) | prose |
| `web/src/console/Holds.test.tsx` (2) | 564 (the `describe` title), 752 (comment) | test title, comment |
| `web/src/console/Holds.tsx` (10) | 104, 107, 170, 178, 181, 398, 482, 483 (re-worded), 183, 497 (renumbered) | comment |
| `ARCHITECTURE_MAP.md` (1) | 832, regenerated | generated row |

Lines beyond the NEW rows' spans, each with its reason: none outside the lead's span list except those the renumbering or truth needed — register 3009, 3011, 3012, 3013, 3015, 3032 and 3043 and settings 218 were re-worded beyond the bare number swap because the swapped number alone would have misdated the round-12 renumbering and the re-cut note's contiguity statement. The lead's PS range `test_overlay_release.py:1187-1195` names a docstring; only its line 1188 holds the number and only 1188 changed. No line that a register listing introduced as a verbatim copy of a re-worded source line needed a twin edit (decision 6, section 8).

**Proofs against J5' / X1** (`evidence/x2_proofs_final.txt`, `evidence/ts_proofs_head.txt`, `evidence/final_checks.txt`):
- astcmp, docstrings stripped: `True` for all six touched `.py` files.
- TypeScript 5.9.3 printer, comments removed: `web/src/console/Holds.tsx printed-equal true`; `web/src/console/Holds.test.tsx printed-equal false`; token diff `tokens 6185 6185`, `differs at token 3594: StringLiteral 564:10 | StringLiteral 564:10`, `differing tokens 1`; Holds.tsx `differing tokens 0`.
- numstat added = removed on every path (25/25, 4/4, 7/7, 3/3, 1/1, 14/14, 1/1, 6/6, 2/2, 10/10, 1/1); names within the eleven paths.
- register and settings: main's files are byte prefixes of HEAD's; line counts at X2 3049 and 218; the register lines 1-3049 that differ J5' vs HEAD are exactly the 25 listed.
- settings PS rows at X2: `PS rows 106 contiguous 1..105 True after [108] dups 0` (J5': `after [106]`).
- `PS-106` at X2: 0 occurrences; `PS-108` at X2: 27 occurrences on 20 lines, the same lines and per-line counts as PS-106 at J5' (`True`, `True`). Settings row cells 2-4 (value, reason/where-it-lives, trigger) byte-equal to J5''s.
- the journey-1 test and `tools/stranger_sources.json` equal the READY head's bytes; the journey-1 sha256 `242f9825a3b384fc6f00c293b9fd6394153fab41b4d550e2638077dd2b512947` is the digest the list records.

**The map:** `archmap --check` at the edited tree failed at line 832 (`def record_contact_attempt`); regenerated from `python3 -I -B tools/archmap.py` stdout; the regenerated diff is that one row; `--check` then exits 0. The source of the old `ARCHITECTURE_MAP.md:832` is the first docstring line of `record_contact_attempt`, `packages/spine/triage/release.py:187`.

**Screens before commit** (unreferenced objects, all in the shared store; `evidence/staged_objects.txt`): `eeafcc6c3a91f60744a85f5ed467c2528db05770` (4 NEW left: register 2255, 2396, 2655, 2728, re-worded again), `525a6a04cdb64ebe66a8b6810b7c31587e6da59f` (NEW 0; committed as the abandoned X2), `ed0a3f5e8795bf290fa681493b2e94716cdb91d9` and `324d2c83841d5bed18e821bdf7b15fc474c880b9` (the remake, below).

## 8. X3: the note, measured before writing

- Form: a blank line, an italic heading stamped `2026-10-27T05:28:55Z` (from `date -u`), a blank line and ten bullets; 13 lines appended after line 3049; no line begins with `#`; no entry number; no unit number from 6300 to 6999; no private path.
- It lists the 13 file names and both directories; the 14 citing lines by number; X2's re-worded lines per path and the renumbered 20 lines (it adds two `PS-106` and three `PS-108` mentions, on register lines 3058 and 3060: at HEAD `PS-106` 2 occurrences on 1 line, `PS-108` 30 on 22 lines); the two proofs; the rebuild, naming only `2a20100d9`, `7533defd5` and `671c451f5`, which the entry already names (lines 3027, 3031, 3033, 3034, 3035, 3038, 3044, 3046).
- Revert statements: 27 lines of the addition mention a revert (`awk` count 27). 6 describe or report a revert without a command (2223, 2224, 2225, 2251, 2431, 2710); 21 give a `git revert` order over branch commits (2232, 2257, 2281, 2338, 2377, 2390, 2429, 2445, 2458, 2656, 2716, 2773, 2836, 2880, 2926, 2951, 2978, 2999, 3023, 3038, 3047). Measured: the 21 lines hold 99 hex tokens, all resolvable as commits here and none an ancestor of `7d9185ace` (`evidence/revert_ids.txt`), so on main none of those orders applies as written. Lines 3038 and 3047 already scope the squash; read on main, 3047 speaks of "this unit", which the note extends explicitly to the whole stack. 3023's order is now stale on the branch too (labelled as an expectation in the note, not tested).
- Listings marked verbatim (decision 6): 217 `+` lines in the addition's verbatim listings; 13 do not occur in the test sources, the same 13 at J5' and at HEAD (`evidence/listings_j5.txt`, `evidence/listings_head.txt`), so X2 added none. Not covered by that measurement: the three def-label lines door 6498 named (2490, 2551, 2734, re-worded by the previous round), which are census heading lines, not `+` lines; they remain unlike their def names and are listed for root (section 21).
- Sweep and clause table in sections 10-11. File-mode screen of the note: `FAILING HITS: 0`.
- Written with `scripts/write_register.py` (asserts the file equals X2's blob and ends with LF, the note begins with LF); `register addition at HEAD == X2 register + note: True`.

## 8a. The one remake, disclosed

After X3 was first committed, the file-mode screen of the `+` lines found 10 PRIOR rows, two of which were not carried unchanged: my re-wording at register `:2356` and `console_api.py:155` had joined new words to carried words into runs found in main's text. I stopped my own driver (it had finished the eight macOS runs; the first Linux run had failed on git inside the image, see section 15), reset my unpushed branch with `git -C T reset --hard ccb430ab9c06660204752d8c36841a7ab0339ebf` (X1, the parent X2 was committed on), re-applied X2 from the same spec with those two lines re-worded, re-ran every check, and committed X2 and X3 again. **Abandoned:** X2 `629fd844fd721c5c9695279c2f6b7a376ea5054d` and X3 `847a688699d2f3c64f9dadc10ba373a468b04d1d` (unreferenced, in the shared object store). The messages and the note are byte-identical across the remake; only the two lines' words differ. Every result in this report is from the final head.

## 9. Full texts as committed

`msgs/e3-line9.txt` (E3's line 9, my words only):

```
  as written: door 5192 signed journey 1 at 242f9825... (ruling 123) for
```

X1 (`ccb430ab9c06660204752d8c36841a7ab0339ebf`), from `git cat-file commit`:

```
evidence: delete the folders holding EM-1's 2026-10-01 review reports

Deletes evidence/doors/em1-texted-end-2026-10-01/ and
evidence/makers/em1-texted-end-2026-10-01/ whole: 13 files, 283152 bytes,
six under the doors directory and seven under the makers directory, each
README included. No other path changes.

Why, for all 13: ruling 279 (exchange/RULINGS_2026-10-14.md:9) keeps
review reports apart from a code diff, and ruling 287
(exchange/RULINGS_2026-10-14.md:33) allows a report to be edited only
where it is homed, so each file leaves whole and none is re-worded.
Ruling 241 (exchange/RULINGS_2026-10-11.md:29) as well, for 10 of the 13:
screened alone, those 10 files hold 71 rows that match rulings text; the
other 3 hold none.

It moves no checker, gate, workflow or instrument.
Revert: git revert <this commit>.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_013hT7QSmRx1EjyvFXrpi2Rm
```

X2 (`3bcaec32f56c1d2436410fd54823d08567deedad`):

```
stack prose: re-word matched lines in place; J6's PS-106 becomes PS-108

Changes 74 lines, each in place on its own line, so every file keeps its
line count. Only comments, docstrings, record prose, one test title and
one regenerated map row change:
- exchange/CHECKER_CHANGES.md: 25 lines of record prose (2230 to 3043);
- exchange/PROVISIONAL_SETTINGS.md: 4 lines (210, 212, 214 and 218); on
  line 210 only the ID cell changes;
- packages/spine/api/console_api.py: 7 (5 docstring, 2 comment);
- packages/spine/console/holds.py: 3 comment;
- packages/spine/tests/test_human_act_actor.py: 1 comment;
- packages/spine/tests/test_overlay_release.py: 14 (3 docstring,
  11 comment);
- packages/spine/triage/handoff.py: 1 comment;
- packages/spine/triage/release.py: 6 (4 docstring, 2 comment);
- web/src/console/Holds.test.tsx: 2 (the describe title on line 564,
  and 1 comment);
- web/src/console/Holds.tsx: 10 comment;
- ARCHITECTURE_MAP.md: 1 row (line 832), regenerated by tools/archmap.py
  from the re-worded first docstring line of record_contact_attempt.

Why: ruling 241 (exchange/RULINGS_2026-10-11.md:29). Screened against
the rulings files and the founder's files, the stack's added text held
51 rows of matching text outside evidence/ and 1 in the map; each is
re-worded here in the unit's own words, with its facts kept.

The renumbering: J6's setting takes the id PS-108, and PS-106 and PS-107
are left to two other units' settings, which are expected to land first.
Every PS-106 in the stack's paths becomes PS-108: 27 occurrences on 20
lines (the register 12 on 8 lines, the settings file 7 on 4, code
comments and docstrings 8 on 8). Where a dated sentence would then
misstate the number its round used, it is re-worded so that it holds.
The settings row's value and its where-it-lives cell are unchanged.

Proved against the commit beneath: every touched Python file has the
same AST with docstrings stripped; Holds.tsx prints identically through
the TypeScript printer with comments removed; Holds.test.tsx differs in
one token, the describe title's string literal; added equals removed on
every path; tools/archmap.py --check exits 0.

It moves no checker, gate, workflow or instrument.
Revert: git revert <this commit>.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_013hT7QSmRx1EjyvFXrpi2Rm
```

X3 (`81b5ad5d23b5eb6ad4dcb3fab07469c962ae479c`):

```
register: dated cure note appended after J6's re-cut addendum

Appends 13 lines after line 3049 of exchange/CHECKER_CHANGES.md (one
blank line, the dated italic heading, one blank line and ten bullets).
No existing byte changes: the commit beneath's register blob is a byte
prefix of this one.

What the note records, as read on the branch and on main after a squash
landing: the 13 review reports this landing leaves out and the entry
lines that cite them; every line the commit beneath re-worded in place
and why; the setting's new id, PS-108, and the 20 lines renumbered; the
rebuild of six branch commits with identical trees; how each of the 27
revert lines of the entry reads on main; and the 13 listing lines marked
verbatim that the tip's test sources do not hold, a set this cure did
not grow.

Why: ruling 235 (exchange/RULINGS_2026-10-11.md:5) assigns this entry
to its maker, and the register is append-only, so lines made stale are
answered by a dated note added at its end.

The rebuild, old commit to new, each tree identical:
2a20100d9bd7d918e98b77990eaef601019e6a22 -> ede9de1ae27f876332ff2c0b02e3091eeffa59c0
7533defd5d9da7dc0c8bf5742f6bc51f7e764a0c -> 40a3927c3230210cb74120bf1f9df4bc19fea645
671c451f5a014723465090ffb2434cc75b727e13 -> 7bc5048e4a2e88117c1909098f9f4c3cb979156b
2b06689978ed6869ff5279600ebecf7914f01a2f -> 172509250cd4545aca80de6602cddaf4591f8c76
3824b76c445dbb964d9f9a22c2af3616c242e81c -> 638847eaec1229b9e9bfaebf5b35e252195f776d
561c7cec83791e53e443b8e992aafd88047548f3 -> 34b5a1800077ee6c88d49d1ee038719ad1cf773b

It moves no checker, gate, workflow or instrument, and no setting's
value.
Revert: git revert <this commit>.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_013hT7QSmRx1EjyvFXrpi2Rm
```

The note, appended as register lines 3050-3062 (line 3050 is blank):

````markdown
*Cure note, 2026-10-27T05:28:55Z, after the re-cut addendum above: appended by the maker of this cure under ruling 235 (exchange/RULINGS_2026-10-11.md:5); the lines above stand. It types no entry number and renumbers no heading, as ruling 286 (exchange/RULINGS_2026-10-14.md:31) has it. Line numbers below are this register's and the named files' at the tip of the branch this note was written on.*

- **Reports left out:** this landing does not include `evidence/doors/em1-texted-end-2026-10-01/` (`BYPASS-4802.md`, `DOOR-4801.md`, `PLAN-DOOR-4741-errata-1-recheck.md`, `PLAN-DOOR-4741-v2-recheck.md`, `PLAN-DOOR-4741.md` and `README.md`) or `evidence/makers/em1-texted-end-2026-10-01/` (`MAKER-4765-commit-B.md`, `MAKER-4765.md`, `MAKER-4788.md`, `PLAN-INV-4728-v2-errata-1.md`, `PLAN-INV-4728-v2.md`, `PLAN-INV-4728.md` and `README.md`), 13 files in all. Why, for all 13: they are review reports, and ruling 279 (`exchange/RULINGS_2026-10-14.md:9`) keeps reports apart from a code diff; ruling 287 (`exchange/RULINGS_2026-10-14.md:33`) allows a report to be edited only where it is homed, so none of them was re-worded. Under ruling 241 (`exchange/RULINGS_2026-10-11.md:29`) as well, for 10 of the 13: each screened alone, those 10 held 71 rows of text matching the rulings and founder texts.
- **Lines above that cite them:** 2202, 2220, 2221, 2224, 2227, 2231, 2247, 2248, 2250, 2253, 2254, 2274, 2277 and 2278 name these reports by path, or by file name and line. Read on `main`, each of those lines names a report that this landing does not include, and line 2202's statement that the reports sit in the branch is not true of this landing.
- **Re-worded in place, line for line, under ruling 241 (cited above):** each line keeps its place, so no file's line count moved. This register: 2230, 2242, 2255, 2257, 2272, 2342, 2348, 2356, 2395, 2396, 2435, 2454, 2455, 2645, 2655, 2728, 2761 and 3043. `packages/spine/api/console_api.py`: 154, 155, 1029, 1030, 1157, 1158 and 1161. `packages/spine/console/holds.py`: 267 and 284. `packages/spine/tests/test_human_act_actor.py`: 167. `packages/spine/tests/test_overlay_release.py`: 242, 615, 650 to 653, 792, 993, 994, 1160, 1161 and 1914. `packages/spine/triage/release.py`: 32, 33, 34, 187 and 269. `web/src/console/Holds.test.tsx`: 564 (the describe title) and 752. `web/src/console/Holds.tsx`: 104, 107, 170, 178, 181, 398, 482 and 483. `ARCHITECTURE_MAP.md` line 832 was regenerated by `tools/archmap.py` from the new first docstring line at `release.py:187`.
- **The two proofs:** against the commit beneath this cure's re-wording, each touched Python file has the same AST with docstrings stripped, and `Holds.tsx` prints the same through the TypeScript printer with comments removed; `Holds.test.tsx` differs there by one token, the describe title's string literal on line 564.
- **What the re-wording leaves for a reader:** line 2342 no longer quotes ruling 267's operative clause, so line 2396's account of that line is true of the round it records, not of this tip. Lines 2645 and 2761 now describe the string argument of the assertion they list instead of copying it. The struck quotations at `release.py:269`, `Holds.tsx:482-483`, `Holds.test.tsx:752` and the quoted row sentence at `test_overlay_release.py:1914` are re-worded, so none of them is an earlier text word for word.
- **The setting's number:** J6's setting is PS-108, renumbered from PS-106 in 27 places on 20 lines: this register's 3009, 3011, 3012, 3013, 3015, 3016, 3032 and 3043; `exchange/PROVISIONAL_SETTINGS.md` 210, 212, 214 and 218; `packages/spine/console/holds.py` 289; `packages/spine/triage/handoff.py` 891; `packages/spine/triage/release.py` 140; `packages/spine/tests/test_overlay_release.py` 1161, 1188 and 1347; `web/src/console/Holds.tsx` 183 and 497. That includes the two dated notes above that speak of the setting (lines 3009 to 3016, and the re-cut note's line 3032) and the re-cut addendum's line 3043. What those notes say about the setting was true of their rounds under its earlier number; where a sentence would have misstated the number its round used, it was re-worded to hold. Lines above that name this setting as PS-104 or PS-106 mean the setting now numbered PS-108. Its value, `UNRENDERED_MINUTES = 2`, and where it lives are unchanged.
- **The rebuild:** on the branch this cure was built on, EM-1's third commit and J6's five commits were rebuilt with identical trees, and only EM-1's third message changed, in one line. Where the lines above name one of those six commits (`2a20100d9`, `7533defd5` and `671c451f5`, at lines 3027, 3031, 3033, 3034, 3035, 3038, 3044 and 3046), they name the doored original, which carries the same tree. None of these commits enters `main`'s history, because `main` receives this stack as one commit.
- **Every revert sentence above, read on `main`:** 27 lines of this entry's addition mention a revert. Six of them (2223, 2224, 2225, 2251, 2431 and 2710) report or describe a revert and give no command. The other 21 (2232, 2257, 2281, 2338, 2377, 2390, 2429, 2445, 2458, 2656, 2716, 2773, 2836, 2880, 2926, 2951, 2978, 2999, 3023, 3038 and 3047) give an order of `git revert` over commits of the branches they were written on; those commits are not in `main`'s history, so on `main` none of those orders applies as written. Lines 3038 and 3047 already say that a squash landing reverts as its one landing commit; read on `main`, that covers the whole stack, EM-1 and J6 together, and it is the only revert path there, under the append-only rule that line 3047 cites. Line 3023's order is not expected to apply cleanly on the branch either, an expectation not tested here, because the lines it would restore now read PS-108.
- **Listings marked verbatim:** 13 of the 217 lines marked `+` in this entry's verbatim listings (2585, 2595, 2635, 2637, 2645, 2649, 2650, 2698, 2700, 2704, 2770, 2803 and 2807) do not occur in the tip's test sources; the same 13 did not occur at the commit beneath this cure's re-wording, so this cure added none. Each records its own round's assertion; why each one later left the source was not traced here.
- This note moves no checker, gate, workflow or instrument, and no setting's value.
````

## 10. Clause table

Every sentence of `e3-line9.txt`, x1.txt, x2.txt, x3.txt and the note, split into claims; FALSE rows: none.

| id | source | claim (short) | verdict | evidence |
|---|---|---|---|---|
| E1 | e3 line 9 (with carried lines 10-13) | door 5192 signed journey 1 at `242f9825...` under ruling 123, for condition 1, solely on base `f97e1c88b` | TRUE | same facts as `2a20100d9` lines 9-10 (only line 9 differs); `242f9825…` = journey-1 sha256 at `f97e1c88b:tools/stranger_sources.json:17`; register `:2435` records the same signing |
| X1-1 | x1 | deletes both directories whole | TRUE | `final_checks`: 13 `D`, the 13 absent at HEAD |
| X1-2 | x1 | 13 files, 283152 bytes | TRUE | `x1_rows.txt`: `files 13 bytes 283152` |
| X1-3 | x1 | six under doors, seven under makers, each README included | TRUE | `x1_rows.txt` paths |
| X1-4 | x1 | no other path changes | TRUE | `x1_commit.txt`: 13 `D` only |
| X1-5 | x1 | ruling 279 (`exchange/RULINGS_2026-10-14.md:9`) keeps review reports apart from a code diff | TRUE | heading line measured at :9; own-words gloss |
| X1-6 | x1 | ruling 287 (:33) allows editing a report only where it is homed | TRUE | heading measured at :33 |
| X1-7 | x1 | so each file leaves whole, none re-worded | TRUE | X1 is `git rm` only |
| X1-8 | x1 | ruling 241 (:29) as well, for 10 of the 13 | TRUE | file-mode NEW > 0 on 10 files |
| X1-9 | x1 | screened alone, those 10 hold 71 rows matching rulings text | TRUE | file-mode NEW sum 71; all 71 match rulings files only |
| X1-10 | x1 | the other 3 hold none | TRUE | DOOR-4801.md, doors README, MAKER-4765-commit-B.md: NEW 0 |
| X1-11 | x1 | moves no checker, gate, workflow or instrument | TRUE | only `evidence/` deletions |
| X1-12 | x1 | revert by `git revert` of this commit | TRUE | one commit of deletions on the branch |
| X2-1 | x2 | 74 lines changed, each in place on its own line | TRUE | `11 files changed, 74 insertions(+), 74 deletions(-)` |
| X2-2 | x2 | so every file keeps its line count | TRUE | `X2 line counts kept per path: True` |
| X2-3 | x2 | only comments, docstrings, record prose, one test title, one map row change | TRUE | astcmp True ×6; Holds.tsx printed-equal; one StringLiteral token; map 1/1 |
| X2-4 | x2 | the per-path counts and kinds (eleven list items) | TRUE | `changed == listed True` per path; section 7 table |
| X2-5 | x2 | on settings line 210 only the ID cell changes | TRUE | cells 2-4 byte-equal |
| X2-6 | x2 | map line 832 regenerated from record_contact_attempt's re-worded first docstring line | TRUE | archmap --check message, numstat `@@ -832 +832 @@` |
| X2-7 | x2 | ruling 241 (:29) | TRUE | measured |
| X2-8 | x2 | 51 rows outside evidence/ and 1 in the map | TRUE | red split: register 22 + code 18 + tests 11; map 1 |
| X2-9 | x2 | each re-worded in the unit's own words, facts kept | TRUE | NEW 0 at HEAD; the verbatim form of four struck quotations and two listing arguments is not kept, which the note says |
| X2-10 | x2 | J6's setting takes PS-108 | TRUE | settings PS rows end `[108]` |
| X2-11 | x2 | PS-106 and PS-107 left to two other units, expected to land first | TRUE (labelled expectation) | the plan's PS table (RP-1 PS-106, the web cure PS-107) |
| X2-12 | x2 | every PS-106 becomes PS-108: 27 on 20 lines | TRUE | X2: PS-106 0; PS-108 27/20, same lines and per-line counts |
| X2-13 | x2 | register 12 on 8, settings 7 on 4, code 8 on 8 | TRUE | the PS line list (section 7) |
| X2-14 | x2 | a dated sentence that would misstate its round's number is re-worded to hold | TRUE | register 3009, 3011, 3012, 3013, 3015, 3032, 3043; settings 218 |
| X2-15 | x2 | settings row value and where-it-lives cell unchanged | TRUE | cells equal |
| X2-16 | x2 | Python ASTs equal, docstrings stripped (vs the commit beneath) | TRUE | astcmp X1 vs X2's tree |
| X2-17 | x2 | Holds.tsx prints identically | TRUE | printed-equal true |
| X2-18 | x2 | Holds.test.tsx differs in one token, the describe title's string literal | TRUE | tokdiff |
| X2-19 | x2 | added equals removed on every path | TRUE | numstat |
| X2-20 | x2 | archmap --check exits 0 | TRUE | pre-commit run and driver `exit=0` |
| X2-21 | x2 | moves no checker, gate, workflow or instrument | TRUE | the eleven paths are prose, tests' prose, product prose and the generated map |
| X2-22 | x2 | revert by `git revert` of this commit | TRUE | line-for-line commit |
| X3-1 | x3 | 13 lines appended after line 3049 | TRUE | `appended 13 lines; register lines 3062`; numstat 13/0 |
| X3-2 | x3 | one blank, the heading, one blank, ten bullets | TRUE | note.md structure |
| X3-3 | x3 | no existing byte changes; X2's register is a byte prefix | TRUE | `X2 is byte prefix of HEAD: True` |
| X3-4 | x3 | the note records the 13 reports and the citing lines | TRUE | note bullets 1-2 |
| X3-5 | x3 | every line X2 re-worded, and why | TRUE | note bullets 3 and 6 together list all 74 |
| X3-6 | x3 | the new id PS-108 and the 20 renumbered lines | TRUE | note bullet 6 |
| X3-7 | x3 | the rebuild of six commits with identical trees | TRUE | verify_rebuild |
| X3-8 | x3 | how each of the 27 revert lines reads on main | TRUE | note bullet 8 |
| X3-9 | x3 | the 13 listing lines the sources do not hold, a set the cure did not grow | TRUE | listings J5' = HEAD |
| X3-10 | x3 | ruling 235 (:5) assigns this entry to its maker | TRUE | heading measured at :5 |
| X3-11 | x3 | the register is append-only | TRUE | the rule at `exchange/CHECKER_CHANGES.md:1`, cited by register :3047 |
| X3-12 | x3 | so stale lines are answered by a dated note at its end | TRUE | this commit |
| X3-13 | x3 | the six old→new pairs, each tree identical | TRUE | rebuild_map.json; tree_equal True ×6 |
| X3-14 | x3 | moves no checker, gate, workflow, instrument or setting's value | TRUE | register only |
| X3-15 | x3 | revert by `git revert` of this commit | TRUE | append-only commit |
| N1 | note heading | appended by this cure's maker under ruling 235 (:5) | TRUE | measured |
| N2 | heading | the lines above stand | TRUE | X2 register is a prefix of HEAD's |
| N3 | heading | no entry number typed, no heading renumbered (ruling 286, :31) | TRUE | heading rule `heads 28 numbered 4 nums [32] dups 0`; entry heading identical; no `#` line |
| N4 | heading | line numbers are those at the tip | TRUE | definition |
| N5 | b1 | this landing does not include the two directories, 13 files | TRUE | absent at HEAD |
| N6 | b1 | for all 13: they are review reports | TRUE | 11 are door, maker and plan reports; the two READMEs are those folders' indexes of the reports (flagged for root, section 21) |
| N7 | b1 | ruling 279 (:9) keeps reports apart from a code diff | TRUE | measured |
| N8 | b1 | ruling 287 (:33), so none was re-worded | TRUE | measured; X1 is a removal |
| N9 | b1 | ruling 241 (:29) for 10 of the 13; 71 rows | TRUE | x1_rows; corpus = rulings and founder texts, all 71 in rulings files |
| N10 | b2 | the 14 lines name these reports | TRUE | x1_sweep |
| N11 | b2 | read on main each names a report this landing omits | TRUE | absent at HEAD |
| N12 | b2 | line 2202's statement is not true of this landing | TRUE | the folders are removed |
| N13 | b3 | each line keeps its place; no line count moved | TRUE | line counts |
| N14 | b3 | the per-path re-worded line lists | TRUE | x2_spec; the J5'→HEAD differing-line list |
| N15 | b3 | map line 832 regenerated from `release.py:187` | TRUE | archmap |
| N16-18 | b4 | ASTs equal; Holds.tsx prints the same; Holds.test.tsx one token at :564 | TRUE | proofs |
| N19 | b5 | line 2342 no longer quotes ruling 267's clause | TRUE | re-worded; no NEW row |
| N20 | b5 | line 2396's account is true of its round, not of this tip | TRUE | 2396 describes round 5's version of 2342 |
| N21 | b5 | 2645 and 2761 describe the argument instead of copying it | TRUE | splices |
| N22 | b5 | the struck quotations and the 1914 sentence are not an earlier text word for word | TRUE | re-worded; 1914 now quotes the row sentence served at HEAD (`Holds.tsx:484`), not an earlier one |
| N23 | b6 | PS-108, from PS-106, 27 places on 20 lines (listed) | TRUE | grep at X2 |
| N24 | b6 | includes the two dated notes (3009-3016; 3032) and 3043 | TRUE | 3025 opens the re-cut note, 3041 the addendum |
| N25 | b6 | those notes were true of their rounds under the earlier number | TRUE | measured for 3032 at J5' (`PS rows 106 … after [106]`); 3009-3016 taken from the round's own record, not re-measured at that round's commit |
| N26 | b6 | misstating sentences were re-worded to hold | TRUE | X2-14 |
| N27 | b6 | lines naming PS-104 or PS-106 mean the setting now PS-108 | TRUE | the register's own convention at :3016 |
| N28 | b6 | value and where it lives unchanged | TRUE | cells equal; release.py AST equal |
| N29-30 | b7 | six commits rebuilt with identical trees; only E3''s message changed, one line | TRUE | verify_rebuild |
| N31 | b7 | the lines naming those commits (listed) name the doored originals, same tree | TRUE | grep; tree equality |
| N32 | b7 | none enters main's history; main receives the stack as one commit | TRUE | the engine lands one commit per landing (register :3038, :3047) |
| N33 | b8 | 27 revert lines | TRUE | awk count |
| N34-35 | b8 | 6 without a command; 21 with branch-commit orders | TRUE | read per line |
| N36 | b8 | those commits are not in main's history, so the orders do not apply on main | TRUE | 99 tokens, 0 ancestors of `7d9185ace` |
| N37-38 | b8 | 3038 and 3047 scope the squash; on main that covers the whole stack | TRUE | read |
| N39 | b8 | 3023's order not expected to apply cleanly; labelled, not tested | TRUE (labelled expectation) | the lines it would restore are among the 20 now reading PS-108 |
| N40-41 | b9 | 13 of 217 `+` lines absent from the tip's sources; the same 13 at the commit beneath | TRUE | listings_head, listings_j5 |
| N42 | b9 | why each left was not traced | TRUE | stated limit |
| N43 | b10 | moves no checker, gate, workflow, instrument or setting's value | TRUE | register only |

## 11. Sweep table (`scripts/sweep.py`, 6474's patterns plus the revert pattern; `evidence/sweep.txt`)

| hit | judgment |
|---|---|
| note.md:4, door pattern on "not include `evidence/doors" | the word is part of a directory path; no claim about a door reading anything |
| note.md:11, revert pattern on "revert` over commits of the branches they were" | "were" belongs to "they were written on"; no claim that a revert ran or did not run |
| e3-line9.txt:1, "signed" | carried fact of the original line (door 5192's signature on base `f97e1c88b`), dated history, not a claim about these bytes |
| x1.txt, x2.txt, x3.txt | no hits |

## 12. Green at HEAD

- whole: `FAILING HITS: 174 | by class: {'BRANCH-MESSAGE': 2, 'PRIOR': 172} | T1 2 T2 172 | messages 11 | peak RSS bytes 448987136 | seconds 8.5`
- map: `FAILING HITS: 3 | by class: {'BRANCH-MESSAGE': 2, 'PRIOR': 1} | T1 2 T2 1 | messages 11 | peak RSS bytes 494239744 | seconds 4.2`
- T1 rows: message 3 (`ede9de1ae`) line 15 len 25, underlying PRIOR; message 7 (`638847eae`) line 7 len 28, underlying PRIOR. E3' line 9's row is gone.
- X1, X2 and X3 messages piped in file mode: `FAILING HITS: 0` each; `e3-line9.txt`: `FAILING HITS: 0`.
- `+` lines of `561c7cec8..HEAD` in file mode: `FAILING HITS: 8 | by class: {'PRIOR': 8}`. `scripts/carried.py` (the instrument's window, corpus, joins and pass classes) finds the same 8 runs and shows each one's text inside the READY head's line at the same path:line: register 2242 (37), 2255 (47, 34), 2455 (31, 32, 37), 2728 (26), settings 210 (24) → `all carried unchanged: True`.
- PRIOR rows left at HEAD: 172 in the whole screen, 1 in the map, 2 message rows; all 175 are listed in section 25 with location, length and holder count. Nine lie on a line this round wrote: the eight above, and `test_overlay_release.py:242` (len 26), a row that stood at the READY head with the same length and holder count and runs from the unchanged end of line 242 into unchanged line 243.

**Per-location table** (section 25, `evidence/per_location.json`): of the 123 rows, 71 `file removed`, 47 `no failing row`, 5 `no NEW row` with a carried PRIOR row at the same location.

## 13. Heading rule, contract key, form, scope, identity (`evidence/final_checks.txt`)

- Heading rule at HEAD: `heads 28 numbered 4 nums [32] dups 0`; entry heading line byte-identical to the READY head's (`True`).
- Contract key: the journey-1 test and `tools/stranger_sources.json` equal the READY head's bytes; the test's sha256 is the listed digest.
- Message form over `git log --format=%B J5'..HEAD` plus E3''s line 9: 7-or-more digit runs outside whole 40/64-hex tokens 0; private paths 0; `landing-basis` 0; standalone 6300-6999 groups none (my first regex also counted digit runs inside whole commit ids, `6602` and `6869` in `172509250cd4545aca80de6602cddaf4591f8c76` and `2b06689978ed6869ff5279600ebecf7914f01a2f`; bounded by letters, they are not standalone groups); trailers parsed by git: exactly `Co-Authored-By` and `Claude-Session`, contiguous at the end, after a blank line, on X1, X2 and X3; mojibake 0. The same list over the note: 0, 0, 0, none, no `#` line, 0.
- Tree and scope: `git diff --name-status 7d9185ace HEAD` 17 rows (all `M`), equal to the stack's 30 paths minus the 13; no `-` line in the register and settings diff besides the headers; conflict markers 0; merge-base `7d9185acef112b0da5b3123350f9de6e9428066c`; the 11 commits reachable from HEAD and not from main are exactly the chain.
- `git diff --name-status 561c7cec8 HEAD`: 13 `D` (the two directories) and 11 `M` (X2's paths; X3's one path is among them); no other `evidence/` path changes.
- Identity (digests only): X1, X2 and X3 author and committer name+email equal `561c7cec8`'s (`c6882683180e0e7d` both; this digest is of name, NUL, email with no newline, so it differs in value from section 1's, which included the newline); the READY refs still read `561c7cec8…` and `2a20100d9…`.

## 14. Instruments in T (from the driver; `runs/*.out`, home paths shown as `~`)

- `python3 -I -B tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0)
- `python3 -I -B evals/check_pins.py` → exit 0: `• vision pin: ✓ intact` / `• contract pin: ✓ intact` / `• floors pin: ✓ intact` / `• §22 seal: ✓ intact (5 blocks)` / `• canonical set: ✓ all present`
- `python3 -I -B evals/check_landing.py --base 7d9185acef112b0da5b3123350f9de6e9428066c --head 81b5ad5d23b5eb6ad4dcb3fab07469c962ae479c` → exit 1, every line:
  - `check_landing: base 7d9185acef11  head 81b5ad5d23b5  11 commit(s)  17 path(s)`
  - `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
  - `• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer` / `· fix_plan.md untouched` / `· session/HANDOFF_LOG.md untouched`
  - `• trailers: ✗ REFUSED 11 commit(s), parsed by \`git interpret-trailers --parse\``, then for each of `81b5ad5`, `3bcaec3`, `ccb430a`, `34b5a18`, `638847e`, `1725092`, `7bc5048`, `40a3927`, `ede9de1`, `e965c3f`, `feeac09`: `no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session`, then the tool's four-line note on trailer blocks
  - `• digests: ✓ 0 claim(s) added, 0 checkable against the tree`
  - `• person-data: ✓ clean over 3869 added line(s) in 17 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)`
  - `check_landing: ✗ REFUSED — check(s) 3` — check 3 only, the KNOWN-ROOT refusal.

## 15. Runs at HEAD, worker 6527 (`scripts/driver6527.py`, `runs/`)

Oracle count 0 before every module; unittest count 2-4 (other workers' runs). Module table, verbatim from `runs/table.md`:

| tree | interpreter | worker | start (UTC) | wall | exit | Ran line | result line | step |
|---|---|---|---|---|---|---|---|---|
| 81b5ad5d2 | 3.14.3 | 6527 | 2026-10-27T05:37:20Z | 13.4s | 0 | Ran 13 tests in 13.312s | OK | 314-test_fictional_register |
| 81b5ad5d2 | 3.14.3 | 6527 | 2026-10-27T05:37:33Z | 20.6s | 0 | Ran 18 tests in 20.264s | OK | 314-test_pii |
| 81b5ad5d2 | 3.14.3 | 6527 | 2026-10-27T05:37:54Z | 18.9s | 0 | Ran 11 tests in 18.757s | OK | 314-test_tenancy_guard |
| 81b5ad5d2 | 3.14.3 | 6527 | 2026-10-27T05:38:13Z | 41.8s | 0 | Ran 6 tests in 41.637s | OK | 314-test_suite_integrity |
| 81b5ad5d2 | 3.14.3 | 6527 | 2026-10-27T05:38:55Z | 5.6s | 0 | Ran 13 tests in 5.531s | OK | 314-test_archmap |
| 81b5ad5d2 | 3.14.3 | 6527 | 2026-10-27T05:39:00Z | 2.1s | 0 | Ran 3 tests in 0.674s | OK | 314-test_capability_ledger |
| 81b5ad5d2 | 3.14.3 | 6527 | 2026-10-27T05:39:02Z | 4.8s | 0 | Ran 34 tests in 4.707s | OK | 314-test_stranger |
| 81b5ad5d2 | 3.14.3 | 6527 | 2026-10-27T05:39:07Z | 20.1s | 0 | Ran 1 test in 19.343s | OK | 314-W-J6-1 |
| 81b5ad5d2 | 3.12.15 | 6527 | 2026-10-27T05:39:27Z | 34.4s | 0 | Ran 13 tests in 33.554s | OK | 312-test_fictional_register |
| 81b5ad5d2 | 3.12.15 | 6527 | 2026-10-27T05:40:02Z | 41.0s | 0 | Ran 18 tests in 39.764s | OK | 312-test_pii |
| 81b5ad5d2 | 3.12.15 | 6527 | 2026-10-27T05:40:43Z | 44.6s | 0 | Ran 11 tests in 43.789s | OK | 312-test_tenancy_guard |
| 81b5ad5d2 | 3.12.15 | 6527 | 2026-10-27T05:41:28Z | 91.1s | 0 | Ran 6 tests in 90.345s | OK | 312-test_suite_integrity |
| 81b5ad5d2 | 3.12.15 | 6527 | 2026-10-27T05:42:59Z | 13.2s | 0 | Ran 13 tests in 12.313s | OK | 312-test_archmap |
| 81b5ad5d2 | 3.12.15 | 6527 | 2026-10-27T05:43:12Z | 4.1s | 0 | Ran 3 tests in 1.278s | OK | 312-test_capability_ledger |
| 81b5ad5d2 | 3.12.15 | 6527 | 2026-10-27T05:43:16Z | 8.0s | 0 | Ran 34 tests in 7.455s | OK | 312-test_stranger |
| 81b5ad5d2 | 3.12.15 | 6527 | 2026-10-27T05:43:24Z | 46.8s | 0 | Ran 1 test in 44.867s | OK | 312-W-J6-1 |

App import: macOS `3.14.3 import packages.spine.api.app ok` (exit 0); Linux image `Python 3.12.15` / `== exit=0` (exit 0). Containers afterwards: `docker rm -f -v spine-intake-test-pg-6527 exit=0`; `docker ps -a --filter name=-6527` printed `''`. Image: `amd64 sha256:4473831befec8d175cf2045823a2b5b04c82e5cfa512c23e347709959a964b5c` (`spine-linux-5154:u2404-py31215`, not pulled).

Deviation from the brief's docker command, with its reason: T is a linked worktree whose git directory lives in the main repository's `.git`, which the brief's command does not mount; inside the image `git -C T ls-files` exited 128 and the first Linux run of `test_fictional_register` read `FAILED (errors=5)` (an environmental red, RECIPE §5's class of a missing mount; that first launch's files are kept in `runs-first-launch-abandoned/`). The driver adds a read-only bind mount of that `.git` and `safe.directory` through `GIT_CONFIG_*` variables; nothing else changes. The first launch also ran the eight macOS modules green on the abandoned X3 `847a68869`; all rows above are from the relaunch on the final head.

**Web (P):** `git worktree add --detach P 81b5ad5d2…`; `npm --prefix P/web ci` (rc 0); `npm --prefix P/web test` → ` Test Files  12 passed (12)` and `      Tests  395 passed (395)` (rc 0); the TypeScript proofs above with P's typescript 5.9.3; `git -C P status --porcelain` outside `web/node_modules` empty; `git worktree remove --force P` rc 0, then `ls` → `No such file or directory`. P had also been created earlier at J5' (05:24Z) to get a typescript module for the pre-commit proofs, and recreated once on the abandoned X3; each was removed the same way (`evidence/p_*.txt`).

## 16. Ruling 290's split reason (item 11)

- **D** = `git -C T diff 7d9185ace HEAD -- . ':(exclude)evidence/captures/' | wc -c` → `366067` (READY head: `649138`); `tools/door.py` at HEAD: `MAX_DIFF_BYTES = 800_000` (line 167), captures manifested (line 177).
- **A** = 37765 (`DOOR-MB1-banner-5126.md`, the largest of 32 `DOOR-*-banner*` reports in REC, by `ls -l`) + 114133 (`W/6491/FINAL.md`, `wc -c`, the largest maker report among the unit's 18 history rows; the others: 27764, 34222, 39381, 61917) = 151898.
- D + A = 517965 → **split_bytes = 550000**, at or below 761123 and below 800000.
- Ready to paste (screened `FAILING HITS: 0`; `evidence/split-reason.toml`):

```
# split_bytes, ruling 290's threshold (exchange/RULINGS_2026-10-14.md:43) for the EM-1 and J6 stack: the smallest
# multiple of 50,000 at or above D + A. D is the stack's code diff as the CI door measures it, captures excluded:
# 366,067 bytes at 81b5ad5d23b5eb6ad4dcb3fab07469c962ae479c (649,138 at the head before this cure, which still held
# the two report folders the cure removes). A = 151,898 bytes, an allowance for the code PR's two reports: 37,765,
# the largest banner door report saved so far, plus 114,133, the largest maker report in this stack's history.
# D + A = 517,965, so 550,000: below the CI door's limit of 800,000 bytes (MAX_DIFF_BYTES) and below 761,123 bytes,
# the size of PR #335, which that door could not judge.
split_bytes = 550_000
```

## 17. The refusal classes, answered

- Prose matching a rulings or founder file, including joins and close paraphrase: whole and map screens show no NEW; the `+` lines carry only 8 PRIOR rows, each carried unchanged; the remake removed the two joins my first X2 made. Where a sentence rests on a ruling, it now cites the ruling; ruling 267's clause is no longer quoted at :2342 or :2396; ruling 126's and 246's options are cited by line and not restated (e.g. `test_overlay_release.py:650-653`, `:1160-1161`). A paraphrase judgment beyond the 24-character window is not something the screen can establish; the doors read it.
- A carried sentence made false by this unit's own change: the 14 citing lines, :2202's location sentence, the setting's earlier-number sentences, :2342/:2396, the rebuilt ids and every revert line are each answered by the note (section 8) or re-worded in place for the renumbering.
- True only on the branch: each note sentence was read both ways (clause table); branch-only facts say "on the branch this cure was built on"; the revert lines are read on main (note bullet 8).
- Private reports, unit numbers, unreachable commits in landed text: the note names no unit number, no private path, and only commit ids the entry already names; the removed reports are named only as what this landing omits. The pre-existing private numbers are listed for root (section 21).
- Volatile sentences: the note says nothing about any door reading or not reading, and nothing about whether a revert ran.
- Message against measurement, typed counts, short shas: every count in the messages and note comes from a command in this report; no message holds a short sha that breaks the digit rule (7-plus digit runs only inside whole ids).
- Weakened assertion or edited witness: no code token changed (AST, printer, one test-title token); no assertion added, removed or moved.
- An addition falsifying its neighbours: line for line everywhere (all line counts kept), so every path:line stays valid; listings measured (section 8).
- Hex tokens naming no object: every hex token I wrote names a commit, a tree or a measured sha256; the 99 in the revert lines all resolve.
- Lines wrapped inside a name: every file name, branch name and sha in the messages and note sits whole on one line.
- A check the precheck or a door runs that I did not: see "Not run this round".

## 18. The lead's decisions, answered

1. Only R3's rebuild: E3' re-words line 9 alone; J1'..J5' byte-identical. The false sentence about PS-106's cells in `3824b76c4`'s message (6498 A3, 6499 A6) stays in J4' unchanged; listed for root.
2. In place only for NEW rows and the renumbering; everything made stale is answered by X3's note.
3. The `describe` title at `Holds.test.tsx:564` re-worded; the only differing token.
4. Both directories left whole, 13 files, READMEs included; 13 rows for root.
5. 6498 A1: `test_overlay_release.py:1160-1161` re-worded to state what the code does and cite ruling 246 by line (`:1159` keeps the citation); settings `:206` and `release.py:45` untouched, listed for root.
6. Listings measured; no source line I re-worded has a listing copy (the listings copy assertions, which X2 did not touch); the 13 absent `+` lines and the three def labels are named (note bullet 9 names the 13; the def labels are in section 21 only).
7. One entry: heading rule holds; no line I wrote begins with `#`; no numbered heading or census line changed.
8. Contract key kept.
9. Advisories listed for root, none built (section 21).

## 19. Not run this round, and why

`test_overlay_release` and `test_governed_handoff` whole, door 5041's two sabotages, and the importers were not run. Every `.py` X2 touched is AST-equal, docstrings stripped, to J5' (= `561c7cec8`'s bytes), where precheck 6494 ran them; nothing here says they are green at HEAD. This round's precheck runs them at HEAD. No macOS 3.12 venv run was made (Linux is the image).

## 20. Could not establish

- Whether any re-worded sentence is a paraphrase close enough to count, beyond what the 24-character screen sees.
- Why each of the 13 absent listing lines left its source (not traced).
- Whether line 3023's revert order would conflict on the branch (stated as an expectation, not run).
- The note's statement N25 for the round-12 lines 3009-3016 rests on that round's own record; I re-measured only 3032's contiguity at J5'.

## 20a. Asked and not done, or done differently

- The note names the 13 absent `+` listing lines but not the three def-label lines (`:2490`, `:2551`, `:2734`) that the previous round re-worded; my listing measurement covered `+` lines only, and I found the labels after X3 was committed, with the one remake already spent. They are named here and for root.
- P was first created at J5' (before X2's commit, for a typescript module), then on the abandoned X3, then at the final head as the order expects; the web suite and the final TypeScript proofs ran in the last one.
- The Linux runs add a read-only mount of the repository's `.git` and `safe.directory` to the brief's docker command (section 15).
- The token diff uses the parser's leaf tokens (which drive `ts.createScanner`), not a bare scanner loop (section 24).
- The clock checkpoints were all met: J5' at 05:08:53Z, X1 at 05:13:17Z, X2 at 05:26:49Z (remade 05:37:08Z), X3 and the driver at 05:31-05:32Z (relaunched 05:37:19Z).

## 21. For root (none touched)

- The 13 not-carried rows (section 6 table; `evidence/not-carried-rows.md`), each with a proposed own-words reason free of the engine's refused words. The two READMEs are folder indexes of reports rather than reports; the note calls all 13 review reports.
- Class table: SEALED 0, CAPTURE 0, "NEW on code" 0.
- PRIOR rows left at HEAD: 175 (section 25), none NEW.
- Decision 9's advisories: 6498 A3 (and 6499 A6, its class) — `3824b76c4`'s message sentence on PS-106's cells, carried byte-identical in J4'; 6498 A4 (commit ids on no remote ref); A5 (the per-beat cap); A6 (main's C-W3 docstring); 6499 A1 (the mixed card past the clock), A2 (no witness for J6's two tenant predicates), A3 (shard 3 near CI's 1800 s cap), A4 (the retry's extra sealed attempt), A5 (pass 1c with no on-call contact); 6494 A1-A4 (precheck advisories on its own method); 6498 A1's two remaining sites, `exchange/PROVISIONAL_SETTINGS.md:206` and `packages/spine/triage/release.py:45`; 6498 A2's three def-label lines `:2490`, `:2551`, `:2734`, still unlike their def names.
- Private unit numbers in the stack's added text: 11 standalone groups on 6 lines — register `:2431` (2), `:2433` (2), `:3025` (2), `:3027` (2), `:3041` (2), and `packages/spine/api/console_api.py:123` (1). Not printed.
- The split reason (section 16).
- The branch still needs root's A3 scan before any push; the landing-prep step (manifest, plan R1) follows the doors.

## 22. Every file changed, `561c7cec8..HEAD` (line counts, bytes and sha256-16 at HEAD)

| status | path | lines at HEAD | bytes at HEAD | sha256-16 at HEAD | numstat +/- |
|---|---|---|---|---|---|
| M | `ARCHITECTURE_MAP.md` | 1666 | 94224 | `07105341146a3f3d` | +1 -1 |
| D | `evidence/doors/em1-texted-end-2026-10-01/BYPASS-4802.md` | - | - | - | +0 -199 |
| D | `evidence/doors/em1-texted-end-2026-10-01/DOOR-4801.md` | - | - | - | +0 -332 |
| D | `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741-errata-1-recheck.md` | - | - | - | +0 -89 |
| D | `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741-v2-recheck.md` | - | - | - | +0 -137 |
| D | `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741.md` | - | - | - | +0 -220 |
| D | `evidence/doors/em1-texted-end-2026-10-01/README.md` | - | - | - | +0 -23 |
| D | `evidence/makers/em1-texted-end-2026-10-01/MAKER-4765-commit-B.md` | - | - | - | +0 -61 |
| D | `evidence/makers/em1-texted-end-2026-10-01/MAKER-4765.md` | - | - | - | +0 -217 |
| D | `evidence/makers/em1-texted-end-2026-10-01/MAKER-4788.md` | - | - | - | +0 -286 |
| D | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2-errata-1.md` | - | - | - | +0 -198 |
| D | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md` | - | - | - | +0 -538 |
| D | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md` | - | - | - | +0 -746 |
| D | `evidence/makers/em1-texted-end-2026-10-01/README.md` | - | - | - | +0 -21 |
| M | `exchange/CHECKER_CHANGES.md` | 3062 | 563929 | `7b222f74e84eccd1` | +38 -25 |
| M | `exchange/PROVISIONAL_SETTINGS.md` | 218 | 48824 | `b4f855ec0c57b1f6` | +4 -4 |
| M | `packages/spine/api/console_api.py` | 3812 | 210096 | `654d4954b307780f` | +7 -7 |
| M | `packages/spine/console/holds.py` | 366 | 19288 | `c9c9280fb9f43682` | +3 -3 |
| M | `packages/spine/tests/test_human_act_actor.py` | 1106 | 63877 | `513acd325d3fa98b` | +1 -1 |
| M | `packages/spine/tests/test_overlay_release.py` | 2241 | 130316 | `34079a4e7f0a717b` | +14 -14 |
| M | `packages/spine/triage/handoff.py` | 1632 | 94513 | `ac2d1c8e43f75d0d` | +1 -1 |
| M | `packages/spine/triage/release.py` | 292 | 17051 | `85abcfa2898f13fa` | +6 -6 |
| M | `web/src/console/Holds.test.tsx` | 977 | 49133 | `bb7bb9466a985e59` | +2 -2 |
| M | `web/src/console/Holds.tsx` | 959 | 47512 | `7e769457b7686dd7` | +10 -10 |

## 23. Commands and their verbatim result lines (others are quoted in place above)

| command | result line |
|---|---|
| `shasum -a 256 BRIEF.md` | `56773d8b997152c8287b268218cc193d13d45af948a4c4791a730c38e56fc8b9` (equal) |
| `git -C "$H" worktree add -b claude/em1-j6-r241-6527 T 561c7cec8…` | `HEAD is now at 561c7cec8 register: dated addendum after J6's re-cut note, appended` |
| `python3 -I scripts/rebuild.py` (commit-tree ×6, messages on stdin) | six `old -> new` lines (section 1) |
| `git -C T reset --keep 34b5a1800…` | rc 0; `HEAD 34b5a1800077ee6c88d49d1ee038719ad1cf773b`, tree `6a7f801702ac25859d3c46ee6a91a3a4567de8a4` |
| `git -C T rm -r -q` the two directories; `commit -F msgs/x1.txt` | rc 0; `ccb430ab9c06660204752d8c36841a7ab0339ebf`; 13 `D` |
| `python3 -I scripts/x2_apply.py` | ten `…: N lines changed; lines L (J5' L)` lines, counts kept |
| `python3 -I -B tools/archmap.py --check` (before regeneration) | `archmap: ARCHITECTURE_MAP.md differs from regeneration at line 832` |
| `git -C T reset --hard ccb430ab9…` (the remake) | `HEAD is now at ccb430ab9 evidence: delete the folders holding EM-1's 2026-10-01 review reports` |
| `git -C T commit -F msgs/x2.txt` | ` 11 files changed, 74 insertions(+), 74 deletions(-)`; `3bcaec32f56c1d2436410fd54823d08567deedad` |
| `python3 -I scripts/write_register.py`; `commit -F msgs/x3.txt` | `appended 13 lines; register lines 3062`; `81b5ad5d23b5eb6ad4dcb3fab07469c962ae479c` |
| `git -C T status --porcelain` (after X3) | empty |
| `docker ps -a --filter name=-6527 --format '{{.Names}}'` (end) | empty |

## 24. Slips, disclosed

- The remake (section 8a): X2 and X3 were committed once with two joined runs; abandoned shas given. My driver was stopped by its own pid (`kill`, not `pkill`) while its first Linux run was in progress; the two containers it had made were mine and were removed.
- `tools/archmap.py --check` prints the committed and generated line it compares, so one pre-edit docstring line (the source of the old map row) appeared in my terminal; it was written to no file.
- The first bare-scanner token diff (`scripts/tokdiff_bare_scanner.js`) mis-read template literals and JSX (2491 tokens); it was replaced by the parser-leaf token diff, which is the witness.
- In zsh, `"$c:exchange/…"` and `"$c[0-9a-f]*"` misparsed twice in read-only commands; re-run with braces. One `echo` of a line beginning with `=` failed in zsh (read-only).
- P was created three times (J5', the abandoned X3, the final head); each was removed.
- My first PS-row count used a pattern that matched 65 rows; the corrected count (106) is the one reported.

## 25. Embedded tables


### 25a. Class table (`evidence/class-table.md`)

Columns: path:line at the READY head; rows spanned; length; kind; founder mark (U+2301 or U+2691 on a spanned line); class. Source rows: the lead's new_table_561c7cec8.tsv (123) plus the one message row NEW by the text of the base (item 2). No span text is reproduced.

| # | path:line (READY head) | rows | len | kind | founder mark | class |
|---|---|---|---|---|---|---|
| 1 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:74` | 1 | 10 | report file | no | REPORT (file removed by X1) |
| 2 | `packages/spine/triage/release.py:33` | 2 | 15 | docstring | no | RE-WORD |
| 3 | `evidence/doors/em1-texted-end-2026-10-01/BYPASS-4802.md:13` | 1 | 24 | report file | no | REPORT (file removed by X1) |
| 4 | `evidence/doors/em1-texted-end-2026-10-01/BYPASS-4802.md:121` | 1 | 54 | report file | no | REPORT (file removed by X1) |
| 5 | `evidence/doors/em1-texted-end-2026-10-01/BYPASS-4802.md:129` | 1 | 32 | report file | no | REPORT (file removed by X1) |
| 6 | `evidence/doors/em1-texted-end-2026-10-01/BYPASS-4802.md:140` | 1 | 43 | report file | no | REPORT (file removed by X1) |
| 7 | `evidence/doors/em1-texted-end-2026-10-01/BYPASS-4802.md:153` | 1 | 26 | report file | no | REPORT (file removed by X1) |
| 8 | `evidence/doors/em1-texted-end-2026-10-01/BYPASS-4802.md:168` | 1 | 27 | report file | no | REPORT (file removed by X1) |
| 9 | `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741-errata-1-recheck.md:47` | 2 | 28 | report file | yes | REPORT (file removed by X1) |
| 10 | `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741-v2-recheck.md:30` | 1 | 33 | report file | no | REPORT (file removed by X1) |
| 11 | `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741.md:10` | 1 | 37 | report file | no | REPORT (file removed by X1) |
| 12 | `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741.md:58` | 1 | 26 | report file | no | REPORT (file removed by X1) |
| 13 | `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741.md:149` | 1 | 35 | report file | no | REPORT (file removed by X1) |
| 14 | `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741.md:157` | 1 | 24 | report file | no | REPORT (file removed by X1) |
| 15 | `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741.md:159` | 1 | 24 | report file | no | REPORT (file removed by X1) |
| 16 | `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741.md:178` | 1 | 34 | report file | no | REPORT (file removed by X1) |
| 17 | `evidence/makers/em1-texted-end-2026-10-01/MAKER-4765.md:3` | 1 | 32 | report file | no | REPORT (file removed by X1) |
| 18 | `evidence/makers/em1-texted-end-2026-10-01/MAKER-4765.md:66` | 1 | 25 | report file | no | REPORT (file removed by X1) |
| 19 | `evidence/makers/em1-texted-end-2026-10-01/MAKER-4788.md:3` | 1 | 32 | report file | no | REPORT (file removed by X1) |
| 20 | `evidence/makers/em1-texted-end-2026-10-01/MAKER-4788.md:96` | 1 | 26 | report file | no | REPORT (file removed by X1) |
| 21 | `evidence/makers/em1-texted-end-2026-10-01/MAKER-4788.md:224` | 1 | 34 | report file | no | REPORT (file removed by X1) |
| 22 | `evidence/makers/em1-texted-end-2026-10-01/MAKER-4788.md:224` | 1 | 28 | report file | no | REPORT (file removed by X1) |
| 23 | `evidence/makers/em1-texted-end-2026-10-01/MAKER-4788.md:286` | 1 | 28 | report file | no | REPORT (file removed by X1) |
| 24 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2-errata-1.md:44` | 1 | 24 | report file | no | REPORT (file removed by X1) |
| 25 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2-errata-1.md:143` | 1 | 28 | report file | no | REPORT (file removed by X1) |
| 26 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:6` | 1 | 37 | report file | no | REPORT (file removed by X1) |
| 27 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:7` | 1 | 25 | report file | no | REPORT (file removed by X1) |
| 28 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:8` | 1 | 25 | report file | no | REPORT (file removed by X1) |
| 29 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:20` | 1 | 34 | report file | no | REPORT (file removed by X1) |
| 30 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:23` | 1 | 24 | report file | no | REPORT (file removed by X1) |
| 31 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:32` | 1 | 29 | report file | no | REPORT (file removed by X1) |
| 32 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:79` | 1 | 27 | report file | no | REPORT (file removed by X1) |
| 33 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:125` | 2 | 35 | report file | no | REPORT (file removed by X1) |
| 34 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:126` | 1 | 44 | report file | no | REPORT (file removed by X1) |
| 35 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:397` | 1 | 25 | report file | no | REPORT (file removed by X1) |
| 36 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:400` | 1 | 25 | report file | no | REPORT (file removed by X1) |
| 37 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:491` | 1 | 30 | report file | no | REPORT (file removed by X1) |
| 38 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:514` | 1 | 27 | report file | no | REPORT (file removed by X1) |
| 39 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:47` | 1 | 69 | report file | no | REPORT (file removed by X1) |
| 40 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:54` | 1 | 41 | report file | no | REPORT (file removed by X1) |
| 41 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:126` | 1 | 25 | report file | no | REPORT (file removed by X1) |
| 42 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:180` | 1 | 29 | report file | no | REPORT (file removed by X1) |
| 43 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:236` | 1 | 34 | report file | no | REPORT (file removed by X1) |
| 44 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:316` | 1 | 35 | report file | no | REPORT (file removed by X1) |
| 45 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:333` | 1 | 25 | report file | no | REPORT (file removed by X1) |
| 46 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:344` | 1 | 24 | report file | no | REPORT (file removed by X1) |
| 47 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:354` | 1 | 27 | report file | no | REPORT (file removed by X1) |
| 48 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:355` | 1 | 25 | report file | no | REPORT (file removed by X1) |
| 49 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:414` | 1 | 27 | report file | no | REPORT (file removed by X1) |
| 50 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:460` | 1 | 35 | report file | no | REPORT (file removed by X1) |
| 51 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:463` | 1 | 26 | report file | no | REPORT (file removed by X1) |
| 52 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:477` | 1 | 25 | report file | no | REPORT (file removed by X1) |
| 53 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:486` | 1 | 25 | report file | no | REPORT (file removed by X1) |
| 54 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:537` | 1 | 50 | report file | no | REPORT (file removed by X1) |
| 55 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:565` | 1 | 28 | report file | no | REPORT (file removed by X1) |
| 56 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:606` | 1 | 25 | report file | no | REPORT (file removed by X1) |
| 57 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:609` | 1 | 26 | report file | no | REPORT (file removed by X1) |
| 58 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:612` | 1 | 26 | report file | no | REPORT (file removed by X1) |
| 59 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:646` | 1 | 87 | report file | no | REPORT (file removed by X1) |
| 60 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:646` | 1 | 25 | report file | no | REPORT (file removed by X1) |
| 61 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:646` | 1 | 32 | report file | no | REPORT (file removed by X1) |
| 62 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:646` | 1 | 48 | report file | no | REPORT (file removed by X1) |
| 63 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:647` | 1 | 30 | report file | no | REPORT (file removed by X1) |
| 64 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:663` | 1 | 24 | report file | no | REPORT (file removed by X1) |
| 65 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:664` | 1 | 30 | report file | no | REPORT (file removed by X1) |
| 66 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:667` | 1 | 25 | report file | no | REPORT (file removed by X1) |
| 67 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:673` | 1 | 25 | report file | no | REPORT (file removed by X1) |
| 68 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:680` | 1 | 27 | report file | no | REPORT (file removed by X1) |
| 69 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:682` | 1 | 25 | report file | no | REPORT (file removed by X1) |
| 70 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:686` | 1 | 42 | report file | no | REPORT (file removed by X1) |
| 71 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:723` | 1 | 24 | report file | no | REPORT (file removed by X1) |
| 72 | `evidence/makers/em1-texted-end-2026-10-01/README.md:17` | 1 | 27 | report file | no | REPORT (file removed by X1) |
| 73 | `exchange/CHECKER_CHANGES.md:2230` | 1 | 27 | register prose | no | RE-WORD |
| 74 | `exchange/CHECKER_CHANGES.md:2242` | 1 | 35 | register prose | no | RE-WORD |
| 75 | `exchange/CHECKER_CHANGES.md:2255` | 1 | 66 | register prose | no | RE-WORD |
| 76 | `exchange/CHECKER_CHANGES.md:2257` | 1 | 25 | register prose | no | RE-WORD |
| 77 | `exchange/CHECKER_CHANGES.md:2272` | 1 | 24 | register prose | no | RE-WORD |
| 78 | `exchange/CHECKER_CHANGES.md:2342` | 1 | 29 | register prose | no | RE-WORD |
| 79 | `exchange/CHECKER_CHANGES.md:2342` | 1 | 96 | register prose | no | RE-WORD |
| 80 | `exchange/CHECKER_CHANGES.md:2342` | 1 | 54 | register prose | no | RE-WORD |
| 81 | `exchange/CHECKER_CHANGES.md:2348` | 1 | 27 | register prose | no | RE-WORD |
| 82 | `exchange/CHECKER_CHANGES.md:2356` | 1 | 27 | register prose | no | RE-WORD |
| 83 | `exchange/CHECKER_CHANGES.md:2395` | 1 | 35 | register prose | no | RE-WORD |
| 84 | `exchange/CHECKER_CHANGES.md:2396` | 1 | 26 | register prose | no | RE-WORD |
| 85 | `exchange/CHECKER_CHANGES.md:2396` | 1 | 96 | register prose | no | RE-WORD |
| 86 | `exchange/CHECKER_CHANGES.md:2435` | 1 | 28 | register prose | no | RE-WORD |
| 87 | `exchange/CHECKER_CHANGES.md:2454` | 1 | 24 | register prose | no | RE-WORD |
| 88 | `exchange/CHECKER_CHANGES.md:2455` | 1 | 25 | register prose | no | RE-WORD |
| 89 | `exchange/CHECKER_CHANGES.md:2645` | 1 | 24 | register prose | no | RE-WORD |
| 90 | `exchange/CHECKER_CHANGES.md:2655` | 1 | 24 | register prose | no | RE-WORD |
| 91 | `exchange/CHECKER_CHANGES.md:2655` | 1 | 24 | register prose | no | RE-WORD |
| 92 | `exchange/CHECKER_CHANGES.md:2728` | 1 | 24 | register prose | no | RE-WORD |
| 93 | `exchange/CHECKER_CHANGES.md:2761` | 1 | 24 | register prose | no | RE-WORD |
| 94 | `exchange/CHECKER_CHANGES.md:3043` | 1 | 49 | register prose | no | RE-WORD |
| 95 | `packages/spine/api/console_api.py:154` | 2 | 40 | docstring | no | RE-WORD |
| 96 | `packages/spine/api/console_api.py:1029` | 2 | 35 | comment | no | RE-WORD |
| 97 | `packages/spine/api/console_api.py:1157` | 2 | 27 | docstring | no | RE-WORD |
| 98 | `packages/spine/api/console_api.py:1161` | 1 | 25 | docstring | no | RE-WORD |
| 99 | `packages/spine/console/holds.py:267` | 1 | 35 | comment | no | RE-WORD |
| 100 | `packages/spine/console/holds.py:284` | 1 | 24 | comment | no | RE-WORD |
| 101 | `packages/spine/tests/test_human_act_actor.py:167` | 1 | 40 | comment | no | RE-WORD |
| 102 | `packages/spine/tests/test_overlay_release.py:242` | 1 | 25 | comment | no | RE-WORD |
| 103 | `packages/spine/tests/test_overlay_release.py:615` | 1 | 29 | docstring | no | RE-WORD |
| 104 | `packages/spine/tests/test_overlay_release.py:650` | 4 | 191 | comment | no | RE-WORD |
| 105 | `packages/spine/tests/test_overlay_release.py:792` | 1 | 40 | comment | no | RE-WORD |
| 106 | `packages/spine/tests/test_overlay_release.py:993` | 2 | 30 | comment | no | RE-WORD |
| 107 | `packages/spine/tests/test_overlay_release.py:1160` | 1 | 24 | comment | no | RE-WORD |
| 108 | `packages/spine/tests/test_overlay_release.py:1161` | 1 | 24 | comment | no | RE-WORD |
| 109 | `packages/spine/tests/test_overlay_release.py:1914` | 1 | 24 | docstring | no | RE-WORD |
| 110 | `packages/spine/triage/release.py:32` | 1 | 32 | docstring | no | RE-WORD |
| 111 | `packages/spine/triage/release.py:34` | 1 | 25 | docstring | no | RE-WORD |
| 112 | `packages/spine/triage/release.py:187` | 1 | 32 | docstring | no | RE-WORD |
| 113 | `packages/spine/triage/release.py:269` | 1 | 24 | comment | no | RE-WORD |
| 114 | `web/src/console/Holds.test.tsx:564` | 1 | 40 | test title (describe string) | no | RE-WORD |
| 115 | `web/src/console/Holds.test.tsx:752` | 1 | 24 | comment | no | RE-WORD |
| 116 | `web/src/console/Holds.tsx:104` | 1 | 31 | comment | no | RE-WORD |
| 117 | `web/src/console/Holds.tsx:107` | 1 | 31 | comment | no | RE-WORD |
| 118 | `web/src/console/Holds.tsx:170` | 1 | 34 | comment | no | RE-WORD |
| 119 | `web/src/console/Holds.tsx:178` | 1 | 24 | comment | no | RE-WORD |
| 120 | `web/src/console/Holds.tsx:181` | 1 | 24 | comment | no | RE-WORD |
| 121 | `web/src/console/Holds.tsx:398` | 1 | 24 | comment | no | RE-WORD |
| 122 | `web/src/console/Holds.tsx:482` | 2 | 24 | comment | no | RE-WORD |
| 123 | `ARCHITECTURE_MAP.md:832` | 1 | 32 | generated map line | no | RE-WORD at its source (packages/spine/triage/release.py:187), map regenerated |
| 124 | message 3 (`2a20100d9`) line 9 | 2 | 27 | branch message | no | RE-WORD in E3' (line 9 only) |

Totals: RE-WORD 53, REPORT 71; SEALED 0; CAPTURE 0; NEW on code 0.

### 25b. Per-location table: the 123 NEW rows at `561c7cec8`, and HEAD

| # | location at the READY head | kind | len | at HEAD |
|---|---|---|---|---|
| 1 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:74` | QUOTED | 10 | file removed |
| 2 | `packages/spine/triage/release.py:33` | QUOTED | 15 | no failing row |
| 3 | `evidence/doors/em1-texted-end-2026-10-01/BYPASS-4802.md:13` | RUN | 24 | file removed |
| 4 | `evidence/doors/em1-texted-end-2026-10-01/BYPASS-4802.md:121` | RUN | 54 | file removed |
| 5 | `evidence/doors/em1-texted-end-2026-10-01/BYPASS-4802.md:129` | RUN | 32 | file removed |
| 6 | `evidence/doors/em1-texted-end-2026-10-01/BYPASS-4802.md:140` | RUN | 43 | file removed |
| 7 | `evidence/doors/em1-texted-end-2026-10-01/BYPASS-4802.md:153` | RUN | 26 | file removed |
| 8 | `evidence/doors/em1-texted-end-2026-10-01/BYPASS-4802.md:168` | RUN | 27 | file removed |
| 9 | `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741-errata-1-recheck.md:47` | RUN | 28 | file removed |
| 10 | `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741-v2-recheck.md:30` | RUN | 33 | file removed |
| 11 | `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741.md:10` | RUN | 37 | file removed |
| 12 | `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741.md:58` | RUN | 26 | file removed |
| 13 | `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741.md:149` | RUN | 35 | file removed |
| 14 | `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741.md:157` | RUN | 24 | file removed |
| 15 | `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741.md:159` | RUN | 24 | file removed |
| 16 | `evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741.md:178` | RUN | 34 | file removed |
| 17 | `evidence/makers/em1-texted-end-2026-10-01/MAKER-4765.md:3` | RUN | 32 | file removed |
| 18 | `evidence/makers/em1-texted-end-2026-10-01/MAKER-4765.md:66` | RUN | 25 | file removed |
| 19 | `evidence/makers/em1-texted-end-2026-10-01/MAKER-4788.md:3` | RUN | 32 | file removed |
| 20 | `evidence/makers/em1-texted-end-2026-10-01/MAKER-4788.md:96` | RUN | 26 | file removed |
| 21 | `evidence/makers/em1-texted-end-2026-10-01/MAKER-4788.md:224` | RUN | 34 | file removed |
| 22 | `evidence/makers/em1-texted-end-2026-10-01/MAKER-4788.md:224` | RUN | 28 | file removed |
| 23 | `evidence/makers/em1-texted-end-2026-10-01/MAKER-4788.md:286` | RUN | 28 | file removed |
| 24 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2-errata-1.md:44` | RUN | 24 | file removed |
| 25 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2-errata-1.md:143` | RUN | 28 | file removed |
| 26 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:6` | RUN | 37 | file removed |
| 27 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:7` | RUN | 25 | file removed |
| 28 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:8` | RUN | 25 | file removed |
| 29 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:20` | RUN | 34 | file removed |
| 30 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:23` | RUN | 24 | file removed |
| 31 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:32` | RUN | 29 | file removed |
| 32 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:79` | RUN | 27 | file removed |
| 33 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:125` | RUN | 35 | file removed |
| 34 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:126` | RUN | 44 | file removed |
| 35 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:397` | RUN | 25 | file removed |
| 36 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:400` | RUN | 25 | file removed |
| 37 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:491` | RUN | 30 | file removed |
| 38 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md:514` | RUN | 27 | file removed |
| 39 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:47` | RUN | 69 | file removed |
| 40 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:54` | RUN | 41 | file removed |
| 41 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:126` | RUN | 25 | file removed |
| 42 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:180` | RUN | 29 | file removed |
| 43 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:236` | RUN | 34 | file removed |
| 44 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:316` | RUN | 35 | file removed |
| 45 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:333` | RUN | 25 | file removed |
| 46 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:344` | RUN | 24 | file removed |
| 47 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:354` | RUN | 27 | file removed |
| 48 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:355` | RUN | 25 | file removed |
| 49 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:414` | RUN | 27 | file removed |
| 50 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:460` | RUN | 35 | file removed |
| 51 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:463` | RUN | 26 | file removed |
| 52 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:477` | RUN | 25 | file removed |
| 53 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:486` | RUN | 25 | file removed |
| 54 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:537` | RUN | 50 | file removed |
| 55 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:565` | RUN | 28 | file removed |
| 56 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:606` | RUN | 25 | file removed |
| 57 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:609` | RUN | 26 | file removed |
| 58 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:612` | RUN | 26 | file removed |
| 59 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:646` | RUN | 87 | file removed |
| 60 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:646` | RUN | 25 | file removed |
| 61 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:646` | RUN | 32 | file removed |
| 62 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:646` | RUN | 48 | file removed |
| 63 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:647` | RUN | 30 | file removed |
| 64 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:663` | RUN | 24 | file removed |
| 65 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:664` | RUN | 30 | file removed |
| 66 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:667` | RUN | 25 | file removed |
| 67 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:673` | RUN | 25 | file removed |
| 68 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:680` | RUN | 27 | file removed |
| 69 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:682` | RUN | 25 | file removed |
| 70 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:686` | RUN | 42 | file removed |
| 71 | `evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:723` | RUN | 24 | file removed |
| 72 | `evidence/makers/em1-texted-end-2026-10-01/README.md:17` | RUN | 27 | file removed |
| 73 | `exchange/CHECKER_CHANGES.md:2230` | RUN | 27 | no failing row |
| 74 | `exchange/CHECKER_CHANGES.md:2242` | RUN | 35 | no NEW row; carried PRIOR rows PRIOR len 37 |
| 75 | `exchange/CHECKER_CHANGES.md:2255` | RUN | 66 | no NEW row; carried PRIOR rows PRIOR len 47, PRIOR len 34 |
| 76 | `exchange/CHECKER_CHANGES.md:2257` | RUN | 25 | no failing row |
| 77 | `exchange/CHECKER_CHANGES.md:2272` | RUN | 24 | no failing row |
| 78 | `exchange/CHECKER_CHANGES.md:2342` | RUN | 29 | no failing row |
| 79 | `exchange/CHECKER_CHANGES.md:2342` | RUN | 96 | no failing row |
| 80 | `exchange/CHECKER_CHANGES.md:2342` | RUN | 54 | no failing row |
| 81 | `exchange/CHECKER_CHANGES.md:2348` | RUN | 27 | no failing row |
| 82 | `exchange/CHECKER_CHANGES.md:2356` | RUN | 27 | no failing row |
| 83 | `exchange/CHECKER_CHANGES.md:2395` | RUN | 35 | no failing row |
| 84 | `exchange/CHECKER_CHANGES.md:2396` | RUN | 26 | no failing row |
| 85 | `exchange/CHECKER_CHANGES.md:2396` | RUN | 96 | no failing row |
| 86 | `exchange/CHECKER_CHANGES.md:2435` | RUN | 28 | no failing row |
| 87 | `exchange/CHECKER_CHANGES.md:2454` | RUN | 24 | no failing row |
| 88 | `exchange/CHECKER_CHANGES.md:2455` | RUN | 25 | no NEW row; carried PRIOR rows PRIOR len 31, PRIOR len 32, PRIOR len 37 |
| 89 | `exchange/CHECKER_CHANGES.md:2645` | RUN | 24 | no failing row |
| 90 | `exchange/CHECKER_CHANGES.md:2655` | RUN | 24 | no failing row |
| 91 | `exchange/CHECKER_CHANGES.md:2655` | RUN | 24 | no failing row |
| 92 | `exchange/CHECKER_CHANGES.md:2728` | RUN | 24 | no NEW row; carried PRIOR rows PRIOR len 26 |
| 93 | `exchange/CHECKER_CHANGES.md:2761` | RUN | 24 | no failing row |
| 94 | `exchange/CHECKER_CHANGES.md:3043` | RUN | 49 | no failing row |
| 95 | `packages/spine/api/console_api.py:154` | RUN | 40 | no failing row |
| 96 | `packages/spine/api/console_api.py:1029` | RUN | 35 | no failing row |
| 97 | `packages/spine/api/console_api.py:1157` | RUN | 27 | no failing row |
| 98 | `packages/spine/api/console_api.py:1161` | RUN | 25 | no failing row |
| 99 | `packages/spine/console/holds.py:267` | RUN | 35 | no failing row |
| 100 | `packages/spine/console/holds.py:284` | RUN | 24 | no failing row |
| 101 | `packages/spine/tests/test_human_act_actor.py:167` | RUN | 40 | no failing row |
| 102 | `packages/spine/tests/test_overlay_release.py:242` | RUN | 25 | no NEW row; carried PRIOR rows PRIOR len 26 |
| 103 | `packages/spine/tests/test_overlay_release.py:615` | RUN | 29 | no failing row |
| 104 | `packages/spine/tests/test_overlay_release.py:650` | RUN | 191 | no failing row |
| 105 | `packages/spine/tests/test_overlay_release.py:792` | RUN | 40 | no failing row |
| 106 | `packages/spine/tests/test_overlay_release.py:993` | RUN | 30 | no failing row |
| 107 | `packages/spine/tests/test_overlay_release.py:1160` | RUN | 24 | no failing row |
| 108 | `packages/spine/tests/test_overlay_release.py:1161` | RUN | 24 | no failing row |
| 109 | `packages/spine/tests/test_overlay_release.py:1914` | RUN | 24 | no failing row |
| 110 | `packages/spine/triage/release.py:32` | RUN | 32 | no failing row |
| 111 | `packages/spine/triage/release.py:34` | RUN | 25 | no failing row |
| 112 | `packages/spine/triage/release.py:187` | RUN | 32 | no failing row |
| 113 | `packages/spine/triage/release.py:269` | RUN | 24 | no failing row |
| 114 | `web/src/console/Holds.test.tsx:564` | RUN | 40 | no failing row |
| 115 | `web/src/console/Holds.test.tsx:752` | RUN | 24 | no failing row |
| 116 | `web/src/console/Holds.tsx:104` | RUN | 31 | no failing row |
| 117 | `web/src/console/Holds.tsx:107` | RUN | 31 | no failing row |
| 118 | `web/src/console/Holds.tsx:170` | RUN | 34 | no failing row |
| 119 | `web/src/console/Holds.tsx:178` | RUN | 24 | no failing row |
| 120 | `web/src/console/Holds.tsx:181` | RUN | 24 | no failing row |
| 121 | `web/src/console/Holds.tsx:398` | RUN | 24 | no failing row |
| 122 | `web/src/console/Holds.tsx:482` | RUN | 24 | no failing row |
| 123 | `ARCHITECTURE_MAP.md:832` | RUN | 32 | no failing row |

### 25c. PRIOR and message rows left at HEAD (`evidence/prior-rows-head.md`)

| # | screen | location | len | holders (M files) | on a line this round wrote | carried unchanged |
|---|---|---|---|---|---|---|
| 1 | whole | `message 3 (ede9de1ae) line 15` | 25 | 16 | no | message carried byte-identical |
| 2 | whole | `message 7 (638847eae) line 7` | 28 | 13 | no | message carried byte-identical |
| 3 | whole | `exchange/CHECKER_CHANGES.md:2202` | 47 | 2 | no | - |
| 4 | whole | `exchange/CHECKER_CHANGES.md:2214` | 14 | 83 | no | - |
| 5 | whole | `exchange/CHECKER_CHANGES.md:2214` | 16 | 39 | no | - |
| 6 | whole | `exchange/CHECKER_CHANGES.md:2277` | 16 | 38 | no | - |
| 7 | whole | `exchange/CHECKER_CHANGES.md:2290` | 57 | 11 | no | - |
| 8 | whole | `exchange/CHECKER_CHANGES.md:2292` | 14 | 2 | no | - |
| 9 | whole | `exchange/CHECKER_CHANGES.md:2377` | 11 | 29 | no | - |
| 10 | whole | `exchange/CHECKER_CHANGES.md:2429` | 11 | 29 | no | - |
| 11 | whole | `exchange/CHECKER_CHANGES.md:2664` | 10 | 286 | no | - |
| 12 | whole | `exchange/CHECKER_CHANGES.md:2966` | 12 | 31 | no | - |
| 13 | whole | `packages/spine/tests/test_overlay_release.py:732` | 3 | 1837 | no | - |
| 14 | whole | `packages/spine/tests/test_overlay_release.py:1181` | 15 | 75 | no | - |
| 15 | whole | `packages/spine/tests/test_overlay_release.py:1638` | 19 | 10 | no | - |
| 16 | whole | `packages/spine/tests/test_overlay_release.py:1838` | 15 | 1 | no | - |
| 17 | whole | `web/src/console/Holds.tsx:397` | 15 | 11 | no | - |
| 18 | whole | `exchange/CHECKER_CHANGES.md:2202` | 49 | 2 | no | - |
| 19 | whole | `exchange/CHECKER_CHANGES.md:2202` | 24 | 1 | no | - |
| 20 | whole | `exchange/CHECKER_CHANGES.md:2202` | 25 | 41 | no | - |
| 21 | whole | `exchange/CHECKER_CHANGES.md:2204` | 24 | 1 | no | - |
| 22 | whole | `exchange/CHECKER_CHANGES.md:2206` | 31 | 23 | no | - |
| 23 | whole | `exchange/CHECKER_CHANGES.md:2218` | 25 | 1 | no | - |
| 24 | whole | `exchange/CHECKER_CHANGES.md:2218` | 25 | 18 | no | - |
| 25 | whole | `exchange/CHECKER_CHANGES.md:2222` | 24 | 9 | no | - |
| 26 | whole | `exchange/CHECKER_CHANGES.md:2224` | 30 | 9 | no | - |
| 27 | whole | `exchange/CHECKER_CHANGES.md:2241` | 26 | 1 | no | - |
| 28 | whole | `exchange/CHECKER_CHANGES.md:2241` | 43 | 1 | no | - |
| 29 | whole | `exchange/CHECKER_CHANGES.md:2242` | 37 | 2 | yes | yes (shown, carried.py) |
| 30 | whole | `exchange/CHECKER_CHANGES.md:2244` | 67 | 28 | no | - |
| 31 | whole | `exchange/CHECKER_CHANGES.md:2247` | 42 | 2 | no | - |
| 32 | whole | `exchange/CHECKER_CHANGES.md:2247` | 32 | 5 | no | - |
| 33 | whole | `exchange/CHECKER_CHANGES.md:2247` | 27 | 2 | no | - |
| 34 | whole | `exchange/CHECKER_CHANGES.md:2248` | 32 | 3 | no | - |
| 35 | whole | `exchange/CHECKER_CHANGES.md:2248` | 57 | 11 | no | - |
| 36 | whole | `exchange/CHECKER_CHANGES.md:2250` | 25 | 17 | no | - |
| 37 | whole | `exchange/CHECKER_CHANGES.md:2251` | 35 | 5 | no | - |
| 38 | whole | `exchange/CHECKER_CHANGES.md:2253` | 30 | 3 | no | - |
| 39 | whole | `exchange/CHECKER_CHANGES.md:2254` | 24 | 7 | no | - |
| 40 | whole | `exchange/CHECKER_CHANGES.md:2255` | 47 | 3 | yes | yes (shown, carried.py) |
| 41 | whole | `exchange/CHECKER_CHANGES.md:2255` | 34 | 2 | yes | yes (shown, carried.py) |
| 42 | whole | `exchange/CHECKER_CHANGES.md:2262` | 31 | 23 | no | - |
| 43 | whole | `exchange/CHECKER_CHANGES.md:2273` | 28 | 2 | no | - |
| 44 | whole | `exchange/CHECKER_CHANGES.md:2274` | 58 | 1 | no | - |
| 45 | whole | `exchange/CHECKER_CHANGES.md:2274` | 26 | 1 | no | - |
| 46 | whole | `exchange/CHECKER_CHANGES.md:2280` | 26 | 1 | no | - |
| 47 | whole | `exchange/CHECKER_CHANGES.md:2284` | 25 | 22 | no | - |
| 48 | whole | `exchange/CHECKER_CHANGES.md:2290` | 57 | 11 | no | - |
| 49 | whole | `exchange/CHECKER_CHANGES.md:2291` | 67 | 28 | no | - |
| 50 | whole | `exchange/CHECKER_CHANGES.md:2306` | 24 | 9 | no | - |
| 51 | whole | `exchange/CHECKER_CHANGES.md:2325` | 38 | 5 | no | - |
| 52 | whole | `exchange/CHECKER_CHANGES.md:2329` | 25 | 15 | no | - |
| 53 | whole | `exchange/CHECKER_CHANGES.md:2329` | 24 | 8 | no | - |
| 54 | whole | `exchange/CHECKER_CHANGES.md:2340` | 25 | 22 | no | - |
| 55 | whole | `exchange/CHECKER_CHANGES.md:2346` | 31 | 1 | no | - |
| 56 | whole | `exchange/CHECKER_CHANGES.md:2374` | 35 | 4 | no | - |
| 57 | whole | `exchange/CHECKER_CHANGES.md:2392` | 25 | 22 | no | - |
| 58 | whole | `exchange/CHECKER_CHANGES.md:2400` | 25 | 2 | no | - |
| 59 | whole | `exchange/CHECKER_CHANGES.md:2401` | 50 | 2 | no | - |
| 60 | whole | `exchange/CHECKER_CHANGES.md:2401` | 31 | 1 | no | - |
| 61 | whole | `exchange/CHECKER_CHANGES.md:2402` | 57 | 11 | no | - |
| 62 | whole | `exchange/CHECKER_CHANGES.md:2403` | 24 | 2 | no | - |
| 63 | whole | `exchange/CHECKER_CHANGES.md:2427` | 35 | 4 | no | - |
| 64 | whole | `exchange/CHECKER_CHANGES.md:2433` | 25 | 22 | no | - |
| 65 | whole | `exchange/CHECKER_CHANGES.md:2444` | 38 | 1 | no | - |
| 66 | whole | `exchange/CHECKER_CHANGES.md:2444` | 38 | 9 | no | - |
| 67 | whole | `exchange/CHECKER_CHANGES.md:2449` | 49 | 2 | no | - |
| 68 | whole | `exchange/CHECKER_CHANGES.md:2455` | 31 | 44 | yes | yes (shown, carried.py) |
| 69 | whole | `exchange/CHECKER_CHANGES.md:2455` | 32 | 9 | yes | yes (shown, carried.py) |
| 70 | whole | `exchange/CHECKER_CHANGES.md:2455` | 37 | 5 | yes | yes (shown, carried.py) |
| 71 | whole | `exchange/CHECKER_CHANGES.md:2457` | 25 | 4 | no | - |
| 72 | whole | `exchange/CHECKER_CHANGES.md:2457` | 42 | 10 | no | - |
| 73 | whole | `exchange/CHECKER_CHANGES.md:2466` | 24 | 7 | no | - |
| 74 | whole | `exchange/CHECKER_CHANGES.md:2468` | 31 | 1 | no | - |
| 75 | whole | `exchange/CHECKER_CHANGES.md:2468` | 31 | 1 | no | - |
| 76 | whole | `exchange/CHECKER_CHANGES.md:2493` | 28 | 1 | no | - |
| 77 | whole | `exchange/CHECKER_CHANGES.md:2660` | 27 | 1 | no | - |
| 78 | whole | `exchange/CHECKER_CHANGES.md:2660` | 24 | 63 | no | - |
| 79 | whole | `exchange/CHECKER_CHANGES.md:2706` | 40 | 5 | no | - |
| 80 | whole | `exchange/CHECKER_CHANGES.md:2710` | 25 | 10 | no | - |
| 81 | whole | `exchange/CHECKER_CHANGES.md:2711` | 24 | 3 | no | - |
| 82 | whole | `exchange/CHECKER_CHANGES.md:2711` | 24 | 22 | no | - |
| 83 | whole | `exchange/CHECKER_CHANGES.md:2715` | 24 | 1 | no | - |
| 84 | whole | `exchange/CHECKER_CHANGES.md:2726` | 25 | 6 | no | - |
| 85 | whole | `exchange/CHECKER_CHANGES.md:2728` | 26 | 7 | yes | yes (shown, carried.py) |
| 86 | whole | `exchange/CHECKER_CHANGES.md:2729` | 24 | 4 | no | - |
| 87 | whole | `exchange/CHECKER_CHANGES.md:2771` | 25 | 3 | no | - |
| 88 | whole | `exchange/CHECKER_CHANGES.md:2778` | 26 | 7 | no | - |
| 89 | whole | `exchange/CHECKER_CHANGES.md:2790` | 28 | 1 | no | - |
| 90 | whole | `exchange/CHECKER_CHANGES.md:2832` | 24 | 9 | no | - |
| 91 | whole | `exchange/CHECKER_CHANGES.md:2840` | 26 | 7 | no | - |
| 92 | whole | `exchange/CHECKER_CHANGES.md:2887` | 29 | 8 | no | - |
| 93 | whole | `exchange/CHECKER_CHANGES.md:2922` | 32 | 9 | no | - |
| 94 | whole | `exchange/CHECKER_CHANGES.md:2922` | 30 | 49 | no | - |
| 95 | whole | `exchange/CHECKER_CHANGES.md:2922` | 30 | 9 | no | - |
| 96 | whole | `exchange/CHECKER_CHANGES.md:2924` | 26 | 15 | no | - |
| 97 | whole | `exchange/CHECKER_CHANGES.md:2943` | 25 | 4 | no | - |
| 98 | whole | `exchange/CHECKER_CHANGES.md:2971` | 25 | 9 | no | - |
| 99 | whole | `exchange/CHECKER_CHANGES.md:2984` | 25 | 22 | no | - |
| 100 | whole | `exchange/CHECKER_CHANGES.md:2996` | 25 | 4 | no | - |
| 101 | whole | `exchange/CHECKER_CHANGES.md:3003` | 39 | 3 | no | - |
| 102 | whole | `exchange/CHECKER_CHANGES.md:3003` | 29 | 8 | no | - |
| 103 | whole | `exchange/CHECKER_CHANGES.md:3019` | 25 | 4 | no | - |
| 104 | whole | `exchange/CHECKER_CHANGES.md:3037` | 29 | 8 | no | - |
| 105 | whole | `exchange/PROVISIONAL_SETTINGS.md:206` | 25 | 12 | no | - |
| 106 | whole | `exchange/PROVISIONAL_SETTINGS.md:206` | 28 | 10 | no | - |
| 107 | whole | `exchange/PROVISIONAL_SETTINGS.md:206` | 28 | 10 | no | - |
| 108 | whole | `exchange/PROVISIONAL_SETTINGS.md:210` | 24 | 7 | yes | yes (shown, carried.py) |
| 109 | whole | `packages/spine/api/console_api.py:1028` | 24 | 1 | no | - |
| 110 | whole | `packages/spine/api/console_api.py:1035` | 34 | 1 | no | - |
| 111 | whole | `packages/spine/api/console_api.py:1132` | 24 | 1 | no | - |
| 112 | whole | `packages/spine/api/console_api.py:1154` | 26 | 1 | no | - |
| 113 | whole | `packages/spine/api/console_api.py:1155` | 33 | 1 | no | - |
| 114 | whole | `packages/spine/console/holds.py:243` | 24 | 1 | no | - |
| 115 | whole | `packages/spine/escalation.py:118` | 28 | 10 | no | - |
| 116 | whole | `packages/spine/escalation.py:342` | 27 | 5 | no | - |
| 117 | whole | `packages/spine/store/fold.py:38` | 25 | 1 | no | - |
| 118 | whole | `packages/spine/store/fold.py:150` | 24 | 1 | no | - |
| 119 | whole | `packages/spine/tests/test_human_act_actor.py:165` | 24 | 1 | no | - |
| 120 | whole | `packages/spine/tests/test_human_act_actor.py:282` | 24 | 1 | no | - |
| 121 | whole | `packages/spine/tests/test_journey_1_member_reports.py:126` | 24 | 8 | no | - |
| 122 | whole | `packages/spine/tests/test_journey_1_member_reports.py:128` | 34 | 1 | no | - |
| 123 | whole | `packages/spine/tests/test_journey_1_member_reports.py:140` | 26 | 1 | no | - |
| 124 | whole | `packages/spine/tests/test_journey_1_member_reports.py:141` | 38 | 2 | no | - |
| 125 | whole | `packages/spine/tests/test_journey_1_member_reports.py:145` | 38 | 1 | no | - |
| 126 | whole | `packages/spine/tests/test_journey_1_member_reports.py:146` | 24 | 7 | no | - |
| 127 | whole | `packages/spine/tests/test_overlay_release.py:241` | 24 | 13 | no | - |
| 128 | whole | `packages/spine/tests/test_overlay_release.py:242` | 26 | 1 | yes | yes: the same PRIOR row (len 26, 2 rows, 1 holder) stands at the READY head; it runs from the unchanged end of line 242 into unchanged line 243 |
| 129 | whole | `packages/spine/tests/test_overlay_release.py:442` | 24 | 13 | no | - |
| 130 | whole | `packages/spine/tests/test_overlay_release.py:538` | 31 | 1 | no | - |
| 131 | whole | `packages/spine/tests/test_overlay_release.py:649` | 26 | 1 | no | - |
| 132 | whole | `packages/spine/tests/test_overlay_release.py:658` | 35 | 9 | no | - |
| 133 | whole | `packages/spine/tests/test_overlay_release.py:676` | 28 | 2 | no | - |
| 134 | whole | `packages/spine/tests/test_overlay_release.py:680` | 49 | 1 | no | - |
| 135 | whole | `packages/spine/tests/test_overlay_release.py:717` | 35 | 1 | no | - |
| 136 | whole | `packages/spine/tests/test_overlay_release.py:735` | 35 | 1 | no | - |
| 137 | whole | `packages/spine/tests/test_overlay_release.py:838` | 27 | 2 | no | - |
| 138 | whole | `packages/spine/tests/test_overlay_release.py:878` | 28 | 1 | no | - |
| 139 | whole | `packages/spine/tests/test_overlay_release.py:896` | 24 | 2 | no | - |
| 140 | whole | `packages/spine/tests/test_overlay_release.py:1257` | 31 | 2 | no | - |
| 141 | whole | `packages/spine/tests/test_overlay_release.py:1275` | 31 | 1 | no | - |
| 142 | whole | `packages/spine/tests/test_overlay_release.py:1305` | 28 | 1 | no | - |
| 143 | whole | `packages/spine/tests/test_overlay_release.py:1354` | 36 | 1 | no | - |
| 144 | whole | `packages/spine/tests/test_overlay_release.py:1458` | 27 | 3 | no | - |
| 145 | whole | `packages/spine/tests/test_overlay_release.py:1685` | 32 | 66 | no | - |
| 146 | whole | `packages/spine/tests/test_overlay_release.py:1723` | 28 | 1 | no | - |
| 147 | whole | `packages/spine/tests/test_overlay_release.py:1804` | 27 | 1 | no | - |
| 148 | whole | `packages/spine/tests/test_overlay_release.py:1855` | 33 | 1 | no | - |
| 149 | whole | `packages/spine/tests/test_overlay_release.py:1857` | 25 | 3 | no | - |
| 150 | whole | `packages/spine/triage/handoff.py:857` | 25 | 2 | no | - |
| 151 | whole | `packages/spine/triage/handoff.py:858` | 26 | 1 | no | - |
| 152 | whole | `packages/spine/triage/handoff.py:860` | 28 | 2 | no | - |
| 153 | whole | `packages/spine/triage/handoff.py:861` | 30 | 3 | no | - |
| 154 | whole | `packages/spine/triage/handoff.py:870` | 33 | 1 | no | - |
| 155 | whole | `packages/spine/triage/release.py:27` | 26 | 1 | no | - |
| 156 | whole | `packages/spine/triage/release.py:248` | 28 | 1 | no | - |
| 157 | whole | `packages/spine/triage/release.py:282` | 32 | 66 | no | - |
| 158 | whole | `verifier/EXPORT_FORMAT.md:590` | 24 | 1 | no | - |
| 159 | whole | `web/src/console/Holds.test.tsx:21` | 24 | 1 | no | - |
| 160 | whole | `web/src/console/Holds.test.tsx:345` | 30 | 1 | no | - |
| 161 | whole | `web/src/console/Holds.test.tsx:549` | 24 | 1 | no | - |
| 162 | whole | `web/src/console/Holds.test.tsx:556` | 45 | 1 | no | - |
| 163 | whole | `web/src/console/Holds.test.tsx:594` | 24 | 9 | no | - |
| 164 | whole | `web/src/console/Holds.test.tsx:648` | 24 | 9 | no | - |
| 165 | whole | `web/src/console/Holds.test.tsx:684` | 24 | 2 | no | - |
| 166 | whole | `web/src/console/Holds.test.tsx:698` | 33 | 1 | no | - |
| 167 | whole | `web/src/console/Holds.test.tsx:857` | 25 | 3 | no | - |
| 168 | whole | `web/src/console/Holds.test.tsx:969` | 24 | 9 | no | - |
| 169 | whole | `web/src/console/Holds.tsx:84` | 24 | 1 | no | - |
| 170 | whole | `web/src/console/Holds.tsx:102` | 29 | 1 | no | - |
| 171 | whole | `web/src/console/Holds.tsx:109` | 31 | 1 | no | - |
| 172 | whole | `web/src/console/Holds.tsx:389` | 24 | 1 | no | - |
| 173 | whole | `web/src/console/Holds.tsx:392` | 27 | 2 | no | - |
| 174 | whole | `web/src/console/Holds.tsx:746` | 25 | 3 | no | - |
| 175 | map | `ARCHITECTURE_MAP.md:104` | 26 | 1 | no | - |

## 26. Revert

Nothing is pushed or landed. On the branch, newest first: `git -C <HOME>/Work/libration-worktrees/em1-j6-r241-6527 revert --no-edit 81b5ad5d23b5eb6ad4dcb3fab07469c962ae479c 3bcaec32f56c1d2436410fd54823d08567deedad ccb430ab9c06660204752d8c36841a7ab0339ebf` undoes X3, X2 and X1; the six rebuilt commits carry the originals' trees. To drop the round entirely, root may remove the worktree and the branch `claude/em1-j6-r241-6527`, which no other ref uses.

## 27. Self-screen
Run last, at 2026-10-27T05:51:56Z, over this file before this paragraph was added: `python3 -I scripts/r241_6509.py "$H" 7d9185ace --textfile FINAL.md` → `FAILING HITS: 16 | by class: {'PRIOR': 16} | T1 0 T2 16 | messages 0 | peak RSS bytes 388087808 | seconds 4.4`. NEW 0. The paragraph adds only this command, its result line and the time.
