*Saved verbatim from the report of maker 8058 on PG-1-RECUT; nothing below this line is added or removed.*

#8058 — MAKER pg1-cut-3: one cut-only commit on `claude/pg1-prep-7256` over 564394528, the manifest alone; three sentences cut, the final maker and one lane row set; check and dry pass on both mains seen today and on a stand-in past each

**Status: COMPLETE.** One commit changes one file, `tools/landing/manifests/pg-1-recut.toml`. It makes the three cuts door 8046 asked for (B1, B2, B3) and sets the two engine fields. The two class sweeps found no other sentence to cut. Check and dry pass on main as it was at my start (`d8cb12a7d`) and on main as it is now (`51288eb0f`, which landed during my run), and on a stand-in one register entry past each. The installed screen reads NEW 0 on every text it read. Both of root's counts are 0. `test_landing_engine`'s manifest-loading class, `test_pii` and `test_fictional_register` are green on the merged tree. The final dry pair over this report's real save ran after this report's last byte was written. Its PACKAGE lines, the save's cmp check and the final screens are in `W/8058/COMPLETION.json`.

Names: W is the campaign folder and H is the hand's checkout. I read only H's REC files and the store its git objects live in, and I wrote nothing in H. `<F>` = my folder `pg1-cut3-8058` under the worktrees folder:
- `<F>/clone` is my fresh clone of origin, and it holds the branch;
- `<F>/fresh` and `<F>/fresh-n` are the stand-ins' clones at the two mains, with `<F>/fresh-ii` and `<F>/fresh-ii-n` one entry past each;
- `<F>/origin-*.git` are local bare stand-in origins that borrow my clone's store;
- `<F>/merged` is the engine's merged tree;
- `<F>/s` is my working folder, and `<F>/s/hand` is the stand-in hand.

TIP = `56439452868179d63482bc5b3c22ae56462e5868`. HEAD = `506c89992eb39dd8e048f5bb11a8edddf1b1860e`. MB = `2f2f1ef9f1f56589470fb041146738baefaf373d` (the merge base with both mains). M1 = `d8cb12a7d76a47a5f94ee14ed3082e9d806d3657`. M2 = `51288eb0f6697747e0b863a98fdacf76293cf41c`. Paths like `evidence/…`, `scripts/…`, `runs/…` and `msgs/…` are relative to W/8058. My clock started at `2026-11-10T06:38:54.625481+00:00` (W/8058/STARTED), and every time below is from the system clock. Before my first write, `shasum -a 256` of the brief printed the pin the task named (`9944af18df5734f5…`).

## Main, branch, base

- **Main at start:** `git ls-remote` at 06:39:24Z gave `refs/heads/main` M1, and `refs/heads/claude/pg1-prep-7256` gave TIP.
- **Main at finish:** at 08:44:42Z `git ls-remote` gave M2. It is one commit over M1 (`51288eb0f land: …` for WP0-RECUT), and it landed during the gate window below. The branch on origin was still TIP. The final pair's own reading of main is in COMPLETION.json.
- **Re-derived on M2.** `git merge-base M2 HEAD` is still MB. On M2 the both-sides set is still the same four paths: `comm -12` of `git diff --name-only --no-renames MB M2` (35 paths) and `MB HEAD` (24 paths) gives `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md`, `packages/spine/api/app.py` and `tools/stranger_sources.json` (`evidence/both-sides-n.txt`). Each of the four has its row. `git merge-tree --write-tree --name-only M2 HEAD` gives rc 1 and the three conflicts `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md` and `tools/stranger_sources.json`, with app.py auto-merging (`evidence/merge-tree-n.txt`). Check and dry pass on M2 (W-2).
- **The commit:** HEAD, parent TIP (`git rev-list --count TIP..HEAD` → `1`), on `claude/pg1-prep-7256` in `<F>/clone`. The author and committer are `Claude Opus 5.5 <noreply@anthropic.com>`, as on TIP. **Branch sha pushed: none** (I was told not to push). The local stand-ins received HEAD by `update-ref`, and only after the A3 scan had been read.
- The STREAMS/GATE-ACTIVE marker was absent at my start.

