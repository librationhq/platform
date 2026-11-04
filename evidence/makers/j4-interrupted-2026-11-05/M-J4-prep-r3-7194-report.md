*Saved verbatim from the report of maker 7194 on J4-INTERRUPTED; nothing below this line is added or removed.*

#7194 — MAKER, the finishing round of J4's landing prep (id `J4-INTERRUPTED`): one manifest-only commit on `a154d2e6f`, `claude/j4-prep-7194` at `945413d6ee3142730097d3d6b7dd3759d2323f32`

**The result.** test_landing_engine, the one item 7132 owed, is green on my head merged over main `8d58c293aef9b1041783ec15ff0bfb449e4902cf`: `Ran 125 tests in 2333.935s`, `OK`. The sweep found 0 false sentences in the module, so the module is unchanged, at blob `20706c488`. It found 4 false or newly false sentences in the manifest's header and fields, all cured in the one commit. `check` and `dry` pass under main's engine on both dries.

**Three things a reader must not miss.**
1. **The unit's module was red once, then green.** Its first run ended `Ran 0 tests in 294.475s`, `FAILED (errors=1)`: a 120-second subprocess limit expired on one migration's `psql` inside `db_util.start_db()`, under load averages near 400. The re-run on the same main and head ended `Ran 1 test in 346.463s`, `OK`. The cause of the timeout is not established (section 3).
2. **I did not stop the dead unit's driver.** The permission system refused my `kill`. Root stopped it later, on the founder's word (section 1).
3. **Nothing is pushed.** No CI verdict exists for this head, and no 3.12 run was made.

Worker 7194 (Opus 5.5), stream L, under root 6319. The brief's sha256 matched before I read it. STARTED records `2026-11-04T16:37:59.847543+00:00`, so the mandatory stop was 21:37:59Z, before any extension for gate waits. Every time is UTC, from the system clock.

Notation. `W` is the campaign folder. `<H>` is the hand's checkout, read only. `<F>` is my folder: `<F>/clone` (a fresh clone of origin, no borrowed objects, whose refs hold the branch), `<F>/prep` (my worktree), `<F>/origin-i.git`, `<F>/origin-ii.git` (stand-ins), `<F>/dry-i`, `<F>/dry-ii`. `<S>` is `<F>/s`. `scripts/…`, `evidence/…`, `msgs/…` and `saves/…` are relative to `W/7194`.

## Built on

- `git ls-remote https://github.com/librationhq/platform.git refs/heads/main` printed `8d58c293aef9b1041783ec15ff0bfb449e4902cf` at each read: 16:39Z, at each module's start, and at 17:55Z. The finish reading is in COMPLETION.json.
- The fetched ref read `a154d2e6fe1f85545e64abe49a6bfa70496fe0da`. `merge-base` with main read `7d9185acef112b0da5b3123350f9de6e9428066c`.
- `git rev-list --parents 7d9185ace..a154d2e6f` printed the six commits the brief names, in the brief's chain. `git merge-base --is-ancestor 5bb7ca7cd origin/main` returned 1, so that commit is not on main. `git for-each-ref --contains` over each of the six (`evidence/stack-contains.txt`) names J4's own branches alone: `claude/j4-interrupted-6805`, `-6824`, `claude/j4-r241-6943` on origin, and the two local prep branches. No other unlanded head is among them.

## The commit

| commit | tree | parent | message |
|---|---|---|---|
| `945413d6ee3142730097d3d6b7dd3759d2323f32` | `d85a7c8a7416d40fa53a27baadcbde303ec76859` | `a154d2e6f` | `msgs/m1.txt` (raw body `cmp`: `msgcmp=0`) |

- `git diff --stat HEAD~1 HEAD`: `tools/landing/manifests/j4-interrupted.toml | 20 +++++++++++---------` and `1 file changed, 11 insertions(+), 9 deletions(-)`.
- **Branch sha pushed:** none to origin, as the brief orders. Pushed to my two local stand-ins only.
- The message ends with the brief's two lines. This session's harness names no session line of its own, so none stands above them.

## Files changed

