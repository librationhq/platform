*Saved verbatim from the report of door 8325 on GATE-PIN-ONLY; nothing below this line is added or removed.*

#8325 — DOOR (banner, the signing door, second reading): GATE-PIN-ONLY, PACKAGE on main e9eee22d2

Worker 8325, the signing door of stream L under root 6319 (Opus 5.5, high), the same reader who, as worker 8319, read this unit's head whole on main 1afecee3e. That first report (W/8319/FINAL.md) is a working read on a main that is gone; it signs nothing, and this report stands alone. I built none of this unit. Brief sha256 checked equal (`29170c2a…8df20`). Nothing pushed, no pull request, no `codex/*` ref; the engine's `check` and `dry` ran only against my own stand-in origin; `run`, `gate` and `records` ran only inside the engine test module's own fixtures. My folders: W/8325 and `<home>/Work/libration-worktrees/gpo-sign-8319/` (my clone and worktrees, kept from the first reading).

PACKAGE 1e020aae5e540aaf

- **Began:** 2026-11-15T01:11:02Z (06:41 IST; W/8325/STARTED). `git ls-remote` at 01:11:19Z: main `868ae69cb…`, called M2 below: the main my rows ran on, which this report names only so; `claude/gate-pin-only-recut-8318` at `730d0061c542b0d853700ed0eb535c859b2a6451` (TIP, unmoved); `claude/gate-pin-only-8203` at `f5b781827…`.
- **Closed:** 2026-11-15T03:17:04Z; main then e9eee22d2 (`git ls-remote` at 03:17:01Z, unmoved), the main this report signs.
- **The final maker's report:** `M-GATE-PIN-ONLY-recut-8318-report.md`, the manifest's `final_maker` path `exchange/session-2026-10-11-claude/M-GATE-PIN-ONLY-recut-8318-report.md` (read by `tomllib` from E's manifest copy, which `cmp` finds byte-equal to TIP's manifest). What I checked of it: its save in H's record folder is its header line, one empty line and W/8318/FINAL.md byte for byte, sha256 `f1013a46ef1e9ed1`, the digest the new DRY-STAMP pins; in my first reading I read its "For root", items 3, 4 and 6 and its file for the signing door whole, and re-derived by my own programs the claims my rows rest on (its two whole-module runs I checked against their logs; this time I ran, on the new merged trees, the module's tests whose inputs moved, item 5 and section "Amendment 1").

## Verdict in brief