**Revert of this unit of work:** `git -C <F>/clone update-ref refs/heads/claude/pg1-prep-7256 56439452868179d63482bc5b3c22ae56462e5868 506c89992eb39dd8e048f5bb11a8edddf1b1860e` (this moves the branch back to TIP), or `rm -rf <F>`. Nothing was written in H or on origin.

## The file changed (TIP → HEAD)

| path | + | − | bytes at TIP | bytes at HEAD | sha256 at HEAD (16 hex) |
|---|---|---|---|---|---|
| `tools/landing/manifests/pg-1-recut.toml` | 5 | 4 | 15828 | 15913 | `c6612a40910b6ed5` |

`git diff --stat TIP HEAD` → ` 1 file changed, 5 insertions(+), 4 deletions(-)` (`evidence/diff-stat.txt`, whole diff in `evidence/diff.txt`). The two `ls-tree -r` listings differ in one entry, the manifest, blob `8588ebf33…` → `4038be12e…` (`evidence/lstree-diff.txt`).

## What moved

| # | where (TIP line) | change | why |
|---|---|---|---|
| 1 | `merge_note`, :185 | its last sentence and the space before it deleted | B1. A conflict in the stranger file does not refuse: its `contract` row has `clean_ok`, and the engine resolves it |
| 2 | `[deps]` comment, :28 | `ruling 282: ` deleted, so the comment begins with "nothing beyond the migration sequence" | B2, the smaller of the door's two cures. The law-list comment stays, and sweep (c) below shows it now holds |
| 3 | ruling 209's cite row, :113 | `named in the settings row, ` deleted, so `what` begins with "which" | B3. The engine admits this form: check passes on both mains, and the law list prints `ruling 209, which binds the setting to the fictional campus (exchange/RULINGS_2026-09-30.md:490)` |
| 4 | `[records].final_maker`, :136 | path → `exchange/session-2026-10-11-claude/M-PG-1-RECUT-prep-r5-8058-report.md`; sha256 stays `at-dry` | the engine field. The round is explained below |
| 5 | `[records].lane`, appended last | `{path = "…/M-PG-1-RECUT-prep-8038-report.md", sha256 = "80a5ff6173a34049e3efecdfdac12fd1de53c0e9f21fa3089069947c4edc0b29"}` | 8038's report passes the lane test (below) |

**The name's round.** Main's manifests name a unit's first prep report `-prep-` and each later one `-prep-r<N>-`. For example, `M-GS1-EM2-prep-7225`, then `prep-r2-7239` and so on to `prep-r5-7296` (from `git grep` over `tools/landing/manifests/` on M1). The engine takes the round from the name alone (`carry.door_of`, `-r(\d+[a-z]?)-`). REC already holds four PG-1-RECUT prep reports: 7256, 8019, 8025 and 8038, none of which carries a round. This report is the fifth, so its name is `prep-r5`. The dry's README-makers prints its round column as `5`. The four earlier prep reports print `first`, because their names carry none.

**8038's report and the lane test.** I re-read its sha256 in H's REC: `80a5ff6173a34049e3efecdfdac12fd1de53c0e9f21fa3089069947c4edc0b29`, the same as W/8038/saves/'s copy and as COMPLETION.json's. The checks, all at M1's engine (`evidence/e2fast-hand.txt`, `evidence/screen-8038-carried-*.txt`):
- `carry.report` reads it as `maker 8038, first`, with source equal `True` and 0 substitutions;
- `carry.guard` `passes`;
- private lines `0`;
- its carried bytes under the installed screen in file mode give `rc 0 | FAILING HITS: 9 | by class: {'PRIOR': 9}` with the corpus at MB, and the same with the corpus at M1.

So the report goes in the lane, not under `not_carried`.

## Table (4a): hand sentences that say what the engine does at the merge

`scripts/sweep_8058.py` (`evidence/sweep-head.txt`) splits every comment paragraph and every typed string field of HEAD's manifest into sentences. It prints each sentence that names an engine act (refuse, admit, resolve, regenerate, append, merge, generate, number), and it prints the five merge rows as M1's `merge.merge` reads them. It found 12 sentences at HEAD. Over TIP's manifest (`evidence/sweep-tip-control.txt`, the red control) it found 13, the extra one being the sentence cut in (1).