| path | over `a154d2e6f` | lines | bytes | sha256 (16) | blob |
|---|---|---|---|---|---|
| `tools/landing/manifests/j4-interrupted.toml` | +11 −9 | 264 | 16,163 | `3f600eb4bc2fbff5` | `0b504563f977f7c9760e0e0032ab7903fa644cd7` |

**Doored bytes at my head:**
- `git diff --name-only 52fda7eaf HEAD`: `tools/landing/manifests/j4-interrupted.toml` alone.
- `HEAD:ARCHITECTURE_MAP.md`: `7bf29c68d651f6a6ab5c9477b4266d30b1e996d0`.
- The module: `20706c4889801735a633d6ba40707e807fc5baa4`. No text cure was needed, so the AST proof and its sabotage are not owed and were not run.

## 1. Taken from 7190, and the orphan

**The orphan: found, refused, stopped by others.**
- `ps -o pid,ppid,pgid,command -p 17696` at 16:39:19Z printed PID 17696, parent 1, running `bash W/7190/scripts/tests_7190.sh`. So the brief's condition held.
- My one `kill -TERM 17696`, in a command guarded by that same check, was refused by the harness's auto-mode classifier as interfering with a workload. That whole command did not run. I did not retry the stop or try another route.
- The last `pid N` row of 7190's `tests-log.txt` names 17744. `ps -p 17744` printed no process, so there was nothing to stop there. Containers named `-pg-7190`: count `0`.
- I reported the refusal to root at about 16:42Z and said the decision was not mine.
- At 16:54Z, `ps -p 17696` printed no process. The orphan's log stops at `16:46:36Z wait: gate-active yes oracle 1`, so it never began a module after my reading. `W/STREAMS/DECISIONS.md`'s entry stamped 22:18 IST records that root stopped the orphan drivers of the dead units at the founder's word, PID 17696 among them. Nothing that driver printed is used here.

**Taken, each one read before it ran:**

| mine | source | `diff` lines against that source | how verified |
|---|---|---|---|
| `merged_7194.sh` | 7190's `merged_7190.sh` | 8 | run; merged tree's parents, `archmap` and porcelain below |
| `standin_7194.sh` | 7190's `standin_7190.sh` | 22 at copy, then the third stand-in cut | run; each stand-in's main printed |
| `w2_7194.sh` | 7190's `w2_7190.sh` | 14 | run; its CHECK and PACKAGE lines |
| `witness_7194.py` | 7190's `witness_7190.py` | 2 | run; digests agree with 7132's for the unchanged merge note |
| `b1_7194.py` | 7190's `b1_7190.py` | 4 | run |
| `coverage_7194.py` | 7190's `coverage_7190.py` | 2 | run; same counts as 7132's |
| `guard_7194.py` | 7190's `guard_7190.py` | 4 | run; 7119's row agrees with 7132's table |
| `priv_7194.py` | 7190's `priv_7190.py` | 2 | run |
| `texts_7194.py` | 7190's `texts_7190.py` | 6 | run |
| `screens_7194.sh` | 7190's `screens_7190.sh` | 14 | run |
| `e2p_7194.py` | 7190's `e2p_7190.py` | 2 | run |
| `completion_7194.py` | 7190's `completion_7190.py` | 16 at copy, then the third stand-in cut | run |
| `finalize_7194.sh` | the shape of 7190's `finalize_7190.sh`, rewritten with a TAG argument | not a copy | run |
| `tests_7194.sh` | the shape of 7190's `tests_7190.sh`, with the rebuild over a moved main, a main-alone control mode and an 8-hour self-ending ceiling added | not a copy | run |
| `edit_7194.py` | the shape of 7190's `edit_7190.py`, with one more replacement | not a copy | run; each replacement asserted to match once |
| `r241_lead.py` | `W/STREAMS/tools/r241_lead.py` | line 9 alone (`evidence/lead-diff.txt`) | run in `<S>/tmp` |
| `cites_7160copy.py`, `words_7160copy.py`, `mancites_7160copy.py` | 7160's `s/` folder | `cmp` 0 each; sha256 16 hex `c0fc68a2c5b34476`, `8e93521891a6b8de`, `733b215104638bd5`, as 7160 reports | run |

