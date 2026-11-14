*Saved verbatim from the report of door 8323 on HR2-TELL-FIRST; nothing below this line is added or removed.*

#8323 DOOR (signing, third reading): HR2-TELL-FIRST's dry package on main 4c3a9b289

- **Began** 2026-11-14T21:47:29Z (03:17 IST on 2026-11-15, W/8323/STARTED). `git ls-remote https://github.com/librationhq/platform.git` at 21:47Z: main `4c3a9b289ac0c328bc59679bdd5708d24f4c5fc6`; origin's `claude/hr2-tell-first-recut-8297` (TIP) `fb52611992d317a07b88c886783b37f5878996ac`. Both as the brief says; P (origin's `claude/c-hr2-tell-first-7364`) is `66cecf910596cfc25cf8e1688c9725eba3bbc3c2` (fetched in item 6's head check).
- **Closed:** 2026-11-14T22:02:53Z (03:32 IST on 2026-11-15); main then `4c3a9b289ac0c328bc59679bdd5708d24f4c5fc6` (item 10). No reader hold or gate marker stood during this reading (checked at the start); I ran no test module.
- **Brief:** `shasum -a 256 BRIEF.md` printed `8be10ea8668b4bad30a7e71c0323687ad77bb2a7c41383736f372b0bde83cd04`, the digest named.
- **The earlier readings.** As worker 8305 (on main `a6c4fe3b1`) and worker 8320 (on main `f11c73332`, W/8320/FINAL.md) I read this unit's packages; both mains are gone, so those reports sign nothing and are working reads only. This report stands alone: what it takes from them is marked "carried, inputs unmoved", with the command that shows the inputs unmoved.
- **Where I worked:** my own clone at `~/Work/libration-worktrees/hr2-sign-8320/clone`, brought to main by `git fetch` and a fast-forward (`git rev-parse HEAD`: `4c3a9b289…`, porcelain 0 before and after my dry), with a new detached worktree `merged2` (main merged with TIP, map regenerated: commit `26d1803a2`, tree `162c694db`). Nothing was written in E, in the hand's checkout or on any origin; no `codex/*` ref was listed or read.

The package this report signs, as root's dry printed it and as my own dry printed it:

PACKAGE 358fea828ed62b75

**The final maker's report** is `M-HR2-TELL-FIRST-prep-8297-report.md`, at `exchange/session-2026-10-11-claude/M-HR2-TELL-FIRST-prep-8297-report.md` in the hand's checkout, the manifest copy's `[records].final_maker` path (`E/hr2-tell-first.toml:98`). What I checked of it: its sha256 is `3ad3501072e32c9fcba14ef2553c7e6659c83c1764cdb839d6fdb701a36244b4` (computed now), equal to this package's `DRY-STAMP.json` `final_maker`; it opens with the unit-form save line (item 6) and its last line is `COMPLETE`; its bytes after the header line and one blank line equal W/8297/FINAL.md byte for byte (64,615 bytes each: compared by program in my first reading, carried, inputs unmoved: the save's digest is the same). I read its "For root", its carry proof and its rows table; what this signing rests on I re-derived (items below).

## 1. What moved

`git diff --stat f11c73332 4c3a9b289`: 7 files, +666, one landing, F-2's record names (#412, `4c3a9b289`): `fix_plan.md`, `session/HANDOFF_LOG.md`, `tools/landing/manifests/f-2-record-names.toml` (new), and 4 files under `evidence/`.
- **Among this unit's six paths:** none (`comm -12` of `git diff --name-only f11c73332 4c3a9b289` and `git diff --name-only 96f87e85c TIP`, sorted: 0 lines).
- **The engine:** one new manifest under `tools/landing/manifests/`; no engine module and not `evals/check_landing.py` (`git diff --quiet f11c73332 4c3a9b289 -- packages db evals tools/landing/*.py tools/archmap.py exchange ARCHITECTURE_MAP.md` exits 0: "code, db, evals, engine, exchange, map: byte-equal").
- **Inputs of my rows:** none. No code, migration, fixture or test module moved (the command above; `git diff --quiet f11c73332 4c3a9b289 -- packages/spine/tests evals/statespec_shards.py` exits 0 too). I searched the test modules of the rows I ran for any read of the three moved paths or of `evidence/` (`grep -E 'fix_plan|HANDOFF_LOG|tools/landing/manifests|evidence/'`): six modules hit, each a comment, a docstring or a string literal that opens no such file (`test_gate_shards.py:43`, `:373`, `:573`; `test_full_loop_rehearsal.py:280`; `test_journey_3_failure_stale_approvals.py:7`; `test_confession.py:2976`; `test_console_text_boundary.py:159`; `test_archmap.py:191`, a literal path given to the wall filter); the witness module (TIP's) has 0 hits. The wording test's fixture copies named files and the engine's `tools/landing/*.py`, not the manifests folder (`test_landing_engine.py:236-239`), and none of those moved. So every row of item 5 is carried, inputs unmoved, and I ran no test module in this reading.

## 2. The texts

- **My dry** on main `4c3a9b289` with main's engine (`/opt/homebrew/bin/python3 -m tools.landing dry --manifest E/hr2-tell-first.toml --clone <my clone> --hand <the hand's checkout> --out W/8323/dry --tip fb52611992d317a07b88c886783b37f5878996ac`), exit 0, local date 2026-11-15: `PACKAGE 358fea828ed62b75`; 99 banner lines plus 1 blank at `fix_plan.md` line 19 (longest 78); the entry after the log's line 1969; the records lane 13 reports in 2 parts. Root's CHECK: `CHECK: every pre-merge refusal passed for HR2-TELL-FIRST on main at 4c3a9b289; register entry 66 is next; nothing written`. My `--out` against `E/out` by `cmp`: 11 of 11 EQUAL (DRY-STAMP included), the same file set. The manifest copy hashes to `b155715705fa0bbe…`, the manifest at TIP.
- **Against the package I signed before** (`E/prev-f46cdbc262d35546/`, which `cmp` finds byte-equal, file by file, to my W/8320/dry): `W/8320/worddiff.py`, word by word, finds exactly one changed span, in `land-msg.txt` and its `dry/` copy: `f11c73332.` to `4c3a9b289.` (main). DRY-STAMP differs in `base` and `package` only; of its text digests only `land-msg.txt`'s moved. Every other byte is equal, so every hand sentence (the title, `what_it_is`, `what_it_does_not_do`, `checker_moves`, `what_does_not_change`, the merge note, the basis statement) stands byte-equal; so do the engine's counts (the last migration `0138` (F-3 #405), the ENABLE ALWAYS anchor 116 and the ENABLE ROW LEVEL SECURITY anchor 69, true of this main since #412 adds no migration).
- **Hand sentences that speak of main, a base or a number:** "no migration", "no existing test module changes" (TRUE: TIP's six paths, unchanged); the base `96f87e85c` (still the merge base: `git merge-base 4c3a9b289 TIP` prints `96f87e85cfbc617863458dd96f365486cfa01a1f`).
- **The landing message:** 16,594 bytes, against 65,535.

## 3. The merged tree

In `merged2`, `git merge --no-ff` of TIP into `4c3a9b289` conflicts on `ARCHITECTURE_MAP.md` alone (the map: the unit's one merge row, `regenerate-map`); the map written by the tree's own `tools/archmap.py` and committed (`26d1803a2`, parents `4c3a9b289` and `fb5261199`); `tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, rc 0. The unit's six paths, the merged tree I read on `f11c73332` (`4cd1a8030`) against this one, by blob id: `confession.py` `38660b72cb6c`, `correction.py` `d48019c460d4`, `restore_reach.py` `4a2745eb2b67`, `test_confession_told_first.py` `5ca4019cf440`, the manifest `7815eae8e34e`, and the regenerated map `b5c65eda106b`: EQUAL each. `git diff --name-only 4cd1a8030 26d1803a2` outside `evidence/` names only #412's three paths. #412 touched no path of the unit's, so no merge row is re-derived beyond the map's, whose result is the same blob.

**The carry** (TIP's four files blob-equal to P's, the map at TIP equal to its generator, main's 337 paths of `029dfb7f1..96f87e85c` at main's blob, every control red): re-run on `f11c73332` at about 19:27Z with `W/8305/carry.py`, `ALL GREEN 0`; carried, inputs unmoved (its inputs are git objects of TIP, P, `96f87e85c` and `029dfb7f1`, all unchanged).

## 4. Ruling 241, A59, the two counts

- **The installed screen:** `shasum -a 256 W/6319/tools/r241_screen.py` printed `e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf`, the digest named; the pin file `hr2d-4c3a9b289-358fea828ed62b75.pin-4a86edf44577486a.json` hashes to `4a86edf44577486a74b71ca06db64a45427e6d669f60ec475aa77e2740e7b6d5`. Every run below (`W/8323/screens.sh`, main `4c3a9b289`) exited 0 and holds the line `pin: manifest sha256 4a86edf44577486a74b71ca06db64a45427e6d669f60ec475aa77e2740e7b6d5 founder files 45` (counted by `grep -c`: 1 in each of the 12 outputs).
- **Over every text in E/out and the manifest** (`--textfile`): `banner-wrapped.txt` 2 PRIOR; `banner.txt` 2 PRIOR; `land-msg.txt` 15 PRIOR (`dry/land-msg.txt` the same); `log-entry.txt` 1 PRIOR; each of the five READMEs 1 PRIOR; `hr2-tell-first.toml` 14 PRIOR. NEW 0 in every text.
- **Over the unit's range** (`<clone> TIP --frm 96f87e85c`): `FAILING HITS: 18 | by class: {'NEW': 1, 'PRIOR': 17} | T1 0 T2 18`. The one NEW is `tools/landing/manifests/hr2-tell-first.toml:96`, length 14, class QUOTED: LEDGER L1.
- **The two counts,** from `git -c core.quotePath=false diff -U0 96f87e85c TIP` read by hunk position (each hunk header's new-side count of lines taken after it): 2,845 added lines, 0 whose text begins with a plus sign; `git -c core.quotePath=true diff --name-only 96f87e85c TIP`: 0 paths quoted. Root's figures, the same.
- **Person terms (A59):** `person_terms.py <clone> 96f87e85c TIP`: `person terms: NEW 0, INHERITED 0, over 23 new object(s) of 96f87e85c..fb5261199`; in `--file` mode over the eleven files of E/out, the manifest copy, the 13 lane saves and the final maker's save: `person terms: NEW 0 in 25 file(s)`. My reading of the added lines as a reader (first reading: one "doctored" row, one "healthz" route, one fictional `555-01xx` format string; no person's private matter) is carried, inputs unmoved: the unit's objects are TIP's, unchanged.

## 5. Runs

**No test module ran in this reading** (item 1: no input of any row moved). Every row below ran on main `f11c73332`'s merged tree (`4cd1a8030`, whose unit paths and map are blob-equal to this merged tree's: item 3), on worker 8320, one module per process, 3.12 = `W/6406/venv312/bin/python` (Python 3.12.14, macOS), 3.14 = `/opt/homebrew/bin/python3` (3.14.3), at the start time shown; each is "run on main f11c73332 at <its start>, inputs unmoved", the inputs shown unmoved by `git diff --quiet f11c73332 4c3a9b289 -- packages db evals tools/landing/*.py tools/archmap.py exchange ARCHITECTURE_MAP.md` (exit 0) and by the search of item 1. The three sabotages (door 8287's `m01.diff`, `m09.diff`, `own.diff`, each over W21f, W21g, W21h): under m01 and m09 each of the three witnesses `FAIL` at `test_confession_told_first.py:2181` in `_admitted`; under own, W21h alone `FAIL` there, W21f and W21g `ok`; `confession.py` restored to `38660b72cb6c` after each (porcelain 0). The `tf-V` row's exit status was not captured (its runner was stopped before the next module for a reader hold; the module ran to its end and printed its own `OK`).

| row | interpreter | tree | start (UTC) | exit | Ran | result | here |
|---|---|---|---|---|---|---|---|
| tf-V | Python 3.12.14 | merged | 2026-11-14T19:17:03Z | not captured | `Ran 41 tests in 2558.296s` | `OK` | carried, inputs unmoved |
| sab-m01-V | Python 3.12.14 | merged + m01.diff | 2026-11-14T20:17:16Z | 1 | `Ran 3 tests in 120.135s` | `FAILED (failures=3)` | carried, inputs unmoved |
| sab-m09-V | Python 3.12.14 | merged + m09.diff | 2026-11-14T20:19:29Z | 1 | `Ran 3 tests in 106.130s` | `FAILED (failures=3)` | carried, inputs unmoved |
| sab-own-V | Python 3.12.14 | merged + own.diff | 2026-11-14T20:21:28Z | 1 | `Ran 3 tests in 145.038s` | `FAILED (failures=1)` | carried, inputs unmoved |
| confession-V | Python 3.12.14 | merged | 2026-11-14T20:24:06Z | 0 | `Ran 53 tests in 180.692s` | `OK` | carried, inputs unmoved |
| correction-V | Python 3.12.14 | merged | 2026-11-14T20:48:27Z | 0 | `Ran 7 tests in 109.529s` | `OK` | carried, inputs unmoved |
| restore_reach-V | Python 3.12.14 | merged | 2026-11-14T20:50:24Z | 0 | `Ran 16 tests in 119.078s` | `OK` | carried, inputs unmoved |
| journey_3_failure_stale_approvals-V | Python 3.12.14 | merged | 2026-11-14T20:52:35Z | 0 | `Ran 1 test in 124.734s` | `OK` | carried, inputs unmoved |
| archmap-V | Python 3.12.14 | merged | 2026-11-14T20:54:57Z | 0 | `Ran 13 tests in 35.840s` | `OK` | carried, inputs unmoved |
| gate_shards-V | Python 3.12.14 | merged | 2026-11-14T20:55:41Z | 0 | `Ran 15 tests in 22.610s` | `OK` | carried, inputs unmoved |
| wording-V | Python 3.12.14 | merged | 2026-11-14T20:56:10Z | 0 | `Ran 1 test in 23.804s` | `OK` | carried, inputs unmoved |
| tf-N | Python 3.14.3 | merged | 2026-11-14T20:56:40Z | 0 | `Ran 41 tests in 836.144s` | `OK` | carried, inputs unmoved |
| lifecycle-V | Python 3.12.14 | merged | 2026-11-14T21:12:47Z | 0 | `Ran 35 tests in 164.150s` | `OK` | carried, inputs unmoved |
| full_loop_rehearsal-V | Python 3.12.14 | merged | 2026-11-14T21:15:44Z | 0 | `Ran 1 test in 126.913s` | `OK` | carried, inputs unmoved |
| cascade_wire-V | Python 3.12.14 | merged | 2026-11-14T21:18:06Z | 0 | `Ran 11 tests in 124.325s` | `OK` | carried, inputs unmoved |
| reason_visible-V | Python 3.12.14 | merged | 2026-11-14T21:20:27Z | 0 | `Ran 22 tests in 107.744s` | `OK` | carried, inputs unmoved |
| terminal_organ-V | Python 3.12.14 | merged | 2026-11-14T21:22:26Z | 0 | `Ran 28 tests in 174.658s` | `OK` | carried, inputs unmoved |
| walked_reach-V | Python 3.12.14 | merged | 2026-11-14T21:25:35Z | 0 | `Ran 7 tests in 112.250s` | `OK` | carried, inputs unmoved |
| console_escalations-V | Python 3.12.14 | merged | 2026-11-14T21:27:44Z | 0 | `Ran 16 tests in 97.203s` | `OK` | carried, inputs unmoved |
| console_text_boundary-V | Python 3.12.14 | merged | 2026-11-14T21:30:36Z | 0 | `Ran 8 tests in 323.311s` | `OK` | carried, inputs unmoved |
| policy_floors-V | Python 3.12.14 | merged | 2026-11-14T21:36:12Z | 0 | `Ran 5 tests in 215.244s` | `OK` | carried, inputs unmoved |
| revoked_during_hold-V | Python 3.12.14 | merged | 2026-11-14T21:39:59Z | 0 | `Ran 7 tests in 116.149s` | `OK` | carried, inputs unmoved |

Rows carried: 22, all as they must be (the three sabotages red, every other row `OK`). Rows of my queue never run, left to CI (each listed again under Could not verify): 34.

## 6. The saves and the record

- **No bridge:** main's own gate and CI are the route (ruling 330); I ran neither.
- **The saves against this dry's rows** (my program over the hand's record folder, now): the unit's glob matches 35 saves and the manifest names the same 35 (13 lane, 21 held, the final maker's); the 13 lane saves each hash to the sha256 the manifest types (13 of 13). Root's CHECK passed on `4c3a9b289`.
- **Record check 1:** the manifest has 0 `[[decisions]]` rows, so no row names a door without a DOOR- save.
- **Record check 2:** the manifest states no opening line for its saves; each of the 35 opens with the unit-form line, "*Saved verbatim from the report of <door|maker> <N> on HR2-TELL-FIRST; …*", with N its file name's number: 0 mismatches.
- **Commits the texts name:** `4233faa4d`, `4c3a9b289`, `66cecf910`, `96f87e85c`, `a38309262`, `fb5261199`. `4c3a9b289` and `96f87e85c` are on main; the other four are each contained by an origin head (the eleven `claude/*hr2*` heads `git ls-remote` lists now, fetched read-only into a private ref namespace): `4233faa4d` in `claude/c-hr2-tell-first-7347` and `-7364`; `66cecf910` in `-7364`; `a38309262` in `-7336`, `-7342`, `-7346`, `-7347`, `-7364`; `fb5261199` in `claude/hr2-tell-first-recut-8297`.
- **Refusals in what lands** (carried, inputs unmoved: the saves' digests and the texts' sentences on this point are byte-equal to the package I signed before, item 2): the banner names fourteen door reports that end REFUSED, twelve held by name (6792, 6793, 7332, 7333, 7338, 7340, 7341, 7344, 7345, 7359, 7360, 7386) and two carried by heading and last line (7337, 7372); the history's 21 door saves hold exactly fourteen ending REFUSED (my program, reading each save's last line, on `f11c73332`). Nothing that lands hides or misstates how often or on what the unit was refused. Each held report's stated path reason holds in its bytes (leading-tilde or temporary-folder paths counted; the 13 carried hold none).

