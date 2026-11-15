*Carried by the landing engine, the account's home directory written as `<HOME>` (ruling 287), 32 times; the original's sha256 is `f1013a46ef1e9ed1`, as this directory's README records.*

*Saved verbatim from the report of maker 8318 on GATE-PIN-ONLY; nothing below this line is added or removed.*

#8318 — MAKER: GATE-PIN-ONLY, the re-cut onto main and its landing prep

## For root

- Branch `claude/gate-pin-only-recut-8318`, head `730d0061c542b0d853700ed0eb535c859b2a6451`, commits c1, c3 and c4 over M = `1afecee3eeaa619df8bae053e3a901c3148fba02` (main at my start; unchanged at 14:51:36Z by `git ls-remote`, with no pull request open). Nothing pushed.
- Carry: the three engine files were merged three ways (base B, ours M, theirs P). `git merge-file` and `git merge-tree` agree byte for byte, with no conflict. In all four changed files, every changed line of B..P equals the changed line of M..H in sign, text and order.
- Equal to P by syntax tree: every node the unit alone changed, the two witnesses among them. Equal to M: every node main alone changed. Changed on both sides: `gate.py`'s module docstring and the test module's `gated` and `prepare_gate`. H holds both sides' edits of each, exactly the merge of the two. The counts are in item 3.
- Main required no change (no c2): the witnesses and the module were green at the carry, unchanged.
- Meeting points (FOR-THE-SIGNING-DOOR.md section 2): main's records route and union poll call or sit beside the unit's `ci_defined_moves`. Records and joint parts that move nothing under `.github/` delegate. A part after a pin landing delegates. A part moving a non-pin workflow line runs here, and the union then refuses. A part moving a declared pin would delegate: the rule is not tied to the stamp's kind.
- Witnesses, 3.12 then 3.14:
    r101-wit-312 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.12.14 | 2026-11-14T13:47:19Z..2026-11-14T13:49:49Z | unittest procs at start 1 | docker 0.035796s | exit 0 | Ran 2 tests in 142.417s | OK
    r301-wit-314 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.14.3 | 2026-11-14T14:00:35Z..2026-11-14T14:03:05Z | unittest procs at start 1 | docker 0.042990s | exit 0 | Ran 2 tests in 147.671s | OK
- Sabotages: every predicted cell of the unit's own sabotages went red end to end, and MAIN's own `gate.py` turns D1 and D2 red (item 4 and FOR-THE-SIGNING-DOOR.md section 3). My SM1 (the poll) is red in D1, D2 and two of main's tests. My SM2 (a records part admits any workflow file) is red only in my drive: the module has no witness for it. That is a ledger point, not cured.
- The engine module WHOLE: see the two rows below (3.12 then 3.14).
    r302-engine-312 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.12.14 | 2026-11-14T14:03:05Z..2026-11-14T14:15:16Z | unittest procs at start 1 | docker 0.043245s | exit 0 | Ran 176 tests in 721.632s | OK
    r303-engine-314 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.14.3 | 2026-11-14T14:15:16Z..2026-11-14T14:31:16Z | unittest procs at start 1 | docker 0.045528s | exit 0 | Ran 176 tests in 950.739s | OK
- Interim dries (local date 2026-11-14, interim save), `check` under main's engine; the PACKAGE lines and the message bytes are in item 7.
    stand-in i engine main check: exit 0 | CHECK: every pre-merge refusal passed for GATE-PIN-ONLY on main at 1afecee3e; register entry 66 is next; nothing written
    stand-in ii engine main check: exit 0 | CHECK: every pre-merge refusal passed for GATE-PIN-ONLY on main at 4c786ba6b; register entry 67 is next; nothing written
