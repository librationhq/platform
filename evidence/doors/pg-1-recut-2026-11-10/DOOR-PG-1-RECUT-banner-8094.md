*Saved verbatim from the report of door 8094 on PG-1-RECUT; nothing below this line is added or removed.*

#8094 — DOOR (banner, the signing door; second reading): PG-1-RECUT's dry package on main `709cbb9e2`, head `506c89992`

PACKAGE fc66ae8846de1c26

Worker 8094, stream L, accountable root 6319. I built none of this unit. Before my first write I checked the brief's sha256 with `shasum -a 256`, and it equals the pin the task named (`5142454d60c14215…`). My clock started at `2026-11-10T14:50:29.122758+00:00` (W/8094/STARTED), and every time below is from the system clock.

**My first reading.** In this session I was worker 8046. As 8046 I read this unit's earlier head `564394528` on main `d8cb12a7d` (W/8046/FINAL.md). That report is a working read on a main that is gone, and it signs nothing. This report stands alone: each finding of that reading that still holds is repeated below with its evidence, marked "re-run" or "carried, inputs unmoved", and each one that no longer holds is dropped with its reason.

**Names.**
- W, E and H are as the brief defines them.
- `<C>` is my own clone, brought to main. `<G>` is the engine's merged tree at the new main, built and kept by me. `<G1>` is the merged tree I built and kept as worker 8046, at the old main. All three sit in my scratch folders under the session scratchpad.
- Scripts, evidence and run logs are in `W/8094/scripts`, `W/8094/evidence` and `W/8094/runs`. The scripts I copied from my own 8046 work have their source sha256 in `W/8094/scripts/SOURCES-from-8046.txt`.
- MAIN = `709cbb9e2bb9dc7e0265e23fb9f7d14fc06ebf60`; OLD = `d8cb12a7d76a47a5f94ee14ed3082e9d806d3657`; HEAD = `506c89992eb39dd8e048f5bb11a8edddf1b1860e`; PREV = `56439452868179d63482bc5b3c22ae56462e5868`; MB = `2f2f1ef9f1f56589470fb041146738baefaf373d`.

**The final maker's report** is `exchange/session-2026-10-11-claude/M-PG-1-RECUT-prep-r5-8058-report.md`, the manifest's `final_maker` path. I checked three things of it:
- its save in REC is the header line, one blank line, then `W/8058/FINAL.md` byte for byte (item 6). Its sha256 `7abc83c4eff7ed98…` is the dry's pinned value;
- main's `carry.guard` passes on it, and so does the installed ruling-241 screen on its carried bytes (items 4 and 6);
- I read its claims against the bytes. The one commit it reports, its three cuts, its kept sentences and its reasons are re-derived in item 8. Its witness runs were on main `d8cb12a7d` only. It says so itself ("What the brief asked that I did not do"), and I re-ran them at MAIN (item 5).