The draft wording of 7190's commit: its two re-worded comments are the base of mine, with the changes listed in section 2.

**Looked at and refused:**
- 7190's commit `1e1c19cd1`, its branch and its worktree: I built on none of them. I read one blob from its clone, for the witness in section 2.
- 7190's message: not used. It carries a session line and says "third prep", which is no longer exact.
- 7190's stub save, its `evidence/` and its `*_7160copy.py`: not carried. I took the 7160 instruments from 7160's folder. Every number here comes from a run of mine on my head.

## 2. The manifest commit

**Each change (line numbers at my head), red then green.** `evidence/sentence-counts.txt`:

    a154d2e6f commits-over-doored 2 'Two prep' 1 'The two prep makers' 1 'ended before it wrote' 0
    HEAD commits-over-doored 3 'Two prep' 0 'The two prep makers' 0 'ended before it wrote' 1

The engine's red, `evidence/red-old-manifest.txt`, is `check` with 7132's manifest and `--tip` my head: `REFUSE: --tip 945413d6e is not the head of claude/j4-prep-7132 on origin (no such branch)`. The green is the CHECK lines in section 4.

- **19-22, the final maker's comment.** "Two prep commits … one adds this file and one re-words it" is false with a third commit. It now holds for any number. 7190's draft said "each later one re-words it"; mine says "edits it", because my commit also moves rows.
- **30-32, the save names.** "The two prep makers' saves" is false. 7190's draft said "N counts the preps". That would be false too, since four makers took prep work and mine is numbered 3, so mine says "N counts the preps that wrote a report".
- **39, the workers with no report.** A sweep result 7190's draft did not have. The sentence listed such workers as the three prechecks. 7190 was registered on this unit and wrote no report, so the list was short by one. It now adds "one landing-prep maker that ended before it wrote a report". `W/STREAMS/DECISIONS.md` names no other such worker on this unit by my grep; I did not count registrations across W.
- **54 `[unit].branch`, 92 `final_maker`:** my branch and save.
- **98, the new lane row:** 7132's save at its pin. I re-hashed it: 26,101 bytes, `9ad5f5afdf00a997557094cd0299201fb6b2b1264e5093fb5c9a6649416d1864`. It passes all three of the lane's tests: the screen in file mode (`FAILING HITS: 5 | by class: {'PRIOR': 5}`, NEW 0), private-reference lines 0, and the guard in carried form (`carried-bytes 26101 last 'INCOMPLETE' | guard passes`). Its INCOMPLETE status was no reason to keep it back.

**The witness against 7190's commit** (`evidence/diff-vs-7190.txt`, `diff -U0` of its manifest and mine, five hunks):

| hunk at mine | kind |
|---|---|
| 19 | sweep result: "edits it" for "re-words it" |
| 31-32 | 7190→7194 substitution, and a sweep result: "the preps that wrote a report" |
| 39 | sweep result: the fourth worker with no report |
| 54 | 7190→7194 substitution |
| 92 | 7190→7194 substitution |

**Decisions' coverage,** `scripts/coverage_7194.py`, `evidence/decisions-coverage.txt`: `reports 9; ids in the reports 40; ids in the rows 40; rows 22`, `missing []`, `extra []`, `duplicates []`. The 22 rows are untouched. None names a report my commit moves.

**The revert field:** `tomllib` over `tools/landing/manifests/j2-unavailable.toml` at main and mine prints `revert equal j2 j4: True`. Left as it stands.

## 3. Tests

On `<S>/merged`, a local merge of my head over main, never pushed (`evidence/merged-tree-8d58c293a.txt`): `conflict hunks in the map: 1`, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `archmap exit=0`, `porcelain 0`. One module at a time on macOS Python 3.14.3 with SPINE_TEST_WORKER=7194. Each row ran over main `8d58c293a`, the gate marker absent and the oracle count 0 at its start.

    17:30:10Z mac314-test_landing_engine: Python 3.14.3 Ran 125 tests in 2333.935s OK  skip-lines 0 exit=0
    17:35:22Z mac314-test_journey_4_failure_interrupted_sessions: Python 3.14.3 Ran 0 tests in 294.475s FAILED (errors=1)  skip-lines 0 exit=1
    17:38:05Z mac314-test_fictional_register: Python 3.14.3 Ran 13 tests in 152.396s OK  skip-lines 0 exit=0
    17:39:29Z mac314-test_archmap: Python 3.14.3 Ran 13 tests in 74.418s OK  skip-lines 0 exit=0
    17:48:11Z mac314-test_journey_4_failure_interrupted_sessions (re-run): Python 3.14.3 Ran 1 test in 346.463s OK  skip-lines 0 exit=0

