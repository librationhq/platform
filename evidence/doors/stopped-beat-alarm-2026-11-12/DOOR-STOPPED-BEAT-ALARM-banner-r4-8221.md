*Saved verbatim from the report of door 8221 on STOPPED-BEAT-ALARM; nothing below this line is added or removed.*

#8221 — DOOR (banner, signing) of STOPPED-BEAT-ALARM's package on main f12f9f05b at tip 330d01d33: B1 and B2 of the first reading stay cured; the whole web suite carried on proof; the alarm module green whole on 3.14; no blocking finding; SAFE

PACKAGE 6f914db132b70c92

This reading closes on 2026-11-12 IST, before 22:45, as the date requires.

I am worker 8221, a door. In this session I was also 8173 (REFUSED), 8189 (SAFE; that package then went red in the gate on the unit's web failure) and 8205. As 8205 I read this unit's tip whole on main c6663adb0, a main that is gone; that report (W/8205/FINAL.md) is a working read only and signs nothing. This report stands alone. I built none of this unit and none of its cures.

Names: W is the campaign folder; E is root's ceremony folder for this package (read only); H is the hand's checkout (read only). My clone `W/8205/clone` is a main-only clone, brought to main by `git merge --ff-only`; it holds no `codex/*` ref (`git for-each-ref | grep -c codex` → 0), and other heads were fetched by explicit refspec into `refs/door8205/*` and `refs/door8221/*`. T is `W/8221/T`, main f12f9f05b merged with the tip in the engine's shape, committed locally only (`bc8faa761b25`, tree `0d6f1abee773`), never pushed. Every time is from the system clock.

**Began** 2026-11-12 20:33:38 IST (W/8221/STARTED reads `2026-11-12T15:03:38.722731+00:00`), main `f12f9f05b9a7434fd88d871be35e5e61111ab777`, tip `330d01d33f27f08074f62d514624b057048988cc` on `claude/stopped-beat-alarm-cure-7369` (`git ls-remote https://github.com/librationhq/platform.git` at 20:34:36 IST). **Closed** 2026-11-12 21:30:52 IST, main `f12f9f05b9a7434fd88d871be35e5e61111ab777` and the tip `330d01d33` unchanged (`git ls-remote` then).

**The final maker's report** is `exchange/session-2026-10-11-claude/M-STOPPED-BEAT-ALARM-finish-7369-report.md` (the manifest's `final_maker`; sha256 begins `4231a1804ed9b79e`, as the CHECK line pins; last line COMPLETE). What I checked of it: the save is its header line, one blank line and W/7369/FINAL.md byte for byte (`saves_check.py`). Its load-bearing claims, which I re-derived myself on c6663adb0's merge and carry here on the proofs of item 3:
- the cure's three commits;
- the fixture row equals what the real route returns for a campus with no stopped-beat page and no observer look;
- FD-PM is red without the row and the whole web suite green with it;
- the alarm module's 3.14 reds are wall-clock.

## BLOCKING

**None.**

## Advisory

Each item marked *re-run* (measured again on f12f9f05b) or *carried, inputs unmoved* (measured on c6663adb0's merge, with item 3's proof that its inputs are byte-equal).