## 7. Anything the landing made false

Where I looked: (a) every file the unit's 2,845 added lines name (59 distinct; `W/8320/named-files.txt`, from the same `-U0` diff, which is byte-equal now: `cmp` of the two files) against #412's three non-evidence paths: none in both; a search of the diff for `fix_plan`, `HANDOFF_LOG` or `f-2-record-names`: 0; (b) every package text against the previous package (item 2): one span, main's id; (c) the code the unit's sentences depend on (`api/console_api.py`, `api/app.py`, the notify modules, the migrations): byte-equal (item 1's command). Nothing the unit says became false.

## 8. Copied endings

`W/8320/endings.py` over this package against the saves' own first headings and last lines: the joined wrapped banner copies 4 of 4 exactly (door 7337's and 7372's headings and `REFUSED`), the landing message 6 of 6 (those, and door 7348's heading and `SAFE`). Every ending the texts give is a verdict word that is the save's last line, byte for byte; no text gives a quoted non-verdict ending (the endings spans are byte-equal to the package I signed before, where I searched for one: 0). No banner line opens with a digit.

## 9. F-3 and the unit (carried, inputs unmoved)

Measured on `f11c73332`, unchanged since (item 1): `packages/spine/roles.py` imports only `packages.spine.tenancy`, and its one importer is `test_operator_roles.py`; none of the unit's modules names `roles.py`, `operator_roles` or the fixture registry (the witness module's `roles` is a local dictionary of labels, `:374-445`); migrations 0137 and 0138 create and alter only `spine.operator_roles`. Neither calls the other.