**The red.** `evidence/run1-red-journey-module.txt`: `ERROR: setUpClass`, then `subprocess.TimeoutExpired` from `db_util.start_db()`, whose `_run` gives each migration's `docker exec … psql` 120 seconds. No test body ran. No byte of the head or of main changed between the two runs.

**The control.** The brief's control is the same test on main alone, and this module does not exist on main. So the nearest control I could run is a class on main that uses the same fixture: `test_worker_seams.StandingWorkerReconnects` on `<F>/clone` at `8d58c293a`, unmerged: `17:55:26Z … Ran 5 tests in 393.218s OK  skip-lines 0 exit=0`. That class has its own five tests, so the control shows only that the fixture can come up on main; it did not reproduce the timeout, and it cannot separate main from the merge.

**Cause: not established.** `uptime` read load averages of 408.85, 409.81 and 383.54 at about 17:40Z, after the red; the second run began at 17:42:14Z. The test-agent count was 9 at the red's start and 12 at the re-run's. Those readings fit a timeout under load and do not show one. The manifest's bytes cannot reach that fixture, which is the one thing I can say about my own commit.

**Which tree.** The re-run rebuilt `<S>/merged`, so the first three greens ran on merge commit `bbea551014c31b07f59f6c7ee0335f8a60a84884` and the re-run on `4f1e71ba9866bf49fee64c3d61f006df8fb8c86c`. Both have the parents main `8d58c293a` and my head. I did not compare their trees before the rebuild removed the first, so "the same tree" is not measured; the same script and the same two parents built each.

**The gate wait.** `2026-11-04T16:44:20Z WAIT-START gate-active yes oracle 1` to `2026-11-04T16:48:21Z WAIT-END … seconds 241`. One wait, total 241 s, so my deadline moves by that. The marker did not come up during any module. My containers at the end: `my containers after: []`.

**A moved main.** Main did not move between the first module's start and my last reading in this report. If it moved after that, COMPLETION.json's lines name the main, and the brief's rule on changed paths applies at root's dry.

**CI's Linux 3.12: not established.** Not required this round, and not run.

## 4. The two dries under main's engine

`scripts/standin_7194.sh` builds them and `scripts/w2_7194.sh` runs them, with the committed manifest, each stand-in clone's own `tools/landing` on PYTHONPATH and one stand-in hand of 15 saves: W/7119's 13, 7132's and mine. (i) is main `8d58c293a`. (ii) is `4b2f7f7c30625dd9fc24871ebfc9b8e4ce85295d`, one commit on it: `1 file changed, 6 insertions(+)`, a fictional register entry and its landing note. These lines are from the rehearsal with a provisional save of 186 bytes. The lines with this report's real save are in COMPLETION.json, because a report cannot hold the digest of its own saved form.

- `t1 check exit=0: CHECK: every pre-merge refusal passed for J4-INTERRUPTED on main at 8d58c293a; register entry 44 is next; nothing written`
- `t1 dry exit=0: PACKAGE b629bd427a8d1017 — the texts are in <S>/w2/w2-t1-out; the signing door's report must quote this line.`
- `t2 check exit=0: CHECK: every pre-merge refusal passed for J4-INTERRUPTED on main at 4b2f7f7c3; register entry 45 is next; nothing written`
- `t2 dry exit=0: PACKAGE b149c4706e82843e — the texts are in <S>/w2/w2-t2-out; the signing door's report must quote this line.`