**Verdict in brief.** My first reading refused on three sentences of the manifest. All three are cut at HEAD as I asked, and nothing else in the unit's code or tests moved. The package reproduces byte for byte on MAIN, including its DRY-STAMP. Every text differs from the package I first read only in lines the engine generates and in the two printed cuts. On MAIN:
- the both-sides set is four paths, and each has its merge row;
- the merged results hold;
- `evals/check_landing.py` as MAIN carries it (T3-TRAIL-LEDGER's six checks) passes over a probe commit of the merged tree;
- the screens read NEW 0;
- both counts are 0;
- the saves and the two record checks hold, and every named commit and branch is on origin;
- every module I re-ran on the merged tree at MAIN is green (item 5).

I find nothing false about what the code does, what data it handles or a safety property. Two LEDGER items stand, and both are already in root's wording ledger. **SAFE.**

## Origin, as I read it

`git ls-remote https://github.com/librationhq/platform.git` at 14:50:43Z (`W/8094/evidence/lsremote-start.txt`): `refs/heads/main` = MAIN and `refs/heads/claude/pg1-prep-7256` = HEAD. Every origin head was fetched into a private namespace of `<C>` at 15:00:45Z (584 heads), and `claude/pg1-prep-7256` there is `506c89992eb3`. `git merge-base MAIN HEAD` = MB, unchanged.

## Item 1 — what moved on main

`git log --format='%h %s' OLD..MAIN` lists three landings: `51288eb0f` (WP0-RECUT, #371), `116644f8e` (BARE-APPEAL-END, #372) and `709cbb9e2` (T3-TRAIL-LEDGER, #373). `git -c core.quotePath=false diff --stat=200 OLD MAIN` gives `38 files changed, 4929 insertions(+), 104 deletions(-)`, and every path is named here:
- **code:** `packages/spine/api/console_api.py`, `packages/spine/appeal.py`, `packages/spine/console/holds.py`, `packages/spine/escalation.py`, `packages/spine/triage/handoff.py`, `packages/spine/triage/release.py`, `web/src/console/Holds.tsx`;
- **tests:** `packages/spine/tests/test_capability_ledger.py`, `test_check_landing.py`, `test_overlay_release.py`, `test_t3_trail.py`, `web/src/console/Holds.test.tsx`;
- **the checker and the trail:** `evals/check_landing.py`, `evals/t3_trail.py`, `.github/workflows/door.yml`, `exchange/T3_TRAIL.md`;
- **records and registers:** `ARCHITECTURE_MAP.md`, `exchange/CAPABILITY_LEDGER.md`, `exchange/CAPABILITY_LEDGER_IDS.txt`, `exchange/CHECKER_CHANGES.md`, `fix_plan.md`, `session/HANDOFF_LOG.md`, `tools/stranger_sources.json`;
- **manifests:** `tools/landing/manifests/{bare-appeal-end,t3-trail-ledger,wp0-recut}.toml`;
- **evidence:** twelve files under `evidence/{doors,makers}/{bare-appeal-end,t3-trail-ledger,wp0-recut}-2026-11-10/`.

Classed against this unit:
- **The unit's own paths:** `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md` and `tools/stranger_sources.json` (`comm -12` of the two name lists). Each is re-derived in items 3 and 9.
- **The engine:** no `tools/landing/*.py` file moved; the moved paths under `tools/landing` are three added manifests. `evals/check_landing.py` moved (+394 lines: check 6, the T3 trail). The engine calls it in `basis_reads` at the dry, which passed (item 2), and I ran it over the merged result (item 9).
- **Inputs of my rows:** importing each test module in `<G>` and listing which moved `.py` files land in `sys.modules` (`W/8094/scripts/inputs_8094.py`) gives:
  - `test_page_delivery`, `test_page_delivery_journeys` and `test_living_loop` import `escalation.py`, `triage/handoff.py` and `triage/release.py`;
  - `test_journey_2_operator_accepts` imports those three plus `api/console_api.py`, `appeal.py` and `console/holds.py`;
  - `test_sms_inbound` imports the first three plus `tests/test_overlay_release.py`;
  - the other modules import none.

  The stranger suite reads `tools/stranger_sources.json` (moved). `test_landing_engine` walks `tools/landing` (three manifests added), and `test_pii` and `test_fictional_register` walk the tree (moved). I re-ran every module of my first reading (item 5), so nothing is carried on an input argument.

## Item 2 — the texts

**My dry.** In `<C>`, on main at MAIN and clean (`git status --short | wc -l` → 0), I ran `python3 -B -m tools.landing check|dry --manifest <HEAD's manifest> --clone <C> --hand H --tip HEAD --out <S>/dryout`. HEAD's manifest is `cmp`-equal to `E/pg-1-recut.toml`.
- **check** (rc 0): `CHECK: every pre-merge refusal passed for PG-1-RECUT on main at 709cbb9e2; register entry 50 is next; nothing written`, the same as `E/check-console.txt`.
- **dry** (rc 0) prints the PACKAGE line quoted above. Its 11 files (ten texts and `DRY-STAMP.json`) are each `cmp`-equal to E/out's: `same` × 11, DRY-STAMP included.

**Against the package I first read.** I checked that `E/prev-8f9be30d22fb4d78/out` is the package I read: all 11 files are `cmp`-equal to my 8046 dry output, and so is its manifest. Then `W/8094/scripts/textdiff_8094.py` splits each text into sentences and diffs them (`W/8094/evidence/textdiff.txt`). README-records-1-doors and README-records-1-makers have 0 changed runs. Every other changed sentence is one of two kinds.

Generated lines:
- the tip `564394528`→`506c89992`;
- 8→9 commits and 8→9 trailers;
- +2,530→+2,531, and the manifest's +349→+350;
- the base `d8cb12a7d`→`709cbb9e2`;
- entry 47→50, with the three new provisional entries listed (47 WP0-RECUT #371, 48 BARE-APPEAL-END #372, 49 T3-TRAIL-LEDGER #373);
- the final maker's name `M-PG-1-RECUT-prep-8038-report.md`→`M-PG-1-RECUT-prep-r5-8058-report.md`, with its README row (`5`, 27,281 bytes, `7abc83c4eff7ed98`);
- the records lane 10→11 reports, of 27→28 others, part 2 3→4 files (8038's report added);
- the manifest digest `e14b1a31…`→`334febbb…`;
- "Preserve the historical register entry 47"→"50";
- the banner-wrapped re-wrap of the same words.

The hand's two printed cuts:
- "A conflict in any other file refuses." is gone from land-msg, banner and banner-wrapped (my first reading's B1);
- the law-list line now reads `- ruling 209, which binds the setting to the fictional campus (exchange/RULINGS_2026-09-30.md:490);` (B3).

No other sentence differs, so every other hand sentence stands byte-equal to the package I first read.

**Hand sentences that speak of main, a base or a number, re-read against MAIN:**
- entry 42's "the largest heading number at `9a85cec81` is 39" is pinned to that commit and still holds;
- PS-117: MAIN's highest settings id is still PS-108, and `PS-117` occurs 0 times on MAIN;
- migration 0134: MAIN's last migration is still `0133_native_refusal_reaches_triage.sql`. `git diff --stat OLD MAIN -- exchange/PROVISIONAL_SETTINGS.md db/` prints nothing;
- the register: MAIN's last landing note is `lands as entry 49`, so 50 is next, as the dry says;
- entry 42's "No other key moved; journey 1 keeps main's value" describes the unit's own +2 −2 in the stranger file. In `<G>`, journey 1's key is MAIN's value (item 3).

## Item 3 — the merged tree

`<G>` is the engine's own `one_pass` at MAIN (`W/8094/scripts/keep_merged_8046.py`, copied from my 8046 work, sha256 `7b5dcf09f4c2bf21…`). It is kept, not deleted. It printed `PKG fc66ae8846de1c26` and `TREE 490c80787247cd817de78fa8fe2c1165f5a60861`, and `git write-tree` in `<G>` reproduces that tree once the banner and the log entry are staged.

Unit paths, `<G1>` against `<G>`, by index blob over the unit's 24 paths: 20 are equal and 4 differ.
- **`tools/landing/manifests/pg-1-recut.toml`**: the head's one commit (item 8).
- **`ARCHITECTURE_MAP.md`**: main changed it. `python3 -I tools/archmap.py --check` in `<G>` prints `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (rc 0), and the dry says 17 of the unit's rows are kept.
- **`exchange/CHECKER_CHANGES.md`**: main changed it. In `<G>`, the merged file starts with MAIN's file whole (`True`), and the unit's addition over MB appears whole after it (`True`). The only other bytes are the 181-byte generated landing note `lands as entry 50`.
- **`tools/stranger_sources.json`**: main changed it. I flattened MB, MAIN, HEAD and `<G>` (21 leaf keys) and got `bad 0`. Main moved `test_capability_ledger.py` and `test_journey_1_member_reports.py`, the unit moved `test_journey_2_operator_accepts.py` and `test_living_loop.py`, and no key moved on both sides.

`packages/spine/api/app.py` is blob-equal between `<G1>` and `<G>`. In `<G>`, `git diff -U0 HEAD -- packages/spine/api/app.py` prints exactly the unit's two added lines (the roster router's import and `app.include_router(oncall_roster_router)`) and no removed line.

## Item 4 — ruling 241

The installed screen `W/6319/tools/r241_screen.py` has sha256 `e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf`, equal to the pin. Door 8042 signed that digest (W/8042/FINAL.md, heading and last line `SAFE`). The pin manifest has sha256 `20307180d4ef83c83190db33f9e48b38eff706639d9f41dca64dd17432911b4b`, equal to the flag. `W/8094/scripts/r241_all_8094.sh` ran it one run at a time, with both pin flags, as the brief writes the command:
- on each of E/out's ten texts and E's manifest, reference MAIN;
- once over the range, `<C> HEAD --frm MB`.

All 12 exit 0, and each output's first line begins `pin: manifest sha256 20307180d4ef83c83190db33f9e48b38eff706639d9f41dca64dd17432911b4b founder files 23` (12 of 12). The screen then prints a colon and the 23 file names on the same line. Results, NEW 0 in every run:
- land-msg and dry/land-msg `{'PRIOR': 13}` each;
- manifest `{'PRIOR': 8}`;
- banner `{'PRIOR': 4}`;
- banner-wrapped `{'PRIOR': 2}`;
- README-doors `{'PRIOR': 3}`;
- the log entry and the other four READMEs `{'PRIOR': 1}` each;
- range `{'BRANCH-MESSAGE': 1, 'PRIOR': 46}`.

The carried bytes of the final maker's report and of 8038's report, screened with the corpus at MB and at MAIN, give `{'PRIOR': 10}` and `{'PRIOR': 9}` respectively, the same at each reference. The carried bytes of the other ten lane reports, with the corpus at MB, read NEW 0 in each (`W/8094/scripts/r241_lane_8094.sh`, 10 of 10 rc 0, pin line in each, PRIOR only). So the manifest's lane comment holds under the installed screen: a lane report's carried bytes read no new run at the unit's base. No failing span is printed or quoted here.

**The two counts** (`W/8094/scripts/hunkcount_8094.py` over `git -c core.quotePath=false diff -U0 MB HEAD`, read by hunk position): `added 2531 plus-initial 0 quoted-path headers 0`. `git -c core.quotePath=true diff --name-only MB HEAD | grep -c '"'` → 0, and `git diff --numstat MB HEAD` sums to `2531 25`. **0 of 2,531 and 0 quoted paths, equal to root's.**

## Item 5 — the runs

All rows are re-run on `<G>`, the merged tree at MAIN; none is carried. The driver is `W/8094/scripts/runs_8094.sh`, and its log is `W/8094/runs/DRIVER.txt`:
- it runs one module at a time, on worker 8094: `SPINE_TEST_WORKER=8094 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<G> python3 -P -m unittest <module>`, with cwd `<G>`, under macOS Python 3.14.3 (psycopg 3.3.4);
- before each module it checks that `STREAMS/GATE-ACTIVE` is absent, that the oracle count is 0 and that the unittest ceiling is not reached;
- during each module it checks the marker every 5 s. If the marker appeared, the driver would kill its own module, remove its own containers, wait, and run the module again from the start.

At the first start the marker was absent, the oracle count was 0, there were 5 unittest processes and `docker info` answered. Results, each copied from its output file in `W/8094/runs/`:

| module (worker 8094, merged tree at MAIN) | why | result | start (Z) | load at start |
|---|---|---|---|---|
| `test_page_delivery` | the unit's own; imports moved escalation, handoff, release | `Ran 31 tests in 251.600s` `OK` | 14:58:02 | 53.69 |
| `test_page_delivery_journeys` | the unit's own; imports moved escalation, handoff, release | `Ran 2 tests in 442.564s` `OK` | 15:02:21 | 65.26 |
| `test_journey_2_operator_accepts` | digest re-bound (ruling 123); imports six moved modules | `Ran 1 test in 208.879s` `OK` | 15:09:54 | 189.02 |
| `test_living_loop` | digest re-bound (ruling 123); imports moved escalation, handoff, release | `Ran 21 tests in 295.663s` `OK` | 15:13:29 | 136.98 |
| `test_intake` | GS1-EM2's witness over the merged app.py | `Ran 24 tests in 159.932s` `OK` | 15:18:33 | 131.61 |
| `test_sms_inbound` | GS1-EM2's witness over the merged app.py; imports moved modules | `Ran 23 tests in 567.180s` `OK` | 15:30:20 | 32.52 |
| `test_stranger` | the stranger suite; its sources file moved on main | `Ran 34 tests in 27.917s` `OK` | 15:39:53 | 118.33 |
| `test_stranger_ceremony` | the stranger suite | `Ran 14 tests in 377.837s` `OK` | 15:40:24 | 114.39 |
| `test_stranger_namespace` | the stranger suite | `Ran 14 tests in 0.104s` `OK` | 15:46:46 | 100.66 |
| `test_migrations` | the migration's pins | `Ran 10 tests in 8.878s` `OK` | 15:46:53 | 103.17 |
| `test_schema_immutability` | the migration's census | `Ran 6 tests in 167.183s` `OK` | 15:47:06 | 106.98 |
| `test_tenant_coherence` | the migration's RI and FK pins | `Ran 6 tests in 123.190s` `OK` | 15:49:59 | 101.81 |
| `test_access_matrix` | the migration's surface total | `Ran 6 tests in 103.546s` `OK` | 15:52:06 | 107.86 |
| `test_landing_engine`, five `LandingEngine` tests | reads tools/landing (three manifests added on main) | `Ran 5 tests in 21.078s` `OK` | 15:53:53 | 95.53 |
| `test_pii` | walks the tree (moved) | `Ran 18 tests in 119.627s` `OK` | 15:54:19 | 95.90 |
| `test_fictional_register` | walks the index (moved) | `Ran 13 tests in 94.347s` `OK` | 15:56:22 | 94.07 |
| `test_migration_release` | the migrations' release checks | `Ran 18 tests in 204.548s` `OK` | 15:57:59 | 96.60 |
| `test_statespec` | the state model the unit's word joins | `Ran 34 tests in 31.676s` `OK` | 16:01:26 | 95.24 |
| `db-apply` | the unit's migration on real PostgreSQL (container spine-scratch-pg-8094) | db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL | 16:02:03 | 92.56 |

The table is generated from the driver log and each output file by `W/8094/scripts/table_8094.py`, not typed. The db-apply log holds `applied 0134_a_page_reaches_the_named_seat.sql · sha reconciled c982d179d99b…` and the PG-1 probe's line. Every module is green, so I owed no re-run and no run at main. Afterwards `docker ps -a --filter name=8094` lists 0 containers, and in `<G>`, `git status --porcelain` shows nothing outside the staged merge.

**Waits.** At 15:21:17Z, before `test_sms_inbound`, the driver found the oracle count at 1. The process was another worker's `tools/landing/delegate.py evals/run_evals.py`; no `STREAMS/GATE-ACTIVE` marker was set. The driver waited, checking every 60 s and logging each check, and started `test_sms_inbound` at 15:30:20Z. No module of mine ran in that window. The driver checks the oracle count only before each module; it checks the marker every 5 s during a module as well. The marker never appeared during my runs (`KILLED` count in the log: 0).

**test_landing_engine** has one test class, `LandingEngine`; the module's `Stub` is a source template inside a string. The unit touches no engine file, and its only path under `tools/landing` is its manifest. So I ran the five `LandingEngine` tests that read the repository's own `tools/landing` (found by `ast`: the two reversal-scope tests, the engine's own manifest, the network-read list and the control-character title). The rest build their own fixtures. Maker 8058 ran the whole class (127 tests) at OLD, by its report (W/8058/FINAL.md W-6). I did not re-run the whole class at MAIN, and it is listed under Could not verify.

## Item 6 — the bridge paragraph, the saves, KEEP-BRANCH

**The bridge.** `W/6319/tools/bridge_a44.py` has sha256 `27b94fe59ce5eeda60b54622f03ec8246908efbcfba6e46b9fc92449d6b3468c`, as before. Its sources still hold at MAIN:
- `evals/run_evals.py` and `evals/statespec_shards.py` have the same blob at `029dfb7f1`, MAIN and HEAD (`0ee6f54f5d8e`, `26c4e1e4bdca`), so the 1800 s timeout and the tool's oracle-pin check stand;
- `.github/workflows/ai-code-gates.yml` is unmoved (`git diff --stat OLD MAIN -- .github/workflows/ai-code-gates.yml` prints nothing), so the six shards and Python 3.12 stand.

T3-TRAIL-LEDGER changed `door.yml` (the CI door's comment on the modules check_landing loads), not the gate workflow. No sentence of the paragraph would be false for this unit, on the condition the tool enforces: a capture whose one red leg is the statespec TIMEOUT.

**The saves** (`W/8094/scripts/saves_8094.py`, `W/8094/evidence/saves.txt`):
- REC holds 29 files matching the glob, and the manifest's rows name 29 (`equal sets True`, `dups 0`);
- for each of the 29, the bytes after the first blank line equal `W/<n>/FINAL.md` byte for byte, and the header line equals `*Saved verbatim from the report of <door|maker> <n> on PG-1-RECUT; nothing below this line is added or removed.*` (29 of 29, `bad 0`);
- each of the 11 lane rows' sha256 equals its file's, 8038's `80a5ff6173a34049…` among them;
- the final maker's save hashes to `7abc83c4eff7ed98…`, the dry's pin.

**The two record checks, by program:**
- the 14 `[[decisions]]` door numbers each have a `DOOR-` save (`without a DOOR- save []`);
- HEAD's manifest states no save opening line (`grep -i 'saved verbatim\|opens with'` over it prints nothing; that header paragraph was cut before my first reading). So the check runs against the unit form every save uses, and all 29 open with it.

**Guard, at MAIN's engine** (`carry.guard`, with `<G>` as the tree):
- E/out's ten texts and the manifest: `PASS`, each;
- the final maker's report: `PASS`;
- the carried bytes of the 11 lane reports: `guarded 11 refused 0`.

The raw bytes of 6691, 7313, 7318 and 7329 hold the home path, which the engine replaces at carry (2, 1, 3 and 2 substitutions), so the guard refuses those four raw and passes them carried. The data is fictional: the tree's own person-data guard, inside `carry.guard`, passed on all of them.

**KEEP-BRANCH** (`W/8094/evidence/ids.txt`). Every commit id in the added lines, the texts and the manifest that `git cat-file -t` reads as a commit is on MAIN's ancestry or contained in an origin head:
- on MAIN: MB, `7d9185ac`, `9a85cec81` and MAIN itself;
- in origin heads: `2a7353c4b` 1, `46b255d37` 4, HEAD 1, `372352a3eb38…` 19, `71f43e604618…` 19, `824eacc89…` 18.

The five branches the texts name are all on origin now: `claude/c-pg1-recut-6787` `59b3b785de49`, `claude/c-pg1-recut-6794` `46b255d37759`, `claude/c-pg1-recut-7318` `38ccf5ac255d`, `claude/c-pg1-recut-7329` `2a7353c4b628` and `claude/pg1-prep-7256` `506c89992eb3`.

## Item 7 — anything the landings made false

Where I looked:
- each hand sentence of the package (item 2);
- entry 42 and the PS section;
- the unit's added docstrings and comments in `page_delivery.py`, `paging.py`, `worker.py`, `oncall_roster.py`, the migration, `statespec/model.py` and `lexicon.ts`;
- the `DESIGN.md` rows at `:914` and `:930`.

Each was read against what the three landings changed:
- the appeal, release and holds code, and the escalation and handoff comments (`git diff OLD MAIN -- packages/spine/escalation.py packages/spine/triage/handoff.py`: comments on appeal cards only);
- the map (+1 symbol, +1 test file);
- the stranger file (journey 1 and the capability-ledger test);
- check 6.

The counts at `DESIGN.md:914` (120 words in the lexicon map, 94 event literals, 125 in all) and `:930` stand. Neither `web/src/console/lexicon.ts` nor `db/` moved on main (`git diff --stat OLD MAIN -- web/src/console/lexicon.ts db/` prints nothing), and those are the sources of the counts. The new `Holds.tsx` lines render no event word through the lexicon (`grep -i 'lexicon|event|literal'` over its added lines prints nothing).

Check 6 governs the sealed paths, `exchange/STANDING_AUTHORITY.md`, `exchange/PRESUMED_RULINGS.md`, `1_Vision.md`, `3_Engineering.md` and `exchange/RULINGS_*.md` (`evals/check_landing.py:969-975` at MAIN). The unit touches none of them, which item 9's run confirms. **I found no sentence the landings made false.**

## Item 8 — the head moved, by the manifest alone

`git log PREV..HEAD` is one commit, HEAD, whose parent is PREV. `git diff --stat PREV HEAD` gives ` tools/landing/manifests/pg-1-recut.toml | 9 +++++----` and `1 file changed, 5 insertions(+), 4 deletions(-)`. `git diff --name-only PREV HEAD -- . ':!tools/landing/manifests/pg-1-recut.toml' | wc -l` gives 0, so every code and test path is blob-equal at HEAD and PREV. I read the diff whole:
- **B1 cut:** `merge_note` loses its last sentence, "A conflict in any other file refuses.". What stays is its two sentences on the register-append rows and the map row. Both are true against the rows and the dry's resolution lines.
- **B2 cut:** the `[deps]` comment loses `ruling 282: `. A scan of every added line of `git diff -U0 MB HEAD` for "ruling(s) <n>" finds `64 71 72 89 123 131 147 209 235 241 286 302`. Each is in `[unit].rulings` except 302, which the comment excepts. So the law-list comment (`:12-15`) now holds over the unit's added words. `grep -c 'ruling 282'` over the manifest → 0.
- **B3 cut:** 209's `what` loses `named in the settings row, ` and is now `which binds the setting to the fictional campus`. Ruling 209's heading line at `exchange/RULINGS_2026-09-30.md:490` concerns the provisional numbers binding the fictional campus; I read it and do not quote it.
- **The engine fields:** `final_maker` → `exchange/session-2026-10-11-claude/M-PG-1-RECUT-prep-r5-8058-report.md` (`sha256 = "at-dry"`). 8038's report is appended to the lane with sha256 `80a5ff6173a34049e3efecdfdac12fd1de53c0e9f21fa3089069947c4edc0b29`, which equals its REC save.

**What 8058 kept** (its For root 1 and 2; root's DECISIONS entry of 14:32 IST put both in the wording ledger):
- **The comment at `:34-35` over the merge rows.** Its first sentence names three rows (the register, the settings file, the map). Its second says `clean_ok` admits a clean merge and a conflict, so each row reads the same whichever units land first.
  - By `tools/landing/merge.py:259-262` at MAIN (unmoved since OLD), a row with `clean_ok` is in the admitted set, so it is true of the three rows it names. Each carries `clean_ok = true` (`:39`, `:44`, `:49`).
  - It speaks of what the engine does, and it is not false of the rows it names. Read as "every row below", it would not hold for app.py's `line-for-line` row, which carries no `clean_ok` and must merge clean.
  - That second reading is a wording question, not a false statement of behaviour, so I grade it **LEDGER** (L1).
- **The cite rows for rulings 131 and 147.** `design/console/DESIGN.md:930` names `ruling 131` and `ruling 147` in its clause on `reason:outcome_unknown`, the restore-reach reason. So "named in the console design's row on the unknown outcome" and "named in the same row, on a sentence that stays a draft" place each number where it stands.
  - The row is A35's (wire words with no seated sentence), and "the row on the unknown outcome" names it by its clause, loosely.
  - Nothing here is false about code, data or safety, so I grade it **LEDGER** (L2).

## Item 9 — what landed under it, and the both-sides set

Two name lists on MAIN: `git diff --name-only --no-renames MB MAIN` (59 paths) and `MB HEAD` (24 paths). `comm -12` gives four paths, and each has a `[[merge.file]]` row:
- `ARCHITECTURE_MAP.md`: `regenerate-map`, `clean_ok`;
- `exchange/CHECKER_CHANGES.md`: `register-append`, `clean_ok`;
- `packages/spine/api/app.py`: `line-for-line`;
- `tools/stranger_sources.json`: `contract`, `mode = "lines"`, `clean_ok`.

The fifth row, `exchange/PROVISIONAL_SETTINGS.md` (`register-append`, `clean_ok`), is a one-sided path, which `clean_ok` admits. `git merge-tree --write-tree --name-only --no-messages MAIN HEAD` gives rc 1, with conflicts in `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md` and `tools/stranger_sources.json`; app.py merges clean. That is the set the rows admit, and the dry passed. Each merged result is read in item 3.

Investigator 8071's point (W/8071/FINAL.md, For root 4) holds on MAIN: the stranger file is changed on both sides, by two of main's keys and two of the unit's, with no key on both.

**T3-TRAIL-LEDGER's check_landing over the result.** In `<G>` I made an unreferenced commit object of the staged merged tree with `git commit-tree 490c8078… -p MAIN -F E/out/land-msg.txt`, giving `4d03e0eda5ba`. No ref and no index moved, and HEAD stays MAIN. I ran `python3 -I evals/check_landing.py --base MAIN --head 4d03e0eda5ba` (`W/8094/evidence/check_landing-probe.txt`), and it exits 0:
- `sealed set: ✓ none of the 12 sealed paths touched`;
- `append-only: ✓` (fix_plan.md +95 −0; session/HANDOFF_LOG.md +6 −0);
- `trailers: ✓ … declares: unattended …`;
- `digests: ✓`;
- `person-data: ✓ clean over 2870 added line(s) in 30 file(s)`;
- `T3 trail: ✓ chain verifies over 32 row(s) at head (32 at base, its bytes kept as a prefix); 0 governed path(s) touched`;
- `check_landing: ✓ all six checks clean`.

The probe's message still carries the signing placeholders, and the real landing commit's message will name this report instead. Its committer identity is a fictional `example.org` one.

Maker 8058's module runs were at OLD only. Item 5 re-runs them, and the rest of my first reading's rows, on `<G>` at MAIN.

## What my first reading said, and where each item stands now

- **First reading's B1** (`merge_note`'s "A conflict in any other file refuses."): cut at HEAD (item 8), and gone from every text (item 2). **Dropped: no longer holds.**
- **First reading's B2** (the law-list comment and ruling 282): cut at HEAD (item 8), and the comment now holds. **Dropped.**
- **First reading's B3** (209 "named in the settings row"): cut at HEAD (item 8). **Dropped.**
- **First reading's A1** (three branches entry 42 names were absent from origin, and 6787's head was in no origin branch): all three branches are on origin now (item 6, re-run). **Dropped.**
- **First reading's A2** (the comment at `:34-35`): re-run, now **LEDGER L1**.
- **First reading's A3** (131's cite row): re-run, now **LEDGER L2**, together with 147's.
- Everything else my first reading established is re-run above at MAIN: the paths, the merge rows, the saves, the guard, the screens, the counts, the witness count and the modules.

**The witness count** (re-run): the message gives "31 `def test_` in module `packages/spine/tests/test_page_delivery.py` (31 of the module's 31) and 2 … `test_page_delivery_journeys.py` (2 of the module's 2)". Both modules are absent on MAIN (`git cat-file -e MAIN:<p>` fails for each), and `git diff --name-only MB MAIN -- <p>` prints nothing for each. So no landing changed them, and each figure is the module that lands: 31 and 2 by `grep -cE '^\s*def test_'` in `<G>`.

**No wire and no member word** (carried, inputs unmoved): the unit's code paths are blob-equal at HEAD and PREV (item 8). `packages/spine/worker.py` and `packages/spine/page_delivery.py` did not move on main (absent from item 1's list), and their blobs in `<G>` equal those in `<G1>` (item 3). So my first reading's measurements stand:
- `worker.main` gives `run_forever` no adapter;
- by `ast`, the only `.send(` call is `wire.send` in `_attempt`;
- every test wire is `FakeWire` or a subclass;
- the seat text is marked `# DRAFT (A6): operator words, unseated.` at `page_delivery.py:114`, and the lexicon entry is `null`;
- no notify template, member page or other `web/` path is changed;
- no sealed path is touched, which check 1 re-confirms above at MAIN.

## BLOCKING

**None.**

## LEDGER

- **L1. `tools/landing/manifests/pg-1-recut.toml:34-35`, wording, two readings.** "each row" is true of the three rows its first sentence names. Read as every merge row below it, it would not hold for the app.py `line-for-line` row, which has no `clean_ok`. Root's DECISIONS entry of 14:32 IST already holds it in the wording ledger. Narrowing open: delete from "so each row" to the sentence's end.
- **L2. `tools/landing/manifests/pg-1-recut.toml`, the `what` of the cite rows for ruling 131 and ruling 147, location wording.** "the console design's row on the unknown outcome" names row A35 (`design/console/DESIGN.md:930`) by the clause in which 131 and 147 stand. The location is true, and the description is loose. Root's same entry already holds it.

## Advisory

- **A1. The probe commit.** I made an unreferenced commit object in my own scratch clone of the merged tree, to run MAIN's check_landing over the result (item 9). No ref, branch or index points at it, and nothing was pushed. I name it so that no one mistakes it for a landing commit.

## Could not verify

- CI's Linux Python 3.12 run: I did not run it. The local 3.14 pass is required, but it does not prove CI.
- The full oracle and the gate: not run, as the brief's walls require. The modules above are this reading's rows. The rest of the spine suite, and `test_landing_engine` beyond its five manifest-reading tests, are the gate's to run. Maker 8058 reports that whole class green at OLD (127 tests), and I did not re-run it at MAIN.
- The freeze, the lift and the crash contract I did not re-drive. They rest on doors 7334 and 7335 at the head `2a7353c4b`. The unit's code is blob-equal to that head except the cut lines my first reading proved cut-only, and the modules that witness it are green on `<G>`.
- Main after my last read: `git ls-remote` at 16:12:26Z still gives MAIN and HEAD. If anything lands before PG-1's run, the run's stamp check refuses on the moved main.

SAFE