- The final pair of dries, over this report's save, is in W/8318/COMPLETION.json.
- Saves root copies: W/8318/saves/ (the history saves and my own `M-GATE-PIN-ONLY-recut-8318-report.md`, made after this file's last byte); placed by the lane test at M:
    lane 5: M-GATE-PIN-ONLY-8203-report.md, M-GATE-PIN-ONLY-8216-report.md, DOOR-GATE-PIN-ONLY-precheck-8218.md, DOOR-GATE-PIN-ONLY-ordinary-8226.md, DOOR-GATE-PIN-ONLY-bypass-8227.md; not_carried 1: INV-GATE-PIN-ONLY-8197.md
- Left to CI: everything not in item 6's rows. For shard 6 the main run's oracle step is quoted in item 6.
- Ledger rows for root: the screen's NEW row (manifest `door_tag` line, byte-equal to P's) and its BRANCH-MESSAGE row (c3's subject); the catalogue row's loose "one subTest each" (from 8216/8218); SM2's blind spot.
- Owed rows (item 6): the engine module, the walkers, `test_check_landing` and `archmap --check`, each green on 3.12 and 3.14. `evals/check_landing.py --base M --head H` refuses on check 3 alone (no landing-basis trailer, expected on a maker head).
- A gate marker stood from at least 14:18:36Z to 14:24:37Z while r303 (the module on 3.14) ran. It finished, as agreed, and is named in STATE.md. No wait was needed.
- Scans (lines in item 10): push_scan `walled paths: 0`, each address hit a commit's co-author trailer; wall_paths `wall paths: 0`; person_terms `NEW 0`.
- STOP: none.

## 1. Preflight

Clock: started 2026-11-14T13:41:53Z (W/8318/STARTED). `date -u` → `Sat Nov 14 13:42:49 UTC 2026`; `date` → `Sat Nov 14 19:12:49 IST 2026`. The brief's sha256 is `f0109f6d9ddb61d69a63560f1e137e049eb217b9cf02799aaec5a5df0e1b85f7`, as given. GATE-ACTIVE, DRAIN and NO-NEW-WORKERS were absent. The interpreters were `Python 3.14.3` and `Python 3.12.14`, each with `psycopg 3.3.4`. `docker ps -a` names holding 8318: `0`. Root's tools: push_scan `9e80d041…`, wall_paths `ec76e45b…`, person_terms `2187bec7…`, r241_screen `e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf` (as pinned). The history FINAL.md digests are in `ev/history-final-sha.txt`. My watcher started at 13:43:36Z (pid in gate-waits/watcher.pid).
    Sat Nov 14 13:42:55 UTC 2026
    55c3778cc1805abe590d4ae773990d00cb11b858	refs/heads/claude/banner-copies-endings-recut-8290
    f5b781827efc3a2e603036e3611b046e1effccc3	refs/heads/claude/gate-pin-only-8203
    1afecee3eeaa619df8bae053e3a901c3148fba02	refs/heads/main
    rc=0
    []
    rc=0

The landings between B and M that touched the unit's files (`git log B..M -- <file>`): `gate.py`: GATE-POLL-UNION #387 and RECORDS-GATE-ROUTE #402. The engine's test module: #387, ENGINE-ADMITS-CODEX #390, #402 and BANNER-COPIES-ENDINGS #409. The catalogue map: the same four. The register: ten landings.

## 2. The stack

`git log --oneline B..P` gives five commits, every subject beginning `gate-pin-only:`: 03a8f9bc5, 0c6711068, 91ae3db7f, dfe0d6362 and f5b781827. None is in main's history: `merge-base P M` is B itself. The other unlanded heads that touch the unit's files, from W/8308/shared-paths.tsv and DECISIONS: BANNER-WRAP (`claude/banner-wrap-recut-8213`, `texts.py`, the module and the catalogue), CARRY-1, REGISTER-LINES and LOGIN-LOG-1. I fetched none of them, read none of them, and changed nothing for them. W/HANDOFF-PACKET-DRAFT/UNITS.tsv lists each as a unit outside main (`ev/units-listed.txt`):
    BANNER-WRAP: rows in UNITS.tsv 1; class BUILT-OUTSIDE-MAIN
    CARRY-1: rows in UNITS.tsv 1; class BUILT-OUTSIDE-MAIN
    REGISTER-LINES: rows in UNITS.tsv 1; class BUILT-OUTSIDE-MAIN
    LOGIN-LOG-1: rows in UNITS.tsv 1; class BUILT-OUTSIDE-MAIN

## 3. The carry (c1) and its proof

`scripts/carry.py` (`ev/carry.txt`):
    merge-tree --write-tree --merge-base B M P: exit 1
      tree d5442015acb6d0056a226bcee5eaaf8af5db1b3c
      conflicted names: ['exchange/CHECKER_CHANGES.md', 'Auto-merging exchange/CHECKER_CHANGES.md', 'CONFLICT (content): Merge conflict in exchange/CHECKER_CHANGES.md', 'Auto-merging packages/spine/tests/test_landing_engine.py', 'Auto-merging tools/landing/CATALOGUE_MAP.md', 'Auto-merging tools/landing/gate.py']
    tools/landing/gate.py: merge-file exit 0 (conflicts) | merge-file 98002d7ae2059b81 | merge-tree 98002d7ae2059b81 | equal True
    packages/spine/tests/test_landing_engine.py: merge-file exit 0 (conflicts) | merge-file 923ac886dc30bf89 | merge-tree 923ac886dc30bf89 | equal True
    tools/landing/CATALOGUE_MAP.md: merge-file exit 0 (conflicts) | merge-file f3546b721a1dbdbb | merge-tree f3546b721a1dbdbb | equal True
    written: ['tools/landing/gate.py', 'packages/spine/tests/test_landing_engine.py', 'tools/landing/CATALOGUE_MAP.md']
    register: P startswith B: True | tail bytes 5870 | tail lines 15 | M ends with newline True
    register carried: 0c759f18433367f8

The changed lines of each file, B..P against M..H (`ev/hunklines.txt`):
    tools/landing/CATALOGUE_MAP.md: the changed lines of B..P and of M..H (sign and text, in order): equal (3 lines)
    tools/landing/gate.py: the changed lines of B..P and of M..H (sign and text, in order): equal (178 lines)
    packages/spine/tests/test_landing_engine.py: the changed lines of B..P and of M..H (sign and text, in order): equal (187 lines)
    exchange/CHECKER_CHANGES.md: the changed lines of B..P and of M..H (sign and text, in order): equal (15 lines)

(i), (ii), (iv) and (v) come from `scripts/paths.py` (`ev/paths-head.txt`; control `ev/paths-control.txt`: a planted byte on one path main changed turns that row red):
    (i) paths main changed since B that the unit does not touch: 210; blob at c1 == M == H for all but 0
    (ii) git diff --name-only M H: ['exchange/CHECKER_CHANGES.md', 'packages/spine/tests/test_landing_engine.py', 'tools/landing/CATALOGUE_MAP.md', 'tools/landing/gate.py', 'tools/landing/manifests/gate-pin-only.toml']
         == the unit's B..P paths True  (unit: ['exchange/CHECKER_CHANGES.md', 'packages/spine/tests/test_landing_engine.py', 'tools/landing/CATALOGUE_MAP.md', 'tools/landing/gate.py', 'tools/landing/manifests/gate-pin-only.toml'])
    (v) B..P names 5; B..M names 214; intersection (both-sides set): ['exchange/CHECKER_CHANGES.md', 'packages/spine/tests/test_landing_engine.py', 'tools/landing/CATALOGUE_MAP.md', 'tools/landing/gate.py']
    (iv) test methods: B 149 P 151 M 174 H 176; unit adds 2, main adds 25, main removes 0, unit removes 0; M + unit adds = 176; H's names == M's | unit's added: True
         unit test LandingEngine.test_a_declared_pin_leaves_the_leg_to_ci_and_the_poll_reads_mains_names: at H True; == P's by ast True
         unit test LandingEngine.test_a_workflow_change_beyond_a_declared_pin_runs_the_leg_here: at H True; == P's by ast True
         main's added tests equal at H to M's by ast: 25 of 25 []
         tests present at B, M and P whose H body differs from M's: []

Against the manifest's own base M, the both-sides set is empty: `git diff --name-only M origin/main` printed nothing at 14:00Z. So the manifest keeps only the register's `register-append` row.

(iii) By `ast`, node by node (`ev/astnodes-head.txt`; controls `ev/astnodes-control1.txt` and `-control2.txt`, each one row RED). The both-sides nodes, side by side, are in `ev/bothnodes.txt` and in FOR-THE-SIGNING-DOOR.md section 1.
    == tools/landing/gate.py: nodes B 25 P 40 M 26 H 41
      ok unit changed: assign PIN (H == P; ebb8f87b4394)
      ok unit changed: assign PYPROJECT (H == P; 75a556c0b6fc)
      ok unit changed: assign WORKFLOW (H == P; c8ebfef04165)
      ok unit changed: class Doubt (own statements) (H == P; 63ed468d1911)
      ok unit changed: def _blob (H == P; a33ced8b9a8d)
      ok unit changed: def _declared (H == P; 17435e7e0de2)
      ok unit changed: def _lines (H == P; 635e7c65d4dd)
      ok unit changed: def _pin (H == P; 3c2e608ccb8e)
      ok unit changed: def _placed (H == P; 97c3192e84d9)
      ok unit changed: def _words (H == P; 43d5423ffda5)
      ok main changed: def check_run_names (H == M; ee78e5e6de8a)
      ok unit changed: def ci_defined_moves (H == P; 7c25ce4011de)
      ok main changed: def gate (H == M; 30ec0b56dd33)
      ok unit changed: def install_lines (H == P; 2a7e97ee9f19)
      ok unit changed: def pin_only (H == P; 0928388d8ad6)
      ok main changed: def stamp_of (H == M; 35ca0ada10a0)
      ok unit changed: import from collections import Counter (H == P; f0f8efc58da9)
      ok unit changed: import from subprocess import run as run_bytes (H == P; 77cda700c360)
      ok unit changed: import import tomllib (H == P; 34f0ace94593)
      BOTH module docstring: B 7272bbcc56fd P 8444413e5f7d M 7ac52768bc58 H a6431a2d9500 | H==P False | H==M False
      counts: changed by main only 3, by the unit only 16, on both sides 1
      ok main changed: assign CODEX_ADDR (H == M; f5b08e9ede8f)
      ok main changed: assign CODEX_LINE (H == M; 00b5b4f3f23a)
      ok main changed: assign CODEX_THREAD (H == M; 50862ff92f2b)
      ok main changed: assign ENDING_399 (H == M; 2c1306048b9a)
      ok main changed: assign STRICT_PII (H == M; 9e2db8f15081)
      ok unit changed: class LandingEngine (own statements) (H == P; 3b231aa7f1d2)
      ok main changed: def ending_lane (H == M; f4a948a70b79)
      counts: changed by main only 45, by the unit only 8, on both sides 2

## 4. Meeting points

These are read in FOR-THE-SIGNING-DOOR.md section 2 (M1 to M5) and driven on the module's own fixtures. The gate's lines:
    driver fix at 7332780df2a1975785172353beebbce7655d4a07 in <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/s/e2e, python 3.12.14
        [gate_on pins] spine-statespec: delegated to CI's shard jobs; the poll below requires every check run to succeed
        [gate_on pins] check run: shard 1 of 2 — completed|success
        [gate_on pins] check run: shard 2 of 2 — completed|success
        [gate_on pins] check run: the deterministic checker — completed|success
        [gate_on pins] spine-statespec: delegated to CI's shard jobs; the poll below requires every check run to succeed
        [gate_on pins] check run: shard 1 of 2 — completed|success
        [gate_on pins] check run: shard 2 of 2 — completed|success
        [gate_on pins] check run: the deterministic checker — completed|success
        [records gate --part 1] spine-statespec: delegated to CI's shard jobs; the poll below requires every check run to succeed
        [records gate --part 1] check run: shard 1 of 2 — completed|success
        [records gate --part 1] check run: shard 2 of 2 — completed|success
        [records gate --part 1] check run: the deterministic checker — completed|success
        [records gate --part 1] spine-statespec: delegated to CI's shard jobs; the poll below requires every check run to succeed
        [records gate --part 1] check run: shard 1 of 2 — completed|success
        [records gate --part 1] check run: shard 2 of 2 — completed|success
        [records gate --part 1] check run: the deterministic checker — completed|success
        [records gate --part 1] spine-statespec: runs here, not delegated: the landing moves .github/workflows/gates.yml, which define what CI's shard jobs or the delegated oracle run
        [records gate --part 1] check run: shard 1 of 2 — completed|success
        [records gate --part 1] check run: shard 2 of 2 — completed|success
        [records gate --part 1] check run: the deterministic checker — completed|success
        [records gate --part 1] check run: shard 1 of two — absent
        [records gate --part 1] check run: shard 2 of two — absent
        [records gate --part 1] REFUSE: ruling 13's three conditions do not all read as held; nothing to merge on this reading
        [records gate --part 1] spine-statespec: delegated to CI's shard jobs; the poll below requires every check run to succeed
        [records gate --part 1] check run: shard 1 of 2 — completed|success
        [records gate --part 1] check run: shard 2 of 2 — completed|success
        [records gate --part 1] check run: the deterministic checker — completed|success
        [joint gate FX-2 FX-1] REFUSE: the stamp beside the message is of a joint part of FX-1, FX-2, and this gate is of a joint part of FX-2, FX-1
        [joint gate FX-1] REFUSE: the stamp beside the message is of a joint part of FX-1, FX-2, and this gate is of a joint part of FX-1
        [joint gate FX-1 FX-2 FX-3] REFUSE: the stamp beside the message is of a joint part of FX-1, FX-2, and this gate is of a joint part of FX-1, FX-2, FX-3
        [joint gate FX-1 FX-2c] REFUSE: a manifest changed since records staged the part
        [joint gate FX-1 FX-2] spine-statespec: delegated to CI's shard jobs; the poll below requires every check run to succeed
        [joint gate FX-1 FX-2] check run: shard 1 of 2 — completed|success
        [joint gate FX-1 FX-2] check run: shard 2 of 2 — completed|success
        [joint gate FX-1 FX-2] check run: the deterministic checker — completed|success
    FIX ran 6; red 0

The call trace (`runs/r401-trace-312.txt`):
    driver trace at 7332780df2a1975785172353beebbce7655d4a07 in <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/s/e2e, python 3.12.14
    TRACE test_a_declared_pin_leaves_the_leg_to_ci_and_the_poll_reads_mains_names: ran 1, red 0
        install_lines(34 lines) -> {18, 19}
        pin_only(.github/workflows/gates.yml) -> True
        ci_defined_moves(tree ef9eb7c19) -> []
        check_run_names(rev 4b1d9747e) -> ['shard 1 of 2', 'shard 2 of 2', 'the deterministic checker']
        check_run_names(rev 8d26025a5) -> ['shard 1 of 2', 'shard 2 of 2', 'the deterministic checker']
        check_run_names(rev 4b1d9747e) -> ['shard 1 of 2', 'shard 2 of 2', 'the deterministic checker']
        install_lines(34 lines) -> {18, 19}
        pin_only(.github/workflows/gates.yml) -> True
        ci_defined_moves(tree 5fc541c5b) -> []
        check_run_names(rev 4b1d9747e) -> ['shard 1 of 2', 'shard 2 of 2', 'the deterministic checker']
        check_run_names(rev 659dc0a19) -> ['shard 1 of 2', 'shard 2 of 2', 'the deterministic checker']
        check_run_names(rev 4b1d9747e) -> ['shard 1 of 2', 'shard 2 of 2', 'the deterministic checker']
    TRACE test_f1_a_records_part_moving_nothing_under_github_delegates: ran 1, red 0
        ci_defined_moves(tree a38430787) -> []
        check_run_names(rev ad89fe043) -> ['shard 1 of 2', 'shard 2 of 2', 'the deterministic checker']
        check_run_names(rev be8fba894) -> ['shard 1 of 2', 'shard 2 of 2', 'the deterministic checker']
    TRACE test_f3_a_records_part_after_a_code_landing_that_moved_a_declared_pin_delegates: ran 1, red 0
        ci_defined_moves(tree d7a95e0b4) -> []
        check_run_names(rev da67b6b40) -> ['shard 1 of 2', 'shard 2 of 2', 'the deterministic checker']
        check_run_names(rev e77793afe) -> ['shard 1 of 2', 'shard 2 of 2', 'the deterministic checker']
    TRACE test_f4_a_records_part_moving_a_workflow_line_that_is_no_pin_runs_the_leg_here: ran 1, red 0
        install_lines(34 lines) -> {18, 19}
        pin_only(.github/workflows/gates.yml) -> False
        ci_defined_moves(tree 5d0adf751) -> ['.github/workflows/gates.yml']
        check_run_names(rev fde8c995c) -> ['shard 1 of 2', 'shard 2 of 2', 'the deterministic checker']
        check_run_names(rev 69ec56312) -> ['shard 1 of two', 'shard 2 of two', 'the deterministic checker']
    TRACE test_f5_a_records_part_moving_a_declared_pin_takes_the_same_rule: ran 1, red 0
        install_lines(34 lines) -> {18, 19}
        pin_only(.github/workflows/gates.yml) -> True
        ci_defined_moves(tree d7a95e0b4) -> []
        check_run_names(rev e7f6e2786) -> ['shard 1 of 2', 'shard 2 of 2', 'the deterministic checker']
        check_run_names(rev 651f2f182) -> ['shard 1 of 2', 'shard 2 of 2', 'the deterministic checker']
    TRACE test_f2_the_joint_part_gate_with_its_line: ran 1, red 0
        ci_defined_moves(tree b398c6024) -> []
        check_run_names(rev 57617b70c) -> ['shard 1 of 2', 'shard 2 of 2', 'the deterministic checker']
        check_run_names(rev c8c31b9e8) -> ['shard 1 of 2', 'shard 2 of 2', 'the deterministic checker']

The sweep: I read every sentence the unit adds against M, joined across lines. The hits for "main", "today", "currently", "now", line cites and runs of two or more digits are in `ev/sweep-hits.txt`. None is false about what the gate does or skips. The ceiling comment above `install_lines` says main's workflows hold no anchor, alias, document marker or open quoted scalar. That still holds on M (`ev/ceiling.txt`):
    B..M paths under .github: 0
    .github/workflows/ai-code-gates.yml: anchor-or-alias lines 0 | document-marker lines 0 | quote-or-flow-open lines 0, of them comments 0
    .github/workflows/deploy-gate-a.yml: anchor-or-alias lines 0 | document-marker lines 0 | quote-or-flow-open lines 0, of them comments 0
    .github/workflows/door.yml: anchor-or-alias lines 0 | document-marker lines 0 | quote-or-flow-open lines 3, of them comments 3
    test_landing_control lines naming tools/landing or gate.py: 0
    sweep hit lines: 34 The only line cites the unit adds are the manifest's `[basis]` cites, each verified on M (`ev/cites.txt`):
    exchange/RULINGS_2026-09-24.md:78 opening '## 64 · ': line at M starts with it True | line begins '## 64 · INSTRUMENT CHANGES LAND BY THE H'
    exchange/RULINGS_2026-10-14.md:7 opening '**278 — ': line at M starts with it True | line begins '**278 — The landing engine.** Question: '
    exchange/RULINGS_2026-10-14.md:31 opening '**286 — ': line at M starts with it True | line begins "**286 — Item 9, the register's numbering"
    exchange/RULINGS_2026-11-10.md:56 opening '## 330 · ': line at M starts with it True | line begins '## 330 · Gate'
    exchange/RULINGS_2026-09-24.md:78 opening '## 64 · ': line at M starts with it True | line begins '## 64 · INSTRUMENT CHANGES LAND BY THE H'

No stale line number was found, so no ledger row comes from the sweep.

## 5. No assertion lost or weakened

    test modules at M under packages/spine/tests: 185; other than the engine's, blob differing M vs H: 0 []
    engine module: functions M 245 P 213 H 251; assertions M 640 P 526 H 654
    M's assertions not held at H: 0
    P's assertions not held at H (all of P, for the record): 1
      LOST 1 in LandingEngine.test_a_landing_that_moves_what_defines_cis_shard_jobs_runs_the_leg_here_and_the_scan_binds_its_hits
        LandingEngine.test_a_landing_that_moves_what_defines_cis_shard_jobs_runs_the_leg_here_and_the_scan_binds_its_hits: B==P True; the B assertion absent at M too: True
    the unit's own assertions (P less B) not held at H: 0 over 3 functions
    H's assertions held by neither M nor P: 0 []
    control 1 (one assertion of JointRecordsPart.test_a_codex_units_records_part_and_a_joint_part_it_leads_end_with_its_codex_trailers deleted in memory at H): lost 1 -> RED
    control 2 (one assertEqual of LandingEngine.test_a_declared_pin_leaves_the_leg_to_ci_and_the_poll_reads_mains_names weakened to assertTrue in memory at H): lost 1 -> RED
    ASSERTS unmatched: 0

## 6. The owed rows

The rows are in `runs/rows.log`, one module per process, SPINE_TEST_WORKER=8318, with the interpreter's version as the first line of each run file. The exit status is from `wait` on the child.
    r101-wit-312 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.12.14 | 2026-11-14T13:47:19Z..2026-11-14T13:49:49Z | unittest procs at start 1 | docker 0.035796s | exit 0 | Ran 2 tests in 142.417s | OK
    r201-fix-312 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/s/e2e | Python 3.12.14 | 2026-11-14T13:52:58Z..2026-11-14T13:53:38Z | unittest procs at start 0 | docker 0.044616s | exit 0 |     [joint gate FX-1 FX-2] check run: the deterministic checker — completed|success | FIX ran 6; red 0
    r202-sab-312 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/s/e2e | Python 3.12.14 | 2026-11-14T13:53:39Z..2026-11-14T13:59:29Z | unittest procs at start 0 | docker 0.040525s | exit 0 | ROWS done
    r301-wit-314 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.14.3 | 2026-11-14T14:00:35Z..2026-11-14T14:03:05Z | unittest procs at start 1 | docker 0.042990s | exit 0 | Ran 2 tests in 147.671s | OK
    r302-engine-312 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.12.14 | 2026-11-14T14:03:05Z..2026-11-14T14:15:16Z | unittest procs at start 1 | docker 0.043245s | exit 0 | Ran 176 tests in 721.632s | OK
    r303-engine-314 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.14.3 | 2026-11-14T14:15:16Z..2026-11-14T14:31:16Z | unittest procs at start 1 | docker 0.045528s | exit 0 | Ran 176 tests in 950.739s | OK
    r31x-test_suite_integrity-312 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.12.14 | 2026-11-14T14:31:17Z..2026-11-14T14:32:57Z | unittest procs at start 1 | docker 0.032694s | exit 0 | Ran 6 tests in 98.587s | OK
    r31x-test_archmap-312 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.12.14 | 2026-11-14T14:32:57Z..2026-11-14T14:33:17Z | unittest procs at start 1 | docker 0.028411s | exit 0 | Ran 13 tests in 12.288s | OK
    r31x-test_capability_ledger-312 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.12.14 | 2026-11-14T14:33:17Z..2026-11-14T14:33:27Z | unittest procs at start 1 | docker 0.046615s | exit 0 | Ran 3 tests in 0.919s | OK
    r31x-test_fictional_register-312 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.12.14 | 2026-11-14T14:33:28Z..2026-11-14T14:34:08Z | unittest procs at start 1 | docker 0.042486s | exit 0 | Ran 13 tests in 30.355s | OK
    r31x-test_session_tool-312 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.12.14 | 2026-11-14T14:34:08Z..2026-11-14T14:34:58Z | unittest procs at start 1 | docker 0.033243s | exit 0 | Ran 186 tests in 47.079s | OK
    r31x-test_corpus-312 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.12.14 | 2026-11-14T14:34:58Z..2026-11-14T14:35:38Z | unittest procs at start 1 | docker 0.037484s | exit 0 | Ran 53 tests in 39.369s | OK
    r31x-test_check_landing-312 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.12.14 | 2026-11-14T14:35:39Z..2026-11-14T14:38:09Z | unittest procs at start 1 | docker 0.108664s | exit 0 | Ran 103 tests in 141.804s | OK
    r320-archmap-check-312 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.12.14 | 2026-11-14T14:38:09Z..2026-11-14T14:38:19Z | unittest procs at start 0 | docker 0.032331s | exit 0 | Python 3.12.14 <HOME>/Work/libration-campaign/codex-reviews-2026-10-16/6406/venv312/bin/python | archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
    r321-archmap-check-314 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.14.3 | 2026-11-14T14:38:19Z..2026-11-14T14:38:29Z | unittest procs at start 0 | docker 0.036348s | exit 0 | Python 3.14.3 /opt/homebrew/bin/python3 | archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
    r322-check-landing-312 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.12.14 | 2026-11-14T14:38:29Z..2026-11-14T14:38:39Z | unittest procs at start 0 | docker 0.031480s | exit 1 | • T3 trail: ✓ chain verifies over 36 row(s) at head (36 at base, its bytes kept as a prefix); 0 governed path(s) touched | check_landing: ✗ REFUSED — check(s) 3
    r33x-test_suite_integrity-314 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.14.3 | 2026-11-14T14:38:40Z..2026-11-14T14:40:20Z | unittest procs at start 1 | docker 0.036316s | exit 0 | Ran 6 tests in 92.303s | OK
    r33x-test_archmap-314 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.14.3 | 2026-11-14T14:40:20Z..2026-11-14T14:40:30Z | unittest procs at start 1 | docker 0.035184s | exit 0 | Ran 13 tests in 5.289s | OK
    r33x-test_capability_ledger-314 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.14.3 | 2026-11-14T14:40:30Z..2026-11-14T14:40:40Z | unittest procs at start 1 | docker 0.036394s | exit 0 | Ran 3 tests in 0.652s | OK
    r33x-test_fictional_register-314 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.14.3 | 2026-11-14T14:40:40Z..2026-11-14T14:41:00Z | unittest procs at start 1 | docker 0.034727s | exit 0 | Ran 13 tests in 15.181s | OK
    r33x-test_session_tool-314 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.14.3 | 2026-11-14T14:41:01Z..2026-11-14T14:41:51Z | unittest procs at start 1 | docker 0.036660s | exit 0 | Ran 186 tests in 49.033s | OK
    r33x-test_corpus-314 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.14.3 | 2026-11-14T14:41:51Z..2026-11-14T14:42:41Z | unittest procs at start 1 | docker 0.040906s | exit 0 | Ran 53 tests in 41.537s | OK
    r33x-test_check_landing-314 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/clone | Python 3.14.3 | 2026-11-14T14:42:41Z..2026-11-14T14:44:51Z | unittest procs at start 1 | docker 0.039241s | exit 0 | Ran 103 tests in 126.867s | OK
    r401-trace-312 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/s/e2e | Python 3.12.14 | 2026-11-14T14:44:52Z..2026-11-14T14:45:42Z | unittest procs at start 0 | docker 0.039398s | exit 0 |     check_run_names(rev 57617b70c) -> ['shard 1 of 2', 'shard 2 of 2', 'the deterministic checker'] |     check_run_names(rev c8c31b9e8) -> ['shard 1 of 2', 'shard 2 of 2', 'the deterministic checker']
    r501-sab2-312 | cwd <HOME>/Work/libration-worktrees/gate-pin-only-recut-8318/s/e2e | Python 3.12.14 | 2026-11-14T14:45:44Z..2026-11-14T14:50:54Z | unittest procs at start 0 | docker 0.045998s | exit 0 | ROWS done

The module list was found by search (`evidence/search/`):
    evidence/search/a-imports-landing.txt: test_landing_engine
    evidence/search/b-reads-register-catalogue-manifests.txt: test_appeals, test_door_verdict, test_landing_engine, test_overlay_release
    evidence/search/c-walkers.txt: test_adapter_sources, test_bootstrap_ri, test_capability_ledger, test_console, test_console_design, test_console_freeze, test_console_lexicon, test_console_panel_sentences, test_corpus, test_crucible_boot, test_door_verdict, test_fictional_register, test_human_act_actor, test_intake_interstitial, test_journey_2_operator_accepts, test_landing_engine, test_member_surface_floor, test_migration_release, test_migrations, test_notice_templates, test_pipeline, test_readability_floor, test_reason_visible, test_schema_immutability, test_session_tool, test_stranger, test_stranger_ceremony, test_suite_integrity, test_tenancy_guard, test_workorder

The `a` list holds the modules that import the landing engine. The `b` list holds those that name the register, the catalogue or the manifests: three of them (`test_appeals`, `test_door_verdict`, `test_overlay_release`) name it in a comment only and are set aside. The `c` list holds the modules that walk files, each read at its walk (`evidence/search/c-walkers-lines.txt`). Those that reach the unit's paths: `test_corpus` (the whole tree), `test_capability_ledger` and `test_fictional_register` (`git ls-files`), `test_session_tool` (`tools` and the tests folder) and `test_suite_integrity` (the test modules). Every other walker skips `tests/`, or walks `web/` or the migrations. Added: `test_archmap` and `test_check_landing`, for the brief's two rows and the check's list. Against the check and doors: 8218 ran `test_check_landing`, `test_landing_control`, `test_suite_integrity`, `test_archmap` and `test_fictional_register`; 8226 ran `test_suite_integrity`, `test_archmap` and `test_fictional_register`. I left out `test_landing_control`: it witnesses `scripts/land.sh`, which the unit does not change, and it names no `tools/landing` path (the count is in `ev/ceiling.txt`).

CI: main's workflow deals 6 shards (`SPINE_SHARDS: 6`), and the tree's own `partition` over its own `discover` (`ev/shard.txt`):
    discover: 176 modules; partition(6): the engine module in shard [6]
Main's last push run on 1afecee3e:
    shard 2 of 6 success
       step 8 'Run the oracle': 576 s, success
    shard 5 of 6 success
       step 8 'Run the oracle': 529 s, success
    shard 1 of 6 success
       step 8 'Run the oracle': 537 s, success
    shard 3 of 6 success
       step 8 'Run the oracle': 244 s, success
    shard 6 of 6 success
       step 8 'Run the oracle': 1104 s, success
    shard 4 of 6 success
       step 8 'Run the oracle': 420 s, success
    success-condition (the oracle) success

## 7. The manifest (c4), check and dries

The manifest diff against P's (`ev/manifest-diff.txt`). Every other line is byte-equal to P's. The changed lines: the branch, the base, the final maker (my save), a `lane` of five, and the 8203 row moved out of `not_carried` by the lane test at M.
    9c9
    < branch = "claude/gate-pin-only-8203"
    ---
    > branch = "claude/gate-pin-only-recut-8318"
    11c11
    < base = "c6663adb0052e9f73a803e6d7faa188678e1d136"
    ---
    > base = "1afecee3eeaa619df8bae053e3a901c3148fba02"
    60c60,67
    < final_maker = { path = "exchange/session-2026-10-11-claude/M-GATE-PIN-ONLY-8216-report.md", sha256 = "at-dry" }
    ---
    > final_maker = { path = "exchange/session-2026-10-11-claude/M-GATE-PIN-ONLY-recut-8318-report.md", sha256 = "at-dry" }
    > lane = [
    >   {path = "exchange/session-2026-10-11-claude/M-GATE-PIN-ONLY-8203-report.md", sha256 = "2e414605fb479ae20d2ab96e4637567b41f57ba61d4794c5800ec3cc08f336f9"},
    >   {path = "exchange/session-2026-10-11-claude/M-GATE-PIN-ONLY-8216-report.md", sha256 = "c861d6a5250ff0520d7941e871245b174b83e6223649b94bc81c9fb22c6d430b"},
    >   {path = "exchange/session-2026-10-11-claude/DOOR-GATE-PIN-ONLY-precheck-8218.md", sha256 = "b82d7742227d34944338f8846be9093e525d9d63c0fdc44da5ff3a8faab7295d", last = "SAFE"},
    >   {path = "exchange/session-2026-10-11-claude/DOOR-GATE-PIN-ONLY-ordinary-8226.md", sha256 = "cafb234d33032b14a394b528a280d2520041b47b09ce762ceb258447e85f18f4", last = "SAFE"},
    >   {path = "exchange/session-2026-10-11-claude/DOOR-GATE-PIN-ONLY-bypass-8227.md", sha256 = "c54026d1962f14b5ff6ff7d7ce255bb139143684f68a9dd2c53a2b25c522679e", last = "SAFE"},
    > ]
    63d69
    <   {path = "exchange/session-2026-10-11-claude/M-GATE-PIN-ONLY-8203-report.md", why = "read at this unit's base, the ruling-text screen classes at least one run in its bytes as new, so the hand keeps it back"},

Interim dries (`scripts/dries8318.py`, M's engine and the head's, stand-in origins and a stand-in hand under my `s/` folder, interim save; `runs/dries-interim.txt`):
    dries interim 2026-11-14T13:59:25Z main 1afecee3eeaa619df8bae053e3a901c3148fba02 head 730d0061c542b0d853700ed0eb535c859b2a6451
    save M-GATE-PIN-ONLY-recut-8318-report.md: 276 bytes
    stand-in i: main 1afecee3eeaa619df8bae053e3a901c3148fba02
    stand-in ii: main 4c786ba6b50876936045cc4553fedf63470678a0
    stand-in ii land commit, push_scan.py: exit 0 | push set 1afecee3e..4c786ba6b: 4 objects {'commit': 1, 'tree': 2, 'blob': 1}; commits 1 | walled paths: 0 | hits by class: none
    stand-in ii land commit, wall_paths.py: exit 0 | wall paths: 0 of 1 changed paths; control-character paths: 0
    stand-in i engine main check: exit 0 | CHECK: every pre-merge refusal passed for GATE-PIN-ONLY on main at 1afecee3e; register entry 66 is next; nothing written
    stand-in i engine main dry: exit 0 | DRY RUN — nothing written in <clone>. Would insert 76 banner lines + 1 blank at fix_plan.md line 19, directly under the Now anchor (longest line 78); would append the six-line entry after the log's line 1957. The code PR: its diff, measured as the CI door measures it, is 74,073 bytes, against
      guard i main: rc 0 | <S>/out-i-main guard passed over 10 texts 
      clone i porcelain after: 0
    stand-in i engine head check: exit 0 | CHECK: every pre-merge refusal passed for GATE-PIN-ONLY on main at 1afecee3e; register entry 66 is next; nothing written
    stand-in i engine head dry: exit 0 | DRY RUN — nothing written in <clone>. Would insert 76 banner lines + 1 blank at fix_plan.md line 19, directly under the Now anchor (longest line 78); would append the six-line entry after the log's line 1957. The code PR: its diff, measured as the CI door measures it, is 74,073 bytes, against
      guard i head: rc 0 | <S>/out-i-head guard passed over 10 texts 
      clone i porcelain after: 0
    stand-in ii engine main check: exit 0 | CHECK: every pre-merge refusal passed for GATE-PIN-ONLY on main at 4c786ba6b; register entry 67 is next; nothing written
    stand-in ii engine main dry: exit 0 | DRY RUN — nothing written in <clone>. Would insert 76 banner lines + 1 blank at fix_plan.md line 19, directly under the Now anchor (longest line 78); would append the six-line entry after the log's line 1957. The code PR: its diff, measured as the CI door measures it, is 74,070 bytes, agains
      guard ii main: rc 0 | <S>/out-ii-main guard passed over 10 texts 
      clone ii porcelain after: 0
    stand-in ii engine head check: exit 0 | CHECK: every pre-merge refusal passed for GATE-PIN-ONLY on main at 4c786ba6b; register entry 67 is next; nothing written
    stand-in ii engine head dry: exit 0 | DRY RUN — nothing written in <clone>. Would insert 76 banner lines + 1 blank at fix_plan.md line 19, directly under the Now anchor (longest line 78); would append the six-line entry after the log's line 1957. The code PR: its diff, measured as the CI door measures it, is 74,070 bytes, agains
      guard ii head: rc 0 | <S>/out-ii-head guard passed over 10 texts 
      clone ii porcelain after: 0
    END 2026-11-14T14:00:17Z worst 0
    stand-in i engine main dry: exit 0
    PACKAGE ff130627d241a22e
    stand-in i engine head dry: exit 0
    PACKAGE ff130627d241a22e
    stand-in ii engine main dry: exit 0
    PACKAGE 76cf849b083678a0
    stand-in ii engine head dry: exit 0
    PACKAGE 76cf849b083678a0
    dry (i) under main's engine: landing message 11434 bytes; banner 76 lines, longest 78
    dry (ii) under main's engine: landing message 11446 bytes; banner 76 lines, longest 78

The copied endings on dry (i) (`scripts/endings.py`, `ev/endings-interim.txt`). The banner copies the doors' endings: 8218, 8226 and 8227 each end `SAFE`, and each is given bare and stands exactly. The makers' INCOMPLETE and the investigator's last line are not copied into the banner or the message.
    banner lines 76, longest 78; wrap changed no word (joined wrapped == unwrapped collapsed): True
    banner lines opening with a spelled number: []
    DOOR-GATE-PIN-ONLY-precheck-8218.md: last line 'SAFE' | in the banner's doors count as 'ending SAFE': True | in the message: True | B headings 0, each quoted whole in the joined banner: []
    DOOR-GATE-PIN-ONLY-ordinary-8226.md: last line 'SAFE' | in the banner's doors count as 'ending SAFE': True | in the message: True | B headings 0, each quoted whole in the joined banner: []
    DOOR-GATE-PIN-ONLY-bypass-8227.md: last line 'SAFE' | in the banner's doors count as 'ending SAFE': True | in the message: True | B headings 0, each quoted whole in the joined banner: []
    M-GATE-PIN-ONLY-8203-report.md: last line 'INCOMPLETE' | in the banner's doors count as 'ending INCOMPLETE': False | in the message: False | B headings 0, each quoted whole in the joined banner: []
    M-GATE-PIN-ONLY-8216-report.md: last line 'INCOMPLETE' | in the banner's doors count as 'ending INCOMPLETE': False | in the message: False | B headings 0, each quoted whole in the joined banner: []
    INV-GATE-PIN-ONLY-8197.md: last line '5. A `gh api repos/…/installation` GET returned 401 (it needs an App JWT). No write was made anywhere.' | in the banner's doors count as 'ending 5. A `gh api repos/…/installation` GET returned 401 (it needs an App JWT). No

The final pair runs after this file's last byte, over its save, on the main of that hour, and is written to W/8318/COMPLETION.json.

## 8. Saves of the unit's whole history

The history I found: the register (W/6319/REGISTER-2026-11-10.tsv rows 170, 197 and 236), the stream ledger (W/STREAMS/L/LEDGER.md: 8203, 8216, 8218, 8226, 8227 and mine) and DECISIONS. Investigator 8197 (its report; last line a sentence, not a verdict word), makers 8203 and 8216 (each ends INCOMPLETE, RETURNED), check 8218 (SAFE, RETURNED) and doors 8226 and 8227 (SAFE, RETURNED). REC holds no file naming GATE-PIN-ONLY, so none was carried from it. Each save was made once with `open(..., 'xb')` and checked equal to header plus its writer's W/<n>/FINAL.md, its true source (`ev/saves-make.txt`). The control, one byte planted in the 8227 save, reports `cmp DIFFERS` and `FAIL 1`.
    INV-GATE-PIN-ONLY-8197.md | bytes 36507 | sha256 f94f2d1ef9a73841060fa25e725e3141f7bc725df8142e7ea9121a1c44aa99e6 | source W/8197/FINAL.md sha256 d330bc895fa8af54 | cmp equal | first line the unit form True
    M-GATE-PIN-ONLY-8203-report.md | bytes 57721 | sha256 2e414605fb479ae20d2ab96e4637567b41f57ba61d4794c5800ec3cc08f336f9 | source W/8203/FINAL.md sha256 4167a70f3b7f1994 | cmp equal | first line the unit form True
    M-GATE-PIN-ONLY-8216-report.md | bytes 13305 | sha256 c861d6a5250ff0520d7941e871245b174b83e6223649b94bc81c9fb22c6d430b | source W/8216/FINAL.md sha256 9af67d5af2b9473c | cmp equal | first line the unit form True
    DOOR-GATE-PIN-ONLY-precheck-8218.md | bytes 43433 | sha256 b82d7742227d34944338f8846be9093e525d9d63c0fdc44da5ff3a8faab7295d | source W/8218/FINAL.md sha256 5db848f5b006c26f | cmp equal | first line the unit form True
    DOOR-GATE-PIN-ONLY-ordinary-8226.md | bytes 71616 | sha256 cafb234d33032b14a394b528a280d2520041b47b09ce762ceb258447e85f18f4 | source W/8226/FINAL.md sha256 570fc60f2f608b40 | cmp equal | first line the unit form True
    DOOR-GATE-PIN-ONLY-bypass-8227.md | bytes 41520 | sha256 c54026d1962f14b5ff6ff7d7ce255bb139143684f68a9dd2c53a2b25c522679e | source W/8227/FINAL.md sha256 155d0a397d0be63b | cmp equal | first line the unit form True

The lane test at M (`scripts/lane8318.py`: M's engine `carry.report` and `carry.guard`, the screen copy W/8318/screen/r241_screen.py with its reference set to M, sha256 `a5160d91…`), from `ev/lane.txt`:
    INV-GATE-PIN-ONLY-8197.md | bytes 36507 | sha256 f94f2d1ef9a73841060fa25e725e3141f7bc725df8142e7ea9121a1c44aa99e6 | read as investigator 8197 None | last 5. A `gh api repos/…/installation` GET returned 401 (it needs an App JWT). No write was made anywhere. | screen rc 0 ["FAILING HITS: 36 | by class: {'NEW': 7, 'PRIOR': 29} | T1 0 T2 36 | messages 0"] | NEW 7 | guard passes | home 0 | tilde 0 | tmp 0 | placed not_carried
    M-GATE-PIN-ONLY-8203-report.md | bytes 57721 | sha256 2e414605fb479ae20d2ab96e4637567b41f57ba61d4794c5800ec3cc08f336f9 | read as maker 8203 None | last INCOMPLETE | screen rc 0 ["FAILING HITS: 13 | by class: {'PRIOR': 13} | T1 0 T2 13 | messages 0"] | NEW 0 | guard passes | home 0 | tilde 0 | tmp 0 | placed lane
    M-GATE-PIN-ONLY-8216-report.md | bytes 13305 | sha256 c861d6a5250ff0520d7941e871245b174b83e6223649b94bc81c9fb22c6d430b | read as maker 8216 None | last INCOMPLETE | screen rc 0 ["FAILING HITS: 3 | by class: {'PRIOR': 3} | T1 0 T2 3 | messages 0"] | NEW 0 | guard passes | home 0 | tilde 0 | tmp 0 | placed lane
    DOOR-GATE-PIN-ONLY-precheck-8218.md | bytes 43433 | sha256 b82d7742227d34944338f8846be9093e525d9d63c0fdc44da5ff3a8faab7295d | read as door 8218 None | last SAFE | screen rc 0 ["FAILING HITS: 6 | by class: {'PRIOR': 6} | T1 0 T2 6 | messages 0"] | NEW 0 | guard passes | home 0 | tilde 0 | tmp 0 | placed lane
    DOOR-GATE-PIN-ONLY-ordinary-8226.md | bytes 71616 | sha256 cafb234d33032b14a394b528a280d2520041b47b09ce762ceb258447e85f18f4 | read as door 8226 None | last SAFE | screen rc 0 ["FAILING HITS: 8 | by class: {'PRIOR': 8} | T1 0 T2 8 | messages 0"] | NEW 0 | guard passes | home 0 | tilde 0 | tmp 0 | placed lane
    DOOR-GATE-PIN-ONLY-bypass-8227.md | bytes 41520 | sha256 c54026d1962f14b5ff6ff7d7ce255bb139143684f68a9dd2c53a2b25c522679e | read as door 8227 None | last SAFE | screen rc 0 ["FAILING HITS: 13 | by class: {'PRIOR': 13} | T1 0 T2 13 | messages 0"] | NEW 0 | guard passes | home 0 | tilde 0 | tmp 0 | placed lane

The count:
    lane 5: M-GATE-PIN-ONLY-8203-report.md, M-GATE-PIN-ONLY-8216-report.md, DOOR-GATE-PIN-ONLY-precheck-8218.md, DOOR-GATE-PIN-ONLY-ordinary-8226.md, DOOR-GATE-PIN-ONLY-bypass-8227.md; not_carried 1: INV-GATE-PIN-ONLY-8197.md 8197's reason is the precedents' words: "read at this unit's base, the ruling-text screen classes at least one run in its bytes as new, so the hand keeps it back". My own report is the final maker's.

## 9. For the signing door

W/8318/FOR-THE-SIGNING-DOOR.md.

## 10. The close: screens and scans

    push set 1afecee3e..730d0061c: 20 objects {'commit': 3, 'tree': 12, 'blob': 5}; commits 3
    walled paths: 0
    hits by class: {'person-data:email': 3}
      person-data:email: 3 at ['message 730d0061c', 'message 7332780df', 'message 49868c809']
    wall paths: 0 of 5 changed paths; control-character paths: 0
    person terms: NEW 0, INHERITED 0, over 20 new object(s) of 1afecee3e..730d0061c
    scans/r241-range.txt: FAILING HITS: 8 | by class: {'BRANCH-MESSAGE': 1, 'NEW': 1, 'PRIOR': 6} | T1 1 T2 7 | messages 3
    scans/r241-msg-c1.txt: FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0
    scans/r241-msg-c3.txt: FAILING HITS: 1 | by class: {'NEW': 1} | T1 0 T2 1 | messages 0
    scans/r241-msg-c4.txt: FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0

The screen's NEW row on the range is the manifest's `door_tag` line. It is byte-equal to P's line 58, and a founder file of 2026-11-14 now holds the same token. The BRANCH-MESSAGE row is c3's subject line; c3's message also gives NEW 1 in `--textfile` mode. Both go to root's wording ledger. No span is printed here. Each of the three address hits is the `Co-Authored-By` trailer of a commit message.

## Gate waits

    watch.log lines 72; present 7; runner waits: 0; marker during a run: 1
    marker appeared 2026-11-14T14:16:46Z during r303-engine-314 (started 2026-11-14T14:15:16Z); left to finish
    2026-11-14T14:18:36Z present e2a0e95a8af78e5af3ad97249b51105
    2026-11-14T14:19:36Z present e2a0e95a8af78e5af3ad97249b51105
    2026-11-14T14:20:37Z present e2a0e95a8af78e5af3ad97249b51105
    2026-11-14T14:21:37Z present e2a0e95a8af78e5af3ad97249b51105
    2026-11-14T14:22:37Z present e2a0e95a8af78e5af3ad97249b51105
    2026-11-14T14:23:37Z present e2a0e95a8af78e5af3ad97249b51105
    2026-11-14T14:24:37Z present e2a0e95a8af78e5af3ad97249b51105
    - MARKER APPEARED 2026-11-14T14:16:46Z while module running: r303-engine-314 (started 2026-11-14T14:15:16Z, pid 85210); it finishes.

No module of mine started while a marker stood, so the runner never waited and my deadline was not extended. One marker appeared while the engine module's 3.14 run (r303) was running. As the rule agreed on 2026-11-14 provides, that module finished. The runner wrote its name and start time into W/8318/STATE.md at once (line above), and the next module started after the watcher read the marker absent. The runner's reading (14:16:46Z) and the watcher's first present line (14:18:36Z) differ; the watcher read absent at 14:17:36Z between them. I state both readings and do not reconcile them.

## Self-check

- A byte of another unit riding in: checked. (ii) gives the unit's five paths only, and (i) holds 0 red rows.
- A hunk main added since the base lost: checked by (i) and by every main-changed node equal at H.
- A both-sides path with no merge row: checked. The set is empty against M, and the register has its row.
- A unit hunk lost or altered: checked. The changed lines are equal in all four files.
- A change main required, made without a commit: none was required.
- A witness blind on main's gate: checked. MAIN's `gate.py` and S0 turn D1 and D2 red, and every L cell is red under its sabotage. SM2 is blind in the module, as listed.
- An assert weakened, a bound widened or a timeout raised: checked, 0.
- A sentence made false: checked by the sweep.
- A title or basis wider than the code: P's, unchanged.
- Narration in a repository byte or message: the three messages say what moved.
- A module list copied: no, it was searched.
- A count typed: the blocks are copied from files by `scripts/mkdoor.py`.
- A run claimed without its `Ran` line: no.
- Two database lanes under one id: no, one runner queue at a time (q1 to q5 each wait on the one before).
- A save compared with the wrong source: no, each against its writer's FINAL.md.
- A draft saved as a report: no. The interim save is under saves/interim and is not in the manifest.
- A heading token over 60 characters, or a tilde or temporary-folder path in this file: checked by program before the save.

## Not done or not established

- The CI time of shard 6 with the two tests added was not measured.
- The sabotage matrix ran on 3.12 only.

## Slips

1. STARTED was written by `date -u … > STARTED` (the launcher's form), not the brief's exclusive-create Python form, so it holds no fraction of a second.
2. One command put `cd` mid-chain (the c1 commit, `cd` into my clone). It acted only in my own clone.
3. One command used `$M:exchange/…` unbraced. zsh's modifier ate it, the command failed, and I re-ran it braced.
4. The c3 commit's first attempt failed on a relative message path under `git -C`. Nothing was committed, and the second attempt used an absolute path.
5. In my own context I printed one screen row's metadata (place, length, corpus file names), not its span.
6. My first sabotage pass did not count failures and errors apart. I ran a second pass that does (r501), and the tables quote it.

## Revert

Nothing is pushed. Locally: `git -C <clone> checkout -q --detach 1afecee3eeaa619df8bae053e3a901c3148fba02`, then `git -C <clone> branch -D claude/gate-pin-only-recut-8318`. Branch sha: `730d0061c542b0d853700ed0eb535c859b2a6451` (not pushed).

COMPLETE