The five rows, as `merge.merge` reads them (`merge.py`: the conflicted set must lie between `must` and `must ∪ may`):
- CC, PS, the map and the stranger file each carry `clean_ok`, so each is admitted whether it merges clean or conflicts;
- `packages/spine/api/app.py` is `line-for-line` with no `clean_ok`, so it must merge clean, and a conflict there refuses;
- a conflicted file with no row refuses.

The dry's resolution lines on both mains are the four `exchange/CHECKER_CHANGES.md: …`, `exchange/PROVISIONAL_SETTINGS.md: …`, `tools/stranger_sources.json: …` and `ARCHITECTURE_MAP.md: …` lines (`evidence/w2-d1-i-dry.txt`, `w2-d1n-i-dry.txt`). The landing message adds `1 file changed on both sides merges clean, carrying both sides' patches line for line (packages/spine/api/app.py)`.

| sentence (where) | in the class? | tested against | verdict |
|---|---|---|---|
| `merge_note` sentence 3 at TIP, :185 (a conflict in any other file refuses) | yes | the stranger row (`contract`, `clean_ok`) and the dry line `tools/stranger_sources.json: line by line from the side that moved each binding`; M2's merge-tree lists that file as conflicted | **false, cut (1)** |
| `merge_note` sentence 1, :186 (register append for CC and PS, which holds either way; main's file whole, then the unit's lines; the generated note numbers the entry) | yes | CC and PS rows: `register-append`, `clean_ok`. Dry lines: `main's file whole, then the unit's 29 lines … no line dropped; a generated landing note numbers the entry` and `… the unit's 8 lines … no line dropped` | true |
| `merge_note` sentence 2, :186 (the map regenerated by the tree's own generator) | yes | the map row (`regenerate-map`) and the dry line `main's side, then regenerated by the tree's own tools/archmap.py` | true |
| comment :34, sentence 1 (the register, the settings file and the map each have their own row) | yes (door 8046's A2) | rows :36-49 | true |
| comment :34-35, sentence 2 (`clean_ok` admits both shapes, so each row reads the same whichever units land first, and the engine proves the result either way) | yes (door 8046's A2) | the three rows sentence 1 names, plus the stranger row, each carry `clean_ok = true`, which puts them in `may`. `merged.after` runs on every merge | **true of the rows it names, kept.** Its "each row" points back to the three rows of sentence 1. The app.py row, which carries no `clean_ok` and must merge clean, is not among them. If "each row" were read as every row below the comment, it would not hold for app.py. See For root 1 |
| `checker_moves` bullet 4, :183 (the register entry's number written by the engine at the merge) | yes | dry: `a generated landing note numbers the entry`; `lands as entry 47` on M1 and `lands as entry 48` on M2 | true |
| ruling 286's cite `what`, :95 (the entry's number generated at the merge) | yes | the same lines | true |
| header :10 (items with no admitted id have no decisions row) | no: the decisions rows, not the merge | — | out of class |
| `[basis].gloss` :63 (the engine admits a founder basis only from a numbered ruling's heading) | no: the basis check | door 8046 read it true (its item 9(b)) | out of class |
| `revert` :188 | no: the reversal's form | — | out of class |
| four `not_carried` reasons (6797, 7303, 7321, 7331: the person-data guard refuses) | no: the carry guard | `evidence/e2fast-hand.txt`: `carry.guard` gives `REFUSED` for each of the four | out of class; it holds |

## Table (4b): cite rows whose `what` says where the ruling is named

The same script finds each cite `what` that carries a location clause ("named …", "in the … row"). I wrote down the place each clause names after reading it. The script opens that line at HEAD and lists the ruling numbers it names (M1's `RULING_REF`).

| ruling | location clause | place opened | rulings named on that line | verdict |
|---|---|---|---|---|
| 209 (at TIP) | named in the settings row | `exchange/PROVISIONAL_SETTINGS.md:234`, the PS-117 row | `[]` | **not named there, clause cut (3).** Red control: `evidence/sweep-tip-control.txt` |
| 71 | named where the organ seals the wire's name | `packages/spine/page_delivery.py:18` | `['71']` | named there; kept |
| 131 | named in the console design's row on the unknown outcome (door 8046's A3) | `design/console/DESIGN.md:930`, row A35, its restore-reach clause on `reason:outcome_unknown` | `['131', '147']` | named there; kept. The whole `what` is the location clause, and the engine refuses an empty `what` (`manifest.py:135-136`), so a cut would need new words |
| 147 | named in the same row, on a sentence that stays a draft | `design/console/DESIGN.md:930`, in the same clause, beside the words that its sentence is a draft | `['131', '147']` | named there; kept |

The other seven cite rows (64, 89, 123, 235, 286, 72, 241) carry no location clause.

**The law list after cut (2): sweep (c).** I applied M1's `RULING_REF` to every added line of `git diff -U0 MB HEAD`. The rulings named are `[64, 71, 72, 89, 123, 131, 147, 209, 235, 241, 286, 302]`. Each is in `[unit].rulings` and headed in the engine's form on M1, except 302, which is not headed in that form and which the comment excepts. Result: `named, headed in the engine's form, neither listed nor excepted: []`. The red control on TIP gives `[282]`.

## Witnesses

**W-1, scope and cut-only.**
- `git diff --stat TIP HEAD` → ` 1 file changed, 5 insertions(+), 4 deletions(-)`, the manifest alone.
- The TOML parses (`tomllib` → `TOML parses`).
- `python3 -I scripts/cutproof_8058.py evidence/manifest-tip.toml evidence/manifest-head.toml` (`evidence/cutproof.txt`) → `TOML DELTA: ok`. It checks that every key and value is equal except `merge_note`, 209's `what`, the final maker's path and the appended lane row.
- The same run gives three `word ops ['delete'] -> cut only` lines and `CUT: changed line pairs 4 (engine field lines 1, cut lines 3); lane rows inserted 1; other line changes 0 -> ok`, then `cutproof rc=0`.
- Red control: a copy of HEAD's manifest with one word added to `merge_note` (`evidence/cutproof-control.txt`) gives `word ops ['insert', 'delete'] -> NOT A CUT`, `-> DIFFERS` and `control rc=1`.

**W-2, check and dry.** The engine is each main's own `tools/landing` (`<F>/fresh` or `<F>/fresh-n`). The manifest comes from HEAD's tree, and the stand-in hand holds 29 saves: the 28 `*-PG-1-RECUT-*` files of H's REC, each `cmp`-equal to its source (`copied-equal 28`), and this report's save. The scripts are `scripts/standin_8058.sh` and `scripts/w2_8058.sh`. The first pair used a draft save of this report:
- M1: `CHECK: every pre-merge refusal passed for PG-1-RECUT on main at d8cb12a7d; register entry 47 is next; nothing written`, dry `exit=0`;
- stand-in `12508d969` (M1 plus one fictional `land:` entry in CC): `CHECK: … on main at 12508d969; register entry 48 is next; nothing written`, dry `exit=0`;
- M2: `CHECK: every pre-merge refusal passed for PG-1-RECUT on main at 51288eb0f; register entry 48 is next; nothing written`, dry `exit=0`;
- stand-in `217355d95` (M2 plus one): `CHECK: … on main at 217355d95; register entry 49 is next; nothing written`, dry `exit=0`.

Read over those dries:
- **The three cut sentences are gone from every text** (`scripts/gone_8058.py`, read wrap-safe). Each of the four out folders gives `texts 11; 'A conflict in any other file refuses' 0; 'ruling 282:' 0; 'named in the settings row' 0` (`evidence/gone-d1.txt`, `gone-d1n.txt`). Red control: 8038's final package folder, the one door 8046 signed (read only), gives `… refuses' 4; … 'named in the settings row' 2`. `ruling 282:` was never printed into a text, because comments are not printed, so its absence in the manifest is shown by sweep (c).
- **No hand sentence contradicts an engine line beside it.** Under "The merge, in the hand's words", the landing message now holds `merge_note`'s two sentences. The engine lines above them say that 19 files land at the tip's blob, that app.py merges clean line for line, and that four files are resolved by their rules. Neither hand sentence speaks of app.py or the stranger file, and each sentence's claim matches its engine line (table 4a).
- **Two-dry witness** (`scripts/handfed_8058.py`): `hand-typed fields read 67; absent from a text []` in each of the four dries. The lines that differ between i and ii differ only in generated values: the main sha, the register number, the stand-in's entry and the DRY-STAMP digests. The five READMEs are `byte-identical` (`evidence/handfed-d1.txt`, `handfed-d1n.txt`). On M2 the dry differs from M1's in three generated lines only: the base sha, the entry number and the reversal paragraph's measured parts.
- **Law list** (`scripts/b1_8058.py`): `own-words rulings-file cites 44, outside the law list 0` and `outside list []` in each of the four dries.
- **Guard** (`scripts/guardtexts_8058.py`, M1's `carry.guard`): `guarded 12 refused 0`. That covers the ten texts, the manifest and the commit message (`evidence/guard-d1.txt`).
- **The final pair** runs over this report's real save on M2 and its stand-in. Its CHECK and PACKAGE lines, two-dry witness, law list and cut counts are in COMPLETION.json.

**W-3, the screens.** The installed screen `W/6319/tools/r241_screen.py` has sha256 `e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf`, equal to the pin. It ran in `--textfile` mode with the reference commit as named, through `scripts/parscreen_8058.sh`. A row counts as screened only when its rc is 0, and its result is the FAILING HITS line.

| what | reference | result | NEW |
|---|---|---|---|
| the commit message, before committing (committed `message == screened file`) | M1 | `rc 0 \| FAILING HITS: 0 \| by class: {}` | 0 |
| the manifest as committed | M1 | `rc 0 \| FAILING HITS: 8 \| by class: {'PRIOR': 8}` | 0 |
| 8038's carried bytes | MB and M1 | `rc 0 \| FAILING HITS: 9 \| by class: {'PRIOR': 9}` (each) | 0 |
| every text of the M1 pair: land-msg, dry/land-msg, banner, banner-wrapped, log-entry and five READMEs, plus each land-msg with the bridge paragraph joined (`scripts/bridge_msg_8058.py`, the expression of `bridge_a44.py:163-176` with placeholders) | M1 | 22 rows, each `rc 0`, PRIOR only; `done 07:01:11Z rows 22 rows-with-NEW 0` (`evidence/screen-d1.txt`) | 0 |
| the range, once: `python3 -I W/6319/tools/r241_screen.py <F>/clone HEAD --frm MB` | — | `FAILING HITS: 47 \| by class: {'BRANCH-MESSAGE': 1, 'PRIOR': 46} \| T1 1 T2 46 \| messages 9`, rc 0. The one BRANCH-MESSAGE row is in message 6, `af5026301` (8019's commit), not mine, and door 8046's range read had the same tally (`evidence/screen-range-raw.txt`, `screen-range.json`) | 0 |

The final pair's texts, the final save's carried bytes and the M2 dries' texts were screened after this report's last byte, and their lines are in COMPLETION.json. I wrote no pin. No failing span is printed or quoted anywhere.

**W-4, root's two counts** (`scripts/counts_8058.py`, over MB..HEAD, read by hunk position from `git -c core.quotePath=false diff -U0`):
- `(a) 0 of 2531 added lines begin with a plus sign; positions []`;
- `(b) quoted paths 0 of 24`.

The 2531 equals the added column of `git diff --numstat MB HEAD` (`2531 25`). It is one more than at TIP because the lane row is the one net added line.

**W-5, the A3 scan.** `python3 -I W/6319/tools/push_scan.py <F>/clone M1 HEAD <F>/clone M1`; the push scan's sha256 is `9e80d041a1f4b4c9…`. Its output (`evidence/scan.txt`):
- `push set d8cb12a7d..506c89992: 105 objects {'commit': 9, 'tree': 56, 'blob': 40}; commits 9`;
- `walled paths: 0`;
- `hits by class: {'person-data:email': 9}`, then `scan rc=0`.

By form (`scripts/a3class_8058.py`, `evidence/a3class.txt`), each of the nine messages gives `email hits 1; without its Co-Authored-By lines 0; Co-Authored-By lines 1; every such address in the engine's trailer set True`. So every email hit is a Co-Authored-By trailer. The scan ran on M1, before M2 existed. M2 adds no commit to the push set, because the set is OLD..HEAD and HEAD is unchanged.

**W-6, the modules.** I built the merged tree with the engine's own `merge.merge` at M1 (`scripts/merged_8058.py`, `evidence/merged.txt`: the four resolution lines, then `merged rc=0`). Its index equals 8038's merged tree at M1 (read only) in every entry but the manifest's blob (`evidence/merged-vs-8038.txt`: one differing line, `8588ebf33…` → `4038be12e…`). In the merged tree, `python3 -I -B tools/archmap.py --check` gives `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.

Runs: W/6406's venv, Python 3.12.14, with `SPINE_TEST_WORKER=8058` and `PYTHONDONTWRITEBYTECODE=1`, through `scripts/run1_8058.py` under `nohup`. The runner checks the gate marker and the oracle before and every 5 s during each module. Before the first: GATE-ACTIVE absent, oracle count `0`, unittest processes `5`.

| module (merged tree at M1) | why | result |
|---|---|---|
| `test_landing_engine.LandingEngine` | the module's one class that loads the manifests folder (it reads `tools/landing/manifests/*.toml` by name and walks `tools/landing` by `rglob`); the module's other class, `Stub`, reads none | `Ran 127 tests in 3010.025s` `OK`, exit 0 |
| `test_pii` | it reads the tree, and the manifest is in the tree | `Ran 18 tests in 230.718s` `OK`, exit 0 |
| `test_fictional_register` | the same | `Ran 13 tests in 115.778s` `OK`, exit 0 |

Afterwards `docker ps -a --filter name=8058` names 0 containers, and the merged tree shows no change outside the staged merge. The two tree-reading modules are beyond the brief's named class. I ran them because the manifest is one of their inputs. Without the runs, door 8046's rows for them could not be carried with their inputs unmoved.

**Carried.** Every other row of door 8046's table (its item 6) and of 8038's table is carried, with its inputs shown unmoved only at M1. HEAD's tree differs from TIP's in the manifest alone (W-1). My merged tree at M1 differs from 8038's merged tree at M1 in the manifest alone (above), and 8046's `<G>` was the same build, on the same M1 and TIP. No module those rows ran reads the manifest, except the three I re-ran.

On M2 I did not rebuild the merged tree or re-run any module. M2 changes `exchange/CHECKER_CHANGES.md`, `tools/stranger_sources.json`, the capability ledger and its test, and adds a manifest and records. So the carried rows are shown unmoved at M1, not at M2. The engine's merge on M2 passed (the dries).

**W-7, the save.** `scripts/save_8058.py` writes `W/8058/saves/M-PG-1-RECUT-prep-r5-8058-report.md`: the header line, one empty line, then this file's bytes. The `cmp` result, the bytes and the sha256 are in COMPLETION.json.

## For root

1. **The comment at :34-35 (door 8046's A2): kept.** It is true of the rows its first sentence names, which is how the door read it. If "each row" were read as every merge row below it, the app.py row would break it, because that row carries no `clean_ok` and admits only a clean merge. The narrowing open to root, if wanted, is to delete the clause from "so each row" to the sentence's end. That leaves "`clean_ok` admits both shapes, a clean merge and a conflict.", which is true under either reading. It is not cut here, because the brief cuts only a sentence a later row made false.
2. **Ruling 131's and 147's rows (door 8046's A3): kept.** The number stands at the place named. Cutting the clause would empty 131's `what`, which the engine refuses.
3. **Main moved to M2 during my run** (WP0-RECUT landed during the 07:13-07:53Z gate window). Check and dry pass on M2, and the final pair ran on M2. The module runs are at M1 (W-6).
4. **The round column.** README-makers prints this report's round as `5` and the four earlier prep reports as `first`. The engine takes this from the names. It is the unit's fifth prep report, not round 5 of its makers.
5. **Saves for root to copy into REC:** `M-PG-1-RECUT-prep-r5-8058-report.md` (its bytes and sha256 are in COMPLETION.json). 8038's save is already in REC, with its sha256 as the lane row pins it.
6. No member words were added or changed.

## Gate waits

Wait 1, from the runner's stamps (`evidence/gate-waits.txt`):
- `2026-11-10T07:13:32Z runner killed packages.spine.tests.test_landing_engine.LandingEngine on marker`;
- `07:13:32Z runner wait start marker`;
- `07:53:33Z runner wait end`.

That is 40 min 1 s. The runner removed my containers and re-ran the class from the start. No test of mine ran while the marker stood, and I started no other heavy step in that window. **Total 40 min 1 s.** My mandatory stop moves from 11:38:54Z to 12:18:55Z.

## What the brief asked that I did not do

- I did not push, as the task said; root pushes.
- I did not run the modules on a merged tree at M2 (W-6, above).
- CI's Linux Python 3.12 result is not established. The runs used the macOS 3.12 venv.

## Slips

1. While computing the both-sides set on M2, one command wrote a temporary file named `x` in the system's temporary folder, outside my folders. It was never read, and I deleted it in the next command.
2. My first `cutproof` run split words on spaces, so it read cut (3) (`"named …` → `"which …`) as a replace, and printed `DIFFERS` with `cutproof rc=1`. I changed the tokenizer to treat a quotation mark as its own token, and the run above is the fixed one.
3. `scripts/sweep_8058.py`'s first version found each sentence's line by its first 40 characters, so four `not_carried` lines printed wrong line numbers (`evidence/sweep-worktree.txt`). I fixed the lookup, and `evidence/sweep-head.txt` is the corrected run.
4. The background launch of the test driver used `nohup … &`, as the brief's test rule directs. The walls bar chaining commands with `&`, and this was the brief's form, not a chain.
5. The copies of 8038's scripts had `8038` replaced by `8058` throughout, their docstrings' attributions included. `scripts/SOURCES.txt` records each source's sha256 and what changed.
6. Some commands began with `cd` into W/8058 or `<F>/merged` (my own folders), where they ran my own scripts or `archmap --check`.

## Commands and result lines

The commands not already given above:
- `git clone -q https://github.com/librationhq/platform.git <F>/clone` → `clone rc=0`; then `fetch origin claude/pg1-prep-7256`, `checkout -b claude/pg1-prep-7256 TIP`, giving HEAD TIP and porcelain `0`.
- `git add …; git -c user.name="Claude Opus 5.5" -c user.email=noreply@anthropic.com commit -q -F msgs/commit.txt` → `commit rc=0`, HEAD `506c89992eb39dd8e048f5bb11a8edddf1b1860e`, `message == screened file`, porcelain `0`.
- `bash scripts/standin_8058.sh M1` → `ii main 12508d96916f64fed2c2e0d50e5a820a480e971b parents d8cb12a7d76a47a5f94ee14ed3082e9d806d3657 paths [exchange/CHECKER_CHANGES.md ] …`; `bash scripts/standin_8058.sh M2 -n` → `ii-n main 217355d95c004f0429b244995c7a815ae6359dc2 parents 51288eb0f6697747e0b863a98fdacf76293cf41c paths [exchange/CHECKER_CHANGES.md ] …`.
- `python3 -I scripts/e2fast_8058.py <F>/s <F>/fresh <F>/fresh PG-1-RECUT` → `e2fast rc=0`.
- `python3 -I scripts/globs_8058.py …` → `glob ['*-PG-1-RECUT-*'] saves 29 matched 29`. Every other manifest's glob on M1 matches none of my names (32 rows `[]`). The manifest names 29 files, and the hand holds 29: `equal sets True`.
- `python3 -I scripts/sweep_8058.py <F>/clone <F>/fresh evidence/manifest-head.toml HEAD evidence/w2-d1-i-dry.txt` → `sweep rc=0`, `(a) sentences 12 of units 75`, `(c) named, headed in the engine's form, neither listed nor excepted: []`.

COMPLETE
