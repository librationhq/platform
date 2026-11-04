*Saved verbatim from the report of door 7207 on J4-INTERRUPTED; nothing below this line is added or removed.*

#7207 — DOOR (banner, the signing door): J4-INTERRUPTED's dry package on main 8d58c293a, tip 945413d6e — SAFE

PACKAGE 0852b9da0ea397cd

Worker 7207, a banner-vantage door in stream L under root 6319. I made no part of the module or its preps and judged no earlier round of it. `shasum -a 256` of the brief printed the value I was given before I read it. STARTED records 2026-11-04T21:17:29Z, so my mandatory stop is 01:17:29Z. Times are UTC from the system clock. I read whole: the module at the tip, the manifest, every generated text, `M-J4-prep-r3-7194-report.md` (the final maker's report, 29,779 bytes as saved, sha256 16 hex `0881a161c23b2261`, the dry's FINAL MAKER line), 7201's report, 7184's report and the BLOCKING sections of the brief's other models, and the Advisory section of each of the 9 door saves.

**Verdict in one line.** I sign. My dry gives root's ten files byte for byte; the module's bytes are equal at the doored head and the tip; the module is green over this main on macOS; and I found no generated figure, cite, gloss, row, save, guard result or screen row in a text entering main that is false. Advisories follow, and two rows of the record's unowned observations are for root.

Notation. `<S>` is my scratch folder (`<scratchpad>/7207`), holding `<S>/clone` and `<S>/dryclone` (fresh clones of main from origin, objects borrowed by `--reference` from the common store, where I wrote nothing) and `<S>/merged` (a worktree of `<S>/clone`, never pushed). `<E>` is root's folder `landing-j4-6319`. B is the base `7d9185ace`, D the doored head `52fda7eaf`, T the tip `945413d6e`, M the module (M:n a line at T, and at D, the blob being one), man:n a line of the manifest at T. Scripts and captures are under this report's folder, `scripts/` and `evidence/`.

## 0. The package is root's

| item | command, then result |
|---|---|
| refs on origin | `git ls-remote https://github.com/librationhq/platform.git` at 21:18Z and at finish (section 12): `claude/j4-prep-7194` at `945413d6ee3142730097d3d6b7dd3759d2323f32`, `main` at `8d58c293aef9b1041783ec15ff0bfb449e4902cf` |
| the base | `git merge-base 8d58c293a 945413d6e` printed `7d9185acef112b0da5b3123350f9de6e9428066c` |
| the manifest copy | `git show 945413d6e:tools/landing/manifests/j4-interrupted.toml`, then `cmp` against `<E>/j4-interrupted.toml`: `cmp manifest=0` |
| my `check`, main's engine | exit 0: `CHECK: every pre-merge refusal passed for J4-INTERRUPTED on main at 8d58c293a; register entry 44 is next; nothing written`, the brief's line (`evidence/check.txt`) |
| my `dry`, main's engine | exit 0, the PACKAGE above; 80 banner lines plus 1 blank at fix_plan.md line 19 (longest 78); the entry after the log's line 1783; the code PR 87,215 bytes; `The records lane: 5 reports in 1 part(s).` (`evidence/dry.txt`); `<S>/dryclone` porcelain 0 after |
| against root's | `find -type f` prints 10 on each side; `cmp -s` of each of root's ten files against mine: ten `cmp=0` lines (`evidence/cmp-out.txt`) |