**The hand's words compared** (`evidence/witness-t.txt`, the wrapped banner with its prefixes stripped and its lines joined):
- `land-msg.txt: i 69030225c0624e96 ii 69030225c0624e96 i==ii True ==merge_note True chars 675`, and the same digest, `True`, `True`, 675 for `dry/land-msg.txt`, `banner.txt` and `banner-wrapped.txt (joined)`.
- `merge paragraph byte-identical in all four and equal to the manifest: True`
- `refused clauses or an entry number in the merge paragraph: []`
- `hand fields 39; not found whole in land-msg i [] ii []`: the six substance fields, 22 decision rows, nine not_carried reasons, the title and the gloss.

**Every generated difference:**

| text | (i) | (ii) |
|---|---|---|
| `land-msg.txt` and its dry copy, one word | `8d58c293a.` | `4b2f7f7c3.` |
| `check`'s line | entry 44 and `8d58c293a` | entry 45 and `4b2f7f7c3` |
| `DRY-STAMP.json`, three words | base, package, the digest of `land-msg.txt` | their values on (ii) |

`banner.txt`, `banner-wrapped.txt`, `log-entry.txt` and the four READMEs are `equal`.

**The clauses, true on both:** `On this base 2 branch-side files land at the tip's blob` and `1 row(s) the unit added kept` stand in both messages. `evidence/merge-tree.txt` prints `merge-tree exit=1` with `ARCHITECTURE_MAP.md` alone on each main. `git diff --name-status` base to head prints `M` for the map and `A` for the module and the manifest, with no register path. The two refusal clauses are `regenerate_map`'s `lost` test and `merge`'s `must`/`may` test in `tools/landing/merge.py`, read on main and not provoked.

**Door 7083's B1 measure, on each dry** (`evidence/b1-t1.txt`, `evidence/b1-t2.txt`): `own-words rulings-file cites 28, outside the law list 0`, and `outside list []`.

**The person-data guard, main's `carry.guard`:**
- `scripts/priv_7194.py` (`evidence/priv-t.txt`): `items 43 texts 20 saves 15 messages 7`. The 20 texts, the manifest and the 7 commit messages pass. On raw bytes it refuses eight saves, the same eight 7132 names: `6819`, `6831`, `6830`, `6829`, `6970`, `6805`, `6824` and `6943`. E-mail other than the trailer's or example domains `total 0`; phone shape `total 0`.
- `scripts/guard_7194.py`, in carried form: the lane's rows `6943`, `6977`, `6978`, `7119`, `7132` and the final maker all print `guard passes`. Of the nine not_carried saves, five print `guard REFUSED ['phone']`, one `REFUSED (other class)`, and the rest pass; those stay out for the reasons their rows give.

**The dry's size line:** the code PR's diff is `57,346 bytes`; `The records lane: 5 reports in 1` part. The engine prints these, and the manifest types neither.

## 5. Screens

Positions and classes only. `r241_6509.py` sha256 printed as run: `52c7294d196ffd55ebe27cd0103b9a31357568ffa8d0d84bafdd2d1e46233ee2`.

- **File mode** over both dries' texts, the joined banners, the manifest, my message, 7132's save and the provisional save: `TOTAL files 26 NEW 0 private-reference lines 0`. Per dry: `land-msg.txt` and its copy `PRIOR 8`; `banner.txt` `PRIOR 3`; `banner-wrapped.txt` `PRIOR 2`; joined `PRIOR 3`; each README `PRIOR 1`; `log-entry.txt` and `DRY-STAMP.json` 0. The manifest `PRIOR 12`, my message 0, 7132's save `PRIOR 5`.
- **The lead,** with M set to `a154d2e6f` (`evidence/lead-diff.txt` shows that line alone), run in `<S>/tmp`, over my commit: `T1 lines 11 T2 added non-empty lines 11`, `rulings files 18 founder files 20`, `FAILING HITS: 0`. Three rows pass by class: `message 1 (945413d6e) line 9 len 34 class=session URL`, and `j4-interrupted.toml:92` and `:98`, each `len 35 class=path`.
- **E2-P:** `E2-P lines [] <HOME>-token lines 0` for the manifest, my message, 7132's save and the provisional save.
- This report and its real save are screened last: COMPLETION.json's lines.

## 6. The sweep