- **A1. LEDGER (carried, the manifest byte-equal): `tools/landing/manifests/stopped-beat-alarm.toml:41`, `[basis].gloss`, class: history imprecise.** It says the freeze hold was chosen for the founder "by a stand-in while he was away". The decision record (W/STREAMS/DECISIONS.md, 2026-11-04 14:14 and 14:29 IST) shows that he was asked, and handed the decision to the substitute, who then decided Q-011 for him. "A stand-in" is true; "while he was away" is not what the record shows. Not about code.
- **A2. ADVISORY (carried): the first door report of this unit (door 8173, REFUSED) is `not_carried`, and its reason is true.** Its B1 heading quotes a 126-character test name. Main's `write.wrap_banner` refuses that heading and wraps a short form, measured on ee6dc5920. The engine's `write.py` is unchanged since: `git diff --stat ee6dc5920 f12f9f05b -- tools/landing/write.py` is empty. Maker 7367's report is `not_carried` too, and its reason is also true: the installed screen in file mode over its save had a NEW row (its line 265, length 24, class RUN) under the c6663adb0 pin.
- **A3. ADVISORY (carried, inputs unmoved): when the page lane fails, the console shows no alarm row.** The observer journals the failure by type and the fictional receiver gets its opening message, but the rail shows "Observer looked" and no "Beat alarm" row. No landed sentence says the console shows it. A product gap in root's register.
- **A4. LEDGER and ADVISORY (carried): door 8156's LEDGER L1 to L5 and door 8157's advisories A1 to A5.** None blocks.
- **A5. ADVISORY (carried; `web/` unchanged): the operator words the unit adds, each DRAFT (A6), listed for seating** (`web/src/console/ConsoleShell.tsx`):
  - the key words "Beat alarm" and "Observer looked";
  - the seven `ALARM_DELIVERY` phrases: handed to the wire for seat …; the wire refused it for seat …; delivery to seat … is unknown; being sent to seat …; held by the send freeze; not sent: no on-call seat is set; not sent yet: no delivery pass has reached it, or no seam is set;
  - the frame "Stopped-beat page raised …; …; acknowledged by … / not yet acknowledged.", with "delivery not read".
  No member-facing word is added.
- **A6. ADVISORY (carried): the re-pinned export test's name is one 93-character token** (`test_W_export_card_free_seals_lie_inside_the_tenant_checkpoint_and_each_campus_verifies_green`). A blocking heading that quotes it would be refused by the banner's wrap.
- **A7. ADVISORY (re-run in part): tests that hang on the host's wall clock.** In this reading the alarm module ran whole and green on 3.14 on T: `Ran 31 tests in 2188.053s`, `OK`, at loads of 351 to 334. The Docker socket answered in 0.65 to 9.72 s during the run, 2.0 s or more three times. In my third reading, on c6663adb0's merge at loads of 337 to 630 (Docker latency not measured then), three of the unit's own tests each went red in one run and green in another on identical bytes: W-recovery (a 40 s run budget), W-db-down-read-first (its own reachability guard, `test_stopped_beat_alarm.py:596`) and W-flap (an 18 s budget). The two red in that reading's re-run were red at the tip's own tree too. In my second and third readings, two of main's `test_beat_watch` process tests were red at main as well, on short wall-clock budgets. That part is carried, not re-run (`test_beat_watch.py` and `beat_watch.py` are byte-equal since). None is a defect of the alarm or of the merge. The alarm module has never run in CI; if it flakes on CI's runners, these budgets are where to look.
- **A8. ADVISORY (carried): the axe scan's mock table (`web/src/a11y.test.tsx:95-112`) does not hold the alarm's route.** It answers an unlisted route with `{}`, a body the route never returns, so the alarm's rows are scanned for accessibility nowhere. Nothing in it is false about the unit.
- **A9. ADVISORY (carried): nothing that lands says that an earlier package of this unit went red in the gate** (07:42 IST, FD-PM, on the package door 8189 signed SAFE). The message, the banner and records part 3 retell door 8189's report by its heading and its last line, SAFE, which is true of that report. The red and its cure are told in the carried final maker's report (7369) and in this report. Nothing misstates it.

## Could not verify

- CI: no tree of this unit has run in CI. Everything here is macOS. Unknown until this landing's own pull request runs: the Linux result of every module, the six shards with the unit merged, and the wall-clock budgets of A7.
- Rows of my third reading that were not established then are not established now: journey three on 3.12 (a host container timeout, then a gate), the matched pair for `test_beat_watch`'s reds, and `test_session` and `test_suite_integrity` on 3.12. This reading ran `test_suite_integrity` on 3.14, green.
- The engine's own merged tree: built in its shape by me, not compared byte for byte with what `run` stages.

## Item 1. What moved

`git diff --stat c6663adb0 f12f9f05b` names 18 paths (+1,672 −10):
- **#386 (J4-INTERRUPTED):** `packages/spine/tests/test_journey_4_failure_interrupted_sessions.py` (new); its manifest `tools/landing/manifests/j4-interrupted-recut.toml`; its records (two evidence folders, a door report, a maker report and two READMEs).
- **#387 (GATE-POLL-UNION):** `tools/landing/gate.py` (+/− 10), `packages/spine/tests/test_landing_engine.py` (+82 −5), `tools/landing/CATALOGUE_MAP.md`, `tools/landing/manifests/gate-poll-union.toml`; its records.
- **Both:** `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md` (+13), `fix_plan.md`, `session/HANDOFF_LOG.md`.