**The base I read the hand's sentences against is main 8d58c293a.** `git rev-list --count 7d9185ace..8d58c293a` prints 16. No hand sentence asserts main's state since the base: `scripts/ast_words.py` (`evidence/ast-words.txt`) sweeps the manifest and M for the words main, today, currently, still, now, already, yet, latest, landed, unchanged and since. The manifest hits are man:24 (a save's bytes) and man:118 (what the product does); M's are `main()` at M:47, M:60 and M:290, M:53's worker, M:77's code against its measure, and M:158 and M:257's own moments. The manifest holds one commit id, the base (man:56), and no `file:line`; M holds neither. Among the files M names, `console_api.py` and `test_living_loop.py` have moved since B; `worker.py`, `api/app.py`, `test_worker_seams.py`, `test_journey_4_maintainer_recovers.py`, `test_process_export.py`, `db_util.py`, `local_tsa.py`, the verifier, the doctrine and the ledger return `git diff --quiet` 0. The B..main diff of `console_api.py` adds one `with _conn() as conn` line among those I filtered for connection, health and export words, and the living loop's hunks leave `_sign_in` and `_report` as they were (I read both at main). M names no moved line by number.

## 1. The carry (mandate 1)

- `git diff --name-only 52fda7eaf 945413d6e` prints one path, `tools/landing/manifests/j4-interrupted.toml`. The brief admits the manifest and the map; the map did not move after D, as the module did not.
- `rev-parse` of M at D and at T prints `20706c4889801735a633d6ba40707e807fc5baa4` both times.
- `git rev-list --parents 7d9185ace..945413d6e` prints seven single-parent commits in the chain the texts count. By `git diff-tree`: `5bb7ca7cd` the map and M (added); `0f9187b13`, `c62808521`, `52fda7eaf` M alone; `ba080450f` the manifest (added); `a154d2e6f` and `945413d6e` the manifest alone.
- `git diff -U0 a154d2e6f 945413d6e` hunks: `-18,4 +18,4`, `-30,2 +30,3`, `-38 +39`, `-53 +54`, `-91 +92`, `-96,0 +98`.
- The docstring's "code unchanged since measured": the AST less docstrings at `5bb7ca7cd`, `0f9187b13`, `c62808521` and D each equal T's (`ast-less-docstrings … == tip True`, four lines). When S1 and S2 were measured I did not establish; that stands as 7160 and 7194 say.

## 2. The module on the merged tree (mandate 2)

- **The tree** (`scripts/merged.sh`, 7184's re-pointed; `evidence/merged.txt`): `merge exit=1 conflicted [ARCHITECTURE_MAP.md ] hunks 1`; taken from main's side and regenerated by the tree's own tool, as the row says; `merged commit ea0bfd6957027f823ce1c097b5aad2c8fe374990 tree 352480e24698e37265cf3d87de3dc32ec030733a parents 8d58c293a… 945413d6e…`, never pushed; `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. That tree id equals the one 7201 prints for its merged tree. `paths differing from main` are the map, M and the manifest; numstat `2 1`, `290 0`, `264 0`. The map's diff is the file count (173 to 174, 164 to 165) and M's row.
- **The load at my start.** At STARTED, `uptime` read `315.32 323.54 365.42`. No load gate applies; I record it as the brief asks.
- **The run,** macOS, `SPINE_TEST_WORKER=7207`, Python 3.14.3, GATE-ACTIVE absent and the oracle count `0` before it. The test-agent count read 13 at my first look and 12 at three polls, so my driver held for the ceiling from 21:20:36Z until it read 11 at 21:23:46Z (`evidence/tests-wait.txt`). Pre-line `21:23:46Z load 304.25 310.42 344.25`. Result (`evidence/tests-test_journey_4_failure_interrupted_sessions.txt`): `Ran 1 test in 307.910s`, `OK`, `21:29:07Z test_journey_4_failure_interrupted_sessions exit=0`; `grep -c -i skip` prints `0`. `evidence/tests-end.txt`: `containers before removal []`, `containers after removal []`. **M is green over this main, on the first run; the red rule did not fire and I made no re-run.**
- **7194's red.** Its first run ended `Ran 0 tests`, `FAILED (errors=1)`, a 120-second subprocess limit in `db_util.start_db()`, cause not established by it. On this main and this tree, 7194's re-run, 7201's two rows and mine are green. Mine neither confirms nor rules out its reading, and no body of M ran in that red.
- **No other test, no product path.** The merged tree differs from main in the three paths above alone. M imports `test_living_loop` and `test_worker_seams` as modules (M:106-108), so no TestCase of theirs enters its namespace, and the run counts `Ran 1 test`.
- **The shard deal** (`scripts/part.py`, by import only, run with each tree as cwd; `evidence/shards.txt`; `statespec_shards.py`'s `partition` deals the heavy modules first, then the rest by name, round-robin). Main: `modules 164`, sizes `[28, 28, 27, 27, 27, 27]`. Merged: `modules 165`, `check_complete []`, sizes `[28, 28, 28, 27, 27, 27]`, M in shard 4. `others that change shard 89`, each moving to the next shard: 15 from 1 to 2, 15 from 2 to 3, 14 from 3 to 4, 15 from 4 to 5, 15 from 5 to 6, 15 from 6 to 1; 75 unmoved, the five heavy modules among them. **By module count the largest does not grow:** it stays 28, held by three shards where two held it. **By test-file bytes it grows:** the largest shard is shard 1 at 1,484,093 bytes on main and shard 2 at 1,684,610 bytes merged, because `test_landing_engine` (225,149 bytes) and `test_verification` (218,908 bytes) move from shard 1 to shard 2. Bytes are not walls, and I measured no wall. See A6.

## 3. Each generated text's truth (mandate 3)

- **What changes** (land-msg.txt:19, the banner, the log entry). `git rev-list --count 7d9185ace..945413d6e` 7, `--merges` 0; `Co-Authored-By: Claude Opus 5.5` lines 7, `Landing-Basis` lines 0. `git diff --numstat --no-renames`: `2 1` map, `290 0` M, `264 0` manifest, so +556 −1 over 3 files; `--name-status`: `M`, `A`, `A`.
- **The merge** (land-msg.txt:21-26; banner's A MERGED STATE). Two branch-side paths at the tip's blob, the map resolved by one rule: equal to my merged tree. The hand's paragraph names no fact of the other side. I read its two refusal clauses in `tools/landing/merge.py`: `regenerate_map`'s `lost` test (:99-103) and `merge`'s `must`/`may` test (:259-262). Read, not provoked.
- **The numbers** (land-msg.txt:28, the banner). `git ls-tree --name-only 8d58c293a db/migrations/ | tail -1` is `0133_native_refusal_reaches_triage.sql`, and `029dfb7f1` is K1-NATIVE-REFUSAL's landing; the unit touches nothing under `db`. The anchors, re-measured with the tree's own stripper over the merged corpus (`evidence/anchors.txt`): `migrations 133 ALWAYS 112 RLS 64`; `test_migrations.py` asserts the same two. `tools/stranger_sources.json`'s `files` holds 14 entries and the diff touches none. One `def test_` in M. No sealed path in the diff.
- **The law list** (land-msg.txt:30-40). Door 7083's B1 measure (`scripts/b1.py`, 7184's; `evidence/b1.txt`): `B1 out: own-words rulings-file cites 28, outside the law list 0`; `law-list rulings [13, 64, 123, 241, 278, 279, 287, 290]; rulings the texts name [13, 64, 123, 241, 278, 279, 287, 290]; named outside the list []`; `outside list []`. I read the first sixteen characters of each of the ten cited lines on main: each opens the ruling or rule its row names.
- **The two hand glosses in the list.** Ruling 64: 6819 (line 11 heading, its answer not established and NO by bytes only), 6831 and 6978 (each NO in its heading) each give that written answer, and the unit moves no checker. Ruling 241: maker 6943's commit is one hunk of one line in M (`git diff --numstat c62808521 52fda7eaf` prints `1 1`; `@@` count 1), and 6970's check 7(b) and 7(f) ran the instrument over the range, which holds M and the messages.
- **The doors** (land-msg.txt:42-45; the banner). Door saves the manifest names: 9 plus the signing door, 10. Carried 3: 6977, 6978 and the signing placeholder, each ending SAFE once this report fills it. The two held doors named as ending REFUSED (6818, 6819) each end in that word; the other five held doors (6817, 6829, 6830, 6831, 6970) end SAFE and are given no ending (`evidence/saves.txt`). Both quoted openings are their whole heading lines less the leading mark, and both name D.
- **The records** (land-msg.txt:47, the log entry, the READMEs). Lane 5 (2 door, 3 maker), held 9, so 14 others: the 15 saves less the final maker. Carried sizes sum to 164,330 bytes, under the 400,000 threshold. 7 substitutions in 1 record (6943 `subs 7`, the other lane saves and the final maker 0). "No carried report ends REFUSED" is true: 6977 and 6978 SAFE, 7119 and the final maker COMPLETE, 7132 INCOMPLETE, 6943's last line a table row. The READMEs' rows agree with my measure of each carried form: 6943 39,898 bytes, `16244440e05c3f16`, with the hand's `298bca4bd9831088`; 6977 30,515, `592d22e44faa30a3`; 6978 35,555, `5c6ff7a957d54408`; 7119 32,261, `0030ef4991b57da4`; 7132 26,101, `9ad5f5afdf00a997`; the final maker 29,779, `0881a161c23b2261`.
- **The advisories' counts** (land-msg.txt:49). Quoted rows: 6977 5 and 6978 4, so 9. Id-only rows: 13 (6817 1, 6818 2, 6819 3, 6829 1, 6830 1, 6831 3, 6970 2). 22 rows, covering 40 ids (`evidence/coverage.txt`). Each of the 9 quoted headings stands verbatim in its door's save (`evidence/quoted-headings.txt`).
- **The wrapped banner** equals the banner with its `> ` prefixes removed: whitespace stripped, 4,877 characters against 4,797, the difference being the 80 prefix marks. `land-msg.txt` and `dry/land-msg.txt`: `cmp` 0.
- **Glosses of who did what.** The manifest's header (man:17-21, 30-32, 38-39) against `git diff-tree` and W: each prep commit changes that file alone, the first adding it; "each earlier prep's report is a row" holds for 7119 and 7132; `W/7190/FINAL.md`, `W/6951`, `W/6960` and `W/6966` hold no report, and the briefs of 6960, 6966 and 6970 name the retirements. man:44-46: REC's `journeys` folder holds 11 `-J4-` names, 5 DOOR and 6 M, none matching the glob, about branch `claude/j4-route-override-4946` and doors in the 49xx range.
- **Bytes labelled bytes.** Each byte figure says bytes or sits under a bytes column in the READMEs.

## 4. The manifest's typed fields and rows (mandate 4)

- **The basis: `unattended`, with its gloss.** My reading: it holds. `tools/landing/manifest.py:123` requires a founder basis to name a date, a ruling, a cite and a statement, and `HEADING` admits only a numbered ruling's heading; the directives this unit was built under are lettered; no sealed path moves. 7194 reads it as root's accepted form, and J2 landed with the same gloss (`git log -1 8d58c293a`, its Landing-Basis line). `rulings = "64 241"`: each `[[basis.cites]]` opens its ruling on main (section 3). `checker_moves` says none moves, and the diff moves no checker.
- **Every disposition row** (`scripts/coverage.py`, 7184's re-pointed): nine doors each `missing [] extra []`; `ids in reports 40 ids in rows 40 rows 22`. I read each row against its door's Advisory text:
  - The "read at an earlier head" rows (6818 A1-A5, 6819 A3-A5, 6830 A1-A3, 6831 A3-A5): the module moved after each of those heads (section 1), 6977's and 6978's headings each say whole unit at full scope, and each row claims no cure.
  - The "left with the hand" rows: 6818 A6 (this unit changes no ledger row), 6819 A1 and 6831 A1 (each door's cure is an assertion in the seams class), 6819 A2 and 6831 A2 (the hosted shards), 6970 A3 (AC-16's re-run; `git diff --quiet` on `worker.py` B..main prints 0, so AC-16 has not landed), 6977 A2-A4 and 6978 A1-A2 (each door's own finding as the row states it; man:121 and M:55-57 state 6978 A2's limit).
  - The "noted" rows: 6817 A1-A6 and 6829 A1-A2 and 6970 A1, A2, A4 are measurement or context. 6817 A1 leaves a question to the doors, and 6830 A2 took it up. 6977 A1, 6978 A3 and 6978 A4 are as stated.
  - **One "noted" row carries something a report left owed: 6977 A5.** Every advisory it lists has its row, and the ledger disagreement it lists is 6818 A6's. It also lists round 2's F1, which is no advisory of any door and has no row; 6943's report says it stays root's to route. See A3.
- **Lane and not_carried against the population.** `W/STREAMS/L/LEDGER.md` registers 7119, 7132, 7190, 7194, 7201 and me for this unit by name, and 7160 across five units; the earlier rounds stand in `W/STREAMS/P/LEDGER.md`. A sweep of every brief from 6700 to 7206 for the unit's names, branches and module (`evidence/sweep.txt`) finds 22 folders: 6805, 6817, 6818, 6819, 6824, 6829, 6830, 6831, 6943, 6970, 6977, 6978, 7119, 7132, 7194 (15 with a report and a row); 6951, 6960, 6966, 7190 (no FINAL.md, the header's sentence at man:38-39); 7160 and 7201 (a report and no row, A1); 7205 (another unit's, naming this one in a list). Outside that range only 6468 (a plan naming a branch) and this brief match. `evidence/saves.txt`: `glob matches 13 lane 5 held 9 final M-J4-prep-r3-7194-report.md`; `glob - rows []`; `rows - glob ['M-J4-prep-r2-7132-report.md']`; `final in glob False`.
- **Each held reason, against the bytes** (`evidence/reasons.txt`; `evidence/screens.txt` raw; `evidence/screens-held-carried.txt` carried; the same NEW counts in both). Ruling 241 NEW by save: 6805 3, 6817 1, 6818 0, 6819 0, 6824 1, 6829 1, 6830 0, 6831 3, 6970 0. Guard in carried form, line by line: 6819 phone at line 5; 6824 phone at lines 340 and 345; 6829 phone at lines 101 and 106; 6830 phone at lines 168 and 170; 6831 phone at line 176; each such line holds a long decimal (shape `9.` or `99.` then ten digits, masked). 6970: three digest-claim lines (36-38). Leading-tilde lines, each naming the one folder `Work`: 6818 3, 6829 3, 6830 6, 6970 5; none in any other save. Each reason's count and class equals those; 6805, 6817 and 6818 pass the guard and their reasons name no guard. The two REFUSED reports are held for their bytes, as man:36 says: 6818 for its tildes, 6819 for its decimal.

## 5. What the unit says it does not do (mandate 5)

- `exchange/CAPABILITY_LEDGER.md` is unchanged from B to main (`git diff --quiet` exit 0). The texts say the landing moves no row, and the banner's THE NUMBERS and WHAT DOES NOT CHANGE repeat it.
- The title's clause is what M's one test asserts: a report filed after `docker restart` returned and a fresh connection answered (M:217-227), carried to GREEN by the same process (M:231-286). No text says the failure path is closed, cured or complete.
- `what_it_is`, sentence by sentence, has an instrument in M: the production entry M:185-192; A folded and anchored M:204-212; the class's own container M:217-221; B through the route M:226-227; the operator's read and the same process M:231-259; the CLI with the CA and head pinned and both received events M:261-286.
- `what_it_does_not_do`, each bullet against M's WHAT THIS CANNOT DO: no model (M:46-51), the race (M:52-54), later beats (M:55-57), two deaths (M:58-60), no real API process (M:61-65), no ledger row and no admission (M:66-69); the bound's constant at M:171, and M's other two bounds (M:194, M:196) hold the first two beats and not the reconnect. 6977's A1 and 6978's A3 (anchoring read as leaf coverage before the last leg) stand in their rows, and no text says otherwise. 6978's probes H10-H12 were written and not run, as it says: see Could not verify.

## 6. The saves (mandate 6)

`scripts/saves.py` (7184's, re-pointed) with main's `carry.report`, `carried_bytes` and `guard`, every message withheld (`evidence/saves.txt`, and `evidence/saves-7132.txt` for the one row the glob does not reach):
- All 15 saves read `head-form True blank True body==FINAL True` against W's FINAL.md.
- The 5 lane rows read `pin True`, and each typed `last` equals its save's last line. The final maker's sha256 `0881a161c23b22614f96c2a18f35ac5b1a72a71987374fa939c81c09d249dccf` equals DRY-STAMP.json's.
- The glob and the rows: every name the glob matches has a row, every row has a save, and the glob reaches 13 of the 15 (A2).
- Carried forms: `guard passes` for all 5 lane saves and the final maker.

## 7. Ruling 241 (mandate 7)

`r241_6509.py`, sha256 `52c7294d196ffd55…` by `shasum`, copied and run unchanged over `<S>/dryclone` (`scripts/screens.sh`, `evidence/screens.txt`). Counts and classes only; I printed no span.
- **Range mode,** `--frm 7d9185ace…` to T: `FAILING HITS: 21 | by class: {'BRANCH-MESSAGE': 2, 'PRIOR': 19} | T1 2 T2 19 | messages 7`; corpus 18 rulings blobs and 21 founder files. **No NEW row.** The two BRANCH-MESSAGE rows sit in `5bb7ca7cd` line 7 and `c62808521` line 6, the same two 6970 reads as PRIOR underneath; branch messages do not enter main's commit, and origin holds them.
- **`--textfile`,** each exit 0, no NEW:

| file | hits |
|---|---|
| land-msg.txt, dry/land-msg.txt | PRIOR 8 each |
| banner.txt | PRIOR 3 |
| banner-wrapped.txt, the joined wrapped banner | PRIOR 2 each |
| log-entry.txt, DRY-STAMP.json | 0 |
| README-doors.md, README-makers.md, README-records-1-doors.md, README-records-1-makers.md | PRIOR 1 each |
| j4-interrupted.toml | PRIOR 12 |

- **The saves, in the form that would land** (`evidence/screens-carried.txt`): 6943 PRIOR 2, 6977 0, 6978 PRIOR 5, 7119 PRIOR 9, 7132 PRIOR 5, the final maker PRIOR 3. NEW 0 on all six.
- **One raw row, explained by measure.** 6943's save as the hand holds it reads `NEW 2` raw, both at its line 7, each of length 25, `M files containing it 0`, corpus `FOUNDER-RULINGS-A47-2026-11-03.md`. That line names the home folder twice, the founder file names it on one line (`evidence/carried-forms.txt`), and masking only those two reads `PRIOR 2`, NEW 0. So the two rows are that folder's path, which the engine masks in what it carries, and not a founder's words. See A4.

## 8. Person data and private references (mandate 8)

`scripts/priv.py` (7184's, re-pointed), main's `carry.guard` over 33 items: the ten texts, the manifest, the 15 raw saves and the 7 messages (`evidence/priv.txt`). Its refusals are 8 raw saves (6819, 6831, 6830, 6829, 6970, 6805, 6824, 6943), and none of the texts, the manifest or the messages; of those, 6943 is the one in the lane, and its carried form passes (section 6). Pattern totals over the 33: `email total 0` beyond the trailer and example domains, `phone10 total 0`, `placeholder total 0`. `scripts/privref.py` (`evidence/privref.txt`) over the ten texts, the manifest and M: no private reference and no walled name. In the six carried forms, E2-P's kinds are absent; see A4 for the wider pattern. M holds no address or number literal; its reports are the fictional Restart Hall, and the borrowed reporter is at `example.edu`. No member-facing word is added: M's strings are test inputs to routes.

## 9. KEEP-BRANCH (mandate 9)

- `git ls-remote` (`evidence/ls-remote-j4.txt`): `claude/j4-interrupted-6805` at `0f9187b13…`, `claude/j4-interrupted-6824` at `c62808521…`, `claude/j4-r241-6943` at `52fda7eaf…`, `claude/j4-prep-7194` at `945413d6e…`. All seven unit commits are ancestors of `claude/j4-prep-7194`, so `ba080450f` and `a154d2e6f` travel with it.
- `scripts/hexids.py` (7184's, re-pointed; `evidence/hexids.txt`) places every hex id that resolves to a commit in my clone across the ten texts, the manifest, M, the five lane saves and the final maker's: `resolving 29`. The ids in the generated texts are T, D (6977's and 6978's quoted openings), B and `8d58c293a`: the first two on the unit's origin branches, the last two on main.
- No text says a unit commit is on main. Each text names T as the branch's head and the merge's argument, and main only as the base.
- **For root, names in carried reports that origin does not hold** (`evidence/branches.txt`, `evidence/hexrest.txt`), each stated as local by its own report: branches `claude/j4-prep-7119`, `claude/j4-prep-7132`, `claude/j4-prep-7190`; commit `428edea7c` (7119's slip 1, amended before any push; it resolves in my clone only through borrowed objects), `1e1c19cd1` (7194, 7190's commit in its clone), stand-in mains `73ee29e9c` and `4b2f7f7c3`, and the local merges 7194 names. See A7.

## 10. Earlier doors' classes, swept here

- A hand sentence about main, true at the base and false on a moved main (7123's B1, 7156's B1): none in the manifest; none in M (section 0).
- A file:line cite a move has falsified (7156's B2): M and the manifest hold none; the texts' ten cites open on main.
- A cite outside the law list (7083's B1): 0.
- A row's clause a later commit falsifies (7134's B1): the 22 rows name no commit; "this prep changes no byte of the module" is true of all three prep commits, and M's blob is one.
- A universal that one case falsifies (7097's B1, 7162's B1): M's three are its two sentences on human and machine acts (M:31-34) and the worker's closed environment (M:24, M:186-192). Each holds when I read the code, and no text claims more reach than those.
- A cure that breaks a neighbour: 7194's cure moved three comments and three fields. I read the header whole; each sentence holds (section 3).

## 11. Slips, disclosed

1. **The errors ledger came after my first commands.** I read the handoff's section 8 and the curated index's rows, cut to 175 characters, after my first command chains. The zsh slip below is its class.
2. **A bare `=====` under zsh** ended one read-out command at `not found`; I re-ran it without.
3. **The test-agent ceiling.** My first start would have run at a count of 13, so I added a ceiling test to the driver before it started; that is the driver's one change beyond re-pointing.
4. **One read beyond the brief's list:** `gh pr list` for the last three merged pull requests' check times (`evidence/ci-recent-walls.txt`), to give A6 a scale. Read only; no CI run.
5. **One capture masked after the run.** The module's capture held one line with the home path; I replaced it by `sed` with `<HOME>` and changed nothing else.
6. **What I printed to my terminal to judge:** M, the manifest, the texts, the Advisory and BLOCKING sections of the 9 door saves, sections of 7119, 7132, 7160 and 6943's reports, the two ledger rows (cut), code of `merge.py`, `facts.py`, `merged.py` and `statespec_shards.py`, and the first sixteen characters of each cited ruling line. `router.py:63` I printed only as a mask with every letter and digit replaced. A directory listing of REC printed its sub-folder names, and I opened none of them outside `journeys`, whose heading lines I read for four files. My clones check out whole trees, walled names included; I opened none, and my searches named files.
7. **Two screens beyond the brief's list:** the carried forms of the lane and held saves, which section 7's raw row and section 4's reasons needed.

## 12. The clock at finish

Read at the finish: `2026-11-04T21:57:02Z | refs/heads/claude/j4-prep-7194 at 945413d6e; refs/heads/main at 8d58c293a; | oracle 0 | marker absent | my containers 0 | dryclone porcelain 0 | merged porcelain 0 | load averages: 129.09 180.39 250.74`. Main did not move in my window, so the base above stands. A landing that moves main past 8d58c293a owes a re-dry and a re-read of these findings against it. GATE-ACTIVE was absent at each check, so I recorded no gate wait; the ceiling wait is in section 2.

## 13. This report, screened

I screened this file in its saved form (the save header line, a blank line, then these bytes) with `scripts/selfscreen.sh`: the instrument in `--textfile` mode, main's `carry.guard` under this report's save name, and counts of the home path, the account name, the users folder, leading tildes and temp folders (`evidence/self-screen.txt`). My first draft read `NEW` 2, a run in each of two sentences of my own (section 7's raw row and section 10's universal row). I located them by line alone and re-worded both. The final form reads `FAILING HITS: 7 | by class: {'PRIOR': 7}`, no NEW; `guard passes`; every count 0.

## BLOCKING

**None.**

## Advisory

- **A1. Two reports on the unit stand in no row: 7201 (precheck of T, SAFE) and 7160 (investigator across five units).**
  - No text is false for it: each count says "the hand saved and this manifest names", and REC holds neither under this unit's names. J3's manifest at `claude/j3s-cure-7163` carries 7160 as `INV-J3-STALE-sweep-7160.md`.
  - 7201 cannot be named by T's manifest without a new commit, since it read T. If root saves it under a name the glob matches before `run`, `check` refuses for want of a row. So its record belongs to a later act, or to a re-cut and a re-dry; root's choice.
- **A2. The glob reaches 13 of the 15 saves.**
  - The rows name all 15, and every row has its save. man:7-8 says the final maker's name need not match; 7132's lane row is the second outside it, which man:30-32 explains by name and man:7-8 does not. No sentence is false. A further `M-J4-prep-…` save would escape the glob's check, as 7194's For root item 6 says.
- **A3. The 6977 A5 row is "noted" and leaves round 2's F1 unnamed.**
  - F1 (6824's report, confirmed by 6830 and 6943): main's `packages/spine/tests/test_journey_4_maintainer_recovers.py:46-47` carries the J-4 quotation that door 6818's B1 refused in this module; the ledger holds that phrase 0 times by those reports' measure. The row's clause on advisories is true, F1 being no advisory. The module is byte-unchanged since B, and a bound stranger source.
- **A4. Two readings of the lane's "no private reference" and "clean" (man:34-35), both honest; I read the sentence as the carried form under E2-P.**
  - Carried, the screen reads NEW 0 and E2-P's kinds are absent, so the sentence holds. Raw, 6943 reads NEW 2, the home path (section 7): 7119's table gives NEW 0, and I did not establish which form its row read.
  - Under the wider pattern 7201's script uses (any path into the campaign or worktrees folders), the carried forms hold lines: 6943 lines 9, 22, 46, 258, 259, 267 and 296, 6977 lines 15 and 160, folder names behind `<HOME>` or words in a form-rule list, no person data. 6943:42 names a founder-file glob, a name alone. 7201 ran that pattern over 7132's and the final maker's saves only.
- **A5. "3 carried door reports read it" counts 6977 and 6978, which read D, and the signing door, which reads the package.**
  - D holds no manifest. The texts quote each opening, which names D, so a reader is told. That is the engine's form, as in 7184's A4.
- **A6. The shard deal, for root's eye on the pull request's CI.**
  - By test-file bytes, shard 2 becomes the largest (section 2), taking `test_landing_engine` and `test_verification` from shard 1. That says nothing certain about walls. The scale, as job walls of the last three merged pull requests (`gh pr list … statusCheckRollup`, seconds, shards 1 to 6): #362 1022, 1252, 1653, 995, 710, 963; #361 1068, 545, 1653, 1020, 1000, 1299; #360 539, 676, 1642, 1290, 1141, 1462. The cap the workflow's comment names is 1800 s (`ai-code-gates.yml:22`), and it is the suite's cap where these are the jobs'. Shard 3 stands nearest it, and it takes one module net. I predict no wall. The deal is over this main, without J3's module (#363 open).
- **A7. KEEP-BRANCH, for root.**
  - After the squash, `claude/j4-interrupted-6805`, `claude/j4-interrupted-6824`, `claude/j4-r241-6943` and `claude/j4-prep-7194` hold the commits the carried texts name; deleting one loses a reader's way to them. The names in section 9 origin does not hold are each stated as local where they stand, so no text is false; a reader cannot retrieve them.
- **A8. The final maker's report numbers one comment's lines one too high.**
  - It says `19-22`; the hunk is `-18,4 +18,4`, as 7201's A1 found. A carried report is saved bytes labelled a claim, so I do not read this as a falsehood of the landing's texts. No other number of it that I checked is off.
- **A9. Both REFUSED door reports are held, for small causes (6818 three tilde lines, 6819 one decimal).**
  - 7119's For root item 4 said a withheld-span save needed an engine main did not hold; `b6fc1b0a2`, on this main, is that engine. The texts are true as they stand: they name both as ending REFUSED and quote neither. Whether to carry them later by that route is root's.
- **A10. The date in the texts is the host's local date, 2026-11-05 (7201's A3).**
  - `run` refuses when the date moves, so a landing past 18:30Z on 11-05 owes a re-dry, and another PACKAGE line.
- **A11. Product and record observations with no owner I could establish** (`grep` of `W/STREAMS/DECISIONS.md` and `PENDING.md`, the words named; I looked no further):
  - **`packages/spine/understand/router.py:63`:** a code comment on main that 6978's FINDING FOR ROOT classes as key metadata, a provider-key identifier and last four characters. Class and place only. `grep -c router.py` over DECISIONS prints 0. It predates this unit. **Root should give this one an owner first.**
  - **Ledger J-4 `:225` against G-J4-d `:330`:** the first says a database restart under a standing worker is not recovered, the second records the cure as built (6818 A6, 7119 item 7). The module lands beside both and moves neither.
  - **The J-4 quotation in the lender** (A3).
  - **No witness pins the reconnect delay to a number** (6819 A1, 6831 A1; man:124 states it). The cure each door names is in `test_worker_seams`.
  - **The integrity suite does not see borrowed helpers** (6819 A4, 6831 A5). M borrows and builds its own database, so it is harmless here; a later borrower would escape that rule.
  - **Owned, for completeness:** AC-16's re-run of M (6970 A3), stream L's by that door's words; `claude/ac16-shield-5007` is on origin and has not landed.

## Could not verify

- M on Linux Python 3.12 over this main: I ran macOS Python 3.14 only. 7201 reports macOS 3.12.14 green; CI judges Linux.
- The whole suite, `test_suite_integrity`, `test_landing_engine`, `test_archmap`, `test_pii` and `test_fictional_register` on this merged tree: not run, the brief does not name them. 7194 and 7201 report the last four green on this tree id; `test_suite_integrity` over this main is not established by what I read.
- M's sabotages S1 and S2 over this main: I re-ran none. `worker.py` is unmoved since B. When they were measured is not established.
- M against a mind actually handed over, and M:251 alone against a worker that exits right after reconnecting: 6978's H10-H12 were not run, by anyone I read.
- M's steadiness: one green run under load says nothing of a gate's. The cause of 7194's red stays not established.
- Any shard's wall on this deal.
- Root's `run`, `gate` and `records`, CI's verdict, the placeholders this report fills, and the texts' sentence that the oracle's verdict stands in the gate's capture and in CI, which speaks of events after me.
- The two refusal clauses of the merge note: read, not provoked.
- Why 7119's table reads 6943 NEW 0 where the raw screen reads 2 today (A4).
- That each held report's NEW row is a true quotation: I printed no span.

SAFE