Against main `8d58c293a`. Base to main, `worker.py`, `api/app.py`, `test_worker_seams.py`, `test_journey_4_maintainer_recovers.py`, `test_process_export.py`, `db_util.py`, `local_tsa.py`, the verifier, the doctrine and both rulings files return `git diff --quiet` 0. Two named files moved. `test_living_loop.py` has 57 insertions and 2 deletions, and no hunk touches `_sign_in`, `_report` or the session secret's line. `api/console_api.py` returns 1, and its rows below rest on reading those bytes at main; I did not read that file's whole diff.

The instruments (`evidence/sweep-instruments.txt`): `TOTAL cites 0`; `words.py` `j4.py TOTAL 9` and `man-j4.toml TOTAL 1`; `mancites.py` both rows `opens-at-main True`; loose `:NN` lines 0. `words.py`'s nine hits in the module are the rows below, or the module speaking of its own walk, or `unittest.main()`. Its one hit in the manifest is `nothing here` in a bullet about the module's own bound. I also read the docstring, every comment and each named manifest field whole.

**The module, at `a154d2e6f`: FALSE 0.**

| where | what it says of main or another file | verdict | evidence at `8d58c293a` |
|---|---|---|---|
| J4:15 | `TESTING_DOCTRINE.md` §2's model | TRUE | doctrine §2's first paragraph |
| J4:15-18 | the ledger lists G-J4-d's witnesses as `StandingWorkerReconnects` tests | TRUE | `CAPABILITY_LEDGER.md:330`, its witness column |
| J4:24 | the entry takes `--interval`; the output names the two lines | TRUE | `worker.py:2484`, `:2238`, `:2501` |
| J4:26-29 | the routes, the health fields, the verifier's words | TRUE | `api/app.py:769`; `console_api.py:465`, `:478`; verifier `:594`, `:597` |
| J4:46-48 | `main()` assembles the mind with no loopback override | TRUE | `worker.py:2552` |
| J4:50-51 | a model outage is journey 4's leg ③ | TRUE | `test_journey_4_maintainer_recovers.py:25`, `:322` |
| J4:58-60 | the half-open ponytail; a database down at boot ends the process | TRUE | `worker.py:1844-1846`; the first `_connect` in `main`, outside any handler |
| J4:61-63 | each request opens its own connection | TRUE | `console_api.py` `_conn`, `api/app.py:154-155`; no pool by `git grep` over `packages` |
| J4:64-65 | `test_process_export.py`'s first line | TRUE | its line 1 |
| J4:66-69 | the ledger's law; E* grows by a dated append | TRUE | ledger's law section; doctrine §2 and §8.7 |
| J4:77-78 | the code is unchanged since measured | TRUE of the first commit; when S1 and S2 were measured is NOT ESTABLISHED, as 7160 says | the AST, less docstrings, of `5bb7ca7cd` against `a154d2e6f`: `True` |
| J4:80-87 | S1's and S2's targets | TRUE | `worker.py:1847`, `:2431` |
| J4:112, J4:149-150 | the reconnect line; copied from `said()` | TRUE | `worker.py:2424`; `test_worker_seams.py:638` |
| J4:120-123 | the seams' mark and poll; the loop's sign-in and report | TRUE | `test_worker_seams.py:551`, `:565`; `test_living_loop.py:713`, `:719` |
| J4:171 | the seams' bound | TRUE | `test_worker_seams.py:592` |

**The manifest's hand sentences, at `a154d2e6f` against main and against my commit.**