Classed:
- **This unit's paths among them:** `ARCHITECTURE_MAP.md` and `exchange/CHECKER_CHANGES.md` (the both-sides set: the intersection of `git diff --name-only a7da1b34d f12f9f05b` and `git diff --name-only a7da1b34d 330d01d33` is exactly those two).
- **The engine:** `tools/landing/gate.py`, `tools/landing/CATALOGUE_MAP.md` and two manifests. `git diff --stat ee6dc5920 f12f9f05b -- tools/landing/write.py tools/landing/texts.py tools/landing/carry.py` is empty, and `evals/check_landing.py` is unchanged.
- **Inputs of rows I ran before:** the map (`test_archmap`); the test directory, which gains a module (`test_suite_integrity` walks every module; the shard deal); `test_landing_engine` (not a row of mine). `git diff --stat c6663adb0 f12f9f05b -- packages db web evals scripts ':!packages/spine/tests/test_journey_4_failure_interrupted_sessions.py' ':!packages/spine/tests/test_landing_engine.py'` is empty. So no product code, no migration, no web file, no fixture, no `db_util`, no unit test module and no oracle file moved.

## Item 2. The texts

- **My own dry.** In my clone at f12f9f05b, with main's engine, over a copy of E's manifest (byte-equal to the tip's manifest by `cmp`): `check` → `CHECK: every pre-merge refusal passed for STOPPED-BEAT-ALARM on main at f12f9f05b; register entry 57 is next; nothing written`, exit 0. `dry` → exit 0, `PACKAGE 6f914db132b70c92`. `diff -r W/8221/dry/out E/out` → no difference: every file byte-equal, DRY-STAMP.json included. Clone porcelain after: 0.
- **Against the package I read first** (`E/prev-d4f49497f1c682e2`, `diff -rq` equal to the package of my third reading). The manifest copy is byte-equal (`cmp` → equal), so every hand sentence, all of which come from the manifest and the tip, is byte-equal. A word diff of every text finds only generated lines:
  - land-msg.txt: the entry number 56 → 57 (twice: "lands as entry 57", "Preserve the historical register entry 57"); the landing order gains "56 (GATE-POLL-UNION #387)"; the base c6663adb0 → f12f9f05b.
  - banner.txt: the same number and order.
  - log-entry.txt: "register entry 57".
  - the eleven READMEs: no difference.
  - DRY-STAMP.json: the base, the package and four text digests.
- **Item 9's number.** Every 56 that became 57 is in an engine sentence (the six places above, by a program that prints each `56`/`57` in context). No hand sentence names the number: `git show 330d01d33:tools/landing/manifests/stopped-beat-alarm.toml | grep -w -E '56|57'` and the unit's added register lines give 0 hits. Main's register's last landing note reads "lands as entry 56", so 57 is next.
- **Hand sentences that speak of main, a base or a number, re-read against f12f9f05b:**
  - `[unit].base` a7da1b34d is still the merge base (`git merge-base f12f9f05b 330d01d33`);
  - "0134 already admits the page words card-free" (migration 0135's header, the register's Schema bullet) is still true: `git ls-tree --name-only f12f9f05b db/migrations/ | tail -1` → `0134_a_page_reaches_the_named_seat.sql`, and the tip's last is `0135_a_stopped_beat_pages_the_seat.sql`;
  - the basis cites' rulings files are unchanged.
- **No bridge paragraph.** `grep -l -i -E "bounded bridge|bridge of 2026-11-01|stands in for that one local leg"` over E/out and the manifest copy → 0 files.

## Item 3. The merged tree

- T: `git merge --no-ff --no-commit` of the tip onto f12f9f05b conflicts on the register and the map only. The register is main's 3,528 lines whole, then the unit's 26 added lines over a7da1b34d, 3,554 lines in all; by program, `new merged register = main whole + suffix: True`, and the suffix equals my third reading's suffix byte for byte. The map is main's side regenerated by T's `tools/archmap.py`: `--check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0, `+19 −6` over main. That is the unit's rows: 540 symbols, 182 test-directory files, 135 migrations, 70 routes with `GET /api/console/beat-alarm`, 4 declarations. The engine's dry reports the same resolutions: "main's file whole, then the unit's 26 lines over `a7da1b34d`" and "13 row(s) the unit added kept".
- Blob equality with the merged tree of my third reading (W/8205/T, `02a2bfd75`): of the unit's 21 paths, 19 are blob-equal (`git rev-parse HEAD:<path>` in both). The 2 that differ are the register and the map, re-derived above. Main's moves since c6663adb0 touch no other unit path.

## Item 4. Ruling 241 and the counts

- **Screen.** `shasum -a 256 W/6319/tools/r241_screen.py` → `e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf` (equal). File mode, reference main f12f9f05b, both pin flags, cwd W/8221/screen: the twelve texts in E/out, the dry copy and the manifest copy (14 runs), plus range mode `<clone> 330d01d33 --frm a7da1b34d` (1 run). All 15 exit 0 and hold the pin line (`grep -c` = 1 each). Texts: banner-wrapped 1, banner 1, land-msg 7, dry copy 7, log-entry 0, each of the eight READMEs 1, manifest 8 (root's 8), all PRIOR. Range: `T1 lines 125 messages 15  T2 added non-empty lines 2320`, `FAILING HITS: 15 | by class: {'BRANCH-MESSAGE': 1, 'PRIOR': 14}`; the BRANCH-MESSAGE row is commit message 5 (376ea93ce), line 5, length 29. **NEW rows: 0.**
- **Counts.** The tip and the merge base are those of my third reading, so `git -c core.quotePath=false diff -U0 a7da1b34d 330d01d33` is the same diff. My hunk-position reader over it, run then: added lines 2,526, of which 0 begin with a plus sign; quoted headers 0; `core.quotePath=true` names beginning with a quote, 0. Root's figures agree.

## Item 5. Runs

Run on T (cwd and `PYTHONPATH` T, `SPINE_TEST_WORKER=8221`, `PYTHONDONTWRITEBYTECODE=1`, `python -P -m unittest <module>`, 3.14.3), one at a time by my driver `W/8221/drive.py`. Before each row the driver checks that GATE-ACTIVE is absent and the oracle count is 0, and it records the Docker socket latency at the row's start. The table is generated by `W/8221/rows_table.py` from `runs/progress.txt` and the logs.

| row | interpreter | start (UTC) | load1 start | end (UTC) | load1 end | exit | Ran | last line |
|---|---|---|---|---|---|---|---|---|
| test_migrations-314 | 314 | 15:07:43 | 343.85 | 15:07:51 | 344.73 | 0 | Ran 10 tests in 4.066s | `OK` |
| test_archmap-314 | 314 | 15:07:52 | 344.73 | 15:09:39 | 383.81 | 0 | Ran 13 tests in 100.420s | `OK` |
| test_suite_integrity-314 | 314 | 15:09:40 | 383.81 | 15:23:54 | 350.92 | 0 | Ran 6 tests in 846.152s | `OK` |
| test_stopped_beat_alarm-314 | 314 | 15:23:55 | 350.92 | 16:00:33 | 334.18 | 0 | Ran 31 tests in 2188.053s | `OK` |

All four green. `test_migrations` passes with 0135 after main's 0134 (item 2). Docker latency at each row's start: migrations 1.82 s, archmap 0.95 s, suite_integrity 1.68 s, alarm module 1.80 s. Every other row is carried (item 10). The 3.12 rows were not re-run: the brief's item 10 names 3.14, and the 3.12 rows of my third reading are carried on the same proof.

## Item 6. The saves, the record checks, KEEP-BRANCH

- `saves_check.py` over E's manifest and the hand's REC:
  - the glob matches 25 files, and lane (14) + not_carried (10) + final_maker (1) name the same 25;
  - each of the 14 lane rows' sha256 equals its file, and each door row's `last` equals the file's last line;
  - all 25 saves are their header line, one blank line and W/<writer>/FINAL.md byte for byte, in the one unit form;
  - `bad 0`.
- `[[decisions]]` rows: 0. The manifest states no opening line (`[records]` keys: door_tag, final_maker, globs, lane, not_carried).
- KEEP-BRANCH: every 9-to-40-hex token in E/out and the manifest that names a commit is on origin today. 7 are on main's ancestry, 4 on the tip's branch (`claude/stopped-beat-alarm-cure-7369`) and 3 on `claude/stopped-beat-alarm-7198` (fetched by explicit refspec; `git merge-base --is-ancestor` → yes for each). None is off origin.
- Person terms: range `a7da1b34d..330d01d33` → `person terms: NEW 0, INHERITED 0, over 127 new object(s)`. File mode over the twelve texts, the dry copy, the manifest copy and all 25 saves → `person terms: NEW 0 in 39 file(s)`. Both exit 0. The tip has not moved, so my third reading's read of the unit's lines as a reader stands: nothing names or describes a real person's private matter.

## Item 7. Anything the landings made false

I looked at:
- every hand sentence (byte-equal, item 2);
- the unit's added prose for sentences about main's state, the gate, CI, statespec, the landing engine, journeys, `test_landing_engine`, the catalogue or 0134 (a `grep -i -E` over the unit's added lines outside the map and the two test files). Its hits are migration 0135's "0134 already admits …" (still true), the operator gate in the alarm's DB-down sentences (about `require_operator`, unchanged), and the manifest's opening comment naming the landing engine;
- the register entry's lines, unchanged.
Neither landing touches what any of them describes. Nothing that was true on c6663adb0 is false on f12f9f05b.

## Item 8. The pin

The installed screen's digest is equal (item 4), and the pin file `alarm4-f12f9f05b-6f914db132b70c92.pin-4bef03384943a6ba.json` hashes to `4bef03384943a6ba…`, equal to the flag. Every run carries the line `pin: manifest sha256 4bef03384943a6ba9ddad5ff62956797c86602ebfbf5348bbec666c522f96c39 founder files 28`. Compared text by text with my third reading's runs under the 27-file pin (same texts but for item 2's generated lines): for all 15 runs, the hit rows (class, kind, file:line, length) are identical, file by file, to my third reading's (`md5` of the row lines with their corpus columns stripped: `same 15 differ 0`). No row moved from PRIOR to NEW or back.

## Item 9. The entry number and the map

See item 2 (every 57 is engine-generated; no hand sentence names the number) and item 3 (the map regenerated by the tree's own generator is byte-equal under `--check`; J4's module row is main's and stands in the merged map: 182 test-directory files, 173 matching `test*.py`).

## Item 10. Carried rows

Re-run on T: `test_migrations`, `test_archmap`, `test_suite_integrity` and the alarm module, on 3.14 (item 5). Carried, inputs unmoved, by item 1's empty `git diff --stat c6663adb0 f12f9f05b -- packages db web evals scripts …`, the unit's 19 blob-equal paths (item 3) and `git diff --quiet c6663adb0 f12f9f05b -- web` → exit 0:
- **The whole web suite** (run on main c6663adb0's merge at 13:33 IST): `Test Files  17 passed (17)`, `Tests  500 passed (500)`, by land.sh's own commands. With the fixture's row removed, FD-PM alone was red, on exactly the two `GET /api/console/beat-alarm` requests. `web/src/FrontDoor.fixture.tsx` and the unit's web files are blob-equal in both merged trees.
- **The fixture row against the real route** (c6663adb0's merge, 14:27 IST): `GET /api/console/beat-alarm` for a campus with no page and no look answered seven nulls, the fixture's row key for key.
- **On c6663adb0's merge:**
  - `test_console_route_guard`, green on 3.14 and 3.12;
  - `test_migrations` and `test_archmap` on 3.12, green;
  - `test_journey_3_failure_stale_approvals` on 3.14, `Ran 1 test in 802.304s`, `OK`.
  Its 3.12 was not established then (a host container timeout, then a gate), and is not here.
- **The probes of what the alarm does** (from my readings on ee6dc5920's merge; product paths unchanged since: `git diff --stat ee6dc5920 f12f9f05b -- packages/spine/paging.py packages/spine/page_delivery.py packages/spine/console packages/spine/api packages/spine/operations packages/spine/notify packages/spine/worker.py db web` is empty):
  - one page for the stop, on the campus's own seat, and none to another campus;
  - each send-freeze switch holds the page and nothing reaches the wire (the module's freeze witnesses);
  - the console shows no alarm row when the page cannot be raised (A3).
- **The alarm module on 3.12:** green in maker 7369's run on the merge of main 35041a28b (31 tests in 1,889 s). Between that main and this one, the diff over `packages/spine`, `db` and `web` names only main's two new journey modules and the engine's test module, none an input of the alarm module.

## Item 11. The gate this landing meets

- `git diff --name-only a7da1b34d 330d01d33 -- .github evals/run_evals.py evals/statespec_shards.py tools/landing/delegate.py | wc -l` → 0, and `git diff --quiet f12f9f05b 330d01d33 -- .github` → exit 0. The statespec leg goes to CI's shards, and since the unit adds no workflow, the polled list is main's.
- **Main's shard deal with the unit added**, run on T's 173 modules by `evals/statespec_shards.py`'s own `discover` and `partition(…, 6)`: `test_stopped_beat_alarm` joins **shard 2** (29 modules). For reference, main's `test_journey_3…` is in shard 4, `test_beat_watch` in shard 5 and #386's `test_journey_4…` in shard 6. On c6663adb0's merge the alarm module dealt into shard 1; #386's module moved the deal.
- **Main's last runs, per shard** (job wall time, `started_at` to `completed_at`, by `gh api …/actions/runs/<id>/jobs`):
  - run 43214552185 (ba43394a4, #386): shards 1-6 = 318, 631, 356, 944, 852, 679 s;
  - run 43160882887 (c6663adb0): 647, 377, 482, 980, 638, 486 s;
  - the run on f12f9f05b (43242720995) had not completed when I read it. Root's figure for #387's own run is shard 4 at 1,032 s.
  The alarm module took 1,846 to 3,447 s locally under loads of 100 to 600. What it adds to shard 2 on Linux is unknown until this landing's own CI run.

## Item 12. The host

The Docker socket's latency (the brief's `curl … /containers/json`) before my rows: 1.96 s at 15:05:57Z before the first row. During the alarm row, samples every few minutes read 0.65, 1.16, 1.40, 1.58, 1.93, 0.92, 9.72, 1.08, 3.70 and 2.13 s (W/8221/runs/docker-latency.txt). Each driver row's START line in `runs/progress.txt` records the reading at its start. The VM was saturated by the brief's measure at three samples during the alarm row; the row was green regardless, so nothing here rests on a red.

## Item 13. The date

Root dried PACKAGE 6f914db132b70c92 on 2026-11-12 IST. This report closes at 21:30:52 IST on that date, so a run and a gate today fall on the dry's date.

## Clock, waits, containers, slips

- Clock: STARTED `2026-11-12T15:03:38.722731+00:00` (20:33:38 IST); mandatory stop 22:43:38 IST.
- Gate waits: none. GATE-ACTIVE was absent at every driver check and at my own checks, and the oracle count read 0.
- Containers: only `spine-intake-test-pg-8221`, created by my rows and removed by my driver after each. `docker ps -a --filter name=8221` at close: no container (count 0).
- Slips: none of note. My clone for this reading is the main-only clone of my third reading, brought forward; the full clone of my first two readings (which held `codex/*` remote-tracking refs, disclosed in the third reading) was not used.
- Writes: W/8221 (T, scripts, runs, screens, dry output), my clone's `main` fast-forwarded, and local refs in it. Nothing was written in E, E/clone, H or another worker's folder. Nothing was pushed.

## This report under the screens

Run over every line above this section, the draft as it stood at 21:32 IST. The installed screen, `--textfile` with both pin flags, reference main f12f9f05b, cwd W/8221/screen: exit 0, the pin line present, `FAILING HITS: 5 | by class: {'PRIOR': 5} | T1 0 T2 5 | messages 0`, so NEW 0. An earlier draft had one NEW row in my own words; I reworded that sentence and printed no span. `person_terms.py --file` over this file: `person terms: NEW 0 in 1 file(s)`. Main's `carry.guard` over this text, under the save name root will give it: PASS. Lines holding a home-directory, tilde or private-temp path prefix: 0. The longest token in any heading is 53 characters. After these lines were added I ran the screen and person_terms once more over the finished file; the results are in W/8221/screen/final-check.txt.

SAFE
