*Saved verbatim from the report of maker 8297 on HR2-TELL-FIRST; nothing below this line is added or removed.*

#8297 MAKER: HR2-TELL-FIRST carried onto main, with its landing prep (COMPLETE)

## For root

- **Branch and head:** `claude/hr2-tell-first-recut-8297` at `fb52611992d317a07b88c886783b37f5878996ac` in `~/Work/libration-worktrees/hr2-tell-first-recut-8297/clone` (not pushed); M = `96f87e85cfbc617863458dd96f365486cfa01a1f`. Three commits: c1 `31265df0d` the carry with the map regenerated; c4 `ac6bac200` the manifest; c5 `fb5261199` three typed fields of the manifest re-worded.
- **The carry, by program:** the three product modules and the witness module are blob-equal to P at the head; nothing differs from P on them, so the doors' readings carry by that equality. The map differs from P's (main's map regenerated with the unit's two rows), `--check` byte-equal; every other path is M's blob; controls bite.
- **What main required:** nothing. The witness module ran green on main's fixture and five witnesses (W21f, W21g, W21h, W20c, W21c) turned red at an assertion under the unit's own sabotages on 3.12. No c2.
- **Register entry:** not owed, by program (no test's tree changes, no instrument moves); none written; no c3.
- **Basis:** `founder`, ruling 216, `exchange/RULINGS_2026-09-30.md:508`, which heads in the `**Ruling 216 — ` form (why a `## 216` search misses it). Ruling 194 heads another subject; the settlement's row and PR-194 cannot be a basis.
- **Check and dries** on main `a6c4fe3b1` (stand-ins, its engine, a draft of my save, local date 2026-11-14): (i) `CHECK: every pre-merge refusal passed for HR2-TELL-FIRST on main at a6c4fe3b1; register entry 64 is next; nothing written`; `PACKAGE 8b0995f7de15627f`; (ii) one more fictional register entry: `register entry 65 is next`, `PACKAGE 07db763d33c41bc1`. Landing message 16,594 bytes; banner 99 lines, longest 78. The final dries over the final save: COMPLETION.json.
- **Saves for you to copy into REC:** 34 history saves in W/8297/saves/ (lane 13, not_carried 21) and my own, `M-HR2-TELL-FIRST-prep-8297-report.md`, made at the close. Five writers have no save (6761, 6780, 7319: no report; 6779, 7387: drafts never returned). Door 8287's report is held back for its leading-tilde paths.
- **Copied endings:** every copied heading and ending stands exactly (5 of 5 in each dry).
- **Rows run** (one module per process, worker 8297): 54 on 3.12 and 35 on 3.14 finished; every one that is not a sabotage exits 0 with `OK`, except ['corpus-314'], classed below as a host-network error green on its re-run and at M; every sabotage row is red at an assertion. 0 rows not run, left to CI and named in "Not done".
- **Ledger rows (stale line cites, not cured):** the unit's own `ARCHITECTURE.md:1157-1172` (now 1165) at `confession.py:50`, `confession.py:1625`, `test_confession_told_first.py:4`; main's j3 module `:41` (`confession.py:1120` becomes 1141) and `:85` (`517-522` becomes 535); `test_human_act_actor.py:345` (1106, already off); `test_confession.py:2564`; `Escalations.test.tsx:181`; migrations 0097 (two) and 0101; `WIRE_GATE_CHECKLIST.md` (four). The range screen's one NEW: the quoted door tag at manifest line 96.
- **Scans at the head:** walled paths 0; the only address hits are the three commits' co-author trailer; person terms NEW 0.
- **NA-1's shared file is `packages/spine/notify/confession.py`**; this head changes it (P's blob). BC2's two heads also change it.
- **Landed since M, on origin (08:02Z):** RECORDS-GATE-ROUTE (#402, `dd62f6483`), F-2 (#403, `1a5434f90`) and a records part (#404, `a6c4fe3b1`); none touches a unit path; the both-sides set stays the map. The witness module ran green on each new main merged with the head (rows `tf-MN-*`, `tf-MN2-*`).
- **No STOP.**

## Item 1. Preflight

- Clock: W/8297/STARTED `2026-11-14T00:13:56.233626+00:00`. Mandatory stop 05:13:56Z, moved later by the gate waits (section "Gate waits").
- `date -u` / `date` at the first preflight: `Sat Nov 14 00:14:29 UTC 2026` / `Sat Nov 14 05:44:29 IST 2026`.
- `shasum -a 256 BRIEF.md`: `276340701506b080e27d747fe37c06af0c60ba7bd99d4be7a705ffc407cece17`, equal to the task's.
- `git ls-remote` (evidence/lsremote_start.txt): main `96f87e85cfbc617863458dd96f365486cfa01a1f`; `claude/c-hr2-tell-first-7364` `66cecf910596cfc25cf8e1688c9725eba3bbc3c2`; `claude/records-gate-route-8282` `73a5087fbbafcf96740a5eb7e4d17f74dc91a6c1`; `claude/banner-copies-endings-cure-8290` `c55d9c0fcabcddd4681494938cc41d31f9e8821a`; `claude/na1-prep-7001` `38c805b1aa05aaefd7fcd5d1addfe6aa6d951372`. M and P equal the brief's.
- Open pull requests at the start: `[]` (evidence/prs_start.json). GATE-ACTIVE, DRAIN and NO-NEW-WORKERS: absent at 00:14Z.
- Interpreters: `/opt/homebrew/bin/python3 --version` → `Python 3.14.3`, psycopg `3.3.4`; `W/6406/venv312/bin/python --version` → `Python 3.12.14`, psycopg `3.3.4`. Nothing written into the venv.
- `docker ps -a --format '{{.Names}}'`: no name holding 8297.
- Scan tools (sha256): push_scan.py `9e80d041a1f4b4c9…`, wall_paths.py `ec76e45ba034bf66…`, person_terms.py `2187bec73edf7ae0…`, r241_screen.py `e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf` (equal to the pin). The history reports' digests are in evidence/history.tsv (column FINAL sha256).
- Gate-wait watcher started under nohup at 00:15:38Z (gate-waits/watcher.pid, gate-waits/watch.log) before any test.

## Item 2. The stack, found (scripts/stack.py, evidence/stack.md; scripts/units_cross.py, evidence/units_cross.md)

- B = `git merge-base P M` = `029dfb7f175f6b45dd6539b794fff385b06fb052`; `git rev-list --count B..P` = 24; `B..M` = 37.
- All 593 origin `claude/*` heads fetched by one explicit refspec into a scratch bare store (s/heads.git); its ref list is byte-equal to `git ls-remote … 'refs/heads/claude/*'` (`cmp`, evidence/heads_fetched.txt). No `codex/*` ref was listed, fetched or read.
- Each of the 24 commits of B..P: not in M's ancestry, and no commit of B..M has its `git patch-id --stable` (column "same patch-id in B..M" is `-` on all 24 rows). The only origin heads containing any of them are the unit's own: `claude/c-hr2-tell-first-` 6744, 6749, 6754, 6761, 7328, 7336, 7342, 7346, 7347 and 7364, each an ancestor of P with 0 commits outside P. No stack on another unlanded head.
- Origin heads whose net change from their merge base with M touches a unit path other than the map: 63 (evidence/units_cross.md). Of these, the unit list (W/HANDOFF-PACKET-DRAFT/UNITS.tsv, sha256 `c8c2d868…`) names four as built outside main: `claude/c-hr2-tell-first-7364` (this unit); `claude/na1-prep-7001` (NA-1, `confession.py`); `claude/bc2-prep-7195` and `claude/beat-clock-2-cure-7397` (BC2, `confession.py`, and `restore_reach.py` on 7195). The other 59 are not listed there (old or superseded heads; their table is in the evidence file).

## Item 3. The carry (c1) and its proof (scripts/proofs.py, scripts/ctl.py)

- c1 `31265df0d9ea8c9cca9f73b562d942bb49d2cda7` on M: `git checkout P --` the four non-map paths, then `tools/archmap.py > ARCHITECTURE_MAP.md`; proved first on `refs/scratch/c1` (tree `0f93f57c1e26c27358c3343b235fbdabee9f79cb`), and the branch commit's tree equals it (evidence/c1.txt).
- The proof at c1 (evidence/proof_c1.txt) and at the head (evidence/proof_head.txt): (v) `B..M paths 338; B..P paths 5; both-sides set ['ARCHITECTURE_MAP.md']`; (i) `paths of B..M the unit does not touch: 337; blob at rev == blob at M: 337`; (ii) each of `confession.py`, `correction.py`, `restore_reach.py` has `B==M True` and its blob at the head equals P's (`38660b72cb6c`, `d48019c460d4`, `4a2745eb2b67`), and the new module equals P's (`5ca4019cf440`); `own paths whose B blob differs from M's: []`; (iii) `archmap --check at rev: rc 0 | archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration | committed == generated: True`; (iv) `M..rev` names exactly B..P's five paths, plus `tools/landing/manifests/hr2-tell-first.toml` at the head; `RESULT GREEN (0 red rows)`.
- Controls, each a scratch commit with one byte changed or one path added (evidence/proof_controls.txt): (i) `db_util.py` → `RED ['packages/spine/tests/db_util.py']`; (ii) `confession.py` → `RED`; (iii) the map → `archmap: ARCHITECTURE_MAP.md differs from regeneration at line 876 … RED`; (iv) an added `tools/planted_control.txt` → `(iv) … RED`. Every control rc 1.
- Root's claim derived: `git merge-tree --write-tree --name-only --merge-base B M P` exit 1, listing `ARCHITECTURE_MAP.md` alone, `CONFLICT (content): Merge conflict in ARCHITECTURE_MAP.md` (evidence/merge_tree.txt).

## Item 4. What main requires, and the sweep

**Thirty-seven landings since B** (scripts/landings.py, evidence/landings.md: every first-parent commit of B..M, its subject and the watched paths it touches, from `git diff-tree -z`). The watched set is the unit's paths, every module the four files import (by their import lines), the 22 files that import a unit module at M (by `git grep` of any `notify.<module>` or `from …notify import <module>` form), `db_util.py` and `db/migrations/`. No landing of B..M touches `packages/spine/notify/`. The ones that touch the watched set: `fe53f429b` and `116644f8e` (`console_api.py`, `console/holds.py`; the first also `store/fold.py`); the landing at row 16 of evidence/landings.md (a text made only of reserved words is held), `1268616da`, `f6fe38d00`, `96f87e85c` (`api/app.py`); `91a942c5d` (migration 0134, `api/app.py`, `statespec/model.py`, `worker.py`); `645ff2348` (`store/anchor.py`, `test_terminal_organ.py`, `worker.py`); `ee6dc5920` SUITE-SPEED and `4f1b81572` F-B1 (`db_util.py`; F-B1 also migration 0135); and the map in many. Each is read as a fact; the runs below are the proof.

**The witness module on main's fixture, 3.12 first** (runs on T = c1 = M plus the carry, whose fixture `db_util.py` is main's, sha256 `43a07e07…`):
- `tf-V`: `Ran 41 tests in 374.769s`, `OK` (Python 3.12.14).
- `sab-m01-V` (door 7359's m01, `sabs/m01.diff` sha256 `58cf3de3d37d1fb9…`, `git apply --check` rc 0, applied in SB, restored after, `confession.py` back to `38660b72cb6c…`, porcelain 0): `Ran 3 tests in 44.090s`, `FAILED (failures=3)`: W21f, W21g and W21h each `FAIL` at `test_confession_told_first.py:2181 in _admitted`, `AssertionError: the recalled prior walled its correction: …`.
- `sab-a066-V` (maker 7364's a066, sha256 `ed3b6bcbf4a5561e…`, the guard's `withdrawn` clause struck): `Ran 1 test in 36.810s`, `FAILED (failures=1)`: W20c `FAIL` at `:1788 in _confessed_again`, `AssertionError: 409 != 200`.
- `sab-c002-V` (maker 7364's c002, sha256 `51aced8fcbf80713…`, `armed` narrowed to a `pending` item): `Ran 1 test in 39.900s`, `FAILED (failures=1)`: W21c `FAIL` at `:2002`, `AssertionError: ValueError not raised`.
- The same three sabotages on 3.14 (rows `sab-m01-314`, `sab-a066-314`, `sab-c002-314`): the same witnesses `FAIL` (`FAILED (failures=3)`, `(failures=1)`, `(failures=1)`). Door 8287's single-row mutant (`sabs/own.diff`, sha256 `7c4d48f02a91ae84…`) on 3.12 (`sab-own-V`): `Ran 3 tests`, `FAILED (failures=1)`, W21h alone `FAIL`, W21f and W21g `ok`. Every sabotage row ends with `confession.py` restored to `38660b72cb6c…` and SB's porcelain 0 (7 of 7 run files).
- So the module is not blind on main's fixture: the three newest witnesses and two older ones (W20c, W21c) each turn red at an assertion under the unit's own sabotage on that tree. `test_suite_integrity` and `test_db_template`: rows `integrity-V`, `dbtemplate-V` below.
- Nothing failed at c1, so main required no change: there is no c2.

**Door 8287's note (a): line cites into the three product modules** (scripts/cites.py over `git grep` at M with the walled paths excluded, evidence/cites_raw.txt, evidence/cites.md). 200 cites; by class and status: history 146 MOVES, 17 SAME, 3 CHANGED-BY-UNIT, 20 not the unit's module; live files 12, every one MOVES, none a test reading a line number as data (each sits in a comment or docstring, read by hand at its line). The live rows, each a ledger row for root, not cured (other units' bytes):

| file:line at M | cite | what it names at M | line at the head |
|---|---|---|---|
| `packages/spine/tests/test_journey_3_failure_stale_approvals.py:41` | `confession.py:1120` | the lease's `pg_advisory_lock` statement | 1141 |
| `packages/spine/tests/test_journey_3_failure_stale_approvals.py:85` | `confession.py:517-522` | the `spine.audiences` INSERT | 535 |
| `packages/spine/tests/test_human_act_actor.py:345` | `confession.py:1106` | the autocommit refusal (already off at M, door 8287's note) | 1127 |
| `packages/spine/tests/test_confession.py:2564` | `confession.py:167-183` | the named-harm inclusion's reasons | 185 |
| `web/src/console/Escalations.test.tsx:181` | `restore_reach.py:455` | the `channel_failed` writer | 505 |
| `db/migrations/0097_one_rail_item_per_notice.sql:35` | `confession.py:1270` | a comment of the boundary | 1291 |
| `db/migrations/0097_one_rail_item_per_notice.sql:93` | `confession.py:322` | the impact seal's comment | 340 |
| `db/migrations/0101_the_quarantine_learns_who_put_a_report_back.sql:73` | `restore_reach.py:152` | the refusals before any task | 155 |
| `WIRE_GATE_CHECKLIST.md:261` | `confession.py:563-568` | the confession's urgency arguments | 581 |
| `WIRE_GATE_CHECKLIST.md:261` | `confession.py:897-907` | the suppression comment | 918 |
| `WIRE_GATE_CHECKLIST.md:263` | `restore_reach.py:349` | `_OBLIGATION_SURVIVES` | 395 |
| `WIRE_GATE_CHECKLIST.md:264` | `restore_reach.py:430-432` | the details loop | 480 |

**Door 8287's note (b): the fixture digest.** `ef0a37a89084…` and `a7666631f1af…` are the git blob ids of `packages/spine/tests/db_util.py` at P and at M (and at the head, which does not change it). What reads the file: every database test module (`from packages.spine.tests import db_util`). What pins it: `tools/stranger_sources.json:13` binds its sha256, `43a07e07b153de939a3c337f1c2445f8a8bc15512a37db5d05bf65b189ec9ace`, which equals the sha256 of the file at M and at the head (evidence printed by `git show … | shasum -a 256`); the check that reads the binding is the stranger contract (`tools/stranger.py`, `test_stranger`). The head moves neither the file nor the binding.

**The sweep** (scripts/sweep.py, evidence/sweep.md: the unit's added lines, joined wrap-safe after comment prefixes are stripped). The four paths are blob-equal P..head. Five `path:line` cites: `exchange/SETTLEMENT-2026-10-01.md:141` TRUE (the HR-1, HR-2 row); `send.py:736` TRUE (the queued row's VALUES); `ARCHITECTURE.md:1157-1172` three times (`confession.py:50`, `confession.py:1625`, `test_confession_told_first.py:4`): the cited block moved to 1165 at the head (main's `ARCHITECTURE.md` gained lines since B): STALE line number, a ledger row. The claim words: of 69 hits, the code's `now`/`NOW` identifiers aside, three say "at this base": `confession.py:56-59` (the census's classes, and `console_api.py::console_card_notices` needing no session) — TRUE at the head: the route's signature at M takes no session dependency (`def console_card_notices(card_id: uuid.UUID)`, `console_api.py:984` at M) and the told-first module's fence witnesses, which name that route public, ran green on T; `correction.py:28` (the census measured no outward surface) — STALE-DATED, written under its dated heading; `test_confession_told_first.py:525` (no harm-correction leg is deferred) — TRUE: no landing of B..M touches `packages/spine/notify/`. No FALSE sentence.

**Words a member reads.** scripts/strings_diff.py (evidence/strings_diff.txt) lists every string constant the head adds to or removes from the three product modules (docstrings aside): 42 values, all SQL fragments, dictionary keys and the existing reason tokens moved from `correction.py` into `confession.py` (`last_inch_open`, `no_last_inch`, `never_sent`, `unreached`, `reach_unreadable`), plus `'withdrawn'` in the guard. No notice, reply or page string; the list of member-read words P changes is empty, so no door report is cited for one, and nothing differs from P here.

## Item 5. No assertion lost or weakened (scripts/assert_all.py, scripts/funcs.py)

- M → head over every test module (evidence/asserts_M_head.txt): `test modules at A: 175 (byte-equal at B: 175; changed: 0) | assert claims at A: 14207 | unmatched at B: 0`. Control: a planted flip of one constant in a scratch copy reads `UNMATCHED … test_ac10_crash_replay.py (planted scratch copy) … line 696` and `control on packages/spine/tests/test_ac10_crash_replay.py: RED (bites)`.
- P → head over the unit's module (evidence/asserts_P_head.txt): `test modules at A: 1 (byte-equal at B: 1; changed: 0) | assert claims at A: 265 | unmatched at B: 0`.
- Functions that differ M → head (evidence/funcs_M_head.txt): `confession.py` 4 (`_authorize_under_the_lease`, `authorize_confession_send`, `confession_reach`, `confession_told_first`), `correction.py` 2 (`_reach_holds`, `correction_holds`), `restore_reach.py` 1 (`derive_unreached`), and the new module's 107. Each is equal to P's, because each of the four files is blob-equal to P at the head (item 3 (ii)); `_reach_holds` is absent at both P and the head.

## Item 7. The register entry: not owed (scripts/register_owed.py, evidence/register_owed.txt)

`(a) test modules at M: 175; test functions or methods whose tree differs at the head or is gone: 0 []`; `(b) … under an instrument root or the register: []`; `(c) evals/check_landing.py lines naming the register: []; test-module lines at M naming it: 35` (all in `test_landing_engine.py`'s own fixtures, two comments elsewhere); `(d) skip markers over the test modules: at M 24, at the head 24`; `NOT OWED by this program`. The engine requires no entry (`tools/landing/checks.py` `deps` reads the register only to refuse a duplicate). So no c3, no `register-append` row and no `checker_moves` beyond "None".

## Item 8. The manifest (c4, c5), check and the dries

- `tools/landing/manifests/hr2-tell-first.toml` at the head, in the form of `rp-1-recut.toml`, `bare-help-danger.toml` and `fd1-recut.toml`, every field `tools/landing/manifest.py` `load` requires. `[unit]`: id `HR2-TELL-FIRST`, `tip = "self"`, base M, branch this branch. `[merge]`: one row, the map, `regenerate-map`, `clean_ok = true` (the both-sides set is the map alone, item 3 (v)). No `[[decisions]]` row: neither `manifest.py` nor `checks.py` requires one for this unit (`checks.cites` reads a decision's cite only when one is typed), and neither has a member-words field.
- **The basis: `founder`, ruling 216.** By the engine's own heading rule (`tools/landing/manifest.py` `rulings_at`, run by scripts/rulings_where.py at M), ruling 216 heads `exchange/RULINGS_2026-09-30.md:508` in the form `**Ruling 216 — `; a search for `## 216` cannot find it, which is why root did not. Its chosen option puts a corrected notice's original words behind the people it harmed being told first, and its hand's reading names this unit's guard by name. Ruling 194 heads `:444` with another subject (the stranger-source re-binding), which is why the unit's words struck it; the settlement's row `exchange/SETTLEMENT-2026-10-01.md:141` (HR-1, HR-2, citing 183 and PR-194) and `PR-194` (`exchange/PRESUMED_RULINGS.md:1952`) are no ruling a rulings file heads, so the engine cannot take them as a basis or list them. `[basis].date` is the rulings file's date, `2026-09-30`, as `checks.cites` requires. The statement is in my own words; its first wording carried three runs the installed screen classed NEW, re-worded in c5 (below).
- `[unit].rulings = "216 183 131 100 213 241"`, derived by scripts/rulings_named.py (evidence/rulings_named.txt): the unit's added words name rulings 100, 131, 183, 194, 213 and 216 (and `PR-194`); its messages name 100, 131, 183, 194, 213, 216 and 241. 194 is left out (a struck cite, another subject at its heading, the precedent `bare-help-danger.toml`'s rule for ruling 19); 241 is in for the screens; no register entry, so not 235 or 286. Each cite's opening verified on M by program (evidence/cites_verified.txt): all six `OK`.
- **A57 by A53.4.** The founder's A53.4 is W/STREAMS/DECISIONS.md, the entry headed `2026-11-09 23:21 IST — A53.4` (line 1420 when read at 00:40Z). Main's rulings files do not hold it as a numbered ruling by my search (`git grep A53` over `exchange/RULINGS_*.md` at M: nothing); main's ruling 371 (`exchange/RULINGS_2026-11-11.md:112`, "Build order") names the stranded notice among the go-live blockers. The manifest cites neither.
- Commits: c4 `ac6bac20021daafeabdd618cf7a0b07285d0b6f9` added the manifest; c5 `fb52611992d317a07b88c886783b37f5878996ac` re-worded `[basis].statement` and two `what` fields, the lines the installed screen classed NEW in range mode at c4 (evidence/scans-c4/r241-range.txt: `NEW` 6 at manifest lines 55, 69, 75 and one quoted id at 96); at c5 the range reads `FAILING HITS: 18 | by class: {'NEW': 1, 'PRIOR': 17}`, the one NEW the quoted door tag `"HR2-TELL-FIRST"` the engine requires (a wording point for root's ledger). Each commit proved on a scratch ref first, its tree equal (evidence/c4.txt, evidence/c5.txt).
- Interim dries (stand-in tips carrying the manifest, main's engine, M): `pre1` and `pre2`, each `check` exit 0 `CHECK: every pre-merge refusal passed for HR2-TELL-FIRST on main at 96f87e85c; register entry 62 is next; nothing written`; pre2 `PACKAGE 51a86607d325a28d`, landing message 16,614 bytes, 99 banner lines, longest 78.

**The dries on the main of the hour.** Main moved three times while I worked (item 8's re-measure, below). Under the engine of each main (an archive of that main's `tools/landing`), on stand-ins of my own (scripts/drystand.py: bare origins whose objects come from my clone, the branch at the head, the stand-in hand a byte copy of REC plus the 34 saves plus a DRAFT of my own save), local date 2026-11-14 for every dry:
- On `dd62f6483` (dries/n1.log): (i) `check` exit 0, `CHECK: every pre-merge refusal passed for HR2-TELL-FIRST on main at dd62f6483; register entry 63 is next; nothing written`; `dry` exit 0, `PACKAGE 357858a7327b20cf`; (ii) on that main plus one `land:` commit appending a fictional register entry: `check` exit 0 (`register entry 64 is next`), `PACKAGE 14beb8263166d532`; landing message 16,595 bytes each; clone porcelain 0 after each.
- On `1a5434f90` (dries/n2.log, 03:16:59Z):
  - (i) `check` exit 0: `CHECK: every pre-merge refusal passed for HR2-TELL-FIRST on main at 1a5434f90; register entry 64 is next; nothing written`. `dry` exit 0: `DRY RUN — nothing written in <clone>. Would insert 99 banner lines + 1 blank at fix_plan.md line 19, directly under the Now anchor (longest line 78); would append the six-line entry after the log's line 1939. The code PR: its diff, measured as the CI door measures it, is 203,878 bytes, against the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it. The records lane: 13 reports in 2 part(s).` and `PACKAGE dbe947c451a686e4 — the texts are in <S>/n2/out-i-main; the signing door's report must quote this line.` Landing message 16,594 bytes; banner 99 lines, longest 78; clone porcelain 0 after.
  - (ii) the stand-in main `d912456b7` (1a5434f90 plus one fictional register entry): `check` exit 0, `CHECK: every pre-merge refusal passed for HR2-TELL-FIRST on main at d912456b7; register entry 65 is next; nothing written`; `dry` exit 0, the same DRY RUN line, `PACKAGE 3c9e86a5692cde52`; landing message 16,594 bytes; banner 99 lines, longest 78; porcelain 0 after.
- **On `a6c4fe3b1`, the main of the hour after my resume** (dries/n3.log, local date 2026-11-14, 13:33 IST):
  - (i) `check` exit 0: `CHECK: every pre-merge refusal passed for HR2-TELL-FIRST on main at a6c4fe3b1; register entry 64 is next; nothing written`. `dry` exit 0: `DRY RUN — nothing written in <clone>. Would insert 99 banner lines + 1 blank at fix_plan.md line 19, directly under the Now anchor (longest line 78); would append the six-line entry after the log's line 1945. The code PR: its diff, measured as the CI door measures it, is 201,673 bytes, against the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it. The records lane: 13 reports in 2 part(s).` and `PACKAGE 8b0995f7de15627f — the texts are in <S>/n3/out-i-main; the signing door's report must quote this line.` Landing message 16,594 bytes; banner 99 lines, longest 78; clone porcelain 0 after.
  - (ii) the stand-in main `2f3e72d57` (a6c4fe3b1 plus one fictional register entry): `check` exit 0, `CHECK: every pre-merge refusal passed for HR2-TELL-FIRST on main at 2f3e72d57; register entry 65 is next; nothing written`; `dry` exit 0, the same DRY RUN line, `PACKAGE 07db763d33c41bc1`; landing message 16,594 bytes; banner 99 lines, longest 78; porcelain 0 after.
- These pin a draft of my save (`FINAL MAKER: … at sha256 7a245f851ac0be51, pinned at this dry run`). The close (scripts/close.py, after this file's last byte) makes the final save and dries (i) and (ii) again on the main of that minute over it: its lines are in W/8297/COMPLETION.json and dries/final.log, and root dries again over the final save before the signing reading.
- Main re-measured (`git ls-remote`): at the start `96f87e85c`; at 01:59Z `dd62f6483` (RECORDS-GATE-ROUTE, #402); at 03:15Z `1a5434f90` (F-2, #403); at 08:02Z `a6c4fe3b10a12baf7d8d515a20b13a8c99cd4fec` (#404, a records part: 76 paths under `evidence/` and one under `session/`, by `git diff --name-only 1a5434f90 a6c4fe3b1`), no pull request open (evidence/lsremote_resume.txt). By the two name lists, NUL-separated (evidence/names_M_N3.txt, 118 paths; evidence/names_M_head.txt, 6 paths), the both-sides set M..a6c4fe3b1 against M..head is `ARCHITECTURE_MAP.md` alone: no landing since M changed one of the unit's four paths. F-2 changes the map, so the both-sides set is still the map alone (`git merge-tree --write-tree --name-only` against `1a5434f90` and against `a6c4fe3b1`: exit 1, `ARCHITECTURE_MAP.md` alone, evidence/merge_tree_n2.txt, evidence/merge_tree_n3.txt), which the manifest's row regenerates. `merge-base` of each new main and the head is M, so `[unit].base` stands. On a scratch merge of the head into each new main (s/MN, s/MN2; the map regenerated in MN2 and `--check` byte-equal), the witness module ran whole (rows `tf-MN-*` and `tf-MN2-*` below). On `a6c4fe3b1` merged with the head (s/MN3) the regenerated map is byte-equal to MN2's and `--check` reads `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (evidence/mn3_archmap.txt); the generator's output there differs from the head's committed map, because main's map moved, and the manifest's `regenerate-map` row writes it at landing, so the branch (based on M) keeps M's regenerated map. #404 changes no file the witness module reads, so the MN2 rows stand for that main.

**The banner's copied endings** (scripts/endings.py over each dry's `banner-wrapped.txt`, each line's `> ` taken off and the lines joined by one space, and over `land-msg.txt`): in every dry (pre1, pre2, n1 i and ii, n2 i and ii, n3 i and ii; evidence/endings_all.txt and the n3 runs) `COPIES 5; NOT STANDING 0`: the banner copies door 7337's and door 7372's opening line and ending `REFUSED`; the landing message copies those two and door 7348's ending `SAFE`; each heading and each ending stands exactly against the save's own first and last lines. The signing door's placeholder is filled at run.

## Item 9. Saves of the unit's whole history

- **Found, not taken from the brief**: every W folder whose BRIEF.md's first three lines name the unit (evidence/history_briefs.txt) is the same set of workers that W/STREAMS/C/LEDGER.md (38 lines naming the unit) and W/STREAMS/L/LEDGER.md (1) name beside it: 39 writers besides me. The brief names 23 of them by number; the other 16, by program (evidence/history_vs_root.txt): makers 6764, 7301, 7311, 7319, 7320; checks 6770, 6784, 7330, 7337, 7343; doors 6779, 6780, 7340, 7341, 7344, 7345 (the brief points to the ledger for the earlier rounds' checks and doors). The register (W/6319/REGISTER-2026-11-10.tsv) has 7 rows on the unit (one row and six corrections) and names no writer outside this set.
- **Returned or not**: a report is saved only when its FINAL.md and its COMPLETION.json both exist. Not saved: maker 6761 (stopped by root, no report; its next issue 6764 holds the round), maker 7319 (no report), door 6779 (a draft ending `PENDING`, never returned), door 6780 (no report), door 7387 (a draft, died with no report: named, nothing saved). Check 7339: a draft at 15:17 IST on 2026-11-10 (DECISIONS), it later returned (its FINAL.md ends `SAFE`, COMPLETION.json present; DECISIONS 2026-11-10 20:10 IST names "fresh check 7339 SAFE"), so it is saved.
- 34 saves under W/8297/saves/, each written once with `open(…, 'xb')` and read back equal to the unit-form header, one empty line and the FINAL.md bytes (evidence/mksaves.txt); no save of this unit was in REC to carry. scripts/savecheck.py: `SAVES 34 FAIL 0`; control (one byte planted in a scratch copy of `DOOR-HR2-TELL-FIRST-bypass-r6-8287.md`): `cmp DIFFERS`, `SAVES 1 FAIL 1 (control)`.
- **Placement by the lane test** (scripts/lane.py, main's engine `carry.report`/`carried_bytes`/`guard`, and my copy of the installed screen with its reference set to M, sha256 `5094f9456e50c69d…`, the one-line change from `e712834801a0dfbe…`; evidence/lane.txt): lane 13, not_carried 21, each not_carried row with the classes the test found in its bytes (a NEW run, a refused person-data string, a leading-tilde or temporary-folder path). Door 8287's report is held back for its leading-tilde paths. No save is held back for its verdict; two carried checks end REFUSED (7337, 7372) and the engine's banner names them by heading and last line.
- My own save, `M-HR2-TELL-FIRST-prep-8297-report.md`, is made at the close from this file's final bytes (`at-dry`).

The table (scripts/history_table.py, evidence/history_table.md; a head column of `-` means the title names none in the 9-character form: door 8287 read P, `66cecf910`, by its own report):

| worker | role | vantage | heads its brief's title names (9-character form) | last line (first 48 characters) | returned | save | placed |
|---|---|---|---|---|---|---|---|
| 6744 | maker | maker | 029dfb7f1 | - **Not established.** (1) The related suites at | yes | M-HR2-TELL-FIRST-6744-report.md | not_carried |
| 6749 | maker | maker | 8c95b8452 | - **Not established.** (1) The 22-module set at  | yes | M-HR2-TELL-FIRST-r2-6749-report.md | lane |
| 6754 | maker | maker | 665f2ec11 | - **Anything not established:** (1) Run B at thi | yes | M-HR2-TELL-FIRST-r3-6754-report.md | lane |
| 6761 | maker | maker | 8110b44e6 | NO FINAL.md | no report | none | - |
| 6764 | maker | maker | 8110b44e6 | - **Not established by this round:** anything CI | yes | M-HR2-TELL-FIRST-r4-6764-report.md | lane |
| 6770 | door | precheck | 8110b44e6,029dfb7f1,029dfb7f1 | SAFE | yes | DOOR-HR2-TELL-FIRST-precheck-6770.md | not_carried |
| 6779 | door | ordinary | 8110b44e6,029dfb7f1 | PENDING | draft, not returned | none | - |
| 6780 | door | bypass | 8110b44e6,029dfb7f1 | NO FINAL.md | no report | none | - |
| 6784 | door | precheck | 8110b44e6 | SAFE | yes | DOOR-HR2-TELL-FIRST-precheck-r2-6784.md | not_carried |
| 6792 | door | ordinary | 8110b44e6,029dfb7f1 | REFUSED | yes | DOOR-HR2-TELL-FIRST-ordinary-6792.md | not_carried |
| 6793 | door | bypass | 8110b44e6,029dfb7f1 | REFUSED | yes | DOOR-HR2-TELL-FIRST-bypass-6793.md | not_carried |
| 7301 | maker | maker | 8110b44e6 | 'docker rm -f -v spine-intake-test-pg-7301 spine | yes | M-HR2-TELL-FIRST-r5-7301-report.md | lane |
| 7311 | maker | maker | 4986bdae6 | ''' | yes | M-HR2-TELL-FIRST-r6-7311-report.md | lane |
| 7319 | maker | maker | 4986bdae6 | NO FINAL.md | no report | none | - |
| 7320 | maker | maker | 4986bdae6 | ''' | yes | M-HR2-TELL-FIRST-r7-7320-report.md | not_carried |
| 7328 | maker | maker | 4986bdae6 | ''' | yes | M-HR2-TELL-FIRST-r8-7328-report.md | not_carried |
| 7330 | door | precheck | 4986bdae6,029dfb7f1 | SAFE | yes | DOOR-HR2-TELL-FIRST-precheck-r3-7330.md | not_carried |
| 7332 | door | ordinary | 4986bdae6,029dfb7f1 | REFUSED | yes | DOOR-HR2-TELL-FIRST-ordinary-r2-7332.md | not_carried |
| 7333 | door | bypass | 4986bdae6,029dfb7f1 | REFUSED | yes | DOOR-HR2-TELL-FIRST-bypass-r2-7333.md | not_carried |
| 7336 | maker | maker | 4986bdae6 | - **This report's own screen** (root's instrumen | yes | M-HR2-TELL-FIRST-r9-7336-report.md | lane |
| 7337 | door | precheck | a38309262,029dfb7f1 | REFUSED | yes | DOOR-HR2-TELL-FIRST-precheck-r4-7337.md | lane |
| 7338 | door | precheck | a38309262,029dfb7f1 | REFUSED | yes | DOOR-HR2-TELL-FIRST-precheck-r5-7338.md | not_carried |
| 7339 | door | precheck | a38309262 | SAFE | yes | DOOR-HR2-TELL-FIRST-precheck-r6-7339.md | not_carried |
| 7340 | door | ordinary | a38309262,029dfb7f1 | REFUSED | yes | DOOR-HR2-TELL-FIRST-ordinary-r3-7340.md | not_carried |
| 7341 | door | bypass | a38309262,029dfb7f1 | REFUSED | yes | DOOR-HR2-TELL-FIRST-bypass-r3-7341.md | not_carried |
| 7342 | maker | maker | a38309262 | - The Bash tool reported one command (the second | yes | M-HR2-TELL-FIRST-r10-7342-report.md | lane |
| 7343 | door | precheck | 62aba6d13 | SAFE | yes | DOOR-HR2-TELL-FIRST-precheck-r7-7343.md | not_carried |
| 7344 | door | ordinary | 62aba6d13,029dfb7f1 | REFUSED | yes | DOOR-HR2-TELL-FIRST-ordinary-r4-7344.md | not_carried |
| 7345 | door | bypass | 62aba6d13,029dfb7f1 | REFUSED | yes | DOOR-HR2-TELL-FIRST-bypass-r4-7345.md | not_carried |
| 7346 | maker | maker | 62aba6d13 | INCOMPLETE | yes | M-HR2-TELL-FIRST-r11-7346-report.md | lane |
| 7347 | maker | maker | a50f329de | COMPLETE | yes | M-HR2-TELL-FIRST-r12-7347-report.md | lane |
| 7348 | door | precheck | 4233faa4d | SAFE | yes | DOOR-HR2-TELL-FIRST-precheck-r8-7348.md | lane |
| 7359 | door | ordinary | 4233faa4d,029dfb7f1 | REFUSED | yes | DOOR-HR2-TELL-FIRST-ordinary-r5-7359.md | not_carried |
| 7360 | door | bypass | 4233faa4d,029dfb7f1 | REFUSED | yes | DOOR-HR2-TELL-FIRST-bypass-r5-7360.md | not_carried |
| 7364 | maker | maker | 4233faa4d | 03:46:53Z: no process of mine running (no 'run.s | yes | M-HR2-TELL-FIRST-r13-7364-report.md | lane |
| 7372 | door | precheck | 66cecf910 | REFUSED | yes | DOOR-HR2-TELL-FIRST-precheck-r9-7372.md | lane |
| 7386 | door | ordinary | 4233faa4d,029dfb7f1 | REFUSED | yes | DOOR-HR2-TELL-FIRST-ordinary-r6-7386.md | not_carried |
| 7387 | door | bypass | 4233faa4d,029dfb7f1 | [[CLEANUP]] | draft, not returned | none | - |
| 8287 | door | bypass | - | SAFE | yes | DOOR-HR2-TELL-FIRST-bypass-r6-8287.md | not_carried |

writers 39; saves 34; placed lane 13, not_carried 21

## Item 6. The owed rows

**The module list, found by search** (scripts/search.py with this unit's patterns, scripts/patterns.txt; raw output evidence/search/ at c1 and evidence/search-head/ at the head; the class lists equal at both): 176 test modules read; 44 class A (they import a changed module, name a changed path, or walk a tree that reaches one), 48 class B (they reach a changed module only through other modules). (a) the test modules importing a module that holds a function differing M → head, any import form (evidence/funcs_M_head.txt): `test_ac10_crash_replay`, `test_cascade_wire`, `test_confession`, `test_confession_told_first`, `test_console_escalations`, `test_console_text_boundary`, `test_correction`, `test_full_loop_rehearsal`, `test_lifecycle`, `test_policy_floors`, `test_reason_visible`, `test_restore_reach`, `test_revoked_during_hold`, `test_stop_during_hold`, `test_terminal_organ`, `test_verification`, `test_walked_reach`. (b) the modules that read or scan a changed path, the map's reader and the walkers that reach the manifest among them: the rest of class A. Compared with what check 7372 and doors 7386 and 8287 ran (evidence/modlist_compare.txt): they ran 16 modules; three of those are not in my class A, `test_console_route_guard` (class B), `test_gate_shards` (its walk goes through `statespec_shards.discover()`, which my search does not resolve; check 7372 read it by hand) and `test_pii`; I added all three to my queue. My class A holds 31 modules they did not run: their search covered the new test module's path only, mine also the three product modules, the map and the manifest. `web/` and the API routes: `git diff --name-only M <head>` names no path under `web/` and none under `packages/spine/api/`, so no route is added, removed or moved.

**Order run** (one queue, scripts/queue.py and scripts/runner.py, one module per process, worker 8297; the runner reads the 12-process ceiling, the oracle count and GATE-ACTIVE before each row, takes the Docker probe, and stops its row when the marker appears): the witness module and its sabotages on 3.12 at c1; then `test_suite_integrity`, `test_db_template`, main's j3 module, `test_tenancy_guard`, `test_archmap` and the rest of (a) on 3.12 at c1 (T); then (b) on 3.12 at the head (TH); then 3.14 at the head. T is c1 and TH the head: `git diff --name-only c1 head` names the manifest alone, and the rows at c1 are modules that do not read it; the manifest's readers (the tree walkers of class A) ran at TH.

**The one red, classed.** `corpus-314` (TH, 04:59:12Z-05:01:22Z) ended `FAILED (errors=1)`: one test, `test_corpus.TheStructuralMode.test_the_LIVE_seam_WIRES_HIS_BUILDER_and_STILL_CANNOT_LEAVE_THIS_BOX`, raised `socket.gaierror: [Errno 8] nodename nor servname provided, or not known` from `getaddrinfo` (a name lookup); the laptop lost its network at about that hour (root's message). By the test rule's classing: `corpus-314-rerun`, the same module at the head, `Ran 53 tests in 140.298s`, `OK`; `corpus-314-M`, at M (TM), `Ran 53 tests in 91.212s`, `OK`; and `corpus-V` at the head was `OK`. Not the unit's: a host-network error, green on its re-run.

The rows, generated from runs/rows.log and each row's run file (scripts/rows_table.py; the `Ran` and verdict lines are the run file's own, exit status from the runner's `wait`):

| row | interpreter | tree | window (UTC) | unittest procs at start | Docker probe | exit | Ran | result |
|---|---|---|---|---|---|---|---|---|
| tf-V | Python 3.12.14 | T (c1) | 2026-11-14T00:24:17Z..2026-11-14T00:30:37Z | 2 | 0.157005s | 0 | `Ran 41 tests in 374.769s` | `OK` |
| sab-m01-V | Python 3.12.14 | SB (c1 + sabotage) | 2026-11-14T00:30:38Z..2026-11-14T00:31:28Z | 1 | 0.104269s | 1 | `Ran 3 tests in 44.090s` | `FAILED (failures=3)` |
| sab-a066-V | Python 3.12.14 | SB (c1 + sabotage) | 2026-11-14T00:31:28Z..2026-11-14T00:32:08Z | 1 | 0.090997s | 1 | `Ran 1 test in 36.810s` | `FAILED (failures=1)` |
| sab-c002-V | Python 3.12.14 | SB (c1 + sabotage) | 2026-11-14T00:32:09Z..2026-11-14T00:32:59Z | 1 | 0.126776s | 1 | `Ran 1 test in 39.900s` | `FAILED (failures=1)` |
| integrity-V | | | 2026-11-14T00:33:00Z..2026-11-14T00:33:40Z | | | stopped | | STOPPED for GATE-ACTIVE; run again |
| integrity-V | | | 2026-11-14T00:34:11Z..2026-11-14T00:35:01Z | | | stopped | | STOPPED for GATE-ACTIVE; run again |
| integrity-V | Python 3.12.14 | T (c1) | 2026-11-14T00:58:32Z..2026-11-14T01:01:12Z | 3 | 0.064523s | 0 | `Ran 6 tests in 158.573s` | `OK` |
| dbtemplate-V | Python 3.12.14 | T (c1) | 2026-11-14T01:01:12Z..2026-11-14T01:09:53Z | 3 | 0.055266s | 0 | `Ran 17 tests in 513.793s` | `OK` |
| journey_3_failure_stale_approvals-V | Python 3.12.14 | T (c1) | 2026-11-14T01:09:53Z..2026-11-14T01:10:43Z | 2 | 0.081635s | 0 | `Ran 1 test in 42.252s` | `OK` |
| tenancy_guard-V | Python 3.12.14 | T (c1) | 2026-11-14T01:10:44Z..2026-11-14T01:11:24Z | 3 | 0.081480s | 0 | `Ran 11 tests in 35.670s` | `OK` |
| archmap-V | Python 3.12.14 | T (c1) | 2026-11-14T01:11:24Z..2026-11-14T01:11:44Z | 3 | 0.070775s | 0 | `Ran 13 tests in 14.215s` | `OK` |
| confession-V | Python 3.12.14 | T (c1) | 2026-11-14T01:11:45Z..2026-11-14T01:12:35Z | 3 | 0.098366s | 0 | `Ran 53 tests in 44.910s` | `OK` |
| correction-V | Python 3.12.14 | T (c1) | 2026-11-14T01:12:35Z..2026-11-14T01:13:15Z | 3 | 0.062249s | 0 | `Ran 7 tests in 33.760s` | `OK` |
| restore_reach-V | Python 3.12.14 | T (c1) | 2026-11-14T01:13:16Z..2026-11-14T01:14:06Z | 3 | 0.083315s | 0 | `Ran 16 tests in 39.691s` | `OK` |
| lifecycle-V | Python 3.12.14 | T (c1) | 2026-11-14T01:14:07Z..2026-11-14T01:15:17Z | 3 | 0.116630s | 0 | `Ran 35 tests in 62.057s` | `OK` |
| full_loop_rehearsal-V | Python 3.12.14 | T (c1) | 2026-11-14T01:15:17Z..2026-11-14T01:16:17Z | 3 | 0.105725s | 0 | `Ran 1 test in 50.312s` | `OK` |
| cascade_wire-V | Python 3.12.14 | T (c1) | 2026-11-14T01:16:18Z..2026-11-14T01:17:08Z | 2 | 0.102837s | 0 | `Ran 11 tests in 44.941s` | `OK` |
| reason_visible-V | Python 3.12.14 | T (c1) | 2026-11-14T01:17:09Z..2026-11-14T01:18:19Z | 2 | 0.147741s | 0 | `Ran 22 tests in 58.375s` | `OK` |
| verification-V | Python 3.12.14 | T (c1) | 2026-11-14T01:18:20Z..2026-11-14T01:24:30Z | 4 | 0.219685s | 0 | `Ran 47 tests in 364.551s` | `OK` |
| terminal_organ-V | Python 3.12.14 | T (c1) | 2026-11-14T01:24:31Z..2026-11-14T01:25:41Z | 3 | 0.114910s | 0 | `Ran 28 tests in 58.308s` | `OK` |
| walked_reach-V | Python 3.12.14 | T (c1) | 2026-11-14T01:25:41Z..2026-11-14T01:26:31Z | 3 | 0.098224s | 0 | `Ran 7 tests in 45.307s` | `OK` |
| console_escalations-V | Python 3.12.14 | T (c1) | 2026-11-14T01:26:32Z..2026-11-14T01:27:22Z | 3 | 0.078156s | 0 | `Ran 16 tests in 46.867s` | `OK` |
| console_text_boundary-V | Python 3.12.14 | T (c1) | 2026-11-14T01:27:22Z..2026-11-14T01:28:13Z | 3 | 0.098068s | 0 | `Ran 8 tests in 41.966s` | `OK` |
| policy_floors-V | Python 3.12.14 | T (c1) | 2026-11-14T01:28:13Z..2026-11-14T01:28:53Z | 3 | 0.089283s | 0 | `Ran 5 tests in 35.767s` | `OK` |
| ac10_crash_replay-V | | | 2026-11-14T01:28:54Z..2026-11-14T01:32:44Z | | | stopped | | STOPPED for GATE-ACTIVE; run again |
| ac10_crash_replay-V | Python 3.12.14 | T (c1) | 2026-11-14T01:39:15Z..2026-11-14T01:43:55Z | 2 | 0.029511s | 0 | `Ran 17 tests in 270.103s` | `OK` |
| revoked_during_hold-V | Python 3.12.14 | T (c1) | 2026-11-14T01:43:56Z..2026-11-14T01:44:26Z | 2 | 0.045473s | 0 | `Ran 7 tests in 28.111s` | `OK` |
| stop_during_hold-V | Python 3.12.14 | T (c1) | 2026-11-14T01:44:26Z..2026-11-14T01:45:06Z | 2 | 0.100815s | 0 | `Ran 7 tests in 29.214s` | `OK` |
| fictional_register-V | Python 3.12.14 | TH (head) | 2026-11-14T01:45:06Z..2026-11-14T01:45:46Z | 1 | 0.034443s | 0 | `Ran 13 tests in 30.387s` | `OK` |
| corpus-V | Python 3.12.14 | TH (head) | 2026-11-14T01:45:47Z..2026-11-14T01:46:47Z | 2 | 0.025056s | 0 | `Ran 53 tests in 54.352s` | `OK` |
| capability_ledger-V | Python 3.12.14 | TH (head) | 2026-11-14T01:46:47Z..2026-11-14T01:46:57Z | 2 | 0.044616s | 0 | `Ran 3 tests in 0.957s` | `OK` |
| crucible_boot-V | Python 3.12.14 | TH (head) | 2026-11-14T01:46:57Z..2026-11-14T01:48:48Z | 2 | 0.072543s | 0 | `Ran 38 tests in 107.282s` | `OK` |
| door_verdict-V | Python 3.12.14 | TH (head) | 2026-11-14T01:48:48Z..2026-11-14T01:49:38Z | 2 | 0.066638s | 0 | `Ran 58 tests in 48.069s` | `OK` |
| session_tool-V | Python 3.12.14 | TH (head) | 2026-11-14T01:49:38Z..2026-11-14T01:51:18Z | 2 | 0.062505s | 0 | `Ran 186 tests in 94.767s` | `OK` |
| gate_shards-V | Python 3.12.14 | TH (head) | 2026-11-14T01:51:19Z..2026-11-14T01:51:29Z | 2 | 0.043235s | 0 | `Ran 15 tests in 7.997s` | `OK` |
| landing_engine-V | Python 3.12.14 | TH (head) | 2026-11-14T01:51:29Z..2026-11-14T02:07:10Z | 2 | 0.064532s | 0 | `Ran 163 tests in 938.555s` | `OK` |
| tf-MN-V | Python 3.12.14 | MN (dd62f6483 + head) | 2026-11-14T02:07:10Z..2026-11-14T02:12:21Z | 2 | 0.096166s | 0 | `Ran 41 tests in 298.124s` | `OK` |
| tf-MN-314 | Python 3.14.3 | MN (dd62f6483 + head) | 2026-11-14T02:12:21Z..2026-11-14T02:17:52Z | 4 | 0.084011s | 0 | `Ran 41 tests in 320.592s` | `OK` |
| console-V | Python 3.12.14 | TH (head) | 2026-11-14T02:17:52Z..2026-11-14T02:18:32Z | 3 | 0.084728s | 0 | `Ran 54 tests in 37.779s` | `OK` |
| console_holds-V | Python 3.12.14 | TH (head) | 2026-11-14T02:18:33Z..2026-11-14T02:19:23Z | 3 | 0.159387s | 0 | `Ran 25 tests in 46.150s` | `OK` |
| human_act_actor-V | Python 3.12.14 | TH (head) | 2026-11-14T02:19:24Z..2026-11-14T02:20:14Z | 3 | 0.124571s | 0 | `Ran 10 tests in 39.395s` | `OK` |
| intake_interstitial-V | Python 3.12.14 | TH (head) | 2026-11-14T02:20:14Z..2026-11-14T02:21:04Z | 3 | 0.078735s | 0 | `Ran 4 tests in 39.954s` | `OK` |
| journey_2_operator_accepts-V | Python 3.12.14 | TH (head) | 2026-11-14T02:21:05Z..2026-11-14T02:22:15Z | 3 | 0.113296s | 0 | `Ran 1 test in 63.180s` | `OK` |
| journey_3_recipient_guided-V | Python 3.12.14 | TH (head) | 2026-11-14T02:22:16Z..2026-11-14T02:23:26Z | 3 | 0.292813s | 0 | `Ran 1 test in 58.092s` | `OK` |
| journey_4_maintainer_recovers-V | Python 3.12.14 | TH (head) | 2026-11-14T02:23:27Z..2026-11-14T02:24:37Z | 3 | 0.089921s | 0 | `Ran 1 test in 61.610s` | `OK` |
| journey_5_verifier_establishes-V | Python 3.12.14 | TH (head) | 2026-11-14T02:24:38Z..2026-11-14T02:25:38Z | 3 | 0.100460s | 0 | `Ran 1 test in 50.946s` | `OK` |
| migration_release-V | Python 3.12.14 | TH (head) | 2026-11-14T02:25:38Z..2026-11-14T02:28:09Z | 3 | 0.083351s | 0 | `Ran 20 tests in 147.798s` | `OK` |
| notice_templates-V | Python 3.12.14 | TH (head) | 2026-11-14T02:28:09Z..2026-11-14T02:28:59Z | 4 | 0.174516s | 0 | `Ran 47 tests in 45.353s` | `OK` |
| pipeline-V | Python 3.12.14 | TH (head) | 2026-11-14T02:29:00Z..2026-11-14T02:30:30Z | 4 | 0.081220s | 0 | `Ran 82 tests in 81.178s` | `OK` |
| staging_kept-V | Python 3.12.14 | TH (head) | 2026-11-14T02:30:31Z..2026-11-14T02:31:31Z | 4 | 0.091240s | 0 | `Ran 6 tests in 48.995s` | `OK` |
| stranger-V | Python 3.12.14 | TH (head) | 2026-11-14T02:31:31Z..2026-11-14T02:32:02Z | 4 | 0.136124s | 0 | `Ran 34 tests in 28.530s` | `OK` |
| stranger_ceremony-V | Python 3.12.14 | TH (head) | 2026-11-14T02:32:03Z..2026-11-14T02:36:53Z | 4 | 0.144536s | 0 | `Ran 14 tests in 285.192s` | `OK` |
| wire_gate_done_bar-V | Python 3.12.14 | TH (head) | 2026-11-14T02:36:54Z..2026-11-14T02:37:04Z | 4 | 0.098132s | 0 | `Ran 4 tests in 0.011s` | `OK` |
| workorder-V | Python 3.12.14 | TH (head) | 2026-11-14T02:37:06Z..2026-11-14T02:39:36Z | 4 | 0.122917s | 0 | `Ran 76 tests in 137.501s` | `OK` |
| pii-V | Python 3.12.14 | TH (head) | 2026-11-14T02:39:38Z..2026-11-14T02:41:18Z | 4 | 0.502630s | 0 | `Ran 18 tests in 94.558s` | `OK` |
| console_route_guard-V | Python 3.12.14 | TH (head) | 2026-11-14T02:41:20Z..2026-11-14T02:41:30Z | 4 | 0.350202s | 0 | `Ran 9 tests in 0.150s` | `OK` |
| confession_told_first-314 | | | 2026-11-14T02:41:31Z..2026-11-14T02:43:01Z | | | stopped | | STOPPED for GATE-ACTIVE; run again |
| confession_told_first-314 | | | 2026-11-14T02:43:34Z..2026-11-14T02:44:04Z | | | stopped | | STOPPED for GATE-ACTIVE; run again |
| confession_told_first-314 | Python 3.14.3 | TH (head) | 2026-11-14T03:10:06Z..2026-11-14T03:21:07Z | 3 | 0.096301s | 0 | `Ran 41 tests in 645.958s` | `OK` |
| tf-MN2-V | Python 3.12.14 | MN2 (1a5434f90 + head, map regenerated) | 2026-11-14T03:21:08Z..2026-11-14T03:31:09Z | 2 | 0.145002s | 0 | `Ran 41 tests in 593.438s` | `OK` |
| tf-MN2-314 | Python 3.14.3 | MN2 (1a5434f90 + head, map regenerated) | 2026-11-14T03:31:10Z..2026-11-14T03:42:41Z | 4 | 0.548801s | 0 | `Ran 41 tests in 683.521s` | `OK` |
| journey_3_failure_stale_approvals-314 | Python 3.14.3 | TH (head) | 2026-11-14T03:42:41Z..2026-11-14T03:43:31Z | 4 | 0.057180s | 0 | `Ran 1 test in 44.297s` | `OK` |
| db_template-314 | Python 3.14.3 | TH (head) | 2026-11-14T03:43:32Z..2026-11-14T03:52:52Z | 4 | 0.064367s | 0 | `Ran 17 tests in 551.469s` | `OK` |
| suite_integrity-314 | | | 2026-11-14T03:52:53Z..2026-11-14T03:55:23Z | | | stopped | | STOPPED for GATE-ACTIVE; run again |
| suite_integrity-314 | | | 2026-11-14T03:55:54Z..2026-11-14T04:01:54Z | | | stopped | | STOPPED for GATE-ACTIVE; run again |
| suite_integrity-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:28:55Z..2026-11-14T04:31:46Z | 3 | 0.068512s | 0 | `Ran 6 tests in 169.270s` | `OK` |
| archmap-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:31:46Z..2026-11-14T04:32:06Z | 4 | 0.081854s | 0 | `Ran 13 tests in 16.793s` | `OK` |
| tenancy_guard-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:32:07Z..2026-11-14T04:32:47Z | 4 | 0.095985s | 0 | `Ran 11 tests in 36.370s` | `OK` |
| confession-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:32:48Z..2026-11-14T04:33:48Z | 4 | 0.056348s | 0 | `Ran 53 tests in 49.679s` | `OK` |
| correction-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:33:49Z..2026-11-14T04:34:39Z | 4 | 0.161934s | 0 | `Ran 7 tests in 41.166s` | `OK` |
| restore_reach-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:34:40Z..2026-11-14T04:35:20Z | 4 | 0.073359s | 0 | `Ran 16 tests in 37.648s` | `OK` |
| lifecycle-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:35:21Z..2026-11-14T04:36:11Z | 2 | 0.078681s | 0 | `Ran 35 tests in 44.571s` | `OK` |
| fictional_register-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:36:11Z..2026-11-14T04:37:01Z | 4 | 0.084302s | 0 | `Ran 13 tests in 44.152s` | `OK` |
| full_loop_rehearsal-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:37:03Z..2026-11-14T04:37:43Z | 4 | 0.087644s | 0 | `Ran 1 test in 36.844s` | `OK` |
| cascade_wire-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:37:44Z..2026-11-14T04:38:24Z | 4 | 0.069801s | 0 | `Ran 11 tests in 30.548s` | `OK` |
| reason_visible-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:38:24Z..2026-11-14T04:39:04Z | 4 | 0.059024s | 0 | `Ran 22 tests in 34.355s` | `OK` |
| verification-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:39:05Z..2026-11-14T04:42:25Z | 4 | 0.051274s | 0 | `Ran 47 tests in 189.170s` | `OK` |
| terminal_organ-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:42:26Z..2026-11-14T04:43:26Z | 4 | 0.047253s | 0 | `Ran 28 tests in 51.579s` | `OK` |
| walked_reach-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:43:26Z..2026-11-14T04:44:06Z | 5 | 0.022881s | 0 | `Ran 7 tests in 33.549s` | `OK` |
| console_escalations-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:44:06Z..2026-11-14T04:44:46Z | 4 | 0.031739s | 0 | `Ran 16 tests in 29.319s` | `OK` |
| console_text_boundary-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:44:47Z..2026-11-14T04:45:27Z | 4 | 0.024283s | 0 | `Ran 8 tests in 32.067s` | `OK` |
| policy_floors-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:45:27Z..2026-11-14T04:46:07Z | 4 | 0.075013s | 0 | `Ran 5 tests in 28.932s` | `OK` |
| ac10_crash_replay-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:46:08Z..2026-11-14T04:56:48Z | 4 | 0.080170s | 0 | `Ran 17 tests in 628.970s` | `OK` |
| revoked_during_hold-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:56:49Z..2026-11-14T04:58:00Z | 4 | 0.137959s | 0 | `Ran 7 tests in 60.734s` | `OK` |
| stop_during_hold-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:58:01Z..2026-11-14T04:59:11Z | 4 | 0.094485s | 0 | `Ran 7 tests in 57.803s` | `OK` |
| corpus-314 | Python 3.14.3 | TH (head) | 2026-11-14T04:59:12Z..2026-11-14T05:01:22Z | 4 | 0.087638s | 1 | `Ran 53 tests in 126.597s` | `FAILED (errors=1)` |
| capability_ledger-314 | Python 3.14.3 | TH (head) | 2026-11-14T05:01:22Z..2026-11-14T05:01:32Z | 3 | 0.104737s | 0 | `Ran 3 tests in 2.007s` | `OK` |
| crucible_boot-314 | Python 3.14.3 | TH (head) | 2026-11-14T05:01:33Z..2026-11-14T05:04:03Z | 3 | 0.101885s | 0 | `Ran 38 tests in 146.136s` | `OK` |
| door_verdict-314 | Python 3.14.3 | TH (head) | 2026-11-14T05:04:04Z..2026-11-14T05:05:04Z | 3 | 0.088985s | 0 | `Ran 58 tests in 57.274s` | `OK` |
| session_tool-314 | Python 3.14.3 | TH (head) | 2026-11-14T05:05:04Z..2026-11-14T05:06:54Z | 3 | 0.101834s | 0 | `Ran 186 tests in 103.731s` | `OK` |
| gate_shards-314 | Python 3.14.3 | TH (head) | 2026-11-14T05:06:55Z..2026-11-14T05:07:05Z | 3 | 0.080958s | 0 | `Ran 15 tests in 8.472s` | `OK` |
| landing_engine-314 | Python 3.14.3 | TH (head) | 2026-11-14T05:07:05Z..2026-11-14T05:19:46Z | 3 | 0.083425s | 0 | `Ran 163 tests in 757.914s` | `OK` |
| sab-own-V | Python 3.12.14 | SB (c1 + sabotage) | 2026-11-14T05:19:46Z..2026-11-14T05:20:26Z | 2 | 0.039404s | 1 | `Ran 3 tests in 29.275s` | `FAILED (failures=1)` |
| sab-m01-314 | Python 3.14.3 | SB (c1 + sabotage) | 2026-11-14T05:20:27Z..2026-11-14T05:20:57Z | 2 | 0.051307s | 1 | `Ran 3 tests in 27.166s` | `FAILED (failures=3)` |
| sab-a066-314 | Python 3.14.3 | SB (c1 + sabotage) | 2026-11-14T05:20:57Z..2026-11-14T05:21:27Z | 2 | 0.039684s | 1 | `Ran 1 test in 27.499s` | `FAILED (failures=1)` |
| sab-c002-314 | Python 3.14.3 | SB (c1 + sabotage) | 2026-11-14T05:21:27Z..2026-11-14T05:21:57Z | 2 | 0.043140s | 1 | `Ran 1 test in 26.773s` | `FAILED (failures=1)` |
| corpus-314-rerun | Python 3.14.3 | TH (head) | 2026-11-14T08:02:28Z..2026-11-14T08:04:58Z | 3 | 0.134953s | 0 | `Ran 53 tests in 140.298s` | `OK` |
| corpus-314-M | Python 3.14.3 | TM (M) | 2026-11-14T08:04:59Z..2026-11-14T08:06:39Z | 3 | 0.078184s | 0 | `Ran 53 tests in 91.212s` | `OK` |

rows finished 91; processes stopped for GATE-ACTIVE 7

**The neighbours' grep** (`test_confession_told_first.py`, read for any value another landing could move): no digest; two line cites (`ARCHITECTURE.md:1157`, stale since B; `send.py:736`, true); no module count. What a neighbour can move: (1) the `PUBLIC` table of the fence witnesses (`:615-646`, 11 routes): a landing that adds a public route or gates one of the eleven turns W3, W10 or W17 red — the sign-in gate (ruling 213's QG-1) and any build-out landing that adds a public route, the F-2 landing among them (its pull request 401, read at 00:50Z, changes `packages/spine/api/app.py`; it was closed unmerged by 01:03Z); (2) the behaviour the module drives in `confession.py`, `restore_reach.py`, `dispatch.py`, `send.py`, `lifecycle.py` and `worker.py`: NA-1 (`claude/na1-prep-7001`) and BC2 (`claude/bc2-prep-7195`, `claude/beat-clock-2-cure-7397`) change `confession.py` (and BC2's 7195 `restore_reach.py`), so each must run this module on its own re-cut; (3) the fixture, `db_util.py`, which SUITE-SPEED and F-B1 changed since B and on which this module ran green here.

**`tools/archmap.py --check`** at the head: in TH at 01:03Z, `W/6406/venv312/bin/python -B tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, rc 0; `/opt/homebrew/bin/python3 -B tools/archmap.py --check` → the same line, rc 0; TH porcelain 0 after.

## Item 10. The close's screens and scans

scripts/scans.sh at the head, run at 00:49Z (evidence/scans-0049/) and again after my resume, 08:07:28Z-08:08:34Z (evidence/scans/), with equal result lines; evidence/scans-c4/ holds the run at c4.

- Tool digests (evidence/scans/tool-shas.txt): the installed screen `e712834801a0dfbe…` (the pin), push_scan `9e80d041a1f4b4c9…`, wall_paths `ec76e45ba034bf66…`, person_terms `2187bec73edf7ae0…`.
- The installed screen in range mode, `<C> fb5261199 --frm 96f87e85c`: `FAILING HITS: 18 | by class: {'NEW': 1, 'PRIOR': 17} | T1 0 T2 18 | messages 3`, exit 0. The one NEW is `tools/landing/manifests/hr2-tell-first.toml:96`, a quoted span of 14 characters (the door tag the engine requires): a wording point for root's ledger. Not quoted here.
- Over each commit message with `--textfile`: c1, c4 and c5 each `FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0`, exit 0.
- `push_scan.py <C> 96f87e85c fb5261199 <engine tree> 96f87e85c`: `push set 96f87e85c..fb5261199: 23 objects {'commit': 3, 'tree': 13, 'blob': 7}; commits 3`; `walled paths: 0`; `hits by class: {'person-data:email': 3}` at `message fb5261199`, `message ac6bac200`, `message 31265df0d`: each the co-author trailer's no-reply address, the only address in msgs/c1.txt, c4.txt and c5.txt (`grep -h '@'`); exit 0.
- `wall_paths.py`: `wall paths: 0 of 6 changed paths; control-character paths: 0`, exit 0.
- `person_terms.py <C> 96f87e85c fb5261199`: `person terms: NEW 0, INHERITED 0, over 23 new object(s) of 96f87e85c..fb5261199`, exit 0. Over the 34 saves with `--file`: `person terms: NEW 0 in 34 file(s)`. Over this file and my save, `--file`, run after this file's last byte: COMPLETION.json.
- `evals/check_landing.py --base 96f87e85c --head fb5261199` on 3.12 in TH (evidence/check_landing.txt): `check_landing: base 96f87e85cfbc  head fb52611992d3  3 commit(s)  6 path(s)`; `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`; `• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer`; `• trailers: ✗ REFUSED 3 commit(s)` (each `no landing-basis trailer`, KNOWN-ROOT on a maker head); `• digests: ✓ 0 claim(s) added, 0 checkable against the tree`; `• person-data: ✓ clean over 2845 added line(s) in 6 file(s)`; `• T3 trail: ✓ chain verifies over 36 row(s) at head (36 at base, its bytes kept as a prefix); 0 governed path(s) touched`; `check_landing: ✗ REFUSED — check(s) 3`. Check 6 by its own output: none of the unit's paths is governed, so no trail row is owed.

## Self-check against the classes doors have refused or flagged on re-cuts

- A byte of another unit riding in: no (item 3 (i), (iv); item 2: no foreign commit, no patch-id twin).
- A hunk main added since the base lost: no (item 3 (i): 337 of 337 paths at M's blob).
- A both-sides path with no merge row: no (the set is the map; it has its row; the dries pass).
- A unit hunk lost or altered in the carry: no (item 3 (ii): blob-equal to P).
- The map merged by hand: no (generated; `--check` byte-equal; control iii bites).
- A change main required made without its own commit and proof: none was required.
- A witness blind on main's fixture: no (item 4: five witnesses red under the unit's sabotage on M's fixture, 3.12).
- An assert weakened, a bound widened or a timeout raised: no (item 5; no test byte differs from P or M).
- A word a member reads changed beyond P's own: no (item 4, strings_diff: none).
- A sentence the re-cut or a moved main made false: none found; one stale line cite in the unit's words (`ARCHITECTURE.md:1157-1172`, now 1165) is a ledger row.
- A title or basis statement wider than the code: checked against the code by reading; the signing door reads them.
- A basis statement that asserts main's state: no.
- Narration of doors, rounds, counts or rulings in any repository byte or message: none in the manifest's typed fields or the three messages (the engine's field rule passed; the screens over the messages have 0 hits). The manifest's header comments describe the history's shape in words, in the precedents' form.
- A module list copied rather than searched: searched (item 6).
- A count typed rather than generated: the figures here are copied from the named evidence files.
- A run claimed from a log without its `Ran` line: each row below carries its `Ran` line.
- Two database lanes under one worker id: no; one queue (scripts/queue.py), one module at a time, worker 8297.
- A save header in date form: no (unit form, savecheck).
- A draft saved as a report: no (6779, 7387 not saved).
- A heading token of FINAL.md over 60 characters: checked at the close (0 heading lines hold a token of 60 or more characters).

## Gate waits

| # | runner: wait start | wait end | seconds | before row |
|---|---|---|---|---|
| 1 | 2026-11-14T00:33:40Z | 2026-11-14T00:34:10Z | 30 | integrity-V |
| 2 | 2026-11-14T00:35:01Z | 2026-11-14T00:58:31Z | 1410 | integrity-V |
| 3 | 2026-11-14T01:32:45Z | 2026-11-14T01:39:15Z | 390 | ac10_crash_replay-V |
| 4 | 2026-11-14T02:43:02Z | 2026-11-14T02:43:33Z | 31 | confession_told_first-314 |
| 5 | 2026-11-14T02:44:05Z | 2026-11-14T03:10:06Z | 1561 | confession_told_first-314 |
| 6 | 2026-11-14T03:55:24Z | 2026-11-14T03:55:54Z | 30 | suite_integrity-314 |
| 7 | 2026-11-14T04:01:55Z | 2026-11-14T04:28:55Z | 1620 | suite_integrity-314 |

runner waits total 5072 s
watcher wait 1: Sat Nov 14 00:33:39 UTC 2026 -> Sat Nov 14 00:34:40 UTC 2026 | marker: F-2 gate, codex, tip 6faf5c39084bfe718b206cc7b6c739c9f2924cc
watcher wait 2: Sat Nov 14 00:35:40 UTC 2026 -> Sat Nov 14 00:58:42 UTC 2026 | marker: F-2 gate, codex, tip 6faf5c39084bfe718b206cc7b6c739c9f2924cc
watcher wait 3: Sat Nov 14 01:32:44 UTC 2026 -> Sat Nov 14 01:39:46 UTC 2026 | marker: RECORDS-GATE-ROUTE gate, root 6319, tip 73a5087fbbafcf96740a
watcher wait 4: Sat Nov 14 02:44:48 UTC 2026 -> Sat Nov 14 03:09:52 UTC 2026 | marker: F-2 main402 gate, codex, tip e872676bd206c24fc4fc4d9889755e4
watcher wait 5: Sat Nov 14 04:01:57 UTC 2026 -> Sat Nov 14 04:29:01 UTC 2026 | marker: F1 FB1 F2 joint records gate, codex, main 1a5434f90c4c0049e6
mandatory stop moved by 5072 s to 2026-11-14T06:38:28+00:00; hard stop ten minutes later

My turn ended at about 05:20Z when the laptop lost its network (root's message); every queued row had finished by 05:21:57Z. Root's ruling on resuming (read 08:01:26Z, evidence/resume_clock.txt) replaced the stop above with 150 minutes from that reading, 10:31:26Z.

## Not done or not established

- CI's Linux 3.12 run of the head and of the landing: not established; every 3.12 row here is macOS 3.12.14 (W/6406/venv312).
- The rows not run inside the clock, left to CI and never claimed: none
- Class B modules (48, reaching a changed module only through other modules): not run, except `test_console_route_guard` (3.12); left to CI. `test_pii`, `test_console_route_guard` and the class-A walkers `test_console`, `test_console_holds`, `test_human_act_actor`, `test_intake_interstitial`, the journeys 2, 3 (recipient), 4 and 5, `test_migration_release`, `test_notice_templates`, `test_pipeline`, `test_staging_kept`, `test_stranger`, `test_stranger_ceremony`, `test_wire_gate_done_bar` and `test_workorder` ran on 3.12 only (the 3.14 queue held class (a) and the manifest's readers); their 3.14 runs are left to CI.
- Whether the three `what_it_is` sentences on `derive_unreached` and the guard are true over their whole population: checked by my reading of the code against them, not by a program; the signing door reads them.
- The person-data guard's class for the ten saves placed `not_carried` with "refuses a string in it": the lane test reports the class only for address- and telephone-shaped strings; I did not print the refused strings (they may be person data), so the reason names no class.
- The 154 enumerated mutants of maker 7364's table: not re-run; five sabotages ran on main's fixture (item 4).
- The signing door's reading and every run of the engine outside my stand-ins: root's.

## Slips, disclosed

- At about 00:20Z one command held `echo ====`, which zsh reads as an `=` expansion: it printed `(eval):1: ====7372 not found` and stopped that command's second half; nothing changed. The brief names this trap.
- At about 00:21Z, checking the commit identity, my console printed the clone's configured author name and a masked address domain (person data). It is in no file I wrote; the commits carry the same identity as P's commits (compared by program, printed as `yes`).
- My first `commit-tree -F msgs/c1.txt` under `git -C <clone>` read the message path against the clone and failed; no ref was written; re-run with the absolute path.
- scripts/landings.py failed twice before its table (an `\b` that `git grep -E` does not take; a `rev:path` split taking the rev); scripts/drystand.py failed once (a new manifest file not added before the stand-in commit); scripts/units_cross.py first used `eval` on its own evidence text, replaced by `ast.literal_eval`. Each fixed, re-run whole, and listed in scripts/SOURCES.txt where it is a copy.
- c4's manifest carried three runs the installed screen classes NEW (my basis statement and two cite descriptions echoed the rulings' text); re-worded in c5 rather than amended, so a reader of c4 alone sees the earlier words.
- One screen call while making c5 was given a wrong head argument; its output was discarded and nothing was taken from it; the close's scans re-ran the screen over every message.
- The lane test, the screens, the scans and some stand-in dries and checks ran while GATE-ACTIVE stood: each reads git objects and files only and starts no test or container. No test row ran on through a marker: each time it appeared the runner stopped the running row by its process group and re-ran it whole after (the stopped processes are listed in the rows table).
- At about 02:01Z one command ran the map check as `(cd MN && …)`, a `cd` inside a command chain, which the brief forbids beyond the leading one; it changed nothing, and later such runs went through scripts/incwd.py.
- I used short foreground `sleep` waits (2 to 100 s) in four commands before writing scripts/poll.py.

COMPLETE