| where | what it says | verdict | evidence or cure |
|---|---|---|---|
| comment, "Two prep commits …" | the count of prep commits | FALSE with my commit | cured, 19-22 |
| comment, "The two prep makers' saves …" | the count of preps | FALSE with my commit | cured, 30-32 |
| comment, "N counts the preps" | what N counts | FALSE given 7190 | cured, 31-32 |
| comment, "Workers that were registered … three prechecks" | who wrote no report | FALSE given 7190 | cured, 38-39 |
| comment, the glob, 5-8 | what fnmatch does, what `check` refuses | TRUE | `checks.py`'s `fnmatch` and rows; `check` passes with the save outside the glob |
| comment, tip and signing door, 10-15 | the engine's form | TRUE | `manifest.py`'s tip and at-dry tests; the red in section 2 |
| comment, REC's other `-J4-` reports, 44-46 | eleven, five and six; the glob matches none | TRUE | at `<H>`, names only: 11, DOOR 5, M 6, `-J4-INTERRUPTED-` 0 |
| comment, the lane's rule, 34-36 | what a lane row meets | TRUE | section 5; section 4's guard |
| `gloss` | why no founder basis is typed | TRUE as root's ruling accepts it; I found no sentence false | `manifest.py` |
| `what_it_is` | the walk, the map's row | TRUE | the module; the `diff --name-status` above |
| `what_it_does_not_do` | the module's limits; a module moves others between shards | TRUE | the module; `evals/statespec_shards.py`'s `partition`, unmoved since base |
| `what_does_not_change`, `checker_moves` | the unit's own diff | TRUE | the `diff --name-status` above |
| `merge_note` | the row's rule, says nothing of the other side | TRUE | section 4; `merge.py`, `regenerate_map` and `merge` |
| `revert` | the reviewed-reversal form | TRUE | equal to J2's field |
| the 22 `[[decisions]]` | "this prep changes no byte of the module" | TRUE | the module's blob at my head |

## 7. What the brief asked that I did not do, and what is not established

- **I did not stop PID 17696** (section 1).
- **The same test on main alone** cannot exist for this module; the control in section 3 stands in for it.
- **Not established:** the cause of the module's red; whether the two merge commits' trees were equal; CI's verdict and any 3.12 run; root's own dry with these saves in REC; whether a signing door reads the re-worded sentences as I do; the two refusal clauses of the merge note, read and not provoked.
- The stand-in (ii) is one register entry alone, which is the reach of that witness.
- I wrote no member-facing words, and none is in the package.

## 8. For root

1. **The saves REC needs,** none there today: `of 15 names present in REC: 0`, counted at `<H>` by name only. Copy each byte for byte, from `W/7119/saves` and `W/7132/saves`:

   | save | bytes | sha256 |
   |---|---|---|
   | `DOOR-J4-INTERRUPTED-bypass-6819.md` | 26166 | `7644fe681fc829a18bcf4e98f270259323b0184c531ec87dd89cd9c3a7b094f1` |
   | `DOOR-J4-INTERRUPTED-bypass-r2-6831.md` | 34167 | `f3ee7a85aa552e370f73c6f1bf6e7c3fd2422544b6872640d2dfa9e0f599c6df` |
   | `DOOR-J4-INTERRUPTED-bypass-r3-6978.md` | 35555 | `5c6ff7a957d54408c2dea77d32f6bc201e4debc3078dfe9ccf00bc3c4eb95caa` |
   | `DOOR-J4-INTERRUPTED-ordinary-6818.md` | 21266 | `128c15aba91cdfdbc36f6c1a435cf461ee9063dc240f749148a965cd4e389b17` |
   | `DOOR-J4-INTERRUPTED-ordinary-r2-6830.md` | 34704 | `84fc0be9b5f3ebe7e8af631abe4e2cff8ef364c86865638bb6e88c9fd83bba9c` |
   | `DOOR-J4-INTERRUPTED-ordinary-r3-6977.md` | 30515 | `592d22e44faa30a3cb7c18db27eed8352a372a3b6e3fe5bf9e061975b006b6da` |
   | `DOOR-J4-INTERRUPTED-precheck-6817.md` | 16650 | `fec1245ad777f555782641be132be904590d436dc0eeb2ec64a5ce0efbd730be` |
   | `DOOR-J4-INTERRUPTED-precheck-r2-6829.md` | 22924 | `1f726d7dcab15d36d00624582d95c3bc7dc68181ba717ec9e98e45e724bc0532` |
   | `DOOR-J4-INTERRUPTED-precheck-r3-6970.md` | 45062 | `487774c35e21ab2702ce10286db45eba91f7b69c9011078252e73d99513b842c` |
   | `M-J4-INTERRUPTED-6805-report.md` | 16901 | `6585a98a91380b34a5e185ca8cc29f53f86967470b2aafd58099f6085167d14b` |
   | `M-J4-INTERRUPTED-prep-7119-report.md` | 32261 | `0030ef4991b57da41625aaeec935295279e158a583e27c5380af9aee98e2384c` |
   | `M-J4-INTERRUPTED-r2-6824-report.md` | 37130 | `54e51323789f21b961c3bb0c403ec173960ec7d298124cb8b2c8b7fc141aadcb` |
   | `M-J4-INTERRUPTED-r3-6943-report.md` | 39809 | `298bca4bd983108899ce702724aded40783a177d0f9924f46ee6eccf7de78eeb` |
   | `M-J4-prep-r2-7132-report.md` | 26101 | `9ad5f5afdf00a997557094cd0299201fb6b2b1264e5093fb5c9a6649416d1864` |

   And mine, `saves/M-J4-prep-r3-7194-report.md`, at the sha256 COMPLETION.json holds.