- From 1afecee3e to M2, main moved by five landings (#410, #412, #413, #414, #415). None touched a path of this unit, the engine's code, `evals/`, `scripts/land.sh`, `.github/`, `tools/session.py` or the pyproject; under `tools/landing/` they added two manifests only (item 1).
- My own dry on M2 under main's engine: `PACKAGE 6bf329680e7e233b`, all ten files byte-equal with E/out, DRY-STAMP included. Against the package I read first, every changed word is the date, the base sha or the dated evidence folder name; every hand sentence stands byte-equal (item 2).
- The unit's five paths in the new merged tree are blob-equal to TIP's, as in the merged tree I read; no both-sides path (item 3).
- Ruling 64, in its own terms, holds as I gave it: one check weakened by design for one class, none bypassed; `gate.py` and the engine's test module are blob-equal on both mains (item 8).
- Rows whose inputs moved re-run on the new merged tree: on M2, every walker green on 3.12 and 3.14 except `test_suite_integrity` on 3.14, which amendment 1 superseded; the engine's moved-input tests green on both; on e9eee22d2, the rows that walk the manifests or the test list (item 5).
- **This report signs `PACKAGE 1e020aae5e540aaf` on main e9eee22d2** (root's amendment 1). My own dry there is byte-equal with root's package in every file. The two landings since M2 (#416, #417) moved none of the unit's paths, the engine's code, its test module or the register. The rows that walk main's manifests or its test list were re-run on the e9eee22d2 merged tree, and the rest are carried by blob id (section "Amendment 1").
- No blocking finding.

## Amendment 1: the package this report signs, on main e9eee22d2

I read root's amendment whole: `W/8325/ROOT-AMENDMENT-1.md`, sha256 `e3255dfb…6d522b678f` (equal to the one root gave); it is part of my brief. `git ls-remote` at 02:51Z: main `e9eee22d2…`; TIP unmoved at `730d0061c…`.

- **What moved, M2 to e9eee22d2** (`git diff --name-only`, `W/8325/ev/moved2-names.txt`): #416 and #417. That is 20 paths under `evidence/` and `ARCHITECTURE_MAP.md`, `db/migrations/0139_the_living_audience_is_compared.sql`, `fix_plan.md`, `packages/spine/criteria/people.py`, `packages/spine/notify/{audience_delta,draft,living_audience,living_candidate}.py`, `packages/spine/worker.py`, `packages/spine/tests/test_living_audience.py`, `packages/spine/tests/test_living_audience_cure.py`, `session/HANDOFF_LOG.md` and `tools/landing/manifests/ra-1-recut.toml`.
  - None of the unit's paths moved.
  - Blob ids at both mains: `tools/landing/gate.py` `917d38ba…`; the engine's test module `47bb9eb3…`; `exchange/CHECKER_CHANGES.md` `6ef87b8d…`; every `tools/landing/*.py` (the hash of their `ls-tree` lines, `2e5ebc46…`).
  - DB-APPLY-READINESS-RACE has not landed, so the register is no both-sides path.
- **My dry on e9eee22d2** (`python3 -I W/8325/scripts/dry8325b.py <S>`, the same program re-pointed at the new E and main; `W/8325/ev/dry-e9.txt`):
  - `CHECK: every pre-merge refusal passed for GATE-PIN-ONLY on main at e9eee22d2; register entry 66 is next; nothing written`.
  - `PACKAGE 1e020aae5e540aaf`.
  - `files: mine 10 root's 10 same names True`, every file `EQUAL` (`DRY-STAMP.json` included), `DIFFERING 0`. Clone porcelain 0. Hand copy `2035 entries, diff -rq rc 0`.
- **Against the package before it** (`E/prev-6bf329680e7e233b/`, word by word):
  - the message changes only the base word, `M2.` → `e9eee22d2.`;
  - the message and both banners change `0138 (F-3 #405)` → `0139 (RA-1 #417)` in "it adds no migration, so … stays main's last". This sentence is generated, and true: RA-1 added migration 0139, and the unit adds none;
  - the log entry and the four READMEs are byte-equal;
  - DRY-STAMP changes only `base`, `package` and three text digests. Its `date` (2026-11-15), `final_maker` (`f1013a46…`) and `manifest` (`9ed6e4a2…`) are unchanged;
  - every hand sentence is byte-equal, and the manifest copy is byte-equal to TIP's (`cmp`). The message is 11,436 bytes (`wc -c`), as root read.
- **The merged tree:** `git merge-tree --write-tree e9eee22d2 TIP` exits 0. I committed it as a throwaway, never pushed, at `6748c1d64` (`wt-m3`). `git diff --stat TIP 6748c1d64 -- <the unit's five paths>` prints nothing, and `git diff --name-only e9eee22d2 6748c1d64` prints exactly the five unit paths. There is no both-sides path.
- **The screens with this pin** (`gpo4-e9eee22d2-1e020aae5e540aaf.pin-4a86edf44577486a.json`, sha256 `4a86edf4…`; `W/8325/ev/screen-e9/`): twelve runs, each exit 0, and each output's first line begins with the brief's pin line (founder files 45; `grep -c` of the prefix = 1 in each). Over the ten texts the `FAILING HITS` are 1, 2, 3, 0, 3, 1, 2, 1, 1, 1 (banner-wrapped, banner, dry/land-msg, DRY-STAMP, land-msg, log-entry, the four READMEs), every row PRIOR, NEW 0. Over the manifest copy: `FAILING HITS: 4 | by class: {'NEW': 2, 'PRIOR': 2}`, with NEW rows at `:7` and `:58`, each length 13, QUOTED T2, as root read. Over the range: `FAILING HITS: 8 | by class: {'BRANCH-MESSAGE': 1, 'NEW': 1, 'PRIOR': 6}`, with its NEW row at `tools/landing/manifests/gate-pin-only.toml:58`, length 13. LEDGER (A9); I print no span.
- **Counts:** the unit's range is unchanged (TIP and its merge base 1afecee3e), so item 4's `added lines 458 | … plus sign 0 | … quote 0` stands. Root's figures are the same.
- **The saves and the record** (`python3 -I W/8325/scripts/saves8325b.py`, re-pointed at the new manifest copy): `rows 7 == glob matches: True`, `BAD 0`, with the same seven saves and digests as item 6. No `[[decisions]]` row, and no stated opening line (item 6). Every commit the new texts name is on origin: `1afecee3e`, `e9eee22d2` and `f12f9f05b` on main; `730d0061c` on the unit's branch; `f5b781827` on `claude/gate-pin-only-8203`.
- **Anything the two landings made false:** nothing. The only changed sentence is the generated migration line above, which is true. The unit's landed sentences speak of the engine, `.github/` and the pyproject, none of which moved.
- **Rows that walk main's manifests or its test list, re-run on the e9eee22d2 merged tree (3.12):**
  - the engine tests that walk `tools/landing` or the repository's `git ls-files` (`test_the_reversal_names_only_the_change_classes_the_unit_has`, `test_the_ledger_form_copies_the_tracked_tree_with_an_index_of_its_own_and_writes_nothing_in_the_clone`): `Ran 2 tests in 263.541s` `OK`;
  - `test_capability_ledger`: `Ran 3 tests in 15.081s` `OK`;
  - `test_fictional_register`: `Ran 13 tests in 197.463s` `OK`;
  - `test_archmap`: `Ran 13 tests in 45.528s` `OK`;
  - `test_session_tool`: `Ran 186 tests in 939.371s` `OK`;
  - `test_corpus`: `Ran 53 tests in 825.510s` `OK`;
  - `test_suite_integrity`: `Ran 6 tests in 476.321s` `OK`.
  - Each ran after both markers were checked absent (`W/8325/runs/rows.log`, the `x-` rows, 02:52Z to 03:16Z). No skip, no red.
- **Rows carried onto e9eee22d2:** every other row of items 5 and 9. The command that carries them is the name list above together with the blob ids: none of their inputs is in it. Those inputs are the engine's `.py`, its test module, `scripts/land.sh`, `evals/`, `.github/`, the pyproject, `tools/session.py`, `packages/spine/pii.py` and the register. The drives, tries and sabotages read only these, or git objects.
- **The deal:** by the tree's own `discover` and `partition` on `wt-m3` (`W/8325/ev/shard-e9.txt`) there are 179 modules, and `test_landing_engine` deals to **shard 1 of 6**.
- **Every shard's oracle seconds**, the step "Run the oracle" (`W/8325/ev/oracle-seconds-e9.txt`):
  - #417's run on its head 1149a4e66: 875, 525, 669, 325, 717, 762 (shards 1 to 6), each success;
  - main's newest completed push run, on 8e90377c0: 980, 547, 688, 403, 475, 558, each success;
  - main's push run on e9eee22d2 was in progress at 02:55Z: shards 1 to 5 took 674, 501, 586, 307, 644, each success, and shard 6 was still running.
  - Shard 1 (`test_landing_engine`'s) keeps at least 820 s under the 1,800 s row limit on these runs.
- **Ruling 64, restated for this main:** `gate.py` and the engine's test module are blob-equal at e9eee22d2 (above), so item 8's table is carried by that command and its sentence stands as written, on main e9eee22d2.

## BLOCKING

**None.**

## Advisory

- **A1. ADVISORY (carried, inputs unmoved): a records part's run stamp is unsigned, so a stamp rewritten by hand can bring any tree to a records gate, a workflow pin included. The ceiling is main's, not this unit's.**
  - Driven on 2026-11-14 (my drive h3, `W/8319/runs/d1b-item2-tip-312.txt` and `d2-item2-maingate-312.txt`). The engine staged records part 1; then I staged a declared pin and rewrote `RUN-STAMP.json`'s `tree` by hand. TIP's gate delegated, polled main's names, read the unit's signing door and let land.sh commit. Main's gate did the same except that it ran the statespec leg here.
  - Neither gate meets, for that part, the checks a code landing of the same pin meets before its gate: `check`'s sealed-move rule (`tools/landing/checks.py:358-360`), the dry, and a signing door on a package holding the pin. CI's check 1 admits a sealed path when every commit in range declares a founder basis (`evals/check_landing.py:621-628`), and every records message declares one (`tools/landing/__main__.py:94`).
  - The route belongs to the stamp, as main's own comment says (`tools/landing/__main__.py:61-62`). The unit adds no route. In the engine's own flow a records part cannot stage a workflow file: `records` refuses a dirty clone (`tools/landing/checks.py:403`), and the gate refuses a staged change its stamp does not hold (`tools/landing/gate.py:450-451`).
  - The inputs are unmoved on M2 (item 1's name list, and the engine's `.py` blobs equal, item 8).
  - A cure, if root wants one: the records gate refuses any staged path outside the part's destinations, its READMEs and the log. That would change main's records route, not this unit.
- **A2. LEDGER (carried): SM2, a records part admitting any workflow file, has no witness in the module, though the behaviour at TIP is right.**
  - `gate.py:459` calls `ci_defined_moves` the same way for every stamp kind. My drives h4 and h5 show a records part with a non-pin workflow change running the leg here, exactly as a code run does.
  - The witness would be a records-part twin of the L cases: `records --part 1` on the `pins` variant, a non-pin workflow line staged, the stamp's tree rewritten as `restage` does, and `gate --part 1` must print "runs here".
- **A3. LEDGER (carried): `tools/landing/CATALOGUE_MAP.md:289` says "(L1 to L19, one subTest each".** L4, L5, L6, L8, L14 and L16 each carry several subTests. The sentence is not false about behaviour. Cut cure: delete "one subTest each".
- **A4. LEDGER (carried): `tools/landing/gate.py:182`, the comment on `WORKFLOW`, says "The only paths `pin_only` reads".**
  - `pin_only` also reads `packages/spine/pyproject.toml` (`:332`). Two lines below (`:186`) and its docstring (`:303-309`) state that read.
  - Read as the paths the predicate is asked to judge (`:349`), the comment holds. No behaviour rests on it.
  - Cut cure: "reads" → "judges". If root reads a code comment as a sentence about what the engine does, this is the row to look at.
- **A5. LEDGER (carried): the banner's "4 carried door reports read it".** Three of the four read f5b781827 on an earlier main. This is the engine's generated count, a class root ruled to the wording ledger on 2026-11-11 (door 8141's A1 to A4).
- **A6. ADVISORY (re-derived): the engine's test module now deals to shard 1, not shard 6.** The new test modules moved the deal: 179 modules on e9eee22d2. Shard 1's oracle step took 875 s on #417's run and 980 s and 674 s on main's two newest push runs, and on M2's pushes 1,087, 873 and 1,075 s, all against 1,800 s a row (section "Amendment 1" and item 9). The two witnesses took 188 s on 3.12 here, measured on 2026-11-14.
- **A7. ADVISORY (carried, inputs unmoved): door 8227's A1 (the exposure class), A2 (the token form) and A3 (shapes that delegate only when main holds them) still stand.**
  - All 75 of its tries plus my 11 gave the same verdicts under TIP, P and main's gate on 2026-11-14.
  - Their inputs are unmoved: `gate.py` at the three revisions are git objects; main's `.github/`, pyproject and the three delegation files are not in item 1's list.
  - A push-only workflow's declared pin delegates (Z2b), the A3 class.
- **A8. ADVISORY (carried): a `.GitHub/` path cannot be driven by writing files on this laptop's case-folding file system.** The predicate-level try O12a delegates under all three gates.
- **A9. LEDGER (re-run): the screen's NEW rows.** Manifest lines `:7` and `:58`, each length 13, QUOTED T2 (`:58` also on the range), and the range's BRANCH-MESSAGE row in the unit's second commit message. I print no span.
- **A10. ADVISORY (carried): a slip in my own first invocation.** I ran the classes interleaved, which made the fixture's class cache name a removed folder and gave `errors=2`. The grouped re-run was green on 2026-11-14. This reading ran named tests of one class per process only (item 5).
- Dropped from the first reading: its "shard 6 keeps 696 s" figure (the deal moved, A6) and its main 1afecee3e lines, now superseded by item 2.

## Could not verify

- CI on this landing's pull request: Linux, the shard the module now deals to, and its time.
- Linux 3.12: my 3.12 rows ran in the macOS venv W/6406/venv312.
- The real land.sh against GitHub, `gate.hold` on the host, and the merge.
- How the CI records door would read a workflow change inside a records pull request (A1).
- The landings that come before this unit's gate (the last records part, RA-1, perhaps DB-APPLY-READINESS-RACE). Item 10 lists each row's inputs.

## Item 1. What moved

`git diff --stat 1afecee3e M2`: 278 files, +12,189 −95 (`W/8325/ev/moved-names.txt`). Of them, 269 are under `evidence/`. The other nine are `ARCHITECTURE_MAP.md`, `fix_plan.md`, `packages/spine/notify/confession.py`, `packages/spine/notify/correction.py`, `packages/spine/notify/restore_reach.py`, `packages/spine/tests/test_confession_told_first.py`, `session/HANDOFF_LOG.md`, `tools/landing/manifests/f-2-record-names.toml` and `tools/landing/manifests/hr2-tell-first.toml`.
- **Among the unit's five paths:** none. A `grep -x` of the five names in the list prints nothing.
- **The engine:** only the two new manifests under `tools/landing/`. Every `.py` blob under `tools/landing/` is unchanged: the hash of the `ls-tree` lines of `tools/landing/*.py` is `2e5ebc46…` at both mains. `evals/check_landing.py`, `scripts/land.sh`, `.github/`, `evals/`, `tools/session.py` and `packages/spine/pyproject.toml` are not in the list.
- **The inputs of my rows that moved:** these are the inputs of the tree walkers and of five engine tests that read the repository. The walkers are `test_corpus`, `test_capability_ledger` and `test_fictional_register` (the whole tracked tree), `test_session_tool` and `test_suite_integrity` (the tests folder, which gained a module) and `test_archmap` (`ARCHITECTURE_MAP.md`). The five engine tests read `tools/landing` by `rglob` (now holding two more manifests), `git ls-files` of the repository, or the real oracle in the repository (item 5). The log and `fix_plan.md` moved; the dry reads both, so the dry was re-run (item 2).

## Item 2. The texts

`python3 -I W/8325/scripts/dry8325.py <S>` (`W/8325/ev/dry.txt`) is my first reading's dry program with E and main re-pointed (diff `W/8325/ev/dry8325.diff`). It builds a stand-in bare origin at M2 with the unit's branch at TIP, a clone of it with the GitHub URL rewritten, and a stand-in hand holding a byte copy of H's record folder (`2033 entries, diff -rq rc 0`). It runs main's own engine and E's manifest copy; the local date is 2026-11-15.
- `check: exit 0`: `CHECK: every pre-merge refusal passed for GATE-PIN-ONLY on main at M2; register entry 66 is next; nothing written`, equal to E/check-console.txt's last line.
- `dry: exit 0`, then `PACKAGE 6bf329680e7e233b`. The code PR's diff is 121,155 bytes, under the 400,000-byte threshold.
- `files: mine 10 root's 10 same names True`. Every file is `EQUAL`, `DRY-STAMP.json` included, and `DIFFERING 0`. My clone's porcelain after the dry: 0.

Against the package I read first (`E/prev-70a598e563beeff7/`), word by word, line by line (my `difflib` program over all nine texts, each line pair split on spaces):
- Every text keeps its line count (52, 52, 7, 1, 78, 16, 16, 16, 15).
- The only words that changed are these:
  - the date `2026-11-14` → `2026-11-15` (banner heading, log heading, the README headings);
  - the dated folders `evidence/doors/gate-pin-only-2026-11-14/` and `evidence/makers/…` → `…-2026-11-15/`;
  - in the message, the base word of "This landing's base is main at `1afecee3e.`" → `M2.`.
- DRY-STAMP changes `date`, `base`, `package` and the texts' digests. Its `final_maker` (`f1013a46…`) and `manifest` (`9ed6e4a2…`) are unchanged.
- Each change is a generated line. Every other line of every text is byte-equal, and so every hand sentence (the substance, what it does not do, the checker moves, the reversal and the basis statement) stands byte-equal. The manifest copy is byte-equal to TIP's manifest (`cmp`).
- The hand sentences that speak of main, a base or a number, re-read against M2:
  - "This landing's base is main at M2": true.
  - "lands as entry 66, the next number in main's register at this base … 65 (BANNER-COPIES-ENDINGS #409)": true. The register is not in item 1's list, and the CHECK prints entry 66.
  - "it adds no migration, so 0138 (F-3 #405) stays main's last" and the ENABLE anchors 116 and 69: `db/` is not in the list.
  - "of the 14 files `tools/stranger_sources.json` binds, it touches none": the file is unmoved.
  - "2 of the module's 176": the engine module is unmoved (item 8).
  - "the stranger-source contract and the capability ledger as main has them": unmoved.
  - "3 commits over 1afecee3e" and "+458 −10 over 1afecee3e": these name the branch's own base, which is still the merge base of TIP and M2 (`git merge-base`), so they are true.
- The endings: the banner copies `4 ending SAFE` and the message copies `: SAFE — ` for 8218, 8226 and 8227. Their bytes are unchanged from the first package, and each door's last line is `SAFE` (its save is unchanged, item 6). Each stands exactly, in the bare form main's engine gives.

## Item 3. The merged tree

`git merge-tree --write-tree M2 TIP` exits 0 (no conflict). I committed it locally as a throwaway, never pushed: `99d26de31`, kept as my `refs/keep/m2` and worktree `wt-m2`.
- `git diff --stat TIP 99d26de31 -- <the unit's five paths>` prints nothing: the five paths are blob-equal to TIP's, as they were in the merged tree I read first (on 1afecee3e TIP was the merged tree).
- `git diff --name-only M2 99d26de31` prints exactly the five unit paths.
- No path is touched on both sides, so no merge row is re-derived. The manifest's one row, `register-append` for `exchange/CHECKER_CHANGES.md`, applies to an unmoved main register, and the dry's resolution line is unchanged.

## Item 4. Ruling 241

- The screen's sha256 begins `e71283…` and equals the brief's; the pin file `gpo3-M2-6bf329680e7e233b.pin-4a86edf44577486a.json` has the sha256 given to `--pin-sha256` (`4a86edf4…`).
- Twelve runs, each exit 0, and each output's first line begins with the brief's pin line (manifest sha256 `4a86edf4…40e7b6d5`, founder files 45; `grep -c` of that prefix = 1 in each; `W/8325/ev/screen/`).
  - Over the ten texts of E/out the `FAILING HITS` are 1, 2, 3, 0, 3, 1, 2, 1, 1, 1 (banner-wrapped, banner, dry/land-msg, DRY-STAMP, land-msg, log-entry, README-doors, README-makers, README-records-1-doors, README-records-1-makers). Every row is PRIOR; NEW 0.
  - Over the manifest copy: `FAILING HITS: 4 | by class: {'NEW': 2, 'PRIOR': 2}`, as root read. The NEW rows are `gate-pin-only.toml:7` and `:58`, each length 13, class QUOTED T2. LEDGER (A9).
  - Over the unit's range (`<clone> TIP --frm 1afecee3e`, the merge base): `FAILING HITS: 8 | by class: {'BRANCH-MESSAGE': 1, 'NEW': 1, 'PRIOR': 6}`. The NEW row is `tools/landing/manifests/gate-pin-only.toml:58`, length 13. The BRANCH-MESSAGE row is in the unit's second commit message, which the squash does not land. LEDGER (A9).
- The counts, from `git -c core.quotePath=false diff -U0 1afecee3e TIP`, read by hunk position (my program over `W/8325/work/unit-U0.diff`): `added lines 458 | added lines whose text begins with a plus sign 0 | header paths git would quote 0`. These equal root's.
- `person_terms.py --file` over the eleven texts and the manifest copy: `person terms: NEW 0 in 11 file(s)`. My first reading's range scan (`NEW 0, INHERITED 0, over 20 new object(s) of 1afecee3e..730d0061c`) is carried: the range is the same two objects.

## Item 5. Runs

All rows used `SPINE_TEST_WORKER=8325`, one module (or one named set) per process, with cwd my worktree of the new merged tree (`wt-m2`, 99d26de31). 3.12 is W/6406/venv312; 3.14 is `Python 3.14.3`. My runner (`W/8325/scripts/run8325.sh`) checked both `W/STREAMS/GATE-ACTIVE` and `W/STREAMS/HOLD-READERS-6319`, and the oracle count, before every module (item 11).

**Re-run, inputs moved:**

| row | 3.12 | 3.14 |
|---|---|---|
| the engine tests whose repository inputs moved (`test_the_reversal_names_only_the_change_classes_the_unit_has`, `test_the_ledger_form_copies_the_tracked_tree_with_an_index_of_its_own_and_writes_nothing_in_the_clone`, `test_the_real_oracle_runs_every_leg_but_statespec_under_delegation_and_every_leg_without`, `test_the_supplied_unit_reversal_scopes_keep_functional_dependencies_and_preserve_proof`) | `Ran 4 tests in 89.884s` `OK` | `Ran 4 tests in 118.502s` `OK` |
| `test_corpus` | `Ran 53 tests in 269.265s` `OK` | `Ran 53 tests in 456.696s` `OK` |
| `test_capability_ledger` | `Ran 3 tests in 4.443s` `OK` | `Ran 3 tests in 5.684s` `OK` |
| `test_fictional_register` | `Ran 13 tests in 92.641s` `OK` | `Ran 13 tests in 112.152s` `OK` |
| `test_session_tool` | `Ran 186 tests in 349.276s` `OK` | `Ran 186 tests in 605.828s` `OK` |
| `test_suite_integrity` | `Ran 6 tests in 429.606s` `OK` | stopped by me at 02:58:26Z after amendment 1 (superseded by the e9eee22d2 row) |
| `test_archmap` | `Ran 13 tests in 32.957s` `OK` | not started (amendment 1) |
| `test_check_landing` | `Ran 103 tests in 668.981s` `OK` | not started (inputs unmoved; carried) |
| `test_landing_control` | `Ran 46 tests in 203.013s` `OK` | not started (inputs unmoved; carried) |
| `test_t3_trail` | `Ran 17 tests in 0.051s` `OK` | not started (inputs unmoved; carried) |

- **The engine module whole: started, then stopped by me.** I started it on 3.12 at 01:33:25Z (e1). At 01:47:09Z it had run 20 of 176 tests in 13 minutes, on a host with 72M of memory unused (`top`), so I stopped my own process and ran instead the four tests whose inputs moved (e3, above). Every other test of the module reads only the files `grep -n REPO` names in it, which are unmoved, and its fixtures, which are built from those. So the whole module was not re-run in this reading; its inputs other than those four tests' are unmoved since my first reading.

- **Why the whole engine module.** Five of its tests read the repository itself, and two of those reads moved:
  - `test_the_reversal_names_only_the_change_classes_the_unit_has` walks `tools/landing` by `rglob`, which now holds two more manifests;
  - `test_the_ledger_form_copies_the_tracked_tree_with_an_index_of_its_own_and_writes_nothing_in_the_clone` calls `merged.ledger` on the repository, whose `git ls-files` moved.
  - The other three are `test_the_real_oracle_runs_every_leg_but_statespec_under_delegation_and_every_leg_without` (it changes into the repository), `test_the_supplied_unit_reversal_scopes_keep_functional_dependencies_and_preserve_proof` (named manifests) and `r241_runs` (the rulings files). I located all five with `grep -n REPO` over the module and an `ast` map of line to test. So an input of the module moved. I ran those four tests on both interpreters; the whole-module run is explained below the table.

**Carried, inputs unmoved.** The command that shows the inputs unmoved is item 1's name list (`git diff --name-only 1afecee3e M2`). None of these rows' inputs is in it: `tools/landing/*.py`, the engine test module, `scripts/land.sh`, `evals/`, `.github/`, `packages/spine/pii.py`, `packages/spine/tests/sqltext.py` and `tools/session.py`. These rows read only those, or git objects:
- **Item 1 of the first reading:** the re-cut's proof, run on 2026-11-14 from 15:00Z. Git's three-way merge of c6663adb0, 1afecee3e and f5b781827 reproduced the three engine files at TIP byte for byte. My syntax-tree table found exactly three nodes changed on both sides (gate.py's module docstring, `LandingEngine.gated`, `LandingEngine.prepare_gate`) and no fourth, and every control turned its table red. Its inputs are git objects.
- **Drives through the gate verb**, 28 cases under TIP's gate and main's gate side by side (`W/8319/runs/d1b-item2-tip-312.txt`, `Ran 17 tests in 220.702s` `OK`; `d2-item2-maingate-312.txt`, `Ran 17 tests in 203.376s` `OK`; run on main 1afecee3e, 15:16Z to 15:20Z on 2026-11-14). The statespec decision differs only where `pin_only` admits a workflow file's whole change. That happens for a code landing (D1, D2), for a records part whose stamp was rewritten by hand (h3, A1), and for a push-only workflow's pin and a reordering of pins inside a line (Z2b, Z3b, the A3 and stated-ceiling classes). Every other case gives the same line under both gates:
  - (a) and (g), (e) and (f): code landings, records parts and joint parts that move nothing under `.github/` delegate under both.
  - (c) and (d): a pin with another workflow line, and a non-pin line, run here under both, and the union poll refuses a renamed job.
  - (h1): `records` on a clone holding a pin refuses, `REFUSE: tree dirty`.
  - (h2): a pin staged after `records` is refused by the staged-tree binding.
- **The predicate-level tries** (`W/8319/runs/tries/`): 86 tries under TIP, P and main's gate on both interpreters, `errors: []`, each of 8227's 75 equal to its own recorded verdict. The brief's named attacks went through the gate verb: a renamed step, a second job, a reordered block, an added or deleted file, a symbolic link, look-alike paths, non-UTF-8 bytes and a NUL. Each ran here wherever main's gate also did, except the admitted class.
- **The sabotages on 3.12** (`W/8319/runs/s-*.txt`), with the unit's two witnesses red as follows:
  - MAIN (main's own `gate.py`): red in D1 and D2;
  - S14: red in L17 and L18;
  - S16: red in exactly ten cells, the matrix's prediction;
  - after each, `gate.py` was restored with porcelain 0.
  - The inputs are `gate.py` and the test module, both blob-equal (item 8).
- **The witnesses and the eight tests of #387 and #402** (`Ran 2` and `Ran 8` on both interpreters, `OK`, run on 1afecee3e on 2026-11-14). Their inputs (the fixture template built from the files `grep -n REPO` names, `tools/landing/*.py` and `scripts/land.sh`) are unmoved.
- **My first reading's 3.14 rows** of `test_landing_control`, `test_check_landing` and `test_t3_trail` (`Ran 46`, `Ran 103`, `Ran 17`, `OK`): carried, inputs unmoved (`evals/check_landing.py`, `scripts/land.sh`, `tools/session.py` and `packages/spine/pii.py` are not in item 1's list); each was also re-run on 3.12 on M2's merged tree, above.

No red is tied to the unit.

## Item 6. The saves and the record

`python3 -I W/8325/scripts/saves8325.py` (my first reading's program, re-pointed at E's new manifest copy; `W/8325/ev/saves.txt`):

| save | bytes | sha256 (8) | row | body == its true source | last line |
|---|---|---|---|---|---|
| `M-GATE-PIN-ONLY-8203-report.md` (lane) | 57,721 | `2e414605` | equal | W/8203/FINAL.md | INCOMPLETE |
| `M-GATE-PIN-ONLY-8216-report.md` (lane) | 13,305 | `c861d6a5` | equal | W/8216/FINAL.md | INCOMPLETE |
| `DOOR-GATE-PIN-ONLY-precheck-8218.md` (lane) | 43,433 | `b82d7742` | equal, `last` SAFE | W/8218/FINAL.md | SAFE |
| `DOOR-GATE-PIN-ONLY-ordinary-8226.md` (lane) | 71,616 | `cafb234d` | equal, `last` SAFE | W/8226/FINAL.md | SAFE |
| `DOOR-GATE-PIN-ONLY-bypass-8227.md` (lane) | 41,520 | `c54026d1` | equal, `last` SAFE | W/8227/FINAL.md | SAFE |
| `INV-GATE-PIN-ONLY-8197.md` (not carried) | 36,507 | `f94f2d1e` | — | W/8197/FINAL.md | a sentence |
| `M-GATE-PIN-ONLY-recut-8318-report.md` (final maker) | 50,178 | `f1013a46` | at-dry; DRY-STAMP pins `f1013a46…` | W/8318/FINAL.md | COMPLETE |

- The glob `exchange/session-2026-10-11-claude/*-GATE-PIN-ONLY-*` matches exactly these seven (`rows 7 == glob matches: True`): `lane` 5, `not_carried` 1 and the final maker. `BAD 0`. A control planted one byte in the 8227 save and gave `BAD 1`.
- **The two record checks:**
  - The manifest's top-level tables are `basis`, `deps`, `merge`, `records`, `substance` and `unit`, and `decisions rows: 0` (`tomllib`). So no `[[decisions]]` row names a door, and none lacks a `DOOR-` save.
  - Its `[records]` keys are `door_tag`, `final_maker`, `globs`, `lane` and `not_carried`. It states no opening line for its saves, so that check has nothing to compare. The saves all open with the same unit-form header, `*Saved verbatim from the report of <role> <n> on GATE-PIN-ONLY; …`.
  - Neither check finds a mismatch.
- **Maker 8216's INCOMPLETE:**
  - It rides the records lane, part 1, with its own last line in its bytes. The records README's verdict cell reads "see its last line".
  - The message names it only as one of part 1's two maker reports, beside "A maker's or an investigator's report is a claim, not a check".
  - Nothing that lands says its round finished. That maker 8318 ran the row 8216 left is in 8318's own carried report.
  - These texts are byte-equal to the first package's but for the dated folder (item 2).
- **Commits the texts name:** a `grep` of 7-to-40-hex words over E/out and the manifest, checked after a fetch of every origin head at 01:11Z:
  - `1afecee3e`, `M2` and `f12f9f05b` are on main;
  - `730d0061c` is on origin's `claude/gate-pin-only-recut-8318`;
  - `f5b781827` is on origin's `claude/gate-pin-only-8203`.

## Item 7. Anything the landings made false

Where I looked:
- every word that changed between the two packages (item 2);
- every hand sentence and generated sentence of the new texts that names main, a base, a date or a number (item 2's list);
- the unit's own landed sentences: the register entry, the two catalogue rows, `gate.py`'s docstrings and comments, and the test module's docstrings. These are blob-equal (item 3), and each speaks of the engine, `.github/` or the pyproject, none of which moved. The comment above `install_lines` says main's workflows hold no anchor, alias or second document; it still holds because `.github/` is unmoved.

Nothing true on 1afecee3e is false on M2. Two figures of my first reading moved:
- the log line of the dry (`after the log's line 1987`, was 1957), console only;
- the code PR's measured diff (121,155 bytes, was 124,176), console only.

Neither is in a text.

## Item 8. Ruling 64, again and in its own words

- **The blobs.** `git rev-parse <rev>:tools/landing/gate.py` gives `917d38ba…` at both 1afecee3e and M2. `packages/spine/tests/test_landing_engine.py` gives `47bb9eb3…` at both. So do `scripts/land.sh` (`3a5d9478…`) and `evals/check_landing.py` (`0d0bb803…`), and every `tools/landing/*.py` blob (the hash of their `ls-tree` lines is `2e5ebc46…` at both).
- **The table is carried with that command.** By syntax tree, TIP's `gate`, `check_run_names`, `stamp_of`, `delegated_capture`, `oracle_legs`, `disclosure`, `hold` and `base_check_landing` are main's own bytes. The only check whose result can differ is the statespec decision that `ci_defined_moves` makes (`gate.py:459` at TIP).

| case | main's gate | TIP's gate | difference, and what stands in its place |
|---|---|---|---|
| nothing under `.github/`: code landing, records part, joint part, a records part after a pin landing | every gate check; leg delegated; delegated-capture test; union poll | identical | none |
| a declared pin, code landing (D1, D2) | every check; the statespec leg run here; the no-delegation-line test; poll | every check; leg delegated; delegated-capture test (every other leg of main's oracle a pass or its waiver, no statespec command); poll | the local statespec run is replaced by CI's six shard jobs on the exact head, required by the unchanged poll (every check run of main's names and the landing's, every attempt `completed|success`) |
| any other workflow change, with or without a pin | every check; leg here; union refuses a renamed job | identical | none |
| a records part with a workflow change, in the engine's flow | refused before any gate (`tree dirty`) or by the staged-tree binding | identical | none |
| a records part with a declared pin, stamp rewritten by hand | every gate check; leg here | every gate check; leg delegated | as the declared-pin row; the pre-gate checks a code landing meets are skipped by the rewrite under both gates (A1) |

- **The weakening.** In coverage of what lands the stand-in is not weaker: the shards run every statespec module on the exact head with the declared package installed. In independence it is weaker: what is given up is a second run on another machine before the pull request. The register entry names that, and root ruled it admissible for this one class on 2026-11-12 at 11:19 IST under ruling 330.

**My sentence, in ruling 64's terms, restated on main M2:** I set the old checks on these bytes beside the new ones. One check is weakened, by design and for one class only: the gate's local run of the spine-statespec leg, for a landing of any stamp kind whose only change under `.github/` is a workflow file whose whole change `pin_only` admits as declared pins, is now left to CI's six shard jobs under the unchanged poll. No other check is weakened, and none is bypassed.

## Item 9. What the five landings moved that an engine unit meets

- **Rows that walk main's manifests:**
  - the engine test `test_the_reversal_names_only_the_change_classes_the_unit_has`, which uses `rglob` over `tools/landing`;
  - `test_session_tool`, which walks `tools/`;
  - `test_corpus`, `test_capability_ledger` and `test_fictional_register`, which walk the whole tracked tree;
  - and, for the dry, the engine's own `check`, which read M2's manifests and passed.
- **Rows that walk the test list:** `test_suite_integrity`, `test_session_tool` (the tests folder) and the shard deal.
- All of these re-ran (item 5). The engine module's other tests read only the named files listed in item 5, all unmoved.
- **The deal.** By the tree's own `discover` and `partition` on the new merged tree (`python3 -I W/8319/scripts/shard8319.py <wt-m2>`, `W/8325/ev/shard.txt`) there are 177 modules (176 before). `test_landing_engine` now deals to **shard 1 of 6**, which holds 30 modules (it was shard 6 on 1afecee3e). The unit adds no module, so the deal on main M2 is the same.
- **Shard 1's oracle seconds on main's newest push runs** (the ai-code-gates workflow, each completed success; `W/8325/ev/push-oracle-seconds.txt`):
  - M2: shard 1 1,087 s (the others 546, 544, 371, 462, 731);
  - 3e25b552e: 873 s;
  - 33b9030a3, the first push with the added module: 1,075 s.
  - The limit is 1,800 s a row (`evals/run_evals.py:267`), so shard 1 keeps at least 713 s on these runs. The unit's two tests cost 188 s on 3.12 here (A6).

## Item 10. What comes after, and each row's inputs

The next mains bring a records part, RA-1 and perhaps DB-APPLY-READINESS-RACE. Each row and the paths it rests on:

| row | its inputs | a records part (log and `evidence/`) moves it | RA-1 (migration, `packages/spine/`, two test modules, the map) | DB-APPLY-READINESS-RACE (`db/apply_harness.py`, a test module, maybe the register) |
|---|---|---|---|---|
| re-cut proof, ruling-64 table, drives, tries, sabotages | the engine's `.py`, its test module, `scripts/land.sh`, `evals/`, `.github/`, the pyproject, `tools/session.py` | no | no, unless it touches these | no for the engine. If it appends to `exchange/CHECKER_CHANGES.md`, the register becomes a both-sides path, and the `register-append` row and entry number must be re-derived (number 67) |
| the dry and its texts (items 2, 4) | main's tip, the log, `fix_plan.md`, the register, the hand's record folder | yes: re-dry | yes | yes |
| the saves (item 6) | H's record folder | no | no | no |
| the walkers (`test_corpus`, `test_capability_ledger`, `test_fictional_register`, `test_session_tool`, `test_suite_integrity`, `test_archmap`) | the tracked tree, the tests folder, `ARCHITECTURE_MAP.md` | yes (the tree) | yes | yes |
| the engine module whole | the module, `tools/landing`, `git ls-files` of the repository | yes (`ls-files`) | yes | yes |
| `test_check_landing`, `test_landing_control`, `test_t3_trail` | `evals/check_landing.py`, `scripts/land.sh`, `tools/session.py`, `packages/spine/pii.py`, the T3 trail | no | only if it touches these | no |
| the shard deal and CI seconds | the tests folder | no | yes (two test modules) | no |

## Item 11. The clock, the host, the waits

- **Waits** (`W/8325/runs/waits.log`, my runner's reads): both markers stood from my first read at 01:15:12Z to 01:32:25Z. The gate marker alone stood again from 02:12:02Z to 02:26:06Z. No module of mine started while either stood. Two stops of my own runs, each recorded with its time: e1 at 01:47:09Z; and after amendment 1, my 3.14 queue at 02:52:23Z and its running row at 02:58:26Z.
- **My clock:** began 2026-11-15T01:11:02Z. The waits (about 32 minutes) do not count, per the brief.

Slips:
1. Twice zsh's `${var:modifier}` rule bit an unbraced `$r:tools/…` (it printed the sha with `ools/…`), and once `==` inside `echo` was read as a command. I re-ran each command with braces and without the `echo` (items 1 and 8 quote the second runs).
2. One `git -C clone worktree add` with a relative name made a stray worktree inside my own clone. I removed it with `git worktree remove`.
3. My first screen loop counted the pin line with `grep -x`, but the screen prints the line with its file list after it, so it counted 0. I counted again by prefix (1 in each).
4. A screen loop and a wait loop each passed the tool's 120-second foreground limit and were moved to the background. Nothing was lost; I read their output files.

Containers: I created none (`docker ps -a` names holding 8325: 0).

## For root

- No blocking finding. The ruling-64 sentence of item 8 is restated on M2.
- Ledger rows: A2, A3, A4, A5, A9. Advisories: A1, A6 (the module now deals to shard 1), A7, A8, A10.
- For the amendment after the next landings: item 10's table names what each row rests on. A register entry appended by another unit makes `exchange/CHECKER_CHANGES.md` a both-sides path, and that is the one row of mine that would need re-deriving rather than a re-dry.

SAFE