## 10. The clock, the date

The package is dated 2026-11-15 (its DRY-STAMP); my dry too. Main did not move while I read: `git ls-remote` at the close read main `4c3a9b289ac0c328bc59679bdd5708d24f4c5fc6` and TIP `fb52611992d317a07b88c886783b37f5878996ac`.

## BLOCKING

**None.**

## LEDGER

Each a wording finding, not a block (none is false about what the code does, what data it handles or a safety property). Each is from my earlier readings and still holds; the file it names is byte-equal on this main (the manifest and the unit's files are TIP's, unchanged; no cited file is among #412's paths or the 19 non-evidence paths of the three landings before it), so each is carried, inputs unmoved, except L1, re-run.
- **L1 (re-run).** `tools/landing/manifests/hr2-tell-first.toml:96`, length 14, ruling-241 range screen NEW, class QUOTED: the door tag `[records].door_tag` requires. The span is not printed here.
- **L2.** `tools/landing/manifests/hr2-tell-first.toml:55` (`[basis].statement`) and `:63` (the first cite's `what`), restatement class (A58.1): each restates ruling 216's chosen option in other words (the screen reads `:63` PRIOR and `:55` clean). The engine requires the field.
- **L3.** `tools/landing/manifests/hr2-tell-first.toml:20-22`, precision: "only inside a cite they strike" is not exact: `confession.py:49` and `correction.py:443` name the number outside a strike, each in words that correct it. The conclusion (194 is not listed; it heads another subject at `exchange/RULINGS_2026-09-30.md:444`) stands.
- **L4.** `tools/landing/manifests/hr2-tell-first.toml:31` and `:140`, precision: "counts each person … as told first": the record counts the held, by reason, and returns a boolean for the told; no count of the told exists.
- **L5.** `tools/landing/manifests/hr2-tell-first.toml:140`, incompleteness: `reach_unreadable` is also returned for an empty harmed set, not only when the set cannot be read (the hold side; the unit's docstring says so).
- **L6.** Stale line cites that move when the unit lands, each in a comment, docstring or prose, none read as data by a test (my first reading classed each by `ast` and by reading; their files are unmoved): `packages/spine/tests/test_journey_3_failure_stale_approvals.py:41` and `:85` (inside the module docstring, no reader of `__doc__`); `packages/spine/tests/test_human_act_actor.py:346` (a comment); `packages/spine/tests/test_confession.py:2564` (a docstring); `web/src/console/Escalations.test.tsx:181` (a comment); `db/migrations/0097_one_rail_item_per_notice.sql:35` and `:93`, `db/migrations/0101_the_quarantine_learns_who_put_a_report_back.sql:73` (SQL comments); `WIRE_GATE_CHECKLIST.md:261`, `:263`, `:264` (prose; `test_wire_gate_done_bar` reads its headings, not line numbers).
- **L7.** The unit's own `ARCHITECTURE.md:1157-1172` cite at `packages/spine/notify/confession.py:50`, `:1625` and `packages/spine/tests/test_confession_told_first.py:4`: stale; the block it named sat at 1157 at `029dfb7f1` and has moved.

## Advisory

- **A1. The record a reader of main sees is true and thin on who read the landed bytes** (carried, inputs unmoved: the manifest's `[records]` and the saves are byte-equal).
  - The bytes that land are P's; P's readers are check 7372 (REFUSED on its clock alone, carried), door 7386 (REFUSED on one row it could not run, no defect, held) and door 8287 (bypass, SAFE, held for leading-tilde paths). Root's ruling that 8287's run discharged 7386's ground is in W/STREAMS/DECISIONS.md (its 2026-11-14 05:43 IST entry), not in main.
  - The only carried SAFE door report besides the signing door's is door 7348's, at maker 7347's head `4233faa4d`, two rounds before P. A reader could take 7348 for a reader of the landed bytes; each report's heading names its own head, so nothing is false.
  - A reader would need 8287's and 7386's reports carried once the engine redacts leading-tilde paths, or one carried line naming P's readers and the ruling.
- **A2. CI's shard times after this landing cannot be read off main's** (re-run on this main). By main's `statespec_shards.discover()` and `partition(m, 6)` (measured on `f11c73332`; carried, inputs unmoved: `git diff --quiet f11c73332 4c3a9b289 -- packages/spine/tests evals/statespec_shards.py` exits 0): 176 modules on main, 177 merged; `test_confession_told_first` deals to shard 4, and the 25 non-heavy modules sorted after it in every shard move one shard on. Main's last push run (`ai-code-gates` on `4c3a9b289`, created 21:07:58Z, success), "Run the oracle" by the jobs API: shard 1 527 s, 2 508 s, 3 318 s, 4 449 s, 5 473 s, 6 1,225 s; the longest is 68 percent of the 1,800-second limit (on `f11c73332`'s run it was 1,127 s), and this landing moves shard 6's tail to shard 1 and shard 5's to shard 6. The witness module took 2,558 s on 3.12 on a heavily loaded host and 836 s on 3.14 (on `f11c73332`'s merged tree; 492 s on 3.12 in my first reading) here. Root should read every shard's oracle seconds on the pull request before merging.
- **A3. The dry console's code-diff byte figure differs between clones** (re-run): root's console 268,117 bytes, mine 268,069, while all eleven package files are byte-equal; the same 48-byte gap on each of the three mains I dried. The figure enters no text and is far below the hand's 400,000-byte threshold. Not investigated.
- **A4. "Told first" in the record against ruling 216** (carried, inputs unmoved: the unit's code is P's). The record holds a person with an open last-inch task, where 216's hand's reading would admit "or has a human going to them", and it releases a person whose task a named human resolved, which is not proof the person heard. Both are the unit's documented bar. NP-1, which will gate the replaced words on this record, should say which bar it takes.
- **A5. Carried from door 8287, still open** (inputs unmoved: `notify/dispatch.py`, `notify/send.py` and `notify/lifecycle.py` are not among the moved paths): a recalled prior whose item is `executed`, or `claimed` with a dead claimant, is a lasting state no reaper ends (dispatch's owner).
- **Dropped from my first reading:** its A5 (my registration then admitted RA-1's brief as this unit's body). This registration admits `W/6319/drafts/resign-a57-template.md`, a re-signing template, which fits this reading (this registration admits the same); I did not open it.

## Could not verify

- **34 rows of my queue were never run** (on any main of my readings), each with inputs that moved before `f11c73332` and so not carried: stop_during_hold-V, tenancy_guard-V, console_holds-V, confession-N, correction-N, restore_reach-N, journey_3_failure_stale_approvals-N, archmap-N, wording-N, suite_integrity-V, verification-V, db_template-V, landing_engine-V, ac10_crash_replay-V, console-V, human_act_actor-V, gate_shards-N, lifecycle-N, full_loop_rehearsal-N, cascade_wire-N, reason_visible-N, terminal_organ-N, walked_reach-N, console_escalations-N, console_text_boundary-N, policy_floors-N, revoked_during_hold-N, stop_during_hold-N, tenancy_guard-N, verification-N, suite_integrity-N, db_template-N, ac10_crash_replay-N, landing_engine-N. Left to CI.
- **CI's Linux 3.12 run of the merged tree:** not established; my 3.12 rows are macOS 3.12.14 (W/6406/venv312).
- **CI's shard times after this landing:** not established (A2); the module has never run in CI.
- **The person-data and ruling-text reasons** the manifest gives for holding ten of the 21 reports: not re-derived (my first reading counted path classes only and printed no span; the saves are unchanged).
- **Why the dry console's diff figure differs between clones** (A3): not established.
- **Root's run, gate, records and CI:** root's; I ran none of them.

## Slips, disclosed

- One command chained `git rev-parse --short=9` with two revisions; it failed ("Needed a single revision") and stopped the rest of that line, including the map check; I re-ran the two commands alone (item 3's figures are from the re-run).
- I re-used W/8320's `screens.sh`, `endings.py` and `worddiff.py`, copied or called as they were, with only main's id, the ceremony folder and the pin file changed in the copy (`sed`; the changed lines shown by `grep` before the run).

SAFE