2. **Objects not on origin:** 7119's `ba080450f`, 7132's `a154d2e6f` and my `945413d6e` ride this branch, which lives in `<F>/clone`'s refs. The doored head is on origin as `claude/j4-r241-6943`. Your scan comes before any push, and `[unit].branch` is `claude/j4-prep-7194`, so push under that name or `check` refuses.
3. **Hand sentences to re-read at a re-dry on a moved main:** the merge note at lines 129-131, and the comment at 5-8. They read the same on both my dries; that stays a claim until you read them.
4. **What you may retire, none removed by me:** 7190's folder under the worktrees folder, its scratch folder, and branch `claude/j4-prep-7190`.
5. **The red in section 3** is yours to weigh. The module's setup can exceed its 120-second migration limit at load averages near 400, on this one measure. Any later local run may meet the same.
6. **A door may raise two things:** the name M-J4-prep-r3-7194 stands outside the glob, as 7132's did, and is named by its own row; and "ended before it wrote a report" is a new header sentence naming no worker.

## Revert

The branch exists in `<F>/clone` and my stand-ins only. To drop it: `git -C <F>/clone worktree remove <F>/prep`, then `git -C <F>/clone branch -D claude/j4-prep-7194`. To undo only my commit: `git -C <F>/prep revert 945413d6ee3142730097d3d6b7dd3759d2323f32`. After a landing, the landing commit's own reviewed reversal applies.

## Slips, disclosed

1. **The errors ledger came late.** I read the handoff's section 8 from about 17:42Z, after my commit and my first command chains, and the opening of its curated index at about 17:59Z, not all its rows. The colon-modifier slip below is one it would have warned me of.
2. **zsh's colon modifier, three times,** the ledger's own class. `$A:tools…` and the like cut the path. The first time, `man-j4.toml` came out empty and `mancites.py` failed; I re-ran with braces, and `evidence/sweep-instruments.txt` is the re-run. The second broke the sentence counts, re-run the same way. The third broke a read of a few comment lines, which I did not need again. No result rests on a broken run.
3. **A first `merge-tree` on (ii)** ran in `<F>/clone`, which does not hold that stand-in's commit, and printed no names. I re-measured it in `<F>/origin-ii.git`. `evidence/merge-tree.txt` holds both rows, and the (ii) row to read is the last.
4. **A wrong path hid a moved file.** My first `git diff --quiet` list named `packages/spine/console_api.py`, which does not exist, and printed 0. At its real path the file has moved since base (rc 1). The sweep's rows on it were read at main in any case, so none changed.
5. **Waits that overran:** one polling command outlived its tool limit and went to the background, finishing harmlessly. The rehearsal took about 36 minutes, and a `sed` in its driver held the screens' lines back until the end.
6. **A `ps` listing** in one poll, filtered to the screens' script names, also printed other workers' Python paths, cut short. I did not use them and they are in no file.
7. **The provisional save** sat in `saves/` for the rehearsal, and the real one replaces it.
8. **Reads the admitted list does not name:** the handoff's section 8, which my standing orders require, and engine, test and ledger files at main, which the sweep requires. All are repository objects through my own clone.
9. **A `cd` in a command chain,** once, into `<S>/tmp` for a screen, the ledger's own class. It took, and the screen's files were absolute paths.

COMPLETE
